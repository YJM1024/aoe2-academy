"""016 r1 author checks. Run from any directory with python3 -B. Offline, read-only."""
import argparse
import json
from collections import Counter
from copy import deepcopy
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def unique(rows):
    data = dict(rows)
    if len(rows) != len(data):
        raise ValueError("duplicate key")
    return data


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"), object_pairs_hook=unique)


def contract(name):
    return load("contracts/" + name + ".json")


def check(ok, reason):
    if not ok:
        raise AssertionError(reason)


def equal(got, wanted, where):
    # Distinguish true/1 and false/0 in all nested results.
    if json.dumps(got, sort_keys=True) != json.dumps(wanted, sort_keys=True):
        raise AssertionError(f"{where}: got {got!r}, wanted {wanted!r}")


def match(d):
    if d["route"] != "localProgram" or d["permission"] != "ANALYSIS":
        return {"reject": "USE_DENIED"}
    if d["kind"] != "SIMULATED":
        return {"reject": "EVIDENCE_KIND"}
    lo, hi = d["window"]
    seen = {}
    for locator, seat, at, known, completed, product in d["events"]:
        if seat != d["seat"] or not lo <= at < hi or known > d["cutoff"] or not completed:
            continue
        key = d["sameContribution"].get(locator, locator)
        if seen.setdefault(key, (at, product)) != (at, product):
            return {"status": "CONFLICT", "gaps": [
                {"code": "CONTRADICTORY_CONTRIBUTION", "path": "/events",
                 "recovery": "核正同一贡献的发生时刻和产品后重新去重"}]}
    if d["coverage"] != "FULL":
        gap = {"code": "INCOMPLETE_COVERAGE", "path": "/coverage",
               "recovery": "补齐同席同窗各页和覆盖证明后重算分子与分母"}
        if not seen:
            return {"status": "UNKNOWN", "coverage": d["coverage"], "gaps": [gap]}
        return {"status": "PARTIAL", "coverage": d["coverage"], "gaps": [gap],
                "subset": [sum(product == d["countProduct"] for _, product in seen.values()), len(seen)]}
    if not seen:
        return {"status": "UNKNOWN", "denominator": 0, "gaps": [
            {"code": "ZERO_DENOMINATOR", "path": "/denominator",
             "recovery": "同口径更正后有完成件才可重算，否则保持未知"}]}
    ratio = [sum(product == d["countProduct"] for _, product in seen.values()), len(seen)]
    return {"status": "KNOWN", "ratio": ratio, "basis": sorted(seen), "modelSends": 0}


def cut(d):
    """Fixture adapter constructs a new bounded projection before the consumer runs."""
    if not d["grantActive"] or d["grant"] != d["access"]:
        return {"status": "RESTRICTED"}
    if (d["game"], d["build"], d["observer"], d["purpose"], d["clock"]) != (
            "01395", 175278, 1, "REPLAY", "game-ms"):
        return {"reject": "SCOPE_MISMATCH"}
    if not d["pageComplete"]:
        return {"reject": "INCOMPLETE"}
    t = d["cutoff"]
    return {
        "completion": d["completion"] if d["completion"][1] <= t else None,
        "commands": [row for row in d["commands"] if row[1] <= t],
        "points": [[k, at, member, None if k in d["withdrawTargets"] else target]
                   for k, at, member, target in d["points"] if at <= t],
        "lists": [row for row in d["lists"] if row[0] <= t] if d["selected"] else None,
    }


def tactics(package):
    if "completion" not in package:
        return package
    done = package["completion"]
    after = {}
    for key, t, member, target in sorted(package["points"], key=lambda p: p[1]):
        if done and t > done[1]:
            after.setdefault(member, (t, target))
    matches = []
    for key, t, members, target in package["commands"]:
        for member in members:
            seen = after.get(member, (None, None))[1]
            matches.append("UNKNOWN" if seen is None else target == seen)
    targets = [target for _, target in after.values()]
    times = {t for t, _ in after.values()}
    same_point = len(after) == 2 and len(times) == 1
    split = len(set(targets)) == 2 if same_point and None not in targets else "UNKNOWN"
    queues = package["lists"]
    counts = "UNSELECTED" if queues is None else "NOT_YET"
    if queues:
        latest = max(queues, key=lambda r: r[0])[1]
        counts = [len(latest), sum(q[2] for q in latest)]
    return {"completed": True if done else "UNKNOWN", "split": split, "matches": matches,
            "gap_ms": min(times) - done[1] if same_point else None, "list": counts,
            "queueAdmission": "UNKNOWN", "intent": "UNKNOWN"}


def tactical_point(d):
    s = d["signal"]
    start, stop = d["window"]
    if not s or not start <= s[1] < stop or s[2] > d["cutoff"]:
        return {"points": 0, "residue": "MISSING_OPPORTUNITY"}
    acts = {(k, option) for k, op, option, at, seen in d["commitments"]
            if op == s[0] and option in d["legal"] and s[2] <= at < stop and seen <= d["cutoff"]}
    if not acts:
        return {"points": 0, "residue": "MISSING_COMMITMENT"}
    (act, choice), = acts
    types = [name for name, option in d["detectors"] if option == choice]
    extra = [question for name, question in d["templates"] if name in types]
    return {"points": 1, "anchor": [d["root"], d["subject"], s[0], d["question"], act],
            "answers": list(dict.fromkeys(d["mandatory"] + extra)), "choice": choice,
            "type": types[0] if types else "UNNAMED", "intent": "UNKNOWN",
            "combinations": len(d["combinationHits"]) if d["coverage"] == "FULL" else "UNKNOWN"}


def knowledge(d):
    paths = {k: {k} for k in d["K"]}
    for layer in ("P", "X", "handout"):
        for k, children in d[layer].items():
            if k in paths or any(c not in paths for c in children):
                return {"reject": "BAD_REF"}
            paths[k] = set().union(*(paths[c] for c in children))
    support = {tuple(row[1:]) for row in d["cases"] if row[0] not in d["removed"] and row[1] == "c1@1"}
    if d["revokedClaims"]:
        return {k: "RESTRICTED" if paths[k].intersection(d["revokedClaims"]) else sorted(paths[k])
                for k in ("where", "lesson", "terms")}
    affected = [k for k in paths if k not in d["K"] and "c1@1" in paths[k] and not support]
    return {"where": sorted(paths["where"]), "c1Support": len(support),
            "c1Level": d["K"]["c1@1"][0], "withdrawn": sorted(affected), "terms": sorted(paths["terms"])}


