# HUD check: does the world-canvas post-pass change any pixel in HUD-covered regions?
# The HUD is DOM/canvas overlays on top of #map; we compare candidate (fog on) vs ?distfog=0 in the
# functional HUD rectangles from app.css / index.html (top bar, bottom control bar, right panels, minimap).
import numpy as np, json
from PIL import Image
from pathlib import Path
W=Path(__file__).resolve().parent.parent/'shots/cand'
# HUD rectangles (x0,y0,x1,y1) as laid out at 1920x1080 (from public/app.css positions)
HUD={'top_bar':(0,0,1920,48),'bottom_control':(0,1012,1920,1080),'minimap':(1555,891,1904,1079),
     'right_selpanel':(1556,0,1920,890),'left_panel':(0,0,340,1080)}
# NOTE: these rectangles overlap world canvas; the visible result is what the screenshot shows.
out={}
for i in range(1,19):
    hid=f'hd-{i:02d}'
    A=np.asarray(Image.open(W/f'cand-{hid}.png').convert('RGB'),dtype=np.int16)
    B=np.asarray(Image.open(W/f'off-cand-{hid}.png').convert('RGB'),dtype=np.int16)
    d=np.abs(A-B).max(axis=2)>0
    out[hid]={k: dict(changed=int(d[y0:y1,x0:x1].sum()), total=int((y1-y0)*(x1-x0)),
                      frac=round(float(d[y0:y1,x0:x1].mean()),4)) for k,(x0,y0,x1,y1) in HUD.items()}
print(json.dumps(out,indent=1)[:1500])
agg={k: float(np.mean([out[h][k]['frac'] for h in out])) for k in HUD}
print('AGG',agg)
(Path(__file__).resolve().parent.parent/'results/hudcheck-df.json').write_text(json.dumps(dict(rects=HUD,frames=out,aggregate=agg),indent=1))
