"""008 r1 设计样例及同版材料的只读核对。Python 3 标准库，不启动网页或执行文档代码。"""

import argparse
from copy import deepcopy
import csv
from hashlib import sha256
from html.parser import HTMLParser
import io
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as ET

BASE = Path(__file__).resolve().parents[1]
REPO = BASE.parents[1]
FEATURE = "specs/008-browser-replay"
FINAL = {"reviews/" + x + ".md" for x in ("b5", "b6", "global", "takeover")}
TASKS = [f"T{i:03}" for i in range(1, 27)]
CODES = {"故事": {f"US{i}" for i in range(1, 6)},
         "需求": {f"FR-{i:03}" for i in range(1, 13)},
         "判据": {f"SC-{i:03}" for i in range(1, 6)}}
HISTORY = "F27 F28 V2 F29 F30 V4 F31 F32 F33 F34 F36 E6 F74 F75 L2 F76 F77 SUP-06".split()
EXTRA = {f"X{i:02}" for i in range(1, 10)}


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def equal(actual, expected, label):
    if actual != expected:
        raise ValueError(f"{label} 实得 {str(actual)[:180]}，预期 {str(expected)[:180]}")


def local(name, folder=BASE):
    p = (folder / name).resolve()
    check(not Path(name).is_absolute() and REPO in p.parents, f"越出仓库 {name}")
    return p


def read(name):
    return local(name).read_text(encoding="utf-8-sig")


def unique(pairs):
    d = dict(pairs)
    check(len(d) == len(pairs), "JSON 重键")
    return d


def load(name):
    return json.loads(read(name), object_pairs_hook=unique)


def index(rows, key="id"):
    d = {r[key]: r for r in rows}
    equal(len(d), len(rows), f"{key} 不唯一")
    return d


def sha(name):
    return sha256(local(name).read_bytes()).hexdigest()


def freeze(names, show=False):
    manifest = "".join(f"{sha(p)}  {p}\n" for p in sorted(names))
    if show:
        print(manifest, end="")
    return sha256(manifest.encode("utf-8")).hexdigest()


def package(flow, complete, manifest):
    prefix = FEATURE + "/"
    paths = flow["artifacts"]
    equal((len(paths), len(set(paths))), (51, 51), "flow-contract 清单")
    check(all(x.startswith(prefix) and local(x[len(prefix):]) == BASE / x[len(prefix):]
              for x in paths), "清单含非规范路径")
    names = {x[len(prefix):] for x in paths}
    task_lines = re.findall(r"^- \[[ xX]\] T\d+ (.*)$", read("tasks.md"), re.M)
    assigned = set(re.findall(r"[A-Za-z0-9/\-]+\.(?:md|json|csv|html|css|js|svg|py)", "\n".join(task_lines)))
    setup = {"G2.md", "quickstart.md", "contracts/README.md", "research.md", "checklists/requirements.md"}
    equal(names, assigned | setup, "交付件与任务、前置文件对应")
    check(FINAL <= names, "缺少四份终审材料路径")
    core = (names - FINAL) | {"spec.md", "plan.md", "flow-contract.json"}
    equal(len(core), 50, "冻结件数")
    check("tasks.md" not in core, "任务勾选不能影响冻结版本")
    missing = sorted(name for name in core if not local(name).is_file() or not read(name).strip())
    check(not missing, f"{50-len(missing)}/50，缺失或空白 {missing}")
    digest = freeze(core, manifest)
    print(f"008 r1 · 50 件 SHA-256  {digest}")
    return core | (FINAL if complete else set()), digest


def upstream():
    files = []
    for n, count in enumerate((6, 12, 19, 24), 1):
        record = read(f"reviews/b{n}.md")
        listed = next(s for s in record.splitlines() if s.startswith("本批文件为"))
        files.extend(re.findall(r"\x60([^\x60]+)\x60", listed))
        equal((len(files), len(set(files))), (count, count), f"批次 {n} 清单")
        check(freeze(files) in record, f"批次 {n} 的 {count} 件与评审摘要不符，须核对变更和重验记录")
    return "批次 1–4 累计 6、12、19、24 件摘要一致"


