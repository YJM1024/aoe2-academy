import sys, json
import numpy as np
from pathlib import Path
from PIL import Image
W=Path(__file__).resolve().parents[1]; ROOT=W.parents[3]
CAM=json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json'))['references'][:18]
i=int(sys.argv[1]); x,y,w,h=map(int,sys.argv[2:6]); z=int(sys.argv[6]); out=sys.argv[7]; cdir=Path(sys.argv[8]); pat=sys.argv[9]
ref=Image.open(ROOT/'playback/reference'/CAM[i]['path']).convert('RGB')
ours=Image.open(cdir/pat.format(n=f'{i+1:02d}')).convert('RGB')
a=ref.crop((x,y,x+w,y+h)).resize((w*z,h*z),Image.NEAREST); b=ours.crop((x,y,x+w,y+h)).resize((w*z,h*z),Image.NEAREST)
im=Image.new('RGB',(w*z*2+8,h*z),(255,0,0)); im.paste(a,(0,0)); im.paste(b,(w*z+8,0)); im.save(out)
la=np.asarray(ref.convert('L'),dtype=np.float32)[y:y+h,x:x+w]; lb=np.asarray(ours.convert('L'),dtype=np.float32)[y:y+h,x:x+w]
def hf(a): return float(np.abs(a[1:-1,1:-1]*4-a[:-2,1:-1]-a[2:,1:-1]-a[1:-1,:-2]-a[1:-1,2:]).mean())
print('ref hf %.2f cand hf %.2f  mean ref %.1f cand %.1f'%(hf(la),hf(lb),la.mean(),lb.mean()))
