# Tasks · 系统实体树与三塔设计
路径以仓库根为准，data-model.md 指[本规格的字段索引](data-model.md)。主责为设计会话，评阅由项目负责人并行开展。勾选表示撰写或作者自检完成。独立签收另计。

## Phase 1 · Setup

- [x] T001 在 specs/003-design-pyramids/spec.md 锁定四个故事与归档范围，覆盖 SC-001。

## Phase 2 · Foundational

- [x] T002 对照 specs/003-design-pyramids/plan.md 和 research.md 固定历史与新增边界，关联 SC-002。

## Phase 3 · US1 基础模型 · P1

独立判据见 [复核路线](quickstart.md) US1。

- [x] T003 [US1] FR-001 定义三树、层级属性与实体身份，补 docs/capabilities/entity-tree.md。docs/architecture/pyramids/D01-entities.md 按 data-model.md 的 Level.key 约束。
- [x] T004 [US1] FR-002 区分策略、方法、执行器。docs/architecture/pyramids/D02-dimensions.md 按 data-model.md 的 Dimension.question 约束。
- [x] T005 [US1] FR-003 定义特征与缺证语义。docs/architecture/pyramids/D03-features.md 按 data-model.md 的 FeatureValue.scope 约束。
- [x] T006 [US1] FR-004 复算时段及跨层去重。docs/architecture/pyramids/D04-dependencies.md 按 data-model.md 的 Dependency.input 约束。

## Phase 4 · US2 演化 · P1

独立判据见 [复核路线](quickstart.md) US2。

- [x] T007 [US2] FR-005 定义模板合并冲突及未知分支。docs/architecture/pyramids/D05-templates.md 按 data-model.md 的 Template.binding 约束。
- [x] T008 [US2] FR-006 规定候选准入及反例。docs/architecture/pyramids/D06-evolution.md 按 data-model.md 的 Proposal.state 约束。
- [x] T009 [US2] FR-007 设计局部重算及撤回。docs/architecture/pyramids/D07-versions.md 按 data-model.md 的 Manifest.revision 约束。

## Phase 5 · US3 三塔 · P1

独立判据见 [复核路线](quickstart.md) US3。

- [x] T010 [US3] FR-008 设计八层比赛与结算反例。docs/architecture/pyramids/D08-match.md 按 data-model.md 的 MatchOutcome.result 约束。
- [x] T011 [US3] FR-009 设计八层战术及类型差异。docs/architecture/pyramids/D09-tactics.md 按 data-model.md 的 Assessment.verdict 约束。
- [x] T012 [US3] FR-010 设计八层主张及反例。docs/architecture/pyramids/D10-knowledge.md 按 data-model.md 的 Proposition.scope 约束。

## Phase 6 · US4 系统 · P2

独立判据见 [复核路线](quickstart.md) US4。

- [x] T013 [US4] FR-011 核算执行成本与恢复。docs/architecture/pyramids/D11-execution.md 按 data-model.md 的 Run.key 约束。
- [x] T014 [US4] FR-012 串联三树、四模块及反例。docs/architecture/pyramids/D12-system.md 按 data-model.md 的 Handoff.ref 约束。

## Phase 7 · Polish

- [x] T015 在 docs/architecture/pyramids/README.md 汇总 SC-001、SC-002、SC-003、SC-004 入口，在 specs/003-design-pyramids/review.md 记录同版文档与例数核对结果。

## Dependencies & Execution Order

T001 → T002 → US1 → US2 → US3 → US4 → T015。每个故事从前到后编写。US1 是首个可评版本，不缩减后续范围。标题中的 Phase 为任务模板分组，四次交付按 US 编号。各阶段成稿后可并行查看实体与维度、模板与回退、三塔各表、执行与案例，无需派工。

## 增补 · 实体树终审准备 r3

### US5 · 逐轮自审与终审交接

每轮主责为设计会话。按 T016 → T017 → T018 → T019 → T020 → T021 顺序，不并行。未通过时修复并重审，只有复审通过才可进入下一轮。全局退回时重开被影响的轮次，复核后再做完整全局检查。各轮出口见 [核查清单](checklists/entity-review.md)。勾选只代表本轮自检完成。

