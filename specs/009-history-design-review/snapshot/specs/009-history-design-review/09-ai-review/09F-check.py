"""009 r1 09F · 只读校验合成教学稿、逐句依赖及数字。无实际模型和服务。"""
import csv
import hashlib
import json
import re
import runpy
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
HISTORY = HERE.parents[2] / "docs/architecture/ai-review"


def expect(ok, label):
    if not ok:
        raise ValueError(label)


def read_rows(name):
    with (HERE / name).open(encoding="utf-8", newline="") as inp:
        return list(csv.DictReader(inp))


def historical():
    sample = (HISTORY / "sample.md").read_text(encoding="utf-8")
    evidence = (HISTORY / "evidence.md").read_text(encoding="utf-8")
    sections = re.split('<a id="s[1-7]"></a>', sample)[1:]
    cards = re.split('<a id="e[0-9]{2}"></a>', evidence)[1:]
    forward = {(f"{i:02}", e.upper()) for i, s in enumerate(sections, 1)
               for e in re.findall(r'evidence\.md#(e\d\d)', s)}
    reverse = {("0" + j, f"E{i:02}") for i, c in enumerate(cards, 1)
               for j in re.findall(r'sample\.md#s([1-7])', c)}
    expect(len(sections) == 7 and len(cards) == 13, "历史章节或卡改变")
    expect(forward == reverse and len(forward) == 50, "历史双向边")
    return forward


