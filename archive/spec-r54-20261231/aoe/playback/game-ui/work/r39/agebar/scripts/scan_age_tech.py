#!/usr/bin/env python3
"""Block-at-once scan of scene.bin for MakeTechAction rows whose techId is an age tech (101/102/103).
Decodes each 64-frame block with scene_reader.decode_block (no per-frame row rebuild),
then emits per (owner,tech) frame series of startTime/researchProgress/state and a summary.

Outputs: results/age-tech-series.json, results/age-tech-summary.json
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, '../../../../../scene/scripts')))
import scene_reader as SR

SCENE = os.path.normpath(os.path.join(HERE, '../../../../../scene/samples/short-extra-fast'))
OUT = os.path.normpath(os.path.join(HERE, '../results'))
AGE_TECHS = {101, 102, 103}
os.makedirs(OUT, exist_ok=True)

s = SR.SceneLight(SCENE, validate_sections=True)
ft = s.frame_times()
frames = len(ft)
ids = s.ids
series = {}
for bi, b in enumerate(s.manifest['blocks']):
    raw = s._read_gz(b['offset'], b['length'], b['rawLength'], b['sha256'])
    blk = SR.decode_block(raw)  # list of dict idx->row
    for local, internal in enumerate(blk):
        f = b['startFrame'] + local
        if f >= frames: break
        for idx, x in internal.items():
            pa = x.get('productionAction')
            if not pa or pa.get('model') != 'MakeTechAction':
                continue
            fl = pa.get('fields') or {}
            if isinstance(fl, (bytes, bytearray)):
                fl = json.loads(fl.decode('utf-8'))
            elif isinstance(fl, str):
                fl = json.loads(fl)
            tid = fl.get('techId')
            if tid not in AGE_TECHS:
                continue
            owner = x['ownerId']
            key = '%d:%d' % (owner, tid)
            series.setdefault(key, []).append({
                'frame': f, 'ms': ft[f], 'entityId': ids[idx], 'masterId': x['masterId'],
                'startTime': fl.get('startTime'), 'researchProgress': fl.get('researchProgress'),
                'state': fl.get('state'), 'targetId': fl.get('targetId'), 'target2Id': fl.get('target2Id'),
                'type': fl.get('type')})
    print('block', bi, 'done', flush=True)

with open(os.path.join(OUT, 'age-tech-series.json'), 'w') as fh:
    json.dump(series, fh)

summary = {}
for key, recs in series.items():
    fp0 = recs[0]['researchProgress']; fp1 = recs[-1]['researchProgress']
    t0 = recs[0]['ms']; t1 = recs[-1]['ms']
    summary[key] = {
        'firstFrame': recs[0]['frame'], 'lastFrame': recs[-1]['frame'],
        'firstMs': t0, 'lastMs': t1, 'nFrames': len(recs),
        'firstProgress': fp0, 'lastProgress': fp1,
        'progressPerSecond': (fp1 - fp0) / ((t1 - t0) / 1000.0) if t1 > t0 else None,
        'startTimes': sorted(set(r['startTime'] for r in recs)),
        'states': sorted(set(r['state'] for r in recs)),
        'entityIds': sorted(set(r['entityId'] for r in recs)),
        'masterIds': sorted(set(r['masterId'] for r in recs)),
    }
with open(os.path.join(OUT, 'age-tech-summary.json'), 'w') as fh:
    json.dump(summary, fh, indent=1)
print(json.dumps(summary, indent=1))
print('series keys', sorted(series.keys()))
