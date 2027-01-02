"""T107 只读指定合成原型，另存本轮实测。单次运行，写入新目录。"""
from pathlib import Path
import hashlib,subprocess,datetime,sys,json,os,tempfile
D=Path(__file__).resolve().parents[1]
N=D/'13-product'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='milliseconds')
def run():
    html=N/'index.html'
    runner=N/'checks/run.cjs'
    base=D/'delivery/observed'
    assert sha(html)=='f30aca5907b97132b2c91c06f9c2ff1460fa8e0bf85a7596d4abb86ab3ef7a14'
    for key in sys.argv[1:]:
        assert key in 'report screen trial study wiki plan lesson series economy match learn team shell common visual journey owner gallery'.split()
        subprocess.run([sys.executable,'-B',str(D/'proof/remaining.py')],check=True)
        suite=N/('checks/'+key+'.cjs')
        out=base/(key+'-'+now().replace(':','-'))
        out.mkdir(parents=True)
        stamp=dict(html=sha(html),runner=sha(runner),suite=sha(suite),start=now(),name=key)
        print('开始',out.name,flush=True)
        widths=[1440,390]+([1024,768] if key in ('plan','wiki') else [320] if key=='gallery' else [])
        with tempfile.TemporaryDirectory(prefix='aoe009-') as temp:
            proc=subprocess.run(['node',str(runner),str(html),key,*map(str,widths)],capture_output=True,text=True,env=dict(os.environ,TMPDIR=temp))
            stamp.update(stop=now(),exit=proc.returncode)
            (out/'run.json').write_text(json.dumps(stamp,indent=2)+'\n')
            if proc.returncode:
                (out/'error.txt').write_text(proc.stderr.replace(str(D.parents[1]),'.'))
                print(proc.stderr[:460],flush=True)
            assert (sha(html),sha(runner),sha(suite))==(stamp['html'],stamp['runner'],stamp['suite'])
            for line in proc.stdout.splitlines():
                if line.startswith('Gallery ') and proc.returncode==0:
                    made=Path(line[8:]);assert made.resolve().is_relative_to(Path(temp).resolve())
                    assert {p.name:sha(p) for p in made.glob('*.png')}=={p.name:sha(p) for p in (N/'views').glob('*.png')}
                if not line.startswith('OK '+key+' '):continue
                p=Path(line.split()[-1]);assert p.resolve().is_relative_to(Path(temp).resolve())
                w=int(line.split()[2])
                data=json.loads(p.read_text())
                assert data['width']==w and data['role']==key and data['version']==stamp['html']
                assert data['suite']==stamp['suite'] and data['offline'] and not data['errors'] and data['files']==1
                (out/f'{w}.json').write_bytes(p.read_bytes())
                print(key,w,data['count'],flush=True)
        subprocess.run([sys.executable,'-B',str(D/'proof/remaining.py')],check=True)
        proc.check_returncode()
        assert all((out/f'{w}.json').exists() for w in widths)
if __name__=='__main__':run()
