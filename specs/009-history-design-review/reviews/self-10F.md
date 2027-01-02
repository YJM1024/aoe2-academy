# 10F　作者自查与修复复验

009 r1 · T032、T033 · 作者 `/root/evolution10/f10` · 2026-12-27。沿用同一 AOE09-13 r1。以下为作者实测和设计判断，提交专题负责人核验。未签独立专业、接手、全局、框架或用户验收。阶段同版以负责人封存的整包为准。

|本次自查件|SHA-256|
|---|---|
|[10F.md](../snapshot/specs/009-history-design-review/10-cross-match/10F.md)|`c708e06e5257c40c12d0fe29f15ec82ed177271016f1e48fec0368bc0553d140`|
|[10F.py](../snapshot/specs/009-history-design-review/10-cross-match/10F.py)|`fd5ed8d72e144ce67bfb36bdaba3be0e09eae797a93c2d2a0e77a6808327f3e2`|
|[10F-vectors.json](../snapshot/specs/009-history-design-review/10-cross-match/10F-vectors.json)|`e9444a45c1642da4ad3d1f1fe7e2c8538545668a69de129b79f287b4fed13b18`|

## 1　从原始问题反查，再由交付件回到来源

按[交接 §4～10](../snapshot/specs/003-design-pyramids/history-review-handoff.md)、[规格](../spec.md) US2、[方案](../plan.md)、[任务](../tasks.md) T030～034、[阶段范围](../snapshot/specs/009-history-design-review/10-cross-match/scope.md)、[通用契约](../snapshot/specs/009-history-design-review/10-cross-match/contract.md) 核适用项。逐项对照本册 §1 的 r15、r18.1、r20 US25、[首退原文](../snapshot/outputs/design-pilot/kpx-01/10/0001/out/before-3.md)、[I～L](../snapshot/outputs/design-pilot/kpx-01/10/0001/out/evolution.md)、[P2 表](../snapshot/outputs/design-pilot/kpx-01/10/0001/out/scope.md)与[当前追溯](../snapshot/specs/009-history-design-review/10-cross-match/trace.csv)。合并同一来源的执行条款，原有样本、比较、分类、命名、审批分别由 A～E 接续。未删除或后移本专题要求，未改变原作者审批或三树。

|原始义务与用户要决定的事|交付与反查|
|---|---|
|FR-069～071、087，SC-028、035。哪些局必须重跑，何以保留其它局|T032 §2～3、§4。F86.04 与 G9.04 从 D5.02.a/b、D5.03.a/b 反查 66 输入及 67 运行。changeSets 对照 A 的原事件和授权，D 的成员、反例、未知、敏感性和逐窗引用一并比。新增对象由 C 的旧无命中场景补证|
|FR-003、007。何时可启用，什么代价可以接受|§4～6。F79.03、F86.03、G9.02、G9.03 反查 E 的清单、留出、N27 与 N28。vectors.receipt、O0、semantic、quality 与 accounts 分别对应 I、J、K、L 的完整性、质量、预算及恢复。D07 的七入口、D11 的 O0～O5 与补证两轮按原规则保留|
|FR-008、009，SC-001～003。错误如何揭示、回收和接手|§3～4、§7 与本记录。研究员经 [exchange](../snapshot/specs/009-history-design-review/10-cross-match/exchange.md) 查同版原局和对照。E 接收 F 完整回执。11、13 仍需接收者独立授予。页面实走归 13，本册没有独立页面|

## 2　方法、预期、实际

在 10-cross-match 下运行 `python3 -IBS 10F.py`、`python3 -IBS 10EF-check.py` 和 `python3 -IBS relations.py`，均退出 0。另以 runpy 直接读取演算器的返回值并做下述故意错例。没有执行历史代码。后两份集成材料由其他作者提供，本人运行不构成独立评审。

