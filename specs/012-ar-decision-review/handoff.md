# 16H · 开发交接与六岗接手卷

**012 r3 · T016 / T023 · US5 · FR-012 · SC-001、005**　从一次受限观看进入决策练习，另获许可后比较、讲评、推演，再回同一原局。交付范围为设计、原创离线演示和复核材料。下列工程切片供后续获准开发使用。

[独立接手卷](#独立接手卷) · [同版核对](#同版核对) · [开发顺序](#开发顺序) · [接口交接](#接口交接) · [首差与恢复](#首差与恢复) · [三树差异和迭代提案](#三树差异和迭代提案) · [生产补证](#生产补证)

## 独立接手卷

**初次只读本节。** 六名未参与制作的接手人各从空会话领取同一 R5 摘要、岗位及题面。独立推导并留存首稿后再核卷。若已读到参考结论，记明受影响项，另用未见变体检验，保留原稿。接手考查能否凭工件独立开发和判错。真实双人盲标、产品用户试验另验。

**取数。** 在仓库根运行下例，按岗位替换第一行的输入路径，支持一次取多项。路径相对 `contracts/` 同名 JSON，第一段 `cases` 指 008。先读本题输入及其范围内的原行，交出第一份观察表。再独立施加每个变体、另取核验域或获准讲评材料。可查各契约的 `types / records / operations / binding` 和[共同实体](data-model.md)。留待交卷后再读整包、示算正文、`sealed / expect`、追溯表、程序输出、验收卡和评审意见。

```sh
python3 -B - fixtures/inputs/F cases/events/receipt cases/events/ready cases/events/route <<'PY'
from pathlib import Path
import json, sys
for query in sys.argv[1:]:
    source, *parts = query.split("/")
    folder = "008-browser-replay" if source == "cases" else "012-ar-decision-review"
    value = json.loads((Path("specs") / folder / "contracts" / (source + ".json")).read_text())
    for field in parts:
        if isinstance(value, list):
            value, = [row for row in value if row.get("id") == field]
        else:
            value = value[field]
    print(query, json.dumps(value, ensure_ascii=False))
PY
```

这段命令用于从公开演算材料摘取输入，不能充当访问控制。以下省略 `fixtures/`。先用 `inputs/键` 定身份与本域时界，`from` 和 `through` 含端点，`before` 不含端点。无同组先后依据时整组处理。规则、物件与权限不跨题借用。

- F 取上例，`at_ms,prefix` 对应游戏毫秒和组，变体路径 rows 按事件 id 定位，data 对应事件的业务字段。后验独立核卷再读 fAudit 范围内的 `cases/events` 及 `cases/coverage`。
- T1、T2 取 `sources/TWR-01/rows/行键`。首问取 t.signal、t.grid、t.crew、t.stock，次问另取 t.leave、t.check。siteReview、checkReview 获准后分别查 t.order、t.seen。格图取上下左右四邻格，通行路径到目标格中心。作用区按图内曼哈顿距离 ≤ radius_L1 计算。
- 乙取 `sources/00123/rows/行键`。YV 首取 y.seen、y.lost，获准后另查 y.again。YC 按研究身份独立读 commands、entities、events 原序，以 at 的组数限定本刻已读条数。只用原文给出的空间依据。
- 每个变体从基准独立复制，按 `variants/键` 的 base 对 input、rows、coverage 应用 drop、set、add。每次另授从 `additionalGrants/键` 取条件。核验人持有的原件与学员所见分别记录。

|岗位|本岗试题与交卷内容|封卷后按 tests.md 条目复核|
|---|---|---|
|数据与机会识别|从上例 F 和另授 derive，求可察觉时刻、消息年龄、外路最晚出发和余量。分别施加 F.wait、F.route，比对题面、查证与结论。T1 逐项施加 T.noOrder、T.gap、T.noPlan、T.unknown。结合 `sources/TWR-01/coverage`，分列当时窗口及另授权后的行动判定。最小评估集只含一条参考机会和一个空窗，系统只在空窗报了一条。列一对一匹配记录和分母|16A、16C、A4|
|前端与地图|YC 在 1008202 毫秒从已读 1 条逐步进到 4 再退到 1，另查随后两刻，交每步可用锚、原行、失效项和工地存在时长。YV 经 yReview 重见，重做 Y.left。另取 B05、B09 和 B10 的下列输入，交双镜密集展开、关闭人工层、跟随、键盘查证和导览回程步骤，以及同前版竞争写、修订、撤回与重开的回执和历史|F37、F38、F39、F40、F43、A1、A2、A3、A5、16B|
|规则与评价|T1 与 T.delay 分别列全格掩码、最短步数分布、准时及等时数，再列非建造选项。另授 siteReview 后读 `lesson/sites`，算四点在均衡高、中负荷上限及发展优先高上限下的比较。基准 C 移至 (5,2)，给步数、完成时刻、图内曼哈顿作用区增减格、评分处置与撤销。用 `evaluation/bench/V4` 前两点求权重交点与两端次序|F44、F45、A6、B1、B4、16D|
|分支与账本|读 `branches/bench/E04` 和 `lesson/parallel`。算互斥、联合、替第二笔，另回原两支，在结清点前一组及结清组判断能否汇合，再沿不同来路撤销。独立用 E05 与 `lesson/three` 算 000、010、001（按 lines 顺序取各项下标）。用 E02、T2 算三种切换，列触发、未决条件及返回键|F46、B2、16E|
|模型与教学|取 `training/bench/round` 及 `training/bench/answers/build`，假定 T1 有提交权、按 k1 已锁卷但确认包超时。查原请求、同键改选 `training/bench/answers/skip`、另获讲评和分支许可后换点，撤 contentAllowed、接旧回复、再入。列每步动作、证据、应清项。另核 T2 在 checkReview 前后可查内容。用 `commentary/sup` 下 scope、rows、columns、definitions、editions、plans，从 R1 到 R2 独算影响项、复用与计费证据缺口。另核 R1 的模拟说明 sim1「比值至少为 2」|F41、F42、A4、SUP-05、16F、16G|
|测试|独立设计 F.wait 与 F.route 两个对照。YC 已读 1 条时多交一条、同前版两页各称写成、V4 权重两端、R2 仍给 R1 旧说明各做一次判错。交原始输入、首个可观察差异、影响面、恢复后二次对照。再按下节复走两题，反查两处输出到原行与判据，列性能分组与实物缺口|16H、F37、A4、A5、B4、SUP-05|

地图岗另用三个互不通权的输入。B05 在另授讲评中，同点的占地、估算路径、条件作用域、教练意见四标签均无法避让。B09 取独立 fAudit，按 `overlays/cases/B09` 下 at、A、B、selection、focus 记入场状态，再由原始事件自行排站。B10 具备本人写、历史、导出许可，教练甲对同锚初稿第 1 版，用两页和不同操作键分别修订，再从最新稿新键修订一次、撤回、重开。测试岗同样用 B10 的竞争条件。

**先交首稿再核卷。** 每岗留下岗位、包摘要、输入键与出处、逐步演算或状态记录、至少一项单条件反例和恢复预期。在此处分开保存首稿与后续复验。再读[六岗核卷答案](tests.md#六岗核卷答案)和对应卡，核对实得值、首差、影响、修订建议和生产待验。每人另给一片可独立开发的工作及其上下游，明确谁发键、谁能写、哪一步拒绝、怎样判错。关键行为仍需问作者才能确定，记设计阻断。缺真实供方或设备列为该项未验。接手、双人全审、框架复审和负责人验收分别记录。

## 同版核对

从[规格](spec.md)、[方案](plan.md)、[任务](tasks.md)核对范围，在仓库根复验。交接前后各查一次。接手阶段用前两条，T023、T024 及回执齐备后才用第三条。

```sh
python3 -B specs/008-browser-replay/proof/verify.py --complete
python3 -B specs/012-ar-decision-review/proof/verify.py
python3 -B specs/012-ar-decision-review/proof/verify.py --complete
```

上游 [008 r1](../008-browser-replay/handoff.md) 取 [50 件同版包](../008-browser-replay/reviews/b6.md) `8d2cacf68cbf856489552822a560abeec799de6781eef41af69218baae499f0a`。012 以[核验程序](proof/verify.py) 的 R5 为准。取[清单](flow-contract.json)前 46 件加 spec.md、plan.md、flow-contract.json，按相对本目录路径升序，将逐件小写 SHA-256、两个空格、路径及 LF 逐行串接后再取 SHA-256。任务勾选、后续评审回执另核。R4 仅覆盖 A～G 等前序材料。首个路径或字节摘要不符即停用该批结论，保留原包，按最早受影响批次复验其下游和整包。不能用另一版通过记录补齐。

**每岗共同复走。** 保留 [prototype](prototype/index.html) 同目录资源，从全新窗口按[验收路径](quickstart.md)走红方第一题，记录暂停前与回原局后的席位、时刻和组、选区、镜头及焦点。依次查锚、提交、核回执、揭晓、比较、改一项条件、查讲评、撤销与返回。第二题重新进场，核先查与换线，再返回。另走本人岗位的一次失败与恢复。界面未提供的动作按契约另算，记清实际操作、静态设计、合成复算和未验四栏。演示覆盖查[浏览器记录](proof/browser.md)及[整包检查](proof/check.md)，不以文件存在代替运行结果。

## 开发顺序

切片号仅用于本页排依赖。每片保留一份合法回执、一次拒绝和一次恢复。先用文字查证一个时刻，再接同版地图和服务。下列路径指向[历史候选 56229a79](../../docs/delivery/v2.1.md)的定位线索，接入前先核实际候选、依赖与接口。已有演示格距评分不作真实决策基准。

|片号与依赖|牵头和首个改动|交给下一片的可判结果|
|---|---|---|
|1 起点|数据与机会识别、测试。对接 008 发现、打开、裁片和独立参考，核 `internal/intake/ar_evidence.go`|给 A 一份许可快照、同刻组及可查原行。F、S、乙、教学图各在本域重建，验换版、撤权和被截掉的前见|
|2、3 各依赖 1|2 数据与机会识别按 A、C 逐组扫。3 前端与地图按 B 对接 `internal/replayar/{ar,guide,zone}.go` 与 `web/src/ui/Ar*.tsx`|2 交停点、窗口和完整方法域，保留空窗与漏报。3 交双镜、文字、锚点、批注和分层返回。以同一组核题面、读屏及失视|
|4、5 各依赖 2、3|4 模型与教学先做 G 的冻题、首答、揭晓与重入，核 `internal/intake/ar_study.go`。5 规则与评价做 D 的枚举、封存和独立核验|4 用回执丢失和跨页重试验证首答。5 从掩码重建全表。两片各自运行，缺比较表仍能依法锁答，独立核验不借学员许可|
|6 依赖 4、5|规则与评价、前端与地图。对接 `web/src/Decision.tsx` 的选格与评价|只在获准范围内交同口径表、条件反转和不可比原因。逐点核原位召回和改格撤分|
|7 依赖 6|分支与账本。核 `internal/decision/plan.go` 与共享库存提供方 B3|交多根、承诺、条件后继、复制、撤销和回程。重演更换父边、晚到响应和同库存并发|
|8 依赖 4、6，分支问答另依赖 7|模型与教学。接 F 的证据说明、复用与用量，接 G 的教练、复习、异局复测|关闭模型先走通规则讲评。改特征重核证据链，再以另授模型验证解释增益与实账|
|9 依赖 1～8|测试统筹，六岗提供原始记录|同版双端、升级回退、受控服务、真实用户和独立对照分项出结论。未经验证的部分保留限制|

## 接口交接

这些是逻辑调用和字段，进程划分由接入方决定。下文的 A～G 指专题，D 拆为 D（候选）、V（评价）。记录名取对应 JSON 的 `records`。以原文件的 `edition` 或 `schema` 核 `012-r3/` 后缀及配套修订。共同输入 `fixtures/2`，A～C 分别 `16A/2、16B/2、16C/2`，D 为 `options/1` 修订 2，V 为 `evaluation/2`，E～G 分别 `16E/1、16F/1、16G/1`，G 另核修订 2。只比 schema 会漏掉选项码等变化。互引表示约束须对齐，启动时先提供 G 门禁和宿主接口，后接 E、F。

**宿主与 A。** 先按 [008 会话第 2～4 节](../008-browser-replay/engine.md) 从入口 `discover(versions,entry)`，选择共同版本、许可材料和观察者，`open(offer,observer)`。用[会话样例](../008-browser-replay/contracts/session.json)的 frozen 核单题许可，sg 核连续段。fg 的 all 只作独立赛后回跳。008 的 offer 是开窗凭据，C.offer 是可呈现题面，两者不可互换。

- [A 记录](contracts/decisions.json)的 context 由宿主以 material 的 match、facts、build、rules、source、revision、地图版及轨清单，结合[当前许可](../008-browser-replay/access.md)签发。样例 identity 对应 principal，map 由宿主核版后填 mapRev，returnKey 对应 hostReturn。grant 是授权代次，epoch 是窗口请求代次。关联按 `bounds.join` 全项复核。真实授权和凭据只留在可信侧。
- 每次 A.read 绑定 context、request、epoch、viewKey、snapshot、action、at 和可选 event。读取、写入、交付、显示前均重验当前域。游戏位置为 `[毫秒,本域组]`，从含起点 from 至含 through 或不含 before，终点二选一。逐组按送达时间、完整误差范围、可见字段和授权重建。乙有序前缀保留已读条数，FG 同组不拆。局部对象号加代次，负号保留。无坐标只给区域、文字或原证。规则与可见性详见[决策第 1、2 节](decisions.md)。

|交给谁|请求、结果及提交条件|
|---|---|
|A → [C 机会](opportunities.md) · [契约](contracts/opportunities.json)|以 A.observation、query、主体和完整组运行 scan。按 issue 绑定规则，输出 A.question、C.window、method、A.optionInput 和 candidate。保存首次信号、承诺段、截止及无命中查询。仅对获准题发 offer。系统候选、独立参考、另授事后行动分库。以 sealedRun 和独立裁决一对一匹配，未呈现另计|
|A、C → [B 地图](overlays.md) · [契约](contracts/overlays.json)|B.delivery 包 A.read、context、windowId、at、operation、queryRev、layoutRev、layerRev、scopeRev 及适用的 ticket、attempt、branch。C.offer 与 B.prompt 逐字段全等。G.open 先登记接触。停播、题面、地图、命中和可访问树同时可用，才回 C.delivery 的 renderedAt 与回执。未确认不算呈现。B.delivery 管本次操作，C.delivery 记投递结果|
|B → 宿主与扩展|anchors 查 mark / projection，evidence 回 proof，查文不移钟。trace、zone 分开轨迹、可达和作用。tour 改时经宿主 seek 确认。按 [008 扩展](../008-browser-replay/extensions.md)与 B.plugins.cases 独立领票，空间 route、对象 detail、时间轴 marks、侧栏 delta、输入 pick、播放控制 step 各核槽位、许可及销毁。人工批注 write(mutation) 以作者、原锚、前版和操作键写 receipt，inspect 逐版验权|
|C → [D 候选](options.md) · [契约](contracts/options.json)|C.method.input 和 D.row 的 input、method 同指 A.optionInput.id。enumerate 按 window.id、windowRev、目录及条件构造 run、row[]、seal，先封掩码、排除、未知和生成依据。揭晓后的 link 才从 A.reviewOnly 得 posterior。独立 audit 另取独标与专用许可，原位漏召回不补记命中|
|B、C → [G 教学](training.md) · [契约](contracts/training.json)|exercise.prompt 取 B.prompt。学习方以 learner、exercise、round 唯一占位，核同源曝光后签 attempt_key。开题后 B.delivery.attempt 对应该键。submit 带原码 response.choice、完整回答、confidencePct、轮、题版、expected 和 operationKey。按 binding.digest 固定请求内容。锁答、N30 和回执同事务，现实答题窗 [opens,due) 与授权窗求交。重做另号关联 previous|
|G → D、E、F|本人核回执后 requestReview。课堂另验同轮名单和全部房间关闭回执、主持裁决。G.gate 的 phase 为 review，confirmed、revealAllowed、contentAllowed、exposureRecorded 全真，另发 G.release 并核每个动作。样例 siteReview、checkReview 所列三门之外还需登记曝光。重开新域只映射合法冻结件。原位或核查结果到获准游标才读。T1 未揭晓时阻断同源后续，T2 单独开窗，不继承首题库存|
|D → [V 评价](evaluation.md) · [契约](contracts/evaluation.json)|evaluate 按 run、seal、row、conditions、band 及能力版生成 assessmentInput，V.row.option 引 D.row.id，assessment 指向该输入。job 绑定目标、权重、时域、情景、成员及依赖。分别回 value、personal 的 result，保留 covered、excluded、unrated。比较子集明示 scope。改变执行时机重建候选。缺关键证据可 abstain，完备且全失败才 noFeasible|
|B、D、G → [E 分支](branches.md) · [契约](contracts/branches.json)|练习以 E.session 加另授动作、原冻结快照与 D.seal 执行 bind。B.compare → D.edit → E.preview 给 B.delta 与可提交性。apply 原子写图、账、占用和 receipt，成功才交 node、path 和获准 export。expand 按条件续算。联合重放承诺并集，等价汇合逐路径重放至同刻同状态。回退按 edge.undoTo 重签 edit，取消已启动任务另核损失|
|G、E → [F 讲评](commentary.md) · [契约](contracts/commentary.json)|答前 open 仅固定原值释义，提示归 G。讲评 request 绑定当前 B.delivery、G.gate。分支另取 E.export，三处 delivery 同次，核 branch 的 root、node、parentRev、revision、conditions、option、slot、edit 及 pathRev、stateRev。answer.claims 按 edge 回原值、反证、未知与假设。正式分析另授，先验原任务、报告及依赖，再核调用 attempt、settlement、use。无模型保留程序说明|
|H → 原局|E.leave 经 B.leave(hostReturn) 回上层。G.back 回冻结题，G.exit 回合法来处。逐层重验 B.returnFrame 的 source、target、parent、context、at、event、cameras、selection、view、controls、focus、query 和题次。新签键、重取所见，保留首答和曝光。按 008 的 f10～f12 分开内层镜头和外层查询。失效焦点退同行、区域标题或页标题，原锚失效则退合法入口|

## 首差与恢复

按请求关联先查域，再比源行与本域组、A 的裁剪与缺口、C 的发现和 B 的实际呈现、D 封存、G 当次许可、V 与 E 的条件及账本、F 主张，最后查画面、命中和读屏。按实际动作取所经步骤。记录首个不同的字段、期望与实得、上一个一致点、受影响引用和最小重放输入。受限端只给获准原因。例见[前置复算](proof/preflight.md)。

|首差|立即处理与重验|
|---|---|
|错局、错版、非法组、切席、迟到|无共同版本按 incompatible 停在入口。revisionMismatch 隔离旧上下文，另选合法版。outside 不猜相邻组。stale 丢弃旧回执，不能清掉新域。以 F.revision、YC 缺序和 E07 旧 edit 再验|
|失视、缺窗、设备丢失|失视撤现见线、命中、跟随和提示，只留合法末见。顺播遇 gap 停在末个可证点，主动跳缺窗给未知。S.reuse 从独立基准重选。图形失效先停旧帧与拾取，按可用文字路径查证，恢复重建同一获准快照再启用|
|受控失联、撤权、过期或 unavailable|仅拒当前细项且原域重验通过，request、epoch、viewKey、snapshot 全匹配并明示 disposition=keep 才留原视图。其余封域停钟、停声、撤两镜、草稿、命中、读屏、预取、缓存和旧回程预览。按上游撤权链清依赖。重新 discover，不凭链接、截图或旧凭据恢复|
|提交超时、竞争、账本不明|G.lookup 查题次和原操作。pending 不放行。持有方证实未受理且旧投递终止，时限与前版仍有效才同键同文重送。B、E 分别 inspect。异文冲突重读当前版，已锁不改。模型受理不明保留预留，查原尝试和外账，不重发或结零|
|改格、改规则、撤销或删件|先撤旧差分、分数、后继、讲评与命中。沿变更前后依赖、空查询、负证、联合和比较组重算，同条件独立全算验齐再交付。复制或分叉不带入未来原令。逐步比原局、未动兄弟与共用前缀。私有书签仅在同版与重新获准后重演，遇首差停，删除优先|

## 三树差异和迭代提案

从[原分派](../../archive/decisions/baseline/assignments.csv)取 V2.1 的 19 项，另列 SUP-05 消费和 16A～H。按[追溯表](trace.csv)的 28 个唯一「条目」查来源、故事、需求、判据、任务、设计交付、验收与结论入口。反查用完整编号按竖线拆分再匹配。历史 A1、专题 16A、技术末项 A1.01 分属不同编号体系。

**复核基准。** 将原树直连的每条左端在[逐点索引](../../docs/capabilities/entity-map.csv)按点编号定位，右端须在其对端编号中。原主对象按每个端点分别查主对象 ID，再查[实体树](../../docs/capabilities/entity-tree-r3.md)。28 行跨行去重共 106 个功能末项、133 个技术末项、49 个主对象、226 条功能到技术直连和 239 条末项到主对象映射。这是本表引用量。例见 F46.02 的主对象为 N34，直连 B2.03 与 B3.01.a，后者主对象为 N33。不能因同列出现 B2.02 就推得 F46.02 与它直连。

下表前两列为现有树与本期行为差异。后两列为待树维护方评议的增补，优先在现有末项和关系下表达。本版未改[功能树](../../docs/capabilities/product-tree.md)、[技术树](../../docs/capabilities/capability-tree.md)、实体登记、历史期次或双塔。

|原树定位|功能迭代|技术迭代|实体与关系迭代|
|---|---|---|---|
|16A、16C。F20.03.b → G3.03、T1.04.d，F24.02.b → B3.01.a、B3.02.a、T5.02.b|把“此刻能否选”和“后来做了什么”分开验，标出无令、等待、无解、未知与空窗|在判断前补逐席扫描、可承诺时段与发现至呈现的分账。先冻参考，再核行动|34 分析判断、33 决策选项连 N17 冻结快照。问题版本与独立标签各可追，后验行动允许空引用|
|16B。F37.01 → A1.01、V5.01，F38.01 → A1.02、D1.04，F40.01 → A3.01、T1.01|从标记返回已读位置，失视、密集展开和双镜导览均保留文字通路|A2.01 原连 F42.01、F43.01。建议 F38 轨迹复用其避让和还原规则，分别验作用、通行和命中|22 事件、23 观测、N29 片段经时空锚回原行。70 标注按作者、前版、读写域留史，临时命中区不入库|
|16D。F44.01 → A6.01、B1.02、V4.01，F45.01 → B1.01、B1.02、B4.01|比较落点、改时、查证、保留和放弃。分列局面价值、个人可行与训练目标|选址复用 F39.02 直连的 B1.03 截止检查，补硬条件表、误差和负荷反转。等级只换参照或讲解|33 选项引 58 特征值和 34 判断，另存条件、目标、有效时段和个人样本版本。N34 虚拟对象不改原物|
|16E。F46.01～03，触发经 F71.01 → B2.02，冷恢复及私有删除经 F72.01、F72.04|按不同来路撤销，分清联合承诺与等价汇合|保留 B3 账本前置。补共同前缀去重、重演及不可合并反例。多人协商留后续|74 分支、N34 节点、N33 承诺分别保存父边、时钟、主体与库存身份。相同余额不复用身份|
|16F、SUP-05。F21.02.a → T4.02，F23.03.a → D5.01.a，F42.02 → G3.01.a、G5.02.a、G5.02.b|逐句查依据、反证、低优先级项、费用与复用去向|G6.02、G6.03 经 F23.05.a、F23.05.b 另核盲评和纠错。补空查询订阅及旧版失效|58 特征值、N25 调用、N24 尝试和 68 评测分列。主张到调用允许多对一，复用记来源|
|16G。F41.01 → A4.01、A4.02，F41.02 → A4.03、L2.01，F63.01 → L2.03、L2.04|分开个人首答、课堂揭晓、教练意见、复习和异局迁移|补跨页占位、同源曝光、查回执和房间屏障。批注修订回 F43.02 → A5.02|N17 快照与 N30 作答绑定题版和轮，N31 课堂另留名单及关闭回执，72 画像只用合格样本|
|16H。S4.01、S4.02、S4.03 为独立出口|同一操作在普通观看、开启增强和回退时分别验|分别测首读、跳转和空间代价，不补造功能直连|68 评测按制品、设备、样本、首差和证据留版，演练与实物分列|

## 生产补证

**下列均待实物验证。** 先按[008 供方对照](../008-browser-replay/handoff.md)逐能力登记 full、partial、unsupported、unverified 及已证子范围，再按[项目验收](../../docs/imperial-code/DELIVERY.md)、[V2.1](../../docs/delivery/v2.1.md)和[验收卡](tests.md)留真实记录。每项交版本与授权范围、独立参考、样本与分母、原始日志位置、实得、最差组、首差、处置责任和复测版。新增数值目标用于校准。空分母、缺原件或无独立证据均不可判。

|牵头|实际取证与不足时的处理|
|---|---|
|数据与机会识别 · R01、R03|按构建、规则、地图、文明、模式和席位取同局授权参考，复核时钟、代次、任务、可见范围、负证覆盖。校准与盲验隔离整局或系列。六类机会双人独标、第三人裁决，另抽空窗。按 16C 报发现、呈现、未下令、重复、弃答和最差组。无连续状态限于有据片段|
|前端与地图 · R02、R04|从实机取原始坐标、命中、改令、短时存在、失视、许可声画和无障碍记录。比双镜、触控、键盘、密集折叠与软件回退。分别按 A2、F44 核逐帧偏移和拖动耗时。验六类扩展撤销及跨端批注竞争、本人导出与冷开。无证不画实测线|
|规则与评价 · R03、R05|同版真规则与独立掩码核合法全集、多格占地、原位召回和负荷。按 16D 分档取未见片段，教练盲复走并对比简单基线，另报执行遗漏、迁移和反转。明显违规推荐即退回。无可比量保留分项与补证条件|
|分支与账本 · R01、R04、R06|取 B3 实际账本、跨进程并发与恢复回执，逐主体核资源、任务和可见记忆。另以匹配构建和独立隐藏状态验证可续演性、随机过程、碰撞与对手反应。缺证只提供对应精度的条件推演。多方战情室另验|
|模型与教学 · R03～R05|按 SUP-05 联 V1.0 程序、详情、模型输入和增强层，核特征、空窗、全算和实账。另授后比较程序、轻量、分层、深析，盲评质量和每条合格成本。按 16G 真测跨账号、课堂、受控失联与同版异局对照。模型、账单或真实学习证据缺失则分别保留未验|
|测试 · R04、R06|比较同可见前缀而未来、隐藏位置或前史不同的双包，含网络、长度、时延盲判、媒体、缓存与读屏。保留原件与归一化白名单。按 16H 和 [V2.0 预算](../../docs/delivery/v2.0.md#budget)取无游戏双设备、各渲染路径与密度的独立冷开，基础回放和增强全开分别核。另验下表四组合与恢复|

**升级与回退。** 按[旧版兼容验法](../../archive/decisions/v2.1/verification.md)分别封存 V2.0 与新候选的主机、完整网页、源与锁文件摘要、依赖和构建命令。旧端先导入独立测试库，写学习进度、受限链接及离线包，留可恢复备份。每组从空进程指定对应网页，真实配对，同局同刻查清单和块、换席、转镜、保存与回读 desk，留网络和文字证据。

|主机 / 网页|需保持|必须拦截|
|---|---|---|
|旧 / 旧|基准画面、席位、学习进度、原授权|新 pause 或私有增强请求|
|旧 / 新|按旧清单回放与保存|未声明能力却探测新路由或显示决策操作|
|新 / 旧|旧 watch 与 desk|旧、缺失或未知静态标识签发 pause 配对码|
|新 / 新|watch 与独立 pause 各验，旧进度可读|旧链接读批注、盲答域获决策写权、换页扩权|

新端修订并撤回批注、撤销旧分享、在测试副本删除另一材料。未知库版拒开。冷降版核未删项、新进度、私表隔离与旧链接失效，再升级核作者历史和删除效力。模拟升级中断，从已核备份恢复，**先应用最新撤权和删除记录，再开放读取**。无法证明则保持关闭。新旧合法离线包各自断网冷开，查无私人图层。重导同件不能复活已删内容。按首差关闭受影响题、建议或模型，基础隔离、数据一致性或可恢复性失守时停用受影响版本，回已验证组合并重跑失败组和关联链。
