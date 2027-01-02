"""11D1④ 仅纸上推演。本件自含练习，数字不是线上实测。"""
import json
import hashlib
import re
from fractions import Fraction as Q
from itertools import product


def check(ok, why):
    if not ok:
        raise ValueError(why)


# G3 旧题。短码分别代表已核对的题和具名答项，不推测旧题未给的业务内容。
ENTRIES = (("a", "操作", "12"), ("b", "操作", "1"), ("c", "协同", "12"),
           ("d", "协同", "1"), ("e", "知识", "1"), ("f", "操作", "1"),
           ("g", "知识", "1"), ("a", "操作", "12"))
# 从 evolution 第六节反向列书面基准，另预登记海战为必看层。
FRAME = {"操作": {"a": "12", "b": "1", "f": "1"}, "协同": {"c": "12", "d": "1"},
         "知识": {"e": "1", "g": "1"}, "海战": {}}
FIRST = {"a1": "h1", "a2": "h2", "b1": "h3", "c1": "h4", "e1": "h5"}
SECOND = dict(FIRST, c2="h6")
THIRD = {k: v for k, v in SECOND.items() if k != "a2"}


def coverage(evidence, entries=ENTRIES):
    clauses = {}
    for key, group, parts in entries:
        check(clauses.setdefault(key, (group, parts)) == (group, parts), "异义重键")
    check(clauses == {k: (g, p) for g in FRAME for k, p in FRAME[g].items()}, "题册不符")
    needs = {k: tuple(k + x for x in p) for k, (_, p) in clauses.items()}
    check(set(evidence) <= set().union(*map(set, needs.values())), "错题")
    check(all(type(x) is str and x for x in evidence.values()), "缺证")
    gaps = {k: [x for x in ids if x not in evidence] for k, ids in sorted(needs.items())}
    done = "".join(k for k in sorted(gaps) if not gaps[k])
    raw = {g: (sum(k in done for k in group), len(group)) for g, group in FRAME.items()}
    active = {g: Q(a, b) for g, (a, b) in raw.items() if b}
    return dict(done=done, ratio=f"{len(done)}/{len(gaps)}",
                groups={g: f"{a}/{b}" if b else None for g, (a, b) in raw.items()},
                weakest=[g for g in active if active[g] == min(active.values())],
                weighted=None, gaps=gaps, evidence=dict(sorted(evidence.items())))


def rejects(function, *args):
    try:
        function(*args)
    except ValueError as problem:
        return str(problem)
    raise AssertionError("破坏未检出")


def source():
    # r19 原结构 X06.b 的 inputs、output 原文。另从正文拆触发词。
    original = ("P05.3", "P05.4", "P15.2")
    goal = "按截止时间对照多线操作与恢复反馈，有本人轨迹时另查 P06.1 辨识证据与 P06.5 镜头复访"
    trigger, body = goal.split("另查")
    check(trigger.endswith("有本人轨迹时"), "须回源重判条件")
    textual = re.findall(r"P[0-9]{2}\.[0-9]+", body)
    # 承接 11B2-X01 的实判，不从结构的 inputs 自产完整答案。
    ports = {"P05.3": "必", "P05.4": "必", "P15.2": "必", "P06.1": "条", "P06.5": "条"}
    check(({k: "必" for k in original} | {k: "条" for k in textual}) == ports, "分工未合")
    only_inputs = set(original)
    diff = sorted(ports.keys() - only_inputs)
    check(diff == ["P06.1", "P06.5"], "正文漏读")
    # 一方和另一方都交三个键，交集或并集比较都查不到。
    return dict(agreed=len(only_inputs), missed=diff, track=True,
                repaired=list(ports), frameLoss=rejects(coverage, FIRST, ENTRIES[:6]),
                changed=rejects(coverage, FIRST, ENTRIES + (("a", "操作", "1"),)))


def pair(refs, preds):
    """同一窗的合成练习。穷举以便人工校验，不是线上匹配器。"""
    candidates = []
    for choice in product([None, *sorted(preds)], repeat=len(refs)):
        pairs = [(r, p) for r, p in zip(sorted(refs), choice) if p is not None]
        if len({p for _, p in pairs}) != len(pairs):
            continue
        if all(refs[r][0] == preds[p][0] and abs(refs[r][1]-preds[p][1]) <= 1
               for r, p in pairs):
            error = sum(abs(refs[r][1]-preds[p][1]) for r, p in pairs)
            candidates.append((-len(pairs), error, pairs))
    return min(candidates)[-1]


# 每行一独立局一窗。三册分持，入样概率、独立参考、实际报告均与行号绑定。
PLAN = {"I": ("命中", "1/2"), "J": ("无命中", "1/4"), "K": ("未扫", "1/2"),
        "L": ("命中", "1"), "M": ("无命中", "1/4"), "N": ("命中", "1")}
