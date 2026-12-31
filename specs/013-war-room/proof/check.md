# 013 r1 验证方法与范围

本页记录主会话实测。独立复核见 [批次记录](../reviews/b5.md)。发布依据需另查 [验收单](../tests.md)。从 specs/013-war-room 运行。校验脚本不安装依赖。当前本机 Node v26.13.1。Python 3 读取 UTF-8，浏览器工具另见 [实际走查](browser.md)。

```sh
python3 -B proof/verify.py --base
python3 -B proof/verify.py --run
node proof/walk.js
python3 -B proof/verify.py --complete
```

第一项检查第 1～4 批输入和签收版本，允许第五批还在编排。第二项另核第五批全部内容，重跑 A～G 和跨域演算。第三项实际启动浏览器，单独留证。第四项在第六批完成后检查全包、六批摘要、23 项任务、接手和全审记录。命令失败退出非零。脚本不自动签收、不验证独立身份，浏览器截图与人读结论也不由脚本替代。

## 用同一个输入重做

[跨域演算](integration.js) 第一段从三份文字约赛启动，七个聚焦对象均有条件任务，没有凭空的选权、地图或正式指导。第二段分别用 P01 不等人数、P02 三方章程。下面每一步都取上一步的真实返回值。局间撤销只撤判定，保留已提交禁选。

|动作|独立期望与实见|
|---|---|
|两队或三方报名、从保护开始|甲保 M1，乙改禁 M1 被拒。禁 M3 后选 M1。甲两席 C1/C2，其他方各 C1。开局时前哨 A1、后备 A2。|
|封存首判、同源试图重写|同开局把负荷 60 改 61 后再封存被拒。原案仍为 308 秒起步，余 4 秒、20 木。|
|席位协作|同一服务毫秒顺序 1 只见引用，2 读正文，3 确认。仅在确认后向独立的游戏题设送入 308000。乙方三个时点都看不到。撤后旧票禁用，新票不继承。|
|各席独立提交|未齐拒绝推进。改其他席投票，本席揭晓前整个投影不变。丙占备用区后退路改为本营。两方例仍可走备用区。|
|比较撤销|同一开局及演练时刻，互斥两支仅改对方应答。首差在第 1 回合。撤右支，左支仍余 20，原局、禁选、比分与人员不动。|
|甲或丙胜|上报未确认耗图为空。确认一次或同文重送均只耗 M1，次局 M2。获权时取 A2 前哨、A1 接替。撤销回待判，次局卡消失。|
|只改章程|分别改成等人数或最多两方，首差为 UNEQUAL 或 TOO_MANY。停止出卡和协作建支。恢复原版得到原待判结果。|

## 额外独算与反例

|检查|输入与观察|
|---|---|
|独立枚举|三种文明三席各选七个非空子集之一，343 张表。空前缀和有权首手共 931 项。直接三重循环与 B 的即时、可续和解数相符。|
|画像不确定性|P04 七条记录取 128 个子集，删除与撤权得到相同的可见输出。原题 3/4，缺项两端 3/5 与 4/5，按时执行 2/3。其他方不动。|
|规划与约束|主路和绕行、库存、承诺、负荷、截止与确认共 600 项，逐删 12 个必填字段，均复原。另有 240 组跨 D/E 的聚焦与分工，逐案展开八层。已完成禁选时三种阵容的零节点预算均不应产生虚假未定首手。|
|密封|6 种角色次序 × 3 项对手反应 × 2 种占区 × 6 种提交顺序共 216 组。未齐不得提前推进，等价提交顺序得到同一回合记录。|
|服务时钟|两种章程下各 211 个毫秒位置 × 5 种顺序共 2110 组。检查收件、延迟观察和隐藏换值。另测 320 组指导窗口，2 项开放、318 项关闭。|
|局间|非对称和三方的各焦点 × 各胜方 × 32 组开关 × 待判、确认、撤销共 1248 项。每次开窗取出的旧首判与初次生成完全相同。|
|首差|三阶段各取缺证、早、准、迟，64 组。缺证位于首个已见差异前时，全程首差仍未知。|
|赛程|从 [两份公开档案](../sources.md) 中的 L01～18 逐局读胜方，另计系列奖励，九队两个时点的积分和为 77 和 87。VIT 与 NOC 分别维持 7、11。这只是赛程重建。|
|判错能力|追溯 28 行，70 对原始义务与本期需求的关联。逐行单改原文、关系、证据路径或任务号，112 次都须报错并重查基准。文档版次由批次签收另核。首次预检发现 --base 少核第四批记录。修正后分别在内存把 b1～b4 置成 64 个 0，均在对应批次拒绝，恢复后 R4 重新通过。|

