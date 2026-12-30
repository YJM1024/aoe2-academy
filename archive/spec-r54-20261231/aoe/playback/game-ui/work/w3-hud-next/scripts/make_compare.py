#!/usr/bin/env python3
"""Build before/after/reference comparison crops for W3-HUD-NEXT (frame 09; all 18 frames share the same HUD layout)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe')
WORK = ROOT / 'playback/game-ui/work/w3-hud-next'
OUT = WORK / 'results'; OUT.mkdir(exist_ok=True)
REF = Image.open(ROOT / 'playback/reference/game/09-mid-castle-world368s.png').convert('RGB')
def shot(sub, tag='09'):
    return Image.open(WORK / f'shots/{sub}/{sub}-hd-{tag}.png').convert('RGB')
BASE = shot('base'); MM = shot('mm'); CTL = shot('ctl'); ALL = shot('all')
def font(sz):
    for p in ('/System/Library/Fonts/Supplemental/Arial Bold.ttf', '/System/Library/Fonts/Supplemental/Arial.ttf'):
        try: return ImageFont.truetype(p, sz)
        except Exception: pass
    return ImageFont.load_default()

def grid(tiles, labels, cols, scale, pad=14, lab=30, gap=8, out=None):
    """tiles: list of (Image, (x0,y0,x1,y1)); labels: list of str; cols: number of columns."""
    rows = (len(tiles) + cols - 1) // cols
    w = (tiles[0][1][2] - tiles[0][1][0]) * scale; h = (tiles[0][1][3] - tiles[0][1][1]) * scale
    W = cols * w + (cols + 1) * pad + (cols - 1) * gap; H = rows * (h + lab + 8) + (rows + 1) * pad + (rows - 1) * gap
    im = Image.new('RGB', (W, H), (24, 24, 24)); d = ImageDraw.Draw(im); f = font(17)
    for i, ((src, box), txt) in enumerate(zip(tiles, labels)):
        r, c = divmod(i, cols); x = pad + c * (w + gap + pad); y = pad + r * (h + lab + 8 + gap + pad)
        d.text((x, y), txt, fill=(255, 235, 170), font=f)
        crop = src.crop(box).resize((w, h), Image.LANCZOS); im.paste(crop, (x, y + lab))
    if out: im.save(OUT / out)
    return im

# 1) whole minimap ROI: reference / default (R12) / candidate ?hudnext=minimap, 2x, stacked vertically
box = (1490, 880, 1920, 1080); s = 2
tiles = [(REF, box), (BASE, box), (MM, box)]
labels = ['REFERENCE (09-mid-castle-world368s)', 'R12 DEFAULT (isolated copy, byte-identical to prod live18)', 'CANDIDATE ?hudnext=minimap (original Minimap* assets)']
rows = []
imgs = [t[0].crop(t[1]).resize(((box[2]-box[0])*s, (box[3]-box[1])*s), Image.LANCZOS) for t in tiles]
W = imgs[0].width; H = sum(i.height for i in imgs) + 3*34 + 16
canvas = Image.new('RGB', (W, H), (24, 24, 24)); d = ImageDraw.Draw(canvas); f = font(19); y = 6
for lab, i in zip(labels, imgs):
    d.text((10, y), lab, fill=(255, 235, 170), font=f); y += 30; canvas.paste(i, (0, y)); y += i.height + 4
canvas.save(OUT / 'compare-minimap-09.png')

# 2) corner detail: 4 sockets x [ref, default, candidate], 4x
corners = [('TL <= MinimapFlareDisabled', (1552, 908, 1612, 968)), ('TR <= MinimapPlayerStatsNormal', (1848, 908, 1908, 968)),
           ('BL <= globe: NO source asset (left empty)', (1538, 1004, 1616, 1076)), ('BR <= MinimapFilterAllNormal', (1848, 1004, 1908, 1064))]
tiles = []; labels = []
for name, b in corners:
    z = 4
    for tag, src in (('ref', REF), ('default', BASE), ('cand', MM)):
        tiles.append((src, b)); labels.append(f'{name} | {tag}')
grid(tiles, labels, 3, 4, out='compare-minimap-corners-09.png')

# 3) bottom-left controls: ref / default / candidate ?hudnext=controls, 2x
box = (0, 884, 256, 1080); s = 2
imgs = [src.crop(box).resize(((box[2]-box[0])*s, (box[3]-box[1])*s), Image.LANCZOS) for src in (REF, BASE, CTL)]
labels = ['REFERENCE (09)', 'R12 DEFAULT', 'CANDIDATE ?hudnext=controls']
W = imgs[0].width; H = sum(i.height for i in imgs) + 3*34 + 16
canvas = Image.new('RGB', (W, H), (24, 24, 24)); d = ImageDraw.Draw(canvas); f = font(17); y = 6
for lab, i in zip(labels, imgs):
    d.text((10, y), lab, fill=(255, 235, 170), font=f); y += 28; canvas.paste(i, (0, y)); y += i.height + 4
canvas.save(OUT / 'compare-controls-09.png')

# 4) label / checkbox / dropdown zoom: ref, default, candidate, 4x
box = (14, 915, 200, 1012)
tiles = [(REF, box), (BASE, box), (CTL, box)]
grid(tiles, ['REFERENCE (09)', 'R12 DEFAULT', 'CANDIDATE ?hudnext=controls'], 1, 4, out='compare-controls-rowtop-09.png')

# 5) combined candidate ?hudnext=all zoom
tiles = [(REF, (1490, 880, 1920, 1080)), (ALL, (1490, 880, 1920, 1080))]
grid(tiles, ['REFERENCE (09)', 'CANDIDATE ?hudnext=all'], 1, 1, out='compare-all-minimap-09.png')
tiles = [(REF, (0, 884, 256, 1080)), (ALL, (0, 884, 256, 1080))]
grid(tiles, ['REFERENCE (09)', 'CANDIDATE ?hudnext=all'], 1, 1, out='compare-all-controls-09.png')
print('written', sorted(p.name for p in OUT.glob('compare-*.png')))
