"""T090 · 离线契约题。只运行 009 的标准库验算，历史材料只解析 JSON 和正文。"""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import json
import re
import runpy
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
J = HERE.parent / '12-wiki-data'
OLD = ROOT / 'outputs/design-pilot/kpx-01'
P = OLD / '12/0002/out'
WIKI = OLD / '13/0002/out/wiki.md'
PROOF = HERE.parent / 'proof/12.json'
if not __debug__:
    raise RuntimeError('请关闭 -O，必须保留全部断言')


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


assert sha(PROOF) == 'db1e9c968b603fa530c83620bef9664640cf364a2daf071837a39a6094733789'
assert sha(WIKI) == 'fbff4510eb24d3e34a821e65c494877801ee5c2041056abd6e540ebc805c7957'
pinned = json.loads(PROOF.read_text(encoding='utf8'))['files']
for path in [*(J / ('12'+c+'.py') for c in 'ABCDEF'),
             *(ROOT/k for k in pinned if k.endswith('.json') and '/12-wiki-data/' in k),
             P/'ports.json', P/'requests.json', P/'fixture.json']:
    assert sha(path) == pinned[path.relative_to(ROOT).as_posix()], path

F = runpy.run_path(str(J/'12F.py'))
load, ref, stable = F['load'], F['ref'], F['stable']
pairs = list(F['cases']())
Q = {r['request']:r for kind,g,r,o in pairs if kind in ('success','port')}
log = {}


def record(tag, r, out):
    assert tag not in log, tag
    F['audit'](r, out)
    assert out['request'] == r['request'] and out['schema'] == 1
    log[tag] = deepcopy(dict(request=r, response=out))


def ask(tag, r, status='ok', given='', *, expected=None, f=F):
    before = stable(r)
    o, receipt = f['invoke'](r, given)
    assert stable(r) == before and o['status'] == status, (tag, o)
    if expected is not None:
        assert stable(o) == stable(expected), tag
    if 'data' in o:
        trace = f['read66'](r, o, given, receipt=receipt)
        assert trace['request'] == r and trace['inputs'] == o['scopes']
    else:
        assert o == dict(schema=1, request=r['request'], status=status)
        assert receipt is None
        trace = {}
    record(tag, r, o)
    return o, trace


def six():
    # 异常、重取的给定态属于各自独立课堂，不能塞进读者消息。
    assert len(pairs) == 54
    for kind, g, r, expected in pairs:
        ask(r['request']+'/'+kind, r, expected['status'], g, expected=expected)
    for i, op in enumerate(('wiki','diff','match','graph','review','war')):
        n = 'w'+str(i)
        r = Q[n]
        assert r['op'] == op and r['purpose'] == op
        o = log[n+'/success']['response']
        again = log['again'+str(i)+'/recover']['response']
        assert again['data'] == o['data'] and again['epoch'] == 9 and o['epoch'] == 7
        assert again['return_key'] and again['return_key'] != o['return_key']
        assert o['next'] is None
        for tag, status, g, changes in (
            ('shape','invalid_request','revoke_left',{'epoch':True}),
            ('revoked','unavailable','revoke_left',{'epoch':6}),
            ('refresh','refresh_scope','current_changed',{}),
            ('cursor','refresh_scope','',{'cursor':'unissued'}),
            ('retry','ok','',{})):
            r2 = dict(r, request=n+'-'+tag, **changes)
            value, _ = ask(n+'/'+tag, r2, status, g)
            if tag == 'retry':
                assert stable(value) == stable(dict(o, request=r2['request']))
    # 35 缺证和明示无权不同。
    for k in ('m2','m5','m6'):
        assert set(log[k+'/port']['response']['data']['derived']) == {'M'}
    assert log['m7/port']['response']['status'] == 'unavailable'
    assert 'input' in log['m3/port']['response']['data']['derived']
    assert log['m4/port']['response']['data'] == log['w2/success']['response']['data']
    print('六端 24 + 30 组全消息、同次回查、六端结构/拒绝/刷新/重试')


