# 原版游戏逻辑规范 · 界面与交互分册（R52 静态全量提取）

> 轨道 `r52-spec-ui`（父 `lead`，树 `tree-6ea798a7a5b603dd`）· 日期 2026-12-29（CST）· 只读静态分析：读取本机 macOS 版《帝国时代 II：决定版》程序（arm64，image base `0x100000000`，以下地址均为绝对虚拟地址）与游戏自带 `widgetui` 资源。未启动游戏或 Capture Age、未修改交付代码、未删除文件、未提交 git。
> 本文件按「整体流程 → 各阶段 → 每条规则」组织，与 `r52-spec-flow/PIPELINE.md`、`r52-spec-state/SPEC.md`、`r52-spec-fx/SPEC-WORLD-PASS.md` 同一体例。
> 证据等级：**已证（引擎）**＝本机 arm64 指令直接证实；**已证（数据）**＝游戏自带 `widgetui/*.json`、材质表、字符串表等资源统计；**已证（旧 EXE）**＝前轮对 Windows 版程序的静态结论，本机未逐函数复证，仅作对照；**待证**＝线索存在但未闭合。
> 与旧分册的关系：旧《对局中常驻界面》《外围菜单/统计/选项》《状态标记与叠加层》终版（`work/p1-spec/p1-hud/SPEC-FINAL.md`、`p1-menus/SPEC-FINAL.md`、`p1-overlays/SPEC-FINAL.md`）中仍成立的规则在本册按原编号收录；凡本册新证内容与旧终版不一致，以本册为准并在 §11 列出更正。

---

## 0. 本线在整体流程中的位置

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

## 1. 界面引擎的数据面与解析器（已证：数据 + 引擎）

### UI-01 界面定义文件总量｜已证（数据）
- 规则：游戏安装目录 `AgeOfEmpires2Data/widgetui/` 下共 **132 个 JSON 文件**，全部可解析、无错误；合计 **11,204 个控件节点**，分为 **35 个 `Type`**，共出现 **4,352 个不同键名**。另有 `templates/textvoicechat.json` 与 `textures/`（atlas、backgrounds、gamemode、ingame、menu）。
- 依据：`data/widgetui-json-inventory.json`（`files=132, parsed=132, errs=0`；`types` 按出现次数降序；`keys` 全表）。

### UI-02 类型分布｜已证（数据）
出现次数最多的十类：Atlas 4357、Base 1784、Label 1609、Button 806、Anchor 726、CheckBox 424、ScrollBarVertical 247、ListBox 224、DropDown 195、Texture 193；其后 TechTreeButton 109、TextBoxInput 90、TextBox 78、Surround 71、CampaignTitle 54、RotatingImage 53、CampaignButton 38、CommandButton 37、UserIcon 21、Slider 19、Heading 14、OptionsPanel 9、ProgressBar 8、MultiColorTextBox 8、MarkUpTextBox 7、TextVoiceChatPanel 6、Color 5、ClipArea 3、ObjectivesTextBox 2、MapView 2、FalloffLabel 1、Carousel 1、RotateableBase 1、TimeLine 1、ScrollBarHorizontal 1。
> 注：`Atlas`/`Texture`/`Color` 是材质定义记录，不是控件；`Slider`/`Heading` 与 `Base`/`Anchor` 等为配置侧别名（见 UI-03）。

### UI-03 解析器总表：34 个注册项｜已证（引擎）
- 规则：核心函数 `0x10335b644`（10172 字节）是界面控件的解析器注册总表，登记 **34 个** 解析函数（`data/parser-strings.json` 的键）。解析入口按 JSON 的 `Type` 分派到对应函数；每个解析函数把同名键写入控件对象的相应偏移，并在出错时拼 `"%s … created"` / `"Creating … from JSON"` 字符串。
- 逐项对应（函数地址在括号内）：Base (0x102a7a038)、Anchor (0x102a6a184)、ClipArea (0x102a89f18)、Button (0x102a8089c)、Label (0x102aa510c)、CheckBox (0x102a88324)、DropDown (0x102a98a58)、ListBox (0x102ab070c)、ProgressBar (0x102ad6088)、ScrollBarHorizontal (0x102ada5b8)、ScrollBarVertical (0x102adbf70)、SliderHorizontal (0x102addc38)、SliderVertical (0x102adfb40)、TextBox (0x102aee0a4)、TextBoxInput (0x102af2120)、MultiColorTextBox (0x102ad3b84)、MarkUpTextBox (0x102ad0a2c)、TimeLine (0x10380ebd8)、MapView (0x103613c08)、CommandButton (0x103546dec)、CampaignButton (0x103544b50)、CampaignTitle (0x102a84038)、Carousel (0x102a85424)、RotatingImage (0x102ad7648)、RotateableBase (0x102ad6b34)、Surround (0x102ae2b6c)、FalloffLabel (0x102a9c2d0)、TechTreeButton (0x103807560)、TechTreeIcon (0x103805d98)、UserIcon (0x103816b44)、ObjectivesTextBox (0x10361bbb8)、OptionsPanel (0x103620530)、TextVoiceChatPanel (0x103bc71b0)、DecisionsTextBox (0x103563558)。
- 与 35 个 `Type` 的差：`Slider`→`SliderHorizontal/SliderVertical`、`Heading` 无解析器（配置侧）、`Atlas/Texture/Color` 走材质/图集解析路径（`MaterialDef`/`TextureRef`/`AtlasRef`/`Blend`）、`TechTreeIcon`/`DecisionsTextBox` 在数据中未出现节点。
- 依据：`data/parser-strings.json`（解析函数地址与所引串）、`scripts/parsers.pkl`、`0x10335b644` 反汇编。

### UI-04 控件类与虚表｜已证（引擎）
- 规则：每种控件是一个 C++ 类，带一张虚表（`scripts/vtables.pkl`、`vtable_names.pkl`）。类名可从 vtable 名与 RTTI 读出：`UIWidgetBase`、`UIWidgetAnchor`、`UIWidgetLabel`、`UIWidgetButton`、`UIWidgetCheckBox`、`UIWidgetTextBox`、`UIWidgetTextBoxInput`、`UIWidgetMarkupTextBox`、`UIWidgetMulticolorLineTextBox`、`UIWidgetListBox`、`UIWidgetDropDown`、`UIWidgetProgressBar`、`UIWidgetSliderHorizontal`、`UIWidgetSliderVertical`、`UIWidgetScrollBarHorizontal`、`UIWidgetScrollBarVertical`、`UIWidgetSurround`、`UIWidgetClipArea`、`UIWidgetFalloffLabel` 等，共 **22 个**带名控件类 vtable（`scripts/vtable_names.pkl` 的 121 条 `widgetui` 符号中含 22 个 `N8widgetui…UIWidget…E` 类名；`evidence/widget_classes.txt` 另列 52 个类名，含测试框架与函数对象类）。`UIWidgetBase`、`UIWidgetButton`、`UIWidgetMapView`、`UIWidgetTimeLine` 等的 vtable 在各二进制段中未出现在这 121 条带名记录内，属未列名（[U]），不表示不存在。
- 基类虚表 `0x1049cfca0`：槽 32 = 通用绘制入口 `0x102a781d8`，槽 31 = `0x102a79ce0`，槽 30 = `0x102a6a9a0`，槽 36 = `0x102a7b840`，槽 34 = `0x102a7b6a4`，槽 28 = `0x102a7b34c`，槽 29 = `0x102a7a454`。Button 类 vtable `0x1049cfe78`（槽 32=`0x102a7e6b8`），Label 类 vtable `0x1049d0c28`（槽 32=`0x102aa4394`，槽 31=`0x102aa3ff0`）。
- 依据：`scripts/vtables.pkl`、`scripts/vtable_names.pkl`、`evidence/widget_classes.txt`。

### UI-05 常用键（按控件类型）｜已证（数据）
`Base` 19 键（Type、Name、ViewPort、StateMaterials、ChildWidgets、ZPlane、Wrap、Image、ZPlaneLocalOffset、TextAnchor、DataValue、Text、show、Help、ClippingOverride、BlockFocus、DisableFocus、test、disable）；`Label` 19 键（另含 AutoSize、TextOffset）；`Button` 27 键（另含 Help、Text、ClickSound、数据绑定的 DataValue）；`TextBoxInput` 含 Format；`ListBox` 含 ListBox、KeyFocusBoundsOffset、FIXME-IDS；`DropDown` 含 ValueBox、Button；`Surround` 含 Box；`ProgressBar` 仅 7 键（ViewPort、StateMaterials、ChildWidgets、Help、ZPlane 等）；`MultiColorTextBox` 含 MaxLines；`OptionsPanel` 含 Spacing、Options；`Heading` 仅 Name/Type/Text/PointSize。全量键频见 `data/widgetui-json-inventory.json` 的 `keys`（4352 项）。

---

## 2. 布局数学（已证：引擎）

### UI-06 对齐枚举与换算｜已证（引擎）
- 规则：控件锚点对齐枚举存控件记录 `+0x28`，由解析器 `0x102a8e3a0–0x102a8e5a0` 把字符串字面量转成枚举、`0x102a8e800` 可读回：1=TopLeft、2=TopCentre、3=TopRight、4=CentreLeft、5=CentreCentre、6=CentreRight、7=BottomLeft、8=BottomCentre、9=BottomRight。同段读取 `+0x2c`=x、`+0x30`=y、`+0x34`=w、`+0x38`=h（float）。对照 `widgetui/*.json` 见同名 `alignment` 字段（旧规范 HTML-F-01-03 记录的 `BottomLeft`/`TopRight` 等即此枚举）。
- 换算函数 `0x102a9028c–0x102a90390` 输入锚点 (x,y)、尺寸 (w,h)、枚举，输出左上角偏移：1=(x,y)；2=(x−w/2,y)；3=(x−w,y)；4=(x,y−h/2)；5=(x−w/2,y−h/2)；6=(x−w,y−h/2)；7=(x,y−h)；8=(x−w/2,y−h)；9=(x−w,y−h)。
- 调用方 `0x102a6a760`（位于 Anchor 类 vtable `0x1049cfa90` 槽 11）：先读控件局部偏移 `+0x380/+0x384` 与枚举 `+0x388`，再经虚表 `+0x58` 取父矩形，把「对齐偏移 + 局部偏移」加到父左上角上。另一分支 `0x102a6a6e0` 同样按 1..9 分类，输入带父尺寸。
- 依据：R47 `r47/hud-next/REPORT.md` §2.1–2.2；`0x102a8e3a0`、`0x102a9028c`、`0x102a6a760` 反汇编。

### UI-07 运行时位置与尺寸副本｜已证（引擎）
- 规则：控件 `+0x38/+0x3c` 是运行时位置（float 对 x、y），由布局函数 `0x102a836b0–0x102a8378c` 写入 `+0x38/+0x40/+0x44` 并置脏标志 `+0x2e8=1`；`+0x54/+0x58` 是尺寸副本。对齐换算以 `+0x38` 为输入输出的位置字段，两者在 §2 的链路中互为「算好的屏幕位置 / 供绘制用的当前矩形」。
- 依据：R47/R48 已证结论（`r48/hud-next2/SUMMARY-TO-LEAD.md`）；`0x102a836b0`、`0x102a6e73c`（vtable `+0x58` 的 setter，写 `+0x54/+0x58`）反汇编。

### UI-08 视口与绘制前准备｜已证（引擎）
- 规则：通用绘制入口 `0x102a781d8`（基类 vtable 槽 32，另见 Button 的 `0x102a7e6b8`）在每帧对每个控件先写脏/已绘制标志 `+0x2e8=1`，再依次调 `0x102a713a8`（读 ViewPort 的 xorigin/yorigin/width/height/alignment，调 `0x102a6fdf4` 把矩形写入 `+0x38` 等，并把子控件外框算好）、`0x102a72ae8`（KeyFocusBoundsOffset）、`0x102a72344`（Image、noclip、imageNoClip 读取）。随后按 `ZPlaneLocalOffset`、`ZPlane` 等键做排序与裁剪判定，再绘制自身图像与子控件。
- 依据：`0x102a781d8` 反汇编（b31 记录）、`fn_str_widgetui.pkl`（该函数引用 ZPlane、ZPlaneLocalOffset、ClickSound、BlockFocus、DisableFocus、MouseoverSound 等串）。

