"""Count strictly between-frame actions using event logs in the same six SAGE exports.

Run: python3 research/one_second_audit.py /path/to/zip-folder
Requires DuckDB and the source zips identified by analysis_probe_result.json.
This is not a measure of tactic recall or player mistakes.
"""
from bisect import bisect_left
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import sys

import duckdb


def examine(path, game, *, on_pairs=None):
    end = game['minutes'] * 60_000
    with TemporaryDirectory() as tmp, ZipFile(path) as archive, duckdb.connect() as db:
        for table in ['world', 'events', 'commands', 'entities']:
            file = Path(tmp) / (table+'.parquet')
            file.write_bytes(archive.read(file.name))
            db.read_parquet(str(file)).create_view(table)
        frames = [t for t, in db.execute(
            'SELECT DISTINCT time FROM world WHERE time>=0 AND time<? ORDER BY time', [end]
        ).fetchall()]

        def bracket(start, stop):
            i = bisect_left(frames, start)
            if i > 0 and i < len(frames) and frames[i-1] < start < stop < frames[i]:
                return [frames[i-1], frames[i]]

        # Adjacent, unambiguous transitions only. Multiple passengers count separately.
        pairs = db.execute('''
            WITH changes AS (
              SELECT subjectEntity AS unit, objectEntity AS building, tag, worldTime AS t,
                     count(*) OVER(PARTITION BY subjectEntity,worldTime) AS n
              FROM events WHERE "sage:modelType"='garrison' AND worldTime>=0 AND worldTime<?
            ), links AS (
              SELECT *,lead(t) OVER w AS next_t, lead(n) OVER w AS next_n,
                     lead(building) OVER w AS next_b, lead(tag) OVER w AS next_tag
              FROM changes WINDOW w AS (PARTITION BY unit ORDER BY t)
            )
            SELECT unit,building,t,next_t FROM links
            WHERE n=1 AND next_n=1 AND tag='garrisoned' AND next_tag='ungarrisoned'
                  AND building=next_b AND t<next_t AND unit IS NOT NULL
            ORDER BY t,unit
        ''', [end]).fetchall()
        if on_pairs is not None:
            on_pairs(game['match'], pairs)
        inside = [p for p in pairs if bracket(p[2],p[3])]
        # Require a same-object construction event and an explicit cancel command,
        # as well as the source's transient lifecycle and matching owner.
        cancelled = db.execute('''
            SELECT DISTINCT e.id,e.ownerId,e."sage:creationTime",c.worldTime,e."sage:deletionTime"
            FROM entities e
            JOIN events a ON e.id=a.subjectEntity AND a.tag='underConstruction'
                         AND a.worldTime=e."sage:creationTime"
            JOIN commands c ON c."sage:modelType"='cancelbuild' AND list_contains(c.unitIds,e.id)
                            AND c.issuer=e.ownerId
            WHERE e."sage:modelType"='BuildingEntity' AND e."sage:ductType"='Transient'
              AND NOT e.doppleFlag AND e.ownerId IN (1,2)
              AND e."sage:creationTime"<=c.worldTime AND c.worldTime<=e."sage:deletionTime"
              AND e."sage:deletionTime"<? ORDER BY 3,1
        ''', [end]).fetchall()
        examples = []
        for unit, owner, start, cancel, stop in cancelled:
            window = bracket(start,stop)
            if window:
                examples.append(dict(entity=unit,player=owner,frames_ms=window,start_ms=start,
                                     cancel_ms=cancel,removed_ms=stop))
        return dict(match=game['match'],minutes=game['minutes'],paired=len(pairs),
                    between_frames=len(inside),between_frames_under_1s=sum(b-a<1000 for _,_,a,b in inside),
                    cancel_examples=examples)


def source_games(folder):
    games = json.loads(Path(__file__).with_name('analysis_probe_result.json').read_text())['measured']
    games = [x for x in games if x['minutes'] in (30,60)]
    by_hash = {x['sha256']:x for x in games}
    sources = {}
    for path in folder.glob('*.zip'):
        if any(path.name == x['match']+'.zip' or
               path.name.startswith((x['match']+'_','aoe-tok-'+x['match']+'-')) for x in games):
            sources[sha256(path.read_bytes()).hexdigest()] = path
    if by_hash.keys()-sources.keys():
        raise FileNotFoundError('Missing or changed source zips: '+str(by_hash.keys()-sources.keys()))
    return [(sources[h],g) for h,g in by_hash.items()]


def main(folder):
    rows = [examine(path,g) for path,g in source_games(folder)]
    counts = Counter()
    for row in rows:
        counts.update({k:row[k] for k in ['paired','between_frames','between_frames_under_1s']})
    print(json.dumps(dict(counts=dict(counts),matches=rows),indent=2))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
