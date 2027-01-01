"""017 r1 T014. Offline contract exercises. No service calls or persistent data."""
import json
import sqlite3
from copy import deepcopy
from datetime import datetime, timedelta
from decimal import Decimal
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def same(actual, expected, where):
    check(actual == expected, (where, actual, expected))


def unique(items):
    check(len(items) == len(dict(items)), "duplicate JSON key")
    return dict(items)


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf8"), object_pairs_hook=unique)


def utc(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def digest(s):
    return sha256(s.encode("utf8")).hexdigest()


def canonical(x):
    # Our fixtures contain only plain keys, strings, integers, booleans and arrays/objects.
    return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def ref(x):
    return f"{x['kind']}/{x['id']}@{x['revision']}"


J = read("examples/journeys.json")
C, N, A, D, E, F, G = (read("contracts/" + f + ".json") for f in
                       ("core", "navigation", "api", "access", "jobs", "models", "recovery"))
BASE = C["fixture"]
S = BASE["space_id"]
DDL = (ROOT / "contracts/schema.sql").read_text(encoding="utf8")
LEARN = read("../012-ar-decision-review/contracts/training.json")
OLD = "../016-analysis-evolution/contracts/"


class Store:
    """Thin fixture writer. Only the tables used for these integration checks."""
    def __init__(self):
        self.db = sqlite3.connect(":memory:")
        self.db.executescript(DDL)
        self.sql = self.db.execute
        self.sql("INSERT INTO workspace(space_id) VALUES(?)", (S,))
        self.ids = {}
        self.bytes = {}

    def put(self, key, payload=None, inputs=()):
        name, version = key.split("@")
        kind, obj = name.split("/")
        rid, version = len(self.ids) + 1, int(version)
        check(key not in self.ids, key)
        previous = None
        if version == 1:
            self.sql("INSERT INTO entity VALUES(?,?,?,?,?)", (S, kind, obj, name, "fixture"))
        else:
            previous = self.ids[name + "@" + str(version-1)]
        data = payload if isinstance(payload, str) else canonical(payload if payload is not None else key)
        self.sql("INSERT INTO body_store VALUES(?,?,?,?,?,?,NULL)",
                 (S, key, "exercise", key, len(data.encode()), digest(data)))
        self.sql("INSERT INTO revision VALUES(?,?,?,?,?,?,?,1)", (S, rid, kind, obj, version, previous, key))
        for i, dep in enumerate(inputs):
            self.sql("INSERT INTO edge VALUES(?,?,?,?,?)", (S, rid, str(i), "read", self.ids[dep]))
        self.ids[key], self.bytes[key] = rid, data
        return rid

    def finish(self):
        self.db.commit()
        same(self.sql("PRAGMA foreign_key_check").fetchall(), [], "FK")
        same(self.sql("PRAGMA integrity_check").fetchone(), ("ok",), "SQLite")
        self.db.close()


class Stop(Exception):
    """A business refusal in the synthetic adapters, never a public error body."""


def require(ok, why):
    if not ok:
        raise Stop(why)


def in_prefix(obs, at):
    for time, order in (("at_ms", "order"), ("knowable_ms", "knowable_order"),
                        ("delivered_ms", "delivered_order")):
        if obs.get(time) is None or obs[time] > at[0]:
            return False
        if obs[time] == at[0] and (obs.get(order) is None or obs[order] > at[1]):
            return False
    return True


def intake(q, db):
    m, a, p = q["material"], q["analysis"], q["presentation"]
    scope, obj = BASE["scope"], BASE["instance"]
    require(m["allowed"] and m["space"] == S and m["grant"]=="N37/prod@1" and m["generation"] == 1,
            "restricted")
    require({"observations", "review", "locate"} <= set(m["capabilities"]), "unsupported")
    raw = "".join(m["blocks"])
    require(digest(raw) == scope["source_sha256"] and raw == BASE["source_utf8_no_newline"], "integrity")
    keys = "match_ref source_ref manifest_ref fact_ref track_ref build_ref ruleset observer_ref".split()
    require(m["scope"] == [ref(scope[k]) for k in keys] and scope["source_kind"] == m["kind"], "wrong_scope")
    game, src, manifest, fact, track, build, rules, seat = m["scope"]
    match_id = db.put(game)
    db.put(src, raw)
    db.put(track, inputs=[src])
    for key in (build, rules, seat, ref(obj["type_ref"])):
        db.put(key)
    mid = db.put(manifest, inputs=[src, track, build, rules])
    fid = db.put(fact, inputs=[manifest])
    db.sql("INSERT INTO fact_scope VALUES(?,?,?,?)", (S, fid, match_id, mid))
    oid = db.put(ref(obj["ref"]), inputs=[fact])
    k = obj["key"]
    db.sql("INSERT INTO object_map VALUES(?,?,?,?,?)",
           (S, k["match_id"], k["object_no"], k["generation"], oid))
    row = db.sql("SELECT first_rid FROM object_map WHERE space_id=? AND match_id=? AND object_no=? AND generation=?",
                 (p["space"], p["match"], p["object"], p["generation"])).fetchone()
    require(type(p["generation"]) is int and row == (oid,) and
            p["focus"] == ref(obj["ref"]) == ref(BASE["observation"]["object_ref"]), "wrong_object")
    pos = [scope["cutoff_ms"], scope["cutoff_order"]]
    require(p["observer"] == seat and p["track"] == track and p["at"] == pos, "wrong_scope")
    require(a["coverage"] == "FULL" and a["range"] == [pos, pos] and a["water"], "incomplete")
    require(a["method"]=="count-delivered/v1" and a["query"]=="no-follow-up", "unsupported")
    require(in_prefix(BASE["observation"], pos), "outside_prefix")
    db.put(a["plan"], a["method"])
    db.put(a["evidence"], BASE["observation"], [p["focus"], track])
    scan = db.put(a["read"], [a["range"], a["water"], a["further"]], [fact])
    # Synthetic operator counts distinct confirmed events; the query looks for *other* events of this group.
    delivered = len({"ev2"} | set(a["further"]))
    answer = db.put(a["output"], {"count": delivered}, [a["plan"], a["evidence"], a["read"]])
    same(a["output"], ref(BASE["result_ref"]), "N22")
    db.sql("INSERT INTO scan VALUES(?,?,?,?,?,?,?,?,?,?)",
           (S, scan, answer, fid, track, a["query"], a["water"], 1, len(a["further"]), digest(canonical(a["further"]))))
    report = db.put(a["claim"], {a["sentence"]: delivered}, [a["output"]])
    # Only a real transitive path to the pinned approved bytes passes.
    linked = db.sql("""WITH RECURSIVE upstream(rid) AS (
        SELECT ? UNION SELECT e.input_rid FROM edge e JOIN upstream u ON u.rid=e.consumer_rid WHERE e.space_id=?)
        SELECT b.body_id,b.digest FROM upstream u JOIN revision r USING(rid)
        JOIN body_store b USING(space_id,body_id) WHERE r.kind='19'""", (report, S)).fetchall()
    same(linked, [(src, digest(raw))], "69 -> N22 -> 65 -> 18 -> 21 -> 20 -> 19")
    return delivered, db.sql("SELECT hits FROM scan WHERE consumer_rid=?", (answer,)).fetchone()[0]


def navigate():
    # Replay n1..n9. Do not treat the original n7, with only sync, as an edit or navigation grant.
    replay = N["fixture"]["server_only"]["replay"]
    same([N["fixture"]["source"],N["fixture"]["workspace"],replay["scope"],replay["selection"]],
         ["core.json#/fixture", S, "core.json#/fixture/scope", "core.json#/fixture/instance"],"nav pins")
    same([replay["timebase"],replay["event"],replay["focus"],replay["panel"]],
         ["game-ms-1","ev2","openDecision","events"],"replay pins")
    ex = N["exchanges"]
    for i, e in enumerate(ex):
        r, out = e["request"], e["response"]
        same(r["request_id"], "n" + str(i+1), e["id"])
        for name in ("tab_id", "epoch", "request_id"):
            same(out[name], r[name], e["id"])
        if "query" in r:
            check(r["query"] in ex[i-1]["response"]["actions"], e["id"])
            for name in ("view_key", "scope_generation", "release_generation"):
                same(r[name], ex[i-1]["response"][name], e["id"])
    for i in (1, 4):
        options, prepare, opened = ex[i:i+3]
        option = options["response"]["data"]["options"][0]
        request = prepare["request"]["input"]
        for key in ("origin_key", "target_key", "purpose", "to"):
            same(request[key], option[key], "option binding")
        same(opened["request"]["handoff_key"], prepare["response"]["data"]["handoff_key"], "one hop")
        same(opened["response"]["data"]["anchor"]["focus_ref"], option["focus_ref"], "focus")
    same(ex[6]["response"]["actions"], ["sync"], "original d1")
    anchors = [ex[i]["response"]["data"]["anchor"] for i in (3, 6, 7, 8)]
    same([ex[7]["request"]["return_key"], ex[8]["request"]["return_key"]],
         [anchors[1]["return_key"], anchors[2]["return_key"]], "return")
    check(anchors[0]["return_key"] != anchors[2]["return_key"], "rotate return key")
    same(anchors[3]["position"]["row_offset_px"], 48, "match position")
    return [ref(x["focus_ref"]) for x in (anchors[3], anchors[0], anchors[1])]


def training(t, db, access, plan):
    require(t["approved"] and t["sourcePlan"] == plan and t["audience"] == "personal"
            and t["fields"] == access["lessonInput"] == ["problem","test","ref"], "transfer")
    require(t["authorized"] and t["question"] in access["answer"] and t["learner"] == access["person"], "restricted")
    # A different revision of the same game does not make an unseen game.
    require(t["game"].split("@")[0] != "14/"+BASE["scope"]["match_id"] and
            t["root"] not in ("alpha", "beta"), "not_independent")
    require([t["question"],t["game"],t["root"],t["observer"],t["prefix"],t["cutoff"]]==
            ["71/ex2@1","14/g2@1","gamma","17/seat2@1","N17/d2@1",[6000,1]],"wrong_scope")
    require(t["root"] not in t["priorExposure"], "exposed")
    require(t["prompt"] == t["offer"] == "verify-facility", "wrong_prompt")
    exposure = {(t["learner"], t["root"])}
    require(t["rendered"], "not_presented")
    require(all(type(t[n]) is int for n in ("open","submit","due")) and
            t["open"] <= t["submit"] < t["due"], "deadline")
    require(t["options"]==["check","defer"] and t["choice"] in t["options"] and
            t["choice"] in LEARN["types"]["Choice"].split("|"), "invalid_choice")
    confidence = t.get("confidencePct")
    require(type(confidence) is int and 0 <= confidence <= 100, "confidence")
    fields = {k for k,v in LEARN["records"]["response"].items() if not v.endswith("?")} - {"choice"}
    require(set(t["response"]) == fields and t["response"]["signals"]==t["signals"]==["sig2"] and
            all(isinstance(t["response"][f],str) and t["response"][f].strip() for f in fields-{"signals"}), "response")
    same([LEARN["schema"], LEARN["revision"]], ["012-r3/16G/1", 2], "training edition")
    db.put(t["game"])
    db.put(t["prefix"], [t["observer"], t["cutoff"]], [t["game"]])
    db.put(t["question"], t["prompt"], [t["prefix"]])
    stamp = lambda ms: (utc(BASE["as_of"]) + timedelta(milliseconds=ms)).isoformat(timespec="milliseconds")
    submit = dict(space=S, principal=access["reader"], learner=t["learner"], action="submit", attempt_key="attempt2",
                  round=t["round"], exercise=t["question"], freeze=t["prefix"], opens=stamp(t["open"]),
                  due=stamp(t["due"]), expected=1, response=dict(t["response"], choice=t["choice"]),
                  confidencePct=t["confidencePct"], operationKey=t["operation"])
    same(submit["response"]["signals"], t["signals"], "new game signals")
    binding = LEARN["binding"]
    locks, receipts = {}, {}

    def lock(body):
        key, op = (tuple(body[f] for f in binding[name]) for name in ("attemptUnique", "operationUnique"))
        text = canonical({k:body[k] for k in binding["digest"]})
        if op in receipts:
            return "same" if receipts[op] == text else "conflict"
        if key in locks:
            return "locked"
        payload = dict(body)
        payload["confidence"] = str(Decimal(payload.pop("confidencePct"))/100)
        locks[key] = db.put("N30/reply2@1", payload, [t["question"]])
        receipts[op] = text
        return "accepted"

    same([lock(submit), lock(submit), lock(dict(submit, confidencePct=(confidence+1)%101)),
          lock(dict(submit, operationKey=submit["operationKey"]+"-other"))],
         ["accepted", "same", "conflict", "locked"], "N30 uniqueness")
    gate = dict(confirmed=t["confirmed"], revealAllowed=t["canReveal"], contentAllowed=t["authorized"],
                exposureRecorded=(t["learner"], t["root"]) in exposure)
    require(all(gate[g] for g in binding["reviewRequires"]), "locked_no_review")
    return len(locks)


def journey(q):
    db = Store()
    try:
        count, extra = intake(q, db)
        p, k, w, b, t = [q[field] for field in ("presentation","knowledge","wiki","war","training")]
        server = N["fixture"]["server_only"]
        replay = server["replay"]
        require(all(cam["frame"] == p["frame"] for cam in replay["cameras"]) and
                [replay["at_ms"], replay["prefix"]] == p["at"] == [server["decision"]["cutoff_ms"],
                server["decision"]["cutoff_order"]], "wrong_scope")
        same([[cam["xy"],cam["zoom"]] for cam in replay["cameras"]], [[[18,23],2],[[44,31],1]], "two cameras")
        same([replay["active"], replay["paused"], replay["muted"]], ["B", True, True], "replay")
        route = q["readOnlyRoute"]
        same([row[0] for row in route], ["match","replay","decision","graph","wiki","war","training"], "route")
        same([row[1] for row in route], navigate()+[k["ref"],w["ref"],b["plan"],t["question"]], "owners")
        require(k["decision"] == p["decision"] == ref(server["decision"]["focus"]) and not server["decision"]["revealed"], "wrong_scope")
        roots = {root for _,root in k["supports"]+k["counters"]} - set(k["withdrawn"])
        require(k["approved"] and k["use"] == "review" and set(k["requiredRoots"]) <= roots
                and q["material"]["root"] in {root for _,root in k["supports"]}
                and any(root in roots and root != q["material"]["root"] for _,root in k["counters"]), "recheck")
        require([w["ref"],w["build"],w["rules"]] == [ref(BASE["instance"]["type_ref"]),
                ref(BASE["scope"]["build_ref"]), ref(BASE["scope"]["ruleset"])], "missing_edition")
        # Separate authorizations for the extended stack. Tickets rotate on every pop.
        access, frames = q["access"], []
        require(access["reader"] == N["fixture"]["reader"] and access["reviewOnly"], "restricted")
        for i,(page,focus,purpose,control) in enumerate(route):
            check(page in N["types"]["Page"] and purpose == ("preparation" if i == 5 else "training" if i == 6 else "review"), page)
            require(focus in access["read"] and purpose in access["additionalScopes"], "restricted")
            state = deepcopy(replay) if i == 1 else dict(focus=control)
            frames.append([page, focus, state, "back"+str(i)])
        # This preview has its own exposure. Fork before the preview for the alternate first attempt.
        preview = deepcopy(t)
        preview["priorExposure"].append(t["root"])
        try:
            training(preview, db, access, b["plan"])
        except Stop as err:
            if str(err) != "exposed":
                raise
        else:
            raise AssertionError("preview recycled into blind attempt")
        require(b["input"]==[w["build"],w["rules"],w["ref"]], "wrong_edition")
        require(b["derive"] and b["plan"] in access["derive"], "restricted")
        require(b["write"] == "branch" and not b["publishAsMatch"], "not_history")
        owner,unit,amount = b["resource"]
        balances = []
        require([b["format"],b["state"],b["seat"],b["parent"]]==["drill-1","state1@1","A1","N34/base@1"]
                and type(amount) is int and [branch for branch,_ in b["arms"]]==["74/a@1","74/b@1"], "resource")
        for branch,cost in b["arms"]:
            require(owner == b["seat"] and unit == "wood" and type(cost) is int and 0 <= cost <= amount, "resource")
            balances.append(amount-cost)
        answers = training(t, db, access, b["plan"])
        used, restored = set(), []
        while len(frames)>1:
            _, _, _, ticket = frames.pop()
            check(ticket not in used, "old return ticket")
            used.add(ticket)
            parent = frames[-1]
            parent[3] += "-new"
            restored.append(parent[0])
            if parent[0] == "replay":
                same(parent[2], replay, "camera, track, focus, playback")
        same(restored, ["war","wiki","graph","decision","replay","match"], "return path")
        real = db.sql("SELECT count(*) FROM entity WHERE kind='42'").fetchone()[0]
        return dict(delivered=count,extraHits=extra,distinctRoots=len(roots),branchBalances=balances,answers=answers,newRealCases=real)
    finally:
        db.finish()


def j1(q):
    actual = journey(q)
    same(actual, q["expected"], "J1")
    for path, bad, why in q["mutations"]:
        alt = deepcopy(q)
        section, key = path.split(".")
        # JSON numbers and booleans are different types even when Python compares 0 == False.
        check(key in alt[section] and canonical(alt[section][key]) != canonical(bad), path)
        alt[section][key] = bad
        try:
            journey(alt)
        except Stop as e:
            same(str(e), why, path)
        else:
            raise AssertionError("accepted " + path)
    for key in ("at_ms","order","knowable_ms","knowable_order","delivered_ms","delivered_order"):
        obs = deepcopy(BASE["observation"])
        obs[key] += 1
        check(not in_prefix(obs,[9000,2]), key)
        obs[key] = None
        check(not in_prefix(obs,[9000,2]), "missing "+key)
    for pct in (0,1,79,100):
        alt = deepcopy(q)
        alt["training"].update(confidencePct=pct,choice="defer")
        same(journey(alt),actual,"legal alternate response")
    same(journey(q), actual, "J1 clean restart")
    return dict(actual, rejected=len(q["mutations"])+12)


def j2(q):
    cases = {c["id"]: c for c in A["cases"]}
    legacy = read("../007-professional-workbench/contracts/api.json")["common"]
    fields = A["v1"]["commands"]["digest_fields"]
    same(fields, legacy["hash_fields"], "007 command")
    claim = BASE["pre_revoke_claim"]
    req = claim["request"]
    same(cases["C1"]["request"], req, "C1")
    same(digest(canonical({k:req[k] for k in fields})), req["payload_hash"], "v1 canonical body")
    effects, receipts = [], {}
    reader = BASE["readers"][0]
    block = D["fixture"]["block"]
    same(block["target"], cases["C5"]["request"]["target"], "revoke_access")
    same(block["disposition_ref"], cases["C5"]["response"]["data"]["ref"], "ER07")
    same(BASE["revoke"], dict(at=block["blocked_at"],pin=dict(grant_ref=block["target"],generation=block["generation"])), "revoke")
    for name in ("C1", "C3", "C2", "C4"):
        c = cases[name]
        r = c["request"]
        key = (S, reader["account_id"], r["action"], r["operation_key"])
        if name == "C4" and reader["chain"][0] == BASE["revoke"]["pin"]:
            same(c["http"], 404, "revoked receipt")
            same(c["response"],dict(tab_id=r["tab_id"],epoch=r["epoch"],request_id=r["request_id"],
                                     status="unavailable",reason="unavailable",remedy="exit"), "404 safe")
            continue
        replay = key in receipts
        if not replay:
            same(c["path"].split("/")[-1], "commands", "first command")
            effects.append(r["expected_revision"]+1)
            receipts[key] = (r["payload_hash"], claim["receipt"])
        original, data = receipts[key]
        same(r["payload_hash"], original, "same intent")
        if replay and c["path"].endswith("/commands"):
            data = dict(data, receipt_only=True)
        same(c["response"]["data"], data, name)
    same(effects, [claim["receipt"]["ref"]["revision"]], "one write")
    unknown, fenced = (cases[k]["response"]["data"] for k in ("C6","C7"))
    same(unknown, {"state":"unconfirmed"}, "don't retry")
    same(fenced, {"state":"not_accepted","next_dispatch_generation":2}, "fence first")
    same(cases["C8"]["response"]["status"], "blocked", "stale dispatch")
    needs = D["lineage"]["needs"]
    visible = {}
    for case in D["lineage"]["checks"]:
        denied = set(case["blocked"])
        while True:
            after = denied | {node for node, parents in needs.items() if denied.intersection(parents)}
            if denied == after:
                break
            denied = after
        same(denied, set(case["affected"]), "controlled copies")
        visible[case["blocked"][0]] = sorted({"view1","view2"}-denied)
        check("paid" not in denied and "offline" not in needs, "minimal ledger and offline")
    same(visible["gr1"], ["view2"], "u2 remains")
    same(visible["source"], [], "deny both")
    offline = q["offline"]
    # Separate hypothetical playback rights. This checks reconstructable source bytes only.
    check(not offline["producerOnline"] and offline["permit"] == "separate", "offline")
    reads = [u for u in offline["copies"] if digest("".join(J["J1"]["material"]["blocks"])) == BASE["scope"]["source_sha256"]]
    same(reads, offline["customaryReads"], "independent reads")
    same(["external_unknown" if "view"+u[-1] not in visible["gr1"] else "separately_licensed" for u in reads],
         offline["afterBlock"], "no remote erasure claim")
    wire = A["control"]["example"]
    same(wire["server"][0]["body"]["scope_generation"], wire["client"][0]["body"]["view"]["scope_generation"], "clear")
    same(wire["server"][1]["body"]["status"], "deny", "post revoke")
    for actions, count, remains in q["control"]:
        closed = ready = shown = False
        displays = 0
        for action in actions:
            if action in ("disconnect", "clear"):
                closed, ready, shown = True, False, False
            elif action in ("allow","deny"):
                ready = action == "allow" and not closed
            elif action == "display" and ready:
                ready, shown = False, True
                displays += 1
        same((displays, shown), (count, remains), actions)
    return dict(writes=len(effects), after_gr1=visible["gr1"], after_source=visible["source"], offline="external_unknown")


def j3(q):
    e, f, g = E["M1"], F["M1"], G["money"]
    k, s, work = f["key"], e["selected_output"], e["work"]
    for key in "space_id branch admission_no item port request_token provider account_key billing_domain send_key remote_id".split():
        same(k[key], e[key], key)
    same([k["plan"],k["task"],k["grant"]], [ref(e["plan_ref"]),ref(e["task_ref"]),"N37/grantM@1"],"M1 independent")
    same([work["run_ref"]["space_id"],ref(work["run_ref"]["ref"]),work["shard"],work["step"],s["item"],s["port"]], q["claim"], "E key")
    same([k[n] for n in ("space_id","run","shard","step","item","port")], q["claim"], "F key")
    same(work["step"],canonical(["M1","SM","classify",1,0]),"step")
    same([g["run"],g["send_key"],g["cap"]], [work["run_ref"]["ref"]["id"],k["send_key"],e["cap"]], "restore work")
    raw = read(OLD+"executors.json")["M1"]
    for part in ("request","response"):
        same("sha256:c1:"+digest(canonical(raw[part])), f["package"][part+"Digest"], part)
    same([x["items"][0]["id"] for x in (raw["request"],raw["response"])], [k["item"]]*2, "item")
    same(f["package"]["intent"], raw["expected"]["actualIntent"], "intent remains unknown")
    a, b = e["attempts"]
    same([a["send_keys"],b["send_keys"],b["verify_of"]], [[k["send_key"]],[],a["id"]], "verify only")
    same([s["producer"],s["verifier"]], [a["id"],b["id"]], "provenance")
    same([k["producer"],k["verifier"]], ["N24/"+x["id"]+"@"+str(x["revision"]) for x in (a,b)], "attempts")
    same([a["until_ms"],b["from_ms"]], [g["takeover_s"]*1000]*2, "lease boundary")
    same(utc(s["selected_at"])-utc(e["base_utc"]), timedelta(seconds=g["select_s"]), "selection")
    bill = f["finalBill"]
    ev, meter = bill["evidence"], f["meter"]
    same([bill["provider"],bill["account_key"],ev["send_key"],ev["remote_id"]], [k[n] for n in ("provider","account_key","send_key","remote_id")], "bill binding")
    same(f["fact"], [k["billing_domain"],bill["provider"],bill["account_key"],ev["remote_id"],ev["charge_item"],ev["period"]], "billing fact")
    obs, price = meter["observed"], meter["price"]
    cache = obs["cacheRead"]
    amount = (obs["totalInput"]-cache)*price["I"] + cache*price["C"] + obs["totalOutput"]*price["O"] + obs["extra"]
    upper = sum(meter["bounds"][n]*price[n] for n in "ICO") + meter["bounds"]["extra"]
    same([amount,upper], [Decimal(ev["amount"]),g["initial_upper"]], "MU")
    same([f["start"],meter["cap"],meter["unit"],ev["currency"],ev["rate"],ev["final"]],
         [e["base_utc"],e["cap"],e["unit"],e["unit"],k["rate"],True], "time/rate")
    cap, held, net, disputed, known = e["cap"], upper, 0, False, False
    bills = {t:(line,amt) for t,line,amt in q["billing"]}
    seen = set()
    observations = {}
    for t, event, *expected in f["timeline"]:
        holder = [x for x in (a,b) if x["from_ms"] <= 1000*t < x["until_ms"]]
        same(len(holder),1,"one holder")
        sends = int(t>=1)
        selected = int(t >= g["select_s"] and t >= g["late_s"] and holder[0]["id"]==b["id"])
        if t in bills:
            line, value = bills[t]
            if (line,value) not in seen:
                if line == ev["original_line"] and not net:
                    same(value,amount,"original charge")
                    held, net, known = 0, value, True
                elif line == ev["original_line"]:
                    held, known, disputed = max(0,max(upper,value)-net), False, True
                else:
                    check(line=="cM" and disputed,"ruling")
                    held, net, known, disputed = 0, value, True, False
                seen.add((line,value))
        observations[t] = [sends, held, net, cap-held-net, known, disputed, selected]
        same(observations[t], expected, event)
    for record in e["events"]:
        when = record["at_ms"]//1000
        same(record["at_ms"],when*1000,"full second in M1 main case")
        same([record[n] for n in ("sends","held","spent","available","selected")], observations[when][:4]+[observations[when][-1]],"E/F")
        same(record["generation"], 1+int(record["at_ms"] >= a["until_ms"]), "lease")
    for t, expected in zip((g["snapshot_s"],g["bill_s"],41,42,44),g["expected"]):
        same(observations[t][1:4]+[observations[t][0]-1], [expected[n] for n in ("held","booked","remaining","new_sends")], "G")
    branches = {r[0]:r for r in f["branches"]}
    same(branches["MARKED_NO_PROOF"][3:], [0,upper,0,cap-upper,False,False,0,"lookup_only"], "no N25")
    for at,reason,name in q["interruptions"]:
        u, = [x for x in e["branches"] if x["at_ms"]==at and x["action"]==reason]
        same([u[x] for x in ("held_before_bill","sends","selected","published","spent_at_40000")], [upper,1,0,0,amount], name)
        same(branches[name][3:], [1,0,amount,cap-amount,True,False,0,"audit_only" if reason=="cancel" else "restricted"], name)
    return dict(sends=sends, selected=selected, posted=net, available=cap-held-net, real_calls=0)


def j4(q):
    data = read(OLD+"features.json")["queries"]
    old, edge = data["search"], data["read"]
    same([old["matches"],old["status"],edge["role"],edge["run"],edge["input"]], [[],"KNOWN","QUERY",old["run"],data["id"]], "empty QUERY")
    start,end = old["query"]["time"]["args"][0]["constant"]["data"]
    shards = old["query"]["shards"]
    same([e["shard"] for e in old["extents"] if e["coverage"]=="FULL" and e["proof"]], shards, "old coverage")
    received = []
    for i,row in enumerate(data["mutations"],1):
        new = deepcopy(old)
        new.update(run=q["newRun"],indexRev=q["newIndex"])
        for extent in new["extents"]:
            extent.update(water=q["newWater"], proof=["new-"+extent["shard"]])
        hit = bool(data["received"] and data["authorized"] and data["legalOption"] and row["qualifies"] and
                   row["member"] in old["query"]["members"] and start <= row["at"] < end and row["knowableAt"]<=data["cutoff"])
        same(hit,row["recheckHit"],"independent addition")
        if hit:
            new["matches"].append("r"+str(i))
        check(new["indexRev"]!=old["indexRev"] and all(n["water"]!=o["water"] for n,o in zip(new["extents"],old["extents"])), "reused scan")
        received.append(["r"+str(i),not bool(new["matches"])])
        incomplete = deepcopy(new)
        changed = data["incomplete"]
        for ex in incomplete["extents"]:
            if ex["shard"] == changed["shard"]:
                ex.update(coverage=changed["coverage"],proof=changed["proof"])
        complete = all(ex["proof"] and ex["coverage"]=="FULL" for ex in incomplete["extents"])
        result = False if incomplete["matches"] else (True if complete else "UNKNOWN")
        same(result, q["control"]["hitMissingPage" if hit else "noHitMissingPage"],"partial evidence")
    same(received, q["responseExpected"], "no response")
    same(old["matches"], [], "original unchanged")
    return dict(no_response=received, old_query=old["run"], new_query=q["newRun"])


def registered_scope(q):
    # Independent enumeration from 007 release C, before either path builds a result.
    expected = [[at,kind] for at in (4999,5000) for kind in ("building","unit")]
    require(canonical(q["cells"])==canonical(expected), "cells")
    require(sorted(q["index"])==["cell-"+str(i) for i in range(len(expected))]+["query-empty"], "index")
    require(type(q["scanAtLeast"]) is int and q["scanAtLeast"]==15, "threshold")
    require(canonical(q["rule"])==canonical(dict(before=8,after=10,armor=3,buildingExtra=[6,2],
            multiplier=[3,2],changeAt=5000,orderProven=True)), "rule")
    require(len(q["receipts"])==2 and len({r[0] for r in q["receipts"]})==2
            and all(isinstance(r[0],str) and r[0] for r in q["receipts"]),"receipt")


def reconcile(q):
    registered_scope(q)
    rule, cells = q["rule"], q["cells"]
    before, after, armor = [rule[x] for x in ("before","after","armor")]
    num, denom = rule["multiplier"]
    plus, minus = rule["buildingExtra"]
    old = [(before-armor+((plus-minus) if kind=="building" else 0))*num//denom for _,kind in cells]
    same(old, q["oldHp"], "history")
    check(max(old) < q["scanAtLeast"], "old empty")
    # Build the reference from a complete fresh list; no old values or impact index.
    def full():
        values, matches, edges = [], [], set()
        for i,(at,kind) in enumerate(cells):
            base = after if at >= rule["changeAt"] else before
            extra = plus-minus if kind == "building" else 0
            hp = (base-armor+extra)*num//denom
            values.append((hp,"rules@2"))
            edges.add("cell-"+str(i))
            if hp >= q["scanAtLeast"]:
                matches.append([at,kind])
        return values, matches, edges | {"query-empty"}

    def increment(index, other_trigger=False):
        values = [(v,"rules@1") for v in old]
        for i,(at,_) in enumerate(cells):
            if "cell-"+str(i) in index:
                delta = (after-before) if at >= rule["changeAt"] else 0
                # Here and only here both old and new base contributions differ by an integer hp increment.
                check(delta*num%denom == 0, "fractional delta")
                values[i] = old[i]+delta*num//denom, "rules@2"
        matches = []
        if "query-empty" in index or other_trigger:
            matches = [p for p,v in zip(cells, values) if v[0] >= q["scanAtLeast"]]
        return values, matches, set(index)

    check(q["independent"] and rule["orderProven"],"requires independent full and known same-tick order")
    reference = full()
    same([v[0] for v in reference[0]], q["newHp"], "corrected hp")
    same(reference[1], q["matches"], "threshold")
    same([old[2],reference[0][2][0]], [13,16], "if order unknown keep both possibilities")
    damaged = set(q["index"])-{"query-empty"}
    bad, same_values = increment(damaged), increment(damaged, True)
    same([len(bad[1]),len(reference[1])], [0,1], "missed old empty")
    check(same_values[:2]==reference[:2] and same_values[2]^reference[2]=={"query-empty"}, "equal values missing read")
    missing_cell = increment(set(q["index"])-{"cell-0"})
    check(missing_cell[0][0][0]==reference[0][0][0] and missing_cell[0][0]!=reference[0][0], "same hp different basis")
    # Fresh scope approval and both runs. Only the incremental artifact can be submitted.
    approval, inc, full_id = q["recompute"]
    check(inc!=full_id and approval!="approval1", "new approval")
    verified = increment(q["index"])
    same(verified, reference, "new approval full rebuild")
    receipts = [(approval,inc,"report","5000/building","69/i@1"), (approval,full_id,"report","5000/building","69/f@1")]

    def can_freeze(rows, target):
        items = [r[-1] for r in rows if r[:-1]==(approval,inc,"report","5000/building")]
        return items == [target]

    same([can_freeze(receipts,"69/i@1"), can_freeze(receipts,"69/f@1"), can_freeze(receipts+receipts[:1],"69/i@1")],
         [True, False, False], "69 selection")
    return verified


def resolve_attempt(receipt, rows, slots, targets):
    """Resolve all pages by the caller's receipt, never by latest seq or bundle id alone."""
    records = [r for r in rows if r["receipt"]==receipt]
    if len(records)!=len(slots) or {r["slot"] for r in records}!=set(slots):
        return None
    if any(r["target"]!=targets[r["slot"]] for r in records):
        return None
    outcomes = {(r["group"],r["status"]) for r in records}
    if len(outcomes)!=1 or records[0]["status"] not in ("success","failed"):
        return None
    return outcomes.pop()


def j5(q):
    values, matches, _ = reconcile(q)
    for key,value,why in (("cells",[[4990,"building"]]+q["cells"][1:],"cells"),
                          ("cells",[q["cells"][0],[4999,"unknown"]]+q["cells"][2:],"cells"),
                          ("index",q["index"]+["cell-1"],"index"), ("scanAtLeast",16,"threshold"),
                          ("receipts",[q["receipts"][0]]*2,"receipt")):
        try:
            registered_scope(dict(q,**{key:value}))
        except Stop as err:
            same(str(err),why,"pre-registration")
        else:
            raise AssertionError("accepted "+key)
    registered_scope(dict(q,index=list(reversed(q["index"]))))
    case, release = BASE["release_case"], G["release"]
    common, slots = case["common"], case["slots"]
    same(common["space_id"], S, "release workspace")
    same([ref(s["target_ref"]) for s in slots], q["targets"], "target order")
    same(release["prior"],case["heads_before"],"prior")
    message = A["internal_cases"]["I1"]["message"]
    same(message["release_domain"],dict(common, **slots[0]["domain"]),"C domain")
    db = Store()
    sql = db.sql
    names = [s["domain"]["channel"] for s in slots]
    check(len(set(names))==4,"four slots")
    build = db.put(ref(common["build_ref"]))
    targets = {n:[] for n in names}
    for s,n in zip(slots,names):
        sql("INSERT INTO release_domain VALUES(?,?,?,?,?,?)", (S,n,n,build,s["domain"]["use"],common["partition"]))
        for v in (1,2,3):
            key = dict(s["target_ref"],revision=v)
            targets[n].append(db.put(ref(key), dict(ref=key,values=q["oldHp"] if v==1 else values)))
    # Preloaded immutable index and event bodies; visibility depends on the whole group commit.
    for no in range(1,7):
        for n in names:
            db.put("idx/"+n+"-"+str(no)+"@1")
            db.put("N28/"+n+"-"+str(no)+"@1")
    db.db.commit()

    def heads():
        rows = dict(sql("SELECT domain_id,seq FROM release_head WHERE space_id=?",(S,)))
        return [rows.get(n,0) for n in names]

    def commit(seq, prior, version, missing=None, recipients=()):
        group = "g%02d" % seq
        when = "2027-01-01T00:00:%02d.000Z" % (seq+6 if seq<=4 else seq+20)
        with db.db:
            sql("INSERT INTO release_group VALUES(?,?,?,NULL)",(S,group,4))
            for n in names:
                target = targets[n][version-1] if version else None
                sql("INSERT INTO release_slot VALUES(?,?,?,?,?,?)",(S,group,n,seq,prior,target))
        try:
            with db.db:
                for n in names:
                    suffix = n+"-"+str(seq)+"@1"
                    idx = None if not version or n==missing else db.ids["idx/"+suffix]
                    sql("INSERT INTO release_event VALUES(?,?,?,?,?,?)",(S,group,n,seq,db.ids["N28/"+suffix],idx))
                    for user in recipients:
                        sql("INSERT INTO delivery VALUES(?,?,?,?,?,?,NULL)",(S,group,n,seq,"activate",user))
                sql("INSERT INTO release_commit VALUES(?,?,?)",(S,group,when))
        except sqlite3.IntegrityError as err:
            same(str(err),"incomplete group or stale head","atomic failure")
            with db.db:
                sql("UPDATE release_group SET failed_at=? WHERE group_id=?",(when,group))
            return False
        return True

    check(commit(1,0,1) and commit(2,1,None), "initial stop")
    same(heads(), case["heads_before"], "all stopped")
    users = release["recipients"]
    events = []
    same(len(q["receipts"]),len(case["attempts"]),"one receipt per attempt")
    for item, receipt in zip(case["attempts"], q["receipts"]):
        seq = item["seq"]
        missing = item.get("missing_index")
        good = commit(seq,2,2,missing,users)
        same(good, bool(item.get("all_qualified")), "slot result")
        same(heads(),item["expected_heads"],"head vector")
        same(heads(),release["activated" if good else "failed"],"G heads")
        rc, group, num, prior, status = receipt
        same([num,group],[seq,"g%02d" % seq],"slot attempt")
        rows = sql("""SELECT s.group_id,s.seq,s.prior,CASE WHEN c.committed_at IS NOT NULL THEN 'success'
            WHEN g.failed_at IS NOT NULL THEN 'failed' ELSE 'unknown' END
            FROM release_slot s JOIN release_group g USING(space_id,group_id)
            LEFT JOIN release_commit c USING(space_id,group_id) WHERE s.group_id=?""",(group,)).fetchall()
        same(rows, [(group,num,prior,status)]*4, rc)
        for domain, target in sql("SELECT domain_id,target_rid FROM release_slot WHERE group_id=?",(group,)):
            events.append(dict(receipt=rc,group=group,slot=domain,target=target,status=status))
        for user in users:
            count = sql("SELECT count(*) FROM delivery WHERE seq=? AND recipient=?",(seq,user)).fetchone()[0]
            same(count,item["delivery_rows_per_recipient"],"no half delivery")
    wanted = {n:targets[n][1] for n in names}
    for receipt, group_id, _, _, expected in q["receipts"]:
        same(resolve_attempt(receipt, events, names, wanted),(group_id,expected),"one rc")
    for broken in (events[:-1],events+events[-1:],
                   events[:-1]+[dict(events[-1],receipt="other")],
                   events[:-1]+[dict(events[-1],group="g03")],
                   events[:-1]+[dict(events[-1],status="failed")],
                   events[:-1]+[dict(events[-1],target=targets[events[-1]["slot"]][0])]):
        same(resolve_attempt(rc,broken,names,wanted),None,"inconclusive W10 attempt")
    same(message["group"], group,"I1 success")
    same(message["seq"],num,"I1 seq")
    same(release["teaching"],case["teaching_head"], "teaching outside group")
    # A acknowledges four notices, B none. Only A has a complete separate readback. No use row.
    when = q["readAt"]
    for user in release["first_ack"]:
        sql("UPDATE delivery SET confirmed_at=? WHERE seq=? AND recipient=?",(when,num,user))
    pending = sql("SELECT recipient,domain_id FROM delivery WHERE confirmed_at IS NULL").fetchall()
    same(sorted(pending), sorted((u,n) for u in release["retry"] for n in names), "retry unconfirmed")
    for n in names:
        sql("INSERT INTO consumer_read VALUES(?,?,?,?,?,?)",(S,"read-a","A",n,num,when))
    same([r[0] for r in sql("SELECT recipient FROM consumer_read GROUP BY recipient HAVING count(*)=4")],release["readback"],"readback")
    same(sql("SELECT * FROM consumer_usage").fetchall(),release["adopted"],"not adopted")
    check(commit(5,4,3),"independent 5")
    before = heads()
    late_read = [seq for seq in before if seq==message["seq"]]
    same([before,late_read], [[5]*4,[]],"late seq 4 cannot change heads")
    proof = q["rollbackProof"]
    for denied, branch in zip([proof["withdrawn"],[]], sorted(release["rollback"], key=lambda x:x["eligible"])):
        check(not set(denied).intersection(proof["5"]), "5 must be independently valid")
        can_restore = not set(denied).intersection(proof["4"]) and heads()==[branch["current"]]*4
        same(can_restore, branch["eligible"], "recheck target authority")
        if can_restore:
            check(commit(6,branch["current"],2),"new approval and restore")
            old = dict(sql("SELECT domain_id,target_rid FROM release_slot WHERE seq=?", (branch["target"],)))
            same(dict(sql("SELECT domain_id,target_rid FROM release_slot WHERE seq=6")),old,"exact old targets")
        same(heads(),[branch["head"]]*4,"rollback policy")
        same(sql("SELECT count(*) FROM release_event WHERE seq=6").fetchone()[0],4*branch["events_per_slot"],"events")
    db.finish()
    return dict(hp=[v[0] for v in values], matches=matches, retry=len(pending), rollback=[5,6], teaching=case["teaching_head"])


def j6(q):
    base, d = G["base"], D["fixture"]
    for k in ("base","latest","log","required_blocks"):
        same(base[k], D["recovery"][k], "D/G "+k)
    same(base["resource"],BASE["result_ref"], "resource")
    same([d["space_id"],d["resource"],d["observer"],d["cutoff"]],
         [S,BASE["result_ref"],BASE["scope"]["observer_ref"],J["J1"]["presentation"]["at"]],"grant scope")
    for name,reader in zip(("a","b"),BASE["readers"]):
        grant = d["grants"][name]
        same([grant["account"],grant["person"],grant["until_at"],[grant["pin"]]],
             [reader["account_id"],reader["person_id"],reader["expires_at"],reader["chain"]],"D/core pin "+name)
        same(grant["member"],"team1" if name=="a" else "independent","member "+name)
    same(d["grants"]["a"]["pin"], BASE["revoke"]["pin"],"blocked original pin")
    same(base["deny_set"], [d["block"]["event_id"]], "prohibition")
    cold = G["renew"]["grant"]
    same([ref(cold["pin"]["grant_ref"]),cold["pin"]["generation"],cold["account"],cold["person"]],
         [q["coldPin"],1,"u2","p02"], "narrow grant")
    same(G["renew"]["latest"],q["newAuthority"],"cold latest")

    def recover(run, changes):
        obs, r = deepcopy(G["observed"]), G[run]
        expected = dict(base["proof_records"])
        grants = {x:d["grants"][x] for x in ("a","b")}
        if run == "renew":
            obs["log"] = r["log"]
            obs["records"].append(r["added"])
            expected[str(r["latest"])] = r["added_sha256"]
            grants["grant-cold"] = r["grant"]
        obs.update(changes)

        def need(test, stage):
            if not test:
                raise Stop(stage)

        need(obs["old_primary_fenced"] and not (obs["old_io_accepted"] or obs["old_send_accepted"]), "fence")
        need(obs["latest_proof"] and obs["deny_proof"], "authority")
        numbers = list(range(base["base"]+1, r.get("latest",base["latest"])+1))
        need(obs["log"]==numbers and len(obs["records"])==len(numbers) and
             all(text.startswith(str(n)+"|") and expected[str(n)]==digest(text)
                 for n,text in zip(numbers,obs["records"])), "journal")
        need(sorted(obs["present"])==sorted(base["required_blocks"]) and len(obs["bytes"])==len(obs["present"])
             and all(base["proof_blocks"][k]==digest(v) for k,v in zip(obs["present"],obs["bytes"])), "inventory")
        deny = [text.split("|")[1] for text in obs["records"] if text.startswith(str(base["deny_at"])+"|")]
        need(obs["applied_set"]==deny==base["deny_set"] and obs["applied_at"]==base["deny_at"] and
             not obs["pending_managed"] and obs["clock_ok"], "deny")
        need(obs["index_complete"] and obs["cache_purged"], "rebuild")
        need(all(obs[t+"_durable"] for t in ("sync","archive","audit")), "durability")
        need(not obs["diff_count"] and obs["confirmed_loss"]==0, "compare")
        need(obs["inflight_accounted"] and obs["replay_sends"]==0, "inflight")
        need(obs["final_cut_matches"], "recut")
        need(obs["new_view"] and obs["new_session"] and obs["upstream_ok"] and
             obs["legal_control_ok"] and not obs["old_access_accepted"], "probe")
        at = utc(r["check_at"])
        return [name for name,g in grants.items() if g["pin"] != BASE["revoke"]["pin"]
                and utc(g["from_at"])<=at<utc(g["until_at"])]

    outputs = {}
    for run in ("hot","cold","renew"):
        allowed = recover(run,{})
        same(allowed,q["allowed"][run],"eligible")
        same(allowed,G[run]["expected"]["readable"],run)
        same(bool(allowed),G[run]["expected"]["open"],"open")
        outputs[run] = allowed
    for fault in G["faults"]:
        try:
            recover(fault["run"],fault["set"])
        except Stop as e:
            same(str(e),fault["stop"],fault["id"])
        else:
            raise AssertionError(fault["id"])
    for row in G["software"]:
        if not row["switched"]:
            action = "reject_shadow"
        elif not row["new_writes"]:
            action = "fence_and_revalidate"
        elif row["lossless"] and row["diff"]==0:
            action = "reverse_then_revalidate"
        else:
            action = "fix_forward_closed"
        same(action,row["action"],row["id"])
    return dict(outputs,rejected=len(G["faults"]))


if __name__ == "__main__":
    for number, test in enumerate((j1,j2,j3,j4,j5,j6),1):
        name = "J"+str(number)
        print(name, canonical(test(J[name])))
    print("OK 017 r1 synthetic only")
