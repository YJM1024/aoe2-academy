# 10A　样本、机会与冻结的作者自查

**009 r1 · T022、T023 · 作者 /root/samples10/sample_a**　仅本专题的合成设计自查。交接前核 [009 规格](../spec.md) US2、FR-001、003、007、008、010 与 SC-001～003、[计划](../plan.md)、[任务](../tasks.md)、[交接 §4～10](../snapshot/specs/003-design-pyramids/history-review-handoff.md)、[先验题](../snapshot/specs/009-history-design-review/10-cross-match/scope.md)和首验失败（本地存档）。分项、接手、全局、框架和用户验收未在本记录裁决。

## 1　候选和复核范围

|作者件|本次实测 SHA-256|
|---|---|
|[10A.md](../snapshot/specs/009-history-design-review/10-cross-match/10A.md)|94549678223ad04e331023f7e81dca5b66a32fa1ee31bcbb88651ba520c1435c|
|[10A-data.json](../snapshot/specs/009-history-design-review/10-cross-match/10A-data.json)|092366317d4155569e6de6bcf1c29a242ffbd345ff7bc6eb79ae5a00cc636510|
|[10A-wire.json](../snapshot/specs/009-history-design-review/10-cross-match/10A-wire.json)|6ab281080bbff8bd383b211b4339e6c9bd9a111030dda4e8ab3ad86143a43c63|
|[10A.py](../snapshot/specs/009-history-design-review/10-cross-match/10A.py)|dc4212ecc46b1dc1d0e1a42be1a20abe9d6a534cf05f6b586d1a0169597cde93|
|[10A-index.py](../snapshot/specs/009-history-design-review/10-cross-match/10A-index.py)|f4077ce6150eaa02b96c076e8321aca9263d9893004a4aa620323f647fbd82e9|
|[10A-check.py](../snapshot/specs/009-history-design-review/10-cross-match/10A-check.py)|1b2bcc00e225964f0564a7e653632f33f64e2ef358c628e9ef7355a5a48a3ad8|

**Spec Kit 查漏。** 从 [US19](../snapshot/outputs/design-pilot/kpx-01/source/specs/003-design-pyramids/spec.md) FR-069～071、SC-028、T073～075 和 [US25](../snapshot/outputs/design-pilot/kpx-01/work/specs/003-design-pyramids/spec.md) FR-087、SC-035、[T094～096](../snapshot/outputs/design-pilot/kpx-01/work/specs/003-design-pyramids/tasks.md) 对照[原样本](../snapshot/docs/architecture/cross-match/README.md)、[r18.1](../snapshot/specs/003-design-pyramids/batch-10-13/global-review.md)、[A～C](../snapshot/outputs/design-pilot/kpx-01/10/0001/out/comparison.md)、[原评语](../snapshot/outputs/design-pilot/kpx-01/10/0001/out/before-1.md)、[反例](../snapshot/outputs/design-pilot/kpx-01/10/0001/out/evidence.md)和 [P2](../snapshot/outputs/design-pilot/kpx-01/10/0001/out/scope.md)。核对 10A §6 到[追溯表](../snapshot/specs/009-history-design-review/10-cross-match/trace.csv)带 10A 的 18 行，正文可定位 18/18，含 10 个功能、8 个首次技术。10 个功能的 17 条直接技术关系按逐行登记核，S5.03 另在[直接关系](../snapshot/specs/009-history-design-review/10-cross-match/connections.md)解释，不能混入 8 个首次技术。全树及其他专题另核。

- 保留检索、原局、同席、N19/N20、资格及采用与结果分开。修订错误解释，明确 32 的主体、独立信号和可重决窗口，承诺根归并执行。中断、未查和完整空读可逆查。旧七行只校对，本轮要从入组原表与回执重算。
- 10A §1～3 的教学登记转录原例可见赛程，对应题内上下文和逐窗名册。§4～5 的状态机、代次 7～9、别名字典、独立练习分组、仅测试差分与字段覆盖是复核补件。09 同版重授 q2 点证为显式题设。材料不代表真实赛程、授权或举证。原义务没有删除。10B 核系列、基准和层间反转，10C 核发现，10D 核终点、未知和可靠性，10E/F 核版本与重算。
- 本次重跑时逐一校正文 37 处路径、29 个不同目标及显式锚，均可定位。解析 4 段 JSON，手写条件树与 roster 同席查询对齐，两个正式请求逐字段同 10A-wire，跳过目录外历史评语作为设计包依赖。修复了代码中连写索引调用被识为伪链接的问题。

## 2　预期与实际

从项目根以 python3 -IBS 运行 10-cross-match 下 10A-index.py、10A-check.py。最后另跑当时的 10AD-check.py、10D-check.py、10F.py、10EF-check.py、research.py，全部正常退出。后五件只记录相邻作者件的联动复算，不计入我的候选摘要。未执行任何旧试点程序。

|检查|预期和本轮实际|
|---|---|
|A1、A4 来源与消歧|三别名及直接筛选均只得 R2、R3。U2 同名须选择，撤 R2 分档剩 R3。错语种、赛期、构建、跨席、对手、天梯和未核自定义不能拼入。十件九局，再加重编码仍九。撤两视角报赛程缺件，冲突摘要不强合，撤 V01 仅 V01b 时视角待核|
|A2 划组|目标、系列、复用链排除 1、2、3，曝光隔离 7、8，4 与 5 事后发现复用连带退出发现与留出；倒序输入同分配|
|A3 授权、分页、冻结和恢复|完整回包 5/5 对齐。三页 4/4/1，旧游标重读拒绝，重新检索 4/4。首次冻结 200 PARTIAL，06 仍有合法机会，08 待核。键冲突、旧确认集合、改页长、已退役、提交前撤权分别拒绝。新范围重授后新键可读九局|
|A5、A6 时界与投影|7+3=10 在含等、严格、未知三种规则下为真、假、未知。跨零待核，已证硬否决不被无关未知覆盖。只读执行权不能接前缀，错版、错用途、跨队、缺点证、非法代次均拒。撤首收后强制禁止打开旧 C5，仍保留同代 1540000 实启和 1582000 到场，资格和采用未判|
|A7、A8 逐行证明|18 个登记场景含基线，合计 17×7+6=125 个单窗，重组后与全量逐包一致。只改后轨不改变冻结，去一行拒收。倒序名册重算一致。观察摘要 7374b9bb6892ef05b0119af3bd63668479cf17ab187d8d0b0d9fa254f5f38cc2，拟启推演与重跑均未改观察|
|下游实读|10D 逐窗重判与 10AD 18 场景一致。10F 局部与全量比对通过，研究出口 19 请求复算并复核限制与拒绝。审阅者可从 [exchange](../snapshot/specs/009-history-design-review/10-cross-match/exchange.md) 回查 c 的来源、资格、启动、迟到、撤回及反例失效。该结果不是独立接手结论|

**独立纸算。** 对 [signals](../snapshot/outputs/design-pilot/kpx-01/10/0001/out/signals.csv) b～g 取 max(收报,可调) 减实际截止后变号再减 42，余量秒为 13、4、8、18、7、5。a 从 09 前缀算 1560−1512−42=6，查 q2、C5 和 q8，闭窗查空，实际晚 22 秒。采用 bcde / abcdef，出现 02、03、04 / 01～05，按期 bdf / abcdfg。已判交集 abcdf，差 2/3−1/2=1/6。推迟 a 首次可动后差 2/3−1=−1/3，单撤 f 后 2/3−0=2/3，前两率相同但成员不同。只缺 C5 仍保留 a 的到场，按期 3/6。撤 c 到场后反例失效、采用保留，按期 3/5。与同版演算对应。

## 3　失败、修复与复验

|先前观察与复现输入|修复位置与本次复验|
|---|---|
|首验曾用旧表 full 代替负查询。初稿收到 F1-withdraw 时只给 F1 点证换版，禁读旧 C5 立即报错。区间 10−7−3 且等号未知误报否|改用同代 q1、q2、q8 与独立 withdrawn_point，按需才读取 C5。A5、A6 断旧源及临界三值通过|
|初稿把布尔数视为许可代次、水位、席位 1，错 G2 仍给 full，q2 覆盖 null 抛 TypeError|empty_receipt 校类型、身份、版与授权，合法无覆盖判 gap，畸形拒绝。A6 重放注入均被检出|
|仅更换点证权限 epoch 为 true 或 2 仍获 m1。修改目标为 1512001、1522000 或首收为 1511000 仍有资格|check_binding 限研究身份与当前授权。prefix 在 prior_binding 核在先目标、保证和可知时点。A5、A6 重跑五例都拒绝。测试覆写在 superseded 标明原证，10D 另取有效引用|
|早稿把首窗摘要先当整局筛选，若 b 余量改负，c 可能被阻断。另将登记倒序，C5 错取首行导致 CONFLICT|已列窗按完整键先排序、逐窗核资格。A4 同改 V02 摘要和 b 可调到 1519，b 否而 c 是，FG-02 仍入。A7 将名册逆序仍逐字节一致|
|检索上下文 None、空对象抛异常，撤权与退役同时发生曾回 RETIRED|10A-index.response 在业务状态前核上下文和发放权限。A3 原例与重放均 DENIED，data、snapshot 为空|

