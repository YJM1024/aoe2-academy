"""T094 合成演算。只读本目录表与题面，不连接服务，不写文件。"""
import csv
import json
import re
from itertools import permutations, product
from pathlib import Path

BASE = Path(__file__).resolve().parent


def check(value, expected):
    if value != expected:
        raise AssertionError((value, expected))
    return value


def rows(filename):
    with (BASE / filename).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def tree():
    page = (BASE / "13B4-team.md").read_text()
    links = [item.split("|") for item in page.splitlines() if item.startswith("|F")]
    direct = {(a.split()[0], t) for _, a, tech, *_ in links for t in tech.split()}
    edges = rows("ownership-edges.csv")
    check(direct, {(e["功能"], e["技术"]) for e in edges if "B03" in e["功能关联页"].split()})
    extra = {(e["功能"], e["技术"]) for e in edges if "B03" in e["技术P3交接页"].split()} - direct
    check(extra, {("F66.01", "S7.01"), ("F80.02", "S7.01")})
    main = {o["点编号"]: o["主对象ID"] for o in rows("ownership.csv")}
    for _, a, *_ in links:
        check(a.split()[1], "(" + main[a.split()[0]] + ")")
    membership = next(p for p in rows("ownership-pages.csv") if p["历史页号"] == "B03")
    check(set(membership["关联功能"].split()), {f for f, _ in direct})
    check(set(membership["关联技术"].split()), {t for _, t in direct})
    by_page = {o["点编号"]: o for o in rows("ownership.csv") if "B03" in o["试点关联页"].split()}
    check(set(by_page), {point for pair in direct for point in pair})
    entities = {e["实体ID"]: e for e in rows("ownership-entities.csv")}
    roots = {entry["主对象ID"] for entry in by_page.values()}
    all_refs = roots | {v for entry in by_page.values() for v in entry["关联上下文ID"].split()}
    check((len(roots), len(all_refs), all_refs - entities.keys()), (14, 25, set()))
    for k, entry in by_page.items():
        e = entities[entry["主对象ID"]]
        check(k in e["主" + entry["树"]].split(), True)
        for ref in entry["关联上下文ID"].split():
            check(k in entities[ref]["关联" + entry["树"]].split(), True)
    check({k for k, r in by_page.items() if r["P3专项行"] != "-"}, {"S7.01", "S7.02"})
    check({r["id"] for r in rows("acceptance.csv") if "B03" in r["pages"].split()},
          {"AC006", "AC016", "AC087", "AC099", "AC103"} | {"AC0" + str(i) for i in range(90, 96)})
    for e in edges:
        if (e["功能"], e["技术"]) in direct | extra:
            for side in ("功能", "技术"):
                check(e[side + "主对象"], main[e[side]])
    packets = re.findall(r"\x60{3}json\n(.+?)\n\x60{3}", page, re.S)
    check(len(packets), 4)
    for request, reply in zip(packets[::2], packets[1::2]):
        sent, delivered = json.loads(request), json.loads(reply)
        for field in ("request", "epoch"):
            check(sent[field], delivered[field])
        if sent["action"] == "commit":
            check(delivered["book"], sent["expect"] + 1)
            check(delivered["holds"], sent["holds"])
        else:
            change = sent["change"]["east_start_ms"]
            conflict = delivered["conflicts"][0]
            check((conflict["start_ms"], conflict["end_ms"], conflict["short"], conflict["duplicate"]),
                  joint([("W", 1220000, 1232000, "ABCD"), ("E", change, change + 8000, "ABCD")], 4))
    return check((len({a for a, _ in direct}), len({b for _, b in direct}), len(direct), len(extra)),
                 (13, 15, 29, 2))


def joint(lines, capacity):
    """承诺号、开始、结束、同代对象组。首个冲突片段及两种缺口。"""
    if type(capacity) is not int or capacity < 0:
        raise ValueError("无效容量")
    holds = {}
    for key, start, stop, names in lines:
        if (type(start) is not int or type(stop) is not int or not 0 <= start < stop
                or not names or len(set(names)) != len(names)):
            raise ValueError("无效占用")
        value = start, stop, set(names)
        if holds.setdefault(key, value) != value:
            return "冲突凭据"
    cuts = sorted({x for a, b, _ in holds.values() for x in (a, b)})
    for left, right in zip(cuts, cuts[1:]):
        active = [names for a, b, names in holds.values() if a <= left < b]
        need = sum(map(len, active))
        duplicate = need - len(set().union(*active))
        if need > capacity or duplicate:
            return left, right, max(0, need - capacity), duplicate
    return None


