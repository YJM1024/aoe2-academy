"""T082 教学验算。只算设计预期，不使用旧试点程序，不充当运行服务。"""
from pathlib import Path
import json,csv,hashlib
HOME=Path(__file__).resolve().parent
D=HOME.parent
P=D.parents[1]/'outputs/design-pilot/kpx-01'
def read(p):
    return json.loads(p.read_text(encoding='utf-8'))
def keyed(p,**kwargs):
    with p.open(encoding='utf-8',newline='') as f:
        row,=[r for r in csv.DictReader(f) if kwargs.items()<=r.items()]
        return row
def check():
    # 检验员跨用途核对许可过的合成样本。真实视图各自只接收当前所需字段。
    deps=read(D/'11-knowledge/11A1.json')['source_sha256']
    for n in [D/'09-ai-review/bridge.json',P/'12/0002/out/fixture.json',P/'10/0001/out/signals.csv']:
        assert hashlib.sha256(n.read_bytes()).hexdigest()==deps[n.relative_to(D.parents[1]).as_posix()]
    f=read(D/'09-ai-review/bridge.json')
    w=read(P/'12/0002/out/fixture.json')
    assert (f['match'],f['build'],f['task_root'],f['revisions'])==('FG-01','G1','FG-01/A/1',['F1','T1','V1','R1'])
    r,a=f['prior'],f['after']
    end=r['deadline_ms']
    assert r['inclusive'] and end==w['match']['deadline_ms']==1560000
    assert a['ordered_ms']==a['accepted_ms']==a['started_ms']==1540000
    assert a['arrived_ms']==1582000
    assert (a['arrived_ms']-end,a['arrived_ms']-a['breach_ms'])==(22000,12000)
    assert (r['delivered_ms'],r['release_ms'])==(1512000,1512000)
    def plan(build,receipt,release,proposed=None,extra=0,extended=False):
        c=w['rules']
        assert c['rounding']=='ceil_ms' and c['party']==len(f['members'])==4
        speed=c['speed_u_per_s']
        travel=(w['layouts'][build]['outer_u']*1000+speed-1)//speed+c['preparation_ms']+extra
        first=None if None in (receipt,release) else max(receipt,release,1512000,r['goal_ms'])
        latest=end-travel
        if first is None:return (latest,None,None,None)
        if proposed is None:proposed=first
        if proposed<first:raise ValueError('需重选拟启')
        slack=latest-proposed
        return latest,latest-first,slack,proposed+travel if slack>=0 or extended else None
    t=(r['delivered_ms'],r['release_ms'])
    assert plan('G1',*t)==(1518000,6000,6000,1554000)
    assert plan('G2',*t)==(1510000,-2000,-2000,None)
    assert plan('G1',*t,1518000)==(1518000,6000,0,end)
    assert plan('G1',*t,1518001)==(1518000,6000,-1,None)
    assert plan('G1',*t,1522000)==(1518000,6000,-4000,None)
    assert plan('G1',*t,1522000,extended=True)==(1518000,6000,-4000,1564000)
    assert plan('G1',1522000,t[1],extended=True)==(1518000,-4000,-4000,1564000)
    assert plan('G1',None,t[1])==(1518000,None,None,None)
    assert [plan('G1',*t,extra=u)[1] for u in (6000,6001)]==[0,-1]
    try:plan('G1',1522000,t[1],1518000)
    except ValueError as e:assert str(e)=='需重选拟启'
    else:raise AssertionError('收报后移沿用了旧拟启')
    x=keyed(P/'10/0001/out/signals.csv',source='c',match='FG-02',window='2')
    y=keyed(D/'10-cross-match/10A-action.csv',source='c',match='FG-02')
    assert x['start']==y['start']=='1758' and x['route']==y['route']=='outer'
    assert int(x['start'])+int(x['travel'])==int(x['deadline'])
    assert 1000*(int(x['arrival'])-int(x['deadline']))==3000
    print('FG-01 两个赛后差值、两版、闭端点、拟启与晚收、增时、失证及另窗 c 一致')
if __name__=='__main__':check()
