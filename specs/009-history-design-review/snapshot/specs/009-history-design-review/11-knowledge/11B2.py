"""T063 复算目录、选路与关系。只读教学演算，不调用旧程序或产品。"""
from pathlib import Path
from collections import defaultdict, Counter
from graphlib import TopologicalSorter, CycleError
from itertools import product
from hashlib import sha256
import csv
import json
import re
import sys

K = Path(__file__).resolve().parent
P = K.parents[2] / "outputs/design-pilot/kpx-01"
W = P / "11/0002/out"
D = P / "source/docs/domain"
locks = json.loads((K.parent / "history/sources.json").read_bytes())["11"]["sources"]


def rows(path):
    if path.parent == W:
        assert sha256(path.read_bytes()).hexdigest() == locks[path.relative_to(K.parents[2]).as_posix()]
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.reader(stream))[1:]


def fields(line):
    return [part.strip() for part in line.strip("|").split("|")]


def unique(pairs):
    result = {}
    for k, v in pairs:
        assert k not in result, k
        result[k] = v
    return result


src = json.loads((D / "knowledge_atlas.json").read_bytes())
atlas = src["nodes"]
raw = rows(W / "professions.csv") + rows(W / "questions.csv")
addresses = unique((r[0], r) for r in raw)
assert [r[:10] for r in raw] == rows(P / "work/atlas-inputs.csv")
assert src["version"] == "2.1" and set(addresses) == set(atlas)
doc = (D / "KNOWLEDGE-COMBINATIONS.md").read_text(encoding="utf-8")
local = (D / "KNOWLEDGE-LAYERS.md").read_text(encoding="utf-8")
prose = unique((line[2:7], fields(line)) for line in (doc + "\n" + local).splitlines()
               if re.match(r"^\| [PX]\d\d\.\w ", line))
assert set(prose) == set(atlas)
roots = [f"X{n:02d}" for n in range(1, 25)]
checks = (D.parent / "architecture/knowledge-analysis/combinations.md").read_text(encoding="utf-8")
maps = unique((s[3:6], re.findall(r"\[(X\d\d)\]", s))
              for s in doc.splitlines() if s.startswith("| [P"))
assert checks.count("本期组合复核要点") == len(roots)
for root in roots:
    v = src["towers"][root]
    assert "## " + root + "　" + v["title"] in doc
    assert "**" + v["question"] + "** " + v["note"] in doc
    assert [k for k in addresses if k.startswith(root)] == v["nodes"]
words, ports, extra = [], {}, {}
for k, r in addresses.items():
    v = atlas[k]
    assert r[1] == src["towers"][k[:3]]["title"]
    assert r[2:8] == [v["name"], v["output"], "、".join(v["dimensions"]), v["extra"] or "",
                        v["check"], " ".join(v["inputs"])], k
    assert r[9].split() == src["used_by"][k]
    if k.startswith("P"):
        assert prose[k] == [k + " " + r[2], r[3], r[4], r[5], r[6]], (k, prose[k])
        continue
    assert prose[k] == [k + " " + r[2], str(v["height"]), "、".join(v["inputs"]),
                        r[4], r[3], r[6]], k
    different = [d for d in re.findall(r"[PX]\d\d\.\w", r[3]) if d not in v["inputs"]]
    if different:
        extra[k] = different
    assert r[8].split() == different
    for i, (word, role) in enumerate(zip(v["dimensions"], r[16].split("/"), strict=True), 1):
        assert role[0] in "问值域法证出限" and role[1:]
        words.append([k, str(i), word, role[0], role[1:]])
    for i, (d, rule) in enumerate(zip(v["inputs"], r[11].split("/"), strict=True), 1):
        ports[f"{k}.{i}"] = (d, rule[0], rule[1:], "原")
