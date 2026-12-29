# 16D · 怎样比较当时的选择

T010 · US3 · FR-007 · SC-003。承接[候选与硬条件](options.md)和[当时窗口](opportunities.md)。按 [F45、B4](../../docs/delivery/v2.1.md#f45)、[原始例题](../../docs/product/DECISION-LAB.md)及[历史反例](../../archive/decisions/v2.1/verification.md)核算。输入、字段和验算向量见[评价契约](contracts/evaluation.json)。

**给学员的第一层结论**　获准讲评后，若决定现在建，四个有教学分的点里，均衡目标、可承担高负荷时选 C。只能承担中负荷时，选 B，C 留作练习。若优先保持发展，选 D。对“现在值得建吗”仍须保留判断。另有 44 格按题设可以尝试，维持与本窗不投也有依据，缺少同口径收益。可先查哪些作业受影响、对方能否转移，以及自己会耽误哪项任务。

## 1　送评和返回

1. **先封候选。** 用 [A.context、A.read](contracts/decisions.json) 和 C.window 复核题版、主体、可见前缀、决策者、目标与时域。接 [options.run、seal、assessmentInput](contracts/options.json)，逐行核同版 seal、row、选定时段、硬条件、执行者、资源和引用。原位召回独立封存后才接 posterior。只按当时的 attempt 评当时选择。land 和 achieved 另授权单列，不能提高当时评分。未授权不提供这两个字段。
2. **核准用途。** 发现机会不自动授权讲评。盲题禁止下发排名、分项、负荷提示、原位、反例、计算报错差异或可探测答案的请求。T1 必须确认首答、获准揭晓且内容许可有效，另签 siteReview 才取 [lesson.sites](contracts/fixtures.json)。时界至 740000/0，三处作业点仅有坐标，不标资源种类。t.order 只证 725000/1 下令。T2 走独立的 checkReview。两题的隐藏变体见[前置复算](proof/preflight.md)。
3. **固定比较口径。** job 绑定上下文、题版、机会、候选封存件、范围与成员、规则、基线、时域、目标和权重版、情景、个人能力、风格、分支修订。坐标、身份、有效时段和数量都要同源。sites 只回答原题的四点问题，all 保留该题全部做法，另选一组须显式标 group 与遗漏。行内 option 指向 options.row.id。assessment 以 A.Ref 引用同上下文封存的 options.assessmentInput，原键取 run、seal、row、conditions、band 与能力版的完整组合，另核表、修订及字段路径。个人演算改时后另建候选并保留原行引用。每个候选在每个情景中占一行，含失败、未知、未估。不能把已估子集第一名说成全体第一。
4. **分开两张表。** value 按题设能力和场景的硬条件比较局面价值。personal 再按本人负荷、动作时长和并行承诺重查。动作变慢若改变开动时间、占用或路径，交 T009 重建该条件下的新候选，旧表只以原题身份保留。两张表分别算覆盖、支配和后悔值。训练给超出当前能力的有效候选、先修条件和退路。行为参照另取相同机会样本。
5. **按证据返回。** 行上记录原值至贡献、反例、未决条件和退出动作。结果带可比成员、排除原因、未估项、区间、脆弱条件和下一次补查。单一明确领先用 single，可能互换用 group。关键缺项、候选覆盖不全或没有同口径依据用 abstain。只有范围完备且逐项明确失败才用 noFeasible。不可用为内部 unavailable，对外按宿主统一拒绝。保留和暂不投入是候选，系统弃权不替学员选择其中之一。

**记录检查。** 再次使用结论前逐层核对引用。成员指向本次封存集合。同一 job、option、world 只有一条当前 row。行内 reaction 记录该候选触发的反应。后悔值按评价对象另存，禁止从共享行取。合法可比行的 terms 按固定顺序每项一条，对应同一权重向量。每条必须有同版证据或显式假设、计量单位、误差来源和适用边界。无效引用、版本或单位冲突立即停用该判断，补证重算。已证失败、暂缺必需材料、未提供估值分别列入 excluded、unrated 中的“缺证”和“未估”，不可用同一灰色横线掩盖差异。结果的 covered、unrated、excluded 按候选分区。任一未排除情景评不全，整行只供条件比较。授权不含个人档案时，撤个人结果，不影响另获授权的局面表。

**分开记录比较结果。** [evaluation/2](contracts/evaluation.json) 的每个 result 只属于一种 population。每个版本的 result.rows 对每条引用行在 result.regrets 恰有一条记录，按结果号、修订和行号唯一定位。获准并列存储时，同一行可在两个结果中分别计算。逐条核 population 与父记录一致，competitors 只含同 job、同 world 下该对象的可行行键。按相同范围重算最佳可行分 best、后悔 amount 和每个候选的 maxRegret。排除行的 amount 用 notApplicable，注明失败条件。缺关键证据或备选未估用 unknown，不能给出受影响的最佳分和最大后悔。并列最优可有多个 0。旧版单值后悔、共用响应或缺系列依据的数字不得直接升级，须按原始许可重新演算。

## 2　V1 · 同题四点与目标反转

输入是 T1 红方 724000/1 的 t.signal、t.grid、t.crew、t.stock。按原条件开动。通过 T009 后，按坐标和 tableKey 双重匹配。每行均由红方工人 −7#1 从 (1,3) 出发，准备 2000 ms，走最短路，建造 6000 ms。先锁 20，再占 60，余 20。期间同一人不可另派。对实际被耽误的工作和回收条件均无证。下表时间是演算值。

|点与坐标|最晚开动 / 完工 ms|五项有利分，依次为限制、及时、保全、发展、后续|负荷|均衡|发展优先|
|---|---|---|---|---:|---:|
|A (3,3)|730000 / 734000|86、88、76、78、72|中|80|77.70|
|B (4,2)|728000 / 736000|94、96、89、85、91|中|91|87.50|
|C (5,3)|728000 / 736000|100、98、94、86、97|高|95|90.15|
|D (3,5)|728000 / 736000|62、72、93、97、96|低|84|93.25|

**手给值的边界。** 原量就是历史作者手给的 0～100 有利分，恒等映射。仅在此题固定条件下算术精确，真实误差与物理分项未知。A 早完工 2 秒，手给及时分仍低于 C，足以检出用路程替换分项的错误。C 的 95 只表示教学表均值。实际胜率、常见程度和是否值得投入均不能据此推断。

- 权重依次为均衡 (20,20,20,20,20)%、发展 (5,5,15,60,15)%。存整数基点，1 个基点为 0.01 个百分点。拒绝缺项、负值、布尔、非整数和总和不等于 10000 的向量。每项贡献＝归一分 × 基点 ÷ 10000。保留有理数到最后，显示再舍入。D 的发展分为 3.10＋3.60＋13.95＋58.20＋14.40＝93.25。D 比 C 少 38 点限制和 26 点及时性，多 11 点发展，发展一项多 6.60，足以抵销其他四项共 3.50 的劣势。
- 高、中、低上限分别允许全部、A/B/D、仅 D。均衡下依次 C、B、D。发展下均为 D。上限未知时不发本人首选。只改负荷上限，C 的均衡价值仍是 95。中负荷练习可先走 B 的路线，复核余量 4000 ms，再在高负荷假设下对照 C 的第二处作业点。控制权、库存或通路变化时先停，复核原条件。无更近的已证替代就保留。未给退款规则不承诺全退。
- **同一备选，两种后悔。** 均衡目标、中负荷上限，B 的共享价值为 91。局面表 A/B/C/D 的最佳值 95，对应后悔 15/4/0/11。个人表只有 A/B/D 可行，最佳 91，三者后悔 11/0/7。C 仍在个人表列为超负荷，后悔不适用。B 的两条后悔分别是 4 和 0。把局面值写入个人表、删个人表中的 C 或用 C 参与个人表基准都必须拒收。
- **支配只在相同比较维度成立。** 对每个相同情景和必要维度，甲的下界均不低于乙的上界，且至少一处严格高，才证甲支配乙。成本和负荷反向。必须同样可行，有缺项不判。五项价值上 B 压过 A，C 压过 A、B，D 与 C 各有得失。再要求负荷不更高，只剩 B 压过 A。若另比实际完成时间，A 仍占优。保留原位、被压过项和反例供展开，禁止按某一目标删原始行。
- **沿两套权重的连线。** 取发展权重占比 λ∈[0,1]，其余为均衡权重。高负荷时 C−D＝11−14.10λ，交于 110/141。中负荷时 B−D＝7−12.75λ，交于 28/51。交点两侧先报精确次序，再做稳定性检查。这里用连续参数解析求交，操作控件按实际基点复核。
- **微调反例。** 对任一有权重的分项向另一项转移最多 100 个基点，遍历所有有序项对。差值随转移线性变化，查零点和可转上限即够。只要竞争者能追平或反超，保留并列并指出所需权重。该范围是验算参数，实用阈值待校准。取 (830,830,1610,5120,1610)，C 为 91.217，D 为 91.215。从限制转 1 个基点给发展，变为 91.2156 与 91.2185，结论为 C、D 接近。不能依显示整数打破平局。

## 3　V2、V3 · 改格、改时和未决信息

|变更|立即撤回与可保留内容|恢复与负控|
|---|---|---|
|C 上移至 (5,2)|先撤该副本的 95、名次和依赖推荐。到达 731000、完工 737000、余 3000 ms。作用仍有 13 格，增减各 5，仍覆盖 (5,1)、(6,3)。新点可尝试，缺估值|向右至 (6,3) 为作业点，禁建。遮一格占用时隐藏有、无人均未知。撤销须重新核同条件、授权和当前代次才可重新取 C。原局与其他分支保持原摘要|
|改假设开动为 725000|按时格从 48 变 42。即使四点都能按时，也撤该假设下的旧手给分。改为库存 80 恰够，79 则少 1，均已偏离原条件|只改未来令的落点、时间、是否下令或未见前史，重新从当时前缀复算，四点题设值不变。只改变获准的后验描述。改 756000 之后的作业身份不能影响首题讲评|
|不改点但改目标、能力或反应|仅换权重可重新加权。仅改能力上限重算个人集合。若换情景、信息、主任务、规则或时域，重查受影响的原量。T1 未给不同对手反应的分项，不能沿用四点表|同版 hold 与 skip 均留 80。前者最晚到 731000 复核一步格，后者本窗退出。probe 缺侦察、路线、回报与代价，redirect 缺换法和任务条件。不可用零成本或中间分补齐|
|T2 只问时间|760000 起，截止 776000 含等时。核查 12000＋下令 2000＋切换。切换 0、2000、3000 时余 2000、0、−1000 ms。前两种 attempt 未知，末种失败。不得据此派人|缺人手、新预算与足以改变后续的分流依据。迟到时保留，拟换更近点须重查路线与耗时。切换时间计一次。另授后只知 772000 在 (5,1) 当时无人，(4,5) 未知。五人去向、是否停工仍不明|

**更新次序。** 先撤受影响的显示、可访问文字、命中与解释，再按授权前缀 → 硬条件 → 原量 → 分值 → 比较组 → 后继及讲解重算。依赖含未命中查询、候选版本、世界、范围和分母。位置或能力只动一行也要重算涉及该行的群体结论。交付和点击都重核 A.bounds、read 请求、选段、快照与分支版本。旧响应丢弃，不覆盖或清除新代。失权清除整条关联显示、缓存和在途结果。新授权从头投影。E 只接假设及预算引用，F 取当前合法证据和反证，G 管揭晓与曝光，H 展示可比范围、未知和退出。评分服务关闭时仍可看获准证据、时限与退出步骤。

## 4　V4 · 两项负荷的历史反例

[TEST-tech.B4](../../archive/decisions/v2.1/verification.md) 取负荷越低越好。两点 X=(2,8)、Y=(8,2) 的代价为 8−6w、2＋6w，w 是第一项权重。w=0、1/2、1 时，依次 Y 优、相等、X 优。w=0.49999 时为 5.00006 与 4.99994，精确值仍是 Y 低。临界建议保留并列。此例不与五项教学分相加。

一般地，点 (a,b) 的斜率为 a−b，截距为 b。两线同斜率时核截距。将 Y 换成 (3,9) 为平行无交，换 X 同值为全程并列。其余取截距差除以反向斜率差。Y 为 (4,9)、(3,10) 时交点分别为 −1、2，均越界。换 (2,9) 只在端点 1 相等。只有严格内部交点且两侧可行、优劣交换，才有范围内反转。缺一输入不求交。多方案还要验证交点两侧确在最优组。

## 5　V5 · 从原量到建议

以下是一道独立合成算题。原量、归一锚点和对手信号见契约 rules.raw 与 bench.V5。与 TWR、FG、SG、乙局无状态继承。给定时域 [0,30000) ms，相同初态、同步选择。K 沿原计划值守，不增派。P 在时刻 0 增派 1 人和 10 件器材，恰好用尽可派人手与器材，至 20000 结算。在本题假定初始派遣、路径和接应条件已核，只有这两种互斥做法。器材只有 9 件则先排除 P。

### 五项如何取数

对有证原值 x，分数为 100 × clamp((x−差端)/(好端−差端),0,1)。两个锚不能相等。区间两端各算后重排。这里的固定锚仅用来检验计算。正式应用须按问题、单位、时域和版本事先冻结，记原行、公式、误差和饱和原因。新增弱选项不能平移其他分数。

|分项|原始依据与方向|V5 差端 → 好端|反证及处理|
|---|---|---|---|
|限制可用作业|按同一组人逐人合并同刻可替代工作区间，裁入目标窗。基线可用人·毫秒减方案可用人·毫秒，越大越好。转采产量按资源另列|0 → 10000 人·ms|离开一处仍可在另一处作业。转采间隔无证则报范围。不可把同一人的重叠时间加两次|
|及时生效|目标可用窗口的较早关闭时刻减最后必要环节生效时刻，越大越好。截止、路线和规则先过硬条件|0 → 10000 ms|到达不代表生效。拥堵或迟报跨越硬截止，撤确定可行结论|
|保全投入|新增投放减已证可收回量，按种类计不可回收量，越小越好。另列暴露时段、支援能否赶到、撤离代价|10 → 0 件|退路受阻或回收率没依据，分情景或未知。不同物资无换算依据不能求和|
|保持发展|各关键生产、升级、扩张节点相对基线的非负延后取最大，越小越好。逐资源另报必要底线的最大缺口及持续时间，硬底线先拦截|10000 → 0 ms|人手调走已反映在生产延误中，不再扣一次人员损失。无完成上界时只给下界|
|可转下一步|同一后继检查点按目标、机制、关键占用和退出方式归并，通过硬条件的不同计划类数，越多越好。另列最好退路|0 → 4 类|同义指令、近邻落点不得扩分。未查完只给已证下界和可能上界，未知不得当零|

**去重。** 每次损失用分支、主体代次、资源种类、因果事件和覆盖区间登记，重叠区间先切成不重叠段。每段只有一个计分归属，其余作为证据或约束。例中限制计对手工作，及时计独立的己方联络接通，保全计器材净损，发展计后方生产，后续计另一批任务的有效选择。若把接通时刻换成已计入作业损失的同一延误，撤重复项，待重新定义目标权重。不可自动挪给其他分项。

### 信号、对手选择与演算

**共同策略，逐行响应。** world.id 固定同一情景，含 policy、策略修订、触发规则与共同条件。不同初态即使同策略也要另开情景。每个 row.reaction 与其父行的 job、option、world 完全一致，单独保存信号、收报、延迟、应对窗、可用资源、路线、实际采用的应对方式和首次动作时间。所有响应在本例都是条件演算。无信号有正证时 signal 记 none，received 和 firstAct 记不适用。收报但维持时保留收报，首次新动作仍不适用。无须检查动员时资源为空、路线省略，须给原因。收报未知且影响结论用 unknown。手给表未设应对模型时，world.policy 指向固定题设，reaction.response 标 notApplicable。不能把未建模当作对手维持。

- 决策者在 0 时只知道假设，不知道对手会选哪条。用同一对手策略分别作用于 K 和 P。K 不触发接近信号，三种策略均维持。P 使对手于 8000 收到接近信号，反应延迟 3000，容量 1、路线可用，恰能赶上唯一应对时点 11000。此时可以不变、规避或反制，后两者互斥。10999 动作过早。延迟多 1 ms 或确认整窗无信号，仅可维持。收报、路权或延迟未知时，列条件分支，不把未知当作不变。
- 例如同一规避策略下，K 未触发，对手维持，P 触发，对手于 11000 规避。两者仍以同一 world 比较，K 得 58、P 得 65，K 的后悔为 7。把 P 的收报填给 K、只按实际应对方式配对、把 K 的三个策略行合成一条，都将错算或遗漏后悔。下表 K.any 只将相同原量合并展示。核卷时三个策略各两行，共六条。若响应延迟多 1 ms，各策略下的 P 均改按 P.stay 的条件算。
- 对手 1 人在 [10000,20000) 原可作业，K 保留全段。P 下不变则全段受限，规避后 3000 ms 可在替代点继续，反制后 1000 ms 可恢复。恢复时刻分别为 20000、14000、12000。限制量为恢复时刻减 10000。己方联络截止 20000，K 于 16000 接通，P 于 11000 接通。器材期末回收、后方完成与后继许可表均是各情景独立给出的假设，后方原定 18000 完成。后继在 20000 逐类核可用，重复同类只计一次。
- 以下按 K.any、P.stay、P.avoid、P.counter 逐行复算。各分项单位承上表。规避时 P 的限制分 40，加上其余四项为 325，均衡得 65。没有任何一行代表实际比赛结果。

|策略作用后的候选|原值|归一分|均衡|发展优先|
|---|---|---|---:|---:|
|K 三种应对相同|0、4000、0、0、2|0、40、100、100、50|58|84.50|
|P 不变|10000、9000、1、2000、3|100、90、90、80、75|87|82.25|
|P 规避|4000、9000、1、2000、1|40、90、90、80、25|65|71.75|
|P 反制|2000、9000、8、6000、1|20、90、20、40、25|39|36.25|

### 区间、后悔和弃权

1. 每一策略内只比同权限、同条件下的可行成员。不可行项不补低分，未知项不塞入分母。若中途失败是合法选择可能带来的后果，保留损失和撤退计划，不能事后剔除坏情景。若某一情景初始就缺行动所需的硬条件，只给条件表，跨情景推荐须在每个未排除情景均可执行。
2. 先算同一情景中各项贡献之和。相关误差按同一假设向量一起变化。只有逐项上下界时用保守包络，明示极值未必共现。每方案的跨情景范围取最低下界至最高上界，最不利合理反应是使本方案得分最低的可行策略集合。没有概率就不给均值。若可能存在未覆盖反应，范围和后悔只覆盖已列情景，放弃无条件排序。
3. 每一情景后悔值＝该情景最佳可行分−本方案分。取最大为最大后悔。区间时对同一可能世界逐个算再包络。只有独立界时，用其余可行方案的最高下界减本项上界、最高上界减本项下界，两端分别与 0 取大。单项且覆盖完备则后悔为 0。缺关键成本或可能竞争者未估，撤全体后悔。只准给明确子集的条件值。
4. 均衡下 K 的范围 [58,58]，P 为 [39,87]。按不变、规避、反制，K 后悔 29、7、0，P 后悔 0、0、19。最坏后悔分别 29、19。P 最怕反制。若只按最小最大后悔准则 P 较好，默认仍并列，须查反制路径。证实反制不可用而仍可规避，P 最低 65，超过 K 的 58。若优先发展，K 的 84.50 超过 P 最高 82.25，此时不增派胜出。两案最大后悔分别为 0、48.25。
5. **不稳就并列。** 固定权重，保留上界不低于最高下界的方案。再把第 2 节允许的微调中可能追平的方案列作风险提示。对唯一领先者逐一检查与对手在每对情景上下界、每种转移两端的最小差，任一非正则不发唯一首选。若本来已重叠，保留并列并列出各项缺口。例中单看规避，回收改成 [4,9] 件，P 的保全分 [40,90]，总分 [55,65]，与 K 重叠。K 后悔 [0,7]、P 后悔 [0,3]。查实回收至少 6 件，P 才在固定均衡权重下严格领先。删回收记录而没有可用的窄界时，按本题关键缺项弃权。新节点另定期限与基线，父子分不相加。

## 6　V6 · 个人能力和常见行为

**先确定能力证据。** 按本人授权、同设备和版本、相近任务与并行负担分组，存日期、样本数、漏测、选择后未执行及原因。判断延迟取信号可用到明确选择，切换恢复取切线到重新能操作。稳定度看计划能否持续，熟练度看路线是否独立走对，协作看对方确认后能否按期到位，另核设备和可用注意时间。分母取全部符合条件的机会，缺测单列。缺必需能力依据不给无条件推荐，可明确选择有版本的试用假设。风格只影响显式偏好与解释，不能绕开硬条件或偷偷加权。

- 对每一同时段，既有任务并集加新增任务不得超过已证容量。按动作依赖图把判断、切换与恢复插到相应时点，能并行的按最晚完成者，串行相加，同次切换不得已入路径又入画像。时间范围跨界判未知。任务超限或确定晚到判失败。仅需单人时协作项注明不适用。试用能力与实测记录并列，不能用一档分数推断耗时。
- V6 为独立教学试算。2026 年 11 月的虚构 10 次完整记录，设备 M、两线、稳定 8/10、熟悉 9/10，恰达本题门槛。假定一轮判断和一次切换，分别用最近秩第 90 百分位，即排序第 9 项 250 和 1200 ms，共 1450 ms，在 1500 ms 内余 50。减少 51 ms 就晚 1 ms。分项分位数之和仅作试用时长，不能声称联合成功率。换设备未重新测、缺个人记录或改成需要未证实协作，撤个人结论。

**另算参照。** 支持 1400 至 3000 每 200 一档及自定义半开区间。预先公布匹配体系和档界，按当时评分、单挑或团队、赛制、时段、版本、地图和同等可见机会建池。换档只换群体参照、解释密度和训练梯度。按玩家、系列、对局、机会去重，冲突转未判。只有可靠覆盖下的未追加才纳入该选项。单列未知、人数、局数、系列数、机会次数和日期。频率先报原始已知分母，再给每人总权相等的结果。权重有效样本量为权重和的平方除以平方和，另报独立玩家和系列数量。邻档合并必须明示。

- V6 参照例的局号在本题全局唯一。6 条记录扣重复 1、未判 1，已知 4 次中投入 2 次。两位有已知选择的玩家分别 2/3 和 0，等人权后 1/3，有效样本量 3。若把未知也纳入边界，原始投入占比可为 2/5 至 3/5。源表没有系列键。reference.series 使用 A.Field，填 unknown、原因 noSeriesKey 和表头依据，不带数值。3 位玩家、4 局、5 个去重机会中未判 1 个。局数不能代替系列数。仅当清单完备时才报非负整数及单位 series，包括可证的 0。缺系列信息不能计算按系列隔离的区间，intervals 记未知，status 为 insufficient，展示“该档暂无可靠统计”。此处仅核分母。
- 实局另按玩家、系列、时间、版本隔离留出，预登记最低有效样本和误差要求。按玩家与系列关联的独立组整组重采样，固定种子、次数和版本，报频率的 2.5%～97.5% 分位区间。独立组不足、区间过宽或口径不合均停报档位结论。行为预测对照同机会众数与频率，核校准和首选、备选覆盖。执行建议对照最低负荷可行项，核采纳、完成和遗漏。教学对照只看回放，核未见地图迁移，区间跨零不声称提升。
- [专业门槛](../../docs/delivery/v2.1.md#acceptance)留待实测。每档至少 20 个未见实局片段，同局只计一次。3 名非作者教练先盲选并列合理备选与反证，再按动作、时限、资源、退出独立复走。至少 2 人能复走的片段占比须达 90%，明显违规推荐为 0。逐档报告漏选、不可执行、应弃未弃、分歧和改判条件。下列合成复算不能替代这项验收。

## 7　作者自查入口

在项目根用 Python 3 标准库执行。先从共同输入重建可评分条件，用试题给出的参数计算，再比对核卷向量。此处是独立于原型的设计复算，不能证明真实权限、产品或个人能力有效。失败时按用例、首个不符字段、输入版和实际值留证。

```sh
sed -n '/^```python$/,/^```$/p' specs/012-ar-decision-review/evaluation.md | sed '1d;$d' | python3 -B
```

```python
from collections import Counter, deque
from fractions import Fraction as F
from itertools import permutations
from pathlib import Path
import json
root = Path('specs/012-ar-decision-review/contracts')
def load(file):
    return json.loads((root/(file+'.json')).read_text(), parse_float=F)
f, o, d = map(load, ['fixtures','options','evaluation'])
b, expected = d['bench'], d['expect']
records = d['records']
assert d['schema']=='012-r3/evaluation/2'
assert 'regret' not in records['row'] and records['result']['regrets']=='regret[]'
assert set(records['regret'])=={'population','row','competitors','best','amount'}
assert records['row']['reaction']=='reaction' and 'policy' in records['world']
assert {'signal','received','response','firstAct'}.isdisjoint(records['world'])
assert {'job','option','world','signal','received','response','firstAct'}<=records['reaction'].keys()
assert records['reference']['series']=='Field'
assert d['uses']['options'] == o['schema'] and d['uses']['fixtures'] == f['schema']
for key, file in zip('ABC',['decisions','overlays','opportunities']):
    assert d['uses'][key] == load(file)['edition']
def check(key, got, want):
    if got != want:
        raise AssertionError((key,got,want))
def score(v,w):
    if len(w)!=5 or any(type(x)!=int or x<0 for x in w) or sum(w)!=10000:
        raise ValueError('weights')
    if len(v)!=5 or any(x is None or not 0<=x<=100 for x in v):
        return None
    return sum(x*y for x,y in zip(v,w))*F(1,10000)
def neighbors(w):
    yield w
    for i,j in permutations(range(5),2):
        alt = w[:]
        t = min(d['rules']['transferBp'],w[i])
        alt[i] -= t
        alt[j] += t
        yield alt
def leaders(worlds,w):
    # 每项为同一方案在各情景的分项。先查名义区间，再验唯一领先者的最小差。
    def bounds(u):
        s = {k:[score(row,u) for row in a] for k,a in worlds.items()}
        return {k:(min(v),max(v)) for k,v in s.items()}
    base = bounds(w)
    top = max(v[0] for v in base.values())
    group = {k for k,v in base.items() if v[1]>=top}
    if len(group)==1:
        first = next(iter(group))
        for u in neighbors(w):
            rng = bounds(u)
            group.update(k for k,v in rng.items() if v[1]>=rng[first][0])
    return sorted(group)
def classify(rows):
    # 每行是硬条件和已核的分数或缺项。本例只核弃权与无解的区别。
    pending = [(g,x) for g,x in rows if g!='fail']
    if any(g!='pass' or x is None for g,x in pending):
        return 'abstain'
    if not pending:
        return 'noFeasible'
    return 'comparable'

# V1、V2 先复原题设。固定原题的指定工人、硬条件、选定时段与单人单格。
r = {k:v['data'] for k,v in f['sources']['TWR-01']['rows'].items()}
g,c,s,q = [r[k] for k in ['t.grid','t.crew','t.stock','t.signal']]
start = f['inputs']['T1']['terms']['start_ms']
src = tuple(c['cell'])
assert c['object']==[-7,1] and c['owner']==q['owner']=='red'
assert c['count']>=c['required']==1 and c['free_ms']<=start and g['footprint']==1
assert s['stock']-s['locked']-s['cost']==20 and g['mask']=='allExcept'
steps, queue = {src:0},deque([src])
while queue:
    x,y = queue.popleft()
    for dx,dy in g['moves']:
        a,h = x+dx,y+dy
        if 0<=a<g['size'][0] and 0<=h<g['size'][1] and [a,h] not in g['blocked'] and (a,h) not in steps:
            queue.append((a,h))
            steps[a,h]=steps[x,y]+1
end = {p:start+g['prepare_ms']+k*g['step_ms']+g['build_ms']
       for p,k in steps.items() if p!=src and list(p) not in g['jobs']}
legal = {p for p,t in end.items() if t<=q['due_ms']}
check('V2 mask',(len(steps),len(end),len(legal)),(58,54,48))
assert tuple(r['t.order']['cell']) in legal
# 授权讲评的表。下列数值不用于生成格图。
lesson = f['lesson']['sites']
table = lesson['table']
v,e = b['V1'],expected['V1']
keys = v['order']
raw = {k:table[k]['values'] for k in keys}
sites = o['bench']['T1']['sites']
for k in keys:
    p = tuple(table[k]['cell'])
    assert p in legal
    x = sites[k]
    check('V1 '+k,(x['cell'],x['tableKey'],x['attempt'],x['finish_ms']),
          (list(p),k,'pass',end[p]))
ws = {k:[100*i for i in a] for k,a in lesson['weights_pct'].items()}
for w in v['invalidBp']:
    try:
        score(raw['A'],w)
    except ValueError:
        continue
    raise AssertionError(w)
assert score(raw['A'][:-1],ws['balanced']) is None
order = '低中高'
sums = {}
for name,w in ws.items():
    sums[name] = {k:score(raw[k],w) for k in keys}
    check('V1 '+name,list(sums[name].values()),e[name])
    for cap,want in zip(v['caps'],e['personal'][name]):
        pool = {k:[raw[k]] for k in keys if cap in order and order.index(table[k]['load'])<=order.index(cap)}
        check('V1 '+cap, leaders(pool,w) if pool else [], [want] if want else [])
# 固定同一封存件和情景，核两个结果保留完整行集、各自可行集与后悔。
def regret_rows(pop):
    allowed = [k for k in keys if pop=='value' or order.index(table[k]['load'])<=order.index('中')]
    best = max(sums['balanced'][k] for k in allowed)
    return [dict(population=pop,row=k,competitors=allowed,best=best,
                 amount=best-sums['balanced'][k] if k in allowed else 'notApplicable') for k in keys]
def valid_regrets(pop,rows):
    index = {x['row']:x for x in rows}
    return len(rows)==len(index)==len(keys) and all(index.get(x['row'])==x for x in regret_rows(pop))
paired = {pop:regret_rows(pop) for pop in ['value','personal']}
for pop,rows in paired.items():
    assert valid_regrets(pop,rows)
    check('V1 regrets '+pop,{x['row']:x['amount'] for x in rows},e['mediumBalancedRegrets'][pop])
    other = paired['personal' if pop=='value' else 'value']
    assert not valid_regrets(pop,[dict(x,amount=y['amount']) if x['row']=='B' else x for x,y in zip(rows,other)])
assert not valid_regrets('personal',[x for x in paired['personal'] if x['row']!='C'])
assert not valid_regrets('personal',[dict(x,competitors=keys) for x in paired['personal']])
print('V1 B regrets',*(next(x['amount'] for x in a if x['row']=='B') for a in paired.values()))
def dominates(i,j,load):
    a,z = raw[i],raw[j]
    if load:
        a,z = [vec+[-order.index(table[k]['load'])] for vec,k in [(a,i),(z,j)]]
    return all(x>=y for x,y in zip(a,z)) and a!=z
for kind, flag in [('value',False),('withLoad',True)]:
    check('V1 '+kind,[i+'>'+j for i,j in permutations(keys,2) if dominates(i,j,flag)],e['dominance'][kind])
for key,level in [('C','high'),('B','medium')]:
    x,y = [a[key]-a['D'] for a in (sums['balanced'],sums['growth'])]
    check('V1 cross',str(x/(x-y)),e['crossover'][level])
for w,want in zip(v['trialBp'],e['trialCD']):
    check('V1 near',[score(raw[k],w) for k in 'CD'],want)
    check('V1 group',leaders({k:[a] for k,a in raw.items()},w),e['trialGroup'])
print('V1',e['balanced'],e['growth'],e['crossover'],e['trialGroup'])

v,e = b['V2'],expected['V2']
p = tuple(v['moveTo'])
assert p in legal and end[p]==737000 and tuple(v['collision']) not in legal
gate = lambda pos,t,ok: next((k for k,x in table.items()
                 if ok and t==start and pos in legal and tuple(x['cell'])==pos),None)
assert gate(p,start,True) is None and o['bench']['T1']['moved']['tableKey'] is None
new = f['variants'][v['delay']]['set']['input/terms/start_ms']
assert sum(t+new-start<=q['due_ms'] for t in end.values())==42
assert all(gate(p,new,True) is None and gate(p,start,False) is None for p in legal)
assert gate(tuple(table[v['moveFrom']]['cell']),start,True)==e['restore']
check('V2 unscored',sum(gate(p,start,True) is None for p in legal),e['unratedCells'])
all_rows = [('pass',sums['balanced'].get(gate(pos,start,True))) for pos in legal]
all_rows.extend((z['attempt'],None) for z in o['bench']['T1']['other'].values())
check('V1 all',classify(all_rows),expected['V1']['all'])
assert classify([('fail',None)])=='noFeasible'
assert classify([('unknown',None),('fail',None)])=='abstain'
assert classify([('pass',0),('fail',None)])=='comparable'
print('V2',len(legal),e['unratedCells'],'move/delay/block: no score')

v,e = b['V3'],expected['V3']
t = r['t.check']
assert t['observerAvailable']==t['newBudget']=='unknown'
for i,sw in enumerate(v['switch_ms']):
    left = t['due_ms']-f['inputs']['T2']['terms']['start_ms']-sw-t['issue_ms']-t['check_ms']
    result = [left,'fail' if left<0 else 'unknown']
    check('V3 '+str(sw),result,[e['slack_ms'][i],e['attempt'][i]])
    item = o['bench']['T2']['probe'][i]
    check('V3 options',result,[item['slack_ms'],item['attempt']])
check('V3 all',classify([(z['attempt'],None) for z in o['bench']['T2']['probe'][:1]]),e['all'])
print('V3',e['slack_ms'],e['attempt'])

v,e = b['V4'],expected['V4']
def crossing(X,Y):
    if None in X+Y:
        return 'unknown'
    m = X[0]-X[1]-Y[0]+Y[1]
    return str(F(Y[1]-X[1],m)) if m else ('equal' if X==Y else 'parallel')
for i,w in enumerate(map(F,v['weights'])):
    a,z = [x*w+y*(1-w) for x,y in [v['first'],v['second']]]
    check('V4 '+str(w),[a,z],e['costs'][i])
    check('V4 leader','first' if a<z else 'second' if z<a else 'equal',e['leaders'][i])
for key,Y in v['replaceSecond'].items():
    check('V4 '+key,crossing(v['first'],Y),e['replaceSecond'][key])
print('V4',e['leaders'],e['replaceSecond'])

v,e = b['V5'],expected['V5']
signal,tests = v['signal'],v['tests']
def react(delay,at):
    return signal['received_ms']+delay<=at==signal['slot_ms'] and signal['capacity']>=1 and signal['route']
assert react(signal['delay_ms'],signal['slot_ms'])
assert not react(tests['lateDelay_ms'],signal['slot_ms'])
assert not react(signal['delay_ms'],tests['earlyAct_ms'])
# 世界键在 V5 以策略名缩写，同一策略跨两案。空值仅为不适用的试题缩写。
def reaction(policy,k,delay):
    trigger = v['methods'][k]['trigger']
    heard = signal['received_ms'] if trigger==signal['event'] else None
    acts = heard is not None and policy!='stay' and react(delay,signal['slot_ms'])
    return [policy,k,trigger,heard,policy if acts else 'stay',signal['slot_ms'] if acts else None]
def valid_responses(rows):
    targets = {(a,k) for a in v['policies'] for k in v['methods']}
    return (len(rows)==len(targets) and {(a,k) for a,k,*_ in rows}==targets
            and all(row==reaction(row[0],row[1],signal['delay_ms']) for row in rows))
reactions = [reaction(a,k,signal['delay_ms']) for a in v['policies'] for k in ['K','P']]
check('V5 reactions',reactions,e['reactions'])
assert valid_responses(reactions)
assert not valid_responses([['avoid','K']+reactions[3][2:] if z[:2]==['avoid','K'] else z for z in reactions])
assert not valid_responses([z for z in reactions if z[:2]!=['counter','K']])
assert not valid_responses([[z[4]]+z[1:] for z in reactions])
assert all(reaction(a,'P',tests['lateDelay_ms'])[4:] == ['stay',None] for a in v['policies'])
print('V5 reactions',len(reactions),reactions[2:4])
def vector(key,extra=None):
    m,z = v['methods'][key[0]],dict(v['rows'][key])
    if extra:
        z.update(extra)
    assert m['issued']<=v['kit'] and m['crew']<=v['crew'] and m['ready_ms']<=v['deadline_ms']
    assert set(z['plans'])<=set(v['nextClasses'])
    t = z['workFrom_ms'] if 'workFrom_ms' in z else signal['slot_ms']+z['resumeAfter_ms']
    return [min(v['work_ms'][1],t)-v['work_ms'][0],v['deadline_ms']-m['ready_ms'],
            m['issued']-z['returned'] if z.get('returned') is not None else None,
            max(0,z['production_ms']-v['productionBase_ms']),len(set(z['plans']))]
def normalized(x):
    return [None if a is None else max(0,min(100,F(100*(a-bad),good-bad)))
            for a,(_,unit,bad,good) in zip(x,d['rules']['raw']['rows'])]
keys = ['K.any']+['P.'+p for p in v['policies']]
items = [vector(k) for k in keys]
check('V5 raw',items,e['raw'])
n = list(map(normalized,items))
check('V5 normalized',n,e['normalized'])
check('V5 duplicate',vector('P.avoid',{'plans':['relay',tests['extraPlan']]}),items[2])
for name,w in v['weightsBp'].items():
    s = [score(x,w) for x in n]
    check('V5 '+name,s,e[name])
    pool = {'K':n[:1],'P':n[1:]}
    check('V5 leaders',leaders(pool,w),e['leaders'][name])
    points = {key:val for key,val in zip(keys,s)}
    scenario = {(a,k):points['K.any' if k=='K' else 'P.'+response] for a,k,_,_,response,_ in reactions}
    for k in ['K','P']:
        reg = [max(scenario[a,'K'],scenario[a,'P'])-scenario[a,k] for a in v['policies']]
        check('V5 regret '+k,reg,e[name+'Regret'][k])
        if name=='balanced':
            row = s[:1] if k=='K' else s[1:]
            check('V5 range '+k,[min(row),max(row)],e['range'][k])
w = v['weightsBp']['balanced']
for key,count in [('balancedNoCounter',2),('lateSignal',1)]:
    check('V5 '+key,leaders({'K':n[:1],'P':n[1:1+count]},w),e['leaders'][key])
check('V5 short',[k for k,z in v['methods'].items() if z['issued']<=tests['shortKit']],e['leaders']['shortKit'])
k = score(n[0],w)
lo,hi = [score(normalized(vector('P.avoid',{'returned':z})),w) for z in tests['uncertainReturn']]
check('V5 bounds',{'P':[lo,hi],'regretK':[max(0,lo-k),max(0,hi-k)],
                   'regretP':[max(0,k-hi),max(0,k-lo)]},e['uncertainAvoid'])
missing = score(normalized(vector('P.avoid',{'returned':None})),w)
check('V5 missing',classify([('pass',k),('pass',missing)]),e['missing'])
assert score(normalized(vector('P.avoid',{'returned':5})),w)<k
assert score(normalized(vector('P.avoid',{'returned':6})),w)>k
print('V5',e['balanced'],e['growth'],e['balancedRegret'],e['uncertainAvoid'])

v,e = b['V6'],expected['V6']
p,q = v['profile'],v['demand']
assert p['tasks']>=q['tasks'] and q['device']==p['device'] and not q['requiresTeam']
for key in ['stable','familiar']:
    assert 100*p[key]>=p['completed']*q[key+'MinPct']
def p90(vals):
    return sorted(vals)[(9*len(vals)-1)//10]
j,h = map(p90,[p['judgment_ms'],p['recovery_ms']])
check('V6 timing',[j,h,q['time_ms']-j-h*q['switches']],[e[x] for x in ['judgment_ms','recovery_ms','slack_ms']])
events = set(map(tuple,v['reference']['events']))
known = [a for a in events if a[-1]!='unknown']
per = Counter(a[0] for a in known)
weights = [F(1,len(per)*per[a[0]]) for a in known]
count = sum(a[-1]=='invest' for a in known)
values = dict(known=len(known),missing=len(events)-len(known),knownPlayers=len(per),invest=count,
              frequency=str(F(count,len(known))),playerBalanced=str(sum(x for x,a in zip(weights,known) if a[-1]=='invest')),
              effectiveN=str(sum(weights)**2/sum(x*x for x in weights)))
for name,x in values.items():
    check('V6 '+name,x,e['reference'][name])
labels = v['reference']['labels']
assert 'series' not in labels
series = dict(state='unknown',reason='noSeriesKey',refs=['bench.V6.reference.labels'],version='V6.1',scope='V6.reference')
check('V6 series',series,e['reference']['series'])
def valid_missing(z,status):
    return 'series' not in labels and z==series and status=='insufficient'
assert valid_missing(e['reference']['series'],e['reference']['status'])
assert not valid_missing(0,'insufficient')
assert not valid_missing(dict(series,value=0),'insufficient')
assert not valid_missing(dict(series,state='known',value=4,unit='series'),'insufficient')
assert not valid_missing(series,'reported')
print('V6',j,h,e['slack_ms'],values,series['state'])
```