**接手退回 H03。** 对应 [D 的修正与回归](../reviews/self-D.md)。三方赛把甲从两席增加到五席，每席轮作前哨，分别改变确认时刻、第三方是否占区、木材、负荷与几何证据。14 种排位乘 64 组条件。只允许联动席的接应任务随之变化。旧版 896 组中，两份本地方案有 882 组相对基准改变，另有 12 组第三席等本区任务被牵连，134 张本地卡引用了接应的备用区。三者口径不同。修复后同样的 896 组、6964 张本地卡，三类差异均为 0。868 组撤下接应，28 组保留。首轮造数把新增席位写在其他队之后而被 LINEUP 拒绝，已按登记顺序插入。独算初版只验确认不晚于出发，误放 307999。按 P07，308000 才实收，同刻有序后才能确认。补齐下界后重新全跑。

**早期全审复验，补测见下文。** 原开发顺序将 register 写成了和 freeze 相同的首局限制。两种赛的六个开局均可在本局第一次直达开局登记，同文重送取得原回执。只有两次首局准许另封存首判，四次后续局均拒 WINDOW。当时只验证了刚把日志导入新房、上报后传入新版这两条路径。网页的首次共享、改判和冷开另按[实测记录](browser.md)核对。

以上各组重叠，不能相加当独立样本。独验先看原始义务与截点，再看作者结果。出现差异先保留输入、期望与首差，再回最早有误的专题修复。对修复版本重做失败项、相邻区间、删改、恢复和受影响下游，最终全审只使用同一份候选。

## 能力边界

- 章程可保留任意原文，自动赛务仅覆盖明列的条款和公开演练子集。真实赛事的特殊裁决和未公开禁选需补证。
- 画像示范算一个北口支援问题。统计样本、模拟轨迹和解释都不能证明真实玩家意图或胜率。模型输入输出为设计样例，本包无模型推理费用实测。
- 主持人持有本地材料。授权、密封、撤销和封存只做条件演算。持有整个副本的用户仍能查阅本地数据。不得用作正式比赛指导或私密协作服务。
- 有条件演练可比较分支。真实完整状态、续演控制、自治对局、跨端一致性、真实战队效果和未见异局迁移分别等待独立验证。

## 框架复审退回后的补测

**原反例。** 单看房间修订号和动作条数会放过旧日志。主会话在一对一、二对一、三方演练上分别导入 5、6、7 笔日志，再等次数更改截止，两项写入均成功。旧版实机网页在 1280 与 390 两种宽度、P01 与 P02 两种阵容下，原开局是“接应前哨”，重读调负荷至 61，修订条款再恢复负荷后，四次均错将“保生产”标作首局零时封存。第二条反例是保留开局对象，用普通修订改截止，在新修订报告并确认。原对象仍能对已知赛果补发回执，三种阵容分别误得 2、3、4 个席位标签。早期“导入即拒绝”的结论只验了原样冷读，不能概括后续修订。

**更正判据。** 先确认从真实空白演练经赛务动作到达首次开局，再确认同一演练的该局未成功产生后继。历史回看按真实父链、原公开条件与当前授权核验。服务端仍需在同一事务检查当前头、唯一身份和截止。独立新演练不会继承另一场登记。首开时同时为每一方先封存，再让不同方各自获胜，避免测试自身在得知一方胜负后才为其他方生成“首判”。旧测试因此在 1248 项局间投影的第二个焦点上先失败，现保留所有断言并增加了首判当场成功的检查。

