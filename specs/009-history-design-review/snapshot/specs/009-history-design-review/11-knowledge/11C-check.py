"""009 r1 · T072 跨组讲义。仅重读同包材料，以小问题核对条件、实读和影响范围。"""
import csv
from fractions import Fraction
from statistics import median
from collections import Counter, defaultdict
from functools import cache
from graphlib import TopologicalSorter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re
import runpy

K = Path(__file__).resolve().parent
D = K.parent
ROOT = K.parents[2]
P = ROOT / 'outputs/design-pilot/kpx-01'
W = P / '11/0002/out'
R = P / 'source/docs/architecture'


def digest(files):
    return sha256(''.join(f'{h}  {p}\n' for p, h in sorted(files.items())).encode()).hexdigest()


@cache
def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def read(path):
    return path.read_text(encoding='utf-8-sig')


def unique(seq, key):
    seq = list(seq)
    t = {r[key]: r for r in seq}
    assert len(t) == len(seq) and all(t), key
    return t


def sources():
    locks = {
        '09': '795b8a7336d1df9b086ad39467f629f5bc2c6f3f6b9e97356618cccf3f19f114',
        '10': '5adc2a4e51fc88519386c396964d905f4b5f0874bdfec4b15b0c1c2de899fc95',
        '12': '224ca77a6f3a899fdd2d37c171d3ef31caed2bac876c12b301777a5a7d25272d'}
    for stage, token in locks.items():
        data = json.loads(read(D / 'proof' / (stage + '.json')))
        assert digest(data['files']) == token == data['digest']
        for p, h in data['files'].items():
            assert sha(ROOT / p) == h, p
    old = json.loads(read(D / 'history/sources.json'))['11']['sources']
    assert len(old) == 38 and all(sha(ROOT / p) == h for p, h in old.items())
    prev = [*K.glob('11[AB]*'), *(K / f for f in
            ('scope.md', 'trial.md', 'trial-result.md', 'versions.md', 'versions.py'))]
    assert len(prev) == 30
    assert digest({p.name: sha(p) for p in prev}) == '18ad8ebc1613d1e460837dcb3915b9da67d33169c2a3fcc103b27bf9d605de3a'
    print('上游 09、10、12 逐件相符，原交件 38、本次前段 30 件未变')


def closure(graph, key):
    seen, stack = set(), [key]
    while stack:
        for u in graph.get(stack.pop(), ()):
            if u not in seen:
                seen.add(u)
                stack.append(u)
    return seen


def study():
    dim = unique(rows(W / 'dimensions.csv'), '维度')
    feat = unique(rows(W / 'features.csv'), '键')
    act = unique(rows(W / 'activation.csv'), '地址')
    assert len(dim) == len(feat) == 137 and len(act) == 182
    assert {d['主产物'] for d in dim.values()} == feat.keys()
    orig = read(R / 'knowledge-analysis/README.md').splitlines()
    first, activation, up, down = set(), defaultdict(set), {}, {}
    for k, v in feat.items():
        d = dim['q.' + k]
        assert d['主产物'] == k and v['生产维度'] == d['维度']
        assert d['策略'] == 's.' + k and d['方法'] == v['方法'] == 'm.' + k
        assert d['专业入口'] == v['专业入口'] and d['执行器'] == v['执行器']
        for a in v['专业入口'].split():
            activation[a].add(k)
        up[k] = {x for x in v['直接特征'].split() if x != '-'}
        down[k] = set(v['下游特征'].split()) - {'仅维度直接消费'}
        if d['原行']:
            n = int(d['原行'])
            assert n not in first and d['原维度'] in orig[n-1] and d['原输出'] in orig[n-1]
            first.add(n)
    assert first == {22+16*i+j for i in range(8) for j in range(4)}
    assert activation == {a: set(r['可选供给'].split()) for a, r in act.items()}
    h = rows(P / 'work/historical-dimensions.csv')
    h2 = unique(rows(W / 'history.csv'), '复核序号')
    assert len(h) == len(h2) == 114
    for r in h:
        x = h2[r['复核序号']]
        assert all(x[k] == v for k, v in r.items()) and x['主产物'] in feat and x['处置']
    pairs = Counter((r['输入'], r['输出']) for r in rows(W / 'graph.csv'))
    assert pairs == Counter((a, b) for b, aa in up.items() for a in aa)
    assert pairs == Counter((a, b) for a, bb in down.items() for b in bb)
    assert len(pairs) == 308 and sum(a[:2] != b[:2] for a, b in pairs) == 52
    assert len(tuple(TopologicalSorter(up).static_order())) == 137
    assert closure(down, 'k3.branch') == set(
        'k3.selection k3.revise k6.rank k6.fallback k7.practice k7.concordance'.split())
    # 逐项读原位输出，不能仅因同名也出现在方法输入就通过。
    loc = {}
    ext = rows(W / 'sources.csv')
    for r in ext:
        key, k = r['外部键'], r['消费特征']
        file, anchor = r['原生产位置'].split('#')
        line, = [s for s in read(R / r['模块'] / file).splitlines()
                 if f'id="{anchor}"' in s and f'`{key}`' in s]
        assert f'`{key}`' in line.split('|')[-2] and r['语义'] in line.split('|')[-2], key
        desc = (r['模块'], file, anchor, r['语义'])
        assert loc.setdefault(key, desc) == desc and key in feat[k]['原始依据'], (key, k)
    assert len(loc) == 166 and len(ext) == 430
    print('原维度 32、历史候选 114、问题和特征各 137、同层 256、跨层 52、原位 166 键 430 次')
    return dim, feat, activation, up


def pieces(kind, shards, key):
    whole = {}
    for label in shards:
        shard = unique(rows(K / f'11C{kind}-{label}.csv'), key)
        assert whole.keys().isdisjoint(shard)
        for addr, row in shard.items():
            assert next(iter(row)) == key and None not in row and all((v or '').strip() for v in row.values()), addr
            if kind == 3:
                assert int(label[1:]) <= int(addr[1:3]) < int(label[1:])+6
            else:
                assert addr.split('.')[-2][1:] in label[1:]
        whole.update(shard)
    return whole


def ports(activation):
    original = {f"{e['消费节点']}.{e['序']}": e for e in rows(W / 'dependencies.csv')}
    names = {}
    for start in ('01', '07', '13', '19'):
        for line in read(K / f'11B2-X{start}.md').splitlines():
            fields = [s.strip().strip(chr(96)) for s in line.split('|')[1:-1]]
            if fields and re.fullmatch(r'X\d\d\.[a-z]\.\d+', fields[0]):
                addr, signal, trigger, missing = fields
                assert addr not in names and missing
                names[addr] = (re.findall(r'[XP]\d\d\.[0-9a-z]', signal)[0], trigger[0])
    assert len(names) == len(original) == 252 and names.keys() == original.keys()
    bridged, redundant = {}, set()
    for addr, r in original.items():
        dest, src = r['消费节点'], r['输入']
        assert names[addr] == (src, r['角色']) and r['上游返回路径'] == 'supply.' + addr
        if not activation[src] & activation[dest]:
            bridged[addr] = src[0]
        shortened = defaultdict(set)
        for a, e in original.items():
            if a != addr:
                shortened[e['消费节点']].add(e['输入'])
        if src in closure(shortened, dest):
            redundant.add(addr)
    assert Counter(bridged.values()) == {'P': 17, 'X': 30}
    assert len(redundant) == 9 and redundant & bridged.keys() == {'X18.d.4'}
    print('未同列 17+30，间接仍可达', *sorted(redundant))
    return original


def check_bindings(dim, feat, activation, up, original):
    layers = 'K01 K23 K45 K67'.split()
    d = pieces(1, layers, '维度')
    f = pieces(2, layers, '键')
    p = pieces(3, 'X01 X07 X13 X19'.split(), '端口')
    assert d.keys() == dim.keys() and f.keys() == feat.keys() and p.keys() == original.keys()
    for kind, dest in (('graph', 'edges'), ('sources', 'inputs')):
        base = rows(W / f'{kind}.csv')
        new = rows(K / f'11C2-{dest}.csv')
        cols = list(base[0])
        def project(items):
            return Counter(tuple(r[k] for k in cols) for r in items)
        assert project(base) == project(new)
    for a, r in p.items():
        assert r['输入'] == original[a]['输入'] and r['触发'][0] == original[a]['角色'], a
        assist = set(r['知识协作'].split()) - {'-'}
        assert assist <= f.keys(), (a, assist)
        for k in assist:
            assert 'q.' + k in d and up[k] <= f.keys()
    links = [(a,name) for a,r in p.items() for name in r['知识协作'].split() if name!='-']
    assert len(links)==280 and len({k for a,k in links})==109
    assert sum(k in activation[original[a]['消费节点']] for a,k in links)==221
    assert all(k in activation[original[a]['输入']] for a,k in links)
    assert len(set(p)-{a for a,k in links})==32
    # 显示这次教学读取的来源。每张表的正文修订需回看，匹配成功只证明定位。
    for a in ('X08.a.1', 'X08.c.1', 'X03.b.3', 'X03.d.2', 'X04.d.3',
              'X02.a.4', 'X14.d.3', 'X18.d.4', 'X23.d.4'):
        print(a, p[a]['输入'], p[a]['知识协作'], p[a]['返回及量纲'])
    print('四片各自与旧号同集，C1/C2/C3 接口', len(d), len(f), len(p))
    return p


