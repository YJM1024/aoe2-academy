#!/usr/bin/env python3
"""patch_r41.py — 在 06:21 行号重基（基于 dc5121da）台账上完成：
1) dc5121da -> 当前正式默认（d5f8f71f，07:02 晋升 R41 合并候选）的第二段行号映射；
2) R40 四方向（sprites-default / ctl-interaction / audio-volume / hud-counters）与 R41 晋升内容的逐条改判；
3) 汇总计数。只写本目录 tracks/*.tsv 与 results/ledger-summary.json。幂等：每次都从 tracks/r40-base/ 的快照重算。
"""
import json, os, re, sys

AUDIT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
GUI = os.path.normpath(os.path.join(AUDIT, "..", "..", ".."))
CUR = os.path.join(GUI, "public")
DC = os.path.join(GUI, "work", "r41", "merge", "backup")
BASE = os.path.join(AUDIT, "tracks", "r40-base")
TRACKS = ["camera-state-controls-engine.tsv", "hud-menus-overlays.tsv", "world-color-fog-terrain-sprites-fx.tsv", "audio.tsv"]
PAIRS = {"public/app.js": "app.dc5121da.pre-r41.js", "public/index.html": "index.cb6193d9.pre-r41.html", "public/colorlight.js": "colorlight.705f9bad.pre-r41.js"}

def build(a, b):
    import difflib
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    mp = {}
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        for k in range(i2 - i1):
            mp[i1 + k + 1] = (j1 + k + 1, tag == "equal")
    return mp

MAPS = {}
for ref, oldn in PAIRS.items():
    a = open(os.path.join(DC, oldn), encoding="utf-8").read().split("\n")
    b = open(os.path.join(CUR, os.path.basename(ref)), encoding="utf-8").read().split("\n")
    MAPS[ref] = build(a, b)

def remap_line(ref, ln):
    mp = MAPS.get(ref)
    if not mp:
        return ln
    if ln in mp and mp[ln][1]:
        return mp[ln][0]
    # 落在改写块内：取前一个等值块的行偏移
    cand = [k for k in mp if k <= ln and mp[k][1]]
    if not cand:
        cand = [k for k in mp if k >= ln and mp[k][1]]
        if not cand:
            return ln
        k = min(cand)
        return max(1, mp[k][0] - (k - ln))
    k = max(cand)
    return mp[k][0] + (ln - k)

REF = re.compile(r"(public/(?:app\.js|index\.html|colorlight\.js)):(\d+)(?:\s*[-–~]\s*(\d+))?")
def remap_refs(s):
    def one(m):
        ref, a, b = m.group(1), int(m.group(2)), m.group(3)
        na = remap_line(ref, a)
        if not b:
            return f"{ref}:{na}"
        nb = remap_line(ref, int(b))
        if nb < na:
            nb = na
        return f"{ref}:{na}-{nb}"
    return REF.sub(one, s or "")