def check_text(inp):
    evidence = HISTORY / "evidence.md"
    expect(hashlib.sha256(evidence.read_bytes()).hexdigest() == inp["sha256"], "证据版本")
    rows = evidence.read_text(encoding="utf-8").splitlines()
    for key, field in inp["atoms"].items():
        i = field["line"]
        names = re.findall(r'<a id="(e\d\d)"></a>', "\n".join(rows[:i]))
        expect(names[-1].upper() == key[:3] and rows[i - 1], "原行 " + key)
    names = (HISTORY / "sample.md").read_text(encoding="utf-8").splitlines()
    expect(all("封建时代" in names[n - 1] for n in inp["atoms"]["E02.era"]["label_lines"]), "称谓")
    original = historical()
    units = set(re.findall(r'<a id="u(\d\d[a-z])"', (HISTORY / "chapters.md").read_text(encoding="utf-8")))
    doc = (HERE / "09F.md").read_text(encoding="utf-8")
    for target in re.findall(r'\]\(([^ )]+)\)', doc):
        path, _, fragment = target.partition("#")
        f = HERE / (path or "09F.md")
        expect(f.is_file(), "缺链接 " + target)
        if fragment:
            expect('id="' + fragment + '"' in f.read_text(encoding="utf-8"), "缺锚点 " + target)
    markup = re.split(r'<a id="s[1-7]"></a>', doc.split('<a id="dev"></a>')[0])[1:]
    sentences = read_rows("09F-sentences.csv")
    claims = read_rows("09F-claims.csv")
    candidates = read_rows("09F-edges.csv")
    expect(len(markup) == 7 and len(sentences) == 109, "篇章数")
    expect(len(units) == 33 and {r["unit"] for r in sentences} == units, "问题全集")
    ids = [r["id"] for r in sentences]
    expect(ids == re.findall(r'<a id="(F\d\d\d)"></a>', doc) and len(set(ids)) == len(ids), "编号")
    refs = defaultdict(list)
    depends = {}
    pieces = defaultdict(list)
    for c in claims:
        parent = c["sentence"]
        expect(parent in ids and c["subject"] in {"A", "B", "AB", "scene", "system"}, "归属 " + parent)
        pieces[parent].append(c)
        expect(c["claim"] == f"{parent}.{len(pieces[parent])}" and c["support"], "分句 " + parent)
        deps = set(c["support"].split())
        depends[c["claim"]] = deps
        scope = {inp["atoms"][v]["scope"] for v in deps}
        expect(c["unit"] in units and c["phase"] in {"process","simulation","prior_A","prior_B","reveal"},parent)
        expect(("outcome" in scope) == (c["phase"]=="reveal"),"揭晓 " + parent)
        if c["phase"] == "reveal":
            expect(c["unit"] in {"01b","07c"}, "赛果错送 " + parent)
        if c["phase"].startswith("prior_"):
            expect(scope <= {c["phase"][-1],"public"}, "前缀泄露 " + parent)
        if c["unit"] == "03d":
            expect(c["phase"] == "process" and "outcome" not in scope, "过程锁定")
        if parent in {"F401","F403","F404","F405","F406","F407","F408","F418","F419","F420"}:
            expect(c["phase"] == ("prior_A" if parent <= "F408" else "prior_B"), "决策前缀 " + parent)
    actors = {c["claim"]:c["subject"] for c in claims}
    for key,who in {"F101.3":"A","F101.4":"B","F307.1":"B","F307.2":"A","F506.1":"B",
                    "F506.2":"A","F506.3":"AB","F412.1":"scene","F515.2":"system"}.items():
        expect(actors[key] == who, "主体 " + key)
    by_source = defaultdict(set)
    for s in sentences:
        key, ch = s["id"], s["chapter"]
        expect(ch == s["display_unit"][:2] == "0" + key[1] and s["challenge"], key)
        expect(s["unit"] in {c["unit"] for c in pieces[key]}, "生产单元 " + key)
        if any(atom.startswith("E11.") for atom in s["atoms"].split()):
            expect(s["unit"] in {"01b","07c"}, "终局混入过程 " + key)
        union = set().union(*(depends[c["claim"]] for c in pieces[key]))
        expect(union == set(s["atoms"].split()) and union <= inp["atoms"].keys(), "子句依据 " + key)
        expect("".join(c["segment"] for c in pieces[key]) == s["text"], "子句拼接 " + key)
        label = '<a id="' + key + '"></a>' + s["text"] + ' <sup>'
        section = markup[int(ch) - 1]
        expect(section.count(label) == 1, "原句 " + key)
        links = section.split(label)[1].split("</sup>")[0]
        expect({e[:3].lower() for e in union} == set(re.findall(r'evidence\.md#(e\d\d)', links)), "正文引用 " + key)
        for atom in union:
            by_source[atom].add(key)
        for card in sorted({e[:3] for e in union}):
            refs[ch, card].append(key)
    expect(set(by_source) == set(inp["atoms"]), "孤立原子")
    expect(len(refs) == len(candidates) == 68 and original <= refs.keys(), "边计数")
    actual = {(r["chapter"], r["evidence"]): r["sentences"].split() for r in candidates}
    expect(actual == refs, "反查索引")
    expect({(r["chapter"], r["evidence"]) for r in candidates if r["origin"] == "r14.1"} == original, "历史与新增误合")
    print("历史双向边", len(original), "新增", len(refs) - len(original), "原子", len(by_source),
          "问题", len(units), "句", len(sentences), "分句", len(depends))
    return by_source, depends


