"""009 r1 T026. Finite teaching vectors, no service, persistence or model calls."""
import json
import re
from copy import deepcopy
from fractions import Fraction as Q
from hashlib import sha256
from itertools import combinations, permutations, product
from math import isqrt
from pathlib import Path

here = Path(__file__).resolve().parent
source = json.loads((here / "10C.json").read_text())
read_request = deepcopy(source["request"])
route_request = deepcopy(read_request)
sealed = {r["match"]: deepcopy(r) for r in source["rows"]}
reg = source["registration"]
c0, c1, c2 = reg["cuts"]
weights = tuple(map(Q, reg["weights"]))
tau = Q(reg["tau"])


def exact(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True, allow_nan=False)


def require(ok, key):
    if not ok:
        raise ValueError(key)


def project(src, keys):
    return {k: deepcopy(src.get(k)) for k in keys.split()}


def prefix(row):
    """Read-side allowlist. Null means missing, not absence. Only the first two tracks."""
    a = project(row["c0"], "task receipt risk open ready outer")
    b = project(row["c1"], "order start open trapped close whole outer scan xy empty")
    for rec, keys in ((a,"open ready outer"),(b,"open trapped whole outer empty")):
        for key in keys.split():
            require(rec[key] is None or type(rec[key]) is bool, key)
    require(a["task"] in ("line","gather",None) and a["risk"] in ("gate","other",None), "task/risk")
    require(b["scan"] in ("FULL","GAP","UNSCANNED",None), "scan")
    require(b["order"] is None or type(b["order"]) is int and b["order"] >= 0, "order")
    xy = b["xy"]
    require(xy is None or (type(xy) is list and len(xy)==5
            and all(type(x) is int for x in xy[:4]) and xy[4] in ("E","W",None)), "xy")
    for rec, key, limit in ((a, "receipt", c0), (b, "start", c1), (b, "close", c1)):
        event = rec[key]
        if event is None:
            continue
        require(type(event) is list and len(event) == 3, key)
        t, seen, seq = event
        if key == "close" and (t is None or seen is None):
            require(all(v is None or (type(v) is int and v >= 0) for v in event), key)
            if any(v is not None and v > limit for v in (t,seen)):
                rec[key] = None
            elif seen is None:
                # Only an unresolved receipt is certified in this prefix, not its time or payload.
                rec[key] = [None,None,None]
            continue
        if (type(t) is not int or type(seen) is not int or not 0 <= t <= seen
                or seq is not None and (type(seq) is not int or seq < 0)):
            raise ValueError(key)
        if seen > limit:
            rec[key] = None
    # Optional sequence of physical closure, distinct from the sequence of its receipt.
    if row["c1"].get("closeSeq") is not None and b["close"] and b["close"][0] is not None:
        seq = row["c1"]["closeSeq"]
        require(type(seq) is int and seq >= 0, "closeSeq")
        b["closeSeq"] = seq
    if a["receipt"] is None:
        a["risk"] = None
    if b["start"] is None:
        # A gate report has its own time and proof even if there is no launch point.
        for key in "open trapped whole outer xy".split():
            b[key] = None
    if b["order"] is not None and b["order"] > c1:
        b["order"] = None
    return {"c0": a, "c1": b}


def prior(trigger, start):
    if trigger is None or start is None or trigger[1] is None:
        return None
    if trigger[1] != start[0]:
        return trigger[1] < start[0]
    x, y = trigger[2], start[2]
    return x < y if None not in (x, y) and x != y else None


def verdict(*checks):
    if False in checks:
        return "NO"
    return "UNKNOWN" if None in checks else "YES"


def closure_before(b):
    """Did the physical closure precede launch? Receipt order is only an upper bound."""
    event, t = b["close"], b["start"]
    if event is None or t is None:
        return None
    if event[0] is None:
        return True if prior(event,t) is True else None
    if event[0] != t[0]:
        return event[0] < t[0]
    x, y = b.get("closeSeq"), t[2]
    if None not in (x, y) and x != y:
        return x < y
    return True if prior(event, t) is True else None


def issue_at_cut(a, b):
    """Cross-check one non-reopening, initially open gate against the c0 end-of-tick state."""
    close = b["close"]
    if close is None:
        return None
    at, seen, seq = close
    if (at is not None and at <= c0 or seen is not None and seen <= c0) and a["open"] is True:
        return "OPEN0_CLOSED"
    if at is not None and at > c0 and a["open"] is False:
        return "CLOSED0_BEFORE_CLOSE"
    return None


def receipt_impossible(b):
    report = b["close"]
    return (report is not None and report[0] == report[1] and report[2] is not None
            and b.get("closeSeq") is not None and b["closeSeq"] > report[2])


def closed_at_cut(p):
    """Evidence against end-of-c0 passability as of c1. Check conflicts before use."""
    a, b = p["c0"], p["c1"]
    close = b["close"]
    if a["open"] is False or (close is not None and not receipt_impossible(b)
            and any(v is not None and v <= c0 for v in close[:2])):
        return True
    # Only a sound point at the opening tick can independently establish closure by its end.
    return (b["start"] is not None and launch_bounds(p) == (c0,c0)
            and closure_before(b) is not False
            and (b["open"] is False or b["trapped"] is True))


def conflicts(p):
    """Contradictions within the available prefix, never inferred from the outcome."""
    a, b = p["c0"], p["c1"]
    errors = []
    t, close = b["start"], b["close"]
    cut = issue_at_cut(a, b)
    if cut:
        errors.append(cut)
    if close is not None:
        if None in close[:2]:
            errors.append("CLOSE_TIME_UNKNOWN")
        elif receipt_impossible(b):
            errors.append("CLOSE_RECEIPT_BEFORE_EFFECT")
    if t is not None:
        if b["empty"] is True:
            errors.append("EMPTY_START")
        if b["order"] is not None and b["order"] > t[0]:
            errors.append("ORDER_START")
        if t[0] < c0:
            return sorted(set(errors))
        first = closure_before(b)
        already_closed = b["open"] is False or b["trapped"] is True
        if already_closed and first is False:
            errors.append("CLOSED1_BEFORE_CLOSE")
        if t[0] == c0 and already_closed and a["open"] is True:
            errors.append("OPEN0_CLOSED")
        if b["open"] is True:
            if closed_at_cut(p):
                errors.append("CLOSED0_OPEN")
            if b["trapped"] is True or first is True:
                errors.append("OPEN1_CLOSED")
        if (close is not None and close[0] == t[0] and first is None
                and not already_closed and b["open"] is not True):
            errors.append("CLOSE_ORDER_UNKNOWN")
    return sorted(set(errors))


def eligibility(a, opened):
    task = None if a["task"] is None else a["task"] == "line"
    risk = None if a["risk"] is None else a["risk"] == "gate"
    return (task, risk, opened, a["ready"], a["outer"])


def opportunity(p):
    """The as-of c0 answer uses only information received at or before c0."""
    a, close = p["c0"], p["c1"]["close"]
    opened = a["open"]
    if close is not None and close[1] is not None and close[1] <= c0:
        if opened is True or (opened is None and receipt_impossible(p["c1"])):
            opened = None
        else:
            opened = False
    return verdict(*eligibility(a, opened))


def launch_bounds(p):
    """Closed millisecond limits for this single root. None = contested, () = no legal S."""
    b = p["c1"]
    t, command = b["start"], b["order"]
    if t is not None:
        if b["empty"] is True or command is not None and command > t[0]:
            return None
        return (t[0],t[0]) if c0 <= t[0] <= c1 else ()
    if b["scan"] == "FULL" and b["empty"] is True:
        return ()
    # A known necessary acceptance bounds the launch, but has no sub-tick sequence.
    return (max(c0, command if command is not None else c0),c1)


cut_conflicts = {"OPEN0_CLOSED", "CLOSED0_OPEN", "CLOSED0_BEFORE_CLOSE"}
route_conflicts = cut_conflicts | {"OPEN1_CLOSED", "CLOSED1_BEFORE_CLOSE"}


def passage(p):
    """Physical state at one evidenced launch. Never a report of the actor's knowledge."""
    b = p["c1"]
    bad = set(conflicts(p))
    if b["start"] is None or not launch_bounds(p) or bad & route_conflicts:
        return None
    if b["trapped"] is True or b["open"] is False:
        return False
    if b["open"] is True:
        return True
    # No reopening: an open end-of-c0 state also proves openness earlier that same tick.
    if p["c0"]["open"] is True and b["start"][0] == c0:
        return True
    if "CLOSE_RECEIPT_BEFORE_EFFECT" in bad:
        return None
    first = closure_before(b)
    if first is not None:
        return not first
    if p["c0"]["open"] is False and b["start"][0] > c0:
        return False
    return None


def closed_for_all(p, lower, bad):
    """Counterproof only. All possible launches follow closure, or no such proof."""
    close = p["c1"]["close"]
    if close is None or bad & (route_conflicts | {"CLOSE_RECEIPT_BEFORE_EFFECT"}):
        return False
    at, heard, _ = close
    # The actual time is exact if supplied. Otherwise the receipt is an upper bound.
    bound = at if at is not None else heard
    return bound is not None and bound < lower


def judge(p):
    """Retrospective consistency as of c1. Do not mutate the c0 answer."""
    a, b = p["c0"], p["c1"]
    bad = set(conflicts(p))
    initial = a["open"]
    if bad & cut_conflicts:
        initial = None
    elif closed_at_cut(p):
        initial = False
    eligible = eligibility(a, initial)
    task = eligible[0]
    t = b["start"]
    bounds = launch_bounds(p)
    if bounds is None:
        # All claims specific to the contested launch are held together.
        return dict(eligible=verdict(*eligible), early=verdict(*eligible, None),
                    block=verdict(task, None))
    if not bounds:
        return dict(eligible=verdict(*eligible), early="NO", block="NO")
    if t is None:
        possible = False if closed_for_all(p,bounds[0],bad) else None
        return dict(eligible=verdict(*eligible), early=verdict(*eligible, possible),
                    block=verdict(task, None))
    common = [task, b["whole"], b["outer"]]
    opened = passage(p)
    trapped = b["trapped"]
    # Hold contested timing and positive calls. Independent counterproofs still apply.
    complete = None if bad else True
    informed = (None if bad & (route_conflicts | {"CLOSE_RECEIPT_BEFORE_EFFECT"})
                else prior(b["close"],t))
    closed = None if opened is None else not opened
    return dict(eligible=verdict(*eligible),
                early=verdict(*eligible, *common, opened, prior(a["receipt"], t), complete),
                block=verdict(*common, closed, trapped, informed, complete))