def solo():
    a, b = ("a", 0, 10000, "Q"), ("b", 9000, 12000, "Q")
    for order in permutations((60, 50)):
        check(100 - sum(order), -10)
    check(joint([b, a], 1), (9000, 10000, 1, 1))
    check(joint([a, ("b", 10000, 12000, "Q")], 1), None)
    check([100 - cost for cost in (60, 50)], [40, 50])
    check([limit - 9 - 2 for limit in (10, 11)], [-1, 0])
    check((100 - 2 * 80, 100 - 80, 80 - 80), (-60, 20, 0))
    return "木差10、槽叠1000ms、人口差1。接边仅解槽"


def riders():
    w, e = ("W", 20000, 32000, "ABCD"), ("E", 28000, 36000, "ABCD")
    for lines in permutations([w, w, e]):
        check(joint(lines, 4), (28000, 32000, 4, 4))
    check(joint([w, e], 8), (28000, 32000, 0, 4))
    check(joint([w, e], 3), (20000, 28000, 1, 0))
    check(joint([w, w], 4), None)
    check(joint([w, ("W", 20000, 32000, "ABCE")], 4), "冲突凭据")
    check(joint([w, ("E", 32000, 40000, "ABCD")], 4), None)
    check([None if lag is None else w[2] + lag <= 32000 for lag in (None, 0, 1)], [None, True, False])
    return check((60 - 35 - 26, 34 - 35, 60 - 35 - 10), (-1, -1, 15))


def payment():
    def outcome(pay_ms, receipt_first, allowed=True):
        if not allowed:
            return "禁止"
        orders = [receipt_first] if receipt_first is not None else [True, False]
        deficits = {9 - 9 * int(pay_ms > 23000 or (pay_ms == 23000 and first)) for first in orders}
        return next(iter(deficits)) if len(deficits) == 1 else "待核"
    return check([outcome(22000, None), outcome(23000, True), outcome(23000, False),
                  outcome(23000, None), outcome(23000, True, False)], [9, 0, 9, "待核", "禁止"])


def floors():
    def settle(receipt, gain=7, threshold=-10, team_floor=0):
        a = -10
        if any(v is not None and (type(v) is not int or v < 0) for v in (receipt, gain)):
            return "冲突"
        if receipt is not None and not 0 <= receipt <= -a - 1:
            return "冲突"
        if gain is None:
            return a, None, None, "否" if a < threshold else "待核"
        possible = range(10) if receipt is None else [receipt]
        scenarios = [(r + gain, r + gain + a) for r in possible]
        votes = {a >= threshold and b >= 0 and c >= team_floor for b, c in scenarios}
        result = "过" if votes == {True} else "否" if votes == {False} else "待核"
        return a, *([None, None] if receipt is None else scenarios[0]), result
    check(settle(9), (-10, 16, 6, "过"))
    check(settle(9, team_floor=7)[-1], "否")
    check(settle(9, threshold=-8)[-1], "否")
    check(settle(None, gain=None, threshold=-8), (-10, None, None, "否"))
    for receipt in (10, True, 8.5, -1):
        check(settle(receipt), "冲突")
    return check([settle(r) for r in (0, None, 3, 2)],
                 [(-10, 7, -3, "否"), (-10, None, None, "待核"),
                  (-10, 10, 0, "过"), (-10, 9, -1, "否")])


def relay(lo, hi):
    if any(t is not None and (type(t) is not int or t < 0) for t in (lo, hi)):
        return "冲突"
    if None not in (lo, hi) and lo > hi:
        return "冲突"
    if lo is not None and lo > 25000:
        return "迟"
    if hi is not None and hi <= 25000:
        return "保证"
    return "待核"


