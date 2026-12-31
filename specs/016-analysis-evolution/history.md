# 第十九阶段 · 来源、责任与变更边界

功能目录 016 r1。阶段序号和功能目录号分开。依据[规格](spec.md)、[范围](research.md)及[旧架构](../../docs/architecture/pyramids/README.md)。本表说明要继承的业务决定及验收反例，实例映射见 [A](mapping.md)。最终实现去向见[追溯表](trace.md)。

## 1　哪些决策继续成立

| 输入和责任边界 | 本次设计要落实的决定 | 反例及验收处 |
|---|---|---|
| D01、D02，[110 点基线](../../docs/capabilities/entity-tree-r3.md)及[新元模型](../003-design-pyramids/tactical-redesign/metamodel-AF/A/decisions.md) | 保留塔、层、实体类型和层级属性。问题按层定义，策略编排，方法规定运算，执行器承载实现。可用已有算子扩展方法。旧目录经对应表接入 | 两项布尔值同为真不准互换。A、C、陌生领域接手 |
| D03、D04，[战术底层交付](../003-design-pyramids/tactical-redesign/L0-L1-integrity/r32/F/rules.md) | 定义唯一，输入、中间和输出是用途。计算复用与相邻层读取分离。旧 D04 的直接读底层例只说明内部计算依赖，受限分析器须经批准的交付包 | 无组合仍保留已查范围，不合成伪业务节点。不授原证也可判，B、C、H |
| D05、D08、D09 | 保留已知类别、动态子型与未分类路径。M 的事实统计保持程序化。历史十四问、109 项等只用来查继承问题，不设固定问题数 | 模板库清空仍交公共结果，不能用缺证解释意图。模板修改不得改原事实。C、F |
| D06、D07、D11、[第十阶段归档](../../outputs/design-pilot/kpx-01/10/0001/out/evolution.md) | 按固定清单日常执行，另行聚合、评测、限域切换和重算。复用到独审 E0～E5 按证据与费用分流，保留每次收费尝试 | 同一重试不增样；缺回执不重发。已看留出结果的规则不能靠同组晋级。D～G |
| D10、[K/P/X](../../docs/architecture/knowledge-analysis/domain-model.md)、[知识执行](../../outputs/design-pilot/kpx-01/11/0002/out/execution.md) | K 是主张所属层，P 是专业目录位置，X 是综合问题入口。一个主张有多处用途，引用不增加独立证据 | 更换目录不等于实战新证。撤一个支持点须能追到使用它的问题与讲义。H |
| D12、[工作台职责](../007-professional-workbench/domain.md)、[发布](../007-professional-workbench/release.md) | W08 管定义与运行，W09 管评价与复核，W10 管受控重算及发布，W11 核权限费用。沿用接口责任，复用管理视角 | 批准试算不准发布，收到通知不等于实读和采用。G、H |
| [标准化事实](../010-game-facts/README.md)、[01395](../003-design-pyramids/tactical-redesign/L0-L1-integrity/r32/README.md) | 按截止和席位区分世界状态、送达、后验解释。统一任务的成员、执行和影响分别计数，模拟不可冒充实测 | 562630 毫秒看不到 562640 的任务读数。后点分流不能证明入队或实际分工。H |

**重算的七个入口**　单特征、维度、实例、子类型、层、整塔、全库。入口仅选择种子，实际作业还要沿依赖找受影响的消费者，包括旧空查询、资格、示例讲义和废弃版本。无关部分以等价依据复用，不能仅按层高、对象名、整局号或相同数值判断。由 FR09 负责。

## 2　从产品到可开发的职责

下表选取本次直接关联的[产品功能](../../docs/capabilities/product-tree.md)、[技术能力](../../docs/capabilities/capability-tree.md)、[领域定义](../../docs/architecture/entities/07-analysis.md)与[执行治理](../../docs/architecture/entities/08-execution.md)。原编号和旧优先级保留，标号为引用。第十九阶段补齐通用机制的设计，未宣布任何一项已上线。

