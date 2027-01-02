# 实体关系双向索引 · r4

[总目录](README.md) · [关系与失效约束](common.md) · [复合属性](structures.md)

源端负责写入。按目标找到左列，再点击右列的“源编号.字段”回到源端，查看引用的范围、正反数量和业务校验。每行只计算有明确类型的引用。还要合并下表通用入口与[共用范围](common.md)内的前版、署名及权限路径。此处的数量是字段数，不是实际记录数。

## 适用于多个类型的入口

| 来源字段 | 目标限制 | 每源数量 | 每目标反向数量 |
|---|---|---|---|
| [06.subject](01-meta.md#e-06) | 起点 | 1 | 0..多 |
| [06.object](01-meta.md#e-06) | 终点 | 1 | 0..多 |
| [58.subject](07-analysis.md#e-58) | 须满足定义粒度 | 1 | 0..多 |
| [N23.targets](08-execution.md#e-n23) | 获准的待分析对象 | 1..多 | 0..多 |
| [N21.subject](08-execution.md#e-n21) | 须在任务范围内 | 1 | 0..多 |
| [N22.subject](08-execution.md#e-n22) | 本次对象 | 1 | 0..多 |
| [66.consumer](08-execution.md#e-66) | 受影响对象或扫描运行 | 1 | 0..多 |
| [66.input](08-execution.md#e-66) | 输入修订，负查询指被扫描的源快照 | 1 | 0..多 |
| [N26.subject](08-execution.md#e-n26) | 问题所在对象 | 1 | 0..多 |
| [N27.subject](08-execution.md#e-n27) | 变更、知识、标注或内容修订 | 1 | 0..多 |
| [N37.resource](10-access.md#e-n37) | 获准对象或空间 | 1 | 0..多 |
| [ER07.target](10-access.md#e-er07) | 受管目标 | 1 | 0..多 |

通用入口经过实际类型、用途、证据与许可过滤。06 的两端按关系词表，58 按特征粒度，N23、N21、N22 按任务和维度类型，66 按实际依赖，N26、N27 按问题与评审范围，N37、ER07 按可管辖资源。它们不表示任意对象都能建立任意关系。

## 按目标反查

例如 36 引用 32 可从 32 的行找到 36.opportunity。要查谁对 36 产生特征，还要用上方的 58.subject。关系字段为多选目标时，基数适用于目标的并集。

### 01　领域元模型

| 目标 | 具名入口数 | 引用方与维护字段 |
|---|---:|---|
| [01 金字塔](01-meta.md#e-01) | 3 | [02.pyramid](01-meta.md#e-02)、[63.affected](08-execution.md#e-63)、[64.definitions](08-execution.md#e-64) |
| [02 层级](01-meta.md#e-02) | 9 | [02.inputs](01-meta.md#e-02)、[02.projection](01-meta.md#e-02)、[03.level](01-meta.md#e-03)、[04.level](01-meta.md#e-04)、[N01.levels](01-meta.md#e-n01)、[52.level](07-analysis.md#e-52)、[60.level](07-analysis.md#e-60)、[63.affected](08-execution.md#e-63)、[64.definitions](08-execution.md#e-64) |
| [03 实体子类型](01-meta.md#e-03) | 6 | [03.parent](01-meta.md#e-03)、[04.subtypes](01-meta.md#e-04)、[N18.types](05-tactics.md#e-n18)、[60.subtypes](07-analysis.md#e-60)、[63.affected](08-execution.md#e-63)、[64.definitions](08-execution.md#e-64) |
| [04 层级属性](01-meta.md#e-04) | 2 | [63.affected](08-execution.md#e-63)、[64.definitions](08-execution.md#e-64) |
| [N01 分类方案](01-meta.md#e-n01) | 3 | [N02.taxonomy](01-meta.md#e-n02)、[63.affected](08-execution.md#e-63)、[64.definitions](08-execution.md#e-64) |
| [N02 分类项](01-meta.md#e-n02) | 7 | [03.categories](01-meta.md#e-03)、[N02.parent](01-meta.md#e-n02)、[N02.successor](01-meta.md#e-n02)、[25.tags](04-match.md#e-25)、[56.categories](07-analysis.md#e-56)、[63.affected](08-execution.md#e-63)、[64.definitions](08-execution.md#e-64) |
| [06 实体关系](01-meta.md#e-06) | 1 | [N22.relations](08-execution.md#e-n22) |

### 02　游戏基础数据

| 目标 | 具名入口数 | 引用方与维护字段 |
|---|---:|---|
| [N03 游戏构建](02-game.md#e-n03) | 13 | [N03.predecessor](02-game.md#e-n03)、[08.build](02-game.md#e-08)、[N04.build](02-game.md#e-n04)、[10.build](02-game.md#e-10)、[N05.build](02-game.md#e-n05)、[11.build](02-game.md#e-11)、[12.build](02-game.md#e-12)、[09.build](02-game.md#e-09)、[N06.build](02-game.md#e-n06)、[N07.build](02-game.md#e-n07)、[19.build](04-match.md#e-19)、[20.build](04-match.md#e-20)、[44.builds](06-knowledge.md#e-44) |
| [08 规则包](02-game.md#e-08) | 6 | [N09.games](03-competition.md#e-n09)、[14.rules](03-competition.md#e-14)、[20.rules](04-match.md#e-20)、[28.ruleset_ref](04-match.md#e-28)、[40.win_conditions](05-tactics.md#e-40)、[N34.rules](09-applications.md#e-n34) |
| [N04 规则条目](02-game.md#e-n04) | 8 | [08.rules](02-game.md#e-08)、[10.bonuses](02-game.md#e-10)、[N05.effects](02-game.md#e-n05)、[11.abilities](02-game.md#e-11)、[12.effects](02-game.md#e-12)、[N06.transfers](02-game.md#e-n06)、[N07.modifiers](02-game.md#e-n07)、[44.rules](06-knowledge.md#e-44) |
| [10 文明](02-game.md#e-10) | 2 | [17.civilization](03-competition.md#e-17)、[N13.target](03-competition.md#e-n13) |
| [N05 科技](02-game.md#e-n05) | 4 | [10.technologies](02-game.md#e-10)、[N05.requires](02-game.md#e-n05)、[12.researches](02-game.md#e-12)、[25.targets](04-match.md#e-25) |
| [11 单位类型](02-game.md#e-11) | 3 | [10.units](02-game.md#e-10)、[12.trains](02-game.md#e-12)、[18.archetype](04-match.md#e-18) |
| [12 建筑类型](02-game.md#e-12) | 2 | [10.buildings](02-game.md#e-10)、[18.archetype](04-match.md#e-18) |
| [09 地图类型](02-game.md#e-09) | 4 | [N10.eligible_maps](03-competition.md#e-n10)、[N13.target](03-competition.md#e-n13)、[N15.template](04-match.md#e-n15)、[20.map](04-match.md#e-20) |
| [N06 资源类型](02-game.md#e-n06) | 3 | [09.resources](02-game.md#e-09)、[18.archetype](04-match.md#e-18)、[N33.resource](09-applications.md#e-n33) |
| [N07 地形类型](02-game.md#e-n07) | 2 | [09.terrains](02-game.md#e-09)、[N15.terrain](04-match.md#e-n15) |

### 03　赛事与对局

| 目标 | 具名入口数 | 引用方与维护字段 |
|---|---:|---|
| [N08 赛事](03-competition.md#e-n08) | 2 | [13.competition](03-competition.md#e-13)、[N11.competition](03-competition.md#e-n11) |
| [N09 赛制](03-competition.md#e-n09) | 7 | [N08.formats](03-competition.md#e-n08)、[13.format](03-competition.md#e-13)、[N10.format](03-competition.md#e-n10)、[N11.format](03-competition.md#e-n11)、[N13.policy](03-competition.md#e-n13)、[N14.format](03-competition.md#e-n14)、[73.format](09-applications.md#e-73) |
| [13 系列赛](03-competition.md#e-13) | 3 | [N10.series](03-competition.md#e-n10)、[N13.series](03-competition.md#e-n13)、[73.series](09-applications.md#e-73) |
| [N10 赛程局位](03-competition.md#e-n10) | 4 | [14.slot](03-competition.md#e-14)、[N13.slot](03-competition.md#e-n13)、[N14.slot](03-competition.md#e-n14)、[73.slot](09-applications.md#e-73) |
| [15 玩家](03-competition.md#e-15) | 12 | [13.parties](03-competition.md#e-13)、[N11.party](03-competition.md#e-n11)、[N11.eligible](03-competition.md#e-n11)、[ER01.player](03-competition.md#e-er01)、[N13.actor](03-competition.md#e-n13)、[51.subject](06-knowledge.md#e-51)、[72.subject](09-applications.md#e-72)、[73.sides](09-applications.md#e-73)、[N32.assignees](09-applications.md#e-n32)、[N32.substitutes](09-applications.md#e-n32)、[N33.owner](09-applications.md#e-n33)、[N35.players](10-access.md#e-n35) |
| [16 队伍](03-competition.md#e-16) | 10 | [13.parties](03-competition.md#e-13)、[N11.party](03-competition.md#e-n11)、[N12.teams](03-competition.md#e-n12)、[N13.actor](03-competition.md#e-n13)、[20.teams](04-match.md#e-20)、[51.subject](06-knowledge.md#e-51)、[72.subject](09-applications.md#e-72)、[73.sides](09-applications.md#e-73)、[N33.owner](09-applications.md#e-n33)、[N36.team](10-access.md#e-n36) |
| [N11 报名阵容](03-competition.md#e-n11) | 1 | [ER01.roster](03-competition.md#e-er01) |
| [ER01 出场记录](03-competition.md#e-er01) | 0 | 从通用入口或共用范围反查 |
| [14 对局](03-competition.md#e-14) | 12 | [N12.match](03-competition.md#e-n12)、[17.match](03-competition.md#e-17)、[N14.match](03-competition.md#e-n14)、[N15.match](04-match.md#e-n15)、[18.match](04-match.md#e-18)、[20.match](04-match.md#e-20)、[24.subject](04-match.md#e-24)、[28.match](04-match.md#e-28)、[N20.matches](06-knowledge.md#e-n20)、[42.match](06-knowledge.md#e-42)、[N29.match](09-applications.md#e-n29)、[72.matches](09-applications.md#e-72) |
| [N12 当局阵营](03-competition.md#e-n12) | 21 | [17.side](03-competition.md#e-17)、[18.owners](04-match.md#e-18)、[22.actors](04-match.md#e-22)、[22.targets](04-match.md#e-22)、[23.subject](04-match.md#e-23)、[23.owner](04-match.md#e-23)、[24.subject](04-match.md#e-24)、[25.actor](04-match.md#e-25)、[25.targets](04-match.md#e-25)、[27.owner](04-match.md#e-27)、[28.sides](04-match.md#e-28)、[N17.viewer](05-tactics.md#e-n17)、[32.actor](05-tactics.md#e-32)、[33.target](05-tactics.md#e-33)、[N18.actor](05-tactics.md#e-n18)、[36.owner](05-tactics.md#e-36)、[38.owner](05-tactics.md#e-38)、[39.owner](05-tactics.md#e-39)、[40.owner](05-tactics.md#e-40)、[42.actor](06-knowledge.md#e-42)、[N33.owner](09-applications.md#e-n33) |
| [17 席位](03-competition.md#e-17) | 23 | [ER01.seat](03-competition.md#e-er01)、[18.owners](04-match.md#e-18)、[20.seats](04-match.md#e-20)、[22.actors](04-match.md#e-22)、[22.targets](04-match.md#e-22)、[23.subject](04-match.md#e-23)、[23.owner](04-match.md#e-23)、[24.subject](04-match.md#e-24)、[25.actor](04-match.md#e-25)、[25.targets](04-match.md#e-25)、[27.owner](04-match.md#e-27)、[28.seats](04-match.md#e-28)、[N17.viewer](05-tactics.md#e-n17)、[32.actor](05-tactics.md#e-32)、[33.target](05-tactics.md#e-33)、[N18.actor](05-tactics.md#e-n18)、[36.owner](05-tactics.md#e-36)、[38.owner](05-tactics.md#e-38)、[39.owner](05-tactics.md#e-39)、[40.owner](05-tactics.md#e-40)、[42.actor](06-knowledge.md#e-42)、[N32.assignees](09-applications.md#e-n32)、[N33.owner](09-applications.md#e-n33) |
| [N13 禁选记录](03-competition.md#e-n13) | 0 | 从通用入口或共用范围反查 |
| [N14 赛事裁定](03-competition.md#e-n14) | 2 | [N14.replaces](03-competition.md#e-n14)、[28.decision_ref](04-match.md#e-28) |

### 04　比赛数据 · M0–M7

| 目标 | 具名入口数 | 引用方与维护字段 |
|---|---:|---|
| [19 来源材料](04-match.md#e-19) | 7 | [N16.source](04-match.md#e-n16)、[20.sources](04-match.md#e-20)、[28.source_refs](04-match.md#e-28)、[65.source](08-execution.md#e-65)、[N28.target](08-execution.md#e-n28)、[N29.sources](09-applications.md#e-n29)、[N38.target](10-access.md#e-n38) |
| [N16 数据轨道](04-match.md#e-n16) | 5 | [20.tracks](04-match.md#e-20)、[22.track](04-match.md#e-22)、[23.track](04-match.md#e-23)、[65.track](08-execution.md#e-65)、[N29.tracks](09-applications.md#e-n29) |
| [21 比赛事实版本](04-match.md#e-21) | 6 | [N17.facts](05-tactics.md#e-n17)、[N18.facts](05-tactics.md#e-n18)、[35.facts](05-tactics.md#e-35)、[N28.target](08-execution.md#e-n28)、[69.facts](09-applications.md#e-69)、[N38.target](10-access.md#e-n38) |
| [N15 局内地图](04-match.md#e-n15) | 6 | [21.members](04-match.md#e-21)、[23.subject](04-match.md#e-23)、[24.subject](04-match.md#e-24)、[25.targets](04-match.md#e-25)、[33.target](05-tactics.md#e-33)、[42.source](06-knowledge.md#e-42) |
| [18 局内对象](04-match.md#e-18) | 13 | [21.members](04-match.md#e-21)、[22.actors](04-match.md#e-22)、[22.targets](04-match.md#e-22)、[23.subject](04-match.md#e-23)、[23.visible](04-match.md#e-23)、[24.subject](04-match.md#e-24)、[25.actor](04-match.md#e-25)、[25.targets](04-match.md#e-25)、[33.target](05-tactics.md#e-33)、[42.actor](06-knowledge.md#e-42)、[42.source](06-knowledge.md#e-42)、[70.target](09-applications.md#e-70)、[N33.facility](09-applications.md#e-n33) |
| [20 M0·比赛清单](04-match.md#e-20) | 2 | [21.manifest](04-match.md#e-21)、[42.source](06-knowledge.md#e-42) |
| [22 M1·比赛事件](04-match.md#e-22) | 10 | [21.members](04-match.md#e-21)、[24.contributions](04-match.md#e-24)、[25.orders](04-match.md#e-25)、[27.anchors](04-match.md#e-27)、[N17.signals](05-tactics.md#e-n17)、[32.signal](05-tactics.md#e-32)、[N18.members](05-tactics.md#e-n18)、[39.pivots](05-tactics.md#e-39)、[42.source](06-knowledge.md#e-42)、[70.target](09-applications.md#e-70) |
| [23 M2·状态观测](04-match.md#e-23) | 9 | [21.members](04-match.md#e-21)、[24.contributions](04-match.md#e-24)、[25.observations](04-match.md#e-25)、[26.members](04-match.md#e-26)、[27.anchors](04-match.md#e-27)、[N17.signals](05-tactics.md#e-n17)、[32.signal](05-tactics.md#e-32)、[N18.members](05-tactics.md#e-n18)、[42.source](06-knowledge.md#e-42) |
| [24 M3·统计指标](04-match.md#e-24) | 4 | [21.members](04-match.md#e-21)、[27.measures](04-match.md#e-27)、[28.final_metrics](04-match.md#e-28)、[42.source](06-knowledge.md#e-42) |
| [25 M4·原子行为](04-match.md#e-25) | 11 | [21.members](04-match.md#e-21)、[24.contributions](04-match.md#e-24)、[25.preceding](04-match.md#e-25)、[26.members](04-match.md#e-26)、[27.anchors](04-match.md#e-27)、[N18.members](05-tactics.md#e-n18)、[36.actions](05-tactics.md#e-36)、[39.pivots](05-tactics.md#e-39)、[42.source](06-knowledge.md#e-42)、[45.actions](06-knowledge.md#e-45)、[70.target](09-applications.md#e-70) |
| [26 M5·行为模式](04-match.md#e-26) | 7 | [21.members](04-match.md#e-21)、[24.contributions](04-match.md#e-24)、[27.anchors](04-match.md#e-27)、[N18.members](05-tactics.md#e-n18)、[34.target](05-tactics.md#e-34)、[36.patterns](05-tactics.md#e-36)、[42.source](06-knowledge.md#e-42) |
| [27 M6·阶段局势](04-match.md#e-27) | 5 | [21.members](04-match.md#e-21)、[27.baseline](04-match.md#e-27)、[39.phases](05-tactics.md#e-39)、[39.pivots](05-tactics.md#e-39)、[42.source](06-knowledge.md#e-42) |
| [28 M7·终局结算](04-match.md#e-28) | 3 | [21.members](04-match.md#e-21)、[34.outcome_ref](05-tactics.md#e-34)、[42.source](06-knowledge.md#e-42) |

### 05　战术数据 · L0–L7

| 目标 | 具名入口数 | 引用方与维护字段 |
|---|---:|---|
| [N17 决策信息快照](05-tactics.md#e-n17) | 6 | [32.context](05-tactics.md#e-32)、[34.context](05-tactics.md#e-34)、[35.members](05-tactics.md#e-35)、[36.context](05-tactics.md#e-36)、[71.context](09-applications.md#e-71)、[N34.source](09-applications.md#e-n34) |
| [32 决策机会](05-tactics.md#e-32) | 6 | [33.opportunity](05-tactics.md#e-33)、[34.target](05-tactics.md#e-34)、[35.members](05-tactics.md#e-35)、[36.opportunity](05-tactics.md#e-36)、[N20.opportunities](06-knowledge.md#e-n20)、[42.opportunity](06-knowledge.md#e-42) |
| [33 决策选项](05-tactics.md#e-33) | 4 | [35.members](05-tactics.md#e-35)、[36.options](05-tactics.md#e-36)、[36.chosen](05-tactics.md#e-36)、[39.alternatives](05-tactics.md#e-39) |
| [N18 战术候选](05-tactics.md#e-n18) | 6 | [34.target](05-tactics.md#e-34)、[35.members](05-tactics.md#e-35)、[36.candidates](05-tactics.md#e-36)、[ER02.members](06-knowledge.md#e-er02)、[ER02.representatives](06-knowledge.md#e-er02)、[ER02.outliers](06-knowledge.md#e-er02) |
| [34 分析判断](05-tactics.md#e-34) | 2 | [35.judgments](05-tactics.md#e-35)、[N22.judgments](08-execution.md#e-n22) |
| [35 战术分析版本](05-tactics.md#e-35) | 4 | [42.source](06-knowledge.md#e-42)、[N28.target](08-execution.md#e-n28)、[69.analysis](09-applications.md#e-69)、[N38.target](10-access.md#e-n38) |
| [36 L3·独立战术点](05-tactics.md#e-36) | 7 | [34.target](05-tactics.md#e-34)、[35.members](05-tactics.md#e-35)、[37.points](05-tactics.md#e-37)、[38.members](05-tactics.md#e-38)、[39.members](05-tactics.md#e-39)、[42.source](06-knowledge.md#e-42)、[70.target](09-applications.md#e-70) |
| [37 L4·战术组合](05-tactics.md#e-37) | 5 | [34.target](05-tactics.md#e-34)、[35.members](05-tactics.md#e-35)、[38.members](05-tactics.md#e-38)、[39.members](05-tactics.md#e-39)、[42.source](06-knowledge.md#e-42) |
| [38 L5·高级聚合战术](05-tactics.md#e-38) | 4 | [34.target](05-tactics.md#e-34)、[35.members](05-tactics.md#e-35)、[39.members](05-tactics.md#e-39)、[42.source](06-knowledge.md#e-42) |
| [39 L6·阶段战略](05-tactics.md#e-39) | 6 | [34.target](05-tactics.md#e-34)、[35.members](05-tactics.md#e-35)、[40.stages](05-tactics.md#e-40)、[40.opposing](05-tactics.md#e-40)、[42.source](06-knowledge.md#e-42)、[50.routes](06-knowledge.md#e-50) |
| [40 L7·全局战略](05-tactics.md#e-40) | 4 | [34.target](05-tactics.md#e-34)、[35.members](05-tactics.md#e-35)、[42.source](06-knowledge.md#e-42)、[50.routes](06-knowledge.md#e-50) |

### 06　知识与跨局研究 · K0–K7

| 目标 | 具名入口数 | 引用方与维护字段 |
|---|---:|---|
| [N19 研究协议](06-knowledge.md#e-n19) | 5 | [N20.protocol](06-knowledge.md#e-n20)、[42.study](06-knowledge.md#e-42)、[48.protocol](06-knowledge.md#e-48)、[ER05.protocol](08-execution.md#e-er05)、[68.protocol](08-execution.md#e-68) |
| [N20 样本集](06-knowledge.md#e-n20) | 5 | [ER02.sample](06-knowledge.md#e-er02)、[48.samples](06-knowledge.md#e-48)、[51.samples](06-knowledge.md#e-51)、[ER05.sample](08-execution.md#e-er05)、[68.samples](08-execution.md#e-68) |
| [42 正反案例](06-knowledge.md#e-42) | 1 | [71.cases](09-applications.md#e-71) |
| [ER02 战术发现簇](06-knowledge.md#e-er02) | 1 | [63.clusters](08-execution.md#e-63) |
| [44 K0·事实与术语](06-knowledge.md#e-44) | 8 | [42.claim_ref](06-knowledge.md#e-42)、[63.affected](08-execution.md#e-63)、[64.knowledge](08-execution.md#e-64)、[N28.target](08-execution.md#e-n28)、[69.claims](09-applications.md#e-69)、[ER06.target](09-applications.md#e-er06)、[71.knowledge](09-applications.md#e-71)、[N38.target](10-access.md#e-n38) |
| [45 K1·操作程序](06-knowledge.md#e-45) | 9 | [42.claim_ref](06-knowledge.md#e-42)、[46.procedures](06-knowledge.md#e-46)、[63.affected](08-execution.md#e-63)、[64.knowledge](08-execution.md#e-64)、[N28.target](08-execution.md#e-n28)、[69.claims](09-applications.md#e-69)、[ER06.target](09-applications.md#e-er06)、[71.knowledge](09-applications.md#e-71)、[N38.target](10-access.md#e-n38) |
| [46 K2·战术方法](06-knowledge.md#e-46) | 9 | [42.claim_ref](06-knowledge.md#e-42)、[47.choices](06-knowledge.md#e-47)、[63.affected](08-execution.md#e-63)、[64.knowledge](08-execution.md#e-64)、[N28.target](08-execution.md#e-n28)、[69.claims](09-applications.md#e-69)、[ER06.target](09-applications.md#e-er06)、[71.knowledge](09-applications.md#e-71)、[N38.target](10-access.md#e-n38) |
| [47 K3·条件判断](06-knowledge.md#e-47) | 9 | [42.claim_ref](06-knowledge.md#e-42)、[50.criteria](06-knowledge.md#e-50)、[63.affected](08-execution.md#e-63)、[64.knowledge](08-execution.md#e-64)、[N28.target](08-execution.md#e-n28)、[69.claims](09-applications.md#e-69)、[ER06.target](09-applications.md#e-er06)、[71.knowledge](09-applications.md#e-71)、[N38.target](10-access.md#e-n38) |
| [48 K4·规律与原则](06-knowledge.md#e-48) | 8 | [42.claim_ref](06-knowledge.md#e-42)、[63.affected](08-execution.md#e-63)、[64.knowledge](08-execution.md#e-64)、[N28.target](08-execution.md#e-n28)、[69.claims](09-applications.md#e-69)、[ER06.target](09-applications.md#e-er06)、[71.knowledge](09-applications.md#e-71)、[N38.target](10-access.md#e-n38) |
| [49 K5·认知模型](06-knowledge.md#e-49) | 9 | [42.claim_ref](06-knowledge.md#e-42)、[50.criteria](06-knowledge.md#e-50)、[63.affected](08-execution.md#e-63)、[64.knowledge](08-execution.md#e-64)、[N28.target](08-execution.md#e-n28)、[69.claims](09-applications.md#e-69)、[ER06.target](09-applications.md#e-er06)、[71.knowledge](09-applications.md#e-71)、[N38.target](10-access.md#e-n38) |
| [50 K6·战略意识](06-knowledge.md#e-50) | 8 | [42.claim_ref](06-knowledge.md#e-42)、[63.affected](08-execution.md#e-63)、[64.knowledge](08-execution.md#e-64)、[N28.target](08-execution.md#e-n28)、[69.claims](09-applications.md#e-69)、[ER06.target](09-applications.md#e-er06)、[71.knowledge](09-applications.md#e-71)、[N38.target](10-access.md#e-n38) |
| [51 K7·风格与哲学](06-knowledge.md#e-51) | 8 | [42.claim_ref](06-knowledge.md#e-42)、[63.affected](08-execution.md#e-63)、[64.knowledge](08-execution.md#e-64)、[N28.target](08-execution.md#e-n28)、[69.claims](09-applications.md#e-69)、[ER06.target](09-applications.md#e-er06)、[71.knowledge](09-applications.md#e-71)、[N38.target](10-access.md#e-n38) |

### 07　分析能力与特征

| 目标 | 具名入口数 | 引用方与维护字段 |
|---|---:|---|
| [52 分析维度](07-analysis.md#e-52) | 7 | [04.dimension](01-meta.md#e-04)、[34.dimension](05-tactics.md#e-34)、[60.dimensions](07-analysis.md#e-60)、[N21.dimensions](08-execution.md#e-n21)、[N22.dimension](08-execution.md#e-n22)、[63.affected](08-execution.md#e-63)、[64.definitions](08-execution.md#e-64) |
| [53 分析策略](07-analysis.md#e-53) | 6 | [52.strategies](07-analysis.md#e-52)、[53.fallback](07-analysis.md#e-53)、[60.strategies](07-analysis.md#e-60)、[N21.strategies](08-execution.md#e-n21)、[63.affected](08-execution.md#e-63)、[64.definitions](08-execution.md#e-64) |
| [54 分析方法](07-analysis.md#e-54) | 7 | [ER02.method](06-knowledge.md#e-er02)、[53.methods](07-analysis.md#e-53)、[58.method](07-analysis.md#e-58)、[62.methods](07-analysis.md#e-62)、[N21.methods](08-execution.md#e-n21)、[63.affected](08-execution.md#e-63)、[64.definitions](08-execution.md#e-64) |
| [55 分析执行器](07-analysis.md#e-55) | 5 | [54.executors](07-analysis.md#e-54)、[N24.executor](08-execution.md#e-n24)、[N21.executors](08-execution.md#e-n21)、[63.affected](08-execution.md#e-63)、[64.definitions](08-execution.md#e-64) |
| [56 特征定义](07-analysis.md#e-56) | 13 | [04.feature](01-meta.md#e-04)、[24.definition](04-match.md#e-24)、[46.costs](06-knowledge.md#e-46)、[47.signals](06-knowledge.md#e-47)、[49.observables](06-knowledge.md#e-49)、[54.features](07-analysis.md#e-54)、[56.depends](07-analysis.md#e-56)、[58.definition](07-analysis.md#e-58)、[60.features](07-analysis.md#e-60)、[61.outputs](07-analysis.md#e-61)、[62.required](07-analysis.md#e-62)、[63.affected](08-execution.md#e-63)、[64.definitions](08-execution.md#e-64) |
| [58 特征值](07-analysis.md#e-58) | 10 | [24.result](04-match.md#e-24)、[33.inputs](05-tactics.md#e-33)、[37.shared](05-tactics.md#e-37)、[38.expenditure](05-tactics.md#e-38)、[48.estimates](06-knowledge.md#e-48)、[49.results](06-knowledge.md#e-49)、[51.tendency](06-knowledge.md#e-51)、[58.contributors](07-analysis.md#e-58)、[N22.features](08-execution.md#e-n22)、[72.measures](09-applications.md#e-72) |
| [60 分析模板](07-analysis.md#e-60) | 4 | [N21.templates](08-execution.md#e-n21)、[N26.template](08-execution.md#e-n26)、[63.affected](08-execution.md#e-63)、[64.definitions](08-execution.md#e-64) |
| [61 模式定义](07-analysis.md#e-61) | 4 | [26.pattern](04-match.md#e-26)、[62.pattern](07-analysis.md#e-62)、[63.affected](08-execution.md#e-63)、[64.definitions](08-execution.md#e-64) |
| [62 识别规则](07-analysis.md#e-62) | 4 | [26.detector](04-match.md#e-26)、[N18.detectors](05-tactics.md#e-n18)、[63.affected](08-execution.md#e-63)、[64.definitions](08-execution.md#e-64) |

### 08　分析运行与演化

| 目标 | 具名入口数 | 引用方与维护字段 |
|---|---:|---|
| [ER03 分析批次](08-execution.md#e-er03) | 1 | [N23.batch](08-execution.md#e-n23) |
| [N23 分析任务](08-execution.md#e-n23) | 3 | [67.task](08-execution.md#e-67)、[ER04.task](08-execution.md#e-er04)、[N21.task](08-execution.md#e-n21) |
| [67 分析运行](08-execution.md#e-67) | 7 | [21.run](04-match.md#e-21)、[34.run](05-tactics.md#e-34)、[35.run](05-tactics.md#e-35)、[N24.run](08-execution.md#e-n24)、[N22.run](08-execution.md#e-n22)、[N26.run](08-execution.md#e-n26)、[68.runs](08-execution.md#e-68) |
| [N24 执行尝试](08-execution.md#e-n24) | 3 | [N24.retry_of](08-execution.md#e-n24)、[N25.attempt](08-execution.md#e-n25)、[N22.attempts](08-execution.md#e-n22) |
| [N25 模型调用](08-execution.md#e-n25) | 1 | [ER04.call](08-execution.md#e-er04) |
| [ER04 费用分录](08-execution.md#e-er04) | 1 | [ER04.linked](08-execution.md#e-er04) |
| [N21 实例分析计划](08-execution.md#e-n21) | 1 | [67.plan](08-execution.md#e-67) |
| [N22 维度分析结果](08-execution.md#e-n22) | 3 | [35.results](05-tactics.md#e-35)、[N22.reused](08-execution.md#e-n22)、[69.results](09-applications.md#e-69) |
| [65 证据](08-execution.md#e-65) | 29 | [06.grounds](01-meta.md#e-06)、[N04.basis](02-game.md#e-n04)、[N09.basis](03-competition.md#e-n09)、[15.evidence](03-competition.md#e-15)、[ER01.evidence](03-competition.md#e-er01)、[14.match_proof](03-competition.md#e-14)、[N14.basis](03-competition.md#e-n14)、[N15.evidence](04-match.md#e-n15)、[18.basis](04-match.md#e-18)、[22.evidence](04-match.md#e-22)、[23.evidence](04-match.md#e-23)、[24.evidence](04-match.md#e-24)、[26.evidence](04-match.md#e-26)、[28.evidence](04-match.md#e-28)、[32.evidence](05-tactics.md#e-32)、[34.support](05-tactics.md#e-34)、[34.against](05-tactics.md#e-34)、[36.evidence](05-tactics.md#e-36)、[37.evidence](05-tactics.md#e-37)、[38.evidence](05-tactics.md#e-38)、[40.evidence](05-tactics.md#e-40)、[42.evidence](06-knowledge.md#e-42)、[51.testimony](06-knowledge.md#e-51)、[58.evidence](07-analysis.md#e-58)、[N22.evidence](08-execution.md#e-n22)、[N26.proof](08-execution.md#e-n26)、[ER05.evidence](08-execution.md#e-er05)、[68.counterexamples](08-execution.md#e-68)、[69.sources](09-applications.md#e-69) |
| [66 依赖](08-execution.md#e-66) | 1 | [N18.empty_query](05-tactics.md#e-n18) |
| [N26 问题记录](08-execution.md#e-n26) | 1 | [63.findings](08-execution.md#e-63) |
| [63 候选变更](08-execution.md#e-63) | 1 | [68.candidate](08-execution.md#e-68) |
| [ER05 独立参考标注](08-execution.md#e-er05) | 2 | [68.labels](08-execution.md#e-68)、[N27.labels](08-execution.md#e-n27) |
| [68 分析评测](08-execution.md#e-68) | 1 | [N27.evaluations](08-execution.md#e-n27) |
| [N27 评审决定](08-execution.md#e-n27) | 3 | [N27.replaces](08-execution.md#e-n27)、[64.approvals](08-execution.md#e-64)、[N28.decision](08-execution.md#e-n28) |
| [64 分析版本清单](08-execution.md#e-64) | 9 | [35.manifest](05-tactics.md#e-35)、[N23.requested](08-execution.md#e-n23)、[67.manifest](08-execution.md#e-67)、[N21.manifest](08-execution.md#e-n21)、[63.base](08-execution.md#e-63)、[63.rollback](08-execution.md#e-63)、[68.baseline](08-execution.md#e-68)、[68.candidate](08-execution.md#e-68)、[N28.target](08-execution.md#e-n28) |
| [N28 发布记录](08-execution.md#e-n28) | 2 | [N28.prior](08-execution.md#e-n28)、[N28.rollback_to](08-execution.md#e-n28) |

### 09　产品应用

| 目标 | 具名入口数 | 引用方与维护字段 |
|---|---:|---|
| [69 分析报告](09-applications.md#e-69) | 3 | [N28.target](08-execution.md#e-n28)、[ER06.target](09-applications.md#e-er06)、[N38.target](10-access.md#e-n38) |
| [N29 录像片段](09-applications.md#e-n29) | 4 | [N28.target](08-execution.md#e-n28)、[70.clip](09-applications.md#e-70)、[ER06.target](09-applications.md#e-er06)、[N38.target](10-access.md#e-n38) |
| [70 回放标注](09-applications.md#e-70) | 3 | [N28.target](08-execution.md#e-n28)、[N31.comments](09-applications.md#e-n31)、[N38.target](10-access.md#e-n38) |
| [ER06 个人书签](09-applications.md#e-er06) | 0 | 从通用入口或共用范围反查 |
| [71 练习](09-applications.md#e-71) | 5 | [N28.target](08-execution.md#e-n28)、[ER06.target](09-applications.md#e-er06)、[N30.exercise](09-applications.md#e-n30)、[N31.exercises](09-applications.md#e-n31)、[N38.target](10-access.md#e-n38) |
| [N30 练习作答](09-applications.md#e-n30) | 3 | [N28.target](08-execution.md#e-n28)、[72.attempts](09-applications.md#e-72)、[N38.target](10-access.md#e-n38) |
| [N31 教练课堂](09-applications.md#e-n31) | 3 | [N28.target](08-execution.md#e-n28)、[N30.session](09-applications.md#e-n30)、[N38.target](10-access.md#e-n38) |
| [72 能力画像](09-applications.md#e-72) | 3 | [N28.target](08-execution.md#e-n28)、[73.profiles](09-applications.md#e-73)、[N38.target](10-access.md#e-n38) |
| [73 备战计划](09-applications.md#e-73) | 5 | [N28.target](08-execution.md#e-n28)、[N32.plan](09-applications.md#e-n32)、[N33.plan](09-applications.md#e-n33)、[74.plan](09-applications.md#e-74)、[N38.target](10-access.md#e-n38) |
| [N32 作战任务](09-applications.md#e-n32) | 2 | [N32.preceding](09-applications.md#e-n32)、[N33.tasks](09-applications.md#e-n33) |
| [N33 资源承诺](09-applications.md#e-n33) | 0 | 从通用入口或共用范围反查 |
| [74 推演分支](09-applications.md#e-74) | 5 | [N28.target](08-execution.md#e-n28)、[N33.branch](09-applications.md#e-n33)、[74.parent](09-applications.md#e-74)、[N34.branch](09-applications.md#e-n34)、[N38.target](10-access.md#e-n38) |
| [N34 推演节点](09-applications.md#e-n34) | 5 | [N28.target](08-execution.md#e-n28)、[N33.node](09-applications.md#e-n33)、[74.root](09-applications.md#e-74)、[N34.parent](09-applications.md#e-n34)、[N38.target](10-access.md#e-n38) |

### 10　账户与协作

| 目标 | 具名入口数 | 引用方与维护字段 |
|---|---:|---|
| [N35 系统账户](10-access.md#e-n35) | 12 | [ER05.reviewer](08-execution.md#e-er05)、[N27.reviewer](08-execution.md#e-n27)、[70.author](09-applications.md#e-70)、[ER06.account](09-applications.md#e-er06)、[N30.learner](09-applications.md#e-n30)、[N31.coach](09-applications.md#e-n31)、[N31.participants](09-applications.md#e-n31)、[72.subject](09-applications.md#e-72)、[74.controllers](09-applications.md#e-74)、[N36.custodian](10-access.md#e-n36)、[N37.grantee](10-access.md#e-n37)、[N37.issuer](10-access.md#e-n37) |
| [N36 工作区](10-access.md#e-n36) | 6 | [ER06.workspace](09-applications.md#e-er06)、[N31.workspace](09-applications.md#e-n31)、[73.workspace](09-applications.md#e-73)、[74.workspace](09-applications.md#e-74)、[N37.workspace](10-access.md#e-n37)、[ER07.workspace](10-access.md#e-er07) |
| [N37 访问授权](10-access.md#e-n37) | 2 | [N38.grant](10-access.md#e-n38)、[ER07.grant](10-access.md#e-er07) |
| [N38 分享链接](10-access.md#e-n38) | 0 | 从通用入口或共用范围反查 |
| [ER07 资料处置记录](10-access.md#e-er07) | 0 | 从通用入口或共用范围反查 |