def tasks(flow, complete):
    equal(flow["speckit"], {"dir": FEATURE, "tasks": TASKS}, "Spec Kit 绑定")
    spec, plan, body = (read(x + ".md") for x in ("spec", "plan", "tasks"))
    rows = re.findall(r"^- \[([ xX])\] (T\d+) (.*)$", body, re.M)
    equal([r[1] for r in rows], TASKS, "任务号、顺序及唯一性")
    for name, pool in CODES.items():
        pattern = {"故事": r"^### (US\d+)\s", "需求": r"^- (FR-\d+)\s", "判据": r"^- (SC-\d+)\s"}[name]
        equal(sorted(re.findall(pattern, spec, re.M)), sorted(pool), "规格 " + name)
        found = set()
        for _, task, text in rows:
            ids = set(re.findall(r"US\d+|FR-\d+|SC-\d+", text))
            check(ids & pool and ids <= set.union(*CODES.values()), f"{task} {name} 引用")
            found.update(ids & pool)
        equal(found, pool, name + " 覆盖")
    equal((len(flow["stages"]), len(flow["checks"])), (6, 6), "SpecFlow 步骤及全局判据")
    for i, (s, c) in enumerate(zip(flow["stages"], flow["checks"]), 1):
        equal((c["id"], c["stage"], c["kind"]), (f"R{i}", i, "judgment"), "全局判据")
        check(f"Step {i}　{s['goal']}｜{s['method']}｜{s['standard']}　R{i}" in plan
              and f"R{i} · {c['standard']}" in spec, f"Step {i} 与 SpecFlow 契约不符")
    todo = [task for mark, task, _ in rows if mark == " "]
    check(not (complete and todo), f"尚未完成 {todo}")
    return f"5 故事、12 FR、5 SC、6 步骤、26 任务唯一，T 任务已勾 {26-len(todo)}/26"


def cursor(row):
    return row["at_ms"], row["prefix"]


def ferry(f):
    events = index(f["events"])
    tests = index(f["checks"])
    equal((len(events), set(tests)), (17, {f"F{i:02}" for i in range(1, 20)}
                                      | {f"S{i:02}" for i in range(1, 6)}), "FG-01 事件和核例")
    equal(f["map"]["coordinates"], "unavailable", "关系图无实测坐标")
    t = {k: v["at_ms"] for k, v in events.items()}
    route = events["route"]
    due = events["plan"]["due_ms"]
    travel = route["outer_u"] * 1000 / route["speed_u_s"] + route["prep_ms"]
    latest = due - travel
    first = max(t["receipt"], t["ready"])
    age = t["receipt"] - events["receipt"]["observed_ms"]
    metrics = dict(actual_ms=t["arrive"]-t["start"], late_goal_ms=t["arrive"]-due,
                   late_breach_ms=t["arrive"]-t["breach"])
    equal((travel, latest, latest-first, age, *metrics.values()),
          (42000, 1518000, 6000, 2000, 42000, 22000, 12000), "行程、最晚、余量、消息年龄及到场差")
    check(all(e["track"] in f["tracks"] for e in events.values()), "无来源轨")
    move = ["order", "accept", "start"]
    equal([cursor(events[k]) for k in move], [(1540000, i) for i in (1, 2, 3)], "同刻前缀")
    equal([events[k]["of"] for k in move[1:] + ["arrive"]], move, "行动引用")
    equal({events[k]["root"] for k in move + ["arrive"]}, {"m1"}, "行动根")
    expected_users = "U all U U U all all V U U U U all all U U U all all".split()
    equal([tests[f"F{i:02}"]["observer"] for i in range(1, 20)], expected_users, "观察者")

    def visible(key, prefix=None):
        case = tests[key]
        point = tuple(case["at"]) if "at" in case else (case["at_ms"], float("inf"))
        if prefix is not None:
            point = (point[0], prefix)
        return {k for k, e in events.items() if case["observer"] in e["audience"]
                and cursor(e) <= point and k not in case.get("remove", [])
                and e["track"] not in case.get("clock_unaligned", [])}

    def expect(key, **result):
        equal(tests[key]["expect"], result, key)

    u = visible("F01")
    hidden = tests["F01"]["expect"]["hidden"]
    equal(u, {"plan", "receipt", "ready", "route"}, "F01 授权")
    check(set(hidden) <= events.keys() - u and tests["F01"]["at"] == tests["F01"]["cutoff"], "F01 截止")
    expect("F01", age_ms=age, travel_ms=travel, latest_ms=latest, slack_ms=latest-first, hidden=hidden)
    check("block" in visible("F02") and visible("F03") == u, "阻断提前披露")
    expect("F02", blocked=events["block"]["short_blocked"])
    expect("F03", blocked="unknown", last_receipt="receipt", report_age_ms=tests["F03"]["at_ms"]-t["spot"])
    equal(visible("F04") - u, {"confirm"}, "U 只获收报")
    expect("F04", last_receipt="confirm", since_latest_ms=t["confirm"]-latest, global_start_disclosed=False)
    walk = [len(visible("F05", i).intersection(move)) for i in tests["F05"]["walk"]]
    equal(walk, [0, 1, 2, 3, 2, 1, 0], "逐组逆移")
    expect("F05", stages=["未下令 下令 受理 实启".split()[i] for i in walk], roots_at_start=1)
    check({"arrive", "plan", "breach", "start"} <= visible("F06"), "到场参照")
    expect("F06", **metrics)
    for key, unavailable in (("F07", "unknown"), ("F13", "unknown"), ("F17", "unavailable")):
        check("breach" not in visible(key) and {"arrive", "plan"} <= visible(key), key + " 失证")
        expect(key, late_goal_ms=metrics["late_goal_ms"], late_breach_ms=unavailable,
               **({"pressure_end": "unknown"} if key == "F07" else {}))
    equal(visible("F08"), {"split"}, "V 视角")
    expect("F08", visible=["split"], hidden=["plan"])
    c = tests["F09"]
    check(c["at"] > c["cutoff"] == list(cursor(events["accept"])), "教学截止")
    expect("F09", status="outside", retry=c["cutoff"], stage_after_retry="受理")
    seen, prefixes = set(), []
    for item in tests["F10"]["arrival_order"]:
        seen.add(item)
        prefixes.append(next((i for i, k in enumerate(move) if k not in seen), len(move)))
    equal(prefixes, [0, 1, 3, 3], "乱序重传")
    expect("F10", consecutive_prefixes=prefixes, roots=1)
    conflict = tests["F11"]["conflict"]
    check(events[conflict["copy"]]["route"] != conflict["route"], "未产生异文")
    expect("F11", root="conflict", last_clean_prefix=0)
    lo, hi = tests["F12"]["error_override"]["receipt"]
    check(lo <= tests["F12"]["cutoff"][0] < hi, "时误差未跨截止")
    expect("F12", receipt="withheld", slack_ms="unknown")
    check(tests["F14"]["return_with"]["facts"] != f["facts"], "未变版")
    expect("F14", status="revisionMismatch", old_selection="cleared")
    group = tests["F15"]["try_split_group"]
    equal({cursor(events[k]) for k in group}, {(1512000, 1)}, "无序组不可拆")
    expect("F15", prefixes=[0, 1], internal_order="unknown")
    equal(visible("F16").intersection(move), {"order", "start"}, "孤立实启")
    expect("F16", accepted="unknown", last_clean_prefix=1, start="isolatedRecord")
    equal(visible("F19") - visible("F18"), {"end"}, "认输不可推胜")
    expect("F18", winner="unknown", resign=events["resign"]["actor"])
    expect("F19", winner=events["end"]["winner"], duration_ms=t["end"])
    return metrics


