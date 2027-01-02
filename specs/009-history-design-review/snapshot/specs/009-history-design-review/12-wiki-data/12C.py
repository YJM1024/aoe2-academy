"""009 r1 · T043 · 仅对本目录合成原件的内部教学演算。"""
from collections import Counter, defaultdict
from copy import deepcopy
import csv
from graphlib import CycleError, TopologicalSorter
import hashlib
import json
from pathlib import Path
import re


def sample():
    path = Path(__file__)
    raw = json.loads(path.with_suffix(".json").read_text(encoding="utf-8"))
    with path.with_suffix(".csv").open(encoding="utf-8", newline="") as fp:
        raw["intake"] = list(csv.DictReader(fp))
    default = raw.pop("grant_defaults")
    raw["grants"] = {key: dict(deepcopy(default), resource=key) for key in raw.pop("resources")}
    raw["stamps"] = {k: deepcopy(raw["source_times"]) for k in raw["grants"] if k != "actor"}
    del raw["source_times"]
    return raw


def sha(data):
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


def digest(obj):
    return sha(json.dumps(obj, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(",", ":")))


def quantity(x, minimum=0):
    return type(x) is int and minimum <= x <= 2**63-1


def allowed(grant, name, now, purpose):
    if not grant or not quantity(now) or purpose not in ("wiki", "analysis"):
        return False
    try:
        if type(grant["valid"]) is not list:
            return False
        start, end = grant["valid"]
        revoked = grant["revoked_at"]
        return (grant["resource"] == name and grant["workspace"] == "class"
                and grant["grantee"] == "editor" and grant["issuer"] == "teacher"
                and quantity(grant["generation"], 1)
                and all(quantity(v) for v in (start, end, grant["retain_until"]))
                and start <= now < min(end, grant["retain_until"])
                and (revoked is None or quantity(revoked) and now < revoked)
                and type(grant["purposes"]) is list and purpose in grant["purposes"]
                and type(grant["operations"]) is list and {"read", "derive"} <= set(grant["operations"]))
    except (KeyError, TypeError, ValueError):
        return False


def proof(result, consumer, origin, material, build, chunks, rights, parent=None, nature="definition",
          clock=None, missed=False, empty_query=None):
    """19 → 65 与逐消费者 66。合法空查只留被扫 19 及读取，不能造 65。"""
    def record(domain, content, version):
        entry = dict(origin=domain, source_hash=digest(content), build=version,
                     source_kind="导出", **result["stamps"][domain], integrity="完整")
        key = "19/" + digest(entry)
        result["records19"][key] = entry
        return key

    def edge(target, role, selector, stamp):
        link = dict(consumer=consumer, input=target, port="C1", role=role,
                    selector=selector, selected_at=result["clock"],
                    window=[0, result["cutoff"] + 1] if consumer == "match" else None,
                    hits=0 if role == "negative" else 1)
        link["fingerprint"] = digest([link, stamp, result["purpose"], result["version"]])
        key = "66/" + digest(link)
        result["links66"][key] = link
        return key

    source = record(origin, material, build)
    anchors, deps = [], []
    if missed or empty_query is not None:
        query = dict(OBS_QUERY) if missed else empty_query
        deps.append(edge(source, "negative", query, result["records19"][source]))
    for locator, source_digest in chunks:
        anchor = dict(source=source, locator=locator, source_digest=source_digest,
                      available_at=result["stamps"][origin]["available"],
                      nature=nature, **(clock or {}))
        key = "65/" + digest(anchor)
        result["links65"][key] = anchor
        anchors.append(key)
        deps.append(edge(key, "raw", locator, anchor))
    if parent:
        # 目录授权的母件是稳定路径表，独立文件另持内容摘要。
        directory = sorted(BRANCHES[parent]) + ["R"]
        key = record(parent, directory, None)
        deps.append(edge(key, "parent", origin, directory))
    for name in ["actor", *rights]:
        deps.append(edge(name, "rights", origin, result["grants"][name]))
    return anchors, deps


BRANCHES = {"M": ("G1.outer", "G1.short", "G2.outer", "G2.short"), "I": ("G1.outer",)}


def rule_issues(rules):
    """整份路线规则的收件条件。实际版本允许新的正速度及非负准备时长。"""
    fixed = {"rounding": "ceil_ms", "endpoint": "inclusive", "party": 4,
             "motion": "same_speed_clear_outer", "short_only_if_clear": True}
    minimum = {"speed_u_per_s": 1, "preparation_ms": 0}
    if rules is None:
        return {}, {"/rules": "absent"}
    if type(rules) is not dict:
        return {"/rules": "wrong_type"}, {}
    conflicts, missing = {}, {}
    for k in sorted(fixed.keys() | minimum.keys() | rules.keys()):
        if k not in fixed and k not in minimum:
            conflicts[k] = "unexpected"
        elif k not in rules:
            missing[k] = "absent"
        elif rules[k] is None:
            missing[k] = "null"
        elif type(rules[k]) is not (int if k in minimum else type(fixed[k])):
            conflicts[k] = "wrong_type"
        elif not (quantity(rules[k], minimum[k]) if k in minimum else rules[k] == fixed[k]):
            conflicts[k] = "wrong_value"
    return conflicts, missing


def valid_rules(rules):
    return not any(rule_issues(rules))


def distance_paths(key):
    build, branch = key.split(".")
    return ("", "/layouts", "/layouts/" + build, "/layouts/" + build + "/" + branch + "_u")


def distance_reason(value, leaf):
    if value is None:
        return "null"
    if leaf:
        if type(value) is not int:
            return "wrong_type"
        return "ok" if quantity(value, 1) else "wrong_value"
    return "ok" if isinstance(value, dict) else "wrong_type"


def probe_distance(source, key):
    """只在已获准的根上沿目标逐键查询。未取得母件不能构建空查。"""
    if source is None:
        return None
    paths = distance_paths(key)
    value = source
    for path in paths:
        if path:
            token = path.rsplit("/", 1)[1]
            if token not in value:
                return dict(locator=path, reason="absent")
            value = value[token]
        reason = distance_reason(value, path == paths[-1])
        if reason == "wrong_type" and isinstance(value, (dict, list)):
            # 容器内容可能混有未获准分支。只读 JSON 类型，不遍历或复制成员。
            kind = "object" if isinstance(value, dict) else "array"
            return dict(locator=path, reason=reason, raw_type=kind)
        if reason != "ok" or path == paths[-1]:
            return dict(locator=path, reason=reason, raw=deepcopy(value))


def distance_problem(result, family, key, probe):
    name = family + "." + key
    paths = distance_paths(key)
    target, path, reason = paths[-1], probe["locator"], probe["reason"]
    if path not in paths or reason == "ok":
        raise ValueError("bad_distance")
    query, nature = None, "definition"
    if reason == "absent":
        if not path or "raw" in probe or "raw_type" in probe:
            raise ValueError("bad_distance")
        query = dict(locator=path, target=target)
        # 实际检查的是父对象在此单键的投影。没有命中，不取同层其他键。
        material, chunks = dict(query=query, projection={}), []
    elif "raw_type" in probe:
        if ("raw" in probe or reason != "wrong_type"
                or probe["raw_type"] not in (("array", "object") if path == target else ("array",))):
            raise ValueError("bad_distance")
        value = dict(raw_type=probe["raw_type"])
        material, chunks, nature = {path: value}, [(path, digest(value))], "type_projection"
    else:
        value = probe["raw"]
        if (isinstance(value, (dict, list)) or (not path and value is None)
                or reason != distance_reason(value, path == target)):
            raise ValueError("bad_distance")
        material, chunks = {path: value}, [(path, digest(value))]
    anchors, deps = proof(result, name, name, material, key.split(".")[0], chunks,
                          [family, name], family, nature=nature, empty_query=query)
    ref = result["links65"][anchors[0]]["source"] if anchors else result["links66"][deps[0]]["input"]
    status = "unverified" if reason in ("absent", "null") else "conflict"
    return dict(probe, status=status, target=target, ref19=ref, e65=anchors, deps=deps)


