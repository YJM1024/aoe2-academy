# 原版引擎渲染全量清单（完整性核对底账）· 第三轮重判版

轨道 `r53-inventory`（r52-spec-inventory 续作），2026-12-29。只读静态分析：从本机原版 Mac 可执行文件、`resources/_common/shaders/d3d11/` 与资源目录枚举，不含实机取证。本册是**核对底账**：列清原版引擎里与画面渲染有关的代码模块、着色器、资源，以及当前一轮规范分册对每一项的覆盖状态。它本身不定义任何游戏规则；规则见各规范分册。

## 0. 一页结论

清单共 **144** 项：代码模块 53 项、着色器程序 46 个（对应 87 个着色器文件）、资源组 45 项。按 2026-12-29 10:10 前落盘的最新分册逐项重判：已覆盖 **95**、部分 **28**、未覆盖 **11**、不适用 **10**、待查 **0**。

**重判前后计数对比**

| 状态 | 第二轮（07:04，141 项） | 第三轮（10:08，144 项） |
|---|---|---|
| 已覆盖 | 63 | 95 |
| 部分 | 33 | 28 |
| 待查 | 1 | 0 |
| 未覆盖 | 36 | 11 |
| 不适用 | 8 | 10 |

**第三轮（10:08）重判说明**：判读基准换成最新落盘分册——界面与交互 `spec-ui/FULL-UI-SPEC.md`（10:10，405 行，含 UI-26/27/28/29/30）、渲染总流程 `spec-flow/PIPELINE.md`（09:41，230 行）、世界渲染 `world-next/WORLD-RENDER-SPEC.md`（07:36，455 行，含 §11–§12 第四轮补录）、世界绘制批次 `spec-fx/SPEC-WORLD-PASS.md`（09:13）与其证据 `evidence/ALIGN-LEGACY-FINDINGS.md`（09:10）、图形后端 `backend/SPEC-BACKEND.md`（09:38 定稿，216 行）、数据表 `data-tables/SPEC-DATA-TABLES.md`（09:27 终稿，68 行）、声音 `audio-mix/REPORT.md`（07:45，361 行）、状态与镜头 `spec-state/SPEC.md`（05:58，181 行）。逐项改判依据写在 `COVERAGE.csv` 的 `note` 列，改判日志见 `data/rejudge-log-r53.tsv`（49 条：46 项已存条目改判 + 3 项新增；未改判的条目保留原文）。生成脚本 `scripts/rejudge_r53.py`，旧版 CSV 备份 `data/COVERAGE-r52-0704.csv`。

覆盖状态的口径：

- **已覆盖**：最新分册给出该项的规则（或明确归属），可复核。
- **部分**：分册提到该对象（名称、归属、阶段、字节结构）但未给全可执行的规则，或规则仍沿用旧分册未本机复核，或该对象本身仍是未闭合项。
- **待查**：归属方向已知但分册信息不足以判断。本版为 0。
- **未覆盖**：最新分册完全没有提到；只出现名称不构成规则的按「部分」计。
- **不适用**：与画面渲染规则无关（声音包、地图脚本、AI、文档、被证据否定的旧线索），列出只为清单完整。

第三轮三条结论：

- 旧规范外实质遗漏的 13 个着色器（`HUDOverlayWires`、`HUDTerrainWires`；`TerrainBlend`、`TerrainSelect`、`TerrainSolidLayer`；`Video`、`VideoWebM`、`VideoSubtitleElement`；`WaterBlend`、`WaveAnim`；`font`、`mdsf_font`、`mdsf_font_multiple`）现已全部有规则：其中 07:04 底账仍判未覆盖或部分的 10 个（`HUDOverlayWires`、`HUDTerrainWires`、`TerrainSelect`、`TerrainSolidLayer`、`Video`、`VideoWebM`、`VideoSubtitleElement`、`font`、`mdsf_font`、`mdsf_font_multiple`）本轮全部升为已覆盖（界面 UI-17..21 与世界分册 §12.1），另 3 个前轮已覆盖。本轮另有 `HUDIcons`、`MouseIcon`、`widgetui`、`TerrainWireframe` 4 个着色器同步升为已覆盖，合计 14 个。
- 旧底账两条被证据否定并改判：`0x1010b48e4`（M41）不是视频入口，是下拉/枚举的显示文本选择函数（界面分册 UI-21 更正）→「不适用」；`graphics_x1/x2.txt`（R45）世界分册 §12.3 称位于 `drs/graphics/` 下且本机不含，实查文件在 `resources/_common/drs/graphics_x1.txt`（137 字节、6 行）与 `graphics_x2.txt`（491 字节、22 行），是纯文本类别标题，程序无字面引用，不属渲染规则 →「不适用」，位置更正。
- 剩余缺口：7 个测试/调试着色器（`ImGui_SLD`、`ImGui_SMX`、`TestPositionColorRot`、`TestPositionUv`、`TransformPCT`、`TriangleTest`、`colorPT`）无正式画面路径；未覆盖 4 项（`M37` 设置读取、`M43` 小部件顶点/文字、`M44` 渲染线程/任务、`R32` `pal_2..6.pal`/`clf_pal.pal`）；部分 28 项以数据表的「读取入口已证、语义/消费者未证」、资源清点类与旧文沿用为主。

