# L3-types · 子类型、条件分支与点的签出

[总图](README.md) · [立点](L3.md) · [十四问](L3-analysis.md) · [专属分支](L3-types.md) · [特征索引](features.md) · [贯穿案例](cases.md)

[D05](../pyramids/D05-templates.md) 的三种适用范围在这里具体落为公共问题、机制专属问题与实例追加问题。X3 是本版分支编号。X3.01–02 支持路由，03–18 为八个候选族各给两个可执行问题，19–22 处理未知回退与签出。它们是首版分析接口样例，完整冷启动模板库仍待后续设计。

| 问题与粒度 | 输入键或端口 | 方法、执行器与拒绝条件 | 输出键及值型 |
| --- | --- | --- | --- |
| <a id="x3-01"></a>**X3.01** 什么机制值得检验 · 候选 | `lead.question` `lead.members` `lead.context` `act.roles` `act.progress` `motif.relations` `motif.leads` `ctx.rules` `ctx.plan` `ctx.receipt` | E2 先按动作、作用对象和必要条件列所有适配族。E3 可建议并列解释或无名机制。每族附依据、反例和缺口，不以主观分值排除 | `point.families` 候选族（类型引用及依据）<br>`point.contra` 排除或待核（条件组） |
| <a id="x3-02"></a>**X3.02** 本次要跑哪些问题 · 候选和模板 | `point.families` `point.contra` `lead.gaps` `lead.limits` `ctx.scope` `ctx.plan` | E2 先登记十四槽，再展开本表适配分支。相同语义和作用域共享，冲突或成环仅拒绝相关分支，保留公共问题 | `point.plan` 分析路径（N21 引用）<br>`point.unbound` 缺失能力（问题与原因） |
| <a id="x3-03"></a>**X3.03** 经济调配 · 是否发生实质换工 | `point.plan` `act.transitions` `act.roles` `act.spans` `gather.moves` `gather.workers` `obj.owner` | E1 按同代工人关联转出和转入，分原岗、新岗与未返回。仅暂停或同类复工剔除 | `labor.shift` 转岗（人员、前后岗位及时刻） |
| <a id="x3-04"></a>**X3.04** 经济调配 · 新岗交付是否抵消空档 | `labor.shift` `gather.change` `gather.yield` `resource.stops` `effort.worker_ms` `decision.increment` | E1 按可归属批次及等长覆盖分列转岗前后交付与空档人时。无同类可比项只报向量 | `labor.delta` 转岗变化（交付差与人毫秒） |
| <a id="x3-05"></a>**X3.05** 扩张 · 新据点何时实际可用 | `point.plan` `act.chain` `act.progress` `act.terminal` `obj.kind` `obj.xy` `obj.condition` `prod.first_ms` `prod.first_seen` | E2 依地点和独立工程核落地、完工、可用和首次使用。初始附属件及单纯重建不自动算新增 | `base.open` 据点里程碑（阶段与毫秒界） |
| <a id="x3-06"></a>**X3.06** 扩张 · 新增服务范围多大 | `base.open` `space.travel_bound` `space.reachable` `resource.remaining` `resource.options` `map.cell_gaps` `ctx.rules` | E1 以相同移动类型和时限重算前后可服务点集，取新增和失去的点。原图不全只能列已证部分 | `base.reach` 服务点变化（点集差与覆盖） |
| <a id="x3-07"></a>**X3.07** 建筑控制 · 工地在哪些时间暴露 | `point.plan` `act.spans` `act.roles` `obj.xy` `space.threat` `decision.duration` `obs.valid` | E1 取实际施工和对方有效威胁的同时同区交，计算并长。仅有下令不算施工，施工前风险另按 T1.10 | `site.exposed` 施工暴露（区间集及毫秒） |
| <a id="x3-08"></a>**X3.08** 建筑控制 · 是否产生实际封锁 | `site.exposed` `act.terminal` `act.roles` `zone.control` `zone.unknown` `resource.stops` `resource.options` `decision.test` `space.threat` | E2 以作用位置和完工后的生效窗核对受阻、替代和恢复，分列威胁与实控。缺绕行证据不得断言封死 | `site.denial` 封锁证据（时段、受阻对象与限制） |
| <a id="x3-09"></a>**X3.09** 军事行动 · 有多少兵力真正到场 | `point.plan` `act.chain` `act.spans` `army.ready` `fight.engaged` `obj.xy` `obj.generation` `obj.condition` `decision.deadline` | E1 在目标区按代次求截止前到场、实际接战及未接战集。驻扎或仅收到命令不得算前线参战 | `force.arrival` 到场与参战（代次集及时刻界） |
| <a id="x3-10"></a>**X3.10** 军事行动 · 撤出是否有路 | `force.arrival` `obj.xy` `space.travel_bound` `space.reachable` `space.threat` `fight.losses` `act.transitions` `ctx.rules` | E2 逐退出锚重算撤回通路和受威胁时段，区分可撤、已撤、受阻。失去视野不当阵亡 | `force.exit` 撤离（路线、窗口与实测状态） |
| <a id="x3-11"></a>**X3.11** 设施与生产 · 是否真正增加并行产能 | `point.plan` `act.spans` `pattern.parallel` `pattern.overlap_ms` `pattern.overlap_lower` `pattern.coobserved` `prod.utilization` `obj.generation` | E1 对不同设施按目标产品和有效窗重裁工作段，对比原有设施组。仅一帧同现不证持续，未满覆盖只给下界 | `capacity.parallel` 新设施配合（交集毫秒与覆盖） |
| <a id="x3-12"></a>**X3.12** 设施与生产 · 能否转化为及时产出 | `capacity.parallel` `prod.completed` `prod.first_ms` `prod.threshold_bound` `prod.blocked_ms` `action.products` `decision.deadline` `space.travel_bound` | E2 核出产、可出发和到目标地的独立时限。进度首达不替代首产，产出不替代到场 | `capacity.delivery` 兑现（产物、时限与阻塞项） |
| <a id="x3-13"></a>**X3.13** 侦察 · 新获得了什么信息 | `point.plan` `decision.info` `vision.objects` `vision.cells` `vision.seen` `vision.memory_last` `sight.last_ms` `sight.age_ms` | E1 按同一观察者比较前后可见对象和记忆。首次、重获和仍可见分开，已探索不能代替当前视野 | `scout.new` 情报变化（对象集与时刻） |
| <a id="x3-14"></a>**X3.14** 侦察 · 是否传达到可用方 | `scout.new` `vision.receipts` `cue.channel` `cue.known` `decision.deadline` `ctx.rules` | E2 按消息、内容和接收人核送达与过期，逐项求可用时窗。消息只含地点时不能附会上报兵种 | `scout.delivered` 有效传达（接收方、内容与时窗） |
| <a id="x3-15"></a>**X3.15** 科技转型 · 何时真正解锁 | `point.plan` `state.research` `act.chain` `tech.wait_ms` `tech.elapsed_ms` `tech.effect_ms` `event.stage` `event.time_ms` `ctx.rules` | E1 按同一次研究取实际生效并查生效前后合法动作集差。只开研时保留待核 | `unlock.delta` 解锁（科技、有效时刻与动作差集） |
| <a id="x3-16"></a>**X3.16** 科技转型 · 是否落实到行动 | `unlock.delta` `act.progress` `act.inputs` `action.products` `army.states` `prod.completed` `decision.test` | E2 在指定窗核受益对象、实际产物和投入方向，区分解锁未用、已用与覆盖不全。一次生效不自动证明转型 | `unlock.use` 转化（行动引用与分项投入） |
| <a id="x3-17"></a>**X3.17** 团队支援 · 求援与支援是否接上 | `point.plan` `decision.aware_ms` `vision.receipts` `team.lags` `team.arrivals` `decision.slack_ms` `decision.ready_ms` `act.chain` `match.sides` | E2 配对同一求援、接收方、出发及到场，分别核事前能否赶上和事后是否赶上。迟到仍可记到场 | `assist.link` 支援链（成员、延迟与达标状态） |
| <a id="x3-18"></a>**X3.18** 团队支援 · 原线付出了什么 | `assist.link` `team.effects` `team.net` `team.recovery` `decision.increment` `decision.options` `act.inputs` | E1 拆原线、支援线和未归属贡献，与可行的不支援方案分栏。观察净量和假设差额不可互换 | `assist.trade` 取舍（同单位净量、恢复界与对照） |
| <a id="x3-19"></a>**X3.19** 未知或混合 · 缺什么才能命名 | `point.plan` `point.families` `point.contra` `motif.remainder` `lead.record` `decision.need` `ctx.receipt` `point.unbound` | E3 以角色、动作顺序和可检验差异拟临时描述，E2 核其出处。未能命名仍有原问题，缺证与明确不符分列 | `point.novel` 待研究线索（机制、反例与补证） |
| <a id="x3-20"></a>**X3.20** 是否立点 · 候选归并组 | `lead.pairs` `lead.split` `lead.opportunity` `lead.context` `lead.members` `decision.triggers` `decision.options` `decision.chosen` `decision.commitment` `decision.response` `point.plan` `ctx.proof` `lead.question` `lead.signal` `lead.horizon` | E2 按立点表核必填、可行、选择和唯一性，归并证据别名，区分点、限用与暂留候选。不能用模型重要性作准入 | `point.ids` 独立选择（36 引用组）<br>`point.disposition` 候选去向（N18 与裁决依据） |
| <a id="x3-21"></a>**X3.21** 如何比较不同解释 · 点与命题 | `point.ids` `decision.challenge` `decision.attainment` `decision.effect` `decision.interference` `decision.recheck` `labor.delta` `base.reach` `site.denial` `force.exit` `capacity.delivery` `scout.delivered` `unlock.use` `assist.trade` `point.novel` `ctx.proof` `ctx.receipt` | E2 核每条 34 的实际证据及反例。E3 在可用材料内比较，必要时 E4。缺口保留，撤依据须逐问重查 | `point.claims` 分项判断（34 引用组）<br>`point.gaps` 未决（命题及失效条件） |
| <a id="x3-22"></a>**X3.22** 复盘与取证谁先做 · 全体对象 | `point.ids` `point.disposition` `point.claims` `point.gaps` `decision.need` `decision.impact` `ctx.rules` `ctx.plan` | E2 以不同排序键列复盘价值和补证紧迫度，复算并列和证据敏感性。低分、无名和未判仍可回取 | `point.priority` 双排序（等级、同位组与理由）<br>`point.backlog` 待办（范围与触发条件） |

