# r52-spec-inventory 交付摘要（给 Lead）

日期：2026-12-29。任务：P1-inventory（引擎渲染全量清单与完整性核对底账）。全部为只读静态分析，未启动游戏/Capture Age，未改他人目录，未删文件。产出均在 `playback/game-ui/work/r52/spec-inventory/`。

## 交付物

| 文件 | 内容 |
|---|---|
| `INVENTORY.md` | 核对底账：141 项（代码模块 50、着色器程序 46 / 87 文件、资源组 45）逐项列出位置、用途、覆盖状态与依据；含枚举方法、原始数据表索引、核对边界与补写建议 |
| `COVERAGE.csv` | 逐项覆盖核对表：`item_id, category, item, location, scale, callers, status, note`；status ∈ 已覆盖 / 部分 / 待查 / 未覆盖 / 不适用 |
| `LEGACY-OUTSIDE.md` | 旧规范（merged SPEC + canonical 16 分册）完全没提到的渲染相关代码与资源，分「实质遗漏」与「旧规范按语义写过、只缺地址」两类 |
| `SUMMARY-TO-LEAD.md` | 本文件 |
| `data/` | 原始数据：fn_strings（45,136 个函数的字符串）、render-fns（3,542 个渲染相关函数）、shader-files、shader-reflection（88 行 / 370 常量变量）、resource-tree（25,715 文件）、resource-stats（21 组）、shader-coverage、shader-mentions、legacy-coverage、old-rule-coverage（旧 351 条名称命中）、baseline-docs（三份草稿 SHA-256） |
| `scripts/` | `build_coverage.py`（生成 COVERAGE.csv）、`build_inventory_md.py`（生成 INVENTORY.md）及枚举用工具脚本 |

## 核对结论

- 对照基准：本轮已落盘的 `world-next/WORLD-RENDER-SPEC.md`、`spec-flow/PIPELINE.md`、`spec-state/SPEC.md`，以及 06:15 落盘的 `spec-fx/SPEC-WORLD-PASS.md`（世界入口与派发器已因此从「部分」升为「已覆盖」）。三份主草稿的 SHA-256 记在 `data/baseline-docs.txt`，落盘后若有改动需重判。
- 总数 141 项：已覆盖 57、部分 23、待查 32、未覆盖 21、不适用 8。
  - 代码模块 50：已覆盖 25、部分 13、待查 10、未覆盖 2（M28 地形混合层纹理生成 `0x10295cf20`、M48 第二入口 `0x1035193d8`）。
  - 着色器 46：已覆盖 24、部分 4（HUDStatusBars、MouseIcon、font、widgetui 只在归属表出现名字）、待查 11（界面/视频/文字/调试类）、未覆盖 7（Test*/ImGui/colorPT 测试类，非正式路径）。
  - 资源组 45：已覆盖 8、部分 6、待查 11、未覆盖 12、不适用 8。
- **关键缺口 1（界面线）**：`spec-ui` 截至本册定稿（06:30）没有任何规范文档落盘（只有 notes/、data/、evidence/）。因此 32 项「待查」不等于遗漏，主要是界面、视频、文字、设置、光标、影片——必须在 spec-ui 落盘后回填重判。
- **关键缺口 2（旧规范外遗漏）**：19 个着色器程序在旧合并规范与 canonical 中完全没出现；去掉 6 个被旧规范用集合记法 `bloomfilterhorz/vert{4,8,12,16}` 涵盖的泛光档位，实质遗漏 13 个：界面线框 HUDOverlayWires、HUDTerrainWires；地形 TerrainBlend、TerrainSelect、TerrainSolidLayer；视频 Video、VideoWebM、VideoSubtitleElement；水体 WaterBlend、WaveAnim；文字 font、mdsf_font、mdsf_font_multiple。
- **关键缺口 3（未证数据表）**：`resources/_common/dat/` 中 9 份二进制表（FilterMaps、PatternMasks、LoQMaps、TileEdge、BlkEdge、blendomatic_x1、view_icm、shadow.col、STemplet）在旧规范与本轮三份草稿中都没有出现。其中 TileEdge.Dat（字面串 `0x4214daf`）、shadow.col（`0x41bcb53`）、UiColors.txt（`0x4188a8e`）在二进制里有字面串，可优先追调用方；其余无字面串，需要从读取路径追。
- 旧规范 351 条规则编号中 46 条在新草稿按原文命中（CAM 9、COL 21、ENG 6、FOG 4、ST 2、TER 3、FX 1，其余 0）。这是编号体系不同造成的弱证据，不代表旧规则丢失；界面/菜单/叠加/声音/控制类旧条目需对应分册落盘后再对账。
- 发现并已告知 `r52-world-next` 的两处事实校正（已由其写入 06:05 版）：`lightMaps.dat` 确实存在（`resources/_common/dat/`，73,800 B，72 字节头 + 18×64×64 字节），Pompeii 模式有自己的 `water_def.json`/`colorcorrection.json` 与 `b_pompeii_*.pal`；此外 `antialias` 可能属「条件段」而非无条件段（供流程线复核）。
- 已提供给 `r52-world-next` 的着色器归属结论：合成只走 CombineTerrainSpriteSMP；泛光/降采样/抗锯齿/CopyDirect 为后处理；世界阶段其余程序为地形类、水体类、精灵类、粒子/火星类；没有独立的「可见度上传」着色器。