## 1. 枚举方法与原始数据

| 数据 | 文件 | 规模 |
|---|---|---|
| 带字符串的函数表 | `data/fn_strings.tsv` / `.pkl` | 45,136 个函数 |
| 渲染关键词函数（渲染/精灵/地形/水体/文字/界面/着色器变量名等） | `data/render-fns.tsv` | 3,542 个函数 |
| 着色器文件清单 | `data/shader-files.tsv` | 87 个文件、46 个程序（ps/vs 配对），逐个带调用方函数 |
| 着色器反射表（常量缓冲变量偏移/大小、SRV 绑定、采样器） | `data/shader-reflection.tsv` | 88 行、370 个常量变量 |
| 资源目录逐文件（路径、字节） | `data/resource-tree.tsv` | 25,715 个文件 |
| 资源分类汇总 | `data/resource-stats.tsv` | 21 个组 |
| 旧合并规范提及次数 | `data/shader-coverage.tsv`、`data/shader-mentions.txt` | 逐着色器 / 逐资源组 |
| 旧 351 条合并规范规则的名称命中 | `data/old-rule-coverage.tsv` | 351 条，46 条在新草稿中有名称命中 |
| 本轮重判判读基准指纹 | `data/baseline-docs-r53.txt` | SHA-256 |

脚本：`scripts/rejudge_r53.py` 执行第三轮重判并生成 `COVERAGE.csv`；`scripts/build_inventory_md_r53.py` 生成本册；第一、二轮生成器 `scripts/build_coverage.py`、`scripts/build_inventory_md.py` 保留备查。

## 2. 代码模块（渲染相关函数族，53 项）

地址为本机 Mac 版可执行文件（基址 0x100000000）的虚拟地址。覆盖帧循环与呈现、帧函数各阶段、合成与后处理、设备层绑定原语、世界绘制入口与派发、各类绘制程序（地形、水体、精灵、粒子、火星、界面、文字、视频、粒子系统）、资源与选项装载。