def read_routes(raw, result):
    for family, paths in BRANCHES.items():
        routes = result["routes"][family] = {}
        if family not in result["grants"]:
            continue
        common = family + ".R"
        source = raw.get(family) or {}
        for key in paths:
            build = key.split(".")[0]
            name = family + "." + key
            if name not in result["grants"]:
                continue
            probe = source["probes"][key]
            if probe is None:
                result["gaps"][name] = "missing_distance"
                continue
            if probe["reason"] != "ok":
                issue = distance_problem(result, family, key, probe)
                result.setdefault("distance_issues", {})[name] = issue
                result["gaps"][name] = ("distance_conflict" if issue["status"] == "conflict"
                                        else "missing_distance")
                continue
            value, locator = probe["raw"], probe["locator"]
            dist65, distdeps = proof(result, name, name, {locator: value}, build,
                                     [(locator, digest(value))], [family, name], family)
            e65, deps = dist65[:], distdeps[:]
            row = routes[key] = dict(distance=value, rules=None, e65=e65, deps=deps,
                                     dist65=dist65, distdeps=distdeps)
            rules = source.get("rules") if common in result["grants"] else None
            if rules is None:
                result["gaps"][name] = "missing_rule"
                continue
            conflicts, missing = rule_issues(rules)
            if conflicts or missing:
                # 已取得完整的规则导出件。整块引用也能证明键缺失，不虚构缺失键的正证。
                basis, reads = proof(result, name, common, rules, None,
                                     [("/rules", digest(rules))], [family, common], family)
                row["review"] = dict(status="conflict" if conflicts else "unverified",
                                     conflicts=conflicts, missing=missing, raw=deepcopy(rules),
                                     e65=basis, deps=reads)
                result["gaps"][name] = "rule_conflict" if conflicts else "missing_rule"
                continue
            row["rules"] = deepcopy(rules)
            particles = [("/rules/" + k, digest(v)) for k, v in sorted(rules.items())]
            basis, reads = proof(result, name, common, rules, None, particles,
                                 [family, common], family)
            e65.extend(basis)
            row["deps"] = list(dict.fromkeys(deps + reads))


# 获准的课堂观察目录选择器。由 66.window 另行绑定实际截止。
OBS_QUERY = dict(build="G1", match_id="O9", track="tasks", view="A", generation=2)


def read_docs(raw, result, cutoff):
    for name, nature in (("bulletin", "statement"), ("translation", "translation"),
                         ("match", "observation"), ("correction", "suggestion")):
        original = "bulletin" if name == "translation" else name
        rights = sorted({original, name})
        if not set(rights) <= result["grants"].keys():
            continue
        if name == "translation" and "bulletin" not in result["documents"]:
            result["gaps"][name] = "missing_original"
            continue
        doc = raw["documents"].get(name)
        if (not doc or doc.get("build") != "G1" or doc.get("language") != {
                "bulletin": "en", "match": "und", "translation": "zh", "correction": "zh"}[name]
                or not isinstance(doc.get("where"), str) or not doc["where"].strip()):
            result["gaps"][name] = "missing_context"
            continue
        if name == "translation" and doc.get("original_digest") != digest(raw["documents"]["bulletin"]):
            result["gaps"][name] = "changed_original"
            continue
        times, body = {}, {}
        if name == "match":
            keys = ("queued_ms", "observed_ms", "known_ms")
            timeline = [doc.get(k) for k in keys]
            if not (all(quantity(v) for v in timeline) and sorted(timeline) == timeline
                    and all(type(doc.get(k)) is type(v) and doc[k] == v for k, v in OBS_QUERY.items())
                    and quantity(doc.get("precision_ms"), 1) and quantity(cutoff)):
                result["gaps"][name] = "bad_track"
                continue
            queued, observed, known = timeline
            if known > cutoff:
                # 仅采集域保留有权检索过的源快照，不交观察、原行或迟到时刻。
                proof(result, name, name, doc, "G1", [], [name], missed=True)
                continue
            started = doc.get("started_ms")
            if started is not None and not (quantity(started) and queued <= started <= observed):
                result["gaps"][name] = "bad_start"
                continue
            times = {k: doc[k] for k in ("observed_ms", "known_ms", "track", "view", "precision_ms",
                                                "match_id", "generation", "build")}
            body = dict(total_ms=observed - queued, work_ms=None, wait_ms=None)
            if started is not None:
                body.update(work_ms=observed - started, wait_ms=started - queued)
            else:
                result["gaps"][name] = "missing_start"
        elif not isinstance(doc.get("text"), str) or not doc["text"].strip():
            result["gaps"][name] = "missing_text"
            continue
        else:
            body["text"] = doc["text"]
        chain, reads = [], []
        for part in rights:
            item = raw["documents"].get(part)
            if not item or not item.get("where") or item.get("build") != "G1":
                result["gaps"][name] = "missing_original"
                break
            basis, deps = proof(result, name, part, item, "G1", [(item["where"], digest(item))], [part],
                                nature="statement" if part == "bulletin" else nature, clock=times)
            chain += basis
            reads += deps
        else:
            result["documents"][name] = dict(nature=nature, root=original, body=body, e65=chain, deps=reads)


def supplements(raw, grants):
    # 只冻结这批可采集的分区。单局采集岗可见原轨，消费时另做 known_ms 切断。
    data = {"documents": {}}
    for name in ("bulletin", "match", "translation", "correction"):
        if name in grants and (name != "translation" or "bulletin" in grants):
            data["documents"][name] = deepcopy(raw["documents"].get(name))
    for family, paths in BRANCHES.items():
        keys = [path for path in paths if family + "." + path in grants]
        if family in grants and keys:
            src = raw.get(family)
            probes = {key: probe_distance(src, key) for key in keys}
            directory = data[family] = {"probes": probes}
            if family + ".R" in grants and any(
                    v and v["reason"] == "ok" for v in probes.values()):
                directory["rules"] = deepcopy(src.get("rules"))
    return data


def parent_of(key):
    return "bulletin" if key == "translation" else (key.partition(".")[0] if "." in key else None)


def permitted(grants, stamps, key, clock, purpose):
    """只有同一授权链覆盖实际取得、首次可用与选取，才能使用相应原件。"""
    times = stamps.get(key)
    if (not quantity(clock) or not isinstance(times, dict) or times.keys() != {"acquired", "available"}
            or not all(quantity(t) for t in times.values()) or not times["acquired"] <= times["available"] <= clock):
        return False
    actors = ["actor", key]
    parent = parent_of(key)
    if parent:
        if (not permitted(grants, stamps, parent, clock, purpose)
                or any(stamps[parent][t] > times[t] for t in times)):
            return False
        actors.append(parent)
    for role in actors:
        if (not all(allowed(grants.get(role), role, t, purpose) for t in (*times.values(), clock))
                or grants[role].get("acquire") is not True):
            return False
    return True


def exposure(name):
    """仅可信来源登记的上游闭包。原题、片段、局和系列，均含本身。"""
    if not isinstance(name, str) or not name:
        return None
    try:
        registry = json.loads(Path(__file__).with_suffix(".json").read_bytes())["class_roots"]
        original = Path(__file__).with_name("12C-roots.json").read_bytes()
    except (KeyError, OSError, TypeError, ValueError):
        return None
    return _exposure_from(name, registry, original)


def _exposure_from(name, registry, original):
    try:
        if hashlib.sha256(original).hexdigest() != registry["bytes_sha256"]:
            return None
        db = json.loads(original)
        records = db["parents"]
        if (db["edition"] != registry["ref"] or name not in records
                or any(type(v) is not list or len(v) != len(set(v)) or not set(v) <= records.keys()
                       for v in records.values())):
            return None
        order = TopologicalSorter(records).static_order()
        upstream = {}
        for node in order:
            upstream[node] = frozenset([node]).union(*(upstream[p] for p in records[node]))
    except (CycleError, KeyError, OSError, TypeError, ValueError, AttributeError):
        return None
    return upstream[name]


def freeze(raw, withdrawn=(), cutoff=7100):
    """课堂取件。固定授予快照及清单，未获准的条目在访问载荷前跳过。"""
    clock, purpose = raw["clock"], raw["purpose"]
    denied = set(withdrawn)
    if not denied <= raw["grants"].keys():
        raise ValueError("unknown_grant")
    grants = {k: deepcopy(g) for k, g in raw["grants"].items()
              if k not in denied and allowed(g, k, clock, purpose)}
    if "actor" not in grants:
        raise PermissionError("unavailable")
    if not quantity(cutoff) or cutoff == 2**63-1:
        raise ValueError("cutoff")
    stamps = {k: deepcopy(raw["stamps"][k]) for k in grants if k != "actor"
              and permitted(grants, raw["stamps"], k, clock, purpose)}
    if not stamps:
        raise PermissionError("unavailable")
    grants = {k: v for k, v in grants.items() if k in stamps or k == "actor"}
    version = raw["version"]
    if version["parser"] not in ("p1", "p2") or version["dictionary"] != "d1":
        raise ValueError("unregistered_parser")
    stops = deepcopy(raw["stops"])
    items = {}
    for item in raw["intake"]:
        i = item["id"]
        if not isinstance(i, str) or not re.fullmatch("[1-9][0-9]*", i) or i in items:
            raise ValueError("item_id")
        origin = raw["origins"].get(i)
        if not origin or origin[0] not in grants:
            items[i] = None
        elif origin != [item.get("root"), item.get("build")]:
            raise ValueError("wrong_origin")
        elif i in stops:
            items[i] = dict(id=i, stopped=stops[i])
        else:
            items[i] = deepcopy(item)
    batch = dict(version=deepcopy(version), grants=grants, purpose=purpose, cutoff=cutoff,
                 items=items, stamps=stamps, holds=deepcopy(raw["holds"]), catalog=deepcopy(raw["catalog"]), clock=clock,
                 supplements=supplements(raw, grants))
    batch["seal"] = digest(batch)
    return batch


