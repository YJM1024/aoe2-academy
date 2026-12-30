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