def handover():
    check([relay(*pair) for pair in [(24000, 25000), (24000, 29000), (26000, 28000),
                                     (None, 25000), (26000, None), (24000, None), (25001, 25000)]],
          ["保证", "待核", "迟", "保证", "迟", "待核", "冲突"])
    def margin(signal, free):
        return 30000 - 4000 - max(signal, free)
    check([margin(20000, t) for t in [20000, 26000, 26001]], [6000, 0, -1])
    accepted = 0
    for agree, receipt, cover, signal, free, reserve, exit_ok in product(
            (False, True), (None, 19000, 20000, 20001), (29999, 30000, 35000),
            (26000, 26001), (26000, 26001), (3, 4), (True, False)):
        ok = (agree and receipt is not None and receipt <= 20000 and cover >= 30000
              and margin(signal, free) >= 0 and reserve >= 4 and exit_ok)
        expected = (agree and receipt in (19000, 20000) and cover != 29999
                    and signal == free == 26000 and reserve == 4 and exit_ok)
        accepted += check(ok, expected)
    return check(accepted, 4)


def cancellation():
    """一组状态见证。已受理同体取回执，重放不能让旧卡重新生效。"""
    book, active, approved = 6, False, {}
    west, east, cash = 0, 20, 100
    def commit(key, body, expect, granted=True, abort=False):
        nonlocal active, west, book
        if not granted:
            return "UNAVAILABLE"
        if type(body) is not int or body <= 0:
            return "INVALID"
        if key in approved:
            existing, receipt = approved[key]
            return receipt if existing == (body, expect) else "KEY_CONFLICT"
        if expect != book:
            return "STALE"
        if abort:
            return "未提交"
        active, west, book = True, body, book + 1
        approved[key] = (body, expect), book
        return book
    check(commit("a", True, 6), "INVALID")
    check(commit("a", 0, 6), "INVALID")
    check(commit("a", 60, 6, abort=True), "未提交")
    check((book, active, cash - west - east, len(approved)), (6, False, 80, 0))
    check(commit("a", 60, 6), 7)
    check(commit("b", 60, 6), "STALE")
    check(commit("a", 50, 6), "KEY_CONFLICT")
    balances = [cash - west - east]
    cash, west = cash - 10, west - 10
    balances.append(cash - west - east)
    for _ in range(2):
        if active:
            active, west, book = False, 0, book + 1
        balances.append(cash - west - east)
    check(commit("a", 60, 6), 7)
    check(commit("a", 60, 6, granted=False), "UNAVAILABLE")
    check((active, book, cash, east), (False, 8, 90, 20))
    def can_reassign(repeated, released_at, travel, needed_at):
        return (repeated and released_at is not None and travel is not None
                and released_at + travel <= needed_at)
    for repeat, release, travel in product([False, True], [None, 32000], [None, 0, 1]):
        check(can_reassign(repeat, release, travel, 32000), repeat and release == 32000 and travel == 0)
    return check(balances, [20, 20, 70, 70])


def delay():
    def can_read(now, got, published=True, prior=True, permit=True):
        return published and prior and permit and now >= max(0 + 100000, got) + 5000
    trials = [(104999, 100000), (105000, 100000), (105000, 103000), (108000, 103000),
              (108000, 103000, False), (108000, 103000, True, False), (108000, 103000, True, True, False)]
    return check([can_read(*trial) for trial in trials], [False, True, False, True, False, False, False])


def fixtures():
    page = (BASE / "13B4-team.md").read_text()
    table = [line.strip("|").split("|") for line in page.splitlines() if re.match(r"^\|[1-4] 对 ", line)]
    check([len(line) for line in table], [5] * 4)
    check([line[0][0] for line in table], list("1234"))
    check(all(cell.strip() for line in table for cell in line), True)
    # 复算共同窗口及替换丁的受影响范围，其余职责与赛务检查按表手验。
    def common(delta):
        return max(0, min(745, 752) - max(730, 740 + delta))
    check([common(delta) - 4 for delta in (0, 1, 2)], [1, 0, -1])
    check([max(0, min(745000, 752000) - max(730000, 740000 + ms))
           for ms in (999, 1000, 1001)], [4001, 4000, 3999])
    changed = {group for group in ("甲乙", "丙丁", "甲乙丙丁") if "丁" in group}
    check(changed, {"丙丁", "甲乙丙丁"})
    # 仅核矩阵基数与独立条件，不把其他格计作自动测试。
    return sum(len(line[1:]) for line in table)


