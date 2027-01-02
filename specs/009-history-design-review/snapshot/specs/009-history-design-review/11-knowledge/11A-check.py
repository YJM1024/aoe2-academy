"""009 T060 · 11A 联合验算。仅离线教学夹具，不调用旧试点、鉴权或产品。"""
from collections import Counter
from copy import deepcopy
import csv
from graphlib import TopologicalSorter
import hashlib
from itertools import product
import json
from pathlib import Path
import re
import runpy

K = Path(__file__).resolve().parent
D = K.parent
ROOT = D.parents[1]
P = ROOT / 'outputs/design-pilot/kpx-01'
W = P / '11/0002/out'
R = 'ConditionalRule/R@1'
CHOICE = 'ConditionalRule/leave@1'
ALL = 'Principle/alwaysOnTime@1'


def read(path):
    return path.read_text(encoding='utf-8-sig')


def data(path):
    return json.loads(read(path))


def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def sha(b):
    return hashlib.sha256(b).hexdigest()


def basis():
    # 复核交件与同版来源。路径与摘要取自已封存的清单。
    old = data(D / 'history/sources.json')['11']['sources']
    assert len(old) == 38
    checked = dict(old)
    for stage, digest in [
        ('09', '795b8a7336d1df9b086ad39467f629f5bc2c6f3f6b9e97356618cccf3f19f114'),
        ('10', '5adc2a4e51fc88519386c396964d905f4b5f0874bdfec4b15b0c1c2de899fc95'),
        ('12', '224ca77a6f3a899fdd2d37c171d3ef31caed2bac876c12b301777a5a7d25272d'),
    ]:
        doc = data(D / f'proof/{stage}.json')
        items = sorted(doc['files'].items())
        assert doc['stage'] == stage
        assert sha(''.join(f'{h}  {p}\n' for p, h in items).encode()) == digest == doc['digest']
        for p, h in items:
            assert checked.setdefault(p, h) == h, p
    for p, h in checked.items():
        assert sha((ROOT / p).read_bytes()) == h, p
    print('上游 09、10、12 和 0002 同版文件并集', len(checked))


def check_cards(b):
    # 独立提取 44..51 卡片。路径中序号不是主张号。
    history = P / 'source/specs/003-design-pyramids/entity-coverage.md'
    assert sha(history.read_bytes()) == 'b42ba0eb5906f19d26add448fb1ab4c4e77d183009715e96d18c9c76541562cc'
    merged = read(history).splitlines()[50:53]
    assert [line.split('|')[1].strip() for line in merged] == ['41', '42', '43']
    assert '44–51' in merged[0] and 'Case' in merged[1] and '06 实体关系' in merged[2]
    text = read(P / 'source/docs/architecture/entities/06-knowledge.md')
    schema = {}
    for n in range(8):
        pt = str(44 + n)
        body = text.split(f'## {pt}　K{n}·')[1].split('<a id=')[0]
        kind = body.splitlines()[0].split()[-1]
        fields = {row.split('`')[1]: row.split('|')[3].strip()
                  for row in body.splitlines() if row.startswith('| `')}
        assert fields and kind not in schema
        schema[kind] = (pt, 'K' + str(n), fields)
    cards = b['cards']()
    assert Counter(c['level'] for c in cards.values()) == Counter(
        ['K0', 'K1', 'K2', 'K3', 'K3', 'K4', 'K5', 'K6', 'K7'])
    insufficient = 0
    for ref, c in cards.items():
        assert ref == c['ref'] and c == b['card'](ref)
        pt, level, fields = schema[ref.split('/')[0]]
        assert b['validate'](c) == c['level'] == level and c['point'] == pt
        assert set(c['attrs']) <= fields.keys()
        for name, count in fields.items():
            if count not in ('1', '1..多'):
                continue
            assert name in c['attrs']
            # 删除任一必填专属属性，均不能作为合格修订。
            bad = deepcopy(c)
            del bad['attrs'][name]
            reject(b, bad)
            insufficient += 1
    assert cards[R]['attrs']['signals'] == ['FeatureDefinition/decision.slack_ms@1']
    assert cards[CHOICE]['level'] == 'K3' and cards[ALL]['level'] == 'K4'
    bad = deepcopy(cards[R])
    bad['level'] = 'K2'  # P03.2 的尾号
    reject(b, bad)
    bad = deepcopy(cards[R])
    bad['attrs']['signals'] = ['FeatureValue/slack@1']
    reject(b, bad)
    print('层', len(schema), '卡', len(cards), '专属属性', sum(len(x[2]) for x in schema.values()),
          '逐卡缺必填拒绝', insufficient, '另拒尾号代层、值代定义')


