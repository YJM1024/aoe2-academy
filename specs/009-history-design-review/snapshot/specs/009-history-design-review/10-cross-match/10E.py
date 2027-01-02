"""009 r1 T030. Finite protocol witnesses. Nothing here approves an actual release."""
import json
import runpy
from copy import deepcopy
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
from math import ceil
from pathlib import Path

K = Path(__file__).resolve().parent
D = json.loads((K / "10E.json").read_text(encoding="utf-8"))
REGISTERED = deepcopy(D)
C = runpy.run_path(str(K / "10C.py"))
F = runpy.run_path(str(K / "10F.py"))
R = D["registration"]
V = D["sealedSets"]["holdout"]
M = D["sealedSets"]["monitor"]
G = R["thresholds"]


def digest(x):
    return sha256(F["canon"](x).encode()).hexdigest()


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def referenced_inputs(d,frames):
    codes = {code for frame in frames.values() for code in frame[1:]}
    require(all(type(code) is str and code in d["inputs"] for code in codes),"missing-prototype")
    return {code:d["inputs"][code] for code in sorted(codes)}


def admission_data(d):
    """J8 can read K/V and the identity register. Do not even inspect the M observations."""
    try:
        sets = REGISTERED["sealedSets"]
        known = sets["calibration"]+sets["holdout"]
        later = sets["monitor"]
        require(set(d["registry"])==set(known+later) and set(d["monitorPlan"])==set(later),
                "wrong-population")
        require(d["registryFields"]==["origin","series","party","opposition","source","clockDeltas"],
                "registry-schema")
        frames = {g:d["frames"][g] for g in known}
        registry,used = {},set()
        for g in known+later:
            r = d["registry"][g]
            require(type(r) is list and len(r)>=5,"missing-identity")
            # The sixth field is an observed time series. It need not exist yet.
            registry[g] = r[:5] if g in later else r
            for kind,value in zip(("origin","series","person","person","source"),r[:5]):
                require(type(value) is str and value.strip() and (kind,value) not in used,"linked")
                used.add((kind,value))
        return dict(registry=registry,frames=frames,inputs=referenced_inputs(d,frames),
                    registryFields=d["registryFields"],monitorPlan=d["monitorPlan"],prefixFields=d["prefixFields"],
                    guard={k:d["guard"][k] for k in ("cap","p95_ms","timeout","count")})
    except (KeyError,TypeError,IndexError,AttributeError) as exc:
        raise ValueError("admission-input") from exc


def monitoring_data(d):
    """J9 additionally checks each actual M slot, including the encoding used to produce it."""
    try:
        plan = d["monitorPlan"]
        require(set(d["frames"])==set(d["registry"]),"monitor-groups")
        frames = {g:d["frames"][g] for g in M}
        registry = {g:d["registry"][g] for g in M}
        for g,frame in frames.items():
            require(type(frame) is list and len(frame)==plan[g]["windows"]+1
                    and frame[0]==plan[g]["stratum"],"monitor-frame")
            row = registry[g]
            require(type(row) is list and len(row)==6 and type(row[5]) is list
                    and len(row[5])==plan[g]["windows"] and all(natural(t) for t in row[5]),
                    "monitor-clock")
        return dict(registry=registry,frames=frames,inputs=referenced_inputs(d,frames),
                    monitorPlan=plan,prefixFields=d["prefixFields"])
    except (KeyError,TypeError,IndexError,AttributeError) as exc:
        raise ValueError("monitor-input") from exc


def expand(d):
    """Independent series with a compact encoding of the teaching prefixes."""
    rows, seen, ids = {}, set(), set()
    for group, (opponent, *items) in d["frames"].items():
        origin, series, side, other, source, deltas = d["registry"][group]
        for kind, value in zip(["origin","series","person","person","source"],
                               [origin,series,side,other,source]):
            require(value and (kind, value) not in ids, "linked")
            ids.add((kind, value))
        require(len(items) == len(deltas) == 6, "frame")
        for n, (code, change) in enumerate(zip(items, deltas), 1):
            unit = f"{group}-{n}"
            x = dict(zip(d["prefixFields"], deepcopy(d["inputs"][code]), strict=True))
            if x["receipt"] is not None:
                x["receipt"][0] -= change
            elif x["start"] is not None:
                x["start"][0] -= change
                x["start"][1] -= change
            c0 = dict(task=x["task"], receipt=x["receipt"], risk=x["risk"],
                      open=x["open0"], ready=x["ready0"], outer=x["outer0"])
            c1 = dict(order=None, start=x["start"], open=x["open1"], trapped=x["trapped"],
                      close=x["close"], whole=x["whole"], outer=x["outer1"], scan=x["scan"],
                      xy=None, empty=code == "x05")
            row = dict(match=f"{origin}/{n}", item=f"{source}/{n}", group=group,
                       series=series, actor=side, opposition=other, stratum=opponent, c0=c0, c1=c1)
            stamp = digest(C["prefix"](row))
            require(stamp not in seen, "same-prefix-needs-origin-check")
            seen.add(stamp)
            rows[unit] = row
    return rows


def isolate(d, handoff):
    s, reg = d["sealedSets"], d["registration"]
    require(C["verify_package"](C["source"], C["model"]), "C-package")
    verified = C["handoff"](C["source"]["rows"])
    require(verified and digest(verified) == digest(handoff) == digest(C["source"]["handoff"]),
            "C-handoff-drift")
    names = sum((s[k] for k in ("discovery","additional_exposures","calibration","holdout","monitor")), [])
    require(len(set(names)) == len(names) and s["disjoint"] is True and s["identityEvidence"]
            and not (s["unknownLinks"] or s["shared"] or s["earlyReaders"]), "exposure")
    require(s["discovery"] == handoff["exposed"] and handoff["status"] == "PROPOSE_ONLY"
            and handoff["relation"] == "ADJACENT_HYPOTHESIS" and handoff["draft"] == "ER02@1"
            and handoff["parent"] == "BLOCK@1" and handoff["counter"] in handoff["members"]
            and len({handoff["groups"][k] for k in handoff["members"]}) >= 2, "proposal")
    require(set(s["holdout"]) == set(d["blind"])
            and set(s["calibration"]) == set(d["calibration"])
            and set(s["calibration"]+s["holdout"]+s["monitor"])==set(d["registry"]),"incomplete")
    roles = reg["roles"]
    voters = roles["labels"] + [roles[k] for k in ("arbiter","author","reviewer","publisher","monitor")]
    require(len(voters) == len(set(voters)) == 7, "self-review")
    ts = reg["times"]
    stages = "registration calibration freeze blind_a blind_b arbitrate predict reveal evaluate now lease expiry".split()
    times = [ts[t] for t in stages]
    require(times == sorted(set(times)), "chronology")
    require(reg["thresholds"] == G and reg["limits"] == R["limits"], "unregistered")
    current = admission_data(d)
    require(digest(current)==digest(admission_data(REGISTERED)),"protocol-drift")
    for key in ("registration","sealedSets","old","edits","order","calibration"):
        require(digest(d[key]) == digest(REGISTERED[key]), "protocol-drift")
    return expand(current)


def labels(d, subset, state=None):
    """Open exactly one domain. Validate both independent originals before looking at a dispute."""
    try:
        require(subset in ("blind","monitorBlind"),"vote-scope")
        later = subset=="monitorBlind"
        phase = "monitor" if later else "holdout"
        book = "monitorVotes" if later else "validationVotes"
        rulings = "monitorRuling" if later else "ruling"
        groups = sorted(REGISTERED["sealedSets"][phase])
        ballots,packet = d[subset],d[book]
        roles = d["registration"]["roles"]
        require(type(ballots) is dict and set(ballots)==set(groups) and type(packet) is dict
                and roles["labels"]==["a","b"] and roles["arbiter"]=="c"
                and digest(roles)==digest(REGISTERED["registration"]["roles"]),"vote-members")
        # Neither a missing vote nor a symbol outside the protocol can be repaired by adjudication.
        for pair in ballots.values():
            require(type(pair) is list and len(pair)==2
                    and all(type(v) is str and len(v)==6 and set(v)<=set("BENZU") for v in pair),
                    "bad-label")
        header,stamps = packet["header"],packet["originals"]
        require(type(header) is dict and type(stamps) is list and len(stamps)==2,"ballot-record")
        sequence = "available blind_a blind_b arbitrate predict reveal evaluate".split()
        ts = header["times"]
        clocks = [ts[k] for k in sequence]
        require(type(ts) is dict and set(ts)==set(sequence) and all(natural(t) for t in clocks)
                and clocks==sorted(set(clocks)),"vote-clock")
        if later:
            require(state is not None and "alarm" in state and recovery_context(state),"monitor-not-ready")
            anchor = start_time(state)
            require(natural(anchor) and clocks[0]>0 and clocks[-1]==R["policy"]["window_ms"]
                    and anchor+clocks[-1]==state["alarm"]["observed"]<=state["now_ms"],"monitor-time")
        else:
            t = d["registration"]["times"]
            require(t["freeze"]<ts["available"] and clocks[1:]==[t[k] for k in sequence[1:]]
                    and clocks[-1]<t["now"],"validation-time")
        expected = dict(protocol="ER05/1",study="R-EARLY",rev="V2",snapshot="Early-3" if later else "Early-2",
                        phase=phase,watermark=3 if later else 2,round=1,grant=1,
                        clock="r8+ms" if later else "UTC_ms",times=ts)
        require(digest(header)==digest(expected),"ballot-domain")
        rows = expand(monitoring_data(d) if later else admission_data(d))
        ids = [f"{group}-{i}" for group in groups for i in range(1,7)]
        source = digest([[u,rows[u]] for u in ids])
        require(packet["source"]==source,"vote-source")
        for index,actor in enumerate(roles["labels"]):
            original = dict(id=("M-" if later else "V-")+actor,by=actor,at=clocks[index+1])
            seal = digest([header,source,original,[[g,ballots[g][index]] for g in groups]])
            require(digest(stamps[index])==digest(dict(original,seal=seal)),"original-vote")
        require(digest(packet)==digest(REGISTERED[book]),"unregistered-vote")
        pairs = {f"{g}-{i}":pair for g in groups for i,pair in enumerate(zip(*ballots[g]),1)}
        disputed = {u for u,(a,b) in pairs.items() if a!=b}
        ruled = d[rulings]
        require(type(ruled) is dict and set(ruled)==disputed
                and disputed==(set() if later else {"V1-3"}),"dispute-set")
        answers = {u:a for u,(a,b) in pairs.items() if a==b}
        for unit in disputed:
            # Only the registered endpoint disagreement has an independent ruling in this exercise.
            row = rows[unit]
            prefix = C["prefix"](row)
            receipt,start = prefix["c0"]["receipt"],prefix["c1"]["start"]
            c0,c1,_ = d["registration"]["scope"]["cuts"]
            require(pairs[unit]==("E","U") and d["frames"]["V1"][3]=="x10"
                    and receipt==[c0,c0,1] and start==[c1,c1,2] and c1==20000
                    and not C["conflicts"](prefix) and C["judge"](prefix)["early"]=="YES","ruling-witness")
            proof = dict(by=roles["arbiter"],at=ts["arbitrate"],result="E",
                         basis=f"x10.start[0]={c1} inclusive",snapshot=header["snapshot"],
                         round=header["round"],unit=unit,match=row["match"],source=row["item"],
                         window=1,root="r",prefix=digest(prefix),
                         votes=[[stamp["id"],v] for stamp,v in zip(stamps,pairs[unit])])
            require(digest(ruled[unit])==digest(proof),"unresolved")
            answers[unit] = proof["result"]
        return answers
    except (KeyError,IndexError,TypeError,AttributeError,OverflowError) as exc:
        raise ValueError("invalid-vote-packet") from exc


def classify(prefix, early):
    # Keep the whole window on hold even when one hypothesis has an independent veto.
    if C["conflicts"](prefix):
        return "U"
    outcome = C["judge"](prefix)
    if outcome["block"] == "YES":
        return "B"
    if early and outcome["early"] == "YES":
        return "E"
    if outcome["block"] == "UNKNOWN" or early and outcome["early"] == "UNKNOWN":
        return "U"
    a,b = prefix["c0"],prefix["c1"]
    # The baseline's existing risk-evidence queue accepts equivalent physical proofs.
    # A launch before closure within the c0 tick need not be open at the end of c0.
    if (not early and a["task"]=="line" and b["start"] and b["whole"] is True
            and C["passage"](prefix) is True and not C["closed_at_cut"](prefix)):
        if a["risk"] is None or C["prior"](a["receipt"], b["start"]) is None:
            return "U"
    return "Z" if b["start"] is None and b["scan"]=="FULL" and b["empty"] is True else "N"


def predict(rows, groups, early):
    return {u:classify(C["prefix"](r), early) for u,r in rows.items() if r["group"] in groups}


def tally(pred, ref, groups):
    # Here each window has at most one target, distinct anchors, pi=1, exact semantic match.
    targets = [(f"{g}-{i}", ref[f"{g}-{i}"]) for g in groups for i in range(1,7)]
    pairs = [(label, pred.get(key, "-")) for key,label in targets]
    pos = set("BE")
    tp = sum(a == b and a in pos for a,b in pairs)
    fp = sum(a != b and b in pos and a != "U" for a,b in pairs)
    fn = sum(a in pos for a,b in pairs) - tp
    return dict(total=len(pairs),groups=len(groups),tp=tp,fp=fp,fn=fn,
                early=pairs.count(("E","E")),block=pairs.count(("B","B")),
                unknown=sum(b=="U" for a,b in pairs),unlabeled=sum(a=="U" for a,b in pairs),
                gaps=sum(b=="-" for a,b in pairs),duplicates=0,empty=sum(a=="Z" for a,b in pairs),
                unsupported=sum(a=="U" and b in pos for a,b in pairs))


def rates(x):
    require(x["tp"]+x["fn"] and x["tp"]+x["fp"] and x["total"], "no-denominator")
    return (Q(x["tp"], x["tp"]+x["fn"]), Q(x["fp"], x["tp"]+x["fp"]),
            Q(x["unknown"], x["total"]))


def aligned(old, new, ref, groups):
    a,b = tally(old, ref, groups), tally(new, ref, groups)
    y,z = rates(a),rates(b)
    return y + z + tuple(t-s for s,t in zip(y,z))


def interval(samples):
    def quant(row, p):
        return str(sorted(row)[ceil(Q(len(row)*p,100))-1])
    return [[quant(col,p) for p in G["quantiles"]] for col in zip(*samples)]


def semantic_errors(rows, old, new, ref, groups):
    """Do not let favourable ratios erase contra-evidence, missing facts or empty scans."""
    errors = []
    for g in groups:
        for i in range(1,7):
            u = f"{g}-{i}"
            p = C["prefix"](rows[u])
            a,b = p["c0"],p["c1"]
            known = ref[u]
            negative = known in {"N","U","Z"}
            if C["conflicts"](p):
                errors.append(u+":conflict")
            if negative and not (old[u] == new[u] == known == classify(p,True) == classify(p,False)):
                errors.append(u+":lost-state")
            if not negative and (new[u]=="Z" or old[u]=="Z" or known not in {"E","B"}):
                errors.append(u+":wrong-state")
            if (b["start"] is None and b["scan"]=="FULL" and b["empty"] is True) != (known=="Z"):
                errors.append(u+":empty-proof")
            if a["task"]=="gather" and known!="N":
                errors.append(u+":wrong-task")
            if u=="V3-4" and (known!="U" or C["prior"](a["receipt"],b["start"]) is not None):
                errors.append(u+":order")
            if u in ("V1-2","V1-3","V4-4") and not (known==new[u]==classify(p,True)=="E"):
                errors.append(u+":lost-case")
    return errors


def outcomes(rows, predictions, reference):
    """The exercise fixes the required positive and two counterexamples before scoring."""
    expected = {"V1-2":"delivered","V1-3":"intercepted","V4-4":"intercepted"}
    targets = D.get("resultWitnesses")
    if not isinstance(targets,dict) or set(targets)!=set(expected) or D.get("after")!=expected:
        return False
    for u,kind in expected.items():
        t = targets[u]
        row = rows[u]
        if not isinstance(t,dict) or type(t.get("at")) is not int or not 20000<t["at"]<=40000:
            return False
        if t != dict(match=row["match"],source=row["item"],root="r",at=t["at"],status=kind):
            return False
        if not (predictions[u] == reference[u] == classify(C["prefix"](row),True) == "E"):
            return False
    return digest(targets)==digest(REGISTERED["resultWitnesses"])


def compare(rows, old, new, ref, groups):
    require(set(new) == set(old) == set(ref), "missing-or-extra")
    by = {h:[g for g in groups if rows[g+"-1"]["stratum"] == h] for h in R["scope"]["opponents"]}
    require(sum(map(len,by.values())) == len(groups) and
            all(len(z)==G["groups_per_stratum"] for z in by.values()), "strata")
    pools = [list(product(z, repeat=len(z))) for z in by.values()]
    work = list(zip(by.keys(), by.values(), pools)) + [
        ("both",groups,[a+b for a,b in product(*pools)])]
    result = {}
    for key,z,replicates in work:
        a,b = tally(old,ref,z),tally(new,ref,z)
        band = interval([aligned(old,new,ref,s) for s in replicates])
        ok = (Q(band[3][0]) >= Q(G["min_recall"]) and Q(band[4][1]) <= Q(G["max_false"])
              and Q(band[5][1]) <= Q(G["max_unknown"]) and Q(band[6][0]) >= Q(G["min_delta"])
              and Q(band[7][1]) <= 0 and b["early"] >= G["minimum_adjacent"]
              and b["block"] >= G["minimum_block"] and b["duplicates"] <= G["max_duplicates"]
              and Q(b["total"]-b["unlabeled"],b["total"]) >= Q(G["min_ref"])
              and not (b["gaps"] or b["unsupported"]) and b["empty"] > 0)
        problems = semantic_errors(rows,old,new,ref,z)
        if key=="both" and not outcomes(rows,new,ref):
            problems.append("counterevidence")
        result[key] = dict(old=a,new=b,bands=band,n=len(replicates),ok=ok and not problems,errors=problems)
    return result


def manifest(d, edits):
    out = deepcopy(d["old"])
    if edits:
        out["definitions"].update({k:d["edits"][k] for k in edits})
        out["revision"] = "8" if list(edits) == d["order"] else "trial/" + "+".join(edits)
        out["dependencies"] = digest([d["old"]["dependencies"],out["definitions"],"rule-bank@2"])
    return out


def probes(edits, prior):
    # Companion test, never part of the unseen set. New inputs are from the prior only.
    slack = prior["deadline_ms"] - max(prior["delivered_ms"],prior["release_ms"]) - prior["travel_ms"]
    duration = [41000,49000]
    budget = prior["deadline_ms"] - max(prior["delivered_ms"],prior["release_ms"])
    residual = [budget-max(duration),budget-min(duration)]
    answers = [{"id":"a","refs":["E06.a"]},{"id":"b","refs":["late"]}]
    clean = [a["id"] for a in answers if set(a["refs"]) <= set(prior["evidence"])]
    return dict(slack_ms=slack if "feature" in edits else None,
                question=(prior["route"] if slack>=0 and prior["guaranteed"] else None)
                          if "dimension" in edits else "record",
                route=("prefix" if prior["evidence"] else "supplement") if "strategy" in edits else "manual",
                uncertain=residual if "method" in edits else "defer",
                accepted=clean if "executor" in edits or len(clean)==len(answers) else [])


def experiments(rows,ref,prior):
    order = D["order"]
    variants = [("base",[])] + [("s"+str(i+1),[k]) for i,k in enumerate(order)] + [
        ("c"+str(i),order[:i]) for i in range(1,len(order)+1)] + [("whole",order)]
    records = {}
    for name, edits in variants:
        predictions = predict(rows,V,"template" in edits)
        records[name] = dict(manifest=digest(manifest(D,edits)),probe=probes(edits,prior),
                             performance=bill("shadow" if "executor" in edits else "baseline"),
                             scores=tally(predictions,ref,V),answers=digest(predictions))
    require(records["c6"] == records["whole"], "whole")
    return records


def bill(name):
    p = D["performance"][name]
    expected = 12 if name in ("alarm","restore") else 36
    require(type(p) is dict and (set(p)=={"elapsed","fixed","each","retry"}
            or name=="alarm" and set(p)=={"elapsed","fixed","each","retry","timeout"}
            and natural(p["timeout"]) and p["timeout"]==0)
            and all(type(p[k]) is int and p[k]>=0 for k in ("fixed","each","retry"))
            and type(p["elapsed"]) is list and all(type(row) is list and len(row)==2
            and type(row[0]) is int and row[0]>=0 and type(row[1]) is int and row[1]>0
            for row in p["elapsed"]) and sum(x[1] for x in p["elapsed"])==expected,
            "performance-incomplete")
    ms = sorted([ms for ms,count in p["elapsed"] for _ in range(count)])
    n = len(ms)
    def rank(q):
        return ms[ceil(Q(n*q,100))-1]
    cap = R["limits"]["cap"]
    return (dict(unit="edu",net=p["fixed"]+n*p["each"]+p["retry"],held=0,cap=cap),
            dict(p50_ms=rank(50),p95_ms=rank(95),timeout=0,total=n))


def coverage(catalogue, votes):
    return len({key for key,state in votes if key in catalogue and state=="verified"}),len(set(catalogue))


def initial(ids, valid):
    return len(set(ids) & set(valid)),len(set(ids))


def initial_receipts(rows, roots, catalog, restore=False):
    """The inventory is a separate, fixed input. Absence is never inferred as a receipt."""
    expected = dict(protocol="O0/1",executor="frozen@1",study="R-EARLY",rev="V2",snapshot="Early-2",
                    grant=1,purpose="study",build="G1",facts="fv1",cut=20000,tenant="academy",
                    actor="U",slot=1,receiptScope="verified-simulation-only")
    if restore:
        expected.update(snapshot="Early-3",job="J9",watermark=3)
    if (not isinstance(catalog,dict) or digest(catalog.get("binding")) != digest(expected)
            or catalog.get("fields") != ["unit","match","source","receipt","review","prefix"]
            or not isinstance(catalog.get("items"),list)):
        return {}
    valid,bad = {},set()
    for item in catalog["items"]:
        if not isinstance(item,list) or len(item)!=6 or not all(isinstance(v,str) for v in item):
            return {}
        unit,match,source,token,review,stamp = item
        if unit not in roots:
            return {}
        r = rows[unit]
        p = C["prefix"](r)
        trigger = p["c0"]["receipt"]
        reason = ("NEED_RECEIPT" if trigger is None else
                  "NEED_ORDER" if C["prior"](trigger,p["c1"]["start"]) is None else "OBSERVED")
        if (match != r["match"] or source != r["item"] or token != ("j9/o0/" if restore else "o0/")+unit
                or review != reason or stamp != digest(p)):
            bad.add(unit)
        else:
            valid[unit] = item
    return {u:v for u,v in valid.items() if u not in bad}