# ---------------- 改判表（所有行号均为当前 d5f8f71f 行号，已实读） ----------------
# 每项：(status, impl, evidence, gap, note)；缺省字段保留映射后的原值
E = {
 # ===== R40 sprites-default：精确精灵路径默认开 =====
 "SP-17": ("PARTIAL",
   "public/app.js:1203-1213;public/app.js:1304-1329;public/app.js:2192-2205;public/app.js:4596",
   "规范SP-17；R40：ST.r38Exact 默认 true（?r38=0 回退）。默认玩家层走 r38PlayerComposite/r39PlayerCrop：三点色带 r38TeamPixel + 蒙版权重 + alpha≥0.5 硬切、内置 8 队色表（R38_TEAM_INIT）；地形光照另经 COL-03 叠乘；tint、颜色校正、damage 三通道权重未并入该通道",
   "主通道仍缺 tint/颜色校正/damage 权重；旧近似式只留在 ?r38=0 回退",
   "R41 复核：?r38=0 的旧近似路径仍在但非默认"),
 "SP-19": ("PARTIAL",
   "public/app.js:1330-1361;public/app.js:2176;public/app.js:4596",
   "规范SP-19；R40：默认用全分辨率原始阴影层经 r38ShadowDraw：w=min(s,0.375)*2，乘数图 255*(1-w) 以 multiply 叠入；不是独立着色程序输出 (s,s,s,s)，meta alpha 奇偶丢弃未实现（无逐帧元数据表面，SP-29）",
   "缺独立阴影程序与 meta 奇偶丢弃；1/4 近似层只在 ?r38=0 回退",
   ""),
 "SP-31": ("PARTIAL",
   "public/app.js:1330-1361;public/app.js:2176;public/app.js:4596",
   "规范SP-31；R40：默认合成暗化按 w=min(s,0.375)*2、乘数=255*(1-w) 以 multiply 实现 lerp(场景,场景×黑,w)，g_ShadowStrength=1 恒等；按 meta alpha 奇偶决定是否施加未实现；颜色校正开关未门控该步",
   "缺 meta 奇偶；CC 对 g_ShadowStrength 的门控未实现",
   ""),
 "SP-21": ("PARTIAL",
   "public/app.js:1320;public/app.js:1219-1225;public/app.js:2192-2205",
   "规范SP-21；默认精确路径 r38PlayerComposite 对 alpha<128 置 0、其余置 255（硬切）；但 lite 派生页（ST.liteLayers 默认 false）与 ?r38=0 回退路径不走该合成，图集 RGBA 直接 drawImage",
   "真硬切只在精确整页路径；lite/回退路径无 0.5 阈值",
   ""),
 "SP-16": ("PARTIAL",
   "public/app.js:1201-1202",
   "规范SP-16；R40 起有内置队伍色构造表 R38_TEAM_INIT（8 组 RGB，键序 P1,P2,P3,P4,P8,P5,P6,P7）；无描边色一组，也不是 9 个 float 写入着色常量",
   "无描边色；只有队伍色一组 8 项 RGB",
   ""),
 "SP-36": ("PARTIAL",
   "public/app.js:1201-1202;public/app.js:1318-1323",
   "规范SP-36；R40 起默认用内置构造表 R38_TEAM_INIT 的 RGB（每像素按 cid 取），不再走 JSON派生色；仍无描边色、亮度 alpha 槽与整套常量写入，最终采用哪套表未解",
   "无描边色与亮度 alpha 槽；不写着色常量",
   ""),
 # ===== R40 ctl-interaction =====
 "HUD-F-08-10": ("PARTIAL",
   "public/index.html:108-109;public/app.css:115-118;public/app.js:144-172;public/audio-voice.js:135-139",
   "规范§1.8；R40：ButtonCollapse (1253,48)38x51 @(884.5,897)、ButtonExpand (1256,48)38x50 @(886,897) 按 widgetui-commandpanel 几何/材质 CollapseButton*/ExpandButton* 接入（#btn-collapse/#btn-expand，r30BindFaces 三态，ClickSound ?button_ui 经 widgetui 表）；Expand 默认 hidden；点击后的开合行为未做；CivEmblem 因显示依据不足已剔除",
   "CivEmblem 未实现（无依据剔除）；两按钮只换外观与点击音，无开合平移/显隐逻辑",
   ""),
 "CTL-07": ("ABSENT",
   "public/app.js:3060-3069;public/app.js:5079",
   "规范 CTL-07；R40 按 widgetui-commandpanel 更正 CTL_BUTTONS/ctlButtonGrid 为 15 格（5 列×3 行，80×80，步距 94，origin 45,90，Button{col}{row}；规范原写 5×4/21 格有误）；默认仍无绘制调用",
   "网格纯函数已更正但未接入，无绘制路径",
   "R40 证据更正：按钮 15 格；规范文字待修订"),
 "CTL-11": ("ABSENT",
   "public/app.js:2997-3009;public/app.js:3018",
   "规范 CTL-11；R40 更正纯函数：常态 8、StartPopFlash now+1200ms、StopPopFlash 清到期并回收 8、周期未到期 200ms/到期后 500ms、闪烁位 (n&1)<<3 且无闪烁返回 8、LowPop (now%2000)<1000 置色；ctlResourceEvent/ctlResourceBlink 仍无默认调用",
   "状态机纯函数已更正但未接入渲染；LowPop 颜色对应材质未证",
   ""),
 "CTL-08": ("PARTIAL",
   "public/index.html:87-110;public/app.js:144-172;public/audio-voice.js:125-152",
   "规范 CTL-08；回放栏控件齐全（含新增 Collapse/Expand），点击音改由 widgetui 表决定（audio-ui-sounds.js，Audio 页 132 文件 284 处）；WatchPlayer 无功能；速度倍率未证",
   "WatchPlayer 无功能；速度倍率未证",
   ""),
 # ===== R41 界面残留（07:02 晋升） =====
 "HUD-F-02-01": ("ALIGNED",
   "public/index.html:19-27;public/app.css:20-21",
   "规范§1.2；R41：资源面板 875×138@(0,0)、五图标 42×42 于 y=7.5（Population 已由 9→7.5）、x 7.5/107.5/207.5/307.5/406.5、材质名一致；四资源提示改用 resourcepanel.json Help 42011/42010/42012/42013 原文「木材储存量」等，人口保留原「人口」",
   "—",
   "R40 遗留两项均已落实"),
 "HUD-F-04-01": ("ALIGNED",
   "public/index.html:47-53;public/app.js:150-172;public/app.css:37",
   "规范§1.4；R41：底板与六键几何/材质同前，六键经 data-r41faces 接 widgetui StateMaterials 的 Normal/Hover/Pressed(=Active文件) 三态（Techtree IconsMenuTechtreeAztecs*，五键 Menu*）；Disabled 触发无引擎依据，不强行置态",
   "—（Disabled 触发归 HUD-F-09-06 未证）",
   "R41 晋升"),
 "HUD-F-04-02": ("ALIGNED",
   "public/index.html:47;public/index.html:49-53",
   "规范§1.4；R41：六键 title/aria-label 全部改为 menupanel 原版字符串：完整科技树 / 任务 / 聊天 / 外交 / 设置 / 菜单（原「目标（装饰）」等自拟文案删除）",
   "—",
   "R41 晋升"),
 "HUD-F-05-02": ("ALIGNED",
   "public/index.html:76-79;public/app.js:150-172",
   "规范§1.5；R41：四功能键几何/材质同前，并接 widgetui-mappanel StateMaterials 三态（Flare/PlayerStats/FilterEconomy；ButtonColor 复用 Economy 为 JSON 原文）；可命中（pointer-events:auto）；无点击行为",
   "—",
   "R41 晋升"),
 "HUD-F-05-03": ("ALIGNED",
   "public/index.html:76-79;public/app.js:150-172",
   "规范§1.5；当前默认四键以原素材渲染并带 Normal/Hover/Pressed 三态（R41）；ButtonColor 复用 Economy 为 JSON 原文，未解",
   "—",
   "R41 晋升"),
 "HUD-F-02-05": ("PARTIAL",
   "public/index.html:35;public/app.js:150-172;public/app.js:3018-3029",
   "规范§1.2；R41：Idle 按钮 35×35@(522.5,11) 接 IdleVillager{Normal,Hover,Active} 三态（data-r41faces），自拟 title「闲置村民（未绑定…）」已删（原版 Help/AccessibilityTextOverride 均空）；无 IdleWorkers 计数，Disabled 不强行置态，四态切换无运行时状态机",
   "缺 IdleWorkers 计数与 Disabled 触发（无依据）；三态只随指针",
   ""),
 "CTL-09": ("PARTIAL",
   "public/index.html:35;public/app.js:3018-3029;public/app.js:5009-5020",
   "规范 CTL-09；R41：Idle 静态图已有 Normal/Hover/Active 三态；资源数字+人口、时代文本、AgeBar 进度条亦在；仍无 IdleWorkers/Workers 数、PopulationFlash、AgeUp 四态",
   "Workers/IdleWorkers 数值与四态状态机缺",
   ""),
 # ===== R40 hud-counters =====
 "CTL-10": ("PARTIAL",
   "public/app.js:3030-3058;public/app.js:5079",
   "规范 CTL-10；R40 新增纯函数 ctlResourceEvent/ctlResourceBlink/ctlResourceBarDisplay(mir,st,now)（无 MIR 返回 null）、CTL_RESOURCE_LABELS 九标签、CTL_IDLE_FACES；默认渲染仍未接入，无 MIR 报文数据",
   "只有纯函数，未接到渲染；数值来源仍为派生值非 MIR",
   ""),
 "HUD-F-02-03": ("ABSENT",
   "未找到",
   "规范§1.2；R41 后资源面板仍只画主数值，无 Workers 小数字与 IdleWorkers；ctlResourceBarDisplay 可产出标签文本但无 MIR 数据且未接入渲染",
   "Workers 计数与 IdleWorkers 文本未绘制",
   ""),
 # ===== R41 颜色/地形（07:02 晋升） =====
 "COL-07": ("ALIGNED",
   "public/colorlight.js:138-148;public/colorlight.js:286-303;public/app.js:2287",
   "规范COL-07；R41：GPU 片元与 2D 回退两路均按引擎 mad_sat/mul_sat 逐步 clamp（饱和 0.99→对比 1.01→亮度 0.95→色调混合→截断），色调混合改 gPostTintColor 逐通道 (1-tf)(c-tc)+tc；默认参数取 Default 预设、γ=1 恒等；色调因子 0 时该步为恒等",
   "常量为 Default 表写死、无预设加载（归 COL-16）；CC 开关恒开（COL-17 未证）",
   "R41 晋升"),
 "COL-16": ("PARTIAL",
   "public/colorlight.js:74-104;public/app.js:2287-2290",
   "规范COL-16；R41 后默认仍只用 Default 的饱和.99/对比1.01/亮度.95/色调因子0/色调色(1,1,1) 写入代码常量，其余 40 字段与 19 套预设未加载",
   "仅 4 字段且写死；无预设加载",
   ""),
 "COL-28": ("PARTIAL",
   "public/colorlight.js:131-152;public/colorlight.js:286-303",
   "规范COL-28；R41 后五步逐步截断已一致，但网页最终仍写入浏览器 sRGB 2D 画布，不存在 UNORM 中间表面；未插第二段 sRGB 转换",
   "交换链格式未证(COL-U-01)；浏览器色彩空间未处理",
   ""),
 "TER-08": ("PARTIAL",
   "public/app.js:25-30;public/app.js:790-839;public/app.js:1956-1960;public/app.js:2026-2028",
   "规范TER-08；R41：默认（?terlayer=0 可关）按回放状态 layerType（initial + changes[].tiles[i][3]）与底色贴图合成 out=base*(1-mask.r)+layer*mask.r（CPU 一次合成，取遮罩红通道）；只登记本录像出现的 4 个图层 id（3/6/11/41）与各自 overlayMaskName（dirt.png，空回落 blend_mask_01.png）；未知 id 保持底色",
   "各向异性采样/双线性语义未做；其余地形 id 未登记",
   "R41 晋升"),
 "TER-15": ("PARTIAL",
   "public/app.js:1945-1956;public/app.js:2026-2028",
   "规范TER-15；R41：纹素/格=贴图 naturalWidth/10（2048→204.8，1024→102.4，本图 g_for 森林为 1024），与 UV=(fmod(格,10)+frac)/10 除纹理尺寸等价；无显式 fmod 格内相位、mip/各向异性未证",
   "无显式格内相位；mip/各向异性未证",
   "R41 晋升"),
 "TER-04": ("PARTIAL",
   "public/app.js:25-30;public/app.js:1926-2060",
   "规范TER-04；用 ST.terrainMap 取贴图名与 TPAL 色；R41 起对图层 id 3/6/11/41 使用 overlayMaskName 选遮罩（空回落 blend_mask_01.png），遮罩名已接入；绘制层级/类别、小地图三色仍未用",
   "仅用贴图名+遮罩名；绘制层级/类别与小地图三色未使用",
   ""),
 "TER-16": ("ABSENT",
   "public/app.js:26;public/app.js:790-839",
   "规范TER-16；R41 的图层掩码取自地形类型 overlayMaskName（dirt.png / 回落 blend_mask_01.png）常量表，g_OverlayForEdges 逐记录动态 1.0/0.0 未实现",
   "无逐记录开关",
   ""),
 "TER-06": ("PARTIAL",
   "public/app.js:25-30;public/app.js:790-839",
   "规范TER-06；R41 起贴图加载 nativeWidth/10 UV，并对 4 个图层 id 加载遮罩（dirt.png / blend_mask_01.png）；9 张固定混合纹理仍无混合实现，遮罩只用于图层叠加",
   "混合纹理（红通道 alpha）仍未用",
   ""),
 "COL-01": ("CONFLICT",
   "public/app.js:1853-2100;public/app.js:2350;public/colorlight.js:91",
   "规范COL-01；R41 后仍是逐格贴图→乘性光照层→精灵叠画→整幅 applyPost（COL-07 五步已按引擎次序逐步截断）；不存在场景/元数据/属性表面，缺阴影、场景色、距离雾/视野雾、晕影段；COLORPIPE 为 opt-in",
   "缺统一合成程序及阴影、场景、雾、晕影段",
   "R41 复核：结构冲突仍在"),
 "TER-01": ("CONFLICT",
   "public/app.js:1853-2100",
   "规范TER-01/02；R41 后默认仍是单段 2D 画布：逐格贴图→乘法光照层→精灵叠画；有图层叠加但无属性缓冲与合成段",
   "缺三段结构",
   "R41 复核"),
 # ===== R40 audio-volume：音量链路与点击音 =====
 "MUS-16": ("ALIGNED",
   "public/audio-volume.js:132-137;public/audio-volume.js:178;public/mainmenu/options/options.js:656",
   "规范MUS-16；R40：统一应用 VolumeState.applyOptions 依次读四选项 readSlider(÷100) 调四个 setVolume（fields/rtpc 写同一 0..100 值）；页面加载 installAudioVolume 调一次，选项页「确认」再调一次",
   "音效/人声/旁白仅记录参数无总线图；音乐内点曲线拒绝（MUS-20 边界）",
   ""),
 "MUS-18": ("ALIGNED",
   "public/audio-volume.js:29-32;public/audio-volume.js:70-100;public/mainmenu/options/options.js:48-54,66-69,633-641",
   "规范MUS-18；R40：OPTION_IDS 4/5/9/53、SLIDERS 四滑杆名；选项页四个音频滑杆经 window.AudioVolume 读写（localStorage 持久化代替原版 config.in），读、写回调均接通",
   "选项文件为浏览器 localStorage，不是原版 config.in",
   ""),
 "MUS-19": ("ALIGNED",
   "public/audio-volume.js:86-98;public/audio-music.js:175-198;public/mainmenu/options/options.js:633-641",
   "规范MUS-19；R40：滑杆写回调 onClick → setSlider(frac) → clamp[0,1] → writeSlider（×100 截断整数 → 夹 0..100 → 写选项）→ 立即 setVolume(ch, 0..1 浮点)；读回调 readSlider ÷100 夹[0,1]",
   "写回后选项值截断为整数，setVolume 收未截断浮点（与规范记录一致）",
   ""),
 "MUS-20": ("PARTIAL",
   "public/audio-volume.js:104-129;public/audio-game-music.js:340-366;public/audio-music.js:200-205",
   "规范MUS-20；R40：五个 setVolume 入参 0..1→clamp→×100 写 fields[ch] 与 rtpc[ch] 并调 setRtpc；只有 global、music 两路接到 Web Audio 增益图；music 曲线内点（Exp1）未证，灰度拒绝 applied:false；sound/voice/narrator 仅记录参数值",
   "五路参数均写入，但仅 2 路有实际增益节点；音乐内点曲线拒绝",
   ""),
 "MUS-17": ("PARTIAL",
   "public/audio-game-music.js:101-166,340-366;public/audio-music.js:119-166",
   "规范MUS-17；global 线性曲线可算；music 只取 0/100 端点，内点拒绝（rtpc-curve-interior-unsupported，graphRtpc 不污染）；music 6 条曲线只实现 music_volume，5 条 Sc_ 未实现；R40 起 setRtpc 接受全部五通道并写 this.rtpc",
   "音乐内点拒绝；音效/旁白曲线未实现",
   ""),
 "SFX-03": ("ALIGNED",
   "public/audio-voice.js:45-50,125-152,192-211;public/audio-ui-sounds.js:1-4;public/mainmenu/options/options.js:610-616",
   "规范SFX-03；R40：ClickSound 不再角色硬编码，改为读随游戏生成的 window.AUDIO_UI_SOUNDS（widgetui 132 文件、284 处 ClickSound：?button_ui 117 / ?button_tab 73 / ?button_gfx 65 / ?button_select 22 / no sound 7）；字段值 ↔ DOM 控件经 WIDGET_CONTROLS 绑定；选项画布页签/底部键经 playWidget 播放；缺省 ?button_select、no sound/空静音",
   "原型独有控件为角色映射，值取自 widgetui 表；悬停音未加（数据 0 处）",
   ""),
 "VOI-05": ("PARTIAL",
   "public/audio-voice.js:17-21,45-50,192-211,360-401",
   "规范VOI-05；ClickSound 缺省 ?button_select（字段缺失时取基类缺省）、MOUSEOVER_DEFAULT 常量在；悬停逻辑未实现（数据层 0 处 MouseoverSound，button_mouseover 事件 0 动作）；R40 起按 widgetui 表取实际字段",
   "MouseoverSound 仅常量，无悬停触发（与数据一致）",
   ""),
 "VOI-07": ("ALIGNED",
   "public/audio-voice.js:125-152;public/audio-ui-sounds.js:1-4;public/mainmenu/options/options.js:610-616",
   "规范VOI-07；R40：实际数据 5 种 ClickSound 全部覆盖（?button_gfx 65 处已可解析，预取列表含 ?button_gfx）；MouseoverSound 132 文件 0 处；值来自 widgetui 定义，无自拟角色规则",
   "控件绑定表为 DOM↔原版控件的角色对应（原型独有控件标注 roleMapped）",
   ""),
 "VOI-06": ("ALIGNED",
   "public/audio-voice.js:45-50;public/audio-voice.js:366-374",
   "规范VOI-06；normalizeClickSound：'' 或 'no sound' → {key:null,silent:true}；installVoiceUI 遇 silent 直接 return；data-click-sound 走同一解析",
   "—",
   ""),
 "VOI-04": ("PARTIAL",
   "public/audio/voice-manifest.json;public/audio-voice.js:74-102;public/audio-ui-sounds.js:1-4",
   "规范VOI-04；清单 53 键 46 条 decoded、3 条 multi_source_unresolved（本应可播却缺候选）、3 条 other_bank、1 条 no_action；R40 起点击音全走 widgetui 表（同上）",
   "3 条 multi_source_unresolved 未解；46≠52",
   ""),
 "SFX-15": ("PARTIAL",
   "public/audio-voice.js:360-401;public/mainmenu/options/options.js:610-616;public/index.html:185-190",
   "规范SFX-15；界面按钮与选项页签/底部键点击音默认接通（widgetui ClickSound）；audio-sfx-events.js 接入升时代/科技完成/他方通知/进贡四类提示音（默认开，仅前向）；选中音/城镇钟/胜负/聊天未实现",
   "仅界面点击与四类事件提示；其余依赖操作的声音未实现",
   ""),
 "SFX-02": ("ALIGNED",
   "public/audio/voice-manifest.json;public/audio-voice.js:74-102;public/audio-voice.js:192-211",
   "规范SFX-02；voice-manifest 53 条 sound_list 用途表；R40 起默认点击音仍经 resolveSoundKey 查该表（key 来自 widgetui 的 ?键名）",
   "3 键 other_bank、3 键 multi_source_unresolved、1 键 no_action（见 VOI-04）",
   ""),
 "SFX-04": ("PARTIAL",
   "public/audio/voice-manifest.json;public/audio/voice/*.wav",
   "规范SFX-04；清单 53 条，46 条 decoded；3 条 multi_source_unresolved、3 条 other_bank、1 条 no_action；R40 起新增 ?button_gfx 可播（widgetui 65 处可播放）",
   "7/53 非可播；multi_source_unresolved 3 条仍为未解",
   ""),
}

