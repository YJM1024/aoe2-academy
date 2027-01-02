"""只读检查交接页与同版记录，并用原始教学输入检验返回后的业务值。"""
import csv
import hashlib
import json
import os
import re
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = Path(os.environ.get("AOE13_INPUT", HERE))
SIZES = (390, 1440)
HTML = "f30aca5907b97132b2c91c06f9c2ff1460fa8e0bf85a7596d4abb86ab3ef7a14"


def table(name):
    with (N / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def read(path):
    return json.loads((N / path).read_bytes())


@lru_cache(None)
def digest(name):
    return hashlib.sha256((N / name).read_bytes()).hexdigest()


def exact(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False)


@lru_cache(None)
def log(role, width):
    item = read(f"visits/{role}-{width}.json")
    assert item["offline"] is True and item["status"] == 0 and item["errors"] == []
    assert item["version"] == HTML == digest("index.html")
    assert item["runner"] == digest("checks/run.cjs")
    assert item["suite"] == digest(f"checks/{role}.cjs")
    assert (item["role"], item["width"]) == (role, width)
    return item["results"]


def check(role, width, seq, ac, page):
    assert seq > 0
    row = log(role, width)[seq-1]
    assert row["kind"] == "check" and row["id"] == ac, (role, width, seq)
    assert row["route"] == "#" + page and row["viewport"][0] == width, (role, width, seq)
    assert exact(row["actual"]) == exact(row["expected"]), (role, width, seq)
    return row


def page_checks():
    doc = (HERE / "13D1-front.md").read_text(encoding="utf-8")
    for target in re.findall(r"\]\(([^)]+)\)", doc):
        assert ((HERE if target.startswith("13D1-front") else N) / target).is_file(), target
    pairs = re.findall(r"^\|([MWKBS]\d\d)\|[^|]+\|[^|]+\|(AC\d{3})", doc, re.M)
    pages = [r["页"] for r in table("13A1-pages.csv")]
    assert [p for p, _ in pairs] == pages and len(set(pages)) == 24
    cases = {r["id"]: r for r in table("acceptance.csv")}
    observed = table("13C1-pages.csv")
    for p, ac in pairs:
        assert p in cases[ac]["pages"].split() and cases[ac]["level"] == "操作"
        shared = p.startswith("S")
        hosts = ("M01", "W01", "K01", "B01") if shared else (p,)
        for host in hosts:
            for w in SIZES:
                r, = (v for v in observed if (v["页面"], v["验例"], v["所处模块页"], v["宽度"])
                      == (p, ac, host, str(w)))
                role = r["证据"].split("/")[-1].split("-")[0]
                assert r["记录摘要"] == digest(f"visits/{role}-{w}.json")
                steps = [check(role, w, int(i), ac, host) for i in r["比较序号"].split()]
                assert steps[0]["label"] == r["首条比较"]
                assert exact(steps[0]["actual"]) == exact(json.loads(r["首条实读"]))
                if shared:
                    assert len(steps) >= 2
                    assert all(t["label"].startswith(f"{host} → {p} ") for t in steps)
                    out = steps[-1]
                    assert "退出还原" in out["label"] and out["actual"]["route"] == "#" + host
                    trigger = "find" if p == "S01" else "access"
                    assert out["actual"]["focus"] == trigger == out["focus"][2]
                    assert out["actual"]["fields"] and out["actual"]["context"]
    print("两档各核 20 页、4 × 4 公共操作和退回焦点")


def time_text(ms):
    minute, second = divmod(ms // 1000, 60)
    assert ms % 1000 == 0
    return f"{minute:02}:{second:02}"


def must_reject(fn, *args):
    try:
        fn(*args)
    except AssertionError:
        return
    raise AssertionError("未检出错配")


def arrival(w, a, values, latest, spare):
    evidence = read("../09-ai-review/09C-vectors.json")
    common = evidence["common"]
    answers = {v["id"]: v for v in evidence["responses"] if v["status"] == "OK"}
    pre, start, end = (answers[name]["cells"] for name in ("C1", "C2", "C3"))
    token, = end["arrival"]
    actual = answers["C3"]["proofs"][token]
    plan = pre["plan"]
    assert common["game"] == a["match"] and common["build"] == a["build"]
    assert common["side"] == a["slot"] and common["clock"] == a["clock"] == "game-ms"
    assert plan["inclusive"] is True and plan["arrive_by_ms"] == values["deadline_ms"]
    assert pre["seen"] == values["seen_ms"] and pre["msg"][0]["delivered_ms"] == values["delivered_ms"]
    assert plan["formed_ms"] == values["goal_ms"] and pre["free"]["release_ms"] == values["release_ms"]
    assert all(pre["cost"][k] == values[k] for k in ("route_known_ms", "route_ready_ms"))
    assert pre["bound"] == [latest]*2 and pre["slack"] == [spare*1000]*2
    assert start["start"] == values["started_ms"] and start["move"]["start_route"] == "S"
    assert a["scene"] == "渡口" and end["gate"] == values["breach_ms"]

    def match(row):
        assert row["locator"] == "E08/arrival" and row["kind"] == "arrival"
        assert row["target"] == plan["target"] == "G/inside"
        assert row["task_root"] == start["move"]["task_root"] == common["task_root"] == values["task_root"]
        assert row["units"] == start["move"]["units"] == common["units"] == values["actors"]
        assert [x+"@1" for x in row["units"]] == a["selection"] == [f"a{i}@1" for i in range(9, 13)]
        assert row["at_ms"] == a["at"]

    match(actual)
    for change in (dict(target="F"), dict(units=actual["units"][:-1]), dict(task_root="FG-01/B/1"),
                   dict(at_ms=a["at"]+1)):
        must_reject(match, dict(actual, **change))
    def trial(n, fields, page="M04"):
        got = check("trial", w, n, "AC045", page)["actual"]
        assert exact(got) == exact([[fields, []], [fields, []]]), n

    at = actual["at_ms"]
    where = "东门内侧 " + actual["target"]
    deadline = plan["arrive_by_ms"]
    late = f"晚交接 {(at-deadline)//1000} 秒"
    breach = f"晚破口 {(at-end['gate'])//1000} 秒"
    elapsed = f"实隔 {(at-start['start'])//1000} 秒"
    place = [time_text(at), where, late, breach, elapsed]
    trial(564, place + ["C3.arrival", actual["task_root"], "渡口 · 仅为手选场景"])
    proof = check("report", w, 9498, "AC027", "M04")
    assert proof["actual"] == [["C1.plan", actual["task_root"], "首代 a9～a12", where,
                                f"{deadline} 毫秒含等"], "E06.a", "四骑比计划交接时刻晚到 22 秒。"]
    trial(565, ["E08.order", "E08.accept", "E08.start", "E08.arrive", str(start["start"]), str(at)])
    trial(566, ["未取地点", late, breach])
    trial(567, [time_text(at), breach, elapsed])
    trial(568, ["F411.1", "F412.2", "12 秒"], "M06")
    trial(569, ["F411.1", "F413.1", "22 秒"], "M06")
    for n in (570, 574):
        trial(n, ["最迟 "+time_text(latest), f"余 {spare} 秒"], "K02")
    for n in (571, 575):
        trial(n, ["原时限讲解暂停"], "K02")
    seen, received = time_text(pre["seen"]), time_text(values["delivered_ms"])
    trial(572, [seen, received, f"时龄 {values['delivered_ms']-pre['seen']} 毫秒"])
    trial(573, ["有效首报", received, "时龄停用"])
    trial(576, [seen, "时龄停用"])
    trial(577, [time_text(start["start"]), time_text(deadline)])
    trial(578, ["四项登记缺件"])
    trial(579, place)
    for n, resume in ((581, 588), *((k, k+4) for k in range(590, 627, 6))):
        trial(n, ["25:40", "26:00"])
        trial(n+1, ["25:40"])
        accept = 585 if n == 581 else n+2
        assert check("trial", w, accept, "AC045", "M04")["actual"] is True
        trial(accept+1, ["25:40"])
        trial(resume, place)
    trial(583, ["命令根 m1", "25:40"], "M07")
    trial(584, ["F409.4"], "M06")
    trial(587, [late, elapsed])
    trial(632, place)
    trial(633, ["旧引文已停用", "F413.1"], "M06")
    trial(634, ["F411.1", "四骑于 26:22 抵达东门内侧。"], "M06")
    assert check("trial", w, 635, "AC045", "M04")["actual"] == ["E08.arrive", "true"]
    print(w, "实到地点与手选观察点分别核实，两差、撤回与复签已核")


def ferry(w):
    nav = read("13A-state.json")
    record = read("../09-ai-review/09F-input.json")
    a = nav["A"]
    t = {**a, **nav["Tdiff"]}
    values = record["case"]
    assert a["match"] == record["fixture"]["match"] and a["question"] == values["question"]
    assert a["field"] == "arrived" and t["field"] == "started"
    assert a["at"] == values["arrived_ms"] and t["at"] == values["started_ms"]
    assert t["at"] == values["accepted_ms"] == values["ordered_ms"]
    assert nav["result"]["projection"]["at"] == a["at"]
    assert nav["intent"]["field"] == a["field"] == nav["result"]["focus"]
    goal = values["deadline_ms"]
    assert values["inclusive"] is True
    duration = values["travel_ms"]
    latest = goal - duration
    ready = max(values[k] for k in ("goal_ms", "delivered_ms", "release_ms", "route_known_ms", "route_ready_ms"))
    proposed = record["variant_inputs"]["F609"]["diff"]["proposed_ms"]
    changed = record["variant_inputs"]["F610"]["diff"]["release_ms"]
    assert latest - ready > 0 > latest - max(ready, changed)
    assert latest - proposed == latest - changed
    start_late = (proposed-latest) // 1000
    spare = (latest-ready) // 1000
    arrival(w, a, values, latest, spare)

    def visit(i, page):
        return check("journey", w, i, "AC108", page)

    assert visit(10, "W02")["actual"][2] == f"{duration//1000}秒"
    assert visit(13, "W03")["actual"][1] == time_text(latest)
    assert visit(16, "K02")["actual"][1:] == [time_text(ready), time_text(latest)]
    assert visit(31, "B02")["actual"][1:] == [f"拟启超{start_late}秒", f"初始余量+{spare}秒"]
    assert visit(46, "B02")["actual"][1:] == ["G2", *visit(40, "B02")["actual"][1:]]
    assert visit(46, "B02")["focus"][2] == "origin"

    def returned(origin, start):
        assert origin["actual"] == visit(5, "M04")["actual"]
        assert origin["actual"][:2] == ["M04", "四骑抵达东门内侧"]
        assert origin["actual"][2:] == [
            time_text(a["at"]), a["build"], f"晚{(a['at']-goal)//1000}秒",
            f"晚{(a['at']-values['breach_ms'])//1000}秒", a["ref"]["id"]+".arrive"]
        assert visit(6, "M04")["actual"] == visit(43, "M04")["actual"] == ["E08.arrive", "F"]
        assert visit(48, "M04")["actual"][1:] == [time_text(t["at"]), t["build"]]
        assert start["actual"] == t["ref"]["id"] + ".start"
        assert origin["focus"][1] == start["focus"][1] == "m-event"

    origin, start = visit(42, "M04"), visit(49, "M04")
    returned(origin, start)
    must_reject(returned, origin, {**start, "actual": t["ref"]["id"]+".accept"})
    must_reject(returned, {**origin, "focus": visit(46, "B02")["focus"]}, start)
    print(w, "原局余量、拟启余量、改释放余量 ms", latest-ready, latest-proposed, latest-changed)


def research(w):
    data = read("../10-cross-match/research.json")["cases"]["baseline"]["response"]["data"]
    member, = [r for r in data["rows"] if r["match"] == "FG-03"]
    assert member["eligible"] and member["root"] == "m4" and member["window"] == 1
    assert member["route"] == "outer" and member["start_ms"] == member["latest_ms"]
    label = member["match"] + "/A"
    timely = int(member["arrival_ms"] <= member["deadline_ms"])
    original = check("study", w, 66, "AC049", "M04")
    branch = check("study", w, 65, "AC049", "M04")
    assert label in branch["heading"] and branch["actual"][5] == f"{member['start_ms']} 毫秒 · 近路"
    assert branch["actual"][6:8] == original["actual"][6:8]
    restored = check("study", w, 68, "AC049", "M07")
    assert restored["actual"] == restored["focus"][-1] == label
    assert label in original["heading"] and original["actual"][5] == f"{member['start_ms']} 毫秒 · 外路"

    for mode, initial, ends in (("近路", 107, (112, 117, 122)), ("未知", 123, (128, 134, 140))):
        known = mode == "近路"
        appearance = "0/1" if known else "不可算"
        expected = [appearance, appearance, f"{timely}/1"]
        baseline = check("study", w, initial, "AC050", "M07")["actual"]

        def resumed(caption, summary):
            assert label.split("/")[0] in caption[1] and mode in caption[1]
            assert caption[2] == summary[-1] == expected and summary == baseline
            assert summary[-2] == ([label] if known else [])
            assert summary[2][-2:] == ["只看反例", "按局"]

        for end in ends:
            side = check("study", w, end-3, "AC048", "W04")["actual"]
            assert side == [[], False]
            card = check("study", w, end-1, "AC048", "K02")["actual"]
            summary = check("study", w, end, "AC050", "M07")["actual"]
            resumed(card, summary)
            must_reject(resumed, [card[0], card[1].replace("FG-03", "FG-02"), card[2]], summary)
    print(w, "同批 03 穿过三个构建页签，两种路径，错成员已拒绝")

def economy(w):
    case = fixture()
    rows = {r["game"]: r for r in case["rows"]}
    p = case["plan"]

    def payment(key):
        deposit = rows[key]["deposit_ms"]
        before = p["wood"] - p["held"] - p["price"]
        after = before + p["deposit"]
        if deposit == p["decision"]:
            assert before < 0 < after
            return "余额待核"
        net = after if deposit < p["decision"] else before
        return f"缺{-net}木" if net < 0 else f"余{net}木"

    def visit(n, page="M04"):
        return check("journey", w, n, "AC108", page)["actual"]

    def matched(key, fields):
        assert fields[1] == key and fields[-1] == payment(key)

    for page, first, back in (("M07", 763, 804), ("W04", 769, 799), ("K02", 777, 794)):
        assert visit(first, page) == visit(back, page)
    for seq in (758, 787, 811):
        matched("EC-01", visit(seq))
        assert f"游戏时间{p['decision']}" in visit(seq)
    matched("EC-02", visit(808))
    matched("EC-04", visit(773))
    assert rows["EC-05"]["start"] is None and "实启覆盖不全" in visit(781)
    assert visit(784)[:4] == visit(790) == ["M04", "EC-05", "原字段delivered",
                                        str(rows["EC-05"]["delivered"])]
    stale = [*visit(808)[:-1], visit(758)[-1]]
    must_reject(matched, "EC-02", stale)
    print(w, "支付重核", *(payment(k) for k in ("EC-01", "EC-02", "EC-04")), "已拒旧值")


def return_paths(w):
    def correction(n):
        return check("wiki", w, n, "AC012", "W03")

    old = correction(118)["actual"][1]
    assert correction(121)["actual"][-1] == "尚未提交"
    assert correction(122)["focus"][-1] == old == correction(125)["actual"][0]
    assert correction(123)["actual"] == []

    def classroom(n):
        value = check("lesson", w, n, "AC082", "K05")["actual"]
        assert value["leaks"] == []
        return value["actual"]

    assert classroom(401)[-1] == classroom(402)[-1] == "已锁 1/2 房"
    assert "不得提前揭晓" in classroom(402)
    assert classroom(403) == ["等待主持人统一揭晓"]
    assert "尚缺全员许可" in classroom(413)
    assert classroom(414)[-1] == "已锁 2/2 房" and "全员和主持许可已核" in classroom(415)
    assert classroom(416)[0] == "本轮已统一揭晓"

    for n in (314, 315, 316):
        item = check("series", w, n, "AC099", "B04")
        assert item["focus"][-1] == "当前内容不可用"
        assert item["actual"][0] == ["模拟赛后重新核权"]

    def review(n, page="B04"):
        return check("series", w, n, "AC100", page)

    verdict = review(320)["actual"]
    transfer = review(335, "M04")["actual"]
    assert review(322, "M02")["actual"][1] == "原卡 " + transfer[-1]
    assert review(337)["focus"][-1] == "查" + transfer[0]
    paid_ms = int(transfer[2].split()[0])
    mm, ss = map(int, verdict[1].split()[0].split(":"))
    delay = paid_ms - (mm * 60 + ss) * 1000
    assert delay > 0 and delay % 1000 == 0
    late = f"晚 {delay//1000} 秒"
    assert time_text(paid_ms) == verdict[3] and verdict[0].endswith(late)
    assert review(349)["actual"][1].endswith(late)
    assert review(349)["actual"][0] == review(352)["actual"][0] == "首差待核"
    assert review(351, "M04")["actual"][0] == transfer[2]
    print(w, "勘误取消、课堂揭晓、开赛停用及首证撤后独立时差 ms", delay)


def personal(w):
    base = ["G2", "斥候", True]
    trigger = ["BUTTON", "", "access", "资料范围与设置"]
    steps = (
        ("knowledge", "继续读外路启动窗口", "K01", ["外路启动窗口", "25:18"]),
        ("report", "续读报告", "M06", ["F303", "续投令"]),
        ("exercise", "继续复习", "K04", ["题三 · 已见，只复习", "149 秒"]),
        ("plan", "重开赛前计划", "B01", ["计划 P@1", "SER-3@1", "SET@1"]),
        ("branch", "重开渡口分支", "B01", ["预置版 1", "25:22", "西坡 2 倍"]),
    )
    n = 155
    for key, action, target, terms in steps:
        other = "report" if key != "report" else "knowledge"
        for mode, opened in (("直达", []), ("只开本人", [key]), ("只开他行", [other])):
            def read_step(name, want, route="W01"):
                nonlocal n
                row = check("owner", w, n, "AC101", route)
                assert row["label"] == f"S02 单次 {key} {mode} {name}"
                assert exact(row["actual"]) == exact(want)
                n += 1
                return row

            read_step("原资料", base)
            read_step("前态", [action, opened, True])
            read_step("目标", ["#"+target, terms], target)
            if key == "exercise":
                read_step("揭晓", True, target)
            details = dict(desk="我的学院", action=action, row=key, slot="svAt-"+key,
                           expanded=True, detail=True, active=True, inside=True,
                           hit=True, ring=True, frame=True, note="")
            kept = sorted(set(opened + [key]))
            row = read_step("本行展开及焦点", [details, kept, base])
            assert row["focus"] == ["BUTTON", "", "svContinue", action]
            assert read_step("关闭仍在底页", ["#W01", True, base])["focus"] == trigger

            def same_return(value):
                assert exact(value) == exact([details, kept, base])

            same_return(row["actual"])
            actual, seen, source = row["actual"]
            for change in (dict(expanded=False), dict(detail=False), dict(slot="svAt-"+other),
                           dict(note="旧注"), dict(active=1), dict(hit=False), dict(ring=False)):
                must_reject(same_return, [dict(actual, **change), seen, source])
    assert n == 233
    long = check("lesson", w, 869, "AC080", "K01")
    assert exact(long["actual"]) == exact(dict(slot="svAt-exercise", open=True, detail=True,
                                                focused=True, hit=True, ring=True, row=True))
    assert long["focus"][2:] == ["svContinue", "继续复习"]
    def lesson(i, route="K04", ac="AC080"):
        return check("lesson", w, i, ac, route)["actual"]

    assert lesson(828, "K01") == [["svAt-knowledge"], True, "本次私注"]
    assert lesson(830) == ["", "", 0] and lesson(832)["actual"][0] == "退出本轮练习？"
    assert lesson(833) == ["101", 1] and lesson(861)["actual"] == ["本轮尚未结束", "留在本轮"]
    assert lesson(866) == {"actual": ["个人 / a-1@1", "信心 0%"], "leaks": []}
    for n in (841, 845, 863, 867):
        assert lesson(n, "K01") == ["#K01", "我的学院", "", ["svAt-exercise", "svAt-knowledge"]]
        assert lesson(n+1, "K01") == {"actual": ["本人的 X06-AB · 题三", "149 秒冻结", "只复习"], "leaks": []}
        assert exact(lesson(n+2, "K01")) == exact(long["actual"])
    assert lesson(853, "K01", "AC083")["actual"][0] == "学习记录"
    assert lesson(854, "K04", "AC083")["actual"][-1] == "不可续交或揭晓"
    first = check("lesson", w, 870, "AC080", "K01")
    assert exact(first["actual"]) == exact(["#K01", 1]) and first["focus"] == trigger
    last = check("lesson", w, 871, "AC080", "M01")
    assert exact(last["actual"]) == exact(["#M01", False, True]) and last["focus"][2] == "home"
    print(w, "五行各三种前态逐趟核至关层，长历史另核两次后退")


def shared_returns(w):
    def common(seq, page, ac="AC002"):
        return check("common", w, seq, ac, page)

    def shell(seq, page, ac="AC101"):
        return check("shell", w, seq, ac, page)

    def original(row, action):
        assert exact(row["actual"]) == exact([1, "我的学院"])
        assert row["focus"] == ["BUTTON", "", "svContinue", action]

    def visible(row, label):
        assert exact(row["actual"]) == "[true, true, true, true]"
        assert row["focus"][-1] == label

    def closed(row):
        assert row["focus"][2] == row["actual"]["focus"] == "access"
        assert row["actual"]["route"] == row["route"]

    # 先看到目标，再回到原任务的具体行，最后才回底页。
    for src, dst, start, back, text, action in (
        ("M01", "M06", 40, 42, "F303", "续读报告"),
        ("W01", "K01", 71, 73, "外路启动窗口", "继续读外路启动窗口"),
        ("K01", "K04", 101, 107, "题三 · 已见，只复习", "继续复习"),
        ("B01", "B01", 135, 137, "计划 P@1", "重开赛前计划"),
    ):
        assert common(start, dst)["actual"] == ["#"+dst, 0]
        assert text in common(start+1, dst)["actual"]
        line = common(back, src)
        original(line, action)
        visible(common(back+1, src), action)
        assert common(back+2, src)["actual"] == [1, ""]
        assert common(back+3, src)["focus"] == line["focus"]
        base = common(back+4, src)
        closed(base)
        # 两个快照的路由本来就相同。跳过面板、焦点落在底页均须被拒。
        assert line["route"] == base["route"]
        must_reject(original, base, action)
        must_reject(original, {**line, "focus": base["focus"]}, action)

    for src, dst, seq, key in (("W01", "K01", 140, "knowledge"),
                               ("W04", "M06", 146, "report"), ("B01", "M06", 151, "report")):
        assert check("owner", w, seq, "AC101", dst)["actual"] is True
        line = check("owner", w, seq+1, "AC101", src)
        name = "续读报告" if key == "report" else "继续读外路启动窗口"
        assert line["actual"] == ["我的学院", name, key, ""] and line["focus"][2:] == ["svContinue", name]
        detail = check("owner", w, seq+2, "AC101", src)
        assert detail["focus"] == line["focus"]
        assert exact(detail["actual"]) == exact(["svAt-"+key, True, True, True])
        base = check("owner", w, seq+3, "AC101", src)
        assert exact(base["actual"]) == exact(["#"+src, True]) and base["focus"][2] == "access"
    fields = {r[1]: r[2] for r in common(77, "W01")["actual"]["fields"] if r[1]}
    assert [fields["ver"], fields["q"]] == check("owner", w, 144, "AC101", "W01")["actual"] == ["G2", "斥候"]

    assert check("owner", w, 138, "AC101", "W01")["actual"] is True
    assert shell(33, "B01")["actual"] == shell(37, "B01")["actual"]
    assert shell(36, "M06")["actual"] == ["#M06", True]
    assert shell(42, "B02")["actual"] == ["#B02", "25:22"]
    assert shell(43, "B01")["focus"][-1] == "重开渡口预存分支"
    assert shell(44, "M04")["actual"][3] == "svContinue/branch"
    for j in (78, 83, 86):
        assert shell(j, "M03")["actual"][3] == "svContinue/knowledge"
        assert shell(j+1, "M03")["actual"] == ""
    for i, page in ((187, "K04"), (194, "K05")):
        assert common(i+3, page, "AC101")["actual"] == ["本轮已结束", "不可续交"]
        assert common(i+1, page, "AC101")["focus"] == common(i+4, page, "AC101")["focus"]
    for i, name in ((651, "续读报告"), (658, "继续读外路启动窗口"), (674, "重开赛前计划")):
        original(common(i, "W01", "AC101"), name)
        visible(common(i+1, "W01", "AC101"), name)
        closed(common(i+2, "W01", "AC101"))
    assert shell(52, "K04")["actual"][0] == "退出本轮练习？"
    assert shell(53, "K01")["focus"][1] == common(668, "W01", "AC101")["focus"][1] == "svLearning"
    assert common(669, "W01", "AC101")["actual"][0] == "本轮已结束"

    for i, route in ((202, "M01"), (206, "M01"), (210, "M04")):
        assert common(i, route, "AC015")["actual"] == [[], [], []]
        cleared = common(i+1, route, "AC015")
        assert cleared["actual"] == [0, "", 0] and cleared["focus"][0] == "H1"
    for i in (58, 59, 60, 62, 63, 64):
        assert shell(i, "M04" if i < 62 else "M01")["actual"] == [False, "", False, True]

    for src, slot, seq in (("M01", "场次来源", 55), ("W01", "词条原码与构建", 86),
                           ("K01", "时限的适用范围", 120), ("B01", "赛制出处", 150)):
        assert common(seq, src)["actual"] == [1, slot]
        visible(common(seq+1, src), "查看"+slot)
        assert common(seq+3, src)["actual"] == [1, "异议与复核"]
        visible(common(seq+4, src), slot)
        closed(common(seq+5, src))

    assert shell(70, "B01", "AC002")["actual"] == shell(75, "B01", "AC002")["actual"]
    assert shell(71, "B01", "AC002")["actual"][0] == "异议与复核"
    assert shell(72, "B01", "AC002")["actual"] == [False, "access", True]
    assert shell(76, "B01", "AC002")["actual"] == [False, "svRead/B", True]
    assert common(213, "M01")["focus"][1] == "svList"
    assert common(215, "W01", "AC008")["actual"] == ["t1", "u2", "旧称"]
    assert common(218, "W01", "AC008")["actual"] == ["t1", None, None]
    assert shell(66, "M01")["actual"][1:] == ["FG-01", "svHit/FG-01", 0, True]
    for i, site in ((49, "M01"), (80, "W01"), (114, "K01"), (144, "B01")):
        assert common(i, site)["actual"] == ["乙 · 已开放题面", "题三", "149 秒", "未签发"]
        closed(common(i+1, site))
    def preview(i):
        return common(i, "K01", "AC102")["actual"]

    assert "仅预览，未签发" in preview(165)
    assert preview(167) == preview(168) == preview(174) == preview(176) == "当前内容不可用"
    assert preview(173) == 0 and preview(175) == preview(171)
    assert preview(177) == ["题三", "X06-AB", "已见"]
    # 报告句有多个入口。按新序号查原句，不按相同事件猜章。
    assert common(276, "M06", "AC008")["actual"] == ["F303", "E04.order", "E05.destroy"]
    for i, stamp, field in ((283, 107, "E04.order"), (284, 112, "E05.destroy")):
        linked = check("journey", w, stamp, "AC108", "M04")
        assert common(i, "M04", "AC008")["actual"] == [linked["actual"], field]
    assert common(287, "M06", "AC008")["actual"] == ["true", "true", 1]
    print(w, "四入口 S02 原行与 S04 原字段、终态和失权已核")


def first_errors(w):
    def step(i):
        ac = "AC082" if i >= 815 else "AC081" if 775 <= i <= 782 else "AC080"
        page = "K05" if i >= 815 else "K01" if i == 780 else "M04" if i in (810, 811) else "K04"
        return check("lesson", w, i, ac, page)["actual"]

    def error(got, prompt):
        sign = {"focus": True, "invalid": True, "linked": True, "alert": "alert",
                "live": "assertive", "visible": prompt, "pending": 0}
        assert exact(got) == exact(sign)

    confidence = "请填写 0 至 100 之间的整数信心"
    for i in (755, 758, *range(759, 765), 770, 809, 815, 819):
        error(step(i), confidence)
    must_reject(error, {**step(755), "linked": False}, confidence)
    assert step(757) == [True, "101"] and step(765)[1:] == ["101", "true", 1]
    for i in (756, 768, 776, *range(785, 807, 3), 816):
        assert exact(step(i)) == exact([[True, True, "true"], 1, False, False])
    prompts = set()
    for i in range(784, 806, 3):
        message = step(i)["visible"]
        assert message and message not in prompts
        prompts.add(message)
        error(step(i), message)
        assert step(i+2) == [0, 0]
    error(step(767), step(793)["visible"])
    assert step(771) == [0, 0] and "信心 100%" in step(772)["actual"]
    error(step(775), "先写下你的订正")
    assert "信心 100%" in step(778)["actual"] and step(778)["actual"][-1].endswith(step(781))
    assert step(780)["leaks"] == [] and step(782) == [0, 0]
    assert step(810) == {"actual": ["当前内容不可用"], "leaks": []}
    assert step(811) == [0, 0, 0] and step(812) == [0, 0] and step(813) == ["", "", 0]
    assert step(817) == step(820) == step(825) == [0, 0]
    assert step(818) == step(826) == ["", ""]
    assert "信心 0%" in step(821)["actual"] and "等待揭晓" in step(822)["actual"]
    assert step(824)["actual"] == ["已锁 1/2 房", "原答 1/2 份"]
    print(w, "个人八组首错、订正、失权及课堂换席已核")


def coverage(w):
    inputs = fixture()
    plan = inputs["plan"]
    lo, hi, deadline = plan["decision"], plan["latest_start"], plan["deadline"]
    recorded = check("economy", w, 172, "AC061", "M07")["actual"]
    eligible = []
    for row, output in zip(inputs["rows"], recorded):
        deposit = row["deposit_ms"]
        funds = plan["wood"] - plan["held"] + (plan["deposit"] if deposit < lo else 0)
        research = (max if row["slots"] == 2 else sum)(plan["research_ms"])
        earliest = lo + max(research, plan["build_ms"]) + plan["train_ms"]
        assert output[0] == row["game"] and int(output[2]) == earliest
        # 原六局中同刻未排序的 04 只有先收才足付，资格未知，不进已证分母。
        if deposit != lo and funds >= plan["price"] and earliest <= deadline:
            assert output[3] == "合格"
            assert output[4:] == [str(row["start"]) if row["start"] is not None else "未证",
                                  str(row["delivered"])]
            eligible.append(row)
        else:
            assert output[3] != "合格"
    assert len(recorded) == len(inputs["rows"]) == 6
    assert [r["game"] for r in eligible] == ["EC-01", "EC-05", "EC-06"]

    def rates(start, closed):
        trial = revised(inputs, "EC-06", start=start, work_closed=closed)
        score = observe(trial)["score"]
        adopt, delivered = [], []
        for r in (*eligible[:-1], {**eligible[-1], "start": start, "work_closed": closed}):
            on_time = r["start"] is not None and lo <= r["start"] <= hi
            if on_time or r["work_closed"]:
                adopt.append(on_time)
            if r["delivered"] is not None:
                delivered.append(r["delivered"] <= deadline)
        assert score["adoption"] == [sum(adopt), len(adopt)]
        assert score["arrival"] == [sum(delivered), len(delivered)]
        return f"采用{sum(adopt)}/{len(adopt)}·按期{sum(delivered)}/{len(delivered)}"

    six = eligible[-1]
    original = rates(six["start"], six["work_closed"])
    assert check("economy", w, 170, "AC061", "M07")["actual"][1][0] == original
    assert original == "采用1/2·按期2/3"
    for moment in (lo, hi, hi+1, six["start"], None):
        for full in (False, True):
            expected = "2/2" if moment in (lo, hi) else "1/2" if full else "1/1"
            assert rates(moment, full) == f"采用{expected}·按期2/3"
    print(w, "六局原件及 EC-06 十种独立假设已核")


@lru_cache(None)
def teaching_reader():
    import runpy
    return runpy.run_path(str(N.resolve().parent / "10-cross-match" / "research.py"))["read"]


def observe(doc, status=200, *, prefix=None, denied=False, revoke=None, final=None):
    """离线借用 10 的只读演算。只替换本进程教学样本和授权副本。"""
    from copy import deepcopy
    from unittest.mock import patch
    reader = teaching_reader()
    env = reader.__globals__
    examples = env["dat"]()
    case = examples["cases"]["expansion"]
    request, access = case["request"], examples["grants"][case["given"]]
    if prefix:
        request = dict(request, key="req.prefix", body={"view": "prefix", "match": prefix})
        access = dict(access, rights=["prefix"], matches=[prefix])
    if denied:
        access = dict(access, rights=[])
    source = deepcopy(env["ec_grant"])
    if revoke:
        source["rows"][revoke[0]][revoke[1]] = False
    # 10 的单次读取依次核来源、取观察、发出前重取。用最后一次模拟末次变动。
    samples = iter((doc, doc, final)) if final is not None else None

    def sample():
        return next(samples) if samples is not None else doc

    with patch.dict(env, sample=sample, ec_grant=source):
        reply = reader(request, access)
    if samples is not None:
        assert not list(samples)
    assert reply["status"] == status, (reply["status"], status)
    if status != 200:
        code = {403: "DENIED", 409: "CONFLICT", 410: "RETIRED"}[status]
        assert reply == dict(wire="study/1", key=request["key"], status=status,
                             code=code, snapshot=None, data=None)
        return None
    assert reply["snapshot"] == "Econ-1" and reply["data"]
    return reply["data"]


def fixture():
    doc = read("../09-ai-review/economy.json")
    observe(doc)
    return doc


def revised(doc, game, **changes):
    rows = [dict(row, **changes) if row["game"] == game else row for row in doc["rows"]]
    assert sum(r["game"] == game for r in rows) == 1
    return dict(doc, rows=rows)


def reject_conflicts():
    doc = fixture()
    base = observe(doc)
    prefix = observe(doc, prefix="EC-06")
    assert prefix["view"] == "prefix" and prefix["match"] == "EC-06"
    assert set(prefix).isdisjoint(("start", "delivered", "rows", "score", "adopt", "on_time"))
    before = dict(doc, rows=[{key: row[key] for key in ("game", "slots", "deposit_ms")}
                             for row in doc["rows"] if row["game"] == "EC-06"])
    assert observe(before, prefix="EC-06") == prefix
    for start in (99999, 99998):
        for closed in (True, False):
            bad = revised(doc, "EC-06", start=start, work_closed=closed)
            observe(bad, 409)
            observe(doc, 409, final=bad)
            observe(bad, 403, denied=True)
            observe(bad, 403, revoke=("EC-06", "action"))
            assert observe(bad, prefix="EC-06", revoke=("EC-06", "action")) == prefix
            observe(bad, 403, prefix="EC-06", revoke=("EC-06", "prefix"))
    for fault in (dict(order=101001), dict(building_done=100500), dict(tech_done=130001),
                  dict(first_work=140001), dict(delivered=120000), dict(work_closed=1),
                  dict(tech_done=99999, first_work=None, delivered=None)):
        bad = revised(doc, "EC-01", **fault)
        observe(bad, 409)
        observe(doc, 409, final=bad)
    observe(revised(doc, "EC-02", start=99999), 409)  # 无资格行也须过检
    missing = observe(revised(doc, "EC-01", first_work=None, delivered=None))
    assert missing["score"]["arrival"] == [1, 2] and missing["score"]["adoption"] == [1, 2]
    for field in ("building_done", "first_work", "delivered", "tech_done"):
        for closed in (True, False):
            for ms in (109999, 110000, 110001):
                changed = revised(doc, "EC-05", work_closed=closed, **{field: ms})
                if field != "tech_done" and ms <= 110000 and closed:
                    observe(changed, 409)
                else:
                    score = observe(changed)["score"]
                    assert score["adoption"] == ([1, 3] if closed else [1, 2])
                    assert score["arrival"] == [2, 3]
    other = revised(doc, "EC-06", start=110001)
    observe(doc, 410, final=other)
    assert observe(other)["score"] == base["score"]
    for amount, verdict, counts, adoption, arrival in (
        (69, False, (0, 6, 0), [0, 0], [0, 0]),
        (70, None, (3, 2, 1), [1, 2], [2, 3]),
        (99, None, (3, 2, 1), [1, 2], [2, 3]),
        (100, True, (5, 1, 0), [1, 3], [2, 3]),
        (80, None, (3, 2, 1), [1, 2], [2, 3]),
    ):
        plan = dict(doc["plan"], wood=amount)
        low = amount - plan["held"] - plan["price"]
        high = low + plan["deposit"]
        decision = True if low >= 0 else False if high < 0 else None
        item = observe(dict(doc, plan=plan))
        qualified = {r["match"]: r["eligible"] for r in item["rows"]}
        assert qualified["EC-04"] is decision is verdict
        assert tuple(sum(v is key for v in qualified.values()) for key in (True, False, None)) == counts
        assert item["score"]["adoption"] == adoption and item["score"]["arrival"] == arrival
    for delivered, result in ((145000, [3, 3]), (145001, [2, 3])):
        on_time = observe(revised(doc, "EC-06", delivered=delivered))
        assert on_time["score"]["arrival"] == result and on_time["score"]["adoption"] == [1, 2]
    assert exact(doc) == exact(read("../09-ai-review/economy.json"))
    assert observe(doc) == base
    print("离线整批复核已区分 403、409、410，另核单局前缀、空扫描边界与合法重取")


# 文件宽度定位同一次运行。每一步核实际视口和原焦点，原始量测与判定同行程取值。
ROWS = {
    "knowledge": ("外路启动窗口", "继续读外路启动窗口", "核对知识条目"),
    "report": ("双汊渡口 · 第 03 章", "续读报告", "核对章节"),
    "plan": ("来访队 · 首图阿拉伯", "重开赛前计划", "核对计划修订"),
    "branch": ("渡口回援 · 预置分支", "重开渡口分支", "核对预存位置"),
    "exercise": ("双线任务 · 题三", "继续复习", "核对曝光"),
}


def recorded(role, w, n, view, page, kind="check", ac="AC101"):
    rec = log(role, w)[n-1]
    assert (rec["kind"], rec["id"], rec["route"]) == (kind, ac, "#"+page), (role, w, n)
    assert exact(rec["viewport"]) == exact(view), (role, w, n, view)
    if kind == "check":
        assert exact(rec["actual"]) == exact(rec["expected"])
    return rec


def numbers(values):
    from math import isfinite
    assert all(type(v) in (int, float) and isfinite(v) for v in values)


def aligned(bounds, viewport):
    top, end, *lines, ring_top, ring_end, height = bounds
    numbers([top, end, ring_top, ring_end, height])
    assert lines and 0 <= top <= ring_top < ring_end <= end <= viewport[1]
    assert 52 <= ring_end - ring_top <= height
    for a, b in lines:
        numbers([a, b])
        assert top <= a < b < ring_top


def rotate_owner(w):
    raw = recorded("owner", w, 246, [390, 844], "W01", "mark")
    assert raw["label"] == "R7 本人四行十二次排版边界原数" and len(raw["actual"]) == 12
    for i, (slot, view, bounds) in enumerate(raw["actual"]):
        key = tuple(ROWS)[i//3]
        phase = ("初次返回", "844", "390")[i%3]
        size = [844, 390] if i%3 == 1 else [1440, 900] if i == 0 and w == 1440 else [390, 844]
        rec = recorded("owner", w, 233+i, size, "W01")
        assert rec["label"] == f"R7 横竖屏大字 {key} {phase}"
        assert rec["focus"] == ["BUTTON", "", "svContinue", ROWS[key][1]]
        assert key == slot and exact(size) == exact(view)
        assert exact(rec["actual"]) == exact([key, view, [key, *([True]*7), "17.5px", ""]])
        aligned(bounds, view)
        if i == 4:
            top, end, ink, _, low, height = bounds
            assert height > end-top and ink[0] == top and low < end
            # 仅遮掉标题上部 7 像素，按钮和环仍合格。
            must_reject(aligned, [top, end, [x-7 for x in ink], *bounds[-3:]], view)
    base = recorded("owner", w, 245, [390, 844], "W01")
    assert exact(base["actual"]) == exact(["#W01", "G2", "斥候", True])
    assert base["focus"][2] == "access"


def inside(port, rect, pad=0):
    left, top, right, bottom = port
    x, y, r, b = rect
    numbers([*port, *rect, pad])
    assert x < r and y < b
    assert left <= x-pad and r+pad <= right and top <= y-pad and b+pad <= bottom, (port, rect, pad)


def visible_layout(view, area, row, lines, button):
    inside([0, 0, *view], area)
    assert lines
    for line in lines:
        inside(area, line)
        inside(row, line)
    inside(area, button, 4)
    inside(row, button)
    assert button[2]-button[0] >= 44 and button[3]-button[1] >= 44
    assert max(line[-1] for line in lines) <= button[1]-4
    if row[3]-row[1] <= area[3]-area[1]:
        inside(area, row)
        return True
    return False


def short_keys(w, n, tag, item, summary):
    def part(i, kind="check"):
        rec = recorded("common", w, n+i, [320, 180], "M04", kind)
        actions = ("键盘按视觉顺序到详情标题", "滚读可见字行序号",
                   "详情从首行到末行均完整命中过，未被旧动作抢焦", "End 可到面板末尾且焦点留在本行")
        assert rec["label"] == tag+" 320×180 · "+actions[i]
        assert rec["focus"] == ["SUMMARY", "", None, summary]
        return rec["actual"]

    assert item["header"] == "static" and part(0) is True
    samples = part(1, "mark")
    assert len(samples) >= 2 and samples[1][0]-samples[0][0] == 65
    seen = set()
    previous = -1
    for y, lines in samples:
        numbers([y])
        assert y > previous and all(type(i) is int for i in lines)
        previous = y
        seen.update(lines)
    assert sorted(seen) == list(range(len(item["details"])))
    assert exact(part(2)) == exact([sorted(seen), True, item["text"], 65])
    assert part(3) is True


def rotate_common(w):
    # 原始坐标后紧跟对应判定。沿同一回程核换向、极矮窗逐行滚读及反向跳回。
    base = [390, 844] if w == 390 else [1440, 900]
    short = [320, 180]
    views = (base, [844, 390], [390, 844], [320, 280], [960, 220], short, short, base)
    for font, offset in (("14px", 0), ("17.5px", 130)):
        mode = "大字" if offset else "常规"
        opened = []
        for idx, (key, first) in enumerate(zip(ROWS, (799, 823, 847, 873, 902))):
            title, action, summary = ROWS[key]
            method = "键盘" if (w == 390) == (idx%2 == 0) else "指针"
            tag = f"C9 R7 M04 {mode} · {key} {method}"
            begin = (795, 819, 843, 867, 893)[idx] + offset
            target, terms = (("K01", ["外路启动窗口", "25:18"]), ("M06", ["F303", "6 秒"]),
                             ("B01", ["P@1", "SER-3@1", "SET@1"]), ("B01", ["预置版 1", "25:22", "西坡 2 倍"]),
                             ("K04", ["题三 · 已见，只复习", "149 秒"]))[idx]
            before = recorded("common", w, begin, base, "M04")
            reach = recorded("common", w, begin+1, base, target)
            assert before["label"] == tag+" · 出发前原行与已开项" and reach["label"] == tag+" · 核目标与资料值"
            assert before["actual"][:2] == [action, sorted(opened)] and before["actual"][2]
            assert exact(reach["actual"]) == exact(["#"+target, terms, 0])
            if key == "branch":
                assert recorded("common", w, begin+2, base, "B02")["actual"] == ["#B02", "25:22"]
                assert recorded("common", w, begin+3, base, "B01")["actual"] == [0, "重开渡口预存分支"]
            if key == "exercise":
                assert recorded("common", w, begin+3, base, "K04")["actual"] == ["个人 / a-1@1", "等待揭晓"]
                assert recorded("common", w, begin+6, base, "K04")["actual"] == ["本人原答", "独立复习", "162 秒确认"]
            opened.append(key)
            n = first + offset
            button = ["BUTTON", "", "svContinue", action]
            prior = recorded("common", w, n-1, base, "M04")
            assert prior["label"].startswith(tag) and prior["focus"] == button
            assert exact(prior["actual"][5]) == exact(sorted(opened))
            for step, view in enumerate(views):
                raw = recorded("common", w, n, view, "M04", "mark")
                status = recorded("common", w, n+1, view, "M04")
                suffix = "初次" if not step else f"{view[0]}×{view[1]}"
                if step == 6:
                    suffix += " 滚读后退一键"
                for rec in (raw, status):
                    assert rec["label"].startswith(f"{tag} {suffix} · ") and rec["focus"] == button
                g = raw["actual"]
                assert exact(g["view"]) == exact(view) and g["details"]
                facts = [key, "svAt-"+key, title, action, font, True, True, True,
                         4, True, True, True, True, True, "", view[0]>=960]
                assert exact(g["facts"]) == exact(facts)
                assert exact(status["actual"]) == exact([view, facts, True, sorted(opened), "#M04", [1, "我的学院"]])
                visible_layout(view, g["port"], g["row"], g["headline"], g["button"])
                if n == 955:
                    assert g["port"][-1] - (g["button"][-1]+4) == 0.234375
                    shifted = [x + (0.25 if i%2 else 0) for i,x in enumerate(g["button"])]
                    must_reject(inside, g["port"], shifted, 4)
                n += 2
                if step == 5:
                    short_keys(w, n, tag, g, summary)
                    n += 4
        assert recorded("common", w, 922+offset, short, "M04")["actual"] is True
        close = recorded("common", w, 923+offset, base, "M04")
        assert close["focus"][2] == "access"
        assert exact(close["actual"]) == exact(["#M04", "双汊渡口", "E06.d", 1, ""])
    for n, view in enumerate((short, [960, 220], base), 1055):
        ended = recorded("common", w, n, view, "M04")
        assert ended["focus"][1] == "svLearning" and exact(ended["actual"]) == exact([0, 0, True, True, ""])
    for n, result in ((1058, [[], [], []]), (1059, [0, "", 0])):
        denied = recorded("common", w, n, base, "M04")
        assert denied["focus"][-1] == "当前内容不可用" and exact(denied["actual"]) == exact(result)


def rotate_shell(w):
    source = log("shell", w)
    first = [390, 844] if w == 390 else [1440, 900]
    port, wide = [390, 844], [844, 390]
    total = fits = 0
    for last, page, font in ((777, "W01", "大字"), (987, "M04", "大字"),
                             (1196, "W01", "常规"), (1405, "M04", "常规")):
        prefix = f"C9 {page} {font} "
        indices = [i for i, rec in enumerate(source, 1)
                   if rec["label"].startswith(prefix) and rec["label"].endswith("按钮与命中")]
        itinerary = []
        opened = []
        for key in ROWS:
            opened.append(key)
            sizes = [first if key == "knowledge" else port, wide, port, port, [320, 261],
                     [960, 230], [1440, 900], [320, 190], [156, 240], port]
            for step, size in zip(["初退", "旋转", "旋转", "再退"]+["再排版"]*6, sizes):
                itinerary.append((key, key+" "+step, size, sorted(opened)))
        itinerary += [("exercise", op, [320, 190], sorted(opened)) for op in ("短屏点按复习", "短屏返回")]
        itinerary.append(("report", "重开", wide, ["report"]))
        assert len(indices) == len(itinerary) == 53
        for n, (key, step, view, current) in zip(indices, itinerary):
            title, action, _ = ROWS[key]
            tag = f"{prefix}{step} {view[0]}×{view[1]} · "
            raw = recorded("shell", w, n, view, page, "mark", "AC105")
            check_row = recorded("shell", w, n+1, view, page, ac="AC105")
            state = recorded("shell", w, n+2, view, page)
            for rec in (raw, check_row, state):
                assert rec["label"].startswith(tag) and rec["focus"] == ["BUTTON", "", "svContinue", action]
            g = raw["actual"]
            facts = dict(view=view, modal=view[0]<960, title=title, font="17.5px" if font=="大字" else "14px",
                         inkInside=True, inkClear=True, fit=True, rowKey=key, details="svAt-"+key,
                         open=True, readable=True, focus=True, action=["svContinue",key],
                         visible=True, hit=True, outline=["solid","2px","2px"])
            assert exact(g["checks"]) == exact(check_row["actual"]) == exact(facts)
            assert state["actual"] == [current, ""]
            fits += visible_layout(view, g["area"], g["row"], g["ink"], g["button"])
            total += 1
            if view == [156, 240] and font == "大字" and key == "report":
                assert len(g["ink"]) > 1 and recorded("shell", w, n+3, view, page, ac="AC105")["actual"] is True
            if step.endswith("再排版") and view == [320, 190]:
                before, after = recorded("shell", w, n+4, view, page, "mark", "AC105")["actual"]
                assert before[1] > g["area"][3] and before[2] is False
                assert g["area"][1] <= after[0] < after[1] <= g["area"][3] and after[2] is True
                seen = recorded("shell", w, n+5, view, page, ac="AC105")
                assert exact(seen["actual"]) == exact([True, True, True, "svContinue/"+key])
        note = recorded("shell", w, last-7, port, page, ac="AC105")
        assert note["focus"][1] == "svNote" and note["actual"][-1] is True
        assert recorded("shell", w, last-6, port, page)["focus"][2] == "access"
        base = recorded("shell", w, last-5, port, page, ac="AC002")
        target = ["#W01", "G2", "斥候", True] if page == "W01" else ["#M04", "E08.start", "W", "a11", 1, "post"]
        assert exact(base["actual"]) == exact(target)
        assert recorded("shell", w, last-4, port, page)["actual"] == ["", []]
        expired = recorded("shell", w, last, port, "M04", ac="AC105")
        assert exact(expired["actual"]) == exact([False, 0, 0, "当前内容不可用", False])
        assert expired["focus"][0] == "H1" and expired["focus"][-1] == "当前内容不可用"
    assert total == 212
    print(w, "换向与键序同趟核验，shell 整行可容纳、超高各", fits, total-fits)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("请用 python3 -IBS 运行")
    reject_conflicts()
    page_checks()
    for width in SIZES:
        ferry(width)
        research(width)
        economy(width)
        return_paths(width)
        personal(width)
        shared_returns(width)
        first_errors(width)
        coverage(width)
        rotate_owner(width)
        rotate_common(width)
        rotate_shell(width)