**缺口和限制。** 最弱依据是题内穷举名册、已核对应、路线与授权声明。缺真实赛程、关联档案、当时可知覆盖或来源许可时，需资料方、单局供应方及授权方重发，先停受影响统计、反例、训练和知识引用，再按同一水位重建、联调及全量复验。没有生产交易、真实缓存、凭据与服务负载，不能声称延迟、并发和撤回已实际部署。未做模型效果测试，本登记不调用模型。没有独立页面，交互实走归第 13 阶段。整包查漏和更版复验由负责人统一记录。

## 4　T035 第一轮退修后的 T022、T023 重验

**009 r1 · 10A 作者 /root/samples10/sample_a**　以上 §1～3 保留首稿与当时实测，原冻结包 490f23e310858140 的第二层意见（本地存档）、原作者稿（本地存档）和原阴性调查（本地存档）分别存档。本节只报修复后的作者实查。未代签第一层重审、独立复审、联审、接手、框架或用户验收。

|本轮作者件|修订后 SHA-256|
|---|---|
|[10A.md](../snapshot/specs/009-history-design-review/10-cross-match/10A.md)|8d7da866baa90a8298054722e97bb48c05a45a63eb3d30d9c00fa59e992bc3d4|
|[10A.py](../snapshot/specs/009-history-design-review/10-cross-match/10A.py)|94c1fec314dbbbb22c7d01762c0b8a9d8a014686c1bd433b5a258d8674b3c304|
|[10A-data.json](../snapshot/specs/009-history-design-review/10-cross-match/10A-data.json)|ed38ab17fc32aa8fd3e53c15cc95d0336cc7c6ae71b6070ad4d655df30f2e7fd|
|[10A-index.py](../snapshot/specs/009-history-design-review/10-cross-match/10A-index.py)|bf669e56429c2735afbb316164cd86ef479ed6ea744be4380c7da29e27abea9f|
|[10A-wire.json](../snapshot/specs/009-history-design-review/10-cross-match/10A-wire.json)|6d5a8e8fc26a8f5a32f695752006c5771962e2a05b59fe90443d317df4e6da03|
|[10A-check.py](../snapshot/specs/009-history-design-review/10-cross-match/10A-check.py)|552fc17912663afa4d000a14f06ceff01e670d25c2a486154e491dad28627807|
|[10A-prefix.csv](../snapshot/specs/009-history-design-review/10-cross-match/10A-prefix.csv)|3e4cde992198d6ac483648d061332ffa9aa66b5a555dc03f9d2a713d5761bfc3|
|[10A-action.csv](../snapshot/specs/009-history-design-review/10-cross-match/10A-action.csv)|91fe0b7d810cb0adea67c360cce7720f862e4a940f0702902a33c9d1a6185447|
|[10A-result.csv](../snapshot/specs/009-history-design-review/10-cross-match/10A-result.csv)|2c70bcdce8960cce0e31fee41bbcc8cf43f438cc082eb5dde023d89c5734d939|

### 退回问题与修复

|失败的重现证据|修订与复验判据|
|---|---|
|只令入组原表 V02.goal=unknown，原 10A.py 输出 b、c 两个 False/False/BLOCKED，整局 OUT、五个合格窗。旧测试只扰动时刻，漏测目标，原 §3 的“逐窗核资格”没有覆盖这项|§3 逐窗绑定目标的来源、时限、形成时间和三态。A10 在原输入层注入 unknown/no/null、独立删 c、改形成时点、错任务键和错截止，保留另一窗或拒绝冲突。9 个三态组合逐项核 b 和 c。对照 10D 的目标资格与未判库。错误绑定不降为确无任务|
|旧主路径实测顺序为 prefix、freeze、action、empty_receipt、result、七次 observation，冻结读口调用全包，无法在隐藏结果时独立确认资格。旧 A8 只比后果变更前后摘要，不足以证明未读|拆出 qualify，读口止于资格。新增 seal_choices 验先前快照和全窗选择，封存完整后才读 q8、独立结果文件。A11 硬禁两份后轨、原始全表及 C5，正式冻结仍得七窗。直接 q8、越阶段结果和错误封存拒绝。全批与只改 a、b 的局部重建分别做七次和两次新选择判断，再封存全部七窗。只改 c 到场为 1799 秒，资格和选择摘要未动，结果翻转。调用退出后权限复原|
|初次分列后旧 A4 探针向所有 b 行追加 free，行动投影被 WRONG_PROJECTION 拒绝。另核 omit5 受限上下文强挂旧 Ferry-1，活动态错误返回 409，已退役态错误返回 410|A4 改为只注入有此列的前缀，原约束保留。A9 仍拒绝混列。search / freeze 在退役和版本前核快照归属，A3 用 3 种越权上下文、两种操作及两种修订重放 12 项，均 403 且无数据。原题内有权错修订仍报 409|

### 同版证据与局限

在项目根用 python3 -IBS 重跑 10A-index.py、10A-check.py 的 A1～A11。10A-wire 原 5 对报文更新冻结值后逐字段一致。A9 对 signals.csv 除原局另取的 a 外，b～g 六行各十五列按键、列头、空值和原版读数核合，注入错键、改时间、填空值、跨轨加列及原件单改共五类，全部检出。三份 CSV 仅供读权隔离。源校核与只看前缀分开执行，正式用时必须先在授权域独立校源。Spec Kit 查漏重核 §1 的原义务、§3 三步与 §4、5 报文和恢复路径，逐项仍可定位 18/18 个专题追溯行。修订正文链接 43/43，目标 33 个。四段 JSON 可解析，正式报文请求与样例相同。原未实施部分未变。另重跑当时的 10AD-check.py、10D-check.py、10F.py、10BC-check.py、10EF-check.py、research.py、backtrace.py 及原反例（本地存档），仅核相邻交接，未加入作者摘要。正式 18 场景和 10 个局部反例均可消费。研究出口 24 请求，原反例 13 项零不符。

|手工复算及程序对证|预期与实际|
|---|---|
|基线与独立明细|资格摘要前 12 位 459e4cf5e9a4，选择 c963b7a7531a，观察 087065671f9f。10 份归 9 局、6 局 7 窗，采用 4/6，按期 3/6，差 1/6|
|仅撤 b 或 c 的目标证据|同为采用 3/5、出现 3/5。仅撤 b，保留 c 的迟到，按期 2/5，差 1/2−1/2=0。仅撤 c，保留 b 的按期，到达 3/5，差 2/2−1/2=1/2|
|双否决和双未判|独立明细分别 OUT、PENDING，均保留独立实际行动和到场，不入本题的结果组。两者采用和按期均 2/4，不能以相同比例复用解释|
|单缺 f 全窗检查|采用 4/5、出现 3/4，整队按期 3/6，差 2/3。撤 f 的选择反例，仍可查 c|

资料薄弱处仍是时序可证性。c 的独立目标、b～g 的形成时点和登记映射为明确新增的教学前提，无法代替真实赛程、第一视角证据和独立交接时限。本轮分别挡住了演算器的阶段调用与后轨投影读取，未验证实际鉴权、服务隔离或跨进程竞态。缺真实授权和证据时停止受影响的使用，按 §3 对应供应方重取并同版重验。


**同轮追加权限探针。** 中间稿正文 f185830b、10A-index c53398a2。首次修复上下文错配后，再测冻结缺快照叠加已退役、快照空串、旧快照叠加空修订，仍分别回 410、422、422。已把当前操作及目标授权置于格式和状态检查前。仅首次检索明确给双 null 时允许没有快照。用既有成功键重试，交叉缺省、空白、未知快照、非字符串、权限收窄、未知操作和退役，共新增 27 个拒绝，另核重复权限、未登记权限、未知上下文、畸形修订、非整数水位和无效状态 6 项，均按 403 且无载荷。可见且有权的初次检索、冻结和错版结果不变。10AD-check 追加角色试验最初在 D 未登记来源得 409，交回该作者后同版重跑 10A-check、10AD-check 完整通过，重验对象为本节上表最新九件。本文的历史数量与旧试验均留在原处。

## 5　T035 第二轮后补验首窗与缺失时点

**009 r1 · 10A 作者 /root/samples10/sample_a · T022、T023**　第二轮专业意见（本地存档）在原封存版 434d2860234765fd 上通过并指出登记外演算限制。该裁决仍属原版。§1～4 不改，本次只补 10A 的缺时刻与摘要校验、测试、说明，未更改登记案例、接口或任务状态。

