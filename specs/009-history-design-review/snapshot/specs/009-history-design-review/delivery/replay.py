"""009 r1 · 五阶段同版验收。Python 3.12，-IBS。全量核验只执行 009 已列名的新演算。"""
from pathlib import Path
import json,hashlib,re,sys,subprocess,concurrent.futures
from datetime import datetime
here=Path(__file__).resolve().parent
D=here.parent
root=D.parents[1]
N=D/'13-product'
def read(file):return json.loads(file.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def wire(value):return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)
def run(p):
    cmd=[sys.executable,'-IBS',p.name]
    job=subprocess.run(cmd,cwd=p.parent,capture_output=True)
    if job.returncode:raise RuntimeError((p.name,job.returncode,job.stderr.decode()[-600:]))
    if p.name=='cases.py':assert job.stdout==(p.parent/'cases.txt').read_bytes()
    return job.stdout.decode('utf-8')
def verify_chains():
    regs=read(here/'regression.json')
    assert list(regs)==['09','10','12','11','13']
    bundle=read(D/'proof/all.json')
    assert bundle['stage']=='all' and bundle['stages']=={k:v['digest'] for k,v in regs.items()}
    got={}
    for k,plan in regs.items():
        index=D/'proof'/(k+'.json')
        m=read(index)
        assert m['stage']==k and len(m['files'])==plan['files'] and m['digest']==plan['digest']
        for p,h in m['files'].items():assert got.setdefault(p,h)==h,(k,p)
        got[str(index.relative_to(root))]=sha(index)
        if k in ('11','13'):assert len(got)==plan['files']+1
        assert all(re.fullmatch('[a-zA-Z0-9-]+[.]py',s) for s in plan['checks'])
        assert len(set(plan['checks']))==len(plan['checks'])
    assert got.items()<=bundle['files'].items()
    assert len(got)==926
    for k in [*regs,'all']:
        subprocess.run([sys.executable,'-IBS',str(D/'proof/pack.py'),k,
                        bundle['digest'] if k=='all' else regs[k]['digest']],check=True)
    return regs

def bridge_origin():
    # 单验 12F → 13D1 受托侧映射。同步换版只测映射等价，不批准新版本内容。
    import copy
    routes=read(D/'12-wiki-data/12F-cases.json')
    row,=[r for r in routes if r['request']['request']=='open-first']
    req,reply=row['request'],row['expect']
    native=read(N/'13D1-api-cases.json')['S04']['native']
    def ref(x):return x['id']+'@'+str(x['revision'])
    def match(src,dst,msg):
        assert dst['status']=='ok' and src['request']==msg['condition']['origin']==dst['request']
        assert src['ref']==dst['ref']==src['return_to']['ref'] and src['ref']['kind']=='GameRule'
        assert wire(dst['scopes'])==wire(src['scopes'])
        c=msg['condition']
        assert type(c['side']) is int and 0<=c['side']<len(src['scopes'])
        s=src['scopes'][c['side']]
        assert msg['object']==dict(kind='Recording',id=s['build']['id'],revision=s['build']['revision'])
        assert c['build']==s['build']['id'] and c['input']==ref(src['ref'])
        for k in ('ruleset','data','event','source'):assert c[k]==ref(s[k])
        assert c['material']==s['material_class'] and c['budget'] is None
        assert msg['evidence']==[dict(kind='Evidence',id=s['source']['id'],revision=s['source']['revision'])]
    match(req,reply,native)
    wrong=[('input','outer2@1'),('input','outer1@2'),('source','layout2@1'),('data','book2@1'),
           ('event','pub2@1'),('ruleset','standard1@2'),('material','other'),('side',False),
           ('origin','find-first'),('side',1),('side',-1),('build','G2')]
    for k,v in wrong:
        x=copy.deepcopy(native)
        x['condition'][k]=v
        try:match(req,reply,x)
        except AssertionError:continue
        raise AssertionError(('受托侧未拒错件',k,v))
    # 合法对照只取该投影所需键，不挪用旧数据、证据或旧授权充作新答。
    a={k:copy.deepcopy(req[k]) for k in ('request','ref','scopes')}
    a['ref']['revision']+=1
    q=dict(a,return_to={'ref':dict(a['ref'])})
    z=copy.deepcopy(native)
    z['condition']['input']='outer1@2'
    match(q,dict(a,status='ok'),z)
    match(req,reply,native)
    print('12F 与 S04 委托侧错配拒收',len(wrong),'同步映射与复原通过')

