"""Offline V0.3 G4 runner. A receipt is evidence, never an approval."""
from concurrent.futures import ThreadPoolExecutor
import argparse
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.dont_write_bytecode = True
from quality import (BASE, TESTS, LEGACY, PACKAGES, GAMES, old, gate, file_digest, canonical,
                     fingerprint, matrix, inventory, counts, require, measurements, compare_reports,
                     PUBLIC_TREE, public_tree)
if __name__ == "__main__":
    python = Path(os.getenv("ACADEMY_QA_PYTHON", BASE / ".venv/bin/python"))
    if python.is_file() and python.absolute() != Path(sys.executable):
        os.execv(python, [str(python), "-B", *sys.argv])
from reference import references

OUTPUT = BASE / "outputs/v03-qa"
LIMITS = {"go": 4800, "race": 10800, "cli": 2400, "terminal": 7200,
          "perf": 7200, "perf_check": 7200, "oracle": 7200}


def rebuild_legacy(target):
    # Only the published tree or the byte-identical local baseline is eligible.
    commits = old.output("git", "rev-list", "HEAD").splitlines()
    revision = next((rev for rev in commits if public_tree(rev) == PUBLIC_TREE), None)
    require(revision, "missing V0.2 public baseline in history")
    archive = subprocess.check_output(["git", "archive", revision, "cmd", "internal", "go.mod", "go.sum"])
    with TemporaryDirectory() as tmp:
        subprocess.run(["tar", "-xf", "-", "-C", tmp], input=archive, check=True)
        subprocess.run([*old.BUILD, str(target), "./cmd/intake"], cwd=tmp, check=True)


def identity(seed, oracle, retest=False):
    before = old.identity(seed, oracle)
    sources = before["source"]
    sources.pop("docs/versions/v0.3/assurance.md", None)
    sources["docs/versions/v0.2/assurance.md"] = file_digest(BASE / "docs/versions/v0.2/assurance.md")
    require(all(not (BASE / name).is_symlink() for name in sources), "source symlink")
    modes = {name: (BASE / name).stat().st_mode for name in sources}
    before["parent_tree"] = public_tree()
    before["purpose"] = "independent retest" if retest else "formal G4"
    require(retest or before["parent_tree"] == PUBLIC_TREE, "wrong V0.2 parent tree")
    legacy = file_digest(Path(os.environ["ACADEMY_V02_INTAKE"])) if retest else LEGACY
    for key, sha in (("ACADEMY_OBS", os.environ["ACADEMY_OBS_SHA256"]),
                     ("ACADEMY_V02_INTAKE", legacy)):
        path = Path(os.environ[key])
        require(path.is_absolute() and file_digest(path) == sha, f"wrong {key}")
        before["samples"][key] = [path.stat().st_size, sha]
    require(json.loads(Path(os.environ["ACADEMY_CORPUS"]).read_bytes()).keys() == GAMES,
            "incomplete real corpus")
    before.update(version="V0.3", modes=modes, matrix=matrix(), limits=LIMITS,
                  permission="local authorized inputs, owner, postgame spectator, seats 1/2 at cutoff",
                  cases={k: sorted(v) for k, v in inventory().items()},
                  candidate=fingerprint([before["base"], sources, modes]),
                  sandbox=file_digest(Path("/System/Library/Sandbox/Profiles/dyld-support.sb")),
                  performance_seed=42, clock="game_ms", tolerance_ms=0)
    return before