def examples():
    rows = load(J/'12F-cases.json')
    catalog = load(J/'12F-window.json')['teaching']['case-rule']
    assert len(rows) == 11
    traces = {}
    for row in rows:
        r, g, expected = row['request'], row['given'], row['expect']
        _, traces[r['request']] = ask(r['request'], r, expected['status'], g, expected=expected)
    assert [r['expect']['status'] for r in rows] == (
        ['ok']*4 + ['unavailable']*2 + ['ok']*4 + ['refresh_scope'])
    assert log['w0/success']['response']['data']['cases'] == []
    for offset in (0,6):
        find, opened, jump, back = rows[offset:offset+4]
        start = opened['request']
        o, j, b = [x['expect'] for x in (opened, jump, back)]
        assert find['expect']['data']['facts']['candidates'] == [start['ref']] == [catalog['rule']]
        assert o['data']['cases'] == [jump['request']['ref']] == [catalog['case']]
        assert jump['request']['query']['origin'] == o['return_key'] == j['return_key'] == back['request']['query']['key']
        facts = j['data']['facts']
        side, = j['scopes']
        assert all(side[k] == catalog[k] for k in ('generation','perspective','track','source',
                                                   'subject','at_ms','cutoff_ms','map','build'))
        assert side['match_id'] == catalog['match'] and side['data'] == catalog['book']
        assert facts['window'] == catalog['association'] == 'FG-01/A'
        assert facts['generation'] == 2 and facts['ready_ms'] == 1512000
        assert b['data'] == o['data'] and b['position'] == start['return_to']
        assert b['position'] == dict(module='wiki',ref=catalog['rule'],query='外圈',filters={'type':None},
                                     sort='code,ref',last=None,field='duration',scroll=13)
        for item in (jump,back):
            assert traces[item['request']['request']]['original'] == start
    assert rows[1]['expect']['return_key'] != rows[7]['expect']['return_key']
    q = rows[2]['request']
    ask('wrong-case',dict(q,query=dict(q['query'],association='FG-02/A')), 'unavailable','example_enabled')
    print('AC004 四步 × 2、撤权两处、旧回位与错窗')


def travel():
    c = dict(scenario_mode='hypothetical', actor=ref('UnitType','courier'),target=ref('Map','drill'),
             at_ms=1512000, state=dict(route='outer', terrain=ref('TerrainType','road'), clear=True,
                                       party=4,same_speed=True))
    return dict(Q['h1'], request='travel1', ref=ref('GameRule','outer1'),return_to=None,
                query=dict(mode='evaluate',field='route.travel_ms',context=c))


def registered():
    old = WIKI.read_text(encoding='utf8').split('### 原始查阅与补充谱系验例')[1]
    original = json.loads(re.search(r'```json\n(.*?)\n```', old, re.S)[1],object_pairs_hook=F['unique'])
    assert stable(original) == stable([Q[k] for k in ('s1','s2','d7')])
    hits = log['s1/port']['response']['data']['facts']['candidates']
    assert hits == [ref('Technology','t1'),ref('UnitType','u2')]
    assert log['s2/port']['response']['data']['facts']['candidates'] == hits[:1]
    for member, name in zip(hits,('斥候','先遣'),strict=True):
        q = dict(Q['s1'],request='entry-'+member['id'],ref=member,
                 query=dict(mode='entry',term='斥候',type=member['kind'],field='definition',examples=False))
        o, _ = ask(q['request'],q)
        assert o['data']['facts']['code'] == member['id'] and o['data']['facts']['name'] == name
        assert set(o['data']) == {'facts'}
        ask('wrong-'+q['request'],dict(q,ref=dict(member,revision=999)),'unavailable')
    empty = dict(Q['s1'],request='empty',query=dict(Q['s1']['query'],term='无此义项'))
    assert ask('empty',empty)[0]['data']['facts']['candidates'] == []
    ask('no-build',Q['s1'],'build_required','build_missing')
    x = travel()
    x['query']['context']['state']['clear'] = False
    ask('blocked',x,'inapplicable')
    x['query']['context']['state']['clear'] = None
    ask('unknown',x,'unverified')
    three = travel()
    three['query']['context']['state']['party'] = 3
    ask('three-in-context',three,'inapplicable')
    ask('bad-entry',dict(Q['w0'],query=dict(Q['w0']['query'],field='route.travel_ms')),'invalid_request')
    ask('bad-evaluate',dict(x,query=dict(x['query'],term='外路')),'invalid_request')
    resume = load(J/'resume.json')
    for q in (Q['h1'],Q['t1'],resume['request'],F['lesson']('B')['comparison_request'](),travel()):
        field = q['query']['field']
        ok, _ = ask(field, q)
        assert 'hypothesis' in ok['data']
        ask(field+'-G2',dict(q,scopes=Q['s1']['scopes']),'unavailable')
    print('AC074 旧三请求、两个定义、空查补版、五求值逐一换 G2')