|本版作者件|复验 SHA-256|
|---|---|
|[10A.md](../snapshot/specs/009-history-design-review/10-cross-match/10A.md)|081e616b76ce0e226b72f880eeba17fbad7b679c7092db4d5d39ff7b6a0c0f82|
|[10A.py](../snapshot/specs/009-history-design-review/10-cross-match/10A.py)|a1286013ae1ea2c283c1067445223dcb21d2e71c31f2fef0c31522b87688902a|
|[10A-check.py](../snapshot/specs/009-history-design-review/10-cross-match/10A-check.py)|8a9b5301c35869db1526c5f2e506abbf456dfb738b49a883c71b8866b39da3f3|
|[10A-data.json](../snapshot/specs/009-history-design-review/10-cross-match/10A-data.json)|ed38ab17fc32aa8fd3e53c15cc95d0336cc7c6ae71b6070ad4d655df30f2e7fd|
|[10A-index.py](../snapshot/specs/009-history-design-review/10-cross-match/10A-index.py)|bf669e56429c2735afbb316164cd86ef479ed6ea744be4380c7da29e27abea9f|
|[10A-wire.json](../snapshot/specs/009-history-design-review/10-cross-match/10A-wire.json)|6d5a8e8fc26a8f5a32f695752006c5771962e2a05b59fe90443d317df4e6da03|
|[10A-prefix.csv](../snapshot/specs/009-history-design-review/10-cross-match/10A-prefix.csv)|3e4cde992198d6ac483648d061332ffa9aa66b5a555dc03f9d2a713d5761bfc3|
|[10A-action.csv](../snapshot/specs/009-history-design-review/10-cross-match/10A-action.csv)|91fe0b7d810cb0adea67c360cce7720f862e4a940f0702902a33c9d1a6185447|
|[10A-result.csv](../snapshot/specs/009-history-design-review/10-cross-match/10A-result.csv)|2c70bcdce8960cce0e31fee41bbcc8cf43f438cc082eb5dde023d89c5734d939|

**原错实测。** 10A.py 94c1fec3 在内存清空 V02.ready_offset_s，并分别清空 b.receipt、b.free 或二者，三次均由 max 比较空值触发 TypeError。仅缺摘要时也错误地返回 CONFLICT。原先逐窗资格函数本已区分已知否决与证据不足，但首窗的提前核对阻断了它。

**本次复验。** 10A §3 与 optional_time、verify_summary 明确未失效的原始证据优先，摘要不能补值。只在每个有值的对应项上校源。收报或可调任一缺证且无硬否决时待核。例 b 摘要推得 1560−55=1505 秒。只留可调 1505 时不能确认早已收报。只留 1519 时与摘要冲突，应拒绝。清空该摘要后可调 1519 晚于 1518，则无需收报时刻也可以否决。A12 逐窗覆盖 b～g 的三种缺时点与保留或清空首窗摘要共 36 次，均保持最早与初始余量未判，已知实启和到场不变。c 两次均不借 b。另核每个窗口仅去摘要、单项超限、路径硬阻断、畸形时刻及有值的首窗冲突。预期和程序输出一致。

项目根用 python3 -IBS 重跑 10A-index.py、10A-check.py 和组内 [10AD-check.py](../snapshot/specs/009-history-design-review/10-cross-match/10AD-check.py)。A1～A12、原 5 对报文、正式 18 组和另 10 组均通过。正文 43 处链接、33 个目标、4 段 JSON 及 18 项专题追溯重查。这里只核教学输入与否决顺序。实局缺证覆盖、服务权限和性能仍须工程验证，未代替同版独审或签收。


## 6　T037 全审退回后重核旧受理键和到场归属

**009 r1 · 10A 作者 /root/samples10/sample_a · T022、T023**　沿用原任务和范围。保留 §1～5 的旧记录及全审原意见（本地存档）。本节为本次修复的作者自查，未改当时的裁决，不代替同版独立复验。

|本版作者件|复验 SHA-256|
|---|---|
|[10A.md](../snapshot/specs/009-history-design-review/10-cross-match/10A.md)|50577529b7649aa2ceee80992bc83395bf5232d096cf1f29c734514a58a3683f|
|[10A.py](../snapshot/specs/009-history-design-review/10-cross-match/10A.py)|fe0eb955cee3dfdc2ee74d1366788b5576ab7b7d9b2cefba896095361b61cdb1|
|[10A-check.py](../snapshot/specs/009-history-design-review/10-cross-match/10A-check.py)|5d16791257023050fda44a1400ae64543e01138fc82f995dbb66a8b4e25d911a|
|[10A-data.json](../snapshot/specs/009-history-design-review/10-cross-match/10A-data.json)|5fd5848178f17d09cd813ccf919c71651d3f0ecbd1d7643a8960fbf7f4725e80|
|[10A-index.py](../snapshot/specs/009-history-design-review/10-cross-match/10A-index.py)|0500ced7d8809b3fbe9cf8ca0aa385cfa87d633ac30cbdcc395cc7817fa4dee5|
|[10A-wire.json](../snapshot/specs/009-history-design-review/10-cross-match/10A-wire.json)|6d5a8e8fc26a8f5a32f695752006c5771962e2a05b59fe90443d317df4e6da03|
|[10A-prefix.csv](../snapshot/specs/009-history-design-review/10-cross-match/10A-prefix.csv)|3e4cde992198d6ac483648d061332ffa9aa66b5a555dc03f9d2a713d5761bfc3|
|[10A-action.csv](../snapshot/specs/009-history-design-review/10-cross-match/10A-action.csv)|91fe0b7d810cb0adea67c360cce7720f862e4a940f0702902a33c9d1a6185447|
|[10A-result.csv](../snapshot/specs/009-history-design-review/10-cross-match/10A-result.csv)|2c70bcdce8960cce0e31fee41bbcc8cf43f438cc082eb5dde023d89c5734d939|

**失败复现。** 在项目根以 python3 -IBS 分别运行 owner-negative.py（本地存档） 和 clock-negative.py（本地存档），追加 old 读取 ed4757359f4d06cf 封存件。两脚本均以 1 退出。前者 21 项中 6 项失败，A 的原键重授叠加退役得到 410，预期 403。其余为 B、C 的同类反例，由对应作者处理。后者在受托输入分列前同步把 c 的到场改成 b 的 1555 秒。增量、独立重建和研究交付均将 c 判为已按期，按期率误为 4/6。

**受理复核。** 10A §4 与 A13。先核当期授权，并在同一服务账按租户、主体、用途、操作、键复核已受理代次和原快照。拒绝不改变旧账。账仅存代次、快照和四个摘要，重读时重算并验证回执，不能提交客户端回执替代。三次检索与一次冻结跨四个范围、五种请求和两种在役状态共 160 项均拒绝为 403 且无载荷。另验受理账失联、损坏、移植、代次类型错、结果漂移、发送前撤权、同代重放与重授换键。未变报文仍逐项核对 5 对样例。

**到场复核。** 10A §3、§4 与 A12、A14。独立登记 task_windows 是本题新增的合成交接条件，b、c 的互斥交接固定在 1749000 游戏毫秒。通用业务须另取同队任务交接和首达点证。资格与选择封存之后才接结果，按同窗身份、前置时界、交接上界、实启归属和到场先后判冲突，外路估时不作下限。c 错取首窗读数时，仍保留 signals.csv 的 c 原引，受限件记 BEFORE_WINDOW 与 1555000。两项结果留空，其他行、两次封存和成员指纹不变，按当前合法来源单独重取 c 后整包恢复。20 组时间例以外还核 1748999 与 1749000 毫秒边界、时段表缺证或错绑、读数格式、重复登记、伪冲突与旧行漂移。A12 清空时刻的原 36 组保留其余可证实绩。若另外代入迟于实启的可调或收报，b、c、d 的独立实启点仍在，归属冲突只隔离本题到场判断。未观察到到场时无冲突项。

**中途失败和修复。** 同批联调在 05:40:12 读到仅调整受理账的中间稿，10A-index.py 的 seat_exercise 仍用 deepcopy 构造同席反例，误删导入导致 NameError。恢复导入并重跑本节各项，A1 同名、同席、缺档及歧义均通过。旧正文不保存在账中。

**同版联调。** 从项目根以 python3 -IBS 执行 10-cross-match 下 10A-index.py、10A-check.py、10AD-check.py、10D-check.py、10F.py、research.py，及上述两条归档反例脚本不带 old，八项均得退出码 0。A1～A14 通过。受理原反例 21 项无失败。错窗试验三路均得采用 4/6、出现 3/5、按期 3/5、条件差 +1/2。另在相同错窗输入下以增量基线分别重算 base、withdraw、recover、late、gap、omit5，与独立全量 A、D 逐件相同。核研究视图只发 BEFORE_WINDOW 与两个空值，不发 raw_ms。

按场景名取 18 组与 10 组局部变体的 build 完整输出，以名称为键组成对象后按 10A 的 sha 取摘要，修前、修后均为 ed7f63d513877c4d3b9afab06ff7e54d38f7f6331c25c1636161c23a01cf5886。重查 10A 正文 44 处本地链接、33 个目标、4 段 JSON 及 18 项专题追溯。结果只覆盖本地教学材料。服务持久账的一致性、防篡改、真实时钟、人员及任务证明、实际撤权和接收方隔离仍需工程验收。


## 7　第七版联审退回后复验上游许可

**009 r1 · 10A 作者 /root/samples10/sample_a · T022、T023**　对应第七版联审（本地存档）、反例说明（本地存档）与复验脚本（本地存档）。保留 §1～6 原记录和 334005486d20386a 版退回结论。此次只修改本轨设计与本自查。

