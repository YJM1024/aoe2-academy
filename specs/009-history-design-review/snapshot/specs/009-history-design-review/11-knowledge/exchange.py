"""009 r1 / T078. Offline F1 handoff exercise. No service or persistent state."""
import csv
import hashlib
import json
import re
import sys
from copy import deepcopy
from pathlib import Path

HERE = Path(__file__).resolve().parent
PILOT = HERE.parents[2] / "outputs/design-pilot/kpx-01"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(item):
    wire = json.dumps(item, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(wire.encode()).hexdigest()


def table(path):
    return list(csv.DictReader(path.read_text(encoding="utf-8-sig").splitlines()))


# Privileged fixture preparation only. Cross-study and after-action cells never enter solve().
A = load(HERE / "11A1.json")
DEMO = load(HERE / "exchange.json")["given"]
FG = load(HERE.parent / "09-ai-review/bridge.json")
C1 = load(HERE.parent / "09-ai-review/09C-vectors.json")["responses"][0]["cells"]
RULES = load(PILOT / "12/0002/out/fixture.json")
STUDY = load(HERE.parent / "10-cross-match/research.json")
ORIGINS = load(HERE.parent / "10-cross-match/10A-data.json")["issued_grants"]
EDGES = A["runtime"]["edges"]
R = "ConditionalRule/R@1"
RULE = "Ruleset/F1-G1@1"
BOOK = "Recording/G1@1"
GRANT = "AccessGrant/F1@3"
RECEIPT = "Evidence/received@1"
FEATURE = "FeatureValue/slack@1"
ANSWER = "Recording/answer@1"
RAW = "Recording/raw-time@1"
PORTS = [e["input"].split("/")[1].split("@")[0] for e in EDGES
         if e["input"].startswith("Category/P") and e["port"].startswith("supply.")]
PLACES = [e["input"] for e in EDGES if e["consumer"] == "Recording/catalog1@1"]
CODES = {"Relation/at03@1": "P03.2", "Relation/at07@1": "P07.3"}
DENY = {"state": "UNAVAILABLE"}
INVALID = {"state": "INVALID"}
STALE = {"state": "STALE"}
CONFLICT = {"state": "KEY_CONFLICT"}


def inputs():
    prior = FG["prior"]
    assert FG["question"] == "FG-01/A/1/S" and FG["actor"] == "A" and FG["build"] == "G1"
    assert FG["revisions"] == ["F1", "T1", "V1", "R1"]
    assert C1["free"]["units"] == FG["members"] and C1["free"]["unlocked"]
    assert C1["msg"][0]["valid"] and C1["msg"][0]["earliest_verified"]
    assert C1["msg"][0]["delivered_ms"] == prior["delivered_ms"]
    assert C1["plan"]["arrive_by_ms"] == prior["deadline_ms"] and prior["inclusive"]
    assert C1["plan"]["formed_ms"] == prior["goal_ms"] and C1["plan"]["inclusive"]
    assert C1["free"]["release_ms"] == prior["release_ms"]
    assert C1["route"] == [prior["travel_ms"]] * 2 and C1["open"] and prior["guaranteed"]
    cost = C1["cost"]
    assert cost["legal"] and cost["includes_start"] and cost["through_deadline"]
    assert cost["through_ms"] >= prior["deadline_ms"] and not (cost["new_payment"] or cost["new_step"])
    return {k: prior[k] for k in
            ("goal_ms", "delivered_ms", "release_ms", "deadline_ms", "travel_ms")} | {
            "known": cost["route_known_ms"], "open": cost["route_ready_ms"]}


PREFIX = inputs()
FIRST = {"outer_u": RULES["layouts"]["G1"]["outer_u"], **RULES["rules"]}
REPLACEMENT = DEMO["replacement"]
GAP_SIGNATURE = "aacdd3a48bf2637a2b4dd4cba730dd5761435281b8a48e261eb30e9ce27ebc64"
REVIEWED = "06b8e8b4317a0a464b49547951d688f779ae8979ebcd5b4e352e0fde13510518"


def verify():
    gap = DEMO["withdrawn"]
    assert digest(gap) == GAP_SIGNATURE
    assert gap["fact"] == NEW_FACT and gap["seat"] == SEAT and gap["build"] == "G1"
    assert gap["evidence"] == list(SUPPORT) and gap["delivered"] is None and gap["inclusive"] is True
    assert [gap[k] for k in ("deadline", "release", "travel")] == [
        PREFIX[k] for k in ("deadline_ms", "release_ms", "travel_ms")]
    for path, expected in A["source_sha256"].items():
        assert hashlib.sha256((HERE.parents[2] / path).read_bytes()).hexdigest() == expected
    old = [r for r in table(PILOT / "11/0002/out/dependencies.csv") if r["消费节点"] == "X03.a"]
    new = [r for r in table(HERE / "11C3-X01.csv") if r["端口"].startswith("X03.a.")]
    assert [(r["输入"], r["角色"], r["上游返回路径"]) for r in old] == [
        (r["输入"], r["触发"][0], "supply." + r["端口"]) for r in new]
    assert PORTS == [r["输入"] for r in old] == ["P03.2", "P04.1", "P02.3"]
    assert set(PLACES) == set(CODES)
    assert len(EDGES) == len({e["fingerprint"] for e in EDGES}) == 51
    for e in EDGES:
        assert e["fingerprint"] == digest({k: v for k, v in e.items() if k != "fingerprint"})
    assert [e["port"] for e in EDGES if e["hits"] == 0] == ["veto"]
    assert FIRST == REPLACEMENT["text"] and REPLACEMENT["source"] != BOOK
    assert REPLACEMENT["build"] == FG["build"] and REPLACEMENT["through"] == PREFIX["deadline_ms"]


def study_reads(name):
    """Authorized preparation. Freeze each package's actual reads before serving either one."""
    sample = STUDY["cases"][name]
    grant = STUDY["grants"][sample["given"]]
    source = ORIGINS[grant["case"]]
    data = sample["response"]["data"]
    required = {"observed-prefix", "observed-action", "observed-result"}
    assert (source["tenant"], source["subject"], source["purpose"]) == ("demo", "research-service", "study")
    assert required <= set(source["scope"])
    assert set(grant["rights"]) == {"prefix", "action", "result", "lookup", "summary"}
    assert data["epoch"] == grant["epoch"] and source["epoch"] == (1 if name == "baseline" else 5)
    assert data["snapshot"] == grant["active"] == data["n20"] == sample["request"]["snapshot"]
    prefix = {e["port"].split("/")[0]: e["consumer"] for e in EDGES
              if e["input"] == "Recording/prefix@1"}
    rows = data["rows"]
    a, = [r for r in rows if r["source"] == "a"]
    refs = a["refs"]
    assert refs["prefix"][0] == "q1" and refs["goal"] == ["q1", "E06.a"]
    assert refs["action"][0] == "q2" and refs["result"][0] == "q8"
    reads = {"AccessGrant/research-service@" + str(source["epoch"]),
             "AccessGrant/editor@" + str(grant["epoch"]), "R-FERRY/V1", data["snapshot"],
             "FactRevision/FG01@1" if name == "baseline" else "FactRevision/FG01-withdraw@1"}
    reads.add("study/a/" + refs["item"])
    reads.update(data["snapshot"] + "/" + refs[port][0] for port in ("prefix", "action", "result"))
    reads.update(prefix[code] for code in refs["prefix"][1:])
    reads.update(refs["action"][1:] + refs["result"][1:])
    if "scan" in refs:
        reads.add(refs["scan"])
    # Other windows have separate task identities. Each group retains its original refs.
    for row in rows:
        if row["source"] != "a":
            reads.update(f"study/{row['source']}/{port}" for port in row["refs"])
    return reads


RESEARCH = {name: study_reads(name) for name in ("baseline", "withdraw")}
E08 = {"E08.order", "E08.accept", "E08.start", "E08.arrive"}


def signing_inputs(name):
    sample = STUDY["cases"][name]
    grant = STUDY["grants"][sample["given"]]
    return digest([sample, grant, ORIGINS[grant["case"]]])


SIGNED = {name: signing_inputs(name) for name in RESEARCH}


def study(name, observation=False):
    sample = STUDY["cases"][name]
    grant = STUDY["grants"][sample["given"]]
    data = sample["response"]["data"]
    assert sample["response"]["status"] == 200 and sample["response"]["code"] == "PARTIAL"
    assert digest({k: v for k, v in data.items() if k != "content"}) == data["content"]
    assert (data["study"], data["rev"], data["branch"]) == ("R-FERRY", "V1", "observed")
    assert data["target"] == grant["target"] == "editor" and data["use"] == grant["use"] == "authoring"
    assert grant["active"] == data["snapshot"] and grant["epoch"] == data["epoch"]
    rows = data["rows"]
    assert {r["match"] for r in rows} == set(grant["matches"])
    assert len({(r["match"], r["actor"], r["slot"], r["window"]) for r in rows}) == len(rows) == 7
    a, = [r for r in rows if r["source"] == "a"]
    alias = FG["research_alias"]
    assert a["refs"]["item"] == alias["item"] and a["match"] == FG["match"] and a["fact"] == (
        "F1" if name == "baseline" else "F1-withdraw")
    assert (a["actor"], a["root"], a["slot"], a["window"]) == (
        alias["actor"], alias["orders"], alias["slot"], alias["window"])
    assert a["receipt_ms"] == (PREFIX["delivered_ms"] if name == "baseline" else None)
    assert a["start_ms"] == FG["after"]["started_ms"] and a["arrival_ms"] == FG["after"]["arrived_ms"]
    known = [r for r in rows if r["eligible"] is True and r["adopt"] in ("yes", "no")]
    used = [r for r in known if r["adopt"] == "yes"]
    assert data["score"]["adoption"] == [len(used), len(known)]
    if observation:
        return {"state": "PARTIAL", "snapshot": data["snapshot"],
                "adoption": data["score"]["adoption"], "a": a["adopt"]}
    c, = [r for r in used if r["source"] == "c" and r["on_time"] is False]
    return {"state": "PARTIAL", "snapshot": data["snapshot"], "adoption": data["score"]["adoption"],
            "a": a["adopt"], "against": "Principle/alwaysOnTime@1", "counterexample": {
                "match": c["match"], "window": c["window"], "source": c["source"],
                "late_ms": c["arrival_ms"] - c["deadline_ms"]}}


# 66. Existing consumers and additional handoff projections.
CHANNELS = ("match", "wiki", "graph", "room", "cache", "link", "export", "quote",
            "practice", "queue", "raw", "actual", "editor")
REVISED = {"Run/T106@1", "Run/time@1", FEATURE, ANSWER, RAW, RULE,
           "Manifest/F1@1", "DimensionResult/time@1", "Recording/browse03@1", "Recording/browse07@1"}


def ref(obj, rev):
    if rev == 1:
        return obj
    if obj in REVISED:
        return obj[:-1] + "2"
    return {GRANT: REPLACEMENT["grant"], BOOK: REPLACEMENT["source"]}.get(obj, obj)


def graph(rev):
    rows = deepcopy(EDGES)
    for row in rows:
        if rev == 2:
            for side in ("input", "consumer"):
                row[side] = ref(row[side], rev)
            row["selector"]["generation"] = REPLACEMENT["epoch"]
            del row["fingerprint"]
            row["fingerprint"] = digest(row)
    for channel in CHANNELS:
        if channel in ("editor", "actual"):
            continue  # Independent roles, not derived from the teaching answer.
        obj = ref(RAW if channel == "raw" else ANSWER, rev)
        row = {"consumer": f"{channel}/{rev}", "input": obj, "port": channel,
               "selector": dict(rows[0]["selector"]), "role": "输出", "hits": 1}
        row["fingerprint"] = digest(row)
        rows.append(row)
    return rows


PLANS = {v: graph(v) for v in (1, 2)}
FACT = "FactRevision/FG01@1"
NEW_FACT = "FactRevision/FG01-withdraw@1"
SEAT = "Seat/FG01A@1"
BUILD = "GameBuild/G1@1"
CATALOG = "Recording/catalog1@1"
K4 = "Principle/alwaysOnTime@1"
SUPPORT = ("Evidence/goal@1", "Evidence/route@1", "Evidence/released@1")
BINDING = ("Account/teacher@1", "Workspace/W@1")
OFFER = ("Recording/replacement@1", "AccessGrant/switch@1")
EXITS = CHANNELS + ("nav", "gap", "analyse")
# Trust is an input to the exercise. Role switches are not identifiers in an issued grant.
SWITCHES = {*CHANNELS, "governance", "nav", "gap", "analyse"}


def additions(v):
    """A separate dependency ledger. Never replace or infer the 51 original rows."""
    out = []
    def use(target, port, *items):
        for item in items:
            out.append({"consumer": target, "port": port, "input": item})

    grant, rules = ref(GRANT, v), ref(RULE, v)
    manifest, task, plan = f"Manifest/F1@{v}", f"AnalysisTask/F1@{v}", f"AnalysisPlan/F1@{v}"
    use(grant, "holder", *BINDING)
    use(rules, "build", BUILD, f"ReviewDecision/rules@{v}")
    use("DecisionContext/FG01A@1", "viewer", SEAT)
    use("DecisionContext/FG01A@1", "delivery", RECEIPT)
    use("Opportunity/FG01A@1", "actor", SEAT)
    for position in ("P03.2", "P07.3", "P02.3", "P04.1", "X03.a"):
        root = position.split(".")[0]
        taxonomy = f"Taxonomy/{root[0]}@1"
        use(f"Category/{position}@1", "parent", f"Category/{root}@1", taxonomy)
        use(f"Category/{position}@1", "body", f"Recording/{position}@1")
        use(f"Category/{root}@1", "scheme", taxonomy, f"Recording/{root}@1")
    for code, position, role in (("03", "P03.2", "link03"), ("07", "P07.3", "main07")):
        at, rel = f"Relation/at{code}@1", f"Relation/{role}@1"
        use(at, "object", f"Category/{position}@1")  # subject R already in A1
        use(rel, "object", f"Category/P{code}@1")
        use(rel, "subject", R)
        use(CATALOG, "classification", rel)
        use(f"Recording/browse{code}@{v}", "compiled", CATALOG, f"Category/{position}@1")
    use(f"Recording/browse03@{v}", "display", "Recording/ui03@1")
    use(f"nav/{v}", "navigation", grant, CATALOG, BUILD, f"AccessGrant/nav@{v}")
    # Components selected by the manifest are certified before any customer task.
    use(manifest, "knowledge", R)
    use(manifest, "definitions", "Category/X03.a@1", "Category/X03@1",
        *(f"Category/{p}@1" for p in PORTS), "Dimension/k3.margin@1",
        "Strategy/k3.margin@1", "Method/k3.margin@1", "Executor/E2@1")
    use(manifest, "dependencies", CATALOG, rules)
    use(f"68/F1@{v}", "candidate", manifest, f"Recording/benchmark@{v}")
    use(f"N27/F1@{v}", "subject", manifest)
    use(f"N27/F1@{v}", "evaluation", f"68/F1@{v}", f"Recording/review-signature@{v}")
    use(f"N28/F1@{v}", "enable", manifest, f"N27/F1@{v}")
    use(f"switch/{v}", "group", f"N28/F1@{v}", grant)
    if v == 2:
        use("switch/2", "prerequisite", GRANT, *OFFER)
    use(task, "request", grant, manifest, f"N28/F1@{v}", "AssessmentRevision/FG01@1",
        "Category/X03@1", "Category/X03.a@1", FACT, "Opportunity/FG01A@1", "Option/outer@1")
    use(plan, "binding", task, manifest, "Option/outer@1", "Dimension/k3.margin@1",
        "Strategy/k3.margin@1", "Method/k3.margin@1", "Executor/E2@1")
    use(ref("Run/time@1", v), "plan", plan)
    use(ref("Run/T106@1", v), "independent-plan", f"AnalysisPlan/T106@{v}")
    use(f"AnalysisPlan/T106@{v}", "binding", f"AnalysisTask/T106@{v}",
        f"Manifest/T106@{v}", "Option/outer@1", "Method/T106@1", "Executor/E2@1")
    use(f"Manifest/T106@{v}", "producer", rules, "FeatureDefinition/decision.slack_ms@1",
        f"ReviewDecision/rules@{v}")
    use(ref("DimensionResult/time@1", v), "scope", "Option/outer@1", "Dimension/k3.margin@1")
    use(ref(ANSWER, v), "anchor", task, "Category/X03@1", "Category/X03.a@1", R)
    use(f"analyse/{v}", "receipt", ref(ANSWER, v), f"AccessGrant/receipt@{v}")
    # The gap request has a new cut of the facts, no old opportunity and no slack.
    gap_ctx = "DecisionContext/FG01-withdraw@1"
    use(gap_ctx, "facts", NEW_FACT, SEAT, "Recording/missing-receipt@1", *SUPPORT)
    use(f"Manifest/F1-gap@{v}", "time", rules, "Method/T105@1", "Executor/E2@1")
    use(f"N27/F1-gap@{v}", "subject", f"Manifest/F1-gap@{v}", f"68/F1-gap@{v}")
    use(f"N28/F1-gap@{v}", "enable", f"Manifest/F1-gap@{v}", f"N27/F1-gap@{v}")
    use(f"AnalysisTask/F1-gap@{v}", "request", gap_ctx, f"Manifest/F1-gap@{v}",
        f"N28/F1-gap@{v}", grant, f"AccessGrant/F1-gap@{v}")
    use(f"AnalysisPlan/F1-gap@{v}", "binding", f"AnalysisTask/F1-gap@{v}",
        gap_ctx, "Dimension/last-start@1", "Method/T105@1", "Executor/E2@1")
    use(f"Run/F1-gap@{v}", "last-start", f"AnalysisPlan/F1-gap@{v}", rules, *SUPPORT)
    use(f"DimensionResult/F1-gap@{v}", "missing", f"Run/F1-gap@{v}", "Recording/missing-receipt@1")
    use(f"gap/{v}", "partial", f"DimensionResult/F1-gap@{v}", f"AnalysisTask/F1-gap@{v}")
    # Destination-specific requirements in addition to the historical answer anchoring.
    for endpoint in CHANNELS:
        if endpoint not in ("actual", "editor"):
            use(f"{endpoint}/{v}", "permission", grant, f"AccessGrant/{endpoint}@{v}")
    use(f"match/{v}", "origin", FACT, SEAT, "DecisionContext/FG01A@1")
    use(f"wiki/{v}", "citation", ref(BOOK, v), rules, "Evidence/route@1")
    use(f"graph/{v}", "index", CATALOG, *PLACES, *(f"Category/{p}@1" for p in PORTS))
    use(f"practice/{v}", "prompt", f"Exercise/F1@{v}")
    use(f"link/{v}", "locator", f"ShareLink/F1@{v}")
    use(f"queue/{v}", "dispatch", f"Recording/dispatch@{v}")
    use(f"ScenarioNode/F1-root@{v}", "snapshot", "DecisionContext/FG01A@1", rules)
    use(f"Scenario/F1@{v}", "scenario", f"ScenarioNode/F1-root@{v}", f"Preparation/F1@{v}",
        f"Recording/clear-past-deadline@{v}", "Workspace/W@1")
    use(f"ScenarioNode/F1-proposal@{v}", "choice", f"Scenario/F1@{v}",
        f"ScenarioNode/F1-root@{v}", f"Recording/proposed@{v}", rules)
    use(f"room/{v}", "branch", f"ScenarioNode/F1-proposal@{v}", "Evidence/route@1")
    # Separate source, receiver and claim overlay.
    for name in RESEARCH:
        use("observations/" + name, "study/1", *sorted(RESEARCH[name]))
        use("observations/" + name, "identity.a", SEAT, BUILD)
        use("study/" + name, "editor", "observations/" + name, K4)
    for e in sorted(E08 | {"E08.query", "E08/start"}):
        use(e, "events", "Recording/E08@1")
    use("review/E08", "actual", *sorted(E08), "AccessGrant/review-E08@1", SEAT, BUILD)
    return out


EXTRA = {v: additions(v) for v in (1, 2)}
ROWS = {v: PLANS[v] + EXTRA[v] for v in (1, 2)}
# Only issued refs and pre-reserved revisions can be stopped. Virtual consumer labels
# (for example switch/2) are not authority. Their inputs are checked individually.
REGISTERED = {key for group in DEMO["registry"].values() for key in group}
assert len(REGISTERED) == sum(map(len, DEMO["registry"].values()))
assert SWITCHES == set(DEMO["registry"]["switches"])
USED = set(SWITCHES)
for records in ROWS.values():
    for edge in records:
        USED.add(edge["input"])
        if "@" in edge["consumer"]:
            USED.add(edge["consumer"])
assert REGISTERED == USED


def affected(rows, roots):
    lost = set(roots)
    while True:
        new = {e["consumer"] for e in rows if e["input"] in lost} - lost
        if not new:
            return lost
        lost.update(new)


def masks(rows):
    # Pre-index immutable schedules once. Stop selections and actual attempts remain per run.
    return {key: affected(rows, {key}) for key in REGISTERED}


REVOKES = {v: masks(ROWS[v]) for v in (1, 2)}


def duration(rules):
    return rules["preparation_ms"] - (-1000 * rules["outer_u"] // rules["speed_u_per_s"])


def solve(request, prefix, rules, rev, rows):
    # Recompute and check an existing authorized L value for this exact teaching slice.
    ctx = request["context"]
    ready = max(prefix[k] for k in ("goal_ms", "delivered_ms", "release_ms", "known", "open"))
    assert ready <= ctx["asOfGameMs"] and ctx["goalGameMs"] == prefix["deadline_ms"]
    assert rules["rounding"] == "ceil_ms" and rules["endpoint"] == "inclusive"
    assert rules["motion"] == "same_speed_clear_outer" and rules["party"] == 4
    travel = duration(rules)
    assert travel == prefix["travel_ms"]
    latest = prefix["deadline_ms"] - travel
    slack = latest - ready
    assert [slack, slack] == C1["slack"] and [latest, latest] == C1["bound"]
    evidence = [e["input"] for e in rows if e["consumer"] == ref("Run/time@1", rev)
                and e["input"].startswith("Evidence/")]
    answer = {"node": ctx["node"], "field": "initial", "branch": "initial",
              "result": ref("DimensionResult/time@1", rev), "claim": ctx["claim"],
              "feature": ref(FEATURE, rev), "interval": [slack, slack], "unit": "ms", "clock": "game",
              "latest": latest, "allowEqual": True, "status": "已知", "verdict": "本项成立",
              "scope": "G1/U/外路/1512000", "evidence": evidence,
              "falsifier": f"任一必要释放晚于{latest}且无替代", "limits": ["不判实际到达", "不判应否离岗"], "gaps": []}
    reads = [e["fingerprint"] for e in rows if e["consumer"].startswith("Run/")]
    anchor = {"context": ctx, "root": FG["question"], "instance": ref(ANSWER, rev),
              "field": "initial", "branch": "initial", "entry": "X03.a", "purpose": request["purpose"],
              "snapshot": digest(sorted(reads)), "manifest": request["requested"]}
    return {"state": "已校验", "task": f"AnalysisTask/F1@{rev}", "answer": answer, "anchor": anchor}


def n23(rev):
    request = deepcopy(A["request"])
    if rev == 2:
        request["context"]["grantEpoch"] = REPLACEMENT["epoch"]
        request["requested"] = ref(request["requested"], rev)
        request["request_key"] = "W/F1/time/2"
    return request


# Pinned offline issuer records, not client-supplied authority.
ISSUED = {1: "004936f440cf76e0841fd6568896c551b2d21bad884e0487655d39ce68ca2734",
          2: "4290e1a40f4b822ac72f5158b65c4e6258ea98c7de1b540752ec3d5ceccae9f5"}


def authority(v, channel, now):
    try:
        record = DEMO["authority"][str(v)]
        if digest(record) != ISSUED[v] or digest(n23(v)) != record["n23"]:
            return None
        lo, hi = record["window"]
        if lo <= now < hi:
            general = (*record["holder"], record["grant"])
            return general if channel is None else (*general, record["outlet"][channel])
    except (KeyError, ValueError, TypeError, OverflowError):
        return None
    return None


MISSING = object()
MAX_INT = 2**63 - 1


def number(n, minimum=0):
    return type(n) is int and minimum <= n <= MAX_INT


def label(value):
    return (type(value) is str and value.isprintable() and bool(value)
            and value == value.strip())


def referenced(value, kind=None):
    if type(value) is not str:
        return False
    parsed = re.fullmatch(r"([A-Za-z][A-Za-z0-9]*)/([A-Za-z0-9][A-Za-z0-9_.-]*)@([1-9][0-9]{0,18})", value)
    return bool(parsed and (kind is None or parsed[1] == kind) and number(int(parsed[3]), 1))


KINDS = dict(question="Category", node="Category", claim="ConditionalRule",
             fact="FactRevision", assessment="AssessmentRevision")
MODES = ("日常", "周期", "重算", "模拟")


def out_of_scope(body, base):
    # A recognizable forbidden object takes priority over an unrelated syntax error.
    if type(body) is not dict:
        return False
    purpose = body.get("purpose")
    if label(purpose) and purpose != base["purpose"]:
        return True
    if body.get("mode") in MODES and body["mode"] != base["mode"]:
        return True
    targets = body.get("targets")
    if type(targets) is list and any(referenced(t) and t not in base["targets"] for t in targets):
        return True
    requested = body.get("requested")
    if referenced(requested, "Manifest") and requested.split("@")[0] != "Manifest/F1":
        return True
    ctx = body.get("context")
    if type(ctx) is not dict:
        return False
    bound = base["context"]
    for name in ("workspace", "view", "build"):
        if label(ctx.get(name)) and ctx[name] != bound[name]:
            return True
    for name, kind in KINDS.items():
        if referenced(ctx.get(name), kind) and ctx[name] != bound[name]:
            return True
    # A foreign short address is still an explicit request outside the sealed scope.
    for name in ("node", "question"):
        short = ctx.get(name)
        if label(short) and re.fullmatch(r"[PX][0-9]+(?:\.[a-z0-9]+)*", short):
            if short != bound[name].split("/")[1].split("@")[0]:
                return True
    if number(ctx.get("grantEpoch"), 1) and ctx["grantEpoch"] != bound["grantEpoch"]:
        return True
    fields = ctx.get("fields")
    if type(fields) is list and any(label(f) and f not in bound["fields"] for f in fields):
        return True
    return ctx.get("reveal") is True


def valid_request(body, base):
    if type(body) is not dict or body.keys() != base.keys():
        return False
    if (body["request_key"] != base["request_key"] or body["mode"] not in MODES
            or body["targets"] != base["targets"] or not label(body["purpose"])
            or not referenced(body["requested"], "Manifest")):
        return False
    ctx = body["context"]
    if type(ctx) is not dict or ctx.keys() != base["context"].keys():
        return False
    if not all(referenced(ctx[k], kind) for k, kind in KINDS.items()):
        return False
    if (not all(label(ctx[k]) for k in ("workspace", "view", "build"))
            or not number(ctx["grantEpoch"], 1)
            or not all(number(ctx[k]) for k in ("asOfGameMs", "goalGameMs"))
            or type(ctx["allowEqual"]) is not bool or type(ctx["reveal"]) is not bool
            or ctx["fields"] != base["context"]["fields"]):
        return False
    budget = body["budget"]
    if type(budget) is not list or len(budget) != 2:
        return False
    for entry, unit in zip(budget, ("ms", "token")):
        if (type(entry) is not dict or set(entry) != {"value", "unit"}
                or entry["unit"] != unit or not number(entry["value"])):
            return False
    return True


class Exercise:
    def __init__(self):
        self.rev = 1
        self.now = 1
        self.stops = set()
        self.ledger = {}
        self.answers = {}
        self.published = {}
        self.gaps = set()

    def expired(self):
        return self.now >= 10

    def blocked(self, rev):
        return set().union(*(REVOKES[rev][k] for k in self.stops))

    def stop(self, root):
        if root not in REGISTERED:
            return INVALID
        self.stops.add(root)
        return {"state": "COMMIT"}

    def permitted(self, rev, channel):
        if self.expired() or channel in self.stops:
            return False
        # Current caller and the requested operation require separate grants.
        for v in dict.fromkeys((self.rev, rev)):
            rights = authority(v, channel, self.now)
            if rights is None or not REGISTERED.issuperset(rights) or self.blocked(v).intersection(rights):
                return False
        return f"{channel}/{rev}" not in self.blocked(rev)

    def analyse(self, rev, patch=MISSING, *, full=False, commit=True):
        if not self.permitted(rev, "analyse"):
            return DENY
        base = n23(rev)
        if patch is MISSING:
            body = base
        else:
            body = patch if full or type(patch) is not dict else base | patch
        if out_of_scope(body, base):
            return DENY
        if not valid_request(body, base):
            return INVALID
        if rev != self.rev or body["context"] != base["context"] or body["requested"] != base["requested"]:
            return STALE
        previous = self.ledger.get(body["request_key"])
        if previous is not None:
            return self.answers[rev] if previous == digest(body) else CONFLICT
        if digest(body) != digest(base):
            return INVALID
        if not commit:
            return DENY
        result = solve(body, PREFIX, FIRST if rev == 1 else REPLACEMENT["text"], rev, PLANS[rev])
        self.ledger[body["request_key"]] = digest(body)
        self.answers[rev] = result
        return result

    def read(self, rev, channel, *, commit=True):
        if channel == "gap":
            return self.gap(rev, commit=commit)
        if channel == "analyse":
            return self.analyse(rev, commit=commit)
        if self.expired() or channel not in (*CHANNELS, "nav") or channel in self.stops:
            return DENY
        if channel == "actual":  # separate post-lock authorization for E08
            if rev != 1 or "review/E08" in self.blocked(self.rev):
                return DENY
            return {"state": "OK", "root": FG["task_root"], "clock": FG["clock"],
                    **{k: FG["after"][k] for k in ("ordered_ms", "accepted_ms", "started_ms", "arrived_ms")}}
        if channel == "editor":
            if rev != 1:
                return DENY
            return self.research("baseline")
        if not self.permitted(rev, channel):
            return DENY
        if channel == "nav":
            lost = self.blocked(rev)
            if rev != self.rev or f"nav/{rev}" in lost:
                return DENY
            return {"state": "OK", "navigation": [code for code in ("P03.2", "P07.3")
                    if f"Recording/browse{code[1:3]}@{rev}" not in lost]}
        if rev != self.rev:
            return STALE
        if channel == "raw":
            rules = FIRST if rev == 1 else REPLACEMENT["text"]
            slack = PREFIX["deadline_ms"] - duration(rules) - max(PREFIX[k] for k in
                    ("goal_ms", "delivered_ms", "release_ms", "known", "open"))
            return {"state": "OK", "feature": ref(FEATURE, rev), "interval": [slack, slack], "unit": "ms"}
        if rev not in self.answers:
            return DENY
        result = self.answers[rev]
        a = result["answer"]
        projection = {"state": "OK", "anchor": result["anchor"]}
        if channel == "wiki":
            return projection | {"ruleset": ref(RULE, rev), "source": ref(BOOK, rev),
                                 "path": "layouts.G1.outer_u" if rev == 1 else REPLACEMENT["locator"],
                                 "duration_ms": PREFIX["travel_ms"]}
        if channel == "graph":
            return projection | {"claim": a["claim"], "places": sorted(CODES[p] for p in PLACES),
                                 "ports": PORTS, "evidence": a["evidence"]}
        if channel == "match":
            return projection | {"window": FG["task_root"], "at_ms": result["anchor"]["context"]["asOfGameMs"],
                                 "interval": a["interval"], "unit": a["unit"], "limits": a["limits"]}
        if channel == "room":
            proposed = FG["scenario"]["diff"]["proposed_ms"]
            return projection | {"parent": FG["scenario"]["parent"], "branch": "simulation",
                                 "root": f"ScenarioNode/F1-root@{rev}", "scenario": f"Scenario/F1@{rev}",
                                 "choice": f"ScenarioNode/F1-proposal@{rev}", "plan": f"Preparation/F1@{rev}",
                                 "diff": {"proposed_ms": proposed}, "margin_ms": a["latest"] - proposed,
                                 "assumption": "截止后仍畅通", "eta_ms": proposed + PREFIX["travel_ms"]}
        if channel == "practice":
            return projection | {"prompt": "最晚何时启动？还缺什么离岗依据？"}
        if channel in ("link", "queue"):
            return projection
        return projection | {"answer": a}

    def gap(self, rev, *, commit=True):
        if not self.permitted(rev, "gap") or rev != self.rev or RECEIPT not in self.stops:
            return DENY
        if not commit and rev not in self.gaps:
            return DENY
        record = DEMO["withdrawn"]
        if digest(record) != GAP_SIGNATURE:
            return DENY
        t = duration(FIRST if rev == 1 else REPLACEMENT["text"])
        if t != record["travel"]:
            return DENY
        if commit:
            self.gaps.add(rev)
        return {"state": "待补", "task": f"AnalysisTask/F1-gap@{rev}", "answer": {
            "field": "initial", "status": "缺证", "latest": record["deadline"] - t,
            "unit": "ms", "clock": "game", "gaps": [record["missing"]]}}

    def research(self, name, observation=False):
        lost = self.blocked(self.rev)
        branch = "observations/" if observation else "study/"
        if self.expired() or "editor" in lost or branch + name in lost:
            return DENY
        if name == "withdraw" and RECEIPT not in self.stops:
            return DENY
        try:
            if SIGNED[name] != signing_inputs(name):
                return DENY
        except (KeyError, ValueError, TypeError):
            return DENY
        return study(name, observation)

    def restore(self, expected, key, fault="ok"):
        if self.expired() or "governance" in self.stops or "AccessGrant/switch@1" in self.stops:
            return DENY
        if (not number(expected, 1) or not label(key)
                or fault not in ("ok", "rollback", "before", "after", "unapproved", "race")):
            return INVALID
        body = digest([expected, "rollback" if fault == "rollback" else "restore", REPLACEMENT])
        if key in self.published:
            return {"state": "REPLAY", "watermark": 2} if self.published[key] == body else CONFLICT
        if expected != self.rev or expected != 1:
            return STALE
        if fault == "race":
            self.stop(GRANT)
        if fault in ("unapproved", "rollback") or not ({RULE, BOOK} & self.stops):
            return DENY
        if (digest(REPLACEMENT) != REVIEWED or REPLACEMENT["prior"] in self.stops
                or any(authority(v, None, self.now) is None for v in (1, 2))
                or "switch/2" in self.blocked(2)):
            return DENY
        if fault == "before":
            return {"state": "ABORT"}
        self.published[key] = body
        self.rev = 2
        return {"state": "TIMEOUT"} if fault == "after" else {"state": "COMMIT", "watermark": 2}

    def interleave(self, root, fetch):
        # Validate the trusted command before exercising any business path.
        if type(root) is not str or root not in REGISTERED:
            return INVALID
        pending = fetch(True)
        self.stop(root)
        if pending == DENY:
            return DENY
        return pending if fetch(False) == pending else DENY

    def call(self, event):
        match event:
            case ["clock", int(n)] if number(n, self.now):
                self.now = n
                return {"state": "OK"}
            case ["stop", str(root)] if root in REGISTERED:
                return self.stop(root)
            case ["restore", expected, key, *opt] if len(opt) <= 1:
                return self.restore(expected, key, *opt)
            case ["analyse", int(v), *patch] if type(v) is int and v in (1, 2) and len(patch) <= 1:
                return self.analyse(v, *patch)
            case ["submit", int(v), body] if type(v) is int and v in (1, 2):
                return self.analyse(v, body, full=True)
            case ["read", int(v), str(channel)] if type(v) is int and v in (1, 2):
                return self.read(v, channel)
            case ["race", int(v), "analyse" | "submit" as op, root, body] if type(v) is int and v in (1, 2):
                return self.interleave(root, lambda accept: self.analyse(
                    v, body, full=op == "submit", commit=accept))
            case ["race", int(v), str(channel), root] if type(v) is int and v in (1, 2) and channel in EXITS:
                return self.interleave(root, lambda accept: self.read(v, channel, commit=accept))
            case ["race-observations" | "race-study" as op, "withdraw" | "baseline" as name, root]:
                return self.interleave(root, lambda _: self.research(name, op == "race-observations"))
            case ["gap"] | ["gap", 1] | ["gap", 2]:
                rev = self.rev if len(event) == 1 else event[1]
                return self.gap(rev) if type(rev) is int else INVALID
            case ["research", "withdraw" | "baseline" as name]:
                return self.research(name)
            case ["observations", "withdraw" | "baseline" as name]:
                return self.research(name, True)
            case _:
                return INVALID


def run(events):
    """Each event stream has a fresh initial state. Only reply is for the caller."""
    demo, result = Exercise(), []
    for event in events:
        reply = demo.call(event)
        audit = {"watermark": demo.rev, "accepted": len(demo.ledger), "switches": len(demo.published),
                 "gap_tasks": len(demo.gaps), "disabled": sorted(demo.blocked(demo.rev) - demo.stops)}
        result.append({"reply": reply, "audit": audit})
    return result


def atoms(obj):
    if isinstance(obj, dict):
        yield from obj.keys()
        obj = list(obj.values())
    if isinstance(obj, list):
        for item in obj:
            yield from atoms(item)
    else:
        yield obj


def addresses(*paths):
    return {f"{kind}/{p}@1" for p in paths for kind in ("Category", "Recording")}


def expected_reads(v, old_study, e08):
    """Independent consumer specification. Does not inspect the edge or stop tables."""
    def edition(*refs):
        return {f"{r}@{v}" for r in refs}
    session = {"Account/teacher@1", "Workspace/W@1", ref(GRANT, v)}
    both = {"Recording/prefix@1", "Evidence/goal@1", "Evidence/released@1", "Evidence/route@1",
            "Executor/E2@1", SEAT, BUILD, ref(BOOK, v), ref(RULE, v), f"ReviewDecision/rules@{v}"} | session
    catalog = {R, "FeatureDefinition/decision.slack_ms@1", CATALOG, "Taxonomy/P@1",
               "Relation/main07@1", "Relation/link03@1", "Relation/at03@1", "Relation/at07@1"}
    catalog |= addresses("P03.2", "P03", "P07.3", "P07")
    content = both | {RECEIPT, FACT, "DecisionContext/FG01A@1", "Opportunity/FG01A@1",
                      "Option/outer@1", "Method/T106@1", "FeatureDefinition/decision.slack_ms@1"}
    content |= edition("Run/T106", "AnalysisTask/T106", "AnalysisPlan/T106", "Manifest/T106", "FeatureValue/slack")
    full = content | catalog | {"Taxonomy/X@1", "AssessmentRevision/FG01@1", "Recording/exception-list@1",
                                "Method/k3.margin@1", "Strategy/k3.margin@1", "Dimension/k3.margin@1"}
    full |= addresses("P02.3", "P02", "P04.1", "P04", "X03.a", "X03")
    full |= edition("Recording/benchmark", "Recording/review-signature", "68/F1", "N27/F1", "N28/F1",
                    "AnalysisTask/F1", "AnalysisPlan/F1", "Manifest/F1", "Run/time",
                    "DimensionResult/time", "Recording/answer")
    gap = both | {"DecisionContext/FG01-withdraw@1", "Recording/missing-receipt@1",
                  NEW_FACT, "Dimension/last-start@1", "Method/T105@1"}
    gap |= edition("Manifest/F1-gap", "AnalysisTask/F1-gap", "AnalysisPlan/F1-gap", "Run/F1-gap",
                   "DimensionResult/F1-gap", "68/F1-gap", "N27/F1-gap", "N28/F1-gap", "AccessGrant/F1-gap")
    targets = {c: full | edition("AccessGrant/" + c) for c in
               ("match", "wiki", "graph", "practice", "room", "quote", "link", "export", "queue", "cache")}
    targets["room"] |= edition("ScenarioNode/F1-root", "Scenario/F1", "ScenarioNode/F1-proposal",
                               "Preparation/F1", "Recording/proposed", "Recording/clear-past-deadline")
    targets["practice"] |= edition("Exercise/F1")
    targets["queue"] |= edition("Recording/dispatch")
    targets["link"] |= edition("ShareLink/F1")
    targets["nav"] = catalog | session | edition("AccessGrant/nav") | {BUILD}
    targets["analyse"] = full | edition("AccessGrant/receipt")
    targets["gap"] = gap
    targets["raw"] = content | edition("AccessGrant/raw", "Recording/raw-time")
    targets["actual"] = e08 | {"AccessGrant/review-E08@1", SEAT, BUILD}
    targets["editor"] = old_study
    assert set(targets) == set(EXITS)
    return targets


def crosscheck():
    base = {"Recording/prefix@1", "Evidence/goal@1", "Evidence/released@1", "Evidence/route@1"}
    post = {"Recording/E08@1", "E08.order", "E08.accept", "E08.start", "E08.arrive"}
    common = base | post | {"R-FERRY/V1", "E08.query", "E08/start", "study/a/V01", "editor"}
    common.update(f"study/{letter}/{p}" for letter in "bcdefg"
                  for p in ("item", "goal", "action", "result", "prefix", "scan"))
    original = common | {"Ferry-1", "FactRevision/FG01@1", "C5@Ferry-1", RECEIPT,
                         "AccessGrant/research-service@1", "AccessGrant/editor@1"}
    removed = common | {"Ferry-1-withdraw", "FactRevision/FG01-withdraw@1",
                        "AccessGrant/research-service@5", "AccessGrant/editor@5"}
    for q in ("q1", "q2", "q8"):
        original.add("Ferry-1/" + q)
        removed.add("Ferry-1-withdraw/" + q)
    ancillary = {"Recording/E08@1", "Recording/prefix@1", "editor"}
    assert RESEARCH["baseline"] == original - ancillary
    assert RESEARCH["withdraw"] == removed - ancillary
    original |= {K4, "observations/baseline", SEAT, BUILD}
    removed |= {K4, "observations/withdraw", SEAT, BUILD}
    required = set(SWITCHES) | {"AccessGrant/switch@1", "Recording/replacement@1"} | removed
    race_count = batch_count = role_count = 0
    switch = [["stop", BOOK], ["restore", 1, "r2"]]
    for v in (1, 2):
        setup = ([] if v == 1 else switch) + [["analyse", v]]
        targets = expected_reads(v, original, post)
        hide = {k: place for suffix, place in (("03", "P03.2"), ("07", "P07.3"))
                for k in (f"Recording/ui{suffix}@1", f"Recording/browse{suffix}@{v}")}
        required.update(hide)
        for inputs_for_port in targets.values():
            required.update(inputs_for_port)
        for key in sorted(REGISTERED):
            for outlet, source in targets.items():
                edition = 1 if outlet in ("editor", "actual") else v
                read = ["read", edition, outlet]
                start = setup + ([["stop", RECEIPT]] if outlet == "gap" else [])
                stages = run(start + [read, ["race", edition, outlet, key], read])
                before, sending, after = [item["reply"] for item in stages[-3:]]
                assert before["state"] in ("OK", "PARTIAL", "待补", "已校验")
                expected = DENY if key in source or key == outlet else before
                if outlet == "nav" and key in hide:
                    assert sending == DENY
                    assert after["navigation"] == sorted({"P03.2", "P07.3"} - {hide[key]})
                else:
                    assert sending == after == expected, (v, key, outlet, expected["state"], after["state"])
                if outlet in ("nav", "gap", "analyse", "raw"):
                    first = setup[:-1] + [["stop", key]]
                    if outlet == "gap":
                        first += [["stop", RECEIPT]]
                    assert run(first + [read])[-1]["reply"] == after, (v, key, outlet)
                race_count += 1
            # The replacement study uses a different fact revision, receiver and scan set.
            for name, needs in (("baseline", original), ("withdraw", removed)):
                start = setup + ([["stop", RECEIPT]] if name == "withdraw" else [])
                fetch = ["research", name]
                steps = run(start + [fetch, ["race-study", name, key], fetch])
                x, y, z = [r["reply"] for r in steps[-3:]]
                assert x["state"] == "PARTIAL" and y == z == (DENY if key in needs else x)
                early = run(setup + [["stop", key]] + start[len(setup):] + [fetch])
                assert early[-1]["reply"] == z, (name, key)
                plain = run(start + [["observations", name], ["race-observations", name, key],
                                     ["observations", name]])
                raw, cut, latest = [r["reply"] for r in plain[-3:]]
                assert raw["state"] == "PARTIAL" and "against" not in raw
                assert cut == latest == (DENY if key in needs - {K4} else raw)
                batch_count += 2
        # Authorization before disclosure of binding errors, including after acceptance.
        ctx = n23(v)["context"]
        bad = [{"purpose": "分析"}, {"targets": ["Opportunity/FG01A@1", "Option/outer@2"]}]
        bad += [{"context": ctx | {field: value}} for field, value in (
            ("workspace", "V"), ("view", "B"), ("grantEpoch", 8), ("reveal", True),
            ("claim", "ConditionalRule/R@2"), ("node", "X03.b"), ("fields", ["seen"]))]
        for role in bad:
            for history in (setup[:-1], setup):
                for extra in ({}, {"requested": "Manifest/F1@9"}, {"unsupported": "bad"}):
                    step = run(history + [["analyse", v, role | extra]])[-1]
                    assert step["reply"] == DENY and step["audit"]["accepted"] == int(history == setup)
                    role_count += 1
        assert run(setup + [["analyse", v, {"requested": "Manifest/F1@9"}]])[-1]["reply"] == STALE
    assert required == REGISTERED, required ^ REGISTERED
    print("registered", len(REGISTERED), "handoff races", race_count, "study races", batch_count,
          "authorization checks", role_count)


def switching():
    # All registered targets of the proposed group, at three different stop positions.
    pending = ("Recording/independent-G1@1", "Ruleset/F1-G1@2", "AccessGrant/F1@5",
               "Manifest/F1@2", "68/F1@2", "N27/F1@2", "N28/F1@2")
    retry, crash = ["restore", 1, "r2"], ["restore", 1, "r2", "before"]
    for old in (BOOK, RULE):
        for ref2 in pending:
            block = ["stop", ref2]
            for commands in ([block, ["stop", old]], [["stop", old], block],
                             [["stop", old], crash, block]):
                tail = [retry, ["restore", 1, "new"], ["analyse", 1], ["analyse", 2], ["read", 2, "export"]]
                steps = run([["analyse", 1]] + commands + [block] + tail)
                assert steps[-6]["reply"]["state"] == "COMMIT"
                assert all(s["reply"] == DENY and s["audit"]["switches"] == 0 for s in steps[-5:])
            after = run([["stop", old], ["restore", 1, "r2", "after"], block, retry,
                         ["analyse", 2], ["read", 2, "link"]])
            assert [s["reply"]["state"] for s in after] == [
                "COMMIT", "TIMEOUT", "COMMIT", "REPLAY", "UNAVAILABLE", "UNAVAILABLE"]
    print("pending withdrawals", 2 * len(pending) * 3, "post-commit", len(pending) * 2)
    # Assembly prerequisites include content, active authorization and an intact prior
    # record. They do not include future runs, accepted tasks or answers.
    proposal = {"N28/F1@1", GRANT, "governance", "AccessGrant/switch@1", "Recording/replacement@1",
                "Account/teacher@1", "Workspace/W@1", "GameBuild/G1@1", "Taxonomy/P@1", "Taxonomy/X@1",
                CATALOG, R, "FeatureDefinition/decision.slack_ms@1", "Relation/main07@1", "Relation/link03@1",
                "Relation/at03@1", "Relation/at07@1", "Executor/E2@1", "Strategy/k3.margin@1",
                "Method/k3.margin@1", "Dimension/k3.margin@1", "ReviewDecision/rules@2",
                "Recording/benchmark@2", "Recording/review-signature@2", *pending}
    proposal |= addresses("P02", "P02.3", "P03", "P03.2", "P04", "P04.1", "P07", "P07.3", "X03", "X03.a")
    for key in sorted(REGISTERED):
        steps = run([["stop", key], ["stop", BOOK], retry, retry, ["analyse", 2], ["gap", 2]])
        assert steps[0]["reply"]["state"] == "COMMIT"
        expected = ["UNAVAILABLE"] * 2 if key in proposal else ["COMMIT", "REPLAY"]
        assert [r["reply"]["state"] for r in steps[2:4]] == expected, key
        assert steps[-1]["audit"]["switches"] == int(key not in proposal)
    print("switch prerequisites", len(proposal), "pre-commit and retry checks", len(REGISTERED))



def malformed(base):
    # N23 complete bodies. Missing keys must not silently acquire patch defaults.
    yield from (None, [], "", False)
    for path in ((), ("context",), ("budget", 0), ("budget", 1)):
        fields = base
        for part in path:
            fields = fields[part]
        for field in [*fields, "extra"]:
            for value in ((0,) if field == "extra" else (MISSING, None, [])):
                body = deepcopy(base)
                parent = body
                for part in path:
                    parent = parent[part]
                if value is MISSING:
                    del parent[field]
                else:
                    parent[field] = value
                yield body
    for key in ("requested", "request_key", "mode", "purpose"):
        for bad in ("", "  ", True, 0, {}):
            yield base | {key: bad}
    for req in ("Manifest/F1@0", "Manifest/F1@01", "x", "Category/F1@1", "Manifest/F1@9223372036854775808"):
        yield base | {"requested": req}
    for targets in ([None], [""], base["targets"][:1], base["targets"][::-1], base["targets"] * 2):
        yield base | {"targets": targets}
    ctx, budget = base["context"], base["budget"]
    for name in ctx:
        if name in ("asOfGameMs", "goalGameMs", "grantEpoch"):
            values = (False, True, 1.0, -1, MAX_INT+1, float("inf"), float("nan"), "1")
        elif name in ("reveal", "allowEqual"):
            values = (0, 1, "false")
        elif name == "fields":
            values = ("initial", ["initial", "initial"], [""], [0])
        else:
            values = (False, "", " ", 1, {})
        for value in values:
            yield base | {"context": ctx | {name: value}}
    for part in KINDS:
        for value in ("x", "Wrong/F1@1", ctx[part][:-1] + "0"):
            yield base | {"context": ctx | {part: value}}
    yield base | {"context": ctx | {"grantEpoch": 0}}
    for other in (budget[::-1], budget[:1], budget + budget, budget[:1] * 2, [0, 0]):
        yield base | {"budget": other}
    for i in range(2):
        for key, values in (("unit", ("", 0, "s", "tokens", None)),
                            ("value", (-1, True, False, "1", 1.5, float("nan"), float("inf"), MAX_INT+1))):
            for bad in values:
                changed = deepcopy(budget)
                changed[i][key] = bad
                yield base | {"budget": changed}


def intake_checks():
    syntax = semantics = delivery = 0
    for v in (1, 2):
        prefix = [] if v == 1 else [["stop", BOOK], ["restore", 1, "r"]]
        base = n23(v)
        ctx = base["context"]
        for earlier in (0, 1):
            start = prefix + [["analyse", v]] * earlier
            case = Exercise()
            for event in start:
                case.call(event)
            for body in malformed(base):
                assert case.call(["submit", v, body]) == INVALID, body
                if type(body) is dict:
                    assert case.call(["submit", v, body | {"purpose": "分析"}]) == DENY
                assert len(case.ledger) == len(case.answers) == earlier
                syntax += 1
            assert case.call(["submit", v, base | {"requested": "Manifest/F1@9"}]) == STALE
            altered = ({"asOfGameMs": 0}, {"goalGameMs": MAX_INT}, {"allowEqual": False})
            for change in altered:
                assert case.call(["analyse", v, {"context": ctx | change}]) == STALE
            for i, value in ((0, 0), (0, 61), (0, MAX_INT), (1, 1), (1, MAX_INT)):
                changed = deepcopy(base)
                changed["budget"][i]["value"] = value
                assert case.call(["submit", v, changed]) == (CONFLICT if earlier else INVALID)
                semantics += 1
            for outside in ({"requested": "Manifest/other@1"}, {"mode": "日常"},
                            {"targets": ["Option/outer@2"]},
                            *({"context": ctx | {k: value}} for k, value in (
                              ("fact", NEW_FACT), ("assessment", "AssessmentRevision/other@1"),
                              ("view", "B"), ("build", "G2"), ("fields", ["seen"]),
                              ("node", "Category/X04.a@1"), ("grantEpoch", 9)))):
                assert case.call(["analyse", v, outside | {"budget": None}]) == DENY
                semantics += 1
            assert len(case.ledger) == earlier
            assert case.call(["submit", v, dict(reversed(list(base.items())))]) == case.call(["analyse", v])
            assert len(case.ledger) == 1
            for key in (ref(GRANT, v), f"AccessGrant/receipt@{v}"):
                for patch in ({}, {"requested": None}, {"requested": "Manifest/F1@9"},
                              {"budget": [{"value": 61, "unit": "ms"}, base["budget"][1]]}):
                    send = ["race", v, "submit", key, base | patch]
                    steps = run(start + [send, ["analyse", v, patch]])
                    assert all(s["reply"] == DENY for s in steps[-2:])
                    assert steps[-1]["audit"]["accepted"] == int(earlier or not patch)
                    delivery += 1
    print("malformed bodies", syntax, "semantic checks", semantics, "receipt races", delivery)


def permission_checks():
    switch = [["stop", BOOK], ["restore", 1, "r"]]
    histories = ([], [["analyse", 1]], [switch[0], ["restore", 1, "r", "before"]],
                 switch, switch + [["analyse", 2]])
    outlets = ("analyse", "match", "wiki", "graph", "room", "cache", "link", "export", "quote",
               "practice", "queue", "raw", "nav", "gap")
    count = 0
    for i, history in enumerate(histories):
        current = 1 if i < 3 else 2
        other = 3 - current
        for op in outlets:
            stem = "receipt" if op == "analyse" else "F1-gap" if op == "gap" else op
            for v in (current, other):
                general = ("AccessGrant/F1@3", "AccessGrant/F1@5")[v-1]
                local = f"AccessGrant/{stem}@{v}"
                assert authority(v, op, 1) == ("Account/teacher@1", "Workspace/W@1", general, local)
                for key in (general, local):
                    probe = ["read", other, op]
                    expected = STALE if current == 1 and op not in ("nav", "gap") else DENY
                    assert run(history + [probe])[-1]["reply"] == expected
                    for cut in (["stop", key], ["race", other, op, key]):
                        rows = run(history + [cut, probe, ["stop", ref(GRANT, other)], probe])
                        if cut[0] == "race":
                            assert rows[-4]["reply"] == DENY
                        assert rows[-3]["reply"] == rows[-1]["reply"] == DENY
                        assert rows[-1]["audit"]["accepted"] == int(i in (1, 4))
                        assert rows[-1]["audit"]["gap_tasks"] == 0
                        count += 1
    for v in (1, 2):
        start = [] if v == 1 else switch
        trial = run(start + [["race", v, "gap", RECEIPT], ["gap", v], ["gap", v]])
        assert trial[-3]["reply"] == DENY and trial[-3]["audit"]["gap_tasks"] == 0
        assert trial[-1]["reply"] == trial[-2]["reply"] and trial[-1]["audit"]["gap_tasks"] == 1
        assert run(start + [["clock", 10], ["submit", v, None]])[-1]["reply"] == DENY
        probe = ["analyse", 2, {"budget": None}]
        if v == 1:
            assert run([probe])[-1]["reply"] == INVALID
        assert run(start + [["stop", f"AccessGrant/receipt@{v}"], probe])[-1]["reply"] == DENY
    print("cross-version current or requested permit", count)


def command_checks():
    """Observe the call boundary as well as the result. Only exercise-local Python calls count."""
    def observe(demo, event):
        trail = []
        def trace(frame, mode, _):
            if mode == "call" and frame.f_code.co_filename == Exercise.call.__code__.co_filename:
                trail.append(frame.f_code.co_name)
        previous = sys.getprofile()
        sys.setprofile(trace)
        try:
            reply = demo.call(event)
        finally:
            sys.setprofile(previous)
        return reply, trail

    refused = started = 0
    for v in (1, 2):
        prefix = [] if v == 1 else [["stop", BOOK], ["restore", 1, "r"]]
        for name in ("baseline", "withdraw"):
            before = prefix + ([["stop", RECEIPT]] if name == "withdraw" else [])
            demo = Exercise()
            for event in before:
                demo.call(event)
            reference = deepcopy(vars(demo))
            invalid = [["race", True, "raw", BOOK], ["race", 3, "gap", BOOK],
                       ["race", v, "other", BOOK], ["race", v, "submit", BOOK],
                       ["race", v, "nav", BOOK, {}], ["race-study", "other", BOOK],
                       ["race-observations", name, BOOK, None], ["race-study", name]]
            for key in ("AccessGrant/F1@99", "", " ", None, [], {}, True, 1):
                invalid.extend(["race", v, channel, key] for channel in EXITS)
                invalid += [["race-study", name, key], ["race-observations", name, key],
                            ["race", v, "analyse", key, None], ["race", v, "submit", key, n23(v)]]
            for event in invalid:
                reply, trail = observe(demo, event)
                assert reply == INVALID and trail in (["call"], ["call", "interleave"]), (event, trail)
                assert vars(demo) == reference
                refused += 1
            for op in ("race-study", "race-observations"):
                for root in ("Recording/prefix@1", ref(GRANT, v), "editor"):
                    case = deepcopy(demo)
                    event = [op, name, root]
                    reply, trail = observe(case, event)
                    assert trail.index("signing_inputs") < trail.index("study") < trail.index("stop")
                    assert trail.count("stop") == 1 and case.stops == demo.stops | {root}
                    after = case.call(["research" if op == "race-study" else "observations", name])
                    assert reply == after
                    assert reply["state"] == ("PARTIAL" if root == ref(GRANT, v) else "UNAVAILABLE")
                    started += 1
            for body, expected in ((None, INVALID), ({"purpose": "分析"}, DENY), ({}, None)):
                case = deepcopy(demo)
                reply, trail = observe(case, ["race", v, "analyse", "nav", body])
                assert trail.index("analyse") < trail.index("stop") and case.stops == demo.stops | {"nav"}
                if name == "withdraw" or expected is not None:
                    assert reply == (DENY if name == "withdraw" else expected) and not case.ledger
                    assert "solve" not in trail
                else:
                    assert reply["state"] == "已校验" and len(case.ledger) == trail.count("solve") == 1
                started += 1
    print("command rejections with zero reads", refused, "registered controls", started)


def check(expected):
    verify()
    assert [digest(ROWS[v]) for v in (1, 2)] == expected["direct"]
    for v in (1, 2):
        assert len(ROWS[v]) == len({(e["consumer"],e["input"],e["port"]) for e in ROWS[v]})
    switching()
    crosscheck()
    permission_checks()
    intake_checks()
    command_checks()
    cases = {name: run(events) for name, events in DEMO["events"].items()}
    assert cases.keys() == expected["states"].keys()
    for name, steps in cases.items():
        states = [item["reply"]["state"] for item in steps]
        assert states == expected["states"][name], (name, states)
        assert all(item["reply"] == DENY for item in steps if item["reply"]["state"] == "UNAVAILABLE")
    assert [s["audit"]["gap_tasks"] for s in cases["beforeGap"]] == [0, 1, 1, 1]
    assert [s["audit"]["accepted"] for s in cases["fullBody"]] == [0, 0, 1, 1, 1, 1, 1]
    hidden = [s["reply"] for s in cases["hidden"]]
    assert hidden[1]["navigation"] == hidden[4]["places"] == expected["places"]
    assert hidden[3]["navigation"] == ["P03.2"]
    assert hidden[5] == hidden[9] and hidden[5]["interval"] == expected["interval"]
    assert cases["priority"][-1]["audit"]["accepted"] == 1
    assert cases["early"][-1]["audit"]["watermark"] == 1
    original, match, graph_view, wiki, room, actual, editor, practice, *_ = [
        item["reply"] for item in cases["handoff"]]
    assert all(original["anchor"] == r["anchor"] for r in (match, graph_view, wiki, room, practice))
    assert graph_view["claim"] == original["answer"]["claim"] == R
    assert graph_view["ports"] == expected["ports"] and graph_view["places"] == expected["places"]
    assert graph_view["evidence"] == expected["evidence"] == original["answer"]["evidence"]
    assert original["answer"]["latest"] == expected["latest"]
    assert match["interval"] == original["answer"]["interval"] == expected["interval"]
    assert wiki["duration_ms"] == 42000 and wiki["source"] == BOOK
    assert room["eta_ms"] == expected["eta_ms"] and room["margin_ms"] == expected["margin_ms"]
    assert all(editor[k] == v for k, v in expected["editor"].items())
    assert actual["ordered_ms"] == actual["accepted_ms"] == actual["started_ms"] == 1540000
    assert actual["arrived_ms"] == 1582000 and actual == cases["receipt"][3]["reply"]
    assert all(cases["receipt"][-1]["reply"][k] == v for k, v in expected["afterReceipt"].items())
    part = cases["receipt"][5]["reply"]["answer"]
    assert part["status"] == "缺证" and "interval" not in part and part["latest"] == expected["latest"]
    assert all(r["audit"]["accepted"] == 1 for r in cases["idempotency"])
    assert cases["claim"][2]["reply"] == cases["veto"][3]["reply"]
    assert "claim" not in cases["claim"][2]["reply"]
    rebind = cases["rebind"]
    assert [i["audit"]["watermark"] for i in rebind] == expected["rebindWatermark"]
    assert rebind[4]["audit"]["switches"] == 0 and rebind[-1]["audit"]["switches"] == 1
    next_answer = rebind[10]["reply"]
    assert next_answer["answer"]["interval"] == expected["interval"]
    assert next_answer["anchor"]["snapshot"] != original["anchor"]["snapshot"]
    assert rebind[11]["reply"]["source"] == REPLACEMENT["source"]
    assert next_answer["answer"]["claim"] == R and rebind[11]["reply"]["ruleset"] == REPLACEMENT["ruleset"]
    assert cases["race"][-1]["audit"]["switches"] == 0
    renewal = cases["renewal"]
    assert renewal[9]["reply"] == actual and renewal[10]["reply"] == editor
    assert renewal[3]["reply"]["answer"]["evidence"] == expected["evidence"]
    assert renewal[-1]["audit"]["accepted"] == 2 and renewal[-1]["audit"]["switches"] == 1
    # If the E06.b observation was itself compiled from the stopped material,
    # reading a new rule is insufficient to rehabilitate the original premise.
    dependent = graph(2) + [{"consumer": "Evidence/route@1", "input": BOOK}]
    assert ref(ANSWER, 2) in affected(dependent, {BOOK})
    assert ref(ANSWER, 2) not in affected(graph(2), {BOOK})
    assert affected(PLANS[1], {RULE}) - {RULE} == set(expected["childDisabled"]) | {
        c + "/1" for c in CHANNELS if c not in ("actual", "editor")}
    assert set(cases["child"][1]["audit"]["disabled"]) >= set(expected["childDisabled"])
    assert set(rebind[1]["audit"]["disabled"]) == set(cases["child"][1]["audit"]["disabled"]) | {RULE}
    checks = 0
    for root in (BOOK, RULE, R, GRANT, RECEIPT, "Recording/exception-list@1"):
        for channel in CHANNELS:
            steps = run([["analyse", 1], ["read", 1, channel], ["race", 1, channel, root], ["read", 1, channel]])
            before, during, after = [s["reply"] for s in steps[1:]]
            survives = (channel == "actual" or (channel == "editor" and root != RECEIPT)
                        or (channel == "raw" and root in (R, "Recording/exception-list@1")))
            assert during == after == (before if survives else DENY), (root, channel)
            if channel not in ("editor", "actual"):
                assert set(atoms(before)).isdisjoint(
                    {1510000, "age_ms", "seen", 2000, 1540000, 1582000, "Ferry-1"}), channel
            checks += 1
    print("F1 streams", len(cases), "events", sum(map(len, cases.values())),
          "race pairs", checks, "reads", len(EDGES), "derived channels", len(CHANNELS) - 2)
    print("F1", original["anchor"]["snapshot"], "new", next_answer["anchor"]["snapshot"])


if __name__ == "__main__":
    check(load(HERE / "exchange.json")["expect"])