## 1　路由与合成

**多轴分类**　先列作用机制，再记录参与角色、作用对象、战线与阶段、可知条件、可能目的和实际结果。机制挂 03 候选，问题引用 52，目的在 34，成败和影响由 T1.11、12 独立作答。一个选择可同时触发两个机制。类型不等于目标，取消不等于类型。每个候选族保留必要条件、适用构建、支持、硬否决和未核项。条件为未知应留开放，不能凭类型名称锁定打法。

**运行次序**　先用不含未来信息的事实选择候选机制。冻结公共模板 60 和适用定义的 64 修订，生成 N21。X3.02 的输出供其余分支读取，运行 X3.01–02 的是上一级冻结的发现计划。按实际输入做拓扑展开，重复计算按定义、主体、口径、授权、窗口与输入指纹共用。T1.01–07 的立点必查项齐后可先做 X3.20，专属分析按条件与 T1 后半组推进。X3.21 在当前版汇集解释，专属结果按下表绑定相应命题，未启用的分支不构成硬依赖。若要改变已冻结的预测或问题，需新开重建修订。运行中发现新条件，只激活预登记边或另开计划。不能让新解释在同一轮反过来证明其输入。

| 触发条件 | 追加与策略变化 | 如何影响判断 |
| --- | --- | --- |
| 同代工人实际换岗 | X3.03–04，T1.09 改取同批次交付与人时 | 只有人口变动不支持换工获益 |
| 新据点独立落地 | X3.05–06，T1.05 计施工和首次可服务时间 | 可达区扩大和是否使用分别作答 |
| 前置工地接近敌方资源区 | X3.07–08，先检通路、施工和受阻，遇护建线索另交 L4 | 塔已建仍可能未形成控制 |
| 部队到目标区或中途撤回 | X3.09–10，T1.10 加入撤离路径 | 撤回受阻可能推翻主动换线 |
| 新增生产设施或同类生产重叠 | X3.11–12，按建成、排队、生产、行军的关键路径 | 只有队列和库存不能确认及时增兵 |
| 探索或重新获得目标 | X3.13–14，按消息内容拆送达和有效期 | 发现者可见不代表支援者知道 |
| 研究改变可行动作集 | X3.15–16，按解锁、生效、投入、产出来查 | 没有新投入只保留解锁事实 |
| 有发送和跨方支援线索 | X3.17–18，比较响应与不调动两个同父方案 | 支援到场不意味着原线没有代价 |
| 没有合适模板或组合解释冲突 | X3.19 加公共核查，留下最小区分证据，分支冲突时分别留存 | 可有无名 36，也可能仅有 N18 |

