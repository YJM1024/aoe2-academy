"""009 r1 · T065。只验交接表、历史反例及双向追溯，不运行旧试点或任何服务。"""
from collections import Counter, defaultdict
import csv
from graphlib import TopologicalSorter, CycleError
import hashlib
from itertools import product
import json
from pathlib import Path
import re
import runpy

K = Path(__file__).resolve().parent
ROOT = K.parents[2]
P = ROOT / 'outputs/design-pilot/kpx-01'
W = P / '11/0002/out'
DOMAIN = P / 'source/docs/domain'


def read(path):
    return path.read_text(encoding='utf-8-sig')


def table(path):
    with path.open(encoding='utf-8-sig', newline='') as file:
        return list(csv.DictReader(file))


def sha(content):
    return hashlib.sha256(content).hexdigest()


def compare_sources():
    # 锁定 11A 第三版 13 件。不依赖审查过程中的滚动目录。
    inherited = sorted([*K.glob('11A*'), *[K / f for f in (
        'scope.md', 'trial-result.md', 'trial.md', 'versions.md', 'versions.py')]])
    body = ''.join(f'{sha(f.read_bytes())}  {f.name}\n' for f in inherited)
    assert len(inherited) == 13
    assert sha(body.encode()) == '7eee23fee6066afff55bf0c57ccdbe22cc0d3820887596dbb2219c898dbf20e7'
    old = json.loads(read(K.parent / 'history/sources.json'))['11']['sources']
    assert len(old) == 38
    for path, digest in old.items():
        assert sha((ROOT / path).read_bytes()) == digest, path

    atlas = json.loads(read(DOMAIN / 'knowledge_atlas.json'))
    roots, nodes = atlas['towers'], atlas['nodes']
    assert atlas['version'] == '2.1' and len(roots) == 43
    assert Counter(y for r in roots.values() for y in r['nodes']) == Counter(nodes.keys())
    inputs = table(P / 'work/atlas-inputs.csv')
    original = table(W / 'professions.csv') + table(W / 'questions.csv')
    terms = table(W / 'terms.csv')
    assert len(inputs) == len(original) == len(nodes) == 182
    assert len(terms) == 938
    lookup = {(r['原地址'], int(r['序'])): r for r in terms}
    assert len(lookup) == len(terms)
    counts = Counter()
    for code, fname in [('P', 'KNOWLEDGE-LAYERS.md'), ('X', 'KNOWLEDGE-COMBINATIONS.md')]:
        lines = [line[1:-1].strip().split(' | ') for line in read(DOMAIN / fname).splitlines()
                 if re.match(r'^\| ' + code + r'\d\d\.[0-9a-z] ', line)]
        batch = [n for n in inputs if n['原地址'].startswith(code)]
        body = [n for n in original if n['原地址'].startswith(code)]
        seen = set()
        for line, ref, old_row in zip(lines, batch, body, strict=True):
            addr = ref['原地址']
            assert addr not in seen
            seen.add(addr)
            item = nodes[addr]
            root = roots[addr[:3]]
            assert addr[:3] == item['tower'] and root['document'] == fname
            assert root['title'] == ref['根主题'] and addr in root['nodes']
            assert ref == {col: old_row[col] for col in ref}
            assert item['name'] == ref['节点'] and item['output'] == ref['原目标']
            assert item['check'] == ref['原判据'] and (item['extra'] or '') == ref['条件加查']
            assert item['inputs'] == ref['声明输入'].split()
            assert atlas['used_by'][addr] == ref['直接使用者'].split()
            assert '、'.join(item['dimensions']) == ref['原清单']
            left = [addr + ' ' + item['name']]
            if code == 'P':
                left.extend([item['output'], ref['原清单'], item['extra']])
            else:
                left.extend([str(item['height']), '、'.join(item['inputs']),
                             ref['原清单'], item['output']])
            assert line == left + [item['check']], addr
            parts = []
            for i, word in enumerate(item['dimensions'], 1):
                term = lookup[addr, i]
                assert term['原词'] == word
                parts.append(term['职责'] + term['归位'])
                counts[code] += 1
            assert '/'.join(parts) == old_row['逐项归位'], addr
    assert counts == {'P': 624, 'X': 314}
    print('原件、对照、逐词定位', dict(counts), '目录', len(nodes))
    return nodes


