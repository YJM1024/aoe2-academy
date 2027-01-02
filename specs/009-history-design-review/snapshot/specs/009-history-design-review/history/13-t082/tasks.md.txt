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

## US25 · r20 战术与统一特征候选设计（P1）

路径均相对于 specs/003-design-pyramids/。主笔负责制作与修复，非作者只读复核者按 FR-094 逐阶段全验，另人跨阶段验。按 A→B→C→D→E→F→全局推进，各项独立复验通过再勾选。A 内需求清点与独立出题可并行，F 的影响核对与交接整理可并行。不得重启工程或实验。

### A · 八层职责与接口

- [x] T091 [US25] FR-087 SC-035 在 tactical-redesign/A.md 固定实局概述、先验问题及正反例，按 data-model.md 的 Level.key、Dimension.question、Assessment.verdict 区分事实和判断。
- [x] T092 [US25] FR-087 SC-035 在 tactical-redesign/history.md 追溯六层、八层、关系、D09、r8 及侧案。反向查新问题与旧输出，列取舍依据和核实阶段。
- [x] T093 [US25] FR-088 SC-035 在 tactical-redesign/match-inputs.md 和 tactical-redesign/edges.md 定位直接/间接事实及跳层替代，按 data-model.md 的 Dependency.input、FeatureValue.scope、Handoff.ref、MatchOutcome.result 核空窗、越权、解释和结算隔离。
- [x] T094 [US25] FR-094 SC-037 在 tactical-redesign/reviews.md 记录 A 独立全验、失败修复及复验。

### B–E · 按层评阅

- [x] T095 [US25] FR-089 FR-094 SC-036 在 tactical-redesign/B.md 交 L0、L1、L2 的逐层任务、反例、样包和覆盖，核送达、重传、整组与漏扫并独验。
- [ ] T096 [US25] FR-090 FR-094 SC-036 在 tactical-redesign/C.md 交 L3 决策、尝试及动态分支，按 data-model.md 的 Template.binding 核异型、无名、错失和泄露并独验。
- [ ] T097 [US25] FR-091 FR-094 SC-036 在 tactical-redesign/D.md 交 L4、L5，核邻接、重叠、重传、恢复、退出和贡献去重并独验。
- [ ] T098 [US25] FR-092 FR-094 SC-036 在 tactical-redesign/E.md 交 L6、L7、样稿与隔离材料，核冻结、改判和断链并独验。

### F · 贯通和跨阶段复核

- [ ] T099 [US25] FR-093 FR-094 SC-037 在 tactical-redesign/F.md 交统一目录、依赖、迁移、实验及开发交接，按 data-model.md 的 Proposal.state、Manifest.revision、Run.key、Proposition.scope 核撤权、迟到、影响传播与归纳边界并独验。
- [ ] T100 [US25] FR-094 SC-037 在 tactical-redesign/reviews.md 记录同版跨阶段全局独立复验和两项裁定，阻断或未验须明示。

### B · 负责人逐层评审的补充任务

- [x] T101 [US25] FR-095 SC-038 FR-094 补充 T095 的 L0。交 tactical-redesign/L0.md、L0-features.md、L0-01395.json，核七方面、任务分流、同源去重、层内计算与 L1 隔离复算。复审及变更记录见 tactical-redesign/reviews.md。本轮不推进 T096。
- [x] T102 [US25] FR-096 SC-039 FR-094 修订 tactical-redesign/L0.md 和 L0-features.md 的业务层级与计算依赖，保留 L0-01395.json，核第七章相邻交付、短分支、汇合、删证与环路。主笔静态复算，非作者同版只读复验，记录于 tactical-redesign/reviews.md。

## US26 · r21 · L0 深化 A　通用框架设计

路径均相对 tactical-redesign/framework-A/。T103、T104 先于 T105，T106 在前三项及自查后进行。四项只覆盖本轮 A。

- [x] T103 [US26] FR-097 FR-098 SC-040 主笔在 contract.md、case.md 定义目录、身份、版本、适配及扩展契约，核来源、冲突和兼容。
- [x] T104 [US26] FR-099 FR-100 SC-041 主笔在 execution.md、read.md 定义特征依赖、分析选路、只读 API、相邻边界，核删证、拒环和权限。
- [x] T105 [US26] FR-101 SC-040 SC-041 SC-042 主笔在 README.md、catalog.json、index.html、check.py 交 01395 演算和只读评审样片，复核与 ../L0-01395.json 同版，静态演算正反例。
- [x] T106 [US26] FR-097–101 SC-040–042 独立非作者同版验全部框架和案例，在 ../reviews.md 留证。主笔修复后全验，不启动深化 B～F。

