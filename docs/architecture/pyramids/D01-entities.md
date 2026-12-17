# D01 · 从实体点到比赛实例

[三塔设计](README.md) · [系统实体树](../../capabilities/entity-tree.md) · [过程与依据](../../../specs/003-design-pyramids/plan.md)

一局里两个靶场各开一个训练任务。教练提出两种解释，一种为了抢攻，另一种为了补损。系统应保留 **两项具体行为、一条共享模式、两个可反驳的解释**。若第二座建筑只是同一个对象的重复快照，连第二项行为也不能凭空增加。

## 1　对象的三个尺度

| 尺度 | 身份与例子 | 谁可改动 |
|---|---|---|
| 目录 | `entity.BehaviorPattern` 是系统实体树的一个叶子。定义“哪一种东西可以由别人独立引用” | 领域目录维护者，按修订追加 |
| 类型 | `M5` 是行为模式的层级定义，含属性、输入边界和允许的关系。并行生产是子类型，不能另计一层 | 定义修订，绑定规则与适用范围 |
| 实例 | 某局某方某两项训练形成的模式 p17，事实修订 r3。L2 同号引用 p17，另挂战术初判 | 事实生产者修订 p17，战术解释另修 |

树负责归类。塔负责逐层提出新问题。一个叶子可被多个层引用，一个层可容纳主体与若干独立附属实体。三树的跨引均不改变叶子归属。

## 2　定义关系与约束

```mermaid
erDiagram
  Pyramid ||--|{ Level : orders
  Level ||--o{ EntitySubtype : admits
  Level ||--|{ LevelAttribute : defines
  LevelAttribute }o--o| FeatureDefinition : refers
  LevelAttribute }o--o| Dimension : opens
  Dimension ||--o{ StrategyBinding : selects
  StrategyBinding }o--|| Strategy : pins
  Strategy ||--|{ Step : composes
  Step }o--|| Method : calls
  Method }o--o{ Executor : permits
  Level ||--o{ Membership : projects
  Membership }o--|| Instance : identifies
  Instance ||--|{ Revision : preserves
```

| 对象 | 必填项和唯一性 | 变更语义 |
|---|---|---|
| Pyramid | pyramid_id、code、名称、职责、revision。本版 M/L/K | 同塔修订不能改写旧层定义 |
| Level | Level.key、pyramid_ref、ordinal、entity_point、问题、允许输入和边类型。每塔序位 0～7，组合唯一 | key 如 M7。ordinal 只作索引，不能据此做全量继承或强制串行 |
| EntitySubtype | type_id、level_ref、父类、判据、适用域、互斥组、修订 | 实例可获多标签，记录支持、否决和未决。临时标签不改变实例身份 |
| LevelAttribute | 归属层、属性键、业务角色、值型、基数、来源、用途、必需条件、更新规则、可见性、定义引用 | 层内同键同义。子类可以收窄适用条件，改单位或问题另立定义 |
| Membership | 层引用、实例引用、角色、分类断言、有效范围、证据 | 同一实例多处投影只计一次。层内增补结果随判断修订 |
| Instance / Revision | 领域 ID、类型、scope、producer、父修订、内容摘要、状态、变更原因 | 新证据修订同一对象，拆分或合并产生新 ID，旧 ID 保留去向 |

详见[共享契约](../contracts.md)。每个引用带 kind、id、revision，不能以当前最新版补缺。来源、构建、观察者、截止和证据定位固定到不可变修订。发生、可知、入库是三种时间。

## 3　属性的角色与实际取值

| L3 示例属性 | 业务角色 | 值型及基数 | 取值与消费者 |
|---|---|---|---|
| point_id | 标识 | ID ×1 | 创建时指定，引用稳定 |
| owner、decision_at | 基础 | 主体引用 ×1，可知决策时点或区间 ×0..1 | 据事件与证据绑定。时间缺失须记录原因，分析可显式引用 |
| caption | 描述 | 多语言文本 ×0..n | 人工说明或展示模板。默认不进入模型、缓存分析键和分类 |
| patterns | 关系 | Ref 集合 ×0..n | L2 共享，错失机会可以没有已执行模式，但须有机会证据 |
| review_state | 管理 | 状态 ×1 | 待核、限用、确认或退役。审批不改变原始读数 |
| occupied_time | 特征 | 定义引用 ×1，值按范围稀疏记录 | 读取 D03 的占用量，可用于展示与成本分析 |
| timing | 分析维度 | 维度绑定 ×1，执行及判断 ×0..n | 用 D02 的问题契约取得结果，允许多个竞争解释 |

纯说明改成分析输入时显式注册其语义、许可、来源和适用范围。文本不得绕过视角约束进入提示。说明可以引用计算值，换语言不改变数值。通用元数据统一附在修订上，避免每个领域重建七类字段。

## 4　实例边界

- 来源按内容摘要标识。多个来源指向同局需同局证据和计时校准。Recording 只证明材料身份，Match 管席位、队伍与局内时钟。
- 局内物体引用至少含比赛、对象号、创建代次，变更归属按时间段解析。原子行为以主体代次、任务链和生命周期区分，同任务进度更新不再立项。
- M1→L0、M4→L1、M5→L2 保留事实 ID。FactRevision 追加新事实，AssessmentRevision 绑定确切事实修订，AnalysisRun 只记录生成经过。L3 的主体、选择问题或独立机会发生变化才另建战术点。只改可能目的时允许同点并存多个 Assessment。
- 知识以可单独反驳的主张立项，支持例和反例是证据关系。多个分类路径不增加样本。沙盘从父快照另立 Scenario，不能回填原局。

**反向核对**　从“扩产抢攻”回查到 L3 判断、L2 引用、M5、两个 M4 及证据行。删去一项有效时段后，未受影响的训练行为保留，模式与依赖它的判断待复核。只改 caption 时整条链保持原修订。
