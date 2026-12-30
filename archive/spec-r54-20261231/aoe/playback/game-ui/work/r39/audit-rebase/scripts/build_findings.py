#!/usr/bin/env python3
"""build_findings.py — 从 tracks/*.tsv 生成四线 findings 清单 FINDINGS.md。

用法（在 playback/game-ui 下）：
    python3 work/r38/logic-audit/scripts/build_findings.py
输出：
    <audit>/FINDINGS.md
口径：按线（画面 / 界面与交互 / 声音 / 状态·时间·引擎）分组，只列非 ALIGNED 的条目，
按状态严重度排序（CONFLICT > ABSENT > PARTIAL > UNPROVEN > OPTIN）；
ALIGNED 只列编号（零风险清单），不与 findings 混排。
不修改 tracks/ 下任何文件。
"""
import os

AUDIT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
TRACKS = os.path.join(AUDIT, "tracks")
ORDER = {"CONFLICT": 0, "ABSENT": 1, "PARTIAL": 2, "UNPROVEN": 3, "OPTIN": 4, "ALIGNED": 5}
LABEL = {"CONFLICT": "冲突", "ABSENT": "未实现", "PARTIAL": "部分",
         "UNPROVEN": "未证", "OPTIN": "仅开关", "ALIGNED": "一致"}

# 四条线（三线口径 + 状态时间引擎）
LINES = [
    ("画面线", "镜头·投影·色彩·迷雾·地形·精灵·特效", ("CAM", "COL", "FOG", "TER", "SP", "FX")),
    ("界面与交互线", "HUD·菜单·叠加层·局内操作", ("HUD-F", "MEN", "OV", "CTL")),
    ("声音线", "配乐·音效·语音与界面提示", ("MUS", "SFX", "VOI")),
    ("状态·时间·引擎线", "回放时钟·帧与时间·引擎结构", ("ST", "ENG")),
]


def prefix(rid):
    for p in ("HUD-F", "CAM", "ST", "CTL", "ENG", "MEN", "OV", "COL", "FOG", "TER", "SP", "FX", "MUS", "SFX", "VOI"):
        if rid.startswith(p + "-"):
            return p
    return "?"


def load():
    rows = []
    for fn in sorted(os.listdir(TRACKS)):
        if not fn.endswith(".tsv") or fn.startswith("unresolved"):
            continue
        for i, line in enumerate(open(os.path.join(TRACKS, fn), encoding="utf-8")):
            if i == 0 or not line.strip():
                continue
            c = line.rstrip("\n").split("\t")
            if len(c) != 7:
                continue
            rows.append(dict(zip(["id", "st", "status", "impl", "ev", "gap", "note"], c), track=fn[:-4]))
    return rows


def cell(s):
    return (s or "").replace("|", "\\|").replace("\n", " ").strip()


