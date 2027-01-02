# 11D1　生产和演化作者自查 · 第七版

[Spec Kit 009 r1 Phase 6 T073、T074](../tasks.md) · SpecFlow AOE09-13 r1 Step 4 · 第三轮框架返工 SF-R3-R4。作者及统合 /root/dmake。候选为 11C 末包 497 件（本地存档）之后的 11D 第七版。本人修[主交接](../snapshot/specs/009-history-design-review/11-knowledge/11D1.md)和[总演算](../snapshot/specs/009-history-design-review/11-knowledge/11D1.py)，intake、discovery 原作者分别修收件和发现。本人复核四片及其余交接。此处仅报作者自查，交 11D 负责人内审，不签 T077 或后续整合。

## 1　原始依据和修订界线

按[交接 §6.2](../snapshot/specs/003-design-pyramids/history-review-handoff.md)和[规格](../spec.md)、[计划](../plan.md)、[共同要求](../contracts/README.md)核 FR-001、005、007、008、010 及 SC-001～003。依据 [003 冻结 US20、24](../snapshot/outputs/design-pilot/kpx-01/source/specs/003-design-pyramids/spec.md)、[试点 US26](../snapshot/outputs/design-pilot/kpx-01/work/specs/003-design-pyramids/spec.md)、[阶段调整](../snapshot/outputs/design-pilot/kpx-01/第十一阶段执行方案调整.md)、[原义务](../snapshot/outputs/design-pilot/kpx-01/work/phase-11.md)及[本轮范围](../snapshot/specs/009-history-design-review/11-knowledge/scope.md)反查。旧 FR-006、007、010、074、085、086 由 FR-091 接入，原 T078、089、090 和试点 T104～105 不替代 009 状态。前段 SC-029、034、036 的层与目录结果沿用；本段重验 SC-037 及前段变化对使用的影响。

从[原生产义务](../snapshot/outputs/design-pilot/kpx-01/11/0002/out/evolution.md)、[原交接](../snapshot/outputs/design-pilot/kpx-01/11/0002/out/handoff.md)、[证据与案例](../snapshot/outputs/design-pilot/kpx-01/11/0002/out/evidence.md)、[治理原数](../snapshot/outputs/design-pilot/kpx-01/11/0002/out/governance.txt)、[历次退修](../snapshot/outputs/design-pilot/kpx-01/11/0002/D-history.md)反查[本轮试读](../snapshot/specs/009-history-design-review/11-knowledge/trial-result.md)、[11A 语义](../snapshot/specs/009-history-design-review/11-knowledge/11A-shared.md)、[11B 问题](../snapshot/specs/009-history-design-review/11-knowledge/11B-shared.md)、[11C 执行](../snapshot/specs/009-history-design-review/11-knowledge/11C-shared.md)与生产 §1～6。日常取有权快照、提示缺证与停止传播，周期另作反证、复测、审议和换版。原样例只读，未调用旧程序。参见第五版自查原件及历轮修复（本地存档），原版结论由[第二轮框架退回](all/acbc02e492c73f1d/returned.md)覆盖。

## 1.1　第六版退回与本次修复

退回依据（本地存档）及11 岗汇总（本地存档）中，治理（本地存档）、换防（本地存档）、检索（本地存档）三岗报告同一问题。对照第六版自查（本地存档）发现我只核了地名及观察和送达的时间差，漏验时限任务能取哪些字段。总稿原第 32 行夹入消息内容，第 34 行未说明仅揭晓不能查侦察原始时刻。发现片在事前段列出观察时间，收件片在事前说明举了这个时刻。原封包（本地存档）中这四段逐个替换回修订版对应位置，均由 `verify_prefix_pages` 拒收。

