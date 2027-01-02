"""009 r1 · 09D. Offline worked examples only. No service, model, or persistent state."""
import argparse
import json
from pathlib import Path


def check(ok, message):
    if not ok:
        raise AssertionError(message)


def verdict(conditions):
    return "no" if "no" in conditions else "unknown" if "unknown" in conditions else "yes"


def interval(deadline, travel, ready, inclusive):
    for lo, hi in (deadline, travel, ready):
        if type(lo) is not int or type(hi) is not int or not 0 <= lo <= hi:
            raise ValueError("INVALID_INTERVAL")
    lo, hi = deadline[0] - travel[1], deadline[1] - travel[0]
    low, high = lo - ready[1], hi - ready[0]
    if inclusive is not None and type(inclusive) is not bool:
        raise ValueError("INVALID_INTERVAL")
    # Unknown equality: require success under both rules, or failure under both.
    guard = 0 if inclusive is True else 1
    fail = 1 if inclusive is False else 0
    return dict(bound_ms=[lo, hi], slack_bounds_ms=[low, high],
                time="yes" if low >= guard else "no" if high < fail else "unknown")


def difference(later, earlier):
    return None if None in (later, earlier) else later - earlier


# Only these fields pass to the choice calculation. Outcome tracks stay outside.
PREFIX = ("cut_ms goal_ms deadline_ms inclusive delivered_ms valid receipt_in_prefix "
          "route_known_ms route_ready_ms guarantee_until_ms release_ms travel_ms "
          "legal team unlocked funded prerequisites guaranteed").split()


def visible(at, cut, order):
    return at is not None and (at < cut or (at == cut and order is True))


def before(p, refs):
    cut = p["cut_ms"]
    # goal_ms is a formation timestamp; an exact tie still needs order evidence.
    plan = visible(p["goal_ms"], cut, p.get("goal_in_prefix"))
    goal = p["goal_ms"] if plan else None
    deadline = p["deadline_ms"] if plan else None
    inclusive = p["inclusive"] if plan else None
    receipt = p["delivered_ms"]
    if not visible(receipt, cut, p["receipt_in_prefix"]) or p["valid"] is not True:
        receipt = None
    # route_known_ms already denotes an attested knowledge point in C1.
    route = visible(p.get("route_known_ms"), cut, p.get("route_in_prefix", True))
    travel = p["travel_ms"] if route else None
    horizon = p.get("guarantee_until_ms") if route else None
    release = p["release_ms"] if p["unlocked"] is not False else None
    checks = {}

    def add(key, value, *groups):
        # These are dependency addresses, not proof that the fragment exists.
        checks[key] = dict(state={True: "yes", False: "no", None: "unknown"}[value],
                           dependencies=[r for g in groups for r in refs[g]])

    add("goal", True if deadline is not None else None, "goal")
    add("signal", True if receipt is not None else None, "signal")
    add("release", True if release is not None else None, "release")
    add("team", p["team"], "goal", "release")
    add("unlocked", p["unlocked"], "release")
    for key in ("legal", "funded", "prerequisites"):
        add(key, p[key] if route else None, "route")

    required = [receipt, release, p["route_known_ms"] if route else None,
                p["route_ready_ms"] if route else None]
    if plan:
        required.append(goal)
    # Without a target only physical readiness can be reported, never deadline eligibility.
    ready = max(required) if None not in required else None
    latest = slack = time_ok = certain_end = possible_end = None
    if deadline is not None:
        # An independent lower bound may suffice, even with an unknown receipt or duration.
        lower = max(t for t in required if t is not None)
        if lower + (travel or 0) > deadline - int(inclusive is False):
            time_ok = False
        if travel is not None:
            raw = deadline - travel
            certain_end = raw - int(inclusive is not True)
            possible_end = raw - int(inclusive is False)
            latest = possible_end if inclusive is not None else None
            if ready is not None:
                slack = raw - ready
                time_ok = True if ready <= certain_end else False if ready > possible_end else None
    guarantee = p["guaranteed"] if route else None
    if guarantee is True:
        if horizon is None or (ready is not None and travel is not None and ready + travel > horizon):
            guarantee = None
        elif certain_end is not None:
            certain_end = min(certain_end, horizon - travel)
    add("guaranteed", guarantee, "route")
    add("time", time_ok, "goal", "route", "release", "signal")
    eligibility = verdict([v["state"] for v in checks.values()])
    return dict(cut_ms=cut, received_ms=receipt, deadline_ms=deadline,
                ready_ms=ready, latest_ms=latest, slack_ms=slack,
                slack_bounds_ms=None if slack is None else [slack, slack],
                window_closed_ms=[ready, certain_end] if eligibility == "yes" else None,
                possible_window_closed_ms=[ready, possible_end] if eligibility == "yes" else None,
                checks=checks, opportunity=eligibility)


