# P0.3 战术发现独立验收

> **历史验收**　保留原候选的验证设计或记录。计划不代表已经执行，旧结论不延伸至当前产品。 [查看说明](../../README.md)

## 结论与交接

r1 的既定功能与正反例核对完成，十局均成功产出。双树 113 项中，实局可查的范围覆盖产品 15/55 项、能力 19/58 项。另有产品 40 项、能力 39 项缺少真实证据，逐项列在下表。模拟测试通过只能证明相应规则在给定输入上成立。本次未发现尚待修复的功能失败。没有取得真实双盲集、独立系列泛化结果或模型实调记录，不能据此宣布发布质量。

P0.4 只读取 `outputs/p03-accept/r1/results/<match_id>.json`。同目录上一级的 `verified.jsonl` 给出局号、完整标识、单文件 SHA-256、分层计数、判定和逐条抽查。每局须同时核对 P0.2 r4 的输入摘要、来源摘要、`tactics/1` 与 `temporal/1`。保留待判、拒绝、无类别活动、未知机会及其依据。不得把未知当成错失机会。

## 同版验证

- `outputs/p03-accept/r1/candidate.json` 的 PIN 为 `4f0fef5970140bed4ce54460dffe0c07a07dcad3d14d27aa435cdc77535b042f`。冻结范围见 `tests/p03/run.py` 的 FILES 和同目录候选可执行文件 `r1/tactics`，后者 SHA-256 为 `142bd123087b3bdf6dad68c53e5c594736e947f681933fe0601f87e1a8b3ff2d`。运行前后两次验证一致，记录在 `r1/run.log`。
- `docs/imperial-code/pilot/leaves.py` 核定位，另从 mapping.md 抽出两个集合逐项比对。实现入口和正反定位见 [leaves.tsv](../../decisions/p0.3/leaves.tsv)。`r1/unit.log` 含开发侧 25 项测试，`r1/consumer.log` 含外部消费 3 项，均通过，无跳过。构建时 Go 的模块统计缓存目录不可写，构建退出码为零，已运行同一二进制。
- `r1/calls.jsonl` 记录 CLI 执行。错局、重复时间线行、错代、缺开工行、错误规则版均返回失败。01120 单局输出与整批输出逐字节一致。独立消费端按每页 17 条读回 01120 的 L2、L3，检查原行回查、队列和阶段定位。
- 从仓库根目录复跑时使用新目录名。先运行 `.venv/bin/python -B tests/p03/run.py NEW`，再运行 `.venv/bin/python -B tests/p03/run.py NEW PIN`，PIN 取第一次返回值。需要 P0.1 store2 原表、P0.2 r4 产物、已登记参考文件、Go 环境与 DuckDB。

## 真局结果与漏报检查

L0 至 L7 分别为 298390、334749、334749、70479、20922、7622、60、20。L0 与输入时间线逐行对应，L2 逐项核到问题或未分类依据。对照 612 个统计窗和完整榜单，70479 个 L3 中已有依据 49548、待判 20924、拒绝 7。已按原表重算 3820 个同席设施推进交窗、1916 组换目标支持行及 22718 对相邻读数变化。241637 条未分类活动仍可回查。L4 交互共现和 L5 重复接触仍待判，不能直接推定协同意图。按席位和对象代次重算首次观测 12889 组。敌方对象首见或重见触发 12977 次，缺少通路等依据，全部保持未知。

| 局号 | L0 | L3 | 未知机会 | 中断命中 / 预登记 | 已完工对照 |
|---|---:|---:|---:|---:|---:|
| 00827 | 93235 | 19834 | 2343 | 10 / 10 | 33 |
| 01395 | 44822 | 10142 | 1795 | 13 / 13 | 40 |
| 01116 | 7883 | 1893 | 550 | 8 / 8 | 2 |
| 00709 | 14337 | 3086 | 800 | 12 / 12 | 15 |
| 01120 | 3906 | 934 | 217 | 3 / 3 | 1 |
| 02818 | 16703 | 4107 | 954 | 11 / 12 | 4 |
| 01391 | 18959 | 5627 | 1103 | 4 / 4 | 10 |
| 00796 | 25970 | 5542 | 1164 | 3 / 3 | 19 |
| 01121 | 41613 | 11563 | 2603 | 9 / 9 | 30 |
| 00697 | 30962 | 7751 | 1448 | 12 / 12 | 23 |

查看发现结果前，`tests/p03/holdout.py` 直接从各局 commands、events、entities、world 原表选取单代同主、开工后收到取消令且随后移除的记录。独立冻结 `outputs/p03-accept/reference-pin.json`，PIN 为 `c6e90f4537aba1135681277609090873adf99f88b895c0dabfbe45b56c60239b`。追加冲突说明 `reference-note-pin.json` 的 PIN 为 `68da166c7e6aca0ef9d02772c7df7a01d61a659cfac02ef0421f083d10e20db1`。全跑时从原表重取并与冻结参考逐项相等。另将每局平分为五段，在各段中按有无命令或事件独立抽一秒窗，共 97 窗，逐窗核计数。其中 47 窗无命令和事件，仍可能有其他轨道活动。

86 条预登记的未完工候选有 85 条同时对齐席位、对象、开工行、命令行、移除行并得到中断支持，库存释放均待判。177 条已完工对照无误认。02818 对象 5308 的开工事件 2836 在 1338077 ms，死亡通知在 1403844 ms，取消命令 4695 在 1404897 ms，物理移除在 1412229 ms。系统找到了相关施工，未认作主动中断。保留这 1 条冲突和原分母。单人依据同十局预选这一类事件，仅能报告 85/86 的原表候选命中情况，不能外推总体召回或发布精度。