- **按用途分开读写。** 依[09C](../snapshot/specs/009-history-design-review/09-ai-review/09C.md)第 73～79 行、[11A1](../snapshot/specs/009-history-design-review/11-knowledge/11A1.md)第 165～170 行、[11C2](../snapshot/specs/009-history-design-review/11-knowledge/11C2.md)第 47 行，从[原请求](../snapshot/specs/009-history-design-review/11-knowledge/11A1.json)反查输入。总稿第 32 行、收件第 58 行、发现第 7 行仅交讲解时限。收报只给已验的送达。本题不披露敌方身份、人数、方向、观察时刻或相减结果。09C 的 observed-prefix 九栏内，C1.msg 的内容可在另问且有权时查。10A 的研究前缀只有九个规定字段，另行发证。11C2 原观察用语只属本题独立核时。未把原件、第 71 行、授课底稿或合并输出发给玩家、模型或评分口。
- **把审计和揭晓拆开。** 按[共同交接](../snapshot/specs/009-history-design-review/11-knowledge/11D-shared.md)的独立审计用途及 audit-seen 核 E06.seen，另按本次 observed-prefix 核 E06.d。须同局、同版、同席、同一任务、同一 risk 信号、游戏时钟一致且先后已证，才可审计时差。时限答题不读取 E06.seen。撤观察保留有证收报与余量，撤送达保留有证最晚界。消息内容不得由证据定位带出，锁答和揭晓不代替读权。行动、抵达和全局时刻分别走 observed-action、observed-result 和 observed-global。被污染尝试不能再作陌生题。封存旧答和下游缓存，取合法新权独立复核后才可重发。
- **独立复算。** `--prefix` 用同版 09C 和 11A1 依四项依据白名单取数。13 个字段逐个缺失，初始余量各停。无权、缺权、伪布尔三项均拒且没有读。审计用途与五种读权 64 组合逐一核读取顺序和答复。两证各删 11 个绑定与来源字段，22 组不出差。本人另取观察时刻 1509999、1510000、1510001、1511999、1512000 和缺测，交叉核时允许、观察读权、送达读权、送达证缺失和另一信号，共 192 组，均符合预期。本演示对同刻无额外先序凭证，保留合法单证，不给间隔。三个时限答句逐个注入八种越界内容，再删换九个授权和核对条件，共 33 次拒绝。另核 10A 批准、撤证、重新授权三个独立请求。复跑原退回探针（本地存档）的 `--live`，16＋8＋16 个权集都未泄露观察或时龄，两处原表均无越界。

## 2　从原报告回到实到地点

**暴露的错误。** 原稿只核了到场时刻与计划时刻的差，没核对象究竟在哪里。读第五版原包（本地存档）及退回开发包（本地存档）里的 11D1.md，第 5 行原文相同，误把渡口写成整队目的地。只把这一行放回本次候选，保留下文正确回答，运行 `verify_location` 按“总稿首句”拒收。恢复原件后重验通过。

