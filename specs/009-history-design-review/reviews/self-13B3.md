# 知识图谱作者自查与修复

009 r1 · AOE09-13 Step 5 · T092 制作，T093 自查。2026-12-30，作者 /root/learn13b，第三轮候选，全量重验。方法及课堂分别由 /root/learn13b/method、/root/learn13b/class 编写和自查，按[交接 §6.2](../snapshot/specs/003-design-pyramids/history-review-handoff.md)合并核验。二级按 GPT-6.3 Astra、Xhigh 申请，实际模型、费用和 Token 无独立回执。仅作作者自查，不代签内审、独立评审、接手、框架或负责人验收。

## 同版清单

|候选八件及两项分片记录|SHA-256|
|---|---|
|[13B3-check.py](../snapshot/specs/009-history-design-review/13-product/13B3-check.py)|a5e32d2bd428ffd422cad76720a150588c37ee54ee93ea6fb88cac48ad762dc8|
|[13B3-class.md](../snapshot/specs/009-history-design-review/13-product/13B3-class.md)|a2d00db9888c448df9bf4db89f7a8657796d6c5dd154b5180d7ad4b21b039e0e|
|[13B3-class.py](../snapshot/specs/009-history-design-review/13-product/13B3-class.py)|a81a21e50686983efefef7ca0a58859137a0efc9e1765a10eab921eb1085a834|
|[13B3-index.csv](../snapshot/specs/009-history-design-review/13-product/13B3-index.csv)|17212e83f14881a4fedfadf92e1ea1fbae1196c452eb71f2d3e51e21431915d0|
|[13B3-method.md](../snapshot/specs/009-history-design-review/13-product/13B3-method.md)|30cd1409efe28c3c03a5a15a5bbe7f7b067e427d30400b5df7fe684073eca0d9|
|[13B3-method.py](../snapshot/specs/009-history-design-review/13-product/13B3-method.py)|8ea011444827d8d86516775dc37362ebafac5feeb94e66e9ac5dcab8e5eac2f0|
|[13B3-tree.csv](../snapshot/specs/009-history-design-review/13-product/13B3-tree.csv)|4bb34e80cecb41d769cd82127752ebb2400bf8d87432056bf14d2e67ff2488a7|
|[13B3.md](../snapshot/specs/009-history-design-review/13-product/13B3.md)|d23b51c9fcee5a0e478f67e40970f2fa57e4b74f9186a4c5687fa095ee563c3c|
|self-13B3-class.md（本地存档）|cca652662ec34a575c464a736955197344f6d17d41adae7793cbcf52b3498e3c|
|self-13B3-method.md（本地存档）|b48ea13fe00231b0e017cfee29bb0c45ee243fa9f93075802a581e106695213a|

## 第三轮逐题重验与修复

先按本轮先验（本地存档）、试读（本地存档）、复核范围（本地存档）、[共同约定](../contracts/README.md)与[第 11 阶段第六轮原件](11-global.md)重建问题。上游 13A 第三版于本轮首尾在 009 目录用 `python3 -IBS proof/pack.py 13 05e499d3ccfc55c087927fc6a9d9994b9c27d9924fb146ee77138b844cb660bf` 查 713 件。该摘要仅标 A 基版。B3 候选见上表。两名原作者分别重验各自分片，我复跑全组并另算下列反例。

