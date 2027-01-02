"""009 r1 教学件交叉复算。只读，所有反例均在内存中构造。"""

import csv
import json
from collections import defaultdict
from copy import deepcopy
from pathlib import Path


HERE = Path(__file__).resolve().parent
VERSIONS = ("game", "build", "fact", "tactic", "definition", "report")
OUTCOMES = ("opportunity", "response", "latest_ms", "slack_ms",
            "arrival_delta_ms", "breach_delta_ms")


class Mismatch(ValueError):
    pass


def require(test, label):
    if not test:
        raise Mismatch(label)


def compare(source, expected, label):
    """合同允许供应方追加字段。缺键与显式未知、布尔与整数均不等价。"""
    for key, value in expected.items():
        require(key in source and type(source[key]) is type(value)
                and source[key] == value, f"{label}.{key}")


def load():
    data = {}
    for alias, name in (("bridge", "bridge"), ("slots", "09C-vectors"), ("D", "09D-vectors"),
                        ("E", "09E-v1"), ("F", "09F-input")):
        data[alias] = json.loads((HERE / (name + ".json")).read_text(encoding="utf-8"))
    for alias, name in (("sentences", "09F-sentences.csv"), ("claims", "09F-claims.csv"),
                        ("C", "09C-map.csv"), ("impact", "09EF-impact.csv")):
        with (HERE / name).open(encoding="utf-8-sig", newline="") as handle:
            data[alias] = list(csv.DictReader(handle))
    return data


def source_fields(bridge):
    # 独立从教学记录 E01、E06～09 恢复锚点，避免多份件一同抄错。
    compare(bridge, dict(scope="synthetic-only", branch="observed", clock="game-ms",
                         match="FG-01", build="G1", revisions=["F1", "T1", "V1", "R1"],
                         actor="A", members=["a9", "a10", "a11", "a12"],
                         task_root="FG-01/A/1", question="FG-01/A/1/S"), "bridge")
    prior = dict(deadline_ms=1560000, inclusive=True, seen_ms=1510000,
                 delivered_ms=1512000, release_ms=1512000, route="S", travel_ms=42000)
    after = dict(ordered_ms=1540000, accepted_ms=1540000, started_ms=1540000,
                 arrived_ms=1582000, breach_ms=1570000)
    compare(bridge["prior"], dict(prior, goal_ms=1488000, guaranteed=True), "prior")
    compare(bridge["after"], dict(after, blocked_ms=1534000, confirmed_ms=1536000,
                                  coverage_closed_ms=[1512000, 1540000]), "after")
    require(not (set(bridge["after"]) - {"evidence"}).intersection(bridge["prior"]),
            "prior.future")
    compare(bridge["scenario"], dict(parent="FG-01/F1", branch="simulation",
                                     diff={"proposed_ms": 1522000}), "scenario")
    ref = dict(zip(VERSIONS, [bridge["match"], bridge["build"], *bridge["revisions"]]))
    fields = dict(task_root=bridge["task_root"], question=bridge["question"], **prior, **after)
    return ref, fields


def evaluate(row, mode):
    # 只解本题保证通行、允许等时、整队、同任务根，实况轨有完整响应覆盖。
    deadline = row["deadline_ms"]
    last = None if deadline is None else deadline - row["travel_ms"]
    sent = row["delivered_ms"]
    start = row.get("proposed_ms", row["started_ms"])
    slack = None if sent is None or last is None else last - max(sent, row["release_ms"])
    opportunity = "unknown" if slack is None else "yes" if slack >= 0 else "no"
    response = "na"
    if opportunity == "yes":
        response = "in_window" if last - slack <= start <= last else "outside"
    result = dict(opportunity=opportunity, response=response, latest_ms=last,
                  slack_ms=slack, arrival_delta_ms=None, breach_delta_ms=None)
    if mode == "simulation":
        proposed = row.get("proposed_ms", max(sent, row["release_ms"]))
        result["projected_delta_ms"] = proposed - last
    else:
        if deadline is not None:
            result["arrival_delta_ms"] = row["arrived_ms"] - deadline
        result["breach_delta_ms"] = row["arrived_ms"] - row["breach_ms"]
    return result


def verify_anchors(data):
    # 消费端以章节单元联接候选读口。这里不宣称单元内全部键已实际取到。
    bindings = defaultdict(lambda: defaultdict(set))
    for row in data["C"]:
        for link in row["consumers_at_chapters_line"].split():
            unit, _ = link.split("@")
            bindings[unit][row["revision"]].add(row["key"])
    sentences = {row["id"]: row for row in data["sentences"]}
    require(len(sentences) == len(data["sentences"]), "F.duplicate")
    require({row["display_unit"] for row in sentences.values()} == set(bindings), "F.display")
    for row in [*sentences.values(), *data["claims"]]:
        require(row["unit"] in bindings, "F.producer")
    for anchor, unit, display in (("F215", "01b", "02a"), ("F313", "01b", "03d"),
                                  ("F611", "07c", "06b")):
        compare(sentences[anchor], dict(unit=unit, display_unit=display), anchor)
    for unit, by_version in bindings.items():
        require(set(by_version) == {"r7", "r8"}, "C.towers." + unit)
    for key, vector in data["E"]["vectors"].items():
        anchor = vector["request"].get("anchor")
        if anchor and vector["response"]["status"] == 200:
            require(anchor in sentences, key + ".anchor")
        payload = vector["response"]["data"] or {}
        for ref in payload.get("refs", []):
            require(ref.split("@")[0] in data["F"]["atoms"], key + ".refs")
    vectors = data["E"]["vectors"]
    trace = vectors["TRACE"]
    origin = sentences[trace["request"]["anchor"]]
    result = trace["response"]["data"]
    compare(result, dict(subject=data["bridge"]["actor"], root=data["bridge"]["task_root"]),
            "TRACE")
    values = {}
    for row in result["rows"]:
        key = row["key"]
        atom = data["F"]["case_sources"][key]
        require(atom in origin["atoms"].split() and atom == row["source"], "TRACE.source")
        compare(row, dict(value=data["F"]["case"][key], error_ms=0), "TRACE." + key)
        values[key] = row["value"]
    compare(result, dict(value_ms=values["arrived_ms"] - values["deadline_ms"]), "TRACE")
    dependency = sentences[vectors["BASE"]["request"]["anchor"]]["atoms"].split()
    require({"E06.a", "E06.b", "E06.c", "E06.d"} <= set(dependency), "F.prefix")
    for unit, rule in (
        ("04a", {"r7": {"vision.receipts", "event.order"}, "r8": {"decision.aware_ms"}}),
        ("04c", {"r7": {"space.travel_bound"}, "r8": {"decision.latest", "decision.slack_ms"}}),
        ("04e", {"r7": {"action.order_ms", "action.accept_ms", "action.start_ms"},
                 "r8": {"decision.execution"}}),
        ("06b", {"r7": {"opportunity.windows"}, "r8": {"decision.test", "decision.recheck"}}),
    ):
        for version, keys in rule.items():
            require(keys <= bindings[unit][version], "C." + unit + "." + version)
    return sentences


