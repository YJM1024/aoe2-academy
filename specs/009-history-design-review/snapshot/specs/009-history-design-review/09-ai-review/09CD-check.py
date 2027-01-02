"""009 r1. Rebuild the two FG-01 fixtures from C, then exercise D. Offline only."""
from collections import Counter
from copy import deepcopy
from itertools import product
import json
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
C = runpy.run_path(str(HERE / "09C-replay.py"))
D = runpy.run_path(str(HERE / "09D-replay.py"))


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def same(left, right, label):
    if json.dumps(left, sort_keys=True) != json.dumps(right, sort_keys=True):
        raise ValueError(f"{label}: {left!r} != {right!r}")


def scan_receipt(query, window, version, fact, shard):
    """Check the query, then recompute its state. A coverage span alone cannot certify an empty scan."""
    expected = dict(stage="after", view="A", prior="C1", unit="04e", producer="M4.03",
                    field="action.start_ms", predicate="effective whole-team return via S",
                    fact=fact, domain=("E08" if fact=="F1" else fact)+"/commands-and-movement",
                    closed_ms=window, same_tick="after_start", cut_ms=1540000,
                    indexRev=version, shards=[shard])
    same({k: query.get(k) for k in expected}, expected, "C5 scope")
    status = C["scan"](query)
    trace = dict(coverage_closed_ms=query["coverage_closed_ms"], scan_closed_ms=query["closed_ms"],
                 scan_state=status["cell"], scan_reason=status["reason"])
    return trace, status["hits"]


