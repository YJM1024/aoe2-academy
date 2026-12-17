# P0.2 单局比赛分析 · 独立验收

> **历史验收**　保留原候选的验证设计或记录。计划不代表已经执行，旧结论不延伸至当前产品。 [查看说明](../../README.md)

本次可交接十局实测产物，保留全部缺证，整版未全项通过。按两棵树与 mapping.md 的 P0.2 末项核对，分母与 tasks.md 一致。下表的“可核”只指本次实测的规定口径。“合成已核”表示规则在补充声明或构造输入下通过，真实依据仍缺。合成输入可覆盖部分判据，不能替代同构建实证。所有补充输入里由提供人声明的语义单列，未作为 SAGE 自证。

| 范围 | 末项 | 可核 | 缺实局依据，已核构造或附加声明 |
|---|---:|---:|---:|
| 产品 | 71 | 29 | 42 |
| 能力 | 70 | 25 | 45 |
| 合计 | 141 | 54 | 87 |

## 固定候选与复验

- 本机证据根为 `outputs/p02-accept/r4/`。候选清单 candidate.json 共 198 个文件，SHA-256 为 `7a18dac49a93e57932ee651194aa9cf3432c570bb05d8171e27c29884030d605`。独立构建的 matchdata 为 `c1518a7e219f74e42252bd3b7677f3fd7654675ad2e45fe076279942e7c6a98d`。pilot.py 前后复核见 run.log。仅核内容和文件权限。Go 模块统计缓存写入受限，build-r4.log 记录构建返回 0，缓存冷热未知。
- unit.log 中四包 46 项通过。consumer.log 另含独审测试 TestReopenedLinks，用下阶段可读的 JSON 冷开 01120，复核编组、死亡归因、资源、升级、共同窗口和拒收。另有 6 项未提供外部资料，TestBlindCorpus、TestExistingStoreParity、TestSAGECorpus、TestRecordingCorpus、TestStudyCorpus、TestCheckCorpus 未执行，均不计通过。实局另由 CLI 独立验证。第一次独审脚本因变量初始化顺序中止，修复后的 r2 只作预审。r3 加入显式补充声明，r4 增补定位和跨线接口。两次独立编译的可执行代码段摘要不同，故用 r4 全量重跑，十局分析结果逐字节一致。下列证据均取 r4。补充抽查脚本在本机 outputs/p02-accept/inspect_rows.py，独立于冻结用例，逐行补查离场、分段计数与前版文件摘要。
- 复现时在仓库根使用 `.venv/bin/python -B tests/p02/run.py NEW` 创建新候选，然后 `.venv/bin/python -B tests/p02/run.py NEW PIN` 使用新打印的摘要全量复验。需同一 P0.1 库、oracle.json 与 00123 补例库。缺补例库时用 `.venv/bin/python -B tests/p02/boundary.py` 从指定原表和 P0.1 final 在新目录重建。旧证据目录不可混用。
- 命令及返回值在 calls.jsonl。下阶段读取 results 下十个按材料 ID 命名的 JSON，以 verified.jsonl 的 key、id、sha 核对。projection、synthetic、boundary、cut、page 均是验收专用，禁止并入十局。

## 实测与拒收

- DuckDB 独立读取 store2 原表，逐局核对 120 个成员的 P0.1 原件摘要。全量对照 49,048 个命令、159,948 个事件、36,514 个非中立席位读数、1,853 对校时锚点、80 段阶段和 61,627 条已列设施进度。共核 1,916 次任务目标切换，每次核命令与前后实体原行。另按阶段复核切换和重复数，见 exit.log。目标改变不能证明任务完成。
- 逐区域和时刻对照 73,068 条视野覆盖记录，按格子首次可见时刻独立求探索并集下界。对 809,073 条视野变化检查时龄和记忆不漂移，每局等距抽约 80 条回查实体及掩码原行。41,481 条伤害和死亡反馈中核对列出的 982 个同代损失，428 个两区共享。仅按配对对象数解释，不推断伤害值、击杀归因和资源价值。
- 核到 1,715 个完工、85 个取消令后移除、96 个未决，按单局可核结局复算比例。额外 00123 的对象 5386 在 1,008,202 毫秒开工，1,009,008 毫秒有取消命令及死亡通知，1,009,021 毫秒实体移除。预查曾提前以 806 毫秒截断。修复后原件和只删命令 4198 的副本均保留实体行 3187281 和 819 毫秒时长，副本未认定取消。
- 01120 使用每页 3 点复算，合并分页后与默认结果一致。另核左闭右开 24102–25104 毫秒窗和两块自定义区域。无效窗、负起点、倒置区域、零页长拒绝。合成 facts 的木材左端均值为 45，缺失视野和独立时钟保持未知。
- synthetic.json 给 01120 的原行附加人工声明，独立复算交付、人时、覆盖、阻塞上下界、队列、产能互斥时长、响应及两线转折。错局、换代、重复金额冲突、命令冒充完工、设施状态重叠、时刻错位六例拒绝。实局未提供这些声明，不能把测试数值归到对应比赛。区域通行、威胁、控制与替代路径另按包内构造测试核对。

