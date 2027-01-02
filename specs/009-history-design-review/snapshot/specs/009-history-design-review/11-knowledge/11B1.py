"""009 r1 T061–062. Read-only catalogue crosswalk and synthetic counterexamples.
No authorization model or production lookup. Use python3 -IBS 11B1.py [P06.4].
"""
import csv
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

K = Path(__file__).resolve().parent
ROOT = K.parents[2]
P = ROOT / 'outputs/design-pilot/kpx-01'
W = P / '11/0002/out'
DOMAIN = P / 'source/docs/domain'
PARTS = ('early', 'middle', 'later', 'late')
ORPHAN = set('P01.0 P02.1 P02.2 P03.1 P04.4 P05.0 P06.1 P06.5 P08.0 P09.1 P15.0 P17.0'.split())
HEADER = '原地址,业务判断,取证与处理,条件加查与降级,返回字段,正验,反验与补证,处置依据'.split(',')


def read(path):
    return path.read_text(encoding='utf-8')


def table(path, header=None):
    with path.open(encoding='utf-8', newline='') as stream:
        rows = csv.reader(stream, strict=True)
        fields = next(rows)
        assert header is None or fields == header, path
        out = list(rows)
        assert all(len(r) == len(fields) for r in out), path
        return out


def sources():
    locked = json.loads(read(K.parent / 'history/sources.json'))['11']['sources']
    for n in ('professions','terms','dependencies','dimensions','features'):
        path = W / (n + '.csv')
        assert sha256(path.read_bytes()).hexdigest() == locked[str(path.relative_to(ROOT))], path
    atlas = json.loads(read(DOMAIN / 'knowledge_atlas.json'))
    assert atlas['version'] == '2.1'
    raw = read(DOMAIN / 'KNOWLEDGE-LAYERS.md')
    v3 = read(P / 'source/docs/delivery/v3.0.md')
    roots = [f'P{i:02d}' for i in range(1,20)]
    assert [p for p in atlas['towers'] if p.startswith('P')] == roots
    ids = []
    for root in roots:
        t = atlas['towers'][root]
        assert '## ' + root + '　' + t['title'] in raw, root
        assert '**' + t['question'] + '** ' + t['note'] in raw, root
        assert re.search(r'^\| '+root+r' [^|]+ '+str(len(t['nodes']))+r' \|', v3, re.M), root
        assert t['nodes'] == [root+'.'+str(i) for i in range(len(t['nodes']))]
        ids.extend(t['nodes'])
    assert len(ids) == 99 and ids == [p for p in atlas['nodes'] if p.startswith('P')]
    lines = [[c.strip() for c in s.split('|')[1:-1]] for s in raw.splitlines()
             if re.match(r'^\| P\d\d\.\d ',s)]
    inputs = table(P / 'work/atlas-inputs.csv')
    base = [r for r in inputs if r[0].startswith('P')]
    prof = table(W / 'professions.csv')
    assert ids == [r[0] for r in base] == [r[0] for r in prof]
    terms = []
    for p, line, initial, row in zip(ids, lines, base, prof, strict=True):
        a = atlas['nodes'][p]
        assert a['tower'] == p[:3] and a['height'] == int(p[4:]) and not a['inputs']
        goal = [a['name'], a['output'], '、'.join(a['dimensions']), a['extra'], a['check']]
        assert line == [p+' '+goal[0], *goal[1:]], p
        assert initial == row[:10] == [p, atlas['towers'][p[:3]]['title'], *goal, '', '',
                                        ' '.join(atlas['used_by'][p])], p
        assert all(row[10:])
        for i,(word,role) in enumerate(zip(a['dimensions'], row[16].split('/'), strict=True),1):
            terms.append([p,str(i),word,role[0],role[1:]])
    assert terms == [r for r in table(W/'terms.csv') if r[0].startswith('P')]
    assert len(terms) == 624
    return {r[0]:r for r in prof}, inputs, terms, atlas