def verify_clauses(data):
    # 交接、响应与复测分别复核，禁止以整句头代替被翻转的分句。
    indexed = {row["claim"]: set(row["support"].split()) for row in data["claims"]}
    for claim, refs in {
        "F402.1": {"E06.seen"}, "F402.2": {"E06.d"},
        "F404.3": {"E06.a", "E06.b"}, "F404.4": {"E06.a", "E06.b", "E06.c", "E06.d"},
        "F410.1": {"E06.d", "E08.start"}, "F410.2": {"E07.receipt", "E08.start"},
        "F411.1": {"E08.arrive"}, "F413.1": {"E06.a", "E08.arrive"},
        "F409.1": {"E08.query"}, "F409.2": {"E08.order"}, "F409.3": {"E08.accept"},
        "F409.4": {"E08.start"},
        "F409.5": {"E08.order", "E08.accept", "E08.start", "E08.sequence"},
        "F509.1": {"E06.d", "E08.start"}, "F509.2": {"E07.receipt", "E08.start"}
    }.items():
        require(indexed[claim] == refs, claim + ".support")
    for variant in ("WITHDRAW", "WITHDRAW_FULL", "NO_PLAN"):
        v = data["E"]["vectors"][variant]
        ticket = v["request"].get("ticket") or v["given"]["seed"]
        removed = set(data["E"]["fixture"]["tickets"][ticket]["locator"].split("+"))
        changed = {claim for claim, refs in indexed.items() if refs & removed}
        require("F411.1" not in changed and "F410.2" not in changed, variant + ".retained")
        require(("F404.3" in changed) == (variant == "NO_PLAN"), variant + ".bound")
        require(("F402.1" in changed) == (variant == "WITHDRAW_FULL"), variant + ".seen")
        require(("F410.1" in changed) == (variant != "NO_PLAN"), variant + ".lag")
        require("F404.4" in changed, variant + ".slack")


def verify_impact(data):
    """先按原始证据和读者文字列干预，再与作者的支持表对读。句级仅表示至少一处受影响。"""
    index = defaultdict(set)
    for row in data["claims"]:
        atoms = set(row["support"].split())
        require(row["claim"] not in index, "F.claim.duplicate")
        index[row["claim"]] = atoms
        index[row["sentence"]].update(atoms)
        if any(key.startswith("E11.") for key in atoms):
            producer = "07c" if row["sentence"] == "F611" else "01b"
            compare(row, dict(phase="reveal", unit=producer), row["claim"])
        if row["phase"] in ("prior_A", "prior_B"):
            seat = row["phase"][-1]
            require(all(data["F"]["atoms"][key]["scope"] in (seat, "public")
                        for key in atoms), row["claim"] + ".visibility")
    expected = data["impact"]
    require(len({r["atom"] for r in expected}) == len(expected)
            and {r["atom"] for r in expected} == set(data["F"]["atoms"]), "impact.atoms")
    visited = set()
    for row in expected:
        atom = row["atom"]
        for col, must in (("recheck", True), ("independent", False)):
            ids = row[col].split()
            require(ids and len(ids) == len(set(ids)), atom + ".ids")
            for key in ids:
                anchor = "F" + key
                require(anchor in index and (atom in index[anchor]) == must, atom + "." + anchor)
                if must:
                    visited.add(anchor.split(".")[0])
    require(visited == {row["id"] for row in data["sentences"]}, "impact.coverage")
    for row in data["sentences"]:
        require(index[row["id"]] == set(row["atoms"].split()), row["id"] + ".union")


def verify_updates(e, sentences, fields):
    dependents = defaultdict(set)
    for key, sentence in sentences.items():
        for ref in sentence["atoms"].split():
            dependents[ref].add(key)
    # 一句含多个可单独否定的分句时，这里只圈复核对象，不能据此删掉整句。
    needed = {"F107", "F305", "F402", "F404", "F410", "F509", "F516", "F601"}
    require(needed <= dependents["E06.d"], "F.withdraw.missing")
    require(not ({"F411", "F412", "F413"} & dependents["E06.d"]), "F.withdraw.excess")
    require("F413" in dependents["E06.a"] and not
            ({"F411", "F412"} & dependents["E06.a"]), "F.plan")
    for ref in ("E11.end", "E11.resign"):
        require(not ({"F404", "F408", "F419", "F420"} & dependents[ref]), "F.reveal")
    tickets = e["fixture"]["tickets"]
    vectors = e["vectors"]
    for key, ticket, locator in (("WITHDRAW", "w", None), ("WITHDRAW_FULL", "x", None),
                                 ("RESTORE", "r", "E06.d@r"), ("LATE_PROOF", "l", "E06.d@l")):
        step = vectors[key]
        require(step["request"]["ticket"] == ticket, key + ".ticket")
        reply = step["response"]
        result = reply["data"]
        before = step["request"]["ref"]
        after = reply["ref"]
        require(before["fact"] == tickets[ticket]["fact"] and before["fact"] != after["fact"]
                and before["report"] != after["report"] and after["tactic"] is None, key + ".ref")
        from_origin = fields if locator is None else dict(fields, delivered_ms=None)
        compare(result, evaluate({**from_origin, **tickets[ticket]["diff"]}, "observed"), key)
        refs = {r for r in result["refs"] if r.startswith("E06.d")}
        require(refs == ({locator} if locator else set()), key + ".revision")
        require({"E08.arrive", "E09.breach", "E06.a"} <= set(result["refs"]), key + ".retained")
        require(("scout_observation" in result["changed"]) == (ticket == "x"), key + ".scope")
    compare(tickets["x"], dict(diff={"delivered_ms": None, "seen_ms": None}), "E.x")
    for name in ("l", "r"):
        compare(tickets[name], dict(earliest_verified=True), "E." + name)


