"""Check the self-contained documentation bundle without Git or network access."""
from base64 import b64decode
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re
from urllib.parse import unquote
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def require(condition, message):
    if not condition:
        raise ValueError(message)


def documentation():
    docs = [*ROOT.glob("*.md"), *HERE.glob("*.md")]
    entry = (ROOT / "README.md").read_text()
    count = 0
    for p in docs:
        data = p.read_text()
        name = p.relative_to(ROOT).as_posix()
        if name != "README.md":
            require(f"]({name})" in entry, f"unindexed document {name}")
        require(not re.search(r"/Users/|/private/tmp/|sandbox:|file://", data), name)
        for dest in re.findall(r"\]\(([^)]+)\)", data):
            if dest.startswith(("https://", "http://")):
                continue
            path, _, anchor = unquote(dest).partition("#")
            target = (p.parent / path).resolve() if path else p
            require(target.is_relative_to(ROOT) and target.is_file(), (name, dest))
            if anchor:
                require(f'id="{anchor}"' in target.read_text(), (name, anchor))
            count += 1
    return len(docs), count


def artifacts():
    for f in HERE.glob("*.json"):
        json.loads(f.read_bytes())
    with ZipFile(ROOT / "budget/tactical-analysis.xlsx") as book:
        require(book.testzip() is None and "xl/workbook.xml" in book.namelist(), "workbook")
    html = (HERE / "demo.html").read_text()
    for name in ("sample.js", "demo.js"):
        require(f'src="{name}"' in html and (HERE / name).is_file(), name)
    matches = re.fullmatch(r'const localSample = "([a-zA-Z0-9+/=]+)"\s*',
                           (HERE / "sample.js").read_text())
    require(matches is not None, "missing base64 sample")
    d = json.loads(gzip.decompress(b64decode(matches[1], validate=True)))
    info = json.loads((HERE / "replay_probe_result.json").read_bytes())
    require(len(d["patches"]) == info["rows"]["world"], "window count")
    require(len(d["map"]) == info["rows"]["map"], "map count")
    mcap = (HERE / "sample.mcap").read_bytes()
    magic = b"\x89MCAP0\r\n"
    expected = next(x for x in info["mcap_runs"] if x["key_every_windows"] == d["period"])
    require(len(mcap) == expected["bytes"] and mcap.startswith(magic) and
            mcap.endswith(magic), "MCAP sample")
    return sha256(mcap).hexdigest()[:12]


def study():
    data = json.loads((HERE / "replay_cache_result.json").read_bytes())
    samples = data["samples"]
    require(len(samples) == 7 and len(data["summary"]) == 10, "unexpected study size")
    require(sum(s["rows"] for s in samples) == data["rows"], "row count")
    require(sum(s["windows"] for s in samples) == data["windows"], "sample windows")
    jumps = 0
    for k, v in data["summary"].items():
        runs = [s["runs"][k] for s in samples]
        require(sum(x["bytes"] for x in runs) == v["total_bytes"], k)
        require(all(x["windows"] == s["windows"] for x, s in zip(runs, samples)), k)
        jumps += sum(x["seeks"] for x in runs)
    require(jumps == 7000, "seek total")
    return jumps


if __name__ == "__main__":
    documents, links = documentation()
    print(f"OK {documents} documents, {links} local links, MCAP {artifacts()}, "
          f"{study()} recorded seeks (summary audit only)")