def main():
    rows = load()
    out = []
    out.append("# R39 逻辑一致性验收 · 四线 findings 清单")
    out.append("")
    out.append("> 被测对象：`playback/game-ui/public`（R38-MERGE 正式默认，`app.js` sha256 前 16 位 `b666a33df8fd5a9f`（4623 行））。")
    out.append("> 口径：AGENTS.md 第九之二节——先逻辑一致性，后精确对比；本清单只列**非一致**条目（CONFLICT / ABSENT / PARTIAL / UNPROVEN / OPTIN），按严重度排序。逐条规范陈述、原版依据、实现位置见 `tracks/*.tsv` 对应行；本清单是给各线负责人的待办视图。")
    out.append("")
    tot = {}
    for _, _, ps in LINES:
        for p in ps:
            pass
    # 计数
    counts = {}
    for name, desc, ps in LINES:
        rs = [r for r in rows if prefix(r["id"]) in ps]
        c = {k: 0 for k in ORDER}
        for r in rs:
            c[r["status"]] += 1
        counts[name] = (len(rs), c)
    out.append("## 一、总览")
    out.append("")
    out.append("| 线 | 范围 | 条数 | 一致 ALIGNED | 冲突 CONFLICT | 未实现 ABSENT | 部分 PARTIAL | 未证 UNPROVEN | 仅开关 OPTIN |")
    out.append("|---|---|---:|---:|---:|---:|---:|---:|---:|")
    for name, desc, ps in LINES:
        n, c = counts[name]
        out.append("| %s | %s | %d | %d | %d | %d | %d | %d | %d |" % (
            name, desc, n, c["ALIGNED"], c["CONFLICT"], c["ABSENT"], c["PARTIAL"], c["UNPROVEN"], c["OPTIN"]))
    n_all = len(rows)
    c_all = {k: sum(r["status"] == k for r in rows) for k in ORDER}
    out.append("| **合计** | — | **%d** | **%d** | **%d** | **%d** | **%d** | **%d** | **%d** |" % (
        n_all, c_all["ALIGNED"], c_all["CONFLICT"], c_all["ABSENT"], c_all["PARTIAL"], c_all["UNPROVEN"], c_all["OPTIN"]))
    out.append("")
    out.append("说明：三线口径外加「状态·时间·引擎」一线，因为回放时钟与帧寻址是画面与界面验收的前置条件，且引擎结构条目无法归入画面/界面/声音任一线。ENG 的 13 条 ABSENT 全部是原版多段渲染管线的结构缺失，按规范 §0「结构差距不判缺陷」不单独判为缺陷；ENG-01/02/09/11/14/19 六条描述性条目本就判 ALIGNED。CAM 的 7 条 ABSENT 中 CAM-02/04/05/07/09 五条属原版脚本层与对象布局，不构成回放视觉差异；CAM-19/21 是可见格裁剪循环未实现。已在各自 TSV note 注明。")
    out.append("")
    seq = 0
    for name, desc, ps in LINES:
        seq += 1
        rs = [r for r in rows if prefix(r["id"]) in ps]
        rs.sort(key=lambda r: (ORDER[r["status"]], r["id"]))
        n, c = counts[name]
        out.append("## %d. %s（%s）" % (seq + 1, name, desc))
        out.append("")
        out.append("合计 %d 条：冲突 %d、未实现 %d、部分 %d、未证 %d、仅开关 %d、一致 %d。" % (
            n, c["CONFLICT"], c["ABSENT"], c["PARTIAL"], c["UNPROVEN"], c["OPTIN"], c["ALIGNED"]))
        out.append("")
        for st in ("CONFLICT", "ABSENT", "PARTIAL", "UNPROVEN", "OPTIN"):
            sub = [r for r in rs if r["status"] == st]
            if not sub:
                continue
            sub_idx = ("CONFLICT", "ABSENT", "PARTIAL", "UNPROVEN", "OPTIN").index(st) + 1
            suffix = "优先处理：" if st == "CONFLICT" else ""
            out.append("### %d.%d %s%s（%s，%d 条）" % (seq + 1, sub_idx, suffix, st, LABEL[st], len(sub)))
            out.append("")
            out.append("| 编号 | 规范要求 / 差距（gap） | 实现位置 impl_ref | 备注 |")
            out.append("|---|---|---|---|")
            for r in sub:
                gap = r["gap"] if r["gap"] else r["st"]
                note = r["note"] if r["note"] else ""
                out.append("| %s | %s | %s | %s |" % (r["id"], cell(gap), cell(r["impl"]), cell(note)))
            out.append("")
    # 零风险
    seq += 1
    out.append("## %d. 零风险清单（ALIGNED，%d 条，整场默认无需改动）" % (seq + 1, c_all["ALIGNED"]))
    out.append("")
    for name, desc, ps in LINES:
        al = [r["id"] for r in rows if r["status"] == "ALIGNED" and prefix(r["id"]) in ps]
        out.append("- **%s**（%d）：%s" % (name, len(al), "、".join(al)))
    out.append("")
    out.append("## %d. 阅读与使用说明" % (seq + 2))
    out.append("")
    out.append("1. 每条编号的完整七列（规范陈述 statement、状态、实现位置、判定依据 evidence、差距 gap、备注）在 `tracks/*.tsv`；线内排序与分组说明见 `tracks/*.md`。")
    out.append("2. CONFLICT 是必须先改的硬冲突：默认行为与规范明确相反，或默认启用了规范明令禁止的拟合/无依据参数（AGENTS.md 总体原则第 2 条）。")
    out.append("3. ABSENT 是规范有要求、默认无实现；PARTIAL 是已有实现但缺条件/缺数据/缺通道；UNPROVEN 是规范本身未解或静态无法判定，不属实现缺陷，归 `UNRESOLVED-WORKITEMS.md`；OPTIN 是只在显式开关后才生效，不计入默认一致。")
    out.append("4. 本清单不含任何像素评分、截图或听感结论；逻辑一致而表现不同的项只归第二步精确对比记录（AGENTS.md 第九之二节）。")
    out.append("")
    path = os.path.join(AUDIT, "FINDINGS.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    print("wrote", path, "lines", len(out), "rows", len(rows))


if __name__ == "__main__":
    main()
