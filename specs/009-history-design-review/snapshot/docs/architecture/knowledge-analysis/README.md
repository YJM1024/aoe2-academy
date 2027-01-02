# 知识金字塔 · 八层详细分析

[K/P/X 领域模型评审稿 · r19](domain-model.md) · [案例与反例](domain-examples.md)

**003 · r16 · 第十一阶段**　[局部层和组合](atlas.md) · [贯穿样例](cases.md) · [原设计](../pyramids/D10-knowledge.md) · [复审](../../../specs/003-design-pyramids/batch-10-13/stage-11.md)

一个主张只回答一个可独立反驳的问题。同一机会可以支持一条计算，限制一条方法，反驳另一条全称判断。用目标、主体、谓词、对象、极性、量词及机制区分问题。证据、适用域和措辞变更保留修订。换目标或量词后需要重新判证。沿用 44–51、42 和 06 的实体语义。

下表每项是一条维度设计。输入列列出直接使用的双塔输出或本专题的中间值，另需本层属性、相应证据与适用范围。链接直达上游生产维度。k 前缀为知识输出端口名。沿用现有类型或值时只绑定引用，新增语义才向 56 申请定义，具体值引用 58、65、66，维度结果走 N22。实体属性中的文字、展示标题和责任人不自动成为特征。

执行沿用 [D11](../pyramids/D11-execution.md)。每项先做 E0 等价复用及权限复核。E1 程序计算，E2 规则裁决，E3 轻量模型，E4 有预算且重要的争议分析，E5 独立复核。斜线依次表示可组合的方法，模型分支按需启用。所有模型结果回程序验引用、范围与数值。表列 E5 是重点检查项，发布均须经过相应准入。

<a id="k0"></a>
## K0　事实与术语

**问题**　如何判定同一个事实？　**用于**　词条与题面

