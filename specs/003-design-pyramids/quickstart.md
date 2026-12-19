# 独立阅读与复核

从仓库根目录打开 [设计入口](../../docs/architecture/pyramids/README.md)。直接按表复算，无需运行产品或调用模型。每次记录候选提交、输入、预期、实际差异与评阅人。

| 入口 | 核对动作 | 应接受与拒绝 |
|---|---|---|
| US1 · D01–04 | 查双靶场的对象、计算和图 | 两个不同建筑有有效交集才算并行。仅有同刻快照不能推算长度。 |
| US2 · D05–07 | 改一条模板绑定，再把晚到事件放入旧查询 | 模板变化不重建比赛。命中旧空查询必须触发复核。切回旧版本不重复计样。 |
| US3 · D08–10 | 逐层点查三表，改变终局、塔位置和视野 | 三塔各八层。仅改结果不影响当时判断。仅有距离不能判定压制。 |
| US4 · D11–12 | 从实体树反查两树，模拟权限收回 | 入口可反向追溯，缓存和建议同时受限。跳过未知对象的廉价方案不合格。 |

SC-001 看任务编号，SC-002 看三塔分层，SC-003 看复算案例，SC-004 看实体树和四模块。若收到反馈，保留原候选和异议，再核对受影响章节。

## US6 · 复审路径

从 [r4 入口](../../docs/architecture/entities/README.md) 选择编号，核对相应实体的身份与字段。再到[双向关系](../../docs/architecture/entities/relations.md)按角色反查目标。独立复验可先只读[场景](../../docs/architecture/entities/scenarios.md)的输入，遮住结论，按正文规则重推。逐轮条件见 [清单](checklists/entity-detail.md)，作者结果见 [记录](detail-review.md)。不需要启动产品。

## US7 · 复核两树

1. 从[结论与限制](../../docs/capabilities/review-r5.md)进入任一末项。例查 F81.02 → M8.02 → 28，再由[实体索引](../../docs/capabilities/entity-index.md)返回对应行。阶段指首次需要，历史标记优先。
2. 按字符串读取 [CSV](../../docs/capabilities/entity-map.csv)。按空格拆分对端编号，跳过“独立出口”。以功能在左、技术在右分别构造两组关系，差集应为空。按主对象字段分组，分别与实体索引的两列比较，上下文另查。
3. 对每条关系比较最早阶段，单列 F02.02 与 F16.05.a 的两条例外。取层标的去重集合与[实体层位](../../docs/architecture/entities/layers.md)比对。检查 [复审记录](tree-review.md) 中各项拒绝条件、版本及证据范围。

## US8 · MVP 0.1 的评审入口

1. 打开[范围](../../docs/capabilities/mvp-0.1.md)与[逐点表](../../docs/capabilities/entity-map.csv)。按字符串读编号，第四列仅为原路线。按 MVP 优先级和首次步骤统计两树，核对[执行顺序](../../docs/roadmap/README.md)。
2. 从 F01.05 追 D7.03，从 F83.01–02 查两塔的直接层，沿 F88.03、F88.05 找分段读数和回证。移除 F89 与 S10 后再检查 P0 前置。按 [US7 的反查方法](tree-review.md)核双方对端集合及保留的两条跨期资料。
3. 推演 A1–A6，再用“正文缩短”“部分交付”“赛后改判”三个例子判断哪些资料应当修订。设计检查和后续工程验收分开。见[本轮记录](mvp-review.md)。

## US9 · 单局比赛设计复核

1. 打开[八层目录](../../docs/architecture/match-analysis/README.md)，从 M5.03 反查 M4、M2 和 M1。对比同点共现、持续并行与设施忙时。
2. 用[同一局数据](../../docs/architecture/match-analysis/coverage.md)复算三个分段、工作量与终局，再删去一项证据。对照 [M3](../../docs/architecture/match-analysis/M3.md) 的十六域，确认零分母、端点错位和时长覆盖的退回处理。
3. 在[特征索引](../../docs/architecture/match-analysis/features.md)选任一键，核生产问题、直接引用和复算分支。查 [M7](../../docs/architecture/match-analysis/M7.md) 的双通道与截尾例。最后核对[五轮和全局记录](match-review.md)，不把记录当作产品实测。

## US10 · 战术复审入口

