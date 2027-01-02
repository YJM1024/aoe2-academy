"""009 r1 · T073. Synthetic production decisions, no I/O except CLI output."""
from collections import Counter
from hashlib import sha256
from itertools import product, permutations
import json


def digest(data):
    raw = json.dumps(data, sort_keys=True, ensure_ascii=False, allow_nan=False)
    return sha256(raw.encode()).hexdigest()


# Immutable study snapshot. Rows=(registered member, canonical root, value, receipt).
OBS = (("a", "A", True, "r1"), ("b", "B", True, "r2"))
OPP = ("c", "C", False, "r3")
AB = ("a", "b")
EMPIRICAL = "Principle/test@1"
# Protocol assumptions for a *separate*, hypothetical transfer check.
# (role, independent family links). A shared edge can be transitive.
GROUPS = (("discover", ("s0",)), ("tune", ("s1",)),
          ("verify", ("s2",)), ("hold", ("s3",)), ("hold", ("s4",)))


def isolated(groups):
    """Check closure via shared series, derived sources and protected participants."""
    if {role for role, _ in groups} != {"discover", "tune", "verify", "hold"}:
        return False
    parts = []
    for role, links in groups:
        if not links or not all(links):
            return False
        keys, roles, size = set(links), {role}, 1
        rest = []
        for roots, tags, count in parts:
            if keys & roots:
                keys.update(roots)
                roles.update(tags)
                size += count
            else:
                rest.append((roots, tags, count))
        parts = rest + [(keys, roles, size)]
    # Two genuinely separate hold-outs in this toy protocol.
    return (all(len(tags) == 1 for _, tags, _ in parts)
            and sum(tags == {"hold"} for _, tags, _ in parts) >= 2)


def study(rows=OBS, domain=AB, *, signed=None, minimum=2, expired=False,
          dispute=False, mode="all", groups=GROUPS, teaching=True, transfer=True,
          slice_id="study/target/1", claim=EMPIRICAL):
    """Internal authorized re-review. Mode 'probability' here lacks its own test."""
    assert mode in ("all", "probability") and minimum >= 2
    outside = sorted({m for m, *_ in rows if domain is not None and m not in domain})
    # Exact retransmission is a no-op. Distinct receipts remain separate witnesses.
    receipts = {digest(r): r for r in rows if r[0] not in outside}
    inside = [receipts[key] for key in sorted(receipts)]
    subject = digest((claim, slice_id, mode, domain, inside, minimum))
    seen, members, votes = {}, set(), {}
    for m, root, bit, ref in inside:
        assert root and ref and (bit is None or type(bit) is bool)
        assert seen.setdefault(m, root) == root
        members.add(m)
        votes.setdefault(root, set())
        if bit is not None:
            votes[root].add(bit)
    yes, no, clash, unknown = (
        sorted(key for key, v in votes.items() if v == match)
        for match in ({True}, {False}, {True, False}, set()))
    holes = sorted(set(domain or ()) - members)
    assert type(dispute) is bool and type(expired) is bool
    dispute = dispute or bool(clash)
    refuted = mode == "all" and bool(no)
    closed = (domain is not None and bool(domain) and not holes
              and len(yes) == len(votes))
    status = "重复观察" if len(yes) >= 2 else "假设"
    if refuted or not votes:
        status = "待解"
    if domain is not None and not domain:
        status = "不适用"  # a scope result, no maturity score
    # Bound upstream decisions, never a switch between a probability and a universal.
    transfer_subject = digest((subject, groups, "different-scene/v1"))
    if (mode == "all" and closed and expired is False and dispute is False
            and len(yes) >= minimum and signed and signed.get("verify") == subject):
        status = "有条件支持"
        if teaching is True and signed.get("teach") == digest((subject, "rubric/v1")):
            status = "可教学"
            if transfer is True and signed.get("hold") == transfer_subject and isolated(groups):
                status = "已迁移"
    review = dict(claim=claim, slice=slice_id, subject=subject, stage=status,
                  positive=yes, opposite=no, conflicted=clash, missing=unknown,
                  unexamined=holes, dispute=dispute, expired=expired, refuted=refuted,
                  asOf="2026-12-20T00:00:00Z", holdSubject=transfer_subject)
    # Comparison of content only. No ID or revision is derived from a digest.
    review["reportDigest"] = digest(review)
    return review, outside


def approvals(review):
    key = review["subject"]
    return dict(verify=key, teach=digest((key, "rubric/v1")), hold=review["holdSubject"])


