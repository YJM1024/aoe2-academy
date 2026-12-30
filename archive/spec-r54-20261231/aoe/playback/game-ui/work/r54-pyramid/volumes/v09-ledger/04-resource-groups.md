<!-- r54:nav:start -->
# P11 §4.1–§4.2 资源组与目录统计

> r54 金字塔篇文件 · **V09-C04** · 所属卷：[V09　完整性底账与证据附录](README.md)
> 原文逐字保留、未改写：src 载荷块内为源文件原始字节；导航、来源指纹与篇尾链接由 `scripts/build_pyramid.py` 生成。

**来源指纹**

| 项 | 值 |
|---|---|
| 源文件 | `playback/game-ui/work/r53/console/SPEC-FULL.md` |
| 源文件 sha256 | `f32b2e4c427f540d4b0496b1af370d0c96f8296defab58f1ebf76730b531a5e4` |
| 源行区间 | L2811–L2893（83 行） |
| 原文字节 | 10,815 |
| 本篇原文 sha256 | `7166d442c1aa235601af7657ee35e27ffd654972aab6f19a314c0f7b9a752784` |

**定位**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V09-C03](03-shader-programs.md) · 下一篇：[V09-C05](05-uncovered-boundaries.md)

**本篇小目录**（按源文标题行；行号为源文件行号，正文见下方 src 载荷块）

- L2811　4. 渲染相关资源分类
- L2815　4.1 资源组
- L2865　4.2 目录统计（文件数 / 字节）

<!-- r54:nav:end -->
<!-- r54:src:start -->
### 4. 渲染相关资源分类

根目录为游戏安装目录 `AgeOfEmpires2Data/`。文件数与字节数见 `data/resource-stats.tsv`；逐文件见 `data/resource-tree.tsv`。

#### 4.1 资源组