### US26 · r22 · 深化 A 四轮评审归并

- [x] T107 [US26] FR-102 SC-043 主笔归档 r21 原签件，在 tactical-redesign/framework-A/ 更新 README、contract、execution、case、read 与分析配置说明，逐项收录四部分决定与建议。
- [x] T108 [US26] FR-102 FR-103 SC-043 SC-044 主笔补同目录的特征对照、执行优化、历史问题与覆盖，实算原样、反例、引用与逻辑图。依赖 T107。
- [x] T109 [US26] FR-102 FR-103 SC-043 SC-044 独立只读复核本次归并、原签件和同版数据，主笔按需返工，记录在 tactical-redesign/reviews.md。依赖 T107、T108。

## US27 · 003 r23 · L0 深化第二批

路径以 tactical-redesign/L0-complete/ 为根。严格串行，按阶段目录验收，独立复审、必要修复及全量复验通过才勾选并转下项。证据在 reviews.md。末项覆盖前五项及 A。

- [x] T110 [US27] FR-104 SC-045 B 完整实体与分类关系。主笔交 B/README.md 与同目录定义及验证材料，独立非作者复核。
- [x] T111 [US27] FR-105 SC-046 C 特征目录与计算规则。主笔交 C/README.md 与同目录定义及验证材料，独立非作者复核。
- [x] T112 [US27] FR-106 SC-047 D 分析体系与正反向依赖。主笔交 D/README.md 与同目录定义及验证材料，独立非作者复核。
- [x] T113 [US27] FR-107 SC-048 E 输入输出与受限复算。主笔交 E/README.md 与同目录定义及验证材料，独立非作者复核。
- [x] T114 [US27] FR-108 SC-049 F 只读评审页与开发交接。主笔交 F/README.md 与同目录定义及验证材料，独立非作者复核。
- [x] T115 [US27] FR-109 SC-050 G A～F 全局独立复审。独立非作者核 ../framework-A/ 和 B/ 至 F/，主笔在 README.md 汇总入口，统一提交负责人评审。

## US28 · 003 r24 · 通用元模型 A

路径相对 tactical-redesign/metamodel-A/。本轮按 T116 → T117 → T118 → T119 进行，复核失败回到对应项并全验，不启动新的 B～F。

- [x] T116 [US28] FR-110 FR-111 SC-051 SC-052 主笔在 model.md 与 model.json 确定 20 类定义归属、22 类运行记录、共同事实与双塔输入界限。核换代、权限、版本和类型约束。
- [x] T117 [US28] FR-112 SC-053 主笔在 computation.md 与 verify.py 定义字段和特征接线、值与实际读取、多输出、重算、变更和失败恢复，核旧目录及非法输入。
- [x] T118 [US28] FR-113 SC-054 主笔在 case.md、trace.json、README.md 贯通 01395 双人实例、撤证、相邻交付与复验入口，核同源与冲突。
- [x] T119 [US28] FR-110～114 SC-051～055 独立只读非作者全量复核上述同版材料，主笔保留 reviews.md 中的原判、整改及复验依据，仅交负责人评审。

<!-- SpecFlow:003-META-A:r24:begin -->
## 评审任务 · 003-META-A
实施范围　T116、T117、T118、T119
- [x] SF-S1 评审 确定定义与实例边界
- [x] SF-S2 评审 贯通计算与双人案例
- [x] SF-FINAL 第 6 轮全局复审
<!-- SpecFlow:003-META-A:r24:end -->

## US29 · 003 r26 · 通用元模型连续评审

以下路径相对 tactical-redesign/metamodel-AF/。主笔逐项自验，独立复核者只读核本项输入与正反例，退回修后全验。负责人已通过的 US28 保留。A～F 签收依次生效，G 只作全局复核。

