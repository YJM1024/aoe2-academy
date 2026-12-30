# 原版引擎渲染全量清单（完整性核对底账）

轨道 `r52-spec-inventory`（完整性核对），2026-12-29。只读静态分析：从本机原版 Mac 可执行文件、`resources/_common/shaders/d3d11/` 与资源目录枚举，不含实机取证。本册是**核对底账**：列清原版引擎里与画面渲染有关的代码模块、着色器、资源，以及当前一轮规范草稿对每一项的覆盖状态。它本身不定义任何游戏规则；规则见各规范分册。

## 0. 一页结论

清单共 **141** 项：代码模块 50 项、着色器程序 46 个（对应 87 个着色器文件）、资源组 45 项。对照本轮已落盘的五份规范草稿（世界渲染、渲染总流程、世界绘制批次与状态、界面与交互、状态/镜头）逐项判读：已覆盖 63、部分 33、待查 1、未覆盖 36、不适用（非画面）8。

**第二轮更新（07:04）**：`spec-ui/FULL-UI-SPEC.md` 于 06:36 落盘（界面分册）；世界分册第三轮补录了地形混合层纹理生成与第二入口（06:38）；流程分册 §5.3 给出第二入口的完整语义。据此把首轮 32 项「待查」与全部「界面线未落盘」注记重新判读，逐项依据见 `COVERAGE.csv` 的 note 列。

覆盖状态的口径：

- **已覆盖**：本轮草稿给出该程序的规则（或明确归属），可复核。
- **部分**：草稿提到该对象（名称、归属、阶段）但未给出可执行的规则（常量、条件、顺序、数据来源）。
- **待查**：归属方向已知，但对应分册没有落盘到足以判断的规则（本版仅剩 1 项：`lightMaps.dat` 的加载入口未定位）。
- **未覆盖**：本轮五份草稿（含界面分册）完全没有提到，或只出现名称而不构成规则的对象另按「部分」计。
- **不适用**：与画面渲染无关（声音包、地图脚本、AI、文档等），列出只为清单完整。

两项最关键的发现：第一，**19 个着色器程序在旧合并规范（含各线 canonical 分册）中完全没有出现**，属于旧规范外遗漏（详见 `LEGACY-OUTSIDE.md`）；第二，**界面分册落盘后仍有 29 项没有任何规则**：界面线框 2 个程序与控件图标 1 个、视频类 3 个程序与 2 个入口函数、视频/光标/旧界面资源 3 项、9 份未定位的数据表与 15 项同族数据资源（含 3 个 `.pbin`、调色板、索引表）、渲染线程 1 项；其余为 7 个测试类程序（不在正式画面路径）。前三类应由界面线补写，数据表见 `DATA-TABLES.md`。


另有 8 项在界面分册中只出现名称或只清点了目录，没有规则（见 §3、§4.1 的「部分」行），不逐条重复。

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
| 三份本轮草稿定稿时的指纹 | `data/baseline-docs.txt` | SHA-256 |

脚本：`scripts/build_coverage.py` 生成 `COVERAGE.csv`；`scripts/build_inventory_md.py` 生成本册。其余 `scripts/*.py` 为当初枚举用的工具（`shader_scan.py` 扫着色器名调用方、`enum_resources.py` 枚举资源、`fn_strings.py` 抽函数字符串、`scan_rodata_refs.py` 等）。

## 2. 代码模块（渲染相关函数族）