## 需要 Lead 知道 / 决定的

1. spec-ui 落盘后，请让该线或本线回填 `COVERAGE.csv` 的 32 行「待查」并重生成 `INVENTORY.md`（`python3 scripts/build_inventory_md.py`）。
2. 世界分册可补写 M28（`0x10295cf20`，GenerateBlendTextureLayers）与 M48（第二入口）两处未覆盖项，以及若干「只有名称没有规则」的着色器。
3. 若要定位 9 份未证数据表，建议单独派一个有静态逆向时间的子任务；本线的清单已把文件名、大小、字面串地址与归属方向都列清，可直接作为开工输入。

---

# 第二轮（06:36 spec-ui 落盘后重判 + 数据表定位，07:04）

## 重判结果（COVERAGE.csv 141 项）

- 已覆盖 63（+6）、部分 33（+10）、待查 1（−31）、未覆盖 36（+15）、不适用 8（数据表定位后再把 UiColors.txt 的「待查」落为「未覆盖」）。
- 按类：代码模块 已覆盖 29 / 部分 16 / 未覆盖 5；着色器 已覆盖 25 / 部分 8 / 未覆盖 13；资源 已覆盖 9 / 部分 9 / 待查 1 / 未覆盖 18 / 不适用 8。
- 升级为已覆盖：HUDStatusBars（界面 OV-02）、M28（世界 §11.1）、M29（世界 §5.1）、M48（流程 §5.3）、M09（流程 §6 桩）、R36（界面 UI-01..16）。
- 原来「待查」的界面项现按界面分册 06:36 版判：**视频类完全没写**（Video/VideoWebM/VideoSubtitleElement 3 程序 + M40/M41；R17 movies、R42 语言影片亦未提）；界面线框 HUDOverlayWires/HUDTerrainWires、HUDIcons 无提及；drs/interface、cursors 无清点；widgetui/font/mdsf_font 只有文字与控件规则、未写着色程序名与常量 → 部分。
- 仅剩 1 项「待查」：R20 lightMaps.dat（世界分册标「文件存在、加载入口未定位」）。R29 UiColors.txt 已定位读取函数但界面分册未写，记为「未覆盖」。

## 数据表（DATA-TABLES.md）

- 已定位 4 份：UiColors.txt→读取 0x102a41d8c / 调用 0x102f4f590（151 色、软硬编码颜色名 + 报错串）；TileEdge.Dat→0x1033134e4、STEMPLET.DAT→0x103313a48，两者均由 HUD 对象构造器 0x103312f0c 唯一调用；shadow.col→0x102cf1020 读 256 个整数成字节表，由 0x1033713f8 内的 0x1033715a4 调用。另 3 个 .pbin 的读取函数与调用点在 §3（FlatBuffers 类型，非渲染规则）。
- 未定位 6 份（FilterMaps、PatternMasks、LoQMaps、BlkEdge、blendomatic_x1、view_icm）：全二进制 ASCII 与 UTF-16 均 0 次字面串、数据段无函数指针；给出字节结构线索（偏移表/成对记录/权重矩阵/调色映射）。倾向「本机当前版可能不读」，但未取到不读证据，按未解登记。

## 归属建议