def valid_span(span):
    return (type(span) is list and len(span) == 2
            and all(type(t) is int and t >= 0 for t in span) and span[0] <= span[1])


def after(frozen, x):
    order, accept, start, arrival, breach = (x[k + "_ms"] for k in
                                             ("ordered", "accepted", "started", "arrived", "breach"))
    events = [t for t in (order, accept, start, arrival) if t is not None]
    if events != sorted(events):
        raise ValueError("INVALID_SEQUENCE")
    response, outside, candidate = "na", None, None
    if frozen["opportunity"] == "yes":
        lo, hi = frozen["window_closed_ms"]
        possible = frozen["possible_window_closed_ms"]
        cover = x.get("coverage_closed_ms")
        scan = x.get("scan_closed_ms")
        full = (valid_span(cover) and cover[0] <= lo and cover[1] >= possible[1]
                and valid_span(scan) and scan == possible
                and x.get("scan_state") == "KNOWN" and x.get("scan_reason") == "EMPTY_COMPLETE")
        matched = start is not None and x["whole_start"] is True and x["start_route"] == x["route"]
        if matched and not lo <= start <= possible[1]:
            outside = start
        if full and matched and lo <= start <= possible[1]:
            # The scan and point purport to describe the same revision and predicate.
            # Preserve the disputed locator, suppress the observation and dependent lags.
            candidate = {"at_ms": start, "locator": x.get("start_locator", "E08/start")}
            start, response = None, "unknown"
        elif matched and lo <= start <= hi:
            response = "in_window"
        elif (not full or (matched and hi < start <= possible[1])
              or (start is not None and None in (x["whole_start"], x["start_route"]))):
            response = "unknown"
        else:
            response = "outside" if matched else "none"
    ready = frozen["ready_ms"]
    return dict(response=response, started_ms=start, outside_start_ms=outside,
                candidate_start=candidate, scan_conflict=candidate is not None,
                scan_closed_ms=x.get("scan_closed_ms"), scan_state=x.get("scan_state"),
                scan_reason=x.get("scan_reason"),
                arrived_ms=arrival, breach_ms=breach,
                arrival_delta_ms=difference(arrival, frozen["deadline_ms"]),
                breach_delta_ms=difference(arrival, breach),
                lag_ms=[difference(ready, frozen["received_ms"]), difference(order, ready),
                        difference(accept, order), difference(start, accept), difference(arrival, start)],
                window_counts=[int(response == "in_window"), int(response not in ("unknown", "na"))])


def parent_input(doc, name, diff):
    # The two offline parent snapshots are fully specified. Never infer one from the diff.
    base = doc["base"]
    allowed = {"FG-01/F1": ("base", "F1", "T1", "R1"),
               "FG-01/F1-no-plan": ("missing_plan", "F1-no-plan", None, "R1-no-plan")}
    if type(name) is not str or name not in allowed:
        raise ValueError("VERSION_CONFLICT")
    parent = doc.get("parents", {}).get(name)
    if not isinstance(parent, dict) or set(parent) != {"fixture","fact","tactic","report"} or tuple(parent.get(k) for k in
            ("fixture","fact","tactic","report")) != allowed[name]:
        raise ValueError("VERSION_CONFLICT")
    identity = ("game","build","fact","tactic","definition","report","task_root","question","side","units","route")
    if [base.get(k) for k in identity] != ["FG-01","G1","F1","T1","V1","R1",
            "FG-01/A/1","FG-01/A/1/S","A",["a9","a10","a11","a12"],"S"]:
        raise ValueError("VERSION_CONFLICT")
    if doc.get("schema") != "009.09D.r1" or doc.get("scope") != "synthetic-only" or any(
            base.get(k) is None for k in ("goal_ms","deadline_ms","inclusive")):
        raise ValueError("VERSION_CONFLICT")
    variants = [v for v in doc["cases"] if v["id"] == parent["fixture"]]
    assumed = parent["fixture"] == "missing_plan"
    mask = dict(goal_ms=None, deadline_ms=None, inclusive=None) if assumed else {}
    if len(variants) != 1 or "parent" in variants[0] or variants[0].get("diff") != mask:
        raise ValueError("VERSION_CONFLICT")
    if assumed:
        if set(diff) != {"deadline_ms", "inclusive"} or type(diff["inclusive"]) is not bool:
            raise ValueError("INVALID_DIFF")
    elif len(diff) != 1 or not set(diff) <= {"proposed_ms", "release_ms", "delivered_ms"}:
        raise ValueError("INVALID_DIFF")
    if any(type(t) is not int or t < 0 for k,t in diff.items() if k != "inclusive"):
        raise ValueError("INVALID_DIFF")
    return {**base, **mask, **{k:parent[k] for k in ("fact","tactic","report")}}, assumed


