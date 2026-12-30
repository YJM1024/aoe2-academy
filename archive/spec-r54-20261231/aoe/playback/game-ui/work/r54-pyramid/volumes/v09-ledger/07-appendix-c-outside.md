<!-- r54:nav:start -->
# P13 附录C 旧规范外遗漏候选（完整性证据）

> r54 金字塔篇文件 · **V09-C07** · 所属卷：[V09　完整性底账与证据附录](README.md)
> 原文逐字保留、未改写：src 载荷块内为源文件原始字节；导航、来源指纹与篇尾链接由 `scripts/build_pyramid.py` 生成。

**来源指纹**

| 项 | 值 |
|---|---|
| 源文件 | `playback/game-ui/work/r53/console/SPEC-FULL.md` |
| 源文件 sha256 | `f32b2e4c427f540d4b0496b1af370d0c96f8296defab58f1ebf76730b531a5e4` |
| 源行区间 | L2992–L3110（119 行） |
| 原文字节 | 13,338 |
| 本篇原文 sha256 | `01f2b11743c1e47ecb52db0f146e3d97869e7c93393e6f5e163f8964c9ac7017` |

**定位**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V09-C06](06-appendix-a-hpraw.md) · 下一篇：[V09-C08](08-appendix-b-bridge.md)

**本篇小目录**（按源文标题行；行号为源文件行号，正文见下方 src 载荷块）

- L2992　P13 附录C　旧规范外遗漏候选（完整性核对证据）
- L3000　原文
- L3005　1. 着色器程序：旧合并规范与 canonical 中完全没有出现的 19 个
- L3033　2. 代码模块：旧合并规范未写地址的 25 个（逐项）
- L3037　2.1 旧规范完全未涉及的程序族（实质遗漏候选）
- L3062　2.2 旧规范按语义描述、只缺地址（不算新发现，供索引）
- L3068　3. 资源：旧规范完全没有提到的文件名（15 项文件名/数据组）
- L3097　4. 旧 351 条规范规则名 vs 新草稿
- L3101　5. 处理建议

<!-- r54:nav:end -->
<!-- r54:src:start -->
## P13 附录C　旧规范外遗漏候选（完整性核对证据）

> 旧合并规范完全未出现的 19 个着色程序、25 个代码模块地址、15 组资源与处理建议；用于证明本轮以引擎清单为范围边界、而非沿用旧规范条目。

- 来源分册：`spec-inventory/LEGACY-OUTSIDE.md`（原文标题：旧规范外遗漏候选（LEGACY-OUTSIDE））
- 来源指纹（sha256 前 16 位）：`de39f4514846ef6a`　行数：108　字节：12734　源文件时间：2026-12-29 06:30
- 本部分正文为来源分册原文逐字汇编，仅标题层级下移；未改写、未扩写任何结论。

### 原文
轨道 `r52-spec-inventory`，2026-12-29。口径：旧规范 = `work/p1-spec/p1-arch/merged/SPEC.md`（351 条合并规范）及其各线 canonical（`merged/canonical/*/SPEC.md`），只作核对参考、不作范围边界；判定以「该名称是否在旧合并规范或任一 canonical 分册中被提到」为准（机器计数见 `data/legacy-coverage.tsv`）。

说明：旧规范的部分段落用了不同的叫法（如泛光模糊程序写成集合记法 `bloomfilterhorz{4,8,12,16}`），下面逐项注明这类情况，避免误报。所有条目的详情、归属与覆盖状态见 `COVERAGE.csv`。

### 1. 着色器程序：旧合并规范与 canonical 中完全没有出现的 19 个

逐个核对方式：对 46 个程序名在旧合并规范与 16 份 canonical 分册全文做字面计数，并检查泛化写法。

