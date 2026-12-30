<!-- r54:nav:start -->
# P06 总览、界面数据面与解析器

> r54 金字塔篇文件 · **V05-C01** · 所属卷：[V05　界面与交互](README.md)
> 原文逐字保留、未改写：src 载荷块内为源文件原始字节；导航、来源指纹与篇尾链接由 `scripts/build_pyramid.py` 生成。

**来源指纹**

| 项 | 值 |
|---|---|
| 源文件 | `playback/game-ui/work/r53/console/SPEC-FULL.md` |
| 源文件 sha256 | `f32b2e4c427f540d4b0496b1af370d0c96f8296defab58f1ebf76730b531a5e4` |
| 源行区间 | L1441–L1502（62 行） |
| 原文字节 | 9,425 |
| 本篇原文 sha256 | `3d5976a5df611d43a7c654492324506633c701d6fb758ba6355987b085293553` |

**定位**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V04-C05](../v04-world-draw/05-review-legacy-items.md) · 下一篇：[V05-C02](02-layout-state.md)

**本篇小目录**（按源文标题行；行号为源文件行号，正文见下方 src 载荷块）

- L1441　P06 界面与交互
- L1449　原文
- L1457　0. 本线在整体流程中的位置
- L1477　1. 界面引擎的数据面与解析器（已证：数据 + 引擎）
- L1479　UI-01 界面定义文件总量｜已证（数据）
- L1483　UI-02 类型分布｜已证（数据）
- L1487　UI-03 解析器总表：34 个注册项｜已证（引擎）
- L1493　UI-04 控件类与虚表｜已证（引擎）
- L1498　UI-05 常用键（按控件类型）｜已证（数据）

<!-- r54:nav:end -->
<!-- r54:src:start -->
## P06 界面与交互

> 界面数据面与解析、布局数学、状态材质、文字与自绘控件、五个提交点、常驻界面（旧终版沿用）、菜单与叠加层、文字块边界；第三轮补写 UI-26…UI-30（三条 HUD 叠加线绑定、UiColors 差额、粒子系统改判、InterfaceData.pbin 空表、hud_style 皮肤拼接闭合）。

- 来源分册：`spec-ui/FULL-UI-SPEC.md`（原文标题：原版游戏逻辑规范 · 界面与交互分册（R52 静态全量提取））
- 来源指纹（sha256 前 16 位）：`8c877c04da95bbe5`　行数：405　字节：77380　源文件时间：2026-12-29 10:10
- 本部分正文为来源分册原文逐字汇编，仅标题层级下移；未改写、未扩写任何结论。

### 原文
> 轨道 `r52-spec-ui`（父 `lead`，树 `tree-6ea798a7a5b603dd`）· 日期 2026-12-29（CST）· 只读静态分析：读取本机 macOS 版《帝国时代 II：决定版》程序（arm64，image base `0x100000000`，以下地址均为绝对虚拟地址）与游戏自带 `widgetui` 资源。未启动游戏或 Capture Age、未修改交付代码、未删除文件、未提交 git。
> 本文件按「整体流程 → 各阶段 → 每条规则」组织，与 `r52-spec-flow/PIPELINE.md`、`r52-spec-state/SPEC.md`、`r52-spec-fx/SPEC-WORLD-PASS.md` 同一体例。
> 证据等级：**已证（引擎）**＝本机 arm64 指令直接证实；**已证（数据）**＝游戏自带 `widgetui/*.json`、材质表、字符串表等资源统计；**已证（旧 EXE）**＝前轮对 Windows 版程序的静态结论，本机未逐函数复证，仅作对照；**待证**＝线索存在但未闭合。
> 与旧分册的关系：旧《对局中常驻界面》《外围菜单/统计/选项》《状态标记与叠加层》终版（`work/p1-spec/p1-hud/SPEC-FINAL.md`、`p1-menus/SPEC-FINAL.md`、`p1-overlays/SPEC-FINAL.md`）中仍成立的规则在本册按原编号收录；凡本册新证内容与旧终版不一致，以本册为准并在 §11 列出更正。

---

### 0. 本线在整体流程中的位置

原版一帧的界面渲染不是一个「图层列表」，而是**同一条 GPU 管线里插入的五处提交**，由 `r52-spec-flow/PIPELINE.md` 从帧函数 `0x10290c5c0` 逐指令读出。本分册把这五处对应到界面数据侧：谁在什么时候把几何/文字写进 HUD 对象（`[0x105695e38]`）的哪一组缓冲，渲染时以什么着色程序、什么计数、画进哪张表。