def normal(segments):
    out = []
    for a, b in sorted(segments):
        check(type(a) is type(b) is int and a < b, "invalid span")
        if out and a <= out[-1][1]:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def intersect(x, y):
    return normal([[max(a, c), min(b, d)] for a, b in x for c, d in y if max(a, c) < min(b, d)])


def length(parts):
    return sum(b - a for a, b in parts)


def observatory(d):
    # Same deterministic operators as D04. No executable text from input.
    ops = {"normalize": normal, "intersect": intersect, "crop": lambda x, y: intersect(x, [y]),
           "measure": length}
    if d["use"] != "ANALYSIS":
        return {"reject": "USE_DENIED"}
    if d["unit"] != "ms":
        return {"reject": "BAD_TYPE"}
    if len(set(d["members"])) != 2 or not d["sameTarget"]:
        return {"status": "NOT_APPLICABLE"}
    if not d["continuous"] or d["coverage"] != "FULL":
        return {"status": "UNKNOWN"}
    if d["executor"] != "localProgram" or any(op not in ops for _, op, _ in d["steps"]):
        return {"reject": "UNSUPPORTED_IMPL"}
    table = {m: d["segments"][m] for m in d["members"]}
    table["target"] = d["target"]
    steps = d["steps"].copy()
    keys = {k for k, _, _ in steps}
    if len(keys) != len(steps) or keys.intersection(table) or any(
            arg not in keys and arg not in table for _, _, args in steps for arg in args):
        return {"reject": "BAD_REF"}
    if d["budget"] < len(steps):
        return {"status": "NOT_RUN"}
    while steps:
        ready = [row for row in steps if all(a in table for a in row[2])]
        if not ready:
            return {"reject": "CYCLE"}
        for key, op, args in ready:
            table[key] = ops[op](*(table[a] for a in args))
            steps.remove([key, op, args])
    return {"status": "KNOWN", "segments": table["focus"], "exposure_ms": table["exposure_ms"],
            "work": len(keys)}


def simple(name, case):
    fn = {"H01": match, "H02": lambda d: tactics(cut(d)), "H03": tactical_point,
          "H04": knowledge, "H05": observatory}[name]
    origin = case["input"]
    base = fn(deepcopy(origin))
    equal(base, case["expect"], name)
    for i, (change, expect) in enumerate(case["variants"]):
        trial = deepcopy(origin)
        trial.update(deepcopy(change))
        equal(fn(trial), expect, f"{name}/{i}")
        restored = deepcopy(origin)
        if name == "H02" and ("grantActive" in change or "access" in change):
            restored.update(grant="new3", access="new3")
        equal(fn(restored), base, f"{name}/{i}/restore")
    if name == "H01":
        # Cross-check the ratio invariant after filtering as well as with an empty source.
        for coverage in ("FULL", "PARTIAL", "UNVERIFIED"):
            for events in ([], origin["events"]):
                for cutoff in (1000, 2100):
                    out = match(dict(origin, events=events, cutoff=cutoff, coverage=coverage))
                    for field in ("ratio", "subset"):
                        if field in out:
                            n, total = out[field]
                            check(0 <= n <= total and total > 0, "empty ratio")
                    if not events or cutoff == 1000:
                        equal(out["status"], "UNKNOWN", "zero or unproved denominator")
                        check("ratio" not in out and "subset" not in out, "empty counts exposed")
                        check((out.get("denominator") == 0) == (coverage == "FULL"), "false zero")
                        check(all(out["gaps"][0][k] for k in ("code","path","recovery")), "gap")
    if name == "H02":
        early = cut(dict(origin, cutoff=562630))
        check(len(early["points"]) == 2 and not early["lists"], "cut before read")
        check(cut(dict(origin, selected=False))["lists"] is None, "unselected leaked")
        equal(cut(dict(origin, grantActive=False)), {"status": "RESTRICTED"}, "no cache access")
    return f"{len(case['variants'])} variants + restore, {base}"


def timed_values(raw, span):
    a, b = (normal(raw[r]) for r in ("R1", "R2"))
    common = intersect(a, b)
    local = intersect(common, [span])
    return {"R1.active": a, "R2.active": b, "parallel": common, "busy_ms": length(normal(a+b)),
            "facility_ms": length(a)+length(b), "overlap_ms": length(common),
            "clipped": local, "local_ms": length(local)}


def all_ticks(raw, span):
    # Independent oracle for small integral windows. Never use this materialization at match scale.
    def ticks(rows):
        return {i for a, b in rows for i in range(a, b)}

    def compress(instants):
        return [[i, j] for i, j in zip(sorted(t for t in instants if t-1 not in instants),
                                      sorted(t+1 for t in instants if t+1 not in instants))]

    a, b = ticks(raw["R1"]), ticks(raw["R2"])
    cutset = (a & b) & ticks([span])
    return {"R1.active": compress(a), "R2.active": compress(b), "parallel": compress(a & b),
            "busy_ms": len(a | b), "facility_ms": len(a)+len(b), "overlap_ms": len(a & b),
            "clipped": compress(cutset), "local_ms": len(cutset)}


def vary_duration(raw, window, default, variant):
    if not variant.get("grantActive", True):
        return {"status": "RESTRICTED"}
    if "ANALYSIS" not in variant.get("allowedUses", ["ANALYSIS"]):
        return {"reject": "USE_DENIED"}
    span = variant.get("targetWindow", default)
    if span[0] >= span[1]:
        return {"reject": "BAD_TYPE"}
    if span[0] < window[0] or span[1] > window[1]:
        return {"reject": "SCOPE_MISMATCH"}
    if not variant.get("supportsDuration", True):
        return {"status": "UNSUPPORTED"}
    if not variant.get("independent", True):
        return {"status": "NOT_APPLICABLE", "reason": "DISTINCT_REQUIRED"}
    if not variant.get("continuous", True):
        return {"status": "UNKNOWN", "reason": "CONTINUITY_UNPROVEN",
                "coobserved": set(raw) <= set(variant["insteadOfSegments"]["active"])}
    data = {k: variant.get(k, rows) for k, rows in raw.items()}
    if intersect(data["R1"], variant.get("equalAuthorityStopR1", [])):
        return {"status": "CONFLICT"}
    v = timed_values(data, span)
    if variant.get("coverage") == "PARTIAL":
        subset = intersect(v["parallel"], variant["coveredR2"])
        return {"status": "PARTIAL", "subset": {"type": "Intervals", "data": subset},
                "coverage": {"numerator": length(variant["coveredR2"]), "denominator": length([window])},
                "lower_ms": length(subset)}
    return dict(v, status="KNOWN")