def supply(prof, inputs, terms, atlas):
    x = [r for r in inputs if r[0].startswith('X')]
    original = [(r[0],str(i),p) for r in x for i,p in enumerate(r[7].split(),1) if p in prof]
    assert len(original) == 146
    for r in x:
        assert r[7].split() == atlas['nodes'][r[0]]['inputs'], r[0]
    assert {p for p in prof if not prof[p][9]} == ORPHAN
    for p,row in prof.items():
        assert [key for key,_,item in original if item==p] == row[9].split(), p
    deps = table(W/'dependencies.csv')
    assert len({(r[0],r[1]) for r in deps}) == len(deps) == 252
    ports = [r for r in deps if r[2].startswith('P')]
    assert [(r[0],r[1],r[2]) for r in ports if r[5]=='原'] == original
    assert Counter(r[3] for r in ports) == {'必':111,'条':46,'否':8,'选':1}
    assert {r[2] for r in ports} == set(prof)-{'P08.0'}
    assert len({r[0] for r in ports}) == 77
    rev = defaultdict(list)
    for r in ports:
        target,i,p,role,request,why,path,summary = r
        assert path == 'supply.'+target+'.'+i and request and why
        assert summary == prof[p][-1], path
        rev[p].append((path,role,request))
    assert {r[0] for r in ports if r[2]=='P06.4'} == {'X02.a','X03.b','X15.b'}
    dims = table(W/'dimensions.csv')
    features = {r[1]:r for r in table(W/'features.csv')}
    assert len(dims) == len(features) == 137
    index = defaultdict(set)
    for d in dims:
        q = d[0]
        assert d[5] == features[q][15] and d[12] == features[q][0], q
        for node in d[5].split():
            assert node in atlas['nodes'], node
            index[node].add(q)
    assert all(index[p] for p in prof) and sum(len(index[p]) for p in prof)==369
    no_joint = {r[6][7:] for r in ports if not (index[r[2]] & index[r[0]])}
    assert no_joint == set(('X03.a.3 X04.a.2 X04.b.3 X05.b.1 X06.a.2 X07.c.2 X07.c.3 '
                            'X10.c.2 X12.a.3 X13.b.3 X15.b.2 X16.a.3 X16.b.3 X20.b.3 '
                            'X22.a.3 X02.a.4 X03.b.3').split())
    print('19 roots / 99 P / 624 terms', dict(Counter(r[3] for r in terms)))
    print('146 + 20 P ports / 77 X nodes. Original standalone 12, no current port P08.0.')
    print('369 P-to-dimension listings. No joint listing at', *sorted(no_joint))
    return rev,index


def revisions(prof):
    extra = {}
    for part,(lo,hi) in zip(PARTS, ((1,5),(6,10),(11,15),(16,19)), strict=True):
        rows = table(K / ('11B1-'+part+'.csv'),HEADER)
        assert [r[0] for r in rows] == [p for p in prof if lo<=int(p[1:3])<=hi], part
        for r in rows:
            assert all(c.strip() and '\n' not in c and '\r' not in c for c in r)
            assert r[5]!=r[6] and r[0] not in extra
            extra[r[0]]=r
    assert list(extra)==list(prof)
    print('99 local decisions, conditions, returns, positive and adverse cases present.')
    return extra


def block(events):
    # One target, one generation, one attempt. Input labels are verified effects,
    # not merely requests. No evidence of an outcome does not mean cancellation.
    seen=set(events)
    if not seen <= {'落基','完成','取消','无旁路','有旁路'}:
        raise ValueError('not a status in this lesson')
    result=dict(state='unknown',complete=None,cancel=None,sealed=None)
    if {'完成','取消'} <= seen:
        return dict(result,state='conflict')
    if '取消' in seen:
        return dict(state='cancelled',complete=False,cancel=True,sealed=False)
    if '完成' in seen:
        route=seen & {'有旁路','无旁路'}
        status='route_conflict' if len(route)==2 else 'complete'
        seal=('无旁路' in route) if len(route)==1 else None
        return dict(state=status,complete=True,cancel=False,sealed=seal)
    return result


def gap(exit_ms,enter_ms,hole):
    if hole or exit_ms is None or enter_ms is None or enter_ms<=exit_ms:
        return None  # no independent order for equal stamps in this contrast
    return enter_ms-exit_ms


