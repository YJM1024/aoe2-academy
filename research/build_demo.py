"""From the fixed SAGE sample to an MCAP and an offline browser data bundle."""
import argparse
import base64
import gzip
import json
from pathlib import Path
import duckdb
from mcap.reader import make_reader
from replay_probe import project, experiment, check, encode, NS_PER_MS, TOPIC

HERE = Path(__file__).resolve().parent


def build(folder):
    info, times, frames = project(folder)
    expected = json.loads((HERE / 'replay_probe_result.json').read_text())
    check(info['source_sha256'] == expected['source_sha256'], 'requires the documented single-match fixture')
    period = 15
    out = HERE / 'sample.mcap'
    metrics = experiment(out, times, frames, period)
    check(metrics['verified_windows'] == len(times), 'incomplete readback')
    with out.open('rb') as f:
        patches = [[msg.log_time // NS_PER_MS, json.loads(msg.data)]
                   for _, _, msg in make_reader(f, validate_crcs=True).iter_messages(topics=[TOPIC])]
    db = duckdb.connect(':memory:')
    for table in ['map', 'players', 'entities']:
        db.read_parquet(str(folder / (table + '.parquet'))).create_view(table)
    def query(sql):
        return db.execute(sql).fetchall()
    buildings = query('''SELECT DISTINCT masterId FROM entities WHERE "sage:modelType"='BuildingEntity'
                         AND ownerId IN (1,2) ORDER BY 1''')
    people = query('''SELECT "sage:windowId",id,currentAge,population,civilianPop,militaryPop,food,wood,gold,stone
                      FROM players WHERE id IN (1,2) ORDER BY 1,2''')
    check([(i, p) for i,p,*_ in people] == [(i,p) for i in range(len(times)) for p in (1,2)], 'player gaps')
    landscape = query('SELECT x,y,terrainType,elevationLevel FROM map ORDER BY y,x')
    check([(x,y) for x,y,*_ in landscape] == [(x,y) for y in range(120) for x in range(120)], 'map grid')
    # Every visual label is ours. The bundle contains no names, command text or game art.
    data = dict(patches=patches, buildings=[x for x, in buildings],
                map=[[a,b] for _,_,a,b in landscape],
                players=[row[2:] for row in people], period=period)
    blob = base64.b64encode(gzip.compress(encode(data), compresslevel=6, mtime=0)).decode()
    (HERE / 'sample.js').write_text('const localSample = "' + blob + '"\n')
    print(metrics)
    db.close()


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder', type=Path)
    build(ap.parse_args().folder)
