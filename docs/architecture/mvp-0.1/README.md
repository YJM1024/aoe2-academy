# 帝国学院 · MVP 0.1 单局双塔

给定一份有权使用的 SAGE 导出，复盘者分别打开比赛报告和战术报告，能从一句判断查到玩家当时能获得的证据，并看清哪些问题还没有答案。开发按 [r6 范围与验收 A1–A6](../../capabilities/mvp-0.1.md) 实施，P0 交付离线文档和明细，P0.1 提供可选网站。此目录为开发前设计，未签收产品能力。

[比赛计算 r7](../match-analysis/README.md) · [战术分析 r8](../tactical-analysis/README.md) · [系统实体](../entities/README.md) · [规格与任务](../../../specs/003-design-pyramids/tasks.md) · [阶段复审](../../../specs/003-design-pyramids/mvp-design-review.md)

## 先读哪个文件

| 阶段 | 入口 | 能解决的问题 |
| --- | --- | --- |
| 5 · r9 | [首版战术库](catalog.md) · [模式判据与模板装配](rules.md) | 首次运行能问什么，证据少一项时如何处理 |
| 6 · r10 | [统一分析执行](execution.md) · [契约与恢复](contracts.md) | 一局如何拆任务，如何控制模型费用，何时要重跑 |
| 7 · r11 | [出版设计](publication.md) · [比赛样稿](examples/match.md) · [战术样稿](examples/tactics.md) · [明细](examples/evidence.md) | 同一局从摘要到原行，查欠项、末页与赛果 |
| 8 · r12 | [开发交接](handoff.md) · [原范围逐项对应](scope.md) | 从哪项开始，依赖谁，交什么，怎样验收和回写 |

**建议试读**　先看[甲为什么只剩两秒](examples/tactics.md#point-a)，再查[7 秒掩护](examples/evidence.md#l4)和[8 秒停采](examples/evidence.md#p)的不同依据。两份示例共用合成底稿，保留未执行的判断。开发从[任务顺序](handoff.md)和[反馈入口](handoff.md#feedback)接手。

本轮沿用 r6 范围、r7 比赛与 r8 战术设计。r9–r12 为本轮设计修订。后续按真实交付和反馈迭代三树，已归档的旧版职责与限制可追溯。
