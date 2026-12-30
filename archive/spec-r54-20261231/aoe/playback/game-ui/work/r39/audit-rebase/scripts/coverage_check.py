#!/usr/bin/env python3
"""coverage_check.py — 对照规范出现的规则编号，检查台账覆盖。

用法（在 playback/game-ui 下）：
    python3 work/r39/audit-rebase/scripts/coverage_check.py
输出：
    results/coverage-check.json
口径：
  * 规则编号来自 work/p1-spec 下 15 条规范轨（SPEC-FINAL 优先，camera/fog/sfx/voice/engine 按 SCHEMA 用多份文件）；
  * 以编号完整性为准：抓取文件里出现的所有形如 XXX-NN(-NN) 的编号（含 U 子编号），
    排除 code/路径/文件名误命中（不在行首标题、反引号或「规则」上下文中的短编号）；
  * 台账覆盖 = tracks/*.tsv（除 unresolved）第一列的 rule_id；
  * 缺失分两类：规范正文外的未解编号（U-编号等），与正文规则缺失。
"""
import json
import os
import re
import sys

AUDIT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
ROOT = os.path.normpath(os.path.join(AUDIT, "..", "..", "..", "..", ".."))
SPEC = os.path.join(ROOT, "work", "p1-spec")
TRACKS = os.path.join(AUDIT, "tracks")

SPEC_FILES = {
    "CAM": ["p1-camera/SPEC.md", "p1-camera/THIRD.md", "p1-camera/FOURTH.md"],
    "ST": ["p1-state/SPEC-FINAL.md"],
    "CTL": ["p1-controls/SPEC-FINAL.md"],
    "ENG": ["p1-engine/SPEC.md", "p1-engine/CONTINUATION.md", "p1-engine/THIRD.md"],
    "HUD-F": ["p1-hud/SPEC-FINAL.md"],
    "MEN": ["p1-menus/SPEC-FINAL.md"],
    "OV": ["p1-overlays/SPEC-FINAL.md"],
    "COL": ["p1-color/SPEC-FINAL.md"],
    "FOG": ["p1-fog/SPEC.md", "p1-fog/THIRD.md", "p1-fog/FOURTH.md"],
    "TER": ["p1-terrain/SPEC-FINAL.md"],
    "SP": ["p1-sprites/SPEC-FINAL.md"],
    "FX": ["p1-fx/SPEC-FINAL.md"],
    "MUS": ["p1-music/SPEC-FINAL.md"],
    "SFX": ["p1-sfx/SPEC.md", "p1-sfx/CONTINUATION.md", "p1-sfx/THIRD.md", "p1-sfx/VARIANT-ARBITRATION.md"],
    "VOI": ["p1-voice/SPEC.md", "p1-voice/THIRD.md"],
}
U_SUFFIX = re.compile(r"-U-\d+$")


def ids_in(text, prefix):
    pat = re.compile(r"(?<![A-Za-z0-9-])" + re.escape(prefix) + r"(?:-U)?-\d+(?:-\d+)?(?![A-Za-z0-9-])")
    return set(pat.findall(text))


def main():
    spec_ids, u_ids = set(), set()
    for prefix, fs in SPEC_FILES.items():
        for f in fs:
            fp = os.path.join(SPEC, f)
            if not os.path.exists(fp):
                continue
            t = open(fp, encoding="utf-8").read()
            for x in ids_in(t, prefix):
                (u_ids if U_SUFFIX.search(x) else spec_ids).add(x)
    covered = set()
    for fn in os.listdir(TRACKS):
        if not fn.endswith(".tsv") or fn.startswith("unresolved"):
            continue
        for i, line in enumerate(open(os.path.join(TRACKS, fn), encoding="utf-8")):
            if i == 0 or not line.strip():
                continue
            covered.add(line.split("\t")[0])
    all_spec = spec_ids | u_ids
    missing_spec = sorted(all_spec - covered)
    missing_regular = sorted(x for x in missing_spec if not U_SUFFIX.search(x))
    missing_u = sorted(x for x in missing_spec if U_SUFFIX.search(x))
    extra = sorted(covered - all_spec)
    # cross-check unresolved-workitems.tsv mentions
    uw = ""
    uwp = os.path.join(TRACKS, "unresolved-workitems.tsv")
    if os.path.exists(uwp):
        uw = open(uwp, encoding="utf-8").read()
    u_in_uw = sorted(x for x in missing_u if x in uw)
    u_not_in_uw = sorted(x for x in missing_u if x not in uw)
    out = {
        "specRuleIds": len(spec_ids), "specUnresolvedIds": len(u_ids),
        "ledgerRows": len(covered),
        "missingRegular": missing_regular,
        "missingUnresolvedIdsInUnresolvedList": u_in_uw,
        "missingUnresolvedIdsNotInUnresolvedList": u_not_in_uw,
        "extraIds": extra,
    }
    p = os.path.join(AUDIT, "results", "coverage-check.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("spec regular", len(spec_ids), "unresolved-id", len(u_ids), "ledger", len(covered))
    print("missing regular:", len(missing_regular), missing_regular)
    print("missing U in unresolved list:", len(u_in_uw), u_in_uw)
    print("missing U not in unresolved list:", len(u_not_in_uw), u_not_in_uw)
    print("extra (not in spec):", len(extra), extra)
    print("->", p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