|本版作者件|复验 SHA-256|
|---|---|
|[10A.md](../snapshot/specs/009-history-design-review/10-cross-match/10A.md)|63169a68c8dc7606a55ad608b1f8aadadea4775b30c801b921ec4ac7cab6a294|
|[10A.py](../snapshot/specs/009-history-design-review/10-cross-match/10A.py)|0b29f9306f2c7513ec8ed51127110aa8d5afe793b6ab205f920ec8e8fa64b730|
|[10A-check.py](../snapshot/specs/009-history-design-review/10-cross-match/10A-check.py)|a0a4de1dda35a6f1bf0bf1f450df85dc6de4ea3ef5b5c6ebe1d05f09e3430b70|
|[10A-data.json](../snapshot/specs/009-history-design-review/10-cross-match/10A-data.json)|35c9a70ce111ca3898e8ddbcba98e86a2f4c9a698d545a1a8f9108272f51544b|
|[10A-index.py](../snapshot/specs/009-history-design-review/10-cross-match/10A-index.py)|7588bd5d18f11bad010a449f741fea00382877c40e1ed123f34ef88cb58507cd|
|[10A-wire.json](../snapshot/specs/009-history-design-review/10-cross-match/10A-wire.json)|3da26a2ebe7fb07d4c826742355016699bb0c5d0f91971901b4b635602c47f69|
|[10A-prefix.csv](../snapshot/specs/009-history-design-review/10-cross-match/10A-prefix.csv)|3e4cde992198d6ac483648d061332ffa9aa66b5a555dc03f9d2a713d5761bfc3|
|[10A-action.csv](../snapshot/specs/009-history-design-review/10-cross-match/10A-action.csv)|91fe0b7d810cb0adea67c360cce7720f862e4a940f0702902a33c9d1a6185447|
|[10A-result.csv](../snapshot/specs/009-history-design-review/10-cross-match/10A-result.csv)|2c70bcdce8960cce0e31fee41bbcc8cf43f438cc082eb5dde023d89c5734d939|

**失败记录。** 用 python3 -IBS 运行本轮 owner-negative.py old 复读先前封存版，198 次中 409 有 122 次、403 有 56 次、200 有 20 次。修前在内存替换 s1 为已全撤权的 s2，A 首次检索错误地给 200。修复中的一次联调在首份基线应为 200 处中断，后续同路径重试及最终复核均完成，未据该次中断推断原因。另实测两项遗漏。第一，单独将已签发的研究许可缩到前缀时，旧检索与冻结键分别在原上下文和新上下文被错拒，四次均为 403。第二，将 C5 原凭据的代次改为布尔真，用 recover 重取时被覆盖成 7，未识别无效原凭据。

**修订和兼容。** 10A §3 把来源模板与本次签发分表。查 s1 或 s5 时分别要求代 1 或代 5，新代 7、8、9 各自单独签发。按请求读域核对必要许可、身份和代次。完整观察另外据登记核该题所需的扫描票或独立点证票。资格不查这些后轨票。共享 upstream_ok 只核许可，实际取数逐段复核。完整包包括全部复用在交回前仍须复验。§4 用前缀读域绑定检索和资格，旧示例选择摘要 28e8af14 和游标 3d952f59、cd5df9eb 变为 eb3b1095、ac389ce8、8d77e4e1。须从新首页取齐，不能沿用旧版游标。其余现行设计件未发现旧三项值。历史复审留存旧版。

**作者实测。** A15 在五种签发中，分别改动来源模板和本次实际许可。190 组无效授权均拒绝，首读、旧键及叠加退役错版都只给 403，账未变。另 160 次同代保留所需前缀权的重试与原应答完全相同。另取三页检索和冻结各自使用前缀单权的来源或研究登记，在旧、新上下文共核 16 次，均与同版报文一致。A16 对基线、撤证、重授的 q1、q2、q8 分别模拟资料方实际拒绝，九次完整研究都停止。q1 被拒时冻结同样停止，q2 或 q8 被拒不影响资格。发送前撤权不受理，whatif 全部复用在返回前撤权也被阻止。A17 对 28 组演练逐一撤换额外票的授权信息。代次布尔真不再能被重授覆盖。无需完整 C5 的迟可动、迟收报及撤证，仍可按独立合法依据重算。撤回该票不妨碍前缀及其他局获准的单窗读取。另验资料方抛出拒绝或回执代次类型错。

**联合复算。** 从项目根以 python3 -IBS 分别运行 10-cross-match 下的 10A-index.py、10A-check.py、10AD-check.py、10D-check.py、10F.py、10EF-check.py、research.py、receipts.py，以及本轮 owner-negative.py、ed4757359f4d06cf 下两项旧反例脚本，均不带 old，十一项退出码均为 0。本轮原反例 198 次均为 403。按反例说明单独核 A 检索、D 效果，两项也均为 403。组内另验 540 次授权优先、10 次仅有前缀、15 次实际拒绝，账未改变。未将这些组内演算计入 A15～A17。

28 组完整研究输出合并摘要仍为 ed7f63d513877c4d3b9afab06ff7e54d38f7f6331c25c1636161c23a01cf5886，与 §6 一致。另核本版五对报文、正文 47 处链接及 33 个目标、4 段 JSON 和 18 项专题追溯。上述结果仅证明合成登记和受控内存演算。实际资料方授权、签名、防篡改、并发撤权、事务和真实下游使用尚待工程验证。本次作者自查不代替独立复验。


## 8　第八版退回后逐件复验同席记录与旧回执

**009 r1 · 10A 作者 /root/samples10/sample_a · T022、T023**　对应第八版专业意见（本地存档）、复现说明（本地存档）和复现脚本（本地存档）。§1～7 原样保留。本节是退回后的作者自查。

|本版作者件|复验 SHA-256|
|---|---|
|[10A.md](../snapshot/specs/009-history-design-review/10-cross-match/10A.md)|8d43d57e427e77e11e3f3e69f8893c1d495e620bde8fd76905b7835dcffa527b|
|[10A.py](../snapshot/specs/009-history-design-review/10-cross-match/10A.py)|f0eda4d1c2fe3bf6073835c1e42cb5c723d0d97e1325770a58b8a916464e0b2f|
|[10A-check.py](../snapshot/specs/009-history-design-review/10-cross-match/10A-check.py)|0cd1629c7be4769a156f377d57790e46670c7446a474f275d0ccf6e1b747558a|
|[10A-data.json](../snapshot/specs/009-history-design-review/10-cross-match/10A-data.json)|4210e4a3ee89723dc660d39779e2f14535599d53228f3ccf4cacdde929fe48c7|
|[10A-index.py](../snapshot/specs/009-history-design-review/10-cross-match/10A-index.py)|cff411e56bf73e2596acde50d6ba8ffe65da64f70db9982e1e8b88990e9a3cfe|
|[10A-wire.json](../snapshot/specs/009-history-design-review/10-cross-match/10A-wire.json)|3da26a2ebe7fb07d4c826742355016699bb0c5d0f91971901b4b635602c47f69|
|[10A-prefix.csv](../snapshot/specs/009-history-design-review/10-cross-match/10A-prefix.csv)|3e4cde992198d6ac483648d061332ffa9aa66b5a555dc03f9d2a713d5761bfc3|
|[10A-action.csv](../snapshot/specs/009-history-design-review/10-cross-match/10A-action.csv)|91fe0b7d810cb0adea67c360cce7720f862e4a940f0702902a33c9d1a6185447|
|[10A-result.csv](../snapshot/specs/009-history-design-review/10-cross-match/10A-result.csv)|2c70bcdce8960cce0e31fee41bbcc8cf43f438cc082eb5dde023d89c5734d939|

**原错。** 运行 owner-negative.py old 复读 6ec09878b02cabe4 封存版。V05 同号且目标相反，两种行序均给 200，条件差却从 +1/6 改成 +2/3。原程序对有窗局跳过同席摘要比较，又以第一条 p1 记录决定目标。副本目标、偏移、耗时和内容版本未全数绑定。异号副本值即使同首窗明细冲突，仍有机会沿用原观察。

**中途失败。** 仅补原件核对后，同键冻结遇合法改件仍报 409。随后组内把注入位置移到单次读取与写账之间，检索及冻结共 8 次误发 200。于是用临时账内的当次来源修订在提交前核回当前清单。进一步移到检索返回与资格计算之间，第一次测试替身错误调用自身导致递归，改为调用原函数后证实合法单改 bytes_tag 仍报 409。最终对已通过新前缀核验的合法替换给 410，对源冲突给 409，拒绝不占键、不改账。

**处置与独立输入。** 10A §2～4、§6。直接从未改写的 intake.csv 取得九份 p1 主件的单行数组摘要，固定主件号和基准修订。A18 逐一比原件，不按首行、字母顺序或副本数选主件。按授权范围核重号、上下文、同席与同窗实际有值的字段，缺证不补值。只有当前 p1 原件清单与基准不同时才增该局 evidence_digest。冻结资格前逐份核首窗明细，采用测试替换前的受托事实。首窗逻辑不得覆盖 c 的独立目标。旧行复用重新核对当前主件、目标和逐份摘要。

**实测。** A18 增加编号早于 V05 的一致副本，七窗与指纹均不变，冻结摘要改变。交换顺序结果一致。核验同号、跨局重号、异号目标冲突、偏移或耗时冲突、主件摘要缺失而副本单独写错、两份一致却同明细不合、整体改目标后旧行全复用、V01 与 q1 不合、V01b 对手视角、omit5 不可见局和第二窗独立性。A19 在三页检索和一次冻结读完后注入矛盾或合法改件，分别以空账和原账重验，共 16 项。另在资格前注入 4 项。同键合法替换 4 项退役，新键旧选择值冲突。各项均按预期处理。