assert extra == {"X06.b": ["P06.1", "P06.5"]}
assert words == [v for v in rows(W / "terms.csv") if v[0].startswith("X")]
assert len(words) == 314
inputs = rows(W / "dependencies.csv")
binding = unique((c + "." + i, (d, role, rule, origin)) for c, i, d, role, rule, origin, *_ in inputs)
assert {k: b for k, b in binding.items() if b[-1] == "原"} == ports
assert Counter(v[0][0] for v in ports.values()) == {"P": 146, "X": 84}
assert Counter(v[0][0] for v in binding.values()) == {"P": 166, "X": 86}
assert Counter(v[1] for v in binding.values()) == {"必": 168, "否": 12, "条": 70, "选": 2}
assert {k: d for k, (d, _, _, s) in binding.items() if s == "原文字"} == {
    "X06.b.4": "P06.1", "X06.b.5": "P06.5"}
for c, i, d, role, rule, origin, path, value in inputs:
    assert path == f"supply.{c}.{i}" and value == addresses[d][17 if d.startswith("P") else 13]
    assert rule and origin and value and c.startswith("X") and c in atlas
for k in atlas:
    assert src["used_by"][k] == [p[:5] for p, b in ports.items() if b[0] == k]
    if k.startswith("X"):
        indexes = sorted(int(p[6:]) for p in binding if p.startswith(k))
        assert indexes and indexes == list(range(1, 1 + len(indexes)))
for key in maps:
    assert maps[key] == sorted({p[:3] for p, b in ports.items() if b[0].startswith(key)})
assert len(maps) == 19


def reverse(table):
    users = defaultdict(set)
    for p, spec in table.items():
        users[spec[0]].add(p[:5])
    return users


def active(table):
    graph = {name: set() for name in atlas}
    for p, spec in table.items():
        graph[p[:5]].add(spec[0])
    return graph


def walk(graph, name):
    used, stack = set(), [name]
    while stack:
        key = stack.pop()
        if key not in used:
            used.add(key)
            stack.extend(graph[key])
    return used


old, rev = reverse(ports), reverse(binding)
assert {k for k in atlas if k[0] == "P" and not rev[k]} == {"P08.0"}
assert len([k for k in atlas if k[0] == "P" and not old[k]]) == 12
assert rev["P06.4"] == {"X02.a", "X03.b", "X15.b"}
assert rev["P06.1"] == {"X06.b", "X18.a"}
g = active(binding)
assert len(tuple(TopologicalSorter(g).static_order())) == 182
assert sum(map(len, g.values())) == len(binding)
for c, d in [("X04.a", "X04.c"), ("X10.d", "X23.c"), ("P06.4", "X02.d"),
             ("X18.b", "X18.d"), ("X14.a", "X24.a")]:
    try:
        tuple(TopologicalSorter({**g, c: g[c] | {d}}).static_order())
    except CycleError as err:
        assert c in err.args[1] and d in err.args[1]
    else:
        raise AssertionError((c, d))
print("原件、正反查、文字补录及 5 次反插环已核。24 根 83 节 314 词，230 → 252 端")


def audit_sections():
    nodes, ends, titles = {}, {}, []
    for start in (1, 7, 13, 19):
        page = (K / f"11B2-X{start:02d}.md").read_text(encoding="utf-8")
        sections = re.split(r"^## (X\d\d)\b", page, flags=re.MULTILINE)
        assert sections[1::2] == roots[start-1:start+5], (start, sections[1::2])
        for root, body in zip(sections[1::2], sections[2::2], strict=True):
            titles.append(root)
            for line in body.splitlines():
                if not re.match(r"^\|\s*X\d\d\.[a-d]", line):
                    continue
                key, a, b, c = fields(line)
                table = nodes if len(key) == 5 else ends
                assert key.startswith(root) and key not in table and a and b and c
                if table is nodes:
                    assert re.search(".*?".join(map(re.escape, atlas[key]["dimensions"])), a), key
                else:
                    d, role = binding[key][:2]
                    assert a.split()[0] == d and b.startswith(role), (key, d, role)
                table[key] = a, b, c
    assert titles == roots and set(nodes) == {k for k in atlas if k.startswith("X")}
    assert set(ends) == set(binding), set(ends) ^ set(binding)
    print("逐题交接表", len(titles), len(nodes), len(ends))
    return nodes, ends