- [x] T016 [US5] FR-013 评审类型、分类与分析能力，修正 docs/capabilities/entity-tree-r3.md 第 01 和 07 支并复核运行归属。
- [x] T017 [US5] FR-014 核对赛制与比赛身份，在 docs/capabilities/entity-tree-r3.md 第 02 和 03 支消除歧义。
- [x] T018 [US5] FR-015 核对 docs/capabilities/entity-tree-r3.md 第 04–06 支及 24 层，复核事实复用。
- [x] T019 [US5] FR-016 在 docs/capabilities/entity-tree-r3.md 第 08 支复核运行、审计、版本及重试。
- [x] T020 [US5] FR-017 在 docs/capabilities/entity-tree-r3.md 第 09、10 支复核四模块与权限边界。
- [x] T021 [US5] FR-018 SC-005 SC-006 完成 docs/capabilities/entity-relations.md、specs/003-design-pyramids/entity-coverage.md 和 specs/003-design-pyramids/entity-review.md，在相同候选上复查各轮与三树，异常修复后重验。

## Phase 9 · US6 属性与关系 · P1

依次执行 T022 至 T028，主责为设计会话。各轮均须满足 FR-019、FR-020 和 FR-026。按 [核查清单](checklists/entity-detail.md) 检查，每轮只有复审通过才可进入下一轮。全局失败时修复并复核受影响轮次，重新全局复审直至通过。作者勾选任务，负责人独立终审。

- [x] T022 [US6] FR-019 FR-020 通用字段、身份、结构值和反查规则。核对 docs/architecture/entities/common.md。共用字段不与专属字段重名，未知与零分开。
- [x] T023 [US6] FR-021 元模型与分析能力。核对 docs/architecture/entities/01-meta.md、docs/architecture/entities/07-analysis.md。说明改写保持原特征，改单位或循环依赖不能复用。
- [x] T024 [US6] FR-022 游戏规则与赛事。核对 docs/architecture/entities/02-game.md、docs/architecture/entities/03-competition.md。同局位可重开，未上场者不得计贡献，判罚无局不造 M7。
- [x] T025 [US6] FR-023 比赛、战术、知识及三层事实投影。核对 docs/architecture/entities/04-match.md、docs/architecture/entities/05-tactics.md、docs/architecture/entities/06-knowledge.md。重复来源不扩样，缺视角和事后信息不能推定意图。
- [x] T026 [US6] FR-024 运行、版本与评测。核对 docs/architecture/entities/08-execution.md。重试不重复发布，受理未知先核账，盲评不得互相覆盖。
- [x] T027 [US6] FR-025 产品与协作。核对 docs/architecture/entities/09-applications.md、docs/architecture/entities/10-access.md。撤权阻断派生阅读，课堂可讲评，虚拟结局不得计分。
- [x] T028 [US6] FR-026 SC-007 SC-008 全局同版复审与交接。核对 docs/architecture/entities/README.md、relations.md、scenarios.md 和 specs/003-design-pyramids/detail-review.md。从 110 点及 24 层正反核引用，复算时间窗与费用，核对同版摘要。

## US7 · r5 两树整体评审

主责为设计会话。按 T029–034 串行。每轮均按 FR-032 记录问题、修正和复验，未通过不得前进。全局发现问题返回相关轮，重新全局核验。负责人清单见 [tree-review](checklists/tree-review.md)。

- [x] T029 [US7] FR-027 逐支核对 docs/capabilities/product-tree.md，验遗漏、重复、粒度、归类及反例。
- [x] T030 [US7] FR-028 核对 docs/capabilities/capability-tree.md，验复用、依赖、职责和失效。
- [x] T031 [US7] FR-029 SC-009 核对 docs/capabilities/mapping.md 和 docs/capabilities/entity-map.csv，往返检查三树和层。
- [x] T032 [US7] FR-030 SC-009 核对 docs/roadmap/README.md 及两树优先级，解释每处晚依赖与范围例外。
- [x] T033 [US7] FR-031 核对 docs/capabilities/review-r5.md，写清输入、产出、证据限制、风险和分工。
- [x] T034 [US7] FR-032 SC-009 SC-010 核对 specs/003-design-pyramids/tree-review.md 及同版全部产物，修正至全局自审通过。

## US8 · MVP 0.1 范围与优先级

T035–040 由设计会话串行完成。每轮依 FR-038 自审，失败即修复、重查，合格后继续。全局不通过时重开所有受影响轮并重新全局复审。[需求清单](checklists/mvp-scope.md)供负责人审阅。无工程实施任务。

