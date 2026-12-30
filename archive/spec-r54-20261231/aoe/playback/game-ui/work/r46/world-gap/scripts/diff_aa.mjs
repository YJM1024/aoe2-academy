// R46-world-gap: pixel diff between two 1920x1080 PNG shot sets (reads via python Pillow helper).
import { execFileSync } from 'node:child_process';
const PY = '/Users/yangjunmin/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/bin/python3';
const work = new URL('..', import.meta.url).pathname;
const aDir = process.argv[2] || 'shots/comp', bDir = process.argv[3] || 'shots/aa';
const code = [
  'import sys,json,glob,os',
  'from PIL import Image, ImageChops',
  'import numpy as np',
  'res={}',
  'for f in sorted(glob.glob(sys.argv[1]+"/*.png")):',
  '  n=os.path.basename(f)',
  '  g=os.path.join(sys.argv[2], n.replace("comp-","aa-"))',
  '  if not os.path.exists(g): continue',
  '  a=Image.open(f).convert("RGB"); b=Image.open(g).convert("RGB")',
  '  d=ImageChops.difference(a,b); da=np.asarray(d).astype(int)',
  '  res[n]={"diffpx":int((da.sum(axis=2)>0).sum()),"total":da.shape[0]*da.shape[1],"meanAbs":round(float(da.mean()),4),"max":int(da.max()),"bbox":list(d.getbbox()) if d.getbbox() else None}',
  'print(json.dumps(res))'
].join('\n');
const out = execFileSync(PY, ['-c', code, aDir, bDir], { cwd: work }).toString();
console.log(out);
