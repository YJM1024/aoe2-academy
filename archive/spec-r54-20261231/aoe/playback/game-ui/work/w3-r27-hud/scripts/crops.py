import json, sys
from pathlib import Path
from PIL import Image
ROOT=Path('/Users/yangjunmin/dsh-workspaces/aoe'); WORK=Path(__file__).resolve().parent.parent
refs=json.loads((ROOT/'playback/engine-spec/camera/reference-cameras.json').read_text())['references'][:18]
SHOTS=ROOT/'playback/game-ui/work/w5-r26-promotion-gate/shots/new'; REFS=ROOT/'playback/reference'
OUT=WORK/'analysis/views'; OUT.mkdir(parents=True, exist_ok=True)
def crop(hid, box, scale, name):
    i=int(hid.split('-')[1])-1
    A=Image.open(REFS/refs[i]['path']).convert('RGB').crop(box)
    B=Image.open(SHOTS/f'new-{hid}.png').convert('RGB').crop(box)
    w,h=A.size
    A2=A.resize((w*scale,h*scale), Image.NEAREST); B2=B.resize((w*scale,h*scale), Image.NEAREST)
    gap=8
    C=Image.new('RGB',(w*scale*2+gap,h*scale),(255,0,255))
    C.paste(A2,(0,0)); C.paste(B2,(w*scale+gap,0)); C.save(OUT/name)
    return C.size
specs={
 'topleft_log': ((0,150,336,560), 2),
 'topleft_idleicons': ((0,40,360,130), 3),
 'bottomleft_controls': ((0,884,256,1080), 3),
 'bl_watch_row': ((15,912,205,950), 5),
 'playerlist_right': ((1550,676,1920,905), 2),
 'pl_rows': ((1560,720,1916,892), 3),
 'minimap': ((1490,880,1920,1080), 2),
 'bottom_bar': ((900,1030,1500,1080), 2),
 'bottomcenter_panel': ((256,884,900,1080), 2),
 'bc_leftcol': ((256,925,400,1040), 4),
 'topbar': ((0,0,1920,48), 1),
}
for hid in ['hd-01','hd-11','hd-18']:
    for k,(box,s) in specs.items():
        crop(hid, box, s, f'{k}-{hid}-ref-our.png')
print('done', len(list(OUT.glob('*.png'))))