| 编号 | 模块 | 地址/位置 | 用途 | 覆盖 | 依据 |
|---|---|---|---|---|---|
| M01 | 帧循环分派 | `0x1034ef744` | 分派每帧驱动 | 已覆盖 | 流程分册 §5.1 |
| M02 | 时间闸门 | `0x100c85fa8` | 帧时长判定 | 已覆盖 | 流程分册 §5.1 |
| M03 | 每帧驱动入口 | `0x1034f0654` | 一帧五步：界面批次预备→渲染单例→桩→呈现→帧计数 | 已覆盖 | 流程分册 §5.1 |
| M04 | 主帧函数 | `0x10290c5c0` | A–S 全阶段顺序、条件、常量与目标绑定 | 已覆盖 | 流程分册 §2/§3；世界分册 §10.1 |
| M05 | 画质选项→渲染字段 | `0x102906398` | 每帧映射，必要时重载颜色校正并插值 | 已覆盖 | 流程分册 §3.1；世界分册 §10.2 |
| M06 | 常驻缓冲绑定 | `0x103437850` | 常量缓冲槽与两张常驻几何表 | 已覆盖 | 流程分册 §3.2 |
| M07 | 调色板纹理上传 | `0x10290d2dc` | 每帧上传两张调色板纹理（脏标志） | 已覆盖 | 流程分册 §3.2 |
| M08 | ScaledGameViewVB 重建 | `0x10290c360` | 视图尺寸变化时重建全屏四边形；=世界标题里说的常量刷新 | 已覆盖 | 流程分册 §3.2；世界分册 §10.2 |
| M09 | 桩函数 | `0x102907008` | ret；旧称渲染目标准备 | 已覆盖 | 流程分册 §6 已证为桩函数（ret，无行为）；世界分册归属表列 |
| M10 | 清三张表 | `0x103434bcc` | Sprite depth/meta、SceneRGB、Shadow 清 0 | 已覆盖 | 流程分册 §2 F |
| M11 | 绑渲染目标+视口 | `0x1034372c0` | vt[0x108]+视口，缓存 r+0x1c70..1c84 | 已覆盖 | 流程分册 §6 |
| M12 | 世界绘制入口 | `0x102957910` | 四组列表 11 处提交（地形/水/精灵/粒子/线框） | 已覆盖 | 世界分册；流程分册 §3.4；spec-fx §2/§3 全量指令级重证 |
| M13 | 世界内部提交循环 | `0x102957e94` | 按 pass 组提交四组列表 | 已覆盖 | 世界分册 §10.1；spec-fx §4 全量指令级重证 |
| M14 | HUD 持久覆盖层落盘 | `0x1029164c4` | 把覆盖层顶点表画到 SceneRGB（旧称「世界后处理1」） | 已覆盖 | 流程分册 §3.5；世界分册 §10.2 更正 |
| M15 | HUD 待画批次/线框 | `0x102915eb4` | 两批待画 HUD（合成前）与线框批次（拷贝后 x1==3） | 已覆盖 | 流程分册 §3.5/§3.10 |
| M16 | 合成段 | `0x10290c5c0 段 L（Combine r+0x1cf0）` | 约 60 个常量写入与合成调用 0x10343a20c | 已覆盖 | 世界分册 §3.2；流程分册 §3.6 |
| M17 | 抗锯齿段 | `0x10290ced0–0x10290d120` | 条件段：AA/EdgeBlur/Unsharp 任一开启 | 已覆盖 | 世界分册 §3.2 第 12 步；流程分册 §3.7 |
| M18 | 泛光段 | `0x10290e7b0` | downsample4→4 级横纵模糊→CopyDirect 相加 | 已覆盖 | 世界分册 §6；流程分册 §3.8 |
| M19 | 泛光着色器初始化 | `0x10290bb08` | 登记 downsample4 与 bloomfilterhorz/vert 4..16 | 已覆盖 | 流程分册 §3.8、世界分册 §10.3：0x10290bb08 初始化 downsample4 与四档 bloom；抽头与合入规则已写 |
| M20 | 最终拷贝 | `CopyDirect r+0x1ce8（0x10343a... 调用点）` | 源=AA 或 Scene，gDoBloom/g_BloomTexture | 已覆盖 | 流程分册 §3.9 |
| M21 | 默认目标绑定 | `0x10343753c` | 绑交换链后备缓冲并设视口 | 已覆盖 | 流程分册 §6 |
| M22 | 呈现 | `0x103436be4` | Present 调用链与错误码 | 已覆盖 | 流程分册 §5.2 |
| M23 | 表面表创建 | `0x10290ad10` | 8 张中间表面（Scene/AntiAlias/Terrain/TerrainAttr/WaterBeach/SceneRGB/Shadow/SpriteDepth） | 已覆盖 | 流程分册 §3.6；世界分册 §1 |
| M24 | 设备层绑定原语 | `0x103437294/0x103434b6c/0x103437620/0x10343767c/0x103437944/0x103437a6c` | 目标切换、顶点/索引缓冲、着色器状态组、全屏视口 | 已覆盖 | 流程分册 §6 更正表 |
| M25 | 着色器名/程序登记表 | `0x103235b84` | 把 Attributes/SolidTiles/TerrainSolid/…/Water/WaveAnim 等 22 串登记为程序（每名对应 ps+vs） | 已覆盖 | 世界分册 §12.1：装载器 0x103235b84 建 10 个程序对象，逐槽位与调用者 0x103235b5c/0x103235f30 已列 |
| M26 | 地形瓦片绘制 | `0x103236d78` | TerrainSolid/TerrainBlend 常量与枚举（g_mapWidth/Height、g_LightmapTexture） | 已覆盖 | 世界分册 §12.2 已引 0x103236d78（调用者 0x103236464）；§12.1 给地形四条程序规则 |
| M27 | 3D 水面绘制 | `0x103239068 / 0x10323894c` | Water/WaterBlend 常量（g_SkyDomeTexture、g_WaterDepthTexture、g_WaterBeachBlendStrengthSurface 等） | 部分 | 世界分册 §12.2 仅列子段 0x10323894c，0x103239068 仍未被引；水体规则沿用旧文 |
| M28 | 地形混合层纹理生成 | `0x10295cf20` | GenerateBlendTextureLayers / TerrainBlendVB/IB（CPU 生成混合层纹理） | 已覆盖 | 世界分册 §11.1 第三轮补录：输入结构、7 步生成流程（层遍历→逐格扫描→邻接掩码→记录→缓冲 TerrainBlendVB/IB）与未证语义边界 |
| M29 | 光照贴图生成 | `0x102960114` | "Updating lightmap texture diffuse"、GenerateBlendTextureLayers | 已覆盖 | 世界分册 §5.1/§4.3 引 0x102960114 并给光照贴图生成的数据流 |
| M30 | 光照贴图调试绘制 | `0x103238c64` | TerrainLightmapDebug（"Rendering lighting/ambient occlusion texture if debugging"） | 部分 | 世界分册 §12.1 给出 TerrainLightmapDebug 逐指令规则与读槽 +0x70；调用者未闭合（W-U-06） |
| M31 | 精灵绘制 | `0x10295560c` | Sprites/SpritesSLD/SpriteShadows 常量与 g_metaTexture | 已覆盖 | spec-fx §4/§6 引 0x10295560c：ctx 三程序注册、槽表与四遍派发；旧 SP 复核见 ALIGN §2.1 |
| M32 | 精灵覆盖层/线框提交 | `0x1029200d4` | Sprites 相关 42 串（含覆盖层） | 部分 | ALIGN §2.2 指 0x1029200d4..0x102922e20 为 FX-21 Timer 解析所在，旧称「精灵覆盖层提交」未被证实 |
| M33 | 粒子绘制 | `0x10292da48` | Particles 常量与 g_AtlasTexture/g_DepthTexture/g_Zoom | 已覆盖 | UI-28 给 0x10292da48 的程序构造、常量槽位与两组发射器列表提交；世界分册 §12.2 列入口 |
| M34 | 火星绘制 | `0x102f26830 / 0x103b15e68` | ember 顶点/索引缓冲与 ember_alpha/ember_additive | 部分 | 世界分册 §5 列 ember；spec-fx 注 ember 衰减沿用旧 FX-11 未重证 |
| M35 | HUD 顶点/文字批次 | `0x102912148` | StatusBarVerts/GridWireVerts/SpriteWireVerts/OverlayWireVerts 及各索引表 | 部分 | 界面分册 §9 已引本函数：每帧 HUD 函数、44 组写入者候选；44 组语义未闭合 |
| M36 | 选项解析与配置装载 | `0x1029e4d20` | 147 串：GameLanguage/DisplayMode/Render3DWater/Particles/GraphicsPreset/字体族名… | 部分 | 流程分册 §3.1 有画质选项→渲染字段映射；本函数（选项表/配置装载）地址未引 |
| M37 | 设置读取 | `0x103784374` | 43 串：DisplayMode/Particles/HealthBarVisibility/字体名/GraphicsPresets | 未覆盖 | 界面分册未提；属设置读取（DisplayMode/Particles/HealthBarVisibility 等） |
| M38 | widgetui 着色程序入口 | `0x103441d14` | g_Texture/g_ColorOnly/g_FilterEnable 常量设置后调 widgetui | 已覆盖 | UI-17：入口 0x103441d14 三个常量句柄与缓冲登记 0x102982e80 |
| M39 | 文字（MSDF 字体）着色程序入口 | `0x102aa27a0` | font / mdsf_font / mdsf_font_multiple / mdsf_font_multiples 程序选择 | 已覆盖 | UI-20：入口 0x102aa27a0 四程序对象与选择 |
| M40 | 视频播放着色程序 | `0x1035188c4` | VideoWebM / videoQuad / VideoSubtitleElement / g_Color | 已覆盖 | UI-21：构造 0x1035188c4、VideoWebM/VideoSubtitleElement、videoQuad 两组缓冲、常量槽 |
| M41 | 视频旧路径 | `0x1010b48e4` | Video 程序登记（DLC/Testing/... 同函数字符串） | 不适用 | 已被证据否定（UI-21 更正）：0x1010b48e4 为下拉/枚举显示文本选择函数，不产生着色程序调用 |
| M42 | 文字排版/字形准备 | `0x1029a5840` | 字形排版（旧称）；92 字节函数、无字符串 | 部分 | 界面分册 UI-13 给文本链与字号换算（0x102a9e04c 等）；本地址未引 |
| M43 | 小部件顶点/文字 | `0x102982cd8` | 小部件顶点与文字缓冲（旧称） | 未覆盖 | 界面分册未提该函数与小部件缓冲；旧规范只给名称 |
| M44 | 渲染线程/任务 | `0x102983408` | 渲染线程（旧称） | 未覆盖 | 流程分册只到呈现尾段，未描述渲染线程模型 |
| M45 | 特效与精灵表解析 | `0x10291ffbc` | 特效/精灵表解析（旧称） | 部分 | spec-fx 承接旧 FX 规则；本解析函数地址未被引 |
| M46 | 线框绘制真实入口 | `0x102931194` | HUD 线框批次的真正绘制（0x102931190/0x1029313c4 为桩） | 已覆盖 | 流程分册 §2 M/O |
| M47 | HUD 尾段收尾 | `0x102916350 / 0x102916240` | 文字块落盘与收尾 | 已覆盖 | 流程分册 §3.10 |
| M48 | 第二入口 | `0x1035193d8` | 另一渲染入口（字符串 g_Texture），调用方未定位 | 已覆盖 | 流程分册 §5.3 给完整语义（世界开关与缓冲开关双关时的一帧纯 2D 合成），世界分册 §11.2 交叉引用 |
| M49 | 交换链重建失败路径 | `流程分册 §7.7` | 错误文案与恢复 | 部分 | 流程分册列为未解 7 |
| M50 | 界面批次预备 | `0x10290c570` | 帧计数变化且 HUD 存在时同步上一帧缓冲写入量 | 已覆盖 | 流程分册 §2 ① |
| M51 | 粒子系统（ParticleManager）构造/初始化/析构/列表提交 | `0x10292ca80 / 0x10292d068 / 0x10292d06c / 0x102931198` | 构造、默认粒子图集装载（4096²）、析构、两组发射器列表提交 | 已覆盖 | UI-28（第三轮改判）：原「界面线框对象」[0x105695e48] 实为粒子系统；流程分册 §2 M/O 同步 |
| M52 | 精灵渲染上下文与三程序注册 | `0x102955558 / 0x10295560c` | ctx（0x2a0）构造；Sprites_Default / SpritesSLD_Default / SpriteShadows_Default 注册 | 已覆盖 | spec-fx §4 与 ALIGN §1.1：槽表、程序→遍/组映射；全局 0x105696010 |
| M53 | 通用着色程序构造与常量句柄 | `0x1034387e4 / 0x10343a20c` | 按名加载着色程序并反射、取常量句柄 | 已覆盖 | UI-17 说明调用约定；UI-19/20/28 与 ALIGN §1 多处引用 |