def replay(batch, raw, order, prior=None, withdrawn=(), cutoff=7100):
    """一次调用模拟一笔提交，部分批次只给暂存账。重叠读取不增项。"""
    if digest({k: v for k, v in batch.items() if k != "seal"}) != batch["seal"]:
        raise ValueError("seal_drift")
    current = freeze(raw, withdrawn, cutoff)
    if batch["grants"] != current["grants"]:
        raise PermissionError("permission_drift")
    if current != batch or (prior and prior["batch"] != batch["seal"]):
        raise ValueError("different_batch")
    staged = deepcopy(prior["staged"] if prior else {})
    if any(i not in batch["items"] or batch["items"][i] != row for i, row in staged.items()):
        raise ValueError("bad_checkpoint")
    for i in order:
        if i not in current["items"]:
            raise ValueError("unknown_item")
        staged[i] = deepcopy(current["items"][i])
    todo = sorted(batch["items"].keys() - staged.keys(), key=int)
    return dict(batch=batch["seal"], staged=staged, pending=todo)


def normalize(token, build):
    columns = token.split(":")
    if len(columns) != 4:
        return "syntax"
    obj, field, count, unit = columns
    if build not in ("G1", "G2") or obj not in ("U", "V", "W"):
        return "unknown_code"
    if not re.fullmatch(r"[0-9]{1,19}", count):
        return "number"
    ratio = {("duration", "ms"): 1, ("duration", "s"): 1000, ("power", "hp"): 1}
    if (field, unit) not in ratio:
        return "unit_or_field"
    value = int(count) * ratio[field, unit]
    if not quantity(value):
        return "overflow"
    return obj, field, value, ("ms" if field == "duration" else "hp")


def read_fields(staged, result):
    blocked = {i for i, row in staged.items() if row and "stopped" in row}
    for i, row in staged.items():
        if row and i == "8" and "stopped" not in row and row["schema"] == "control" and row["payload"] == "withdraw:6":
            blocked.add("6")
    # 本例 6 撤源已登记为独立否决记录，删除控制信也不会恢复。
    groups = defaultdict(list)
    items, rows, atoms, removed = {}, {}, {}, {}
    for i in sorted(staged, key=int):
        row = staged[i]
        if not row:
            items[i] = "denied"
            continue
        if i in blocked:
            rows[i] = items[i] = "isolated"
            result["gaps"]["row/" + i] = "withdrawn"
            removed[i] = row.get("stopped", "withdrawn_by_control")
            continue
        copy = row["copy_of"]
        if copy:
            prior = staged.get(copy)
            if (prior and copy not in blocked and not prior["copy_of"] and copy != i
                    and all(row[k] == prior[k] for k in ("root", "build", "schema", "payload"))):
                items[i] = "duplicate"
            else:
                items[i] = "isolated"
                result["gaps"]["copy/" + i] = "mismatch_or_orphan"
            continue
        origin, build = row["root"], row["build"]
        if row["schema"] == "control" and i == "8" and row["payload"] == "withdraw:6":
            rows[i] = items[i] = "control"
            continue
        versions = ("v1", "v2") if result["version"]["parser"] == "p2" else ("v1",)
        if row["schema"] not in versions or not isinstance(row["payload"], str) or i == "8":
            rows[i] = items[i] = "isolated"
            result["gaps"]["row/" + i] = "schema"
            continue
        rows[i] = items[i] = "split"
        tokens = row["payload"].split("|")
        counts = Counter(tuple(t.split(":")[:2]) for t in tokens)
        for pos, token in enumerate(tokens, 1):
            key = f"{i}.{pos}"
            locator = f"row/{i}/{pos}"
            e65, edges = proof(result, key, origin, row, build, [(locator, sha(token))], [origin])
            atoms[key] = dict(e65=e65[0], deps=edges)
            parsed = normalize(token, build)
            if counts[tuple(token.split(":")[:2])] > 1:
                parsed = "duplicate_field"
            if isinstance(parsed, str):
                atoms[key]["status"] = "isolated"
                result["gaps"][key] = parsed
                continue
            obj, field, value, unit = parsed
            groups[build, obj, field].append(dict(id=key, obj=obj, build=build, field=field, value=value,
                                                 unit=unit, root=origin, e65=e65[0], deps=edges))
    for group in groups.values():
        clash = len({(a["value"], a["unit"]) for a in group}) > 1
        for rank, atom in enumerate(group):
            status = "conflict" if clash else ("ready" if rank == 0 else "merged")
            atom["status"] = atoms[atom["id"]]["status"] = status
            if clash:
                result["gaps"][atom["id"]] = "conflict"
            result["fields"].append(atom)
    result["ledger"] = dict(items=items, rows=rows, atoms=atoms, removed=removed)


def quality(fields, catalog, holds):
    index = defaultdict(dict)
    for atom in fields:
        index[atom["build"], atom["obj"]][atom["field"]] = atom["status"]
    if catalog is None:
        return dict(expected=None, registered=sorted(index))
    grades, outside = {}, []
    by_build = {}
    for build, objects in catalog.items():
        sub = by_build[build] = dict(expected=len(objects), registered=0, complete=0, conflicts=0)
        for obj, required in objects.items():
            if not required or len(required) != len(set(required)):
                raise ValueError("bad_directory")
            found = index.get((build, obj), {})
            missing = sorted(set(required) - found.keys())
            clash = sorted(f for f in required if found.get(f) == "conflict")
            pending = [f for f in required if f"{build}.{obj}.{f}" in holds]
            sub["registered"] += bool(found.keys() & set(required))
            sub["complete"] += not missing and not clash and not pending
            sub["conflicts"] += bool(clash)
            grades[build + "." + obj] = dict(missing=missing, conflicts=clash, holds=pending,
                                             structural=not missing, complete=not missing and not clash and not pending)
    for (build, obj), attrs in index.items():
        extra = attrs.keys() - set(catalog.get(build, {}).get(obj, []))
        outside.extend(f"{build}.{obj}.{field}" for field in extra)
    weakest = min((g["complete"] for g in grades.values()), default=None)
    return dict(builds=by_build, objects=grades,
                weakest=sorted(k for k, g in grades.items() if g["complete"] == weakest),
                outside=sorted(outside), expected=len(grades))


def derive(raw, withdrawn=(), cutoff=7100, *, order=None):
    """独立接收新批，返回编辑端各材料的有权候选，绝不发布。"""
    batch = freeze(raw, withdrawn, cutoff)
    cursor = None
    for section in (order if order is not None else [list(batch["items"])]):
        cursor = replay(batch, raw, section, cursor, withdrawn, cutoff)
    if not cursor or cursor["pending"]:
        raise ValueError("incomplete")
    out = dict(links65={}, links66={}, records19={}, fields=[], routes={}, documents={}, gaps={},
               grants=batch["grants"], purpose=batch["purpose"], version=batch["version"],
               clock=batch["clock"], cutoff=batch["cutoff"], stamps=batch["stamps"])
    read_fields(cursor["staged"], out)
    out["quality"] = quality(out["fields"], batch["catalog"], batch["holds"])
    # 额外字段仅列待核，不作为可授予的目录值。分母未知时只报已有名单。
    outside = set(out["quality"].get("outside", []))
    out["pending_fields"] = []
    for item in out["fields"]:
        key = ".".join(item[k] for k in ("build", "obj", "field"))
        if key in outside or batch["catalog"] is None:
            identifier = item["id"]
            out["ledger"]["atoms"][identifier]["status"] = "pending"
            out["gaps"][identifier] = "outside" if key in outside else "unknown_catalog"
            out["pending_fields"].append(item)
    out["fields"] = [f for f in out["fields"] if f not in out["pending_fields"]]
    read_routes(batch["supplements"], out)
    read_docs(batch["supplements"], out, cutoff)
    out["digest"] = digest(out)
    return out


def preflight(requires, reverse):
    """已确定为强制且适用于同格的先修图。任选及循环解锁另交 12B。"""
    incoming = {key: set() for key in requires}
    for target, sources in requires.items():
        if len(sources) != len(set(sources)):
            return "duplicate"
        for source in sources:
            if source not in requires:
                return "orphan"
            incoming[source].add(target)
    if incoming != reverse:
        return "wrong_reverse"
    try:
        list(TopologicalSorter(requires).static_order())
    except CycleError:
        return "cycle"
    return "ok"


