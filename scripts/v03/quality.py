"""Candidate scope and independently enumerated checks, shared by run and replay."""
import json
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(BASE / name) for name in ("scripts/v02", "tests/v02")]
import gate
from importlib.util import spec_from_file_location, module_from_spec
_spec = spec_from_file_location("v02verify", BASE / "scripts/v02/verify.py")
old = module_from_spec(_spec)
_spec.loader.exec_module(old)
from gate import require, digest, file_digest, canonical, fingerprint

TESTS = BASE / "tests/v03"
DOC = BASE / "docs/versions/v0.3"
DESIGN = "5445142c0ad907444807bc26ec6a25b46662dc9ad506b549dfc41b6ad656d2f9"
LEGACY = "361b009124dfa872829d4b9ade0204502150c4550f2af38396b1bcda8c74119d"
GAMES = set("00049 00123 03048 01846 01927 02368 KotD4".split())
CASES = {"product.F08": "history", "tech.I5": "sync", "tech.E3": "history",
         "tech.D2": "events", "tech.D6": "views upgrade", "tech.V3": "events damaged",
         "tech.V5": "events views", "tech.V7": "upgrade migration isolated damaged",
         "tech.S4": "isolated"}
SPLIT = {"product.F08", "tech.E3"}
E2E = {"test_" + name for names in CASES.values() for name in names.split()}
SAFETY = {"test_scope03", "test_evidence03"}
PACKAGES = [*old.PACKAGES, "./scripts/v03perf"]


def scope(trace, assignments, links, baseline):
    result = {}
    approved = {r["需求"]: r for r in assignments if r["目标期"] == "V0.3"}
    require(approved.keys() == CASES.keys() and len(trace) == len(CASES), "V0.3 assignments")
    require(len({r["ID"] for r in baseline}) == len(baseline) == 159 and
            CASES.keys() <= {r["ID"] for r in baseline}, "baseline")
    for item in trace:
        key = item["需求"]
        require(key in CASES and key not in result and all((v or "").strip() for v in item.values()),
                "missing/duplicate AC")
        require(item["设计入口"] == approved[key]["设计入口"] and
                item["判定范围"] == ("分项" if key in SPLIT else "正式"), "scope")
        deps = item["依赖"].split()
        require(deps == approved[key]["依赖"].split() and
                set(deps) <= CASES.keys() | gate.CASES.keys() | {"@环境"}, "dependencies")
        if key.startswith("product."):
            require(sorted(deps) == sorted(r["技术ID"] for r in links if r["产品ID"] == key),
                    "F08 original links")
        result[key] = dict(AC="AC-" + key, owner=item["主责"], requires=deps,
                           formal=["test_" + name for name in CASES[key].split()],
                           port_only=sorted(gate.CONTRACT) if key in SPLIT else [],
                           real_replay="blocked" if key in SPLIT else "not applicable")
    return result


def matrix():
    design = b"".join((DOC / name).read_bytes() for name in
                      "README.md plan.md samples.md trace.csv tasks.md".split())
    require(digest(design) == DESIGN, "approved design changed")
    previous = gate.scope_inputs()
    return {**gate.coverage(gate.validate_scope(*previous)),
            **scope(gate.rows(DOC / "trace.csv"), *previous[1:])}


def inventory():
    suites = old.inventory()
    require([len(suites[k]) for k in ("go", "race", "port", "cli")] == [219, 65, 3, 11],
            "legacy inventory changed")
    extra = json.loads((TESTS / "required.json").read_bytes())
    names = {pkg + "." + case for pkg, tests in extra.items() for case in tests}
    require(not names & gate.required_tests() and len(names) == sum(map(len, extra.values())),
            "duplicate tests")
    suites["go"] |= names
    races = gate.RACE | extra.keys()
    suites["race"] = {name for name in suites["go"] if name.partition(".")[0] in races}
    suites["terminal"] = E2E | SAFETY
    return suites


def transcript(path, cases):
    seen = set()
    with path.open("rb") as stream:
        for line in stream:
            item = json.loads(line)
            require(item["started"] <= item["ended"] and item["exit"] in (0, 1) and
                    item["command"] and item["result"], "invalid CLI transcript")
            seen.add(item["test"])
    require(seen == cases, "CLI transcript coverage")


def counts(directory):
    result = {}
    for suite, names in inventory().items():
        with (directory / (suite + ".out")).open("rb") as stream:
            result[suite] = gate.tally((json.loads(line) for line in stream), names,
                                       go=suite not in {"cli", "terminal"})
    gate.demand_complete(result)
    for suite in ("go", "race"):
        check_subtests(directory / (suite+".out"), inventory()[suite])
    transcript(directory / "transcript.jsonl", gate.CLI - {"test_recompute", "test_evidence", "test_scope"})
    transcript(directory / "terminal.jsonl", E2E)
    return result


def check_subtests(path, required):
    children = {}
    with path.open("rb") as stream:
        for row in map(json.loads, stream):
            if row["Action"] == "pass" and "/" in row.get("Test", ""):
                name, child = row["Test"].split("/", 1)
                parent = row["Package"].removeprefix(gate.MODULE)+"."+name
                children.setdefault(parent, set()).add(child)
    for name, planned in json.loads((TESTS / "subtests.json").read_bytes()).items():
        if name not in required:
            continue
        actual = children.get(name, set())
        if isinstance(planned, int):
            require(len(actual) == planned, "changed legacy subtest count "+name)
        else:
            require(actual == set(planned), "changed named subtests "+name)


