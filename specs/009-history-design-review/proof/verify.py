"""Run from any directory. Check the exact approved files, plus all stage files."""
from pathlib import Path
import hashlib,json,sys
D=Path(__file__).resolve().parents[1]
ROOT=D.parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(items):return sha(''.join(f'{h}  {p}\n' for p,h in sorted(items.items())).encode())
def sources():
    x=json.loads((D/'history/sources.json').read_text())
    for k in ['09','10','12','11','13','basis']:
        row=x[k] if k=='basis' else {**x[k]['sources'],**x[k].get('receipt',{})}
        for p,h in row.items():
            if sha((ROOT/p).read_bytes())!=h:raise ValueError('来源已变 '+p)
    return x
def collect(k):
    x=sources()
    files={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in next(D.glob(k+'-*')).rglob('*') if p.is_file() and '__pycache__' not in p.parts}
    if not files:raise ValueError('未形成交接件')
    for p in [D/'contracts/README.md',D/'history/sources.json']:
        files[str(p.relative_to(ROOT))]=sha(p.read_bytes())
    files.update(x[k]['sources'])
    for name in json.loads((D/'history'/f'{k}-inputs.json').read_text()):
        p=ROOT/name
        if not p.is_file() or p.is_symlink() or not p.resolve().is_relative_to(ROOT):raise ValueError(name)
        files[name]=sha(p.read_bytes())
    for up in {'09':[],'10':['09'],'12':[],'11':['10','12'],'13':['09','10','12','11']}[k]:
        files.update(check(up)['files'])
        manifest=D/'proof'/f'{up}.json'
        files[str(manifest.relative_to(ROOT))]=sha(manifest.read_bytes())
    return {'stage':k,'digest':digest(files),'files':files}
def check(k):
    obj=json.loads((D/f'proof/{k}.json').read_text())
    if obj!=collect(k):raise ValueError('拒绝候选漂移 '+k)
    return obj
def review(k,obj):
    for p in ['leader','expert','joint','takeover','global']:
        t=(D/f'reviews/{k}-{p}.md').read_text()
        if obj['digest'] not in t:raise ValueError('意见未绑定该版本 '+p)
if __name__=='__main__':
    data=sources()
    print('锁定原稿及候选件',sum(len(v['sources']) for k,v in data.items() if k!='basis'))
    if digest({'a':'b'})==digest({'a':'c'}):raise ValueError('同路径变更漏报')
    for k in [s for s in sys.argv[1:] if not s.startswith('--')]:
        obj=check(k)
        if '--review' in sys.argv:review(k,obj)
        print(k,len(obj['files']),obj['digest'])