地址为本机 Mac 版可执行文件（基址 0x100000000）的虚拟地址。50 个模块覆盖：帧循环与呈现、帧函数各阶段、合成与后处理、设备层绑定原语、世界绘制入口与派发、各类绘制程序（地形、水体、精灵、粒子、火星、界面、文字、视频）、资源与选项装载。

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
| M19 | 泛光着色器初始化 | `0x10290bb08` | 登记 downsample4 与 bloomfilterhorz/vert 4..16 | 部分 | 世界分册 §10.3 归属表列地址一次，未展开登记常量 |
| M20 | 最终拷贝 | `CopyDirect r+0x1ce8（0x10343a... 调用点）` | 源=AA 或 Scene，gDoBloom/g_BloomTexture | 已覆盖 | 流程分册 §3.9 |
| M21 | 默认目标绑定 | `0x10343753c` | 绑交换链后备缓冲并设视口 | 已覆盖 | 流程分册 §6 |
| M22 | 呈现 | `0x103436be4` | Present 调用链与错误码 | 已覆盖 | 流程分册 §5.2 |
| M23 | 表面表创建 | `0x10290ad10` | 8 张中间表面（Scene/AntiAlias/Terrain/TerrainAttr/WaterBeach/SceneRGB/Shadow/SpriteDepth） | 已覆盖 | 流程分册 §3.6；世界分册 §1 |
| M24 | 设备层绑定原语 | `0x103437294/0x103434b6c/0x103437620/0x10343767c/0x103437944/0x103437a6c` | 目标切换、顶点/索引缓冲、着色器状态组、全屏视口 | 已覆盖 | 流程分册 §6 更正表 |
| M25 | 着色器名/程序登记表 | `0x103235b84` | 把 Attributes/SolidTiles/TerrainSolid/…/Water/WaveAnim 等 22 串登记为程序（每名对应 ps+vs） | 部分 | 世界分册按名归属（§10.3），未逐项展开 22 个程序名 |
| M26 | 地形瓦片绘制 | `0x103236d78` | TerrainSolid/TerrainBlend 常量与枚举（g_mapWidth/Height、g_LightmapTexture） | 部分 | 世界分册按阶段描述地形绘制；本函数地址未被引用 |
| M27 | 3D 水面绘制 | `0x103239068 / 0x10323894c` | Water/WaterBlend 常量（g_SkyDomeTexture、g_WaterDepthTexture、g_WaterBeachBlendStrengthSurface 等） | 部分 | 世界分册 §5 描述水体；本函数地址未被引用 |
| M28 | 地形混合层纹理生成 | `0x10295cf20` | GenerateBlendTextureLayers / TerrainBlendVB/IB（CPU 生成混合层纹理） | 已覆盖 | 世界分册 §11.1 第三轮补录：输入结构、7 步生成流程（层遍历→逐格扫描→邻接掩码→记录→缓冲 TerrainBlendVB/IB）与未证语义边界 |
| M29 | 光照贴图生成 | `0x102960114` | "Updating lightmap texture diffuse"、GenerateBlendTextureLayers | 已覆盖 | 世界分册 §5.1/§4.3 引 0x102960114 并给光照贴图生成的数据流 |
| M30 | 光照贴图调试绘制 | `0x103238c64` | TerrainLightmapDebug（"Rendering lighting/ambient occlusion texture if debugging"） | 部分 | 世界分册只列名（调试路径 TerrainLightmapDebug），无规则 |
| M31 | 精灵绘制 | `0x10295560c` | Sprites/SpritesSLD/SpriteShadows 常量与 g_metaTexture | 部分 | 世界分册 §5 与旧 SP 规则；spec-fx §4/§6 给世界入口四遍提交与状态转发，未引本地址 |
| M32 | 精灵覆盖层/线框提交 | `0x1029200d4` | Sprites 相关 42 串（含覆盖层） | 部分 | spec-fx §4/§6 覆盖世界入口内提交链；本函数（Sprites 名称调用方）未被引；旧 SP 规则未重证 |
| M33 | 粒子绘制 | `0x10292da48` | Particles 常量与 g_AtlasTexture/g_DepthTexture/g_Zoom | 部分 | 世界分册 §5 列 Particles；spec-fx 给提交批次与状态转发；粒子公式沿用旧 FX 未重证 |
| M34 | 火星绘制 | `0x102f26830 / 0x103b15e68` | ember 顶点/索引缓冲与 ember_alpha/ember_additive | 部分 | 世界分册 §5 列 ember；spec-fx 注 ember 衰减沿用旧 FX-11 未重证 |
| M35 | HUD 顶点/文字批次 | `0x102912148` | StatusBarVerts/GridWireVerts/SpriteWireVerts/OverlayWireVerts 及各索引表 | 部分 | 界面分册 §9 已引本函数：每帧 HUD 函数、44 组写入者候选；44 组语义未闭合 |
| M36 | 选项解析与配置装载 | `0x1029e4d20` | 147 串：GameLanguage/DisplayMode/Render3DWater/Particles/GraphicsPreset/字体族名… | 部分 | 流程分册 §3.1 有画质选项→渲染字段映射；本函数（选项表/配置装载）地址未引 |
| M37 | 设置读取 | `0x103784374` | 43 串：DisplayMode/Particles/HealthBarVisibility/字体名/GraphicsPresets | 未覆盖 | 界面分册未提；属设置读取（DisplayMode/Particles/HealthBarVisibility 等） |
| M38 | widgetui 着色程序入口 | `0x103441d14` | g_Texture/g_ColorOnly/g_FilterEnable 常量设置后调 widgetui | 部分 | 界面分册 §5/§7 与流程分册 §3.10 给 widgetui 批次；本入口地址未引 |
| M39 | 文字（MSDF 字体）着色程序入口 | `0x102aa27a0` | font / mdsf_font / mdsf_font_multiple / mdsf_font_multiples 程序选择 | 部分 | 界面分册 UI-13 给文字测量/绘制链与字号换算；本入口地址未引 |
| M40 | 视频播放着色程序 | `0x1035188c4` | VideoWebM / videoQuad / VideoSubtitleElement / g_Color | 未覆盖 | 界面分册未含视频章节；属界面线待补 |
| M41 | 视频旧路径 | `0x1010b48e4` | Video 程序登记（DLC/Testing/... 同函数字符串） | 未覆盖 | 同上 |
| M42 | 文字排版/字形准备 | `0x1029a5840` | 字形排版（旧称）；92 字节函数、无字符串 | 部分 | 界面分册 UI-13 给文本链与字号换算（0x102a9e04c 等）；本地址未引 |
| M43 | 小部件顶点/文字 | `0x102982cd8` | 小部件顶点与文字缓冲（旧称） | 未覆盖 | 界面分册未提该函数与小部件缓冲；旧规范只给名称 |
| M44 | 渲染线程/任务 | `0x102983408` | 渲染线程（旧称） | 未覆盖 | 流程分册只到呈现尾段，未描述渲染线程模型 |
| M45 | 特效与精灵表解析 | `0x10291ffbc` | 特效/精灵表解析（旧称） | 部分 | spec-fx 承接旧 FX 规则；本解析函数地址未被引 |
| M46 | 线框绘制真实入口 | `0x102931194` | HUD 线框批次的真正绘制（0x102931190/0x1029313c4 为桩） | 已覆盖 | 流程分册 §2 M/O |
| M47 | HUD 尾段收尾 | `0x102916350 / 0x102916240` | 文字块落盘与收尾 | 已覆盖 | 流程分册 §3.10 |
| M48 | 第二入口 | `0x1035193d8` | 另一渲染入口（字符串 g_Texture），调用方未定位 | 已覆盖 | 流程分册 §5.3 给完整语义（世界开关与缓冲开关双关时的一帧纯 2D 合成），世界分册 §11.2 交叉引用 |
| M49 | 交换链重建失败路径 | `流程分册 §7.7` | 错误文案与恢复 | 部分 | 流程分册列为未解 7 |
| M50 | 界面批次预备 | `0x10290c570` | 帧计数变化且 HUD 存在时同步上一帧缓冲写入量 | 已覆盖 | 流程分册 §2 ① |