def inspect(code, nodes, ends):
    """显示静态教学条目和返回契约。无实局取值。"""
    if code in roots:
        root = src["towers"][code]
        print(root["question"], "默认出口", root["nodes"][-1])
        keys = root["nodes"]
    elif code in nodes:
        keys = [code]
    elif code in ends:
        keys = [code[:5]]
    else:
        raise SystemExit("例：X06、X06.b 或 X06.b.4")
    for key in keys:
        row = addresses[key]
        print("\n", key, row[1], row[2], "原目标", row[3], "原判据", row[6])
        print("进入", row[10], "原修订依据", row[15])
        for node, seq, term, role, meaning in words:
            if node == key:
                print("  ", node, seq, term, role, meaning)
        print(*nodes[key], sep="\n")
        for port in sorted(k for k in ends if k.startswith(key)):
            if code in ends and port != code:
                continue
            d, role, rule, source = binding[port]
            print("supply." + port, role, rule, "出处", source)
            print("  ", *ends[port], sep="  ")
            print("  上游原主结果", addresses[d][17 if d.startswith("P") else 13])
        print("直接消费者", sorted(k for k, b in binding.items() if b[0] == key))


def verdict(role, gate, facts):
    """单个必需分量，无权读时由外层先拒绝。facts 仅含同口、同域、已裁为等价的来源。"""
    if role == "条" and gate is not True:
        return "不适用" if gate is False else "待判分支"
    values = set(facts)
    if len(values) > 1:
        return "争议"
    if not values:
        return "撤附项" if role == "选" else "待补"
    if role == "否" and values == {"触禁"}:
        return "排除"
    return "已核"


def verify_edges():
    # 每一端单独打开、撤证、冲突、恢复。条件成立是测试输入，非从文本推测触发器。
    absent = Counter()
    for port, (upstream, role, rule, _) in binding.items():
        field = "supply." + port
        consumer = port[:5]
        assert consumer in rev[upstream]
        assert upstream in g[consumer]
        reading = (upstream, field, rule, "符合")
        contrary = (*reading[:3], "反证")

        def assess(facts, gate=True):
            if any(row[:3] != reading[:3] for row in facts):
                return "错绑"
            return verdict(role, gate, [row[3] for row in facts])
        assert assess([reading, reading]) == "已核"
        assert assess([(*reading[:1], field + ".old", *reading[2:])]) == "错绑"
        absent[assess([])] += 1
        assert assess([reading, contrary]) == assess([contrary, reading]) == "争议"
        if role == "条":
            assert assess([], None) == "待判分支" and assess([], False) == "不适用"
        if role == "否":
            assert assess([(*reading[:3], "触禁")]) == "排除"
        assert assess([reading]) == "已核"
    assert absent == {"待补": 250, "撤附项": 2}
    print("252 个端口各自开通、错绑、删证、冲突与复证，撤证时分量", dict(absent))


def branch_trials():
    # 只检下述选择开关。其余边留在可能引用图，不宣称全被读取。
    results = []
    for state, team, track, pressure, grade in product(
            ("领先", "落后", "相持", "未知"), (False, True), (False, True), (False, True), (False, True)):
        triggers = {"X23.c.3": state in ("领先", "相持"), "X23.c.4": state in ("落后", "相持"),
                    "X23.d.4": team, "X06.b.4": track, "X06.b.5": track, "X11.b.3": pressure,
                    "X18.d.1": grade, "X18.d.4": True, "X18.d.5": True}
        assert all(binding[p][1] == "条" for p in triggers)
        selected = {k: v for k, v in binding.items() if triggers.get(k, True)}
        view = active(selected)
        used = walk(view, "X23.d")
        assert ("X11.c" in used, "X12.c" in used) == {
            "领先": (True, False), "落后": (False, True), "相持": (True, True), "未知": (False, False)}[state]
        assert ("X14.d" in used) == team
        assert not ({"P12.0", "P12.1", "P12.2", "P12.3", "P12.4"} & used) or team
        assert {"P03.2", "P09.3"} <= used
        assert ("P06.0" in used) == (team or "X11.c" in used)
        assert ("X10.d" in used) == (pressure and "X11.c" in used)
        assert ("P06.1" in used) == ("P06.5" in used) == track
        assert ("X18.c" in view["X18.d"]) == grade and {"X18.a", "X18.b", "P16.4"} <= view["X18.d"]
        assert ("X06.b" in reverse(selected)["P06.1"]) == track
        assert "X18.a" in reverse(selected)["P06.1"]
        results.append(triggers)
    print("局势、团队、本人轨迹、持续施压、晋级与排课", len(results), "组")