def closure(edges, start):
    visited = {start}
    todo = [start]
    while todo:
        for child in edges.get(todo.pop(), ()):
            if child not in visited:
                visited.add(child)
                todo.append(child)
    return visited - {start}


def reject_cycle(graph):
    try:
        tuple(TopologicalSorter(graph).static_order())
    except CycleError as error:
        path = error.args[1]
        assert path[0] == path[-1] and len(path) > 1
        return path
    raise AssertionError('计算或强制学习先修成环却放行')


def compare_ports(nodes):
    ports, fwd, rev = {}, defaultdict(list), defaultdict(list)
    for edge in table(W / 'dependencies.csv'):
        x, n, p = edge['消费节点'], int(edge['序']), edge['输入']
        port = f'{x}.{n}'
        assert port not in ports and p in nodes and x[0] == 'X' and x in nodes
        assert edge['上游返回路径'] == 'supply.' + port
        assert p not in fwd[x] and n == len(fwd[x]) + 1
        ports[port] = edge
        fwd[x].append(p)
        rev[p].append(x)
        if edge['来源'] == '原':
            assert nodes[x]['inputs'][n - 1] == p
        else:
            assert n > len(nodes[x]['inputs'])
    assert len(ports) == 252
    assert Counter(edge['角色'] for edge in ports.values()) == dict(必=168, 条=70, 否=12, 选=2)
    old = defaultdict(list)
    for x, node in nodes.items():
        for p in node['inputs']:
            old[p].append(x)
    assert sum(map(len, old.values())) == 230
    assert sum(len(ids) for p, ids in rev.items() if p[0] == 'P') == 166
    assert set(nodes) - set(fwd) - set(rev) == {'P08.0'}
    assert set(nodes) - set(fwd) - set(old) == set(
        'P01.0 P02.1 P02.2 P03.1 P04.4 P05.0 P06.1 P06.5 P08.0 P09.1 P15.0 P17.0'.split())
    assert len(tuple(TopologicalSorter(fwd).static_order())) == 181
    # 与逐源倒排交叉，反向传播可达不能证明直读全部登记。
    missed = []
    expected = {k: closure(fwd, k) for k in nodes}
    for src in nodes:
        actual = closure(rev, src)
        assert actual == {k for k, deps in expected.items() if src in deps}
        for dest in rev.get(src, []):
            cut = {**rev, src: [x for x in rev[src] if x != dest]}
            if closure(cut, src) == actual:
                missed.append((src, dest))
            assert dest not in cut[src] and src in fwd[dest]
            reject_cycle({**fwd, src: [*fwd.get(src, []), dest]})
    reject_cycle({'辨识': ['反应'], '反应': ['辨识']})
    assert 'X04.c' in reject_cycle({**fwd, 'X04.a': [*fwd['X04.a'], 'X04.c']})
    assert len(missed) == 9 and ('P06.0', 'X17.a') in missed
    print('逐口反插拒绝', len(ports), '漏登直读仍可达', len(missed), missed[:3])
    return ports


