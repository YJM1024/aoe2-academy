"""009 r1 T070–071。教学用纸面执行对照，Python 3.12 -IBS。只读原题，不调历史程序。"""
import ast
from collections import Counter, defaultdict
import csv
from graphlib import TopologicalSorter
from itertools import product
from math import ceil
from pathlib import Path
import re
import sys

K = Path(__file__).resolve().parent
W = K.parents[2] / 'outputs/design-pilot/kpx-01/11/0002/out'


def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def ports(show=None):
    old = rows(W/'dependencies.csv')
    dims = rows(W/'dimensions.csv')
    supply = {r['原地址']: r['返回字段'] for file in K.glob('11B1-*.csv') for r in rows(file)}
    shape = '端口 输入 触发 实证与生产 计算或采证 返回及量纲 知识协作 缺证及撤销 变参核验'.split()
    wanted, offered = {}, {}
    counts, pairings, roles = Counter(), Counter(), Counter()
    for start, n in zip((1, 7, 13, 19), (63, 53, 72, 64)):
        tag = f'X{start:02}'
        for line in (K/f'11B2-{tag}.md').read_text().splitlines():
            if not re.match(r'^\|X\d\d\.[a-z](?:\.\d+)?\|', line):
                continue
            k, named, check, loss = line.split('|')[1:-1]
            if k.count('.') == 2:
                assert k not in wanted and all((named, check, loss))
                wanted[k] = (named, check, loss)
            else:
                assert k not in supply
                supply[k] = (named, check, loss)
        block = rows(K/f'11C3-{tag}.csv')
        assert len(block) == n
        for r in block:
            key = r['端口']
            assert list(r) == shape and all(x and x.strip() for x in r.values()), key
            assert start <= int(key[1:3]) < start+6 and key not in offered, key
            offered[key] = r
    assert len(supply) == 182 and len(old) == len(wanted) == len(offered) == 252
    assert wanted.keys() == offered.keys() == {r['上游返回路径'].removeprefix('supply.') for r in old}
    assert len({r['主产物'] for r in dims}) == len(dims) == 137
    features = {r['键']: r for r in rows(W/'features.csv')}
    current = {r['维度'] for f in K.glob('11C1-K??.csv') for r in rows(f)}
    updated = {r['键'] for f in K.glob('11C2-K??.csv') for r in rows(f)}
    lookup = {r['地址']:set(r['全部候选'].split()) for r in rows(K/'11C1-activation.csv')}
    assert set(lookup)==set(supply)
    assert updated==set(features) and current=={'q.'+k for k in updated}
    edges = defaultdict(dict)
    absent, replicated = set(), set()
    for r in old:
        target, source = r['消费节点'], r['输入']
        k = target + '.' + r['序']
        assert r['上游返回路径'] == 'supply.'+k and source in supply and target in supply
        named, check, loss = wanted[k]
        o = offered[k]
        assert named.split()[0] == source == o['输入'] and check.startswith(r['角色']), (k, source, check)
        assert o['触发'].startswith(r['角色']) and k not in edges[target]
        roles[r['角色']] += 1
        edges[target][k] = source
        helpers = o['知识协作'].split()
        used = [] if helpers == ['-'] else helpers
        assert len(set(used)) == len(used) and set(used) <= features.keys(), (k, used)
        for f in used:
            d, = [d for d in dims if d['主产物'] == f]
            assert d['方法'] == features[f]['方法'] == 'm.'+f and d['策略'] == 's.'+f and d['维度'] == 'q.'+f
            assert d['执行器'] == features[f]['执行器'] and source in d['专业入口'].split() and f in lookup[source], (k,f)
            pairings['共列' if target in d['专业入口'].split() else '供方'] += 1
        counts[(source[0], bool(used))] += 1
        if not any({source, target} <= set(d['专业入口'].split()) for d in dims):
            absent.add(k)
        if show in (k, 'all'):
            print('supply.'+k, r['角色'], named, check, loss)
            print('上游', source, supply[source], '\n本口', o, '\n受方', target, supply[target])
    assert len(edges) == 83
    assert roles=={'必':168,'条':70,'否':12,'选':2}
    assert sum(x['来源']=='原' for x in old)==230
    order = list(TopologicalSorter({t: set(v.values()) for t,v in edges.items()}).static_order())

    def reachable(skip):
        got = defaultdict(set)
        for end in order:
            for name, start in edges.get(end, {}).items():
                if name != skip:
                    got[end].update({start} | got[start])
        return got

    full = reachable(None)
    for key, o in offered.items():
        changed = reachable(key)
        if changed == full:
            replicated.add(key)
    assert len(absent) == 47 and sum(offered[k]['输入'][0]=='P' for k in absent) == 17
    assert len(replicated) == 9 and absent & replicated == {'X18.d.4'}
    print('供给端、列协作候选与否', sorted(counts.items()))
    print('角色',dict(roles),'协作分量',dict(pairings))
    print('原未同列', len(absent), *sorted(absent))
    print('删除后可达集不变', len(replicated), *sorted(replicated))
    if show and show != 'all' and show not in offered:
        raise ValueError(show)


def old_questions():
    # 只提取 35 个 case 的常量。预期单独放置，求值器只看业务输入。
    src = (W/'probe.py').read_text(encoding='utf-8')
    frozen = next(x.value for x in ast.parse(src).body if isinstance(x, ast.Assign)
                  and len(x.targets)==1 and getattr(x.targets[0], 'id', '') == 'batch')
    assert isinstance(frozen, ast.List)
    batch = []
    expected = {}
    for row in frozen.elts:
        assert isinstance(row, ast.Call) and isinstance(row.func, ast.Name) and row.func.id == 'case'
        key, group, action, answer = map(ast.literal_eval, row.args)
        p = {x.arg: ast.literal_eval(x.value) for x in row.keywords}
        batch.append((key, group, action, p))
        assert key not in expected
        expected[key] = tuple(answer.split())
    assert len(batch) == 35 and sum(map(len, expected.values())) == 117
    return batch, expected


def number(n):
    return type(n) is int and -2**63<=n<2**63


def stamp(x):
    if type(x) is tuple:
        return tuple(map(stamp, x))
    if type(x) in (bool, str, int):
        return type(x).__name__, x
    raise ValueError('未通过键检查')


class Ledger:
    """单工人。计量单位和费率仅限本组。固定场景外，另传已校验的 scope。"""
    def __init__(self, mode):
        self.mode = mode
        self.cache = {}
        self.stats = Counter()
        self.trace = []
        self.latency = []

    def step(self, name, x, fn, kind='程序'):
        shared = self.mode == '复用' or (self.mode == '分流' and kind == '程序')
        key = stamp((self.scope, name, x))
        s = self.stats
        if shared:
            s['查'] += 1
            s['毫秒'] += 1
            if key in self.cache:
                original, v = self.cache[key]
                self.trace.append((self.item, name, original))
                s['复'] += 1
                return v
        s[kind] += 1
        delay, ins, outs = {'程序':(5,0,0), '轻量':(50,80,20), '升级':(120,200,60)}[kind]
        s['毫秒'] += delay
        s['预留量'] += ins + outs
        s['费用上界'] += ins + 3*outs
        v = fn(*x)
        if v == '无回执':
            s['悬置'] += 1
            s['悬置量'] += ins+outs
            s['悬置费'] += ins+3*outs
        elif shared and v != '引错':
            self.cache[key] = (self.item, v)
        return v

    def answer(self, key, action, p):
        begin = self.stats['毫秒']
        self.item = key
        self.stats.update({'初读':1, '毫秒':1})
        self.scope = ('题组1', '甲', 'G1', '本人', '事前', '教学', '证据1', '准许7',
                      '秒', '构建1', '计量1', p.get('_scope', '常量组'))
        if p.get('allow', True) is not True:
            result = ('不可用',)
        elif p.get('build', 'G1') != 'G1':
            result = ('隔离','错版')
        elif p.get('pov', True) is not True:
            result = ('未知','补视角')
        else:
            result = {'route':route, 'scout':scout, 'queue':queue, 'meaning':meaning}[action](p, self.step)
        self.latency.append(self.stats['毫秒']-begin)
        return result

    def summary(self):
        s = self.stats.copy()
        s['回执量'] = s['预留量'] - s['悬置量']
        s['确认费'] = s['费用上界'] - s['悬置费']
        s['P95'] = sorted(self.latency)[ceil(len(self.latency)*95/100)-1]
        return dict(s)