def independent(fresh,w):
    # T107 再按实际界面逐次判，不能用两趟各取一半。取数只来自本次重走及同包上游。
    import copy,runpy
    v=runpy.run_path(str(N/'13C1-check.py'))
    d=runpy.run_path(str(N/'13D1-receive.py'))
    rows=fresh['owner',w]
    trial=fresh['trial',w]
    def proof(records):
        v['check_return'](records,w)
        v['check_rotation'](records,w)
        d['one_trip'](w,records)
    def refuse(f,*args):
        try:f(*args)
        except AssertionError:return
        raise AssertionError('改坏仍过')
    v['check_arrival'](trial)
    proof(rows)
    v['check_bounds'](fresh['shell',w])
    for n,page,name in ((141,'#W01','knowledge'),(147,'#W04','report'),(152,'#B01','report')):
        action='继续读外路启动窗口' if name=='knowledge' else '续读报告'
        a,b,c=rows[n-1:n+2]
        assert a['route']==b['route']==c['route']==page
        assert a['focus'][2:]==b['focus'][2:]==['svContinue',action]
        assert a['actual']==['我的学院',action,name,'']
        assert wire(b['actual'])==wire(['svAt-'+name,True,True,True])
        assert c['focus'][2]=='access' and wire(c['actual'])==wire([page,True])
    assert rows[143]['actual']==['G2','斥候']
    total=0
    for k,row in enumerate(rows):
        if not row['label'].startswith('S02 单次 ') or not row['label'].endswith('本行展开及焦点'):continue
        for field in ('expanded','detail','active','inside','hit','frame','ring'):
            bad=rows[:];bad[k]=copy.deepcopy(row)
            for key in ('actual','expected'):bad[k][key][0][field]=False
            refuse(proof,bad)
            total+=1
    assert total==105
    bad=rows[:];bad[245]=copy.deepcopy(rows[245])
    geometry=bad[245]['actual'][4][2]
    geometry[2][0]=geometry[0]-7
    refuse(proof,bad)
    # 直接续读时若挪用预先展开的检查，哪怕画面同值也应被拒。
    bad=rows[:];bad[157]=rows[162]
    refuse(proof,bad)
    pred,=filter(lambda x:x['label']=='R4 到齐与手选位置分开',trial)
    pos=trial.index(pred)
    for i,val in ((1,'渡口'),(2,'晚交接 12 秒'),(3,'晚破口 22 秒')):
        bad=trial[:];bad[pos]=copy.deepcopy(pred)
        for key in ('actual','expected'):
            for pair in bad[pos][key]:pair[0][i]=val
        refuse(v['check_arrival'],bad)
    d['arrival']()
    live=fresh['common',w]
    assert live[1057]['heading']=='当前内容不可用' and live[1057]['focus']==['H1','',None,'当前内容不可用']
    assert live[954]['actual']['port'][1]<=live[954]['actual']['headline'][0][1]
    proof(rows)
    v['check_arrival'](trial)
    print(w,'同次展开与关闭 15 趟，横竖行名、到场与两差分验，110 个错误反例逐一拒绝，合法复原')

def visual_check(old,fresh,w,repeat=False):
    # 视觉组的 mark 为量取的净距。原断言见 checks/visual.cjs 第 340～344 行。
    # 两次采集与封存的精确差异单列，未设置像素容差。所有 check 仍逐项全等。
    i={1440:162,390:164}[w]
    a,b=old['results'],fresh['results']
    for key in ('role','width','height','count'):
        assert wire(old[key])==wire(fresh[key])
    assert wire(a[:i])==wire(b[:i]) and wire(a[i+1:])==wire(b[i+1:])
    x,y=a[i],b[i]
    assert x['kind']=='mark' and x['id']=='AC101' and x['route']=='#W01'
    assert x['focus']==['BUTTON','','svContinue','重开渡口分支']
    assert x['label']=='返回标识 · key · 原按钮样式与左、上、右、下净距'
    assert wire(x|{'actual':None})==wire(y|{'actual':None})
    before,after=x['actual'],y['actual']
    assert wire(before|{'edges':None,'frame':None})==wire(after|{'edges':None,'frame':None})
    for style in (before,after):
        assert style['active'] is style['detail'] is style['hit'] is True
        assert style['ring'][:3]==['solid','2px','2px']
        assert min(style['edges'])>=4 and min(style['frame'])>=0
        assert style['name']=='渡口回援 · 预置分支' and style['action']=='重开渡口分支'
    for k in ('edges','frame'):
        delta=[q-p for p,q in zip(before[k],after[k],strict=True)]
        # 净距变化独立于可用性判据。仅描述这两份证据，第三种差异须另查。
        diff=1 if w==1440 else 2 if repeat else 0
        assert delta==[0,diff,0,-diff],(w,k,delta)
    print('视觉补查' if repeat else '视觉首采',w,'记录',i+1,'完整记录差异',int(x!=y),'垂直位移',delta[1])
    if not repeat:
        run,=list((here/'observed/variation').glob('visual-*/run.json'))
        meta=read(run)
        sample=read(run.parent/f'{w}.json')
        assert meta['name']==sample['role']=='visual' and meta['exit']==0
        assert meta['runner']==old['runner'] and meta['suite']==sample['suite']==old['suite']
        assert meta['html']==sample['version']==old['version'] and sample['offline'] is True
        assert sample['files']==1 and not sample['errors'] and sample['browser']==fresh['browser']
        assert datetime.fromisoformat(meta['stop'])>=datetime.fromisoformat(meta['start'])
        visual_check(old,sample,w,True)