def rebuild(c, d):
    """FG-01 authorized example. Preserve uncertain scans without inventing negative evidence."""
    req = {i["id"]: i for i in c["requests"]}
    reply = {i["id"]: i for i in c["responses"]}
    for key in ("C1", "C4", "C2", "C3"):
        same(reply[key]["status"], "OK", key)
    same(c["scope"], d["scope"], "teaching scope")
    who = c["common"]
    same([who[k] for k in ("clock", "tick_ms", "error_ms", "branch", "source")],
         ["game-ms", 1, 0, "observed", d["source"]], "clock, branch, source")
    ids = "game build fact tactic definition report task_root question side units route".split()
    a = {k: who[k] for k in ids}
    q, r = req["C1"], reply["C1"]["cells"]
    same([q["stage"], q["view"], q["same_tick"]], ["prefix", "A", "after_receipt"], "A cut")
    same(sorted(r), sorted("plan route open cost free seen msg cue bound slack".split()), "A cells")
    plan, cost, free = r["plan"], r["cost"], r["free"]
    msg, = r["msg"]
    same([msg[k] for k in ("signal", "earliest_verified", "observed_side", "riders", "direction")],
         ["risk", True, "B", 3, "F"], "signal")
    same(r["cue"], [msg["delivered_ms"]]*2, "receipt check")
    same(free["units"], a["units"], "release members")
    same([r["open"], cost["includes_start"], cost["new_payment"], cost["new_step"], plan["team"]],
         [True, True, False, False, True], "route and plan")
    for slot, field in (("route","65.route_duration"), ("open","65.route_access")):
        row, = [binding for binding in q["slots"] if binding[0] == slot]
        same(row[2:], ["evidence", field, "E06.b"], "S-specific source")
    same(r["route"][0], r["route"][1], "exact duration")
    same([cost["via"], cost["target"], cost["near_via"], free["assignment"]],
         [["W","S","G"], "G/inside", ["W","F","G"], "guard"], "routes and assignment")
    same([free["from"], plan["target"], cost["near_condition"]],
         [cost["via"][0],cost["target"],"if passable throughout"], "origin, goal and near assumption")
    a.update(goal_ms=plan["formed_ms"], deadline_ms=plan["arrive_by_ms"], inclusive=plan["inclusive"],
             cut_ms=q["cut_ms"], receipt_in_prefix=q["same_tick"]=="after_receipt", seen_ms=r["seen"],
             delivered_ms=msg["delivered_ms"], valid=msg["valid"], route_ready_ms=cost["route_ready_ms"],
             release_ms=free["release_ms"], travel_ms=r["route"][0], near_ms=cost["near_ms"],
             legal=cost["legal"], team=free["units"]==a["units"], unlocked=free["unlocked"],
             funded=not cost["new_payment"], prerequisites=not cost["new_step"],
             route_known_ms=cost["route_known_ms"], guarantee_until_ms=cost["through_ms"],
             guaranteed=cost["through_deadline"])
    locked = D["before"]({k: a[k] for k in D["PREFIX"]}, d["refs"])
    same([locked["latest_ms"]]*2, r["bound"], "C1 upper bound")
    same(locked["slack_bounds_ms"], r["slack"], "C1 slack")
    bq, br = req["C4"], reply["C4"]["cells"]
    same([bq["stage"], bq["view"], bq["same_tick"]], ["prefix", "B", "before_dispatch"], "B cut")
    same(sorted(br), ["b_free", "b_goal", "b_obs"], "B cells")
    same([br["b_goal"], br["b_free"]["release_ms"]], [False, bq["cut_ms"]], "B knowledge")
    same([bq["replace"]["route"],br["b_free"]["escort_separate"]], ["F",True], "B route and escort")
    b = {k: bq["replace"][k] for k in ("task_root", "question", "units", "side")}
    b.update(saw_reserve_ms=br["b_obs"], cut_ms=bq["cut_ms"], known_opponent_deadline_ms=None)
    # Post-decision records have their own independent event times.
    x, y = reply["C2"]["cells"], reply["C3"]["cells"]
    for index, view, cut, order in (("C2","A",1540000,"after_start"),("C3","process",1590000,"after_window")):
        same([req[index][k] for k in ("stage","prior","view","cut_ms","same_tick")],
             ["after","C1",view,cut,order], "post-decision scope")
    link, = y["arrival"]
    arrival = reply["C3"]["proofs"][link]
    move, dispatch = x["move"], y["b_post"]
    for event, actor in ((move,a), (arrival,a), (dispatch,b)):
        same([event["task_root"], event["units"]], [actor["task_root"], actor["units"]], "post identity")
    same([arrival["kind"], arrival["target"], arrival["locator"]],
         ["arrival", plan["target"], "E08/arrival"], "arrival proof")
    same(dispatch["side"], b["side"], "B dispatch")
    trace, hits = scan_receipt(c["search"], locked["window_closed_ms"],
                               who["watermark"], who["fact"], "E08")
    same(hits, [], "new in-window event conflicts with original E08")
    a.update(blocked_ms=y["block"][0][0], confirmed_ms=x["late"][0]["delivered_ms"],
             ordered_ms=x["order"], accepted_ms=x["accept"], started_ms=x["start"],
             start_route=move["start_route"], whole_start=move["whole_start"],
             arrived_ms=arrival["at_ms"], breach_ms=y["gate"])
    b.update(dispatched_ms=dispatch["dispatched_ms"], separate_escort=dispatch["separate_escort"],
             block_span_ms=y["block"][0], pressure_span_ms=y["pressure"])
    same(a, {k:v for k,v in d["base"].items() if k not in trace}, "C to D, A excluding live scan")
    a.update(trace)
    same(b, {k:v for k,v in d["opponent"].items() if k not in ("refs", "expected")}, "C to D, B")
    return a, b


