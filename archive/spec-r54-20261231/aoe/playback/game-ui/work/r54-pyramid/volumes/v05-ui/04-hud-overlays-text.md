<!-- r54:nav:start -->
# P06 §4 续 HUD 叠加线与文字着色（UI-19–UI-25）

> r54 金字塔篇文件 · **V05-C04** · 所属卷：[V05　界面与交互](README.md)
> 原文逐字保留、未改写：src 载荷块内为源文件原始字节；导航、来源指纹与篇尾链接由 `scripts/build_pyramid.py` 生成。

**来源指纹**

| 项 | 值 |
|---|---|
| 源文件 | `playback/game-ui/work/r53/console/SPEC-FULL.md` |
| 源文件 sha256 | `f32b2e4c427f540d4b0496b1af370d0c96f8296defab58f1ebf76730b531a5e4` |
| 源行区间 | L1585–L1640（56 行） |
| 原文字节 | 14,127 |
| 本篇原文 sha256 | `65acecd4ac253b9d0acf716bf6c1f21f03d1050d29f24308f6e14993d2f946e1` |

**定位**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V05-C03](03-text-widgets.md) · 下一篇：[V05-C05](05-submit-points-hud-menus.md)

**本篇小目录**（按源文标题行；行号为源文件行号，正文见下方 src 载荷块）

- L1585　UI-19 三条 HUD 叠加线：HUDOverlayWires、HUDTerrainWires、HUDStatusBars｜已证（引擎 + 反射）
- L1600　UI-20 文字着色程序：font、mdsf_font、mdsf_font_multiple｜已证（引擎 + 反射）
- L1608　UI-21 视频播放与字幕｜已证（引擎 + 反射）
- L1616　UI-22 界面配色表 UiColors.txt｜已证（引擎 + 数据）
- L1621　UI-23 HUD 构造器装载的两张数据表（TileEdge.Dat、STemplet.dat）｜已证（引擎 + 数据）
- L1626　UI-24 三份打包数据（FlatBuffers）｜已证（引擎）
- L1630　UI-25 界面资源清点（补充 UI-01）｜已证（数据）

<!-- r54:nav:end -->
<!-- r54:src:start -->
#### UI-19 三条 HUD 叠加线：HUDOverlayWires、HUDTerrainWires、HUDStatusBars｜已证（引擎 + 反射）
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

#### UI-20 文字着色程序：font、mdsf_font、mdsf_font_multiple｜已证（引擎 + 反射）
- 程序选择：文字入口 `0x102aa27a0`（360 字节）一次构造四个程序对象，存于全局圆对象 `0x105698cc0`（构造者 `0x102aa2bd8`，别名尾跳 `0x102aa2908`）：`+0x20`=`mdsf_font`、`+0x28`=`mdsf_font_multiples`、`+0x30`=`font`，另有 `mdsf_font_multiple`；首字节由 `0x1028ebf54(global, 0x5d)` 的返回值决定。
- `font`（位图字模退化路径）：常量 80 字节 `g_default_transform`、`g_color`（偏移 16）、`g_transform`（偏移 32）、`g_offset`（偏移 48，三有效分量）、`g_smooth`（偏移 64，两分量）。顶点着色器 `o0.xy = (v0 + g_offset).xy * g_transform.xy + g_transform.zw`，`o0.w = 1`；像素着色器：`t = sample(g_texture, sBilinear).w`，`x = saturate((t − smooth.x) / (smooth.y − smooth.x))`，`o0.w = smoothstep(x) * g_color.w`，`o0.xyz = g_color.xyz`。采样器 `sBilinear`。
- `mdsf_font`（单页 MSDF 字体）：常量 96 字节 `g_default_transform`、`offsetPosition`（偏移 16）、`srcTextureWidth`（偏移 28）、`fontColor`（偏移 32）、`outlineWidth`（偏移 48）、`outlineColor`（偏移 64）、`transform`（偏移 80）。顶点着色器：`o0.xy = (v0 + offsetPosition).xy * transform.xy + transform.zw`，`o1.xy = v1.xy`，`o1.zw = offsetPosition.w`（描边抬高的角偏移）。像素着色器：在 `v1.xy`、`v1.xy + (zw, 0)`、`v1.xy + (0, zw)`、`v1.zw` 四点采样 MSDF（`sBilinear`），取三通道 max/min 得边缘距离差 `r0.x`；按 `r0.x` 与 `outlineWidth` 算两段 smoothstep：一段为填充覆盖、一段为描边过渡；输出色 `= outlineColor + 过渡 × (fontColor − outlineColor)`，`o0.xyz = 混合色`，`o0.w = 填充覆盖 × 混合色 alpha × fontColor.w`。
- `mdsf_font_multiple`（多页 MSDF，中文等大字集用）：常量 112 字节，在上者基础上加 `filtering`（偏移 96）与六个纹理槽 `diffuseTexture1..6`（`t0..t5`，`sBilinear`）；顶点着色器多传 `v2.x`（图集页号）与 `v2.w`（页 UV 缩放）。像素着色器按 `v2.x` 选页：≥5→`t5`、≥4→`t4`、≥3→`t3`、≥2→`t2`、≥1→`t1`、否则 `t0`，`resinfo` 取该页尺寸，UV 乘页内缩放后四点采样，合成规则与 `mdsf_font` 同。`g_filtering == 0xffffffff` 时走与 `mdsf_font` 相同的单页分支。
- 依据：`evidence/shaders/font_{vs,ps}.txt`、`mdsf_font_{vs,ps}.txt`、`mdsf_font_multiple_{vs,ps}.txt`、`data/shader-reflection.tsv` 行 `font`/`mdsf_font`/`mdsf_font_multiple`。
- 边界：四个程序各自被哪一类控件/哪一档字体选用（与 FontIndex、图集页数、是否中文的对应）未闭合（[U]）。

