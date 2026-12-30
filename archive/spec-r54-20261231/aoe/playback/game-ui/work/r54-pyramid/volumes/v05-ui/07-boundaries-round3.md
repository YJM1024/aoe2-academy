<!-- r54:nav:start -->
# P06 §12 边界与下一步、第三轮补写（UI-26–UI-27）

> r54 金字塔篇文件 · **V05-C07** · 所属卷：[V05　界面与交互](README.md)
> 原文逐字保留、未改写：src 载荷块内为源文件原始字节；导航、来源指纹与篇尾链接由 `scripts/build_pyramid.py` 生成。

**来源指纹**

| 项 | 值 |
|---|---|
| 源文件 | `playback/game-ui/work/r53/console/SPEC-FULL.md` |
| 源文件 sha256 | `f32b2e4c427f540d4b0496b1af370d0c96f8296defab58f1ebf76730b531a5e4` |
| 源行区间 | L1765–L1827（63 行） |
| 原文字节 | 12,561 |
| 本篇原文 sha256 | `bf4d52efaf66c1724086047a9ace24b767fc00a8671fcfe237b0486ff1917f30` |

**定位**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V05-C06](06-open-items-completeness.md) · 下一篇：[V05-C08](08-round3-items.md)

**本篇小目录**（按源文标题行；行号为源文件行号，正文见下方 src 载荷块）

- L1765　12. 已证 / 未证边界与下一步
- L1791　12.1 第三轮补写·开工探查记录（2026-12-29 08:55 CST）
- L1810　12.2 第三轮补写·新条目（UI-26 起，增量落盘）
- L1812　UI-26 三条 HUD 叠加线各自对应的提交批次｜已证（引擎，第三轮新增）
- L1819　UI-27 `UiColors.txt` 92 行与内置 151 色的差额（第三轮，部分闭合）｜已证（引擎 + 数据）

<!-- r54:nav:end -->
<!-- r54:src:start -->
### 12. 已证 / 未证边界与下一步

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

#### 12.1 第三轮补写·开工探查记录（2026-12-29 08:55 CST）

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

#### 12.2 第三轮补写·新条目（UI-26 起，增量落盘）

#### UI-26 三条 HUD 叠加线各自对应的提交批次｜已证（引擎，第三轮新增）
- 结论：`HUDTerrainWires` 只用于 J「待画批次」（合成前，经 `0x102915f38`）；`HUDOverlayWires` 只用于 R1「线批次」（最终拷贝后，经 `0x10291612c`）；`HUDStatusBars` 用于两处——R2「顶点批次」（`[hud+0x18]` 对象，经 `0x102916398`）与 I「持久覆盖层批次」（`[hud+0x7d8]` 第二个同名对象，经 `0x1029164d4`）。三者互不交叉：各绘制函数分别只读 `+0x20`、`+0x28`、`+0x18`，I 只读 `+0x7d8`。
- 依据：`0x102912148` 在 `0x102912690`/`0x1029126e0`/`0x102912728`/`0x1029127a4` 四处调 `0x1034387e4` 按名构造程序对象并分别写 `[hud+0x18]`/`[hud+0x20]`/`[hud+0x28]`/`[hud+0x7d8]`；`0x102916398` 的 `0x1029163e0`、`0x102915f38` 的 `0x102915fbc`、`0x10291612c` 的 `0x10291618c`、`0x1029164d4` 的 `0x102916544` 各有一处 `ldr x21,[x20,#…]`。详见 UI-19。
- 边界：程序对象内部的 uniform 上传（各常量按帧写入的命令）未逐指令追；`HUDStatusBars` 第二个对象是否与第一个共用同一着色程序实例表未核对（两者名字同为 `HUDStatusBars`，表分别为 `0x1049cae68` 与 `0x1049cadc8`）。

- 状态更新：P1 三条 HUD 线批次对应**闭合**；P1 中 `HUDIcons`/`MouseIcon` 调用方仍开放（见下）。

#### UI-27 `UiColors.txt` 92 行与内置 151 色的差额（第三轮，部分闭合）｜已证（引擎 + 数据）
- **93 行的正确拆分**：文件非注释行 92 行 = **90 行颜色 + 2 行调色板索引**（`Player1234PaletteIndices`、`Player5678PaletteIndices`）。故「92 行颜色」此前说法应更正为「90 个颜色 + 2 个索引」。
- 内置名表在二进制里分两处：`0x1041881c8`–`0x104188a76` 的 `__cstring` 连续区，共 **120** 个颜色名（`White`、`Green`、`EditorInvalid` … `Player9…Player16` 的 Outline/Bright/ChatText/AchievementsText/Timeline/TimelineDark 系列，末尾含 `GaiaHealth` `0x104188a77`）+ **4** 个调色板索引名（`Player1234PaletteIndices`、`Player5678PaletteIndices`、`Player9ABCPaletteIndices`、`PlayerDEF0PaletteIndices`）；另有 **19** 个颜色名不在串区、而是在 `0x102a3e7f4` 冷路径里用 `mov/movk/str` 立即数拼到栈上再送注册：`Black`、`Black75`、`Black50`、`Black25`、`White`（串区同有）、`Red`、`Green`（串区同有）、`Blue`、`Yellow`、`Pink`、`Cream`、`Beige`、`BlueCalm` 与 `Player1..Player8`（与文件差集逐项比对：文件独有 19 个名即 `Beige/Black/Black25/Black50/Black75/Blue/BlueCalm/Cream/Pink/Player1..8/Red/Yellow`）。
- **可核对结论**：串区颜色名 ∪ 栈上拼名 = **139 个互异颜色名**（120 + 19；其中 `White`/`Green` 两边重复、并集去重后 139）。与 `ColorPreset::NumColors = 0x97 = 151` 仍差 **12** 个。`0x102a3e7f4` 末尾以 `0x102a47544` 一次性提交 `0x12e0` 字节表（约 0x12e0/0x20 ≈ 151 项，每项 0x20 字节）到全局 `0x1055ae000+0xbe0`，数量入 `[0x1055ae000+0xbf8]`（读于 `0x102a41ef4` 与 `R8` 比较）；`0x102a41d8c` 在调用 `0x102a3e7f4` 之后才做数量校验。**仍有 12 个名字未能从串区/立即数恢复**（可能在 `0x102a3e7f4` 的其他立即数拼装分支或由宏拼出）。
- 依据：`0x102a41d8c`（`0x102a41ee8` 调 `0x102a3e7f4`；`0x102a41eec`–`0x102a41f44` 读计数并比较 `0x97`）、`0x102a3e7f4` 冷路径 `0x102a3e898`–`0x102a3ec00`（立即数拼名）与 `0x102a40b8c`（`0x102a47544` 提交表）、`0x1041881c8`–`0x104188a77` 串区反查。数据：`UiColors.txt` 120 行（92 非注释：90 色 + 2 索引）。
- 边界：**12 个差额名未定位**；每项 0x20 字节的结构（名串指针 + RGBA 初值）只按 `0x12e0` 总数推断，未逐字段拆。

- 状态更新：P5 **部分闭合**（拆分、139 名可核对、差 12）。

<!-- r54:src:end -->
<!-- r54:nav:start -->
---

**导航**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V05-C06](06-open-items-completeness.md) · 下一篇：[V05-C08](08-round3-items.md)
<!-- r54:nav:end -->