## 3. 着色器程序（46 个程序 / 87 个文件）

全部位于 `resources/_common/shaders/d3d11/`，格式 DXBC。完整常量与绑定反射见 `data/shader-reflection.tsv`，旧规范已有全表（`work/p1-spec/p1-engine/evidence/shader-inventory.md/.json`）。「调用方」是引用该程序名的引擎函数。

| 程序 | 文件 | 阶段 | 调用方 | 覆盖 | 说明 |
|---|---|---|---|---|---|
| CombineTerrainSpriteSMP | 2 file(s), ps+vs | | `0x10290b778` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| CopyDirect | 2 file(s), ps+vs | | `0x10290b778` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| HUDIcons | 2 file(s), ps+vs | | `` | 未覆盖 | 界面分册未提该程序（06:36 版 FULL-UI-SPEC 全文无 HUDIcons） |
| HUDOverlayWires | 2 file(s), ps+vs | | `0x102912148` | 未覆盖 | 界面分册未提；世界分册归属表亦无 |
| HUDStatusBars | 2 file(s), ps+vs | | `0x102912148` | 已覆盖 | 界面分册 §8 OV-02：血条叠加程序，顶点色直通（mov o0,v1），三段四顶点几何；世界分册归属表亦列 |
| HUDTerrainWires | 2 file(s), ps+vs | | `0x102912148` | 未覆盖 | 界面分册未提 |
| ImGui_SLD | 2 file(s), ps+vs | | `` | 未覆盖 | 测试/调试/着色器测试类（无正式画面路径）；旧规范有提及无规则 |
| ImGui_SMX | 2 file(s), ps+vs | | `` | 未覆盖 | 测试/调试/着色器测试类（无正式画面路径）；旧规范有提及无规则 |
| MouseIcon | 2 file(s), ps+vs | | `` | 部分 | 界面分册未提该程序；仅世界分册归属表列名 |
| Particles | 2 file(s), ps+vs | | `0x1029e4d20,0x103784374,0x10292da48` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| SpriteShadows | 2 file(s), ps+vs | | `0x10295560c` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| Sprites | 2 file(s), ps+vs | | `0x1029200d4,0x10295560c` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| SpritesSLD | 2 file(s), ps+vs | | `0x10295560c` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| TerrainAttributes | 1 file(s), ps only | | `0x103235b84` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| TerrainBlend | 2 file(s), ps+vs | | `0x103235b84` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| TerrainLightmapDebug | 1 file(s), ps only | | `0x103235b84` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| TerrainSelect | 1 file(s), ps only | | `0x103235b84` | 部分 | 地形类；世界分册 §10.3 归属表列名，无规则 |
| TerrainSolid | 2 file(s), ps+vs | | `0x103235b84` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| TerrainSolidLayer | 1 file(s), ps only | | `0x103235b84` | 部分 | 地形类；世界分册 §10.3 归属表列名，无规则 |
| TerrainWireframe | 1 file(s), ps only | | `` | 部分 | 地形线框；世界分册 §10.3 归属表列名，无规则 |
| TestPositionColorRot | 2 file(s), ps+vs | | `` | 未覆盖 | 测试/调试/着色器测试类（无正式画面路径）；旧规范有提及无规则 |
| TestPositionUv | 2 file(s), ps+vs | | `` | 未覆盖 | 测试/调试/着色器测试类（无正式画面路径）；旧规范有提及无规则 |
| TransformPCT | 2 file(s), ps+vs | | `` | 未覆盖 | 测试/调试/着色器测试类（无正式画面路径）；旧规范有提及无规则 |
| TriangleTest | 2 file(s), ps+vs | | `` | 未覆盖 | 测试/调试/着色器测试类（无正式画面路径）；旧规范有提及无规则 |
| Video | 2 file(s), ps+vs | | `0x1010b48e4` | 未覆盖 | 界面分册未含视频章节；属界面线待补 |
| VideoSubtitleElement | 2 file(s), ps+vs | | `0x1035188c4` | 未覆盖 | 界面分册未含视频章节 |
| VideoWebM | 2 file(s), ps+vs | | `0x1035188c4` | 未覆盖 | 界面分册未含视频章节 |
| Water | 2 file(s), ps+vs | | `0x103235b84` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| WaterBlend | 2 file(s), ps+vs | | `0x103235b84` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| WaveAnim | 2 file(s), ps+vs | | `0x103235b84` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| antialias | 2 file(s), ps+vs | | `0x10290b778` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| bloomfilterhorz12 | 2 file(s), ps+vs | | `0x10290bb08` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| bloomfilterhorz16 | 2 file(s), ps+vs | | `0x10290bb08` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| bloomfilterhorz4 | 2 file(s), ps+vs | | `0x10290bb08` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| bloomfilterhorz8 | 2 file(s), ps+vs | | `0x10290bb08` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| bloomfiltervert12 | 2 file(s), ps+vs | | `0x10290bb08` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| bloomfiltervert16 | 2 file(s), ps+vs | | `0x10290bb08` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| bloomfiltervert4 | 2 file(s), ps+vs | | `0x10290bb08` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| bloomfiltervert8 | 2 file(s), ps+vs | | `0x10290bb08` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| colorPT | 2 file(s), ps+vs | | `` | 未覆盖 | 测试/调试/着色器测试类（无正式画面路径）；旧规范有提及无规则 |
| downsample4 | 2 file(s), ps+vs | | `0x10290bb08` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| ember | 2 file(s), ps+vs | | `0x102f26830` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| font | 2 file(s), ps+vs | | `0x100411b98,0x100420b50,0x100422e00,0x10035ead4,0x102aa27a0` | 部分 | 界面分册 UI-13 给出文本测量/绘制链与 MSDF 图集；着色程序 font 的规则未写 |
| mdsf_font | 2 file(s), ps+vs | | `0x102aa27a0` | 部分 | 界面分册 UI-13 给文字绘制入口与 MSDF 图集规则；mdsf_font 程序名与常量未写 |
| mdsf_font_multiple | 2 file(s), ps+vs | | `0x102aa27a0` | 部分 | 界面分册 UI-13 未写着色程序名与规则 |
| widgetui | 2 file(s), ps+vs | | `0x103441d14` | 部分 | 界面分册 §5/§7 给出界面批次与控件绘制；widgetui 着色程序的规则未写（流程分册 §3.10 给批次） |