def route(p, step):
    r, t, e, z = p.get('ready'), p.get('start'), p.get('err',0), p.get('stop',1600)
    b = p.get('hold')
    if not all(number(n) and n >= 0 for n in (r,t,e,z)) or (b is not None and type(b)!=bool) or r < e:
        return '隔离','格式错误'
    lo, hi = step('初始', (r-e,r+e,1560,42), lambda l,h,d,w: (d-w-h,d-w-l))
    when = '过期' if hi < 0 else '可赶' if lo >= 0 else '跨零'
    def release(a,b,t,z):
        return ('已释放' if t>=z else '可动' if t>=b else
                '尚未可动' if t<a else '资格待核')
    may = step('发动', (r-e,r+e,t,z), release)
    time = step('到达', (1560,42,t), lambda d,w,t: '按时' if d-t >= w else '晚发')
    hold = {None:'留守待核', False:'可离', True:'禁离'}[b]
    tests = {when,may,time,hold}
    result = ('否决' if tests & {'过期','已释放','尚未可动','晚发','禁离'}
              else '待核' if tests & {'跨零','留守待核','资格待核'} else '合格')
    return when, may, time, hold, result


def queue(p, step):
    w, cash = p.get('windows'), p.get('paid')
    if not number(cash) or (w is not None and not (
            type(w) in (tuple,list) and len(w)==2 and
            all(type(v) in (tuple,list) and len(v)==2 and
                all(number(n) and n>=0 for n in v) for v in w))):
        return '隔离','格式错误'
    def compare(a,b):
        if a[0]>=a[1] or b[0]>=b[1]:
            return '无效'
        left,right = sorted((a,b))
        return '交接' if left[1]==right[0] else '重叠' if left[1]>right[0] else '分离'
    overlap = '未知' if w is None else step('区间', tuple(map(tuple,w)), compare)
    return overlap, step('支付', (cash,80), lambda n,q: '缺款' if n < q else '可付')


def meaning(p, step):
    text, src = p.get('text'), p.get('source')
    demos = {'近似':'并存', '目标相反':'不同', '无回执':'无回执', '越界':'引错'}
    if type(src) != str or not src or type(text)!=str or text not in (*demos,'无依据'):
        return '隔离','格式错误'
    if text == '无依据':
        return '待核','无证'
    result = step('比对', (src,text), lambda _,x:demos[x], '轻量')
    if result == '并存':
        return step('分歧', (src,text,result), lambda *_:('两义','待审'), '升级')
    return {'不同':('异类','反例'), '无回执':('失败','待对账'), '引错':('隔离','引用错误')}[result]


def scout(p, step, *, clock=(16,2)):
    """两格试件。actual 是已核选择，不把缺报、误报或冲突自作同一格。"""
    if type(clock) is not tuple or not all(map(number,clock)) or clock not in ((16,2),(6000,0)):
        raise ValueError('限六秒承诺题毫秒或十六秒整秒题，两者仅收定长')
    span, paid, exit_ok = p.get('duration'), p.get('reserve'), p.get('fallback')
    # 预算独立于时差。越界、错型和缺值在任何一步查值前均标为缺证。
    valid_balance = number(paid)
    delta = p.get('changes')
    if type(delta) is not bool:
        delta = None
    if 'branches' in p:
        b = p['branches']
        actual = None
        if type(b) in (list,tuple) and len(b)==2 and all(type(x) is str and x in ('短','外','守') for x in b):
            actual = b[0]!=b[1]
        delta = actual if 'changes' not in p or delta is actual else None
    slack = None
    # 原题秒、旧题毫秒。整数时长与串行总量都须落入合法毫秒域。
    if number(span) and span>=0 and (span+clock[1])*(1000 if clock==(16,2) else 1) < 2**63:
        # 这里只接受两个教学题的固定时钟。原 6 秒题止于承诺，不再多扣一次令时。
        name = '补侦' if clock==(16,2) else '旧承诺毫秒'
        slack = step(name, (*clock,span), lambda d,a,t:d-a-t)
    hard, gaps = set(), set()
    def test(label, fail, ok):
        if ok is None:
            gaps.add(label)
        elif not ok:
            hard.add(fail)
    test('时限','超期', None if slack is None else slack>=0)
    test('成本','超预算', paid>=0 if valid_balance else None)
    test('退路','无退路', exit_ok if type(exit_ok) is bool else None)
    if delta is None:
        gaps.add('改判')
    time = '时间待核' if slack is None else '超期' if slack<0 else '及时'
    answer = '排除' if hard else '不查' if delta is False else '待核' if gaps else '候选'
    available = {'立即','低承诺'}
    if answer=='候选':
        available.add('补侦')
    return (time, answer), slack, hard, gaps, available, {'补侦'} if answer=='待核' else set(), False


def run(batch, mode):
    ledger = Ledger(mode)
    result = {}
    details = {}
    for key, group, kind, p in batch:
        out = ledger.answer(key, kind, p)
        if kind=='scout' and type(out[0]) is tuple:
            details[key] = out
            out = out[0]
        assert key not in result
        result[key] = out
    return result, details, ledger


partial = set('跨零 资格待核 留守待核 待核 隔离 错版 不可用 未知 补视角 无效 两义 待审 无证 失败 待对账 引用错误 时间待核 格式错误'.split())


def score(batch, want, got):
    # 先核请求身份，再按合同槽位计数。孤儿项与空行也阻断。
    c = Counter()
    by_group = defaultdict(Counter)
    assert len(batch)==len(want)==len({x[0] for x in batch}) and set(want)=={x[0] for x in batch}
    for key, group, *_ in batch:
        left, right = want[key], got.get(key, ())
        a = Counter({'项':1,'字段':len(left),'缺':max(0,len(left)-len(right)),'多':max(0,len(right)-len(left))})
        a['未齐项'] = int(any(x in partial for x in right) or len(right)!=len(left))
        a['未知或待核字段'] = sum(x in {'跨零','资格待核','留守待核','待核','未知','两义','待审','时间待核'} for x in right)
        for x,y in zip(left,right):
            if x!=y:
                a['错'] += 1
                a['误确'] += int(y not in partial)
            else:
                a['对'] += 1
        c.update(a)
        by_group[group].update(a)
    for k in got.keys()-want.keys():
        c['孤项'] += 1
        c['多'] += len(got[k])
    return c, by_group


def benchmark():
    batch, expected = old_questions()
    for mode in ('全算','复用','分流'):
        got, details, book = run(batch,mode)
        s,g = score(batch,expected,got)
        assert got==expected and s['对']==117
        stats = book.summary()
        print(mode, stats, '错、缺、多、误确', *(s[k] for k in ('错','缺','多','误确')))
        print('逐组 项、字段、未齐项、未知或待核字段、P95')
        for name, c in g.items():
            d = sorted(d for row,d in zip(batch,book.latency) if row[1]==name)
            print(name, *(c[k] for k in ('项','字段','未齐项','未知或待核字段')), d[ceil(.95*len(d))-1])
        if mode!='分流':
            actual = tuple(stats.get(k,0) for k in ('初读','程序','轻量','升级','查','复','费用上界','确认费','悬置费','毫秒','P95'))
            assert actual == ((35,62,6,3,0,0,1980,1840,140,1005,171) if mode=='全算'
                             else (35,33,5,2,71,31,1460,1320,140,761,173))
        if mode=='复用':
            assert ('u2','分歧','u1') in book.trace and not any(k=='u7' for k,*_ in book.trace)
            print('复用记录',book.trace)
        if mode=='全算':
            for k in got:
                print(k, '预期',*expected[k], '实算',*got[k])
        # 候选策略的结果必须与手定预期一致，不能互为标准答案。
        wrong = {**got, 'p4':got['p1'], 'u3':()}
        z = score(batch,expected,wrong)[0]
        assert z['缺']==2 and z['误确']==z['错']==1
        for key in ('s1','s5','s10','s16'):
            v = got[key]
            assert v[-1] != '合格'
        # 两个错误的复用办法：留守变化复用整答、误差变化复用资格。
        wrong = {**got,'s2':got['s19'], 's10':got['s11']}
        z = score(batch,expected,wrong)[0]
        assert z['错']==z['误确']==4
        ordering = 'p4 p5 p3 p1 p6 p2'.split()
        altered = sorted(batch,key=lambda x: ordering.index(x[0]) if x[0] in ordering else 6)
        shuffled,_,changed = run(altered,mode)
        assert shuffled==expected and changed.summary()==stats
        peak = max(d for row,d in zip(altered,changed.latency) if row[1]=='经济')
        assert peak==(11 if mode=='全算' else 8)
        print('经济重排',mode,peak,'毫秒，原批次汇总不变')
    print('删掉 u3 并错签 p4 拦截漏2、误确1。错复用 s2 和 s10 拦截误确4。')


