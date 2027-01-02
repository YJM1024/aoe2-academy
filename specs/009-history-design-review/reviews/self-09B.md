# 09B 作者自查与修复

**009 r1 · AOE09-13 · T007、T008 · US1**　[本轮退修及复验见 §5](#redo)。下列 §1～4 为原候选自查。　作者 `/root/report09/author_b`。本次检查[09B 增量裁决](../snapshot/specs/009-history-design-review/09-ai-review/09B.md)，不替代 Leader 内审、专业复审、接手、整阶段独审、框架签收或用户验收。正文 SHA-256 为 `ee5193ac16a14fd188d0fc98176080d4e17b5af3998adf486036e4d61b3efe86`。整包候选由负责人冻结，后续换版须再核下面的实际消费项。

## 1　输入、判据与反查

- 依据为[交接 §4～10](../snapshot/specs/003-design-pyramids/history-review-handoff.md)、[009 规格](../spec.md)、[计划](../plan.md)、[T007、008](../tasks.md)、[共用约定](../contracts/README.md)、[首验范围](../snapshot/specs/009-history-design-review/09-ai-review/scope.md)和[封存来源 09](../snapshot/specs/009-history-design-review/history/sources.json)。只写正文和本记录，未改卡、树、基线、试点或他人交付物。先在正文 §1 列 Q1～Q7 和拒答边界，再按 r14.1 阅读原章、逐问、取数、执行、样例、证据、研究、方向及索引。主 003 现行第九阶段与冻结 source 的 spec 第 229～280、plan 第 111～132、tasks 第 134～167 行逐字节比较相同，正文指向冻结源。
- 按 [09A 原项](../snapshot/specs/009-history-design-review/09-ai-review/09A.md#original) 和 [report 原表](../snapshot/docs/architecture/ai-review/report.md#original)正查。01→01，02→01、03，03→02、03，04→02、04，05→02，06→03、04，07→05，08→05、06，09→04、05，10→04、06，11→01、05，12→06。附录覆盖全部。逐章回到 Q 题、原单元、原证据和 09F 句子。确认整局与单点、方向与综合、单局与长期评价分别保留。章节合并没有取消义务，未找到原表之外可证明为更早用户逐字清单的依据。跨局画像、教学效果、真实调用仍须原门槛。
- 003 FR-060、064 直接查 §2～5，FR-061、063、065～067 从 §6、7 串到相应专题。FR-059、062 的研究与评测依据由 09A 主核，FR-068 待整段复核。009 FR-002、007、008 与 SC-001～003 只查 T007、008 适用部分。新增的替补正例、单毫秒边界、独立组队和经济变体均是设计题。禁止当作 FG-01 原记录、问卷数据或真实效果。

## 2　自查方法及实际结果

以下是静态抽取、逐条阅读和独立整数演算。用 Python 标准库直接读取 Markdown、CSV、JSON，对比原件和断言，未运行项目工程、旧试点、产品服务、模型或他人验证器。

|检查与预期|操作和实际结果|证据|
|---|---|---|
|历史未漂移，条目双向完整|对 history 09 的 9 文件算 SHA-256，9/9 相同。顺序抽取 chapters 与正文的 u 编号，3＋4＋4＋6＋10＋3＋3＝33，唯一且逐一对应。原章和附录 7/7，分项 05a～i 各有可判例、近反例、保留及补查或练习，05j 另判。|[原单元](../snapshot/docs/architecture/ai-review/chapters.md)、[本版章节](../snapshot/specs/009-history-design-review/09-ai-review/09B.md#report)、[九方向](../snapshot/specs/009-history-design-review/09-ai-review/09B.md#directions)|
|每问定位两塔和整卷，链接可用|抽每题比赛、战术行的直接键，组成键、题号、原行三元组，与 09C 反向表相减双向为空。316 个读口、528 条边。逐题首句 ID 与 09F 表同 unit 的首行一致，33/33 可跳。检查表内 106 句锚都存在。正文 113 个本地链接逐条查到文件及显式锚。未据此宣称每句正确或生产可用。|[取数表](../snapshot/specs/009-history-design-review/09-ai-review/09C-map.csv)、[逐句表](../snapshot/specs/009-history-design-review/09-ai-review/09F-sentences.csv)、[报告](../snapshot/specs/009-history-design-review/09-ai-review/09F.md)|
|过程可切段，结算不可逆推|按 E01 两方锚并切复算 8 段，总 1680 秒。按阅读 6 栏合计相同。只撤一轨 [24:18,24:40)，该轨共同窗少 22 秒。E10 入口 110 秒与 F 控制 56 秒分别成立。先遮 E11 仍有两方过程解释和城门旧损竞争解释，撤终局则无法确认胜者与局长。|[E01](../snapshot/docs/architecture/ai-review/evidence.md#e01)、[E10](../snapshot/docs/architecture/ai-review/evidence.md#e10)、[03d](../snapshot/specs/009-history-design-review/09-ai-review/09B.md#u03d)|
|经济、产能、升代严格按原单位|E03 余 180 木、扣未入账预留后另用 20。240/300 设施秒＝80%，并行工作 84 秒，确阻 10。删该段反馈并令忙闲不明，已知分母降为 290，不能判效率提高。E02 两工人停采 60 人秒、并长 30 秒，开研至生效各 130 秒、生效差 40 秒，伤害在后一方生效后 83 秒。|[05a](../snapshot/specs/009-history-design-review/09-ai-review/09B.md#u05a)～[05c](../snapshot/specs/009-history-design-review/09-ai-review/09B.md#u05c)、[E02](../snapshot/docs/architecture/ai-review/evidence.md#e02)|
|军事、操作、情报、空间、应变不混因果|门体净降 61.25%。首轮末车只改为失视，不能维持清除全部。风险与确认到出发分别 28 和 4 秒，仅同次动作的两个参照。两次信息传递各 2 秒。固定出发改通行后，破口差由晚 12 秒变早 12 秒。压门与控渡口交 20 秒，第二批指令早于首轮末车被毁 6 秒，两次接触差 130 秒，不作停战时长。|[05d](../snapshot/specs/009-history-design-review/09-ai-review/09B.md#u05d)～[05h](../snapshot/specs/009-history-design-review/09-ai-review/09B.md#u05h)、[E04](../snapshot/docs/architecture/ai-review/evidence.md#e04)～E10|
|组队与错失机会需独立证据|FG-01 无队友，不适用。独立组队变体补同秒实启，分段 3、5、12 秒，共同作用 13 秒。到场及作用晚 1 秒改为 12 秒。原线净缺 12 木，不能与支援时长相抵。同池并付缺 60，互斥或分池各余 20。仅删送达保留实际到场。错失正例需证明更优且无等效履行，去替补保证退回取舍。|[05i](../snapshot/specs/009-history-design-review/09-ai-review/09B.md#u05i)、[05j](../snapshot/specs/009-history-design-review/09-ai-review/09B.md#u05j)|
|从训练追到同一选择及回读|由 [F601](../snapshot/specs/009-history-design-review/09-ai-review/09F.md#F601) 经 06a、05f、04a/c 回到 E06.a～d，[F416](../snapshot/specs/009-history-design-review/09-ai-review/09F.md#F416) 另对 E08。最晚 1518000，余 6000。早撤四骑少 112000 骑兵毫秒警戒，净损失未知，故只练识别与取证。闭端余量 0，后 1 毫秒即超界。独立转兵支付后余 10 木，延迟到账则差 20，双槽与单槽交付界分别 140000、160000。|[首验出站](../snapshot/specs/009-history-design-review/09-ai-review/bridge.json)、[独立练习](../snapshot/specs/009-history-design-review/09-ai-review/economy.json)、[06a](../snapshot/specs/009-history-design-review/09-ai-review/09B.md#u06a)|
|删除、替换、推演、恢复应有不同输出|逐字段对照 BASE、SIM_START、SIM_SIGNAL、SIM_RELEASE、WITHDRAW、WITHDRAW_FULL、NO_PLAN、RESTORE、LATE_PROOF。见 §3 漂移记录。拟启改晚只改预计差，首次可动改晚资格转 no，均预计晚 4000。删送达未知仍留 22000、12000，删计划只留破口差。撤权、反查和导出拒绝向量均 403 无 ref/data。重授权仅恢复允许阅读。|[09B 改判表](../snapshot/specs/009-history-design-review/09-ai-review/09B.md#change)、[程序向量](../snapshot/specs/009-history-design-review/09-ai-review/09D-vectors.json)、[消费向量](../snapshot/specs/009-history-design-review/09-ai-review/09E-v1.json)|

## 3　失败、修复与复验

1. 原样例把 24:18 下令写成开工，马厩工作窗及靶场投入又可能被解读为新增、总量与已产出。逐项对 E03、04 未找到所需开工、全量设施和产出关系。修 02b、02d，补 03b 不自动关联 b1 和 b2。复读现有 F207、F208 及后续生产叙述，保留两座有记录与已下令，未将时间差 6 秒写成实启差。
2. 原 E02 和协作例有时间名义混用风险。修 05c、05i，补 05b 的扩建完工与首件反馈分开、05a 分子同窗、05g 全图假设、05h 的 E02 依据。复验不填无证净研究历时，未补实启时 12 秒仅为承诺至到场。05j 首稿的“未采用或等效履行”有歧义，改为两者均未发生才满足此条件。代入已等效履行应拒绝指责。
3. 并行编制时，初稿按旧版 MISSING_DELIVERY、k23、d 和 F1-missing 取送达撤回。实读更新的 09E 文件后发现票和父版已经改变。修 §6、7，将只撤送达改为 WITHDRAW、w/k09、F1-withdraw/R1-withdraw，整撤用 WITHDRAW_FULL、x/k23、F1-full/R1-full。两张补回票只接前者水位 2。E08、E09 改为事件级引用。复验解析正文两段 JSON，对照原局 F404 的四个前缀原子，BASE 的 10 个引用与 WITHDRAW 的 9 个引用、身份、权限代次、请求字段、窗口计数、差值、修订、缺值均与同名向量或 09D 计算对应，旧票残留为零。
4. 初次跨表断言把 09D 的 late_signal 与 09E 的 SIM_SIGNAL 缺口数组直接判等，实得一项对三项。程序题仅列期限后通行，报告还要列替补和反事实结果。补 §6 对应范围，再验两者均含通行缺口且报告保留三项。LATE_PROOF 则为新事实，另验无预计差、实到 1582000、无假设越期通行缺口。不能因时点相同把两次结果混成一类。
5. 接手包要求固定原 003 输入，初稿链接指向在途主稿。切换三处至冻结来源，逐段比对见 §1，复验正文链接与单元对应。09F 逐句表在编制时由 105 变为 106，复核时重新从表取当前集合，未以旧句数验新表。

6. 初稿未说明 bridge 的 game-ms 与 09E 的 game_ms 映射，以及读者后验附栏与编辑员订正摘要的字段层级。已在 §7 明确时钟不换算、两处均消费 data.response。复查 09D、09E 更新后向量，重验算例、引用和两条恢复路径。

## 4　范围与交接限制

- 手工核对与静态复算限于本轮任务。最弱处是从观察到因果解释和可迁移练习，尤其原岗威胁、替补价值及提前到场战果仍缺证。比赛及战术专题补具同版可见轨、原任务与实际回执前，只能使用有据分支。04d、05j、06a 及摘要须在补证后重跑，10、11、13 不得消费缺证归因。
- 未执行真实模型、费用和时延测量、真实鉴权、实战教学盲比、工程联调或页面实走。原型不适用本专题。拒绝与恢复仅对照输入输出设计走查。09C 表中未核准生产项不代签。整包任务状态、查漏、开发接手及后续各层评审由负责人另核。
- 此轮抽查输入摘要前 12 位为 09C-map `16ab6e1c1cc5`、09D-vectors `e01212c4a18e`、09E-v1 `0dfdda5ea62e`、09F-sentences `4f093e2fa517`、bridge.json `3baa8069441e`、economy.json `3abff9fe2d87`。仅用于辨认本轮核对时点，最终证据以同版冻结清单及复核为准。

<a id="redo"></a>
## 5　T018 第一轮退修及原作者复验

**作者与版本。** 009 r1，T007、008，原作者 `/root/report09/author_b`。原候选 `621c77db29796892d26531376d9bfc20b4fbe5769ac1fd2eb6b966678fdf8226` 被第二层退回，见教练（本地存档）、编辑（本地存档）、执行服务（本地存档）、事实（本地存档）意见及原自查（本地存档）。旧稿的链接与结构检查没有发现以下专业问题。本次修订 [09B](../snapshot/specs/009-history-design-review/09-ai-review/09B.md) 的 SHA-256 为 `9ca9c26c1d87196d2e5581810d330e9cf7d2059c72c2b9d02a965212de30cb2d`，整包摘要另由主会话冻结。

**方法与盲点。** 从用户问题和评审反例先写必要结果，再核原证据、与 C、D、E、F 作者对齐各自的实际消费口。独立整数演算、读取 JSON 和 CSV 做断言，未运行服务、工程、旧试点或其他作者脚本。检查的是本篇约束、样例及关联数据，不能等同于检验所有程序分支。以下每条均保留旧误判、修订方式和实际复核结果。

|退回原因|修订、预期与复验|
|---|---|
|提前控制 F 和重合 20 秒仍可能错过援军。旧训练未问具体经过哪一段|[截击复测](../snapshot/specs/009-history-design-review/09-ai-review/09B.md#intercept)把分兵时的可知材料、全图控制、特定对象受阻、直接截击及净收益分开。实算 1512000＋18000＝1530000，早于 1534000 至少 4000。领先压门 16000、交叠 20000 仍不能截住该队。另验 [1533000,1535000] 待核、[1535000,1536000] 只证时间可及，生效同刻无序待核、结束点 1590000 已无效。F616～618 实有对应句，ASK_B 只有本席两个依据，ASK_B_EFFECT 为未证拦截。|
|按显示位置重取可能把 E11 泄入 03d，原来只比整句与题号|[分句复核](../snapshot/specs/009-history-design-review/09-ai-review/09B.md#claims)分别核 display_unit、主生产 unit、分句 unit 和 phase。逐条将 342 个 segment 按顺序拼回 109 句，逐字相同。E11 所在分句均为 reveal，没有分配到 03d。F215、F313 展示 02a、03d 而主产 01b。F611 主产 07c，三个分句按 06b 假设、07c 过程、07c 揭晓分列。|
|F315 的目标和马厩依据、F216 的生产段、F602 的可离岗依据漏绑，F409 和 F509 误删独立部分|按 §6 的预期，分别撤 E03.a3、E03.a4、E05.goal、E06.b、E08.accept、E07.receipt、E06.d、E08.scan。从 [09F 分句表](../snapshot/specs/009-history-design-review/09-ai-review/09F-claims.csv)查到直接依赖分别为 12、11、7、68、2、10、43、4 条。八组指定应撤和应留集合逐一断言。两设施均影响 F216.1、.2 和 F315.3，目标影响 F315.1，路线表影响 F416.1、.2 和 F602.1。仅撤受理命中 F409.3、.5，.1、.2、.4 仍在。撤确认后 F509.1 仍在，撤送达保留 F509.2、F404.3、F412.2、F413.1。另设 5 秒前置，准备不损警戒时差为 23 秒、92 骑兵秒，原收报至实启仍 28 秒。|
|覆盖端点代替完整扫描，目标形成或路线表未知时仍可给出早期余量|[资格与分段](../snapshot/specs/009-history-design-review/09-ai-review/09B.md#timing)增加检索状态和早期时界。读 C5.1～6 及最新 D、E 表，按共有判定字段核 gap、unscanned、interrupted、ambiguous 四例，均 yes/unknown、[0,0]，独立窗外实启仍 1540000。F516.2、.4 和 F518.1、.4 命中 E08.scan，F516.1、.3 与 F518.2 不受单撤扫描影响。D 的 positive_in_gap 为 [1,1]。late_plan 为 no/na，early_signal 为 PREFIX_UNAVAILABLE，未知是否含等的迟到题为 no/na、latest_ms 为空，恰好相等题为 unknown。S 的 42 秒只读 E06.b。|
|缺计划、取消、异议回查、分席追问和同键重放不闭合|逐例查[追问](../snapshot/specs/009-history-design-review/09-ai-review/09B.md#interactions)与 [09E 报文](../snapshot/specs/009-history-design-review/09-ai-review/09E-v1.json)。缺计划父版仅加假定期限，D、E 均 yes/in_window、预计差 −6000，E 无实绩计数。取消成功后 410，已提交抢先 409。异议 i1 的修改与维持两支分别能查到 revised、upheld，冲突 409、越权 403。SUBMIT、WITHDRAW、RESTORE 各自重取的请求和回执逐项相等，失效重取 410。示例 BASE 现有 11 个依据含 E08.scan。WITHDRAW 以 BASE 为前序，9 个依据不含扫描。|
|盲题和拟发包缺原岗、归属与路段，原自查只验引用|模型示例 evidence 与盲题 cues 逐项相同，实际片段有玩家一西坡四骑警戒、玩家二三骑动向、近路经渡口和有效送达，不含赛果。按 §7 仅把警戒改成待命，原“失去警戒力量”就缺证。拟发包无实际回执，示意验收为 blocked_no_receipt，不作模型已通过的结论。|

**同版与缺口。** 复验 r14.1 九件与冻结表相同。33 个 u 锚与原序一致，九方向仍各有近反例，展示链接 33/33 对应，正文 127 个本地链接可定位。原文直接读口 316 个、528 条键与消费单元关系同 09C 表相符。重跑 §2 原有时窗、两席、经济、协作和变参的独立整数断言。此次读数对应 C-map `16ab6e1c1cc5`、C-vectors `58cb198f2491`、D-vectors `5f0074ae238d`、E-v1 `086a09c4d6d5`、F-sentences `05e58aac2823`、F-claims `5f83c57eff49`。交回前 F 表更新至 F-sentences `fac8f2f8d336`、F-claims `64cd0e184ade`，再验 109 句与 342 分句逐字对应、三处分层、八组撤留及 33 个展示链接，结果不变。未判全包同版，未核 C/D 实际扫描传递程序、E 的通用验证器和服务并发、F 每句全部可能反证。该轮仅重审被退回的设计依赖及有关向量。后续制包若上述材料变化，须重新核对应字段、撤证和引用。西坡原岗价值、玩家二通过时界和护卫下限仍无实战依据，只能作条件练习。未代签新一轮专业复审和开发接手。

<a id="redo2"></a>
## 6　T018 第二轮退修及原作者复验

009 r1，原作者 `/root/report09/author_b`。第二轮编辑复验（本地存档）退回候选 `36484358d7b8200c081e9f88494c3011957dd10b3d51c35867e6ac4e4cc7f30b`。原自查（本地存档）逐字保留。本次 [09B](../snapshot/specs/009-history-design-review/09-ai-review/09B.md) 的 SHA-256 为 `32e632a896a13cb8e5602032733da13082e11058c1c2a08d9322eb374af9378d`。

**失误和修订。** 上轮只复算起止时差，漏查“途中无中断”及“全程未改道”分别需要什么证据。旧分句表单撤 E08.journey 仅命中 F411.2，旧 B 还将 ASK_B_EFFECT 的启动选路写成实走。按[原始记录](../snapshot/docs/architecture/ai-review/evidence.md#e08)先列出中途改令后重启、连续行进但改道两种反例，重审 03c、04、05、训练、撤证和读者视图。依[行军判据](../snapshot/specs/009-history-design-review/09-ai-review/09B.md#journey)逐项抽掉依据，再查分句和报文。以下为独立整数运算、JSON 与 CSV 静态断言及原文核对。

|预期与方法|实际复核结果|
|---|---|
|保留四骑同一任务的起止记录，分别移去连续性、路线表、启行或抵达|原件 E08.start 只有启动选 S，E08.journey 只有无中断。结合任务根、启行和抵达可计连续行军 42000 毫秒。再有 E06.b 才能核表及比较假设的 18000 毫秒，差 24000。全程路径始终未证。单撤无中断，仍可核两端相隔 42000、交接晚 22000、破口晚 12000，行军时长及两项比较均空。只撤表值仍有连续行军。只撤启行仍有两项晚到差，撤抵达后三项时差皆空。|
|沿[分句](../snapshot/specs/009-history-design-review/09-ai-review/09F-claims.csv)反查每处复述，核保留邻句|349 个分句拼回 109 句，逐字相符。单撤无中断恰命中 F310.6、F411.2、F414.2、F414.3、F510.1、F513.2、F611.2、F612.2。F310.5、F411.1、F412.2、F413.1、F414.1、F414.4、F516.3、F612.1 与 F612.3 独立保留。首次核对仍按合句要求 F612.2 读取 E06.b，断言失败。核实拆句后行军评价取同根、启动、到场和无中断，F612.3 另问信号和启程，改按两项分别复验，均符合。|
|按[报文](../snapshot/specs/009-history-design-review/09-ai-review/09E-v1.json)的 refs 限制[读者视图](../snapshot/specs/009-history-design-review/09-ai-review/09B.md#handoff)，不能借完整版补缺|BASE、WITHDRAW、WITHDRAW_FULL、NO_PLAN 均只证按 S 启动和至抵达相隔 42 秒，不能附行军时长、核表、行军用时比较或全程路径。NO_PLAN 另缺交接差。内层 after 的原值、差值和四个空项逐一核对，编辑订正摘要也核了独立两差。ASK_B_EFFECT 仅可取启动选路，未给抵达，不能出两端差。|
|协作另题分开承诺、实启、连续性。独立裁切满人口窗，检查 F504|承诺 108 至到场 120 相隔 12 秒。另给 108 实启仍需同一次调动无中断方称行军。共同作用 13 秒，到场延后 1 秒变为 12 秒。两马厩分别与 [844000,874000) 取交，按忙、阻、闲得 a3 为 20、10、0，a4 为 30、0、0 设施秒。全段空闲 26＋24 均在该窗后。单撤 E03.pop 命中 F504.1～.4、.6、.7，独立总空闲 .5 保留。|

**范围。** r14.1 九件摘要、33 个单元与展示定位、正文 132 个本地链接和两段 JSON 已复核。取数时 09F-input `06fc182eb25e`、09F-claims `8f4720cc3c93`、09F-sentences `4741250cb38c`、09E-v1 `20984dca1081`。未运行工程、其他作者脚本或旧试点。未获得全程未改道证据，未验证真实对局与服务行为。此处只复验本次退修关联项，最终制包同版及独立验收仍由主会话另核。