#### UI-21 视频播放与字幕｜已证（引擎 + 反射）
- 规则：视频帧以 `videoQuad`（每顶点 0x18 字节）几何提交。`VideoWebM` 程序对象画视频纹理：顶点着色器直通（`o0 = v0`、`o1 = v1`，无常量），像素着色器 `o0 = sample(g_Texture, sPoint)`，**alpha 强制置 1**（不透明覆盖）。`Video`（旧路径）同为直通顶点 + `sample` + alpha 置 1，无常量，程序名在二进制里出现在菜单枚举文本函数内（见下条）。
- `VideoSubtitleElement`（字幕元素）：常量 32 字节 `g_default_transform`、`g_Color`（偏移 16，四分量）；顶点着色器直通；像素着色器 `o0.xyz = g_Color.xyz`，`o0.w = sample(g_Texture, sBilinear).x * g_Color.w`——字幕用**单通道贴图 × 字色 alpha** 合成，字色来自 `g_Color`。
- 视频渲染器构造 `0x1035188c4`（1216 字节，由 `0x102f57cf8` 内尾跳 `0x103518f38` 调用）：对象首字段置 5；建 `VideoWebM` 程序对象（`+0x40`）；建两组 `videoQuad` 缓冲（`+0x10` 起两个缓冲对象，元素 0x18 字节，容量 0x18 条与 0x300 条）；建 `VideoSubtitleElement` 程序对象（`+0x48`）；取常量 `g_Texture` → `+0x68`、`g_Color` → `+0x70`；对象尺寸字段置 −1；第三入参非零时清 `byte[0x105708258]`，并读写 `[0x105708280]` 指向对象的 `+0x378` 字段决定是否走 `0x103518dc0`（分配 0x188 字节的视频数据对象）；第四入参偏移 0x18 字节为 1 时另建 0x48 字节对象并调 `0x1029a5e80`（尾跳 `0x1029a5958`）。
- **更正**：旧清单（`spec-inventory/INVENTORY.md` M40/M41）把 `0x1010b48e4` 记为「视频旧路径 Video 程序登记」；本机静态读为**下拉/枚举的显示文本选择函数**（字符串表 `Video / Extras / Support / Advanced / Debug / Controls / Mod Manager / News / Unspecified` 的 switch），不产生着色程序调用。`Video` 程序在二进制中**无直接调用方**（[U]）。
- 影片资源：`resources/_common/movies` 3 个文件（`aoeiide_titlevideo.webm`、`aoeiide_titlevideo.wmv`、`intro_feral.webm`）；`resources/en/campaign/movies` 18 个文件（`cm1..cm9` 各 `.webm` 与 `.wmv`）；其余语言目录的战役影片同构（见 §10 资源清点）。
- 边界：视频帧的纹理上传/解码器（WebM）、播放时钟与字幕文本来源、字幕元素的排版位置、`videoQuad` 两组缓冲各自的用途未闭合（[U]）。

#### UI-22 界面配色表 UiColors.txt｜已证（引擎 + 数据）
- 规则：全局命名色表 `resources/_common/dat/UiColors.txt`（3,524 字节、120 行）由 `0x102a41d8c`（1840 字节）读入；唯一调用点 `0x102f4f768`（在界面初始化函数 `0x102f4f590` 内，该函数另引 `interface`、`uicolors`、`graphics`、`.webm`、`ScreenMainMenu`）。文件格式：首两行注释给出 `ColorTagName Red Green Blue Alpha (RBGA) - valid ranges from 0-255` 与 `ColorTagNames are hard-coded.`；其后每行「名称 R G B A」；空行忽略；共 **92 行颜色**；末尾两行不是颜色而是**调色板索引**（`Player1234PaletteIndices 21 37 241 243`、`Player5678PaletteIndices 251 117 133 85`，注释说明只用于聊天消息，对应 8 位玩家的经典游戏调色板索引 Blue 21 / Red 37 / Green 241 / Yellow 243 / Aqua 251 / Purple 117 / Grey 133 / Orange 85）。颜色名硬编码在程序里，文件与内置表必须逐项对上：程序把读入数与内置 `ColorPreset::NumColors` 比较，不符即报 `ERROR: sColor map with %zu entries mismatches ColorPreset::NumColors of %d. Did you add a new color definition but forgot to add it to sColor map?`；内置常量总数 **151**。
- 与 `widgetui/UIColors.json` 的分工：前者是全局命名色（对话文字、时间轴、血条、玩家色等按名取色）；后者是 `PresetColors`（`ScoreInfoText` 一组）+ `ColorTables` 9 组玩家色（Blue/Red/Green/Yellow/Aqua/Purple/Grey/Orange/White，每组 8 键：Text、TextOutline、Icons、HealthBar、TimelineDark、TimelineLight、MiniMap 等，共 72 键），供控件材质按玩家色索引。
- 边界：文件 92 行颜色与程序内置 151 个颜色名的差额来源（程序另有内置定义或由其它路径注册）未闭合（[U]）。