## 3. 着色器程序（46 个程序 / 87 个文件）

全部位于 `resources/_common/shaders/d3d11/`，格式 DXBC。完整常量与绑定反射见 `data/shader-reflection.tsv`，旧规范已有全表（`work/p1-spec/p1-engine/evidence/shader-inventory.md/.json`）。「调用方」是引用该程序名的引擎函数。

| 程序 | 文件 | 调用方 | 覆盖 | 说明 |
|---|---|---|---|---|
| CombineTerrainSpriteSMP | 2 file(s), ps+vs | `0x10290b778` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| CopyDirect | 2 file(s), ps+vs | `0x10290b778` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| HUDIcons | 2 file(s), ps+vs | `` | 已覆盖 | UI-18：vs 变换、ps sample(g_icon,sPoint)*v2、常量仅 g_default_transform；程序名无直接引用、调用方未定位 |
| HUDOverlayWires | 2 file(s), ps+vs | `0x102912148` | 已覆盖 | UI-19：vs 变换、ps 顶点色直通且 alpha 置 1、常量 g_viewSizes；绑定 R1 线批次 0x10291612c |
| HUDStatusBars | 2 file(s), ps+vs | `0x102912148` | 已覆盖 | 界面分册 §8 OV-02：血条叠加程序，顶点色直通（mov o0,v1），三段四顶点几何；世界分册归属表亦列 |
| HUDTerrainWires | 2 file(s), ps+vs | `0x102912148` | 已覆盖 | UI-19：vs 变换、ps 特殊路径 v2.w==50/51、常量 g_viewResXY；绑定 J 待画批次 0x102915f38 |
| ImGui_SLD | 2 file(s), ps+vs | `` | 未覆盖 | 测试/调试/着色器测试类（无正式画面路径）；旧规范有提及无规则 |
| ImGui_SMX | 2 file(s), ps+vs | `` | 未覆盖 | 测试/调试/着色器测试类（无正式画面路径）；旧规范有提及无规则 |
| MouseIcon | 2 file(s), ps+vs | `` | 已覆盖 | UI-18：g_pos_scale/g_pos_base/g_uv_scale/g_uv_base/g_color 与 ps 规则；调用方未定位 |
| Particles | 2 file(s), ps+vs | `0x1029e4d20,0x103784374,0x10292da48` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| SpriteShadows | 2 file(s), ps+vs | `0x10295560c` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| Sprites | 2 file(s), ps+vs | `0x1029200d4,0x10295560c` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| SpritesSLD | 2 file(s), ps+vs | `0x10295560c` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| TerrainAttributes | 1 file(s), ps only | `0x103235b84` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| TerrainBlend | 2 file(s), ps+vs | `0x103235b84` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| TerrainLightmapDebug | 1 file(s), ps only | `0x103235b84` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| TerrainSelect | 1 file(s), ps only | `0x103235b84` | 已覆盖 | 世界分册 §12.1：逐指令规则、绘制入口 0x103238ddc、g_SelectionIntensity |
| TerrainSolid | 2 file(s), ps+vs | `0x103235b84` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| TerrainSolidLayer | 1 file(s), ps only | `0x103235b84` | 已覆盖 | 世界分册 §12.1：逐指令叠层公式、帧段 0x103238508、g_OverlayForEdges |
| TerrainWireframe | 1 file(s), ps only | `` | 已覆盖 | 世界分册 §12.1：常量色直通、线框几何 0x1029164c4、状态设置段 |
| TestPositionColorRot | 2 file(s), ps+vs | `` | 未覆盖 | 测试/调试/着色器测试类（无正式画面路径）；旧规范有提及无规则 |
| TestPositionUv | 2 file(s), ps+vs | `` | 未覆盖 | 测试/调试/着色器测试类（无正式画面路径）；旧规范有提及无规则 |
| TransformPCT | 2 file(s), ps+vs | `` | 未覆盖 | 测试/调试/着色器测试类（无正式画面路径）；旧规范有提及无规则 |
| TriangleTest | 2 file(s), ps+vs | `` | 未覆盖 | 测试/调试/着色器测试类（无正式画面路径）；旧规范有提及无规则 |
| Video | 2 file(s), ps+vs | `0x1010b48e4` | 已覆盖 | UI-21：vs 直通、ps sample + alpha 置 1；无直接调用方（0x1010b48e4 不是入口） |
| VideoSubtitleElement | 2 file(s), ps+vs | `0x1035188c4` | 已覆盖 | UI-21：g_default_transform/g_Color，单通道贴图 × 字色 alpha |
| VideoWebM | 2 file(s), ps+vs | `0x1035188c4` | 已覆盖 | UI-21：vs 直通、ps sample + alpha 置 1、videoQuad 几何；构造 0x1035188c4 |
| Water | 2 file(s), ps+vs | `0x103235b84` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| WaterBlend | 2 file(s), ps+vs | `0x103235b84` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| WaveAnim | 2 file(s), ps+vs | `0x103235b84` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| antialias | 2 file(s), ps+vs | `0x10290b778` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| bloomfilterhorz12 | 2 file(s), ps+vs | `0x10290bb08` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| bloomfilterhorz16 | 2 file(s), ps+vs | `0x10290bb08` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| bloomfilterhorz4 | 2 file(s), ps+vs | `0x10290bb08` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| bloomfilterhorz8 | 2 file(s), ps+vs | `0x10290bb08` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| bloomfiltervert12 | 2 file(s), ps+vs | `0x10290bb08` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| bloomfiltervert16 | 2 file(s), ps+vs | `0x10290bb08` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| bloomfiltervert4 | 2 file(s), ps+vs | `0x10290bb08` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| bloomfiltervert8 | 2 file(s), ps+vs | `0x10290bb08` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| colorPT | 2 file(s), ps+vs | `` | 未覆盖 | 测试/调试/着色器测试类（无正式画面路径）；旧规范有提及无规则 |
| downsample4 | 2 file(s), ps+vs | `0x10290bb08` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| ember | 2 file(s), ps+vs | `0x102f26830` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| font | 2 file(s), ps+vs | `0x100411b98,0x100420b50,0x100422e00,0x10035ead4,0x102aa27a0` | 已覆盖 | UI-20：文字入口 0x102aa27a0 四程序选择与 font 程序规则（反射） |
| mdsf_font | 2 file(s), ps+vs | `0x102aa27a0` | 已覆盖 | UI-20：mdsf_font 常量与 ps 规则（反射） |
| mdsf_font_multiple | 2 file(s), ps+vs | `0x102aa27a0` | 已覆盖 | UI-20：多页 MSDF、六个纹理槽按 v2.x 选页、filtering 常量 |
| widgetui | 2 file(s), ps+vs | `0x103441d14` | 已覆盖 | UI-17：三条像素路径规则、三个常量、入口 0x103441d14 与缓冲登记 |

