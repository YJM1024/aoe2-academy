# 总册完整性与汇编记录

> 生成：2026-12-29 10:15　汇编脚本：`scripts/build_console.py`（只读源文件）

## 1. 来源覆盖（全部正式分册已汇编）

| 部分 | 标题 | 来源 | 行数 | 字节 | sha256（完整） | 编号族（出现次数） |
|---|---|---|---|---|---|---|
| P01 | 总流程：一帧从入口到屏幕 | `spec-flow/PIPELINE.md` | 232 | 38036 | `d6f9a3952ccf7625dc1f759f42d6d81cd59f4b67d03967d149787d697e96138d` | UI-28:9 ENG-12:4 ENG-17:2 ENG-18:2 ENG-07:1 ENG-16:1 ENG-19:1 U-02:1 |
| P02 | 状态、时间、镜头与投影 | `spec-state/SPEC.md` | 181 | 20328 | `c5ebb5b239d5b29e4d104096b241ada9dfdd74bb4a764e2b3a915df0c3c3acdb` | CAM-21:5 CAM-20:3 CAM-23:3 U-1:3 U-2:3 CAM-24:2 VIDEO-02:2 CAM-01:1 |
| P03 | 世界渲染：合成、光照、可见度与雾 | `world-next/WORLD-RENDER-SPEC.md` | 459 | 57694 | `3961ebe42544c83e6dff54e433a9b34d1010ee6ff8a1a752a6d5f98d6d7a4105` | COL-01:6 COL-02:5 FOG-01:5 FOG-3:5 COL-09:4 COL-U-01:4 COL-U-07:4 COL-U-08:4 |
| P04 | 世界绘制：批次、精灵、特效与覆盖层共用渲染状态 | `spec-fx/SPEC-WORLD-PASS.md` | 156 | 24241 | `2bc2f07ed8a47039068b3ed51ada1c75049a03c43f48ac460c74bbc60661d201` | FX-01:3 R3-U-02:3 FX-03:2 FX-12:2 FX-23:2 SP-34:2 U-03:2 FX-U-01:1 |
| P05 | 槽名对齐与旧精灵/特效规范复核（证据） | `spec-fx/evidence/ALIGN-LEGACY-FINDINGS.md` | 185 | 25771 | `8c980d2f1f570011c77ab61e2d04d40c3cfea8998e1669e54fb6baa78aa5b5f8` | FX-03:4 SP-01:4 FX-20:3 U-03:3 FX-01:2 FX-12:2 FX-13:2 FX-15:2 |
| P06 | 界面与交互 | `spec-ui/FULL-UI-SPEC.md` | 405 | 77380 | `8c877c04da95bbe5ead0f768317246a12e0f647ee8baf67e3f462162e6e94223` | UI-11:9 UI-19:6 OV-01:5 OV-02:5 UI-01:5 UI-12:4 UI-26:4 UI-28:4 |
| P07 | 声音：配乐、音效、语音与混音 | `audio-mix/REPORT.md` | 361 | 69067 | `245cae31eb34c21556d4c38f030b1e8d2db33626e253a9511b38e8b2dc9c9768` | FNV-1:13 AUD-30:7 AUD-36:6 AUD-40:5 AUD-41:5 AUD-46:5 AUD-70:5 AUD-84:5 |
| P08 | 图形后端：渲染器状态选择、状态库构造与 begin/end | `backend/SPEC-BACKEND.md` | 216 | 17143 | `ec939f47f6615a66d8e91b852bb72422574f80cbd9d7c7af075d7f6a92330c06` |  |
| P09 | 数据表加载与语义（DT 规则册） | `data-tables/SPEC-DATA-TABLES.md` | 68 | 8533 | `f54e8153282d92c584a546a701aa2c467f4cbc642210f58052590cc877d53dee` | DT-U-03:2 COL-U-09:1 COL-U-10:1 DT-00:1 DT-00a:1 DT-01:1 DT-02:1 DT-03:1 |
| P10 | 未证数据表的静态定位（子报告） | `spec-inventory/DATA-TABLES.md` | 87 | 12469 | `46e5fdf3729cc9f27d1014660fd5d95a3c22ba8b79604f7601d52ef18f085bf2` | UTF-16:3 |
| P11 | 全量清单：渲染相关模块、着色程序与资源（完整性底账） | `spec-inventory/INVENTORY.md` | 296 | 42334 | `76c0f6e7d5f334fe5f89b46bb0deedaa12671f04e95869ee62de30e3eda68747` | UI-21:8 UI-17:5 DT-05:4 DT-07:4 UI-20:4 UI-25:4 UI-18:3 UI-19:3 |
| P12 | 附录A　血条整数血量的规范条目候选（未生效，仅供采用） | `hpraw/SPEC-ENTRY-hp-int.md` | 41 | 5892 | `c4782b73aa227779bac50f9e2d76d80e80a0a10c0ca2c2774e1773ae808aa45d` | HPRAW-01:3 HPRAW-02:1 |
| P13 | 附录C　旧规范外遗漏候选（完整性核对证据） | `spec-inventory/LEGACY-OUTSIDE.md` | 108 | 12734 | `de39f4514846ef6addd5d342f3ec93349e1560dfce72ef26c0c9a6d0a28bf082` | FX-01:1 |

## 2. 未闭合条目检索行数（按来源分册）

| 部分 | 来源 | 命中行数 |
|---|---|---|
| P01 | `spec-flow/PIPELINE.md` | 8 |
| P02 | `spec-state/SPEC.md` | 13 |
| P03 | `world-next/WORLD-RENDER-SPEC.md` | 24 |
| P04 | `spec-fx/SPEC-WORLD-PASS.md` | 14 |
| P06 | `spec-ui/FULL-UI-SPEC.md` | 23 |
| P07 | `audio-mix/REPORT.md` | 48 |
| P08 | `backend/SPEC-BACKEND.md` | 5 |
| P09 | `data-tables/SPEC-DATA-TABLES.md` | 22 |
| P10 | `spec-inventory/DATA-TABLES.md` | 4 |
| P11 | `spec-inventory/INVENTORY.md` | 34 |
| P13 | `spec-inventory/LEGACY-OUTSIDE.md` | 5 |

## 3. 汇编方法

1. 章节顺序：按总流程（P01 §2）的执行次序排列各部分，世界→界面→声音→状态时间四条线全收；图形后端与数据表作基础设施；完整性清单作底账；证据文本（P05）与未生效候选（P12）放相邻位置并标注性质。
2. 原文处理：每份分册正文逐字保留，仅把标题层级下移一级；代码围栏内文本不动；每部分卷首写明来源、指纹与行数。
3. 不扩写：总册卷首、流程索引与各部分引言只做导航与交叉引用，不新增规则、不改变证据等级、不把待证写成已证。
4. 未闭合项：脚本按语义关键词逐行抽取为 `OPEN-ITEMS.tsv` 与 `OPEN-ITEMS.md`，为检索线索；正式清单以各分册自称的未闭合章节为准。
5. 复核：`python3 scripts/build_console.py --check` 比对盘中源文件指纹与总册记录，不一致即列出（提示源分册更新）。