**覆盖分组小结（第二轮重判后）**

- 已覆盖（25）：合成 `CombineTerrainSpriteSMP`、抗锯齿 `antialias`、泛光 `downsample4` 与 8 个 `bloomfilterhorz/vert`、`CopyDirect`；地形 `TerrainAttributes`、`TerrainSolid`、`TerrainBlend`、`TerrainLightmapDebug`；水体 `Water`、`WaterBlend`、`WaveAnim`；精灵 `Sprites`、`SpritesSLD`、`SpriteShadows`；粒子 `Particles`、`ember`；血条叠加 `HUDStatusBars`（界面分册 OV-02）。
- 部分（8）：`TerrainSelect`、`TerrainSolidLayer`、`TerrainWireframe` 只在地形归属表列名；`MouseIcon` 只在归属表列名；`font`、`mdsf_font`、`mdsf_font_multiple`、`widgetui` 有文字/控件规则但未写着色程序名与常量。
- 未覆盖（13）：视频类 `Video`、`VideoWebM`、`VideoSubtitleElement`（界面分册未含视频章节）；界面线框 `HUDOverlayWires`、`HUDTerrainWires`；控件图标 `HUDIcons`；以及 7 个测试、调试、开发用程序（`TestPositionColorRot`、`TestPositionUv`、`TransformPCT`、`TriangleTest`、`colorPT`、`ImGui_SLD`、`ImGui_SMX`，不在正式画面路径）。

