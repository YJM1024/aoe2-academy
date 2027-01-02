"""009 T010. Exercise the fixed teaching vectors. No external systems."""
from pathlib import Path
import csv
import json

HERE = Path(__file__).resolve().parent
doc = json.loads((HERE / "09C-vectors.json").read_text())
common = doc["common"]
with (HERE / "09C-map.csv").open(encoding="utf-8") as f:
    catalog = {r["key"]:r for r in csv.DictReader(f)}


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def same(a, b, detail):
    check(json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True), (detail, a, b))


def envelope(candidate, expected, receipt_at, clock=1):
    if (candidate["grant"] != "g1" or not (0 <= clock < 30000)
            or any(candidate[k] != expected[k] for k in ("reader","purpose","view","stage"))):
        return {"status":"RESTRICTED"}
    if any(type(candidate[k]) != type(expected[k]) or candidate[k] != expected[k]
           for k in ("build","fact","definition","report","catalog","adapter","clock","tick_ms","error_ms")):
        return {"status":"VERSION_CONFLICT"}
    if any(candidate[k] != expected[k] for k in ("side","game","units","question","task_root","route","branch")):
        return {"status":"SCOPE_MISMATCH"}
    if candidate["watermark"] != expected["watermark"]:
        return {"status":"STALE"}
    if candidate["cut_ms"] < receipt_at:
        return {"status":"OUT_OF_PREFIX"}
    if candidate["cut_ms"] == receipt_at and candidate["same_tick"] != "after_receipt":
        return {"status":"PARTIAL","reason":"ORDER_UNKNOWN"}
    if candidate["tactic"] != expected["tactic"]:
        return {"status":"PARTIAL","reason":"FACTS_ONLY"}
    return {"status":"OK"}


def scan(q):
    """C5 only. A delivered point is verified separately from the coverage proof."""
    profiles = {
        "F1": ("w1","E08","E08","E08/start","E08/start",1540000),
        "F-test-5": ("w2","F-test-5","test-5","test-5/early-start","earlier",1518000),
        "F-test-6": ("w3","F-test-6","test-6","test-6/single-start","only_start",1517000),
    }
    check(q.get("fact") in profiles, "VERSION_CONFLICT")
    rev, domain, shard, locator, root, stamp = profiles[q["fact"]]
    same([q.get(k) for k in ("stage","view","prior","producer","field","predicate","unit","cut_ms","same_tick",
                             "indexRev","shards","domain")],
         ["after","A","C1","M4.03","action.start_ms","effective whole-team return via S","04e",1540000,"after_start",
          rev,[shard],domain+"/commands-and-movement"], "SEARCH_SCOPE")
    lo, hi = q["closed_ms"]
    coverage = q.get("coverage_closed_ms")
    check(all(type(t) is int for t in (lo,hi)) and 0 <= lo <= hi <= q["cut_ms"], "INVALID_WINDOW")
    if coverage is not None:
        check(type(coverage) is list and len(coverage)==2 and all(type(t) is int for t in coverage)
              and 0 <= coverage[0] <= coverage[1] <= q["cut_ms"], "INVALID_COVERAGE")
    check(type(q["complete"]) is bool and type(q["unresolved"]) is int and q["unresolved"]>=0,
          "INVALID_SCAN")
    check(type(q["scanned"]) is list and set(q["scanned"]) <= {shard}, "INVALID_SHARD")
    ids, aliases = set(), set()
    for r in q["records"]:
        check(r["alias"] not in aliases and r["id"] in q["proofs"], "UNBOUND")
        ids.add(r["id"])
        aliases.add(r["alias"])
        proof = q["proofs"][r["id"]]
        same(proof,dict(fact=q["fact"], locator=locator, kind="effective_start", at_ms=r["ms"],
                        side=common["side"], units=common["units"], task_root=common["task_root"],
                        route="S",target="G/inside",whole_start=True),"POINT_CONFLICT")
        check(type(r["ms"]) is int and 0<=r["ms"]<=q["cut_ms"],"INVALID_POINT")
    check(ids == set(q["proofs"]) == {root} and q["proofs"][root]["at_ms"] == stamp, "CONFLICT")
    hits = sorted(k for k in ids if lo <= q["proofs"][k]["at_ms"] <= hi)
    if not q["complete"]:
        state, why = "INCOMPLETE", "INTERRUPTED"
    elif set(q["shards"]) != set(q["scanned"]):
        state, why = "UNKNOWN", "UNSCANNED"
    elif coverage is None or coverage[0] > lo or coverage[1] < hi:
        state, why = ("PARTIAL","HIT_IN_GAP_SCOPE") if hits else ("UNKNOWN","GAP")
    elif q["unresolved"]:
        state, why = "UNKNOWN", "AMBIGUOUS"
    else:
        state, why = "KNOWN", "HIT" if hits else "EMPTY_COMPLETE"
    return {"hits":hits,"cell":state,"reason":why}


