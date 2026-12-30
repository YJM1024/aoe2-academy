#!/usr/bin/env python3
"""rebase_r40.py — R39 台账（被测 b666a33d）→ R40 基线（被测 0e12652b）。
输入：work/r39/audit-rebase/tracks/*.tsv（原件）；本目录 results/*.line-map.json。
只写 work/r40/audit-rebase/tracks/*.tsv；public/ 只读。幂等（每次从 R39 原件重算）。
"""
import csv, json, os, re

AUDIT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
R39 = os.path.normpath(os.path.join(AUDIT, "..", "..", "r39", "audit-rebase", "tracks"))
TR = ["camera-state-controls-engine.tsv", "hud-menus-overlays.tsv", "world-color-fog-terrain-sprites-fx.tsv", "audio.tsv"]
MAPS = {
  "public/app.js": json.load(open(os.path.join(AUDIT, "results", "app.js.line-map.json"))),
  "public/index.html": json.load(open(os.path.join(AUDIT, "results", "index.html.line-map.json"))),
  "public/app.css": json.load(open(os.path.join(AUDIT, "results", "app.css.line-map.json"))),
}
REF = re.compile(r"(public/(?:app\.js|index\.html|app\.css)):(\d+)(?:\s*[-–~]\s*(\d+))?")
WARN = []

# 人工指定新行段（依据：R39 晋升记录 + 本轮逐条实读 public/app.js）
OVR = {
 "HUD-F-04-03": "public/index.html:47",
 "HUD-F-04-01": "public/index.html:45;public/index.html:47;public/index.html:49-53;public/app.css:37",
 "HUD-F-04-02": "public/index.html:47;public/index.html:49;public/index.html:50;public/index.html:51;public/index.html:52;public/index.html:53",
 "HUD-F-06-03": "public/app.js:3029-3033;public/app.js:3035",
 "HUD-F-06-02": "public/index.html:56;public/index.html:60;public/app.css:46;public/app.css:53;public/app.js:3032-3035",
 "HUD-F-09-06": "public/index.html:102-105;public/app.js:3367-3374",
 "HUD-F-11-01": "public/index.html:14-15;public/app.js:58-73;public/app.css:220-221",
 "OV-04": "public/app.js:1672-1686;public/app.js:1754-1775;public/app.js:1797-1816",
 "OV-02": "public/app.js:1797-1816",
 "CAM-04": "public/app.js:763-784",
 "CAM-05": "public/app.js:785-806",
 "CAM-06": "public/app.js:757-761;public/app.js:773-829;public/app.js:963-979;public/app.js:3284;public/app.js:4333-4336",
 "CAM-07": "public/app.js:808-829",
 "CAM-15": "public/app.js:749;public/app.js:830-833;public/app.js:918-921",
 "CAM-17": "public/app.js:749;public/app.js:763-771;public/app.js:830-833",
 "CTL-12": "public/app.js:3046-3081;public/app.js:3094-3103;public/index.html:31-32;public/app.css:27-32",
 "CTL-10": "public/app.js:3077-3092;public/app.js:3058-3081",
 "HUD-F-02-06": "public/app.js:3015;public/app.js:3058-3081;public/app.js:3094-3103;public/index.html:31-33;public/app.css:26-32",
 "HUD-F-02-07": "public/index.html:31-33;public/app.css:27-32;public/app.js:3094-3103",
 "HUD-F-10-02": "public/app.js:3058-3081;public/app.js:3094-3103",
 "HUD-F-03-03": "public/index.html:39;public/app.css:175;public/app.js:2595-2603;public/app.js:3027",
 "HUD-F-08-11": "public/app.js:2512-2520;public/app.js:2565-2569",
 "HUD-F-08-09": "public/app.css:192-194;public/app.js:2568-2569",
 "HUD-F-08-07": "public/app.js:2512-2520;public/app.js:2545;public/app.js:2565-2569",
 "MEN-06": "public/app.js:3458-3461;public/app.js:4602;public/app.js:4794-4797",
 "HUD-F-09-05": "public/index.html:95;public/index.html:102-105;public/index.html:125;public/app.js:90;public/app.js:3105",
 "ST-22": "public/app.js:3364-3374;public/app.js:3124",
 "ST-11": "public/app.js:3032-3035",
 "ST-14": "public/app.js:3087-3090;public/app.js:2081",
 "ST-32": "public/app.js:3087-3091;public/app.js:2273",
 "SP-01": "public/app.js:1124-1160;public/app.js:1962-2085",
 "SP-19": "public/app.js:1295-1320;public/app.js:1124-1160",
 "SP-31": "public/app.js:1295-1320;public/app.js:1124-1160",
 "SP-12": "public/app.js:468-521;public/app.js:2071-2090;public/app.js:1962-1968",
 "SP-22": "public/app.js:1962-2050",
 "SP-23": "public/app.js:2041-2085",
 "SP-24": "public/app.js:1962-2050",
 "SP-25": "public/app.js:1962-2010",
 "SP-26": "public/app.js:1962-2050",
 "SP-32": "public/app.js:1124-1160;public/app.js:1962-2085",
 "SFX-03": "public/audio-voice.js:45-52,115-138;public/index.html:82-107",
 "HUD-F-02-01": "public/index.html:18-24;public/app.css:20-21",
 "HUD-F-04-03-note": "",
}