def check(condition, label):
    if not condition:
        raise AssertionError(label)


def rejected(fn, reason):
    try:
        fn()
    except (ValueError, PermissionError) as problem:
        check(str(problem) == reason, "wrong rejection: " + str(problem))
    else:
        raise AssertionError("accepted: " + reason)


def verify(raw, result, withdrawn=(), cutoff=7100):
    """从输入重新提取，并另以行和定位核原始数值、字段和依赖。"""
    expected = derive(raw, withdrawn, cutoff)
    check(digest(expected) == digest(result), "replay drift")
    check(validate(result), "evidence timing")
    rows = {row["id"]: row for row in raw["intake"]}
    for field in result["fields"]:
        i, n = field["id"].split(".")
        row = rows[i]
        atom = row["payload"].split("|")[int(n)-1]
        code, key, count, unit = atom.split(":")
        anchor = result["links65"][field["e65"]]
        source = result["records19"][anchor["source"]]
        check((anchor["locator"], anchor["source_digest"], source["source_hash"], source["origin"]) ==
              (f"row/{i}/{n}", sha(atom), digest(row), row["root"]), "wrong source")
        factor = 1000 if unit == "s" else 1
        target_unit = "hp" if key == "power" else "ms"
        check((field["obj"], field["field"], field["build"], field["value"], field["unit"]) ==
              (code, key, row["build"], int(count)*factor, target_unit), "wrong conversion")
        edges = [result["links66"][k] for k in field["deps"]]
        check({(e["role"], e["input"]) for e in edges} ==
              {("raw", field["e65"]), ("rights", "actor"), ("rights", row["root"])}, "lost field dependency")
        check(all(e["consumer"] == field["id"] and e["hits"] == 1 for e in edges), "wrong hit")
    for name, item in result.get("distance_issues", {}).items():
        family, build, branch = name.split(".")
        current, path, missing = raw[family], "", False
        for field in ["layouts", build, branch + "_u"]:
            if not isinstance(current, dict):
                break
            path += "/" + field
            if field not in current:
                missing = True
                break
            current = current[field]
        check(path == item["locator"] and missing == (item["reason"] == "absent"), "wrong lookup")
        if missing:
            check(not item["e65"], "wrong empty query")
        elif "raw_type" in item:
            check(isinstance(current, list if item["raw_type"] == "array" else dict), "wrong projection")
        else:
            check(digest(current) == digest(item["raw"]), "wrong distance content")
    for family, bundle in result["routes"].items():
        for name, entry in bundle.items():
            build, path = name.split(".")
            distance = raw[family]["layouts"][build][path + "_u"]
            check(quantity(distance, 1) and entry["distance"] == distance, "wrong distance")
            if "review" in entry:
                issue = review_route(result, family, name)
                check(digest(issue["raw"]) == digest(raw[family]["rules"]), "wrong issue source")
            needed = {family, family + "." + name, "actor"}
            for suffix in ("dist", ""):
                reads = [result["links66"][key] for key in entry[suffix+"deps"]]
                if not suffix and entry["rules"] is not None:
                    needed.add(family + ".R")
                    check(entry["rules"] == raw[family]["rules"], "wrong rules")
                check({e["input"] for e in reads if e["role"] == "rights"} == needed, "missing permission")
                check({e["input"] for e in reads if e["role"] == "raw"} ==
                      set(entry[suffix+"65" if suffix else "e65"]), "lost route dependency")
            for anchor in entry["e65"]:
                proof_item = result["links65"][anchor]
                value = raw[family]
                for component in proof_item["locator"].split("/")[1:]:
                    value = value[component]
                check(digest(value) == proof_item["source_digest"], "wrong fragment")


def track_scope(rows, seen):
    """已取得许可的课堂片段。去重和暴露单位均为核准原局，命中还要逐事件核定。"""
    clips = defaultdict(set)
    for row in rows:
        if row.get("build") == "G1" and row.get("match"):
            clips[row["match"]].add(row["clip"])
    roots = set(clips)
    return roots, roots - seen


def actual_hit(request, observation):
    keys = {"match", "build", "view", "attacker", "projectile", "target", "settlement_ms"}
    if any(k not in request or request[k] is None or request[k] != observation.get(k) for k in keys):
        return None
    damage = observation.get("settled_hp")
    return damage if observation.get("hit") is True and quantity(damage) else None