| 使用者动作 | 本次承接的通用能力与实体（原责任见下表） | 本包主责及不应越界之处 |
|---|---|---|
| F82.01～04、F88.04～05 按问题查层和依据 | G7.01～04、S9.04～05，01～04、52～56、58、60、N21、N22、65、66 | A～C 管登记、绑定和读取，H 管查看。各塔另定其专业问题及供给字段 |
| F23.01、.03、.06～08 核深析和账单 | G5.01～03、G8、D5.01，ER03、N23、67、N24、N25、ER04 | D、E 定调用、停止与费用。报告、回放和 AR 只读许可范围，不得反查未揭晓答案 |
| F79.01～03、F86.01～03 核变化 | G9.01～03，N26、63、ER05、68、N27、64 | F、G 管问题、样本、评测及准入。跨局专项定义专业识别的正确答案 |
| F86.04、F06.02～03、F84.02 核重跑与旧版 | D5.02～03、G9.04，64、66、N28 | G 管切换与变更影响。战情室、个人训练等消费者各记收到、读取和采用，保留原作答及分支版本 |

### 逐项反查旧支撑

上表按本次职责合并显示。下表保留[原映射](../../docs/capabilities/mapping.md)的全部相关叶和相邻支撑，含业务、权限与工程依赖。不把它们转归通用平台。原件 SHA-256 为 `773753e58add7e4d4648a89a07c2e2b676f46ae14bf20c5265e66634dd4b648e`。共 31 个产品叶、92 条有向关联。