def replay_removal(by_source, depends):
    expected = set("F107 F305 F314 F402 F404 F406 F408 F410 F416 F509 F511 F516 F518 "
                   "F601 F602 F608 F609 F610 F612 F703 F707".split())
    expect(by_source["E06.d"] == expected, "送达影响面")
    for atom, must_change, unaffected in [
        ("E08.accept", "F409.3 F409.5", "F409.1 F409.2 F409.4 F410.1"),
        ("E08.scan", "F516.2 F516.4 F518.1 F518.4", "F516.1 F516.3 F518.2"),
        ("E07.receipt", "F410.2 F509.2", "F410.1 F509.1"),
        ("E06.b", "F416.1 F416.2 F602.1", "F410.1 F410.2 F509.1 F509.2"),
        ("E03.pop", "F504.1 F504.2 F504.3 F504.4 F504.6 F504.7", "F216.1 F216.2 F315.3 F503.7 F504.5"),
        ("E03.a3", "F504.2 F504.3 F504.4 F504.5 F504.6 F504.7", "F504.1 F503.2 F503.4"),
        ("E03.a4", "F504.3 F504.4 F504.5 F504.6 F504.7", "F504.1 F504.2 F503.1 F503.3"),
        ("E08.journey", "F310.6 F411.2 F414.2 F414.3 F510.1 F513.2 F611.2 F612.2",
         "F211.3 F310.3 F310.4 F310.5 F409.4 F411.1 F412.2 F413.1 F414.1 F414.4 F510.2 F611.1 F611.3 F612.1 F612.3"),
        ("E06.d", "F107.3 F402.2 F404.4 F410.1 F416.2 F516.2 F601.2 F608.3 F707.2",
         "F402.1 F402.3 F404.3 F410.2 F411.1 F412.2 F413.1 F421.1 F605.2"),
        ("E06.seen", "F402.1", "F402.2 F404.4"),
        ("E06.a", "F401.1 F404.3 F404.4 F413.1 F601.2", "F410.1 F411.1 F412.2 F414.1"),
        ("E06.c", "F403.1 F404.4 F406.1 F601.2 F614.1", "F404.3 F412.2 F413.1 F614.2 F614.3"),
        ("E07.free", "F614.2 F607.1 F607.2", "F614.1 F614.3"),
        ("E08.arrive", "F704.2 F411.1 F413.1", "F704.1 F404.4 F410.1"),
        ("E08.start", "F310.2 F310.5 F409.4 F409.5 F410.1 F414.1 F516.3", "F404.4 F411.1 F412.2 F413.1"),
        ("E09.breach", "F105.2 F412.1 F412.2 F706.3", "F404.4 F411.1 F413.1 F706.2"),
        ("E11.end", "F103.5 F215.1 F313.1", "F311.1 F404.4 F411.1 F412.2 F413.1 F601.2"),
    ]:
        affected = {k for k, deps in depends.items() if atom in deps}
        expect({x.split(".")[0] for x in affected} == by_source[atom], "双向失效 " + atom)
        expect(set(must_change.split()) <= affected, "漏撤 " + atom)
        expect(set(unaffected.split()) <= depends.keys() - affected, "误撤 " + atom)
        print(atom, "重审句", len(by_source[atom]), "重审分句", len(affected))
    return expected


def span(pair):
    return pair[1] - pair[0]


def overlap(*pairs):
    return max(0, min(p[1] for p in pairs) - max(p[0] for p in pairs))