def topic(review, purpose, gen=4, target=EMPIRICAL):
    """A use-specific binding, in a single authorized synthetic workspace."""
    return (review["reportDigest"], target, purpose, "W", "coach", "read", "G1",
            "team-U", gen, "evidence-pair@1")


def permit(review, purpose, registry, active, *, gen=4, tick=11, deny=(),
           target=EMPIRICAL, checked=False):
    expected = topic(review, purpose, gen, target)
    # Caller supplies actual independent gates, never approval for another purpose.
    issued = registry.get(purpose)
    return (purpose in ("讲解", "分析", "出题", "评分", "晋级", "排课")
            and purpose not in deny and 10 <= tick < 30 and checked is True
            and (review["stage"] in ("可教学", "已迁移")
                 or (purpose in ("讲解", "分析") and review["stage"] == "有条件支持"))
            and issued == expected and active.get(purpose) == issued)


def query(review, *, deny=(), personal=1, can_learn=True, can_read=True):
    """Independent authorized internal projections. Unavailable means no partial data."""
    if not can_read:
        return {"state": "不可用"}
    # Fixed, separately registered content and decision of this one query example.
    assert review == study(signed=approvals(study()[0]))[0]
    review = dict(review, report="Recording/assessment@3", decision="ReviewDecision/d@1")
    registry = {"讲解": topic(review, "讲解")}
    # Distinct review and distribution rights. The latter has just been revoked.
    usage = {"asOf": "2026-12-20T00:00:01Z", "purpose": "讲解", "grantEpoch": 4,
             "grant": "AccessGrant/show@4", "stateRef": "log/2" if deny else "log/1",
             "allowed": permit(review, "讲解", registry, dict(registry), deny=deny, checked=True)}
    learner = {"state": "不可用"}
    if can_learn:
        learner = {"profile": "Profile/study@" + ("6" if personal else "7"),
                   "asOf": "2026-12-20T00:00:02Z", "skill": "双线恢复",
                   "period": "Q1", "pass": personal, "eligible": 2}
    return {"claim": review["claim"], "slice": review["slice"],
            "evidenceReview": review, "usage": usage, "learner": learner}