def main():
    os.makedirs(BASE, exist_ok=True)
    # 首次运行先把 06:21 版快照到 tracks/r40-base（若不存在）
    for fn in TRACKS:
        src = os.path.join(AUDIT, "tracks", fn)
        dst = os.path.join(BASE, fn)
        if not os.path.exists(dst) and os.path.exists(src):
            with open(src, "rb") as f, open(dst, "wb") as g:
                g.write(f.read())
    counts = {}
    total = 0
    for fn in TRACKS:
        src = open(os.path.join(BASE, fn), encoding="utf-8").read().split("\n")
        out = [src[0]]
        for line in src[1:]:
            if not line.strip():
                continue
            c = line.split("\t")
            rid = c[0]
            for k in (3, 4, 5):
                c[k] = remap_refs(c[k])
            if rid in E:
                e = E[rid]
                c[2] = e[0]
                c[3] = e[1]
                c[4] = e[2]
                c[5] = e[3] if len(e) > 3 else ""
                c[6] = e[4] if len(e) > 4 else ""
            out.append("\t".join(c))
            counts[c[2]] = counts.get(c[2], 0) + 1
            total += 1
        open(os.path.join(AUDIT, "tracks", fn), "w", encoding="utf-8").write("\n".join(out) + "\n")
    with open(os.path.join(AUDIT, "results", "ledger-summary.json"), "w", encoding="utf-8") as f:
        json.dump({"baseline": "public/app.js d5f8f71f (R41 promoted 07:02)", "total": total, "counts": counts, "regraded": sorted(E)}, f, ensure_ascii=False, indent=1)
    print("total", total, counts)
    print("regraded", len(E))

if __name__ == "__main__":
    main()
