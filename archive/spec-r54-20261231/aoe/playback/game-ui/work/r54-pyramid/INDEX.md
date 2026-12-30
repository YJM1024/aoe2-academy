# 《原版游戏逻辑规范》r54 金字塔总览

> **导航文件，不含原文拷贝。** 本文件是《原版游戏逻辑规范》总册（r53，`playback/game-ui/work/r53/console/SPEC-FULL.md`）经 r54 三层金字塔重组后的顶层入口。规范原文全部保存在 `volumes/` 下 10 卷 48 篇的篇文件中，逐字保留、未改写。

## 这份规范是什么

《原版游戏逻辑规范》总册是原版游戏（《帝国时代 II：决定版》）渲染与声音逻辑的静态分析汇编：把 r52 各分册按「一帧从入口到屏幕」的整体流程编排为一部统一文本，覆盖总流程、状态与时间、世界渲染、世界绘制、界面与交互、声音、图形后端、数据表，以及完整性底账与证据附录。每条规则的依据、适用范围与证据等级均以各卷篇文件中的原文为准；本文件只回答「去哪里看什么」，不承载规则正文，也不新增或改写任何结论。

## 怎么读

1. **先定阶段**：从下方「流程索引入口」进入 V00-C02 的流程索引，按一帧的各阶段找到对应分册与规则编号，再经「卷列表与每卷覆盖什么」进入相应卷的篇文件。
2. **再查编号与等级**：从「规则编号索引入口」进入 V00-C03，按编号族查到首次出现行号，再回篇文件阅读该条规则原文；证据等级的含义与取用边界以原文为准。
3. **最后看更正与边界**：读完目标篇后，回到「完整性核对结论入口」与「更正与边界」入口，并查阅各卷篇文件内的更正、未闭合与边界章节；未闭合条目见「未闭合项入口」。

以上三条只是导航步骤；总册原有的读法原文在 [V00-C01](volumes/v00-nav/01-frontmatter-reading.md)。

## 卷列表与每卷覆盖什么

| 卷 | 卷名 | 覆盖什么 | 篇数 | 卷 README |
|---|---|---|---|---|
| V00 | 导航与卷首 | 总册的读法、总册目录、来源指纹、流程索引、完整性核对、更正速览与规则编号索引的原文载体；顶层 INDEX 只做摘要与链接。 | 3 | [V00 README](volumes/v00-nav/README.md) |
| V01 | 总流程：一帧从入口到屏幕 | P01：固定一帧从入口到呈现的全局阶段顺序、各段进入条件、目标表面与接口锚点。 | 4 | [V01 README](volumes/v01-flow/README.md) |
| V02 | 状态、时间、镜头与投影 | P02：缩放档位与视图派生量、镜头位置与缩放规则、脚本接口、视图结构、时间字段与待证边界。 | 3 | [V02 README](volumes/v02-state/README.md) |
| V03 | 世界渲染：合成、光照、可见度与雾 | P03：世界渲染入口与一帧顺序、中间表面、合成程序的固定次序与常量、光照、可见度与雾，以及第二轮至第四轮补录。 | 5 | [V03 README](volumes/v03-world-render/README.md) |
| V04 | 世界绘制与槽名复核 | P04+P05：世界绘制的入口、四遍四组编码、派发器与渲染系统转发函数、旧规范对照；槽名对齐与旧精灵/特效条目复核证据。 | 5 | [V04 README](volumes/v04-world-draw/README.md) |
| V05 | 界面与交互 | P06：界面数据面与解析器、布局数学、状态材质、文字与自绘控件、界面在渲染管线中的五个提交点、HUD/菜单/叠加层、完整性与边界。 | 8 | [V05 README](volumes/v05-ui/README.md) |
| V06 | 声音：配乐、音效、语音与混音 | P07：从启动到发声的八个阶段、声音库数据面、游戏本体选择规则、音乐状态机、语音与混音路由、完整性与未闭合清单。 | 8 | [V06 README](volumes/v06-audio/README.md) |
| V07 | 图形后端 | P08：渲染器对象与 begin/end、状态选择函数、状态库构造（A/B 表与按级状态）、世界四 pass 与状态选择、目标创建与已证边界。 | 2 | [V07 README](volumes/v07-backend/README.md) |
| V08 | 数据表：加载语义与静态定位 | P09+P10：数据表加载与文件结构规则（DT 规则册），以及未定位数据表的静态定位子报告。 | 2 | [V08 README](volumes/v08-data/README.md) |
| V09 | 完整性底账与证据附录 | P11 全量清单（模块、着色程序、资源）、P12 附录A 血条整数血量候选、P13 附录C 旧规范外遗漏候选，以及文末附录B 未闭合项与完整性桥接段。 | 8 | [V09 README](volumes/v09-ledger/README.md) |