- 末段 `Opening provenance` 覆盖三种阵容全部非空首局前缀。分别少改一次、恰好补齐、多改一次，另测恢复、重放、从已确认局导入后再开下一局及留存旧对象。6 个合法开局均可登记，首局才允许另封存。66 个不合法来源均拒绝两项写入。
- 末段 `Detached revisions` 用三种阵容、事前有无回执、四种后继方式、四个写入对象构成 96 组反例。原值修订、改截止、恢复或上报后，旧指针、兄弟分支、推进所用版本和同根重走均不能补写。被拒的回执不能产生胜负标签或历史首判。原来已取得的 12 组真实演练回执仍可依法查原案和核对标签。两种赛制的 1248 个局间投影、64 个首差组合继续通过。页面操作另见[实测记录](browser.md)。
- 末段 `Observed sibling results` 针对另一种导入方式。旧版在同一演练从不同赛前前缀直接接收已上报或已确认的结果，仍能回原开局补登。新版遍历三种阵容、每个可能赢家和每个首局开局前缀，分别测试待判与确认、事前有凭据与无凭据、原开局与重走及导入对象。新登记与新冻结在 516 个位置均拒绝。86 组原有回执不能跨分支借用，在真实后继仍可读取。改判、撤销及重开边界另见 [A 自查](../reviews/self-A.md)、[B 自查](../reviews/self-B.md)和 [G 自查](../reviews/self-G.md)。
- `Repeated imports` 复核重复报告或确认。按三类阵容、前两局、两种消息、一次或两次重复、从赛前或局间接收，重排字段键名但不改值。48 组均不重计赛果，下一局首次登记仍可用，同文重试取回相同回执，不能另封第二份首局判断。

**主会话浏览器复验。** 在本机 Chrome 离线页面读取可见文字和控件，独立于整套键盘走查，不另存截图。两宽度 1280、390 分别走 P01 和 P02。原开局均为 M1 接应前哨。读入已保存的开局，负荷改 61，P01 连续切等人数 6 次，P02 先切等人数 4 次，再切最多两方、等人数，最后一次同时切两项。恢复负荷 60 后报告并确认。四次都没有自动获权。明确重新定稿、授权后均见 M2，查不到原首判控件。旧版这四处会把 M1 保生产当作原判。

另存空白赛前输入再首次开局，分别停在开局、上报、确认后重读空白档。12 次都不能从同一份已用稿补出原判。另查首次共享、改判和复核的 56 次关窗与 28 次开窗、三种方案 12 次跳转、三席 48 次行动卡核对。原测试只改开局来源，局间授权仍独立验证。单机同宿主测试不能证明多端、多个浏览器同时操作的唯一性。

## 分段接收与一次接收对照

在末版赛程日志相同、头部局号或阶段尚未更新时，接收方式不能改变能否事后补登的结论。两个全审岗从同一根分别获得后局真实开局，再把包含上报的赛务操作分成几次接收。旧版把续接位置直接取为父版局号，既可能漏计已知赛果，也可能把前局记录重复计入新局。见[A 的同根进度说明](../foundation.md)和[第一批修订](../reviews/b1.md)。

- `Segmented results`。单挑、二对一和三方，第二、第三局的每个切分位置分别用四种中间头、四种最终头传入。1392 组中，低估已见进度从 261 组降为零。另测 36 组迟登与重走，不得取得标签。包含单局终局转三局、改判、撤销再确认、同文重送及一次载入。六组只载入前局的对照保留后局首次登记资格。
- `Full history after partial intake`。已有比分再补齐此前日志，对比一次完整接收。无日志、空日志和每一处前缀共 69 组。旧版全部多计，新版全部与真实赛务一致，原直达后局仍可登记。
- `Retained later confirmations`。两局打平，第一局改判保持原赢家，局号暂时滞后。不能用滞后头删除第二局确认。三种阵容各验两种后续。重发前局确认不提前关窗，收到第三局已上报的日志则关窗。
- `In-flight progress and revised termination`。只给从某局开始的手录增量，分别从第 2、8、69 局起，拆成四种传法，确认前临时回落的头部不改变局位。再用三种阵容、先到多数和打满两种规则验证同一改判。三局两胜提前终止又恢复后，第三局重打仍是第三局。打满赛制始终保留三局。

## 只接收后局片段

保留真正从赛前经过合法禁选得到的第二或第三局开局，再给同一房间导入不含完整前缀的赛果。原设计认为凑齐全席文明就说明从第一局起算，或直接把替换日志的第一项当作第一局，导致同一场的结果已经收到，仍可以补出赛前登记。此次用[共同域的来源判据](../foundation.md)处理。赛事管理仍以 B 解释为准，收到但暂时无法核准的结果不能用于事后登记。