def time_and_choice():
    """X03.d → X04.d 的课堂桌面题。假设 ABC 逐项输入与各位置已按本题独立核准。"""
    # 当前已在可行动位置。另派一人检查，移动含在检查上界。A、B 为两处可行点位。
    # 两种下情，各案相对维持的净收益，按已约定的最坏净收益排序。
    base = {"A": (20, 7), "B": (6, 16), "守": (0, 0)}
    # 除 P06.4 等待新信号外，其余条件在此课题成立。
    potential = {p for p in binding if p[:5] in walk(g, "X04.d")}
    assert len(potential) == 24
    first = potential - {"X03.b.3"}
    assert Counter(binding[p][0] for p in first if binding[p][0] in ("P02.3", "P09.3")) == {
        "P02.3": 2, "P09.3": 2}
    affected = walk(reverse({p: binding[p] for p in first}), "P04.3") - {"P04.3"}
    assert affected == {"X04.b", "X04.c", "X04.d"}

    def decide(*, delay=(12000, 12000), price=2, reserve=3, load=1, free=2,
               blocked=False, outcomes=base, reliable=True):
        assert delay[1] >= delay[0] >= 0
        # 12:40 的可选支路，12:56 含等。两秒交令。未知只撤依赖项。
        slack = tuple(776000 - 760000 - t - 2000 for t in reversed(delay))
        best = {k: min(v) for k, v in outcomes.items()}
        direct = max(best.values())
        no_report = sorted(k for k, v in best.items() if v == direct)
        direct_set = {k for k, v in best.items() if v == direct}
        opt = [max(vals) for vals in zip(*outcomes.values(), strict=True)]
        branches = [{k for k, v in outcomes.items() if v[i] == target}
                    for i, target in enumerate(opt)]
        change = any(b != direct_set for b in branches)
        reasons = []
        if slack[1] < 0:
            reasons.append("超时")
        if blocked:
            reasons.append("共用冲突")
        if price is not None and price > reserve:
            reasons.append("预算")
        if free is not None and load > free:
            reasons.append("负荷")
        if reasons:
            status = "排除"
        elif slack[0] < 0 or price is None or free is None:
            status = "条件"
        else:
            worst = min(opt if reliable else [*opt, direct]) - price
            status = "先查" if worst > direct else ("并列" if worst == direct else "直接")
        return slack, change, no_report, status, reasons

    assert decide() == ((2000, 2000), True, ["A"], "先查", [])
    assert decide(delay=(14000, 14000))[3] == "先查"
    assert decide(delay=(14000, 14001))[3] == "条件"
    assert decide(delay=(15000, 15000))[0:2] == ((-1000, -1000), True)
    assert decide(delay=(15000, 15000), price=None)[3:] == ("排除", ["超时"])
    assert decide(price=None)[3] == decide(free=None)[3] == "条件"
    assert decide(price=4, blocked=True, free=0)[3:] == ("排除", ["共用冲突", "预算", "负荷"])
    assert decide(reliable=False)[3] == "直接"
    assert decide(outcomes={**base, "B": (6, 6)})[:4] == ((2000, 2000), False, ["A"], "直接")

    # 查空的“新信号”开关先于 P06.4 的使用。旧答有权时留在原截止。
    signal = {"observer": "己方", "object": "替代点", "revision": "s1", "seen": 772000}

    def refresh(event, received, now, *, may_read=True, processed=(), budget=1):
        if not may_read:
            return "不可用"
        if (event["observer"], event["object"]) != ("己方", "替代点"):
            return "未命中"
        if received < event["seen"]:
            return "错时"
        if received > now:
            return "未送达"
        if budget < 1 or event["revision"] in processed:
            return "不再查"
        # 例题约定信号可信且仍有效，免再侦察。这里只重新核对剩余下令余量。
        return 776000 - now - 2000

    assert refresh(signal, 772000, 760000) == "未送达"
    assert refresh(signal, 772000, 772000) == 2000
    assert refresh(signal, 775000, 775000) == -1000
    assert refresh(signal, 772000, 775000) == -1000
    assert refresh(signal, 772000, 772000, budget=0) == "不再查"
    assert refresh(signal, 772000, 772000, processed=["s1"]) == "不再查"
    assert refresh(signal, 772000, 772000, may_read=False) == "不可用"
    assert refresh({**signal, "observer": "旁观"}, 772000, 772000) == "未命中"
    assert decide()[0] == (2000, 2000)
    print("X04.d 时限、要不要查、预算及失约退路、P04.3 影响、新信号与拒读已复核")