def d04(case):
    a, b, c, d, e = (contract(n) for n in ("core", "features", "templates", "runtime", "executors"))
    f, r, plan = a["fixture"], d["D04"], c["plan"]
    equal(f["scope"], b["scope"], "scope")
    raw = {k: b["inputs"][k]["fields"][0]["value"]["data"] for k in ("R1", "R2")}
    equal(raw, f["segments"], "raw")
    local = []
    for row in f["runs"]:
        span = b["inputs"][row["manifest"]]["params"][0]["value"]["data"]
        equal(span, row["targetWindow"], "window")
        v = timed_values(raw, span)
        equal(v, all_ticks(raw, span), "independent ms")
        for k in ("clipped", "local_ms"):
            equal(v[k], row[k], row["manifest"])
        local.append(v["local_ms"])
    for variant in b["variants"]:
        inputs = {k: v for k, v in variant.items() if k not in ("case", "expect")}
        actual = vary_duration(raw, f["scope"]["window"], f["runs"][0]["targetWindow"], inputs)
        equal({k: actual[k] for k in variant["expect"]}, variant["expect"], variant["case"])
    full = timed_values(raw, f["runs"][0]["targetWindow"])
    equal(full, {k: val["value"] for k, val in b["values"].items()}, "B values")
    for k in ("parallel", "overlap_ms", "busy_ms", "facility_ms"):
        equal(full[k], f[k], k)
    done, writes = set(), []
    calls = plan["calls"]
    for wave in r["waves"]:
        check(len(wave) <= r["run"]["concurrency"], "wave")
        for i in wave:
            step, deps, origin = calls[i]
            check(i not in done and set(deps) <= done, "dependencies")
            idx, mode, new, reused = r["attempts"][i]
            equal(idx, i, "attempt")
            if i == origin:
                check(mode == "SIMULATED" and not reused, "mode")
                writes.extend(new)
            else:
                check(mode == "REUSE" and origin in done and not new, "reuse")
                equal(reused, r["attempts"][origin][2], "reuse binding")
        done.update(wave)
    equal(sorted(writes), sorted(full), "8 outputs")
    equal(sorted(done), list(range(len(calls))), "all calls")
    work = sum(i == row[2] for i, row in enumerate(calls))
    reuse = len(done) - work
    sends = sum(route["executor"] != b["ports"]["executor"] for route in plan["routes"])
    equal(c["request"]["budget"], r["task"]["budget"], "budget")
    check(work <= r["task"]["budget"][0]["max"], "work")
    counts = dict(logical=len(done), computed=work, reuse=reuse, values=len(writes),
                  **{k: full[k] for k in ("overlap_ms", "local_ms", "busy_ms", "facility_ms")})
    equal(counts, plan["expected"], "plan")
    direct = sum(row["role"] in ("DATA", "PARAMETER") for row in b["reads"])
    equal(dict(counts, work=work, dataAndParamReads=direct, modelSends=sends), r["expected"], "runtime")
    equal([row["input"] for row in b["reads"] if row["role"] == "REUSE"],
          [k for _, _, _, items in r["attempts"] for k in items], "reuse paths")
    for row in r["variants"]:
        mode, questions, budget, cancel = row[:4]
        use, available, published, pending, nxt = [], budget, [], "none", "none"
        for branch, dim in (("F", "full"), ("L", "local")):
            if mode == "QUESTION" and dim not in questions:
                continue
            group = [i for i, call in enumerate(calls) if call[0][0] == branch]
            need = [i for i in group if calls[i][2] not in use]
            if len(need) > available:
                pending, nxt = branch+"_NOT_RUN", calls[need[0]][0][2]
                break
            for i in group:
                if budget-available == cancel:
                    pending, nxt = branch+"_CANCELLED", calls[i][0][2]
                    break
                use.append(i)
                available -= i in need
            else:
                published.append(branch)
        equal([use, budget-available, available, published, pending, nxt], row[4:], "variant")
    owned = [intersect(full["parallel"], [span]) for span in r["sharding"]["main"]]
    equal(owned, r["sharding"]["expectedOwned"], "shards")
    equal(sum(map(length, owned)), full["overlap_ms"], "no duplicate halo")
    with_t = c["withTemplate"]
    check(set(with_t["evidence"].values()) == {"UNKNOWN"}, "D04 insufficient")
    equal(c["catalog"]["mandatory"] + [item["dimension"] for item in c["catalog"]["template"]["binding"]],
          e["D04"]["mandatory"], "template")
    equal({k: full[k] for k in ("overlap_ms", "local_ms", "facility_ms")},
          {k: e["D04"]["expected"][k] for k in ("overlap_ms", "local_ms", "facility_ms")}, "E")
    result = dict(lengths=[full["overlap_ms"]]+local, work=work, reuse=reuse, sends=sends)
    equal(result, case["expect"], "D04")
    return result


def identical(left, right):
    return json.dumps(left, sort_keys=True) == json.dumps(right, sort_keys=True)


def authorized_packet(approved, identity):
    """Rebuild both ends from the fixture's independent approval and D's attempt."""
    scope, aliases = approved["scope"], approved["aliases"]
    identity_cols = ("task", "plan", "subject", "run", "shard", "step", "attempt_no",
                     "request_token", "provider", "send_key", "rate")
    sid = identity["item"]
    check((aliases["g"], aliases["v"], aliases["x"], scope["manifest"]) ==
          (scope["root"], scope["observer"], identity["subject"], identity["manifest"]), "M1 alias")
    local = dict(scope=scope, mode="SIMULATED", dimension="replacementReading", feature="reading",
                 method="classifyNote", output="candidate", executor="E3", prompt="pm1",
                 validator="vmCheck1", supplementRound=0, packageMap=aliases, allowed=[sid],
                 itemMap={sid: [identity["subject"], "replacementReading", "reading"]},
                 originColumns=approved["columns"][:7], origins=[],
                 **{k: identity[k] for k in identity_cols})
    item = dict(id=sid, target="x", ask=local["dimension"], port=local["output"], unit="unit-count",
                alternatives=["replace","other","unclear"], missing=["NET_AND_PLAN","TARGET_AND_TIME","ACTUAL_INTENT"],
                evidence=[])
    for row in approved["proof"]:
        key, record, path, contribution, at, known, role, kind, raw = row
        check(scope["window"][0] <= at < scope["window"][1] and at <= known <= scope["cutoff"],
              "M1 approval timing")
        local["origins"].append(row[:7])
        if role == "QUERY":
            item["counter"] = dict(key=key, kind=kind, known=known, coverage="FULL", matches=raw)
            local["search"] = dict(id=record, snapshot=scope["facts"], index=approved["index"],
                                   subject=identity["subject"], team=approved["team"], unit=approved["unit"],
                                   predicate=kind, window=scope["window"], cutoff=scope["cutoff"],
                                   shards=[identity["shard"]], coverage="FULL", matches=raw, status="KNOWN")
        else:
            entry = dict(key=key, kind=kind, at=at, known=known, team=approved["team"], type=approved["unit"])
            entry["text" if kind == "note" else "count"] = raw
            item["evidence"].append(entry)
    public = dict(root="g", observer="v", kind=scope["evidenceKind"],
                  **{k: scope[k] for k in ("purpose","clock","window","cutoff")})
    req = dict(schema="reading1", batch=aliases["batch"], model=approved["model"],
               params={"temperature": 0, "maxOutputTokens": 30}, scope=public,
               instruction=approved["instruction"], items=[item])
    return local, req


