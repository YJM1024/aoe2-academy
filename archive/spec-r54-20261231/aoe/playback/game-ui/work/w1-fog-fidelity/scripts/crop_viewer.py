import json
from pathlib import Path
from PIL import Image
ROOT=Path('/Users/yangjunmin/dsh-workspaces/aoe')
d=json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json'))['references'][:18]
W=Path(__file__).resolve().parents[1]
crops=[]
for r in d:
    im=Image.open(ROOT/'playback/reference'/r['path']).convert('RGB')
    c=im.crop((0,905,200,1000)).resize((400,190))
    crops.append(c)
    c.save(W/'analysis'/f'viewer-ref-{r["id"]}.png')
sheet=Image.new('RGB',(400*3,190*6),(0,0,0))
for i,c in enumerate(crops):
    sheet.paste(c,((i%3)*400,(i//3)*190))
sheet.save(W/'analysis'/'viewer-refs-sheet.png')
