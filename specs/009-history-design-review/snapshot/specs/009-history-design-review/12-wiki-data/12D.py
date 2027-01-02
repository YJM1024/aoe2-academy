"""009 r1 · T045 · 12C 已验课堂资料的离线复算。无网络、模型、实际账务或发布。"""
from collections import defaultdict
from copy import deepcopy
from functools import lru_cache
from hashlib import sha256
import csv
import json
import re
from pathlib import Path
from runpy import run_path
from weakref import WeakKeyDictionary

HERE = Path(__file__).resolve().parent
U, V, VD = "G1.U.duration", "G1.V.power", "G2.V.duration"
ROUTES = {"G1.outer", "G1.short", "G2.outer", "G2.short"}


def drill():
    return json.loads((HERE / "12D.json").read_text(encoding="utf-8"))


@lru_cache(None)
def compiler():
    return run_path(str(HERE / "12C.py"))


def digest(obj):
    return sha256(json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                             allow_nan=False).encode()).hexdigest()


def require(cond, why):
    if not cond:
        raise ValueError(why)


def natural(n):
    return type(n) is int and 0 <= n <= 2**63 - 1


def positive(n):
    return natural(n) and n > 0


def travel(distance, rules):
    require(positive(distance), "distance")
    if rules is None:
        return None
    require(type(rules) is dict and set(rules) == {
        "speed_u_per_s", "preparation_ms", "rounding", "endpoint", "short_only_if_clear",
        "motion", "party"}, "route conditions")
    speed = rules["speed_u_per_s"]
    prep = rules["preparation_ms"]
    require(positive(speed) and natural(prep) and rules["rounding"] == "ceil_ms"
            and rules["endpoint"] == "inclusive" and rules["short_only_if_clear"] is True
            and rules["motion"] == "same_speed_clear_outer" and rules["party"] == 4
            and type(rules["party"]) is int, "route conditions")
    # 中间乘加用精确整数。最终毫秒超界不使原始距离或速度失效。
    time = prep + (1000 * distance + speed - 1) // speed
    return time if positive(time) else None


def evidence(c, anchors, links):
    # Only reads 12C's positive field proofs. Empty exception scans are separate inputs in 12E.
    seen = set()
    grants = {}
    for dep in links:
        edge = c["links66"][dep]
        role, ref = edge["role"], edge["input"]
        require(dep == "66/" + digest(edge) and type(edge["hits"]) is int and edge["hits"] == 1,
                "66")
        if role == "raw":
            item = c["links65"][ref]
            require(ref == "65/" + digest(item) and item["locator"] == edge["selector"], "65")
            seen.add(ref)
            source = item["source"]
            require(source == "19/" + digest(c["records19"][source]), "19")
        elif role == "rights":
            item = grants[ref] = c["grants"][ref]
        else:
            require(role == "parent" and ref == "19/" + digest(c["records19"][ref]), "parent")
            continue
        base = {k: v for k, v in edge.items() if k != "fingerprint"}
        require(edge["fingerprint"] == digest([base, item, c["purpose"], c["version"]]), "stale")
    require(seen and seen == set(anchors) and "actor" in grants, "proof")
    return deepcopy(grants)


def purposes(grants):
    available = {"wiki", "analysis"}
    for name, grant in grants.items():
        require(grant["resource"] == name and {"read", "derive"} <= set(grant["operations"]),
                "grant")
        available.intersection_update(grant["purposes"])
    require(available, "purpose")
    return sorted(available)


def seal(c, key, roots, anchors, links, status, value, **extra):
    grants = evidence(c, anchors, links)
    item = dict(key=key, build=key.split(".")[0], status=status, value=value,
                unit="hp" if key == V else "ms", roots=sorted(set(roots)),
                e65=sorted(set(anchors)), deps=sorted(set(links)), grants=grants,
                purposes=purposes(grants), **extra)
    require(c["purpose"] in item["purposes"], "unlicensed read")
    fingerprint = digest(item)
    return dict(item, fingerprint=fingerprint, ref19="19/" + fingerprint + "@1")


def check_c(c):
    """内存受托件要与 C 封存时逐字相符，并查字段账与路线证据。"""
    require(c["digest"] == digest({k: v for k, v in c.items() if k != "digest"}), "C seal")
    require(compiler()["validate"](c), "C history")
    atoms = {k: a for k, a in c["ledger"]["atoms"].items()
             if a["status"] in {"ready", "merged", "conflict"}}
    require(len(c["fields"]) == len(atoms) and {f["id"] for f in c["fields"]} == atoms.keys(),
            "membership")
    for f in c["fields"]:
        n = f["id"]
        require(all(atoms[n][k] == f[k] for k in ["e65", "deps", "status"]), "ledger")
        a = c["links65"][f["e65"]]
        source = c["records19"][a["source"]]
        require(a["locator"] == "row/" + n.replace(".", "/") and source["origin"] == f["root"]
                and source["build"] == f["build"], "field source")
        edges = [c["links66"][dep] for dep in f["deps"]]
        require(all(edge["consumer"] == n for edge in edges)
                and {e["input"] for e in edges if e["role"] == "rights"} == {"actor", f["root"]},
                "atom rights")
    for family, branches in c["routes"].items():
        for key, route in branches.items():
            require(positive(route["distance"]), "distance")
            build, branch = key.split(".")
            distance = {f"/layouts/{build}/{branch}_u": digest(route["distance"])}
            expected = distance | {"/rules/" + k: digest(v) for k, v in (route["rules"] or {}).items()}
            for proofs, deps, items in [("dist65", "distdeps", distance), ("e65", "deps", expected)]:
                actual = {c["links65"][ref]["locator"]: c["links65"][ref]["source_digest"]
                          for ref in route[proofs]}
                require(actual == items and len(items) == len(route[proofs])
                        and all(c["links66"][d]["consumer"] == family + "." + key
                                for d in route[deps]), "route proof")


def propose(c, root="M"):
    try:
        check_c(c)
        return compile_rows(c, root)
    except (KeyError, TypeError, AttributeError, IndexError) as exc:
        raise ValueError("invalid source") from exc


def compile_rows(c, root):
    require(root in {"M", "I"}, "route family")
    result, by_key = {}, defaultdict(list)
    for field in c["fields"]:
        key = ".".join(field[k] for k in ("build", "obj", "field"))
        if key in (U, V, VD):
            by_key[key].append(field)

    checks = drill()["controls"]
    for key, rows in by_key.items():
        subject, attribute = key.rsplit(".", 1)
        grade = c["quality"].get("objects", {}).get(subject)
        values = {r["value"] for r in rows}
        require(all(natural(r["value"]) and r["unit"] == ("hp" if key == V else "ms")
                    for r in rows), "field dimension")
        value = None
        if len(values) > 1 or any(r["status"] == "conflict" for r in rows):
            state = "conflict"
        elif (checks[key] not in values or not grade or attribute in grade["holds"]
              or key in c["quality"].get("outside", [])):
            state = "unverified"
        else:
            state, value = "candidate", next(iter(values))
        result[key] = seal(c, key, [r["root"] for r in rows], [r["e65"] for r in rows],
                           [d for r in rows for d in r["deps"]], state, value)
    for key, row in c["routes"].get(root, {}).items():
        require(key in ROUTES and (root == "M" or key == "G1.outer"), "route")
        value = travel(row["distance"], row["rules"])
        dist = evidence(c, row["dist65"], row["distdeps"])
        state = "candidate" if value is not None else "unverified"
        anchors, links, extra = row["e65"], row["deps"], {}
        if value is None and row["rules"] is not None:
            extra["range_error"] = "duration_ms"
        if "review" in row:
            # 只在受托候选绑定规则整件。独立距离继续只用布局取件。
            review = compiler()["review_route"](c, root, key)
            require(review is not None and row["rules"] is None, "review scope")
            state = review["status"]
            anchors, links = anchors + review["e65"], links + review["deps"]
            extra["review"] = deepcopy(review)
        result[key] = seal(c, key, [root], anchors, links, state, value,
                           distance=row["distance"], rules=deepcopy(row["rules"]),
                           dist65=sorted(row["dist65"]), distdeps=sorted(row["distdeps"]),
                           distgrants=dist, **extra)
    require(all(verify(x) for x in result.values()), "candidate structure")
    return result


def verify(candidate, c=None):
    """校正文体及引用结构。有权威现件时再重建比对，不能只凭自报摘要批准。"""
    try:
        x = dict(candidate)
        fingerprint = x.pop("fingerprint")
        require(x.pop("ref19") == "19/" + fingerprint + "@1" and digest(x) == fingerprint, "19")
        key, roots = x["key"], x["roots"]
        fields = {"key", "build", "status", "value", "unit", "roots", "e65", "deps",
                  "grants", "purposes"}
        require(x["build"] == key.split(".")[0] and x["unit"] == ("hp" if key == V else "ms"),
                "dimension")
        require(x["purposes"] == purposes(x["grants"]), "rights")
        for k in ["roots", "e65", "deps"]:
            require(x[k] and x[k] == sorted(set(x[k])), "empty or duplicate")
        rights = set(roots) | {"actor"}
        root = "M"
        if key in ROUTES:
            fields.update({"distance", "rules", "dist65", "distdeps", "distgrants"})
            root, = roots
            require(root == "M" or (root == "I" and key == "G1.outer"), "root")
            rights.add(root + "." + key)
            require(set(x["distgrants"]) == rights and len(x["dist65"]) == 1
                    and set(x["dist65"]) <= set(x["e65"])
                    and set(x["distdeps"]) <= set(x["deps"]) and len(x["distdeps"]) == 5
                    and x["distdeps"] == sorted(set(x["distdeps"]))
                    and all(x["grants"][g] == x["distgrants"][g] for g in rights), "distance")
            value = travel(x["distance"], x["rules"])
            state = "candidate" if value is not None else "unverified"
            if x["rules"] is not None:
                rights.add(root + ".R")
                if value is None:
                    fields.add("range_error")
                    require(x["range_error"] == "duration_ms", "duration range")
            elif "review" in x:
                fields.add("review")
                rights.add(root + ".R")
                issue = x["review"]
                require(set(issue) == {"status", "conflicts", "missing", "raw", "e65", "deps"}
                        and issue["raw"] is not None, "review")
                conflicts, missing = compiler()["rule_issues"](issue["raw"])
                state = "conflict" if conflicts else "unverified"
                require((conflicts or missing) and issue["status"] == state
                        and conflicts == issue["conflicts"] and missing == issue["missing"],
                        "review causes")
                for part, separate, size in (("e65", "dist65", 1), ("deps", "distdeps", 5)):
                    require(type(issue[part]) is list and len(issue[part]) == size
                            and x[part] == sorted(x[separate] + issue[part]), "review evidence")
            else:
                require(x["e65"] == x["dist65"] and x["deps"] == x["distdeps"], "distance only")
            require(x["status"] == state and x["value"] == value, "derivation")
        else:
            require(key in {U, V, VD} and x["status"] in {"candidate", "conflict", "unverified"},
                    "status")
            if x["status"] == "candidate":
                require(x["value"] == drill()["controls"][key], "control")
        require((natural(x["value"]) if x["status"] == "candidate" else x["value"] is None)
                and rights == set(x["grants"]) and x.keys() == fields, "payload")
        return c is None or digest(candidate) == digest(propose(c, root).get(key))
    except (ValueError, TypeError, KeyError, AttributeError, IndexError):
        return False


