#!/usr/bin/env python3
"""Crop montage helper.
Usage: crop.py OUT.png BOX=x0,y0,x1,y1 SCALE=2 TAG[:tag2...] [IDS=01,09,18] [ROWS=ref,base] [LABELS=1]
Rows default: ref (from playback/reference), then each tag from shots/<tag>/<tag>-hd-XX.png.
"""
import sys, json
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe'); WORK = ROOT / 'playback/game-ui/work/w3-r19-hud'
out = Path(sys.argv[1]); kv = dict(a.split('=', 1) for a in sys.argv[2:])
box = tuple(int(v) for v in kv['BOX'].split(',')); scale = float(kv.get('SCALE', 1)); ids = kv.get('IDS', '01').split(',')
tags = kv.get('TAG', 'base').split(',')
refs = {r['id']: r['path'] for r in json.loads((ROOT / 'playback/engine-spec/camera/reference-cameras.json').read_text())['references'][:18]}
w = int((box[2] - box[0]) * scale); h = int((box[3] - box[1]) * scale); pad = 16
imgs = []
for i in ids:
    if i not in refs: raise SystemExit('bad id ' + i)
    r = Image.open(ROOT / 'playback/reference' / refs[i]).convert('RGB').crop(box).resize((w, h), Image.LANCZOS)
    imgs.append([r] + [Image.open(WORK / 'shots' / t / f'{t}-hd-{i}.png').convert('RGB').crop(box).resize((w, h), Image.LANCZOS) for t in tags])
cols = len(imgs); rows = 1 + len(tags)
W = cols * w + (cols + 1) * 4; H = rows * (h + pad) + 4
canvas = Image.new('RGB', (W, H), (30, 30, 30)); d = ImageDraw.Draw(canvas)
for c, i in enumerate(ids):
    for ri in range(rows):
        x = c * (w + 4) + 2; y = ri * (h + pad) + 2
        canvas.paste(imgs[c][ri], (x, y))
        lab = ('REF ' if ri == 0 else (tags[ri - 1] + ' ')) + 'hd-' + i
        d.rectangle([x, y, x + 8 * len(lab) + 6, y + 14], fill=(0, 0, 0)); d.text((x + 3, y + 1), lab, fill=(255, 255, 0))
out.parent.mkdir(parents=True, exist_ok=True); canvas.save(out)
print(out, canvas.size)