#### UI-23 HUD 构造器装载的两张数据表（TileEdge.Dat、STemplet.dat）｜已证（引擎 + 数据）
- 规则：HUD 对象构造器 `0x103312f0c` 在构造时装载两张表：`0x103313254` 调 `0x1033134e4`（0x564 字节）读 `TileEdge.Dat`（209,287 字节）：读入后分配 `0x12920 + 长度` 字节，把文件头与表挂在对象 `+0x290`，并把表内偏移换成指针写回对象 `+0x88` 起 8 个 64 位指针；`0x1033132b8` 调 `0x103313a48`（0x3d8 字节）读 `STemplet.dat`（7,208 字节）：读出 **17 个指针**挂到全局 `0x1059ef1d8`，再分配 112 字节对象写同一全局。构造器同时把 `+0x230/+0x248/+0x250` 等清零、`+0x718` 置 −1。
- 数据形态：`TileEdge.Dat` 头为两组 32 位偏移表；`STemplet.dat` 头 12 字节 `0x1a4 0x61 0x31`，随后 16 位成对递减值。
- 边界：17 项模板与 8 张表各自的语义（模板编号→控件/图形映射）未命名，归界面线下一轮静态回溯（[U]）。

#### UI-24 三份打包数据（FlatBuffers）｜已证（引擎）
- `resources/_common/dat/InterfaceData.pbin`（16 字节）读 `0x103bf2afc`（调用 `0x103bf2aac`，在 `0x103bf2a68` 内）；`CampaignData.pbin`（13,532 字节）读 `0x103bf2d34`（调用 `0x103bf2ce4`，在 `0x103bf2ca0` 内）；`EntitlementData.pbin`（20,612 字节）读 `0x103bf2868`（4 个调用点 `0x103bf2818`/`0x103bf31a0`/`0x103bf34ec`/`0x103bf369c`）。三者参照 RTTI 类型名 `FbsSchema::InterfaceDataT`/`CampaignDataT`/`EntitlementDataT`，属 FlatBuffers 打包数据。
- 用途：界面与权益数据，非画面渲染规则；本册只登记读取入口与调用方，字段语义未展开（[U]）。

#### UI-25 界面资源清点（补充 UI-01）｜已证（数据）
- `resources/_common/drs/interface`：304 个文件、40,906,691 字节，`.bina` 134 个 + `.slp` 170 个（旧界面位图与动画表）；读取方未逐一闭合（[U]）。
- `resources/_common/cursors`：60 个 `.cur`、423,816 字节，大小两档（32×32、48×48）。
- `resources/_common/fonts`：51 个文件，`.box` 3、`.dds` 14、`.fnt` 1、`.png` 13、`.ttf` 18、`.txt` 2；含 `combined`（6 页 2048² 的 DDS/PNG 图集 + box/txt，中文字形）、`combined_sansserif`（6 页）、`georgia_european`（box + 1 页）、`basic_bold_16.fnt/.dds`（位图字模，对应 `font` 程序路径）与 18 个 TTF。
- `resources/_common/movies`：3 个文件；`resources/en/campaign/movies`：18 个（`cm1..cm9` 的 webm 与 wmv）。
- `resources/_common/wpfg`：2,960 个文件、1,208,923,586 字节（png 2631、xaml 231、dds 28、ttf 24、jpg 22、dx11 10、ps 10、txt 4），设置/大厅/发布页前端资源。
- `widgetui/textures`：7,397 个文件、3,533,263,239 字节（png 5537、dds 1652、jpg 206、ps1 2）；`widgetui` 根 134 个（json 132、ps1 2）；`widgetui/templates` 1 个。
- 依据：`data/resource-stats.tsv`、`data/resource-tree.tsv` 与安装目录直读。

---

<!-- r54:src:end -->
<!-- r54:nav:start -->
---

**导航**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V05-C03](03-text-widgets.md) · 下一篇：[V05-C05](05-submit-points-hud-menus.md)
<!-- r54:nav:end -->