def verify_export(e, f, sentences):
    vectors = e["vectors"]
    for create, read in (("OPEN_EXPORT", "READ_EXPORT"), ("NEW_LINK", "READ_NEW")):
        link, view = vectors[create], vectors[read]
        request = link["request"]
        require(link["given"]["grant"] == view["given"]["grant"], read + ".grant")
        require(view["request"]["handle"] == link["response"]["data"]["handle"], read + ".handle")
        compare(view["response"], dict(status=200, ref=request["ref"]), read)
        result = view["response"]["data"]
        compare(result, dict(anchor=request["anchor"], mode="online_only",
                             arrived_ms=f["case"]["arrived_ms"], source=f["case_sources"]["arrived_ms"]),
                read)
        require(result["source"] in sentences[request["anchor"]]["atoms"].split(), read + ".line")
    old = vectors["OPEN_EXPORT"]["response"]["data"]["handle"]
    require(vectors["NEW_LINK"]["response"]["data"]["handle"] != old, "NEW_LINK.fresh")
    for name in ("DENY_EXPORT", "OLD_HANDLE", "OLD_AFTER_GRANT"):
        compare(vectors[name]["request"], dict(handle=old), name)
        compare(vectors[name]["response"], dict(status=403, data=None, ref=None), name)


def verify_control(e):
    """不按字典插入顺序解释请求。重发原键时先看当前授权和结果是否仍然有效。"""
    v = e["vectors"]
    for first, replay in (("BASE", "ECHO"), ("SUBMIT", "REPLAY_SUBMIT"),
                          ("WITHDRAW", "REPLAY_WITHDRAW"), ("RESTORE", "REPLAY_RESTORE"),
                          ("CANCEL", "CANCEL_ECHO"), ("ISSUE_LOCK", "REPLAY_ISSUE")):
        a, b = v[first], v[replay]
        compare(b["given"], {"as": a["given"]["as"], "grant": a["given"]["grant"],
                             "after": first}, replay)
        compare(b, dict(request=a["request"], response=a["response"]), replay)
    for first, last, invalidated in (("BASE", "WITHDRAW", "OLD_READ"),
                                    ("WITHDRAW", "RESTORE", "STALE_WRITE_ECHO"),
                                    ("ASK_PENDING", "CANCEL", "CANCELLED_READ")):
        compare(v[last]["given"], dict(after=first), last)
        compare(v[invalidated]["given"], dict(after=last), invalidated)
        compare(v[invalidated], dict(request=v[first]["request"]), invalidated)
        cause = "CANCELLED" if last == "CANCEL" else "SOURCE_RETIRED"
        compare(v[invalidated]["response"], dict(status=410, code=cause, data=None), invalidated)
    published = v["BLIND"]["response"]["data"]["challenge"]
    for name in ("ABSTAIN", "SUBMIT", "REVEAL"):
        compare(v[name]["request"], dict(challenge=published), name)
    require(v["BAD_CHALLENGE"]["request"]["challenge"] != published, "BAD_CHALLENGE.id")
    for name in ("BAD_CHALLENGE", "DENY_ISSUE", "WRONG_ISSUE", "ASK_B_DENIED",
                 "B_PREFIX_EFFECT", "CANCEL_DENIED"):
        compare(v[name]["response"], dict(status=403, data=None, ref=None), name)
    for name, cause in (("CANCEL_RACE", "ALREADY_COMMITTED"),
                        ("ISSUE_CONFLICT", "ISSUE_CLOSED"), ("WRONG_TICKET", "TICKET_MISMATCH")):
        compare(v[name]["response"], dict(status=409, code=cause, data=None), name)
    target = v["ASK_PENDING"]["request"]["request_key"]
    compare(v["CANCEL"]["request"], dict(target_key=target), "CANCEL")
    compare(v["CANCEL"]["response"]["data"], dict(state="cancelled", target_key=target,
            publication="blocked", accounting="reconcile"), "CANCEL")
    issue = v["DISPUTE"]["response"]["data"]["issue"]
    for status, name in (("ISSUE_PENDING", "DISPUTE"), ("ISSUE_VIEW", "ISSUE_LOCK"),
                         ("ISSUE_KEPT_VIEW", "ISSUE_KEEP")):
        compare(v[status]["request"], dict(issue=issue), status)
        compare(v[status]["given"], dict(after=name), status)
        src = v[name]["response"]
        compare(v[status]["response"], dict(data=src["data"], ref=src["ref"]), status)
        if name == "DISPUTE":
            continue
        compare(v[name]["given"], dict(after="DISPUTE"), name)
        ticket = "lock" if name == "ISSUE_LOCK" else "keep"
        compare(v[name]["request"], dict(ticket=ticket, issue=issue), name)
        t = e["fixture"]["tickets"][ticket]
        compare(t, dict(verified=True, issue=issue, fact="F1", side="A", units=e["fixture"]["base"]["units"],
                        diff={"unlocked": ticket == "keep"}, span_closed_ms=[1512000, 1518000],
                        known_ms=1512000, tie="before_decision"), name)
        compare(src["data"], dict(issue=issue, basis=t["locator"], issue_rev=2,
                state="revised" if ticket == "lock" else "upheld"), name)
    compare(v["ISSUE_KEEP"]["response"]["data"], dict(opportunity="yes", response="outside",
            changed=[], watermark=1), "ISSUE_KEEP")


