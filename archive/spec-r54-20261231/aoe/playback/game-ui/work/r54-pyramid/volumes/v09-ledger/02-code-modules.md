<!-- r54:nav:start -->
# P11 §2 代码模块（53 项）

> r54 金字塔篇文件 · **V09-C02** · 所属卷：[V09　完整性底账与证据附录](README.md)
> 原文逐字保留、未改写：src 载荷块内为源文件原始字节；导航、来源指纹与篇尾链接由 `scripts/build_pyramid.py` 生成。

**来源指纹**

| 项 | 值 |
|---|---|
| 源文件 | `playback/game-ui/work/r53/console/SPEC-FULL.md` |
| 源文件 sha256 | `f32b2e4c427f540d4b0496b1af370d0c96f8296defab58f1ebf76730b531a5e4` |
| 源行区间 | L2690–L2749（60 行） |
| 原文字节 | 10,611 |
| 本篇原文 sha256 | `9e4c0ac73046b64a14adaa81d2df1604eafb527da32d69afdb4245985070b6b0` |

**定位**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V09-C01](01-overview-enumeration.md) · 下一篇：[V09-C03](03-shader-programs.md)

**本篇小目录**（按源文标题行；行号为源文件行号，正文见下方 src 载荷块）

- L2690　2. 代码模块（渲染相关函数族，53 项）

<!-- r54:nav:end -->
<!-- r54:src:start -->
### 2. 代码模块（渲染相关函数族，53 项）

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

<!-- r54:src:end -->
<!-- r54:nav:start -->
---

**导航**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V09-C01](01-overview-enumeration.md) · 下一篇：[V09-C03](03-shader-programs.md)
<!-- r54:nav:end -->