def calculate(doc, case):
    base, diff = doc["base"], case["diff"]
    scenario = "parent" in case
    if type(diff) is not dict or (not scenario and "proposed_ms" in diff):
        raise ValueError("INVALID_DIFF")
    assumed = False
    if scenario:
        base, assumed = parent_input(doc, case["parent"], diff)
    x = {**base, **diff}
    for k, v in x.items():
        if k.endswith("_ms") and v is not None and k not in ("coverage_closed_ms","scan_closed_ms"):
            if type(v) is not int or v < 0:
                raise ValueError("INVALID_TIME")
    for flag in ("inclusive","valid","receipt_in_prefix","goal_in_prefix","route_in_prefix","legal",
                 "team","unlocked","funded","prerequisites","guaranteed","whole_start"):
        if x.get(flag) is not None and type(x[flag]) is not bool:
            raise ValueError("INVALID_FLAG")
    seen, receipt = x["seen_ms"], x["delivered_ms"]
    if None not in (seen, receipt) and receipt < seen:
        raise ValueError("INVALID_SEQUENCE")
    p = {k:x.get(k) for k in PREFIX}
    for key in ("goal_in_prefix","route_in_prefix"):
        if key in x:
            p[key] = x[key]
    if receipt is None:
        p["valid"] = p["receipt_in_prefix"] = None
    if scenario and "delivered_ms" in diff:
        p["cut_ms"] = diff["delivered_ms"]
    refs = doc["refs"]
    if assumed:
        # Explicitly supplied now, never a historical E06.a.
        p["goal_ms"], p["goal_in_prefix"] = p["cut_ms"], True
        refs = dict(refs, goal=["simulation.diff.deadline_ms", "simulation.diff.inclusive"])
    if x.get("unlocked") is False:
        refs = dict(refs, release=["E06.c@lock"])
    frozen = before(p, refs)
    result = dict(frozen, branch="simulation" if scenario else "observed",
                  projected_ms=None, projected_delta_ms=None)
    if assumed:
        result["goal_source"] = "user_assumption"
    if not scenario:
        result.update(after(frozen, x), parent=None, diff={})
    else:
        if None in (frozen["ready_ms"],frozen["deadline_ms"],p["travel_ms"]):
            raise ValueError("PREFIX_UNAVAILABLE")
        proposed = x.get("proposed_ms", frozen["ready_ms"])
        if proposed < frozen["ready_ms"]:
            raise ValueError("INVALID_PROPOSAL")
        projected = proposed + p["travel_ms"]
        response = "na"
        if frozen["opportunity"] == "yes":
            response = "in_window" if proposed <= frozen["window_closed_ms"][1] else (
                "outside" if proposed > frozen["possible_window_closed_ms"][1] else "unknown")
        result.update(parent=case["parent"], diff=diff, response=response,
                      gaps=["post_deadline_passage"] if p["guarantee_until_ms"] is None
                           or projected > p["guarantee_until_ms"] else [],
                      projected_ms=projected, projected_delta_ms=difference(projected, frozen["deadline_ms"]),
                      started_ms=None, outside_start_ms=None, arrived_ms=None, breach_ms=None,
                      arrival_delta_ms=None, breach_delta_ms=None, window_counts=None)
    ref = {k: x[k] for k in ("game","build","fact","tactic","definition","report",
                               "task_root","question","side","units","route")}
    return dict(result, ref=ref, fixture=case["id"])


def intersect(x, y):
    return max(0, min(x[1], y[1]) - max(x[0], y[0]))


def compare(actual, expected, label):
    for k, v in expected.items():
        check(k in actual and type(actual[k]) is type(v) and actual[k] == v,
              f"{label}.{k} expected {v!r}, got {actual.get(k)!r}")


def solve(doc, case):
    try:
        result = calculate(doc, case)
    except ValueError as exc:
        result = {"error": str(exc)}
    compare(result, case["expected"], case["id"])
    return result


