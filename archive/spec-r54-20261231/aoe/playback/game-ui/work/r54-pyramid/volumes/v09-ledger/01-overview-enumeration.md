<!-- r54:nav:start -->
# P11 一页结论与 §1 枚举方法

> r54 金字塔篇文件 · **V09-C01** · 所属卷：[V09　完整性底账与证据附录](README.md)
> 原文逐字保留、未改写：src 载荷块内为源文件原始字节；导航、来源指纹与篇尾链接由 `scripts/build_pyramid.py` 生成。

**来源指纹**

| 项 | 值 |
|---|---|
| 源文件 | `playback/game-ui/work/r53/console/SPEC-FULL.md` |
| 源文件 sha256 | `f32b2e4c427f540d4b0496b1af370d0c96f8296defab58f1ebf76730b531a5e4` |
| 源行区间 | L2633–L2689（57 行） |
| 原文字节 | 6,291 |
| 本篇原文 sha256 | `93b353005dc148e6659df435ee8e66acdcbca18088bd421a3b767bb2e08b7c6a` |

**定位**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V08-C02](../v08-data/02-unproven-tables.md) · 下一篇：[V09-C02](02-code-modules.md)

**本篇小目录**（按源文标题行；行号为源文件行号，正文见下方 src 载荷块）

- L2633　P11 全量清单：渲染相关模块、着色程序与资源（完整性底账）
- L2641　原文
- L2644　0. 一页结论
- L2674　1. 枚举方法与原始数据

<!-- r54:nav:end -->
<!-- r54:src:start -->
## P11 全量清单：渲染相关模块、着色程序与资源（完整性底账）

> 完整性核对的底账：代码模块、46 个着色程序/87 个文件、渲染资源组与覆盖状态。本册各部分的覆盖情况以此表为准。

- 来源分册：`spec-inventory/INVENTORY.md`（原文标题：原版引擎渲染全量清单（完整性核对底账）· 第三轮重判版）
- 来源指纹（sha256 前 16 位）：`76c0f6e7d5f334fe`　行数：296　字节：42334　源文件时间：2026-12-29 10:11
- 本部分正文为来源分册原文逐字汇编，仅标题层级下移；未改写、未扩写任何结论。

### 原文
轨道 `r53-inventory`（r52-spec-inventory 续作），2026-12-29。只读静态分析：从本机原版 Mac 可执行文件、`resources/_common/shaders/d3d11/` 与资源目录枚举，不含实机取证。本册是**核对底账**：列清原版引擎里与画面渲染有关的代码模块、着色器、资源，以及当前一轮规范分册对每一项的覆盖状态。它本身不定义任何游戏规则；规则见各规范分册。

### 0. 一页结论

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

### 1. 枚举方法与原始数据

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

<!-- r54:src:end -->
<!-- r54:nav:start -->
---

**导航**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V08-C02](../v08-data/02-unproven-tables.md) · 下一篇：[V09-C02](02-code-modules.md)
<!-- r54:nav:end -->