- 界面线：UiColors.txt（§5 现只写 UIColors.json）、STemplet.dat、TileEdge.Dat、3 个 .pbin 入口登记；视频三程序 + M40/M41 + movies 两资源；HUDOverlayWires/HUDTerrainWires/HUDIcons；drs/interface、cursors；widgetui/font/mdsf_font* 的程序规则。
- 世界线：TerrainSelect/TerrainSolidLayer/TerrainWireframe 与 TerrainLightmapDebug 规则；地形/水体/精灵/粒子/火星绘制入口地址；small-trees；graphics_x1/x2.txt；shadow.col 的 256 项表与 g_ShadowColor 的关系。
- 流程线：0x1029e4d20 选项表、0x103784374 设置读取、0x102983408 渲染线程 三项未覆盖。

---

# 第三轮重判（r53-inventory，2026-12-29 10:08 落盘；判读基准截至 10:10）

## 重判结果（COVERAGE.csv，141 → 144 项）

- 总数 **144**（新增 3 项）：**已覆盖 95、部分 28、待查 0、未覆盖 11、不适用 10**。
- 与第二轮 07:04 对比（141 项：已覆盖 63、部分 33、待查 1、未覆盖 36、不适用 8）：已覆盖 +32、部分 −5、待查 −1、未覆盖 −25、不适用 +2（含 1 项被证据否定的旧线索与 1 项位置更正）。
- 按类：着色器 46 项——已覆盖 39、未覆盖 7；代码模块 53 项——已覆盖 40、部分 9、未覆盖 3、不适用 1；资源 45 项——已覆盖 16、部分 19、未覆盖 1、不适用 9。
- 判读基准：界面 `spec-ui/FULL-UI-SPEC.md`（10:10，405 行，含 UI-26/27/28/29/30）、流程 `spec-flow/PIPELINE.md`（09:41）、世界 `world-next/WORLD-RENDER-SPEC.md`（07:36，含 §11–§12）、`spec-fx/SPEC-WORLD-PASS.md`（09:13）与 `evidence/ALIGN-LEGACY-FINDINGS.md`（09:10）、后端 `backend/SPEC-BACKEND.md`（09:38 定稿）、数据表 `data-tables/SPEC-DATA-TABLES.md`（09:27 终稿）、声音 `audio-mix/REPORT.md`（07:45）、状态 `spec-state/SPEC.md`（05:58）。指纹见 `data/baseline-docs-r53.txt`。
- 改判日志：`data/rejudge-log-r53.tsv`（49 条：46 项已存条目改判 + 3 项新增）；生成脚本 `scripts/rejudge_r53.py`、`scripts/build_inventory_md_r53.py`；旧版备份 `data/COVERAGE-r52-0704.csv`、`data/INVENTORY-r52-0705.md`、`data/SUMMARY-TO-LEAD-r52.md`。

## 旧规范外实质遗漏的 13 个着色器：一一对应

| 遗漏着色器 | 07:04 状态 | 10:08 状态 | 对应规则 |
|---|---|---|---|
| HUDOverlayWires | 未覆盖 | 已覆盖 | UI-19 + UI-26：顶点色直通、alpha 置 1；R1 线批次 0x10291612c |
| HUDTerrainWires | 未覆盖 | 已覆盖 | UI-19 + UI-26：v2.w==50/51 特殊路径；J 待画批次 0x102915f38 |
| TerrainSelect | 部分 | 已覆盖 | 世界 §12.1：逐指令、绘制入口、g_SelectionIntensity |
| TerrainSolidLayer | 部分 | 已覆盖 | 世界 §12.1：叠层公式、帧段、g_OverlayForEdges |
| Video | 未覆盖 | 已覆盖 | UI-21：vs 直通 + ps sample、alpha 置 1（无直接调用方） |
| VideoWebM | 未覆盖 | 已覆盖 | UI-21：同形，videoQuad 几何，构造 0x1035188c4 |
| VideoSubtitleElement | 未覆盖 | 已覆盖 | UI-21：单通道贴图 × 字色 alpha，g_Color |
| font | 部分 | 已覆盖 | UI-20：文字入口 0x102aa27a0 四程序选择与规则 |
| mdsf_font | 部分 | 已覆盖 | UI-20：常量与 ps 规则 |
| mdsf_font_multiple | 部分 | 已覆盖 | UI-20：多页 MSDF、六纹理槽按 v2.x 选页 |
| TerrainBlend | 已覆盖 | 已覆盖 | 世界 §3/§4 沿用（本轮未改） |
| WaterBlend | 已覆盖 | 已覆盖 | 世界 §5 沿用（本轮未改） |
| WaveAnim | 已覆盖 | 已覆盖 | 世界 §5 沿用（本轮未改） |

