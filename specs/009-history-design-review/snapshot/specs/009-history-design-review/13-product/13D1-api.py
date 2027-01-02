"""13D1 纸面交接验算。复用同包 10 的离线读例，仅读指定向量，不启动产品。"""
import csv
from datetime import datetime
from hashlib import sha256
import json
import os
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
N = Path(os.getenv("AOE13_INPUT", HERE)).resolve()


def unique(pairs):
    assert len(dict(pairs)) == len(pairs), "duplicate name"
    return dict(pairs)


def parse(data):
    return json.loads(data, object_pairs_hook=unique,
                      parse_constant=lambda s: (_ for _ in ()).throw(ValueError(s)))


def source(name):
    return parse((N / name).read_bytes())


def canon(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"),
                      allow_nan=False).encode()


def blocks(name):
    text = (N / (name + ".md")).read_text(encoding="utf8")
    return re.findall(r"```json\n(.*?)\n```", text, re.S)


s = parse((HERE / "13D1-api-cases.json").read_bytes())
a = source("13A-state.json")
bridge = source("../09-ai-review/bridge.json")
outbound = source("../09-ai-review/outbound.json")
vectors = source("../09-ai-review/09E-v1.json")["vectors"]
wiki = {v["request"]["request"]: v for v in source("../12-wiki-data/12F-cases.json")}
with (N / "../09-ai-review/09F-claims.csv").open(encoding="utf-8-sig") as f:
    atoms = {r["claim"]: r["support"].split() for r in csv.DictReader(f)}


def observations():
    # 这些是原型观察，不是服务器回执。
    version = sha256((N / "index.html").read_bytes()).hexdigest()
    assert version == "f30aca5907b97132b2c91c06f9c2ff1460fa8e0bf85a7596d4abb86ab3ef7a14"
    checks = [
        ("plan", 159, "AC039", ["E08.arrive", "F", "post"]),
        ("wiki", 53, "AC004", ["42000 毫秒", "外圈", "行 13"]),
        ("wiki", 123, "AC012", []),
        ("trial", 332, "AC003", False),
        ("trial", 387, "AC003", ["K02", "25:12", "25:18", "6 秒"]),
        ("trial", 473, "AC106", ["当前内容不可用", "重新核验身份"]),
        ("lesson", 33, "AC082", {"actual": ["仍在等待确认", "已锁 1/2 房"], "leaks": []}),
        ("common", 276, "AC008", ["F303", "E04.order", "E05.destroy"]),
        ("common", 708, "AC001", ["缺 10 木", "人口缺 1", "槽位重叠 1 秒"]),
        ("series", 309, "AC099", "晚到回复已丢弃。"),
        ("series", 364, "AC100", ["首差 · 第二笔晚 2 秒"]),
    ]
    runner = sha256((N / "checks/run.cjs").read_bytes()).hexdigest()
    for width in (390, 1440):
        logs = {}

        def read(name, n, case, route=None, *, view=None, kind="check"):
            if name not in logs:
                log = source(f"visits/{name}-{width}.json")
                assert (log["version"], log["width"], log["role"]) == (version, width, name)
                assert log["status"] == 0 and not log["errors"] and log["offline"] is True
                assert log["runner"] == runner
                assert log["suite"] == sha256((N / f"checks/{name}.cjs").read_bytes()).hexdigest()
                logs[name] = log["results"]
            row = logs[name][n-1]
            assert row["id"] == case and row["kind"] == kind
            actual_size = view if view is not None else [width, 844 if width == 390 else 900]
            assert canon(row["viewport"]) == canon(actual_size), (name, n, row["viewport"])
            assert route is None or row["route"] == "#" + route
            if kind == "check":
                assert canon(row["actual"]) == canon(row["expected"])
            else:
                assert kind == "mark" and "expected" not in row
            return row

        for name, n, ac, expected in checks:
            assert canon(read(name, n, ac)["actual"]) == canon(expected)
        history(read)
        corrections(read)
        economy(read)
        arrival(read)
        original_rows(read)
        changing_view(read, width)


def history(read):
    # 有权重取的个人行、关闭面板后才出现的底页分别核对。
    for n, base, target, slot, action in (
            (140, "W01", "K01", "knowledge", "继续读外路启动窗口"),
            (146, "W04", "M06", "report", "续读报告"),
            (151, "B01", "M06", "report", "续读报告")):
        assert read("owner", n, "AC101", target)["actual"] is True
        row = read("owner", n + 1, "AC101", base)
        assert row["actual"] == ["我的学院", action, slot, ""]
        assert row["focus"] == ["BUTTON", "", "svContinue", action]
        expanded = read("owner", n + 2, "AC101", base)
        assert canon(expanded["actual"]) == canon(["svAt-" + slot, True, True, True])
        assert expanded["focus"] == row["focus"]
        closed = read("owner", n + 3, "AC101", base)
        assert canon(closed["actual"]) == canon(["#" + base, True]) and closed["focus"][2] == "access"
    assert read("owner", 138, "AC101", "W01")["actual"] is True
    assert read("owner", 144, "AC101", "W01")["actual"] == ["G2", "斥候"]
    for n, page, action in ((43, "M01", "续读报告"), (74, "W01", "继续读外路启动窗口"),
                            (108, "K01", "继续复习"), (138, "B01", "重开赛前计划"),
                            (652, "W01", "续读报告"), (659, "W01", "继续读外路启动窗口"),
                            (675, "W01", "重开赛前计划")):
        case = "AC002" if n < 200 else "AC101"
        assert read("common", n-1, case, page)["actual"] == [1, "我的学院"]
        row = read("common", n, case, page)
        assert row["focus"][2:] == ["svContinue", action] and canon(row["actual"]) == canon([True]*4)
    assert read("common", 75, "AC002", "W01")["actual"] == [1, ""]
    assert read("common", 76, "AC002", "W01")["actual"] == ["K3 · 外路启动窗口"]
    base = read("common", 77, "AC002", "W01")["actual"]
    values = {item[1]: item[2] for item in base["fields"]}
    assert [base["focus"], values["ver"], values["q"]] == ["access", "G2", "斥候"]
    history_case = s["history"]
    envelope("history")
    envelope("resume")
    back_receipts()
    for q, r in (("send", "receive"), ("send", "lost"), ("send", "missing"), ("close", "base")):
        for k in ("request", "epoch"):
            assert canon(history_case[q][k]) == canon(history_case[r][k])
    assert history_case["send"]["returnKey"] != history_case["close"]["returnKey"]
    assert history_case["lost"] == dict(request="u12", epoch=15, state="UNAVAILABLE")
    personal, restored = history_case["receive"], history_case["base"]
    assert history_case["missing"] == dict(request="u12", epoch=15, state="TITLE",
                                           snapshot="my-list-5", scope="本人续读", focus="list")
    assert personal["expand"] is True and personal["detail"] == "外路启动窗口"
    place = ("knowledge", "my-k3", 1, "K3", "ConditionalRule/R@1", "svContinue/knowledge")
    live = tuple(personal[k] for k in ("row", "slotKey", "slotRevision", "path", "entry", "focus"))
    restore = runpy.run_path(str(N / "13A-state.py"))["personal"]
    assert restore(place, [], [live], True) == ("RESTORE", place, {place})
    for rows in ([], [live, live], [(*live[:2], True, *live[3:])], [(*live[:2], 2, *live[3:])]):
        assert restore(place, [place], rows, True) == ("TITLE", "list", set())
        assert restore(place, [place], rows, False) == ("UNAVAILABLE", None, set())
    returned = read("owner", 141, "AC101", "W01")
    assert [personal["panel"], personal["label"], personal["row"], ""] == returned["actual"]
    assert personal["focus"] == returned["focus"][2] + "/" + personal["row"]
    assert "note" not in personal and "note" not in restored
    ctx = source("../11-knowledge/11A1.json")["request"]["context"]
    assert (personal["entry"], personal["build"]) == (ctx["claim"], ctx["build"])
    assert (restored["focus"], restored["build"], restored["term"]) == (base["focus"], values["ver"], values["q"])
    assert read("common", 649, "AC101", "M06")["actual"][0] == "F303"
    assert read("common", 673, "AC101", "B01")["actual"][:2] == ["计划 P@1", "SER-3@1"]
    for n in (202, 206, 210):
        assert read("common", n, "AC015")["actual"] == [[], [], []]
        assert read("common", n+1, "AC015")["actual"] == [0, "", 0]
    assert read("common", 668, "AC101", "W01")["focus"][1] == "svLearning"
    assert read("common", 669, "AC101", "W01")["actual"] == ["本轮已结束", "已交回执 0 份"]
    for n in (190, 197):
        assert read("common", n, "AC101")["actual"] == ["本轮已结束", "不可续交"]
    for n in (78, 83, 86):
        assert read("shell", n, "AC101", "M03")["actual"][3] == "svContinue/knowledge"
        assert read("shell", n+1, "AC101", "M03")["actual"] == ""
    for n in (70, 75):
        assert read("shell", n, "AC002", "B01")["actual"] == ["赛制出处", "查看赛制出处", True, True]
    assert read("shell", 71, "AC002", "B01")["actual"] == ["异议与复核", "svRead/B", True]
    for n, button in ((72, "access"), (76, "svRead/B")):
        assert read("shell", n, "AC002", "B01")["actual"] == [False, button, True]
    assert read("common", 213, "AC002", "M01")["focus"][1] == "svList"
    assert read("common", 215, "AC008", "W01")["actual"] == ["t1", "u2", "旧称"]
    assert read("common", 218, "AC008", "W01")["actual"] == ["t1", None, None]