| 编号 | 路径 | 内容与规模 | 覆盖 | 说明 |
|---|---|---|---|---|
| R01 | `resources/_common/drs/graphics` | 游戏世界精灵/地形/建筑的旧式资源集：sld 7,743 / slp 35 / smp 19 + graphics_x1/x2.txt 索引 | 已覆盖 | 世界分册 §5 精灵/地形；旧规范 ENG-11 格式串 |
| R02 | `resources/_common/drs/interface` | 界面位图 134 bina + 170 slp | 部分 | UI-25 已清点：304 文件 / 40,906,691 字节（bina 134 + slp 170）；读取方未逐一闭合 |
| R03 | `resources/_common/drs/gamedata_x2` | 随机地图/脚本模板（rms 180、inc 81、scx 50…） | 不适用 | 非渲染（地图生成） |
| R04 | `resources/_common/drs/small-trees` | 小树替换精灵 104 sld | 部分 | 世界分册 §12.3：104 个 .sld，串在 0x10417db85；加载入口未闭合（W-U-05） |
| R05 | `resources/_common/wpfg` | 设置/大厅/发布页前端资源（2929 文件：png/xaml/dds/ttf/dx11/ps 等） | 已覆盖 | UI-25 清点：2,960 文件 / 1,208,923,586 字节（png 2631、xaml 231、dds 28、ttf 24、jpg 22、dx11 10、ps 10、txt 4） |
| R06 | `resources/_common/particles` | 粒子定义与图集（255 json + 135 png + 61 dds） | 部分 | 旧规范 FX 183 份定义；世界分册只列 Particles 程序，spec-fx 只涉提交批次，未涵盖粒子定义数据 |
| R07 | `resources/_common/terrain/textures` | 地形纹理 85 dds（2x 目录） | 已覆盖 | 世界分册 §5「地形 134 类型、85 张贴图」 |
| R08 | `resources/_common/terrain/water` | 水体贴图 35（skydome 1–4、normal 0–3、seaFloor、waterSurface、hack_* 等） | 部分 | 世界分册按水体类型描述；单文件未逐一列 |
| R09 | `resources/_common/terrain/masks` | 地形遮罩 26 png | 已覆盖 | 世界分册 §5 遮罩缓存 + TER-04..06 |
| R10 | `resources/_common/terrain/blends` | 地形混合层 10 png（9 有效 + reserved） | 已覆盖 | 世界分册 §5「9 张混合纹理（0..8）」 |
| R11 | `resources/_common/terrain/water_json/water_def.json` | 21 组水体类型定义 | 已覆盖 | 世界分册 §5；§10.3 注明 Pompeii 另有独立一份 |
| R12 | `resources/_common/terrain/colorcorrection_json/colorcorrection.json` | 19 套颜色校正预设（每套 43 字段） | 已覆盖 | 世界分册 §5.3 / COL-16/22 |
| R13 | `resources/_common/dat` | 数据目录 106 文件：JSON 83 + dat 10 + pal 7 + pbin 3 + txt 2 + col 1，含渲染相关数据表 | 部分 | 逐表见 R20–R36 与 data/resource-tree.tsv |
| R14 | `resources/_common/palettes` | 80：b_* 文明调色板 13、player color、n_*.palx 5、spritecolors(.json)、色觉辅助 4 套 conf 与 2 json | 部分 | 世界分册 §5 只写水体/颜色预设；旧规范提到 spritecolors.json |
| R15 | `resources/_common/cursors` | 鼠标光标 60 .cur（32/48 px 两档） | 已覆盖 | UI-18 + UI-25：60 个 .cur（32²、48² 两档）、文件名语义与 MouseIcon 程序规则；两档选择依据未闭合 |
| R16 | `resources/_common/fonts` | 字体 51：combined 6 页 2048² MSDF 图集+.box+.txt、combined_sansserif 6 页、georgia_european、basic_bold_16.fnt、18 ttf | 部分 | 界面分册 UI-13 给字号换算与中文字形 MSDF 图集（6 页 2048²、7755 字形）；FontIndex→字体文件绑定未闭合 |
| R17 | `resources/_common/movies` | 影片 3：intro_feral.webm、aoeiide_titlevideo.{webm,wmv} | 部分 | UI-21：_common/movies 3 个文件已列名；解码/上传/播放时钟未闭合 |
| R18 | `resources/_common/campaign` | 战役数据 145（json 91、aoe2campaign 42、gpv 11） | 不适用 | 非渲染 |
| R19 | `resources/_common/shaders` | 87 文件 / 46 个程序（见 SHADER-* 行） | 已覆盖 | 见逐项；反射表 data/shader-reflection.tsv |
| R20 | `resources/_common/dat/lightMaps.dat` | 73,800 B：72 字节头 + 18 块 64×64 字节矩阵（值 0..16） | 部分 | 数据表终稿 DT-06 给字节结构（4 字节头 + 18×4096）；用途与加载入口未证（DT-U-05 / COL-U-09） |
| R21 | `resources/_common/dat/FilterMaps.dat` | 300,124 B 过滤图数据（名称未出现在二进制串表） | 部分 | DT-05/DT-07 给字节结构与「无文件名串」否定证据；本机加载入口未闭合 |
| R22 | `resources/_common/dat/PatternMasks.dat` | 164,000 B 图案遮罩（未见二进制串） | 部分 | DT-02 给 40 块×(4+4096) 结构；含义与加载入口未证 |
| R23 | `resources/_common/dat/LoQMaps.dat` | 124,623 B 低质量/远景图数据（未见二进制串） | 部分 | DT-05/DT-07 同 R21；本机加载入口未闭合 |
| R24 | `resources/_common/dat/TileEdge.Dat` | 209,287 B 瓦片边缘数据（二进制有该字面串 0x4214daf） | 已覆盖 | UI-23：HUD 构造器 0x103312f0c 唯一调用读取函数 0x1033134e4；字段语义部分 |
| R25 | `resources/_common/dat/BlkEdge.Dat` | 84,471 B 方块边缘数据（未见二进制串） | 部分 | DT-03 给 17 层偏移表 + 变长行结构；本机用途与消费者未证 |
| R26 | `resources/_common/dat/blendomatic_x1.dat` | 741,518 B 旧版混合数据（未见二进制串） | 部分 | DT-04 给首部与结构；加载入口未证 |
| R27 | `resources/_common/dat/view_icm.dat` | 327,680 B 视图/色彩管理数据（未见二进制串） | 部分 | DT-01 给 10×32×32×32 索引表结构（社区文档释义非本机证据）；消费者未证 |
| R28 | `resources/_common/dat/shadow.col` | 1,167 B 阴影颜色（二进制有字面串 0x41bcb53） | 部分 | 世界分册 §12.4/§10.4：读取 0x102cf1020 读 256 项，调用方 0x1033713f8 挂 [BaseWorld+0xe8]；消费者与 g_ShadowColor 关系未证（COL-U-10） |
| R29 | `resources/_common/dat/UiColors.txt` | 3,524 B 界面配色（二进制有字面串 0x4188a8e） | 已覆盖 | UI-22 + UI-27：120 行（92 非注释 = 90 色 + 2 索引）、读取 0x102a41d8c；内置 151 色仍有 12 名未恢复 |
| R30 | `resources/_common/dat/STemplet.dat` | 7,208 B 模板数据（未见二进制串） | 已覆盖 | UI-23：读取 0x103313a48（17 指针 → 全局 0x1059ef1d8），HUD 构造器调用；字段语义部分 |
| R31 | `resources/_common/dat/InterfaceData.pbin / CampaignData.pbin / EntitlementData.pbin` | 16 / 13,532 / 20,612 B 打包界面/战役/权益数据 | 已覆盖 | UI-29：InterfaceData.pbin 为 FlatBuffers 空表，CampaignData/EntitlementData 有字段；读取链 0x103bf2b1c/0x103bf3774/0x103bf2afc（界面数据，非画面规则） |
| R32 | `resources/_common/dat/pal_2..6.pal / clf_pal.pal` | 7 个底色调色板 | 未覆盖 | 世界分册只引 presets JSON |
| R33 | `resources/_common/dat/empires2_x2_p1.dat` | 11.96 MB 主数据表（单位/科技/地形定义等） | 已覆盖 | 世界分册 §5 引用地形条目；旧规范多处 |
| R34 | `resources/_common/dat/hotkeys.json / maps.json` | 热键 490 KB、地图清单 128 KB | 不适用 | 非渲染 |
| R35 | `resources/_common/dat/futuravailableunits.json 等` | 未来可用单位表 | 不适用 | 非渲染 |
| R36 | `widgetui/*.json（根 132 json + 2 ps1）` | 界面布局/控件定义（含 screenoptions.json 等 132 份） | 已覆盖 | 界面分册 UI-01..UI-05 全量清点：132 JSON、11,204 节点、35 Type、4,352 键、34 解析器；UI-06..UI-16 给布局/材质/文字/自绘规则 |
| R37 | `widgetui/textures（7,397 文件，3,369 MiB）` | 界面图集与散图：atlas 120、campaign 3050、ingame 2389、menu 1824、backgrounds 10 等 | 已覆盖 | UI-25 清点：7,397 文件 / 3,533,263,239 字节（png 5537、dds 1652、jpg 206、ps1 2）；未给逐张贴图规则 |
| R38 | `widgetui/templates/textvoicechat.json` | 1 个模板 | 部分 | 界面分册 UI-01 只记该模板存在（TextVoiceChatPanel 6 节点见 UI-02） |
| R39 | `modes/Pompeii（3,350 文件，3,083 MiB）` | Pompeii 模式独立资源：独立 water_def.json、colorcorrection.json、b_pompeii_*.pal、P_ColorCorrection.inc 等 | 部分 | 世界分册 §10.3 补充；mode 专属精灵量未逐项 |
| R40 | `wwise/*.pck（18 个，2,143 MiB）` | 音频包（Base/Base.1、DLC1–4/7、DLCParis、Pompeii，各含 en 版） | 不适用 | 声音线（本轮不在范围） |
| R41 | `extras/soundtrack（42 mp3，269 MiB）` | 原声带 | 不适用 | 非渲染 |
| R42 | `resources/en/campaign/movies（cm1..cm9 各 webm+wmv）、resources/*/ 其余语言资源（1,905 文件）` | 战役影片、语言字符串 | 部分 | UI-21 记其余语言目录战役影片同构；语言字符串类非渲染 |
| R43 | `Docs / SoftwareLicenses / certificates / Schema` | 文档与许可（127 文件） | 不适用 | 非渲染 |
| R44 | `resources/_common/ai（55）、xs（8）` | AI 脚本与扩展脚本 | 不适用 | 非渲染 |
| R45 | `resources/_common/drs/graphics/graphics_x1.txt|graphics_x2.txt` | 旧资源集索引表 | 不适用 | 更正世界分册 §12.3：文件实在 resources/_common/drs/graphics_x1.txt（137 B，6 行）与 graphics_x2.txt（491 B，22 行），纯文本分类标题，程序无字面引用；非渲染规则数据 |