此外本轮同步升为已覆盖的还有：`HUDIcons`、`MouseIcon`（UI-18）、`widgetui`（UI-17）、`TerrainWireframe`（世界 §12.1），合计 14 个着色器升级。7 个未覆盖的测试/调试着色器（ImGui_SLD、ImGui_SMX、TestPositionColorRot、TestPositionUv、TransformPCT、TriangleTest、colorPT）无调用方、无正式画面路径。

## 两条被证据否定的旧底账

- **M41 `0x1010b48e4`「视频旧路径」→ 不适用**：UI-21 更正，该函数是下拉/枚举的显示文本选择函数，不产生着色程序调用；`Video` 程序无直接调用方。
- **R45 `graphics_x1/x2.txt` → 不适用（位置更正）**：世界分册 §12.3 称位于 `drs/graphics/` 且本机不含；实查在 `resources/_common/drs/graphics_x1.txt`（137 B、6 行）与 `graphics_x2.txt`（491 B、22 行），是纯文本分类标题（Buildings 等），程序无字面引用，非渲染规则数据。

## 新增 3 项

- **M51** 粒子系统（ParticleManager）构造/初始化/析构/列表提交 `0x10292ca80 / 0x10292d068 / 0x10292d06c / 0x102931198`——UI-28 改判：原「界面线框对象」[0x105695e48] 实为粒子系统；已覆盖。
- **M52** 精灵渲染上下文与三程序注册 `0x102955558 / 0x10295560c`——spec-fx §4 与 ALIGN §1.1；已覆盖。
- **M53** 通用着色程序构造与常量句柄 `0x1034387e4 / 0x10343a20c`——UI-17/19/20/28 与 ALIGN §1；已覆盖。

## 升级为已覆盖的其他项

- 着色器：上表 14 个。
- 代码模块：M19 泛光着色器初始化（流程 §3.8）、M25 着色器程序登记表（世界 §12.1 十对象十槽位）、M26 地形瓦片绘制（世界 §12.2 已引）、M31 精灵绘制（spec-fx §4/§6 已引）、M33 粒子绘制（UI-28）、M38 widgetui 入口（UI-17）、M39 文字入口（UI-20）、M40 视频构造（UI-21）。
- 资源：R05 wpfg（UI-25）、R15 cursors（UI-18/UI-25）、R24 TileEdge.Dat（UI-23）、R29 UiColors.txt（UI-22/UI-27）、R30 STemplet.dat（UI-23）、R31 三份 pbin（UI-29）、R37 widgetui/textures（UI-25）。
- 部分或未覆盖 → 部分：R02 drs/interface、R04 small-trees、R17 movies、R20 lightMaps、R21/22/23/25/26/27 六无名表中之五与 lightMaps、R28 shadow.col、R42 语言影片、M27/M30/M32/M34/M35/M36/M42/M45/M49。

## 仍缺项（交总册）

1. **未覆盖 11 项**：7 个测试/调试着色器（无正式路径）；**M37 `0x103784374` 设置读取**、**M43 `0x102982cd8` 小部件顶点/文字**、**M44 `0x102983408` 渲染线程/任务**、**R32 `pal_2..6.pal`/`clf_pal.pal`**。
2. **部分 28 项**：M27 的 `0x103239068` 未被引；M32 `0x1029200d4` 被 ALIGN 指为 FX-21 Timer 解析所在（旧称「精灵覆盖层提交」未被证实）；数据表类为「读取入口已证、语义/消费者未证」（R20–R28、R13/R14/R16/R17/R38/R39/R42 等）；R02/R04 已清点但入口或读取方未闭合。
3. 数据表未闭合：DT-U-01..05（六无名表与 lightMaps 的加载入口/语义、TileEdge/STemplet 字段语义、shadow.col 消费者、lightMaps 用途）；UI-27 内置 151 色仍差 12 个名字；UI-30 已闭合 `hud_style` 皮肤拼接点。
4. **给 r53-console**：可直接按本版 `COVERAGE.csv` 与 `INVENTORY.md` 重建总册 P11 与卷首完整性章（144 项：已覆盖 95 / 部分 28 / 未覆盖 11 / 不适用 10 / 待查 0）。

## 口径与边界

- 本线只读各分册与游戏安装目录，未改任何分册、未改交付代码、未删文件、未启动游戏。
- 覆盖状态只表示「最新分册是否给出了可复核的规则」，不表示规则本身正确或完整；「部分」包含分册仍自列未闭合的项。