| 程序 | 旧规范有无 | 说明 | 归属方向 |
|---|---|---|---|
| `HUDOverlayWires` | 无 | 界面覆盖层线框程序；本轮 spec-flow 已写到 HUD 线框批次，但旧规范从未点名该程序 | 界面/叠加层 |
| `HUDTerrainWires` | 无 | 界面地形线框程序 | 界面/叠加层 |
| `TerrainBlend` | 无 | 地形混合层绘制（旧规范只写地形颜色由 TerrainSolid/合成完成，未写此程序） | 地形 |
| `TerrainSelect` | 无 | 地形选择 | 地形（编辑器/调试） |
| `TerrainSolidLayer` | 无 | 地形实心层 | 地形 |
| `Video` | 无 | 视频播放旧路径程序 | 视频 |
| `VideoWebM` | 无 | WebM 视频播放程序 | 视频 |
| `VideoSubtitleElement` | 无 | 视频字幕元素程序 | 视频 |
| `WaterBlend` | 无 | 水体混合程序（旧规范有 Water 与水体逻辑） | 水体 |
| `WaveAnim` | 无 | 水面波纹动画程序 | 水体 |
| `font` | 无 | MSDF 文字程序（旧规范有 MSDF 字形字号结论，但未提 `font` 程序） | 文字 |
| `mdsf_font` | 无 | MSDF 文字多页程序 | 文字 |
| `mdsf_font_multiple` | 无 | 多字库文字程序 | 文字 |
| `bloomfilterhorz8` | 间接（`bloomfilterhorz{4,8,12,16}` 集合记法） | 旧规范已写「8/12/16 抽头分别用对应档位」的结论，只是未逐名写出；不算实质遗漏 | 后处理（已间接覆盖） |
| `bloomfilterhorz12` | 间接（同上） | 同上 | 后处理 |
| `bloomfilterhorz16` | 间接（同上） | 同上 | 后处理 |
| `bloomfiltervert8` | 间接（`bloomfiltervert{4,8,12,16}`） | 同上 | 后处理 |
| `bloomfiltervert12` | 间接 | 同上 | 后处理 |
| `bloomfiltervert16` | 间接 | 同上 | 后处理 |

结论：实质遗漏 13 个（界面线框 2、地形 3、视频 3、水体 2、文字 3），另 6 个属旧规范集合记法已涵盖、不算遗漏。其中界面、视频、文字 6 个要等界面分册补齐；地形 3 个、水体 2 个归本轮世界分册补齐。

### 2. 代码模块：旧合并规范未写地址的 25 个（逐项）

判定口径是「旧合并规范与 canonical 是否含该地址」。注意：旧规范通常按语义描述流程而不写地址，所以「未写地址」本身不等于「旧规范没讲这件事」，须按右侧说明区分。

#### 2.1 旧规范完全未涉及的程序族（实质遗漏候选）

| 地址（本机 Mac 版） | 模块 | 旧规范状态 | 说明 |
|---|---|---|---|
| `0x10290bb08` | 泛光着色器初始化 | 未出现 | 登记 downsample4 与 8 个 bloom 程序。旧规范描述了泛光后用哪些程序，但未写此初始化函数 |
| `0x103235b84` | 着色器名/程序登记表 | 未出现 | 把 22 个着色器名逐一登记为程序（地形、水体、合成等）；旧规范有程序清单但未提登记路径 |
| `0x10295cf20` | 地形混合层纹理生成 | 未出现 | `GenerateBlendTextureLayers`、TerrainBlendVB/IB：CPU 生成混合层纹理。当前世界分册亦未提（M28，未覆盖） |
| `0x10295560c` | 精灵绘制 | 未出现（地址） | 旧规范有大量 SP 规则（精灵顶点、队伍色、描边、阴影），但未写该绘制函数地址；本轮 spec-fx 只覆盖世界入口内的提交，未引此地址 |
| `0x10292da48` | 粒子绘制 | 未出现（地址） | 旧规范有 FX-01/02 等粒子公式；本轮 spec-fx 注公式沿用旧结论 |
| `0x1029200d4` | 精灵/覆盖层类型名表 | 未出现 | 42 条字符串（AtlasFile、CropSpawn、DisplayInFog、IsFire、Layer…）：粒子与精灵定义的数据字段名，是数据表解析的入口 |
| `0x1029e4d20` | 选项解析与配置装载 | 未出现 | 147 条字符串（GameLanguage、DisplayMode、Render3DWater、Particles、GraphicsPreset、字体族名…）：图形选项的读取与默认值 |
| `0x103784374` | 设置读取 | 未出现 | 43 条字符串（DisplayMode、Particles、HealthBarVisibility、字体名、GraphicsPresets）：设置项 → 渲染参数的值来源 |
| `0x103441d14` | 界面控件着色程序入口 | 未出现 | 设 g_Texture/g_ColorOnly/g_FilterEnable 后调 widgetui；旧规范有 widgetui 的 46 处提及但未写入口 |
| `0x102aa27a0` | 文字着色程序入口 | 未出现 | 在 font / mdsf_font / mdsf_font_multiple / mdsf_font_multiples 之间选择；旧规范有 MSDF 结论但未写入口 |
| `0x1035188c4` | 视频播放着色程序 | 未出现 | VideoWebM / videoQuad / VideoSubtitleElement / g_Color |
| `0x1010b48e4` | 视频旧路径 | 未出现 | 登记 Video 程序 |
| `0x103238c64` | 光照贴图调试绘制 | 未出现（地址） | TerrainLightmapDebug；旧规范有 TerrainLightmapDebug 名一次，无规则 |
| `0x1034ef744` | 帧循环分派 | 未出现 | 从消息循环到每帧驱动；本轮 spec-flow §5 已补 |
| `0x100c85fa8` | 时间闸门 | 未出现 | 帧时长判定；本轮 spec-flow §5 已补 |
| `0x1034f0654` | 每帧驱动入口 | 未出现 | 一帧五步；本轮 spec-flow §5 已补 |
| `0x103436be4` | 呈现 | 未出现 | Present 调用链与错误码；本轮 spec-flow §5 已补 |
| `0x1035193d8` | 第二入口 | 未出现 | 另一渲染入口（字符串 g_Texture），调用方未定位；本轮 spec-flow §7 列为未解 1 |
| `0x1029164c4` / `0x102915eb4` | 覆盖层落盘 / HUD 待画批次 | 旧规范出现（5/7 次） | 旧规范称「世界后处理」；本轮 spec-flow 已更正为界面批次（流程分册 §3.5） |
| `0x102916350` / `0x102916240` | HUD 尾段收尾 | 旧规范出现（4/4 次） | 文字块落盘与收尾 |