E = {
 "HUD-F-02-01": dict(status="PARTIAL",
   impl="public/index.html:18-24;public/app.css:20-21",
   evidence="规范§1.2；R39 未改此件：面板 CivAfri 875×138 在 (0,0)，五图标 42×42 坐标 7.5/107.5/207.5/307.5/406.5 与材质名一致；Population 仍 top=9px（应为 7.5）。",
   gap="人口图标 top 9 与规范 7.5 差 1.5px；title 仍为中文自拟，未取 Help 编号 42011 等。"),
 "HUD-F-04-03": dict(status="ALIGNED",
   impl="public/index.html:47",
   evidence="规范§1.4；index.html:47 的 52×52 @(1599,2) 已改 src=/ui/IconsMenuTechtreeAztecs.png、alt/title=完整科技树；原文明圆徽与拟合标注已删。",
   gap="—",
   note="仅 Normal 静态图（无 Hover/Pressed 切换，归 HUD-F-04-01）"),
 "HUD-F-04-01": dict(
   evidence="规范§1.4；底板与五键 32×32 位置材质一致；最左 52×52 槽已换 Techtree 材质（index.html:47，HUD-F-04-03 消解）；五键仍仅 Normal 图。",
   gap="五键无 Hover/Active/Disabled 态；Techtree 仅 Normal 静态图。"),
 "HUD-F-04-02": dict(
   evidence="规范§1.4；科技树键 title 已为「完整科技树」；其余五键仍为「目标（装饰）/聊天/外交（装饰）/设置（装饰）/菜单（装饰）」，未取 Help 原文。",
   gap="五键提示为自拟中文（任务→目标，带「（装饰）」），未按 Help 键编号取原文。"),
 "HUD-F-06-03": dict(status="ALIGNED",
   impl="public/app.js:3029-3033;public/app.js:3035",
   evidence="规范§1.6；R39 改默认：事件行距 20、色 #391c1b(57,28,27)、y+=20；条数不再取 5/6，改按框高 floor(h/20)；聊天 lineH 20。默认已无 21.4/22 与玩家色拟合。",
   gap="伸缩/滚动规则规范未解；框高固定 125/250 不随行数伸（归 HUD-F-06-02）。",
   note="? 无开关，默认路径生效"),
 "HUD-F-06-02": dict(
   evidence="规范§1.6；两框位置/尺寸与 inset 正确，字号 20px；R39 起行距 20（非 22）、默认字色 #391c1b、事件与聊天统一按框高容量；仍无 autoscroll。",
   gap="无自动滚动；事件首行 y=lr.y+1 为自定偏移；框高固定不随行数伸缩。"),
 "HUD-F-09-06": dict(status="PARTIAL",
   impl="public/index.html:102-105;public/app.js:3367-3374",
   evidence="规范§1.9；R39 改默认：慢/快/最快三槽去掉 data-speed（data-slot），仅正常槽 data-speed=1；setSpeed 默认只接受 1（SPEEDFIT 才恢复 0.5/1/2/4/8）。拟合倍率已退出默认。",
   gap="三槽真实语义/倍率未解（默认点击无效）；提示词仍手写；Disabled/GroupActive 时机未解。",
   note="?speedfit=1 为对照开关"),
 "HUD-F-11-01": dict(status="ALIGNED",
   impl="public/index.html:14-15;public/app.js:58-73;public/app.css:220-221",
   evidence="规范§1.11；R39 改默认：HUDFIX 无参数时 {on:false,bottom:false,top:false,score:false}，两 div 保持 hidden；?hudfix=all|bottom|top|score 仅作对照开关。默认不再显示装饰条。",
   gap="—"),
 "OV-04": dict(status="ALIGNED",
   impl="public/app.js:1672-1686;public/app.js:1754-1775;public/app.js:1797-1816",
   evidence="规范§2.1；R39-hpcolor 已晋升：默认按玩家号查 table A(16 槽)→original.pal 取填充/底槽/外框索引（0x10340b2a4/0x1029145c4），alpha 0x80；?hpcolor=fit 旧拟合仅对照，?hpclassic=1 为经典模式。",
   gap="混合状态未证（按顶点 alpha 0x80 source-over 叠加）；受击闪条颜色索引未接（归 OV-05）。",
   note="表 A 槽位=玩家号 1..8，槽 0 白；帧索引恒 0"),
 "OV-02": dict(
   evidence="规范§2.1；默认 drawHpBars 现按 SubmitStatusBar 次序画三段：外框整矩形(pal0,α0x80)→内缩底槽→按血量比填充；仍为 2D canvas 矩形而非顶点四顶点提交/着色器直通。",
   gap="非顶点级同序提交（canvas 三段填充近似）；厚度仍用 R30 公式（s9/s11）。"),
 "OV-05": dict(
   evidence="规范§2.1；有 ST.hpFlash/r.fl 且选中时画，宽 w24−1、高 h、y=主条顶+14，比例 min(1,flv/100)；默认行数据无 fl 字段，仅 api.setHpFlash 可注入；填充色仍为白色暂定，未接 FLASH 索引。",
   gap="默认无闪光值来源→不绘制；颜色仍暂定白（未接 0x104d38160 索引）；几何为 R30 修正值。"),
 "CAM-04": dict(status="PARTIAL",
   impl="public/app.js:763-784",
   evidence="规范 CAM-04；R39 已实现 camImmediateSet：x 夹 [0,0.5h+W]、y 夹 [−0.5h,H]，|dx|>3 或 |dy|>3 压旧位置入容量 10 历史。高度项取每格 elevLevel，上界按地图宽/高。",
   gap="夹取高度来源 0x10420e0 返回值未完全证；[0x5b40]/[0x5b44] 上界语义未定；10 条历史只记录未被消费。"),
 "CAM-05": dict(status="PARTIAL",
   impl="public/app.js:785-806",
   evidence="规范 CAM-05；R39 已实现 camTimedBegin/camTimedAdvance：目标夹 [0,mapDim−0.05]，记录 sx/sy/tx/ty/dx/dy/d0/prog/T，按 p=min(prog,d0−prog) 推进，T>0 用 p/T，T≤0 用 (3p/d0+0.5)d0。",
   gap="mapDim 语义未定（暂按地图宽/高）；调用节奏（每真实数据帧一次）未证。"),
 "CAM-06": dict(status="ALIGNED",
   impl="public/app.js:757-761;public/app.js:773-829;public/app.js:963-979;public/app.js:3284;public/app.js:4333-4336",
   evidence="规范 CAM-06；R39 默认改引擎状态机：camTimedAdvance 用对称进度 p=min(prog,d0−prog)，T>0 增量 (p/T)dt、T≤0 增量 (3(p/d0)+0.5)d0 dt，位置=起点+(prog/d0)×位移；applyFrameCamera 用状态机位置；旧线性插值仅 ?camlegacy=1。",
   gap="0xf561a0 触发节奏未证（每真实数据帧一次）；瞬停/跳帧/手动时直接吸附轨道行。",
   note="ST.camSmooth 默认 true（4335）"),
 "CAM-07": dict(status="PARTIAL",
   impl="public/app.js:808-829",
   evidence="规范 CAM-07；R39 已实现 camFollowTarget 三档：两轴 |trunc|≤2 不动、任一 >14 立即到位、否则 camTimedBegin(T=−1)；过渡进行中不重开。camSmoothArrive 仅播放中相邻真实帧调用。",
   gap="调用节奏（0xf561a0 调用方）未证；与 ViewLock 绑定未证；过渡中不重开为自定规则。"),
 "CAM-15": dict(status="ALIGNED",
   impl="public/app.js:749;public/app.js:830-833;public/app.js:918-921",
   evidence="规范 CAM-15；worldToScreen 减 CAM_Z_LIFT(48√1.5)×z×cam.s；R39 起全部精灵/血条/血条投影统一走 spriteScreen(r)，z=r.z×0.4082483（=24.000px/级 at s=1）；?camz=0 可关。",
   gap="—",
   note="实心地形顶点系数 0.8426971 未实现，见 CAM-17"),
 "CAM-17": dict(
   impl="public/app.js:749;public/app.js:763-771;public/app.js:830-833",
   evidence="规范 CAM-17；高度场 z=值×0.4082483 已用于精灵投影（spriteScreen 830-833，R39）；实心地形顶点 z=角点掩码×0.8426971 仍无实现（grep 无该常量）。",
   gap="实心地形顶点 z 系数 0.8426971 未实现；高度单位按 elevation-level 假设未证。"),
 "CTL-12": dict(status="PARTIAL",
   impl="public/app.js:3046-3081;public/app.js:3094-3103;public/index.html:31-32;public/app.css:27-32",
   evidence="规范 CTL-12；R39-agebar 已整段替换：默认删像素拟合窗口，标签 idx=min(cur+(p>0?1:0),3)，p=研究进度 MakeTechAction(researchProgress)/130·160·190，clamp[0,1] 写 AgeBar；盾取当前时代 Normal。",
   gap="+0x294/+0x298 非直读（进度为研究进度÷升级时长还原）；AgeUp 四态按钮、PopulationFlash(+0x288) 未实现；盾仅 Normal。",
   note="?agefit=1 已失效（旧拟合代码已删）"),
 "CTL-10": dict(
   impl="public/app.js:3077-3092;public/app.js:3058-3081",
   evidence="规范 CTL-10；资源四值与人口/上限仍来自 hud-players 派生（非 MIR 消息）；R39 起 AgeBar/时代文字已由升级研究进度驱动，但 Workers/IdleWorkers 仍未显示。",
   gap="数值来源仍为派生值非 MIR；Workers/Idle 未显示；人口上限语义未证。"),
 "HUD-F-02-06": dict(
   impl="public/app.js:3015;public/app.js:3058-3081;public/app.js:3094-3103;public/index.html:31-33;public/app.css:26-32",
   evidence="规范§1.2；R39 已加 AgeBar(625,15.5,189×26,AgeBar 拉伸) 与 AgeUp 盾槽(564.75,0.5,70.5×61,当前时代 Normal)；AgeTextLabel 22px 白但 text-shadow:none；bar top 15.5 vs 规范 14.5。",
   gap="AgeTextLabel 无 0.05 黑描边；AgeBar top 15.5 vs 14.5；无 AgeUp 按钮四态。"),
 "HUD-F-02-07": dict(status="UNPROVEN",
   impl="public/index.html:31-32;public/app.css:27-32;public/app.js:3094-3103",
   evidence="规范§1.2 本级标未解（hud_style 材质名拼接点、AgeBar 像素换算）；R39 已呈现当前时代盾 Normal 图与 AgeBar 进度条，但只 afri/asia 两套、仅 Normal 态。",
   gap="规范未解：hud_style 皮肤前缀与三态材质；实现仅 Normal 静态图。"),
 "HUD-F-10-02": dict(status="PARTIAL",
   impl="public/app.js:3058-3081;public/app.js:3094-3103",
   evidence="规范§1.10；R39：AgeBar 进度=clamp(研究进度/升级时长,0,1)，盾按当前时代 RT_AGE_FILE 取 Normal 图（afri/asia）；未做 0x10362cce8 的 state 1/2/3/5 三态选择。",
   gap="盾三态/StateGroup 未实现；+0x294/+0x298 非直读（研究进度还原）；`hud_style` 14 套未接。"),
 "HUD-F-03-03": dict(status="UNPROVEN",
   impl="public/index.html:39;public/app.css:175;public/app.js:2595-2603;public/app.js:3027",
   evidence="规范§1.3；native 预设隐藏 .clock-sub、clock-interp 恒 hidden；R39：CLOCKFIT 仅 ?clockfit=1 才追加速度后缀，默认只显示 HH:MM:SS（2597 首句返回 ''）。",
   gap="规范未解：计时文本是否带速度后缀、更新节拍。默认已不追加无依据后缀。"),
 "HUD-F-08-07": dict(
   impl="public/app.js:2512-2520;public/app.js:2545;public/app.js:2565-2569",
   evidence="规范§1.8；RT_PITCH=16.5（2×linespacer+linesize=33 设计px→16.5）；默认行 top=RT.rowTop0(58)+16.5i，基线=58+8.25+i×16.5；列中心 [280,357,434,511,588] 不变。",
   gap="—"),
 "HUD-F-08-11": dict(status="PARTIAL",
   impl="public/app.js:2512-2520;public/app.js:2565-2569",
   evidence="规范§1.8；R39-hud-conflicts 已把默认组改 RT_JSON：rowTop0=58、baseline0=58+8.25=66.25、nameX=76.5、numX=24 均由 JSON 派生；旧拟合值只在 ?rtfit=1 对照。",
   gap="基线=行框顶+半行高、名字列 +60、表头 +11 仍是统一声明规则而非引擎度量（规范标未解）。"),
 "HUD-F-08-09": dict(
   impl="public/app.css:192-194;public/app.js:2565-2569",
   evidence="规范§1.8；默认 DOM 三槽 age 16.5 / civ 31.5 / num 46.5（各 15×15），缺第 4 心形状态图标；nameX=16.5+60=76.5 → 名起点 x=334.5，与规范 334.5 一致。",
   gap="缺第 4 心形状态图标；名字内边距与表头偏移规范未解（实现取统一规则）。"),
 "MEN-06": dict(status="ALIGNED",
   impl="public/app.js:3458-3461;public/app.js:4602;public/app.js:4794-4797",
   evidence="规范 p1-menus SPEC §3；R39：MM_ENABLED 默认 true（仅 ?mainmenu=0 为关，4602），Esc 开菜单(3458)、F10 开关(3461)、图标绑定(4797) 默认生效；boot 不展开面板。",
   gap="—",
   note="Esc 开/关两义并存；面板几何与可见性谓词归 MEN-07/08"),
}

