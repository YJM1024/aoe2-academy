"""T086，按 009 r1 题面做设计值反算、变参和引用检查。只读静态材料。
使用 python3 -B 运行。本脚本不操作页面，也不证明鉴权、存储或发布成功。
"""
import csv
import json
from pathlib import Path
import re
from collections import Counter

D = Path(__file__).resolve().parent
P = D.parents[2] / 'outputs/design-pilot/kpx-01/12/0002/out'


def rows(name):
    with (D / name).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def read(name):
    return (D / name).read_text(encoding='utf-8')


main = read('13A2.md')
shared = read('13A2-S.md')
doc = main + '\n' + shared


def trace():
    scope = {r['义务ID']: r['处置'] for r in rows('basis.csv') if r['责任'] == 'A2'}
    items = re.findall(r'^\|(13H\d{3}) (\S+?)\|', main, re.M)
    assert len(items) == len(scope) == 12 and dict(items) == scope
    tests = {r['id']: r for r in rows('acceptance.csv') if 'A2' in r['topic'].split()}
    matrix = main.split('## 5　')[1].split('**13C')[0]
    assert set(tests) == set(re.findall(r'AC\d{3}', matrix)) and len(tests) == 24
    for key, r in tests.items():
        assert key in doc.replace(matrix, '') and all(r[f] for f in ('expect', 'negative', 'recovery'))
    print('trace', len(scope), Counter(r['level'] for r in tests.values()))
    for r in rows('ownership-pages.csv'):
        if r['历史页号'].startswith('S'):
            assert '## ' + r['历史页号'] + '　' + r['任务'] in shared
    links = re.findall(r'\]\(([^)\n]+)\)', doc)
    for link in links:
        p, _, anchor = link.partition('#')
        assert (D / p).is_file(), link
        if anchor:
            assert f'id="{anchor}"' in read(p), link
    for page in (main, shared):
        assert not re.search(r'\|\n\n+\|', page)
        for table in re.findall(r'(?:^\|.*\|\n)+', page, re.M):
            lines = table.splitlines()
            assert len(lines) >= 3 and len(set(r.count('|') for r in lines)) == 1
    print('local links', len(links))


def luminance(h):
    raw = [int(h[n:n+2], 16) / 255 for n in (1, 3, 5)]
    linear = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055)**2.4 for v in raw]
    return sum(a*b for a, b in zip(linear, (.2126, .7152, .0722)))


def contrast(a, b):
    dark, light = sorted((luminance(a), luminance(b)))
    return (light + .05) / (dark + .05)


def design():
    base = main.split("### 纯色与文字")[1].split("### 路线名")[0]
    palette = [r.strip('|').split('|')[1:] for r in base.splitlines() if r.startswith('|') and '|#' in r]
    assert len(palette) == 5
    for side in zip(*palette):
        bg, ink, edge, line, btn = [s.split() for s in side]
        assert [len(bg), len(ink), len(edge), len(btn)] == [5, 6, 1, 2]
        t = min(contrast(f, b) for b in bg for f in ink)
        e = min(contrast(edge[0], b) for b in bg)
        button = contrast(*btn)
        assert t >= 4.5 and e >= 3 and button >= 4.5
        assert contrast(line[0], bg[0]) < 3  # 故意把装饰线用于必要边界，应失败
        print('text, edge, button', *(round(x, 4) for x in (t, e, button)))
    assert [w - 2*32 - 24 - 352 for w in [1440, 1200]] == [1000, 760]
    assert [w - 2*32 - 2*24 - 232 - 352 for w in [1440, 1200]] == [744, 504]
    assert [w - 2*24 - 16 - 304 for w in [1024, 960]] == [656, 592]
    assert [w - 2*20 for w in [768, 760]] == [728, 720]
    assert (390 - 32, 320 - 24) == (358, 296)