### UI-09 裁剪｜已证（引擎，部分）
- 规则：控件有裁剪区域概念（键 `Clipped`、`ClippingOverride`、`noclip`/`imageNoClip`、`RenderNoClip`）。命令面板的 `Clipped` 计算 `0x103554328`：`s0 = rect.x + rect.w − [obj+0x73c]`（`xclip`，构造时从 JSON 读入存 `+0x73c`），写入 `Clipped[+0x54]` 与 `[+0x58]`。绘制期该裁剪值如何参与像素裁切尚未闭合（[U]）。
- 依据：R47 报告 §2.4；`0x103554328–0x103554360`。

---

## 3. 状态与材质

### UI-10 状态材质表｜已证（数据 + 引擎）
- 规则：控件用 `StateMaterials` 映射「用户状态/交互状态」到材质名，键形如 `StateNormal`、`StateHover`、`StatePressed`、`StateDisabled`、`StateChecked*`、`StateUnchecked*`、`StateSemichecked*`、`StateActive` 与 `UserStates`/`UserState%d`（字符串 `0x1041896ce`、`0x1041896d9`）。`0x102a6dbf4` 负责按 UserState 索引取对应材质（变体索引写控件记录）。
- 数据：`StateMaterials` 在全部文件中出现 5620 次，`StateNormal` 4115、`StateDisabled` 1999、`StateHover` 926、`StatePressed` 909 等；`UserStates`/`UserState%d` 见 `0x1041896ce`。
- 依据：`data/widgetui-json-inventory.json` `keys`；`fn_str_widgetui.pkl`；`0x102a6dbf4`。

### UI-11 文明皮肤 `hud_style`｜已证（数据 + 引擎），拼接点**第三轮闭合**
- 规则：63 个文明的 `civilizations.json` 全带 `hud_style`，共 **16 套**（CivWest、CivAsia、CivMedi、CivOrie、CivNord、CivNomad、CivMeso、CivAnde、CivSlav、CivAfri、CivSeas、CivGreek、CivPersian、CivMacedonian、CivPuru、CivThracian）。每套 21 张同名图集材质 + 12 张时代盾（4 时代 × Active/Hover/Normal）。
- **拼接点（第三轮新证）**：材质名不是格式串拼出，而是「`hud_style` 串 + 固定后缀」逐段拷贝：
  - **面板名**：`0x103553e08`（HUD 的 IngamePlayerCiv 消息回调，0x4bbc 字节）把消息对象（RTTI `widgetuiutils::CollectionMessageIngamePlayerCiv`）强转后，取 `+0x30` 的字符串（皮肤前缀）后追加固定后缀、经 `0x102a6e2b8(widget, slot, name)` 写入控件：`CommandPanelCollapsed`（slot 0，`[hud+0x1c8]`）、`CommandPanelExtended`（slot 1，同控件）、`SingleSelectionPanel`（slot 0，`[hud+0x1d0]`）、`RecordPanelTableFull`（slot 1，同控件）；同一函数再取消息 `+0x18` 的字符串（文明内部名）前加 `CivEmblem` 写入 `[hud+0x1d8]`（即 `CivEmblem<文明名>`）。
  - **底栏名**：`0x103542c18`（另一消息回调，tag `CPGI`）同样强转该消息、取 `+0x30` 前缀并追加 `Bottombar`，写控件 slot 0。`BlankTop`/`BlankBottom` 由 `0x10354318c` 族在菜单/顶栏控件上作同类处理。
  - **时代盾名**：`0x10362b814`（0x1098 字节，IngamePlayerCiv 消息回调）取消息 `+0x30` 前缀，与 `+0x10`（面板标签串）和 `[控件+0x110]` 列表中每个时代项的盾基名（来自 `eras.json` 的 `ShieldMaterialName`，如 `ShieldDarkAge`）拼接，再分别追加 `Active`（`0x1040dfb01`）、`Hover`（`0x104242a8a`）、`Normal`（`0x104164306`）三种状态后缀，结果写入全局表 `0x105616ab0`（每项 0x18 字节、每时代三项）；该表由 `0x10362cce8` 在初始化时以同一批字面串预填（`ShieldDarkAge/FeudalAge/CastleAge/ImperialAge` × Active/Hover/Normal 共 12 条），供无文明消息时兜底。
  - **数据侧核对**：`widgetui/materials.json` 中 16 个前缀各有 12 张 `…Shield…` 材质与 21 张面板/底栏材质；62 个非 Gaia 文明的 `internal_name` 与 `CivEmblem<名>` 一一对应（Gaia 无徽章）。`icon` 等引用里只直接出现 `CivAsia…` 是编辑器默认皮肤，其余皮肤都由运行期前缀拼接得到。
- 时代盾选择函数 `0x10362cce8` / `0x10362c4a4`：`[x19+0x294]`（当前时代 float）×3 取整选该时代三项，分别以 state 1/2/3/5 写入控件；`[x19+0x298]`（升级进度）clamp [0,1] 写入控件 `+0x390` → AgeBar 进度。
- 依据：`0x103553e08`（`0x103554ba4` 强转、`0x103554d0c`/`0x103554e60`/`0x103554f4c`/`0x103554fd0`/`0x103555038` 五处拼名）、`0x103542c18`（`0x103542c88` 起）、`0x10362b814`（`0x10362ba98`、`0x10362bb40`、`0x10362bcdc`、`0x10362bd00`、`0x10362be34`、`0x10362bfa4`）、`0x10362cce8`（预填表）、`0x102a6e2b8`（材质槽写入）；`materials.json`、`civilizations.json`、`eras.json`。

### UI-12 五套特殊时代名皮肤｜已证（数据 + 引擎）
- 规则：Greek/Macedonian/Persian/Puru/Thracian 五套皮肤的时代名不是标准四时代，而是 `Archaic`/`Civic`/`Classical`/`PaphosImperial`（材质名 `CivGreekShieldArchaicAgeActive` 等，4 时代 ×3 状态）；其余 11 套为标准 `DarkAge/FeudalAge/CastleAge/ImperialAge`。
- 取法（第三轮闭合）：盾基名不在代码里写死，按时代编号从 `eras.json` 的年龄表取 `ShieldMaterialName`（`base` 组：ShieldDarkAge/FeudalAge/CastleAge/ImperialAge；`antiquity` 组：ShieldArchaicAge/ShieldCivicAge/ShieldClassicalAge/ShieldPaphosImperialAge），运行时由 `0x10362b814` 把文明 `hud_style` 前缀 + 该基名 + 状态后缀拼成完整材质名（见 UI-11 拼接点）。
- 中文显示（第三轮闭合）：`zh/strings/key-value/key-value-paphos-strings-utf8.txt` 有对应串：407084 远古时代、407085 市政时代、407086 古典时代、407087 帝王时代（`eras.json` 的 `NameId` 字段与之一一对应）。
- 依据：`eras.json`（`Ages[].NameId` / `ShieldMaterialName` / `TechTreeIconMaterialName`）、`materials.json` 的 5 套特殊盾名 60 个、`zh` 的 key-value 串。

---

## 4. 文字与自绘控件

### UI-13 文本测量与绘制链｜已证（引擎）
- 规则：文本绘制入口 `0x102a9e04c`（带 Context 的一层）→ 内部量宽 `0x102a9de9c`（逐段 gather 字形并累加宽度）→ 返回文字总宽。`0x102ac3738`/`0x102ac6ecc` 是查表/量宽辅助；换行与对齐由上层控件按 TextAnchor/TextOffset 计算。Label 的逐控件绘制入口是 `0x102aa4394`（Label vtable 槽 32，3448 字节，引用串 `Text`、`IDS_`、`TextAutoSingleLineScroll`、`TextAnchor`、`TextOffset`、`AutoSize`、`AccessibilityTextOverride`）；其解析函数 `0x102aa3ff0` 读 `Text`、`TextAnchor`、`TextOffset`。基类绘制 `0x102a781d8` 引用的串含 `ClickSound`、`ZPlane`、`Wrap`；修复型子类（如 `0x102a9ba70`、`0x102aa4394`）各自带 TextAutoSingleLineScroll。
- 字号换算：`k = PointSize / 64`（设计像素）；1920×1080、默认缩放档 ×0.5 → 字号 = PointSize × 0.5（旧 HUD-F-11-02，数据+实拍核对：48→24、32→16、40→20、30→15、34→17）。
- FontIndex 用量 {0:6134, 2:94, 3:8}；FontIndex→字体文件的绑定未闭合；中文字形走 `combined` MSDF 图集（6 页 2048²、7755 字形）。
- 依据：b7/b30 记录（`0x102a9e04c`、`0x102aa4394`、`0x102aa3ff0` 反汇编）、旧 p1-hud 终版 HUD-F-11-02。

### UI-14 自绘控件：分数榜行（引擎回调）｜已证（引擎）
- 规则：分数榜没有行控件，行由引擎在控件状态 == 6 时由 `0x103636160` 逐行绘制（`evidence/disasm_103636160.txt`，987 行）。入口 `cmp w8,#6; b.ne 0x1036370c8`；经虚表取 `Background/FontsHolder`（`0x10424d664`）的 Font3/48（→24px）；每行步进 s9，`0x1036361e8: ldp s9,s8,[x23,#0x70]`（+0x70/+0x74）。旧终版 HUD-F-07-02..05 的全部公式（行高 = max(0.1×s9, 3.0)、行间距 = max(0.06×s9, 2.0)、每记录 0x38 字节等）即由此函数读出。
- 边界：s9 的赋值来源、行色来源、名字 "Icon" 替换规则、玩家数上限函数语义、8 行 192px 与暗底 188px 的 4px 差未闭合（旧 HUD-F §3 未解 1–5）。

### UI-15 自绘控件：统计时间表页（CPU 像素画布）｜已证（引擎）
- 规则：`screenachievements` 的 `TimeLine` 控件（解析 `0x10380ebd8`）是 CPU 自绘 RGBA 像素画布，1884×1096 设计像素（942×548 @1080p，挂 Image 矩形 (680,0)）。初始化 `0x10380ea30` 取 `TimeLineTexture` 贴图并分配 w×h×4 缓冲；首帧 `0x10380f334` 整块填透明 `0xffffff00`，`0x10380f468` 一次性构建后上传，置标志后不再重算。内容规则见旧 `p1-menus/SPEC-FINAL.md` §3（MEN-18）。
- 数据来源：玩家对象 `0x1033867b4(id)+0xcf8` 的统计链表；人口链 type 0 经 `0x10338fb44(stat,0,idx,&outA,&outB)` 读两条 int16 相加；时间换算 `[+8]×[game+0x8a8]=秒`，`0x1038134bc` 格式化为 mm:ss / hh:mm:ss。写入方与采样步长未闭合。

### UI-16 按钮/标签/复选框等按状态切换图像｜已证（数据）
- `0x102a7dcc8`（2168/2140 字节）为 Button 的悬停/按下状态处理（引用 `StateHover`、`StatePressed`）；`0x102a865a0` 处理 CheckBox 的半选/选中/按下态（`StateUncheckedHover`、`StateCheckedHover`、`StateSemichecked*`）；`0x102a7e6b8` 为 Button 的绘制入口（引用 `StateHover`、`StatePressed`）。各型状态机细节未逐条展开（[U]）。