def test():
    raw = sample()
    base = derive(raw)
    verify(raw, base)
    ledger = base["ledger"]
    check(Counter(ledger["items"].values()) == dict(split=5, duplicate=1, isolated=1, control=1), "intake")
    check(Counter(ledger["rows"].values()) == dict(split=5, isolated=1, control=1), "unique rows")
    check(Counter(v["status"] for v in ledger["atoms"].values()) ==
          dict(ready=2, merged=2, conflict=2, isolated=2), "split")
    check(base["quality"]["builds"] == {
        "G1": dict(expected=3, registered=2, complete=1, conflicts=1),
        "G2": dict(expected=2, registered=1, complete=0, conflicts=0)}, "independent directory")
    check(base["quality"]["weakest"] == ["G1.V", "G1.W", "G2.U", "G2.V"], "ties")
    check(quality(base["fields"], None, {})["expected"] is None and
          quality(base["fields"], {}, {})["weakest"] == [], "unknown vs empty")
    roots = lambda data: {x["root"] for x in data["fields"] if x["obj"] == "U"}
    check(roots(base) == {"alpha", "beta"}, "repost")
    check({x["id"]: x["value"] for x in base["fields"]} ==
          {"1.1": 2000, "3.1": 2000, "4.1": 2000, "4.2": 5, "5.1": 6, "7.1": 1000}, "conversion")
    print("C1 items 5/1/1/1, rows 5/1/1, atoms 2/2/2/2; U=2000ms roots alpha,beta; 3/5 registered, 1/5 complete")

    frozen = freeze(raw)
    one = replay(frozen, raw, "1234")
    check(one["pending"] == list("5678"), "cursor")
    rejected(lambda: replay(frozen, raw, "59", one), "unknown_item")
    check(one["pending"] == list("5678") and set(one["staged"]) == set("1234"), "partial commit")
    check(derive(raw, order=["1234", "876543"]) == base, "overlap")
    rejected(lambda: derive(raw, order=["1234"]), "incomplete")
    changed = sample()
    changed["intake"][3]["payload"] = "U:duration:2001:ms|V:power:5:hp"
    rejected(lambda: replay(frozen, changed, "5", one), "different_batch")
    branch = derive(changed)
    check(all(x["status"] == "conflict" for x in branch["fields"] if x["obj"] == "U")
          and branch["quality"]["builds"]["G1"]["complete"] == 0, "one millisecond")
    changed = sample()
    changed["M"]["rules"]["preparation_ms"] = 6001
    rejected(lambda: replay(frozen, changed, "4", one), "different_batch")
    changed = sample()
    changed["documents"]["match"]["known_ms"] += 1
    rejected(lambda: replay(frozen, changed, "4", one), "different_batch")
    changed = sample()
    changed["grants"]["beta"]["generation"] += 1
    rejected(lambda: replay(frozen, changed, "4", one), "permission_drift")
    rejected(lambda: replay(frozen, raw, "4", one, {"alpha"}), "permission_drift")
    print("C2 restart 1234+876543 matches full; atomic failure, altered field, parent rule, observation or grant blocked")

    for token, reason in [("V:power::hp", "number"), ("V:power:4:s", "unit_or_field"),
                          ("V:power:1:hp|V:power:1:hp", "duplicate_field")]:
        changed = sample()
        changed["intake"][4]["payload"] = token
        check(derive(changed)["gaps"]["5.1"] == reason, token)
    changed["intake"][4]["payload"] = "V:power:0:hp"
    check(any(v["id"] == "5.1" and v["value"] == 0 for v in derive(changed)["fields"]), "real zero")
    changed = sample()
    changed["intake"][1]["payload"] = "U:duration:2:ms"
    check(derive(changed)["ledger"]["items"]["2"] == "isolated", "false retransmission")
    changed = sample()
    changed["intake"] = changed["intake"][:-1]
    changed["stops"] = {}
    check(derive(changed)["gaps"]["row/6"] == "schema", "old parser")
    changed["version"]["parser"] = "p2"
    check(any(x["id"] == "6.1" and x["value"] == 3000 for x in derive(changed)["fields"]), "p2")
    changed["intake"].append(raw["intake"][-1])
    check("6.1" not in derive(changed)["ledger"]["atoms"], "control")
    changed["stops"] = raw["stops"]
    check("6.1" not in derive(changed, {"zeta"})["ledger"]["atoms"], "remove control")
    for refs, reverse, answer in [
        ({"A": [], "B": ["A"]}, {"A": {"B"}, "B": set()}, "ok"),
        ({"B": ["A"]}, {}, "orphan"),
        ({"A": [], "B": ["A"]}, {"A": set(), "B": set()}, "wrong_reverse"),
        ({"A": ["B"], "B": ["A"]}, {"A": {"B"}, "B": {"A"}}, "cycle")]:
        check(preflight(refs, reverse) == answer, answer)
    print("C3 units, zero, malformed duplicates, v2 isolation/repair/withdrawal, orphan, inverse and cycle checked")

    for attr in ["language", "text", "where", "build"]:
        edited = sample()
        del edited["documents"]["bulletin"][attr]
        check(set(derive(edited)["documents"]) == {"match", "correction"}, "translation bypass")
    check(len(base["documents"]["translation"]["e65"]) == 2, "translation origin")
    check(base["documents"]["match"]["body"] == dict(total_ms=3000, wait_ms=1000, work_ms=2000), "clock")
    check("match" not in derive(raw, cutoff=7099)["documents"], "future observation")
    edited = sample()
    edited["documents"]["match"]["generation"] = 2.0
    check("match" not in derive(edited)["documents"], "nonintegral generation")
    edited = sample()
    del edited["documents"]["match"]["started_ms"]
    check(derive(edited)["documents"]["match"]["body"] ==
          dict(total_ms=3000, wait_ms=None, work_ms=None), "cannot infer wait")
    edited["documents"]["bulletin"]["text"] = "Change to 4 s."
    check("translation" not in derive(edited)["documents"], "stale translation")
    check("translation" not in derive(raw, {"bulletin"})["documents"], "rights inheritance")
    check("bulletin" in derive(raw, {"translation"})["documents"], "reverse rights")
    denied = derive(raw, {"alpha"})
    verify(raw, denied, {"alpha"})
    check(roots(denied) == {"beta"} and "alpha" not in str(denied), "withdrawn alpha")
    check(not roots(derive(raw, {"alpha", "beta"})), "all U withdrawn")
    check(not derive(raw, {"gamma"})["quality"]["objects"]["G1.V"]["complete"], "pending N26")
    edited = sample()
    edited["grants"]["alpha"]["purposes"] = ["analysis"]
    check(roots(derive(edited)) == {"beta"}, "different purpose")
    edited["purpose"] = "analysis"
    check(roots(derive(edited)) == {"alpha", "beta"}, "analysis")
    for time in [19, 1000]:
        edited["clock"] = time
        rejected(lambda: derive(edited), "unavailable")
    rejected(lambda: derive(raw, {"actor"}), "unavailable")
    print("C4 3000=1000+2000ms; 7099 hidden/7100 known; translation follows source; permission windows, purposes and N26 checked")

    def elapsed(bundle):
        r = bundle["rules"]
        if not r:
            return None
        whole, remainder = divmod(bundle["distance"] * 1000, r["speed_u_per_s"])
        return r["preparation_ms"] + whole + int(remainder > 0)

    def times(bundle):
        return {k: elapsed(v) for k, v in bundle.items()}

    check(times(base["routes"]["M"]) ==
          {"G1.outer": 42000, "G2.outer": 50000, "G1.short": 18000, "G2.short": 18000}, "layout")
    drop = derive(raw, {"M.G2.outer"})
    check(drop["routes"]["M"] == {k: v for k, v in base["routes"]["M"].items() if k != "G2.outer"},
          "other routes")
    verify(raw, drop, {"M.G2.outer"})
    partial = derive(raw, {"M", "I.R"})["routes"]
    check(not partial["M"] and times(partial["I"]) == {"G1.outer": None}, "distance only")
    check(times(derive(raw, {"M"})["routes"]["I"]) == {"G1.outer": 42000}, "independent proof")
    edited = sample()
    edited["M"]["layouts"]["G2"]["outer_u"] = 96
    check(times(derive(edited)["routes"]["M"])["G2.outer"] == 48000, "revised distance")
    del edited["M"]["rules"]["preparation_ms"]
    check(set(times(derive(edited)["routes"]["M"]).values()) == {None}, "missing preparation")
    print("C5 M G1 42000/18000 G2 50000/18000ms; withdraw child leaves 3; parent leaves 0; I 84 alone insufficient; I+R 42000")
    for scenario in ("scale", "lost", "hit", "locator", "claim"):
        bad = deepcopy(base)
        victim = bad["fields"][0]
        if scenario == "scale":
            victim["value"] = 2
        elif scenario == "lost":
            victim["deps"].pop()
        elif scenario == "hit":
            bad["links66"][victim["deps"][0]]["hits"] = 0
        elif scenario == "locator":
            bad["links65"][victim["e65"]]["locator"] = "row/1/2"
        else:
            bad["quality"]["objects"]["G1.V"]["complete"] = True
        del bad["digest"]
        bad["digest"] = digest(bad)
        try:
            verify(raw, bad)
        except AssertionError as exc:
            check(str(exc) == "replay drift", scenario)
        else:
            raise AssertionError("bad reconstruction accepted")
    print("C6 re-sealed false values, edges, hit count, locator and coverage rejected")
    clips = [{"match": "O9", "build": "G1", "clip": name} for name in ("first", "again", "edit")]
    clips.append({"match": "O10", "build": None, "clip": "other"})
    check(track_scope(clips, {"O9"}) == ({"O9"}, set()), "seen clip")
    ask = dict(match="O9", build="G1", view="A", attacker="a@2", projectile="p@1", target="b@1",
               settlement_ms=8100)
    event = dict(ask, hit=True, settled_hp=3)
    check(actual_hit(ask, event) == 3, "hit")
    for field in [*ask, "hit", "settled_hp"]:
        check(actual_hit(ask, {k: v for k, v in event.items() if k != field}) is None, field)
    print("C7 three clips -> one known match, no unseen transfer; missing projectile or settlement blocks actual hit")
    print("C output", base["digest"])




def details(c, e65, deps):
    """本次正向使用的最小清单；不携带同批无关原件或授权。"""
    anchors = {k: c["links65"][k] for k in e65}
    readings = {k: c["links66"][k] for k in deps}
    sources = {a["source"] for a in anchors.values()}
    sources.update(e["input"] for e in readings.values() if e["role"] in ("parent", "negative"))
    grants = {e["input"] for e in readings.values() if e["role"] == "rights"}
    summary = dict(links65=anchors, links66=readings, records19={k: c["records19"][k] for k in sources},
                   grants={k: c["grants"][k] for k in grants},
                   stamps={k: c["stamps"][k] for k in grants - {"actor"}},
                   clock=c["clock"], purpose=c["purpose"], version=c["version"])
    if any(e["consumer"] == "match" for e in readings.values()):
        summary["cutoff"] = c["cutoff"]
    if not check_details(summary, c["purpose"], c["clock"]):
        raise ValueError("bad_details")
    return deepcopy(summary)


def check_details(summary, purpose, use_at):
    """复核一个输出字段实际用到的证据链。整批其他分区的到期不影响本项。"""
    try:
        return _detail_ok(summary, purpose, use_at)
    except (AttributeError, KeyError, TypeError, ValueError, IndexError):
        return False