def marsh(w, samples):
    frames, cov = w["frames"], w["coverage"]
    equal([a["at_ms"] for a in frames], [0, 1000, 2000, 3000, 5000, 6000], "SG-02 六帧")
    equal(cov["complete_half_open_ms"], [[0, 4000], [5000, 6000]], "完备区间")
    equal(cov["gap_half_open_ms"], [[4000, 5000]], "缺窗")
    equal(cov["independent_bases_ms"], [0, 5000], "独立恢复点")
    ev = index(w["events"])
    equal(len(ev), 16, "SG-02 变化数")
    states = {}
    dynamic = ("objects", "players", "views")

    def record(point, state, actor=None):
        audience = {"all"}
        for person, view in state["views"].items():
            lo, hi = w["map"]["sight"][view["sight"]]["visible_x"]
            visible = {k for k, o in state["objects"].items() if lo <= o["xy"][0] < hi}
            equal(set(view["visible"]), visible, f"{point} {person} 现见对象")
            check(not visible.intersection(view["last_seen"]), f"{point} 现见和末见重复")
            if actor in visible:
                audience.add(person)
        states[point] = deepcopy(state)
        return audience

    for frame in frames:
        if frame["at_ms"] in cov["independent_bases_ms"]:
            state = deepcopy({k: frame[k] for k in dynamic})
            record(cursor(frame), state)
        else:
            for event in sorted(ev.values(), key=cursor):
                p = cursor(event)
                if max(states) < p <= cursor(frame):
                    equal(p[1], max(states)[1] + 1 if max(states)[0] == p[0] else 1, f"{p} 断序")
                    for field, value in event["set"].items():
                        *keys, last = field.split(".")
                        target = state
                        for key in keys:
                            target = target[key]
                        check(last in target, f"{p} 无字段 {field}")
                        target[last] = deepcopy(value)
                    equal(set(event["audience"]), record(p, state, event["actor"]), f"{p} 主体可见性")
            equal(state, {k: frame[k] for k in dynamic}, f"{cursor(frame)} 重建帧")
    equal(len(states), 18, "基准与全部变化")
    equal([states[1750, i]["objects"]["7#1"]["heading_deg"] for i in (1, 2, 3)], [90, 90, 0], "转向时机")
    at = [(2100, 1), (2100, 2), (2100, 3), (2400, 1), (2650, 1)]
    wood = [states[p]["players"]["A"]["resources"]["wood"] for p in at]
    queue = [states[p]["objects"]["2#1"]["queue"] for p in at]
    equal(wood, [120, 90, 90, 90, 120], "木材")
    equal([(q[0]["state"], q[0]["progress_pct"]) if q else None for q in queue],
          [None, ("waiting", 0), ("active", 0), ("active", 50), None], "队列")
    check(all(not a["objects"]["2#1"]["queue"] for a in frames[2:4]), "跨秒反例")
    equal(w["signals"], [dict(observer="U", at_ms=1500, prefix=1, kind="lost", subject="7#1")], "失视")
    remembered = states[1500, 1]["views"]["U"]["last_seen"]["7#1"]
    old = states[1000, 1]["objects"]["7#1"]
    equal(remembered, dict(at_ms=1000, prefix=1, action={"kind": old["action"]["kind"]},
                           **{k: old[k] for k in ("owner", "kind", "xy", "heading_deg", "hp")}), "历史投影")
    check("7#1" not in states[5000, 0]["objects"] and "7#2" in states[5000, 0]["views"]["U"]["visible"],
          "独立恢复后代次错误")
    results = [
        (1000, dict(visible="7#1", xy=old["xy"])),
        (1500, dict(hidden="7#1", remembered_ms=remembered["at_ms"], follow="stopped")),
        (cov["gap_half_open_ms"][0][0], dict(status="gap", live_objects="unknown")),
        (5000, dict(visible="7#2", xy=states[5000, 0]["objects"]["7#2"]["xy"],
                    follow="off", old_end_ms=w["reuse"]["end_ms"])),
        (cov["terminal_ms"], dict(status="lastPoint", next="none"))]
    for i, (t, result) in enumerate(results, 1):
        k = f"S{i:02}"
        equal(samples[k], dict(id=k, observer="U", match=w["match"], at_ms=t, expect=result), k)
    cues = index(w["media"])
    for cue in cues.values():
        equal(set(cue["audience"]), set(ev[cue["event"]]["audience"]), cue["id"])
    for who, allowed in {"U": {"m-step", "m-built"}, "V": {"m-step", "m-turn", "m-stop"}}.items():
        equal({k for k, cue in cues.items() if who in cue["audience"]}, allowed, who + " 媒体")
    return states