def timing():
    # F1.U 只在明示绑定下与 A 同席。另一练习的结果不作本局观察。
    bridge = json.loads(read(D / '09-ai-review/bridge.json'))
    before, after = bridge['prior'], bridge['after']
    alias = bridge['research_alias']
    raw, = [s for s in rows(P / '10/0001/out/signals.csv')
            if s['match'] == bridge['match'] and all(
                s[x] == str(alias[x]) for x in ('actor', 'slot', 'source', 'window', 'orders', 'route'))]
    rule = json.loads(read(P / '12/0002/out/fixture.json'))
    assert (bridge['actor'], alias['actor'], bridge['build'], before['route']) == ('A', 'U', 'G1', 'S')
    v, layout = rule['rules'], rule['layouts'][bridge['build']]
    assert v['party'] == len(bridge['members']) and v['endpoint'] == 'inclusive' and before['inclusive']
    speed = v['speed_u_per_s']
    travel = v['preparation_ms'] + (layout['outer_u'] * 1000 + speed - 1) // speed
    assert travel == before['travel_ms'] and before['guaranteed']
    assert [int(raw[x])*1000 for x in ('receipt','free','deadline','travel','start','arrival')] == [
        before['delivered_ms'], before['release_ms'], before['deadline_ms'], travel,
        after['started_ms'], after['arrived_ms']]
    end = before['deadline_ms']
    latest = end - travel
    init = max(before['delivered_ms'], before['release_ms'])
    points = [init, bridge['scenario']['diff']['proposed_ms'], after['started_ms']]
    assert [latest - t for t in points] == [6000, -4000, -22000]
    assert end - after['arrived_ms'] == -22000
    print('F1', latest, [latest-t for t in points], '实到另验', after['arrived_ms'])


def regress(c3, trial):
    # 六秒题与十六秒题相互隔离，仅比较相同两格判别器的输出约束。
    samples = [[], [None,None], ['外', None], ['外','外'], ['外','短'], ['守','短'], ['外','迟']]
    batch, want, detail = [], {}, {}
    for choices, span, money, exit_ok in product(
            samples, (0,False,1,True,12,12.0,14,15,None,[]), (0,-1,None,False,'0'), (True,False,None)):
        typed = type(span) is int
        same = choices == ['外','外']
        switch = choices in (['外','短'], ['守','短'])
        gaps = set()
        if not (same or switch):
            gaps.add('改判')
        if not typed:
            gaps.add('时限')
        if type(money) is not int:
            gaps.add('成本')
        if exit_ok is None:
            gaps.add('退路')
        hard = set()
        if money == -1:
            hard.add('超预算')
        if exit_ok is False:
            hard.add('无退路')
        def judge(veto):
            if veto:
                return '排除'
            if same:
                return '不查'
            return '待核' if gaps else '候选'
        # 时间参数分别为 4000、6000、6001 毫秒或错形；C3 则为秒。
        ms = (6001 if span > 14 else 6000 if span == 14 else 4000) if typed else span
        a = trial['old'](choices, duration=ms, reserve=money, exit_ok=exit_ok)
        if typed and span > 14:
            hard.add('超期')
        assert a['answer'] == judge(hard) and set(a['hard']) == {'逾期' if x == '超期' else x for x in hard}
        assert a['slack_ms'] == (6000-ms if typed else None)
        assert bool(a['gaps']) == bool(gaps)
        key = str(len(batch))
        b = dict(branches=choices, duration=span, reserve=money, fallback=exit_ok)
        batch.append((key, '补侦', 'scout', b))
        want[key] = ('时间待核' if not typed else '超期' if span > 14 else '及时', judge(hard))
        detail[key] = (14-span if typed else None, hard, gaps)
    for mode, seq in [('全算',batch),('复用',batch[::-1]),('复用',batch)]:
        got, details, _ = c3['run'](seq, mode)
        assert got == want
        for key, rest in detail.items():
            assert details[key][1:4] == rest
    print('两题分别核选择、时限、否决与缺口', len(batch), '组，C3 全算及正反序复用一致')
    batch, want = [], {}
    # 独立枚举可能的可动时刻与是否禁离，合法窗在释放前至少有 1 秒。
    for r, e, t, stop, hold in product(range(1512,1523), (0,1,3), range(1512,1524), (1518,1522,1530), (False,True,None)):
        if r+e >= stop:
            continue
        key = str(len(batch))
        batch.append((key,'回援','route',dict(ready=r,err=e,start=t,stop=stop,hold=hold)))
        starts = range(r-e,r+e+1)
        success = {s <= t < stop and t+42 <= 1560 and not h for s in starts
                   for h in ((False,True) if hold is None else (hold,))}
        initial = {s+42 <= 1560 for s in starts}
        valid = {s <= t < stop for s in starts}
        def name(v, positive, negative, uncertain):
            return uncertain if len(v)>1 else positive if True in v else negative
        want[key] = (name(initial,'可赶','过期','跨零'),
                     name(valid,'可动','已释放' if t>=stop else '尚未可动','资格待核'),
                     '按时' if t+42<=1560 else '晚发',
                     {None:'留守待核', False:'可离', True:'禁离'}[hold],
                     name(success,'合格','否决','待核'))
    for mode, seq in [('全算',batch),('复用',batch[::-1])]:
        got, _, _ = c3['run'](seq,mode)
        assert got == want
    print('可动、留守与拟启独算', len(batch), '组', dict(Counter(w[-1] for w in want.values())))


def partial_evidence(k01):
    # C-01。三项齐备和两项任一失败是不同的迁移题。
    tri = (None,False,True)
    for tests in product(tri, repeat=3):
        mark = k01['historical_mark'](*tests)
        outcome = 'U' if None in tests else 'F' if False in tests else 'S'
        assert mark['status']==outcome and len(mark['failed'])==tests.count(False)
        assert len(mark['missing'])==tests.count(None)
    sample = [('轻','未见',True,True)]*2 + [('重','未见',True,True)]
    for x,y in product(tri,repeat=2):
        one = [('重','未见',x,y)]
        failed = x is False or y is False
        known = failed or x is y is True
        got = k01['transfer'](one, details=True)
        assert k01['transfer'](one)==(1,int(known),int(not failed) if known else None,None)
        assert k01['transfer'](one,approved=False)=='UNAVAILABLE'
        assert len(got['rows'][0]['missing'])==(x,y).count(None)
        assert len(got['rows'][0]['failed'])==(x,y).count(False)
        assert k01['transfer'](sample+one)==(4,3+int(known),Fraction(3,4) if failed else 1,-50 if failed else 0)
    assert k01['completion']([1],{})[2]==1
    for end in (15000,15001,None):
        delay = k01['repair'](10000,end,observed_until=15001)
        rate,cov,*_ = k01['recovery']([(delay,True)],5000,[])
        assert cov==1 and rate==int(end==15000)
        assert k01['transfer']([('重','未见',None,rate==1)])[1]==int(end!=15000)
    for t in (7999,8000,8001):
        r = k01['trigger'](t,5000,None,True,8000,details=True)
        assert '延迟' in r['missing'] and r['active'] is (None if t==7999 else False)
    for exhaustive,control in product((True,False),tri):
        r = k01['opportunities']([(None,[],control)],exhaustive=exhaustive,details=True)
        assert '释放' in r['rows'][0]['missing']
        assert r['summary']==((0,1,0) if exhaustive or control is False else (0,0,1))
    print('C-01 二项 9 格、三项 27 格及两档复原，右开端点、查空与缺证并留')