def _detail_ok(data, purpose, use_at):
    clock, grants, stamps = data["clock"], data["grants"], data["stamps"]
    records, anchors, reads = data["records19"], data["links65"], data["links66"]
    if (not quantity(clock) or not quantity(use_at) or use_at < clock or purpose != data["purpose"]
            or not reads or not records or set(grants) != set(stamps) | {"actor"}
            or any(not permitted(grants, stamps, k, clock, purpose) for k in stamps)
            or any(not allowed(g, k, use_at, purpose) for k, g in grants.items())):
        return False
    for key, item in records.items():
        if (key != "19/" + digest(item) or item["origin"] not in stamps
                or any(not quantity(item[k]) or item[k] != t for k, t in stamps[item["origin"]].items())):
            return False
    match_reads = [e for e in reads.values() if e["consumer"] == "match"]
    has_match = bool(match_reads)
    if has_match and sum(e["role"] in ("raw", "negative") for e in match_reads) != 1:
        return False
    if has_match != ("cutoff" in data) or (has_match and (
            not quantity(data["cutoff"]) or data["cutoff"] >= 2**63-1)):
        return False
    touched = set()
    needed, seen = defaultdict(set), defaultdict(set)
    material = set()
    for key, edge in reads.items():
        role, target, consumer = edge["role"], edge["input"], edge["consumer"]
        window = [0, data["cutoff"] + 1] if consumer == "match" else None
        if (key != "66/" + digest(edge) or edge["window"] != window or not quantity(edge["hits"])
                or edge["hits"] != (0 if role == "negative" else 1) or edge["port"] != "C1"
                or not quantity(edge["selected_at"]) or edge["selected_at"] != clock):
            return False
        if role == "raw":
            anchor = item = anchors[target]
            source = records[anchor["source"]]
            touched.add(target)
            material.add(anchor["source"])
            origin = source["origin"]
            if (target != "65/" + digest(anchor) or anchor["locator"] != edge["selector"]
                    or not quantity(anchor["available_at"]) or anchor["available_at"] != source["available"]
                    or (origin == "match") != (consumer == "match")):
                return False
            if origin == "match" and not (quantity(anchor["observed_ms"]) and quantity(anchor["known_ms"])
                    and anchor["observed_ms"] <= anchor["known_ms"] <= data["cutoff"]):
                return False
            if origin in {"M.R", "I.R"} and anchor["locator"] == "/rules" and (
                    anchor["source_digest"] != source["source_hash"]
                    or consumer not in {origin[0] + "." + k for k in BRANCHES[origin[0]]}):
                return False
            needed[consumer].update({("rights", origin, origin), ("rights", "actor", origin)})
            parent = parent_of(origin)
            if parent in BRANCHES:
                needed[consumer].update({("rights", parent, origin), ("parent", parent, origin)})
            if origin == "translation":
                needed[consumer].add(("rights", "bulletin", "bulletin"))
        elif role == "negative":
            item = records[target]
            material.add(target)
            if consumer == "match":
                if (item["origin"] != "match" or item["build"] != "G1"
                        or digest(edge["selector"]) != digest(OBS_QUERY)):
                    return False
            else:
                family, _, route = consumer.partition(".")
                if route not in BRANCHES.get(family, ()) or item["origin"] != consumer:
                    return False
                paths = distance_paths(route)
                query = edge["selector"]
                if (item["build"] != route.split(".")[0] or query["locator"] not in paths[1:]
                        or query != dict(locator=query["locator"], target=paths[-1])
                        or item["source_hash"] != digest(dict(query=query, projection={}))):
                    return False
                needed[consumer].update({("rights", family, consumer), ("parent", family, consumer)})
            needed[consumer].update({("rights", consumer, consumer), ("rights", "actor", consumer)})
        elif role == "rights":
            item = grants[target]
            seen[consumer].add((role, target, edge["selector"]))
        elif role == "parent":
            ancestor = records[target]["origin"]
            material.add(target)
            item = sorted(BRANCHES[ancestor]) + ["R"]
            if records[target]["source_hash"] != digest(item):
                return False
            seen[consumer].add((role, ancestor, edge["selector"]))
        else:
            return False
        unsigned = {k: v for k, v in edge.items() if k != "fingerprint"}
        if edge["fingerprint"] != digest([unsigned, item, purpose, data["version"]]):
            return False
    rights = {k for group in seen.values() for role, k, _ in group if role == "rights"}
    return (seen == needed and set(anchors) == touched and set(grants) == rights
            and set(records) == material)


def review_distance(c, family, key, use_at=None):
    """受托编辑从可信批取单支诊断。核当次权限，再按实读位置重建该支凭据。"""
    try:
        name = family + "." + key
        if name not in c.get("distance_issues", {}):
            return None
        at = c["clock"] if use_at is None else use_at
        if (key not in BRANCHES[family] or not quantity(at) or at < c["clock"]
                or not permitted(c["grants"], c["stamps"], name, c["clock"], c["purpose"])
                or not all(allowed(c["grants"].get(n), n, at, c["purpose"])
                           for n in ("actor", family, name))):
            raise ValueError("unavailable")
        issue = c["distance_issues"][name]
        probe = {k: issue[k] for k in ("locator", "reason", "raw", "raw_type") if k in issue}
        rebuilt = dict(links65={}, links66={}, records19={},
                       **{k: c[k] for k in ("stamps", "grants", "clock", "purpose", "version")})
        expected = distance_problem(rebuilt, family, key, probe)
        gap = "distance_conflict" if expected["status"] == "conflict" else "missing_distance"
        if (key in c["routes"][family] or c["gaps"].get(name) != gap
                or digest(issue) != digest(expected)
                or {k for k, e in c["links66"].items() if e["consumer"] == name} != set(expected["deps"])):
            raise ValueError("bad_distance")
        pack = details(c, issue["e65"], issue["deps"])
        if (not check_details(pack, c["purpose"], at) or
                any(digest(pack[k]) != digest(rebuilt[k]) for k in ("records19", "links65", "links66"))):
            raise ValueError("bad_distance")
        return deepcopy(issue)
    except (AttributeError, KeyError, IndexError, TypeError) as fault:
        raise ValueError("bad_distance") from fault


def review_route(c, family, key, use_at=None):
    """仅供持有该支路和规则读取权的编辑核查。应先从可信输入 verify 整批。"""
    try:
        row = c["routes"][family][key]
        if "review" not in row:
            return None
        name, common = family + "." + key, family + ".R"
        at = c["clock"] if use_at is None else use_at
        if (key not in BRANCHES[family] or not quantity(at) or at < c["clock"]
                or not all(allowed(c["grants"].get(n), n, at, c["purpose"])
                           for n in ("actor", family, name, common))):
            raise ValueError("unavailable")
        issue = row["review"]
        if (row["rules"] is not None or not quantity(row["distance"], 1)
                or row["e65"] != row["dist65"] or row["deps"] != row["distdeps"]
                or set(issue) != {"status", "conflicts", "missing", "raw", "e65", "deps"}
                or issue["raw"] is None):
            raise ValueError("bad_review")
        conflicts, missing = rule_issues(issue["raw"])
        if (not (conflicts or missing) or issue["conflicts"] != conflicts or issue["missing"] != missing
                or issue["status"] != ("conflict" if conflicts else "unverified")
                or c["gaps"].get(name) != ("rule_conflict" if conflicts else "missing_rule")):
            raise ValueError("bad_review")
        build, branch = key.split(".")
        pointer = "/layouts/" + build + "/" + branch + "_u"
        for origin, proof65, deps, locator, payload in (
                (name, row["dist65"], row["distdeps"], pointer, row["distance"]),
                (common, issue["e65"], issue["deps"], "/rules", issue["raw"])):
            pack = details(c, proof65, deps)
            if (not check_details(pack, c["purpose"], at) or len(proof65) != 1 or len(deps) != 5
                    or len(pack["links66"]) != 5 or set(pack["grants"]) != {"actor", family, origin}
                    or any(edge["consumer"] != name for edge in pack["links66"].values())):
                raise ValueError("bad_review")
            anchor = pack["links65"][proof65[0]]
            record = pack["records19"][anchor["source"]]
            content = payload if origin == common else {locator: payload}
            if (anchor["locator"] != locator or anchor["source_digest"] != digest(payload)
                    or record["origin"] != origin or record["source_hash"] != digest(content)
                    or record["build"] != (None if origin == common else build)):
                raise ValueError("bad_review")
        return deepcopy(issue)
    except (AttributeError, KeyError, IndexError, TypeError) as fault:
        raise ValueError("bad_review") from fault


def validate(c, use_at=None):
    """整批结构核对，具体原件须再经 verify 从冻结输入重取。"""
    try:
        clock = c["clock"]
        at = clock if use_at is None else use_at
        if (c["digest"] != digest({k: v for k, v in c.items() if k != "digest"})
                or not quantity(c["cutoff"]) or c["cutoff"] >= 2**63-1
                or not quantity(at) or at < clock or c["grants"].keys() != c["stamps"].keys() | {"actor"}
                or any(not permitted(c["grants"], c["stamps"], k, clock, c["purpose"]) for k in c["stamps"])
                or any(not allowed(g, k, at, c["purpose"]) for k, g in c["grants"].items())):
            return False
        members = {f"{family}.{key}" for family, keys in BRANCHES.items() for key in keys}
        issues = c.get("distance_issues", {})
        if not isinstance(issues, dict) or not issues.keys() <= members:
            return False
        for name in members:
            family, key = name.split(".", 1)
            if name in issues:
                review_distance(c, family, key, at)
            elif key in c["routes"][family]:
                if (not quantity(c["routes"][family][key]["distance"], 1)
                        or c["gaps"].get(name) in ("distance_conflict", "missing_distance")):
                    return False
            elif (any(e["consumer"] == name for e in c["links66"].values())
                  or c["gaps"].get(name) != ("missing_distance" if name in c["grants"] else None)):
                return False
        if not c["links66"]:
            return (not c["links65"] and not c["records19"] and not c["documents"]
                    and ("match" not in c["grants"] or "match" in c["gaps"]))
        match_reads = [e for e in c["links66"].values() if e["consumer"] == "match"]
        if (any(e["role"] == "raw" for e in match_reads) != ("match" in c["documents"])
                or not match_reads and "match" in c["grants"] and "match" not in c["gaps"]):
            return False
        reused = {k for k, e in c["links66"].items()
                  if e["consumer"] in members and e["role"] == "raw" and e["selector"] == "/rules"}
        accounted = set()
        for family, routes in c["routes"].items():
            for key, row in routes.items():
                if "review" in row:
                    issue = review_route(c, family, key, at)
                    accounted.update(set(issue["deps"]) & reused)
                elif (c["gaps"].get(family + "." + key) == "rule_conflict"
                      or row["rules"] is not None and not valid_rules(row["rules"])):
                    return False
        if reused != accounted:
            return False
        proof_items = details(c, c["links65"], c["links66"])
        return proof_items["records19"] == c["records19"]
    except (AttributeError, KeyError, TypeError, ValueError, IndexError):
        return False


