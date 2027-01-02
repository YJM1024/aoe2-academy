# 13B2　从页面动作到六端报文

009 r1 · T090 · 读口与往返。对应 [13H004、029、030、051、052](basis.csv) 中的读口责任，给 [W01～W04](13A1-pages.csv)、M04、M06、K02、B02 及 S01、S04 共用。按[实际验法](acceptance.csv)，AC074、075 核契约，AC004、038、046、065、073 另须在 13C 用真实控件走，脚本只核其中的资料和读数。

**查完外路 42 秒，用户接着可能问三件事。** “我这里的路还通吗”需要本席当时的轨迹和可知证据。“假定通畅，要走多久”只交规则和假设。“另一版为什么多用 8 秒”要查同一口径的两份依据。仅凭词条或一张比较表，三问都不能一并答完。

## 1　接入与复验

以 [12F 候选 8](../12-wiki-data/12F.md) 和[封存清单](../proof/12.json)为准。12F 明确沿用的 [schema 1 公共契约](../../../outputs/design-pilot/kpx-01/12/0002/out/contracts.md)、[操作表](../../../outputs/design-pilot/kpx-01/12/0002/out/ports.md)、[六端各四态](../../../outputs/design-pilot/kpx-01/12/0002/out/requests.json)及[追加三十题](../../../outputs/design-pilot/kpx-01/12/0002/out/ports.json)只作静态输入。按 [009 演算](../12-wiki-data/12F.py)重新发问、逐字段比对公开回复，核同一次授权读取的 66 与每个 65 的支持路径。[旧页面稿](../../../outputs/design-pilot/kpx-01/13/0002/out/wiki.md)只用来对照 s1、s2、d7 的原文和另题谱系，不运行旧试点，也不继承其授权或交互结论。

在项目根执行[本题验算](13B2-ports.py)。无参复算全部。`--list` 列取件名，后接一个或多个名称可打印完整请求和公开回复。`material` 单独给谱系演练的合成原件。名称不是报文中的请求号。每轮签发的不透明翻页值可能不同。

~~~sh
p=specs/009-history-design-review/13-product/13B2-ports.py
python3 -IBS "$p" --list
python3 -IBS "$p" w3/success w3/degrade w3/deny again3/recover
python3 -IBS "$p" s1/port s2/port entry-t1 w0/success route.travel_ms d7/port
python3 -IBS "$p" base-search base-back base-close base-proof-change base-no-alias base-other-filter base-new
python3 -IBS "$p" material lineage-continued lineage-split lineage-merged focus-b2 lost-left new-query
python3 -IBS "$p" both-w0 both-travel1 speed-only-w0 party-only-w0 restored-travel1
~~~

**应用与阅读端分层。** [13A 公共状态](13A-state.md)保管空间、主体、操作席、动作、页面、视图代次、来源、焦点与服务书签。按每次意图和当前会话重建原生请求。页面 epoch 是视图代次，原生 epoch 是当前许可代次，分别绑定并核对。一次意图可以派出多条独立读取，各有 request、槽位和批准用途。原生消息不加页面、given、许可判词、拟启或勘误键。只读重试可以换关联号，不能创建报告、主张、计划、分支或异议。S04 查依据另验原件、影响与编辑权，写入走 [S04](13A2-S.md) 的独立受理流程。

**请求。** UTF-8 JSON，递归拒绝重复键、未知键、错误模式和隐式转型。schema=1，request 为单次非空号，op 与 purpose 在本题同值，reader、epoch、language 取现行获准会话、非负整数和 zh-CN。ref 一般为 kind、id、正整数 revision，检索未选为 null。query 按下表与 §3。sort 固定 code,ref，page_size 为 1～100 整数，cursor 首次为 null。return_to 无交互来处时明传 null。布尔值不充整数，游戏毫秒和数值跨语言无损传递。

- scopes 是有序数组。diff、war 左右各一侧，其他一侧。逐侧核 read_mode、build、ruleset、data、event、config_sha256、source、source_kind、source_sha256、material_class、perspective、track、reveal。两摘要各 64 位小写十六进制。构建至配置摘要五项全有或全 null。后者在显式对象与读取权已核且未过期时提示补版。当前方式按指定构建的现行发布，历史方式按指定的仍可读旧发布。
- 本题 G1 标准册五项分别为 G1、standard1、book1、pub1、64 个 1，Ref 均首修订。G2 同位置为 G2、standard2、book2、pub2、64 个 2。目录来源 layout1、layout2，catalog、rules、public。match、review 与 war 左侧另用 fg1、seat1、observed、blind，match_id=FG-01，at_ms=cutoff_ms=1512000。涉实例还要 subject=GameObject/lead@1、generation=2、map=MatchMap/map1@1。截止不晚于授权上界，发生、可知与送达均在窗内，同刻另核次序。1560000 是含等业务目标，不能当作可读截止。其他题不得套用本组合。