**同版复算。** 从项目根用 python3 -IBS 执行 10-cross-match 下 10A-index.py、10A-check.py、10AD-check.py、10D-check.py、10F.py、10EF-check.py、research.py、receipts.py 和 334005486d20386a、6ec09878b02cabe4 两个 owner-negative.py，均不带 old。十项退出码均为 0。第八版两种行序均 409 且无正文，上一版撤权 198 次仍为 403。组内四口核 96 项冲突及 4 项旧件停用，通过同席重排和无权对照。组内试验不计入本轨 A18、A19。

原 28 组完整研究输出合并摘要仍为 ed7f63d513877c4d3b9afab06ff7e54d38f7f6331c25c1636161c23a01cf5886，五对检索及冻结报文不变。正文 50 处链接、33 个目标、4 段 JSON 和 18 项专题追溯均复核。只验证合成教学材料和内存注入。真实来源身份裁决、读写事务与跨服务撤回仍待工程验证，未替代同版独立复审。


## 9　第九版退回后复验时值缺证、资格和独立到场

**009 r1 · 10A 作者 /root/samples10/sample_a · T022、T023**　对应专业复验（本地存档）、原件复现（本地存档）和第九版反例脚本（本地存档）。保留 §1～8 全部历史及 38dc2b86f7865505 版退回记录。

|本版作者件|复验 SHA-256|
|---|---|
|[10A.md](../snapshot/specs/009-history-design-review/10-cross-match/10A.md)|73a7a90e95296f817788f949b36307efa8aa16d7e12d8cb74372a79d2dac8466|
|[10A.py](../snapshot/specs/009-history-design-review/10-cross-match/10A.py)|43ad2bd2c3a927f89fe43171a2d8536fe3205ce06f51338e6cabfdba1c717b4b|
|[10A-check.py](../snapshot/specs/009-history-design-review/10-cross-match/10A-check.py)|d02677418833d9c0eda6e1509e118ea67a111a4ea72b084daa456a39e79f946c|
|[10A-data.json](../snapshot/specs/009-history-design-review/10-cross-match/10A-data.json)|4210e4a3ee89723dc660d39779e2f14535599d53228f3ccf4cacdde929fe48c7|
|[10A-index.py](../snapshot/specs/009-history-design-review/10-cross-match/10A-index.py)|6bd80945e21b9236f3431e7b5b7c7a79970252cd5a0be3353ced665a9d717658|
|[10A-wire.json](../snapshot/specs/009-history-design-review/10-cross-match/10A-wire.json)|3da26a2ebe7fb07d4c826742355016699bb0c5d0f91971901b4b635602c47f69|
|[10A-prefix.csv](../snapshot/specs/009-history-design-review/10-cross-match/10A-prefix.csv)|3e4cde992198d6ac483648d061332ffa9aa66b5a555dc03f9d2a713d5761bfc3|
|[10A-action.csv](../snapshot/specs/009-history-design-review/10-cross-match/10A-action.csv)|91fe0b7d810cb0adea67c360cce7720f862e4a940f0702902a33c9d1a6185447|
|[10A-result.csv](../snapshot/specs/009-history-design-review/10-cross-match/10A-result.csv)|2c70bcdce8960cce0e31fee41bbcc8cf43f438cc082eb5dde023d89c5734d939|

**原错实测。** 从 009 目录执行 python3 -IBS reviews/10/38dc2b86f7865505/owner-negative.py old only ad。逐窗移除外路耗时，另叠加已阻或缺可调，共 18 次错误返回 409。对照 18 次返回 200。把 b～g 逐一改为前缀与任务登记都缺截止时，b、c、d、f、g 在已证到场与空截止比较处抛 TypeError，e 本身缺到场，能保留 1510000 的实启。

**处理中发现的错误。** 复用判期亦有同样的空值比较。初稿仅核原件清单，单读结束而未入账时把 f 的耗时改为空或 41，已计算的冻结仍会发出。补上逐窗前缀修订后，再仅在三次读目录和原件的中间一次清空 f 耗时，build 与 qualify 均误签六窗，首尾相同不能识别实际收到的异版。现逐一核对五元键与实际前缀列，发现漂移立即按 PREFIX_DRIFT 拒收。另直接测得 f.travel=0 在内部记 INVALID 时，冻结曾误回客户端参数错 422。修正后有权请求遇非法来源统一 409，客户端参数错误仍 422。

**修订。** 见 10A §3～4。前缀 deadline 是按期判据，任务登记截止只用于验证正目标，不代填。两项都有值且矛盾时拒收，缺任一项时正目标待核。已证无任务或阻断优先。题内交接在开局后、外路有非零距离，D 和 T 有值时均为正整数。收报、可调、实启和到场等时点允许 0。已知最晚实启早于开局、已有前置时点超过最晚实启、或耗时缺证而已有前置不早于截止，均可独立否决。其余缺证不计入采用或条件结果。截止缺失时保留有权且归属成立的实启和到场，撤按期及到场差。

**作者探针。** A20 在 b～g 各自核四项前缀时值的 16 种空缺组合，交叉任务登记截止有无和路径开通或阻断，共 384 组。再逐一移除单个时值共 24 项，核版本只影响本窗、单窗重取等于全量、全复用及重组不能混入旧行。另验目标否决、截止冲突、非法类型、非正数、零时点、负最晚值及未知耗时下的边界。A21 对 build 与 qualify 分别注入只在中间一次出现的改件，均在第二次读时拒收。核旧冻结键、交回前改件、原账和空账。缺时改件 410，互斥或非法来源 409，非法请求 422，均不改原受理记录。无关的检索索引仍可读。前缀版号只供受托目录使用，正常公开报文不增加字段。

**同版复验。** 先以 python3 -IBS 分别执行 10-cross-match 下 10A-index.py、10A-check.py、10AD-check.py、10D-check.py、10F.py、10EF-check.py、research.py、receipts.py。再从 009 目录执行 python3 -IBS reviews/10/38dc2b86f7865505/owner-negative.py only ad。九项均退出 0。专题原反例的 36 组均为 200 PARTIAL。f 六种改动仍得差 +2/3。六窗双缺截止均无异常，f 的已证实启 1540000、到场 1558000 保持，按期未知。其余组的联验不计作 A20、A21 作者探针。

现有 28 组研究输出合并摘要仍为 ed7f63d513877c4d3b9afab06ff7e54d38f7f6331c25c1636161c23a01cf5886。复核 5 对报文、50 处正文链接、33 个目标、4 段 JSON 和 18 项专题追溯。演算由资料提供方顺读本地授权投影构造前缀版本索引，未验证生产环境的索引效率、服务事务或撤权时延。本节只记作者复算，独立复审另计。

## 10　T035 第十版退回后的 T022、T023 原件修订自查

**退回与复现。** 从 009 目录执行 python3 -IBS reviews/10/95ebe078b2e4961e/owner-negative.py old，核对专业复验（本地存档）与主会话反例（本地存档）。先清 c 收报再把目标改为 unknown，另先清 f 前缀截止再撤登记截止。原包两组均输出 True 200 True。原件已经改变，受托包和旧回执完全相同，账没有改动。修后同一命令去掉 old，两组均为 False 410 True。判定和统计保留，原件版本改变，旧键停供，原账保留。

**处理中的失败。** 首轮 revisions_equal 重算 freeze 时误含 freeze 自身，合法基线也遭拒。先排除自引用，再更新 10A-wire.json 的冻结示例。A18 旧目标与现目标相反时，初稿版本判断遮住内容冲突，已恢复先核事实。A24 替身误递归，改用保留的原函数重试。联验另发现，复用 a 的两个后段版号只核长度可接受全零，缺失任务登记与只留空起点可得到相同观察，末次比版也未察觉。现复用 a 按当前阶段另验 q2、点证及 q8。仅在实际有到场点时，核本窗任务归属的授权差异。旧 10F.py 的 blind_order 假定复用 a 不再校 q8，原断言失败，已同步 F 作者，组间复验另计。

**范围与方法。** 见 10A §4。只绑定受权窗口的五元组、原字段串、任务来源及实授分轨回执。合法前导零保留，缺字段不等于 null。source_revision 对照目录、资格实读和冻结，refs 中四项修订按资格、选择、结果三段进入摘要。账中不用正文。检索仅读目录，不取这些版号。额外视角、被撤的 f、错键的其他窗端点和未读到场的任务登记不得通过摘要成为依赖。旧件不可事后用新版本回填。

**复验。** 从 10-cross-match 分别执行 python3 -IBS 10A-index.py 和 python3 -IBS 10A-check.py，均退出 0。A22 的 58 组同值换件均核相应阶段变版、旧行拒绝及单窗修复与全算相同。A23 分别在资格前缀、目标登记、行动、到场的首、中、末读注入换件，12 次均拒绝，又核 q1 路况登记及 q2 缺列与显式空值。A24 把换件限制在 qualify 调用期间，前后恢复，初读和原账均拒发。另核检索无预读、持久换件、新键和撤权优先。A25 将五种缺项与错键逐一用于六个有到场点的窗口，共 30 次，均不改选择，e 无到场不受影响。a 两项全零伪版在复用与重组时均被拒。