## 独立构造验证

`tests/p03/evaluate.py` 另构造三局数据，以 Python 穷举一对一匹配对照 Go 的最优配对。4 个正例另列 1 个待定与 1 个反例，保留未扫描空窗。候选和发布召回各 3/4，发布精度 3/6，重复 1/6。全弃答时召回 0/4、精度分母为零且值为空。取消盲评、系列交叉、自行仲裁、未扫描即预测、参考摘要被改均拒绝。预算、时限、前缀授权另有独立正反例。以上统计均限构造输入。

## 逐项核对

下表的实证仅指末栏所列事实。缺证行依次列补充材料、影响与复核条件。每项可通过首列链接定位原需求，再按同号查阅实现及测试。

| 末项 | 实局 | 核查 | 实证范围或缺口、影响及补验条件 |
|---|---|---|---|
| [F21.01.a](../../../docs/capabilities/mapping.md#f21-01-a) | 实证 | 全量 L3 与榜单成员对账，逐条核价值次序、补证优先级。TestRanking 核改变权重及反证。 | 01120 rankings 与 queue 对照 L3 原始 934 项，模拟调整权重仅检验排序 |
| [F21.01.b](../../../docs/capabilities/mapping.md#f21-01-b) | 缺证 | 全量 L3 与榜单成员对账，逐条核价值次序、补证优先级。TestRanking 核改变权重及反证。 | 独立反例变更清单。不能断言实局反转。同命题新增及撤销反证后重排 |
| [F21.02.a](../../../docs/capabilities/mapping.md#f21-02-a) | 实证 | 全量 L3 与榜单成员对账，逐条核价值次序、补证优先级。TestRanking 核改变权重及反证。 | 01120 rankings 与 queue 对照 L3 原始 934 项，模拟调整权重仅检验排序 |
| [F21.02.b](../../../docs/capabilities/mapping.md#f21-02-b) | 缺证 | 全量 L3 与榜单成员对账，逐条核价值次序、补证优先级。TestRanking 核改变权重及反证。 | 01120 未见等价成员实局合并。真实重复去重无正例。补同题同主体同锚点重复样本并回查原分 |
| [F21.03.a](../../../docs/capabilities/mapping.md#f21-03-a) | 缺证 | 全量 L3 与榜单成员对账，逐条核价值次序、补证优先级。TestRanking 核改变权重及反证。 | 同命题实局反例。不能判断失效条件。提供同口径失败样本及证据重算 |
| [F21.03.b](../../../docs/capabilities/mapping.md#f21-03-b) | 缺证 | 全量 L3 与榜单成员对账，逐条核价值次序、补证优先级。TestRanking 核改变权重及反证。 | 独立反例变更清单。不能断言实局反转。同命题新增及撤销反证后重排 |
| [F16.03.a](../../../docs/capabilities/mapping.md#f16-03-a) | 缺证 | TestStrategyWaves 核分波唯一投入、恢复量及退出，换目标或失视不延续。 | 投入、退出与恢复补给原行。重复接触不能确定连续攻势。补同代退出和重返、同目标接手和去重调度记录 |
| [F18.01.a](../../../docs/capabilities/mapping.md#f18-01-a) | 缺证 | TestStrategyRelay 核收讯和到场。缺送达、缺到场、到期均不算支援。 | 同局团队送达与支援账本。不能判断实际支援或代价。补齐接收记录、同代到场、队伍账本及对照 |
| [F18.01.b](../../../docs/capabilities/mapping.md#f18-01-b) | 缺证 | TestStrategyRelay 核收讯和到场。缺送达、缺到场、到期均不算支援。 | 同局团队送达与支援账本。不能判断实际支援或代价。补齐接收记录、同代到场、队伍账本及对照 |
| [F18.01.c](../../../docs/capabilities/mapping.md#f18-01-c) | 缺证 | TestStrategyRelay 核收讯和到场。缺送达、缺到场、到期均不算支援。 | 同局团队送达与支援账本。不能判断实际支援或代价。补齐接收记录、同代到场、队伍账本及对照 |
| [F18.02.a](../../../docs/capabilities/mapping.md#f18-02-a) | 缺证 | TestStrategyBudget 和独立预算测试按两种次序核缺口 60、互斥各余 20、到账与切换边界。 | 同局团队送达与支援账本。不能判断实际支援或代价。补齐接收记录、同代到场、队伍账本及对照 |
| [F18.02.b](../../../docs/capabilities/mapping.md#f18-02-b) | 缺证 | TestStrategyBudget 和独立预算测试按两种次序核缺口 60、互斥各余 20、到账与切换边界。 | 同局团队送达与支援账本。不能判断实际支援或代价。补齐接收记录、同代到场、队伍账本及对照 |
| [F18.02.c](../../../docs/capabilities/mapping.md#f18-02-c) | 缺证 | TestStrategyBudget 和独立预算测试按两种次序核缺口 60、互斥各余 20、到账与切换边界。 | 同局团队送达与支援账本。不能判断实际支援或代价。补齐接收记录、同代到场、队伍账本及对照 |
| [F18.02.d](../../../docs/capabilities/mapping.md#f18-02-d) | 缺证 | TestStrategyBudget 和独立预算测试按两种次序核缺口 60、互斥各余 20、到账与切换边界。 | 同局团队送达与支援账本。不能判断实际支援或代价。补齐接收记录、同代到场、队伍账本及对照 |
| [F18.03.a](../../../docs/capabilities/mapping.md#f18-03-a) | 缺证 | TestStrategyTeam、TestStrategyRelay 核占用、归因、时差和对照。异局、循环、缺关联均不可归因。 | 同局团队送达与支援账本。不能判断实际支援或代价。补齐接收记录、同代到场、队伍账本及对照 |
| [F18.03.b](../../../docs/capabilities/mapping.md#f18-03-b) | 缺证 | TestStrategyTeam、TestStrategyRelay 核占用、归因、时差和对照。异局、循环、缺关联均不可归因。 | 同局团队送达与支援账本。不能判断实际支援或代价。补齐接收记录、同代到场、队伍账本及对照 |
| [F25.01.a](../../../docs/capabilities/mapping.md#f25-01-a) | 缺证 | TestStrategyRelay 核收讯和到场。缺送达、缺到场、到期均不算支援。 | 同局跨线消息及团队承诺。不能由同时操作证明协作。补当时盟友关系、收讯、到场与共同目标原行 |
| [F25.01.b](../../../docs/capabilities/mapping.md#f25-01-b) | 缺证 | TestStrategyRelay 核收讯和到场。缺送达、缺到场、到期均不算支援。 | 同局跨线消息及团队承诺。不能由同时操作证明协作。补当时盟友关系、收讯、到场与共同目标原行 |
| [F25.02.a](../../../docs/capabilities/mapping.md#f25-02-a) | 缺证 | TestStrategyTeam、TestStrategyRelay 核占用、归因、时差和对照。异局、循环、缺关联均不可归因。 | 同局跨线消息及团队承诺。不能由同时操作证明协作。补当时盟友关系、收讯、到场与共同目标原行 |
| [F25.02.b](../../../docs/capabilities/mapping.md#f25-02-b) | 缺证 | TestStrategyTeam、TestStrategyRelay 核占用、归因、时差和对照。异局、循环、缺关联均不可归因。 | 调度归因及同口径支援收益和原线损失。不能确定支援净差。补原线空缺区间、同次调动、同代损失及计价 |
| [F25.03.a](../../../docs/capabilities/mapping.md#f25-03-a) | 缺证 | TestStrategyWaves 核分波唯一投入、恢复量及退出，换目标或失视不延续。 | 投入、退出与恢复补给原行。重复接触不能确定连续攻势。补同代退出和重返、同目标接手和去重调度记录 |
| [F25.03.b](../../../docs/capabilities/mapping.md#f25-03-b) | 缺证 | TestStrategyWaves 核分波唯一投入、恢复量及退出，换目标或失视不延续。 | 投入、退出与恢复补给原行。重复接触不能确定连续攻势。补同代退出和重返、同目标接手和去重调度记录 |
| [F25.04.a](../../../docs/capabilities/mapping.md#f25-04-a) | 缺证 | TestStrategyRelay 核收讯和到场。缺送达、缺到场、到期均不算支援。 | 同局跨线消息及团队承诺。不能由同时操作证明协作。补当时盟友关系、收讯、到场与共同目标原行 |
| [F25.04.b](../../../docs/capabilities/mapping.md#f25-04-b) | 缺证 | TestStrategyShift、TestStrategyAlternatives 核前缀和持续部署，时代变化或重编码不新增依据。 | 逐线实际投入与续投条件。阶段边界不能独证战略转向。补转向前后部署、到场及后续投入反馈 |
| [F25.05.a](../../../docs/capabilities/mapping.md#f25-05-a) | 缺证 | TestStrategyWaves 核分波唯一投入、恢复量及退出，换目标或失视不延续。 | 投入、退出与恢复补给原行。重复接触不能确定连续攻势。补同代退出和重返、同目标接手和去重调度记录 |
| [F25.05.b](../../../docs/capabilities/mapping.md#f25-05-b) | 缺证 | TestStrategyWaves 核分波唯一投入、恢复量及退出，换目标或失视不延续。 | 投入、退出与恢复补给原行。重复接触不能确定连续攻势。补同代退出和重返、同目标接手和去重调度记录 |
| [F19.01.a](../../../docs/capabilities/mapping.md#f19-01-a) | 实证 | 逐局按轨、行、毫秒、同刻序号与引用对象核 L0。TestGraph 反转输入再查。 | 01120 timeline 的 3906 条原事件均在 L0 按行和轨序回查 |
| [F19.01.b](../../../docs/capabilities/mapping.md#f19-01-b) | 实证 | 逐局按轨、行、毫秒、同刻序号与引用对象核 L0。TestGraph 反转输入再查。 | 01120 timeline 的 3906 条原事件均在 L0 按行和轨序回查 |
| [F19.02.a](../../../docs/capabilities/mapping.md#f19-02-a) | 实证 | 跨窗行为与同代目标切换查原行。TestGraph 改时距和代次。 | 01120 同代容器 garrison 78 组，另用构造例检查跨窗和过期 |
| [F19.02.b](../../../docs/capabilities/mapping.md#f19-02-b) | 实证 | 逐局取同席不同设施推进窗的交集。TestOverlap 撤完成反馈、改为交替与同一设施。 | 01120 parallel 19 个推进交窗，未推断持续产出 |
| [F19.03.a](../../../docs/capabilities/mapping.md#f19-03-a) | 实证 | TestIndependentOutput 从下游 JSON 逐 17 项取回 L2/L3 并核阶段与选区。 | 01120 construction 41 个模式产生 44 个问题，包括 3 次取消的独立库存追问 |
| [F19.03.b](../../../docs/capabilities/mapping.md#f19-03-b) | 实证 | TestIndependentOutput 从下游 JSON 逐 17 项取回 L2/L3 并核阶段与选区。 | 01120 construction 41 个模式产生 44 个问题，包括 3 次取消的独立库存追问 |
| [F19.04.a](../../../docs/capabilities/mapping.md#f19-04-a) | 缺证 | 逐窗复算触发、残余与战术问题。空窗的无触发、缺轨、未实施和待处理分开。 | 真实修订前后对照。只能验证静态依赖。补空窗插入及跨阶段修订历史 |
| [F19.04.b](../../../docs/capabilities/mapping.md#f19-04-b) | 实证 | 逐窗复算触发、残余与战术问题。空窗的无触发、缺轨、未实施和待处理分开。 | 01120 residual 3119、state_change 491，范围为已导出的事件与逐席资源人口变动 |
| [F19.04.c](../../../docs/capabilities/mapping.md#f19-04-c) | 缺证 | 用独立原表判据和未扫描反例核分母。实局覆盖仅限登记的施工和抽取窗口。 | 独立盲标全窗。无法量真实漏检。补独立标注及匹配清单 |
| [F19.05.a](../../../docs/capabilities/mapping.md#f19-05-a) | 实证 | 每项 L2 查 L3 或无名活动标签。问题查角色、选项、前提及原行，未证的截止条件留缺。 | 01120 construction 41 个模式产生 44 个问题，包括 3 次取消的独立库存追问 |
| [F19.05.b](../../../docs/capabilities/mapping.md#f19-05-b) | 实证 | 每项 L2 查 L3 或无名活动标签。问题查角色、选项、前提及原行，未证的截止条件留缺。 | 01120 construction 41 个模式产生 44 个问题，包括 3 次取消的独立库存追问 |
| [F19.05.c](../../../docs/capabilities/mapping.md#f19-05-c) | 实证 | 每项 L2 查 L3 或无名活动标签。问题查角色、选项、前提及原行，未证的截止条件留缺。 | 01120 construction 41 个模式产生 44 个问题，包括 3 次取消的独立库存追问 |
| [F19.05.d](../../../docs/capabilities/mapping.md#f19-05-d) | 缺证 | 施工移除、退款保持独立问题。TestRanking、TestGraph 核合并、错题、撤反证和旧版引用。 | 01120 未见等价成员实局合并。真实重复去重无正例。补同题同主体同锚点重复样本并回查原分 |
| [F19.05.e](../../../docs/capabilities/mapping.md#f19-05-e) | 实证 | 施工移除、退款保持独立问题。TestRanking、TestGraph 核合并、错题、撤反证和旧版引用。 | 01120 construction 41 个模式产生 44 个问题，包括 3 次取消的独立库存追问 |
| [F19.05.f](../../../docs/capabilities/mapping.md#f19-05-f) | 缺证 | 施工移除、退款保持独立问题。TestRanking、TestGraph 核合并、错题、撤反证和旧版引用。 | 真实退款与撤回记录。不能实证资金释放。补同一笔归属与修订记录 |
| [F19.06.a](../../../docs/capabilities/mapping.md#f19-06-a) | 缺证 | TestTransfers 核批次与接收、代次复用及歧义断链。 | 分批接收角色与移交编号。不能证实批次接续。补同代送出接收和到达轨 |
| [F19.06.b](../../../docs/capabilities/mapping.md#f19-06-b) | 缺证 | TestTransfers 核批次与接收、代次复用及歧义断链。 | 分批接收角色与移交编号。不能证实批次接续。补同代送出接收和到达轨 |
| [F20.01.a](../../../docs/capabilities/mapping.md#f20-01-a) | 实证 | TestGoals 区分仅下令、启动、终止、达标与净成本，拒绝事后门槛。 | 01120 order 115 个下令追问，construction 41 个同代开工实例，不能仅凭下令绑定执行 |
| [F20.01.b](../../../docs/capabilities/mapping.md#f20-01-b) | 实证 | TestGoals 区分仅下令、启动、终止、达标与净成本，拒绝事后门槛。 | 01120 order 115 个下令追问，construction 41 个同代开工实例，不能仅凭下令绑定执行 |
| [F20.02.a](../../../docs/capabilities/mapping.md#f20-02-a) | 缺证 | TestGoals 区分仅下令、启动、终止、达标与净成本，拒绝事后门槛。 | 事先登记的目标与截止。不能认定真实达标。补版本目标及完成反馈 |
| [F20.02.b](../../../docs/capabilities/mapping.md#f20-02-b) | 缺证 | TestGoals 区分仅下令、启动、终止、达标与净成本，拒绝事后门槛。 | 事先登记的目标与截止。不能认定真实达标。补版本目标及完成反馈 |
| [F20.03.a](../../../docs/capabilities/mapping.md#f20-03-a) | 缺证 | TestGoals 区分仅下令、启动、终止、达标与净成本，拒绝事后门槛。 | 同口径后效及成本。不能核算收益。补前后观测与损失 |
| [F24.01.a](../../../docs/capabilities/mapping.md#f24-01-a) | 缺证 | 逐席核最早观测与重见。TestStrategyOpportunity 和独立时限测试核同刻后缀、零余量、晚一毫秒和缺通路。 | 未核可见权限及送达、可走通路与完整反馈。不能把触发直接计作错失。补同席带序号通知、可用时间与反馈覆盖后逐窗核算 |
| [F24.01.b](../../../docs/capabilities/mapping.md#f24-01-b) | 缺证 | 逐席核最早观测与重见。TestStrategyOpportunity 和独立时限测试核同刻后缀、零余量、晚一毫秒和缺通路。 | 未核可见权限及送达、可走通路与完整反馈。不能把触发直接计作错失。补同席带序号通知、可用时间与反馈覆盖后逐窗核算 |
| [F24.02.a](../../../docs/capabilities/mapping.md#f24-02-a) | 缺证 | 逐席核最早观测与重见。TestStrategyOpportunity 和独立时限测试核同刻后缀、零余量、晚一毫秒和缺通路。 | 未核可见权限及送达、可走通路与完整反馈。不能把触发直接计作错失。补同席带序号通知、可用时间与反馈覆盖后逐窗核算 |
| [F24.02.b](../../../docs/capabilities/mapping.md#f24-02-b) | 缺证 | 逐席核最早观测与重见。TestStrategyOpportunity 和独立时限测试核同刻后缀、零余量、晚一毫秒和缺通路。 | 未核可见权限及送达、可走通路与完整反馈。不能把触发直接计作错失。补同席带序号通知、可用时间与反馈覆盖后逐窗核算 |
| [F24.03.a](../../../docs/capabilities/mapping.md#f24-03-a) | 缺证 | 逐席核最早观测与重见。TestStrategyOpportunity 和独立时限测试核同刻后缀、零余量、晚一毫秒和缺通路。 | 未核可见权限及送达、可走通路与完整反馈。不能把触发直接计作错失。补同席带序号通知、可用时间与反馈覆盖后逐窗核算 |
| [F24.03.b](../../../docs/capabilities/mapping.md#f24-03-b) | 缺证 | 逐席核最早观测与重见。TestStrategyOpportunity 和独立时限测试核同刻后缀、零余量、晚一毫秒和缺通路。 | 未核可见权限及送达、可走通路与完整反馈。不能把触发直接计作错失。补同席带序号通知、可用时间与反馈覆盖后逐窗核算 |
| [F79.01](../../../docs/capabilities/mapping.md#f79-01) | 缺证 | 用独立原表判据和未扫描反例核分母。实局覆盖仅限登记的施工和抽取窗口。 | 独立盲标集及实际发布。不能估计真实错漏率。封存未见系列、双标裁决、全窗与发布清单复算 |
| [I2.03](../../../docs/capabilities/mapping.md#i2-03) | 缺证 | TestPacketBoundary 核原码、长度失真与停止位置。 | 原字节流。P0.2 不含未知指令字节边界。提供对应 DE 动作段再核长度 |
| [D4.01.a](../../../docs/capabilities/mapping.md#d4-01-a) | 实证 | 逐局按轨、行、毫秒、同刻序号与引用对象核 L0。TestGraph 反转输入再查。 | 01120 timeline 的 3906 条原事件均在 L0 按行和轨序回查 |
| [D5.02.a](../../../docs/capabilities/mapping.md#d5-02-a) | 缺证 | TestGraph 核空窗新增行、受影响消费者。TestIndependentOutput 从真实原行反查两个问题。 | 真实修订前后对照。只能验证静态依赖。补空窗插入及跨阶段修订历史 |
| [D5.02.b](../../../docs/capabilities/mapping.md#d5-02-b) | 缺证 | TestGraph 核空窗新增行、受影响消费者。TestIndependentOutput 从真实原行反查两个问题。 | 真实修订前后对照。只能验证静态依赖。补空窗插入及跨阶段修订历史 |
| [M2.03.a](../../../docs/capabilities/mapping.md#m2-03-a) | 实证 | 逐局取同席不同设施推进窗的交集。TestOverlap 撤完成反馈、改为交替与同一设施。 | 01120 parallel 19 个推进交窗，未推断持续产出 |
| [M2.03.b](../../../docs/capabilities/mapping.md#m2-03-b) | 缺证 | 逐局取同席不同设施推进窗的交集。TestOverlap 撤完成反馈、改为交替与同一设施。 | 设施完成与产物绑定。推进共现无法确认持续产出。提供两座独立设施的完整进度及完成轨 |
| [M3.03.b](../../../docs/capabilities/mapping.md#m3-03-b) | 缺证 | TestStrategyTeam、TestStrategyRelay 核占用、归因、时差和对照。异局、循环、缺关联均不可归因。 | 同局跨线消息及团队承诺。不能由同时操作证明协作。补当时盟友关系、收讯、到场与共同目标原行 |
| [M4.02.c](../../../docs/capabilities/mapping.md#m4-02-c) | 缺证 | TestStrategyTeam、TestStrategyRelay 核占用、归因、时差和对照。异局、循环、缺关联均不可归因。 | 调度归因及同口径支援收益和原线损失。不能确定支援净差。补原线空缺区间、同次调动、同代损失及计价 |
| [M4.03.a](../../../docs/capabilities/mapping.md#m4-03-a) | 缺证 | TestStrategyWaves 核分波唯一投入、恢复量及退出，换目标或失视不延续。 | 投入、退出与恢复补给原行。重复接触不能确定连续攻势。补同代退出和重返、同目标接手和去重调度记录 |
| [M4.03.b](../../../docs/capabilities/mapping.md#m4-03-b) | 缺证 | TestStrategyWaves 核分波唯一投入、恢复量及退出，换目标或失视不延续。 | 投入、退出与恢复补给原行。重复接触不能确定连续攻势。补同代退出和重返、同目标接手和去重调度记录 |
| [M5.01.d](../../../docs/capabilities/mapping.md#m5-01-d) | 实证 | 逐席核最早观测与重见。TestStrategyOpportunity 和独立时限测试核同刻后缀、零余量、晚一毫秒和缺通路。 | P0.2 r4 01120 spatial.sight 按席位、对象、代次取最早非记忆原行，共 234 组，仅首次观测 |
| [T1.01](../../../docs/capabilities/mapping.md#t1-01) | 实证 | 跨窗行为与同代目标切换查原行。TestGraph 改时距和代次。 | 01120 同代容器 garrison 78 组，另用构造例检查跨窗和过期 |
| [T1.02](../../../docs/capabilities/mapping.md#t1-02) | 实证 | TestRules 核角色、必要与替代条件、否决及错构建。TestGraph 核历史规则回查。 | 01120 角色同代容器配对 78 次，另测条件缺失 |
| [T1.03.a](../../../docs/capabilities/mapping.md#t1-03-a) | 实证 | TestRules 核角色、必要与替代条件、否决及错构建。TestGraph 核历史规则回查。 | 01120 角色同代容器配对 78 次，另测条件缺失 |
| [T1.03.b](../../../docs/capabilities/mapping.md#t1-03-b) | 实证 | TestRules 核角色、必要与替代条件、否决及错构建。TestGraph 核历史规则回查。 | 01120 construction 41 个模式产生 44 个问题，包括 3 次取消的独立库存追问 |
| [T1.03.c](../../../docs/capabilities/mapping.md#t1-03-c) | 缺证 | TestRules 核角色、必要与替代条件、否决及错构建。TestGraph 核历史规则回查。 | 真实旧版发布清单。不能证明历史版本适用域。补对应规则修订与构建声明后回放 |
| [T1.04.b](../../../docs/capabilities/mapping.md#t1-04-b) | 缺证 | TestGoals 区分仅下令、启动、终止、达标与净成本，拒绝事后门槛。 | 事先登记的目标与截止。不能认定真实达标。补版本目标及完成反馈 |
| [T1.04.c](../../../docs/capabilities/mapping.md#t1-04-c) | 缺证 | TestGoals 区分仅下令、启动、终止、达标与净成本，拒绝事后门槛。 | 同口径后效及成本。不能核算收益。补前后观测与损失 |
| [T1.05](../../../docs/capabilities/mapping.md#t1-05) | 缺证 | TestTransfers 核批次与接收、代次复用及歧义断链。 | 分批接收角色与移交编号。不能证实批次接续。补同代送出接收和到达轨 |
| [T2.01.a](../../../docs/capabilities/mapping.md#t2-01-a) | 实证 | 逐窗复算触发、残余与战术问题。空窗的无触发、缺轨、未实施和待处理分开。 | 01120 residual 3119、state_change 491，范围为已导出的事件与逐席资源人口变动 |
| [T2.01.b](../../../docs/capabilities/mapping.md#t2-01-b) | 缺证 | 逐窗复算触发、残余与战术问题。空窗的无触发、缺轨、未实施和待处理分开。 | 未执行任务实录。不能据空白推定无触发。补任务状态和轨覆盖 |
| [T2.02](../../../docs/capabilities/mapping.md#t2-02) | 实证 | TestIndependentOutput 从下游 JSON 逐 17 项取回 L2/L3 并核阶段与选区。 | 01120 construction 41 个模式产生 44 个问题，包括 3 次取消的独立库存追问 |
| [T2.03.a](../../../docs/capabilities/mapping.md#t2-03-a) | 实证 | 每项 L2 查 L3 或无名活动标签。问题查角色、选项、前提及原行，未证的截止条件留缺。 | 01120 construction 41 个模式产生 44 个问题，包括 3 次取消的独立库存追问 |
| [T2.03.b](../../../docs/capabilities/mapping.md#t2-03-b) | 实证 | 每项 L2 查 L3 或无名活动标签。问题查角色、选项、前提及原行，未证的截止条件留缺。 | 01120 rankings 与 queue 对照 L3 原始 934 项，模拟调整权重仅检验排序 |
| [T3.01.a](../../../docs/capabilities/mapping.md#t3-01-a) | 实证 | 每项 L2 查 L3 或无名活动标签。问题查角色、选项、前提及原行，未证的截止条件留缺。 | 01120 construction 41 个模式产生 44 个问题，包括 3 次取消的独立库存追问 |
| [T3.01.b](../../../docs/capabilities/mapping.md#t3-01-b) | 缺证 | 施工移除、退款保持独立问题。TestRanking、TestGraph 核合并、错题、撤反证和旧版引用。 | 01120 未见等价成员实局合并。真实重复去重无正例。补同题同主体同锚点重复样本并回查原分 |
| [T3.02.a](../../../docs/capabilities/mapping.md#t3-02-a) | 缺证 | 施工移除、退款保持独立问题。TestRanking、TestGraph 核合并、错题、撤反证和旧版引用。 | 真实退款与撤回记录。不能实证资金释放。补同一笔归属与修订记录 |
| [T3.02.b](../../../docs/capabilities/mapping.md#t3-02-b) | 实证 | 施工移除、退款保持独立问题。TestRanking、TestGraph 核合并、错题、撤反证和旧版引用。 | 01120 construction 41 个模式产生 44 个问题，包括 3 次取消的独立库存追问 |
| [T4.01.a](../../../docs/capabilities/mapping.md#t4-01-a) | 实证 | 全量 L3 与榜单成员对账，逐条核价值次序、补证优先级。TestRanking 核改变权重及反证。 | 01120 rankings 与 queue 对照 L3 原始 934 项，模拟调整权重仅检验排序 |
| [T4.01.b](../../../docs/capabilities/mapping.md#t4-01-b) | 实证 | 全量 L3 与榜单成员对账，逐条核价值次序、补证优先级。TestRanking 核改变权重及反证。 | 01120 rankings 与 queue 对照 L3 原始 934 项，模拟调整权重仅检验排序 |
| [T4.02](../../../docs/capabilities/mapping.md#t4-02) | 实证 | 全量 L3 与榜单成员对账，逐条核价值次序、补证优先级。TestRanking 核改变权重及反证。 | 01120 rankings 与 queue 对照 L3 原始 934 项，模拟调整权重仅检验排序 |
| [B3.01.a](../../../docs/capabilities/mapping.md#b3-01-a) | 缺证 | TestStrategyBudget 和独立预算测试按两种次序核缺口 60、互斥各余 20、到账与切换边界。 | 支用和授权共享库存的逐笔证明。不能判断当局方案可负担性。补所有者、到账、已占用与实际需求逐项复算 |
| [B3.01.b](../../../docs/capabilities/mapping.md#b3-01-b) | 缺证 | TestStrategyBudget 和独立预算测试按两种次序核缺口 60、互斥各余 20、到账与切换边界。 | 支用和授权共享库存的逐笔证明。不能判断当局方案可负担性。补所有者、到账、已占用与实际需求逐项复算 |
| [B3.01.c](../../../docs/capabilities/mapping.md#b3-01-c) | 缺证 | TestStrategyBudget 和独立预算测试按两种次序核缺口 60、互斥各余 20、到账与切换边界。 | 支用和授权共享库存的逐笔证明。不能判断当局方案可负担性。补所有者、到账、已占用与实际需求逐项复算 |
| [B3.02.a](../../../docs/capabilities/mapping.md#b3-02-a) | 缺证 | TestStrategyBudget 和独立预算测试按两种次序核缺口 60、互斥各余 20、到账与切换边界。 | 人员及设施任务切换耗时。不能核全局重复占用。补同代设施人员有效区间及切换规则 |
| [T5.01](../../../docs/capabilities/mapping.md#t5-01) | 缺证 | 逐席核最早观测与重见。TestStrategyOpportunity 和独立时限测试核同刻后缀、零余量、晚一毫秒和缺通路。 | 未核可见权限及送达、可走通路与完整反馈。不能把触发直接计作错失。补同席带序号通知、可用时间与反馈覆盖后逐窗核算 |
| [T5.02.a](../../../docs/capabilities/mapping.md#t5-02-a) | 缺证 | 逐席核最早观测与重见。TestStrategyOpportunity 和独立时限测试核同刻后缀、零余量、晚一毫秒和缺通路。 | 未核可见权限及送达、可走通路与完整反馈。不能把触发直接计作错失。补同席带序号通知、可用时间与反馈覆盖后逐窗核算 |
| [T5.02.b](../../../docs/capabilities/mapping.md#t5-02-b) | 缺证 | 逐席核最早观测与重见。TestStrategyOpportunity 和独立时限测试核同刻后缀、零余量、晚一毫秒和缺通路。 | 未核可见权限及送达、可走通路与完整反馈。不能把触发直接计作错失。补同席带序号通知、可用时间与反馈覆盖后逐窗核算 |
| [T5.02.c](../../../docs/capabilities/mapping.md#t5-02-c) | 缺证 | 逐席核最早观测与重见。TestStrategyOpportunity 和独立时限测试核同刻后缀、零余量、晚一毫秒和缺通路。 | 未核可见权限及送达、可走通路与完整反馈。不能把触发直接计作错失。补同席带序号通知、可用时间与反馈覆盖后逐窗核算 |
| [T5.03](../../../docs/capabilities/mapping.md#t5-03) | 缺证 | 逐席核最早观测与重见。TestStrategyOpportunity 和独立时限测试核同刻后缀、零余量、晚一毫秒和缺通路。 | 未核可见权限及送达、可走通路与完整反馈。不能把触发直接计作错失。补同席带序号通知、可用时间与反馈覆盖后逐窗核算 |
| [T6.01.b](../../../docs/capabilities/mapping.md#t6-01-b) | 缺证 | TestStrategyTeam、TestStrategyRelay 核占用、归因、时差和对照。异局、循环、缺关联均不可归因。 | 同局跨线消息及团队承诺。不能由同时操作证明协作。补当时盟友关系、收讯、到场与共同目标原行 |
| [T6.01.c](../../../docs/capabilities/mapping.md#t6-01-c) | 缺证 | TestStrategyTeam、TestStrategyRelay 核占用、归因、时差和对照。异局、循环、缺关联均不可归因。 | 同局跨线消息及团队承诺。不能由同时操作证明协作。补当时盟友关系、收讯、到场与共同目标原行 |
| [T6.02.a](../../../docs/capabilities/mapping.md#t6-02-a) | 缺证 | TestStrategyWaves 核分波唯一投入、恢复量及退出，换目标或失视不延续。 | 投入、退出与恢复补给原行。重复接触不能确定连续攻势。补同代退出和重返、同目标接手和去重调度记录 |
| [T6.02.b](../../../docs/capabilities/mapping.md#t6-02-b) | 缺证 | TestStrategyWaves 核分波唯一投入、恢复量及退出，换目标或失视不延续。 | 投入、退出与恢复补给原行。重复接触不能确定连续攻势。补同代退出和重返、同目标接手和去重调度记录 |
| [T6.03.a](../../../docs/capabilities/mapping.md#t6-03-a) | 缺证 | TestStrategyShift、TestStrategyAlternatives 核前缀和持续部署，时代变化或重编码不新增依据。 | 逐线实际投入与续投条件。阶段边界不能独证战略转向。补转向前后部署、到场及后续投入反馈 |
| [T6.03.b](../../../docs/capabilities/mapping.md#t6-03-b) | 缺证 | TestStrategyShift、TestStrategyAlternatives 核前缀和持续部署，时代变化或重编码不新增依据。 | 逐线实际投入与续投条件。阶段边界不能独证战略转向。补转向前后部署、到场及后续投入反馈 |
| [K5.01](../../../docs/capabilities/mapping.md#k5-01) | 缺证 | TestStrategyShift、TestStrategyAlternatives 核前缀和持续部署，时代变化或重编码不新增依据。 | 独立同条件试验和同局重编码对应。不能估计跨局效果。补机制条件、原局身份与独立尝试记录 |
| [G3.01.a](../../../docs/capabilities/mapping.md#g3-01-a) | 实证 | TestActualPrefix 读 01120 真局第 7 条命令并改代次。TestEvalPrefix 替换赛果与隐藏记录。逐席复算 L3 比重。 | r4 01120 commands 第7行 728ms 对象3402代1，前缀授权另为构造 |
| [G3.03](../../../docs/capabilities/mapping.md#g3-03) | 缺证 | TestActualPrefix 读 01120 真局第 7 条命令并改代次。TestEvalPrefix 替换赛果与隐藏记录。逐席复算 L3 比重。 | 真实玩家可见性声明。无法证明实局事前所见。补观察方授权及同刻截止原行后隔离复算 |
| [G3.04.a](../../../docs/capabilities/mapping.md#g3-04-a) | 实证 | TestActualPrefix 读 01120 真局第 7 条命令并改代次。TestEvalPrefix 替换赛果与隐藏记录。逐席复算 L3 比重。 | r4 01120 及同局发现输出的 L3 与 audit.Shares，模型消费未实调 |
| [G3.04.b](../../../docs/capabilities/mapping.md#g3-04-b) | 实证 | TestActualPrefix 读 01120 真局第 7 条命令并改代次。TestEvalPrefix 替换赛果与隐藏记录。逐席复算 L3 比重。 | r4 01120 及同局发现输出的 L3 与 audit.Shares，模型消费未实调 |
| [G6.01.a](../../../docs/capabilities/mapping.md#g6-01-a) | 缺证 | 构造三局独立验算最优配对、位置和同题约束、弃答与重复误报。未扫描、同系列和自仲裁拒绝。 | 独立盲标集及实际发布。不能估计真实错漏率。封存未见系列、双标裁决、全窗与发布清单复算 |
| [G6.01.b](../../../docs/capabilities/mapping.md#g6-01-b) | 缺证 | 构造三局独立验算最优配对、位置和同题约束、弃答与重复误报。未扫描、同系列和自仲裁拒绝。 | 独立盲标集及实际发布。不能估计真实错漏率。封存未见系列、双标裁决、全窗与发布清单复算 |
| [G6.01.c](../../../docs/capabilities/mapping.md#g6-01-c) | 缺证 | 构造三局独立验算最优配对、位置和同题约束、弃答与重复误报。未扫描、同系列和自仲裁拒绝。 | 独立盲标集及实际发布。不能估计真实错漏率。封存未见系列、双标裁决、全窗与发布清单复算 |
| [G6.01.d](../../../docs/capabilities/mapping.md#g6-01-d) | 缺证 | 构造三局独立验算最优配对、位置和同题约束、弃答与重复误报。未扫描、同系列和自仲裁拒绝。 | 独立盲标集及实际发布。不能估计真实错漏率。封存未见系列、双标裁决、全窗与发布清单复算 |
| [G6.01.e](../../../docs/capabilities/mapping.md#g6-01-e) | 缺证 | 构造三局独立验算最优配对、位置和同题约束、弃答与重复误报。未扫描、同系列和自仲裁拒绝。 | 独立盲标集及实际发布。不能估计真实错漏率。封存未见系列、双标裁决、全窗与发布清单复算 |
| [G6.01.f](../../../docs/capabilities/mapping.md#g6-01-f) | 缺证 | 构造三局独立验算最优配对、位置和同题约束、弃答与重复误报。未扫描、同系列和自仲裁拒绝。 | 独立盲标集及实际发布。不能估计真实错漏率。封存未见系列、双标裁决、全窗与发布清单复算 |
| [G6.01.g](../../../docs/capabilities/mapping.md#g6-01-g) | 缺证 | 构造三局独立验算最优配对、位置和同题约束、弃答与重复误报。未扫描、同系列和自仲裁拒绝。 | 独立盲标集及实际发布。不能估计真实错漏率。封存未见系列、双标裁决、全窗与发布清单复算 |
