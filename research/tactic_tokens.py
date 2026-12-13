"""Measure a compact, intentionally partial evidence format, and model call budgets.

Usage: python tactic_tokens.py may2026/index_train.jsonl zip_directory
Python 3.12, duckdb 2.0.1, tiktoken 0.14.0. No remote model is called.
"""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import duckdb
import tiktoken

ENC = tiktoken.get_encoding("o200k_base")
SEG = 300
EXAMPLE = ('[12:05–13:26|P1→P2|压塔候选|中等] 12:05 主金外起地基，12:36 塔完成，'
           '5 名采金者离开。13:26 已转伐木。支持主金受压，不能按 5×50 秒算闲置；'
           '背金、库存和其他采金者仍需核对。进攻方若想追加第二座塔，应先确认替代金源与回防压力。'
           '证据 B48/B54/S51；反例是防守方原计划转木。\n')


def tokens(text):
    return len(ENC.encode_ordinary(text))


def compact(lines):
    """Keep numerical IDs for drill-down via source match and time. Avoid repeated prefixes."""
    groups = defaultdict(list)
    for sec, key, payload in sorted(lines):
        fields = payload.split()
        if key == 'B':
            # Millisecond + side + stage is the index for retrieving the unabridged rows.
            side, uid, kind, x, y, phase, tick = fields
            groups[(sec,key,side,phase,tick)].append((uid,kind,x,y))
        elif key in ('W','U'):
            side,area,kind,n = fields
            groups[(sec,key,side,area)].append(kind+'='+n)
        else:
            yield f'{sec} {key} {payload}\n'
    for (sec,key,*rest), values in groups.items():
        if key != 'B':
            yield f'{sec} {key} {" ".join(rest)} {" ".join(values)}\n'
            continue
        side,phase,tick=rest
        if len(values) < 4:
            for uid,kind,x,y in values:
                yield f'{tick} B {side} {phase} {uid} {kind} {x} {y}\n'
        else:
            hist = Counter(v[1] for v in values)
            counts = ' '.join(f'{k}={n}' for k,n in sorted(hist.items()))
            bbox = []
            for col in (2,3):
                coord = [int(v[col]) for v in values if v[col] != '?']
                bbox.extend([min(coord),max(coord)] if coord else ['?','?'])
            yield f'{tick} BG {side} {phase} {" ".join(map(str,bbox))} {counts}\n'


def budget(evidence, minutes):
    # Planning assumptions. All calls count; hidden reasoning, retries and image inputs excluded.
    s = minutes // 5
    extra = round(evidence * .25)
    notes = 1600*6 + 2300*(s-6)
    report = {30:4000, 60:7000}[minutes]
    calls = {
        'segments': [evidence+extra+2000*s, notes],
        'synthesis': [notes+2000, report],
        'audit': [evidence+extra+notes+report+1000*s, 300*s]
    }
    return dict(stages_input_output=calls,
                total_input_output=[sum(vals) for vals in zip(*calls.values())])