1. 从[贯穿案例](../../docs/architecture/tactical-analysis/cases.md)查 S、Q、A、B，确认同点多解和独立护建，再删除唯一送达或改到场时刻。
2. 按[公共问题](../../docs/architecture/tactical-analysis/L3-analysis.md)复算同父预算、余量上下界及等时规则，比较[专属分支](../../docs/architecture/tactical-analysis/L3-types.md)的压塔、扩产和无名回退。从[索引](../../docs/architecture/tactical-analysis/features.md)反查 r7 输入。
3. 替换赛果和对手防御时刻，检查两类变更的失效范围。按[覆盖与漏检](../../docs/architecture/tactical-analysis/coverage.md)分别算 O0、候选召回和命名交付真命中率。核对[作者记录](tactical-review.md)。

## US11–14 · 设计与交接

以 [MVP 0.1 目录](../../docs/architecture/mvp-0.1/README.md)为当前入口。从首版战术问题进入模式与实例计划，检查同一组合的成立、反例和证据不足分支。按[复审记录](mvp-design-review.md)核各阶段同版材料。

- 评阅时先读[战术样稿](../../docs/architecture/mvp-0.1/examples/tactics.md#point-a)，从 7 秒协作、8 秒停采分别回到底稿，再核对[比赛样稿](../../docs/architecture/mvp-0.1/examples/match.md)的事件末项。
- 开发接手按[交接顺序](../../docs/architecture/mvp-0.1/handoff.md)和[末项清单](../../docs/architecture/mvp-0.1/scope.md)比较 002 的候选与缺口。评阅或实测反馈按[回写约定](../../docs/architecture/mvp-0.1/handoff.md#feedback)关联原末项、来源、判断和复验位置。

## US15 · 方向评审路径

先读[复盘方向稿](../../docs/architecture/ai-review/direction.md)，尝试说明先升封建的一方在对手升代前做到了哪一步。再读[逐章设计](../../docs/architecture/ai-review/report.md)，把护建到场时间改到完工时刻，检查哪些判断须撤回。按[负责人评阅项](checklists/ai-review-direction.md)确认阅读顺序、评价深度和练习取舍。作者检查另见[复审记录](ai-review-direction-audit.md)。

## US16–18 · 第九阶段正式交付核对

1. 读[完整报告](../../docs/architecture/ai-review/sample.md)，先分别解释比交接目标晚 22 秒和比东门被突破晚 12 秒。沿[证据册](../../docs/architecture/ai-review/evidence.md#e06)从 E06 查到 E09，再反查第四章。
2. 打开[逐章设计](../../docs/architecture/ai-review/chapters.md#u04c)，从 M3.13、T1.05、T1.06 查耗时界、期限和余量。用[反查表](../../docs/architecture/ai-review/sources.md#pT1)找同一输出还用在哪一章。核六章、附录与九方向。
3. 去掉结算，保留对局过程。只改信号时刻，再看第六章的条件变化测试。两次变化分别检查[判断边界](../../docs/architecture/ai-review/execution.md#choice)和[重算](../../docs/architecture/ai-review/execution.md#talk)。查 E10 的反例是否仍成立。
4. 按[检查表](checklists/ai-review-delivery.md)与[复审记录](ai-review-delivery.md)核 r13–r14。这里的演算和作者评审只验设计。产品调用、教练盲比和独立验收须另取真实证据。

**r14.1 复核**　以[正式报告](../../docs/architecture/ai-review/sample.md)和[逐章规范](../../docs/architecture/ai-review/report.md)为当前文本。原版与修订版的范围对照见[全局复审记录](ai-review-editorial-audit.md)。

## US19–23 · 跨局至产品

从[批次目录](batch-10-13/README.md)按已交付阶段阅读。第十阶段复算独立机会和局权重，删除一条观测再核未知。第十一阶段从主张追到先修和反例，核对一种条件翻转。第十二阶段切换构建，说明受影响与未受影响集合。第十三阶段离线打开交互稿，走完四入口并核实假设未覆盖事实。最终在同一归档上从两端复查。

**当前交付**　从[四阶段目录](batch-10-13/README.md)进入，先按[操作路径](../../docs/product/academy/journeys.md)试验 25:22 的主动等待，再对照[全局复审](batch-10-13/global-review.md)中的延迟收报，核对分母差异。