def commands(d, candidate):
    plan = old.commands(d)
    longest = ["internal/statefeed", "internal/replaypack", "internal/intake", "internal/projection"]
    race = longest + sorted({key.partition(".")[0] for key in inventory()["race"]} - set(longest))
    common = ["go", "test", "-count=1", "-json", "-skip", old.PORT_NAMES, "-p", "2"]
    perf = ["go", "run", "./scripts/v03perf", "-corpus", os.environ["ACADEMY_CORPUS"],
            "-candidate", candidate, "-packs", str(d / "packs"), "-bin", str(d / "intake")]
    plan.update(vet=["go", "vet", *PACKAGES, "./tests/v03/..."],
                probe=[*old.BUILD, str(d / "probe"), "./tests/v03/probe"],
                go=[*common, "-timeout=60m", *PACKAGES],
                race=[*common[:-1], "3", "-race", "-timeout=150m", *("./" + name for name in race)],
                terminal=[sys.executable, "-B", "tests/v03/terminal.py", str(d)],
                perf=[*perf, "-out", str(d / "perf.json")],
                perf_check=[*perf, "-check", str(d / "perf.json")],
                oracle=[sys.executable, "-B", "tests/v03/oracle/check.py", "--packs", str(d / "packs")])
    return plan


def execute(d, name, cmd):
    if name not in LIMITS:
        return old.execute(d, name, cmd)
    started = old.now()
    env = os.environ.copy()
    with TemporaryDirectory() as tmp, (d / (name+".out")).open("xb") as out, \
            (d / (name+".err")).open("xb") as err:
        if name in {"go", "race"}:
            copies = {}
            for key in ("ACADEMY_BASELINE", "ACADEMY_STUDY_STORE", "ACADEMY_OBSERVATION_STORE"):
                src = Path(env[key])
                if src not in copies:
                    require(not any(src.glob("academy.sqlite-*")), "store must be closed")
                    copies[src] = shutil.copytree(src, Path(tmp) / key)
                env[key] = str(copies[src])
        proc = subprocess.Popen(cmd, env=env, stdout=out, stderr=err, start_new_session=True)
        try:
            status = proc.wait(timeout=LIMITS[name])
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, 9)
            proc.wait()
            status = "timeout"
    print(name, status, flush=True)
    return dict(command=cmd, started=started, ended=old.now(), exit=status)


def artifacts(d):
    return {file.relative_to(d).as_posix(): file_digest(file)
            for file in d.rglob("*") if file.is_file() and file != d / "receipt.json"}


def reports(d):
    result = counts(d)
    raw = json.loads((d / "oracle.out").read_bytes())
    require(raw.keys() == GAMES and all(raw.values()), "oracle coverage")
    perf = json.loads((d / "perf.json").read_bytes())
    measurements(perf)
    result["boundaries"] = compare_reports(d, perf, raw)
    require(len(perf["Samples"]) == 7 and {r["Name"] for r in perf["Samples"]} == GAMES,
            "performance coverage")
    result.update(oracle=fingerprint(raw), perf=fingerprint(perf))
    return result


def check(d, expected, retest):
    path = d / "receipt.json"
    require(file_digest(path) == expected, "receipt digest mismatch")
    r = json.loads(path.read_bytes())
    require(r["run"] == d.name and r["verifier"] == ("retest" if retest else "v03qa/G4") and r["status"] == "complete"
            and r["real_replay_hits"] == r["retries"] == 0, "invalid receipt")
    require(r["started"] <= r["ended"] <= old.now(), "invalid run clock")
    if retest:
        os.environ["ACADEMY_V02_INTAKE"] = str(d / "v02")
        with TemporaryDirectory() as tmp:
            previous = Path(tmp) / "v02"
            rebuild_legacy(previous)
            require(file_digest(previous) == r["files"]["v02"], "changed V0.2 rebuild")
    gate.match_identity(r["files"], artifacts(d))
    before = json.loads((d / "freeze.json").read_bytes())
    oracle = references(before["seed"])
    require(oracle == json.loads((d / "reference.json").read_bytes()), "reference changed")
    gate.match_identity(before, identity(before["seed"], oracle, retest))
    plan = commands(d, before["candidate"])
    require(r["steps"].keys() == plan.keys(), "missing commands")
    for name, command in plan.items():
        step = r["steps"][name]
        require(step["command"] == command and step["exit"] == 0 and
                r["started"] <= step["started"] <= step["ended"] <= r["ended"],
                "failed/changed step " + name)
    require(reports(d) == r["results"], "changed counts")
    with TemporaryDirectory() as tmp:
        subprocess.run(plan["modules"], check=True)
        for name, package in (("intake", "./cmd/intake"), ("probe", "./tests/v03/probe")):
            target = Path(tmp) / name
            subprocess.run([*old.BUILD, str(target), package], check=True)
            require(file_digest(target) == r["files"][name], "binary changed")
    subprocess.run(plan["perf_check"], check=True, timeout=LIMITS["perf_check"])
    actual = subprocess.check_output(plan["oracle"], timeout=LIMITS["oracle"])
    require(fingerprint(json.loads(actual)) == r["results"]["oracle"], "independent oracle changed")
    gate.match_identity(before, identity(before["seed"], oracle, retest))
    gate.match_identity(r["files"], artifacts(d))
    print("RETEST ONLY" if retest else "Verified G4", d.name, expected, before["candidate"], r["files"]["intake"], r["results"])


