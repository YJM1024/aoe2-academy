"""T086 第三版，按设计向量核同一次返回的联合判据。只模拟观测值，不操作浏览器。
可选参数为改前日志路径。只检查历史五个观测量，不补写旧日志缺失字段。
"""
import json
from itertools import product
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
personal = runpy.run_path(str(HERE / '13A-state.py'))['personal']
routes = {
    'knowledge': ('继续读外路启动窗口', 'K01'),
    'report': ('续读报告', 'M06'),
    'exercise': ('继续复习', 'K04'),
    'plan': ('重开赛前计划', 'B01'),
    'branch': ('重开渡口分支', 'B01'),
}
widths = {390: 844, 1440: 900}
cases = list(product(widths, routes, ['closed', 'self', 'other']))
bottom = ('W01', 'G2', '斥候', '资料范围与设置')


def check_fields():
    doc = (HERE / '13A2-S.md').read_text(encoding='utf8')
    parts = doc.split('### 五种续读的来处和去向')[1].split('### 由目标页')[0]
    rows = [line.strip('|').split('|')[:3] for line in parts.splitlines() if line.startswith('|')][2:]
    assert len(rows) == 5 and {k: (a, page) for k, a, page in rows} == routes


def accepts(case, observed, row, expected_open):
    # 同一次观测要同时验证底页、目标、原层、记录、展开集、按钮和退出结果。
    w = case[0]
    h = widths[w]
    left, top, right, low = observed['bounds']
    x, y, limit_x, limit_y = observed['panel']
    return (observed['case'] == case and observed['bottom'] == bottom
            and observed['layer'] == 'S02' and observed['eligible'] is True
            and observed['target'] == routes[case[1]][1]
            and observed['details'] == row and observed['open'] == expected_open
            and row in observed['open'] and observed['readable'] is True
            and observed['focus'] == row == observed['hit']
            and max(x, 0) <= left < right <= min(w, limit_x)
            and max(y, 0) <= top < low <= min(h, limit_y)
            and observed['ring_visible'] is True and observed['note'] == ''
            and observed['close'] == bottom)

def return_trials():
    # 每个短码只有一行。逐一变更同槽版本、动作、权限、学习终态及他行。
    live = {k: (k, 1, action) for k, (action, _) in routes.items()}
    rows = list(live.values())
    rejected = 0
    for case in cases:
        width, name, prior = case
        row = live[name]
        other = live['knowledge' if name == 'report' else 'report']
        opened = {'closed': [], 'self': [row], 'other': [other]}[prior]
        result, focus, shown = personal(row, opened, rows, True)
        expected = {row, other} if prior == 'other' else {row}
        assert result == 'RESTORE' and shown == expected
        probe = dict(case=case, bottom=bottom, target=routes[name][1], layer='S02',
                     eligible=True, details=focus, open=shown, focus=focus, hit=focus,
                     readable=True, bounds=(24, 124, 296, 182), ring_visible=True,
                     panel=(12, 80, width-12, widths[width]-80), note='', close=bottom)
        assert accepts(case, probe, row, expected)
        broken = [
            dict(layer='W01'), dict(open=shown-{row}), dict(details=other), dict(readable=False),
            dict(eligible=False), dict(focus=other), dict(hit=other), dict(note='残留'),
            dict(details=(row[0], 2, row[2])), dict(close=bottom[:3]+('同名按钮',)),
            dict(bottom=('W01', 'G1', '斥候', bottom[3])), dict(ring_visible=False),
            dict(bounds=(24, 72, 296, 130)), dict(bounds=(24, 124, width+1, 182)),
            dict(case=(width, name, 'other' if prior == 'closed' else 'closed')),
        ]
        for change in broken:
            assert not accepts(case, probe | change, row, expected)
            rejected += 1
        # 二次前后退仍重取。仅变更另一行时不得复原过期详情。
        changed = [r if r != other else (r[0], 2, r[2]) for r in reversed(rows)]
        assert personal(row, shown, changed, True) == ('RESTORE', row, {row})
        assert personal(row, shown, changed, False) == ('UNAVAILABLE', None, set())
        title = 'learning' if name == 'exercise' else 'list'
        for lost in ([], [(name, 2, row[2])], [(name, 1, '只读回执')]):
            now = [p for p in rows if p != row] + lost
            assert personal(row, shown, now, True) == ('TITLE', title, set())
    print('设计向量', len(cases), '同次反例拒绝', rejected, '二次返回、终态、旧他行和失权已验')

def history(path):
    # 历史记录的第一行给出浏览器、原稿散列及目的。焦点正确不够，还要原行展开。
    header, *trials = Path(path).read_text(encoding='utf8').splitlines()
    assert 'bdcde0a04da93e09fdf756193c46ba242d9085329439e82e08568e4d7cc851c4' in header
    seen = set()
    failed = []
    for line in trials:
        width, name, prior, page, focused, panel, expanded, visible, hit = line.split()
        case = (int(width), name, prior)
        assert case not in seen and case in cases
        seen.add(case)
        assert page == routes[name][1] and panel == 'svAt-' + name
        assert focused == visible == hit == 'true'
        assert expanded in ('true', 'false')
        if expanded != 'true':
            failed.append(case)
    assert seen == set(cases) and set(failed) == {k for k in cases if k[-1] != 'self'}
    print('改前实测仅核日志，焦点正确', len(seen), '其中原行未展开', len(failed))


def arrival():
    vectors = json.loads((HERE.parent / '09-ai-review/09C-vectors.json').read_text(encoding='utf8'))
    data = {r['id']: r for r in vectors['responses']}
    first = data['C1']['cells']
    start = data['C2']['cells']
    proof = data['C3']['proofs']['proof-arrival']
    plan = first['plan']
    assert proof['target'] == plan['target'] == 'G/inside'
    assert proof['task_root'] == start['move']['task_root'] == 'FG-01/A/1'
    assert proof['units'] == first['free']['units'] == start['move']['units']
    assert proof['locator'] == 'E08/arrival'
    def differences(ticket, may_read_plan, may_read_gate):
        if ticket['target'] != plan['target']:
            return None
        return (ticket['at_ms'] - plan['arrive_by_ms'] if may_read_plan else None,
                ticket['at_ms'] - data['C3']['cells']['gate'] if may_read_gate else None)
    assert differences(proof, True, True) == (22000, 12000)
    assert differences(proof, False, True) == (None, 12000)
    assert differences(proof, True, False) == (22000, None)
    assert differences(proof | {'target': 'F'}, True, True) is None
    print('东门内侧核对，错址拒收，两种时间差分权')

if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('须保留断言')
    check_fields()
    return_trials()
    arrival()
    if len(sys.argv) > 1:
        history(sys.argv[1])