### UI-17 widgetui 控件着色程序｜已证（引擎 + 反射）
- 规则：控件批次经 `widgetui` 程序绘制。程序对象由 `0x103441d14`（216 字节）构造：以名 `widgetui` 调通用程序构造器 `0x1034387e4`（2212 字节，按名加载着色程序并反射），把对象存 `[x19+0x30]`；再经 `0x10343a20c`（取程序常量句柄，136 字节）取三个常量：`g_Texture` → `+0x38`、`g_ColorOnly` → `+0x40`、`g_FilterEnable` → `+0x48`。同一入口调用 `0x102982e80`（唯一调用者就是它）登记控件顶点/索引缓冲：`WidgetVB`（每控件步长 0x60）、`WidgetTextVB`（步长 0x20）、`WidgetTextIB`（索引位宽 2）。
- 顶点着色器（`widgetui_vs`）：常量 32 字节 `g_default_transform`、`g_ColorOnly`（偏移 16）、`g_FilterEnable`（偏移 20）。顶点输入含位置 `v0`、颜色 `v1`、第二颜色 `v2`、纹理坐标 `v3.xy`、边距 `v4`（四分量）、`v5`（两分量）；顶点着色器只做 `o0 = v0 * g_default_transform` 并直通其余属性，`g_default_transform` 的加法项为 (−1, 1, 0, 1)。
- 像素着色器（`widgetui_ps`，3510 token）分三条路径：
  1. **九宫格拉伸**（`g_FilterEnable == 0xffffffff` 且 `v2.w == 2`）：取纹理尺寸（`resinfo`），用 `v4` 计算内外矩形，`v5` 为边距（截断为整数、夹 1..100 后取半）；边距 ≤1 时退化为单次采样，否则按 5×5 权重核（0.054 / 0.242 / 0.398 / 0.242 / 0.054 外积）对边界带加权采样，权重 <0.001 的项跳过；采样后若 alpha < 0.8 则把 rgb 改为 (r + 0.2) 再乘 `v2.rgb`、alpha 置 1，最后乘顶点色 `v1`。
  2. **平铺/拉伸（非九宫格）**：`v2.w == 2` 时单次采样并按同一 alpha<0.8 规则高亮，乘 `v1`。
  3. **普通控件**：`v1.w == 0` 直接丢弃；`g_ColorOnly` 非 0 时输出顶点色 `v1`（不采样纹理），否则输出 `sample(g_Texture) * v1`。
- 所有路径末尾：输出 alpha == 0 时 `discard`。
- 依据：`evidence/shaders/widgetui_{vs,ps}.txt`（反编译）、`data/shader-reflection.tsv` 行 `widgetui`、`0x103441d14`/`0x102982e80`/`0x1034387e4`/`0x10343a20c` 反汇编。
- 边界：`g_FilterEnable` 的写入方、九宫格边距字段 `v4/v5` 在控件侧的赋值点未逐指令闭合（[U]）。

### UI-18 HUDIcons 与 MouseIcon（图标与鼠标光标）｜已证（反射）
- 规则：两者同构，都是「纹理 × 顶点色」。`HUDIcons`：顶点着色器 `o0 = v0 * g_default_transform`（加 (−1, 1, 0, 1)），`o1 = v1.xy`、`o2 = v2`；像素着色器 `o0 = sample(g_icon, sPoint) * v2`。常量：仅 `g_default_transform` 16 字节。`MouseIcon`：常量 80 字节，含 `g_pos_scale`（偏移 16，四分量）、`g_pos_base`（偏移 32，四分量）、`g_uv_scale`（偏移 48，两分量）、`g_uv_base`（偏移 56，两分量）、`g_color`（偏移 64，四分量）；顶点着色器先算 `r = v0 * g_pos_scale + g_pos_base`，再 `o0 = r * g_default_transform + (−1, 1, 0, 1)`，`o1.xy = v1.xy * g_uv_scale + g_uv_base`，`o2 = g_color`；像素着色器同 HUDIcons。
- 光标资源：`resources/_common/cursors` 60 个 `.cur`（32×32 与 48×48 两档，共 423,816 字节），文件名即光标语义（例 `action32x32.cur`、`attack_move48x48.cur`）。
- 边界：`MouseIcon`、`HUDIcons` 两个程序名串在二进制中查不到直接引用（程序按名注册），**未定位到调用方**；光标两档尺寸的选择依据未闭合（[U]）。

### UI-19 三条 HUD 叠加线：HUDOverlayWires、HUDTerrainWires、HUDStatusBars｜已证（引擎 + 反射）
- 共同点：三者均由每帧 HUD 函数 `0x102912148`（0x2010 字节）内直接以 `0x1034387e4` 构造，不经过独立构造器。**第三轮已把程序对象与 §5 五个提交点逐一绑定**（见下表与 §12.2 UI-26）。
- **程序对象 → 批次绑定（第三轮闭合）**：`0x102912148` 依次构造并存放：
  - `0x102912690`–`0x1029126dc`：`HUDStatusBars` + `HUDStatusBars_Default`（3 条实例表 `0x1049cadc8`，实例数 2）→ `[hud+0x18]`；`0x102916398`（R2 顶点批次）在 `0x1029163e0` 读 `[x20+0x18]`。
  - `0x1029126e0`–`0x102912724`：`HUDTerrainWires` + `HUDTerrainWires_Default`（表 `0x1049cae08`，实例数 3）→ `[hud+0x20]`；`0x102915f38`（J 待画批次）在 `0x102915fbc` 读 `[x20+0x20]`。
  - `0x102912728`–`0x102912764`：`HUDOverlayWires` + `HUDOverlayWires_Default`（表 `0x1049cae08`，实例数 3）→ `[hud+0x28]`；`0x10291612c`（R1 线批次）在 `0x10291618c` 读 `[x20+0x28]`。
  - `0x1029127a4`–`0x1029127e8`：再建一个同名的 `HUDStatusBars` + `HUDStatusBars_Default` 对象（表 `0x1049cae68`，实例数 2）→ `[hud+0x7d8]`；其绘制在 `0x1029164d4`（`0x1029164c4` 为 thunk：`adrp/add 0x105695e20; ldr x1,[x8]` 取 HUD 全局后尾跳）的 `0x102916544` 读 `[x20+0x7d8]`，对应 I 持久覆盖层批次。
  - 结论：**`HUDTerrainWires` → J 待画批次（`0x102915eb4(hud,2,0)→0x102915f38`）；`HUDOverlayWires` → R1 线批次（`0x10291612c`）；`HUDStatusBars` → R2 顶点批次（`[hud+0x18]`）与 I 持久覆盖层批次（`[hud+0x7d8]`，第二个同名对象）**。J 与 R2 分别读 `+0x20/+0x18`，I 读 `+0x7d8`，三处偏移不同、互不混用。
  - 三个常量句柄的归属：`g_viewSizes` 取自 `HUDOverlayWires` 对象（`x0=x20`，`0x102912770`）→ `[hud]`；`g_viewResXY` 与 `g_metaTexture` 取自 `HUDTerrainWires` 对象（`x0=[hud+0x20]`）→ `[hud+8]`、`[hud+0x10]`。与 J 读 `[hud+8]/[hud+0x10]`、R1 读 `[hud]` 的用法一致。
  - 依据：`0x102912148` 反汇编 `0x102912690`–`0x1029127e8`、`0x102915f38`/`0x10291612c`/`0x102916398`/`0x1029164d4` 的 `ldr [x20,#…]`、串表 `0x10417c93e`（`HUDStatusBars_Default`）、`0x10417c954`（`HUDStatusBars`）、`0x10417c962`/`0x10417c97a`（`HUDTerrainWires` 两串）、`0x10417c98a`/`0x10417c9a2`（`HUDOverlayWires` 两串）、`0x10417c9b2`（`g_viewSizes`）、`0x10417c9be`（`g_viewResXY`）、`0x10417c9ca`（`g_metaTexture`）。
- `HUDOverlayWires`：顶点着色器 `o0 = v0 * g_default_transform + (−1, 1, 0, 1)`，`o1 = v1`、`o2 = v2`；像素着色器 `o0.xyz = v1.xyz`、`o0.w = 1`——**顶点色直通，alpha 强制不透明**。常量 32 字节：`g_default_transform`、`g_viewSizes`（偏移 16，两分量）。
- `HUDTerrainWires`：顶点着色器 `o0.z = v0.z`、`o0.xyw = v0.xyw * g_default_transform.xyw + (−1, 1, 1, 0)`、`o3.xy = 变换后的 xy`、`o3.zw = 0`、`o1 = v1`、`o2 = v2`；常量 32 字节：`g_default_transform`、`g_viewResXY`（偏移 16）。像素着色器：仅当 `v2.w == 50` 或 `51` 进入特殊路径——`r0.y = frac(v2.x * 0.02) * (±50)`（`v2.x < 150` 时用 `v2.x * 50` 的符号与绝对值，按 0.02 取小数部分；`v2.x` 为正时取 +50），保留条件为 `r0.y < 25` 且（`v2.x < 150` 或模式为 50），不满足者 `discard`；再以 `v3 * 0.5 + 0.5` 采样 `g_metaTexture`（`sPoint`），对采样值自身做四分量点积（`dp4 r1, r1`）；`dp4 != 0` 时用 `1 − v1.xyz`（反色）；衰减系数由 `v2.y ≤ 0.25`、`v2.y ≥ 0.75`、`r0.y ≤ 22.5`、`r0.y ≥ 2.5` 四个阈值分段相乘；输出 `rgb = 系数 × 颜色`、`alpha = v1.w`；非 50/51 时直通 `v1`。
- `HUDStatusBars`：已在 §8 OV-02 写明；修订：顶点着色器实测为 `o0 = v0 * g_default_transform + (−1, 1, 0, 1)`、`o1 = v1`，像素着色器 `o0 = v1`（顶点色直通，alpha 保留）。
- 依据：`evidence/shaders/HUD{OverlayWires,TerrainWires,StatusBars}_{vs,ps}.txt`、`data/shader-reflection.tsv`。

### UI-20 文字着色程序：font、mdsf_font、mdsf_font_multiple｜已证（引擎 + 反射）
- 程序选择：文字入口 `0x102aa27a0`（360 字节）一次构造四个程序对象，存于全局圆对象 `0x105698cc0`（构造者 `0x102aa2bd8`，别名尾跳 `0x102aa2908`）：`+0x20`=`mdsf_font`、`+0x28`=`mdsf_font_multiples`、`+0x30`=`font`，另有 `mdsf_font_multiple`；首字节由 `0x1028ebf54(global, 0x5d)` 的返回值决定。
- `font`（位图字模退化路径）：常量 80 字节 `g_default_transform`、`g_color`（偏移 16）、`g_transform`（偏移 32）、`g_offset`（偏移 48，三有效分量）、`g_smooth`（偏移 64，两分量）。顶点着色器 `o0.xy = (v0 + g_offset).xy * g_transform.xy + g_transform.zw`，`o0.w = 1`；像素着色器：`t = sample(g_texture, sBilinear).w`，`x = saturate((t − smooth.x) / (smooth.y − smooth.x))`，`o0.w = smoothstep(x) * g_color.w`，`o0.xyz = g_color.xyz`。采样器 `sBilinear`。
- `mdsf_font`（单页 MSDF 字体）：常量 96 字节 `g_default_transform`、`offsetPosition`（偏移 16）、`srcTextureWidth`（偏移 28）、`fontColor`（偏移 32）、`outlineWidth`（偏移 48）、`outlineColor`（偏移 64）、`transform`（偏移 80）。顶点着色器：`o0.xy = (v0 + offsetPosition).xy * transform.xy + transform.zw`，`o1.xy = v1.xy`，`o1.zw = offsetPosition.w`（描边抬高的角偏移）。像素着色器：在 `v1.xy`、`v1.xy + (zw, 0)`、`v1.xy + (0, zw)`、`v1.zw` 四点采样 MSDF（`sBilinear`），取三通道 max/min 得边缘距离差 `r0.x`；按 `r0.x` 与 `outlineWidth` 算两段 smoothstep：一段为填充覆盖、一段为描边过渡；输出色 `= outlineColor + 过渡 × (fontColor − outlineColor)`，`o0.xyz = 混合色`，`o0.w = 填充覆盖 × 混合色 alpha × fontColor.w`。
- `mdsf_font_multiple`（多页 MSDF，中文等大字集用）：常量 112 字节，在上者基础上加 `filtering`（偏移 96）与六个纹理槽 `diffuseTexture1..6`（`t0..t5`，`sBilinear`）；顶点着色器多传 `v2.x`（图集页号）与 `v2.w`（页 UV 缩放）。像素着色器按 `v2.x` 选页：≥5→`t5`、≥4→`t4`、≥3→`t3`、≥2→`t2`、≥1→`t1`、否则 `t0`，`resinfo` 取该页尺寸，UV 乘页内缩放后四点采样，合成规则与 `mdsf_font` 同。`g_filtering == 0xffffffff` 时走与 `mdsf_font` 相同的单页分支。
- 依据：`evidence/shaders/font_{vs,ps}.txt`、`mdsf_font_{vs,ps}.txt`、`mdsf_font_multiple_{vs,ps}.txt`、`data/shader-reflection.tsv` 行 `font`/`mdsf_font`/`mdsf_font_multiple`。
- 边界：四个程序各自被哪一类控件/哪一档字体选用（与 FontIndex、图集页数、是否中文的对应）未闭合（[U]）。

