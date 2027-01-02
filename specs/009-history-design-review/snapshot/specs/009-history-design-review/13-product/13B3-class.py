"""009 r1 T092. K04/K05 纸面题独立复算。只接已核合成输入，无服务或产品写入。"""
import json
from fractions import Fraction
from itertools import product
from pathlib import Path

WIKI = Path(__file__).resolve().parents[1] / "12-wiki-data"


def check(observed, expected):
    if type(observed) is not type(expected) or observed != expected:
        raise AssertionError((observed, expected))


def verdict(points, strict=False):
    """S/F/U。旧三项需齐件，完成/恢复新规与两线合判允许硬否决。"""
    if "F" in points and (strict or "U" not in points):
        return "F"
    return "U" if "U" in points else "S"


def timing(a, b):
    delta = [None if t is None else due - t for t, due in ((a, 160000), (b, 155000))]
    grades = ["U" if d is None else "S" if d > 0 else "F" for d in delta]
    return (*delta, verdict(grades, strict=True))


def evidence(rows, start, stop, seat, audience):
    return [key for key, who, event, receipt, allow, _ in rows if who == seat
            and start <= event <= receipt <= stop and set(audience) <= set(allow)]


def ancestry(graph, keys):
    found, gaps = set(), set()

    def visit(key, path):
        if key in path or key not in graph:
            gaps.add(key)
            return
        found.add(key)
        for upstream in graph[key]:
            visit(upstream, path | {key})

    for root in keys:
        visit(root, set())
    return found, gaps


def exposure(graph, candidate, histories, covered=True):
    wanted, missing = ancestry(graph, [candidate])
    seen, gaps = ancestry(graph, histories)
    incomplete = bool(missing or gaps) or covered is not True
    return ("已见" if wanted & seen else "待核" if incomplete else "未见", incomplete)


def barriers(rooms, answers, signatures, closed, *, roster, present=True, eligible=True,
             allowed=True, opened=True, host=True, reveal=True, ended=False):
    """房间及原答均已限定在同活动、轮和题版。逐项改变一个条件。"""
    if (ended is not False or opened is not True or present is not True
            or rooms != roster or not roster
            or any(not names or len(names) != len(set(names)) for names in roster.values())):
        return "停用"
    if any(flag is not True for flag in (eligible, allowed, host, reveal)):
        return "停揭"
    slots = {(r, name) for r, names in roster.items() for name in names}
    people = {name for _, name in slots}
    if len(answers) != len(people) or {name for name, _ in answers} != people:
        return "等原答"
    ids = dict(answers)
    if len(set(ids.values())) != len(people) or not all(ids.values()):
        return "原答冲突"
    required = {(r, name, ids[name]) for r, name in slots}
    if len(signatures) != len(required) or set(signatures) != required:
        return "等确认"
    if len(closed) != len(roster) or set(closed) != set(roster):
        return "等锁房"
    return "统一揭晓"


def attempt(record, account, key, value, *, before=True, ended=False, right=True, prior=()):
    """记录为一个已核空间、题版和轮次的集合。演算只含两个人。"""
    person = {"甲旧号": "甲", "甲新号": "甲", "乙号": "乙"}.get(account, account)
    if right is not True or person not in {"甲", "乙"} or type(ended) is not bool:
        return "UNAVAILABLE"
    if ended:
        return "结束"
    if key in prior:
        return "旧轮"
    if type(value) is not int or not 0 <= value <= 100:
        return "INVALID"
    if person in record:
        return "REPLAY" if record[person] == (key, value) else "KEY_CONFLICT"
    if key in {k for k, _ in record.values()}:
        return "KEY_CONFLICT"
    if before is not True:
        return "到期"
    record[person] = (key, value)
    return "COMMIT"


def decide(votes, same_rule=True):
    if same_rule is not True:
        return "另立题版"
    people = {}
    for signer, decision in votes:
        person = "评一" if signer == "评一副" else signer
        if person not in {"评一", "评二", "评三"} or type(decision) is not bool:
            return "U"
        if person in people and decision != people[person]:
            return "U"
        people[person] = decision
    if not {"评一", "评二"} <= people.keys():
        return "U"
    known = people["评一"] if people["评一"] == people["评二"] else people.get("评三")
    return "U" if known is None else "S" if known else "F"


def profile(slots):
    s, f, u = [slots.count(letter) for letter in "SFU"]
    n, e = s + f, s + f + u
    return (Fraction(s, n) if n else None, Fraction(n, e) if e else None,
            (Fraction(s, e), Fraction(s + u, e)) if e else None, len(slots) - e)


