#!/usr/bin/env python3
"""rebase.py — R38 台账（被测 b4812c6d）→ R39 基线（被测 b666a33d）的行号重定位与状态改判。
只改 work/r39/audit-rebase/tracks/*.tsv；public/ 只读。可重复执行（幂等性以 R38 原件为输入）。
"""
import csv, json, os, re, sys
AUDIT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
R38 = os.path.normpath(os.path.join(AUDIT, "..", "..", "r38", "logic-audit", "tracks"))
LINES = json.load(open(os.path.join(AUDIT, "results", "app-line-map.json")))
TR = ["camera-state-controls-engine.tsv", "hud-menus-overlays.tsv", "world-color-fog-terrain-sprites-fx.tsv", "audio.tsv"]
REF = re.compile(r"public/app\.js:(\d+)(?:\s*[-–]\s*(\d+))?")

# 落在改动段内、无法端点映射的行：人工指定新行段（依据 work/r39/audit-rebase/diff/app-*.diff 与 public/app.js 实读）
OVR = {
 "CTL-03": "public/app.js:2501-2503;public/app.js:2515-2518;public/app.js:2531-2540",
 "HUD-F-08-07": "public/app.js:2258-2264;public/app.js:2288;public/app.js:2308;public/app.js:2239-2246",
 "HUD-F-08-11": "public/app.js:2257-2264;public/app.js:2288;public/app.js:2308",
 "COL-03": "public/app.js:772-773;public/app.js:1845-1846;public/colorlight.js:332-365",
 "SP-09": "public/app.js:1811-1849",
 "SP-19": "public/app.js:1830-1842;public/app.js:1061-1085",
 "SP-31": "public/app.js:1830-1842;public/app.js:1061-1085",
 "SP-23": "public/app.js:1774-1849",
 "FX-13": "public/app.js:613-622",
 "FX-17": "public/app.js:623-668",
}

