#!/usr/bin/env python3
"""patch_r52.py — 在 rebase_r52.py 重基后的 tracks 上施加 R44–R51 期间已晋升/已取证事项的人工核对改动（R52）。
只改状态/实现引用/依据/缺口/备注；不改条文（statement 列）。幂等：先跑 rebase_r52.py 再跑本脚本。
改判依据：work/r44/hud-evidence REPORT（HUD-F-10-04 晋升）、work/r44/merge-hud/PROMOTION.md、
work/r46/hud-residual、work/r47/speedmap-gate、work/r48/speed-merge（速度倍率默认开）、
work/r50/hpwin-merge（受伤窗口默认开）、work/r50/hpbar-geometry（血条几何取证）。"""
import json, os

AUDIT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
TRACKS = ["camera-state-controls-engine.tsv", "hud-menus-overlays.tsv", "world-color-fog-terrain-sprites-fx.tsv", "audio.tsv"]

E = {
 "HUD-F-10-04": ("PARTIAL",
   "public/app.js:25-34;public/app.js:220;public/app.js:2747;public/app.js:2756;public/app.js:3360;public/app.js:4678",
   "规范 HUD-F-10-04；R44 14:01 晋升：古典五风格（CivPersian/CivGreek/CivMacedonian/CivThracian/CivPuru）的盾牌材质名 = hud_style + eras.json 该时代 ShieldMaterialName + Normal（widgetui/materials.json 已注册、20 张原版 Normal 图入 data/ui-afri）；?classicshield=0 回退。其余 11 套基础风格仍以 CivAsia/CivAfri 两套回退，材质名运行时拼接点仍未定位。",
   "古典五风格材质名已证并接入默认；其余风格材质缺失、运行时拼接点仍未定位（推断）",
   "R52 改判：UNPROVEN→PARTIAL（R44 晋升，古典五套已接默认）"),
 "HUD-F-10-01": ("PARTIAL",
   "public/app.js:216;public/app.js:219;public/app.js:220;public/app.js:25-34",
   "规范 §1.10；R30_CIV_HUD_STYLE 63 项完整拷贝；R44 起古典五风格 20 张 Normal 时代盾已入 data/ui-afri（HUD-F-10-04）；其余 14 套皮肤仍只有 CivAsia 与 CivAfri 两套贴图可用，除古典五套外统一映射 afri。",
   "16 套皮肤贴图仍只有 afri/asia 两套 + 古典五套 Normal 盾；Active/Hover 态与其余样式缺失",
   "R52 核对：R44 晋升后补记"),
 "HUD-F-10-02": ("PARTIAL",
   "public/app.js:3316-3340;public/app.js:3353-3362;public/app.js:25-34",
   "规范§1.10；AgeBar 进度=clamp(研究进度/升级时长,0,1)，盾按当前时代取 Normal 图；R44 起古典五风格按 R44_ANTIQUITY_SHIELD 取材质名（HUD-F-10-04）；0x10362cce8 的 state 1/2/3/5 三态选择未做。",
   "盾三态/StateGroup 未实现；+0x294/+0x298 非直读（研究进度还原）；`hud_style` 14 套未接。",
   "R52 核对：R44 后古典五风格材质名已接，三态仍缺"),
 "HUD-F-09-06": ("PARTIAL",
   "public/index.html:102-105;public/app.js:3635-3647;public/app.js:3684-3688",
   "规范§1.9；R46 已取得速度倍率表（0x1032bff5c：索引 0/1/2/3 → 0.5/1/4.0/8.0；16.0 仅 FASTREPLAY 字节非 0，默认 0）；R48 默认开（?speedmap=0 回退）：四按钮按 data-slot 取 SPEED_SLOT_ENGINE，setSpeed 仅接受 0.5/1/4/8，旧 ?speedfit=1 对照集保留；R47 页面自测四档内容推进 0.482/0.962/3.863/7.734 倍、非法值拒收、高倍速帧错位由 FASTCATCH 默认开修复。",
   "按钮提示词仍手写；Disabled/GroupActive 时机未解；热键触发索引范围未追",
   "R52 复核：R46/R48 后四档倍率已证并默认启用，状态仍 PARTIAL（提示词/状态时机未证）"),
 "CTL-08": ("PARTIAL",
   "public/index.html:87-110;public/app.js:176-204;public/audio-voice.js:125-152",
   "规范 CTL-08；回放栏控件齐全（含新增 Collapse/Expand），点击音改由 widgetui 表决定（audio-ui-sounds.js，Audio 页 132 文件 284 处）；WatchPlayer 无功能；速度倍率已证（HUD-F-09-06，R48 默认开）。",
   "WatchPlayer 无功能；其余控件四态/状态时机见 HUD-F-09-06",
   "R52 复核：速度倍率未证一项撤销"),
 "ST-22": ("ALIGNED",
   "public/app.js:3598;public/app.js:3635-3688",
   "规范 ST-22。默认 SPEEDMAP 开：setSpeed 接受 0.5/1/4/8 并按按钮槽取 SPEED_SLOT_ENGINE，重锚 anchorTime/anchorPerf；tick 用 target=anchorTime+(now-anchorPerf)*speed，帧仍由 frameAtTime 取；?speedmap=0 回退 1×，?speedfit=1 保留旧拟合集。",
   "?speedfit=1 对照集为旧拟合，仅开关下",
   "R52 复核：原备注「0.5/1/2/4/8 为 CA 倍率未互证」撤销（R46 引擎倍率表已证）"),
 "OV-01": ("PARTIAL",
   "public/app.js:1816-1832;public/app.js:1964-1969;public/app.js:1835;public/app.js:1878;public/app.js:1884;public/app.js:4709",
   "规范 §2.1 已证实（引擎）；R50 起受伤显示窗口由 hp-window-drops.json 逐实体重建并默认开（HPWIN_REBUILD 默认真，?hpwin=legacy|off 回退；严格降血才开窗、clock<expiry、无掉血不续期；47,193 实体/88,444 条）；hpR30Visible 仍用名称 classic/default/always/none，M 数值映射未证。",
   "窗口已默认重建；M 数值→模式映射未证；flag/普通单位选中路未还原；实现真值表为语义近似",
   "R52 复核：R50 hpwin 默认晋升后窗口部分已实现，状态仍 PARTIAL"),
 "OV-02": ("PARTIAL",
   "public/app.js:1888-2005",
   "规范§2.1；默认 drawHpBars 按 SubmitStatusBar 次序三段：外框→底槽→按血量比填充；R50-hpbar-geometry：原版填充右界为连续浮点比例（不取整），尺寸/边框乘界面缩放 s14；当前仍 canvas 三段矩形、填充 Math.round(fillW*ratio)、s14=1 未乘。",
   "非顶点级同序提交；填充取整与 s14 缩放偏离原版；alpha 混合未证（参考图 alpha=255 不透明，当前 rgba 0.5 source-over）",
   "R52 核对：R50 hpbar-geometry 证据补记；状态仍 PARTIAL"),
 "OV-03": ("PARTIAL",
   "public/app.js:1866;public/app.js:1900-1930",
   "规范 §2.1；hpR30Thickness 按 t=((s11−1)*2)*(2.5−s13)+s13，w24=trunc(t*32)、w8=trunc(t*4)，h=w8+3；R50-hpbar-geometry：y 锚点取原版逐实体投影字段 [ov+0x140..0x146]（随实体不同），当前用 spriteScreen 近似，实测差 75–183px；两套 extent 字段不在行数据，取 s9=s10=0.5、s8=1.0；s14 未乘。",
   "y 锚点/位置为近似（缺逐实体投影字段）；无 z 通道；未按 M 分支取两套 extent 字段；s14 未乘；UI 缩放运行期读值未证",
   "R52 核对：R50 hpbar-geometry 证据补记；状态仍 PARTIAL"),
 "OV-04": ("ALIGNED",
   "public/app.js:1846-1860;public/app.js:1928-1949;public/app.js:1951-2005",
   "规范§2.1；R39-hpcolor 已晋升：默认按玩家号查 table A(16 槽)→original.pal 取填充/底槽/外框索引（0x10340b2a4/0x1029145c4），alpha 0x80；?hpcolor=fit 旧拟合仅对照，?hpclassic=1 为经典模式；R50-hpbar-geometry：参考截图血条为不透明纯色（alpha=255），与 0x80 source-over 不符。",
   "混合状态未证（按顶点 alpha 0x80 source-over 叠加；参考图 alpha=255）；受击闪条颜色索引未接（归 OV-05）。",
   "R52 核对：R50 证据补记；状态仍 ALIGNED"),
}

counts = {}; total = 0; changed = []
for fn in TRACKS:
    p = os.path.join(AUDIT, "tracks", fn)
    src = open(p, encoding="utf-8").read().split("\n")
    out = [src[0]]
    for line in src[1:]:
        if not line.strip():
            continue
        c = line.split("\t")
        rid = c[0]
        if rid in E:
            e = E[rid]; before = c[2]
            c[2], c[3], c[4], c[5], c[6] = e[0], e[1], e[2], e[3], e[4]
            changed.append((rid, before, e[0]))
        out.append("\t".join(c)); counts[c[2]] = counts.get(c[2], 0) + 1; total += 1
    open(p, "w", encoding="utf-8").write("\n".join(out) + "\n")

json.dump({"baseline": "public/app.js 494cd0d5（R44 台账）→ 当前默认 2ec6dd0a（R50 hpwin 默认开）",
           "total": total, "counts": counts, "changed": sorted(E),
           "status_changes": changed},
          open(os.path.join(AUDIT, "results", "ledger-summary.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("total", total, counts); print("changed", len(changed), changed)
