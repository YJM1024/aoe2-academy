#!/usr/bin/env python3
"""check_ledger.py — R39 逻辑一致性验收台账可重跑静态检查（无第三方依赖）。

用法（在工作目录 playback/game-ui 下执行）：
    python3 work/r39/audit-rebase/scripts/check_ledger.py
    python3 work/r39/audit-rebase/scripts/check_ledger.py --json results/ledger-check.json

做四件事（只读）：
  1. 记录并核对被测正式默认的文件哈希（public/app.js 等）。
  2. 按 tracks/SCHEMA.md 校验每个 tracks/*.tsv：表头、列数、状态取值、
     rule_id 不重复；statement ≥ 1 字，evidence ≥ 1 字。
  3. 校验每条 impl_ref 里出现的 file:line 是否真实存在（文件存在且行号在范围内）；
     找不到但 impl_ref 写「未找到」的不算错。
  4. 汇总每个轨道的状态计数与紧张点（CONFLICT/PARTIAL/ABSENT/UNPROVEN/OPTIN），
     写入 JSON 结果并打印一张表。
退出码：无结构错误 0，有结构错误 1（impl_ref 越界只报 warning，不失败）。
"""
import argparse
import hashlib
import json
import os
import re
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "..", ".."))  # repo root (aoe)
GAME = os.path.join(ROOT, "playback", "game-ui")
AUDIT = os.path.join(GAME, "work", "r39", "audit-rebase")
TRACKS = os.path.join(AUDIT, "tracks")

EXPECTED = {
    "public/app.js": "b666a33df8fd5a9f",
    "public/colorlight.js": "705f9badc3ec00da",
    "public/colorpipe.js": "8c274650bb384a79",
    "public/index.html": "0a7e9ca0a2e86a62",
    "public/app.css": "a9df4e4dffb3324a",
}
STATUSES = {"ALIGNED", "PARTIAL", "ABSENT", "CONFLICT", "UNPROVEN", "OPTIN"}
HEADER = ["rule_id", "statement", "status", "impl_ref", "evidence", "gap", "note"]
REF_RE = re.compile(r"(public/[\w./-]+|work/[\w./-]+|replay-format/[\w./-]+|\b[\w./-]+\.(?:js|mjs|css|html|json)):(\d+)(?:\s*[-–~]\s*(\d+))?")


def sha256(path, n=16):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()[:n]


def resolve_ref(p):
    cands = [os.path.join(GAME, p), os.path.join(ROOT, p), os.path.join(AUDIT, p), os.path.join(GAME, "public", p)]
    for c in cands:
        if os.path.exists(c):
            return os.path.normpath(c)
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=os.path.join(AUDIT, "results", "ledger-check.json"))
    args = ap.parse_args()

    out = {"generatedBy": "scripts/check_ledger.py", "root": ROOT, "hashes": {}, "expected": EXPECTED,
           "tracks": {}, "issues": [], "warnings": [], "totals": {}}

    # 1. hashes
    for rel, exp in EXPECTED.items():
        p = os.path.join(GAME, rel)
        if not os.path.exists(p):
            out["issues"].append(f"missing delivered file {rel}")
            out["hashes"][rel] = None
            continue
        h = sha256(p)
        out["hashes"][rel] = {"sha256_16": h, "expected16": exp, "match": h.startswith(exp) or exp.startswith(h)}
        if not out["hashes"][rel]["match"]:
            out["warnings"].append(f"hash drift: {rel} {h} != {exp}")

    # 2/3. tracks
    files = sorted(f for f in os.listdir(TRACKS) if f.endswith(".tsv") and not f.startswith("unresolved"))
    if not files:
        out["issues"].append("no track TSV files in tracks/")
    grand = {s: 0 for s in sorted(STATUSES)}
    for fn in files:
        path = os.path.join(TRACKS, fn)
        with open(path, encoding="utf-8") as f:
            lines = f.read().split("\n")
        while lines and lines[-1] == "":
            lines.pop()
        if not lines:
            out["issues"].append(f"{fn}: empty")
            continue
        head = lines[0].split("\t")
        if head != HEADER:
            out["issues"].append(f"{fn}: header mismatch {head}")
        counts = {}
        ids = {}
        rows = 0
        bad = 0
        for i, line in enumerate(lines[1:], start=2):
            if line.strip() == "":
                continue
            cols = line.split("\t")
            rows += 1
            if len(cols) != 7:
                out["issues"].append(f"{fn}:{i}: expected 7 columns, got {len(cols)}")
                bad += 1
                continue
            rid, stmt, st, ref, ev, gap, note = cols
            if st not in STATUSES:
                out["issues"].append(f"{fn}:{i}: bad status {st!r} for {rid}")
                bad += 1
            if not rid.strip():
                out["issues"].append(f"{fn}:{i}: empty rule_id")
            if rid in ids:
                out["issues"].append(f"{fn}:{i}: duplicate rule_id {rid} (first at line {ids[rid]})")
            ids[rid] = i
            if not stmt.strip():
                out["issues"].append(f"{fn}:{i}: empty statement")
            if not ev.strip():
                out["issues"].append(f"{fn}:{i}: empty evidence")
            counts[st] = counts.get(st, 0) + 1
            # impl_ref line existence
            for m in REF_RE.finditer(ref + ";" + note + ";" + ev):
                filepart, ln1, ln2 = m.group(1), int(m.group(2)), m.group(3)
                rp = resolve_ref(filepart)
                if rp is None:
                    out["warnings"].append(f"{fn}:{i} {rid}: ref file not found: {filepart}")
                    continue
                try:
                    nl = sum(1 for _ in open(rp, "rb"))
                except OSError:
                    out["warnings"].append(f"{fn}:{i} {rid}: cannot read {filepart}")
                    continue
                last = int(ln2) if ln2 else ln1
                if ln1 < 1 or last > nl or (ln2 and int(ln2) < ln1):
                    out["warnings"].append(f"{fn}:{i} {rid}: line {filepart}:{ln1}" + (f"-{ln2}" if ln2 else "") + f" out of range (file {nl} lines)")
        out["tracks"][fn] = {"rows": rows, "badRows": bad, "counts": counts}
        for s, c in counts.items():
            grand[s] = grand.get(s, 0) + c
    out["totals"] = grand
    out["totalRows"] = sum(t["rows"] for t in out["tracks"].values())

    os.makedirs(os.path.dirname(args.json), exist_ok=True)
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)

    print("== hashes ==")
    for rel, v in out["hashes"].items():
        print(f"  {rel}: {v and v['sha256_16']} {'OK' if v and v['match'] else 'DIFF'}")
    print("== tracks ==")
    print(f"{'track':48s} {'rows':>4s} " + " ".join(f"{s:>8s}" for s in sorted(STATUSES)))
    for fn, t in out["tracks"].items():
        c = t["counts"]
        print(f"{fn:48s} {t['rows']:>4d} " + " ".join(f"{c.get(s,0):>8d}" for s in sorted(STATUSES)))
    print(f"{'TOTAL':48s} {out['totalRows']:>4d} " + " ".join(f"{grand.get(s,0):>8d}" for s in sorted(STATUSES)))
    print(f"issues={len(out['issues'])} warnings={len(out['warnings'])} -> {args.json}")
    for x in out["issues"][:40]:
        print("  ISSUE", x)
    for x in out["warnings"][:40]:
        print("  warn", x)
    return 1 if out["issues"] else 0


if __name__ == "__main__":
    sys.exit(main())
