"""009 r1 T058/T059. Synthetic, offline worksheets only. No write, import or network side effects."""
import csv
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import re

D = Path(__file__).resolve().parents[1]
P = D.parents[1] / "outputs/design-pilot/kpx-01"
SOURCE = P / "source"
R = "ConditionalRule/R@1"
LEAVE = "ConditionalRule/leave@1"
ALWAYS = "Principle/alwaysOnTime@1"
SIGNAL = "FeatureDefinition/decision.slack_ms@1"
KINDS = ("Term", "Procedure", "TacticalMethod", "ConditionalRule",
         "Principle", "CognitiveModel", "StrategicJudgment", "Style")
# Worksheet projection. Text renders the specified predicates and rules, not executable user input.
SUBTYPES = ("计量", "纠偏", "部署", "资格 取舍", "普遍", "竞争机制", "战略分配", "条件倾向")
ATTRS = (
    "term aliases* builds+ rules* unit? boundaries+",
    "signal steps+ actions* success recovery",
    "goal procedures* prerequisites sequence+ exit costs*",
    "signals+ choices* branches+ veto deadline probe?",
    "protocol samples+ statement_type confounders* estimates* limits+",
    "observables+ assumptions predictions+ update_rule alternatives+ results*",
    "goal routes* criteria+ ranking budget fallback",
    "subject period samples+ discretionary tendency* testimony* rivals+"
)
TARGETS = dict(builds="GameBuild", rules="GameRule", actions="AtomicAction",
               procedures="Procedure", costs="FeatureDefinition", signals="FeatureDefinition",
               choices="TacticalMethod", protocol="StudyProtocol", samples="SampleSet",
               estimates="FeatureValue", observables="FeatureDefinition", results="FeatureValue",
               routes="PhaseStrategy MatchStrategy", criteria="ConditionalRule CognitiveModel",
               subject="Player Team", tendency="FeatureValue", testimony="Evidence")


def need(condition, what):
    if not condition:
        raise ValueError(what)


def step(index, action, parents, cost, feedback, failure):
    return dict(index=index, action=action, parents=parents, cost=cost, feedback=feedback, failure=failure)


def cards():
    """Return fresh projections of teaching claims. Scope names are local to this worksheet."""
    out = {}

    def put(ref, subtype, scope, claim, applies, falsifier, **attrs):
        i = KINDS.index(ref.split("/")[0])
        out[ref] = dict(ref=ref, point=str(44+i), level="K"+str(i), subtype=subtype,
                        scope=scope, claim=claim, applies=applies, falsifier=falsifier, gaps=[], attrs=attrs)

    put("Term/handover@1", "计量", "F1", "交接到点取四名指定成员首次同时在位的游戏时刻",
        "同一批四骑、指定防区、同步记录", "反例被标为命中或正例被排除",
        term="整队到点时刻", aliases=[], builds=["GameBuild/G1@1"], rules=[], unit="ms",
        boundaries=[dict(test="四骑首次同时在位", build=1, accept=True, why="交接目标已齐"),
                    dict(test="仅领队在位", build=1, accept=False, why="缺三名")])
    put("Procedure/resume@1", "纠偏", "双线", "同一中断任务恢复以实际续产确认",
        "中断已证、设施可控、所需支付已齐", "只下令且明确失败仍报已恢复",
        signal="中断后重新可控", actions=[],
        steps=[step(1, "重新排产", [], "空闲槽与已交存成本", "订单受理", "查支付，勿重复扣费"),
               step(2, "核实续产", [1], "同槽", "同任务正进度", "查拒绝或断轨")],
        success="同任务确认正进度", recovery="拒绝后补足资源再试，目标改变结束，失去反馈留缺口")
    put("TacticalMethod/parallel@1", "部署", "扩产", "用两座独立设施的重叠工作争取增产",
        "同目标产品，双设施可用", "硬性串行约束仍被列为可并行",
        goal="较同窗单点基线多交一件", procedures=[],
        prerequisites="两份合法产能、同一时窗且支付可并存",
        sequence=[step(1, "A投入", [], "50食物，A槽", "A正进度", "保B"),
                  step(2, "B投入", [], "50食物，B槽", "B正进度", "保A"),
                  step(3, "核产出", [1, 2], "按时交付", "正长交集且增产", "核补位或取消")],
        exit="被压制、支付不足或已无交付余量时停扩，核单线退路",
        costs=["FeatureDefinition/decision.occupied@1"])
    put(R, "资格", "F1", "按整队可动和规定行程筛选外路按期启动候选",
        "时限含等、行程含启动、无额外等待，通行及控制须另核",
        "合格输入下把超时项留在按期候选或排除恰能按期者",
        signals=[SIGNAL], choices=[], branches=["否决则排除", "已证可行且余量非负则保留", "否则弃答"],
        veto="已证不能走或按期无解", deadline="最晚 = 交接截止 − 行程，含等")
    put(LEAVE, "取舍", "F1", "硬性留守无人替代时排除立即离岗",
        "正比较西坡留守与外路回援", "在不可解除的留守条件下仍推荐离岗",
        signals=[SIGNAL, "FeatureDefinition/decision.locks@1"], choices=[],
        branches=["占用冲突或超时则排除", "其余比较维持、改道与补侦，缺代价不定最优"],
        veto="硬性留守且无替代或该选项确定超时", deadline="交接截止减必要路径耗时，含等")
    out[ALWAYS] = k4_cards()[ALWAYS]
    put("CognitiveModel/block@1", "竞争机制", "观察窗", "设防假说预测后一窗驻留不少于六秒",
        "入口、视野及对手路线可比且有连续覆盖", "同一窗口内驻留短于六秒",
        observables=["FeatureDefinition/drill.dwell_ms@1"], assumptions="无第三方迫退",
        predictions=[dict(signal=1, interval=[6000, 10000], window=[40000, 50000],
                          frozen="2026-01-01T00:00:00Z", distinguish="经过假说预测零至六秒")],
        alternatives=["经过"], update_rule="仅排除越界预测，均命中或均落空不得独选", results=[])
    put("StrategicJudgment/cover@1", "战略分配", "联防", "不可兼顾时优先保持西坡硬承诺",
        "守西坡是硬目标，东门交接可重谈", "同队冲突时仍把两项互斥任务都排为必达",
        goal="保住下一阶段观察线", routes=[], criteria=[R, LEAVE],
        ranking="先满足不可撤承诺，获接替确认后重排", budget="同四骑同刻不双派",
        fallback="未获接替则守西坡，通知东门另派或重议期限")
    put("Style/attack@1", "条件倾向", "S0", "限定期自主样本中进攻超过半数",
        "同主体同岗位同目标且攻守均可行的已核自主窗", "含未知选择的比例上界不超过一半",
        subject="Player/drill@1", period=["2026-01-01T00:00:00Z", "2026-04-01T00:00:00Z"],
        samples=["SampleSet/options@1"], discretionary="确有可选且无强迫",
        tendency=[], testimony=[], rivals=["角色分工", "对手强度"])
    return out


