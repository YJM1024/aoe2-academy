# 战术输出与跨层取数索引

[总图](README.md) · [复算](cases.md) · [r7 比赛特征](../match-analysis/features.md) · [比赛输入反查](#inputs)

本版有 77 个问题或处理步骤、151 个具名输出端口。输出含特征值、已有对象引用、命题、处理状态和核查清单，不能一律当作新增数值特征。沿用 D03 的 `decision.slack_ms`。同一问题在不同主体或窗口可以有很多次取值。L3 的 42 项中，6 项用于发现和准备，14 项为公共问题，16 项为八个族的专属问题，另有 6 项负责选路、未知回退与签出。

| 层 | 问题与步骤 | 输出键 |
| --- | ---: | ---: |
| [L0](#layer-l0) | 5 | 11 |
| [L1](#layer-l1) | 5 | 10 |
| [L2](#layer-l2) | 5 | 9 |
| [L3](#layer-l3) | 42 | 79 |
| [L4](#layer-l4) | 5 | 10 |
| [L5](#layer-l5) | 5 | 12 |
| [L6](#layer-l6) | 5 | 10 |
| [L7](#layer-l7) | 5 | 10 |

下表给出问题的可选输入依赖，点击编号查看具体方法、执行器和拒绝条件。横线表示没有在其他问题的输入列直接列名，仍可用于报告、审计或重跑。实际取数按选中分支及 66 记录。

<a id="layer-l0"></a>
## L0

| 输出 | 含义和值型 | 生产问题 | 直接使用 |
| --- | --- | --- | --- |
| `cue.source` | 发生及原行（引用组） | [L0.01](L0.md#l0-01) | [L0.02](L0.md#l0-02) [L0.03](L0.md#l0-03) [L0.04](L0.md#l0-04) [L0.05](L0.md#l0-05) [L1.01](L1.md#l1-01) |
| `cue.unresolved` | 待解（原码及原因集） | [L0.01](L0.md#l0-01) | [L0.05](L0.md#l0-05) |
| `cue.roles` | 参与关系（角色引用集） | [L0.02](L0.md#l0-02) | [L0.03](L0.md#l0-03) [L0.04](L0.md#l0-04) [L1.01](L1.md#l1-01) [L3.02](L3.md#l3-02) |
| `cue.location` | 作用锚（坐标及角色） | [L0.02](L0.md#l0-02) | [L0.03](L0.md#l0-03) [T1.02](L3-analysis.md#t1-02) [L4.01](L4.md#l4-01) |
| `cue.known` | 可知时刻（毫秒界） | [L0.03](L0.md#l0-03) | [L0.04](L0.md#l0-04) [L3.03](L3.md#l3-03) [L3.04](L3.md#l3-04) [T1.01](L3-analysis.md#t1-01) [X3.14](L3-types.md#x3-14) |
| `cue.channel` | 获知途径（枚举与证据） | [L0.03](L0.md#l0-03) | [L0.04](L0.md#l0-04) [L3.03](L3.md#l3-03) [T1.03](L3-analysis.md#t1-03) [X3.14](L3-types.md#x3-14) |
| `cue.blind` | 不可判范围（时段及原因） | [L0.03](L0.md#l0-03) | [L0.05](L0.md#l0-05) [L3.03](L3.md#l3-03) |
| `cue.trigger` | 适用事件（22 引用集） | [L0.04](L0.md#l0-04) | [L0.05](L0.md#l0-05) [L2.03](L2.md#l2-03) [L3.01](L3.md#l3-01) [L3.04](L3.md#l3-04) [T1.01](L3-analysis.md#t1-01) |
| `cue.order` | 可证先后（偏序边） | [L0.04](L0.md#l0-04) | [L3.03](L3.md#l3-03) [L3.04](L3.md#l3-04) [T1.01](L3-analysis.md#t1-01) |
| `cue.audit` | 清点（分母与各去向） | [L0.05](L0.md#l0-05) | [L1.05](L1.md#l1-05) [L3.01](L3.md#l3-01) |
| `cue.search` | 扫描依据（66 引用集） | [L0.05](L0.md#l0-05) | [L3.01](L3.md#l3-01) |

<a id="layer-l1"></a>
## L1

| 输出 | 含义和值型 | 生产问题 | 直接使用 |
| --- | --- | --- | --- |
| `act.chain` | 任务及来源（有向引用） | [L1.01](L1.md#l1-01) | [L1.02](L1.md#l1-02) [L1.04](L1.md#l1-04) [L1.05](L1.md#l1-05) [L2.02](L2.md#l2-02) [L3.06](L3.md#l3-06) [T1.07](L3-analysis.md#t1-07) [X3.05](L3-types.md#x3-05) [X3.09](L3-types.md#x3-09) [X3.15](L3-types.md#x3-15) [X3.17](L3-types.md#x3-17) [L5.01](L5.md#l5-01) |
| `act.roles` | 角色分工（引用组） | [L1.01](L1.md#l1-01) | [L1.03](L1.md#l1-03) [L2.03](L2.md#l2-03) [L3.02](L3.md#l3-02) [T1.02](L3-analysis.md#t1-02) [X3.01](L3-types.md#x3-01) [X3.03](L3-types.md#x3-03) [X3.07](L3-types.md#x3-07) [X3.08](L3-types.md#x3-08) [L4.01](L4.md#l4-01) |
| `act.progress` | 证实阶段（枚举与时间界） | [L1.02](L1.md#l1-02) | [L1.04](L1.md#l1-04) [T1.07](L3-analysis.md#t1-07) [T1.11](L3-analysis.md#t1-11) [X3.01](L3-types.md#x3-01) [X3.05](L3-types.md#x3-05) [X3.16](L3-types.md#x3-16) |
| `act.terminal` | 封口（结果及依据） | [L1.02](L1.md#l1-02) | [L1.05](L1.md#l1-05) [T1.07](L3-analysis.md#t1-07) [T1.11](L3-analysis.md#t1-11) [X3.05](L3-types.md#x3-05) [X3.08](L3-types.md#x3-08) [L5.05](L5.md#l5-05) |
| `act.spans` | 责任段（区间组） | [L1.03](L1.md#l1-03) | [L2.02](L2.md#l2-02) [T1.04](L3-analysis.md#t1-04) [T1.09](L3-analysis.md#t1-09) [T1.10](L3-analysis.md#t1-10) [X3.03](L3-types.md#x3-03) [X3.07](L3-types.md#x3-07) [X3.09](L3-types.md#x3-09) [X3.11](L3-types.md#x3-11) [L4.01](L4.md#l4-01) [L4.02](L4.md#l4-02) [L4.03](L4.md#l4-03) [L5.01](L5.md#l5-01) [L5.03](L5.md#l5-03) [L6.02](L6.md#l6-02) |
| `act.inputs` | 实付及占用（分类量和贡献键） | [L1.03](L1.md#l1-03) | [T1.04](L3-analysis.md#t1-04) [T1.07](L3-analysis.md#t1-07) [T1.09](L3-analysis.md#t1-09) [X3.16](L3-types.md#x3-16) [X3.18](L3-types.md#x3-18) [L4.03](L4.md#l4-03) [L5.03](L5.md#l5-03) |
| `act.holes` | 未决占用（时段及理由） | [L1.03](L1.md#l1-03) | [L1.05](L1.md#l1-05) |
| `act.transitions` | 转移（前后任务、类型与时间界） | [L1.04](L1.md#l1-04) | [L2.02](L2.md#l2-02) [L3.02](L3.md#l3-02) [L3.06](L3.md#l3-06) [T1.07](L3-analysis.md#t1-07) [T1.11](L3-analysis.md#t1-11) [X3.03](L3-types.md#x3-03) [X3.10](L3-types.md#x3-10) [L4.02](L4.md#l4-02) [L5.01](L5.md#l5-01) [L5.02](L5.md#l5-02) [L6.04](L6.md#l6-04) |
| `act.pool` | 有权任务（25 引用集） | [L1.05](L1.md#l1-05) | [L2.01](L2.md#l2-01) [L3.01](L3.md#l3-01) |
| `act.residue` | 未配活动（来源与原因集合） | [L1.05](L1.md#l1-05) | [L2.01](L2.md#l2-01) [L3.01](L3.md#l3-01) |

<a id="layer-l2"></a>
## L2

| 输出 | 含义和值型 | 生产问题 | 直接使用 |
| --- | --- | --- | --- |
| `motif.roster` | 初判清单（26 引用集） | [L2.01](L2.md#l2-01) | [L2.02](L2.md#l2-02) [L2.03](L2.md#l2-03) [L2.04](L2.md#l2-04) [L2.05](L2.md#l2-05) [L3.01](L3.md#l3-01) |
| `motif.remainder` | 未配与未扫（来源及范围） | [L2.01](L2.md#l2-01) | [L2.05](L2.md#l2-05) [L3.01](L3.md#l3-01) [X3.19](L3-types.md#x3-19) |
| `motif.relations` | 结构判据（关系及证据组） | [L2.02](L2.md#l2-02) | [L2.03](L2.md#l2-03) [L3.02](L3.md#l3-02) [X3.01](L3-types.md#x3-01) |
| `motif.exceptions` | 限制（缺口与冲突集） | [L2.02](L2.md#l2-02) | [L2.03](L2.md#l2-03) |
| `motif.bundle` | 初判材料（引用与摘要指纹） | [L2.03](L2.md#l2-03) | [L2.04](L2.md#l2-04) |
| `motif.read` | 初判（34 引用或缺证说明） | [L2.04](L2.md#l2-04) | [L2.05](L2.md#l2-05) |
| `motif.leads` | 追问建议（成员与问题组） | [L2.04](L2.md#l2-04) | [L2.05](L2.md#l2-05) [L3.01](L3.md#l3-01) [X3.01](L3-types.md#x3-01) |
| `motif.coverage` | 初判覆盖（分子、分母及比例） | [L2.05](L2.md#l2-05) | — |
| `motif.debt` | 欠项（ID 与原因集） | [L2.05](L2.md#l2-05) | [L3.01](L3.md#l3-01) |

<a id="layer-l3"></a>
## L3

| 输出 | 含义和值型 | 生产问题 | 直接使用 |
| --- | --- | --- | --- |
| `lead.sources` | 发现路径（分池引用集） | [L3.01](L3.md#l3-01) | [L3.02](L3.md#l3-02) |
| `lead.slices` | 搜索范围（区间与精度） | [L3.01](L3.md#l3-01) | [L3.02](L3.md#l3-02) |
| `lead.open` | 未查项（原因与重试位置） | [L3.01](L3.md#l3-01) | [L3.02](L3.md#l3-02) |
| `lead.question` | 选择问题（签名与问题文本） | [L3.02](L3.md#l3-02) | [L3.03](L3.md#l3-03) [L3.04](L3.md#l3-04) [L3.05](L3.md#l3-05) [L3.06](L3.md#l3-06) [T1.02](L3-analysis.md#t1-02) [T1.07](L3-analysis.md#t1-07) [X3.01](L3-types.md#x3-01) [X3.20](L3-types.md#x3-20) |
| `lead.members` | 原成员（引用集） | [L3.02](L3.md#l3-02) | [L3.03](L3.md#l3-03) [L3.06](L3.md#l3-06) [X3.01](L3-types.md#x3-01) [X3.20](L3-types.md#x3-20) |
| `lead.record` | 候选（N18 引用） | [L3.02](L3.md#l3-02) | [L3.06](L3.md#l3-06) [X3.19](L3-types.md#x3-19) |
| `lead.context` | 冻结信息（N17 引用） | [L3.03](L3.md#l3-03) | [L3.04](L3.md#l3-04) [L3.05](L3.md#l3-05) [T1.01](L3-analysis.md#t1-01) [T1.02](L3-analysis.md#t1-02) [T1.03](L3-analysis.md#t1-03) [X3.01](L3-types.md#x3-01) [X3.20](L3-types.md#x3-20) |
| `lead.gaps` | 信息缺口（时空与原因） | [L3.03](L3.md#l3-03) | [T1.03](L3-analysis.md#t1-03) [X3.02](L3-types.md#x3-02) |
| `lead.signal` | 触发根（22 或 23 引用组） | [L3.04](L3.md#l3-04) | [L3.06](L3.md#l3-06) [T1.01](L3-analysis.md#t1-01) [X3.20](L3-types.md#x3-20) |
| `lead.horizon` | 反应边界（时窗及截止界） | [L3.04](L3.md#l3-04) | [L3.06](L3.md#l3-06) [T1.05](L3-analysis.md#t1-05) [X3.20](L3-types.md#x3-20) |
| `lead.opportunity` | 待核机会（32 引用） | [L3.04](L3.md#l3-04) | [L3.05](L3.md#l3-05) [T1.07](L3-analysis.md#t1-07) [X3.20](L3-types.md#x3-20) |
| `lead.options` | 备选草案（33 引用组） | [L3.05](L3.md#l3-05) | [T1.05](L3-analysis.md#t1-05) [T1.06](L3-analysis.md#t1-06) |
| `lead.limits` | 枚举缺口（规则域与阻塞原因） | [L3.05](L3.md#l3-05) | [T1.06](L3-analysis.md#t1-06) [X3.02](L3-types.md#x3-02) |
| `lead.pairs` | 可能等价（候选对及差异） | [L3.06](L3.md#l3-06) | [X3.20](L3-types.md#x3-20) |
| `lead.split` | 不可并项（角色、问题与锚点） | [L3.06](L3.md#l3-06) | [X3.20](L3-types.md#x3-20) |
| `decision.triggers` | 合格触发（引用集） | [T1.01](L3-analysis.md#t1-01) | [X3.20](L3-types.md#x3-20) |
| `decision.aware_ms` | 可知起点（毫秒界） | [T1.01](L3-analysis.md#t1-01) | [T1.05](L3-analysis.md#t1-05) [T1.06](L3-analysis.md#t1-06) [X3.17](L3-types.md#x3-17) |
| `decision.goals` | 候选目标（34 引用组） | [T1.02](L3-analysis.md#t1-02) | [T1.08](L3-analysis.md#t1-08) [T1.13](L3-analysis.md#t1-13) [L4.04](L4.md#l4-04) |
| `decision.discriminators` | 判别项（查询条件组） | [T1.02](L3-analysis.md#t1-02) | [T1.13](L3-analysis.md#t1-13) |
| `decision.info` | 冻结信息（引用集） | [T1.03](L3-analysis.md#t1-03) | [T1.02](L3-analysis.md#t1-02) [T1.04](L3-analysis.md#t1-04) [T1.05](L3-analysis.md#t1-05) [T1.06](L3-analysis.md#t1-06) [T1.08](L3-analysis.md#t1-08) [T1.10](L3-analysis.md#t1-10) [T1.13](L3-analysis.md#t1-13) [X3.13](L3-types.md#x3-13) [L6.03](L6.md#l6-03) |
| `decision.uncertain` | 未知项（属性与原因） | [T1.03](L3-analysis.md#t1-03) | [T1.06](L3-analysis.md#t1-06) |
| `decision.free` | 可支配量（分类向量） | [T1.04](L3-analysis.md#t1-04) | [T1.06](L3-analysis.md#t1-06) |
| `decision.locks` | 独占及共享（对象和区间） | [T1.04](L3-analysis.md#t1-04) | [T1.06](L3-analysis.md#t1-06) [T1.10](L3-analysis.md#t1-10) [L4.03](L4.md#l4-03) |
| `decision.conflicts` | 争用（主体与缺口量） | [T1.04](L3-analysis.md#t1-04) | [T1.06](L3-analysis.md#t1-06) |
| `decision.deadline` | 失效时刻（毫秒界） | [T1.05](L3-analysis.md#t1-05) | [T1.06](L3-analysis.md#t1-06) [X3.09](L3-types.md#x3-09) [X3.12](L3-types.md#x3-12) [X3.14](L3-types.md#x3-14) |
| `decision.duration` | 完成耗时（毫秒界） | [T1.05](L3-analysis.md#t1-05) | [T1.06](L3-analysis.md#t1-06) [X3.07](L3-types.md#x3-07) |
| `decision.latest` | 最晚发起（毫秒界） | [T1.05](L3-analysis.md#t1-05) | [T1.06](L3-analysis.md#t1-06) |
| `decision.slack_ms` | 时间余量（毫秒闭界） | [T1.06](L3-analysis.md#t1-06) | [X3.17](L3-types.md#x3-17) |
| `decision.windows` | 确实可选（区间及端点） | [T1.06](L3-analysis.md#t1-06) | [T1.08](L3-analysis.md#t1-08) [L4.01](L4.md#l4-01) |
| `decision.options` | 选项裁决（33 引用、状态与理由） | [T1.06](L3-analysis.md#t1-06) | [T1.07](L3-analysis.md#t1-07) [T1.08](L3-analysis.md#t1-08) [T1.09](L3-analysis.md#t1-09) [T1.10](L3-analysis.md#t1-10) [T1.14](L3-analysis.md#t1-14) [X3.18](L3-types.md#x3-18) [X3.20](L3-types.md#x3-20) [L6.03](L6.md#l6-03) |
| `decision.ready_ms` | 最早可行动（毫秒界） | [T1.06](L3-analysis.md#t1-06) | [X3.17](L3-types.md#x3-17) |
| `decision.chosen` | 已选（33 子集） | [T1.07](L3-analysis.md#t1-07) | [T1.11](L3-analysis.md#t1-11) [X3.20](L3-types.md#x3-20) |
| `decision.commitment` | 实际承诺（任务根、投入与时段） | [T1.07](L3-analysis.md#t1-07) | [T1.02](L3-analysis.md#t1-02) [T1.09](L3-analysis.md#t1-09) [T1.11](L3-analysis.md#t1-11) [X3.20](L3-types.md#x3-20) [L4.01](L4.md#l4-01) [L5.01](L5.md#l5-01) |
| `decision.response` | 响应（分类与证据） | [T1.07](L3-analysis.md#t1-07) | [T1.14](L3-analysis.md#t1-14) [X3.20](L3-types.md#x3-20) |
| `decision.forecast` | 条件预期（34 引用） | [T1.08](L3-analysis.md#t1-08) | [T1.13](L3-analysis.md#t1-13) |
| `decision.test` | 预定判据（目标量、窗口与阈值） | [T1.08](L3-analysis.md#t1-08) | [T1.11](L3-analysis.md#t1-11) [T1.12](L3-analysis.md#t1-12) [T1.14](L3-analysis.md#t1-14) [X3.08](L3-types.md#x3-08) [X3.16](L3-types.md#x3-16) [L7.05](L7.md#l7-05) |
| `decision.paid` | 实付（分类资源量） | [T1.09](L3-analysis.md#t1-09) | [L4.03](L4.md#l4-03) [L5.03](L5.md#l5-03) [L6.02](L6.md#l6-02) |
| `decision.occupied` | 占用（人或设施毫秒） | [T1.09](L3-analysis.md#t1-09) | [L4.03](L4.md#l4-03) |
| `decision.increment` | 增量（同单位向量或界） | [T1.09](L3-analysis.md#t1-09) | [X3.04](L3-types.md#x3-04) [X3.18](L3-types.md#x3-18) [L6.04](L6.md#l6-04) |
| `decision.exposure` | 暴露（区间集） | [T1.10](L3-analysis.md#t1-10) | [T1.13](L3-analysis.md#t1-13) |
| `decision.irreversible` | 不可逆点（时刻界与条件） | [T1.10](L3-analysis.md#t1-10) | [T1.13](L3-analysis.md#t1-13) |
| `decision.loss_bound` | 潜在损失（分项界） | [T1.10](L3-analysis.md#t1-10) | [T1.13](L3-analysis.md#t1-13) |
| `decision.execution` | 执行阶段（尝试及终态） | [T1.11](L3-analysis.md#t1-11) | [T1.12](L3-analysis.md#t1-12) [T1.13](L3-analysis.md#t1-13) [L4.02](L4.md#l4-02) |
| `decision.deviation` | 偏差（毫秒界与差异项） | [T1.11](L3-analysis.md#t1-11) | [T1.13](L3-analysis.md#t1-13) |
| `decision.attainment` | 目标达成（逐条件枚举） | [T1.11](L3-analysis.md#t1-11) | [T1.12](L3-analysis.md#t1-12) [X3.21](L3-types.md#x3-21) |
| `decision.effect` | 观测变化（带单位的分项差） | [T1.12](L3-analysis.md#t1-12) | [T1.13](L3-analysis.md#t1-13) [T1.14](L3-analysis.md#t1-14) [X3.21](L3-types.md#x3-21) [L5.04](L5.md#l5-04) |
| `decision.response_other` | 对手反应（引用组） | [T1.12](L3-analysis.md#t1-12) | [L4.04](L4.md#l4-04) [L5.02](L5.md#l5-02) [L5.04](L5.md#l5-04) [L7.02](L7.md#l7-02) |
| `decision.interference` | 干扰与缺口（证据组） | [T1.12](L3-analysis.md#t1-12) | [T1.13](L3-analysis.md#t1-13) [X3.21](L3-types.md#x3-21) [L4.04](L4.md#l4-04) |
| `decision.challenge` | 竞争解释（34 引用组） | [T1.13](L3-analysis.md#t1-13) | [T1.14](L3-analysis.md#t1-14) [X3.21](L3-types.md#x3-21) |
| `decision.need` | 最小补证（对象、字段与窗口） | [T1.13](L3-analysis.md#t1-13) | [T1.14](L3-analysis.md#t1-14) [X3.19](L3-types.md#x3-19) [X3.22](L3-types.md#x3-22) |
| `decision.recheck` | 重评条件（谓词与66引用） | [T1.14](L3-analysis.md#t1-14) | [X3.21](L3-types.md#x3-21) |
| `decision.impact` | 重查范围（对象及问题集） | [T1.14](L3-analysis.md#t1-14) | [X3.22](L3-types.md#x3-22) |
| `point.families` | 候选族（类型引用及依据） | [X3.01](L3-types.md#x3-01) | [X3.02](L3-types.md#x3-02) [X3.19](L3-types.md#x3-19) |
| `point.contra` | 排除或待核（条件组） | [X3.01](L3-types.md#x3-01) | [X3.02](L3-types.md#x3-02) [X3.19](L3-types.md#x3-19) |
| `point.plan` | 分析路径（N21 引用） | [X3.02](L3-types.md#x3-02) | [X3.03](L3-types.md#x3-03) [X3.05](L3-types.md#x3-05) [X3.07](L3-types.md#x3-07) [X3.09](L3-types.md#x3-09) [X3.11](L3-types.md#x3-11) [X3.13](L3-types.md#x3-13) [X3.15](L3-types.md#x3-15) [X3.17](L3-types.md#x3-17) [X3.19](L3-types.md#x3-19) [X3.20](L3-types.md#x3-20) |
| `point.unbound` | 缺失能力（问题与原因） | [X3.02](L3-types.md#x3-02) | [X3.19](L3-types.md#x3-19) |
| `labor.shift` | 转岗（人员、前后岗位及时刻） | [X3.03](L3-types.md#x3-03) | [X3.04](L3-types.md#x3-04) |
| `labor.delta` | 转岗变化（交付差与人毫秒） | [X3.04](L3-types.md#x3-04) | [X3.21](L3-types.md#x3-21) |
| `base.open` | 据点里程碑（阶段与毫秒界） | [X3.05](L3-types.md#x3-05) | [X3.06](L3-types.md#x3-06) |
| `base.reach` | 服务点变化（点集差与覆盖） | [X3.06](L3-types.md#x3-06) | [X3.21](L3-types.md#x3-21) |
| `site.exposed` | 施工暴露（区间集及毫秒） | [X3.07](L3-types.md#x3-07) | [X3.08](L3-types.md#x3-08) [L4.02](L4.md#l4-02) |
| `site.denial` | 封锁证据（时段、受阻对象与限制） | [X3.08](L3-types.md#x3-08) | [X3.21](L3-types.md#x3-21) |
| `force.arrival` | 到场与参战（代次集及时刻界） | [X3.09](L3-types.md#x3-09) | [X3.10](L3-types.md#x3-10) [L4.02](L4.md#l4-02) |
| `force.exit` | 撤离（路线、窗口与实测状态） | [X3.10](L3-types.md#x3-10) | [X3.21](L3-types.md#x3-21) |
| `capacity.parallel` | 新设施配合（交集毫秒与覆盖） | [X3.11](L3-types.md#x3-11) | [X3.12](L3-types.md#x3-12) |
| `capacity.delivery` | 兑现（产物、时限与阻塞项） | [X3.12](L3-types.md#x3-12) | [X3.21](L3-types.md#x3-21) |
| `scout.new` | 情报变化（对象集与时刻） | [X3.13](L3-types.md#x3-13) | [X3.14](L3-types.md#x3-14) |
| `scout.delivered` | 有效传达（接收方、内容与时窗） | [X3.14](L3-types.md#x3-14) | [X3.21](L3-types.md#x3-21) |
| `unlock.delta` | 解锁（科技、有效时刻与动作差集） | [X3.15](L3-types.md#x3-15) | [X3.16](L3-types.md#x3-16) |
| `unlock.use` | 转化（行动引用与分项投入） | [X3.16](L3-types.md#x3-16) | [X3.21](L3-types.md#x3-21) |
| `assist.link` | 支援链（成员、延迟与达标状态） | [X3.17](L3-types.md#x3-17) | [X3.18](L3-types.md#x3-18) [L4.02](L4.md#l4-02) |
| `assist.trade` | 取舍（同单位净量、恢复界与对照） | [X3.18](L3-types.md#x3-18) | [X3.21](L3-types.md#x3-21) [L4.02](L4.md#l4-02) |
| `point.novel` | 待研究线索（机制、反例与补证） | [X3.19](L3-types.md#x3-19) | [X3.21](L3-types.md#x3-21) |
| `point.ids` | 独立选择（36 引用组） | [X3.20](L3-types.md#x3-20) | [X3.21](L3-types.md#x3-21) [X3.22](L3-types.md#x3-22) [L4.01](L4.md#l4-01) [L5.01](L5.md#l5-01) [L6.02](L6.md#l6-02) [L6.05](L6.md#l6-05) |
| `point.disposition` | 候选去向（N18 与裁决依据） | [X3.20](L3-types.md#x3-20) | [X3.22](L3-types.md#x3-22) [L4.01](L4.md#l4-01) |
| `point.claims` | 分项判断（34 引用组） | [X3.21](L3-types.md#x3-21) | [X3.22](L3-types.md#x3-22) [L4.04](L4.md#l4-04) [L5.04](L5.md#l5-04) [L6.03](L6.md#l6-03) [L7.03](L7.md#l7-03) |
| `point.gaps` | 未决（命题及失效条件） | [X3.21](L3-types.md#x3-21) | [X3.22](L3-types.md#x3-22) |
| `point.priority` | 双排序（等级、同位组与理由） | [X3.22](L3-types.md#x3-22) | — |
| `point.backlog` | 待办（范围与触发条件） | [X3.22](L3-types.md#x3-22) | — |

<a id="layer-l4"></a>
## L4

| 输出 | 含义和值型 | 生产问题 | 直接使用 |
| --- | --- | --- | --- |
| `combo.members` | 独立成员（36 引用集） | [L4.01](L4.md#l4-01) | [L4.02](L4.md#l4-02) [L4.03](L4.md#l4-03) [L4.05](L4.md#l4-05) [L5.01](L5.md#l5-01) |
| `combo.span` | 核查范围（区间集） | [L4.01](L4.md#l4-01) | [L4.02](L4.md#l4-02) [L4.05](L4.md#l4-05) |
| `combo.edges` | 作用关系（有向边及条件） | [L4.02](L4.md#l4-02) | [L4.04](L4.md#l4-04) [L4.05](L4.md#l4-05) |
| `combo.breaks` | 断链（原因与证据） | [L4.02](L4.md#l4-02) | [L4.04](L4.md#l4-04) [L4.05](L4.md#l4-05) [L5.04](L5.md#l5-04) |
| `combo.shared` | 共享投入（分类量与58引用） | [L4.03](L4.md#l4-03) | [L4.05](L4.md#l4-05) [L5.03](L5.md#l5-03) |
| `combo.conflict` | 冲突（时间与超额向量） | [L4.03](L4.md#l4-03) | [L4.04](L4.md#l4-04) [L4.05](L4.md#l4-05) |
| `combo.goals` | 共同目标（34 引用组） | [L4.04](L4.md#l4-04) | [L4.05](L4.md#l4-05) [L5.04](L5.md#l5-04) [L6.03](L6.md#l6-03) |
| `combo.against` | 反证（65 引用集） | [L4.04](L4.md#l4-04) | [L4.05](L4.md#l4-05) |
| `combo.ids` | 组合（37 引用组） | [L4.05](L4.md#l4-05) | [L5.01](L5.md#l5-01) [L6.02](L6.md#l6-02) [L6.05](L6.md#l6-05) |
| `combo.relation` | 分项关系（枚举与依据） | [L4.05](L4.md#l4-05) | [L5.01](L5.md#l5-01) |

<a id="layer-l5"></a>
## L5

| 输出 | 含义和值型 | 生产问题 | 直接使用 |
| --- | --- | --- | --- |
| `wave.members` | 逐波成员（36/37 引用组） | [L5.01](L5.md#l5-01) | [L5.03](L5.md#l5-03) [L5.05](L5.md#l5-05) |
| `wave.anchors` | 波界（时刻界及活动段） | [L5.01](L5.md#l5-01) | [L5.02](L5.md#l5-02) [L5.03](L5.md#l5-03) [L5.04](L5.md#l5-04) [L5.05](L5.md#l5-05) |
| `wave.interval` | 波间隔（有符号毫秒界） | [L5.02](L5.md#l5-02) | [L5.04](L5.md#l5-04) |
| `wave.recovery` | 恢复（起点、持续区间与缺口） | [L5.02](L5.md#l5-02) | [L5.04](L5.md#l5-04) [L5.05](L5.md#l5-05) |
| `wave.outlay` | 全链投入（分类量及58引用） | [L5.03](L5.md#l5-03) | [L5.05](L5.md#l5-05) [L6.02](L6.md#l6-02) |
| `wave.people` | 参与（代次并集与分段） | [L5.03](L5.md#l5-03) | [L6.02](L6.md#l6-02) |
| `wave.net` | 可归属净量（带单位向量） | [L5.03](L5.md#l5-03) | [L5.05](L5.md#l5-05) |
| `wave.continuity` | 目标连续性（34 引用组） | [L5.04](L5.md#l5-04) | [L5.05](L5.md#l5-05) [L6.03](L6.md#l6-03) |
| `wave.adjust` | 调整（前后行动与反馈） | [L5.04](L5.md#l5-04) | [L5.05](L5.md#l5-05) |
| `wave.ids` | 过程（38 引用组） | [L5.05](L5.md#l5-05) | [L6.02](L6.md#l6-02) [L6.05](L6.md#l6-05) |
| `wave.exit` | 退出（条件与时刻界） | [L5.05](L5.md#l5-05) | [L6.04](L6.md#l6-04) [L7.03](L7.md#l7-03) |
| `wave.unlinked` | 未串联（引用和原因） | [L5.05](L5.md#l5-05) | [L6.02](L6.md#l6-02) |

<a id="layer-l6"></a>
## L6

| 输出 | 含义和值型 | 生产问题 | 直接使用 |
| --- | --- | --- | --- |
| `stage.axis` | 阶段索引（27 引用与时窗） | [L6.01](L6.md#l6-01) | [L6.02](L6.md#l6-02) [L6.03](L6.md#l6-03) [L6.04](L6.md#l6-04) [L6.05](L6.md#l6-05) [L7.01](L7.md#l7-01) |
| `stage.gaps` | 未覆盖（时段与原因） | [L6.01](L6.md#l6-01) | [L6.03](L6.md#l6-03) [L6.05](L6.md#l6-05) [L7.01](L7.md#l7-01) |
| `stage.commitment` | 分段投入（按线及单位的向量） | [L6.02](L6.md#l6-02) | [L6.03](L6.md#l6-03) [L6.04](L6.md#l6-04) [L7.02](L7.md#l7-02) [L7.03](L7.md#l7-03) |
| `stage.unexplained` | 未解释变化（事实引用与原因） | [L6.02](L6.md#l6-02) | [L6.03](L6.md#l6-03) [L6.05](L6.md#l6-05) [L7.03](L7.md#l7-03) |
| `stage.objectives` | 目标序列（34 引用组） | [L6.03](L6.md#l6-03) | [L6.04](L6.md#l6-04) [L6.05](L6.md#l6-05) [L7.01](L7.md#l7-01) [L7.03](L7.md#l7-03) |
| `stage.alternatives` | 可行替代（33 引用集） | [L6.03](L6.md#l6-03) | [L6.04](L6.md#l6-04) [L6.05](L6.md#l6-05) [L7.03](L7.md#l7-03) |
| `stage.pivots` | 转折（22/25/27 引用和界） | [L6.04](L6.md#l6-04) | [L6.05](L6.md#l6-05) [L7.01](L7.md#l7-01) |
| `stage.pressure` | 竞争解释（34 引用组及反证） | [L6.04](L6.md#l6-04) | [L6.05](L6.md#l6-05) [L7.02](L7.md#l7-02) [L7.03](L7.md#l7-03) |
| `stage.ids` | 阶段路线（39 引用组） | [L6.05](L6.md#l6-05) | [L7.01](L7.md#l7-01) [L7.04](L7.md#l7-04) |
| `stage.audit` | 阶段去向（集合与覆盖） | [L6.05](L6.md#l6-05) | [L7.01](L7.md#l7-01) |

<a id="layer-l7"></a>
## L7

| 输出 | 含义和值型 | 生产问题 | 直接使用 |
| --- | --- | --- | --- |
| `route.paths` | 路线候选（阶段序列与条件） | [L7.01](L7.md#l7-01) | [L7.02](L7.md#l7-02) [L7.03](L7.md#l7-03) [L7.04](L7.md#l7-04) |
| `route.gaps` | 断裂（时段与证据需求） | [L7.01](L7.md#l7-01) | [L7.03](L7.md#l7-03) [L7.04](L7.md#l7-04) |
| `route.opposition` | 对手行动（39 引用及抵消边） | [L7.02](L7.md#l7-02) | [L7.03](L7.md#l7-03) [L7.04](L7.md#l7-04) |
| `route.limits` | 不可比较（界与原因） | [L7.02](L7.md#l7-02) | [L7.03](L7.md#l7-03) |
| `route.claims` | 全局判断（34 引用组） | [L7.03](L7.md#l7-03) | [L7.04](L7.md#l7-04) [L7.05](L7.md#l7-05) |
| `route.challenge` | 反向假设（条件及证据） | [L7.03](L7.md#l7-03) | [L7.04](L7.md#l7-04) |
| `route.ids` | 全局路线（40 引用组） | [L7.04](L7.md#l7-04) | [L7.05](L7.md#l7-05) |
| `route.lock` | 揭晓前冻结（范围、版本与摘要） | [L7.04](L7.md#l7-04) | [L7.05](L7.md#l7-05) |
| `route.check` | 赛后对照（34 与 28 引用） | [L7.05](L7.md#l7-05) | — |
| `route.unsettled` | 未能对照项（字段与原因） | [L7.05](L7.md#l7-05) | — |

<a id="inputs"></a>
## 直接引用的比赛特征

共 160 个 r7 输入键。这里仅计算在输入列点名的键，未展开其间接原始依赖。跨层引用沿用原修订及单位。

| 比赛特征 | 比赛生产问题 | 战术读取位置 |
| --- | --- | --- |
| `match.ruleset` | [M0.03](../match-analysis/M0.md#q03) | [L3.05](L3.md#l3-05) [L7.01](L7.md#l7-01) [L7.04](L7.md#l7-04) |
| `match.sides` | [M0.04](../match-analysis/M0.md#q04) | [L0.02](L0.md#l0-02) [T1.04](L3-analysis.md#t1-04) [X3.17](L3-types.md#x3-17) [L4.01](L4.md#l4-01) [L6.01](L6.md#l6-01) [L7.01](L7.md#l7-01) |
| `map.cell_gaps` | [M0.05](../match-analysis/M0.md#q05) | [X3.06](L3-types.md#x3-06) |
| `track.aligned` | [M0.06](../match-analysis/M0.md#q06) | [L0.04](L0.md#l0-04) [L3.03](L3.md#l3-03) |
| `track.coverage` | [M0.07](../match-analysis/M0.md#q07) | [L3.04](L3.md#l3-04) [T1.07](L3-analysis.md#t1-07) |
| `track.gaps` | [M0.07](../match-analysis/M0.md#q07) | [L0.05](L0.md#l0-05) [L5.02](L5.md#l5-02) |
| `match.view` | [M0.08](../match-analysis/M0.md#q08) | [L0.03](L0.md#l0-03) |
| `track.observed_bounds` | [M0.09](../match-analysis/M0.md#q09) | [L6.01](L6.md#l6-01) |
| `event.locator` | [M1.01](../match-analysis/M1.md#q01) | [L0.01](L0.md#l0-01) |
| `event.time_error` | [M1.01](../match-analysis/M1.md#q01) | [L0.03](L0.md#l0-03) [L3.03](L3.md#l3-03) |
| `event.time_ms` | [M1.01](../match-analysis/M1.md#q01) | [L0.03](L0.md#l0-03) [X3.15](L3-types.md#x3-15) |
| `event.kind` | [M1.02](../match-analysis/M1.md#q02) | [L0.01](L0.md#l0-01) |
| `event.raw` | [M1.02](../match-analysis/M1.md#q02) | [L0.01](L0.md#l0-01) |
| `event.stage` | [M1.02](../match-analysis/M1.md#q02) | [L0.04](L0.md#l0-04) [X3.15](L3-types.md#x3-15) |
| `event.actors` | [M1.03](../match-analysis/M1.md#q03) | [L0.02](L0.md#l0-02) |
| `event.targets` | [M1.03](../match-analysis/M1.md#q03) | [L0.02](L0.md#l0-02) |
| `event.unresolved` | [M1.03](../match-analysis/M1.md#q03) | [L0.02](L0.md#l0-02) |
| `event.position` | [M1.04](../match-analysis/M1.md#q04) | [L0.02](L0.md#l0-02) |
| `event.order` | [M1.05](../match-analysis/M1.md#q05) | [L0.04](L0.md#l0-04) |
| `event.order_basis` | [M1.05](../match-analysis/M1.md#q05) | [L0.04](L0.md#l0-04) |
| `event.aliases` | [M1.07](../match-analysis/M1.md#q07) | [L0.01](L0.md#l0-01) |
| `event.occurrence` | [M1.07](../match-analysis/M1.md#q07) | [L0.01](L0.md#l0-01) [L0.05](L0.md#l0-05) [L3.04](L3.md#l3-04) [L3.06](L3.md#l3-06) [T1.01](L3-analysis.md#t1-01) |
| `event.account` | [M1.09](../match-analysis/M1.md#q09) | [L0.01](L0.md#l0-01) [L0.05](L0.md#l0-05) |
| `event.unknown` | [M1.09](../match-analysis/M1.md#q09) | [L0.01](L0.md#l0-01) |
| `obs.point` | [M2.01](../match-analysis/M2.md#q01) | [L0.03](L0.md#l0-03) [L3.03](L3.md#l3-03) [L3.04](L3.md#l3-04) [T1.01](L3-analysis.md#t1-01) |
| `obj.generation` | [M2.02](../match-analysis/M2.md#q02) | [L0.02](L0.md#l0-02) [L1.04](L1.md#l1-04) [X3.09](L3-types.md#x3-09) [X3.11](L3-types.md#x3-11) |
| `obj.life` | [M2.02](../match-analysis/M2.md#q02) | [L1.03](L1.md#l1-03) |
| `obj.owner` | [M2.02](../match-analysis/M2.md#q02) | [L0.02](L0.md#l0-02) [L1.01](L1.md#l1-01) [L1.03](L1.md#l1-03) [L1.04](L1.md#l1-04) [T1.04](L3-analysis.md#t1-04) [X3.03](L3-types.md#x3-03) |
| `obs.valid` | [M2.03](../match-analysis/M2.md#q03) | [L0.03](L0.md#l0-03) [L1.03](L1.md#l1-03) [L3.03](L3.md#l3-03) [L3.04](L3.md#l3-04) [T1.03](L3-analysis.md#t1-03) [T1.06](L3-analysis.md#t1-06) [T1.12](L3-analysis.md#t1-12) [X3.07](L3-types.md#x3-07) [L5.02](L5.md#l5-02) |
| `state.research` | [M2.06](../match-analysis/M2.md#q06) | [L3.05](L3.md#l3-05) [T1.06](L3-analysis.md#t1-06) [X3.15](L3-types.md#x3-15) |
| `obj.condition` | [M2.07](../match-analysis/M2.md#q07) | [L3.05](L3.md#l3-05) [T1.04](L3-analysis.md#t1-04) [X3.05](L3-types.md#x3-05) [X3.09](L3-types.md#x3-09) |
| `obj.kind` | [M2.07](../match-analysis/M2.md#q07) | [L3.05](L3.md#l3-05) [X3.05](L3-types.md#x3-05) |
| `obj.xy` | [M2.08](../match-analysis/M2.md#q08) | [X3.05](L3-types.md#x3-05) [X3.07](L3-types.md#x3-07) [X3.09](L3-types.md#x3-09) [X3.10](L3-types.md#x3-10) |
| `job.queue` | [M2.09](../match-analysis/M2.md#q09) | [T1.04](L3-analysis.md#t1-04) [T1.05](L3-analysis.md#t1-05) |
| `job.slot` | [M2.09](../match-analysis/M2.md#q09) | [L1.03](L1.md#l1-03) |
| `job.breaks` | [M2.10](../match-analysis/M2.md#q10) | [L1.04](L1.md#l1-04) |
| `state.ledger` | [M2.11](../match-analysis/M2.md#q11) | [L1.03](L1.md#l1-03) [T1.04](L3-analysis.md#t1-04) [T1.09](L3-analysis.md#t1-09) [L4.03](L4.md#l4-03) |
| `vision.cells` | [M2.12](../match-analysis/M2.md#q12) | [L0.03](L0.md#l0-03) [X3.13](L3-types.md#x3-13) |
| `vision.objects` | [M2.12](../match-analysis/M2.md#q12) | [L0.03](L0.md#l0-03) [L3.03](L3.md#l3-03) [X3.13](L3-types.md#x3-13) |
| `vision.receipts` | [M2.12](../match-analysis/M2.md#q12) | [L0.03](L0.md#l0-03) [L3.03](L3.md#l3-03) [T1.03](L3-analysis.md#t1-03) [X3.14](L3-types.md#x3-14) [X3.17](L3-types.md#x3-17) |
| `vision.seen` | [M2.12](../match-analysis/M2.md#q12) | [X3.13](L3-types.md#x3-13) |
| `vision.lost` | [M2.14](../match-analysis/M2.md#q14) | [L0.03](L0.md#l0-03) [T1.03](L3-analysis.md#t1-03) |
| `vision.memory_last` | [M2.14](../match-analysis/M2.md#q14) | [L3.03](L3.md#l3-03) [T1.03](L3-analysis.md#t1-03) [X3.13](L3-types.md#x3-13) |
| `stock.at` | [M3.02](../match-analysis/M3.md#q02) | [T1.04](L3-analysis.md#t1-04) |
| `effort.worker_ms` | [M3.04](../match-analysis/M3.md#q04) | [T1.09](L3-analysis.md#t1-09) [X3.04](L3-types.md#x3-04) |
| `pop.free` | [M3.05](../match-analysis/M3.md#q05) | [T1.04](L3-analysis.md#t1-04) |
| `prod.utilization` | [M3.06](../match-analysis/M3.md#q06) | [X3.11](L3-types.md#x3-11) [L6.02](L6.md#l6-02) |
| `prod.completed` | [M3.07](../match-analysis/M3.md#q07) | [T1.12](L3-analysis.md#t1-12) [X3.12](L3-types.md#x3-12) [X3.16](L3-types.md#x3-16) |
| `tech.count` | [M3.09](../match-analysis/M3.md#q09) | [L6.02](L6.md#l6-02) |
| `tech.effect_ms` | [M3.09](../match-analysis/M3.md#q09) | [X3.15](L3-types.md#x3-15) |
| `tech.elapsed_ms` | [M3.09](../match-analysis/M3.md#q09) | [X3.15](L3-types.md#x3-15) |
| `tech.wait_ms` | [M3.09](../match-analysis/M3.md#q09) | [X3.15](L3-types.md#x3-15) |
| `army.ready` | [M3.10](../match-analysis/M3.md#q10) | [X3.09](L3-types.md#x3-09) [L6.02](L6.md#l6-02) |
| `army.states` | [M3.10](../match-analysis/M3.md#q10) | [X3.16](L3-types.md#x3-16) |
| `fight.engaged` | [M3.11](../match-analysis/M3.md#q11) | [X3.09](L3-types.md#x3-09) |
| `fight.losses` | [M3.11](../match-analysis/M3.md#q11) | [T1.12](L3-analysis.md#t1-12) [X3.10](L3-types.md#x3-10) [L5.03](L5.md#l5-03) |
| `space.reachable` | [M3.13](../match-analysis/M3.md#q13) | [T1.05](L3-analysis.md#t1-05) [T1.06](L3-analysis.md#t1-06) [T1.10](L3-analysis.md#t1-10) [X3.06](L3-types.md#x3-06) [X3.10](L3-types.md#x3-10) |
| `space.travel_bound` | [M3.13](../match-analysis/M3.md#q13) | [T1.05](L3-analysis.md#t1-05) [T1.10](L3-analysis.md#t1-10) [X3.06](L3-types.md#x3-06) [X3.10](L3-types.md#x3-10) [X3.12](L3-types.md#x3-12) |
| `resource.options` | [M3.14](../match-analysis/M3.md#q14) | [T1.12](L3-analysis.md#t1-12) [X3.06](L3-types.md#x3-06) [X3.08](L3-types.md#x3-08) |
| `resource.remaining` | [M3.14](../match-analysis/M3.md#q14) | [X3.06](L3-types.md#x3-06) |
| `resource.stops` | [M3.14](../match-analysis/M3.md#q14) | [T1.12](L3-analysis.md#t1-12) [X3.04](L3-types.md#x3-04) [X3.08](L3-types.md#x3-08) [L5.02](L5.md#l5-02) |
| `sight.age_ms` | [M3.15](../match-analysis/M3.md#q15) | [X3.13](L3-types.md#x3-13) |
| `sight.last_ms` | [M3.15](../match-analysis/M3.md#q15) | [X3.13](L3-types.md#x3-13) |
| `sight.visible` | [M3.15](../match-analysis/M3.md#q15) | [L6.02](L6.md#l6-02) |
| `team.arrivals` | [M3.20](../match-analysis/M3.md#q20) | [X3.17](L3-types.md#x3-17) |
| `team.lags` | [M3.20](../match-analysis/M3.md#q20) | [X3.17](L3-types.md#x3-17) |
| `balance.capacity` | [M3.21](../match-analysis/M3.md#q21) | [L7.02](L7.md#l7-02) |
| `balance.force` | [M3.21](../match-analysis/M3.md#q21) | [L7.02](L7.md#l7-02) |
| `balance.stock` | [M3.21](../match-analysis/M3.md#q21) | [L7.02](L7.md#l7-02) |
| `anomaly.changes` | [M3.22](../match-analysis/M3.md#q22) | [L3.01](L3.md#l3-01) [L6.02](L6.md#l6-02) |
| `opportunity.response` | [M3.23](../match-analysis/M3.md#q23) | [T1.07](L3-analysis.md#t1-07) |
| `opportunity.windows` | [M3.23](../match-analysis/M3.md#q23) | [L3.01](L3.md#l3-01) [L3.04](L3.md#l3-04) [T1.06](L3-analysis.md#t1-06) |
| `gather.change` | [M3.24](../match-analysis/M3.md#q24) | [T1.12](L3-analysis.md#t1-12) [X3.04](L3-types.md#x3-04) [L5.02](L5.md#l5-02) |
| `gather.moves` | [M3.24](../match-analysis/M3.md#q24) | [X3.03](L3-types.md#x3-03) |
| `gather.workers` | [M3.24](../match-analysis/M3.md#q24) | [X3.03](L3-types.md#x3-03) |
| `gather.yield` | [M3.24](../match-analysis/M3.md#q24) | [X3.04](L3-types.md#x3-04) |
| `prod.blocked_ms` | [M3.26](../match-analysis/M3.md#q26) | [X3.12](L3-types.md#x3-12) |
| `prod.work_ms` | [M3.26](../match-analysis/M3.md#q26) | [L5.02](L5.md#l5-02) |
| `prod.first_ms` | [M3.27](../match-analysis/M3.md#q27) | [X3.05](L3-types.md#x3-05) [X3.12](L3-types.md#x3-12) |
| `prod.first_seen` | [M3.27](../match-analysis/M3.md#q27) | [X3.05](L3-types.md#x3-05) |
| `prod.threshold_bound` | [M3.27](../match-analysis/M3.md#q27) | [X3.12](L3-types.md#x3-12) |
| `space.threat` | [M3.28](../match-analysis/M3.md#q28) | [T1.10](L3-analysis.md#t1-10) [X3.07](L3-types.md#x3-07) [X3.08](L3-types.md#x3-08) [X3.10](L3-types.md#x3-10) [L4.02](L4.md#l4-02) |
| `zone.control` | [M3.29](../match-analysis/M3.md#q29) | [X3.08](L3-types.md#x3-08) [L6.02](L6.md#l6-02) |
| `zone.unknown` | [M3.29](../match-analysis/M3.md#q29) | [X3.08](L3-types.md#x3-08) |
| `load.return_ms` | [M3.30](../match-analysis/M3.md#q30) | [L5.02](L5.md#l5-02) |
| `team.committed` | [M3.32](../match-analysis/M3.md#q32) | [L4.03](L4.md#l4-03) [L5.03](L5.md#l5-03) |
| `team.effects` | [M3.32](../match-analysis/M3.md#q32) | [T1.12](L3-analysis.md#t1-12) [X3.18](L3-types.md#x3-18) [L5.03](L5.md#l5-03) |
| `team.net` | [M3.32](../match-analysis/M3.md#q32) | [X3.18](L3-types.md#x3-18) |
| `team.recovery` | [M3.32](../match-analysis/M3.md#q32) | [X3.18](L3-types.md#x3-18) [L5.02](L5.md#l5-02) |
| `action.actor` | [M4.01](../match-analysis/M4.md#q01) | [L1.01](L1.md#l1-01) |
| `action.kind` | [M4.01](../match-analysis/M4.md#q01) | [L1.01](L1.md#l1-01) |
| `action.target` | [M4.01](../match-analysis/M4.md#q01) | [L1.01](L1.md#l1-01) |
| `action.ambiguous` | [M4.02](../match-analysis/M4.md#q02) | [L1.05](L1.md#l1-05) |
| `action.id` | [M4.02](../match-analysis/M4.md#q02) | [L1.01](L1.md#l1-01) |
| `action.links` | [M4.02](../match-analysis/M4.md#q02) | [L1.01](L1.md#l1-01) |
| `action.accept_ms` | [M4.03](../match-analysis/M4.md#q03) | [L1.02](L1.md#l1-02) |
| `action.order_ms` | [M4.03](../match-analysis/M4.md#q03) | [L1.02](L1.md#l1-02) [T1.07](L3-analysis.md#t1-07) |
| `action.start_bound` | [M4.03](../match-analysis/M4.md#q03) | [L1.02](L1.md#l1-02) [T1.11](L3-analysis.md#t1-11) |
| `action.start_ms` | [M4.03](../match-analysis/M4.md#q03) | [L1.02](L1.md#l1-02) [T1.07](L3-analysis.md#t1-07) |
| `action.end_ms` | [M4.04](../match-analysis/M4.md#q04) | [L1.02](L1.md#l1-02) |
| `action.outcome` | [M4.04](../match-analysis/M4.md#q04) | [L1.02](L1.md#l1-02) |
| `action.previous` | [M4.04](../match-analysis/M4.md#q04) | [L1.04](L1.md#l1-04) |
| `action.reason` | [M4.04](../match-analysis/M4.md#q04) | [L1.02](L1.md#l1-02) |
| `action.active` | [M4.05](../match-analysis/M4.md#q05) | [L1.03](L1.md#l1-03) |
| `action.pauses` | [M4.05](../match-analysis/M4.md#q05) | [L1.03](L1.md#l1-03) |
| `action.unseen` | [M4.05](../match-analysis/M4.md#q05) | [L1.03](L1.md#l1-03) |
| `action.delay_ms` | [M4.06](../match-analysis/M4.md#q06) | [T1.11](L3-analysis.md#t1-11) |
| `action.participants` | [M4.07](../match-analysis/M4.md#q07) | [L1.01](L1.md#l1-01) |
| `action.products` | [M4.07](../match-analysis/M4.md#q07) | [L1.02](L1.md#l1-02) [T1.07](L3-analysis.md#t1-07) [X3.12](L3-types.md#x3-12) [X3.16](L3-types.md#x3-16) |
| `action.root` | [M4.07](../match-analysis/M4.md#q07) | [L1.01](L1.md#l1-01) |
| `action.account` | [M4.08](../match-analysis/M4.md#q08) | [L1.05](L1.md#l1-05) |
| `action.pending` | [M4.08](../match-analysis/M4.md#q08) | [L1.05](L1.md#l1-05) |
| `action.switch` | [M4.09](../match-analysis/M4.md#q09) | [L1.04](L1.md#l1-04) |
| `action.switch_ms` | [M4.09](../match-analysis/M4.md#q09) | [L1.04](L1.md#l1-04) |
| `pattern.pool` | [M5.01](../match-analysis/M5.md#q01) | [L2.01](L2.md#l2-01) |
| `pattern.scope` | [M5.01](../match-analysis/M5.md#q01) | [L2.01](L2.md#l2-01) |
| `pattern.lag_ms` | [M5.02](../match-analysis/M5.md#q02) | [L2.02](L2.md#l2-02) |
| `pattern.order` | [M5.02](../match-analysis/M5.md#q02) | [L2.02](L2.md#l2-02) |
| `pattern.overlap_lower` | [M5.03](../match-analysis/M5.md#q03) | [L2.02](L2.md#l2-02) [X3.11](L3-types.md#x3-11) |
| `pattern.overlap_ms` | [M5.03](../match-analysis/M5.md#q03) | [L2.02](L2.md#l2-02) [X3.11](L3-types.md#x3-11) |
| `pattern.parallel` | [M5.03](../match-analysis/M5.md#q03) | [L2.02](L2.md#l2-02) [X3.11](L3-types.md#x3-11) |
| `pattern.coobserved` | [M5.04](../match-analysis/M5.md#q04) | [L2.02](L2.md#l2-02) [X3.11](L3-types.md#x3-11) |
| `pattern.repeat_count` | [M5.05](../match-analysis/M5.md#q05) | [L2.02](L2.md#l2-02) [L5.01](L5.md#l5-01) |
| `pattern.longest_ms` | [M5.06](../match-analysis/M5.md#q06) | [L2.02](L2.md#l2-02) |
| `pattern.idle_ms` | [M5.07](../match-analysis/M5.md#q07) | [L2.02](L2.md#l2-02) |
| `pattern.compact_delta` | [M5.08](../match-analysis/M5.md#q08) | [L2.02](L2.md#l2-02) |
| `pattern.spread_delta` | [M5.09](../match-analysis/M5.md#q09) | [L2.02](L2.md#l2-02) |
| `pattern.transfer` | [M5.10](../match-analysis/M5.md#q10) | [L2.02](L2.md#l2-02) |
| `pattern.skew_ms` | [M5.11](../match-analysis/M5.md#q11) | [L2.02](L2.md#l2-02) |
| `pattern.substitution` | [M5.12](../match-analysis/M5.md#q12) | [L2.02](L2.md#l2-02) |
| `pattern.gain` | [M5.13](../match-analysis/M5.md#q13) | [L2.02](L2.md#l2-02) |
| `pattern.decay` | [M5.14](../match-analysis/M5.md#q14) | [L2.02](L2.md#l2-02) |
| `pattern.conditional` | [M5.15](../match-analysis/M5.md#q15) | [L2.02](L2.md#l2-02) |
| `pattern.absent` | [M5.16](../match-analysis/M5.md#q16) | [L2.02](L2.md#l2-02) |
| `pattern.search` | [M5.16](../match-analysis/M5.md#q16) | [L2.02](L2.md#l2-02) |
| `pattern.hits` | [M5.17](../match-analysis/M5.md#q17) | [L2.01](L2.md#l2-01) |
| `pattern.residual` | [M5.17](../match-analysis/M5.md#q17) | [L2.01](L2.md#l2-01) |
| `pattern.unscanned` | [M5.17](../match-analysis/M5.md#q17) | [L2.01](L2.md#l2-01) |
| `phase.anchors` | [M6.01](../match-analysis/M6.md#q01) | [L6.01](L6.md#l6-01) |
| `phase.uncertain` | [M6.01](../match-analysis/M6.md#q01) | [L6.01](L6.md#l6-01) |
| `phase.gaps` | [M6.02](../match-analysis/M6.md#q02) | [L2.03](L2.md#l2-03) [L3.01](L3.md#l3-01) [L5.05](L5.md#l5-05) [L6.01](L6.md#l6-01) |
| `phase.spans` | [M6.02](../match-analysis/M6.md#q02) | [L2.03](L2.md#l2-03) [L3.01](L3.md#l3-01) [L6.01](L6.md#l6-01) |
| `phase.changes` | [M6.03](../match-analysis/M6.md#q03) | [L6.02](L6.md#l6-02) |
| `phase.measures` | [M6.03](../match-analysis/M6.md#q03) | [L6.02](L6.md#l6-02) |
| `phase.common` | [M6.04](../match-analysis/M6.md#q04) | [L6.01](L6.md#l6-01) [L7.02](L7.md#l7-02) |
| `phase.excluded` | [M6.04](../match-analysis/M6.md#q04) | [L6.01](L6.md#l6-01) |
| `phase.diff` | [M6.05](../match-analysis/M6.md#q05) | [L6.02](L6.md#l6-02) |
| `phase.candidates` | [M6.06](../match-analysis/M6.md#q06) | [L6.04](L6.md#l6-04) |
| `phase.change_bound` | [M6.06](../match-analysis/M6.md#q06) | [L6.04](L6.md#l6-04) |
| `phase.confirmed_ms` | [M6.06](../match-analysis/M6.md#q06) | [L6.04](L6.md#l6-04) |
| `phase.context` | [M6.07](../match-analysis/M6.md#q07) | [L6.04](L6.md#l6-04) |
| `phase.interference` | [M6.07](../match-analysis/M6.md#q07) | [T1.12](L3-analysis.md#t1-12) [L6.03](L6.md#l6-03) [L6.04](L6.md#l6-04) |
| `phase.line_lag` | [M6.07](../match-analysis/M6.md#q07) | [L6.04](L6.md#l6-04) [L7.02](L7.md#l7-02) |
| `outcome.game` | [M7.05](../match-analysis/M7.md#q05) | [L7.05](L7.md#l7-05) |
| `outcome.ruling` | [M7.06](../match-analysis/M7.md#q06) | [L7.05](L7.md#l7-05) |
| `outcome.conflicts` | [M7.07](../match-analysis/M7.md#q07) | [L7.05](L7.md#l7-05) |
| `outcome.ranks` | [M7.07](../match-analysis/M7.md#q07) | [L7.05](L7.md#l7-05) |
| `outcome.final` | [M7.08](../match-analysis/M7.md#q08) | [L7.05](L7.md#l7-05) |
| `outcome.reveal` | [M7.09](../match-analysis/M7.md#q09) | [L7.05](L7.md#l7-05) |
| `outcome.status` | [M7.09](../match-analysis/M7.md#q09) | [L7.05](L7.md#l7-05) |