def reading(m, predicate, approved=None):
    if approved is None:
        approved = load("examples/vectors.json")["H07"]["approved"]
    identity = contract("runtime")["M1"]["identity"]
    valid_local, valid_req = authorized_packet(approved, identity)
    req, res, local, receipt = (m.get(k) for k in ("request", "response", "local", "receipt"))
    if (approved.get("grantActive") is not True or not isinstance(local, dict)
            or not isinstance(local.get("scope"), dict)
            or any(local["scope"].get(k) != approved["scope"][k] for k in ("grant","audience"))):
        return "RESTRICTED"
    if not identical(local, valid_local) or not isinstance(req, dict):
        return "REJECT_BEFORE_SEND"
    if (not identical(req.get("scope"), valid_req["scope"]) or not isinstance(req.get("items"), list)
            or len(req["items"]) != 1 or not isinstance(req["items"][0], dict)):
        return "REJECT_BEFORE_SEND"
    item, = req["items"]
    counter, scope = item.get("counter"), local["scope"]
    evidence = item.get("evidence")
    if (not isinstance(counter, dict) or not isinstance(evidence, list) or len(evidence) != 3
            or not all(isinstance(row, dict) for row in evidence)):
        return "REJECT_BEFORE_SEND"
    loss, fill, note = evidence
    if (any(type(ev.get(k)) is not int for ev in evidence for k in ("at", "known"))
            or any(type(ev.get("count")) is not int for ev in (loss, fill))
            or type(counter.get("known")) is not int):
        return "REJECT_BEFORE_SEND"
    if note["known"] > scope["cutoff"]:
        return "OMIT_NOTE_NO_SEND"
    if counter.get("coverage") != "FULL" or counter["known"] > scope["cutoff"]:
        return "INCOMPLETE_COUNTER_NO_SEND"
    if counter.get("matches"):
        return "CONFLICT_NO_SEND"
    if not loss["at"] < note["at"] < fill["at"] or loss["count"] != fill["count"] or loss["count"] <= 0:
        return "NO_EXACT_MATCH_NO_SEND"
    if not identical(req, valid_req):
        return "REJECT_BEFORE_SEND"
    receipt_ids = ("provider", "send_key", "remote_id", "bill", "rate")
    meter_fields = ("totalInput","cachedInput","output","reasoningInOutput","extraMU")
    if (not isinstance(receipt, dict) or set(receipt) != set(receipt_ids+meter_fields+("actualModel","receipt"))
            or any(receipt[k] != identity[k] for k in receipt_ids)
            or any(type(receipt[k]) is not int or receipt[k] < 0 for k in meter_fields)
            or receipt["actualModel"] != req["model"] or receipt["receipt"] != "COMPLETED"
            or not isinstance(res, dict) or set(res) != {"schema", "model", "batch", "items"}
            or any(req[k] != res[k] for k in ("schema", "model", "batch"))):
        return "REJECT_BATCH"
    if not isinstance(res["items"], list) or len(res["items"]) != 1 or not isinstance(res["items"][0], dict):
        return "REJECT_ITEM"
    out = res["items"][0]
    quote = out.get("quote")
    # Closed positive fixture. Require the vacancy and the action together in a contiguous span.
    if (set(out) != {"id","target","ask","port","label","support","counter","gaps","falsifier","quote"}
            or any(out[k] != item[k] for k in ("id", "target", "ask", "port"))
            or not isinstance(out["support"], list) or not all(isinstance(k, str) for k in out["support"])
            or sorted(out["support"]) != sorted(e["key"] for e in evidence)
            or out["counter"] != [counter["key"]] or out["gaps"] != []
            or not isinstance(quote, dict) or set(quote) != {"key", "text"}
            or quote["key"] != note["key"] or not isinstance(quote["text"], str)
            or quote["text"] not in note["text"] or predicate not in quote["text"]
            or "空出来的两个位置补齐" not in quote["text"]
            or out["label"] != "replace" or out["falsifier"] != "OTHER_ASSIGNMENT"):
        return "REJECT_ITEM"
    return "VALIDATED_CANDIDATE"