- `Only current game reports`。三种阵容，第二、第三局，赛前、局间、空日志或更早父版，只给本局文明和报告或只给报告，显式、隐式开局号，一次或两次接收。192 组中原有 84 组仍允许写入。修复后全拒，重走确认也不能获得新标签。另 24 组原日志、禁选、已知旧报告或空日志均保留后局资格。
- `Earlier and later receipt`。普通禁选和全程预先固定图，每种时机均验保留原动作号和重新编号。只给报告、最后一席加报告、本局段、末两局、已有确认或手录不带席位。先获得真开局后导入和先导入再走至后局分别检验。576 组均不能迟登。原版在不重编动作号的 288 组中有 264 组误放。第一次修复在固定图换号后仍漏 60 组。另验 48 组同一前局日志补齐，先收比分再补齐仍可登记。
- `Correction during a partial draft`。次局或第三局按席选择文明期间，前局改判仍为原赢家，局位和选择均保留。首次修复在改判后清空检查用的前缀，27 组中有 18 组误关。修正后 27 个首次开局均可登记，收到报告后全部关闭。
- `The same side chooses maps` 和 `Contradictory targets`。第一批独审发现每局同方选图也会让后局片段看似完整。主会话另验重编编号 144 组，修复前有 60 组误判，24 个正常补录均保留。对本局文明之后接入的上报、重开与续局，显式目标和隐含末席冲突的 18 组，先前只拦住 6 组。两项修复后分别拒绝 144 和 18 组。
- `Old restart or resume beneath next draft`。从局间另送后局零时表头，附首局已经核过的重开或续局。前缀、单条与重复发送等 48 组在修复前误关 48，修复后均保留后局登记资格。直接离开后局开局或收到后局自身的进度仍须关闭。
- 以上是本地同一房间中多条路径的接收与登记试验。无来源资料时，不能凭相似的战术或选文明动作断定对应哪一局。真实跨进程服务须以可信的赛事、系列、局位和统一接收记录另行验证。

## 预览产生的编号能否影响赛务

以三种阵容的赛务示例、策略搜索和三方画像试算构成 7 对。每对只有一方先执行试算。随后两方在各自的正式房使用另一组真实动作号走到次局。另送一份只引用试算编号的孤立报告。修复前不预览均暂停，先预览的 7 例全部意外识别了临时号。改为只在独立输入副本中尝试候选指令。`Uncommitted start names` 的 14 次检查均暂停，预览与不预览结果相同。此处仅验证本地计算件的来源隔离。

## 从不能定位的片段恢复完整赛制

`Return from a fragment to a complete source`。三种阵容、第 2 或第 3 局、手录及四种赛务字段变化、是否再次编辑、先恢复完整赛制再发新报告或同时恢复与补报，共 120 组。原先即使改回的记录已可按正式赛制核对，仍因日志前缀没变而跳过确认计数，120 组均允许在旧开局迟登。修复后只送达旧局资料时 120 组保留登记资格，收到新编号的后局报告后全部拒绝。继续重放并确认，120 组均未得到迟登标签。

## 确认目标与报点授权复核

- `Confirmation missing its report`。旧版缺失上报的明确目标有机会错误放行。三种阵容，各 4 份故意错引的确认，先核对原始登记资格，再导入错误记录，应全部暂停。
- `Closed communication does not revive`。四个席位方向分别在发送、送达、收取、确认之后关闭再开。旧消息应不可再显示或推进。新号可以发送和成功收取。方向、撤权、旧票及反向对照另见 [F 自查](../reviews/self-F.md)。
- 浏览器额外检查模拟现场与独立演练来回切换。演练中的重授不能撤销现场禁令。分别在两种宽度自 P01、P02 赛前题开始，先完成禁选再进现场。初次脚本跳过禁选，赛前没有现场接收席，等待超时。按有效开局修订检查顺序。模拟现场重授后新报点可收。P02 加验跨方来回关闭，前端不提供从关闭过的方向取回旧报点的入口。这套补充用例独立于 11 路正式走查。在本功能目录执行，使用既有 Chrome 和项目浏览器核对依赖，控件等待上限 30 秒，限本地合成。