### UI-21 视频播放与字幕｜已证（引擎 + 反射）
- 规则：视频帧以 `videoQuad`（每顶点 0x18 字节）几何提交。`VideoWebM` 程序对象画视频纹理：顶点着色器直通（`o0 = v0`、`o1 = v1`，无常量），像素着色器 `o0 = sample(g_Texture, sPoint)`，**alpha 强制置 1**（不透明覆盖）。`Video`（旧路径）同为直通顶点 + `sample` + alpha 置 1，无常量，程序名在二进制里出现在菜单枚举文本函数内（见下条）。
- `VideoSubtitleElement`（字幕元素）：常量 32 字节 `g_default_transform`、`g_Color`（偏移 16，四分量）；顶点着色器直通；像素着色器 `o0.xyz = g_Color.xyz`，`o0.w = sample(g_Texture, sBilinear).x * g_Color.w`——字幕用**单通道贴图 × 字色 alpha** 合成，字色来自 `g_Color`。
- 视频渲染器构造 `0x1035188c4`（1216 字节，由 `0x102f57cf8` 内尾跳 `0x103518f38` 调用）：对象首字段置 5；建 `VideoWebM` 程序对象（`+0x40`）；建两组 `videoQuad` 缓冲（`+0x10` 起两个缓冲对象，元素 0x18 字节，容量 0x18 条与 0x300 条）；建 `VideoSubtitleElement` 程序对象（`+0x48`）；取常量 `g_Texture` → `+0x68`、`g_Color` → `+0x70`；对象尺寸字段置 −1；第三入参非零时清 `byte[0x105708258]`，并读写 `[0x105708280]` 指向对象的 `+0x378` 字段决定是否走 `0x103518dc0`（分配 0x188 字节的视频数据对象）；第四入参偏移 0x18 字节为 1 时另建 0x48 字节对象并调 `0x1029a5e80`（尾跳 `0x1029a5958`）。
- **更正**：旧清单（`spec-inventory/INVENTORY.md` M40/M41）把 `0x1010b48e4` 记为「视频旧路径 Video 程序登记」；本机静态读为**下拉/枚举的显示文本选择函数**（字符串表 `Video / Extras / Support / Advanced / Debug / Controls / Mod Manager / News / Unspecified` 的 switch），不产生着色程序调用。`Video` 程序在二进制中**无直接调用方**（[U]）。
- 影片资源：`resources/_common/movies` 3 个文件（`aoeiide_titlevideo.webm`、`aoeiide_titlevideo.wmv`、`intro_feral.webm`）；`resources/en/campaign/movies` 18 个文件（`cm1..cm9` 各 `.webm` 与 `.wmv`）；其余语言目录的战役影片同构（见 §10 资源清点）。
- 边界：视频帧的纹理上传/解码器（WebM）、播放时钟与字幕文本来源、字幕元素的排版位置、`videoQuad` 两组缓冲各自的用途未闭合（[U]）。

### UI-22 界面配色表 UiColors.txt｜已证（引擎 + 数据）
- 规则：全局命名色表 `resources/_common/dat/UiColors.txt`（3,524 字节、120 行）由 `0x102a41d8c`（1840 字节）读入；唯一调用点 `0x102f4f768`（在界面初始化函数 `0x102f4f590` 内，该函数另引 `interface`、`uicolors`、`graphics`、`.webm`、`ScreenMainMenu`）。文件格式：首两行注释给出 `ColorTagName Red Green Blue Alpha (RBGA) - valid ranges from 0-255` 与 `ColorTagNames are hard-coded.`；其后每行「名称 R G B A」；空行忽略；共 **92 行颜色**；末尾两行不是颜色而是**调色板索引**（`Player1234PaletteIndices 21 37 241 243`、`Player5678PaletteIndices 251 117 133 85`，注释说明只用于聊天消息，对应 8 位玩家的经典游戏调色板索引 Blue 21 / Red 37 / Green 241 / Yellow 243 / Aqua 251 / Purple 117 / Grey 133 / Orange 85）。颜色名硬编码在程序里，文件与内置表必须逐项对上：程序把读入数与内置 `ColorPreset::NumColors` 比较，不符即报 `ERROR: sColor map with %zu entries mismatches ColorPreset::NumColors of %d. Did you add a new color definition but forgot to add it to sColor map?`；内置常量总数 **151**。
- 与 `widgetui/UIColors.json` 的分工：前者是全局命名色（对话文字、时间轴、血条、玩家色等按名取色）；后者是 `PresetColors`（`ScoreInfoText` 一组）+ `ColorTables` 9 组玩家色（Blue/Red/Green/Yellow/Aqua/Purple/Grey/Orange/White，每组 8 键：Text、TextOutline、Icons、HealthBar、TimelineDark、TimelineLight、MiniMap 等，共 72 键），供控件材质按玩家色索引。
- 边界：文件 92 行颜色与程序内置 151 个颜色名的差额来源（程序另有内置定义或由其它路径注册）未闭合（[U]）。

### UI-23 HUD 构造器装载的两张数据表（TileEdge.Dat、STemplet.dat）｜已证（引擎 + 数据）
- 规则：HUD 对象构造器 `0x103312f0c` 在构造时装载两张表：`0x103313254` 调 `0x1033134e4`（0x564 字节）读 `TileEdge.Dat`（209,287 字节）：读入后分配 `0x12920 + 长度` 字节，把文件头与表挂在对象 `+0x290`，并把表内偏移换成指针写回对象 `+0x88` 起 8 个 64 位指针；`0x1033132b8` 调 `0x103313a48`（0x3d8 字节）读 `STemplet.dat`（7,208 字节）：读出 **17 个指针**挂到全局 `0x1059ef1d8`，再分配 112 字节对象写同一全局。构造器同时把 `+0x230/+0x248/+0x250` 等清零、`+0x718` 置 −1。
- 数据形态：`TileEdge.Dat` 头为两组 32 位偏移表；`STemplet.dat` 头 12 字节 `0x1a4 0x61 0x31`，随后 16 位成对递减值。
- 边界：17 项模板与 8 张表各自的语义（模板编号→控件/图形映射）未命名，归界面线下一轮静态回溯（[U]）。

### UI-24 三份打包数据（FlatBuffers）｜已证（引擎）
- `resources/_common/dat/InterfaceData.pbin`（16 字节）读 `0x103bf2afc`（调用 `0x103bf2aac`，在 `0x103bf2a68` 内）；`CampaignData.pbin`（13,532 字节）读 `0x103bf2d34`（调用 `0x103bf2ce4`，在 `0x103bf2ca0` 内）；`EntitlementData.pbin`（20,612 字节）读 `0x103bf2868`（4 个调用点 `0x103bf2818`/`0x103bf31a0`/`0x103bf34ec`/`0x103bf369c`）。三者参照 RTTI 类型名 `FbsSchema::InterfaceDataT`/`CampaignDataT`/`EntitlementDataT`，属 FlatBuffers 打包数据。
- 用途：界面与权益数据，非画面渲染规则；本册只登记读取入口与调用方，字段语义未展开（[U]）。

### UI-25 界面资源清点（补充 UI-01）｜已证（数据）
- `resources/_common/drs/interface`：304 个文件、40,906,691 字节，`.bina` 134 个 + `.slp` 170 个（旧界面位图与动画表）；读取方未逐一闭合（[U]）。
- `resources/_common/cursors`：60 个 `.cur`、423,816 字节，大小两档（32×32、48×48）。
- `resources/_common/fonts`：51 个文件，`.box` 3、`.dds` 14、`.fnt` 1、`.png` 13、`.ttf` 18、`.txt` 2；含 `combined`（6 页 2048² 的 DDS/PNG 图集 + box/txt，中文字形）、`combined_sansserif`（6 页）、`georgia_european`（box + 1 页）、`basic_bold_16.fnt/.dds`（位图字模，对应 `font` 程序路径）与 18 个 TTF。
- `resources/_common/movies`：3 个文件；`resources/en/campaign/movies`：18 个（`cm1..cm9` 的 webm 与 wmv）。
- `resources/_common/wpfg`：2,960 个文件、1,208,923,586 字节（png 2631、xaml 231、dds 28、ttf 24、jpg 22、dx11 10、ps 10、txt 4），设置/大厅/发布页前端资源。
- `widgetui/textures`：7,397 个文件、3,533,263,239 字节（png 5537、dds 1652、jpg 206、ps1 2）；`widgetui` 根 134 个（json 132、ps1 2）；`widgetui/templates` 1 个。
- 依据：`data/resource-stats.tsv`、`data/resource-tree.tsv` 与安装目录直读。

---

## 5. 界面在渲染管线中的五个提交点（与 spec-flow 对齐）

> 本节为对 lead 交叉更正（m00702）的落实：**界面不是「不进后处理链」**。合成前两批画进世界颜色表 SceneRGB（`r+0x698`），随后被合成段采样；只有最终拷贝之后的三批不受雾、色彩、抗锯齿与泛光影响。

| 次序 | 调用点 | 函数 | 写进 | 内容 | 计数清零点 |
|---|---|---|---|---|---|
| 帧内·世界之后·合成之前（I） | `0x1029164c4(hud)`（thunk 取 `[0x105695e20]` 后尾跳 `0x1029164d4`） | 持久覆盖层 | SceneRGB | 顶点缓冲 `[hud+0x7d0]`、计数 `[hud+0x7b4]`、着色程序 `[hud+0x7d8]`=**HUDStatusBars（第二个同名对象）** | 画完立即 |
| 帧内·合成之前（J） | `0x102915eb4(hud,2,0)` → `0x102915f38` | 待画批次两组 | SceneRGB | 计数 `[hud+0x1b8]`/`[hud+0x1bc]`，顶点 `[hud+0x1e0]`/`[hud+0x1e8]`，索引 `[hud+0x1f0]`/`[hud+0x1f8]`，着色程序 `[hud+0x20]`=**HUDTerrainWires**，常量 `[hud+8]`=RGB 表宽高、纹理 `[r+0x6a8]`，各 6×([cnt]>>2) 顶点 | 画完清 `+0x1b8`/`+0x1bc` |
| 拷贝之后（R1） | `0x102915eb4(hud,3,源)` → `0x10291612c` | 线框/线批次 | 当前最终目标 | 计数 `[hud+0x1c0]`，顶点 `[hud+0x200]`，索引 `[hud+0x208]`，着色程序 `[hud+0x28]`=**HUDOverlayWires**，常量 `[hud]`=视口宽高（float），纹理 `[r+0x6a8]` | 画完清 `+0x1c0` |
| 拷贝之后（R2） | `0x102916350` → `0x102916398` | 顶点批次 | 当前最终目标 | 若 `[hud+0x198]≠0`：先把写入量封档（`0x103444130([hud+0x1a8],[hud+0x1a0],[hud+0x198])`），再绑 `[hud+0x1a8]`/`[hud+0x1b0]`、着色程序 `[hud+0x18]`=**HUDStatusBars**、纹理 `[r+0x6a8]`，6×([0x198]>>2) | 画完清 `+0x198` |
| 拷贝之后（R3） | `0x102916240(hud)` | 文字/小部件块落盘 | 不直接画像素 | 44 组，锁定映射缓冲后逐条拷贝 0x30→0x28 字节并提交；本步只把数据写入映射缓冲并提交，真正的绘制由软件端/后续阶段消费 | 成功清 `+0x210` |