def compare_handoffs(nodes, ports):
    b1 = []
    for name in ('early', 'middle', 'later', 'late'):
        for row in table(K / f'11B1-{name}.csv'):
            assert all(str(v or '').strip() for v in row.values()), row
            b1.append(row['原地址'])
    b2, named = [], []
    for start in ('01', '07', '13', '19'):
        for line in read(K / f'11B2-X{start}.md').splitlines():
            parts = [s.strip().strip(chr(96)) for s in line.strip().split('|')[1:-1]]
            if parts and re.fullmatch(r'X\d\d\.[a-z](?:\.\d+)?', parts[0]):
                assert len(parts) == 4 and all(parts), line
                if parts[0].count('.') == 1:
                    b2.append(parts[0])
                else:
                    edge = ports[parts[0]]
                    assert re.findall(r'[XP]\d\d\.[0-9a-z]', parts[1])[0] == edge['输入'], line
                    assert parts[2].startswith(edge['角色']), line
                    named.append(parts[0])
    assert Counter(b1) == Counter(n for n in nodes if n[0] == 'P')
    assert Counter(b2) == Counter(n for n in nodes if n[0] == 'X')
    assert Counter(named) == Counter(ports.keys())
    index = [set(r['专业入口'].split()) for r in table(W / 'dimensions.csv')]
    assert len(index) == 137
    no_pair = defaultdict(set)
    for key in named:
        edge = ports[key]
        assert edge['输入'] in b1 + b2 and edge['消费节点'] in b2
        pair = {edge['消费节点'], edge['输入']}
        if not any(pair <= row for row in index):
            no_pair[edge['输入'][0]].add(key)
    assert no_pair['P'] == set(re.findall(r'^\|(X\d\d\.[a-z]\.\d+)\|', read(K / '11B1.md'), re.M))
    assert (len(no_pair['P']), len(no_pair['X'])) == (17, 30)
    print('两端未同列，须另核 C 的跨节点取数', *sorted(no_pair['X']))
    # 逐端切断，仍有同一上游的间接路径，且两端没有同列过。
    hidden = set()
    for drop in no_pair['P'] | no_pair['X']:
        fwd = defaultdict(list)
        for key, edge in ports.items():
            if key != drop:
                fwd[edge['消费节点']].append(edge['输入'])
        if ports[drop]['输入'] in closure(fwd, ports[drop]['消费节点']):
            hidden.add(drop)
    assert hidden == {'X18.d.4'}
    assert ports['X18.d.1']['输入'] == 'X18.c' and ports['X18.d.2']['输入'] == 'P16.4'
    for slot, src in enumerate(['X18.a', 'X18.b'], 1):
        direct = 'X18.d.' + str(slot + 3)
        indirect = 'X18.c.' + str(slot)
        assert ports[direct]['输入'] == ports[indirect]['输入'] == src
        # 同一诊断或练习同时用于两项。先撤来源，再只撤一种用途的授权。
        for plan, promotion in product([False, True], repeat=2):
            uses = {direct: '排课', indirect: 'X18.c', 'X18.d.1': '晋级'}
            active = ({direct} if plan else set()) | ({indirect, 'X18.d.1'} if promotion else set())
            for revoked in (set(), {direct}, {indirect}, {direct, indirect}):
                via = defaultdict(set)
                for which in active - revoked:
                    via[ports[which]['输入']].add(uses[which])
                affected = closure(via, src) - {'X18.c'}
                expect = ({'排课'} if plan and direct not in revoked else set())
                if promotion and indirect not in revoked:
                    expect.add('晋级')
                assert affected == expect
    print('未同列且另有路径', *hidden, '诊断、练习的排课和晋级用途分别复算')
    print('本轮供需按地址逐一对回', len(b1), len(b2), len(named))
    trial = runpy.run_path(str(K / '11B-trial.py'))
    routes, inverse = trial['routes'], trial['inverse']
    old_ids = {f'old{c}{i:02}' for c in 'PCRE' for i in range(1, 5)}
    new_ids = {f'{c}{i}' for c in ('PLY', 'COA', 'STU', 'EDT') for i in range(1, 6)}
    assert set(routes) == old_ids | new_ids
    assert all(v and set(v) <= set(nodes) for v in routes.values())
    for addr in nodes:
        assert set(inverse.get(addr, [])) == {q for q, route in routes.items() if addr in route}
    assert set(inverse) <= set(nodes)
    assert all(len(row) == len(set(row)) for row in routes.values())
    assert Counter(addr[0] for addr in inverse) == {'P': 56, 'X': 38}
    assert Counter(addr[0] for row in routes.values() for addr in row) == {'P': 115, 'X': 85}
    assert 'P09.4' in routes['PLY2']
    lesson = {'P16.4', 'X18.a', 'X18.b', 'X18.d'}
    for q in ['COA2', 'COA3', 'oldC01', 'oldC02', 'oldC03']:
        assert lesson <= set(routes[q]), q
    assert 'X18.c' in routes['COA3']
    assert {'X17.a', 'X17.b'} <= set(routes['oldC01'])
    assert 'X17.b' in routes['oldC02']
    assert {'X22.a', 'X22.c', 'P13.1'} <= set(routes['STU5'])
    assert {'P06.0', 'P16.0', 'X01.b', 'X01.c'} <= set(routes['EDT3'])
    assert {'P06.0', 'X17.a', 'X01.b'} <= set(routes['oldC04'])
    assert {'X22.a', 'X22.c'} <= set(routes['oldR02'])
    print('题号和入口双查', len(routes), '命中的不同入口', len(inverse), '对应项', sum(map(len, routes.values())))


