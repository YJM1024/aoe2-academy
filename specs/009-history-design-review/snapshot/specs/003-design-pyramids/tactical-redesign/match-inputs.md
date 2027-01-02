# 战术侧请求的比赛事实 · 003 r20 A

给比赛设计会话核对。请按 I 编号与键在自己的 tactical-inputs.md 返回生产位置、适用条件、实值、缺口和影响。依据 [r7 生产表](../../../docs/architecture/match-analysis/features.md)、[r8 直接取数](../../../docs/architecture/tactical-analysis/features.md#inputs)、[侧案差异](input-comparison.md)。本版未见同版回表，以下是需求与战术侧独立核对，不代表对方已承诺供给。

## 从判断到最小输入

先按 [A](A.md) 的反例提出需求，再反查下表。除 I11 外，过程事实只在入口投影，经 L0 逐层交付。L1 使用由 L0 核对身份和视角的任务材料，L2 使用 L1 核对过的成员与搜索范围，L6 使用 L5 汇编的分线状态。审核目的允许反查，推导中禁直接查比赛表。

| 编号 | 判断 | 最小事实 | 只改一项 | 缺证行为 | 验证锚 |
|---|---|---|---|---|---|
| I01 局与环境 | 0a 0c | 同局、构建、规则例外、胜利条件、席位阵营、地图坐标、各轨时基、误差和授权范围 | 同图换席位或同名异局 | 拒绝拼接。未校时不定跨轨先后 | 01120 构建 175278，末观测 709813 ms |
| I02 发生和反馈 | 0a 0b | 原行与发生身份、别名、代次、参数、发生界、独立序据、目标、实际反馈 | 同毫秒有两行，只有一行是重传 | 无序保偏序，未知码入清单 | c1310 和 e1178 同时，不能仅按行号分先后 |
| I03 观测和代次 | 0a 1a | 对象有效段、控制者、视角、采样与事件时间、地点、通行与作用边界 | 同址换代，或采样滞后 | 不插值、不跨代拼接 | o1482392 的采样晚于删除 143 ms |
| I04 供给和约束 | 1b 3b | 库存与预留是否已扣、队列、容量、科技生效、工序占用、释放与退款分别计 | 同值库存，预留是否已扣改变 | 禁重复扣款，可用量仅报界 | G 中 140 木另锁 30，可用 110 |
| I05 信息传递 | 0b 3e | 事件发生与某观察者的可见、已探索、接收内容与先后、失视和失效分别给出 | 玩家只探索过、队友已收但本人未收 | 不判知情或错失，不能由全图推注意 | 求援 101 与 105 秒分支 |
| I06 统计和机会 | 2b 2c 3b | 同主体同代有效窗口、单位、覆盖分母、上下界、替代供给与响应搜索，原贡献去重 | 同一总时长换掉有效活动区间 | 不裁总均值，不拿缺测作零 | 双靶场 5 秒与裁窗 3 秒 |
| I07 阶段能力 | 4a 6b | 可用、到场、作用、转移及受损方各自身份和时间窗，桥接到实际受影响者 | 出产相同只改是否到场 | 只交已证环节，不从总伤害推具体对象 | e1165 首条弓兵创建 568698 ms |
| I08 任务及再投入 | 1a 1b 1c 5a | 任务根与参与者、下令接受开工暂停取消和改令、独立投入、反馈与终止界 | 取消令提前但实际移除未动 | 不把下令当完工，重传不增波 | a2138 取消令到删除相隔 13 ms |
| I09 模式和搜索 | 2a 2b 2d | 授权唯一模式身份、原成员、关系、有效段、去重、排除项和未扫范围 | 同刻截图替代连续轨 | 保留共现，持续未知。无权限不泄露对象 | G 施工和覆盖交集 7 秒 |
| I10 阶段对齐 | 6a 6c 6d | 方与战线、有效起止、共同窗、变化发生界与确认时刻、基准、干扰及排除项 | 同一变点晚一个窗口才确认 | 先标候选，不用完整赛后分段做早期特征 | G 双方中段交集 35 秒 |
| I11 独立结算 | 7d | 独立终止证据、各通道、揭晓授权、终值及冲突 | 仅改赛事裁定或只有最后采样 | 冻结路线不变，缺终止不填胜负 | 01120 两通道缺声明 |

**逐键读法**　编号以组号加原键定位。组内共用主体、条件、缺测和反例，按生产问题链接核原公式、单位与拒绝条件。必带同局、来源、构建、21、规则、观察者、可知截止与序位、分线、有效窗、上下界、单位、分母和权限代次。时间统一原毫秒，区间左闭右开，点事件单独核。涉及事前判断须按当时可知重新投影，不能从未来分段、结果、排序、报告或整版缓存裁出。

**四项分列**　定义栏为 r7 题号与值型。计算栏“待验”表示有书面方法但未核该版本程序分支。局值栏仅指 01120 同键实值，“？”表示未证明，“缺”有该项缺测依据。区分栏标明需联合的判据，单键不默认充分。组内示例为历史锚或教学例，不代表当前实现已逐键供给。r8、侧增与间接各键只列一次。源参数 src.* 由比赛侧按来源能力和权限另核。

基线 160 键，侧案另引 22 键，静态展开另得 58 个间接键。跨分支取并集，仅用于检查依赖，绝不整包发送。表末列是直接上游，递归查同表可到源参数。旧战术使用位置按键查[读者明细](input-comparison.md)。

## M0

| 需求及键 | 范围 | r7 定义与单位 | 计算 | 局值 | 区分所需 | 直接上游 |
|---|---|---|---|---|---|---|
| I01 source.content_hash | 间接 | [M0.01](../../../docs/architecture/match-analysis/M0.md#q01) 规范清单摘要（文本） | 待验 | ？ | 联核 0a 0c | src.package |
| I01 source.integrity | 间接 | [M0.01](../../../docs/architecture/match-analysis/M0.md#q01) 完整性（枚举） | 待验 | ？ | 联核 0a 0c | src.package |
| I01 match.identity | 侧增 | [M0.02](../../../docs/architecture/match-analysis/M0.md#q02) 同局判定（同一、不同、待核） | 待验 | ？ | 联核 0a 0c | source.content_hash、source.integrity、src.context、src.package |
| I01 match.source_set | 间接 | [M0.02](../../../docs/architecture/match-analysis/M0.md#q02) 合格来源（引用集） | 待验 | ？ | 联核 0a 0c | source.content_hash、source.integrity、src.context、src.package |
| I01 match.build_state | 间接 | [M0.03](../../../docs/architecture/match-analysis/M0.md#q03) 识别状态（枚举） | 待验 | ？ | 联核 0a 0c | match.source_set、src.context、src.rules |
| I01 match.ruleset | r8 | [M0.03](../../../docs/architecture/match-analysis/M0.md#q03) 规则修订（引用） | 待验 | ？ | 联核 0a 0c | match.source_set、src.context、src.rules |
| I01 match.roster | 间接 | [M0.04](../../../docs/architecture/match-analysis/M0.md#q04) 参赛席（引用集） | 待验 | ？ | 联核 0a 0c | match.source_set、src.context、src.samples |
| I01 match.sides | r8 | [M0.04](../../../docs/architecture/match-analysis/M0.md#q04) 席位归属（分时映射） | 待验 | ？ | 联核 0a 0c | match.source_set、src.context、src.samples |
| I01 map.cell_gaps | r8 | [M0.05](../../../docs/architecture/match-analysis/M0.md#q05) 地图缺格（集合） | 待验 | ？ | 联核 0a 0c | match.source_set、src.context、src.static |
| I01 map.frame | 间接 | [M0.05](../../../docs/architecture/match-analysis/M0.md#q05) 坐标基准（结构） | 待验 | ？ | 联核 0a 0c | match.source_set、src.context、src.static |
| I01 map.valid_cells | 间接 | [M0.05](../../../docs/architecture/match-analysis/M0.md#q05) 可用格（集合） | 待验 | ？ | 联核 0a 0c | match.source_set、src.context、src.static |
| I01 track.aligned | r8 | [M0.06](../../../docs/architecture/match-analysis/M0.md#q06) 可联合时段（区间集） | 待验 | ？ | 联核 0a 0c | match.source_set、src.clock、src.context |
| I01 track.clock | 间接 | [M0.06](../../../docs/architecture/match-analysis/M0.md#q06) 时基变换（分段系数） | 待验 | ？ | 联核 0a 0c | match.source_set、src.clock、src.context |
| I01 track.error_ms | 侧增 | [M0.06](../../../docs/architecture/match-analysis/M0.md#q06) 对齐误差（毫秒界） | 待验 | ？ | 联核 0a 0c | match.source_set、src.clock、src.context |
| I01 track.coverage | r8 | [M0.07](../../../docs/architecture/match-analysis/M0.md#q07) 连续有效段（区间集） | 待验 | ？ | 联核 0a 0c | src.clock、src.events、src.package、src.query、src.rules、src.samples、track.clock |
| I01 track.gaps | r8 | [M0.07](../../../docs/architecture/match-analysis/M0.md#q07) 缺口（带原因区间集） | 待验 | ？ | 联核 0a 0c | src.clock、src.events、src.package、src.query、src.rules、src.samples、track.clock |
| I01 track.points | 间接 | [M0.07](../../../docs/architecture/match-analysis/M0.md#q07) 采样点（毫秒集） | 待验 | ？ | 联核 0a 0c | src.clock、src.events、src.package、src.query、src.rules、src.samples、track.clock |
| I01 track.precision | 间接 | [M0.07](../../../docs/architecture/match-analysis/M0.md#q07) 分辨率（单位及界） | 待验 | ？ | 联核 0a 0c | src.clock、src.events、src.package、src.query、src.rules、src.samples、track.clock |
| I01 match.view | r8 | [M0.08](../../../docs/architecture/match-analysis/M0.md#q08) 授权视角（键） | 待验 | ？ | 联核 0a 0c | match.build_state、match.roster、src.query、src.rules、track.coverage、track.points、track.precision |
| I01 match.start_ms | 间接 | [M0.09](../../../docs/architecture/match-analysis/M0.md#q09) 游戏起点（毫秒） | 待验 | ？ | 联核 0a 0c | src.clock、src.context、track.clock |
| I01 track.observed_bounds | r8 | [M0.09](../../../docs/architecture/match-analysis/M0.md#q09) 实际观测首尾（毫秒对） | 待验 | ？ | 联核 0a 0c | src.clock、src.context、track.clock |

## M1

| 需求及键 | 范围 | r7 定义与单位 | 计算 | 局值 | 区分所需 | 直接上游 |
|---|---|---|---|---|---|---|
| I02 event.locator | r8 | [M1.01](../../../docs/architecture/match-analysis/M1.md#q01) 原位置（引用） | 待验 | ？ | 联核 0a 0b | match.source_set、src.events、track.clock、track.error_ms |
| I02 event.time_error | r8 | [M1.01](../../../docs/architecture/match-analysis/M1.md#q01) 时间界（毫秒界） | 待验 | ？ | 联核 0a 0b | match.source_set、src.events、track.clock、track.error_ms |
| I02 event.time_ms | r8 | [M1.01](../../../docs/architecture/match-analysis/M1.md#q01) 事件时间（毫秒） | 待验 | ？ | 联核 0a 0b | match.source_set、src.events、track.clock、track.error_ms |
| I02 event.kind | r8 | [M1.02](../../../docs/architecture/match-analysis/M1.md#q02) 类别（枚举） | 待验 | ？ | 联核 0a 0b | event.locator、match.build_state、src.events、src.rules |
| I02 event.raw | r8 | [M1.02](../../../docs/architecture/match-analysis/M1.md#q02) 原码与标签（结构） | 待验 | ？ | 联核 0a 0b | event.locator、match.build_state、src.events、src.rules |
| I02 event.stage | r8 | [M1.02](../../../docs/architecture/match-analysis/M1.md#q02) 反馈阶段（枚举） | 待验 | ？ | 联核 0a 0b | event.locator、match.build_state、src.events、src.rules |
| I02 event.actors | r8 | [M1.03](../../../docs/architecture/match-analysis/M1.md#q03) 行动方（引用集） | 待验 | ？ | 联核 0a 0b | event.raw、event.time_ms、match.roster、src.events、src.samples |
| I02 event.targets | r8 | [M1.03](../../../docs/architecture/match-analysis/M1.md#q03) 目标方（引用集） | 待验 | ？ | 联核 0a 0b | event.raw、event.time_ms、match.roster、src.events、src.samples |
| I02 event.unresolved | r8 | [M1.03](../../../docs/architecture/match-analysis/M1.md#q03) 未决角色（候选集） | 待验 | ？ | 联核 0a 0b | event.raw、event.time_ms、match.roster、src.events、src.samples |
| I02 event.position | r8 | [M1.04](../../../docs/architecture/match-analysis/M1.md#q04) 有效位置（带角色格坐标） | 待验 | ？ | 联核 0a 0b | event.kind、event.locator、map.frame、src.events |
| I02 event.route | 间接 | [M1.04](../../../docs/architecture/match-analysis/M1.md#q04) 命令路径（格点序列） | 待验 | ？ | 联核 0a 0b | event.kind、event.locator、map.frame、src.events |
| I02 event.order | r8 | [M1.05](../../../docs/architecture/match-analysis/M1.md#q05) 顺序（前、后、同刻、未定） | 待验 | ？ | 联核 0a 0b | event.locator、event.time_error、event.time_ms、track.aligned |
| I02 event.order_basis | r8 | [M1.05](../../../docs/architecture/match-analysis/M1.md#q05) 序依据（枚举） | 待验 | ？ | 联核 0a 0b | event.locator、event.time_error、event.time_ms、track.aligned |
| I02 event.life | 间接 | [M1.06](../../../docs/architecture/match-analysis/M1.md#q06) 生命周期端点（毫秒对或单点） | 待验 | ？ | 联核 0a 0b | match.ruleset、src.samples、track.clock |
| I02 event.transient | 间接 | [M1.06](../../../docs/architecture/match-analysis/M1.md#q06) 瞬态标志（布尔） | 待验 | ？ | 联核 0a 0b | match.ruleset、src.samples、track.clock |
| I02 event.aliases | r8 | [M1.07](../../../docs/architecture/match-analysis/M1.md#q07) 对应原行（引用集） | 待验 | ？ | 联核 0a 0b | event.actors、event.locator、event.stage、event.targets、event.time_ms、src.rules |
| I02 event.occurrence | r8 | [M1.07](../../../docs/architecture/match-analysis/M1.md#q07) 贡献身份（键） | 待验 | ？ | 联核 0a 0b | event.actors、event.locator、event.stage、event.targets、event.time_ms、src.rules |
| I02 event.age_done | 间接 | [M1.08](../../../docs/architecture/match-analysis/M1.md#q08) 时代完成（时代及时刻） | 待验 | ？ | 联核 0a 0b | event.actors、event.raw、event.stage、event.targets、event.time_ms、match.ruleset、src.rules |
| I02 event.end_signal | 间接 | [M1.08](../../../docs/architecture/match-analysis/M1.md#q08) 终止候选（类型、时刻与证据） | 待验 | ？ | 联核 0a 0b | event.actors、event.raw、event.stage、event.targets、event.time_ms、match.ruleset、src.rules |
| I02 event.exit | 间接 | [M1.08](../../../docs/architecture/match-analysis/M1.md#q08) 离场信号（席位、类型与时刻） | 待验 | ？ | 联核 0a 0b | event.actors、event.raw、event.stage、event.targets、event.time_ms、match.ruleset、src.rules |
| I02 event.account | r8 | [M1.09](../../../docs/architecture/match-analysis/M1.md#q09) 行数分账（各类条数） | 待验 | ？ | 联核 0a 0b | event.kind、event.locator、src.package、track.gaps |
| I02 event.unknown | r8 | [M1.09](../../../docs/architecture/match-analysis/M1.md#q09) 未解明细（引用集） | 待验 | ？ | 联核 0a 0b | event.kind、event.locator、src.package、track.gaps |

## M2

| 需求及键 | 范围 | r7 定义与单位 | 计算 | 局值 | 区分所需 | 直接上游 |
|---|---|---|---|---|---|---|
| I03 obs.error_ms | 间接 | [M2.01](../../../docs/architecture/match-analysis/M2.md#q01) 观测误差（毫秒界） | 待验 | ？ | 联核 0a 1a | match.view、src.samples、track.clock、track.error_ms、track.points |
| I03 obs.point | r8 | [M2.01](../../../docs/architecture/match-analysis/M2.md#q01) 采样位置（轨、序、毫秒） | 待验 | ？ | 联核 0a 1a | match.view、src.samples、track.clock、track.error_ms、track.points |
| I03 obj.generation | r8 | [M2.02](../../../docs/architecture/match-analysis/M2.md#q02) 对象代次（引用） | 待验 | ？ | 联核 0a 1a | event.life、event.transient、match.roster、obs.point、src.rules、src.samples |
| I03 obj.life | r8 | [M2.02](../../../docs/architecture/match-analysis/M2.md#q02) 已证存活范围（时点与区间集） | 待验 | ？ | 联核 0a 1a | event.life、event.transient、match.roster、obs.point、src.rules、src.samples |
| I03 obj.owner | r8 | [M2.02](../../../docs/architecture/match-analysis/M2.md#q02) 所有权（分时引用） | 待验 | ？ | 联核 0a 1a | event.life、event.transient、match.roster、obs.point、src.rules、src.samples |
| I03 obs.valid | r8 | [M2.03](../../../docs/architecture/match-analysis/M2.md#q03) 有效段（区间集） | 待验 | ？ | 联核 0a 1a | obj.life、obj.owner、obs.error_ms、obs.point、src.query、src.rules、track.aligned、track.coverage、track.gaps |
| I04 state.stock | 侧增 | [M2.04](../../../docs/architecture/match-analysis/M2.md#q04) 在库量（资源单位向量） | 待验 | ？ | 联核 1b 3b | match.roster、obs.point、src.rules、src.samples |
| I04 state.block | 间接 | [M2.05](../../../docs/architecture/match-analysis/M2.md#q05) 受阻（原因与区间） | 待验 | ？ | 联核 1b 3b | match.roster、obs.point、src.extra、src.rules、src.samples |
| I04 state.cap | 间接 | [M2.05](../../../docs/architecture/match-analysis/M2.md#q05) 生效上限（人口单位） | 待验 | ？ | 联核 1b 3b | match.roster、obs.point、src.extra、src.rules、src.samples |
| I04 state.civil | 间接 | [M2.05](../../../docs/architecture/match-analysis/M2.md#q05) 军民分项人口（分项向量） | 待验 | ？ | 联核 1b 3b | match.roster、obs.point、src.extra、src.rules、src.samples |
| I04 state.pop | 间接 | [M2.05](../../../docs/architecture/match-analysis/M2.md#q05) 总人口（人口单位） | 待验 | ？ | 联核 1b 3b | match.roster、obs.point、src.extra、src.rules、src.samples |
| I04 state.age | 间接 | [M2.06](../../../docs/architecture/match-analysis/M2.md#q06) 当前时代（代码） | 待验 | ？ | 联核 1b 3b | match.roster、match.ruleset、obs.point、src.samples |
| I04 state.research | r8 | [M2.06](../../../docs/architecture/match-analysis/M2.md#q06) 研究读数（条目与次数、状态、进度） | 待验 | ？ | 联核 1b 3b | match.roster、match.ruleset、obs.point、src.samples |
| I03 obj.condition | r8 | [M2.07](../../../docs/architecture/match-analysis/M2.md#q07) 状态（生命、建成、容器与可用标记） | 待验 | ？ | 联核 0a 1a | obj.generation、obj.owner、obs.point、src.rules、src.samples、src.static |
| I03 obj.group | 间接 | [M2.07](../../../docs/architecture/match-analysis/M2.md#q07) 编组（编号） | 待验 | ？ | 联核 0a 1a | obj.generation、obj.owner、obs.point、src.rules、src.samples、src.static |
| I03 obj.kind | r8 | [M2.07](../../../docs/architecture/match-analysis/M2.md#q07) 类型及部件角色（代码组） | 待验 | ？ | 联核 0a 1a | obj.generation、obj.owner、obs.point、src.rules、src.samples、src.static |
| I03 grid.passable | 侧增 | [M2.08](../../../docs/architecture/match-analysis/M2.md#q08) 通行图（移动类型、时段及带权边） | 待验 | ？ | 联核 0a 1a | map.frame、map.valid_cells、obj.generation、obj.kind、obs.point、src.extra、src.samples |
| I03 obj.xy | r8 | [M2.08](../../../docs/architecture/match-analysis/M2.md#q08) 观测中心（格坐标） | 待验 | ？ | 联核 0a 1a | map.frame、map.valid_cells、obj.generation、obj.kind、obs.point、src.extra、src.samples |
| I04 job.mode | 侧增 | [M2.09](../../../docs/architecture/match-analysis/M2.md#q09) 执行状态（枚举） | 待验 | ？ | 联核 1b 3b | event.stage、obj.generation、obj.owner、obs.point、src.extra、src.rules、src.samples |
| I04 job.queue | r8 | [M2.09](../../../docs/architecture/match-analysis/M2.md#q09) 等待项（带数量列表） | 待验 | ？ | 联核 1b 3b | event.stage、obj.generation、obj.owner、obs.point、src.extra、src.rules、src.samples |
| I04 job.reading | 侧增 | [M2.09](../../../docs/architecture/match-analysis/M2.md#q09) 进展（原单位与值） | 待验 | ？ | 联核 1b 3b | event.stage、obj.generation、obj.owner、obs.point、src.extra、src.rules、src.samples |
| I04 job.slot | r8 | [M2.09](../../../docs/architecture/match-analysis/M2.md#q09) 任务锚（主体、槽、类型、目标及代号） | 待验 | ？ | 联核 1b 3b | event.stage、obj.generation、obj.owner、obs.point、src.extra、src.rules、src.samples |
| I04 job.breaks | r8 | [M2.10](../../../docs/architecture/match-analysis/M2.md#q10) 断开点（时刻及理由） | 待验 | ？ | 联核 1b 3b | event.actors、event.stage、event.targets、event.time_ms、job.mode、job.reading、job.slot、obj.owner、obs.point、obs.valid、src.rules |
| I04 job.delta | 间接 | [M2.10](../../../docs/architecture/match-analysis/M2.md#q10) 进度增量（原单位） | 待验 | ？ | 联核 1b 3b | event.actors、event.stage、event.targets、event.time_ms、job.mode、job.reading、job.slot、obj.owner、obs.point、obs.valid、src.rules |
| I04 job.work | 侧增 | [M2.10](../../../docs/architecture/match-analysis/M2.md#q10) 已证工作段（区间集） | 待验 | ？ | 联核 1b 3b | event.actors、event.stage、event.targets、event.time_ms、job.mode、job.reading、job.slot、obj.owner、obs.point、obs.valid、src.rules |
| I04 state.cargo | 间接 | [M2.11](../../../docs/architecture/match-analysis/M2.md#q11) 携带量（分类数量） | 待验 | ？ | 联核 1b 3b | event.raw、event.stage、obj.generation、obj.kind、obs.point、src.extra、src.rules、src.samples |
| I04 state.deposit | 间接 | [M2.11](../../../docs/architecture/match-analysis/M2.md#q11) 资源点余量（分类数量） | 待验 | ？ | 联核 1b 3b | event.raw、event.stage、obj.generation、obj.kind、obs.point、src.extra、src.rules、src.samples |
| I04 state.ledger | r8 | [M2.11](../../../docs/architecture/match-analysis/M2.md#q11) 已证分账（流水及覆盖） | 待验 | ？ | 联核 1b 3b | event.raw、event.stage、obj.generation、obj.kind、obs.point、src.extra、src.rules、src.samples |
| I05 vision.cells | r8 | [M2.12](../../../docs/architecture/match-analysis/M2.md#q12) 当前可见（格集） | 待验 | ？ | 联核 0b 3e | map.valid_cells、match.roster、match.view、obs.point、src.extra、src.rules、src.samples |
| I05 vision.objects | r8 | [M2.12](../../../docs/architecture/match-analysis/M2.md#q12) 可见对象（代次集） | 待验 | ？ | 联核 0b 3e | map.valid_cells、match.roster、match.view、obs.point、src.extra、src.rules、src.samples |
| I05 vision.receipts | r8 | [M2.12](../../../docs/architecture/match-analysis/M2.md#q12) 实收（消息与时刻集） | 待验 | ？ | 联核 0b 3e | map.valid_cells、match.roster、match.view、obs.point、src.extra、src.rules、src.samples |
| I05 vision.seen | r8 | [M2.12](../../../docs/architecture/match-analysis/M2.md#q12) 已探索（格集） | 待验 | ？ | 联核 0b 3e | map.valid_cells、match.roster、match.view、obs.point、src.extra、src.rules、src.samples |
| I11 state.result_raw | 间接 | [M2.13](../../../docs/architecture/match-analysis/M2.md#q13) 结算相关读数（带时刻原码组） | 待验 | ？ | 联核 7d | match.roster、obs.point、src.query、src.rules、src.samples |
| I05 vision.lost | r8 | [M2.14](../../../docs/architecture/match-analysis/M2.md#q14) 失去观测（时点或界） | 待验 | ？ | 联核 0b 3e | match.view、obj.generation、obj.xy、obs.point、obs.valid、src.query、vision.objects |
| I05 vision.memory_last | r8 | [M2.14](../../../docs/architecture/match-analysis/M2.md#q14) 最后确认（代次、坐标和时刻） | 待验 | ？ | 联核 0b 3e | match.view、obj.generation、obj.xy、obs.point、obs.valid、src.query、vision.objects |
| I03 combat.range | 侧增 | [M2.15](../../../docs/architecture/match-analysis/M2.md#q15) 有效作用范围（格距界） | 待验 | ？ | 联核 0a 1a | obj.condition、obj.kind、obj.owner、obs.point、src.extra、src.rules、src.static |
| I03 combat.ready | 间接 | [M2.15](../../../docs/architecture/match-analysis/M2.md#q15) 冷却就绪（区间集） | 待验 | ？ | 联核 0a 1a | obj.condition、obj.kind、obj.owner、obs.point、src.extra、src.rules、src.static |
| I03 combat.targets | 侧增 | [M2.15](../../../docs/architecture/match-analysis/M2.md#q15) 作用资格（条件集） | 待验 | ？ | 联核 0a 1a | obj.condition、obj.kind、obj.owner、obs.point、src.extra、src.rules、src.static |

## M3

| 需求及键 | 范围 | r7 定义与单位 | 计算 | 局值 | 区分所需 | 直接上游 |
|---|---|---|---|---|---|---|
| I06 sample.coverage | 间接 | [M3.01](../../../docs/architecture/match-analysis/M3.md#q01) 有效占比（比例） | 待验 | ？ | 联核 2b 2c 3b | event.account、event.kind、event.time_ms、map.frame、match.build_state、match.identity、match.roster、match.sides、src.query、track.coverage、track.gaps、track.observed_bounds、track.points |
| I06 state.stock_mean | 间接 | [M3.02](../../../docs/architecture/match-analysis/M3.md#q02) 时均（资源量） | 待验 | ？ | 联核 2b 2c 3b | obs.point、obs.valid、src.query、state.stock |
| I06 stock.at | r8 | [M3.02](../../../docs/architecture/match-analysis/M3.md#q02) 指定时刻库存（资源量） | 待验 | ？ | 联核 2b 2c 3b | obs.point、obs.valid、src.query、state.stock |
| I06 stock.first | 间接 | [M3.02](../../../docs/architecture/match-analysis/M3.md#q02) 首读（资源量） | 待验 | ？ | 联核 2b 2c 3b | obs.point、obs.valid、src.query、state.stock |
| I06 stock.last | 间接 | [M3.02](../../../docs/architecture/match-analysis/M3.md#q02) 末读（资源量） | 待验 | ？ | 联核 2b 2c 3b | obs.point、obs.valid、src.query、state.stock |
| I06 stock.flows | 侧增 | [M3.03](../../../docs/architecture/match-analysis/M3.md#q03) 分账（分项资源量） | 待验 | ？ | 联核 2b 2c 3b | obs.point、obs.valid、src.query、src.rules、state.ledger、state.stock |
| I06 stock.residual | 侧增 | [M3.03](../../../docs/architecture/match-analysis/M3.md#q03) 未平差额（资源量） | 待验 | ？ | 联核 2b 2c 3b | obs.point、obs.valid、src.query、src.rules、state.ledger、state.stock |
| I06 effort.worker_ms | r8 | [M3.04](../../../docs/architecture/match-analysis/M3.md#q04) 有效投入（人毫秒） | 待验 | ？ | 联核 2b 2c 3b | action.active、action.actor、action.id、action.kind、action.participants、action.unseen、obj.owner、obs.valid、src.query、track.coverage |
| I06 pop.at | 间接 | [M3.05](../../../docs/architecture/match-analysis/M3.md#q05) 指定时刻人口（分类人口） | 待验 | ？ | 联核 2b 2c 3b | job.queue、obs.point、obs.valid、src.rules、state.block、state.cap、state.civil、state.pop |
| I06 pop.free | r8 | [M3.05](../../../docs/architecture/match-analysis/M3.md#q05) 余量（人口单位） | 待验 | ？ | 联核 2b 2c 3b | job.queue、obs.point、obs.valid、src.rules、state.block、state.cap、state.civil、state.pop |
| I06 pop.last | 间接 | [M3.05](../../../docs/architecture/match-analysis/M3.md#q05) 人口末读（分类人口） | 待验 | ？ | 联核 2b 2c 3b | job.queue、obs.point、obs.valid、src.rules、state.block、state.cap、state.civil、state.pop |
| I06 prod.busy_ms | 侧增 | [M3.06](../../../docs/architecture/match-analysis/M3.md#q06) 有效忙时（设施毫秒） | 待验 | ？ | 联核 2b 2c 3b | action.active、action.actor、action.kind、action.unseen、job.mode、obj.condition、obj.generation、obj.kind、obj.life、obj.owner、obs.valid、src.rules、track.coverage |
| I06 prod.eligible_ms | 侧增 | [M3.06](../../../docs/architecture/match-analysis/M3.md#q06) 可判产能时长（设施毫秒） | 待验 | ？ | 联核 2b 2c 3b | action.active、action.actor、action.kind、action.unseen、job.mode、obj.condition、obj.generation、obj.kind、obj.life、obj.owner、obs.valid、src.rules、track.coverage |
| I06 prod.utilization | r8 | [M3.06](../../../docs/architecture/match-analysis/M3.md#q06) 利用率（比例） | 待验 | ？ | 联核 2b 2c 3b | action.active、action.actor、action.kind、action.unseen、job.mode、obj.condition、obj.generation、obj.kind、obj.life、obj.owner、obs.valid、src.rules、track.coverage |
| I06 prod.completed | r8 | [M3.07](../../../docs/architecture/match-analysis/M3.md#q07) 完成量（个） | 待验 | ？ | 联核 2b 2c 3b | action.end_ms、action.kind、action.outcome、action.products、action.root、job.queue、obj.generation、obs.point |
| I06 build.elapsed_ms | 间接 | [M3.08](../../../docs/architecture/match-analysis/M3.md#q08) 完工历时（毫秒） | 待验 | ？ | 联核 2b 2c 3b | action.end_ms、action.kind、action.outcome、action.root、action.start_ms、action.target、obj.kind |
| I07 tech.count | r8 | [M3.09](../../../docs/architecture/match-analysis/M3.md#q09) 已完成（次） | 待验 | ？ | 联核 4a 6b | action.end_ms、action.kind、action.links、action.order_ms、action.outcome、action.start_ms、event.stage、event.time_ms、state.research |
| I07 tech.effect_ms | r8 | [M3.09](../../../docs/architecture/match-analysis/M3.md#q09) 生效延迟（毫秒） | 待验 | ？ | 联核 4a 6b | action.end_ms、action.kind、action.links、action.order_ms、action.outcome、action.start_ms、event.stage、event.time_ms、state.research |
| I07 tech.elapsed_ms | r8 | [M3.09](../../../docs/architecture/match-analysis/M3.md#q09) 研究历时（毫秒） | 待验 | ？ | 联核 4a 6b | action.end_ms、action.kind、action.links、action.order_ms、action.outcome、action.start_ms、event.stage、event.time_ms、state.research |
| I07 tech.wait_ms | r8 | [M3.09](../../../docs/architecture/match-analysis/M3.md#q09) 开研等待（毫秒） | 待验 | ？ | 联核 4a 6b | action.end_ms、action.kind、action.links、action.order_ms、action.outcome、action.start_ms、event.stage、event.time_ms、state.research |
| I07 army.ready | r8 | [M3.10](../../../docs/architecture/match-analysis/M3.md#q10) 可用兵力（个） | 待验 | ？ | 联核 4a 6b | obj.condition、obj.generation、obj.group、obj.kind、obj.life、obj.owner、obj.xy、obs.point、src.rules、state.civil |
| I07 army.states | r8 | [M3.10](../../../docs/architecture/match-analysis/M3.md#q10) 分状态存量（个） | 待验 | ？ | 联核 4a 6b | obj.condition、obj.generation、obj.group、obj.kind、obj.life、obj.owner、obj.xy、obs.point、src.rules、state.civil |
| I07 army.transfer | 侧增 | [M3.10](../../../docs/architecture/match-analysis/M3.md#q10) 转入转出（个） | 待验 | ？ | 联核 4a 6b | obj.condition、obj.generation、obj.group、obj.kind、obj.life、obj.owner、obj.xy、obs.point、src.rules、state.civil |
| I07 fight.damage | 侧增 | [M3.11](../../../docs/architecture/match-analysis/M3.md#q11) 已证伤害（生命点） | 待验 | ？ | 联核 4a 6b | action.active、action.actor、action.kind、action.target、event.actors、event.occurrence、event.raw、event.stage、event.targets、event.time_ms、match.sides、obj.life、obj.owner、obj.xy、src.rules |
| I07 fight.engaged | r8 | [M3.11](../../../docs/architecture/match-analysis/M3.md#q11) 投入（个） | 待验 | ？ | 联核 4a 6b | action.active、action.actor、action.kind、action.target、event.actors、event.occurrence、event.raw、event.stage、event.targets、event.time_ms、match.sides、obj.life、obj.owner、obj.xy、src.rules |
| I07 fight.losses | r8 | [M3.11](../../../docs/architecture/match-analysis/M3.md#q11) 确认损失（个） | 待验 | ？ | 联核 4a 6b | action.active、action.actor、action.kind、action.target、event.actors、event.occurrence、event.raw、event.stage、event.targets、event.time_ms、match.sides、obj.life、obj.owner、obj.xy、src.rules |
| I06 space.center_tiles | 间接 | [M3.12](../../../docs/architecture/match-analysis/M3.md#q12) 中心距（格） | 待验 | ？ | 联核 2b 2c 3b | map.frame、obj.xy、obs.error_ms、obs.point、track.aligned、track.precision |
| I06 space.reachable | r8 | [M3.13](../../../docs/architecture/match-analysis/M3.md#q13) 可达（布尔） | 待验 | ？ | 联核 2b 2c 3b | grid.passable、map.cell_gaps、map.valid_cells、obj.kind、obj.xy、obs.valid、src.rules |
| I06 space.travel_bound | r8 | [M3.13](../../../docs/architecture/match-analysis/M3.md#q13) 行程（毫秒界） | 待验 | ？ | 联核 2b 2c 3b | grid.passable、map.cell_gaps、map.valid_cells、obj.kind、obj.xy、obs.valid、src.rules |
| I06 resource.gather_ms | 侧增 | [M3.14](../../../docs/architecture/match-analysis/M3.md#q14) 采集时长（毫秒） | 待验 | ？ | 联核 2b 2c 3b | action.active、action.kind、action.target、action.unseen、obj.kind、obj.xy、obs.valid、space.reachable、space.travel_bound、src.rules、state.deposit |
| I06 resource.options | r8 | [M3.14](../../../docs/architecture/match-analysis/M3.md#q14) 可达备选（点位集） | 待验 | ？ | 联核 2b 2c 3b | action.active、action.kind、action.target、action.unseen、obj.kind、obj.xy、obs.valid、space.reachable、space.travel_bound、src.rules、state.deposit |
| I06 resource.remaining | r8 | [M3.14](../../../docs/architecture/match-analysis/M3.md#q14) 实测余量（资源量） | 待验 | ？ | 联核 2b 2c 3b | action.active、action.kind、action.target、action.unseen、obj.kind、obj.xy、obs.valid、space.reachable、space.travel_bound、src.rules、state.deposit |
| I06 resource.stops | r8 | [M3.14](../../../docs/architecture/match-analysis/M3.md#q14) 已证中断（区间集） | 待验 | ？ | 联核 2b 2c 3b | action.active、action.kind、action.target、action.unseen、obj.kind、obj.xy、obs.valid、space.reachable、space.travel_bound、src.rules、state.deposit |
| I06 sight.age_ms | r8 | [M3.15](../../../docs/architecture/match-analysis/M3.md#q15) 信息年龄（毫秒） | 待验 | ？ | 联核 2b 2c 3b | map.cell_gaps、map.valid_cells、obs.point、obs.valid、src.query、vision.cells、vision.objects、vision.receipts、vision.seen |
| I06 sight.first_ms | 间接 | [M3.15](../../../docs/architecture/match-analysis/M3.md#q15) 首次可见（毫秒） | 待验 | ？ | 联核 2b 2c 3b | map.cell_gaps、map.valid_cells、obs.point、obs.valid、src.query、vision.cells、vision.objects、vision.receipts、vision.seen |
| I06 sight.last_ms | r8 | [M3.15](../../../docs/architecture/match-analysis/M3.md#q15) 最近确认（毫秒） | 待验 | ？ | 联核 2b 2c 3b | map.cell_gaps、map.valid_cells、obs.point、obs.valid、src.query、vision.cells、vision.objects、vision.receipts、vision.seen |
| I06 sight.visible | r8 | [M3.15](../../../docs/architecture/match-analysis/M3.md#q15) 可见占比（比例） | 待验 | ？ | 联核 2b 2c 3b | map.cell_gaps、map.valid_cells、obs.point、obs.valid、src.query、vision.cells、vision.objects、vision.receipts、vision.seen |
| I06 input.commands | 侧增 | [M3.16](../../../docs/architecture/match-analysis/M3.md#q16) 指令（条） | 待验 | ？ | 联核 2b 2c 3b | event.actors、event.kind、event.occurrence、event.time_ms、event.unknown、event.unresolved、match.roster、src.rules、track.coverage |
| I06 input.rate | 间接 | [M3.16](../../../docs/architecture/match-analysis/M3.md#q16) 指令密度（条每分钟） | 待验 | ？ | 联核 2b 2c 3b | event.actors、event.kind、event.occurrence、event.time_ms、event.unknown、event.unresolved、match.roster、src.rules、track.coverage |
| I06 input.start_lag_ms | 间接 | [M3.17](../../../docs/architecture/match-analysis/M3.md#q17) 获知到执行（毫秒） | 待验 | ？ | 联核 2b 2c 3b | action.links、action.order_ms、action.start_ms、event.order、sight.first_ms、src.rules、track.aligned、vision.receipts |
| I07 tempo.age_bound | 间接 | [M3.18](../../../docs/architecture/match-analysis/M3.md#q18) 升代时差界（毫秒界） | 待验 | ？ | 联核 4a 6b | event.actors、event.age_done、event.time_error、obs.error_ms、obs.point、src.query、state.age、track.aligned |
| I07 tempo.age_diff_ms | 间接 | [M3.18](../../../docs/architecture/match-analysis/M3.md#q18) 升代时差（毫秒） | 待验 | ？ | 联核 4a 6b | event.actors、event.age_done、event.time_error、obs.error_ms、obs.point、src.query、state.age、track.aligned |
| I06 tempo.spacing | 间接 | [M3.19](../../../docs/architecture/match-analysis/M3.md#q19) 动作间隔（毫秒序列） | 待验 | ？ | 联核 2b 2c 3b | action.actor、action.id、action.kind、action.start_ms、event.order、track.coverage、track.gaps |
| I07 team.arrivals | r8 | [M3.20](../../../docs/architecture/match-analysis/M3.md#q20) 已到场支援（次） | 待验 | ？ | 联核 4a 6b | action.active、action.id、action.links、action.outcome、action.start_ms、event.raw、event.time_ms、match.sides、obj.xy、src.rules、vision.receipts |
| I07 team.joint_ms | 间接 | [M3.20](../../../docs/architecture/match-analysis/M3.md#q20) 共同作用（毫秒） | 待验 | ？ | 联核 4a 6b | action.active、action.id、action.links、action.outcome、action.start_ms、event.raw、event.time_ms、match.sides、obj.xy、src.rules、vision.receipts |
| I07 team.lags | r8 | [M3.20](../../../docs/architecture/match-analysis/M3.md#q20) 支援各段用时（毫秒组） | 待验 | ？ | 联核 4a 6b | action.active、action.id、action.links、action.outcome、action.start_ms、event.raw、event.time_ms、match.sides、obj.xy、src.rules、vision.receipts |
| I07 balance.capacity | r8 | [M3.21](../../../docs/architecture/match-analysis/M3.md#q21) 利用率差（比例差） | 待验 | ？ | 联核 4a 6b | army.ready、match.sides、obs.point、obs.valid、prod.utilization、src.query、state.stock_mean、track.aligned |
| I07 balance.force | r8 | [M3.21](../../../docs/architecture/match-analysis/M3.md#q21) 到场兵力差（个） | 待验 | ？ | 联核 4a 6b | army.ready、match.sides、obs.point、obs.valid、prod.utilization、src.query、state.stock_mean、track.aligned |
| I07 balance.stock | r8 | [M3.21](../../../docs/architecture/match-analysis/M3.md#q21) 库存差（分类资源量） | 待验 | ？ | 联核 4a 6b | army.ready、match.sides、obs.point、obs.valid、prod.utilization、src.query、state.stock_mean、track.aligned |
| I06 anomaly.changes | r8 | [M3.22](../../../docs/architecture/match-analysis/M3.md#q22) 越界候选（时点和变化量） | 待验 | ？ | 联核 2b 2c 3b | event.unknown、obs.point、obs.valid、src.rules、state.pop、state.stock、track.gaps |
| I06 opportunity.response | r8 | [M3.23](../../../docs/architecture/match-analysis/M3.md#q23) 响应状态（枚举） | 待验 | ？ | 联核 2b 2c 3b | action.active、action.kind、action.links、action.order_ms、event.stage、event.time_ms、obs.valid、pop.free、space.travel_bound、src.query、src.rules、state.research、state.stock、track.coverage、vision.objects、vision.receipts |
| I06 opportunity.windows | r8 | [M3.23](../../../docs/architecture/match-analysis/M3.md#q23) 可核机会（区间集） | 待验 | ？ | 联核 2b 2c 3b | action.active、action.kind、action.links、action.order_ms、event.stage、event.time_ms、obs.valid、pop.free、space.travel_bound、src.query、src.rules、state.research、state.stock、track.coverage、vision.objects、vision.receipts |
| I06 gather.change | r8 | [M3.24](../../../docs/architecture/match-analysis/M3.md#q24) 同窗变化（人数、人时、交付及停采证据） | 待验 | ？ | 联核 2b 2c 3b | action.active、action.actor、action.kind、action.previous、action.switch、action.target、effort.worker_ms、obj.owner、obs.valid、resource.stops、state.deposit、state.ledger、track.coverage |
| I06 gather.moves | r8 | [M3.24](../../../docs/architecture/match-analysis/M3.md#q24) 转入转出（人数对） | 待验 | ？ | 联核 2b 2c 3b | action.active、action.actor、action.kind、action.previous、action.switch、action.target、effort.worker_ms、obj.owner、obs.valid、resource.stops、state.deposit、state.ledger、track.coverage |
| I06 gather.workers | r8 | [M3.24](../../../docs/architecture/match-analysis/M3.md#q24) 在采（人） | 待验 | ？ | 联核 2b 2c 3b | action.active、action.actor、action.kind、action.previous、action.switch、action.target、effort.worker_ms、obj.owner、obs.valid、resource.stops、state.deposit、state.ledger、track.coverage |
| I06 gather.yield | r8 | [M3.24](../../../docs/architecture/match-analysis/M3.md#q24) 单位人时交付（资源量每人分钟） | 待验 | ？ | 联核 2b 2c 3b | action.active、action.actor、action.kind、action.previous、action.switch、action.target、effort.worker_ms、obj.owner、obs.valid、resource.stops、state.deposit、state.ledger、track.coverage |
| I06 prod.blocked_ms | r8 | [M3.26](../../../docs/architecture/match-analysis/M3.md#q26) 受阻（毫秒） | 待验 | ？ | 联核 2b 2c 3b | action.active、action.actor、action.unseen、job.mode、job.queue、obj.condition、obj.life、obs.valid、prod.busy_ms、src.extra、src.rules、state.block |
| I06 prod.work_ms | r8 | [M3.26](../../../docs/architecture/match-analysis/M3.md#q26) 生产（毫秒） | 待验 | ？ | 联核 2b 2c 3b | action.active、action.actor、action.unseen、job.mode、job.queue、obj.condition、obj.life、obs.valid、prod.busy_ms、src.extra、src.rules、state.block |
| I06 prod.first_ms | r8 | [M3.27](../../../docs/architecture/match-analysis/M3.md#q27) 首次产出（毫秒） | 待验 | ？ | 联核 2b 2c 3b | action.end_ms、action.links、action.outcome、action.products、event.stage、event.time_ms、job.breaks、job.reading、job.slot、obs.point、src.rules、track.coverage |
| I06 prod.first_seen | r8 | [M3.27](../../../docs/architecture/match-analysis/M3.md#q27) 最早观测产出（产物和毫秒） | 待验 | ？ | 联核 2b 2c 3b | action.end_ms、action.links、action.outcome、action.products、event.stage、event.time_ms、job.breaks、job.reading、job.slot、obs.point、src.rules、track.coverage |
| I06 prod.threshold_bound | r8 | [M3.27](../../../docs/architecture/match-analysis/M3.md#q27) 进度首达（毫秒界） | 待验 | ？ | 联核 2b 2c 3b | action.end_ms、action.links、action.outcome、action.products、event.stage、event.time_ms、job.breaks、job.reading、job.slot、obs.point、src.rules、track.coverage |
| I07 space.threat | r8 | [M3.28](../../../docs/architecture/match-analysis/M3.md#q28) 有效威胁（区域与时段集） | 待验 | ？ | 联核 4a 6b | combat.range、combat.ready、combat.targets、match.sides、obj.condition、obj.xy、obs.valid、space.reachable、space.travel_bound、src.rules |
| I07 zone.breaks | 侧增 | [M3.29](../../../docs/architecture/match-analysis/M3.md#q29) 已证空档（区间集） | 待验 | ？ | 联核 4a 6b | action.active、action.id、action.target、obs.valid、resource.options、resource.stops、space.reachable、space.threat、space.travel_bound、src.extra、src.rules |
| I07 zone.control | r8 | [M3.29](../../../docs/architecture/match-analysis/M3.md#q29) 实控（区间集） | 待验 | ？ | 联核 4a 6b | action.active、action.id、action.target、obs.valid、resource.options、resource.stops、space.reachable、space.threat、space.travel_bound、src.extra、src.rules |
| I07 zone.held_ms | 侧增 | [M3.29](../../../docs/architecture/match-analysis/M3.md#q29) 实控时长（毫秒） | 待验 | ？ | 联核 4a 6b | action.active、action.id、action.target、obs.valid、resource.options、resource.stops、space.reachable、space.threat、space.travel_bound、src.extra、src.rules |
| I07 zone.unknown | r8 | [M3.29](../../../docs/architecture/match-analysis/M3.md#q29) 未知（区间集） | 待验 | ？ | 联核 4a 6b | action.active、action.id、action.target、obs.valid、resource.options、resource.stops、space.reachable、space.threat、space.travel_bound、src.extra、src.rules |
| I06 load.opportunities | 间接 | [M3.30](../../../docs/architecture/match-analysis/M3.md#q30) 独立机会（次） | 待验 | ？ | 联核 2b 2c 3b | action.active、action.actor、action.id、action.kind、action.previous、action.switch_ms、action.target、input.start_lag_ms、obs.valid、opportunity.windows、src.query |
| I06 load.peak | 间接 | [M3.30](../../../docs/architecture/match-analysis/M3.md#q30) 峰值并发（任务数） | 待验 | ？ | 联核 2b 2c 3b | action.active、action.actor、action.id、action.kind、action.previous、action.switch_ms、action.target、input.start_lag_ms、obs.valid、opportunity.windows、src.query |
| I06 load.return_ms | r8 | [M3.30](../../../docs/architecture/match-analysis/M3.md#q30) 重返用时（毫秒） | 待验 | ？ | 联核 2b 2c 3b | action.active、action.actor、action.id、action.kind、action.previous、action.switch_ms、action.target、input.start_lag_ms、obs.valid、opportunity.windows、src.query |
| I07 team.committed | r8 | [M3.32](../../../docs/architecture/match-analysis/M3.md#q32) 去重参与（代次集） | 待验 | ？ | 联核 4a 6b | action.active、action.actor、action.id、action.outcome、action.previous、action.products、action.target、fight.losses、match.sides、obj.owner、obs.valid、src.rules、state.ledger、team.arrivals |
| I07 team.effects | r8 | [M3.32](../../../docs/architecture/match-analysis/M3.md#q32) 分线实绩（带单位量组） | 待验 | ？ | 联核 4a 6b | action.active、action.actor、action.id、action.outcome、action.previous、action.products、action.target、fight.losses、match.sides、obj.owner、obs.valid、src.rules、state.ledger、team.arrivals |
| I07 team.net | r8 | [M3.32](../../../docs/architecture/match-analysis/M3.md#q32) 同口径净量（带单位差） | 待验 | ？ | 联核 4a 6b | action.active、action.actor、action.id、action.outcome、action.previous、action.products、action.target、fight.losses、match.sides、obj.owner、obs.valid、src.rules、state.ledger、team.arrivals |
| I07 team.recovery | r8 | [M3.32](../../../docs/architecture/match-analysis/M3.md#q32) 恢复用时（毫秒界） | 待验 | ？ | 联核 4a 6b | action.active、action.actor、action.id、action.outcome、action.previous、action.products、action.target、fight.losses、match.sides、obj.owner、obs.valid、src.rules、state.ledger、team.arrivals |

## M4

| 需求及键 | 范围 | r7 定义与单位 | 计算 | 局值 | 区分所需 | 直接上游 |
|---|---|---|---|---|---|---|
| I08 action.actor | r8 | [M4.01](../../../docs/architecture/match-analysis/M4.md#q01) 执行者（引用） | 待验 | ？ | 联核 1a 1b 1c 5a | event.actors、event.kind、event.position、event.raw、event.stage、event.targets、job.slot、match.ruleset、match.sides、obj.generation、obj.kind、obj.owner、src.rules |
| I08 action.kind | r8 | [M4.01](../../../docs/architecture/match-analysis/M4.md#q01) 动作码（键） | 待验 | ？ | 联核 1a 1b 1c 5a | event.actors、event.kind、event.position、event.raw、event.stage、event.targets、job.slot、match.ruleset、match.sides、obj.generation、obj.kind、obj.owner、src.rules |
| I08 action.tags | 侧增 | [M4.01](../../../docs/architecture/match-analysis/M4.md#q01) 分类（集合） | 待验 | ？ | 联核 1a 1b 1c 5a | event.actors、event.kind、event.position、event.raw、event.stage、event.targets、job.slot、match.ruleset、match.sides、obj.generation、obj.kind、obj.owner、src.rules |
| I08 action.target | r8 | [M4.01](../../../docs/architecture/match-analysis/M4.md#q01) 目标（引用与位置） | 待验 | ？ | 联核 1a 1b 1c 5a | event.actors、event.kind、event.position、event.raw、event.stage、event.targets、job.slot、match.ruleset、match.sides、obj.generation、obj.kind、obj.owner、src.rules |
| I08 action.ambiguous | r8 | [M4.02](../../../docs/architecture/match-analysis/M4.md#q02) 未决对应（候选集） | 待验 | ？ | 联核 1a 1b 1c 5a | action.actor、action.kind、action.target、event.occurrence、event.order、event.time_error、event.time_ms、job.breaks、job.queue、job.slot、obj.life、obj.owner、src.rules |
| I08 action.id | r8 | [M4.02](../../../docs/architecture/match-analysis/M4.md#q02) 任务身份（键） | 待验 | ？ | 联核 1a 1b 1c 5a | action.actor、action.kind、action.target、event.occurrence、event.order、event.time_error、event.time_ms、job.breaks、job.queue、job.slot、obj.life、obj.owner、src.rules |
| I08 action.links | r8 | [M4.02](../../../docs/architecture/match-analysis/M4.md#q02) 绑定证据（引用集） | 待验 | ？ | 联核 1a 1b 1c 5a | action.actor、action.kind、action.target、event.occurrence、event.order、event.time_error、event.time_ms、job.breaks、job.queue、job.slot、obj.life、obj.owner、src.rules |
| I08 action.accept_ms | r8 | [M4.03](../../../docs/architecture/match-analysis/M4.md#q03) 接受（毫秒） | 待验 | ？ | 联核 1a 1b 1c 5a | action.id、action.links、event.order、event.route、event.stage、event.time_error、event.time_ms、job.delta、job.mode、job.reading、job.work、obj.condition、obs.point、src.rules、state.cargo、state.deposit、vision.cells、vision.objects |
| I08 action.order_ms | r8 | [M4.03](../../../docs/architecture/match-analysis/M4.md#q03) 下令（毫秒） | 待验 | ？ | 联核 1a 1b 1c 5a | action.id、action.links、event.order、event.route、event.stage、event.time_error、event.time_ms、job.delta、job.mode、job.reading、job.work、obj.condition、obs.point、src.rules、state.cargo、state.deposit、vision.cells、vision.objects |
| I08 action.start_bound | r8 | [M4.03](../../../docs/architecture/match-analysis/M4.md#q03) 开始界（毫秒界） | 待验 | ？ | 联核 1a 1b 1c 5a | action.id、action.links、event.order、event.route、event.stage、event.time_error、event.time_ms、job.delta、job.mode、job.reading、job.work、obj.condition、obs.point、src.rules、state.cargo、state.deposit、vision.cells、vision.objects |
| I08 action.start_ms | r8 | [M4.03](../../../docs/architecture/match-analysis/M4.md#q03) 开始（毫秒） | 待验 | ？ | 联核 1a 1b 1c 5a | action.id、action.links、event.order、event.route、event.stage、event.time_error、event.time_ms、job.delta、job.mode、job.reading、job.work、obj.condition、obs.point、src.rules、state.cargo、state.deposit、vision.cells、vision.objects |
| I08 action.end_ms | r8 | [M4.04](../../../docs/architecture/match-analysis/M4.md#q04) 终止（毫秒） | 待验 | ？ | 联核 1a 1b 1c 5a | action.id、action.kind、action.links、action.start_ms、action.target、event.age_done、event.life、event.order、event.stage、event.time_ms、job.breaks、obj.condition、obj.xy、src.rules、state.ledger、state.research、vision.receipts |
| I08 action.outcome | r8 | [M4.04](../../../docs/architecture/match-analysis/M4.md#q04) 结果（枚举） | 待验 | ？ | 联核 1a 1b 1c 5a | action.id、action.kind、action.links、action.start_ms、action.target、event.age_done、event.life、event.order、event.stage、event.time_ms、job.breaks、obj.condition、obj.xy、src.rules、state.ledger、state.research、vision.receipts |
| I08 action.previous | r8 | [M4.04](../../../docs/architecture/match-analysis/M4.md#q04) 转移前任务（引用） | 待验 | ？ | 联核 1a 1b 1c 5a | action.id、action.kind、action.links、action.start_ms、action.target、event.age_done、event.life、event.order、event.stage、event.time_ms、job.breaks、obj.condition、obj.xy、src.rules、state.ledger、state.research、vision.receipts |
| I08 action.reason | r8 | [M4.04](../../../docs/architecture/match-analysis/M4.md#q04) 依据（原因码） | 待验 | ？ | 联核 1a 1b 1c 5a | action.id、action.kind、action.links、action.start_ms、action.target、event.age_done、event.life、event.order、event.stage、event.time_ms、job.breaks、obj.condition、obj.xy、src.rules、state.ledger、state.research、vision.receipts |
| I08 action.active | r8 | [M4.05](../../../docs/architecture/match-analysis/M4.md#q05) 有效执行（区间集） | 待验 | ？ | 联核 1a 1b 1c 5a | action.end_ms、action.id、action.links、action.start_ms、job.mode、job.work、obj.life、obj.owner、obs.valid、src.query、src.rules、track.gaps |
| I08 action.pauses | r8 | [M4.05](../../../docs/architecture/match-analysis/M4.md#q05) 已证暂停（区间集） | 待验 | ？ | 联核 1a 1b 1c 5a | action.end_ms、action.id、action.links、action.start_ms、job.mode、job.work、obj.life、obj.owner、obs.valid、src.query、src.rules、track.gaps |
| I08 action.unseen | r8 | [M4.05](../../../docs/architecture/match-analysis/M4.md#q05) 未决时段（区间集） | 待验 | ？ | 联核 1a 1b 1c 5a | action.end_ms、action.id、action.links、action.start_ms、job.mode、job.work、obj.life、obj.owner、obs.valid、src.query、src.rules、track.gaps |
| I08 action.delay_ms | r8 | [M4.06](../../../docs/architecture/match-analysis/M4.md#q06) 执行延迟（毫秒） | 待验 | ？ | 联核 1a 1b 1c 5a | action.accept_ms、action.order_ms、action.start_bound、action.start_ms、event.order、event.time_error、track.aligned |
| I08 action.participants | r8 | [M4.07](../../../docs/architecture/match-analysis/M4.md#q07) 参与关系（角色与任务引用） | 待验 | ？ | 联核 1a 1b 1c 5a | action.actor、action.id、action.kind、action.links、action.outcome、action.target、event.occurrence、event.raw、event.stage、job.slot、obj.generation、obj.kind、obj.owner、src.rules、state.ledger |
| I08 action.products | r8 | [M4.07](../../../docs/architecture/match-analysis/M4.md#q07) 已证产出（引用及量） | 待验 | ？ | 联核 1a 1b 1c 5a | action.actor、action.id、action.kind、action.links、action.outcome、action.target、event.occurrence、event.raw、event.stage、job.slot、obj.generation、obj.kind、obj.owner、src.rules、state.ledger |
| I08 action.root | r8 | [M4.07](../../../docs/architecture/match-analysis/M4.md#q07) 主任务（键） | 待验 | ？ | 联核 1a 1b 1c 5a | action.actor、action.id、action.kind、action.links、action.outcome、action.target、event.occurrence、event.raw、event.stage、job.slot、obj.generation、obj.kind、obj.owner、src.rules、state.ledger |
| I08 action.account | r8 | [M4.08](../../../docs/architecture/match-analysis/M4.md#q08) 角色分账（各类计数） | 待验 | ？ | 联核 1a 1b 1c 5a | action.ambiguous、action.id、action.outcome、event.occurrence、event.unknown、job.slot、src.query、track.gaps |
| I08 action.pending | r8 | [M4.08](../../../docs/architecture/match-analysis/M4.md#q08) 待核项（原因与引用集） | 待验 | ？ | 联核 1a 1b 1c 5a | action.ambiguous、action.id、action.outcome、event.occurrence、event.unknown、job.slot、src.query、track.gaps |
| I08 action.switch | r8 | [M4.09](../../../docs/architecture/match-analysis/M4.md#q09) 改令结果（重复、已切换、未决） | 待验 | ？ | 联核 1a 1b 1c 5a | action.active、action.actor、action.id、action.kind、action.order_ms、action.outcome、action.previous、action.start_ms、action.target、event.occurrence、event.order、event.stage、obj.generation、src.rules |
| I08 action.switch_ms | r8 | [M4.09](../../../docs/architecture/match-analysis/M4.md#q09) 生效时刻（毫秒） | 待验 | ？ | 联核 1a 1b 1c 5a | action.active、action.actor、action.id、action.kind、action.order_ms、action.outcome、action.previous、action.start_ms、action.target、event.occurrence、event.order、event.stage、obj.generation、src.rules |

## M5

| 需求及键 | 范围 | r7 定义与单位 | 计算 | 局值 | 区分所需 | 直接上游 |
|---|---|---|---|---|---|---|
| I09 pattern.pool | r8 | [M5.01](../../../docs/architecture/match-analysis/M5.md#q01) 候选成员（角色引用组） | 待验 | ？ | 联核 2a 2b 2d | action.active、action.actor、action.id、action.kind、action.outcome、action.root、action.target、job.mode、job.slot、match.sides、match.view、obj.generation、obj.owner、obs.point、src.query、src.rules |
| I09 pattern.scope | r8 | [M5.01](../../../docs/architecture/match-analysis/M5.md#q01) 扫描域（分组和时窗） | 待验 | ？ | 联核 2a 2b 2d | action.active、action.actor、action.id、action.kind、action.outcome、action.root、action.target、job.mode、job.slot、match.sides、match.view、obj.generation、obj.owner、obs.point、src.query、src.rules |
| I09 pattern.lag_ms | r8 | [M5.02](../../../docs/architecture/match-analysis/M5.md#q02) 间隔（毫秒） | 待验 | ？ | 联核 2a 2b 2d | action.end_ms、action.previous、action.start_ms、event.order、event.time_error、pattern.pool、src.rules |
| I09 pattern.order | r8 | [M5.02](../../../docs/architecture/match-analysis/M5.md#q02) 先后关系（有向边） | 待验 | ？ | 联核 2a 2b 2d | action.end_ms、action.previous、action.start_ms、event.order、event.time_error、pattern.pool、src.rules |
| I09 pattern.overlap_lower | r8 | [M5.03](../../../docs/architecture/match-analysis/M5.md#q03) 已证下界（毫秒） | 待验 | ？ | 联核 2a 2b 2d | action.active、action.actor、action.unseen、obs.valid、pattern.pool、src.rules、track.aligned |
| I09 pattern.overlap_ms | r8 | [M5.03](../../../docs/architecture/match-analysis/M5.md#q03) 重叠时长（毫秒） | 待验 | ？ | 联核 2a 2b 2d | action.active、action.actor、action.unseen、obs.valid、pattern.pool、src.rules、track.aligned |
| I09 pattern.parallel | r8 | [M5.03](../../../docs/architecture/match-analysis/M5.md#q03) 并行（区间集） | 待验 | ？ | 联核 2a 2b 2d | action.active、action.actor、action.unseen、obs.valid、pattern.pool、src.rules、track.aligned |
| I09 pattern.coobserved | r8 | [M5.04](../../../docs/architecture/match-analysis/M5.md#q04) 同刻共现（布尔） | 待验 | ？ | 联核 2a 2b 2d | job.mode、job.slot、obj.generation、obs.error_ms、obs.point、pattern.pool、track.aligned |
| I09 pattern.repeat_count | r8 | [M5.05](../../../docs/architecture/match-analysis/M5.md#q05) 重复次数（次） | 待验 | ？ | 联核 2a 2b 2d | action.id、action.root、action.start_ms、pattern.pool、pattern.scope、src.rules |
| I09 pattern.longest_ms | r8 | [M5.06](../../../docs/architecture/match-analysis/M5.md#q06) 最长已证连续（毫秒） | 待验 | ？ | 联核 2a 2b 2d | action.active、action.unseen、obs.valid、pattern.pool、src.rules |
| I09 pattern.idle_ms | r8 | [M5.07](../../../docs/architecture/match-analysis/M5.md#q07) 已证间歇（毫秒序列） | 待验 | ？ | 联核 2a 2b 2d | action.active、action.pauses、action.unseen、job.mode、obs.valid、pattern.pool、src.rules |
| I09 pattern.compact_delta | r8 | [M5.08](../../../docs/architecture/match-analysis/M5.md#q08) 收拢距离（格） | 待验 | ？ | 联核 2a 2b 2d | obj.generation、obj.xy、obs.point、pattern.pool、space.center_tiles、src.rules |
| I09 pattern.extent | 侧增 | [M5.08](../../../docs/architecture/match-analysis/M5.md#q08) 占区前后（平方格对） | 待验 | ？ | 联核 2a 2b 2d | obj.generation、obj.xy、obs.point、pattern.pool、space.center_tiles、src.rules |
| I09 pattern.spread_delta | r8 | [M5.09](../../../docs/architecture/match-analysis/M5.md#q09) 外扩距离（格） | 待验 | ？ | 联核 2a 2b 2d | obj.generation、obs.point、pattern.pool、space.center_tiles、src.rules |
| I09 pattern.transfer | r8 | [M5.10](../../../docs/architecture/match-analysis/M5.md#q10) 转移（来源、去向与时间界） | 待验 | ？ | 联核 2a 2b 2d | action.previous、obj.generation、obj.owner、obj.xy、obs.point、pattern.pool、src.rules、state.ledger |
| I09 pattern.skew_ms | r8 | [M5.11](../../../docs/architecture/match-analysis/M5.md#q11) 抵达离差（毫秒） | 待验 | ？ | 联核 2a 2b 2d | action.end_ms、action.outcome、action.target、event.time_error、obj.xy、obs.error_ms、obs.point、pattern.pool、src.rules |
| I09 pattern.substitution | r8 | [M5.12](../../../docs/architecture/match-analysis/M5.md#q12) 替代关系（前后引用） | 待验 | ？ | 联核 2a 2b 2d | action.active、action.kind、action.outcome、action.target、pattern.order、pattern.pool、src.rules |
| I09 pattern.gain | r8 | [M5.13](../../../docs/architecture/match-analysis/M5.md#q13) 投入增量（主体毫秒每毫秒） | 待验 | ？ | 联核 2a 2b 2d | action.active、action.actor、action.unseen、obs.valid、pattern.pool、src.rules |
| I09 pattern.decay | r8 | [M5.14](../../../docs/architecture/match-analysis/M5.md#q14) 投入减量（主体毫秒每毫秒） | 待验 | ？ | 联核 2a 2b 2d | action.active、action.actor、action.unseen、obs.valid、pattern.pool、src.rules |
| I09 pattern.conditional | r8 | [M5.15](../../../docs/architecture/match-analysis/M5.md#q15) 触发响应（成员对与时间界） | 待验 | ？ | 联核 2a 2b 2d | action.links、action.start_ms、opportunity.response、opportunity.windows、pattern.pool、src.rules |
| I09 pattern.absent | r8 | [M5.16](../../../docs/architecture/match-analysis/M5.md#q16) 已证未出现（布尔） | 待验 | ？ | 联核 2a 2b 2d | action.account、opportunity.response、opportunity.windows、pattern.pool、src.rules、track.coverage |
| I09 pattern.search | r8 | [M5.16](../../../docs/architecture/match-analysis/M5.md#q16) 负查询（范围及依赖） | 待验 | ？ | 联核 2a 2b 2d | action.account、opportunity.response、opportunity.windows、pattern.pool、src.rules、track.coverage |
| I09 pattern.hits | r8 | [M5.17](../../../docs/architecture/match-analysis/M5.md#q17) 唯一命中（引用集） | 待验 | ？ | 联核 2a 2b 2d | action.pending、pattern.absent、pattern.compact_delta、pattern.conditional、pattern.coobserved、pattern.decay、pattern.gain、pattern.idle_ms、pattern.longest_ms、pattern.order、pattern.parallel、pattern.pool、pattern.repeat_count、pattern.scope、pattern.skew_ms、pattern.spread_delta、pattern.substitution、pattern.transfer、src.query |
| I09 pattern.residual | r8 | [M5.17](../../../docs/architecture/match-analysis/M5.md#q17) 残余（成员与原因集） | 待验 | ？ | 联核 2a 2b 2d | action.pending、pattern.absent、pattern.compact_delta、pattern.conditional、pattern.coobserved、pattern.decay、pattern.gain、pattern.idle_ms、pattern.longest_ms、pattern.order、pattern.parallel、pattern.pool、pattern.repeat_count、pattern.scope、pattern.skew_ms、pattern.spread_delta、pattern.substitution、pattern.transfer、src.query |
| I09 pattern.unscanned | r8 | [M5.17](../../../docs/architecture/match-analysis/M5.md#q17) 未扫范围（分片集） | 待验 | ？ | 联核 2a 2b 2d | action.pending、pattern.absent、pattern.compact_delta、pattern.conditional、pattern.coobserved、pattern.decay、pattern.gain、pattern.idle_ms、pattern.longest_ms、pattern.order、pattern.parallel、pattern.pool、pattern.repeat_count、pattern.scope、pattern.skew_ms、pattern.spread_delta、pattern.substitution、pattern.transfer、src.query |

## M6

| 需求及键 | 范围 | r7 定义与单位 | 计算 | 局值 | 区分所需 | 直接上游 |
|---|---|---|---|---|---|---|
| I10 phase.anchors | r8 | [M6.01](../../../docs/architecture/match-analysis/M6.md#q01) 锚点（引用与毫秒） | 待验 | ？ | 联核 6a 6c 6d | action.end_ms、action.start_ms、event.age_done、event.end_signal、match.roster、match.sides、match.start_ms、obj.xy、obs.point、pattern.hits、src.query、src.rules、state.age、track.gaps、track.observed_bounds |
| I10 phase.uncertain | r8 | [M6.01](../../../docs/architecture/match-analysis/M6.md#q01) 待定位边界（毫秒界集） | 待验 | ？ | 联核 6a 6c 6d | action.end_ms、action.start_ms、event.age_done、event.end_signal、match.roster、match.sides、match.start_ms、obj.xy、obs.point、pattern.hits、src.query、src.rules、state.age、track.gaps、track.observed_bounds |
| I10 phase.gaps | r8 | [M6.02](../../../docs/architecture/match-analysis/M6.md#q02) 空白（区间及原因） | 待验 | ？ | 联核 6a 6c 6d | obs.valid、phase.anchors、phase.uncertain、src.query、track.coverage、track.gaps |
| I10 phase.spans | r8 | [M6.02](../../../docs/architecture/match-analysis/M6.md#q02) 可证分段（区间集） | 待验 | ？ | 联核 6a 6c 6d | obs.valid、phase.anchors、phase.uncertain、src.query、track.coverage、track.gaps |
| I10 phase.changes | r8 | [M6.03](../../../docs/architecture/match-analysis/M6.md#q03) 段内变化（带单位向量） | 待验 | ？ | 联核 6a 6c 6d | anomaly.changes、army.ready、balance.stock、build.elapsed_ms、effort.worker_ms、fight.losses、input.rate、load.opportunities、load.peak、opportunity.response、pattern.hits、phase.spans、pop.last、prod.utilization、resource.gather_ms、sample.coverage、sight.visible、space.reachable、src.query、state.stock_mean、stock.at、stock.first、stock.last、team.joint_ms、tech.count、tempo.spacing、zone.control、zone.held_ms |
| I10 phase.measures | r8 | [M6.03](../../../docs/architecture/match-analysis/M6.md#q03) 分段指标（24 引用集） | 待验 | ？ | 联核 6a 6c 6d | anomaly.changes、army.ready、balance.stock、build.elapsed_ms、effort.worker_ms、fight.losses、input.rate、load.opportunities、load.peak、opportunity.response、pattern.hits、phase.spans、pop.last、prod.utilization、resource.gather_ms、sample.coverage、sight.visible、space.reachable、src.query、state.stock_mean、stock.at、stock.first、stock.last、team.joint_ms、tech.count、tempo.spacing、zone.control、zone.held_ms |
| I10 phase.structures | 侧增 | [M6.03](../../../docs/architecture/match-analysis/M6.md#q03) 结构分布（分类次数） | 待验 | ？ | 联核 6a 6c 6d | anomaly.changes、army.ready、balance.stock、build.elapsed_ms、effort.worker_ms、fight.losses、input.rate、load.opportunities、load.peak、opportunity.response、pattern.hits、phase.spans、pop.last、prod.utilization、resource.gather_ms、sample.coverage、sight.visible、space.reachable、src.query、state.stock_mean、stock.at、stock.first、stock.last、team.joint_ms、tech.count、tempo.spacing、zone.control、zone.held_ms |
| I10 phase.common | r8 | [M6.04](../../../docs/architecture/match-analysis/M6.md#q04) 共同有效窗（分指标区间集） | 待验 | ？ | 联核 6a 6c 6d | match.sides、match.view、obs.valid、phase.gaps、phase.spans、src.query、track.aligned |
| I10 phase.excluded | r8 | [M6.04](../../../docs/architecture/match-analysis/M6.md#q04) 不可比（原因集） | 待验 | ？ | 联核 6a 6c 6d | match.sides、match.view、obs.valid、phase.gaps、phase.spans、src.query、track.aligned |
| I10 phase.diff | r8 | [M6.05](../../../docs/architecture/match-analysis/M6.md#q05) 共同窗差（带单位及界） | 待验 | ？ | 联核 6a 6c 6d | balance.capacity、balance.force、balance.stock、effort.worker_ms、phase.common、phase.measures、phase.spans、src.rules、tempo.age_bound、tempo.age_diff_ms、zone.held_ms |
| I10 phase.direction | 间接 | [M6.05](../../../docs/architecture/match-analysis/M6.md#q05) 领先方向（枚举） | 待验 | ？ | 联核 6a 6c 6d | balance.capacity、balance.force、balance.stock、effort.worker_ms、phase.common、phase.measures、phase.spans、src.rules、tempo.age_bound、tempo.age_diff_ms、zone.held_ms |
| I10 phase.candidates | r8 | [M6.06](../../../docs/architecture/match-analysis/M6.md#q06) 未确认变化（原因与时段） | 待验 | ？ | 联核 6a 6c 6d | phase.common、phase.diff、phase.direction、phase.gaps、phase.measures、src.query、src.rules |
| I10 phase.change_bound | r8 | [M6.06](../../../docs/architecture/match-analysis/M6.md#q06) 变点范围（毫秒界） | 待验 | ？ | 联核 6a 6c 6d | phase.common、phase.diff、phase.direction、phase.gaps、phase.measures、src.query、src.rules |
| I10 phase.confirmed_ms | r8 | [M6.06](../../../docs/architecture/match-analysis/M6.md#q06) 确认时刻（毫秒） | 待验 | ？ | 联核 6a 6c 6d | phase.common、phase.diff、phase.direction、phase.gaps、phase.measures、src.query、src.rules |
| I10 phase.context | r8 | [M6.07](../../../docs/architecture/match-analysis/M6.md#q07) 同期事实（引用集） | 待验 | ？ | 联核 6a 6c 6d | action.active、action.id、action.pending、match.sides、pattern.hits、pattern.residual、phase.anchors、phase.change_bound、phase.confirmed_ms、phase.excluded、phase.structures、src.rules、track.gaps |
| I10 phase.interference | r8 | [M6.07](../../../docs/architecture/match-analysis/M6.md#q07) 干扰项（类型与证据） | 待验 | ？ | 联核 6a 6c 6d | action.active、action.id、action.pending、match.sides、pattern.hits、pattern.residual、phase.anchors、phase.change_bound、phase.confirmed_ms、phase.excluded、phase.structures、src.rules、track.gaps |
| I10 phase.line_lag | r8 | [M6.07](../../../docs/architecture/match-analysis/M6.md#q07) 跨线变点差（毫秒界） | 待验 | ？ | 联核 6a 6c 6d | action.active、action.id、action.pending、match.sides、pattern.hits、pattern.residual、phase.anchors、phase.change_bound、phase.confirmed_ms、phase.excluded、phase.structures、src.rules、track.gaps |

## M7

| 需求及键 | 范围 | r7 定义与单位 | 计算 | 局值 | 区分所需 | 直接上游 |
|---|---|---|---|---|---|---|
| I11 outcome.channels | 间接 | [M7.01](../../../docs/architecture/match-analysis/M7.md#q01) 适用通道（集合） | 待验 | ？ | 联核 7d | match.identity、match.roster、match.ruleset、match.sides、match.source_set、src.context、src.query |
| I11 outcome.parties | 间接 | [M7.01](../../../docs/architecture/match-analysis/M7.md#q01) 参赛及胜负主体（引用组） | 待验 | ？ | 联核 7d | match.identity、match.roster、match.ruleset、match.sides、match.source_set、src.context、src.query |
| I11 outcome.end_candidates | 间接 | [M7.02](../../../docs/architecture/match-analysis/M7.md#q02) 终止证据（候选组） | 待验 | ？ | 联核 7d | event.end_signal、event.exit、obs.point、outcome.parties、src.rules、state.result_raw、track.error_ms、track.observed_bounds |
| I11 outcome.end_ms | 间接 | [M7.02](../../../docs/architecture/match-analysis/M7.md#q02) 已核终止（毫秒） | 待验 | 缺 | 联核 7d | event.end_signal、event.exit、obs.point、outcome.parties、src.rules、state.result_raw、track.error_ms、track.observed_bounds |
| I11 outcome.last_seen | 间接 | [M7.02](../../../docs/architecture/match-analysis/M7.md#q02) 末次观察（各轨毫秒） | 待验 | 709813 ms（M7） | 联核 7d | event.end_signal、event.exit、obs.point、outcome.parties、src.rules、state.result_raw、track.error_ms、track.observed_bounds |
| I11 outcome.duration_ms | 间接 | [M7.03](../../../docs/architecture/match-analysis/M7.md#q03) 游戏时长（毫秒） | 待验 | 缺 | 联核 7d | match.start_ms、obs.point、outcome.end_ms、outcome.last_seen、src.rules、state.result_raw、track.aligned |
| I11 outcome.seats | 间接 | [M7.04](../../../docs/architecture/match-analysis/M7.md#q04) 席位结局（原因、时刻与引用） | 待验 | ？ | 联核 7d | event.exit、event.time_ms、match.sides、outcome.parties、src.rules、state.result_raw |
| I11 outcome.game | r8 | [M7.05](../../../docs/architecture/match-analysis/M7.md#q05) 局内结果（逐方枚举） | 待验 | 缺 | 联核 7d | event.end_signal、match.ruleset、outcome.channels、outcome.end_candidates、outcome.parties、outcome.seats、src.context、src.rules、state.result_raw |
| I11 outcome.game_cause | 间接 | [M7.05](../../../docs/architecture/match-analysis/M7.md#q05) 局内结束条件（分项代码） | 待验 | ？ | 联核 7d | event.end_signal、match.ruleset、outcome.channels、outcome.end_candidates、outcome.parties、outcome.seats、src.context、src.rules、state.result_raw |
| I11 outcome.decisions | 间接 | [M7.06](../../../docs/architecture/match-analysis/M7.md#q06) 有效裁定（引用与修订） | 待验 | ？ | 联核 7d | outcome.channels、outcome.parties、src.query、src.rules、src.ruling |
| I11 outcome.ruling | r8 | [M7.06](../../../docs/architecture/match-analysis/M7.md#q06) 赛事结果（逐方枚举） | 待验 | 缺 | 联核 7d | outcome.channels、outcome.parties、src.query、src.rules、src.ruling |
| I11 outcome.ruling_cause | 间接 | [M7.06](../../../docs/architecture/match-analysis/M7.md#q06) 裁定依据（分项代码） | 待验 | ？ | 联核 7d | outcome.channels、outcome.parties、src.query、src.rules、src.ruling |
| I11 outcome.conflicts | r8 | [M7.07](../../../docs/architecture/match-analysis/M7.md#q07) 冲突项（字段和证据组） | 待验 | ？ | 联核 7d | outcome.decisions、outcome.game、outcome.parties、outcome.ruling、src.context、src.rules、state.result_raw |
| I11 outcome.ranks | r8 | [M7.07](../../../docs/architecture/match-analysis/M7.md#q07) 名次及并列组（逐通道序数） | 待验 | ？ | 联核 7d | outcome.decisions、outcome.game、outcome.parties、outcome.ruling、src.context、src.rules、state.result_raw |
| I11 outcome.final | r8 | [M7.08](../../../docs/architecture/match-analysis/M7.md#q08) 终局指标（24 引用组） | 待验 | 缺 | 联核 7d | event.order、fight.losses、input.commands、match.start_ms、outcome.end_ms、pop.at、prod.completed、sample.coverage、src.query、src.rules、stock.at、tech.count |
| I11 outcome.final_gaps | 间接 | [M7.08](../../../docs/architecture/match-analysis/M7.md#q08) 终值缺项（原因及最近证据） | 待验 | ？ | 联核 7d | event.order、fight.losses、input.commands、match.start_ms、outcome.end_ms、pop.at、prod.completed、sample.coverage、src.query、src.rules、stock.at、tech.count |
| I11 outcome.reveal | r8 | [M7.09](../../../docs/architecture/match-analysis/M7.md#q09) 获准揭晓（用途与时间界） | 待验 | ？ | 联核 7d | outcome.conflicts、outcome.decisions、outcome.duration_ms、outcome.end_ms、outcome.final、outcome.final_gaps、outcome.game、outcome.game_cause、outcome.ranks、outcome.ruling、outcome.ruling_cause、outcome.seats、src.context、src.query |
| I11 outcome.status | r8 | [M7.09](../../../docs/architecture/match-analysis/M7.md#q09) 核验状态（按通道和字段） | 待验 | ？ | 联核 7d | outcome.conflicts、outcome.decisions、outcome.duration_ms、outcome.end_ms、outcome.final、outcome.final_gaps、outcome.game、outcome.game_cause、outcome.ranks、outcome.ruling、outcome.ruling_cause、outcome.seats、src.context、src.query |

## 仍需比赛侧核实的限制

- I04、I05 和 I08 的预留口径、实际送达、进度与产物绑定须用字段证据验证，不能因目录存在就断言该局可用。I09 的 O0 分母随授权与版本重建，旧包条数不通用。
- I06 的同窗统计不能依靠切割全局总量。I10 的发生界不等于确认时刻。阶段对齐必须重核共同有效窗，交集为空不比较。
- I11 和所有能透出结局的输入禁止进入过程，即使其间接来源属于 M1、M2。若同一源兼供两种用途，生成独立的脱敏过程投影，只保留已可见非结局事实。
- B–E 按 I 编号加案例，F 比对同一事实口径、生产者、样值、变更影响及反例。缺实证只交条件性设计。若证据不足以支撑核心判断，不能宣布实局贯通。