def g5():
    signed = approvals(study()[0])
    cases = {}

    def check(label, expect, rows=OBS, domain=AB, **kwargs):
        review, outside = study(rows, domain, signed=signed, **kwargs)
        assert review["stage"] == expect, (label, review)
        cases[label] = [expect, *(len(review[k]) for k in
                                 ("positive", "opposite", "conflicted", "missing")),
                        review["unexamined"], outside]
        return review

    base = check("AB", "已迁移")
    assert study(OBS + OBS, signed=signed)[0] == base
    assert study(OBS, ())[0]["stage"] == "不适用"
    assert check("outside", "已迁移", OBS + (OPP,)) == base
    assert check("expanded", "待解", OBS + (OPP,), (*AB, "c"))["refuted"]
    assert not check("prob", "重复观察", OBS + (OPP,), (*AB, "c"),
                     mode="probability", claim="Principle/prob@1")["refuted"]
    check("absent", "重复观察", OBS, (*AB, "c"))
    check("open", "重复观察", OBS, None)
    check("missing", "重复观察", OBS + (("c", "C", None, "r3"),), (*AB, "c"))
    check("unknownOnly", "假设", (("a", "A", None, "r1"),))
    check("withdrawnAll", "待解", ())
    check("one", "假设", (OBS[0],))
    check("same", "假设", OBS[:1] + (("b", "A", True, "r2"),))
    check("duplicate", "假设", OBS[:1] * 2)
    check("scopeRev", "重复观察", slice_id="study/target/2")
    check("sourceRev", "重复观察", OBS[:1] + (("b", "B", True, "r2a"),))
    check("small", "重复观察", minimum=3)
    check("support", "有条件支持", teaching=False)
    check("teach", "可教学", transfer=False)
    assert check("expired", "重复观察", expired=True)["expired"]
    assert check("clash", "假设", OBS + (("a", "A", False, "r4"),))["dispute"]
    assert check("pending", "重复观察", dispute=True)["dispute"]
    # Both flags survive even if another root is disputed.
    both = check("both", "待解", OBS + (("a", "A", False, "r4"), OPP), (*AB, "c"))
    assert both["dispute"] and both["refuted"]
    assert study()[0]["stage"] == "重复观察"
    for bad in (0, 1, "True", "待裁决"):
        try:
            study((("a", "A", bad, "r1"),))
        except AssertionError:
            continue
        raise AssertionError("Malformed input accepted")
    for bad in (GROUPS[:-1], GROUPS + (("hold", ("s4", "s3")),),
                GROUPS + (("discover", ("s0", "x")), ("hold", ("s4", "x"))),
                GROUPS + (("hold", ()),)):
        # Even reissuing matching references cannot authorize leakage.
        assert not isolated(bad)
        invalid = study(groups=bad)[0]
        assert study(groups=bad, signed=approvals(invalid))[0]["stage"] == "可教学"

    full, rejected = query(base), query(base, deny=("讲解",))
    assert full["usage"]["allowed"] and not rejected["usage"]["allowed"]
    unchanged = study(OBS[:1] + (("b", "B", True, "r2a"),))[0]
    juried = study(OBS[:1] + (("b", "B", True, "r2a"),), signed=approvals(unchanged))[0]
    old = {"讲解": topic(base, "讲解")}
    new = {"讲解": topic(juried, "讲解")}
    assert juried["stage"] == base["stage"] and juried["reportDigest"] != base["reportDigest"]
    assert not permit(juried, "讲解", old, old, checked=True)
    assert permit(juried, "讲解", new, new, checked=True)
    assert all(full[k] == rejected[k] for k in ("learner", "evidenceReview"))
    personal = query(base, personal=0)
    assert personal["usage"] == full["usage"] and personal["evidenceReview"] == full["evidenceReview"]
    assert personal["learner"]["pass"] == 0 and personal["learner"] != full["learner"]
    assert query(base, can_learn=False)["learner"] == {"state": "不可用"}
    assert query(base, can_read=False) == {"state": "不可用"}
    # Registration and successful activation must agree with current generation.
    plan = {"讲解": EMPIRICAL, "分析": "Manifest/x@1", "出题": "Exercise/x@1",
            "评分": "ExerciseAttempt/x@1", "晋级": "Profile/x@1", "排课": "Recording/plan@1"}
    registry = {p: topic(base, p, target=t) for p, t in plan.items()}
    for p, t in plan.items():
        def allowed(issued, active, **kw):
            kw.setdefault("checked", True)
            return permit(base, p, issued, active, target=t, **kw)

        assert allowed(registry, registry, tick=10)
        assert not allowed(registry, registry, tick=30)
        assert not allowed(registry, registry, checked=None)
        assert not allowed(registry, registry, deny=(p,))
        for q in plan:
            if q != p:
                aliased = {p: registry[q]}
                assert not allowed(aliased, aliased)
                assert allowed(registry, registry, deny=(q,))
        renewed = {p: topic(base, p, gen=5, target=t)}
        assert not allowed(registry, registry, gen=5)
        assert not allowed(renewed, registry, gen=5)
        assert allowed(renewed, renewed, gen=5)
    return {"G5": cases, "response": rejected, "permissions": list(plan)}


# Independent training production check.  "S/F/U" represent per-item evidence,
# "-" positions are excluded upstream.  Only known booleans are gradable.
DAY = 86400
PEOPLE = {"甲": "甲", "甲2": "甲", "乙": "乙", "乙2": "乙",
          "丙": "丙", "丁": "丁", "作者": "作者"}
REVIEWERS = {"乙", "丙", "丁"}


# The ledger comes from the preassigned slots and the trusted original N30,
# never from the arrival order of assessment packets.
ORIGINAL = {i: (f"a{i}", f"e{i}@1", f"轮{i}", "three") for i in range(1, 5)}


def binding(i, row):
    attempt, exercise, classroom, rubric = ORIGINAL[i]
    if row.get("attempt") != attempt:
        return "答卷错绑"
    if (row.get("exercise"), row.get("round"), row.get("rubric")) != (
            exercise, classroom, rubric):
        return "题轮错版"


def grade(row):
    """Only applicable to one already eligible slot, resolving an open appeal first."""
    i, user = row.get("slot"), row.get("user")
    if (type(i) is not int or i not in ORIGINAL or binding(i, row)
            or type(user) is not str or PEOPLE.get(user) != "甲"):
        return None
    if "appeal" not in row:
        value = row.get("judge")
        return value if type(value) is bool else None
    case = row["appeal"]
    if type(case) is not dict or case.get("evidence") is not True:
        return None
    expected = (row["attempt"], row["exercise"], row["rubric"], "申诉1")
    subject, votes = case.get("subject"), case.get("votes")
    if (not isinstance(subject, (tuple, list)) or tuple(subject) != expected
            or not isinstance(votes, (tuple, list)) or len(votes) != 2):
        return None

    def resolve(ballot):
        if not isinstance(ballot, (tuple, list)) or len(ballot) != 3:
            return None
        signer, decision, authorized = ballot
        if type(signer) is not str or type(decision) is not bool or authorized is not True:
            return None
        person = PEOPLE.get(signer)
        if person in REVIEWERS:
            return person, decision

    a, b = map(resolve, votes)
    if not a or not b or a[0] == b[0]:
        return None
    if a[1] == b[1]:
        return a[1]
    third = resolve(case.get("arbiter"))
    if third and third[0] not in (a[0], b[0]):
        return third[1]
    return None