|检查方法与预期|实际观察及证据|
|---|---|
|基线手算。七个机会，a 余 6000、晚 22000 ms。b、c 同局两窗。e 缺结果，g 缺选择。前缀先冻结，结果只验后效|ferry_checks 与 10EF-check 复算采用 4/6、出现 3/5、按期 3/6，差 2/3−1/2=1/6。窗内外路不保证按期，c 足以驳全称。f 未及时外路仍到场。可从 D.counterexamples 回到 A 的 refs、C5 双闭毫秒、q1/q2/q8 和非 FG-01 的原信号|
|只改首次可动至 1522000，和只撤 f 的两份独立副本，应有相同的前两率而差值反转|两者分别为 −1/3 和 +2/3，采用与出现均为 4/5、3/4，按期各 3/5、2/5。withdraw 资格待证而晚到独立留存，gap 有机会但选择未知、按期仍 3/6。whatif 只改变拟启。recover 成员恢复，票据不同|
|只允许局部阶段按影响取点。与同版全量逐键比，故意漏掉空读、引用或改变类型须拒|18 个局部包均与独立重建的全量包相同。另将 issuer.build 和 analysis.evaluate 替为总抛错、记录 get_row 次序，依 changeSets 父例逐项调用 incremental，18 例合计 25 次点取，当前包合计含 125 个窗位。计入全量核查、原件扫描、清单和分母重建前不能由此推生产节省。10EF-check 另验三例局部取数及五种同摘要篡改。coverage、证据、单位、判定、席位不符全拒|
|旧无命中必须重查，独立分支保留。相同 3 秒不能沿旧引用|propagation 预览六入局加 08、09，不含 G2，8×2＋3×10=46。D04/D07 实算 22 设施秒、交 5 秒、三窗 3/3/1 秒，首两窗指纹不同。102 命中、104 入下一窗。负查询所在七个点与全量一致，漏 claim-A 即不等，独立 B 不变。10C 旧正例为空，重扫得 EY-01、02，后者受阻，04 未知|
|四操作能受理、部分、拒绝并续跑。失权不可用旧句柄。回执未齐不切|messages、wire_walk 与 protocol_checks 的五次为 200、202、200 PARTIAL、202、200 PARTIAL。同键重播不增项，错体 409、错误类型 422、失效 410、核权优先 403，续算前模拟本地不可用 503 后可按原键恢复。revoke 走 11 个受控入口，复授后旧句柄仍拒，新凭据及独立 B 可用，旧代写冲突|
|按完整权威件检查 E。只改一个必需字段，特别是翻状态，须拒|E.exercise 的 R-EARLY/V2/Early-2 J8 为 240/400 edu，36 项 p50=60、p95=240 ms，无超时。admissible 通过教学值检查。另删 check 的 17 个字段各一次，再把可信原件四个状态分别设为不满足，21 个反例均拒。10EF-check 另核 17 个更改、时限与切换、拒回撤权版，属同例复查|
|实见信息不得泄漏后验或吞反证。分开 O0、漏检、交付|model_checks 按题内 ID 去重，O0 2/3→3/3，错引及裸弃答仍为 2/3。100 项例漏一包为 90/100。语义包加入 outcome、丢 challenge、异题引用、升级成已验证均拒。另一组召回 6/10→9/10、误确 1/7→2/11、稀有命中 2/2→1/2、交付同为 6/8 但内容变，关键阴性失守，拒换|
|算实际用量及限额，受理未知不能自动再发，重放不能重记账|accounts 旧算例 550、260，另例含缓存计量 332。七项一超时 p50=50、p95=100。100−70−25=5，需 6 不足。未知受理占用不释，证实未受理后可再占，迟到实结及冲正后净额 72、在途 25、余 3，重复、异体及过冲反例符合预期|

## 3　退修与查漏

1. 首版先全量生成 fresh，changeSets 的预期名单也参与决定取行。虽通过 18 例，无法验证没有全量答案时能否找全变更。改为 A.roster 与事件版本、66 读边订阅求差，A.get_row 仅取影响窗，compose 重组后 D.tabulate 重建全组。现称 changeSets 的后两列只作预期。对照中识别 omit5 还须给 a 的 C5 重签。上游调整前缀替代凭证时曾出现 override 不兼容，A/D 同步后已全量重跑。
2. 初版 binding 少 equal、complete、gaps、blocked，故意清空欠项、改完成位仍能通过。改为 E、F 共同持完整可信原件并逐域比对。另取独立 TEST 凭据验等号边界，不能由残缺 j46 自改成功。T 的缺 O0 与缺留出仍保持拒切。
3. 增加五次请求的在内存重放，首轮在换键重复消费 c1 处实际触发 AssertionError。原因是复用游标被按下一步读包格式检查，错误报成 422。修正为先按原业务键重放，再查游标已耗状态，异键 409。同批全量复跑通过。首版正文指向滚动 reviews 的链接不适用于独立交接包，改为文字索引。
4. 对照 [009 任务](../tasks.md) 与 FR-003、007、008 的 T032、T033 逐栏查漏。43 处正文链接、31 个不同目标本地存在。relations.py 验 P2 56 项及正反直接关系并集 82 项，不能替代本册六个 P2 关联项的业务判断。未改共同任务勾选。整包查漏、独立接手与冻结摘要由负责人统一核实。