def m1(case):
    e, runtime = contract("executors"), contract("runtime")["M1"]
    m = {k: e["M1"][k] for k in ("request", "response", "local", "receipt")}
    verdict = reading(m, case["quotePredicate"])
    equal(verdict, e["M1"]["expected"]["result"], "M1")
    equal(reading(m, case["quotePredicate"], dict(case["approved"], grantActive=False)),
          "RESTRICTED", "M1 current authorization")
    for row in e["validation"]["cases"] + case["additional"]:
        example = deepcopy(m)
        for path, value in row.get("patch", {row.get("omit"): None}).items():
            obj = example
            *parents, key = path[1:].split("/")
            for node in parents:
                obj = obj[int(node) if isinstance(obj, list) else node]
            if "omit" in row:
                del obj[key]
            else:
                obj[int(key) if isinstance(obj, list) else key] = value
        equal(reading(example, case["quotePredicate"]), row["expect"], path)
    meter, bill = e["meter"], m["receipt"]
    rate, caps, budget = meter["perToken"], meter["caps"], meter["budget"]
    equal([rate, caps, budget], [runtime["ratePerToken"], runtime["caps"], runtime["budget"]], "D/E")
    local = m["local"]
    for k, expected in runtime["identity"].items():
        actual = local["scope"][k] if k == "manifest" else (
            local["allowed"][0] if k == "item" else local.get(k, bill.get(k)))
        equal(actual, expected, "identity "+k)
    units = {"I": bill["totalInput"]-bill["cachedInput"], "C": bill["cachedInput"], "O": bill["output"]}
    check(all(0 <= units[k] <= caps[k] for k in rate)
          and bill["totalInput"] <= caps["totalInput"] and bill["reasoningInOutput"] <= units["O"], "usage")
    reserve = sum(rate[k]*caps[k] for k in rate) + caps["extraMU"]
    fee = sum(rate[k]*units[k] for k in rate) + bill["extraMU"]
    # Explicit replay. A timeout is not permission to retry. One settlement per provider/bill.
    ledger, rows = {}, []
    held, sends, known, frozen = reserve, 0, False, False
    events = [("hold", None), ("timeout", None), ("completed", fee), ("accepted", None),
              ("duplicate", fee), ("disputed", case["conflictingBillMU"])]
    for event, amount in events:
        if event == "timeout":
            sends += 1
        if amount is not None:
            key = (bill["provider"], bill["bill"])
            posted = ledger.setdefault(key, amount)
            frozen = amount != posted
            known = not frozen
            held = max(reserve, amount)-posted if frozen else 0
        net = sum(ledger.values())
        rows.append([sends, held, net, budget-held-net, known, frozen])
    equal(rows, [r[1:] for r in meter["timeline"]], "E bill")
    equal([r + [verdict if i >= 2 else "PENDING"] for i, r in enumerate(rows)],
          [r[1:] for r in runtime["timeline"]], "D bill")
    equal([[sends, reserve, 0, budget-reserve, "UNRESOLVED", "PENDING"],
           [sends, 0, net, budget-net, "SETTLED", "RESTRICTED"],
           [sends, 0, net, budget-net, "SETTLED", "AUDIT_ONLY"],
           [sends, 0, 0, budget, "CLEARED", "FAILED"]],
          [r[1:] for r in meter["afterTimeout"]], "branches")
    equal(meter["afterTimeout"], runtime["afterTimeout"], "D/E late")
    ruling = meter["disputeResolution"]["finalAmount"]
    equal([r[2] for r in runtime["disputeResolution"]["afterPosted"]][-3:], [ruling]*3, "adjust once")
    equal(runtime["disputeResolution"]["afterPostedEntries"][-1][3], ruling-net, "adjustment")
    result = dict(held=reserve, paid=net, disputedHold=held, sends=sends)
    equal(result, case["expect"], "M1 fee")
    return result


def item_inputs(g):
    # Arms see neither votes, origin families, pre-computed labels nor calibration outcomes.
    return [{k: row[k] for k in ("id", "signals", "overlap_ms")} for row in g["items"]]


def classify(row, mode, requires):
    check(row["overlap_ms"] > 0, "ineligible overlap")
    if mode == "parallelOnly":
        return "A"
    if mode == "alwaysUnknown":
        return "U"
    check(mode == "allRequiredPerCode", "unsupported strategy")
    return "".join(k for k in "AER" if set(requires[k]) <= set(row["signals"])) or "U"


def independent_frame(groups, roots, required, fault):
    """Connected components of disclosed provenance, including aliases outside the frame."""
    if len(roots) != required or sorted(roots) != sorted(groups["holdout"]):
        return False
    edges = list(fault.get("addSourceEdges", []))
    if fault.get("addSourceEdge") != [] and "addSourceEdge" in fault:
        edges.append(fault["addSourceEdge"])
    adjacency = {}
    for pair in edges:
        if (not isinstance(pair, (list, tuple)) or len(pair) != 2
                or not all(type(v) is str and v.strip() for v in pair)):
            return False
        a, b = pair
        adjacency.setdefault(a, set()).add(b)
        adjacency.setdefault(b, set()).add(a)
    component = {}
    for seed in adjacency:
        if seed in component:
            continue
        todo = [seed]
        while todo:
            x = todo.pop()
            if x not in component:
                component[x] = seed
                todo.extend(adjacency[x])
    def family(x):
        return component.get(x, x)
    roles = {}
    for pool, members in groups.items():
        for x in members:
            if roles.setdefault(family(x), pool) != pool:
                return False
    unseen = {family(root) for root in roots}
    tuned = {family(root) for root in fault.get("tunedOn", [])}
    return len(unseen) == required and unseen.isdisjoint(tuned)


def evaluate(g, fault):
    blind, groups, limit = g["blind"], g["groups"], g["limits"]
    roots = [x["root"] for x in g["items"]]
    if (not independent_frame(groups, roots, limit["roots"], fault)
            or blind["left"]["actor"] == fault.get("rightActor", blind["right"]["actor"])):
        return {"status": "BLOCK_BEFORE_OPEN"}
    check(len(set(x["id"] for x in g["items"])) == len(roots), "duplicate opportunity")
    check(sorted(x["blindKey"] for x in g["items"]) == sorted(set(blind["order"])), "blind map")
    votes = {}
    for i, k in enumerate(blind["order"]):
        left, right = (blind[side]["votes"][i] for side in ("left", "right"))
        winner = left
        if left != right:
            decisions = [r for r in blind["resolutions"] if r["blindKey"] == k and k != fault.get("removeResolution")]
            if not decisions:
                return {"status": "NEED_EVIDENCE"}
            dec, = decisions
            check(dec["actor"] not in (blind["left"]["actor"], blind["right"]["actor"]), "arbiter")
            winner = blind[dec["choose"]]["votes"][i]
        if winner == blind["unresolved"]:
            return {"status": "NEED_EVIDENCE"}
        votes[k] = winner
    ref = [votes[item["blindKey"]] for item in g["items"]]
    classes, items = g["codeOrder"]+[g["insufficient"]], item_inputs(g)
    totals = [ref.count(k) for k in classes]
    if min(totals) < limit["minPerClass"] or fault.get("AT1Unsettled", 0) > limit["maxUnsettled"]:
        return {"status": "NEED_EVIDENCE"}
    scores = {"reference": ref, "order": [x["id"] for x in items], "classOrder": classes}
    for name in (g["baseline"], g["candidate"], g["control"]):
        arm = g["arms"][name]
        pred = [fault.get(name+"Replace", {}).get(x["id"], classify(x, arm["mode"], g["requires"]))
                for x in items]
        hits = [sum(y == p == k for y, p in zip(ref, pred)) for k in classes]
        tp = fp = fn = wrong = false_named = 0
        for y, p in zip(ref, pred):
            gold, actual = set(y)-{"U"}, set(p)-{"U"}
            tp += len(gold & actual)
            fp += len(actual-gold)
            fn += len(gold-actual)
            wrong += "A" in actual-gold
            false_named += not gold and bool(actual)
        work = arm["perItemWORK"]*len(items)
        times = sorted(fault.get(name+"Latency_ms", {}).get(row["id"], arm["perItem_ms"]) for row in items)
        index = Fraction(95*(len(times)-1), 100)
        lo = int(index)
        p95 = times[lo] + (index-lo)*(times[lo+1]-times[lo])
        result = "BASELINE_ONLY"
        if name != g["baseline"]:
            baseline = scores[g["baseline"]]
            qualifies = (sum(hits) >= limit["minExact"] and sum(hits)-baseline["exact"] >= limit["minGain"]
                         and all(Fraction(h, n) >= Fraction(*limit["minClassRecall"])
                                 and Fraction(h-b, n) >= Fraction(*limit["minRecallDelta"])
                                 for h, b, n in zip(hits, baseline["classHits"], totals))
                         and wrong <= limit["maxWrongA"] and false_named <= limit["maxNamedOnU"]
                         and work <= limit["maxWORK"] and p95 <= limit["maxP95_ms"])
            result = "SIM_PASS" if qualifies else "REJECT"
        scores[name] = dict(answers=pred, exact=sum(hits), classHits=hits, tp=tp, fp=fp, fn=fn,
                            wrongA=wrong, namedOnU=false_named, WORK=work,
                            p95_ms=int(p95) if p95.denominator == 1 else [p95.numerator, p95.denominator],
                            result=result)
    return {"status": scores[g["candidate"]]["result"], "scores": scores}