def projected(value, original, label):
    if isinstance(value, dict):
        for k, v in value.items():
            projected(v, original[k], f"{label}.{k}")
    else:
        equal(value, original, label)


def sessions(c, g, f, w, metrics, states):
    out, pushes = {}, []
    for key, rows, source in (("f", c["fg"], f), ("u", c["frozen"], f),
                              ("s", c["sg"], w), ("r", g["ar"], f)):
        previous, n = {}, 0
        for row in rows:
            if "push" in row:
                reply = row["push"]
                pushes.append(reply)
                equal((reply["seq"], reply["base"], reply["subscription"]),
                      (len(pushes), previous["snapshot"], out[reply["request"]]["subscription"]), "推送次序")
            else:
                req, reply = row["in"], row["out"]
                n += 1
                tag = f"{key}{n:02}"
                equal((req["request"], reply["request"], reply["epoch"]), (tag, tag, req["epoch"]), tag)
                equal(reply["status"], {"u03": "outside", "s11": "gap", "s13": "closed"}.get(tag, "ok"), tag)
                base = req.get("entry", {}).get("resume", req)
                for field in ("viewKey", "snapshot", "offer"):
                    if field in base:
                        equal(base[field], previous[field], f"{tag} {field}")
                out[tag] = reply
            if "material" in reply:
                material = {k: source[k] for k in ("match", "facts", "build", "rules", "source", "revision")}
                equal(reply["material"], dict(material, map=source["map"]["id"]), "材料身份")
            if key == "s" and reply.get("scene", {}).get("objects"):
                state = states[cursor(reply)]
                scene = reply["scene"]
                equal(set(scene["objects"]), set(state["views"]["U"]["visible"]), "U 回执对象")
                projected(scene["objects"], state["objects"], "场景")
                projected(reply.get("players", {}), {"A": state["players"]["A"]}, "本方资源")
                # engine.md 的回执只展开所核字段。d8 未给末见，不得推成空集。
                if "last_seen" in scene or reply["snapshot"] in ("d7", "d11"):
                    equal(scene["last_seen"], state["views"]["U"]["last_seen"], "U 末见")
            previous = reply
        equal(n, {"f": 12, "u": 4, "s": 13, "r": 10}[key], key + " 请求数")
    equal(len(pushes), 2, "订阅通知")
    equal(pushes[0]["media"], [{"cue": "hammer", "caption": "工坊完工"}], "完工一次")
    for k in ("selection", "media"):
        equal(pushes[1][k], [], "失视清除 " + k)
    equal(pushes[1]["cameras"][0]["follow"], None, "失视停跟")
    equal(pushes[1]["cameras"][1], pushes[0]["cameras"][1], "副镜保持")
    equal(out["s11"]["scene"], {"status": "unknown"}, "缺窗")
    equal(cursor(out["s11"]["retry"]), cursor(out["s12"]), "恢复点")
    equal(out["s12"]["selection"], [], "新代无选区")
    equal(cursor(out["u03"]["retry"]), cursor(out["u04"]), "越界恢复")
    equal((out["u04"]["next"], out["u04"]["stage"]), (None, "accepted"), "截止前缀")
    for key in ("f09", "r05", "r10"):
        equal({x["name"]: x["value"] for x in out[key]["metrics"]},
              metrics if key == "f09" else {"late_goal_ms": metrics["late_goal_ms"]}, key + " 时差")
    for back, cams, sel in (("f11", "f03", "f04"), ("r07", "r03", "r04")):
        equal(out[back]["cameras"], out[cams]["cameras"], back + " 双镜")
        equal(out[back]["selection"], out[sel]["selection"], back + " 选区")
        check(out[back]["viewKey"] != out[sel]["viewKey"], back + " 沿用旧键")
        equal(out[back]["focusedMetric"]["value"], metrics["late_goal_ms"], back + " 证据")
    equal(out["f12"]["origin"], c["fg"][0]["in"]["entry"]["origin"], "M03 原页")
    for branch in c["branches"]:
        prior = out[branch["after"]]
        if "replay" in branch:
            projected(branch["replay"], pushes[0], "过期通知")
            check(pushes[0]["subscription"] in prior["stopped"], "过期通知仍有效")
        else:
            reply = branch["out"]
            equal(reply["request"], branch["in"]["request"], "分支关联")
            out[reply["request"]] = reply
    equal(len(c["branches"]), 8, "拒绝与恢复分支")
    for key in ("b02", "b07"):
        equal(set(out[key]), {"request", "epoch", "status"}, key + " 失权禁止泄露")
        equal(out[key]["status"], "unavailable", key)
    equal(dict(out["b05"], request="b06"), out["b06"], "旧代与猜号不可区分")
    equal(out["b05"]["disposition"], "keep", "局部拒绝")
    equal([out[k]["status"] for k in ("b01", "b03", "b04")],
          ["revisionMismatch", "unsupported", "stale"], "其他异常")
    return out