**未执行与缺证。** 仅演算所列教学变体和有限报文。不含真实授权或清理、独立模型实返、供应方账单、并发事务、性能测量和未曝光的实战留出。最薄弱处是实际负查询索引完备、跨服务权限屏障和外调受理不明时的对账。缺件时冻结相关交付、重试、成本或升级结论，不阻断独立合法观察。由来源、权限、模型和账务供应方提供同版证明后，按 §7 补实测，连带复验 E 及 11、13 的消费路径。页面和发布不在本次作者职责内。

## 4　T035 首次整组退修后的 10F 再查 · T032、T033

2026-12-27，仍由 `/root/evolution10/f10` 执行。以上第 1～3 节保留首次候选的证据，原包 `490f23e310858140` 的演化意见（本地存档）只通过当时 F 范围，E 退回。另核样本意见（本地存档）、识别意见（本地存档）及交接意见（本地存档）。此前通过不能替代此次新候选的同版复审。

|本轮作者复验件|SHA-256|
|---|---|
|[10F.md](../snapshot/specs/009-history-design-review/10-cross-match/10F.md)|`0854ec5d83b301ceac734ed930b6f36e6af3635e0ad82c80fa0adcbcc99bc4e4`|
|[10F.py](../snapshot/specs/009-history-design-review/10-cross-match/10F.py)|`c9c142233c033a10b3bdaea33484d07094cdd38ddf1a2b2b527df94e09d7d7bd`|
|[10F-vectors.json](../snapshot/specs/009-history-design-review/10-cross-match/10F-vectors.json)|`6aff7fb9798e850b27bfb13139ae17144b454b2f3716c40ce937e4bddade23fc`|

**变更与失败。** 初版 F 用单行结果再拼整组，受 A 旧版首窗目标误用及选择封存不全影响，即使与旧全量结果相同也不能证明同组读取顺序。A 调整中曾因 qualify 尚未就绪而中断 F 预览。与 A、D 对齐后改为 get_rows 按同批投影、两次封存和 D.tabulate 的双摘要校验，保留完整逐键对照。以 [A 的三段输入](../snapshot/specs/009-history-design-review/10-cross-match/10A.py)、[D 的消费](../snapshot/specs/009-history-design-review/10-cross-match/10D.py) 为准。回退另核 [E 的独立目录与账目](../snapshot/specs/009-history-design-review/10-cross-match/10E.json)，原有 17 字段整体核对不变。更新范围限定到 F 的接口、算例、消费约束及本记录。

**复验路径和结果。** 在 10-cross-match 对下列脚本分别执行 `python3 -IBS 文件名`。10A-check.py、10A-index.py、10AD-check.py、10D-check.py、10C.py、10BC-check.py、10E.py、10F.py、10EF-check.py、relations.py 本轮运行全部退出 0。另做内存改参，既有 18 组、八局预算、旧费用、同摘要换成员、十一处受控访问、反证、未知、拒绝和复授均重跑。正文 45 处链接、32 个不同目标存在。未调用外部服务或旧试点。

|触发与预期|实查结果和拒收反例|
|---|---|
|T035 盲序和旧点复用。只取当期有权短码，换选择摘要或引用应停|另用 runpy 将局部 issuer.build 和 analysis.evaluate 置为必失败，记录 get_rows 的 sources。原 18 例、125 窗位只取 25 点；新增内部 10 例、70 窗位取 13 点。28 例局部全算完后，再与 build、evaluate 逐项比，完全相等。blind_order 在六次局部重算观察资格与选择依次封存，结果仅在全组选择之后取，N20 单查到资格即止。改旧 c 的结果定位、传错误选择摘要均被拒|
|b/c 的目标独立，未知和否决绝不可混用，f 缺扫描仍能查实到|target_checks 全跑 9 种 b、c 目标组合。goalUY 只取 b，goalYU 只取 c，同为采用 3/5、出现 3/5，按期分别 2/5、3/5，差 0 与 1/2。goalYN 与 goalYU 各率相同，缺口及引用不同，compare 拒绝。fGap 只取 f，采用 4/5、按期 3/6、差 2/3。去 f 的选择反例，保留 c|
|旧空窗变动和授权优先。C 的提示和反证仍须核原件|把 102 更正到 104，第一窗应空，下一窗两条，七点更新后等于全量，若不更新则不同。C 实启与空读并存时停止移交，改模型提示第一项任务为 gather 也拒。五次请求的旧前序、水位、布尔冒充整数被拒，失权叠加退役及错版优先 403|
|O0、性能与重放。回退不能复用 J8 的票或清空欠项|release_inputs 从注册组独立枚举 36 窗中 30 根和 12 窗中 10 根。十张 J9 票逐个删除或换成 J8 均拒。程序按登记核 240、92、104 及 p95 为 240、251、160 ms。删末档频数、重试费不明、布尔时延均拒。admissible 将成本、时延八个内层字段逐一删除或改成空、布尔、负数，32 项均拒。相同初读 ID 异体先隔离|
|E 的封读与时序。停读后独立决定和再次核对才可回切|实走 E.review、activate、observe 均 200，先持久封读。分别在 recheck 和 revert 注入撤首张回退票、换验证组票、时钟改 4001、性能少一项、缺整份恢复性能、同量换时延、旧水位 2、M1 未知改否。16 次均 409，持续封读。完整原件时 recheck 200 仍封，revert 200 才恢复。E 与组内 10EF-check 的后续修订须由组长以最后同版重验，本文不代签|