def gp1(case):
    g = contract("release")["GP1"]
    check(g["scope"]["evidenceKind"] == "SIMULATED" and g["use"] == "analysis", "isolation")
    faults, expected = g.pop("faults"), g.pop("expected")
    clean = evaluate(g, {})
    equal(clean["scores"], expected, "GP1 votes + scores")
    for fault in faults + case["additional"]:
        trial = evaluate(g, {k: v for k, v in fault.items() if k not in ("expect", "reason", "p95_ms")})
        equal(trial["status"], fault["expect"], "GP1 fault")
        if "p95_ms" in fault:
            equal(trial["scores"]["AT1"]["p95_ms"], fault["p95_ms"], "p95")
    equal(evaluate(g, {}), clean, "GP1 restore")
    # Change only a causal signal. Keep all ballots fixed. H1 loses sufficient support.
    trial = deepcopy(g)
    trial["items"][0]["signals"].remove("timing")
    changed = evaluate(trial, {})
    equal(changed["scores"]["AT1"]["answers"][0], "U", "signal perturbation")
    equal(changed["scores"]["reference"], clean["scores"]["reference"], "blind isolation")
    equal(changed["status"], "REJECT", "reduced A recall")
    f = contract("evolution")
    disc, mon = f["discovery"], f["monitor"]
    fixture = contract("core")["fixture"]
    overlap = timed_values(fixture["segments"], fixture["scope"]["window"])["overlap_ms"]
    equal([disc["source"], disc["signals"], overlap],
          [g["checks"][0][k] for k in ("root", "signals", "overlap_ms")], "D04 discovery")
    for probe in g["checks"]:
        check(all(e["knowableAt"] > g["scope"]["cutoff"] for e in probe.get("excluded", [])), "cutoff")
        equal(classify(probe, g["arms"]["AT1"]["mode"], g["requires"]), probe["expected"], probe["root"])
    rows = {row[1]: dict(zip(mon["eventColumns"], row)) for row in mon["events"]}
    events, findings, cursor = set(), set(), []
    for key in mon["receive"]:
        events.add(key)
        row = rows[key]
        findings.add(tuple(row[k] for k in ["source", "step"] + mon["fingerprintColumns"]))
        cursor.append(max(rows[k]["seq"] for k in events))
    equal([cursor, len(events), len(findings), len({rows[k]["source"] for k in events})],
          [mon["expected"][k] for k in ("cursor", "events", "findings", "independent")], "dedup")
    scores = [clean["scores"][k] for k in ("AT0", "AT1", "ATbad")]
    result = dict(exact=[s["exact"] for s in scores], verdict=[s["result"] for s in scores])
    equal(result, case["expect"], "GP1")
    return result


def basis_window(values, span, version, reads):
    # Stable comparison keys retain the actual input revision and selected intervals.
    data = {}
    for name, value in values.items():
        local = name in ("clipped", "local_ms")
        data[name] = {"value": value, "span": span if local else [0, 20000],
                      "paths": sorted([version if arg == "A17" else arg, slot, path, role]
                                      for out, arg, slot, path, role in reads if out == name),
                      "scope": ["J1", "P1", "REPLAY", 20000], "coverage": "FULL",
                      "segments": values["clipped"] if local else None,
                      "revision": version if local else "J1/base"}
    if "local_ms" in data:
        data["excerpt"] = {"input": "local_ms", **data["local_ms"]}
    return data


def catalog_reads(b):
    # Re-enumerate direct slots from registration, independently of run17's actual read table.
    paths = []
    for step in b["catalog"]:
        name = step["feature"]["code"]
        for ref in step["bindings"]:
            binding = b["bindings"][ref]
            slot = binding["slot"]
            if slot == "raw":
                paths.extend([[r+".active", r, "raw", "/fields/0/value/data", "DATA"] for r in ("R1", "R2")])
            else:
                arg = {"left": "R1.active", "right": "R2.active", "window": "A17",
                       "segments": "clipped" if name == "local_ms" else "parallel"}[slot]
                paths.append([name, arg, slot, "/params/0/value/data" if slot == "window" else "/value",
                              "PARAMETER" if slot == "window" else "DATA"])
    return paths


def window_full(raw, span, version, registered):
    return basis_window(all_ticks(raw, span), span, version, registered)


def window_patch(old, span, version, reads):
    clipped = intersect(old["parallel"]["value"], [span])
    return basis_window({"clipped": clipped, "local_ms": length(clipped)}, span, version, reads)


def query_rows(q, index, extents, records, full):
    query = q["search"]["query"]
    start, stop = query["time"]["args"][0]["constant"]["data"]
    check(q["authorized"] and q["received"] and q["legalOption"], "response opportunity")
    covered = (sorted(e["shard"] for e in extents) == sorted(query["shards"])
               and all(e["coverage"] == "FULL" and e["proof"] for e in extents))
    if full:
        valid = [k for k, e in records if e["qualifies"] and e["at"] in range(start, stop)
                 and e["member"] in query["members"] and e["knowableAt"] <= q["cutoff"]]
    else:
        valid = []
        for k, e in records:
            if e["at"] < start or e["at"] >= stop or q["cutoff"] < e["knowableAt"]:
                continue
            if e["member"] in query["members"] and e["qualifies"]:
                valid.append(k)
    common = dict(index=index, extents=extents, query=query, matches=valid,
                  observer=q["observer"], cutoff=q["cutoff"], coverage=bool(covered))
    return {"response-search": dict(common, value=valid, input="responses"),
            "no-response": dict(common, value=False if valid else (True if covered else "UNKNOWN"),
                                input="response-search", role="QUERY", path="/matches"),
            "excerpt": dict(common, input="no-response")}