def line_review():
    """X06.b 只取终点及本人到访分量。任务、回执和条件轨迹各有独立修订。"""
    evidence = {
        "task": ("P05.3", "task@1", 160000, 155000),
        "A": ("P05.4", "lineA@1", 162000),
        "B": ("P05.4", "lineB@1", 152000),
        # 原题仅证第一次进入，未给离区时刻。没有全程轨迹不得承诺后续仍在区。
        "track": ("P06.5", "track@1", ((149000, None),)),
        "arrival": ("P06.5", "receipt@1", 144000),
        "cap": ("本人轨迹条件", "coverage@1", True),
    }
    sources = {"task": "X06.b.1", "A": "X06.b.2", "B": "X06.b.2",
               "track": "X06.b.5", "arrival": "X06.b.5"}
    impact = {"task": {"A", "B"}, "A": {"A"}, "B": {"B"}, "arrival": {"首访差"},
              "cap": {"首访", "首访差"}, "track": {"首访", "首访差"}}
    def lag(spans, received, *, changes_first=True, covered=True):
        # 本例固定有效进出在同刻送达之前。spans 由窗口内按时序去重的有效驻留段组成。
        if not covered or received is None:
            return "待补"
        for start, stop in spans:
            if changes_first is None and received in (start, stop):
                return "待补"
            if changes_first is False and received == stop:
                return 0
            if received <= start:
                return start - received
            if stop is None:
                return "待补"
            if received < stop:
                return 0
        return "未见后续到访"

    # 各栏单独访问，分开保留本窗首访和相对送达的差。提问不涉及辨认和意图。
    def one(col, data):
        if col in ("A", "B"):
            keys = ["task", col]
        else:
            keys = ["cap"]
            if data.get("cap", [None])[-1] is True:
                keys += ["track"] if col == "首访" else ["track", "arrival"]
        reads = []
        for key in keys:
            row = data.get(key)
            if key in sources and row:
                assert binding[sources[key]][0] == row[0]
            reads.append((sources.get(key, "selector"), row[1] if row else "scan-" + key, int(bool(row))))
        if any(k not in data for k in keys):
            answer = "待补"
        elif col in ("首访", "首访差"):
            answer = "不适用"
            if "track" in keys:
                spans = data["track"][2]
                if col == "首访":
                    answer = spans[0][0] if spans else "未见到访"
                else:
                    answer = lag(spans, data["arrival"][2])
        else:
            answer = "按时" if data[col][2] < data["task"][2 + (col == "B")] else "迟"
        return answer, reads

    def evaluate(data, cached=None, redo=None):
        values = {col: (cached[col] if cached and col not in redo else one(col, data))
                  for col in ("A", "B", "首访", "首访差")}
        pair = {values[c][0] for c in ("A", "B")}
        joint = "未达" if "迟" in pair else ("待补" if "待补" in pair else "达")
        return values, joint

    original, joint = evaluate(evidence)
    assert (original["A"][0], original["B"][0], original["首访差"][0], joint) == ("迟", "按时", 5000, "未达")
    for key, cols in impact.items():
        reduced = {k: v for k, v in evidence.items() if k != key}
        affected = {c for c, (_, reads) in original.items() if any(r[1] == evidence[key][1] for r in reads)}
        assert affected == cols
        limited = evaluate(reduced, original, affected)
        assert limited == evaluate(reduced)
        if key == "arrival":
            assert limited[0]["首访"][0] == 149000 and limited[0]["首访差"][0] == "待补"
        assert limited[1] == ("待补" if key in ("A", "task") else "未达")
        assert evaluate(evidence, limited[0], affected) == (original, joint)
    assert evaluate({**evidence, "A": ("P05.4", "lineA@2", 159500)})[1] == "达"
    assert evaluate({**evidence, "A": ("P05.4", "lineA@3", 160000)})[1] == "未达"
    off = {**evidence, "cap": ("本人轨迹条件", "coverage@2", False)}
    parts, joint = evaluate(off)
    assert parts["首访"] == ("不适用", [("selector", "coverage@2", 1)])
    assert evaluate(evidence, parts, impact["cap"]) == evaluate(evidence)
    assert joint == "未达"
    assert lag(evidence["track"][2], 150000) == "待补"
    # 另一题的完整覆盖已核到 157000。离区再入间隔与信号送达后的到访差分别计算。
    spans = ((149000, 151000), (154000, 156000))
    for receipt, expected in ((144000, 5000), (150000, 0), (151000, 3000),
                              (152000, 2000), (156000, "未见后续到访")):
        data = {**evidence, "track": ("P06.5", "track@2", spans),
                "arrival": ("P06.5", f"receipt@{receipt}", receipt)}
        tested = evaluate(data, original, impact["track"] | impact["arrival"])
        assert tested == evaluate(data) and tested[0]["首访差"][0] == expected
        assert tested[0]["首访"][0] == 149000
    assert lag(spans, 151000, changes_first=False) == 0
    assert lag(spans, 151000, changes_first=None) == lag(spans, 144000, covered=False) == "待补"
    print("X06.b 六份来源逐一删证，按实读重算与全取相同。本人轨关闭再开启与同刻已复核")