**余项。** 该轮不引入新的外部授权。旧索引完整性、真实跨服务顺序与时钟、实账和计费、生产授权与清理、性能、实战留出和模型效果仍缺证。观察点计数不含授权清单、原件扫描、组内统计和全量校验费用，不折算为真实节省。未进入跨专题联审、独立接手或负责人验收。

**小组集成复跑。** 小组扩充 10EF-check 后的一次同步核对在第 486 行遇到 `KeyError: 'empty'`，当时 10C 的 c1 未显式包含该键。报给组长修正探针后，重新运行 10E.py、上述 u4/u5 十六次内存变更以及 10F.py、10EF-check.py，退出均为 0。小组脚本同时复得 18＋10 例的 25＋13 点取、八个评后来源变化停用旧批准，以及先封读再拒 43 组不可用恢复输入。F 三件 SHA-256 与本节一致。组长末次同版全套复验另计。

## 5　第十版 95ebe078b2e4961e 后的同源结果复验 · T032、T033

2026-12-27，作者 `/root/evolution10/f10`。保留前四节，本节只补 A、D 结果登记接口联动及 F 复用边界。A 是本次受托资料来源，D 独立核公式。F 没有重新签发资料、扩展公开场景或改变 E 的回执结构。

|本轮作者复验件|SHA-256|
|---|---|
|[10F.md](../snapshot/specs/009-history-design-review/10-cross-match/10F.md)|`f2c1cc2bbf3709e9f3f45317f607fd2a7b277e0b2325103de955ece12f5c811b`|
|[10F.py](../snapshot/specs/009-history-design-review/10-cross-match/10F.py)|`4f8d2db7614b9cd490d570147808879c5430038c3e6b4670c0261cb634aab681`|
|[10F-vectors.json](../snapshot/specs/009-history-design-review/10-cross-match/10F-vectors.json) 未改|`6aff7fb9798e850b27bfb13139ae17144b454b2f3716c40ce937e4bddade23fc`|

**先复现。** 在 10-cross-match 用 `python3 -IBS` 分别以 runpy 载入 A、D、F。先做 `old = F['incremental'](A,D,'base',None)`，只在内存移除 `A['data']['task_windows']['c']`，保留 D 的完整旧登记。用 old 重跑已正确报 `RESULT_DRIFT`，但舍弃 old 从头建也误报 `result_conflict`。对照 `D['evaluate'](A['build'](),issuer=A)` 可得按期 3/5、差 1/2。旧 F 的 tabulate 未带当前资料服务，D 从自己的初始登记反算导致错判。同轮运行旧 F 还在第 303 行失败，blind_order 未计复用 a 也须在封存后重验 q8。

**修复与验收。** 仅在结果阶段按 `task_at=D['task_reader'](A,case)` 传入当前查询，全量 evaluate 也传同一份 A。保留 66 输入事件订阅，不为提前发现结果变化打开时界。无定向事件且旧件错版时停止复用，组织重建和重新比对。复用 a 也要求恰有一次封存后的 q8。以下结果从脚本断言或隔离的 runpy 变异取得。

|检查点|拒绝与恢复实测|
|---|---|
|result_registry_checks，仅 A.c 登记缺失|旧行复用报 RESULT_DRIFT，旧包交 D 报 source_replaced。重建七窗、重新授权核全量，两路逐字段相同。只有 c 点摘要变化，资格与选择封存不变，观测摘要变化。c 转 WINDOW_UNKNOWN、失去迟到反例，采用 4/6、按期 3/5、差 1/2。复原登记后先拒隔离件，再重建，与原始 A、D 全等|
|区分局部重建与结果缺失|同样缺登记时，once 的 c 有独立变更，局部只重建 c。outcomeGap 同样只重建 c，但到场原值缺失，不制造冲突。D 局部查询分别仅查 a、b、c、d、f、g 和 a、b、d、f、g，均不查无到达的 e。两例分别与同版全量一致|
|权限与读取顺序|错误选择摘要报 choice_seal，时界查询零次。N20 只到资格冻结。六次局部路径均按前缀、冻结、行动、封存、结果、q8 顺序。独立把传入的 A.upstream_ok 置为假，局部和全量都报 DENIED|
|附加内存反例|依次将 A.c 的登记替为 null、空对象、b 的键、开窗提前 1 ms、下窗时刻 0、布尔开窗、多余字段。七次均拒旧、重建报 WINDOW_UNKNOWN、与同源全量全等，逐次恢复后回到基线。D.summary 的到场未知为 2，均无 raw_ms 或隔离原值。该检查仅覆盖摘要，不推断其他外发路径|