def red_variants(k23,c1,k45,c3):
    # C-02。追击收益扫过混合同分 2 和准确复报同分 4，未获报告只能按约发展。
    for gain,false,silent in product(range(7),(None,'复','停','双'),(False,True)):
        val = {'复':{'追击':gain,'发展':4},'停':{'追击':6,'发展':2}}
        signals = {s:({0,1} if false in (s,'双') else {i}) for i,s in enumerate(('复','停'))}
        if silent:
            signals['无'] = {0,1}
        r = k23['probe'](false,silent,payoffs=val)
        a,change,floor,*_ = c1['scout'](signals,set(signals),gain={'追':(gain,6),'发':(4,2)})
        expected, values = {}, {}
        for s,states in signals.items():
            g = {'发展':2 if 1 in states else 4}
            if s!='无':
                g['追击'] = min(6,gain) if 0 in states else 6
            values[s] = max(g.values())
            expected[s] = {x for x in g if g[x]==values[s]}
        assert r['choices']==expected and r['values']==values
        assert a=={s:{v[0] for v in group} for s,group in expected.items()}
        assert r['switch'] is change and floor==min(values.values())-1
        assert floor==r['floor']==r['conditional_floor']
        assert k45['scout'](signals,silent,(gain,6))==(a,floor)
        if silent:
            assert r['actions']['无']=={'发展'} and floor==1
    u = (1<<63)-1
    known = {'复':{0},'停':{1}}
    for delay,budget,back in product((u-2001,u-2000,u-1999,u), (0,1), (False,None,True)):
        r = k23['probe'](duration=delay,budget=budget,fallback=back)
        _,_,_,veto,gaps = c1['scout'](known,set(known),delay=delay,budget=budget,retreat=back)
        valid = delay<=u-2000
        assert r['slack']==(14000-delay if valid else None)
        assert r['latest_start']==(774000-delay if valid else None)
        assert ('时限' in r['veto'])==('超时' in veto)==valid
        assert r['floor'] is None and r['conditional_floor']==3
        assert c3['serial'](760000,delay,delay)[2]==('必迟' if valid else '待核')
        assert ('时限' in r['missing'])==('时长' in gaps)==(not valid)
        for label,failed in [('预算',budget==0),('退路',back is False)]:
            assert (label in r['veto'])==any(label in x for x in veto)==failed
        assert ('退路' in r['missing'])==('退路' in gaps)==(back is None)
    for start,n in zip((762000,762001,763000,763001),(1001,1000,1,0)):
        slack = [776000-start-travel-3000-1000-2000 for travel in range(7000,8001)]
        assert sum(v>=0 for v in slack)==n
        for require in (False,True):
            r = k23['probe'](duration=(11000,12000),start=start,require_guarantee=require)
            _,_,_,veto,_ = c1['scout'](known,set(known),delay=(11000,12000),start=start,guarantee=require)
            assert r['slack_bounds']==(min(slack),max(slack))
            assert c3['serial'](start,11000,12000)==(762000,r['slack_bounds'],r['timing'])
            assert r['timing']==('保证' if n==1001 else '必迟' if n==0 else '失保')
            assert ('时限' in r['veto'])==('超时' in veto)==(n==0)
            assert ('保证策略' in r['veto'])==('策略要求保证' in veto)==(require and 0<n<1001)
    for t,expected in [((None,12000),'失保'),(12000,'必迟'),((12000,None),'必迟'),(11000,'保证')]:
        assert k23['probe'](duration=t,start=763000)['timing']==expected
        assert c3['serial'](763000,*(t if type(t)==tuple else (t,t)))[2]==expected
        assert c1['timing'](t,763000)['state']=={'失保':'失保证','必迟':'必晚','保证':'有保证'}[expected]
    print('C-02 56 个收益与信号矩阵、24 个串行上界变体，四起点各 1001 个时长，失保与必迟分验')


def signal_order(k23,trial):
    # C-03。先到的已明回执可触发策略，未知和迟来均不得回写。
    for learned,decision,blocked,first in product(
            (6000,6001,7999,8000,8001,None),(7999,8000,8001),(True,False,None),(True,False,None)):
        got = k23['replies'](5000,decision,learned=learned,blocked=blocked,first=first)[2]
        timely = learned is not None and (learned < min(decision,8000) or
                                          learned==min(decision,8000) and first is True)
        if not timely or blocked is None:
            want = '撤离' if decision>=8000 else '待报' if timely else '等待'
        elif not blocked:
            want = '前进'
        else:
            want = '改道' if learned==6000 and first else '撤离'
        assert got==want,(learned,decision,blocked,first,got,want)
    for at,first in product((772000,774000,774001),(True,False,None)):
        tick = [(at,at+1)]
        r = k23['revise'](at,first=first,work=tick,coverage=tick)
        v = k23['visible'](at,at,at,776001,ordered=first)
        assert r['current'][2] is trial['revisit'](at,first=first)['timely']
        assert r['direct'][2] is (at<=774000)
        assert (r['state']=='已获报')==(v[0]=='有效')==(first is True)
        assert r['changed_work']==(tick if first else [])
        assert k23['revise'](at,first=first,receipt=False)['current'][1]==(762000-at,)*2
    print('C-03 162 组退出、9 组同刻交接，事前、重查与单点作业分开')


def economy_vector(k23,k67):
    # C-04。题内结转可独立追索。甲原 A 与 B、乙三对账均锁定同一 10 秒窗。
    actual = [('甲采',4000,'金',6), ('甲木',9999,'木',5), ('甲支',9999,'木',-1)]
    for real,ref,delta in [
            (actual,[('A',9999,'金',20)],(-14,4)),
            (actual,[('B',9999,'金',6)],(0,4)),
            ([('行动',9000,'木',-2)],[('留守',9999,'木',3)],(0,-5))]:
        for rev in (False,True):
            d = k23['netflow'](real+real+[('逾窗',10000,'木',15)],ref,10000,
                               inclusive=False,reverse=rev)
            assert tuple(d.get(k,0) for k in ('金','木'))==tuple((-v if rev else v) for v in delta)
    # 纯计量基线不参加比较。X09 的两案均可执行，额外硬限在本次计损后才筛。
    risk = k23['risk']([100,110],{'甲':[90,104],'乙':[85,109]},12)
    assert (risk['甲'][0],risk['乙'][0])==(10,15)
    assert (risk['甲'][2],risk['乙'][2])==(5,5)
    # X14 两笔各在截止同刻，题设未绑定共同顺序，不得把两个独立判断合成一个开关。
    parts = [('新',1,30000,4),('新',2,30000,5)]
    got = k67['cooperation'](parts+parts[::-1],before=None)
    assert {(r[1],r[2],r[3]) for r in got}=={(v-3,9-v,6) for v in (0,4,5,9)}
    print('C-04 甲乙三账双向、重送与截止。另核 X09 基线与 X14 四种同刻顺序')


def windows(k45):
    # C-05。资格按最有利合法补全求证否决。原件没有给齐时不补写最早可动。
    values = (None,0,1518000,1518001,1560000)
    counts = Counter()
    for t in product(values,values,(None,1560000),(None,42000,1560001)):
        receipt,release,end,travel = t
        earliest = max(receipt or 0,release or 0) + (travel or 1)
        want = False if end and earliest>end else None if None in t else True
        assert k45['population'](*t) is want
        part = k45['population_detail'](*t)
        assert len(part['gaps'])==t.count(None)
        assert (part['slack'] is None)==(None in t)
        assert (part['ready'] is None)==(None in t[:2])
        assert (part['latest'] is None)==(None in t[2:])
        counts[want] += 1
    times = [1748999,1749000,1753000,1753999,1754000,1758000,1758001]
    run = [(t,[(1754000,1758000)],False,(1749000,None)) for t in times]
    phases = ('OUTSIDE_TASK','早启','早启','早启','及时','及时','迟发')
    assert k45['execution'](run)['phases']==phases
    for t,want in zip(times[1:],phases[1:]):
        assert k45['adoption']([(1754000,1758000)],[(t,t)],True) is (want=='及时')
    for t,want in zip(times,phases):
        r = k45['ferry_replay'](c_start=t)
        assert r['execution']['phases'][2]==want
        assert r['execution']['started']==((4,4) if t<1749000 else (5,5))
        assert r['adoption']==(3+int(want=='及时'),6) and r['presence']==(3,5)
        if t<1754000:
            assert r['conflict']=={'c':'START_OUTSIDE'} and r['bounds'] is None
            assert r['outcome']==(3,5) and r['delta']==Fraction(1,2)
        else:
            assert r['outcome']==(3,6) and r['delta']==(Fraction(2,3) if t>1758000 else Fraction(1,6))
    for port in ('X17.b.1','X18.a.2'):
        entry = unique(rows(K/'11C3-X13.csv'),'端口')[port]
        assert 'k4.execution' in entry['知识协作'].split()
    gaps = [(0,3999),(8000,9999)]
    cases = [(t,gaps,False,(0,None)) for t in [3999,4000,6000,8000,(3999,4000)]]
    assert k45['execution'](cases)['phases']==('及时','窗洞','窗洞','及时','时界未定')
    # Audit-1：逐条重传、按复抽权取待核，不沿用原框计数。
    sample = json.loads(read(D/'10-cross-match/10C.json'))['audit']
    plan = {r['id']:r for r in sample}
    replay = [dict(row,pred=row['pred']+row['pred']) for row in sample]
    assert k45['audit'](replay,plan)==(4,8,4,Fraction(2,3),['W4'])
    assert k45['audit'](replay,plan,{'W2':1})[-1]==[]
    assert k45['audit'](replay,plan,{'W4':2})[-1]==['W4','W4']
    draws,effective,ci = k45['interval']([[10]*3]*4+[[100]],median,3,20)
    assert Counter(draws)=={10:3104,100:21} and ci is None
    assert k45['opponent'](('甲','乙'),22000,24000,3000) is False
    assert k45['weakest']({'甲':(0,4,9),'乙':(3,4,8)},4,Fraction(1,2))==({'甲'},{'乙'},{'甲'})
    print('C-05 150 格',dict(counts),'实启早晚、窗洞与归属，另核抽次、退化区间、调整耗时和弱组')


