"""017.B. Run with python3 -B from any directory. No files or network are written."""
import json
import sqlite3
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DDL = (ROOT / "contracts/schema.sql").read_text(encoding="utf-8")
F = json.loads((ROOT / "contracts/core.json").read_text(encoding="utf-8"))["fixture"]
S, NOW, AFTER = F["space_id"], F["as_of"], F["revoke"]["at"]
G, OBJ, READERS = F["scope"], F["instance"], F["readers"]
Q = F["pre_revoke_claim"]["request"]
DB = sqlite3.connect(":memory:", isolation_level=None)
DB.executescript(DDL)
sql = DB.execute
# Immutable synthetic byte store, deliberately independent of SQL rollback.
objects = {}
rejected = []


class Refused(Exception):
    pass


def require(test, why):
    if not test:
        raise Refused(why)


def check(test, why):
    if not test:
        raise AssertionError(why)


@contextmanager
def atomic():
    # All checks in the critical section use the same connection.
    sql("BEGIN IMMEDIATE")
    try:
        yield
        DB.commit()
    except BaseException:
        DB.rollback()
        raise


@contextmanager
def reject(reason):
    try:
        with atomic():
            yield
    except (sqlite3.IntegrityError, Refused) as err:
        check(reason in str(err), (reason, str(err)))
        rejected.append(reason)
    else:
        raise AssertionError("accepted: " + reason)


def rows(statement, *args):
    return sql(statement, args).fetchall()


def one(statement, *args):
    result = rows(statement, *args)
    check(len(result) == 1, (statement, result))
    return result[0][0]


def add(table, *values):
    # Only internal table names and bound parameters.
    return sql(f"INSERT INTO {table} VALUES({','.join('?' * len(values))})", values).lastrowid