- [x] T120 [US29] FR-115 SC-056 A 归档 A 四轮评审。主会话维护 A/decisions.md、A/verify.py。核决策和原签件，四部分无漏项，实证、建议、模拟分开。
- [x] T121 [US29] FR-116 SC-057 B 游戏事实与适配。专题主笔维护 B/README.md、B/facts.json、B/verify.py。对照原导出和异构反例，来源、映射、授权、缺证及两塔输入可核。
- [x] T122 [US29] FR-117 SC-058 C 配置字典与关联。专题主笔维护 C/README.md、C/catalog.json、C/verify.py。逐字段核对签名和实例，20 类 182 项、公共头及 22 类关联闭合。
- [x] T123 [US29] FR-118 SC-059 D 计算与依赖。专题主笔维护 D/README.md、D/graph.json、D/verify.py。对照目录和逐人演算，全图可逆、绑定可验，分流和弱关联可追溯。
- [x] T124 [US29] FR-119 SC-060 E 实例与版本演进。专题主笔维护 E/README.md、E/replay.json、E/verify.py。复演变更、拒绝和恢复，能确定重算范围，增量与全算对照，兼容可退。
- [x] T125 [US29] FR-120 SC-061 F 只读平台与贯通。专题主笔维护 F/README.md、F/index.html、F/build.py、F/verify.py。离线走查正反路径，从两人查定义、实读、影响与交付，无写入口。
- [x] T126 [US29] FR-121 SC-062 G 跨阶段复审。主会话维护 README.md、verify.py、reviews.md。冻结同版独立验收，A～F 同版证据一致，业务裁决完整可交技术设计。

<!-- SpecFlow:003-META-AF:r25:begin -->
## 评审任务 · 003-META-AF
实施范围　T120、T121、T122、T123、T124、T125、T126
- [ ] SF-S1 评审 归档 A 四轮评审
- [ ] SF-S2 评审 游戏事实与适配
- [ ] SF-S3 评审 配置字典与关联
- [ ] SF-S4 评审 计算与依赖
- [ ] SF-S5 评审 实例与版本演进
- [ ] SF-S6 评审 只读平台与贯通
- [ ] SF-S7 评审 跨阶段复审
- [ ] SF-FINAL 第 1 轮全局复审
<!-- SpecFlow:003-META-AF:r25:end -->

US29 登记更正　r25 开工显示格式未通过，零步结束。上方 r25 管理段仅留痕，实际任务 T120～T126、范围及全部判据不变，按 r26 登记。

<!-- SpecFlow:003-META-AF:r26:begin -->
## 评审任务 · 003-META-AF
实施范围　T120、T121、T122、T123、T124、T125、T126
- [x] SF-S1 评审 归档 A 四轮评审
- [x] SF-S2 评审 游戏事实与适配
- [x] SF-S3 评审 配置字典与关联
- [x] SF-S4 评审 计算与依赖
- [x] SF-S5 评审 实例与版本演进
- [x] SF-S6 评审 只读平台与贯通
- [x] SF-S7 评审 跨阶段复审
- [x] SF-FINAL 第 4 轮全局复审
<!-- SpecFlow:003-META-AF:r26:end -->

> r27 于首步按负责人最新指令取消，未验收。旧计划与编号 T127～T130 全部停止，以下 r28 仅保留提示词和 L0 收尾。

## US30 · r28 · P1 交接提示词与 L0 收尾

> **T132 收尾后负责人确认**　[L0 业务设计正式定稿](tactical-redesign/L0-final.md)。外部依赖为标准化游戏事实适配与复验，待独立会话完成设计后另行安排，尚未启动。L1 暂不启动。

按序由主会话完成，证据限原始讨论材料和 L0。下列路径相对本功能目录。

- [x] T131 [US30] FR-126 SC-067 核原文、纠偏和复算入口，交 tactical-redesign/game-facts-prompt.md。按 data-model.md 的 Handoff.ref 绑定依据。
- [x] T132 [US30] FR-127 SC-068 在 tactical-redesign/L0-closeout.md 归档评审结论、现用边界、反例和实证，在 tactical-redesign/README.md 加入口。按 data-model.md 的 Manifest.revision、Assessment.verdict、FeatureValue.scope、Dependency.input 区分原件、口径和证据，全件同版独审。

<!-- SpecFlow:003-L0-CLOSE:r28:begin -->
## 评审任务 · 003-L0-CLOSE
实施范围　T131、T132
- [x] SF-S1 评审 写交接提示词
- [x] SF-S2 评审 收尾 L0
- [x] SF-FINAL 第 2 轮全局复审
<!-- SpecFlow:003-L0-CLOSE:r28:end -->