def combine(rubric, items):
    required = {"three": 3, "two": 2}
    assert rubric in required and len(items) == required[rubric]
    assert all(type(b) is bool or b is None for b in items)
    if rubric == "three" and None in items:
        return "U"
    if False in items:
        return "F"
    return "U" if None in items else "S"


def cohort():
    return [dict(slot=i, user="甲", skill="恢复", exercise=f"e{i}@1", rubric="three",
                 attempt=f"a{i}", series=i, game=i, shown=True, coverage=True,
                 eligible=True, right=True, first=True, mode="未见迁移", real=True,
                 task=True, diff=1, assist=False, judge=True, done=True, recover=True,
                 equivalent=True, order=i, phase=1 if i < 3 else 2, period="甲期",
                 round=f"轮{i}", known=True, absent=False, feedback=True,
                 at=t) for i, t in enumerate((0, 1000, 7*DAY, 14*DAY), 1)]


def eligibility(slot, row):
    wrong = binding(slot, row)
    if wrong:
        return wrong
    phase = 1 if slot <= 2 else 2
    if type(row.get("phase")) is not int or row["phase"] != phase:
        return "批次不符"
    if not (0 <= row["at"] < DAY if phase == 1 else 7*DAY <= row["at"] <= 14*DAY):
        return "时距不符"
    for key, value, why in (("skill", "恢复", "技能不符"), ("period", "甲期", "期次不符"),
                            ("mode", "未见迁移", "模式不符")):
        if row.get(key) != value:
            return why
    opportunity = (row.get("task"), row.get("eligible"))
    active = dict(row, opportunity=(False if any(x is False for x in opportunity)
                                    else True if all(x is True for x in opportunity) else None))
    for key, want, no, unknown in (
            ("first", True, "非首答", "首答待核"), ("real", True, "非实操", "实操资格待核"),
            ("absent", False, "失访", "出席待核"), ("opportunity", True, "无机会", "机会待核"),
            ("assist", False, "辅助", "提示待核"),
            ("diff", 1, "异难", "难度待核"), ("equivalent", True, "机制不等价", "机制待核")):
        value = active.get(key)
        if type(value) is not type(want):
            return unknown
        if value != want:
            return no


def scores(row):
    def known(key):
        return row[key] if type(row.get(key)) is bool else None

    values = (grade(row), known("done"), known("recover") if row.get("feedback") is True else None)
    status = combine("three", values)
    if status == "U":
        incomplete = ("申诉待核" if "appeal" in row else "判断待核", "实操待核", "恢复待核")
        reason = incomplete[values.index(None)]
    else:
        reason = "达标" if status == "S" else "未达"
    return status, reason, values


def trim_ballot(ballot):
    # An unauthorized signature cannot identify the signer or supply a vote.
    if not isinstance(ballot, (list, tuple)) or len(ballot) != 3 or ballot[2] is not True:
        return None
    return list(ballot)


def trim_appeal(case):
    if not isinstance(case, dict) or case.get("evidence") is not True:
        return None
    clean = dict(case)
    if "votes" in clean:
        votes = clean["votes"]
        clean["votes"] = ([trim_ballot(b) for b in votes]
                          if isinstance(votes, (list, tuple)) else None)
    if "arbiter" in clean:
        clean["arbiter"] = trim_ballot(clean["arbiter"])
    return clean


def canonical(row):
    """Only the identity field is mapped. Preserve decision, role and packet content."""
    normalized = dict(row)
    user = row.get("user")
    if type(user) is str and user in PEOPLE:
        normalized["user"] = PEOPLE[user]
    case = row.get("appeal")
    if not isinstance(case, dict):
        return normalized

    def signature(ticket):
        if ticket is not None and type(ticket[0]) is str and PEOPLE.get(ticket[0]) in REVIEWERS:
            return [PEOPLE[ticket[0]], *ticket[1:]]
        return ticket

    mapped = dict(case)
    if isinstance(case.get("votes"), list):
        mapped["votes"] = [signature(ticket) for ticket in case["votes"]]
    if "arbiter" in case:
        mapped["arbiter"] = signature(case["arbiter"])
    normalized["appeal"] = mapped
    return normalized