**复跑及版本。** 在 10-cross-match 分别运行 `python3 -IBS 文件名`。10A-check.py、10A-index.py、10AD-check.py、10D-check.py、10F.py、10EF-check.py 均取得退出 0。10EF-check.py 早版 `78b8fffdb9e18de1` 曾将含元组键的整个内部状态送入 JSON 比较，报 TypeError。组长修正后以 `bb18cbc9ba236e4c` 复跑成功。首轮 10AD-check 运行期间 D 有更新，该次只作联调。以 A `cf7c4cd0251be740`、D `9f6347d783322250`、上述 F 三件及 10EF-check `bb18cbc9ba236e4c` 再跑 10F、10D-check、10EF-check 和上述七个变异及撤权反例，均通过。既有 18＋10 例依旧重建 25＋13 点，另验缺时 36 例、补时 36 例、数值相同原件更换 6 例。F 正文的 46 处链接、31 个不同路径均可定位。

**未验范围。** 这是 F 作者对本地设计演算的自查。E 有并行修订，小组最后同版签收由组长另记，独立复审另计。未实测真实服务间的并发撤权、追赶期间的读隔离、计费和耗时，未运行旧试点或外发。处于同一授权周期内，未更改任务、费用或准入要求。

## 6　第十二版 · 选择封存和命令归属复验 · T032、T033

2026-12-27，作者 `/root/evolution10/f10`。对照第十一版 `10a2c68f5e04de94` 的主会话反例（本地存档）、样本退件（本地存档）和比较意见（本地存档），本节只核 F 对 A、D 的依赖及原有成本演算。此前各版自查照录。

|本轮作者复验件|SHA-256|
|---|---|
|[10F.md](../snapshot/specs/009-history-design-review/10-cross-match/10F.md)|`9a1061ff3e47420daa8bdfd83652dd0a474cc59f27e3a18273043d3c31f91ea1`|
|[10F.py](../snapshot/specs/009-history-design-review/10-cross-match/10F.py)|`47d7aa1106a186b3be574f157e3317eb06a827f644670e9726e7c18a26de6951`|
|[10F-vectors.json](../snapshot/specs/009-history-design-review/10-cross-match/10F-vectors.json) 未改|`6aff7fb9798e850b27bfb13139ae17144b454b2f3716c40ce937e4bddade23fc`|

**失败复现。** 修订前在私有进程内通过 csv.DictReader 同步替换 c 的动作行，交由 F.incremental 计算。取 m2、m2r 两种命令，外路、近路、未知三种路线，base、goalYY 两个整组入口和从 base 进入 goalYN、goalYU 的两个局部入口。24 次均先打开结果表和 q8，D 各查六个任务时窗。8 次外路报 root_collision 太迟，另 16 次均返回统计。另仅把 c 的路线改为未知，误判未采用，差 2/3。只改 d 则采用 3/6、出现 2/5、按期 3/6、差 −1/6。联调中的 A `3dc1ae0a` 曾在未变基线报 CHOICE_DRIFT，A 更新匹配逻辑后重跑通过。

**修订和回查。** F 的局部路径调用 `D.tabulate(..., order_at=D.order_reader(issuer, case), task_at=D.task_reader(issuer, case))`。全量 D.evaluate 仍绑定相同资料服务。保留两道封存。F 只接收 A 按当前授权核过的选择，D 再按整组校验，66 不提前获取命令或结果。页面与接口的最终公开行为由各自持有人核。