## US31 · r29 · L1 正式设计和流水线预研

下列文件均相对 tactical-redesign/L1/。T133～138 按序验收，T139 从开工并行，T140 等以上全部。主会话负责统一交付。

- [x] T133 [US31] FR-128 SC-069 架构组 A/questions.md、A/README.md、A/history.md 独立分析、身份边界与历史处置。依 data-model.md 的 Level.key、Assessment.verdict。
- [x] T134 [US31] FR-129 SC-070 实体组 B/README.md、B/schema.json、B/verify.py 配置、属性、关系与实例约束。依 data-model.md 的 Template.binding、Manifest.revision。
- [x] T135 [US31] FR-130 SC-071 计算组 C/README.md、C/catalog.json、C/verify.py 逐输出规则、依赖树和反向影响。依 data-model.md 的 FeatureValue.scope、Dependency.input。
- [x] T136 [US31] FR-131 SC-072 分析组 D/README.md、D/analysis.json、D/verify.py 专业问题、策略、方法及反例。依 data-model.md 的 Dimension.question、Proposition.scope。
- [x] T137 [US31] FR-132 SC-073 交付组 E/README.md、E/replay.py、E/pack.json、E/consume.py、E/verify.py 输出和隔离复算。依 data-model.md 的 Run.key、Handoff.ref、MatchOutcome.result。
- [x] T138 [US31] FR-133 SC-074 只读组 F/README.md、F/build.py、F/index.html、F/verify.py 贯通与开发交接。
- [x] T139 [P] [US31] FR-134 SC-075 各层预研人 research/L2.md 至 research/L7.md，主会话 research/README.md 核对反馈。依 data-model.md 的 Proposal.state。
- [x] T140 [US31] FR-135 SC-076 主会话 README.md、verify.py、reviews.md 总览、同版重验、独立复审记录及统一评审入口。

<!-- SpecFlow:003-ATOMIC:r29:begin -->
## 评审任务 · 003-ATOMIC
实施范围　T133、T134、T135、T136、T137、T138、T139、T140
- [x] SF-S1 评审 A 业务架构
- [x] SF-S2 评审 B 实体模型
- [x] SF-S3 评审 C 特征计算
- [x] SF-S4 评审 D 专业分析
- [x] SF-S5 评审 E 相邻交付
- [x] SF-S6 评审 F 只读与交接
- [x] SF-S7 评审 流水线预研
- [x] SF-S8 评审 全局独立复审
- [x] SF-FINAL 第 3 轮全局复审
<!-- SpecFlow:003-ATOMIC:r29:end -->

## US32 · r30 · 玩家命令与多主体原子行为

下列路径相对 tactical-redesign/L1-r30/。共用 data-model.md 的 Manifest、Level、Assessment、FeatureValue、Dependency、Dimension、Run、Handoff 身份及版本规则。每组含正式方案和独立可读讲解，核验器与非作者验收范围一致。可以并行预作，逐项放行。

- [x] T141 [US32] FR-136 SC-077 A1 交 A/README.md、A/questions.md、A/history.md、A/review.md、A/verify.py。A2 核命令身份、生命周期、作用及证据边界、历史反查和双人例。
- [x] T142 [US32] FR-137 SC-078 B1 交 B/README.md、B/schema.json、B/review.md、B/verify.py。B2 按 A 核实体、成员队列、关系约束及实证/合成实例。
- [x] T143 [US32] FR-138 SC-079 C1 交 C/README.md、C/catalog.json、C/queue.py、C/review.md、C/verify.py。C2 按 A/B 核依赖、计算深度、队列演算、消耗与效果归属。
- [x] T144 [US32] FR-139 SC-080 D1 交 D/README.md、D/analysis.json、D/review.md、D/verify.py。D2 核对应 C 的问题、策略、方法、机制、边界及反例。
- [x] T145 [US32] FR-140 SC-081 E1 交 E/README.md、E/review.md、E/replay.py、E/pack.json、E/consume.py、E/verify.py。E2 核双向隔离、实包、恢复、未配与错包拒绝。
- [x] T146 [US32] FR-141 SC-082 F1 交 F/README.md、F/review.md、F/build.py、F/index.html、F/verify.py。F2 核同版重建、双人正反查、案例/模拟区分及开发交接。
- [x] T147 [US32] FR-142 SC-083 主会话交 README.md、verify.py、reviews.md，逐组原件及证据见 evidence/，非作者 G1 对完整候选和全部设计判据同版复验，合格后统一交付。