def corrections(read):
    for n, case, page in ((755, "AC080", "K04"), (815, "AC082", "K05"), (819, "AC082", "K05")):
        error = read("lesson", n, case, page)["actual"]
        assert error["visible"] == "请填写 0 至 100 之间的整数信心"
        assert error["focus"] is error["linked"] is error["invalid"] is True and error["pending"] == 0
    assert read("lesson", 757, "AC080")["actual"] == [True, "101"]
    assert read("lesson", 771, "AC080")["actual"] == [0, 0]
    assert read("lesson", 772, "AC080")["actual"]["actual"][1] == "信心 100%"
    assert read("lesson", 811, "AC080")["actual"] == [0, 0, 0]
    for n in (818, 826):
        assert read("lesson", n, "AC082")["actual"] == ["", ""]
    assert read("lesson", 821, "AC082")["actual"]["actual"][1] == "信心 0%"
    for n, case in ((773, "AC080"), (822, "AC082")):
        assert read("lesson", n, case)["actual"] == {"actual": ["已锁答", "交卷回执", "等待揭晓"], "leaks": []}
    assert read("lesson", 824, "AC082")["actual"]["actual"] == ["已锁 1/2 房", "原答 1/2 份"]


def economy(read):
    ec = source("../09-ai-review/economy.json")
    assert canon(ec_packet(ec)) == canon(ec_examples["cases"]["expansion"]["response"])
    plan = ec["plan"]
    table = read("economy", 189, "AC061", "W04")["actual"]
    assert len(ec["rows"]) == len(table) == 6
    # 此组库存扣预留后不能支付，故需先序交存。单槽按两项串行。
    assert plan["wood"] - plan["held"] < plan["price"] <= plan["wood"] - plan["held"] + plan["deposit"]
    eligible = []
    for row in ec["rows"]:
        research = (max if row["slots"] == 2 else sum)(plan["research_ms"])
        earliest = plan["decision"] + max(research, plan["build_ms"]) + plan["train_ms"]
        if row["deposit_ms"] < plan["decision"] and earliest <= plan["deadline"]:
            eligible.append(row)
    assert [r["game"] for r in eligible] == [view[0] for view in table if view[3] == "合格"]
    assert [r["game"] for r in eligible] == ["EC-01", "EC-05", "EC-06"]
    assert all(row["game"] == view[0] and (str(row["start"]) if row["start"] is not None else "未证") == view[4]
               for row, view in zip(ec["rows"], table))
    assert sum(r["delivered"] <= plan["deadline"] for r in eligible) == 2
    low, high = plan["decision"], plan["deadline"] - plan["build_ms"] - plan["train_ms"]
    assert (low, high) == (100000, 110000) and eligible[1]["delivered"] == 143000
    assert read("economy", 187, "AC061", "W04")["actual"][1][0] == "采用1/2·按期2/3"
    # 每个假设各用空账，先核整份观察，才与手算的可判分母和独立交付核对。
    for start in (eligible[-1]["start"], low, high, high + 1, None):
        for closed in (False, True):
            doc = parse(canon(ec))
            doc["rows"][-1].update(start=start, work_closed=closed)
            answer = ec_packet(doc)
            assert (answer["status"], answer["code"]) == (200, "PARTIAL")
            score = answer["data"]["score"]
            use = "yes" if start in (100000, 110000) else "no" if closed else "unknown"
            assert [r["adopt"] for r in answer["data"]["rows"] if r["eligible"]] == ["yes", "unknown", use]
            assert score["unknown_use"] == (["EC-05", "EC-06"] if use == "unknown" else ["EC-05"])
            assert score["adoption"] == {"yes": [2, 2], "no": [1, 2], "unknown": [1, 1]}[use]
            assert score["arrival"] == [2, 3]


def match():
    loc, intent = a["A"], a["intent"]
    post = bridge["after"]
    base = vectors["BASE"]
    reply = base["response"]["data"]
    assert loc["ref"] == intent["focusRef"] and intent["to"] == loc["page"]
    assert loc["question"] == bridge["question"] == base["request"]["question"]
    assert loc["field"] == "arrived" and loc["at"] == post["arrived_ms"] == a["result"]["projection"]["at"]
    assert a["Tdiff"]["at"] == post["started_ms"]
    ref = base["response"]["ref"]
    assert [ref[k] for k in ("fact", "tactic", "definition", "report")] == bridge["revisions"]
    assert ref["game"] == loc["match"] and ref["build"] == loc["build"]
    assert atoms["F413.1"] == ["E06.a", "E08.arrive"]
    assert atoms["F412.2"] == ["E08.arrive", "E09.breach"]
    assert reply["arrival_delta_ms"] == loc["at"] - bridge["prior"]["deadline_ms"] == 22000
    assert reply["breach_delta_ms"] == loc["at"] - post["breach_ms"] == 12000
    assert "E08.journey" not in reply["refs"]
    for name, status in [("DISPUTE", 202), ("ISSUE_PENDING", 202), ("ISSUE_LOCK", 200),
                         ("WRONG_TICKET", 409), ("WRONG_ISSUE", 403),
                         ("ISSUE_CONFLICT", 409), ("STALE_WRITE_ECHO", 410)]:
        q, r = (vectors[name][k] for k in ("request", "response"))
        assert q["request_key"] == r["request_key"] and r["status"] == status
        if status >= 400:
            assert r["data"] is None and r["ref"] is None
    lock = vectors["ISSUE_LOCK"]["response"]
    assert lock["data"]["slack_ms"] is None and lock["data"]["latest_ms"] == reply["latest_ms"]
    assert vectors["REPLAY_ISSUE"]["response"] == lock
    packet = a["packet"]
    for field in ("slot", "epoch", "request", "condition", "target", "grant", "snapshot"):
        changed = dict(packet)
        changed[field] = False if isinstance(packet[field], int) else "old"
        assert not can_render(changed, packet, True)
    assert can_render(packet, packet, True) and not can_render(packet, packet, False)