**着色器覆盖分组（第三轮重判后）**

- 已覆盖（39）：`CombineTerrainSpriteSMP`、`CopyDirect`、`HUDIcons`、`HUDOverlayWires`、`HUDStatusBars`、`HUDTerrainWires`、`MouseIcon`、`Particles`、`SpriteShadows`、`Sprites`、`SpritesSLD`、`TerrainAttributes`、`TerrainBlend`、`TerrainLightmapDebug`、`TerrainSelect`、`TerrainSolid`、`TerrainSolidLayer`、`TerrainWireframe`、`Video`、`VideoSubtitleElement`、`VideoWebM`、`Water`、`WaterBlend`、`WaveAnim`、`antialias`、`bloomfilterhorz12`、`bloomfilterhorz16`、`bloomfilterhorz4`、`bloomfilterhorz8`、`bloomfiltervert12`、`bloomfiltervert16`、`bloomfiltervert4`、`bloomfiltervert8`、`downsample4`、`ember`、`font`、`mdsf_font`、`mdsf_font_multiple`、`widgetui`。
- 未覆盖（7）：`ImGui_SLD`、`ImGui_SMX`、`TestPositionColorRot`、`TestPositionUv`、`TransformPCT`、`TriangleTest`、`colorPT`。

- 7 个未覆盖的测试/调试着色器：`ImGui_SLD`、`ImGui_SMX`、`TestPositionColorRot`、`TestPositionUv`、`TransformPCT`、`TriangleTest`、`colorPT`——二进制中无调用方（`data/shader-files.tsv` caller 列为空），旧规范只提及名称，无正式画面路径。
- 第三轮把此前只列名或属界面待补的 14 个着色器补齐为已覆盖：界面 11 个（UI-17/18/19/20/21）、地形 3 个（世界分册 §12.1）。