def scan_outcome(q, action):
    """No conversion of a miss into a negative without a complete matching receipt."""
    result = scan(q)
    same(q["closed_ms"],[1512000,1518000],"wrong query window")
    if q["fact"] == "F1":
        same(q["proofs"]["E08/start"]["at_ms"],action["start"],"old start cannot move")
        same(result["hits"],[],"conflict with E08")
        if (result["cell"],result["reason"]) == ("KNOWN","EMPTY_COMPLETE"):
            return ["outside",[0,1],action["start"]]
        return ["unknown",[0,0],action["start"]]
    # No post-decision FG-01 values copied to an independent positive fixture.
    check(action is None and len(result["hits"]) == 1, "must keep facts separate")
    item = q["proofs"][result["hits"][0]]
    return ["in_window",[1,1],item["at_ms"]]


def affected(changes, downstream=False):
    deps = dict(doc["support"])
    if downstream:
        deps.update(doc["consumers"])
    touched = set(changes)
    while True:
        more = {out for out, parents in deps.items() if touched.intersection(parents)}
        if more <= touched:
            return touched
        touched.update(more)


def project(scope, capabilities, rows):
    if scope != capabilities["epoch"]:
        return {"status":"RESTRICTED"}
    rights = capabilities["rights"]
    fields = [f for k in rights for f in doc["field_rights"][k]]
    if "scan" in fields and "observed-prefix" not in rights:
        fields.remove("scan")
    if not fields:
        return {"status":"RESTRICTED"}
    out = {"status":"OK","cells":{k:rows[k] for k in fields}}
    if "arrival" in fields:
        out["proofs"] = doc["responses"][2]["proofs"]
    return out


def prior_route(req, c):
    """FG-01 teaching evidence only. An unrestricted shortest path is inadmissible."""
    for name, path in (("route","65.route_duration"),("open","65.route_access")):
        rows = [s for s in req["slots"] if s[0] == name]
        same(rows, [[name,"04c","evidence",path,"E06.b"]], "S-specific evidence")
    cost = c["cost"]
    same([cost["via"],cost["target"],cost["includes_start"],c["route"]],
         [["W","S","G"],"G/inside",True,[42000,42000]], "route or start mismatch")
    same(cost["near_via"],["W","F","G"],"alternative")
    first = c["msg"][0]
    if (cost["route_known_ms"] is None or cost["route_known_ms"] > req["cut_ms"]
            or first["earliest_verified"] is not True or first["delivered_ms"] > req["cut_ms"]
            or first["valid"] is not True or c["plan"]["formed_ms"] > req["cut_ms"]):
        return "REPROJECT"
    if cost["through_ms"] is None or cost["through_ms"] < c["plan"]["arrive_by_ms"]:
        return "NO_GUARANTEE_TO_DEADLINE"
    return "READY"


def reject(test, label):
    try:
        test()
    except ValueError:
        return
    raise ValueError("accepted "+label)


def trace_transactions(events):
    grant, ledger, published = "g1", {}, set()
    for i, (op, g, rid, digest, wanted) in enumerate(events):
        existing, state = ledger.get((g,rid), (digest,None))
        if op == "regrant" and grant is None and g != "g1":
            grant, reply = g, "NEW_GRANT"
        elif g != grant:
            reply = "RESTRICTED"
        elif op == "revoke":
            grant, reply = None, "REVOKED"
            published.clear()
        elif op in {"link","cache","export"}:
            reply = "READABLE" if (g,rid,digest) in published else "RESTRICTED"
        elif existing != digest:
            reply = "CONFLICT"
        elif op == "request":
            reply = {None:"PENDING","RETRYABLE":"PENDING","PENDING":"CHECK_STATUS",
                     "CHECK_STATUS":"CHECK_STATUS","COMMITTED":"REUSED"}[state]
        elif op == "timeout" and state == "PENDING":
            reply = "CHECK_STATUS"
        elif op == "not_accepted" and state == "CHECK_STATUS":
            reply = "RETRYABLE"
        elif op == "commit" and state == "PENDING":
            published.add((g,rid,digest))
            reply = "COMMITTED"
        else:
            raise ValueError((op, state))
        if reply in ("PENDING","CHECK_STATUS","RETRYABLE","COMMITTED"):
            ledger[g,rid] = (digest, reply)
        same(reply, wanted, i)
    same(sorted(published), [("g2","C1b","body4")], "new generation only")