## 2　同一维度如何走不同方法

- **压塔**　公共 T1.05 调行军与工地准备并行条件核验，再加入施工到首次有效作用所需时间。工人必须先抵达才能施工。T1.12 取采集、停采、绕行与另一矿点的变化。若工地被毁，保留尝试和中断，不虚构建成后封锁。仍可核施工期间吸引了哪些实际应对。
- **扩产**　同一 T1.05 先求建成和可付资源两项并行前置的较晚时刻，再加排队、训练和到场耗时。T1.12 改取产物、可投入兵力和受阻。只有提早开工，不能证明打算抢攻。
- **混合实例**　前置射箭场可能兼有建筑控制和生产。按实际判据独立触发两组问题。共同的工人投入只算一次。若只是承担生产功能，缺有效威胁，不能补出控制结论。新问题没有登记方法时留下缺能力记录，不允许模型在运行中自行发布模板。

## 3　判断、排序与周期整理

先用同一证据比较互斥目标与可以并存的目标。专属输出可单独附着在本点的 N22。X3.21 只纳入当次启用且有权的结果，不能拿缺失的其他族输出作排除证据。重点核 X3.20 的点是否已具备可绑定的实际主体。未立点时可在 32 或 N18 上处理问题，但不创设虚拟的 36。每条判断给支持项、排除项、仍缺信号和可推翻条件。解释之间的援引不构成第二份独立事实。判断目标是 36 或 N18，类型本身不能当作行为证据。