## 4. 渲染相关资源分类

根目录为游戏安装目录 `AgeOfEmpires2Data/`。文件数与字节数见 `data/resource-stats.tsv`；逐文件见 `data/resource-tree.tsv`。

### 4.1 资源组

| 编号 | 路径 | 内容与规模 | 覆盖 | 说明 |
|---|---|---|---|---|
| R01 | `resources/_common/drs/graphics` | 游戏世界精灵/地形/建筑的旧式资源集：sld 7,743 / slp 35 / smp 19 + graphics_x1/x2.txt 索引 | 已覆盖 | 世界分册 §5 精灵/地形；旧规范 ENG-11 格式串 |
| R02 | `resources/_common/drs/interface` | 界面位图 134 bina + 170 slp | 未覆盖 | 界面分册未清点 drs/interface（134 bina + 170 slp）；界面分册只清点 widgetui 资源 |
| R03 | `resources/_common/drs/gamedata_x2` | 随机地图/脚本模板（rms 180、inc 81、scx 50…） | 不适用 | 非渲染（地图生成） |
| R04 | `resources/_common/drs/small-trees` | 小树替换精灵 104 sld | 未覆盖 | 世界分册未提小树替换精灵（104 sld） |
| R05 | `resources/_common/wpfg` | 设置/大厅/发布页前端资源（2929 文件：png/xaml/dds/ttf/dx11/ps 等） | 部分 | 界面分册 MEN-22 提到 XAML 模板与本机 PC 以 XAML 为准；wpfg 目录未清点 |
| R06 | `resources/_common/particles` | 粒子定义与图集（255 json + 135 png + 61 dds） | 部分 | 旧规范 FX 183 份定义；世界分册只列 Particles 程序，spec-fx 只涉提交批次，未涵盖粒子定义数据 |
| R07 | `resources/_common/terrain/textures` | 地形纹理 85 dds（2x 目录） | 已覆盖 | 世界分册 §5「地形 134 类型、85 张贴图」 |
| R08 | `resources/_common/terrain/water` | 水体贴图 35（skydome 1–4、normal 0–3、seaFloor、waterSurface、hack_* 等） | 部分 | 世界分册按水体类型描述；单文件未逐一列 |
| R09 | `resources/_common/terrain/masks` | 地形遮罩 26 png | 已覆盖 | 世界分册 §5 遮罩缓存 + TER-04..06 |
| R10 | `resources/_common/terrain/blends` | 地形混合层 10 png（9 有效 + reserved） | 已覆盖 | 世界分册 §5「9 张混合纹理（0..8）」 |
| R11 | `resources/_common/terrain/water_json/water_def.json` | 21 组水体类型定义 | 已覆盖 | 世界分册 §5；§10.3 注明 Pompeii 另有独立一份 |
| R12 | `resources/_common/terrain/colorcorrection_json/colorcorrection.json` | 19 套颜色校正预设（每套 43 字段） | 已覆盖 | 世界分册 §5.3 / COL-16/22 |
| R13 | `resources/_common/dat` | 数据目录 106 文件：JSON 83 + dat 10 + pal 7 + pbin 3 + txt 2 + col 1，含渲染相关数据表 | 部分 | 逐表见 R20–R36 与 data/resource-tree.tsv |
| R14 | `resources/_common/palettes` | 80：b_* 文明调色板 13、player color、n_*.palx 5、spritecolors(.json)、色觉辅助 4 套 conf 与 2 json | 部分 | 世界分册 §5 只写水体/颜色预设；旧规范提到 spritecolors.json |
| R15 | `resources/_common/cursors` | 鼠标光标 60 .cur（32/48 px 两档） | 未覆盖 | 界面分册未提鼠标光标资源（60 .cur）；MouseIcon 程序亦无规则 |
| R16 | `resources/_common/fonts` | 字体 51：combined 6 页 2048² MSDF 图集+.box+.txt、combined_sansserif 6 页、georgia_european、basic_bold_16.fnt、18 ttf | 部分 | 界面分册 UI-13 给字号换算与中文字形 MSDF 图集（6 页 2048²、7755 字形）；FontIndex→字体文件绑定未闭合 |
| R17 | `resources/_common/movies` | 影片 3：intro_feral.webm、aoeiide_titlevideo.{webm,wmv} | 未覆盖 | 界面分册未含视频/影片章节（3 个影片文件） |
| R18 | `resources/_common/campaign` | 战役数据 145（json 91、aoe2campaign 42、gpv 11） | 不适用 | 非渲染 |
| R19 | `resources/_common/shaders` | 87 文件 / 46 个程序（见 SHADER-* 行） | 已覆盖 | 见逐项；反射表 data/shader-reflection.tsv |
| R20 | `resources/_common/dat/lightMaps.dat` | 73,800 B：72 字节头 + 18 块 64×64 字节矩阵（值 0..16） | 待查 | 世界分册 §10.4 COL-U-09 订正为「文件存在、加载入口未定位」；旧规范标未解 |
| R21 | `resources/_common/dat/FilterMaps.dat` | 300,124 B 过滤图数据（名称未出现在二进制串表） | 未覆盖 | 无文件名串（ASCII/UTF-16 均 0 次），加载入口未定位；字节线索见 DATA-TABLES.md §4 |
| R22 | `resources/_common/dat/PatternMasks.dat` | 164,000 B 图案遮罩（未见二进制串） | 未覆盖 | 同 R21 |
| R23 | `resources/_common/dat/LoQMaps.dat` | 124,623 B 低质量/远景图数据（未见二进制串） | 未覆盖 | 同 R21 |
| R24 | `resources/_common/dat/TileEdge.Dat` | 209,287 B 瓦片边缘数据（二进制有该字面串 0x4214daf） | 未覆盖 | 已定位读取函数 0x1033134e4，由 HUD 对象构造器 0x103312f0c 唯一调用（与 STEMPLET 同处）；规则未写，见 DATA-TABLES.md §2 |
| R25 | `resources/_common/dat/BlkEdge.Dat` | 84,471 B 方块边缘数据（未见二进制串） | 未覆盖 | 无文件名串；与 TileEdge 同构偏移表，见 DATA-TABLES.md §4 |
| R26 | `resources/_common/dat/blendomatic_x1.dat` | 741,518 B 旧版混合数据（未见二进制串） | 未覆盖 | 无文件名串；含 4×4 权重矩阵，见 DATA-TABLES.md §4 |
| R27 | `resources/_common/dat/view_icm.dat` | 327,680 B 视图/色彩管理数据（未见二进制串） | 未覆盖 | 无文件名串；平滑字节表，见 DATA-TABLES.md §4 |
| R28 | `resources/_common/dat/shadow.col` | 1,167 B 阴影颜色（二进制有字面串 0x41bcb53） | 未覆盖 | 已定位读取函数 0x102cf1020（256 个整数→256 字节表），经 0x1033713f8 调用；与世界分册 g_ShadowColor 的关系未证，见 DATA-TABLES.md §2 |
| R29 | `resources/_common/dat/UiColors.txt` | 3,524 B 界面配色（二进制有字面串 0x4188a8e） | 未覆盖 | 界面分册 §5 只写 widgetui/UIColors.json，未写本文件；已定位读取函数 0x102a41d8c（调用 0x102f4f590），151 色、硬编码颜色名，见 DATA-TABLES.md §2 |
| R30 | `resources/_common/dat/STemplet.dat` | 7,208 B 模板数据（未见二进制串） | 未覆盖 | 已定位读取函数 0x103313a48（17 个指针→全局 0x1059ef1d8），由 HUD 对象构造器 0x103312f0c 调用；语义未证，见 DATA-TABLES.md §2 |
| R31 | `resources/_common/dat/InterfaceData.pbin / CampaignData.pbin / EntitlementData.pbin` | 16 / 13,532 / 20,612 B 打包界面/战役/权益数据 | 未覆盖 | 3 个读取函数与调用点已定位（FlatBuffers 类型，非渲染规则），见 DATA-TABLES.md §3 |
| R32 | `resources/_common/dat/pal_2..6.pal / clf_pal.pal` | 7 个底色调色板 | 未覆盖 | 世界分册只引 presets JSON |
| R33 | `resources/_common/dat/empires2_x2_p1.dat` | 11.96 MB 主数据表（单位/科技/地形定义等） | 已覆盖 | 世界分册 §5 引用地形条目；旧规范多处 |
| R34 | `resources/_common/dat/hotkeys.json / maps.json` | 热键 490 KB、地图清单 128 KB | 不适用 | 非渲染 |
| R35 | `resources/_common/dat/futuravailableunits.json 等` | 未来可用单位表 | 不适用 | 非渲染 |
| R36 | `widgetui/*.json（根 132 json + 2 ps1）` | 界面布局/控件定义（含 screenoptions.json 等 132 份） | 已覆盖 | 界面分册 UI-01..UI-05 全量清点：132 JSON、11,204 节点、35 Type、4,352 键、34 解析器；UI-06..UI-16 给布局/材质/文字/自绘规则 |
| R37 | `widgetui/textures（7,397 文件，3,369 MiB）` | 界面图集与散图：atlas 120、campaign 3050、ingame 2389、menu 1824、backgrounds 10 等 | 部分 | 界面分册 UI-01 只记 textures/ 目录与五类子目录名；未给贴图清点与规则 |
| R38 | `widgetui/templates/textvoicechat.json` | 1 个模板 | 部分 | 界面分册 UI-01 只记该模板存在（TextVoiceChatPanel 6 节点见 UI-02） |
| R39 | `modes/Pompeii（3,350 文件，3,083 MiB）` | Pompeii 模式独立资源：独立 water_def.json、colorcorrection.json、b_pompeii_*.pal、P_ColorCorrection.inc 等 | 部分 | 世界分册 §10.3 补充；mode 专属精灵量未逐项 |
| R40 | `wwise/*.pck（18 个，2,143 MiB）` | 音频包（Base/Base.1、DLC1–4/7、DLCParis、Pompeii，各含 en 版） | 不适用 | 声音线（本轮不在范围） |
| R41 | `extras/soundtrack（42 mp3，269 MiB）` | 原声带 | 不适用 | 非渲染 |
| R42 | `resources/en/campaign/movies（cm1..cm9 各 webm+wmv）、resources/*/ 其余语言资源（1,905 文件）` | 战役影片、语言字符串 | 未覆盖 | 界面分册未含影片章节；语言字符串类非渲染 |
| R43 | `Docs / SoftwareLicenses / certificates / Schema` | 文档与许可（127 文件） | 不适用 | 非渲染 |
| R44 | `resources/_common/ai（55）、xs（8）` | AI 脚本与扩展脚本 | 不适用 | 非渲染 |
| R45 | `resources/_common/drs/graphics/graphics_x1.txt|graphics_x2.txt` | 旧资源集索引表 | 未覆盖 | 未提 |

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