**响应。** 结构拒绝 invalid_request，显式无权、身份不明或撤源 unavailable，已获权但版本、会话、授权代次或游标过时 refresh_scope，依此优先。三类只给 schema、request、status，关联号也不合法则 request=null。先纠正结构，失权退到独立合法入口，仍有权才提示重取。不得显示被拒侧别、隐藏数目、旧值或替代新版。集合先裁权后匹配、排序和计数。

其他回复再取实际 ref、scopes、epoch、historical、data、proof、return_key、next。按需取 parameters 和回位 position。按 build_required、choose_identity、conflict、unverified、inapplicable 处理多字段阻断，保留各可见原因。完整历史读取为 historical，部分失败仍标历史，禁作现行推荐。ok 可以是合法空集或明确不可行。facts、derived、hypothesis、limitations、gap、items 分别读作已证值、推导、假设、适用界限、缺项、逐字段诊断。量带 value、unit、step。65 的 side 从零起，按 ref、locator、precision、nature、track、supports 反查实际来源、适用范围及响应路径。parameters 从结果路径指回请求参数，不能据它证明实际发生。空查、授权快照和实读边由受托端留同次 66，内部 receipt 不作客户端返回点。

## 2　六个读口分别能证明什么

下表 w0～w5 对应六端原题。每行以 wN/success、wN/degrade、wN/deny、againN/recover 取完整四态。六端逐一撤对象并换代都只答 unavailable。独立复权后以 session-B、9 代、原有效快照重核，业务值恢复，重新签回位键。不得只把旧请求的数字改为 9。

|页面与请求|可以显示的结果|反例、保留项与恢复|
|---|---|---|
|W02 · wiki w0。GameRule/outer1@1，entry，外路、GameRule、duration、examples=true|layout1 和 speed 给距离 84，四人同速每秒 2 示意距离单位、通畅、准备 0，向上取整得 42000 ms。cases=[]|整件 speed_missing 只读 84，gap=speed。补完整规则重查，不能用例局时差补速度。字段残缺另见 §5|
|W04 · diff w1。左 outer1，endpoints，右 outer2，field=outer_u，unit=illustrative_distance|layout1、layout2、pair 分别证 84、100 与延续，右减左 +16。未给中间补丁归因或耗时|mapping_missing 时两端值仍有权，unverified，gap=mapping，停差。补同域关系再比。任何一侧失权拒整单|
|M04 → W02 · match w2。lead、joined、fact=FactRevision/facts@1、tactic=AssessmentRevision/options@1、decision.slack_ms、deadline_ms=1560000|核 ready、formation、layout1、speed 和已存 choice35。M.duration=42000 ms，L.first_slack=6000 ms，possible=true。不推出行动|无构建时 build_required，只给独立获准原码 lead，补构建重开。35 不相容见下文|
|K02 → W02 · graph w3。ConditionalRule/conditional@1，axis=K3、direction=out、relations=[requires,counter]、depth=1|clause、layout1、counter 给 outer1 和 Case/case2@1，FG-02/B 启动及时、途中受阻，晚到 3 秒。只反驳无条件保证|条件次序相斥为 conflict，留当前项，gap=condition_order。经独立裁决和新批准再展开。不能把本课位置代作全部 11 主张或给 G2 接用|
|M06 → W03 · review w4。Report/answer@1、freeze=DecisionContext/cut@1、question 与 deadline_ms=1560000|筛截止前证据，latest_ms=1518000，margin=6000 ms，限定盲问路通。可动另需 ready、formation|known_after_cut 为 unverified，只留获准 outer1，gap=ready。补足截止前原证后新问。揭晓后不得补写盲答|
|B02 → W03 · war w5。Preparation/plan@1、branch=Scenario/fork@1、opponents=[]、同一目标，fields_only 将 outer_u 从 outer1 换到 outer2|基线 base_slack=6000 ms。假设另列 100、50000 ms、−2000 ms、feasible=false。重审可动、布局和阻断|assume_blocked 为 inapplicable，只留基线与 fork_blocked。另核通路再试。整包换版另问，不能把假设写回比赛或计入研究样本|