def scan_cases(c, d, a):
    """Replay both incomplete searches and positive proof on fresh teaching revisions."""
    changes = {row["id"]:row for row in c["search_changes"]}
    result = {}
    for n in range(1,7):
        key = f"C5.{n}"
        row = changes[key]
        changed = deepcopy(c)
        changed["search"].update(row["change"])
        if n <= 4:
            restored, _ = rebuild(changed, d)
            outcome = D["calculate"](dict(d, base=restored), {"id":key,"diff":{}})
            same([outcome[k] for k in ("opportunity","response","window_counts","outside_start_ms",
                                       "started_ms","arrival_delta_ms","breach_delta_ms")],
                 ["yes","unknown",[0,0],1540000,1540000,22000,12000], key)
        else:
            # Only a rechecked copy of the original prefix is assumed for these two tests.
            # The old command, actual start, arrival, other side and effect are never copied.
            query = changed["search"]
            fact = row["fact"]
            same(row["branch"], "counterexample", key)
            same(fact, f"F-test-{n}", key)
            trace, hits = scan_receipt(query, [1512000,1518000], f"w{n-3}", fact, f"test-{n}")
            hit, = hits
            proof = query["proofs"][hit]
            same([proof[k] for k in ("kind","fact","route","task_root","side","units","whole_start","target")],
                 ["effective_start", fact, "S", a["task_root"], "A", a["units"], True, "G/inside"], key)
            locked = D["before"]({k:a[k] for k in D["PREFIX"]}, d["refs"])
            event = dict(trace, fact=fact, route=a["route"], started_ms=proof["at_ms"],
                         start_route=proof["route"], whole_start=proof["whole_start"],
                         ordered_ms=None, accepted_ms=None, arrived_ms=None, breach_ms=None)
            outcome = D["after"](locked, event)
            same([outcome[k] for k in ("response","window_counts","arrival_delta_ms","breach_delta_ms")],
                 ["in_window",[1,1],None,None], key)
            same(trace["scan_state"], "KNOWN" if n==5 else "PARTIAL", key)
            if n == 5:
                # The point is independently attested. A failed scan cannot undo it, and
                # an unrelated unresolved candidate cannot certify an earlier first start.
                for delta, reason in ((dict(scanned=[]), "UNSCANNED"), (dict(complete=False), "INTERRUPTED"),
                                      (dict(unresolved=1), "AMBIGUOUS")):
                    partial, kept = scan_receipt({**query, **delta}, [1512000,1518000], "w2", fact, "test-5")
                    same([partial["scan_reason"],kept], [reason,hits], "separate point and scan")
                    again = D["after"](locked, {**event, **partial})
                    same([again["response"],again["window_counts"]], ["in_window",[1,1]], reason)
                for delta in (dict(units=a["units"][:-1]+["a12.next"]), dict(fact="F1"),
                              dict(target="G/outside"), dict(kind="order"), dict(whole_start=False)):
                    altered = deepcopy(query)
                    altered["proofs"][hit].update(delta)
                    try:
                        scan_receipt(altered, [1512000,1518000], "w2", fact, "test-5")
                    except ValueError:
                        continue
                    raise AssertionError(f"unexpectedly trusted a different point: {delta}")
                print("3 independent hits preserved, 5 invalid point proofs rejected")
        result[key] = outcome["response"]
    return result


