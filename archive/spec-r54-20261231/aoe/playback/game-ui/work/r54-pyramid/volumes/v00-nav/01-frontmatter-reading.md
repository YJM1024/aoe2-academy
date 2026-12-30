<!-- r54:nav:start -->
# 卷首导言、读法（三条）、本总册目录、来源清单与指纹

> r54 金字塔篇文件 · **V00-C01** · 所属卷：[V00　导航与卷首](README.md)
> 原文逐字保留、未改写：src 载荷块内为源文件原始字节；导航、来源指纹与篇尾链接由 `scripts/build_pyramid.py` 生成。

**来源指纹**

| 项 | 值 |
|---|---|
| 源文件 | `playback/game-ui/work/r53/console/SPEC-FULL.md` |
| 源文件 sha256 | `f32b2e4c427f540d4b0496b1af370d0c96f8296defab58f1ebf76730b531a5e4` |
| 源行区间 | L1–L59（59 行） |
| 原文字节 | 5,042 |
| 本篇原文 sha256 | `04b08ca87196ff6326df85f7d285a7538be512160364b111a5e904cfe1678df1` |

**定位**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：无 · 下一篇：[V00-C02](02-flow-index-completeness.md)

**本篇小目录**（按源文标题行；行号为源文件行号，正文见下方 src 载荷块）

- L1　原版游戏逻辑规范 · 总册（完整版）
- L9　读法（三条）
- L21　本总册目录
- L39　来源清单与指纹

<!-- r54:nav:end -->
<!-- r54:src:start -->
# 原版游戏逻辑规范 · 总册（完整版）

> 汇编：r53-console（父 lead，树 tree-6ea798a7a5b603dd）；生成时间：2026-12-29 10:15（CST）。
> 性质：**只读汇编**。本总册把 r52 各分册按「一帧从入口到屏幕」的整体流程编排为一部统一文本；
> 正文为各分册原文逐字汇编（仅标题层级下移），不新增、不改写、不扩大任何结论。
> 证据等级沿用各分册自定口径：已证（引擎）/ 已证（数据）/ 待证 / 未解（或 [U] 未证）。
> 未证与未闭合条目统一另表见 `OPEN-ITEMS.md`（同目录），来源指纹与条目统计见 `COMPLETENESS.md`。

## 读法（三条）

第一，按流程定位。先看 `流程索引` 找到当前问题落在哪一阶段（清表、世界、HUD、合成、抗锯齿、泛光、最终拷贝、界面尾段、呈现），
再到对应部分读该阶段的规则。每个阶段的进入条件、目标表面、输入输出与跳转判据以 P01 为准。

第二，看编号与等级。每条规则都有原分册编号与证据等级；编号形如 COL-xx（颜色/合成）、FOG-x（雾）、SP/FX（精灵/特效）、
UI-xx/MEN-xx/OV-xx（界面）、AUD-xx（声音）、CAM-xx/VIDEO-xx/TIME-xx/VIEW-xx/SCRIPT-xx（状态时间）、DT-xx（数据表）。
等级为「已证」者可作实现依据；为「待证」「未解」者只能作为边界记录，不得进入正式实现。

第三，看更正与边界。若干旧规范条目在 r52 已被更正（P01 §6、P03 §12.5、P04 §6、P06 §11、P05 §2），
引用旧文时以本总册的更正后表述为准；未闭合项汇总在 `OPEN-ITEMS.md`，不得用推断补位。

## 本总册目录