| 产品叶 | 原技术叶 |
|---|---|
| [F06.02.a 续办失败项](../../docs/capabilities/mapping.md#f06-02-a) | S6.02、S6.01.b |
| [F06.02.b 续接发布](../../docs/capabilities/mapping.md#f06-02-b) | S6.01.b、S1.03 |
| [F06.03.a 核对生效结果](../../docs/capabilities/mapping.md#f06-03-a) | S6.03.a |
| [F06.03.b 重开核对回退](../../docs/capabilities/mapping.md#f06-03-b) | S6.03.b |
| [F23.01.a 查预读分母](../../docs/capabilities/mapping.md#f23-01-a) | G7.04、G4.01.b |
| [F23.01.b 核预读真实性](../../docs/capabilities/mapping.md#f23-01-b) | G1.01、G4.01.a、G5.02.a |
| [F23.03.a 查单点原值](../../docs/capabilities/mapping.md#f23-03-a) | G4.03、G3.01.b、D5.01.a |
| [F23.03.b 对照可行路线](../../docs/capabilities/mapping.md#f23-03-b) | G4.03、T5.02.a |
| [F23.03.c 质询单点推断](../../docs/capabilities/mapping.md#f23-03-c) | G3.02、G4.03 |
| [F23.06.a 查调用预留](../../docs/capabilities/mapping.md#f23-06-a) | G5.01.a、G5.01.b |
| [F23.06.b 拆分实际用量](../../docs/capabilities/mapping.md#f23-06-b) | G5.02.a、G5.02.b |
| [F23.06.c 对照账单](../../docs/capabilities/mapping.md#f23-06-c) | G5.02.b |
| [F23.06.d 处理受理不明](../../docs/capabilities/mapping.md#f23-06-d) | G5.02.a |
| [F23.07.a 查看增量复用](../../docs/capabilities/mapping.md#f23-07-a) | D5.03.a、G3.05.a、G5.03.a、D5.03.b、G3.05.b |
| [F23.07.b 认清缓存来源](../../docs/capabilities/mapping.md#f23-07-b) | G5.02.a、G2.02.b |
| [F23.08.a 取消在途解释](../../docs/capabilities/mapping.md#f23-08-a) | G5.03.b、G5.02.b |
| [F23.08.b 撤回查阅许可](../../docs/capabilities/mapping.md#f23-08-b) | S5.03、D5.01.b、G5.03.b |
| [F79.01 核对漏报抽检](../../docs/capabilities/mapping.md#f79-01) | G6.01.a、G6.01.e、G6.01.f、G6.01.g、T2.01.b |
| [F79.02 拆分成本记录](../../docs/capabilities/mapping.md#f79-02) | G5.02.a、G5.02.b、G5.03.a |
| [F79.03 比较版本变化](../../docs/capabilities/mapping.md#f79-03) | G9.02、S2.01、S2.03、K6.04 |
| [F82.01 查看适用模板](../../docs/capabilities/mapping.md#f82-01) | G7.02、G7.04、T2.03.a |
| [F82.02 查清每问状态](../../docs/capabilities/mapping.md#f82-02) | G3.01.a、G3.01.b、G3.02、G7.03、G8.01、T2.03.b |
| [F82.03 检查上层覆盖](../../docs/capabilities/mapping.md#f82-03) | G4.02、G8.02、G8.04、T6.01.b、T6.02.a、T6.03.a、T6.04.a |
| [F82.04 区分当时与赛后](../../docs/capabilities/mapping.md#f82-04) | G3.03、G8.03、T5.01 |
| [F84.02 回到指定版次](../../docs/capabilities/mapping.md#f84-02) | S5.03、S6.03.a、S6.03.b、S8.05 |
| [F86.01 查看首版范围](../../docs/capabilities/mapping.md#f86-01) | G7.02、G7.04、T1.03.a、T1.03.b |
| [F86.02 归集疑难样本](../../docs/capabilities/mapping.md#f86-02) | G9.01、T2.01.b |
| [F86.03 核对改版决定](../../docs/capabilities/mapping.md#f86-03) | G9.02、G9.03、T7.02.c |
| [F86.04 选择历史重算范围](../../docs/capabilities/mapping.md#f86-04) | D5.02.a、D5.02.b、D5.03.a、D5.03.b、G9.04 |
| [F88.04 查阅实体与特征](../../docs/capabilities/mapping.md#f88-04) | G3.04.a、G7.03、S9.04 |
| [F88.05 沿层级追查依据](../../docs/capabilities/mapping.md#f88-05) | D5.01.a、D5.01.b、S9.05、T2.02 |

## 3　设计基准对照

[DES-01～06](../../docs/imperial-code/DELIVERY.md) 依次由 A 术语、H 领域试件、下表共享责任、B 计算、A～G 关系与 H 集成、追溯及接手承接。旧[五张覆盖表](../../docs/architecture/coverage.md)中的层号只代表原版本，比赛结算 M7 明确保留。五个角度分别查共享能力、层级隔离、样例适用范围、对象从登记到撤销、产品与技术两端。全量实体目录、全部游戏内容与三塔接入率不属本次范围。

| 原能力 | 通用提供与消费 | 判错条件 |
|---|---|---|
| C01 身份、02 分类、03 术语、04 层级 | A 提供，模板与读取使用 | 跨代连号、未知强分类、同名异义、父链环 |
| C05 特征、06 标签、07 指标、08 规则 | B、C 提供，计划器使用 | 目标充当实测值、未分类归低档、零分母给零、规则串版 |
| C09 关系、10 时间、11 空间、12 约束 | 领域定义坐标和关系，A、B、D 核作用域后供判断 | 共现推因果、迟到信息前移、无换算混坐标、互斥资源双算 |
| C13 判断、14 因果、15 评分、16 置信 | C、E、G 分开假设、支持、评分和校准，发布使用 | 仅下令即成功、无对照定因果、原评分当校准概率、无可判样本仍宣称可信 |
| C17 标准化、18 聚类、19 变体、20 归纳 | B 保留转换与基准，F 接领域算法产生的候选，G 验准入 | 非可逆量被复原、混版本成簇、变体增样、发现即准入 |
| C21 证据、22 版本依赖、23 审计、24 展示 | A、D、G 提供证据与运行链，H 依授权投影 | 失权可见、空窗漏算、尝试丢账、只换文案触发业务重算 |

第 20 阶段承接物理存储、服务部署、并发规模及可用性验证。关联专项的当前交付需按输入组织、适配责任和替换条件逐项复核，原接口未核时禁用实际读取，不阻断独立的合成验证。