def shadow(undo, output, skip=()):
    """Full and partial replay agree on the projected answer and the evidence used."""
    groups = M if undo else V
    batch = monitoring_data(D) if undo else admission_data(D)
    rows = {u:r for u,r in expand(batch).items() if r["group"] in groups}
    def project(row, early):
        p = C["prefix"](row)
        answer = classify(p, early)
        rules = ["BLOCK@1"]
        if early and p["c0"]["task"] != "gather" and answer != "B":
            rules.append("EARLY@1")
        return dict(match=row["match"], item=row["item"],series=row["series"],rules=rules,
                    proof=digest(p),empty=p["c1"]["empty"],answer=answer)
    partial = {u:project(r,undo) for u,r in rows.items()}
    work = {u for u,v in partial.items() if rows[u]["c0"]["task"]!="gather" and v["answer"]!="B"}
    for u in sorted(work-set(skip)):
        partial[u] = project(rows[u],not undo)
    full = {u:project(r,not undo) for u,r in rows.items()}
    return dict(n=len(work), equal=partial==full and output=={u:v["answer"] for u,v in full.items()},
                complete=not (set(skip)&work), proof=digest([full,partial,sorted(work)]))


def receipt(name, before, after, scope, ev, output, until):
    undo = name == "restore"
    proof = shadow(undo, output)
    cost,latency = bill(name)
    require(len(output)==latency["total"],"billing-denominator")
    binding = dict(job="J9" if undo else "J8",study=R["study"],rev=R["rev"],
                   snapshot="Early-3" if undo else "Early-2",prior=digest(before),
                   candidate=digest(after),scope=digest(scope),watermark=3 if undo else 2,
                   grant=1,receiptSet=digest([ev,output,D["performance"][name],proof]),
                   validUntil=until,cost=cost,latency=latency,equal=proof["equal"],
                   complete=proof["complete"],gaps=[],blocked=[])
    return binding, deepcopy(binding)


def admission_inputs():
    # Only frozen proposal and evaluation sources, never the later M votes or J9 receipts.
    keys = ("registration sealedSets calibration blind validationVotes ruling "
            "old edits order o0 after resultWitnesses").split()
    plan = dict(admission_data(D),**{k:D.get(k) for k in keys})
    prior = json.loads((K.parent/"09-ai-review"/"outbound.json").read_text(encoding="utf-8"))["response"]
    code = digest([(K/f).read_text(encoding="utf-8") for f in ("10C.md","10C.py","10E.py","10F.py")])
    return digest([plan,prior,code,C["source"],C["model"],
                   D["performance"]["baseline"],D["performance"]["shadow"]]),code


def exercise(o0=None):
    h = C["source"]["handoff"]
    rows = isolate(D,h)
    prior = json.loads((K.parent/"09-ai-review"/"outbound.json").read_text())["response"]["row"]["prior"]
    calibration = predict(rows,D["sealedSets"]["calibration"],True)
    require(all("".join(calibration[f"{g}-{i}"] for i in range(1,7)) == vals
                for g,vals in D["calibration"].items()), "calibration")
    old, new = manifest(D, []),manifest(D, D["order"])
    base, pred = predict(rows,V,False),predict(rows,V,True)
    ref = labels(D,"blind")
    tests = experiments(rows,ref,prior)
    comparison = compare(rows,base,pred,ref,V)
    roots = [u for u in pred if rows[u]["c1"]["start"] is not None]
    inventory = D["o0"] if o0 is None else o0
    valid = initial_receipts(rows,roots,inventory)
    actual = {u for u,y in pred.items() if y in "BE"}
    required = {u for u,y in ref.items() if y in "BE"}
    checked = {u for u in actual if ref[u] == pred[u] and rows[u]["item"] and rows[u]["match"]}
    duties = dict(initial=initial(roots,valid),verified=(len(checked),len(actual)),
                  scan=(len(pred),len(ref)),delivery=(len(required&actual&checked),len(required)))
    checks = {k:v[1]>0 and Q(*v) >= Q(G["min_"+k]) for k,v in duties.items()}
    # Closed-source receipt bindings are teaching assertions, not production signatures.
    inputs,code = admission_inputs()
    projection = admission_data(D)
    frozen = dict(registration=R, proposal=h, registry=projection["registry"], sets=D["sealedSets"],
                  monitorPlan=projection["monitorPlan"],
                  source=digest([C["source"]["registration"],C["source"]["rows"],C["model"],rows,prior]),
                  old=digest(old),new=digest(new),
                  inputs=inputs,code=code,
                  variants=tests, labels=[D["blind"],D["ruling"]],validationVotes=D["validationVotes"],
                  proposalDigest=digest(h),proposalFingerprint=C["fingerprint"](h),pred=pred,ref=ref,baseline=base,
                  compare=comparison, cost=bill("baseline"), evidence=D.get("after"),
                  results=D.get("resultWitnesses"),initialRefs=valid,
                  initialInput=digest(inventory),duties=duties)
    scope = deepcopy(R["scope"])
    binding,check = receipt("shadow",old,new,scope,digest(frozen),pred,R["times"]["expiry"])
    if not checks["initial"]:
        binding.update(complete=False,gaps=["O0"])
        check = deepcopy(binding)
    return dict(now_ms=R["times"]["now"],lease_until=R["times"]["lease"],grant=1,watermark=2,
                issued_ms=R["times"]["now"],last_ms=R["times"]["now"],prior_ms=0,
                binding=binding,check=check,limits=deepcopy(R["limits"]),scope=scope,
                authorized=True,compatible=True,old_valid=True,shadow=True,decision_valid=True,
                next=new,old=old,pointer="r7",active=digest(old),parts=[digest(old)]*2,fenced=False,
                requests=deepcopy(D["requests"]),predictions=deepcopy(pred),v68=deepcopy(frozen),seal=digest(frozen),
                decisions={},signed={},events=[],receipts={},accepted={},outbox=[],batch=digest(old),
                live=[],commits={},attest={},initial_complete=checks["initial"],
                evidence_ok=checks["verified"] and checks["scan"] and outcomes(rows,pred,ref),
                delivery_ok=checks["delivery"],
                calibration_only=False,fail_before_commit=False)


def natural(n):
    return type(n) is int and n>=0


def measure_alarm(performance=None):
    """Final p1 statement. Each channel has its own evidence and validity."""
    p = D.get("performance",{}) if performance is None else performance
    p = p.get("alarm",{}) if type(p) is dict else {}
    p = p if type(p) is dict else {}
    guard = REGISTERED["guard"]
    n = guard["count"]
    breaches,gaps = [],[]
    net,p95 = None,None
    valid = [natural(p.get(k)) for k in ("fixed","each","retry")]
    lower = sum(p[k]*factor for k,factor,ok in zip(("fixed","each","retry"),(1,n,1),valid) if ok)
    if all(valid):
        net = lower
    else:
        gaps.append("cost")
    if lower>guard["cap"]:
        breaches.append("cost")
    bins = p.get("elapsed")
    if (type(bins) is list and all(type(b) is list and len(b)==2 and natural(b[0])
            and natural(b[1]) and b[1]>0 for b in bins) and sum(b[1] for b in bins)==n):
        p95 = sorted(ms for ms,count in bins for _ in range(count))[ceil(Q(95*n,100))-1]
        if p95>guard["p95_ms"]:
            breaches.append("latency")
    else:
        gaps.append("latency")
    timeout = p.get("timeout",0)  # no separate timeout ledger entries on the original settled ticket
    if not natural(timeout):
        gaps.append("timeout")
    elif timeout>guard["timeout"]:
        breaches.append("timeout")
        if p95 is not None:
            gaps.append("count")
    if set(p)-{"fixed","each","retry","elapsed","timeout"}:
        gaps.append("schema")
    return dict(net=net,p95_ms=p95,breaches=breaches,gaps=gaps)


def receipt_groups(s,until,cutoff):
    window = REGISTERED["registration"]["policy"]["window_ms"]
    receipts_source = s.get("live")
    receipts = receipts_source if type(receipts_source) is list else [None]
    due={}
    # The enclosing list is a delivery batch, not a sorted chronology. Ties retain receipt order.
    last = 0
    for entry in receipts:
        offset = entry.get("offset_ms") if type(entry) is dict else None
        invalid = not natural(offset) or offset>window
        # An invalid timestamp is an immediate fault. Only a valid, not-yet-due row can wait.
        if not invalid and until is not None and offset>until:
            continue
        at = last if invalid else offset
        last = max(last,at)
        if cutoff is None or at<=cutoff:
            due.setdefault(at,[]).append((entry,invalid))
    return due


def statement_source(p):
    return ["alarm" in p if type(p) is dict else False,p.get("alarm") if type(p) is dict else p]


def period_reading(p,spent,expired,live):
    """The statement and the final millisecond of the running log are independent sources."""
    end=measure_alarm(p if type(p) is dict else {})
    bill=p.get("alarm") if type(p) is dict else None
    # Same instant: settlement closes outstanding reservations but never cancels a
    # violation. A lower or absent statement cannot erase a proven final-millisecond sum.
    if end["net"] is not None and end["net"]<spent:
        end["gaps"].append("cost")
    if expired and end["p95_ms"] is not None:
        end["gaps"].append("count")
    if type(bill) is dict:
        timeout=bill.get("timeout",0 if end["p95_ms"] is not None else None)
        if natural(timeout) and timeout<expired:
            end["gaps"].append("timeout")
    return dict(net=max((v for v in (live["net"],end["net"]) if natural(v)),default=None),
                p95_ms=end["p95_ms"],
                **{k:list(dict.fromkeys(live[k]+end[k])) for k in ("breaches","gaps")})


def alarm_sample(s, until=None, cutoff=None, live_only=False):
    """Assemble the clock, reading and its exact source together from a single eligible batch."""
    guards = REGISTERED["guard"]
    window = REGISTERED["registration"]["policy"]["window_ms"]
    done,spent,expired = 0,0,0
    endpoint=dict(net=None,breaches=[],gaps=[])
    receipts_source=s.get("live")
    due,seen = receipt_groups(s,until,cutoff),[]
    for at in sorted(due):
        breaches,gaps = [],[]
        net = None
        for raw,invalid in due[at]:
            seen.append(raw)
            entry = raw if type(raw) is dict else {}
            completed,amount,held,timeout = [entry.get(k) for k in ("completed","settled","held","timeout")]
            if invalid:
                gaps.append("clock")
            if (not natural(completed) or not done<=completed<=guards["count"]
                    or natural(timeout) and completed+timeout>guards["count"]):
                gaps.append("count")
            if not natural(amount) or amount<spent:
                gaps.append("cost")
            if natural(amount):
                net = max(amount,net or 0)
                if amount>guards["cap"]:
                    breaches.append("cost")
            if not natural(held):
                gaps.append("held")
            elif held>guards["cap"] or natural(amount) and amount<=guards["cap"]<amount+held:
                breaches.append("reserved")
            if not natural(timeout) or timeout<expired:
                gaps.append("timeout")
            if natural(timeout) and timeout>guards["timeout"]:
                breaches.append("timeout")
            if set(entry)-{"offset_ms","settled","held","timeout","completed"}:
                gaps.append("schema")
            if natural(completed):
                done = max(done,completed)
            if natural(amount):
                spent = max(spent,amount)
            if natural(timeout):
                expired = max(expired,timeout)
        if at==window:
            endpoint=dict(net=net,breaches=breaches,gaps=gaps)
        elif breaches or gaps:
            raw = ["early",seen if type(receipts_source) is list else receipts_source]
            reading = dict(net=net,p95_ms=None,breaches=list(dict.fromkeys(breaches)),
                           gaps=list(dict.fromkeys(gaps)))
            return at,reading,raw
    if cutoff is not None and (cutoff<window or live_only):
        # The triggering ticket may have been withdrawn. Neither a later healthy row nor the
        # period statement is evidence of a payment at the earlier, already protected instant.
        amount=spent if seen and (not live_only or cutoff in due) else None
        return cutoff,dict(net=amount,p95_ms=None,breaches=[],gaps=[]),["current",cutoff,seen]
    if until is not None and until<window:
        return until,dict(net=spent if seen else None,p95_ms=None,breaches=[],gaps=[]),["current",until,seen]
    p = D.get("performance",{})
    raw = ["final",seen,*statement_source(p)]
    return window,period_reading(p,spent,expired,endpoint),raw


def live_alarm(s, proof=False, until=None):
    at,reading,raw = alarm_sample(s,until)
    return raw if proof else (at,reading)


def audit_value(value):
    # A malformed channel still has a distinct local audit identity and cannot veto the other channel.
    if isinstance(value,dict):
        return ["map",sorted((repr(k),audit_value(v)) for k,v in value.items())]
    if isinstance(value,list):
        return ["list",[audit_value(x) for x in value]]
    return [type(value).__name__,repr(value)]


def prefix_record(s,until=None,cutoff=None,live_only=False):
    at,reading,raw=alarm_sample(s,until,cutoff,live_only)
    rows=raw[2] if raw[0]=="current" else raw[1]
    if type(rows) is not list:
        rows=[rows]
    return dict(at=at,kind=raw[0],reading=reading,proof=digest(audit_value(raw)),
                rows=[digest(audit_value(x)) for x in rows],
                statement=digest(audit_value(raw[2:])) if raw[0]=="final" else None)


def alarm_record(s, until=None):
    record=prefix_record(s,until)
    return record["at"],record["reading"],record["proof"]


def alarm_digest(s, until=None):
    return alarm_record(s,until)[2]


def extends_prefix(s,old,until):
    # Ordered inclusion preserves multiplicity. A conforming earlier row may be inserted before
    # the previous trigger. Verify presence at the OLD horizon, independent of any new earlier stop.
    if (old["statement"] is not None and
            old["statement"]!=digest(audit_value(statement_source(D.get("performance",{}))))):
        return False
    due=receipt_groups(s,until,old["at"])
    incoming=(digest(audit_value(row)) for at in sorted(due) for row,_ in due[at])
    return all(any(x==expected for x in incoming) for expected in old["rows"])


def protected_reading(record,retained):
    """Keep prior proven amounts and faults at this instant only. Never sum cumulative charges."""
    reading=deepcopy(record["reading"])
    lost=[v for v in retained.values() if v["at"]==record["at"]]
    if not lost:
        return reading,record["proof"]
    items=[v["reading"] for v in lost]+[reading]
    for key in ("net","p95_ms"):
        reading[key]=max((r[key] for r in items if natural(r[key])),default=None)
    for key in ("breaches","gaps"):
        reading[key]=list(dict.fromkeys(code for item in items for code in item[key]))
    return reading,digest(["retained",lost,record,reading])


STEPS = ("review","activate","observe","recheck","revert")


def predecessors(s,name):
    """All earlier acceptances in this study, including the original request keys."""
    earlier=STEPS[:STEPS.index(name)]
    rows={k:v for k,v in s["accepted"].items()
          if type(v) is dict and v.get("name") in earlier}
    try:
        return digest(rows)
    except (ValueError,TypeError):
        # One damaged predecessor must not prevent signing an independent safety alert.
        return digest(audit_value(rows))


def recovery_origin(s):
    """Retained inputs only. No look-up of the current monitor population or later approvals."""
    return dict(code=s["v68"]["code"],admission=s["seal"],approval=s["signed"]["d8"],
                activation=digest(s["commits"]["r8"]),anchor=start_time(s),
                observation=s["alarm"]["receipt"],finding=digest(s["alarm"]),
                predecessors=predecessors(s,"recheck"))


def monitoring(s):
    """J9 review only. A failed inspection must never undo the already committed fence."""
    # Verify the retained admission and the actual publication before opening this period.
    # Two approvals can have identical scores, effective times and consumer events.
    require(history_ok(s) and source_valid(s) and recovery_context(s), "J9-admission-drift")
    material = monitoring_data(D)
    require(digest(material)==digest(monitoring_data(REGISTERED)),"monitor-drift")
    rows = expand(material)
    require(set(D["monitorBlind"])==set(M), "monitor-groups")
    ref = labels(D,"monitorBlind",s)
    pred,back = predict(rows,M,True),predict(rows,M,False)
    require(set(pred)==set(ref) and not semantic_errors(rows,back,pred,ref,M)
            and pred==ref, "monitor-evidence")
    roots = [u for u in pred if rows[u]["c1"]["start"] is not None]
    valid = initial_receipts(rows,roots,D.get("restoreO0"),restore=True)
    duties = initial(roots,valid)
    require(duties==(10,10),"J9-O0")
    # Restricted fallback only judges BLOCK. No re-approval of the expanded template.
    limited = {u:("N" if a=="E" else a) for u,a in ref.items()}
    scores = tally(back,limited,M)
    require(back==limited and scores["tp"] and not (scores["fn"] or scores["fp"] or scores["unsupported"]
                                    or scores["gaps"]) and scores["empty"] == 2, "fallback")
    alert = measure_alarm()
    require(not alert["gaps"] and alert["breaches"]==["latency"]
            and len(pred)>=R["policy"]["min_windows"], "monitor")
    restore_cost = bill("restore")
    require(digest(D["performance"]["restore"]) == digest(REGISTERED["performance"]["restore"]),
            "J9-cost-drift")
    return dict(**recovery_origin(s),
                scores=tally(pred,ref,M), performance=bill("alarm"), previous=bill("shadow"),
                initialRefs=deepcopy(valid),duties={"initial":duties},initialInput=digest(D["restoreO0"]),
                expense=restore_cost,labels=deepcopy(D["monitorBlind"]),
                monitorVotes=deepcopy(D["monitorVotes"]),monitorRuling=deepcopy(D["monitorRuling"]),
                restore=scores,
                source=digest([material,rows,D["monitorBlind"],D["monitorVotes"],D["monitorRuling"]]),
                pred=pred,back=back)


def time_ok(s, incoming=False):
    # Daily work is independent of the expired J8 lease. It still observes event ordering.
    now = s["now_ms"]
    floor = [s["prior_ms"],s["issued_ms"],s["last_ms"],R["times"]["now"]]
    floor.extend(x["effective"] for x in s["events"])
    floor.extend(x["decided_at"] for x in s["decisions"].values())
    epoch = R["times"]["now"]
    if "alarm" in s:
        start=start_time(s)
        if start is None:
            return False
        epoch = start + R["policy"]["window_ms"]
        if s["alarm"]["observed"] != epoch:
            return False
    return (all(type(x) is int and x>=0 for x in floor+[now,s["lease_until"]])
            and all(v["issued"] <= v["decided_at"] and s["signed"].get(k)==digest(v)
                    for k,v in s["decisions"].items())
            and s["issued_ms"]==epoch and max(floor)<=now
            and (incoming or now<min(s["lease_until"],epoch+2000)))


def source_valid(s):
    v = s["v68"]
    rows = isolate(D,v["proposal"])
    return (admission_inputs()==(v["inputs"],v["code"])
            and digest(v)==s["seal"] and digest(D["registration"])==digest(REGISTERED["registration"])
            and digest(manifest(D,[]))==v["old"] and digest(manifest(D,D["order"]))==v["new"]
            and digest(bill("baseline"))==digest(v["cost"])
            and digest(bill("shadow"))==digest(v["variants"]["whole"]["performance"])
            and digest(v["proposal"])==v["proposalDigest"] and C["fingerprint"](v["proposal"])==v["proposalFingerprint"]
            and v["ref"]==labels(D,"blind") and digest(v["validationVotes"])==digest(D["validationVotes"])
            and digest(v["labels"])==digest([D["blind"],D["ruling"]])
            and digest(D["o0"])==v["initialInput"]
            and outcomes(rows,s["predictions"],v["ref"])
            and digest(v["results"])==digest(D["resultWitnesses"])
            and digest(v["evidence"])==digest(D["after"]))


def impaired_basis(s):
    """Identify the precise damaged admission and publication inputs, never M outcomes or J9."""
    def pick(obj,keys):
        if type(obj) is not dict:
            return ["bad-container",type(obj).__name__]
        return {k:obj[k] for k in keys if k in obj}  # Missing, null and different objects are distinct.
    def file_stamp(path):
        try:
            return sha256(path.read_bytes()).hexdigest()
        except OSError as exc:
            return ["unavailable",type(exc).__name__]
    prior=K.parent/"09-ai-review"/"outbound.json"
    try:
        outbound=pick(json.loads(prior.read_text(encoding="utf-8")),("response",))
    except (ValueError,OSError) as exc:
        outbound=["unavailable",type(exc).__name__,file_stamp(prior)]
    groups=REGISTERED["sealedSets"]
    known=groups["calibration"]+groups["holdout"]
    columns=pick(D.get("registry"),known+groups["monitor"])
    if type(columns) is dict:
        for g in groups["monitor"]:
            if g in columns:
                row=columns[g]
                columns[g]=row[:5] if type(row) is list else ["bad-identity",type(row).__name__]
    # Use the registered K/V references even when a frame is missing or contains an invalid code.
    codes={code for g in known for code in REGISTERED["frames"][g][1:]}
    required=("registration sealedSets calibration blind validationVotes ruling old edits order o0 "
              "after resultWitnesses registryFields monitorPlan prefixFields").split()
    containers={k:type(D[k]).__name__ for k in ("registry","frames","inputs","guard","performance") if k in D}
    # Only registry membership is itself an admission input. No values of extra groups or M
    # measurements are inspected. An unparseable mixed container exposes only presence and type.
    members=sorted(map(repr,D["registry"])) if type(D.get("registry")) is dict else None
    admission=[containers,members,pick(D,required),columns,pick(D.get("frames"),known),pick(D.get("inputs"),codes),
               pick(D.get("guard"),("cap","p95_ms","timeout","count")),
               pick(D.get("performance"),("baseline","shadow")),
               pick(C,("source","model")),outbound,
               [file_stamp(K/f) for f in ("10C.md","10C.py","10E.py","10F.py")]]
    keys=("scope binding check limits old next active pointer parts v68 seal predictions initial_complete "
          "evidence_ok delivery_ok shadow old_valid compatible decision_valid calibration_only decisions "
          "events outbox signed commits attest batch publication_time time_ref").split()
    # Signing u3 adds its own row. Bind all predecessors without including u3 in its own evidence.
    history=[pick(s,keys)]
    for name in ("accepted","receipts"):
        ledger=s.get(name)
        history.append(pick(ledger,(k for k in ledger if not str(k).startswith("evolve.observe/")))
                       if type(ledger) is dict else ["bad-ledger",type(ledger).__name__])
    return digest(audit_value([admission,history]))