def extended():
    for mode in ('全算','复用'):
        old = Ledger(mode)
        old.scope = ('旧承诺题','毫秒','隔离')
        for i,(span,pair,budget,fallback,value,decision,hard,gaps) in enumerate((
                (4000,('外','外'),0,True,2000,'不查',set(),set()),
                (4000,('外','短'),0,True,2000,'候选',set(),set()),
                (4000,('外',None),0,True,2000,'待核',set(),{'改判'}),
                (4000,(None,None),0,True,2000,'待核',set(),{'改判'}),
                (4000,(),0,True,2000,'待核',set(),{'改判'}),
                (4000,('外','短'),-1,None,2000,'排除',{'超预算'},{'退路'}),
                (4000,('外','短'),-1,False,2000,'排除',{'超预算','无退路'},set()),
                (None,('外','短'),-1,False,None,'排除',{'超预算','无退路'},{'时限'}),
                (6000,('外','短'),0,True,0,'候选',set(),set()),
                (6001,('外','短'),0,True,-1,'排除',{'超期'},set())
        )):
            old.item = i
            detail = scout(dict(duration=span,branches=pair,reserve=budget,fallback=fallback),
                           old.step,clock=(6000,0))
            assert detail[0][1]==decision and detail[1:4]==(value,hard,gaps)
    print('旧承诺题 10 变体双路分项相符')
    batch = []
    want = {}
    detailed = {}
    def add(p, t, choice):
        key = len(batch)
        batch.append((key,'侦察','scout',p))
        want[key] = (t,choice)
        return key

    # 独立预期按业务真值格给，无需读执行器内部时间、否决顺序或旧输出。
    for d,c,b,f in product((12,14,15,None),(True,False,None),(-1,0,None),(True,False,None)):
        params = dict(duration=d,changes=c,reserve=b,fallback=f)
        bad = {x for x,y in [('超期',d==15), ('超预算',b==-1), ('无退路',f is False)] if y}
        miss = {x for x,y in zip(('时限','改判','成本','退路'),(d,c,b,f)) if y is None}
        if bad:
            ans = '排除'
        elif c is False:
            ans = '不查'
        elif d in (12,14) and c is True and b==0 and f is True:
            ans = '候选'
        else:
            ans = '待核'
        time = {12:'及时',14:'及时',15:'超期',None:'时间待核'}[d]
        key = add(params,time,ans)
        detailed[key] = ({12:2,14:0,15:-1,None:None}[d],bad,miss)
    base = dict(duration=12,reserve=0,fallback=True)
    for m,v in [(('外','外'),'不查'),(('外','短'),'候选'),(('外',None),'待核'),((None,None),'待核'),
                ((),'待核'),(None,'待核'),(('外',),'待核'),(('外','未知'),'待核'),(('外','守'),'候选')]:
        k = add(dict(base,branches=m),'及时',v)
        detailed[k] = (2,set(),{'改判'} if v=='待核' else set())
    for req in (dict(duration=12,changes=None),base,dict(base,changes=True,branches=()),
                dict(base,changes=False,branches=('短','外'))):
        k = add(req,'及时','待核')
        detailed[k] = (2,set(),{'改判','成本','退路'} if 'reserve' not in req else {'改判'})
    assert len(batch)==121
    for mode in ('全算','复用'):
        got,detail,book = run(batch,mode)
        assert want==got
        for k,(slack,hard,gaps) in detailed.items():
            assert detail[k][1:4]==(slack,hard,gaps)
            available,pending,unique = detail[k][4:]
            assert available==({'立即','低承诺','补侦'} if want[k][1]=='候选' else {'立即','低承诺'})
            assert pending==({'补侦'} if want[k][1]=='待核' else set()) and not unique
        for fake in ('排除','不查','候选'):
            mark = score(batch,want,{**got,120:('及时',fake)})[0]
            assert mark['错']==mark['误确']==1
        print('另验 X03',mode,dict(score(batch,want,got)[0]),dict(Counter(v[1] for v in got.values())),book.summary())
        missing = {k:len(v[3]) for k,v in detail.items() if v[3]}
        hidden = Counter(got[k][1] for k in missing if not partial.intersection(got[k]))
        assert len(missing)==94 and sum(missing.values())==147 and hidden=={'排除':37,'不查':6}
        assert score(batch,want,got)[0]['未齐项']==51
        print('两栏摘要未齐51，明细缺条件',len(missing),'题、缺口',sum(missing.values()),'摘要看不出缺项的裁决',dict(hidden))
    batch.clear()
    want.clear()
    for n,wrong in ((1,True),(0,False),(12,12.0),(12,-1),(0,0.0),(1,'1'),(12,float('nan')),
                    (1,float('inf')),(1,[]),(0,{}),(1,None)):
        for seq in ((n,wrong),(wrong,n)):
            for x in seq:
                add(dict(base,duration=x,branches=('外','短')),
                    *[('时间待核','待核'),('及时','候选')][x is n])
    for wrong in (True,False,float('nan'),float('inf'),'-1',0.0,[],{},None):
        for f in (True,False):
            add(dict(duration=1,changes=True,reserve=wrong,fallback=f),'及时','待核' if f else '排除')
    for wrong in (0,1,[],{},'false'):
        add(dict(duration=1,changes=True,reserve=0,fallback=wrong),'及时','待核')
        add(dict(duration=1,changes=wrong,reserve=0,fallback=True),'及时','待核')
        add(dict(duration=False,changes=wrong,reserve=-1,fallback=wrong),'时间待核','排除')
    assert len(batch)==77
    for seq,mode in product((batch,batch[::-1]),('全算','复用')):
        got,detail,_ = run(seq,mode)
        assert got==want
        for k in range(64,77,3):
            assert detail[k][2:4]==({'超预算'},{'时限','改判','退路'})
    print('混型正反序',len(batch),'全算、复用均符合人工预期')


def cross():
    # 从所有容许世界逐一取资格，独立反查端点公式。每个时点在本题可动直至释放。
    batch, want = [], {}
    for r,e,t,z,b in product(range(1510,1526),range(4),range(1509,1527),(1514,1518,1522,1600),(True,False,None)):
        worlds = range(r-e,r+e+1)
        init = {w+42<=1560 for w in worlds}
        able = {w<=t<z for w in worlds}
        good = {w<=t<z and t+42<=1560 and not h for w in worlds for h in ((True,False) if b is None else (b,))}
        k = len(batch)
        batch.append((k,'地图','route',dict(ready=r,err=e,start=t,stop=z,hold=b)))
        want[k] = ('跨零' if len(init)>1 else '可赶' if True in init else '过期',
                   '已释放' if t>=z else '资格待核' if len(able)>1 else '可动' if True in able else '尚未可动',
                   '按时' if t<=1518 else '晚发',
                   '留守待核' if b is None else '禁离' if b else '可离',
                   '待核' if len(good)>1 else '合格' if True in good else '否决')
    n = len(batch)
    for a,b,c,d,w in product(range(5),range(5),range(5),range(5),(79,80,81)):
        k = len(batch)
        batch.append((k,'经济','queue',dict(windows=((a,b),(c,d)),paid=w)))
        want[k] = ('无效' if not range(a,b) or not range(c,d) else '重叠' if set(range(a,b)) & set(range(c,d))
                   else '交接' if b==c or d==a else '分离', '可付' if w!=79 else '缺款')
    for seq,mode in product((batch,batch[::-1]),('全算','复用')):
        got,_,_ = run(seq,mode)
        assert got==want, next((k,v,got[k]) for k,v in want.items() if got[k]!=v)
    print('正反序双路 地图',n,'经济',len(batch)-n,'共',sum(map(len,want.values())),'字段')