# 状态与文字改判（R39）
E = {
 "CTL-03": dict(status="PARTIAL",
   impl="public/app.js:2501-2503;public/app.js:2515-2518;public/app.js:2531-2540",
   evidence="规范CTL-03。R38-CCTL2 默认开：所属名=玩家名+(文明) 取玩家色（UIColors Text）右对齐画于 2533-2534；敌对关系画「敌对」（2537-2539）；存在性由 +0xd8 类推得，非直接读字段",
   gap="盟友/自身姿态文案未证（留空）；字体与描边大小为拟合；外交姿态取自 hpR30Relation 而未直接取 +0xd8"),
 "HUD-F-07-01": dict(status="PARTIAL",
   impl="public/index.html:66;public/app.js:166-175;public/app.js:2361-2374;public/app.js:2774",
   evidence="规范§1.7；R38-PLAYERLIST 默认开（SCORELIST）：#score-panel 取消 hidden，drawSclPanel 用原版 BlackPanel 九宫格片；FontsHolder(Font3/48) 仍未接入，行文字为拟合 bucket",
   gap="底板实测 356×213@(1564,683) 拟合，非 JSON BottomRight 200×200；FontsHolder 字体未接入"),
 "HUD-F-07-02": dict(status="PARTIAL",
   impl="public/app.js:166-175;public/app.js:2375-2402",
   evidence="规范§1.7；R38-PLAYERLIST 默认开：drawScoreList 画分数榜行；但字号用 SB 拟合 bucket（名 26/数 22/名次 20），非 Font3/48→24px，也无 s9 行步进",
   gap="字体仍为拟合 bucket，非 Font3/48 24px；行步进非 s9 公式"),
 "HUD-F-07-03": dict(status="ABSENT",
   impl="未找到（public/app.js:2325 SB 仅有 top/pitch 常量；public/app.js:2375-2402 drawScoreList）",
   evidence="规范§1.7；drawScoreList 用 SB.top=694、SB.pitch=24 固定值，无行高/行间距公式与可用高计算",
   gap="公式未实现；仅固定 pitch"),
 "HUD-F-07-04": dict(status="PARTIAL",
   impl="public/app.js:174;public/app.js:2325;public/app.js:2369-2374",
   evidence="规范§1.7；默认 drawScoreList 已绘制底板与行带，但 SCL_PANEL=(1564,683,356,213) 与 SB.top=694/SB.pitch=24 均为实拍拟合，非 354×188 与 s9=24 公式",
   gap="底板与行带仍为实拍测量值，非规范值"),
 "HUD-F-07-05": dict(status="ABSENT",
   impl="未找到（public/app.js:2342-2353 scoreboardRows 无此过滤）",
   evidence="规范§1.7；scoreboardRows 仅 filter p.k>=1，不判 ≥玩家总数；右对齐为 SB.right=1857 固定值，无「文字宽+8 设计 px」",
   gap="跳过规则、右对齐偏移与记录结构未实现"),
 "HUD-F-07-06": dict(status="PARTIAL",
   impl="public/app.js:2325-2330;public/app.js:2375-2402",
   evidence="规范§1.7；默认 drawScoreList 依次画 名次色块（原版 player_<colour>.png）→名→分数→文明徽→时代徽；无年龄图标首位、无状态图标、无 Icon 替换与机制位映射",
   gap="行内顺序与规范不符；状态图标与玩家数上限函数未实现"),
 "HUD-F-07-07": dict(status="ABSENT", impl="未找到（public/app.js:2375-2402 无进度条）",
   evidence="规范§1.7；drawScoreList/drawScoreboard 无任何进度条绘制代码", gap="进度条公式未实现（规范半解）"),
 "HUD-F-07-08": dict(status="ALIGNED",
   impl="public/app.js:166-168;public/app.js:2375-2402;public/app.js:2774",
   evidence="规范§1.7；默认 SCORELIST 开、OLDSB 关：drawScoreList 默认绘制玩家色块+玩家色名字与分数/上限+文明盾+时代盾；?oldsb=1 仅 A/B",
   gap="规范列出的未解项仍在（s9 赋值、状态图标等）；不改此条判定"),
 "HUD-F-08-07": dict(status="ALIGNED",
   impl="public/app.js:2258-2264;public/app.js:2288;public/app.js:2308",
   evidence="规范§1.8；R38-HUD-RECORD：RT_PITCH=16.5（2×linespacer+linesize=33 设计 px→16.5），默认与 RTFIT 两组均用它，行 top=58+16.5i，基线=70+16.5i",
   gap="rowTop0=58/baseline0=70/nameX/numX 仍为实拍拟合（另见 HUD-F-08-11）"),
 "HUD-F-08-11": dict(status="PARTIAL",
   impl="public/app.js:2257-2264;public/app.js:2288;public/app.js:2308",
   evidence="规范§1.8；行距已按 16.5 公式改默认；但 rowTop0=58、baseline0=70、nameX=78.5、numX=23.5 仍为拟合常量，RTFIT 组同样保留",
   gap="除行距外的默认常量仍为拟合，应按 JSON 列宽+已知列中心重算"),
 "MEN-06": dict(status="CONFLICT",
   impl="public/app.js:4294;public/app.js:4485;public/app.js:3158-3161;public/app.js:4424",
   evidence="规范 p1-menus SPEC §3 MEN-06；当前 public 默认仍仅 ?mainmenu=1 才为真，mmBind 首个判断 return；Esc/F10 分支被门控。候选 work/r39/menus-default 已改为 homology 默认开但未并入 public",
   gap="默认关闭原版功能；修复候选已备（?mainmenu=0 可回退），待下一轮晋升"),
 "COL-09": dict(status="ALIGNED",
   impl="public/app.js:1875-1888;public/app.js:2034-2036;public/colorlight.js:468",
   evidence="R39 证据纠偏（work/r39/color-scope）：合成程序先采 t2 场景色再于 566-576 做五步；世界绘制期间 RT=Scene RGB，精灵像素确实经过后处理；界面（血条/DOM HUD）在其后绘制不受影响，作用范围一致",
   gap="原冲突撤销；结构差距（非独立合成程序）归 COL-01/TER-01，不在本条"),
 "COL-21": dict(status="ALIGNED",
   impl="public/app.js:1875-1888;public/app.js:2034-2036;public/colorlight.js:468",
   evidence="R39 证据纠偏（work/r39/color-scope）：五步常量只被合成读取，作用对象是合成后的整帧（含场景/精灵）；界面不经过后处理一项符合；当前默认作用范围对",
   gap="原冲突撤销；统一合成结构缺失归 COL-01"),
 "COL-01": dict(gap="缺统一合成程序及阴影、场景、雾、晕影段；COLORPIPE 为 opt-in；COL-09/21 使条例范围冲突已撤销，本条结构冲突仍在"),
 "FOG-04": dict(
   evidence="规范 FOG-04；R30_FOG 有分类与表访问路径，仅 ?fog=engine 启用；R33/R34 纠偏：该表是水体类型记录（water_def.json），非颜色表，字节 0/3 是 reflectivity/height_mult",
   gap="默认关；条目按规范修订前的口径保留，待规范改文"),
 "FOG-05": dict(
   evidence="规范 FOG-05 标为未解；R33/R34 纠偏：不存在「状态→颜色」调色表，取到的是水体类型记录；雾色来自合成着色器常量 g_FogTintColor 与噪声",
   gap="规范未解；原问题前提被纠偏推翻，待规范修订"),
 "TER-11": dict(
   evidence="规范 TER-11；R30_FOG 含可见度重分布曲线，仅 ?fog=engine 启用（默认无属性缓冲，光照用自定义 lightmap）；曲线输入 R=反射率字节 0、G=可见码字节 1",
   gap="默认关；未与光照接口衔接"),
 "SP-17": dict(
   evidence="规范 SP-17；默认玩家层仍为近似式 RGB=队色×亮度/128、alpha=蒙版/255；R38 在 ?r38=1 提供三点色带+蒙版权重的精确通行实现（默认关，性能 13fps 不达门）",
   gap="默认仍为规范明令不得进正式版的近似式；精确路径仅试验开关，待 sprites-opt 优化后改默认"),
 "SP-19": dict(
   evidence="规范 SP-19；默认仍为 1/4 分辨率离线阴影层（黑 RGBA alpha=shadow/255 画在主图前）；?r38=1 有全分辨率阴影源与像素级暗化，但 meta 奇偶仍无法求值，且默认关",
   gap="默认近似层不变；精确路径仅开关且缺 meta 奇偶"),
 "SP-31": dict(
   evidence="规范 SP-31；默认仍无合成阶段暗化、无奇偶；?r38=1 的 r38ShadowDraw 给出 multiply 暗化公式（w=clamp(s,0,0.375)×2），但仅开关且 meta 奇偶未接",
   gap="默认近似层不变；精确暗化仅试验开关"),
 "SP-16": dict(note="R38 增加 ?r38=1 精确队伍色带路径（r38TeamPixel），默认关"),
 "SP-36": dict(note="R38 增加 ?r38=1 精确队伍色带路径（r38TeamPixel，内置构造表 R38_TEAM_INIT），默认关"),
 "FX-17": dict(status="PARTIAL",
   evidence="规范 FX-17；r38-fx 按指令更正：fxTrajElapsedSec/Progress/StartFade/FrameIndex/Life 等纯函数（623-668）给出秒制与淡入/取帧规则；未接入绘制路径",
   gap="纯函数未接入绘制路径（默认行为无粒子轨迹步）"),
 "FX-13": dict(status="PARTIAL",
   evidence="规范 FX-13；fxParticleDrawGate 纯函数（618-622）未被绘制路径调用", gap="纯函数未接入绘制路径"),
 "SFX-15": dict(status="PARTIAL",
   evidence="界面按钮点击音已默认接通；R38 接入 audio-sfx-events.js（index.html:181）：升时代/科技完成/他方通知/进贡提示音默认开（?notifsfx=0 可关），限前向播放推进",
   gap="仅界面点击与四类事件提示；选中音/城镇钟/胜负/聊天等未实现"),
 "VOI-09": dict(status="PARTIAL", impl="public/audio-sfx-events.js:37-90;public/index.html:181",
   evidence="R38-SFX-EVENTS：默认接入事件 100（科技/升时代/通知）与事件 7（进贡）两类分流，其余 1..169 事件未接；分发基于 ST.logs 增量而非引擎事件表",
   gap="仅两类事件；43 处发声未接全；进贡收发角色语义未证"),
 "VOI-10": dict(status="PARTIAL", impl="public/audio-sfx-events.js:37-61",
   evidence="audio-sfx-events.js isAgeTech(101..103) 按引擎谓词在 ?age_up 与 ?tech_researched 间选键（ch7），默认开；非本地玩家走 ?notification(ch9)",
   gap="仅前向播放且事件来自日志增量；其余科技类提示未接；数值标识语义待证"),
 "VOI-13": dict(status="PARTIAL", impl="public/audio-sfx-events.js:48-61;public/index.html:181",
   evidence="默认已触发：升时代/科技完成（本地）、他方科技通知、进贡；聊天/骂阵/转化/训练完成/奇观/间谍/世界结束/警钟未实现",
   gap="CA 所列十余分支仅 3-4 支有实现；触发仅前向播放"),
}