def individual_cards():
    """仅验证指定模拟输入的个人投影。赛后核验另立用途。"""
    def present(local_side, addressed, heard, sent):
        if not addressed or not heard:
            return local_side, "守本侧", "未听见"
        return local_side, "守本侧", "已回" if sent else "未回"

    def receive(at, order=None, covered=True, correct=True):
        if not covered:
            return "待核"
        if not correct or at is None:
            return "未及时"
        if type(at) is not int or at < 711000:
            return "冲突"
        if at in (711000, 712000) and order is None:
            return "待核"
        if at == 711000 and order is False:
            return "冲突"
        return "及时" if at < 712000 or (at == 712000 and order is True) else "未及时"

    outcomes = [((711999,), "及时"), ((712001,), "未及时"), ((None,), "未及时"),
                ((712000,), "待核"), ((712000, True), "及时"), ((712000, False), "未及时"),
                ((711999, None, False), "待核"), ((711999, None, True, False), "未及时"),
                ((710999,), "冲突"), ((711000,), "待核"), ((True,), "冲突")]
    totals = {"左": set(), "右": set()}
    support = 0
    for side, (args, want), safe in product(totals, outcomes, (True, False, None)):
        # 只把本人前缀交两翼，检查复述送达、错件、丢件不改变两翼动作。
        flanks = tuple(present(own, own == side, own == side, own == side) for own in totals)
        totals[side].add(flanks)
        timely = check(receive(*args), want)
        actual = side if timely == "及时" and safe is True else "保家"
        check(actual, side if safe is True and args in [(711999,), (712000, True)] else "保家")
        support += int(actual != "保家")
    for side in totals:
        check(len(totals[side]), 1)
        check(present(side, True, True, False), (side, "守本侧", "未回"))
    check([750000 - (712000 + 2000 + travel) for travel in (36000, 36001)], [0, -1])
    return check((len(outcomes) * len(totals) * 3, support), (66, 4))


def mutations():
    """同刻先序、非法类型、取消争用及前版回执。"""
    for v in (0.0, True, -1):
        check(relay(v, 25000), "冲突")
        try:
            joint([("W", v, 32000, "ABCD")], 4)
        except ValueError:
            continue
        raise AssertionError("错形时点进入占用")
    def net_differences(ordered):
        result = set()
        for events in permutations([4, 5, "cut"]):
            if ordered and events.index(5) < events.index(4):
                continue
            result.add(sum(events[:events.index("cut")]) + 7 - 10)
        return result
    check(net_differences(False), {-3, 1, 2, 6})
    check(net_differences(True), {-3, 1, 6})
    check(max(net_differences(False)) - 7, -1)
    # 每次从三人已经复述且处于核准态的协作簿开始。
    for actions in permutations(("freeze", "cancel")):
        current, state, receipts = 9, "核准", {}
        def issue(action, key, version, permitted=True):
            nonlocal current, state
            if not permitted:
                return "UNAVAILABLE"
            scoped = (action, key)
            if scoped in receipts:
                original, at = receipts[scoped]
                return at if (action, version) == original else "KEY_CONFLICT"
            if version != current:
                return "STALE"
            if state == "已撤" or (action == "freeze" and state != "核准"):
                return "BLOCKED"
            state = "冻结" if action == "freeze" else "已撤"
            current += 1
            receipts[scoped] = ((action, version), current)
            return current
        first, second = actions
        check(issue(first, "a", 9), 10)
        check(issue(second, "b", 9), "STALE")
        check(issue(second, "c", 10), 11 if second == "cancel" else "BLOCKED")
        check(issue(first, "a", 9), 10)
        check(issue(first, "a", 10), "KEY_CONFLICT")
        check(issue(first, "a", 9, False), "UNAVAILABLE")
        check(issue("freeze", "d", current), "BLOCKED")
        check(state, "已撤")
    return "时点校型、分批及两种撤案顺序符合"


if __name__ == "__main__":
    print(json.dumps({"第三轮": mutations(), "B03": tree(), "AC087": solo(), "AC090": riders(),
                      "AC091": payment(), "AC092": floors(), "AC093/094": handover(),
                      "撤案": cancellation(), "E6.03": delay(), "AC095表格": fixtures(),
                      "AC098本人动作": individual_cards()},
                     ensure_ascii=False, indent=2))