def can_render(inflight, active, live):
    return live is True and canon(inflight) == canon(active)


def study():
    research = source("../10-cross-match/research.json")
    cases = research["cases"]
    baseline = cases["baseline"]
    packet = baseline["response"]
    data = packet["data"].copy()
    digest = data.pop("content")
    assert sha256(canon(data)).hexdigest() == digest
    assert packet["status"] == 200 and packet["code"] == "PARTIAL"
    assert baseline["request"]["snapshot"] == packet["snapshot"] == data["n20"]
    grant = research["grants"][baseline["given"]]
    assert all(data[k] == grant[k] for k in ("tenant", "target", "use", "epoch", "study"))
    rows = data["rows"]
    assert len({tuple(r[k] for k in ("match", "actor", "slot", "source", "window"))
                for r in rows}) == len(rows) == 7
    row = next(r for r in rows if r["source"] == "a")
    for field in ("actor", "slot", "source", "window"):
        assert row[field] == bridge["research_alias"][field]
    for part, key in [("response", "prefix"), ("action", "action"), ("result", "result")]:
        msg = outbound[part]
        assert row["refs"][key][0] == msg["key"] and msg["part"] == key
        assert msg["edition"] == row["match"] + "/" + row["fact"]
        assert msg["row"]["question"] == bridge["question"]
    assert "seen_ms" not in outbound["response"]["row"]["prior"]
    assert "after" not in outbound["response"]["row"] and row["refs"]["scan"] == "C5@Ferry-1"
    assert row["start_ms"] == outbound["action"]["row"]["after"]["started_ms"]
    assert row["arrival_ms"] == outbound["result"]["row"]["after"]["arrived_ms"]
    used = [r for r in rows if r["adopt"] != "unknown"]
    yes = [r for r in used if r["adopt"] == "yes"]
    score = data["score"]
    assert [len(yes), len(used)] == score["adoption"]
    assert [len({r["match"] for r in g}) for g in (yes, used)] == score["appearance"]
    assert [sum(r["on_time"] is True for r in rows),
            sum(r["on_time"] is not None for r in rows)] == score["arrival"]
    assert data["score"]["arrival"] == [3, 6]
    for name, status in [("partial_rights", 403), ("denied", 403), ("stale", 409),
                         ("old", 410), ("wrong_rev_narrow", 403)]:
        q, r = (cases[name][k] for k in ("request", "response"))
        assert q["key"] == r["key"] and r["status"] == status
        assert r["data"] is None and r["snapshot"] is None


def rules():
    for suffix in ("first", "new"):
        find, entry, case, back = [wiki[f"{op}-{suffix}"] for op in ("find", "open", "case", "back")]
        for pair in (find, entry, case, back):
            q, r = pair["request"], pair["expect"]
            assert r["status"] == "ok" and q["scopes"] == r["scopes"]
            assert q["epoch"] == r["epoch"] and r["request"] == q["request"]
        token = entry["expect"]["return_key"]
        assert token == case["request"]["query"]["origin"] == back["request"]["query"]["key"]
        assert entry["request"]["ref"] in find["expect"]["data"]["facts"]["candidates"]
        assert back["expect"]["position"]["scroll"] == 13
        assert case["expect"]["data"]["facts"]["generation"] == 2
    assert wiki["open-first"]["expect"]["return_key"] != token
    for key in ("denied-case", "denied-back"):
        assert wiki[key]["expect"] == {"schema": 1, "request": key, "status": "unavailable"}
    reply = wiki["open-first"]["expect"]
    f = reply["data"]["facts"]
    distance, speed = f["distance"]["value"], f["speed"]["value"]
    duration = (distance * 1000 + speed - 1) // speed + f["preparation"]["value"]
    assert duration == reply["data"]["derived"]["duration"]["value"] == 42000
    report = s["S04"]["native"]
    item = next(p for p in reply["proof"] if p["locator"] == report["field"])
    assert report["actual"] == {"unit": f["distance"]["unit"], "value": distance}
    assert report["evidence"] == [item["ref"]]
    assert (report["expected"]["value"] * 1000 + speed - 1) // speed - duration == 8000
    assert atoms["F404.2"] == ["E06.b"]  # 独立估时并不读取该条 Wiki 距离
    return duration


def budget_decision(q, fixed, valid, accepted):
    # 仅演算本题预算、清单与禁线的单项改动。
    if valid is not True or q["targets"] != fixed["targets"]:
        return "UNAVAILABLE"
    budget = q.get("budget")
    if type(budget) is not list or len(budget) != 2:
        return "INVALID"
    for line, unit in zip(budget, ("ms", "token")):
        if type(line) is not dict or set(line) != {"unit", "value"} or line["unit"] != unit:
            return "INVALID"
        if type(line["value"]) is not int or not 0 <= line["value"] < 2**63:
            return "INVALID"
    if q["requested"] != fixed["requested"]:
        return "STALE"
    if canon(q) == canon(fixed):
        return "已校验"
    return "KEY_CONFLICT" if accepted else "INVALID"


def knowledge(duration):
    exercise = source("../11-knowledge/11A1.json")
    x = source("../11-knowledge/exchange.json")
    q, answer = exercise["request"], exercise["view"]["base"]
    signed = x["given"]["authority"]["1"]
    assert sha256(canon(q)).hexdigest() == signed["n23"]
    assert q["context"]["grantEpoch"] == signed["generation"]
    fixed = q["budget"]
    for accepted in (False, True):
        assert budget_decision(q, q, True, accepted) == "已校验"
        for invalid in (None, [], fixed[:1], fixed + fixed[:1], fixed[::-1], {"ms": 60}):
            assert budget_decision(dict(q, budget=invalid), q, True, accepted) == "INVALID"
        assert budget_decision({k: v for k, v in q.items() if k != "budget"},
                               q, True, accepted) == "INVALID"
        for i, entry in enumerate(fixed):
            for bad in (None, True, 0, "ms", ["unit", "value"], {}, {"value": 0},
                        dict(entry, extra=1), dict(entry, unit="s"), dict(entry, value=False),
                        dict(entry, value=1.0), dict(entry, value=-1), dict(entry, value=2**63)):
                broken = fixed.copy()
                broken[i] = bad
                sample = dict(q, budget=broken)
                assert budget_decision(sample, q, True, accepted) == "INVALID"
                assert budget_decision(sample, q, False, accepted) == "UNAVAILABLE"
                assert budget_decision(dict(sample, targets=["Option/outer@2"]),
                                       q, True, accepted) == "UNAVAILABLE"
            for value in (0, 2**63 - 1):
                valid = fixed.copy()
                valid[i] = dict(entry, value=value)
                decision = budget_decision(dict(q, budget=valid), q, True, accepted)
                if value == entry["value"]:
                    assert decision == "已校验"
                else:
                    assert decision == ("KEY_CONFLICT" if accepted else "INVALID")
        plus = dict(q, budget=[dict(fixed[0], value=61), fixed[1]])
        assert budget_decision(plus, q, True, accepted) == ("KEY_CONFLICT" if accepted else "INVALID")
        stale = dict(q, requested="Manifest/F1@9")
        assert budget_decision(stale, q, True, accepted) == "STALE"
        assert budget_decision(stale, q, False, accepted) == "UNAVAILABLE"
    c = next(v["cells"] for v in source("../09-ai-review/09C-vectors.json")["responses"]
             if v["id"] == "C1")
    plan, msg, work, cost = c["plan"], c["msg"][0], c["free"], c["cost"]
    assert msg["valid"] and msg["earliest_verified"] and work["unlocked"]
    assert c["open"] and plan["inclusive"] and cost["through_deadline"]
    ready = max(plan["formed_ms"], msg["delivered_ms"], work["release_ms"],
                cost["route_known_ms"], cost["route_ready_ms"])
    latest = plan["arrive_by_ms"] - duration
    assert c["route"] == [duration, duration] and ready == q["context"]["asOfGameMs"]
    assert latest == x["expect"]["latest"] == answer["latest"]
    assert x["expect"]["interval"] == [latest - ready] * 2
    assert latest - ready == answer["initial"] == 6000
    assert latest - (ready + 10000) == -4000
    return latest