def review_probes(d):
    """Recreate the rejected inputs directly, without selecting a saved D answer."""
    for diff, expected in (
        (dict(goal_ms=1522000, cut_ms=1523000), ("no", "na")),
        (dict(goal_ms=1518001, cut_ms=1518002), ("no", "na")),
        (dict(release_ms=1522000, inclusive=None), ("no", "na")),
        (dict(release_ms=1518000, inclusive=None), ("unknown", "na")),
        (dict(guarantee_until_ms=1553999), ("unknown", "na")),
        (dict(unlocked=False, delivered_ms=None), ("no", "na")),
        (dict(ordered_ms=1516000, accepted_ms=1516000, started_ms=1517000,
              scan_state="UNKNOWN", scan_reason="UNSCANNED", arrived_ms=1561000),
         ("yes", "in_window")),
    ):
        out = D["calculate"](d, {"id":"independent","diff":diff})
        same((out["opportunity"], out["response"]), expected, str(diff))
        if expected[1]=="na":
            same([out["window_counts"],out["arrival_delta_ms"],out["breach_delta_ms"]],
                 [[0,0],22000,12000], "independent after evidence")
    # A certified empty window and a matching start in that same revision are contradictory.
    conflict = D["calculate"](d, dict(id="collision",diff=dict(
        ordered_ms=1518000, accepted_ms=1518000, started_ms=1518000)))
    same([conflict[k] for k in ("opportunity","response","window_counts","scan_conflict",
                                 "arrival_delta_ms","breach_delta_ms")],
         ["yes","unknown",[0,0],True,22000,12000], "same-revision conflict")
    same([conflict["started_ms"],conflict["outside_start_ms"],conflict["lag_ms"][-2:],
          conflict["candidate_start"]], [None,None,[None,None],dict(at_ms=1518000,locator="E08/start")],
         "suppress disputed point and dependent lags only")
    source, assumed = "FG-01/F1", "FG-01/F1-no-plan"
    supplied = dict(deadline_ms=1560000, inclusive=True)
    for parent, diff, error in (
        (source, {"delivered_ms":1511000}, "PREFIX_UNAVAILABLE"),
        (source, {"delivered_ms":1511999}, "PREFIX_UNAVAILABLE"),
        (source, supplied, "INVALID_DIFF"),
        (assumed, {"delivered_ms":1514000}, "INVALID_DIFF"),
        ("FG-01/F0", supplied, "VERSION_CONFLICT"),
    ):
        try:
            D["calculate"](d, {"id":"probe","diff":diff,"parent":parent})
        except ValueError as exc:
            same(str(exc), error, "parent and input scope")
        else:
            raise AssertionError(f"accepted {parent} {diff}")
    for parent, diff, expected in (
        (assumed, supplied, ["yes","in_window",1512000,1512000,-6000]),
        (assumed, dict(deadline_ms=1554001,inclusive=False), ["yes","in_window",1512000,1512000,-1]),
        (source, dict(proposed_ms=1518001), ["yes","outside",1512000,1512000,1]),
        (source, dict(release_ms=1518001), ["no","na",1512000,1518001,1]),
        (source, dict(delivered_ms=1518001), ["no","na",1518001,1518001,1]),
    ):
        simulated = D["calculate"](d, {"id":"probe","diff":diff,"parent":parent})
        same([simulated[k] for k in ("opportunity","response","cut_ms","ready_ms","projected_delta_ms")],
             expected, "one-millisecond simulation")
        same([simulated[k] for k in ("started_ms","arrived_ms","breach_ms","arrival_delta_ms",
                                      "breach_delta_ms","window_counts")], [None]*6, "observed data leak")
        if parent == assumed:
            same([simulated["goal_source"], simulated["ref"]["fact"], simulated["ref"]["tactic"]],
                 ["user_assumption","F1-no-plan",None], "assumed deadline")
    actual = D["calculate"](d, {"id":"recheck","diff":{}})
    same([actual[k] for k in ("started_ms","arrival_delta_ms","breach_delta_ms","window_counts")],
         [1540000,22000,12000,[0,1]], "simulation changed original")
    print("7 observed probes, 1 conflicting point, 5 simulation refusals, 5 projections and original recheck OK")


def boundaries():
    # Enumerate each possible start, duration and deadline in a small closed interval.
    count = 0
    for a,b,c,w,s,t,inclusive in product(range(3,6), range(1,3), range(1,4), *([range(3)]*3), (True,False,None)):
        spans = [[a,a+w], [b,b+s], [c,c+t]]
        values = [x-y-z for x,y,z in product(*(range(m,n+1) for m,n in spans))]
        good = [v >= 0 if mode else v > 0 for v in values
                for mode in ((True,False) if inclusive is None else (inclusive,))]
        state = "yes" if all(good) else "unknown" if any(good) else "no"
        result = D["interval"](*spans, inclusive)
        same([result["slack_bounds_ms"], result["time"]], [[min(values),max(values)],state], "bounds")
        count += 1
    return count