def reports(raw, expected, gain=None):
    """同版红方题已核可达报文。固定费用 1 木。只核映射与逐报最优，未核资格。"""
    no = dict(status='待核',choices={},switch=None,needs_policy_change=None,floor=None)
    aliases = {'报复工':'报复工','报停工':'报停工','未获有效报告':'未获有效报告',
               '复':'报复工','停':'报停工','无':'未获有效报告','无报':'未获有效报告','空':'未获有效报告'}
    containers = (list,tuple,set,frozenset)
    if type(expected) not in (*containers,dict) or not all(type(k) is str and k in aliases for k in expected):
        return no
    wanted = {aliases[k] for k in expected}
    if not {'报复工','报停工'}<=wanted:
        return no
    if type(raw) is dict:
        raw = list(raw.items())
    if type(raw) not in (list,tuple):
        return no
    by_key = {}
    for item in raw:
        if type(item) not in (tuple,list) or len(item)!=2:
            return no
        k,states = item
        if type(k) is not str or k not in aliases or type(states) not in containers:
            return no
        code = aliases[k]
        if not all(type(x) is int and x in (0,1) for x in states):
            return no
        domain = set(states)
        must = {'报复工':{0},'报停工':{1},'未获有效报告':{0,1}}[code]
        if not must<=domain or (code in by_key and by_key[code]!=domain):
            return no
        by_key[code] = domain
    if by_key.keys()!=wanted:
        return no
    if type(expected) is dict:
        for k,v in expected.items():
            if (type(v) not in containers or not all(type(x) is int and x in (0,1) for x in v)
                    or set(v)!=by_key[aliases[k]]):
                return no
    if gain is None:
        gain = {'追':(0,6),'发':(4,2)}
    if type(gain) is not dict or gain.keys()!={'追','发'} or not all(
            type(v) in (tuple,list) and len(v)==2 and all(map(number,v)) for v in gain.values()):
        return no
    choices,values = {},[]
    for k,states in by_key.items():
        legal = ('发',) if k=='未获有效报告' else ('追','发')
        scores = {a:min(gain[a][x] for x in states) for a in legal}
        choices[k] = {a for a,v in scores.items() if v==max(scores.values())}
        values.append(max(scores.values()))
    fixed = bool(set.intersection(*choices.values()))
    witness = any(a.isdisjoint(b) for a,b in product(choices.values(),repeat=2))
    same = all(len(a)==1 for a in choices.values()) and fixed
    floor = min(values)-1
    return dict(status='齐' if number(floor) else '待核',choices=choices,
                switch=True if witness else False if same else None,
                needs_policy_change=not fixed, floor=floor if number(floor) else None)


def report_tests():
    # 从真态正推可达报告，逐报核行动承受的最差结果。
    for a,b,x in product((False,True),(False,True),range(7)):
        possible = {0:{'报复工','未获有效报告'},1:{'报停工','未获有效报告'}}
        if a:
            possible[1].add('报复工')
        if b:
            possible[0].add('报停工')
        raw = {'报复工':{0,1} if a else {0},'报停工':{0,1} if b else {1},'未获有效报告':{0,1}}
        mapping = reports(raw,{k:{i for i in (0,1) if k in possible[i]} for k in raw},
                          {'发':(4,2),'追':(x,6)})
        want = {}
        for k in raw:
            defend = 2 if k in possible[1] else 4
            pursue = x if k in possible[0] else 6
            want[k] = ({'发'} if k=='未获有效报告' or defend>pursue else
                       {'追'} if pursue>defend else {'发','追'})
        must_change = {'追'} in want.values()
        switch = True if must_change else None if {'发','追'} in want.values() else False
        assert mapping==dict(status='齐',choices=want,needs_policy_change=must_change,switch=switch,floor=1)


    r2 = {'报复工':{0},'报停工':{1},'未获有效报告':{0,1}}
    short = [('复',[0]),('停',[1]),('无',[0,1])]
    baseline = reports(short,r2)
    assert baseline['floor']==1 and baseline['switch'] is True
    for name in ('无','无报','空','未获有效报告'):
        assert reports(short+[(name,[1,0])],r2)==baseline
    for bad in ('无有效报','迟报','未登记',None,False):
        assert reports(short[:2]+[(bad,[0,1])],r2)['status']=='待核'
    for bad in (short[:2],short+[('报复工',[0,1])],short+[('无',[0])],short+[('停',[True])],
                [('复',[0,1])]+short[1:], [('停',[1]),('无',[0,1])],r2|{'报停工':{0}}):
        assert reports(bad,r2)==dict(status='待核',choices={},switch=None,needs_policy_change=None,floor=None)
    assert reports(r2,r2,{'发':(4,-2**63),'追':(0,6)})['floor'] is None
    assert reports(short[:2],{'复','停'})['floor']==3
    assert reports(short,r2)==baseline
    print('原课堂三种报告，28 组逐报首选、改判和扣费。重传、撤证、错形、漏支及越界复验')


def signals():
    """X03 鲜题，保留方向、剩余状态、逐支可行首选。固定成本 1 木，仅问完备条件下的改判。"""
    pay = {'追击':{'复工':0,'停工':6}, '发展':{'复工':4,'停工':2}}
    def options(states,silent=False):
        scores = {a:min(v[s] for s in states) for a,v in pay.items() if not silent or a=='发展'}
        return tuple(sorted(a for a,v in scores.items() if v==max(scores.values()))), max(scores.values())
    both = set(next(iter(pay.values())))
    assert options(both)==(('发展',),2)
    for false_resume, false_stop, silence in product((False,True),repeat=3):
        contexts = {'报复工':both if false_resume else {'复工'}, '报停工':both if false_stop else {'停工'}}
        if silence:
            contexts['未获有效报告']=both
        policy = {report:options(worlds,report=='未获有效报告') for report,worlds in contexts.items()}
        assert all(len(actions)==1 for actions,_ in policy.values())
        change = len({actions for actions,_ in policy.values()})>1
        floor = min(v for a,v in policy.values())-1
        assert change == (not false_stop)
        assert floor == (1 if false_resume or false_stop or silence else 3)
        print('容许假复工报、假停工报、无报',int(false_resume),int(false_stop),int(silence),
              policy, '改判', change, '扣后木',floor)

    for changed in (3,5):
        pay['追击']['复工']=changed
        informed = [options({state}) for state in both]
        silent = options(both,True)
        assert silent==(('发展',),2) and min(v for _,v in informed+[silent])-1==1
        assert options(both)[1]-1==changed-1
    print('追击复工收益改3、5，无报仅准发展，净保底仍1。错放追击会误报2、4')

    def tied(first, complete=True, consistent=True):
        if not first or not all(first) or not complete or not consistent:
            return None,None
        no_common = not set.intersection(*first)
        if any(a.isdisjoint(b) for a,b in product(first,repeat=2)):
            return no_common,True
        return no_common,False if all(len(a)==1 for a in first) else None

    assert tied([set(x) for x in ('甲乙','乙丙','甲丙')]) == (True,None)
    assert tied([set(x) for x in ('甲乙','甲','甲')]) == (False,None)
    assert tied([{'甲'},{'甲'}]) == (False,False)
    assert tied([{'甲'},{'乙'}]) == (True,True)
    assert tied([{'甲'},{'乙'}],complete=False) == tied([{'甲'},{'乙'}],consistent=False) == (None,None)
    print('全域无共同首选、互斥对、有交集未决、未闭合和冲突分别核实')