受托 28 包逐一核 roster、build、compose 与 revisions_equal，组合摘要为 177bb4eb8f3413de778e43d3a58e1d58f0065db206e92d5cd7f6be03cc9d64ff。复核 5 对报文、50 处链接、33 个目标、4 段 JSON、18 项追溯。正常成员指纹不变。仅为作者离线验证，未验证真实权限服务、并发存储或生产性能。中间版 10AD-check 的结果不作当前独审结论。

|当前作者件|SHA-256|
|---|---|
|[10A.md](../snapshot/specs/009-history-design-review/10-cross-match/10A.md)|a10b98b7b823d88e8b3058a56a26269c6cd33cd296551b142f15c2a82b34d4e1|
|[10A.py](../snapshot/specs/009-history-design-review/10-cross-match/10A.py)|cf7c4cd0251be740dd4441891b14e6eb1fab9633c2f1d2c5fee7c999b3d48100|
|[10A-check.py](../snapshot/specs/009-history-design-review/10-cross-match/10A-check.py)|cdd43edb82e23d7624b29e43e1586e3764968bd0983e2871cfe79d0218aae466|
|[10A-data.json](../snapshot/specs/009-history-design-review/10-cross-match/10A-data.json)|4210e4a3ee89723dc660d39779e2f14535599d53228f3ccf4cacdde929fe48c7|
|[10A-index.py](../snapshot/specs/009-history-design-review/10-cross-match/10A-index.py)|f1f3f05edcbcfcfe6e5271f4d83d075dc87aa84b6c04e9c2d03b33457eae2dce|
|[10A-wire.json](../snapshot/specs/009-history-design-review/10-cross-match/10A-wire.json)|34501db40aab309312d89d79518f8c88f92d0f5215ed6e6db1b46c0463ac8ffd|
|[10A-prefix.csv](../snapshot/specs/009-history-design-review/10-cross-match/10A-prefix.csv)|3e4cde992198d6ac483648d061332ffa9aa66b5a555dc03f9d2a713d5761bfc3|
|[10A-action.csv](../snapshot/specs/009-history-design-review/10-cross-match/10A-action.csv)|91fe0b7d810cb0adea67c360cce7720f862e4a940f0702902a33c9d1a6185447|
|[10A-result.csv](../snapshot/specs/009-history-design-review/10-cross-match/10A-result.csv)|2c70bcdce8960cce0e31fee41bbcc8cf43f438cc082eb5dde023d89c5734d939|

**复用联调追验。** F 作者更新读序探针后，从 10-cross-match 执行 python3 -IBS 10F.py 退出 0。上表九件逐一重核摘要一致。

## 11　T035 第十一版退回后的 T022、T023 跨窗归属与选择自查

**原件与失败。** 第十一版封存 10a2c68f5e04de94。按专业复验（本地存档）与主会话试验（本地存档），从 009 目录运行 python3 -IBS reviews/10/10a2c68f5e04de94/owner-negative.py old。b 已用 m2 与 m2r，c 再用其中任一，分别配 outer、short、unknown。旧 A 六次均交付，研究口近路或未知四次 200 入账，另两次在后序才拒。c 改回本窗 m3 但路线未知时，旧件采用 3/6、差 +2/3。d 仅改路线未知时，旧件采用 3/6、出现 2/5、按期 3/6、差 −1/6。

**追查与修订。** 见 10A §3。按当前受权登记逐窗核订单、可达父链和唯一决定，先归根再统计执行。全批、重用和单点在读任何结果前都需证明同局同决策主体同席无跨窗复用。无权仍先拒。以本题 m2r 固定直指 m2 为默认，额外父链按实际用到的映射加入行动版本。清空的教学覆盖不再认领订单，原材料版本仍保留。盲序内分别重核有权资格及行动引用，不容许跨窗借位。实际启动在及时区间内而路线未明时，即使全窗扫描也不能反推非外路。

**本轮补正。** 初版只改选择规则而行动版本比较仍按旧形状，出现 CHOICE_DRIFT，已按行动提供方实际取得的当前列、变体与父链校验。交叉复现还发现 c 借 b 的行动引用、填上并无原件的发令与受理时刻仍能重组。现已比对完整行动字段，另核前缀和目标原引。新增 m1 → m100 后，旧包末核原先先报 ORDER_BINDING，混淆合法改版与矛盾。修后先返回版本不同，受托方重建当前包再判。进一步核行动本身的归属，原演算依赖到场审计发现异窗，缺到场时未必能发现。现独立按 V1 行动界标记 OUTSIDE_TASK，保留原始实启，先于到场封存，缺实启时不添该字段。

**实测。** 在 10-cross-match 用 python3 -IBS 逐个执行 10A-index.py、10A-check.py 和 10F.py，均退出 0。从 009 目录执行原反例命令去掉 old，退出 0。六次冲突均 409、未入账、A 拒签。独立 m3 的三条路线分别给是、否、未知。c 路线未知时采用 3/5、差 +1/2，晚到仍可判。d 压线实启但路线未知时，采用 3/5、出现 2/4、按期 3/6、差 0。

- A26 封锁结果索引、原表、q8、结果计算与旧结果行入口。两道命令、三种路线各自交叉、实启有无、资格三态共 108 组，另核 72 次同域单点，均在结果前拒冲突。异局同根保留。无令的有效覆盖不构造冲突。
- A27 六种实启时点或缺失、三种路线、三种扫描状态、令号有无共 108 组。另查 c 的独立到场，不用到场给采用补值。
- A28 核父链格式、环、失登、多根、已知改令、固定别名、跨窗多跳及同根换链。A29 核赛程与身份删改、同域索引仅取命令、撤 FG-05、十种伪造复用。A30 核 24 种引用、时点与覆盖错误，并仅在行动封存后换件，均在开启结果前拒收。
- A31 核七个任务起点、b 与 c 的交接两侧、缺到场、独立结果登记变化、漏标和误标、资格窗放宽。另直接用受托 A 调 D.evaluate，c 1513、b 1749、e 1 秒各自原值保留并标越界，执行均为 4/4。c 1749、d 1509 仍属各自任务，未及时采用，执行均为 5/5。

原 28 包逐一核 roster、build、compose、revisions_equal，合并摘要仍为 177bb4eb8f3413de778e43d3a58e1d58f0065db206e92d5cd7f6be03cc9d64ff。5 对报文、50 处链接、33 个目标、4 段 JSON 与 18 项追溯复核。单点演算仅示范受托方以本地投影索引核命令归属，不证明真实权限系统及并发一致性，亦不替代独立验收。

|当前作者件|SHA-256|
|---|---|
|[10A.md](../snapshot/specs/009-history-design-review/10-cross-match/10A.md)|e34150986cf4d837ad19dd2f97c096e3267cf2c951f614566b483f483aa0ce19|
|[10A.py](../snapshot/specs/009-history-design-review/10-cross-match/10A.py)|f5539af7dd1c32b8ce9b556cb524fde702496dff550d05f57562a905395dcfb2|
|[10A-check.py](../snapshot/specs/009-history-design-review/10-cross-match/10A-check.py)|e80a5b6c0aef8ee25b0adf80047e1f4883a129e94d78c440ea05439e09fa943f|
|[10A-data.json](../snapshot/specs/009-history-design-review/10-cross-match/10A-data.json)|4210e4a3ee89723dc660d39779e2f14535599d53228f3ccf4cacdde929fe48c7|
|[10A-index.py](../snapshot/specs/009-history-design-review/10-cross-match/10A-index.py)|f1f3f05edcbcfcfe6e5271f4d83d075dc87aa84b6c04e9c2d03b33457eae2dce|
|[10A-wire.json](../snapshot/specs/009-history-design-review/10-cross-match/10A-wire.json)|34501db40aab309312d89d79518f8c88f92d0f5215ed6e6db1b46c0463ac8ffd|
|[10A-prefix.csv](../snapshot/specs/009-history-design-review/10-cross-match/10A-prefix.csv)|3e4cde992198d6ac483648d061332ffa9aa66b5a555dc03f9d2a713d5761bfc3|
|[10A-action.csv](../snapshot/specs/009-history-design-review/10-cross-match/10A-action.csv)|91fe0b7d810cb0adea67c360cce7720f862e4a940f0702902a33c9d1a6185447|
|[10A-result.csv](../snapshot/specs/009-history-design-review/10-cross-match/10A-result.csv)|2c70bcdce8960cce0e31fee41bbcc8cf43f438cc082eb5dde023d89c5734d939|

## 12　T035 第十三版退回后的 T022、T023 读取次序自查

**归档与复现。** 对照专业复验（本地存档）和主会话反例（本地存档），从 009 目录执行 python3 -IBS reviews/10/29a9fe3c26edd696/owner-negative.py old。资格冻结后或选择封存后把 c 目标改为 no，旧全量及研究四次都打开结果表、q8 和七窗后才拒收。封存选择后分别改 C5 完整性、q1 送达和 q2 覆盖下界，旧 A 全量三次仍签成功，研究分别给 410、409、409，均已读取结果。上述十次没有写入新账。

