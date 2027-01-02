"""009 r1 / T009. Independent, read-only comparison of allowed design inputs."""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import hashlib
import io
import json
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ARCH = ROOT / "docs/architecture"
HIST = ARCH / "ai-review"
SPEC = ROOT / "specs/003-design-pyramids"
TAC = SPEC / "tactical-redesign"
TOWERS = {"match-analysis": ("r7", 285), "tactical-analysis": ("r8", 151)}


def check(ok, where):
    if not ok:
        raise ValueError(where)


def load(path):
    return path.read_text(encoding="utf-8")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def locked():
    # Only lock the two original registers, their referenced producers and the
    # interface revisions used here. r14.1 itself has a separate project lock.
    files = [HERE / "09C-status.json", SPEC / "match-redesign-handoff.md"]
    files += [TAC / x for x in (
        "match-inputs.md", "L0-complete/README.md",
        "L0-complete/E/README.md",
        "metamodel-A/README.md", "metamodel-A/model.md",
        "metamodel-A/computation.md")]
    for folder in TOWERS:
        prefix = "M" if folder == "match-analysis" else "L"
        files += [ARCH / folder / name for name in ("README.md", "features.md")]
        files += [ARCH / folder / f"{prefix}{n}.md" for n in range(8)]
    files += [ARCH / "tactical-analysis" / x for x in ("L3-types.md", "L3-analysis.md")]
    return {str(p.relative_to(ROOT)): sha(p) for p in sorted(files)}


def status():
    snapshot = json.loads(load(HERE / "09C-status.json"))
    for p, row in snapshot["snapshots"].items():
        if not (ROOT / p).is_file() or sha(ROOT / p) != row["file_sha256"]:
            print("现场进度有变化，历史结果保留，接入前重新核实", p, file=sys.stderr)
            continue
        lines = load(ROOT / p).splitlines()
        for n, text in row["lines"].items():
            check(lines[int(n)-1] == text, (p,n))
    for p in snapshot["absent"]:
        if (ROOT / p).exists():
            print("出现新回表，尚未核实", p, file=sys.stderr)


def producers():
    direct = {}
    for tower, (rev, count) in TOWERS.items():
        doc = load(ARCH / tower / "features.md").split('<a id="inputs">')[0]
        rows = re.findall(r'^\| `([^`]+)` \| (.+?) \| \[(\w+\.\d+)\]\((.+?)\) \|', doc, re.M)
        check(len(rows) == count, tower)
        for key, desc, q, addr in rows:
            name, anchor = addr.split("#")
            src = load(ARCH / tower / name)
            lines = [l for l in src.splitlines() if f'id="{anchor}"' in l]
            check(len(lines) == 1 and f"**{q}**" in lines[0], addr)
            fields = [s.strip() for s in lines[0].split("|")[1:-1]]
            check(len(fields) == 4 and f"`{key}` {desc}" in fields[-1].split("<br>"), key)
            check(key not in direct, key)
            direct[key] = (rev, q, f"../{tower}/{addr}", desc, " ".join(re.findall(r"`([^`]+)`", fields[1])))
    return direct


def chapters(doc, direct):
    active, labels, forward, headers = None, defaultdict(list), {}, {}
    for n, line in enumerate(doc.splitlines(), 1):
        if line.startswith("### "):
            active = line.split()[1]
            check(active not in headers and doc.count(f'id="u{active}"') == 1, active)
            headers[active] = line
        if not line.startswith("- **"):
            continue
        label = line.split("**")[1]
        labels[active].append(label)
        if label not in ("比赛", "战术"):
            continue
        groups = re.findall(r'\[(\w+\.\d+) [^\]]+\]\(([^)]+)\)([^\[]*)', line)
        check(groups and sum(x[2].count("`") for x in groups) == line.count("`"), n)
        for q, addr, body in groups:
            keys = re.findall(r"`([^`]+)`", body)
            check(keys, (n, q))
            for key in keys:
                ck = (active, key)
                rev, producer, actual, _, _ = direct[key]
                check(ck not in forward and q == producer and addr == actual, (n, ck))
                check((rev == "r7") == (label == "比赛"), (n, key))
                forward[ck] = n
    check(len(headers) == len(labels) == 33, "units")
    for u in headers:
        check(labels[u] == ["比赛", "战术", "程序", "语义与裁决", "输出与限制"], u)
    return forward, headers


def reverse(doc, direct, forward):
    result, seen = {}, set()
    q = addr = None
    for n, line in enumerate(doc.splitlines(), 1):
        if not line.startswith("| ") or "`" not in line:
            continue
        title, value, uses = [s.strip() for s in line.split("|")[1:-1]]
        if title.startswith("↳"):
            check(title == f"↳ {q}", n)
        else:
            q, addr = re.fullmatch(r'\[(\w+\.\d+) [^\]]+\]\((.+)\)', title).groups()
        key, desc = re.fullmatch(r"`([^`]+)` (.+)", value).groups()
        check(key not in result and (q, addr, desc) == direct[key][1:4], key)
        units = re.findall(r'\[(\d\d[a-z])\]\(chapters.md#u\1\)', uses)
        check(units and len(units) == uses.count("]("), n)
        for u in units:
            check((u, key) in forward and (u, key) not in seen, (n, u, key))
            seen.add((u, key))
        result[key] = (n, units)
    check(seen == set(forward), ("missing edge", set(forward) - seen))
    check((len(result), len(seen)) == (316, 528), "coverage")
    return result