- [x] T035 [US8] FR-033 SC-011 核 docs/capabilities/product-tree.md，区别逐层阅读与出版，验无网站可读及缺层反例。
- [x] T036 [US8] FR-034 SC-011 核 docs/capabilities/capability-tree.md，验同版查询、分页并集、证据和重建。
- [x] T037 [US8] FR-035 SC-012 更新 docs/roadmap/README.md、docs/capabilities/mapping.md、entity-map.csv 和 entity-index.md，验两树优先级、适用条件与双向依赖。
- [x] T038 [US8] FR-036 SC-011 在 docs/capabilities/mvp-0.1.md 定义交付边界和反例，按单局及失败条件核对。
- [x] T039 [US8] FR-037 SC-013 在 docs/capabilities/mvp-0.1.md 明确初稿、开发反馈、交付与回写，推演未交付和实体变更。
- [x] T040 [US8] FR-038 SC-011 SC-012 SC-013 重新读取同版文件，全局检查并在 specs/003-design-pyramids/mvp-review.md 记录退回及复验。

## US9 · M0–M7 设计

设计会话按 T041–046 串行执行。每轮均依 FR-044 修复并复验至通过，最后失败重开来源轮及受影响轮，重新全局核对。[问题清单](checklists/match-design.md)供负责人查阅。作者复审不代替独立验收。

- [x] T041 [US9] FR-039 SC-014 编写 docs/architecture/match-analysis/README.md、M0.md、M1.md，核来源列、时钟、冲突和事件守恒。
- [x] T042 [US9] FR-040 SC-014 编写 docs/architecture/match-analysis/M2.md、M4.md，核代次、区间、十二类状态与短命反例。
- [x] T043 [US9] FR-041 SC-014 编写 docs/architecture/match-analysis/M3.md，核十六域输入、分母、去重、证据与后置依赖。
- [x] T044 [US9] FR-042 SC-014 编写 docs/architecture/match-analysis/M5.md、M6.md，核结构、重叠、残余、异步和变点。
- [x] T045 [US9] FR-043 SC-015 编写 docs/architecture/match-analysis/M7.md、coverage.md，核通道、终值、赛后隔离、P0 和跨层例。
- [x] T046 [US9] FR-044 SC-014 SC-015 重读全部交付物，在 specs/003-design-pyramids/match-review.md 记录五轮证据和同版全局复验，核 docs/architecture/match-analysis/features.md。

## US10 · L0–L7 与战术点

主责为本设计会话，串行执行。下列正文路径均相对 docs/architecture/tactical-analysis/。每轮修复后读回复核，最后重开受影响轮再跑全部判据。负责人可按[核对问题](checklists/tactical-design.md)并行评阅。

- [x] T047 [US10] FR-045 SC-016 编写 README.md、L0.md、L1.md、L2.md，核原引用、时间、跨片去重、残余及 O0 缺包。
- [x] T048 [US10] FR-046 SC-016 编写 L3.md，验证多解、异点、无动作、删信号和漏检分支的立点与撤回。
- [x] T049 [US10] FR-047 SC-016 编写 L3-analysis.md、L3-types.md，检查十四问、八族及未知计划，复算时限、互斥方案和反证。
- [x] T050 [US10] FR-048 SC-016 编写 L4.md、L5.md、L6.md、L7.md，核相邻、接替、单波、空段、分摊与改判。
- [x] T051 [US10] FR-049 SC-017 编写 cases.md、coverage.md，检算从事实到路线的正反例、模型回执、漏检与范围映射。
- [x] T052 [US10] FR-050 SC-016 SC-017 生成 features.md，检查同版内容、引用及依赖，在 specs/003-design-pyramids/tactical-review.md 留存逐轮与全局复验。

## US11–14 · MVP 0.1 后续设计

以下任务由本设计会话依次完成，正文位于 docs/architecture/mvp-0.1/，复审写入 specs/003-design-pyramids/mvp-design-review.md。每阶段全局复审是本阶段出口，专题检查按实际问题展开。每次退回修复后重新核验，负责人可按[核对项](checklists/mvp-design.md)并行评阅。未授权工程实施。