**从 M04 看同一个字段。** match 的 raw（m1）只给 fg1、position 轨和 outer_u，得 84。facts（m2）取同代对象、地图与 21，问 duration，不收目标或 35，得 M。options（m3）取 21 加目标，得 M 与 input.first_slack，不显示已有 L。joined（m4）才读相容 35。35 缺席（m5）或使用另一份 21（m6）只留 M，分别报 tactic_missing、tactic_incompatible。明示 35 无权（m7）拒整单，另获准才单查 m2。案例另走 case（§4）。本组课堂录入键与 [F1 的事件及修订](trial-result.md)独立，不能按同名局号把 lead 映到 a9 或补上 E08。

## 3　AC074　同一个检索词为什么要重新发问

1. **W01 与 S01。** 静态解析旧稿 §五三条 JSON，逐字段对照 12F 采用的 s1、s2 和 d7。读者操作时按当前有效登记另建请求。两次检索均为 G2、ref=null、mode=search、term=斥候、examples=false。s1 的 type=null，choose_identity，候选 Technology/t1@1 与 UnitType/u2@1。s2 的 type=Technology，只剩前者，仍须点选。空查 ok、candidates=[]，清筛选。未选版先补，空白词不查。
2. **W02。** 选中的 Ref 写入 ref。重发 mode=entry，保留原词，type 改为所选种类，field=definition、examples=false。前者 code=t1、名斥候、意为侦察科技，后者 code=u2、名先遣、意为侦察单位。旧称许可撤销时不得用规范词自动跳转。要查规则条件值另选 G1 的 w0。即使都是外路，entry 不接收 route.travel_ms。
3. **W03。** 从 G1 的 outer1 发起独立求值，query 只含 mode=evaluate、field=route.travel_ms、context。scenario_mode=hypothetical，actor=UnitType/courier@1，target=Map/drill@1，at_ms=1512000。state 给 route=outer、terrain=TerrainType/road@1、clear=true、party=4、same_speed=true。按 layout1、speed、road 给 hypothesis.duration=42000 ms，回指 /ref、/query/context。改 clear 为 false 则不适用，null 则待核。同结构加 term 为 invalid_request。
4. **五个求值键的版本。** hit.hp、research.route、[research.resume](../12-wiki-data/extension.md)、[stats.compare](../12-wiki-data/12B-stats.json)、route.travel_ms 的演算成员都只登记在标准 layout1。独立观测另需 match 与联查权。切到 layout2 逐项重问均 unavailable。不能因为 G2 有同名科技便把 t1 搜索身份当作研究目标。题例 t1/port 的目标为 G1 的 Technology/goal@1。
5. **W04。** diff.catalog 用 ref=Recording/book1@1、query.right=Recording/book2@1、mode=catalog、type=UnitType，未选焦点必须显传 focus=null。漏键即 invalid_request，补齐重发。焦点为 {side,member}，side 只能是整数 0 或 1，member 须为相应侧完整的 UnitType Ref。两册有序核验，先在获准全集配对成组，再按焦点取整组，按左侧首码、无左时取右侧首码排序，最后分页。
6. **原册的证据边界。** d1～7 依次覆盖新增、退出、目录不全、谱系未证、更名、失权和全表。缺目录只报 coverage_unknown，缺关系只报 unpaired。d7 三页各一组，顺序为新增 new、退出 old、u1 更名 u2。每页变化的 supports 都指向 /data/facts/changes/0/change，原证明依次是 pair-d7-0、1、2。给 d7 指定 b2 只得 unavailable。

### 谱系演练　独立于 d7 的两册

沿用旧稿的业务题与 schema 1 形状，另设左右构建 pedigree-L、pedigree-R，各自有独立规则包、资料册 pedigree-book-L/R、发布、来源与摘要，均为首修订。以 [material、catalog_request 和 lineage](13B2-ports.py) 取完整双侧登记。演练仅授 pedigree-editor 第 11 代两侧目录与下表相关字段的读取权。双侧源分别为原件加 side=L 或 R，按 12F stable 的 UTF-8 字节核摘要，配置摘要按本侧规则包 Ref 同法计算。独立教学投影用 12F.shape、12F 分页和 [12A.diff](../12-wiki-data/12A.py)，由两侧 /released 与左册 /groups/A、B、C 支持组别和边。此处只演算独立包的完整目录。未向 12F 原登记增加任何成员。把新包传回原口、拿 session-A 读新包、把 b2 放到左侧或任一侧无权都只给 unavailable。