def autonomous(k67):
    # C-06。行动集合按实质效果归并，题设同人、同岗、同一自主机会层。
    f = k67['free']
    for n,complete in product(range(3),(True,False)):
        got = f({a:True for a in '攻守'[:n]},exhaustive=complete)
        expected = '自主' if n==2 else '待核' if not complete else '被迫' if n else '不可行'
        assert got[0]==expected
    assert f(dict.fromkeys(['攻','攻'],True),exhaustive=False)[0]=='待核'
    both = f({'攻':True,'守':True})
    for guard,survey in ((True,False),(None,False),(False,True),(True,True)):
        opts = f({'攻':True,'守':guard},exhaustive=survey)
        records = [('甲',opts,{'攻'}),('乙',both,{'守'})]
        seq = {'甲':(opts[0],'攻',100),'乙':(both[0],'守',200)}
        result = k67['concordance']({'守'},{k:v[:2] for k,v in seq.items()})
        ratio = Fraction(1,2) if guard else Fraction(0)
        assert k67['preference'](records,'攻')[1]==k67['k7_sequence'](seq)[0]==ratio
        assert result == (1-ratio,{'甲'} if guard else set())
    print('C-06 自主、阶段转向和言行对照，撤一路与补回均按实际证据')


def expansion(k23, k67, c1):
    # C-07。枚举连续前缀，以累计收支求最长可付前缀。
    def plan(at,held,separate):
        cost = 80 if held <= 30 else 0
        money = (110-held,130-held,145-held+15*(at==7000))
        n = max(i for i in range(3) if (not i or cost and separate) and
                cost+15+15*min(i,1)<=money[1] and cost+30+15*i<=money[2])
        stop = 1000 if not cost else (4000,7000,None)[n]
        charges = [cost,15+15*(n>=1),15+15*(n>=2)]
        post = [m-sum(charges[:i+1]) for i,m in enumerate(money)]
        ledger = [(t,v+fee,fee,v) for t,v,fee in zip((1000,4000,7000),post,charges)]
        if at == 7001:
            ledger.append((7001,post[2]+15,0,post[2]+15))
        assert ledger[-1][-1]==160-held-sum(charges) and min(post)>=0
        runs = [(lane,t,t+3000) for i,t in enumerate((4000,7000)) for lane in range(1+int(n>i))]
        paid = ([('建造',1000,80)] if cost else []) + [('新线' if j else '原线',t,15) for j,t,_ in runs]
        return n,stop,ledger,runs,paid

    stats = Counter()
    for at, held, split in product((7000,7001),range(81),(True,False)):
        n,stop,ledger,runs,paid = plan(at,held,split)
        stats[n] += 1
        gap,trace,last,state = c1['line'](at,held,split)
        a = c1['line_detail'](at,held,split)
        b = k23['parallel_line'](at,held,split)
        q = k67['production'](at,hold=held,shared=not split)
        c = k67['production'](at,hold=held,shared=not split,detail=True)
        assert gap == b['initial_gap'] == q[0] == held and state == '守原线'
        assert last == b['stop'] == c['stop'] == stop
        assert trace == [(t,t+3000,int(i<n),ledger[i+1][-1]) for i,t in enumerate((4000,7000))]
        assert a['ledger']==b['ledger']==c['ledger']==ledger and q[1]==ledger[0][-1]
        assert [(kind,t,d) for t,kind,d,v in b['payments']]==c['payments']==paid
        assert [('新线' if kind=='新增' else kind,t,d) for t,kind,d in a['payments']]==paid
        assert b['old']==[(1000,4000)]+[(t,u) for j,t,u in runs if not j]
        assert b['new']==[(t,u) for j,t,u in runs if j]
        assert b['batches']==n==q[2]-2 and q[3]==runs
        jobs = [((j,t),t,u,{j}) for j,t,u in q[3]]
        assert k67['joint'](jobs,1+int(split)) is None
        deployed = [('件',u,0,0,0) for _,_,u in q[3]]
        assert k67['deployment'](deployed,10000)=={'件':(2+n,)*2}
        assert k67['deployment'](deployed,9999)=={'件':(1+int(n>0),)*2}
        assert k67['recover'](2,{'增产':n},0)=={'增产':2-n}
        # 单次付款前只测新增一件，补木档补足该批可用，另验补槽。
        if stop in (4000,7000):
            available = ledger[1 if stop==4000 else 2][-1]
            need = frozenset(({'木'} if available<15 else set()) | (set() if split else {'槽'}))
            assert need
            assert k67['constraint'](available,int(split),1,{'木':(15,0),'槽':(0,1)},unit=15)==({need},{need})
        for target in (1,2):
            attained = int(q[2]>=target+2)
            # 单一目标，仅在达到本案新增量时承诺。两案都不达标则题设指定维持。
            chosen = k23['selection']({'维持':(0,), '加开':(attained,)})[0]
            assert chosen == ({'加开'} if n>=target else {'维持','加开'})
    assert stats == {0:282,1:15,2:27}
    assert plan(7000,21,True)[2][2] == (7000,44,15,29)
    assert plan(7000,31,True)[2][0] == (1000,79,0,79)
    unknown = k23['parallel_line'](receipt=None)
    assert unknown['batches'] == 1 and unknown['stop'] is None
    # 目标① 两件按时，②最多净花木。先验原线续转，再验追加成本和到期交付。
    def allowed(within, times):
        gain = [plan(t,20,True)[0] for t in times]
        costs = [80 + 15*x for x in gain]
        if min(gain) < 2 or max(costs) > within:
            return '维持'
        return '加开'
    assert allowed(110,[7000]) == '加开'
    assert allowed(109,[7000]) == allowed(110,[7000,7001]) == '维持'
    # 两段各 3000ms，队列存在本身不能证明正进度重叠。回看另取两根实际轨。
    def joint(a,b):
        return sum(max(0, min(r,v)-max(l,u)) for l,r in a for u,v in b)
    main = [(1000,10000)]
    new = [(4000,7000),(7000,10000)]
    assert joint(main,new) == 6000 and joint(main,new[:1]) == 3000
    assert joint(main,[(10000,13000)]) == 0
    print('C-07 三路 324 组、新增 0/1/2 各 282/15/27，未证末款下界 1，按 110/109 木翻转')