def lesson():
    lesson = source("../12-wiki-data/transfer.json")
    _, sequence = blocks("13B3-class")
    first, waiting, sign, signed, show, shown, poll, polled = map(parse, sequence.splitlines())
    assert first["session"] == sign["session"] == show["session"] == lesson["activity"]
    roster = {(room, pupil) for room, pupils in lesson["rooms"].items() for pupil in pupils}
    answers = {pupil: key for pupil, item, rev, key, *_ in lesson["answers"]
               if item == lesson["item"] and rev == 1}
    locked = {(room, pupil) for school, room, pupil, item, rev, state, key in lesson["assignments"]
              if school == lesson["class_space"] and state == "locked"
              and item == lesson["item"] and rev == 1 and answers[pupil] == key}
    assert len(locked) == waiting["confirmations"] < len(roster) == waiting["required"]
    assert waiting["state"] == "WAIT" and sign["step"] == waiting["step"]
    assert len(answers) == 2 and sign["answer"] == answers["乙"]
    assert roster - locked == {(sign["room"], "乙")}
    assert locked | {(sign["room"], "乙")} == roster
    assert locked | {("R2", "乙")} != roster  # 同房回执重复不补另一房
    assert sign["step"] + 1 == signed["step"] == show["step"]
    assert show["step"] + 1 == shown["step"] == polled["step"]
    assert shown["decision"] == polled["decision"] and shown["phase"] == "揭晓"


def plan(duration, latest):
    preview, result, save, receipt = map(parse, blocks("13B4"))
    p = result["projection"]
    planned = preview["changes"][0]["value"]
    assert p["proposal"]["margin_ms"] == latest - planned == -4000
    assert p["proposal"]["arrival_ms"] is None
    assert save["body"]["changes"][1] == dict(field="extend_clear", value=True, unit="flag")
    assert planned + duration == source("../11-knowledge/exchange.json")["expect"]["eta_ms"]
    assert receipt["projection"]["branch"] == preview["branch"]["id"] + "@" + str(save["body"]["expect"]+1)
    _, conflict, commit, done = map(parse, blocks("13B4-team"))
    item = conflict["conflicts"][0]
    assert item["need"] - item["capacity"] == item["short"] == 4
    assert done["holds"] == commit["holds"] and done["book"] == commit["expect"] + 1
    assert done["pending"] == ["甲", "乙"]
    series = list(map(parse, blocks("13B4-series")))
    freeze, frozen, audit, after = series[-4:]
    assert freeze["plan"] == audit["plan"] and freeze["expect"] + 1 == frozen["book"]
    assert after["first"]["id"] == after["rows"][1]["id"] == "P2"
    assert after["rows"][1]["actual_ms"] - after["first"]["at_ms"] == 2000
    start, end, early, before = [datetime.fromisoformat("2026-12-20T19:" + t + "+08:00")
                                 for t in ("00:00", "03:00", "02:30", "02:29.999")]
    assert start <= before < min(early, end) and not start <= early < min(early, end)


def bookmark():
    # 只演算已登记的报告续读槽。live 表示本次用途、目标与回执均已核权。
    box, original = s["S02"], a["write"]
    envelope("S02")
    assert canon(box["found"]) == canon(dict(box["receive"], request=box["ask"]["request"], epoch=box["ask"]["epoch"]))
    assert canon(box["undo"]["body"]["target"]) == canon(box["send"]["body"]["target"])
    assert canon([box["receive"]["revision"], box["undo"]["body"]["expect"], box["removed"]["revision"]]) == canon([2, 2, 3])
    q = box["send"]
    assert (q["action"], q["key"]) == (original["operation"], original["key"])
    assert canon(q["body"]) == canon(original["body"])
    init = (1, {}, ())

    def valid(key, body):
        if type(key) is not str or not key.strip() or type(body) is not dict:
            return False
        if set(body) != {"purpose", "target", "folder", "expect", "chapter"}:
            return False
        ref = body["target"]
        return (body["folder"] == original["body"]["folder"]
                and body["purpose"] == original["body"]["purpose"]
                and type(body["chapter"]) is int and 1 <= body["chapter"] <= 6
                and type(body["expect"]) is int and body["expect"] > 0
                and type(ref) is dict and set(ref) == {"kind", "id", "revision"}
                and ref["kind"] == "Report"
                and type(ref["id"]) is str and bool(ref["id"].strip())
                and type(ref["revision"]) is int and ref["revision"] > 0)

    def step(state, fault, delta, live):
        if live is not True:
            return state, "UNAVAILABLE"
        if type(delta) is not dict:
            return state, "INVALID"
        body = {**q["body"], **delta}
        op_key = "q2" if fault == "other" else q["key"]
        if not valid(op_key, body):
            return state, "INVALID"
        version, posted, events = state
        key = (original["space"], original["caller"], q["action"], op_key)
        if key in posted:
            return state, "OK" if posted[key] == canon(body) else "KEY_CONFLICT"
        if body["expect"] != version:
            return state, "STALE"
        if fault == "before":
            return state, "ABORT"
        committed = version + 1, {**posted, key: canon(body)}, events + (key,)
        return committed, "TIMEOUT" if fault == "after" else "OK"

    assert step(init, "before", {}, True) == (init, "ABORT")
    state = init
    for attempt, delta, live, expected in s["conflicts"]:
        state, actual = step(state, attempt, delta, live)
        assert actual == expected, (attempt, actual)
    version, posted, events = state
    assert len(posted) == len(events) == 1 and version == box["receive"]["revision"]
    assert step(init, "retry", {}, True) == (state, "OK")
    ref = q["body"]["target"]
    invalid = [{"target": None}, {"target": []}, {"target": dict(ref, extra=0)},
               {"target": dict(ref, kind="Plan")}, {"target": dict(ref, id=" ")},
               {"target": dict(ref, id=1)}, {"folder": ""}, {"purpose": None},
               {"chapter": 7}, {"draft": "笔记"}]
    for value in (True, False, 1.0, "1", None, 0, -1):
        invalid.extend([{"expect": value}, {"chapter": value},
                        {"target": dict(ref, revision=value)}])
    for missing in ref:
        invalid.append({"target": {k: v for k, v in ref.items() if k != missing}})
    for missing in q["body"]:
        assert not valid(q["key"], {k: v for k, v in q["body"].items() if k != missing})
    for attempt in ("retry", "other"):
        for delta in invalid:
            assert step(init, attempt, delta, True) == (init, "INVALID")
            assert step(state, attempt, delta, True) == (state, "INVALID")
            assert step(state, attempt, delta, False) == (state, "UNAVAILABLE")
        assert step(state, attempt, {}, 1) == (state, "UNAVAILABLE")
    assert step(state, "retry", {"target": dict(reversed(list(ref.items())))}, True) == (state, "OK")
    for chapter in (1, 6):
        assert step(state, "retry", {"chapter": chapter}, True) == (state, "KEY_CONFLICT")
        assert step(state, "other", {"chapter": chapter}, True) == (state, "STALE")
    # 从独立基线反转提交顺序。合法新键也须用重审后的版号。
    alt, status = step(init, "other", {}, True)
    assert status == "OK" and step(alt, "retry", {}, True) == (alt, "STALE")
    updated, status = step(state, "other", {"expect": version}, True)
    assert status == "OK" and updated[0] == version + 1 and len(updated[1]) == len(updated[2]) == 2
    assert box["ask"]["key"] == q["key"] and box["ask"]["originalAction"] == q["action"]
    assert box["found"] == dict(box["receive"], request=box["ask"]["request"], epoch=box["ask"]["epoch"])
    assert box["undo"]["body"]["expect"] == version == box["removed"]["revision"] - 1
    assert box["removed"]["linked"] is False and box["undo"]["key"] != q["key"]
    for kind in ("lost", "pending", "absent"):
        assert set(box[kind]) == {"request", "epoch", "state"}