def plugins(g, f, out):
    catalog = index(g["catalog"])
    equal(sorted(s["kind"] for s in catalog.values()), sorted("space object timeline panel input control".split()),
          "六类扩展")
    events = index(f["events"])
    tickets = {}
    for row in g["samples"]:
        send, reply, plugin = row["send"], row["reply"], catalog[row["id"]]
        grant, ticket = set(row["grant"]), send["ticket"]
        check(ticket not in tickets and ticket == reply["ticket"], f"{ticket} 一次票")
        tickets[ticket] = row
        check(set(plugin["required"]) <= grant <= set(plugin["required"] + plugin["optional"]), ticket + " 授权")
        fields = {"ticket"} if plugin["kind"] in ("control", "input") else {"ticket", "at"}
        equal(set(send), grant | fields, ticket + " 最小输入")
        equal(set(reply), set(plugin["emit"]) | {"ticket"}, ticket + " 输出")
        anchor = out[row["after"]]
        if "at" in send:
            equal(tuple(send["at"]), cursor(anchor), ticket + " 时刻")
        if row["id"] == "route":
            source = out["r02"] if row["after"] == "r04" else anchor
            user = source["observer"] == "U"
            evidence = source["routeEvidence"]
            notice = "confirm" if user else "block"
            equal(evidence["notice"]["event"], notice, ticket + " 观察者")
            equal(tuple(send["notice"]["at"]), cursor(events[notice]), ticket + " 消息时刻")
            equal(send["notice"]["kind"], "received" if user else "continuousBlock", ticket + " 锚定")
            equal(reply["routeNotes"][-1]["style"], "report" if user else "blocked", ticket + " 图例")
            for note in reply["routeNotes"][:2]:
                distance = events["route"][note["path"] + "_u"]
                equal(note["ms"], distance * 1000 / events["route"]["speed_u_s"], ticket + " 路径时长")
            if user:
                text = json.dumps([send, reply, out["r09"], out["r10"]])
                check(not any(x in text for x in ("1534000", "1590000", "late_breach_ms", "continuousBlock")),
                      "U 暴露全图")
    equal(set(tickets), {"t" + s for s in "abcdefgh"}, "八次插件输入")
    equal({r["id"] for r in tickets.values()}, set(catalog), "插件覆盖")
    equal(tickets["td"]["send"]["selectedHP"]["value"], out["s03"]["scene"]["objects"]["7#1"]["hp"], "选中生命")
    equal(tickets["te"]["send"]["phase"]["stage"], out["f06"]["stage"], "阶段标记")
    equal(tickets["tf"]["send"]["goalDelta"]["value"], out["f11"]["focusedMetric"]["value"], "交接差")
    equal([r["ticket"] for r in g["lifecycle"] if "ticket" in r], ["ta", "tb", "tc"], "回程与切域重发")
    branches = index(g["branches"], "change")
    equal(len(branches), 9, "扩展拒绝")
    for x in ("unsupportedProtocol", "noTerms", "advance"):
        equal(branches[x]["sends"], 0, x)
    for x in ("lateReply", "wrongStyle"):
        equal((branches[x]["accept"], branches[x]["keep"]), (False, out["r09"]["snapshot"]), x)
    for x in ("selectOld", "selectGuessed", "authorityLost"):
        b = branches[x]
        result = out[b["check"]]
        equal(b["expect"], "keep " + result["snapshot"] if result.get("disposition") == "keep" else "clear domain", x)


