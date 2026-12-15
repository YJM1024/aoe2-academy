"""Pure checks shared by V0.2 execution, evidence replay and negative tests."""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TESTS = ROOT / "tests/v02"
MODULE = "github.com/YJM1024/aoe2-academy/"
CONTRACT = {"internal/replayport." + name for name in
            ("TestFakeContract", "TestStubFailures", "TestMockCancellation")}
# IDs are independent of the implementation and its test discovery.
CASES = {
    "product.F01": "material reference", "product.F02": "tracks reference text",
    "product.F03": "recovery isolation text", "product.F07": "tracks",
    "tech.I1": "material access isolation", "tech.I2": "material tracks",
    "tech.I3": "reference invalid_export", "tech.I4": "tracks reference",
    "tech.E1": "reference", "tech.E2": "",
    "tech.D1": "material reference", "tech.D3": "reference",
    "tech.S1": "isolation recovery", "tech.S2": "recompute evidence scope",
    "tech.S3": "text", "tech.S5": "access", "release.R01": "",
}
PORT = {"tech.E1", "product.F07"}
DEFERRED = {"tech.E2", "release.R01"}
CLI = {"test_" + case for cases in CASES.values() for case in cases.split()}
RACE = {"internal/" + name for name in
        "access alignment capability ingest intake jobs observation recording replayport sage".split()}
RACE.add("cmd/intake")
DESIGN = "6156bfb699f4cddffa9323c0bcd8bafeeaf7ec6c9e252b3d2be5f002d2f6c796"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode()


def fingerprint(value):
    return digest(canonical(value))


def file_digest(path):
    h = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def rows(path):
    with (ROOT / path).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def by_id(items):
    result = {item["需求"]: item for item in items}
    require(len(items) == len(result) and result.keys() == CASES.keys(), "scope or duplicate ID")
    return result


def validate_scope(trace, assignments, links, baseline):
    trace = by_id(trace)
    require(len(baseline) == 159 and set(CASES) <= {x["ID"] for x in baseline}, "baseline")
    expected = by_id([row for row in assignments if row["目标期"] == "V0.2"])
    for key, row in trace.items():
        require(all(str(value or "").strip() for value in row.values()), f"missing AC for {key}")
        require(row["设计入口"] == expected[key]["设计入口"], f"design for {key}")
        group = "分项" if key in PORT else "真实引擎" if key in DEFERRED else "正式"
        require(row["判定范围"] == group, f"scope for {key}")
        deps = row["依赖"].split()
        require(deps == expected[key]["依赖"].split(), f"dependencies for {key}")
        if key.startswith("product."):
            refs = [edge["技术ID"] for edge in links if edge["产品ID"] == key]
            require(sorted(refs) == sorted(deps), f"original edges for {key}")
        require(all(ref in CASES or ref in {"@材料", "@界面", "@版本", "@授权"}
                    for ref in deps), f"unassigned dependency for {key}")
    return trace


def scope_inputs():
    directory = ROOT / "docs/versions/v0.2"
    design = b"".join((directory / name).read_bytes() for name in
                      ("README.md", "plan.md", "samples.md", "trace.csv"))
    require(digest(design) == DESIGN, "G1/G2 design changed")
    return (rows("docs/versions/v0.2/trace.csv"), rows("docs/architecture/assignments.csv"),
            rows("docs/imperial-code/trace/links.csv"), rows("docs/imperial-code/trace/baseline.csv"))


def required_tests():
    groups = json.loads((TESTS / "required.json").read_bytes())
    require(RACE <= groups.keys(), "missing V0.2 package")
    result = {pkg + "." + name for pkg, names in groups.items() for name in names}
    require(CONTRACT <= result and len(result) == sum(map(len, groups.values())), "invalid test list")
    return result


def tally(events, required, go=False):
    """Account for terminal states, including subtests and failed packages."""
    started, passed, issues, packages, done = set(), set(), [], set(), set()
    for event in events:
        action, test = event["Action"], event.get("Test")
        if go:
            pkg = event.get("Package", "").removeprefix(MODULE)
            if not test:
                if action == "start":
                    if not pkg or pkg in packages:
                        issues.append(f"unexpected package start {pkg}")
                    packages.add(pkg)
                if action in {"pass", "skip"}:
                    if pkg not in packages or pkg in done:
                        issues.append(f"unexpected package end {pkg}")
                    # go test marks a package with no tests as skipped.
                    if action == "skip" and (pkg != "internal/store" or
                                             any(k.startswith(pkg + ".") for k in required)):
                        issues.append(f"skipped package {pkg}")
                    done.add(pkg)
                if action in {"fail", "build-fail"}:
                    issues.append(f"failed package {pkg}")
                continue
            if pkg not in packages or pkg in done:
                issues.append(f"test outside package run {pkg}")
            test = pkg + "." + test
        if action == "run":
            if test in started:
                issues.append(f"duplicate run {test}")
            started.add(test)
        elif action == "pass":
            if test not in started or test in passed:
                issues.append(f"unexpected pass {test}")
            passed.add(test)
        elif action in {"skip", "fail"}:
            issues.append(f"{action} {test}")
        elif not go:
            issues.append(f"unexpected CLI action {action}")
    missing = sorted((required | started) - passed)
    # Subtest IDs may contain slashes. Package paths contain them as well.
    top = {name for name in started if "/" not in name.partition(".")[2]}
    if not required or required != top:
        issues.append("required inventory mismatch " + str(sorted(top ^ required)))
    if go and (packages != done or not {k.split(".")[0] for k in required} <= done):
        issues.append("incomplete package log")
    return dict(top=len(top), executions=len(started), passed=len(passed),
                missing=missing, issues=issues)


def demand_complete(counts):
    require(counts, "empty suite inventory")
    for suite, result in counts.items():
        require(not result["issues"] and not result["missing"] and
                result["passed"] == result["executions"] > 0,
                f"incomplete {suite} {result}")


def match_identity(before, now):
    changed = sorted(k for k in before.keys() | now.keys() if before.get(k) != now.get(k))
    require(not changed, f"evidence invalidated by {changed}")


def coverage(trace):
    return {key: {"AC": "AC-" + key, "owner": row["主责"], "requires": row["依赖"].split(),
                  "formal": ["test_" + case for case in CASES[key].split()],
                  "port_only": sorted(CONTRACT) if key in PORT else [],
                  "real_replay": "blocked" if key in PORT | DEFERRED else "not applicable"}
            for key, row in trace.items()}