#### 4.2 目录统计（文件数 / 字节）

| 目录 | 文件数 | 字节 | 扩展名构成 |
|---|---|---|---|
| drs/graphics | 7799 | 9107422937 | sld:7743; slp:35; smp:19; txt:2 |
| drs/interface | 304 | 40906691 | slp:170; bina:134 |
| drs/gamedata_x2 | 360 | 28115430 | rms:180; inc:81; scx:50; per2:30; rms2:16; ai:1; def:1; per:1 |
| drs/small-trees | 104 | 12148784 | sld:104 |
| wpfg | 2960 | 1208923586 | png:2631; xaml:231; dds:28; ttf:24; jpg:22; dx11:10; ps:10; txt:4 |
| particles | 451 | 312079974 | json:255; png:135; dds:61 |
| terrain/textures | 85 | 206363132 | dds:85 |
| terrain/water | 35 | 24161343 | png:28; dds:7 |
| terrain/masks | 26 | 4841813 | png:26 |
| terrain/blends | 10 | 641909 | png:10 |
| dat | 106 | 21118165 | json:83; dat:10; pal:7; pbin:3; txt:2; col:1 |
| palettes | 80 | 434449 | pal:67; palx:5; conf:4; json:4 |
| cursors | 60 | 423816 | cur:60 |
| fonts | 51 | 316646123 | ttf:18; dds:14; png:13; box:3; txt:2; fnt:1 |
| movies | 3 | 70383398 | webm:2; wmv:1 |
| campaign | 145 | 39200564 | json:91; aoe2campaign:42; gpv:11; aoe2scenario:1 |
| widgetui/root | 134 | 15639483 | json:132; ps1:2 |
| widgetui/textures | 7397 | 3532639239 | png:5537; dds:1652; jpg:206; ps1:2 |
| widgetui/templates | 1 | 4278 | json:1 |
| modes | 3350 | 3233319804 | sld:2082; png:727; dds:371; json:60; per:37; rms:28; txt:18; gpv:7; inc:6; pal:6; ps1:2; xaml:2; dat:1; py:1; jpg:1; conf:1 |
| wwise | 18 | 2247532446 | pck:18 |
| extras | 42 | 281938556 | mp3:42 |
| shaders | 87 | 199432 | so:87 |
| resources/lang | 1905 | 1060082692 | txt:1886; webm:9; wmv:9; bmp:1 |

<!-- r54:src:end -->
<!-- r54:nav:start -->
---

**导航**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V09-C03](03-shader-programs.md) · 下一篇：[V09-C05](05-uncovered-boundaries.md)
<!-- r54:nav:end -->