**修订与边界。** 见 10A §3。冻结之后先验可见原件、目标和前缀原件版本、实际试算参数、协议与 q1。选择封存后再从该层核起，复查实际行动、授权范围与父链、实启边界、q2、点证和适用的 C5，全部相符才允许打开任一结果索引或旧结果行。结果接入后重验各层及当前 q8，推演在独立分支比较。revisions_equal 只接受有权的完整包，先核必需字段与摘要外形，再逐层读取。首次比对与旧件不同，允许在实际访问范围内另核当前版。已认可的早层在该次复核中变化时，拒发，不把同一流程中的冲突当作普通改版自动重开。失权优先拒绝，不扩大范围。

**处理中保留的失败。** 初稿交接前只验证存在 choice_digest 和 observed_digest，结果列完备性检查偏晚。现先查必要键与摘要格式，不提取后层数值。另一处是首次行动比对不符时，未排除同一次读取中较早材料也有漂移。现已先回核早层。A33 初写把测试变更施在 runpy 返回的旧字典上，真正被测副本未变，误报提前读行动，现改到实际供数环境。m1 改根时初始预期只含版本码，独立核根首先返回 ORDER_BINDING，已按直接原因断言。首次取行动便已返回新值时，旧件核验正确返回 False，未重现目标中的中途换件。现保留首读原值、从第二次起改件，确认在读取结果前停发。

**同版实测。** 从 10-cross-match 分别运行 python3 -IBS 10A-index.py、python3 -IBS 10A-check.py，均退出 0。再从 009 根运行 python3 -IBS reviews/10/29a9fe3c26edd696/owner-negative.py。五次全量分别为 PREFIX_DRIFT、PREFIX_DRIFT、CHOICE_DRIFT、VERSION_CONFLICT、VERSION_CONFLICT，五次研究均为 409。十次结果入口记录均为空，账本记录均为 0。

- A32 逐次核实际 transfer 的单项权限与阶段。资格、全量、a 单点、全复用、受托复验、c 单点分别调用 2、9、9、8、8、0 次。七个缺关键字段或摘要的外壳在取数前被挡。
- A33 共 82 项。资格冻结、首次读取行动、选择封存和交出观察前分别变更目录、目标、前缀与动作行、协议、授权、父链、实启界或 09 实际回执。包含新取、全复用、单点与受托复验，且阻断结果索引、q8 及缓存结果调用。仅修改未用破口记录时，观察包不变。
- A34 单独核 late、lateReceipt、surveyGap、once、outcomeGap、whatif 六种参数变化与恢复。whatif 只改推演，观察摘要保持原值。

28 组原样包合并摘要 177bb4eb8f3413de778e43d3a58e1d58f0065db206e92d5cd7f6be03cc9d64ff。复核 5 对报文、4 段 JSON、51 处链接、33 个目标和 18 项追溯。组内 10AD-check、主会话 last-check 和外层独审不计入这里的作者探针。离线逐次读与校核不能证明生产服务间的原子一致性，不涉及实际部署。

|当前作者件|SHA-256|
|---|---|
|[10A.md](../snapshot/specs/009-history-design-review/10-cross-match/10A.md)|6c0583b3e4ced402412d346c79fa1440218fe4e442262749909edcc3c61c146a|
|[10A.py](../snapshot/specs/009-history-design-review/10-cross-match/10A.py)|e35c3f90ff76fe72872453e9265ea17952368fa625a0f7906bcdbd00ad7a6002|
|[10A-check.py](../snapshot/specs/009-history-design-review/10-cross-match/10A-check.py)|82c2cbd8cccdefa2c50361eb303666357e0adee5ecfa19e7b6251c52257ae4b1|
|[10A-data.json](../snapshot/specs/009-history-design-review/10-cross-match/10A-data.json)|4210e4a3ee89723dc660d39779e2f14535599d53228f3ccf4cacdde929fe48c7|
|[10A-index.py](../snapshot/specs/009-history-design-review/10-cross-match/10A-index.py)|f1f3f05edcbcfcfe6e5271f4d83d075dc87aa84b6c04e9c2d03b33457eae2dce|
|[10A-wire.json](../snapshot/specs/009-history-design-review/10-cross-match/10A-wire.json)|34501db40aab309312d89d79518f8c88f92d0f5215ed6e6db1b46c0463ac8ffd|
|[10A-prefix.csv](../snapshot/specs/009-history-design-review/10-cross-match/10A-prefix.csv)|3e4cde992198d6ac483648d061332ffa9aa66b5a555dc03f9d2a713d5761bfc3|
|[10A-action.csv](../snapshot/specs/009-history-design-review/10-cross-match/10A-action.csv)|91fe0b7d810cb0adea67c360cce7720f862e4a940f0702902a33c9d1a6185447|
|[10A-result.csv](../snapshot/specs/009-history-design-review/10-cross-match/10A-result.csv)|2c70bcdce8960cce0e31fee41bbcc8cf43f438cc082eb5dde023d89c5734d939|

## 13　T035 第十七版退回后的 T022、T023 研究时效自查

**作者与依据。** /root/samples10/sample_a，009 r1，第十八版 A。核对第十七版专业意见（本地存档）、主会话回查（本地存档）、[研究契约](../snapshot/specs/009-history-design-review/10-cross-match/contract.md)、[修订稿 §4](../snapshot/specs/009-history-design-review/10-cross-match/10A.md)及原需求 F04.01.a/b、I6.01.a/b、F17.01.b、F17.02.a。T022 负责协议与教学演算，T023 留自查与复验。A 的其他义务沿本记录 §1～12 保留。监测时钟问题属于 E，未纳入 A 的结论。

**原错实测。** 核实归档 cc11eae057969681 的 10A-index.py 与修前文件同为 f1f3f05e… 后，按 10A-wire.json 的 base1、base2、af 重放。首次处理用空账，重取用已有四项成功记录的同一账。让 _response 先制好表，再改一项研究状态并持续到本次结束，随后以同一状态直接重取。下表核对两次处理与受理账，不用下游结论代替判定。

|研究方变化|旧版交回与紧接重取|本版两次预期与实际|
|---|---|---|
|Ferry-1 已退役|6 次交回 200，重取 410|6 组均 410|
|仍有原快照，水位 1 变 2|6 次交回 200，重取 409|6 组均 409|
|定位只剩另一快照|6 次交回 200，重取 403|6 组均 403|

旧版首次请求 9 次均新增错误记录。修订后 18 项拒绝的 snapshot、data 均为空，首次未占键，已有受理未改。修复前后的单项复验采用同一内存读取点。中途一次命令误把 here-document 的结束符当作 Python 名称，打印统计后报 NameError，已纠正并完整重跑，未把该次命令作成功依据。

**修复与再发现。** 首次双空在选样前绑定到实际对象。研究状态在入口、名单读出后、制表后及末次复核后按同一规则判定，包含未成功答复的交回。提交仅比较并写入本键。初修只把首末试算参数相比较。将 late 的 free_ms、lateReceipt 的 receipt_ms 各加 1 毫秒，或把 surveyGap 的 f.survey 改为真，仅在 qualify 调用内替换并立即恢复，三个新申请仍发 200 且 freeze 已变。现由实际资格末核用原有 refs.prefix_override、survey 和当次 q1 制作本次 N20 的内部确认单，核对已获准的修订单和协议，结束后释放。三种瞬时变化均返回 410，未增加 q1 读取。后轨和拟启不构成资格输入。

**同版演算。** 在 10-cross-match 执行 python3 -IBS 10A-index.py 与 python3 -IBS 10A-check.py 均退出 0。取初始十份资料，两份 FG-01 同局归一得九局，页长四分成 4、4、1。第二页为 FG-05～08。冻结剔除 FG-07 的构建、FG-08 的目标待核及 FG-09 的时间摘要，六局再加 FG-02 独立第二窗，共七窗，回 PARTIAL。核原三页、冻结及撤权后旧页五对报文。仅保留前缀且同代时仍能复取同一回执。

- A1～34 全量回归，含 125 次点读对照、384 项时间组合及 82 个交接时点。A35 对四条原题请求、首次和重取、四个状态时点与五种变化做 160 项，含上述 18 项。核过停止交回和恢复后按当前登记重读。
- A36 同期工作提交或移走其他研究键、本键已由另一工作受理或原键失联，共 19 项。另在不成功的答复交回前改变状态 5 次。均保留本次操作以外的实际账况。
- A37 共 36 项。试算改变与恢复、只改无关后轨、当前资料方确认换件、修订单暂不可得和另一个事实版变化均逐项判定。已获权而确认暂缺回 503，未占新键。A38 取全部 18 项登记的全页及冻结初读与重取，每页零次 q1，每次冻结两次 q1，另核 8 件协议差分。
- [追溯表](../snapshot/specs/009-history-design-review/10-cross-match/trace.csv) 18 项均有 T022、正文及原编号。4 段 JSON 可解析，52 处相对链接的 33 个目标均存在。按场景名映射 28 份完整观察包求规范摘要，仍为 177bb4eb8f3413de778e43d3a58e1d58f0065db206e92d5cd7f6be03cc9d64ff。仅下表中前四件与第十七版不同。九件按文件名升序拼接原字节求 SHA-256 为 364a2c535ce5e66a1d9fd5f66951b095f9204064b462cca739ce752138eddec8。

**缺口与交接。** 仅由本地合成登记演练真实资料方应承诺的版本条件。本次所有登记均含 FG-01，不外推到其他研究。未验证真实签发、跨服务原子提交、客户已取副本的撤回或多进程时序。交接给正式资料方时须验证条件确认、停发和重试。未计入 10AD 组验、独审、下游或用户验收。未改原始数据、其他册或审批。