def card(ref=R):
    if type(ref) is not str:
        raise KeyError(ref)
    return cards()[ref]


def time_check(*, received=1512000, released=1512000, travel=42000, goal=1560000,
               as_of=1512000, clear=True, allow_equal=True):
    """F1 integer game ms only. clear=False requires a decisive veto across the relevant window."""
    for x in (received, released, travel, goal, as_of):
        need(x is None or type(x) is int and x >= 0, "game ms")
    need(as_of is not None and (clear is None or type(clear) is bool)
         and (allow_equal is None or type(allow_equal) is bool)
         and (travel is None or travel > 0), "time parameters")
    planned, known, opened, through = 1488000, 1512000, 1512000, 1560000
    need(as_of >= known, "PREFIX_UNAVAILABLE")
    # Only the timing bound, independent of observed movements and of the route guarantee.
    mathematical = None if travel is None or goal is None else goal - travel
    latest = None if mathematical is None or allow_equal is None else mathematical - int(not allow_equal)
    eligible = False if clear is False else None
    visible = [x for x in (received, released) if x is not None and x <= as_of]
    slack = None
    if mathematical is not None:
        earliest_bound = max(planned, known, opened, *visible)
        if len(visible) == 2:
            slack = mathematical - earliest_bound
        if earliest_bound > mathematical or (earliest_bound == mathematical and allow_equal is False):
            eligible = False  # independent veto even if one release input remains unknown
        elif slack is not None and (slack > 0 or allow_equal is True) and earliest_bound + travel <= through:
            eligible = clear
    return dict(latest=latest, slack=slack, eligible=eligible)


def text(x):
    return type(x) is str and bool(x.strip())


def pair(x):
    return type(x) is list and len(x) == 2 and all(type(t) is int for t in x) and 0 <= x[0] <= x[1]