|每页一组|06 关系的成立条件|W04 → W02 能做什么|
|---|---|---|
|A · continued|a 与 a2 全域一对一，原名证明同为甲|读有权同口径生命 40 与 42 hp，可比 +2。撤 A 边与标题对应证明后两个未配对象，停差|
|B · split|b 的陆、海分支分别对应 b1、b2，两个域均已核齐|右侧 focus={side:1,member:UnitType/b2@1} 只返完整 B 组，next=null。选海支读 22 hp，同组陆支 30。取消回左 b 50 的原行和滚动，不相加、不求单支净差|
|C · merged|c、d 分别为 cd 的陆、海前身|选 cd 25 hp 同时可回 c 12、d 16。没有据此核定补丁生效范围|

表中 Ref 用简写。全报文见 focus-b2、focus-cd。catalog 只给关系。生命值另查本题原件 /hp 下的相应成员，需同册、同条件与单独的值读权，不能把 hp 写进 catalog 响应。若独立清单右侧还应有一项，12A 另核 right_incomplete，不据缺项宣告退出。复权另签 pedigree-editor-next 第 12 代，旧读者仍不可用，重新点选方能取得 B 组。

## 4　翻页、例证与返回

**AC002、101 的 W01 底页。** 本题原条件取 §3 的 s1，G2 标准册、zh-CN、斥候、不限种类、code,ref、页长 10、首页。应用用受控键另存 UnitType/u2@1 列表行锚。尚未点开词条，search 的 ref、return_to 和 return_key 均为 null。进入个人层后，K01 所读 G1 知识不改变该检索，也不填入其 ref。回个人层、关闭个人层分别按当时许可重核原检索与实读视图，不能拿 wiki.return 的案例凭据还原。底页复核成功只证明允许重取该页。[W01](13B2.md) 与 [S02](13A2-S.md) 另核同一次返回的原记录、动作、展开、可见与清退。

用 12F.position66 取同次读取，受托端以 frozen 绑定空间、原请求与视图，用 reopen 验新取件。正常两次仍有 t1、u2，检索仍待选择。name_no_name 使原依据变动，候选相同也须 refresh_scope。撤别名与限科技都只剩 t1，前者是获准集合变化，后者另立筛选。两者均不能还原原结果或代选。整侧撤权或跨空间只给 unavailable，停旧页与迟回。重新获权后另发检索、重建定位，旧定位不能续用。有权的集合重查不赋予任何个人记录的读权。

**分页。** s1 每页一项，两页仍是多义。graph w3 每页一边，当前条款重复展示且不计边，首页只读 requires，下一页才见 counter。d7 和谱系演练每页按完整组。首查 cursor=null，后续只收该次 next 的不透明值，末页 next=null。服务绑定空间、读者和许可、有效期、版本、用途、算法、语言、页长、排序、完整筛选、两侧 scope、原来处、授权视图及末键。续查严格从末键之后取。六端原题各试未签游标，均 refresh_scope。改页长、焦点、已证视图或换版本须清旧页另取。先失权则拒绝，不提示哪侧。普通单值不造下一页。

**AC004。** 有权从原词回到原局再返回，逐步核[十一份报文](../12-wiki-data/12F-cases.json)与[原件和窗口](../12-wiki-data/12F-window.json)。

1. find-first 从 G1 查“外圈”，不限定类型。点 outer1，open-first 的 entry 类型定为 GameRule，查 duration、examples=true。return_to 仍是原筛选 type=null、sort=code,ref、last=null、滚动行 13。读者具例证展示与进入权，只有 Case/case1@1 入选。普通 w0 的独立目录为空，保留有权规则和计算。
2. 从已返回的 case1 发 match.case，origin 取 open-first 的 return_key，association=FG-01/A，rule 为原 outer1。case-first 只开 FG-01、seat1、map1、lead 第 2 代、1512000 ms 原已知窗。原词有效也不授权赛后轨。改为另窗 FG-02/A 则 unavailable。
3. back-first 发 wiki.return，ref 指回 outer1，key 取 case-first 的 return_key，范围回原册。受托端找回原请求、重验原词与权限，返回原正文及 position。核 duration、外圈、未限类型、排序和第 13 行。撤权后进窗和返回均不可用。重新获权，以 find-new 起重走四步。旧定位不复活。
4. 同构建把外路原距改为 126、速度改为 3，仍是 42000 ms。原件约束已经变化，合法新查条的 cases 为空。用旧入口进窗或回跳均 refresh_scope。重新获得相容例证和当前许可才可再进，不能按相同耗时借案例。