def common():
    for group in ("S01", "S02", "S03", "S04", "export"):
        obj = s[group]
        envelope(group)
        assert obj["receive"]["request"] == obj["send"]["request"]
        assert obj["receive"]["epoch"] == obj["send"]["epoch"]
        assert set(obj["lost"]) == {"request", "epoch", "state"} and obj["lost"]["state"] == "UNAVAILABLE"
    assert s["S01"]["receive"]["items"][0]["atoms"] == atoms["F303.1"]
    x = s["S03"]
    body = x["send"]["body"]
    generation = x["receive"]["generation"]
    assert x["read"]["link"] == x["receive"]["link"] and x["found"]["scope"] in body["fields"]
    assert canon([generation, x["revoke"]["body"]["generation"], x["revoke"]["body"]["expect"]]) == canon([2, 2, 4])
    begin, end = (datetime.fromisoformat(body[k]) for k in ("from", "until"))
    sample = datetime.fromisoformat("2026-12-29T19:02:59+08:00")

    def open_link(who, when, key, current, stopped, closed):
        ok = (who == body["recipient"] and begin <= when < end and key in {x["receive"]["link"], "L2b"}
              and key not in closed and generation == current and current not in stopped)
        return x["found"] if ok else x["lost"]

    for who, when, link, gen, revoked, blocked, expected in (
        ("乙", sample, "L2a", 2, [], [], "OK"),
        ("乙", end, "L2a", 2, [], [], "UNAVAILABLE"),
        ("丙", sample, "L2a", 2, [], [], "UNAVAILABLE"),
        ("乙", sample, "L2a", 2, [], ["L2a"], "UNAVAILABLE"),
        ("乙", sample, "L2b", 2, [], ["L2a"], "OK"),
        ("乙", sample, "L2b", 2, [2], [], "UNAVAILABLE"),
        ("乙", sample, "L2a", 3, [], [], "UNAVAILABLE")):
        assert open_link(who, when, link, gen, revoked, blocked)["state"] == expected
    assert x["revoke"]["body"]["generation"] == generation
    assert x["poll"]["receipt"] == x["blocked"]["receipt"]
    part = x["partial"]
    assert part["blocked"] is True and part["failed"] == ["索引"]
    assert canon([x["blocked"]["pending"], part["retries"]]) == canon([3, 0])
    assert len(set(part["completed"] + part["failed"])) == x["blocked"]["pending"]
    assert s["export"]["pickup"]["receipt"] == s["export"]["receive"]["receipt"]
    report = s["S04"]
    assert report["send"]["body"]["side"] == report["native"]["condition"]["side"] == 0
    assert canon(report["native"]["object"]) == canon(dict(kind="Recording", id="G1", revision=1))
    for k in ("field", "expected", "actual", "symptom", "reproduce"):
        assert report["send"]["body"][k] == report["native"][k]
    assert report["native"]["request"] == report["nativeReply"]["request"]
    assert report["nativeReply"]["state"] == "待审" and report["receive"]["status"] == "待核"


# 同包 study/1 离线练习。内存替换取证点，退出时还原。没有发件或持久写入。
from copy import deepcopy
import runpy
from unittest.mock import patch

ec_examples = source("../10-cross-match/research.json")
ec_receipts = runpy.run_path(str(N.parent / "10-cross-match/receipts.py"))


def ec_packet(doc, *, case="expansion", book=None, deny=None, at=1):
    """第 at 次取证起改读 doc。仅使用预置请求及许可，不从观察取权。"""
    example = ec_examples["cases"][case]
    grant = deepcopy(ec_examples["grants"][example["given"]])
    env = ec_receipts["R"]["read"].__globals__
    permit = deepcopy(env["ec_grant"])
    if deny == "recipient":
        grant["rights"] = []
    if deny == "provider":
        permit["rows"]["EC-01"]["prefix"] = False
    if deny == "action":
        permit["rows"]["EC-01"]["action"] = False
    original = env["sample"]
    count = 0

    def sample():
        nonlocal count
        count += 1
        return original() if count < at else doc

    with patch.dict(env, sample=sample, ec_grant=permit):
        result = ec_receipts["research"](example["request"], grant, {} if book is None else book)
    if deny is None:
        assert count >= at
    return result