def mixed():
    # 跟随 12F.mixed_test 的手法。只置换新建解释实例内 A.read 的课堂输入。
    f = runpy.run_path(str(J/'12F.py'))
    env = f['lesson']('A')['origin'].__globals__
    old = env['read']
    base = old(P/'fixture.json')
    env['read'] = lambda p: deepcopy(fixture) if p.name == 'fixture.json' else old(p)
    party = dict(field='G1.outer.rules.party', status='conflict', gaps=['/rules/party'])
    speed = dict(field='G1.outer.rules.speed_u_per_s', status='unverified', gaps=['/rules/speed_u_per_s'])
    for label, size, has_speed, status, gap, items in (
        ('both',3,False,'conflict',['rules.party','rules.speed_u_per_s'],[party,speed]),
        ('speed-only',3,True,'conflict','rules',[party]),
        ('party-only',4,False,'unverified','speed',[speed]),
        ('restored',4,True,'ok',None,[])):
        fixture = deepcopy(base)
        fixture['rules']['party'] = size
        if not has_speed:
            del fixture['rules']['speed_u_per_s']
        for r, slot in ((Q['w0'],'derived'),(travel(),'hypothesis')):
            tag = label+'-'+r['request']
            o, trace = ask(tag, r, status, f=f)
            d = o['data']
            if items:
                assert 'derived' not in d and 'hypothesis' not in d
                assert d['gap'] == gap and d['items'] == items
                assert {i['source'] for i in trace['layout_scan']['issues']} == {i['gaps'][0] for i in items}
                if slot == 'derived':
                    assert d['facts'] == dict(distance=F['quantity'](84,'illustrative_distance'))
                    assert [p['ref']['id'] for p in o['proof']] == ['layout1']
                else:
                    assert set(d) == {'items','gap'} and o['proof'] == []
            else:
                assert d[slot]['duration'] == F['quantity'](42000)
            ask(tag+'-denied',r,'unavailable','revoke_left',f=f)
    # 同值换件不能复用原案例。原角色仍有权，则仅提示刷新。
    fixture = deepcopy(base)
    fixture['rules']['speed_u_per_s'] = 3
    fixture['layouts']['G1']['outer_u'] = 126
    archive = load(J/'12F-cases.json')
    changed, _ = ask('same-duration',archive[1]['request'],'ok','example_enabled',f=f)
    assert changed['data']['derived']['duration']['value'] == 42000
    assert changed['data']['facts']['distance']['value'] == 126
    assert changed['data']['cases'] == []
    for i in (2,3):
        ask('same-duration-'+str(i),archive[i]['request'],'refresh_scope','example_enabled',f=f)
    assert old(P/'fixture.json') == base
    print('AC075 四种独立原件 × 查条与假设 × 可读与撤权')