## 4. 渲染相关资源分类

根目录为游戏安装目录 `AgeOfEmpires2Data/`。文件数与字节数见 `data/resource-stats.tsv`；逐文件见 `data/resource-tree.tsv`。

### 4.1 资源组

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

### 4.2 目录统计（文件数 / 字节）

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

### 4.3 未覆盖或部分覆盖的数据表与数据资源

| 编号 | 位置 | 状态 | 现状 |
|---|---|---|---|
| R13 | `resources/_common/dat` | 部分 | 数据目录 106 文件：JSON 83 + dat 10 + pal 7 + pbin 3 + txt 2 + col 1，含渲染相关数据表；逐表见 R20–R36 与 data/resource-tree.tsv |
| R20 | `resources/_common/dat/lightMaps.dat` | 部分 | 73,800 B：72 字节头 + 18 块 64×64 字节矩阵（值 0..16）；数据表终稿 DT-06 给字节结构（4 字节头 + 18×4096）；用途与加载入口未证（DT-U-05 / COL-U-09） |
| R21 | `resources/_common/dat/FilterMaps.dat` | 部分 | 300,124 B 过滤图数据（名称未出现在二进制串表）；DT-05/DT-07 给字节结构与「无文件名串」否定证据；本机加载入口未闭合 |
| R22 | `resources/_common/dat/PatternMasks.dat` | 部分 | 164,000 B 图案遮罩（未见二进制串）；DT-02 给 40 块×(4+4096) 结构；含义与加载入口未证 |
| R23 | `resources/_common/dat/LoQMaps.dat` | 部分 | 124,623 B 低质量/远景图数据（未见二进制串）；DT-05/DT-07 同 R21；本机加载入口未闭合 |
| R25 | `resources/_common/dat/BlkEdge.Dat` | 部分 | 84,471 B 方块边缘数据（未见二进制串）；DT-03 给 17 层偏移表 + 变长行结构；本机用途与消费者未证 |
| R26 | `resources/_common/dat/blendomatic_x1.dat` | 部分 | 741,518 B 旧版混合数据（未见二进制串）；DT-04 给首部与结构；加载入口未证 |
| R27 | `resources/_common/dat/view_icm.dat` | 部分 | 327,680 B 视图/色彩管理数据（未见二进制串）；DT-01 给 10×32×32×32 索引表结构（社区文档释义非本机证据）；消费者未证 |
| R28 | `resources/_common/dat/shadow.col` | 部分 | 1,167 B 阴影颜色（二进制有字面串 0x41bcb53）；世界分册 §12.4/§10.4：读取 0x102cf1020 读 256 项，调用方 0x1033713f8 挂 [BaseWorld+0xe8]；消费者与 g_ShadowColor 关系未证（COL-U-10） |
| R32 | `resources/_common/dat/pal_2..6.pal / clf_pal.pal` | 未覆盖 | 7 个底色调色板；世界分册只引 presets JSON |