```
界面引擎（widgetui，独立子系统）
  widgetui/*.json ──解析器 34 个──► 控件对象（ViewPort/对齐/状态/材质/文字）
  UIWidgetManager ──► 每帧布局 + 绘制 ──► 写 HUD 对象 [0x105695e38] 的：
        · 持久覆盖层缓冲 (+0x7d0/+0x7b4, 着色程序 +0x7d8)         ─┐
        · 待画批次两组几何 (+0x1b8/+0x1bc 计数, 顶点/索引 +0x1e0/+0x1e8/+0x1f0/+0x1f8) ─┤ 合成前两批 → SceneRGB
        · 线框/线批次 (+0x1c0 计数, 顶点 +0x200, 索引 +0x208)     ─┐
        · 顶点批次 (+0x198 计数, 顶点 +0x1a8, 索引 +0x1b0)        ─┤ 最终拷贝后三批 → 当前最终目标
        · 文字/小部件块 44 组 (+0x230+i*0x18 起止, 落盘提交 +0x210/+0x218)
  另：线框对象 [0x105695e48]（两组索引 +0xd0+i*0x18，顶点 +0x88/+0x90，着色程序 +0x190）→ 帧内 M、O 两处
```

> 说明：以上缓冲与计数偏移均取自 `r52-spec-flow/PIPELINE.md` §3.10 与 §4 的逐函数反汇编（`0x1029164c4`、`0x102915eb4→0x102915f38/0x10291612c`、`0x102916350→0x102916398`、`0x102916240`）；本分册只确认这些缓冲的**写入侧归属**在界面引擎，具体写入函数与计数尚无逐指令闭合，见 §9。

---

### 1. 界面引擎的数据面与解析器（已证：数据 + 引擎）

#### UI-01 界面定义文件总量｜已证（数据）
- 规则：游戏安装目录 `AgeOfEmpires2Data/widgetui/` 下共 **132 个 JSON 文件**，全部可解析、无错误；合计 **11,204 个控件节点**，分为 **35 个 `Type`**，共出现 **4,352 个不同键名**。另有 `templates/textvoicechat.json` 与 `textures/`（atlas、backgrounds、gamemode、ingame、menu）。
- 依据：`data/widgetui-json-inventory.json`（`files=132, parsed=132, errs=0`；`types` 按出现次数降序；`keys` 全表）。

#### UI-02 类型分布｜已证（数据）
出现次数最多的十类：Atlas 4357、Base 1784、Label 1609、Button 806、Anchor 726、CheckBox 424、ScrollBarVertical 247、ListBox 224、DropDown 195、Texture 193；其后 TechTreeButton 109、TextBoxInput 90、TextBox 78、Surround 71、CampaignTitle 54、RotatingImage 53、CampaignButton 38、CommandButton 37、UserIcon 21、Slider 19、Heading 14、OptionsPanel 9、ProgressBar 8、MultiColorTextBox 8、MarkUpTextBox 7、TextVoiceChatPanel 6、Color 5、ClipArea 3、ObjectivesTextBox 2、MapView 2、FalloffLabel 1、Carousel 1、RotateableBase 1、TimeLine 1、ScrollBarHorizontal 1。
> 注：`Atlas`/`Texture`/`Color` 是材质定义记录，不是控件；`Slider`/`Heading` 与 `Base`/`Anchor` 等为配置侧别名（见 UI-03）。

#### UI-03 解析器总表：34 个注册项｜已证（引擎）
- 规则：核心函数 `0x10335b644`（10172 字节）是界面控件的解析器注册总表，登记 **34 个** 解析函数（`data/parser-strings.json` 的键）。解析入口按 JSON 的 `Type` 分派到对应函数；每个解析函数把同名键写入控件对象的相应偏移，并在出错时拼 `"%s … created"` / `"Creating … from JSON"` 字符串。
- 逐项对应（函数地址在括号内）：Base (0x102a7a038)、Anchor (0x102a6a184)、ClipArea (0x102a89f18)、Button (0x102a8089c)、Label (0x102aa510c)、CheckBox (0x102a88324)、DropDown (0x102a98a58)、ListBox (0x102ab070c)、ProgressBar (0x102ad6088)、ScrollBarHorizontal (0x102ada5b8)、ScrollBarVertical (0x102adbf70)、SliderHorizontal (0x102addc38)、SliderVertical (0x102adfb40)、TextBox (0x102aee0a4)、TextBoxInput (0x102af2120)、MultiColorTextBox (0x102ad3b84)、MarkUpTextBox (0x102ad0a2c)、TimeLine (0x10380ebd8)、MapView (0x103613c08)、CommandButton (0x103546dec)、CampaignButton (0x103544b50)、CampaignTitle (0x102a84038)、Carousel (0x102a85424)、RotatingImage (0x102ad7648)、RotateableBase (0x102ad6b34)、Surround (0x102ae2b6c)、FalloffLabel (0x102a9c2d0)、TechTreeButton (0x103807560)、TechTreeIcon (0x103805d98)、UserIcon (0x103816b44)、ObjectivesTextBox (0x10361bbb8)、OptionsPanel (0x103620530)、TextVoiceChatPanel (0x103bc71b0)、DecisionsTextBox (0x103563558)。
- 与 35 个 `Type` 的差：`Slider`→`SliderHorizontal/SliderVertical`、`Heading` 无解析器（配置侧）、`Atlas/Texture/Color` 走材质/图集解析路径（`MaterialDef`/`TextureRef`/`AtlasRef`/`Blend`）、`TechTreeIcon`/`DecisionsTextBox` 在数据中未出现节点。
- 依据：`data/parser-strings.json`（解析函数地址与所引串）、`scripts/parsers.pkl`、`0x10335b644` 反汇编。