**R4 的地点与读取范围。** 对照[框架退回](all/acbc02e492c73f1d/returned.md)、09C 的 C1、C2、C3 与 09F 的 F411～414。原 B3 只写“东门 G”，且“再获 E09”会把两项独立比较误读为串行。改[正文四](../snapshot/specs/009-history-design-review/13-product/13B3.md#arrival)与索引。实际核 11 的 actual 无地点，取 C3 到 E08/arrival 才确认同代四骑 1582000 到东门内侧。64 组授权 × 手选 F、W、G，12 种错件逐一隔离后恢复。撤计划比较仅留 12000，反向仅留 22000，撤到场两差停，独立实启可留。实际两端隔 42000 不给路径。只改句中地点为渡口或破口差为 22000，均被检出。

[11D-check](../snapshot/specs/009-history-design-review/11-knowledge/11D-check.py) 的 arrival_review 复跑撤证 4096 子集、三端时刻 27 组、观察送达 2048 路、改址 55 次。B3 另用 32 路对照读迹。观察不授与授予两种情况下，讲解始终只取有效送达这一轨，初余 6000 不变，独立授权的审计另得 2000。撤唯一送达，两项均停。兼有揭晓、审计和正文权，时限也不读原观察。

**R5、R6 本人记录。** [首轮跳层](all/665a2f2f1c231f94/returned.md)和次轮未展开分别验。按旧观察日志（本地存档）运行 13A2-return.py 核改前五类 30 趟，焦点全对而 20 趟未展开。新设计五类 30 个向量及 450 个单项反例符合预期，另跑 13A-state.py 的 320 组。补[续读路径](../snapshot/specs/009-history-design-review/13-product/13B3.md#resume)，K01、K04 在两宽三种初态各核同名两条。12 次均先回 S02、展开本人、还焦可见、私注空、关层才回 W01 的 G2 斥候。模拟改另一行、截边、错底页、拼接不同次等共 108 次均拒。仅为合成状态，缺本轮实走。课堂片另核提交、锁答、授权揭晓和换轮终止。旧演算会放行空名册和数字 1 代布尔，原作者修复。我另交空册、主持为 1、未知或假均未揭，真且齐件才揭。甲、乙、甲旧号在已终轮均不得续交，失权只报不可用。

**K03 错挂与原批恢复。** 第二版允许 pay49 请求和回执一起挂到 pay50 导航，反向也会误收。修后校整笔登记，8 种导航替换全部拒收。我将两支金额、报送导航、请求、回执、当前导航各取两个值，交叉许可真、假、未知共 96 组，仅同支同导航且有权的两组通过。另按旧 C 退件一（本地存档）与退件二（本地存档）补主动返回和后退、已知否决和原批保留。实算补足 63001→73001，晚 1 毫秒。G1 晚收至 1522000、释放缺证，最迟 1518000、精确初余未知、仍必迟。另冻 FG-03 改近路，三率 0/1、0/1、1/1。K01 五路及 G2 返回仍取原批，主动返回付款条件与后退各自复验，操作证据在 C 另取。

## 首轮两项退回如何复验

从 第一轮独立意见（本地存档） 回到同目录 package.zip，原摘要 1262938a362edd6c95f502edf5a8420ea5930415539a3dd72d12d8a70e9e6aad。只读比对原文，未运行原稿。首轮演算遗漏资格不明与回执层级，原结果不能覆盖这两处。以下为本轮实得。

**K02。** 原文允许目标已真代替资格完整。仅 b、d 时遮 d 路线，两窗都按期仍不能确定是否及时走外路。修订[双向判读](../snapshot/specs/009-history-design-review/13-product/13B3.md#implication)及两份索引，分别查两向资格，未知先停。演算按[现行入口](../snapshot/specs/009-history-design-review/11-knowledge/current.py)调用 search 重做退件原行。己用成且早 2000、辛资格未知却早 1，充分方向只读辛的 cond、used，必要方向先读 delay 再读 cond、used，均未证。另核资格确否且目标缺失的 Q2，仅充分在冻结域成立。Q4 即使缺两项仍由 c、f 各自驳回，Q5 只撤 c 首达后仅必要被驳回。Q6 恢复两根不推广到七窗。

独立真值表先按 P、Y 各三态定义逐根角色，再判方向。0～3 根、开放及封闭、两方向，共 4×(1＋9＋81＋729)＝3280 次，逐项比 [11 原生算法](../snapshot/specs/009-history-design-review/11-knowledge/implication.py) 的结论、完备性、角色与读取次序。另验异体、同根残片、失权及未扫。六组页面判词一致。故意把 Q1 充分改成立、Q4 双驳改未证、Q2 充分改未证，均被检出。护送原生脚本另报 checks=36。不将护送的严格终点时差用于渡口含等判定。

**K03。** 从首版归档只读解析 §6 的 JSON。按旧说明加顶层 context 实得五键，anchor 缺 context。原作者在[方法分册](../snapshot/specs/009-history-design-review/13-product/13B3-method.md) §6 交 49、50 食的导航、业务请求、完整四键回执各一套。我从正文直接重读六段 JSON，按 [11 的统一取法](../snapshot/specs/009-history-design-review/11-knowledge/exchange.py) 核 anchor.context 的 14 键与原请求，均得 X 席、60000 ms、许可第 6 代。两组差额各 −1、0 食，快照前缀 08473b23 与 348cd3a2，完整摘要见分片记录（本地存档）。原生结构、错席、错代、错时刻、错类型、错快照等 34/34 组被拒，三次迟回被丢弃，两个交付前失权均停。另重做 340＋2048 份回收账，与 11 当前入口的 joint、gate 相符。

**全组回归。** 新稿三脚本及 13B-joins.py 全量复跑，AC052 已核 late 延后释放、保持原收报，AC060～061 另验 24 次扰动。按课堂分片自查（本地存档）复核第三轮两件，另查六项与 512 组许可及地点变体。下列项目均为本版重验。

## 双向反查

- 从[规格](../spec.md) FR-001、006～008，[计划](../plan.md)、[任务](../tasks.md)、[冻结范围](../snapshot/specs/009-history-design-review/13-product/scope.md)、[试读](../snapshot/specs/009-history-design-review/13-product/trial-result.md)和[交接](../snapshot/specs/009-history-design-review/13-product/13B-joins.md)查[索引](../snapshot/specs/009-history-design-review/13-product/13B3-index.csv)。003 US22、试点副本 US28 和 009 US5 分开。13H031、032、033、034、040、068 原义均保留，13H049 按完整边及有效域区分同端多角色。无删除。旧知识稿仅静态核对。另查 13H055 旧课放弃、059 双时点留证及 062 G2 归原证，未复用旧操作结论。
- 反向从 K01 层与端口、K02 时限及研究成员、K03 步骤、K04 原答、K05 名册逐项追至 [11 当前入口](../snapshot/specs/009-history-design-review/11-knowledge/current.md)、[勘误](../snapshot/specs/009-history-design-review/11-knowledge/walk.md)、[受理与禁线](../snapshot/specs/009-history-design-review/11-knowledge/exchange.md)，核 09 原局、10 投影、12 规则及各自许可。索引按题号比对 B3 35/35 个设计预期及另涉 K 页的 24 题，操作 25、契约 10 只计 B3。关联题不替代整点验收。
- [树表](../snapshot/specs/009-history-design-review/13-product/13B3-tree.csv)对 T092 逐一比号及主对象，43 功能、54 技术共 97/97，80 个 P3，36 种主对象。逐行按主对象反查实体表相应主功能或主技术，专项号反查 P3 及总表行。对端号、原判据及 165 条触及关系逐行核回，含 73 条外部功能交接。S4.02 留独立工程出口。实际完成程度待 T097、T100 另核，未按索引数评可操作率。

## 预期、实得与反例

在项目根以 python3 -IBS 分别运行上表三个 Python 文件，均退出 0。原件同一版本逐条比对，以下实际输出与手算一致。

|来源、动作与预期|实得与复验|
|---|---|
|K01 查 K、P、X，经 P07.3、P03.2 回 R，查口和同端多边|逐地址及口核 P 19/99、X 24/83，252 个声明，P08.0 可独问。实取三口四证，一窗一条 K3。只藏菜单编目不变，撤正式放置停图，独立原值仍可读。自环和三点环均拦。G3 三版分别 3/7、4/7、3/7，最弱组改变|
|K02 按主稿原生 JSON 交 N23，逐字段含 anchor 对 11，另试收报、拟启、禁线与时钟|84×1000÷2＝42000，1560000−42000−1512000＝6000。改拟启 1522000 得 −4000，原余不变。改首次收报到同点才改初余。正下界 1 在同刻截止必迟，放宽 1 毫秒待核。上界 4000 余 2000，余额 −1 仍否决并列退路缺口。D12 的 103 秒补令撤未执行|
|重放、撤回与回位|61 ms 首次拒绝，已受理合法异体冲突。同号同体受理总数仍 1。旧权限与错版并存只给不可用。撤收报未触发缺证题，显式重提后仅有最晚，撤共同前缀禁读。撤 G1 外路，E08 独立保留。新许可修订 5 代次 4，同值换摘要，旧链未复活|
|K02 从 10 的 baseline、late、gap、omit5、withdraw 五批验 content，逐行回七窗|采用 4/6，出现 3/5，按期 3/6。c 及时迟到，f 未及时走外路却准时。两项均已判之差 1/6，四种补全最小 −1/10。只遮 c 时刻为 3/5、3/5、3/6。d 撤路径与证近路得 3/5 与 3/6。准备加 U−42000 与 U−41999 两率相等但资格为否、未知，U＋1 拒收|
|复跑方法分片和原生投资对照|50→49 食且 64 秒补足，首差 1 秒、最早 74 秒生效。独立照分片自查所附枚举再比 340/340 份账的 joint、gate。EC1 采用 1/2、按期 2/3，ER2 假设均无分母。W2 边际 −5|
|复跑课堂分片并反查 12 及 11 题面|两线交 11000 ms，A 迟 2000，B 早 3000，撤 A 未知。互换先交者，早揭被挡，放弃后旧轮回执一份。lesson-6 中乙跨房原答 pb，原答总数 2，签认 2→3，锁房 1→2。申诉 1/1 且覆盖 1/2，第三票后两支 2/2 或 1/2|

**失败、纠正和复验。** 方法初稿混用未投资与缺证，已改 False 关支路、None 缺证，见分片记录。课堂初查漏检 6 处行号锚点，改为链接正文加可核行号。索引未齐时当时本稿两处文件链接尚缺，整合后用 `python3 -IBS specs/009-history-design-review/proof/links.py 13` 全查缺失 0。初次研究脚本复用原答 no 判否，无法独立发现误标。已改用 a、f 固定题的另核扫描凭据和原时点，并逐格比较七行正文。本轮首次变异以 [6000,6000] 定位遇两处，未执行完。改按 interval 字段唯一命中，再在内存分别改主稿 grantEpoch 3→4、初始 [6000,6000]→[−4000,−4000]、c 实启 1758000→1758001、g 缺扫描改为未采用，四次均按预期失败。恢复原文再跑通过。

**查漏结论。** T092 设计及 T093 作者核查完成，交专题内审。教案阈值、对照关系、补侦示例和计费预算均为合成测试假设，未实发模型。SC-002 页面实走在本件 0/25，留给 13C 宽窄及键盘，重点查撤权后后退、同源题跨页隔离、课堂放弃及新轮重开。13D 须分开真实服务、操作和仅设计。最薄弱的是多端曝光覆盖、并发时撤权与正在发送的投屏。无实局供给、真实鉴权、并发、读屏真机、教学迁移、性能或有效性实测。授权、样本、教学和应用服务各自补证并重验前不认定相应能力。未写产品、HTML、历史原件、任务勾选，未实施、外发或提交。SC-003 及后续独立复核和验收待主会话。