def replay():
    """额外演示。隔离输入、误命中与查询前撤权。_scope 是试件传入的已核元组。"""
    batch, _ = old_questions()
    first = batch[0][-1]
    sample = (7, '红','讲解','本人',1512000,'口径1','实录1','退路反证查询水位6')
    cache = Ledger('复用')
    for i,x in enumerate(sample):
        cache.answer(i, 'route', dict(first,_scope=sample[:i]+('改',)+sample[i+1:]))
    assert not cache.trace
    old = cache.answer('新','route',dict(first,_scope=sample))
    assert not cache.trace
    assert cache.answer('又','route',dict(first,_scope=sample))==old
    assert len(cache.trace)==3
    assert cache.answer('禁','route',dict(first,_scope=sample,allow=False,build='G2'))==('不可用',)
    assert len(cache.trace)==3
    bad = (('route',dict(first,err=False)),('route',dict(first,start=1518.0)),
           ('route',dict(first,hold=0)), ('route',dict(first,stop=[])),
           ('queue',dict(paid=True)),('queue',dict(windows=[(0,False),(0,1)],paid=85)),
           ('meaning',dict(text='近似',source=None)),('meaning',dict(text=[],source='a')))
    for i,(action,p) in enumerate(bad):
        assert cache.answer(i,action,p)==('隔离','格式错误')
        assert cache.answer(i,'route',dict(first,_scope=sample))==old
    assert len(cache.trace)==3*9
    print('八个改单项均未复用，撤权统一拒绝，八个错形隔离后下一项可算')

    # 100/200 ms 两路。共享步骤须联合计费。并发示例只有两个槽，均为先行后分叉。
    def best(deadline, budget, slots):
        paths = {'快':{'快核':(100,3)}, '慢':{'慢核':(200,1)}}
        fit = []
        for a,b in product(paths,repeat=2):
            units = list(paths[a].values()) + list(paths[b].values())
            # 异对象各算一次，额外加入同对象共享前置 20 ms、1 单位。
            cost = sum(n for _,n in units)+1
            ms = (sum if slots==1 else max)(t for t,_ in units)+20
            if cost <= budget and ms <= deadline:
                fit.append((cost,ms,a,b))
        return min(fit,default=None)
    assert best(270,7,2)==(3,220,'慢','慢')
    assert best(170,7,2)==(7,120,'快','快') and best(170,6,2) is None
    assert best(270,7,1)==(7,220,'快','快')
    print('双槽 270/170/降预算，单槽 270',*(best(*x) for x in ((270,7,2),(170,7,2),(170,6,2),(270,7,1))))


def simulate(events, cap, wall_ms=4100, allowed=2, detail=False, service_ms=55, request='同工作'):
    """一次授权计划。业务键相同，逐发、逐凭证结算。"""
    if (type(allowed) is not int or allowed not in (1,2) or
            type(service_ms) is not int or not 0<service_ms<=2000):
        raise ValueError('题设只允许一或二发，每次最长 2000 毫秒')
    need, bound = 140*allowed, 2000*allowed + 100*(allowed-1)
    ok = type(cap) is int and cap >= need and type(wall_ms) is int and wall_ms >= bound
    calls, waiting, bills, errors, trace = [], {}, {}, [], []
    stop = None
    retry = delivered = False
    elapsed = 0
    # free 是尚未分给发次的计划预留。已释放金额不回填发数。
    free = need if ok else 0
    for item in events:
        n = len(calls)
        if item in ('撤权','过租','取消','撤销'):
            stop = item
        elif item == '发':
            if not ok or stop or n>=allowed or (n and not retry) or errors:
                errors.append('拒发')
            else:
                elapsed += (100 if n else 0) + service_ms
                calls.append((request,n+1))
                free -= 140
                waiting[n+1] = 140
                retry = False
        elif item in ('未受理不收费','未知','超时'):
            if n not in waiting:
                errors.append('回执无对应发次')
            elif item == '未受理不收费':
                del waiting[n]
                retry = stop is None
            elif waiting[n] is not None:
                elapsed += 2000-service_ms
                waiting[n] = None
                stop = '超时'
        elif type(item) is tuple and len(item) in (2,3):
            ticket, amount = item[:2]
            send = item[2] if len(item)==3 else n
            if (type(ticket) is not str or not ticket or type(amount) is not int or
                    type(send) is not int or not 0<=amount<=140):
                errors.append('账单格式或上界错误')
            elif ticket in bills:
                if bills[ticket] != (send, amount):
                    errors.append('对账冲突')
            elif send not in waiting:
                errors.append('对账冲突')
            else:
                del waiting[send]
                bills[ticket] = (send, amount)
                if not stop and not errors:
                    delivered = True
        else:
            errors.append('回执格式错误')
        settled = sum(amount for _,amount in bills.values())
        pending = len(waiting)*140
        released = (need if ok else 0) - free - pending - settled
        assert min(free, released)>=0 and elapsed<=bound
        trace.append((item,len(calls),elapsed,free,released,settled,pending,int(delivered)))
    pending = len(waiting)*140
    settled = sum(amount for _,amount in bills.values())
    if detail:
        return {'授权':allowed,'计划就绪':ok,'发次':calls,'毫秒':elapsed,'上限毫秒':bound,
                '预留':need if ok else 0,'释放':(need if ok else 0)-settled-pending,'实结':settled,
                '悬置':pending,'投递':int(delivered),'拦截':errors,'终止':stop,'轨迹':trace,
                '未发释放':free,'凭证':bills}
    return calls,pending,settled,int(delivered),errors


def receipts():
    first = ['发','未知','发']
    assert simulate(first,280)[1:]==(140,0,0,['拒发'])
    bill = ('单甲',115)
    for stop in ('撤权','取消','过租'):
        got = simulate(first+[stop,bill,bill,('单甲',119)],280)
        assert got==([('同工作',1)],0,115,0,['拒发','对账冲突'])
    retry = ['发','未受理不收费','发',bill,bill]
    assert simulate(retry,280)==([('同工作',1),('同工作',2)],0,115,1,[])
    for cap,wall in ((140,4100),(279,4100),(280,4099),(True,4100),(280,4100.0)):
        assert simulate(retry,cap,wall)[:4]==([],0,0,0)
    assert simulate(retry[:3],140,2000,1)==([('同工作',1)],0,0,0,['拒发'])
    assert simulate(['发',bill],140,2000,1)==([('同工作',1)],0,115,1,[])
    for cap,wall in ((139,2000),(140,1999)):
        assert simulate(['发'],cap,wall,1)==([],0,0,0,['拒发'])
    spent = simulate(retry,280,service_ms=2000,detail=True)
    assert spent['毫秒']==4100 and spent['释放']==165 and spent['未发释放']==0
    assert simulate(retry[:2]+['取消','发'],280)[1:]==(0,0,0,['拒发'])
    assert simulate(retry[:3]+[('旧单',115,1)],280)[1:]==(140,0,0,['对账冲突'])
    assert simulate([bill],280)[1:]==(0,0,0,['对账冲突'])
    assert simulate(['发','超时',bill],140,2000,1,True)['毫秒']==2000
    assert simulate(['发','超时',bill],140,2000,1)[1:]==(0,115,0,[])
    assert simulate(['发','未知','未知','未受理不收费','发'],280)[1:]==(0,0,0,['拒发'])
    print('一次授权140/2000，双次280/4100，各减一均拒启，未知拒重发，撤权、取消、过租晚回零投递')


# 另一批题的逐项预期。它只参与评分，不能给计划、选题或作答提供输入。
TARGET = {
    'r1':('可赶','首证1','齐'), 'r2':('待核','无证','缺3'),
    'r3':('排除','无证','齐'), 'r4':('可赶','首证2','缺3'),
    's1':('异类','反例','甲'), 's2':('异类','反例','甲'),
    's3':('同类','支持','乙'), 's4':('两义','待审','丙'),
    's5':('同类','支持','乙'), 's6':('隔离','错引','丁'),
    's7':('待核','无证','无'), 's8':('不可用',),
    'f1':('异类','反例','戊'), 'f2':('失败','待对账','己'),
    'f3':('终止','取消','庚'), 'f4':('不可用',),
    'f5':('终止','过租','壬'), 'f6':('失败','未受理','癸'),
}