def reject(b, c):
    try:
        b['validate'](c)
    except ValueError:
        return
    raise AssertionError(('误收', c))


def impact(a, more):
    # 从消费者逐个还原所需来源，再和作者从来源反向查的集合比对。
    sample = a['reverse']()
    kinds = {name for p in (P / 'source/docs/architecture/entities').glob('[01][0-9]-*.md')
             for name in re.findall(r'^## [A-Z0-9]+　.* · ([A-Za-z]+)$', read(p), re.M)}
    edges = sample['edges']
    for edge in edges:
        for field in ('consumer', 'input'):
            assert edge[field].split('/')[0] in kinds, edge[field]
        assert (edge['hits'] == 0) == (edge['role'] == '负查询')

    def readers(lines, roots=sample['reverse']):
        graph = {}
        for line in lines:
            graph.setdefault(line['consumer'], set()).add(line['input'])
        sources = {}
        for obj in TopologicalSorter(graph).static_order():
            inputs = graph.get(obj, set())
            sources[obj] = inputs.union(*(sources[i] for i in inputs))
        return {x: sorted(k for k, v in sources.items() if x in v) for x in roots}

    got = readers(edges)
    assert got == sample['reverse']
    output, raw, slack = 'Recording/answer@1', 'Recording/raw-time@1', 'FeatureValue/slack@1'
    receipt = 'Evidence/received@1'
    assert {output, raw, slack} <= set(got[receipt])
    assert output in got['Recording/exception-list@1'] and raw not in got['Recording/exception-list@1']
    assert got['Recording/ui07@1'] == ['Recording/browse07@1']
    assert output in got['Relation/at07@1'] and raw not in got['Relation/at07@1']
    # 人为漏记生产运行的送达读取。只验证最终答案会漏掉另一位消费者。
    broken = readers(e for e in edges if (e['input'], e['consumer']) != (receipt, 'Run/T106@1'))
    assert output in broken[receipt] and raw not in broken[receipt] and slack not in broken[receipt]
    print('依赖边', len(edges), '正反向核对来源', len(got), '删边可检出复用漏撤')

    # 母件仍可直达生产者，不能证明从规则修订出发也能撤全。
    parent, child = 'Recording/G1@1', 'Ruleset/F1-G1@1'
    producer, batch = 'Run/T106@1', 'Manifest/F1@1'
    broken = readers(e for e in edges if (e['input'], e['consumer']) != (child, producer))
    lost = {producer, slack, raw, 'Run/time@1', 'DimensionResult/time@1', output}
    assert got[parent] == broken[parent] and set(got[child]) - set(broken[child]) == lost
    # 两种变更图为假设，以下只比拓扑；不会用假边替换获准读取。
    bound = edges + [dict(consumer=batch, input=R)]
    shared = readers(bound + [dict(consumer=producer, input=batch)])
    assert set(shared[R]) - set(readers(bound)[R]) == {producer, slack, raw}

    # 撤同一对端点间的读取、更改查空范围，均不能只比闭包。
    def signature(row):
        return sha(json.dumps(row, sort_keys=True, separators=(',', ':'),
                              ensure_ascii=False, allow_nan=False).encode())

    recorded = [{k: v for k, v in e.items() if k != 'fingerprint'} for e in edges]
    assert list(map(signature, recorded)) == [e['fingerprint'] for e in edges]
    expected = Counter(map(signature, more['expected']()))
    assert Counter(map(signature, recorded)) == expected
    hidden = sum(readers(edges[:i] + edges[i+1:]) == got for i in range(len(edges)))
    assert hidden == 21
    roots = {r[key] for r in recorded for key in ('input', 'consumer')}
    reference = readers(recorded, roots)
    removed = [recorded[:i] + recorded[i+1:] for i in range(len(recorded))]
    assert sum(readers(piece, roots) == reference for piece in removed) == 11
    grant = [r for r in recorded if (r['input'], r['consumer']) !=
             ('AccessGrant/F1@3', 'Run/time@1')]
    assert len(grant) == 50 and readers(grant, roots) == reference
    assert Counter(map(signature, grant)) != expected and not more['recognized'](grant)
    print('删讲解运行直读授权，全部起点的可达集合均不变。按实读端口检出。')
    altered = deepcopy(recorded)
    [empty] = [e for e in altered if e['hits'] == 0]
    empty['selector']['cut_ms'] -= 1
    assert readers(altered) == got and Counter(map(signature, altered)) != expected
    print('删规则直读，母件不变，规则漏撤', len(lost), '共享清单新增 3。'
          '单删后反查不变', hidden, '空查退 1 ms，端点相同，读取指纹不同。')