## 去哪个文件找什么

| 要找什么 | 去哪里 |
|---|---|
| 一帧的总流程、各阶段顺序与进入条件 | [V01 卷](volumes/v01-flow/README.md)（P01） |
| 缩放档位、镜头、投影、脚本接口、时间字段 | [V02 卷](volumes/v02-state/README.md)（P02） |
| 合成程序、光照、可见度与雾 | [V03 卷](volumes/v03-world-render/README.md)（P03） |
| 世界绘制入口、四遍四组、派发器、槽名对齐与复核 | [V04 卷](volumes/v04-world-draw/README.md)（P04、P05） |
| 界面数据面、布局、文字控件、HUD / 菜单 / 叠加层 | [V05 卷](volumes/v05-ui/README.md)（P06） |
| 配乐、音效、语音、混音、动态事件 | [V06 卷](volumes/v06-audio/README.md)（P07） |
| 渲染器 begin/end、状态选择、状态库构造 | [V07 卷](volumes/v07-backend/README.md)（P08） |
| 数据表加载语义、未定位数据表 | [V08 卷](volumes/v08-data/README.md)（P09、P10） |
| 全量清单（模块、着色程序、资源）、附录A、附录C | [V09 卷](volumes/v09-ledger/README.md)（P11–P13 与附录B 桥接段） |
| 卷首读法、总册目录、来源清单 | [V00-C01](volumes/v00-nav/01-frontmatter-reading.md) |
| 流程索引 | [V00-C02](volumes/v00-nav/02-flow-index-completeness.md) |
| 规则编号索引 | [V00-C03](volumes/v00-nav/03-rule-index.md) |
| 完整性核对（底账统计）、更正与边界速览 | [V00-C02](volumes/v00-nav/02-flow-index-completeness.md) |
| 完整性底账（P11 全量清单） | [V09-C01](volumes/v09-ledger/01-overview-enumeration.md) 起各篇 |
| 未闭合项与完整性记录 | [appendices/README.md](appendices/README.md) |

## 流程索引入口

流程索引原文见 [V00-C02 流程索引、完整性核对、更正与边界速览](volumes/v00-nav/02-flow-index-completeness.md)（源 L60–L152）。该表按 P01 的阶段顺序把一帧各阶段挂接到各分册与规则编号；本文件不复制原表，请直接读原文。

## 规则编号索引入口

规则编号索引原文见 [V00-C03 规则编号索引（按分册首次出现行号）](volumes/v00-nav/03-rule-index.md)（源 L153–L172）；卷首读法、总册目录与来源清单见 [V00-C01](volumes/v00-nav/01-frontmatter-reading.md)。

规则编号前缀检索提示（仅为导航；完整对应与首次出现行号以 V00-C03 原表为准）：

| 编号前缀 | 主要所在卷 |
|---|---|
| `COL`、`FOG` | [V03 世界渲染](volumes/v03-world-render/README.md) |
| `SP`、`FX` | [V04 世界绘制与槽名复核](volumes/v04-world-draw/README.md) |
| `UI`、`MEN`、`OV` | [V05 界面与交互](volumes/v05-ui/README.md) |
| `AUD`、`VOI` | [V06 声音](volumes/v06-audio/README.md) |
| `CAM`、`VIDEO`、`TIME`、`VIEW`、`SCRIPT` | [V02 状态、时间、镜头与投影](volumes/v02-state/README.md) |
| `DT` | [V08 数据表](volumes/v08-data/README.md) |
| `HPRAW` | [V09 完整性底账与证据附录](volumes/v09-ledger/README.md) |
| 其余（`ENG`、`W`、`TER`、`U`、`R3-U`、`HUD-F`、`HTML-F`、`UTF-16` 等） | 见 [V00-C03](volumes/v00-nav/03-rule-index.md) 原表 |