def paired(pack=False, reuse=False, early=False, upgrade=True, cap=10000, wall_ms=120000, attempts=60):
    """同一队列，一槽，全部在零时刻到达。计时包括初读、探查、排队和退避。"""
    if not all(type(x) is bool for x in (pack,reuse,early,upgrade)):
        raise ValueError('策略开关须为布尔量')
    tests = {'r1':(763000,(11000,12000,13000)), 'r2':(763000,(12000,13000,None)),
             'r3':(763001,(11000,12000,13000)), 'r4':(762001,(12000,11000,None))}
    # 同句。同一分类问题以“保存”为参照。各根给 E3 的可见解释、E4 的补充核验与模拟引用。
    anchors = {'甲':(('进攻','保存'),('进攻',),'甲'), '乙':(('保存',),(),'乙'),
               '丙':(('进攻','保存'),('进攻','保存'),'丙'), '丁':(('进攻',),(),'外')}
    for root in '戊己庚辛壬癸':
        anchors[root] = (('进攻',),(),root)
    inputs = dict(zip((f's{i}' for i in range(1,9)), '甲甲乙丙乙丁无甲'))
    inputs.update(zip((f'f{i}' for i in range(1,7)), '戊己庚辛壬癸'))
    faults = dict(zip((f'f{i}' for i in range(1,7)), ('重试','未知','取消','撤权','过租','单发')))
    ids = tuple(tests)+tuple(inputs)
    s = Counter(初读=len(ids), 毫秒=len(ids), 发数=0, 预留=0, 释放=0, 实结=0, 悬置=0)
    got, log, latency, reads, work = {}, {}, {}, {}, {}
    result = dict(summary=s, got=got, log=log, latency=latency, reads=reads, work=work, status='完成')
    # 初读与查值也占墙钟。连本批准入探查时间都不足时，一个输入都不读。
    if not number(wall_ms) or wall_ms<len(ids)+12*reuse:
        result['status']='拒启'
        s['初读']=s['毫秒']=0
        for k in ids:
            got[k]=('未运行','准入超限')
            latency[k]=0
        return result

    def finish(k, value):
        assert k not in got
        got[k] = value
        latency[k] = s['毫秒']

    # 准入初读包含授权、基本证据和分组。每次仅查一次索引，按来源和原证复核同句候选。
    producers, hooks = [], defaultdict(list)
    scope = ('训练1','甲课','红','讲解','首修','授权3','前缀2','规则1','反证扫描4')
    for k,root in inputs.items():
        if k=='s8':
            finish(k,('不可用',))
            continue
        if root not in anchors:
            finish(k,('待核','无证','无'))
            continue
        key = stamp((scope, '回头',root,anchors[root],faults.get(k,'常规')))
        source = None
        if reuse:
            s.update(查=1,毫秒=1)
            for ref in producers:
                if reads[ref][0]==key:
                    source = ref
                    s['复']+=1
                    break
                s['拒错复用']+=1
        reads[k] = key,source
        if source is None:
            producers.append(k)
        hooks[source or k].append(k)


    # 本批所有高风险项都可能用到一次 E4。先按候选全额预留，不借未来回执少算。
    risk = set('甲丙丁')
    normal = [k for k in producers if k not in faults]
    size = 2 if pack else 1
    packets = [normal[i:i+size] for i in range(0,len(normal),size)]+[[k] for k in faults]
    optional = {k for k in producers if upgrade and inputs[k] in risk}
    allowed = {k:2 if faults.get(k) in ('未知','重试') else 1 for k in producers}
    n = sum(allowed[p[0]] for p in packets)+len(optional)
    local_bound = sum(v is not None for _,durations in tests.values() for v in durations)*5
    bound = s['毫秒']+local_bound+n*2000+sum(100 for p in packets if allowed[p[0]]==2)
    s.update(许可发数=n,上限毫秒=bound,计划费用=n*140)
    if not (number(attempts) and attempts>=n and number(cap) and cap>=140*n and
            number(wall_ms) and wall_ms>=bound):
        result['status']='拒启'
        for k in ids:
            if k not in got:
                finish(k,('未运行','计划超限'))
        return result
    s['预留'] = 140*n
    s['预留量'] = 100*n

    # 本地必交所有缺口，只问存在性和首个正证。找齐首证后再算后缀不可能改变字段。
    for k,(start,spans) in tests.items():
        missing = [str(i) for i,t in enumerate(spans,1) if t is None]
        witness = None
        work[k] = []
        for i,duration in enumerate(spans,1):
            if duration is None:
                continue
            if early and witness is not None:
                s['省算']+=1
                continue
            s.update(程序=1,毫秒=5)
            margin = 776000-start-duration-2000
            work[k].append((i,margin))
            if margin>=0 and witness is None:
                witness = i
        finish(k,('可赶' if witness else '待核' if missing else '排除',
                  f'首证{witness}' if witness else '无证', '缺'+','.join(missing) if missing else '齐'))

    def send(group,tier):
        head = group[0]
        count = len(group)
        packet = tier+'/'+'+'.join(group)
        fault = faults.get(head)
        grant = allowed[head] if tier=='E3' else 1
        assert 1<=count<=2 and (count==1 or (tier=='E3' and not faults.keys()&set(group)))
        ms,ins,outs = (50+5*count,45+15*count,10+5*count) if tier=='E3' else (120,80,20)
        bill = ('账/'+packet,ins+outs*3)
        events = ['发',bill]
        if fault=='重试':
            events = ['发','未受理不收费','发',bill,bill]
        elif fault=='单发':
            events = ['发','未受理不收费','发']
        elif fault=='未知':
            events = ['发','未知','发']
        elif fault:
            events = ['发',fault,bill,bill]
        step = simulate(events,140*grant,2000*grant+100*(grant-1),grant,True,ms,packet)
        step.update(组=tuple(group),输入=ins,输出=outs)
        assert packet not in log and step['计划就绪']
        log[packet] = step
        s[tier]+=len(step['发次'])
        s['发数']+=len(step['发次'])
        s['重试']+=len(step['发次'])-1
        s['拒发']+=step['拦截'].count('拒发')
        s['未受理']+=events.count('未受理不收费')
        s['迟账']+=int(step['终止'] is not None and bool(step['凭证']))
        s['确认量']+=(ins+outs)*len(step['凭证'])
        s['悬置量']+=100*int(bool(step['悬置']))
        for field in ('毫秒','实结','释放','悬置'):
            s[field]+=step[field]
        return step


    for group in packets:
        step = send(group,'E3')
        for k in group:
            root = inputs[k]
            light,strong,citation = anchors[root]
            if step['终止']=='撤权':
                value = ('不可用',)
            elif step['终止'] in ('取消','过租'):
                value = ('终止',step['终止'],root)
            elif step['悬置']:
                value = ('失败','待对账',root)
            elif not step['投递']:
                value = ('失败','未受理',root)
            elif citation!=root:
                value = ('隔离','错引',root)
            else:
                viable = set(light)
                if len(viable)>1 and k in optional:
                    extra = send([k],'E4')
                    optional.remove(k)
                    assert extra['投递'] and set(strong)<=viable
                    viable.intersection_update(strong)
                if len(viable)>1:
                    value = ('两义','待审',root)
                elif viable=={'保存'}:
                    value = ('同类','支持',root)
                else:
                    assert viable=={'进攻'}
                    value = ('异类','反例',root)
            for target in hooks[k]:
                finish(target,value)

    s['条件未用释放'] = 140*len(optional)
    s['释放'] += s['条件未用释放']
    s['释放量'] = s['预留量']-s['确认量']-s['悬置量']
    assert s['释放量']>=0 and s['发数']<=n and s['毫秒']<=bound
    assert s['实结']+s['释放']+s['悬置']==s['预留']==sum(x['预留'] for x in log.values())+140*len(optional)
    return result


def pair_quality(r):
    """按原项号逐栏、逐组核质量。迟到终止与欠证仍有独立应答槽位。"""
    by_group = defaultdict(Counter)
    overall = Counter()
    for k,want in TARGET.items():
        got = r['got'].get(k,())
        c = Counter(项=1,字段=len(want),漏=max(0,len(want)-len(got)),多=max(0,len(got)-len(want)))
        c['对'] = sum(x==y for x,y in zip(want,got))
        c['错'] = min(len(want),len(got))-c['对']
        c['有实答'] = int(got==want and got[0] in ('可赶','排除','异类','同类'))
        c['反例应答'] = int('反例' in want)
        c['反例正确'] = int('反例' in want and got==want)
        c['误确'] = int(bool(got) and got[0] in ('可赶','排除','异类','同类') and got!=want)
        c['含缺口'] = int(any(v in ('待核','缺3','两义','隔离','失败','终止','不可用') for v in got))
        by_group[k[0]].update(c)
        overall.update(c)
    overall['多']+=sum(max(1,len(v)) for k,v in r['got'].items() if k not in TARGET)
    for group,c in by_group.items():
        sample = sorted(r['latency'][k] for k in TARGET if k.startswith(group))
        c['P95'] = sample[ceil(.95*len(sample))-1]
    series = sorted(r['latency'].values())
    for pct in (50,95,99):
        overall['P'+str(pct)] = series[ceil(pct*len(series)/100)-1]
    return overall,by_group