|测试入口与预期|实测与恢复|
|---|---|
|上述两表反例原样重放，不能提前打开结果|24 次均报 ROOT_COLLISION，结果表、q8 及 D 任务时窗回调各零次。独立将 D 输入中 c 改成 m2r，三种路线均报 root_collision，禁止结果查询的断言未触发|
|10F.py 的 order_checks，加入只更新 c 且资格仍为真的路径|该探针把上述 goalYY 整组入口换成 goalYU → base，另保留 base 整组、base → goalYU、base → goalYN。24 次均在读取结果表、q8、A 本窗登记或 D 时窗查询前拒绝。两组 24 例有重合，不相加计覆盖。异局 d 使用同名 m2 通过|
|多级父链中的归属、有效修订和权限|c 实令 child 从直达 m3 改为经 via 到 m3。旧件复用报 CHOICE_DRIFT，D 校验旧包报 source_replaced。当前重建同全量，根和差值不动，行动修订及选择封存改变。另以 once 刷新只取 c，恢复直连时反向拒收旧件。via 接 m2r 后两入口均报 ROOT_COLLISION，via 回 child 报 ORDER_BINDING。未用父链和撤销 f 的父链即使有环也未阻断有权集合|
|路线未知、迟发和完整无响应|仅 c 未知时，采用、出现、按期、差为 3/5、3/5、3/6、1/2。仅 d 未知时为 3/5、2/4、3/6、0。均记 route_unknown，保留 c 迟到和 d 按期。只改 f 路线未知时，完整记录仍可证迟发。补齐 g 的全窗无响应后也可判未采用|

**复验入口。** 从 10-cross-match 分别运行 `python3 -IBS 文件名`。10A-check.py、10D-check.py、10AD-check.py、10F.py、10EF-check.py 退出 0，首轮涵盖 A、D 并行修改期间，只作联调。此后在 A `4d1f350628c534b3`、D `1d0e21dad7e54b7f`、F `47d7aa1106a186b3` 重跑 10F.py，再以 runpy 对照执行以下程序。核过这组脚本和 A、D、F 首尾修订一致。

```python
import runpy
F, EF, AD = [runpy.run_path(x+'.py') for x in ('10F','10EF-check','10AD-check')]
for key in ('recompute','route_evidence'):
    probe = EF[key]
    probe(F)
for key in ('check_assignment','check_route_evidence','check_parent_sources'):
    probe = AD[key]
    probe()
```

10EF-check `f84c2da470c2eb91` 核回 18＋10 例、重建 25＋13 点，54 例重复根在结果前被拒。10AD-check `f59a0a22618f00dc` 另核 108 组撞根、108 组路线与时点（18 真、24 假、66 未知）及换父恢复。读第十一版锁包只作内容比对，三段输入、A 数据和 F 向量字节未改，10AD 的 EXPECT 与 F 的成本函数语法树不变。重算教学费用仍为 550/260、排他归集 332，余额账 72、25、3。正文 47 处链接、31 个不同路径可定位。

**边界。** 覆盖离线受托资料与确定性回放，未验证真实命令登记、并发撤权、源服务隔离或实账。F 代码摘要变化已告 E 及组长，后续整组同版签收和独立评审另计。没有更改公开样本、生产工程或任务状态。

## 7　第十四版 · 复核来源之后才读结果 · T032、T033

2026-12-27，作者 `/root/evolution10/f10`。对照第十三版 `29a9fe3c26edd696` 的主会话反例（本地存档）和样本意见（本地存档），本轮只加强 F 对 A 的取证顺序校验及相应说明。第 4、5 节的一次 q8 是当时实测，现版本的成功路径改为首次核实与末验各一次，缺一次、提前、重复或失权继续查均不合格。

|本轮作者复验件|SHA-256|
|---|---|
|[10F.md](../snapshot/specs/009-history-design-review/10-cross-match/10F.md)|`90c38df2f2ff6bbd00d34d0543ef8c0298fe2b2c61c1a290e6e706fb277f3025`|
|[10F.py](../snapshot/specs/009-history-design-review/10-cross-match/10F.py)|`6bec7e150e1416a1099632c77e40429d68a5acf20f2e245417929e5d8e196e8c`|
|[10F-vectors.json](../snapshot/specs/009-history-design-review/10-cross-match/10F-vectors.json) 未改|`6aff7fb9798e850b27bfb13139ae17144b454b2f3716c40ce937e4bddade23fc`|

**先复现。** 在 A `374fdba8`、F `47d7aa11` 时，以 runpy 建私有 A、D、F。先计算 base，再复用该包的七窗。分别在 freeze、seal_choices 返回后把 c 的目标改成 no。两次都先开结果索引、读结果表、复用 a～g 七行并问 q8，才报 PREFIX_DRIFT。另在 seal_choices 后各自改 q1 实收早 1 ms、q2 覆盖下界晚 1 ms、C5 查齐标志为假，三次仍返回包。A 修改后，用旧 F 跑 blind_order 在旧第 428 行报 AssertionError，原断言只容许紧接选择封存和结果信号的一次 q8，漏验末次复核。

