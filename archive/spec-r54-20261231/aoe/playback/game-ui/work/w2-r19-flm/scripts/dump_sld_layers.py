#!/usr/bin/env python3
"""Dump selected SLD frame layers to PNG (main/damage/player/shadow), read-only on game data."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, '/Users/yangjunmin/dsh-workspaces/aoe/playback/assetpack/scripts')
import sld
G=Path("/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/AgeOfEmpires2Data/resources/_common/drs/graphics")
OUT=Path('/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/w2-r19-flm/crops')
def dump(name, frame_indices):
    s=sld.parse_sld(G/(name+'.sld'))
    want=set(frame_indices)
    for out in sld.iter_pixels(s, layers=("main","shadow","player","damage")):
        f=out['frame']
        if f.i not in want: continue
        m=out['main']; d=out['damage']; p=out['player']; sh=out['shadow']
        if m is not None:
            rgb=Image.fromarray(m[:,:,:3]).convert('RGBA')
            bg=Image.new('RGBA', rgb.size, (40,90,40,255))
            bg.alpha_composite(rgb)
            bg.convert('RGB').save(OUT/f'{name}-f{f.i:02d}-main.png')
        if d is not None:
            Image.fromarray(d).save(OUT/f'{name}-f{f.i:02d}-damage.png')
            bg=Image.new('RGBA', (d.shape[1], d.shape[0]), (40,90,40,255)); bg.alpha_composite(Image.fromarray(d).convert('RGBA')); bg.convert('RGB').save(OUT/f'{name}-f{f.i:02d}-damage-on-green.png')
        if p is not None:
            Image.fromarray(p).save(OUT/f'{name}-f{f.i:02d}-player.png')
        if sh is not None:
            Image.fromarray(sh).save(OUT/f'{name}-f{f.i:02d}-shadow.png')
        print(name, f.i, 'main', None if m is None else m.shape, 'damage', None if d is None else d.shape, 'player', None if p is None else p.shape, 'shadow', None if sh is None else sh.shape)
if __name__=='__main__':
    name=sys.argv[1]; idx=[int(x) for x in sys.argv[2:]] or [0]
    dump(name, idx)