def cross_read():
    """核对同题输入与证据边界。12F 的 lead 无连接 a9 的授权。"""
    timing = HERE.parent/'11-knowledge/timing.py'
    vectors = HERE.parent/'09-ai-review/09C-vectors.json'
    assert sha(timing) == '3e41736ede3884c62f8be9b76748d6f018e6cd305140b1d76439f7861dadf8c1'
    assert sha(vectors) == '58cb198f24911b21d2b177f93da4564d44a53e3d3e817a59885ddcd2349aae45'
    k = runpy.run_path(str(timing))
    assert k['EDITION'] == '009/11/T078/timing@6'
    c = {r['id']:r for r in load(vectors)['responses']}
    first = c['C1']['cells']
    duration = log['w0/success']['response']['data']['derived']['duration']['value']
    assert first['route'] == [duration,duration] == [42000,42000]
    args = dict(received=first['msg'][0]['delivered_ms'],released=first['free']['release_ms'],
                travel=first['route'][0],goal=first['plan']['arrive_by_ms'],clear=first['open'],
                allow_equal=first['plan']['inclusive'],as_of=1512000)
    actual = k['time_check'](**args)
    assert actual == dict(latest=1518000,slack=6000,eligible=True)
    assert k['time_check'](**dict(args,received=None)) == dict(latest=1518000,slack=None,eligible=None)
    earlier = log['w4/success']['response']
    assert earlier['data']['derived'] == dict(latest_ms=actual['latest'],margin=F['quantity'](actual['slack']))
    # 事后原件仅用作反验。不能由 42 秒判定地点、途经点或原时限的可见域。
    arrival = c['C3']['proofs']['proof-arrival']
    assert arrival['target'] == first['plan']['target'] == 'G/inside'
    assert arrival['locator'] == 'E08/arrival'
    assert arrival['at_ms'] - c['C2']['cells']['start'] == duration
    assert arrival['units'] == first['free']['units'] == ['a9','a10','a11','a12']
    assert arrival['task_root'] == c['C2']['cells']['move']['task_root'] == 'FG-01/A/1'
    assert Q['w2']['ref']['id'] == 'lead' and 'lead' not in arrival['units']
    for n in ('w0/success','w2/success','w4/success','w5/success','case-first'):
        wire = stable(log[n]['response'])
        for item in (arrival['locator'],arrival['target'],arrival['at_ms'],first['seen']):
            assert str(item) not in wire, (n,item)
    print('F1 规则值与独立时限入口复算，原观察和实到未混入五份读口回复')


def comparison():
    e = F['lesson']('E')
    v = e['snapshot']()
    t = e['project'](v)
    assert t['team']['G2.outer'] == dict(duration_ms=50000, latest_ms=1510000,
                                        eligible=False, margin_ms=-2000)
    assert t['contrast'] == dict(delta_u=16, delta_ms=8000, swapped_ms=50000)
    assert t['uses']['delta_ms'] == ['G1.outer','G2.outer','pair']
    assert t['uses']['swapped_ms'] == ['G1.outer','G2.outer.distance','pair']
    for k, other in [('G1.outer','G2.outer'),('G2.outer','G1.outer')]:
        stopped = e['project'](e['deny'](v,['M.'+k],8))
        assert stopped['contrast'] == {} and k not in stopped['team']
        assert stopped['team'][other] == t['team'][other]
    assert e['project'](e['snapshot'](epoch=9)) == t
    r = Q['w5']
    replacement = dict(field='bundle', **{'from':r['scopes'][0]['data'], 'to':r['scopes'][1]['data']})
    bundle = dict(r, request='bundle',query=dict(r['query'],mode='ruleset',replace=[replacement]))
    for key, q, duration, margin in [('distance',r,50000,-2000), ('bundle',bundle,25000,23000)]:
        out, _ = ask(key,q,'ok','double_right_speed')
        h = out['data']['hypothesis']
        assert h['duration']['value'] == duration and h['margin']['value'] == margin
        assert ('speed2' in {x['ref']['id'] for x in out['proof']}) == (key=='bundle')
    print('AC038、046 独立两端耗时、撤一侧与复取、换距与换包')