def ec_conflicts():
    doc = source("../09-ai-review/economy.json")
    cases = ec_examples["cases"]
    # 另起空账改库存。EC-04 同刻先后未知，双槽满足时间条件，支付取两界。
    for wood in (69, 70, 99, 100, 80):
        candidate = deepcopy(doc)
        candidate["plan"]["wood"] = wood
        original = canon(candidate)
        first = ec_packet(candidate)
        assert first["status"] == 200 and canon(ec_packet(candidate)) == canon(first)
        assert canon(candidate) == original
        row = first["data"]["rows"][3]
        low, high = wood - 100, wood - 70
        assert row["match"] == "EC-04" and row["earliest_ms"] == 140000
        assert row["eligible"] is (False if high < 0 else True if low >= 0 else None)
        score = first["data"]["score"]
        assert score["eligible"] == (0 if wood == 69 else 5 if wood == 100 else 3)
        assert score["adoption"] == ([0, 0] if wood == 69 else [1, 3] if wood == 100 else [1, 2])
        assert score["arrival"] == ([0, 0] if wood == 69 else [2, 3])
    assert canon(first) == canon(cases["expansion"]["response"])
    assert doc == source("../09-ai-review/economy.json")
    saved = {}
    for case in ("expansion", "pay_early"):
        response = ec_packet(doc, case=case, book=saved)
        assert canon(response) == canon(cases[case]["response"])
    assert len(saved) == 2

    def change(game, **updates):
        copy = deepcopy(doc)
        row, = [v for v in copy["rows"] if v["game"] == game]
        row.update(updates)
        return copy

    def refuse(value, status, prior, case="expansion", **kw):
        ledger = deepcopy(prior)
        code = {403: "DENIED", 409: "CONFLICT", 410: "RETIRED"}[status]
        expected = dict(wire="study/1", key=cases[case]["request"]["key"],
                        status=status, code=code, data=None, snapshot=None)
        assert ec_packet(value, case=case, book=ledger, **kw) == expected and ledger == prior

    wrong = [change("EC-06", start=start, work_closed=closed)
             for start in (99999, 99998) for closed in (True, False)]
    wrong.extend([change("EC-06", order=None, start=99999),
                  change("EC-06", start=100000, order=100001),
                  change("EC-06", start=True), change("EC-06", work_closed=1),
                  change("EC-01", first_work=129999),
                  change("EC-01", tech_done=99999, first_work=None, delivered=None)])
    missing = deepcopy(doc)
    del missing["rows"][-1]["start"]
    wrong.append(missing)

    # 到闭端已完工、开工首件或交付，与同线空扫描不相容。研究可并行。
    for field in ("building_done", "first_work", "delivered"):
        for t in (109999, 110000):
            wrong.append(change("EC-05", work_closed=True, **{field: t}))
        edge = change("EC-05", work_closed=True, **{field: 110001})
        assert ec_packet(edge)["data"]["score"]["adoption"] == [1, 3]
        gap = change("EC-05", work_closed=False, **{field: 110000})
        assert ec_packet(gap)["data"]["score"]["unknown_use"] == ["EC-05"]
    parallel = change("EC-05", work_closed=True, tech_done=110000)
    assert ec_packet(parallel)["data"]["score"]["adoption"] == [1, 3]

    bad = change("EC-01", building_done=100500)
    revised = change("EC-06", delivered=146001)
    prefix = cases["pay_early"]["response"]
    for prior in ({}, saved):
        for value in wrong:
            refuse(value, 409, prior)
            for side in ("recipient", "provider"):
                refuse(value, 403, prior, deny=side)
        # 首读、复读和两次提交前的八个取证点。前缀只校验已授权的决定信息。
        for at in range(1, 9):
            refuse(bad, 409, prior, at=at)
            ledger = deepcopy(prior)
            reply = ec_packet(bad, case="pay_early", book=ledger, at=at)
            assert canon(reply) == canon(prefix)
            assert ledger == {k: v for k, v in saved.items() if k in prior or k[-1] == prefix["key"]}
        refuse(bad, 403, prior, deny="action")
        assert ec_packet(bad, case="pay_early", deny="action") == prefix
        for side in ("recipient", "provider"):
            refuse(bad, 403, prior, case="pay_early", deny=side)
            refuse(revised, 403, prior, deny=side)
        refuse(change("EC-01", slots=True), 409, prior, case="pay_early")
        # 同号恢复原件可以重读。另一合法观察即使不改变比例也不能沿用旧回执。
        repaired = deepcopy(prior)
        assert ec_packet(bad, book=repaired)["status"] == 409
        assert ec_packet(doc, book=repaired) == cases["expansion"]["response"]
        refuse(revised, 410, repaired)
    assert ec_packet(revised)["data"]["score"] == cases["expansion"]["response"]["data"]["score"]


def original_rows(read):
    base = ["G2", "斥候", True]
    n = 155
    for slot, action, page, fields in (
            ("knowledge", "继续读外路启动窗口", "K01", ["外路启动窗口", "25:18"]),
            ("report", "续读报告", "M06", ["F303", "续投令"]),
            ("exercise", "继续复习", "K04", ["题三 · 已见，只复习", "149 秒"]),
            ("plan", "重开赛前计划", "B01", ["计划 P@1", "SER-3@1", "SET@1"]),
            ("branch", "重开渡口分支", "B01", ["预置版 1", "25:22", "西坡 2 倍"])):
        other = "knowledge" if slot == "report" else "report"
        for state, opened in (("直达", []), ("只开本人", [slot]), ("只开他行", [other])):
            def take(expected, route="W01"):
                nonlocal n
                row = read("owner", n, "AC101", route)
                assert row["label"].startswith(f"S02 单次 {slot} {state} ")
                assert canon(row["actual"]) == canon(expected), (n, row["actual"])
                n += 1
                return row["focus"]

            take(base)
            take([action, opened, True])
            take(["#" + page, fields], page)
            if slot == "exercise":
                take(True, page)
            restored = dict(desk="我的学院", action=action, row=slot, slot="svAt-" + slot,
                            expanded=True, detail=True, active=True, inside=True, hit=True,
                            ring=True, frame=True, note="")
            assert take([restored, sorted({*opened, slot}), base]) == ["BUTTON", "", "svContinue", action]
            assert take(["#W01", True, base])[2] == "access"
    assert n == 233
    assert canon(read("lesson", 870, "AC080", "K01")["actual"]) == canon(["#K01", 1])
    assert canon(read("lesson", 871, "AC080", "M01")["actual"]) == canon(["#M01", False, True])


def arrival(read):
    c = source("../09-ai-review/09C-vectors.json")
    x = c["common"]
    cells = {r["id"]: r for r in c["responses"]}
    plan = cells["C1"]["cells"]
    move = cells["C2"]["cells"]
    arrival = cells["C3"]
    (ref,) = arrival["cells"]["arrival"]
    fact = arrival["proofs"][ref]
    assert fact["kind"] == "arrival" and fact["locator"] == "E08/arrival"
    assert x["game"] == a["A"]["match"] and x["build"] == a["A"]["build"]
    assert x["side"] == "A" and x["clock"] == "game-ms"
    assert fact["target"] == plan["plan"]["target"] == "G/inside"
    assert fact["units"] == x["units"] == move["move"]["units"] == ["a9", "a10", "a11", "a12"]
    assert fact["task_root"] == x["task_root"] == move["move"]["task_root"] == "FG-01/A/1"
    at = fact["at_ms"]
    assert at == a["A"]["at"] == 1582000 and plan["plan"]["inclusive"] is True
    assert at - plan["plan"]["arrive_by_ms"] == 22000
    assert at - arrival["cells"]["gate"] == 12000 and at - move["start"] == 42000
    assert plan["msg"][0]["delivered_ms"] - plan["seen"] == 2000
    report = read("report", 9498, "AC027", "M04")
    assert report["actual"] == [["C1.plan", x["task_root"], "首代 a9～a12", "东门内侧 G/inside",
                                 "1560000 毫秒含等"], "E06.a", "四骑比计划交接时刻晚到 22 秒。"]

    def evidence(n, fields, page="M04"):
        row = read("trial", n, "AC045", page)
        assert row["actual"] == [[fields, []], [fields, []]], n  # 可见文字和可访问性树
        return row["label"]

    both = ["26:22", "东门内侧 G/inside", "晚交接 22 秒", "晚破口 12 秒", "实隔 42 秒"]
    evidence(564, both + ["C3.arrival", x["task_root"], "渡口 · 仅为手选场景"])
    evidence(565, ["E08.order", "E08.accept", "E08.start", "E08.arrive", "1540000", "1582000"])
    evidence(566, ["未取地点", *both[2:4]])
    evidence(567, ["26:22", *both[3:]])
    evidence(568, ["F411.1", "F412.2", "12 秒"], "M06")
    evidence(569, ["F411.1", "F413.1", "22 秒"], "M06")
    for n in (570, 574):
        evidence(n, ["最迟 25:18", "余 6 秒"], "K02")
        evidence(n + 1, ["原时限讲解暂停"], "K02")
    evidence(572, ["25:10", "25:12", "时龄 2000 毫秒"])
    evidence(573, ["有效首报", "25:12", "时龄停用"])
    evidence(576, ["25:10", "时龄停用"])
    evidence(577, ["25:40", "26:00"])
    evidence(578, ["四项登记缺件"])
    evidence(579, both)
    evidence(583, ["命令根 m1", "25:40"], "M07")
    evidence(584, ["F409.4"], "M06")
    evidence(587, [both[2], both[4]])
    for i, error in enumerate(("误标渡口", "误标门外", "只写东门", "换任务", "少一骑", "晚一毫秒", "换席", "换构建")):
        n = 581 if i == 0 else 584 + 6 * i
        assert evidence(n, ["25:40", "26:00"]) == "R4 原件" + error + " 隔离原件"
        evidence(n + 1, ["25:40"])
        approved = 585 if not i else n + 2
        assert read("trial", approved, "AC045", "M04")["actual"] is True
        evidence(approved + 1, ["25:40"])
        evidence(588 if not i else approved + 2, both)
    evidence(632, both)
    evidence(633, ["旧引文已停用", "F413.1"], "M06")
    evidence(634, ["F411.1", "四骑于 26:22 抵达东门内侧。"], "M06")
    assert read("trial", 635, "AC045", "M04")["actual"] == ["E08.arrive", "true"]