def measurements(perf):
    """Independent recomputation from operation-level S4 timings."""
    rows = perf["Samples"]
    expected = "00049 00123 03048 01846 01927 02368 KotD4".split()
    require([r["Name"] for r in rows] == expected and perf["Seed"] == 42 and
            not perf["Prefetch"] and perf["Parallelism"] == 1 and perf["PageCache"] == "unknown",
            "S4 incomplete or mixed populations")
    groups = {"30min":rows[:3], "60min":rows[3:6], "32min":rows[6:]}
    groups.update({r["Name"]:[r] for r in rows})
    require(perf["Summary"].keys() == groups.keys(), "S4 summary groups")
    for group, games in groups.items():
        points, counters = {}, {}
        for game in games:
            def add(key, value):
                require(type(value) is int and value > 0, key)
                points.setdefault(key, []).append((value, game["Name"]))

            for phase in ("Import","Build","Export"):
                add(phase.lower()+"_ns", game[phase]["NS"])
                add(phase.lower()+"_rss_bytes", game[phase]["RSSBytes"])
            for key in ("Source","Raw","Packed","Index"):
                add(key.lower()+"_bytes", game[key+"Bytes"])
            add("file_bytes", game["Size"])
            add("packed_over_raw_ppm", int(game["PackedBytes"]/game["RawBytes"]*1e6+.5))
            add("random_process_rss_bytes", game["RandomProcessRSSBytes"])
            for kind in ("Cold","Offline","Random","Repeat"):
                k = kind.lower()
                require(len(game[kind]) == (3 if k in ("cold","offline") else 100), "sample count")
                for p in game[kind]:
                    add(k+"_ns",p["Cost"]["NS"])
                    if k in ("cold","offline"):
                        add(k+"_rss_bytes",p["Cost"]["RSSBytes"])
                    if k != "offline":
                        counter = counters.setdefault(k, {"Requests":0,"Hits":0,"Misses":0})
                        counter["Requests"] += 1
                        for field in ("Hits","Misses"):
                            counter[field] += p[field]
        metrics = {}
        for key, values in points.items():
            times = sorted(v for v, _ in values)
            n = len(times)
            metrics[key] = {"N":n, "P50":times[(n*50-1)//100], "P95":times[(n*95-1)//100],
                            "Max":times[-1],"WorstSample":next(k for v,k in values if v == times[-1])}
        require(perf["Summary"][group] == {"Metrics":metrics,"Cache":counters},
                "changed S4 distribution "+group)


def compare_reports(directory, perf, raw):
    names = [r["Name"] for r in perf["Samples"]]
    for step, states in (("perf", ("started","passed")), ("perf_check", ("verified",))):
        actual = [line for line in (directory / (step+".out")).read_text().splitlines()
                  if line.startswith("S4-")]
        require(actual == [f"S4-{key} {state}" for key in names for state in states], "S4 log")
    measured = []
    for game in perf["Samples"]:
        key = game["Name"]
        oracle = raw[key]
        require(oracle["root"] == game["RootSHA256"] and oracle["source"] == game["ManifestSHA256"]
                and oracle["first_difference"] is None and len(oracle["reference_sha256"]) == 3,
                "wrong oracle identity")
        require(all(game["Tracks"][name] == count for name,count in oracle["rows"].items()),
                "track count mismatch "+key)
        measured.extend((key, ref["TargetMS"], ref["SHA256"]) for ref in game["Reference"])
    require(raw["KotD4"]["self_test"]["firstDifference"]["Row"] == 1, "negative oracle")
    offline, boundary, probes = [], {}, []
    with (directory / "terminal.jsonl").open("rb") as stream:
        for row in map(json.loads, stream):
            command = row["command"]
            data = row["result"]
            if command == "sandbox-exec offline":
                offline.append((data["sample"], data["ms"], data["sha256"]))
            elif command == "boundary":
                require(data["sample"] not in boundary and data["targets"] > 1000, "boundary")
                boundary[data["sample"]] = data["targets"]
            elif command == "sandbox-exec probe":
                require(data["denied"] == ["file denied"]*9+["network denied"], "isolation")
                probes.append(data["sample"])
    require(probes == names and offline == measured and boundary.keys() == GAMES,
            "offline reference coverage")
    return boundary

PUBLIC_TREE = "802f88d5c393f05f56a7b3fcfeac9a220afe1f4c"


def public_tree(revision="HEAD"):
    """Git's tree identity with only the top-level private .codex entry removed."""
    from hashlib import sha1
    import subprocess
    entries = bytearray()
    raw = subprocess.check_output(["git", "ls-tree", "-z", revision], cwd=BASE)
    for item in raw.split(b"\0"):
        if item:
            record, name = item.split(b"\t", 1)
            mode, _, oid = record.split()
            if name != b".codex":
                entries.extend(mode.lstrip(b"0") + b" " + name + b"\0" + bytes.fromhex(oid.decode()))
    return sha1(f"tree {len(entries)}\0".encode()+entries).hexdigest()