def gates(d):
    """One independent late bound or a known failed prerequisite outweighs missing data."""
    states = Counter()
    keys = ("team", "unlocked", "legal", "funded", "prerequisites", "guaranteed")
    prefix = {k: d["base"][k] for k in D["PREFIX"]}
    flags = product((True, False, None), repeat=len(keys))
    for inputs, msg, free in product(flags, (1512000, None), (1512000, 1522000, None)):
        p = {**prefix, **dict(zip(keys, inputs)), "delivered_ms": msg, "release_ms": free}
        answer = D["before"](p, d["refs"])["opportunity"]
        if False in inputs or free == 1522000:
            expected = "no"
        elif None in (*inputs, msg, free):
            expected = "unknown"
        else:
            expected = "yes"
        same(answer, expected, "known veto")
        states[answer] += 1
    return dict(states)


def main():
    c, d = read("09C-vectors.json"), read("09D-vectors.json")
    a, b = rebuild(c, d)
    same(a, d["base"], "baseline including real C5 scan state")
    print("C1–5 to D, matching A/B fields", len(a), len(b))
    candidate = dict(d, base=a, opponent={**d["opponent"], **b})
    print("C scan to D response", scan_cases(c, candidate, a))
    review_probes(candidate)
    results = {case["id"]: D["solve"](candidate, case) for case in d["cases"]}
    for k,v in c["partial"]["expected"].items():
        same(results["missing_delivery"][k], v, "withdraw receipt")
    D["opponent_and_cost"](candidate)
    print("D cases", len(results), "boundary combinations", boundaries())
    print("FG-01 tri-state combinations", gates(candidate))
    faults = ("wrong_actor", "future_in_A", "opponent_plan", "termination_only", "different_route",
              "near_duration", "wrong_corridor", "shortest_unproven", "late_table", "stale_scan",
              "wrong_scan", "wrong_scan_window", "unproved_earliest", "redirected_gate",
              "near_unconditional", "escort_reused", "earlier_post_cut")
    for label in faults:
        clone = deepcopy(c)
        items = {x["id"]:x for x in clone["responses"]}
        if label=="wrong_actor": items["C2"]["cells"]["move"]["units"][-1]="a12.next"
        if label=="future_in_A": items["C1"]["cells"]["gate"]=1570000
        if label=="opponent_plan": items["C4"]["cells"]["b_goal"]=True
        if label=="termination_only": items["C3"]["proofs"]["proof-arrival"]["kind"]="end"
        if label=="different_route": items["C2"]["cells"]["move"]["start_route"]="F"
        if label=="near_duration": items["C1"]["cells"]["route"]=[18000,18000]
        if label=="wrong_corridor": items["C1"]["cells"]["cost"]["via"]=["W","F","G"]
        if label=="shortest_unproven": clone["requests"][0]["slots"][1][2:4]=["M3.13","space.travel_bound"]
        if label=="late_table": items["C1"]["cells"]["cost"]["route_known_ms"]=1512001
        if label=="stale_scan": clone["search"]["indexRev"]="stale"
        if label=="wrong_scan": clone["search"]["predicate"]="any order"
        if label=="wrong_scan_window": clone["search"]["closed_ms"][1]-=1
        if label=="unproved_earliest": items["C1"]["cells"]["msg"][0]["earliest_verified"]=False
        if label=="redirected_gate":
            items["C1"]["cells"]["plan"]["target"]="G/outside"
            items["C3"]["proofs"]["proof-arrival"]["target"]="G/outside"
        if label=="near_unconditional": items["C1"]["cells"]["cost"]["near_condition"]="always"
        if label=="escort_reused": items["C4"]["cells"]["b_free"]["escort_separate"]=False
        if label=="earlier_post_cut": clone["requests"][2]["cut_ms"]=1512000
        try:
            rebuild(clone, d)
        except ValueError:
            continue
        raise AssertionError(f"unexpectedly matched {label}")
    print(len(faults), "cross-fixture mismatches caught, no production data or service calls")


if __name__ == "__main__":
    main()