def remap_ref(ref, rid):
    if rid in OVR:
        return OVR[rid]
    def one(m):
        a = int(m.group(1)); b = int(m.group(2) or a)
        ma, mb = LINES.get(str(a)), LINES.get(str(b))
        if ma and mb and mb >= ma:
            return f"public/app.js:{ma}" if not m.group(2) else f"public/app.js:{ma}-{mb}"
        # 端点落在改动段内：取区间内最近的可映射行
        fwd = [LINES[str(x)] for x in range(a, b + 1) if str(x) in LINES]
        if fwd:
            return f"public/app.js:{min(fwd)}-{max(fwd)}"
        return m.group(0)
    return REF.sub(one, ref)

def main():
    for fn in TR:
        src = open(os.path.join(R38, fn), encoding="utf-8").read().split("\n")
        out = []
        for i, line in enumerate(src):
            if i == 0 or not line.strip():
                out.append(line); continue
            c = line.split("\t")
            rid = c[0]
            c[3] = remap_ref(c[3], rid)
            if rid in OVR and c[3] != OVR[rid]: c[3] = OVR[rid]
            e = E.get(rid, {})
            if "impl" in e: c[3] = e["impl"]
            if "status" in e: c[2] = e["status"]
            if "evidence" in e: c[4] = e["evidence"]
            if "gap" in e: c[5] = e["gap"]
            if "note" in e: c[6] = e["note"]
            out.append("\t".join(c))
        dst = os.path.join(AUDIT, "tracks", fn)
        open(dst, "w", encoding="utf-8").write("\n".join(out))
        print("wrote", dst, len(out) - 1, "lines")
if __name__ == "__main__":
    main()