def known_step_time(s,name):
    """A matching accepted step can establish a lower bound. No live observation here."""
    try:
        token,=tuple(k for k,row in s["accepted"].items() if type(row) is dict and row.get("name")==name)
        stage,when=accepted_at(s,token)
        row=s["accepted"][token]
        if stage!=name or row["subject"]!=stage_evidence(s,name)[0]:
            return None
        if name=="observe":
            # If the publication and its copies disagree, only an independently fenced
            # investigation of that discrepancy can have signed a local observation.
            origin=s["publication_time"]
            entry=s["accepted"].get(origin["token"])
            linked=(start_time(s) is not None and type(entry) is dict and entry.get("stamp")==origin["acceptance"])
            if not linked and "basis" not in s.get("protection",{}):
                return None
            if (natural(s["alarm"]["observed"]) and s["alarm"]["observed"]<=when
                    and digest(row)==digest(acceptance(s,token,name,when))):
                return when
            return None
        if name!="review":
            # A missing older receipt is a dispute. An independently signed decision
            # still gives a lower bound if its own evaluation names this actual cutover.
            b=s["b68"]
            if (start_time(s)!=b["anchor"] or b["activation"]!=s["publication_time"]["commit"]
                    or b["approval"]!=s["publication_time"]["decision"]
                    or digest(b)!=s["attest"]["d9"]["vote"]["evaluation"]):
                return None
        if name=="revert":
            commit=s["commits"]["r9"]
            if (commit["event"]["effective"]==when and
                    commit["stamp"]==digest([s["attest"]["d9"]["stamp"],commit["event"]])):
                return when
            return None
        ident="d8" if name=="review" else "d9"
        original=s["attest"][ident]
        vote=original["vote"]
        if (digest(vote)==s["signed"][ident]==digest(s["decisions"][ident])
                and original["stamp"]==digest({k:original[k] for k in ("vote","binding","check")})
                and vote["decided_at"]==when
                and (ident=="d8" or row["previous"]==s["b68"]["predecessors"])):
            return when
    except (ValueError,KeyError,TypeError,IndexError,AttributeError,OverflowError):
        pass
    return None


def monitor_snapshot(s,count):
    """Independent monitor's receipt for an ordered prefix belonging to this publication."""
    log=s["monitor_history"]
    require(type(log) is list and natural(count) and count<=len(log),"monitor-size")
    return dict(count=count,receipt=digest([s["time_ref"],log[:count]]))


def monitor_intact(s):
    try:
        log=s["monitor_history"]
        prior=start_time(s)
        if prior is None or s["monitor_receipt"]!=monitor_snapshot(s,len(log))["receipt"]:
            return False
        for n,row in enumerate(log,1):
            if (row["seq"]!=n or not natural(row["received_ms"]) or row["received_ms"]<prior
                    or type(row["fact"]) is not dict):
                return False
            prior=row["received_ms"]
        return True
    except (KeyError,TypeError,ValueError,AttributeError,OverflowError):
        return False


def same_monitor(s):
    guard=s.get("protection")
    return (guard is None or type(guard) is dict and
            ("clock_unavailable" in guard or guard.get("monitor")==s.get("monitor_receipt")))


def remember_monitor(s,now,sample):
    """Log newly received facts, including withdrawals and returns to an earlier value."""
    guard=s.get("protection",{})
    log=s["monitor_history"]
    if sample is None and not guard:
        return
    # A current prefix whose only new value is the polling time is the same evidence.
    # A final statement (including its absence) proves the simulated monitor reached p1.
    rows=[] if sample is None else sample["rows"]
    statement=None if sample is None else sample["statement"]
    basis=impaired_basis(s) if "chain_ms" in guard or "evidence_ms" in guard else None
    fact=dict(rows=rows,statement=statement,basis=basis,reading=sample["reading"] if sample else None,
              protection=digest({k:v for k,v in guard.items() if k not in ("until","monitor")}) if guard else None)
    if not log and not rows and statement is None and not guard:
        return
    if log and fact==log[-1]["fact"]:
        return
    log.append(dict(seq=len(log)+1,received_ms=now,fact=deepcopy(fact)))
    s["monitor_receipt"]=monitor_snapshot(s,len(log))["receipt"]


def clock_fault(s):
    """Past records can veto a clock reading, never advance it."""
    now=s.get("now_ms")
    if not natural(now):
        return "unconfirmed"
    if now<REGISTERED["registration"]["times"]["now"]:
        return "rollback"
    if "retention" in s:
        try:
            if digest(s["retention"])==digest(retention_record(s)):
                dates=[r["detected_ms"] for r in s.get("retired",{}).values()]
                dates.extend(r["issued_ms"] for r in s.get("referrals",{}).values())
                dates.extend(s.get("withdrawals",{}).values())
                dates.append(s.get("revision_required"))
                if any(natural(date) and now<date for date in dates):
                    return "rollback"
        except (ValueError,TypeError,KeyError,AttributeError,OverflowError):
            pass  # A broken register is isolated by retention_intact, never a service clock.
    if s.get("pointer")=="r7":
        earlier=known_step_time(s,"review")
        return "rollback" if natural(earlier) and earlier>now else None
    start=start_time(s)
    if natural(start) and now<start:
        return "rollback"
    if monitor_intact(s) and s["monitor_history"] and now<s["monitor_history"][-1]["received_ms"]:
        return "rollback"
    guard=s.get("protection")
    if type(guard) is dict and s.get("stop_receipt")==digest(guard):
        dates=[guard.get(k) for k in ("detected_ms","invalidated_ms","evidence_ms","chain_ms")]
        for name in ("incidents","supplements"):
            dates.extend(r["detected_ms"] for r in guard.get(name,{}).values())
        dates.extend(guard.get("changed",{}).values())
        if any(natural(date) and now<date for date in dates):
            return "rollback"
    for name in ("observe","recheck","revert"):
        earlier=known_step_time(s,name)
        if natural(earlier) and earlier>now:
            return "rollback"
    return None


def service_now(s):
    return s["now_ms"] if clock_fault(s) is None else None


def activation_available(s):
    try:
        return (source_valid(s) and s["predictions"]==s["v68"]["pred"]
                and s["calibration_only"] is False and digest(s["limits"])==digest(R["limits"])
                and ("d9" in s["decisions"] or s.get("shadow") is True)
                and all(s.get(k) is True for k in
                    ("decision_valid","evidence_ok","initial_complete","delivery_ok","compatible")))
    except (ValueError,KeyError,TypeError,IndexError,AttributeError,OverflowError,OSError):
        return False


def protect(s):
    """Check current limits and activation sources independently, before parsing any request."""
    if s.get("pointer")!="r8":
        return
    if start_time(s) is not None and not monitor_intact(s):
        s.update(quarantine=True,fenced=True)
        return
    if "protection" in s or "stop_receipt" in s:
        try:
            intact=s["stop_receipt"]==digest(s["protection"])
        except (ValueError,TypeError,KeyError,OverflowError):
            intact=False
        if not intact:
            # A missing stop is not a fresh start. Preserve the independent original for inquiry.
            s.update(quarantine=True,fenced=True)
            return
        if not same_monitor(s):
            # Two individually received records disagree about the same stop. Keep both.
            s["fenced"]=True
            if retention_intact(s) and "revision_required" not in s:
                s["revision_required"]=service_now(s)
                s["retention"]=retention_record(s)
            return
    fault=clock_fault(s)
    now=s["now_ms"] if fault is None else None
    if (now is None and start_time(s) is not None and s.get("fenced") is True
            and "protection" in s and "clock_unavailable" not in s["protection"]):
        valid=activation_available(s)
        intact=history_ok(s,stored=True)
        if not valid or not intact:
            guard=s["protection"]
            basis=impaired_basis(s)
            if ((valid or "evidence_ms" in guard) and (intact or "chain_ms" in guard)
                    and guard.get("basis")==basis
                    and ("alarm" not in s or observation_valid(s,stored=True))):
                return  # A rejected clock reading alone is not a new withdrawal.
            guard["reason"]="evidence" if not valid else "chain"
            guard.setdefault("clock_fault",fault)
            if not valid:
                guard.setdefault("evidence_ms",None)
            if not intact:
                guard.setdefault("chain_ms",None)
            guard.setdefault("changed" if "alarm" in s else "undated",{}).setdefault(basis,None)
            s["stop_receipt"]=digest(guard)
        return
    if "clock_unavailable" in s.get("protection",{}) or start_time(s) is None or now is None:
        # A relative offset has no wall-clock visibility without this publication's origin.
        # Freeze immediately without sampling costs or moving an existing stop.
        guard=s.setdefault("protection",dict(pointer="r8",reason="clock",detected_ms=now,first_ms=now))
        guard.setdefault("clock_unavailable",now)
        if now is None:
            guard.setdefault("clock_fault",fault)
        if guard["reason"]=="limit":
            guard.update(reason="chain",invalidated_ms=now)
        if start_time(s) is None or not history_ok(s,stored=True):
            guard.setdefault("chain_ms",now)
        if not activation_available(s):
            guard.setdefault("evidence_ms",now)
        s.update(quarantine=True,fenced=True,stop_receipt=digest(guard))
        return
    sample=record_protection(s,now)
    remember_monitor(s,now,sample)
    if "protection" in s:
        s["protection"]["monitor"]=s["monitor_receipt"]
        s["stop_receipt"]=digest(s["protection"])


def record_protection(s,now):
    start = start_time(s)
    until = now-start
    # A stray alarm without a local acceptance cannot suppress an independent payment.
    # Keep an earlier protected source bounded by its own original cut.
    signed=("alarm" in s and (natural(known_step_time(s,"observe"))
                            or "source" in s.get("protection",{})))
    incident=False
    sample=None
    if not signed:
        sample=prefix_record(s,until)
        reading=sample["reading"]
        incident=bool(reading["breaches"] or reading["gaps"])
    valid=activation_available(s)
    intact = history_ok(s)
    prior = s.get("protection")
    # The monitor may already have received a healthy prefix or an entire healthy
    # statement (including a 503 before u3 committed). Check material actually held,
    # never a preloaded statement which was not due at that earlier receipt.
    withdrawn=None
    if prior is None and not signed and s["monitor_history"]:
        last=s["monitor_history"][-1]
        old=dict(last["fact"],at=min(last["received_ms"]-start,R["policy"]["window_ms"]))
        if not extends_prefix(s,old,until):
            withdrawn=digest(last)
            intact=False
    # A matching committed alarm has already fenced the domain. A healthy future receipt cannot
    # suppress an earlier charge and a prior budget stop cannot excuse subsequent evidence loss.
    if prior is None and valid and intact and (not incident or ("alarm" in s and s.get("fenced") is True)):
        return sample
    s["fenced"] = True
    reason = "evidence" if not valid else "chain" if not intact else "limit"
    if prior is None:
        prior = dict(pointer="r8",reason=reason,detected_ms=now,first_ms=now)
        if withdrawn is not None:
            prior.update(withdrawn=withdrawn,invalidated_ms=now)
        s["protection"] = prior
    elif prior["reason"]=="limit" and reason!="limit":
        prior.update(reason=reason,invalidated_ms=now)
    if not valid:
        prior.setdefault("evidence_ms",now)
    if not intact:
        prior.setdefault("chain_ms",now)
    if "evidence_ms" in prior or "chain_ms" in prior:
        basis=impaired_basis(s)
        if "alarm" not in s:
            prior["basis"]=basis
        elif prior.get("basis")!=basis:
            prior.setdefault("changed",{}).setdefault(basis,now)
    if signed:
        # Never revise the signed receipt. A new source inside its cut (including the same
        # values in another receipt) is a supplement, not an extension of the old approval.
        old=s["alarm"]
        if (type(old) is dict and (old.get("breaches") or old.get("gaps"))
                and natural(known_step_time(s,"observe"))):
            for key in ("first_stop_ms","observed"):
                if natural(old.get(key)):
                    prior["first_ms"]=min(prior["first_ms"],old[key])
        try:
            visible=observation_prefix(s)
        except (ValueError,KeyError,IndexError,TypeError,AttributeError,OverflowError):
            prior.setdefault("chain_ms",now)
            return
        target=prior.get("source",{}).get("proof",old.get("receipt") if type(old) is dict else None)
        if visible["proof"]!=target:
            if visible["reading"]["breaches"] or visible["reading"]["gaps"]:
                prior["first_ms"]=min(prior["first_ms"],start+visible["at"])
            evidence=dict(first_ms=start+visible["at"],detected_ms=now,
                          reading=visible["reading"],receipt=visible["proof"])
            log=prior.setdefault("supplements",{})
            entry=log.setdefault(visible["proof"],evidence)
            if entry["first_ms"]<=prior.get("supplement",entry)["first_ms"]:
                prior["supplement"]=entry
        return visible
    previous=prior.get("source")
    if previous is None:
        if not incident and valid:
            return sample  # A broken chain alone does not replace the separate observation clock.
        current=sample
    else:
        # Keep the guard's first stop. Read through the prior cut again, even with unchanged
        # charge/fault codes. A legitimately later report cannot rewrite an earlier payment.
        current=prefix_record(s,until,prior["cutoff"],prior["live_only"])
        if previous["proof"]!=current["proof"] and not extends_prefix(s,previous,until):
            prior.setdefault("retained",{}).setdefault(previous["proof"],previous)
            was=previous["reading"]
            if was["breaches"]==["latency"] and not was["gaps"]:
                prior.setdefault("invalidated_ms",now)
                prior.setdefault("withdrawn",previous["proof"])
                prior.update(reason="chain")
    reading,proof=protected_reading(current,prior.get("retained",{}))
    offset=current["at"]
    if reading["breaches"] or reading["gaps"]:
        prior["first_ms"]=min(prior["first_ms"],start+offset)
        if reading["breaches"]!=["latency"] or reading["gaps"]:
            prior.setdefault("incidents",{}).setdefault(current["proof"],dict(
                first_ms=start+offset,detected_ms=now,reading=deepcopy(current["reading"])))
    prior.update(source=current,cutoff=offset,until=until if previous!=current else prior["until"],reading=reading,receipt=proof,
                 live_only=current["kind"]=="early" or prior.get("live_only",False))
    return current


def allowed(s, undo, published=None):
    if not all(s[k] is True for k in ("old_valid","compatible","shadow","decision_valid",
                                       "evidence_ok","initial_complete","delivery_ok")):
        return False
    if (s["calibration_only"] or s["fenced"] != undo or not time_ok(s) or not source_valid(s)
            or s["watermark"] != (3 if undo else 2) or s["limits"] != R["limits"]
            or s["scope"] != R["scope"] or digest(s["v68"]) != s["seal"]
            or s["predictions"] != s["v68"]["pred"]
            or any(not result["ok"] for result in s["v68"]["compare"].values())
            or digest(s["old"]) != s["v68"]["old"] or digest(s["next"]) != s["v68"]["new"]):
        return False
    # A u4 draft already holds the new J9 check, but d8 is still the last signed receipt.
    # Rebuild its inputs from the pre-transaction publication, then verify the new check below.
    prior=s if published is None else published
    if undo and ("b68" not in s or digest(s["b68"]) != digest(monitoring(prior)) or s["pointer"]!="r8"
                 or not recovery_context(s)):
        return False
    a,b = (s["next"],s["old"]) if undo else (s["old"],s["next"])
    if s["active"] != digest(a) or s["parts"] != [s["active"]]*2:
        return False
    expected = receipt("restore" if undo else "shadow",a,b,s["scope"],
                       digest(s["b68"]) if undo else s["seal"],
                       s["b68"]["back"] if undo else s["predictions"],
                       s["issued_ms"]+2000)[0]
    return (digest(expected)==digest(s["binding"])
            and F["admissible"](s["check"],s["binding"],s["now_ms"],s["limits"]))


def decision(s, undo):
    ident = "d9" if undo else "d8"
    return dict(id=ident,prior=s["pointer"],subject=s["binding"]["candidate"],
                issued=s["issued_ms"],decided_at=s["decisions"].get(ident,{}).get("decided_at",s["now_ms"]),
                reviewer=R["roles"]["reviewer"],evaluation=digest(s["b68"]) if undo else s["seal"],
                check=digest(s["check"]),grant=s["grant"],scope=s["binding"]["scope"],
                verdict="limited",families=["BLOCK"] if undo else ["BLOCK","EARLY"])


def signed_inputs_ok(s,undo):
    """Check the historical proof, without lending its retired signature to a new request."""
    try:
        when=known_step_time(s,"recheck" if undo else "review")
        if not natural(when) or not history_ok(s,stored=True):
            return False
        review=dict(s,now_ms=when)
        # Later filings were not present when judging this vote. They remain mandatory
        # for current use and cannot backdate a new application.
        review.pop("retention",None)
        return (history_ok(review) and review["lease_until"]==review["issued_ms"]+1000
                and review["calibration_only"] is False and allowed(review,undo)
                and review["decisions"]["d9" if undo else "d8"]==decision(review,undo))
    except (ValueError,TypeError,KeyError,AttributeError,IndexError,OverflowError,OSError):
        return False


def retention_record(s):
    """Independent acceptance of retirement, re-filing and withdrawal, including set membership."""
    pages=("retired","filed","referrals","withdrawals","revision_required")
    material={name:s[name] for name in pages if name in s}
    if not material:
        return None
    accepted=dict(keys=sorted(s.get("filed",{})),pages={k:digest(v) for k,v in material.items()})
    return dict(accepted,stamp=digest(accepted))


def retention_intact(s):
    if "quarantine" in s:
        return False
    try:
        current=retention_record(s)
        if ((current is None and "retention" not in s)
                or current is not None and digest(current)==digest(s.get("retention"))):
            return True
    except (ValueError,TypeError,KeyError,AttributeError,OverflowError):
        pass
    # Never regenerate the independent acceptance from a damaged view.
    s["quarantine"]=True
    return False


def retire_invalid_approval(s):
    """Revalidate pending signatures independently of the request and the caller's clock."""
    if not retention_intact(s):
        return
    pointer=s.get("pointer")
    now=service_now(s)
    if pointer=="r9" and "revision_required" not in s and not history_ok(s,stored=now is None):
        # The publication happened. Hold the case for a new revision, without undoing the event.
        s["revision_required"]=now
        s["retention"]=retention_record(s)
    if pointer not in ("r7","r8"):
        return
    undo=pointer=="r8"
    ident="d9" if undo else "d8"
    old=s.get("retired",{}).get(ident)
    if not old and not any(type(s.get(k)) is dict and ident in s[k] for k in ("decisions","signed","attest")):
        if undo and "chain_ms" in s.get("protection",{}) and "revision_required" not in s:
            s["revision_required"]=now
            s["retention"]=retention_record(s)
        return  # No pending approval. In particular J8 must not inspect future observations.
    if signed_inputs_ok(s,undo):
        return
    if not old:
        stamp=s.get("signed",{}).get(ident) if type(s.get("signed")) is dict else None
        record=dict(pointer=pointer,detected_ms=now,approval=stamp)
        s.setdefault("retired",{})[ident]=dict(record,stamp=digest([ident,record]))
    if s.get("decision_valid") is not True or not history_ok(s,stored=now is None) or "chain_ms" in s.get("protection",{}):
        s.setdefault("revision_required",now)
    for key in s.get("referrals",{}):
        s.setdefault("withdrawals",{}).setdefault(key,now)
    s["retention"]=retention_record(s)


def stage_evidence(s,name):
    """Recover the immutable business record and its public projection as of this step."""
    if name=="observe":
        record=s["alarm"]
        state="stable" if record["first_stop_ms"] is None else "fenced"
        body=dict(finding="N26/p1",state=state,pointer="r8",observed_ms=record["observed"],
                  **{k:deepcopy(v) for k,v in record.items() if k not in ("receipt","observed")})
    elif name in ("review","recheck"):
        ident="d9" if name=="recheck" else "d8"
        record=s["attest"][ident]
        vote=record["vote"]
        body=dict(decision=ident,verdict=vote["verdict"],families=deepcopy(vote["families"]))
    else:
        rev="r9" if name=="revert" else "r8"
        record=s["commits"][rev]
        vote=s["attest"][record["event"]["decision"]]["vote"]
        body=dict(pointer=rev,revision="7" if rev=="r9" else "8",families=deepcopy(vote["families"]))
    return digest(record),body


def acceptance(s,token,name,when):
    subject,body=stage_evidence(s,name)
    data=s["receipts"][token]
    req,out,_=data
    expected=dict(wire="study/1",key=req["key"],status=200,code="OK",snapshot=req["snapshot"],data=body)
    require(digest(out)==digest(expected),"wrong-step-result")
    row=dict(name=name,when=when,previous=predecessors(s,name),subject=subject)
    if name=="observe":
        prior=s["accepted"].get(token)
        size=len(s["monitor_history"]) if prior is None else prior["monitor"]["count"]
        row["monitor"]=monitor_snapshot(s,size)
    return dict(row,stamp=digest([token,row,data]))


def accepted_at(s, token):
    """The acceptance ledger is independent of the replay copy and publication log."""
    row = s["accepted"][token]
    data = s["receipts"][token]
    name,when = row["name"],row["when"]
    original=dict(name=name,when=when,previous=row["previous"],subject=row["subject"])
    if name=="observe":
        count=row["monitor"]["count"]
        original["monitor"]=monitor_snapshot(s,count)
        require((not count or s["monitor_history"][count-1]["received_ms"]<=when)
                and digest(row["monitor"])==digest(original["monitor"]),"wrong-monitor-receipt")
    require(natural(when) and row["stamp"]==digest([token,original,data]),"damaged-receipt")
    req,out,_ = data
    require(token==req["op"]+"/"+req["key"] and req==dict(REGISTERED["requests"][name],key=req["key"])
            and out["status"]==200 and out["key"]==req["key"],"wrong-receipt")
    return name,when