def edit(a, b):
    if not a and not b:
        return None
    prev = list(range(len(b)+1))
    for i, x in enumerate(a, 1):
        row = [i]
        for j, y in enumerate(b, 1):
            row.append(min(row[-1]+1, prev[j]+1, prev[j-1]+(x != y)))
        prev = row
    return Q(prev[-1], max(len(a), len(b)))


def location(xy):
    if xy is None:
        return None
    x, y, w, h, direction = xy
    if direction not in ("E", "W") or min(w, h) <= 0 or not (0 <= x <= w and 0 <= y <= h):
        return None
    return Q(w-x if direction == "W" else x, w), Q(y, h)


def spatial(u, v, digits=12):
    if u is None or v is None:
        return None
    d = sum((x-y)**2 for x, y in zip(u, v)) / 2
    n, m = isqrt(d.numerator), isqrt(d.denominator)
    if n*n == d.numerator and m*m == d.denominator:
        return Q(n, m), Q(n, m)
    k = 10**digits
    floor = isqrt((d.numerator*k*k)//d.denominator)
    return Q(floor, k), Q(floor+1, k)


def four(points):
    n = len(points)
    if n < 4 or any(p is None for p in points):
        return None
    return tuple(points[(i*(n-1)+1)//3] for i in range(4))


def curve(windows):
    values = []
    for row in windows:
        eligible = set(row["eligible"] or [])
        inside = row["inside"]
        values.append(Q(len(eligible.intersection(inside)), len(eligible))
                      if eligible and inside is not None else None)
    return four(values)


def vector(p):
    b = p["c1"]
    t = b["start"]
    if conflicts(p) or not (t and b["order"] is not None and b["whole"] and b["outer"]
            and c0 <= b["order"] < t[0] <= c1 and b["scan"] == "FULL"):
        return None
    loc = location(b["xy"])
    if loc is None:
        return None
    # One fixed roster. Cumulative launch, not current activity or destination outcome.
    roster = reg["roster"]
    series = curve([{"eligible": roster, "inside": roster if t[0] <= k else []}
                    for k in reg["samples"]])
    return ("mobile:ack", "mobile:outer"), Q(t[0]-c0, c1-c0), loc, series


def execution(row):
    """Post-freeze execution. Endpoints may precede c1, including within-window failures."""
    p = prefix(row)
    end = row["c2"]
    result, at = end["result"], end["at"]
    require(result in ("unknown","intercepted","delivered"), "outcome")
    if result == "unknown":
        require(at is None, "unknown endpoint")
        return dict(result=result, at=None, active=None)
    require(type(at) is int and at >= 0, "endpoint time")
    if at > c2:
        return dict(result="unknown", at=None, active=None)
    launch = p["c1"]["start"]
    if (launch is None or conflicts(p) or p["c1"]["whole"] is not True
            or p["c1"]["outer"] is not True):
        return dict(result=result, at=at, active=None)
    if at <= launch[0]:
        return dict(result="unresolved", at=at, active=None)
    # The fixture attests uninterrupted execution until the terminal event.
    active = tuple(int(launch[0] <= tick < at) for tick in reg["samples"])
    return dict(result=result, at=at, active=active)


def distance(a, b):
    movement = edit(a[0], b[0])
    phase = abs(a[1]-b[1])
    space = spatial(a[2], b[2])
    if None in (movement, space, a[3], b[3]):
        return None
    effort = sum(abs(x-y) for x, y in zip(a[3], b[3]))/4
    fixed = weights[0]*movement + weights[1]*phase + weights[3]*effort
    return tuple(fixed + weights[2]*s for s in space)


def group(ids, edges):
    """Teaching bucket only. Missing proofs or ambiguous minimum -> hold; never chain."""
    ids = sorted(ids)
    groups = [(i,) for i in ids]
    if set(combinations(ids, 2)) != set(edges):
        return "UNSCANNED"
    while len(groups) > 1:
        touching = []
        for pair in combinations(groups, 2):
            bounds = [edges[tuple(sorted(e))] for e in product(*pair)]
            lo, hi = map(max, zip(*bounds))
            if lo <= tau:
                touching.append((lo, hi, pair))
        if not touching:
            break
        touching.sort()
        lo, hi, pair = touching[0]
        if hi > tau:
            return "UNCERTAIN"
        for x, y, _ in touching[1:]:
            if hi >= x and not lo == hi == x == y:
                return "UNCERTAIN"
        groups = sorted([g for g in groups if g not in pair] + [tuple(sorted(sum(pair, ())))])
    return groups


def discover(rows):
    # The caller supplies authorized, deduplicated roots; one per match in this fixture.
    if len({r["match"] for r in rows}) != len(rows):
        raise ValueError("resolve roots first")
    projections = {r["match"]: prefix(r) for r in rows}
    facts = {i: judge(p) for i, p in projections.items()}
    vectors = {i: vector(p) for i, p in projections.items()}
    ids = sorted(i for i, v in vectors.items() if v is not None)
    edges = {(i, j): distance(vectors[i], vectors[j]) for i, j in combinations(ids, 2)}
    return facts, group(ids, edges), edges, sorted(set(vectors)-set(ids))


def same_input(rows):
    """Authorized scope and exact input up to c1 only, irrespective of input order."""
    keys = "match group c0 c1"
    # C2, the outcome handoff and the model result are outside this proof.
    try:
        if (len(rows) != len(sealed) or not all(type(r) is dict and type(r.get("match")) is str
                for r in rows) or {r["match"] for r in rows} != set(sealed)
                or exact(source.get("registration")) != exact(reg)):
            return False
        projected = [project(r,keys) for r in sorted(rows,key=lambda x:x["match"])]
        return sha256(exact([reg,projected]).encode()).hexdigest() == registered_prefix
    except (TypeError,ValueError,KeyError):
        return False


def placement(members, edges):
    """Exact within-cluster sums. Outcome and input ordering never rank members."""
    def d(i, j):
        lo, hi = edges[tuple(sorted((i, j)))]
        require(lo == hi, "uncertain placement")
        return lo
    totals = {i:sum(d(i,j) for j in members if j != i) for i in members}
    rep = min(members, key=lambda i: (totals[i], i))
    edge = min((i for i in members if i != rep), key=lambda i: (-d(rep,i), i))
    return rep, edge, totals


def handoff(rows):
    """Derive this fixture's exact proposal only. A valid change needs a new revision."""
    original = sealed
    if not same_input(rows):
        return None
    flags, clusters, edges, missing = discover(rows)
    groups = {r["match"]: r["group"] for r in rows}
    selected = sorted(i for i in flags if flags[i]["early"] == "YES")
    if (len(set(groups[i] for i in selected)) < 2 or not isinstance(clusters, list)
            or tuple(selected) not in clusters or any(flags[i]["block"] != "NO" for i in selected)
            or any(lo != hi for lo, hi in edges.values())):
        return None
    rep, edge, _ = placement(selected,edges)
    # Only the already-frozen set is tested against later evidence.
    if any(set(r) != set(original[r["match"]]) or
           exact(r.get("c2")) != exact(original[r["match"]]["c2"]) for r in rows):
        return None
    counter = [r["match"] for r in rows if r["match"] in selected
               and execution(r)["result"] == "intercepted"]
    neg = sorted(i for i in flags if flags[i]["early"] == "NO")
    unknown = sorted(i for i in flags if flags[i]["early"] == "UNKNOWN")
    if not neg or not counter or not set(missing) <= set(unknown):
        return None
    out = project(reg, "study rev snapshot build facts cuts draft parent necessary")
    return dict(out, status="PROPOSE_ONLY", relation="ADJACENT_HYPOTHESIS", members=selected,
                representative=rep, edge=edge, counter=min(counter), negative=neg, unknown=unknown,
                groups=groups, exposed=sorted(set(groups.values())))


alias = dict(zip(("EY-01", "EY-02", "EY-03", "EY-04"), "pqrs"))
model = json.loads((here / "10C-model.json").read_text())
# Independent of the supplied model payload. Exact stage-local protocol for this exercise.
registered_data = "fbb25ec319421b5051c8adaee3dd55ea545c472c7afa6b72e669e3c83a32ed86"
registered_prefix = "d427f33f78c19c281e1d066abcb5f44b0956501317a52f5fa141089fe77cda54"
# Independently registered observation layer for Early-1R. No prior proposal or model.
restored_outcomes = "9d7e618b3ce0bacbc6edb392f16fda65ccf21f8878a2de85e8584175d1246105"
instructions = ("只在所给四个前缀上比较两种解释。核同路风险先于整队外路实启、守线任务和异类。"
                "发出临时假设及反证，列缺证和补取请求。不得推断必然意图、历史首创或效果。")
fields = "alias task risk receipt open0 ready outer0 start openAtStart whole outerAtStart"


def packet(rows):
    out = []
    for row in sorted(rows, key=lambda r: r["match"]):
        p = prefix(row)
        require(not conflicts(p), "conflicting proof")
        a, b = p["c0"], p["c1"]
        out.append([alias[row["match"]], a["task"], a["risk"], a["receipt"],
                    a["open"], a["ready"], a["outer"], b["start"], b["open"],
                    b["whole"], b["outer"]])
    return dict(scope="G1/c1", task=instructions, columns=fields.split(),
                unit=reg["unit"], cuts=[c0, c1], rows=out)


def verify_model(rows, prompt, response):
    """Finite controlled vocabulary, output never updates the facts."""
    try:
        if not same_input(rows) or exact(packet(rows)) != exact(prompt):
            return False
        by_id = {alias[r["match"]]: judge(prefix(r))["early"] for r in rows}
        if by_id != {"p": "YES", "q": "YES", "r": "NO", "s": "UNKNOWN"}:
            return False
        # Validate the approved schema and the evidence bindings, not a copy of the reply.
        expected = dict(mode="HYPOTHESIS", name="风险触发的提前换防",
                        support=sorted(i for i, v in by_id.items() if v == "YES"),
                        required="line known_risk open ready outer whole_launch".split(),
                        exclude=[["r","other_task"]], unresolved=[["s","receipt"]],
                        alternative="scheduled_rotation",
                        request=["p:prior_order","q:prior_order","s:receipt"])
        return (next(r for r in rows if r["match"] == "EY-03")["c0"]["task"] == "gather"
                and next(r for r in rows if r["match"] == "EY-04")["c0"]["receipt"] is None
                and exact(response) == exact(expected))
    except (KeyError, TypeError, ValueError, StopIteration):
        return False


def verify_bundle(rows, bundle):
    return (type(bundle) is dict and set(bundle) == {"prompt","reply"}
            and verify_model(rows, bundle["prompt"], bundle["reply"]))


def verify_package(data, bundle):
    """The C -> E read barrier. Require the registered source AND semantic replay."""
    try:
        return (type(data) is dict
                and sha256(exact(data).encode()).hexdigest() == registered_data
                and exact(data["registration"]) == exact(reg)
                and verify_bundle(data["rows"], bundle)
                and exact(handoff(data["rows"])) == exact(data["handoff"]))
    except (KeyError, TypeError, ValueError):
        return False


# One simulated service per run_path. Tests may supply a separate trusted ledger.
# Save scope, evidence revision, job phase and fingerprints, not payloads.
accepted = {}


def receipt_domain(snapshot, outcome):
    """Authority directory for the four registered, single-window matches."""
    members = tuple((match,"U",1,"r",1) for match in sorted(alias))
    layers = ("registration","group","c0","c1")
    if outcome:
        layers += ("c2",)
        if snapshot == "Early-1":
            layers += ("handoff","model","audit","request")
    return ("R-EARLY",snapshot,members,layers)


def fingerprint(data):
    return sha256(exact(data).encode()).hexdigest()


# Separate, frozen teaching revision. Both hashes include the new registration.
supplement_prefix = "786def6cd02002a542e82a8b59fef6a4344a2f4b4196f5967b0e9069b6afc0f0"
supplement_full = "73415b70aff795f3e0dcea42fd991be7127ec82b28e5da10126df17cd8b185b2"


def supplement_rows():
    """Build a standalone copy of the four reissued rows, never the old proposal."""
    by_id = deepcopy(sealed)
    by_id["EY-04"]["c0"].update(receipt=[8500,9000,1],risk="gate")
    by_id["EY-04"]["c1"]["xy"][-1] = "E"
    return [by_id[i] for i in sorted(by_id)]


def supplement_handoff(rows):
    """A new review record only. The old handoff and model are never consulted."""
    try:
        if (type(rows) not in (list,tuple) or len(rows) != 4
                or any(type(r) is not dict or type(r.get("match")) is not str for r in rows)):
            return None
        ordered = sorted(rows,key=lambda r:r["match"])
        scope = dict(reg,rev="V1.1",snapshot="Early-1S",facts="fv2",draft="ER02@2")
        front = [project(r,"match group c0 c1") for r in ordered]
        if fingerprint([scope,front]) != supplement_prefix:
            return None
        flags, clusters, edges, missing = discover(front)
        members = sorted(i for i in flags if flags[i]["early"] == "YES")
        groups = {r["match"]:r["group"] for r in front}
        if (missing or not isinstance(clusters,list) or tuple(members) not in clusters
                or len({groups[i] for i in members}) < 2
                or any(flags[i]["block"] != "NO" for i in members)
                or any(lo != hi for lo,hi in edges.values())):
            return None
        rep, edge, sums = placement(members,edges)
        internal = {k:d[0] for k,d in edges.items() if set(k) <= set(members)}
        external = {k:d[0] for k,d in edges.items() if len(set(k) & set(members)) == 1}
        def ties(pairs, reducer):
            value = reducer(pairs.values())
            return [list(k) for k in sorted(pairs) if pairs[k] == value]
        body = dict(status="AWAIT_RECHECK", relation="ADJACENT_HYPOTHESIS", name=None,
                    members=members, representative=rep, edge=edge,
                    negative=sorted(i for i in flags if flags[i]["early"] == "NO"),
                    unknown=sorted(i for i in flags if flags[i]["early"] == "UNKNOWN"),
                    groups=groups, exposed=sorted(set(groups.values())),
                    sums={k:str(v) for k,v in sums.items()},
                    distances={"/".join(k):str(d[0]) for k,d in edges.items()},
                    farthest=ties(internal,max), nearestOutside=ties(external,min))
        # Only now open the new c2 layer. Unknown endpoints stay outside known successes.
        if fingerprint([scope,ordered]) != supplement_full:
            return None
        results = {r["match"]:execution(r)["result"] for r in ordered if r["match"] in members}
        intercepted = [i for i in members if results[i] == "intercepted"]
        if not intercepted:
            return None
        return dict(scope,**body, counter=min(intercepted), outcomes=results,
                    outcomeUnknown=[i for i in members if results[i] == "unknown"],
                    supersedes=["V1","Early-1","fv1","ER02@1"],
                    prefixDigest=supplement_prefix, sourceDigest=supplement_full)
    except (KeyError, TypeError, ValueError, OverflowError):
        return None


def verify_supplement(rows, candidate):
    """Local consistency for re-review. Grants no proposal or deployment authority."""
    try:
        rebuilt = supplement_handoff(rows)
        return rebuilt is not None and type(candidate) is dict and exact(candidate) == exact(rebuilt)
    except (TypeError, ValueError, OverflowError):
        return False


def respond(req, auth=True, active=True, replay=None, pending=False, scans=True,
            outcome_auth=True, restored=False, *, seen=None, tenant="academy",
            subject="researcher", purpose="study", key_auth=True):
    """Finite teaching service. Only req is public input. Replays cannot confer rights."""
    req = req if type(req) is dict else {}
    key = req.get("key")
    accepted_snapshot = "Early-1R" if restored else route_request["snapshot"]
    if type(key) is not str or not key.strip():
        key = None
    ledger = accepted if seen is None else seen
    epoch = 2 if restored else 1
    # The routed operation comes from the service, not the mutable request.
    scope = (tenant, subject, purpose, "discover", key)
    revision = ("V1",accepted_snapshot,"G1","fv1","move@1","launch2","closure4","access4")

    def send(status, code, data=None):
        return dict(wire="study/1", key=key, status=status, code=code,
                    snapshot=accepted_snapshot if status < 300 else None, data=data)

    def needs_outcome(r):
        return (type(r) is not dict or type(r.get("body")) is not dict
                or r["body"].get("includeOutcome") is not False)

    if (auth is not True or key_auth is not True or type(ledger) is not dict
            or type(restored) is not bool or tenant != "academy" or purpose != "study"
            or subject != "researcher"):
        return send(403, "DENIED")
    old = ledger.get(scope)
    if scope in ledger and (
            type(old) is not dict or old.get("scope") != scope
            or type(old.get("epoch")) is not int or old["epoch"] != epoch
            or old.get("snapshot") != accepted_snapshot or type(old.get("outcome")) is not bool
            or old.get("phase") not in ("PENDING","UNSCANNED","DONE")
            or type(old.get("digest")) is not str):
        return send(403, "DENIED")
    if old is not None:
        bound = dict(route_request,key=key,snapshot=old["snapshot"],
                     body=dict(route_request["body"],includeOutcome=old["outcome"]))
        domain = receipt_domain(accepted_snapshot,old["outcome"])
        read = receipt_domain(accepted_snapshot,old["outcome"] and old["phase"] == "DONE")
        if (fingerprint(bound) != old["digest"] or type(old.get("revision")) is not tuple
                or old.get("domain") != domain or old.get("read") != read
                or exact(old["domain"]) != exact(domain) or exact(old["read"]) != exact(read)):
            return send(403, "DENIED")
    if outcome_auth is not True and (
            needs_outcome(req) or (old is not None and old["outcome"])
            or (replay is not None and needs_outcome(replay))):
        return send(403, "DENIED")
    # Generation 1 can identify the registered adjacent target, but cannot read it here.
    # Generation 2 has no rights to generation 1, including its retirement state.
    targets = ("Early-1R",) if restored else (route_request["snapshot"], "Early-1R")
    for target in (req,) if replay is None else (req,replay):
        if (type(target) is not dict or target.get("study") != route_request["study"]
                or target.get("snapshot") not in targets
                or (type(target.get("body")) is dict
                    and target["body"].get("view", "U") != "U")):
            return send(403, "DENIED")
    if type(active) is not bool:
        return send(403, "DENIED")
    if not active or old is not None and old["revision"] == (*revision[:-2],"closure3",revision[-1]):
        return send(410, "RETIRED")
    if old is not None and old["revision"] != revision:
        return send(409, "CONFLICT")
    ref = route_request
    if (set(req) != set(ref) or req["wire"] != ref["wire"] or req["op"] != ref["op"]
            or any(type(req[k]) is not str or not req[k].strip() for k in req if k != "body")
            or type(req["body"]) is not dict or set(req["body"]) != set(ref["body"])
            or any(type(v) != type(ref["body"][k]) or type(v) is str and not v.strip()
                   for k, v in req["body"].items())):
        return send(422, "INVALID")
    b = req["body"]
    if (b["cut"] < 0 or not re.fullmatch(r"[01]{4}", b["mask"]) or b["mask"] == "0000"
            or not re.fullmatch(r"[0-9]+/[1-9][0-9]*",b["tau"])):
        return send(422, "INVALID")
    try:
        if Q(b["tau"]) > 1:
            return send(422, "INVALID")
        normalized = exact(req)
        digest = sha256(normalized.encode()).hexdigest()
        if (old is not None and (digest != old["digest"] or normalized != exact(bound))
                or replay is not None and (old is None or exact(replay) != normalized)):
            return send(409, "CONFLICT")
    except (TypeError, ValueError, OverflowError):
        return send(422, "INVALID")
    if (req["snapshot"] != accepted_snapshot or any(req[k] != ref[k] for k in ("study", "rev"))
            or any(v != ref["body"][k] for k, v in b.items() if k != "includeOutcome")):
        return send(409, "CONFLICT")
    rows = source.get("rows")
    # Never serve a cached proposal over a changed source, even for same-key retries.
    if not isinstance(rows, list) or not same_input(rows):
        return send(409, "CONFLICT")
    def evidence_digest(stage):
        # In progress the only checked inputs are the registered prefix and read domain.
        layers = [revision,registered_prefix]
        if stage == "DONE" and b["includeOutcome"]:
            layers.append({r["match"]:r.get("c2") for r in rows})
            if not restored:
                layers.extend([registered_data,model])
        return fingerprint(layers)

    def commit(stage, response):
        record = dict(scope=scope,epoch=epoch,snapshot=accepted_snapshot,
                      outcome=b["includeOutcome"],digest=digest,phase=stage,
                      domain=receipt_domain(accepted_snapshot,b["includeOutcome"]),
                      read=receipt_domain(accepted_snapshot,b["includeOutcome"] and stage=="DONE"),
                      revision=revision, inputs=evidence_digest(stage),result=fingerprint(response))
        if old is not None and old["phase"] == stage:
            if old != record:
                return send(409,"CONFLICT")
            return response
        ledger[scope] = record
        return response

    phase = old["phase"] if old else "PENDING"
    incomplete = {
        "PENDING":send(202,"PENDING",{"job":"job-1"}),
        "UNSCANNED":send(200,"PARTIAL",{"unscanned":["EY-02"],"resume":"scan-2",
                                       "cluster":None,"status":"UNSCANNED"})}
    if old is not None and phase in incomplete and (
            old.get("inputs") != evidence_digest(phase)
            or old.get("result") != fingerprint(incomplete[phase])):
        return send(409,"CONFLICT")
    if pending and phase == "PENDING":
        return commit("PENDING", incomplete["PENDING"])
    if phase != "DONE" and (not scans or pending):
        return commit("UNSCANNED", incomplete["UNSCANNED"])
    flags, clusters, edges, missing = discover(rows)
    if b["includeOutcome"]:
        if restored:
            # Fresh observation grants do not include the previous proposal or model packet.
            try:
                if fingerprint({r["match"]:r["c2"] for r in rows}) != restored_outcomes:
                    return send(409, "CONFLICT")
            except (KeyError, TypeError, ValueError):
                return send(409, "CONFLICT")
        elif not verify_package(source, model):
            return send(409, "CONFLICT")
    representative, edge, _ = placement(clusters[0],edges)
    result = dict(cluster=list(clusters[0]), missing=missing, reasons=flags,
                  distances={i+"/"+j: str(lo) for (i, j), (lo, hi) in edges.items()},
                  unscanned=[], resume=None, status="PROPOSE_ONLY", name=None,
                  representative=representative, edge=edge, outlier="EY-03",
                  refs={r["match"]: [r["match"]+"."+t for t in
                        (["c0","c1","c2"] if b["includeOutcome"] else ["c0","c1"])] for r in rows})
    if b["includeOutcome"]:
        result["counter"] = next(r["match"] for r in rows if r["match"] in result["cluster"]
                                 and r["c2"]["result"] == "intercepted")
        if restored:
            result["status"] = "AWAIT_RECHECK"
    else:
        result["status"] = "PREFIX_ONLY"
    return commit("DONE",send(200, "PARTIAL", result))


def authorization_checks():
    """T037: drive the same service instance from acceptance through regrant."""
    def request(key, full, snapshot="Early-1"):
        return dict(read_request, key=key, snapshot=snapshot,
                    body=dict(read_request["body"], includeOutcome=full))

    def denied(r, **context):
        out = respond(r, **context)
        assert out == dict(wire="study/1",key=r["key"],status=403,code="DENIED",
                           data=None,snapshot=None), out

    count = 0
    for full, mode in product((True,False),("pending","interrupted","complete")):
        ledger = {}
        old = request(f"复核/{full}/{mode}",full)
        start = respond(old,seen=ledger,pending=mode=="pending",scans=mode!="interrupted")
        assert start["status"] == (202 if mode=="pending" else 200)
        record = deepcopy(ledger)
        for field,value,status in (("result","0"*64,409), ("inputs","1"*64,409),
                ("revision",("older",),409), ("domain",("another",),403), ("read",(),403)):
            tampered = deepcopy(record)
            tampered[next(iter(tampered))][field] = value
            prior = deepcopy(tampered)
            assert respond(old,seen=tampered)["status"] == status
            assert tampered == prior
            denied(old,seen=tampered,restored=True,active=False)
        now = request(old["key"],full,"Early-1R")
        reduced = request(old["key"],not full,"Early-1R")
        variants = [old, now, reduced, dict(now,rev="V9"), dict(now,body=True),
                    dict(now,snapshot="nonexistent"), dict(now,study="another")]
        for candidate, live, replay in product(variants,(True,False),(None,old,now)):
            denied(candidate,active=live,seen=ledger,restored=True,replay=replay)
            count += 1
        if full:
            for live, replay in product((True,False),(None,old)):
                denied(request(old["key"],False),active=live,seen=ledger,
                       outcome_auth=False,replay=replay)
        assert ledger == record
        # New key only. Rejected reads have no acceptance event.
        new = request("new/"+old["key"],full,"Early-1R")
        assert respond(new,seen=ledger,restored=True,active=False)["status"] == 410
        assert ledger == record
        if full:
            denied(new,seen=ledger,restored=True,outcome_auth=False)
        current = respond(new,seen=ledger,restored=True,outcome_auth=full)
        assert current["status"] == 200 and current["snapshot"] == "Early-1R"
        assert current["data"]["status"] == ("AWAIT_RECHECK" if full else "PREFIX_ONLY")
        assert all(len(refs)==(3 if full else 2) for refs in current["data"]["refs"].values())
        assert respond(new,seen=ledger,restored=True,replay=new) == current
        denied(new,seen=ledger,restored=True,replay=old)
        assert respond(request(new["key"],not full,"Early-1R"),seen=ledger,
                       restored=True)["status"] == 409
        assert len(ledger) == 2
        # Corrupt source evidence must fail closed before announcing retirement.
        saved = deepcopy(ledger)
        for attr,value in (("epoch",True),("scope",()),("outcome",not full),("digest","bad")):
            trial = deepcopy(saved)
            trial[next(iter(trial))][attr] = value
            denied(old,seen=trial,active=False)

    ledger = {}
    first = request("混合键", False)
    for extra in ({"purpose":"training"},{"tenant":"other"},{"subject":"other"},
                  {"key_auth":False},{"auth":False},{"restored":1}):
        denied(first,seen=ledger,active=False,**extra)
    for target in (dict(first,study="other"),dict(first,snapshot="unknown"),
                   dict(first,body=dict(first["body"],view="V"))):
        denied(target,seen=ledger,active=False)
    assert not ledger
    assert respond(first,seen=ledger,pending=True)["status"] == 202
    assert respond(first,seen=ledger,scans=False)["data"]["status"] == "UNSCANNED"
    prior = respond(first,seen=ledger,outcome_auth=False)
    assert respond(first,seen=ledger,pending=True) == prior
    assert respond(first,seen=ledger,scans=False) == prior
    assert respond(dict(first,key="new",snapshot="Early-1R"),seen=ledger)["status"] == 409
    denied(dict(first,key="new"),seen=ledger,restored=True)
    denied(first,seen=ledger,restored=True,active=False)
    # Arbitrary new keys are not reserved globally by their spelling in an example.
    assert respond(dict(read_request,snapshot="Early-1R"),seen={},restored=True)["status"] == 200
    recovered = request("recovered",True,"Early-1R")
    prefix_only = request("recovered-prefix",False,"Early-1R")
    for row in source["rows"]:
        store = {}
        result = respond(recovered,seen=store,restored=True)
        assert result["status"] == 200
        before = deepcopy(store)
        outcome = row.pop("c2")
        try:
            assert respond(recovered,seen=store,restored=True)["status"] == 409
            row["c2"] = dict(outcome,at=outcome["at"]+1 if outcome["at"] is not None else 0)
            assert respond(dict(recovered,key="fresh"),seen=store,restored=True)["status"] == 409
            assert store == before
            assert respond(prefix_only,seen=store,restored=True,outcome_auth=False)["status"] == 200
        finally:
            row["c2"] = outcome
        assert respond(recovered,seen=store,restored=True) == result
    print("T037:",count,"revoked requests denied; 30 receipt mutations; 4 recovered outcomes checked")


def match_window(ref, pred, tol=1):
    """Small exact enumeration, deterministic tie-break independently of input order."""
    if ref is None:
        return None
    feasible = []
    for rid, label, anchor in ref:
        for pid, called, at in pred:
            if label == called and abs(anchor-at) <= tol:
                feasible.append((rid, pid, abs(anchor-at)))
    best = (0, 0, ())
    for n in range(1, min(len(ref),len(pred))+1):
        for trial in combinations(feasible, n):
            if len({x[0] for x in trial}) == len({x[1] for x in trial}) == n:
                best = min(best, (-n, sum(x[2] for x in trial), tuple(sorted(trial))))
    return best[-1]


def probability(value):
    require(type(value) is str and re.fullmatch(r"[1-9][0-9]*(/[1-9][0-9]*)?",value),
            "registered probability")
    pi = Q(value)
    require(pi <= 1, "probability out of range")
    return pi


def joint_probability(paths):
    """Only for independent draws with distinct registered path IDs."""
    seen = {}
    miss = Q(1)
    for path, value in paths:
        require(type(path) is str and re.fullmatch(r"[A-Za-z0-9_-]+",path), "draw path")
        pi = probability(value)
        if path in seen:
            require(seen[path] == pi, "draw path conflict")
            continue
        seen[path] = pi
        miss *= 1-pi
    require(seen, "missing design")
    return 1-miss


def audit_plan(design):
    """Independent registry after blind adjudication. This is not inferred from received rows."""
    require(type(design) is str and design in ("Audit-1","Audit-2"), "unknown audit design")
    first = "1/2" if design == "Audit-1" else str(joint_probability([
        ("fixed","1/2"), ("event","1/4")]))
    # Values are the final inclusion probability, original scan state, and the two
    # independently sealed observation sets in stable ID order. None means unresolved.
    return {
        "W1":(first,"HIT",[["a","A",101],["b","A",103],["c","B",108]],
              [["i","A",102],["j","A",100],["k","A",100],["l","C",108]]),
        "W2":("1/4","EMPTY",[["d","B",110]],[]),
        "W3":("1/2","UNSCANNED",[["e","A",105]],[]),
        "W4":("1","HIT",None,[["m","A",107]]),
        "W5":("1/4","EMPTY",[],[]),
    }


def unique_windows(windows, design="Audit-1"):
    """Require the complete registered frame, even for a zero-weight replicate."""
    plan = audit_plan(design)
    try:
        records = iter(windows)
    except TypeError as error:
        raise ValueError("missing audit frame") from error
    unique = {}
    for record in records:
        require(type(record) is dict and set(record) == {"id","state","pi","ref","pred"},
                "incorrect audit fields")
        row = deepcopy(record)
        key = row["id"]
        require(type(key) is str and key in plan, "window ID")
        row["pi"] = str(probability(row["pi"]))
        require(row["pi"] == plan[key][0], "probability changed")
        require(row["state"] in ("HIT","EMPTY","UNSCANNED"), "audit status")
        for field in ("ref","pred"):
            observations = row[field]
            if field == "ref" and observations is None:
                continue
            require(type(observations) is list, "observation set")
            entries = {}
            for item in observations:
                require(type(item) is list and len(item) == 3, "observation")
                identity, claim, at = item
                require(type(identity) is str and re.fullmatch(r"[A-Za-z0-9_-]+",identity)
                        and claim in ("A","B","C")
                        and type(at) is int and 100 <= at < 120, "observation identity or anchor")
                require(entries.setdefault(identity,item) == item, "observation conflict")
            row[field] = sorted(entries.values())
        require((row["state"] == "HIT") == bool(row["pred"]), "scan status conflicts with hits")
        require(unique.setdefault(key,row) == row, "window identity conflict")
    require(unique.keys() == plan.keys(), "incomplete audit frame")
    for key, expected in plan.items():
        row = unique[key]
        received = (row["pi"],row["state"],row["ref"],row["pred"])
        require(exact(received) == exact(expected), "audit evidence differs from registration")
    return {key:unique[key] for key in plan}


def audit_report(windows, repeats=None, *, design="Audit-1"):
    """Only an unprojected frame can be marked FULL. Repeats never repair missing evidence."""
    tp = fn = fp = unknown = pending = unscanned = Q(0)
    unique = unique_windows(windows, design)
    if repeats is not None:
        require(type(repeats) is dict and repeats.keys() <= unique.keys() and
                all(type(v) is int and v >= 0 for v in repeats.values()), "replicate counts")
    counts = {key:1 if repeats is None else repeats.get(key,0) for key in unique}
    for key, row in unique.items():
        w = Q(counts[key])/Q(row["pi"])
        if row["state"] == "UNSCANNED":
            unscanned += w
        pairs = match_window(row["ref"], row["pred"])
        if pairs is None:
            unknown += w
            pending += len(row["pred"])*w
            continue
        tp += w*len(pairs)
        fn += w*(len(row["ref"])-len(pairs))
        fp += w*(len(row["pred"])-len(pairs))
    metrics = (tp, fn, fp, unknown, pending, unscanned,
               fn/(tp+fn) if tp+fn else None, fp/(tp+fp) if tp+fp else None)
    return dict(design=design,kind="FULL" if repeats is None else "REPLICATE",
                counts=counts,metrics=metrics)


def audit(windows, repeats=None, *, design="Audit-1"):
    """Arithmetic tuple only. Retain audit_report for any comparison or interpretation."""
    return audit_report(windows,repeats,design=design)["metrics"]


def audit_frame_checks():
    """Replay the missing W2/W3 failure against both independently registered designs."""
    def refused(rows, design, repeats=None):
        try:
            audit(rows,repeats,design=design)
        except ValueError:
            return
        raise AssertionError(("invalid frame accepted",design,repeats,rows))

    primary = source["audit"]
    second = [dict(primary[0],pi="5/8"),*primary[1:]]
    for design, rows, baseline in (
            ("Audit-1",primary,(4,8,4,1,1,2,Q(2,3),Q(1,2))),
            ("Audit-2",second,(Q(16,5),Q(38,5),Q(16,5),1,1,2,Q(19,27),Q(1,2)))):
        once = {r["id"]:1 for r in rows}
        for permutation in permutations(rows):
            report = audit_report(permutation,design=design)
            assert report == dict(kind="FULL",design=design,counts=once,metrics=baseline)
        assert audit_report(rows,once,design=design)["kind"] == "REPLICATE"
        # All proper subsets, including no supply. Neither a zero draw nor retransmission
        # of an available row can substitute for a missing registered window.
        for n in range(5):
            for subset in combinations(rows,n):
                refused(subset,design)
                refused(subset,design,{})
                if subset:
                    refused([*subset,*([subset[0]]*(5-n))],design)
        for key in once:
            remaining = [r for r in rows if r["id"] != key]
            refused(remaining,design,{r["id"]:1 for r in remaining})
        for i, fields in ((1,dict(ref=[])), (1,dict(state="UNSCANNED")),
                          (2,dict(state="EMPTY")), (3,dict(ref=[])), (4,dict(ref=None)),
                          (0,dict(pred=rows[0]["pred"][:-1]))):
            trial = deepcopy(rows)
            trial[i].update(fields)
            refused(trial,design)
            refused(trial,design,{})
        # Both carry pi=1/4 and EMPTY, but W2's positive and W5's empty belong to
        # different reference windows. Matching just IDs, state and pi is insufficient.
        swapped = deepcopy(rows)
        swapped[1]["id"],swapped[4]["id"] = "W5","W2"
        refused(swapped,design)
        for invalid in ({"W6":1},{" W1":1},{"W1":-1},{"W1":True},{"W2":0.5}):
            refused(rows,design,invalid)
        assert audit(rows,{},design=design) == (0,0,0,0,0,0,None,None)
        assert audit(rows,{"W3":1},design=design) == (0,2,0,0,0,2,1,None)
        assert audit(rows,{"W4":1},design=design) == (0,0,0,1,1,0,None,None)
        assert audit(rows,{"W5":1},design=design) == (0,0,0,0,0,0,None,None)
        assert audit(rows,design=design) == baseline
    refused(primary,"Audit-2")
    refused(second,"Audit-1")
    refused(None,"Audit-1")
    refused(primary,"Audit-3")
    trial = [primary[i] for i in (0,3,4)]
    refused(trial,"Audit-1")
    scoped = audit_report(primary,{r["id"]:1 for r in trial})
    assert scoped["kind"] == "REPLICATE" and scoped["metrics"][5:7] == (0,Q(1,3))
    assert scoped["counts"] == dict(W1=1,W2=0,W3=0,W4=1,W5=1)
    # Removing the actual supply must not silently rewrite the verifier's independent plan.
    saved = source["audit"]
    try:
        source["audit"] = trial
        refused(source["audit"],"Audit-1")
        assert not verify_package(source,model)
    finally:
        source["audit"] = saved
    assert verify_package(source,model) and audit(saved)[5:7] == (2,Q(2,3))
    print("R-AUDIT: 2 designs, 240 orders; 62 incomplete frames denied; "
          "1/3 only from explicit projection, restored FULL 2/3 and unscanned 2")


def revision_checks():
    rows, windows = source["rows"], source["audit"]
    request = source["request"]
    # The failure is still part of the adoption class, even if the unit is stopped before c1.
    changed = deepcopy(rows)
    b = changed[1]
    launch = vector(prefix(b))
    for at in (13001,13500,14000,14001,19999,20000,20001,40000):
        b["c2"]["at"] = at
        post = execution(b)
        assert post["result"] == "intercepted"
        assert post["active"] == (0,int(at>14000), int(at>17000), int(at>20000))
        assert vector(prefix(b)) == launch and launch[-1] == (0,1,1,1)
        assert discover(changed) == discover(rows) and packet(changed) == packet(rows)
        assert handoff(changed) is None
    b["c2"]["at"] = 13500
    contaminated = (*launch[:3],execution(b)["active"])
    assert distance(vector(prefix(rows[0])),contaminated) == (Q("0.19"),)*2
    for at, wanted in [(12999,"unresolved"),(13000,"unresolved"),(40001,"unknown")]:
        b["c2"]["at"] = at
        assert execution(b) == {"result":wanted,"at":None if at>40000 else at,"active":None}
    for key in ("outer","whole"):
        assert execution(dict(rows[1],c1=dict(rows[1]["c1"],**{key:False})))["active"] is None
    print("T035.1: 8 execution endpoints retain 1/25; using active would give 19/100")

    closed = dict(open=False, trapped=True, close=[8500,9500,1])
    for reason, initial, action, frozen, assessed in [
        ("OPEN0_CLOSED",{},closed,"UNKNOWN","UNKNOWN"),
        ("OPEN0_CLOSED",{},dict(closed,start=None),"UNKNOWN","UNKNOWN"),
        ("OPEN0_CLOSED",{},dict(closed,close=[8500,11500,1]),"YES","UNKNOWN"),
        ("CLOSED0_OPEN",dict(open=False),{},"NO","UNKNOWN"),
        ("OPEN1_CLOSED",{},dict(close=[10500,11500,1]),"YES","YES"),
        ("EMPTY_START",{},dict(empty=True),"YES","YES"),
        ("ORDER_START",{},dict(order=12001),"YES","YES")]:
        trial = deepcopy(rows)
        trial[0]["c0"].update(initial)
        trial[0]["c1"].update(action)
        p = prefix(trial[0])
        assert reason in conflicts(p) and opportunity(p) == frozen
        # These two cases have a separate negative witness: the unit was not trapped.
        ruled_out = reason in ("CLOSED0_OPEN","OPEN1_CLOSED")
        assert judge(p) == dict(eligible=assessed,early="UNKNOWN",block="NO" if ruled_out else "UNKNOWN")
        if ruled_out:
            without = deepcopy(p)
            without["c1"]["trapped"] = None
            assert reason in conflicts(without) and judge(without)["block"] == "UNKNOWN"
        assert vector(p) is None and discover(trial)[3] == ["EY-01","EY-04"]
        assert not verify_bundle(trial,model) and handoff(trial) is None
        repaired = [rows[0],*trial[1:]]
        assert handoff(repaired) == source["handoff"]
    print("T035.2: 7 conflicts isolated and original evidence restored")

    w = windows[0]
    assert audit(windows+[w]) == audit(windows)
    assert audit(windows+[dict(w,pi="2/4",pred=w["pred"][::-1])]) == audit(windows)
    counts = {r["id"]:1 for r in windows}
    counts["W1"] = 2
    assert audit(windows, counts)[6] == Q(5,9)
    assert joint_probability([("fixed","1/2"),("event","1/4"),("fixed","1/2")]) == Q(5,8)
    assert audit([dict(w, pi="5/8"),*windows[1:]],design="Audit-2")[6] == Q(19,27)
    for invalid in [dict(w,pi="1/3"),dict(w,pi=True),dict(w,pi="0"),dict(w,ref=None),
                    dict(w,pred=w["pred"][:-1]),dict(w,state="UNSCANNED"),
                    dict(w,ref=[["x","A",120]]),dict(w,ref=[["x","A",100],["x","A",101]]),
                    *[dict(w,id=k) for k in ("W1 "," W1","W01","W6")],
                    dict(w,ref=[["a ","A",100]]),dict(w,pred=[[" j","A",101]])]:
        try:
            audit(windows+[invalid])
        except ValueError:
            continue
        raise AssertionError(invalid)
    for paths in [[(" event","1/4")],[("event","1/4"),("event","1/2")]]:
        try:
            joint_probability(paths)
        except ValueError:
            continue
        raise AssertionError(paths)
    print("T035.3: duplicate stable 2/3; explicit resample 5/9; 14 bad windows and 2 bad paths rejected")

    assert verify_package(source,model)
    for field in ("task","name","approval","columns","duplicate","proposal","missing"):
        payload, bundle = deepcopy(source), deepcopy(model)
        if field == "task":
            bundle["prompt"]["rows"][0][1] = "gather"
        elif field == "name":
            bundle["reply"]["name"] = "必达"
        elif field == "approval":
            bundle["reply"]["mode"] = "APPROVE"
        elif field == "columns":
            bundle["prompt"]["columns"][0] = "player"
        elif field == "duplicate":
            bundle["reply"]["support"] = ["p","p"]
        elif field == "proposal":
            payload["handoff"]["negative"] = []
        else:
            payload["rows"].pop()
        assert not verify_package(payload,bundle)
    try:
        model["reply"]["mode"] = "APPROVE"
        assert not verify_package(source,model) and respond(request)["status"] == 409
    finally:
        model["reply"]["mode"] = "HYPOTHESIS"
    removed = rows.pop()
    try:
        assert respond(request,replay=request)["status"] == 409
        assert respond(request,active=False)["status"] == 410
        assert respond(request,active=False,auth=False)["status"] == 403
    finally:
        rows.append(removed)
    before = dict(request,key="prefix-test",body=dict(request["body"],includeOutcome=False))
    for key in list(reg):
        old = reg[key]
        try:
            reg[key] = False
            assert respond(before,outcome_auth=False)["status"] == 409
        finally:
            reg[key] = old
    saved = rows[0].pop("c2")
    try:
        assert respond(before,outcome_auth=False)["data"]["status"] == "PREFIX_ONLY"
        assert respond(request)["status"] == 409
    finally:
        rows[0]["c2"] = saved
    assert verify_package(source,model) and respond(request)["status"] == 200
    print("T035.4: original packet verified; changed evidence, prompt or reply held")


def closure_checks():
    """One irreversible close. Compare physical and receipt boundaries separately."""
    rows = source["rows"]
    def probe(open0, open1, trapped, close, **kwargs):
        row = deepcopy(rows[0])
        row["c0"]["open"] = open0
        row["c1"].update(open=open1,trapped=trapped,close=close,**kwargs)
        p = prefix(row)
        if conflicts(p):
            assert vector(p) is None and execution(row)["active"] is None
            assert handoff([row,*rows[1:]]) is None
        return p

    for opened, at, seen, code, tag in [
            (False,9999,11500,None,"YES"),(False,10000,11500,None,"YES"),
            (False,10001,11500,"CLOSED0_BEFORE_CLOSE","UNKNOWN"),
            (True,11999,12500,None,"NO"),(True,12001,12500,"CLOSED1_BEFORE_CLOSE","UNKNOWN")]:
        p = probe(opened,False,True,[at,seen,1])
        assert conflicts(p) == ([code] if code else [])
        assert judge(p)["block"] == tag
        assert (vector(p) is None) == bool(code)
    for t in (None,[12000,12000,2]):
        p = probe(False,None,None,[10001,11500,1],start=t)
        assert conflicts(p) == ["CLOSED0_BEFORE_CLOSE"] and opportunity(p) == "NO"
    assert conflicts(probe(True,None,True,[12001,12500,1])) == ["CLOSED1_BEFORE_CLOSE"]

    # Exact same receipt tick is not in itself an ordering witness.
    for seq, expected in [(1,"YES"),(2,"UNKNOWN"),(3,"NO"),(None,"UNKNOWN")]:
        p = probe(True,False,True,[12000,12000,seq])
        assert judge(p)["block"] == expected
    for seq in (1,2,3,None):
        p = probe(True,False,True,[12000,12500,1],closeSeq=seq)
        assert judge(p)["block"] == ("UNKNOWN" if seq == 3 else "NO")
    assert "CLOSE_RECEIPT_BEFORE_EFFECT" in conflicts(probe(True,False,True,[12000,12000,1],closeSeq=3))
    assert "CLOSE_ORDER_UNKNOWN" in conflicts(probe(True,None,None,[12000,12500,1]))
    assert judge(probe(True,True,False,[12000,12500,1],closeSeq=3))["early"] == "YES"
    assert "OPEN1_CLOSED" in conflicts(probe(True,True,False,[12000,12500,1],closeSeq=1))
    for close in ([None,11500,1],[9999,None,None],[None,None,None]):
        p = probe(True,False,True,close)
        assert "CLOSE_TIME_UNKNOWN" in conflicts(p) and judge(p)["block"] == "UNKNOWN"
    assert conflicts(probe(True,True,False,[11999,20001,1])) == []
    assert "OPEN1_CLOSED" in conflicts(probe(True,True,False,[11999,20000,1]))

    # At c0 an end-of-tick state does not prove earlier knowledge of the closure.
    first = dict(order=None,start=[10000,10000,2])
    for seq, expected in [(1,"YES"),(2,"UNKNOWN"),(3,"NO"),(None,"UNKNOWN")]:
        p = probe(False,False,True,[10000,10000,seq],**first)
        assert judge(p)["block"] == expected and opportunity(p) == "NO"
    assert "OPEN0_CLOSED" in conflicts(probe(True,False,True,None,**first))
    assert "CLOSED0_OPEN" in conflicts(probe(False,True,False,[10000,11000,1],**first))
    assert "CLOSED1_BEFORE_CLOSE" in conflicts(probe(False,False,True,[10000,11000,1],closeSeq=3,**first))
    assert handoff(rows) == source["handoff"] and verify_package(source,model)
    print("T035 round 2: 9999/10000/10001 and 11999/12000/12001, ties, gaps and restoration verified")


def passage_checks():
    """A raw open column, derived physical state, and known prior warning are distinct."""
    root = source["rows"][0]

    def probe(initial=True, **changes):
        row = deepcopy(root)
        row["c0"]["open"] = initial
        row["c1"]["open"] = None
        row["c1"].update(changes)
        return row

    for t,seq,at_start in ((11999,None,False),(12000,1,False),(12000,2,None),
                            (12000,None,None),(12000,3,True),(12001,None,True),(20000,None,True)):
        for heard in (20000,20001):
            row = probe(close=[t,heard,4],closeSeq=seq)
            p = prefix(row)
            before = deepcopy(p)
            answer = at_start if heard <= c1 else None
            assert passage(p) is answer and judge(p)["early"] == verdict(answer)
            assert p == before and p["c1"]["open"] is None
            if conflicts(p):
                assert conflicts(p) == ["CLOSE_ORDER_UNKNOWN"]
            else:
                assert packet([row]) == packet([probe()]) and packet([row])["rows"][0][8] is None
            assert prefix(dict(row,c2={"result":"intercepted","at":13000})) == p
    # Same tick as the opening cut: a later closure is consistent with being open
    # at the instant of launch but not with an uninterrupted open interval across c0.
    first = dict(order=None,start=[c0,c0,2],close=[c0,12500,4],closeSeq=3)
    for initial in (False,None):
        p = prefix(probe(initial,**first))
        assert not conflicts(p) and closed_at_cut(p) and passage(p) is True
        assert opportunity(p) == ("NO" if initial is False else "UNKNOWN")
        assert judge(p) == dict(eligible="NO",early="NO",block="NO")
        q = prefix(probe(initial,open=True,**first))
        assert "CLOSED0_OPEN" in conflicts(q) and judge(q)["eligible"] == "UNKNOWN"
    for witness in (dict(open=False),dict(trapped=True)):
        p = prefix(probe(None,order=None,start=[c0,c0,2],**witness))
        assert opportunity(p) == "UNKNOWN" and closed_at_cut(p) and judge(p)["eligible"] == "NO"
    for s,allowed in ((c0,True),(c0+1,None)):
        p = prefix(probe(order=None,start=[s,s,2]))
        assert passage(p) is allowed and judge(p)["early"] == verdict(allowed)
        assert p["c1"]["open"] is None
    assert judge(prefix(probe(None,order=None,start=[c0,c0,2],open=False,
                             close=[10001,12500,4])))["eligible"] == "UNKNOWN"
    # A receipt can certify an upper bound on closure even when the exact tick is missing.
    for heard,seq,want in ((11999,9,"NO"),(12000,1,"NO"),(12000,2,"UNKNOWN"),
                           (12000,3,"UNKNOWN"),(12000,None,"UNKNOWN"),(12001,1,"UNKNOWN")):
        p = prefix(probe(close=[None,heard,seq]))
        assert "CLOSE_TIME_UNKNOWN" in conflicts(p) and judge(p)["early"] == want
        assert judge(p)["block"] == "NO"  # independently, not trapped
    p = prefix(probe(open=True,close=[None,11999,1]))
    assert "OPEN1_CLOSED" in conflicts(p) and judge(p)["early"] == "UNKNOWN"
    for incomplete in ([None,12500,None],[None,None,None],[9999,None,None]):
        p = prefix(probe(trapped=True,close=incomplete))
        assert judge(p)["early"] == "NO" and judge(p)["block"] != "YES"
        assert judge(prefix(probe(open=False,close=incomplete)))["early"] == "NO"
    for key in ("whole","outer"):
        p = prefix(probe(close=[12000,12500,1],**{key:False}))
        assert judge(p)["early"] == judge(p)["block"] == "NO"
    p = prefix(probe(close=[None,None,None],order=None,start=[c0,c0,2]))
    p["c0"]["receipt"] = [9000,c0,3]
    assert judge(p)["early"] == "NO"

    # Check the analytic lower bound against every admissible integer time.
    trials = 0
    for order, tick in product((None,9999,10000,10500,10501,20000,20001),
                               (10001,10500,10501,19999,20000)):
        lo = max(c0,order) if order is not None and order <= c1 else c0
        possible = any(s <= tick for s in range(lo,c1+1))
        for event in ([tick,20000,5],[None,tick,5]):
            p = prefix(probe(order=order,start=None,close=event))
            assert launch_bounds(p) == (lo,c1) and passage(p) is None
            assert judge(p) == dict(eligible="YES",early="UNKNOWN" if possible else "NO",block="UNKNOWN")
            trials += 1
    p = prefix(probe(None,start=None,order=None,close=[c0,12500,2]))
    assert opportunity(p) == "UNKNOWN" and judge(p) == dict(eligible="NO",early="NO",block="UNKNOWN")
    assert judge(prefix(probe(start=None,close=[10500,20001,2])))["early"] == "UNKNOWN"
    assert judge(prefix(probe(start=None,order=None,close=[10500,12500,2])))["early"] == "UNKNOWN"
    assert judge(prefix(probe(start=None,close=[10500,12500,2])))["early"] == "NO"
    assert launch_bounds(prefix(probe(start=None,empty=True))) == ()
    assert launch_bounds(prefix(probe(start=[9999,9999,2],order=None))) == ()
    assert launch_bounds(prefix(probe(order=12001))) is None
    assert launch_bounds(prefix(probe(empty=True))) is None
    # Restore the independent package, not an inferred observation.
    assert verify_package(source,model) and judge(prefix(root))["early"] == "YES"
    print("closure4: physical, receipt, projection, c0 and missing points;",trials,"bound checks")


def retired_read_checks():
    """Rebuild the previous receipt schema on the unchanged four teaching rows."""
    for full,phase in product((True,False),("PENDING","UNSCANNED","DONE")):
        req = dict(read_request,key="legacy/"+phase+str(full),
                   body=dict(read_request["body"],includeOutcome=full))
        book = {}
        respond(req,seen=book,pending=phase=="PENDING",scans=phase!="UNSCANNED")
        receipt = next(iter(book.values()))
        assert receipt["phase"] == phase and receipt["revision"][-2] == "closure4"
        legacy = (*receipt["revision"][:-2],"closure3","access4")
        layers = [legacy,registered_prefix]
        if phase == "DONE" and full:
            layers.extend([{r["match"]:r["c2"] for r in source["rows"]},registered_data,model])
        receipt.update(revision=legacy,inputs=fingerprint(layers))
        saved = deepcopy(book)
        for r in (req,dict(req,body=dict(req["body"],includeOutcome=not full))):
            assert respond(r,seen=book)["status"] == 410
            assert respond(r,seen=book,auth=False)["status"] == 403
            assert respond(r,seen=book,restored=True)["status"] == 403
        assert book == saved
        new = dict(req,key="current/"+req["key"])
        assert respond(new,seen=book)["status"] == 200
        assert respond(req,seen=book,replay=req)["status"] == 410
    print("closure4: 6 authorized previous receipts retired, revoked first denied, fresh reads recomputed")


def historical():
    path = here.parents[2] / "outputs/design-pilot/kpx-01/10/0001/out/scenarios.json"
    h = json.loads(path.read_text())
    v = h["near"]
    flags = [("ack","start","send","arrive"), ("ack","start","blocked","cancel")]
    assert edit(*[t[:2] for t in flags]) == 0 and weights[0]*edit(*flags) == Q("0.2") > tau
    units = h["garrison"]
    assert [len(set(u["eligible"])) for u in units] == [4,4,5,4]
    first = curve(units)
    assert first == (Q("1/4"),Q("1/2"),Q("2/5"),0)
    assert curve([units[0],dict(units[1],eligible=[]),*units[2:]]) is None
    assert four(list(range(6))) == (0,2,3,5) and four([1,2,None,4,5,6]) is None
    assert location([100,100,100,100,None]) is None
    assert location([101,100,100,100,"E"]) is None
    assert location([160,40,200,200,"W"]) == location([20,20,100,100,"E"])
    p, q = [(v["orders"][i], Q(*v["phases"][i]), location(v["xy"][i]+["E"]),
             (first, tuple(map(Q,v["other"])))[i]) for i in range(2)]
    assert distance(p,q) == (tau,tau) == (Q(9,50),)*2
    lo, hi = spatial((Q(0), Q(0)), (Q(1), Q(0)))
    assert lo*lo < Q(1,2) < hi*hi
    assert group("AB",{("A","B"):(tau,tau)}) == [("A","B")]
    bounds = {tuple(k):(Q(d),Q(d)) for k,d in v["bridge"].items()}
    for perm in permutations("ABC"):
        assert group(perm,bounds) == [("A","B"),("C",)]
        for key in bounds:
            assert group(perm,{k:d for k,d in bounds.items() if k != key}) == "UNSCANNED"
    for ab in [(Q("0.11"),Q("0.15")), (Q("0.14"),Q("0.14")+Q("0.001"))]:
        assert group("ABC",{**bounds, ("A","B"):ab}) == "UNCERTAIN"
    assert group("ABC",{**bounds, ("A","B"):(Q("0.14"),)*2}) == [("A","B"),("C",)]
    assert group("ABC",{**bounds, ("A","B"):(Q("0.15"),)*2}) == [("A",),("B","C")]
    assert group("AB",{("A","B"):(tau-Q("0.001"),tau+Q("0.001"))}) == "UNCERTAIN"
    a = h["activity"]
    def busy(k):
        return set().union(*(set(range(l,r)) for l,r in a[k])) & set(range(*a["common"]))
    assert (len(busy("a")),len(busy("b")),len(busy("a") & busy("b")),
            len(busy("a") & busy("replacement"))) == (40,25,10,0)
    m = h["pressure"]
    assert [(l-m["arrive"][1], r-m["arrive"][0]) for l,r in m["recover"]] == [(2,13),(-8,3)]
    assert [gain-sum(costs) for gain,*costs in m["net"]] == [25,-5]
    assert [40 <= t <= 45 and used for t,used in [(43,True),(43,False),(46,True)]] == [True,False,False]
    counts = [sum(Q(n,k)*v[i] for n,k,*v in h["audit"]) for i in range(3)]
    assert counts == [18,22,10] and Q(10,100) != Q(10,30)
    print("H E-H: prefix 0 / full 1/5; garrison", *first, "distance",tau,
          "6 permutations / 18 missing pairs; overlap 10 / 0; weighted FN 22/40")


def supplement_checks():
    a,b,c,d = ("EY-01","EY-02","EY-03","EY-04")
    original = source["rows"]
    rows = supplement_rows()
    note = supplement_handoff(rows)
    assert fingerprint(note) == "554b696a98b41314d6c373435e35789bea6c9f390cf862fc1da4114be517f099"
    assert note["status"] == "AWAIT_RECHECK" and note["name"] is None
    assert note["members"] == [a,b,d] and note["negative"] == [c] and note["unknown"] == []
    assert [note[k] for k in ("representative","edge","counter")] == [d,a,b]
    assert note["outcomeUnknown"] == [d] and note["outcomes"] == {
        a:"delivered", b:"intercepted", d:"unknown"}
    assert note["farthest"] == [[a,b]] and note["nearestOutside"] == [[b,c]]
    assert {k:Q(v)*250 for k,v in note["sums"].items()} == {a:19,b:11,d:10}
    assert {k:Q(v)*500 for k,v in note["distances"].items()} == {
        a+"/"+b:20,a+"/"+c:165,a+"/"+d:18,b+"/"+c:145,b+"/"+d:2,c+"/"+d:147}
    for order in permutations(rows):
        assert verify_supplement(order,note) and handoff(order) is None
    assert not verify_supplement(original,note) and not verify_supplement(rows,source["handoff"])
    assert not verify_package(dict(source,rows=rows,handoff=note),model)
    assert not verify_bundle(rows,model)
    assert packet(rows)["rows"][3][2:4] == ["gate",[8500,9000,1]]
    assert not verify_supplement(None,None) and supplement_handoff(rows[:3]) is None
    assert supplement_handoff([*rows[:3],rows[2]]) is None
    # Receipt without direction changes the mechanism only. Direction alone changes shape.
    for receipt,direction in ((False,False),(True,False),(False,True)):
        trial = deepcopy(rows)
        if not receipt:
            trial[-1]["c0"].update(receipt=None,risk=None)
        if not direction:
            trial[-1]["c1"]["xy"][-1] = None
        facts, clusters, _, missing = discover(trial)
        assert facts[d]["early"] == ("YES" if receipt else "UNKNOWN")
        assert clusters == ([(a,b,d),(c,)] if direction else [(a,b),(c,)])
        assert missing == ([] if direction else [d])
        assert supplement_handoff(trial) is None
    for member,layer,field,value in ((3,"c0","risk","other"),(3,"c0","receipt",[8500,9000,True]),
            (3,"c0","receipt",[8500,10001,1]),(3,"c1","xy",[18,18,100,100,"W"]),
            (2,"c0","task","line"),(1,"c2","at",30001)):
        trial = deepcopy(rows)
        trial[member][layer][field] = value
        assert supplement_handoff(trial) is None and handoff(trial) is None
    for i,j in combinations(range(4),2):
        trial = deepcopy(rows)
        trial[i]["group"] = trial[j]["group"]
        assert supplement_handoff(trial) is None
    # Reassign the three distinct member endpoints. Ranking cannot use them.
    members = (0,1,3)
    for order in permutations(members):
        trial = deepcopy(rows)
        for i,j in zip(members,order):
            trial[i]["c2"] = rows[j]["c2"]
        assert discover(trial) == discover(rows)
        assert verify_supplement(trial,note) == (order == members)
    for field in note:
        bad = deepcopy(note)
        del bad[field]
        assert not verify_supplement(rows,bad)
    for k,v in (("representative",b),("edge",b),("counter",a),("slot",True),
            ("draft","ER02@1"),("status","PROPOSE_ONLY"),("outcomeUnknown",[]),
            ("sourceDigest",supplement_prefix),("prefixDigest",supplement_full)):
        assert not verify_supplement(rows,dict(note,**{k:v}))
    assert not verify_supplement(rows,dict(note,model=model))
    assert handoff(original) == source["handoff"] and verify_package(source,model)
    print("Early-1S: 24 orders, 6 distances, totals 19/11/10 over 250, representative 04, "
          "edge 01, counter 02, member outcome 04 unknown; 6 endpoint orders,",
          len(note),"field omissions rejected")


def check():
    rows = source["rows"]
    facts, sets, edges, missing = discover(rows)
    assert handoff(rows) == source["handoff"]
    assert list(edges.values()) == [(Q("0.04"),)*2, (Q("0.33"),)*2, (Q("0.29"),)*2]
    assert missing == ["EY-04"] and sets == [("EY-01","EY-02"),("EY-03",)]
    assert all(handoff(p) == source["handoff"] for p in permutations(rows))
    assert handoff([rows[0],dict(rows[1],group="g01"),*rows[2:]]) is None
    assert handoff(rows[:3]) is None
    for key in ("group","match"):
        assert handoff([dict(rows[0],**{key:""}),*rows[1:]]) is None
    hidden = [dict(r,c2={"result":"unknown","at":None}) for r in rows]
    assert discover(hidden) == discover(rows) and handoff(hidden) is None
    supplement_checks()
    def evaluate(a=None,b=None):
        r = deepcopy(rows[0])
        r["c0"].update(a or {})
        r["c1"].update(b or {})
        return judge(prefix(r))
    assert evaluate({"receipt":None})["eligible"] == "UNKNOWN"
    assert evaluate({"receipt":None,"task":"gather"})["early"] == "NO"
    assert evaluate({"receipt":[8000,10001,1]})["early"] == "UNKNOWN"
    for seq, answer in ((1,"YES"),(None,"UNKNOWN"),(3,"NO")):
        assert evaluate({"receipt":[9000,c0,seq]}, {"order":c0,"start":[c0,c0,2]})["early"] == answer
    assert evaluate(b={"start":[c1,c1,2]})["early"] == "YES"
    assert evaluate(b={"start":[c1+1,c1+1,2]})["early"] == "UNKNOWN"
    assert evaluate(b={"start":None,"scan":"GAP"})["early"] == "UNKNOWN"
    assert evaluate(b={"start":None,"scan":"FULL"})["early"] == "UNKNOWN"
    assert evaluate(b={"start":None,"scan":"FULL","empty":True})["early"] == "NO"
    assert evaluate(b={"start":None,"scan":"GAP","empty":True})["early"] == "UNKNOWN"
    assert evaluate(b={"start":[12000,20001,2]}) == evaluate(b={"start":None})
    assert evaluate(b={"empty":True})["early"] == "UNKNOWN"
    assert evaluate(b={"order":12001})["early"] == "UNKNOWN"
    for invalid in [dict(whole=1),dict(order=True),dict(start=[True,12000,2]),dict(empty=1)]:
        try:
            evaluate(b=invalid)
        except ValueError:
            continue
        raise AssertionError("accepted improper type")
    assert evaluate(b={"start":[c1,c1+1,2],"scan":"GAP"})["early"] == "UNKNOWN"
    assert evaluate(b={"scan":"GAP"})["early"] == "YES"
    closed = {"open":False,"trapped":True,"close":[10200,10500,1]}
    assert evaluate(b=closed) == dict(eligible="YES",early="NO",block="YES")
    assert evaluate(b=dict(closed,open=None)) == dict(eligible="YES",early="NO",block="YES")
    assert evaluate(b=dict(closed,open=None,close=[10200,12500,1])) == dict(eligible="YES",early="NO",block="NO")
    assert evaluate(b=dict(closed, close=None))["block"] == "UNKNOWN"
    assert evaluate(b=dict(closed, open=True))["early"] == "UNKNOWN"
    assert evaluate(b={"open":None,"trapped":None})["early"] == "UNKNOWN"
    print("R-EARLY:", facts, "D:", *[str(v[0]) for v in edges.values()], "24 permutations")
    assert packet(rows) == packet(hidden) == model["prompt"]
    assert verify_model(rows,model["prompt"],model["reply"])
    assert verify_model(hidden,model["prompt"],model["reply"])
    assert not verify_model([dict(rows[0],group=""),*rows[1:]],model["prompt"],model["reply"])
    for wrong in [dict(model["reply"],support=["p","p"]),dict(model["reply"],support=["p","s"]),
                  dict(model["reply"],exclude=[]),dict(model["reply"],result="delivered"),
                  dict(model["reply"],mode="APPROVE")]:
        assert not verify_model(rows, model["prompt"], wrong)
    assert not verify_model(rows,dict(model["prompt"],result="delivered"),model["reply"])
    assert not verify_model(supplement_rows(),model["prompt"],model["reply"])
    wrong = deepcopy(model["prompt"])
    wrong["rows"][0][4] = 1
    assert not verify_model(rows,wrong,model["reply"])
    print("Model fixture: c1 projection stable, 9 mutations rejected; zero live calls")
    request = source["request"]
    norm = respond(request)
    assert norm["status"] == 200 and norm["data"]["counter"] == "EY-02"
    before = dict(request,key="prefix-test",body=dict(request["body"],includeOutcome=False))
    assert "counter" not in respond(before, outcome_auth=False)["data"]
    assert respond(request, replay=request) == norm
    assert respond(dict(request,key="pending-test"), pending=True)["status"] == 202
    assert respond(dict(request,key="scan-test"), scans=False)["data"]["cluster"] is None
    for key in (True, [], "    "):
        err = respond(dict(request,key=key))
        assert err["status"] == 422 and err["key"] is None
    assert respond(dict(request,body=True),outcome_auth=False)["status"] == 403
    assert respond(request,auth=1)["status"] == 403
    for k,v in (("cut",-1),("mask","2100"),("tau","???"),("tau","9/0"),("tau","2/1")):
        assert respond(dict(request,body=dict(request["body"],**{k:v})))["status"] == 422
    assert respond(request,restored=True)["status"] == 403
    restored = dict(request,key="read-R",snapshot="Early-1R")
    assert respond(restored)["status"] == 409
    again = respond(restored,restored=True)
    assert again["snapshot"] == "Early-1R" and again["data"]["status"] == "AWAIT_RECHECK"
    assert again["data"] == dict(norm["data"],status="AWAIT_RECHECK")
    for bad, args, expected in [
        (request, {"replay":before},409),(request,{"outcome_auth":False},403),
        (request,{"active":False},410),(request,{"active":False,"auth":False},403),
        (request,{"auth":False,"replay":request},403),
        (dict(request,snapshot="old"),{},403),(dict(request,body=dict(request["body"],cut=True)),{},422)]:
        err = respond(bad, **args)
        assert err["status"] == expected and err["snapshot"] is err["data"] is None
    print("Read fixture:", json.dumps(norm,ensure_ascii=False,separators=(",",":")))
    audit_rows = source["audit"]
    out = audit(audit_rows)
    assert out == (4,8,4,1,1,2,Q(2,3),Q(1,2))
    w = audit_rows[0]
    assert match_window(w["ref"],w["pred"]) == (("a","j",1),("b","i",1))
    assert audit(audit_rows,{})[-2:] == (None,None)
    assert audit(audit_rows,{"W3":1})[-2:] == (1,None)
    print("R-AUDIT weighted TP FN FP unjudged-windows pending-calls unscanned-windows FN-rate FP-share:",*out)
    audit_frame_checks()
    revision_checks()
    closure_checks()
    passage_checks()
    authorization_checks()
    retired_read_checks()
    historical()


if __name__ == "__main__":
    check()