def reconcile(r,pack,reuse,early,upgrade):
    """另按首个见证、包成员、逐发凭证与故障题规重算，不以汇总相等代替逐项复验。"""
    s = r['summary']
    assert r['status']=='完成' and r['latency'].keys()==TARGET.keys()
    assert {k:v for k,(_,v) in r['reads'].items() if v}==({'s2':'s1','s5':'s3'} if reuse else {})
    assert 's8' not in r['reads'] and 's7' not in r['reads']
    assert r['work']==dict(r1=[(1,0)] if early else [(1,0),(2,-1000),(3,-2000)],
                           r2=[(1,-1000),(2,-2000)],r3=[(1,-1),(2,-1001),(3,-2001)],
                           r4=[(1,-1),(2,999)])


    expected, clock = Counter(初读=18,查=12*reuse,复=2*reuse,程序=10-2*early),18+12*reuse
    for k,work in r['work'].items():
        clock+=5*len(work)
        assert r['latency'][k]==clock
    normal = ('s1','s3','s4','s6') if reuse else ('s1','s2','s3','s4','s5','s6')
    size = 2 if pack else 1
    required = [('E3',normal[i:i+size]) for i in range(0,len(normal),size)]
    required+= [('E3',(f'f{i}',)) for i in range(1,7)]
    if upgrade:
        required+= [('E4',(k,)) for k in normal if k in ('s1','s2','s4')]
    assert {x+'/'+ '+'.join(g) for x,g in required}==set(r['log'])
    expected.update(许可发数=len(required)+2+upgrade,发数=len(required)+1,迟账=3,拒发=2,重试=1,未受理=2)
    for tier,group in required:
        name = tier+'/'+'+'.join(group)
        row = r['log'][name]
        grant = 2 if name in ('E3/f1','E3/f2') else 1
        i,o = (80,20) if tier=='E4' else (75,20) if len(group)==2 else (60,15)
        assert row['组']==group and (i,o)==(row['输入'],row['输出'])
        sends = 2 if name=='E3/f1' else 1
        assert row['发次']==[(name,n+1) for n in range(sends)]
        charge = 0 if name in ('E3/f2','E3/f6') else i+3*o
        hold = 140 if name=='E3/f2' else 0
        assert row['凭证']==({'账/'+name:(sends,charge)} if charge else {})
        assert row['投递']==int(name=='E3/f1' or group[0].startswith('s'))
        assert row['拦截']==(['拒发'] if name in ('E3/f2','E3/f6') else [])
        assert row['悬置']==hold and row['实结']==charge
        assert row['授权']==grant and row['预留']==140*grant and row['释放']==140*grant-charge-hold
        assert row['上限毫秒']==(4100 if grant==2 else 2000)
        delay = 120 if tier=='E4' else 60 if len(group)==2 else 55
        duration = {'E3/f1':210,'E3/f2':2000}.get(name,delay)
        assert row['毫秒']==duration
        clock+=duration
        expected[tier]+=sends
        expected['实结']+=charge
        expected['确认量']+=(i+o)*int(charge>0)


    n = expected['许可发数']
    expected.update(毫秒=clock,上限毫秒=18+12*reuse+50+200+2000*n,预留=140*n,预留量=100*n,
                    释放=140*(n-1)-expected['实结'],释放量=100*(n-1)-expected['确认量'],悬置=140,悬置量=100)
    assert all(s[k]==v for k,v in expected.items())
    assert max(r['latency'].values())==clock


def compare():
    from copy import deepcopy
    base = paired()
    _,bounds = pair_quality(base)
    for flags in product((False,True),repeat=4):
        p,u,e,a = flags
        r = paired(*flags)
        reconcile(r,*flags)
        s = r['summary']
        c,g = pair_quality(r)
        assert not (c['漏'] or c['多'] or c['误确'])
        assert c['错']==(0 if a else 4) and c['反例正确']==(3 if a else 1)
        assert {k for k in TARGET if r['got'][k]!=TARGET[k]}==(set() if a else {'s1','s2'})
        violations = [k for k in g if g[k]['P95']>bounds[k]['P95']]
        status = '错答拒收' if c['错'] else '超时拒收' if violations else '原路' if r==base else '合成等质'
        print('同批', ''.join(map(str,map(int,flags))), status,violations,
              *[s[k] for k in '初读 查 复 程序 许可发数 发数 E3 E4 预留 实结 释放 悬置 预留量 确认量 悬置量 上限毫秒 毫秒'.split()],
              [g[k]['P95'] for k in 'rsf'],c['P50'],c['P95'],c['P99'],c['对'],c['错'])
        plan = [s[k] for k in ('计划费用','上限毫秒','许可发数')]
        assert paired(*flags,*plan)==r
        empty = paired(*flags,wall_ms=0)
        assert empty['status']=='拒启' and not empty['summary']['初读'] and not empty['reads']
        for i in range(3):
            edge = plan.copy()
            edge[i]-=1
            halt = paired(*flags,*edge)
            assert halt['status']=='拒启' and not halt['log'] and not halt['work']
            assert not halt['summary']['预留'] and not halt['summary']['发数']
            assert halt['got'].keys()==TARGET.keys()


        if flags in ((False,False,False,True),(True,True,True,True)):
            print('逐组',dict(g),'合计',dict(c))
            for k in TARGET:
                print(k,'预期',TARGET[k],'实算',r['got'][k],r['latency'][k],
                      '来源',r['reads'][k][1] if k in r['reads'] else '未查')
            for packet,row in r['log'].items():
                print(packet,'逐步',row['轨迹'],'未发释放',row['未发释放'])
        # 真实错答穿过评分器。跨证同句复用、删难例、晚回误交、虚报硬否决。
        bad = deepcopy(r)
        bad['got'].update(s1=r['got']['s3'],f3=r['got']['f1'],r2=('排除','无证','齐'))
        del bad['got']['f2']
        broken = pair_quality(bad)[0]
        assert broken['漏']==3 and broken['误确']==3
        for packet,field,delta in (('E3/f1','实结',-1),('E3/f2','悬置',-140),
                                   ('E3/f3','投递',1),('E3/f6','授权',1)):
            bad = deepcopy(r)
            bad['log'][packet][field]+=delta
            try:
                reconcile(bad,*flags)
            except AssertionError:
                continue
            raise AssertionError(('未拦截坏账',packet,field))
    print('16 路逐项及重放，48 次整批降限，漏难例、错复用、误交、错判与四种错账均能拒收')


def serial_detail(start,lo,hi,*,command=(2000,2000)):
    """红方副点。保留原区间，用非负时长与定长令时给出独立的必要条件。"""
    out = dict(raw=(lo,hi),order=command,source_slack=None,slack=None,latest=None,
               state='待核',rejected=True)
    if type(command) is not tuple or len(command)!=2:
        return out
    for a,b in ((lo,hi),command):
        if any(x is not None and not (number(x) and x>=0) for x in (a,b)):
            return out
        if a is not None and b is not None and a>b:
            return out
    low = (lo or 0)+(command[0] or 0)
    high = None if hi is None or command[1] is None else hi+command[1]
    # 各段端点独立可达。缺一上界时，另一端上界也须能与已证下界合计。
    if not number((hi if hi is not None else lo or 0)+
                  (command[1] if command[1] is not None else command[0] or 0)):
        return out
    out.update(latest=776000-high if high is not None else None,rejected=False)
    if not number(start) or not 760000<=start<2**63:
        return out
    def margin(t):
        if t is not None and number(776000-t-start):
            return 776000-t-start
    a,b = margin(high),margin(low)
    out['source_slack'] = a,b if lo is not None and command[0] is not None else None
    out['slack'] = a,b
    out['state'] = ('保证' if a is not None and a>=0 else '必迟' if b is not None and b<0
                    else '失保' if a is not None else '待核')
    return out


def serial(start,lo,hi):
    detail = serial_detail(start,lo,hi)
    return detail['latest'],detail['slack'],detail['state']