def utc(x):
    need(text(x) and re.fullmatch(
        r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?Z", x), "UTC")
    return datetime.fromisoformat(x)


def validate(c):
    """Check the local worksheet projection, not record existence, semantic truth or authority."""
    need(type(c) is dict and set(c) == {"ref", "point", "level", "subtype", "scope", "claim",
                                         "applies", "falsifier", "gaps", "attrs"}, "projection")
    need(all(text(c[k]) for k in c if k not in {"attrs", "gaps"}), "claim")
    need(type(c["gaps"]) is list and all(text(g) for g in c["gaps"]), "gaps")
    kinds = c["ref"].partition("/")[0]
    need(kinds in KINDS and re.fullmatch(r"[A-Za-z]+/[A-Za-z0-9_.-]+@[1-9][0-9]*", c["ref"]), "kind")
    i = KINDS.index(kinds)
    need(c["point"] == str(44+i) and c["level"] == f"K{i}", "level")
    need(c["subtype"] in SUBTYPES[i].split(), "subtype")
    a = c["attrs"]
    fields = {token.rstrip("*+?"): token[len(token.rstrip("*+?")):] for token in ATTRS[i].split()}
    need(type(a) is dict and a.keys() <= fields.keys(), "attrs")
    for key, multi in fields.items():
        if key not in a and multi == "?":
            continue
        need(key in a, key)
        vals = a[key] if multi in ("*", "+") else [a[key]]
        need(type(vals) is list and (multi == "*" or vals), key)
        if key in TARGETS:
            need(all(text(v) and re.fullmatch(r"(?:" + "|".join(TARGETS[key].split()) +
                     r")/[A-Za-z0-9_.-]+@[1-9][0-9]*", v) for v in vals), key)
            need(len(set(vals)) == len(vals), key)
        elif key not in {"boundaries", "steps", "sequence", "period", "predictions", "probe"}:
            need(all(text(v) for v in vals), key)
    if i == 0:
        need(text(a.get("unit")), "unit")
        for b in a["boundaries"]:
            need(type(b) is dict and text(b.get("test")) and text(b.get("why")) and
                 type(b.get("build")) is int and 1 <= b["build"] <= len(a["builds"]) and
                 type(b.get("accept")) is bool, "boundary")
        flags = {(b["build"], b["test"]): b["accept"] for b in a["boundaries"]}
        need(len(flags) == len(a["boundaries"]) and set(flags.values()) == {True, False}, "both sides")
    if i in (1, 2):
        # Topological presentation is required in this abbreviated worksheet only.
        for n, s in enumerate(a["steps" if i == 1 else "sequence"], 1):
            need(type(s) is dict and type(s.get("index")) is int and s["index"] == n and
                 all(text(s.get(k)) for k in ("action", "cost", "feedback", "failure")), "step")
            need(type(s.get("parents")) is list and all(type(x) is int and 1 <= x < n
                 for x in s["parents"]) and len(s["parents"]) == len(set(s["parents"])), "step order")
    if i == 3:
        if c["ref"] in (R, LEAVE):
            need(SIGNAL in a["signals"] and c["subtype"] ==
                 ("资格" if c["ref"] == R else "取舍"), "time binding")
        if "probe" in a:
            p = a["probe"]
            need(type(p) is dict and pair(p.get("ms")) and type(p.get("amount")) is int
                 and p["amount"] >= 0 and all(text(p.get(k)) for k in ("unit", "expect", "expires")), "probe")
    if i == 4:
        need(c["subtype"] == a["statement_type"], "quantifier")
        _binding(c)
    if i == 5:
        for p in a["predictions"]:
            need(type(p) is dict and type(p.get("signal")) is int and 1 <= p["signal"] <= len(a["observables"])
                 and pair(p.get("interval")) and pair(p.get("window")) and p["window"][0] < p["window"][1]
                 and text(p.get("distinguish")), "prediction")
            utc(p.get("frozen"))
    if i == 7:
        period = a["period"]
        need(type(period) is list and len(period) == 2 and utc(period[0]) < utc(period[1]), "period")
    return c["level"]


# K4Q/1 is a versioned expression *inside* 48.limits, not a fourth statement_type.
ONE = "Principle/oneLate@1"
ALL = "Principle/allLate@1"
FOUR = ("FG-02/A", "FG-02/B", "FG-03/A", "FG-04/A")
QUANTIFIED = {
    ONE: ("合格窗及时外路实启中至少一窗未按期抵达", True, False,
          "有限非空适用全集已穷尽，全部按期"),
    ALL: ("合格窗及时外路实启均未按期抵达", False, True,
          "一窗合格且及时实启，已证按期抵达"),
    ALWAYS: ("合格窗及时外路实启均能按期抵达", False, False,
             "一窗合格且及时实启，已证未按期抵达")
}


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def k4_cards():
    """Keep the second-edition fixtures. A one-off finite assessment does not rewrite scope."""
    out = {}
    for ref, (source, outer, inner, falsifier) in QUANTIFIED.items():
        expr = dict(domain="R-FERRY/V1/G1", eligibility="eligibleAndTimelyOuter", endpoint="onTime",
                    exceptions=[], outerNot=outer, innerNot=inner, source=source)
        attrs = dict(protocol="StudyProtocol/R-FERRY@1", samples=["SampleSet/seven@1"],
                     statement_type="普遍", confounders=["途中干扰", "同局相关"], estimates=[],
                     limits=["G1练习，未经留出", "K4Q/1 " + canonical(expr)])
        out[ref] = dict(ref=ref, point="48", level="K4", subtype="普遍", scope="V1", claim=source,
                        applies="按 R-FERRY V1 判有资格且及时实启，不排除途中受阻",
                        falsifier=falsifier, gaps=[], attrs=attrs)
    return out


def _binding(c):
    from unicodedata import normalize

    def unique(pairs):
        need(len(pairs) == len(dict(pairs)), "duplicate K4Q key")
        return dict(pairs)

    limits = c["attrs"]["limits"]
    items = [item for item in limits if item.lstrip().upper().startswith("K4Q")]
    need(len(items) == 1 and items[0].startswith("K4Q/1 "), "K4Q missing, repeated or incompatible")
    raw = items[0][6:]
    need(raw == normalize("NFC", raw), "K4Q text")
    try:
        spec = json.loads(raw, object_pairs_hook=unique)
    except RecursionError as exc:
        raise ValueError("nested K4Q input") from exc
    need(type(spec) is dict and raw == canonical(spec), "K4Q canonical JSON")
    need(set(spec) == {"domain", "eligibility", "endpoint", "exceptions", "outerNot", "innerNot", "source"}
         and type(spec["outerNot"]) is bool and type(spec["innerNot"]) is bool, "K4Q fields")
    need(spec["source"] == c["claim"], "K4Q source")
    # Only three reviewed original phrases and fixed bindings are accepted in this exercise.
    need(c == k4_cards().get(c["ref"]), "K4Q unreviewed or contradictory mapping")
    return spec


def k4_binding(c):
    need(validate(c) == "K4", "K4 required")
    return _binding(c)


def k4_rows():
    """Extract only the four declared timely windows. Never infer FG-06/A is ineligible."""
    path = P / "12/0002/out/opportunities.csv"
    need(sha256(path.read_bytes()).hexdigest() ==
         "50a8863cbe1de1bcb904e770f4a0e2b92bafecffcd6fc736162a6dff40774866", "V1 source")
    with path.open(newline="") as source:
        rows = [(r["match"] + "/" + r["opportunity"], True,
                 None if not r["arrive_rel_s"] else int(r["arrive_rel_s"]) <= 0)
                for r in csv.DictReader(source) if r["adopt"] == "yes"]
    need(tuple(row[0] for row in rows) == FOUR, "roster")
    return rows


def _k4_receipts(rows, closed):
    """One authorized, frozen binding. These are full readings, never partial observations."""
    need(type(closed) is bool and type(rows) in (list, tuple), "K4Q scope")
    grouped = {}
    for row in rows:
        need(type(row) in (list, tuple) and len(row) == 3 and type(row[0]) is str
             and row[0] in FOUR, "K4Q row")
        key, eligible, on_time = row
        need(all(v is None or type(v) is bool or (type(v) is str and v == "冲突")
                 for v in (eligible, on_time)), "K4Q truth")
        grouped.setdefault(key, set()).add((eligible, on_time))

    return {key: grouped[key] for key in FOUR if key in grouped}


def k4_judge(c, rows, *, closed, authorized=True):
    """The provider has checked binding and supplied earlier readings of these same keys."""
    if authorized is not True:
        return {"state": "UNAVAILABLE"}
    spec = k4_binding(c)
    grouped = _k4_receipts(rows, closed)
    # A changed full reading is a collision even if its membership would hide the endpoint.
    collisions = {key for key, facts in grouped.items() if len(facts) > 1}
    roles, conflict, good, bad = {}, bool(collisions), 0, 0
    exhaustive = closed and len(grouped) == len(FOUR)
    for key, facts in grouped.items():
        if key in collisions:
            roles[key] = "待定"
            continue
        (eligible, on_time), = facts
        if eligible == "冲突":
            conflict = True
            roles[key] = "待定"
        elif eligible is False:
            roles[key] = "不可比"
        elif eligible is None:
            roles[key] = "待定"
            exhaustive = False
        elif on_time == "冲突":
            conflict = True
            roles[key] = "待定"
        elif on_time is None:
            roles[key] = "待定"
            exhaustive = False
        else:
            if on_time != spec["innerNot"]:
                good += 1
                roles[key] = "限制" if spec["outerNot"] else "支持"
            else:
                bad += 1
                roles[key] = "支持" if spec["outerNot"] else "反驳"
    if conflict:
        verdict = "冲突"
    elif bad:
        verdict = "支持" if spec["outerNot"] else "反驳"
    elif not exhaustive:
        verdict = "待定"
    elif not good:
        verdict = "不适用"
    else:
        verdict = "反驳" if spec["outerNot"] else "支持"
    return dict(state="OK", verdict=verdict, roles=roles, complete=exhaustive and not conflict,
                scope="four" if closed else "open")



def source_check():
    """Check names, cardinalities and arrow targets against the frozen 44–51 table."""
    original = {
        "specs/003-design-pyramids/entity-coverage.md": "b42ba0eb5906f19d26add448fb1ab4c4e77d183009715e96d18c9c76541562cc",
        "docs/architecture/entities/06-knowledge.md": "66e31c297ae2cfc2a2ab532c37e10b046bbef0c898a1b4f4c6f59001e93781f3",
        "docs/architecture/entities/structures.md": "2fd4e9081b00e872b0d238bd6f4b8309432a9e4ef5666e51e3a92c75dbfd1b3a",
        "docs/domain/KNOWLEDGE-V2.md": "503a865de8e39f3922f10168dfeb358b02299e9209b86f7032b044811e4d5b0f",
        "docs/domain/DIMENSIONS.md": "25ecf6a75053bf0a39c13ad927b3d820ae9e178f5a9872c1513d74ac06328296",
        "docs/domain/PYRAMIDS.md": "769c5e17488a88cdf92d2b0fb4353767f79799e8f6e4f6e9212d3a25141bf3e5",
    }
    for path in original:
        need(sha256((SOURCE / path).read_bytes()).hexdigest() == original[path], path)
    migration = (SOURCE / "specs/003-design-pyramids/entity-coverage.md").read_text().splitlines()
    for n, old in enumerate(("Proposition", "Case", "Variant", *KINDS), start=41):
        need(migration[n+9].startswith(f"| {n} | `{old}` |"), old)
    need("已归并 | 44–51 共用主张身份" in migration[50], "old 41")
    need("已归并 | 06 实体关系" in migration[52], "old 43")
    rows = (SOURCE / "docs/architecture/entities/06-knowledge.md").read_text()
    ref_ids = dict(zip("N03 N04 15 16 25 39 40 45 46 47 49 56 58 65 N19 N20".split(),
                       "GameBuild GameRule Player Team AtomicAction PhaseStrategy MatchStrategy Procedure TacticalMethod ConditionalRule CognitiveModel FeatureDefinition FeatureValue Evidence StudyProtocol SampleSet".split(), strict=True))
    count = 0
    references = 0
    for i, kind in enumerate(KINDS):
        part = rows.split(f'## {44+i}　K{i}·')[1].split('<a id=')[0]
        need(part.splitlines()[0].endswith(" · " + kind), kind)
        attrs = []
        for line in part.splitlines():
            if not line.startswith("| `"):
                continue
            key, target, multi, reverse, _ = (x.strip() for x in line.strip("|").split("|"))
            key = key.strip("`")
            attrs.append(key + {"1":"", "1..多":"+", "0..多":"*", "0..1":"?"}[multi])
            if target.startswith("→"):
                refs = [ref_ids[x] for x in re.findall(r"\[([A-Z0-9]+) ", target)]
                need(TARGETS[key] == " ".join(refs) and reverse == "0..多", key)
                references += 1
            else:
                need(key not in TARGETS and reverse == "—", key)
            count += 1
        need(" ".join(attrs) == ATTRS[i], kind)
    return count, references


def rejection(fn, *args, **kwargs):
    try:
        fn(*args, **kwargs)
    except ValueError as e:
        return str(e)
    raise AssertionError((fn, args, kwargs))


def structural_tests():
    from copy import deepcopy
    fields, refs = source_check()
    root = cards()
    need(len(root) == 9 and {validate(item) for item in root.values()} == {f"K{i}" for i in range(8)}, "coverage")
    for old in ("Proposition", "Variant"):
        invalid = card()
        invalid["ref"] = f"{old}/R@1"
        rejection(validate, invalid)
    deleted = 0
    for ref, c in root.items():
        bad = card(ref)
        bad["level"] = "K" + str((int(c["level"][1])+1) % 8)
        rejection(validate, bad)
        for spec in ATTRS[int(c["level"][1])].split():
            if spec.endswith(("?", "*")):
                continue
            bad = card(ref)
            del bad["attrs"][spec.rstrip("+")]
            rejection(validate, bad)
            deleted += 1
        for k in c["attrs"].keys() & TARGETS.keys():
            bad = card(ref)
            bad["attrs"][k] = ["Category/P07@1"] if type(c["attrs"][k]) is list else "Category/P07@1"
            rejection(validate, bad)
    for ref, action in [
        ("Term/handover@1", lambda a: a["boundaries"].pop()),
        ("Term/handover@1", lambda a: a.pop("unit")),
        ("Procedure/resume@1", lambda a: a["steps"][1].pop("feedback")),
        ("TacticalMethod/parallel@1", lambda a: a["sequence"][0].update(parents=[3])),
        (R, lambda a: a.update(signals=["FeatureValue/slack@1"])),
        (LEAVE, lambda a: a.update(probe=dict(ms=[1, 2]))),
        (ALWAYS, lambda a: a.update(statement_type="概率")),
        ("CognitiveModel/block@1", lambda a: a["predictions"][0].pop("frozen")),
        ("StrategicJudgment/cover@1", lambda a: a.update(criteria=["Procedure/resume@1"])),
        ("Style/attack@1", lambda a: a.update(samples=[])),
    ]:
        bad = deepcopy(root[ref])
        action(bad["attrs"])
        rejection(validate, bad)
    need(root == cards(), "input mutation")
    for stamp in ("2026-01-01X12:00:00Z", "2026-02-29T00:00:00Z", "2026-01-01T12:00:00.0000001Z"):
        bad = card("CognitiveModel/block@1")
        bad["attrs"]["predictions"][0]["frozen"] = stamp
        rejection(validate, bad)
    need(utc("2026-01-01T12:00:00.000001Z").microsecond == 1, "UTC precision")
    print("44–51 原卡专属字段", fields, "其中引用字段", refs, "样例", len(root),
          "缺必填拒绝", deleted, "错层拒绝", len(root), "定向反例 10")

    # Historical navigation labels are only evidence of the source namespace, never migrated IDs.
    old = {}
    for path, letter, expected in [("DIMENSIONS", "K", 6), ("PYRAMIDS", "K", 6), ("KNOWLEDGE-V2", "L", 7)]:
        lines = (SOURCE / f"docs/domain/{path}.md").read_text().splitlines()
        old[path] = [s.split("|")[1].strip() for s in lines if re.match(r"^\| " + letter + r"\d ", s)]
        need([s[:2] for s in old[path]] == [letter+str(i) for i in range(expected)], path)
        print(path, " / ".join(old[path]))


def timing_tests():
    for path, digest in (
        (D / "09-ai-review/bridge.json", "3baa8069441e1f3564b52f61fa5b47f70f32f54ea584972dfb1e97e5cea1c16d"),
        (D / "09-ai-review/09C-vectors.json", "58cb198f24911b21d2b177f93da4564d44a53e3d3e817a59885ddcd2349aae45"),
        (P / "12/0002/out/fixture.json", "25efa425ae165b5924f3b6a0885d1a8a3cd6e89f33dc892d6ad39dde6bb9a935"),
        (P / "12/0002/out/opportunities.csv", "50a8863cbe1de1bcb904e770f4a0e2b92bafecffcd6fc736162a6dff40774866"),
    ):
        need(sha256(path.read_bytes()).hexdigest() == digest, str(path))
    vector = json.loads((D / "09-ai-review/09C-vectors.json").read_text())
    cost = vector["responses"][0]["cells"]["cost"]
    need([cost[k] for k in ("route_known_ms", "route_ready_ms", "through_ms")] ==
         [1512000, 1512000, 1560000], "guarantee")
    base = json.loads((D / "09-ai-review/bridge.json").read_text())
    fixture = json.loads((P / "12/0002/out/fixture.json").read_text())
    r = fixture["rules"]
    f = base["prior"]
    need((base["scope"], base["clock"], base["match"], base["build"], base["actor"], base["task_root"],
          base["question"], base["members"], base["revisions"]) ==
         ("synthetic-only", "game-ms", "FG-01", "G1", "A", "FG-01/A/1", "FG-01/A/1/S",
          ["a9", "a10", "a11", "a12"], ["F1", "T1", "V1", "R1"]), "identity")
    need((f["goal_ms"], f["inclusive"], f["route"], f["guaranteed"], f["evidence"]) ==
         (1488000, True, "S", True, ["E06.a", "E06.b", "E06.c", "E06.d"]), "scope")
    need((r["party"], r["motion"], r["rounding"], r["endpoint"]) ==
         (4, "same_speed_clear_outer", "ceil_ms", "inclusive"), "fixture")
    t = r["preparation_ms"] + -(-1000 * fixture["layouts"]["G1"]["outer_u"] // r["speed_u_per_s"])
    need((t, f["travel_ms"], f["delivered_ms"], f["release_ms"], f["deadline_ms"]) ==
         (42000, 42000, 1512000, 1512000, 1560000), "timing")
    result = time_check(received=f["delivered_ms"], released=f["release_ms"], goal=f["deadline_ms"], travel=t)
    need(result == dict(latest=1518000, slack=6000, eligible=True), "F1")
    print("F1", result)
    tests = [
        ("early", dict(received=1500000, released=1500000), (1518000, 6000, True)),
        ("T", dict(released=1522000, as_of=1522000), (1518000, -4000, False)),
        ("L", dict(received=1522000, as_of=1522000), (1518000, -4000, False)),
        ("U", dict(released=None), (1518000, None, None)),
        ("E", dict(released=1518000, as_of=1518000), (1518000, 0, True)),
        ("E+1", dict(released=1518001, as_of=1518001), (1518000, -1, False)),
        ("strict", dict(released=1518000, as_of=1518000, allow_equal=False), (1517999, 0, False)),
        ("unknown edge", dict(released=1518000, as_of=1518000, allow_equal=None), (None, 0, None)),
        ("hidden", dict(received=1522000), (1518000, None, None)),
        ("missing receipt", dict(received=None), (1518000, None, None)),
        ("D6", dict(travel=None), (None, None, None)),
        ("D7", dict(clear=None), (1518000, 6000, None)),
        ("veto", dict(received=None, clear=False), (1518000, None, False)),
        ("lower bound", dict(released=None, received=1522000, as_of=1522000, allow_equal=None), (None, None, False)),
        ("extend", dict(goal=1561000, released=1518500, as_of=1518500), (1519000, 500, None)),
        ("missing goal", dict(goal=None), (None, None, None)),
        ("recover", dict(), (1518000, 6000, True)),
    ]
    for name, changes, (latest, slack, eligible) in tests:
        actual = time_check(**changes)
        need(actual["latest"] == latest and actual["slack"] == slack and actual["eligible"] is eligible, name)
        print(name, latest, slack, eligible)
    need(rejection(time_check, as_of=1511000) == "PREFIX_UNAVAILABLE", "early cutoff")
    for changes in [dict(travel=True), dict(received=1.0), dict(as_of=-1), dict(clear=1), dict(allow_equal=1)]:
        rejection(time_check, **changes)
    prop = base["scenario"]["diff"]["proposed_ms"]
    need(base["scenario"]["parent"] == "FG-01/F1" and prop >= f["release_ms"] and
         prop+t-f["deadline_ms"] == 4000 and time_check() == result, "S")
    print("S 另设持续通行，预计晚 4000。初始余量不变。")
    # A separate reveal after the initial decision has been checked.
    after = base["after"]
    need((after["started_ms"] - f["delivered_ms"], after["arrived_ms"] - after["started_ms"],
          after["arrived_ms"] - f["deadline_ms"]) == (28000, 42000, 22000), "reveal")
    print("揭晓 送达至实启 28000 实启至到达端点差 42000 实到晚 22000")


def evidence_tests():
    # Timely labels, independent of the blind F1 exercise. V1 only.
    with (P / "12/0002/out/opportunities.csv").open(newline="") as source:
        data = list(csv.DictReader(source))
    need(len(data) == 7 and len({(r["match"], r["opportunity"]) for r in data}) == 7, "seven")
    need(all(r["build"] == "G1" and r["study"] == "R-FERRY" and
             int(r["ready_rel_s"]) <= -int(r["outer_s"]) for r in data), "V1")
    def by_choice(choice):
        group = [r for r in data if r["adopt"] == choice]
        judged = [r for r in group if r["arrive_rel_s"]]
        return len(group), len(judged), sum(int(r["arrive_rel_s"]) <= 0 for r in judged)
    need((by_choice("yes"), by_choice("no"), by_choice("unknown")) == ((4, 3, 2), (2, 2, 1), (1, 1, 0)), "outcomes")
    for choice, late, match, window in [("yes", True, "FG-02", "B"), ("no", False, "FG-05", "A")]:
        witnesses = [(r["match"], r["opportunity"]) for r in data if r["adopt"] == choice
                     and r["arrive_rel_s"] and (int(r["arrive_rel_s"]) > 0) == late]
        need(witnesses == [(match, window)], "counterexample")
    print("K4 及时组 2/3（缺到场 1），其余已判选择组 1/2，选择未知 1。反例 FG-02/B、FG-05/A。")

    # Small local counterexamples, each changes the relevant predicate while holding a neighbour fixed.
    team = {"a9", "a10", "a11", "a12"}
    def on_site(observed, complete):
        # Same instant and identity. A short roster is negative only under complete coverage.
        return True if team <= observed else (False if complete else None)
    need(on_site(team, True) and on_site({"a9"}, True) is False
         and on_site({"a9"}, False) is None, "K0")
    on_time = lambda feedback: None if feedback is None else feedback < 160000
    need([on_time(t) for t in (159500, 160000, 162000, None)] == [True, False, False, None], "K1")
    def parallel(start, end, stock):
        return max(start, 15000) < min(end, 30000) and stock >= 50+50
    need(parallel(20000, 40000, 100) and not parallel(30000, 40000, 100)
         and not parallel(20000, 40000, 99), "K2")
    def leave(lock, substitute):
        if lock is True and substitute is False:
            return "排除"
        if lock is False or substitute is True:
            return "继续比代价"
        return "待核"
    need([leave(True, k) for k in (False, None, True)] == ["排除", "待核", "继续比代价"]
         and time_check()["eligible"] is True, "K3 separate")
    p = card("CognitiveModel/block@1")["attrs"]["predictions"][0]
    def predict(ms):
        return [name for name, (lo, hi) in [("守", p["interval"]), ("过", (0, 6000))] if lo <= ms <= hi]
    need([predict(t) for t in (5999, 6000, 6001)] == [["过"], ["守", "过"], ["守"]], "K5")
    def feasible(free):
        # Release instant after a left-closed right-open duty segment. New order comes second.
        return time_check(released=free, as_of=free)["eligible"]
    need(feasible(1518000) is True and feasible(1525000) is False, "K6")
    def ratio(options):
        independent = {}
        for key, free, choice in options:
            need(independent.setdefault(key, (free, choice)) == (free, choice), "conflicting choice")
        eligible = [c for can, c in independent.values() if can is True]
        n = sum(c == "攻" for c in eligible)
        m = sum(c is None for c in eligible)
        size = len(eligible)
        return ((n, size-m) if size-m else None, (n, n+m, size) if size else None)
    pool = [(k, True, value) for k, value in zip("ABCDE", ["攻", "攻", "攻", "守", None], strict=True)]
    rest = [("F", False, "守"), ("G", None, None), ("H", False, None)]
    need(ratio(pool+pool[:1]+rest) == ((3, 4), (3, 4, 5)) and ratio(rest) == (None, None), "K7")
    need(ratio([("A", True, "守")]+pool[1:]) == ((2, 4), (2, 3, 5)), "K7 flip")
    need(ratio([("A", True, "守"), ("B", True, "守")]+pool[2:]) == ((1, 4), (1, 2, 5)), "K7 refute")
    rejection(ratio, pool+[("A", True, "守")])
    print("K0 齐员 K1 严格截止 K2 交集与库存 K3 留守 K5 双命中 K6 互斥 K7 自主 3/4 → 2/4")


def k4_tests():
    from copy import deepcopy
    from itertools import product

    group = k4_cards()
    roster = k4_rows()
    need(group[ALWAYS] == card(ALWAYS), "old card shape")
    need([tuple(k4_binding(c)[k] for k in ("outerNot", "innerNot")) for c in group.values()] ==
         [(True, False), (False, True), (False, False)], "negation")
    need(len({canonical(k4_binding(c)) for c in group.values()}) == 3, "distinct")

    def four_answers(rows):
        return [k4_judge(c, rows, closed=True)["verdict"] for c in group.values()]

    base = ["支持", "反驳", "反驳"]
    unknown = ["待定"] * 3
    actual = [k4_judge(c, roster, closed=True) for c in group.values()]
    need([r["verdict"] for r in actual] == base, "base")
    need([[r["roles"][k] for k in FOUR] for r in actual] == [
        ["限制", "支持", "限制", "待定"],
        ["反驳", "支持", "反驳", "待定"],
        ["支持", "反驳", "支持", "待定"]], "case roles")
    for indices, expected in [({1}, ["待定", "反驳", "待定"]), ({0, 2}, ["支持", "待定", "反驳"]),
                              ({0, 1, 2}, unknown)]:
        withdrawn = [(k, e, None if i in indices else value) for i, (k, e, value) in enumerate(roster)]
        need(four_answers(withdrawn) == expected, "withdraw")
        print("K4 仅撤终点", sorted(FOUR[i] for i in indices), expected)
    whole = [(k, True, True) for k in FOUR]
    need(four_answers(whole) == ["反驳", "反驳", "支持"], "proof of all")
    need([k4_judge(c, whole, closed=False)["verdict"] for c in group.values()] == four_answers(whole[:-1]) == ["待定", "反驳", "待定"], "no exhaustion")
    need(four_answers([(k, False, None) for k in FOUR]) == ["不适用"]*3, "empty")
    need(four_answers([]) == unknown, "missing roster")
    need(four_answers([(k, True, False) for k in FOUR]) == ["支持", "支持", "反驳"], "total failure")
    need(four_answers([(FOUR[0], None, False)]+roster[1:]) == base, "unknown other")
    need(four_answers([(FOUR[0], None, False)]+whole[1:]) == ["待定", "反驳", "待定"], "unknown witness")
    need(four_answers(roster+[roster[1]]) == base, "same root")
    need(four_answers(roster+[(FOUR[1], True, True)]) == ["冲突"]*3, "contradictory outcome")
    need(four_answers(roster+[(FOUR[1], False, None)]) == ["冲突"]*3, "contradictory membership")
    need(four_answers([(FOUR[0], True, "冲突")]+roster[1:]) == ["冲突"]*3, "in domain")
    need(four_answers([(FOUR[0], False, "冲突")]+roster[1:]) == base, "out of scope")
    need(k4_judge(None, None, closed=False, authorized=False) == {"state":"UNAVAILABLE"}, "permission before lookup")
    for row in [(FOUR[0], 1, True), (FOUR[0], True, 0), ("FG-06/A", True, True),
                (FOUR[0], "未知", None), ([], True, False), (FOUR[0],), None,
                (FOUR[0], True, 1.0), (FOUR[0], True, []), (FOUR[0], False, "", None)]:
        rejection(k4_judge, group[ONE], [row], closed=True)
    for mode in (1, 0, None, "false"):
        rejection(k4_judge, group[ONE], roster, closed=mode)
    for permission in (False, None, 1, "true"):
        need(k4_judge(None, None, closed=1, authorized=permission) == {"state": "UNAVAILABLE"},
             "denial before structure")
    # Simulate the same already-registered business key. A new proof or changed expression cannot replay.
    def body(c, rows, closed):
        k4_binding(c)
        grouped = _k4_receipts(rows, closed)
        # All other binding fields are fixed. Only exact duplicate rows and transport order are inert.
        distinct = sorted(canonical((k, e, t)) for k in grouped for e, t in grouped[k])
        return canonical([c, distinct, closed])
    registered = body(group[ONE], roster, True)

    def retry(c, rows, *, closed, authorized=True):
        if authorized is not True:
            return {"state":"UNAVAILABLE"}
        need(body(c, rows, closed) == registered, "KEY_CONFLICT")
        return k4_judge(c, rows, closed=closed, authorized=authorized)
    need(retry(group[ONE], roster, closed=True)==actual[0], "retry")
    need(retry(group[ONE], tuple(map(list, roster[::-1]*2)), closed=True) == actual[0], "retry order")
    need(retry(None, None, closed=1, authorized=False)=={"state":"UNAVAILABLE"}, "denied retry")
    extra = (FOUR[3], True, False)
    for c, cases, mode in [(group[ALL], roster, True), (group[ONE], whole, True), (group[ONE], roster, False),
                           (group[ONE], roster+[extra], True), (group[ONE], [extra]+roster, True)]:
        need(rejection(retry, c, cases, closed=mode)=="KEY_CONFLICT", "different request")
    for eligibility in (None, False, True, "冲突"):
        row = (FOUR[3], eligibility, True)
        other = (FOUR[3], eligibility, None)
        need(body(group[ONE], [row], True) != body(group[ONE], [other, row], True)
             == body(group[ONE], [row, other, row], True), "do not hide distinct receipts")
    # Editing must not silently replace the meaning of an approved Ref.
    bad = deepcopy(group[ONE])
    bad["ref"] = ALWAYS
    rejection(k4_binding, bad)
    edited = deepcopy(group[ALL])
    edited["attrs"]["protocol"] = "StudyProtocol/R-FERRY@2"
    rejection(k4_binding, edited)
    original = group[ONE]["attrs"]["limits"][-1]
    malformed = [[], [original, original], [original.replace("/1 ", "/2 ")], [original+" "],
                 [original.replace('"outerNot":true', '"outerNot":false,"outerNot":true')]]
    for key, value in [("outerNot", 1), ("innerNot", "false"), ("innerNot", True),
                       ("endpoint", "isLate"), ("domain", "R-FERRY/V2/G1"),
                       ("eligibility", "other"), ("exceptions", ["interruption"]),
                       ("source", group[ALL]["claim"]), ("extra", None)]:
        malformed.append(["K4Q/1 " + canonical(dict(k4_binding(group[ONE]), **{key:value}))])
    for records in malformed:
        bad = deepcopy(group[ONE])
        bad["attrs"]["limits"] = ["G1练习，未经留出", *records]
        rejection(k4_binding, bad)
    print("K4 旧版、复写、域、枚举绑定等拒绝", len(malformed)+2)

    # Independent oracle: complete all missing binary endpoints, then use any/all directly.
    count = 0
    for vector in product((True, False, None), repeat=4):
        trials = product(*[(True, False) if val is None else (val,) for val in vector])
        direct = [(any(not v for v in t), all(not v for v in t), all(t)) for t in trials]
        expected = [("待定" if len(set(col)) > 1 else ("支持" if col[0] else "反驳"))
                    for col in zip(*direct)]
        need(four_answers([(k, True, v) for k, v in zip(FOUR, vector, strict=True)]) == expected, vector)
        count += 1
    print("K4 四窗穷举", count, "组，三项对照", count*3, "项")


def k4_receipt_tests():
    """Repeat one reading twice, interleave another and retain every unrelated authorized role."""
    from itertools import product

    roster = k4_rows()
    statuses = list(product((True, False, None, "冲突"), repeat=2))
    same = changed = 0
    for c, closed in product(k4_cards().values(), (False, True)):
        base = k4_judge(c, roster, closed=closed)
        for i, key in enumerate(FOUR):
            others = roster[:i] + roster[i+1:]
            pending = dict(base, verdict="冲突", complete=False,
                           roles={**base["roles"], key: "待定"})
            for left in statuses:
                first = (key, *left)
                single = k4_judge(c, others+[first], closed=closed)
                if left[0] == "冲突" or left == (True, "冲突"):
                    need(single == pending, "single relevant conflict")
                elif left[0] is False:
                    need(single["roles"][key] == "不可比" and single["verdict"] != "冲突",
                         "single excluded")
                elif left[0] is None:
                    need(single["roles"][key] == "待定" and single["verdict"] != "冲突"
                         and not single["complete"], "single undecided")
                for right in statuses:
                    rows = [first, *others, first, (key, *right)]
                    expected = single if left == right else pending
                    for order in (rows, rows[::-1]):
                        need(k4_judge(c, order, closed=closed) == expected, "out-of-order readings")
                        need(k4_judge(c, order, closed=closed, authorized=False)
                             == {"state": "UNAVAILABLE"}, "withdrawn binding")
                    same += left == right
                    changed += left != right

        # Two affected windows, three distinct bodies each. No conflict can mask another.
        mixed = roster + [(key, e, val) for key, e in zip(FOUR[:2], (False, None), strict=True)
                          for val in (False, True)]
        expected = dict(base, verdict="冲突", complete=False,
                        roles={**base["roles"], FOUR[0]: "待定", FOUR[1]: "待定"})
        need(k4_judge(c, mixed, closed=closed) == expected ==
             k4_judge(c, mixed[::-1], closed=closed), "multiple collisions")
        rejection(k4_judge, c, mixed+[(FOUR[2], 1, True)], closed=closed)
        # Freshly verified independent version and request, retaining only the repaired source.
        need(k4_judge(c, k4_rows(), closed=closed, authorized=True) == base, "fresh binding")
        need(k4_judge(c, mixed, closed=closed) == expected, "old collision still present")
    need((same, changed) == (384, 5760), "reading pairs")
    print("K4 每组一份重送后再混入一份，正序和倒序分别验权。同体", same, "异体", changed)


if __name__ == "__main__":
    structural_tests()
    timing_tests()
    evidence_tests()
    k4_tests()
    k4_receipt_tests()
