# 设计对象与核对约束

本页为本次设计任务的定位索引。字段清单与取值由对应专题维护。

| 必核字段 | 约束 | 专题 |
|---|---|---|
| Level.key | 三个命名空间各 0～7，旧号不漂移 | D01 |
| Dimension.question | 绑定具体层与问题 | D02 |
| FeatureValue.scope | 有对象、时窗、视角和截止，跨局分开 | D03 |
| Dependency.input | 固定修订，单次计算无环 | D04 |
| Template.binding | 可回查模板层次与版本 | D05 |
| Proposal.state | 未经验证不得启用 | D06 |
| Manifest.revision | 已生效清单不可覆盖 | D07 |
| MatchOutcome.result | 逐方且允许未知和冲突 | D08 |
| Assessment.verdict | 判断与证据分离 | D09 |
| Proposition.scope | 限适用范围和反例 | D10 |
| Run.key | 重试不重复发布 | D11 |
| Handoff.ref | 指定对象及修订 | D12 |

## US6 · r4 的 110 点逻辑设计

[字段与关系入口](../../docs/architecture/entities/README.md) · [通用值与修订](../../docs/architecture/entities/common.md) · [双向关系](../../docs/architecture/entities/relations.md)

D01–D12 仍为前序依据。上述 Proposition.scope 在知识共用结构中查，Handoff.ref 是跨模块携带的固定引用。两者不增加独立叶。

## US7 · 三树索引

以稳定的功能点、技术点和实体点编号关联。功能与技术的边表示需要核对的职责。实体索引区分直接业务对象与支撑所作用的对象。它们是设计导航，不增加实体、持久化关系或运行时权限。层标与技术编号分别解析。

## US8 · 范围索引

沿用功能号、技术号与实体号。主键仍为树别与末项号。MVP 优先级、执行步骤、原阶段与适用条件分开读取。层级目录和分页是同一修订的阅读方式，继续引用 69 报告、21 比赛事实版本、35 战术分析版本及对应层主体。反馈记录是协作材料，不增加领域实体。

## US9 · 分析定义与实例

复用 20、22–28 及 52–58 的既有实体，不新建领域类型。问题、方法和输出以[比赛目录](../../docs/architecture/match-analysis/README.md)中的行号及键反查。值绑定主体、单位、范围、版本及来源。额外规则只约束设计输入，不新建数据库字段。

## US10 · 战术选择与判断

所有权与基数按[战术实体](../../docs/architecture/entities/05-tactics.md)。N18 可独立保留线索。N17、32、33 完成同一决策的时点核验后才可能形成 36。37–40 组织跨点关系，34 记录独立可撤回的解释，35 固定依据与范围。L0–2 复用 22、25、26。新键走 56/58，N21/N22 管计划与结果。新增键清单见[战术索引](../../docs/architecture/tactical-analysis/features.md)。