def singles():
    """Twelve free-standing lessons. Each tuple pins both sides of the boundary."""
    cannon = {'甲厂': '甲炮', '乙厂':'乙炮'}
    labels = lambda facility: {cannon[facility]} if facility else set(cannon.values())
    assert labels('乙厂')=={'乙炮'} and labels(None)=={'甲炮','乙炮'}  # P01.0
    can_queue = lambda cash,slot: cash>=50 and slot
    assert can_queue(50,True) and not can_queue(49,True) and not can_queue(50,False)  # P02.1
    dur = lambda bonus: F(30000,1)/(1+bonus)
    assert dur(F(1,4))==24000 != 22500 and dur(0)==30000  # P02.2
    scan = [max(1, max(0,8-armor)*3//2) for armor in range(3,10)]
    assert scan==[7,6,4,3,1,1,1]  # P03.1
    stable = lambda until: until >= 10000
    assert stable(10000) and not stable(9999)  # P04.4
    def state(command,effect):
        if not command:
            return 'unattributed'
        return {True:'effective',False:'rejected',None:'attempt'}[effect]
    assert [state(True,e) for e in (True,False,None)]==['effective','rejected','attempt'] # P05.0
    def visit(track,sight,answer):
        return track, sight if track else None, answer
    assert visit(True,True,None)==(True,True,None) and visit(True,True,'yes')[-1]=='yes' # P06.1
    assert gap(4000,7000,False)==3000 and gap(4000,7000,True) is None
    assert gap(7000,4000,False) is None and gap(7000,7000,False) is None
    assert block({'落基'})['complete'] is None
    assert block({'落基','取消'})==dict(state='cancelled',complete=False,cancel=True,sealed=False)
    assert block({'落基','完成'})==dict(state='complete',complete=True,cancel=False,sealed=None)
    assert block({'落基','完成','无旁路'})['sealed'] is True
    assert block({'落基','完成','有旁路'})['sealed'] is False
    assert block({'完成','取消','无旁路'})==dict(state='conflict',complete=None,cancel=None,sealed=None)
    assert block({'完成','有旁路','无旁路'})==dict(state='route_conflict',complete=True,cancel=False,sealed=None)
    cash = lambda refund: 100-80 + (60 if refund<=5000 else 0)
    assert cash(4999)==80 and cash(5001)==20  # P09.1
    awake = lambda report,action: (report,action)
    assert awake(6000,9000)==(6000,9000) and awake(None,9000)==(None,9000) # P15.0
    free = lambda selected,feasible: selected in feasible and len(set(feasible))>1
    assert free('守','攻守') and not free('守','守') # P17.0
    print('12 independent contrasts including armor', scan)


def regressions():
    # Preserve the answer key, do not sort scores independently of confidence.
    def calibration(conf,score):
        ids = [key for key,v in score.items() if v is not None]
        valid = [key for key in ids if conf.get(key) is not None]
        return len(ids),len(valid),[conf[key]-100*score[key] for key in valid]
    conf = {'a':90,'b':10}
    assert calibration(conf,{'a':1,'b':0})==(2,2,[-10,10])
    assert calibration(conf,{'a':0,'b':1,'c':1})==(3,2,[90,-90])
    def assess(loss):
        best = list(map(min,zip(*loss, strict=True)))
        return [(max(row),max(v-b for v,b in zip(row,best,strict=True))) for row in loss]
    losses = [[10,6],[15,1]]
    assert assess(losses)==[(10,5),(15,5)]
    assert assess([row for row in losses if max(row)<=12])==[(10,0)]
    def adoption(records):
        return records.count('chosen'),sum(x in ('chosen','passed') for x in records)
    assert [adoption(['chosen']*2+[s]*3) for s in ('banned','passed')]==[(2,2),(2,5)]
    initial = ['chosen','passed','ended','cut','unknown']
    after = ['passed' if x=='cut' else x for x in initial]
    assert adoption(initial)==(1,2) and adoption(after)==(1,3)
    assert after[2:] == ['ended','passed','unknown']
    assert [776000-t-2000 for t in (772000,775000)]==[2000,-1000]
    # Sight requires the foundation to exist, the recipient to see it and a timely observation.
    def visible(t):
        if t is None:
            return None  # missing coverage
        return max(400000,t)<=407000 and t<460000
    assert [visible(t) for t in (405000,408000,None)]==[True,False,None]
    assert [earliest-9000 for earliest in (11000,7000)]==[2000,-2000]
    assert [100*(F(a,n)-F(b,n)) for a,b,n in ((19,15,20),(8,9,10))]==[20,-10]
    print('N30, loss vs regret, draft and stage denominators, delivery, foundation, escape and two-task contrasts OK')


def projection(granted=True, track=True, delivered=144000, start=None, finish=162000,
               ordered=None, same_task=True, edge_ordered=True, hole=False):
    """X06.b. Two confirmed visits. Control and observation [144000,163000).
    ordered says interruption was before recovery if equal stamps.
    edge_ordered says entry/exit took effect before delivery if equal stamps.
    """
    if granted is not True:
        return {'state':'UNAVAILABLE'}
    if any(type(x) is not bool for x in (track,same_task,hole)) or any(
            x is not None and type(x) is not bool for x in (ordered,edge_ordered)):
        raise ValueError('expected evidence flags')
    for stamp in (delivered,start,finish):
        if stamp is not None and (type(stamp) is not int or not 144000<=stamp<163000):
            raise ValueError('outside classroom observation')
    if not same_task:
        state='wrong_task'
    elif start is None or finish is None:
        state='missing'
    elif finish<start or (finish==start and ordered is False):
        state='conflict'
    elif finish==start and ordered is None:
        state='unknown_order'
    else:
        state='valid'
    # The independent A confirmation can still be shown when a linked interruption fails.
    recovery=finish-start if state=='valid' else None
    spans=((149000,151000),(154000,156000)) if track else ()
    delay=None
    if delivered is not None and not hole:
        for enter,leave in spans:
            if delivered in (enter,leave) and edge_ordered is None:
                break
            if delivered<leave or (delivered==leave and edge_ordered is False):
                delay=max(0,enter-delivered)
                break
    return dict(A=finish<160000 if finish is not None else None, B=True,
                recovery=recovery,recovery_state=state,
                first=spans[0][0] if spans and not hole else None,
                delay=delay,recognition=None)


def lesson():
    base = projection()
    assert base == {'A':False,'B':True,'recovery':None,'recovery_state':'missing',
                    'first':149000,'delay':5000,'recognition':None}
    assert projection(track=False)==dict(base,first=None,delay=None)
    assert projection(hole=True)==dict(base,first=None,delay=None)
    assert projection(delivered=None)==dict(base,delay=None)
    assert projection(finish=None)==dict(base,A=None)
    assert projection(finish=159500)==dict(base,A=True)
    assert projection(finish=160000)['A'] is False
    assert projection(start=148000)['recovery']==14000
    assert projection(start=150000)['recovery']==12000
    assert projection(start=162001)==dict(base,recovery_state='conflict')
    assert projection(start=162000)==dict(base,recovery_state='unknown_order')
    assert projection(start=162000,ordered=True)==dict(base,recovery_state='valid',recovery=0)
    assert projection(start=162000,ordered=False)==dict(base,recovery_state='conflict')
    assert projection(start=150000,same_task=False)==dict(base,recovery_state='wrong_task')
    assert [projection(delivered=t)['delay'] for t in
            (148999,149000,150000,151000,153999,154000,156000)]==[1,0,0,3000,1,0,None]
    assert projection(delivered=151000,edge_ordered=None)['delay'] is None
    assert projection(delivered=151000,edge_ordered=False)['delay']==0
    assert projection(granted=False)=={'state':'UNAVAILABLE'}
    assert projection(granted=True)==base
    print('X06.b teaching projection',base)


def team(arrival=30000, ordered=True, opening=0, cleared=0, reserve=0):
    """One wood transfer. Returns changes within one arm, before subtracting another arm.
    Earlier payment for opening receivables was booked before the current window.
    This exercise has no loss or partial receipt apart from fee 1.
    """
    if (arrival is not None and (type(arrival) is not int or arrival<1)) or (
            ordered is not None and type(ordered) is not bool):
        raise ValueError('invalid arrival information')
    if any(type(n) is not int or n<0 for n in (opening,cleared,reserve)) or cleared>opening:
        raise ValueError('invalid opening or reservation')
    def case(received):
        pending=opening-cleared+9-received
        a=-10
        b=7+cleared+received
        stock=a+b
        assert stock==7-1-(pending-opening)
        return dict(a=a,b=b,stock=stock,pending=pending,usable=stock-reserve,
                    assets=stock+pending-opening)
    if arrival is None or (arrival==30000 and ordered is None):
        return dict(usable=None,pending=None,possibilities=[case(0),case(9)])
    return case(9 if arrival<30000 or (arrival==30000 and ordered) else 0)


def ledger():
    assert team()==dict(a=-10,b=16,stock=6,pending=0,usable=6,assets=6)
    assert team(30001)==dict(a=-10,b=7,stock=-3,pending=9,usable=-3,assets=6)
    assert team(30000,False)==team(30001)
    for unknown in (team(None),team(30000,None)):
        assert unknown['usable'] is None and unknown['possibilities']==[team(30001),team()]
    for old in (0,9):
        for stamp in (30000,30001):
            entry=team(stamp,opening=9,cleared=old)
            assert entry['usable']==old+(6 if stamp==30000 else -3)
            assert entry['assets']==6
    # Same old receipt also present without aid, so it contributes zero to the contrast.
    assert team(30001,opening=9,cleared=9)['usable']-9==-3
    assert team(reserve=7)['usable']==-1 and team(reserve=7)['stock']==6
    print('X14.c team changes at cutoff, one ms later', team(),team(30001))


def main():
    if not __debug__:
        raise RuntimeError('Run without optimization for assertion checks')
    prof,inputs,terms,atlas = sources()
    rev,index = supply(prof,inputs,terms,atlas)
    singles()
    regressions()
    lesson()
    ledger()
    extra = revisions(prof)
    if len(sys.argv)==1:
        return
    p = sys.argv[1]
    if len(sys.argv)!=2 or p not in prof:
        raise SystemExit('Use a single exact address, e.g. P06.4')
    print('11/0002', *prof[p][:7], prof[p][-1])
    print('Original example', *prof[p][10:16])
    print('Original word slots', *[r[1:] for r in terms if r[0]==p])
    for field,value in zip(HEADER,extra[p],strict=True):
        print(field, value)
    print('Candidate questions only', *sorted(index[p]))
    for path,role,need in rev[p]:
        print(path,role,need)
    if not rev[p]:
        print('Independent lesson only')


if __name__=='__main__':
    main()
