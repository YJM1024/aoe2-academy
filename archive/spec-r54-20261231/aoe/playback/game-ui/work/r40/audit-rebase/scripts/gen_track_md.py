#!/usr/bin/env python3
"""gen_track_md.py — 由 tracks/*.tsv 生成 R40 各轨 md 摘要（范围/统计/问题清单/改判）。"""
import os, csv
AUDIT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
T = os.path.join(AUDIT, "tracks")
META = {
 "camera-state-controls-engine": ("镜头·状态·操作·引擎", ["camera", "state-time", "controls", "engine"]),
 "hud-menus-overlays": ("界面·菜单·叠加层", ["hud", "menus", "overlays"]),
 "world-color-fog-terrain-sprites-fx": ("色彩·迷雾·地形·精灵·特效", ["colorlight", "fog", "terrain", "sprites", "fx"]),
 "audio": ("音乐·音效·语音与界面提示", ["music", "sfx", "voice"]),
}
ORDER = ["CONFLICT", "ABSENT", "PARTIAL", "UNPROVEN", "OPTIN", "ALIGNED"]
CHANGED = ["CAM-04","CAM-05","CAM-06","CAM-07","CAM-15","CTL-12","HUD-F-04-01","HUD-F-04-02","HUD-F-04-03","HUD-F-06-02","HUD-F-06-03","HUD-F-08-09","HUD-F-09-06","HUD-F-10-02","HUD-F-11-01","MEN-06","OV-02","OV-04","OV-05","HUD-F-02-06","HUD-F-03-03","HUD-F-02-07","HUD-F-08-11","CTL-10"]

def load(fn):
    return list(csv.DictReader(open(os.path.join(T, fn), encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE))
def esc(s): return (s or "").replace("|", "/").replace("\n", " ")

for t, (title, specdirs) in META.items():
    rows = load(t + ".tsv")
    cnt = {k: 0 for k in ORDER}
    for r in rows: cnt[r["status"]] = cnt.get(r["status"], 0) + 1
    L = []
    L.append(f"# {title} · 逻辑一致性核对（R40 重基）\n")
    L.append("- 被测：`playback/game-ui/public`（R39 晋升后正式默认；app.js sha256 0e12652b…、index.html cda778cb…、app.css 097e7f91…）。")
    L.append("- 口径：以当前正式默认（无 URL 开关）为准；ALIGNED/PARTIAL 默认生效，OPTIN 仅显式开关，ABSENT 缺失，CONFLICT 默认与规范相反或启用拟合项，UNPROVEN 规范未解/静态不可判。")
    L.append("- 方法：只读静态核对；未改 `public/`，未启动浏览器或游戏。台账由 R39 行号映射后逐条实读新默认复核。")
    L.append("- 规则来源：" + "、".join(f"`work/p1-spec/p1-{d}/`" for d in specdirs) + "。\n")
    L.append("## 统计\n")
    L.append("| 一致 | 部分 | 未实现 | 冲突 | 未证 | 仅开关 | 合计 |")
    L.append("|---:|---:|---:|---:|---:|---:|---:|")
    L.append(f"| {cnt['ALIGNED']} | {cnt['PARTIAL']} | {cnt['ABSENT']} | {cnt['CONFLICT']} | {cnt['UNPROVEN']} | {cnt['OPTIN']} | {len(rows)} |\n")
    for st, lab in [("CONFLICT", "冲突（默认与规范相反/启用拟合项）"), ("ABSENT", "未实现"), ("PARTIAL", "部分实现"), ("UNPROVEN", "未证（规范未解或静态不可判）"), ("OPTIN", "仅显式开关生效")]:
        sel = [r for r in rows if r["status"] == st]
        if not sel: continue
        L.append(f"## {lab}（{len(sel)} 条）\n")
        L.append("| 编号 | 规范陈述 | 实现位置 | 差距/未解 |")
        L.append("|---|---|---|---|")
        for r in sel:
            L.append(f"| {r['rule_id']} | {esc(r['statement'])[:110]} | {esc(r['impl_ref'])[:110]} | {esc(r['gap'])[:110]} |")
        L.append("")
    al = [r["rule_id"] for r in rows if r["status"] == "ALIGNED"]
    L.append(f"## 零风险（一致）清单（{len(al)} 条）\n")
    L.append("、".join(al) + "\n")
    changed = [r for r in rows if r["rule_id"] in CHANGED]
    if changed:
        L.append("## 本轮改判/重写的条目（R39 → R40）\n")
        for r in changed:
            L.append(f"- **{r['rule_id']} → {r['status']}**：{esc(r['evidence'])}。")
        L.append("")
    L.append("全部 351 条逐行台账见 `tracks/*.tsv`；汇总见 `results/ledger-summary.md`；主报告见 `LOGIC-ACCEPTANCE-R40.md`。")
    open(os.path.join(T, t + ".md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("wrote", t + ".md", len(rows), cnt)