def contracts():
    f, w, c, g = [load(f"contracts/{name}.json") for name in ("cases", "world", "session", "extensions")]
    equal((f["edition"], c["edition"], g["edition"]), ("008-r1/A", "008-r1/C", "008-r1/G"), "版次")
    metrics = ferry(f)
    states = marsh(w, index(f["checks"]))
    replies = sessions(c, g, f, w, metrics, states)
    plugins(g, f, replies)
    return ("两局 24 例，行程 42 秒、交接差 +22 秒、破口差 +12 秒、6 帧 16 变化、"
            "4 条会话、2 次推送、6 类扩展 8 次投影、8+9 异常分支的关键字段")


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.refs, self.files, self.opts = set(), set(), [], set()
        self.menu = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            check(a["id"] not in self.ids, f"HTML 重复 id {a['id']}")
            self.ids.add(a["id"])
        for prop in ("src", "href", "poster"):
            if prop in a:
                value = a[prop]
                if value.startswith("#"):
                    self.refs.add(value[1:])
                else:
                    self.files.append(value)
        if tag == "select":
            self.menu = a.get("id")
        if tag == "option":
            self.opts.add((self.menu, a["value"]))


def prototype():
    page = Page()
    page.feed(read("prototype/index.html"))
    page.close()
    equal(page.files, ["style.css", "scene.js", "app.js"], "离线资源与脚本顺序")
    equal(page.refs - page.ids, set(), "HTML 失效锚点")
    equal({val for name, val in page.opts if name == "mode"},
          set("pro immersive data tactical ai teaching".split()), "六布局")
    app, scene, css = [read("prototype/" + fn) for fn in ("app.js", "scene.js", "style.css")]
    check(not re.search(r"\b(fetch|XMLHttpRequest|WebSocket|EventSource|importScripts)\s*\(", app + scene),
          "静态脚本含外部读取入口，需复核")
    check(not re.search(r"@import|url\(\s*['\"]?(?:https?:)?//", css, re.I), "CSS 外部资源")
    for name in ("cases", "world"):
        start = re.search(r"^const " + name + r"\s*=\s*", app, re.M)
        check(start, f"缺内嵌 {name}")
        embedded, _ = json.JSONDecoder(object_pairs_hook=unique).raw_decode(app, start.end())
        equal(embedded, load(f"contracts/{name}.json"), "原型内嵌 " + name)
    terrain = load("contracts/world.json")["map"]
    expected = {(x, y): terrain["rows"][y][x] + terrain["height_tiles"][y][x]
                for y in range(8) for x in range(12)}
    svg = ET.fromstring(read("prototype/field.svg"))
    cells = [e.attrib for e in svg.iter() if "data-x" in e.attrib]
    equal(len(cells), 96, "地格数")
    equal({(int(c["data-x"]), int(c["data-y"])): c["data-terrain"] + c["data-h"] for c in cells},
          expected, "地表与高程")
    equal(re.findall(r"\x60([.r=~]\d)<", scene), list(expected.values()), "场景刷格行序")
    return "原型两份内嵌样例逐字段相同，SVG 与场景 96 格、HTML 本地引用及六布局选项"


def browser():
    report = read("proof/browser.md")
    files = {"prototype/" + p for p in ("index.html", "field.svg", "style.css", "scene.js", "app.js")}
    files.add("proof/walk.js")
    hashes = re.findall(r"^\|\s*\x60([^\x60]+)\x60\s*\|\s*\x60([0-9a-f]{64})\x60\s*\|", report, re.M)
    for name in sorted(files):
        values = [v for path, v in hashes if path == name]
        check(values, f"{name} 尚无浏览器记录摘要")
        equal(values[-1], sha(name), f"{name} 与浏览器记录末次摘要不符")
    ids = re.findall(r"""start\(['"](W\d+)['"]\)""", read("proof/walk.js"))
    equal(sorted(ids), [f"W{i:02}" for i in range(1, 11)], "走查编号")
    check(all(x in report for x in ids), "浏览器记录缺走查编号")
    return f"浏览器记录绑定原型 5 件与走查脚本，{len(ids)} 个走查编号有索引，未运行浏览器"