def route_issue(c, root, key, *, use_at=None):
    """当前有权编辑的处置建议。先判布局，再判规则，最后核可交付的计算结果。"""
    at = c["clock"] if use_at is None else use_at
    reader = compiler()
    require(root in reader["BRANCHES"] and key in reader["BRANCHES"][root]
            and natural(at) and at >= c["clock"], "review scope")
    name = root + "." + key
    scope = [root, key, c["purpose"]]
    if name in c.get("distance_issues", {}):
        problem = reader["review_distance"](c, root, key, use_at=at)
        check_c(c)
        require(problem is not None and key not in c["routes"][root], "distance issue")
        # 取真实被扫原件。若为缺键，只有读取边，不能为该键生成定位。
        source = problem["ref19"]
        require(c["records19"][source]["origin"] == name, "distance source")
        action = "N26" if problem["status"] == "conflict" else "supplement"
        return dict(stage="distance", scope=scope, ref19=source, actions=[action],
                    **{k: deepcopy(problem[k]) for k in
                       ("status", "reason", "locator", "target", "e65", "deps")})
    row = c["routes"][root].get(key, {})
    if not row or "review" not in row and row["rules"] is None:
        check_c(c)
        return None
    # 使用时按本支读取范围复核。不以另一支的授权替代本支，也不查无关支路的现权。
    require(all(reader["allowed"](c["grants"].get(g), g, at, c["purpose"])
                for g in ("actor", root, name, root + ".R")), "unavailable")
    issue = reader["review_route"](c, root, key, use_at=at)
    candidate = propose(c, root)[key]
    proof = reader["details"](c, candidate["e65"], candidate["deps"])
    require(reader["check_details"](proof, c["purpose"], at), "unavailable")
    if "range_error" in candidate:
        return dict(stage="duration", scope=scope, ref19=candidate["ref19"],
                    status="unverified", reason="out_of_range", gap="duration_out_of_range",
                    actions=["range_review"], e65=candidate["e65"], deps=candidate["deps"])
    if issue is None:
        return None
    actions = (["N26"] if issue["conflicts"] else []) + (["supplement"] if issue["missing"] else [])
    return dict(stage="rules", scope=scope, ref19=candidate["ref19"], actions=actions,
                **{k: deepcopy(issue[k]) for k in ("status", "conflicts", "missing", "e65", "deps")})


def issue_current(issue, c, root, key, *, use_at=None):
    """由受托方提供当次已验批次和预期范围，旧待办不得自行声明仍然有效。"""
    try:
        current = route_issue(c, root, key, use_at=use_at)
        return current is not None and digest(issue) == digest(current)
    except (KeyError, TypeError, ValueError, AttributeError, IndexError):
        return False


def reconcile(rule_ms, elapsed_ms, wait_ms, same=True):
    if same is not True or not all(natural(v) for v in (rule_ms, elapsed_ms, wait_ms)):
        return "unverified"
    return "consistent" if elapsed_ms == rule_ms + wait_ms else "conflict"


def original_record(c, name, doc):
    """仅限 C 课堂文档格式。反算记录，防止保持证据不变只改编辑摘要。"""
    own = [c["links65"][k] for k in doc["e65"]
           if c["records19"][c["links65"][k]["source"]]["origin"] == name]
    require(len(own) == 1, "document owner")
    a = own[0]
    record = c["records19"][a["source"]]
    expected = {"bulletin": "statement", "translation": "translation", "match": "observation",
                "correction": "suggestion"}
    require(doc["nature"] == a["nature"] == expected[name]
            and doc["root"] == ("bulletin" if name == "translation" else name), "basis")
    raw = dict(build=record["build"], where=a["locator"], language={
        "match": "und", "bulletin": "en", "correction": "zh", "translation": "zh"}[name])
    body = doc["body"]
    if name == "match":
        raw.update({k: a[k] for k in ("observed_ms", "known_ms", "track", "view", "precision_ms",
                                       "match_id", "generation")})
        total, wait, work = body["total_ms"], body["wait_ms"], body["work_ms"]
        require(set(body) == {"total_ms", "wait_ms", "work_ms"} and natural(total)
                and total <= raw["observed_ms"], "observation")
        raw["queued_ms"] = raw["observed_ms"] - total
        if wait is not None or work is not None:
            require(natural(wait) and natural(work) and work + wait == total, "elapsed")
            raw["started_ms"] = raw["queued_ms"] + wait
        elif digest(raw) != a["source_digest"]:
            raw["started_ms"] = None
    else:
        require(type(body.get("text")) is str and set(body) == {"text"}, "citation")
        raw["text"] = body["text"]
        if name == "translation":
            parent, = c["documents"]["bulletin"]["e65"]
            require(parent in doc["e65"], "translation")
            raw["original_digest"] = c["links65"][parent]["source_digest"]
    require(digest(raw) == a["source_digest"] == record["source_hash"], "source mismatch")


def _can_read(c, names, at):
    """选取时的完整性由 check_c 核，此处只查本次必需的来源。"""
    allowed = compiler()["allowed"]
    return (c["purpose"] == "wiki" and natural(at) and at >= c["clock"]
            and all(allowed(c["grants"].get(k), k, at, "wiki") for k in set(names) | {"actor"}))


def inspect_case(c, same=True, *, use_at=None):
    """仅核当次可读的独立冲突。此入口不签发异议单。"""
    at = c["clock"] if use_at is None else use_at
    return _inspect(c, propose(c).get(U), at, same)


def _inspect(c, rule, at, same=True):
    if not rule or not _can_read(c, rule["grants"], at):
        return {"state": "unavailable"}
    registration = drill()["registration"]
    cutoff = drill()["editor"]["cutoff_ms"]
    docs = {k: v for k, v in c["documents"].items()
            if _can_read(c, {k, v["root"]}, at)}
    same_window = c["cutoff"] == cutoff and c["purpose"] == "wiki"
    # 另一截止有权读到的结果不进入本单，连原文定位也不带过来。
    if not same_window:
        docs = {k: v for k, v in docs.items() if k != "match"}
    support, roots, links = [], set(), []
    located = {}
    for name in ("bulletin", "translation", "match", "correction"):
        if name in docs:
            doc = docs[name]
            evidence(c, doc["e65"], doc["deps"])
            original_record(c, name, doc)
            support.extend(doc["e65"])
            links.extend(doc["deps"])
            roots.add(doc["root"])
            for ref in doc["e65"]:
                anchor = c["links65"][ref]
                domain = c["records19"][anchor["source"]]["origin"]
                located[domain] = anchor["locator"]
    origin = None
    obs = docs.get("match")
    # O9 合法空查只绑定受托读取，不产生观察 65。无权和不同截止均不取该边。
    if not obs and same_window and _can_read(c, {"match"}, at):
        links.extend(k for k, e in c["links66"].items() if e["consumer"] == "match")
    if same is True and obs and len(obs["e65"]) == 1:
        ref = obs["e65"][0]
        anchor = c["links65"][ref]
        record = c["records19"][anchor["source"]]
        if (record["origin"] == "match" and record["build"] == rule["build"]
                and all(type(anchor.get(k)) is type(v) and anchor[k] == v
                        for k, v in registration["case"].items())
                and natural(anchor["observed_ms"]) and natural(anchor["known_ms"])
                and anchor["observed_ms"] <= anchor["known_ms"] <= cutoff
                and all(c["links66"][d]["consumer"] == "match" and
                        c["links66"][d]["window"] == [0, cutoff + 1] for d in obs["deps"])):
            origin = dict(e65=ref, evidence=deepcopy(anchor), window=registration["window"],
                          cutoff_ms=cutoff, package=registration["package"], field=registration["field"])
    actual = docs.get("match", {}).get("body", {})
    total, wait = actual.get("total_ms"), actual.get("wait_ms")
    state = reconcile(rule["value"], total, wait, origin is not None)
    if rule["status"] == "conflict":
        state = "conflict"
    statement = "unverified"
    text = docs.get("bulletin", {}).get("body", {}).get("text", "")
    number = re.fullmatch(r"U duration is ([0-9]{1,15}) s in standard only\.", text)
    if (number and rule["value"] is not None
            and located.get("bulletin") == registration["selection"]["bulletin"]):
        statement = "consistent" if int(number[1]) * 1000 == rule["value"] else "conflict"
    issue = docs.get("correction", {}).get("body", {}).get("text")
    wording = docs.get("translation", {}).get("body", {}).get("text")
    matched = (origin is not None and located.get("correction") == registration["selection"]["correction"]
               and ("translation" not in docs or
                    located.get("translation") == registration["selection"]["translation"]))
    confirmed = (matched and issue == "我测得 3 秒，建议核实是否含排队。" and total == 3000
                 and wording in (None, "标准包中 U 耗时 2 秒。"))
    return dict(state=state, statement=statement, ticket=confirmed, matched=matched, origin=origin,
                rule=rule["ref19"], total=total, wait=wait,
                origins=sorted(roots), e65=sorted(set(support)), deps=sorted(set(links)))


def quantified(values, kind="all", complete=True):
    """非空集合；None 表示未知。可知反例/见证优先。"""
    require(kind in ("all", "exists") and type(complete) is bool
            and all(v is None or type(v) is bool for v in values), "logic")
    witness = kind == "exists"
    if witness in values:
        return witness
    if values and complete and None not in values:
        return not witness
    return None


def ferry_counts(values):
    out = {v: sorted(k for k in values if values[k] == v) for v in ("yes", "no", "unknown")}
    yes, no, missing = (len(out[k]) for k in ("yes", "no", "unknown"))
    require(yes + no + missing == len(values), "classification")
    return dict(out, ratio=[yes, yes + no], bounds=[yes, yes + missing, len(values)])


def ferry_claim(rows, mode):
    """反证只看同一机会，不能用一局内的另一次到场填空。"""
    labels = {k: r[mode] for k, r in rows.items() if r["eligible"]}
    groups = defaultdict(set)
    for key, label in labels.items():
        groups[rows[key]["match"]].add(label)
    games = {k: "yes" if "yes" in a else "no" if a == {"no"} else "unknown"
             for k, a in groups.items()}
    for row in rows.values():
        if row["eligible"] is None and games.get(row["match"]) == "no":
            games[row["match"]] = "unknown"
    ends = {k: rows[k]["on_time"] for k in labels if labels[k] == "yes"}
    failed = sorted(k for k, v in ends.items() if v is False)
    converse = sorted(k for k, v in labels.items() if v == "no" and rows[k]["on_time"] is True)
    risks = sorted(k for k, v in labels.items() if v == "unknown" and rows[k]["on_time"] is not True)
    # 资格不明不进入样本；仍可能影响全称的窗，不能由其余窗口代为证明。
    unresolved = any(r["eligible"] is None and r["original"] != "no"
                     and r["on_time"] is not True for r in rows.values())
    return dict(windows=ferry_counts(labels), games=ferry_counts(games), outcomes=ends,
                counter=failed, converse_counter=converse, possible_counter=risks,
                universal=quantified(list(ends.values()), complete=not risks and not unresolved),
                uninterrupted_counter=[k for k in failed if rows[k]["interrupted"] is False])


def _classroom_ledger():
    """离线原调用账与结果分存。不接受随结果提交的自报摘要。"""
    class Receipt:
        pass

    class Result(dict):
        __slots__ = ("receipt",)

    ledger = WeakKeyDictionary()

    def issue(**data):
        obj = Result(data)
        obj.receipt = Receipt()
        ledger[obj.receipt] = digest(data)
        return obj

    def known(obj):
        return (type(obj) is Result and type(getattr(obj, "receipt", None)) is Receipt
                and ledger.get(obj.receipt) == digest(obj))

    return issue, known


_ferry_result, _known_ferry = _classroom_ledger()