def authorized_packets(rows):
    """Only metadata is inspected before the per-slot permissions are known."""
    by_slot = {i: [] for i in ORIGINAL}
    valid = True
    for raw in rows:
        pos = raw.get("slot")
        if type(pos) is int and pos in by_slot:
            by_slot[pos].append(raw)
        else:
            valid = False
    clean = {i: [] for i in ORIGINAL}
    for pos, packets in by_slot.items():
        exposure = all(r.get("coverage") is True for r in packets)
        marks = all(r.get("right") is True for r in packets)
        for raw in packets:
            if exposure and marks:
                row = dict(raw)
                if "appeal" in raw:
                    row["appeal"] = trim_appeal(raw["appeal"])
            else:
                keys = ("slot", "order", "at")
                if exposure:
                    keys += ("user", "shown", "series", "game")
                row = {k: raw[k] for k in keys if k in raw}
            row.update(coverage=exposure, right=marks)
            clean[pos].append(row)
    return clean, valid


def provenance(rows):
    """Internal source receipts, prior to alias collapse and after permission checks."""
    packets, _ = authorized_packets(rows)
    record = []
    for group in packets.values():
        visible = [r for r in group if r["coverage"]]
        names = {r["user"] for r in visible if type(r.get("user")) is str and r["user"]}
        record.append(dict(accounts=sorted(names), receipts=sorted({digest(r) for r in visible})))
    return record


def register(rows):
    """Collapse equal authorized packets after resolving the account identity."""
    slots, valid = authorized_packets(rows)
    return {pos: {digest(r): r for r in map(canonical, packets)}
            for pos, packets in slots.items()}, valid


def evaluate(rows):
    """Authorized assessment view. Each output has state, next reason, evidence and gaps."""
    slots, valid = register(rows)
    history, missing = set(), set()
    previous = None
    for pos, versions in slots.items():
        # The contact history can survive loss of marks or two incompatible grades.
        receipts = {digest([r.get(k) for k in
                            ("at", "order", "coverage", "user", "series", "game", "shown")])
                    for r in versions.values()}
        if len(receipts) != 1:
            missing.add(pos)
            yield "-", ("同位冲突" if receipts else "缺位"), None, sorted(missing)
            continue
        row = next(iter(versions.values()))
        now, order = row.get("at"), row.get("order")
        ordered = (valid and type(now) is int and type(order) is int and order == pos
                   and (previous is None or now >= previous))
        if ordered:
            previous = now
        user, shown = row.get("user"), row.get("shown")
        actor = PEOPLE.get(user) if type(user) is str else None
        roots = {(k, row[k]) for k in ("series", "game")
                 if (type(row.get(k)) is int and row[k] > 0)
                 or (type(row.get(k)) is str and row[k])}
        seen = bool(history & roots)
        if not ordered or row.get("coverage") is not True or actor is None:
            missing.add(pos)
        elif actor == "甲":
            if shown is True:
                history.update(roots)
                if len(roots) < 2:
                    missing.add(pos)
            elif shown is not False:
                missing.add(pos)
        reason = next((why for condition, why in (
            (len(versions) > 1, "同位冲突"), (not ordered, "时序待核"),
            (row.get("right") is not True, "成绩停用"),
            (row.get("coverage") is not True, "曝光待核"),
            (actor is None, "主体待核"), (actor != "甲", "主体不符"),
            (seen, "已见"), (shown is False, "未展示"),
            (bool(missing) or row.get("known") is not True, "曝光待核"))
                       if condition), None)
        reason = reason or eligibility(pos, row)
        if reason:
            yield "-", reason, None, sorted(missing)
        else:
            yield *scores(row), sorted(missing)


def positions(rows):
    return [[state, reason] for state, reason, _, _ in evaluate(rows)]


def audit(rows):
    assessed = positions(rows)
    out = []
    for part in (assessed[:2], assessed[2:]):
        tally = Counter(k for k, _ in part)
        out.append([tally[k] for k in "SFU-"])
    return out, assessed


def summary(rows):
    (first, delay), _ = audit(rows)
    return {"first": [first[0], sum(first[:2])], "delay": [delay[0], sum(delay[:2])],
            "pass": first[0] == delay[0] == 2}