def evidence():
    chapters = {r['id']: r for r in rows('../09-ai-review/09F-sentences.csv')}
    claims = {r['claim']: r for r in rows('../09-ai-review/09F-claims.csv')}
    assert chapters['F303']['chapter'] == '03' and chapters['F303']['atoms'] == 'E04.order E05.destroy'
    assert chapters['F404']['atoms'] == 'E06.a E06.b E06.c E06.d'
    assert claims['F404.2']['support'] == 'E06.b'
    state = json.loads(read('13A-state.json'))
    w = json.loads(re.search(r'~~~json\n(.*?)\n~~~', shared, re.S).group(1))
    assert state['write']['body'] == w
    a = state['A']
    assert (a['scene'], a['field'], a['at'], a['slot']) == ('渡口', 'arrived', 1582000, 'A')
    assert (a['at'] - 1560000, a['at'] - 1570000) == (22000, 12000)
    builds = json.loads(read(P / 'fixture.json'))['layouts']
    times = [builds[g]['outer_u'] * 1000 // 2 for g in ['G1', 'G2']]
    assert times == [42000, 50000]
    assert [1560000 - 1512000 - t for t in times] == [6000, -2000]
    assert [1560000 - t - times[0] for t in [1518000, 1518001, 1522000]] == [0, -1, -4000]

    ports = {r['request']['request']: r for r in json.loads(read(P / 'ports.json'))}
    damage = []
    for case in ('h1', 'h3'):
        c = ports[case]['request']['query']['context']
        assert c['target']['kind'] == 'BuildingType' and c['state']['hits'] == 1
        value = (5 + 2 * (c['at_ms'] >= c['state']['effective_ms']) + 4) * 3 // 2
        given = ports[case]['expect']['data']['hypothesis']['damage']
        assert (value, 'hp') == (given['value'], given['unit'])
        damage.append((c['at_ms'], value))
    assert damage == [(4999, 13), (5000, 16)]
    print('E08, S04 duration ms, S04 damage hp', a['at'], times, damage)


def boundaries():
    # 仅以相对 19:00 的毫秒、假定一般权限有效，隔离早开赛与正常闭窗。
    for start, last_ms in [(150000, 149999), (190000, 179999)]:
        assert [0 <= t < min(start, 180000) for t in (-1, 0, last_ms, last_ms+1)] == [False, True, True, False]
    # 每次读检查入口和当前授权代，示例只读乙的题三。
    active = {2, 3}
    links = {'L2a': 2, 'L2b': 2, 'L3': 3}

    def allowed(person='乙', t=179999):
        return sorted(k for k, g in links.items() if g in active and person == '乙' and 0 <= t < 180000)

    assert not allowed('丙') and not allowed(t=180000)
    assert allowed() == ['L2a', 'L2b', 'L3']
    del links['L2a']
    assert allowed() == ['L2b', 'L3']
    active.discard(2)
    active.discard(2)
    assert allowed() == ['L3']
    assert (10-7-3, 7-2, (20-18)/20) == (0, 5, .1)
    print('AC099 close, AC010 grants, AC014 ledger and miss rate verified for fixtures')



def retest():
    """按 13A 首轮反馈，验证映射，不以色差阈值替代原义。"""
    nav = main.split('|起点|S01 ')[1].split('\n\n')[0]
    paths = [r.strip('|').split('|') for r in nav.splitlines()[2:]]
    assert [r[0] for r in paths] == ['M01', 'W01', 'K01', 'B01']
    assert all(len(r) == 5 and all(r) for r in paths)
    assert len({(r[0], i) for r in paths for i in range(1, len(r))}) == 16
    print('AC002 4 x 4 design, 13C still to check both widths')

    route = main.split('### 路线名、路面和通行状态')[1].split('## 3')[0]
    original = read(D.parents[2] / 'docs/product/academy/index.html').upper()
    raw = [r.strip('|').split('|') for r in route.splitlines() if r.startswith(('|外路|', '|近路|'))]
    assert len(raw) == 2
    hues = {'外路': ['#116657', '#135849'], '近路': ['#93723C', '#74542D']}
    mono = {'外路': ['双线', '方签 S', '南外路'], '近路': ['单线', '三角签', '近路']}
    def fits(rows):
        return all(row[1:3] == hues[row[0]] and row[3:6] == ['#F5F0D7', '#FEFFFD', '18/26']
                   and row[6].split('、') == mono[row[0]] for row in rows)
    assert {r[0] for r in raw} == hues.keys() and fits(raw)
    text, edge = [], []
    for number, (name, line, ink, mat, paper, size, marker) in enumerate(raw):
        assert line in original and ink in original
        assert contrast(ink, '#0B1522') < 4.5
        for bg in (mat, paper):
            text.extend(contrast(fg, bg) for fg in (ink, '#933D2E', '#192B37'))
            edge.extend(contrast(fg, bg) for fg in (line, '#A44D37', '#0B1522'))
        for field in (1, 2, 3, 4, 5, 6):
            for bad in ('', raw[1-number][field] if field in (1, 2, 6) else
                        '12/18' if field == 5 else '#0B1522'):
                broken = [r.copy() for r in raw]
                broken[number][field] = bad
                assert not fits(broken)
    assert min(text) > 4.5 and min(edge) > 3
    assert not fits([[r[0], '#FFFFFF', '#FFFFFF', '#0B1522', '#0B1522', *r[5:]] for r in raw])
    assert not fits([[r[0], *raw[1-i][1:3], *r[3:]] for i, r in enumerate(raw)])
    print('AC104 route text and edges', round(min(text), 4), round(min(edge), 4), '26 rejected variants')

    # 两个目标共用同一个执行器和方法。以方法为键重演错误，随后从两种次序独立验算。
    targets = [r.strip('|').split('|') for r in shared.splitlines() if r.startswith(('|甲|', '|乙|'))]
    assert [(r[0], r[1], r[2], r[3]) for r in targets] == [
        ('甲', 's1', 'g1', '1554000'), ('乙', 's2', 'g2', '1553999')]
    expected = {('s1', 'g1', '甲'): 0, ('s2', 'g2', '乙'): -1}
    for order in (targets, targets[::-1]):
        got = {}
        for name, step, branch, end, margin, label in order:
            val = int(end) - 42000 - 1512000
            assert int(margin.replace('−', '-')) == val
            assert label == ('恰能赶上' if val == 0 else '差 1 毫秒')
            got[step, branch, name] = val
        assert got == expected
        assert len({('T1.06', 'E2'): v for v in got.values()}) == 1
        for revoked, keep in [('甲', [-1]), ('乙', [0]), ('共同依据', [])]:
            readable = [v for (_, _, name), v in got.items()
                        if revoked not in (name, '共同依据')]
            assert readable == keep
    print('S04 step identity, order, single and common withdrawal verified')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('请关闭优化模式，保留验算断言')
    trace()
    design()
    evidence()
    boundaries()
    retest()