def analysis_full(inputs, rule, required, grant, water, eligible):
    """All opportunities from the approved inventory. No impact index or memoized result."""
    check(rule == "AT1", "expected AT1 scope")
    rows, counts = {}, dict.fromkeys("AERU", 0)
    for item in inputs:
        key = item["id"]
        labels = ""
        evidence = []
        for code in "AER":
            complete = True
            for signal in required[code]:
                if signal in item["signals"]:
                    evidence.append(key+"/"+signal)
                else:
                    complete = False
            if complete:
                labels += code
        labels = labels or "U"
        counts[labels] = counts.get(labels, 0)+1
        check(key not in rows and item["overlap_ms"] > 0, "full enumeration")
        rows[key] = {"value": labels, "overlap": item["overlap_ms"], "eligible": deepcopy(eligible),
                     "paths": [key+"/overlap_ms", key+"/inventory"] + sorted(evidence),
                     "rule": rule, "grant": grant, "water": water,
                     "denominator": 1, "input": "rule", "intent": "UNKNOWN"}
    rows["summary"] = {"inputs": sorted(rows), "counts": [counts[k] for k in "AERU"],
                       "opportunities": len(inputs), "grant": grant, "water": water, "rule": rule}
    return rows


def analysis_rows(inputs, rule, required, grant, water, eligible):
    rows = {}
    for item in inputs:
        k, duration, signals = item["id"], item["overlap_ms"], item["signals"]
        check(k not in rows and duration >= eligible["minOverlap_ms"], "opportunity")
        paths = [k+"/overlap_ms"]
        if rule == "AT1":
            value = classify(item, "allRequiredPerCode", required)
            paths.extend([k+"/inventory"] + [k+"/"+s for s in sorted(signals)])
        else:
            check(rule == "AT0", "unregistered")
            value = "A"
        rows[k] = dict(value=value, overlap=duration, paths=paths, rule=rule, grant=grant, water=water,
                       eligible=eligible.copy(), intent="UNKNOWN", denominator=1, input="rule")
    summary = Counter(row["value"] for row in rows.values())
    rows["summary"] = dict(opportunities=len(rows), counts=[summary[k] for k in "AERU"],
                           inputs=sorted(rows), grant=grant, water=water, rule=rule)
    return rows


def rebuild_material(name, cfg, mutation):
    """Build both targets from approved inputs. Only patch computation may use old values."""
    if name == "window":
        b, fixture = contract("features"), contract("core")["fixture"]
        raw = fixture["segments"]
        versions = {r["manifest"]: r["targetWindow"] for r in fixture["runs"]}
        paths = [[r[k] for k in ("consumer","input","slot","path","role")]
                 for r in b["reads"] if r["role"] in cfg["directRoles"]]
        registered = catalog_reads(b)
        equal(sorted(paths), sorted(registered), "forward slots")
        equal([len(paths), sum(r["role"] == "REUSE" for r in b["reads"])], [12, 3], "direct/reuse")
        frm, to = cfg["from"], cfg["to"]
        old = basis_window(timed_values(raw, versions[frm]), versions[frm], frm, paths)
        patch = window_patch(old, versions[to], to, paths)
        target = window_full(raw, versions[to], to, registered)
    elif name == "empty":
        q = contract("features")["queries"]
        extents = q["search"]["extents"]
        check(not q["search"]["matches"] and q["search"]["indexRev"] == cfg["fromIndex"], "old query")
        old = query_rows(q, cfg["fromIndex"], extents, [], False)
        pages = [dict(row, water=cfg["toWater"], proof=[f"new-{row['shard']}"]) for row in extents]
        row = {k: v for k, v in q["mutations"][mutation].items() if k != "recheckHit"}
        records = [("r"+str(mutation+1), row)]
        patch = query_rows(q, cfg["toIndex"], pages, records, False)
        target = query_rows(q, cfg["toIndex"], pages, records, True)
    else:
        g = contract("release")["GP1"]
        args = (g["requires"], cfg["grant"], cfg["water"], g["eligibility"])
        old = analysis_rows(item_inputs(g), cfg["from"], *args)
        patch = analysis_rows(item_inputs(g), cfg["to"], *args)
        target = analysis_full(item_inputs(g), cfg["to"], *args)
        per_arm = len(g["items"])*g["arms"][cfg["to"]]["perItemWORK"]
        equal([per_arm, per_arm, 2*per_arm],
              [cfg["budgetsWORK"][k] for k in ("incremental", "full", "total")], "two budgets")
        check(cfg["batches"]["incremental"] != cfg["batches"]["full"], "isolated batches")
    return old, patch, target


def boundary(name, rows):
    # Independent boundary from the result inventory, not the declared fanout.
    if name == "window":
        return {("targetWindow", "clipped"), ("clipped", "local_ms"), ("local_ms", "excerpt")}
    if name == "empty":
        return {(r["input"], k) for k, r in rows.items()}
    return {edge for k in rows if k != "summary" for edge in [("rule", k), (k, "summary")]}


def reconcile(name, cfg, fault):
    if "grantRevoked" in fault and fault["grantRevoked"] == cfg.get("grant"):
        return "RESTRICTED", {"visible": False}
    old, patch, target = rebuild_material(name, cfg, fault.get("mutation", 0))
    forward = set()
    for pair in cfg["fanout"]:
        if pair == fault.get("dropInvalidation"):
            continue
        nodes = [k for k in old if k != "summary"] if "why[*]" in pair else [None]
        for k in nodes:
            forward.add(tuple(k if x == "why[*]" else x for x in pair))
    inverse = {(b, a) for a, b in forward}
    changed, todo = set(), cfg["roots"].copy()
    while todo:
        seed = todo.pop()
        for child, parent in inverse:
            if parent == seed and child not in changed:
                changed.add(child)
                todo.append(child)
    for k in ("skip", "reuseOld"):
        if k in fault:
            changed.discard(fault[k])
    inc = deepcopy(old)
    for key in changed:
        inc[key] = deepcopy(patch[key])
    if "wrongGrant" in fault:
        inc["H1"]["grant"] = fault["wrongGrant"]
    if fault.get("staleEligibility"):
        inc["H1"]["eligible"]["authorized"] = False
    # A post-compute index write can fail even when every value is current.
    if "dropReverse" in fault:
        inverse.remove(tuple(reversed(fault["dropReverse"])))
    expected_keys = {k for k in old.keys() | target.keys() if old.get(k) != target.get(k)}
    diff = sorted(k for k in inc.keys() | target.keys() if inc.get(k) != target.get(k))
    required = boundary(name, target)
    edges_bad = forward != required or {(b, a) for a, b in inverse} != required
    wrong_target = name == "analysis" and fault.get("replaceTarget", cfg["results"]["incremental"]) != cfg["results"]["incremental"]
    failed = bool(diff or edges_bad or expected_keys != changed or wrong_target)
    audit = dict(changed=sorted(changed), diff=diff, missingEdges=len(required-{(b,a) for a,b in inverse}),
                 same=[k for k in sorted(changed) if "value" in old[k] and old[k]["value"] == inc[k]["value"]],
                 old=old, incremental=inc, full=target)
    return "BLOCK" if failed else "MATCH", audit