- [x] T053 [US11] FR-051 SC-018 建 README.md、catalog.md、rules.md，按 r7/r8 核战术族、模板、结构判据和例子。
- [x] T054 [US11] FR-052 SC-018 第五阶段全局复审，跨查原题、子型、证据与无名回退，保留同版清单。
- [x] T055 [US12] FR-053 SC-019 编写 execution.md、contracts.md，核单局任务、数据流、特征依赖及执行契约。
- [x] T056 [US12] FR-054 SC-019 第六阶段全局复审，核路由、幂等、预算、重算和恢复。
- [x] T057 [US13] FR-055 SC-020 编写 publication.md 及 examples/ 中 match.md、tactics.md、evidence.md 的双报告设计样例。
- [x] T058 [US13] FR-056 SC-020 第七阶段全局复审，复核正文、可查全集、末页、交叉定位和可选网站。
- [x] T059 [US14] FR-057 SC-021 生成 handoff.md、scope.md，按原范围逐项查开发依赖、交付与评测方案。
- [x] T060 [US14] FR-058 SC-021 第八阶段全局复审，再做四阶段贯通复审。将反馈入口及最终同版结果写入 quickstart.md 和 mvp-design-review.md。

## US15 · 第九阶段方向稿 r13（P1）

交付入口为 docs/architecture/ai-review/。下列任务由设计会话完成。T061 为依据，T062、T063 可分别起草，T064 合读后再做 T065。按 quickstart.md 的 US15 路径独立查方向。未授权继续完整样例或实施。

- [x] T061 [US15] FR-059 SC-022 在 docs/architecture/ai-review/research.md 区分用户任务、专业能力、项目材料、一手研究和不可外推项。
- [x] T062 [US15] FR-060 SC-023 在 docs/architecture/ai-review/report.md 设计每章问题、材料、分析、输出、降级和追问。对照原十二项，不漏能力画像及学习建议。
- [x] T063 [US15] FR-061 SC-023 SC-024 在 docs/architecture/ai-review/README.md 以局部试读和反例检查事前与事后、决策质量与效果、练习和追问。
- [x] T064 [US15] FR-062 SC-024 在 docs/architecture/ai-review/research.md 明确独立对照、误导和教学复测，保留 specs/003-design-pyramids/checklists/ai-review-direction.md 待负责人判断。
- [x] T065 [US15] FR-059 FR-060 FR-061 FR-062 SC-022 SC-023 SC-024 核对入口、反例、来源、内容取舍与边界。专题和本轮全局复审修复至通过，证据在 specs/003-design-pyramids/ai-review-direction-audit.md，停在方向评审。

## 第九阶段 · r14 详细设计与整阶段交付

主责为设计会话。下列正文以 docs/architecture/ai-review/ 为根，复审在 specs/003-design-pyramids/ai-review-delivery.md。以已核定资料为前置，依次完成 US16 → US17 → US18。各故事内部可分别复查键与语义、执行与交互、计算与阅读。每次修复回查受影响项，最终同版复验。

### US16 · 逐章取数和组合

- [x] T066 [US16] FR-063 SC-025 编制 chapters.md、sources.md，逐问查双塔层、键、类型与输入端口。反向核每个键的生产锚点。
- [x] T067 [US16] FR-064 SC-025 在 chapters.md 核六章、九方向、附录的计算、时窗、条件与失败处理。检验分母、并集、时序和反例。

### US17 · 分工、评价、交互

- [x] T068 [US17] FR-065 SC-026 在 execution.md 细化运行、执行器、费用、回执、隔离和重算，核无模型及权限异常。
- [x] T069 [US17] FR-066 SC-026 在 execution.md 明确评价、独立复核、补证改判、训练和盲比。对照隐藏后效、信号变化与零分母。

### US18 · 样例与最终交接

- [x] T070 [US18] FR-067 SC-027 写 sample.md 与 evidence.md。固定整局材料，双向复算双方时间线、决定、影响与练习。
- [x] T071 [US18] FR-068 SC-025 SC-026 SC-027 完成 README.md、direction.md、specs/003-design-pyramids/quickstart.md 和阶段复审，记录专题与修复。
- [x] T072 [US18] FR-068 SC-027 全局复审 r13–14、上游契约与同版交付物，按 specs/003-design-pyramids/checklists/ai-review-delivery.md 和 ai-review-delivery.md 核验，归档设计。