def personal():
    check([max(0, min(160000, 155000) - max(start, 144000))
           for start in (140000, 155000)], [11000, 0])
    check([due - 149000 for due in (160000, 155000)], [11000, 6000])
    check([160000 - cap - 1 for cap in (3000, 6000)], [156999, 153999])
    check([160000 - 159000, 146000 - 144000, 162000 - 148000], [1000, 2000, 14000])
    check(timing(162000, 152000), (-2000, 3000, "F"))
    check(timing(None, 152000), (None, 3000, "U"))
    check(timing(162000, None), (-2000, None, "F"))
    check(timing(None, None), (None, None, "U"))
    for a in (159500, 159999, 160000, 160001):
        check(timing(a, 152000)[2], "S" if a <= 159999 else "F")
    check(timing(155000, 152000)[2], "S")
    check(timing(151000, 154000)[2], "S")
    check(timing(151000, 155000)[2], "F")
    for submitted in (True, False):
        first = {}
        if submitted:
            check(attempt(first, "甲", "a-1", 70), "COMMIT")
        check(attempt(first, "甲", "a-2", 71, ended=True), "结束")
        check(len(first), int(submitted))
    print("AC005/080/081 交 11000 ms，距限 11000/6000，A −2000 B +3000，撤 A 待核，等时失败")


def classroom():
    rooms = {"甲房": ["甲"], "乙房": ["乙"]}
    for first, second in (("甲", "乙"), ("乙", "甲")):
        for abandon in (False, True):
            record, signed, closed = {}, [], []
            for person in (first, second):
                room, key = person + "房", "答" + person
                if abandon and person == second:
                    check(attempt(record, person, key, 70, ended=True), "结束")
                    check(barriers(rooms, [], signed, closed, roster=rooms, ended=True), "停用")
                    check(len(record), 1)
                    other = {}
                    check(attempt(other, first, "个人", 70), "COMMIT")
                    check(len(record), 1)
                    check(barriers(rooms, [], [], [], roster=rooms), "等原答")
                    new = {}
                    prior = [row[0] for row in record.values()]
                    check(attempt(new, first, "答" + first, 70, prior=prior), "旧轮")
                    for p in (first, second):
                        check(attempt(new, p, "重答" + p, 70, prior=prior), "COMMIT")
                    renewed = [(p, row[0]) for p, row in new.items()]
                    check(barriers(rooms, renewed, signed, closed, roster=rooms), "等确认")
                    confirms = [(p + "房", p, ref) for p, ref in renewed]
                    check(barriers(rooms, renewed, confirms, list(rooms), roster=rooms), "统一揭晓")
                    break
                check(attempt(record, person, key, 70), "COMMIT")
                signed.append((room, person, key))
                closed.append(room)
                answers = [(p, entry[0]) for p, entry in record.items()]
                check(barriers(rooms, answers, signed, closed, roster=rooms),
                      "等原答" if person == first else "统一揭晓")
    print("AC082/083 甲乙互换，早揭被拦，齐后统一揭晓，放弃旧轮各留 1 份，新轮两份均重交")


