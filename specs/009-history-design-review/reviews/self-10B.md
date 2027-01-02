# 10B 多维对照 · 作者自查与修复

**009 r1 · AOE09-13 · US2 · T024、T025**　作者 /root/discovery10/comparison10b。仅核本专题的设计及合成演算，交专题负责人内审。未参与或代签独立评审，未更改任务状态。

## 依据、版本与取舍

[交接 §4～10](../snapshot/specs/003-design-pyramids/history-review-handoff.md)、[规格](../spec.md) FR-001、003、007、008、010，SC-001～003，[方案](../plan.md)、[任务](../tasks.md)、[本段范围](../snapshot/specs/009-history-design-review/10-cross-match/scope.md)、[共用合同](../snapshot/specs/009-history-design-review/10-cross-match/contract.md)。原 US19 FR-069～071、SC-028、T073～075 和试点 US25 FR-087、SC-035、T094～096 中适用部分，见[原规格](../snapshot/outputs/design-pilot/kpx-01/work/specs/003-design-pyramids/spec.md)、[原任务](../snapshot/outputs/design-pilot/kpx-01/work/specs/003-design-pyramids/tasks.md)、[复核方案](../snapshot/outputs/design-pilot/kpx-01/work/phase-10.md)。资料源按同一相对路径取用，原工作副本任务框不作为本次状态。

|本候选文件|本轮实测 SHA-256|
|---|---|
|[10B.md](../snapshot/specs/009-history-design-review/10-cross-match/10B.md)|e18212345d35f89ced8e83f596e2ab0ad31706e675eace8b53c4a0a3d5703272|
|[10B.py](../snapshot/specs/009-history-design-review/10-cross-match/10B.py)|4839ffc25ad2686a08c2d23ad36eb3fb2d6db914097691bca99d95030cb87247|
|[10B-vectors.json](../snapshot/specs/009-history-design-review/10-cross-match/10B-vectors.json)|a24d108e0741d347e4b063fc4b5d42707216299a5af2bc6f6add2217e9f5eb7a|
|[10B-responses.json](../snapshot/specs/009-history-design-review/10-cross-match/10B-responses.json)|78d864dfc2feac835add54148be3ae8ebcac69a09dde3c7c53a50e656d9ffad5|

- 按[原对照](../snapshot/docs/architecture/cross-match/README.md)、[原案例](../snapshot/docs/architecture/cross-match/cases.md)、[r18.1](../snapshot/specs/003-design-pyramids/batch-10-13/global-review.md)、[r20 C、D](../snapshot/outputs/design-pilot/kpx-01/10/0001/out/comparison.md)、[先前退修](../snapshot/outputs/design-pilot/kpx-01/10/0001/out/before-1.md)和[修复依据](../snapshot/outputs/design-pilot/kpx-01/10/0001/out/evidence.md)核原问题。保留先资格后采用、结果独立、等局权、交叉差、反证和角色赛务边界。补计量、共同支持、独立性、授权投影、同版恢复和开发报文。合成新条件只在各自登记中生效，没有改写原始来源、赛制或清单。
- 按[本段追溯](../snapshot/specs/009-history-design-review/10-cross-match/trace.csv)抽 009 专题含 10B 的唯一编号，反查[原实体对应](../snapshot/docs/capabilities/entity-map.csv)在 P2 的条目和[原判据](../snapshot/outputs/design-pilot/kpx-01/10/0001/out/scope.md)，再从正文 §7 按节反查。功能 12/12，F05 六项、F12.05 两项、F17.01.a、F17.02 两项、F26.03.a。技术 7/7，I6.03 两项、M7.01、M7.02 两项、T6.05、K5.02.c。另对 I6.01.a、I6.02、K2.01、M3.02.b、G3.04.b 核直接依赖。F17.01.b 由 10A 主核。通用投影和后续留出不因本表核过而视作全部通过。
- 从正文反查新增门槛、赛务补件、授权代次及模型字段，来源均为 10B-vectors 的教学题与本版明确约定。检查 28/28 个正文引用，20 个不同目标均存在，显式锚点可定位。按路径核为 10 本段、历史输入、既有教学目录或已收录的 09 材料。后者核同 09 清单的文件哈希。未取终版 10 全包摘要，交负责人冻结复验。

## 实际执行与失败判据