def red_team(trial, k23, c1):
    demo = trial['examples']()
    # 真实状态 → 可能报告。逐格反求而非由净收益反推是否会变更。
    labels = {'复':'报复工', '停':'报停工'}
    for key, false, silent in [('R1',None,False), ('R2',None,True), ('R3','停',False), ('R4','复',False)]:
        r = demo[key]
        alt = k23['probe'](false_report=false, no_report=silent)
        outcomes = {0:{'复'}, 1:{'停'}}
        if false:
            outcomes[int(false=='复')].add(false)
        if silent:
            for s in outcomes:
                outcomes[s].add('空')
        report = {sig:{s for s in outcomes if sig in outcomes[s]} for sig in set.union(*outcomes.values())}
        best, change, joint_net, veto, gaps = c1['scout'](report, set(report))
        assert not veto and not gaps
        expected = {}
        for sig in set.union(*outcomes.values()):
            possible = [s for s in outcomes if sig in outcomes[s]]
            # 只可能停工才追击，只有复工可保证 4 木，混合保 2。
            winner = '追击' if possible == [1] else '发展'
            net = { (1,):5, (0,):3, (0,1):1 }[tuple(possible)]
            b = r['branches'][labels.get(sig,'未获有效报告')]
            assert (b['possible'],b['choose'],b['net']) == (possible,winner[0],net)
            if sig in labels:
                assert alt['choices'][sig] == {winner}
            expected[sig] = (winner,net)
        floor = min(v for _,v in expected.values())
        switch = len({w for w,_ in expected.values()}) > 1
        assert best == {sig:{winner[0]} for sig,(winner,_) in expected.items()}
        assert change is switch and joint_net == floor
        assert floor == alt['floor'] == r['after_cost']
        assert switch is alt['switch'] is r['changed']
        assert (floor>2) == (r['choose']=='先查') == (alt['select']=='查')
        print(key, sorted(expected.items()), '净保底', floor, '改判', switch)
    assert demo['R3']['after_cost'] == demo['R4']['after_cost'] and not demo['R3']['changed'] and demo['R4']['changed']
    assert [demo[f'T{i}']['answer'] for i in range(1,6)] == ['过线','否决','否决','待核','否决']
    for i in range(1,6):
        for r in demo[f'T{i}']['rows']:
            a,b,avail,inflight,assets = r['at']
            assert avail == a+b == 7-1-inflight-1 and assets == 6
            assert r['first'] == 20000 and r['stable'] == (30000 if avail == 0 else 30001)
    assert demo['D2']['plan'] == '补诊断' and 'plan' not in demo['D3'] and 'grade' not in demo['D4']
    assert demo['D5'] == {'state':'UNAVAILABLE'}


def team(c1):
    # X14 甲乙，合成账只用于 10 秒路线例的条件比较。独立承诺、资金与安全检验。
    def aid(road=10000, start=0, loss=3, accepted=True, duty=False, now=0, first=True):
        at = road+start
        slack = 14000-at
        a, b = 12-5, 5-1-loss
        assert a+b == 12-loss-1
        blockers = {tag for tag, failed in (
            ('甲', a<0), ('乙', b<0), ('团队', a+b<0), ('排他',duty),
            ('接力',slack<0 or (slack==0 and first is False))) if failed}
        gaps = set()
        if accepted is not True:
            gaps.add('承诺')
        if slack == 0 and first is None:
            gaps.add('先后')
        status = '否决' if blockers else '条件' if gaps else '可接'
        action = '接战' if status=='可接' else '撤' if now+6000<=14000 else '重查退路'
        return slack, (a,b,a+b), blockers, gaps, status, action
    assert [c1['team'](t) for t in (18000,10000,15000)] == [-4000,4000,-1000]
    assert aid() == (4000,(7,1,8),set(),set(),'可接','接战')
    assert aid(18000)[0] == -4000 and aid(start=5000)[0] == -1000
    assert aid(14000,first=None)[4] == '条件' and aid(14000,first=False)[4] == '否决'
    assert aid(loss=5,accepted=None)[1:5] == ((7,-1,6),{'乙'},{'承诺'},'否决')
    assert aid(duty=True,now=8001)[-1] == '重查退路'
    for t, s, loss, ok, duty in product((8000,8001), range(9000,16001), (3,5), (True,None), (True,False)):
        a = aid(s,loss=loss,accepted=ok,duty=duty,now=t)
        assert (a[-1]=='接战') == bool(s<=14000 and loss<=4 and ok and not duty)
        if a[-1] != '接战':
            assert (a[-1]=='撤') == (t<=8000)
    print('接力 -4000/+4000/-1000；另核 112016 组接单、重叠界、排他、个人底线与撤离')


def update(p):
    # 演示两路局部刷新。旧前提和所有独立证明不变，只投影实际查过的选择器与消费。
    for key in ('X03.b.3','X02.a.4'):
        assert p[key]['输入'] == 'P06.4' and p[key]['触发'].startswith('条')
    # 回执为假设有权按共同游戏毫秒读取的单点作业证明，闭点规范化为半开一毫秒段。
    def answer(events, version, *, cut=772000, worker='乙一@1', permit=True, use='两路'):
        if permit is not True:
            return {'state':'UNAVAILABLE'}
        reads, values = {}, {}
        for name, role in [('X03.b.3','决策'),('X02.a.4','作业')]:
            if use not in ('两路',role):
                continue
            selector = ('红方@1', worker, '副点', role, '作业证明', 771000, cut+1, '闭点先收', version)
            hits = {(root, label) for root, who, at, observed, label in events
                    if who==worker and 771000<=at<=cut and observed==cut}
            key = 'supply.' + name
            reads[key] = (selector, len({r for r,_ in hits}), tuple(sorted(hits)))
            states = {s for _,s in hits}
            values[name] = '冲突' if len(states)>1 else next(iter(states),'缺证')
        label = values.get('X03.b.3')
        if label:
            values['可行首选'] = '已过期' if cut>774000 else '追击' if label=='停' else '发展'
            values['要再查余量'] = 776000-cut-2000-12000
        if values.get('X02.a.4') == '复':
            values['确认复工'] = (worker, cut, cut+1)
        return {'values':values, 'reads':reads}
    hit = ('回执A','乙一@1',772000,772000,'复')
    oppose = ('回执B','乙一@1',772000,772000,'停')
    s0 = answer([],1)
    assert all(x[1]==0 for x in s0['reads'].values())
    assert answer([hit],1,worker='乙一@2')['values'] == s0['values']
    s1 = answer([hit,hit],2)
    assert all(x[1]==1 for x in s1['reads'].values()) and len(s1['reads']) == 2
    assert s1['values']['确认复工'] == ('乙一@1',772000,772001)
    assert answer([oppose],3)['values']['可行首选'] == '追击'
    conflict = answer([hit,oppose],3)
    assert conflict['values']['X03.b.3'] == conflict['values']['X02.a.4'] == '冲突'
    assert '确认复工' not in conflict['values'] and conflict['values']['可行首选']=='发展'
    assert answer([hit],3,use='作业')['reads'].keys() == {'supply.X02.a.4'}
    assert answer([hit],3,permit=False) == {'state':'UNAVAILABLE'}
    removed, restored = answer([],4), answer([hit],5)
    assert removed['values']['要再查余量'] == -10000 and removed['values']==s0['values']
    assert restored['values']==s1['values'] and restored['reads']!=s1['reads']
    print('P06.4 实读', sorted(s1['reads']), '查空、异代、同根重复、冲突、分权、撤销和重验')


def station(p, up, k23, k67):
    # X04 丁站新题，X03 重新绑定。已知 5 个格组、前置与基础成本见 11B2-X01。
    port = p['X04.d.3']
    assert port['输入']=='X03.d' and 'k3.branch' in port['知识协作'].split()
    for a, b in [('k3.branch','k3.selection'), ('k3.branch','k6.rank'), ('k3.selection','k6.rank')]:
        assert a in up[b]
    required = {'空','阻','无效'}
    choices = {'空':{'建丁'},'阻':{'维持'},'无效':{'维持'}}
    b = k23['branch'](required, choices, remaining=10000, time=1000+8000+1000)
    assert b['decision']=='候选' and b['slack']==0
    assert k23['branch'](required, {'空':{'建丁'},'阻':{'维持'}})['decision']=='待核'
    costs = {'查费@1':1, '建造@1':6}
    query = {s: (10-costs['建造@1'] if s=='空' else 0)-costs['查费@1'] for s in choices}
    assert query == {'空':3,'阻':-1,'无效':-1}
    values = {'维持':(0,), '甲乙':(5-6,), '丙':(min(4,0)-6,), '查丁':(min(query.values()),)}
    denied = {a for a, (v,) in values.items() if v<0}
    result = k23['selection'](values,veto=denied)
    assert result == ({'维持'},False)
    # 追加 K6 题，一项战略目标，已另核领先、联合可行与兑现，无跨期迁移。
    def replay(rev, *, withdraw=False, gap=False, who='甲方', via=None, inspect=True, name='查丁', with_local=True):
        bind = ('丁@1','甲方','讲解','本席',0,'架空规则','木保底','空阻无效','查费@1',rev)
        rcpt = k67['receipt']
        kr = '分支'+str(rev)
        local = rcpt('k3.selection',bind,'选择'+str(rev),values,via=via or kr)
        direct = rcpt('k3.branch', (bind[0],who,*bind[2:]),kr,
                      {name:values[name]},authorized=not withdraw)
        return k67['rank'](values,binding=bind,local=with_local,selection=local,
                           scout=True,scout_plans={'查丁'},branch=None if gap else direct,denied=denied,authorized=inspect)
    first = replay(1)
    assert first['unique']=='维持' and first['denied']==denied
    assert {'k3.branch','k3.selection'} <= first['reads']
    assert replay(1,name='甲乙')['unique'] is None  # 同值错案
    assert replay(1,with_local=False)['unique'] is None
    assert replay(1,gap=True)['unique'] is None
    assert replay(2,via='分支1')['unique'] is None
    assert replay(2,who='乙方')['unique'] is None
    assert replay(2,withdraw=True) == replay(2,inspect=False) == {'status':'不可用'}
    after = replay(3)
    assert after['best']==first['best'] and after['versions']!=first['versions']
    # 新快照免费确知丁可守。无需本题 X03，不借用之前已经扣费的值。
    now = {a:v for a,v in values.items() if a!='查丁'}
    now['丁'] = (10-6,)
    assert k23['selection'](now,veto=denied-{'查丁'}) == ({'丁'},False)
    scope = ('丁@2','甲方','讲解','本席',0,'架空规则','木保底','已核空','免费证明@1',4)
    rerank = k67['rank'](now, binding=scope, local=True, denied=denied-{'查丁'},
                         selection=k67['receipt']('k3.selection', scope, '选择4', now))
    assert rerank['unique']=='丁' and 'k3.branch' not in rerank['reads']
    print('X04.d.3 → 选择与重排，先维持；缺直接实读、错版和错席停荐；恢复另版；确证丁空改建')


