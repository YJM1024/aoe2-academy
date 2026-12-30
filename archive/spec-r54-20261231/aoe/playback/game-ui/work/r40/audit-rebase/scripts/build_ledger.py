#!/usr/bin/env python3
"""build_ledger.py — 从 tracks/*.tsv 生成台账汇总（JSON + Markdown 骨架）。

用法（在 playback/game-ui 下）：
    python3 work/r40/audit-rebase/scripts/build_ledger.py
输出：
    results/ledger-summary.json       每轨计数、规则清单、严重度排序（CONFLICT>ABSENT>PARTIAL>UNPROVEN>OPTIN>ALIGNED）
    results/ledger-summary.md         可直接并入 LEDGER.md 的统计与问题表
本脚本不改 tracks/ 下任何文件。
"""
import json
import os
import sys

AUDIT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
TRACKS = os.path.join(AUDIT, "tracks")
HEADER = ["rule_id", "statement", "status", "impl_ref", "evidence", "gap", "note"]
ORDER = {"CONFLICT": 0, "ABSENT": 1, "PARTIAL": 2, "UNPROVEN": 3, "OPTIN": 4, "ALIGNED": 5}
TRACK_META = {
    "camera-state-controls-engine": "镜头·状态·操作·引擎",
    "hud-menus-overlays": "界面·菜单·叠加层",
    "world-color-fog-terrain-sprites-fx": "色彩·迷雾·地形·精灵·特效",
    "audio": "音乐·音效·语音",
}


def load():
    rows_by_track = {}
    for fn in sorted(os.listdir(TRACKS)):
        if not fn.endswith(".tsv") or fn.startswith("unresolved"):
            continue
        path = os.path.join(TRACKS, fn)
        with open(path, encoding="utf-8") as f:
            lines = f.read().split("\n")
        rows = []
        for i, line in enumerate(lines):
            if not line.strip() or (i == 0 and line.split("\t") == HEADER):
                continue
            c = line.split("\t")
            if len(c) != 7:
                continue
            rows.append(dict(zip(HEADER, c)))
        rows_by_track[fn[:-4]] = rows
    return rows_by_track


def main():
    data = load()
    summary = {"tracks": {}, "totals": {}, "issues": []}
    if not data:
        print("no track tsv found under", TRACKS)
        return 0
    tot = {k: 0 for k in ORDER}
    md = []
    md.append("## 各方向覆盖统计\n")
    md.append("| 方向 | 规则数 | 一致 | 部分 | 未实现 | 冲突 | 未证 | 仅开关 |")
    md.append("|---|---|---|---|---|---|---|---|")
    for t, rows in data.items():
        cnt = {k: 0 for k in ORDER}
        for r in rows:
            cnt[r["status"]] = cnt.get(r["status"], 0) + 1
            tot[r["status"]] = tot.get(r["status"], 0) + 1
        summary["tracks"][t] = {"n": len(rows), "counts": cnt}
        md.append(f"| {TRACK_META.get(t, t)} | {len(rows)} | {cnt['ALIGNED']} | {cnt['PARTIAL']} | {cnt['ABSENT']} | {cnt['CONFLICT']} | {cnt['UNPROVEN']} | {cnt['OPTIN']} |")
    md.append(f"| **合计** | **{sum(v['n'] for v in summary['tracks'].values())}** | **{tot['ALIGNED']}** | **{tot['PARTIAL']}** | **{tot['ABSENT']}** | **{tot['CONFLICT']}** | **{tot['UNPROVEN']}** | **{tot['OPTIN']}** |")
    summary["totals"] = tot

    md.append("\n## 需优先处理（CONFLICT / ABSENT）\n")
    md.append("| 编号 | 方向 | 状态 | 规范陈述 | 实现/差距 |")
    md.append("|---|---|---|---|---|")
    for t, rows in data.items():
        for r in rows:
            if r["status"] in ("CONFLICT", "ABSENT"):
                st = (r["statement"] or "").replace("|", "/")
                gap = (r["gap"] or r["impl_ref"] or "").replace("|", "/")
                md.append(f"| {r['rule_id']} | {TRACK_META.get(t, t)} | {r['status']} | {st[:100]} | {gap[:100]} |")
    out_json = os.path.join(AUDIT, "results", "ledger-summary.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=1)
    with open(os.path.join(AUDIT, "results", "ledger-summary.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    print("tracks:", {k: v["n"] for k, v in summary["tracks"].items()})
    print("totals:", tot)
    print("->", out_json)
    return 0


if __name__ == "__main__":
    sys.exit(main())