def retest():
    # T052 退回项，先核单侧，再由独立的组间演练查实际接收端。
    base = derive(sample())
    alternate = derive(sample(), cutoff=7101)
    check(base["digest"] != alternate["digest"] and base["fields"] == alternate["fields"], "window identity")
    for known in (7099, 7100, 7101):
        raw = sample()
        raw["documents"]["match"]["known_ms"] = known
        for cutoff in (7099, 7100, 7101):
            c = derive(raw, cutoff=cutoff)
            check(validate(c) and c["cutoff"] == cutoff, "window")
            if known > cutoff:
                check("match" not in c["documents"], "post-cutoff")
                continue
            observed = c["documents"]["match"]
            refs = details(c, observed["e65"], observed["deps"])
            check(all(e["window"] == [0, cutoff + 1] for e in refs["links66"].values()), "cutoff edge")
            check(refs["cutoff"] == cutoff and check_details(refs, "wiki", 30), "cutoff passed")
            refs["cutoff"] += 1
            check(not check_details(refs, "wiki", 30), "stale window")
    for invalid in (True, -1, 7100.0, "7100", None):
        rejected(lambda: derive(sample(), cutoff=invalid), "cutoff")
    raw = sample()
    raw["documents"]["match"]["where"] = "O9/sideA/row5"
    c = derive(raw)
    locator = c["links65"][c["documents"]["match"]["e65"][0]]["locator"]
    check(locator.endswith("row5"), "do not force match with the editor ticket")
    print("C8 3x3 cutoff/known, adjacent scope, row5 locator and 5 invalid cuts checked")

    for text, counts, outside in (
            ("U:power:7:hp|V:power:6:s", (0, 0), ["G2.U.power"]),
            ("U:power:7:hp|U:duration:0:ms|V:power:6:s", (1, 1), ["G2.U.power"]),
            ("U:power:7:hp|W:power:9:hp|V:duration:1:s", (1, 0), ["G2.U.power", "G2.W.power"]),
            ("V:duration:1:s|V:power:6:hp", (1, 1), [])):
        raw = sample()
        raw["intake"][6]["payload"] = text
        result = derive(raw)
        q = result["quality"]
        check(q["builds"]["G2"] == dict(expected=2, registered=counts[0], complete=counts[1], conflicts=0)
              and q["outside"] == outside, "catalog membership")
        check(len(result["pending_fields"]) == len(outside) and validate(result), "pending extras")
    raw = sample()
    raw["catalog"]["G1"]["V"] = ["duration"]
    q = derive(raw)["quality"]
    check(q["outside"] == ["G1.V.power"] and q["builds"]["G1"]["conflicts"] == 0
          and q["builds"]["G1"]["registered"] == 1, "out-of-domain conflict")
    raw["catalog"] = None
    no_list = derive(raw)
    check(not no_list["fields"] and no_list["quality"]["expected"] is None and
          len(no_list["quality"]["registered"]) == 3, "unknown denominator")
    print("C9 outside only 0/2; mixed, extra conflict and unknown denominator excluded")

    for purpose in ("wiki", "analysis"):
        for role in ("actor", "alpha", "M", "M.R", "M.G1.outer", "translation", "match"):
            for start, end in ((10, 18), (18, 31), (19, 31), (30, 31), (31, 32), (18, 30)):
                raw = sample()
                raw["purpose"] = purpose
                raw["grants"][role]["valid"] = [start, end]
                valid = start <= 18 and end > 30
                if role == "actor" and not valid:
                    rejected(lambda: derive(raw), "unavailable")
                else:
                    c = derive(raw)
                    check((role in c["grants"]) == valid and validate(c), "grant and capture")
                    if role == "M.R" and not valid:
                        check(all(row["rules"] is None for row in c["routes"]["M"].values()),
                              "retain independent distance only")
                    if role == "alpha" and not valid:
                        check({row["root"] for row in c["fields"] if row["obj"] == "U"} == {"beta"},
                              "independent field")
        raw = sample()
        raw["purpose"] = purpose
        raw["grants"]["M.R"]["valid"] = [30, 40]
        raw["stamps"]["M.R"] = dict(acquired=30, available=30)
        c = derive(raw)
        branch = c["routes"]["M"]["G1.outer"]
        complete = details(c, branch["e65"], branch["deps"])
        distance = details(c, branch["dist65"], branch["distdeps"])
        check(all(check_details(complete, purpose, at) == (30 <= at < 40) for at in (29, 30, 39, 40)),
              "use-at boundary")
        check(check_details(distance, purpose, 40) and "M.R" not in distance["grants"]
              and not validate(c, 40), "expiry per-item")
        check(all(e["available_at"] == 30 for e in complete["links65"].values() if
                  e["locator"].startswith("/rules/")), "reacquired")
        invalid = deepcopy(complete)
        del invalid["grants"]["M"]
        check(not check_details(invalid, purpose, 30), "parent grant")
        for times in ((30, 31), (30, 29), (True, 30), (30, 30.0)):
            raw["stamps"]["M.R"] = dict(zip(("acquired", "available"), times))
            check("M.R" not in derive(raw)["stamps"], "invalid stamps")
        raw = sample()
        raw["purpose"] = purpose
        raw["stamps"]["M"] = dict(acquired=30, available=30)
        check(not derive(raw)["routes"]["M"], "parent too late")
        for name in ("M.R", "M.G1.outer"):
            raw["stamps"][name] = dict(acquired=30, available=30)
        ready = derive(raw)
        check(set(ready["routes"]["M"]) == {"G1.outer"} and validate(ready), "parent and two children")
        raw["grants"]["M"]["acquire"] = False
        check(not derive(raw)["routes"]["M"], "cannot collect")
    print("C10 2 purposes x 7 authorities x 6 time bounds; reacquisition, expiry and prior authority checked")

    siblings = exposure("FG-02/B")
    check(siblings == {"FG-02/B", "FG-02", "series-2"} and
          siblings & exposure("FG-02/A") == {"FG-02", "series-2"}, "same match")
    check(siblings & exposure("FG-03/A") == {"series-2"}, "same series")
    check(not siblings & exposure("FG-04/A") and exposure("missing") is None, "unseen or unknown")
    check(exposure("bankB/q9") >= siblings | {"clip-2", "bankA/q1"}
          and exposure("bankB/multi") >= siblings | exposure("FG-01/A"), "combined roots")
    check(exposure("op-1") & exposure("op-2") >= siblings, "renumber")
    changed = Path(__file__).with_name("12C-roots.json").read_bytes().replace(b'["FG-02"]', b'[]')
    check(_exposure_from("FG-02/B", sample()["class_roots"], changed) is None, "stale root index")
    print("C11 edition class-roots@1: same match, series, other library, union, reassignment and gaps")


def scan_tests():
    """同一输出、不同扫描条件及补证的反向回查。"""
    def lookup(known, cutoff, withdrawn=(), purpose="wiki"):
        source = sample()
        source["purpose"] = purpose
        source["documents"]["match"]["known_ms"] = known
        out = derive(source, withdrawn, cutoff)
        check(validate(out), "scanned ledger")
        edges = {k: e for k, e in out["links66"].items() if e["consumer"] == "match"}
        return source, out, edges

    source, empty, reads = lookup(7101, 7100)
    negative, = (e for e in reads.values() if e["role"] == "negative")
    check(negative["hits"] == 0 and negative["window"] == [0, 7101], "authorized empty")
    key = negative["input"]
    check(empty["records19"][key]["source_hash"] == digest(source["documents"]["match"]), "snapshot")
    check(not any(e["source"] == key for e in empty["links65"].values()), "no source citation")
    check("match" not in empty["documents"] and "known_ms" not in str(reads), "no observation")
    check({e["input"] for e in reads.values() if e["role"] == "rights"} == {"actor", "match"},
          "both authorities")
    for known, end, purpose in ((7102, 7100, "wiki"), (7101, 7099, "wiki"), (7101, 7100, "analysis")):
        _, other, others = lookup(known, end, purpose=purpose)
        check("match" not in other["documents"] and other["digest"] != empty["digest"],
              "same empty observation")
        changed, = (e for e in others.values() if e["role"] == "negative")
        check(changed["fingerprint"] != negative["fingerprint"], "scope must be bound")
        check((changed["input"] != key) == (known != 7101), "snapshot changed only on replacement")
    _, restored, edges = lookup(7100, 7100)
    old_readers = {e["consumer"] for e in empty["links66"].values() if e["input"] == key}
    check(old_readers == {"match"} and restored["documents"]["match"]["body"]["total_ms"] == 3000,
          "reselect consumers after a correction")
    check(all(e["hits"] == 1 and e["window"] == [0, 7101] for e in edges.values()), "recovered read")
    _, blocked, stopped = lookup(7100, 7100, {"match"})
    check(not stopped and "match" not in blocked["documents"] and
          not any(v["origin"] == "match" for v in blocked["records19"].values()), "denial is not zero")
    limited = derive(source, set(source["grants"]) - {"actor", "match"})
    check(validate(limited) and not limited["links65"] and len(limited["links66"]) == 3, "only empty")
    forged = deepcopy(empty)
    forged["links66"] = {k: e for k, e in forged["links66"].items() if e["role"] != "negative"}
    del forged["digest"]
    forged["digest"] = digest(forged)
    check(not validate(forged), "orphaned authorization")
    print("C12 O9 empty scan, snapshot and window changes, correction and denial checked")


