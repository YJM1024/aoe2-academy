# 系统实体树 · 从实体点找到定义与用途

[三塔设计](../architecture/pyramids/README.md) · [产品功能树](product-tree.md) · [技术能力树](capability-tree.md) · [原双向映射](mapping.md)

**实体点**是可独立辨认、引用或修订的一类对象。下面每一项带 `entity.` 的名称都是叶子，行名是归类路径。点击进入专业设计后查属性、身份、来源和使用者。树只决定主要归属，同一实体的其他用途通过引用表达。

- 产品功能树的叶子叫功能点，回答用户完成什么。
- 技术能力树的叶子叫技术点，回答需要哪项技术。
- 系统实体树的叶子叫实体点，回答技术读写什么、功能给人看什么。

**三座金字塔**在实体树中组织比赛、战术和知识的不同层次。树上的一个实体点可以跨层复用。例子是训练行为在 M4 建立后投影到 L1。既有两树的编号和拆分保持不变。

## 实体点目录 r1

| 系统 → 分支 → 组 | 叶子 | 身份边界 |
|---|---|---|
| [定义](../architecture/pyramids/D01-entities.md) → 类型 | `entity.Pyramid` 金字塔、`entity.Level` 层级、`entity.EntitySubtype` 子类型、`entity.LevelAttribute` 层级属性 | 属性归属层，子类型不增加层数 |
| 定义 → 关联 | `entity.Membership` 层归属、`entity.Relation` 关系、`entity.Revision` 修订 | 两端身份与有效范围，历史引用固定到修订 |
| 环境 → 规则 | `entity.Ruleset` 规则包、`entity.Map` 地图、`entity.Civilization` 文明、`entity.UnitType` 单位类型、`entity.BuildingType` 建筑类型 | 类型与构建绑定，区别于局内实例 |
| 环境 → 赛事 | `entity.EventSeries` 赛事系列、`entity.Match` 对局、`entity.Player` 玩家、`entity.Team` 队伍、`entity.Seat` 席位、`entity.GameObject` 局内对象 | 赛事按规则和局序，玩家不等于单局席位，单位和建筑分代次 |
| [比赛](../architecture/pyramids/D08-match.md) → M0 | `entity.Recording` 来源、`entity.MatchManifest` 比赛清单、`entity.FactRevision` 事实版本 | 来源摘要与比赛身份分开 |
| 比赛 → M1 / M2 | `entity.MatchEvent` 事件、`entity.Observation` 观测 | 原始次序与观测时刻分别保留 |
| 比赛 → M3 / M4 | `entity.Metric` 指标、`entity.AtomicAction` 原子行为 | 统计窗口与动作生命周期分开 |
| 比赛 → M5 / M6 / M7 | `entity.BehaviorPattern` 模式、`entity.MatchPhase` 局势段、`entity.MatchOutcome` 终局结算 | 成员结构、阶段边界、终局证据分别修订 |
| [战术](../architecture/pyramids/D09-tactics.md) → L0 / L1 / L2 | `entity.TacticalEvent` 事件投影、`entity.TacticalAction` 行为投影、`entity.TacticalPattern` 模式投影 | 读取模型各自独立，事实 ID 复用 M1、M4、M5 |
| 战术 → 决策 | `entity.Opportunity` 决策机会、`entity.Option` 可行选项、`entity.Assessment` 判断、`entity.AssessmentRevision` 分析修订 | 可选、已选、事后解释各自有证据 |
| 战术 → L3 / L4 / L5 | `entity.TacticalPoint` 战术点、`entity.Combination` 战术组合、`entity.Campaign` 高级聚合战术 | 局部决策、角色协同、目标延续 |
| 战术 → L6 / L7 | `entity.PhaseStrategy` 阶段战略、`entity.MatchStrategy` 全局战略 | 一方或一队的分段目标及整局路线 |
| [知识](../architecture/pyramids/D10-knowledge.md) → 共用 | `entity.Proposition` 主张、`entity.Case` 正反案例、`entity.Variant` 变体 | 主张按可反驳断言，案例按机会去重 |
| 知识 → K0 / K1 | `entity.Term` 事实与术语、`entity.Procedure` 操作程序 | 版本边界和操作步骤 |
| 知识 → K2 / K3 | `entity.TacticalMethod` 战术方法、`entity.ConditionalRule` 条件判断 | 技巧及改判条件，区别于程序识别规则 |
| 知识 → K4 / K5 | `entity.Principle` 原则、`entity.CognitiveModel` 认知模型 | 限域规律与可区分预测 |
| 知识 → K6 / K7 | `entity.StrategicJudgment` 战略意识、`entity.Style` 风格与哲学 | 分配原则和稳定偏好 |
| [分析](../architecture/pyramids/D02-dimensions.md) → 能力 | `entity.Dimension` 分析维度、`entity.Strategy` 分析策略、`entity.Method` 分析方法、`entity.Executor` 执行器 | 问题、编排、算法、执行环境独立选择 |
| [分析](../architecture/pyramids/D03-features.md) → 特征 | `entity.FeatureDefinition` 定义、`entity.FeatureBinding` 绑定、`entity.FeatureValue` 特征值、`entity.Transform` 转换 | 定义全局复用，值有对象和范围 |
| [分析](../architecture/pyramids/D06-evolution.md) → 演化 | `entity.Template` 模板、`entity.PatternDefinition` 模式定义、`entity.Detector` 识别规则、`entity.Proposal` 候选变更、`entity.Manifest` 分析清单 | 结构、如何识别和本次启用的版本各自可查 |
| [运行](../architecture/pyramids/D11-execution.md) → 审计 | `entity.Evidence` 证据、`entity.Dependency` 依赖、`entity.Run` 运行、`entity.Evaluation` 评测 | 来源定位、空查询、运行回执、留出结果分开追踪 |
| [应用](../architecture/pyramids/D12-system.md) → 学习与回放 | `entity.Report` 报告、`entity.Annotation` 标注、`entity.Exercise` 练习、`entity.Profile` 能力画像 | 视角、题面、作答及个人授权分别限制 |
| 应用 → 备战 | `entity.Preparation` 备战计划、`entity.Scenario` 推演分支 | 分支使用父快照，推演结果不进入比赛事实 |