def base_search():
    """S02 来处只查底页的读口。复用 12F 同次取证与绑定，不从 K01 借构建。"""
    start = Q['s1']
    assert start['query'] == dict(mode='search',term='斥候',type=None,examples=False)
    assert start['scopes'] == [F['scope'](2)] and start['return_to'] is None and start['ref'] is None
    assert start['language'] == 'zh-CN' and start['page_size'] == 10
    assert start['cursor'] is None and start['sort'] == 'code,ref'

    def read(r, given, status):
        o, receipt = F['invoke'](r,given)
        assert o['status'] == status, (r['request'],o)
        record(r['request'],r,o)
        if receipt is None:
            assert set(o) == {'schema','request','status'}
            return None,None
        assert o['return_key'] is None
        view = F['position66'](r,o,given,receipt=receipt)
        assert view['scopes'] == r['scopes'] and view['epoch'] == r['epoch']
        return view,o['data']['facts']['candidates']

    old, hits = read(dict(start,request='base-search'),'rename_G2','choose_identity')
    assert hits == [ref('Technology','t1'),ref('UnitType','u2')]
    saved = F['frozen'](start,'W',old)
    for tag, given, status, result, same_place in (
        ('back','','choose_identity',hits,True),
        ('close','','choose_identity',hits,True),
        ('proof-change','name_no_name','choose_identity',hits,False),
        ('no-alias','alias_revoked','ok',hits[:1],False),
        ('no-tech','hidden_tech','ok',hits[1:],False),
        ('changed','current_changed','refresh_scope',None,False),
        ('lost','revoke_left','unavailable',None,False)):
        q = dict(start,request='base-'+tag)
        view, candidates = read(q,given,status)
        assert candidates == result
        state = F['reopen'](saved,q,'W',view,given)
        expected = 'unavailable' if status == 'unavailable' else 'refresh_scope'
        assert state == (dict(status='ok',return_to=None) if same_place else dict(status=expected))

    assert F['reopen'](saved,start,'other',old)['status'] == 'unavailable'
    # 仅改为限科技，虽与撤别名后的命中相同，却是另一检索。
    subset = dict(Q['s2'],request='base-other-filter')
    view, candidates = read(subset,'','ok')
    assert candidates == hits[:1] and F['reopen'](saved,subset,'W',view)['status'] == 'refresh_scope'
    new = dict(start,request='base-new',reader='session-B',epoch=9)
    view, candidates = read(new,F['RECOVER'],'choose_identity')
    assert candidates == hits
    assert F['reopen'](saved,new,'W',view,F['RECOVER'])['status'] == 'refresh_scope'
    fresh = F['frozen'](new,'W',view)
    assert F['reopen'](fresh,new,'W',view,F['RECOVER']) == dict(status='ok',return_to=None)
    print('W01 原检索复取，换证同候选、失权、改筛选、重授后旧定位均不得复用')


def pages():
    g = dict(Q['w3'],page_size=1,request='requires')
    first,_ = ask('requires',g)
    assert first['next'] and set(first['data']['facts']) == {'current','requires'}
    second,_ = ask('counter',dict(g,request='counter',cursor=first['next']))
    assert not second['next'] and set(second['data']['facts']) == {'current','counter'}
    assert first['data']['facts']['current'] == second['data']['facts']['current']
    ask('counter-revoked',dict(g,cursor=first['next']),'unavailable','revoke_left')
    for key, path, status in [('d7','changes','ok'), ('s1','candidates','choose_identity')]:
        source = Q[key]
        full = log[key+'/port']['response']['data']['facts'][path]
        query = dict(source,page_size=1)
        for pos, expected in enumerate(full):
            name = key+'-page-'+str(pos+1)
            query['request'] = name
            out, _ = ask(name,query,status)
            assert out['data']['facts'][path] == [expected]
            if key == 'd7':
                p, = [p for p in out['proof'] if p['ref']['id'].startswith('pair-')]
                assert p['ref']['id'] == 'pair-d7-'+str(pos)
                assert p['supports'] == ['/data/facts/changes/0/change']
            query['cursor'] = out['next']
            assert bool(query['cursor']) == (pos+1 < len(full))
            if pos == 0:
                ask(key+'-resize', dict(query,page_size=2),'refresh_scope')
                ask(key+'-expired',query,'unavailable','revoke_left')
    d7 = Q['d7']
    no_focus = deepcopy(d7)
    del no_focus['query']['focus']
    ask('missing-focus',no_focus,'invalid_request','revoke_right')
    ask('right-revoked',d7,'unavailable','revoke_right')
    ask('foreign-b2',with_focus(d7,'b2'),'unavailable')
    h = deepcopy(d7)
    h['scopes'][1]['read_mode'] = 'historical'
    assert ask('history',h,'historical')[0]['historical'] is True
    ask('history-revoked',h,'unavailable','history_denied')
    # 绑定原义，丢失旧称或换页后不可套用原位。
    r = F['name_entry']()
    def view(g):
        o, key = F['invoke'](r,g)
        return F['position66'](r,o,g,receipt=key)
    original = view('')
    binding = F['frozen'](r,'W',original)
    for space, taken, g, status in [('W',original,'','ok'), ('B',original,'','unavailable'),
                                  ('W',view('name_no_name'),'name_no_name','refresh_scope'),
                                  ('W',original,'revoke_left','unavailable')]:
        out = F['reopen'](binding,r,space,taken,g)
        assert out['status'] == status and (out.get('return_to') == r['return_to']) == (status=='ok')
    print('AC074 原目录三页与检索两页、证据号、换范围、回位、历史读取')