def effect():
    # 核 X05.a 的同口或组，要求本人可读的同域同一生效点，时钟精确到毫秒。
    def resolve(*values):
        good = {t for scope, kind, t, error in values
                if scope == "目标甲" and kind in {"生效", "唯一跃迁"} and error == 0}
        return next(iter(good)) if len(good) == 1 else ("争议" if good else "待补")

    proof = ("目标甲", "生效", 1224000, 0)
    transition = ("目标甲", "唯一跃迁", 1224000, 0)
    assert resolve(proof) == resolve(transition) == resolve(proof, transition) == 1224000
    assert resolve(("目标甲", "指令", 1223000, 0), ("目标甲", "唯一跃迁", 1224000, 1),
                   ("目标乙", "生效", 1224000, 0)) == "待补"
    assert resolve(proof, ("目标甲", "唯一跃迁", 1224001, 0)) == "争议"

    assert resolve(proof, ("目标甲", "唯一跃迁", 1225000, 0)) == "争议"

    def margin(own, other):
        # 本例两方区间可独立组合且端点可达。严格早于。
        lo, hi = other[0] - own[1], other[1] - own[0]
        return lo, hi, "有窗" if lo > 0 else "无窗" if hi <= 0 else "风险"

    window = 1222000, 1226000
    assert margin(window, (1228000, 1235000)) == (2000, 13000, "有窗")
    assert margin(window, (1218000, 1225000)) == (-8000, 3000, "风险")
    assert margin(window, (1222000, 1222000)) == (-4000, 0, "无窗")
    print("X05.a 同口替代、冲突及 X05.c 严格窗口通过")