### 4.3 需要补写的未覆盖数据表（旧规范与本轮草稿都没有）

| 文件（`resources/_common/dat/`） | 字节 | 现状 |
|---|---|---|
| `resources/_common/dat/FilterMaps.dat` | | 300,124 B 过滤图数据（名称未出现在二进制串表）；无文件名串（ASCII/UTF-16 均 0 次），加载入口未定位；字节线索见 DATA-TABLES.md §4 |
| `resources/_common/dat/PatternMasks.dat` | | 164,000 B 图案遮罩（未见二进制串）；同 R21 |
| `resources/_common/dat/LoQMaps.dat` | | 124,623 B 低质量/远景图数据（未见二进制串）；同 R21 |
| `resources/_common/dat/TileEdge.Dat` | | 209,287 B 瓦片边缘数据（二进制有该字面串 0x4214daf）；已定位读取函数 0x1033134e4，由 HUD 对象构造器 0x103312f0c 唯一调用（与 STEMPLET 同处）；规则未写，见 DATA-TABLES.md §2 |
| `resources/_common/dat/BlkEdge.Dat` | | 84,471 B 方块边缘数据（未见二进制串）；无文件名串；与 TileEdge 同构偏移表，见 DATA-TABLES.md §4 |
| `resources/_common/dat/blendomatic_x1.dat` | | 741,518 B 旧版混合数据（未见二进制串）；无文件名串；含 4×4 权重矩阵，见 DATA-TABLES.md §4 |
| `resources/_common/dat/view_icm.dat` | | 327,680 B 视图/色彩管理数据（未见二进制串）；无文件名串；平滑字节表，见 DATA-TABLES.md §4 |
| `resources/_common/dat/shadow.col` | | 1,167 B 阴影颜色（二进制有字面串 0x41bcb53）；已定位读取函数 0x102cf1020（256 个整数→256 字节表），经 0x1033713f8 调用；与世界分册 g_ShadowColor 的关系未证，见 DATA-TABLES.md §2 |
| `resources/_common/dat/UiColors.txt` | | 3,524 B 界面配色（二进制有字面串 0x4188a8e）；界面分册 §5 只写 widgetui/UIColors.json，未写本文件；已定位读取函数 0x102a41d8c（调用 0x102f4f590），151 色、硬编码颜色名，见 DATA-TABLES.md §2 |
| `resources/_common/dat/STemplet.dat` | | 7,208 B 模板数据（未见二进制串）；已定位读取函数 0x103313a48（17 个指针→全局 0x1059ef1d8），由 HUD 对象构造器 0x103312f0c 调用；语义未证，见 DATA-TABLES.md §2 |
| `resources/_common/dat/InterfaceData.pbin / CampaignData.pbin / EntitlementData.pbin` | | 16 / 13,532 / 20,612 B 打包界面/战役/权益数据；3 个读取函数与调用点已定位（FlatBuffers 类型，非渲染规则），见 DATA-TABLES.md §3 |
| `resources/_common/dat/pal_2..6.pal / clf_pal.pal` | | 7 个底色调色板；世界分册只引 presets JSON |
| `resources/_common/drs/graphics/graphics_x1.txt|graphics_x2.txt` | | 旧资源集索引表；未提 |

