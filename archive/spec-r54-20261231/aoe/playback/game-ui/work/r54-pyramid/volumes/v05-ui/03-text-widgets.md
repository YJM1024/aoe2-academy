<!-- r54:nav:start -->
# P06 §4 文字与自绘控件（UI-13–UI-18）

> r54 金字塔篇文件 · **V05-C03** · 所属卷：[V05　界面与交互](README.md)
> 原文逐字保留、未改写：src 载荷块内为源文件原始字节；导航、来源指纹与篇尾链接由 `scripts/build_pyramid.py` 生成。

**来源指纹**

| 项 | 值 |
|---|---|
| 源文件 | `playback/game-ui/work/r53/console/SPEC-FULL.md` |
| 源文件 sha256 | `f32b2e4c427f540d4b0496b1af370d0c96f8296defab58f1ebf76730b531a5e4` |
| 源行区间 | L1550–L1584（35 行） |
| 原文字节 | 6,900 |
| 本篇原文 sha256 | `eace0ef96329aa20cf506a96a8eae4aed9ac602d80f0cf5b968896a7a61c61b3` |

**定位**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V05-C02](02-layout-state.md) · 下一篇：[V05-C04](04-hud-overlays-text.md)

**本篇小目录**（按源文标题行；行号为源文件行号，正文见下方 src 载荷块）

- L1550　4. 文字与自绘控件
- L1552　UI-13 文本测量与绘制链｜已证（引擎）
- L1558　UI-14 自绘控件：分数榜行（引擎回调）｜已证（引擎）
- L1562　UI-15 自绘控件：统计时间表页（CPU 像素画布）｜已证（引擎）
- L1566　UI-16 按钮/标签/复选框等按状态切换图像｜已证（数据）
- L1569　UI-17 widgetui 控件着色程序｜已证（引擎 + 反射）
- L1580　UI-18 HUDIcons 与 MouseIcon（图标与鼠标光标）｜已证（反射）

<!-- r54:nav:end -->
<!-- r54:src:start -->
### 4. 文字与自绘控件

#### UI-13 文本测量与绘制链｜已证（引擎）
- 规则：文本绘制入口 `0x102a9e04c`（带 Context 的一层）→ 内部量宽 `0x102a9de9c`（逐段 gather 字形并累加宽度）→ 返回文字总宽。`0x102ac3738`/`0x102ac6ecc` 是查表/量宽辅助；换行与对齐由上层控件按 TextAnchor/TextOffset 计算。Label 的逐控件绘制入口是 `0x102aa4394`（Label vtable 槽 32，3448 字节，引用串 `Text`、`IDS_`、`TextAutoSingleLineScroll`、`TextAnchor`、`TextOffset`、`AutoSize`、`AccessibilityTextOverride`）；其解析函数 `0x102aa3ff0` 读 `Text`、`TextAnchor`、`TextOffset`。基类绘制 `0x102a781d8` 引用的串含 `ClickSound`、`ZPlane`、`Wrap`；修复型子类（如 `0x102a9ba70`、`0x102aa4394`）各自带 TextAutoSingleLineScroll。
- 字号换算：`k = PointSize / 64`（设计像素）；1920×1080、默认缩放档 ×0.5 → 字号 = PointSize × 0.5（旧 HUD-F-11-02，数据+实拍核对：48→24、32→16、40→20、30→15、34→17）。
- FontIndex 用量 {0:6134, 2:94, 3:8}；FontIndex→字体文件的绑定未闭合；中文字形走 `combined` MSDF 图集（6 页 2048²、7755 字形）。
- 依据：b7/b30 记录（`0x102a9e04c`、`0x102aa4394`、`0x102aa3ff0` 反汇编）、旧 p1-hud 终版 HUD-F-11-02。

#### UI-14 自绘控件：分数榜行（引擎回调）｜已证（引擎）
- 规则：分数榜没有行控件，行由引擎在控件状态 == 6 时由 `0x103636160` 逐行绘制（`evidence/disasm_103636160.txt`，987 行）。入口 `cmp w8,#6; b.ne 0x1036370c8`；经虚表取 `Background/FontsHolder`（`0x10424d664`）的 Font3/48（→24px）；每行步进 s9，`0x1036361e8: ldp s9,s8,[x23,#0x70]`（+0x70/+0x74）。旧终版 HUD-F-07-02..05 的全部公式（行高 = max(0.1×s9, 3.0)、行间距 = max(0.06×s9, 2.0)、每记录 0x38 字节等）即由此函数读出。
- 边界：s9 的赋值来源、行色来源、名字 "Icon" 替换规则、玩家数上限函数语义、8 行 192px 与暗底 188px 的 4px 差未闭合（旧 HUD-F §3 未解 1–5）。

#### UI-15 自绘控件：统计时间表页（CPU 像素画布）｜已证（引擎）
- 规则：`screenachievements` 的 `TimeLine` 控件（解析 `0x10380ebd8`）是 CPU 自绘 RGBA 像素画布，1884×1096 设计像素（942×548 @1080p，挂 Image 矩形 (680,0)）。初始化 `0x10380ea30` 取 `TimeLineTexture` 贴图并分配 w×h×4 缓冲；首帧 `0x10380f334` 整块填透明 `0xffffff00`，`0x10380f468` 一次性构建后上传，置标志后不再重算。内容规则见旧 `p1-menus/SPEC-FINAL.md` §3（MEN-18）。
- 数据来源：玩家对象 `0x1033867b4(id)+0xcf8` 的统计链表；人口链 type 0 经 `0x10338fb44(stat,0,idx,&outA,&outB)` 读两条 int16 相加；时间换算 `[+8]×[game+0x8a8]=秒`，`0x1038134bc` 格式化为 mm:ss / hh:mm:ss。写入方与采样步长未闭合。