仓库根运行下列命令，均以标准库在内存演算。最终重跑两个命令退出码 0。交叉脚本由专题负责人维护，本文只就同版已读的 B 相关结果负责。

```sh
python3 -IBS specs/009-history-design-review/10-cross-match/10B.py
python3 -IBS specs/009-history-design-review/10-cross-match/10BC-check.py
```

|验什么、错在哪里|方法、预期与本轮实际|
|---|---|
|B1 组成变化、删层、缺证和空查补回|独立从 [cross.csv](../snapshot/outputs/design-pilot/kpx-01/10/0001/out/cross.csv) 按行号键查 200/200，手算 8/10、63/90、36/90、3/10。X 的 56 个失败与 b1 逐键一致。粗差 −11/50，共同差 +1/10。改 C001、C137 后粗差不变，共同差 1/18。封闭 Y 被删与全缺分别为 [0,0,0]、[0,0,10]，均停原比较。后者枚举 0～10 个成功，差在 −1/4 到 +1/4。补回两遍与全量逐键相同。强弱对手换占比得到 +5/12 到 −43/60，同权 −3/20 不变|
|B2 模拟区间不能冒充实局结论|200 组同抽 1000 次，诊断端点 −21124039/185404800、1434401/4848800，跨零。另用两整组穷举 +1、0、0、−1。各组仅一臂的例子 495/1000 轮可算且区间退化，禁止外推|
|B3 选择未知、固定阵容与等局权|重读已判七行，另以 [10BC](../snapshot/specs/009-history-design-review/10-cross-match/10BC-check.py) 对 10A→10D 的 7/7 个键及读数。FG-02 两窗 base、once、mixed、partial 的机会、出现、等局依次为 (4/6,3/5,3/5)、(3/6,3/5,1/2)、(2/5,2/4,2/5)、(3/5,3/5,3/5)。120 个 1～4 窗排列与枚举补全一致。独立三席例为 1/3，固定阵容未知|
|B4 目标污染、缺位和方向|T 重份合一。TB 是异构建，先求闭包仍排 TC。删关系且核实独立后可纳入。三组参照用独立中位和样本标准差复算 20、10 秒，目标 15 秒原值可查。改方向得 ±0.5，偏斜样本均值 30 秒。样例回包相对分 null。12 组教学例 0.416，覆盖 12/16 仍可演算，12/17 停发。空集、单例、常量均拒绝|
|B5 实际投入和解释|由赛程、名单、前池及半开窗逐笔重算 60、140、100，首付差 −8000、+20000 ms。删 R2 不跳接，补 R1 视角无效，补 R2 后两对恢复。撤阶段、覆盖少 1 ms、身份不明、换岗均停相关投入差。强制 B、缺图、非法禁选和顺序冲突分列。R2 未确认观察或无替代返回 no_link，Q 条件不符 need_control，Q 同降 also_without，Q 不降 candidate_only。模型只获本版四行匿名别名，墙钟微调不改先后和换边均不改投影，缺曝光或只有 draft-1 无投影|
|B6 由汇总进单局、错误重放和复权|五份请求和响应深比序列化结构 5/5。正文请求、拒绝和模型输入 JSON 3/3 与演算结果一致。由 b1 的 open.X 到 b2 的 C009，原表未按期。查无成员为空，无权及无法读旧版返回 403、410，旧版错配和同键异体 409，非法附加条件 422，均无内容与快照。重授权后旧键仍拒绝，重建 Cross-2 和新键 b7 才取得同成员的新代次数据|

## 自查修复记录

1. 初稿 cross 接受空原局号，即使首行身份丢失还能得到原差。专题负责人先发现，补检查登记域、列、同键冲突和缺失目标。现在空号、异构建、异席、非法读数、同键换终点或缺 T 均明确拒绝。参考方向和偏斜改按通用算式，常量、单例无分数。
2. 初稿 Q1 仅有 no_slow 文字且时间为空，会把观察缺失误作已知没有信号。补完整扫描和回执，校验在前后决策之间。缺凭据、失视或晚于截止不再作反证。
3. 10BC 曾在 reverse_control 断言失败。Q1 与 Q2 同改中路后，仍各有 −40 木且被用作 R 的反证。改成逐时点同时比角色、图、文明、对手、真实池和前局投入。另改图并改选图、改文明并改动作、改对手文明均复验，保持各自差，结论回 need_control。恢复后回 also_without。
4. 初稿重抽先删除无值局，向 12 组添加 4 个缺值局后误显示抽样框仍 12 组。现保留所有合格组及原席位，每轮重新求值。框 16、有效 12，端点由 [13500,19500] 改为 [13487.5,20000]。Bench-1 框 4、有效 3，998 轮可算，重锁 b3 回包。
5. 初稿复权测试还可拿同一旧快照，已分开新旧代及水位。移除外置评审记录的正文超链接并重查。模型投影初次自测时局部辅助函数先调用后定义触发 UnboundLocalError，调整定义顺序再复测。跨专题联调中也曾发生 C 缺件未拒、E 错版提案未拒，已报告负责人，最终同版交叉脚本含七项错提案拒收已重跑。此处不替代其作者复验。

