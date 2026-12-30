#!/usr/bin/env python3
"""R34 fogfix: decode the scene visibility blocks for selected frames and count the
low-15-bit (current visible) / high-15-bit (explored) player masks, to check the server
fogGrid() half-to-class mapping and the client decode path against the corrected evidence.
Read-only on playback/scene. Writes evidence/vis_decode.json under work/r34/fogfix.
"""
import json, sys, os
sys.path.insert(0, '/Users/yangjunmin/dsh-workspaces/aoe/playback/scene/scripts')
from scene_reader import Scene
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'evidence', 'vis_decode.json')
scene = Scene('/Users/yangjunmin/dsh-workspaces/aoe/playback/scene/samples/short-extra-fast', validate=False)
frames = [1441, 1480, 6316, 6335, 7419]
POL = {'union': 0x1fe, 'p1': 0x2, 'team1': 0x1e}
res = {'schema': 'r34-fogfix/vis-decode/1', 'frames': {}, 'notes': []}
bad = 0
for f in frames:
    vals = scene.visibility_at(f)
    assert len(vals) == 14400
    r = {'n': len(vals)}
    for name, mask in POL.items():
        vis = exp = both = none = 0
        lo_set_exp0 = 0
        for v in vals:
            lo = v & 0x7fff; hi = (v >> 16) & 0x7fff
            vv = (lo & mask) != 0; ee = (hi & mask) != 0
            if vv: vis += 1
            if ee: exp += 1
            if vv and ee: both += 1
            if ee and not vv: none += 1
            if vv and not ee: lo_set_exp0 += 1
        # class counts exactly as server fogGrid does: visible=low half else explored=high half else 0
        cls = {0: 0, 1: 0, 2: 0}
        for v in vals:
            lo = v; hi = (v >> 16) & 0x7fff
            c = 2 if ((v & 0x7fff) & mask) else (1 if (hi & mask) else 0)
            cls[c] += 1
        swapped = {0: 0, 1: 0, 2: 0}
        for v in vals:
            lo = v & 0x7fff; hi = (v >> 16) & 0x7fff
            c = 2 if ((hi & mask)) else (1 if (lo & mask) else 0)
            swapped[c] += 1
        r[name] = {'visible_low': vis, 'explored_high': exp, 'visible_and_explored': both,
                   'explored_not_visible': none, 'visible_not_explored': lo_set_exp0,
                   'server_class_counts': {str(k): v for k, v in cls.items()},
                   'swapped_class_counts': {str(k): v for k, v in swapped.items()}}
        if lo_set_exp0: bad += 1
    # bit0 / bit15 constants
    r['bit0_lo_set'] = sum(1 for v in vals if v & 0x1)
    r['bit15_hi_set'] = sum(1 for v in vals if (v >> 31) & 1)
    r['bit15_lo_set'] = sum(1 for v in vals if (v >> 15) & 1)
    res['frames'][str(f)] = r
res['visible_without_explored_cells_total'] = bad
print(json.dumps(res, ensure_ascii=False))
with open(OUT, 'w') as fp: json.dump(res, fp, ensure_ascii=False, indent=1)