## 5. 核对边界（重要）

1. 判读基准是第三轮落盘的各份分册（见 §0 与 `data/baseline-docs-r53.txt` 指纹）。**本清单的「覆盖」只表示分册是否给出了可复核的规则；它不表示规则本身正确或完整。**
2. 「部分」的常见含义有两类：一是对象本身仍列在分册的未闭合清单里（如 6 份数据表的加载入口、`shadow.col` 的消费者）；二是分册给出了读取入口与字节结构、但语义/消费者未证，或只清点了目录/文件数而未给逐项规则。
3. 旧规范提及次数只是名称匹配（弱证据）：新草稿用了不同的编号体系，旧 351 条里只有 46 条能在新草稿中按原名找到，绝大多数只是因为编号体系不同，不代表规则没有被重写。判断覆盖以本册的逐项判读为准。
4. 不适用项（声音、地图脚本、AI、文档等）列在 `COVERAGE.csv` 中，不计入覆盖统计。
5. 方案本身只采信引擎静态证据；本册只列清对象与归属，不给出任何数值规则，凡本册写的目录、文件名、大小均可用 `data/resource-tree.tsv` 复核。

## 6. 后续动作建议（第三轮重判后）

- **给流程线（spec-flow）**：`0x1029e4d20`（选项表/配置装载，M36 部分）、`0x103784374`（设置读取，M37 未覆盖）、`0x102983408`（渲染线程/任务，M44 未覆盖）三项仍缺；M36 地址未引但流程分册 §3.1 有选项→渲染字段映射。
- **给界面线（spec-ui）**：M43 `0x102982cd8`（小部件顶点/文字，旧规范只给名称）未覆盖；M42 `0x1029a5840`（文字排版/字形准备，92 字节无字符串）与 M45 `0x10291ffbc`（特效/精灵表解析）地址未被引；`FontIndex→字体文件绑定`、`UiColors.txt` 仍差 12 个内置名（UI-27）、`TileEdge.Dat`/`STemplet.dat` 字段语义（DT-U-03）仍未闭合。
- **给世界线（world-next）**：M27 的 `0x103239068` 仍未被引（§12.2 只列子段 `0x10323894c`）；M30 `TerrainLightmapDebug` 规则已写、调用者未闭合（W-U-06）；M32 `0x1029200d4` 被 ALIGN 指为 FX-21 Timer 解析所在，旧称「精灵覆盖层提交」未被证实。
- **数据表**：见 `DATA-TABLES.md` 与 `data-tables/SPEC-DATA-TABLES.md`——`UiColors.txt`、`TileEdge.Dat`、`STemplet.dat`、`shadow.col` 读取入口已证；六份无名表与 `lightMaps.dat` 的加载入口/语义仍未证（DT-U-01..05）。
- **给总册/资源线**：`R32` `pal_2..6.pal`/`clf_pal.pal` 未被世界分册引用（分册只写 presets JSON 与 Pompeii 的 `b_pompeii_*.pal`）；`R14` 调色板组仍部分。