6. 专题负责人复查发现服务代次 True、1.0 会误等于整数 1，空数组还会抛出 TypeError。已将有效整数代次检验放在重放之前。用布尔值两种、空数组、空对象、浮点、字符串、null、0 和未登记代次各试旧键 b1 与新键 b2，18/18 均为 403 且无内容。重新跑完两脚本、正文链接及原始成员复核。

## 留给后续核验

最薄弱处为合成输入本身。Cross-1 是二值展开，不能回证逐局时钟、真实生成地形或自选原因。Series-1 的赛务与可选额均为补件，正式应用需要赛务、报名与出场、N13/N14 生效顺序、时间轨、实际可行资源和合法用途。Bench-1 缺实局代表性和可靠性校准。真实资料未接入，影响迁移、排名和知识推广。现可继续交接字段、复算和错例。供应后重做独立分组、协议、曝光、反证、覆盖、区间和一般化检验。

未执行实际数据库事务、服务鉴权、模型调用、渲染或用户评测，设计演算不替代生产验收。本专题无单独页面，消费由四个问题视图与五次读取覆盖，实际可操作页面留 13。更正、赛务回放、授权传播和备选解释中的未编程部分按正文设计走查。整段独立接手、全局复审、框架签收和用户验收待各自证据。


<a id="revision2"></a>
## T035 首轮退回后的 T024、T025 修复复验

**当前候选为 compare-2。** 作者仍为 /root/discovery10/comparison10b。上文的快照、数字和自查结论仅记录首轮送审件。旧件 490f23e31085814064e34f4c27214c7ff07e1f515152709fcbd141b259c122e1 及原始裁决（本地存档）保留。已读战术评审（本地存档），其中 C、E 的修复由原责任组处理。本轮就 B 补查重复证据、模型投影隔离和缺件后的恢复。仅修改本专题四份交接件并追加本自查记录，未调整旧评审、卡片或任务表。

|本次实测文件|当前 SHA-256|
|---|---|
|[10B.md](../snapshot/specs/009-history-design-review/10-cross-match/10B.md)|30e3689e7f6fbfde8d0ccf0dc93548b591c2edcd31f5c93326a97f5d3b9e3d82|
|[10B.py](../snapshot/specs/009-history-design-review/10-cross-match/10B.py)|ee302246d6f5a77abafb3be6ce7a6e9e8d503581559068290b3596e92eda3c1a|
|[10B-vectors.json](../snapshot/specs/009-history-design-review/10-cross-match/10B-vectors.json)|ecfe054dc4e066a5998cab1e28d3ae6b93a457762341bc14b16d04897f42e2ff|
|[10B-responses.json](../snapshot/specs/009-history-design-review/10-cross-match/10B-responses.json)|61e7f8eabd613a0b400cb1bdb07f512d48808c084d3c60611cac757c0e591dc6|

### 退回意见、旧版复现与新结果