def verify_revisions(data, cases):
    """从换防题独立算新反例。数值只限本例，无通行保证时不能套用。"""
    e = data["E"]
    v = e["vectors"]
    seeds = e["fixture"]["seeds"]
    base = data["D"]["base"]
    compare(base, dict(goal_ms=1488000, route_known_ms=1512000, guarantee_until_ms=1560000,
                       scan_closed_ms=[1512000, 1518000], scan_state="KNOWN",
                       scan_reason="EMPTY_COMPLETE"), "D.new")
    compare(data["F"]["case"], dict(goal_ms=base["goal_ms"], route_known_ms=base["route_known_ms"],
                                    route_ready_ms=base["route_ready_ms"]),
            "F.new")
    real = dict(arrival_delta_ms=base["arrived_ms"] - base["deadline_ms"],
                breach_delta_ms=base["arrived_ms"] - base["breach_ms"])
    last = base["deadline_ms"] - base["travel_ms"]
    ready = max(base["delivered_ms"], base["route_known_ms"], base["route_ready_ms"], base["release_ms"])
    def result(key, name, diff, **expected):
        compare(cases[name], dict(diff=diff), "D." + name)
        compare(cases[name]["expected"], expected, "D." + name)
        compare(v[key]["response"]["data"], expected, "E." + key)
    scan = data["slots"]["search"]
    compare(data["F"]["basis"]["E08.scan"], dict(closed_ms=scan["closed_ms"]), "F.scan")
    require(scan["complete"] and not scan["unresolved"]
            and set(scan["scanned"]) == set(scan["shards"]) == {"E08"}, "C5.proof")
    unique = {(r["id"], r["ms"]) for r in scan["records"]}
    require(unique == {("E08/start", base["started_ms"])}
            and not any(ready <= ms <= last for _, ms in unique), "C5.hits")
    compare(scan["proofs"]["E08/start"], dict(kind="effective_start", at_ms=base["started_ms"],
            route="S", units=base["units"], task_root=base["task_root"], whole_start=True), "C5.record")
    result("BASE", "base", {}, response="outside", window_counts=[0, 1])
    for i, variant in enumerate(("gap", "unscanned", "interrupted", "ambiguous"), 1):
        key = "SCAN_" + variant.upper()
        diff = dict(scan_state="INCOMPLETE" if i == 3 else "UNKNOWN", scan_reason=variant.upper())
        if i == 1:
            diff["coverage_closed_ms"] = [ready, last - 1]
        compare(seeds[variant], dict(diff=diff), key)
        compare(v[key]["request"], dict(ref=seeds[variant]["ref"]), key)
        require(data["slots"]["scan_outcomes"]["C5." + str(i)] == ["unknown", [0, 0], 1540000],
                key + ".source")
        result(key, variant, diff, opportunity="yes", response="unknown", window_counts=[0, 0],
               scan_state=diff["scan_state"], scan_reason=diff["scan_reason"],
               started_ms=base["started_ms"], outside_start_ms=base["started_ms"], **real)
        reply = v[key]["response"]["data"]
        require("E08.scan@" + variant in reply["refs"] and "E08.scan" not in reply["refs"]
                and "window_scan" in reply["gaps"], key + ".evidence")
    late = 1522000
    for name, key, seed, diff, limit in (
            ("late_plan", "LATE_GOAL", "goal", dict(goal_ms=late, cut_ms=late + 1000), last),
            ("unknown_endpoint_late", "MISSING_ENDPOINT", "endpoint",
             dict(inclusive=None, release_ms=late), None)):
        compare(seeds[seed], dict(diff=diff), seed)
        compare(v[key]["request"], dict(ref=seeds[seed]["ref"],
                cut_ms=diff.get("cut_ms", base["cut_ms"])), key)
        result(key, name, diff, opportunity="no", response="na", window_counts=[0, 0],
               latest_ms=limit, slack_ms=last - late, **real)
    result("ISSUE_LOCK", "exclusive", {"unlocked": False}, opportunity="no", response="na",
           latest_ms=last, ready_ms=None, slack_ms=None, window_counts=[0, 0], **real)
    early = dict(delivered_ms=base["route_known_ms"] - 1000)
    compare(cases["early_signal"], dict(parent="FG-01/F1", diff=early,
            expected={"error": "PREFIX_UNAVAILABLE"}), "early_signal")
    compare(v["EARLY_SIGNAL"]["request"], dict(diff=early, cut_ms=early["delivered_ms"]), "EARLY")
    compare(v["EARLY_SIGNAL"]["response"], dict(status=422, code="PREFIX_UNAVAILABLE",
            data=None, ref=None), "EARLY")
    parent = "FG-01/F1-no-plan"
    diff = dict(deadline_ms=1560000, inclusive=True)
    hypothetical = v["SIM_DEADLINE"]
    compare(hypothetical["given"], dict(after="NO_PLAN"), "SIM_DEADLINE")
    compare(hypothetical["request"], dict(parent=parent, diff=diff,
            ref=v["NO_PLAN"]["response"]["ref"]), "SIM_DEADLINE")
    compare(cases["sim_deadline"], dict(parent=parent), "sim_deadline")
    projected = ready + base["travel_ms"]
    result("SIM_DEADLINE", "sim_deadline", diff, branch="simulation", goal_source="user_assumption",
           opportunity="yes", response="in_window", ready_ms=ready, latest_ms=last,
           slack_ms=last - ready, projected_ms=projected, projected_delta_ms=projected - diff["deadline_ms"],
           arrival_delta_ms=None, breach_delta_ms=None, window_counts=None)
    compare(hypothetical["response"]["data"], dict(parent=parent, diff=diff,
            window_closed_ms=[ready, last], possible_window_closed_ms=[ready, last],
            refs=["E06.b", "E06.c", "E06.d"], arrived_ms=None, breach_ms=None), "SIM_DEADLINE")
    for name in ("BAD_DEADLINE", "OVERWRITE_PLAN"):
        compare(v[name]["response"], dict(status=422, data=None), name)