```sh
node - <<'JS'
const {chromium}=require('../../outputs/academy-web-audit/node_modules/playwright-core'),assert=require('node:assert/strict')
;(async()=>{
 const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--disable-gpu'],headless:true})
 try{for (const width of [1280,390])for (const kind of ['P01','P02']){
 let neg=0, pos=0
 const p=await b.newPage({viewport:{width,height:880},offline:true,reducedMotion:'reduce'}),click=s=>p.locator(s).click(), count=s=>p.locator(s).count()
 p.setDefaultTimeout(30000)
 const fresh=async()=>{
   await p.goto(require('url').pathToFileURL(process.cwd()+'/prototype/index.html').href+'?new='+Date.now())
   if(kind==='P02'){await click('#edit');await p.selectOption('#preset','P02');await click('#open')}

   await click('#nav-draft');await click('#auto');await click('#nav-team')
 }
 await fresh()
 async function mode(x){await p.selectOption('#access',x);await click('#nav-team')}
 await mode('live');await p.selectOption('#recipient','A2');await click('#takeRight')
 await mode('drill');await p.selectOption('#recipient','A2')
 if(await p.locator('#takeRight').isEnabled())await click('#takeRight')
 assert(await p.locator('#send').isDisabled());await click('#reissue')
 {
   await mode('live');await p.selectOption('#recipient','A2')
   assert(await p.locator('#send').isDisabled());assert(await p.locator('#reissue').isEnabled())
 }
 await click('#reissue');assert(await p.locator('#send').isEnabled())
 await p.fill('#message','new grant');await click('#send');await click('#deliver');await click('#receive')
 assert((await p.innerText('#inbox')).includes('new grant'))
 await mode('drill')
 if(kind==='P02'){
   for(const [s,r] of [['A1','C1'],['A2','C1'],['C1','A1'],['C1','A2']]){
     for(let i=0;i<3;i++){
       await p.selectOption('#sender',s);await p.selectOption('#recipient',r)
       if(!await p.isChecked('#link'))await click('#link')
       await p.fill('#message','old-'+s+r+i);await click('#send')
       if(i>0)await click('#deliver')
       if(i>1)await click('#receive')
       await click('#link');await click('#link')
       assert(!(await p.innerText('#inbox')).includes('old-'))
       assert(await p.locator('#send').isEnabled())
       for(const action of ['#receive','#deliver','#acknowledge'])if(await count(action))assert(await p.locator(action).isDisabled())
     }
   }
 }
 console.log(width,kind,'revoked and reissued, old cross-party messages unavailable')
 await p.close()
 }}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
JS
```

## 同一开局的上报和消息通道

在本目录执行 `node proof/integration.js`。三种阵容均从已确认首局、允许登记第二局开始。用独立房间分别尝试九种送法。完整记录、仅两条上报、分次、同源旁支、两个新号及倒序共 18 组均暂停。仅一条能定位的孤立旧局记录、原件和同文重送共 9 组保留。另用 [A07](core.js) 和 [赛务对照](event.js) 检查已附确认时改写编号、胜者或目标的处理。

全局与队内开关原先没有记发送时的许可代次。在两种阵容分别于发送后或送达后关开两种开关，8 组旧消息原先都能收取，现均不能。另验同一 48 组的两种路径。直接赋值取有效演练头，受控重建用 `F.channel` 和 `F.resume`。每套包含 40 组受影响的消息和 8 组应保留的跨方消息，正常新发均可确认。随包跨域脚本持久保留第二种，第一种另见 [F 验证](team.js)。本机关掉再开启某个方向的 48 组补验也已重跑，反向与新发可用。早期一次临时拼接错误将辅助函数放在调用后，脚本未执行，修正后从头独立重跑。跨进程状态仍需服务认证。

下方复验 P02 首方队内两个方向。每次在发送、送达、收取或已确认时切换甲丙互通，只改一项。旧版 1280 与 390 宽度各丢失 8 组有效队内报点。合格时能按原进度继续至确认并显示原正文。此项与上方旧跨方消息失效对照，不能只清空整个收件区。