BLIND = {"I": {"a": ("A", 12), "b": ("A", 14), "c": ("B", 17)},
         "J": {"d": ("B", 11)}, "K": {"e": ("A", 18)},
         "L": None, "M": {}, "N": {}}
REPORT = {"I": {"i": ("A", 13), "j": ("A", 11), "k": ("A", 11), "l": ("C", 17)},
          "J": {}, "K": {}, "L": {"m": ("A", 10)}, "M": {}, "N": {"n": ("C", 19)}}


def count(plan, refs, predictions):
    packet = json.dumps([plan, refs, predictions], sort_keys=True).encode()
    # 预封本练习六窗，避免改动字典同时影响两侧。
    check(hashlib.sha256(packet).hexdigest() ==
          "cd79f5644922f51fc2c822fe7c981e4ec2baae2617bdc2658fa3064f5045733d", "封存三册不合")
    check(plan == PLAN and refs == BLIND and predictions == REPORT, "封存三册不合")
    totals = [0] * 4
    rows = {}
    for key, (state, pi) in sorted(plan.items()):
        ref, pred = refs[key], predictions[key]
        check((state == "命中") == bool(pred), "状态互斥")
        pairs = pair(ref, pred) if ref is not None else []
        tp = len(pairs)
        row = [tp, len(ref)-tp, len(pred)-tp, 0] if ref is not None else [0, 0, 0, len(pred)]
        weight = 1/Q(pi)
        totals = [a + b*weight for a, b in zip(totals, row)]
        rows[key] = dict(group=state, pi=pi, pairs=pairs, raw=row, unknown=ref is None)
    tp, fn, fp, u = totals
    return dict(rows=rows, expanded=list(map(str, totals)),
                recall=str(tp/(tp+fn)) if tp+fn else None,
                wrong=str(fp/(tp+fp)) if tp+fp else None,
                block=bool(fp or u))


def audit():
    result = count(PLAN, BLIND, REPORT)
    check(result["expanded"] == ["4", "8", "5", "1"] and result["block"], "抽检漏记")
    check(result["rows"]["I"]["pairs"] == [("a", "j"), ("b", "i")], "重复配对")
    return dict(result, missing=rejects(count, PLAN, dict(BLIND, J={}), REPORT),
                shifted=rejects(count, PLAN, dict(BLIND, M=BLIND["J"], J={}), REPORT))


def bill(limit, milliseconds, first, allow=True):
    # 11C3 的要求双发、原发明确未受理不收费时方可重试的单包。
    check(type(limit) is int and type(milliseconds) is int and type(allow) is bool, "预算错形")
    if limit < 280 or milliseconds < 4100:
        return dict(sends=0, paid=0, pending=0, delivered=0)
    if first == "未知":
        return dict(sends=1, paid=0, pending=140, delivered=0)
    check(first == "未受理无费", "错回执")
    if not allow:
        return dict(sends=1, paid=0, pending=0, delivered=0)
    # 第二发交回同发次的同一张实单两遍，60 输入、15 输出。
    receipts = [("request/2", 60, 15)] * 2
    actual = {}
    for serial, a, b in receipts:
        check(actual.setdefault(serial, (a, b)) == (a, b), "争议")
    return dict(sends=2, paid=sum(a+3*b for a, b in actual.values()),
                pending=0, delivered=len(actual))


def cost():
    results = [bill(279, 4100, "未知"), bill(280, 4099, "未知"),
               bill(280, 4100, "未知"), bill(280, 4100, "未受理无费", False),
               bill(280, 4100, "未受理无费")]
    check([r["sends"] for r in results] == [0, 0, 1, 1, 2], "不当发送")
    check(results[2]["pending"] == 140 and results[-1]["paid"] == 105, "成本")
    return results


def read_frame(evidence):
    # 从 FRAME 建逆查，覆盖计算从 ENTRIES 正取后核 FRAME。每题保留空查的确切键，以及可用票号。
    return {k: {k+s: evidence.get(k+s) for s in parts}
            for group in FRAME.values() for k, parts in group.items()}


def transition(before, after, broken=False):
    old = read_frame(before)
    index = {s: q for q, row in old.items() for s, v in row.items() if v or not broken}
    delta = {s for s in before.keys() | after.keys() if before.get(s) != after.get(s)}
    touch = {index[s] for s in delta if s in index}
    new = dict(old)
    for q in touch:
        new[q] = {s: after.get(s) for s in old[q]}
    full = coverage(after)
    # 逐题逐项，包括合法未命中。检查不是只比较总数。
    expected = {k: {k+s: full["evidence"].get(k+s) for s in parts}
                for k, _, parts in ENTRIES}
    check(new == expected, "用票或空查错")
    done = "".join(k for k in sorted(new) if all(new[k].values()))
    check(done == full["done"], "内容结论不符")
    return dict(touched=sorted(touch),
                retain=sorted(old.keys()-touch),
                change={k: [old[k], new[k]] for k in sorted(touch)}, done=done,
                full_agrees=True)