- 此外，帧内 M、O 两处由**粒子系统对象** `[0x105695e48]` 提交（`0x102931194(obj,0/1)`，两组索引 `+0xd0+idx*0x18`、顶点 `+0x88/+0x90`、着色程序 `+0x190`）。**第三轮已改判**：该对象不是界面线框，而是**粒子发射器管理器**（见 UI-28）。它画到「当时绑定的目标」：世界开且 AA 未跑时进 Scene/最终目标，AA 跑后绑定 AntiAlias 表。
- 帧开始前的封档：`0x10290c570(r)` 在呈现计数变化时调 `0x10291645c(hud)`，对四处（`+0x1e0/+0x1c8/+0x1b8` → `+0x1e8/+0x1d0/+0x1bc`、`+0x200/+0x1b8/…`、`+0x7d0/+0x7b8/+0x7b4`）各调 `0x103444130` 封档上一帧攒下的几何。
- 依据：`r52-spec-flow/PIPELINE.md` §3.10、§4；`evidence/hud-102915eb4.txt`、`fn-10291612c.txt`、`task2-hud240.txt`。

---

## 6. 对局中常驻界面（HUD），沿用旧终版并逐条保留

以下规则见 `work/p1-spec/p1-hud/SPEC-FINAL.md`（HUD-F-01-01 … HUD-F-11-05），本册全部收录为现行规则，编号不变，证据等级按旧终版标注（数据/反汇编/实拍）。要点复录如下，明细以旧终版与 `REPLAY-CONTROLS-FINAL.md` 为准：

- **坐标与缩放**（HUD-F-01-01..03）：设计空间 3840×2160；1080p 实测倍率 ×0.5；绝对坐标 = 锚点×0.5 + 所属底栏原点（左底栏 (0,873)，右底栏设计 x=516→屏 258，非 JSON 字面 358）。非 1080p、非默认档位未验证。
- **顶栏资源与人口**（HUD-F-02-01..07，resourcepanel.json）：底板 CivAsiaResourcePanel 875×138；五图标 42×42 位于 (7.5,7.5)…(406.5,7.5)；主数值 Font0/34 白 → 17px；Workers 小数字 Font0/32 描边 0.05 黑偏 (16,55)；人口闪烁 PopulationFlash 140×72；Idle 按钮 70×70；AgeUp 141×122、AgeBar ProgressBar 378×52 拉伸、AgeTextLabel Font2/44 四时代串。
- **世界计时与观战信息**（HUD-F-03-01..03，worldtimerpanel.json）：WorldTimer TopLeft(1700,0)；标签 Font3/40 白 描边白；SpectatorsIcon/SpectatorsLabel/GameIDLabel 仅观战或编号出现。
- **上方菜单**（HUD-F-04-01..03，menupanel.json）：CivAsiaMenuPanel 756×276；Techtree 104×104 中心 (166,56)；其余 64×64 中心 x=325/413/500/586/673；文明圆徽 `menu-civ-ico` 无 JSON 依据。
- **小地图**（HUD-F-05-01..03，mappanel.json）：底板 430×206.5；MapView 720×400 中心 (472,216)；图像区 {20,20,696,375}；四功能键 69×69 → 34.5×34.5。
- **通知横幅与事件/聊天框**（HUD-F-06-01..02，notificationpanel.json）：GameNotificationPanel 520×100 @ (1140,110)；event 600×250、chat 600×500、MultiColorTextBox Font3/40 linesize 40 autoscroll。
- **分数榜**（HUD-F-07-01..08，scorepanel.json + 引擎 `0x103636160`）：见 §4 UI-14；行高 max(0.1×s9,3.0)、行间距 max(0.06×s9,2.0)、s9=24@1080p。
- **底部操作栏**（HUD-F-08-01..11，commandpanel.json）：CommandPanel BottomLeft(0,2159) 2246×413；BackgroundRight 设计 x=516；选中卡与四张统计表（`ScoreStatsAnchor`…）；表行距 = 2×linespacer + linesize（`0x102ab164c`）→16.5px；列中心 538/615/692/769/846。
- **回放控件十四个子控件**（HUD-F-09-01..06，replaybuttons.json 与 `REPLAY-CONTROLS-FINAL.md` 第一节）：14 子控件 = 13 Button/CheckBox + 1 DropDown；ClickSound `?button_ui`；七项须替换的材质/拆分键清单见旧终版。
- **皮肤、时代盾与文明**（HUD-F-10-01..04）：见 §3 UI-11/UI-12。
- **装饰条、字体、颜色、文本**（HUD-F-11-01..05）：blanktoppanel/CivAsiaTopbar 1920×54、blankbottompanel/CivAsiaBottombar 1920×73；字号=PointSize×0.5；九宫格 Surround；UIColors.json ColorTables 九组；R19_RTCOL 为拟合取样，不得进正式版。

> 本册新增与旧 HUD 终版的差异：旧终版未给「HUD 对象缓冲与批次」的偏移，本册在 §5 用 spec-flow 的已证偏移补齐；其余结论本轮未逐条复核，保留旧等级。

**旧终版 56 条编号逐条收录清单**（全部按原编号保留，正文见 `work/p1-spec/p1-hud/SPEC-FINAL.md` §1）：坐标与缩放 HUD-F-01-01、HUD-F-01-02、HUD-F-01-03；顶栏资源与人口 HUD-F-02-01、HUD-F-02-02、HUD-F-02-03、HUD-F-02-04、HUD-F-02-05、HUD-F-02-06、HUD-F-02-07；世界计时与观战 HUD-F-03-01、HUD-F-03-02、HUD-F-03-03；上方菜单 HUD-F-04-01、HUD-F-04-02、HUD-F-04-03；小地图 HUD-F-05-01、HUD-F-05-02、HUD-F-05-03；通知与聊天 HUD-F-06-01、HUD-F-06-02、HUD-F-06-03；分数榜 HUD-F-07-01、HUD-F-07-02、HUD-F-07-03、HUD-F-07-04、HUD-F-07-05、HUD-F-07-06、HUD-F-07-07、HUD-F-07-08；底部操作栏与四张统计表 HUD-F-08-01、HUD-F-08-02、HUD-F-08-03、HUD-F-08-04、HUD-F-08-05、HUD-F-08-06、HUD-F-08-07、HUD-F-08-08、HUD-F-08-09、HUD-F-08-10、HUD-F-08-11；回放控件十四个子控件 HUD-F-09-01、HUD-F-09-02、HUD-F-09-03、HUD-F-09-04、HUD-F-09-05、HUD-F-09-06；皮肤、时代盾与文明 HUD-F-10-01、HUD-F-10-02、HUD-F-10-03、HUD-F-10-04；装饰条、字体、颜色、文本 HUD-F-11-01、HUD-F-11-02、HUD-F-11-03、HUD-F-11-04、HUD-F-11-05。

**本机静态复核程度**：对旧终版中出现过的可执行地址对照本机函数起点表，HUD 终版 10 处仅 2 处在本机地址空间命中，菜单终版 21/30、叠加层 3/4 命中——旧终版记的是 Windows 版地址，**不能在本机按地址逐条复证**；分数榜绘制函数 `0x103636160` 本机同址命中，故 HUD-F-07-02..08 的指令级依据有效。其余 HUD 规则保留旧「数据 / 反汇编 / 实拍」等级，标注「未在本机指令级复验」。旧终版 §2 的 9 条更正（分数榜旧行高 0.2×s9 与 0.03×s9 等）仍作废，不得引用。

---

## 7. 外围菜单、结算与统计页面（沿用旧 `p1-menus/SPEC-FINAL.md`）

- **MEN-08（局内主菜单按钮由重建函数按谓词构造）**：`0x1035893a8` 每次刷新先摘掉 `this+0x1c8` 的 13 个旧按钮并销毁，再按谓词从表 A（`0x1059f1258`，步长 0x30，13 项）选下标，经构造器 `0x103589ec8` 建新控件写回。七项实拍对应：退出当前游戏=0（无条件）、统计=2（obj+0x88≠0 或 A+0x89≠0 或 `0x1033888d4()≠0`）、加载游戏=5（`0x102ca2854()`、global+0xd98、obj+0x24==0 组合）、使用 CA 旁观=独立控件 `Background/ButtonSpectateCA`（setter `0x10358a904`，条件未找到）、选项=7（无条件）、重新开始=9（`byte[A+0x91]==0 且 obj+0x24!=1`）、取消=10（无条件）。其余下标（投降、邀请、暂停/恢复、保存、章节、保存并退出）条件见旧终版 §2。
- **MEN-18（统计时间表页自绘画布）**：见 §4 UI-15。
- **MEN-19 / MEN-20（统计页逐列取值器 `0x10334fdb4` 与研究百分比）**：取值索引（军事 0/0x29/1/0x2a/0xa/3；经济 0x25..0x28/0x1c/0x2c/0x20；科技 7/0x11/研究百分比/时代时间；社会 12 或 34、0xd、0x1b、5、0x16）已证；研究百分比 = trunc(100×已完成研究数÷C)，C=`0x103228ee0(player+0x6a0)`，C<1 用占位符；C 的谓词未化简（数据等价 C=B−6），不得当逐字段规范。概览五桶与汇总取值器 `0x10334fd28` 消费端未闭环。
- **MEN-22（选项屏）**：`screenoptions.json` 41 节点、9 OptionsPanel、122 选项条目；类型 65 复选、24 下拉、19 滑杆、14 标题；71 条坐标已推（设计画布 3840×2160），51 条未定；壳层 31 个材质名均有定义；JSON 与 XAML 两套几何，PC 以 XAML 模板为当前；热键页 27 控件由 XAML，坐标未定。
- 旧终版其余数据层结论（主菜单/统计页/选项屏贴图：102 材质串，101 有定义，唯一未定义是占位 None，源缺失 0）沿用。

---

## 8. 状态标记与叠加层（沿用旧 `p1-overlays/SPEC-FINAL.md`，OV-01..13）

