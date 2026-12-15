"""Offline V0.2 execution and replay. Never grants release approval."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import platform
import re
import shutil
import secrets
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.dont_write_bytecode = True
from gate import (CLI, CONTRACT, RACE, ROOT, TESTS, canonical, coverage, demand_complete,
                  file_digest, fingerprint, match_identity, require, required_tests,
                  scope_inputs, tally, validate_scope)

OUTPUT = ROOT / "outputs/v02-qa"
SAMPLES = ("AOE2_NEW_RECORDING", "ACADEMY_E2E_ZIP", "AOE_PLAYBACK_KOTD4", "ACADEMY_DES05_CANCEL",
           "AOE2_RECORDINGS", "AOE2_HOLDOUT", "ACADEMY_CORPUS", "ACADEMY_BASELINE",
           "ACADEMY_STUDY_STORE", "ACADEMY_OBSERVATION_STORE")
PACKAGES = ["./cmd/...", "./internal/...", "./docs/..."]
BUILD = ["go", "build", "-trimpath", "-buildvcs=false", "-o"]
PORT_NAMES = "^(" + "|".join(sorted(name.split(".")[1] for name in CONTRACT)) + ")$"
GO = ["go", "test", "-count=1", "-timeout=20m", "-json"]


def now():
    return datetime.now(timezone.utc).isoformat()


def output(*args):
    return subprocess.check_output(args, cwd=ROOT, text=True).strip()


def commands(directory):
    return {
        "modules": ["go", "mod", "verify"],
        "rules": [sys.executable, "-B", "docs/imperial-code/verify.py", "--source", "BUILD-PLAN.md"],
        "vet": ["go", "vet", *PACKAGES],
        "build": [*BUILD, str(directory / "intake"), "./cmd/intake"],
        "port": [*GO, "-race", "-run", PORT_NAMES, "./internal/replayport"],
        "go": [*GO, "-skip", PORT_NAMES, *PACKAGES],
        "race": [*GO, "-race", "-skip", PORT_NAMES, *("./" + pkg for pkg in sorted(RACE))],
        "cli": [sys.executable, "-B", "tests/v02/runner.py", str(directory)],
    }


def inventory():
    names = required_tests()
    return {"go": names - CONTRACT, "port": CONTRACT,
            "race": {key for key in names - CONTRACT if key.split(".")[0] in RACE},
            "cli": CLI}


def sample_inputs():
    files = {}
    for key in SAMPLES:
        require(os.environ.get(key), f"missing {key}")
        path = Path(os.environ[key])
        require(path.is_absolute(), f"absolute path required for {key}")
        if key == "ACADEMY_CORPUS":
            files[key] = path
            for name, value in json.loads(path.read_bytes()).items():
                item = Path(value)
                if item.is_file():
                    files[key + "/" + name] = item
                else:
                    for table in item.glob("*"):
                        if table.is_file():
                            files[key + "/" + name + "/" + table.name] = table
        elif key in {"AOE2_RECORDINGS", "AOE2_HOLDOUT"}:
            for item in path.glob("*.aoe2record"):
                files[key + "/" + item.name] = item
        elif path.is_file():
            files[key] = path
        else:
            for item in path.rglob("*"):
                if item.is_file() and not item.name.endswith(("-shm", "-wal")):
                    files[key + "/" + item.relative_to(path).as_posix()] = item
        require(any(name == key or name.startswith(key + "/") for name in files), f"empty {key}")
    seen, result = {}, {}
    for name, path in files.items():
        if path not in seen:
            seen[path] = [path.stat().st_size, file_digest(path)]
        result[name] = seen[path]
    return result


def sources():
    raw = subprocess.check_output(["git", "ls-files", "-co", "--exclude-standard", "-z"], cwd=ROOT)
    names = [part.decode() for part in raw.split(b"\0") if part]
    return {name: file_digest(ROOT / name) for name in names
            if not name.startswith(".codex/") and name != "docs/versions/v0.2/assurance.md"}


def identity(seed, oracle):
    import duckdb
    return dict(version="V0.2", base=output("git", "rev-parse", "HEAD"),
                source=sources(), host=platform.platform(), python=sys.version,
                go=output("go", "version"), toolchain=output("go", "env", "GOOS", "GOARCH",
                    "CGO_ENABLED", "GOEXPERIMENT", "CC", "CXX"),
                duckdb=duckdb.__version__, samples=sample_inputs(),
                permission="authorized local development inputs, postgame spectator",
                seed=seed, oracle=fingerprint(oracle),
                cases={k: sorted(v) for k, v in inventory().items()},
                matrix=coverage(validate_scope(*scope_inputs())))


def execute(directory, name, cmd):
    env = os.environ.copy()
    if name == "port":
        for key in list(env):
            if key.startswith(("AOE", "ACADEMY_", "INTAKE_")):
                del env[key]
    start = now()
    with TemporaryDirectory() as tmp, (directory / (name + ".out")).open("xb") as stdout, \
            (directory / (name + ".err")).open("xb") as stderr:
        # Legacy Open initializes SQLite tables. Never give it the original.
        if name == "go":
            copies = {}
            for key in ("ACADEMY_BASELINE", "ACADEMY_STUDY_STORE", "ACADEMY_OBSERVATION_STORE"):
                source = Path(env[key])
                if source not in copies:
                    require(not any(source.glob("academy.sqlite-*")), "need a quiescent store")
                    copies[source] = shutil.copytree(source, Path(tmp) / key)
                env[key] = str(copies[source])
        try:
            status = subprocess.run(cmd, env=env, cwd=ROOT, stdout=stdout, stderr=stderr,
                                    timeout=1800).returncode
        except subprocess.TimeoutExpired:
            status = "timeout"
    print(name, status, flush=True)
    return dict(command=cmd, started=start, ended=now(), exit=status)


def counts(directory):
    result = {}
    for suite, names in inventory().items():
        with (directory / (suite + ".out")).open("rb") as file:
            result[suite] = tally((json.loads(line) for line in file), names, go=suite != "cli")
    with (directory / "transcript.jsonl").open("rb") as log:
        seen = set()
        for line in log:
            item = json.loads(line)
            require(item["started"] <= item["ended"] and item["exit"] in (0, 1)
                    and item["command"] and item["result"], "invalid CLI transcript")
            seen.add(item["test"])
        require(seen == CLI - {"test_recompute", "test_evidence", "test_scope"},
                "incomplete CLI transcript")
    return result


def artifacts(directory):
    return {item.name: file_digest(item) for item in directory.iterdir()
            if item.is_file() and item.name != "receipt.json"}


def check(directory, expected=None, rebuild=True):
    from reference import references
    path = directory / "receipt.json"
    if expected:
        require(file_digest(path) == expected, "receipt digest mismatch")
    record = json.loads(path.read_bytes())
    require(record["run"] == directory.name and record["verifier"] == "r02qa/G4", "wrong run")
    require(record["real_replay_hits"] == 0 and record["retries"] == 0, "invalid claim")
    match_identity(record["files"], artifacts(directory))
    require(record["status"] == "complete", "incomplete execution")
    require(record["started"] <= record["ended"] <= now(), "invalid run times")
    plan = commands(directory)
    require(plan.keys() == record["steps"].keys(), "missing command")
    for name, command in plan.items():
        step = record["steps"][name]
        require(step["command"] == command and step["exit"] == 0 and
                record["started"] <= step["started"] <= step["ended"] <= record["ended"],
                "failed or changed command " + name)
    before = json.loads((directory / "freeze.json").read_bytes())
    oracle = references(before["seed"])
    require(oracle == json.loads((directory / "reference.json").read_bytes()), "changed reference")
    match_identity(before, identity(before["seed"], oracle))
    actual = counts(directory)
    demand_complete(actual)
    require(actual == record["results"], "changed counts")
    if rebuild:
        with TemporaryDirectory() as tmp:
            target = Path(tmp) / "intake"
            subprocess.run(["go", "mod", "verify"], cwd=ROOT, check=True)
            subprocess.run([*BUILD, str(target), "./cmd/intake"], cwd=ROOT, check=True)
            require(file_digest(target) == record["files"]["intake"], "candidate binary changed")
    print("G4", directory.name, "receipt", file_digest(path))
    print("source", fingerprint(before["source"]), "binary", record["files"]["intake"])
    print("formal and regression", actual["go"], "race", actual["race"])
    print("CLI and S2", actual["cli"], "engine port only", actual["port"])
    print("0 real replay hits. F07/E1 engine branch, E2 and R01 remain unsigned. G5 pending.")


def run():
    from reference import references
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ-") + secrets.token_hex(4)
    directory = OUTPUT / run_id
    directory.mkdir(parents=True)
    print("Local run", run_id, flush=True)
    record = dict(run=run_id, started=now(), verifier="r02qa/G4", steps={},
                  status="incomplete", retries=0, real_replay_hits=0)
    try:
        seed = secrets.token_hex(16)
        oracle = references(seed)
        before = identity(seed, oracle)
        (directory / "freeze.json").write_bytes(canonical(before))
        (directory / "reference.json").write_bytes(canonical(oracle))
        plan = commands(directory)
        for name in ("modules", "rules", "vet", "build", "port"):
            record["steps"][name] = execute(directory, name, plan[name])
        # Only the standard suite reads the compatibility store. The CLI
        # and race runs use separate, disposable application databases.
        with ThreadPoolExecutor(max_workers=1) as pool:
            race = pool.submit(execute, directory, "race", plan["race"])
            record["steps"]["go"] = execute(directory, "go", plan["go"])
            if not record["steps"]["build"]["exit"]:
                record["steps"]["cli"] = execute(directory, "cli", plan["cli"])
            record["steps"]["race"] = race.result()
        if "cli" in record["steps"]:
            record["results"] = counts(directory)
            demand_complete(record["results"])
        require(all(step["exit"] == 0 for step in record["steps"].values()), "failed steps")
        match_identity(before, identity(seed, references(seed)))
        record["status"] = "complete"
    except Exception as error:
        record["failure"] = str(error)
        raise
    finally:
        record.update(ended=now(), files=artifacts(directory))
        (directory / "receipt.json").write_bytes(canonical(record))
    check(directory, rebuild=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("run")
    replay = sub.add_parser("check")
    replay.add_argument("run")
    replay.add_argument("--sha256", required=True)
    args = parser.parse_args()
    os.umask(0o077)
    os.chdir(ROOT)
    os.environ.update(GOFLAGS="", GOPROXY="off", GOWORK="off")
    os.environ.pop("INTAKE_TOKEN", None)
    os.environ.pop("ACADEMY_BASELINE_PARSER", None)
    sys.path.insert(0, str(TESTS))
    if args.command == "check":
        require(re.fullmatch(r"\d{8}T\d{6}Z-[0-9a-f]{8}", args.run), "invalid run id")
        require(re.fullmatch(r"[0-9a-f]{64}", args.sha256), "invalid receipt digest")
        check(OUTPUT / args.run, args.sha256)
    else:
        run()


if __name__ == "__main__":
    configured = os.environ.get("ACADEMY_QA_PYTHON")
    interpreter = Path(configured) if configured else ROOT / ".venv/bin/python"
    if (configured or interpreter.is_file()) and interpreter.absolute() != Path(sys.executable):
        os.execv(interpreter, [str(interpreter), "-B", *sys.argv])
    try:
        main()
    except Exception as exc:
        sys.exit(f"REJECT G4 {type(exc).__name__}: {exc}")