# Downstream action labels are shared with the case-2 consumer.
FOLLOW = {
    "已见": "换独立题", "曝光待核": "补曝光权与覆盖", "主体待核": "核本人映射",
    "主体不符": "另核本人原卷", "成绩停用": "停用", "申诉待核": "复核申诉",
    "时序待核": "核同钟开题记录", "时距不符": "按保持窗另测", "未展示": "核分派及展示",
    "批次不符": "核原分派批次", "期次不符": "核本期档案", "模式不符": "另核未见迁移首试",
    "技能不符": "核原技能题组", "非首答": "另取未见首试", "首答待核": "核服务器原答和揭晓顺序",
    "非实操": "另取独立实操", "实操资格待核": "核新局实操身份", "实操待核": "补同根完成反馈",
    "无机会": "另选有机会的新局", "机会待核": "核可控任务窗", "辅助": "另测无辅助任务",
    "提示待核": "核提示实收先后", "异难": "按同难另测", "难度待核": "核同难同设备档",
    "机制不等价": "重选同机制局", "机制待核": "核地图通行目标和时限",
    "失访": "保留缺位并安排回访", "出席待核": "核出席回执",
    "判断待核": "补原判依据", "恢复待核": "补中断及首次恢复反馈",
    "达标": "留档", "未达": "复核失守分项",
    **dict.fromkeys(("答卷错绑", "题轮错版", "同位冲突", "缺位"), "核原答登记")
}


def course_review(rows, *, private=True, schedule=True, diagnosis=True):
    if private is not True:
        return {"status": "不可用"}
    rows = list(rows)
    report = summary(rows)
    details = list(evaluate(rows))
    report["positions"] = [[state, why] for state, why, _, _ in details]
    report["gaps"] = [gaps for _, _, _, gaps in details]
    report["actions"] = [FOLLOW[why] for _, why, _, _ in details]
    course = "可排需本关的课" if report["pass"] else "限另有依据的课"
    if diagnosis is not True:
        course = "补诊"
    report["course"] = course if schedule is True else "不可用"
    return report


def training():
    baseline = cohort()
    (first, delay), _ = audit(baseline)
    assert first == delay == [2, 0, 0, 0]
    transfer = {"first": [first[0], sum(first[:2])], "delay": [delay[0], sum(delay[:2])],
                "pass": first[0] == delay[0] == 2}
    excluded, pending, failed = [1, 0, 0, 1], [1, 0, 1, 0], [1, 1, 0, 0]

    def amend(expected, **diff):
        rows = cohort()
        rows[-1].update(diff)
        actual = audit(rows[::-1])[0][1]
        assert actual == expected, diff
        return actual

    split = {"subject": ("a4", "e4@1", "three", "申诉1"), "evidence": True,
             "votes": [("乙", True, True), ("丙", False, True)]}
    cases = {"seen": amend(excluded, series=1), "conflict": amend(pending, appeal=split),
             "fail": amend(failed, recover=False), "unknown": amend(pending, recover=None)}
    for user in ("甲", "甲2", "作者", "乙2", "未核"):
        amend(pending, appeal=dict(split, arbiter=(user, True, True)))
        amend(pending, appeal=dict(split, votes=[("乙", True, True), (user, True, True)]))
    amend(delay, appeal=dict(split, arbiter=("丁", True, True)))
    amend(failed, appeal=dict(split, arbiter=("丁", False, True)))
    amend(pending, appeal=dict(split, arbiter=("丁", True, False)))
    amend(pending, appeal=dict(split, arbiter=("丁", True, True), evidence=False))
    amend(pending, appeal=dict(split, arbiter=("丁", True, True), subject=split["subject"][:-1]))
    amend(delay, judge=False, appeal=dict(split, votes=[("乙", True, True), ("丙", True, True)]))
    amend(pending, appeal=dict(split, arbiter=("丁", "通过", True)))
    amend(pending, appeal=dict(split, subject=("a4", "e4@2", "three", "申诉1"), arbiter=("丁", True, True)))
    for invalid in ("待裁决", 1, None):
        amend(pending, judge=invalid)
    for key, value in (("game", 1), ("skill", "识别"), ("exercise", None), ("right", False),
                       ("mode", "复习"), ("first", False), ("task", False), ("assist", True),
                       ("diff", 2), ("assist", None), ("real", False), ("at", 14 * DAY + 1)):
        amend(excluded, **{key: value})
    collision = cohort()
    collision[-1]["series"] = 1
    collision[0]["right"] = False
    assert audit(collision)[0] == [excluded, excluded]
    collision[0]["coverage"] = False
    assert audit(collision)[0] == [[0, 0, 0, 2]] * 2
    amend(pending, done=None, recover=False)
    assert combine("two", (None, False)) == "F"
    rules = {name: dict(Counter(combine(name, items)
                                for items in product((True, False, None), repeat=n)))
             for name, n in (("two", 2), ("three", 3))}
    assert rules == {"two": {"S": 1, "F": 5, "U": 3}, "three": {"S": 1, "F": 7, "U": 19}}
    # D6. Separate grading question: usable AND beneficial.
    def claim_grade(cost_margin, improves):
        return (False if cost_margin < 0 or improves is False
                else True if improves is True else None)
    amend(pending, judge=claim_grade(0, None))
    amend(failed, judge=claim_grade(-1, None))
    return {"transfer": transfer, "transfer_cases": cases, "matrix": rules}