## 三树交叉索引

按[功能明细](product.csv)和[技术明细](capability.csv)的真实叶号建立首批设计映射。既有映射有些只到父项，下表细分到叶的关系是本次设计建议，未覆盖的叶子不推定完成。`tech.M7` 是历史技术分组“同条件对照”，比赛层级 M7 是终局结算。

| 实体点 | 功能点 | 技术点 | 流向和反查 |
|---|---|---|---|
| entity.AtomicAction | product.F11.01 | tech.M2.02 | 从逐设施任务回查生产次序 |
| entity.BehaviorPattern | product.F11.04 | tech.M2.03 | 两设施进度支持有效产能判读 |
| entity.TacticalPattern | product.F19.02 | tech.T1.01 | 跨窗模式引用同一事实 |
| entity.TacticalPoint | product.F19.05 | tech.T3.01 | 由合并成员回到独立决策点 |
| entity.Opportunity | product.F24.02 | tech.T5.02 | 由截止追查可行选项 |
| entity.Assessment | product.F16.05 | tech.G3.03 | 拦截结局倒灌 |
| entity.MatchOutcome | product.F16.05 | tech.G3.03 | 只在揭晓后读取结局，新层尚待独立生产能力登记 |
| entity.MatchStrategy | product.F16.01 | tech.T6.04 | 对比竞争路线 |
| entity.Term | product.F47 | tech.K1 | 依构建解释术语 |
| entity.ConditionalRule | product.F54 | tech.K3 | 题目查主张修订 |
| entity.Case | product.F58 | tech.K5.01 | 独立正反与不可比机会 |
| entity.Scenario | product.F72 | tech.B2 | 从推演比较回查父快照 |
| entity.Annotation | product.F41 | tech.A4 | 事前冻结和揭晓 |

用例经过多个实体时沿引用继续查，不把实体点塞进功能或技术的父子结构。新增实体点需确认有独立身份、生命周期或修订责任。只有显示样式差异时沿用原实体。
