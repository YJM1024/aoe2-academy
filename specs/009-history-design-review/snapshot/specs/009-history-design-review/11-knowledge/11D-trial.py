"""11D 课堂小题。仅对已授权、同版、固定任务的教学材料验算，不接受外部调用。"""
import csv
import json
import runpy
from pathlib import Path
from fractions import Fraction as Q
from itertools import combinations

K = Path(__file__).resolve().parent
D = K.parent
P = K.parents[2] / 'outputs/design-pilot/kpx-01'


def load_rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def seven():
    """由 09/10 的指定原件独立恢复七窗。字母仅为课堂下标。"""
    a = json.loads((D/'09-ai-review/bridge.json').read_text())
    assert (a['match'], a['task_root'], a['branch'], a['build'], a['clock']) == (
        'FG-01', 'FG-01/A/1', 'observed', 'G1', 'game-ms')
    assert a['research_alias'] == dict(protocol='R-FERRY',item='V01',actor='U',slot=1,
                                      source='a',window=1,orders='m1',route='outer')
    p, z = a['prior'], a['after']
    assert p['inclusive'] is True and p['travel_ms'] == 42000 and p['route'] == 'S'
    last = p['deadline_ms']
    items = {'a': (max(p['delivered_ms'], p['release_ms']) - last, 'outer',
                   z['started_ms'] - last, z['arrived_ms'] - last)}
    assert z['coverage_closed_ms'] == [1512000, 1540000]
    def rows(name):
        rs = load_rows(D/'10-cross-match'/('10A-'+name+'.csv'))
        assert sorted(r['source'] for r in rs) == list('bcdefg')
        return {r['source']:r for r in rs}
    before, act, after = [rows(t) for t in ('prefix', 'action', 'result')]
    origin = load_rows(P/'12/0002/out/opportunities.csv')
    assert len(origin) == 7

    names = {}
    for i, h in zip('abcdefg', origin):
        assert (h['study'], h['build'], h['outer_s']) == ('R-FERRY','G1','42')
        names[i] = h['match']+'/'+h['opportunity']
        if i != 'a':
            t, u, v = before[i], act[i], after[i]
            w = str({'A':1, 'B':2}[h['opportunity']])
            for r in (t,u,v):
                assert (r['match'],r['window'],r['actor'],r['slot']) == (h['match'],w,'U','1')
            assert (t['travel'],t['path']) == ('42','open')
            assert u['order_covered'] == ('gap' if i=='g' else 'full')
            def rel(value):
                return (int(value)-int(t['deadline']))*1000 if value else None
            items[i] = (max(rel(t['receipt']),rel(t['free'])), u['route'],
                        rel(u['start']), rel(v['arrival']))
        ready, route, start, end = items[i]
        assert ready == int(h['ready_rel_s'])*1000
        assert end == (1000*int(h['arrive_rel_s']) if h['arrive_rel_s'] else None)
        label = ('unknown' if start is None else 'yes' if
                 route == 'outer' and ready <= start <= -42000 else 'no')
        assert label == h['adopt']
    assert list(names.values()) == ['FG-01/A','FG-02/A','FG-02/B','FG-03/A','FG-04/A','FG-05/A','FG-06/A']
    return items, names


def known(labels):
    return ''.join(k for k,v in labels.items() if v is not None)


def counts(labels):
    return sum(x is True for x in labels.values()), sum(x is not None for x in labels.values())


def stats(items, plus_a=0, omit='', incomplete=False):
    """只改 a 的资格、只缺 a 全扫或单撤 f 的三个分离试验。"""
    included = {k:r for k,r in items.items()
                if k != omit and r[0] <= -42000 - (plus_a if k == 'a' else 0)}
    labels, ends = {}, {}
    for k,(ready, route, start, end) in included.items():
        last = -42000 - (plus_a if k == 'a' else 0)
        labels[k] = (None if start is None or (k=='a' and incomplete) else
                     route=='outer' and ready<=start<=last)
        ends[k] = None if end is None else end<=0

    games = {k:v for k,v in labels.items() if k not in 'bc'}
    assert labels['b'] and labels['c']
    games['b'] = True
    def rate(arm):
        a,b = counts({k:ends[k] for k,v in labels.items() if v is arm})
        return Q(a,b)
    return ''.join(included), counts(labels), counts(games), counts(ends), rate(True)-rate(False)