1. [原卡](../snapshot/docs/architecture/ai-review/evidence.md#e01)第 12 行，西坡 W、渡口 F、南外路 S、东门 G 分开。按[分句材料](../snapshot/specs/009-history-design-review/09-ai-review/09F-input.json)的 atoms 和 case_sources 从配置回查。E06 第 68～71 行，24:48 计划要求整队最晚 26:00 到东门。在本次全字段复核权下另核原观察审计、送达及消息内容。25:10 本方侦察见三名敌骑朝渡口移动，25:12 玩家一收到消息。按[出站身份](../snapshot/specs/009-history-design-review/09-ai-review/bridge.json)核教学 FG-01、G1、F1/T1/V1/R1、A 的 a9～a12、任务 FG-01/A/1、选路题 FG-01/A/1/S、游戏毫秒。截止含等，1560000−42000−1512000＝6000，最晚启动 1518000。不能把当时收到的风险报成已封路。
2. 锁答后分别核合法后轨。E07 第 82 行，玩家二控制渡口 25:34，玩家一收确认 25:36。E08 第 89 行，同一任务根下 25:40 依次下令、受理、实启，启动时选 S，四骑 26:22 实到东门内侧。另查 [09C 的 C3 凭证](../snapshot/specs/009-history-design-review/09-ai-review/09C-vectors.json)目标 G/inside 和[分句](../snapshot/specs/009-history-design-review/09-ai-review/09F-claims.csv)第 174～178 行。F411.1 只需 E08.arrive，F413.1 另用 E06.a，1582000−1560000＝22000。F412.2 另用第 103 行 E09.breach，1582000−1570000＝12000。起止差 42000 与预计行程相同，另核同根和无中断才可报连续行军。无法推出全程路线、实际经过渡口、本人动机或必守战果。
3. 修总稿开篇和 §2.1、[收件 §3](../snapshot/specs/009-history-design-review/11-knowledge/11D1-intake.md)、[发现开篇](../snapshot/specs/009-history-design-review/11-knowledge/11D1-discovery.md)。发现片手工定位初写第 11 行，行号核对后已改第 12 行。若改问整队何时到 F，缺同队在 F 的证据，只报缺证。若只改 74 拟启为 1522000，原机会尚在，拟启余 −4000，另设截止后仍通且耗时不变才预计 1564000 到达。若改首次可动至该点则无按期外路机会。改释放从 1518000 至 1518001，缺收报仍能由独立超时判否。均不得倒填事前。
4. [总演算](../snapshot/specs/009-history-design-review/11-knowledge/11D1.py)的 `--location` 不加载其他程序。先核四份原料摘要，再对原行、观察域、任务、队伍、时刻、地名和十个分句逐项取证，最后复核五页中本题已审段落。总稿 12 段，收件 11 段，发现 12 段，其余两片无相应陈述。内置 41 项全部拒绝，含三处实到句各五种地点错换或删除、时间和视角等八种改动、五页各加一句冲突、分句六变、原卡单错或三处同错、出站五变。文本复核限定已审句式，不能识别任意改写，合法改文也须重新核证。
5. 本人另以 `location_input()` 生成内存副本，逐次改一处交 `verify_location(**材料)`。错换 E08.arrive、E06.a、E07.receipt、E09.breach 四项原行，收报、释放、侦察、计划截止、耗时、封路、确认、令、受理、启、到、破口各移 ±1 毫秒共 24 项，十句各改 subject、support、unit、phase、sentence、segment 共 60 项，均拒收。再按抵达、计划、破口、实启、同根查询、无中断六证分别缺或在，对四个后轨口各查 64 组合。地点和到场随抵达单证，两差独撤，行军需两端、同根与连续性。256 项全合，另 256 项关授权仅回拒绝，恢复重建原值。

## 3　四个生产分片全部重验

本人逐一运行本次四个入口，在总演算再实读并对照。下列计数可能覆盖同一组合，各行不相加。四片自查逐件核过所列两项摘要。成熟和治理沿用第五版归档（本地存档）中的原文、原程序，两份签名记录仍为原作者的历史自查。本节另列本次复验，不代原作者补签。

- **收件与冲突。** 依[收件自查](self-11D1-intake.md)核同号换体、跳序、否决重送、可信停用与分用途许可。G1 三次序组 600、2400、7200，另 5040 顺序、35280 状态和 768 用途检查，准 30。G2 拒 13、准 3。核两流对照，A 先收 7 立即停，补齐仍停，B 可读。C3 另验错地点、错席、用途、版本、撤凭和整版停用。只丢事前耗时不得用两端差补，独立实到和两差可经重审保留。整版停用不再读该版任何分量。
- **发现与独立验证。** 对照[发现自查](self-11D1-discovery.md)的术语、普通窗、留出与 G4。重复见证不增根，见证换源即便同值也要重审。双窗独立补全 2304 组。972 个时序中封存 51，满足实际验证并可比较 17。四种真值各 540 个时序，准 56、56、56、23。1296 次共同终点对照，256 次交集为空。复核前缀 6 题和 4 个后轨口，先核权再用证，独立实到和条件推演分开。分片作者另验 128 组撤证、40 组研究权、18 项越界插入及 26 项删句。
- **成熟度、用途与教学。** [成熟片](../snapshot/specs/009-history-design-review/11-knowledge/11D1-maturity.md)和[自查](self-11D1-maturity.md)依据独立原根、用途签批及双线练习分派，不取 FG-01 地点、消息或原始时刻。讲解读口按字段收缩不会新增留出、消除曝光或给课程授权，所以未改。重验 G5 全 21 题，域外 c 不改变原审议，纳入反例后待解，漏检 r3 修正后同为待解。另将三根各设正、反、缺测、未查、争议，交叉两种闭域、开放域、空域和过期与否。1000 组按独立真值判词核得假设 352、待解 348、不适用 250、重复观察 44、已迁移 6。独立组 120 种排列均可用，添加共享关系后均拒。六用途交叉借批、临界时刻、代次、目标、否决和资格 2304 组仅准 12。复跑评分两题规 1/5/3、1/7/19，空缺 240、冲突 24、重排 288、申诉和资格各 32。另核 480 批重送、16 批身份或展示疑义、96 批同根接触、8 批权利交集和恢复。与[双线练习](../snapshot/specs/009-history-design-review/11-knowledge/11D2-training.py)逐位交叉，初测与延迟原题各 2/2，申诉待核、已见、确败和错绑均按人和位置保留。
- **覆盖、抽检、成本与恢复。** [治理片](../snapshot/specs/009-history-design-review/11-knowledge/11D1-audit.md)和[自查](self-11D1-audit.md)不读 FG-01 到场、风险原话或侦察时间，六秒补侦仅验查证送达。目录未改，不能因时限数值相同改掉治理分母。重验 G3 全三版成员 abe、abce、bce，3/7、4/7、3/7，最弱依次协同、协同与知识、操作。512 个答项集合及 4608 次换票对照，检出双方共漏 P06.1、P06.5。六窗抽检扩算 4、8、5、1，召回 1/3、误确比例 5/9，缺册或错位拒。增量四步全等，六项失配读请求均拒绝，新票且代次相合才可读。另验预算 279～281、时限 4099～4101、回执和重发许可 36 组，零发 20、一发 12、双发 4。按作者的 1372 个补侦边界联验治理、发现和 11C3，排除 742、待核 447、不查 180、候选 3，逐项否决和缺口均合。总演算另跑 960 组，依次 480、358、120、2。

## 4　供需反查与退回重放

- [09 身份与撤回](../snapshot/specs/009-history-design-review/09-ai-review/bridge.md)只限教学映射。按[10 实际读口](../snapshot/specs/009-history-design-review/10-cross-match/research.json)取 Ferry-1，采用、出现、按期分别 4/6、3/5、3/6，可判差 1/6。改用 omit5 后 4/5、3/4、2/5，差 +2/3，不能与按期 3/5、差 −1/3 的另题混用。四个及时实启窗依[11A](../snapshot/specs/009-history-design-review/11-knowledge/11A2.py)及[12 交接](../snapshot/specs/009-history-design-review/12-wiki-data/12D.md)对照。重复观察不增根，c 实到迟仍反驳全达。撤 c 终点后首末两句待定。G1 的 42000 与 G2 的 50000 不换用。另验 D/1 至 D/4 同值换源、停用、重批。旧决定不得恢复，拒绝、已退役及冲突均不带数据。
- 主方试算（本地存档）和独立试读（本地存档）移到同版[七例与外题](../snapshot/specs/009-history-design-review/11-knowledge/11D2.md)。补侦、双线、回收、续压、团队、风格和新战术各回读本轮程序，九格漏读故障全检出。重跑首轮六项（本地存档）和主方探针（本地存档）的 `--live`，前者 1895 项差异 0。第二轮（本地存档）六组、接力（本地存档） 200 组及时界（本地存档） 112＋50 组、删时点（本地存档） 16 输入 324 配置均在 `--live` 复核通过。
- check-d（本地存档）、check-d2（本地存档）、check-d3（本地存档）、check-d5（本地存档）全跑。含 2592 组评分、233 条删边、10240 组验证次序中 513 项可评分、64 组删时点及 192 次合法补点、1200 组双端同题及冲突。另调 [11D-check](../snapshot/specs/009-history-design-review/11-knowledge/11D-check.py) d5268fa05422 的 `arrival_review()`，2048 组分题读迹、71 组错证与缺证、25 组时序、36 组原句交叉及四个时限答句的 96 项拒绝均合。整份共享程序由负责人另验。

## 5　复验入口与边界

在 /private/tmp 中用 Python 3.12.16 `-IBS` 加绝对路径，取标准输出原字节含末换行。总演算与无参 run() 回读相同，带 `--location` 和 `--prefix` 分别与 revision.location 和 revision.prefix 相同。收件取末行，治理取唯一展示标题下的对象，其余整份解析，四片与 parts 逐项相同。

|独立入口|字节|标准输出 SHA-256|
|---|---:|---|
|11D1.py|20791|5722313ba1ddfb6ed0fdf89e22effcf1cfb68f04f7e40cb5efa2688902848e4c|
|11D1.py --prefix|129|4c699c15dedad65156736d6d15d111322ff788a9feead2f3a2b4e704238c4bce|
|11D1.py --location|1219|896eac44d241821697c366fbddf420f1f4d1c870caadc917b9b514f6f7273ee4|
|11D1-intake.py|1072|185b76af186d7170b6fb215c2ae967d61deaac831f6ad39ef3313afdf6387e0d|
|11D1-discovery.py|7697|3bc7e33a2c815c18c365f6843aff4b3677f270b654734c5c9dc6e52c278e4637|
|11D1-maturity.py|2528|edfdd5c4828b209054fd77b2c48854ad1891aae7823d99cb4eb61af15b30b280|
|11D1-audit.py|3313|bd54f71155e11183067a792f2d19e31bda1d2c2afb6a3558ddd039093f959a1c|

本人逐件核[09](original/09.json)、[10](original/10.json)、[12](original/12.json)、11C（本地存档）的 118、204、120、497 项 SHA-256，均与实件一致。本组五篇正文 199 处链接均能按原包相对路径找到目标，其中 12 个锚点。四份分片自查 97 处链接可读。对照第六版（本地存档），本组总稿、收件片、发现片的正文和程序共六件改动。两片随附自查另已更新。一次回答经证实不能直接取得教学、推荐或导出权，编辑、课程和服务方须按 65、66 原件及实读重查所有受影响用途。

**未验与待交接。** 本轮仅 11D1 离线教学设计。最薄弱的是原轨身份、可见性、缺项覆盖和撤权水位在真实服务中的可靠性。未接入实战、模型、鉴权、并发、持久化或外部清退，不能据此证明实际教学效果。旧 19 种子缺原件，未计样本。本片无独立页面，界面验收不适用。T078 整合入口暂移出，后续须接回护送双向缺证、例七标记和时间域检查，不能以本段固定题替代整合。独立接手和全审仍由负责人组织。

## 同版交件与分片自查 SHA-256

以下 14 行均相对功能目录，UTF-8，每行末尾换行。表内文字 SHA-256 为 `795567b6c57097603dcdc71b8831fcc496890c7b30abbda151cf4b0cf34e376e`。

```text
2f472e1d7e549f2f7a400cbdcd007971e9dbbf3543359237513b7beea2c11b27  11-knowledge/11D1-audit.md
0114a732c239e557b1ce56bced0cf11666c0d998f1a825251c476612a5e082d1  11-knowledge/11D1-audit.py
1b7e7cf47e9cdf0eb36f9445a4bbb9778838977a17119d83766c634fd2d0bd17  11-knowledge/11D1-discovery.md
a99782c3b0a88d83353c824c721dd315696daf80559558d5eaf8afeeb62b9d21  11-knowledge/11D1-discovery.py
1a42fbed47361a6c9c4690a919d68f2da8ebe194796bad745d51a465b5a28260  11-knowledge/11D1-intake.md
430e7e850cf13e5f17b2485e64e12c02419d0319db799f190e7112bc8fe245a7  11-knowledge/11D1-intake.py
713a7b97cf1908eefeb9aff3c53cdced605b6c20e4b74deaf27fa616d1aeb3d5  11-knowledge/11D1-maturity.md
a4d2e8dcbd1a284324514ed97af85c6c8e6e74759e35a16a688644387880b9d8  11-knowledge/11D1-maturity.py
f0a8190527287d1f1e16f9de5a72941850d3e28d0efe03dff83a7fc960c135ce  11-knowledge/11D1.md
dd1578e54fcf5ce20c4d0fcfdbb5c25c31dfb6346b42ffa9eb4326f1b1ac6962  11-knowledge/11D1.py
d2ceac12e8397bb3754a5a9a77baa3685fc57aaec843c5f3c49696e1abdc32a8  reviews/self-11D1-audit.md
89a8c450ab0555e98b82c36ff5c6eb587e631a78bd25f463b5a57f3155d376aa  reviews/self-11D1-discovery.md
03dce2bba3e1ca82af31215a3798a8e954af72aa0c3949118601189d3244f4f9  reviews/self-11D1-intake.md
f81bb017e31e8d87b2e2b8c1454962b859961a0a1eb8a01163fb1273ba1d811a  reviews/self-11D1-maturity.md
```