def editing(a, b):
    doc = data(K / '11A1.json')
    assert doc == a['bundle']()
    ids = doc['identity']
    branches = ids['split']['to']
    assert len(branches) == 2 and set(branches) == {R, CHOICE}
    # 两个更正目标同层，但无法替代对方。K6 同时引用时少核一个仍不完整。
    cards = [b['card'](k) for k in branches]
    assert {b['validate'](c) for c in cards} == {'K3'}
    assert {c['subtype'] for c in cards} == {'资格', '取舍'}
    change = ids['term-change']
    assert change['previous'] == R and change['to'] == ['ConditionalRule/R@2']
    criteria = b['card']('StrategicJudgment/cover@1')['attrs']['criteria']
    assert set(criteria) == set(branches) and change['to'][0] not in criteria
    assert set(criteria) - {R} == {CHOICE}
    assert ids['merge']['after'] == {'讲解/G1': [], '练习/G1': ['B'], '推荐/G1': []}
    edits = doc['transactions']
    entries = edits['journal']
    assert [e['primary'] for e in entries] == ['P07', 'P03', None, 'P07']
    assert len({e['export'] for e in entries}) == len(entries)
    seq = 1
    for key, args, state, watermark in edits['trials']:
        if state == 'COMMIT':
            assert args['expected'] == seq
            seq += 1
        assert seq == watermark, (key, state)
    assert seq == len(entries)
    assert all(e['roles'].get(e['primary']) == '主' if e['placements']
               else e['primary'] is None and not e['roles'] for e in entries)
    print('拆分后 2 条 K3，旧 K6 仍指原版。编目有效状态', [e['primary'] for e in entries])


def bindings():
    bridge = data(D / '09-ai-review/bridge.json')
    study = data(D / '10-cross-match/10A-data.json')
    route = study['route_binding']
    alias = bridge['research_alias']
    assert bridge['actor'] == 'A' and bridge['clock'] == 'game-ms'
    assert bridge['revisions'] == ['F1', 'T1', 'V1', 'R1']
    assert bridge['question'] == bridge['task_root'] + '/S' == 'FG-01/A/1/S'
    assert route['members'] == bridge['members'] == ['a9', 'a10', 'a11', 'a12']
    assert route['task_root'] == bridge['task_root'] and route['route'] == bridge['prior']['route']
    assert route['order'] == alias['orders'] == 'm1'
    key = [bridge['match'], alias['actor'], alias['slot'], route['source'], alias['window']]
    assert key == ['FG-01', 'U', 1, 'a', 1] == study['task_windows'][alias['source']]['key']
    # 只对照练习内的映射，既不更改原局来源，也不传递许可。
    fixture = data(P / '12/0002/out/fixture.json')
    rule, prior = fixture['rules'], bridge['prior']
    assert rule['party'] == len(route['members']) and rule['endpoint'] == 'inclusive'
    assert prior['inclusive'] and prior['guaranteed'] and rule['rounding'] == 'ceil_ms'
    assert fixture['match']['build'] == bridge['build'] == 'G1'
    s = rule['speed_u_per_s']
    travel = (1000 * fixture['layouts']['G1']['outer_u'] + s - 1) // s + rule['preparation_ms']
    assert travel == prior['travel_ms'] == 42000
    return bridge, travel