def table(text):
    return [[v.strip() for v in line[1:-1].split("|")]
            for line in text.splitlines() if line.startswith("|") and line.endswith("|")]


def history():
    h = read("history.md")
    questions = [r[0] for r in table(h.split("### 事实范围")[0])[2:]]
    equal((len(questions), len(set(questions))), (5, 5), "用户问题")
    original = read("../../docs/product/REPLAY-DESIGN.md")
    pattern = r"^\d\d "
    branches = [r[0] for r in table(h) if re.match(pattern, r[0])]
    equal(branches, [r[0] for r in table(original) if re.match(pattern, r[0])], "历史分支原名")
    equal([s[:2] for s in branches], [f"{i:02}" for i in range(1, 17)], "十六分支")
    old = read("../../docs/delivery/v2.0.md").split('id="acceptance"')[1].split('id="budget"')[0]
    equal(re.findall(r"</a>(\S+)\s*\|", old), HISTORY, "历史验收编号")
    equal([r[0] for r in table(h) if r[0] in HISTORY], HISTORY, "十八项历史核验")
    return {"用户": set(questions), "分支": {x[:2] for x in branches}, "历史": set(HISTORY)}


def delivery():
    tests = set(HISTORY) | EXTRA
    text = read("tests.md")
    cards = [r for r in table(text) if r[0] in tests]
    equal(sorted(r[0] for r in cards), sorted(tests), "验例编号唯一且齐备")
    check(all(len(r) >= 3 and all(r) for r in cards), "正反条件缺项")
    check("## 另期实测计划" in text, "另期实测计划未列出")
    rows = table(read("handoff.md"))
    for letter, n in (("D", 8), ("E", 18)):
        selected = [r for r in rows if re.fullmatch(letter + r"\d+", r[0])]
        equal([r[0] for r in selected], [f"{letter}{i:02}" for i in range(1, n+1)], "开发及对照清单")
        for r in selected:
            check(all(r), f"{r[0]} 空栏")
            if letter == "E":
                equal(r[-1], "未验", r[0] + " 真实引擎状态")
                check(set(r[-2].split("、")) <= tests, r[0] + " 验例归属")
    return "18 项历史及 9 项扩展验例、8 项开发任务、18 项真实引擎对照仍未验"


def csv_rows(path):
    return list(csv.DictReader(io.StringIO(read(path)), strict=True))


def trace(groups):
    rows = csv_rows("trace.csv")
    equal(len(rows), 39, "追溯行数")
    expected = {(cat, name) for cat, names in groups.items() for name in names}
    equal({(r["类别"], r["条目"]) for r in rows}, expected, "用户、分支及历史覆盖")
    source = index(csv_rows("../../docs/capabilities/entity-map.csv"), "点编号")
    names = {r["主对象ID"]: r["主对象名称"] for r in source.values()}
    pools = {**CODES, "任务": set(TASKS), "验收": set(HISTORY) | EXTRA}
    bound = {k: set(re.findall(r"FR-\d+|SC-\d+", text))
             for k, text in re.findall(r"^- \[[ xX]\] (T\d+) (.*)$", read("tasks.md"), re.M)}
    seen = {k: set() for k in ("功能", "技术", "实体", "原树直连", "原主对象", "来源", "设计", *pools)}
    refs = {}
    origin = {("用户", r[0]): r[1] for r in table(read("history.md")) if r[0] in groups["用户"]}
    origin.update({("分支", r[0][:2]): r[0] for r in table(read("../../docs/product/REPLAY-DESIGN.md"))
                   if r[0][:2] in groups["分支"]})
    origin.update({("历史", r[0].split("</a>")[-1]): r[1] for r in table(read("../../docs/delivery/v2.0.md"))
                   if r[0].split("</a>")[-1] in HISTORY})
    for line, r in enumerate(rows, 2):
        tag = f"trace.csv:{line} {r['条目']} "
        check(None not in r and all(v and v.strip() for v in r.values()), tag + "列数不符或有空白")
        for k in ("功能差异", "技术差异", "实体差异", "原文", "边界"):
            check(r[k].strip() not in {"-", "—", "待补", "TODO"}, tag + k)
        parts = {k: v.split("|") for k, v in r.items()}
        equal(r["原文"], origin[r["类别"], r["条目"]], tag + "历史原文")
        for k, legal in pools.items():
            check(set(parts[k]) <= legal, tag + k + " 未知引用")
        check(set(parts["需求"] + parts["判据"]) <= set.union(*(bound[k] for k in parts["任务"])),
              tag + "任务未承接标出的 FR 或 SC")
        if r["类别"] == "历史":
            check(r["条目"] in parts["验收"], tag + "未回链同号验收")
        for k in ("来源", "设计"):
            for ref in parts[k]:
                name, marker, fragment = ref.partition("#")
                check(marker and fragment, tag + ref + " 缺定位")
                if name not in refs:
                    refs[name] = read(name)
                equal(refs[name].count(fragment), 1, tag + ref + " 唯一定位")
        for k in ("功能", "技术"):
            for item in parts[k]:
                check(item in source and source[item]["树"] == k, tag + k + " 错树或未知编号 " + item)
            equal(parts[k+"名称"], [source[item]["末项"] for item in parts[k]], tag + k + "名称")
        related = {(fn, other) for fn in parts["功能"] for other in source[fn]["对端编号"].split()}
        equal(set(parts["技术"]), {other for fn, other in related}, tag + "技术对端")
        equal(sorted(parts["原树直连"]), sorted(f"{a}→{b}" for a, b in related), tag + "直连映射")
        objects = {x: source[x]["主对象ID"] for x in parts["功能"] + parts["技术"]}
        equal(sorted(parts["原主对象"]), sorted(f"{a}→{b}" for a, b in objects.items()), tag + "主对象映射")
        equal(set(parts["实体"]), set(objects.values()), tag + "实体编号")
        equal(parts["实体名称"], [names[x] for x in parts["实体"]], tag + "实体名称")
        for k, accum in seen.items():
            equal(len(parts[k]), len(set(parts[k])), tag + k + " 重复")
            accum.update(parts[k])
    for k, legal in pools.items():
        equal(seen[k], legal, "追溯 " + k + " 覆盖")
    return "39 行来源、设计定位与三树关系，去重 " + "、".join(f"{k} {len(v)}" for k, v in seen.items())