本版建议用可复算的分级顺序作初始展示，避免无依据的数值权重。复盘队列按已登记的影响范围、不可逆风险、学习或新颖性依次比较。补证队列按能否改变裁决、依赖范围、证据有效期先后比较。各级值来自版本化规则，未量化为未知组，不压成低分。同级保留同位，仅用稳定身份分页。显示处理前后顺序、排序原因和翻转条件。没有获准排序配置就保持原序。任何队列都不得减少基础分析清单。

日常只用已生效清单。保留重复缺口、未知机制、近似失败和冲突回执，按构建及情境送入 [D06 周期整理](../pyramids/D06-evolution.md)。周期评估先按原案例与独立留出对照，确认适用域、反例和成本后才可发新 64。需要重跑时由 66 查受影响点、旧空窗和聚合解释，生成新 35，保留旧版和回退入口。不能用同局重复切片冒充独立样本。

## 复算与退回

合成工地行军 6 秒、施工 9 秒，前置人员必须抵达，最早 15 秒。另一扩产实例建成 9 秒、资金 7 秒到位，两者可并行，训练 4 秒、行军 6 秒且无排队，总计 19 秒。相同 17 秒机会，前者在其他条件齐备时赶得上，后者赶不上。若资金到位只是事后才读到，不能在事前拿 7 秒当确定前提。

已确认点 P 影响两线，点 Q 只影响一个岗位但补一条回执能翻转判断。用上述排序且其他条件相同，P 可在复盘队列靠前，Q 可在补证队列靠前。删除 Q 的名称或改变展示数量，两个点仍在。