def encode(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()


def digest(data):
    return sha256(data).hexdigest()


def body(data, space=S, retention="local"):
    raw = data if isinstance(data, bytes) else encode(data)
    key = f"blob-{len(objects)}"
    objects[key] = raw
    add("body_store", space, key, retention, key, len(raw), digest(raw), None)
    return key


def ref(kind, name, version=1):
    return {"kind": kind, "id": name, "revision": version}


def get(r, space=S):
    return one("SELECT rid FROM revision WHERE space_id=? AND kind=? AND id=? AND revision=?",
               space, r["kind"], r["id"], r["revision"])


def save(r, data=None, space=S, business=None):
    kind, name, version = r["kind"], r["id"], r["revision"]
    prev = None
    if version == 1:
        add("entity", space, kind, name, encode(business or [name]).decode(), "fixture")
    else:
        prev = get(ref(kind, name, version - 1), space)
    return add("revision", space, None, kind, name, version, prev, body(r if data is None else data, space), 1)


def audit(event, action, info, actor="service"):
    add("audit_event", S, event, actor, action, NOW if action == "claim" else AFTER, body(info))
    add("outbox", S, event, "sink", action, None)


def integrity():
    check(not rows("PRAGMA foreign_key_check"), "orphan")
    check(rows("PRAGMA integrity_check") == [("ok",)], "integrity")
    check(all(one("PRAGMA " + p) == 1 for p in ("user_version", "foreign_keys", "recursive_triggers")), "connection")


integrity()
counts = dict(rows("SELECT type,count(*) FROM sqlite_schema WHERE sql IS NOT NULL GROUP BY type"))
print("DDL", counts)
with atomic():
    for space in [S, "s2"]:
        add("workspace", space, 0, 0)
    foreign = save(OBJ["ref"], space="s2")
    source = F["source_utf8_no_newline"].encode()
    check(digest(source) == G["source_sha256"], "source hash")
    src = save(G["source_ref"], source)
    match = save(G["match_ref"])
    manifest = save(G["manifest_ref"])
    fact = save(G["fact_ref"])
    tactic = save(G["tactic_ref"])
    for label in ["track_ref", "build_ref", "ruleset", "observer_ref"]:
        save(G[label])
    add("fact_scope", S, fact, match, manifest)
    add("tactic_scope", S, tactic, fact)
    point = F["point"]
    point_rid = save(point["ref"])
    add("point_map", S, match, fact, tactic, point["layer"], point["local_id"], point["output_version"], point_rid)
    k = OBJ["key"]
    object_key = S, k["match_id"], k["object_no"], k["generation"]
    obj = save(OBJ["ref"], business=object_key[1:])
    add("object_map", *object_key, obj)
    for reader in OBJ["readers"]:
        consumer = save(ref("66", "read-" + reader))
        add("edge", S, consumer, "/object_ref", "actual", obj)
    fact2 = save(dict(G["fact_ref"], revision=2))
    add("fact_scope", S, fact2, match, manifest)
    second = save(ref("36", "other"))

for i, value in [(0, "s2"), (1, "g2"), (2, "042"), (3, 2)]:
    variant = list(object_key)
    variant[i] = value
    check(not rows("SELECT 1 FROM object_map WHERE space_id=? AND match_id=? AND object_no=? AND generation=? AND first_rid=?",
                   *variant, obj), "alias")
check(one("SELECT count(*) FROM edge WHERE space_id=? AND input_rid=? AND relation='actual'", S, obj) == 4, "reads")
with reject("FOREIGN KEY"):
    add("edge", S, fact, "/bad", "source", foreign)
with reject("UNIQUE"):
    add("object_map", S, k["match_id"], "42", 2, obj)
with reject("wrong predecessor"):
    add("revision", S, None, "21", G["fact_ref"]["id"], 3, match, body({}), 1)
with reject("fixed revision"):
    sql("UPDATE revision SET revision=4 WHERE rid=?", (fact,))
with reject("FOREIGN KEY"):
    add("point_map", S, match, fact2, tactic, "L3", "p1", "v1", second)
print("identity 1 object / 4 reads, stale point rejected")

# A two-shard attachment. Validate bytes against an independently frozen inventory and row keys.
def inventory(parts):
    return [{"shard": i, "bytes": len(raw), "sha": digest(raw), "rows": len(raw.splitlines()),
             "watermark": "w1", "key": raw.split(b":")[0].decode()} for i, raw in enumerate(parts)]


def attach(parts, expected, version):
    got = inventory(parts)
    require(got == expected, "segment mismatch")
    keys = [x["key"] for x in got]
    require(keys == sorted(set(keys)), "duplicate or unsorted")
    with atomic():
        root = save(ref("19", "state", version), expected)
        for p, raw in zip(got, parts):
            add("segment", S, root, "game", p["shard"], body(raw), p["rows"], p["watermark"])
        audit("attach-" + str(version), "attach", expected)
    return root


parts1, parts2 = [b"01:a", b"02:b"], [b"01:a", b"02:c"]
root1 = attach(parts1, inventory(parts1), 1)
for parts in (parts1, parts2[:1], list(reversed(parts2))):
    try:
        attach(parts, inventory(parts2), 2)
    except Refused as err:
        check(str(err) == "segment mismatch", "unexpected refusal")
        rejected.append(str(err))
    else:
        raise AssertionError("bad attachment")
check(rows("SELECT DISTINCT manifest_rid FROM segment") == [(root1,)] and
      not rows("SELECT 1 FROM audit_event WHERE event_id='attach-2'"), "stale root visible")
root2 = attach(parts2, inventory(parts2), 2)
with atomic():
    value1 = save(ref("58", "v"), {"value": 0, "unit": "ms", "basis": ref("19", "state")})
    value2 = save(ref("58", "v", 2), {"value": 0, "unit": "ms", "basis": ref("19", "state", 2)})
    for value, root in [(value1, root1), (value2, root2)]:
        add("edge", S, value, "/basis", "actual", root)
    scan1, scan2 = save(ref("66", "empty")), save(ref("66", "partial"))
    add("scan", S, scan1, value1, fact, "p", "objects", "w1", 1, 0, digest(encode([])))
    add("scan", S, scan2, value2, fact2, "p", "objects", "w2", 0, None, None)
with reject("CHECK"):
    add("scan", S, save(ref("66", "bad")), value1, fact, "p", "objects", "w3", 0, 0, None)
check(rows("SELECT consumer_rid,hits FROM scan WHERE scope_rid=? AND partition_key='p' AND selector_key='objects'", fact)
      == [(value1, 0)], "lost negative read")
print("segments 1→2, stale/missing/reordered blocked, complete zero and partial distinct")

# 016 acceptance before planning, work takeover, result and two equal authorizations.
with atomic():
    task = save(ref("N23", "task"))
    request = (encode([S, "agent"]).decode(), "req", None, None, None)
    add("task", S, task, *request)
    blocked, plan = save(ref("N21", "blocked")), save(ref("N21", "plan"))
with reject("UNIQUE"):
    add("task", S, save(ref("N23", "other")), *request)
with atomic():
    batch1 = save(ref("ER03", "b"))
    batch2 = save(ref("ER03", "b", 2))
    add("task", S, save(ref("N23", "inBatch")), request[0], "batchreq", batch1, "i", 1)
with reject("batch must use first revision"):
    add("task", S, save(ref("N23", "wrongBatch")), request[0], "wrong", batch2, "i", 1)
with reject("no runnable plan"):
    add("job_run", S, save(ref("67", "early")), task, 1, "key", plan, None)
with atomic():
    add("task_plan", S, task, blocked, 0)
with reject("no runnable plan"):
    add("job_run", S, save(ref("67", "blocked")), task, 1, "key", blocked, None)
with atomic():
    add("task_plan", S, task, plan, 1)
    run = save(ref("67", "run"))
    add("job_run", S, run, task, 1, "key", plan, None)
with reject("UNIQUE"):
    add("job_run", S, save(ref("67", "simultaneous")), task, 2, "key", plan, None)

expiry = READERS[0]["expires_at"]
# Route holds precede attempts. Each test route has one monetary unit and one authorized share.
def entry(name, send, amount, event, linked=None, call=None, charge=None, correction=None):
    rid = save(ref("ER04", name))
    add("cost_entry", S, rid, "bd", "ledger", name, task, current if send else None, send, call, charge,
        correction, event, f"{amount}.00000000", "MU", linked, AFTER)
    return rid


holds, calls = {}, {}
with atomic():
    for name in ("A", "B"):
        holds[name] = entry("hold" + name, None, 10, "reserve")
        add("route_hold", S, run, name, 1, "MU", task, holds[name])
    add("budget", S, "bd", "MU", "project", "20.00000000", "20.00000000", "0.00000000", 1)
with reject("UNIQUE"):
    add("route_hold", S, run, "A", 1, "MU", task, entry("another", None, 10, "reserve"))
work = S, run, "all", "step"


def attempt(n, until):
    rid = save(ref("N24", "try" + str(n)))
    add("attempt", S, rid, task, *work[1:], n, n, "worker" + str(n), until, "真实", None)
    return rid


with atomic():
    add("work", *work, 1, "running")
    old = attempt(1, AFTER)
with reject("UNIQUE"):
    attempt(2, expiry)
with reject("stale attempt"):
    add("selected_output", *work, "item", "p", old, value1, AFTER)
with atomic():
    sql("UPDATE attempt SET ended_at=? WHERE attempt_rid=?", (AFTER, old))
    check(sql("UPDATE work SET lease_generation=2 WHERE lease_generation=1 AND run_rid=?", (run,)).rowcount == 1, "cas")
    current = attempt(2, expiry)
    for name in ("A", "B"):
        add("send_intent", S, name, task, current, "test", "send" + name, "acct", "bd", "MU", "ready")
        add("pending_item", "bd", "scope", name, "p", S, name)
        add("hold_share", S, name, holds[name], "10.00000000")
with reject("UNIQUE"):
    add("hold_share", S, "B", holds["A"], "10.00000000")
with reject("stale attempt"):
    add("selected_output", *work, "item", "p", old, value1, AFTER)
with atomic():
    add("selected_output", *work, "item", "p", current, value2, AFTER)
    result = save(F["result_ref"])
    dimension = save(ref("52", "dimension"))
    add("dimension_result", S, result, run, obj, dimension, "b")
    public = S, encode([S, "approved"]).decode(), "key", "q/b", "full", result, run
    add("published_result", *public)
    add("edge", S, result, "/evidence", "actual", fact)
    add("edge", S, fact, "/manifest", "source", manifest)
    add("edge", S, manifest, "/source", "source", src)
    audit("result", "publish", F["result_ref"])
with reject("UNIQUE"):
    add("selected_output", *work, "item", "p", current, value1, AFTER)
with reject("UNIQUE"):
    add("dimension_result", S, save(ref("N22", "another")), run, obj, dimension, "b")
with reject("UNIQUE"):
    add("published_result", *public)
print("task accepted, no-plan/blocked/concurrent starts rejected, holder 2, one output and answer")

with atomic():
    check(sql("UPDATE send_intent SET state='uncertain' WHERE state='ready'").rowcount == 2, "dispatch")
with reject("UNIQUE"):
    add("pending_item", "bd", "scope", "A", "p", S, "B")
with reject("UNIQUE"):
    add("send_intent", S, "C", task, current, "test", "sendB", "acct", "bd", "MU", "ready")
check(one("SELECT held FROM budget") == "20.00000000" and one("SELECT count(*) FROM model_call") == 0, "timeout")
with atomic():
    for name in ("A", "B"):
        calls[name] = save(ref("N25", name))
        add("model_call", S, calls[name], name, "test", "acct", "bd", "remote" + name, AFTER)
        add("provider_receipt", "test", "acct", "line", name, S, calls[name], body({"event": name}))


with reject("FOREIGN KEY"):
    add("provider_receipt", "test", "other", "line", "x", S, calls["B"], body({"event": "x"}))


def charge(line, key, call):
    add("billable_fact", S, key, call, "bd", "test", "acct", "remoteB", "tokens", "period1", line)


def settle(hold):
    charge("01", "bill", calls["B"])
    # Deliberately change the balance first to expose incomplete rollbacks.
    check(sql("""UPDATE budget SET held='10.00000000',spent='7.00000000',version=2
                 WHERE level_key='project' AND version=1""").rowcount == 1, "budget cas")
    entry("releaseB", "B", 10, "release", holds["B"])
    entry("settleB", "B", 7, "settle", hold, calls["B"], "bill")
    audit("settled", "post", {"charge": "bill"})


with reject("FOREIGN KEY"):
    charge("01", "bill", calls["A"])
with reject("wrong cost lineage"):
    settle(holds["A"])
check(rows("SELECT held,spent,version FROM budget") == [("20.00000000", "0.00000000", 1)] and
      not rows("SELECT 1 FROM billable_fact") and one("SELECT count(*) FROM cost_entry") == 2, "mischarge")
with atomic():
    settle(holds["B"])
with reject("UNIQUE"):
    charge("02", "duplicate", calls["B"])
with reject("UNIQUE"):
    entry("anotherSettlement", "B", 7, "settle", holds["B"], calls["B"], "bill")
with reject("fixed entry"):
    sql("DELETE FROM cost_entry")
check(rows("SELECT held,spent,version FROM budget") == [("10.00000000", "7.00000000", 2)], "settle")
print("A10+B10, wrong B→A refused, B settled 7, held 10, remaining 3")

# Exercise the fixture's grant pins and exact source dependencies, not a complete D policy engine.
def grant(person, identity_generation):
    pin = person["chain"][0]
    rid = save(pin["grant_ref"], person)
    add("access_grant", S, rid, pin["generation"], person["account_id"], identity_generation, result,
        encode([person["purpose"]]).decode(), "result-review", NOW, person["expires_at"])
    return rid


def blocked(rid):
    return bool(rows("""WITH RECURSIVE deps(r) AS (
        SELECT ? UNION SELECT e.input_rid FROM edge e JOIN deps d ON e.consumer_rid=d.r
        WHERE e.space_id=? AND e.relation IN ('actual','source'))
        SELECT 1 FROM deps JOIN prohibition ON target_rid=r WHERE space_id=?""", rid, S, S))


def allowed(person, at=AFTER):
    # Exact single-pin fixture. Multi-parent chains require the full D evaluator.
    if (person.get("space_id") != S or len(person.get("chain", [])) != 1
            or not NOW <= at < person.get("expires_at", "") or person.get("purpose") != "review"):
        return False
    pin = person["chain"][0]
    r = pin.get("grant_ref", {})
    if r.get("kind") != "N37" or type(pin.get("generation")) is not int or type(r.get("revision")) is not int:
        return False
    candidates = rows("""SELECT v.body_id FROM access_grant a
        JOIN revision v ON v.space_id=a.space_id AND v.rid=a.grant_rid
        JOIN principal_current c ON c.space_id=a.space_id AND c.account_id=a.grantee_id
             AND c.identity_generation=a.identity_generation
        JOIN principal p USING(space_id,account_id,identity_generation)
        WHERE a.space_id=? AND v.kind=? AND v.id=? AND v.revision=? AND a.generation=? AND a.target_rid=?
          AND p.account_id=? AND p.person_id=? AND a.purpose_key=? AND a.valid_from<=? AND a.valid_until>?
          AND NOT EXISTS(SELECT 1 FROM prohibition b WHERE b.space_id=a.space_id
                          AND b.target_rid=a.grant_rid AND b.generation=a.generation)""",
        S, r["kind"], r.get("id"), r["revision"], pin["generation"], result, person.get("account_id"), person.get("person_id"),
        encode([person["purpose"]]).decode(), at, at)
    return len(candidates) == 1 and objects[candidates[0][0]] == encode(person) and not blocked(result)


with atomic():
    for r in READERS:
        add("principal", S, r["account_id"], 1, r["person_id"])
        add("principal_current", S, r["account_id"], 1)
        grant(r, 1)
    for version in range(1, 4):
        wi = save(dict(Q["target"], revision=version))

u1, u2 = READERS
fields = ["action", "target", "expected_revision", "purpose", "input"]


def claim(person, request, at=NOW):
    raw = encode({key: request[key] for key in fields})
    require(digest(raw) == request["payload_hash"], "bad hash")
    require(allowed(person, at) and request["purpose"] == person["purpose"] and request["action"] == "claim"
            and request["target"]["kind"] == "work_item", "unauthorized")
    uid, pid = person["account_id"], person["person_id"]
    gen = one("SELECT identity_generation FROM principal_current WHERE space_id=? AND account_id=?", S, uid)
    prev = rows("""SELECT c.identity_generation,c.person_id,c.authority_id,c.body_id,c.payload_hash,r.receipt_id,c.intent_id
       FROM command_intent c LEFT JOIN receipt r USING(space_id,intent_id)
       WHERE space_id=? AND account_id=? AND action=? AND operation_key=?""",
       S, uid, request["action"], request["operation_key"])
    if prev:
        old_gen, old_pid, auth, original, recorded_hash, rid, intent_id = prev[0]
        require((gen, pid) == (old_gen, old_pid) and allowed(json.loads(objects[auth]), at), "old authority")
        require(recorded_hash == digest(raw) and (original is None or objects[original] == raw), "key conflict")
        if rid is not None:
            return rid
        generation = one("SELECT generation FROM dispatch_next WHERE space_id=? AND intent_id=?", S, intent_id)
        require(generation > 1, "unconfirmed")
    else:
        generation = 1
    require(generation == request["dispatch_generation"], "generation closed")
    target = request["target"]
    require(target["revision"] == request["expected_revision"] == one(
        "SELECT max(revision) FROM revision WHERE space_id=? AND kind=? AND id=?", S, target["kind"], target["id"]),
        "stale revision")
    key = request["operation_key"]
    # Fixed fixture counter. Production assigns independent opaque identifiers.
    number = str(one("SELECT count(*) FROM receipt") + 1)
    if not prev:
        intent_id = "intent-" + number
        add("command_intent", S, intent_id, uid, gen, pid, request["action"], key, request["purpose"], body(person), digest(raw), body(raw))
    elif original is None:
        require(sql("UPDATE command_intent SET body_id=? WHERE space_id=? AND intent_id=? AND body_id IS NULL",
                    (body(raw), S, intent_id)).rowcount == 1, "already bound")
    nxt = save(dict(target, revision=target["revision"] + 1))
    event = "accepted-" + number
    audit(event, "claim", {"ref": target, "authority": person}, uid)
    receipt = "rc" + number
    add("receipt", S, receipt, intent_id, request["dispatch_generation"], "在办", nxt, event)
    return receipt


with atomic():
    check(claim(u1, Q) == "rc1", "accept")
with atomic():
    check(claim(u1, Q) == "rc1", "lost response")
    want = F["pre_revoke_claim"]["receipt"]
    check(rows("SELECT receipt_id,state,ref_rid FROM receipt") == [(want["receipt_id"], want["state"], get(want["ref"]))],
          "replay changed target")
with reject("key conflict"):
    diff = dict(Q, input={"different": True})
    diff["payload_hash"] = digest(encode({k: diff[k] for k in fields}))
    claim(u1, diff)
with atomic():
    add("command_intent", S, "reserved", "u1", 1, "p01", "claim", "op9", "review", body(u1), Q["payload_hash"], None)
    for n in (1, 2):
        audit(f"closure{n}", "closed", {"generation": n})
        add("dispatch_fence", S, "reserved", n, f"closure{n}")
with reject("not open"):
    add("receipt", S, "rc9", "reserved", 1, "accepted", None, "closure1")
with reject("not open or unbound"):
    add("receipt", S, "rc9", "reserved", 3, "accepted", None, "closure2")
check(one("SELECT generation FROM dispatch_next WHERE intent_id='reserved'") == 3, "fence")


@contextmanager
def branch():
    # Independent counterfactual only. Do not restore live state this way.
    snapshot = sqlite3.connect(":memory:")
    DB.backup(snapshot)
    try:
        yield
    finally:
        snapshot.backup(DB)
        snapshot.close()


with reject("stale revision"):
    claim(u1, dict(Q, operation_key="op9", dispatch_generation=3))
with branch():
    # A counterfactual wi1@4 claim whose original payload was never accepted.
    with atomic():
        resend = dict(Q, operation_key="op10", target=dict(Q["target"], revision=4), expected_revision=4,
                      dispatch_generation=3)
        resend["payload_hash"] = digest(encode({k: resend[k] for k in fields}))
        add("command_intent", S, "open", "u1", 1, "p01", "claim", "op10", "review", body(u1), resend["payload_hash"], None)
        for n in (1, 2):
            audit(f"proof{n}", "closed", {"generation": n, "intent": "open"})
            add("dispatch_fence", S, "open", n, f"proof{n}")
    with reject("generation closed"):
        claim(u1, dict(resend, dispatch_generation=2))
    with atomic():
        check(claim(u1, resend) == "rc2" and claim(u1, dict(resend, dispatch_generation=1)) == "rc2", "rebind")
        check(one("SELECT count(*) FROM receipt WHERE intent_id='open' AND dispatch_generation=3") == 1, "receipt")
    with reject("not open"):
        add("dispatch_fence", S, "open", 3, "proof2")


with branch():
    # New authoritative correction dc1 raises B from 7 to 9. dc2 cancels both settlement legs.
    initial = one("SELECT entry_rid FROM cost_entry WHERE entry_no='settleB'")
    with atomic():
        audit(encode(["bill", "dc1"]).decode(), "adjudicate", {"delta": 2})
        extra = entry("plus2", "B", 2, "settle", holds["B"], calls["B"], "bill", encode(["dc1", "delta"]).decode())
        sql("UPDATE budget SET spent='9.00000000',version=3")
    decision = encode(["bill", "dc2"]).decode()
    leg1, leg2 = (encode(["dc2", name]).decode() for name in ["settleB", "plus2"])
    with atomic():
        audit(decision, "adjudicate", {"legs": [leg1, leg2]})
        entry("minus7", "B", 7, "reverse", initial, calls["B"], "bill", leg1)
        entry("minus2", "B", 2, "reverse", extra, calls["B"], "bill", leg2)
        sql("UPDATE budget SET spent='0.00000000',version=4")
    with reject("UNIQUE"):
        audit(decision, "adjudicate", {"legs": [leg1, leg2]})
    with reject("UNIQUE"):
        entry("minus2again", "B", 2, "reverse", extra, calls["B"], "bill", leg2)
    check(rows("SELECT amount,linked FROM cost_entry WHERE event='reverse' ORDER BY entry_no") ==
          [("2.00000000", extra), ("7.00000000", initial)], "reversal allocations")
    print("correction 7+2→0, two reversal links, duplicate decision and leg refused")


with branch():
    # u2 independently holds W01 rights for this counterfactual second item.
    with atomic():
        other = ref("work_item", "wi2")
        save(other)
    request2 = dict(Q, target=other, expected_revision=1)
    request2["payload_hash"] = digest(encode({k: request2[k] for k in fields}))
    for invalid in [dict(u2, space_id="s2"), dict(u2, expires_at=NOW), dict(u2, chain=u2["chain"]+u1["chain"])]:
        with reject("unauthorized"):
            claim(invalid, request2)
    with atomic():
        check(claim(u2, request2) == "rc2" and claim(u1, Q) == "rc1", "independent same operation keys")
        check(one("SELECT count(*) FROM command_intent WHERE operation_key='op1'") == 2, "account isolation")


with branch():
    for generation, person in [(2, "p03"), (3, "p01")]:
        fresh = dict(u1, person_id=person, chain=[{"grant_ref": ref("N37", "fresh" + str(generation)), "generation": generation}])
        with atomic():
            add("principal", S, "u1", generation, person)
            sql("UPDATE principal_current SET identity_generation=? WHERE account_id='u1'", (generation,))
            grant(fresh, generation)
        with reject("old authority"):
            claim(fresh, Q)
        with reject("old identity"):
            add("command_intent", S, "old", "u1", 1, "p01", "claim", "old", "review", body(u1), Q["payload_hash"], None)
        # New authority, distinct work item and key. The former person's receipt remains pinned.
        with atomic():
            target = ref("work_item", "other" + str(generation))
            save(target)
            new = dict(Q, target=target, expected_revision=1, operation_key="op" + str(generation))
            new["payload_hash"] = digest(encode({k: new[k] for k in fields}))
            check(claim(fresh, new) == "rc" + str(generation), "fresh intent")
    check(rows("SELECT person_id,identity_generation FROM command_intent WHERE operation_key='op1'") ==
          [("p01", 1)], "rewritten history")
print("rc1 / wi1@4, fenced 1+2→3, p01→p03→p01 old receipt refused")


def revoke(rid, generation, name):
    audit(name, "block", {"target": rid, "generation": generation})
    er = save(ref("ER07", name))
    add("prohibition", S, name, rid, generation, name, er)


g1 = get(F["revoke"]["pin"]["grant_ref"])
with reject("missing or wrong grant pin"):
    revoke(g1, None, "missing")
with reject("FOREIGN KEY"):
    revoke(g1, 2, "wrong")
check(all(map(allowed, READERS)), "initial access")
backup = sqlite3.connect(":memory:")
DB.backup(backup)
with atomic():
    revoke(g1, 1, "block1")
with reject("unauthorized"):
    claim(u1, Q, AFTER)
with reject("fixed block"):
    sql("DELETE FROM prohibition")
check(not allowed(u1) and allowed(u2) and not allowed(u2, expiry), "independent grant")
check(not allowed(dict(u2, chain=u2["chain"] + u1["chain"])), "revoked pin injection")
with branch():
    with atomic():
        revoke(src, None, "blockSource")
        revoke(root1, None, "oldValueOnly")
    check(not any(map(allowed, READERS)), "common source")
    check(blocked(value1) and not blocked(value2), "same value, different evidence")
# Simulated latest independent block watermark. A pre-withdrawal copy stays offline.
required = one("SELECT scope_epoch FROM workspace WHERE space_id=?", S)
check(backup.execute("SELECT scope_epoch FROM workspace WHERE space_id=?", (S,)).fetchone()[0] < required, "backup gap")
DB.backup(backup)
check(backup.execute("SELECT scope_epoch FROM workspace WHERE space_id=?", (S,)).fetchone()[0] == required and
      backup.execute("SELECT target_rid,generation FROM prohibition").fetchall() == [(g1, 1)], "restored blocks")
backup.close()
print("withdrawal u1 denied / u2 allowed, common source both denied, stale snapshot blocked")

# Independent W10 fixture. The teaching domain never participates in groups 3 and 4.
R = F["release_case"]
domains, targets = [], {}
with atomic():
    for slot in R["slots"]:
        name = slot["domain"]["channel"]
        domains.append(name)
        add("release_domain", S, name, name, get(R["common"]["build_ref"]), slot["domain"]["use"], R["common"]["partition"])
        target = slot["target_ref"]
        save(dict(target, revision=1))
        targets[name] = save(target)
    add("release_domain", S, "teaching", "teaching", get(G["build_ref"]), "teaching", "cohort1")


def reserve(seq, prior):
    with atomic():
        names = domains + (["teaching"] if seq <= 2 else [])
        add("release_group", S, str(seq), len(names), None)
        for name in names:
            add("release_slot", S, str(seq), name, seq, prior, targets.get(name) if seq > 2 else None)


def publish(seq, missing=None):
    group = str(seq)
    for name, target in rows("SELECT domain_id,target_rid FROM release_slot WHERE group_id=? ORDER BY domain_id", group):
        idx = None if name == missing or target is None else save(ref("index", group + name))
        event = save(ref("N28", group + name))
        add("release_event", S, group, name, seq, event, idx)
        if target:
            add("delivery", S, group, name, seq, "publish", "recipient", None)
    audit("rel" + group, "release", {"seq": seq})
    add("release_commit", S, group, AFTER)


def heads():
    vector = dict(rows("SELECT domain_id,seq FROM release_head"))
    check(vector["teaching"] == R["teaching_head"], "unrelated domain moved")
    return [vector[name] for name in domains]


for seq in (1, 2):
    reserve(seq, seq - 1)
    with atomic():
        publish(seq)
check(heads() == R["heads_before"], "prior")
for case in R["attempts"]:
    seq = case["seq"]
    reserve(seq, 2)
    if "missing_index" in case:
        with reject("incomplete group"):
            publish(seq, case["missing_index"])
        check(not rows("SELECT 1 FROM release_event WHERE seq=?", seq)
              and not rows("SELECT 1 FROM audit_event WHERE event_id='rel3'"), "partial event")
        with atomic():
            sql("UPDATE release_group SET failed_at=? WHERE group_id=?", (AFTER, str(seq)))
        with reject("incomplete group"):
            publish(seq)
    else:
        with atomic():
            publish(seq)
    check(heads() == case["expected_heads"] and one("SELECT count(*) FROM delivery WHERE seq=?", seq) ==
          case["delivery_rows_per_recipient"], "publish result")
with branch():
    reserve(5, 2)
    with reject("stale head"):
        publish(5)
    check(heads() == [4] * 4, "stale release")
with reject("UNIQUE"):
    add("delivery", S, "4", domains[0], 4, "publish", "recipient", None)
check(not rows("SELECT 1 FROM consumer_read") and not rows("SELECT 1 FROM consumer_usage"), "delivery is not adoption")
integrity()
print("release 3 rolled back, 4→", heads(), "teaching 2, 4 deliveries, 0 reads or uses")
print("PASS", len(rejected), "expected refusals, foreign keys and integrity ok")