def old_failures(k01, up):
    assert {'k1.novel','k1.trend'} <= up['k3.lesson'] and 'k0.mapframe' in up['k6.corridor']
    assert k01['signal'](110000,[(118000,True)],120000)[2:] == (10000,2000)
    assert k01['signal'](None,[(118000,True)],120000)[2] is None
    n = k01['novel']
    assert n({'同系列'},'同系列',None,14000) == '已见'
    assert [n(set(),'另题',12000+t,14000) for t in (0,2000,3000)] == ['辅助',None,'未见']
    m = k01['mapframe']
    assert m({3:4,1:2},{(3,1)}) == (2,True,True)
    assert m({3:2,1:4},{(3,1)}) == (-2,False,True)
    assert m({3:4},{(3,1)}) == (None,None,True)
    first, second = [2000]*8+[4000,60000], [2000]*8+[8000,60000]
    assert k01['trend'](first,second,10) == 4000
    assert k01['trend'](first,second,10,matched=False) is None
    print('原审反例另核时龄、曝光、提示实收、坡向与跨日 P90')


def dispatch(trial, k23):
    assert trial['revisit'](774000,first=None)['timely'] is None
    assert trial['revisit'](774000)['timely'] is True
    assert trial['revisit'](774001)['timely'] is False
    # K23 的通用映射不接收未登记动作。先核该题允许词表与每格可行性。
    for labels, fallback, reserve in product(product(('外','短',None),repeat=2),(True,None,False),(0,-1,None)):
        m = {n:{v} for n,v in enumerate(labels) if v is not None}
        b = k23['branch']({0,1},m,balance=reserve,fallback=fallback)
        a = trial['old'](list(labels),reserve=reserve,exit_ok=fallback)
        assert b['decision'] == a['answer'] and b['switch'] is a['changed']
        assert bool(b['veto']) == bool(a['hard']) and bool(b['missing']) == bool(a['gaps'])
    assert k23['branch']({0,1},{0:{'甲','乙'},1:{'甲'}})['decision']=='待核'
    assert k23['branch']({0,1},{0:{'甲','乙'},1:{'丙'}})['decision']=='候选'
    cycle = k23['branch']({0,1,2},{0:{'甲','乙'},1:{'乙','丙'},2:{'丙','甲'}})
    assert cycle['common']==set() and cycle['needs_policy_change'] and cycle['switch'] is None
    assert cycle['decision']=='待核'
    print('主方六秒题与 K23 相同口径 81 组，另核并列相交、互斥和同刻次序')


def budgets(c3):
    # C-08。两发成功流，单发许可不因第一笔未受理而回填。
    events = ['发','未受理不收费','发',('单甲',115),('单甲',115)]
    for permit,cap,wall in product((1,2),(139,140,279,280),(1999,2000,4099,4100)):
        calls,pending,confirmed,delivered,errors = c3['simulate'](events,cap,wall,permit)
        launch = cap>=140*permit and wall>=(4100 if permit==2 else 2000)
        assert len(calls)==permit*launch and pending==0
        assert confirmed==115*int(launch and permit==2) and delivered==int(confirmed>0)
        assert ('拒发' in errors)==(not launch or permit==1)
    matrix = {fields[0]:fields[1:] for line in read(K/'11C3.md').splitlines()
              if re.match(r'^\|[01]{4}\|',line) and (fields:=line.split('|')[1:-1])}
    assert len(matrix)==16
    # 新账按整批独算，故障组预八发、实发七次，四张有效账单含三张晚回。
    for pack,reuse,early,upgrade in product((False,True),repeat=4):
        sizes = (6-2*reuse)//(1+pack)
        improved = (3-reuse)*upgrade
        planned = 8+sizes+improved+upgrade
        booked = 140*planned
        settled = 4*105 + sizes*(135 if pack else 105) + improved*140
        bound = 18+12*reuse+50+200+2000*planned
        elapsed = 18+12*reuse+50-10*early+sizes*(60 if pack else 55)+120*improved+210+2000+4*55
        args = pack,reuse,early,upgrade
        r = c3['paired'](*args,booked,bound,planned)
        s = r['summary']
        assert r['status']=='完成' and s['初读']==len(r['got'])==len(r['latency'])==18
        assert (s['许可发数'],s['发数'],s['预留'])==(planned,sizes+improved+7,booked)
        assert (s['实结'],s['悬置'],s['释放'])==(settled,140,booked-settled-140)
        assert (s['上限毫秒'],s['毫秒'],max(r['latency'].values()))==(bound,elapsed,elapsed)
        mode = ''.join(str(int(i)) for i in args)
        measured = [max(v for k,v in r['latency'].items() if k[0]==label) for label in 'rsf']
        assert measured==[68+12*reuse-10*early, elapsed-2430, elapsed]
        assert all(x<=y for x,y in zip(measured,[68,758,3188]))==(not reuse)
        confirmed = 4*75+sizes*(95 if pack else 75)+100*improved
        assert (s['预留量'],s['确认量'],s['悬置量'])==(100*planned,confirmed,100)
        assert matrix[mode]==[f'{planned}/{sizes+improved+7}',f'{sizes+7}/{improved}',
                              f'{planned*100}/{confirmed}',f'{booked}/{settled}/{booked-settled-140}',
                              f'{bound}/{elapsed}', '/'.join(map(str,measured)),str(46+4*upgrade)]
        assert (s['迟账'],s['重试'],s['未受理'],s['拒发'])==(3,1,2,2)
        assert s['程序']==10-early*2 and s['复']==reuse*2
        expected = dict(c3['TARGET'])
        if not upgrade:
            expected['s1'] = expected['s2'] = ('两义','待审','甲')
        assert r['got']==expected
        for i in range(1,7):
            log = r['log'][f'E3/f{i}']
            assert log['投递']==int(i==1) and log['悬置']==140*int(i==2)
            assert len(log['发次'])==1+(i==1) and log['实结']==105*int(i in (1,3,4,5))
        for i in range(3):
            limits = [booked,bound,planned]
            limits[i] -= 1
            bad = c3['paired'](*args,*limits)
            assert bad['status']=='拒启' and not bad['log'] and bad['summary']['发数']==0
    print('C-08 新账 18 项 16 路，逐次核预算、退避、晚回与故障，另试 48 个拒启、32 个授权边界')


def gate(k45):
    # 10C 先验原件，K45 只读已核值，不靠 Fraction 接收文法外原件。
    source = runpy.run_path(str(D/'10-cross-match/10C.py'))
    sample = json.loads(read(D/'10-cross-match/10C.json'))['audit']
    plan = source['unique_windows'](sample)
    assert source['joint_probability']([('fixed','1/2'),('event','1/4'),('fixed','2/4')])==Fraction(5,8)
    for pi in ('1/2','2/4','0.5',0.5,True,'0','1/0','3/2','1/3'):
        test = [dict(r,pi=pi) if r['id']=='W1' else r for r in sample]
        try:
            checked = source['unique_windows'](test)
        except ValueError:
            assert pi not in ('1/2','2/4')
        else:
            assert pi in ('1/2','2/4') and checked==plan
            assert k45['audit'](list(checked.values()),plan)==(4,8,4,Fraction(2,3),['W4'])
    for paths in ([('固定','1/2')],[('fixed','1/2'),('fixed','1/4')]):
        try:
            source['joint_probability'](paths)
        except ValueError:
            continue
        raise AssertionError('无效登记或同路径相反概率未隔离')
    print('10C 原始概率格式、路径和方案先验，K45 仅核已验证投影')