## 5. 核对边界（重要）

1. 判读基准是本轮五份规范草稿的落盘版本：世界渲染（06:38 第三轮补录后）、渲染总流程（06:04）、世界绘制批次与状态（06:38）、界面与交互（06:36，`spec-ui/FULL-UI-SPEC.md`）、状态与镜头（05:58）。首轮（06:31）只对照前三份；第二轮（06:58）按界面分册与两份第三轮补录重判。**本清单的「覆盖」只表示草稿是否给出了可复核的规则；它不表示规则本身正确或完整。**
2. 旧规范提及次数只是名称匹配（弱证据）：新草稿用了不同的编号体系，旧 351 条里只有 46 条能在新草稿中按原名找到，绝大多数只是因为编号体系不同，不代表规则没有被重写。判断覆盖以本册的逐项判读为准。
3. 不适用项（声音、地图脚本、AI、文档等）列在 `COVERAGE.csv` 中，不计入覆盖统计。
4. 方案本身只采信引擎静态证据；本册只列清对象与归属，不给出任何数值规则，凡本册写的目录、文件名、大小均可用 `data/resource-tree.tsv` 复核。
5. 「未覆盖」的界面、视频类对象不等于它们不存在或无用：界面分册（06:36）全文没有视频章节，也没有清点 drs/interface、cursors、movies 三类资源；这是该分册的范围缺口，已列入 §6 的补写建议。