def totals(inp):
    b = inp["basis"]
    a = inp["case"]
    cuts = b["E01.anchors"]["common"]
    expect([span(x) for x in zip(cuts, cuts[1:])] == [540000,180000,480000,280000,90000,110000], "六段")
    expect(cuts[0] == 0 and cuts[-1] == b["E11.end"] == 1680000, "全程")
    age, bow, workers = (b[k] for k in ("E02.age", "E02.bow", "E02.reply"))
    expect(span(age["A"]) == span(age["B"]) == 130000, "开研至生效")
    expect(age["A"][1] - age["B"][1] == 40000 and bow["b2_hit"] - age["A"][1] == 83000, "生效差")
    expect(overlap(workers["a1"], workers["a2"]) == 30000 and sum(span(workers[x]) for x in ("a1", "a2")) == 60000, "停采")
    wood = b["E03.wood"]
    expect(wood["open"] + sum(wood["credits"]) - sum(wood["debits"]) == wood["close"] == 180 and wood["close"] - b["E03.reserve"]["unpaid"] == 20, "木账")
    stables = b["E03.a3"], b["E03.a4"]
    lengths = [sum(span(s[k]) for s in stables) for k in ("busy","idle","coverage")]
    pop = b["E03.pop"]
    blocked = overlap(stables[0]["blocked"], pop)
    expect(lengths == [240000,50000,300000] and span(pop) == 30000 and blocked == 10000, "马厩")
    inside = [sum(overlap(s[k],pop) for s in stables) for k in ("busy","idle","coverage")]
    outside_idle = [span(s["idle"])-overlap(s["idle"],pop) for s in stables]
    expect(inside == [50000,0,60000] and outside_idle == [26000,24000] and
           inside[0]+blocked+inside[1]==inside[2], "满人口内外")
    expect(sum(lengths[:2]) + blocked == lengths[2] and lengths[0]*100 == lengths[2]*80, "产能")
    old, current = b["E05.gate"]
    expect((old-current)*10000 == old*6125 and old-current == 980, "城门")
    expect(b["E05.destroy"][-1] - b["E04.order"] == 6000 and b["E04.second"]["contact"] - b["E04.first"] == 130000, "续投")
    expect(overlap(b["E07.block"], b["E09.attack"]) == 20000 and span(b["E10.control"]) == 110000, "战线")
    expect(a["started_ms"] == a["ordered_ms"] == a["accepted_ms"], "实启")
    elapsed = a["arrived_ms"] - a["started_ms"]
    expect(elapsed == 42000, "两端差")
    expect(b["E08.start"]["selected_route_at_start"]=="S" and
           b["E08.query"]["same_task_root"] is True and b["E08.journey"] == {"uninterrupted":True},
           "启动时选路、同根和途中连续性")
    expect(elapsed == a["travel_ms"], "连续行军时长与表值相等，未验证全程路线")
    near = b["E06.b"]["if_open_ms"]
    expect(a["started_ms"] + near == a["breach_ms"] - 12000 and a["travel_ms"]-near == 24000, "近路")
    expect(a["deadline_ms"]-near == 1542000 and a["delivered_ms"]+near == 1530000, "近路倒推")
    expect(b["E07.receipt"] - b["E07.block"][0] == 2000 and a["started_ms"] - b["E07.receipt"] == 4000, "确认")
    expect(b["E07.receipt"] + a["travel_ms"] == 1578000, "确认即走")
    expect((a["started_ms"] - a["delivered_ms"])*len(set(a["actors"])) == 112000, "原岗")
    expect(a["delivered_ms"] + a["travel_ms"] == 1554000, "收报即走")
    print("全程、升代、停采、木账、产能、控制、续投、两路与撤岗复算一致")