def compare():
    items,names = seven()
    full = ('abcdefg', (4,6), (3,5), (3,6), Q(1,6))
    assert stats(items) == stats(items,5999) == stats(items,6000) == full
    assert stats(items,6001) == ('bcdefg',(4,5),(3,4),(3,5),Q(-1,3))
    assert stats(items,omit='f') == ('abcdeg',(4,5),(3,4),(2,5),Q(2,3))
    assert stats(items,incomplete=True) == ('abcdefg',(4,5),(3,4),(3,6),Q(-1,3))
    api = runpy.run_path(str(D/'12-wiki-data/12E.py'))['rejudge']
    def request(plus, picks='', held=''):
        return api(plus, exact={names[k]:items[k][2] for k in picks},
                   revoked=[names[k] for k in held])
    def members(row):
        return ''.join(k for k,n in names.items() if n in row['choices'])
    for subset,n,y in (('', 'f',0), ('b','bf',0), ('d','df',0), ('bde','bdef',1)):
        r = request(6001,subset)
        assert members(r['frozen']) == 'bdef' and r['frozen']['adopt'] == [3,4]
        assert members(r['revised']) == n and r['revised']['adopt'] == [y,len(n)]
        assert r['revised']['occurrence'] == [y,len(n)]
    b, d = (request(6001,k)['revised'] for k in 'bd')
    def diff(p,q):
        return ''.join(k for k,n in names.items() if p['dependencies'][n]!=q['dependencies'][n])
    assert diff(b,d) == 'bd'
    cleared = request(6001,'bd','b')
    assert members(cleared['revised']) == 'df' and diff(cleared['revised'],d)=='b'
    evidence = cleared['rows'][names['b']]['reads']['supplement']
    assert evidence['role']=='权限' and evidence['point_ms'] is None

    grid = (0,1,4000,4001,5000,5001,6000,6001,7000,7001,8000,8001,13000,13001,18000,18001)
    checks = 0
    for count in range(5):
        for picks in combinations('bcde', count):
            for plus in grid:
                answer = request(plus,picks)
                live = {k:r for k,r in items.items() if r[0]+42000+plus <= 0}
                for axis in ('frozen','revised'):
                    truth = {}
                    for k,(_,route,start,_) in live.items():
                        if k in 'af':
                            truth[k] = False
                        elif start is None:
                            truth[k] = None
                        elif axis=='frozen' or plus==0:
                            truth[k] = True
                        elif k in picks:
                            truth[k] = start+42000+plus<=0
                        else:
                            truth[k] = None
                    out = answer[axis]
                    assert out['choices']==sorted(names[k] for k in known(truth))
                    assert out['selected']==sorted(names[k] for k,v in truth.items() if v)
                    assert out['unknown']==sorted(names[k] for k,v in truth.items() if v is None)
                    assert out['adopt']==list(counts(truth))
                    groups = {}
                    for k,v in truth.items():
                        groups.setdefault(names[k].split('/')[0],[]).append(v)
                    status = {t: True if True in vv else None if None in vv else False
                              for t,vv in groups.items()}
                    assert out['occurrence']==list(counts(status))
                    assert out['known']==sorted(k for k,v in status.items() if v is not None)
                    assert out['present']==sorted(k for k,v in status.items() if v)
                    assert out['unknown_games']==sorted(k for k,v in status.items() if v is None)
                    checks += 1
    print('移除 a、移除 f、缺扫描',stats(items,6001),stats(items,omit='f'),stats(items,incomplete=True))
    print('缩窗重判 bf / df，撤 b 仍 df，独立核窗局',checks,'个口径')


