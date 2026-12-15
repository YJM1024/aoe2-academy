"""Offline audit of the frozen research package and its F07 tabletop exercise only."""
import argparse
from collections import Counter
from copy import deepcopy
import csv
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
SCOPE = {
    "IN": ["tech.I2", "tech.I4"],
    "SOURCE": ["tech.E1"],
    "STATE": ["tech.E2"],
    "END": ["product.F07", "release.R01"],
}


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def rows(name):
    with (ROOT / "trace" / name).open(encoding="utf-8", newline="") as fp:
        data = list(csv.DictReader(fp))
    check(all(None not in r and all(str(v or "").strip() for v in r.values()) for r in data), name)
    return data


def audit(source):
    for name in ("README.md", "SCOPE.md", "RESEARCH.md", "DOMAINS.md", "DELIVERY.md", "STANDARD.md",
                 "ROADMAP.md", "TEAM.md", "TEMPLATES.md", "EXAMPLE.md", "VERIFY.md",
                 "BROWSER.md", "RIGHTS.md", "trace/README.md", "studies/frameworks.md",
                 "studies/intelligence.md", "studies/replay.md", "studies/engine-sources.md"):
        check(len(read(name)) > 100, name)
    for path in ROOT.rglob("*.md"):
        for ref in re.findall(r"\]\((?!https?://)([^)]+)\)", path.read_text(encoding="utf-8")):
            rel, _, anchor = ref.partition("#")
            dst = (path.parent / rel).resolve() if rel else path
            check(ROOT in dst.parents and dst.is_file(), f"{path.name} -> {ref}")
            if anchor:
                check(f'id="{anchor}"' in dst.read_text(encoding="utf-8"), ref)

    topics, domains = rows("topics.csv"), read("DOMAINS.md")
    expected = {f"D{i:02}.{j}" for i in range(1, 23) for j in range(1, 5)}
    check(Counter(t["编号"] for t in topics) == Counter(expected), "topics")
    for t in topics:
        check(domains.count("- " + t["编号"] + "　" + t["检查主题"] + "\n") == 1, t["编号"])
    check(len(set(re.findall(r"\]\((https?://[^)]+)\)", domains))) == 66, "references")
    for doc, code, n in [("trace/README.md", "SUP-", 9), ("DELIVERY.md", "R", 6)]:
        for i in range(1, n + 1):
            check(read(doc).count(f"| {code}{i:02} |") == 1, f"{doc} {i}")
    for doc in ["trace/README.md", "DELIVERY.md", "BROWSER.md", "ROADMAP.md"]:
        check("CHG-MEDIA-01" in read(doc), doc + " media scope")
        check("CHG-MOTION-01" in read(doc), doc + " motion scope")
    for doc in ("README.md", "SCOPE.md", "ROADMAP.md", "DELIVERY.md", "TEAM.md", "BROWSER.md"):
        check("CHG-SCOPE-03" in read(doc), doc + " active scope")
    phases = "V0.1 V0.2 V0.3 V1.0 V2.0 V2.1 V2.2 V3.0 V4.0 正式发行".split()
    check(" → ".join(phases) in read("SCOPE.md"), "serial scope")
    plan = re.findall(r"^\| (V\d+\.\d+|正式发行) (.+)$", read("ROADMAP.md"), re.M)
    check([version for version, _ in plan] == phases, "missing or out-of-order release")
    for phase, terms in {"V2.1": ("AR", "AI", "决策复盘"), "V2.2": ("手工原创", "SUP-03"),
                         "V4.0": ("赛制", "阵营", "SUP-04")}.items():
        check(all(term in dict(plan)[phase] for term in terms), phase + " scope")
    print("OK  CHG-SCOPE-03 / 10 ordered stages / design scope only")

    builds = rows("replay-builds.csv")
    check(len(builds) == len({b["游戏构建号"] for b in builds}) == 103, "historical build IDs")
    check(len({b["来源"] for b in builds}) == 103, "source references")
    extra = {b["游戏构建号"] for b in builds if b["来源类别"] != "社区构建清单"}
    check(extra == {"32708", "34793", "36202", "85614"}, "additional build IDs")
    check(all(b["学院同局完整重演"] == "未签收" and b["部署许可"] == "未核实"
              for b in builds), "replay evidence snapshot")
    print("OK  103 historical builds / 99 catalog entries + 4 additional sources")

    p = {f"product.F{i:02}" for i in range(1, 81)}
    sizes = dict(I=6, E=6, D=6, M=7, T=7, G=6, V=7, A=6, B=5, K=6, L=4, S=7)
    t = {f"tech.{k}{i}" for k, n in sizes.items() for i in range(1, n + 1)}
    r = {f"release.R{i:02}" for i in range(1, 7)}
    base = rows("baseline.csv")
    check(Counter(b["ID"] for b in base) == Counter(p | t | r), "scope")
    check(all(b["正式裁决"] == "未签收" for b in base), "frozen verdict")
    edges = [(e["产品ID"], e["技术ID"]) for e in rows("links.csv")]
    check(len(edges) == len(set(edges)) == 223, "links")
    check({x for x, _ in edges} == p and {y for _, y in edges} == t, "unlinked")
    check({y for x, y in edges if x == "product.F07"} ==
          set(SCOPE["IN"] + SCOPE["SOURCE"] + SCOPE["STATE"]), "F07")
    clauses = read("trace/clauses.md").split("\n## ")[1:]
    check(len(clauses) == 153, "clauses")
    if source:
        raw = source.read_bytes()
        check(hashlib.sha256(raw).hexdigest() ==
              "a514198c9273a43e8139d721306a5886acdf941ea4bcdd680011375cbf656821", "source revision")
        lines = raw.decode("utf-8").splitlines()
    for b in base:
        key = b["ID"]
        if key in r:
            check(b["来源"] == "DELIVERY.md#SCENARIOS" and 'id="SCENARIOS"' in read("DELIVERY.md"), key)
            continue
        short = key.split(".")[1]
        matches = [c for c in clauses if c.startswith(short + " " + b["名称"] + "\n")]
        check(len(matches) == 1, key)
        body = matches[0]
        check(f'id="ref-{short}"' in body and b["原验收场景"] in body, key)
        neighbors = {y if x == key else x for x, y in edges if key in (x, y)}
        check(set(re.findall(r"(?:tech|product)\.[A-Z]\d+", body)) == neighbors, key + " reverse")
        if source:
            line = lines[int(b["来源"].split("#L")[1]) - 1]
            parts = [item.strip() for item in line.split("|")[1:-1]]
            check(parts[0] == f'<a id="ref-{short}"></a>{short}', key)
            check(parts[1:4] == [b["旧阶段"], b["名称"], b["原验收场景"]], key)
            check(Counter(re.findall(r"#ref-([A-Z]\d+)", parts[4])) ==
                  Counter(n.split(".")[1] for n in neighbors), key + " source links")
    print("OK  22 domains / 88 topics / 66 source URLs / 80 + 73 + 6 IDs / 223 edges / 9 supplements")
    if source:
        print("OK  BUILD-PLAN sha256 / 153 historical clauses / 223 product dependencies")