- 着色器反射表 `data/shader-reflection.tsv` 可给 spec-fx 的「名字句柄→着色器变量名」对齐用：每个程序还给出调用方函数地址。

## 7. 历史判读记录

- **第一轮（06:31）**：只对照世界渲染、渲染总流程、世界绘制批次三份草稿；141 项：已覆盖 57、部分 23、待查 32、未覆盖 21、不适用 8。当时界面分册尚未落盘，界面/视频/文字 32 项均为「待查」。
- **第二轮（07:04）**：界面分册 06:36 首次落盘，世界分册 06:38 第三轮补录（M28、M48），据此重判为：已覆盖 63、部分 33、待查 1、未覆盖 36、不适用 8（141 项）。该版正文备份在 `data/INVENTORY-r52-0705.md`，摘要备份 `data/SUMMARY-TO-LEAD-r52.md`，CSV 备份 `data/COVERAGE-r52-0704.csv`。
- **第三轮（10:08，本册）**：按 10:10 前最新分册重判（界面 10:10、流程 09:41、世界 07:36、后端 09:38、数据表 09:27），141 → 144 项（新增 M51、M52、M53），已覆盖 95、部分 28、未覆盖 11、不适用 10、待查 0。49 条改判日志见 `data/rejudge-log-r53.tsv`。

---

本册生成时间：2026-12-29 10:11（CST）；条目数 144。