def challenge():
    """固定 A、B 原件身份。先判本人收到且命令有序，再交核已冻结的两份终点。"""
    def first(owner, receipts, full, orders):
        available = [at for who,at in receipts if who==owner]
        hits = [t for t in available if 100000<=t<104000]
        next_hits = [t for t in available if 104000<=t<108000]
        if not hits:
            return ('窗内无收报' if full else '待核',tuple(next_hits))
        if orders is None:
            return ('待核',tuple(next_hits))
        turn,outer = orders
        return ('候选' if (min(hits),0)<=turn<outer and outer[0]<=105000 else '前缀不合',tuple(next_hits))
    right = ((105000,1),(105000,2))
    events = [('U',104000)]
    assert first('U',[],True,right)==('窗内无收报',())
    assert first('U',events,True,right)==('窗内无收报',(104000,))
    additions = [('U',102000)]+events
    assert first('U',additions,True,right)==('候选',(104000,))
    assert first('V',additions,False,right)==('待核',())
    assert first('U',additions,True,((105000,3),(105000,4)))[0]=='候选'
    assert first('U',additions,True,right[::-1])[0]=='前缀不合'
    assert first('U',additions,True,(right[0],(105001,1)))[0]=='前缀不合'
    assert first('U',additions,True,None)[0]=='待核'
    def trial(votes, merged=False, order=None):
        # 题设已核两前缀同义、同钟精确无误差。只给两张记录，裁定如有效仅可采 B。
        # 固定发令在 105000，两张回执没有同刻先后证明。None 是已登记而缺测。
        valid = [at if type(at) is int and at>105000 else None for _,at in votes]
        if not merged:
            return tuple(None if at is None else at<=150000 for at in valid)
        usable = set(valid)-{None}
        if not usable:
            return (None,)
        if len(usable)==1:
            return (next(iter(usable))<=150000,)
        if order==('A','B',votes):
            return (votes[1][1]<=150000,)
        return (None,)

    votes = (('A',147000),('B',151000))
    decision = ('A','B',votes)
    assert trial(votes)==(True,False)
    assert trial((votes[0],('B',150000)))==(True,True)
    assert trial(votes,True)==(None,)
    assert trial(votes,True,decision)==(False,)
    assert trial((('A',147001),votes[1]),True,decision)==(None,)
    for at in (None,99999,104999,105000):
        pair = (votes[0],('B',at))
        assert trial(pair)==(True,None)
        assert trial(pair,True,decision)==(True,)
        assert trial((('A',None),pair[1]),True,decision)==(None,)
    assert trial((votes[0],('B',105001)))==(True,True)
    print('查空、端点、观察者、前缀、两根、合根、裁定及失效均符合预期')


def teaching():
    # a 重复展示，题面与分组不变。g 无答，缺项题不计完成。
    need = dict(a='12', b='1', c='12', d='1', e='1', f='1', g='1')
    groups = {'操作':'abf','协同':'cd','知识':'eg'}
    def score(approved):
        complete = ''.join(k for k in need if set(need[k])<=set(approved.get(k,'')))
        rates = {g:Q(len(set(complete)&set(keys)),len(keys)) for g,keys in groups.items()}
        return complete, tuple(g for g in rates if rates[g] == min(rates.values()))
    original = dict(a='12',b='1',c='1',e='1')
    second = dict(original,c='12')
    last = dict(second,a='1')
    assert score(original)==('abe',('协同',))
    assert score(second)==('abce',('协同','知识'))
    assert score(last)==('bce',('操作',))
    assert score(dict(last,a='12'))==score(second)
    def judge(outcome, practice, recovery):
        old = ('U' if 'U' in (outcome,practice,recovery) else
               'F' if 'F' in (outcome,practice,recovery) else 'S')
        new = ('F' if 'F' in (practice,recovery) else
               'U' if 'U' in (practice,recovery) else 'S')
        return old,new
    assert judge('S','U','F')==('U','F')
    assert judge('S','U','S')==('U','U')
    assert judge('F','S','S')==('F','S')
    # 加到候选须有题版与冻结的机会，撤去根据后不可宣称陌生。
    def eligible(revision=True, allowed=True, opportunity=True, fresh=True, hint=False):
        if not allowed:
            return '不可用'
        if not revision:
            return '缺题版'
        if not opportunity:
            return '无机会'
        if hint or fresh is False:
            return '仅练习'
        return '可按题规查分项' if fresh is True else '待核'
    assert eligible(False,False)=='不可用'
    assert eligible(False)=='缺题版' and eligible(opportunity=False)=='无机会'
    assert eligible(hint=True)==eligible(fresh=False)=='仅练习'
    assert eligible(fresh=None)=='待核' and eligible()=='可按题规查分项'
    print('覆盖成员 abe → abce → bce，旧三项与新两项不混用')