def history_cases(ports):
    def bound(port, addr):
        assert ports[port]['输入'] == addr, port
    # B1 过窄的“单调”与把画像当成作答。
    bound('X21.b.4', 'P03.1')
    assert [max(1, max(0, 8 - a) * 3 // 2) for a in range(3, 10)] == [7, 6, 4, 3, 1, 1, 1]
    bound('X23.a.3', 'P07.4')
    for correct, error in [([1, 0], [-10, 10]), ([0, 1], [90, -90])]:
        answers = list(zip([90, 10], correct)) + [(None, 1)]
        pairs = [(c, y) for c, y in answers if c is not None]
        assert [c - y * 100 for c, y in pairs] == error
        assert len(answers) == 3 and sum(y for _, y in pairs) == 1
    bound('X15.a.3', 'P02.4')
    for ban, answer in [(True, 2), (False, 5)]:
        hands = [('用', True)] * 2 + [('未用', not ban)] * 3
        assert sum(legal for _, legal in hands) == answer
        assert sum(legal and action == '用' for action, legal in hands) == 2
    # X02 / X03 同一送达的两份用途。排除未送达，限制为可核上界，不宣称必然超期。
    for k in ('X02.a.4', 'X03.b.3'):
        bound(k, 'P06.4')
    remaining = lambda now, scout: 776000 - now - scout - 2000
    assert remaining(760000, 12000) == 2000
    assert [remaining(t, 0) for t in (772000, 774000, 774001, 775000)] == [2000, 0, -1, -1000]
    # B2 同一组情景下逐列求最优，不能给两个方案各配一套比较对象。
    bound('X11.b.2', 'X09.c')
    bound('X09.c.3', 'P10.4')

    def regret(loss):
        best = list(map(min, zip(*loss, strict=True)))
        return [max(v - b for v, b in zip(row, best)) for row in loss]
    assert regret([[10, 2], [20, 5]]) == [0, 10]
    loss = [[b - v for b, v in zip([100, 110], row)] for row in ([90, 104], [85, 109])]
    assert regret(loss) == [5, 5] and list(map(max, loss)) == [10, 15]
    assert regret([row for row in loss if max(row) <= 12]) == [0]
    assert regret(loss + [[0, 0]]) == [10, 15, 0]

    # 两个回收轨迹。首次相同，持续达标位点不同，未知后缀不承诺。
    bound('X11.b.1', 'X08.c')
    bound('X08.c.2', 'X08.b')

    def payback(amounts):
        return (next((i for i, x in enumerate(amounts) if x is not None and x >= 0), None),
                next((i for i in range(len(amounts))
                      if all(x is not None and x >= 0 for x in amounts[i:])), None))
    assert payback([-5, 0, -1, 1]) == (1, 3)
    assert payback([-5, 0, 0, 1]) == (1, 1)
    assert payback([-5, 0, 0, None]) == (1, None)
    bound('X04.c.3', 'P08.2')
    assert [t - 9000 for t in (11000, 7000)] == [2000, -2000]

    # 从终局回到本局事件根，避免错增未采用。
    bound('X19.b.1', 'P18.2')
    bound('X19.c.2', 'X19.b')
    samples = dict(甲='已转', 乙='未转', 丙='未进入', 丁='右删失', 戊='待核')
    for result in ('右删失', '未转'):
        counts = Counter({**samples, '丁': result}.values())
        assert counts['已转'] == counts['未进入'] == counts['待核'] == 1
        assert counts['已转'] + counts['未转'] == (2 if result == '右删失' else 3)
    print('退修重算：递减、逐答校准、禁选、跨时更新、比较集、回收、退路、终局')


def track_prefix(ports):
    # C04 示意场景。仅投影与视野相关的 66，另有独立工地事实、P07.3、P03.0 等输入。
    same_info = {'X01.b.2', 'X17.a.5'}
    chain = {'X01.c.2': 'X01.b', 'X17.a.1': 'X01.c'}
    assert all(ports[p]['输入'] == a for p, a in chain.items())
    assert all(ports[p]['输入'] == 'P06.0' for p in same_info)
    assert ports['X17.a.5']['角色'] == '条'

    def projection(port, cutoff=407000, view='A', gen=3, source='Recording/vision@1'):
        out, seq = port.rsplit('.', 1)
        facts = {'input': source, 'port': 'supply.' + port, 'consumer': f'Run/{out}@1',
                 'role': '原始', 'hits': 1,
                 'window': [400000, cutoff + 1],
                 'selector': ['C04', 'site1', '回看' if port == 'X01.b.2' else '事前评价',
                              view, gen, '先见后问', int(seq)]}
        return {**facts, 'fingerprint': sha(json.dumps(facts, sort_keys=True).encode())}
    reads = [projection(p) for p in sorted(same_info)]
    checks = [reads[:1]] + [[reads[0], projection('X17.a.5', **change)] for change in (
        {'cutoff': 406999}, {'view': 'B'}, {'gen': 2}, {'source': 'Recording/vision@2'})]
    assert len({r['input'] for r in reads}) == 1
    assert all(test != reads for test in checks)
    # 发现缺边不能只按是否可达验收。
    rev = {'vision': ['X01.b', 'X17.a'], 'X01.b': ['X01.c'], 'X01.c': ['X17.a'],
           'X17.a': ['讲义'], '讲义': ['测验']}
    assert closure(rev, 'vision') == closure({**rev, 'vision': ['X01.b']}, 'vision')

    def earliest(lo, horizon=407000):
        if lo is None:
            return '待核'
        # 仅本题已证观测完整，截止含等，问卷出示前同刻信号已可知。
        start = max(lo, 400000)
        return start if start < min(410000, 460000, horizon + 1) else '窗内未见'
    assert [earliest(v) for v in [405000, 407000, 407001, 408000, None]] == [
        405000, 407000, '窗内未见', '窗内未见', '待核']

    def handoff(target_grant, site, sight, direct, start):
        if not target_grant:
            return {'state': 'UNAVAILABLE'}
        item = {'地基': '存在' if site else '待核'}
        when = earliest(start) if site and sight else '待核'
        item['所见'] = when
        item['可作事前信号'] = (when != '窗内未见') if direct and when != '待核' else None
        return item
    base = handoff(True, True, True, True, 405000)
    assert base == {'地基': '存在', '所见': 405000, '可作事前信号': True}
    assert handoff(True, True, True, False, 405000) == {**base, '可作事前信号': None}
    assert handoff(True, True, False, True, 405000) == {
        '地基': '存在', '所见': '待核', '可作事前信号': None}
    for args in product([False, True], repeat=3):
        assert handoff(False, *args, 405000) == {'state': 'UNAVAILABLE'}
    # 重新授权的独立投影可得到相同内容，但代次、来源和依据指纹不同。
    restored = [projection(p, gen=4, source='Recording/independent@1') for p in sorted(same_info)]
    assert handoff(True, True, True, True, 405000) == base
    assert all(new['fingerprint'] != old['fingerprint'] for new, old in zip(restored, reads))
    print('C04 两处实读，同一根。对照拒绝漏记、错时点、错席位、错代和错版共', len(checks))


def subgroup(ports):
    # X06.b / X18.d。对子任务取证，关闭另一任务不撤仍有效的结果。
    assert [ports[f'X06.b.{i}']['输入'] for i in range(1, 6)] == [
        'P05.3', 'P05.4', 'P15.2', 'P06.1', 'P06.5']
    assert [ports[f'X18.d.{i}']['输入'] for i in range(1, 6)] == [
        'X18.c', 'P16.4', 'P15.4', 'X18.a', 'X18.b']
    for track, alarm, a, b in product([True, False], [True, False],
                                      [None, 159500, 160000, 162000], [None, 152000]):
        results = [(t < limit if t is not None else None)
                   for t, limit in [(a, 160000), (b, 155000)]]
        both = False if False in results else (None if None in results else True)
        if a in (160000, 162000):
            assert both is False
        elif a is None or b is None:
            assert both is None
        else:
            assert both is True
        delay = 149000 - 144000 if track and alarm else None
        assert (delay == 5000) == (track and alarm)
    # 另设已核配对练习，每组二十个有效机会。
    assert [(s - d) * 100 // 20 for s, d in [(19, 15), (14, 16)]] == [20, -10]
    for goal, stable, ceiling, new in product(['辨条件', '恢复'], [False, True], (1, 2), [False, True]):
        requested = {2, 4, 5}
        if new:  # 另有合规异局，合并查询晋级；没有时只问排课。
            requested.add(1)
        upstream = {ports[f'X18.d.{i}']['输入'] for i in requested}
        assert upstream - {'X18.c'} == {'P16.4', 'X18.a', 'X18.b'}
        assert ('X18.c' in upstream) == new
        if goal == '辨条件':
            plan = '单线反证'
        elif not stable:
            plan = '单线返回'
        else:
            plan = '两线接力' if ceiling == 2 else '两次单线'
        expected = {'辨条件': ['单线反证'] * 4,
                    '恢复': ['单线返回', '单线返回', '两次单线', '两线接力']}
        assert plan == expected[goal][2 * stable + ceiling - 1]
    # C03，固定应报未报且信息足以影响决定。缺收端记录仍不能只练报点。
    def drill(received, other_signal):
        if received or other_signal:
            return '查辨识、选择与执行'
        if received is None or other_signal is None:
            return '核替代信号与接收'
        return '练传递'
    assert [drill(False, v) for v in (True, False, None)] == [
        '查辨识、选择与执行', '练传递', '核替代信号与接收']
    print('反馈、轨迹、送达 32 组，目标、稳定、负荷和复测可用性 16 组')


def recheck_edges(ports):
    """只对本次题设和显式见证复验。文本核对限于可精确比较的输出。"""
    links = {'X01.b.2': 'P06.0', 'X17.d.3': 'P16.0', 'X17.a.4': 'P02.3', 'X17.b.4': 'P05.0',
             'X18.c.3': 'P16.3', 'X22.c.3': 'P14.2', 'X22.c.4': 'P13.1',
             'X06.b.2': 'P05.4', 'X06.b.5': 'P06.5', 'X14.c.1': 'P12.3', 'X14.c.2': 'P09.3',
             'X14.d.3': 'X14.c', 'X14.d.4': 'P12.4', 'X23.d.4': 'X14.d',
             'X24.a.1': 'X23.d', 'X24.a.2': 'X07.c', 'X24.c.1': 'X24.a'}
    assert all(ports[k]['输入'] == v for k, v in links.items())
    assert ports['X23.d.4']['角色'] == '条' and ports['X14.d.4']['角色'] == '否'
    # B-01。直接对四页的实际引文做同一性检查，再由题解脚本核各通道的越界和缺失。
    task = next(r for r in table(K / '11B1-late.csv') if r['原地址'] == 'P16.0')
    facts = {'第 90 秒。请选择接下来要侦察的路线，并说明依据。',
             '第 87 秒，己方在北路看见四名敌兵。之后位置未确认。',
             '第 97 秒，己方首次看见北路四名敌兵'}
    pages = [task['正验'] + task['反验与补证']]
    pages.extend(read(K / f) for f in ('11B2-X01.md', '11B2-X13.md', '11B-trial.md'))
    for page in pages:
        quotes = re.findall('[“「]([^”」]+)[”」]', page)
        assert facts <= set(quotes)
        assert not any('四名伏兵' in q for q in quotes)
    # P14.2 经 X22.c.3 取最小反证。三键皆开可反转，任选单删却不反转。
    for allowed in [{1, 2, 3}, {1, 2}]:
        changed = [{i for i, use in enumerate(mask, 1) if use}
                   for mask in product((False, True), repeat=3)]
        flips = [s for s in changed if s <= allowed and len(s) % 2]
        assert min(map(len, flips)) == 1
        assert {tuple(s) for s in flips if len(s) == 1} == {(i,) for i in allowed}
        if len(allowed) == 3:
            assert allowed in flips and all(allowed - {i} not in flips for i in allowed)
    # B-02 的用途分撤与题口对照见 compare_handoffs。另查 X06 和终态回执。
    prof = runpy.run_path(str(K / '11B1.py'))
    project = prof['projection']
    for t, lag in [(144000, 5000), (150000, 0), (151000, 3000), (155999, 0), (156000, None)]:
        sample = project(delivered=t)
        assert sample['delay'] == lag and sample['first'] == 149000 and sample['recognition'] is None
    assert project(delivered=151000, edge_ordered=None)['delay'] is None
    assert project(delivered=150000, hole=True)['delay'] is None
    for t, order, state in [(162001, None, 'conflict'), (162000, None, 'unknown_order'),
                            (162000, False, 'conflict'), (162000, True, 'valid')]:
        rec = project(start=t, ordered=order)
        assert rec['recovery_state'] == state and rec['recovery'] == (0 if state == 'valid' else None)
    assert prof['block'](['落基', '完成', '取消', '无旁路']) == dict(
        state='conflict', complete=None, cancel=None, sealed=None)
    return prof['team']


def recheck_accounts(team):
    # B-03。合作与独退共用期初在途，旧款若到账，两边时点一致。乙独退无新增预约。
    for opening, at, reserved in product((0, 9), (29999, 30000, 30001), (0, 7)):
        for old in {0, opening}:
            rec = team(at, opening=opening, cleared=old, reserve=reserved)
            new = 9 if at <= 30000 else 0
            assert rec['stock'] == old + new - 3 and rec['pending'] == opening - old + 9 - new
            assert rec['assets'] == 6
            a, b = rec['a'], rec['b'] - reserved - old
            joint = rec['usable'] - old
            assert joint == a + b == 7 - 1 - reserved - (rec['pending'] - (opening - old))
            assert a >= -10 and b >= 0
            assert (joint >= 0) == (at <= 30000 and reserved == 0)

    def recommendation(options, prefer_team):
        # 两案其余门槛通过，独退已可行。仅跨零时暂停协防建议，不声称确定失败。
        if max(options) < 0:
            return '否决', '独退'
        if min(options) < 0:
            return '待核', '独退'
        return '可行', '协防' if prefer_team else '独退'
    for t, order in [(30000, None), (None, True)]:
        row = team(t, order)
        assert row['usable'] is row['pending'] is None
        opts = {r['usable'] for r in row['possibilities']}
        assert opts == {-3, 6}
        for prefer in (True, False):
            assert recommendation(opts, prefer) == ('待核', '独退')
            assert recommendation([team(30000, False)['usable']], prefer) == ('否决', '独退')
        assert recommendation([team()['usable']], True) == ('可行', '协防')

    # B-04。时间式逐参不减，用两端求包络。两步只给上界时，取 0 作非负下界。
    def bound(receipt, low=(0, 0), high=(400, 600), advance=True):
        def finish(u, v):
            return (max(105000, receipt + u + v) if advance else
                    max(105000, receipt + u) + v) + 25000
        earliest, latest = finish(*low), finish(*high)
        status = '保证' if latest <= 130000 else '必迟' if earliest > 130000 else '无保证'
        dispatch = receipt <= 104000 and status == '保证'
        return earliest, latest, status, dispatch
    assert bound(104000) == (130000, 130000, '保证', True)
    assert bound(104001) == (130000, 130001, '无保证', False)
    for d, status in [(399, '保证'), (400, '必迟')]:
        assert bound(104001, (d, 600), (d, 600))[2:] == (status, False)
    assert bound(104000, advance=False)[2:] == ('无保证', False)
    assert bound(104000, low=(0, 1), advance=False)[2:] == ('必迟', False)
    print('回看引文、在区、终态、两案期初末、跨零、预备与排班逐项通过')


def recheck_order():
    # B-05。假定已有合格实战且未给新增独立形成证据。枚举同刻事件所有允许的先后。
    tag = {('承诺', '完成', '观看'): '前', ('承诺', '观看', '完成'): '跨',
           ('观看', '承诺', '完成'): '后'}
    for seal, roots in [(-12, 3), (36, 2)]:
        cases = []
        for start, end in [(9, 10), (10, 15), (15, 16), (12, 15), (13, 11)]:
            at = {'承诺': start, '完成': end, '观看': 12}
            ways = {v for order, v in tag.items() if list(map(at.get, order)) == sorted(at.values())}
            cases.append((2 + int(seal < at['观看']), ways))
        assert cases == [(roots, w) for w in [{'前'}, {'跨'}, {'后'}, {'跨', '后'}, set()]]
    # B-06。固定 6 位，一位独立答错。提示另污染后两位时逐位移出有效集。
    expected = {(0, False): {(4, 5, 1)}, (3, False): {(5, 6, 0)},
                (0, True): {(2, 3, 3)}, (3, True): {(3, 4, 2)}}
    for leak in (True, False):
        expected[2, leak] = expected[0, leak] | expected[3, leak]
    for (delay, leak), want in expected.items():
        possible = set()
        for order in (-1, 1):
            valid = {1, 2, 3, 4, 5, 6}
            if (12 + delay, order) < (14, 0):
                valid.remove(4)
            if leak:
                valid -= {5, 6}
            possible.add((len(valid - {3}), len(valid), 6 - len(valid)))
        assert possible == want
    print('封存、承诺、完成和观看分别核，提示按实收次序与后题污染逐位计')


def main():
    if not __debug__:
        raise RuntimeError('复算须启用断言')
    nodes = compare_sources()
    ports = compare_ports(nodes)
    history_cases(ports)
    track_prefix(ports)
    subgroup(ports)
    compare_handoffs(nodes, ports)
    recheck_accounts(recheck_edges(ports))
    recheck_order()


if __name__ == '__main__':
    main()