def envelope(group, fixture=None):
    # 每例的替代回执绑定实际读口。S02 的拒绝对应查账，导出对应领取，共享对应打开。
    pairs = {
        "S01": [("send", "receive", "OK"), ("send", "lost", "UNAVAILABLE")],
        "S02": [("send", "receive", "OK"), ("ask", "found", "OK"), ("ask", "pending", "PENDING"),
                ("ask", "absent", "NOT_COMMITTED"), ("ask", "lost", "UNAVAILABLE"), ("undo", "removed", "OK")],
        "export": [("send", "receive", "PENDING"), ("pickup", "lost", "UNAVAILABLE")],
        "S03": [("send", "receive", "OK"), ("read", "found", "OK"), ("read", "lost", "UNAVAILABLE"),
                ("revoke", "blocked", "BLOCKED_FOR_READ"), ("poll", "partial", "PARTIAL")],
        "S04": [("send", "receive", "PENDING"), ("send", "lost", "UNAVAILABLE")],
        "history": [("send", "receive", "OK"), ("send", "missing", "TITLE"), ("send", "lost", "UNAVAILABLE"),
                    ("close", "base", "OK")],
        "resume": [("reportBack", "report", "OK"), ("reportBack", "expired", "UNAVAILABLE"),
                   ("exerciseBack", "ended", "TITLE"), ("exerciseBack", "lost", "UNAVAILABLE")],
    }
    # 本表限定随附向量。响应正文只验该题声明的字段，替代拒件不带附加项。
    fields = {
        "S01": {"receive": "snapshot scope items next"},
        "S02": {"receive": "receipt folder revision savedAt", "found": "receipt folder revision savedAt",
                "removed": "receipt folder revision linked"},
        "export": {"receive": "receipt"},
        "S03": {"receive": "receipt link generation", "found": "snapshot scope prompt",
                "blocked": "receipt pending", "partial": "blocked completed failed reason checkedAt retries"},
        "S04": {"receive": "receipt scope status"},
        "history": {"receive": "snapshot scope panel row entry build focus label slotKey slotRevision path detail expand",
                    "missing": "snapshot scope focus", "base": "snapshot scope page build term focus"},
        "resume": {"report": "snapshot scope panel row entry build slotKey slotRevision chapter sentence label focus expand",
                   "ended": "snapshot scope focus status"},
    }

    def numbers(value):
        if type(value) is list:
            for child in value:
                numbers(child)
        elif type(value) is dict:
            for name, child in value.items():
                if name in {"epoch", "revision", "slotRevision", "chapter", "generation", "page_size"}:
                    assert type(child) is int and child > 0, name
                if name in {"side", "pending", "retries", "at_ms", "value"}:
                    assert type(child) is int and child >= 0, name
                if name in {"linked", "expand", "blocked"}:
                    assert type(child) is bool, name
                numbers(child)

    sample = s[group] if fixture is None else fixture
    for record in sample.values():
        numbers(record)
    for origin, result, state in pairs[group]:
        request, reply = sample[origin], sample[result]
        key, epoch = request["request"], request["epoch"]
        assert type(key) is str and key.strip() and type(epoch) is int and epoch > 0
        assert canon([reply["request"], reply["epoch"], reply["state"]]) == canon([key, epoch, state])
        assert set(reply) == {"request", "epoch", "state", *fields[group].get(result, "").split()}


def rejected_receipts():
    # 不变更登记向量。错请求、同值异型及拒绝后夹带一行均应验出。
    for group in ("S01", "S02", "S03", "S04", "export", "history", "resume"):
        envelope(group)
        for answer in (("expired", "lost") if group == "resume" else ("lost",)):
            old = s[group][answer]
            for change in ({"request": "u0"}, {"epoch": float(old["epoch"])}, {"row": "report"}):
                sample = deepcopy(s[group])
                sample[answer].update(change)
                try:
                    envelope(group, sample)
                except AssertionError:
                    continue
                raise AssertionError((group, answer, change))
        envelope(group)


def back_receipts():
    old, new = s["history"], s["resume"]
    for obj, action, source_page, dest, view, frame, key, epoch in (
            (old, "send", "K01", "S02", "read-k3", "frame-2", "u12", 15),
            (old, "close", "S02", "W01", "my-list-4-view", "frame-1", "u13", 16),
            (new, "reportBack", "M06", "S02", "read-f303", "frame-3", "u14", 17),
            (new, "exerciseBack", "K04", "S02", "review-x06", "frame-4", "u15", 18)):
        assert canon(obj[action]) == canon({"from": source_page, "to": dest, "viewKey": view,
                "action": "close" if action == "close" else "back", "returnKey": frame,
                "request": key, "epoch": epoch})
    personal = old["receive"]
    assert [personal["snapshot"], personal["scope"]] == ["my-list-4", "本人续读"]
    base = old["base"]
    assert [base["snapshot"], base["scope"], base["page"]] == ["query-8", "已获准资料检索", "W01"]
    item = new["report"]
    assert [item["snapshot"], item["scope"], item["panel"]] == ["my-list-6", "本人续读", "我的学院"]
    assert item["expand"] is True and item["label"] == "续读报告"
    place = ("report", "my-r1", 1, "Report/R1@1", "G1", 3, "F303", "svContinue/report")
    live = tuple(item[k] for k in ("row", "slotKey", "slotRevision", "entry", "build", "chapter", "sentence", "focus"))
    other = ("knowledge", personal["slotKey"], personal["slotRevision"], personal["entry"])
    restore = runpy.run_path(str(N / "13A-state.py"))["personal"]
    assert restore(place, [other], [other, live], True) == ("RESTORE", place, {place, other})
    assert restore(place, [other], [live], True) == ("RESTORE", place, {place})
    assert restore(place, [other], [live], False) == (new["expired"]["state"], None, set())
    for changed in ([(*live[:2], True, *live[3:])], [(*live[:5], 2, *live[6:])], [live, live]):
        assert restore(place, [other], changed, True) == ("TITLE", "list", set())
    ended = new["ended"]
    assert ended == dict(request="u15", epoch=18, state="TITLE", snapshot="my-list-7",
                         scope="本人学习记录", focus="learning", status="本轮已结束")
    exercise = ("exercise", "X06-AB", 1, "continue")
    assert restore(exercise, [], [], True) == (ended["state"], ended["focus"], set())
    assert restore(exercise, [], [], False) == (new["lost"]["state"], None, set())

    def packet(reply, view, grant):
        return dict(slot="resume", epoch=reply["epoch"], request=reply["request"], condition=view,
                    target=reply["entry"], snapshot=reply["snapshot"], grant=grant)

    first = packet(personal, old["send"]["returnKey"], 3)
    second = packet(item, new["reportBack"]["returnKey"], 3)
    for order in ((first, second), (second, first)):
        assert [r for r in order if can_render(r, second, True)] == [second]
    assert not can_render(second, dict(second, grant=4), True)
    # 撤权通知独立生效，不交给旧页面的回复筛选。先展示再撤也要清空。
    for order in (("reply", "withdraw"), ("withdraw", "reply")):
        shown, live_grant = None, True
        for event in order:
            if event == "withdraw":
                shown, live_grant = None, False
            elif can_render(second, second, live_grant):
                shown = item
        assert shown is None and live_grant is False