def lessons():
    """COA3。四次真机会均抓住，四次假机会只改误追前的首答或停手反馈。"""
    expected = {"1": "X18.c", "2": "P16.4", "4": "X18.a", "5": "X18.b"}
    for slot, key in expected.items():
        assert binding["X18.d." + slot][:2] == (key, "必" if slot == "2" else "条")
    # 明确区分可达与某个用途获准取该输入。两处直读各撤一次，上游仍可由晋级支路到达。
    for slot in ("4", "5"):
        remaining = {p: v for p, v in binding.items() if p != "X18.d." + slot}
        assert expected[slot] in walk(active(remaining), "X18.d")

    def gate(mistakes, *, caught=4, allow=True, fresh=True, feedback=True):
        if not allow:
            return "不可用", ()
        reads = ("X18.d.2", "X18.d.1")
        if not fresh or not feedback:
            return "补测", reads
        return ("本关通过" if caught >= 3 and mistakes <= 1 else "本关未过"), reads

    def plan(diagnosis, *, allow=True, drills=True, eligible=False, caught=4):
        # 仅当题面另有合规的本关结果、先修、负荷与适用题时选进阶。无此输入不倒查晋级。
        if not allow:
            return "不可用", ()
        reads = ("X18.d.2", "X18.d.4", "X18.d.5")
        # 与 11B-trial.py 同义，None 为没有可用于排课的分项诊断。诊断齐全才考虑进阶。
        if not diagnosis:
            return "先补诊断", reads
        if not drills:
            return "待补练习", reads
        if eligible is True:
            return "进阶练习并延迟复测", reads
        if caught != 4:
            return "先说线索再操作", reads
        reasons = set()
        for identified, choice, executed in diagnosis:
            if identified is False:
                reasons.add("真假对照")
            elif identified is True and choice == "追":
                reasons.add("按据弃追")
            elif identified is True and choice == "停" and executed is False:
                reasons.add("取消并撤退")
            else:
                return "先说线索再操作", reads
        return (reasons.pop() if len(reasons) == 1 else "先说线索再操作"), reads

    wrong, choose, miss, unknown = ((False, "追", True), (True, "追", True),
                                    (True, "停", False), (None, None, None))
    for trace, label in ((wrong, "真假对照"), (choose, "按据弃追"),
                         (miss, "取消并撤退"), (unknown, "先说线索再操作")):
        assert gate(2)[0] == "本关未过" and plan([trace, trace])[0] == label
    assert plan([wrong, miss])[0] == "先说线索再操作"
    assert gate(1)[0] == gate(1, caught=3)[0] == "本关通过"
    assert gate(1, caught=2)[0] == "本关未过"
    assert plan([miss], eligible=True)[0] == "进阶练习并延迟复测"
    assert plan([miss], eligible=True, caught=3)[0] == "进阶练习并延迟复测"
    assert plan([miss], caught=2)[0] == "先说线索再操作"
    assert plan(None, eligible=True)[0] == plan(None)[0] == "先补诊断"
    assert gate(1, fresh=False)[0] == gate(1, feedback=False)[0] == "补测"
    assert plan([miss], drills=False)[0] == "待补练习"
    # 合答失效后以独立授权重建。检查某一用途只能取其分支。
    for admit, schedule in product((True, False), repeat=2):
        score, active_gate = gate(2, allow=admit)
        task, active_plan = plan([miss, miss], allow=schedule)
        assert (score == "本关未过") == admit and (task == "取消并撤退") == schedule
        assert active_gate == (("X18.d.2", "X18.d.1") if admit else ())
        assert active_plan == (("X18.d.2", "X18.d.4", "X18.d.5") if schedule else ())
    print("COA3 同分异课、错因混合、补测及晋级与排课用途独立撤回已核")