def cross(a, b):
    bridge, travel = bindings()
    p = bridge['prior']
    raw_request, raw_answer = [json.loads(s) for s in re.findall(
        r'```json\s+(.*?)\s*```', read(W / 'handoff.md').split('### 合成绑定')[1], re.S)]
    edit, answer_body = [json.loads(s) for s in re.findall(
        r'~~~json\s+(.*?)\s*~~~', read(K / '11A1.md'), re.S)]
    assert edit['expected']['claim'] == R and edit['next']['primary'] == 'Category/P03@1'
    assert answer_body == raw_answer
    request = a['f1']()
    assert request == raw_request and request['request_key'] == 'W/F1/time/1'
    context = request['context']
    answer = raw_answer['answer']
    assert context['claim'] == R == answer['claim']
    assert context['view'] == bridge['research_alias']['actor']
    assert context['build'] == bridge['build'] and context['asOfGameMs'] == p['delivered_ms']
    assert context['goalGameMs'] == p['deadline_ms'] and context['allowEqual'] is True
    assert context['node'] == answer['node'] == 'Category/X03.a@1'
    assert context['fields'] == [answer['field']] == ['initial'] and context['reveal'] is False
    assert context['grantEpoch'] == 3 and answer['unit'] == 'ms' and answer['clock'] == 'game'
    dep = rows(W / 'dependencies.csv')
    used = [(r['输入'], r['角色']) for r in dep if r['消费节点'] == 'X03.a']
    assert used == [('P03.2', '必'), ('P04.1', '条'), ('P02.3', '否')]
    assert [r['消费节点'] for r in dep if r['输入'] == 'P07.3'] == ['X17.a']
    out = a['project'](request)
    assert out['state'] == 'OK' and out['claim'] == R
    assert out['primary'] == 'P07' and set(out['visible']) == {'P07.3', 'P03.2'}
    assert out['ports'] == [src for src, _ in used] and out['supports'] == answer['evidence']
    assert out['count'] == dict(claims=1, opportunities=1, placements=2, supports=4)
    assert b['validate'](b['card'](out['claim'])) == 'K3'
    assert out['latest'] == answer['latest'] == p['deadline_ms'] - travel
    assert answer['interval'] == [out['initial']] * 2
    assert out['initial'] == out['latest'] - max(p['delivered_ms'], p['release_ms']) == 6000
    # 隐去一条展示路径不替代改主，仍可从 X03.a 独立求解。
    other = a['project'](request, hidden=('P07.3',))
    assert other['visible'] == ['P03.2']
    for k in ['claim', 'ports', 'supports', 'latest', 'initial']:
        assert other[k] == out[k], k
    for losing in ('received', 'released', 'route', 'goal'):
        gone = a['project'](request, revoked=(losing,))
        assert gone['state'] == 'PARTIAL' and gone.get('initial') is None
        assert gone.get('latest') == (1518000 if losing in ('received', 'released') else None)
        assert 'Evidence/' + losing + '@1' not in gone.get('supports', [])
    # 两处撤证，独立材料只恢复其一。仅在全部实际需要项重新可取时重给同值。
    both = ('received', 'route')
    some = a['project'](request, revoked=both, alternatives=('route',))
    assert some['state'] == 'PARTIAL' and some.get('initial') is None and some['latest'] == 1518000
    new = a['project'](request, revoked=both, alternatives=both)
    assert new['state'] == 'OK' and new['initial'] == out['initial']
    assert not {'Evidence/received@1', 'Evidence/route@1'} & set(new['supports'])
    for kw in [dict(now=10), dict(revoked=('query',)), dict(revoked=('claim',))]:
        assert a['project'](request, alternatives=both, **kw) == {'state': 'UNAVAILABLE'}
    assert request == raw_request and a['project'](request) == out
    assert a['R'] == b['R'] == R and a['LEAVE'] == b['LEAVE'] == CHOICE
    assert a['ALWAYS'] == b['ALWAYS'] == ALL and a['study']()['counterexample'][ALL]['match'] == 'FG-02'
    lost_open = a['project'](request, revoked=('passage',))
    conditional = b['time_check'](clear=None)
    assert conditional['eligible'] is None and lost_open.get('eligible') is None
    assert lost_open.get('initial') is None and lost_open['conditional'] == conditional['slack'] == 6000
    assert 'Evidence/route@1' not in lost_open['supports']
    print('F1', out['ports'], out['count'], '余量', out['initial'], '撤两证后', some['state'], new['state'])
    return out