```sh
node - <<'JS'
const {chromium}=require('../../outputs/academy-web-audit/node_modules/playwright-core'),assert=require('node:assert/strict')
;(async()=>{const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--disable-gpu'],headless:true})
try{for(const width of [1280,390]){
const p=await b.newPage({viewport:{width,height:880},offline:true,reducedMotion:'reduce'}),click=s=>p.locator(s).click(),enabled=s=>p.locator(s).isEnabled()
p.setDefaultTimeout(30000)
await p.goto(require('url').pathToFileURL(process.cwd()+'/prototype/index.html').href)
await click('#edit');await p.selectOption('#preset','P02');await click('#open');await click('#nav-draft');await click('#auto');await click('#nav-team')
let n=0,missing=0
for(const [s,r] of [['A1','A2'],['A2','A1']])for(const i of [0,1,2,3]){
 await p.selectOption('#sender',s);await p.selectOption('#recipient',r)
 const body='same'+s+r+i
 await p.fill('#message',body);await click('#send')
 const a=['#deliver','#receive','#acknowledge']
 for(let j=0;j<i;j++)await click(a[j])
 await click('#link')
 n++
 if(i<3&&!(await enabled(a[i]))){missing++;continue}
 for(let j=i;j<3;j++)await click(a[j])
 if(!(await p.innerText('#inbox')).includes(body))missing++
}
assert.equal(n,8);assert.equal(missing,0);console.log(width,'total',n,'missing',missing)
await p.close()
}}finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1})
JS
```

**多条消息与无关撤权。** 另在同一房间让队内消息等候，先收跨方消息，再返回队内方向。撤销第三方接收权后仍可确认队内消息。第二条队内消息送达时仍不见正文，实收后可在两条间切回。原文重试不丢进度，撤销本席再重授后两条旧消息都不可用，新发可收。1280、390 两种宽度各从新房独立重跑通过。步骤只验主持人的离线合成练习。

```sh
node - <<'JS'
const {chromium}=require('../../outputs/academy-web-audit/node_modules/playwright-core'),assert=require('node:assert/strict')
;(async()=>{const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--disable-gpu'],headless:true})
try{for(const width of [1280,390]){
const p=await b.newPage({viewport:{width,height:880},offline:true,reducedMotion:'reduce'}),click=s=>p.locator(s).click(),enabled=s=>p.locator(s).isEnabled()
p.setDefaultTimeout(30000)
await p.goto(require('url').pathToFileURL(process.cwd()+'/prototype/index.html').href)
await click('#edit');await p.selectOption('#preset','P02');await click('#open');await click('#nav-draft');await click('#auto');await click('#nav-team')

const choose=async(s,r)=>{await p.selectOption('#sender',s);await p.selectOption('#recipient',r)}
const post=async msg=>{await p.fill('#message',msg);await click('#send')}
const text=()=>p.innerText('#inbox')
await choose('A1','A2');await post('team1')
await click('#link');await choose('C1','A2');await post('info')
await click('#deliver');await click('#receive')
assert((await text()).includes('info'))
await choose('A1','A2');assert(!(await text()).includes('info'))
await click('#deliver');await click('#receive')
assert((await text()).includes('team1'))
await choose('A1','C1');await click('#takeRight')
await choose('A1','A2');assert((await text()).includes('team1'));await click('#acknowledge')
await post('team2')
await click('#link')
assert(!(await text()).includes('team2'))
await click('#deliver');assert(!(await text()).includes('team2'))
await click('#receive');assert((await text()).includes('team2'))
await p.selectOption('#signal','1');assert((await text()).includes('team1'));assert(!(await text()).includes('team2'))
await p.selectOption('#signal','2');await p.fill('#message','team2');await click('#retrySignal')
assert((await text()).includes('team2'));await click('#acknowledge')
await p.selectOption('#signal','1');assert((await text()).includes('team1'))
await click('#takeRight');await click('#reissue')
assert(!(await text()).includes('team1'))
assert(!(await text()).includes('team2'))
await post('team3');await click('#deliver');await click('#receive');assert((await text()).includes('team3'))
console.log(width,'direction, unrelated recipient, previous message, resend, revocation OK')
await p.close()
}}finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1})
JS
```

## 恢复到待判祖先后再接收报告