[实体 44](../entities/06-knowledge.md#e-44)　`term`、`aliases`、`builds`、`rules`、`unit`、`boundaries`

| 分析维度 | 输入 | 策略、方法与缺证处理 | 输出特征 | 执行 |
| --- | --- | --- | --- | --- |
| 对象边界 | [`match.ruleset`](../match-analysis/M0.md#q03)、[`event.kind`](../match-analysis/M1.md#q02) | 构建、对象标识和语义域先求交，再用命中与排除样本判别。歧义返回候选集 | `k0.sense` 引用集 | E1/E2 |
| 量纲校核 | [`track.clock`](../match-analysis/M0.md#q06)、[`track.error_ms`](../match-analysis/M0.md#q06) | 统一游戏时钟和物理单位，误差按最不利端点传播。无法转换则隔离 | `k0.scale` 单位与误差区间 | E1 |
| 例外裁决 | [`match.build_state`](../match-analysis/M0.md#q03)、[`state.research`](../match-analysis/M2.md#q06) | 匹配版本、科技完成时刻和有据优先级。同优先级冲突保留两条来源 | `k0.rule` 生效条目或冲突集 | E2 |
| 可判范围 | [`track.coverage`](../match-analysis/M0.md#q07)、[`vision.receipts`](../match-analysis/M2.md#q12) | 求需要的证据通道与有效时段交集。未知区间不能给否定标签 | `k0.domain` 谓词及缺口 | E2 |

**成立示例**　同一构建内有明确单位和边界的关口通行定义。　**限制示例**　同名不同机制或仅有另一构建的摘录。

<a id="k1"></a>
## K1　操作程序

**问题**　收到信号后能否完成指定操作？　**用于**　步骤演示及操作练习

[实体 45](../entities/06-knowledge.md#e-45)　`signal`、`steps`、`actions`、`success`、`recovery`

| 分析维度 | 输入 | 策略、方法与缺证处理 | 输出特征 | 执行 |
| --- | --- | --- | --- | --- |
| 刺激对齐 | [`vision.receipts`](../match-analysis/M2.md#q12)、[`action.order_ms`](../match-analysis/M4.md#q03) | 同一响应根取首个合格刺激和首令，差值为反应延迟。重发不重置 | `k1.latency` 毫秒区间 | E1 |
| 过程遵从 | [`act.chain`](../tactical-analysis/L1.md#l1-01)、[`action.start_ms`](../match-analysis/M4.md#q03) | 按必要步骤偏序核受理与生效。并行允许任一合法排序，缺必要步列首缺项 | `k1.steps` 已完成集合与断点 | E2 |
| 实际完成 | [`act.terminal`](../tactical-analysis/L1.md#l1-02)、[`action.outcome`](../match-analysis/M4.md#q04) | 在完整机会集核目标实际成立，分别计完成、失败、遮断，分母取可判机会 | `k1.completion` 三项计数与比例 | E1 |
| 中断恢复 | [`action.pauses`](../match-analysis/M4.md#q05)、[`act.holes`](../tactical-analysis/L1.md#l1-03) | 从中断到恢复同一目标，目标变更则结束原尝试。右截尾留已知下界 | `k1.repair` 时长、退出原因 | E1/E3 |

**成立示例**　队伍受令、移动、整队到点均可核。　**限制示例**　只记录了移动命令。

<a id="k2"></a>
## K2　战术方法

**问题**　哪些步骤能复用到同类局面？　**用于**　战术方法卡、局面推演

[实体 46](../entities/06-knowledge.md#e-46)　`goal`、`procedures`、`prerequisites`、`sequence`、`exit`、`costs`

| 分析维度 | 输入 | 策略、方法与缺证处理 | 输出特征 | 执行 |
| --- | --- | --- | --- | --- |
| 作用机制 | [`motif.relations`](../tactical-analysis/L2.md#l2-02)、[`point.claims`](../tactical-analysis/L3-types.md#x3-21) | 按目标、受作用对象、必要变化提取共性。仅行动形似时保留竞争方法 | `k2.mechanism` 目标与步骤图 | E3/E2 |
| 前提与换序 | `k1.steps`、[`decision.free`](../tactical-analysis/L3-analysis.md#t1-04) | 建立资源占用区间和先后约束，拓扑展开可交换动作。缺前提不列可用 | `k2.orders` 偏序与可行组 | E2 |
| 承诺与成本 | [`decision.occupied`](../tactical-analysis/L3-analysis.md#t1-09)、[`decision.irreversible`](../tactical-analysis/L3-analysis.md#t1-10) | 合并同根重叠占用，按资源分项累加，给出首个无法无损退出的步骤 | `k2.cost` 分项账与承诺点 | E1/E2 |
| 应答与退出 | [`decision.response_other`](../tactical-analysis/L3-analysis.md#t1-12)、[`decision.challenge`](../tactical-analysis/L3-analysis.md#t1-13) | 针对可核应答逐一测试必要条件是否仍成立，失效则列退路。后效仅用于整理方法 | `k2.exits` 条件转移集 | E2/E3 |

**成立示例**　四骑可调且外路独立可通。　**限制示例**　两条路线共用已封路段。

<a id="k3"></a>
## K3　条件判断

**问题**　当时要执行、补侦还是退出？　**用于**　盲题与选择说明

[实体 47](../entities/06-knowledge.md#e-47)　`signals`、`choices`、`branches`、`veto`、`deadline`、`probe`

| 分析维度 | 输入 | 策略、方法与缺证处理 | 输出特征 | 执行 |
| --- | --- | --- | --- | --- |
| 信号裁剪 | [`decision.info`](../tactical-analysis/L3-analysis.md#t1-03)、[`decision.aware_ms`](../tactical-analysis/L3-analysis.md#t1-01) | 只保留截止前可用且未过期的信息，区分观测、收到和推断。越界项拒入 | `k3.visible` 证据集合 | E1 |
| 备选与否决 | `k2.orders`、[`decision.options`](../tactical-analysis/L3-analysis.md#t1-06) | 加入不改变原计划，按硬约束三值求交。未知不得判可采用 | `k3.admissible` 可行、排除、待核三集 | E2 |
| 响应余量 | [`decision.slack_ms`](../tactical-analysis/L3-analysis.md#t1-06)、[`decision.deadline`](../tactical-analysis/L3-analysis.md#t1-05)、[`decision.duration`](../tactical-analysis/L3-analysis.md#t1-05)、[`decision.ready_ms`](../tactical-analysis/L3-analysis.md#t1-06) | 绑定同一机会、选项、版本及最早可动时点的余量。缺值时按原定义求值，区间跨零待核 | `k3.margin` 引用原毫秒闭界 | E0/E1 |
| 补侦与改判 | `k3.visible`、`k3.admissible`、`k3.margin` | 加入收报和执行成本，核新信息是否改变分支且仍赶得上。否则列放弃依据 | `k3.branch` 有序分支与再查时刻 | E2/E3 |

**成立示例**　可见信号出现，余量非负，列为候选。　**限制示例**　把事后封路当成先前已知。

<a id="k4"></a>
## K4　规律与原则

**问题**　关系在何种分层中仍成立？　**用于**　参照、适用范围和反例

[实体 48](../entities/06-knowledge.md#e-48)　`protocol`、`samples`、`statement_type`、`confounders`、`estimates`、`limits`

| 分析维度 | 输入 | 策略、方法与缺证处理 | 输出特征 | 执行 |
| --- | --- | --- | --- | --- |
| 可比范围 | [`lead.opportunity`](../tactical-analysis/L3.md#l3-04)、[`match.identity`](../match-analysis/M0.md#q02) | 按 N19 冻结 N20，去关联局和重复根，分别列组内适用、排除、待核 | `k4.population` 分层与计数 | E1 |
| 效应量 | `k4.population`、[`decision.attainment`](../tactical-analysis/L3-analysis.md#t1-11) | 在可判分母算分层差与标准化差，缺公共支持只报分层。按组重抽保留区间 | `k4.contrast` 差值、区间及未知 | E1 |
| 反证判别 | `k4.contrast`、[`decision.interference`](../tactical-analysis/L3-analysis.md#t1-12) | 域内反例否决全称，概率陈述按原终点重估。混杂与观察选择另列 | `k4.limits` 反证和限制 | E2/E3 |
| 迁移检验 | `k4.limits`、[`match.ruleset`](../match-analysis/M0.md#q03) | 留出时期、对手和构建另验。差异超预定容差缩域，缺独立组保持未测 | `k4.transfer` 通过范围与待验域 | E1/E5 |

**成立示例**　限定 G1 机会的描述对照。　**限制示例**　从两组差直接宣称因果。

<a id="k5"></a>
## K5　认知模型

**问题**　哪种机制能区分后续观测？　**用于**　解释对照、补侦问题

[实体 49](../entities/06-knowledge.md#e-49)　`observables`、`assumptions`、`predictions`、`update_rule`、`alternatives`、`results`

| 分析维度 | 输入 | 策略、方法与缺证处理 | 输出特征 | 执行 |
| --- | --- | --- | --- | --- |
| 竞争机制 | [`decision.info`](../tactical-analysis/L3-analysis.md#t1-03)、[`decision.discriminators`](../tactical-analysis/L3-analysis.md#t1-02) | 至少列可混淆解释和区分信号，标未观察假设。仅一个故事时不得宣称排他 | `k5.models` 假设集合 | E3/E4 |
| 前瞻预测 | `k5.models`、[`decision.forecast`](../tactical-analysis/L3-analysis.md#t1-08) | 在原截止锁预测值域、退出条件、评测时点和输入摘要。禁止读后效 | `k5.forecast` 版本化预测集 | E2/E3 |
| 区分能力 | `k5.forecast`、[`decision.test`](../tactical-analysis/L3-analysis.md#t1-08) | 揭晓后算区间命中、宽度、距最近边界误差，区间内误差零。双命中保持并列 | `k5.error` 各模型误差与覆盖 | E1 |
| 信念修订 | `k5.error`、[`decision.recheck`](../tactical-analysis/L3-analysis.md#t1-14) | 按事先登记规则保留、削弱或排除机制。新解释只能进入下轮预测 | `k5.update` 修订依据与残余 | E2/E4 |

**成立示例**　预测先冻结，且出现区分证据。　**限制示例**　看到最终路径再反写预测。

<a id="k6"></a>
## K6　战略意识

**问题**　多线冲突时怎样安排承诺？　**用于**　备战备选与重排依据

[实体 50](../entities/06-knowledge.md#e-50)　`goal`、`routes`、`criteria`、`ranking`、`budget`、`fallback`

| 分析维度 | 输入 | 策略、方法与缺证处理 | 输出特征 | 执行 |
| --- | --- | --- | --- | --- |
| 路线目标 | [`route.paths`](../tactical-analysis/L7.md#l7-01)、[`stage.objectives`](../tactical-analysis/L6.md#l6-03) | 按同一目标和截止列路线。实际路线只作案例，排除当时不可知依据 | `k6.routes` 可比路线与目标 | E2/E3 |
| 资源竞争 | [`stage.commitment`](../tactical-analysis/L6.md#l6-02)、`k2.cost` | 分割占用端点，各段合计不得超过可用量，同一单位同时不能被互斥任务复用 | `k6.joint` 超额时段与缺口 | E2 |
| 取舍重排 | `k3.branch`、`k6.routes`、`k6.joint` | 先消除硬冲突，再按预设目标顺序及最坏可行回应比较。缺优先级保留非支配集 | `k6.rank` 偏序与机会成本 | E2/E4 |
| 退出条件 | `k6.rank`、[`route.limits`](../tactical-analysis/L7.md#l7-02) | 对关键假设逐个翻转，重算首个需改序的条件与可退守目标。无替代须标明 | `k6.fallback` 触发条件及退路 | E2/E3 |

**成立示例**　东门与西坡的联合占用通过校验。　**限制示例**　两个任务同时占用同四骑。

<a id="k7"></a>
## K7　风格与哲学

**问题**　可选局面下是否存在稳定偏好？　**用于**　对手研究与个体偏好

[实体 51](../entities/06-knowledge.md#e-51)　`subject`、`period`、`samples`、`discretionary`、`tendency`、`testimony`、`rivals`

| 分析维度 | 输入 | 策略、方法与缺证处理 | 输出特征 | 执行 |
| --- | --- | --- | --- | --- |
| 自主机会 | [`decision.options`](../tactical-analysis/L3-analysis.md#t1-06)、[`decision.locks`](../tactical-analysis/L3-analysis.md#t1-04) | 按主体与时期筛出至少两种确实可行的独立选择，受迫与未知分列 | `k7.free` 分层机会集 | E1 |
| 条件偏好 | `k7.free`、[`decision.chosen`](../tactical-analysis/L3-analysis.md#t1-07) | 逐层估计选择比例，与同岗位可比基线作差，单列样本不足组 | `k7.preference` 比例与基线差 | E1 |
| 稳定程度 | `k7.preference`、[`match.sides`](../match-analysis/M0.md#q04) | 留出时期与对手重算，检查方向、幅度和角色改变。反转时分期或撤回 | `k7.stability` 稳定域与竞争解释 | E1/E3 |
| 理念依据 | `k7.stability` | 只把许可内直接陈述与相应行为并列，记录适用时期与异例。无自述不得推断信念 | `k7.position` 引用与未决项 | E3/E5 |

**成立示例**　独立时期与对手下同条件重复选择。　**限制示例**　唯一可行路线或未授权自述。
