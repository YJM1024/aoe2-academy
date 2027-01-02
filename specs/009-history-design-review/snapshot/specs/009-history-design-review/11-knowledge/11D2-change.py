"""Case 7. Closed teaching corpus only. No production side effects."""
from pathlib import Path
from hashlib import sha256
from itertools import product
from fractions import Fraction
from collections import defaultdict, Counter
import csv
import json

K = Path(__file__).resolve().parent
D = K.parent
P = D.parents[1] / 'outputs/design-pilot/kpx-01'
WINDOWS = 'abcdefg'
MATCH = dict(zip(WINDOWS, '1223456'))
CHANNEL = ('index', 'cache', 'card', 'export')
def digest(x):
    return sha256(json.dumps(x, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def source():
    pins = {
        "specs/009-history-design-review/11-knowledge/11C3-X19.csv": "d81611e01c9458f9b76166b1a20fd70c86efb2c28953ac137a2dd14eef13e824",
        "specs/009-history-design-review/10-cross-match/10A-result.csv": "2c70bcdce8960cce0e31fee41bbcc8cf43f438cc082eb5dde023d89c5734d939",
        "specs/009-history-design-review/10-cross-match/10A-action.csv": "91fe0b7d810cb0adea67c360cce7720f862e4a940f0702902a33c9d1a6185447",
        "specs/009-history-design-review/10-cross-match/10A-prefix.csv": "3e4cde992198d6ac483648d061332ffa9aa66b5a555dc03f9d2a713d5761bfc3",
        "specs/009-history-design-review/10-cross-match/10A-data.json": "4210e4a3ee89723dc660d39779e2f14535599d53228f3ccf4cacdde929fe48c7",
        "specs/009-history-design-review/09-ai-review/bridge.json": "3baa8069441e1f3564b52f61fa5b47f70f32f54ea584972dfb1e97e5cea1c16d",
        "outputs/design-pilot/kpx-01/12/0002/out/fixture.json": "25efa425ae165b5924f3b6a0885d1a8a3cd6e89f33dc892d6ad39dde6bb9a935",
        "outputs/design-pilot/kpx-01/12/0002/out/opportunities.csv": "50a8863cbe1de1bcb904e770f4a0e2b92bafecffcd6fc736162a6dff40774866"
}
    def load(p):
        data = p.read_bytes()
        assert sha256(data).hexdigest() == pins[str(p.relative_to(D.parents[1]))]
        if p.suffix == '.csv':
            return list(csv.DictReader(data.decode('utf8').splitlines()))
        return json.loads(data)
    bridge = load(D/'09-ai-review/bridge.json')
    tables = [load(D/f'10-cross-match/10A-{x}.csv') for x in ('prefix','action','result')]
    registry = load(D/'10-cross-match/10A-data.json')
    goals = registry['window_goals']
    layout = load(P/'12/0002/out/fixture.json')['layouts']
    reference = load(P/'12/0002/out/opportunities.csv')
    ports = [list(r.values())[:2] for r in load(K/'11C3-X19.csv')
             if list(r.values())[0].startswith(('X21.', 'X22.'))]
    assert len(ports) == 23
    p, z, a = bridge['prior'], bridge['after'], bridge['research_alias']
    assert bridge['revisions'] == ['F1','T1','V1','R1'] and a['source'] == 'a'
    assert z['coverage_closed_ms'] == [1512000,1540000]
    assert p['inclusive'] and p['guaranteed'] and p['travel_ms'] == 42000
    assert [layout[k]['outer_u'] for k in ('G1','G2')] == [84,100]
    x = {'G1': (layout['G1']['outer_u'],2), 'short': (layout['G1']['short_u'],2),
         'patch': ('bookA@1',[]), 'f.license': (1,True), 'scan.a': 'C5@1', 'C5.epoch':1,
         'pa': (p['delivered_ms'],p['release_ms'],p['deadline_ms'],42000,'open','Y'),
         'sa': (a['orders'],'full',a['route'],z['started_ms']), 'ea': z['arrived_ms']}
    def ms(v):
        return int(v)*1000 if v else None
    for i, rows in zip('bcdefg',zip(*tables,strict=True),strict=True):
        for r in rows:
            assert [r['match'],r['actor'],int(r['slot']),r['source'],int(r['window'])] == goals[i]['key']
        u,v,w = rows
        assert ms(u['deadline']) == goals[i]['deadline_ms']
        x['p'+i] = (*map(ms,[u[f] for f in ('receipt','free','deadline','travel')]),u['path'],'Y')
        x['s'+i] = (v['orders'],v['order_covered'],v['route'],ms(v['start']))
        x['e'+i] = ms(w['arrival'])
        x['scan.'+i] = 'closed@1' if i!='g' else None
    for i,rec in registry['task_windows'].items():
        formed = p['goal_ms'] if i=='a' else goals[i]['formed_ms']
        assert formed==rec['open_ms']
        assert rec['key']==['FG-0'+MATCH[i],'U',1,i,2 if i=='c' else 1]
        x['task.'+i] = (rec['open_ms'],rec['next_ms'])
        x['result.'+i] = (rec['open_ms'],rec['next_ms'])
    return x, reference, ports


def put(seq, pos, val):
    return (*seq[:pos],val,*seq[pos+1:])


def nat(x):
    return type(x) is int and x >= 0

AXIS = ('G1','guard','early',1,1,2,((4,4),)*4)
CLAIM = ('Study@1','A-D@1','early-delivery@1','G1',150000,'study','round1')


def seed(x):
    f = dict(x, cut=('A0',[]), next=('A1',[]), pov='U', review=True, initial='O0@1', family='defend',
             N27=None, mode='route', control='same', scope='study', permit=(1,True,'north','old@1'),
             north=('old@1',100,2),south=('new@1',100,None),
             map1=(0,1,2,2,1,True),map2=(2,1,0,2,1,True),
             **{'P14.4':'no new sample','P13.4':'no holdout','P14.3':'pending',
                'B.receipt':102000,'C.receipt':102000,'D.receipt':None,'V.receipt':None})
    for i,t in zip('ABCD',[147000,151000,147000,None]):
        f['pre.'+i] = ('gather' if i=='C' else 'defend',['turn','outer'],105000,4,0,True,i)
        f['end.'+i] = (i+'@1',t)
        f['axis.'+i] = AXIS
        f['revision.'+i] = i+'-prefix@1'
    f['research'] = CLAIM
    f['discoveryRight'] = (1,'study',True)
    f['currentRuling'] = 'N27@1'
    return f


def qualify(g,i):
    if i=='f':
        license_ = g('f.license')
        if not (type(license_) in (tuple,list) and len(license_)==2 and nat(license_[0])
                and license_[0] in (1,3) and license_[1] is True):
            return None
    heard,free,d,t,path,goal = g('p'+i)
    base = g('g1.time')
    q = g('exception')[1] if i=='a' else 0
    r = max(heard,free) if nat(heard) and nat(free) else None
    latest = d-base-q if nat(d) and t==base and q is not None else None
    slack = latest-r if None not in (latest,r) else None
    lower = max([0]+[n for n in (heard,free) if nat(n)])
    bound = (t if nat(t) and t>0 else 1)+(q if nat(q) else 0)
    hard = path=='blocked' or goal=='N' or nat(d) and lower+bound>d
    ok = slack is not None and goal=='Y' and path=='open'
    return ('N' if hard else 'Y' if ok else 'U',r,latest,slack,d,base+q if latest is not None else None,path,goal)

# Independent classroom attestations. A receipt is local to its input key,
# edition of the task, exact closed interval, and active permission.
EMPTY = 'empty timely@2'
NEVER = 'none ever@2'
TASK = {i:(s*1000,1749000 if i=='b' else None)
        for i,s in zip(WINDOWS,(1488,1499,1749,1499,1489,1508,1509))}
WINDOW = {i:(s*1000,1758000 if i=='c' else 1518000)
          for i,s in zip(WINDOWS,(1512,1505,1754,1510,1500,1511,1513))}


def covered(g,i,r,l,cover):
    if cover!='full' or digest(g('task.'+i))!=digest(TASK[i]):
        return None
    proof = g('scan.'+i,f'{i}/V1/[{r},{l}] closed scan and exclusions')
    if type(proof) is not str:
        return None
    if i!='a':
        if i=='f' and g('f.license')[0]!=1:
            return proof if proof=='closed@3' and (r,l)==WINDOW[i] else None
        if (r,l)==WINDOW[i] and proof in ('closed@1',EMPTY,NEVER):
            return proof
        # Only these two reissued, shorter test ranges are covered.
        if i=='d' and r==1510000 and (proof,l) in (
                ('d-point@2',r),('d-pair@2',r+1)):
            return proof
        return None
    # C5 must belong to the same effective rule and precise interval.
    original = (1512000,1518000,'bookA@1')
    signed = {'C5@1':original,'C5@2':original,'C5@3':original,
              'point@2':(1512000,1512000,'bookB@1'),
              'closed@2':(1512000,1512001,'bookB@2'),
              'empty timely@2':original,'none ever@2':original,
              'C5@wider':(1512000,1518001,'bookA@1')}
    epoch = g('C5.epoch')
    required = {'C5@2':2,'C5@3':3}.get(proof,1)
    if nat(epoch) and epoch==required and signed.get(proof)==(r,l,g('patch')[0]):
        return proof


def choose(g,i):
    pre = g('Q'+i)
    if not pre or pre[0]!='Y':
        return '-'
    _,cover,path,start = g('s'+i)
    r,l = pre[1:3]
    lower,high = g('task.'+i)
    owned = nat(start) and start>=lower and (high is None or start<high)
    timely = owned and r<=start<=l
    complete = covered(g,i,r,l,cover)
    if complete==NEVER:
        return 'U' if owned or start is None and g('started.'+i) is True else 'N'
    if complete==EMPTY:
        return 'U' if timely and path=='outer' else 'N'
    if timely and path=='outer':
        return 'Y'
    if start is None:
        return 'U'
    if complete and nat(start) and (not owned or start<r or start>l or path=='short'):
        return 'N'
    return 'U'


def aggregate(labels):
    # X excluded, ? eligibility unknown, U choice unknown.
    by_game = defaultdict(list)
    for i,v in labels.items():
        if v!='X':
            by_game[MATCH[i]].append(v)
    games = {m:'Y' if 'Y' in vals else 'N' if set(vals)=={'N'} else 'U'
             for m,vals in by_game.items()}
    def calc(rows):
        certain = ''.join(i for i,v in rows.items() if v in ('Y','N'))
        yes = ''.join(i for i,v in rows.items() if v=='Y')
        missing = ''.join(i for i,v in rows.items() if v not in ('Y','N','X'))
        return [sum(v=='Y' for v in rows.values()),sum(v in ('Y','N') for v in rows.values())],certain,yes,missing
    ad,w,yes,u = calc(labels)
    pr,m,seen,v = calc(games)
    return dict(adopt=ad,presence=pr,windows=w,yes=yes,pending=u,games=m,seen=seen,unknownGames=v)


def feasible(g,i,pre,choice,lag):
    """Generate distinct pairs, staying within each candidate result horizon."""
    _,ready,last,_,deadline,*_ = pre
    _,cover,path,start = g('s'+i)
    opened,upper = g('task.'+i)
    lower = max(opened,ready)
    fixed = nat(start)
    must = fixed or g('started.'+i) is True
    complete = covered(g,i,ready,last,cover)
    possibles = set()
    for outcome in ('NY' if lag is None else 'Y' if lag<=0 else 'N'):
        # A hypothetical late or missing arrival sets no additional upper bound.
        end = deadline+lag if lag is not None else deadline if outcome=='Y' else None
        if upper is not None:
            end = upper-1 if end is None else min(end,upper-1)
        if end is not None and max(lower,start if fixed else lower)>end:
            continue
        latest = last if end is None else min(last,end)
        # A missed route cannot create a second known start. The conjecture
        # may resolve the very same reading, even under a full scan.
        same = path!='short' and lower<=(start if fixed else lower)<=latest
        spare = not complete and lower<=latest
        if spare and path=='short' and must:
            if fixed:
                spare = not lower==start==latest
            else:
                spare = end is None or end>lower
        if choice!='N' and (same or spare):
            possibles.add('Y'+outcome)
        # Without a positive existence witness the order can remain unexecuted.
        # With one, a known outer start needs a legal millisecond after L
        # before it can support a non-adoption hypothesis.
        forced = (must and path=='outer' and
                  (start<=last if fixed else end is not None and end<=last))
        if choice!='Y' and not forced:
            possibles.add('N'+outcome)
    return sorted(possibles)


def contradicted(g,i,q,start,point):
    if q[0]!='Y':
        return False
    _,cover,path,_ = g('s'+i)
    _,r,l,*_ = q
    proof = covered(g,i,r,l,cover)
    if proof not in (EMPTY,NEVER):
        return False
    if nat(start):
        return proof==NEVER or path=='outer' and r<=start<=l
    if g('started.'+i) is not True:
        return False
    upper = g('task.'+i)[1]
    forced = nat(point) and point<=l or upper is not None and upper-1<=l
    return proof==NEVER or path=='outer' and forced


def combinations(g,rows,issues):
    """V1 only. Action-bound task windows are independent of result lookups."""
    options,blocks = {},{}
    for i,(pre,choice,lag) in rows.items():
        if pre[0]!='Y':
            continue
        _,ready,last,_,deadline,*_ = pre
        _,cover,path,start = g('s'+i)
        opened,upper = g('task.'+i)
        lower = max(opened,ready)
        why = issues.get(i,{})
        if (why.get('action') or why.get('result') in ('WINDOW_UNKNOWN','START_OUTSIDE')
                or nat(start) and start<lower
                or upper is not None and (lower>=upper or nat(start) and start>=upper)):
            blocks[i] = 'unresolved_task_binding'
            continue
        options[i] = feasible(g,i,pre,choice,lag)
        if not options[i]:
            blocks[i] = 'unresolved_task_binding'
    trials,defined = [],[]
    if options and not blocks:
        for selection in product(*options.values()):
            counts = Counter(selection)
            yes = counts['YY']+counts['YN']
            no = len(selection)-yes
            difference = None
            if yes and no:
                difference = Fraction(counts['YY'],yes)-Fraction(counts['NY'],no)
                defined.append(difference)
            trials.append(dict(pairs=dict(zip(options,selection)),
                               delta=None if difference is None else str(difference)))
    bounds = [[d.numerator,d.denominator] for d in (min(defined),max(defined))] if defined else None
    reason = ('unresolved_task_binding' if blocks else 'no_eligible_window' if not options
              else 'no_defined_completion' if not defined else None)
    return dict(stop_bounds=bool(blocks),blocked=''.join(blocks),bounds=bounds,trials=trials,reason=reason,
                undefined=len(trials)-len(defined),unavailable={} if not reason else {'bounds':reason},
                scans=''.join(i for i in rows if nat(g('e'+i))))


def stats(g):
    rows = {i:row[:3] for i,row in g('sample').items()}
    labels = {i:choice if pre[0]=='Y' else '?' if pre[0]=='U' else 'X'
              for i,(pre,choice,lag) in rows.items()}
    result = aggregate(labels)
    known = {i:lag for i,(pre,_,lag) in rows.items() if pre[0]=='Y' and lag is not None}
    def arm(symbol):
        vals = [lag for i,lag in known.items() if labels[i]==symbol]
        return [sum(t<=0 for t in vals),len(vals)]
    a,b = arm('Y'),arm('N')
    delta = str(Fraction(*a)-Fraction(*b)) if a[1] and b[1] else None
    issues = g('issues')
    return dict(result,issues=issues,**combinations(g,rows,issues),arrival=[sum(t<=0 for t in known.values()),len(known)],
                outcomes=''.join(known),labels=labels,groups=[a,b],delta=delta,
                counter=[i for i,t in known.items() if t>0 and labels[i]=='Y'],
                converse=[i for i,t in known.items() if t<=0 and labels[i]=='N'],
                gaps=[i for i,(pre,c,t) in rows.items() if pre[0]=='U' or
                      (pre[0]=='Y' and (t is None or c not in ('Y','N')))])


def scan(g,k,lo):
    row = g(k,f'U/risk/[{lo},{lo+4000})')
    if not (row and row[0] and type(row[1]) is list and all(nat(t) for t in row[1])):
        return None
    return sorted(t for t in row[1] if lo<=t<lo+4000)


def columns(row,n):
    return tuple(row[:n])+(None,)*(n-len(row)) if type(row) in (tuple,list) else (None,)*n


def named(value):
    return type(value) is str and bool(value.strip()) and value not in ('unknown','未知')


def screen(p,axis,observed):
    goal,actions,order,count,cost,open_,root = columns(p,7)
    hard,gaps = [],[]
    def check(key,known,ok=True):
        if not known:
            gaps.append(key)
        elif not ok:
            hard.append(key)
    check('prefix',type(p) in (tuple,list) and len(p)==7)
    check('root',named(root))
    check('observer',observed)
    check('target',goal in ('defend','gather'),goal=='defend')
    check('command',nat(order),nat(order) and 100000<order<=105000)
    check('team',nat(count),nat(count) and count>=4)
    if nat(count) and count>4:
        gaps.append('allocation')
    check('cost',nat(cost),cost==0)
    check('open',type(open_) is bool,open_ is True)
    for action,key in zip(columns(actions,2),('turn','outer')):
        check(key,named(action),action==key)
    if type(actions) in (tuple,list) and len(actions)>2:
        gaps.append('action scope')
    build,role,stage,x,y,scale,windows = columns(axis,7)
    check('build',named(build),build==CLAIM[3])
    check('role',named(role))
    check('stage',named(stage))
    check('x',nat(x))
    check('y',nat(y))
    check('scale',nat(scale) and scale>0)
    if not axis_ready(axis):
        gaps.append('axis')
        for j,pair in enumerate(columns(windows,4)):
            used,total = columns(pair,2)
            check('load.'+str(j),nat(used) and nat(total) and 0<total>=used)
    return hard,gaps


def find(g,i):
    p = g('pre.'+i)
    who = g('pov') if i=='A' else i
    hard,gaps = screen(p,g('axis.'+i),i!='A' or who in ('U','V'))
    if hard:
        return 'other' if 'target' in hard else 'excluded'
    if gaps:
        return 'observer?' if 'observer' in gaps else 'missing'
    goal,actions,order,count,cost,open_,root = p
    times = g('scan0') if who=='U' else [g(who+'.receipt')]
    if times==[]:
        return 'empty'
    t = times[0] if times else None
    if not nat(t):
        return 'missing'
    if not 100000<=t<104000 or t>=order:
        return 'excluded'
    return ('N18',root,t,order,list(actions))


def permission(g):
    right = g('discoveryRight')
    if not (type(right) in (list,tuple) and len(right)==3 and nat(right[0]) and right[0]>0
            and right[1]=='study' and right[2] is True):
        return 'no right'
    if digest(g('research'))!=digest(CLAIM):
        return 'other study'
    return None


def known_prefix(raw):
    goal,actions,order,team,cost,road,_ = columns(raw,7)
    return (goal if goal in ('defend','gather') else None,
            [v if named(v) else None for v in columns(actions,2)],
            *(v if nat(v) else None for v in (order,team,cost)),
            road if type(road) is bool else None)


def known_axis(axis):
    build,role,stage,x,y,scale,windows = columns(axis,7)
    return (*(v if named(v) else None for v in (build,role,stage)),
            *(v if nat(v) else None for v in (x,y)),
            scale if nat(scale) and scale>0 else None,
            [[v if nat(v) else None for v in columns(pair,2)] for pair in columns(windows,4)])


def incompatible(records):
    # Compare only known leaves at the same position. A gap cannot conceal
    # a contradiction elsewhere, and missing tails have no contrary value.
    observed = {}
    def visit(item,path):
        if type(item) in (tuple,list):
            return any(visit(value,path+(j,)) for j,value in enumerate(item))
        if item is None or type(item) is str and not named(item):
            return False
        value = digest(item)
        return observed.setdefault(path,value)!=value
    return any(visit(item,()) for item in records)


def group(g):
    reason = permission(g)
    if reason:
        return dict(closed=reason,prefix={},proofs={},aliases={},roots={},disputed=[],pending=[],
                    excluded=[],seal=False,axes={},hard={},gaps={},missing_axis=[],clusters={},cluster=None)
    # Register every known alias first, even if its local observation will fail.
    raw = {i:g('pre.'+i) for i in 'ABCD'}
    aliases = defaultdict(list)
    for i,p in raw.items():
        if type(p) in (list,tuple) and len(p)>=7 and named(p[6]):
            aliases[p[6]].append(i)
    pieces = {i:g('find.'+i) for i in raw}
    proofs = {i:(g('revision.'+i),g.proof('find.'+i)) for i in raw}
    signals,axes,hard,gaps = {},{},{},{}
    for i,p in raw.items():
        axes[i] = g('axis.'+i)
        hard[i],gaps[i] = screen(p,axes[i],i!='A' or g('pov') in ('U','V'))
        if not named(proofs[i][0]):
            gaps[i].append('revision')
    for ids in aliases.values():
        for i in ids:
            if len(ids)>1:
                who = g('pov') if i=='A' else i
                if who=='U':
                    report = g('scan0')
                    signal = 'empty' if report==[] else report[0] if report else None
                elif i!='A' or who=='V':
                    at = g(who+'.receipt')
                    signal = at if nat(at) else None
                else:
                    signal = None
                signals[i] = signal if signal=='empty' or nat(signal) else None
                command = raw[i][2]
                if signal=='empty':
                    hard[i].append('empty')
                elif not nat(signal):
                    gaps[i].append('receipt')
                elif not 100000<=signal<104000 or nat(command) and signal>=command:
                    hard[i].append('receipt')
            elif not hard[i] and not (set(gaps[i])-{'revision'}):
                if pieces[i]=='missing':
                    gaps[i].append('receipt')
                elif pieces[i] in ('empty','excluded'):
                    hard[i].append('empty' if pieces[i]=='empty' else 'receipt')
    initial = g('initial') if g('review') is True else None
    seal = initial in ('O0@1','O0@2')
    valid,disputed,pending,excluded,missing_axis = {},[],[],[],[]
    by_shape,causes = defaultdict(list),{}
    for root,ids in sorted(aliases.items()):
        good = [i for i in ids if type(pieces[i]) is tuple]
        rejected = [i for i in ids if pieces[i] in ('empty','excluded','other')]
        # Distinguish a direct contradiction from an unobserved field.
        differences = dict(
            fields=incompatible(known_prefix(raw[i]) for i in ids),
            exclusion=bool(good and rejected),
            selected=incompatible(pieces[i] for i in good),
            axes=incompatible(known_axis(axes[i]) for i in ids),
            receipts=incompatible(signals.get(i) for i in ids))
        if any(differences.values()):
            causes[root] = [name for name,changed in differences.items() if changed]
            disputed.append(root)
            continue
        if any(hard[i] for i in ids):
            excluded.append(root)
            continue
        if len(good)!=len(ids) or any(gaps[i] for i in ids):
            pending.append(root)
            if any(not axis_ready(axes[i]) for i in ids):
                missing_axis.append(root)
            continue
        valid[root] = ids
        if seal:
            i = ids[0]
            by_shape[digest([pieces[i][2:],axes[i]])].append(root)
    clusters = {}
    for shape,members in by_shape.items():
        if len(members)>=2:
            tag = ('ER02' if members==['A','B'] else 'ER-'+digest([shape,members])[:12])
            clusters[tag] = dict(roots=members,shape=shape)
    return dict(prefix=pieces,proofs=proofs,aliases=dict(aliases),roots=valid,
                disputed=disputed,pending=pending,excluded=excluded,seal=seal,initial=initial,
                axes=axes,hard=hard,gaps=gaps,signals=signals,causes=causes,missing_axis=missing_axis,clusters=clusters,
                cluster=next(iter(clusters)) if len(clusters)==1 else None)


def axis_ready(axis):
    if type(axis) not in (tuple,list) or len(axis)!=7:
        return False
    build,role,stage,x,y,scale,windows = axis
    return (all(named(word) for word in (build,role,stage))
            and all(nat(n) for n in (x,y,scale)) and 0<scale>=max(x,y)
            and type(windows) in (tuple,list) and len(windows)==4
            and all(type(pair) in (tuple,list) and len(pair)==2 and
                    all(nat(n) for n in pair) and 0<pair[1]>=pair[0] for pair in windows))


# Independent classroom receipts. The issued commitment, including all
# upstream references, never changes when new evidence is read.
RULINGS = {'N27@1':'bb9fe052fcbf866f06c461fe312444a114dc0b5baf3e7a6dfb0c7d984f7e19e2', 'N27@2':'e925b988dea40238c1f28e8a6e68f2e5ed7237f1147bd7947d1e30ae6ceb7f4f'}


def matter(g,a,root,ids,votes):
    return dict(root=root,witnesses=ids,votes=votes,observer=g('pov') if 'A' in ids else None,
                sample=g('research'),right=g('discoveryRight'),initial=a['initial'],
                prefix={i:(a['prefix'][i],a['proofs'][i],a['axes'][i]) for i in ids})


def examine(i,vote,order):
    if (type(vote) not in (tuple,list) or len(vote) not in (2,3)
            or not named(vote[0])):
        return 'missing record'
    at = vote[1]
    if len(vote)==3:
        meta = vote[2]
        if type(meta) not in (tuple,list) or len(meta)!=3:
            return 'unknown binding'
        task,clock,relation = meta
        if task!=i:
            return 'wrong task'
        if clock!='game-ms':
            return 'wrong clock'
    else:
        # Default case: authorized same-task read, no within-tick order.
        relation = None
    if at is None:
        return 'unobserved'
    if not nat(at):
        return 'invalid time'
    if at<order:
        return 'before command'
    if relation=='before':
        return 'reversed'
    if at==order and relation!='after':
        return 'no sequence'
    if relation not in (None,'after'):
        return 'bad sequence'
    return 'valid'


def challenge(g):
    a = g('group')
    trials = {}
    if not a['seal']:
        return trials
    for root,ids in a['roots'].items():
        votes = {i:g('end.'+i) for i in ids}
        audit = {i:examine(i,votes[i],a['prefix'][i][3]) for i in ids}
        proof = dict(votes=votes,audit=audit)
        if 'missing record' in audit.values():
            trials[root] = [proof,'missing record',None]
            continue
        times = {i:votes[i][1] for i in ids if audit[i]=='valid'}
        status,t = 'uncertain',None
        if len(set(times.values()))>1:
            decision = g('N27')
            current = g('currentRuling')
            valid = type(current) is str and current in RULINGS
            binding = digest(matter(g,a,root,ids,votes))
            ticket = (current,root,votes,'B','independent','clock')
            if (valid and binding==RULINGS[current] and digest(decision)==digest(ticket)
                    and 'B' in times):
                proof['applied'] = current
                t = times['B']
            else:
                status = 'dispute'
        elif times:
            t = next(iter(times.values()))
        if t is not None:
            status = 'support' if t<=CLAIM[4] else 'refute'
        trials[root] = [proof,status,None if t is None else CLAIM[4]-t]
    return trials


def timing(length,speed):
    if nat(length) and nat(speed) and speed:
        return (length*1000+speed-1)//speed


def target(g):
    grant = g('permit')
    if type(grant) not in (tuple,list) or len(grant)!=4:
        return None
    epoch,allow,name,ref = grant
    if not (nat(epoch) and epoch>0 and allow is True and name in ('north','south')
            and named(ref) and g('scope')=='study'):
        return None
    row = g(name)
    if type(row) in (tuple,list) and len(row)==3:
        rev,dist,speed = row
        if rev==ref and (time:=timing(dist,speed)):
            return (time,rev,epoch)


def version(g):
    new = g('g2.time')
    if not new:
        return None
    q,r,l,s,d,old,path,goal = g('G1.case')
    if s is not None and path=='open' and goal=='Y':
        return [new[0]-old,s-(new[0]-old)]


def align(g):
    if not g('version') or g('mode')!='slope':
        return None
    x,y = g('map1'),g('map2')
    if not all(z and len(z)==6 and all(nat(n) for n in z[:3]) and set(z[:3])=={0,1,2} for z in (x,y)):
        return 'anchors?'
    transforms = [k for k in [0,1] if all(a==(2-b if k else b) for a,b in zip(x[:3],y[:3]))]
    if len(transforms)!=1:
        return 'anchors?'
    a,b = x[5],y[5]
    route = ('unknown' if any(type(t)!=bool for t in [a,b])
             else 'changed' if a!=b else 'open' if a else 'blocked')
    slopes = [z[3]-z[4] if all(type(n)==int for n in z[3:5]) else None for z in (x,y)]
    return (transforms[0],route,slopes,None if None in slopes else slopes[1]-slopes[0],
            'reject' if a is False or b is False else 'pass' if route=='open' else 'pending')


def contrast(g):
    f = g('frame')
    if type(f)!=tuple or f[3]!=0 or f[2][0]<=0:
        return None
    control = g('control')
    def arrow(n,down):
        return max(1,max(n-3,0)*(3 if down else 2)//2)
    if control in ('flat','same'):
        return [arrow(10,True)-arrow(8,control=='same'),control]

def compare(g):
    v = g('version')
    if v is not None:
        mode = g('mode')
        if mode=='slope':
            return [v,g('frame'),g('slope')]
        return [v] if mode=='route' else [v,'mode?']


def transfer(g):
    b = g('X21.b')
    if not b:
        return None
    a,h,j = g('X21.a'),g('P13.4'),g('P14.3')
    state = 'time only'
    if len(b)>1:
        if type(b[1])!=tuple or b[1][-1]!='pass' or b[1][3]!=0 or not b[2]:
            state = 'blocked' if type(b[1])==tuple and b[1][-1]=='reject' else 'partial'
        elif b[2][1]!='same':
            state = 'mixed'
    return dict(original=a,comparison=b,holdout=h,revision=j,scope='no extension',
                action='suspend' if j=='failed' else state)


def explain(g,k,start,t):
    registered = g('result.'+k)
    if not (type(registered) in (tuple,list) and len(registered)==2 and nat(registered[0])
            and (registered[1] is None or nat(registered[1]))
            and tuple(registered)==tuple(g('task.'+k))):
        return 'WINDOW_UNKNOWN'
    low,high = registered
    earliest = max([low]+[n for n in g('p'+k)[:2] if nat(n)])
    if t<earliest:
        return 'BEFORE_WINDOW'
    if high is not None and t>=high:
        return 'AFTER_WINDOW'
    if nat(start):
        if start<earliest or high is not None and start>=high:
            return 'START_OUTSIDE'
        if t<start:
            return 'BEFORE_START'


def formula(k,g):
    if k=='exception':
        ref,hits = g('patch','G1/outer/a@1512000')
        return len(hits),sum(hits)
    if k=='g1.time':
        return timing(*g('G1'))
    if k=='near':
        return timing(*g('short'))
    if k[0]=='Q':
        return qualify(g,k[1])
    if k[0]=='C':
        return choose(g,k[1])
    if k in WINDOWS and len(k)==1:
        q = g('Q'+k)
        if q:
            c = g('C'+k)
            t = g('e'+k)
            start = g('s'+k)[3]
            if any(n is not None and not nat(n) for n in (start,t)):
                raise ValueError('invalid classroom clock')
            low,upp = g('task.'+k)
            action = 'OUTSIDE_TASK' if nat(start) and (start<low or upp is not None and start>=upp) else None
            result = explain(g,k,start,t) if nat(t) else None
            # Selection was sealed without reading results. Contradictions
            # uncovered by a valid arrival are quarantined at this join.
            if not action and contradicted(g,k,q,start,t if not result else None):
                c,action = 'U','START_CONFLICT'
            issue = dict(action=action,result=result) if action or result else None
            return q,c,(t-q[4] if not result and nat(t) and nat(q[4]) else None),issue
        return None
    if k=='issues':
        return {i:g(i)[3] for i in WINDOWS if g(i) and g(i)[3]}
    if k=='sample':
        return {i:row for i in WINDOWS if (row:=g(i))}
    if k=='rates':
        return stats(g)
    if k=='limits':
        return 'refuted' if g('rates')['counter'] else 'not proven'
    if k in ('scan0','scan1') or k.startswith('find.'):
        if permission(g):
            return None
    if k=='scan0':
        return scan(g,'cut',100000)
    if k=='scan1':
        return scan(g,'next',104000)
    if k.startswith('find.'):
        return find(g,k[-1])
    if k=='group':
        return group(g)
    if k=='lineage':
        if g('group').get('closed'):
            return 'closed'
        if not g('group')['seal']:
            return 'awaiting review'
        if not g('group')['clusters']:
            return 'insufficient'
        return {'defend':'variant','rescue':'adjacent'}.get(g('family'),'unknown')
    if k=='test':
        return challenge(g)
    if k=='X22.c':
        return [g('group'),g('lineage'),g('test')]
    if k=='X22.d':
        summary = g('X22.c')
        return [summary,None if summary[0].get('closed') else g('P14.4')]
    if k=='G1.case':
        return g('Qa')
    if k=='X21.a':
        return dict(case=g('G1.case'),sample=g('sample'),claim=g('limits'),rates=g('rates'))
    if k in CHANNEL:
        return g('X21.c')
    return {'g2.time':target,'version':version,'frame':align,'slope':contrast,
            'X21.b':compare,'X21.c':transfer}[k](g)


# Seal each stratum before accessing the next. No result -> prefix dependency.
STAGES = [['exception','g1.time','near','scan0','scan1'],
          ['Q'+i for i in WINDOWS]+['find.'+i for i in 'ABCD'],
          ['C'+i for i in WINDOWS]+['group'],
          [*WINDOWS,'issues','sample','rates','limits','lineage','test','X22.c','X22.d',
           'G1.case','X21.a','g2.time','version','frame','slope','X21.b','X21.c',*CHANNEL]]
KEYS = sum(STAGES,[])
ABSENT = {'no_file': True}


def build(x,base=None,dirty=None):
    out = {} if base is None else {k:v for k,v in base.items() if k not in dirty}
    def compute(k):
        if k in out:
            return out[k]
        reads = {}
        def get(key,selector=''):
            if key in KEYS:
                assert base is None or key in out
                val,_,sig = compute(key)
            else:
                val = x.get(key)
                sig = digest(x.get(key,ABSENT))
            reads[key] = (sig,selector)
            return val
        # Only already-read proofs are accessible, without further source reads.
        get.proof = lambda name: reads[name][0]
        value = formula(k,get)
        out[k] = value,reads,digest([k,value,reads])
        return out[k]
    for stage in STAGES:
        for k in stage if base is not None else reversed(stage):
            compute(k)
    return out


def edges(table):
    return {(r,k) for k,(_,reads,_) in table.items() for r in reads}


def changed(x,y):
    return {k for k in x.keys()|y.keys() if digest(x.get(k,ABSENT))!=digest(y.get(k,ABSENT))}


def audit_index(table,reverse):
    # Reconstruct trusted forward pairs independently of reverse traversal.
    truth = {(dependency,consumer) for consumer in table
             for dependency in table[consumer][1]}
    indexed = {(source,target) for source,targets in reverse.items() for target in targets}
    return dict(missing=sorted(truth-indexed),extra=sorted(indexed-truth),
                accepted=truth==indexed)


def recompute(x,y,table,omit=None,reset=False,trace=None):
    reverse = defaultdict(set)
    for a,b in edges(table)-({omit} if omit else set()):
        reverse[a].add(b)
    inspected = audit_index(table,reverse)
    if omit is None:
        assert inspected['accepted']
    else:
        # Isolated diagnostic branch; never used to serve the next revision.
        assert not inspected['accepted'] and inspected['missing']==[omit]
    if trace is not None:
        trace.update(inspected)
    todo = list(changed(x,y))
    affected = set(KEYS) if reset else set()
    while todo:
        for k in reverse[todo.pop()]-affected:
            affected.add(k)
            todo.append(k)
    local = build(y,table,affected)
    full = build(y)
    delta = {k for k in full.keys()|local.keys() if local.get(k)!=full.get(k)}
    if trace is not None:
        trace['different'] = sorted(delta)
    if omit is None:
        assert not delta
        # Update the maintained index independently from full rerun
        ix = {(a,b) for a,b in edges(table) if b not in affected}
        ix.update(edges({k:local[k] for k in affected}))
        assert ix==edges(full)
    else:
        assert omit in edges(table)
    return local,affected,delta


def values(t):
    return {k:t[k][0] for k in KEYS}


def log(before,t,dirty):
    v = values(t)
    def mark(k):
        return ('.' if k not in dirty else 'V' if before[k][0]!=t[k][0]
                else 'D' if before[k]!=t[k] else 'R')
    return dict(mask=''.join(map(mark,KEYS)),reads={k:t[k][1] for k in KEYS if k in dirty},
                values={k:v[k] for k in dirty},proof=digest(t))

def sequence(x):
    old = x['pre.B']
    a,b = x['map1'],x['map2']
    decision = ('N27@1','A',{'A':('A@1',147000),'B':('B@2',170000)},'B','independent','clock')
    c = x['sc']
    return {
      '01':{'next':('A2',[104000])}, '02':{'cut':('A3',[102000])},
      '03':{'end.B':('B@equal',150000)}, '04':{'end.B':x['end.B'],'family':'rescue'},
      '05':{'pov':'V'},'06':{'cut':('A4',[102000])},
      '07':{'pov':'U','review':False},'08':{'pre.B':put(old,6,'A'),'review':True},
      '08a':{'end.B':('B@2',170000)},'08b':{'N27':decision},
      '08c':{'end.A':('A@2',147001)},'08d':{'end.A':x['end.A'],'N27':None},
      '08e':{'end.A':('A@3',170000)},'08f':{'end.A':('A@4',None)},
      '08g':{'end.B':('B@3',None)},
      '08h':{'end.A':x['end.A'],'end.B':x['end.B'],'B.receipt':102001},
      '08i':{'B.receipt':102000},'09':{'pre.B':old,'family':'defend'},
      '09a':{'B.receipt':99999},'09b':{'B.receipt':102000,'pre.B':put(old,2,105001)},
      '09c':{'pre.B':old},'09d':{'P14.4':'audit missing'},
      '10':{'patch':('bookB@1',[6000]),'scan.a':'point@2'},'10a':{'patch':('bookB@2',[5999]),'scan.a':'closed@2'},
      '11':{'patch':('bookC@1',[6001])},'12':{'patch':x['patch'],'f.license':(2,False),'C5.epoch':2,'scan.a':'C5@2'},
      '13':{'f.license':(3,True),'scan.f':'closed@3','scan.a':'C5@3','C5.epoch':3},
      '13a':{'sc':put(c,1,'gap')},'13b':{'sc':('','gap','outer',1758000)},
      '13c':{'sc':('','gap','outer',1759000)},'13d':{'sc':('','gap','outer',None)},
      '13e':{'sc':('','full','outer',None),'scan.c':'none ever@2'},'13f':{'sc':c,'scan.c':x['scan.c']},
      '13g':{'ec':1799000},'13h':{'ec':None},'13i':{'ec':x['ec']},
      '13j':{'P13.4':'exposed'},'13k':{'P14.3':'failed'},
      '13l':{'P13.4':'short@3','P14.3':'pending@3'},
      '14':{'control':'flat'},'15':{'mode':'slope'},'16':{'control':'same'},
      '17':{'map2':(2,1,0,1,2,True)},'18':{'map2':put(b,3,None)},
      '19':{'map2':put(b,5,False)},'20':{'map2':b},'20a':{'map1':put(a,4,None)},
      '20b':{'map1':put(a,3,1),'map2':put(b,3,1)},'20c':{'map1':a,'map2':b},
      '21':{'scope':'recommend'},'22':{'scope':'study'},
      '23':{'permit':(2,False,'north','old@1')},'24':{'permit':(2,False,'north','old@1')},
      '25':{'permit':(3,True,'south','new@1')},
      '26':{'permit':(4,True,'south','new@2'),'south':('new@2',100,2)},
      '27':{'north':('old@2',108,2)}, '28':{'mode':'route'}
    }


BROKEN = {'02':('cut','scan0'),'05':('pov','find.A'),'06':('cut','scan0'),
          '08a':('end.B','test'),'08b':('N27','test'),'09d':('P14.4','X22.d'),
          '10':('patch','exception'),'13a':('sc','Cc'),'13i':('rates','limits'),
          '13g':('X21.a','X21.c'),'13j':('P13.4','X21.c'),'13k':('P14.3','X21.c'),
          '16':('X21.b','X21.c'),'15':('mode','X21.b'),'23':('permit','g2.time')}


def check(v,rates=None):
    r = v['rates']
    if rates:
        assert [r[k] for k in ('adopt','presence','arrival','delta')]==rates,r
    assert all(v[ch]==v['X21.c'] for ch in CHANNEL)
    if v['X21.c']:
        assert v['X21.c']['original']['rates']==r
    if not v['group'].get('closed'):
        assert v['find.C']=='other'


def main_steps(x,t):
    steps,saved,errors,mask = {},{},{},Counter()
    for n,patch in sequence(x).items():
        y = x|patch
        after,dirty,_ = recompute(x,y,t,reset=n=='28')
        if n in BROKEN:
            _,_,bad = recompute(x,y,t,omit=BROKEN[n])
            assert bad,n
            errors[n] = [BROKEN[n],sorted(bad)]
        if n=='13i':
            edge = ('limits','X21.a')
            audit = {}
            assert not recompute(x,y,t,omit=edge,trace=audit)[2]
            assert audit==dict(missing=[edge],extra=[],accepted=False,different=[])
            assert recompute(x,y,t,reset=True)[0]==after
            errors['parallel'] = [edge,[]]
        v = values(after)
        check(v)
        if n in ('13g','13h','13i'):
            assert {'X21.c',*CHANNEL}<=dirty and 'X21.b' not in dirty
        if n in ('21','23','24','25'):
            assert not v['X21.c'] and set(after['X21.c'][1])=={'X21.b'}
            if n!='25':
                assert not {'north','south'}&after['g2.time'][1].keys()
        if n in ('14','24','27'):
            assert not dirty
        if n=='28':
            assert len(dirty)==51
        if n=='06':
            assert dirty=={'scan0'} and v['scan0']==t['scan0'][0]
        if n=='07':
            assert not v['test'] and 'end.B' not in after['test'][1]
        if n=='05':
            assert 'scan0' not in after['find.A'][1]
        if n=='26':
            assert set(after['g2.time'][1])=={'permit','scope','south'}
        if n=='23':
            assert set(after['g2.time'][1])=={'permit'}
        steps[n] = dict(log(t,after,dirty),patch=patch,changed=sorted(changed(x,y)))
        if n=='13i':
            steps[n]['index_fault'] = audit
        mask.update(steps[n]['mask'])
        saved[n] = v
        x,t = y,after
    assert len(steps)==57 and len(errors)==16
    assert saved['01']['scan1']==[104000] and saved['01']['scan0']==[]
    assert saved['02']['group']['cluster']=='ER02'
    assert saved['02']['test']['B'][2]==-1000 and saved['03']['test']['B'][2]==0
    assert saved['04']['lineage']=='adjacent' and saved['09']['lineage']=='variant'
    for n in ('08','08a','08c','08d','08i'):
        assert saved[n]['test']['A'][1]=='dispute'
    for n in ('08b','08e','08f'):
        assert saved[n]['test']['A'][1]=='refute'
    assert saved['08g']['test']['A'][1]=='uncertain' and not saved['08h']['test']
    for n in ('09a','09b'):
        assert saved[n]['find.B']=='excluded'
    for n,s in [('10',0),('10a',1),('11',-1)]:
        assert saved[n]['Qa'][3]==s and saved[n]['version']==[2000+s,-2000]
    check(saved['11'],[[4,5],[3,4],[3,5],'-1/3'])
    check(saved['12'],[[4,5],[3,4],[2,5],'2/3'])
    check(saved['13'],[[4,6],[3,5],[3,6],'1/6'])
    assert not saved['12']['f'] and saved['12']['rates']['windows']=='abcde'
    for n,c in zip('abcdef','YYUUNY'):
        v = saved['13'+n]
        assert v['Cc']==c and bool(v['rates']['counter'])==(c=='Y')
    assert saved['13g']['limits']=='not proven' and 'c' in saved['13h']['rates']['gaps']
    assert saved['13i']['limits']=='refuted' and saved['13k']['X21.c']['action']=='suspend'
    assert saved['15']['slope']==[5,'flat'] and saved['16']['slope']==[3,'same']
    assert saved['17']['frame'][3]==-2 and saved['19']['frame'][-1]=='reject'
    assert all(saved[n]['slope'] is None for n in ('17','18','20a','20b'))
    assert saved['26']['g2.time']==(50000,'new@2',4)
    return steps,errors,dict(mask)


def exercise(x):
    start = x|{'cut':('A4',[102000]),'mode':'slope','V.receipt':102000}
    t = build(start)
    tests = defaultdict(dict)
    def probe(name,patch,drop=False):
        y = start|patch
        if drop:
            for k in patch:
                del y[k]
        local,dirty,_ = recompute(start,y,t)
        assert recompute(y,start,local)[0]==t
        v = values(local)
        check(v)
        tests[name][str(len(tests[name])+1)] = dict(patch=patch,drop=drop,keys=sorted(dirty),
                  proof=digest(local),A=v['find.A'],B=v['find.B'],test=v['test'],version=v['X21.b'],
                  claim=v['limits'],rates=v['rates'],action=v['X21.c']['action'] if v['X21.c'] else None)
        if name in ('membership','axis','seal','study','alias','ruling','partial','axisAlias','badBuild','mixed',
                    'crossAlias','crossObserver','tokens','crossAxis','endClock'):
            tests[name][str(len(tests[name]))].update(group=v['group'],lineage=v['lineage'],
                                   reads=sorted(local['test'][1]),group_reads=sorted(local['group'][1]))
        return v,local

    def discover(actor,patch,drop=False,expect='missing'):
        v,l = probe('discover',patch,drop)
        assert v['find.'+actor]==expect and 'end.'+actor not in l['test'][1]
        assert set(v['test'])==set('AB')-{actor} and not v['group']['cluster']
        assert all(t[k]==l[k] for k in CHANNEL)
        return l
    for actor in 'AB':
        r = 'pre.'+actor
        for i in range(7):
            discover(actor,{r:put(start[r],i,None)})
        for value,drop in [(None,True),(None,False),(('defend',),False)]:
            discover(actor,{r:value},drop)
    invalid = [(None,True),(None,False),('unbound',False),('',False)]
    for value,drop in invalid:
        b = discover('A',{'pov':value},drop,'observer?')
        assert set(b['find.A'][1])=={'pov','pre.A','axis.A','discoveryRight','research'}
    for value,drop in [(None,True),(None,False),(('A5',None),False),((None,[]),False)]:
        assert discover('A',{'cut':value},drop)['scan0'][0] is None
    discover('B',{'B.receipt':None},True)
    assert probe('discover',{'pov':'V'})[0]['group']['cluster']=='ER02'
    for i,value in [(2,105001),(3,3),(4,1),(5,False)]:
        discover('B',{'pre.B':put(start['pre.B'],i,value)},False,'excluded')

    def spatial(patch,drop=False):
        v,l = probe('map',patch,drop)
        assert all(t[k]==l[k] for k in ('version','X21.a','X22.d'))
        return v
    for k in ['map1','map2']:
        for i in range(6):
            v = spatial({k:put(start[k],i,None)})
            if i<3:
                assert v['frame']=='anchors?'
            elif i<5:
                assert v['frame'][3] is None and v['frame'][1]=='open'
            else:
                assert v['frame'][1]=='unknown'
            assert v['slope']==([3,'same'] if i==5 else None)
        for value,drop in [(None,True),(None,False),((0,),False)]:
            assert spatial({k:value},drop)['frame']=='anchors?'
    for value,drop in invalid:
        assert spatial({'mode':value},drop)['X21.b']==[[8000,-2000],'mode?']
        assert spatial({'control':value},drop)['slope'] is None
    for a,b,c in product([None,True,False],[None,True,False],[None,'flat','same']):
        v = spatial({'map1':put(start['map1'],5,a),'map2':put(start['map2'],5,b),'control':c})
        assert v['frame'][-1]==('reject' if False in [a,b] else 'pending' if None in [a,b] else 'pass')
        assert v['slope']=={'flat':[5,'flat'],'same':[3,'same'],None:None}[c]
        assert v['frame'][1]==('unknown' if None in [a,b] else 'changed' if a!=b else 'open' if a else 'blocked')
        assert v['X21.c']['action']==('blocked' if False in [a,b] else 'partial' if None in [a,b] or c is None
                                      else 'time only' if c=='same' else 'mixed')
    for site,path,coverage in product('dc',['unknown','',None,'other','outer','short'],['full','gap']):
        key = 's'+site
        v,_ = probe('route'+site,{key:put(put(x[key],2,path),1,coverage)})
        expected = 'Y' if path=='outer' else 'N' if path=='short' and coverage=='full' else 'U'
        assert v['C'+site]==expected
        assert v['rates']['adopt']=={'Y':[4,6],'N':[3,6],'U':[3,5]}[expected]
        assert v['rates']['presence']==([3,5] if site=='c' else {'Y':[3,5],'U':[2,4],'N':[2,5]}[expected])
        assert (site in v['rates']['gaps'])==(expected=='U')
    for site,j in product('ac',(0,1,3,4)):
        key = 'p'+site
        v,_ = probe('pre',{key:put(x[key],j,None)})
        assert v['Q'+site][0]=='U' and v[site][2]==(22000 if site=='a' else 3000)
        assert (v['X21.c'] is None)==(site=='a')
    for cov,ts,c in [('full',1753000,[3,6]),('gap',1753000,[3,5]),('full',1748999,[3,6]),('gap',1748999,[3,5])]:
        v,_ = probe('early',{'sc':('m3',cov,'outer',ts)})
        assert v['rates']['adopt']==c and v['rates']['arrival']==[3,5]
        assert v['rates']['presence']==[3,5] and v['rates']['delta']=='1/2'
        assert v['rates']['issues']['c']==dict(action=None if ts==1753000 else 'OUTSIDE_TASK',result='START_OUTSIDE')
    for k,patch,issue in [
            ('c',{'ec':1555000},'BEFORE_WINDOW'), ('c',{'ec':1757000},'BEFORE_START'),
            ('b',{'eb':1749000},'AFTER_WINDOW'), ('c',{'result.c':None},'WINDOW_UNKNOWN')]:
        v,_ = probe('registry',patch)
        assert v['rates']['issues'][k]['result']==issue
        assert v['rates']['adopt']==[4,6] and v[k][2] is None
    for i in 'abcdef':
        key = 's'+i
        for record,label in [(x['scan.'+i],'U'),('empty timely@2','N'),('none ever@2','N')]:
            v,_ = probe('absence',{key:put(x[key],3,None),'scan.'+i:record})
            assert v['C'+i]==label
    for r,f,travel in [(1518001,None,42000),(None,1518001,42000),(1560000,None,None),(None,None,1560001)]:
        v,_ = probe('bounds',{'pa':(r,f,1560000,travel,None,'Y')})
        assert v['Qa'][0]=='N' and v['Qa'][3] is None
    v,_ = probe('bounds',{'pa':(1554000,None,1560000,None,'open','Y'),'patch':('delay',[6000])})
    assert v['Qa'][0]=='N' and v['Qa'][3] is None
    for name,patch,expected in [
        ('gap',{'scan.a':None},[[4,5],[3,4],[3,6],'-1/3']),
        ('withdraw',{'pa':put(x['pa'],0,None)},[[4,5],[3,4],[3,5],'-1/3']),
        ('late',{'pa':put(x['pa'],0,1522000)},[[4,5],[3,4],[3,5],'-1/3']),
        ('fGap',{'scan.f':None},[[4,5],[3,4],[3,6],'2/3']),
        ('shortGap',{'sb':put(x['sb'],2,'short'),'pc':put(x['pc'],0,None)},[[2,5],[2,4],[3,5],'1/3']),
        ('absent',{'sc':('','full','unknown',None),'scan.c':None},[[3,5],[3,5],[3,6],'1/2'])]:
        v,_ = probe(name,patch)
        check(v,expected)
        if name=='late':
            assert v['version'][1]==-12000
    for a,b in product([149999,150000,150001,None],repeat=2):
        v,_ = probe('votes',{'pre.B':put(x['pre.B'],6,'A'),'end.A':('A@3',a),'end.B':('B@4',b)})
        known = [n for n in (a,b) if n is not None]
        expected = ('uncertain' if not known else 'dispute' if len(set(known))>1 else
                    'support' if max(known)<=150000 else 'refute')
        assert len(v['test'])==1 and v['test']['A'][1]==expected
    for a,b,d in product((False,True),repeat=3):
        patch = {'cut':('A4',[102000] if a else []),'B.receipt':102000 if b else None,
                 'D.receipt':102000 if d else None}
        v,_ = probe('membership',patch)
        expected = [i for i,present in zip('ABD',(a,b,d)) if present]
        grp = v['group']
        assert sorted(grp['roots'])==expected and sorted(v['test'])==expected
        assert bool(grp['cluster'])==(len(expected)>=2)
        if len(expected)>=2:
            assert grp['clusters'][grp['cluster']]['roots']==expected
            assert v['lineage']=='variant'
        if d:
            assert v['test']['D'][1]=='uncertain'
    for i in 'ABD':
        for axis in [None,put(AXIS,6,None),put(AXIS,1,'another-role'),put(AXIS,5,3)]:
            v,rec = probe('axis',{'D.receipt':102000,'axis.'+i:axis})
            grp = v['group']
            assert grp['clusters'][grp['cluster']]['roots']==sorted(set('ABD')-{i})
            missing = axis is None or axis[6] is None
            assert grp['missing_axis']==([i] if missing else [])
            assert ('end.'+i not in rec['test'][1])==missing
    v,local = probe('seal',{'review':False,'D.receipt':102000,'family':'rescue'})
    assert not v['group']['clusters'] and v['lineage']=='awaiting review'
    assert not v['test'] and not any(key.startswith('end.') for key in local['test'][1])
    assert 'family' not in local['lineage'][1]
    for patch in ([{'research':put(CLAIM,k,160000 if k==4 else 'other')} for k in range(7)]+
                  [{'discoveryRight':u} for u in (None,(1,'display',True),(1,'study',False),(0,'study',True))]):
        v,local = probe('study',patch)
        assert v['group']['closed'] and not v['test'] and not v['group']['clusters']
        assert not {'cut','next','P14.4','family'}&{a for a,b in edges(local)}
        assert not any(key.startswith(('pre.','end.')) for key,_ in edges(local))
        assert all(t[k]==local[k] for k in CHANNEL)
    merged = {'pre.B':put(start['pre.B'],6,'A')}
    for who in 'AB':
        p = 'pre.'+who
        current = merged.get(p,start[p])
        for index in range(6):
            bad = ['gather',['outer','turn'],105001,3,1,False][index]
            for value,want in [(bad,'disputed'),(None,'pending')]:
                v,local = probe('alias',merged|{p:put(current,index,value)})
                assert 'A' in v['group'][want] and v['group']['aliases']['A']==['A','B']
                assert not v['test'] and not {'end.A','end.B'}&local['test'][1].keys()
    for patch,want in [({'cut':('A5',[])},'disputed'),({'cut':None},'pending'),
                       ({'B.receipt':102001},'disputed'),({'B.receipt':None},'pending')]:
        v,local = probe('alias',merged|patch)
        assert 'A' in v['group'][want] and not v['test']
        assert not {'end.A','end.B','N27'}&local['test'][1].keys()
    v,_ = probe('alias',merged|{'cut':('A5',[]),'D.receipt':102000})
    assert set(v['test'])=={'D'} and v['group']['disputed']==['A']
    for i in 'AB':
        p = 'pre.'+i
        pre = merged.get(p,start[p])
        for first,second in product(('turn','other',None),('outer','other',None)):
            if (first,second)==('turn','outer'):
                continue
            patch = {p:put(pre,1,[first,second])}
            v,local = probe('partial',merged|patch)
            state = 'disputed' if 'other' in (first,second) else 'pending'
            assert 'A' in v['group'][state] and not v['test']
            assert not {'end.A','end.B','N27'}&local['test'][1].keys()
        for pos in range(len(AXIS)):
            for wrong in (False,True):
                axis = put(AXIS,pos,None)
                if wrong:
                    where = (pos+1)%len(AXIS)
                    axis = put(axis,where,'other' if where<3 else 3 if where<6 else ((3,4),)*4)
                v,local = probe('axisAlias',merged|{'axis.'+i:axis})
                assert 'A' in v['group']['disputed' if wrong else 'pending']
                assert not v['test'] and not {'end.A','end.B'}&local['test'][1].keys()
        for pair in ((None,4),(None,5)):
            axis = put(AXIS,6,put(AXIS[6],2,pair))
            v,_ = probe('axisAlias',merged|{'axis.'+i:axis})
            assert 'A' in v['group']['pending' if pair[1]==4 else 'disputed']
    v,local = probe('badBuild',{'axis.A':put(AXIS,0,'G2')})
    assert 'A' in v['group']['excluded'] and 'end.A' not in local['test'][1]
    old = sequence(start)['08b']['N27']
    correction = put(old,0,'N27@2')
    elected = merged|{'end.B':('B@2',170000),'N27':old}
    # Stop independent arms only for a known veto or a gap in that arm.
    for i,build_id,slot in product('ABD',('G1','G2',None),range(1,7)):
        axis = put(put(AXIS,0,build_id),slot,None)
        v,local = probe('crossAxis',{'axis.'+i:axis,'D.receipt':102000})
        a = v['group']
        bad = build_id=='G2'
        assert a['excluded']==(['C'] if not bad else sorted(['C',i]))
        assert a['pending']==a['missing_axis']==([] if bad else [i])
        assert a['hard'][i]==(['build'] if bad else []) and 'axis' in a['gaps'][i]
        assert set(v['test'])==set('ABD')-{i}
        assert 'end.'+i not in local['test'][1]
    for observer in (None,'unbound'):
        for col,val,reason in [(2,100000,'command'),(2,105001,'command'),(3,3,'team'),
                               (4,1,'cost'),(5,False,'open'),(2,-1,None),(3,5,None)]:
            patch = {'pov':observer,'pre.A':put(x['pre.A'],col,val)}
            v,local = probe('crossObserver',patch)
            a = v['group']
            assert 'A' in a['excluded' if reason else 'pending']
            assert a['hard']['A']==([reason] if reason else []) and 'observer' in a['gaps']['A']
            assert not {'scan0','V.receipt'}&(local['group'][1].keys()|local['find.A'][1].keys())
            assert 'end.A' not in local['test'][1]
    for i,lag in product('AB',(0,1)):
        p = 'pre.'+i
        raw = merged.get(p,start[p])
        for token in ('unknown','未知','  ',None):
            for patch in [{'axis.'+i:put(AXIS,0,token)},
                          {p:put(raw,1,['turn',token])},
                          {p:put(raw,1,[token,'outer'])},
                          {p:put(raw,0,token)}]:
                v,local = probe('tokens',elected|patch|{'B.receipt':102000+lag})
                a = v['group']
                assert not a['hard'][i] and a['gaps'][i]
                assert 'A' in a['disputed' if lag else 'pending']
                assert a['causes'].get('A',[])==(['receipts'] if lag else [])
                assert not v['test'] and 'N27' not in local['test'][1]
    for build_id in (None,'G1','G2'):
        patch = {'axis.A':put(AXIS,0,build_id),'axis.B':put(put(AXIS,0,'G2'),6,None)}
        v,local = probe('crossAlias',elected|patch)
        a = v['group']
        assert 'A' in a['disputed' if build_id=='G1' else 'excluded']
        assert a['hard']['B']==['build'] and 'axis' in a['gaps']['B']
        assert not v['test'] and not {'end.A','end.B','N27'}&local['test'][1].keys()
    # Grid scale is part of frame identity here. No cross-grid certificate.
    v,_ = probe('crossAlias',{'axis.B':('G1','guard','early',2,2,4,AXIS[6])})
    assert not v['group']['clusters'] and set(v['test'])==set('AB')
    for key,val in [('command',-1),('team',-1),('cost',-1),('open',0)]:
        slot = {'command':2,'team':3,'cost':4,'open':5}[key]
        for lag in (0,1):
            patch = {'pre.B':put(merged['pre.B'],slot,val),'B.receipt':102000+lag}
            v,local = probe('crossAlias',elected|patch)
            a = v['group']
            assert 'A' in a['disputed' if lag else 'pending']
            assert key in a['gaps']['B'] and not a['hard']['B']
            assert not v['test']
    edge_conditions = [
        (99999,None,'before command'),(101999,None,'before command'),
        (102000,None,'before command'),(104999,None,'before command'),
        (105000,None,'no sequence'),(105000,('B','game-ms','before'),'reversed'),
        (105000,('B','game-ms','after'),'valid'),(105001,None,'valid'),
        (149999,None,'valid'),(150000,None,'valid'),(150001,None,'valid'),
        (147000,('A','game-ms','after'),'wrong task'),(147000,('B','real','after'),'wrong clock'),
        (None,None,'unobserved'),(-1,None,'invalid time')]
    for mode in ('single','empty','early','good','missing'):
        fixed = {'single':None,'empty':('A@4',None),'early':('A@5',99999),
                 'good':('A@1',147000),'missing':None}[mode]
        base = {} if mode=='single' else elected|{'end.A':fixed}
        root = 'B' if mode=='single' else 'A'
        original = build(start|base)
        for stamp,meta,reason in edge_conditions:
            new = ('clockfix',stamp) if meta is None else ('clockfix',stamp,meta)
            patch = base|{'end.B':new}
            v,local = probe('endClock',patch)
            # Isolate the ticket edit, including a stale ruling in merged cases.
            altered,dirty,_ = recompute(start|base,start|patch,original)
            assert altered==local and recompute(start|patch,start|base,local)[0]==original
            assert dirty=={'test','X22.c','X22.d'}
            assert v['X22.d'][0]==v['X22.c']==[v['group'],v['lineage'],v['test']]
            proof,status,slack = v['test'][root]
            assert proof['audit']['B']==reason and proof['votes']['B']==new
            known = {147000} if mode=='good' else set()
            if reason=='valid':
                known.add(stamp)
            dispute = len(known)>1
            expect = ('missing record' if mode=='missing' else 'dispute' if dispute else
                      'uncertain' if not known else 'support' if min(known)<=150000 else 'refute')
            assert status==expect
            assert slack==(150000-min(known) if expect in ('support','refute') else None)
            assert ('N27' in local['test'][1])==dispute and 'applied' not in proof
    for i in 'AB':
        for vote in [(i+'@9',99999),(i+'@9',105000),(i+'@9',147000,(i,'wrong','after'))]:
            v,local = probe('endClock',elected|{'end.'+i:vote})
            assert v['test']['A'][1:]==(['refute',-20000] if i=='A' else ['support',3000])
            assert 'N27' not in local['test'][1]
    for command,stamp,accepted in [(104999,105000,True),(102001,102001,False),
                                     (102001,102002,True),(102001,102000,False)]:
        patch = {'pre.B':put(x['pre.B'],2,command),'end.B':('clockfix',stamp)}
        v,local = probe('endClock',patch)
        assert v['test']['B'][1:]==(['support',150000-stamp] if accepted else ['uncertain',None])
        assert v['test']['A']==t['test'][0]['A'] and v['group']['roots']=={'A':['A'],'B':['B']}
    for key in ('revision.B','B.receipt'):
        for marker in ('unknown','未知','   ',None):
            v,local = probe('tokens',elected|{key:marker})
            assert 'A' in v['group']['pending'] and not v['test']
            assert not {'end.A','end.B','N27'}&local['test'][1].keys()
    for marker in ('unknown','未知','   ',None):
        v,local = probe('endClock',elected|{'end.B':(marker,170000)})
        assert v['test']['A'][1]=='missing record' and 'N27' not in local['test'][1]
    for observer,actor,column,lag,x_axis in product(
            'UV',('A','B','AB'),(0,1),(-1,0,1),(0,1,None)):
        patch = elected|{'pov':observer,'B.receipt':102000+lag}
        for i in actor:
            p = 'pre.'+i
            raw = merged.get(p,start[p])
            patch[p] = put(raw,1,list(put(raw[1],column,None)))
        patch['axis.'+actor[0]] = put(AXIS,3,x_axis)
        v,local = probe('mixed',patch)
        g = v['group']
        expect = set()
        if lag:
            expect.add('receipts')
        if x_axis==0:
            expect.add('axes')
        assert set(g['causes'].get('A',[]))==expect
        assert ('A' in g['pending'])==(not expect)
        assert ('A' in g['disputed'])==bool(expect)
        assert {'axis.A','axis.B','B.receipt','scan0' if observer=='U' else 'V.receipt'}<=local['group'][1].keys()
        assert not v['test'] and not {'end.A','end.B','N27'}&local['test'][1].keys()
    for patch in [{'initial':'O0@2'},{'pov':'V'},{'cut':('A5',[102000])},{'end.A':('A@2',147000)},
                   {'end.B':('B@3',170000)},{'revision.A':'new'},{'revision.B':'new'},
                   {'end.B':('B@2',170001)},{'discoveryRight':(2,'study',True)},
                   {'currentRuling':None},{'N27':put(old,4,'author')},
                   {'N27':put(old,2,{'B':('B@2',170000)})},
                   {'pov':'V','N27':correction},{'pov':'V','currentRuling':'N27@2'},
                   {'cut':('A5',[102001]),'B.receipt':102001}]:
        v,_ = probe('ruling',elected|patch)
        assert v['test']['A'][1]=='dispute'
    for witness in 'AB':
        v,local = probe('ruling',elected|{'end.'+witness:None})
        assert v['test']['A'][1]=='missing record' and 'N27' not in local['test'][1]
    v,_ = probe('seal',{'initial':None})
    assert not v['group']['clusters'] and not v['test']
    for patch in [{},{'pov':'V','N27':correction,'currentRuling':'N27@2'}]:
        v,_ = probe('ruling',elected|patch)
        assert v['test']['A'][1:] == ['refute',-20000]
    for i,ts in enumerate([104000,103999,None,99999]):
        v,_ = probe('observer',{'pov':'V','V.receipt':ts})
        assert not v['group']['cluster']
        assert (type(v['find.A'])==tuple)==(i==1)
    def joint(patch,stop,group='binding'):
        v,rec = probe(group,patch)
        r = v['rates']
        assert r['stop_bounds'] is stop
        assert bool(r['blocked'])==stop
        if stop:
            assert not r['trials'] and not r['undefined'] and r['bounds'] is None
            assert r['reason']=='unresolved_task_binding'
        for i in WINDOWS:
            assert ('result.'+i in rec[i][1])==(i in r['scans'])
        return r

    for i in WINDOWS:
        lower = max(*x['p'+i][:2],x['task.'+i][0])
        start_key,end_key,reg = 's'+i,'e'+i,'result.'+i
        for off in (-1,0,1):
            at = lower+off
            p = {start_key:put(x[start_key],3,at)}
            for end in (None,lower-1,lower,lower+1):
                r = joint({**p,end_key:end},off<0)
                wanted = (None if end is None else 'BEFORE_WINDOW' if end<lower else
                          'START_OUTSIDE' if off<0 else 'BEFORE_START' if end<at else None)
                assert r['issues'].get(i,{}).get('result')==wanted
        assert i not in joint({reg:None,end_key:None},False)['scans']
        assert i in joint({reg:None,end_key:lower},True)['blocked']
        for goal in ('N','U'):
            p = {'p'+i:put(x['p'+i],5,goal),end_key:lower,reg:None,
                 start_key:put(x[start_key],3,lower-1)}
            r = joint(p,False)
            assert all(i not in h['pairs'] for h in r['trials'])
    for point in (1555000,1757000):
        r = joint({'ec':point},False,'counterproof')
        assert r['bounds']==[[-1,10],[2,3]] and len(r['trials'])==8 and not r['undefined']
        assert r['arrival']==[3,5] and r['delta']=='1/2'
    for point in (None,1560000):
        r = joint({'se':put(x['se'],3,1561000),'ee':point},False,'counterproof')
        assert r['bounds']==[[1,6],[5,12]] and len(r['trials'])==2
        assert all(h['pairs']['e']=='NN' for h in r['trials'])
    r = joint({'sd':put(x['sd'],3,1509999)},True,'counterproof')
    assert r['arrival']==[2,5] and r['delta']=='0'
    for at in (1748999,1749000,1749001):
        r = joint({'sb':put(x['sb'],3,at),'eb':None},at>=1749000,'exclusive')
        assert bool(r['issues'].get('b'))==(at>=1749000)
        r = joint({'eb':at},False,'exclusive')
        assert bool(r['issues'].get('b'))==(at>=1749000)
    for ts in (None,1555000,1803000):
        r = joint({'sc':put(x['sc'],3,1753000),'ec':ts},True,'counterproof')
        assert ('c' in r['scans'])==(ts is not None)
    for route,lag,arrival,yes in [('short',0,None,False),('short',1,None,True),
                                  ('short',1,1510000,False),('unknown',0,None,True)]:
        r = joint({'pd':put(x['pd'],2,1552000+lag),'sd':('m4','gap',route,1510000),
                   'ed':arrival},False,'point')
        assert any(h['pairs']['d'][0]=='Y' for h in r['trials'])==yes
    empty = {'p'+i:put(x['p'+i],5,'N') for i in WINDOWS}
    r = joint(empty,False,'arms')
    assert r['reason']=='no_eligible_window' and r['bounds'] is None
    r = joint(empty|{'pa':x['pa']},False,'arms')
    assert r['reason']=='no_defined_completion' and r['undefined']==len(r['trials'])==1
    r = joint(empty|{'pa':x['pa'],'pg':x['pg']},False,'arms')
    assert r['bounds'] is not None and r['undefined']==1 and len(r['trials'])==2
    late = {'pa':put(x['pa'],2,1560001)}
    for ticket,label in [('C5@1','U'),('C5@wider','N')]:
        r = joint(late|{'scan.a':ticket},False,'C5')
        assert r['labels']['a']==label
    assert joint({'scan.a':'C5@wider'},False,'C5')['labels']['a']=='U'
    for patch in [{'C5.epoch':2},{'scan.a':'C5@3'},{'patch':('bookA@4',[])},
                  {'pa':put(x['pa'],0,1512001)}]:
        assert joint(patch,False,'C5')['labels']['a']=='U'
    # Each hidden input must permit every fully specified original below it.
    # Enumerate times from the teaching sheet, not from feasible().
    controls = {'b':1518000,'c':1758000,'d':1518000,'e':1518000,'g':1518000}
    def configurations(r):
        tags = [(''.join(row['pairs'][i] for i in WINDOWS),row['delta']) for row in r['trials']]
        assert len(tags)==len(set(tags))
        return set(tags)
    total,empty_arms = 0,0
    for mask in product((False,True),repeat=4):
        hidden = ''.join(i for i,on in zip('bcde',mask) if on)
        patch = {'s'+i:put(x['s'+i],3,None) for i in hidden}
        v,z = probe('masked',patch)
        r = v['rates']
        assert not r['stop_bounds'] and all(r['labels'][i]=='U' for i in hidden)
        assert z['X21.b']==t['X21.b'] and v['X21.a']['rates']==r
        assert all(v[ch]['original']['rates']==r for ch in ('X21.c',*CHANNEL))
        if hidden:
            for k in ('rates','X21.a','X21.c',*CHANNEL):
                assert t[k]!=z[k]
        target,well_defined = set(),[]
        for bits in product((0,1),repeat=len(hidden)+2):
            late = dict(zip(hidden+'g',bits))
            arrivals = set('bdf') | (set() if bits[-1] else {'e'})
            adopt = set('bcdeg')-{i for i in late if late[i]}
            other = set(WINDOWS)-adopt
            delta = None
            if adopt:
                delta = Fraction(len(adopt&arrivals),len(adopt))-Fraction(len(other&arrivals),len(other))
                well_defined.append(delta)
            tag = ''.join(('Y' if i in adopt else 'N')+('Y' if i in arrivals else 'N') for i in WINDOWS)
            pair = (tag,None if delta is None else str(delta))
            target.add(pair)
            # Reveal the very same m2+m2r, m3, m4, m5. No root is added.
            reveal = {'s'+i:(x['s'+i][0],'full','outer',controls[i]+late[i]) for i in late}
            reveal.update({'ee':1560000+bits[-1],'scan.g':'closed@1'})
            revealed = values(build(start|patch|reveal))
            check(revealed)
            assert configurations(revealed['rates'])=={pair}
            assert revealed['rates']['delta']==pair[1]
        assert configurations(r)==target and len(target)==4*2**len(hidden)
        assert r['undefined']==len(target)-len(well_defined)
        assert r['bounds']==[[d.numerator,d.denominator] for d in (min(well_defined),max(well_defined))]
        if hidden=='c':
            check(v,[[3,5],[3,5],[3,6],'1/2'])
            assert r['bounds']==[[-1,10],[3,4]]
        if hidden=='d':
            assert r['bounds']==[[-5,12],[5,12]]
        if hidden=='bcde':
            assert r['bounds']==[[-4,5],[4,5]] and r['undefined']==2
        total+=len(target)
        empty_arms+=r['undefined']
    assert (total,empty_arms)==(324,2)

    # Narrow d to one millisecond, or that millisecond plus its successor.
    # A near start with no timestamp can occupy a later instant when allowed.
    for width,cap,complete,near,required in product((0,1),(0,1), (False,True),
                                                    ('outer','short','unknown'), (False,True)):
        sign = ('d-point@2','d-pair@2')[width]
        patch = {'pd':put(x['pd'],2,1552000+width),'ed':1510000+cap,
                 'sd':('m4','full' if complete else 'gap',near,None),
                 'scan.d':sign,'started.d':required}
        v,local = probe('narrow',patch)
        r = v['rates']
        assert r['labels']['d']=='U'
        assert ('scan.d' in local['Cd'][1])==complete
        assert 'ed' not in local['Cd'][1] and 'result.d' not in local['Cd'][1]
        # Independent enumeration of concrete instants, including non-execution.
        options = set()
        instants = range(cap+1)
        for a in [*instants]+([] if required else [None]):
            for b in [None]+([] if complete else [n for n in instants if n!=a]):
                for route in ('short','outer') if near=='unknown' else (near,):
                    yes = (a is not None and a<=width and route=='outer' or
                           b is not None and b<=width)
                    options.add('YY' if yes else 'NY')
        assert {z['pairs']['d'] for z in r['trials']}==options
        assert t['X21.b']==local['X21.b'] and r==v['X21.a']['rates']

    deleted = {'sc':put(x['sc'],3,None),'ec':1758000}
    for route,period,proof,required in product(
            ('outer','short','unknown'),(1758000,1758001),(EMPTY,NEVER),(False,True)):
        patch = deleted|{'sc':('m3','full',route,None),'scan.c':proof,
                         'started.c':required,'ec':period}
        v,local = probe('clearance',patch)
        r = v['rates']
        conflict = required and (proof==NEVER or route=='outer' and period==1758000)
        assert v['Cc']==('U' if required and proof==NEVER else 'N')
        assert r['labels']['c']==('U' if conflict else 'N')
        assert r['blocked']==('c' if conflict else '') and r['stop_bounds']==conflict
        assert r['issues'].get('c',{}).get('action')==('START_CONFLICT' if conflict else None)
        assert r['arrival']==[4,6] and r['scans']=='abcdfg'
        assert 'ec' not in local['Cc'][1] and r==v['X21.a']['rates']
        assert all(z['pairs']['c']=='NY' for z in r['trials'])
        if conflict:
            assert not r['trials'] and r['bounds'] is None
    for proof in (EMPTY,NEVER):
        v,_ = probe('clearance',{'scan.c':proof})
        assert v['rates']['blocked']=='c' and v['rates']['labels']['c']=='U'
        assert v['rates']['arrival']==[3,6]
    v,_=probe('clearance',{'sc':('m3','full','unknown',1758000),'scan.c':EMPTY})
    assert v['rates']['labels']['c']=='N' and not v['rates']['blocked']

    for i in WINDOWS:
        for token in (None,'unrelated',False,EMPTY):
            label = 'N' if token==EMPTY else 'U'
            patch = {'s'+i:('','full','unknown',None),'scan.'+i:token}
            v,local = probe('scopeScan',patch)
            assert v['rates']['labels'][i]==label
            assert {e['pairs'][i][0] for e in v['rates']['trials']}==set('NY' if label=='U' else 'N')
            assert 'scan.'+i in local['C'+i][1]
        for off in (-1,1):
            p = 'p'+i
            patch = {'s'+i:('','full','short',None),'scan.'+i:EMPTY,
                     p:put(x[p],2,x[p][2]+off)}
            v,local = probe('scopeScan',patch)
            assert v['rates']['labels'][i]=='U'
            assert {z['pairs'][i][0] for z in v['rates']['trials']}=={'Y','N'}
            assert 'scan.'+i in local['C'+i][1]

    for grant in (None,(),(False,True),(0,True),(1,1),(2,False),(2,True),(1,True,True)):
        patch = {'f.license':grant,'sf':('m6','full','short',None),'scan.f':NEVER,'started.f':True}
        v,local = probe('scopeGate',patch)
        assert 'f' not in v['sample'] and 'f' not in v['rates']['labels']
        assert not {'pf','sf','ef','scan.f','started.f','task.f','result.f'}&{a for a,_ in edges(local)}
        assert not v['rates']['blocked']
    for sign in ('closed@1','closed@3'):
        v,local = probe('scopeGate',{'f.license':(3,True),'scan.f':sign})
        assert v['Cf']==('N' if sign=='closed@3' else 'U')
    for grant in (None,(),(0,True,'north','old@1'),(1,1,'north','old@1'),
                  (1,True,'scan.c','old@1'),(True,True,'north','old@1'),(2,False,'north','old@1')):
        v,local = probe('scopeGate',deleted|{'permit':grant})
        assert not any(v[ch] for ch in ('X21.b','X21.c',*CHANNEL))
        assert set(local['g2.time'][1])=={'permit'} and set(local['X21.c'][1])=={'X21.b'}
        assert v['X21.a']['rates']==v['rates'] and v['rates']['labels']['c']=='U'
    # Authorize, hide the instant, withdraw/re-sign, then reveal it again.
    y,u = start,t
    for patch in [{'sc':deleted['sc']},{'scan.c':EMPTY},{'scan.c':None},
                  {'permit':(2,False,'north','old@1')},{'scan.c':x['scan.c']},
                  {'permit':(3,True,'north','old@1')},{'sc':x['sc']},{'permit':x['permit']}]:
        z = y|patch
        local,dirty,_ = recompute(y,z,u)
        v = values(local)
        check(v)
        assert v['X21.a']['rates']==v['rates']
        assert recompute(z,y,local)[0]==u
        if 'permit' in patch:
            assert all(ch in dirty for ch in ('X21.c',*CHANNEL))
        else:
            assert 'X21.b' not in dirty
            assert ('X21.c' in dirty)==bool(v['X21.c'])
        assert bool(v['X21.c'])==bool(z['permit'][1])
        tests['reveal'][str(len(tests['reveal'])+1)] = dict(patch=patch,keys=sorted(dirty),
                  proof=digest(local),rates=v['rates'],active=bool(v['X21.c']))
        y,u = z,local
    assert u==t and y==start
    variants = [(goal,label if goal=='Y' else 'X' if goal=='N' else '?',path)
                for goal in 'YNU' for label,path in zip('YNU',['outer','short','unknown'])]
    for (ga,la,ra),(gb,lb,rb) in product(variants,repeat=2):
        v,_ = probe('twins',{'pb':put(x['pb'],5,ga),'pc':put(x['pc'],5,gb),
                             'sb':put(x['sb'],2,ra),'sc':put(x['sc'],2,rb)})
        expected = [2+('Y' in (la,lb)),4+int('Y' in (la,lb) or
                    'N' in (la,lb) and {la,lb} <= {'X','N'})]
        assert v['rates']['presence']==expected
        assert v['rates']['adopt']==[2+[la,lb].count('Y'),4+sum(z in ('Y','N') for z in (la,lb))]
    y = start
    u = t
    for patch,want in [
      ({'permit':(2,False,'north','old@1')},None),
      ({'ec':1799000,'map2':put(start['map2'],1,None),'control':'flat'},None),
      ({'permit':(3,True,'south','new@3')},None),
      ({'permit':(4,True,'south','new@1')},None),
      ({'permit':(5,True,'south','new@4'),'south':('new@4',103,2)},'anchors?'),
      ({'map2':start['map2']},[5,'flat']),
      ({'control':'same'},[3,'same'])]:
        z = y|patch
        local,dirty,_ = recompute(y,z,u)
        v = values(local)
        check(v)
        if want is None:
            assert not v['X21.b'] and not v['X21.c']
        else:
            assert v['limits']=='not proven' and v['version']==[9500,-3500]
            assert (v['frame'] if type(want)==str else v['slope'])==want
        tests['restore'][str(len(tests['restore'])+1)] = dict(patch=patch,keys=sorted(dirty),
                                           proof=digest(local),projection=v['X21.c'])
        y,u = z,local
    assert len(tests['discover'])==34 and len(tests['map'])==53
    return dict(tests)


def recut(x,reference,t):
    # Independent 12F recut. Only the explicitly supplied points can refine V1.
    assert len(reference)==7
    original = {}
    for i,row in zip(WINDOWS,reference):
        q,c,lag,error = t[i][0]
        assert row['match']=='FG-0'+MATCH[i] and row['opportunity']==('B' if i=='c' else 'A')
        assert (row['study'],row['build'])==('R-FERRY','G1')
        assert (q[1]-q[4],q[5])==(1000*int(row['ready_rel_s']),1000*int(row['outer_s']))
        assert (1000*int(row['arrive_rel_s']) if row['arrive_rel_s'] else None)==lag
        original[i] = {'no':'N','yes':'Y','unknown':'U'}[row['adopt']]
        assert c==original[i] and error is None
    out = {}
    def calc(cost,points='',local=False):
        old,new,reads = {},{},{}
        for i,row in zip(WINDOWS,reference):
            added = cost if not local or i=='a' else 0
            if -(int(row['ready_rel_s'])+int(row['outer_s']))*1000 < added:
                continue
            old[i] = original[i]
            if not added or old[i]=='N':
                new[i] = old[i]
            elif i in points:
                _,_,route,at = x['s'+i]
                deadline = x['p'+i][2]
                high = deadline-int(row['outer_s'])*1000-added
                reads[i] = (route,at,high,x['scan.'+i])
                assert route=='outer' and nat(at)
                new[i] = 'Y' if at<=high else 'N' if x['scan.'+i] else 'U'
            else:
                new[i] = 'U'
        return dict(eligible=''.join(old),old=aggregate(old),new=aggregate(new),reads=reads)
    for cost in (0,1,6000,6001,7001):
        out[str(cost)] = calc(cost)
    out['local'] = calc(6001,local=True)
    for points in ('b','d','e','bde'):
        out[points] = calc(6001,points)
    assert out['local']['new']['adopt']==[4,5] and out['local']['new']['presence']==[3,4]
    assert out['6001']['eligible']=='bdef' and out['7001']['eligible']=='bde'
    for k,old,new in [('6001',[3,4],[0,1]),('7001',[3,3],[0,0]),('b',[3,4],[0,2]),
                      ('d',[3,4],[0,2]),('bde',[3,4],[1,4])]:
        for metric in ['adopt','presence']:
            assert out[k]['old'][metric]==old and out[k]['new'][metric]==new
    assert out['b']['new']['windows']=='bf' and out['d']['new']['windows']=='df'
    assert out['bde']['new']['yes']=='e'
    return out


def run():
    rows,reference,ports = source()
    x = seed(rows)
    table = build(x)
    v = values(table)
    check(v,[[4,6],[3,5],[3,6],'1/6'])
    assert v['near']==18000 and v['version']==[8000,-2000]
    assert v['scan0']==[] and v['find.A']=='empty' and v['exception']==(0,0)
    steps,faults,counters = main_steps(x,table)
    tests = exercise(x)
    tests['recut'] = recut(x,reference,table)
    totals = dict(counts={k:len(cases) for k,cases in tests.items()},main=counters,keys=len(KEYS))
    return dict(case=7,ports=ports,keys=KEYS,base=log(table,table,set(KEYS)),input=x,
                order=list(steps),steps=steps,tests=tests,totals=totals,faults=faults)


if __name__=='__main__':
    print(json.dumps(run(),ensure_ascii=False,sort_keys=True))