def windows(b, out):
    # 只核选择时点的时间资格。没有输入命令、实启或赛果。
    latest = out['latest']
    for name, receipt, release, assessment, expected in [
        ('F1', 1512000, 1512000, 1512000, out['initial']),
        ('双提前', 1500000, 1500000, 1512000, out['initial']),
        ('T', 1512000, 1522000, 1522000, -4000),
        ('L', 1522000, 1512000, 1522000, -4000),
        ('U', 1512000, None, 1512000, None),
        ('E', 1512000, latest, latest, 0),
        ('E+1', 1512000, latest + 1, latest + 1, -1),
        ('早查T', 1512000, 1522000, 1512000, None),
        ('早查L', 1522000, 1512000, 1512000, None),
    ]:
        v = b['time_check'](received=receipt, released=release, as_of=assessment)
        assert v['latest'] == latest and v['slack'] == expected, (name, v)
        assert v['eligible'] is (None if expected is None else expected >= 0), (name, v)
        print(name, '游戏毫秒', assessment, '初始余量', v['slack'], '时限资格', v['eligible'])
    timing = b['time_check']
    for allow, last, status in [(False, latest - 1, False), (None, None, None)]:
        v = timing(released=latest, as_of=latest, allow_equal=allow)
        assert v == dict(latest=last, slack=0, eligible=status)
    assert timing(released=1522000, received=None, as_of=1522000, allow_equal=None) == dict(
        latest=None, slack=None, eligible=False)
    assert timing(goal=1564000, released=1522000, as_of=1522000) == dict(
        latest=1522000, slack=0, eligible=None)  # 通行期限未自动延长
    bridge, travel = bindings()
    p = bridge['prior']
    proposed = bridge['scenario']['diff']['proposed_ms']
    assert proposed + travel - p['deadline_ms'] == 4000
    assert bridge['after']['arrived_ms'] - p['deadline_ms'] == 22000
    print('另题 S 假设逾期后仍畅通，预计晚 4000。原局另查实到晚 22000。')


def contrast():
    # 标签与精确实启是两份练习。先验各自来源，只做明确给定的教学对照。
    tags = rows(P / '12/0002/out/opportunities.csv')
    signals = rows(P / '10/0001/out/signals.csv')
    record = data(D / '10-cross-match/10A-data.json')
    assert record['protocol']['study'] == 'R-FERRY' and record['protocol']['rev'] == 'V1'
    assert len(tags) == 7 and len({(r['match'], r['opportunity']) for r in tags}) == 7
    assert all((r['study'], r['build']) == ('R-FERRY', 'G1') for r in tags)
    assert all(int(r['ready_rel_s']) + int(r['outer_s']) <= 0 for r in tags)
    yes = [r for r in tags if r['adopt'] == 'yes']
    known = [r for r in tags if r['adopt'] in ('yes', 'no')]
    audited = [r for r in yes if r['arrive_rel_s'] != '']
    late = [r for r in audited if int(r['arrive_rel_s']) > 0]
    assert (len(yes), len(known), len(audited), len(late)) == (4, 6, 3, 1)
    assert (len({r['match'] for r in yes}), len({r['match'] for r in known})) == (3, 5)
    [c] = late
    assert (c['match'], c['opportunity'], c['arrive_rel_s']) == ('FG-02', 'B', '3')
    [point] = [r for r in signals if r['source'] == 'c']
    key = [point['match'], point['actor'], int(point['slot']), point['source'], int(point['window'])]
    target = record['window_goals']['c']
    assert key == ['FG-02', 'U', 1, 'c', 2] == target['key'] and key in record['decisions']
    assert target['item'] == 'V02-c' and target['goal'] == 'yes'
    assert point['orders'] == 'm3' and point['route'] == 'outer'
    deadline = int(point['deadline']) * 1000
    start = int(point['start']) * 1000
    assert deadline == target['deadline_ms'] and int(point['arrival']) * 1000 - deadline == 3000
    assert int(point['travel']) == int(c['outer_s'])
    upper = -1000 * int(c['outer_s'])
    lower = 1000 * int(c['ready_rel_s'])
    assert lower == 1000 * max(int(point['receipt']), int(point['free'])) - deadline == -46000
    assert lower <= upper - 1 < start - deadline == upper == -42000
    print('原窗采用 4/6，局 3/5。四个采用窗中到场可判 3，按期 2，未知 1。')
    print('全称反例 FG-02/B。准备加 1 ms，原次按标签未定，独立实启点越界 1 ms。')