def verify_opponent(data):
    # 交叉复核同一事后作用窗。B 未知 A 期限，且另有护卫 h。
    b = data["D"]["opponent"]
    basis = data["F"]["basis"]
    compare(b, dict(side="B", known_opponent_deadline_ms=None, units=["b4", "b5", "b6"],
                    separate_escort=["h"], block_span_ms=basis["E07.block"],
                    pressure_span_ms=basis["E09.attack"]), "B")
    block, pressure = b["block_span_ms"], b["pressure_span_ms"]
    common = max(0, min(block[1], pressure[1]) - max(block[0], pressure[0]))
    compare(b["expected"], dict(overlap_ms=common, lead_ms=pressure[0] - block[0],
                                diverted=len(set(b["units"]))), "B.expected")
    registry = data["E"]["fixture"]["registry"]
    compare(registry, dict(blocked_ms=block[0], confirmed_ms=basis["E07.receipt"],
                           coverage_closed_ms=basis["E08.query"]["closed"],
                           earlier_order_hits=basis["E08.query"]["earlier_recall_orders"]),
            "E.registry")
    vectors = data["E"]["vectors"]
    prefix = vectors["ASK_B"]
    compare(prefix["request"], dict(anchor="F419", phase="prefix", side="B",
                                    question=b["question"], cut_ms=b["cut_ms"]), "ASK_B")
    options = prefix["response"]["data"]
    compare(options, dict(side="B", task_root=b["task_root"], units=b["units"],
                          separate_escort=b["separate_escort"], cut_ms=b["cut_ms"],
                          saw_reserve_ms=b["saw_reserve_ms"], decision="conditional",
                          refs=["E07.scout", "E07.free"]), "B.options")
    require({r["action"] for r in options["options"]} == {"escort", "crossing"}
            and {"passage_time", "escort_need", "opponent_deadline"} <= set(options["gaps"])
            and not ({"deadline_ms", "observed_route", "overlap_ms", "block_span_ms"}
                     & set(options)), "B.prefix")
    effect = vectors["ASK_B_EFFECT"]
    compare(effect["request"], dict(side="B", phase="process", anchor="F422",
                                     question=b["question"]), "B.effect")
    compare(effect["response"]["data"], dict(overlap_ms=common, lead_ms=pressure[0] - block[0],
            target="a9–a12", observed_route="S", interception="unproven"), "B.effect")
    # 即便正面重合，两队也可能在不同时间经过渡口。只推上界，不补造渡口坐标。
    near_arrival = data["F"]["case"]["release_ms"] + basis["E06.b"]["if_open_ms"]
    require(near_arrival == 1530000 < block[0] and common == 20000, "B.passage")


def verify_cost(data):
    # 改前置并假定准备阶段仍在原岗，不能继续套用收报即走的警戒差。
    case, basis = data["F"]["case"], data["F"]["basis"]
    raw = case["started_ms"] - case["delivered_ms"]
    for delay, expected in ((basis["E06.b"]["extra_preparation_ms"], 112), (5000, 92)):
        first = max(case["release_ms"], case["delivered_ms"], case["route_known_ms"],
                    case["route_ready_ms"]) + delay
        loss = (case["started_ms"] - first) * len(case["actors"])
        require(loss == expected * 1000 and raw == 28000, "cost.warning")
    measure = data["E"]["vectors"]["ASK_METRIC"]
    compare(measure["request"], dict(anchor="F503", cut_ms=900000, tie="before_tick"), "measure")
    parts = []
    for name in ("a3", "a4"):
        row = basis["E03." + name]
        parts.append(dict(subject=name, busy=row["busy"][1] - row["busy"][0],
                          eligible=row["coverage"][1] - row["coverage"][0]))
    top, bottom = (sum(part[k] for part in parts) for k in ("busy", "eligible"))
    compare(measure["response"]["data"], dict(parts=parts, interval="[)", unit="facility_ms",
            refs=["E03.a3", "E03.a4"], numerator=top, denominator=bottom, percent=80), "measure")
    require(top * 100 == bottom * 80 and bottom == 300000, "measure.ratio")
    # E03 的半开区间。逐设施交窗，不能将两座的总空闲放进人口受限段。
    lo, hi = basis["E03.pop"]
    require((lo, hi) == (844000, 874000), "measure.population")
    def split(pair):
        left, right = pair
        inside = max(0, min(hi, right) - max(lo, left))
        return inside, right - left - inside
    def portions(name):
        row = basis["E03." + name]
        return [split(row.get(key, (lo, lo))) for key in ("busy", "blocked", "idle")]
    require(portions("a3") == [(20000, 124000), (10000, 0), (0, 26000)]
            and portions("a4") == [(30000, 66000), (0, 0), (0, 24000)], "measure.portions")


def verify_march(data):
    """同队起止点不变。依次去掉连续性或改变中途经过的路线，核能回答的问题。"""
    slots = {r["id"]: r for r in data["slots"]["responses"]}
    move = slots["C2"]["cells"]["move"]
    verify_to = slots["C3"]
    arrival = verify_to["proofs"][verify_to["cells"]["arrival"][0]]
    start = slots["C2"]["cells"]["start"]
    compare(move, dict(units=arrival["units"], start_route="S", whole_start=True,
                       task_root=arrival["task_root"]), "march.start")
    elapsed = arrival["at_ms"] - start
    case = data["F"]["case"]
    require(elapsed == case["arrived_ms"] - case["started_ms"] == 42000, "march.elapsed")
    compare(data["F"]["atoms"]["E08.journey"], dict(line=89, scope="process"), "march.atom")
    basis = data["F"]["basis"]
    compare(basis["E08.query"], dict(same_task_root=True), "march.root")
    compare(basis["E08.start"], dict(selected_route_at_start=move["start_route"]), "march.route")
    compare(basis["E08.journey"], dict(uninterrupted=True), "march.evidence")
    require(set(basis["E08.journey"]) == {"uninterrupted"}, "march.path")
    refs = {r["claim"]: set(r["support"].split()) for r in data["claims"]}
    endpoints = {"E08.start", "E08.arrive"}
    whole = endpoints | {"E08.query", "E08.journey"}
    require(refs["F414.1"] == endpoints and refs["F414.2"] == whole, "march.separation")
    require(refs["F414.3"] == whole | {"E06.b"}, "march.table")
    for fragment in ("F310.6", "F510.1", "F513.2"):
        require(whole | {"E06.b"} <= refs[fragment], "march." + fragment)
    # 仅为对照设定的路径证，不写入教学件。中途仍移动并不能排除改道。
    for continuous, matched, route_trace, expected in (
        (None, True, None, (None, None)), (False, True, None, (None, None)),
        (True, False, None, (None, None)), (True, True, None, (42000, None)),
        (True, True, ("S", "other"), (42000, False)),
        (True, True, ("S", "S"), (42000, True)),
    ):
        proof = endpoints | {"E06.b"}
        if matched:
            proof.add("E08.query")
        if continuous is True:
            proof.add("E08.journey")
        duration = elapsed if refs["F414.2"] <= proof else None
        via_s = None if duration is None or route_trace is None else set(route_trace) == {"S"}
        require((duration, via_s) == expected and refs["F414.1"] <= proof, "march.counter")
    # E 返回的各题各自核授权。启程路线、两端差、全程轨迹三者不互授。
    for key, vector in data["E"]["vectors"].items():
        result = vector["response"]["data"] or {}
        allowed = {s.split("@")[0] for s in result.get("refs", [])}
        require("E08.journey" not in allowed and not set(result).intersection(
            {"march_ms", "actual_travel_ms", "journey_ms", "continuous", "full_route"}),
            key + ".projection")
        if key in ("BASE", "WITHDRAW", "NO_PLAN", "RESTORE", "REVEAL"):
            require(endpoints <= allowed and not refs["F414.2"] <= allowed, key + ".endpoints")
        if key == "ASK_B_EFFECT":
            require("E08.start" in allowed and "E08.arrive" not in allowed
                    and result["observed_route"] == move["start_route"], "B.start_route")


