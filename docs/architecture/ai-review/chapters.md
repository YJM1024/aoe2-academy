# 比赛复盘报告 · 逐章取数与分析方法

[交付入口](README.md) · [反查每个键的类型和用途](sources.md) · [执行与改判](execution.md) · [样例](sample.md)

每个分析单元对应一个具体的复盘问题。M 的输出支撑计量，L 的输出支撑选择和路线解释。下表列**直接读取**的层，点击问题可核对原始输入、计算和拒绝条件。L3 包含发现、T1 公共问题和 X3 路由及分族。已有的跨层推导沿原计划追溯，报告生成阶段复用经核实的战术结果。

| 章 | 比赛层 | 战术层 | 报告样例 |
| --- | --- | --- | --- |
| [01　比赛概况](#ch01) | M0、M1、M6、M7 | L2、L3、L6、L7 | [对应章节](sample.md#s1) |
| [02　比赛进程与双方战略](#ch02) | M2、M3、M4、M5、M6 | L1、L2、L3、L4、L5、L6 | [对应章节](sample.md#s2) |
| [03　关键战术与局势变化](#ch03) | M0、M1、M2、M3、M4、M5、M6 | L1、L3、L4、L5、L6、L7 | [对应章节](sample.md#s3) |
| [04　决策分析与替代方案](#ch04) | M0、M1、M2、M3、M4、M5、M6 | L0、L1、L3 | [对应章节](sample.md#s4) |
| [05　分项表现评估](#ch05) | M0、M2、M3、M4、M6 | L0、L1、L3、L4、L5、L6、L7 | [对应章节](sample.md#s5) |
| [06　策略优化与后续验证](#ch06) | M0、M3、M6 | L3、L6、L7 | [对应章节](sample.md#s6) |
| [附录　证据与补充分析](#ch07) | M0、M1、M3、M5、M7 | L0、L2、L3、L6、L7 | [对应章节](sample.md#s7) |

## 读表约定

1. 每项先按对局、21、35、64、主体代次、观察者、用途、知识截止与分析窗分组。没有 35 时仅开放事实分支。各问题的键是分支并集，逐句以实际依赖为准。例如 03b 讲弓手首次伤害需要身份、到场和伤害，讲停采才追加资源证据。没有独立对照就不做差。
2. E0 先核同版复用。程序栏的数值、定位、时序由 E1 算，准入、冲突和退回由 E2 管。E3、E4 所列工作先查上游合格判断，按缺少的语义问题申请，不能按小节重复付费。E5 另作独立核查。纯程序段落仍须按原约束引用上游语义回执。
3. 时刻保留游戏毫秒，展示可换算为秒。持续段默认左闭右开，窗口端点、截止等号和误差依原题。重复日志按根和代次消歧，同一主体取区间并长，多主体工作量才可累加。对比同时报方向、单位、有效窗与缺口。无合法分母不出比例，查不到不写零。
4. 证据层次从原观测、程序计算、条件解释到假设推演逐项标注。假设不能回填事实。候选、反证和未决的完整集合另可查。每句按最弱必要证据收窄，摘要不得升级。问题编号是本报告目录号。
5. L3 分族按 X3.01–02 先核实命中条件与反证，多族并行且共用同一选择。劳力调配见 05a，据点与产能见 05b，科技见 05c，兵力见 05d，侦察见 05f，建筑控制见 05g，协作见 05i。X3.19 未命名保留通用问题与欠项，X3.20–22 管归并、结论和排序。


<a id="ch01"></a>
## 01　比赛概况

先核对局身份和阅读权限。结果、赛后评价和建议分开准入，赛果不进入 01c 的事前排序。

<a id="u01a"></a>
### 01a　背景和交付状态　·　每局、每席、每轨

- **比赛**　[M0.02 是否同局 · 来源对](../match-analysis/M0.md#q02) `match.identity` `match.source_set`　[M0.04 有哪些席位与阵营 · 每局](../match-analysis/M0.md#q04) `match.roster` `match.sides`　[M0.03 能用哪些规则 · 每局](../match-analysis/M0.md#q03) `match.ruleset` `match.build_state`　[M0.08 哪些分析可执行 · 方法与视角](../match-analysis/M0.md#q08) `match.view` `match.capability`　[M0.06 是否可以对时 · 每轨](../match-analysis/M0.md#q06) `track.clock`　[M0.07 可用范围有多大 · 每轨每字段](../match-analysis/M0.md#q07) `track.coverage` `track.gaps`　[M0.09 游戏从何时起算 · 实局](../match-analysis/M0.md#q09) `track.observed_bounds`
- **战术**　[L2.05 是否全量完成 · 原始清单](../tactical-analysis/L2.md#l2-05) `motif.coverage` `motif.debt`　[X3.02 本次要跑哪些问题 · 候选和模板](../tactical-analysis/L3-types.md#x3-02) `point.unbound`　[L6.01 哪些时间需要解释 · 方和战线](../tactical-analysis/L6.md#l6-01) `stage.gaps`　[L7.01 目标如何连接 · 主体与胜利条件](../tactical-analysis/L7.md#l7-01) `route.gaps`
- **程序**　先核对局、修订、用途和观察方。逐席合并可见时段、计算总长，列出已评与欠项，背景取既有地图和文明引用。
- **语义与裁决**　纯程序。E2 选择完整、部分或拒配的固定说明。
- **输出与限制**　页眉注明分析范围和限制。缺少战术分析版本时仅列比赛事实与未评范围，标为部分复盘。

<a id="u01b"></a>
### 01b　结算与胜负解释　·　每个终局通道、每方路线

- **比赛**　[M1.08 能否作为里程碑 · 科技或系统事件](../match-analysis/M1.md#q08) `event.end_signal` `event.exit`　[M7.05 局内胜负如何 · 逐方](../match-analysis/M7.md#q05) `outcome.game` `outcome.game_cause`　[M7.06 裁定改变了什么 · 赛事通道](../match-analysis/M7.md#q06) `outcome.ruling`　[M7.07 名次与结果是否相容 · 通道及主体](../match-analysis/M7.md#q07) `outcome.conflicts`　[M7.03 实际打了多久 · 实局](../match-analysis/M7.md#q03) `outcome.duration_ms`　[M7.02 何时结束 · 游戏内](../match-analysis/M7.md#q02) `outcome.last_seen`　[M7.09 可以揭晓什么 · 通道和字段](../match-analysis/M7.md#q09) `outcome.status` `outcome.reveal`
- **战术**　[L7.04 哪些解释已锁定 · 主体和截止](../tactical-analysis/L7.md#l7-04) `route.lock`　[L7.03 哪条路线更有支持 · 竞争解释组](../tactical-analysis/L7.md#l7-03) `route.claims` `route.challenge`　[L7.05 赛果兑现了哪些预期 · 独立事后判断](../tactical-analysis/L7.md#l7-05) `route.check` `route.unsettled`
- **程序**　先封存 03d 的过程解释，再核局内与赛事通道是否可读。结束时刻须有独立依据。
- **语义与裁决**　E3 只概括已锁定路线和独立赛后对照。E4 只审会改变主因排序的实质争议。
- **输出与限制**　分别列出赛果、主要因素及其他解释。揭晓结果前未锁定过程判断时，不评价战略目标的兑现程度。终局未知时只标注记录截止时刻。

<a id="u01c"></a>
### 01c　关键时段与主要优化项　·　整局候选、指定一方

- **比赛**　[M6.04 可否相互比较 · 两方](../match-analysis/M6.md#q04) `phase.common`　[M6.06 何时出现稳定变化 · 指标时间序列](../match-analysis/M6.md#q06) `phase.change_bound` `phase.confirmed_ms`　[M6.07 有哪些同期事实和干扰 · 变点附近](../match-analysis/M6.md#q07) `phase.interference`
- **战术**　[X3.22 复盘与取证谁先做 · 全体对象](../tactical-analysis/L3-types.md#x3-22) `point.priority` `point.backlog`　[L6.04 主动转向还是被迫应对 · 变点](../tactical-analysis/L6.md#l6-04) `stage.pivots`　[L7.02 对手怎样抵消 · 双方分线](../tactical-analysis/L7.md#l7-02) `route.opposition`　[T1.13 竞争解释 · 同一命题组](../tactical-analysis/L3-analysis.md#t1-13) `decision.challenge` `decision.need`
- **程序**　从 03a 排序和 04–06 已核段落取原判断号，正文按同一承诺去重，关键时段从最早可辨信号开始。
- **语义与裁决**　E3 可压缩成一段，禁止引入正文没有的新因果或数字。
- **输出与限制**　概述双方策略，定位一个关键时点并列明一项可验证的调整。缺少明确建议时列出最可能改变判断的待查证据。

<a id="ch02"></a>
## 02　比赛进程与双方战略

先有分方覆盖才能比较。02b、02c、02d 各自验证投入、独立配合、新承诺，缺后两者仍可写阶段投入。

<a id="u02a"></a>
### 02a　建立双方时间线　·　各方阶段和各战线

- **比赛**　[M6.01 按什么切段 · 方与战线](../match-analysis/M6.md#q01) `phase.anchors` `phase.uncertain`　[M6.02 各自经历哪些阶段 · 单方](../match-analysis/M6.md#q02) `phase.spans` `phase.labels` `phase.gaps`　[M6.04 可否相互比较 · 两方](../match-analysis/M6.md#q04) `phase.common` `phase.excluded`　[M6.03 段内量怎样变化 · 段和域](../match-analysis/M6.md#q03) `phase.measures`　[M2.03 哪些时间可用 · 每项读数](../match-analysis/M2.md#q03) `obs.valid`　[M3.01 M01 基础比赛信息 · 基 · 实局和轨](../match-analysis/M3.md#q01) `sample.coverage`
- **战术**　[L6.01 哪些时间需要解释 · 方和战线](../tactical-analysis/L6.md#l6-01) `stage.axis` `stage.gaps`　[L6.05 哪些结论可以向上交付 · 路线](../tactical-analysis/L6.md#l6-05) `stage.audit`
- **程序**　先分方核总窗减有效并集，再以双方区间交给比较窗。无点段也保留实际统计。
- **语义与裁决**　纯程序。E1 对齐，E2 标不可比。
- **输出与限制**　时间线保留观测空档。阶段边界不明确时显示范围，双方可采用不同的阶段名称。

<a id="u02b"></a>
### 02b　识别阶段投入与战略取舍　·　每阶段、每方、每种资源

- **比赛**　[M3.03 M02 经济 · 基 · 资源分账](../match-analysis/M3.md#q03) `stock.flows` `stock.residual`　[M3.04 M02 经济 · 行 · 工人组](../match-analysis/M3.md#q04) `effort.worker_ms`　[M3.07 M04 生产 · 行 · 设施和产品](../match-analysis/M3.md#q07) `prod.completed`　[M3.10 M07 军事 · 基 · 方、兵种、区域](../match-analysis/M3.md#q10) `army.ready`　[M3.09 M06 科技 · 行 · 席位、科技、研究次数](../match-analysis/M3.md#q09) `tech.effect_ms`　[M3.21 M15 局势变化 · 行 · 双方共同窗](../match-analysis/M3.md#q21) `balance.capacity`　[M6.03 段内量怎样变化 · 段和域](../match-analysis/M6.md#q03) `phase.changes`　[M6.05 谁在何项领先 · 指标和方向](../match-analysis/M6.md#q05) `phase.diff`
- **战术**　[L1.03 实际占用什么 · 贡献者](../tactical-analysis/L1.md#l1-03) `act.inputs`　[L6.02 阶段内承诺如何变化 · 分段和战线](../tactical-analysis/L6.md#l6-02) `stage.commitment` `stage.unexplained`　[L6.03 目标优先顺序如何 · 阶段](../tactical-analysis/L6.md#l6-03) `stage.objectives` `stage.alternatives`
- **程序**　已归属本线实付除以该方该资源同窗全部已核实付，未分配单列。对照队列、科技、到场和下一段续投。
- **语义与裁决**　E3 比较两个可检验目标及代价，解释各方主动性。不得仅凭库存推算净投入。
- **输出与限制**　阶段目标、实际投入、反向证据。分母不完整时仅报告已知绝对量，不计算全局占比。

<a id="u02c"></a>
### 02c　战术与应对　·　结构、承诺和对方响应

- **比赛**　[M4.07 产出归给谁 · 工程或批次](../match-analysis/M4.md#q07) `action.root` `action.products`　[M5.02 顺序 · 有向成员对](../match-analysis/M5.md#q02) `pattern.order`　[M5.17 哪些未进入结构 · 分片和规则](../match-analysis/M5.md#q17) `pattern.hits` `pattern.residual` `pattern.unscanned`　[M5.03 并行 · 两个不同设施](../match-analysis/M5.md#q03) `pattern.overlap_ms`　[M5.10 转移 · 主体和区域](../match-analysis/M5.md#q10) `pattern.transfer`
- **战术**　[L2.02 关系能否复现 · 成员组](../tactical-analysis/L2.md#l2-02) `motif.relations`　[L2.04 该追问什么 · 每个实例](../tactical-analysis/L2.md#l2-04) `motif.read`　[L2.01 哪些实例应处理 · 模式修订](../tactical-analysis/L2.md#l2-01) `motif.remainder`　[L3.02 谁能独立选择什么 · 每条线索](../tactical-analysis/L3.md#l3-02) `lead.members`　[X3.20 是否立点 · 候选归并组](../tactical-analysis/L3-types.md#x3-20) `point.ids`　[X3.01 什么机制值得检验 · 候选](../tactical-analysis/L3-types.md#x3-01) `point.families`　[L4.01 哪些点值得连边 · 同局点组](../tactical-analysis/L4.md#l4-01) `combo.members`　[L4.02 谁依赖谁 · 有向关系](../tactical-analysis/L4.md#l4-02) `combo.edges`　[L4.04 共同目的有哪些解释 · 成员组](../tactical-analysis/L4.md#l4-04) `combo.goals` `combo.against`
- **程序**　按代次和任务根复原成员，独立选择才可组成组合。作用窗求交，查实际反馈，关联另一方的响应根。
- **语义与裁决**　E3 解释协作、牵制或巧合，竞争目标并列。
- **输出与限制**　对照攻防行动。仅有时间重合证据时标为共现，未命名活动仍须记录归属或未分类状态。

<a id="u02d"></a>
### 02d　续投、恢复与调整　·　投入波次、战线与退出

- **比赛**　[M4.04 任务如何结束 · 每任务](../match-analysis/M4.md#q04) `action.previous`　[M4.09 改令是否生效 · 前后任务对](../match-analysis/M4.md#q09) `action.switch_ms`　[M5.05 重复 · 同类任务组](../match-analysis/M5.md#q05) `pattern.repeat_count`　[M3.14 M10 地图资源 · 行 · 点位和可达区](../match-analysis/M3.md#q14) `resource.stops`　[M3.29 M10 地图资源 · 行 · 双方和区域](../match-analysis/M3.md#q29) `zone.breaks`　[M6.07 有哪些同期事实和干扰 · 变点附近](../match-analysis/M6.md#q07) `phase.line_lag` `phase.interference`
- **战术**　[L5.01 新一波还是旧任务延续 · 责任方](../tactical-analysis/L5.md#l5-01) `wave.members` `wave.anchors`　[L5.02 上一波与下一波之间怎样恢复 · 对手和区域](../tactical-analysis/L5.md#l5-02) `wave.interval` `wave.recovery`　[L5.03 总共投入和损失多少 · 波次与全链](../tactical-analysis/L5.md#l5-03) `wave.outlay` `wave.people`　[L5.04 目标延续、修正还是换线 · 相邻两波](../tactical-analysis/L5.md#l5-04) `wave.continuity` `wave.adjust`　[L5.05 在哪个条件停止 · 目标链](../tactical-analysis/L5.md#l5-05) `wave.exit` `wave.unlinked`　[L6.04 主动转向还是被迫应对 · 变点](../tactical-analysis/L6.md#l6-04) `stage.pressure`
- **程序**　按新承诺区分续投与重传。合计独立支出，人员取代次并集。只有连续恢复证据才量恢复时长。
- **语义与裁决**　E3 比较目标延续、改线和被迫撤回，说明对方如何抵消。
- **输出与限制**　波次关系、断点与退出。缺少恢复证据时只报告两次活动的时间差。

<a id="ch03"></a>
## 03　关键战术与局势变化

变化只产生候选。链条有身份，作用有持续，跨段有反方验证才逐级扩大表述范围。

<a id="u03a"></a>
### 03a　变化时点与事件筛选　·　各方阶段、候选组、空窗

- **比赛**　[M3.22 M16 异常与机会 · 基 · 序列和触发器](../match-analysis/M3.md#q22) `anomaly.changes` `anomaly.codes`　[M6.06 何时出现稳定变化 · 指标时间序列](../match-analysis/M6.md#q06) `phase.candidates` `phase.confirmed_ms`　[M6.05 谁在何项领先 · 指标和方向](../match-analysis/M6.md#q05) `phase.direction`　[M6.02 各自经历哪些阶段 · 单方](../match-analysis/M6.md#q02) `phase.gaps`　[M3.23 M16 异常与机会 · 行 · 主体和规则机会](../match-analysis/M3.md#q23) `opportunity.windows`　[M5.16 缺失 · 一次合格机会](../match-analysis/M5.md#q16) `pattern.absent` `pattern.search`
- **战术**　[L3.01 从哪里找 · 输入与空窗](../tactical-analysis/L3.md#l3-01) `lead.sources`　[L3.06 哪些发现可能相同 · 候选对](../tactical-analysis/L3.md#l3-06) `lead.pairs` `lead.split`　[X3.22 复盘与取证谁先做 · 全体对象](../tactical-analysis/L3-types.md#x3-22) `point.priority` `point.backlog`　[L6.04 主动转向还是被迫应对 · 变点](../tactical-analysis/L6.md#l6-04) `stage.pivots` `stage.pressure`
- **程序**　用原比较窗的变化界找候选，再核整段有效性、独立性和下一段持续。两张排序表按执行设计生成。
- **语义与裁决**　E2 排序。E3 只能解释入选与落选理由，不能改次序、分母或隐藏低分项。
- **输出与限制**　关键事件与优先查证事项分列。单个峰值仅作线索。

<a id="u03b"></a>
### 03b　优势的形成与实际作用　·　同代设施、单位和目标

- **比赛**　[M1.03 谁对谁 · 角色位](../match-analysis/M1.md#q03) `event.actors`　[M2.02 对象是否延续 · 每个原号](../match-analysis/M2.md#q02) `obj.generation`　[M4.07 产出归给谁 · 工程或批次](../match-analysis/M4.md#q07) `action.products`　[M3.08 M05 建筑 · 行 · 工程代次和建造方](../match-analysis/M3.md#q08) `build.elapsed_ms`　[M3.07 M04 生产 · 行 · 设施和产品](../match-analysis/M3.md#q07) `prod.completed`　[M3.27 M04 生产 · 行 · 任务和设施](../match-analysis/M3.md#q27) `prod.first_ms` `prod.first_seen`　[M3.10 M07 军事 · 基 · 方、兵种、区域](../match-analysis/M3.md#q10) `army.ready`　[M3.11 M08 交战 · 行 · 接触组和阵营](../match-analysis/M3.md#q11) `fight.engaged` `fight.damage`　[M3.14 M10 地图资源 · 行 · 点位和可达区](../match-analysis/M3.md#q14) `resource.stops`
- **战术**　[L1.01 谁承担选择 · 任务链](../tactical-analysis/L1.md#l1-01) `act.chain`　[L1.02 尝试走到哪一步 · 每任务](../tactical-analysis/L1.md#l1-02) `act.terminal`　[X3.12 设施与生产 · 能否转化为及时产出](../tactical-analysis/L3-types.md#x3-12) `capacity.delivery`　[X3.09 军事行动 · 有多少兵力真正到场](../tactical-analysis/L3-types.md#x3-09) `force.arrival`　[T1.11 执行偏差 · 每个承诺](../tactical-analysis/L3-analysis.md#t1-11) `decision.attainment`　[T1.12 实测后果 · 作用对象和窗口](../tactical-analysis/L3-analysis.md#t1-12) `decision.effect` `decision.interference`
- **程序**　依次核设施可用、独立产出、到场、作用和目标变化，每边验主体、先后和身份。相邻里程碑相减，缺边后只可列独立事实。
- **语义与裁决**　E3 比较哪一环解释差距，保留其他作用者。
- **输出与限制**　列明已核实的环节及第一个证据缺口。训练记录不能证明单位已产出，局部伤害也不能证明采集已中断。

<a id="u03c"></a>
### 03c　检验转折与替代解释　·　变点前、作用期、恢复期

- **比赛**　[M3.13 M09 空间 · 基 · 起终点和移动类型](../match-analysis/M3.md#q13) `space.reachable` `space.travel_bound`　[M3.29 M10 地图资源 · 行 · 双方和区域](../match-analysis/M3.md#q29) `zone.control` `zone.unknown`　[M6.07 有哪些同期事实和干扰 · 变点附近](../match-analysis/M6.md#q07) `phase.context` `phase.interference`　[M6.05 谁在何项领先 · 指标和方向](../match-analysis/M6.md#q05) `phase.diff`
- **战术**　[L4.02 谁依赖谁 · 有向关系](../tactical-analysis/L4.md#l4-02) `combo.breaks`　[L4.03 共享投入会不会冲突 · 贡献池](../tactical-analysis/L4.md#l4-03) `combo.conflict`　[X3.10 军事行动 · 撤出是否有路](../tactical-analysis/L3-types.md#x3-10) `force.exit`　[L5.02 上一波与下一波之间怎样恢复 · 对手和区域](../tactical-analysis/L5.md#l5-02) `wave.recovery`　[T1.12 实测后果 · 作用对象和窗口](../tactical-analysis/L3-analysis.md#t1-12) `decision.response_other`　[L6.03 目标优先顺序如何 · 阶段](../tactical-analysis/L6.md#l6-03) `stage.alternatives`　[L6.04 主动转向还是被迫应对 · 变点](../tactical-analysis/L6.md#l6-04) `stage.pivots`　[L7.02 对手怎样抵消 · 双方分线](../tactical-analysis/L7.md#l7-02) `route.opposition` `route.limits`
- **程序**　同目标对照路径、可用兵力与恢复，固定其他已知条件只替换一条边，查可行集或到场先后是否翻转。
- **语义与裁决**　E3 逐项列主解释、独立替代、反证和局限。E4 按条件审重要分歧。
- **输出与限制**　局部得失或阶段转折。没有持续作用只能称局部，假设路径与实走分列。

<a id="u03d"></a>
### 03d　全局路线与反证　·　各参赛方全时轴，不含赛果

- **比赛**　[M0.03 能用哪些规则 · 每局](../match-analysis/M0.md#q03) `match.ruleset`　[M0.04 有哪些席位与阵营 · 每局](../match-analysis/M0.md#q04) `match.sides`　[M6.02 各自经历哪些阶段 · 单方](../match-analysis/M6.md#q02) `phase.spans` `phase.gaps`　[M6.04 可否相互比较 · 两方](../match-analysis/M6.md#q04) `phase.common`　[M3.21 M15 局势变化 · 行 · 双方共同窗](../match-analysis/M3.md#q21) `balance.force` `balance.stock`　[M6.07 有哪些同期事实和干扰 · 变点附近](../match-analysis/M6.md#q07) `phase.line_lag`
- **战术**　[L6.05 哪些结论可以向上交付 · 路线](../tactical-analysis/L6.md#l6-05) `stage.ids` `stage.audit`　[L6.01 哪些时间需要解释 · 方和战线](../tactical-analysis/L6.md#l6-01) `stage.axis`　[L6.03 目标优先顺序如何 · 阶段](../tactical-analysis/L6.md#l6-03) `stage.objectives`　[L7.01 目标如何连接 · 主体与胜利条件](../tactical-analysis/L7.md#l7-01) `route.paths` `route.gaps`　[L7.02 对手怎样抵消 · 双方分线](../tactical-analysis/L7.md#l7-02) `route.opposition` `route.limits`　[L7.03 哪条路线更有支持 · 竞争解释组](../tactical-analysis/L7.md#l7-03) `route.claims` `route.challenge`　[L7.04 哪些解释已锁定 · 主体和截止](../tactical-analysis/L7.md#l7-04) `route.lock`
- **程序**　逐段核目标、投入、对方抵消和到下一阶段的边。断点、空段和反向路线均列入锁定清单。
- **语义与裁决**　需独立 L7 全局比较回执，先复用合格结果。新做时 E3 比较，重要争议有权才 E4。E1 冻结。
- **输出与限制**　分别说明双方的全局判断及依据较弱的环节。缺少合格的全局分析回执时仅列比赛过程，局部评价不能替代全局判断。

<a id="ch04"></a>
## 04　决策分析与替代方案

04a–d 只读截止内可见前缀，先签出可行性与预期。04e、04f 解封实际动作、干扰和效果。

<a id="u04a"></a>
### 04a　各方获悉信息的时间　·　每个信号、观察方与决策锚

- **比赛**　[M1.01 这行能否定位 · 原记录](../match-analysis/M1.md#q01) `event.locator` `event.time_ms` `event.time_error`　[M1.05 同刻能否排序 · 事件对](../match-analysis/M1.md#q05) `event.order` `event.order_basis`　[M2.02 对象是否延续 · 每个原号](../match-analysis/M2.md#q02) `obj.owner` `obj.generation`　[M2.12 谁实际获知 · 观察者和格](../match-analysis/M2.md#q12) `vision.objects` `vision.receipts`　[M2.14 失视后还知道什么 · 观察者和代次](../match-analysis/M2.md#q14) `vision.memory_last`　[M3.15 M11 视野侦察 · 基 · 观察者和目标](../match-analysis/M3.md#q15) `sight.age_ms`
- **战术**　[L0.01 能否定位 · 原事件](../tactical-analysis/L0.md#l0-01) `cue.source`　[L0.02 涉及谁和哪里 · 角色](../tactical-analysis/L0.md#l0-02) `cue.roles` `cue.location`　[L0.03 何时能知道 · 观察者](../tactical-analysis/L0.md#l0-03) `cue.known` `cue.channel` `cue.blind`　[L0.04 哪些刺激可触发 · 事件组](../tactical-analysis/L0.md#l0-04) `cue.order`　[L3.03 决策前可以知道什么 · 视角与截止](../tactical-analysis/L3.md#l3-03) `lead.context`　[L3.04 是不是同一次机会 · 独立信号](../tactical-analysis/L3.md#l3-04) `lead.signal`　[T1.01 触发 · 观察者与独立信号](../tactical-analysis/L3-analysis.md#t1-01) `decision.triggers` `decision.aware_ms`　[T1.03 当时信息 · 每个事实](../tactical-analysis/L3-analysis.md#t1-03) `decision.info` `decision.uncertain`
- **程序**　按可证先后把本人可知记录投影到截止。同刻无序、过期和未送达排除。
- **语义与裁决**　信息快照由程序生成。模型不得推测缺失的视野记录。
- **输出与限制**　区分决策时可用和不可用的信息。未获准查看决策前记录时，仅陈述授权范围内的赛后事实。

<a id="u04b"></a>
### 04b　独立决策机会的识别　·　每个独立机会、问题和责任方

- **比赛**　[M4.02 证据属于哪次任务 · 主体和槽位](../match-analysis/M4.md#q02) `action.id`　[M4.07 产出归给谁 · 工程或批次](../match-analysis/M4.md#q07) `action.root`　[M4.01 能否识别动作 · 事件或读数](../match-analysis/M4.md#q01) `action.actor` `action.target`　[M4.04 任务如何结束 · 每任务](../match-analysis/M4.md#q04) `action.previous`　[M5.01 哪些成员可比较 · 模式和角色](../match-analysis/M5.md#q01) `pattern.scope`　[M5.17 哪些未进入结构 · 分片和规则](../match-analysis/M5.md#q17) `pattern.residual`
- **战术**　[L3.02 谁能独立选择什么 · 每条线索](../tactical-analysis/L3.md#l3-02) `lead.question` `lead.record`　[L3.04 是不是同一次机会 · 独立信号](../tactical-analysis/L3.md#l3-04) `lead.opportunity`　[L3.05 有哪些备选 · 同父快照](../tactical-analysis/L3.md#l3-05) `lead.options` `lead.limits`　[L3.06 哪些发现可能相同 · 候选对](../tactical-analysis/L3.md#l3-06) `lead.pairs` `lead.split`　[X3.01 什么机制值得检验 · 候选](../tactical-analysis/L3-types.md#x3-01) `point.families` `point.contra`　[X3.02 本次要跑哪些问题 · 候选和模板](../tactical-analysis/L3-types.md#x3-02) `point.plan` `point.unbound`　[X3.19 未知或混合 · 缺什么才能命名](../tactical-analysis/L3-types.md#x3-19) `point.novel`　[X3.20 是否立点 · 候选归并组](../tactical-analysis/L3-types.md#x3-20) `point.ids` `point.disposition`　[T1.02 目标 · 一条可推翻解释](../tactical-analysis/L3-analysis.md#t1-02) `decision.goals` `decision.discriminators`
- **程序**　把同一机会下同一实际承诺合并，多条发现线索保留。并列启用适用子型，另存没有命名的候选。
- **语义与裁决**　E3 可提竞争目的，E2 核立点、否决、合并与适用分支。
- **输出与限制**　决策问题、独立选项和解释分歧。新标签不增加选择次数。

<a id="u04c"></a>
### 04c　方案可行时段计算　·　同一父快照的各选项、各支付池

- **比赛**　[M2.04 库存如何 · 席位和资源](../match-analysis/M2.md#q04) `state.stock`　[M2.11 资源点与交付如何 · 对象和账项](../match-analysis/M2.md#q11) `state.ledger`　[M2.09 承担哪项任务 · 代次和槽](../match-analysis/M2.md#q09) `job.queue`　[M3.05 M03 人口 · 基 · 席位](../match-analysis/M3.md#q05) `pop.free`　[M3.13 M09 空间 · 基 · 起终点和移动类型](../match-analysis/M3.md#q13) `space.reachable` `space.travel_bound`　[M3.14 M10 地图资源 · 行 · 点位和可达区](../match-analysis/M3.md#q14) `resource.options`　[M0.06 是否可以对时 · 每轨](../match-analysis/M0.md#q06) `track.error_ms`
- **战术**　[L3.04 是不是同一次机会 · 独立信号](../tactical-analysis/L3.md#l3-04) `lead.horizon`　[T1.04 承诺约束 · 每个所有者和资源池](../tactical-analysis/L3-analysis.md#t1-04) `decision.free` `decision.locks` `decision.conflicts`　[T1.05 截止 · 目标和备选路径](../tactical-analysis/L3-analysis.md#t1-05) `decision.deadline` `decision.duration` `decision.latest`　[T1.06 选项 · 同一机会下每项 33](../tactical-analysis/L3-analysis.md#t1-06) `decision.ready_ms` `decision.windows` `decision.slack_ms` `decision.options`
- **程序**　截止必须来自当时可知的目标条件。逐池扣未入账预留，串联工序相加、并行取最长必要路径，逐项核窗口和资源。
- **语义与裁决**　纯程序算界并裁决可行、排除、待核。E3 不得增加不存在的路线。
- **输出与限制**　逐项列出最早和最晚启动时刻、时间余量及限制。无明确期限时仅列条件和成本，不判断能否按时完成。

<a id="u04d"></a>
### 04d　决策时的预期收益与风险　·　同一目标的可行方案

- **比赛**　[M3.02 M02 经济 · 基 · 席位和资源](../match-analysis/M3.md#q02) `stock.at`　[M2.11 资源点与交付如何 · 对象和账项](../match-analysis/M2.md#q11) `state.ledger`　[M2.09 承担哪项任务 · 代次和槽](../match-analysis/M2.md#q09) `job.slot`　[M3.10 M07 军事 · 基 · 方、兵种、区域](../match-analysis/M3.md#q10) `army.ready`　[M3.28 M09 空间 · 基 · 作用方和区域](../match-analysis/M3.md#q28) `space.threat`　[M3.14 M10 地图资源 · 行 · 点位和可达区](../match-analysis/M3.md#q14) `resource.remaining`
- **战术**　[T1.02 目标 · 一条可推翻解释](../tactical-analysis/L3-analysis.md#t1-02) `decision.goals` `decision.discriminators`　[T1.06 选项 · 同一机会下每项 33](../tactical-analysis/L3-analysis.md#t1-06) `decision.options`　[T1.08 预期 · 假设与选项](../tactical-analysis/L3-analysis.md#t1-08) `decision.forecast` `decision.test`　[T1.10 风险与可逆性 · 每个分支](../tactical-analysis/L3-analysis.md#t1-10) `decision.exposure` `decision.irreversible` `decision.loss_bound`
- **程序**　冻结各路线预期、条件支出、独占任务和目标，先核可行再比较同口径收益、风险及退出。实际扣账留到 04e。
- **语义与裁决**　E3 写取舍，须列另一方案在哪种条件更好。重大分歧可申请 E4 或独立核查。
- **输出与限制**　列明选择评价及可推翻条件。目标不明时按可能目标分别评估，不以赛果倒推选择优劣。

<a id="u04e"></a>
### 04e　执行进度与偏差　·　承诺根、参与者和任务段

- **比赛**　[M4.03 何时确认和开工 · 每任务](../match-analysis/M4.md#q03) `action.order_ms` `action.accept_ms` `action.start_ms`　[M4.05 实际持续多久 · 任务分段](../match-analysis/M4.md#q05) `action.active` `action.pauses` `action.unseen`　[M4.04 任务如何结束 · 每任务](../match-analysis/M4.md#q04) `action.outcome` `action.end_ms` `action.reason`　[M4.02 证据属于哪次任务 · 主体和槽位](../match-analysis/M4.md#q02) `action.links`　[M4.07 产出归给谁 · 工程或批次](../match-analysis/M4.md#q07) `action.participants`　[M3.04 M02 经济 · 行 · 工人组](../match-analysis/M3.md#q04) `effort.worker_ms`
- **战术**　[L1.02 尝试走到哪一步 · 每任务](../tactical-analysis/L1.md#l1-02) `act.progress`　[L1.03 实际占用什么 · 贡献者](../tactical-analysis/L1.md#l1-03) `act.spans` `act.holes`　[T1.07 实际选择 · 一次承诺](../tactical-analysis/L3-analysis.md#t1-07) `decision.chosen` `decision.commitment` `decision.response`　[T1.09 增量成本 · 实际与可行备选](../tactical-analysis/L3-analysis.md#t1-09) `decision.paid` `decision.occupied` `decision.increment`　[T1.11 执行偏差 · 每个承诺](../tactical-analysis/L3-analysis.md#t1-11) `decision.execution` `decision.deviation` `decision.attainment`
- **程序**　分开命令、启动、有效工作、交付、撤回。按人取有效段并长后求和，按根去重支付。实付与条件替代逐资源相减。
- **语义与裁决**　E1 复算，E2 核目标门槛。E3 只能解释已证偏差，不能捏造计划。
- **输出与限制**　执行评价与增量代价。未经确认的取消指令不能证明任务已取消。

<a id="u04f"></a>
### 04f　效果、干扰与改判　·　目标、预定观察窗及对照窗

- **比赛**　[M3.24 M02 经济 · 行 · 同一资源工人](../match-analysis/M3.md#q24) `gather.change`　[M3.14 M10 地图资源 · 行 · 点位和可达区](../match-analysis/M3.md#q14) `resource.stops` `resource.options`　[M3.11 M08 交战 · 行 · 接触组和阵营](../match-analysis/M3.md#q11) `fight.losses`　[M6.07 有哪些同期事实和干扰 · 变点附近](../match-analysis/M6.md#q07) `phase.interference`　[M3.29 M10 地图资源 · 行 · 双方和区域](../match-analysis/M3.md#q29) `zone.control`　[M2.03 哪些时间可用 · 每项读数](../match-analysis/M2.md#q03) `obs.valid`
- **战术**　[T1.08 预期 · 假设与选项](../tactical-analysis/L3-analysis.md#t1-08) `decision.test`　[T1.12 实测后果 · 作用对象和窗口](../tactical-analysis/L3-analysis.md#t1-12) `decision.effect` `decision.response_other` `decision.interference`　[T1.13 竞争解释 · 同一命题组](../tactical-analysis/L3-analysis.md#t1-13) `decision.challenge` `decision.need`　[T1.14 重评信号 · 每条判断](../tactical-analysis/L3-analysis.md#t1-14) `decision.recheck` `decision.impact`　[X3.21 如何比较不同解释 · 点与命题](../tactical-analysis/L3-types.md#x3-21) `point.claims` `point.gaps`
- **程序**　同主体、同口径对齐前后窗，按持续段求并去重。核对手替代和其他贡献者。
- **语义与裁决**　E3 提出最有力的反证及最小补证需求，E2 校验并列出受影响的判断。
- **输出与限制**　效果评价与待查项。无可比分母只列观察值，无法归因不得拆贡献。

<a id="ch05"></a>
## 05　分项表现评估

05a–i 逐方向验适用性，再经 05j 决定文字强度。交战窗、生产窗和机会分母各自建立。

<a id="u05a"></a>
### 05a　经济与调配　·　每笔目标支出、资源与工人

- **比赛**　[M3.02 M02 经济 · 基 · 席位和资源](../match-analysis/M3.md#q02) `stock.first` `stock.last`　[M3.03 M02 经济 · 基 · 资源分账](../match-analysis/M3.md#q03) `stock.flows` `stock.residual`　[M3.24 M02 经济 · 行 · 同一资源工人](../match-analysis/M3.md#q24) `gather.workers` `gather.moves` `gather.mean` `gather.yield` `gather.change`　[M3.04 M02 经济 · 行 · 工人组](../match-analysis/M3.md#q04) `effort.worker_ms` `effort.common`　[M3.14 M10 地图资源 · 行 · 点位和可达区](../match-analysis/M3.md#q14) `resource.remaining`
- **战术**　[X3.03 经济调配 · 是否发生实质换工](../tactical-analysis/L3-types.md#x3-03) `labor.shift`　[X3.04 经济调配 · 新岗交付是否抵消空档](../tactical-analysis/L3-types.md#x3-04) `labor.delta`　[L1.03 实际占用什么 · 贡献者](../tactical-analysis/L1.md#l1-03) `act.inputs`　[T1.04 承诺约束 · 每个所有者和资源池](../tactical-analysis/L3-analysis.md#t1-04) `decision.free`　[T1.09 增量成本 · 实际与可行备选](../tactical-analysis/L3-analysis.md#t1-09) `decision.paid` `decision.increment`
- **程序**　按目标扣款前后分别验期初加净流与期末。按工人代次并工作段，除以共同有效时长得平均人数。调岗前后同资源同窗对照交付。
- **语义与裁决**　E3 只在有明确用途、缺口和可达替代时解释调配代价。
- **输出与限制**　列差额、空档、未解释量。残差不明不把存量判作浪费。

<a id="u05b"></a>
### 05b　运营与生产　·　设施代次、可判时段、任务

- **比赛**　[M3.06 M04 生产 · 行 · 单设施或设施组](../match-analysis/M3.md#q06) `prod.eligible_ms` `prod.busy_ms` `prod.utilization`　[M3.07 M04 生产 · 行 · 设施和产品](../match-analysis/M3.md#q07) `prod.completed` `prod.waiting`　[M3.26 M04 生产 · 行 · 设施存续窗](../match-analysis/M3.md#q26) `prod.idle_ms` `prod.blocked_ms` `prod.gap_ms` `prod.work_ms`　[M3.27 M04 生产 · 行 · 任务和设施](../match-analysis/M3.md#q27) `prod.first_ms` `prod.threshold_bound`　[M3.05 M03 人口 · 基 · 席位](../match-analysis/M3.md#q05) `pop.free` `pop.full_ms` `pop.blocked_ms`　[M3.25 M03 人口 · 基 · 各席位](../match-analysis/M3.md#q25) `pop.full_bound` `pop.block_bound`　[M3.08 M05 建筑 · 行 · 工程代次和建造方](../match-analysis/M3.md#q08) `build.closed` `build.pending` `build.cancel_rate`
- **战术**　[X3.05 扩张 · 新据点何时实际可用](../tactical-analysis/L3-types.md#x3-05) `base.open`　[X3.06 扩张 · 新增服务范围多大](../tactical-analysis/L3-types.md#x3-06) `base.reach`　[X3.11 设施与生产 · 是否真正增加并行产能](../tactical-analysis/L3-types.md#x3-11) `capacity.parallel`　[X3.12 设施与生产 · 能否转化为及时产出](../tactical-analysis/L3-types.md#x3-12) `capacity.delivery`　[L1.02 尝试走到哪一步 · 每任务](../tactical-analysis/L1.md#l1-02) `act.terminal`　[T1.11 执行偏差 · 每个承诺](../tactical-analysis/L3-analysis.md#t1-11) `decision.execution`
- **程序**　先按设施分割并核可判段。总忙时除以总可判产能时长。交集核满人口与确因人口受阻，独立完成数再查去向。
- **语义与裁决**　E3 比较扩产、使用和交付瓶颈。
- **输出与限制**　按设施秒报告产能，列出首次有效交付。无可判产能时不计算利用率，未决工程不计入已结工程分母。

<a id="u05c"></a>
### 05c　科技与升代　·　解锁目标、双方里程碑

- **比赛**　[M3.09 M06 科技 · 行 · 席位、科技、研究次数](../match-analysis/M3.md#q09) `tech.wait_ms` `tech.elapsed_ms` `tech.effect_ms` `tech.count`　[M3.18 M13 时间节奏 · 基 · 同时代双方](../match-analysis/M3.md#q18) `tempo.age_diff_ms` `tempo.age_bound`　[M3.19 M13 时间节奏 · 行 · 同类动作序列](../match-analysis/M3.md#q19) `tempo.spacing` `tempo.quantiles`　[M4.03 何时确认和开工 · 每任务](../match-analysis/M4.md#q03) `action.start_ms`　[M4.07 产出归给谁 · 工程或批次](../match-analysis/M4.md#q07) `action.products`
- **战术**　[X3.15 科技转型 · 何时真正解锁](../tactical-analysis/L3-types.md#x3-15) `unlock.delta`　[X3.16 科技转型 · 是否落实到行动](../tactical-analysis/L3-types.md#x3-16) `unlock.use`　[T1.04 承诺约束 · 每个所有者和资源池](../tactical-analysis/L3-analysis.md#t1-04) `decision.conflicts`　[T1.11 执行偏差 · 每个承诺](../tactical-analysis/L3-analysis.md#t1-11) `decision.attainment`
- **程序**　按受理、开研、生效、首次确认利用对齐。双方同目标生效作有向差，查领先窗内独立作用与支付冲突。
- **语义与裁决**　E3 解释抢先的用途或后续兑现，不能由先后判断策略优劣。
- **输出与限制**　报告领先区间及首次利用时刻。仅有完成记录时不推断下令时间。

<a id="u05d"></a>
### 05d　军事与交战　·　交战窗、同一批单位及守护对象

- **比赛**　[M3.10 M07 军事 · 基 · 方、兵种、区域](../match-analysis/M3.md#q10) `army.ready` `army.states` `army.transfer` `army.population`　[M3.11 M08 交战 · 行 · 接触组和阵营](../match-analysis/M3.md#q11) `fight.engaged` `fight.damage` `fight.losses` `fight.unassigned`　[M3.29 M10 地图资源 · 行 · 双方和区域](../match-analysis/M3.md#q29) `zone.control`
- **战术**　[X3.09 军事行动 · 有多少兵力真正到场](../tactical-analysis/L3-types.md#x3-09) `force.arrival`　[X3.10 军事行动 · 撤出是否有路](../tactical-analysis/L3-types.md#x3-10) `force.exit`　[L4.03 共享投入会不会冲突 · 贡献池](../tactical-analysis/L4.md#l4-03) `combo.shared`　[L5.03 总共投入和损失多少 · 波次与全链](../tactical-analysis/L5.md#l5-03) `wave.people`　[L5.02 上一波与下一波之间怎样恢复 · 对手和区域](../tactical-analysis/L5.md#l5-02) `wave.recovery`　[T1.10 风险与可逆性 · 每个分支](../tactical-analysis/L3-analysis.md#t1-10) `decision.loss_bound`
- **程序**　同代单位分别取可用、到场、接战和退出集合，核交集、目标保持及下一波恢复。按损失对象去重。
- **语义与裁决**　E3 解释交换换来了什么、是否可退，区分被迫撤退和主动退出。
- **输出与限制**　列出参战人数、损失对象及维持控制的时段。保留未归属的伤害记录。

<a id="u05e"></a>
### 05e　操作与执行　·　独立命令根、承诺及并发窗

- **比赛**　[M3.16 M12 操作 · 基 · 下令席](../match-analysis/M3.md#q16) `input.commands` `input.rate` `input.unknown`　[M3.17 M12 操作 · 行 · 信号和响应任务](../match-analysis/M3.md#q17) `input.order_lag_ms` `input.start_lag_ms`　[M3.30 M12 操作 · 行 · 方和阶段](../match-analysis/M3.md#q30) `load.peak` `load.opportunities` `load.return_ms`　[M3.23 M16 异常与机会 · 行 · 主体和规则机会](../match-analysis/M3.md#q23) `opportunity.response`　[M4.09 改令是否生效 · 前后任务对](../match-analysis/M4.md#q09) `action.switch_ms`
- **战术**　[L1.04 是接续还是重开 · 前后任务](../tactical-analysis/L1.md#l1-04) `act.transitions`　[L1.03 实际占用什么 · 贡献者](../tactical-analysis/L1.md#l1-03) `act.holes`　[T1.01 触发 · 观察者与独立信号](../tactical-analysis/L3-analysis.md#t1-01) `decision.aware_ms`　[T1.07 实际选择 · 一次承诺](../tactical-analysis/L3-analysis.md#t1-07) `decision.response`　[T1.11 执行偏差 · 每个承诺](../tactical-analysis/L3-analysis.md#t1-11) `decision.deviation`
- **程序**　用接受、启动与恢复时间分段，回到被打断的任务核多线负载。分开原始输入与独立任务。
- **语义与裁决**　E2 标记中断环节。E3 说明可调整的环节，不推断注意力或操作速度。
- **输出与限制**　列出时间差及对应录像片段。没有有效输入记录时不计算操作频率。

<a id="u05f"></a>
### 05f　侦察与信息　·　每个观察者和决策截止

- **比赛**　[M2.12 谁实际获知 · 观察者和格](../match-analysis/M2.md#q12) `vision.receipts`　[M2.14 失视后还知道什么 · 观察者和代次](../match-analysis/M2.md#q14) `vision.memory_last`　[M3.15 M11 视野侦察 · 基 · 观察者和目标](../match-analysis/M3.md#q15) `sight.first_ms` `sight.last_ms` `sight.age_ms` `sight.visible` `sight.explored`　[M3.23 M16 异常与机会 · 行 · 主体和规则机会](../match-analysis/M3.md#q23) `opportunity.windows` `opportunity.response` `opportunity.rate`
- **战术**　[X3.13 侦察 · 新获得了什么信息](../tactical-analysis/L3-types.md#x3-13) `scout.new`　[X3.14 侦察 · 是否传达到可用方](../tactical-analysis/L3-types.md#x3-14) `scout.delivered`　[L0.03 何时能知道 · 观察者](../tactical-analysis/L0.md#l0-03) `cue.known` `cue.blind`　[T1.01 触发 · 观察者与独立信号](../tactical-analysis/L3-analysis.md#t1-01) `decision.triggers` `decision.aware_ms`
- **程序**　按对象、地点和时效去重首次新情报，核送达在截止前且仍有效。可判独立机会作分母，未知另列。
- **语义与裁决**　E3 比较迟见、迟收与迟动的不同下一步。
- **输出与限制**　列出首次可知、信息失效和响应时刻。已探索区域不能直接计为当前可见区域。

<a id="u05g"></a>
### 05g　地图与空间　·　区域、时段、兵种与路线

- **比赛**　[M0.05 地图范围如何 · 每局](../match-analysis/M0.md#q05) `map.frame` `map.valid_cells`　[M3.12 M09 空间 · 基 · 同刻两锚](../match-analysis/M3.md#q12) `space.center_tiles`　[M3.13 M09 空间 · 基 · 起终点和移动类型](../match-analysis/M3.md#q13) `space.reachable` `space.path_tiles` `space.travel_bound`　[M3.28 M09 空间 · 基 · 作用方和区域](../match-analysis/M3.md#q28) `space.threat`　[M3.29 M10 地图资源 · 行 · 双方和区域](../match-analysis/M3.md#q29) `zone.control` `zone.held_ms` `zone.breaks` `zone.unknown`　[M3.14 M10 地图资源 · 行 · 点位和可达区](../match-analysis/M3.md#q14) `resource.options` `resource.stops`
- **战术**　[X3.07 建筑控制 · 工地在哪些时间暴露](../tactical-analysis/L3-types.md#x3-07) `site.exposed`　[X3.08 建筑控制 · 是否产生实际封锁](../tactical-analysis/L3-types.md#x3-08) `site.denial`　[X3.06 扩张 · 新增服务范围多大](../tactical-analysis/L3-types.md#x3-06) `base.reach`　[X3.09 军事行动 · 有多少兵力真正到场](../tactical-analysis/L3-types.md#x3-09) `force.arrival`　[T1.06 选项 · 同一机会下每项 33](../tactical-analysis/L3-analysis.md#t1-06) `decision.windows`
- **程序**　先核实通行条件、路径和时限，再按控制区间的并集计算时长。建筑分支核对施工暴露与实际受阻的证据，并检查绕行路线和替代资源。
- **语义与裁决**　E3 比较该区域易手前后，各方多了或失去哪项选择。
- **输出与限制**　写明阻断对象、时段和未知区。直线距离、射程都不能证明封锁。

<a id="u05h"></a>
### 05h　战略与应变　·　本方路线与对方应答段

- **比赛**　[M6.03 段内量怎样变化 · 段和域](../match-analysis/M6.md#q03) `phase.structures` `phase.changes`　[M6.07 有哪些同期事实和干扰 · 变点附近](../match-analysis/M6.md#q07) `phase.line_lag` `phase.context`　[M6.04 可否相互比较 · 两方](../match-analysis/M6.md#q04) `phase.common`　[M3.21 M15 局势变化 · 行 · 双方共同窗](../match-analysis/M3.md#q21) `balance.force` `balance.capacity`
- **战术**　[L6.03 目标优先顺序如何 · 阶段](../tactical-analysis/L6.md#l6-03) `stage.objectives` `stage.alternatives`　[L6.02 阶段内承诺如何变化 · 分段和战线](../tactical-analysis/L6.md#l6-02) `stage.unexplained`　[L5.04 目标延续、修正还是换线 · 相邻两波](../tactical-analysis/L5.md#l5-04) `wave.adjust` `wave.continuity`　[L7.01 目标如何连接 · 主体与胜利条件](../tactical-analysis/L7.md#l7-01) `route.paths`　[L7.02 对手怎样抵消 · 双方分线](../tactical-analysis/L7.md#l7-02) `route.opposition`　[L7.03 哪条路线更有支持 · 竞争解释组](../tactical-analysis/L7.md#l7-03) `route.challenge`
- **程序**　在同一投入根上比较前段目标、对方干预、再投入方向和滞后，引用锁定逆例。
- **语义与裁决**　E3 区分坚持、改线和被动响应，指出改变分类需要的证据。
- **输出与限制**　解释限于本局，单次兵力配置不足以判断长期偏好。

<a id="u05i"></a>
### 05i　团队与协作　·　每条请求、接收方和被替补战线

- **比赛**　[M0.04 有哪些席位与阵营 · 每局](../match-analysis/M0.md#q04) `match.sides`　[M2.12 谁实际获知 · 观察者和格](../match-analysis/M2.md#q12) `vision.receipts`　[M3.20 M14 团队协作 · 行 · 发送和接收方](../match-analysis/M3.md#q20) `team.lags` `team.joint_ms` `team.arrivals`　[M3.32 M14 团队协作 · 行 · 同一次跨线调动](../match-analysis/M3.md#q32) `team.committed` `team.effects` `team.net` `team.recovery`
- **战术**　[X3.17 团队支援 · 求援与支援是否接上](../tactical-analysis/L3-types.md#x3-17) `assist.link`　[X3.18 团队支援 · 原线付出了什么](../tactical-analysis/L3-types.md#x3-18) `assist.trade`　[L4.03 共享投入会不会冲突 · 贡献池](../tactical-analysis/L4.md#l4-03) `combo.shared` `combo.conflict`　[T1.09 增量成本 · 实际与可行备选](../tactical-analysis/L3-analysis.md#t1-09) `decision.occupied`　[T1.12 实测后果 · 作用对象和窗口](../tactical-analysis/L3-analysis.md#t1-12) `decision.effect`
- **程序**　先判队制，再按求援、送达、独立承诺和到场串联。共同作用取交，按代次去重，原线损失与替补另算。
- **语义与裁决**　E3 解释协作净影响与条件，不能把盟友预算当己方可用。
- **输出与限制**　单挑对局不适用。缺少送达记录时不能判定拒援，缺少原防区记录时仅列已知收益。

<a id="u05j"></a>
### 05j　有效做法、改进方向与未决事项　·　每个可判机会、方向与本方

- **比赛**　[M3.23 M16 异常与机会 · 行 · 主体和规则机会](../match-analysis/M3.md#q23) `opportunity.windows` `opportunity.rate`　[M3.01 M01 基础比赛信息 · 基 · 实局和轨](../match-analysis/M3.md#q01) `sample.coverage`　[M3.31 M01 基础比赛信息 · 基 · 展示序列](../match-analysis/M3.md#q31) `sample.retained` `sample.error` `sample.saved`　[M6.04 可否相互比较 · 两方](../match-analysis/M6.md#q04) `phase.excluded`
- **战术**　[T1.06 选项 · 同一机会下每项 33](../tactical-analysis/L3-analysis.md#t1-06) `decision.options`　[T1.13 竞争解释 · 同一命题组](../tactical-analysis/L3-analysis.md#t1-13) `decision.challenge`　[T1.14 重评信号 · 每条判断](../tactical-analysis/L3-analysis.md#t1-14) `decision.recheck`　[X3.21 如何比较不同解释 · 点与命题](../tactical-analysis/L3-types.md#x3-21) `point.claims` `point.gaps`　[L6.05 哪些结论可以向上交付 · 路线](../tactical-analysis/L6.md#l6-05) `stage.audit`
- **程序**　先对照本局目标，再对照同窗同条件案例。按独立机会归组，分列已核、缺证与不适用，查抽样损失。
- **语义与裁决**　E2 定准入。E3 按统一标准列明有效做法、优化方向与反证。
- **输出与限制**　列出本局表现及评价依据。无可比基准时不计算总分，未知项不计为失败。

<a id="ch06"></a>
## 06　策略优化与后续验证

根据证据选取参赛方可控的操作，改变条件后复测。训练优先级与局势影响分别排序。缺少适用的知识库条目时仍可依据本局制定验证方法。

<a id="u06a"></a>
### 06a　优先优化项与训练目标　·　选定方、一个可控环节

- **比赛**　[M3.23 M16 异常与机会 · 行 · 主体和规则机会](../match-analysis/M3.md#q23) `opportunity.windows` `opportunity.response`　[M3.17 M12 操作 · 行 · 信号和响应任务](../match-analysis/M3.md#q17) `input.start_lag_ms`　[M3.13 M09 空间 · 基 · 起终点和移动类型](../match-analysis/M3.md#q13) `space.travel_bound`　[M6.07 有哪些同期事实和干扰 · 变点附近](../match-analysis/M6.md#q07) `phase.interference`
- **战术**　[T1.01 触发 · 观察者与独立信号](../tactical-analysis/L3-analysis.md#t1-01) `decision.triggers`　[T1.06 选项 · 同一机会下每项 33](../tactical-analysis/L3-analysis.md#t1-06) `decision.ready_ms` `decision.options`　[T1.05 截止 · 目标和备选路径](../tactical-analysis/L3-analysis.md#t1-05) `decision.latest`　[T1.10 风险与可逆性 · 每个分支](../tactical-analysis/L3-analysis.md#t1-10) `decision.exposure`　[T1.11 执行偏差 · 每个承诺](../tactical-analysis/L3-analysis.md#t1-11) `decision.deviation`　[T1.13 竞争解释 · 同一命题组](../tactical-analysis/L3-analysis.md#t1-13) `decision.need`　[L6.04 主动转向还是被迫应对 · 变点](../tactical-analysis/L6.md#l6-04) `stage.pivots`
- **程序**　只从 04、05 仍有效的主张筛选，依次比较反复受影响的独立机会数、最早可控环节和复盘排序，以区分同位项目。
- **语义与裁决**　E3 说明触发信号、执行动作、成本、停止条件与已有的有效做法。E2 逐项核查依据。
- **输出与限制**　列出一项可观察的训练目标及其验证方法。无法确认更优方案时，验证内容限于情报识别和取证。

<a id="u06b"></a>
### 06b　条件变化与结论复测　·　同一快照的变体、下一局独立机会

- **比赛**　[M0.06 是否可以对时 · 每轨](../match-analysis/M0.md#q06) `track.error_ms`　[M3.13 M09 空间 · 基 · 起终点和移动类型](../match-analysis/M3.md#q13) `space.reachable` `space.travel_bound`　[M3.23 M16 异常与机会 · 行 · 主体和规则机会](../match-analysis/M3.md#q23) `opportunity.windows` `opportunity.response` `opportunity.rate`
- **战术**　[T1.05 截止 · 目标和备选路径](../tactical-analysis/L3-analysis.md#t1-05) `decision.deadline` `decision.duration`　[T1.06 选项 · 同一机会下每项 33](../tactical-analysis/L3-analysis.md#t1-06) `decision.slack_ms`　[T1.08 预期 · 假设与选项](../tactical-analysis/L3-analysis.md#t1-08) `decision.test`　[T1.14 重评信号 · 每条判断](../tactical-analysis/L3-analysis.md#t1-14) `decision.recheck` `decision.impact`
- **程序**　只改指定条件，复算约束与受影响结论。另局按相同触发定义重新取样，未遇到单列。
- **语义与裁决**　E1 计算复测结果。E3 可组织试题、解释判断偏差，不能修改计算结论。
- **输出与限制**　列出边界条件测试、应调整的判断和复测项目。假设结果不写回原局。

<a id="u06c"></a>
### 06c　知识与迁移　·　一条有条件的主张

- **比赛**　[M0.03 能用哪些规则 · 每局](../match-analysis/M0.md#q03) `match.build_state` `match.ruleset`　[M6.07 有哪些同期事实和干扰 · 变点附近](../match-analysis/M6.md#q07) `phase.context`
- **战术**　[X3.21 如何比较不同解释 · 点与命题](../tactical-analysis/L3-types.md#x3-21) `point.claims`　[L7.02 对手怎样抵消 · 双方分线](../tactical-analysis/L7.md#l7-02) `route.limits`　[T1.13 竞争解释 · 同一命题组](../tactical-analysis/L3-analysis.md#t1-13) `decision.challenge` `decision.need`
- **程序**　按版本、适用条件、反例和发布状态过滤已有知识，回链本局主张。
- **语义与裁决**　E3 归纳局内问题，E2 验证引用和授权。
- **输出与限制**　只有经核发布的条目能作外部依据。其余列为待验证问题。

<a id="ch07"></a>
## 附录　证据与补充分析

每句话保留引用和反证。只在特定问题下读取附加字段。揭晓、异议、重算都不能绕过权限。

<a id="u07a"></a>
### 07a　结论的证据核查　·　每个事实、推断和反证

- **比赛**　[M0.01 材料是否重复 · 每份导出](../match-analysis/M0.md#q01) `source.integrity`　[M1.01 这行能否定位 · 原记录](../match-analysis/M1.md#q01) `event.locator`　[M1.05 同刻能否排序 · 事件对](../match-analysis/M1.md#q05) `event.order_basis`　[M0.07 可用范围有多大 · 每轨每字段](../match-analysis/M0.md#q07) `track.coverage` `track.gaps`　[M5.16 缺失 · 一次合格机会](../match-analysis/M5.md#q16) `pattern.search`　[M5.17 哪些未进入结构 · 分片和规则](../match-analysis/M5.md#q17) `pattern.unscanned`
- **战术**　[L0.05 是否漏读 · 授权分区](../tactical-analysis/L0.md#l0-05) `cue.audit` `cue.search`　[L2.05 是否全量完成 · 原始清单](../tactical-analysis/L2.md#l2-05) `motif.coverage`　[X3.20 是否立点 · 候选归并组](../tactical-analysis/L3-types.md#x3-20) `point.disposition`　[X3.22 复盘与取证谁先做 · 全体对象](../tactical-analysis/L3-types.md#x3-22) `point.backlog`　[L7.01 目标如何连接 · 主体与胜利条件](../tactical-analysis/L7.md#l7-01) `route.gaps`
- **程序**　按本句依赖回查证据定位、查询范围、有效覆盖和排除项，再从来源反查所有引句。
- **语义与裁决**　纯程序。E2 隔离错版、越权和不具备覆盖的否定句。
- **输出与限制**　列明证据、适用范围及缺口。无命中时须能核实检索范围。

<a id="u07b"></a>
### 07b　追问、盲答与假设　·　同局、同席、同截止和问题

- **比赛**　[M0.08 哪些分析可执行 · 方法与视角](../match-analysis/M0.md#q08) `match.view`　[M1.05 同刻能否排序 · 事件对](../match-analysis/M1.md#q05) `event.order`　[M1.01 这行能否定位 · 原记录](../match-analysis/M1.md#q01) `event.time_ms`　[M0.06 是否可以对时 · 每轨](../match-analysis/M0.md#q06) `track.error_ms`　[M3.13 M09 空间 · 基 · 起终点和移动类型](../match-analysis/M3.md#q13) `space.travel_bound`
- **战术**　[L0.03 何时能知道 · 观察者](../tactical-analysis/L0.md#l0-03) `cue.known`　[T1.03 当时信息 · 每个事实](../tactical-analysis/L3-analysis.md#t1-03) `decision.info`　[T1.06 选项 · 同一机会下每项 33](../tactical-analysis/L3-analysis.md#t1-06) `decision.options`　[T1.05 截止 · 目标和备选路径](../tactical-analysis/L3-analysis.md#t1-05) `decision.latest`　[T1.13 竞争解释 · 同一命题组](../tactical-analysis/L3-analysis.md#t1-13) `decision.challenge`　[L7.04 哪些解释已锁定 · 主体和截止](../tactical-analysis/L7.md#l7-04) `route.lock`
- **程序**　先验权限和揭晓状态，再分定位、解释、假设、补证。重算走独立分支。
- **语义与裁决**　原定位用模板，E3 可用现有依据解释。争议进入 07c。
- **输出与限制**　提供简要结论、依据、限制及后续可核实的问题。盲答材料不得包含截止后的信息。

<a id="u07c"></a>
### 07c　判断修订的影响范围　·　新旧修订、结算通道、受影响句

- **比赛**　[M0.02 是否同局 · 来源对](../match-analysis/M0.md#q02) `match.source_set`　[M0.08 哪些分析可执行 · 方法与视角](../match-analysis/M0.md#q08) `match.view`　[M7.09 可以揭晓什么 · 通道和字段](../match-analysis/M7.md#q09) `outcome.status` `outcome.supersedes`　[M7.07 名次与结果是否相容 · 通道及主体](../match-analysis/M7.md#q07) `outcome.conflicts`
- **战术**　[X3.20 是否立点 · 候选归并组](../tactical-analysis/L3-types.md#x3-20) `point.ids`　[T1.14 重评信号 · 每条判断](../tactical-analysis/L3-analysis.md#t1-14) `decision.recheck` `decision.impact`　[L6.05 哪些结论可以向上交付 · 路线](../tactical-analysis/L6.md#l6-05) `stage.audit`　[L7.04 哪些解释已锁定 · 主体和截止](../tactical-analysis/L7.md#l7-04) `route.ids` `route.lock`　[L7.05 赛果兑现了哪些预期 · 独立事后判断](../tactical-analysis/L7.md#l7-05) `route.check` `route.unsettled`
- **程序**　比较新旧事实、权限、解释和结果，求实际依赖闭包，撤回旧引句、重算、再校验。
- **语义与裁决**　程序列差异。只有语义前提改变才重做相应判断，争议另取独立意见。
- **输出与限制**　分别列出保留、修订和未决事项。引用仅指向同一修订下的有效依据。