**修复与重跑。** `python3 -IBS 10F.py` 在私有资料服务监看实际投影、验证 09 transfer 的阶段和单项授权，逐次核信号、冻结、行动和结果索引、实启点、C5、选择封存及 q1、q2、q8 的顺序。恢复原件后重算与初始包全等。以第十三版锁包只读检查，去掉 blind_order 后 F 语法树保持完全一致。10E.py 和 F 向量字节相同。正文 48 处引用、31 个不同路径可定位。

|检查点|实测|
|---|---|
|正常分支与复用|先建基线，再逐个用基线作为对照重算 18 个登记分支和 10 个内部场景，含完全复用。29 次组包和 29 次对各自完整包独立运行 revisions_equal 每次都精确核序。每次组包只冻结、封存各一次。新取 a 在冻结前多一次 q1，复用 a 在冻结后仍验 q1。两路共同在封选择后核当前前缀和行动再开结果，末验再按前缀、行动、结果顺序复核|
|取证上界|去掉 C5 凭据且只授前缀，资格预览冻结前后各取一次 q1 后停止。仍无 C5 凭据时单取 c 不访问 09。late、lateReceipt 的 q2 只配实启点。withdraw 不读取旧证据文件或 C5，按当期凭据独立核点。其余登记例按每次 q2 核 C5。完整包独立复核没有重复开全组信号或重新封存|
|组包内置负例|新取和复用各做六次。冻结后换目标，或选择封存后换目标，均报 PREFIX_DRIFT。封存后分别换 q1、q2、C5、撤结果权，依次报 VERSION_CONFLICT、VERSION_CONFLICT、CHOICE_DRIFT、DENIED。12 次均未开结果索引、结果表、q8、旧结果行及到场演算|
|只在内存追加的负例|在首次打开行动表时改变 c 目标、c 收报至 1759 秒或 V03 目标。每项分别测新取、复用、独立 revisions_equal，九次均在任何结果访问前报 PREFIX_DRIFT。取首个 q8 后再分别改 C5、目标或撤权，九次均在第二个 q8 前按对应原因停止。另把到达原值提前 1 ms，三次均由第二个 q8 发现 VERSION_CONFLICT。逐次复原后原包重新核对通过|

**同版依赖与结果。** 在 10-cross-match 用 `python3 -IBS 10F.py` 先配 A `0a8b8ba6` 联调，再配 A `e35c3f90ff76fe72`、D `2266bcd0d46af758`、F `6bec7e150e1416a1` 做首尾版本核对，均退出 0。原 18＋10 例局部与全量仍逐项相等，基线采用 4/6、出现 3/5、按期 3/6、差 1/6。教学成本数值保持 550/260、332 和 72、25、3，新增复核读数不能用于推断生产费用不变。

10E.admission_inputs 会读 F 的程序文本。按本节签名重新算得输入摘要 `750b6b386b7eb4646b3666497006b6c9db2623aecd908c38eb63f92943f0949c`，其中程序摘要 `43684b659d7411a4cf1f90ba47e2c6ec50e622127175eded013341781170f05c`。运行 `python3 -IBS 10E.py`、`python3 -IBS 10EF-check.py`，分别退出 0。两次运行前后核对 10C.md `8acf04a473645d37`、10C.py `ab1587a408f015aa`、10E.py `1e487f18aad9c30e`、10F.py `6bec7e150e1416a1` 和 10EF-check.py `f84c2da470c2eb91` 一致。实测 E 五次即时重放，封读后独立复核才回退。组内交叉脚本确认 54 次跨窗根冲突、36 次缺时和 36 次补时、6 次等值换件、18 次异局或越窗、80 次撤权及复授组合均符合预期。

**边界。** 以上只覆盖本地受托路径。未验证跨服务原子提交、消息在途撤回、时钟、真实授权或费用。未改 E、未外发或运行旧试点。独立评审与整版签收另计。

## 8　第十九版 · 同版协议、重算与影子回执 · T032、T033

2026-12-27，作者 `/root/evolution10/f10`。核第十八版 `ca557ecedcf19722` 的主会话意见（本地存档）、样本复核（本地存档）和 [10F 正文 §3、4](../snapshot/specs/009-history-design-review/10-cross-match/10F.md)。本轮处理登记不符时两路重算仍同答的问题。E 期末衔接只在 F 解释与交叉核数，未改 E 或扩展 R-FERRY 方法。