def deadlines(c1,k23,c3):
    # C-09。独算收报末刻、原证、非负域、合计及即时方案。
    u = 2**63-1
    raw = {'报复工':{0},'报停工':{1}}
    def one(start,t,guarantee=False,blocked=False):
        lo,hi = t if type(t) is tuple else (t,t)
        valid = all(x is None or (type(x) is int and 0<=x and x+2000<=u)
                    for x in (lo,hi)) and (lo is None or hi is None or lo<=hi)
        room = 774000-start
        end = 774000-hi if valid and hi is not None else None
        slack = (room-hi if hi is not None else None,room-(lo or 0)) if valid else None
        measured = (slack[0],room-lo if lo is not None else None) if valid else None
        state = ('待核' if not valid else '必迟' if start>774000-(lo or 0)
                 else '待核' if hi is None else '失保' if start>774000-hi else '保证')
        r = c1['timing'](t,start)
        proof = c3['serial_detail'](start,lo,hi)
        assert (r['latest'],r['slack'])==(end,slack)
        assert proof['raw']==(lo,hi) and proof['rejected'] is not valid
        assert proof['source_slack']==r['source_slack']==measured
        assert c3['serial'](start,lo,hi)==(end,slack,state)
        assert {'有保证':'保证','必晚':'必迟','失保证':'失保','时长待核':'待核'}[r['state']]==state
        budget = 0 if blocked else 1
        plan = k23['probe'](start=start,duration=t,require_guarantee=guarantee,
                            budget=budget,fallback=not blocked)
        assert plan['timing']==state and plan['latest_report']==774000
        assert plan['slack_bounds']==(slack or (None,None))
        assert plan['latest_bounds']==((end,774000-(lo or 0)) if valid else (None,None))
        _,_,net,veto,_ = c1['scout'](raw,set(raw),delay=t,start=start,guarantee=guarantee,
                                    budget=budget,retreat=not blocked)
        policy = guarantee and state=='失保'
        assert ('超时' in veto)==('时限' in plan['veto'])==(state=='必迟')
        assert ('策略要求保证' in veto)==('保证策略' in plan['veto'])==policy
        assert ('预算' in veto)==('预算' in plan['veto'])==blocked
        assert ('无退路' in veto)==('退路' in plan['veto'])==blocked
        decision = ('排除' if blocked or policy or state=='必迟'
                    else '候选' if state=='保证' else '待核')
        assert plan['decision']==decision and plan['select']=={'排除':'发展','待核':None,'候选':'查'}[decision]
        assert plan['floor']==net==(3 if decision=='候选' else None)
        return state
    scan = Counter(one(t,(None,12000)) for t in range(760000,776001))
    assert scan=={'保证':2001,'失保':12000,'必迟':2000}
    anchors = (760000,762000,762001,763000,763001,773999,774000,774001,775999,776000)
    cases = ((None,0),(None,1),(None,12000),(0,12000),(11000,12000),(12000,12000),
             (None,u-2000),(0,None),(12000,None),(None,16001),None,(None,None),0,1,
             (None,u-1999),(1,u-1999),(u-1999,None),u-2000,u-1999,(2,1),
             (-1,0),(False,1),(0,True),False,0.0,'0')
    for args in product(anchors,cases,(True,False),(True,False)):
        one(*args)
    for lo,d,cn in [(None,'失保','失保证'),(1999,'失保','失保证'),(2000,'必迟','必晚')]:
        assert c3['serial_detail'](774001,lo,12000,command=(None,2000))['state']==d
        assert c1['timing']((lo,12000),774001,order=(None,2000))['state']==cn
    for amount in (u-2000,u-1999):
        for a,b in [((None,amount),(2000,None)),((2000,None),(None,amount))]:
            assert c1['timing'](a,774001,order=b)['rejected']==(
                c3['serial_detail'](774001,*a,command=b)['rejected'])==(amount>u-2000)
    print('C-09 非负查时与定长下令，逐毫秒',dict(scan),'另核',4*len(anchors)*len(cases),'组及令时变参')


def labels(trial,c1,k23,k45,c3):
    # C-10。冻结题版与独立清单，课堂原键交给各消费，不从已收条数推断完整。
    reset,halt,silence = '报复工','报停工','未获有效报告'
    alias = {'复':reset,'停':halt,'无':silence}
    for fs,ft,missing in product((False,True),repeat=3):
        allowed = {reset:{0,1} if fs else {0},halt:{0,1} if ft else {1}}
        if missing: allowed[silence]={0,1}
        source = trial['red'](fs,ft,missing)['branches']
        raw = {k:v['possible'] for k,v in source.items()}
        assert {k:set(v) for k,v in raw.items()}==allowed
        code = '双' if fs and ft else '复' if fs else '停' if ft else None
        short = {s:allowed[k] for s,k in alias.items() if k in allowed}
        for n in range(7):
            gain = {'追':(n,6),'发':(4,2)}
            best,amounts = {},[]
            for name,states in allowed.items():
                development = 2 if 1 in states else 4
                chase = 6 if 0 not in states else n
                choices = {'发'} if name==silence or development>=chase else set()
                if name!=silence and chase>=development: choices.add('追')
                best[name]=choices
                amounts.append(development if '发' in choices else chase)
            forced = not set.intersection(*best.values())
            switch = True if forced else False if all(len(x)==1 for x in best.values()) else None
            floor = min(amounts)-1
            payoffs = {'复':{'追击':n,'发展':4},'停':{'追击':6,'发展':2}}
            probe = k23['probe'](code,missing,payoffs=payoffs)
            assert {alias[k]:{x[0] for x in v} for k,v in probe['choices'].items()}==best
            assert probe['floor']==floor and probe['switch'] is switch
            assert probe['needs_policy_change'] is forced
            kb,kv = k45['scout'](short,missing,(n,6))
            assert {alias[s]:v for s,v in kb.items()}==best and kv==floor
            for registration in (allowed,set(allowed)):
                assert c1['scout'](raw,registration,gain=gain)==(best,switch,floor,set(),set())
                m = c3['reports'](raw,registration,gain=gain)
                assert m==dict(status='齐',choices=best,switch=switch,needs_policy_change=forced,floor=floor)
            # 同义原根重复不增证。撤去原始登记中的一支，补回前不得判改案或保底。
            repeated = list(raw.items()) + list(short.items())
            if missing: repeated+= [('空',[1,0]),('无报',[0,1])]
            for order in (repeated,repeated[::-1]):
                assert c1['scout'](order,allowed,gain=gain)==(best,switch,floor,set(),set())
                assert c3['reports'](order,allowed,gain=gain)==m
            for key in allowed:
                partial = {k:states for k,states in raw.items() if k!=key}
                assert c1['scout'](partial,allowed,gain=gain)[1:3]==(None,None)
                assert c3['reports'](partial,allowed,gain=gain)['status']=='待核'
    contract = {reset:{0},halt:{1},silence:{0,1}}
    ok = [(k,sorted(v)) for k,v in contract.items()]
    wrong = [ok+[(v,[0,1])] for v in ('迟报','无有效报','未登记',True,None,2)]
    wrong += [ok+[(k,v)] for k,v in [
        (reset,[0,1]),('复',[0,1]),('停',[0]),('无',[1]),(silence,[False,True]),
        (reset,[]),(halt,'1'),(reset,[0.0])]]
    wrong += [[('复',[0,1]),*ok[1:]],ok+[('无',)],ok+[None],None]
    for damaged in wrong:
        for blocked in (True,False):
            out = c1['scout'](damaged,contract,budget=0 if blocked else 1)
            assert out[:3]==({},None,None) and out[4] and ('预算' in out[3])==blocked
        assert c3['reports'](damaged,contract)==dict(status='待核',choices={},switch=None,
                                                    needs_policy_change=None,floor=None)
    assert c1['scout'](ok,contract)[1:3]==(True,1)
    assert c3['reports'](ok,contract)['floor']==1
    print('C-10 课堂原报文与两态，56 组含无报 28 组，重传、撤回、恢复及',len(wrong),'组坏件')