|影响与缺口|修复及验法|本轮实际|
|---|---|---|
|1 · F05.02、I6.03。R1 名单有两席，旧稿称蓝方池却只扣 U 的 A|10B §5 把提交者与被选人分开，按系列和实际身份还原此前有效选择。用原 roster 复核焦点和队友。另核换人、他队、缺扫描、冒名、空表及缺禁重条款|uR 只剩 B。换成 vR 只剩 A，实选 B 冲突。新人有 A、B。独立改为按队禁重，R1 扣 A、B 后空池，撤合法结论。控制者不同、同名其他组不串接。缺队友凭据给 teammate_gap，空表自称完整、换人或错文明给 teammate_conflict。缺规则给 rule_gap|
|2 · F05.03、T6.05。旧版把两组后局可付额改成 [100,120]，实得 alternative=true、also_without，且生成模型输入|按前局木总额判断可否保持或反向。增加、减少分别测等额边界。撤一方合法性、换对照和实付冲突另验。金额可换、变化可避及被迫方向独立输出|两组仍各 −40。120 与 139 都不足维持 140，现为 other_amount=true、alternative=false、forced_direction=cut。主组返回 no_link，仅反向组受限返回 need_control，均无模型输入。140、141 均可避免下降。反向用 59、60、61 对 60 验算，61 已只能增加。布尔、浮点、负额、未查全和实付不在可行集中均不签可选性|
|3a · F12.05、F17.02、M7.02。C 为 60001 时旧版仍给原值，双席 30000、30001 的局值和上四分位曾被截成 30000、25000|10B §1、4、6 逐席裁闭窗，保留抽样框；改以精确分数传递。重算目标本人、缺值、全空及混合席位|0、60000 均入，60001 留 outside_window。C 仅有 60001 时框仍四组、有效两组。双席回 [60001,2]、[100001,4]。目标两席 15000、15001 得 [30001,2]。目标越窗无位置和评分。全空无有效局值和分位|
|3b · F05.01、F05.03。旧稿删 R2 后内层 [R2]，外层仍 OK 且 gaps 为空|按 10B §6 把赛程断点、禁选、法定金额和解释限制沿层传出。分别删五局、赛程、阶段、合法证明或禁选；再恢复。跨旧键更换原料须使旧件失效|撤 R2 后外层 PARTIAL、[R2,no_link]，仅余 Q1-Q2。补回有效原件后 OK。只撤锚点时相邻两对仍在、两差均空。已缓存的旧键不能读出换料前内容，410。源同一身份异体为 409。合成回归用内存副本，正式更正必须重新登记快照|
|相邻变体 · 同源复用和分组方向|重复同一个禁选动作、反例与单局，不得重复占池或计数。同一回合冲突项另停。改 C001、C002，两层权重互换|重复读取与原回包一致，冲突动作停在 draft_conflict。开阔 −1/10、封闭 +1/10。开阔权重 4/5 和 1/5 分别得到 −3/50 和 +3/50。移除封闭 Y 仍停原共同差|

### 自查范围、指令和限制

从项目根执行上文两条 `python3 -IBS` 指令。本次 [10B.py](../snapshot/specs/009-history-design-review/10-cross-match/10B.py) B1～B7 与 [10BC-check.py](../snapshot/specs/009-history-design-review/10-cross-match/10BC-check.py) 整体重跑均退出 0。期间交叉脚本在 C 的 audit_checks 暂退回，由原组修复后才整跑。自查与联调均不代签独立专业复验。

另从原始 CSV、原题 roster 和 10B-vectors 反查数据与开发报文。200 个成员、56 个 X 反例逐键一致。粗差、共同差、FG 四种分母及基准组重抽保持原先正确部分。逐题比较完整回包 5/5，正文请求、拒绝及匿名投影 3/3 与脚本对应。28 处链接、20 个目标和 19 个 P2 归属复查无缺口。变化只涉及本专题比较方法、判断条件与传输精度。旧回执不能以 compare-2 身份发出。

未执行真实 N13/N14 拉取、事件轨时钟校验、实局混杂估计、模型调用、跨服务鉴权或 UI。数据只到教学输入。独立复审、联审、接手及整包验收由负责人按新冻结件单列。


<a id="revision3"></a>
## T035 第二轮后补强 · T024、T025

**本次仍为 009 r1，compare-2 正常报文未变。** 作者 /root/discovery10/comparison10b。原包 434d2860234765fddfa73fb20dd25131b7047aed313e1b2b141933c527c7b7c7 的独立专业意见（本地存档）通过旧版 10B，另指出异单位与错锚的演算风险。按本轮要求在原组主动补强。同轮战术退回（本地存档）的 C、E 判定由原组负责。此处不将旧签收换版。