def quantified(b, more):
    # 由题的三句原义分别求值，不用反证计数或作者的命题表推导期望。
    refs = ['Principle/oneLate@1', 'Principle/allLate@1', ALL]
    cards = b['k4_cards']()
    assert set(refs) == cards.keys() and cards[ALL] == b['card'](ALL)
    [example] = re.findall(r'~~~json\s+(.*?)\s*~~~', read(K / '11A2.md'), re.S)
    assert json.loads(example) == cards[refs[0]]['attrs']['limits']
    for ref, flags in zip(refs, [(True, False), (False, True), (False, False)], strict=True):
        c = cards[ref]
        spec = b['k4_binding'](c)
        assert c['attrs']['statement_type'] == '普遍'
        assert more['expected_wire'](ref) in c['attrs']['limits']
        assert spec['outerNot'] is flags[0] and spec['innerNot'] is flags[1]
        for switched in refs:
            if switched != ref:
                reject(b, dict(c, ref=switched))
                bad = deepcopy(c)
                bad['attrs']['limits'] = cards[switched]['attrs']['limits']
                reject(b, bad)
    original = rows(P / '12/0002/out/opportunities.csv')
    keys = ('FG-02/A', 'FG-02/B', 'FG-03/A', 'FG-04/A')
    actual = [r for r in original if r['adopt'] == 'yes']
    assert tuple(r['match'] + '/' + r['opportunity'] for r in actual) == keys
    rel = tuple(r['arrive_rel_s'] for r in actual)
    assert rel == ('-5', '3', '0', '')
    points = tuple(None if t == '' else int(t) <= 0 for t in rel)
    assert list(zip(keys, [True]*4, points)) == b['k4_rows']()
    assert dict(zip(keys, points)) == more['finite']()
    yes, no, unknown = '支持', '反驳', '待定'
    roles = {True: ('限制', no, yes), False: (yes, yes, no), None: (unknown,) * 3}

    def verdicts(cases, closed):
        return [b['k4_judge'](cards[r], cases, closed=closed) for r in refs]

    tested = 0
    for times, closed in product(product((True, False, None), repeat=4), (True, False)):
        # 未知端点逐一补全。开放域只需再试一个未知新窗即可分别改变这三句的真值。
        slots = [(True, False) if x is None else (x,) for x in times]
        if not closed:
            slots.append((True, False))
        outcomes = [(any(not t for t in full), all(not t for t in full), all(full))
                    for full in product(*slots)]
        result = verdicts(list(zip(keys, [True]*4, times)), closed)
        for i, values in enumerate(zip(*outcomes)):
            target = yes if all(values) else no if not any(values) else unknown
            assert result[i]['verdict'] == target, (refs[i], times, closed, target, result)
            assert result[i]['complete'] is (closed and None not in times)
            assert result[i]['roles'] == {k: roles[t][i] for k, t in zip(keys, times)}
            tested += 1
    assert tested == 486
    print('K4 四窗开闭两域，独立穷举', tested, '个命题判别及逐窗角色。')
    base = b['k4_rows']()
    try:
        b['k4_judge'](cards[ALL], base)
    except TypeError:
        pass
    else:
        raise AssertionError('未指定开闭范围')
    approved = dict(now=6, epoch=7, claims=7, limits={r: cards[r]['attrs']['limits'] for r in refs})
    old = more['authorized'](dict(zip(keys, points)), **approved)
    assert old['verdict'] == [yes, no, no]
    assert more['authorized']({}, **(approved | dict(epoch=8, limits={}))) == {'state': 'UNAVAILABLE'}
    fresh = more['authorized'](dict(zip(keys, points)), **(approved | dict(epoch=8, claims=8)))
    assert fresh['verdict'] == old['verdict'] and old['basis'] != fresh['basis']
    due = [(k, True, True) for k in keys]
    withdrawn = [base[0], (keys[1], True, None), *base[2:]]
    second = [base[0], (keys[1], None, False), base[2], (keys[3], True, False)]
    out = [(k, False, '冲突') for k in keys]
    for name, cases, closed, expected in [
        ('原题', base, True, [yes, no, no]),
        ('仅撤 B 终点', withdrawn, True, [unknown, no, unknown]),
        ('独立复得原值', base, True, [yes, no, no]),
        ('另证均按期', due, True, [no, no, yes]),
        ('另证均按期但域开放', due, False, [unknown, no, unknown]),
        ('缺窗', due[:-1], True, [unknown, no, unknown]),
        ('资格待定', [*due[:-1], (keys[3], None, False)], True, [unknown, no, unknown]),
        ('撤 B 资格，另有 04/A 见证', second, False, [yes, no, no]),
        ('再撤 04/A 资格', [*second[:-1], (keys[3], None, False)], False, [unknown, no, unknown]),
        ('另有 B 反向终点', base + [due[1]], True, ['冲突']*3),
        ('封闭且全不合格', out, True, ['不适用']*3),
        ('尚无记录', [], True, [unknown]*3),
    ]:
        got = [v['verdict'] for v in verdicts(cases, closed)]
        assert got == expected, (name, got)
        print(name, '至少一窗未按期、全未按期、全按期', *got)
    for ref in refs:
        assert b['k4_judge'](cards[ref], base, closed=True, authorized=False) == {'state': 'UNAVAILABLE'}