**其他返回。** w0、w1 返外路 duration、原筛选与行 8，w3 返原条件 requires 行 8。w2、w4、w5 的原生来处分别落 decision.slack_ms、route、base_slack，核原席原时、map1、cell、相机 [12,7,2]、同代选中集和 route 页签。按应用服务书签另存页签、原句、行列、左右侧、已应用条件与控件焦点，分别核两端。只有登记案例调用 wiki.return，其他走 [13A 的服务定位](13A-state.md)及本端重读。对象仍合法而控件失效则回同对象标题并提示。锚行丢失重查合法列表首页、聚焦列表标题。冷开无来处不造返回，原始词条不写入 ER06。

## 5　AC075　人数相斥时，为什么仍能看距离

在[原件](../../../outputs/design-pilot/kpx-01/12/0002/out/fixture.json)的独立内存副本改 /rules/party，并按需删除 /rules/speed_u_per_s。四次均从同一基线另起。外路 /layouts/G1/outer_u=84，题设四人，travel1 的 state.party 始终为 4。原件里的三人与输入三人是两个不同问题。保持题设，错的是原件与规则要求相斥，必须交裁决。直接把题设改成三人，则前提不适用。

|取件名前缀|原件人数、速度|w0 和 travel1 同次各自判定|显示与下一步|
|---|---|---|---|
|both|3、缺键|conflict，gap=[rules.party,rules.speed_u_per_s]|人数交裁决，速度待补，两项分列|
|speed-only|3、2|conflict，gap=rules|仍缺人数裁决|
|party-only|4、缺键|unverified，gap=speed|仍须补速度|
|restored|4、2|ok|重新核权与原件后，w0 给 derived.duration，travel1 给 hypothesis.duration，各 42000 ms|

前三行的 w0 只给独立 facts.distance 及 layout1 证明，travel1 只报 gap 和 items，无耗时也无距离。items 用 G1.outer.rules.party 对应 conflict、/rules/party，G1.outer.rules.speed_u_per_s 对应 unverified、/rules/speed_u_per_s。S04 经另授的原件和 66 查看实际字段、读边与裁决依据。前台不能从公开诊断得出人数原值。四种原件逐一撤权，两条请求均只答 unavailable。这里缺的是已读规则的一格，整份未读的 speed_missing 不会生成上述两项诊断。

## 6　比较切换与撤回

**同值的证据界限。** 按[第 11 阶段现行判据](../11-knowledge/current.md)与[出站许可](../11-knowledge/exchange.md)，W02 的 42000 ms 可以核验原局估时。原题仍须独立的 E06.a～d 及母子规则许可。只撤原观察不改 6000 ms。撤唯一有效送达，停用原讲解，仅在另题获批后算最迟。另查[赛后到场凭据](../11-knowledge/walk.md)，同任务四骑实到东门内侧 G/inside，手选渡口、启动选路 S 以及两端相隔 42000 ms 均不能证明途经点。到场本身错址先隔离，不能从规则反填。核交接差与破口差分别查权。详见[跨页算例](13B2-impact.md)。

**AC038、046。** W03 比较沿 [12E §1 的冻结演习和两侧许可](../12-wiki-data/12E.md)另取两侧条件值。仅浏览 G2 不携带原局。另题明确借用四人同速、每秒 2、准备 0、截止前可通、1512000 可动及 1560000 含等，G2 为 100 × 1000 ÷ 2 = 50000 ms，最迟 1510000，初余 −2000。G1 是 42000、1518000、+6000。耗时差 +8000 要两侧耗时与配对，w1 的 +16 只证距离。拟启 1522000 不能改写首次可动。回原局栏另取 G1，退回比较仍是原两列。

B02 的 w5 另取获准分支，只换距离需 G1 规则、G2 距离与配对。把右速加倍可揭示两题差异。只换距离仍为 50000、−2000。显式 mode=ruleset、replace 仅一项 field=bundle、from 和 to 指向两册 data，整包替换才是 25000、+23000，另需右速证明。单撤 M.G1.outer 或 M.G2.outer，旧双侧与用它的派生结果先停。另发有独立许可的单侧查询才可保留另一侧。恢复须重验母子件、新发布和现权，按实读边重算。不可由实到减实启补回规则。

六端按确定性程序与已批准裁决读取，模型调用为零。超时仅重试失败槽，先核版本与许可，迟回按请求、视图代次、许可代次和目标丢弃。失效通知优先封锁旧投影、在途结果、播报、书签、缓存与导出，按 66 追查命中和查空。新发布、新权与同版重算齐备才可恢复。离线样例不验证线上授权、延迟、成本、远端清退、真机操作或实局效果。