def cross_room():
    x = json.loads((WIKI / "transfer.json").read_text(encoding="utf-8"))
    check((x["class_space"], x["activity"], x["item"], x["paper"], x["rule_edition"]),
          ("乙校", "lesson-6", "c-17", 1, "G1-std/7"))
    check(x["rooms"], {"R1": ["甲", "乙"], "R2": ["乙"]})
    history = {p: set().union(*(x["seen"][a] for a in accounts))
               for p, accounts in x["aliases"].items()}
    check({p for p in history if history[p].intersection(x["roots"])}, {"甲"})
    rows = x["evidence"]
    args = x["seat_since_ms"], x["cutoff_ms"], x["subject"], x["team"]
    check(evidence(rows, *args), ["时限", "可动"])
    rows[0][-1], rows[-1][-1] = "更早一次末见改变", "换终局"
    check(evidence(rows, *args), ["时限", "可动"])
    rows[2][3] += 1
    check(evidence(rows, *args), ["时限"])
    record = {}
    for name, topic, edition, key, signal, choice, confidence in x["answers"]:
        check((topic, edition), ("c-17", 1))
        check(attempt(record, name, key, confidence), "COMMIT")
    for who, key, value, want in [("甲旧号", "pa", 75, "REPLAY"),
                                   ("乙号", "pb", 40, "REPLAY"),
                                   ("乙", "pb", 41, "KEY_CONFLICT"),
                                   ("乙", "pc", 40, "KEY_CONFLICT"),
                                   ("乙", "pb", True, "INVALID")]:
        check(attempt(record, who, key, value), want)
    check(attempt({}, "甲", "pa", 75, before=False), "到期")
    for token in (False, 1, "true", None):
        check(attempt(record, "甲", "pa", 75, right=token), "UNAVAILABLE")
        check(attempt({}, "甲", "pa", 75, before=token), "到期")
    check(attempt(record, "甲新号", "pa", 75), "REPLAY")
    check(attempt({}, "未映射", "pa", 75), "UNAVAILABLE")
    check(attempt({"甲": ("pa", 75)}, "乙", "pa", 75), "KEY_CONFLICT")
    check(record, {"甲": ("pa", 75), "乙": ("pb", 40)})
    answers = [(p, entry[0]) for p, entry in record.items()]
    first = [(r, p, k) for space, r, p, t, v, state, k in x["assignments"]
             if (space, t, v, state) == ("乙校", "c-17", 1, "locked")]
    signed = first + [("R1", "乙", "pb")]
    roster = x["rooms"]
    locked = [r for r, state in x["room_states"].items() if state == "locked"]
    both = list(roster)
    check(barriers(roster, answers, first, locked, roster=roster), "等确认")
    check(barriers(roster, answers, signed, locked, roster=roster), "等锁房")
    check(barriers(roster, answers, signed, both, roster=roster), "统一揭晓")
    for altered in ({"R2": ["乙"]}, {"R1": ["甲"], "R2": ["乙"]}):
        check(barriers(altered, answers, signed, both, roster=roster), "停用")
    for bad in (first + [("R1", "乙", "pa")], signed + signed[:1]):
        check(barriers(roster, answers, bad, both, roster=roster), "等确认")
    for bad in (answers[:1], answers + answers[:1]):
        check(barriers(roster, bad, signed, both, roster=roster), "等原答")
    for flag in ("host", "allowed", "eligible", "reveal"):
        for value in (False, 1, "true", None):
            check(barriers(roster, answers, signed, both, roster=roster, **{flag: value}), "停揭")
    for bad in ({}, {"R0": []}, {"R1": ["甲", "甲"]}):
        check(barriers(bad, [], [], [], roster=bad), "停用")
    check(barriers(roster, answers, signed, both + both, roster=roster), "等锁房")
    check(barriers(roster, answers, signed, both, roster=roster, present=False), "停用")
    print("AC084 lesson-6 公共 2→1 项，原答 2，确认 2→3，锁房 1→2，删房错签均不揭")


def appeal_and_exposure():
    graph = json.loads((WIKI / "12C-roots.json").read_text(encoding="utf-8"))["parents"]
    for history in ("bankB/q9", "FG-03/A", "FG-02/A"):
        check(exposure(graph, "FG-02/B", [history]), ("已见", False))
    check(exposure(graph, "FG-01", ["bankB/multi"]), ("已见", False))
    check(exposure(graph, "FG-01", ["FG-02/B"]), ("未见", False))
    check(exposure(graph, "FG-04/A", ["bankB/q9"]), ("未见", False))
    for missing in (False, 1, None):
        check(exposure(graph, "FG-04/A", ["bankB/q9"], missing), ("待核", True))
    check(exposure(graph, "FG-02/B", ["bankB/q9", "未知"]), ("已见", True))
    check(exposure({"x": ["x"]}, "x", []), ("待核", True))
    for n, counts in ((3, [1, 7, 19]), (2, [1, 5, 3])):
        table = [verdict(row, n == 2) for row in product("SFU", repeat=n)]
        check([table.count(label) for label in "SFU"], counts)
    first = [("评一", True)]
    split = first + [("评二", False)]
    for signature in (("评一副", True), ("作者", True), ("甲", True),
                      ("评一", False), ("评二", 1)):
        check(decide(first + [signature]), "U")
    check(decide(split), "U")
    check(decide([("评一副", True), ("评二", True)]), "S")
    check(decide(first + [("评二", True)]), "S")
    check(decide(split + [("评三", True)], False), "另立题版")
    for final, label in ((True, "S"), (False, "F")):
        check(decide(split + [("评三", final)]), label)
    day = 86400000
    check([0 <= t < day for t in (day - 1, day)], [True, False])
    check([7 * day <= t <= 14 * day for t in (7 * day, 14 * day, 14 * day + 1)],
          [True, True, False])
    half = Fraction(1, 2)
    check(profile("SU"), (1, half, (half, 1), 0))
    check(profile("S-"), (1, 1, (1, 1), 1))
    check(profile("SF"), (half, 1, (half, half), 0))
    check(profile("SS"), (1, 1, (1, 1), 0))
    check(profile("--"), (None, None, None, 2))
    check(profile("UU"), (None, 0, (0, 1), 0))
    print("AC085/086 同源已见，缺覆盖待核，票分歧 U 覆盖 1/2，裁决达标率 2/2 或 1/2")


