#!/usr/bin/env python3
"""R31-TER-DATA (a): export DAT TerrainBlock blend_type / blend_priority for the 134 used terrain types.

Source: local AoE2 DE install DAT (empires2_x2_p1.dat), TerrainBlock.terrains[i] in DAT order.
Cross-checked against runtime world.terrainTypes (frame0 gostate) names and against
playback/assets/extracted/map/terrain-types.json (which currently lacks the two blend fields).

Output: out/terrain-blend-fields.json
"""
import json, sys, os, hashlib
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', '..', '..', '..'))
DAT = os.path.expanduser('~/Library/Application Support/Steam/steamapps/common/AoE2DE/AgeOfEmpires2Data/resources/_common/dat/empires2_x2_p1.dat')
sys.path.insert(0, os.path.join(ROOT, 'playback', 'assets', '.pydeps'))
from genieutils.datfile import DatFile

def main():
    dat = DatFile.parse(DAT)
    tb = dat.terrain_block
    rt = json.load(open(os.path.join(ROOT, 'playback/assets/extracted/map/terrain-types.json')))
    out = {
        'source': {
            'dat': DAT, 'datSha256': hashlib.sha256(open(DAT, 'rb').read()).hexdigest(),
            'datTerrainCount': len(tb.terrains), 'usedTerrainCount': len(rt),
            'fields': 'genieutils DatFile.terrain_block.terrains[i].blend_type / blend_priority',
            'note': 'DAT order index = runtime TerrainType id (verified: all 134 names + overlayMaskName equal)',
        },
        'types': [],
    }
    mism = []
    for i, r in enumerate(rt):
        d = tb.terrains[i]
        if d.name != r['name'] or (d.overlay_mask_name or None) != (r.get('overlayMaskName') or None):
            mism.append(i)
        out['types'].append({
            'index': i, 'name': r['name'], 'pictName': r.get('pictName'), 'overlayMaskName': r.get('overlayMaskName'),
            'blendType': int(d.blend_type), 'blendPriority': int(d.blend_priority),
            'drawLevel': r.get('drawLevel'), 'drawClass': r.get('drawClass'),
            'terrainToDraw': r.get('terrainToDraw'), 'resourceId': r.get('resourceId'),
        })
    out['source']['nameMismatchIndices'] = mism
    by = {}
    for t in out['types']:
        by.setdefault(t['blendType'], []).append(t['index'])
    out['blendTypeHistogram'] = {str(k): len(v) for k, v in sorted(by.items())}
    os.makedirs(os.path.join(os.path.dirname(__file__), '..', 'out'), exist_ok=True)
    p = os.path.join(os.path.dirname(__file__), '..', 'out', 'terrain-blend-fields.json')
    json.dump(out, open(p, 'w'), ensure_ascii=False, indent=1)
    print('wrote', os.path.normpath(p), 'types', len(out['types']), 'mismatch', mism, 'hist', out['blendTypeHistogram'])

if __name__ == '__main__':
    main()