def retest():
    """D-03. Derive expected actions from the frozen task, not the received packet."""
    initial = cohort()
    good = course_review(initial)
    assert good["pass"] and good["course"] == "可排需本关的课"
    assert course_review(initial, schedule=False)["course"] == "不可用"
    assert course_review(initial, diagnosis=False)["course"] == "补诊"
    assert course_review([], private=False) == {"status": "不可用"}
    success, failure = ["S", "达标"], ["F", "未达"]
    gap, repeat = ["-", "曝光待核"], ["-", "已见"]
    assert good["positions"] == [success]*4

    def expect(rows, replacements):
        report = course_review(rows)
        expected = [replacements.get(i, success) for i in range(4)]
        assert report["positions"] == expected, (report, expected)
        assert not report["pass"] and report["course"] == "限另有依据的课"
        return report

    counts = Counter()
    for j in range(4):
        row = initial[j]
        # Missing position and missing exposure differ from an incompatible answer.
        without = initial[:j] + initial[j+1:]
        lost = {k: gap for k in range(j+1, 4)}
        expect(without, {**lost, j: ["-", "缺位"]})
        assert course_review(without + [row]) == good
        for key in row:
            for remove in (True, False):
                packet = dict(row)
                if remove:
                    del packet[key]
                else:
                    packet[key] = None
                assert not summary(without + [packet])["pass"], (j, key, remove)
                counts["blank"] += 1
        assert course_review(initial + [dict(row)]) == good
        for delta in (dict(judge=False), dict(judge=1), dict(appeal=None)):
            for packets in ([row | delta] + initial, initial + [row | delta]):
                expect(packets, {j: ["-", "同位冲突"]})
                counts["collision"] += 1
        expect(initial + [row | dict(series="other")], {**lost, j: ["-", "同位冲突"]})
        for foreign in ("外卷", "", None, 1):
            expect(without + [row | dict(attempt=foreign)], {j: ["-", "答卷错绑"]})
        for owner in range(4):
            if j == owner:
                continue
            packets = cohort()
            packets[j]["attempt"] = packets[owner]["attempt"]
            packets[owner]["judge"] = False
            for sequence in permutations(packets):
                expect(sequence, {j: ["-", "答卷错绑"], owner: failure})
                counts["permutation"] += 1
            packets[j] = row
            expect(packets, {owner: failure})
        for old in (False, True):
            for pending in (None, {}, False, "待裁决"):
                result = expect(without + [row | dict(judge=old, appeal=pending)],
                                {j: ["U", "申诉待核"]})
                assert result["actions"][j] == "复核申诉"
                counts["appeal"] += 1
        for key, bad, pending in (
                ("first", "非首答", "首答待核"), ("real", "非实操", "实操资格待核"),
                ("diff", "异难", "难度待核"), ("equivalent", "机制不等价", "机制待核")):
            for value, why in ((2 if key == "diff" else False, bad), (None, pending)):
                expect(without + [row | {key: value}], {j: ["-", why]})
                counts["qualification"] += 1
        expect(without + [row | dict(coverage=False, user="乙")], {**lost, j: gap})

    for a, b in ((None, False), (False, None), (True, None), (None, True)):
        expected = "无机会" if False in (a, b) else "机会待核"
        expect(initial[:3] + [initial[3] | dict(task=a, eligible=b)], {3: ["-", expected]})
    assert counts["permutation"] == 288
    for key in ("series", "game"):
        rows = cohort()
        rows[-1][key] = rows[0][key]
        rows[1]["coverage"] = False
        report = expect(rows, {1: gap, 2: gap, 3: repeat})
        assert report["actions"][-1] == "换独立题" and report["gaps"][-1] == [2]
        rows[1] = initial[1]
        expect(rows, {3: repeat})
        rows[0]["right"] = False
        expect(rows, {0: ["-", "成绩停用"], 3: repeat})
        assert course_review(initial) == good
    return dict(counts)