def opponent_and_cost(doc):
    a, b = doc["base"], doc["opponent"]
    check(b["side"] != a["side"] and not set(b["units"]) & set(b["separate_escort"]), "shared members")
    check(b["known_opponent_deadline_ms"] is None, "B knowledge")
    block, siege = b["block_span_ms"], b["pressure_span_ms"]
    actual = dict(overlap_ms=intersect(block, siege), lead_ms=siege[0]-block[0],
                  diverted=len(set(b["units"])))
    compare(actual, b["expected"], "B")
    first = max(a["release_ms"], a["delivered_ms"], a["route_ready_ms"], a["route_known_ms"], a["goal_ms"])
    loss = (a["started_ms"] - first) * len(set(a["units"]))
    check(loss == 112000 and a["blocked_ms"] == block[0], "A duty")
    check((first+a["travel_ms"], first+a["near_ms"], a["confirmed_ms"]+a["travel_ms"],
           a["started_ms"]+a["near_ms"]) == (1554000,1530000,1578000,1558000), "A alternatives")
    print("B", actual, "A guard difference (rider ms)", loss)
    for example in doc["intercepts"]:
        # Independent exercises. The relevant bound is passage at F, not pressure at G.
        lo, hi = example["pass_bound_ms"]
        tied = example.get("control_first")
        target = example["target_blocked"]
        if hi < block[0] or lo >= block[1] or target is False or (hi == block[0] and tied is False):
            state = "no"
        elif (lo > block[0] or (lo == block[0] and tied is True)) and hi < block[1] and target is True:
            state = "yes"
        else:
            state = "unknown"
        check(state == example["expected"], example["id"])
    print("B passage and target evidence:", len(doc["intercepts"]), "exercises OK")


def teaching():
    # G and the assistance example have their own clocks. Convert original seconds to ms for arithmetic.
    wood = 140-30
    check([wood, wood-80, wood-60, wood-80-60] == [110,30,50,-30], "G wood")
    for deadline, duration, start, slack in ((117,6+9,100,2),(133,4,128,1),(133,4,130,-1)):
        v = interval([deadline*1000]*2,[duration*1000]*2,[start*1000]*2,True)
        check(v["slack_bounds_ms"] == [slack*1000]*2, "G slack")
    check([intersect([108000,117000],[a,119000]) for a in (110000,117000)] == [7000,0], "G cover")
    check(intersect([117000,130000],[118000,126000]) == 8000, "G observed stop")
    sent, receipt, commit, arrive = (100000,103000,108000,120000)
    for known in (receipt, None):
        times = [difference(known,sent),difference(commit,known),difference(arrive,commit)]
        check(times == ([3000,5000,12000] if known else [None,None,12000]), "assistance")
    check(intersect([115000,133000],[120000,140000]) == 13000 and 20-8 == 12, "joint")
    print("G and assistance: wood, deadlines, cover, post-effect, missing receipt OK")


def access_exercise(doc, cases):
    # Synthetic authorization generations. Old handles never carry rights into a new generation.
    handles = ("history", "citation", "export", "cache", "answer")
    def read(channel, token, generation):
        # D-g1 includes export, D-g2 no rights, D-g3 review alone.
        allowed = {1:handles, 2:(), 3:tuple(k for k in handles if k!="export")}
        if token != generation or channel not in allowed[generation]:
            return {"status":403, "data":None}
        return {"status":200, "data":calculate(doc, cases["base"])}
    for channel in handles:
        first = read(channel, 1, 1)
        check(first["status"] == 200, "initial read")
        for token, gen in [(1,2),(2,2),(1,3)]:
            check(read(channel, token, gen) == {"status":403,"data":None}, "stale handle")
        expected = {"status":403,"data":None} if channel == "export" else first
        check(read(channel, 3, 3) == expected, "limited regrant")
    changed = calculate(doc, cases["missing_delivery"])
    check(changed["opportunity"] == "unknown" and changed["breach_delta_ms"] == 12000, "withdrawal")
    check(calculate(doc, cases["base"])["opportunity"] == "yes", "verified evidence restored")
    print("synthetic read, revoke, deny old token, regrant and recompute:", len(handles), "channels")


def main():
    doc = json.loads(Path(__file__).with_name("09D-vectors.json").read_text(encoding="utf-8"))
    cases = {v["id"]:v for v in doc["cases"]}
    check(len(cases) == len(doc["cases"]), "duplicate case")
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", choices=list(cases))
    args = parser.parse_args()
    if args.case:
        print(json.dumps(solve(doc, cases[args.case]), ensure_ascii=False, indent=2))
        return
    original = json.dumps(doc, sort_keys=True)
    for item in cases.values():
        result = solve(doc, item)
        print(item["id"], *(result.get(k) for k in
               ("opportunity", "response", "slack_ms", "arrival_delta_ms", "breach_delta_ms",
                "projected_delta_ms", "error")))
    for bounds in doc["intervals"]:
        compare(interval(**{k:v for k,v in bounds.items() if k!="expected"}), bounds["expected"], "interval")
    opponent_and_cost(doc)
    teaching()
    access_exercise(doc, cases)
    check(json.dumps(doc, sort_keys=True) == original, "observations changed")
    print(len(cases), "vectors,", len(doc["intervals"]), "intervals OK")


if __name__ == "__main__":
    main()