#### 2.2 旧规范按语义描述、只缺地址（不算新发现，供索引）

`0x10290c5c0`（主帧函数）、`0x102906398`（选项映射）、`0x103437850`（常驻缓冲）、`0x10290d2dc`（调色板上传）、`0x10290c360`（全屏四边形重建）、`0x102907008`（帧函数调用的桩）、`0x103434bcc`（清三表）、`0x1034372c0`（绑目标）、`0x10290ad10`（表面创建）、`0x10290ced0`（抗锯齿）、`0x10290e7b0`（泛光）、`0x102957910`（世界入口）、`0x102957e94`（派发器）、`0x103437944`（状态组）、`0x103434b6c`（顶点/索引缓冲）、`0x103236d78`/`0x103239068`/`0x10323894c`（地形/水体程序常量，本轮世界分册有描述但未写地址）、`0x102912148`（HUD 顶点文字批次）、`0x102960114`（光照贴图）、`0x1029a5840`（文字排版）、`0x102982cd8`（小部件顶点）、`0x102983408`（渲染线程）、`0x10291ffbc`（特效/精灵表解析）、`0x10343753c`（默认目标）、`0x10290c570`（界面批次预备，本轮 spec-flow §2 已补）。

说明：其中 `0x102912148`、`0x103236d78`、`0x103239068`、`0x10323894c`、`0x102957910` 等在本轮 world/flow/spec-fx 已有规则描述，本表只看「旧规范有没有写地址」。逐项覆盖状态以 `COVERAGE.csv` 为准。

### 3. 资源：旧规范完全没有提到的文件名（15 项文件名/数据组）

逐项按文件名在旧合并规范中字面计数：

