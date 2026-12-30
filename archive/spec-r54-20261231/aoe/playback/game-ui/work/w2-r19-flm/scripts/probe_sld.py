#!/usr/bin/env python3
"""Probe stock SLD structure for burned / barracks sprites (read-only)."""
import sys, json
from pathlib import Path
sys.path.insert(0, '/Users/yangjunmin/dsh-workspaces/aoe/playback/assetpack/scripts')
import sld
G=Path("/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/AgeOfEmpires2Data/resources/_common/drs/graphics")
names=sys.argv[1:]
for n in names:
    s=sld.parse_sld(G/(n+'.sld'))
    print('==',n,'frames=',len(s.frames),'bytes=',s.size)
    for f in s.frames[:20]:
        print('  f%02d %dx%d hot=(%d,%d) mask=0x%02x unk=%d fidx=%d layers=%s' % (f.i,f.width,f.height,f.hotspot_x,f.hotspot_y,f.mask,f.unknown,f.frame_index,{sld.LAYER_NAMES[k]:v.n_blocks for k,v in f.layers.items()}))
    if len(s.frames)>20: print('  ...', len(s.frames)-20,'more')
