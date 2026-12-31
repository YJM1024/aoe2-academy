# A　现有身份与新契约的对应

016 r1 · T002。[通用模型](data-model.md) · [公共字典](contracts/core.json) · [历史与三树责任](history.md)

<a id="legacy"></a>
## 1　十支 110 个旧号

按 [r3 领域目录](../../docs/capabilities/entity-tree-r3.md)用编号与英文名定位，身份口径沿 [r4 各点卡](../../docs/architecture/entities/README.md)。每行首列直达专属字段、基数、维护方和出向关系，继承[共用字段](../../docs/architecture/entities/common.md)与[复合值](../../docs/architecture/entities/structures.md)。本表解决“同一个点在 016 去哪里”，不以参考稿代替当前版本承诺。未明确改变的旧约束仍随来源版验证。不把旧字段 927 行、关系子集 379 行和新签名数量相加。

**读表规则。** “定义”由目录维护，“运行”由执行或治理记录，“引用”保持领域权威，“出口”是受限消费者，“权限”在每次使用重核。旧件读入先按来源版、号与固定修订查唯一别名，再验主体、字段、时钟、用途和语义。别名记录含旧 Ref、新 Ref、范围、见证和映射版本，反向可查。无法唯一对接时隔离对应条目，列出缺项与替代条件，不发新号假装已迁移。产品用途和技术实现只引用领域身份，不能决定计数单位。


### 01　领域元模型 · 7 点