def arrived(link, scope):
    if link["kind"] == "arrival" and link["target"] == "G/inside" and all(
        link[k] == scope[k] for k in ("units","task_root")
    ):
        return link["at_ms"]


def replay():
    c = {}
    nodes = set()
    reqs = doc["requests"]
    for request, response in zip(reqs, doc["responses"], strict=True):
        same([request["id"],"fixture","OK"], [response[k] for k in ("id","mode","status")], "pair")
        cells = response["cells"]
        same([slot[0] for slot in request["slots"]], list(cells), "slots")
        for name, u, q, key, path in request["slots"]:
            check(name not in nodes and path.startswith("E0"), name)
            nodes.add(name)
            if q == "evidence":
                check(key.startswith("65."), key)
            else:
                row = catalog[key]
                check(row["producer"] == q and u+"@" in row["consumers_at_chapters_line"], (q,u,key))
        if request["stage"] == "prefix":
            check(all(s[4].startswith("E06") if request["view"] == "A"
                      else s[4].startswith("E07/B_") for s in request["slots"]), "scope")
        c.update(cells)
    check(all(set(v) <= nodes | {"scan"} | doc["support"].keys() for v in doc["support"].values()), "dangling read")
    same(doc["audit_only"], {"C1":["seen"]}, "observation is not a receipt")
    same({s[0]:doc["source_atoms"][s[4]] for s in reqs[0]["slots"] if s[0] in ("msg","seen")},
         {"msg":"E06.d","seen":"E06.seen"}, "split raw atoms")
    check(c["b_goal"] is False and c["b_post"]["units"] == reqs[3]["replace"]["units"], "B knowledge")
    same(c["free"]["units"], common["units"], "release")
    same(c["move"]["units"], common["units"], "start")
    arrival = doc["responses"][2]["proofs"][c["arrival"][0]]
    actual = arrived(arrival, common)
    for patch in ({"kind":"end"},{"kind":"cancel"},{"target":"W"},{"units":["a9"]},{"task_root":"other"}):
        same(arrived({**arrival, **patch}, common), None, "no whole-team proof")
    delivered = c["msg"][0]["delivered_ms"]
    same(prior_route(reqs[0],c),"READY","C1")
    same([c["free"]["assignment"],c["msg"][0]["observed_side"],c["msg"][0]["riders"],c["msg"][0]["direction"]],
         ["guard","B",3,"F"], "semantic inputs")
    earlier = {**reqs[0],"cut_ms":1511000}
    altered = {**c,"msg":[{**c["msg"][0],"delivered_ms":1511000}]}
    same(prior_route(earlier,altered),"REPROJECT","no future route")
    unknown_first = {**c,"msg":[{**c["msg"][0],"earliest_verified":False}]}
    same(prior_route(reqs[0],unknown_first),"REPROJECT","late is not first")
    for end in (None,1559999):
        shortened = {**c,"cost":{**c["cost"],"through_ms":end}}
        same(prior_route(reqs[0],shortened),"NO_GUARANTEE_TO_DEADLINE","scope")
    for patch in ({"via":["W","F","G"]},{"includes_start":False}):
        reject(lambda:prior_route(reqs[0],{**c,"cost":{**c["cost"],**patch}}),"wrong route")
    reject(lambda:prior_route(reqs[0],{**c,"route":[18000,18000]}),"wrong duration")
    bad = {**reqs[0],"slots":[["route","04c","M3.13","space.travel_bound","E06.b"]]+reqs[0]["slots"][2:]}
    reject(lambda:prior_route(bad,c),"unrestricted path")
    ready = max(c["plan"]["formed_ms"],delivered,c["cost"]["route_known_ms"],
                c["cost"]["route_ready_ms"],c["free"]["release_ms"])
    last = c["plan"]["arrive_by_ms"] - c["route"][1]
    slack = last - ready
    overlap = max(0, min(c["block"][0][1], c["pressure"][1]) - max(c["block"][0][0], c["pressure"][0]))
    same([c["seen"],delivered,ready,last,slack,c["late"][0]["delivered_ms"],c["order"],c["accept"],c["start"],
          actual,actual-c["plan"]["arrive_by_ms"],actual-c["gate"],actual-c["start"],overlap],
         [1510000,1512000,1512000,1518000,6000,1536000,1540000,1540000,1540000,1582000,22000,12000,42000,20000], "FG-01")
    for label, value in [("bound",last),("slack",slack),("cue",delivered)]:
        same(c[label],[value,value],label)
    scope = {**common, **reqs[0]}
    same(envelope(scope, scope, delivered),{"status":"OK"},"base")
    same(envelope(scope, scope, delivered, 30000),{"status":"RESTRICTED"},"lease end")
    for case in doc["failures"]:
        same(envelope({**scope,**case["patch"]},scope,delivered),case["reply"],case["id"])
    base = doc["search"]
    same({**scan(base), "used_by":[k for k,v in doc["support"].items() if "scan" in v]}, base["expected"], "C5")
    same(scan_outcome(base,c),doc["scan_outcomes"]["C5"],"C5 downstream")
    same(scan_outcome({**base,"coverage_closed_ms":None},c),["unknown",[0,0],1540000],"coverage absent")
    reject(lambda:scan({**base,"records":[],"proofs":{}}),"missing original point")
    same(sorted(affected(["scan"],True)),
         sorted(["scan","response","training","summary","F516","F518","research_adoption","practice",
                 "answer","delivery","links","export","cache"]),"C5 full impact")
    for cap in doc["projections"]:
        rows = project(cap["epoch"],cap,{**c,"scan":scan(base)})
        same(list(rows.get("cells",{})),cap["expect"],"permission projection")
        same("proofs" in rows,"arrival" in cap["expect"],"keep proof protected")
        same(project(cap["epoch"]-1,cap,c),{"status":"RESTRICTED"},"stale grant")
    for case in doc["search_changes"]:
        changed = {**base, **case["change"]}
        same(scan(changed),case["expected"],case["id"])
        action = c if changed["fact"] == common["fact"] else None
        same(scan_outcome(changed,action),doc["scan_outcomes"][case["id"]],"response and denominator")
        if changed["indexRev"] != base["indexRev"]:
            check(case["fact"] == changed["fact"] != common["fact"] and case["branch"] == "counterexample", case["id"])
            same(sorted(affected(["scan"])), sorted(case["invalidate"]),case["id"])
            reject(lambda:scan_outcome(changed,c),"mixed original movement")
            key, = changed["proofs"]
            for patch in ({"fact":"F1"},{"kind":"order"},{"whole_start":False},{"units":["a9"]},
                          {"route":"F"},{"side":"B"},{"task_root":"other"},{"at_ms":1540000}):
                wrong = {**changed,"proofs":{key:{**changed["proofs"][key],**patch}}}
                reject(lambda:scan(wrong),"wrong positive evidence")
            for patch in ({"complete":False},{"scanned":[]},{"unresolved":1}):
                independent = {**changed,**patch}
                same(scan_outcome(independent,None),doc["scan_outcomes"][case["id"]],"positive point")
    for v in doc["variants"]:
        touched = affected(v["withdraw"])
        same(sorted(touched), sorted(v["invalidate"]), v["id"])
        check(not touched.intersection(v["keep"]) and set(v["keep"]) <= nodes | doc["support"].keys(), v["id"])
        if v["id"] in {"D0","D5"}:
            check("msg" in touched and ("seen" in touched) == (v["id"]=="D5"), "partial versus full")
    part = doc["partial"]
    same(sorted(part["delta"]), sorted(affected(["msg"]) & nodes), "partial cells")
    check(all(row["state"] == "UNKNOWN" and row["value"] is None and row["need"] for row in part["delta"].values()), "unknown")
    same(part["expected"], {"latest_ms":last,"opportunity":"unknown","arrival_delta_ms":actual-c["plan"]["arrive_by_ms"],
                            "breach_delta_ms":actual-c["gate"]}, "D0")
    trace_transactions(doc["transactions"])
    print("FG-01",len(nodes),"slots; ready/latest/slack",ready,last,slack,"arrival vs plan/breach",actual-c["plan"]["arrive_by_ms"],actual-c["gate"])
    print("Rejected arrival shortcuts 5; search states", len(doc["search_changes"])+1,
          "withdrawals", len(doc["variants"]), "reply variants",len(doc["failures"]),"transaction steps",len(doc["transactions"]))
    print("C5 downstream",doc["scan_outcomes"],"rights",len(doc["projections"]))


if __name__ == "__main__":
    replay()