def rebuild(case):
    release = contract("release")
    cfg = release["rebuild"]
    # No answer keys or fault labels cross this boundary.
    plans = {name: {k: v for k, v in cfg[name].items() if k not in ("expected", "control")}
             for name in case["legs"]}
    def run(name, fault):
        status, audit = reconcile(name, plans[name], fault)
        equal(status, "MATCH", name)
        return audit
    window, empty, analysis = [run(name, {}) for name in case["legs"]]
    w = cfg["window"]["expected"]
    equal(window["changed"], sorted(w["replace"]), "window keys")
    equal(sorted(set(window["old"])-set(window["changed"])), sorted(w["reuse"]), "window retained")
    equal([window["full"]["local_ms"][k] for k in ("span", "segments", "value")],
          [w["span"], w["segments"], w["local_ms"]], "new basis")
    check("local_ms" in window["same"], "same amount")
    all_empty = [empty] + [run("empty", {"mutation": i}) for i in (1, 2)]
    for name, field, key in (("response-search", "value", "afterByMutation"),
                              ("no-response", "value", "noResponseByMutation")):
        equal([a["full"][name][field] for a in all_empty], cfg["empty"]["expected"][key], key)
    q = contract("features")["queries"]
    pages = deepcopy(q["search"]["extents"])
    pages[1].update(coverage="UNVERIFIED", proof=[])
    for rows, answer in (([], "UNKNOWN"), ([("r1", q["mutations"][0])], False)):
        equal(query_rows(q, "i2", pages, rows, True)["no-response"]["value"], answer, "page gap")
    expected = cfg["analysis"]["expected"]
    equal(analysis["same"], expected["sameLabelNewBasis"], "same new evidence")
    equal(analysis["full"]["summary"]["counts"], expected["classCounts"], "summary")
    equal(analysis["changed"], sorted(expected["changed"]+["summary"]), "rule closure")
    for fault in cfg["faults"] + case["faults"]:
        name = fault["case"]
        status, audit = reconcile(name, plans[name], {k: v for k, v in fault.items()
                                                     if k not in ("expect", "difference", "missingEdges", "fullOnlyMatch")})
        equal(status, fault["expect"], str(fault))
        if "wrongGrant" in fault or "staleEligibility" in fault:
            equal(audit["diff"], ["H1"], "eligibility only")
        if "missingEdges" in fault:
            equal(audit["missingEdges"], fault["missingEdges"], "reverse")
            equal(audit["diff"], [], "index-only fault must preserve all values")
        if "reuseOld" in fault or "skip" in fault:
            check(fault.get("reuseOld", fault.get("skip")) in audit["diff"], "failed to detect stale basis")
        if "fullOnlyMatch" in fault:
            equal(audit["full"]["response-search"]["value"], [fault["fullOnlyMatch"]], "lost hit")
            equal(audit["incremental"]["response-search"]["value"], [], "stale empty")
        if status == "RESTRICTED":
            equal(audit, {"visible": False}, "restricted")
        run(name, {"mutation": fault.get("mutation", 0)})
    switch = release["release"]
    current = switch["history"][-1][0]
    events = {r[0]: r for r in switch["history"]}
    for attempt in switch["attempts"]:
        event = attempt["event"]
        seq, prior, rollback, action, manifest, report, outcome = event
        check(seq > max(events) and prior == current, "monotone release sequence")
        if rollback is not None:
            equal(events[rollback][4:7], [manifest, report, "ON"], "rollback target")
        if manifest == cfg["analysis"]["to"]:
            equal(report, cfg["analysis"]["results"]["incremental"], "authorized report")
        if "failGate" in attempt:
            check(attempt["failGate"] in switch["gates"] and outcome == "FAILED", "failed release")
        else:
            check(outcome == "ON", "activation")
            current = seq
        events[seq] = event
        equal(current, attempt["current"], "atomic pointer")
    for alt in switch["alternatives"]:
        if alt.get("proposedPrior", alt["from"]) != alt["from"]:
            decision = "REVISION_CONFLICT"
        elif alt.get("cause") == "currentGrantRevoked":
            decision = "RESTRICTED"
        elif ("rollback_to" in alt and (events[alt["rollback_to"]][-1] == "HISTORICAL_ERROR"
               or alt["cause"] in ("targetEvidenceRevoked", "targetFactsCorrected"))):
            decision = "BLOCK"
        else:
            decision = "ALLOW"
        equal(decision, alt["expect"], "rollback gate")
    delivery = switch["delivery"]
    equal([k for k, s in zip(delivery["receivers"], delivery["first"]) if s != "ACK"],
          delivery["retry"], "retry unacknowledged")
    result = dict(changed=[len(a["changed"]) for a in (window, empty, analysis)],
                  sameLabelNewBasis=analysis["same"], eligibleTarget=cfg["analysis"]["results"]["incremental"])
    equal(result, case["expect"], "rebuild")
    return result


def main():
    cases = load("examples/vectors.json")
    handlers = {"H06": d04, "H07": m1, "H08": gp1, "H09": rebuild}
    available = [f"H{i:02}" for i in range(1, 10)]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases", nargs="*", help="H01 ... H09, default all")
    requested = parser.parse_args().cases or available
    for name in requested:
        if name not in available:
            parser.error("unrecognized case "+name)
        result = handlers[name](cases[name]) if name in handlers else simple(name, cases[name])
        print("PASS", name, result)
    print(f"{len(requested)} passed, offline projections only")


if __name__ == "__main__":
    main()