### r14.1 · 既有任务的表述复核

本次沿用 US15–18 的 T061–T072。按 T062–T064 核对叙述与原需求，T066–T069 对照取数、分工和判断条件，T070–T072 核对同局全文、证据与全局复审。T061、T065 的历史研究及评审保留原记录。结果见[表述修订复审](ai-review-editorial-audit.md)。

## US19 · 跨比赛分析与战术持续演化 · r15

- [x] T073 [US19] FR-069 SC-028 在 docs/architecture/cross-match/README.md 交付「分析师按可比条件选局」设计或复核。同局多份导出只计一次，缺第二局时不能直接比较第一、三局。
- [x] T074 [US19] FR-070 SC-028 在 docs/architecture/cross-match/discovery.md 交付「复核多维统计与新战术」设计或复核。同一结构有两种结果仍按同一发现规则入组，重算两种分母和距离。
- [x] T075 [US19] FR-071 SC-028 在 docs/architecture/cross-match/evolution.md 交付「管理模板及重跑」设计或复核。改失效规则时包含旧空窗，未获独立验证不能变更生产清单。

阶段全局复审及修复证据记于 specs/003-design-pyramids/batch-10-13/stage-10.md。设计会话负责，按前项顺序完成后归档。

## US20 · 知识金字塔详细设计 · r16

- [x] T076 [US20] FR-072 SC-029 在 docs/architecture/knowledge-analysis/README.md 交付「追溯八层判断」设计或复核。每层有独立问题、正例和近似反例。层间跳转不能自动提升证据等级。
- [x] T077 [US20] FR-073 SC-029 在 docs/architecture/knowledge-analysis/atlas.md 交付「按不同知识类型检索」设计或复核。从组合返回原层，不重复统计共享前提。拒绝循环先修和缺少必要前提的肯定结论。
- [x] T078 [US20] FR-074 SC-029 在 docs/architecture/knowledge-analysis/cases.md 交付「从案例形成有条件知识」设计或复核。样本不足保留假设，改变一个条件后能够改判。

阶段全局复审及修复证据记于 specs/003-design-pyramids/batch-10-13/stage-11.md。设计会话负责，按前项顺序完成后归档。

## US21 · 游戏 Wiki 与知识数据处理 · r17

- [x] T079 [US21] FR-075 SC-030 在 docs/architecture/wiki-data/README.md 交付「查询游戏数据及出处」设计或复核。同名异物不能误连，地图规则与一局生成结果分开。
- [x] T080 [US21] FR-076 SC-030 在 docs/architecture/wiki-data/pipeline.md 交付「追踪补丁与知识生产」设计或复核。同一条规则跨两个构建手算，并证明无关结果可保留。
- [x] T081 [US21] FR-077 SC-030 在 docs/architecture/wiki-data/contracts.md 交付「核对数据消费」设计或复核。越权、冲突、历史版和证据缺失分开处理。

阶段全局复审及修复证据记于 specs/003-design-pyramids/batch-10-13/stage-12.md。设计会话负责，按前项顺序完成后归档。

## US22 · 产品总体设计与交互原型 · r18

- [x] T082 [US22] FR-078 SC-031 在 docs/product/academy/README.md 交付「用户从四个模块完成任务」设计或复核。从四个入口都能完成有结果的操作，明确原型和后续实现范围。
- [x] T083 [US22] FR-079 SC-031 在 docs/product/academy/index.html 交付「体验核心操作」设计或复核。更换构建后规则值和适用性同步，推演不能改写比赛事实。
- [x] T084 [US22] FR-080 SC-031 在 docs/product/academy/journeys.md 交付「评审产品覆盖」设计或复核。显式列未实现内容，不能用无交互页面代替实际可操作原型。

阶段全局复审及修复证据记于 specs/003-design-pyramids/batch-10-13/stage-13.md。设计会话负责，按前项顺序完成后归档。

## US23 · 第十至十三阶段跨阶段复审 · r18.1

- [x] T085 [US23] FR-081 SC-032 在 specs/003-design-pyramids/batch-10-13/global-review.md 交付「核查全链路」设计或复核。最终同版全部通过，归档可读取，分支仅含核准材料。

## US24 · 知识领域模型修订第一阶段 · r19