- **OV-01 血条显示条件**：设置键 0x50 值 M∈{0,1,2,3}、敌我关系 rel、实体位域 flag、受伤显示窗口共同决定；M=0 不画；M=1 只走选中/本体一路；M=2（默认）己方与盟友受损时、敌方受伤时显示；M=3（总是）己方与盟友始终显示、敌方受伤窗口内显示；rel=0xF 视为不可见。真值表见旧 `FOURTH.md` §2。
- **OV-02 绘制介质**：屏幕空间顶点叠加，着色程序 `HUDStatusBars` 只做顶点色直通（`mov o0,v1`），每条由外框、内芯、按生命比例填充三段四顶点组成。
- **OV-03 几何**：条矩形取实体两组字段之一（M==3 用 `[e+0x5c]/[e+0x54]/[e+0x58]`，其余用 `[e+0x108]/[e+0x100]/[e+0x104]`），经四次 `0x102fb16a4` 投影与界面缩放 `0x102ca1954`/`0x102ca2680` 得 1/32 与 1/4 像素固定点厚度，乘界面放大系数 `[设置+0x16c]` 提交。
- **OV-04 颜色**：填充与底槽取实体字段 `[e+0x638]`、`[e+0x63c]`（256 项运行时颜色表索引），外框透明。
- **OV-05 受击闪条**：`[x19+0x198]∈[0,100]` 且选中/本体一路为真时，在主条右端画比例为其值×0.01 的条，颜色索引 `[0x104d38000+0x160]`，宽 `w28+0xf`、高 `w26+0xe`；受伤显示窗口约 3000 单位（3 秒），字段 `[x19+0x250/0x254/0x258/0x25c]`。
- **OV-06 选中反馈**：原版有独立选中绘制函数（`display_object_selection`、`draw_multi_object_outline`、`draw_object_outline`），几何与触发未恢复（待证）。
- **OV-07 遮挡描边像素公式**：`SpritesSLD_ps` 在 passID==2 时，元数据 2 位编码 ∈{0,2} 且描边模式放行时，取四个对角邻点 alpha≥0.5 的计数，0<count<4 则输出 `OutlineColors[owner]`。
- **OV-08 触发**：`OUTLINE_STATE` 是 `RGE_Sprites::draw` 与 `cacheOutlineState` 的形参，调用者与 DAT `occlusion_mode` 语义未闭合。
- **OV-09 受损层**：`passID==1` 按顶点属性 `v2.x` 受损强度三段权重采样受损图集三通道，加权 clamp 到 0.65 后乘色变暗。
- **OV-10**：受损强度写入者未定位；建筑受损火焰来自 DAT `damageSprites`（25%/50%/75% 三档），触发待证。
- **OV-11**：废墟是独立 `_rubble_` 精灵（drawLevel 6），`_destruction_` 为 drawLevel 20。
- **OV-12/13**：原版 `DoDrawRangeIndicator`、`SetGatherPointForSelected` 存在但体与几何未恢复；CA overlay 顺序 HealthBar → SelectionOutline → ConversionHint → RangeCircle → GatherPoint（仅参考）。
- **OV-01..OV-13 逐条编号**：OV-01、OV-02、OV-03、OV-04、OV-05、OV-06、OV-07、OV-08、OV-09、OV-10、OV-11、OV-12、OV-13（前者为原编号，未增删）。OV-02 的程序（`HUDStatusBars`）常量与顶点着色器已在 §4 UI-19 补全；界面侧另两条线（`HUDOverlayWires`、`HUDTerrainWires`）与 `HUDIcons`、`MouseIcon` 同在 UI-18/UI-19 补齐。

---

## 9. 未闭合项：文字块 44 组与写入侧归属（[U]）

- **渲染侧已证**（spec-flow）：`0x102916240(hud)` 加锁 `hud+0xa10` → 判 `[hud+0x210]` 非零且映射 `[hud+0x218]` 成功（`0x103443f54` 返回非 0）→ 遍历 **44 组**（`w23=0x2c`），每组一对起止指针在 `hud+0x230+i*0x18` 的 `[i]`、`[i+8]`，每条记录 **0x30 字节**，项数 = 差值/0x30（`>>5` 乘魔数 `0x3333333333333334` 取高位）；把项数累加写 `hud+0x648+i*8`；累计超 `0x400` 时该组项数清零并把起止指针归位为原首，不拷；未超限逐组把记录拷进映射缓冲（`0x103dc415c`，目标偏移 = 累计数×0x28）；遍历完调 `0x1034440dc` 提交，清 `[hud+0x210]`；解锁 `0x103dc2950`。
- **写入侧排查结果（本轮新增，未闭合）**：
  1. 全指令扫描 `0x1028f0000–0x102b10000` 与 `0x103400000–0x103e00000` 中 `0x228..0x7a0` 范围的 `str/stp/stur` 写入：HUD 对象（`0x105695e38`）仅 10 个函数引用，其中与 +0x230..+0x650 组相关的是构造器 `0x103312f0c`（清零 `+0x230/+0x248/+0x250..`，并 `mov w8,#-1; str w8,[x19,#0x718]`）与每帧 HUD 函数 `0x102912148`（8208 字节）。`0x102912148` 对 `+0x228..+0x650` 的写入是 `add xN, x0, #imm` 后调内存管理函数（0x300 等容量常数），不是单条 `str` 直接写组内指针。其余 `str`/`stp` 扫描命中的大量 `+0x228..0x7a0` 写者（如 0x102a0b0a4、0x102a0156c、0x102a19214、0x10363e414、0x103997bd8 等）按读写偏移语义判断是各自对象成员，不是 HUD 组数组。
  2. 唯一形态吻合「成组起止指针位于 +0x230+i*0x18、每组 0x30 字节项」的写者是 `0x102912148` 内的缓冲扩容路径（例：`+0x7e0/+0x7e8/+0x7f0` 容量 0x300；`+0x7f8/+0x800/+0x808` 容量 0xc0；`+0x810/…` 容量 0x240；`+0x828/…` 容量 0x440 …），它们与 `+0x230` 起 44 组不是同一批缓冲。44 组各自对应的界面元素分类（例如「哪一组是文字、哪一组是小部件」）未在数据或函数名中找到显式映射。
  3. 已排除：文字块不是由 widgetui 之外某个单独 UI 模块提交，因为 `[0x105695e38]` 的所有引用者都在 HUD/渲染代码（10 个函数）。文字块的具体写入者推测在 `0x1029165e4` 族（408 字节，被 `0x1029124bc` 等 6 处调用）与 `0x102912148` 内部，需要下一轮从 `+0x230` 的写者逐指令回溯（构造器之后、首个组指针赋值点）。
- **交付给 spec-flow 的答复**：44 组的「语义与写入方」本轮**未能**闭合到逐组命名；已确认渲染侧遍历算法、组数、记录长、上限无误，且写入侧不在 widgetui 解析器层。建议在总册中把 44 组标为「渲染侧已证、写入侧归 HUD 帧函数内部（未逐组命名）」。

---

## 10. 完整性核对表

| 对象 | 数量 | 本册位置 | 状态 |
|---|---|---|---|
| `widgetui/*.json` 文件 | 132（解析 132、错误 0） | UI-01 | 已全量清点 |
| 控件节点 | 11,204 | UI-01 / UI-02 | 已按类计数 |
| 控件 `Type` | 35 | UI-02 | 已列 |
| JSON 键名 | 4,352 | UI-01 / UI-05 | 已全量清点 |
| 解析器 | 34 | UI-03 | 已列（2 个地址待补） |
| 控件类虚表 | 121 条带名 vtable，其中 22 个控件类 | UI-04 | 已列 |
| 对齐枚举 | 1..9 | UI-06 | 已证 |
| 布局函数 | ViewPort 0x102a713a8、对齐 0x102a9028c、0x102a6a760、0x102a6a6e0、运行时位置 0x102a836b0、裁剪 0x103554328 | UI-06..09 | 已证 |
| 状态/材质 | StateMaterials 等 9 键、UserState%d | UI-10 | 已证 |
| 皮肤 | 16 套 ×21 图集 + 12 盾 | UI-11 | 已证（引擎 + 数据）；拼接点已闭合 |
| 文本链 | 0x102a9e04c / 0x102a9de9c / 0x102aa4394 / 0x102aa3ff0 | UI-13 | 已证 |
| 自绘控件 | 分数榜 0x103636160、时间表 0x10380f468 | UI-14/15 | 已证 |
| HUD 五个提交点 | 2 合成前 + 3 拷贝后 + 线框对象 | §5 | 渲染侧已证 |
| HUD 面板规则 | HUD-F-01..11 | §6 | 沿用旧终版 |
| 菜单/统计/选项 | MEN-08/18/19/20/22 | §7 | 沿用旧终版 |
| 叠加层 | OV-01..13 | §8 | 沿用旧终版 |
| 文字块 44 组 | 44 组 / 0x30 / 上限 0x400 | §9 | 渲染侧已证；写入侧未闭合 |
| 控件着色程序 | `widgetui`（入口 `0x103441d14`，常量 3） | §4 UI-17 | 已证（引擎+反射） |
| 图标与光标程序 | `HUDIcons`、`MouseIcon`（常量 1 / 5） | §4 UI-18 | 已证（反射）；调用方未定位 |
| HUD 叠加线程序 | `HUDOverlayWires`、`HUDTerrainWires`、`HUDStatusBars` | §4 UI-19、§8 OV-02 | 已证（引擎+反射） |
| 文字着色程序 | `font`、`mdsf_font`、`mdsf_font_multiple`（入口 `0x102aa27a0`） | §4 UI-20 | 已证（引擎+反射） |
| 视频与字幕 | `Video`、`VideoWebM`、`VideoSubtitleElement`（构造 `0x1035188c4`） | §4 UI-21 | 已证（引擎+反射）；`0x1010b48e4` 非入口 |
| 界面配色表 | `UiColors.txt`（读 `0x102a41d8c`，92 色 + 2 行调色板索引，内置 151） | §4 UI-22 | 已证（引擎+数据）；差额未闭合 |
| HUD 构造器数据表 | `TileEdge.Dat`（`0x1033134e4`）、`STemplet.dat`（`0x103313a48`） | §4 UI-23 | 已证（引擎+数据）；语义未命名 |
| 打包数据 | `InterfaceData.pbin`、`CampaignData.pbin`、`EntitlementData.pbin` | §4 UI-24 | 已证（引擎）；非渲染 |
| 资源清点 | `drs/interface` 304、`cursors` 60、`fonts` 51、`movies` 3+18、`wpfg` 2960、`widgetui/textures` 7397 | §4 UI-25 | 已证（数据） |
| 旧终版覆盖 | HUD-F 56 条逐条列出、MEN 5 条、OV-13 条 | §6/§7/§8 | 已逐条编号；本机复核程度见 §6 末 |

---

## 11. 与旧分册及旧终版的更正

1. **「界面不进后处理链」只在最终拷贝之后成立**。合成前的持久覆盖层与待画批次写入 SceneRGB（`r+0x698`）并被合成采样；世界分册原「世界后处理」两次调用（`0x1029164c4`、`0x102915eb4`）实为界面批次提交。以 §5 为准。
2. 旧 p1-hud 终版把 `hud_style` 拼接点列为未解；**第三轮已闭合**：材质名由 `hud_style` 前缀 + 固定后缀（面板五种、底栏、CivEmblem、时代盾 `Shield<时代>` + Active/Hover/Normal）在消息回调里直接拷贝拼出（UI-11）。
3. 旧 p1-hud 终版 `HUD-F-07-06`/`HUD-F-08-10` 等未解项保持原状态；R47/R48 后续结论（运行时位置 `+0x38/+0x3c`、`+0x464` 系笔误为 `+0x1d0`）已在 UI-07 合并，旧记录中的错误地址不再引用。
4. 旧 p1-menus `MEN-20` 的 C 谓词仍为数据等价，本册沿用「不得当逐字段规范」的定性。

---

## 12. 已证 / 未证边界与下一步

**已证**：数据面全量（132 文件、11204 节点、35 类型、4352 键、34 解析器）；对齐换算与布局字段；状态/材质键；文本测量与绘制入口；分数榜与时间表自绘；HUD 五处提交的渲染侧批次划分与缓冲偏移；HUD/MEN/OV 旧终版保留规则。