- 卷首：读法、来源清单、流程索引、完整性核对（底账统计）、更正与边界速览、规则编号索引
- **P01　总流程：一帧从入口到屏幕**　← `spec-flow/PIPELINE.md`（232 行）
- **P02　状态、时间、镜头与投影**　← `spec-state/SPEC.md`（181 行）
- **P03　世界渲染：合成、光照、可见度与雾**　← `world-next/WORLD-RENDER-SPEC.md`（459 行）
- **P04　世界绘制：批次、精灵、特效与覆盖层共用渲染状态**　← `spec-fx/SPEC-WORLD-PASS.md`（156 行）
- **P05　槽名对齐与旧精灵/特效规范复核（证据）**　← `spec-fx/evidence/ALIGN-LEGACY-FINDINGS.md`（185 行）
- **P06　界面与交互**　← `spec-ui/FULL-UI-SPEC.md`（405 行）
- **P07　声音：配乐、音效、语音与混音**　← `audio-mix/REPORT.md`（361 行）
- **P08　图形后端：渲染器状态选择、状态库构造与 begin/end**　← `backend/SPEC-BACKEND.md`（216 行）
- **P09　数据表加载与语义（DT 规则册）**　← `data-tables/SPEC-DATA-TABLES.md`（68 行）
- **P10　未证数据表的静态定位（子报告）**　← `spec-inventory/DATA-TABLES.md`（87 行）
- **P11　全量清单：渲染相关模块、着色程序与资源（完整性底账）**　← `spec-inventory/INVENTORY.md`（296 行）
- **P12　附录A　血条整数血量的规范条目候选（未生效，仅供采用）**　← `hpraw/SPEC-ENTRY-hp-int.md`（41 行）
- **P13　附录C　旧规范外遗漏候选（完整性核对证据）**　← `spec-inventory/LEGACY-OUTSIDE.md`（108 行）
- 附录B　未闭合项总表（`OPEN-ITEMS.md`）、完成度统计（`COMPLETENESS.md`）

## 来源清单与指纹

| 部分 | 来源分册（work/r52/ 下） | 行数 | 字节 | 来源文件时间 | sha256 前 16 位 |
|---|---|---|---|---|---|
| P01 | `spec-flow/PIPELINE.md` | 232 | 38036 | 2026-12-29 09:41 | `d6f9a3952ccf7625` |
| P02 | `spec-state/SPEC.md` | 181 | 20328 | 2026-12-29 05:58 | `c5ebb5b239d5b29e` |
| P03 | `world-next/WORLD-RENDER-SPEC.md` | 459 | 57694 | 2026-12-29 10:13 | `3961ebe42544c83e` |
| P04 | `spec-fx/SPEC-WORLD-PASS.md` | 156 | 24241 | 2026-12-29 09:13 | `2bc2f07ed8a47039` |
| P05 | `spec-fx/evidence/ALIGN-LEGACY-FINDINGS.md` | 185 | 25771 | 2026-12-29 09:10 | `8c980d2f1f570011` |
| P06 | `spec-ui/FULL-UI-SPEC.md` | 405 | 77380 | 2026-12-29 10:10 | `8c877c04da95bbe5` |
| P07 | `audio-mix/REPORT.md` | 361 | 69067 | 2026-12-29 07:45 | `245cae31eb34c215` |
| P08 | `backend/SPEC-BACKEND.md` | 216 | 17143 | 2026-12-29 09:38 | `ec939f47f6615a66` |
| P09 | `data-tables/SPEC-DATA-TABLES.md` | 68 | 8533 | 2026-12-29 09:27 | `f54e8153282d92c5` |
| P10 | `spec-inventory/DATA-TABLES.md` | 87 | 12469 | 2026-12-29 07:03 | `46e5fdf3729cc9f2` |
| P11 | `spec-inventory/INVENTORY.md` | 296 | 42334 | 2026-12-29 10:11 | `76c0f6e7d5f334fe` |
| P12 | `hpraw/SPEC-ENTRY-hp-int.md` | 41 | 5892 | 2026-12-29 05:03 | `c4782b73aa227779` |
| P13 | `spec-inventory/LEGACY-OUTSIDE.md` | 108 | 12734 | 2026-12-29 06:30 | `de39f4514846ef6a` |

来源说明：以上文件是 r52 轮各线（引擎静态分析）落盘的分册原文；正文逐字汇编，未删节；其中 P08（图形后端）与 P09（数据表）已为重读后的终稿版本，覆盖范围以各自原文明示的边界为准。


<!-- r54:src:end -->
<!-- r54:nav:start -->
---

**导航**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：无 · 下一篇：[V00-C02](02-flow-index-completeness.md)
<!-- r54:nav:end -->