主责为设计会话，负责人评审。按边界 → 身份 → 组合 → 案例 → 贯通复审核查，阻断项先修复并复验。仅本节纳入当前范围。

- [x] T086 [US24] FR-082 SC-033 在 docs/architecture/knowledge-analysis/domain-model.md 交付边界和命名空间。一条判断被多个入口使用仍只有一份内容。一次情境作答不得直接成为公共知识。
- [x] T087 [US24] FR-083 SC-033 在 docs/architecture/knowledge-analysis/domain-model.md 交付实体、身份和关系。同名异义、换层、跨领域、改名与拆分能各自裁决。目录局部高度不决定 K 层。
- [x] T088 [US24] FR-084 SC-034 在 docs/architecture/knowledge-analysis/domain-model.md 交付组合和求值边界。同一问题在单挑和团队场景选不同输入。缺必要依据、前提冲突或构成计算环不得确定作答。
- [x] T089 [US24] FR-085 SC-034 在 docs/architecture/knowledge-analysis/domain-examples.md 交付案例与反例。能从答案回到主张修订和依据。增加入口、改变条件、空查询转命中、撤权和回退均有预期。
- [x] T090 [US24] FR-086 SC-034 在 specs/003-design-pyramids/knowledge-model-review.md 交付全局自审。核准范围可追到判据和证据。区分目录实核、设计推演与未实施部分。

<a id="pilot-tasks"></a>
## 003 · r20-plan · 独立设计试点 kpx-01

任务路径从本批根起算。路径中的 R 表示 pilot 实际返回的四位轮次号。设计主笔负责正文与修复。评审人员只读，主会话保管其原文与会话索引。所有正式项的独立裁决另由未参与相应制作和修复者执行。下列任务表是冻结前安排，后续勾选状态以当轮封存与裁决为准。

### 准备与共用条件

- [x] T091 核原始委托、远程、本地和已核阶段记录，在 work/basis.md 固定来源、排除项与核对口径。FR-094 SC-040。
- [x] T092 在 work/phase-11.md 给出九项方案、判据和交接要求。在 work/phase-10.md 给出 r15、r18.1 的复审与优化范围、反例和判据。FR-087 SC-035。FR-088 FR-089 FR-090 FR-091 SC-036 SC-037。
- [x] T093 在 work/G2.md 核对 003 增量、依赖顺序、角色、额度和测试输入。FR-094 SC-040。

### 第十阶段 · US25 · 从对局到可比研究

- [ ] T094 [US25] FR-069 FR-087 SC-028 SC-035 在 10/R/out/design.md 复审选局、身份、可比条件与多维统计，按 work/phase-10.md 区分沿用、补证和修订。按 data-model.md 的 MatchOutcome.result 逐方处理未知及冲突。
- [ ] T095 [US25] FR-070 FR-071 FR-087 SC-035 在 10/R/out/design.md 核实原发现、识别、混合与异常、聚类、对照、可靠性、模板维护、成本、重跑和回退，仅针对证实的问题修订。落实 data-model.md 的 Proposal.state 与 Manifest.revision。
- [ ] T096 [US25] FR-087 SC-035 在 10/R/out/evidence.md 重算机会与局、同席与系列、漏检、变体反例、分层反转、空窗、预算与回滚，专项评审后独立复验至通过。

<a id="us26-work"></a>
### 第十一阶段 · US26 · 从专业问题到可复用知识