def with_focus(q, member, side=1):
    return dict(q,query=dict(q['query'],focus=dict(side=side,member=ref('UnitType',member))))


# 独立谱系演练的两册原件和批准的 06 边。标题 a 在左右相同，实体身份仍不同。
def material():
    titles = dict(a='甲',a2='甲',b='乙',b1='乙陆',b2='乙海',c='丙',d='丁',cd='丙丁')
    life = dict(a=40,a2=42,b=50,b1=30,b2=22,c=12,d=16,cd=25)
    edges = [['a','a2','all'], ['b','b1','land'], ['b','b2','sea'],
             ['c','cd','land'], ['d','cd','sea']]
    domains = dict(a=['all'],a2=['all'],b=['land','sea'],b1=['land'],b2=['sea'],
                   c=['land'],d=['sea'],cd=['land','sea'])
    ids = [['a','b','c','d'],['a2','b1','b2','cd']]
    groups = {'A':edges[:1], 'B':edges[1:3], 'C':edges[3:]}
    return dict(released=ids,expected=deepcopy(ids),auditedNoPeer=[[],[]],edges=edges,groups=groups,
                domains=domains,titles=titles,titleProof=[['a','a2','甲','甲']],hp=life)


def catalog_request(facts):
    q = deepcopy(Q['d7'])
    for i, label in enumerate('LR'):
        name = 'pedigree-'
        side = q['scopes'][i]
        side.update(build=ref('GameBuild',name+label),ruleset=ref('Ruleset',name+'rules-'+label),
                    data=ref('Recording',name+'book-'+label),event=ref('Release',name+'pub-'+label),
                    source=ref('Recording',name+'source-'+label))
        for field, value in [('config',side['ruleset']),('source',dict(facts,side=label))]:
            side[field+'_sha256'] = sha256(stable(value).encode()).hexdigest()
    q.update(request='lineage',reader='pedigree-editor',epoch=11,page_size=1,
             ref=q['scopes'][0]['data'])
    q['query']['right'] = q['scopes'][1]['data']
    return q