def contract(inp, clauses):
    vectors = json.loads((HERE/"09E-v1.json").read_text(encoding="utf-8"))["vectors"]
    a, b = inp["case"], inp["basis"]
    latest = a["deadline_ms"] - a["travel_ms"]
    margin = latest - max(a["goal_ms"], a["delivered_ms"], a["release_ms"], a["route_known_ms"], a["route_ready_ms"])
    expect(a["route_known_ms"] == a["route_ready_ms"] == 1512000, "本题路线可知及可启")
    target = a["arrived_ms"] - a["deadline_ms"]
    breach = a["arrived_ms"] - a["breach_ms"]
    expect((latest,margin,target,breach) == (1518000,6000,22000,12000), "首验")
    for name, status, slack, delay, stop in [
        ("BASE", ("yes","outside"), margin, target, latest),
        ("WITHDRAW", ("unknown","na"), None, target, latest),
        ("WITHDRAW_FULL", ("unknown","na"), None, target, latest),
        ("RESTORE", ("yes","outside"), margin, target, latest),
        ("LATE_PROOF", ("no","na"), latest-b["E13.delay"], target, latest),
        ("NO_PLAN", ("unknown","na"), None, None, None),
        ("REGRANT", ("yes","outside"), margin, target, latest),
    ]:
        packet = vectors[name]["response"]
        data = packet["data"]
        expect((data["opportunity"], data["response"]) == status, name)
        expect((data["slack_ms"],data["arrival_delta_ms"],data["latest_ms"],data["breach_delta_ms"]) == (slack,delay,stop,breach), name)
        if name in {"WITHDRAW","WITHDRAW_FULL","RESTORE","LATE_PROOF"}:
            expect(packet["ref"]["tactic"] is None, "错误复活战术版")
    for key, name in (("F608", "SIM_SIGNAL"), ("F609", "SIM_START"), ("F610", "SIM_RELEASE")):
        source = inp["variant_inputs"][key]
        expect(source["source"] == "09E-v1.json" and source["path"] == "vectors."+name+".request.diff", key)
        expect(source["diff"] == vectors[name]["request"]["diff"] == vectors[name]["response"]["data"]["diff"], key)
    for name, key, when in [("SIM_SIGNAL","delivered_ms",b["E13.delay"]),("SIM_RELEASE","release_ms",1522000),
                             ("SIM_START","proposed_ms",1522000),("SIM_EQUAL","proposed_ms",latest)]:
        data = vectors[name]["response"]["data"]
        expect(data["branch"] == "simulation" and data["parent"] == "FG-01/F1" and data["diff"] == {key:when}, name)
        expect(data["arrival_delta_ms"] is None and data["breach_delta_ms"] is None, "混入原局结果")
        expect(data["projected_delta_ms"] == when-latest and data["projected_ms"] == when+a["travel_ms"], name)
        expected = ("yes","in_window" if when == latest else "outside",margin) if key == "proposed_ms" else ("no","na",latest-when)
        expect((data["opportunity"],data["response"],data["slack_ms"]) == expected, name)
    trace = vectors["TRACE"]
    expect(trace["request"]["anchor"] == "F413" and trace["response"]["data"]["value_ms"] == target, "回查")
    for name in ("DENY","DENY_EXPORT","DENY_TRACE","OLD_HANDLE","OLD_READ"):
        expect(vectors[name]["response"]["data"] is None, "越权或旧版泄露")
    expect(clauses["F607.1"] == clauses["F607.2"] == {"E07.scout","E07.free"}, "B 事前选路反例")
    expect(inp["teaching_assumption"]["F607"]["cut_ms"]==1496000, "B 假设前缀")
    post = inp["post_comparison"]["F616"]
    expect(post["branch"] == "simulation" and post["parent"] == "FG-01/F1" and
           post["diff"] == {"proposed_ms":1512000, "route":"F","passable_to_arrival":True}, "通行对照")
    expect(vectors["ASK_B"]["response"]["data"]["refs"] == ["E07.scout","E07.free"],"B 前缀")
    b_effect = vectors["ASK_B_EFFECT"]["response"]["data"]
    expect((b_effect["interception"], b_effect["lead_ms"], b_effect["overlap_ms"]) ==
           ("unproven",16000,20000), "B 作用")
    m = vectors["ASK_METRIC"]["response"]["data"]
    expect((m["numerator"],m["denominator"],m["percent"]) == (240000,300000,80),"设施")
    for k,expected in [("ISSUE_LOCK","no"),("ISSUE_VIEW","no"),("ISSUE_KEEP","yes")]:
        issue = vectors[k]["response"]["data"]
        expect(issue["issue"]=="i1" and issue["opportunity"]==expected and issue["arrival_delta_ms"]==22000,k)
    goal = vectors["SIM_DEADLINE"]["response"]["data"]
    expect(goal["parent"]=="FG-01/F1-no-plan" and goal["goal_source"]=="user_assumption" and
           goal["projected_delta_ms"]==-6000 and goal["arrival_delta_ms"] is None,"用户期限")
    for k,n in [("CANCEL",200),("CANCEL_ECHO",200),("CANCELLED_READ",410),("CANCEL_RACE",409),
                ("CANCEL_DENIED",403),("EARLY_SIGNAL",422)]:
        expect(vectors[k]["response"]["status"]==n,k)
    runpy.run_path(str(HERE/"09F-recompute.py"))["validate"](clauses, vectors)
    print("09E-v1 取用、复算、拒绝及恢复预期一致")


if __name__ == "__main__":
    fixture = json.loads((HERE / "09F-input.json").read_text(encoding="utf-8"))
    source, clauses = check_text(fixture)
    replay_removal(source, clauses)
    totals(fixture)
    contract(fixture, clauses)