def verify_slots(data, ref, fields):
    c = data["slots"]
    d = data["D"]["base"]
    compare(c["common"], dict(**ref, task_root=fields["task_root"], question=fields["question"],
                              side=d["side"], units=d["units"], route=fields["route"]), "C.common")
    outputs = {v["id"]: v for v in c["responses"]}
    one, two, three, four = (outputs["C" + n]["cells"] for n in "1234")
    compare(one["plan"], dict(arrive_by_ms=fields["deadline_ms"], inclusive=fields["inclusive"]),
            "C1.plan")
    compare(one["free"], dict(units=d["units"], release_ms=d["release_ms"]), "C1.free")
    compare(one, dict(seen=d["seen_ms"], route=[fields["travel_ms"]] * 2), "C1")
    compare(one["msg"][0], dict(delivered_ms=d["delivered_ms"], valid=True), "C1.msg")
    computed = evaluate(fields, "observed")
    compare(one, dict(bound=[computed["latest_ms"]] * 2, slack=[computed["slack_ms"]] * 2), "C1")
    compare(two, dict(order=fields["ordered_ms"], accept=fields["accepted_ms"],
                      start=fields["started_ms"]), "C2")
    compare(two["late"][0], dict(delivered_ms=d["confirmed_ms"]), "C2.late")
    arrival = outputs["C3"]["proofs"][three["arrival"][0]]
    compare(arrival, dict(kind="arrival", at_ms=fields["arrived_ms"], units=d["units"],
                          task_root=d["task_root"], target=one["plan"]["target"]), "C3.proof")
    b = data["D"]["opponent"]
    compare(three, dict(gate=fields["breach_ms"], block=[b["block_span_ms"]],
                        pressure=b["pressure_span_ms"]), "C3")
    compare(four, dict(b_goal=False, b_obs=b["saw_reserve_ms"]), "C4")
    compare(c["search"], dict(closed_ms=[fields["release_ms"], computed["latest_ms"]],
                              coverage_closed_ms=d["coverage_closed_ms"]), "C5")
    compare(data["E"]["vectors"]["WITHDRAW"]["response"]["data"],
            c["partial"]["expected"], "C.partial")


def verify_visible(e, fields):
    # 模型和盲答都只能获得前缀。比较数值依据，不把整份测试夹具当作发包。
    packet = e["model_example"]["packet"]
    card = e["vectors"]["BLIND"]["response"]["data"]["card"]
    compare(packet["head"], dict(observer="A", cut_ms=fields["delivered_ms"]), "model")
    compare(card, dict(cut_ms=fields["delivered_ms"], cues=packet["evidence"]), "blind")
    compare(card, dict(question="若交接优先，走哪条路，何时应出发，何时应改判？"), "blind")
    require(set(card) == {"seat", "cut_ms", "cues", "question"}, "blind.extra")
    # 白名单限定本件已核对的实见文字。单靠模型与题面二者相等无法防止一起删证。
    texts = {
        "a": "玩家一的西坡四骑需整队到东门交接。",
        "b": "南外路绕开渡口，至交接期限通畅。可直接启动，无新支付或前置。近路经渡口，须全程通畅。",
        "c": "玩家一的西坡四骑正在警戒，整队可调，替班未知。",
        "d": "玩家二的三骑向渡口移动，消息仍有效。",
    }
    allowed = {"a": ("deadline_ms", "inclusive"), "b": ("travel_ms", "near_ms"),
               "c": ("release_ms",), "d": ("delivered_ms",)}
    require([v["id"] for v in card["cues"]] == list(allowed), "blind.cues")
    for cue in card["cues"]:
        keys = allowed[cue["id"]]
        require(set(cue) == {"id", "text", *keys}, "blind.future")
        compare(cue, {key: fields[key] for key in keys}, "blind." + cue["id"])
        compare(cue, dict(text=texts[cue["id"]]), "blind." + cue["id"])
    compare(e["model_example"]["expected"], dict(actual_calls=0, semantic_complete=False),
            "model.receipt")