def last_signal():
    tally = Counter()
    for t in range(760000,776001):
        r = serial_detail(t,None,12000)
        assert r['source_slack']==(762000-t,None) and r['slack']==(762000-t,774000-t)
        assert r['state']==('必迟' if t>774000 else '保证' if t<=762000 else '失保')
        tally[r['state']]+=1
    assert tally=={'必迟':2000,'失保':12000,'保证':2001}
    upper = 2**63-1
    for t,(lo,hi) in product((760000,762000,762001,763000,763001,773999,774000,774001,775999,776000),
                             ((None,0),(None,1),(None,12000),(0,12000),(11000,12000),(12000,12000),
                              (None,upper-2000),(0,None),(12000,None),(None,16001),(None,None))):
        best = t+2000+(lo or 0)
        worst = t+2000+hi if hi is not None else None
        state = ('必迟' if best>776000 else '待核' if worst is None else
                 '保证' if worst<=776000 else '失保')
        actual = serial_detail(t,lo,hi)
        assert not actual['rejected'] and actual['state']==state
        assert actual['source_slack'][1]==(None if lo is None else 776000-best)
    for pair in ((True,0),(1,0),(-1,0),(None,upper-1999),(None,'0'),(0,0.0)):
        assert serial_detail(774001,*pair)['rejected']
        assert serial(774001,*pair)==(None,None,'待核')
    assert serial_detail(774001,None,12000,command=(None,2000))['state']=='失保'
    assert serial_detail(774001,1,None,command=(0,upper))['rejected']
    assert serial_detail(774001,None,upper,command=(1,None))['rejected']
    print('固定令时拟启逐毫秒',dict(tally),'另验110组端点含全缺、拒算、仅令时上界与交叉极值')


def balance_tests():
    lower,upper = -(2**63),2**63-1
    for clock in ((6000,0),(16,2)):
        n = upper if clock==(6000,0) else upper//1000-2
        durations = ((4000,6000,6001,n,n+1,True,None) if clock==(6000,0)
                     else (12,14,15,n,n+1,False,None))
        cases = []
        for balance,duration,exit_ok,pair in product((lower-1,lower,-1,0,upper,upper+1,True,None),
                durations,(True,False,None),(('外','短'),('外','外'),('外',None))):
            facts = dict(duration=duration,branches=pair,reserve=balance,fallback=exit_ok)
            bad,gaps = set(),set()
            slack = None
            if type(duration) is not int or duration>n:
                gaps.add('时限')
            else:
                slack = (6000 if clock==(6000,0) else 14)-duration
                if slack<0:
                    bad.add('超期')
            if type(balance) is not int or balance in (lower-1,upper+1):
                gaps.add('成本')
            elif balance in (lower,-1):
                bad.add('超预算')
            if exit_ok is False:
                bad.add('无退路')
            elif exit_ok is None:
                gaps.add('退路')
            if pair[1] is None:
                gaps.add('改判')
            ans = ('排除' if bad else '不查' if pair[1]=='外' else '待核' if gaps else '候选')
            cases.append((facts,ans,slack,bad,gaps))
        assert len(cases)==504
        for mode,seq in product(('全算','复用','分流'),(cases,cases[::-1])):
            book = Ledger(mode)
            book.scope = ('同题余额',clock)
            for i,(facts,ans,slack,bad,gaps) in enumerate(seq):
                book.item = i
                out = scout(facts,book.step,clock=clock)
                assert out[0][1]==ans and out[1:4]==(slack,bad,gaps)
                assert out[4]==({'立即','低承诺','补侦'} if ans=='候选' else {'立即','低承诺'})
                assert out[5]==({'补侦'} if ans=='待核' else set()) and not out[6]
            assert book.stats['程序']==(288 if mode=='全算' else 4)
            assert book.stats['复']==(0 if mode=='全算' else 284)
        print(clock,'504 组，三路双序判据/否决/缺口/候选均符',dict(Counter(v[1] for v in cases)))
    # 同一本账的两个计时投影，不复用不同单位或不同扣令口径。
    ledger = Ledger('复用')
    ledger.item,ledger.scope = '交叉', ('同账',)
    common = dict(branches=('外','短'),duration=4,reserve=0,fallback=True)
    assert scout(common,ledger.step)[1]==10
    assert scout(common,ledger.step,clock=(6000,0))[1]==5996
    assert ledger.stats['复']==0
    for clock in ((6000,False),(16.0,2),[],None):
        try:
            scout(common,ledger.step,clock=clock)
        except ValueError:
            continue
        raise AssertionError('未隔离错时钟')


def timing():
    for start,count in ((762000,1001),(762001,1000),(763000,1),(763001,0)):
        margins = [776000-start-t-3000-1000-2000 for t in range(7000,8001)]
        assert sum(x>=0 for x in margins)==count
        when = '保证' if count==1001 else '失保' if count else '必迟'
        assert serial(start,11000,12000)==(762000,(min(margins),max(margins)),when)
    assert serial(763000,12000,12000)==(762000,(-1000,-1000),'必迟')
    assert serial(772000,None,12000)==(762000,(-10000,2000),'失保')
    assert serial(763000,12000,None)==(None,(None,-1000),'必迟')
    assert serial(2**63-1,774001,774001)[1:]==((-2**63,-2**63),'必迟')
    assert serial(2**63-1,774002,774002)[1:]==((None,None),'待核')
    assert serial(2**63-1,774001,774002)[1:]==((None,-2**63),'必迟')
    assert serial(None,12000,12000)==(762000,None,'待核')
    assert serial(772000,12000,12000)==(762000,(-10000,-10000),'必迟')
    for d in (2**63-2001,2**63-2000):
        legal = d+2000==2**63-1
        assert serial(760000,d,d)==((776000-d-2000,(14000-d,14000-d),'必迟')
                                      if legal else (None,None,'待核'))


    for mode in ('全算','复用'):
        n = (2**63-1)//1000-2
        b = [(i,'侦察','scout',dict(duration=t,changes=True,reserve=-1,fallback=None))
             for i,t in enumerate((n,n+1))]
        _,d,_ = run(b,mode)
        assert d[0][1:4]==(14-n,{'超期','超预算'},{'退路'})
        assert d[1][1:4]==(None,{'超预算'},{'时限','退路'})
    print('X03 四时点各1001个容许行程。及时1001/1000/1/0。串行总量恰合法、越界1均核验')

    cases = Counter()
    for received,freed,due,travel in product((None,0,1518000,1518001,1560000),
            (None,0,1518000,1518001,1560000),(None,1560000),(None,42000,1560001)):
        facts = (received,freed,due,travel)
        # 正耗时外路，未知能取的最早完成与既有证据比较。穷尽端点公式另验。
        possible = due is None or max(received or 0,freed or 0)+(travel or 1)<=due
        expect = False if not possible else True if None not in facts else None
        latest = due-travel if due and travel else None
        known = [x for x in facts[:2] if x is not None]
        late = ((latest is not None and (latest<0 or any(x>latest for x in known)))
                or (due is not None and travel is None and any(x>=due for x in known)))
        actual = False if late else None if None in facts else True
        assert actual==expect
        cases[actual]+=1
    print('10A 外路合格窗150格',dict(cases))


    # 10A 表的外路五根，独立覆盖归属以外路启动确证为前提，不接到场读数。
    def launch(t,opening,closing,windows,full):
        if t<opening or (closing is not None and t>=closing):
            return None,'越界',False if full else None
        if windows is None:
            return True,'时界未明',None
        if any(a<=t<=b for a,b in windows):
            return True,'及时',True
        kind = '早' if t<windows[0][0] else '迟' if t>windows[-1][1] else '窗洞'
        return True,kind,False if full else None

    starts = [(1540000,1488000,None,1512000,1518000),(1513000,1499000,1749000,1505000,1518000),
              (1753000,1749000,None,1754000,1758000),(1518000,1499000,None,1510000,1518000),
              (1510000,1489000,None,1500000,1518000)]
    rows = [launch(t,x,y,[(a,b)],True) for t,x,y,a,b in starts]
    assert [row[1] for row in rows]==['迟','及时','早','及时','及时']
    assert all(row[0] for row in rows) and rows[2][2] is False
    assert launch(1749000,1499000,1749000,[(1505000,1518000)],True)==(None,'越界',False)
    assert launch(1753000,1749000,None,[(1754000,1758000)],False)==(True,'早',None)
    assert launch(1756000,1749000,None,[(1754000,1755000),(1757000,1758000)],True)==(True,'窗洞',False)
    assert launch(1756000,1749000,None,None,True)==(True,'时界未明',None)
    print('10D 外路可证5根，任务内实启、时界与本题全扫采用',rows)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('须启用断言')
    if len(sys.argv)==2:
        ports(sys.argv[1])
    elif len(sys.argv)==1:
        ports()
        benchmark()
        extended()
        cross()
        signals()
        report_tests()
        replay()
        receipts()
        compare()
        timing()
        last_signal()
        balance_tests()
    else:
        raise SystemExit('只可附一个端口或 all')