def ferry(extra_ms=0, targets=None, *, evidence=True, exact=None, same=True, withdrawn=(), epoch=1):
    """仅复算指定七窗。相对每窗自己的截止为零，补入时点和区间都是合成练习。"""
    require(natural(extra_ms) and natural(epoch) and epoch and type(evidence) is bool
            and type(same) is bool and (exact is None or type(exact) is dict), "ferry inputs")
    require(isinstance(withdrawn, (str, list, tuple, set, frozenset))
            and (targets is None or isinstance(targets, (list, tuple, set, frozenset))), "selection")
    hidden = [withdrawn] if isinstance(withdrawn, str) else list(withdrawn)
    require(all(type(x) is str for x in hidden) and len(hidden) == len(set(hidden)), "withdrawal")
    hidden = set(hidden)
    if hidden & {"actor", "rules", "table"}:
        return _ferry_result(status="unavailable")
    if not same:
        return _ferry_result(status="reopen")
    root = HERE.parents[2] / "outputs/design-pilot/kpx-01"
    base = root / "12/0002/out"
    fixture = (base / "fixture.json").read_bytes()
    table = (base / "opportunities.csv").read_bytes()
    refs = dict(rule=sha256(fixture).hexdigest(), table=sha256(table).hexdigest())
    require(refs["rule"] == "25efa425ae165b5924f3b6a0885d1a8a3cd6e89f33dc892d6ad39dde6bb9a935"
            and refs["table"] == "50a8863cbe1de1bcb904e770f4a0e2b92bafecffcd6fc736162a6dff40774866",
            "different question")
    if evidence and "V1" not in hidden:
        source = (root / "source/docs/architecture/cross-match/cases.md").read_bytes()
        refs["V1"] = sha256(source).hexdigest()
        require(refs["V1"] == "89fcfea9c965d0f14dc534a169702e9e2e5a6818ad116ac5ff59dc5db614d23f"
                and "采用指在安全时段内经外路启动" in source.decode().splitlines()[6], "protocol")
    raw = json.loads(fixture)
    cost = travel(raw["layouts"]["G1"]["outer_u"], raw["rules"])
    require(cost is not None, "duration")
    entries = list(csv.DictReader(table.decode("utf-8-sig").splitlines()))
    keyed = {r["match"] + "/" + r["opportunity"]: r for r in entries}
    ids = set(keyed)
    require(len(entries) == len(ids) == 7, "opportunities")
    valid = {role + ":" + key for role in ("selection", "time", "arrival") for key in ids}
    require(hidden <= valid | {"V1"}, "unknown grant")
    scope = sorted(ids) if targets is None else list(targets)
    require(all(type(k) is str for k in scope) and len(scope) == len(set(scope))
            and set(scope) <= ids and set(exact or {}) <= ids, "targets")
    for key in sorted(exact or {}):
        if "time:" + key not in hidden:
            require("V1" in refs and "selection:" + key not in hidden, "supplement without authority")
            require(keyed[key]["adopt"] == "yes", "wrong scope for supplement")
    request = dict(question="R-FERRY", version="V1", route="G1/standard/outer", epoch=epoch,
                   targets=sorted(scope), extra_ms=extra_ms, evidence=evidence, same=same,
                   withdrawn=sorted(hidden), sources=refs, treatment="after launch once")
    rows = {}
    for line, (key, src) in enumerate(keyed.items(), 2):
        ready = int(src["ready_rel_s"]) * 1000
        require(src["build"] == "G1" and src["study"] == "R-FERRY" and ready <= -cost
                and int(src["outer_s"]) * 1000 == cost, "original conditions")
        duration = cost + (extra_ms if key in scope else 0)
        limit = -duration if positive(duration) else None
        eligible = ready <= limit if limit is not None else None
        permit = "V1" in refs and "selection:" + key not in hidden
        tag = src["adopt"] if permit else "unknown"
        endpoint = src["arrive_rel_s"] if "arrival:" + key not in hidden else ""
        observed = int(endpoint) * 1000 if endpoint else None
        interruption = True if observed is not None and src["reason"] == "interrupted" else None
        interval = [ready, -cost] if tag == "yes" else None
        revised = tag
        note = "classification" if permit else "no evidence"
        supplement = None
        supplied = "time:" + key not in hidden and key in (exact or {})
        if tag == "yes":
            if supplied:
                item = exact[key]
                point = type(item) is int
                pair = [item, item] if point else item
                require(type(pair) is list and len(pair) == 2
                        and all(type(x) is int for x in pair) and pair[0] <= pair[1], "time proof")
                require(ready <= pair[0] <= pair[1] <= -cost, "conflict: original window")
                if eligible:
                    supplement = deepcopy(item)
                    interval = list(pair)
                    note = "point" if point else "interval"
            elif eligible and "time:" + key in hidden:
                note = "time denied"
            if eligible:
                revised = "yes" if interval[1] <= limit else "no" if interval[0] > limit else "unknown"
        rows[key] = dict(match=src["match"], line=line, ready_ms=ready, original_ms=-cost,
                         latest_ms=limit, eligible=eligible, margin_ms=limit-ready if limit is not None else None,
                         frozen=tag if eligible else None, timely=revised if eligible else None,
                         interval_ms=interval if eligible else None, supplement=supplement, proof=note,
                         arrived_ms=observed, on_time=observed <= 0 if observed is not None else None,
                         interrupted=interruption)
        if eligible is None:
            rows[key].update(gap="duration_out_of_range", original=tag)
    unknown = [k for k, r in rows.items() if r["eligible"] is None]
    return _ferry_result(status="review", request=request, rows=rows,
                         frozen=ferry_claim(rows, "frozen"), timely=ferry_claim(rows, "timely"),
                         **({"unknown_eligibility": unknown} if unknown else {}))


def ferry_offer(result, mode="timely"):
    """给 11 的受托校对件，征集反证或缺件。两题用不同谓词和取件边。"""
    require(_known_ferry(result) and result.get("status") == "review"
            and mode in ("timely", "frozen"), "no receipt")
    query = deepcopy(result["request"])
    query["mode"] = mode
    if mode == "frozen":
        query["withdrawn"] = [k for k in query["withdrawn"] if not k.startswith("time:")]
    traces = {}
    for key, row in result["rows"].items():
        # 原选择证据只覆盖原闭窗；下层的窄窗是新谓词，不代替原窗。
        first, stop = row["ready_ms"], row["original_ms"]
        entry = dict(key=key, port="R-FERRY", mode=mode, line=row["line"],
                     selector=[query["route"], key, mode], epoch=query["epoch"],
                     clock="relative-D-ms", window=[first, stop+1], latest_ms=row["latest_ms"],
                     margin_ms=row["margin_ms"], eligible=row["eligible"], label=row[mode],
                     arrived_ms=row["arrived_ms"], interrupted=row["interrupted"],
                     selection="denied" if row["proof"] == "no evidence" else "V1")
        if row["eligible"] is None:
            entry.update(gap=row["gap"], original=row["original"])
        if row["eligible"]:
            entry["test_window"] = [first, row["latest_ms"]+1]
            entry["original"] = row["frozen"]
            if mode == "timely":
                entry.update(proof=row["proof"], start_interval=deepcopy(row["interval_ms"]))
                item = row["supplement"]
                if row["frozen"] == "yes":
                    allowed = row["proof"] != "time denied"
                    entry["start_scan"] = dict(
                        scope=[key, "same-outer-start"], window=[first, stop+1],
                        role=("rights" if not allowed else "raw" if item is not None else "negative"),
                        hits=(None if not allowed else int(item is not None)),
                        input=digest([key, mode, query["epoch"], allowed, item]))
                if item is not None:
                    pair = [item, item] if type(item) is int else item
                    entry.update(time_window=[pair[0], pair[1]+1], point_ms=item if type(item) is int else None)
        traces[key] = dict(entry, fingerprint=digest([query, entry]))
    review = deepcopy(result[mode])
    disposition = ("counterexample" if review["counter"] else
                   "pending" if review["universal"] is None else "limited")
    body = dict(scope=query, reads=traces, claim=review, status=disposition,
                purpose="internal-review", effect="proposal_only")
    if "unknown_eligibility" in result:
        body["unknown_eligibility"] = list(result["unknown_eligibility"])
    return dict(body, ticket="R-FERRY/" + digest(body))


def ferry_current(offer, result):
    """result 是当前可信选取，不能把旧件自证为当前。"""
    try:
        return digest(offer) == digest(ferry_offer(result, offer["scope"]["mode"]))
    except (ValueError, KeyError, TypeError):
        return False


def intersection(left, right):
    """课堂有限域仅讨论同一谓词、逐构建可拆的正反全称。"""
    if any(x.get("quantifier") != "all" or type(x.get("polarity")) is not bool
           or not x.get("builds") or not x.get("evidence") or not all(x["evidence"])
           or not all(isinstance(k, str) and k for k in x["builds"])
           or len(set(x["builds"])) != len(x["builds"])
           or len(x["evidence"]) != len(x["builds"]) for x in [left, right]):
        return None
    if left["predicate"] != right["predicate"]:
        return None
    by = lambda x: dict(zip(x["builds"], x["evidence"], strict=True))
    a, b = by(left), by(right)
    same = left["polarity"] == right["polarity"]
    return {k: dict(proof=[x[k] for x in [a, b] if k in x],
                    state=("shared" if same else "conflict") if k in a and k in b else "separate")
            for k in sorted(a.keys() | b.keys())}


@lru_cache(None)
def baseline():
    """题库冻结的 d0。不得从正在审查的可变批次推断原单。"""
    source = compiler()
    return propose(source["derive"](source["sample"]()))[U]["ref19"]


ATTACHMENTS = frozenset({"match", "bulletin", "correction"})


def _review_names(c, item):
    # C 仅在有效译文与原文一起就绪时给出 translation，本题审查会实际用它。
    names = set(item["grants"]) | ATTACHMENTS | {"actor"}
    if "translation" in c["documents"]:
        names.add("translation")
    return names


def evidence_set(c, item, audit, use_at=None):
    """有取用边的证据核明细，无正文的必要附件另外逐项核本次权限。"""
    reader = compiler()
    at = c["clock"] if use_at is None else use_at
    require(_can_read(c, _review_names(c, item), at), "unavailable")
    pack = reader["details"](c, item["e65"] + audit["e65"], item["deps"] + audit["deps"])
    require(reader["check_details"](pack, "wiki", at), "scope")
    return pack


def _review(c, at):
    """重开、回验与送审共用。先核全部必要许可，再读正文及空查凭据。"""
    item = propose(c).get(U)
    require(item is not None, "unavailable")
    names = _review_names(c, item)
    require(_can_read(c, names, at), "unavailable")
    editor = drill()["editor"]
    require(c["cutoff"] == editor["cutoff_ms"], "wrong window")
    audit = _inspect(c, item, at)
    proof = evidence_set(c, item, audit, at)
    # 负查含原 19 和 66。已取得的导出集内缺正文只记缺项与许可，不编造 65 或读边。
    required = {k: dict(grant=c["grants"][k], stamp=c["stamps"].get(k),
                        gap=c["gaps"].get(k)) for k in sorted(names)}
    generations = {k: v["grant"]["generation"] for k, v in required.items()}
    seal = digest([editor, item["ref19"], audit, proof, required])
    ticket = dict(editor, baseline=item["ref19"], grants=generations, ticket="new/" + seal)
    return ticket, item, audit, proof


def renew(c, *, use_at=None):
    """另受理一份当前允许的异议。可待补，不授予发布权。"""
    return _review(c, c["clock"] if use_at is None else use_at)[0]