- **旧问题复现。** 用 Q2 单改食物、城堡、119999 毫秒或其他实付方法，旧演算虽标不可比并撤解释，仍各返回 paid=100、木差 −40、首付差 +20000、alternative=true。两局同改还可能互相匹配。
- **修复。** [正文 §5、6](../snapshot/specs/009-history-design-review/10-cross-match/10B.md#series)和[演算 B8](../snapshot/specs/009-history-design-review/10-cross-match/10B.py)按独立登记核单位、起点、整数窗长、方法、支出用途，逐局先验后算。错误局的金额、首付和可行集合为空，相关局对两种差与全部方向判断为空。保留独立禁选、无关局对。含错误参照的解释不再生成，回包标 PARTIAL 并定位局位和冲突字段。原接口及五份正常回执不变。
- **实际复核。** 项目根 `python3 -IBS specs/009-history-design-review/10-cross-match/10B.py` 跑完 B1～B8，退出 0。十四种变化分别改 Q2、R2、两局、无关 R1、全组，再测缺单位和缺单局计量记录，共 72/72。包括等数值浮点窗、布尔、上下界各差 1 ms、空值和两局同错。恢复原件后 Q1→Q2 的 −40 木与四行解释输入恢复。另在独立进程直接将全局题表 common 改为食物，三对差均空，说明没有以改后的题表自证。五份正常回包和三个内联 JSON 仍与向量一致。
- **交叉检查。** 同目录 `python3 -IBS specs/009-history-design-review/10-cross-match/10BC-check.py` 当次对 B 的 24 个异计量及原项全部通过，随后在 C/E 的 closure_checks 退回。已告知专题负责人，整套复验由其按合并版另记。真实量纲转换、原始赛务轨和外部鉴权仍未试验。新包独审待登记。
- **当前 SHA-256。** 10B.md 为 `fda938693dd4c32dc7c7a7a6d9b6be388b2c35b4058123add650dbc84b1976b4`，10B.py 为 `18b18e16bcedad3d8612f30f7fb00d2e013b89a72c13837643bce044cbbe2367`。10B-vectors.json 与 10B-responses.json 实测哈希均与上节相同。

<a id="revision4"></a>
## T037 第四层全审退修 · T024、T025

009 r1，作者 /root/discovery10/comparison10b。按候选 `ed4757359f4d06cf5fc2d5a4dd868745a70926dd55292036ea79a7e90b5e00f5` 的全审意见第一项（本地存档）修订 10B 的受理与恢复。其余读口和到场判定由原组负责。

- **旧版失败。** 在同一个 runpy 实例中用 V.requests 首条受理 b1。沿用显式 seen，代 2 旧键本来返回 403，叠加 live=False 却变为 410，叠加畸形正文变为 422。省略 seen 时旧键本身返回 409，改问 Cross-2 甚至取得 200。缺请求并退役也返回 410。
- **实际改动。** [10B §6](../snapshot/specs/009-history-design-review/10-cross-match/10B.md)和[演算 B9](../snapshot/specs/009-history-design-review/10-cross-match/10B.py)固定教学主体、用途、已授目标与服务水位。每个服务持有受理记录，先核现权和原键代次，再判退役、报文和冲突。显式空账只开启独立的教学副本。重读按原料重算并比对规范请求、原料和响应摘要。账里不存单局、汇总或可直接投影的回包。
- **复验。** 项目根执行 `python3 -IBS specs/009-history-design-review/10-cross-match/10B.py`，B1～B9 全部退出正常。B9 有 290 次拒权断言，覆盖显式和默认账、代次正反变换、同时退役、换快照、错修订、缺字段和请求、主体与用途漂移、授权范围不足及坏账。均为 403 DENIED，snapshot 与 data 均空。另测仍有权的新键与旧水位为 409，退役为 410，报文非法为 422。新键配新水位成功，重读相同。调用方改写结果不改变服务输出，旧方法版或冲突结果摘要使回执退役，叠加失权仍为 403。
- **交叉复跑。** 项目根执行 `python3 -IBS specs/009-history-design-review/10-cross-match/10BC-check.py`，全程退出 0，包括 A/B/C 共 48 项撤权叠加。再执行 `python3 -IBS specs/009-history-design-review/reviews/10/ed4757359f4d06cf/owner-negative.py`，原退回脚本（本地存档） 21 项失败 0。五份正常回包不变，另用标准库核对正文三个 JSON 与请求、拒权响应、解释输入一致，29 处本地引用均可定位。以上仅是本轮作者合成自测。持久化、并发撤权、真实服务鉴权及新包独审仍待另验。

|本轮文件|SHA-256|
|---|---|
|10B.md|`a53c35d6c7f90265f0d9620a9966dd2953c1ebd145a0bc742bd96f742217e0ae`|
|10B.py|`1ce9b75128256ddce07edc28cd7abb14fc7f60d59d6505675d494e84ee5ea43e`|
|10B-vectors.json|`ecfe054dc4e066a5998cab1e28d3ae6b93a457762341bc14b16d04897f42e2ff`|
|10B-responses.json|`61e7f8eabd613a0b400cb1bdb07f512d48808c084d3c60611cac757c0e591dc6`|

<a id="revision8"></a>
## T035 第八版专业退修 · T024、T025

009 r1，作者 /root/discovery10/comparison10b。退回候选 `6ec09878b02cabe4421029c29aa73d41c09db5a7b1fafcaf230fea8e6e57797b`，依据对照独审两项（本地存档）与负责人复现（本地存档）。发现意见（本地存档）涉及的 C 和 E 由原组处理。

**修改前复现。** 以 runpy 载入原 10B.py，逐项深复制服务端教学输入，保留原请求，首读各用独立空账。b3 把最少组数改成 3、0 或 true，均得到 0.5 分和 [10000,30000] 区间。只改 expected 的构建、单位、锚点或方法均受理，后三者分别使 J、L、M 进入参照。b4 的 R1、R2 和 b5 的 R2、R3 同改 G2 或 null，均仍可比，木差分别为 80、−40。Q1、Q2 连同提交方改成 blueR，b5 为 OK、also_without，仍产生解释投影。

**处置与复验。** [正文 §1、5、6](../snapshot/specs/009-history-design-review/10-cross-match/10B.md)与[演算 B10](../snapshot/specs/009-history-design-review/10-cross-match/10B.py)把题目登记与可扰动供料分离。正常请求和五份响应均未改动。

- b3 核列、登记值和类型、门槛、T、原局偏差、关系及闭窗。原反例首读全为 409，空数据、空快照、空账。改列名同时改实值与偏差、删 J 的单位偏差、换关联类别或加 U01～U12 均拒。打乱观测行序不改首读数值。扩样与断边另题只能在直接演算中显式指定。
- b4、b5 按局核 G1、play-1、参赛方、选手和席别。原四项构建反例均为 PARTIAL，保留各自实付，撤涉事局对差额、方向及可比结论。Q 冒用 blueR 时为 need_control，无解释输入。另核实替补和全队禁重仍能按已核事实重算前池，左右换席保留追踪。层内同改文明可留实付差，但不得生成跨组反证。再改 common 构建时连组内差也撤，连登记都改时拒收。
- 项目根运行 `python3 -IBS specs/009-history-design-review/10-cross-match/10B.py`，B1～B10 退出 0。B10 逐项核 107 份错件在独立副本的首读，地形 2 项和基准 51 项拒收，系列 8 项拒收、46 项隔离。每项再验已受理换料 410、叠加失权 403、旧账不变，恢复后五份原回执一致。含直接更改 V 嵌套字段及共用条件、事实、禁选同改。B8 的 72 个计量变体与 B9 的 290 项拒权也已复验。
- 另以标准库遍历 reference 与 series 各键及数组位置，每次用 true、null、空对象、空数组、0.0 或空串之一替换一处，分别在 b3、b5 首读。初测发现席别缺证仍正常，已增加席别检查及四道 B10 反例。复测 1032、1686 次无异常退出。此批仅检查报文处理，未把所有返回状态都作为已验业务结论。正文三个 JSON 分别与单局请求、拒权回包、四行解释输入相符，29 处本地引用可定位。

**跨组复跑。** 项目根按 `python3 -IBS` 依次运行以下路径。均为本轮作者复跑，不代签新候选。真实赛程和身份来源、权限服务、基准校准及模型均未实测。

|路径|实际结果|
|---|---|
|`specs/009-history-design-review/10-cross-match/10BC-check.py`|退出 0，含基准 31 处登记变化、系列 63 次构建规则与身份变化、24 个计量变体|
|`specs/009-history-design-review/reviews/10/ed4757359f4d06cf/owner-negative.py`|21 项失败 0|
|`specs/009-history-design-review/reviews/10/6ec09878b02cabe4/owner-negative.py`|初跑 B 八项均过，停在 E 见证撤回仍稳定的第 63 行。告知原组，合并后重跑全程退出 0，撤回见证时封读|

|本轮文件|SHA-256|
|---|---|
|10B.md|`b3bd33cabb74ac493207c1b93e9441e926dfbfeeb48ae88f2111f270e64ac75b`|
|10B.py|`29940ce153d57e0285d751ae5ce39eff2c3970e995be71396f019af34d854cda`|
|10B-vectors.json|`ecfe054dc4e066a5998cab1e28d3ae6b93a457762341bc14b16d04897f42e2ff`|
|10B-responses.json|`61e7f8eabd613a0b400cb1bdb07f512d48808c084d3c60611cac757c0e591dc6`|

<a id="roster"></a>
## T034 封包前内审退修 · T024、T025

009 r1，作者 /root/discovery10/comparison10b。沿用同一研究题与合成数据。上节签名只对应上节原件。此轮修订[正文 §3、6、7](../snapshot/specs/009-history-design-review/10-cross-match/10B.md)和[演算 B11](../snapshot/specs/009-history-design-review/10-cross-match/10B.py)，正常五个请求和回包不变。

**原反例已复现。** 由 runpy 载入上节脚本，用 table 读 cross.csv 得 r。独立空账首读 b1，供料 `r[6:]+r[6:12]` 共 200 行，实际只有 194 局，旧版给 OK、空缺口和 −1/20 的共同差。单漏 C001 仍报 OK、199 局、4/45。漏 C009 或漏整个开阔 X 时，b2 查 C009 均与域外 C201 同报 OK、空行。另试互换 C001 与 C011 的组别、C001 与 C101 的地形或局号，四格数相同，旧版仍报 OK、+1/10。

**修复与重算。** 按独立名册逐局验所属格，异格拒收，原格同体重传不补另一局。有权资料不全时保留实收成员和可判量，单列漏交、整格缺交及实收未判，局部与终点缺口可同现。原 200 局的标准化结果和受影响的层差为空。194 局的 −1/20 只在 observed.standard 出现。b2 在册缺件为 PARTIAL、missing，终点缺证给原行和 endpoint，域外空查为 OK。补回后新键重算。旧键的整件来源已变报 410，失权叠加仍 403。

- 项目根执行 `python3 -IBS specs/009-history-design-review/10-cross-match/10B.py`，B1～B11 退出 0。逐次漏交一个局号、补传邻局的 200 个错件逐一核汇总与明细。另测四组换格、联合缺口、两格覆盖并列、新旧水位与补回。旧独审的 256 组及 C011～021（本地存档）重新演算，16 组仍有可算的样本算术，其中 1 组支持原完整题。C011～021 仅缺终点时开阔 Y 为 [52,79,90]，缩域 191/1580 保留，原题共同差撤回。
- 只改 Series-1 的 Q2 实付 100 为 140，b4 新键所取 R1、R2 投影原样，旧键报 410。b5 解释由 also_without 变为 candidate_only。已区分整件受理与局部算术。
- 项目根执行 `python3 -IBS specs/009-history-design-review/10-cross-match/10BC-check.py`。首次联跑在 A/D 合并期间遇到 10D.choose 的 missing_revision，已上报。合并后复跑脚本 SHA-256 为 `eec6cb513c8a392bb467f6c3b6c0687b786172abf88ed1ac1626b862dc98ce1d`，含每格六种状态共 1296 组及六种两格互换，全程退出 0。上节列出的两轮 owner-negative.py 复跑均退出 0。正文三段 JSON 和 29 处本地引用已逐件核对。仅为作者自查，新的独立验收另计。真实身份、授权、资料供给及服务持久化均未测试。

|本轮作者签署文件|SHA-256|
|---|---|
|10B.md|`5a0b7b575c7ac10cb8c66c63c234c713a7e398b701f3902cc677a7f8b08db0b1`|
|10B.py|`97f0d08db85492942b44e3db99291c177e54c11cdf708a8bbf979b190cb55f73`|
|10B-vectors.json|`ecfe054dc4e066a5998cab1e28d3ae6b93a457762341bc14b16d04897f42e2ff`|
|10B-responses.json|`61e7f8eabd613a0b400cb1bdb07f512d48808c084d3c60611cac757c0e591dc6`|

