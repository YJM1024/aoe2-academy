# 从一个特征或输出反查报告

[逐章设计](chapters.md) · [比赛上游全集](../match-analysis/features.md) · [战术上游全集与跨塔输入](../tactical-analysis/features.md#inputs)

只列本版直接读取的口。标题保留原问题编号和原生产位置，括号内沿用上游类型或单位。数字、引用、条件命题和处理状态分别解释。每一行右侧列出全部内容单元，不代表每局每个分支都要命中。未列出的间接输入随生产问题的依赖继续上查。


<a id="pM0"></a>
## M0

| 问题或步骤 | 直接读取的输出 | 报告去向 |
| --- | --- | --- |
| [M0.01 材料是否重复 · 每份导出](../match-analysis/M0.md#q01) | `source.integrity` 完整性（枚举） | [07a](chapters.md#u07a) |
| [M0.02 是否同局 · 来源对](../match-analysis/M0.md#q02) | `match.identity` 同局判定（同一、不同、待核） | [01a](chapters.md#u01a) |
| ↳ M0.02 | `match.source_set` 合格来源（引用集） | [01a](chapters.md#u01a) [07c](chapters.md#u07c) |
| [M0.03 能用哪些规则 · 每局](../match-analysis/M0.md#q03) | `match.ruleset` 规则修订（引用） | [01a](chapters.md#u01a) [03d](chapters.md#u03d) [06c](chapters.md#u06c) |
| ↳ M0.03 | `match.build_state` 识别状态（枚举） | [01a](chapters.md#u01a) [06c](chapters.md#u06c) |
| [M0.04 有哪些席位与阵营 · 每局](../match-analysis/M0.md#q04) | `match.roster` 参赛席（引用集） | [01a](chapters.md#u01a) |
| ↳ M0.04 | `match.sides` 席位归属（分时映射） | [01a](chapters.md#u01a) [03d](chapters.md#u03d) [05i](chapters.md#u05i) |
| [M0.05 地图范围如何 · 每局](../match-analysis/M0.md#q05) | `map.frame` 坐标基准（结构） | [05g](chapters.md#u05g) |
| ↳ M0.05 | `map.valid_cells` 可用格（集合） | [05g](chapters.md#u05g) |
| [M0.06 是否可以对时 · 每轨](../match-analysis/M0.md#q06) | `track.clock` 时基变换（分段系数） | [01a](chapters.md#u01a) |
| ↳ M0.06 | `track.error_ms` 对齐误差（毫秒界） | [04c](chapters.md#u04c) [06b](chapters.md#u06b) [07b](chapters.md#u07b) |
| [M0.07 可用范围有多大 · 每轨每字段](../match-analysis/M0.md#q07) | `track.coverage` 连续有效段（区间集） | [01a](chapters.md#u01a) [07a](chapters.md#u07a) |
| ↳ M0.07 | `track.gaps` 缺口（带原因区间集） | [01a](chapters.md#u01a) [07a](chapters.md#u07a) |
| [M0.08 哪些分析可执行 · 方法与视角](../match-analysis/M0.md#q08) | `match.capability` 计算能力（逐项枚举） | [01a](chapters.md#u01a) |
| ↳ M0.08 | `match.view` 授权视角（键） | [01a](chapters.md#u01a) [07b](chapters.md#u07b) [07c](chapters.md#u07c) |
| [M0.09 游戏从何时起算 · 实局](../match-analysis/M0.md#q09) | `track.observed_bounds` 实际观测首尾（毫秒对） | [01a](chapters.md#u01a) |

<a id="pM1"></a>
## M1

| 问题或步骤 | 直接读取的输出 | 报告去向 |
| --- | --- | --- |
| [M1.01 这行能否定位 · 原记录](../match-analysis/M1.md#q01) | `event.locator` 原位置（引用） | [04a](chapters.md#u04a) [07a](chapters.md#u07a) |
| ↳ M1.01 | `event.time_ms` 事件时间（毫秒） | [04a](chapters.md#u04a) [07b](chapters.md#u07b) |
| ↳ M1.01 | `event.time_error` 时间界（毫秒界） | [04a](chapters.md#u04a) |
| [M1.03 谁对谁 · 角色位](../match-analysis/M1.md#q03) | `event.actors` 行动方（引用集） | [03b](chapters.md#u03b) |
| [M1.05 同刻能否排序 · 事件对](../match-analysis/M1.md#q05) | `event.order` 顺序（前、后、同刻、未定） | [04a](chapters.md#u04a) [07b](chapters.md#u07b) |
| ↳ M1.05 | `event.order_basis` 序依据（枚举） | [04a](chapters.md#u04a) [07a](chapters.md#u07a) |
| [M1.08 能否作为里程碑 · 科技或系统事件](../match-analysis/M1.md#q08) | `event.end_signal` 终止候选（类型、时刻与证据） | [01b](chapters.md#u01b) |
| ↳ M1.08 | `event.exit` 离场信号（席位、类型与时刻） | [01b](chapters.md#u01b) |

<a id="pM2"></a>
## M2

| 问题或步骤 | 直接读取的输出 | 报告去向 |
| --- | --- | --- |
| [M2.02 对象是否延续 · 每个原号](../match-analysis/M2.md#q02) | `obj.generation` 对象代次（引用） | [03b](chapters.md#u03b) [04a](chapters.md#u04a) |
| ↳ M2.02 | `obj.owner` 所有权（分时引用） | [04a](chapters.md#u04a) |
| [M2.03 哪些时间可用 · 每项读数](../match-analysis/M2.md#q03) | `obs.valid` 有效段（区间集） | [02a](chapters.md#u02a) [04f](chapters.md#u04f) |
| [M2.04 库存如何 · 席位和资源](../match-analysis/M2.md#q04) | `state.stock` 在库量（资源单位向量） | [04c](chapters.md#u04c) |
| [M2.09 承担哪项任务 · 代次和槽](../match-analysis/M2.md#q09) | `job.slot` 任务锚（主体、槽、类型、目标及代号） | [04d](chapters.md#u04d) |
| ↳ M2.09 | `job.queue` 等待项（带数量列表） | [04c](chapters.md#u04c) |
| [M2.11 资源点与交付如何 · 对象和账项](../match-analysis/M2.md#q11) | `state.ledger` 已证分账（流水及覆盖） | [04c](chapters.md#u04c) [04d](chapters.md#u04d) |
| [M2.12 谁实际获知 · 观察者和格](../match-analysis/M2.md#q12) | `vision.objects` 可见对象（代次集） | [04a](chapters.md#u04a) |
| ↳ M2.12 | `vision.receipts` 实收（消息与时刻集） | [04a](chapters.md#u04a) [05f](chapters.md#u05f) [05i](chapters.md#u05i) |
| [M2.14 失视后还知道什么 · 观察者和代次](../match-analysis/M2.md#q14) | `vision.memory_last` 最后确认（代次、坐标和时刻） | [04a](chapters.md#u04a) [05f](chapters.md#u05f) |

<a id="pM3"></a>
## M3

| 问题或步骤 | 直接读取的输出 | 报告去向 |
| --- | --- | --- |
| [M3.01 M01 基础比赛信息 · 基 · 实局和轨](../match-analysis/M3.md#q01) | `sample.coverage` 有效占比（比例） | [02a](chapters.md#u02a) [05j](chapters.md#u05j) |
| [M3.02 M02 经济 · 基 · 席位和资源](../match-analysis/M3.md#q02) | `stock.at` 指定时刻库存（资源量） | [04d](chapters.md#u04d) |
| ↳ M3.02 | `stock.first` 首读（资源量） | [05a](chapters.md#u05a) |
| ↳ M3.02 | `stock.last` 末读（资源量） | [05a](chapters.md#u05a) |
| [M3.03 M02 经济 · 基 · 资源分账](../match-analysis/M3.md#q03) | `stock.flows` 分账（分项资源量） | [02b](chapters.md#u02b) [05a](chapters.md#u05a) |
| ↳ M3.03 | `stock.residual` 未平差额（资源量） | [02b](chapters.md#u02b) [05a](chapters.md#u05a) |
| [M3.04 M02 经济 · 行 · 工人组](../match-analysis/M3.md#q04) | `effort.worker_ms` 有效投入（人毫秒） | [02b](chapters.md#u02b) [04e](chapters.md#u04e) [05a](chapters.md#u05a) |
| ↳ M3.04 | `effort.common` 共同覆盖（比例） | [05a](chapters.md#u05a) |
| [M3.05 M03 人口 · 基 · 席位](../match-analysis/M3.md#q05) | `pop.free` 余量（人口单位） | [04c](chapters.md#u04c) [05b](chapters.md#u05b) |
| ↳ M3.05 | `pop.full_ms` 满额时长（毫秒） | [05b](chapters.md#u05b) |
| ↳ M3.05 | `pop.blocked_ms` 阻塞时长（毫秒） | [05b](chapters.md#u05b) |
| [M3.06 M04 生产 · 行 · 单设施或设施组](../match-analysis/M3.md#q06) | `prod.eligible_ms` 可判产能时长（设施毫秒） | [05b](chapters.md#u05b) |
| ↳ M3.06 | `prod.busy_ms` 有效忙时（设施毫秒） | [05b](chapters.md#u05b) |
| ↳ M3.06 | `prod.utilization` 利用率（比例） | [05b](chapters.md#u05b) |
| [M3.07 M04 生产 · 行 · 设施和产品](../match-analysis/M3.md#q07) | `prod.completed` 完成量（个） | [02b](chapters.md#u02b) [03b](chapters.md#u03b) [05b](chapters.md#u05b) |
| ↳ M3.07 | `prod.waiting` 排队量（个） | [05b](chapters.md#u05b) |
| [M3.08 M05 建筑 · 行 · 工程代次和建造方](../match-analysis/M3.md#q08) | `build.elapsed_ms` 完工历时（毫秒） | [03b](chapters.md#u03b) |
| ↳ M3.08 | `build.closed` 已核结局（座） | [05b](chapters.md#u05b) |
| ↳ M3.08 | `build.cancel_rate` 取消率（比例） | [05b](chapters.md#u05b) |
| ↳ M3.08 | `build.pending` 未决数（座） | [05b](chapters.md#u05b) |
| [M3.09 M06 科技 · 行 · 席位、科技、研究次数](../match-analysis/M3.md#q09) | `tech.wait_ms` 开研等待（毫秒） | [05c](chapters.md#u05c) |
| ↳ M3.09 | `tech.elapsed_ms` 研究历时（毫秒） | [05c](chapters.md#u05c) |
| ↳ M3.09 | `tech.effect_ms` 生效延迟（毫秒） | [02b](chapters.md#u02b) [05c](chapters.md#u05c) |
| ↳ M3.09 | `tech.count` 已完成（次） | [05c](chapters.md#u05c) |
| [M3.10 M07 军事 · 基 · 方、兵种、区域](../match-analysis/M3.md#q10) | `army.ready` 可用兵力（个） | [02b](chapters.md#u02b) [03b](chapters.md#u03b) [04d](chapters.md#u04d) [05d](chapters.md#u05d) |
| ↳ M3.10 | `army.states` 分状态存量（个） | [05d](chapters.md#u05d) |
| ↳ M3.10 | `army.transfer` 转入转出（个） | [05d](chapters.md#u05d) |
| ↳ M3.10 | `army.population` 军事人口（人口单位） | [05d](chapters.md#u05d) |
| [M3.11 M08 交战 · 行 · 接触组和阵营](../match-analysis/M3.md#q11) | `fight.engaged` 投入（个） | [03b](chapters.md#u03b) [05d](chapters.md#u05d) |
| ↳ M3.11 | `fight.damage` 已证伤害（生命点） | [03b](chapters.md#u03b) [05d](chapters.md#u05d) |
| ↳ M3.11 | `fight.losses` 确认损失（个） | [04f](chapters.md#u04f) [05d](chapters.md#u05d) |
| ↳ M3.11 | `fight.unassigned` 未归因死亡（个） | [05d](chapters.md#u05d) |
| [M3.12 M09 空间 · 基 · 同刻两锚](../match-analysis/M3.md#q12) | `space.center_tiles` 中心距（格） | [05g](chapters.md#u05g) |
| [M3.13 M09 空间 · 基 · 起终点和移动类型](../match-analysis/M3.md#q13) | `space.reachable` 可达（布尔） | [03c](chapters.md#u03c) [04c](chapters.md#u04c) [05g](chapters.md#u05g) [06b](chapters.md#u06b) |
| ↳ M3.13 | `space.path_tiles` 最短路（格） | [05g](chapters.md#u05g) |
| ↳ M3.13 | `space.travel_bound` 行程（毫秒界） | [03c](chapters.md#u03c) [04c](chapters.md#u04c) [05g](chapters.md#u05g) [06a](chapters.md#u06a) [06b](chapters.md#u06b) [07b](chapters.md#u07b) |
| [M3.14 M10 地图资源 · 行 · 点位和可达区](../match-analysis/M3.md#q14) | `resource.remaining` 实测余量（资源量） | [04d](chapters.md#u04d) [05a](chapters.md#u05a) |
| ↳ M3.14 | `resource.stops` 已证中断（区间集） | [02d](chapters.md#u02d) [03b](chapters.md#u03b) [04f](chapters.md#u04f) [05g](chapters.md#u05g) |
| ↳ M3.14 | `resource.options` 可达备选（点位集） | [04c](chapters.md#u04c) [04f](chapters.md#u04f) [05g](chapters.md#u05g) |
| [M3.15 M11 视野侦察 · 基 · 观察者和目标](../match-analysis/M3.md#q15) | `sight.first_ms` 首次可见（毫秒） | [05f](chapters.md#u05f) |
| ↳ M3.15 | `sight.last_ms` 最近确认（毫秒） | [05f](chapters.md#u05f) |
| ↳ M3.15 | `sight.age_ms` 信息年龄（毫秒） | [04a](chapters.md#u04a) [05f](chapters.md#u05f) |
| ↳ M3.15 | `sight.visible` 可见占比（比例） | [05f](chapters.md#u05f) |
| ↳ M3.15 | `sight.explored` 已探索占比（比例） | [05f](chapters.md#u05f) |
| [M3.16 M12 操作 · 基 · 下令席](../match-analysis/M3.md#q16) | `input.commands` 指令（条） | [05e](chapters.md#u05e) |
| ↳ M3.16 | `input.rate` 指令密度（条每分钟） | [05e](chapters.md#u05e) |
| ↳ M3.16 | `input.unknown` 未决（条） | [05e](chapters.md#u05e) |
| [M3.17 M12 操作 · 行 · 信号和响应任务](../match-analysis/M3.md#q17) | `input.order_lag_ms` 获知到下令（毫秒） | [05e](chapters.md#u05e) |
| ↳ M3.17 | `input.start_lag_ms` 获知到执行（毫秒） | [05e](chapters.md#u05e) [06a](chapters.md#u06a) |
| [M3.18 M13 时间节奏 · 基 · 同时代双方](../match-analysis/M3.md#q18) | `tempo.age_diff_ms` 升代时差（毫秒） | [05c](chapters.md#u05c) |
| ↳ M3.18 | `tempo.age_bound` 升代时差界（毫秒界） | [05c](chapters.md#u05c) |
| [M3.19 M13 时间节奏 · 行 · 同类动作序列](../match-analysis/M3.md#q19) | `tempo.spacing` 动作间隔（毫秒序列） | [05c](chapters.md#u05c) |
| ↳ M3.19 | `tempo.quantiles` 间隔分位（毫秒对） | [05c](chapters.md#u05c) |
| [M3.20 M14 团队协作 · 行 · 发送和接收方](../match-analysis/M3.md#q20) | `team.lags` 支援各段用时（毫秒组） | [05i](chapters.md#u05i) |
| ↳ M3.20 | `team.joint_ms` 共同作用（毫秒） | [05i](chapters.md#u05i) |
| ↳ M3.20 | `team.arrivals` 已到场支援（次） | [05i](chapters.md#u05i) |
| [M3.21 M15 局势变化 · 行 · 双方共同窗](../match-analysis/M3.md#q21) | `balance.stock` 库存差（分类资源量） | [03d](chapters.md#u03d) |
| ↳ M3.21 | `balance.capacity` 利用率差（比例差） | [02b](chapters.md#u02b) [05h](chapters.md#u05h) |
| ↳ M3.21 | `balance.force` 到场兵力差（个） | [03d](chapters.md#u03d) [05h](chapters.md#u05h) |
| [M3.22 M16 异常与机会 · 基 · 序列和触发器](../match-analysis/M3.md#q22) | `anomaly.changes` 越界候选（时点和变化量） | [03a](chapters.md#u03a) |
| ↳ M3.22 | `anomaly.codes` 未解分布（码及条数） | [03a](chapters.md#u03a) |
| [M3.23 M16 异常与机会 · 行 · 主体和规则机会](../match-analysis/M3.md#q23) | `opportunity.windows` 可核机会（区间集） | [03a](chapters.md#u03a) [05f](chapters.md#u05f) [05j](chapters.md#u05j) [06a](chapters.md#u06a) [06b](chapters.md#u06b) |
| ↳ M3.23 | `opportunity.response` 响应状态（枚举） | [05e](chapters.md#u05e) [05f](chapters.md#u05f) [06a](chapters.md#u06a) [06b](chapters.md#u06b) |
| ↳ M3.23 | `opportunity.rate` 已响应占比（比例） | [05f](chapters.md#u05f) [05j](chapters.md#u05j) [06b](chapters.md#u06b) |
| [M3.24 M02 经济 · 行 · 同一资源工人](../match-analysis/M3.md#q24) | `gather.workers` 在采（人） | [05a](chapters.md#u05a) |
| ↳ M3.24 | `gather.moves` 转入转出（人数对） | [05a](chapters.md#u05a) |
| ↳ M3.24 | `gather.mean` 平均在采（人） | [05a](chapters.md#u05a) |
| ↳ M3.24 | `gather.yield` 单位人时交付（资源量每人分钟） | [05a](chapters.md#u05a) |
| ↳ M3.24 | `gather.change` 同窗变化（人数、人时、交付及停采证据） | [04f](chapters.md#u04f) [05a](chapters.md#u05a) |
| [M3.25 M03 人口 · 基 · 各席位](../match-analysis/M3.md#q25) | `pop.full_bound` 触顶时长界（毫秒界） | [05b](chapters.md#u05b) |
| ↳ M3.25 | `pop.block_bound` 阻塞时长界（毫秒界） | [05b](chapters.md#u05b) |
| [M3.26 M04 生产 · 行 · 设施存续窗](../match-analysis/M3.md#q26) | `prod.idle_ms` 空闲（毫秒） | [05b](chapters.md#u05b) |
| ↳ M3.26 | `prod.blocked_ms` 受阻（毫秒） | [05b](chapters.md#u05b) |
| ↳ M3.26 | `prod.gap_ms` 缺测（毫秒） | [05b](chapters.md#u05b) |
| ↳ M3.26 | `prod.work_ms` 生产（毫秒） | [05b](chapters.md#u05b) |
| [M3.27 M04 生产 · 行 · 任务和设施](../match-analysis/M3.md#q27) | `prod.threshold_bound` 进度首达（毫秒界） | [05b](chapters.md#u05b) |
| ↳ M3.27 | `prod.first_ms` 首次产出（毫秒） | [03b](chapters.md#u03b) [05b](chapters.md#u05b) |
| ↳ M3.27 | `prod.first_seen` 最早观测产出（产物和毫秒） | [03b](chapters.md#u03b) |
| [M3.28 M09 空间 · 基 · 作用方和区域](../match-analysis/M3.md#q28) | `space.threat` 有效威胁（区域与时段集） | [04d](chapters.md#u04d) [05g](chapters.md#u05g) |
| [M3.29 M10 地图资源 · 行 · 双方和区域](../match-analysis/M3.md#q29) | `zone.control` 实控（区间集） | [03c](chapters.md#u03c) [04f](chapters.md#u04f) [05d](chapters.md#u05d) [05g](chapters.md#u05g) |
| ↳ M3.29 | `zone.held_ms` 实控时长（毫秒） | [05g](chapters.md#u05g) |
| ↳ M3.29 | `zone.breaks` 已证空档（区间集） | [02d](chapters.md#u02d) [05g](chapters.md#u05g) |
| ↳ M3.29 | `zone.unknown` 未知（区间集） | [03c](chapters.md#u03c) [05g](chapters.md#u05g) |
| [M3.30 M12 操作 · 行 · 方和阶段](../match-analysis/M3.md#q30) | `load.peak` 峰值并发（任务数） | [05e](chapters.md#u05e) |
| ↳ M3.30 | `load.opportunities` 独立机会（次） | [05e](chapters.md#u05e) |
| ↳ M3.30 | `load.return_ms` 重返用时（毫秒） | [05e](chapters.md#u05e) |
| [M3.31 M01 基础比赛信息 · 基 · 展示序列](../match-analysis/M3.md#q31) | `sample.retained` 必保与选取点（引用集） | [05j](chapters.md#u05j) |
| ↳ M3.31 | `sample.error` 展示最大偏差（原单位） | [05j](chapters.md#u05j) |
| ↳ M3.31 | `sample.saved` 减少点数（个） | [05j](chapters.md#u05j) |
| [M3.32 M14 团队协作 · 行 · 同一次跨线调动](../match-analysis/M3.md#q32) | `team.committed` 去重参与（代次集） | [05i](chapters.md#u05i) |
| ↳ M3.32 | `team.effects` 分线实绩（带单位量组） | [05i](chapters.md#u05i) |
| ↳ M3.32 | `team.net` 同口径净量（带单位差） | [05i](chapters.md#u05i) |
| ↳ M3.32 | `team.recovery` 恢复用时（毫秒界） | [05i](chapters.md#u05i) |

<a id="pM4"></a>
## M4

| 问题或步骤 | 直接读取的输出 | 报告去向 |
| --- | --- | --- |
| [M4.01 能否识别动作 · 事件或读数](../match-analysis/M4.md#q01) | `action.actor` 执行者（引用） | [04b](chapters.md#u04b) |
| ↳ M4.01 | `action.target` 目标（引用与位置） | [04b](chapters.md#u04b) |
| [M4.02 证据属于哪次任务 · 主体和槽位](../match-analysis/M4.md#q02) | `action.id` 任务身份（键） | [04b](chapters.md#u04b) |
| ↳ M4.02 | `action.links` 绑定证据（引用集） | [04e](chapters.md#u04e) |
| [M4.03 何时确认和开工 · 每任务](../match-analysis/M4.md#q03) | `action.order_ms` 下令（毫秒） | [04e](chapters.md#u04e) |
| ↳ M4.03 | `action.accept_ms` 接受（毫秒） | [04e](chapters.md#u04e) |
| ↳ M4.03 | `action.start_ms` 开始（毫秒） | [04e](chapters.md#u04e) [05c](chapters.md#u05c) |
| [M4.04 任务如何结束 · 每任务](../match-analysis/M4.md#q04) | `action.outcome` 结果（枚举） | [04e](chapters.md#u04e) |
| ↳ M4.04 | `action.end_ms` 终止（毫秒） | [04e](chapters.md#u04e) |
| ↳ M4.04 | `action.reason` 依据（原因码） | [04e](chapters.md#u04e) |
| ↳ M4.04 | `action.previous` 转移前任务（引用） | [02d](chapters.md#u02d) [04b](chapters.md#u04b) |
| [M4.05 实际持续多久 · 任务分段](../match-analysis/M4.md#q05) | `action.active` 有效执行（区间集） | [04e](chapters.md#u04e) |
| ↳ M4.05 | `action.pauses` 已证暂停（区间集） | [04e](chapters.md#u04e) |
| ↳ M4.05 | `action.unseen` 未决时段（区间集） | [04e](chapters.md#u04e) |
| [M4.07 产出归给谁 · 工程或批次](../match-analysis/M4.md#q07) | `action.root` 主任务（键） | [02c](chapters.md#u02c) [04b](chapters.md#u04b) |
| ↳ M4.07 | `action.products` 已证产出（引用及量） | [02c](chapters.md#u02c) [03b](chapters.md#u03b) [05c](chapters.md#u05c) |
| ↳ M4.07 | `action.participants` 参与关系（角色与任务引用） | [04e](chapters.md#u04e) |
| [M4.09 改令是否生效 · 前后任务对](../match-analysis/M4.md#q09) | `action.switch_ms` 生效时刻（毫秒） | [02d](chapters.md#u02d) [05e](chapters.md#u05e) |

<a id="pM5"></a>
## M5

| 问题或步骤 | 直接读取的输出 | 报告去向 |
| --- | --- | --- |
| [M5.01 哪些成员可比较 · 模式和角色](../match-analysis/M5.md#q01) | `pattern.scope` 扫描域（分组和时窗） | [04b](chapters.md#u04b) |
| [M5.02 顺序 · 有向成员对](../match-analysis/M5.md#q02) | `pattern.order` 先后关系（有向边） | [02c](chapters.md#u02c) |
| [M5.03 并行 · 两个不同设施](../match-analysis/M5.md#q03) | `pattern.overlap_ms` 重叠时长（毫秒） | [02c](chapters.md#u02c) |
| [M5.05 重复 · 同类任务组](../match-analysis/M5.md#q05) | `pattern.repeat_count` 重复次数（次） | [02d](chapters.md#u02d) |
| [M5.10 转移 · 主体和区域](../match-analysis/M5.md#q10) | `pattern.transfer` 转移（来源、去向与时间界） | [02c](chapters.md#u02c) |
| [M5.16 缺失 · 一次合格机会](../match-analysis/M5.md#q16) | `pattern.absent` 已证未出现（布尔） | [03a](chapters.md#u03a) |
| ↳ M5.16 | `pattern.search` 负查询（范围及依赖） | [03a](chapters.md#u03a) [07a](chapters.md#u07a) |
| [M5.17 哪些未进入结构 · 分片和规则](../match-analysis/M5.md#q17) | `pattern.hits` 唯一命中（引用集） | [02c](chapters.md#u02c) |
| ↳ M5.17 | `pattern.residual` 残余（成员与原因集） | [02c](chapters.md#u02c) [04b](chapters.md#u04b) |
| ↳ M5.17 | `pattern.unscanned` 未扫范围（分片集） | [02c](chapters.md#u02c) [07a](chapters.md#u07a) |

<a id="pM6"></a>
## M6

| 问题或步骤 | 直接读取的输出 | 报告去向 |
| --- | --- | --- |
| [M6.01 按什么切段 · 方与战线](../match-analysis/M6.md#q01) | `phase.anchors` 锚点（引用与毫秒） | [02a](chapters.md#u02a) |
| ↳ M6.01 | `phase.uncertain` 待定位边界（毫秒界集） | [02a](chapters.md#u02a) |
| [M6.02 各自经历哪些阶段 · 单方](../match-analysis/M6.md#q02) | `phase.spans` 可证分段（区间集） | [02a](chapters.md#u02a) [03d](chapters.md#u03d) |
| ↳ M6.02 | `phase.labels` 阶段（标签组） | [02a](chapters.md#u02a) |
| ↳ M6.02 | `phase.gaps` 空白（区间及原因） | [02a](chapters.md#u02a) [03a](chapters.md#u03a) [03d](chapters.md#u03d) |
| [M6.03 段内量怎样变化 · 段和域](../match-analysis/M6.md#q03) | `phase.measures` 分段指标（24 引用集） | [02a](chapters.md#u02a) |
| ↳ M6.03 | `phase.changes` 段内变化（带单位向量） | [02b](chapters.md#u02b) [05h](chapters.md#u05h) |
| ↳ M6.03 | `phase.structures` 结构分布（分类次数） | [05h](chapters.md#u05h) |
| [M6.04 可否相互比较 · 两方](../match-analysis/M6.md#q04) | `phase.common` 共同有效窗（分指标区间集） | [01c](chapters.md#u01c) [02a](chapters.md#u02a) [03d](chapters.md#u03d) [05h](chapters.md#u05h) |
| ↳ M6.04 | `phase.excluded` 不可比（原因集） | [02a](chapters.md#u02a) [05j](chapters.md#u05j) |
| [M6.05 谁在何项领先 · 指标和方向](../match-analysis/M6.md#q05) | `phase.diff` 共同窗差（带单位及界） | [02b](chapters.md#u02b) [03c](chapters.md#u03c) |
| ↳ M6.05 | `phase.direction` 领先方向（枚举） | [03a](chapters.md#u03a) |
| [M6.06 何时出现稳定变化 · 指标时间序列](../match-analysis/M6.md#q06) | `phase.change_bound` 变点范围（毫秒界） | [01c](chapters.md#u01c) |
| ↳ M6.06 | `phase.confirmed_ms` 确认时刻（毫秒） | [01c](chapters.md#u01c) [03a](chapters.md#u03a) |
| ↳ M6.06 | `phase.candidates` 未确认变化（原因与时段） | [03a](chapters.md#u03a) |
| [M6.07 有哪些同期事实和干扰 · 变点附近](../match-analysis/M6.md#q07) | `phase.context` 同期事实（引用集） | [03c](chapters.md#u03c) [05h](chapters.md#u05h) [06c](chapters.md#u06c) |
| ↳ M6.07 | `phase.interference` 干扰项（类型与证据） | [01c](chapters.md#u01c) [02d](chapters.md#u02d) [03c](chapters.md#u03c) [04f](chapters.md#u04f) [06a](chapters.md#u06a) |
| ↳ M6.07 | `phase.line_lag` 跨线变点差（毫秒界） | [02d](chapters.md#u02d) [03d](chapters.md#u03d) [05h](chapters.md#u05h) |

<a id="pM7"></a>
## M7

| 问题或步骤 | 直接读取的输出 | 报告去向 |
| --- | --- | --- |
| [M7.02 何时结束 · 游戏内](../match-analysis/M7.md#q02) | `outcome.last_seen` 末次观察（各轨毫秒） | [01b](chapters.md#u01b) |
| [M7.03 实际打了多久 · 实局](../match-analysis/M7.md#q03) | `outcome.duration_ms` 游戏时长（毫秒） | [01b](chapters.md#u01b) |
| [M7.05 局内胜负如何 · 逐方](../match-analysis/M7.md#q05) | `outcome.game` 局内结果（逐方枚举） | [01b](chapters.md#u01b) |
| ↳ M7.05 | `outcome.game_cause` 局内结束条件（分项代码） | [01b](chapters.md#u01b) |
| [M7.06 裁定改变了什么 · 赛事通道](../match-analysis/M7.md#q06) | `outcome.ruling` 赛事结果（逐方枚举） | [01b](chapters.md#u01b) |
| [M7.07 名次与结果是否相容 · 通道及主体](../match-analysis/M7.md#q07) | `outcome.conflicts` 冲突项（字段和证据组） | [01b](chapters.md#u01b) [07c](chapters.md#u07c) |
| [M7.09 可以揭晓什么 · 通道和字段](../match-analysis/M7.md#q09) | `outcome.status` 核验状态（按通道和字段） | [01b](chapters.md#u01b) [07c](chapters.md#u07c) |
| ↳ M7.09 | `outcome.reveal` 获准揭晓（用途与时间界） | [01b](chapters.md#u01b) |
| ↳ M7.09 | `outcome.supersedes` 替代项（旧修订引用） | [07c](chapters.md#u07c) |

<a id="pL0"></a>
## L0

| 问题或步骤 | 直接读取的输出 | 报告去向 |
| --- | --- | --- |
| [L0.01 能否定位 · 原事件](../tactical-analysis/L0.md#l0-01) | `cue.source` 发生及原行（引用组） | [04a](chapters.md#u04a) |
| [L0.02 涉及谁和哪里 · 角色](../tactical-analysis/L0.md#l0-02) | `cue.roles` 参与关系（角色引用集） | [04a](chapters.md#u04a) |
| ↳ L0.02 | `cue.location` 作用锚（坐标及角色） | [04a](chapters.md#u04a) |
| [L0.03 何时能知道 · 观察者](../tactical-analysis/L0.md#l0-03) | `cue.known` 可知时刻（毫秒界） | [04a](chapters.md#u04a) [05f](chapters.md#u05f) [07b](chapters.md#u07b) |
| ↳ L0.03 | `cue.channel` 获知途径（枚举与证据） | [04a](chapters.md#u04a) |
| ↳ L0.03 | `cue.blind` 不可判范围（时段及原因） | [04a](chapters.md#u04a) [05f](chapters.md#u05f) |
| [L0.04 哪些刺激可触发 · 事件组](../tactical-analysis/L0.md#l0-04) | `cue.order` 可证先后（偏序边） | [04a](chapters.md#u04a) |
| [L0.05 是否漏读 · 授权分区](../tactical-analysis/L0.md#l0-05) | `cue.audit` 清点（分母与各去向） | [07a](chapters.md#u07a) |
| ↳ L0.05 | `cue.search` 扫描依据（66 引用集） | [07a](chapters.md#u07a) |

<a id="pL1"></a>
## L1

| 问题或步骤 | 直接读取的输出 | 报告去向 |
| --- | --- | --- |
| [L1.01 谁承担选择 · 任务链](../tactical-analysis/L1.md#l1-01) | `act.chain` 任务及来源（有向引用） | [03b](chapters.md#u03b) |
| [L1.02 尝试走到哪一步 · 每任务](../tactical-analysis/L1.md#l1-02) | `act.progress` 证实阶段（枚举与时间界） | [04e](chapters.md#u04e) |
| ↳ L1.02 | `act.terminal` 封口（结果及依据） | [03b](chapters.md#u03b) [05b](chapters.md#u05b) |
| [L1.03 实际占用什么 · 贡献者](../tactical-analysis/L1.md#l1-03) | `act.spans` 责任段（区间组） | [04e](chapters.md#u04e) |
| ↳ L1.03 | `act.inputs` 实付及占用（分类量和贡献键） | [02b](chapters.md#u02b) [05a](chapters.md#u05a) |
| ↳ L1.03 | `act.holes` 未决占用（时段及理由） | [04e](chapters.md#u04e) [05e](chapters.md#u05e) |
| [L1.04 是接续还是重开 · 前后任务](../tactical-analysis/L1.md#l1-04) | `act.transitions` 转移（前后任务、类型与时间界） | [05e](chapters.md#u05e) |

<a id="pL2"></a>
## L2

| 问题或步骤 | 直接读取的输出 | 报告去向 |
| --- | --- | --- |
| [L2.01 哪些实例应处理 · 模式修订](../tactical-analysis/L2.md#l2-01) | `motif.remainder` 未配与未扫（来源及范围） | [02c](chapters.md#u02c) |
| [L2.02 关系能否复现 · 成员组](../tactical-analysis/L2.md#l2-02) | `motif.relations` 结构判据（关系及证据组） | [02c](chapters.md#u02c) |
| [L2.04 该追问什么 · 每个实例](../tactical-analysis/L2.md#l2-04) | `motif.read` 初判（34 引用或缺证说明） | [02c](chapters.md#u02c) |
| [L2.05 是否全量完成 · 原始清单](../tactical-analysis/L2.md#l2-05) | `motif.coverage` 初判覆盖（分子、分母及比例） | [01a](chapters.md#u01a) [07a](chapters.md#u07a) |
| ↳ L2.05 | `motif.debt` 欠项（ID 与原因集） | [01a](chapters.md#u01a) |

<a id="pL3"></a>
## L3

| 问题或步骤 | 直接读取的输出 | 报告去向 |
| --- | --- | --- |
| [L3.01 从哪里找 · 输入与空窗](../tactical-analysis/L3.md#l3-01) | `lead.sources` 发现路径（分池引用集） | [03a](chapters.md#u03a) |
| [L3.02 谁能独立选择什么 · 每条线索](../tactical-analysis/L3.md#l3-02) | `lead.question` 选择问题（签名与问题文本） | [04b](chapters.md#u04b) |
| ↳ L3.02 | `lead.members` 原成员（引用集） | [02c](chapters.md#u02c) |
| ↳ L3.02 | `lead.record` 候选（N18 引用） | [04b](chapters.md#u04b) |
| [L3.03 决策前可以知道什么 · 视角与截止](../tactical-analysis/L3.md#l3-03) | `lead.context` 冻结信息（N17 引用） | [04a](chapters.md#u04a) |
| [L3.04 是不是同一次机会 · 独立信号](../tactical-analysis/L3.md#l3-04) | `lead.signal` 触发根（22 或 23 引用组） | [04a](chapters.md#u04a) |
| ↳ L3.04 | `lead.horizon` 反应边界（时窗及截止界） | [04c](chapters.md#u04c) |
| ↳ L3.04 | `lead.opportunity` 待核机会（32 引用） | [04b](chapters.md#u04b) |
| [L3.05 有哪些备选 · 同父快照](../tactical-analysis/L3.md#l3-05) | `lead.options` 备选草案（33 引用组） | [04b](chapters.md#u04b) |
| ↳ L3.05 | `lead.limits` 枚举缺口（规则域与阻塞原因） | [04b](chapters.md#u04b) |
| [L3.06 哪些发现可能相同 · 候选对](../tactical-analysis/L3.md#l3-06) | `lead.pairs` 可能等价（候选对及差异） | [03a](chapters.md#u03a) [04b](chapters.md#u04b) |
| ↳ L3.06 | `lead.split` 不可并项（角色、问题与锚点） | [03a](chapters.md#u03a) [04b](chapters.md#u04b) |

<a id="pT1"></a>
## T1 · L3

| 问题或步骤 | 直接读取的输出 | 报告去向 |
| --- | --- | --- |
| [T1.01 触发 · 观察者与独立信号](../tactical-analysis/L3-analysis.md#t1-01) | `decision.triggers` 合格触发（引用集） | [04a](chapters.md#u04a) [05f](chapters.md#u05f) [06a](chapters.md#u06a) |
| ↳ T1.01 | `decision.aware_ms` 可知起点（毫秒界） | [04a](chapters.md#u04a) [05e](chapters.md#u05e) [05f](chapters.md#u05f) |
| [T1.02 目标 · 一条可推翻解释](../tactical-analysis/L3-analysis.md#t1-02) | `decision.goals` 候选目标（34 引用组） | [04b](chapters.md#u04b) [04d](chapters.md#u04d) |
| ↳ T1.02 | `decision.discriminators` 判别项（查询条件组） | [04b](chapters.md#u04b) [04d](chapters.md#u04d) |
| [T1.03 当时信息 · 每个事实](../tactical-analysis/L3-analysis.md#t1-03) | `decision.info` 冻结信息（引用集） | [04a](chapters.md#u04a) [07b](chapters.md#u07b) |
| ↳ T1.03 | `decision.uncertain` 未知项（属性与原因） | [04a](chapters.md#u04a) |
| [T1.04 承诺约束 · 每个所有者和资源池](../tactical-analysis/L3-analysis.md#t1-04) | `decision.free` 可支配量（分类向量） | [04c](chapters.md#u04c) [05a](chapters.md#u05a) |
| ↳ T1.04 | `decision.locks` 独占及共享（对象和区间） | [04c](chapters.md#u04c) |
| ↳ T1.04 | `decision.conflicts` 争用（主体与缺口量） | [04c](chapters.md#u04c) [05c](chapters.md#u05c) |
| [T1.05 截止 · 目标和备选路径](../tactical-analysis/L3-analysis.md#t1-05) | `decision.deadline` 失效时刻（毫秒界） | [04c](chapters.md#u04c) [06b](chapters.md#u06b) |
| ↳ T1.05 | `decision.duration` 完成耗时（毫秒界） | [04c](chapters.md#u04c) [06b](chapters.md#u06b) |
| ↳ T1.05 | `decision.latest` 最晚发起（毫秒界） | [04c](chapters.md#u04c) [06a](chapters.md#u06a) [07b](chapters.md#u07b) |
| [T1.06 选项 · 同一机会下每项 33](../tactical-analysis/L3-analysis.md#t1-06) | `decision.slack_ms` 时间余量（毫秒闭界） | [04c](chapters.md#u04c) [06b](chapters.md#u06b) |
| ↳ T1.06 | `decision.windows` 确实可选（区间及端点） | [04c](chapters.md#u04c) [05g](chapters.md#u05g) |
| ↳ T1.06 | `decision.options` 选项裁决（33 引用、状态与理由） | [04c](chapters.md#u04c) [04d](chapters.md#u04d) [05j](chapters.md#u05j) [06a](chapters.md#u06a) [07b](chapters.md#u07b) |
| ↳ T1.06 | `decision.ready_ms` 最早可行动（毫秒界） | [04c](chapters.md#u04c) [06a](chapters.md#u06a) |
| [T1.07 实际选择 · 一次承诺](../tactical-analysis/L3-analysis.md#t1-07) | `decision.chosen` 已选（33 子集） | [04e](chapters.md#u04e) |
| ↳ T1.07 | `decision.commitment` 实际承诺（任务根、投入与时段） | [04e](chapters.md#u04e) |
| ↳ T1.07 | `decision.response` 响应（分类与证据） | [04e](chapters.md#u04e) [05e](chapters.md#u05e) |
| [T1.08 预期 · 假设与选项](../tactical-analysis/L3-analysis.md#t1-08) | `decision.forecast` 条件预期（34 引用） | [04d](chapters.md#u04d) |
| ↳ T1.08 | `decision.test` 预定判据（目标量、窗口与阈值） | [04d](chapters.md#u04d) [04f](chapters.md#u04f) [06b](chapters.md#u06b) |
| [T1.09 增量成本 · 实际与可行备选](../tactical-analysis/L3-analysis.md#t1-09) | `decision.paid` 实付（分类资源量） | [04e](chapters.md#u04e) [05a](chapters.md#u05a) |
| ↳ T1.09 | `decision.occupied` 占用（人或设施毫秒） | [04e](chapters.md#u04e) [05i](chapters.md#u05i) |
| ↳ T1.09 | `decision.increment` 增量（同单位向量或界） | [04e](chapters.md#u04e) [05a](chapters.md#u05a) |
| [T1.10 风险与可逆性 · 每个分支](../tactical-analysis/L3-analysis.md#t1-10) | `decision.exposure` 暴露（区间集） | [04d](chapters.md#u04d) [06a](chapters.md#u06a) |
| ↳ T1.10 | `decision.irreversible` 不可逆点（时刻界与条件） | [04d](chapters.md#u04d) |
| ↳ T1.10 | `decision.loss_bound` 潜在损失（分项界） | [04d](chapters.md#u04d) [05d](chapters.md#u05d) |
| [T1.11 执行偏差 · 每个承诺](../tactical-analysis/L3-analysis.md#t1-11) | `decision.execution` 执行阶段（尝试及终态） | [04e](chapters.md#u04e) [05b](chapters.md#u05b) |
| ↳ T1.11 | `decision.deviation` 偏差（毫秒界与差异项） | [04e](chapters.md#u04e) [05e](chapters.md#u05e) [06a](chapters.md#u06a) |
| ↳ T1.11 | `decision.attainment` 目标达成（逐条件枚举） | [03b](chapters.md#u03b) [04e](chapters.md#u04e) [05c](chapters.md#u05c) |
| [T1.12 实测后果 · 作用对象和窗口](../tactical-analysis/L3-analysis.md#t1-12) | `decision.effect` 观测变化（带单位的分项差） | [03b](chapters.md#u03b) [04f](chapters.md#u04f) [05i](chapters.md#u05i) |
| ↳ T1.12 | `decision.response_other` 对手反应（引用组） | [03c](chapters.md#u03c) [04f](chapters.md#u04f) |
| ↳ T1.12 | `decision.interference` 干扰与缺口（证据组） | [03b](chapters.md#u03b) [04f](chapters.md#u04f) |
| [T1.13 竞争解释 · 同一命题组](../tactical-analysis/L3-analysis.md#t1-13) | `decision.challenge` 竞争解释（34 引用组） | [01c](chapters.md#u01c) [04f](chapters.md#u04f) [05j](chapters.md#u05j) [06c](chapters.md#u06c) [07b](chapters.md#u07b) |
| ↳ T1.13 | `decision.need` 最小补证（对象、字段与窗口） | [01c](chapters.md#u01c) [04f](chapters.md#u04f) [06a](chapters.md#u06a) [06c](chapters.md#u06c) |
| [T1.14 重评信号 · 每条判断](../tactical-analysis/L3-analysis.md#t1-14) | `decision.recheck` 重评条件（谓词与66引用） | [04f](chapters.md#u04f) [05j](chapters.md#u05j) [06b](chapters.md#u06b) [07c](chapters.md#u07c) |
| ↳ T1.14 | `decision.impact` 重查范围（对象及问题集） | [04f](chapters.md#u04f) [06b](chapters.md#u06b) [07c](chapters.md#u07c) |

<a id="pX3"></a>
## X3 · L3

| 问题或步骤 | 直接读取的输出 | 报告去向 |
| --- | --- | --- |
| [X3.01 什么机制值得检验 · 候选](../tactical-analysis/L3-types.md#x3-01) | `point.families` 候选族（类型引用及依据） | [02c](chapters.md#u02c) [04b](chapters.md#u04b) |
| ↳ X3.01 | `point.contra` 排除或待核（条件组） | [04b](chapters.md#u04b) |
| [X3.02 本次要跑哪些问题 · 候选和模板](../tactical-analysis/L3-types.md#x3-02) | `point.plan` 分析路径（N21 引用） | [04b](chapters.md#u04b) |
| ↳ X3.02 | `point.unbound` 缺失能力（问题与原因） | [01a](chapters.md#u01a) [04b](chapters.md#u04b) |
| [X3.03 经济调配 · 是否发生实质换工](../tactical-analysis/L3-types.md#x3-03) | `labor.shift` 转岗（人员、前后岗位及时刻） | [05a](chapters.md#u05a) |
| [X3.04 经济调配 · 新岗交付是否抵消空档](../tactical-analysis/L3-types.md#x3-04) | `labor.delta` 转岗变化（交付差与人毫秒） | [05a](chapters.md#u05a) |
| [X3.05 扩张 · 新据点何时实际可用](../tactical-analysis/L3-types.md#x3-05) | `base.open` 据点里程碑（阶段与毫秒界） | [05b](chapters.md#u05b) |
| [X3.06 扩张 · 新增服务范围多大](../tactical-analysis/L3-types.md#x3-06) | `base.reach` 服务点变化（点集差与覆盖） | [05b](chapters.md#u05b) [05g](chapters.md#u05g) |
| [X3.07 建筑控制 · 工地在哪些时间暴露](../tactical-analysis/L3-types.md#x3-07) | `site.exposed` 施工暴露（区间集及毫秒） | [05g](chapters.md#u05g) |
| [X3.08 建筑控制 · 是否产生实际封锁](../tactical-analysis/L3-types.md#x3-08) | `site.denial` 封锁证据（时段、受阻对象与限制） | [05g](chapters.md#u05g) |
| [X3.09 军事行动 · 有多少兵力真正到场](../tactical-analysis/L3-types.md#x3-09) | `force.arrival` 到场与参战（代次集及时刻界） | [03b](chapters.md#u03b) [05d](chapters.md#u05d) [05g](chapters.md#u05g) |
| [X3.10 军事行动 · 撤出是否有路](../tactical-analysis/L3-types.md#x3-10) | `force.exit` 撤离（路线、窗口与实测状态） | [03c](chapters.md#u03c) [05d](chapters.md#u05d) |
| [X3.11 设施与生产 · 是否真正增加并行产能](../tactical-analysis/L3-types.md#x3-11) | `capacity.parallel` 新设施配合（交集毫秒与覆盖） | [05b](chapters.md#u05b) |
| [X3.12 设施与生产 · 能否转化为及时产出](../tactical-analysis/L3-types.md#x3-12) | `capacity.delivery` 兑现（产物、时限与阻塞项） | [03b](chapters.md#u03b) [05b](chapters.md#u05b) |
| [X3.13 侦察 · 新获得了什么信息](../tactical-analysis/L3-types.md#x3-13) | `scout.new` 情报变化（对象集与时刻） | [05f](chapters.md#u05f) |
| [X3.14 侦察 · 是否传达到可用方](../tactical-analysis/L3-types.md#x3-14) | `scout.delivered` 有效传达（接收方、内容与时窗） | [05f](chapters.md#u05f) |
| [X3.15 科技转型 · 何时真正解锁](../tactical-analysis/L3-types.md#x3-15) | `unlock.delta` 解锁（科技、有效时刻与动作差集） | [05c](chapters.md#u05c) |
| [X3.16 科技转型 · 是否落实到行动](../tactical-analysis/L3-types.md#x3-16) | `unlock.use` 转化（行动引用与分项投入） | [05c](chapters.md#u05c) |
| [X3.17 团队支援 · 求援与支援是否接上](../tactical-analysis/L3-types.md#x3-17) | `assist.link` 支援链（成员、延迟与达标状态） | [05i](chapters.md#u05i) |
| [X3.18 团队支援 · 原线付出了什么](../tactical-analysis/L3-types.md#x3-18) | `assist.trade` 取舍（同单位净量、恢复界与对照） | [05i](chapters.md#u05i) |
| [X3.19 未知或混合 · 缺什么才能命名](../tactical-analysis/L3-types.md#x3-19) | `point.novel` 待研究线索（机制、反例与补证） | [04b](chapters.md#u04b) |
| [X3.20 是否立点 · 候选归并组](../tactical-analysis/L3-types.md#x3-20) | `point.ids` 独立选择（36 引用组） | [02c](chapters.md#u02c) [04b](chapters.md#u04b) [07c](chapters.md#u07c) |
| ↳ X3.20 | `point.disposition` 候选去向（N18 与裁决依据） | [04b](chapters.md#u04b) [07a](chapters.md#u07a) |
| [X3.21 如何比较不同解释 · 点与命题](../tactical-analysis/L3-types.md#x3-21) | `point.claims` 分项判断（34 引用组） | [04f](chapters.md#u04f) [05j](chapters.md#u05j) [06c](chapters.md#u06c) |
| ↳ X3.21 | `point.gaps` 未决（命题及失效条件） | [04f](chapters.md#u04f) [05j](chapters.md#u05j) |
| [X3.22 复盘与取证谁先做 · 全体对象](../tactical-analysis/L3-types.md#x3-22) | `point.priority` 双排序（等级、同位组与理由） | [01c](chapters.md#u01c) [03a](chapters.md#u03a) |
| ↳ X3.22 | `point.backlog` 待办（范围与触发条件） | [01c](chapters.md#u01c) [03a](chapters.md#u03a) [07a](chapters.md#u07a) |

<a id="pL4"></a>
## L4

| 问题或步骤 | 直接读取的输出 | 报告去向 |
| --- | --- | --- |
| [L4.01 哪些点值得连边 · 同局点组](../tactical-analysis/L4.md#l4-01) | `combo.members` 独立成员（36 引用集） | [02c](chapters.md#u02c) |
| [L4.02 谁依赖谁 · 有向关系](../tactical-analysis/L4.md#l4-02) | `combo.edges` 作用关系（有向边及条件） | [02c](chapters.md#u02c) |
| ↳ L4.02 | `combo.breaks` 断链（原因与证据） | [03c](chapters.md#u03c) |
| [L4.03 共享投入会不会冲突 · 贡献池](../tactical-analysis/L4.md#l4-03) | `combo.shared` 共享投入（分类量与58引用） | [05d](chapters.md#u05d) [05i](chapters.md#u05i) |
| ↳ L4.03 | `combo.conflict` 冲突（时间与超额向量） | [03c](chapters.md#u03c) [05i](chapters.md#u05i) |
| [L4.04 共同目的有哪些解释 · 成员组](../tactical-analysis/L4.md#l4-04) | `combo.goals` 共同目标（34 引用组） | [02c](chapters.md#u02c) |
| ↳ L4.04 | `combo.against` 反证（65 引用集） | [02c](chapters.md#u02c) |

<a id="pL5"></a>
## L5

| 问题或步骤 | 直接读取的输出 | 报告去向 |
| --- | --- | --- |
| [L5.01 新一波还是旧任务延续 · 责任方](../tactical-analysis/L5.md#l5-01) | `wave.members` 逐波成员（36/37 引用组） | [02d](chapters.md#u02d) |
| ↳ L5.01 | `wave.anchors` 波界（时刻界及活动段） | [02d](chapters.md#u02d) |
| [L5.02 上一波与下一波之间怎样恢复 · 对手和区域](../tactical-analysis/L5.md#l5-02) | `wave.interval` 波间隔（有符号毫秒界） | [02d](chapters.md#u02d) |
| ↳ L5.02 | `wave.recovery` 恢复（起点、持续区间与缺口） | [02d](chapters.md#u02d) [03c](chapters.md#u03c) [05d](chapters.md#u05d) |
| [L5.03 总共投入和损失多少 · 波次与全链](../tactical-analysis/L5.md#l5-03) | `wave.outlay` 全链投入（分类量及58引用） | [02d](chapters.md#u02d) |
| ↳ L5.03 | `wave.people` 参与（代次并集与分段） | [02d](chapters.md#u02d) [05d](chapters.md#u05d) |
| [L5.04 目标延续、修正还是换线 · 相邻两波](../tactical-analysis/L5.md#l5-04) | `wave.continuity` 目标连续性（34 引用组） | [02d](chapters.md#u02d) [05h](chapters.md#u05h) |
| ↳ L5.04 | `wave.adjust` 调整（前后行动与反馈） | [02d](chapters.md#u02d) [05h](chapters.md#u05h) |
| [L5.05 在哪个条件停止 · 目标链](../tactical-analysis/L5.md#l5-05) | `wave.exit` 退出（条件与时刻界） | [02d](chapters.md#u02d) |
| ↳ L5.05 | `wave.unlinked` 未串联（引用和原因） | [02d](chapters.md#u02d) |

<a id="pL6"></a>
## L6

| 问题或步骤 | 直接读取的输出 | 报告去向 |
| --- | --- | --- |
| [L6.01 哪些时间需要解释 · 方和战线](../tactical-analysis/L6.md#l6-01) | `stage.axis` 阶段索引（27 引用与时窗） | [02a](chapters.md#u02a) [03d](chapters.md#u03d) |
| ↳ L6.01 | `stage.gaps` 未覆盖（时段与原因） | [01a](chapters.md#u01a) [02a](chapters.md#u02a) |
| [L6.02 阶段内承诺如何变化 · 分段和战线](../tactical-analysis/L6.md#l6-02) | `stage.commitment` 分段投入（按线及单位的向量） | [02b](chapters.md#u02b) |
| ↳ L6.02 | `stage.unexplained` 未解释变化（事实引用与原因） | [02b](chapters.md#u02b) [05h](chapters.md#u05h) |
| [L6.03 目标优先顺序如何 · 阶段](../tactical-analysis/L6.md#l6-03) | `stage.objectives` 目标序列（34 引用组） | [02b](chapters.md#u02b) [03d](chapters.md#u03d) [05h](chapters.md#u05h) |
| ↳ L6.03 | `stage.alternatives` 可行替代（33 引用集） | [02b](chapters.md#u02b) [03c](chapters.md#u03c) [05h](chapters.md#u05h) |
| [L6.04 主动转向还是被迫应对 · 变点](../tactical-analysis/L6.md#l6-04) | `stage.pivots` 转折（22/25/27 引用和界） | [01c](chapters.md#u01c) [03a](chapters.md#u03a) [03c](chapters.md#u03c) [06a](chapters.md#u06a) |
| ↳ L6.04 | `stage.pressure` 竞争解释（34 引用组及反证） | [02d](chapters.md#u02d) [03a](chapters.md#u03a) |
| [L6.05 哪些结论可以向上交付 · 路线](../tactical-analysis/L6.md#l6-05) | `stage.ids` 阶段路线（39 引用组） | [03d](chapters.md#u03d) |
| ↳ L6.05 | `stage.audit` 阶段去向（集合与覆盖） | [02a](chapters.md#u02a) [03d](chapters.md#u03d) [05j](chapters.md#u05j) [07c](chapters.md#u07c) |

<a id="pL7"></a>
## L7

| 问题或步骤 | 直接读取的输出 | 报告去向 |
| --- | --- | --- |
| [L7.01 目标如何连接 · 主体与胜利条件](../tactical-analysis/L7.md#l7-01) | `route.paths` 路线候选（阶段序列与条件） | [03d](chapters.md#u03d) [05h](chapters.md#u05h) |
| ↳ L7.01 | `route.gaps` 断裂（时段与证据需求） | [01a](chapters.md#u01a) [03d](chapters.md#u03d) [07a](chapters.md#u07a) |
| [L7.02 对手怎样抵消 · 双方分线](../tactical-analysis/L7.md#l7-02) | `route.opposition` 对手行动（39 引用及抵消边） | [01c](chapters.md#u01c) [03c](chapters.md#u03c) [03d](chapters.md#u03d) [05h](chapters.md#u05h) |
| ↳ L7.02 | `route.limits` 不可比较（界与原因） | [03c](chapters.md#u03c) [03d](chapters.md#u03d) [06c](chapters.md#u06c) |
| [L7.03 哪条路线更有支持 · 竞争解释组](../tactical-analysis/L7.md#l7-03) | `route.claims` 全局判断（34 引用组） | [01b](chapters.md#u01b) [03d](chapters.md#u03d) |
| ↳ L7.03 | `route.challenge` 反向假设（条件及证据） | [01b](chapters.md#u01b) [03d](chapters.md#u03d) [05h](chapters.md#u05h) |
| [L7.04 哪些解释已锁定 · 主体和截止](../tactical-analysis/L7.md#l7-04) | `route.ids` 全局路线（40 引用组） | [07c](chapters.md#u07c) |
| ↳ L7.04 | `route.lock` 揭晓前冻结（范围、版本与摘要） | [01b](chapters.md#u01b) [03d](chapters.md#u03d) [07b](chapters.md#u07b) [07c](chapters.md#u07c) |
| [L7.05 赛果兑现了哪些预期 · 独立事后判断](../tactical-analysis/L7.md#l7-05) | `route.check` 赛后对照（34 与 28 引用） | [01b](chapters.md#u01b) [07c](chapters.md#u07c) |
| ↳ L7.05 | `route.unsettled` 未能对照项（字段与原因） | [01b](chapters.md#u01b) [07c](chapters.md#u07c) |