- [ ] T097 [US26] FR-082 FR-083 FR-088 SC-033 SC-036 在 11/R/out/design.md 核 K/P/X 身份、实体、关系基数、实际绑定与修订，落实 data-model.md 的 Proposition.scope。
- [ ] T098 [US26] FR-072 FR-088 SC-029 SC-036 在 11/R/out/layers.md 对八层逐项判边界、属性和近似反例，落实 data-model.md 的 Level.key，旧号不漂移。
- [ ] T099 [US26] FR-073 FR-089 SC-036 在 11/R/out/professions.csv 逐项处理 19 类 99 位置、624 次列举及遗漏的业务问题，给出主体、可验结果、反证与层界依据。
- [ ] T100 [US26] FR-073 FR-084 FR-089 SC-034 SC-036 在 11/R/out/questions.csv 核 24 题 83 节点、314 次列举、230 条声明输入和文字条件，定义返回、替代、冲突与依赖，落实 data-model.md 的 Dependency.input。
- [ ] T101 [US26] FR-072 FR-090 SC-036 SC-037 在 11/R/out/dimensions.csv 设计公共、子型、专业、情境问题及原 32 项、114 候选去向，落实 data-model.md 的 Dimension.question 与 Template.binding。
- [ ] T102 [US26] FR-072 FR-090 SC-037 在 11/R/out/features.csv 设计定义、值、方法端口、单位、粒度、公式、依赖、转换、复用和正反向量，落实 data-model.md 的 FeatureValue.scope。
- [ ] T103 [US26] FR-072 FR-090 SC-037 在 11/R/out/execution.md 给出策略、方法、执行器、预算、失败、缓存和回退，落实 data-model.md 的 Run.key 与 Assessment.verdict。验同题不同场景及优化前后质量。
- [ ] T104 [US26] FR-074 FR-085 FR-091 SC-034 SC-037 在 11/R/out/evolution.md 定义发现、双向求证、编辑、独立验证、训练复测、修订和撤回，识别无比赛来源及空查询转反证。
- [ ] T105 [US26] FR-086 FR-091 SC-029 SC-034 SC-036 SC-037 在 11/R/out/evidence.md 按 work/phase-11.md 的多场景重算，查原义务去向、正反全链、超时、缺证、错版和恢复，专项及阶段独立复核失败后完整复验。

### 第十二阶段 · US27 · 从资料到按版本可查的规则

- [ ] T106 [US27] FR-075 FR-092 SC-030 SC-038 在 12/R/out/design.md 核全部基础实体、公式、规则条件和例外，明确来源、许可与实体版本。
- [ ] T107 [US27] FR-076 FR-077 FR-092 SC-038 在 12/R/out/design.md 给出采集、解析、标准化、质检、知识提取、去重与勘误，交消费契约、补丁重算和恢复，落实 data-model.md 的 Handoff.ref。
- [ ] T108 [US27] FR-092 SC-038 在 12/R/out/evidence.md 手算双构建及冲突、撤权和独立路径，逐消费方核异常，专项与独立复验至通过。

### 第十三阶段 · US28 · 使用四模块完成一次判断

- [ ] T109 [US28] FR-078 FR-080 FR-093 SC-031 SC-039 在 13/R/out/design.md 给出角色和页面树、状态、三塔及三树映射、跨模块交接与第十四阶段边界。
- [ ] T110 [US28] FR-079 FR-093 SC-039 在 13/R/out/index.html 完成直接打开、多场景的四模块离线原型，支持证据回查、变更、分页筛选、分支和回原局。
- [ ] T111 [US28] FR-093 SC-039 在 13/R/out/evidence.md 记宽窄视口同版实走、错版、回退、无命中与权限检查，专项与独立复验至通过。

### 全局 · US29 · 正反贯通与交接

- [ ] T112 [US29] FR-081 FR-094 SC-032 SC-040 在 all/R/out/design.md 交总目录、差异、三树建议、后续专题接口、风险与十项交付索引。
- [ ] T113 [US29] FR-081 FR-094 SC-032 SC-040 在 all/R/out/evidence.md 记录成本、十一领域核对、局部与跨阶段修复史，复算案例并从原型反查，独立复审失败重开所有受影响项。
- [ ] T114 [US29] FR-081 FR-094 SC-040 按 all/R/recorded.json 和整批 check 的实际返回核对所有当前轮次，检查同版可读后统一交负责人评审。禁止提交或发布。

### 依赖与并行限制

任务按业务阶段编号列出，正式按 T094–096 → T106–108 → T097–105 → T109–111 → T112–114 串行。实际依赖以 [G2 记录](../../G2.md)和试点工具为准。10 和 12 互不读取候选，11 读取二者通过版，13 读取三项通过版，all 读取四项通过版。正式阶段串行。同一阶段可分开只读核对样本和反证、专业内容和组合逻辑、规则和许可、界面与口径、链接与成本。独立评审者不得参与相应制作或修复，先完成专项检查再封存复核。

### US25 · r20 · 当前阶段出口

限 T094–T096。T096 要求六项独立专题评审、修复与完整复验、阶段全局非作者同版复验，原始回复保存在轮次目录。完成后单独交负责人验收。T106 以后的阶段均未在本轮启动，负责人验收前禁止开启 12。