def browser():
    latest={}
    count=0; matched=set(); found=set(); covered={390:set(),1440:set()}
    for name in 'report screen trial study wiki plan lesson series economy match learn team shell common visual journey owner gallery'.split():
        sessions=sorted((here/'observed').glob(name+'-*/run.json'))
        passed=0
        for f in sessions:
            info=read(f)
            assert info['name']==name and info['html']==sha(N/'index.html')
            assert info['runner']==sha(N/'checks/run.cjs') and info['suite']==sha(N/('checks/'+name+'.cjs'))
            assert datetime.fromisoformat(info['stop'])>=datetime.fromisoformat(info['start'])
            if info['exit']!=0:
                assert (f.parent/'error.txt').exists()
                print('失败尝试另查',f.parent.name)
                continue
            passed+=1
            widths=[1440,390]+([1024,768] if name in ('plan','wiki') else [320] if name=='gallery' else [])
            for w in widths:
                found.add(f'{name}-{w}.json')
                old=read(N/'visits'/f'{name}-{w}.json')
                fresh=read(f.parent/f'{w}.json')
                assert fresh['offline'] is True and fresh['files']==1 and not fresh['errors']
                assert old['runner']==info['runner'] and old['status']==0
                assert fresh['version']==info['html'] and fresh['suite']==info['suite'] and fresh['width']==w
                # 每次结果按原顺序比较，包括操作标记、页面、焦点、预期和实读。时钟和宿主版本单列。
                if name=='visual':visual_check(old,fresh,w)
                else:
                    for key in ('role','width','height','count','results'):assert wire(old[key])==wire(fresh[key]),(name,w,key)
                items=[t for t in fresh['results'] if t['kind']=='check']
                assert len(items)==fresh['count']>0
                for t in items:
                    assert wire(t['actual'])==wire(t['expected']),t['label']
                    matched.add(t['id'])
                print(name,w,len(items),'checks',len(fresh['results']),'records',fresh['browser'])
                if name=='common':
                    for n in (203,207,211):assert fresh['results'][n-1]['actual']==[0,'',0]
                    for n,label in ((652,'续读报告'),(659,'继续读外路启动窗口'),(675,'重开赛前计划')):
                        p,row,after=fresh['results'][n-2:n+1]
                        assert p['actual']==[1,'我的学院'] and row['actual']==[True]*4
                        assert row['focus'][2:]==['svContinue',label] and after['focus'][2]=='access'
                    assert fresh['results'][667]['focus'][1]=='svLearning'
                if name=='shell':
                    assert fresh['results'][70]['actual']==['异议与复核','svRead/B',True]
                    assert fresh['results'][75]['actual']==[False,'svRead/B',True]
                if name=='lesson':
                    for n in (755,815):
                        prompt=fresh['results'][n-1]['actual']
                        assert prompt['linked'] and prompt['focus'] and prompt['invalid'] and prompt['visible']
                        assert prompt['alert']=='alert' and prompt['live']=='assertive' and prompt['pending']==0
                    for n in (818,826):assert fresh['results'][n-1]['actual']==['','']
                    assert fresh['results'][824]['actual']==[0,0]
                    assert fresh['results'][756]['actual']==[True,'101']
                if w in covered:covered[w].update(t['id'] for t in items)
                if name=='gallery':
                    images=set()
                    for t in items:
                        page=t['label'].split()[0]
                        if page=='M04' and '实到与两种时间差' in t['label']:page+='arrival'
                        file=N/'views'/f'{page}-{w}.png'
                        assert sha(file)==t['label'].split()[-1]
                        images.add(file.name)
                    assert len(images)==15
                if name in ('trial','owner','common','shell'):latest[name,w]=fresh['results']
                count+=len(items)
        assert passed==1,name
    assert found=={f.name for f in (N/'visits').glob('*.json')} and len(found)==41
    assert covered[390]==covered[1440]==matched and len(matched)==74 and count==30092
    for w in (390,1440):independent(latest,w)
    print('全套比较合计',count,'题号',len(matched),sorted(matched))
def full(regs):
    for k,row in regs.items():
        folder=D/row['directory']
        paths=[folder/s for s in row['checks']]
        assert all(p.is_file() and p.resolve().parent==folder for p in paths)
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as workers:
            for path,output in zip(paths,workers.map(run,paths)):
                print(k,path.name,'OK',len(output.encode()),flush=True)
    print('阶段验算合计',sum(len(row['checks']) for row in regs.values()))
if __name__=='__main__':
    assert sys.argv[1:] in ([],['--full'])
    regs=verify_chains()
    browser()
    bridge_origin()
    for script in ['ferry.py','economy.py']:
        print(script,run(here/script))
    if sys.argv[1:]:full(regs)
    assert verify_chains()==regs