def check_reveal(data):
    """合成干预仅替换整条揭晓通道，不为真实玩家制造任何新事件。"""
    f = data["F"]
    source = f["case"]
    evidence = f["case_sources"]
    before = {"E06.a", "E06.b", "E06.c", "E06.d"}
    results = {}
    for revision, resigned, winner in (("F1", "A", "B"), ("test-reveal", "B", "A")):
        track = {**source, "E11.resign": resigned, "E11.end": winner}
        prefix = {key: track[key] for key, atom in evidence.items() if atom in before}
        require(set(prefix) == {"deadline_ms", "travel_ms", "inclusive", "delivered_ms",
                                "release_ms", "goal_ms", "route_known_ms", "route_ready_ms"}, "prefix")
        actual = evaluate(track, "observed")
        results[revision] = (prefix, actual)
    require(results["F1"] == results["test-reveal"], "outcome.reversal")
    affected = {row["sentence"] for row in data["claims"]
                if {"E11.resign", "E11.end"} & set(row["support"].split())}
    require(affected == {"F103", "F215", "F313", "F611"}, "outcome.review")
    return sorted(affected)


def verify(data):
    bridge, d, e, f = (data[name] for name in ("bridge", "D", "E", "F"))
    ref, fields = source_fields(bridge)
    common = dict(fields, **ref, side=bridge["actor"], units=bridge["members"])
    compare(d["base"], common, "D")
    compare(e["fixture"]["base"], d["base"], "E")
    compare(f["fixture"], dict(match=ref["game"], **{k: ref[k] for k in VERSIONS[1:]}), "F")
    compare(f["case"], dict(fields, seat=bridge["actor"], actors=bridge["members"]), "F")
    require(e["wire"] == "09E-v1", "E.wire")
    compare(e["fixture"]["tickets"]["w"], dict(diff={"delivered_ms": None}), "E.w")
    require("review" in e["fixture"]["grants"]["g1"]["editor"], "E.editor")
    sentences = verify_anchors(data)
    verify_clauses(data)
    verify_impact(data)
    verify_updates(e, sentences, fields)
    verify_export(e, f, sentences)
    verify_opponent(data)
    verify_cost(data)
    verify_slots(data, ref, fields)
    verify_march(data)
    verify_visible(e, d["base"])
    check_reveal(data)
    cases = {item["id"]: item for item in d["cases"]}
    require(len(cases) == len(d["cases"]), "D.duplicate")
    vectors = e["vectors"]
    paths = (
        ("base", "BASE", {}),
        ("proposed", "SIM_START", bridge["scenario"]["diff"]),
        ("release", "SIM_RELEASE", {"release_ms": 1522000}),
        ("late_signal", "SIM_SIGNAL", {"delivered_ms": 1522000}),
        ("missing_delivery", "WITHDRAW", {"delivered_ms": None}),
        ("missing_plan", "NO_PLAN", {"goal_ms": None, "deadline_ms": None, "inclusive": None}),
    )
    rows = []
    for case, key, diff in paths:
        mode = "simulation" if key.startswith("SIM_") else "observed"
        item, vector = cases[case], vectors[key]
        compare(item, {"diff": diff}, "D." + case)
        expected = evaluate({**fields, **diff}, mode)
        # D 的 late_signal 只断言事前资格与预计差。E 另核不混入实际差。
        checks = expected.copy()
        if case == "late_signal":
            for field in ("arrival_delta_ms", "breach_delta_ms"):
                if field not in item["expected"]:
                    checks.pop(field)
        compare(item["expected"], dict(branch=mode, **checks), "D." + case)
        reply = vector["response"]
        compare(reply["data"], dict(branch=mode, **expected), "E." + key)
        if mode == "simulation":
            cut = diff.get("delivered_ms", fields["delivered_ms"])
            for record in (vector["request"], reply["data"]):
                compare(record, dict(diff=diff, cut_ms=cut, parent=item["parent"]), "E." + key)
        rows.append((case, key, *(expected[k] for k in OUTCOMES),
                     expected.get("projected_delta_ms")))
    base = vectors["BASE"]
    for packet in (base["request"], base["response"]):
        compare(packet["ref"], ref, "BASE.ref")
    compare(base["request"], dict(question=fields["question"]), "BASE")
    for key in ("RESTORE", "REGRANT"):
        compare(vectors[key]["response"]["data"], evaluate(fields, "observed"), "E." + key)
    compare(vectors["DENY"]["response"], dict(status=403, data=None), "DENY")
    verify_control(e)
    verify_revisions(data, cases)
    return rows