**未证（[U]）**：
1. 文字块 44 组逐组语义与写入函数（§9）。
2. ~~线框对象 `[0x105695e48]` 的构造方与两个索引组语义~~ **第三轮闭合（改判）**：该对象是粒子系统（ParticleManager），构造方 `0x10292ca80`、程序 `Particles_Default`；非界面对象（UI-28）。
3. ~~`hud_style` → 材质名前缀拼接点；五套特殊时代名的中文串~~ **第三轮闭合**（UI-11、UI-12）：拼接点 `0x103553e08`（面板名、CivEmblem）、`0x103542c18`（Bottombar）、`0x10362b814`（时代盾名）；特殊时代名中文串 407084–407087 在 `zh/key-value-paphos-strings-utf8.txt`。
4. `Clipped`（xclip）在绘制期的像素裁切作用点。
5. 非 1080p / 非默认界面缩放档位的坐标规则。
6. FontIndex → 字体文件绑定（三个候选串 `combined`、`basic_bold_16`、`combined_sansserif`）。
7. 分数榜 s9 赋值来源、行色来源、"Icon" 替换规则、玩家数上限函数、暗底 4px 差。
8. 时间表页统计链写入方、采样步长、两套颜色用途、事件类型一一对应。
9. 回放按钮 Disabled/StateGroupActive 时机、档速倍率、提示词义。
10. 选项屏热键页坐标、51 条未定条目；概览五桶与汇总取值器消费端。
11. `使用 CA 旁观` 显示条件；主菜单状态字段业务名。
12. 叠加层：描边触发、受损强度写入者、射程圈/集结点/选中轮廓几何、颜色表来源。
13. 界面着色程序：`HUDIcons`/`MouseIcon`/`Video` 三个程序无调用方；~~三条 HUD 线与 §5 批次未分离~~ **第三轮已闭合**（UI-19）：`HUDTerrainWires`→J 待画批次、`HUDOverlayWires`→R1 线批次、`HUDStatusBars`→R2 顶点批次（`[hud+0x18]`）与 I 持久覆盖层（`[hud+0x7d8]` 第二个同名对象），均以 `0x102912148` 内程序构造与各绘制函数的 `ldr [x20,#…]` 相配为据。
14. 视频：WebM 解码与纹理上传、播放时钟、字幕文本来源与排版位置、`videoQuad` 两组缓冲用途；`VideoSubtitleElement` 的 `g_Color` 写入方。
15. `widgetui` 九宫格边距字段（`v4/v5`）与 `g_FilterEnable` 的控件侧赋值点；`mdsf_font_multiple` 选页字段 `v2.x` 的赋值点。
16. `UiColors.txt` 92 色与内置 151 色的差额；`TileEdge.Dat` 8 张表与 `STemplet.dat` 17 项的语义命名；`InterfaceData.pbin` 字段。

**下一步（规范阶段内，需用户确认后进入实现）**：从 `0x102912148` 对 `+0x230` 组指针的写入点回溯闭合 44 组语义；补齐 `HUDIcons`/`MouseIcon`/`Video` 调用方与 Video 族；`widgetui` 九宫格边距与 FilterEnable；UiColors 余 12 名、TileEdge/STemplet 语义。全部保持只读静态分析，不启动游戏、不做实机对照。

**证据索引（第二轮补入）**：`evidence/shaders/`（24 个文件：`widgetui`、`HUDIcons`、`HUDOverlayWires`、`HUDTerrainWires`、`HUDStatusBars`、`MouseIcon`、`font`、`mdsf_font`、`mdsf_font_multiple`、`Video`、`VideoWebM`、`VideoSubtitleElement` 各 `_vs`/`_ps` 反编译）、`work/r52/spec-inventory/data/shader-reflection.tsv` 与 `shader-files.tsv`、`work/r52/spec-inventory/DATA-TABLES.md`、`work/r52/spec-inventory/data/resource-stats.tsv`；源资源为安装目录 `AgeOfEmpires2Data/resources/_common/`。**证据索引**：`data/widgetui-json-inventory.json`、`data/parser-strings.json`、`evidence/widget_classes.txt`、`evidence/disasm_103636160.txt`、`evidence/uistrings_104188000.txt`、`evidence/uistrings_widget_kw.txt`；`scripts/`（aoe.py、ui.py、dis2.py、q.py、callers.py、refs.pkl、callgraph.pkl、vtables.pkl、vtable_names.pkl、parsers.pkl、fn_str_widgetui.pkl、scanrefs.py）；`notes/`（检索记录）。

### 12.1 第三轮补写·开工探查记录（2026-12-29 08:55 CST）

> 本轮从头补写（前一任未留文字）。按 lead 清单逐条给出「已试路径（截至第二轮）」与「本轮下一步」，每条闭环后在本节回填状态。所有路径均为只读静态分析，二进制为本机 Mac 版。

| 编号 | 未闭合项（§12 [U] 序号） | 已试路径（前两轮） | 本轮下一步 | 状态 |
|---|---|---|---|---|
| P1 | [U]13 三程序 `HUDIcons`/`MouseIcon`/`HUDOverlayWires`/`HUDTerrainWires`/`HUDStatusBars` 调用方与 §5 批次 | `shaderrefs.py` 全 text 扫 adrp+add 对程序名串与 `_ps/_vs` 串；程序名在反射表里只在 `0x103441d14` 族附近被引用；三条 HUD 线的程序串引用落在 `0x102912148` 内 | 扫程序对象 `+0x18/+0x20/+0x28/+0x7d8` 三处绑定的来源；用 adrp+add 全量扫五个名字，列全部命中地址并归函数；`0x103441d14` 内绘制分支逐指令归属三个线程序 | **部分闭合**：三条 HUD 线批次已闭合（UI-26）；`HUDIcons`/`MouseIcon` 仍开放 |
| P2 | [U]13 `Video`/`VideoWebM`/`VideoSubtitleElement` 调用方或绑定路径 | 反射常量与 `0x1035188c4` 构造已读；`0x1010b48e4` 已更正为显示文本 switch，非登记入口 | 以名字串（`VideoWebM`、`VideoSubtitleElement`、`videoQuad`）全量 adrp 扫描；查常量页并查 `Video_ps` 纹理采样常量地址的 ldr 引用；`videoQuad` 两组缓冲的两处 `g_Texture` 常量对照 | 开工 |
| P3 | [U]14 WebM 解码/播放时钟/字幕文本与排版；`videoQuad` 两组缓冲用途；`g_Color` 写入方 | 仅反射与构造；着色器已反编译 | 读 `VideoWebM_ps/vs` 全文确认两组 UV/裁剪与时钟 uniform；在 `0x1035188c4` 族内以常量（`g_Color`、`g_Texture`）偏移倒找写入点 | 开工 |
| P4 | [U]15 `widgetui` 九宫格边距字段 `v4/v5` 与 `g_FilterEnable` 写入方 | `0x103441d14` 入口与常量已记；`g_FilterEnable/g_ColorOnly/g_Texture` 三路径判据已列反汇编 | 在 `0x103441d14` 内以 `cbz/cmp` 对三常量的分支定位三路径判据；从 `widgetui_vs` 顶点属性 `v2..v5` 倒找 `0x103441d14` 的 uniform 写入（STR 槽位） | 开工 |
| P5 | [U]16 `UiColors.txt` 92 色 vs 内置 151 色 | 已写 UI-22 | 读常量表、逐色比对 | **部分闭合**：92 非注释行 = 90 色 + 2 索引；串区 120 色名 + 栈上拼名 19（并集 139），距 151 差 12（UI-27） |
| P6 | [U]16 `TileEdge.Dat` 8 张表与 `STemplet.dat` 17 项语义 | 装载函数 `0x1033134e4`/`0x103313a48` 与存放位置已记 UI-23 | 读装载函数内各表指针写入偏移；对 8 张表看后续读取方（偏移引用）判语义；STemplet 17 项以数据文件逐项读内容+串名 | 开工 |
| P7 | [U]16 `InterfaceData.pbin` 字段 | 三份 `.pbin` 的 FlatBuffers 入口已记 UI-24 | 以静态读 pbin 文件 + FlatBuffers 结构（vtable）逐字段列名，对照读取方 | 开工 |
| P8 | 线框对象 `[0x105695e48]` 构造方 | 已写 UI-28 | xref 全局 `0x105695e48` → 写入点 `0x10292ca80`；上下文含 ParticleManager 串 | **闭合（改判为粒子系统，非界面）** |
| P9 | `hud_style` 拼接点 | UI-11 已证 `hud_style` 取自数据并在材质名前拼接的候选 | 在 `0x102a6dbf4` 与 `0x102a6a760` 族搜 `hud_style` 串引用及 sprintf/strcat 调用；若无，则查 `hud_style` 键值在运行时读取处的消费方 | **闭合**：`0x103553e08` 面板名 + CivEmblem、`0x103542c18` Bottombar、`0x10362b814` 时代盾（UI-11）；五套特殊时代名中文串已找到（UI-12） |
| P10 | `FontIndex` → 字体文件绑定 | 三个候选串 `combined`、`basic_bold_16`、`combined_sansserif`；字号公式已证 | 从 `FontIndex` 字段名在 ui.json（`widgetui` 键）中查读取键名字符串；再查字体装载函数对 `fonts/` 的串引用（`.ttf`/`.otf`/字体清单） | 开工 |
| P11 | `Clipped`（xclip `0x103554328`）像素作用点 | 只证到计算；`Clipped` 键面已抄 | 在 `0x103554328` 的返回/写入偏移之后找读取该 flag 的绘制函数分支（cmp/test）；查 `0x103554328` 写入的字段偏移，再 sca 全 text 对该偏移的 ldr | 开工 |
| P12 | 旧终版条目本机复核（分数榜 `0x103636160` 已知命中） | 第二轮对旧文地址做函数起点比对：HUD 2/10、菜单 21/30、叠加层 3/4 命中 | 本轮补核：对已知命中项引用指令逐条对照；不能复证的维持「沿用旧终版未复证」 | 开工 |

### 12.2 第三轮补写·新条目（UI-26 起，增量落盘）

### UI-26 三条 HUD 叠加线各自对应的提交批次｜已证（引擎，第三轮新增）
- 结论：`HUDTerrainWires` 只用于 J「待画批次」（合成前，经 `0x102915f38`）；`HUDOverlayWires` 只用于 R1「线批次」（最终拷贝后，经 `0x10291612c`）；`HUDStatusBars` 用于两处——R2「顶点批次」（`[hud+0x18]` 对象，经 `0x102916398`）与 I「持久覆盖层批次」（`[hud+0x7d8]` 第二个同名对象，经 `0x1029164d4`）。三者互不交叉：各绘制函数分别只读 `+0x20`、`+0x28`、`+0x18`，I 只读 `+0x7d8`。
- 依据：`0x102912148` 在 `0x102912690`/`0x1029126e0`/`0x102912728`/`0x1029127a4` 四处调 `0x1034387e4` 按名构造程序对象并分别写 `[hud+0x18]`/`[hud+0x20]`/`[hud+0x28]`/`[hud+0x7d8]`；`0x102916398` 的 `0x1029163e0`、`0x102915f38` 的 `0x102915fbc`、`0x10291612c` 的 `0x10291618c`、`0x1029164d4` 的 `0x102916544` 各有一处 `ldr x21,[x20,#…]`。详见 UI-19。
- 边界：程序对象内部的 uniform 上传（各常量按帧写入的命令）未逐指令追；`HUDStatusBars` 第二个对象是否与第一个共用同一着色程序实例表未核对（两者名字同为 `HUDStatusBars`，表分别为 `0x1049cae68` 与 `0x1049cadc8`）。

- 状态更新：P1 三条 HUD 线批次对应**闭合**；P1 中 `HUDIcons`/`MouseIcon` 调用方仍开放（见下）。