def no_duplicates(pairs):
    check(len(dict(pairs)) == len(pairs), "duplicate JSON key")
    return dict(pairs)


def load_case(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=no_duplicates)


def case(data):
    check(type(data) is dict and data.get("mode") == "exercise", "G0 invalid fixture")
    check((data.get("candidate"), data.get("source"), data.get("build")) ==
          ("demo-r1", "sample-A", 188329), "G0 wrong scope")
    tasks, runs = data.get("tasks"), data.get("runs")
    check(type(tasks) is dict, "G2 tasks")
    owners = set()
    for k, ids in SCOPE.items():
        task = tasks.get("TASK-" + k, {})
        check(type(task) is dict and task.get("covers") == ids, "G2 missing or misassigned " + "/".join(ids))
        owner = task.get("owner")
        check(type(owner) is str and re.fullmatch(r"[a-z][a-z0-9-]*", owner), "G2 owner " + k)
        owners.add(owner)
    check(len(tasks) == len(SCOPE), "G2 orphan")
    check(type(runs) is dict and len(runs) == len(SCOPE), "G4 run count")
    for k in SCOPE:
        test = runs.get("TEST-" + k)
        check(type(test) is dict and type(test.get("executed")) is int and test == {
            "task": "TASK-" + k, "ac": "AC-" + k, "kind": "ordinary", "build": 188329,
            "candidate": "demo-r1", "source": "sample-A", "evidence": "EV-" + k,
            "executed": 1, "status": "pass"}, "G4 TEST-" + k)
    comp = data.get("comparison")
    check(type(comp) is dict and comp.get("independent") is True and comp.get("continuous") is True
          and comp.get("verdict") == "pass" and comp.get("reference") == "independent-A"
          and comp.get("match") == data["source"], "G4 independent continuous comparison")
    review = data.get("review")
    check(type(review) is dict and review.get("actor") == "auditor" and "auditor" not in owners
          and review.get("candidate") == data["candidate"] and review.get("verdict") == "ready",
          "G5 independent review")