def reject_mutations(data):
    ids = {row["claim"]: n for n, row in enumerate(data["claims"])}
    def drop(claim, atom):
        original = data["claims"][ids[claim]]["support"].split()
        original.remove(atom)
        return (("claims", ids[claim], "support"), " ".join(original), atom + "." + claim)
    def add(claim, atom):
        original = data["claims"][ids[claim]]["support"]
        require(atom not in original.split(), claim + ".fixture")
        return (("claims", ids[claim], "support"), original + " " + atom, atom + "." + claim)
    for keys, bad, expected in (
        (("bridge", "prior", "started_ms"), 1540000, "prior.future"),
        (("D", "base", "inclusive"), 1, "D.inclusive"),
        (("E", "fixture", "base", "fact"), "F2", "E.fact"),
        (("F", "case", "actors"), ["a5", "a6", "a7", "a8"], "F.actors"),
        (("F", "case", "release_ms"), 1512, "F.release_ms"),
        (("D", "opponent", "known_opponent_deadline_ms"), 1560000,
         "B.known_opponent_deadline_ms"),
        (("F", "basis", "E07.block"), [1536000,1590000], "B.block_span_ms"),
        (("slots", "search", "closed_ms"), [1512000, 1517999], "C5.closed_ms"),
        (("E", "vectors", "WITHDRAW", "response", "data", "opportunity"),
         "no", "WITHDRAW.opportunity"),
        (("E", "vectors", "SIM_START", "response", "data", "slack_ms"),
         -4000, "E.SIM_START.slack_ms"),
        (("E", "vectors", "BASE", "request", "anchor"), "unbound", "BASE.anchor"),
        (("E", "vectors", "SIM_SIGNAL", "request", "cut_ms"), 1512000, "E.SIM_SIGNAL.cut_ms"),
        (("E", "fixture", "tickets", "w", "diff", "seen_ms"), None, "E.w.diff"),
        (("E", "vectors", "RESTORE", "response", "data", "refs", 3),
         "E06.d", "RESTORE.revision"),
        (("E", "vectors", "TRACE", "response", "data", "rows", 0, "source"),
         "E08.start", "TRACE.source"),
        (("E", "vectors", "READ_NEW", "response", "data", "arrived_ms"),
         1564000, "READ_NEW.arrived_ms"),
        (("E", "vectors", "OLD_AFTER_GRANT", "response", "status"), 200, "OLD_AFTER_GRANT.status"),
        (("E", "model_example", "expected", "semantic_complete"), True, "model.receipt.semantic_complete"),
        (("E", "vectors", "DENY", "response", "data"), {"count": 1}, "DENY.data"),
        drop("F216.1", "E03.a3"), drop("F315.3", "E03.a4"), drop("F315.1", "E05.goal"),
        drop("F602.1", "E06.b"), drop("F516.2", "E08.scan"), drop("F518.1", "E08.scan"),
        drop("F414.2", "E08.journey"), drop("F414.3", "E08.journey"),
        drop("F310.6", "E08.journey"), drop("F510.1", "E08.journey"),
        drop("F513.2", "E08.journey"), drop("F611.2", "E08.journey"),
        drop("F612.2", "E08.journey"),
        add("F414.1", "E08.journey"), add("F612.3", "E08.journey"),
        drop("F504.3", "E03.pop"), add("F504.5", "E03.pop"),
        drop("F414.2", "E08.query"),
        (("F", "basis", "E08.start", "selected_route_at_start"), "F", "march.route.selected_route_at_start"),
        (("F", "basis", "E08.journey", "uninterrupted"), False, "march.evidence.uninterrupted"),
        (("F", "basis", "E08.journey", "full_route"), "S", "march.path"),
        (("E", "vectors", "ASK_B_EFFECT", "response", "data", "full_route"), "S", "ASK_B_EFFECT.projection"),
        (("E", "vectors", "NO_PLAN", "response", "data", "journey_ms"), 42000, "NO_PLAN.projection"),
        (("F", "basis", "E03.a3", "idle"), [844000, 870000], "measure.portions"),
        (("claims", ids["F313.1"], "unit"), "03d", "F313.1.unit"),
        (("claims", ids["F611.3"], "phase"), "process", "F611.3.phase"),
        (("claims", ids["F509.1"], "support"), "E08.start E06.d E07.receipt", "F509.1.support"),
        (("claims", ids["F409.2"], "support"), "E08.order E08.accept", "F409.2.support"),
        (("slots", "search", "scanned"), [], "C5.proof"),
        (("slots", "search", "records", 0, "ms"), 1518000, "C5.hits"),
        (("E", "fixture", "tickets", "l", "earliest_verified"), False, "E.l.earliest_verified"),
        (("E", "vectors", "BLIND", "response", "data", "card", "question"), "败局如何换防？", "blind.question"),
        (("E", "vectors", "ABSTAIN", "request", "challenge"), "not-issued", "ABSTAIN.challenge"),
        (("E", "vectors", "REPLAY_SUBMIT", "response", "status"), 409, "REPLAY_SUBMIT.response"),
        (("E", "vectors", "REPLAY_WITHDRAW", "response", "status"), 409, "REPLAY_WITHDRAW.response"),
        (("E", "vectors", "REPLAY_RESTORE", "response", "status"), 409, "REPLAY_RESTORE.response"),
        (("E", "vectors", "WITHDRAW", "given", "after"), None, "WITHDRAW.after"),
        (("E", "vectors", "ISSUE_VIEW", "request", "issue"), "i2", "ISSUE_VIEW.issue"),
        (("E", "vectors", "CANCEL", "response", "data", "publication"), "allowed", "CANCEL.publication"),
        (("E", "vectors", "ASK_B", "response", "data", "deadline_ms"), 1560000, "B.prefix"),
        (("E", "vectors", "ASK_B_EFFECT", "response", "data", "interception"), "proven", "B.effect.interception"),
        (("E", "vectors", "ASK_METRIC", "response", "data", "denominator"), 360000, "measure.denominator"),
        (("E", "vectors", "SIM_DEADLINE", "response", "data", "window_counts"), [1, 1], "E.SIM_DEADLINE.window_counts"),
        (("E", "vectors", "EARLY_SIGNAL", "response", "status"), 200, "EARLY.status"),
        (("E", "vectors", "SCAN_GAP", "response", "data", "response"), "outside", "E.SCAN_GAP.response"),
        (("E", "vectors", "SCAN_AMBIGUOUS", "response", "data", "outside_start_ms"), None, "E.SCAN_AMBIGUOUS.outside_start_ms"),
        (("E", "vectors", "LATE_GOAL", "response", "data", "slack_ms"), 6000, "E.LATE_GOAL.slack_ms"),
        (("E", "vectors", "MISSING_ENDPOINT", "response", "data", "latest_ms"), 1518000, "E.MISSING_ENDPOINT.latest_ms"),
        (("E", "model_example", "packet", "evidence", 2, "text"), "西坡四骑待命。", "blind.c.text"),
    ):
        modified = deepcopy(data)
        target = modified
        for key in keys[:-1]:
            target = target[key]
        target[keys[-1]] = bad
        if expected == "blind.c.text":
            modified["E"]["vectors"]["BLIND"]["response"]["data"]["card"]["cues"][2]["text"] = bad
        if expected == "CANCEL.publication":
            modified["E"]["vectors"]["CANCEL_ECHO"]["response"]["data"]["publication"] = bad
        try:
            verify(modified)
        except Mismatch as error:
            require(str(error) == expected, f"反例错因 {error} ≠ {expected}")
            yield expected
        else:
            raise Mismatch("未拒绝 " + expected)


if __name__ == "__main__":
    bundle = load()
    print("D E", *OUTCOMES, "projected_delta_ms")
    for line in verify(bundle):
        print(*line)
    print("替换揭晓通道后直接复核", *check_reveal(bundle))
    print("追加跨表复核", "C5.1～4", "late_plan", "unknown_endpoint_late",
          "exclusive", "early_signal", "sim_deadline")
    print("原子、需重核、独立保留", len(bundle["impact"]),
          *(sum(len(row[k].split()) for row in bundle["impact"])
            for k in ("recheck", "independent")))
    print("拒绝", *reject_mutations(bundle))