| 原件与身份 | 业务键依据 | 016 去向与边界 |
|---|---|---|
| [01 金字塔 · Pyramid](../../docs/architecture/entities/01-meta.md#e-01) | 塔代码 | 定义 · Pyramid。旧三塔固定 M、L、K，title 取同版正式标题，不能以译名作键 |
| [02 层级 · Level](../../docs/architecture/entities/01-meta.md#e-02) | 塔与序位 | 定义 · Level。pyramid→tower，key→code，question→responsibility，entity_point→primary，inputs 改按 InputView 和交付合同校验 |
| [03 实体子类型 · EntitySubtype](../../docs/architecture/entities/01-meta.md#e-03) | 层与稳定子型码 | 定义 · EntitySubtype。owner 限定层内子型，互斥叶争议保留公共问题 |
| [04 层级属性 · LevelAttribute](../../docs/architecture/entities/01-meta.md#e-04) | 层与属性键 | 定义 · Attribute。value_type→type，multiplicity→min/max，feature 与 dimension 互斥 |
| [N01 分类方案 · Taxonomy](../../docs/architecture/entities/01-meta.md#e-n01) | 责任域与方案码 | 定义 · Taxonomy。scheme 对应旧 code，层与类型约束随 applies |
| [N02 分类项 · Category](../../docs/architecture/entities/01-meta.md#e-n02) | 分类方案与项码 | 定义 · Category。以方案版与项码对照原独立修订，保留父链、别名、替代关系 |
| [06 实体关系 · Relation](../../docs/architecture/entities/01-meta.md#e-06) | 关系种类、两端修订、角色和有效范围 | 运行 · Link 或限定 Membership，谓词定义归 Relation。valid 目录 UTC、span 局内毫秒分别保真。先修按共同生效段拒环，不能保真拒映射 |

### 02　游戏基础数据 · 10 点

| 原件与身份 | 业务键依据 | 016 去向与边界 |
|---|---|---|
| [N03 游戏构建 · GameBuild](../../docs/architecture/entities/02-game.md#e-n03) | 平台、产品线、构建号与内容摘要 | 引用 · 固定构建和内容摘要，禁止相同数字跨平台等同 |
| [08 规则包 · Ruleset](../../docs/architecture/entities/02-game.md#e-08) | 构建、模式与配置签名 | 引用 · scope.rules 按构建和模式固定 |
| [N04 规则条目 · GameRule](../../docs/architecture/entities/02-game.md#e-n04) | 构建和机制码 | 引用 · 有效期和例外按当时规则展开，不能用最新版代判 |
| [10 文明 · Civilization](../../docs/architecture/entities/02-game.md#e-10) | 构建与文明码 | 引用 · 文明码由构建词表解释 |
| [N05 科技 · Technology](../../docs/architecture/entities/02-game.md#e-n05) | 构建与科技码 | 引用 · 科技条目与局内完成事件分离 |
| [11 单位类型 · UnitType](../../docs/architecture/entities/02-game.md#e-11) | 构建与单位码 | 引用 · 局内单位实例另按 18 定代 |
| [12 建筑类型 · BuildingType](../../docs/architecture/entities/02-game.md#e-12) | 构建与建筑码 | 引用 · 建筑原型与 R1、R2 实体分开 |
| [09 地图类型 · Map](../../docs/architecture/entities/02-game.md#e-09) | 构建、地图包与模板码 | 引用 · 地图模板不能代替实际布局 |
| [N06 资源类型 · ResourceType](../../docs/architecture/entities/02-game.md#e-n06) | 构建与资源码 | 引用 · 资源计量要核池、单位与用途 |
| [N07 地形类型 · TerrainType](../../docs/architecture/entities/02-game.md#e-n07) | 构建与地形码 | 引用 · 地形词项需坐标系和版本 |

### 03　赛事与对局 · 13 点

| 原件与身份 | 业务键依据 | 016 去向与边界 |
|---|---|---|
| [N08 赛事 · Competition](../../docs/architecture/entities/03-competition.md#e-n08) | 主办方、赛事代码与届次 | 引用 · 赛事范围与样本归组 |
| [N09 赛制 · CompetitionFormat](../../docs/architecture/entities/03-competition.md#e-n09) | 来源章程与适用阶段码 | 引用 · 规则阶段适用条件 |
| [13 系列赛 · EventSeries](../../docs/architecture/entities/03-competition.md#e-13) | 赛事阶段与对抗编号 | 引用 · 系列分组与留出隔离 |
| [N10 赛程局位 · MatchSlot](../../docs/architecture/entities/03-competition.md#e-n10) | 系列赛与局序 | 引用 · 计划局位不构成开局 |
| [15 玩家 · Player](../../docs/architecture/entities/03-competition.md#e-15) | 身份来源域与可信参赛标识 | 引用 · 参赛身份不等同平台账户 |
| [16 队伍 · Team](../../docs/architecture/entities/03-competition.md#e-16) | 队伍登记域和组织号 | 引用 · 队伍不等同当局阵营 |
| [N11 报名阵容 · Roster](../../docs/architecture/entities/03-competition.md#e-n11) | 赛事、报名方与名单批号 | 引用 · 报名资格不能证明实到 |
| [ER01 出场记录 · Appearance](../../docs/architecture/entities/03-competition.md#e-er01) | 席位、实际控制者与进入序号 | 引用 · 控制与交接分时段核实 |
| [14 对局 · Match](../../docs/architecture/entities/03-competition.md#e-14) | 经核实的一次实际开局 | 引用 · ROOT 的真实比赛锚点，合成 J1 不占实际局号 |
| [N12 当局阵营 · MatchSide](../../docs/architecture/entities/03-competition.md#e-n12) | 对局与阵营码 | 引用 · 当局一方归组与视角 |
| [17 席位 · Seat](../../docs/architecture/entities/03-competition.md#e-17) | 对局与席位号 | 引用 · 局内席位和观察者映射，换席另查控制段 |
| [N13 禁选记录 · DraftAction](../../docs/architecture/entities/03-competition.md#e-n13) | 系列赛、禁选轮次和动作序号 | 引用 · 按实际选择时界给证据 |
| [N14 赛事裁定 · Ruling](../../docs/architecture/entities/03-competition.md#e-n14) | 局位与裁判决定号 | 引用 · 裁判决定与程序结算分开 |

### 04　比赛数据 · M0–M7 · 13 点

| 原件与身份 | 业务键依据 | 016 去向与边界 |
|---|---|---|
| [19 来源材料 · Recording](../../docs/architecture/entities/04-match.md#e-19) | 来源域与原件摘要 | 引用 · Source 的实际材料，原始字节另核 |
| [N16 数据轨道 · DataTrack](../../docs/architecture/entities/04-match.md#e-n16) | 材料与轨道定位码 | 引用 · 证据所在轨，保留偏移、误差与可知界 |
| [21 比赛事实版本 · FactRevision](../../docs/architecture/entities/04-match.md#e-21) | 对局内事实集谱系，由修订号区分内容 | 引用 · scope.facts 只开放获准分区，分析输出无权反写 |
| [N15 局内地图 · MatchMap](../../docs/architecture/entities/04-match.md#e-n15) | 对局的实际布局 | 引用 · 实际空间基准，缺图不填零坐标 |
| [18 局内对象 · GameObject](../../docs/architecture/entities/04-match.md#e-18) | 对局、对象号与生成代次 | 引用 · Instance 锁对象代次与创建依据 |
| [20 M0·比赛清单 · MatchManifest](../../docs/architecture/entities/04-match.md#e-20) | 每局的输入清单，新增证据产生新修订 | 引用 · 固定源输入，与能力清单 64 分离 |
| [22 M1·比赛事件 · MatchEvent](../../docs/architecture/entities/04-match.md#e-22) | 轨道、原始序号与行内次序 | 引用 · Event 保留根、分件与角色，明示同一才跨轨去重 |
| [23 M2·状态观测 · Observation](../../docs/architecture/entities/04-match.md#e-23) | 轨道、采样序号、主体与读数种类 | 引用 · Observation 取采样点，Reading 作分列，不补持续段 |
| [24 M3·统计指标 · Metric](../../docs/architecture/entities/04-match.md#e-24) | 主体、指标定义、时窗与分组 | 引用 · 统计对象与 58 的带单位数值分开 |
| [25 M4·原子行为 · AtomicAction](../../docs/architecture/entities/04-match.md#e-25) | 执行主体代次、任务链与任务代次 | 引用 · 行为成员的任务与执行代须有证；01395 边界见第三节 |
| [26 M5·行为模式 · BehaviorPattern](../../docs/architecture/entities/04-match.md#e-26) | 结构定义、原始成员和独立发生段 | 引用 · 模式实体按 61、62 和独立发生判定，单点不足不建 |
| [27 M6·阶段局势 · MatchPhase](../../docs/architecture/entities/04-match.md#e-27) | 对局、主体、战线与分段锚点 | 引用 · 局势分段有独立锚点，不以窗口自动切新实例 |
| [28 M7·终局结算 · MatchOutcome](../../docs/architecture/entities/04-match.md#e-28) | 一场实局一个结算根 | 引用 · 终局分区隔离，盲答前禁用 |

### 05　战术数据 · L0–L7 · 11 点

| 原件与身份 | 业务键依据 | 016 去向与边界 |
|---|---|---|
| [N17 决策信息快照 · DecisionContext](../../docs/architecture/entities/05-tactics.md#e-n17) | 一局、决策方、截止与知情规则版本 | 引用 · 决策已知范围固定送达时刻 |
| [32 决策机会 · Opportunity](../../docs/architecture/entities/05-tactics.md#e-32) | 原局、主体、独立信号与可选窗口 | 引用 · 有机会可无执行模式 |
| [33 决策选项 · Option](../../docs/architecture/entities/05-tactics.md#e-33) | 机会与行动方案签名 | 引用 · 同一机会的竞争方案并列 |
| [N18 战术候选 · TacticalCandidate](../../docs/architecture/entities/05-tactics.md#e-n18) | 原局、发现窗口、成员与追问签名 | 引用 · 候选另存，扫描无命中仍有 Search |
| [34 分析判断 · Assessment](../../docs/architecture/entities/05-tactics.md#e-34) | 目标、维度、判断阶段与可独立推翻的解释 | 引用 · 可证伪解释与观察分离，关联 N22 |
| [35 战术分析版本 · AssessmentRevision](../../docs/architecture/entities/05-tactics.md#e-35) | 对局内解释集谱系，重算另修订 | 引用 · 解释集锁 21，不能代替 64 或 67 |
| [36 L3·独立战术点 · TacticalPoint](../../docs/architecture/entities/05-tactics.md#e-36) | 原局、主体、独立机会、选择问题和实际承诺 | 引用 · 独立选择立点，不按意图数量拆点 |
| [37 L4·战术组合 · Combination](../../docs/architecture/entities/05-tactics.md#e-37) | 独立选择集合、协作问题与作用窗 | 引用 · 组合引用原独立选择，去重贡献 |
| [38 L5·高级聚合战术 · Campaign](../../docs/architecture/entities/05-tactics.md#e-38) | 责任方、目标链和首波锚点 | 引用 · 目标链聚合不重复记成本 |
| [39 L6·阶段战略 · PhaseStrategy](../../docs/architecture/entities/05-tactics.md#e-39) | 主体、阶段范围与战略路线 | 引用 · 阶段选择须按时窗和路线取证 |
| [40 L7·全局战略 · MatchStrategy](../../docs/architecture/entities/05-tactics.md#e-40) | 主体与整局竞争路线 | 引用 · 全局判断与比分分开 |

### 06　知识与跨局研究 · K0–K7 · 12 点

| 原件与身份 | 业务键依据 | 016 去向与边界 |
|---|---|---|
| [N19 研究协议 · StudyProtocol](../../docs/architecture/entities/06-knowledge.md#e-n19) | 研究问题与预登记协议号 | 引用 · 比较协议冻结，限定可比性 |
| [N20 样本集 · SampleSet](../../docs/architecture/entities/06-knowledge.md#e-n20) | 协议修订、取样批号与用途 | 引用 · 样本按用途和根分区 |
| [42 正反案例 · Case](../../docs/architecture/entities/06-knowledge.md#e-42) | 主张、协议、原局、主体与独立机会 | 引用 · 案例多次引用不增独立样本 |
| [ER02 战术发现簇 · DiscoveryCluster](../../docs/architecture/entities/06-knowledge.md#e-er02) | 样本集、聚类方案与簇内标识 | 引用 · 发现簇只给候选 |
| [44 K0·事实与术语 · Term](../../docs/architecture/entities/06-knowledge.md#e-44) | 标准词与可独立验证的含义 | 引用 · K0 主张与术语义项分开核对 |
| [45 K1·操作程序 · Procedure](../../docs/architecture/entities/06-knowledge.md#e-45) | 触发信号、操作目标与验证终点 | 引用 · K1 可验证操作步骤 |
| [46 K2·战术方法 · TacticalMethod](../../docs/architecture/entities/06-knowledge.md#e-46) | 战术机制与独立目标 | 引用 · K2 战术主张，区别于计算方法 54 |
| [47 K3·条件判断 · ConditionalRule](../../docs/architecture/entities/06-knowledge.md#e-47) | 决策问题与条件分支语义 | 引用 · K3 条件命题与例外 |
| [48 K4·规律与原则 · Principle](../../docs/architecture/entities/06-knowledge.md#e-48) | 可检验规律与比较终点 | 引用 · K4 可外推条件及反例 |
| [49 K5·认知模型 · CognitiveModel](../../docs/architecture/entities/06-knowledge.md#e-49) | 隐含机制和可区分的预测 | 引用 · K5 机制与可区分预测 |
| [50 K6·战略意识 · StrategicJudgment](../../docs/architecture/entities/06-knowledge.md#e-50) | 战略目标与多线取舍原则 | 引用 · K6 多线取舍与迁移 |
| [51 K7·风格与哲学 · Style](../../docs/architecture/entities/06-knowledge.md#e-51) | 研究对象、时期及可选条件下的偏好命题 | 引用 · K7 时期和可选条件，风格不能替代因果 |

### 07　分析能力与特征 · 9 点

| 原件与身份 | 业务键依据 | 016 去向与边界 |
|---|---|---|
| [52 分析维度 · Dimension](../../docs/architecture/entities/07-analysis.md#e-52) | 层和问题键 | 定义 · Dimension。最低证据、反例和多目标，非数值输出由 N22 归集 |
| [53 分析策略 · Strategy](../../docs/architecture/entities/07-analysis.md#e-53) | 路径码与适用问题口径 | 定义 · Strategy。方法集合从 steps 反查，口径不同分码 |
| [54 分析方法 · Method](../../docs/architecture/entities/07-analysis.md#e-54) | 方法码和运算语义 | 定义 · Method。输入输出由端口和绑定展开，转换可复用已有算子 |
| [55 分析执行器 · Executor](../../docs/architecture/entities/07-analysis.md#e-55) | 执行能力码和运行环境 | 定义 · Executor。实现与环境固定，能力和许可分核 |
| [56 特征定义 · FeatureDefinition](../../docs/architecture/entities/07-analysis.md#e-56) | 语义键，粒度或分母不兼容另立 | 定义 · Feature。key→code，依赖从各输出 PortBinding 唯一导出 |
| [58 特征值 · FeatureValue](../../docs/architecture/entities/07-analysis.md#e-58) | 定义修订、主体修订、范围、时窗、生产方法与输入指纹 | 运行 · Value。旧生产与输入指纹仍作复用核验，运行内定位另见第二节 |
| [60 分析模板 · Template](../../docs/architecture/entities/07-analysis.md#e-60) | 层、适用场景与模板码 | 定义 · Template。维度、策略、特征集合由绑定反查，公共必答不能被取消 |
| [61 模式定义 · PatternDefinition](../../docs/architecture/entities/07-analysis.md#e-61) | 结构语义和模式码 | 定义 · PatternDefinition。角色、约束、排除和度量 |
| [62 识别规则 · Detector](../../docs/architecture/entities/07-analysis.md#e-62) | 模式定义和检测规则码 | 定义 · Detector。可多条识别路径，漏报检查须保留 |

### 08　分析运行与演化 · 17 点

| 原件与身份 | 业务键依据 | 016 去向与边界 |
|---|---|---|
| [ER03 分析批次 · AnalysisBatch](../../docs/architecture/entities/08-execution.md#e-er03) | 提交域与批次受理号 | 运行 · 批次清单含重复、拒绝及未启动 |
| [N23 分析任务 · AnalysisTask](../../docs/architecture/entities/08-execution.md#e-n23) | 请求域与提交幂等键 | 运行 · 请求域和幂等键锁目标与预算 |
| [67 分析运行 · Run](../../docs/architecture/entities/08-execution.md#e-67) | 任务内独立运行号，复用凭据与运行号分开 | 运行 · 冻结计划后建立，运行号与复用键区分 |
| [N24 执行尝试 · ExecutionAttempt](../../docs/architecture/entities/08-execution.md#e-n24) | 运行、分片、步骤及尝试序号 | 运行 · 每次尝试独立留痕 |
| [N25 模型调用 · ModelCall](../../docs/architecture/entities/08-execution.md#e-n25) | 提供方与本地实际发送号 | 运行 · 发送号和远端回执对账，未知不重发 |
| [ER04 费用分录 · CostEntry](../../docs/architecture/entities/08-execution.md#e-er04) | 计费域、记账来源与分录号 | 运行 · 账务分录与模型调用分开，不向游戏 Impact 记费 |
| [N21 实例分析计划 · AnalysisPlan](../../docs/architecture/entities/08-execution.md#e-n21) | 任务、对象与冻结计划指纹 | 运行 · 实例展开冻结前驱、绑定、限制和跳过原因 |
| [N22 维度分析结果 · DimensionResult](../../docs/architecture/entities/08-execution.md#e-n22) | 运行、对象、维度与计划分支 | 运行 · 问题、路径及可缺判断汇总，复用指原件 |
| [65 证据 · Evidence](../../docs/architecture/entities/08-execution.md#e-65) | 原始出处、定位与可知视角 | 运行 · Evidence。版本、原贡献、路径、时界和可见依据 |
| [66 依赖 · Dependency](../../docs/architecture/entities/08-execution.md#e-66) | 消费者修订、输入修订、端口与查询范围 | 运行 · 依赖按静态、计划和实读分解，Read、Search、Trace 互证 |
| [N26 问题记录 · Finding](../../docs/architecture/entities/08-execution.md#e-n26) | 来源修订、步骤与症状指纹 | 运行 · 现象按来源修订定位，重复投诉不增独立样本 |
| [63 候选变更 · Proposal](../../docs/architecture/entities/08-execution.md#e-63) | 基线清单与独立变更提案号 | 运行 · 候选与生效规则分离 |
| [ER05 独立参考标注 · ReferenceLabel](../../docs/architecture/entities/08-execution.md#e-er05) | 协议、盲测单元、标注人及独立轮次 | 运行 · 独立参考标注和暴露记录 |
| [68 分析评测 · Evaluation](../../docs/architecture/entities/08-execution.md#e-68) | 评测协议、对照对象组合与评测批号 | 运行 · 同协议比较结果不直接生效 |
| [N27 评审决定 · ReviewDecision](../../docs/architecture/entities/08-execution.md#e-n27) | 审议对象与裁决序号 | 运行 · 审核、授权作用域及否决理由 |
| [64 分析版本清单 · Manifest](../../docs/architecture/entities/08-execution.md#e-64) | 能力清单标识和共用revision | 定义 · Manifest。候选、批准、切换分开 |
| [N28 发布记录 · Release](../../docs/architecture/entities/08-execution.md#e-n28) | 发布域与实际切换事件号 | 运行 · 切换事件留旧版和补偿路径 |

### 09　产品应用 · 13 点

| 原件与身份 | 业务键依据 | 016 去向与边界 |
|---|---|---|
| [69 分析报告 · Report](../../docs/architecture/entities/09-applications.md#e-69) | 报告系列与面向的读者范围 | 出口 · 报告固定读者、证据及来源修订 |
| [N29 录像片段 · Clip](../../docs/architecture/entities/09-applications.md#e-n29) | 原局、选取时段、轨道与视角 | 出口 · 片段不扩大观察范围 |
| [70 回放标注 · Annotation](../../docs/architecture/entities/09-applications.md#e-70) | 作者、片段与批注标识 | 出口 · 标注保留作者和依据，不自动成为事实 |
| [ER06 个人书签 · Bookmark](../../docs/architecture/entities/09-applications.md#e-er06) | 账户、工作区、对象与书签槽位 | 出口 · 私人定位不新增证据 |
| [71 练习 · Exercise](../../docs/architecture/entities/09-applications.md#e-71) | 题目语义与冻结情境 | 出口 · 题面与答案分域 |
| [N30 练习作答 · ExerciseAttempt](../../docs/architecture/entities/09-applications.md#e-n30) | 学员、题目修订和独立尝试号 | 出口 · 作答锁旧题和揭晓前视角 |
| [N31 教练课堂 · LessonSession](../../docs/architecture/entities/09-applications.md#e-n31) | 工作区与授课场次号 | 出口 · 课堂只读获准讲义 |
| [72 能力画像 · Profile](../../docs/architecture/entities/09-applications.md#e-72) | 主体、能力项和评价周期 | 出口 · 能力画像按同一评价周期核证 |
| [73 备战计划 · Preparation](../../docs/architecture/entities/09-applications.md#e-73) | 工作区和备战方案号 | 出口 · 计划引用指定知识修订 |
| [N32 作战任务 · Assignment](../../docs/architecture/entities/09-applications.md#e-n32) | 计划修订与分工编号 | 出口 · 战前分工不充当局内任务回执 |
| [N33 资源承诺 · ResourceCommitment](../../docs/architecture/entities/09-applications.md#e-n33) | 同一计划或分支内的一次资源预留 | 出口 · 资源预留不作实际扣款 |
| [74 推演分支 · Scenario](../../docs/architecture/entities/09-applications.md#e-74) | 工作区与分支标识 | 出口 · 推演分支隔离训练和实局 |
| [N34 推演节点 · ScenarioNode](../../docs/architecture/entities/09-applications.md#e-n34) | 父局面与一次独立选择，根按创建号 | 出口 · 节点只引用父分支授权内容 |

### 10　账户与协作 · 5 点

| 原件与身份 | 业务键依据 | 016 去向与边界 |
|---|---|---|
| [N35 系统账户 · Account](../../docs/architecture/entities/10-access.md#e-n35) | 身份签发域内的主体标识 | 权限 · 操作主体，不能替代玩家 |
| [N36 工作区 · Workspace](../../docs/architecture/entities/10-access.md#e-n36) | 租户范围与空间代码 | 权限 · 空间隔离 |
| [N37 访问授权 · AccessGrant](../../docs/architecture/entities/10-access.md#e-n37) | 空间、被授权主体、范围与授权代次 | 权限 · 当前主体与代次复核 |
| [N38 分享链接 · ShareLink](../../docs/architecture/entities/10-access.md#e-n38) | 分享事件及独立链接标识 | 权限 · 分享范围不得超原授权 |
| [ER07 资料处置记录 · DataDisposition](../../docs/architecture/entities/10-access.md#e-er07) | 处置请求号与目标范围 | 权限 · 撤权处置和留存限制追踪 |


<a id="meta"></a>
## 2　A 定稿的 20 类定义与 22 类运行记录

依据 [A 定稿](../003-design-pyramids/tactical-redesign/metamodel-AF/A/decisions.md)、[原签名](../003-design-pyramids/tactical-redesign/metamodel-A/model.json)与[原运行字段册](../003-design-pyramids/tactical-redesign/L0-complete/B/dictionary.md)。原 20 类定义共 182 个专属字段，运行册 150 个输入及 34 个派生专属字段，公共头 11 项另计。016 的公共字段写在 core.json。原业务字段仍按各自来源签名验入再投影，映射不宣称任意两版包可直接互读。

### 定义对应

原类别在 016 的 definitions 下按同名键解析，所有旧字段都保留同名。表中只列数量和本版变动。旧 M、L、K 仍限定各八层、序位 0 至 7、显示码为塔码紧接该序号，禁止 L00。其他塔按新登记约束。旧 03、04 继续采用 (层,owner.code 与局部 code 的有序对)，两段分别按 UTF-8 转义，除 ASCII 字母、数字、下划线、短横线外用大写 %HH，再以唯一裸点连接。旧键不能从显示名猜测。

| 原键 → 同名入口 | 旧锚点 | 原字段数 | 016 增量与接入处理 |
|---|---|---:|---|
| Pyramid | 01 | 3 | 沿用原义，按当前许可与固定引用复核 |
| Level | 02 | 7 | 补 primary、mandatory，按原主实体及已确认必答问题登记 |
| DataType | A§2 | 8 | SCALAR 需 scalar，按原值型词表显式注明 |
| EntityType | B + 公共实体 | 7 | keyFields 逐项按本型属性解析，旧类型投影需有可验证稳定键 |
| EntitySubtype | 03 | 8 | 沿用原义，按当前许可与固定引用复核 |
| Attribute | 04 + B | 19 | 沿用原义，按当前许可与固定引用复核 |
| Taxonomy | N01 + N02 | 5 | Category.ref 以方案版定位并反查 N02 |
| Relation | 06 的谓词约束 + B | 11 | 对应谓词约束，06 对应运行裁决 |
| Source | 19 + N16 | 7 | 沿用原义，按当前许可与固定引用复核 |
| FieldMapping | 21 兼容投影 | 10 | 沿用原义，按当前许可与固定引用复核 |
| InputView | 21 + Scope | 12 | 补 sources、contract、features，列与特征可单独投影。原列集仍须保留 |
| Feature | 56 | 17 | 同名异义拆码，原输出绑定保持唯一 |
| Dimension | 52 | 10 | 沿用原义，按当前许可与固定引用复核 |
| Strategy | 53 | 6 | 预算改多资源，旧单项包为一项 |
| Method | 54 | 10 | 保留原登记算法，新增 recipe、emit 供组合算子，原算法两项填空数组 |
| Operator | A§3 | 7 | 沿用原义，按当前许可与固定引用复核 |
| Executor | 55 | 8 | 限制改多资源，旧单项包为一项 |
| PortBinding | 54 + 56 + N21 | 10 | 由具体 Method 输出拥有，调用步骤另记 |
| DeliveryContract | A §3 + E | 11 | 允许仅列或仅特征，至少有一种；旧双清单照旧 |
| Manifest | 64 | 6 | 显式锁 meta、lexicon、params。缺原参数来源时不推定同义 |

原 profile、owned 实际使用时随版本冻结。组合值如 Category、Query、Step 的签名按新字典完成映射，旧规则、示例和签件均需保留原版。旧 56 与 58、旧 04 与 52、旧 06 与 Relation、旧 64 与 20 各自分域。原 60、61、62 补入 extensions，不把新能力改计成 A 已签类别。

### 运行对应

旧 Scope 所限定的局段、事实、观察者、用途、截止与许可对以下每项都适用。原件字段不能直接表达时，领域方需以已注册 EntityType、Attribute 和视图保留必要的局部结构。此处只给通用承接方式，未签发任何接入。

| A 记录 | 原局部键 | 通用去向与拒错边界 |
|---|---|---|
| Scope | match, segment, facts, purpose, viewer, cut, grant, manifest, window | 以 Scope 内嵌并锁定来源视图，match→root、viewer→observer、cut→cutoff |
| Track | source, channel, edition | 以 N16 固定原轨并由 Evidence.origin.track 引用 |
| Rule | family, code, applies, span | 固定 N04、08 和有效段，按 Scope.rules 查 |
| Seat | number | 17 引用或受控席位 Instance，中立码不作未知 |
| Actor | native, generation | 18 的 Instance，原号不能脱离创建代 |
| Control | actor, role, seat, span | 有证 Link 绑定席位、角色和有效段，所属不代表持续控制 |
| Proof | track, native, part | Evidence.origin 指向原轨、原键、分件，贡献身份另保存 |
| Event | proof, part | Event 以有证根和分件登记，命令与反馈分根 |
| Role | root, role, party, slot, span | 独立角色 Instance 经 Event.roles 引用，不展开成多次发生 |
| Param | root, name, slot | Event.fields 按属性和有序槽记录，缺读不补假 |
| Observation | subject, proof, at | Observation.sample 引原采样身份，证据回指 proof |
| Reading | sample, field, slot | Observation.fields 依字段、路径和槽记录，需独立撤回则用有证 Instance |
| Entry | agent, lane, native, generation | 有稳定任务代才能立 Instance，受令不自动立条目 |
| Slot | sample, lane, index | 观测内有序槽或独立截面 Instance，位置不充当条目代 |
| Transfer | proof, part | 经 Event 记原发生，结算与实变分列 |
| Message | native, version, recipient | 按收件人、版本立 Instance，送达和可知界另附 Evidence |
| Search | predicate, domain, indexRev | Search 增加运行、绑定、成员、分片回执，不以空列表代完整性 |
| Change | subject, field, left, right | Change 只认同代同字段前后点，不能代替有因果的实变 |
| Link | predicate, left, right, via, span | Link 或 Membership 按实际谓词分流，角色、valid、span 纳入身份。见[关系双时界](data-model.md#records) |
| Value | feature, subject, span, params, run | Value 保留具体运行输出与参数，58 复用键另存输入指纹。复用指原值，不换生产者 |
| Read | consumer, source, port, path | Read.input 对应 source，slot 对应 port，扩序号、路径、角色、运行与步骤轨迹。R13 不增业务边 |
| Delivery | packageId | Delivery 核合同、包号、分片与授权，旧编号不得复用为新口径 |

<a id="r32"></a>
## 3　01395 对接时优先检验的边界

[003 r32 主文](../003-design-pyramids/tactical-redesign/L0-L1-integrity/r32/README.md)约束当前示例。D01、D04 的 M1/M4/M5 至 L0/L1/L2 同号引用仅说明旧架构中的事实共享和计算来源。当前战术口径按已准标准化事实 → L0 → 相邻包 → L1，L1 各职责共用本层输入，接收者不得越层查原证。这里没有批准正式接入、固定未来 L2 方案或独立重放游戏。

| 固定试件 | 在 016 可承接 | 不能声称、补证去哪 |
|---|---|---|
| [A 源端](../003-design-pyramids/tactical-redesign/L0-L1-integrity/r32/A/README.md)及[B 投影](../003-design-pyramids/tactical-redesign/L0-L1-integrity/r32/B/README.md) | 01395 构建 175278，席 1 赛后 [524350,592671) 记录毫秒。逐轨核可知界，原件、未交列、原生空、完整空列表分开 | 未交的设施列表可由生产者补投影。没有成员实收或受理凭据须补原证，不能靠放宽查询获得 |
| [C 实读](../003-design-pyramids/tactical-redesign/L0-L1-integrity/r32/C/README.md) | 561639 两人指向 4165，562627 记完工，562640 分指 4176、4178。562630 截止时无后点。撤 s23.task 目标读数则共同分流未知，其他已证列单核 | 后点差 13 毫秒不能记反应时长。只读具体字段，保留实读、未读和已读不足的区别 |
| [D 任务](../003-design-pyramids/tactical-redesign/L0-L1-integrity/r32/D/README.md) | 同一规范玩家命令一根，成员请求与实做分开。564642 的设施列表一项两件 | c9、c10 两份命令记录的业务同一性仍待核，不能从槽位推断两次独立受理、队序、启动或同时工作。队列规则不限村民 |
| [E 影响](../003-design-pyramids/tactical-redesign/L0-L1-integrity/r32/E/README.md) | 有证 Change 与 Impact、Settlement、Attribution 各自成立，食物端点差 −150 | 缺逐笔流水和绑定不能拆成两笔 −75。结算窗如 (a,b] 使用领域专门判据，禁止套用 D04 的连续段 [a,b) |
| [F 交付](../003-design-pyramids/tactical-redesign/L0-L1-integrity/r32/F/README.md) | 独立接收只凭合法包，审计路径与消费路径分开 | 缺页或串版拒收，已撤权的旧快照不得恢复。原 27 类出现 18 类的覆盖诊断不能换算为通用能力达成率 |

反向核对采用“原号 → 该行引用或维护位置 → 实际绑定或许可出口 → 运行中有权读边 → 原贡献”。没有实际接入的号止于引用边界，不能以术语重名填补来源、权限和业务决定。