#### UI-16 按钮/标签/复选框等按状态切换图像｜已证（数据）
- `0x102a7dcc8`（2168/2140 字节）为 Button 的悬停/按下状态处理（引用 `StateHover`、`StatePressed`）；`0x102a865a0` 处理 CheckBox 的半选/选中/按下态（`StateUncheckedHover`、`StateCheckedHover`、`StateSemichecked*`）；`0x102a7e6b8` 为 Button 的绘制入口（引用 `StateHover`、`StatePressed`）。各型状态机细节未逐条展开（[U]）。

#### UI-17 widgetui 控件着色程序｜已证（引擎 + 反射）
- 规则：控件批次经 `widgetui` 程序绘制。程序对象由 `0x103441d14`（216 字节）构造：以名 `widgetui` 调通用程序构造器 `0x1034387e4`（2212 字节，按名加载着色程序并反射），把对象存 `[x19+0x30]`；再经 `0x10343a20c`（取程序常量句柄，136 字节）取三个常量：`g_Texture` → `+0x38`、`g_ColorOnly` → `+0x40`、`g_FilterEnable` → `+0x48`。同一入口调用 `0x102982e80`（唯一调用者就是它）登记控件顶点/索引缓冲：`WidgetVB`（每控件步长 0x60）、`WidgetTextVB`（步长 0x20）、`WidgetTextIB`（索引位宽 2）。
- 顶点着色器（`widgetui_vs`）：常量 32 字节 `g_default_transform`、`g_ColorOnly`（偏移 16）、`g_FilterEnable`（偏移 20）。顶点输入含位置 `v0`、颜色 `v1`、第二颜色 `v2`、纹理坐标 `v3.xy`、边距 `v4`（四分量）、`v5`（两分量）；顶点着色器只做 `o0 = v0 * g_default_transform` 并直通其余属性，`g_default_transform` 的加法项为 (−1, 1, 0, 1)。
- 像素着色器（`widgetui_ps`，3510 token）分三条路径：
  1. **九宫格拉伸**（`g_FilterEnable == 0xffffffff` 且 `v2.w == 2`）：取纹理尺寸（`resinfo`），用 `v4` 计算内外矩形，`v5` 为边距（截断为整数、夹 1..100 后取半）；边距 ≤1 时退化为单次采样，否则按 5×5 权重核（0.054 / 0.242 / 0.398 / 0.242 / 0.054 外积）对边界带加权采样，权重 <0.001 的项跳过；采样后若 alpha < 0.8 则把 rgb 改为 (r + 0.2) 再乘 `v2.rgb`、alpha 置 1，最后乘顶点色 `v1`。
  2. **平铺/拉伸（非九宫格）**：`v2.w == 2` 时单次采样并按同一 alpha<0.8 规则高亮，乘 `v1`。
  3. **普通控件**：`v1.w == 0` 直接丢弃；`g_ColorOnly` 非 0 时输出顶点色 `v1`（不采样纹理），否则输出 `sample(g_Texture) * v1`。
- 所有路径末尾：输出 alpha == 0 时 `discard`。
- 依据：`evidence/shaders/widgetui_{vs,ps}.txt`（反编译）、`data/shader-reflection.tsv` 行 `widgetui`、`0x103441d14`/`0x102982e80`/`0x1034387e4`/`0x10343a20c` 反汇编。
- 边界：`g_FilterEnable` 的写入方、九宫格边距字段 `v4/v5` 在控件侧的赋值点未逐指令闭合（[U]）。

#### UI-18 HUDIcons 与 MouseIcon（图标与鼠标光标）｜已证（反射）
- 规则：两者同构，都是「纹理 × 顶点色」。`HUDIcons`：顶点着色器 `o0 = v0 * g_default_transform`（加 (−1, 1, 0, 1)），`o1 = v1.xy`、`o2 = v2`；像素着色器 `o0 = sample(g_icon, sPoint) * v2`。常量：仅 `g_default_transform` 16 字节。`MouseIcon`：常量 80 字节，含 `g_pos_scale`（偏移 16，四分量）、`g_pos_base`（偏移 32，四分量）、`g_uv_scale`（偏移 48，两分量）、`g_uv_base`（偏移 56，两分量）、`g_color`（偏移 64，四分量）；顶点着色器先算 `r = v0 * g_pos_scale + g_pos_base`，再 `o0 = r * g_default_transform + (−1, 1, 0, 1)`，`o1.xy = v1.xy * g_uv_scale + g_uv_base`，`o2 = g_color`；像素着色器同 HUDIcons。
- 光标资源：`resources/_common/cursors` 60 个 `.cur`（32×32 与 48×48 两档，共 423,816 字节），文件名即光标语义（例 `action32x32.cur`、`attack_move48x48.cur`）。
- 边界：`MouseIcon`、`HUDIcons` 两个程序名串在二进制中查不到直接引用（程序按名注册），**未定位到调用方**；光标两档尺寸的选择依据未闭合（[U]）。

<!-- r54:src:end -->
<!-- r54:nav:start -->
---

**导航**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V05-C02](02-layout-state.md) · 下一篇：[V05-C04](04-hud-overlays-text.md)
<!-- r54:nav:end -->