## 完整性核对结论入口

底账覆盖与未覆盖清单见 [V00-C02 的完整性核对节](volumes/v00-nav/02-flow-index-completeness.md)（源 L89–L123）与 [V09 底账原文](volumes/v09-ledger/01-overview-enumeration.md) 起各篇（P11 全量清单，均在 [V09 卷](volumes/v09-ledger/README.md)）；数值与结论以原文为准，本文件不复述具体数字；各分册的完整性核对章节见对应卷的篇文件。更正与边界速览见 [V00-C02](volumes/v00-nav/02-flow-index-completeness.md)（源 L124–L152）。

## 未闭合项入口

- 入口说明：[appendices/README.md](appendices/README.md)
- [appendices/OPEN-ITEMS.md](appendices/OPEN-ITEMS.md)：r53 `OPEN-ITEMS.md` 的逐字节副本（关键词抽取的检索线索）；r53 原件：`playback/game-ui/work/r53/console/OPEN-ITEMS.md`。
- [appendices/OPEN-ITEMS.tsv](appendices/OPEN-ITEMS.tsv)：同一摘录的结构化附表；r53 原件：`playback/game-ui/work/r53/console/OPEN-ITEMS.tsv`。
- [appendices/COMPLETENESS.md](appendices/COMPLETENESS.md)：总册完整性与汇编记录；r53 原件：`playback/game-ui/work/r53/console/COMPLETENESS.md`。

这三份副本与 r53 原件逐字节相同（sha256 见下表），只作携带与入口，r54 未做新的分类或改写。未闭合、待证与未证的正式清单以各篇原文自称的未闭合章节为准；OPEN-ITEMS 表只是检索线索，不构成判定。

| 副本 | 字节 | sha256 |
|---|---|---|
| [OPEN-ITEMS.md](appendices/OPEN-ITEMS.md) | 69,559 | `68a4192ce082128a4adc0c73c5d0cb324e4a984d6d9c518d93055fa541d9a5f4` |
| [OPEN-ITEMS.tsv](appendices/OPEN-ITEMS.tsv) | 71,647 | `590d5bac56b2a3b302249062714e593fc065e6196230b8d077b8442e47a9e2ff` |
| [COMPLETENESS.md](appendices/COMPLETENESS.md) | 4,821 | `4eaea47f52ff5935cbd5797b29a67e9da6bbea32ec38b4d1a8425d71e681668c` |

## 总册来源指纹

| 项 | 值 |
|---|---|
| 源文件（r53，只读） | `playback/game-ui/work/r53/console/SPEC-FULL.md` |
| sha256 | `f32b2e4c427f540d4b0496b1af370d0c96f8296defab58f1ebf76730b531a5e4` |
| 字节数 | 444,639 |
| 行数 | 3,115（行模型：L1–L3114 各以单个 LF 结尾；L3115 为文件末尾空行，零字节、无换行） |
| 切分与覆盖 | [scripts/split-plan.json](scripts/split-plan.json)：10 卷 48 篇，源行 L1–L3115 不重不漏 |
| 原文载体 | [volumes/](volumes/v00-nav/README.md) 下 10 卷 48 篇篇文件的 src 载荷块 |

## 版本与生成说明

- r54 金字塔化：由 [scripts/build_pyramid.py](scripts/build_pyramid.py)（Python 3 标准库）读取 [scripts/split-plan.json](scripts/split-plan.json) 与源文件，一次重建本文件、10 卷 README、48 篇篇文件、附录副本与 [REPORT.md](REPORT.md)。
- 设计契约：[PLAN.md](PLAN.md)。
- 篇文件模板：头 nav 块 + 原文 src 载荷块 + 尾 nav 块；剥离全部 nav 块后，src 标记之间的字节与源行区间逐字节相等。独立校验由校验者运行 `scripts/verify_pyramid.py`，结果见 `scripts/VERIFY-RESULT.md`；本脚本 `python3 scripts/build_pyramid.py --check` 另做自测。
- 只读约束：r52、r53 全部文件未被修改；本金字塔只写入 `playback/game-ui/work/r54-pyramid/`。