### UI-27 `UiColors.txt` 92 行与内置 151 色的差额（第三轮，部分闭合）｜已证（引擎 + 数据）
- **93 行的正确拆分**：文件非注释行 92 行 = **90 行颜色 + 2 行调色板索引**（`Player1234PaletteIndices`、`Player5678PaletteIndices`）。故「92 行颜色」此前说法应更正为「90 个颜色 + 2 个索引」。
- 内置名表在二进制里分两处：`0x1041881c8`–`0x104188a76` 的 `__cstring` 连续区，共 **120** 个颜色名（`White`、`Green`、`EditorInvalid` … `Player9…Player16` 的 Outline/Bright/ChatText/AchievementsText/Timeline/TimelineDark 系列，末尾含 `GaiaHealth` `0x104188a77`）+ **4** 个调色板索引名（`Player1234PaletteIndices`、`Player5678PaletteIndices`、`Player9ABCPaletteIndices`、`PlayerDEF0PaletteIndices`）；另有 **19** 个颜色名不在串区、而是在 `0x102a3e7f4` 冷路径里用 `mov/movk/str` 立即数拼到栈上再送注册：`Black`、`Black75`、`Black50`、`Black25`、`White`（串区同有）、`Red`、`Green`（串区同有）、`Blue`、`Yellow`、`Pink`、`Cream`、`Beige`、`BlueCalm` 与 `Player1..Player8`（与文件差集逐项比对：文件独有 19 个名即 `Beige/Black/Black25/Black50/Black75/Blue/BlueCalm/Cream/Pink/Player1..8/Red/Yellow`）。
- **可核对结论**：串区颜色名 ∪ 栈上拼名 = **139 个互异颜色名**（120 + 19；其中 `White`/`Green` 两边重复、并集去重后 139）。与 `ColorPreset::NumColors = 0x97 = 151` 仍差 **12** 个。`0x102a3e7f4` 末尾以 `0x102a47544` 一次性提交 `0x12e0` 字节表（约 0x12e0/0x20 ≈ 151 项，每项 0x20 字节）到全局 `0x1055ae000+0xbe0`，数量入 `[0x1055ae000+0xbf8]`（读于 `0x102a41ef4` 与 `R8` 比较）；`0x102a41d8c` 在调用 `0x102a3e7f4` 之后才做数量校验。**仍有 12 个名字未能从串区/立即数恢复**（可能在 `0x102a3e7f4` 的其他立即数拼装分支或由宏拼出）。
- 依据：`0x102a41d8c`（`0x102a41ee8` 调 `0x102a3e7f4`；`0x102a41eec`–`0x102a41f44` 读计数并比较 `0x97`）、`0x102a3e7f4` 冷路径 `0x102a3e898`–`0x102a3ec00`（立即数拼名）与 `0x102a40b8c`（`0x102a47544` 提交表）、`0x1041881c8`–`0x104188a77` 串区反查。数据：`UiColors.txt` 120 行（92 非注释：90 色 + 2 索引）。
- 边界：**12 个差额名未定位**；每项 0x20 字节的结构（名串指针 + RGBA 初值）只按 `0x12e0` 总数推断，未逐字段拆。

- 状态更新：P5 **部分闭合**（拆分、139 名可核对、差 12）。

### UI-28 旧称「线框对象」[0x105695e48] 实为粒子系统（ParticleManager）｜已证（引擎，第三轮改判）
- **改判**：`[0x105695e48]` 指向的对象是**粒子发射器管理器**（源码路径串 `.../Engine/Render/ParticleManager.cpp`，函数组内串 `Default particle atlas`、`ParticleVB`、`ParticleQuadIB`、`Particles_Default`）。它不是界面线框对象，§5 的 M、O 两处提交属于**世界粒子**，不是界面提交点；§5 相应段落与 §10 的「界面五个提交点」不应再把它计入界面。上一轮写的「线框对象构造方未闭合」应据此关闭并更正。
- 构造：全局指针只在 `0x10292ca80` 写入（`0x10292cb34` `str x19,[x8,#0xe48]`），该函数 0x220 字节，初始化 `+0x20` 起的缓冲、`+0x144` 置 −1、`+0x150` 等；由 thunk `0x10292cd64` 转出，唯一调用点是 `0x102f67160`（位于 `0x102f66cc8`，0x6d4 字节）：先 `alloc 0x240` 再调 thunk、把指针存入 `[ctx+0xda0]`，替换旧值时调 `0x10292d068` 析构（`0x10292ce90` 把 `[+0xe48]` 清 0 并释放 `+0x88/+0x90` 缓冲）。同一处另建两个对象：`0x288` 字节 → `[ctx+0xe00]`，`0xa50` 字节 → `[ctx+0xd50]`。
- 初始化：构造后调 `0x10292d06c`（唯此一处调用）：把 `+0x20` 向量容量设为 `0x4000`、`+0x40=+0x38`、`+0x58=+0x50`，并用串 `Default particle atlas`（`0x10417d339`）调 `0x10292d424(obj, str, 0x1000, 0x1000)` 装载默认粒子图集。
- 程序：`0x10292da48`（0x200）按 `0x102ca2680` 的返回值（0→1、非 0→2）写入 `+0x144` 并与旧值比较，变化时以名 `Particles_Default` 调 `0x1034387e4` 通用着色程序构造器（另带 0x10417af90），程序对象存 `[+0x190]`，随后按名取常量：`0x10417d37c`、`0x10417d38b`、`0x10417d39a`、`0x10417c5e8` … 分别存 `+0x198/+0x1a0/+0x1a8/+0x1b0/+0x1b8/+0x1c0/+0x1c8`（与 `g_AtlasTexture`、`g_DepthTexture` 等一一对应，未逐名核）。
- 两项「索引组」的语义：`0x102931198` 以 `x22 = obj + 0xd0 + idx*0x18` 取一个 `std::vector`（`+0xd0` 组 = idx 0，`+0xe8` 组 = idx 1），空则直接返回；逐元素读编号 → 经 `[obj+0x70]` 的表查对象 → 取该对象 `+0x88` 纹理，若空跳过，否则以 `0x10343b214(program, tex)` 绑定并 `0x103437214(rt, 6×条数, 1, 0, 起始索引, 0)` 提交；起始索引先读 `[obj+0x118 + idx*4]`（两组各一个基数），每遇到有纹理的条目把 `[entry+4]` 累加（`w21 += w8*4`，顶点数以 6×计）。故两组是**两批粒子发射器列表**（对应帧内 M、O 两次提交的顺序），不是界面线框的两个索引缓冲。
- 其余：`+0x88`/`+0x90` 分别是顶点缓冲/索引缓冲，提交前 `0x103437620/0x10343767c` 绑定；`0x1034372a8` 处绑纹理 `[rt+0x6a8]`，深度/视口常量取自 `rt+0x65c`、`rt+0x16c`、`rt+0x5d4/0x5d8`（与粒子像素的 `g_XYRes/g_Zoom` 对应）。帧内调用：`0x10290cecc` 调 `0x102931194(obj,0)`，`0x10290d12c` 调 `(obj,1)`，后者之后紧跟 `0x1029313c4`（空函数），期间 `0x10290ced8`–`0x10290ceec` 可分叉跳过。
- 依据：`0x10292ca80`、`0x10292cd68`、`0x10292d06c`、`0x10292d424`、`0x10292da48`、`0x102931198` 与 `0x102f66cc8`（0x102f67160–0x102f671b8）、`0x10290cebc–0x10290d134` 反汇编；串 `0x10417d339/0x10417d350/0x10417d36a`。
- 边界：两组发射器列表（`+0xd0`/`+0xe8`）各自对应哪一渲染阶段、在帧内 M/O 之间的分工（前/后景或两种混合态）未命名；粒子像素规则不在本册范围。

### UI-29 `InterfaceData.pbin` 字段（第三轮，闭合）｜已证（数据 + 引擎）
- **结论**：`InterfaceData.pbin` 是 FlatBuffers 空表。文件 16 字节：`0c000000 494e5444 0400 0400 0400 0000`，根偏移 12、标识 `INTD`、根表 vtable 位于 8、vtable 长 4、表长 4、**字段数 0**。即该文件不含任何字段（没有物品、开关或字符串），读取方拿到的是一片空数据。
- 对照：`CampaignData.pbin`（13,532 字节，标识 `CAMD`，根表 vtable 12、表 12、2 个字段）与 `EntitlementData.pbin`（20,612 字节，标识 `ENTD`，vtable 20、表 20、4 个字段）都有实际内容，不是空表。
- 读取路径：`0x103bf2b1c` 取串 `InterfaceData.pbin`（`0x104273149`，18 字节含空）→ `0x103bf3774` 装载（读文件、返回 FlatBuffers 缓冲）→ 以 `0x103bf2afc` 取得根表；随后在全局 `0x105645178` 处建 1 字节对象并挂 vtable `0x104ace958`（+8）与自身引用（+0x20），再把根表的对应结构移动到该全局对象中。因根表无字段，这一搬运没有产生任何 UI 配置项。
- 依据：`InterfaceData.pbin` 字节逐位解码（字段 0）；`0x103bf2afc`（vtable 读取 + 全局挂载）；`0x103bf3774`（文件读入）；`0x103bf2aac`（调用上方并复制）。数据文件位于 `resources/_common/dat/`。
- 边界：读取方 `0x103bf2afc` 只是装载与挂载，未逐指令查全局 `0x105645178` 的消费者；但对象无字段，消费者不会因此得到数据。

### UI-30 `hud_style` 皮肤命名与时代盾拼接点（第三轮，闭合并取代 UI-11 的未闭合注记）｜已证（引擎 + 数据）
- **规则**：HUD 皮肤材质名 = 文明 `hud_style` 前缀 + 固定后缀，全部在消息回调里以 `std::string` 追加拼接（不是格式串），再经 `0x102a6e2b8(widget, slot, name)` 写进控件材质槽。可核对清单：`widgetui/materials.json` 每个前缀下 21 个面板/底栏材质 + 12 个时代盾材质；62 个非 Gaia 文明的 `CivEmblem<internal_name>` 全部存在。
- **面板与徽章**：`0x103553e08`（0x4bbc）在 tag `CPGI` 分支强转 `widgetuiutils::CollectionMessageIngamePlayerCiv` 后串取 `+0x30`，生成 `CommandPanelCollapsed`/`CommandPanelExtended`（`[hud+0x1c8]` slot 0/1）、`SingleSelectionPanel`/`RecordPanelTableFull`（`[hud+0x1d0]` slot 0/1）；随后串取 `+0x18`，前加 `CivEmblem`（`0x104241e81`）写 `[hud+0x1d8]` slot 0。
- **底栏**：`0x103542c18`（0x1b4，tag 常量 `0x49475043`=`CPGI` 小端）强转同型消息、串取 `+0x30`、追加 `Bottombar`（`0x1042414be`）写控件 slot 0。
- **时代盾**：`0x10362b814`（0x1098，另一条IngamePlayerCiv 回调，入口比较 `[x19+0x108]` 为 5/6/7 时进入）遍历 `[x19+0x110]` 的 0x50 字节项，对每项取盾基名（`eras.json` 的 `ShieldMaterialName`）拼上前缀，再分别追加 `Active`（`0x1040dfb01`）、`Hover`（`0x104242a8a`）、`Normal`（`0x104164306`）写入全局材质名表 `0x105616ab0`（每项 0x18 字节）。同一表在 `0x10362cce8` 启动时用字面量预填 12 条（`ShieldDarkAgeFeudalAgeCastleAgeImperialAge` ×3 状态）。
- **与数据对齐**：`eras.json` 两组：`base`（四个标准时代）与 `antiquity`（Archaic/Civic/Classical/PaphosImperial，对应五套特殊皮肤）；`NameId` 407084–407087 的中文串在 `zh/strings/key-value/key-value-paphos-strings-utf8.txt`（407084 远古时代、407085 市政时代、407086 古典时代、407087 帝王时代）。
- **依据**：`0x103553e08`、`0x103542c18`、`0x10362b814`、`0x10362cce8`、`0x102a6e2b8` 反汇编；`materials.json`、`civilizations.json`、`eras.json`、zh 串文件。
- **边界**：`0x103553e08` 的调用方不在直接 call（经消息派发），未追派发器；`BlankTop/BlankBottom` 由 `0x10354318c` 族处理，未逐条列全。