def return_to_review():
    """AC101 在受托快照内以同题的两份真实尝试区分原行和他行。
    此处只验返回目标和业务状态。焦点、详情可见等须同次实走。
    """
    row = ("甲", "教学", "甲席", "X06-AB", 1, 1, "答1", "继续复习")
    sibling = row[:6] + ("答2", row[-1])

    def back(visible, prior, phase, *, personal=True, question=True, same_request=True):
        if same_request is not True:
            return "丢弃", None, ()
        if personal is not True:
            return "清个人层", None, ()
        if question is not True or phase in {"放弃", "换轮", "终止"}:
            return "学习记录", None, ()
        if phase == "未交":
            return "确认退出", None, ()
        if phase != "已揭":
            return "训练受限", None, ()
        # JSON 类型有别。先区分 1 和 true，再匹配。原行必须唯一。
        def canonical(item):
            return json.dumps(item, ensure_ascii=False, allow_nan=False)
        keys = [canonical(item) for item in visible]
        if keys.count(canonical(row)) != 1:
            return "学习记录", None, ()
        open_rows = tuple(item for item in visible
                          if keys.count(canonical(item)) == 1 and
                          (canonical(item) == canonical(row)
                           or canonical(item) in {canonical(r) for r in prior}))
        return "S02", row, open_rows

    other_version = row[:4] + (2,) + row[5:]
    bool_version = row[:4] + (True,) + row[5:]
    for prior in ((), (row,), (sibling,)):
        for visible in ((row, sibling), (sibling, row)):
            active = visible if sibling in prior else (row,)
            check(back(visible, prior, "已揭"), ("S02", row, active))
            check(back(visible, prior, "已揭", personal=False), ("清个人层", None, ()))
            check(back(visible, prior, "已揭", question=False), ("学习记录", None, ()))
            check(back(visible, prior, "已揭", same_request=False), ("丢弃", None, ()))
            for phase, result in (("未交", "确认退出"), ("已锁", "训练受限"),
                                  ("放弃", "学习记录"), ("换轮", "学习记录"), ("终止", "学习记录")):
                check(back(visible, prior, phase), (result, None, ()))
        for stale in ((sibling,), (other_version,), (bool_version,), (row, row)):
            check(back(stale, prior, "已揭"), ("学习记录", None, ()))
    print("AC101 同题两行、三种展开、两种排序，改轮或放弃不续交，失权不还原")


def approval_domains():
    """F1 合成独立授权题。仅作依赖重建，结果按各自读者核查。"""
    for state in product((False, True), repeat=9):
        common, receipt, observation, practice, task, breach, arrive, place, good_site = state
        # 各授权范围单独计算。时间、地点与比较不由练习许可授予。
        current = common and receipt and task
        permitted = ("最晚何时启动？还缺什么离岗依据？", "回查") if current and practice else ()
        audit = 1512000 - 1510000 if common and receipt and observation else None
        terminal = 1582000 if common and arrive and good_site else None
        where = "东门内侧" if terminal and place else None
        plan_diff = terminal - 1560000 if terminal and task else None
        breach_diff = terminal - 1570000 if terminal and breach else None
        check(bool(permitted), all(state[i] for i in (0, 1, 3, 4)))
        check(audit, 2000 if all(state[:3]) else None)
        check(where, "东门内侧" if common and all(state[6:]) else None)
        check(plan_diff, 22000 if all(state[i] for i in (0, 4, 6, 8)) else None)
        check(breach_diff, 12000 if all(state[i] for i in (0, 5, 6, 8)) else None)
    print("F1 512 组授权与地点变体，原观察不进入练习，两差分别核证")


if __name__ == "__main__":
    personal()
    classroom()
    cross_room()
    appeal_and_exposure()
    return_to_review()
    approval_domains()