def correction(c, editor, reviewer, prior, *, same=True, use_at=None):
    """课堂内的 N26 拟稿及送审资格，绝不产生发布许可。"""
    original = editor.get("baseline") == "d0"
    register = drill()["registration"]
    grants = ({k: register["generation"] for k in register["rights"]} if original
              else editor.get("grants", {}))
    at = c["clock"] if use_at is None else use_at
    if (not isinstance(grants, dict) or not grants or not _can_read(c, grants, at)
            or any(not natural(generation) or c["grants"][k]["generation"] != generation
                   for k, generation in grants.items())):
        return "unavailable"
    if c["cutoff"] != drill()["editor"]["cutoff_ms"]:
        return "pending" if original else "stale"
    try:
        opened, _, data, _ = _review(c, at)
    except ValueError:
        return "unavailable"
    expected = drill()["editor"] if original else opened
    if (prior != editor["baseline"] or digest(editor) != digest(expected)
            or data["rule"] != (baseline() if original else editor["baseline"])):
        return "stale"
    if same is not True or not data["matched"]:
        return "pending"
    if "conflict" in (data["state"], data["statement"]):
        return "restrict"
    if original and "translation" not in c["documents"]:
        # d0 已使用 T8。原单缺件不能直接澄清，另单才可改取新批的实际材料。
        return "pending"
    if data["state"] != "consistent" or data["statement"] != "consistent" or not data["ticket"]:
        return "pending"
    if reviewer != "Lee" or reviewer == editor["author"]:
        return "review_required"
    return "clarify_only"


def stream():
    return {"next": 1, "seen": {}, "stops": {}, "denied": set(),
            "head": None, "visible": None, "decisions": {}}


def submission(c, seq, prev, *, use_at=None):
    """仅有练习中另锁的 U 候选送审操作；交接不是 Wiki 发布。"""
    ticket, x, audit, proof = _review(c, c["clock"] if use_at is None else use_at)
    require(audit["state"] == audit["statement"] == "consistent" and audit["ticket"], "unresolved")
    grants = proof["grants"]
    require(x["status"] == "candidate" and c["purpose"] == "wiki"
            and all("teach" in a["operations"] for a in grants.values()), "scope")
    return dict(schema=1, stream="class/U.duration", event=f"D/{seq}", seq=seq, prev=prev,
                op="submit", scope=["G1", "standard", "wiki", "teach"],
                ref=x["ref19"], path="/value", body=x["fingerprint"],
                support=x["e65"], against=[], deps=x["deps"],
                review=digest(audit), review_reads=audit["deps"],
                ticket=ticket["ticket"], selection=c["clock"], proof=digest(proof),
                observation=audit["origin"],
                generations={k: v["generation"] for k, v in grants.items()})


def stop(seq, prev):
    return dict(schema=1, stream="class/U.duration", event=f"D/{seq}", seq=seq, prev=prev,
                op="stop", through=seq - 1)


def receive(log, event, c, *, use_at=None):
    """本例仅收已验发件方的内部事件。序号缺口先封锁，不提前承认前序。"""
    n = event["seq"]
    require(natural(n) and n > 0, "seq")
    is_stop = event["op"] == "stop"
    stamp = digest(event)
    recorded = log["seen"].get(n) or log["stops"].get(n)
    if recorded and recorded != stamp:
        return "isolate"
    if is_stop:
        require(digest(stop(n, event["prev"])) == stamp, "stop")
        log["stops"][n] = stamp
        if not log["head"] or log["head"]["seq"] <= n:
            log["visible"] = None
    fence = max(log["stops"], default=0)
    if not is_stop and n <= fence:
        if n in log["seen"]:
            return "blocked"
        # 封锁前遗漏项只补已验证的摘要，不重取或存储被撤原文。
        if n != log["next"]:
            return "gap"
    if n in log["seen"]:
        if is_stop:
            return "stopped"
        if not valid_head(log, c, use_at=use_at) or log["head"]["seq"] != n:
            return "blocked"
        return "received"
    if n != log["next"]:
        return "gap"
    if event["prev"] != log["seen"].get(n - 1):
        return "isolate"
    if not is_stop and n > fence:
        if not current(event, c, use_at=use_at):
            return "blocked"
        log["head"] = deepcopy(event)
        log["visible"] = None
    log["seen"][n] = stamp
    log["next"] += 1
    return "stopped" if is_stop else "blocked" if n <= fence else "received"


def current(event, c, *, use_at=None):
    try:
        return digest(submission(c, event["seq"], event["prev"], use_at=use_at)) == digest(event)
    except (ValueError, KeyError, TypeError, AttributeError):
        return False


def valid_head(log, c, *, use_at=None):
    event = log["head"]
    if (not event or event["seq"] in log["denied"]
            or event["seq"] <= max(log["stops"], default=0) or not current(event, c, use_at=use_at)):
        if event:
            log["denied"].add(event["seq"])
        log["visible"] = None
        return False
    return True


def judgment(event, number, verdict):
    """题内模拟独立审议登记。44/terms 为获准教学定位，非真实知识记录。"""
    require(natural(number) and number and verdict in ("limit", "withdraw", "reject", "pending"),
            "decision")
    return decision(event["event"], digest(event), number, verdict)


def decision(event_id, event_hash, number, verdict):
    """单一受托流。独立回执可在未收到原单时验证和封锁。"""
    require(isinstance(event_id, str) and re.fullmatch(r"D/[1-9][0-9]{0,18}", event_id)
            and natural(int(event_id[2:])) and isinstance(event_hash, str)
            and re.fullmatch("[0-9a-f]{64}", event_hash)
            and natural(number) and number and verdict in ("limit", "withdraw", "reject", "pending"),
            "invalid decision")
    return dict(stream="class/U.duration", event=event_id, hash=event_hash, no=number,
                decision=f"N27/{event_id[2:]}/{number}@1", reviewer="Lee",
                scope=["G1", "standard", "wiki", "teach"], path="/value", verdict=verdict,
                knowledge=["44/terms@1"] if verdict == "limit" else [],
                reason="conditional definition" if verdict == "limit" else "hold")


def resolve(log, reply, c, authority, *, use_at=None):
    """authority 由独立受托目录另取，不能信发件内自报的决定。"""
    try:
        n, verdict = reply["no"], reply["verdict"]
        stamp = digest(reply)
        if stamp != digest(authority) or stamp != digest(
                decision(reply["event"], reply["hash"], n, verdict)):
            return "isolate"
    except (KeyError, ValueError, TypeError):
        return "isolate"
    address = "/".join((reply["stream"], reply["event"], reply["hash"]))
    decisions = log["decisions"].setdefault(address, {"accepted": {}, "inbox": {}})
    inbox, accepted = decisions["inbox"], decisions["accepted"]
    clash = n in inbox and inbox[n] != stamp
    # Even a trusted conflicting disposition that removes access must close reads immediately.
    inbox.setdefault(n, stamp)
    if verdict != "limit" or clash:
        decisions["fence"] = max(n, decisions.get("fence", 0))
    event = log["head"]
    same = event and reply["event"] == event["event"] and reply["hash"] == digest(event)
    if same and "fence" in decisions:
        log["visible"] = None
    if clash:
        return "isolate"
    if not valid_head(log, c, use_at=use_at):
        return "blocked"
    if not same:
        return "stale"
    if n in accepted:
        return "duplicate"
    if n != 1 + max(accepted, default=0):
        return "gap"
    accepted[n] = stamp
    if "fence" in decisions:
        return "blocked"
    log["visible"] = dict(ref=reply["knowledge"][0], path=reply["path"],
                          scope=reply["scope"].copy(), origin=event["ref"])
    return "limited"


def projection(log, c, *, use_at=None):
    if not valid_head(log, c, use_at=use_at) or not log["visible"]:
        return None
    return deepcopy(log["visible"])


def simulate_exchange(c):
    e1 = submission(c, 1, None)
    e2 = stop(2, digest(e1))
    d1 = judgment(e1, 1, "limit")
    log = stream()
    a = receive(log, e1, c)
    b = resolve(log, d1, c, d1)
    first = projection(log, c)
    s = receive(log, e2, c)
    late = resolve(log, d1, c, d1)
    return [a, b, first, s, late, projection(log, c)]


def packet(material, now, epoch, tier="E3"):
    """单独合成教材。委托最小片段只在本机生成，不实际发送。"""
    grant = material["authorization"]
    require(isinstance(grant.get("tiers"), list) and tier in ("E3", "E4") and tier in grant["tiers"]
            and isinstance(grant.get("operations"), list)
            and natural(now) and natural(epoch) and natural(grant["generation"])
            and natural(grant["expires"]) and grant["generation"] == epoch < 2**31
            and now < grant["expires"] and {"read", "derive", "delegate"} <= set(grant["operations"]),
            "not delegated")
    row = material["row"]
    excerpt = {k: deepcopy(row[k]) for k in ["original", "unit", "build", "language", "span"]}
    registered = drill()["ambiguous"]
    require(all(digest(v) == digest(registered["row"][k]) for k, v in excerpt.items())
            and digest(material["task"]) == digest(registered["task"]), "out of scope")
    return dict(anchor="p", task=deepcopy(material["task"]), **excerpt)


def filter_reply(sent, reply, *, material=None, now=0, epoch=2, tier="E3"):
    """验这段歧义文本的有限词典、定位与分歧，不能自动判定何时生效。"""
    try:
        material = drill()["ambiguous"] if material is None else material
        require(digest(sent) == digest(packet(material, now, epoch, tier)), "outdated")
        require(type(reply) is dict and set(reply) == {
                    "mode", "anchor", "subject", "clauses", "alternatives", "need"}
                and reply["mode"] == "suggest" and reply["anchor"] == sent["anchor"]
                and reply["subject"] == sent["unit"] and type(reply["clauses"]) is list
                and len(reply["clauses"]) == 2,
                "model scope")
        require(all(type(reply[k]) is list and all(type(v) is str for v in reply[k])
                    for k in ("alternatives", "need"))
                and sorted(reply["alternatives"]) == ["completed", "effective", "started"]
                and sorted(reply["need"]) == ["activation", "cost", "counterexample"], "missing")
        for item, (text, verb, target, allowed) in zip(reply["clauses"], [
            ("升级后仅建筑受影响", "modify", "building", reply["alternatives"]),
            ("宜提前研究", "recommend", "research", ["unknown"])
        ], strict=True):
            require(type(item) is dict and type(item.get("span")) is list, "span")
            start, end = item["span"]
            require(set(item) == {"span", "verb", "target", "condition", "polarity"}
                    and natural(start) and natural(end) and end <= sent["span"][1]
                    and sent["original"][start:end] == text and item["verb"] == verb
                    and item["target"] == target and item["condition"] in allowed
                    and item["polarity"] is True, "citation")
    except (ValueError, TypeError, KeyError, IndexError):
        return "quarantine"
    return "proposal_only"


