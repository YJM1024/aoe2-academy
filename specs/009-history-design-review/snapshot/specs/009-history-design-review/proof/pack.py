"""只读核对独立接手包中的全部正式文件，无需项目原目录或 SpecFlow。"""
from pathlib import Path
import json, hashlib, sys
P=Path(__file__).resolve().parent
root=P.parents[2]
def sha(data):return hashlib.sha256(data).hexdigest()
def audit(stage,expected=None):
    m=json.loads((P/f'{stage}.json').read_text())
    assert m['stage']==stage and m['files']
    for name,h in m['files'].items():
        path=root/name
        if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(root) or sha(path.read_bytes())!=h:
            raise ValueError('missing or changed '+name)
    actual=sha(''.join(f'{h}  {n}\n' for n,h in sorted(m['files'].items())).encode())
    if actual!=m['digest'] or (expected is not None and actual!=expected):raise ValueError('digest mismatch '+stage)
    print(stage,len(m['files']),actual)
if __name__=='__main__':audit(*sys.argv[1:])
