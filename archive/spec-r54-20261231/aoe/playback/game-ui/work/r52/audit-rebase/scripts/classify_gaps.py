#!/usr/bin/env python3
"""classify_gaps.py — 把 R52 台账 351 条归为「规范已证规则」与「规范缺口」两类，并给缺口指出下一轮规范线。
只读 tracks/*.tsv；写 results/gap-classification.tsv 与 results/ledger-summary.json 的 gap_classification 段。可重复执行。
口径：
  A_CLOSED   主体规则已证，且条文/缺口/备注无「未解/未定/未证…」标记 → 规范已证规则，实现状态见 status 列。
  B_EDGE     主体规则已证（status 非 UNPROVEN），但边界处挂有规范缺口标记（调用者/量纲/默认值/数据表等）。
  C1_STATIC  示例条目本身停在未证（UNPROVEN），但属引擎程序/数据/资源的静态分析可继续闭合。
  C2_NOTRULE 未证项中已作废、已被后条修订、仅 CA 参考、或纯数据统计（无规则可补）。
下一轮规范线：按编号前缀归到 画面（color/fog/terrain/sprites/fx）、界面与交互（hud/menus/overlays/controls）、
声音（music/sfx/voice）、状态与时间（state/camera/engine）。"""
import json, os, re, collections

AUDIT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
TRACKS = ["camera-state-controls-engine.tsv", "hud-menus-overlays.tsv", "world-color-fog-terrain-sprites-fx.tsv", "audio.tsv"]
GAPKW = re.compile(r"未解|未定|未证|未恢复|未找到|未定义|无法核对|无规则可核|待验证|待证|未反查|未追|未确认|未验|未明确|未核对")
# 未证项中属「不是可补的规则」的编号：作废/已被后条修订/仅 CA 参考/纯数据统计/文档缺号
NOTRULE = {
  "CAM-08": "仅 CA 参考，且 CAM-12 已给原版投影公式",
  "CAM-10": "已被 CAM-15/17 修订",
  "CAM-11": "已被 CAM-19/21 修订",
  "CAM-16": "已被 CAM-15/17/19 修订",
  "ST-04": "长录像观察值，非协议规则",
  "ST-09": "可行性边界结论，无实现规则",
  "ST-12": "数据统计结论",
  "COL-04": "条文已作废（改见 COL-24/25）",
  "SP-09": "个别帧阴影包围盒的边缘现象，非规则",
  "FX-07": "仅 CA 参考（非原版依据）",
  "FX-08": "仅 CA 参考（非原版依据）",
  "FX-09": "仅 CA 参考（非原版依据）",
  "FX-10": "仅 CA 参考（非原版依据）",
  "SFX-16": "参考录音归因，非实现规则",
  "SFX-25": "数据表统计（某事件号不在表内）",
  "SFX-32": "规范缺正文，需补录或删号",
  "SFX-33": "规范空编号，需补录或删号",
  "VOI-18": "数据统计，非实现规则",
}
# 静态路线（一句话）：给 C1 与 B 类缺口写「下一步去哪查」
ROUTE = {
 "CAM": "镜头/投影：p1-camera；按已定位函数与调用者继续静态反汇编（相机状态机、边界换算、能力查询默认值）",
 "ST": "状态与时间：p1-state/p1-engine；回放时钟、暂停帧流、生命值派生",
 "CTL": "局内操作反馈：p1-controls；控件函数与数据字段",
 "ENG": "引擎与选项默认值：p1-engine；选项表与数据结构静态读取",
 "HUD": "界面布局与材质：p1-hud；widgetui 定义 + 引擎绘制函数 + 资源表",
 "MEN": "菜单/选项/统计页：p1-menus；菜单定义与界面数据",
 "OV": "叠加层：p1-overlays；HealthBarDraw/SubmitStatusBar 一族函数与运行时颜色表",
 "FX": "粒子与动态效果：p1-fx；粒子管理器函数与资源",
 "COL": "画面合成与色彩：p1-color；合成程序、常量写点、选项读取",
 "FOG": "战争迷雾：p1-fog；可见度/探索数据与调色表",
 "TER": "地形与图层：p1-terrain；地形图元与遮罩资源",
 "SP": "精灵渲染：p1-sprites；精灵绘制通道、朝向、全局常量默认值",
 "MUS": "配乐与混音：p1-music；Wwise 事件/状态表与本体调用点",
 "SFX": "音效：p1-sfx；事件号到模板、触发入口、限频/并发",
 "VOI": "人声与提示音：p1-voice；事件分发函数与文案表",
}

rows = []
for fn in TRACKS:
    lines = open(os.path.join(AUDIT, "tracks", fn), encoding="utf-8").read().split("\n")
    for ln in lines[1:]:
        if ln.strip():
            rows.append((fn.replace(".tsv", ""), ln.split("\t")))

def bucket(c):
    rid, st, text = c[0], c[2], " ".join([c[1], c[5], c[6]])
    marked = bool(GAPKW.search(text))
    if st == "UNPROVEN":
        return ("C2_NOTRULE" if rid in NOTRULE else "C1_STATIC")
    return "B_EDGE" if marked else "A_CLOSED"

out = [["rule_id", "track", "status", "bucket", "prefix", "spec_line", "gap_marker", "note"]]
counts = collections.Counter(); byline = collections.Counter(); byline_b = collections.Counter()
for track, c in rows:
    b = bucket(c)
    rid = c[0]; pre = rid.split("-")[0]
    note = NOTRULE.get(rid, "")
    out.append([rid, track, c[2], b, pre, ROUTE.get(pre, ""), ("1" if GAPKW.search(" ".join([c[1], c[5], c[6]])) else "0"), note])
    counts[b] += 1
    if b in ("B_EDGE", "C1_STATIC"):
        byline[pre] += 1
        if b == "B_EDGE":
            byline_b[pre] += 1

with open(os.path.join(AUDIT, "results", "gap-classification.tsv"), "w", encoding="utf-8") as f:
    for r in out:
        f.write("\t".join(r) + "\n")

print(json.dumps({"counts": counts, "byline": byline, "byline_B": byline_b,
                  "total": len(rows)}, ensure_ascii=False, indent=1))

# 并入 ledger-summary.json 的 gap_classification 段（若文件不存在则新建）
sj = os.path.join(AUDIT, "results", "ledger-summary.json")
summary = {}
if os.path.exists(sj):
    try: summary = json.load(open(sj, encoding="utf-8"))
    except Exception: summary = {}
summary.setdefault("total", len(rows))
summary.setdefault("counts", dict(collections.Counter(c[2] for _, c in rows)))
summary["gap_classification"] = {
    "note": "351 条按「规范已证规则 vs 规范缺口」归类（scripts/classify_gaps.py 可复算；逐条见 results/gap-classification.tsv）",
    "A_CLOSED": counts["A_CLOSED"], "B_EDGE": counts["B_EDGE"],
    "C1_STATIC": counts["C1_STATIC"], "C2_NOTRULE": counts["C2_NOTRULE"],
    "gap_total": counts["B_EDGE"] + counts["C1_STATIC"] + counts["C2_NOTRULE"],
    "by_prefix": dict(byline),
}
json.dump(summary, open(sj, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