def journal(s,stored=False):
    require(set(s["accepted"])==set(s["receipts"]),"missing-receipt")
    times={}
    for token,row in s["accepted"].items():
        name,when=accepted_at(s,token)
        require(digest(row)==digest(acceptance(s,token,name,when)),"wrong-step-origin")
        times[name]=when
    n = len(s["decisions"])+len(s["events"])+int("alarm" in s)
    require(len(times)==len(s["accepted"])==n and set(times)==set(STEPS[:n]),"missing-step")
    ordered = [REGISTERED["registration"]["times"]["now"]]+[times[k] for k in STEPS[:n]]
    require(natural(s.get("last_ms")) and ordered==sorted(ordered) and ordered[-1]==s["last_ms"],"receipt-clock")
    if "observe" in times:
        require(times["observe"]>=s["alarm"]["observed"] and observation_valid(s,stored),"observation")
    return times


def publication_time(s,token):
    """The domain records its own actual cutover in the u2 commit, once per publication."""
    committed=s["commits"]["r8"]
    event=committed["event"]
    return dict(study=REGISTERED["registration"]["study"],scope=event["scope"],pointer=event["id"],
                effective=event["effective"],decision=s["signed"]["d8"],commit=digest(committed),
                token=token,acceptance=s["accepted"][token]["stamp"])


def start_time(s):
    # The monitor's independent reference is fixed at publication, never selected from
    # incoming case records. Their consistency with this clock is checked by history_ok.
    try:
        row=s["publication_time"]
        reg=REGISTERED["registration"]
        at=row["effective"]
        if (digest(row)==s["time_ref"] and row["study"]==reg["study"]
                and row["scope"]==digest(reg["scope"]) and row["pointer"]=="r8"
                and natural(at) and reg["times"]["now"]<=at<reg["times"]["lease"]):
            return at
    except (ValueError,TypeError,KeyError,AttributeError,OverflowError):
        pass
    return None


def history_ok(s,stored=False):
    """Rebuild every decision and publication from independent, retained original receipts."""
    try:
        times = journal(s,stored)
        published = {"r7":0,"r8":1,"r9":2}[s["pointer"]]
        pending = int(len(s["decisions"])>published)
        n = published+pending
        votes = ["d8","d9"][:n]
        ids = ["r8","r9"][:published]
        if published:
            token=next((k for k,v in s["accepted"].items() if v["name"]=="activate"),None)
            if (not monitor_intact(s) or not same_monitor(s) or start_time(s)!=times["activate"]
                    or digest(publication_time(s,token))!=s["time_ref"]):
                return False
        elif any(k in s for k in ("time_ref","publication_time","monitor_history","monitor_receipt")):
            return False
        if (n>2 or set(s["decisions"])!=set(votes) or set(s["attest"])!=set(votes)
                or set(s["signed"])!=set(votes) or set(s["commits"])!=set(ids)
                or type(s["events"]) is not list or type(s["outbox"]) is not list
                or len(s["events"])!=published or len(s["outbox"])!=published
                or digest(s["scope"])!=digest(REGISTERED["registration"]["scope"])
                or type(s["watermark"]) is not int or s["watermark"]!=(3 if "alarm" in s else 2)
                or digest(s["v68"])!=s["seal"] or s["batch"]!=s["v68"]["old"]
                or digest(s["old"])!=s["v68"]["old"] or digest(s["next"])!=s["v68"]["new"]
                or s["active"]!=s["v68"]["new" if published==1 else "old"]
                or s["parts"]!=[s["active"]]*2
                or (n==2 and published==1 and not s["fenced"])):
            return False
        epoch = REGISTERED["registration"]["times"]["now"]
        previous = "r7"
        for index,ident in enumerate(votes):
            undo = index==1
            if undo:
                # Check the join even when both halves independently have valid original stamps.
                origin=recovery_origin(s)
                if digest({k:s["b68"][k] for k in origin})!=digest(origin):
                    return False
            row = s["attest"][ident]
            vote = s["decisions"][ident]
            bound = row["binding"]
            original = dict(vote=vote,binding=bound,check=row["check"])
            approval = vote["decided_at"]
            expected = dict(id=ident,prior=previous,subject=s["v68"]["old" if undo else "new"],
                            issued=epoch,decided_at=approval,reviewer=R["roles"]["reviewer"],
                            evaluation=digest(s["b68"]) if undo else s["seal"],
                            check=digest(bound),grant=1,scope=digest(s["scope"]),verdict="limited",
                            families=["BLOCK"] if undo else ["BLOCK","EARLY"])
            if (not natural(approval) or approval!=times["recheck" if undo else "review"]
                    or not epoch<=approval<epoch+1000
                    or digest(vote)!=digest(expected) or s["signed"][ident]!=digest(expected)
                    or digest(row)!=digest(dict(original,stamp=digest(original)))
                    or bound["job"]!=("J9" if undo else "J8") or bound["scope"]!=expected["scope"]
                    or bound["candidate"]!=expected["subject"] or bound["validUntil"]!=epoch+2000
                    or bound["prior"]!=s["v68"]["new" if undo else "old"]
                    or not F["admissible"](row["check"],bound,approval,s["limits"])):
                return False
            if index==n-1 and (digest(s["check"])!=digest(bound) or digest(s["binding"])!=digest(bound)):
                return False
            if index>=published:
                continue
            rev = ids[index]
            committed = s["commits"][rev]
            when = committed["event"]["effective"]
            event = dict(id=rev,prior=previous,decision=ident,sequence=index+8,effective=when,
                         scope=expected["scope"],target=expected["subject"],rollback_to="r7" if undo else None,
                         action="evolve.revert" if undo else "evolve.activate")
            if (not natural(when) or when!=times["revert" if undo else "activate"]
                    or not approval<=when<epoch+1000
                    or digest(committed)!=digest(dict(event=event,stamp=digest([row["stamp"],event])))
                    or digest(s["events"][index])!=digest(event)
                    or digest(s["outbox"][index])!=digest(event)):
                return False
            previous = rev
            epoch = when+REGISTERED["registration"]["policy"]["window_ms"]
        return True
    except (ValueError,KeyError,TypeError,IndexError,AttributeError,OverflowError):
        return False


def current_r8(s):
    return s["pointer"]=="r8" and history_ok(s)


def alert_target(s):
    # The effective pointer and the registered scope locate the fence even with a damaged log.
    return (s["pointer"]=="r8" and s["active"]==digest(s["next"])==s["v68"]["new"]
            and s["parts"]==[s["active"]]*2 and digest(s["scope"])==digest(REGISTERED["registration"]["scope"])
            and s["watermark"]==2 and (not s["fenced"] or "protection" in s) and "alarm" not in s)


def alarm_time_ok(s):
    epoch = s["alarm"]["observed"]
    return (all(natural(s[k]) for k in ("issued_ms","last_ms","now_ms","lease_until"))
            and s["issued_ms"]==epoch<=s["last_ms"]<=s["now_ms"]<s["lease_until"]==epoch+1000)


def observation_prefix(s,stored=False):
    guard=s.get("protection",{})
    until,cutoff=guard.get("until"),guard.get("cutoff")
    if "alarm" in s:
        start=start_time(s)
        at=s["alarm"]["observed"]-start
        accepted=known_step_time(s,"observe")
        # For a past acceptance, compare only its already committed source. The restriction
        # to the original offset still applies if no current clock is available.
        # A signed record cannot be expanded to a future charge, even if its triggering row
        # disappeared and there is no remaining row before the original observation time.
        require(natural(at) and at<=REGISTERED["registration"]["policy"]["window_ms"]
                and natural(accepted) and start+at<=accepted
                and (stored or service_now(s) is not None and accepted<=s["now_ms"]),"invalid-observation-time")
        cutoff=at if cutoff is None else min(at,cutoff)
        until=at if until is None else min(until,accepted-start)
    return prefix_record(s,until,cutoff,guard.get("live_only",False))


def observation(s,stored=False):
    """The sole reconstruction rule for first issue, replay and history verification."""
    guard=s.get("protection",{})
    current=observation_prefix(s,stored)
    reading,proof=protected_reading(current,guard.get("retained",{}))
    if "evidence_ms" in guard or guard.get("reason")=="evidence":
        reading["gaps"].append("evidence")
    if "chain_ms" in guard or guard.get("reason")=="chain":
        reading["gaps"].append("chain")
    when=start_time(s)+current["at"]
    hold=bool(reading["breaches"] or reading["gaps"])
    stop=min(when,guard.get("first_ms",when)) if hold else None
    return dict(observed=when,first_stop_ms=stop,receipt=proof,**reading)


def observation_valid(s,stored=False):
    try:
        guard=s.get("protection",{})
        return (start_time(s) is not None and (stored or service_now(s) is not None and "clock_unavailable" not in guard)
                and "changed" not in guard and ("basis" not in guard or guard["basis"]==impaired_basis(s))
                and digest(s["alarm"])==digest(observation(s,stored)))
    except (ValueError,TypeError,KeyError,AttributeError,IndexError,OverflowError):
        return False


def recovery_context(s):
    start=start_time(s)
    now=service_now(s)
    if not natural(start) or not natural(now) or now<start+REGISTERED["registration"]["policy"]["window_ms"]:
        return False
    offset,reading,proof = alarm_record(s)
    if "protection" in s:
        notice = s["protection"]
        if (notice.get("reason")!="limit" or notice.get("incidents") or notice.get("withdrawn")
                or notice.get("receipt")!=proof or digest(notice.get("reading"))!=digest(reading)
                or notice["first_ms"]!=s["alarm"]["observed"]):
            return False
    return (offset==REGISTERED["registration"]["policy"]["window_ms"]
            and reading["breaches"]==["latency"] and not reading["gaps"] and observation_valid(s))


def replay_context(s,token):
    # Receipt content includes both copies, the independent original, and every preceding approval.
    keys = ("grant watermark scope binding check limits lease_until old next active pointer "
            "parts fenced v68 seal predictions initial_complete evidence_ok delivery_ok shadow "
            "old_valid compatible decision_valid calibration_only b68 decisions events outbox "
            "issued_ms prior_ms last_ms alarm signed commits attest batch protection").split()
    earlier = [{k:v for k,v in s[ledger].items() if k!=token} for ledger in ("accepted","receipts")]
    context = [{k:s.get(k) for k in keys},earlier]
    try:
        return digest(context)
    except (ValueError,TypeError):
        # Corrupt, non-JSON evidence is quarantined. It cannot prevent a safety receipt.
        return digest(["malformed",repr(context)])


def authorized(s):
    return (type(s) is dict and s.get("authorized") is True
            and type(s.get("grant")) is int and s["grant"]==1)


def referral_packet(s,key,ident,issued):
    """Recompute a new docket for the same verified material. No decision or switch here."""
    undo=ident=="d9"
    old=s["retired"][ident]
    ref=dict(pointer=s["pointer"],detected_ms=old["detected_ms"],approval=s["signed"][ident])
    require(digest(old)==digest(dict(ref,stamp=digest([ident,ref]))) and "revision_required" not in s
            and natural(issued) and natural(service_now(s)) and issued<=s["now_ms"]
            and (old["detected_ms"] is None or old["detected_ms"]<=issued)
            and time_ok(s) and signed_inputs_ok(s,undo),"cannot-refile")
    # Restoration of a missing source does not create a new blind study. Reproduce the exact
    # original evaluation. A changed subject, history, permission or outcome needs another study.
    current=monitoring(s) if undo else exercise()["v68"]
    require(digest(current)==s["decisions"][ident]["evaluation"],"different-evaluation")
    batch=digest([key,ident,old,issued,s["attest"][ident],s["scope"],s["watermark"],s["grant"],
                  s["accepted"],s["commits"],s.get("alarm"),current])
    evaluation=("b68/" if undo else "v68/")+batch
    job=("J9/" if undo else "J8/")+batch
    prior,target=(s["next"],s["old"]) if undo else (s["old"],s["next"])
    binding,check=receipt("restore" if undo else "shadow",prior,target,s["scope"],
                          digest([batch,current]),current["back" if undo else "pred"],s["check"]["validUntil"])
    binding["job"]=check["job"]=job
    require(F["admissible"](check,binding,s["now_ms"],s["limits"]),"shadow-recheck")
    request=deepcopy(REGISTERED["requests"]["recheck" if undo else "review"])
    request["key"]="review/"+batch
    request["body"]["evaluation"]=evaluation
    return dict(batch=batch,job=job,retired=ident,evaluation=evaluation,issued_ms=issued,
                state="AWAIT_RECHECK",review=request,proof=digest([binding,check]))


def replacement(s,key,ident):
    """Internal, bounded resubmission witness. All original approvals and receipts stay intact."""
    def result(status,data=None):
        code={200:"OK",403:"DENIED",409:"CONFLICT",410:"RETIRED",422:"INVALID"}[status]
        return dict(wire="study/1",key=key if type(key) is str and key.strip() else None,status=status,
                    code=code,snapshot=data["review"]["snapshot"] if data else None,data=deepcopy(data))
    if not authorized(s):
        return result(403)
    replay=False
    try:
        protect(s)
        retire_invalid_approval(s)
        if type(key) is not str or not key.strip() or type(ident) is not str or not ident.strip():
            return result(422)
        if "quarantine" in s or service_now(s) is None:
            seen=any(type(s.get(k)) is dict and key in s[k] for k in ("filed","referrals","withdrawals"))
            return result(410 if seen else 409)
        packets=s.get("referrals",{})
        removed=s.get("withdrawals",{})
        filed=s.get("filed",{})
        replay=key in packets or key in filed or key in removed
        if ident not in s.get("retired",{}) or ident not in ("d8","d9"):
            return result(409)
        if replay:
            if key in removed or key not in filed:
                return result(410)
            original=packets[key]
            rebuilt=referral_packet(s,key,ident,original["issued_ms"])
            require(digest(rebuilt)==digest(original),"docket-drift")
            return result(200,original)
        if (set(packets)!=set(filed) or not set(removed)<=set(filed)
                or any(digest([k,r])!=filed[k] or key==r["review"]["key"] for k,r in packets.items())
                or any(r[0]["key"]==key for r in s["receipts"].values()) or set(packets)-set(removed)
                or any(key==r["key"] for r in REGISTERED["requests"].values())
                or any(v is not None and s["now_ms"]<v for v in removed.values())):
            return result(409)
        docket=referral_packet(s,key,ident,s["now_ms"])
        s.setdefault("referrals",{})[key]=docket
        s.setdefault("filed",{})[key]=digest([key,docket])
        s["retention"]=retention_record(s)
        return result(200,docket)
    except (ValueError,TypeError,KeyError,AttributeError,IndexError,OverflowError,OSError):
        return result(410 if replay else 409)


def verify_referral(s,review):
    """Only the admission side of u1/u4, before an independent reviewer acts."""
    if not authorized(s):
        return False
    try:
        protect(s)
        retire_invalid_approval(s)
        if "quarantine" in s:
            return False
        for key,packet in s.get("referrals",{}).items():
            if type(packet) is dict and review==packet.get("review"):
                return replacement(s,key,packet.get("retired"))["status"]==200
    except (ValueError,TypeError,KeyError,AttributeError,IndexError,OverflowError,OSError):
        return False
    return False


def transact(s, request):
    # A missing or malformed authority record must take precedence over request and replay errors.
    if not authorized(s):
        key = request.get("key") if type(request) is dict else None
        if type(key) is not str or not key.strip():
            key = None
        return dict(wire="study/1",key=key,status=403,code="DENIED",snapshot=None,data=None)
    try:
        protect(s)
        retire_invalid_approval(s)
        return apply_ticket(s,request)
    except (ValueError,KeyError,TypeError,IndexError,AttributeError,OverflowError,OSError):
        # Errors while rebuilding trusted inputs occur before the local draft is committed.
        key = request.get("key") if type(request) is dict else None
        return dict(wire="study/1",key=key,status=409,code="CONFLICT",snapshot=None,data=None)


def apply_ticket(s, request):
    """Finite replay. Caller identities, immutable bindings and receipts come from the fixture."""
    key = request.get("key") if isinstance(request,dict) else None
    if not isinstance(key,str) or not key.strip():
        key = None
    def answer(status, data=None):
        code = {200:"OK",403:"DENIED",409:"CONFLICT",410:"RETIRED",422:"INVALID",503:"UNAVAILABLE"}
        return dict(wire="study/1",key=key,status=status,code=code[status],
                    snapshot=request["snapshot"] if status==200 else None,data=data)
    if s["authorized"] is not True or type(s["grant"]) is not int or s["grant"] != 1:
        return answer(403)
    if not key or set(request) != set(D["requests"]["review"]) or request["wire"] != "study/1":
        return answer(422)
    op,body = request["op"],request["body"]
    if (not all(type(x) is str and x.strip() for x in (op,request["study"],request["rev"],request["snapshot"]))
            or not isinstance(body,dict)
            or not all(type(x) is str and x.strip() for x in body.values())):
        return answer(422)
    possible = {k:v for k,v in D["requests"].items() if v["op"]==op and set(body)==set(v["body"])}
    if not possible:
        return answer(422)
    name = next((k for k,v in possible.items() if v["body"].get("evaluation")==body.get("evaluation")),None)
    if name is None:
        return answer(409)
    token = op+"/"+key
    # A disputed case can still report its own independent stop. It cannot borrow or
    # replay an ordinary period result by putting back the missing material.
    safety = (name=="observe" and s["pointer"]=="r8" and same_monitor(s) and type(s.get("protection")) is dict
              and "chain_ms" in s["protection"])
    held = "quarantine" in s or service_now(s) is None or s.get("retired") or "revision_required" in s and not safety
    if token in s["receipts"] or token in s["accepted"]:
        try:
            stage,when=accepted_at(s,token)
            prior,recorded,context = s["receipts"][token]
            if prior != request:
                return answer(409)
            if (held
                    or stage!=name or digest(s["accepted"][token])!=digest(acceptance(s,token,stage,when))
                    or replay_context(s,token) != context
                    or name=="observe" and (not alarm_time_ok(s) or not observation_valid(s))
                    or name!="observe" and (not history_ok(s) or not time_ok(s)
                        or s["now_ms"]>=s["check"]["validUntil"] or not source_valid(s))
                    or name in ("recheck","revert") and (not recovery_context(s)
                        or digest(s["b68"])!=digest(monitoring(s)))
                    or name in ("review","recheck") and s["decisions"].get(recorded["data"]["decision"])
                    != decision(s, name=="recheck")):
                return answer(410)
        except (ValueError,KeyError,TypeError,IndexError,AttributeError,OverflowError,OSError):
            return answer(410)
        return deepcopy(recorded)
    if (held or request != dict(possible[name],key=key)
            or body["expected"] != s["pointer"]):
        return answer(409)
    undo = name in ("recheck","revert")
    if name == "observe":
        if not alert_target(s):
            return answer(409)
        start = start_time(s)
        if not natural(start) or not natural(s["now_ms"]) or s["now_ms"]<start:
            return answer(409)
        if "source" not in s.get("protection",{}):
            # The simulated monitor reaches the next trigger or period close. Its clock and
            # safety journal are independent of publication, even when signing fails below.
            reached=start+prefix_record(s)["at"]
            if reached>s["now_ms"]:
                s["now_ms"]=reached
                protect(s)
        if "quarantine" in s:
            return answer(409)
    t = deepcopy(s)
    if name == "observe":
        alarm=observation(t)
        observe_ms=alarm["observed"]
        hold=alarm["first_stop_ms"] is not None
        t.update(watermark=3,fenced=hold,now_ms=max(observe_ms,t["now_ms"]),issued_ms=observe_ms,
                 lease_until=observe_ms+1000,alarm=alarm)
    else:
        if not (current_r8(t) if undo else history_ok(t)):
            return answer(409)
        if name=="recheck":
            if (not t["fenced"] or "alarm" not in t or not time_ok(t) or not recovery_context(t)):
                return answer(409)
            b = monitoring(t)
            t["b68"] = b
            t["binding"],t["check"] = receipt("restore",t["next"],t["old"],t["scope"],
                                               digest(b),b["back"],t["issued_ms"]+2000)
        if not allowed(t,undo,s):
            return answer(409)
        vote = decision(t,undo)
        ident = vote["id"]
        if name in ("review","recheck"):
            if ident in t["decisions"]:
                return answer(409)
            t["decisions"][ident] = vote
            t["signed"][ident] = digest(vote)
            original = dict(vote=deepcopy(vote),binding=deepcopy(t["binding"]),check=deepcopy(t["check"]))
            t["attest"][ident] = dict(original,stamp=digest(original))
        else:
            if t["decisions"].get(ident) != vote:
                return answer(409)
            event = dict(id="r9" if undo else "r8",prior=t["pointer"],decision=ident,
                         sequence=9 if undo else 8,effective=t["now_ms"],scope=vote["scope"],
                         target=vote["subject"],rollback_to="r7" if undo else None,action=op)
            t["commits"][event["id"]] = dict(event=deepcopy(event),
                    stamp=digest([t["attest"][ident]["stamp"],event]))
            t["events"].append(event)
            t["outbox"].append(deepcopy(event))
            t.update(pointer=event["id"],active=event["target"],parts=[event["target"]]*2,fenced=False)
    if t["fail_before_commit"]:
        return answer(503)
    t["last_ms"] = t["now_ms"]
    response = answer(200,stage_evidence(t,name)[1])
    t["receipts"][token] = (deepcopy(request),deepcopy(response),replay_context(t,token))
    t["accepted"][token] = acceptance(t,token,name,t["last_ms"])
    if name=="activate":
        t["publication_time"]=publication_time(t,token)
        t["time_ref"]=digest(t["publication_time"])
        t["monitor_history"]=[]
        t["monitor_receipt"]=monitor_snapshot(t,0)["receipt"]
    if name!="observe" and not history_ok(t):
        return answer(409)
    s.update(t)
    return response