def inquiries(direct):
    groups = {}
    for n, line in enumerate(load(TAC / "match-inputs.md").splitlines(), 1):
        row = re.match(r'^\| (I\d+) (\S+) \| (r8|侧增|间接) \| \[(M\d\.\d+)\]\([^)]+\) (.+?) \| (.+?) \| (.+?) \|', line)
        if not row:
            continue
        group, name, kind, q, desc, status, evidence = row.groups()
        check(name not in groups and direct[name][1] == q and direct[name][3] == desc, name)
        groups[name] = (group, kind, n, status, evidence)
    check(len(groups) == 240, len(groups))
    return groups


def closures(direct, rev, groups):
    def walk(keys):
        todo, found = list(keys), set()
        while todo:
            k = todo.pop()
            if k not in found:
                found.add(k)
                if k in direct:
                    todo.extend(direct[k][4].split())
                else:
                    check(k.startswith(("ctx.", "src.")), k)
        return found

    m, t = [{k for k in direct if direct[k][0] == r} for r in ("r7","r8")]
    a, b = walk(m & rev.keys()), walk(t & rev.keys())
    need = (a|b) & m
    extra = need - groups.keys()
    check((len(a&m), len(b&m), len(need), len(b&t), len(extra)) == (260,232,266,151,28), "closure")
    check(extra - rev.keys() == {"obs.holes"}, extra)
    check({k for k in rev if "obs.holes" in walk([k])} ==
          {"pop.full_bound", "pop.block_bound", "sample.error", "sample.retained", "sample.saved"}, "obs.holes")
    print("M from M/L, union, L union", len(a&m), len(b&m), len(need), len(b&t))
    print("direct outside r20 (key:unit)", len(extra & rev.keys()),
          *(k+":"+"/".join(rev[k][1]) for k in sorted(extra & rev.keys())))
    print("M outside r20 requests", len(extra), *sorted(extra))
    print("external", *sorted((a|b)-direct.keys()))


def make_csv(direct, rev, fwd, groups):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow("revision producer key definition producer_anchor possible_inputs sources_line consumers_at_chapters_line request_group request_kind request_line r20_calculation r20_01120 production".split())
    for key, (n, units) in rev.items():
        edition, q, addr, desc, inputs = direct[key]
        forward = " ".join(f"{u}@{fwd[u,key]}" for u in units)
        ref = groups.get(key, ("", "报告另需" if edition == "r7" else "非比赛请求", "", "", ""))
        writer.writerow([edition, q, key, desc, "docs/architecture/"+addr.removeprefix("../"), inputs, n, forward, *ref, "未核准"])
    return buf.getvalue()


def should_refuse(fn):
    try:
        fn()
    except (ValueError, KeyError):
        return
    raise ValueError("invalid variant accepted")


def main():
    now = locked()
    if sys.argv[1:] == ["--lock"]:
        print(json.dumps(now, indent=2, ensure_ascii=False))
        return
    history = json.loads(load(HERE.parent / "history/sources.json"))["09"]["sources"]
    check(len(history) == 9, "history")
    for p, expected in {**history, **json.loads(load(HERE / "09C-providers.json"))}.items():
        check(sha(ROOT/p) == expected, f"source drift: {p}")
    check(now == json.loads(load(HERE / "09C-providers.json")), "provider set")
    direct = producers()
    doc, src = load(HIST / "chapters.md"), load(HIST / "sources.md")
    forward, units = chapters(doc, direct)
    rev = reverse(src, direct, forward)
    groups = inquiries(direct)
    output = make_csv(direct, rev, forward, groups)
    if sys.argv[1:] == ["--map"]:
        print(output, end="")
        return
    check(output.encode() == (HERE / "09C-map.csv").read_bytes(), "map drift")
    status()
    closures(direct, rev, groups)
    summary = {}
    for edition in ("r7", "r8"):
        keys = [k for k in rev if direct[k][0] == edition]
        summary[edition] = [len({direct[k][1] for k in keys}), len(keys), sum(len(rev[k][1]) for k in keys)]
    for p, count in (("M3",32), ("T1",14), ("X3",22)):
        check({direct[k][1] for k in rev if direct[k][1].startswith(p+".")} ==
              {f"{p}.{n:02d}" for n in range(1,count+1)}, p)
    # Negative controls operate on in-memory copies, after the integrity gate.
    should_refuse(lambda: chapters(doc.replace("`vision.receipts`", "`vision.memory_last`", 1), direct))
    should_refuse(lambda: chapters(doc.replace("M2.md#q12)", "M2.md#q14)", 1), direct))
    should_refuse(lambda: reverse(src.replace("实收（消息与时刻集）", "实收（毫秒）", 1), direct, forward))
    should_refuse(lambda: reverse(src.replace("[04a](chapters.md#u04a)", "[07c](chapters.md#u07c)", 1), direct, forward))
    should_refuse(lambda: reverse(src.replace("[04a](chapters.md#u04a)", "", 1), direct, forward))
    print("r14.1", len(history), "providers",len(now), "units",len(units),
          "edges",len(forward), "questions/keys/edges",summary)
    print("r20 requests", Counter(groups[k][1] if k in groups else "报告另需" for k in rev if direct[k][0]=="r7"))
    print("units M/L", " ".join(f"{u}="+"/".join(str(sum(direct[k][0]==r for x,k in forward if x==u)) for r in ("r7","r8")) for u in units))
    print("producer, reverse and type mutations refused 5/5. No production receipt.")


if __name__ == "__main__":
    main()