<!-- SpecFlow:003-COMMAND:r30:begin -->
## 评审任务 · 003-COMMAND
实施范围　T141、T142、T143、T144、T145、T146、T147
- [x] SF-S1 评审 A 命令身份
- [x] SF-S2 评审 B 实体配置
- [x] SF-S3 评审 C 特征与队列
- [x] SF-S4 评审 D 分析规则
- [x] SF-S5 评审 E 相邻交付
- [x] SF-S6 评审 F 只读交接
- [x] SF-S7 评审 跨阶段复审
- [x] SF-FINAL 第 4 轮全局复审
<!-- SpecFlow:003-COMMAND:r30:end -->

## US33 · r31 · L0～L1 专项（A→F→全局）

以下路径相对 tactical-redesign/L0-L1-integrity/r31/。每章含 README.md、review.md、verify.py、evidence/results.json，主笔用获准方案 §7 全部适用题自测，复核独立出题、验同版，归档到根 evidence/。

- [x] T148 [US33] FR-143 主笔 A 依据侧会话交接与获准样本完成 A/ 及 sources.json pairing.csv questions.md samples.csv queries.sql，交 B。
- [x] T149 [US33] SC-084 复核 A 独立验 A/verify.py 与反例，记录 evidence/A-*.md，退修复验后放行。

- [x] T150 [US33] FR-144 主笔 B 依据A 签本与旧版完成 B/ 及 fields.csv routes.json l0-contract.json pack-observed.json diff.md requests.md project.py，交 C。
- [x] T151 [US33] SC-085 复核 B 独立验 B/verify.py 与反例，记录 evidence/B-*.md，退修复验后放行。

- [x] T152 [US33] FR-145 主笔 C 依据B 签本与旧版完成 C/ 及 coverage.csv missing-nine.md reads.json cases.json corrections.md consume.py，交 D。
- [x] T153 [US33] SC-086 复核 C 独立验 C/verify.py 与反例，记录 evidence/C-*.md，退修复验后放行。

- [x] T154 [US33] FR-146 主笔 D 依据C 签本与旧版完成 D/ 及 capabilities.csv task-model.json transitions.csv traces.json decisions.md queue.py，交 E。
- [x] T155 [US33] SC-087 复核 D 独立验 D/verify.py 与反例，记录 evidence/D-*.md，退修复验后放行。

- [x] T156 [US33] FR-147 主笔 E 依据D 签本与旧版完成 E/ 及 impact-model.json ledger.json attribution.csv migration.csv decisions.md impact.py，交 F。
- [x] T157 [US33] SC-088 复核 E 独立验 E/verify.py 与反例，记录 evidence/E-*.md，退修复验后放行。

- [x] T158 [US33] FR-148 主笔 F 依据E 签本与旧版完成 F/ 及 trace.json history.csv changes.md contracts/api.json contracts/pack.json reader/replay.py reader/receive.py build.py index.html development.md limits.md，交 总验收。
- [x] T159 [US33] SC-089 复核 F 独立验 F/verify.py 与反例，记录 evidence/F-*.md，退修复验后放行。

- [x] T160 [US33] FR-149 SC-090 主会话据六章整合 README.md、reviews.md、verify.py 与 contract.json，独立全审归档 evidence/G-*.md 后走 SpecFlow 同版复审。

<!-- SpecFlow:003-INTEGRITY:r31:begin -->
## 评审任务 · 003-INTEGRITY
实施范围　T148、T149、T150、T151、T152、T153、T154、T155、T156、T157、T158、T159、T160
- [x] SF-S1 评审 A 来源与证据
- [x] SF-S2 评审 B 基础事件
- [x] SF-S3 评审 C 原子行为诊断
- [x] SF-S4 评审 D 统一任务
- [x] SF-S5 评审 E 统一影响
- [x] SF-S6 评审 F 贯通交接
- [x] SF-S7 评审 跨阶段全案
- [ ] SF-R2-task 整改 Step 4　G1 新增等待容量与缺证并存、D 权责对 E 分项的生效界两项阻断，回到 T154，联验 D/E/F 和全案。见 evidence/G-1.md
- [ ] SF-FINAL 第 2 轮全局复审
<!-- SpecFlow:003-INTEGRITY:r31:end -->