def measure(path, record, minutes, *, on_tracks=None):
    horizon = minutes * 60000
    with TemporaryDirectory() as tmp, duckdb.connect(':memory:') as db, ZipFile(path) as z:
        db.execute("SET threads=3")
        for table in ['world', 'players', 'entities', 'events', 'commands']:
            f = Path(tmp) / (table + '.parquet')
            f.write_bytes(z.read(f.name))
            db.read_parquet(str(f)).create_view(table)

        def rows(q):
            return db.execute(q.replace('HORIZON', str(horizon))).fetchall()

        assert rows('select max(time) from world')[0][0] >= horizon-1500
        assert rows('select distinct id from players order by 1') == [(0,), (1,), (2,)]
        # A one-match trial format. Each line starts with a game second and a track code.
        tracks = defaultdict(list)
        def add(t, code, *values):
            assert 0 <= t < minutes * 60
            tracks[t // SEG].append((t, code, ' '.join('?' if a is None else str(a) for a in values)))

        # Last available observation in each 15 s bin. Position rows use a 30 s grid.
        rows('''CREATE TEMP TABLE obs AS SELECT time t, "sage:windowId" w FROM world
                WHERE time<HORIZON QUALIFY row_number() OVER
                (PARTITION BY time//15000 ORDER BY time DESC)=1''')
        for r in rows('''SELECT t//1000,id,currentAge::int,population::int,maxPop::int,
                       civilianPop::int,militaryPop::int,food::int,wood::int,gold::int,stone::int
                       FROM players JOIN obs ON "sage:windowId"=w WHERE id>0'''):
            add(r[0], 'S', *r[1:])

        for r in rows('''WITH u AS (SELECT t//1000 sec,ownerId p,refMasterId base,
                    CASE WHEN refMasterId=83 THEN masterId ELSE refMasterId END k,
                    floor(worldX/20)::int+10*floor(worldY/20)::int zone
                    FROM entities JOIN obs ON "sage:windowId"=w WHERE ownerId in (1,2)
                    AND (t//15000)%2=1 AND NOT doppleFlag AND "sage:modelType"='CombatEntity'
                    AND "sage:ductType" IN ('Created','Updated'))
                    SELECT sec,p,IF(base=83,'W','U') code,IF(base=83,-1,zone) area,
                    k,count(*) n FROM u GROUP BY ALL ORDER BY ALL'''):
            # W = villager role code. U = all other combat-class entities, including livestock.
            add(r[0], r[2], r[1], r[3], r[4], r[5])

        # Group construction stages separately. Retain raw entity and coordinates by reference.
        for r in rows('''WITH b AS (SELECT id,first(refMasterId ORDER BY "sage:windowId") k
                    FROM entities WHERE NOT doppleFlag AND "sage:modelType"='BuildingEntity' GROUP BY id)
                    SELECT worldTime//1000,subjectPlayerId,subjectEntity,b.k,
                    round(worldX)::int,round(worldY)::int,
                    CASE tag WHEN 'underConstruction' THEN '+' ELSE '=' END,worldTime
                    FROM events e LEFT JOIN b ON e.subjectEntity=b.id
                    WHERE worldTime<HORIZON AND subjectPlayerId IN (1,2)
                    AND "sage:modelType"='lifeCycle' AND tag IN ('underConstruction','constructed')'''):
            add(r[0], 'B', *r[1:])

        for r in rows('''SELECT worldTime//1000,subjectPlayerId,techId,tag
                    FROM events WHERE worldTime<HORIZON AND "sage:modelType"='techStatus' '''):
            add(r[0], 'T', *r[1:])
        for r in rows('''SELECT worldTime//1000,subjectPlayerId,resourceType,resourceAmount,goldAmount
                    FROM events WHERE worldTime<HORIZON AND "sage:modelType"='marketTransaction' '''):
            add(r[0], 'M', *r[1:])
        # Combat/contact and garrison summaries per 15 s and 15x15 area, no attribution of intent.
        for r in rows('''SELECT (worldTime//15000)*15,subjectPlayerId,objectPlayerId,
                    floor(worldX/15)::int+10*floor(worldY/15)::int zone,
                    countif("sage:modelType"='damage'),countif("sage:modelType"='death'),
                    countif(tag='garrisoned'),countif(tag='ungarrisoned')
                    FROM events WHERE worldTime<HORIZON AND
                    (("sage:modelType" IN ('damage','death') AND subjectPlayerId IN (1,2)
                    AND objectPlayerId IN (1,2)) OR "sage:modelType"='garrison') GROUP BY ALL'''):
            add(r[0], 'F', *r[1:])
        # Command histogram includes unknown commands. No individual move orders are submitted.
        actions = defaultdict(list)
        for sec,p,kind,num in rows('''SELECT (worldTime//15000)*15, issuer, "sage:modelType",count(*)
                        FROM commands WHERE worldTime<HORIZON GROUP BY ALL ORDER BY ALL'''):
            actions[sec,p].append(kind+'='+str(num))
        for (sec,p), kinds in actions.items():
            add(sec, 'C', p, *kinds)
        for r in rows('''SELECT (t//15000)*15,ownerId,refMasterId,count(*) FROM
                       (SELECT time t,ownerId, refMasterId FROM entities JOIN world USING("sage:windowId")
                       WHERE ownerId IN (1,2) AND "sage:modelType"='CombatEntity' AND NOT doppleFlag
                       AND "sage:ductType"='Created' AND time<HORIZON) GROUP BY ALL'''):
            add(r[0], 'N', *r[1:])

        if on_tracks is not None:
            on_tracks(tracks)
        sections = []
        for i in range(minutes//5):
            parts = defaultdict(list)
            for t, key, line in sorted(tracks[i]):
                if key == 'B':
                    line = line.rsplit(' ',1)[0]
                parts[key].append(f'{t} {key} {line}\n')
            parts = {k:tokens(''.join(v)) for k,v in sorted(parts.items())}
            small = tokens(''.join(compact(tracks[i])))
            sections.append({'start_min': i*5, 'by_track':parts, 'tokens':sum(parts.values()),
                             'compact':small})
        counts = {table:rows('select count(*) from '+table+' where worldTime<HORIZON')[0][0]
                  for table in ('commands','events')}
    e = sum(s['tokens'] for s in sections)
    small = sum(s['compact'] for s in sections)
    return dict(game=record['gameName'], duration_ms=record['durationMs'], map=record['mapName'],
                minutes=minutes, source_sha256=sha256(path.read_bytes()).hexdigest(),
                counts=counts, sections=sections, evidence_tokens=e,compact_tokens=small,
                compact_first_30=sum(s['compact'] for s in sections[:6]),
                plan=budget(small,minutes) if minutes in (30,60) else None,
                first_30_tokens=sum(s['tokens'] for s in sections[:6]))


def choose(index):
    with index.open() as f:
        games = [g for g in map(json.loads, f) if g['mapName']=='arabia' and len(g['players'])==2]
    for m in (30,60):
        yield from ((m,g) for g in sorted([g for g in games if g['durationMs'] >= m*60000],
                                           key=lambda g:g['durationMs'])[:3])


def sample_archive(folder, game_name):
    """Accept upstream names and unambiguous, locally shortened SAGE archive names."""
    standard = folder / (game_name + '.parquet.zip')
    if standard.is_file():
        return standard
    number = game_name.split('_')[0]
    short = folder / (number + '.zip')
    if short.is_file():
        return short
    aliases = list(folder.glob('aoe-tok-' + number + '-*.zip'))
    if len(aliases) != 1:
        raise FileNotFoundError(f'Expected {standard.name} or a unique local equivalent')
    return aliases[0]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('index', type=Path)
    p.add_argument('folder', type=Path)
    args = p.parse_args()
    games = []
    for m, g in choose(args.index):
        name = g['gameName']
        file = sample_archive(args.folder, name)
        games.append(measure(file, g, m))
    medians = {}
    for m in (30,60):
        evidence = median(g['compact_tokens'] for g in games if g['minutes']==m)
        medians[m] = dict(compact_tokens=evidence,plan=budget(evidence,m))
    print(json.dumps(dict(encoding=ENC.name, card_example=EXAMPLE, example_tokens=tokens(EXAMPLE),
                          medians=medians, matches=games), indent=2,ensure_ascii=False))


if __name__=='__main__':
    main()