## 使用边界

- 只读本地 JSON 时，可依赖带原行的实测结果和明确的缺口。补充声明仅核材料、引用和内部相容性，不证明输入语义。逐项“合成已核”包含以真实原行作为锚点但额外标注由测试提供的情况。
- [定位及分线接口](../../decisions/p0.2/links.md)和[跨线与资源接口](../../decisions/p0.2/support.md)按需由 Go 消费者调用。普通 CLI 的 JSON 不自动生成外部构建映射、求援关系、团队身份或镜头。需要真实结论时，逐项补同局且可独立核明的依据，再重验相应结论。
- 结果含全图轨。按所有者筛选对象不能作为玩家授权视角。视野面积按现有掩码解释，探索并集只报本窗内可证下界。

## 逐项结论

| 叶项 | 结论 | 依据或补验条件 |
|---|---|---|
| [F09.01.a](../../../docs/capabilities/mapping.md#f09-01-a) | 可核 | timeline 逐行核时序与相邻世界时差，clock 同局事件和实体创建锚点。TestClock 拒绝中段漂移、异主、单位错和重复。 |
| [F09.01.b](../../../docs/capabilities/mapping.md#f09-01-b) | 可核 | timeline 逐行核时序与相邻世界时差，clock 同局事件和实体创建锚点。TestClock 拒绝中段漂移、异主、单位错和重复。 |
| [F09.02.a](../../../docs/capabilities/mapping.md#f09-02-a) | 缺证（合成已核） | TestReopenedLinks 核 01120 两席研究与完成原行 844→1152、644→960。科技 101 的时代映射使用测试构建，需独立词典。 |
| [F09.02.b](../../../docs/capabilities/mapping.md#f09-02-b) | 可核 | phases 各席独立时界，升级观测前后时刻与原始行对照。 |
| [F09.03.a](../../../docs/capabilities/mapping.md#f09-03-a) | 可核 | samples 全量人口与资源、comparison 共同积分。TestEconomy 单方尾段不得延长共同窗口。 |
| [F09.03.b](../../../docs/capabilities/mapping.md#f09-03-b) | 可核 | samples 全量人口与资源、comparison 共同积分。TestEconomy 单方尾段不得延长共同窗口。 |
| [F09.03.c](../../../docs/capabilities/mapping.md#f09-03-c) | 缺证（合成已核） | CompareLines 按逐席阶段列两线覆盖。测试产能及到场量共同窗 1001 毫秒，核无交集及异步采样。需真实持续投入与到场依据。 |
| [F09.04.a](../../../docs/capabilities/mapping.md#f09-04-a) | 缺证（合成已核） | 补充 lines 的持续转向、零投入段和尾端未定均已核。真实投入和产能轨仍缺。 |
| [F09.04.b](../../../docs/capabilities/mapping.md#f09-04-b) | 缺证（合成已核） | 补充 lines 的持续转向、零投入段和尾端未定均已核。真实投入和产能轨仍缺。 |
| [F10.01.a](../../../docs/capabilities/mapping.md#f10-01-a) | 可核 | economy 九字段按席对原行、实际首末差与左端积分。断档单列，首末差仅为观测净变。 |
| [F10.01.b](../../../docs/capabilities/mapping.md#f10-01-b) | 可核 | economy 九字段按席对原行、实际首末差与左端积分。断档单列，首末差仅为观测净变。 |
| [F10.01.c](../../../docs/capabilities/mapping.md#f10-01-c) | 缺证（合成已核） | 补充 ledger 去重交付、累计差、支出与残差，核覆盖内外和零值。缺经独立验证的逐笔真实流水。 |
| [F10.01.d](../../../docs/capabilities/mapping.md#f10-01-d) | 缺证（合成已核） | 补充 ledger 去重交付、累计差、支出与残差，核覆盖内外和零值。缺经独立验证的逐笔真实流水。 |
| [F10.01.e](../../../docs/capabilities/mapping.md#f10-01-e) | 缺证（合成已核） | 补充 ledger 去重交付、累计差、支出与残差，核覆盖内外和零值。缺经独立验证的逐笔真实流水。 |
| [F10.01.f](../../../docs/capabilities/mapping.md#f10-01-f) | 缺证（合成已核） | 补充 work、pause，核 3042 人毫秒、名单与换工。需真实同代作业、行走和停工反馈。 |
| [F10.01.g](../../../docs/capabilities/mapping.md#f10-01-g) | 缺证（合成已核） | 补充 work、pause，核 3042 人毫秒、名单与换工。需真实同代作业、行走和停工反馈。 |
| [F10.01.h](../../../docs/capabilities/mapping.md#f10-01-h) | 缺证（合成已核） | 补充 work、pause，核 3042 人毫秒、名单与换工。需真实同代作业、行走和停工反馈。 |
| [F10.01.i](../../../docs/capabilities/mapping.md#f10-01-i) | 缺证（合成已核） | 补充 work、pause，核 3042 人毫秒、名单与换工。需真实同代作业、行走和停工反馈。 |
| [F10.01.j](../../../docs/capabilities/mapping.md#f10-01-j) | 缺证（合成已核） | 补充 ledger 去重交付、累计差、支出与残差，核覆盖内外和零值。缺经独立验证的逐笔真实流水。 |
| [F10.01.k](../../../docs/capabilities/mapping.md#f10-01-k) | 缺证（合成已核） | 补充同批次交付及作业交集，按 6045 毫秒覆盖复算，核零分母。缺实局同批配对。 |
| [F10.01.l](../../../docs/capabilities/mapping.md#f10-01-l) | 缺证（合成已核） | 补充 work、delivery 和 site_lost，核共同有效窗内在采名单、人时与失点时刻。实局无同口径归属。 |
| [F10.01.m](../../../docs/capabilities/mapping.md#f10-01-m) | 缺证（合成已核） | 补充同批次交付及作业交集，按 6045 毫秒覆盖复算，核零分母。缺实局同批配对。 |
| [F10.01.n](../../../docs/capabilities/mapping.md#f10-01-n) | 可核 | economy 九字段按席对原行、实际首末差与左端积分。断档单列，首末差仅为观测净变。 |
| [F10.02.a](../../../docs/capabilities/mapping.md#f10-02-a) | 缺证（合成已核） | 补充 cap、no_queue 与 population_blocked，分开核触顶、阻塞、上下界。真实 maxPop 语义及队列阻因未定。 |
| [F10.02.b](../../../docs/capabilities/mapping.md#f10-02-b) | 缺证（合成已核） | 补充 cap、no_queue 与 population_blocked，分开核触顶、阻塞、上下界。真实 maxPop 语义及队列阻因未定。 |
| [F10.03.a](../../../docs/capabilities/mapping.md#f10-03-a) | 可核 | 库存与面积曲线逐点核变化双端、误差与省点数。01120 三点分页后合并核全量一致。 |
| [F10.03.b](../../../docs/capabilities/mapping.md#f10-03-b) | 可核 | 库存与面积曲线逐点核变化双端、误差与省点数。01120 三点分页后合并核全量一致。 |
| [F10.04.a](../../../docs/capabilities/mapping.md#f10-04-a) | 缺证（合成已核） | 补充 cap、no_queue 与 population_blocked，分开核触顶、阻塞、上下界。真实 maxPop 语义及队列阻因未定。 |
| [F10.04.b](../../../docs/capabilities/mapping.md#f10-04-b) | 缺证（合成已核） | 补充 cap、no_queue 与 population_blocked，分开核触顶、阻塞、上下界。真实 maxPop 语义及队列阻因未定。 |
| [F10.04.c](../../../docs/capabilities/mapping.md#f10-04-c) | 缺证（合成已核） | 补充 cap、no_queue 与 population_blocked，分开核触顶、阻塞、上下界。真实 maxPop 语义及队列阻因未定。 |
| [F11.01.a](../../../docs/capabilities/mapping.md#f11-01-a) | 缺证（合成已核） | 补充任务历史，核下令、接受、启动、完工与生效或首达时差。需同构建实局回执。 |
| [F11.01.b](../../../docs/capabilities/mapping.md#f11-01-b) | 缺证（合成已核） | 补充任务历史，核下令、接受、启动、完工与生效或首达时差。需同构建实局回执。 |
| [F11.01.c](../../../docs/capabilities/mapping.md#f11-01-c) | 缺证（合成已核） | 补充任务历史，核下令、接受、启动、完工与生效或首达时差。需同构建实局回执。 |
| [F11.02.a](../../../docs/capabilities/mapping.md#f11-02-a) | 可核 | 00123 原件和去命令副本均核 819 ms 生灭，核取消令另存且去令后原因未定。TestTransient 检查换代与缺移除。 |
| [F11.02.b](../../../docs/capabilities/mapping.md#f11-02-b) | 可核 | 00123 原件和去命令副本均核 819 ms 生灭，核取消令另存且去令后原因未定。TestTransient 检查换代与缺移除。 |
| [F11.02.c](../../../docs/capabilities/mapping.md#f11-02-c) | 可核 | production.instances 同代工期按开工、完工原时差复算，未决独列。 |
| [F11.02.d](../../../docs/capabilities/mapping.md#f11-02-d) | 可核 | 施工取消口径限同代取消令后移除。分母只含完工和该类取消，零分母无率。 |
| [F11.03.a](../../../docs/capabilities/mapping.md#f11-03-a) | 缺证（合成已核） | 显式任务 cancel_test 依次入队、重排、取消，禁止将命令当完工。真实任务实例与反馈未齐。 |
| [F11.03.b](../../../docs/capabilities/mapping.md#f11-03-b) | 缺证（合成已核） | 显式任务 cancel_test 依次入队、重排、取消，禁止将命令当完工。真实任务实例与反馈未齐。 |
| [F11.03.c](../../../docs/capabilities/mapping.md#f11-03-c) | 缺证（合成已核） | 补充任务历史，核下令、接受、启动、完工与生效或首达时差。需同构建实局回执。 |
| [F11.04.a](../../../docs/capabilities/mapping.md#f11-04-a) | 缺证（合成已核） | 补充 running、idle、blocked，互斥重算四段时长及利用率，交叠拒收。需实局可生产和阻因依据。 |
| [F11.04.b](../../../docs/capabilities/mapping.md#f11-04-b) | 缺证（合成已核） | 补充 running、idle、blocked，互斥重算四段时长及利用率，交叠拒收。需实局可生产和阻因依据。 |
| [F11.04.c](../../../docs/capabilities/mapping.md#f11-04-c) | 缺证（合成已核） | 补充 running、idle、blocked，互斥重算四段时长及利用率，交叠拒收。需实局可生产和阻因依据。 |
| [F11.04.d](../../../docs/capabilities/mapping.md#f11-04-d) | 缺证（合成已核） | 补充 running、idle、blocked，互斥重算四段时长及利用率，交叠拒收。需实局可生产和阻因依据。 |
| [F11.04.e](../../../docs/capabilities/mapping.md#f11-04-e) | 缺证（合成已核） | 补充 running、idle、blocked，互斥重算四段时长及利用率，交叠拒收。需实局可生产和阻因依据。 |
| [F11.04.f](../../../docs/capabilities/mapping.md#f11-04-f) | 缺证（合成已核） | 补充连续任务，分开核 3081–4082 毫秒达标边界及 6084 毫秒首次产出。缺实局阈值与反馈。 |
| [F11.04.g](../../../docs/capabilities/mapping.md#f11-04-g) | 缺证（合成已核） | 补充连续任务，分开核 3081–4082 毫秒达标边界及 6084 毫秒首次产出。缺实局阈值与反馈。 |
| [F13.01.a](../../../docs/capabilities/mapping.md#f13-01-a) | 可核 | spatial.contacts 逐行核伤害和死亡反馈。TestSpatialGenerations 核区外观测切段，片段不证明连续投入。 |
| [F13.01.b](../../../docs/capabilities/mapping.md#f13-01-b) | 可核 | spatial.contacts 逐行核伤害和死亡反馈。TestSpatialGenerations 核区外观测切段，片段不证明连续投入。 |
| [F13.02.a](../../../docs/capabilities/mapping.md#f13-02-a) | 可核 | losses 仅核同代死亡通知和 died 配对的玩家对象数，跨区并集去重。未知价值不折算。 |
| [F13.02.b](../../../docs/capabilities/mapping.md#f13-02-b) | 可核 | losses 仅核同代死亡通知和 died 配对的玩家对象数，跨区并集去重。未知价值不折算。 |
| [F13.03.a](../../../docs/capabilities/mapping.md#f13-03-a) | 缺证（合成已核） | TestSupportRelay 逐段核请求、收到、出发、到场与共同目标，往返时差异号。缺实局消息、响应关系及共同作用依据。 |
| [F13.03.b](../../../docs/capabilities/mapping.md#f13-03-b) | 可核 | links 全量按起止时间复算交叠和时差，仅指反馈跨度。 |
| [F13.04.a](../../../docs/capabilities/mapping.md#f13-04-a) | 可核 | segments 的离场依据逐行回查所属、容器、移除与末见。仅有容器 ID 时类型未知，后续不足时保留未知。 |
| [F13.04.b](../../../docs/capabilities/mapping.md#f13-04-b) | 可核 | losses 仅核同代死亡通知和 died 配对的玩家对象数，跨区并集去重。未知价值不折算。 |
| [F14.01.a](../../../docs/capabilities/mapping.md#f14-01-a) | 可核 | sight 全序列核旧坐标、年龄，抽原实体和掩码行。TestSpatialMask 核冲突和失视。 |
| [F14.01.b](../../../docs/capabilities/mapping.md#f14-01-b) | 可核 | sight 全序列核旧坐标、年龄，抽原实体和掩码行。TestSpatialMask 核冲突和失视。 |
| [F14.01.c](../../../docs/capabilities/mapping.md#f14-01-c) | 可核 | coverage 各席两区逐时刻复算当前格及首次可见并集下界，facts 缺轨不报零。 |
| [F14.01.d](../../../docs/capabilities/mapping.md#f14-01-d) | 可核 | coverage 各席两区逐时刻复算当前格及首次可见并集下界，facts 缺轨不报零。 |
| [F14.02.a](../../../docs/capabilities/mapping.md#f14-02-a) | 缺证（合成已核） | TestSpatialRules 核绕行、冷却截断和缺边。仍需实局时变阻挡和目标资格。 |
| [F14.02.b](../../../docs/capabilities/mapping.md#f14-02-b) | 缺证（合成已核） | TestSpatialRules 核绕行、冷却截断和缺边。仍需实局时变阻挡和目标资格。 |
| [F14.03.a](../../../docs/capabilities/mapping.md#f14-03-a) | 缺证（合成已核） | TestSpatialRules 核控制时段及撤去对手受限反馈后降级。需实局对方受限和绕行证据。 |
| [F14.03.b](../../../docs/capabilities/mapping.md#f14-03-b) | 缺证（合成已核） | TestSpatialRules 核控制时段及撤去对手受限反馈后降级。需实局对方受限和绕行证据。 |
| [F14.04.a](../../../docs/capabilities/mapping.md#f14-04-a) | 缺证（合成已核） | ResourceHistory 核 01120 第 73 行及对应掩码，TestSupportResource 核记忆与工人约束。需同版本资源类型和余量字典。 |
| [F14.04.b](../../../docs/capabilities/mapping.md#f14-04-b) | 缺证（合成已核） | TestSpatialGather 核停复采、余量归零和瓶颈重叠。需实局替代通路与作业反馈。 |
| [F15.01.a](../../../docs/capabilities/mapping.md#f15-01-a) | 可核 | timeline 保留所有发令，复核疑似重复行与同对象。phases 逐段原始数、可核分钟数和峰值对照。 |
| [F15.01.b](../../../docs/capabilities/mapping.md#f15-01-b) | 可核 | task_switches 逐条核发令、同主前后实体与独立目标读数。未核完成和收益。 |
| [F15.02.a](../../../docs/capabilities/mapping.md#f15-02-a) | 可核 | timeline 保留所有发令，复核疑似重复行与同对象。phases 逐段原始数、可核分钟数和峰值对照。 |
| [F15.02.b](../../../docs/capabilities/mapping.md#f15-02-b) | 可核 | 逐段列同窗口实际目标切换、疑似重复与峰值。原始点击和有效切换分开，不推断效率。 |
| [F16.01.a](../../../docs/capabilities/mapping.md#f16-01-a) | 缺证（合成已核） | CompareLines 按逐席阶段列两线覆盖。测试产能及到场量共同窗 1001 毫秒，核无交集及异步采样。需真实持续投入与到场依据。 |
| [F16.02.a](../../../docs/capabilities/mapping.md#f16-02-a) | 缺证（合成已核） | 补充 lines 的持续转向、零投入段和尾端未定均已核。真实投入和产能轨仍缺。 |
| [D3.02](../../../docs/capabilities/mapping.md#d3-02) | 可核 | TestEconomy 缺金不影响木材，TestTransient 换代不关联。实体跨主连续性仍限已观测归属。 |
| [D3.03](../../../docs/capabilities/mapping.md#d3-03) | 可核 | phases 各席独立时界，升级观测前后时刻与原始行对照。 |
| [I5.02](../../../docs/capabilities/mapping.md#i5-02) | 可核 | timeline 逐行核时序与相邻世界时差，clock 同局事件和实体创建锚点。TestClock 拒绝中段漂移、异主、单位错和重复。 |
| [I5.03](../../../docs/capabilities/mapping.md#i5-03) | 可核 | timeline 逐行核时序与相邻世界时差，clock 同局事件和实体创建锚点。TestClock 拒绝中段漂移、异主、单位错和重复。 |
| [D2.01](../../../docs/capabilities/mapping.md#d2-01) | 可核 | 00123 原件和去命令副本均核 819 ms 生灭，核取消令另存且去令后原因未定。TestTransient 检查换代与缺移除。 |
| [D2.02](../../../docs/capabilities/mapping.md#d2-02) | 可核 | 00123 原件和去命令副本均核 819 ms 生灭，核取消令另存且去令后原因未定。TestTransient 检查换代与缺移除。 |
| [D6.01](../../../docs/capabilities/mapping.md#d6-01) | 可核 | sight 全序列核旧坐标、年龄，抽原实体和掩码行。TestSpatialMask 核冲突和失视。 |
| [D6.02](../../../docs/capabilities/mapping.md#d6-02) | 可核 | sight 全序列核旧坐标、年龄，抽原实体和掩码行。TestSpatialMask 核冲突和失视。 |
| [D4.01.b](../../../docs/capabilities/mapping.md#d4-01-b) | 可核 | 00123 原件和去命令副本均核 819 ms 生灭，核取消令另存且去令后原因未定。TestTransient 检查换代与缺移除。 |
| [D4.02.a](../../../docs/capabilities/mapping.md#d4-02-a) | 可核 | 库存与面积曲线逐点核变化双端、误差与省点数。01120 三点分页后合并核全量一致。 |
| [D4.02.b](../../../docs/capabilities/mapping.md#d4-02-b) | 可核 | 库存与面积曲线逐点核变化双端、误差与省点数。01120 三点分页后合并核全量一致。 |
| [D4.03.a](../../../docs/capabilities/mapping.md#d4-03-a) | 可核 | 库存与面积曲线逐点核变化双端、误差与省点数。01120 三点分页后合并核全量一致。 |
| [D4.03.b](../../../docs/capabilities/mapping.md#d4-03-b) | 可核 | 库存与面积曲线逐点核变化双端、误差与省点数。01120 三点分页后合并核全量一致。 |
| [M1.01.a](../../../docs/capabilities/mapping.md#m1-01-a) | 可核 | economy 九字段按席对原行、实际首末差与左端积分。断档单列，首末差仅为观测净变。 |
| [M1.01.b](../../../docs/capabilities/mapping.md#m1-01-b) | 缺证（合成已核） | 补充 ledger 去重交付、累计差、支出与残差，核覆盖内外和零值。缺经独立验证的逐笔真实流水。 |
| [M1.01.c](../../../docs/capabilities/mapping.md#m1-01-c) | 缺证（合成已核） | 补充 ledger 去重交付、累计差、支出与残差，核覆盖内外和零值。缺经独立验证的逐笔真实流水。 |
| [M1.01.d](../../../docs/capabilities/mapping.md#m1-01-d) | 缺证（合成已核） | 补充 work、pause，核 3042 人毫秒、名单与换工。需真实同代作业、行走和停工反馈。 |
| [M1.01.e](../../../docs/capabilities/mapping.md#m1-01-e) | 缺证（合成已核） | 补充 work、pause，核 3042 人毫秒、名单与换工。需真实同代作业、行走和停工反馈。 |
| [M1.01.f](../../../docs/capabilities/mapping.md#m1-01-f) | 缺证（合成已核） | 补充同批次交付及作业交集，按 6045 毫秒覆盖复算，核零分母。缺实局同批配对。 |
| [M1.01.g](../../../docs/capabilities/mapping.md#m1-01-g) | 缺证（合成已核） | 补充同批次交付及作业交集，按 6045 毫秒覆盖复算，核零分母。缺实局同批配对。 |
| [M1.01.h](../../../docs/capabilities/mapping.md#m1-01-h) | 可核 | economy 九字段按席对原行、实际首末差与左端积分。断档单列，首末差仅为观测净变。 |
| [M1.01.i](../../../docs/capabilities/mapping.md#m1-01-i) | 缺证（合成已核） | 补充 ledger 去重交付、累计差、支出与残差，核覆盖内外和零值。缺经独立验证的逐笔真实流水。 |
| [M1.01.j](../../../docs/capabilities/mapping.md#m1-01-j) | 可核 | economy 九字段按席对原行、实际首末差与左端积分。断档单列，首末差仅为观测净变。 |
| [M1.01.k](../../../docs/capabilities/mapping.md#m1-01-k) | 缺证（合成已核） | 补充 work、pause，核 3042 人毫秒、名单与换工。需真实同代作业、行走和停工反馈。 |
| [M1.01.l](../../../docs/capabilities/mapping.md#m1-01-l) | 缺证（合成已核） | 补充 work、pause，核 3042 人毫秒、名单与换工。需真实同代作业、行走和停工反馈。 |
| [M1.01.m](../../../docs/capabilities/mapping.md#m1-01-m) | 缺证（合成已核） | 补充 ledger 去重交付、累计差、支出与残差，核覆盖内外和零值。缺经独立验证的逐笔真实流水。 |
| [M1.01.n](../../../docs/capabilities/mapping.md#m1-01-n) | 缺证（合成已核） | 补充 work、delivery 和 site_lost，核共同有效窗内在采名单、人时与失点时刻。实局无同口径归属。 |
| [M1.02.a](../../../docs/capabilities/mapping.md#m1-02-a) | 缺证（合成已核） | 补充 cap、no_queue 与 population_blocked，分开核触顶、阻塞、上下界。真实 maxPop 语义及队列阻因未定。 |
| [M1.02.b](../../../docs/capabilities/mapping.md#m1-02-b) | 缺证（合成已核） | 补充 cap、no_queue 与 population_blocked，分开核触顶、阻塞、上下界。真实 maxPop 语义及队列阻因未定。 |
| [M1.02.c](../../../docs/capabilities/mapping.md#m1-02-c) | 缺证（合成已核） | 补充 cap、no_queue 与 population_blocked，分开核触顶、阻塞、上下界。真实 maxPop 语义及队列阻因未定。 |
| [M1.02.d](../../../docs/capabilities/mapping.md#m1-02-d) | 缺证（合成已核） | 补充 cap、no_queue 与 population_blocked，分开核触顶、阻塞、上下界。真实 maxPop 语义及队列阻因未定。 |
| [M2.01.a](../../../docs/capabilities/mapping.md#m2-01-a) | 缺证（合成已核） | TestLinkAgeAndConstruction 核下令、接受、开工及终止，拒绝异主异代。实局缺接受回执。 |
| [M2.01.b](../../../docs/capabilities/mapping.md#m2-01-b) | 可核 | production.instances 同代工期按开工、完工原时差复算，未决独列。 |
| [M2.01.c](../../../docs/capabilities/mapping.md#m2-01-c) | 可核 | 施工取消口径限同代取消令后移除。分母只含完工和该类取消，零分母无率。 |
| [M2.02.a](../../../docs/capabilities/mapping.md#m2-02-a) | 缺证（合成已核） | 显式任务 cancel_test 依次入队、重排、取消，禁止将命令当完工。真实任务实例与反馈未齐。 |
| [M2.02.b](../../../docs/capabilities/mapping.md#m2-02-b) | 缺证（合成已核） | 补充任务历史，核下令、接受、启动、完工与生效或首达时差。需同构建实局回执。 |
| [M2.02.c](../../../docs/capabilities/mapping.md#m2-02-c) | 缺证（合成已核） | 补充 running、idle、blocked，互斥重算四段时长及利用率，交叠拒收。需实局可生产和阻因依据。 |
| [M2.02.d](../../../docs/capabilities/mapping.md#m2-02-d) | 缺证（合成已核） | 补充连续任务，分开核 3081–4082 毫秒达标边界及 6084 毫秒首次产出。缺实局阈值与反馈。 |
| [M2.02.e](../../../docs/capabilities/mapping.md#m2-02-e) | 缺证（合成已核） | 补充连续任务，分开核 3081–4082 毫秒达标边界及 6084 毫秒首次产出。缺实局阈值与反馈。 |
| [M2.02.f](../../../docs/capabilities/mapping.md#m2-02-f) | 缺证（合成已核） | 补充 running、idle、blocked，互斥重算四段时长及利用率，交叠拒收。需实局可生产和阻因依据。 |
| [M2.02.g](../../../docs/capabilities/mapping.md#m2-02-g) | 缺证（合成已核） | 补充连续任务，分开核 3081–4082 毫秒达标边界及 6084 毫秒首次产出。缺实局阈值与反馈。 |
| [M3.01](../../../docs/capabilities/mapping.md#m3-01) | 缺证（合成已核） | TestReopenedLinks 核 01120 两席研究与完成原行 844→1152、644→960。科技 101 的时代映射使用测试构建，需独立词典。 |
| [M3.02.a](../../../docs/capabilities/mapping.md#m3-02-a) | 缺证（合成已核） | 补充 lines 的持续转向、零投入段和尾端未定均已核。真实投入和产能轨仍缺。 |
| [M3.02.b](../../../docs/capabilities/mapping.md#m3-02-b) | 缺证（合成已核） | CompareLines 按逐席阶段列两线覆盖。测试产能及到场量共同窗 1001 毫秒，核无交集及异步采样。需真实持续投入与到场依据。 |
| [M3.03.a](../../../docs/capabilities/mapping.md#m3-03-a) | 缺证（合成已核） | CompareLines 按逐席阶段列两线覆盖。测试产能及到场量共同窗 1001 毫秒，核无交集及异步采样。需真实持续投入与到场依据。 |
| [M4.01.a](../../../docs/capabilities/mapping.md#m4-01-a) | 可核 | spatial.contacts 逐行核伤害和死亡反馈。TestSpatialGenerations 核区外观测切段，片段不证明连续投入。 |
| [M4.01.b](../../../docs/capabilities/mapping.md#m4-01-b) | 缺证（合成已核） | TestSupportRoster 与 TestSupportLossCredit 核编组、装载、转属及共同贡献。实局对象行可回查，需运输类型及团队贡献语义。 |
| [M4.02.a](../../../docs/capabilities/mapping.md#m4-02-a) | 缺证（合成已核） | TestSupportRoster 与 TestSupportLossCredit 核编组、装载、转属及共同贡献。实局对象行可回查，需运输类型及团队贡献语义。 |
| [M4.02.b](../../../docs/capabilities/mapping.md#m4-02-b) | 缺证（合成已核） | TestSupportRoster 与 TestSupportLossCredit 核编组、装载、转属及共同贡献。实局对象行可回查，需运输类型及团队贡献语义。 |
| [M5.01.a](../../../docs/capabilities/mapping.md#m5-01-a) | 可核 | sight 全序列核旧坐标、年龄，抽原实体和掩码行。TestSpatialMask 核冲突和失视。 |
| [M5.01.b](../../../docs/capabilities/mapping.md#m5-01-b) | 可核 | sight 全序列核旧坐标、年龄，抽原实体和掩码行。TestSpatialMask 核冲突和失视。 |
| [M5.01.c](../../../docs/capabilities/mapping.md#m5-01-c) | 可核 | coverage 各席两区逐时刻复算当前格及首次可见并集下界，facts 缺轨不报零。 |
| [M5.01.e](../../../docs/capabilities/mapping.md#m5-01-e) | 可核 | coverage 各席两区逐时刻复算当前格及首次可见并集下界，facts 缺轨不报零。 |
| [M5.02](../../../docs/capabilities/mapping.md#m5-02) | 缺证（合成已核） | TestSpatialRules 核绕行、冷却截断和缺边。仍需实局时变阻挡和目标资格。 |
| [M5.03](../../../docs/capabilities/mapping.md#m5-03) | 缺证（合成已核） | TestSpatialRules 核绕行、冷却截断和缺边。仍需实局时变阻挡和目标资格。 |
| [M5.04](../../../docs/capabilities/mapping.md#m5-04) | 缺证（合成已核） | TestSpatialRules 核控制时段及撤去对手受限反馈后降级。需实局对方受限和绕行证据。 |
| [M5.05.a](../../../docs/capabilities/mapping.md#m5-05-a) | 缺证（合成已核） | ResourceHistory 核 01120 第 73 行及对应掩码，TestSupportResource 核记忆与工人约束。需同版本资源类型和余量字典。 |
| [M5.05.b](../../../docs/capabilities/mapping.md#m5-05-b) | 缺证（合成已核） | TestSpatialGather 核停复采、余量归零和瓶颈重叠。需实局替代通路与作业反馈。 |
| [M5.05.c](../../../docs/capabilities/mapping.md#m5-05-c) | 缺证（合成已核） | TestSpatialGather 核停复采、余量归零和瓶颈重叠。需实局替代通路与作业反馈。 |
| [M5.06](../../../docs/capabilities/mapping.md#m5-06) | 缺证（合成已核） | TestSpatialRules 核控制时段及撤去对手受限反馈后降级。需实局对方受限和绕行证据。 |
| [M6.01.a](../../../docs/capabilities/mapping.md#m6-01-a) | 缺证（合成已核） | 补充包标识、信号与响应，核覆盖内包率、峰值、响应与重返。缺实局协议包和接收记录。 |
| [M6.01.b](../../../docs/capabilities/mapping.md#m6-01-b) | 可核 | task_switches 逐条核发令、同主前后实体与独立目标读数。未核完成和收益。 |
| [M6.02.a](../../../docs/capabilities/mapping.md#m6-02-a) | 缺证（合成已核） | 补充包标识、信号与响应，核覆盖内包率、峰值、响应与重返。缺实局协议包和接收记录。 |
| [M6.02.b](../../../docs/capabilities/mapping.md#m6-02-b) | 缺证（合成已核） | 补充包标识、信号与响应，核覆盖内包率、峰值、响应与重返。缺实局协议包和接收记录。 |
| [T1.04.a](../../../docs/capabilities/mapping.md#t1-04-a) | 缺证（合成已核） | 补充任务历史，核下令、接受、启动、完工与生效或首达时差。需同构建实局回执。 |
| [T6.01.a](../../../docs/capabilities/mapping.md#t6-01-a) | 缺证（合成已核） | TestSupportRelay 逐段核请求、收到、出发、到场与共同目标，往返时差异号。缺实局消息、响应关系及共同作用依据。 |
| [V1.01](../../../docs/capabilities/mapping.md#v1-01) | 可核 | TestLinkArchive 按材料、原序、代次冷开定位两席原行，错代及错局拒绝。另核 00123 事件及命令重开一致。 |
| [V6.01.a](../../../docs/capabilities/mapping.md#v6-01-a) | 缺证（合成已核） | TestLinkArchive 核 01120 同刻原行、缺镜头与空选，补充镜头位置为合成。需真实同席镜头轨。 |
| [V6.01.b](../../../docs/capabilities/mapping.md#v6-01-b) | 缺证（合成已核） | TestSpatialSeat 验异步切席丢弃旧投影，缺真实权限与悬停联动验收。 |
| [V6.02](../../../docs/capabilities/mapping.md#v6-02) | 缺证（合成已核） | TestSupportRelay 逐段核请求、收到、出发、到场与共同目标，往返时差异号。缺实局消息、响应关系及共同作用依据。 |