|本轮作者复验件|SHA-256|
|---|---|
|[10F.md](../snapshot/specs/009-history-design-review/10-cross-match/10F.md)|`3993a43123b1c5ba9fc2d6cea5d0fdf3a0aea8f1dd997e150d8f543a93bd2b60`|
|[10F.py](../snapshot/specs/009-history-design-review/10-cross-match/10F.py)|`b33a1109d5d48784c2cdc3ca98b2b52efb8f4f3d4a00dd8b0dc9ea0193fe8f80`|
|[10F-vectors.json](../snapshot/specs/009-history-design-review/10-cross-match/10F-vectors.json) 未改|`6aff7fb9798e850b27bfb13139ae17144b454b2f3716c40ce937e4bddade23fc`|

**复现与原因。** 修订前以 A `e908ddbd`、D `2266bcd0`、F `6bec7e15` 用 runpy 取基线，再单改内存中的 A.protocol.rev 为 V2。首次重算取七点，接旧件时一行未重建，两次结果仍报 V1、差 1/6，协议摘要已换且 compare 为真。whatif 把当前 A 包与旧基线的 D 元数据并列，直到外部比较才失败。两路都照相同的可变输入重算，比较发现不了两路共同偏离登记。取回 d 的原行，最晚实启与实际启动均 1518000 ms，截止和首次到场均 1560000 ms，截止含等约定直接影响其按期结论。

**修订。** 将 32 项 V1 登记约定的规范摘要固定在 F 方法里，另查 A 当次供稿、原在用登记、D 分析约定和观察包的绑定。先核有权，再核登记，完成名单后、复用前、组装交接、统计前、输出前和正式比较前后都须满足。旧件不提前读行动或结果。whatif 还要有原版基线，剔除推演内容后必须与原始观察一致。内部 PREFIX_DRIFT 与 protocol_conflict 都会停止本次重算。读口按在役有权冲突 409、已确认退役 410、失权优先 403 处理。compare 不带资料服务只比较历史件，正式校验由调用方提供 issuer 与 analysis，静态相等不构成交回许可。

**正式自查。** 在 10-cross-match 执行 `python3 -IBS 10F.py`。A `6faa4f57` 时为联调。末次首尾核对 [A](../snapshot/specs/009-history-design-review/10-cross-match/10A.py) `b60fa771a219b18f`、[D](../snapshot/specs/009-history-design-review/10-cross-match/10D.py) `40d9d8e7b514dfb2` 和上述 F 三件不变，退出 0。正文 51 处引用、31 个不同路径均能定位。原 18 组与 10 个内部变体重算同全量相等，基线采用 4/6、出现 3/5、按期 3/6、差 1/6。旧空读、撤权、盲序、同根、末验、回执与计费检查一并重跑。

|检查入口和条件|实测、拒收与恢复|
|---|---|
|registration_checks 的四类持续变化|分别改修订、修订连登记号、截止含等、最小刻度。base、withdraw、late、omit5 的首次、复用和全量，以及从 base 做 whatif 均停。给全量 D 旧包同样停。两份完全相同的旧件不能通过当前比较。恢复后与同版原件一致|
|同源同错、交接与正对照|A、D 从同一个已改截止的源首次装载时，二者相等但不能交回。两个连摘要都相同的错版包、错误父批、错把 late 当作推演原批均拒。名单、组包、统计后和全量比对前改变登记，分别在下一步被拒。独立另列 V2 时五组 V1 均可复用并与同版全量一致。替换成字段逆序的同内容副本也可通过|
|额外内存复验|分别在 A.data.protocol 与 D.DESIGN 的 32 个字段上单独换值，字符串加后缀、列表逆序、整数加一、含等改假。64 组逐一拒绝旧件复用、whatif 和当前比较，逐一复原后恢复相等。四类首次加载变更分别替换 A、D、两者。再分别在名单后、组装后、统计后、比较中切换 A 或 D，均停止交回。无磁盘输入改动|
|E 期末与 J9 边界|附加核数时 [E](../snapshot/specs/009-history-design-review/10-cross-match/10E.py) 为 `b09241d60cae1c82`，A、D、F 同上述版本。用 E.alarm_sample 给 329＋12×6 的期末票，流水实结 401 或 400 加在途 1，首停早 1 ms 仅得各自费用或在途风险，p95 空。恰在期末则均为 401 和 251 ms，费用、时延同时超限，后者另保留在途。原票 92 与流水 401 并存时另报费用冲突。原 92 票单独结算只有时延超限。F.release_inputs 核 J9 所需十根、独立票和费用 104、p95 为 160 ms，逐票遗漏或换 J8 票均拒。F 的 17 字段回执不能抵消监测冲突或单独批准回切|

**边界。** 本轮仅测离线合成案例与算术，未运行旧试点或实施 R-FERRY/V2。真实登记服务、跨端一致提交、实账和真实资料未验证。E 仍由原作者签收，长 10EF-check、原评审题重验与最终整组复审由主会话另核，以上不代签。