在本目录执行 `node proof/integration.js`，最后一组同时检查 `B.openingEligible`、`G.register` 和 `G.cohort`。以已确认一局并打开下一局的房间为起点。先恢复到上报未确认的旧版，再用不同编号对同一开局上报，或交换两步的顺序。分别用一次普通修订重录相同内容作为对照。即使旧的确认片段紧跟着到达，也不能代替对当前冲突的处理。

|取值|组合|
|---|---|
|阵容与局位|单人、两席对一席、三方各取第一局和第二局|
|接收与恢复|恢复或重新录入、完整日志或单独片段、恢复在前或在后|
|上报与确认|新号另一胜方、新号同胜方、原件重送、无新增报告。旧确认在前、在后或不送|

按上表交叉，共 576 组。两份不同编号的未决报告必须先核实，288 组均不能登记或获取标签。原件重送或无新增报告的 288 组均保留正常后局登记，后局实际确认后能产生本版标签。修复前，恢复旧版并接收新号可以误得三个肯定结果，普通修订的相同对照会拒绝。主验的 288 组普通修订先独立跑通，修正恢复逻辑后完整复验。更复杂的撤销、重新确认和重赛见 [A 自查](../reviews/self-A.md)。

**逐席核对。** 初版最后一步仅传空观察表，能核实登记与查询资格，不能验证实际胜负标签。复核时保留空表，另给每个席位一份与预先登记一致的采用记录。288 组正常登记在空表时均失访，标签数为零。提供采用记录后共 864 个席位，按实际确认的 B 方胜逐一检查，B 方都是 win，其他方均为 loss。288 组冲突中，登记返回 WINDOW，无有效回执时查询返回 UNVERIFIED，均不产生标签行。补测首次读取错误码误用顶层 code，按 G 约定改用 errors[0].code 后完整重跑。未检验真实采纳、因果关系或效果。

## 片段身份、次局评价与指导卡

在原版的双人、不等人数、三方样本中，首局确认后删去保护行，同时改动 A1 文明，次局登记被误放，框架独验实际得到 9 个不应产生的标签。另在有 A2 的两种阵容上关闭和恢复指导权，未重新签发的 100000/0 旧卡与提示重新出现。两项分别回到 A 和 F 修订。

[整链脚本](integration.js)加入两组常驻对照。第一组固定同一个目标开局和一条新编号报告，依次保留全部选择、移去保护、移去前三步。各自比较原文与只换 A1 文明、编号或行动方。27 组异文均拒后局登记，不能形成逐席结果。9 组合规输入保持后局资格，用合成采纳记录代表实际执行，27 个标签均来自有效登记。第二组对训练阶段政策、当前授权、教练和接收资格逐个关闭再开，含直接赋值和序列化恢复共 16 组。旧卡、提示始终不复现，合法报点不变。同一服务毫秒内，重新签发前一序仍不可读，从签发序号起可读。

主会话另复算 294 组开局、360 组跨局与 152 组指导变化，后者含 24 组不影响当前指导的对照。主机输入为合成的当前有效头。仅凭客户端旧副本无法验证撤权记录、历史回滚或实战人员身份，生产须重取权威状态。

## 全新演练房的首次签发

产品与工程全审发现，旧版只检查已有卡的失效，空卡初次填入时缺独立签发证据。主会话在两种阵容复现。修订后，整链脚本按双人、不等人数和三方，分别在赛前、局内、赛后、独立训练和已确认的局间，交叉先开授权和先填卡共 30 组。未签发时历史与当前均无正文、提示和接收入口，重新读档仍无。调用合成签发操作后，只有从当前服务点开始才读到。清空后回填原件不能恢复。仅核离线主持状态，未验证生产服务。

## 指导内容与未校准预测

框架复审发现，即使没有独立校准证据，旧版仍会把自填的预测作为正式指导带给队员。主验复现于三种阵容的独立训练和已确认局间，正文和解释均能影响展示，重新读取仍存在。现按[协作约束](../team.md)验证可发布的内容。整链脚本在这六个起点交叉正常解释、超时和无效解释，18 组可用内容按各自条件显示。分别改正文、注释，放入百分比、中文转述、英文小数共 108 组。检查签发结果、失败响应、已签记录异文冷读的正文与提示。来源限制与撤权、收件人及签发时点同时生效。未建立真实预测能力。