def duplicate_receipts(b):
    # 固定一个已核准的题域与版本。每次替换一窗，另三窗保留原角色。
    # 每窗的 16 种单一判读分别由资格四态和终点四态构成。
    judge = b['k4_judge']
    roster = b['k4_rows']()
    cards = b['k4_cards']()
    refs = ['Principle/oneLate@1', 'Principle/allLate@1', ALL]
    yes, no, wait, stop = '支持', '反驳', '待定', '冲突'
    roles = {True: ('限制', no, yes), False: (yes, yes, no), None: (wait,)*3}
    states = (True, False, None, stop)
    bodies = list(product(states, repeat=2))
    denied = {'state': 'UNAVAILABLE'}
    count = Counter()
    for i, closed, offset in product(range(3), (True, False), range(4)):
        card = cards[refs[i]]
        key = roster[offset][0]
        rest = roster[:offset] + roster[offset+1:]
        others = {k: roles[t][i] for k, _, t in rest}
        for left, right in product(bodies, repeat=2):
            pair = [(key, *left), (key, *right)]
            rows = rest + pair
            response = judge(card, rows, closed=closed)
            assert judge(card, rows[::-1], closed=closed) == response
            assert judge(card, rows, closed=closed, authorized=False) == denied
            assert {k: response['roles'][k] for k in others} == others
            if left != right:
                # 完整回执体不一致，先停题，不得凭其他见证发布。
                count['异体'] += 1
                assert response['verdict'] == stop and not response['complete'], (rows, response)
                assert response['roles'][key] == wait
                continue
            count['同体'] += 1
            assert response == judge(card, rows[:-1], closed=closed)
            eligible, end = left
            if eligible is False:
                target = '不可比'
            elif eligible is True and end != stop:
                target = roles[end][i]
            else:
                target = wait
            assert response['roles'] == others | {key: target}
            disputed = eligible == stop or (eligible is True and end == stop)
            known = [(t,) if t is not None else (True, False) for _, _, t in rest]
            if eligible is not False:
                known.append((end,) if eligible is True and type(end) is bool else (True, False))
            if not closed:
                known.append((True, False))
            possible = {(False in w, True not in w, False not in w)[i] for w in product(*known)}
            expected = stop if disputed else yes if possible == {True} else no if possible == {False} else wait
            assert response['verdict'] == expected
            assert response['complete'] is (not disputed and all(len(s) == 1 for s in known))
    assert count == {'同体': 384, '异体': 5760}
    print('四窗逐个替换，完整判读同体 384、异体 5760，另验全表倒序和撤权。')
    # 两窗各有异体，第三次交付相同体也不能消掉冲突。确证修复另开题。
    first, last = roster[0][0], roster[-1][0]
    bad = roster + [(first, True, None), (last, False, None)] + roster
    for i, r in enumerate(refs):
        result = judge(cards[r], bad, closed=True)
        assert result['verdict'] == stop and result['roles'][first] == result['roles'][last] == wait
        assert judge(None, None, closed=None, authorized=False) == denied
        clean = judge(cards[r], roster, closed=True)
        assert clean['verdict'] == (yes, no, no)[i]


def main():
    if not __debug__:
        raise RuntimeError('请保留断言，使用 Python 3.12 -IBS')
    basis()
    one, two = (runpy.run_path(str(K / name)) for name in ['11A1.py', '11A2.py'])
    more = runpy.run_path(str(K / '11A1-more.py'))
    check_cards(two)
    editing(one, two)
    impact(one, more)
    windows(two, cross(one, two))
    contrast()
    quantified(two, more)
    duplicate_receipts(two)


if __name__ == '__main__':
    main()