def links(names, complete):
    pending, broken, count = set(), [], 0
    for name in sorted(names):
        if not name.endswith(".md") or not local(name).is_file():
            continue
        body = re.sub(r"^~~~.*?^~~~|^\x60{3}.*?^\x60{3}", "", read(name), flags=re.S | re.M)
        for ref in re.findall(r"\[[^\]\n]*\]\(([^)\n]*)\)", body):
            url = urlsplit(ref.strip().strip("<>"))
            if url.scheme or url.netloc:
                continue
            p = local(unquote(url.path), local(name).parent) if url.path else local(name)
            if not complete and p in {BASE / x for x in FINAL}:
                pending.add(p.name)
                continue
            if not p.is_file() or (url.fragment and not re.search(
                    r"""\b(?:id|name)=["']""" + re.escape(unquote(url.fragment)) + r"""["']""",
                    p.read_text(encoding="utf-8"))):
                broken.append((name, ref))
            count += 1
    check(not broken, f"失效相对链接或显式锚 {broken}")
    return f"Markdown 本地行内链接 {count}" + (f"，完整模式另核 {sorted(pending)}" if pending else "")


def receipts(digest):
    check(digest, "未生成 50 件同版摘要，无法关联评审")
    for name in sorted(FINAL):
        hashes = re.findall(r"(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])", read(name))
        check(hashes and hashes[-1] == digest, f"{name} 末次完整摘要与本包不符")
    return "4 份后续回执的末次摘要相符，意见与独立性另核"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--complete", action="store_true", help="加核 4 份评审摘要及 26 项勾选")
    parser.add_argument("--manifest", action="store_true", help="另列 50 件各自的摘要和路径")
    args = parser.parse_args()
    failed = []

    def run(name, fn, *params):
        try:
            value = fn(*params)
        except (OSError, ValueError, LookupError, StopIteration, ArithmeticError, AttributeError,
                TypeError, csv.Error, ET.ParseError) as error:
            print(f"[未通过] {name} · {error or type(error).__name__}")
            failed.append(name)
            return None
        if isinstance(value, str):
            print(f"[已核] {value}")
        return value

    flow = run("清单", load, "flow-contract.json")
    if flow is None:
        return 1
    names, digest = run("交接包", package, flow, args.complete, args.manifest) or (None, None)
    run("前四批", upstream)
    run("任务", tasks, flow, args.complete)
    run("契约", contracts)
    groups = run("历史", history)
    if groups:
        print("[已核] 用户五问、16 个历史分支、18 个历史编号")
        run("追溯", trace, groups)
    run("开发与验例", delivery)
    run("原型", prototype)
    run("浏览器记录", browser)
    if names:
        run("链接", links, names | {"tasks.md"}, args.complete)
    if args.complete:
        run("评审版本", receipts, digest)
    if digest:
        check_names = names - FINAL
        run("版本稳定性", lambda: equal(freeze(check_names), digest, "运行期间文件变动，请重核"))
    print("[人工另核] 三树差异与正反例质量、实际操作及泄露、六岗独立性与裁决、框架和用户签收。")
    print("[另期] 真实引擎、受控服务、跨端、性能及真人视听验证。")
    if failed:
        print("未通过或缺证 · " + "、".join(failed))
        return 1
    print("完整模式静态核对通过" if args.complete else "候选静态核对通过，未核终审回执与任务完成")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