def select(panel, *, high=False, disputed=False, cap=12):
    """已判有歧义且准许委托。E4 仅限高影响且仍有分歧时复核。"""
    if not panel or not natural(cap) or type(high) is not bool or type(disputed) is not bool:
        return "human"
    ref = panel.get("tasks", [])
    n = len(ref)
    approved = drill()["panel"]
    if (n != 6 or len(set(panel.get("roles", []))) < 2 or len(set(panel.get("cases", []))) != 6
            or set(panel.get("cells", [])) != {"effect","advice","gap","exception","negative","rights"}
            or any(panel.get(k) != approved[k] for k in ("cases", "tasks", "cells", "roles"))):
        return "human"
    options = []
    for name, attempt in panel.get("responses", {}).items():
        if name not in ("small", "fast", "large"):
            continue
        if (name == "large") != (high and disputed):
            continue
        elapsed, cost = attempt["elapsed"], attempt["cost"]
        if (attempt["tags"] != ref or attempt["errors"] or not natural(cost) or cost > cap
                or len(elapsed) != n or not all(natural(t) for t in elapsed)):
            continue
        p95 = sorted(elapsed)[(95 * n + 99) // 100 - 1]
        if p95 <= 400:
            options.append((cost, p95, name))
    return min(options)[2] if options else "human"


def escalate(panel, spent=7, cap=12, *, held=0, high=True, disputed=True, sufficient=True,
             authorized=True):
    """资金占用先扣。没有通行资格时不能再次试 E3 或降低准确率。"""
    if not (all(v is True for v in (high, disputed, sufficient, authorized))
            and all(natural(v) for v in (spent, held, cap))):
        return "human"
    return select(panel, high=True, disputed=True, cap=cap - spent - held)


def price(total_input, cached, output, reasoning):
    # 试算费率：普通输入 2、缓存 1、输出 4。输入含缓存，输出含推理。
    require(all(natural(n) for n in (total_input, cached, output, reasoning))
            and cached <= total_input and reasoning <= output, "token")
    return (total_input - cached) * 2 + cached + 4 * output


def balance(budget):
    """单计费域，四元组凭据。受理未知只维持原预留。"""
    caps = budget["caps"]
    require(caps and all(natural(cap) for cap in caps), "cap")
    held, charges, seen, attempts = {}, {}, {}, set()
    trace, exceptions = [], []
    for key, op, parent, amount in budget["postings"]:
        require(natural(amount) and key and parent, "entry")
        row = (op, parent, amount)
        if key in seen:
            require(seen[key] == row, "amount disputed")
            continue
        seen[key] = row
        if op == "reserve":
            require(parent not in attempts, "same attempt")
            require(not exceptions and sum(charges.values()) + sum(held.values()) + amount <= min(caps),
                    "cap")
            attempts.add(parent)
            held[key] = amount
        elif op in ("failed", "settle"):
            require(parent in held, "bad reservation")
            if amount > held[parent]:
                exceptions.append([key, "over_reserve"])
            del held[parent]  # whole release and final settlement are atomic in this drill
            charges[key] = amount
            if sum(charges.values()) + sum(held.values()) > min(caps):
                exceptions.append([key, "over_cap"])
        elif op == "refund":
            require(parent in charges and charges[parent] >= amount, "over-refund")
            charges[parent] -= amount
        else:
            raise ValueError("entry kind")
        trace.append([key, sum(charges.values()), sum(held.values())])
    net = sum(charges.values())
    roots, rules = len(set(budget["roots"])), len(set(budget["approvals"]))
    return dict(trace=trace, net=net, held=sum(held.values()), exceptions=exceptions,
                per_thousand=None if held or exceptions or not roots else net * 1000 / roots,
                per_rule=None if held or exceptions or not rules else net / rules)


def refused(fn, *args, **kwargs):
    try:
        fn(*args, **kwargs)
    except ValueError:
        return True
    return False


def check_sources(C):
    raw = C["sample"]()
    derive = C["derive"]
    c = derive(raw)
    base = propose(c)
    expected = {U: 2000, V: None, VD: 1000, "G1.outer": 42000, "G1.short": 18000,
                "G2.outer": 50000, "G2.short": 18000}
    assert {k: v["value"] for k, v in base.items()} == expected
    assert all(verify(v, c) for v in base.values())
    assert base[U]["roots"] == ["alpha", "beta"] and len(base[U]["e65"]) == 3
    assert {c["links65"][r]["locator"] for r in base[U]["e65"]} == {
        "row/1/1", "row/3/1", "row/4/1"}
    assert base[V]["status"] == "conflict"
    clean = derive(raw, ["alpha"])
    assert propose(clean)[U]["roots"] == ["beta"] and not verify(base[U], clean)
    for name in ["beta", "gamma"]:
        assert propose(derive(raw, [name]))[V]["status"] == "unverified"
    assert V not in propose(derive(raw, ["beta", "gamma"]))
    assert U not in propose(derive(raw, ["alpha", "beta"]))
    flagged = deepcopy(raw)
    flagged["holds"][U] = "N26-review"
    assert propose(derive(flagged))[U]["status"] == "unverified"
    changed = deepcopy(raw)
    changed["intake"][3]["payload"] = "U:duration:2001:ms|V:power:5:hp"
    assert propose(derive(changed))[U]["status"] == "conflict"
    assert propose(derive(changed, ["alpha"]))[U]["status"] == "unverified"
    for index in range(4):
        bad = deepcopy(c)
        if index == 0:
            bad["routes"]["M"]["G1.outer"]["distance"] = 1
        elif index == 1:
            bad["fields"][0]["deps"] = bad["fields"][0]["deps"][:1]
        elif index == 2:
            bad["fields"].pop(3)
        else:
            bad["routes"]["M"]["G2.short"]["rules"]["speed_u_per_s"] = 3
        assert refused(propose, bad)
        bad["digest"] = digest({k: v for k, v in bad.items() if k != "digest"})
        assert refused(propose, bad)
    for root in ["M", "I"]:
        part = propose(derive(raw, [root + ".R"]), root)["G1.outer"]
        assert part["distance"] == 84 and part["value"] is None
    withdraw = propose(derive(raw, ["M.G2.outer"]))
    assert withdraw == {k: v for k, v in base.items() if k != "G2.outer"}
    gone = derive(raw, ["M"])
    assert not ROUTES.intersection(propose(gone))
    new = propose(gone, "I")["G1.outer"]
    assert new["value"] == 42000 and new["ref19"] != base["G1.outer"]["ref19"]
    for t in (6000, 6001):
        fork = deepcopy(raw)
        # Separate preparation experiment. The book selector case is independently tested in 12E.
        fork["M"]["rules"]["preparation_ms"] = t
        result = propose(derive(fork))["G1.outer"]
        assert result["value"] == 42000 + t
        assert (result["value"] <= 48000) == (t == 6000)
    print("C→D 七项", expected, "V 冲突；同值换证重核，四类坏件前后各拒一次。")
    return c, clean


def check_distance(C):
    """原件冲突、原件待补、规则待审、派生越界不可互相替代。"""
    high, key = 2**63 - 1, "G1.outer"
    sample, derive = C["sample"], C["derive"]
    rules = sample()["M"]["rules"]
    for bad in (True, False, -1, 0, high+1, 1.0, "1", None):
        assert refused(travel, bad, rules) and refused(travel, bad, None)
        assert refused(travel, 84, dict(rules, speed_u_per_s=bad))
    assert travel(high, dict(rules, speed_u_per_s=high)) == 1000
    assert travel(1, dict(rules, speed_u_per_s=high, preparation_ms=high-1)) == high
    assert travel(1, dict(rules, speed_u_per_s=high, preparation_ms=high)) is None
    clean = derive(sample())
    for family in ("I", "M"):
        common, name = family+".R", family+"."+key
        for token, why in ((0, "wrong_value"), (True, "wrong_type"), (None, "null"), ("omit", "absent")):
            raw = sample()
            raw[family]["rules"]["party"] = 3
            del raw[family]["rules"]["speed_u_per_s"]
            table = raw[family]["layouts"]["G1"]
            if token == "omit":
                del table["outer_u"]
            else:
                table["outer_u"] = token
            raw["grants"][common]["revoked_at"] = 31
            raw["grants"][name]["revoked_at"] = 32
            c = derive(raw)
            assert key not in propose(c, family)
            task = route_issue(c, family, key)
            assert task["stage"] == "distance" and task["reason"] == why
            assert task["locator"] == task["target"] == "/layouts/G1/outer_u"
            assert task["actions"] == (["supplement"] if why in ("null", "absent") else ["N26"])
            assert len(task["e65"]) == int(why != "absent")
            reads = [c["links66"][dep] for dep in task["deps"]]
            assert all(e["consumer"] == name and e["input"] != common for e in reads)
            assert issue_current(task, c, family, key, use_at=31)
            assert not issue_current(task, c, family, key, use_at=32)
            assert not issue_current(dict(task, reason="other"), c, family, key)
            assert not issue_current(task, derive(raw, {name}), family, key)
            assert not issue_current(task, clean, family, key)
            # 距离恢复后才有资格看规则原件。错人数与缺速两项此时才交不同处置。
            table["outer_u"] = 84
            corrected = derive(raw)
            rules_task = route_issue(corrected, family, key)
            assert rules_task["stage"] == "rules" and rules_task["actions"] == ["N26", "supplement"]
            assert not issue_current(task, corrected, family, key)
            assert not issue_current(rules_task, corrected, family, key, use_at=31)
        raw = sample()
        raw[family]["layouts"]["G1"]["outer_u"] = high
        raw["grants"][common]["retain_until"] = 31
        c = derive(raw)
        candidate = propose(c, family)[key]
        assert verify(candidate, c) and candidate["distance"] == high
        assert candidate["range_error"] == "duration_ms" and candidate["value"] is None
        assert candidate["status"] == "unverified" and "review" not in candidate
        task = route_issue(c, family, key)
        assert task["stage"] == "duration" and task["actions"] == ["range_review"]
        assert task["gap"] == "duration_out_of_range" and not issue_current(task, c, family, key, use_at=31)
        assert propose(derive(raw, {common}), family)[key]["distance"] == high
        forged = dict(candidate, distance=0, status="candidate", value=0)
        unsigned = {k: v for k, v in forged.items() if k not in ("ref19", "fingerprint", "range_error")}
        stamp = digest(unsigned)
        assert not verify(dict(unsigned, fingerprint=stamp, ref19="19/"+stamp+"@1"))
    print("布局问题与规则问题依次复核，查空不造 65，规则到期不撤独立布局。精确中间值与耗时界已核。")


def check_route_issues(C):
    """已取规则才判冲突。补件、裁决、缩权、独立取件和净稿分别核。"""
    key = "G1.outer"
    for root in ("M", "I"):
        for purpose in ("wiki", "analysis"):
            raw = dict(C["sample"](), purpose=purpose)
            base = C["derive"](raw)
            good = propose(base, root)[key]
            assert route_issue(base, root, key) is None and good["value"] == 42000
            current = {}
            for clash, gap in ((True, True), (True, False), (False, True)):
                changed = deepcopy(raw)
                if clash:
                    changed[root]["rules"]["party"] = 3
                if gap:
                    del changed[root]["rules"]["speed_u_per_s"]
                changed["grants"][root + ".R"]["retain_until"] = 31
                c = C["derive"](changed)
                p = propose(c, root)[key]
                current[clash, gap] = p["ref19"]
                issue = route_issue(c, root, key, use_at=30)
                assert issue["scope"] == [root, key, purpose] and issue["ref19"] == p["ref19"]
                assert issue["conflicts"] == ({"party": "wrong_value"} if clash else {})
                assert issue["missing"] == ({"speed_u_per_s": "absent"} if gap else {})
                assert issue["actions"] == (["N26"] if clash else []) + (["supplement"] if gap else [])
                assert p["value"] is p["rules"] is None and p["distance"] == 84
                assert p["status"] == issue["status"] == ("conflict" if clash else "unverified")
                assert all(p[k] == good[k] for k in ("dist65", "distdeps", "distgrants"))
                assert verify(p, c) and not verify(p, base) and not verify(good, c)
                basis, = issue["e65"]
                assert c["links65"][basis]["locator"] == "/rules"
                assert refused(route_issue, c, root, key, use_at=31)
                if clash and gap:
                    for damage in ("cause", "mix", "substitute"):
                        copy = deepcopy(p)
                        if damage == "cause":
                            copy["review"]["missing"].clear()
                        elif damage == "mix":
                            copy["distdeps"].append(issue["deps"][0])
                        else:
                            copy["review"]["raw"]["party"] = 5
                        unsigned = {k: v for k, v in copy.items() if k not in ("ref19", "fingerprint")}
                        copy["fingerprint"] = digest(unsigned)
                        copy["ref19"] = "19/" + copy["fingerprint"] + "@1"
                        assert not verify(copy, c)
                    other = "I" if root == "M" else "M"
                    assert propose(c, other)[key]["value"] == 42000
                    hidden = C["derive"](changed, [root + ".R"])
                    partial = propose(hidden, root)[key]
                    assert route_issue(hidden, root, key) is None and "review" not in partial
                    assert partial["status"] == "unverified" and partial["e65"] == good["dist65"]
                    assert root + ".R" not in partial["grants"]
            assert len(set(current.values())) == 3
    print("两族、两用途分别核相斥、缺项及并存。独立距离、到期、伪改、净件复核。")


def check_editor(C, c):
    raw, derive = C["sample"](), C["derive"]
    x = inspect_case(c)
    assert x["origins"] == ["bulletin", "correction", "match"]
    assert (x["state"], x["total"], x["wait"]) == ("consistent", 3000, 1000)
    assert inspect_case(derive(raw, cutoff=7099))["total"] is None
    assert inspect_case(derive(raw, ["alpha", "beta"])) == {"state": "unavailable"}
    editor = drill()["editor"]
    assert correction(c, editor, "Lee", "d0") == "clarify_only"
    assert correction(c, editor, "Ada", "d0") == "review_required"
    assert correction(c, editor, "Lee", "d1") == "stale"
    assert correction(c, editor, "Lee", "d0", same=False) == "pending"
    raw["documents"]["match"]["started_ms"] = 4000
    assert correction(derive(raw), editor, "Lee", "d0") == "restrict"
    del raw["documents"]["match"]["started_ms"]
    gap = derive(raw)
    assert correction(gap, editor, "Lee", "d0") == "pending"
    assert inspect_case(gap)["total"] == 3000 and inspect_case(gap)["wait"] is None
    s, t = drill()["choices"]
    states = intersection(s, t)
    assert [k for k, v in states.items() if v["state"] == "conflict"] == ["G2"]
    assert intersection(s, dict(t, polarity=True))["G2"]["state"] == "shared"
    assert intersection(s, dict(t, builds=["G2", "G2"])) is None
    assert intersection(s, dict(t, quantifier="exists")) is None
    assert not quantified([True, False]) and not quantified([False, True])
    assert not quantified([None, False], complete=False)
    assert quantified([True, None], "exists") and quantified([True, None]) is None
    assert quantified([], "exists") is None and quantified([]) is None
    assert quantified([True], complete=False) is None and quantified([False], "exists") is False
    print("O9 总时 3000，等待 1000，实启提前 1000 转冲突，删除实启待核。交集", states)


def check_exchange(C, c, clean):
    e1 = submission(c, 1, None)
    d1 = judgment(e1, 1, "limit")
    e2 = stop(2, digest(e1))
    e3 = submission(clean, 3, digest(e2))
    d3 = judgment(e3, 1, "limit")
    log = stream()
    assert receive(log, e1, c) == "received" and projection(log, c) is None
    assert receive(log, e1, c) == "received"
    assert receive(log, dict(e1, path="/all"), c) == "isolate"
    assert resolve(log, dict(d1, reviewer="Ada"), c, d1) == "isolate"
    assert resolve(log, dict(d1, scope=["all"]), c, d1) == "isolate"
    assert resolve(log, d1, c, d1) == "limited"
    assert resolve(log, d1, c, d1) == "duplicate"
    assert projection(log, c)["origin"] == e1["ref"]
    for name in ("alpha", "match", "actor", "bulletin", "correction", "translation"):
        raw = C["sample"]()
        raw["grants"][name]["operations"] = ["read", "derive"]
        narrowed = C["derive"](raw)
        assert projection(deepcopy(log), narrowed) is None
        assert refused(submission, narrowed, 1, None)
    raw = C["sample"]()
    raw["documents"]["bulletin"]["text"] = "U duration is 3 s in standard only."
    changed = C["derive"](raw)
    assert inspect_case(changed)["state"] == "consistent"
    assert inspect_case(changed)["statement"] == "conflict"
    assert correction(changed, drill()["editor"], "Lee", "d0") == "restrict"
    assert refused(submission, changed, 1, None)
    attempt = deepcopy(log)
    assert projection(attempt, changed) is None and projection(attempt, c) is None
    for verdict in ("withdraw", "reject", "pending"):
        stage = deepcopy(log)
        second = judgment(e1, 2, verdict)
        assert resolve(stage, second, c, second) == "blocked"
        assert resolve(stage, d1, c, d1) == "duplicate" and projection(stage, c) is None
        fresh = judgment(e1, 3, "limit")
        assert resolve(stage, fresh, c, fresh) == "blocked" and projection(stage, c) is None
    stage = stream()
    assert receive(stage, e1, c) == "received"
    revoke = judgment(e1, 2, "withdraw")
    assert resolve(stage, revoke, c, revoke) == "gap"
    assert resolve(stage, d1, c, d1) == "blocked"
    assert resolve(stage, revoke, c, revoke) == "blocked" and projection(stage, c) is None
    assert receive(log, e2, clean) == "stopped"
    assert resolve(log, d1, c, d1) == "blocked" and projection(log, c) is None
    assert receive(log, e3, clean) == "received"
    assert resolve(log, d1, clean, d1) == "stale"
    assert resolve(log, d3, clean, d3) == "limited"
    assert receive(log, e2, clean) == "stopped" and projection(log, clean)["origin"] == e3["ref"]
    assert receive(log, stop(4, digest(e3)), clean) == "stopped"
    assert projection(log, clean) is None
    pending = stream()
    assert receive(pending, e2, clean) == "gap"
    assert receive(pending, e1, clean) == "blocked"
    assert receive(pending, e2, clean) == "stopped" and pending["head"] is None
    assert receive(pending, e3, clean) == "received"
    assert resolve(pending, d3, clean, d3) == "limited"
    assert projection(pending, clean)["origin"] != e1["ref"]
    print("12→11→12", simulate_exchange(c), "新证与再次停用、乱序和六项缩权已核。")


def check_model():
    values = drill()
    material = values["ambiguous"]
    prompt = packet(material, 4900, 2)
    assert prompt == packet(dict(material, row=dict(material["row"], unseen="改后效", private="更换")),
                            4900, 2)
    assert "private" not in prompt and "unseen" not in prompt
    assert refused(packet, material, 5000, 2) and refused(packet, material, 4999, 1)
    no_grant = deepcopy(material)
    no_grant["authorization"]["operations"].remove("delegate")
    assert refused(packet, no_grant, 4900, 2)
    reply = values["reply"]
    assert filter_reply(prompt, reply) == "proposal_only"
    for k, v in [("mode", "approve"), ("anchor", "p2"), ("extra", 1), ("need", [])]:
        assert filter_reply(prompt, {**reply, k: v}) == "quarantine"
    for k, v in [("span", [0, 8]), ("polarity", 1), ("target", "unit"), ("gain", 2)]:
        changed = deepcopy(reply)
        changed["clauses"][0][k] = v
        assert filter_reply(prompt, changed) == "quarantine"
    panel = values["panel"]
    for tier in ("E3", "E4"):
        test = packet(material, 4999, 2, tier)
        assert test == prompt
        assert filter_reply(test, reply, material=material, now=5000, tier=tier) == "quarantine"
        assert filter_reply(test, reply, material=material, now=4999, epoch=3, tier=tier) == "quarantine"
        for stage in ("started", "completed", "effective"):
            option = deepcopy(reply)
            option["clauses"][0]["condition"] = stage
            assert filter_reply(test, option, material=material, now=4999, tier=tier) == "proposal_only"
        for k in ("alternatives", "need"):
            for bad in ({token: {"approve": True, "cost": 30} for token in reply[k]},
                        reply[k][:-1], reply[k] + [reply[k][0]], [True], None):
                assert filter_reply(test, {**reply, k: bad}, material=material, now=4999,
                                    tier=tier) == "quarantine"
    restricted = deepcopy(material)
    restricted["authorization"]["tiers"] = ["E3"]
    assert refused(packet, restricted, 4900, 2, "E4")
    assert escalate(panel) == "human" and escalate(panel, 7, 18) == "large"
    assert escalate(panel, 7, 18, held=1) == "human"
    for key in ("high", "disputed", "authorized", "sufficient"):
        assert escalate(panel, 7, 18, **{key: False}) == "human"
    assert select(panel) == "small" and select(panel, high=True, disputed=True) == "large"
    assert select(panel, cap=6) == "human" and select(None) == "human"
    assert select(dict(panel, cells=["effect"] * 6)) == "human"
    assert select(dict(panel, tasks=[])) == "human"
    panel["responses"]["small"]["elapsed"][0] = 401
    assert select(panel) == "human"
    panel["responses"]["small"]["elapsed"][0] = 400
    assert select(panel) == "small"
    assert price(100, 20, 50, 12) == 380 and refused(price, 100, 101, 50, 12)
    print("合成最小输入", json.dumps(prompt, sort_keys=True, ensure_ascii=False))
    print("模拟路由 small / large / human，401 退人工，400 可用，提示或回执越界拒收。")

    b = values["budget"]
    result = balance(b)
    assert result["trace"] == [["r1", 0, 8], ["f1", 3, 0], ["r2", 3, 6],
                               ["f2", 8, 0], ["j1", 7, 0]]
    assert (result["per_thousand"], result["per_rule"]) == (1750, 3.5)
    assert balance(dict(b, approvals=[]))["per_rule"] is None
    assert balance(dict(b, roots=[]))["per_thousand"] is None
    assert balance(dict(b, postings=b["postings"][:1]))["per_thousand"] is None
    assert refused(balance, dict(b, postings=b["postings"][:1]+[["r2", "reserve", "b", 6]]))
    assert refused(balance, dict(b, postings=b["postings"]+[["f2","settle","r2",4]]))
    assert refused(balance, dict(b, postings=b["postings"]+[["j2","refund","f2",5]]))
    incident = [["p", "reserve", "x", 5], ["q", "settle", "p", 13]]
    over = balance(dict(b, postings=incident))
    assert over["net"] == 13 and over["per_rule"] is None and len(over["exceptions"]) == 2
    assert refused(balance, dict(b, postings=incident + [["s", "reserve", "z", 1]]))
    print("课堂账", result, "越线实扣", over)


def coverage(register, approval, c, *, use_at=None):
    """题内获准问集独立登记；仅在已批准的知识引用范围内计数。"""
    from fractions import Fraction
    valid = set()
    permitted = (approval and approval["edition"] == register["edition"] == "Q1"
                 and approval["purpose"] == register["purpose"] == "wiki"
                 and digest(register["register"]) == digest(drill()["coverage"]["register"]))
    if permitted and projection(approval["log"], c, use_at=use_at):
        valid.add(U)
    complete, part, rates, seen = {}, {}, {}, set()
    for group, cells in register["register"].items():
        if cells is None:
            complete[group] = None
            continue
        matched = 0
        for key, required in cells.items():
            require(key not in seen and required and len(set(required)) == len(required), "catalog")
            seen.add(key)
            part[key] = [len(valid.intersection(required)), len(required)]
            matched += int(set(required) <= valid)
        complete[group] = [matched, len(cells)]
        if cells:
            rates[group] = Fraction(matched, len(cells))
    weak = [k for k in rates if rates[k] == min(rates.values())]
    return complete, part, weak


def lesson_view(lesson, approval, c, *, use_at=None):
    """本题 P 已获教学读权；只给本次获准词义定位及公开点评。"""
    if (lesson["key"] != U or not approval or approval["purpose"] != "wiki"
            or approval["edition"] != "Q1"):
        return None
    rule = projection(approval["log"], c, use_at=use_at)
    if not rule:
        return None
    audited = approval["log"]["head"]["observation"]
    eligible = [r for r in lesson["examples"] if
                r["key"] == audited["field"] and r["window"] == audited["window"]]
    visible = len(eligible) == 1 and eligible[0]["permitted"] is True
    return dict(rule=rule, examples=[audited["window"]] if visible else [],
                comments=[(r["author"], r["opinion"]) for r in lesson["reviews"]
                          if r["private"] is False])


def check_lesson(c, clean):
    exercise = drill()
    book, lesson = exercise["coverage"], exercise["lesson"]
    log = stream()
    event = submission(c, 1, None)
    reply = judgment(event, 1, "limit")
    assert receive(log, event, c) == "received" and resolve(log, reply, c, reply) == "limited"
    approval = dict(edition="Q1", purpose="wiki", log=log)
    report = coverage(book, approval, c)
    assert report == ({"basic":[1,1], "joint":[0,1], "empty":[0,0], "pending":None},
                      {"q1":[1,1], "q2":[1,2]}, ["joint"])
    assert coverage(dict(book, addresses=[]), approval, c) == report
    assert coverage(dict(book, edition="Q2"), approval, c)[2] == ["basic", "joint"]
    changed = dict(approval, edition="Q2")
    assert coverage(dict(book, edition="Q2"), changed, c)[2] == ["basic", "joint"]
    assert lesson_view(lesson, changed, c) is None
    before = lesson_view(lesson, approval, c)
    assert before["examples"] == ["O9/tasks/4"]
    assert before["comments"] == [("B", "可再核实等待成本")]
    lesson["confidence"]["percent"] = 0
    lesson["reviews"][0]["opinion"] = "私评已改"
    assert before == lesson_view(lesson, approval, c)
    lesson["examples"][0]["permitted"] = False
    assert lesson_view(lesson, approval, c)["examples"] == []
    assert lesson_view(lesson, approval, clean) is None
    assert coverage(book, approval, clean)[2] == ["basic", "joint"]
    print("Q1 同题三址只计一次，组合缺项；信心、私评不改词义。", report)


def check_revision(C, c, clean):
    derive, raw = C["derive"], C["sample"]()
    editor = drill()["editor"]
    event = submission(c, 1, None)
    current_call = judgment(event, 1, "limit")
    assert event["observation"]["window"] == "O9/tasks/4"
    assert event["observation"]["evidence"]["locator"] == "O9/sideA/row4"
    active = stream()
    assert receive(active, event, c) == "received"
    assert resolve(active, current_call, c, current_call) == "limited"
    for start in (4000, 4999, 5000, 5001):
        changed = deepcopy(raw)
        changed["documents"]["match"].update(started_ms=start, where="O9/sideA/row5")
        wrong = derive(changed)
        assert inspect_case(wrong)["state"] == "unverified" and "match" in wrong["documents"]
        assert correction(wrong, editor, "Lee", "d0") == "pending"
        assert refused(submission, wrong, 1, None)
        old = dict(log=deepcopy(active), purpose="wiki", edition="Q1")
        assert lesson_view(drill()["lesson"], old, wrong) is None
        assert coverage(drill()["coverage"], old, wrong)[0]["basic"] == [0, 1]
    for time in (7099, 7100, 7101):
        changed = deepcopy(raw)
        changed["documents"]["match"]["known_ms"] = time
        for cutoff in (7099, 7100, 7101):
            got = derive(changed, cutoff=cutoff)
            eligible = cutoff == 7100 and time <= 7100
            assert correction(got, editor, "Lee", "d0") == ("clarify_only" if eligible else "pending")
            assert current(event, got) == (time == cutoff == 7100)
            if not eligible:
                assert inspect_case(got)["total"] is None
    for item in ("wait_ms", "work_ms", "total_ms"):
        damaged = deepcopy(c)
        damaged["documents"]["match"]["body"][item] += 1
        damaged["digest"] = digest({k: v for k, v in damaged.items() if k != "digest"})
        assert refused(inspect_case, damaged)
        try:
            C["verify"](raw, damaged)
        except (ValueError, AssertionError):
            pass
        else:
            raise AssertionError("altered original accepted")
    for source in ("alpha", "beta", "bulletin", "match", "correction", "translation"):
        reduced = derive(raw, [source])
        assert correction(reduced, editor, "Lee", "d0") == "unavailable"
        assert not current(event, reduced)
        if source in ("alpha", "beta", "translation"):
            opened = renew(reduced)
            assert correction(reduced, opened, "Lee", opened["baseline"]) == "clarify_only"
    changed = deepcopy(raw)
    changed["version"]["parser"] = "p2"
    assert correction(derive(changed), editor, "Lee", "d0") == "stale"
    assert current(event, c, use_at=999)
    for when in (29, 1000, True):
        assert not current(event, c, use_at=when)
        assert correction(c, editor, "Lee", "d0", use_at=when) == "unavailable"
        expired = deepcopy(active)
        assert projection(expired, c, use_at=when) is None and projection(expired, c) is None
        assert refused(submission, c, 1, None, use_at=when)
    second = stop(2, digest(event))
    third = submission(clean, 3, digest(second))
    for later in (False, True):
        target, batch = (third, clean) if later else (event, c)
        for verdict in ("withdraw", "reject", "pending"):
            log = stream()
            if later:
                assert receive(log, event, c) == "received"
                assert receive(log, second, clean) == "stopped"
            negative = judgment(target, 2, verdict)
            positive = judgment(target, 1, "limit")
            assert resolve(log, negative, batch, negative) == "blocked"
            assert log["decisions"] and receive(log, target, batch) == "received"
            assert resolve(log, positive, batch, positive) == "blocked"
            assert projection(log, batch) is None
            assert resolve(log, negative, batch, negative) == "blocked"
            assert resolve(log, negative, batch, negative) == "duplicate"
            collision = judgment(target, 2, "limit")
            assert resolve(log, collision, batch, collision) == "isolate"
            assert projection(log, batch) is None
    # A future withdrawal may precede even the original stream's stop. It protects only D/3.
    log = deepcopy(active)
    withdraw = judgment(third, 2, "withdraw")
    assert resolve(log, withdraw, c, withdraw) == "stale"
    assert projection(log, c) and receive(log, second, clean) == "stopped"
    assert receive(log, third, clean) == "received"
    forward = judgment(third, 1, "limit")
    assert resolve(log, forward, clean, forward) == "blocked"
    print("复验：异行四组、九窗、三处原件漂移、六处撤权、复发前逆向禁止与三项时界均拒错。")


def check_admission(C):
    """分开验有权待补、使用时失权、合法再取与时点错配。"""
    sample, derive = C["sample"], C["derive"]
    editor = drill()["editor"]

    def status(c, ticket, t):
        return correction(c, ticket, "Lee", ticket["baseline"], use_at=t)

    def omit(r, name):
        if name == "match":
            r["documents"][name]["known_ms"] = 7101
        elif name != "gamma":
            r["documents"][name]["text"] = ""

    count = 0
    for name in ("match", "bulletin", "correction", "gamma"):
        for field, limit in (("valid", [10, 31]), ("revoked_at", 31), ("retain_until", 31)):
            raw = sample()
            omit(raw, name)
            raw["grants"][name][field] = limit
            old = derive(raw, ["alpha"])
            C["verify"](raw, old, ["alpha"])
            first = renew(old, use_at=30)
            unrelated = name == "gamma"
            assert {"actor", "beta", "match", "bulletin", "correction"} <= set(first["grants"])
            assert not {"alpha", "gamma"} & set(first["grants"])
            assert status(old, first, 30) == ("clarify_only" if unrelated else "pending")
            assert refused(renew, old, use_at=29)
            for t in (31, 32):
                rebuilt = derive(dict(raw, clock=t), ["alpha"])
                assert C["allowed"](raw["grants"][name], name, t, "wiki") is False
                if unrelated:
                    assert renew(old, use_at=t) == first and status(old, first, t) == "clarify_only"
                    newer = renew(rebuilt, use_at=t)
                    assert newer != first and status(rebuilt, newer, t) == "clarify_only"
                else:
                    assert name not in rebuilt["grants"]
                    for candidate in (old, rebuilt):
                        assert refused(renew, candidate, use_at=t)
                        assert status(candidate, first, t) == "unavailable"
                        assert refused(submission, candidate, 1, None, use_at=t)
                count += 1
    for name in sorted(ATTACHMENTS):
        raw = sample()
        del raw["documents"][name]
        empty = derive(raw)
        assert empty["gaps"][name] == "missing_context"
        assert status(empty, renew(empty), 30) == "pending"
        for mode in ("no stamp", "not ready", "expired"):
            r = deepcopy(raw)
            if mode == "no stamp":
                del r["stamps"][name]
            elif mode == "not ready":
                r["stamps"][name]["available"] = 31
            else:
                r["grants"][name]["revoked_at"] = 30
            unusable = derive(r)
            assert name not in unusable["grants"] and refused(renew, unusable)
        # 无 65 时票仍绑定必要许可、取得与可用时点、缺项种类。
        r = sample()
        omit(r, name)
        batch = derive(r)
        ticket = renew(batch)
        assert status(batch, ticket, 31) == "pending"
        assert status(empty, ticket, 31) == "stale"
        for field in ("stamps", "grants"):
            altered = deepcopy(r)
            if field == "stamps":
                altered[field][name]["available"] = 21
            else:
                altered[field][name]["retain_until"] = 999
            other = derive(altered)
            assert renew(other) != ticket and status(other, ticket, 31) == "stale"
        complete = derive(sample())
        assert status(complete, ticket, 31) == "stale"
        assert status(complete, renew(complete), 31) == "clarify_only"
    r = sample()
    omit(r, "match")
    missed = derive(r)
    first = renew(missed)
    audit = inspect_case(missed)
    reads = [missed["links66"][k] for k in audit["deps"] if missed["links66"][k]["consumer"] == "match"]
    assert sorted(e["role"] for e in reads) == ["negative", "rights", "rights"]
    assert audit["origin"] is None and audit["total"] is None and "match" not in audit["origins"]
    r["documents"]["match"]["known_ms"] = 7102
    assert renew(derive(r)) != first
    for cutoff in (7099, 7101):
        other = derive(r, cutoff=cutoff)
        assert refused(renew, other) and status(other, first, 30) == "stale"
        assert status(other, editor, 30) == "pending"
    print("异议受理：三附件与无关根、三种权利右端、31/32 秒旧批和重建对照", count,
          "组。无取得、迟可用、异窗、换权与换证原票均拒。")


def check_review_reuse(C):
    """历史附件不能静默剔除，另批取舍、独立停用与受托教学分别核。"""
    sample, derive = C["sample"], C["derive"]
    d0 = drill()["editor"]
    for mode in ("empty", "absent", "wrong parent", "missing context"):
        r = sample()
        trans = r["documents"]["translation"]
        if mode == "empty":
            trans["text"] = ""
        elif mode == "absent":
            del r["documents"]["translation"]
        elif mode == "wrong parent":
            trans["original_digest"] = "invalid"
        else:
            trans["where"] = ""
        r["grants"]["translation"]["valid"] = [10, 31]
        c = derive(r)
        fresh = renew(c)
        assert "translation" not in fresh["grants"]
        assert correction(c, d0, "Lee", "d0") == "pending"
        assert correction(c, d0, "Lee", "d0", use_at=31) == "unavailable"
        assert renew(c, use_at=31) == fresh
        assert correction(c, fresh, "Lee", fresh["baseline"], use_at=31) == "clarify_only"
        assert "translation" not in submission(c, 1, None, use_at=31)["generations"]
        r["documents"]["match"]["started_ms"] = 4999
        assert correction(derive(r), d0, "Lee", "d0") == "restrict"
    for name in ("actor", "alpha", "beta", "match", "bulletin", "correction", "translation"):
        r = sample()
        r["grants"][name]["revoked_at"] = 31
        c = derive(r)
        first = renew(c)
        event = submission(c, 1, None)
        assert name in first["grants"] and first["grants"] == event["generations"]
        assert correction(c, first, "Lee", first["baseline"]) == "clarify_only"
        assert event["ticket"] == first["ticket"] and current(event, c)
        assert correction(c, first, "Lee", first["baseline"], use_at=31) == "unavailable"
        assert correction(c, d0, "Lee", "d0", use_at=31) == "unavailable"
        assert refused(renew, c, use_at=31) and not current(event, c, use_at=31)
        assert receive(stream(), event, c, use_at=31) == "blocked"
        book, reply = stream(), judgment(event, 1, "limit")
        assert receive(book, event, c) == "received"
        delayed = deepcopy(book)
        assert resolve(delayed, reply, c, reply, use_at=31) == "blocked"
        assert resolve(book, reply, c, reply) == "limited" and projection(book, c)
        assert projection(book, c, use_at=31) is None and projection(book, c) is None
        if name in {"alpha", "beta", "translation"}:
            other = derive(dict(r, clock=31))
            replacement = renew(other)
            assert name not in replacement["grants"] and replacement != first
            assert correction(other, first, "Lee", first["baseline"]) == "unavailable"
            assert correction(other, replacement, "Lee", replacement["baseline"]) == "clarify_only"
            assert not current(event, other)
        if name in ATTACHMENTS | {"translation"}:
            # 即使旧件还在登记内，改变当前使用时刻也不得读过期附件。
            if name == "match":
                r["documents"]["bulletin"]["text"] = "U duration is 3 s in standard only."
            else:
                r["documents"]["match"]["started_ms"] = 4999
            altered = derive(r)
            audit = inspect_case(altered, use_at=31)
            assert "conflict" in (audit["state"], audit["statement"])
            assert all(altered["links66"][k]["consumer"] != name for k in audit["deps"])
            if name == "match":
                assert audit["total"] is None and audit["origin"] is None
            if name == "bulletin":
                assert audit["statement"] == "unverified" and "bulletin" not in audit["origins"]
        elif name in {"alpha", "beta", "actor"}:
            assert inspect_case(c, use_at=31) == {"state": "unavailable"}
    c = derive(sample())
    for bad in (29, True, 30.0, -1, "30", 1000):
        assert refused(renew, c, use_at=bad)
    assert refused(renew, derive(dict(sample(), purpose="analysis")))
    print("异议复用：4 种未用译文，7 个实用授权逐项到期。独立冲突、迟到回执及净稿再取已核。")


def check_ferry():
    a, b = "FG-01/A", "FG-02/B"
    ours = ferry()
    high = 2**63 - 1
    assert ferry(high-42000, [b])["rows"][b]["eligible"] is False
    pending = ferry(high-41999, [b], exact={b: -43000})
    assert pending["unknown_eligibility"] == [b] and pending["rows"][b]["original"] == "yes"
    assert all(pending["rows"][b][k] is None for k in
               ("eligible", "latest_ms", "margin_ms", "frozen", "timely", "supplement"))
    assert pending["rows"][b]["arrived_ms"] == 3000 and not pending["timely"]["counter"]
    assert pending["timely"]["windows"]["ratio"] == [3, 5]
    assert pending["timely"]["games"]["ratio"] == [3, 5]
    request = ferry_offer(pending)
    assert request["status"] == "pending" and request["unknown_eligibility"] == [b]
    assert "test_window" not in request["reads"][b] and "start_scan" not in request["reads"][b]
    assert not ferry_current(request, ours) and ferry(high, [a])["timely"]["counter"] == [b]
    assert ferry(high, [])["timely"] == ours["timely"]
    assert ferry(high)["timely"]["windows"]["bounds"] == [0, 0, 0]
    assert refused(ferry, high+1) and refused(ferry, high, [b], exact={b: -41000})
    for name in ("frozen", "timely"):
        c = ours[name]
        assert c["windows"]["ratio"] == [4, 6] and c["games"]["ratio"] == [3, 5]
        assert c["outcomes"] == {"FG-02/A": True, b: False, "FG-03/A": True, "FG-04/A": None}
        assert c["universal"] is False and c["counter"] == [b] and c["converse_counter"] == ["FG-05/A"]
        assert not c["uninterrupted_counter"] and c["possible_counter"] == ["FG-06/A"]
    assert ours["rows"][b]["interval_ms"] == [-46000, -42000]
    # 选择未知但终点已满足，不可能构成反例。空集合仍未判。
    mini = deepcopy(ours["rows"])
    mini["FG-03/A"]["timely"] = "unknown"
    assert ferry_claim({k: mini[k] for k in ("FG-03/A", "FG-02/A")}, "timely")["universal"] is True
    assert ferry_claim({"FG-03/A": mini["FG-03/A"]}, "timely")["universal"] is None
    one = ferry(6001, [a])
    assert all(v == one["rows"][k] for k, v in ours["rows"].items() if k != a)
    assert one["timely"] == one["frozen"] and one["timely"]["counter"] == [b]
    assert one["frozen"]["windows"]["ratio"] == [4, 5] and one["frozen"]["games"]["ratio"] == [3, 4]
    assert ferry(4000)["frozen"]["counter"] == [b] and not ferry(4001)["frozen"]["counter"]
    assert ferry(4000)["timely"]["universal"] is None
    for n, num in ((6001, 4), (7000, 4), (7001, 3)):
        calc = ferry(n)
        for group in ("windows", "games"):
            assert calc["frozen"][group]["ratio"] == [3, num]
            assert calc["timely"][group]["ratio"] == [0, num-3]
            assert calc["timely"][group]["bounds"] == [0, 3, num]
        assert calc["timely"]["windows"]["unknown"] == ["FG-02/A", "FG-03/A", "FG-04/A"]
        assert all(calc[m]["universal"] is None for m in ("timely", "frozen"))
    assert ferry(18001)["timely"]["windows"]["bounds"] == [0, 0, 0]
    for point, wait in ((-43000, 4000), (-42000, 3000), (-41000, 2000)):
        assert point + 42000 + wait == ours["rows"][b]["arrived_ms"]
    for proof, expected in ((-46000, "yes"), (-43000, "yes"), (-42001, "yes"), (-42000, "no"),
                            ([-43000, -42001], "yes"), ([-43000, -42000], "unknown"),
                            ([-42000, -42000], "no")):
        result = ferry(1, [b], exact={b: proof})
        assert result["rows"][b]["timely"] == expected and result["frozen"] == ours["frozen"]
        assert result["timely"]["counter"] == ([b] if expected == "yes" else [])
        assert result["timely"]["games"]["yes"] == ["FG-02", "FG-03", "FG-04"]
    for invalid in (-41000, -46001, 0, True, [-46000, -41000], [-42000, -43000], None):
        assert refused(ferry, 1, exact={b: invalid})
    # 同局双窗。仅 B 证实在新窗外，A 仍未知；两窗都有全否证据才记该局否。
    partial = ferry(1, exact={b: -42000})
    assert "FG-02" in partial["timely"]["games"]["unknown"]
    pair = {k: dict(match="pair", eligible=True, timely="no", on_time=None) for k in ("i", "j")}
    assert ferry_claim(pair, "timely")["games"]["no"] == ["pair"]
    for key in (a, "FG-06/A", "wrong"):
        assert refused(ferry, exact={key: -45000})
    assert refused(ferry, 4001, exact={b: -41000}) and refused(ferry, -1)
    assert ferry_offer(ferry(4001, exact={b: -45000})) == ferry_offer(ferry(4001))
    assert refused(ferry, 1, [b, b]) and refused(ferry, True)
    # 同值、不同请求。2/B 在两批仍合格，须按曾经实际提交的一批审理。
    first = ferry(1, [b], exact={b: -42001})
    offer = ferry_offer(first)
    frozen = ferry_offer(first, "frozen")
    assert offer["status"] == "counterexample" and ferry_current(offer, first)
    assert offer["reads"][b]["time_window"] == [-42001, -42000]
    assert offer["reads"][b]["test_window"] == [-46000, -42000]
    assert offer["reads"][b]["point_ms"] == -42001 and "point_ms" not in frozen["reads"][b]
    assert offer["reads"][b]["start_scan"]["hits"] == 1 and "start_scan" not in frozen["reads"][b]
    blank = ferry(1, [b])
    assert ferry_current(frozen, blank) and not ferry_current(offer, blank)
    assert ferry_offer(blank)["status"] == "pending"
    assert ferry_offer(blank)["reads"][b]["start_scan"]["hits"] == 0
    denied = ferry(1, [b], exact={b: -42001}, withdrawn=["time:"+b])
    assert ferry_offer(denied)["reads"][b]["start_scan"]["hits"] is None
    assert not ferry_current(ferry_offer(ferry(0, [a])), ferry(0, [b]))
    for fresh in (ferry(1, [b], exact={b: -43000}), ferry(1, [b], exact={b: [-42001, -42001]}),
                  ferry(1, [b], exact={b: -42001}, epoch=2), ferry(1, [b], same=False)):
        assert not ferry_current(offer, fresh)
    for reason in ("actor", "rules", "table", "V1", "selection:"+b, "time:"+b, "arrival:"+b):
        if reason in ("V1", "selection:"+b):
            assert refused(ferry, 1, [b], exact={b: -42001}, withdrawn=[reason])
            after = ferry(1, [b], withdrawn=[reason])
        else:
            after = ferry(1, [b], exact={b: -42001}, withdrawn=[reason])
        assert not ferry_current(offer, after)
        if reason in ("actor", "rules", "table"):
            assert after == {"status": "unavailable"} and refused(ferry_offer, after)
        else:
            assert ferry_offer(after)["status"] == "pending"
            assert ferry_current(frozen, after) == (reason == "time:"+b)
    assert ferry(evidence=False)["frozen"]["windows"]["ratio"] == [0, 0]
    assert refused(ferry, evidence=False, exact={b: -42001})
    assert ferry(withdrawn=["selection:"+b])["timely"]["universal"] is None
    assert ferry(1, withdrawn=["time:"+b], exact={b: object()})["rows"][b]["supplement"] is None
    bad = deepcopy(first)
    bad.receipt = first.receipt
    bad["request"]["epoch"] = 2
    assert refused(ferry_offer, bad) and refused(ferry_offer, dict(first))
    tampered = deepcopy(offer)
    tampered["scope"]["mode"] = "frozen"
    assert not ferry_current(tampered, first)
    print("V1 及时反例 FG-02/B。原 4/6，单窗 4/5。全加 6001、7001 重切 3/4、3/3，"
          "重判可判 1、0。补证点、区间、失证、同值换题和换代均已核。")


if __name__ == "__main__":
    source = run_path(str(HERE / "12C.py"))
    before, after = check_sources(source)
    check_distance(source)
    check_route_issues(source)
    check_editor(source, before)
    check_exchange(source, before, after)
    check_lesson(before, after)
    check_revision(source, before, after)
    check_admission(source)
    check_review_reuse(source)
    check_model()
    check_ferry()
