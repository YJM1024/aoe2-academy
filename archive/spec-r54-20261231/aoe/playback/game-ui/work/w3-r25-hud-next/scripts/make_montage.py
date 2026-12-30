#!/usr/bin/env python3
"""W3-R24 figure builder: REF (official capture) | BASE (same-env) | CAND stacked crops for key frames.
Reads shots/base, shots/cand (results/r24-capture.json) and playback/engine-spec/camera/reference-cameras.json.
Writes results/figs/<frame>-bottomrow.png (2x zoom) and results/figs/<frame>-scoretable.png."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe')
WORK = ROOT / 'playback/game-ui/work/w3-r24-hud-repair'
FIGS = WORK / 'results/figs'; FIGS.mkdir(parents=True, exist_ok=True)
refs = json.loads((ROOT / 'playback/engine-spec/camera/reference-cameras.json').read_text())['references'][:18]
REF = {f'hd-{i+1:02d}': ROOT / 'playback/reference' / r['path'] for i, r in enumerate(refs)}
STATE = {'hd-01': 'PLAYING (real CDP click, playing=true, speed=1)', 'hd-04': 'PLAYING (real CDP click, playing=true, speed=1)', 'hd-09': 'PAUSED (playing=false, speed=1)'}
try:
    FONT = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 22)
    FONTS = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 16)
except Exception:
    FONT = ImageFont.load_default(22); FONTS = ImageFont.load_default(14)

def strip(img, box, zoom, label, sub):
    x0, y0, x1, y1 = box
    c = img.crop(box).convert('RGB')
    c = c.resize(((x1 - x0) * zoom, (y1 - y0) * zoom), Image.LANCZOS)
    out = Image.new('RGB', (c.width + 150, c.height + 44), (18, 18, 22))
    out.paste(c, (150, 44))
    d = ImageDraw.Draw(out)
    d.text((10, 8), label, fill=(255, 214, 92), font=FONT)
    d.text((10, 36) if len(sub) < 58 else (10, 36), sub[:70], fill=(210, 214, 222), font=FONTS)
    return out

def build(fid, tag, box, zoom, title):
    img_ref = Image.open(REF[fid]).convert('RGB')
    img_base = Image.open(WORK / 'shots/base' / f'base-{fid}.png').convert('RGB')
    img_cand = Image.open(WORK / 'shots/cand' / f'cand-{fid}.png').convert('RGB')
    rows = [
        strip(img_ref, box, zoom, f'{fid}  REFERENCE (official capture)', 'reference/game/' + REF[fid].name),
        strip(img_base, box, zoom, f'{fid}  BASE  d8baf5bb  same-env', 'shots/base/base-' + fid + '.png'),
        strip(img_cand, box, zoom, f'{fid}  CAND  ccf4f90c  same-env', 'shots/cand/cand-' + fid + '.png'),
    ]
    W = max(r.width for r in rows); H = sum(r.height for r in rows) + 46
    out = Image.new('RGB', (W, H), (10, 10, 12))
    y = 46
    for r in rows:
        out.paste(r, (0, y)); y += r.height
    d = ImageDraw.Draw(out)
    d.text((10, 10), title, fill=(255, 255, 255), font=FONT)
    p = FIGS / f'{fid}-{tag}.png'
    out.save(p)
    print(p.name, out.size)

for fid in ['hd-01', 'hd-04', 'hd-09']:
    build(fid, 'bottomrow', (0, 968, 690, 1080), 2, f'W3-R24  {fid}  bottom transport row  |  {STATE[fid]}')
for fid in ['hd-01', 'hd-09']:
    build(fid, 'scoretable', (250, 862, 700, 992), 2, f'W3-R24  {fid}  left score table  |  {STATE[fid]}')