def lineage():
    facts = material()
    base = catalog_request(facts)
    diff = F['lesson']('A')['diff']
    valid_page, take = F['_name_pages']()
    # 单题投影，故意不拓展 12F 原有的 d7 白名单，也不借用它的证据。
    def issue(r, grants):
        try:
            F['shape'](r,False)
            if r['op'] != 'diff' or r['query']['mode'] != 'catalog' or r['return_to'] is not None:
                return F['malformed'](r)
        except (KeyError,ValueError,TypeError,IndexError):
            return F['malformed'](r)
        a = F['Answer'](r)
        if (any(x is not True for x in grants) or len(grants) != 2 or r['ref'] != base['ref']
                or r['query']['right'] != base['query']['right'] or r['purpose'] != 'diff'
                or r['reader'] != base['reader']
                or any(x['source'] != y['source'] for x,y in zip(r['scopes'],base['scopes']))):
            return a.finish('unavailable')
        focus = r['query']['focus']
        if focus and (focus['member']['revision'] != 1 or
                      focus['member']['id'] not in facts['released'][focus['side']]):
            return a.finish('unavailable')
        if (r['epoch'] != base['epoch'] or r['scopes'] != base['scopes']
                or r['language'] != base['language'] or (r['cursor'] and not valid_page(r))):
            return a.finish('refresh_scope')
        status, data = diff(facts,focus)
        assert status == 'ok'  # 仅此完整双册，残件另做 12A 反算。
        rows = take(a,data['facts']['changes'],{},facts)
        if rows is None:
            return a.finish('refresh_scope')
        data['facts']['changes'] = rows
        for i, label in enumerate(('left','right')):
            targets = []
            for j, row in enumerate(rows):
                root = f'facts/changes/{j}/'
                targets += [root+'change'] + [root+label+'/'+str(k) for k in range(len(row[label]))]
            a.add(f'directory{i}-pedigree',*targets)
            a.proofs[-1]['locator'] = '/released/'+str(i)
        for j,row in enumerate(rows):
            group = row['left'][0]['id'].upper()
            a.add('pedigree-'+group, f'facts/changes/{j}/change')
            a.proofs[-1]['locator'] = '/groups/'+group
        return a.finish(status,data)

    def test(name, r, status='ok', grants=(True,True)):
        q = dict(r,request=name)
        out = issue(q,grants)
        record(name,q,out)
        assert out['status'] == status, (name,out)
        if status != 'ok':
            assert out == dict(schema=1,request=name,status=status)
        else:
            for p in out['proof']:
                assert F['deref'](facts,p['locator'])
        return out

    cursor = None
    groups = []
    for pos, (kind, left, right) in enumerate([('continued',['a'],['a2']),
                                              ('split',['b'],['b1','b2']),('merged',['c','d'],['cd'])]):
        out = test('lineage-'+kind,dict(base,cursor=cursor))
        g, = out['data']['facts']['changes']
        assert g == dict(change=kind,left=[ref('UnitType',x) for x in left],
                         right=[ref('UnitType',x) for x in right])
        groups.append(g)
        cursor = out['next']
        assert bool(cursor) == (pos<2)
        if pos==0:
            cur = dict(base,cursor=cursor)
            test('reuse-focus',with_focus(cur,'b2'),'refresh_scope')
            test('revoked-next',cur,'unavailable',(True,False))
            test('bad-token',dict(cur,cursor='unissued'),'refresh_scope')
    target = with_focus(base,'b2')
    full = test('focus-b2',target)
    assert full['data']['facts']['changes'] == groups[1:2] and full['next'] is None
    assert full['proof'][-1]['ref'] == ref('Evidence','pedigree-B')
    assert F['deref'](facts,full['proof'][-1]['locator']) == [['b','b1','land'],['b','b2','sea']]
    assert test('focus-cd',with_focus(base,'cd'))['data']['facts']['changes'] == groups[2:3]
    wrong = deepcopy(base)
    del wrong['query']['focus']
    test('bad-focus',wrong,'invalid_request',(False,False))
    test('wrong-side',with_focus(base,'b2',0),'unavailable')
    test('bool-side',with_focus(base,'b2',True),'invalid_request')
    test('lost-left',target,'unavailable',(False,True))
    test('lost-right',target,'unavailable',(True,False))
    test('lineage-stale',dict(target,epoch=10),'refresh_scope')
    test('other-reader',dict(target,reader='session-A'),'unavailable')
    ask('other-pack',target,'unavailable')
    base.update(reader='pedigree-editor-next',epoch=12)
    test('old-query',target,'unavailable')
    assert test('new-query',with_focus(base,'b2'))['data'] == full['data']
    assert facts['hp']['a2'] - facts['hp']['a'] == 2
    assert [facts['hp'][k] for k in ('b','b1','b2','c','d','cd')] == [50,30,22,12,16,25]
    missing = material()
    missing['expected'][1].append('other')
    status, data = diff(missing)
    assert status == 'unverified' and data['gap'] == 'right_incomplete'
    assert data['facts']['changes'] == groups
    lost = material()
    del lost['edges'][0],lost['groups']['A']
    lost['titleProof'] = []
    status, data = diff(lost)
    assert status == 'unverified' and data['gap'] == 'lineage_unproven'
    assert [x['change'] for x in data['facts']['changes']] == ['unpaired','unpaired','split','merged']
    print('AC074 谱系演练独立双册三页，b2、cd 整组，缺焦点、错侧、冒用、撤权与重取')


if __name__ == '__main__':
    six()
    examples()
    registered()
    base_search()
    pages()
    lineage()
    mixed()
    cross_read()
    comparison()
    if sys.argv[1:] == ['--list']:
        print(' '.join(log))
    for key in sys.argv[1:]:
        if key == '--list':
            continue
        print(key,json.dumps(material() if key == 'material' else log[key],ensure_ascii=False,indent=2))