def changing_view(read, width):
    # 分开原始标记和判读，尺寸取本步实测。保留次序，不拿别次已展开的结果补本次。
    start = [1440, 900] if width == 1440 else [390, 844]
    narrow, wide = [390, 844], [844, 390]
    raw = read("owner", 246, "AC101", "W01", view=narrow, kind="mark")["actual"]
    assert len(raw) == 12
    actions = {"knowledge": "继续读外路启动窗口", "report": "续读报告",
               "plan": "重开赛前计划", "branch": "重开渡口分支"}
    for i, (slot, name) in enumerate(actions.items()):
        for j, view in enumerate((start if i == 0 else narrow, wide, narrow)):
            index = i * 3 + j
            row = read("owner", 233 + index, "AC101", "W01", view=view)
            assert row["focus"] == ["BUTTON", "", "svContinue", name]
            assert canon(row["actual"]) == canon([slot, view, [slot, *([True] * 7), "17.5px", ""]])
            saved, size, geometry = raw[index]
            assert saved == slot and canon(size) == canon(view)
            top, bottom, *ink, first, last, height = geometry
            assert ink and 0 <= top < bottom <= view[1] and height >= last - first > 0
            assert all(top <= a < b <= bottom for a, b in ink)
            assert top <= first < last <= bottom
    end = read("owner", 245, "AC101", "W01", view=narrow)
    assert canon(end["actual"]) == canon(["#W01", "G2", "斥候", True]) and end["focus"][2] == "access"

    def panel(n, expected, view=start, route="M04"):
        row = read("common", n, "AC101", route, view=view)
        assert canon(row["actual"]) == canon(expected), (width, n)
        return row

    mode = "指针" if width == 390 else "键盘"
    active = ["BUTTON", "", "svContinue", "续读报告"]
    saved = ["knowledge", "report"]
    launch = panel(949, ["续读报告", ["knowledge"], "第八版短记"])
    assert f"report {mode}" in launch["label"]
    panel(950, ["#M06", ["F303", "6 秒"], 0], route="M06")
    restored = panel(952, [[1, "我的学院"], ["report", "svAt-report", "续读报告"],
                           True, True, True, saved, True, True, True, True, "", "#M04", "双汊渡口", True])
    assert restored["focus"] == active
    facts = ["report", "svAt-report", "双汊渡口 · 第 03 章", "续读报告", "17.5px",
             True, True, True, 4, True, True, True, True, True, "", False]
    mark = read("common", 955, "AC101", "M04", view=wide, kind="mark")
    check = panel(956, [wide, facts, True, saved, "#M04", [1, "我的学院"]], wide)
    assert mark["focus"] == check["focus"] == active
    assert all(f"report {mode} 844×390" in row["label"] for row in (mark, check))
    evidence = mark["actual"]
    assert canon(evidence["facts"]) == canon(facts) and canon(evidence["view"]) == canon(wide)
    assert "第 03 章 F303" in evidence["text"]
    left, top, right, bottom = evidence["port"]
    assert evidence["headline"] and all(left <= l < r <= right and top <= t < b <= bottom
                                         for l, t, r, b in evidence["headline"])
    l, t, r, b = evidence["button"]
    assert left <= l - 4 < r + 4 <= right and top <= t - 4 < b + 4 <= bottom
    panel(1052, True, [320, 180])
    assert panel(1053, ["#M04", "双汊渡口", "E06.d", 1, ""])["focus"][2] == "access"
    for n, view in enumerate(([320, 180], [960, 220], start), 1055):
        assert panel(n, [0, 0, True, True, ""], view)["focus"][1] == "svLearning"
    panel(1058, [[], [], []])
    assert panel(1059, [0, "", 0])["focus"] == ["H1", "", None, "当前内容不可用"]

    # 顺序复用同一面板。回到原底页、练习终态和整层撤权是三个不同结果。
    for page, size, first, stop in (("W01", "大字", 570, 777), ("M04", "大字", 780, 987),
                                    ("W01", "常规", 990, 1196), ("M04", "常规", 1199, 1405)):
        def step(n, expected, ac="AC101", view=narrow, target=page):
            row = read("shell", n, ac, target, view=view)
            assert f"C9 {page} {size}" in row["label"]
            assert canon(row["actual"]) == canon(expected), (n, row["actual"])
            return row

        opened = []
        base = ["#W01", "G2", "斥候", True] if page == "W01" else ["#M04", "E08.start", "W", "a11", 1, "post"]
        n = first
        for slot, dest, terms in (("knowledge", "K01", 2), ("report", "M06", 2),
                                  ("plan", "B01", 4), ("branch", "B01", 1), ("exercise", "K04", 2)):
            view = start if n == first else narrow
            assert slot in step(n, [sorted(opened), "本次仅临时输入"], view=view)["label"]
            step(n + 1, ["#" + dest, *([True] * terms), False, 0], view=view, target=dest)
            opened.append(slot)
            if slot == "exercise":
                step(n + 2, [0, 1, False], target=dest)
                step(n + 3, True, target=dest)
                n += 2
            step(n + 2, base, "AC002", view)
            step(n + 3, True, view=view)
            step(n + 12, [sorted(opened), ""])
            step(n + 13, ["#" + dest, False, 0], target=dest)
            step(n + 16, [sorted(opened), ""])
            if slot == "report" and size == "大字":
                step(n + 35, True, "AC105", [156, 240])
                n += 1
            n += 38
        step(stop - 11, ["#K04", True, 0], view=[320, 190], target="K04")
        step(stop - 8, [sorted(opened), ""], view=[320, 190])
        step(stop - 7, ["svNote", "改选私注，焦点不能跳回", True], "AC105")
        step(stop - 6, ["#" + page, "access", True, ""])
        step(stop - 5, base, "AC002")
        step(stop - 4, ["", []])
        step(stop - 1, [["report"], ""], view=wide)
        denied = step(stop, [False, 0, 0, "当前内容不可用", False], "AC105", target="M04")
        assert denied["focus"] == ["H1", "", None, "当前内容不可用"]


if __name__ == "__main__":
    observations()
    rejected_receipts()
    ec_conflicts()
    match()
    study()
    duration_ms = rules()
    latest_ms = knowledge(duration_ms)
    lesson()
    plan(duration_ms, latest_ms)
    bookmark()
    common()
    print("13D1 api · 合成报文与双宽观察核对完成 · 未连接服务")