def exercises():
    good = load_case(ROOT / "examples/consistent.json")
    case(good)
    faults = [
        ("G0", "scope", lambda x: x.update(source="sample-B")),
        ("G2", "missing E2", lambda x: x["tasks"].pop("TASK-STATE")),
        ("G2", "no owner", lambda x: x["tasks"]["TASK-IN"].update(owner=" ")),
        ("G2", "missing R01", lambda x: x["tasks"]["TASK-END"].update(covers=["product.F07"])),
        ("G2", "orphan", lambda x: x["tasks"].update(extra={})),
        ("G4", "swapped SAGE", lambda x: x["runs"]["TEST-STATE"].update(source="sample-B", kind="SAGE")),
        ("G4", "missing test", lambda x: x["runs"].pop("TEST-END")),
        ("G4", "stale", lambda x: x["runs"]["TEST-IN"].update(candidate="demo-r0")),
        ("G4", "wrong AC", lambda x: x["runs"]["TEST-IN"].update(ac="AC-END")),
        ("G4", "skipped", lambda x: x["runs"]["TEST-END"].update(status="skipped")),
        ("G4", "no hit", lambda x: x["runs"]["TEST-IN"].update(executed=0)),
        ("G4", "wrong type", lambda x: x["runs"]["TEST-IN"].update(executed=True)),
        ("G4", "evidence", lambda x: x["runs"]["TEST-END"].update(evidence="EV-IN")),
        ("G4", "unknown", lambda x: x["comparison"].update(verdict="unknown")),
        ("G4", "gap", lambda x: x["comparison"].update(continuous=False)),
        ("G4", "no reference", lambda x: x["comparison"].update(independent=False)),
        ("G5", "self review", lambda x: x["tasks"]["TASK-STATE"].update(owner="auditor")),
        ("G5", "old decision", lambda x: x["review"].update(candidate="demo-r0")),
    ]
    for gate, name, inject in faults:
        sample = deepcopy(good)
        inject(sample)
        try:
            case(sample)
        except ValueError as err:
            check(str(err).startswith(gate), name + " wrong gate")
        else:
            raise ValueError("missed " + name)
    print(f"OK  F07 exercise / 1 consistent / {len(faults)} faults rejected at expected gates")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="compare frozen BUILD-PLAN.md")
    parser.add_argument("--case", type=Path, help="also check one synthetic exercise")
    args = parser.parse_args()
    try:
        audit(args.source)
        exercises()
        if args.case:
            case(load_case(args.case))
            print("OK  input structure only")
        print("Research checks only. No product verdict.")
    except (OSError, ValueError, TypeError, IndexError, KeyError) as exc:
        sys.exit(f"REJECT  {exc}")