def rejected(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError("expected rejection")


def issue_cycle(events, cursor, recorded, scope, watermark, base):
    # In this teaching stream offsets are consecutive. Duplicate source events at new offsets are benign.
    sink = deepcopy(recorded)
    offsets = {seq:event for event,(_,_,seqs) in sink.items() for seq in seqs}
    require(set(offsets)==set(range(1,cursor+1)) and len(offsets)==sum(len(x[2]) for x in sink.values()),
            "incomplete-cursor")
    for seq, event, root, series in events:
        require(type(seq) is int and seq>0 and all(type(v) is str and v for v in (event,root,series)),
                "invalid-event")
        require(event not in sink or tuple(sink[event][:2]) == (root,series),"event-conflict")
        if seq <= cursor:
            require(offsets.get(seq)==event,"offset-conflict")
            continue
        if seq != cursor+1:
            break
        offsets[seq] = event
        sink.setdefault(event,(root,series,[]))[2].append(seq)
        cursor = seq
    trigger = len({g for _,g,_ in sink.values()}) >= R["policy"]["issue_groups"]
    return cursor, sink, digest([scope,watermark,base]) if trigger else None


def no_business_write(before,after):
    if before.get("monitor_history")!=after.get("monitor_history"):
        assert before["pointer"]=="r8" and monitor_intact(after)
        n=len(before["monitor_history"])
        assert before["monitor_history"]==after["monitor_history"][:n]
        before=dict(before,monitor_history=after["monitor_history"],monitor_receipt=after["monitor_receipt"])
    if "retired" not in before and "retired" in after:
        ident="d8" if before["pointer"]=="r7" else "d9"
        assert set(after["retired"])=={ident} and after["retired"][ident]["pointer"]==before["pointer"]
        assert before["pointer"]=="r7" or before["fenced"]
        assert after["retention"]==retention_record(after)
        before=dict(before,retired=after["retired"],retention=after["retention"])
        if "revision_required" in after:
            assert after["revision_required"]==after["retired"][ident]["detected_ms"]
            before=dict(before,revision_required=after["revision_required"])
    if "revision_required" not in before and "revision_required" in after:
        assert before["pointer"] in ("r8","r9") and not history_ok(before)
        assert after["retention"]==retention_record(after)
        before=dict(before,revision_required=after["revision_required"],retention=after["retention"])
    if "protection" in after and before.get("protection")!=after["protection"]:
        record = after["protection"]
        assert before["pointer"]=="r8" and after["fenced"] and record["pointer"]=="r8"
        if record["reason"]=="clock":
            assert after["quarantine"] and record["detected_ms"] is record["first_ms"] is None
            before=dict(before,quarantine=True)
        else:
            assert record["reason"] in ("evidence","chain","limit") and record["first_ms"]<=record["detected_ms"]
        assert after["stop_receipt"]==digest(record)
        if "protection" in before:
            old=before["protection"]
            assert record["first_ms"]<=old["first_ms"] and record["detected_ms"]==old["detected_ms"]
            assert same_monitor(after)
            assert all(record[k]==v for k,v in old.items() if k not in ("first_ms","reason","monitor"))
        before = dict(before,fenced=True,protection=record,stop_receipt=after["stop_receipt"])
    return before==after


def regression(s):
    """Expert round 1. Alter exactly one approved input or replay precondition per copy."""
    def call(z, name, code):
        before = deepcopy(z)
        response = transact(z,z["requests"][name])
        assert response["status"]==code, (name,response)
        if code!=200:
            assert no_business_write(before,z) and response["data"] is response["snapshot"] is None
        return response

    rows = expand(D)
    for flag in (False,True):
        row = deepcopy(C["source"]["rows"][0])
        row["c1"]["empty"]=True
        assert classify(C["prefix"](row),flag)=="U"
        row["c1"].update(empty=False,open=False,trapped=True,close=[8500,9500,1])
        assert classify(C["prefix"](row),flag)=="U"
    bundle = deepcopy(C["model"])
    for forgery in ("task","support"):
        try:
            if forgery=="task":
                C["model"]["prompt"]["rows"][0][1]="gather"
            else:
                C["model"]["reply"]["support"]=["p","r"]
            rejected(isolate,D,C["source"]["handoff"])
            call(deepcopy(s),"review",409)
        finally:
            C["model"].clear()
            C["model"].update(deepcopy(bundle))
    for key,to in (("V3-4","N"),("V3-3","Z"),("V1-4","Z"),("V1-5","N"),("V1-6","N")):
        corrupt=dict(s["predictions"],**{key:to})
        test=compare(rows,s["v68"]["baseline"],corrupt,s["v68"]["ref"],V)
        assert not test["both"]["ok"] and not test["P"]["ok"]
    for key in ("after","resultWitnesses"):
        for remove in (True,False):
            item = D[key].pop("V1-3")
            try:
                if not remove:
                    D[key]["V1-3"]="delivered" if key=="after" else dict(item,status="delivered")
                changed=exercise()
                assert not changed["evidence_ok"]
                call(changed,"review",409)
                call(changed,"activate",409)
            finally:
                D[key]["V1-3"]=item
    print("Repairs: C prompt / reply and both contradictory prefixes refused; five state swaps and four outcome changes rejected.")
    approved=deepcopy(s)
    approved["now_ms"]=5100
    call(approved,"review",200)
    for data,key,replacement in [
            (D["sealedSets"],"shared",["V1"]), (D["calibration"],"K1","UUUUUU"),
            (D["registry"]["K2"][5],2,63), (D["registry"]["V1"][5],0,47),
            (D["old"]["environment"],"prompt","different"),
            (D["performance"]["shadow"],"retry",5),(D["performance"]["baseline"],"retry",3)]:
        saved=data[key]
        try:
            data[key]=replacement
            call(deepcopy(approved),"review",410)
            call(deepcopy(approved),"activate",409)
        finally:
            data[key]=saved
    early=dict(deepcopy(approved),now_ms=5050)
    call(early,"review",410)
    call(early,"activate",409)
    live=deepcopy(approved)
    call(live,"activate",200)
    fenced=deepcopy(live)
    call(fenced,"observe",200)
    assert "b68" not in fenced and fenced["fenced"]
    assert fenced["now_ms"]==86405100
    for value in (4001,86405099,fenced["lease_until"]):
        broken=dict(deepcopy(fenced),now_ms=value)
        call(broken,"observe",410)
        call(broken,"recheck",409)
        call(broken,"revert",409)
    ready=deepcopy(fenced)
    ready["now_ms"]+=100
    call(ready,"recheck",200)
    assert ready["b68"]["duties"]["initial"]==(10,10)
    assert ready["check"]["job"]=="J9"
    early=dict(deepcopy(ready),now_ms=ready["now_ms"]-1)
    call(early,"recheck",410)
    call(early,"revert",409)
    call(deepcopy(ready),"revert",200)
    def bad_restore():
        state=deepcopy(live)
        assert call(state,"observe",200)["data"]["p95_ms"]==251
        call(state,"observe",200)
        assert state["fenced"] and "b68" not in state
        call(state,"recheck",409)
        call(state,"revert",409)
        call(deepcopy(ready),"recheck",410)
        call(deepcopy(ready),"revert",409)
        return state
    for key,bad in (("monitorBlind",None),("restoreO0",None),
                    ("monitorBlind",{"M1":["NEENZU","NEENZU"]}),
                    ("monitorBlind",dict(D["monitorBlind"],M1=["NEENZU","NEENZU"])),
                    ("monitorBlind",dict(D["monitorBlind"],M1=["BEENZU","BEUNZU"])),
                    ("monitorBlind",dict(D["monitorBlind"],M1=["BEENZN","BEENZN"])),
                    ("monitorBlind",dict(D["monitorBlind"],M1=["BEEZZU","BEEZZU"])),
                    ("restoreO0",D["o0"])):
        actual=D.pop(key)
        try:
            if bad is not None:
                D[key]=bad
            broken=bad_restore()
        finally:
            D[key]=actual
        broken["requests"]["recheck"]["key"]="u4-renewed"
        call(broken,"recheck",200)
    for bad in (None,dict(D["performance"]["restore"],elapsed=[]),
                dict(D["performance"]["restore"],elapsed=[[80,6],[160,5]]),
                dict(D["performance"]["restore"],elapsed=[[80,7],[251,5]]),
                dict(D["performance"]["restore"],fixed=-1),
                dict(D["performance"]["restore"],retry=True)):
        actual=D["performance"].pop("restore")
        try:
            if bad is not None:
                D["performance"]["restore"]=bad
            bad_restore()
        finally:
            D["performance"]["restore"]=actual
    for i in range(10):
        for variant in ("missing","swap","foreign"):
            saved=D["restoreO0"]
            D["restoreO0"]=deepcopy(saved)
            try:
                items=D["restoreO0"]["items"]
                if variant=="missing":
                    items.pop(i)
                    items.append(items[0])
                elif variant=="foreign":
                    items[i]=D["o0"]["items"][i]
                else:
                    items[i][-1],items[i-1][-1]=items[i-1][-1],items[i][-1]
                call(deepcopy(fenced),"recheck",409)
                call(deepcopy(ready),"revert",409)
            finally:
                D["restoreO0"]=saved
    print("Repairs: independent alarm commit before 14 bad M/J9 inputs; 30 missing/swapped O0 cases blocked at approval and switch.")
    src=[(1,"n1","a","s1"),(2,"n1","a","s1"),(3,"n2","b","s2")]
    args=(s["scope"],2,s["active"])
    cursor,sink,_=issue_cycle(src,0,{},*args)
    persisted=json.loads(F["canon"](sink))
    assert issue_cycle(src,cursor,persisted,*args)[:2]==(cursor,persisted)
    for malformed in ((1,"n1","other","s1"),(1,"n2","b","s2"),(4,"n1","other","s1")):
        rejected(issue_cycle,src+[malformed],0,{},*args)
        rejected(issue_cycle,[malformed],cursor,sink,*args)
    print("Repairs: transition and replay lower bounds checked; three event conflicts rejected live and after restart.")


def limit_regression(seed):
    def step(state,name,expect):
        req=state["requests"][name]
        before=deepcopy(state)
        out=transact(state,req)
        assert out["status"]==expect, (name,expect,out)
        if expect==200:
            after=deepcopy(state)
            assert transact(state,req)==out and state==after
        else:
            if expect==503 and name=="observe":
                before["now_ms"]=start_time(before)+R["policy"]["window_ms"]
                assert state["fenced"] and state["now_ms"]==before["now_ms"]
            assert out["data"] is out["snapshot"] is None and no_business_write(before,state)
        return out["data"]
    for opened,when,known,want in ((False,9999,11500,"B"),(False,10001,11500,"U"),
                                   (True,11999,12500,"N"),(True,12001,12500,"U")):
        row=deepcopy(C["source"]["rows"][0])
        row["c0"]["open"]=opened
        row["c1"].update(open=False,trapped=True,close=[when,known,1])
        p=C["prefix"](row)
        assert all(classify(p,version)==want for version in (False,True))
    names=["review","activate","observe","recheck","revert"]
    chain=[deepcopy(seed)]
    for i,name in enumerate(names):
        state=deepcopy(chain[-1])
        if i in (1,4):
            state["now_ms"]+=10
        step(state,name,200)
        chain.append(state)
        req=state["requests"][name]
        token=req["op"]+"/"+req["key"]
        for field in ("body","response","clock"):
            bad=deepcopy(state)
            if field=="response":
                bad["receipts"][token][1]["data"]["x"]="stale"
            elif field=="clock":
                bad["accepted"][token]["when"]+=1
            else:
                bad["receipts"][token][0]["body"]["expected"]="r1"
            step(bad,name,410)
            if i==1:
                event=step(bad,"observe",200)
                assert "chain" in event["gaps"] and bad["fenced"]
            if i<4:
                step(bad,names[i+1 if i!=1 else 3],409)
    faults=0
    for stage in range(6):
        for copies in (["events"],["outbox"],["events","outbox"]):
            for kind in (("early",) if stage<2 else ("sequence","effective","target","action","scope",
                                    "prior","rollback_to","decision","id","missing","shifted")):
                state=deepcopy(chain[stage])
                for key in copies:
                    if kind=="early":
                        state[key].append(deepcopy(chain[2]["events"][0]))
                    elif kind=="missing":
                        state[key].pop()
                    elif kind=="shifted":
                        state[key][-1]["effective"]-=1
                    else:
                        state[key][-1][kind]={"sequence":8 if stage==5 else 9,"effective":4010}.get(kind,"x")
                if stage:
                    step(state,names[stage-1],410)
                if stage==2:
                    assert "chain" in step(state,"observe",200)["gaps"] and state["fenced"]
                if stage<5:
                    step(state,names[stage if stage!=2 else 3],409)
                faults+=1
    assert faults==138
    print("C closure B/U/N/U. E: 15 altered receipts and 138 premature or damaged event histories refused.")
    source=D["performance"]
    alarm=source["alarm"]
    try:
        for net,p95 in product((399,400,401,None),(249,250,251,None)):
            source["alarm"]=dict(each=6,fixed=net-72 if net else None,retry=0,
                                 elapsed=[[60,10],[p95,2]] if p95 else None,timeout=0)
            state=deepcopy(chain[2])
            data=step(state,"observe",200)
            bad=net in (401,None) or p95 in (251,None)
            assert data["net"]==net and data["p95_ms"]==p95 and state["fenced"]==bad
            assert data["breaches"]==[k for k,v,cap in (("cost",net,400),("latency",p95,250)) if v and v>cap]
            assert data["gaps"]==[k for k,v in (("cost",net),("latency",p95)) if v is None]
            for name in names[3:]:
                step(state,name,200 if net in (399,400) and p95==251 else 409)
        for slot in ("each","retry","fixed","elapsed"):
            source["alarm"]=dict(alarm,fixed=329)
            source["alarm"].pop(slot)
            state=deepcopy(chain[2])
            data=step(state,"observe",200)
            assert ("cost" if slot=="elapsed" else "latency") in data["breaches"]
            step(state,"recheck",409)
        source["alarm"]=dict(alarm,timeout=1)
        state=deepcopy(chain[2])
        data=step(state,"observe",200)
        assert data["breaches"]==["latency","timeout"] and data["gaps"]==["count"]
        step(state,"recheck",409)
        for field,value,status in (("now_ms",5009,409),("fail_before_commit",True,503)):
            state=deepcopy(chain[2])
            state[field]=value
            step(state,"observe",status)
        del source["alarm"]
        for when in (1,999999999):
            state=deepcopy(chain[2])
            state["commits"]["r8"]["event"]["effective"]=when
            state["live"]=deepcopy(D["guard"]["onlineCases"])
            data=step(state,"observe",200)
            assert data["observed_ms"]==5063 and data["breaches"]==["cost"] and data["gaps"]==["chain"]
            step(state,"recheck",409)
    finally:
        source["alarm"]=alarm
    live=dict(offset_ms=3,completed=2,settled=80,held=320,timeout=0)
    for change,gap in ((dict(completed=1),"count"),(dict(completed=13),"count"),
                       (dict(settled=79),"cost"),(dict(settled=93),"cost")):
        state=deepcopy(chain[2])
        state["live"]=[live,dict(live,offset_ms=7,held=0,**change)]
        data=step(state,"observe",200)
        assert data["gaps"]==[gap] and data["observed_ms"]==5010+(86400000 if change.get("settled")==93 else 7)
        step(state,"recheck",409)
    print("E: 16 cost and latency pairs, four missing components, two damaged clocks and four live conflicts checked.")


def originals_regression(seed):
    """Blind sources, separate adjudication epochs, revocation on the first authorized read."""
    changed = C["supplement_rows"]()
    replacement = C["supplement_handoff"](changed)
    assert C["verify_supplement"](changed,replacement) and replacement["status"]=="AWAIT_RECHECK"
    assert [replacement[k] for k in ("representative","edge","counter")]==["EY-04","EY-01","EY-02"]
    assert C["fingerprint"](replacement)!=seed["v68"]["proposalFingerprint"]
    rejected(isolate,D,replacement)
    ballot = D["blind"]["V1"]
    rejected(labels,D,"monitorBlind",seed)
    invalid = []
    def add(base,field,value):
        trial=deepcopy(base)
        trial[field]=value
        return trial
    for pair in [["BE?NZU","BE-NZU"],["BEENZU","BE!NZU"],[None,ballot[1]],list(reversed(ballot)),
                 [ballot[0],"BENNZU"],[list(ballot[0]),ballot[1]],ballot[:1],ballot+["BEENZU"]]:
        invalid.append(("blind",add(D["blind"],"V1",pair)))
    for k,v in dict(by="a",at=3900,basis=True,result="U",unit="V1-2",source="R2/3",match="Fb/3",
                    prefix="other",round=True,window=None,snapshot="Early-3",votes=[["V-a","U"],["V-b","E"]]).items():
        invalid.append(("ruling",{"V1-3":add(D["ruling"]["V1-3"],k,v)}))
    invalid.append(("ruling",{"V1-3":dict(D["ruling"]["V1-3"],basis="x10.start[0]=20001 exclusive")}))
    for unit in ("M1-1","M1-3","V1-1","V2-7"):
        invalid.append(("ruling",add(D["ruling"],unit,dict(by="c",result="B",basis=True))))
    for k,v in (("id","M-a"),("by","b"),("seal","other"),("at",3499)):
        packet=deepcopy(D["validationVotes"])
        packet["originals"][0][k]=v
        invalid.append(("validationVotes",packet))
    for field,wrong in invalid:
        # Fail at the campaign input boundary, before any decision can be issued.
        original=D[field]
        try:
            D[field]=wrong
            rejected(exercise)
        finally:
            D[field]=original

    def call(state,name,code):
        out=transact(state,state["requests"][name])
        assert out["status"]==code,(name,code,out)
        if code!=200:
            assert out["snapshot"] is out["data"] is None
        return out["data"]
    live=deepcopy(seed)
    call(live,"review",200)
    call(live,"activate",200)
    held=deepcopy(live)
    call(held,"observe",200)
    signed=deepcopy(held)
    call(signed,"recheck",200)
    # Replacing or withholding all future recovery materials does not change J8 or monitoring.
    hidden={k:D.pop(k) for k in ("monitorBlind","monitorVotes","monitorRuling","restoreO0")}
    try:
        assert exercise()["seal"]==seed["seal"]
        state=deepcopy(live)
        call(state,"observe",200)
        assert state==held
        call(state,"recheck",409)
    finally:
        D.update(hidden)
    later = [("monitorRuling",None),("monitorRuling",D["ruling"]),
             ("monitorRuling",{"M1-3":dict(by="c",result="E",basis=True)}),
             ("monitorVotes",D["validationVotes"])]
    for pair in [["?EENZU","-EENZU"],["BEENZU","BE!NZU"],["BEENZU","BEUNZU"],[None,"BEENZU"]]:
        later.append(("monitorBlind",add(D["monitorBlind"],"M1",pair)))
    for k,v in (("blind_a",0),("arbitrate",86400000),("evaluate",86400001)):
        packet=deepcopy(D["monitorVotes"])
        packet["header"]["times"][k]=v
        later.append(("monitorVotes",packet))
    for k,wrong in later:
        original=D[k]
        try:
            D[k]=wrong
            assert source_valid(held)
            call(deepcopy(held),"observe",200)
            call(deepcopy(held),"recheck",409)
            call(deepcopy(signed),"recheck",410)
            call(deepcopy(signed),"revert",409)
        finally:
            D[k]=original

    alarm=D["performance"]["alarm"]
    losses=[(D["resultWitnesses"],"V1-3",None),(D["after"],"V1-3",None),(D,"ruling",{}),
            (D["blind"],"V1",list(reversed(ballot))),(D["o0"],"items",D["o0"]["items"][:-1]),
            (D["sealedSets"],"earlyReaders",["ed1"]),(D["validationVotes"],"source","other"),
            (C["source"],"handoff",replacement)]
    try:
        D["performance"]["alarm"]=dict(alarm,elapsed=[[60,10],[250,2]])
        stable=deepcopy(live)
        normal=call(stable,"observe",200)
        assert normal["state"]=="stable" and normal["first_stop_ms"] is None
        delayed=deepcopy(live)
        delayed["outbox"].pop()
        call(delayed,"activate",410)
        assert delayed["protection"]["first_ms"]==5000 and delayed["fenced"]
        journal=call(delayed,"observe",200)
        assert journal["first_stop_ms"]==5000 and journal["observed_ms"]==86405000
        assert journal["gaps"]==["chain"] and delayed["alarm"]["first_stop_ms"]==5000
        faults = [
            lambda s:s["attest"]["d8"].pop("stamp"),
            lambda s:s["decisions"]["d8"].update(scope="other"),
            lambda s:s["signed"].pop("d8"),
            lambda s:s["check"].update(job="other"),
            lambda s:s["commits"]["r8"].pop("stamp"),
            lambda s:s["outbox"].pop(),
            lambda s:s["events"][0].update(sequence=99),
            lambda s:s["parts"].pop(),
            lambda s:s.update(shadow=False)]
        for initial,action in ((live,"activate"),(stable,"observe")):
            for fault in faults:
                state=deepcopy(initial)
                fault(state)
                call(state,action,410)
                assert state["fenced"] and state["protection"]["first_ms"]==state["now_ms"]
                assert state["receipts"]==initial["receipts"]
        for obj,key,wrong in losses:
            original=obj.pop(key)
            try:
                if wrong is not None:
                    obj[key]=wrong
                fresh=deepcopy(live)
                fresh["now_ms"]+=17
                report=call(fresh,"observe",200)
                assert report["state"]=="fenced" and report["observed_ms"]==report["first_stop_ms"]==5017
                assert "evidence" in report["gaps"] and report["p95_ms"] is None
                assert report==call(fresh,"observe",200)
                earlier=deepcopy(live)
                earlier["now_ms"]+=17
                earlier["live"]=[dict(offset_ms=7,completed=1,settled=399,held=2,timeout=0)]
                call(earlier,"activate",410)
                assert earlier["protection"]["first_ms"]==5007 and earlier["fenced"]
                old=deepcopy(stable)
                call(old,"observe",410)
                assert old["fenced"] and old["receipts"]==stable["receipts"] and old["pointer"]=="r8"
                denied=dict(deepcopy(stable),grant=None)
                call(denied,"observe",403)
                assert denied==dict(stable,grant=None)
                pending=deepcopy(signed)
                call(pending,"revert",409)
                assert pending["fenced"] and "protection" in pending
            finally:
                obj[key]=original
            call(old,"observe",410)
            call(fresh,"recheck",409)
            report=call(earlier,"observe",200)
            assert report["observed_ms"]==5007 and report["breaches"]==["reserved"]
            assert "evidence" in report["gaps"] and all(z["fenced"] for z in (old,earlier,fresh))
    finally:
        D["performance"]["alarm"]=alarm
    print("V originals and rulings refused",len(invalid),"M packets refused",len(later),
          "activation losses fenced",len(losses),"invalid histories or shadow",2*len(faults),
          "supplement stays separate")


def boundary_regression(seed):
    """A first authorized operation may be a retry, with no monitoring request yet."""
    def call(state,op,expect):
        q = state["requests"][op] if type(op) is str else op
        response = transact(state,q)
        assert response["status"]==expect,(op,response)
        if expect!=200:
            assert response["data"] is response["snapshot"] is None
        return response["data"]
    active=deepcopy(seed)
    for action in ("review","activate"):
        call(active,action,200)
    q=active["requests"]["review"]
    bad=dict(q,body=dict(q["body"],evaluation="unregistered"))
    def sample(ms,net,held=0,timeout=0):
        return dict(offset_ms=ms,completed=1,settled=net,held=held,timeout=timeout)
    limit=sample(7,401)
    def at(ms,*rows):
        return dict(deepcopy(active),now_ms=ms,live=list(rows))
    for entry,code in [(limit,"cost"),(sample(7,399,2),"reserved"),(sample(7,39,0,1),"timeout")]:
        for op,status in [("activate",410),("review",410),("recheck",409),("revert",409),
                          (bad,409),({},422)]:
            state=at(5017,sample(18,False),entry)
            call(state,op,status)
            assert state["fenced"] and state["protection"]["first_ms"]==5007
            assert state["receipts"]==active["receipts"] and state["events"]==active["events"]
            msg=call(state,"observe",200)
            assert msg["breaches"]==[code] and not msg["gaps"] and msg["first_stop_ms"]==5007
            assert call(state,"observe",200)==msg
    for entry in (sample(18,401),sample(18,False),sample(7,399,1),sample(7,400)):
        state=at(5017,entry)
        call(state,"activate",200)
        assert not state["fenced"] and "protection" not in state
    for key in ("grant","authorized"):
        state=at(5017,limit)
        del state[key]
        before=deepcopy(state)
        call(state,bad,403)
        assert state==before
    state=at(6007,limit)
    call(state,"activate",410)
    assert call(state,"observe",200)["first_stop_ms"]==5007
    call(state,"observe",410)
    assert state["fenced"]
    state=at(5017,limit,sample(7,None,0,1))
    call(state,"activate",410)
    report=call(state,"observe",200)
    assert report["net"]==401 and set(report["breaches"])=={"cost","timeout"} and report["gaps"]==["cost"]
    for first in ("batch","loss","earlier"):
        state=at(5017,sample(12,411))
        if first=="loss":
            state["live"]=[]
            item=D["resultWitnesses"].pop("V1-3")
            try:
                call(state,bad,409)
                assert state["fenced"] and state["protection"]["first_ms"]==5017
            finally:
                D["resultWitnesses"]["V1-3"]=item
        if first=="earlier":
            call(state,"activate",410)
            assert state["protection"]["first_ms"]==5012
        state["now_ms"]=5020
        state["live"].append(limit)
        msg=call(state,"observe",200)
        assert msg["net"]==401 and msg["first_stop_ms"]==5007 and msg["breaches"]==["cost"]
        assert ("evidence" in msg["gaps"])==(first=="loss")
        assert call(state,"observe",200)==msg
    # At p1 close the same isolated latency exception is recoverable, only until a premise is lost.
    for fault in ("none","evidence","outbox"):
        state=at(86405000)
        call(state,"activate",410)
        assert state["protection"]["first_ms"]==86405000
        call(state,"observe",200)
        if fault!="none":
            box,key=(D["resultWitnesses"],"V1-3") if fault=="evidence" else (state,"outbox")
            item=box.pop(key)
            try:
                call(state,"recheck",409)
            finally:
                box[key]=item
        for name in ("recheck","revert"):
            call(state,name,200 if fault=="none" else 409)
        assert state["fenced"]==(fault!="none")
    alarm=D["performance"]["alarm"]
    try:
        D["performance"]["alarm"]=dict(alarm,elapsed=[[60,10],[250,2]])
        stable=deepcopy(active)
        call(stable,"observe",200)
        stable["live"].append(limit)
        before=deepcopy(stable)
        call(stable,"observe",410)
        assert stable["protection"]["first_ms"]==5007 and stable["fenced"]
        assert stable["protection"]["supplement"]["reading"]["net"]==401
        assert all(stable[k]==before[k] for k in ("alarm","receipts","events","accepted"))
    finally:
        D["performance"]["alarm"]=alarm

    rows=isolate(D,C["source"]["handoff"])
    assert len(rows)==48 and len(expand(D))==60 and all(row["group"] not in M for row in rows.values())
    held=deepcopy(active)
    call(held,"observe",200)
    ready=deepcopy(held)
    call(ready,"recheck",200)
    for case in ("code","clock","missing","deleted","extra","alias"):
        old={k:D[k] for k in ("frames","registry","inputs")}
        D.update(deepcopy(old))
        try:
            if case=="code":
                D["frames"]["M1"][2]="x02"
            if case=="clock":
                D["registry"]["M1"][5][0]+=1
            if case=="missing":
                D["frames"]["M1"][2]=None
            if case=="deleted":
                for g in M:
                    del D["frames"][g]
                    D["registry"][g].pop()
            if case=="extra":
                D["frames"]["M3"]=D["frames"]["M1"]
            if case=="alias":
                D["inputs"]["x13"]=D["inputs"]["x08"]
                D["frames"]["M1"][2]="x13"
            assert exercise()==seed and source_valid(active)
            call(deepcopy(active),"activate",200)
            call(deepcopy(held),"recheck",409)
            call(deepcopy(ready),"recheck",410)
            call(deepcopy(ready),"revert",409)
        finally:
            D.update(old)
    for key,change in (("registry",lambda r:r["M1"].__setitem__(1,r["V1"][1])),
                       ("monitorPlan",lambda x:x["M1"].update(stratum="Q")),
                       ("inputs",lambda x:x["x08"][1].__setitem__(0,111))):
        saved=D[key]
        try:
            D[key]=deepcopy(saved)
            change(D[key])
            rejected(exercise)
            stale=deepcopy(active)
            call(stale,"activate",410)
            assert stale["fenced"]
        finally:
            D[key]=saved
    print("J8: 48 prefixes, six isolated M changes, three shared losses. Due limit first on 18 requests.")


def clock_regression(seed):
    """Exercise the period boundary and removal of an observed, invalidly timestamped input."""
    def call(state,action,status):
        result=transact(state,state["requests"][action])
        assert result["status"]==status,(action,status,result)
        if status!=200:
            assert result["data"] is result["snapshot"] is None
        return result["data"]
    def row(offset,settled=20,held=0,timeout=0):
        return dict(offset_ms=offset,completed=1,settled=settled,held=held,timeout=timeout)
    active=deepcopy(seed)
    call(active,"review",200)
    call(active,"activate",200)
    start=active["now_ms"]
    window=R["policy"]["window_ms"]
    def at(elapsed,rows):
        return dict(deepcopy(active),now_ms=start+elapsed,live=rows)
    times=(0,4,5,17,window-1,window,window+1)
    corrupt=(-1,window+1,window*2,None,True,False,"5",5.0,[],{},"absent")
    modes=((401,0,0,["cost"]),(399,2,0,["reserved"]),(20,0,1,["timeout"]),(20,0,0,[]))
    tests=0
    for elapsed,stamp,(net,held,timeout,expected) in product(times,corrupt,modes):
        records=[row(5)]
        if elapsed<window:
            # A valid future row must not become the fallback time or contribute malformed values.
            records.append(row(elapsed+1,None,None,None))
        broken=row(stamp,net,held,timeout)
        if stamp=="absent":
            del broken["offset_ms"]
        records.append(broken)
        state={"live":records}
        offset,reading,proof=alarm_record(state,elapsed)
        assert offset==(5 if elapsed>=5 else 0)
        assert reading==dict(net=net,p95_ms=None,breaches=expected,gaps=["clock"])
        assert live_alarm(state,until=elapsed)==(offset,reading) and alarm_digest(state,elapsed)==proof
        assert live_alarm(state,proof=True,until=elapsed)==["early",([records[0]] if elapsed>=5 else [])+[broken]]
        tests+=1
    for elapsed in times:
        state=at(elapsed,[row(5),row(window+1,401)])
        call(state,"activate",410)
        stop=start+(5 if elapsed>=5 else 0)
        notice=state["protection"]
        assert notice["first_ms"]==stop and notice["detected_ms"]==state["now_ms"]
        msg=call(state,"observe",200)
        assert msg["first_stop_ms"]==msg["observed_ms"]==stop and msg["net"]==401
        assert msg["breaches"]==["cost"] and msg["gaps"]==["clock"]
        assert state["alarm"]["receipt"]==notice["receipt"]==alarm_digest(state,elapsed)
        call(state,"recheck",409)
        state["live"].pop()
        state["requests"]["recheck"]["key"]="u4-fresh"
        call(state,"recheck",409)
        call(state,"revert",409)
        assert state["pointer"]=="r8" and state["fenced"]
    for elapsed in (window-1,window,window+1):
        state=at(elapsed,[row(5),row(window,401)])
        call(state,"activate",410)  # lease is over, independent of whether the row is due
        assert state["fenced"]==(elapsed>=window)
        msg=call(state,"observe",200)
        assert msg["first_stop_ms"]==start+window and msg["breaches"]==["cost","latency"]
        assert msg["net"]==401 and msg["p95_ms"]==251 and msg["gaps"]==["cost"]
    # The last visible offset is the maximum already reached in the received prefix.
    for records,expected in (([row(9),row(4),row(18,None),row(-1,401)],9),
                             ([row(window+1,401),row(5)],0),
                             ([row(5),row(window,401),row(None,401)],5)):
        state=at(17,records)
        before=deepcopy(state)
        state["grant"]=None
        call(state,"activate",403)
        assert state==dict(before,grant=None)
        state["grant"]=1
        call(state,"activate",410)
        assert state["protection"]["first_ms"]==start+expected
    pending=0
    for anchor,replacement in product((5,window),[None,row(window,20),row(window,401),row(2,20)]):
        state=at(window,[row(anchor),row(window+1,401)])
        call(state,"activate",410)
        receipt=state["protection"]["receipt"]
        state["live"].pop()
        if replacement:
            state["live"].append(replacement)
        msg=call(state,"observe",200)
        assert msg["net"]==401 and "clock" in msg["gaps"] and "cost" in msg["breaches"]
        # Withdrawal keeps the original charge and source, plus a distinct joint receipt.
        assert receipt in state["protection"]["incidents"] and receipt in state["protection"]["retained"]
        assert state["alarm"]["receipt"]!=receipt and observation_valid(state)
        call(state,"recheck",409)
        call(state,"revert",409)
        pending+=1
    state=at(17,[row(5),row(window+1,401)])
    call(state,"activate",410)
    state["live"][-1]=row(18,20)
    assert call(state,"observe",200)["first_stop_ms"]==start+5
    call(state,"recheck",409)

    # A signed normal receipt cannot be revived by first adding and later dropping a bad receipt.
    performance=D["performance"]
    original=performance["alarm"]
    try:
        for phase in ("stable","latency","approved"):
            performance["alarm"]=dict(original,elapsed=[[60,10],[250 if phase=="stable" else 251,2]])
            state=at(0,[row(5)])
            call(state,"observe",200)
            if phase=="approved":
                call(state,"recheck",200)
            before=deepcopy(state)
            state["live"].append(row(window+1,401))
            call(state,"recheck" if phase=="approved" else "observe",410)
            state["live"].pop()
            call(state,"observe",410)
            call(state,"revert",409)
            assert state["protection"]["first_ms"]==start+5
            assert state["fenced"] and all(state[k]==before[k] for k in ("receipts","events","alarm","accepted"))
    finally:
        performance["alarm"]=original
    # Losing any source behind a pending period settlement invalidates the exception permanently.
    state=at(window,[row(5)])
    call(state,"activate",410)
    state["live"].clear()
    call(state,"activate",410)
    state["live"].append(row(5))
    call(state,"observe",200)
    call(state,"recheck",409)
    call(state,"revert",409)
    for signed,page in product((False,True),("protection","stop_receipt")):
        state=at(window,[])
        if signed:
            call(state,"observe",200)
        state["live"]=[row(5),row(window+1,401)]
        call(state,"activate",410)
        state["live"].clear()
        lost=state.pop(page)
        call(state,"observe",410 if signed else 409)
        state[page]=lost
        call(state,"recheck",409)
        call(state,"revert",409)
        assert state["fenced"] and state["quarantine"] and state["pointer"]=="r8"
    print("Clock:",tests,"invalid readings,",len(times),"cutoffs,",pending,
          "pending replacements, future retag, three signed states, lost settlement and four missing stops held.")


def settlement_regression(seed):
    """Split delivery, loss and post-signing corrections at a single settlement cut."""
    def bill(amount,at=7,count=1,held=0,timeout=0):
        return dict(offset_ms=at,completed=count,settled=amount,held=held,timeout=timeout)
    def call(state,action,status):
        q=state["requests"][action]
        out=transact(state,q)
        assert out["status"]==status,(action,status,out)
        if status!=200:
            assert out["data"] is out["snapshot"] is None
        return out
    def issue(state):
        out=call(state,"observe",200)
        saved=deepcopy(state)
        assert history_ok(state) and observation_valid(state)
        assert call(state,"observe",200)==out and state==saved
        return out
    active=deepcopy(seed)
    active["now_ms"]=5200
    call(active,"review",200)
    call(active,"activate",200)
    start=active["now_ms"]
    def received(*entries):
        return dict(deepcopy(active),now_ms=start+17,live=list(entries))
    initially=(bill(401),bill(398,held=3),bill(310,timeout=1),bill(None),bill(100,held=None))
    tests=0
    for first in initially:
        for extra in (bill(415,count=2),dict(first,completed=2),dict(first,count=2),first,bill(399,count=2,held=2),
                      bill(201,count=2,timeout=1),bill(None,count=2,timeout=1),bill(50,6),
                      bill(402,6),bill(420,8),bill(430,18)):
            united=received(first,extra)
            baseline=issue(united)
            split=received(first)
            call(split,"activate",410)
            original=split["protection"]["receipt"]
            split["live"].append(extra)
            for when in (17,18):
                split["now_ms"]=start+when
                call(split,"activate",410)
            report=issue(split)
            assert report==baseline and split["alarm"]==united["alarm"]
            assert ("schema" in split["alarm"]["gaps"])==("count" in extra)
            stop=split["alarm"]["first_stop_ms"]
            assert stop==start+(6 if extra["offset_ms"]==6 and extra["settled"]==402 else 7)
            assert split["alarm"]["receipt"]==alarm_digest(split,18)
            assert (original!=split["alarm"]["receipt"])==(extra["offset_ms"]<=7)
            split["now_ms"]=stop+999
            assert call(split,"observe",200)==report
            split["now_ms"]+=1
            call(split,"observe",410)
            tests+=1
    # Replacing a prior receipt differs from extending its calculation prefix. Preserve both.
    corrections=[
        (bill(415),[],415,{"cost"},set()),
        (bill(415),[bill(401,timeout=1)],415,{"cost","timeout"},set()),
        (bill(401),[bill(None,timeout=1)],401,{"cost","timeout"},{"cost"}),
        (bill(None),[bill(415)],415,{"cost"},{"cost"}),
        (bill(300,timeout=1),[bill(415)],415,{"cost","timeout"},set()),
        (bill(398,held=3),[bill(399,held=2)],399,{"reserved"},set()),
        (bill(415),[bill(200,6),bill(430,8)],415,{"cost"},set())]
    for old,update,amount,limits,gaps in corrections:
        pending=received(old)
        call(pending,"activate",410)
        prior=pending["protection"]["receipt"]
        pending["live"]=update
        data=issue(pending)["data"]
        assert (data["net"],set(data["breaches"]),set(data["gaps"]))==(amount,limits,gaps)
        assert data["first_stop_ms"]==start+7 and pending["alarm"]["receipt"]!=prior
        assert prior in pending["protection"]["retained"]
        call(pending,"recheck",409)
        call(pending,"revert",409)
    for tail in ([],[bill(401,timeout=1)],[bill(405,6)]):
        held=received(bill(401))
        call(held,"activate",410)
        held["live"].append(bill(415,count=2))
        call(held,"activate",410)
        saved=held["protection"]["receipt"]
        held["live"]=tail
        data=issue(held)["data"]
        earlier=tail and tail[0]["offset_ms"]==6
        assert data["net"]==(405 if earlier else 415) and data["first_stop_ms"]==start+(6 if earlier else 7)
        assert held["protection"]["incidents"][saved]["reading"]["net"]==415
        call(held,"recheck",409)
    # A split delivery keeps the guard independent of both authorization and the state of J8.
    for reason in ("chain","evidence"):
        state=received(bill(401))
        if reason=="evidence":
            state["evidence_ok"]=False
        else:
            state["outbox"].clear()
        call(state,"activate",410)
        state["live"].append(bill(415,count=2))
        denied=dict(deepcopy(state),grant=None)
        call(denied,"observe",403)
        assert denied==dict(state,grant=None)
        out=call(state,"observe",200)
        assert out["data"]["net"]==415 and reason in out["data"]["gaps"]
        assert call(state,"observe",200)==out
        call(state,"recheck",409)
    # The published observation never changes. Even restoring a superseded prefix cannot re-open.
    for item in (bill(415,count=2),bill(401),bill(50,6),bill(405,6)):
        state=received(bill(401))
        issue(state)
        signed=deepcopy(state)
        state["live"].append(item)
        call(state,"observe",410)
        extra=state["protection"]["supplement"]
        assert extra["receipt"]==alarm_digest(state,17)
        assert extra["reading"]["net"]==(item["settled"] if item["settled"]>=401 else 401)
        state["live"].pop()
        call(state,"observe",410)
        call(state,"recheck",409)
        call(state,"revert",409)
        assert all(signed[k]==state[k] for k in ("alarm","decisions","accepted","receipts","events"))
    # Supplements before the first signature keep the original p1 statement, all previous
    # source rows, and the same eligible exception. Signed p1 must instead be retired.
    duration=R["policy"]["window_ms"]
    for extra in (bill(30,count=2),bill(20,count=2),bill(10,6)):
        late=received(bill(20))
        late["now_ms"]=start+duration
        call(late,"activate",410)
        original=late["protection"]["receipt"]
        for phase in ("pending","signed","approved"):
            s=deepcopy(late)
            if phase!="pending":
                issue(s)
            if phase=="approved":
                call(s,"recheck",200)
            s["live"].append(extra)
            if phase=="pending":
                data=issue(s)["data"]
                assert data["net"]==92 and data["breaches"]==["latency"] and not data["gaps"]
                assert original!=s["alarm"]["receipt"]==alarm_digest(s)
                call(s,"recheck",200)
                call(s,"revert",200)
            else:
                call(s,"observe",410)
                assert s["alarm"]["receipt"]==original
                call(s,"recheck",410 if phase=="approved" else 409)
                call(s,"revert",409)
                assert s["pointer"]=="r8" and s["fenced"]
    print("Settlement:",tests,"full/split pairs, seven corrections, three second changes,",
          "two guard faults, four late supplements, nine period checks.")


def monitor_regression(seed):
    """Bounded as-of reads, the independent guard on failed commits, and evidence rotation."""
    def bill(at,net,n=1):
        return dict(offset_ms=at,completed=n,settled=net,held=0,timeout=0)
    def call(state,op,expected):
        ans=transact(state,state["requests"][op])
        assert ans["status"]==expected,(op,ans)
        if expected!=200:
            assert ans["data"] is ans["snapshot"] is None
        return ans["data"]
    active=deepcopy(seed)
    call(active,"review",200)
    call(active,"activate",200)
    start=active["now_ms"]
    duration=R["policy"]["window_ms"]
    def at(now,*rows):
        return dict(deepcopy(active),now_ms=start+now,live=list(rows))
    # An intact statement is still present when the earlier live trigger truncates the reading.
    for offset in (0,6,7,8,17,duration):
        state=at(duration,bill(7,20))
        call(state,"activate",410)
        state["live"].append(bill(offset,401,2))
        split=call(state,"observe",200)
        whole=at(duration,*state["live"])
        assert split==call(whole,"observe",200) and state["alarm"]==whole["alarm"]
        assert "withdrawn" not in state["protection"]
        assert split["gaps"]==(["cost"] if offset==duration else [])
        assert split["p95_ms"]==(251 if offset==duration else None)
        assert call(state,"observe",200 if duration-offset<1000 else 410)==(
                    split if duration-offset<1000 else None)
    for damaged,later in product((False,True),(None,8,18,999,duration)):
        state=at(0,bill(7,401))
        if damaged:
            state["outbox"].clear()
        if later is not None:
            state["live"].append(bill(later,500,2))
        report=call(state,"observe",200)
        assert report["observed_ms"]==state["now_ms"]==start+7
        state["live"].pop(0)
        call(state,"observe",410)
        note=state["protection"]["supplement"]
        assert note["first_ms"]<=note["detected_ms"]==start+7
        assert note["reading"]["net"] is note["reading"]["p95_ms"] is None
        call(state,"recheck",409)
    # Clock and stop are retained on local failure. No uncommitted business receipt is visible.
    entries=[bill(7,401),dict(bill(7,399),held=2),dict(bill(7,20),timeout=1),bill(7,None)]
    for entry,mode in product(entries,("keep","remove","correct")):
        state=at(0,entry)
        state["fail_before_commit"]=True
        denied=dict(deepcopy(state),grant=None)
        call(denied,"observe",403)
        assert denied==dict(state,grant=None)
        call(state,"observe",503)
        receipt=state["protection"]["receipt"]
        assert state["now_ms"]==state["protection"]["first_ms"]==start+7
        assert state["fenced"] and state["pointer"]=="r8" and "alarm" not in state
        assert all(state[k]==active[k] for k in ("watermark","accepted","receipts","events","last_ms"))
        if mode!="keep":
            state["live"]=[] if mode=="remove" else [bill(7,20)]
        state["fail_before_commit"]=False
        report=call(state,"observe",200)
        assert report["state"]=="fenced" and report["first_stop_ms"]==start+7
        assert receipt in state["protection"]["incidents"] and report==call(state,"observe",200)
        call(state,"recheck",409)
        call(state,"revert",409)
    original=D["performance"]["alarm"]
    try:
        for late in (False,True):
            D["performance"]["alarm"]=dict(original,elapsed=[[60,10],[251 if late else 250,2]])
            state=at(0)
            state["fail_before_commit"]=True
            call(state,"observe",503)
            assert state["fenced"]==late and state["now_ms"]==start+duration and "alarm" not in state
            state["fail_before_commit"]=False
            call(state,"observe",200)
            call(state,"recheck",200 if late else 409)
            call(state,"revert",200 if late else 409)
    finally:
        D["performance"]["alarm"]=original
    for chain_first,loss_before,early in product((False,True),repeat=3):
        state=at(17,*([bill(7,401)] if early else []))
        witness=D["resultWitnesses"]
        saved=witness["V1-3"]
        def damage(chain):
            if chain:
                state["outbox"].clear()
            else:
                witness.pop("V1-3")
        try:
            damage(chain_first)
            call(state,"activate",410)
            if not loss_before:
                out=call(state,"observe",200)
                assert call(state,"observe",200)==out
            state["now_ms"]+=1
            damage(not chain_first)
            if loss_before:
                out=call(state,"observe",200)
                assert out["gaps"]==["evidence","chain"] and call(state,"observe",200)==out
            else:
                call(state,"observe",410)
            assert out["first_stop_ms"]==start+(7 if early else 17)
            assert out["breaches"]==(["cost"] if early else ["latency"] if chain_first and not loss_before else [])
        finally:
            witness["V1-3"]=saved
        state["outbox"]=deepcopy(active["outbox"])
        call(state,"observe",410)
        call(state,"recheck",409)
    for source,key in ((D["resultWitnesses"],"V1-3"),(D["frames"],"V1"),(D["registration"],"scope"),
                       (C["source"],"audit"),(D["guard"],"cap"),(D["performance"],"shadow"),
                       (D["registry"],"K1"),(D["validationVotes"],"originals")):
        original=source.pop(key)
        target=D["resultWitnesses"]
        other=target["V1-2"]
        try:
            signed=at(17,bill(7,401))
            report=call(signed,"observe",200)
            assert report==call(signed,"observe",200) and "evidence" in report["gaps"]
            for change in ("more","instead","null","restore"):
                state=deepcopy(signed)
                if change in ("restore","instead"):
                    source[key]=original
                if change in ("more","instead"):
                    target.pop("V1-2")
                if change=="null":
                    source[key]=None
                call(state,"observe",410)
                source.pop(key,None)
                target["V1-2"]=other
                call(state,"observe",410)
                assert state["fenced"] and state["alarm"]==signed["alarm"]
            saved=D.pop("monitorVotes")
            try:
                signed["live"].append(bill(18,500))
                assert call(signed,"observe",200)==report
            finally:
                D["monitorVotes"]=saved
        finally:
            source[key]=original
            target["V1-2"]=other
    for k in ("registry","frames","inputs","guard","performance"):
        original=D.pop(k)
        try:
            signed=at(17,bill(7,401))
            report=call(signed,"observe",200)
            assert call(signed,"observe",200)==report
            D[k]=None
            call(signed,"observe",410)
            D.pop(k)
            call(signed,"observe",410)
        finally:
            D[k]=original
    try:
        D["registry"]["Other"]=None
        signed=at(17,bill(7,401))
        report=call(signed,"observe",200)
        D["registry"]["Other"]=object()  # Only the name, never the contents, is visible.
        assert call(signed,"observe",200)==report
        D["registry"]["New"]=D["registry"].pop("Other")
        call(signed,"observe",410)
    finally:
        for k in ("Other","New"):
            D["registry"].pop(k,None)
    print("Monitoring: six shorter cuts, ten bounded supplements, 14 failed commits,",
          "eight fault orderings, 32 changed damaged inputs and six container or membership changes.")


def approval_regression(seed):
    """A restored object is neither a restored approval nor a new seal of quality."""
    def step(state,op,status):
        q=state["requests"][op] if type(op) is str else op
        ans=transact(state,q)
        assert ans["status"]==status,(op,status,ans)
        assert status==200 or ans["snapshot"] is ans["data"] is None
    before=deepcopy(seed)
    step(before,"review",200)
    after=deepcopy(before)
    for op in ("activate","observe","recheck"):
        step(after,op,200)
    v=[(D["resultWitnesses"],"V1-3",None),(D,"ruling",None),
       (D["registration"]["roles"],"reviewer","withdrawn")]
    m=[(D,"monitorVotes",None),(D["performance"],"restore",None),(D,"restoreO0",None),
       (D["registry"]["M1"][5],0,40),(D["frames"]["M1"],2,None)]
    trials=damaged=0
    for base,ident,first,publish,bad in ((before,"d8","review","activate",v),
                                         (after,"d9","recheck","revert",m)):
        ledger=("pointer","parts","active","receipts","decisions","signed","attest","commits","accepted","events")
        for (obj,k,wrong),action in product(bad,(first,publish)):
            state=deepcopy(base)
            original=obj[k]
            try:
                obj[k]=wrong
                step(state,action,410 if action==first else 409)
                assert replacement(state,"renew-1",ident)["status"]==409
            finally:
                obj[k]=original
            step(state,first,410)
            step(state,publish,409)
            assert state["retired"][ident]["approval"]==base["signed"][ident]
            assert all(state[k]==base[k] for k in ledger)
            if k=="reviewer":
                assert replacement(state,"renew-1",ident)["status"]==409
            trials+=1
        for flag in ("shadow","old_valid","decision_valid"):
            state=dict(deepcopy(base),**{flag:False})
            step(state,publish,409)
            state[flag]=True
            step(state,first,410)
            step(state,publish,409)
            if flag=="decision_valid":
                assert replacement(state,"renew-1",ident)["status"]==409
        # Bad traffic and service clock rollback do not alter a valid, pending approval.
        state=deepcopy(base)
        step(state,{},422)
        req=state["requests"][publish]
        step(state,dict(req,body=dict(req["body"],decision="wrong")),409)
        state["now_ms"]-=1
        step(state,publish,409)
        state["now_ms"]+=1
        assert state==base
        step(state,publish,200)
        obj,k,wrong=bad[0]
        state=deepcopy(base)
        original=obj[k]
        try:
            obj[k]=wrong
            state["authorized"]=False
            step(state,first,403)
            assert replacement(state,"renew-1",ident)["status"]==403
            assert state==dict(base,authorized=False)
            state["authorized"]=True
            step(state,{},422)
        finally:
            obj[k]=original
        retired=deepcopy(state["retired"])
        for page in ("retired","retention"):
            damaged_state=deepcopy(state)
            del damaged_state[page]
            step(damaged_state,first,410)
            step(damaged_state,publish,409)
            damaged+=1
        state["now_ms"]+=1
        assert replacement(state,req["key"],ident)["status"]==409
        out=replacement(state,"renew-1",ident)
        info=out["data"]
        assert out["status"]==200 and info["state"]=="AWAIT_RECHECK" and info["retired"]==ident
        assert info["job"]!=state["check"]["job"] and info["review"]["body"]["evaluation"]==info["evaluation"]
        saved=deepcopy(state)
        assert replacement(state,"renew-1",ident)==out and state==saved
        assert replacement(state,"renew-2",ident)["status"]==409
        assert replacement(state,"renew-1","d9" if ident=="d8" else "d8")["status"]==409
        assert verify_referral(state,info["review"])
        for missing in (True,False):
            broken=deepcopy(state)
            if missing:
                del broken["referrals"]["renew-1"]
            else:
                broken["referrals"]["renew-1"]["proof"]="other"
            assert replacement(broken,"renew-1",ident)["status"]==410
            broken["referrals"]=deepcopy(state["referrals"])
            assert not verify_referral(broken,info["review"])
        assert not verify_referral(state,dict(info["review"],key="old"))
        assert not verify_referral(state,state["requests"][first])
        step(state,info["review"],409)  # No independent decision has been made.
        step(state,publish,409)
        assert not verify_referral(dict(deepcopy(state),now_ms=state["lease_until"]),info["review"])
        try:
            obj[k]=wrong
            step(state,first,410)
        finally:
            obj[k]=original
        assert replacement(state,"renew-1",ident)["status"]==410
        assert not verify_referral(state,info["review"])
        second=replacement(state,"renew-2",ident)
        assert second["status"]==200 and second["data"]["batch"]!=info["batch"]
        assert verify_referral(state,second["data"]["review"])
        assert state["retired"]==retired and all(state[k]==base[k] for k in ledger)
        assert state["fenced"]==base["fenced"]
        for page,how in product(("retired","referrals","filed","withdrawals","retention"),
                                ("drop","empty","null","change")):
            broken=deepcopy(state)
            if how=="drop":
                del broken[page]
            elif how=="change":
                broken[page]["unrelated"]=True
            else:
                broken[page]={} if how=="empty" else None
            step(broken,publish,409)
            step(broken,first,410)
            assert not verify_referral(broken,second["data"]["review"])
            assert replacement(broken,"renew-1",ident)["status"]==410
            assert replacement(broken,"renew-2",ident)["status"]==410
            broken[page]=deepcopy(state[page])
            assert broken["quarantine"] and not verify_referral(broken,second["data"]["review"])
            assert all(broken[k]==base[k] for k in ledger)
            damaged+=1
    print("Pending:",trials,"source substitutions, six revoked conditions, two independent referrals,",
          damaged,"damaged records quarantined.")


def passage_regression():
    """Vary one teaching prefix. Never write the derived route into the row or the model."""
    original=C["source"]["rows"]
    def case(pair, a=None, **b):
        rows=deepcopy(original)
        row=rows[0]
        row["c0"].update(a or {})
        row["c1"].update(open=None)
        row["c1"].update(b)
        p=C["prefix"](row)
        assert classify(p,False)+classify(p,True)==pair, (pair,p,C["judge"](p))
        row["c2"]=dict(result="intercepted",at=31000)
        assert C["prefix"](row)==p
        if C["conflicts"](p):
            assert pair=="UU"
            rejected(C["packet"],rows)
        else:
            packet=C["packet"](rows)
            assert packet["columns"]==C["model"]["prompt"]["columns"] and len(packet["columns"])==11
            assert packet["rows"][0][8] is p["c1"]["open"]
        return p
    for t,seq in ((12001,None),(12000,3)):
        for heard in (12500,20000):
            facts=dict(close=[t,heard,4],closeSeq=seq)
            p=case("NE",**facts)
            assert C["passage"](p) is True and p["c1"]["open"] is None
            p=case("NU",dict(open=None),**facts)
            assert C["opportunity"](p)==C["judge"](p)["eligible"]=="UNKNOWN"
            for direct in (None,True):
                case("UU",dict(receipt=None),open=direct,**facts)
            assert C["conflicts"](case("UU",dict(task="gather"),open=False,**facts))
        case("NU",close=[t,20001,4],closeSeq=seq)
    for direct in (None,True):
        case("UU",dict(receipt=[9000,10000,None]),order=10000,start=[10000,10000,2],
             open=direct,close=[10001,12500,4])
    case("NN",close=[11999,12500,4])
    case("BB",close=[11999,12000,1],trapped=True)
    case("UU",close=[12000,12500,4])
    p=case("UU",close=[None,11500,1])
    assert C["judge"](p)["early"]=="NO" and "CLOSE_TIME_UNKNOWN" in C["conflicts"](p)
    same=dict(order=10000,start=[10000,10000,2],close=[10000,12500,4],closeSeq=3)
    p=case("NN",dict(open=None,receipt=None),**same)
    assert C["passage"](p) is True and C["closed_at_cut"](p)
    assert C["opportunity"](p)=="UNKNOWN" and C["judge"](p)["eligible"]=="NO"
    assert "CLOSED0_OPEN" in C["conflicts"](case("UU",dict(open=None),open=True,**same))
    for scan in ("FULL","GAP","UNSCANNED"):
        omitted=dict(start=None,scan=scan)
        p=case("UU",dict(open=None),close=[9999,12500,1],**omitted)
        assert C["opportunity"](p)=="UNKNOWN" and C["judge"](p)==dict(eligible="NO",early="NO",block="UNKNOWN")
        for t,h,answer in ((10500,20000,"NO"),(10500,20001,"UNKNOWN"),(11000,12900,"UNKNOWN")):
            p=case("UU",close=[t,h,1],**omitted)
            assert C["launch_bounds"](p)==(11000,20000) and C["opportunity"](p)=="YES"
            assert C["judge"](p)==dict(eligible="YES",early=answer,block="UNKNOWN")
        case("NN",dict(task="gather"),**omitted)
        case("ZZ" if scan=="FULL" else "UU",empty=True,**omitted)
    assert C["verify_package"](C["source"],C["model"])
    print("C → r7/r8: direct and derived passage, end of c0, possible launches, conflicts and raw prompt.")


def admission_regression(seed):
    """Same scores and publication time, two distinct preceding decisions."""
    def step(s,name):
        return transact(s,s["requests"][name])["status"]
    def prepare(when):
        s=deepcopy(seed)
        s["now_ms"]=when
        assert step(s,"review")==200
        s["now_ms"]=5002
        for name in ("activate","observe","recheck"):
            assert step(s,name)==200
        assert step(s,"recheck")==200 and history_ok(s)
        proof=s["b68"]
        assert proof["code"]==s["v68"]["code"] and proof["admission"]==s["seal"]
        assert proof["approval"]==s["signed"]["d8"] and proof["activation"]==digest(s["commits"]["r8"])
        return s
    first,second=prepare(5000),prepare(5001)
    assert first["events"]==second["events"] and first["seal"]==second["seal"]
    assert first["b68"]["scores"]==second["b68"]["scores"]
    assert first["binding"]["receiptSet"]!=second["binding"]["receiptSet"]
    for name in ("code","admission","approval","activation","anchor","observation","finding","predecessors"):
        for missing in (True,False):
            state=deepcopy(second)
            if missing:
                del state["b68"][name]
            else:
                state["b68"][name]=digest(["other",name])
            assert step(state,"recheck")==410 and step(state,"revert")==409 and state["fenced"]
    mixed=deepcopy(second)
    for key in ("b68","binding","check"):
        mixed[key]=deepcopy(first[key])
    assert step(mixed,"revert")==409 and mixed["fenced"]
    for state in (first,second):
        assert step(state,"revert")==step(state,"revert")==200 and history_ok(state)
    print("J9: same r8 event, two d8 approvals, two proof sets. Mixed and incomplete proofs held.")


def handoff_regression(seed):
    """Each retained original must belong to this history, despite equal clocks or reports."""
    def step(state,name,expected):
        response=transact(state,state["requests"][name])
        assert response["status"]==expected,(name,response)
        if expected!=200:
            assert response["data"] is response["snapshot"] is None
        return response
    def records(amount=None):
        s=deepcopy(seed)
        step(s,"review",200)
        s["now_ms"]=5003
        step(s,"activate",200)
        if amount is not None:
            late=amount>400
            s["live"]=[dict(offset_ms=86400000 if late else 7,completed=12 if late else 1,
                            settled=amount,held=0,timeout=0)]
        step(s,"observe",200)
        if amount==401:
            step(s,"recheck",409)
            return [deepcopy(s)]
        output=[deepcopy(s)]
        for name in ("recheck","revert"):
            step(s,name,200)
            output.append(deepcopy(s))
        return output
    base,extra,cost=records(),records(22),records(401)
    token="evolve.observe/u3"
    assert base[0]["receipts"][token][1]==extra[0]["receipts"][token][1]
    assert base[0]["alarm"]["receipt"]!=extra[0]["alarm"]["receipt"]
    assert base[1]["signed"]["d9"]!=extra[1]["signed"]["d9"]
    closing=cost[0]["alarm"]
    assert closing["breaches"]==["cost","latency"] and closing["gaps"]==["cost"]
    assert (closing["net"],closing["p95_ms"])==(401,251)
    for ix,original in enumerate(base):
        latest=STEPS[ix+2]
        for donor in (extra[0],cost[0]):
            for keys in (("accepted","receipts"),("alarm","live","protection","stop_receipt")):
                s=deepcopy(original)
                def copy_from(source):
                    for k in keys:
                        if k in ("accepted","receipts"):
                            s[k][token]=deepcopy(source[k][token])
                        else:
                            s[k]=deepcopy(source[k])
                copy_from(donor)
                assert not history_ok(s)
                denied=dict(deepcopy(s),authorized=False)
                step(denied,latest,403)
                assert denied==dict(s,authorized=False)
                step(s,latest,410)
                assert "revision_required" in s and retention_intact(s)
                if ix<2:
                    assert s["fenced"] and s["pointer"]=="r8"
                    step(s,STEPS[ix+3],409)
                else:
                    assert s["pointer"]=="r9" and not s["fenced"]
                copy_from(original)
                step(s,latest,410)
                if ix<2:
                    step(s,STEPS[ix+3],409)
                if ix==1:
                    assert replacement(s,"repair","d9")["status"]==409
                if ix==2:
                    assert history_ok(s) and s["events"]==original["events"]
                for k in ("attest","signed","commits","events","outbox","pointer","parts"):
                    assert s[k]==original[k]
    print("Handoffs: 12 mixed p1 reports or records held, including equal totals and completed r9.")


def publication_regression(seed):
    """One actual domain cutover, several internally consistent but unrelated deliveries."""
    def issue(s,name,status):
        reply=transact(s,s["requests"][name])
        assert reply["status"]==status,(name,reply)
        return reply["data"]
    pending=deepcopy(seed)
    issue(pending,"review",200)
    failed=dict(deepcopy(pending),fail_before_commit=True)
    issue(failed,"activate",503)
    assert all(start_time(s) is None and "publication_time" not in s and "time_ref" not in s
               for s in (seed,pending,failed))
    def ready(when):
        s=dict(deepcopy(pending),now_ms=when)
        issue(s,"activate",200)
        assert start_time(s)==when and history_ok(s)
        return s
    basis=ready(5003)
    payment=[dict(offset_ms=7,completed=1,settled=401,held=0,timeout=0)]
    wrong=(("accepted","receipts"),("commits",),("events","outbox"),
           ("accepted","receipts","commits"),("accepted","receipts","commits","events","outbox"))
    cases=0
    for other in (5002,5004):
        foreign=ready(other)
        for parts,when in product(wrong,(5009,5010,5011)):
            s=dict(deepcopy(basis),live=deepcopy(payment),now_ms=when)
            for part in parts:
                s[part]=deepcopy(foreign[part])
            assert start_time(s)==5003 and not history_ok(s)
            issue(s,"activate",410)
            guard=s["protection"]
            assert guard["first_ms"]==min(5010,when)
            assert guard.get("reading",{}).get("net")== (None if when<5010 else 401)
            alarm=issue(s,"observe",200)
            assert alarm["first_stop_ms"]==min(5010,when) and alarm["observed_ms"]==5010
            assert alarm["net"]==401 and "chain" in alarm["gaps"] and alarm["breaches"]==["cost"]
            assert issue(s,"observe",200)==alarm
            issue(s,"recheck",409)
            cases+=1
        for field,remove,known in product(("publication_time","time_ref"),(False,True),(False,True)):
            s=dict(deepcopy(basis),live=deepcopy(payment),now_ms=5011)
            if known:
                issue(s,"activate",410)
                assert s["protection"]["first_ms"]==5010
            if remove:
                del s[field]
            else:
                s[field]=deepcopy(foreign[field])
            assert start_time(s) is None
            issue(s,"activate",410)
            issue(s,"observe",409)
            guard=s["protection"]
            assert s["quarantine"] and s["fenced"] and "clock_unavailable" in guard
            assert guard["first_ms"]==(5010 if known else 5011)
            assert guard.get("reading",{}).get("net")== (401 if known else None)
            s[field]=deepcopy(basis[field])
            issue(s,"observe",409)
            assert "alarm" not in s and s["now_ms"]==5011
    s=deepcopy(basis)
    for name in ("observe","recheck","revert"):
        issue(s,name,200)
        assert start_time(s)==5003 and history_ok(s)
        for field in ("time_ref","publication_time"):
            clone=deepcopy(s)
            del clone[field]
            assert start_time(clone) is None and not history_ok(clone)
            issue(clone,name,410)
            assert clone["events"]==s["events"] and clone["alarm"]==s["alarm"]
            clone[field]=deepcopy(s[field])
            issue(clone,name,410)
    print("Cutover:",cases,"foreign records, 16 absent or mismatched clocks, six late losses held.")


def service_clock_regression(seed):
    """Current service time, case-local origin, historical receipts and retriable loss."""
    def issue(s,name,status):
        reply=transact(s,s["requests"][name])
        assert reply["status"]==status,(name,status,reply)
        if status!=200:
            assert reply["data"] is reply["snapshot"] is None
        return reply["data"]
    versions=[deepcopy(seed)]
    for name in STEPS:
        item=deepcopy(versions[-1])
        if name=="activate":
            item["now_ms"]=5003
        if name in ("recheck","revert"):
            item["now_ms"]+=1
        issue(item,name,200)
        assert history_ok(item) and service_now(item)==item["now_ms"]
        versions.append(item)
    active=versions[2]
    payment=[dict(offset_ms=7,completed=1,settled=401,held=0,timeout=0)]
    # A damaged cache alone is a historical inconsistency, even when numerically equal.
    audit=0
    for last,when in product((5004,5019,86405003,5003.0,None,False,"missing"),(5009,5010,5011)):
        s=dict(deepcopy(active),now_ms=when,last_ms=last,live=payment)
        if last=="missing":
            del s["last_ms"]
        assert service_now(s)==when and not history_ok(s)
        issue(s,"activate",410)
        g=s["protection"]
        assert g["chain_ms"]==g["detected_ms"]==when and g["first_ms"]==min(5010,when)
        assert g.get("reading",{}).get("net")== (401 if when>=5010 else None)
        assert s["now_ms"]==when
        alarm=issue(s,"observe",200)
        assert alarm["observed_ms"]==5010 and alarm["first_stop_ms"]==min(5010,when)
        assert alarm["net"]==401 and "chain" in alarm["gaps"]
        assert issue(s,"observe",200)==alarm
        audit+=1
    # A complete but later u2 from another case cannot move the monitor's visibility.
    other=dict(deepcopy(versions[1]),now_ms=5019)
    issue(other,"activate",200)
    swapped=dict(deepcopy(active),now_ms=5009,live=payment)
    for k in ("accepted","receipts","commits","events","outbox","last_ms"):
        swapped[k]=deepcopy(other[k])
    issue(swapped,"activate",410)
    assert start_time(swapped)==5003 and swapped["protection"]["first_ms"]==5009
    assert "reading" not in swapped["protection"]
    assert issue(swapped,"observe",200)["net"]==401
    # A foreign alarm without the corresponding local acceptance cannot hide an early fee.
    for when in (5009,5011):
        s=dict(deepcopy(active),now_ms=when,live=payment,alarm=deepcopy(versions[3]["alarm"]))
        issue(s,"activate",410)
        g=s["protection"]
        assert g["first_ms"]==min(5010,when) and g["chain_ms"]==when
        assert g.get("reading",{}).get("net")== (401 if when==5011 else None)
        assert s["alarm"]==versions[3]["alarm"]
    # Withdrawal of the actual C response must neither sample the end of the period nor
    # attribute it to the last vote. The previous approval remains a historical event.
    reply=C["model"]["reply"]
    saved=reply.pop("alternative")
    try:
        for when,last in product((5009,None,False,5002),(5003,86405003)):
            s=dict(deepcopy(active),now_ms=when,last_ms=last)
            issue(s,"activate",410)
            g=s["protection"]
            witness=5009 if when==5009 else None
            assert g["evidence_ms"]==g["detected_ms"]==g["first_ms"]==witness
            assert ("chain_ms" in g)==(last!=5003)
            assert all(g.get("reading",{}).get(k) is None for k in ("net","p95_ms"))
            if when==5009:
                alarm=issue(s,"observe",200)
                assert alarm["observed_ms"]==5009 and alarm["net"] is alarm["p95_ms"] is None
            else:
                assert s["quarantine"] and "clock_unavailable" in g
    finally:
        reply["alternative"]=saved
    # Both new requests and replays check the caller before any observation.
    for index,name in enumerate(STEPS):
        for base,status in ((versions[index],409),(versions[index+1],410)):
            for value in ("missing",None,True,5003.0,-1,base["now_ms"]-1):
                s=dict(deepcopy(base),now_ms=value,authorized=False)
                if value=="missing":
                    del s["now_ms"]
                original=deepcopy(s)
                issue(s,name,403)
                assert s==original
                s["authorized"]=True
                assert service_now(s) is None
                issue(s,name,status)
                for k in ("events","accepted","receipts","commits","last_ms","pointer","decisions"):
                    assert s[k]==base[k]
                s["now_ms"]=base["now_ms"]
                if base is active:
                    guard=s["protection"]
                    assert s["quarantine"] and s["fenced"] and guard["reason"]=="clock"
                    assert guard["detected_ms"] is guard["first_ms"] is None
                    assert guard["clock_fault"]==("rollback" if natural(value) else "unconfirmed")
                    assert "chain_ms" not in guard and "evidence_ms" not in guard
                    issue(s,name,status)
                else:
                    assert s==base
                    issue(s,name,200)
    # Previously sealed evidence can be rechecked. No ordinary query samples new readings.
    for signed,when,cause in product((False,True),(None,5011),("none","chain","evidence")):
        s=dict(deepcopy(active),now_ms=5012,live=deepcopy(payment))
        issue(s,"activate",410)
        if signed:
            issue(s,"observe",200)
        s["now_ms"]=when
        if cause=="chain":
            s["last_ms"]=86405003
        if cause=="evidence":
            s["evidence_ok"]=False
        issue(s,"observe",410 if signed else 409)
        g=s["protection"]
        assert g["detected_ms"]==5012 and g["first_ms"]==5010 and g["reading"]["net"]==401
        if cause!="none":
            assert g[cause+"_ms"] is None and g["clock_fault"]==("rollback" if when else "unconfirmed")
    # At each pending approval distinguish a temporary clock failure, a withdrawn input,
    # and a verified discrepancy in the retained history, including both together.
    for i,ident,block,key in ((1,"d8",D["resultWitnesses"],"V1-3"),(4,"d9",D,"restoreO0")):
        base=versions[i]
        review,publish=STEPS[i-1:i+1]
        for missing,defect in product((False,True),("cache","evidence","history")):
            s=deepcopy(base)
            s["now_ms"]=None if missing else base["now_ms"]-1
            if defect=="cache":
                s["last_ms"]+=300
            if defect=="history":
                del s["accepted"]["evolve.review/u1"]
            if defect=="evidence":
                saved=block.pop(key)
            try:
                issue(s,review,410)
            finally:
                if defect=="evidence":
                    block[key]=saved
            assert s["retired"][ident]["detected_ms"] is None
            s.update(now_ms=base["now_ms"],last_ms=base["last_ms"],accepted=deepcopy(base["accepted"]))
            issue(s,publish,409)
            r=replacement(s,"resubmit",ident)
            if defect=="evidence":
                assert r["status"]==200 and verify_referral(s,r["data"]["review"])
                s["now_ms"]=None
                assert replacement(s,"resubmit",ident)["status"]==410
                assert not verify_referral(s,r["data"]["review"])
                s["now_ms"]=base["now_ms"]
                assert replacement(s,"resubmit",ident)==r
            else:
                assert "revision_required" in s and r["status"]==409
    for index in (3,4,5):
        # A different charge receipt can leave the public summary unchanged.
        s=dict(deepcopy(versions[index]),now_ms=None,live=[dict(payment[0],settled=22)])
        issue(s,STEPS[index-1],410)
        assert "revision_required" in s and s["revision_required"] is None
        s.update(now_ms=versions[index]["now_ms"],live=[])
        issue(s,STEPS[index-1],410)
    # A stable monitor is still serving r8, so it has no existing stop to rely on.
    bins=D["performance"]["alarm"]["elapsed"]
    try:
        D["performance"]["alarm"]["elapsed"]=[[250,12]]
        stable=deepcopy(active)
        assert issue(stable,"observe",200)["state"]=="stable"
        for when in (None,stable["now_ms"]-1):
            s=dict(deepcopy(stable),now_ms=when)
            issue(s,"observe",410)
            assert s["quarantine"] and s["fenced"] and "chain_ms" not in s["protection"]
            s["now_ms"]=stable["now_ms"]
            issue(s,"observe",410)
            issue(s,"recheck",409)
            assert "chain_ms" not in s["protection"]
    finally:
        D["performance"]["alarm"]["elapsed"]=bins
    print("Service clock:",audit,"cache variants, whole-case handoff, C withdrawal, five steps and restored clocks verified.")


def intake_regression(seed):
    """Separate the event time, receipt order, first stop and eventual issue time."""
    def call(s,name,status):
        r=transact(s,s["requests"][name])
        assert r["status"]==status,(name,r)
        if status!=200:
            assert r["data"] is r["snapshot"] is None
        return r["data"]
    def live(net,n=1,at=7,held=0):
        return dict(offset_ms=at,completed=n,settled=net,held=held,timeout=0)
    active=deepcopy(seed)
    call(active,"review",200)
    active["now_ms"]=5003
    call(active,"activate",200)
    duration=R["policy"]["window_ms"]
    close=5003+duration
    def case(t,*entries):
        return dict(deepcopy(active),now_ms=t,live=list(entries))
    def times(s):
        assert monitor_intact(s)
        return [r["received_ms"] for r in s["monitor_history"]]
    checked=0
    for signed in (False,True):
        s=deepcopy(active)
        for n,(t,cost) in enumerate(((5012,401),(5020,415),(5026,427)),1):
            s["now_ms"]=t
            s["live"].append(live(cost,n))
            call(s,"activate",410)
            if signed and n==1:
                call(s,"observe",200)
            assert times(s)==[5012,5020,5026][:n] and s["protection"]["first_ms"]==5010
            for at in (t-1,t,t+1):
                x=dict(deepcopy(s),now_ms=at)
                assert clock_fault(x)==("rollback" if at<t else None)
                if signed:
                    x["evidence_ok"]=False
                    call(x,"observe",410)
                    assert x["protection"]["evidence_ms"]==(None if at<t else at)
                    assert x["accepted"]==s["accepted"] and x["alarm"]==s["alarm"]
                elif at<t:
                    call(x,"observe",409)
                    assert x["accepted"]==s["accepted"] and "alarm" not in x
                else:
                    a=call(x,"observe",200)
                    assert a["net"]==cost and a["first_stop_ms"]==a["observed_ms"]==5010
                    assert x["accepted"]["evolve.observe/u3"]["when"]==at
                    assert call(x,"observe",200)==a
                checked+=1
    one=live(401)
    for rows in ([one,live(401,2)],[one,one],[live(300,1,6),one],[live(405,1,6),one],
                 [],[live(250)],[live(401,1,29)]):
        x=case(5012,one)
        call(x,"activate",410)
        x.update(now_ms=5020,live=rows)
        call(x,"activate",410)
        assert times(x)==[5012,5020]
        call(dict(deepcopy(x),now_ms=5019),"observe",409)
        msg=call(deepcopy(x),"observe",200)
        assert msg["net"]==(405 if msg["observed_ms"]==5009 else 401)
        x.update(now_ms=5026,live=[one])
        call(x,"activate",410)
        assert times(x)==[5012,5020,5026]
        call(dict(deepcopy(x),now_ms=5025),"observe",409)
    for fail in ("none","source","history"):
        x=case(5012,one)
        if fail=="source":
            x["evidence_ok"]=False
        if fail=="history":
            x["outbox"].clear()
        call(x,"activate",410)
        x.update(now_ms=5020,live=[one,live(402,2,8),live(450,3,21)])
        call(x,"activate",410)
        assert times(x)==[5012]  # a pure poll, late receipt and future receipt add nothing
        for denied in (409,410):
            x["now_ms"]=5011
            call(x,"observe",denied)
            x["now_ms"]=5020
            call(x,"observe",200)
            assert times(x)==[5012]
    reply=C["model"]["reply"]
    x=case(5012,one)
    call(x,"observe",200)
    for t,amount,n in ((5020,415,2),(5030,420,3)):
        x.update(now_ms=t)
        x["live"].append(live(amount,n))
        call(x,"observe",410)
    old=reply.pop("alternative")
    try:
        x["now_ms"]=5029
        call(x,"observe",410)
        assert x["protection"]["evidence_ms"] is None and times(x)==[5012,5020,5030]
        y=case(5012)
        call(y,"activate",410)
        y.update(now_ms=5020,live=[live(405,1,6)])
        call(y,"activate",410)
        call(dict(deepcopy(y),now_ms=5019),"observe",409)
        assert call(y,"observe",200)["net"]==405
    finally:
        reply["alternative"]=old
    for key in ("monitor_history","monitor_receipt"):
        bad=deepcopy(x)
        del bad[key]
        call(bad,"observe",410)
        assert bad["fenced"] and bad["quarantine"]
    p=D["performance"]
    orig=p["alarm"]
    both=dict(orig,fixed=329)
    try:
        p["alarm"]=both
        for at,held,split in product((duration-1,duration),(0,1),(False,True)):
            row=live(401-held,12,at,held)
            x=case(5003+at)
            if split:
                call(x,"activate",410)
                assert x["fenced"]==(at==duration)
            x["live"]=[row]
            a=call(x,"observe",200)
            assert a["observed_ms"]==a["first_stop_ms"]==5003+at
            assert a["net"]==(401 if at==duration else 401-held)
            assert a["p95_ms"]==(251 if at==duration else None)
            want={"reserved" if held else "cost"}
            if at==duration:
                want.update(("cost","latency"))
            assert set(a["breaches"])==want and a["gaps"]==[]
            assert call(x,"observe",200)==a
            call(x,"recheck",409)
            p["alarm"]=dict(both,fixed=338)
            x["now_ms"]+=2
            call(x,"observe",410 if at==duration else 200)
            if at==duration:
                assert x["protection"]["supplement"]["reading"]["net"]==410
                assert x["alarm"]["net"]==401
            p["alarm"]=both
        # A late statement can complete the information, never erase the initial shortage.
        for payment,st,net,breaches,gaps in (
                (live(401,12,duration),orig,401,{"cost","latency"},{"cost"}),
                (live(401,12,duration),None,401,{"cost"},{"cost","latency"}),
                (live(401,12,duration),dict(both,retry=None),401,{"cost","latency"},{"cost"}),
                (live(None,12,duration,401),both,401,{"reserved","cost","latency"},{"cost"}),
                (dict(live(400,11,duration),timeout=1),both,401,{"cost","latency","timeout"},{"count","timeout"}),
                (dict(live(400,12,duration),completed=None),both,401,{"cost","latency"},{"count"})):
            p["alarm"]=st
            x=case(close,payment)
            a=call(x,"observe",200)
            assert a["net"]==net and set(a["breaches"])==breaches and set(a["gaps"])==gaps
            call(x,"recheck",409)
        p["alarm"]=None
        x=case(close,live(400,12,duration,1))
        call(x,"activate",410)
        p["alarm"]=both
        x["now_ms"]+=7
        call(x,"activate",410)
        call(dict(deepcopy(x),now_ms=close+6),"observe",409)
        report=call(x,"observe",200)
        assert (report["net"],report["p95_ms"])==(401,251) and "latency" in report["gaps"]
        call(x,"recheck",409)
        # Same cutoff and raw evidence. Different actual receipt histories and J9 approvals.
        p["alarm"]=orig
        a=case(close+2,live(22))
        b=case(close)
        call(b,"activate",410)
        b.update(now_ms=close+2,live=[live(22)])
        call(b,"activate",410)
        call(dict(deepcopy(b),now_ms=close+1),"observe",409)
        for s in (a,b):
            call(s,"observe",200)
            call(s,"recheck",200)
            call(s,"revert",200)
        assert a["alarm"]==b["alarm"] and a["signed"]["d9"]!=b["signed"]["d9"]
        stable=dict(orig,elapsed=[[250,12]])
        for phase in ("before","pending","failed","signed","approved"):
            p["alarm"]=orig if phase in ("signed","approved") else stable
            x=case(close-1 if phase=="before" else close)
            if phase=="failed":
                x.update(now_ms=5003,fail_before_commit=True)
                call(x,"observe",503)
                assert times(x)==[close] and not x["fenced"] and "alarm" not in x
                x["fail_before_commit"]=False
                back=dict(deepcopy(x),now_ms=close-1)
                call(back,"observe",409)
                assert back["fenced"] and back["quarantine"]
            elif phase in ("signed","approved"):
                call(x,"observe",200)
                if phase=="approved":
                    call(x,"recheck",200)
            else:
                call(x,"activate",410)
            p["alarm"]=dict(orig,fixed=19,retry=1)
            x["now_ms"]=close+1
            call(x,"observe",410 if phase in ("signed","approved") else 200)
            call(x,"recheck",200 if phase=="before" else 410 if phase=="approved" else 409)
            call(x,"revert",200 if phase=="before" else 409)
        p["alarm"]=stable
        broken=case(5003)
        broken["outbox"][0]["sequence"]=9
        call(broken,"activate",410)
        a=call(broken,"observe",200)
        assert a["first_stop_ms"]==5003 and a["observed_ms"]==close and a["p95_ms"]==250
    finally:
        p["alarm"]=orig
    print("Intake:",checked,"time boundaries, 7 revisions, 8 endpoints, 6 incomplete/conflicting sums and late evidence.")


def run():
    s = exercise()
    passage_regression()
    admission_regression(s)
    handoff_regression(s)
    publication_regression(s)
    service_clock_regression(s)
    intake_regression(s)
    regression(s)
    limit_regression(s)
    originals_regression(s)
    boundary_regression(s)
    clock_regression(s)
    settlement_regression(s)
    monitor_regression(s)
    approval_regression(s)
    h = C["source"]["handoff"]
    assert h == s["v68"]["proposal"]
    for field,value in dict(snapshot="Early-9",rev="V2",counter="EY-01",unknown=[],
                            members=["EY-02","EY-03"],necessary="other",status="APPROVED").items():
        rejected(isolate,D,dict(h, **{field:value}))
    for block,field,value in [
            ("sealedSets","earlyReaders",["ed1"]), ("sealedSets","unknownLinks",["K2-V5"]),
            ("sealedSets","shared",["g01"]), ("sealedSets","disjoint",False),
            ("sealedSets","holdout",["K1"]+V[1:]),("registration","thresholds",{}),
            ("registration","roles",dict(R["roles"],reviewer="ed1")),
            ("registration","times",dict(R["times"],freeze=4501))]:
        d = deepcopy(D)
        d[block][field] = value
        rejected(isolate,d,h)
    for slot in range(5):
        d = deepcopy(D)
        d["registry"]["V1"][slot]=D["registry"]["K1"][slot]
        rejected(isolate,d,h)
    d = deepcopy(D)
    d["registry"]["V1"][-1][0]=D["registry"]["K1"][-1][1]
    rejected(isolate,d,h)
    rejected(labels,dict(D,ruling={}),"blind")
    rows = expand(D)
    assert len(rows)==60
    assert classify(C["prefix"](rows["V1-3"]),True)=="E"
    a = deepcopy(rows["V1-3"])
    a["c1"]["start"][:2] = [20001,20001]
    assert classify(C["prefix"](a),True)=="U"
    a["c1"]["empty"] = True
    assert classify(C["prefix"](a),True)=="Z"
    assert s["predictions"]["V3-4"]=="U" and s["predictions"]["V4-5"]=="N"
    assert s["predictions"]["V1-2"]==s["predictions"]["V1-3"]=="E"
    assert shadow(False,s["predictions"])["n"] == 23
    assert not shadow(False,s["predictions"],["V1-5"])["equal"]
    print("C → E: exact proposal, disjoint frame checks, two blind votes and third decision, +1 ms, missed empty read")
    votes=[("q1","verified"),("q2","pending"),("q3","missing"),("q1","verified")]
    assert coverage(["q1","q2","q3"],votes)==(1,3)
    assert initial("ABC","AAB")== (2,3) and initial("ABC","AABC")== (3,3)
    events = [(1,"n1","EY-01","g01"),(2,"n1","EY-01","g01"),(3,"n2","EY-02","g02")]
    key = (s["scope"],2,s["active"])
    assert issue_cycle([events[0],events[2]],0,{},*key)[0] == 1
    cursor,sink,batch=issue_cycle(events,0,{},*key)
    assert cursor == 3 and len(sink)==2 and batch
    assert issue_cycle(events,cursor,sink,*key)==(cursor,sink,batch)
    print("I/J: initial 2/3 → 3/3, catalogue 1/3, cursor 3, distinct occurrences 2, one proposal")
    comp = s["v68"]["compare"]
    assert all(k["ok"] for k in comp.values())
    assert comp["both"]["bands"][6] == ["7/17","5/8"] and comp["both"]["n"]==729
    for name,r in comp.items():
        print(name, "TP, FN, FP, U, empty", [tuple(t[k] for k in ("tp","fn","fp","unknown","empty"))
              for t in (r["old"],r["new"])], "paired delta",r["bands"][6])
    assert s["v68"]["duties"]==dict(initial=(30,30),verified=(17,17),scan=(36,36),delivery=(17,17))
    roots = [u for u in s["predictions"] if rows[u]["c1"]["start"] is not None]
    for index in range(len(D["o0"]["items"])):
        less = deepcopy(D["o0"])
        lost = less["items"].pop(index)
        less["items"].append(less["items"][0])
        assert initial(roots,initial_receipts(rows, roots, less)) == (29,30)
    missing = exercise(less)
    assert not missing["initial_complete"] and missing["check"]["gaps"] == ["O0"]
    assert transact(missing,missing["requests"]["review"])["status"] == 409
    less["items"].append(lost)
    assert initial(roots,initial_receipts(rows, roots, less)) == (30,30)
    less["items"][0][-1]="wrong-stamp"
    assert initial(roots,initial_receipts(rows,roots,less)) == (29,30)
    less["binding"]["grant"]=True
    assert not initial_receipts(rows,roots,less)
    print("O0: 30 individual omissions give 29/30 even with a duplicate. Missing receipt blocks review.")
    trials=s["v68"]["variants"]
    assert len(trials)==14 and len({v["manifest"] for v in trials.values()})==12
    assert trials["whole"]["probe"]==dict(slack_ms=6000,question="S",route="prefix",
                                         uncertain=[-1000,7000],accepted=["a"])
    assert trials["whole"]["performance"]==bill("shadow")
    # Flip one Q confirmation. The total is still 16/17, the weakest stratum is 7/8.
    weak = dict(s["predictions"])
    weak["V6-6"]="U"
    scores=compare(rows,s["v68"]["baseline"],weak,s["v68"]["ref"],V)
    assert Q(scores["both"]["new"]["tp"],17)>Q(9,10) and not scores["Q"]["ok"]
    # Historical 10 + 10 exercise: reconstruct TP and FP from unique confirmations.
    reference = {f"{g}-{i}":"E" if g=="yes" else "N" for g in ["yes","no"] for i in range(1,11)}
    def quality(t,f):
        pos = {f"{g}-{i}" for g,n in [("yes",t),("no",f)] for i in range(1,n+1)}
        hit = len([k for k in pos if reference[k]=="E"])
        return Q(hit,10),Q(len(pos)-hit,len(pos))
    prior,current = quality(6,1),quality(9,2)
    assert current[0]>prior[0] and current[1]>prior[1]
    print("14 contrasts / 12 manifests. Q 7/8 fails. Historical FP ratio 1/7 → 2/11: reject.")
    q = s["requests"]
    def step(z, req, code):
        before = deepcopy(z)
        out = transact(z,req)
        assert out["status"]==code, out
        if code!=200:
            assert out["data"] is out["snapshot"] is None and no_business_write(before,z)
        else:
            after = deepcopy(z)
            assert transact(z,req)==out and after==z
        return out
    step(s,q["activate"],409)
    step(s,dict(q["review"],body={"bad":True}),422)
    for name in ("review","activate","observe","recheck","revert"):
        if name=="observe":
            for k,v in dict(scope={},watermark=91,next={}).items():
                step(dict(deepcopy(s),**{k:v}),q[name],409)
        if name in ("activate","revert"):
            previous = "review" if name=="activate" else "recheck"
            for k,v in dict(scope={},watermark=99,next={},check={},compatible=False,old_valid=False,
                            lease_until=s["now_ms"],evidence_ok=False,decision_valid=False,
                            initial_complete=False,shadow=False,delivery_ok=False,parts=["other"]).items():
                broken = dict(deepcopy(s),**{k:v})
                step(broken,q[previous],410)
                step(broken,q[name],409)
            for v in (dict(authorized=False),dict(grant=2)):
                broken = dict(deepcopy(s),**v)
                for x in (previous,name):
                    step(broken,q[x],403)
            broken=deepcopy(s)
            broken["next"]["environment"]["prompt"]="reviewed-after-change"
            step(broken,q[name],409)
            broken=deepcopy(s)
            broken["v68"]["labels"][0]["V1"][0]="NNNNNN"
            step(broken,q[name],409)
            step(dict(deepcopy(s),fail_before_commit=True),q[name],503)
            step(s,dict(q[previous],body=dict(q[previous]["body"],expected="rX")),409)
        print(name, F["canon"](step(s,q[name],200)))
    for stale in ("review","activate","observe","recheck"):
        step(s,q[stale],410)
    assert s["pointer"]=="r9" and s["parts"]==[s["batch"]]*2 and not s["fenced"]
    assert len(s["outbox"])==len(s["events"])==2 and s["events"][-1]["rollback_to"]=="r7"
    assert len(s["receipts"])==5
    print("5 immediate replays; stale context / authority, stale target and commit refusal. r7 → r8 → fenced → r9.")


if __name__=="__main__":
    run()