def balances(trial,k23,c3):
    # C-11。独立比较两个时钟，不把整秒题先取整换成旧题，也不把退路预算当时间。
    u = 2**63-1
    amounts = (-u-2,-u-1,-1,0,u,u+1,True,None,False,0.0,'0',-u,1)
    pairs = [('外','短'),('外','外'),('外',None)]
    for clock,durations in [
            ((6000,0),(4000,6000,6001,u,u+1,True,None,0,-1,False,1.0,'1',(4000,4000),(None,12000),[1])),
            ((16,2),(12,14,15,u//1000-2,u//1000-1,True,None,0,-1,False,1.0,'1',(4000,4000),(None,12000),[1]))]:
        seconds = clock==(16,2)
        batch,ref = [],{}
        counts = Counter()
        for amount,d,safe,pair in product(amounts,durations,(True,False,None),pairs):
            # 明确含端。预扣启动成本之后的余额允许负数，布尔无金额含义。
            funds = type(amount) is int and -2**63 <= amount <= u
            valid = type(d) is int and 0 <= d <= (u//1000-2 if seconds else u)
            slack = clock[0]-clock[1]-d if valid else None
            hard,gap = set(),set()
            if not funds: gap.add('成本')
            elif amount < 0: hard.add('超预算')
            if not valid: gap.add('时限')
            elif slack < 0: hard.add('超期')
            if safe is False: hard.add('无退路')
            elif safe is None: gap.add('退路')
            if None in pair: gap.add('改判')
            want = '排除' if hard else '不查' if pair[1]=='外' else '待核' if gap else '候选'
            when = '时间待核' if not valid else '超期' if slack<0 else '及时'
            key = str(len(batch))
            batch.append((key,dict(branches=pair,duration=d,reserve=amount,fallback=safe)))
            counts[want]+=1
            ref[key]=((when,want),slack,hard,gap,
                      {'立即','低承诺'}|({'补侦'} if want=='候选' else set()),
                      {'补侦'} if want=='待核' else set(), False)
            if not seconds:
                a = trial['old'](list(pair),duration=d,reserve=amount,exit_ok=safe)
                paths = {i:{s} for i,s in enumerate(pair) if s}
                b = k23['branch']({0,1},paths,remaining=6000,time=d,balance=amount,fallback=safe)
                assert a['answer']==b['decision']==want and a['slack_ms']==b['slack']==slack
                assert set(a['hard'])=={'逾期' if t=='超期' else t for t in hard}
                assert set(a['gaps'])=={dict(时限='duration_ms',退路='exit_ok',成本='reserve',改判='actions/1')[g] for g in gap}
                assert b['veto']=={dict(超期='时限',超预算='预算',无退路='退路')[f] for f in hard}
                assert b['missing']=={dict(成本='预算',时限='时限',退路='退路',改判='映射')[g] for g in gap}
        for mode,rev in product(('全算','复用','分流'),(False,True)):
            book = c3['Ledger'](mode)
            book.scope = ('整秒题','秒','隔离') if seconds else ('旧承诺题','毫秒','隔离')
            for key,param in reversed(batch) if rev else batch:
                book.item = key
                got = c3['scout'](param,book.step,clock=clock)
                assert got==ref[key],(clock,param,mode,rev,got,ref[key])
            # 允许不同余额独立读到同一个时差，不允许复用预算裁决。
            assert not any('时限' in ref[k][3] for k,_,_ in book.trace)
        print('C-11',clock,len(batch),dict(counts),'三路正反序，逐项核资格、可用及缺口')


def net(c1,k23,c3):
    # 有符号净收益与非负预算、费用分别验。另有否决仍保留数值不可算。
    limits = (-2**63,1-2**63,-1,0,2**63-1)
    raw = {'报复工':{0},'报停工':{1},'未获有效报告':{0,1}}
    for n,fee,budget in product(limits,(0,1,2**63-1),(0,1,2**63-1)):
        gain = {'追':(n,n),'发':(n,n)}
        pay = {s:{'追击':n,'发展':n} for s in ('复','停')}
        a = c1['scout'](raw,raw,cost=fee,budget=budget,gain=gain)
        b = k23['probe'](no_report=True,fee=fee,budget=budget,payoffs=pay)
        valid = n-fee>=-2**63
        result = n-fee if valid and fee<=budget else None
        assert a[2]==b['floor']==result
        assert b['conditional_floor']==(n-fee if valid else None)
        assert ('净额' in a[4])==('净额' in b['missing'])==(not valid)
        assert ('预算' in a[3])==('预算' in b['veto'])==(fee>budget)
        if fee==budget==1:
            assert c3['reports'](raw,raw,gain)['floor']==result
    print('C-11 另核45组净额、费用、预算，未决与否决独立')


def rerank(p,k23,k67):
    # 只在本题另设独立批准的 K6 委托，兑现净木为唯一目标。先行动优先，等同的等待合并。
    assert p['X04.d.3']['输入']=='X03.d'
    assert p['X03.d.1']['输入']=='X03.a'
    receipt = k67['receipt']
    for i,(t,delay,unique) in enumerate([
            (762000,(None,12000),'查'),(774000,(None,12000),None),
            (774001,(None,12000),'发展'),(774001,None,'发展'),
            (774001,(None,2**63-2000),None),(774000,(None,0),'查')]):
        r = k23['probe'](start=t,duration=delay)
        values = {'查':(r['conditional_floor'],),'发展':(2,),'追击':(0,)}
        excluded = {'查'} if r['veto'] else set()
        pending = {'查'} if r['decision']=='待核' else set()
        local,unsettled = k23['selection'](values,veto=excluded,pending=pending)
        bind = ('红方@1','本席','讲解','领先',760000,'木保底',t,delay,'查费1',i)
        rev = f'分支{i}'
        b = receipt('k3.branch',bind,rev,{'查':values['查']})
        s = receipt('k3.selection',bind,f'选择{i}',values,via=rev)
        def rank(current,scope=bind):
            return k67['rank'](values,binding=scope,selection=s,local=True,branch=current,
                               scout=True,scout_plans={'查'},denied=excluded,pending=pending)
        ranked = rank(b)
        assert r['select']==unique==ranked['unique']
        assert ranked['best']==local and unsettled==(unique is None)
        assert {'k3.branch','k3.selection'}<=ranked['reads']
        assert rank(None)['unique'] is None
        assert rank(dict(b,authorized=False))=={'status':'不可用'}
        if i:
            assert rank(prior)['unique'] is None
        prior = b
    print('X03.d→局部选择及另设的 K6 排序，六个修订含撤回、重开、异代相同值')


def main():
    sources()
    dim, feat, activation, up = study()
    old = ports(activation)
    p = check_bindings(dim, feat, activation, up, old)
    app = unique(rows(K/'11C1-activation.csv'), '地址')
    assert {a:set(r['全部候选'].split()) for a,r in app.items()} == activation
    trace = unique(rows(K/'11C1-trace.csv'), '原位')
    lookup = {r['原行']:q for q,r in dim.items() if r['原行']}
    lookup.update({r['复核序号']:'q.'+r['主产物'] for r in rows(W/'history.csv')})
    assert lookup == {k:r['维度'] for k,r in trace.items()}
    timing()
    trial, k01, k23, k67, c3 = [runpy.run_path(str(K/f'11C{s}.py'))
                                for s in ['-trial','2-K01','2-K23','2-K67','3']]
    c1 = runpy.run_path(str(K/'11C1.py'))
    for case, extra in [('invest', {'k3.netflow'}), ('scout', {'k3.diagnosis','k3.branch'}), ('aid', {'k3.support'})]:
        status, steps, gaps = c1['plan'](dim, feat, ('decide', 'compare', case), team=case=='aid')
        shared = {'k3.'+s for s in 'visible admissible margin benefit alternative risk selection'.split()}
        assert status=='已选题' and not gaps and {r[4] for r in steps} == shared | extra
        for q, st, m, ex, key, _ in steps:
            assert q==feat[key]['生产维度'] and m==feat[key]['方法'] and ex==feat[key]['执行器']
            assert st==dim[q]['策略']
    old_failures(k01, up)
    regress(c3,trial)
    dispatch(trial,k23)
    partial_evidence(k01)
    k45 = runpy.run_path(str(K/'11C2-K45.py'))
    red_variants(k23,c1,k45,c3)
    signal_order(k23,trial)
    economy_vector(k23,k67)
    windows(k45)
    autonomous(k67)
    expansion(k23,k67,c1)
    red_team(trial,k23,c1)
    budgets(c3)
    gate(k45)
    deadlines(c1,k23,c3)
    labels(trial,c1,k23,k45,c3)
    balances(trial,k23,c3)
    net(c1,k23,c3)
    rerank(p,k23,k67)
    team(c1)
    update(p)
    station(p,up,k23,k67)
    print('11C 跨组离线推演完成，不含生产运行、全特征实现和独立评审')


if __name__ == '__main__':
    main()