def rebuild():
    replaced = dict(THIRD, a2="h7")
    changed = dict(replaced, c2="h8")
    paths = [transition(FIRST, SECOND), transition(SECOND, THIRD),
             transition(THIRD, replaced), transition(replaced, changed)]
    check([p["touched"] for p in paths] == [["c"], ["a"], ["a"], ["c"]], "增量")
    check([p["done"] for p in paths] == ["abce", "bce", "abce", "abce"], "重算")
    # 候选新票另经复核。以下读请求只判本用途的附加条件，其余握手已过。
    def read(ticket, generation, fresh, right, review):
        if ticket == "h2" or generation <= 2 or not (fresh and right and review):
            return "不可用"
        return "可读" if ticket == "h7" and generation == 3 else "不可用"
    result = [read(t, g, True, True, True) for t, g in (("h2", 2), ("h2", 3), ("h7", 2))]
    result += [read("h7", 3, *flags) for flags in
               ((False, True, True), (True, False, True), (True, True, False),
                (True, True, True))]
    check(result == ["不可用"]*6 + ["可读"], "越权恢复")
    return dict(paths=paths, probe=rejects(transition, FIRST, SECOND, True), read=result)


def scout(answers, elapsed, reserve, fallback):
    # 旧阶段两格六秒题，游戏毫秒；只核查证及送达。完备须逐格为外、短或守。
    hard, gaps = [], []
    if type(elapsed) is not int or not 0 <= elapsed < 2**63:
        gaps.append("时限")
    elif elapsed > 6000:
        hard.append("超期")
    if type(reserve) is not int or not -2**63 <= reserve < 2**63:
        gaps.append("成本")
    elif reserve < 0:
        hard.append("超预算")
    if type(fallback) is not bool:
        gaps.append("退路")
    elif fallback is False:
        hard.append("无退路")
    ready = (type(answers) in (tuple, list) and len(answers) == 2 and
             all(type(a) is str and a in ("外", "短", "守") for a in answers))
    if not ready:
        gaps.append("改判")
    status = ("排除" if hard else "不查" if ready and answers[0] == answers[1]
              else "待核" if gaps else "候选")
    return status, hard, gaps


def regression():
    rows = [scout(x, 4000, 0, True) for x in
            [("外", "外"), ("外", "短"), ("外", None), (None, None), ()]]
    rows += [scout(("外", "短"), 4000, -1, b) for b in (True, False, None)]
    check([v[0] for v in rows] == ["不查", "候选"]+["待核"]*3+["排除"]*3, "旧退回")
    check(rows[-2][1] == ["超预算", "无退路"] and rows[-1][2] == ["退路"], "吞并")
    same, switch = ("外", "外"), ("外", "短")
    check(scout(same, 4000, 0, None) == ("不查", [], ["退路"]), "同选优先")
    check(scout(same, 6001, -1, None) == ("排除", ["超期", "超预算"], ["退路"]), "硬否决优先")
    check(scout(("外", 1), False, 0.0, 1) ==
          ("待核", [], ["时限", "成本", "退路", "改判"]), "错形")
    check([scout(switch, 6000, x, True)[0] for x in
           (-2**63-1, -2**63, 2**63-1, 2**63)] ==
          ["待核", "排除", "候选", "待核"], "越界")
    check([scout(switch, x, 0, True)[0] for x in
           (-1, 6000, 6001, 2**63-1, 2**63)] ==
          ["待核", "候选", "排除", "排除", "待核"], "时限")
    return rows


def run():
    g3 = [coverage(x) for x in (FIRST, SECOND, THIRD)]
    check([(x["done"], x["ratio"], x["weakest"]) for x in g3] ==
          [("abe", "3/7", ["协同"]), ("abce", "4/7", ["协同", "知识"]),
           ("bce", "3/7", ["操作"])], "旧版混读")
    check([x["groups"] for x in g3] == [
        {"操作": "2/3", "协同": "0/2", "知识": "1/2", "海战": None},
        {"操作": "2/3", "协同": "1/2", "知识": "1/2", "海战": None},
        {"操作": "1/3", "协同": "1/2", "知识": "1/2", "海战": None}], "分母")
    return dict(g3=g3, source=source(), audit=audit(), cost=cost(),
                rebuild=rebuild(), scout=regression())


if __name__ == "__main__":
    print(json.dumps({"11D1④ 离线合成教学，非实测": run()}, ensure_ascii=False, sort_keys=True))