def run(retest):
    run_id = old.datetime.now(old.timezone.utc).strftime("%Y%m%dT%H%M%SZ-") + secrets.token_hex(4)
    d = OUTPUT / run_id
    d.mkdir(parents=True)
    print("Local run", run_id, flush=True)
    r = dict(run=run_id, started=old.now(), verifier="retest" if retest else "v03qa/G4", steps={}, status="incomplete",
             retries=0, real_replay_hits=0)
    try:
        if retest:
            rebuild_legacy(d / "v02")
            os.environ["ACADEMY_V02_INTAKE"] = str(d / "v02")
        seed = secrets.token_hex(16)
        oracle = references(seed)
        before = identity(seed, oracle, retest)
        (d / "freeze.json").write_bytes(canonical(before))
        (d / "reference.json").write_bytes(canonical(oracle))
        plan = commands(d, before["candidate"])

        def step(name):
            result = execute(d, name, plan[name])
            r["steps"][name] = result
            require(result["exit"] == 0, "failed " + name)

        for name in ("modules", "rules", "vet", "build", "probe", "port", "perf"):
            step(name)
        # Keep S4 measurements separate from concurrent validation.
        with ThreadPoolExecutor(max_workers=1) as pool:
            race = pool.submit(step, "race")
            for name in ("go", "cli", "terminal", "oracle", "perf_check"):
                step(name)
            race.result()
        r["results"] = reports(d)
        gate.match_identity(before, identity(seed, references(seed), retest))
        r["status"] = "complete"
    except Exception as error:
        r["failure"] = str(error)
        raise
    finally:
        r.update(ended=old.now(), files=artifacts(d))
        (d / "receipt.json").write_bytes(canonical(r))
    print("RETEST ONLY" if retest else "G4", run_id, file_digest(d / "receipt.json"), before["candidate"], r["results"])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="action", required=True)
    sub.add_parser("run").add_argument("--retest", action="store_true")
    replay = sub.add_parser("check")
    replay.add_argument("--retest", action="store_true")
    replay.add_argument("run")
    replay.add_argument("--sha256", required=True)
    args = p.parse_args()
    os.umask(0o077)
    os.chdir(BASE)
    os.environ.update(GOFLAGS="", GOPROXY="off", GOWORK="off")
    for key in ("INTAKE_TOKEN", "ACADEMY_BASELINE_PARSER", "AOE_EXISTING_STORE",
                "ACADEMY_EXPORT_CRASH_PHASE", "ACADEMY_EXPORT_CRASH_DIR"):
        os.environ.pop(key, None)
    global OUTPUT
    if args.retest:
        OUTPUT = BASE / "outputs/v03-retest"
    if args.action == "run":
        run(args.retest)
    else:
        require(re.fullmatch(r"\d{8}T\d{6}Z-[0-9a-f]{8}", args.run), "bad run id")
        require(re.fullmatch("[a-f0-9]{64}", args.sha256), "bad digest")
        check(OUTPUT / args.run, args.sha256, args.retest)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        sys.exit(f"REJECT G4 {type(exc).__name__}: {exc}")