def route_issue_tests():
    """整份规则的错项、缺项、证据、重取和实际读取权限。"""
    family, key = "M", "G1.outer"
    baseline = sample()
    wrong = dict(rounding="floor_ms", endpoint="exclusive", motion="fast", party=3,
                 short_only_if_clear=False, speed_u_per_s=0, preparation_ms=True)
    original = derive(baseline)["routes"][family][key]
    pairs = 0
    for bad, value in wrong.items():
        reason = "wrong_type" if bad == "preparation_ms" else "wrong_value"
        for absent in wrong:
            if bad == absent:
                continue
            r = deepcopy(baseline)
            rules = r[family]["rules"]
            rules[bad] = value
            del rules[absent]
            c = derive(r)
            issue = review_route(c, family, key)
            check(issue["status"] == "conflict" and issue["conflicts"] == {bad: reason}
                  and issue["missing"] == {absent: "absent"}, "lost mixed conditions")
            row = c["routes"][family][key]
            check(row["rules"] is None and row["dist65"] == original["dist65"]
                  and row["distdeps"] == original["distdeps"], "distance mixed with rules")
            anchor = c["links65"][issue["e65"][0]]
            check(anchor["source_digest"] == digest(rules) and anchor["locator"] == "/rules"
                  and c["records19"][anchor["source"]]["origin"] == "M.R", "missing source")
            pairs += 1

    r = sample()
    rules = r["M"]["rules"]
    rules.update(party=4.0, speed_u_per_s=True, preparation_ms=-1, endpoint=None, spare=1)
    del rules["rounding"]
    c = derive(r)
    verify(r, c)
    issue = review_route(c, family, key)
    check(issue["missing"] == {"endpoint": "null", "rounding": "absent"}
          and issue["conflicts"] == {"party": "wrong_type", "speed_u_per_s": "wrong_type",
                                      "preparation_ms": "wrong_value", "spare": "unexpected"},
          "partial diagnostics")
    for part in ("raw", "missing", "conflicts", "e65", "deps", "review"):
        changed = deepcopy(c)
        route = changed["routes"][family][key]
        if part == "review":
            del route[part]
        elif part in ("e65", "deps"):
            route["review"][part].pop()
        else:
            route["review"][part].clear()
        del changed["digest"]
        changed["digest"] = digest(changed)
        check(not validate(changed), "forged issue " + part)

    for domain in ("actor", "M", "M.R", "M.G1.outer"):
        expiring = deepcopy(r)
        expiring["grants"][domain]["revoked_at"] = 31
        prior = derive(expiring)
        check(review_route(prior, family, key, 30) is not None, "early denial")
        rejected(lambda: review_route(prior, family, key, 31), "unavailable")
    check("review" not in derive(r, {"M.R"})["routes"][family][key], "withdrawn rule read")
    check(key not in derive(r, {"M.G1.outer"})["routes"][family], "withdrawn branch read")
    r["M"]["rules"] = {}
    missing = review_route(derive(r), family, key)
    check(missing["status"] == "unverified" and len(missing["missing"]) == 7, "empty export")
    r["M"]["rules"] = None
    check(review_route(derive(r), family, key) is None, "invented file")
    r["M"]["rules"] = []
    check(review_route(derive(r), family, key)["conflicts"] == {"/rules": "wrong_type"}, "type")
    r["M"]["rules"] = deepcopy(baseline["M"]["rules"])
    r["M"]["rules"]["preparation_ms"] = 1
    restored = derive(r)
    check(review_route(restored, family, key) is None
          and restored["routes"][family][key]["rules"]["preparation_ms"] == 1, "new revision")
    print("C13", pairs, "mixed rule pairs, multi-cause, evidence, 6 forgeries, expiry and repair")


def distance_tests():
    """从合法投影分辨未取得、查空、显式空、错型、越界和有效正距。"""
    class Hidden:
        def __deepcopy__(self, memo):
            raise AssertionError("unneeded content")

    class PrivateBranch(dict):
        def __contains__(self, k):
            if k != "outer_u":
                raise AssertionError("other branch")
            return super().__contains__(k)

        def __getitem__(self, k):
            if k != "outer_u":
                raise AssertionError("other branch")
            return super().__getitem__(k)

    key, name = "G1.outer", "M.G1.outer"
    others = {"M." + k for k in BRANCHES["M"] if k != key}
    maximum = 2**63 - 1
    values = [("absent", "absent"), (None, "null"), (0, "wrong_value"), (-1, "wrong_value"),
              (maximum + 1, "wrong_value"), (True, "wrong_type"), (False, "wrong_type"),
              (1.0, "wrong_type"), ("", "wrong_type"), ("1", "wrong_type"),
              ([Hidden()], "wrong_type"), ({"other": Hidden()}, "wrong_type"), (1, "ok"), (maximum, "ok")]
    for value, reason in values:
        r = sample()
        layer = r["M"]["layouts"]["G1"] = PrivateBranch(short_u=Hidden())
        if value != "absent":
            layer["outer_u"] = value
        if reason != "ok":
            r["M"]["rules"] = Hidden()
        c = derive(r, others)
        verify(r, c, others)
        issue = review_distance(c, "M", key)
        check(any(x["origin"] == "M.R" for x in c["records19"].values()) == (reason == "ok"),
              "wrong rule read")
        if reason == "ok":
            check(not issue and c["routes"]["M"][key]["distance"] == value, "positive boundary")
            continue
        check(not c["routes"]["M"] and issue["reason"] == reason, "wrong classification")
        proof_item = details(c, issue["e65"], issue["deps"])
        check(len(proof_item["links65"]) == int(reason != "absent") and len(issue["deps"]) == 5
              and set(proof_item["grants"]) == {name, "actor", "M"}
              and proof_item["records19"][issue["ref19"]]["origin"] == name, "wrong evidence")
    r = sample()
    r["M"]["layouts"]["G1"] = [Hidden()]
    c = derive(r)
    verify(r, c)
    check(set(c["routes"]["M"]) == {"G2.outer", "G2.short"} and key in c["routes"]["I"]
          and review_distance(c, "M", key)["raw_type"] == "array", "sibling isolation")
    r["M"] = None
    c = derive(r)
    check(not c.get("distance_issues") and not any(x["origin"].startswith("M")
          for x in c["records19"].values()), "invented source")

    r = sample()
    del r["M"]["layouts"]["G1"]["outer_u"]
    c = derive(r)
    for part in ("deps", "reason", "locator", "target", "ref19", "raw"):
        forged = deepcopy(c)
        issue = forged["distance_issues"][name]
        if part == "deps":
            issue[part].pop()
        else:
            issue[part] = None
        del forged["digest"]
        forged["digest"] = digest(forged)
        check(not validate(forged), "forged distance " + part)
    for subject in ("actor", "M", name):
        change = deepcopy(r)
        change["grants"][subject]["revoked_at"] = 31
        prior = derive(change)
        check(review_distance(prior, "M", key, 30)["reason"] == "absent", "early denial")
        rejected(lambda: review_distance(prior, "M", key, 31), "unavailable")
    check(review_distance(derive(r, {name}), "M", key) is None, "withdrawn lookup")
    r["M"]["layouts"]["G1"]["outer_u"] = 84
    recovered = derive(r)
    check(review_distance(recovered, "M", key) is None and recovered == derive(sample()), "repair")
    print("C14", len(values), "distance inputs, limited reads, evidence, isolation, 6 forgeries and repair")


if __name__ == "__main__":
    test()
    retest()
    scan_tests()
    route_issue_tests()
    distance_tests()