|本轮锁定作者件|SHA-256|
|---|---|
|[10A.md](../snapshot/specs/009-history-design-review/10-cross-match/10A.md)|496eeaeafe6ddfaf9e6ec7bd6f4ab90bb3762addcdd5de4d4acd2794c61413d5|
|[10A.py](../snapshot/specs/009-history-design-review/10-cross-match/10A.py)|e908ddbd15d92a535ea75c2241d72f3ce7dadabf4d148a101e173e02eadafdcf|
|[10A-check.py](../snapshot/specs/009-history-design-review/10-cross-match/10A-check.py)|1ade291010317650c8fd7ec3a32dc38f5bbddeaef894ea7d1fc46c9c766f50d1|
|[10A-index.py](../snapshot/specs/009-history-design-review/10-cross-match/10A-index.py)|805bc2f02efe0bb732ef76a6a16b1254877280086075de3e034a5d21bd38a37b|
|[10A-data.json](../snapshot/specs/009-history-design-review/10-cross-match/10A-data.json)|4210e4a3ee89723dc660d39779e2f14535599d53228f3ccf4cacdde929fe48c7|
|[10A-wire.json](../snapshot/specs/009-history-design-review/10-cross-match/10A-wire.json)|34501db40aab309312d89d79518f8c88f92d0f5215ed6e6db1b46c0463ac8ffd|
|[10A-prefix.csv](../snapshot/specs/009-history-design-review/10-cross-match/10A-prefix.csv)|3e4cde992198d6ac483648d061332ffa9aa66b5a555dc03f9d2a713d5761bfc3|
|[10A-action.csv](../snapshot/specs/009-history-design-review/10-cross-match/10A-action.csv)|91fe0b7d810cb0adea67c360cce7720f862e4a940f0702902a33c9d1a6185447|
|[10A-result.csv](../snapshot/specs/009-history-design-review/10-cross-match/10A-result.csv)|2c70bcdce8960cce0e31fee41bbcc8cf43f438cc082eb5dde023d89c5734d939|

## 14　T035 第十八版退回后的 T022、T023 协议修订自查

**责任与依据。** 009 r1，第十九版 A，作者 /root/samples10/sample_a。按专业原判（本地存档）、主会话回查（本地存档）、[N19、N20 原义](../snapshot/docs/architecture/entities/06-knowledge.md#e-n19)及[交回约定](../snapshot/specs/009-history-design-review/10-cross-match/exchange.md)复核。保留本记录前十三节。T022 修订 [10A §1、§4、§6](../snapshot/specs/009-history-design-review/10-cross-match/10A.md) 和配套演算，T023 复核 US19 的检索、可比与原局计数，US25 的样本、反例和撤证，009 FR-003、007、008 与 SC-002、003。未改任务表或其他册。

**旧版失败。** 第十八版对照同一个可变登记两次，能挡中途变化，却没有独立证明登记属于 V1。修前在 A 的本地教学登记逐项改 rev、tick_ms、inclusive、purpose、adopt、outcome。检索仅修订变化回 409，冻结六次均 409。六种原地改动均仍能从 build 取得标为 V1 的包，七个窗口未变，协议摘要已变。旧 D 发票均成功，效果、研究新键各六次 200，旧键各六次 410。另在加载时只改 rev 为 V2，检索三页和冻结竟均 200。首次复制当前表同样会误收异版。

**自设反例。** FG-03 的 d 实启 1,518,000，正好等于最晚启动，实到 1,560,000，正好等于截止，均为游戏毫秒。原条件允许等时，采用与到场均真。两个严格小于式均为假，继续发同一 V1 结论会掩盖改变。更小的改动是把布尔 true 写为整数 1，程序常规相等判断仍相等，登记类型已经不符。把 stratum 数组换成同内容元组甚至可得到相同 JSON 摘要，本版另核原类型。试算不为 V2 指定其他规则。

还逐次在第 2 次 q1、q2 或 q8 供稿后改 tick_ms 为 2。旧版在 q1 后交出资格，整批已开行动才拒。在 q2 后，整批和旧包复核都开了结果才拒。在 q8 后，整批签发且旧包复核返回真。修订后上列六项都在相应阶段以 PREFIX_DRIFT 停止，未进入后轨或发出旧结果。

**修订判据。** 目录八项逐项与原文和实际筛选核对。study、rev、id 定研究，source、map、view 定查找条件，build 供目录区别候选和异版，unit 指示后续机会粒度。目录页仍以 match 去重。其余登记项不改变本题目录的可见局数。进入资格、正式封存和后续统计时，对照独立的完整 32 项 V1 规范摘要，校验当前提供的登记与运算所用引用。传入整包时另校 N20 的研究、修订、发现用途、水位和协议摘要。授权先于业务状态，已定位退役为 410。在役登记矛盾时新旧申请均 409，账不变。协议冲突不能作为换了一个合法观察包的依据。只新增另一研究的 V2 不影响原 V1。

**同版复验。** 从 10-cross-match 运行 python3 -IBS 10A-index.py 和 python3 -IBS -u 10A-check.py 均退出 0。A1～38 全部通过，含 A32 的 2、9、9、8、8、0 次实际供稿、A35 的 160 项时效及 A38 的 18 套全页与冻结。新增各组如下。

|检查|预期与实际|
|---|---|
|A39 原件与方法|32 项逐一改值或删项，分别只换现供件、只换已用件、两者同时变化，共 192 组。每组七个资格和组包入口均在取比赛资料前停止，含 c 单点、全行复用、组合和旧包复核。目录仅拒自身八项。另核五个类型或结构变化、五个 N20 头部变化及并行另一研究|
|A40 首次供稿|八个条件各查三页和一次冻结，共 32 项。缺协议、错修订、错登记号、异图均 409。改时钟、等号、终点、用途时仅原目录仍可读，八个条件均不发 V1 观察|
|A41 阶段交回|资格、全量、全复用、旧包复核、a 单点的 2＋9＋8＋8＋9 个实际回执点逐一改件，36 项均止于本阶段。另对原表投影、逐段读取、封存、实绩接入、复用和复验做 26 次仅在调用内出现的异版，均拒。恢复原登记后全量与旧件一致|
|A42 压线与重取|原始、迟可动、撤首次送达、撤第五局四题各变四种登记条件，首次与已受理合计 32 次均 409，旧账未改。原批明确退役给 410，恢复原登记可按原键重取|

**查漏与缺口。** [追溯表](../snapshot/specs/009-history-design-review/10-cross-match/trace.csv) 中本册 18 项均能反查原号、正文与 T022。核 4 段 JSON、54 处链接及 33 个目标。按场景名映射 28 份 A 完整包，逐份通过本版协议判断，合并摘要仍为 177bb4eb8f3413de778e43d3a58e1d58f0065db206e92d5cd7f6be03cc9d64ff。九件按文件名升序拼接 SHA-256 为 e6dcb52ac77e418f71cdee6c7d770fa8a1475e9da3e45e5b0dfe2a20169977c0。相较 ca557ecedcf19722 仅下表前四件变化。受托原件由本地题设装入，只验证列出的交接点。真实注册表发行、跨服务时序与事务未实测。D、F、研究出站和组验按各自同版记录另核，不算作本作者复验，不代替独立审查。

|第十九版锁定作者件|SHA-256|
|---|---|
|[10A.md](../snapshot/specs/009-history-design-review/10-cross-match/10A.md)|49bf60d7c7b8651fc4abdd3098f07ed133df08049c8a3f07d5b52255373e8235|
|[10A.py](../snapshot/specs/009-history-design-review/10-cross-match/10A.py)|b60fa771a219b18fd1f18bd253710d4743d50b8eff486b68544c4d12e79bce89|
|[10A-check.py](../snapshot/specs/009-history-design-review/10-cross-match/10A-check.py)|3c974b1d05df2da8be784c410a43a92afca027b7e93795f97f2a03af7c008334|
|[10A-index.py](../snapshot/specs/009-history-design-review/10-cross-match/10A-index.py)|d9ef43709ef76eef996a9256f52b332d20d3f69ad8a342263f768a62cf70fe1e|
|[10A-data.json](../snapshot/specs/009-history-design-review/10-cross-match/10A-data.json)|4210e4a3ee89723dc660d39779e2f14535599d53228f3ccf4cacdde929fe48c7|
|[10A-wire.json](../snapshot/specs/009-history-design-review/10-cross-match/10A-wire.json)|34501db40aab309312d89d79518f8c88f92d0f5215ed6e6db1b46c0463ac8ffd|
|[10A-prefix.csv](../snapshot/specs/009-history-design-review/10-cross-match/10A-prefix.csv)|3e4cde992198d6ac483648d061332ffa9aa66b5a555dc03f9d2a713d5761bfc3|
|[10A-action.csv](../snapshot/specs/009-history-design-review/10-cross-match/10A-action.csv)|91fe0b7d810cb0adea67c360cce7720f862e4a940f0702902a33c9d1a6185447|
|[10A-result.csv](../snapshot/specs/009-history-design-review/10-cross-match/10A-result.csv)|2c70bcdce8960cce0e31fee41bbcc8cf43f438cc082eb5dde023d89c5734d939|