## 6. 后续动作建议（第二轮重判后）

- **给界面线（spec-ui）补 9 项未覆盖 + 4 项部分**：视频类 3 个着色器（`Video`、`VideoWebM`、`VideoSubtitleElement`）与执行函数 `0x1035188c4` / `0x1010b48e4`；界面线框 `HUDOverlayWires`、`HUDTerrainWires` 与 `HUDIcons`；资源 `drs/interface`、`cursors`、`movies`；以及 `widgetui` / `font` / `mdsf_font` / `mdsf_font_multiple` / `MouseIcon` 5 个着色的程序规则、`widgetui` 入口 `0x103441d14`、`font` 入口 `0x102aa27a0`、drs 资源与 widgetui/textures 清点。
- **给世界线（world-next）**：`TerrainSelect`、`TerrainSolidLayer`、`TerrainWireframe` 3 个地形程序只列名无规则；`TerrainLightmapDebug` 调试路径只列名；地形/水体/精灵/粒子/火星 5 个绘制入口地址（`0x103236d78`、`0x103239068`、`0x10295560c`、`0x10292da48`）尚未被引用；小树替换精灵 `drs/small-trees`（104 sld）未提；`graphics_x1/x2.txt` 索引表未提。M28、M48 已于第三轮补录（已覆盖）。
- **给流程线（spec-flow）**：`0x1029e4d20`（选项表/配置装载）、`0x103784374`（设置读取）、`0x102983408`（渲染线程/任务）三项未覆盖；`0x102907008` 已判为桩，可移出「部分」。
- **给总册的数据表任务**：见 `DATA-TABLES.md`——9 份未定位数据表里，`UiColors.txt`、`TileEdge.Dat`、`STEMPLET.DAT`、`shadow.col` 已找到读取函数与调用方，其余 5 份（FilterMaps、PatternMasks、LoQMaps、BlkEdge、blendomatic_x1、view_icm 中的多数）只有字节特征、加载入口未定位。
- 着色器反射表 `data/shader-reflection.tsv` 可给 spec-fx 的「名字句柄→着色器变量名」对齐用：每个程序还给出调用方函数地址。

