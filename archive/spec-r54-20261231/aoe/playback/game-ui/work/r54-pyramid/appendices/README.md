# r54 附录入口：未闭合项与完整性记录

> **导航文件，不含原文拷贝。** 本目录携带 r53 总册同目录的三份附属文件（逐字节副本，文件名不变），并说明每份是什么、来源与指纹；r54 未做新的分类、筛选或改写。

## 这个目录是什么

- [OPEN-ITEMS.md](OPEN-ITEMS.md)：r53 按语义关键词从各分册逐行抽取的原文摘录（共 200 条；口径与条目数见该文件开头说明）。它是**检索线索**，不是「某条是否属于正式未闭合项」的判定；是否正式登记以各分册自称的未闭合章节为准。本副本未改写、未增删。
- [OPEN-ITEMS.tsv](OPEN-ITEMS.tsv)：与 OPEN-ITEMS.md 同源的结构化附表（制表符分隔，一行一条），便于机器检索。
- [COMPLETENESS.md](COMPLETENESS.md)：r53 总册的完整性与汇编记录（来源覆盖、未闭合检索行数、汇编方法）。

## 来源与指纹（副本与 r53 原件逐字节相同）

| 文件 | 字节 | 行数 | sha256 | r53 原件（只读） |
|---|---|---|---|---|
| [OPEN-ITEMS.md](OPEN-ITEMS.md) | 69,559 | 251 | `68a4192ce082128a4adc0c73c5d0cb324e4a984d6d9c518d93055fa541d9a5f4` | [原件：playback/game-ui/work/r53/console/OPEN-ITEMS.md](../../r53/console/OPEN-ITEMS.md) |
| [OPEN-ITEMS.tsv](OPEN-ITEMS.tsv) | 71,647 | 201 | `590d5bac56b2a3b302249062714e593fc065e6196230b8d077b8442e47a9e2ff` | [原件：playback/game-ui/work/r53/console/OPEN-ITEMS.tsv](../../r53/console/OPEN-ITEMS.tsv) |
| [COMPLETENESS.md](COMPLETENESS.md) | 4,821 | 45 | `4eaea47f52ff5935cbd5797b29a67e9da6bbea32ec38b4d1a8425d71e681668c` | [原件：playback/game-ui/work/r53/console/COMPLETENESS.md](../../r53/console/COMPLETENESS.md) |

## 口径与边界

- 这三份副本是 r53 附属文件的携带件，不属于 48 篇篇文件的原文载荷，不参与源行区间逐字校验；只按 sha256 与字节数校验（副本 == r53 原件 == split-plan 记录）。
- OPEN-ITEMS 表是关键词检索线索而非正式判定；本目录不做新的判断性分类或汇总。
- r53 原件仍是权威来源，位置：`playback/game-ui/work/r53/console/`（OPEN-ITEMS.md、OPEN-ITEMS.tsv、COMPLETENESS.md），r54 对其只读。

## 相关入口

- [顶层 INDEX](../INDEX.md)
- [V00-C02 流程索引、完整性核对、更正与边界速览](../volumes/v00-nav/02-flow-index-completeness.md)（完整性核对与更正速览原文）
- [V09-C01 P11 一页结论与枚举方法](../volumes/v09-ledger/01-overview-enumeration.md) 及 [V09 卷 README](../volumes/v09-ledger/README.md)（全量清单底账各篇）
- [V09-C08 附录B 未闭合项与完整性（桥接段）](../volumes/v09-ledger/08-appendix-b-bridge.md)
- [REPORT.md](../REPORT.md)（r54 重组说明）
