#!/usr/bin/env python3
"""patch_r44.py — 在 rebase_r44.py 重基后的 tracks 上施加 R42/R43 晋升后的人工核对改判（R44）。
只改状态/实现引用/依据/缺口/备注；幂等（先跑 rebase_r44.py 再跑本脚本）。"""
import json, os
AUDIT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
TRACKS = ["camera-state-controls-engine.tsv", "hud-menus-overlays.tsv", "world-color-fog-terrain-sprites-fx.tsv", "audio.tsv"]
E = {
 "COL-02": ("PARTIAL",
   "public/app.js:2092-2101;public/app.js:1033-1037;public/colorlight.js:14,71-72",
   "规范COL-02；R42：三项常量已从原版二进制取到（0x104614660 起 9 个 float：diffuse 1.25/1.10/1.00、ambient .30/.30/.35、base .05/.10/.15），colorlight.lightColour 与之一致且仅乘到地形画布；R42 compose 候选仍默认关闭；精灵另用系数",
   "三项常量已有原版依据；默认路径仍未进入统一合成（COL-01），精灵系数另记",
   "R44 核对：旧 gap「无常量依据」撤销"),
 "COL-22": ("PARTIAL",
   "public/colorpresets.json;public/app.js:70",
   "规范COL-22；R42：public/colorpresets.json 19 套、794 字段与安装目录 原版 colorcorrection.json 逐字段 0 差异、名称顺序一致；默认路径只取 Default 一份供 opt-in COLORPIPE 读取，无切换与选择规则",
   "数据原样在盘、无差异；默认路径无切换/选择（预设选择规则 COL-U-07 未证）",
   "R44 改判：ABSENT→PARTIAL（数据落地，行为未接）"),
 "SP-16": ("PARTIAL",
   "public/app.js:1222-1237;public/app.js:2097",
   "规范SP-16；R42：队伍色 8 项 RGB（R38_TEAM_INIT）+ 描边色 8 项 RGB（R42_OUTLINE_INIT，原版 G+0x210 表）均在候选；每像素由 JS 求值，无 9 项 float4（缺 Gaia 项白值之外的 .w 槽）写入着色常量的路径",
   "两表已内置、仍无整套 9×float4 上传；Gaia 默认回白",
   ""),
 "SP-17": ("PARTIAL",
   "public/app.js:1232-1248;public/app.js:1341-1366;public/app.js:2246-2259;public/app.js:4665",
   "规范SP-17；R42 默认开启（?r42alpha=0 回退）：队伍色 .w 的 a 槽由 1 改为 r42TeamAlpha(T)=0.299r+0.587g+0.114b（原版 setter 写 .w 整表上传）；默认仍走 r38PlayerComposite/r39PlayerCrop 三点色带+蒙版权重+ alpha<128 硬切；tint、颜色校正、damage 三通道权重仍未并入",
   "主通道仍缺 tint/颜色校正/damage 权重；旧近似式只留 ?r38=0",
   "R44 复核：R42 队伍色 alpha 已进默认，状态不变"),
 "SP-21": ("ALIGNED",
   "public/app.js:1357;public/app.js:1256-1262;public/app.js:2246-2259;public/app.js:4665",
   "规范SP-21；默认精确路径 r38PlayerComposite 对 alpha<128 置 0、其余置 255；R42 对全部 lite 主图页做全像素 alpha 扫描（assetpack-lite/pages 2905、decay-lite-tight 171、decay-lite 374，非 0/255 像素 0）→ lite 页直接 drawImage 与 ≥0.5 硬切逐像素等价；回退 ?r38=0 仍为旧直接绘制",
   "默认与 lite 路径均等价成立；回退 ?r38=0 不保证",
   "R44 改判：PARTIAL→ALIGNED（数据二值性被全量扫描证明）"),
 "SP-36": ("PARTIAL",
   "public/app.js:1222-1237;public/app.js:1355-1360",
   "规范SP-36；R42：R38_TEAM_INIT 8 项 RGB 于 0x102903750 表、R42_OUTLINE_INIT 8 项 RGB 于 G+0x210 表；队伍色 .w 由 setter 公式 0.299r+0.587g+0.114b 按项算出；最终采用内置表还是 spritecolors.json 未解，无整套常量上传与 Gaia 项",
   "两表数值已有；最终来源（内置 vs JSON）未解；无 GPU 常量写入",
   ""),
 "HUD-F-10-03": ("ALIGNED",
   "public/app.js:17-24;public/app.js:3278",
   "规范 HUD-F-10-03；R42 默认开（?ageera=0 回退）：AGE_ANTIQUITY 取 eras.json 407084-407087 四个古风名；ageNamesForCiv(civ) 按 R30_CIV_HUD_STYLE[civ] 的五套样式判定，与 civilizations.json era=antiquity 的 6 个文明逐一对应（CivPersian/CivGreek 2/CivMacedonian/CivThracian/CivPuru）；ageBarState 静止与升级两态同源；35/35 单元、18/18 帧与基线同",
   "逻辑依据齐全；原版年龄条对古风文明的显示无游戏内截图（第二步对照取证）；盾牌材质名 HUD-F-10-04 另记 UNPROVEN",
   "R44 改判：ABSENT→ALIGNED"),
 "TER-16": ("ABSENT",
   "public/app.js:41-60;public/app.js:807-856",
   "规范TER-16；R42 把 TER_LAYER_TYPES 由 4 条补为引擎全量 134 条（terrain-types.json），但只是登记面；g_OverlayForEdges 逐记录动态设 1.0/0.0 未实现（全部图层恒开，无属性缓冲字段）",
   "无逐记录开关；登记面已补齐不等于本条实现",
   "R44 复核：状态仍 ABSENT（terrain 线自评亦不建议记 CONSISTENT）"),
 "TER-18": ("PARTIAL",
   "public/app.js:41-60;public/app.js:807-856",
   "规范TER-18；R42：134 条地形表自带 pictName 与 overlayMaskName，遮罩名按表加载、55 条空名回退 blend_mask_01.png，18 张遮罩在盘；85 个贴图名中仅 10 张在 extracted（其余 75 若被引用 404→回退 base）",
   "登记/回退分支已落地；75 张贴图缺失、表为静态内嵌非动态查表",
   "R44 改判：ABSENT→PARTIAL"),
 "MUS-17": ("PARTIAL",
   "public/audio-game-music.js:105-170,340-366;public/audio-music.js:130-202",
   "规范MUS-17；global 线性曲线可算；R43 起 music 曲线 Exp1 内点按 float32 原式求值、db96_3ToDb 改用原版对数换算（负段 20log10(1+v)、正段 −20log10(1−v)，−1→−96.3），默认 100/100 增益不变；5 条 Sc_ 曲线未实现；未做运行期实测与听感签章",
   "音乐内点已可算；音效/人声/旁白曲线未实现；无运行期实测与签章",
   "R44 复核：R43 晋升后 gap「音乐内点拒绝」撤销"),
 "MUS-20": ("PARTIAL",
   "public/audio-volume.js:105-130;public/audio-game-music.js:345-371;public/audio-music.js:236-241",
   "规范MUS-20；五个 setVolume 入参 0..1→clamp→×100 写 fields[ch] 与 rtpc[ch] 并调 setRtpc；R43 起只有 global、music 两路接到 Web Audio 增益图（music 内点 Exp1 已可算），sound/voice/narrator 仅记录参数值",
   "仅 2 路有实际增益节点；sound/voice/narrator 无总线图",
   "R44 复核：旧 gap「音乐内点拒绝」撤销"),
 "MUS-16": ("ALIGNED",
   "public/audio-volume.js:133-138;public/audio-volume.js:179;public/mainmenu/options/options.js:656",
   "规范MUS-16；R40：统一应用 VolumeState.applyOptions 依次读四选项 readSlider(÷100) 调四个 setVolume（fields/rtpc 写同一 0..100 值）；页面加载 installAudioVolume 调一次，选项页「确认」再调一次",
   "音效/人声/旁白仅记录参数无总线图；音乐曲线内点已可算（R43）",
   "R44 复核：旧备注内点拒绝撤销"),
}
counts = {}; total = 0; changed = []
for fn in TRACKS:
    p = os.path.join(AUDIT, "tracks", fn)
    src = open(p, encoding="utf-8").read().split("\n")
    out = [src[0]]
    for line in src[1:]:
        if not line.strip(): continue
        c = line.split("\t")
        rid = c[0]
        if rid in E:
            e = E[rid]; before = c[2]
            c[2], c[3], c[4], c[5], c[6] = e[0], e[1], e[2], e[3], e[4]
            changed.append((rid, before, e[0]))
        out.append("\t".join(c)); counts[c[2]] = counts.get(c[2], 0) + 1; total += 1
    open(p, "w", encoding="utf-8").write("\n".join(out) + "\n")
json.dump({"baseline": "public/app.js 494cd0d5 (R42 merged 09:48–09:52) + audio 7f28509e (R43 11:33)",
           "total": total, "counts": counts, "regraded": sorted(E), "status_changes": changed},
          open(os.path.join(AUDIT, "results", "ledger-summary.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("total", total, counts); print("changed", len(E), changed)