def team_amounts():
    """X14.c 同窗可付额，甲付款，乙承接。外增与新增预约只归乙。"""
    def book(*, opening=0, old_credit=0, paid=10, fee=1, credit=9, gain=7, reserved=0):
        # 旧在途已在上窗扣费，本窗付款含本笔费用。此题无坏账、冲回或其他分录。
        assert 0 <= old_credit <= opening and 0 <= credit <= paid - fee
        closing = opening - old_credit + paid - fee - credit
        parties = -paid, gain + old_credit + credit - reserved
        usable = sum(parties)
        assets = usable + reserved + closing - opening
        assert usable == gain - fee + opening - closing - reserved
        assert assets == gain - fee
        return parties, usable, closing, assets

    def compare(scheme, reference):
        a, b = (v - w for v, w in zip(scheme[0], reference[0], strict=True))
        delta = scheme[1] - reference[1]
        assert delta == a + b
        return a, b, delta, a >= -10 and b >= 0 and delta >= 0

    def receipt(at, *, before=True):
        if at is None or (at == 30000 and before is None):
            return (0, 9)
        return (9,) if at < 30000 or (at == 30000 and before) else (0,)

    base = book(paid=0, fee=0, credit=0, gain=0)
    readings = []
    for at in (29999, 30000, 30001):
        row = book(credit=receipt(at)[0])
        readings.append(compare(row, base))
        assert row[2:] == ((9, 6) if at > 30000 else (0, 6))
    assert readings == [(-10, 16, 6, True)] * 2 + [(-10, 7, -3, False)]
    assert receipt(30000, before=False) == (0,)
    for at in (None, 30000):
        deltas = {compare(book(credit=c), base)[2] for c in receipt(at, before=None)}
        assert deltas == {-3, 6}  # 待核，不能按未入账记作确败
    for old, new in product((0, 9), repeat=2):
        row = book(opening=9, old_credit=old, credit=new)
        reference = book(opening=9, old_credit=old, paid=0, fee=0, credit=0, gain=0)
        assert row[1:] == (old + new - 3, 18 - old - new, 6)
        assert reference[1:] == (old, 9 - old, 0)
        assert compare(row, reference)[2:] == (new - 3, new == 9)
    assert compare(book(reserved=7), base)[2:] == (-1, False)
    # 有效读取的团队账经分工与全局主线传到个人硬筛。单挑关闭团队口，独立收信与到场不受影响。
    path = ("X14.c", "X14.d", "X23.d", "X24.a", "X24.c")
    for port, src, dst in zip(("X14.d.3", "X23.d.4", "X24.a.1", "X24.c.1"),
                              path[:-1], path[1:], strict=True):
        assert binding[port][0] == src and port[:5] == dst
    for team in (False, True):
        selected = {k: v for k, v in binding.items() if team or k != "X23.d.4"}
        changed = walk(reverse(selected), "X14.c")
        assert changed == set(path if team else path[:2])
    print("X14.c 同刻、跨窗、对照与预约复算及 X14.d → X23.d → X24 反查已核")


def handoff_bounds():
    """X23.d 先算给定时间界下的窗口，再验排班。其余条件成立，付款先于同刻开工。"""
    def transit(receipt, move, prepare, *, advance):
        ready = receipt + move
        start = max(105000, ready + prepare) if advance else max(105000, ready) + prepare
        return start + 25000

    def assess(receipt, *, move=(0, 400), prepare=(0, 600), advance=True):
        # 只有上界时以零作保守下界，不声称零耗时一定可达。
        bounds = [transit(receipt, a, b, advance=advance)
                  for a, b in zip(move, prepare, strict=True)]
        time = ("必迟" if bounds[0] > 130000 else
                "有保证" if bounds[1] <= 130000 else "无保证")
        dispatch = "排班允许" if receipt <= 104000 and time == "有保证" else "自守"
        return bounds, time, dispatch

    assert assess(104000) == ([130000, 130000], "有保证", "排班允许")
    assert assess(104001) == ([130000, 130001], "无保证", "自守")
    assert assess(104001, move=(399, 399), prepare=(600, 600)) == (
        [130000, 130000], "有保证", "自守")
    assert assess(104001, move=(400, 400), prepare=(600, 600)) == (
        [130001, 130001], "必迟", "自守")
    assert assess(104000, advance=False) == ([130000, 130600], "无保证", "自守")
    assert assess(104000, advance=False, prepare=(1, 600)) == (
        [130001, 130600], "必迟", "自守")
    assert transit(104000, 400, 600, advance=False) == 130600
    # 即使暂不施加策略，104001 的同一延时上界仍兼容按时、超时两种实际情况。
    assert {transit(104001, m, 600, advance=True) for m in (399, 400)} == {130000, 130001}
    assert walk(rev, "X23.d") == {"X23.d", "X24.a", "X24.c"}
    print("X23.d 预备与到账、排班中止、撤保证和确迟分判，核至 X24")


if __name__ == "__main__":
    verify_edges()
    branch_trials()
    time_and_choice()
    line_review()
    effect()
    lessons()
    team_amounts()
    handoff_bounds()
    sections = audit_sections()
    if len(sys.argv) > 1:
        inspect(sys.argv[1], *sections)