def account_trials():
    """Round 3. Trusted learner identities must be resolved before comparing packets."""
    counts = Counter()
    clean = cohort()
    confirmed = course_review(clean)
    duplicate, seen = ["-", "同位冲突"], ["-", "已见"]
    for i, original in enumerate(clean):
        alias = original | {"user": "甲2"}
        packets = clean + [alias]
        assert course_review(clean[:i] + [alias] + clean[i+1:]) == confirmed
        assert provenance(packets)[i] == {
            "accounts": ["甲", "甲2"], "receipts": sorted([digest(original), digest(alias)])}
        for order in permutations(packets):
            assert course_review(order) == confirmed
            counts["resend"] += 1
        assert provenance(packets * 2) == provenance(packets[::-1])
        assert course_review(packets * 2) == confirmed

        for key, value in (("series", 8), ("shown", False), ("user", "乙"), ("user", "未核")):
            report = course_review(clean + [alias | {key: value}])
            assert report["positions"][i:] == [duplicate] + [["-", "曝光待核"]] * (3-i)
            assert not report["pass"]
            counts["uncertain"] += 1
        for user, cause in (("乙", "主体不符"), ("未核", "主体待核")):
            replaced = cohort()
            replaced[i]["user"] = user
            assert positions(replaced)[i] == ["-", cause]
        assert course_review(clean) == confirmed

        for j in range(i + 1, 4):
            for root, marks, changed, reverse in product(
                    ("series", "game"), (True, False), (False, True), (True, False)):
                pre = cohort()
                pre[j][root] = original[root]
                resend = alias | {"right": marks, "judge": not changed}
                receipts = pre + [resend]
                if reverse:
                    receipts.reverse()
                report = course_review(receipts)
                expect = (["-", "成绩停用"] if not marks else duplicate
                          if changed else ["S", "达标"])
                assert report["positions"][i] == expect
                assert report["positions"][j] == seen and not report["gaps"][j]
                assert not report["pass"] and report["actions"][j] == "换独立题"
                if not marks:
                    assert provenance(receipts) == provenance(pre + [alias | {"right": False}])
                assert positions(pre)[j] == seen  # restore from independent authorized records
                counts["contact"] += 1
    assert counts == {"resend": 480, "contact": 96, "uncertain": 16}

    for right, coverage, reverse in product((True, False), repeat=3):
        alt = clean[0] | dict(user="甲2", right=right, coverage=coverage)
        rows = [alt, *clean] if reverse else [*clean, alt]
        actual = course_review(rows)
        if not coverage:
            assert provenance(rows)[0] == {"accounts": [], "receipts": []}
            # Do not even serialize invalid payloads from a forbidden source.
            denied = [alt | dict(user=object(), appeal=object(), game=object())] + clean
            assert course_review(denied) == actual and provenance(denied) == provenance(rows)
            assert actual["positions"][1:] == [["-", "曝光待核"]] * 3
        if not right:
            assert actual["positions"][0] == ["-", "成绩停用"]
        assert actual["pass"] == (right and coverage)
        assert course_review(clean) == confirmed
        counts["intersections"] += 1

    # Identical vote submitted under a different authorized name vs two votes by one person.
    panel = dict(subject=("a4", "e4@1", "three", "申诉1"), evidence=True,
                 votes=[("乙", True, True), ("丙", False, True)], arbiter=("丁", True, True))
    marked = clean[3] | {"appeal": panel}
    same = dict(panel, votes=[("乙2", True, True), ("丙", False, True)])
    bad = dict(panel, votes=[("乙", True, True), ("乙2", True, True)])
    assert course_review(clean[:3] + [marked, marked | {"appeal": same}]) == confirmed
    assert positions(clean[:3] + [marked | {"appeal": bad}])[3] == ["U", "申诉待核"]
    assert positions(clean[:3] + [marked, marked | {"appeal": bad}])[3] == duplicate
    return dict(counts)


def source_check():
    """A separate frozen receipt list, outside both the full and incremental readings."""
    expected = (("a", "A", True, "r1"), ("b", "B", True, "r2"), ("c", "C", False, "r3"))
    # A common loader lost the negative witness *and* omitted its member.
    wrong = study(OBS, AB, signed=approvals(study(OBS, AB)[0]))[0]
    full, delta = wrong, wrong.copy()
    assert full == delta and delta["stage"] == "已迁移"
    missing = [ref for m, root, bit, ref in expected if (m, root, bit, ref) not in OBS]
    assert missing == ["r3"] and set(AB) != {r[0] for r in expected}
    # Look directly at the independently enumerated outcomes before recomputing.
    direct = {root for m, root, bit, ref in expected if bit is False}
    actual = study(OBS + (OPP,), (*AB, "c"))[0]
    assert direct == {"C"} == set(actual["opposite"]) and actual["refuted"]
    return {"missing": missing, "corrected": actual["stage"]}


def run():
    return {**g5(), **training(), "source_check": source_check(), "retest": retest(),
            "account_trials": account_trials()}


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, sort_keys=True))