#### UI-04 控件类与虚表｜已证（引擎）
- 规则：每种控件是一个 C++ 类，带一张虚表（`scripts/vtables.pkl`、`vtable_names.pkl`）。类名可从 vtable 名与 RTTI 读出：`UIWidgetBase`、`UIWidgetAnchor`、`UIWidgetLabel`、`UIWidgetButton`、`UIWidgetCheckBox`、`UIWidgetTextBox`、`UIWidgetTextBoxInput`、`UIWidgetMarkupTextBox`、`UIWidgetMulticolorLineTextBox`、`UIWidgetListBox`、`UIWidgetDropDown`、`UIWidgetProgressBar`、`UIWidgetSliderHorizontal`、`UIWidgetSliderVertical`、`UIWidgetScrollBarHorizontal`、`UIWidgetScrollBarVertical`、`UIWidgetSurround`、`UIWidgetClipArea`、`UIWidgetFalloffLabel` 等，共 **22 个**带名控件类 vtable（`scripts/vtable_names.pkl` 的 121 条 `widgetui` 符号中含 22 个 `N8widgetui…UIWidget…E` 类名；`evidence/widget_classes.txt` 另列 52 个类名，含测试框架与函数对象类）。`UIWidgetBase`、`UIWidgetButton`、`UIWidgetMapView`、`UIWidgetTimeLine` 等的 vtable 在各二进制段中未出现在这 121 条带名记录内，属未列名（[U]），不表示不存在。
- 基类虚表 `0x1049cfca0`：槽 32 = 通用绘制入口 `0x102a781d8`，槽 31 = `0x102a79ce0`，槽 30 = `0x102a6a9a0`，槽 36 = `0x102a7b840`，槽 34 = `0x102a7b6a4`，槽 28 = `0x102a7b34c`，槽 29 = `0x102a7a454`。Button 类 vtable `0x1049cfe78`（槽 32=`0x102a7e6b8`），Label 类 vtable `0x1049d0c28`（槽 32=`0x102aa4394`，槽 31=`0x102aa3ff0`）。
- 依据：`scripts/vtables.pkl`、`scripts/vtable_names.pkl`、`evidence/widget_classes.txt`。

#### UI-05 常用键（按控件类型）｜已证（数据）
`Base` 19 键（Type、Name、ViewPort、StateMaterials、ChildWidgets、ZPlane、Wrap、Image、ZPlaneLocalOffset、TextAnchor、DataValue、Text、show、Help、ClippingOverride、BlockFocus、DisableFocus、test、disable）；`Label` 19 键（另含 AutoSize、TextOffset）；`Button` 27 键（另含 Help、Text、ClickSound、数据绑定的 DataValue）；`TextBoxInput` 含 Format；`ListBox` 含 ListBox、KeyFocusBoundsOffset、FIXME-IDS；`DropDown` 含 ValueBox、Button；`Surround` 含 Box；`ProgressBar` 仅 7 键（ViewPort、StateMaterials、ChildWidgets、Help、ZPlane 等）；`MultiColorTextBox` 含 MaxLines；`OptionsPanel` 含 Spacing、Options；`Heading` 仅 Name/Type/Text/PointSize。全量键频见 `data/widgetui-json-inventory.json` 的 `keys`（4352 项）。

---

<!-- r54:src:end -->
<!-- r54:nav:start -->
---

**导航**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V04-C05](../v04-world-draw/05-review-legacy-items.md) · 下一篇：[V05-C02](02-layout-state.md)
<!-- r54:nav:end -->