def remap_one(m):
    f, a, b = m.group(1), int(m.group(2)), m.group(3)
    mp = MAPS[f]
    def mm(x):
        return mp.get(str(x))
    ma = mm(a); mb = mm(int(b)) if b else ma
    if ma and mb and (int(b) if b else True) and mb >= ma:
        return f"{f}:{ma}" if not b else f"{f}:{ma}-{mb}"
    # 端点落在改动段：取区间及邻近 ±3 行内可映射行
    cand = [mp[str(x)] for x in range(max(1, a - 3), (int(b) if b else a) + 4) if str(x) in mp]
    if cand:
        lo, hi = min(cand), max(cand)
        return f"{f}:{lo}" if lo == hi else f"{f}:{lo}-{hi}"
    WARN.append((m.group(0), "unmapped"))
    return m.group(0)

def remap(s):
    return REF.sub(remap_one, s or "")

def main():
    for fn in TR:
        src = open(os.path.join(R39, fn), encoding="utf-8").read().split("\n")
        out = []
        for i, line in enumerate(src):
            if i == 0 or not line.strip():
                out.append(line); continue
            c = line.split("\t")
            rid = c[0]
            for k in (3, 4, 5, 6):
                c[k] = remap(c[k])
            if rid in OVR:
                c[3] = OVR[rid]
            e = E.get(rid, {})
            for j, k in [(3, "impl"), (4, "evidence"), (5, "gap"), (6, "note")]:
                if k in e: c[j] = e[k]
            if "status" in e: c[2] = e["status"]
            for j, k in [(3, "impl_ref"), (4, "evidence"), (5, "gap")]:
                lim = {3: 400, 4: 260, 5: 160}[j]
                if len(c[j]) > lim: print(f"[len] {rid} {k} {len(c[j])}")
            out.append("\t".join(c))
        dst = os.path.join(AUDIT, "tracks", fn)
        open(dst, "w", encoding="utf-8").write("\n".join(out))
        print("wrote", os.path.basename(dst), len(out) - 1)
    print("warnings:", len(WARN))
    for w in sorted(set(WARN)): print(" W", w)

if __name__ == "__main__":
    main()