def prefix():
    """同一组事前证据。核获准字段的上界，不向读者转发内部原件。"""
    replay=runpy.run_path(str(D/'09-ai-review/09C-replay.py'))
    doc=replay['doc']
    fields={k:v for response in doc['responses'] for k,v in response['cells'].items()}
    fields['scan']=replay['scan'](doc['search'])
    assert fields['seen']==1510000
    msg,=fields['msg']
    assert (msg['delivered_ms'],msg['riders'],msg['direction'])==(1512000,3,'F')
    project=replay['project']
    right='observed-prefix'
    observe='audit-seen'
    permitted={'plan','route','open','cost','free','msg','cue','bound','slack'}
    base=project(1,{'epoch':1,'rights':[right]},fields)
    assert set(base['cells'])==permitted
    names=list(doc['field_rights'])
    total=0
    for n in range(len(names)+1):
        for group in combinations(names,n):
            auth={'epoch':1,'rights':list(group)}
            assert project(2,auth,fields)=={'status':'RESTRICTED'}
            original=project(1,auth,fields)
            for alt in [1509999,1510001,1511999,None]:
                # 只测隐藏列是否可影响已给出的固定投影。未模拟事实勘误后的业务重算。
                out=project(1,auth,dict(fields,seen=alt))
                cells=out.get('cells',{})
                assert ('seen' in cells)==(observe in group)
                if observe in group:
                    assert cells['seen']==alt
                else:
                    assert out==original
                assert set(cells)&permitted==(permitted if right in group else set())
                if right in group:
                    assert {key:cells[key] for key in permitted}==base['cells']
                total+=1
    assert total==512
    # W/F1/time/1 只消费本人送达、可调、计划和路线。单独计算这一问的时限。
    def margin(delivered):
        last=fields['plan']['arrive_by_ms']-max(fields['route'])
        return last,None if delivered is None else last-max(delivered,1512000)
    assert margin(msg['delivered_ms'])==(1518000,6000)
    assert margin(None)==(1518000,None)
    print('事前九栏，128 组权限、512 次改观察值、128 次旧代拒收。撤送达后只留最迟界。')


def arrival():
    """核 FG-01 的一项已授权复盘事实。课堂断言只针对两处冻结句，不解析任意自然语言。"""
    source = (K.parents[2] / 'docs/architecture/ai-review/evidence.md').read_text(encoding='utf-8')
    assert '西坡 W、渡口 F、南外路 S、东门 G、内侧 I' in source
    assert '西坡四骑整队最晚 26:00 到东门交接，允许等时' in source
    assert '玩家二控制 F，近路有实际阻断' in source
    assert '四骑 26:22 到 G 内侧' in source
    claim, = [r for r in load_rows(D / '09-ai-review/09F-claims.csv') if r['claim']=='F411.1']
    assert (claim['subject'], claim['support'], claim['segment']) == (
        'A', 'E08.arrive', '四骑于 26:22 抵达东门内侧，')
    def read_ms(clock):
        m,s = map(int,clock.split(':'))
        return (60*m+s)*1000
    deadline = '26:00'
    actual = '26:22'
    lag = read_ms(actual)-read_ms(deadline)
    assert lag == 22000
    dest = '东门内侧'
    sentences = (
        f'复盘时，玩家一的西坡四骑于 {actual} 实到{dest}，比 {deadline} 的交接期限晚 {lag//1000} 秒。',
        f'四骑于 {actual} 抵达{dest}，晚于计划交接 {lag//1000} 秒。')
    def agrees(lines):
        return all(line.count(sentence)==1 for line,sentence in zip(lines,sentences,strict=True))
    lines = [(K / name).read_text(encoding='utf-8').splitlines()[idx-1]
             for name,idx in [('11D1.md',5),('11D2.md',11)]]
    assert agrees(lines)
    # 保持另一处不动，不能从正确摘录倒推另一处也写对了。
    for i in range(2):
        for old,new in [(dest,'渡口'),(dest,'东门外侧'),(dest,'东门'),(actual,'26:21'),('22 秒','12 秒')]:
            damaged=lines.copy()
            damaged[i]=lines[i].replace(old,new)
            assert not agrees(damaged)
    assert agrees(['在双汊渡口地图，近路受阻。'+line for line in lines])
    print('FG-01 东门内侧，晚交接 22000 毫秒。两处共十次单独篡改均拒，保留地图名。')


if __name__ == '__main__':
    prefix()
    arrival()
    challenge()
    compare()
    teaching()
