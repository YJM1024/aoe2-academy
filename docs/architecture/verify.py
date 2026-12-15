"""V0.1 design checks. Does not issue an independent verdict or product sign-off."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
REQUIRED = {
    "DES-01": "TestDomainMap TestScopedFeatureExample",
    "DES-02": "TestCommandStreamMatrix TestKnowledgeTrace",
    "DES-03": "TestSharedCapabilities",
    "DES-04": "TestFeatureSelection TestMetricVectors TestMetricFamilies TestTargetMetrics TestFeatureComparison",
    "DES-05": "TestDES05Sources TestDES05ReplayPort TestDES05Return",
    "DES-06": "TestInventory TestBidirectionalProductMapping TestAssignments TestDeliveryLedger "
              "TestDES06Review TestDES06Impact TestDES06Stages",
}


def fingerprint():
    """Hash public design inputs only, excluding subsequent reviewer records."""
    files = {ROOT / name for name in (
        "README.md", "BUILD-PLAN.md", "KNOWLEDGE-V2.md", "KNOWLEDGE-LAYERS.md",
        "KNOWLEDGE-COMBINATIONS.md", "research/build_knowledge_atlas.py",
        "research/knowledge_atlas.template", "research/knowledge_atlas.json",
        "research/knowledge_atlas.html", "go.mod", "go.sum",
        "internal/exchange/testdata/example.ndjson", "internal/recording/SOURCES.md",
    )}
    files.update(p for p in HERE.iterdir() if p.suffix in {".md", ".csv", ".go", ".py"})
    files.update(p for p in (ROOT / "docs/imperial-code").rglob("*")
                 if p.suffix in {".md", ".csv", ".json", ".py"})
    files.update((ROOT / "internal").rglob("*.go"))
    manifest = hashlib.sha256()
    for p in sorted(files):
        digest = hashlib.sha256(p.read_bytes()).hexdigest()
        manifest.update(f"{digest}  {p.relative_to(ROOT).as_posix()}\n".encode())
    return manifest.hexdigest()


def check_tests():
    doc = (HERE / "des-06.md").read_text(encoding="utf-8")
    entries = re.findall(r"^\| (DES-\d+) \| [^|]+ \| [^|]+ \| ([^|]+) \|$", doc, re.M)
    if entries != list(REQUIRED.items()):
        raise ValueError("expected the six design owners, checkpoints and named test lists")
    command = ["go", "test", "-count=1", "-json", "./docs/architecture"]
    proc = subprocess.run(command, cwd=ROOT, text=True, stdout=subprocess.PIPE)
    runs, passed, incomplete = set(), set(), []
    for line in proc.stdout.splitlines():
        event = json.loads(line)
        action, name = event["Action"], event.get("Test")
        if proc.returncode and action == "output":
            print(event["Output"], file=sys.stderr, end="")
        if not name:
            continue
        if action == "run":
            if name in runs:
                raise ValueError("duplicate execution " + name)
            runs.add(name)
        elif action == "pass":
            if name not in runs or name in passed:
                raise ValueError("unexpected pass " + name)
            passed.add(name)
        elif action in {"skip", "fail"}:
            incomplete.append(action + " " + name)
    required = set(" ".join(REQUIRED.values()).split())
    if proc.returncode or incomplete or required - passed or passed != runs:
        if "TestDES05Sources" in required - passed:
            print("DES-05 不可判或失败，需核验 AOE_PLAYBACK_KOTD4 和 ACADEMY_DES05_CANCEL 两份授权观测。", file=sys.stderr)
        raise ValueError(f"Go exit {proc.returncode} / {incomplete} / missing {sorted((runs | required) - passed)}")
    for design, tests in REQUIRED.items():
        print(f"OK  {design}  {tests}")
    print(f"OK  {len(required)} mandatory Go tests / {len(runs)} runs including subtests / 0 skipped")


def main():
    before = fingerprint()
    print("V0.1 design SHA-256", before, flush=True)
    subprocess.run([sys.executable, "-B", "docs/imperial-code/verify.py", "--source", "BUILD-PLAN.md"],
                   cwd=ROOT, check=True)
    subprocess.run([sys.executable, "-B", "research/build_knowledge_atlas.py"], cwd=ROOT, check=True)
    check_tests()
    if fingerprint() != before:
        raise ValueError("design inputs changed during verification")
    print("V0.1 设计检查通过。独立裁决另录，产品验收与发布状态不变。")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        sys.exit(f"REJECT  {error}")