| 文件 / 资源 | 旧规范 | 说明 | 本轮分册应落入 |
|---|---|---|---|
| `resources/_common/dat/FilterMaps.dat`（300,124 B） | 无 | 过滤图数据；二进制串表中没有该文件名，加载者未定位 | 世界/地形（疑与地形过滤有关，身份未证） |
| `resources/_common/dat/PatternMasks.dat`（164,000 B） | 无 | 图案遮罩；无字面串 | 世界/地形 |
| `resources/_common/dat/LoQMaps.dat`（124,623 B） | 无 | 低质量/远景图；无字面串 | 世界/地形 |
| `resources/_common/dat/TileEdge.Dat`（209,287 B） | 无 | 瓦片边缘；二进制有字面串 `0x4214daf`，可追调用方 | 世界/地形 |
| `resources/_common/dat/BlkEdge.Dat`（84,471 B） | 无 | 方块边缘；无字面串 | 世界/地形 |
| `resources/_common/dat/blendomatic_x1.dat`（741,518 B） | 无 | 旧版混合数据；无字面串 | 世界/地形 |
| `resources/_common/dat/view_icm.dat`（327,680 B） | 无 | 视图/色彩管理数据；无字面串 | 色彩 |
| `resources/_common/dat/shadow.col`（1,167 B） | 无 | 阴影颜色；二进制有字面串 `0x41bcb53`；本轮世界分册把 g_ShadowColor 记为合成常量，未提该文件 | 世界/光影 |
| `resources/_common/dat/STemplet.dat`（7,208 B） | 无 | 模板数据；无字面串 | 世界/地形（用途未证） |
| `resources/_common/dat/InterfaceData.pbin`（16 B）、`CampaignData.pbin`（13,532 B）、`EntitlementData.pbin`（20,612 B） | 无 | 打包的界面/战役/权益数据 | 界面 |
| `resources/_common/dat/pal_2..6.pal`、`clf_pal.pal`（7 个） | 无 | 底色调色板 | 色彩/精灵 |
| `resources/_common/dat/UiColors.txt`（3,524 B） | 无 | 界面配色；二进制有字面串 `0x4188a8e` | 界面 |
| `resources/_common/drs/graphics/graphics_x1.txt`、`graphics_x2.txt` | 无 | 旧资源集索引表（精灵表名→条目） | 精灵/资源装载 |
| `resources/_common/drs/small-trees/`（104 个 sld） | 无 | 小树替换精灵 | 精灵 |
| `resources/_common/fonts/` 具体构成（`combined.box`/`combined.txt`、`combined_sansserif_*` 6 页、`georgia_european_0000.DDS`、`basic_bold_16.fnt/.dds`、18 个 ttf） | 无（仅 MSDF 一次） | 旧规范有「中文走 combined MSDF，6 页 2048²，7755 字形」，但未列文件与另一套 sansserif / 西文字体 / 字库文件 | 文字/界面 |
| `resources/_common/cursors/`（60 个 .cur，32/48 px 两档） | 无 | 鼠标光标；二进制有 MouseIcon 程序 | 界面 |
| `resources/_common/movies/intro_feral.webm`、`aoeiide_titlevideo.webm/.wmv` | 无 | 片头与标题影片 | 视频/界面 |
| `resources/_common/palettes/` 具体构成（b_* 文明调色板 13、player color、n_*.palx 5、spritecolors(.json)、色觉辅助 4 套 conf 与 2 个 json） | 仅 `spritecolors` 6 次 | 旧规范提到 spritecolors.json，但未列文明调色板、player color、色觉辅助配置 | 色彩/精灵 |
| `resources/_common/terrain/textures`（85 DDS）、`terrain/blends`（10 PNG）、`terrain/masks`（26 PNG） | 目录名未出现（旧规范用文字描述地形纹理） | 旧规范描述地形但未列文件名与数量 | 地形（本轮世界分册已覆盖规则） |
| `resources/_common/terrain/water` 单文件（skydome 1–4、normal 0–3、seaFloor、waterSurface、hack_* 等 35 个） | 未逐文件 | 本轮世界分册按水体类型描述 | 水体 |

注：`lightMaps.dat` 在旧规范出现 2 次（旧规范标为未解），本轮世界分册 §10.4 补充为「文件存在、加载入口未定位」；`water_def.json`、`colorcorrection.json`、`spritecolors` 旧规范有提及，不算遗漏。

### 4. 旧 351 条规范规则名 vs 新草稿

`data/old-rule-coverage.tsv` 显示 351 条旧规则编号中只有 46 条能在本轮三份草稿中按编号原文命中（CAM 9、COL 21、ENG 6、FOG 4、ST 2、TER 3、FX 1、HUD 0、MEN 0、MUS 0、OV 0、SFX 0、SP 0、CTL 0、VOI 0）。这不是「旧规则大量丢失」的证据：新草稿用了自己的编号与章节，逐条旧规则是否被重写要以 §1–§3 的对象级核对为准。旧规范中的界面、菜单、叠加、声音、语音、控制条目，本轮只覆盖了流程与状态，须由对应分册（spec-ui、音频线）落盘后再核对。

### 5. 处理建议

1. 13 个实质遗漏的程序（界面线框 2、地形 3、视频 3、水体 2、文字 3）交对应分册补写规则与调用点；6 个泛光档位由世界分册按档位合并描述即可，无需单列。
2. 旧规范未写地址但本轮已写规则的程序，由分册在证据索引中补地址，便于复核。
3. 9 份未证身份的二进制表交世界/地形线定位加载者（先追有字面串的 TileEdge.Dat、shadow.col、UiColors.txt）。
4. 字体/光标/影片/文明调色板等界面资源清单交 spec-ui 分册，落盘后回填 `COVERAGE.csv` 状态。


---

<!-- r54:src:end -->
<!-- r54:nav:start -->
---

**导航**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V09-C06](06-appendix-a-hpraw.md) · 下一篇：[V09-C08](08-appendix-b-bridge.md)
<!-- r54:nav:end -->
