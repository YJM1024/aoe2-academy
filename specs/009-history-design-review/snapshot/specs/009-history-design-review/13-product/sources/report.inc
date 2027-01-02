// 009 13C1 · 赛后双塔与报告。只按 09F 原子读，不把教学关联提升成调用记录。
const cards={E01:'身份、时基与范围',E02:'升代与早期交战',E03:'木账和产能',E04:'城堡时代与两轮投入',E05:'守门与撤回',E06:'玩家一的换防条件',E07:'分兵与通行',E08:'西坡四骑的实际调动',E09:'东门接触与破口',E10:'揭晓前的过程分析',E11:'局内结算',E12:'选材与缺口',E13:'收报延后假设'};
const mrTitles=['','比赛概况','比赛进程与双方战略','关键战术与局势变化','决策分析与替代方案','分项表现评估','策略优化与后续验证','附录 · 证据与补充分析'];
const mrLayers={M0:'对局来源',M1:'事件',M2:'观测',M3:'量值',M4:'行为',M5:'行动结构',M6:'阶段',M7:'结算',L0:'已知信号',L1:'执行进度',L2:'战术关系',L3:'战术选择',L4:'组合',L5:'多波施压',L6:'阶段战略',L7:'全局解释'};
const mrPhase={process:'过程',prior_A:'A 当时可知',prior_B:'B 当时可知',simulation:'条件推演',reveal:'揭晓'};
const mrWho={A:'A',B:'B',AB:'双方',system:'系统',scene:'场景'};
const mrCardText={
 'E01.game':'双汊渡口 · 自定义陆地，G1 单挑征服。A 蓝方法兰克，B 红方不列颠。西坡 W 经渡口 F 或南外路 S 通东门 G，集合点在门内。',
 'E01.clock':'游戏时钟从 00:00 起。所列秒值精确，乘 1000 即游戏毫秒。持续段含起不含末，结算另读。',
 'E01.window':'过程窗共 1680 秒，覆盖双方位置、阶段锚和关键任务。经济、输入与侦察只查各自记录段。',
 'E01.anchors':'双方共同节点为 00:00、12:00、20:00、26:10 与过程窗末。A 另有 09:40 和 24:40，B 另有 09:00 和 24:18。共同分段还取 B 的 09:00 与 A 的 24:40。',
 'E02.era':'原样例称首次升代为封建时代。称谓本身未提供独立时钟。',
 'E02.age':'双方从开局采集。A 07:30 开研、09:40 生效，09:00 外侧木线仍作业。B 06:50 开研、09:00 生效。',
 'E02.bow':'B 靶场 b1 在 09:50 完成，09:55 开训，10:30 创建弓手 b2，11:00 抵达，11:03 伤及 A 木工 a1。09:00 至 11:03 含末事件，弓手接触未见更早命中。',
 'E02.reply':'A 在 11:00 见敌，11:04 令 a1、a2 离开，两人 11:08–11:38 停采，11:38 在内侧复工。b2 未跟入，其他兵种此前接触待核。',
 'E03.wood':'[12:00,15:00) 及边界读数。120 ＋ 140 ＋ 160 − 100 − 140 ＝ 180 木，与期末读数相符。没有逐笔时刻。',
 'E03.reserve':'14:55 计划在 15:10 支付 160 木，尚未扣账。没有到期实付记录。',
 'E03.a3':'马厩 a3 在 [12:00,15:00) 可判。忙至 14:24，排队受阻至 14:34，随后空闲。忙 144、阻 10、闲 26 设施秒。',
 'E03.a4':'马厩 a4 在 [13:00,15:00) 可判。忙至 14:36，随后空闲。忙 96、闲 24 设施秒。',
 'E03.pop':'A 在 [14:04,14:34) 满人口，共 30 秒。是否受阻另看各设施队列。',
 'E04.build':'A 18:40 进入城堡时代，随后有骑兵出产，20:00 在门内集结。B 18:00 进入城堡时代，18:10 继续投入靶场，19:50 前线攻城设施 b3 建成。资源分配比例未知。',
 'E04.first':'B 的首批冲车 r1、r2 在 23:40 接触东门。',
 'E04.order':'B 在 24:18 下达独立生产指令 p2，另有 r3 待命。未提供 r3 的精确待命时间。下令不证实开工。',
 'E04.second':'B 的 r4 在 24:54 交付。25:00，r3、r4 和独立护卫 h 出发，25:50 接触东门。这批部队另有任务根。',
 'E05.goal':'A 在 23:40 看见护卫与器械间的空隙，23:44 定下目标，先清冲车再退出，避免追击。',
 'E05.team':'A 的门内小队 a5–a8 于 23:50 出击，24:40 已回到内侧，未追出设防区。西坡 a9–a12 是另一队。',
 'E05.destroy':'A 的 a5–a8 在 24:08 摧毁 B 的 r1，24:24 摧毁 B 的 r2。两次摧毁分别归属同一门内小队。',
 'E05.gate':'东门 G 同代读数从 23:40 的 1600 降到 24:40 的 620，仍由 A 控制。无法逐车分摊。',
 'E06.a':'A 在 24:48 制订计划，西坡四骑须在 26:00 或之前整队到东门内侧交接。允许压线。',
 'E06.b':'A 于 25:12 可直接启程。南外路含启动 42 秒，只保证通行至交接期限。近路若一直畅通需 18 秒。无新增支付或前置，不能用拆队代替整队。',
 'E06.c':'a9–a12 自 24:40 在西坡警戒，25:12 可调。没有可靠替班，撤出后原防区受损情况未知。',
 'E06.seen':'A 的侦察单位在 25:10 看到 B 的三名骑兵向渡口移动。决策端是否收到另查送达。',
 'E06.d':'A 的决策端在 25:12 收到 B 三骑向渡口移动的消息。已核首次有效送达，同刻先收报，后决策。',
 'E06.open':'A 在 25:12 知道近路当时可用，无法确认对方意图或后续通行。',
 'E07.scout':'B 在 24:40 前已见到门内骑兵反击，24:50 在西坡看见 A 的 a9–a12。',
 'E07.free':'B 在 24:56 可调 b4–b6，能派往渡口或增援正面护卫，不能同时全额投入。当时不知 A 的交接期限。',
 'E07.commit':'B 于 24:56 派 b4–b6 去渡口，本人任务为限制通行。仍可能有侦察收益。',
 'E07.escort':'b4–b6 与门前护卫 h 无人员重合，未给出独立生效时刻。',
 'E07.block':'B 于 [25:34,26:30) 控制渡口 F。',
 'E07.obstruction':'渡口近路实际阻断，缺四骑遭直接拦截的记录。',
 'E07.south':'从西坡到东门的南外路仍通。不能外推其后通行。',
 'E07.receipt':'A 于 25:36 收到近路封锁确认。',
 'E08.query':'按 A 四骑同一回防任务查询 [25:12,25:40]，25:40 前没有回防令，四骑仍在西坡。重复令归原任务。',
 'E08.scan':'只查 [25:12,25:18] 含两端，未见 A 四骑在此窗整队实启南外路。',
 'E08.sequence':'25:40 同刻先下令，再受理，后启动。三个环节各有记录。',
 'E08.closed':'25:40 核实时近路已封。',
 'E08.order':'25:40 对 a9–a12 下达回防令。',
 'E08.accept':'25:40 受理 a9–a12 的回防令。',
 'E08.start':'25:40 四骑实际启动，选择南外路 S。',
 'E08.arrive':'26:22，首代四骑 a9～a12 全队抵达东门内侧 G/inside。手选渡口 F 只改变观察点。没有过点证据，途经与否待核。',
 'E08.journey':'四骑在 25:40–26:22 途中无中断。没有连续坐标，不能断言全程都走南外路。',
 'E09.attack':'B 的 r3、r4 和护卫 h 在 [25:50,26:10) 持续压门。',
 'E09.breach':'26:10 门体破坏，B 取得入口控制权。',
 'E10.reply':'A 四骑 26:32 在内侧反击，26:52 退回。',
 'E10.control':'B 自 26:10 至本段末连续控制入口 G 共 110 秒，无观测缺口。未见 A 夺回。不能把时长用到渡口。',
 'E10.limit':'东门旧损和第二轮兵力强度也可能解释突破。四骑是否足以改写战局尚无证据。',
 'E10.lock':'本例手写揭晓前的解释和反证范围，缺真实锁定记录与独立全局回执。',
 'E11.last':'末次可读状态在第 1680 秒。只提供观测上限。',
 'E11.resign':'A 在第 1680 秒发出认输信号。单凭信号无法确定胜负。',
 'E11.end':'28:00，独立局内记录确认比赛结束、B 胜。',
 'E11.sequence':'28:00 同刻依次为末读、A 认输、局内结束。',
 'E11.event':'没有赛事通道，本局无赛事裁定。',
 'E12.search':'手写五组候选。原题查首次获悉风险、四骑可调、计划有期限且外路可行的机会一次，安全窗内有效出发零次，未判零次。未自动扫描整局。',
 'E12.rule':'同一承诺的四骑和两条模板只计一次。缺行动记录列未判，窗外走外路不计入窗内响应。',
 'E12.a':'优先复核 A 换防。原岗独占任务可能改变取舍和训练。',
 'E12.b':'再复核 B 分兵。若正面缺护卫，撤回分兵有利的判断。',
 'E12.local':'A 首轮出击和撤回有局部价值，核查目标、时机和同代摧毁。',
 'E12.wood':'木线回避作为前段对照。没有替代产出，暂不评总收益。',
 'E12.idle':'[14:00,15:00) 马厩空档属于运营观察。缺独立的后续兵力缺口，不能单列战术选择。',
 'E12.limit':'早到能否守住要补门前兵力、接敌次序、伤害与对手应变的可比对照。改判时重查引用、评价、训练与问答。',
 'E13.delay':'只把假设的首次有效送达移至 25:22。原局记录不变。'
};
const mrRows={
 game:['这是同一局吗？','双汊渡口 · 1 对 1 征服','以 FG-01、G1、双方席位与地图关系核同局，不能只比名称。'],
 order:['调动令何时下达？','25:40 · 下令','按同一任务根分开下令、受理和实启。只有命令不能推断行动。'],
 receipt:['消息何时送到？','25:12 · 抵达 A 决策端','侦察单位看到与本人收到是两条记录。'],
 wood:['木材还能另用多少？','可另用 20 木','120 ＋ 140 ＋ 160 − 100 − 140 ＝ 180。另留尚未扣账的 160 木。没有 B 账，不能算两方差额。'],
 capacity:['两座马厩忙了多久？','240/300 设施秒 · 80%','a3 忙 144、阻 10、闲 26。a4 忙 96、闲 24。两座合计 240 忙、10 阻、50 闲。'],
 pop:['满人口是否都在阻塞？','满人口 30 秒 · 受阻 10 设施秒','只计 a3 有排队反馈的 [14:24,14:34)，不能把整段乘以两座。'],
 labor:['两人停采多久？','历时 30 秒 · 60 工人秒','11:08–11:38 同时停采。不可折成后窗木损。'],
 recall:['有更早的回防令吗？','25:40 前未见同任务回防令','同队四人不拆成四次选择。只在完整覆盖的 [25:12,25:40] 查询。'],
 sequence:['哪个事件在前？','续投令早于末车被毁 6 秒','B 于 24:18 下令，A 在 24:24 摧毁 r2。缺开工时刻，不断言生产已经开始。'],
 castleA:['A 何时升城堡时代？','A · 18:40','随后有骑兵出产，未给精确产时。'],
 castleB:['B 何时升城堡时代？','B · 18:00','继续投入靶场是另一件事。'],
 'E11.last':['最后读到什么时候？','第 1680 秒 · 末次观测','只能说明读到这个时点。不能用它推算局长或胜负。'],
 'E11.resign':['谁发出认输信号？','A · 认输信号','信号在第 1680 秒发出。是否已经结束、哪方获胜，仍要另看局内结算。'],
 'E11.sequence':['三项记录谁先谁后？','末读 → A 认输 → 局内结束','三项记录同在第 1680 秒，顺序来自同刻次序记录。少了独立结束就不能核完整顺序。'],
 'E11.event':['有赛事裁定吗？','本局无赛事裁定','这是一场非赛事对局。局内胜负与赛事裁定分别查证。'],
 end:['局内结果有独立依据吗？','B 胜 · 28:00','局内结束 1680000 毫秒减开始 0。末读、认输、同刻顺序和赛事裁定各有独立字段。'],
 cue:['A 可从何时考虑换防？','25:12 · 有效收报','先核本人的送达记录与顺序，不能用全图信息替代。'],
 accept:['回防令是否被受理？','25:40 · 受理','只有受理记录仍不能确认实启。'],
 start:['何时真正离开西坡？','25:40 · 整队实启','四骑选择南外路 S。行动记录与指令分开核查。'],
 arrival:['援兵何时到齐？','26:22 · 东门内侧','首代四骑 a9～a12 已整队到齐。手选渡口 F 不改实到地点。交接与破口分开核对。'],
 renew:['第二批是全败后才补的吗？','24:18 续投，24:24 末车被毁','独立生产令 p2 比 r2 被毁早 6 秒。不能由此断言何时开工。'],
 alternative:['哪一种解释站不住？','续投令早了 6 秒','24:18 已下令，24:24 才失去首轮末车。排除“看见首轮全败才下令”，不能反推出唯一动机。'],
 slack:['四骑当时还来得及吗？','最晚 25:18 · 起初余 6 秒','A 须在 26:00 或之前整队到东门内侧交接。外路含启动 42 秒。25:12 整队可调，同刻先收到有效首报，后决策。最晚 25:18 出发。原岗代价待核。'],
 overlap:['控渡与攻门重合多久？','两路重合 20 秒','控渡 [25:34,26:30)，压门 [25:50,26:10)。取较晚起点和较早终点，重合不能证明直接拦截。'],
 successive:['第二轮何时接触东门？','25:50 · 第二批抵门','r4 在 24:54 交付，25:00 与 r3、护卫 h 独立出发。第二批接触与压门开始同刻。'],
 interval:['两次接触相隔多久？','23:40 → 25:50 · 相隔 130 秒','只比较两批在东门接触的时刻。两次接触之间的 130 秒不能当作停战时间。'],
 allocation:['B 升代后投向哪里？','18:10 · 继续投入靶场','后续攻城设施另查。缺双方资源总账，不估整局投入份额。'],
 challenge:['还有哪些解释？','旧损和第二轮兵力强度','东门耐久从 1600 降至 620。城门旧损与第二轮兵力强度也可能解释突破。无法据此认定封路决定胜负。'],
 lock:['这次判断经过独立验证吗？','缺可比对照与独立复核','手写示范无法证明揭晓前已锁定判断。需补门前兵力、伤害、接敌顺序和对方应变。']
};
const mrWords=str=>str.split(' ');
const mrBy=(rows,key)=>Object.fromEntries(rows.map(x=>[x[key],x]));
const mrSent=mrBy(REPORT.sentences,'id'),mrClaims=mrBy(REPORT.claims,'claim'),mrFields=mrBy(REPORT.fields,'原子');
// 分析和报告共用原子到结算段的定位。跨章来处另由“回原引文”保留。
const mrEndClaims={'E11.last':'F103.1','E11.resign':'F103.2','E11.sequence':'F103.4','E11.end':'F103.5','E11.event':'F103.6'};
function mrEndPick(atom){
 const key=Object.hasOwn(mrEndClaims,atom)?atom:'E11.end';
 return {layer:'M7',instance:key==='E11.end'?'end':key,claim:mrEndClaims[key],atom:key,ch:'1',sentence:'F103',stat:'end'};
}
const mrExamples=REPORT.layers.concat([
 ...Object.entries(mrEndClaims).filter(([id])=>id!=='E11.end').map(([id,key])=>{
  const c=mrClaims[key];
  return {层:'M7',实例键:id,主体:mrWho[c.subject],显示单元:mrSent[c.sentence].display_unit,落句:key,逐件回查:c.support};
 }),
 {层:'M3',实例键:'pop',主体:'A',显示单元:'05b',落句:'F504.2',逐件回查:'E03.a3 E03.pop'},
 {层:'M3',实例键:'labor',主体:'A a1 与 a2',显示单元:'05c',落句:'F507.2',逐件回查:'E02.reply'}
]);
const mrParts=Object.fromEntries(REPORT.sentences.map(x=>[x.id,REPORT.claims.filter(c=>c.sentence===x.id)]));
const mrStat=id=>({'E03.wood':'wood','E03.reserve':'wood','E03.a3':'job','E03.a4':'job','E03.pop':'pop','E02.reply':'labor','E04.build':'age'}[id]||(id?.startsWith('E11.')?'end':undefined));
const mrDefault={wood:'E03.wood',job:'E03.a3',pop:'E03.pop',labor:'E02.reply',end:'E11.end'};
const mrStatExample={wood:'wood',job:'capacity',pop:'pop',labor:'labor'};
const mrEvidenceOK=id=>{
 if(id.startsWith('E11.')&&(mem.m.end==='none'||mem.m.end==='gap'&&['E11.end','E11.sequence'].includes(id)))return false;
 if(mem.m.control===false&&['E07.block','E07.obstruction'].includes(id))return false;
 if(mem.m.breach===false&&id==='E09.breach')return false;
 return !!mrFields[id];
};
const mrValid=cl=>mrWords(cl.support).every(mrEvidenceOK);
const mrTone=id=>({'A':'A 本人','B':'B 本人',public:'公开',process:'赛后过程',scout:'侦察单位',outcome:'局内结算',simulation:'推演'})[REPORT.atoms[id].scope];
const mrStatus=()=>['gap','none'].includes(mem.m.end)?'<p class="warn mr-gap">'+(mem.m.end==='none'?'结算材料已移除。':'结束记录已移除。')+'胜负待核 · 时长待核。过程窗与末次观测不能补作结算。</p>':'';
// 09F §2。原文只在整句及其前提可读时展示。撤回后按剩余各段的
// 独立依据重述，句中不留代词、未交代的假设或对上一段主语的借用。
// 键为段的原编号。缺依据的段只保留核对位置，不能参与重新成文。
const mrShortcut='若玩家一的四骑在 25:40 改走近路且全程畅通，按 18 秒估算，预计 25:58 抵达';
const mrReread={
 F102:{1:'本报告从赛后视角对照双方。',2:'位置、阶段和关键任务有独立的 1680 秒观测窗。',3:'经济、侦察与操作仅在列明的观察段内可核。'},
 F103:{1:'末次可读状态在第 1680 秒。',2:'玩家一在第 1680 秒发出认输信号。',6:'本局无赛事裁定。'},
 F104:{1:'玩家二先以弓手骚扰伐木区。',2:'玩家二两次攻打东门。',3:'玩家一出击摧毁了首批冲车。',4:'第二轮攻门与玩家二控制渡口的时段重合。',5:'玩家二在突破后保持了东门入口的控制权。'},
 F105:{1:'玩家一的西坡四骑于 26:22 全队抵达东门内侧。'},
 F106:{1:'城门旧损和第二轮兵力都可能影响战果。',2:'渡口限行对战果的影响待核。',3:'无法断定玩家一的四骑早到就能守住东门。'},
 F212:{1:'玩家二在 24:56 派三骑去渡口。',3:'玩家二的第二批冲车与护卫于 25:50 抵达东门。'},
 F214:{1:'玩家二于 26:10 突破东门。',2:'玩家二从突破东门起一直控制入口到观察终点。',3:'玩家二控制渡口的时段止于 26:30。'},
 F307:{2:'玩家一在 25:36 收到近路封锁确认。收报时间不能代替控制开始时间。'},
 F310:{
  1:'原局玩家一的四骑在 25:40 选择南外路启动。',
  2:'玩家一的四骑在 25:40 启动时近路受阻。对照中只假设近路全程畅通。',
  3:mrShortcut+'。',
  4:mrShortcut+'，比原局 26:10 的破口早 12 秒。',
  5:'原局四骑从南外路启程，实际抵达比破口晚 12 秒。',
  6:'原局四骑连续行军 42 秒，比全程畅通的近路估时 18 秒长 24 秒。差值不能直接归因于封路。'
 },
 F311:{1:'玩家一首轮清车有效。',2:'玩家一的四骑未赶上破口前的防守。',3:'玩家一的四骑到场后参加了内侧反击。',4:'玩家二续投冲车，限制通行与第二轮攻门的时段重合。',5:'玩家二在突破后维持了东门入口的控制。'},
 F312:{1:'渡口封锁改变了可用路线。',2:'城门旧损和第二轮兵力强度都可能影响东门防守。',3:'缺少提前交战的可比记录和独立全局复核。',4:'现有证据不能证明渡口封锁是唯一胜因。'},
 F313:{2:'玩家一认输的主观原因仍然未知。'},
 F417:{2:'玩家一的四骑抵达东门后参加了内侧反击。'},
 F422:{4:'玩家二派三骑去渡口，也可能有侦察目的。',5:'玩家二持续攻门，仍不足以证明护卫充足。'},
 F513:{2:'玩家一的四骑连续行军 42 秒，比近路全程畅通的估时 18 秒长 24 秒。差值不能直接归因于封路。',4:'在可核的时段内，玩家一仍可走南外路回援。'},
 F514:{1:'玩家二续投了冲车。',3:'玩家一的四骑留守西坡至 25:40。',4:'玩家一是否应提前调兵，取决于西坡与东门防务的优先级。'},
 F604:{1:'若交接期限失证、西坡不可离岗或外路不再可靠，玩家一应停止套用原时限。'},
 F605:{1:'玩家二可先核实对方预备队的位置，再分配三骑。',3:'玩家二下次派兵前还需核实正面护卫需求。'},
 F606:{2:'若对方已走外路或正面护卫不足，玩家二应重评三骑能否转为护卫及所需时间。'},
 F616:{1:'若玩家一的四骑于 25:12 即走近路且一路畅通，预计 25:30 到达门内。'},
 F617:{2:'现有记录无法确认玩家一的西坡四骑是否曾尝试渡河。'},
 F618:{2:'正面护卫需求不明时，玩家二不宜把分兵列为优选。'},
 F611:{1:'外路抵达时间的预测以过了交接期限仍能按原行程通行为条件。',2:'试算保留原局四骑从 25:40 至 26:22 的连续行军记录。'},
 F701:{1:'按 25:12 的路线估时，若近路全程畅通，玩家一的四骑走近路更快。',2:'玩家一在 25:12 无法确认近路全程畅通。',3:'若通行有可靠保障，玩家一可优先比较近路。'},
 F702:{1:'玩家二下达续投指令早于首轮最后一车被毁。',2:'玩家二在第二波突破后连续控制东门入口 110 秒。',3:'玩家二控制渡口的时段止于 26:30。'},
 F705:{2:'无法确认玩家二少三骑护卫的净代价。',3:'需补证玩家二在 24:56 能否得知对方选路，并核对正面护卫需求与两种部署的战损。'},
 F706:{2:'玩家一的四骑 26:22 抵达，比计划交接的 26:00 晚 22 秒（1582 − 1560 ＝ 22 秒）。缺破口记录，无法核对是否赶上防守。'},
 F707:{1:'若首次送达失效且没有等效早期证据，只能确认玩家一后来收到了封路消息。',2:'若缺少有效的早期消息，就无法判断玩家一当时是否曾有按期交接的机会。'},
 F708:{1:'若独立换防计划缺失，26:00 仅能作为练习假设。',2:'若缺少换防计划，就不能评价玩家一相对原目标是否迟到。'}
};
const mrPause='〔依据缺失，暂停本项〕';
const mrHeld={
 F103:'结算材料已撤，局内结果与赛事裁定均待核。',
 F214:'破口与渡口控制的记录均缺失，两地时段待核。',
 F215:'缺少独立结束记录，局内结果待核。',
 F308:'缺少渡口控制轨，无法核对两路重合时长。',
 F309:'缺少破口记录，无法计算突破后的入口控制时长。',
 F313:'缺少结算材料，暂停赛果与过程的对照。',
 F412:'缺少破口记录，无法比较四骑抵达与破口的先后。',
 F613:'缺少渡口控制轨，暂停用本局验证封锁与护卫的配合。',
 F704:'缺少破口记录，暂停用到场差评估守门效果。'
};
const mrPartial=()=>!mrEvidenceOK('E11.end')||!mrEvidenceOK('E09.breach')||!mrEvidenceOK('E07.block');
// 撤结束后保留独立过程窗。相邻的解释不能预设已经封渡、已经破门。
function mrChanged(id){
 return id==='F102'&&!mrEvidenceOK('E11.end')||id==='F106'&&!mrEvidenceOK('E07.block')||
  id==='F312'&&!mrEvidenceOK('E09.breach')||mrParts[id].some(c=>!mrValid(c));
}
function mrIndependent(c){
 return mrValid(c)?mrReread[c.sentence]?.[c.claim.split('.')[1]]:null;
}
function mrPartText(c){
 return mrChanged(c.sentence)?mrIndependent(c)||mrPause:c.segment;
}
function mrFull(line){
 if(!mrChanged(line.id))return line.text;
 const pieces=mrParts[line.id].map(mrIndependent);
 // 近路预测与破口差共用同一前提。分开查时各自写全，连读时只说一次。
 if(line.id==='F310'&&pieces[0]&&pieces[2]){
  const [start,block,forecast,early,actual,elapsed]=pieces;
  return start+(block?'启动时近路受阻。':'')+(early||forecast)+(actual||'')+(elapsed||'');
 }
 const text=pieces.filter(Boolean).join('');
 return text||mrHeld[line.id]||'本句依据待核。';
}
function mrScope(line){
 const id=line.id,num=Number(id.slice(1));
 if(num>=203&&num<=214)return num%2?'玩家一':'玩家二';
 if(id==='F305')return '25:12 · 玩家一';
 if(id==='F306')return '25:18 · 玩家一';
 if(id==='F310')return '玩家一 · 原局与近路假设';
 if(id==='F706')return mrChanged(id)?'如何核对交接差？':'怎样核对 22 秒与 12 秒？';
 return '';
}
function mrLabel(line){
 return [line.display_unit+' · '+line.id,line.kind,mrScope(line),mrChanged(line.id)?mrParts[line.id].some(mrIndependent)?'按现有依据重述':'待核':''].filter(Boolean).join(' · ');
}
// 反查、节选与主题页各自可独立打开。正常引用保留原句上下文，标出
// 本次核对的分句。改写后只引用可独立成立的本段，不连带相邻断言。
function mrQuote(c){
 const line=mrSent[c.sentence],changed=mrChanged(c.sentence);
 const scope=[mrScope(line),changed?'按现有依据重述':'加粗处为本段'].filter(Boolean).join(' · ');
 const text=changed?esc(mrPartText(c)):mrParts[line.id].map(p=>p===c?'<b>'+esc(p.segment)+'</b>':esc(p.segment)).join('');
 return '<span class="mr-quote"><span class="mr-context">'+esc(scope)+'</span><span class="mr-citation">'+text+'</span></span>';
}
function mrNotice(){
 return mrStatus()+(mrPartial()?note('部分复盘 · '+[!mrEvidenceOK('E09.breach')?'破口记录缺失':'',!mrEvidenceOK('E07.block')?'渡口控制轨缺失':''].filter(Boolean).join('，')+
  (mrEvidenceOK('E09.breach')&&mrEvidenceOK('E07.block')?'':'。')+'受影响的句子按现有依据重述。缺少记录不表示事件没有发生。'):'');
}
function mrAction(action,key,label,chosen,cls=''){
 return `<button type="button" class="${esc(cls)}" data-a="${action}" data-id="${esc(key)}"${chosen==null?'':' aria-pressed="'+chosen+'"'}>${label}</button>`;
}
function mrClear(){
 return {claim:null,sentence:null,instance:null,atom:null,layer:null,stat:null,mrTheme:null};
}
function mrEndControls(){
 return bar(...[['gap','移除结束记录'],['none','移除整份结算'],['ok','恢复结算并重配']].filter(([id])=>mem.m.end==='none'?id==='ok':(mem.m.end||'ok')!==id).map(([id,t])=>btn(t,'mEnd',{id})));
}
const mrTrack=()=>bar(btn(mem.m.control===false?'恢复控制轨':'移除控制轨','mControl'));
const mrBackStat=(stat,atom)=>stat?jump('回双方概览','M03',{stat,atom}):'';
const mrName=id=>REPORT.atoms[id].part;
function mrMaterial(id){
 if(id==='E10.limit'&&!mrEvidenceOK('E09.breach'))return '东门旧损和第二轮兵力强度都可能影响守门效果。四骑是否足以改写战局尚无证据。';
 if(id==='E10.control'&&!mrEvidenceOK('E09.breach'))return mrCardText[id]+'这是独立的入口观测，无法据此认定门体何时被破坏。';
 if(id==='E09.attack'&&!mrEvidenceOK('E09.breach'))return mrCardText[id]+'压门时段的终点不能代替破口记录。';
 if(id==='E08.closed'&&!mrEvidenceOK('E07.block'))return mrCardText[id]+'只说明这一时点，不补作控制轨。';
 return mrCardText[id];
}
const mrLinks=(ids,pick)=>'<div class="mr-sources">'+all(ids,id=>mem.m.end==='none'&&id.startsWith('E11.')?'':mrEvidenceOK(id)?mrAction('mrAtom',id,`<span>${esc(mrName(id))}</span><small>${id}</small>`,pick===id):note(id+' · 缺原件，不能替换为邻近记录。'))+'</div>';
function mrValue(id,c){
 const key=c?.claim;
 if(id==='E05.destroy'){
  if(['F218.1','F218.3','F301.4','F303.1','F702.1'].includes(key))return '24:24 · A 的 a5–a8 摧毁第一批末车 r2 · 1464000 毫秒';
  if(key==='F301.3')return '24:08 · A 的 a5–a8 摧毁第一台 r1 · 1448000 毫秒';
 }
 if(id==='E04.build')return ({'F207.2':'18:40 · A 进入城堡时代 · 1120000 毫秒','F207.3':'A 随后有骑兵出产，精确时刻未提供','F208.1':'18:00 · B 进入城堡时代 · 1080000 毫秒','F208.2':'18:10 · B 继续投入靶场 · 1090000 毫秒','F208.3':'19:50 · B 前线攻城设施 b3 建成 · 1190000 毫秒','F209.1':'20:00 · A 门内骑兵集结 · 1200000 毫秒','F216.3':'双方整局分配比例待核'})[key]||mrName(id);
 if(id==='E04.second'&&['F304.1','F304.2','F107.1'].includes(key))return key==='F304.1'?'24:54 · r4 交付':'25:00 · 第二批出发';
 if(id==='E04.order'&&key==='F304.2')return 'r3 已待命，具体时刻未给出';
 return ({'E04.order':'24:18 · B 下令 p2 · 1458000 毫秒','E04.second':'25:50 · B 第二批接触 · 1550000 毫秒','E04.first':'23:40 · B 首批接触 · 1420000 毫秒','E08.order':'25:40 · 下令 · 1540000 毫秒','E08.accept':'25:40 · 受理 · 1540000 毫秒','E08.start':'25:40 · 整队实启 · 1540000 毫秒','E08.arrive':'26:22 · 整队抵达 · 1582000 毫秒','E06.d':'25:12 · 收报 · 1512000 毫秒','E11.end':'28:00 · 局内结束 · 1680000 毫秒'})[id]||mrName(id);
}
function mrLocation(c){
 const line=mrSent[c.sentence];
 return '第 '+line.chapter+' 章 · '+line.display_unit+' · '+c.claim;
}
// 第八版。只在赛后已核的教学原件中标出对应的原始片段。各用途另取所需项。
const mrWitness={
 'E06.a':'C1.plan · FG-01/A/1 · 首代 a9～a12 · 东门内侧 G/inside · 1560000 毫秒含等',
 'E06.b':'C1.route · C1.open · C1.cost · 南外路 S · 含启动 42000 毫秒',
 'E06.c':'C1.free · FG-01/A/1 · 首代 a9～a12 · 1512000 毫秒可调',
 'E06.d':'E06.d/receipt · A 决策端 · 1512000 毫秒 · 有效首报',
 'E06.seen':'E06.d/observation · A 侦察单位 · 1510000 毫秒 · 独立审计',
 'E08.start':'C2.start · C2.move · FG-01/A/1 · 首代 a9～a12 · 启动时选 S',
 'E08.arrive':'C3.arrival → proof-arrival → E08/arrival · FG-01/A/1 · 首代 a9～a12 · 东门内侧 G/inside · 1582000 毫秒',
 'E08.journey':'E08.journey · 同一任务的途中记录 · 不提供途经点'
};
function mrHeading(id,c){
 return `<div class="eyebrow mr-source-title">${id} · ${esc(mrFields[id]['证据主体与对象'])}</div>
 <h2 class="mr-value">${esc(mrValue(id,c))}</h2><p class="mr-material">${esc(mrMaterial(id))}</p>
 ${mrWitness[id]?'<p class="mr-witness m-note">'+esc(mrWitness[id])+'</p>':''}`;
}
function mrFindInstance(st,c){
 return mrExamples.find(x=>x.层===st.layer&&x.实例键===st.instance&&(!c||c.claim===x.落句));
}
function mrDetails(id){
 const a=REPORT.atoms[id],f=mrFields[id];
 return chapter('source-range','核对原行与时界',info([['原件','双汊渡口 · 教学原单第 '+a.line+' 行'+(a.label_lines?'，另据样例第 '+a.label_lines.join('、')+' 行':'')],['字段',id+' · '+mrName(id)],['记录范围',mrTone(id)],['游戏秒',f['原字段及游戏时界']],['说明','只摘录本项。所列游戏秒乘 1000 得毫秒。未给精确时点的记录只按字段查。']]));
}
function mrReverse(id,active){
 const refs=REPORT.claims.filter(c=>mrWords(c.support).includes(id));
 return chapter('source-reverse','哪些句子引用这一项？（'+refs.length+'）','<div class="mr-options">'+all(refs,c=>mrAction('mrReverse',c.claim,`<small>${mrLocation(c)} · ${mrSent[c.sentence].kind} · ${mrPhase[c.phase]}</small>${mrQuote(c)}`,active===c.claim))+'</div>');
}
function mrStatLink(id){
 const stat=mrStat(id);
 if(!mrStatExample[stat]&&!Object.hasOwn(mrEndClaims,id))return '';
 const target=mrEndClaims[id];
 return (target?'<div>本项对应第 01 章 · '+target+mrQuote(mrClaims[target])+'</div>':'')+bar(btn('查该项分析','mrAnalyze',{id}),btn('查该项报告','mrRead',{id}));
}
function dossier(clip){
 if(clip==='E11'&&mem.m.end==='none')return top('当前原件不可用','赛后教学')+note('该材料已撤回。可返回概览，或明确恢复同版记录再核对。')+bar(jump('回双方概览','M03',{stat:'end'}),btn('恢复结算并重配','mEnd',{id:'ok'}));
 const fields=Object.keys(mrFields).filter(id=>id.startsWith(clip+'.'));
 const atom=s.atom||mrDefault[s.stat],id=fields.includes(atom)?atom:null;
 const c=mrClaims[s.claim],origin=c&&mrWords(c.support).includes(id)?c:null;
 const example=origin&&mrFindInstance(s,origin);
 const heading=top(cards[clip]||'原件核对','FG-01 · G1 · F1 · 赛后原件 '+clip);
 const picker=`<div class="mr-fields" role="group" aria-label="本单字段">${all(fields,key=>mrAction('mrField',key,(mrEvidenceOK(key)?esc(mrName(key)):'该字段待核')+'<small>'+key+'</small>',id===key))}</div>`;
 const back=origin?bar(btn('回原引文 '+origin.claim,'mrReturnClaim',{id:origin.claim},'primary'),example?btn('回 '+example.层+' 原项','mrReturnLayer',{id:example.实例键}):''):'';
 const switches=clip==='E11'?mrEndControls():clip==='E07'?mrTrack():'';
 if(!id||!mrEvidenceOK(id))return heading+mrNotice()+note(id?'所选原字段已缺失。保留句位，重新取得同版依据后再查。':atom?'原件与字段不一致，请重新选择。':'请选要核对的字段。')+back+picker+switches;
 const f=mrFields[id],stat=mrStat(id);
 const action=({'E06.d':1512,'E07.commit':1496,'E07.block':1534,'E07.receipt':1536,'E08.arrive':1582,'E09.breach':1570})[id];
 return heading+mrNotice()+`<div class="mr-dossier m-cols">
 <article id="mr-field" tabindex="-1" class="m-panel stack">${mrHeading(id,origin)}
 ${origin?`<p class="mr-origin">${mrLocation(origin)} · ${mrWho[origin.subject]}<br>${mrQuote(origin)}</p>`:''}
 ${back}${mrStatLink(id)}
 ${bar(mrAction('mrTopic',id,'查 '+f.主题层+' · '+mrLayers[f.主题层]),mrBackStat(stat,id),action?jump('定位 '+time(action),'M04',{at:action,origin:action,atom:id,pov:'post'}):'')}
 ${mrDetails(id)}${mrReverse(id,origin?.claim)}${switches}
 </article><aside class="stack"><h3>同一原单的其他字段</h3>${picker}${note('改查字段后，按新选择找分析和原句。上一步保留来处。')}</aside></div>`;
}
function mrTowerRow(st){
 const layer=st.layer||'L3';
 const list=mrExamples.filter(x=>x.层===layer);
 if(layer==='M7'&&!st.instance&&Object.hasOwn(mrEndClaims,st.atom))return list.find(x=>x.落句===mrEndClaims[st.atom]);
 return mrFindInstance(st)||list.find(x=>x.实例键===mrStatExample[st.stat])||list.find(x=>x.落句===st.claim)||list[0];
}
function mrFromRow(r,atom){
 const c=mrClaims[r.落句],line=mrSent[c.sentence];
 const field=mrWords(r.逐件回查).includes(atom)?atom:r.层==='M7'?r.实例键==='end'?'E11.end':r.实例键:undefined;
 const stat=r.层==='M7'?'end':({capacity:'job',wood:'wood',labor:'labor',pop:'pop',end:'end',castleA:'age',castleB:'age'})[r.实例键];
 return {layer:r.层,instance:r.实例键,ch:String(Number(line.chapter)),claim:c.claim,sentence:c.sentence,atom:field,stat};
}
function mrFromClaim(c,atom){
 const line=mrSent[c.sentence];
 return {claim:c.claim,sentence:c.sentence,ch:String(Number(line.chapter)),atom,stat:mrStat(atom)};
}
function mrReportSelection(st){
 const c=mrClaims[st.claim],line=mrSent[st.sentence||c?.sentence];
 const n=Number(st.ch||line?.chapter||3);
 const lines=REPORT.sentences.filter(l=>Number(l.chapter)===n);
 const active=lines.includes(line)?line:lines[0];
 if(!active)return null;
 const parts=mrParts[active.id],part=parts.includes(c)?c:parts[0];
 return {n,lines,active,parts,part};
}
function mrHot(st){
 if(st.page==='M05'&&!st.mrTheme)return mrFromRow(mrTowerRow(st),st.atom);
 const c=st.page==='M06'?mrReportSelection(st)?.part:mrClaims[st.claim];
 if(!c)return {atom:st.atom};
 const ex=mrFindInstance(st,c);
 return ex?mrFromRow(ex,st.atom):mrFromClaim(c,st.atom);
}
function mrTopicPanel(st,id){
 if(id.startsWith('E11.')&&mem.m.end==='none')return '<article class="stack mr-topic"><h3>当前原件不可用</h3>'+mrEndControls()+'</article>';
 const f=mrFields[id],c=mrClaims[st.claim];
 const topic=f.主题层,ok=mrEvidenceOK(id);
 const paired=c&&mrWords(c.support).includes(id)?c:null;
 const specific=topic==='M7'||topic==='M3'&&mrStatExample[mrStat(id)];
 const next=specific?(ok?btn('看本项分析','mrAnalyze',{id}):''):btn('另看本层示例','mrNext',{id:topic});
 return `<article class="stack mr-topic"><h3>${topic} · ${mrLayers[topic]} · 相关问题</h3>
 ${ok?mrHeading(id,paired):note('所选原件已缺失，未替换为本层其他样例。')}
 ${paired?`<p>${mrLocation(paired)}${mrQuote(paired)}</p>`:''}
 ${note('按原字段查相关主题。这里没有真实执行记录，也不能据此推断该句调用过本层。')}
 ${bar(ok?btn('查原件 '+id,'mrAtom',{id}):'',paired?btn('回原引文 '+paired.claim,'mrReturnClaim',{id:paired.claim}):'',next)}
 ${topic==='M7'?mrEndControls():''}
 </article>`;
}
// 时限与观察审计分开打开，未请求的另一题不建正文。
function mrReadWindow(mode){
 if(mem.proof||s.page!=='M05'||s.pov!=='post')return;
 const row=mrTowerRow(s);
 if(!row||!mrValid(mrClaims[row.落句]))return;
 if(mode==='time'&&row.实例键==='slack'){
  const due=1560000,travel=42000,free=1512000,received=1512000;
  const limit=due-travel,slack=limit-Math.max(free,received);
  show('余量 · 四骑还能等多久？','<section class="stack mr-window">'+
   note('W/F1/time/1 · G1 · FG-01/A/1/S · A 本人 · 25:12 同刻收报后')+
   info([['E06.a','东门内侧 G/inside · 整队截止 '+due+' 毫秒，压线有效'],
    ['E06.b','南外路 S 含启动 '+travel+' 毫秒，通行保证至截止'],
    ['E06.c','西坡四骑 '+free+' 毫秒可调，替班待核'],
    ['E06.d/receipt','首报 '+received+' 毫秒已有效送达，先于同刻决策']])+
   '<strong>最晚 25:18 出发 · '+limit+' 毫秒</strong><p>初余 '+slack+' 毫秒。只比较时间，是否撤岗要另核。</p></section>');
 }else if(mode==='audit'&&['receipt','cue'].includes(row.实例键)&&mrEvidenceOK('E06.seen')&&mrEvidenceOK('E06.d')){
  const observed=1510000,received=1512000;
  show('侦察到收报隔了多久？','<section class="stack mr-audit">'+
   note('W/F1/receipt-audit/1 · G1 · FG-01 · A 席 · 独立审计')+
   info([['E06.seen','E06.d/observation · 侦察单位在 25:10 看到动向'],
    ['E06.d','E06.d/receipt · 决策端在 25:12 收到动向']])+
   '<strong>'+received+' − '+observed+' ＝ '+(received-observed)+' 毫秒</strong><p>两端均获准。同一信号、同一游戏时钟，先观察后送达。决策从有效收报算起。</p></section>');
 }
}
function mrLayerDetail(st,r){
 const id=r.实例键,layer=r.层,c=mrClaims[r.落句],covered=mrValid(c);
 const [title,value,original]=mrRows[id],opts=mrFromRow(r,st.atom);
 const explain=id==='challenge'&&mrChanged('F312')?'东门耐久从 1600 降至 620。'+mrPartText(c)+'缺少可比对照，无法认定唯一胜因。':original;
 const ex=mrExamples.filter(x=>x.层===layer&&(layer!=='M7'||mrValid(mrClaims[x.落句])));
 const ids=mrWords(r.逐件回查),selected=ids.includes(opts.atom)&&mrEvidenceOK(opts.atom)?opts.atom:null;
 const same=mrExamples.filter(x=>x.落句===r.落句&&x.层!==layer);
 const sub=ex.length>1?bar(...ex.map(x=>mrAction('mrInstance',x.实例键,mrRows[x.实例键][0],id===x.实例键))):'';
 const alternate={L4:'L5',L5:'L7',L7:'L4'}[layer];
 const more=layer==='M7'?mrEndControls():layer==='L4'?mrTrack():layer==='L5'?jump('另看施压练习','M05',{econ:'EC',ecTask:'W1'}):'';
 return `<article class="stack mr-example">
 <div class="eyebrow mr-example-id">${layer} · ${mrLayers[layer]} · ${layer==='M7'&&!covered?'结果待核':r.主体} · ${r.显示单元} · ${r.落句}</div>
 ${sub}
 <h2 id="mr-question" tabindex="-1">${layer==='M7'&&mem.m.end==='none'?'当前结果待核':title}</h2>
 <strong class="m-band mr-conclusion">${covered?value:layer==='M7'?id==='E11.sequence'&&mem.m.end==='gap'?'缺独立结束 · 同刻顺序待核':id==='end'?'胜负待核 · 时长待核':'本项依据待核':'缺少控制轨，重合时长待核'}</strong>
 ${covered?'<p>'+explain+'</p>':note('只保留独立可查的原件。补回同版记录后再验。')}
 ${covered&&id==='slack'?bar(btn('核对余量','mrWindow',{id:'time'})):''}
 ${covered&&['receipt','cue'].includes(id)?bar(btn('另查观察与收报','mrWindow',{id:'audit'})):''}
 ${covered&&id==='arrival'?'<p class="mr-witness m-note">'+esc(mrWitness['E08.arrive'])+'</p>':''}
 ${selected?note('所选原字段 · '+selected+' · '+mrName(selected)):''}
 ${bar(btn('读第 '+mrSent[c.sentence].chapter+' 章原句','mrReport',{id},'primary'),mrBackStat(opts.stat,opts.atom),same.map(x=>btn('同一条依据 · '+x.层,'mrSame',{id:x.实例键})).join(''))}
 <section class="mr-evidence stack"><h3>逐项查原件</h3>${mrLinks(ids,selected)}
 ${covered?note('何时改判　'+mrSent[c.sentence].challenge):''}</section>
 ${alternate?bar(btn('另查 '+alternate+' · '+mrLayers[alternate],'mrNext',{id:alternate}),more):more}
 ${layer==='M5'||layer==='L2'?btn('对照第 03 章的先后差','mrCross',{id:'F303.1'},'quiet'):''}
 ${layer==='M7'?bar(...Object.keys(mrEndClaims).filter(k=>mrEvidenceOK(k)&&!ids.includes(k)).map(key=>btn(mrName(key),'mrOther',{id:key}))):''}
 ${chapter('bounds','核对分析范围',note(ex.length?'当前是 '+ex.length+' 项教学选例。按对象与问题分列，同源跨层不增票。整局唯一对象、覆盖比例和真实执行均未提供。':'当前层原件缺失，待同版重验。')+
 info([['修订','FG-01 · G1 · F1'+(layer[0]==='L'?' / T1':'')+' · 定义 V1'],['原句',mrLocation(c)],['取数',ids.filter(mrEvidenceOK).join('、')||'待补记录'],['运行','未实调，无执行或封存回执']]))}
 </article>`;
}
function tower(st){
 const r=mrTowerRow(st);
 if(!r)return note('找不到这一层。请从分层目录重选。');
 const field=st.mrTheme&&mrFields[st.atom];
 const layer=field?field.主题层:r.层,side=layer[0];
 const dir=Object.keys(mrLayers).filter(k=>k[0]===side);
 return top('分层分析','双汊渡口 · 赛后教学 · FG-01 · G1 · F1 / T1',jump('另查经济转兵','M05',{econ:'EC',ecGame:'EC-01'}))+
 mrNotice()+`<div class="mr-tower">
 <nav class="mr-nav" aria-label="双塔分层">${bar(mrAction('mrTower','M','比赛事实',side==='M'),mrAction('mrTower','L','战术判断',side==='L'))}
 <div class="m-directory" role="group" data-roving aria-label="层目录">${all(dir,k=>mrAction('mrLayer',k,'<b>'+k+'</b>'+mrLayers[k],k===layer))}</div></nav>
 ${field?mrTopicPanel(st,st.atom):mrLayerDetail(st,r)}</div>`;
}
function mrPair(){
 const bad=mem.m.reportPair==='bad';
 return `<div class="mr-pair">${bad?'<p class="warn">F2 与 T1 拒绝成套。T1 仅引用 F1。此处没有 F2 正文，只读 R1 目前可核的内容。</p>':'<strong>R1 · F1 与 T1 配套</strong>'}
 ${bar(btn(bad?'重选 F1 与 T1':'试配事实 F2','mrPair',{id:bad?'ok':'bad'}),btn('比赛报告 · F1','mrBook',{id:'M'}),btn('战术报告 · T1','mrBook',{id:'L'}))}</div>`;
}
function mrBook(side){
 const m=side==='M',bad=mem.m.reportPair==='bad';
 const title=m?'比赛报告 · F1':'战术报告 · T1';
 const items=m?['F101.1','F218.1','F409.2','F411.1','F502.2','F503.7','F103.5']:['F218.3','F308.1','F304.3','F312.2','F404.4','F416.2'];
 show(title,`<div class="stack mr-book"><strong>${title} · FG-01 / G1 · V1 / R1</strong>
 <p>${m?'按原始记录读时序、产能和结果。':'T1 只依据 F1。按问题读取舍、限制和替代解释。'}</p>
 ${bad?note('F2 与 T1 拒绝成套。这里单独查获准的历史版本，仍按当前可核记录阅读。'):''}
 ${mrNotice()}${note('赛后全图，原局过程窗与逐项时界。合成教学节选，没有两份真实出版件。')}
 <div class="mr-options">${all(items,key=>{
  const c=mrClaims[key];
  return mrAction('mrCross',key,'<small>'+mrLocation(c)+'</small>'+mrQuote(c));
 })}</div></div>`);
}
function mrTimeReading(part){
 const events={'F218.1':'续投令 24:18 · 末车被毁 24:24 · 相差 6 秒','F218.3':'续投令 24:18 · 末车被毁 24:24 · 相差 6 秒',
  'F207.2':'A 升至城堡时代 18:40','F208.1':'B 升至城堡时代 18:00',
  'F401.1':'西坡四骑 · 东门内侧 G/inside · 26:00 含等',
  'F411.1':'26:22 · 首代四骑到齐东门内侧 G/inside',
  'F412.2':'比破口晚 12 秒 · 1582000 − 1570000 ＝ 12000 毫秒',
  'F413.1':'比交接晚 22 秒 · 1582000 − 1560000 ＝ 22000 毫秒',
  'F414.1':'从实启到整队抵达 · 1582000 − 1540000 ＝ 42000 毫秒',
  'F414.4':'实隔与外路估时相同，都不能判断四骑是否途经渡口 F。'};
 return events[part.claim]&&mrValid(part)?'<strong class="mr-time-reading">'+events[part.claim]+'</strong>':'';
}
function mrReading(st,sel){
 const {active,parts,part}=sel,ids=mrWords(part.support),ex=mrExamples.filter(x=>x.落句===part.claim);
 const mapped=mrFindInstance(st,part);
 const stat=mrStat(st.atom)||st.stat;
 const selected=ids.includes(st.atom)&&mrEvidenceOK(st.atom)?st.atom:null;
 const allowed=mrValid(part);
 return `<aside class="mr-reading stack" id="mr-aside" style="--mr-row:${sel.lines.indexOf(active)+4}">
 <div class="eyebrow mr-claim-title" id="mr-claim-title" tabindex="-1">${mrLocation(part)}</div>
 <h3>${allowed?mrWho[part.subject]:'待核'} · ${mrPhase[part.phase]} · ${active.kind}</h3>
 ${mrTimeReading(part)}
 <div class="mr-options" role="group" aria-label="逐段查证">${all(parts,c=>mrAction('mrClaim',c.claim,esc(mrPartText(c)),part===c))}</div>
 <p class="mr-reason">${allowed?'核对条件　'+esc(active.challenge):'缺所需记录，本段暂停。独立材料仍可单查。'}</p>
 ${selected?note('当前字段 · '+selected):''}
 ${mrLinks(ids,selected)}
 ${bar(mapped?btn('回 '+mapped.层+' 原项','mrReturnLayer',{id:mapped.实例键},'primary'):'',mrBackStat(stat,ids.includes(st.atom)?st.atom:undefined))}
 ${ex.length?bar(...ex.map(r=>btn(r.层+' · '+mrRows[r.实例键][0],'mrSame',{id:r.实例键}))):note('这段没有另配分层示例。可按原件查相关主题。')}
 <div class="mr-options">${all(ids,id=>mrEvidenceOK(id)?mrAction('mrTopic',id,'查 '+mrFields[id].主题层+' · '+mrLayers[mrFields[id].主题层]+'<small>'+id+'</small>'):'')}</div>
 ${note('原句展示在 '+active.display_unit+'，本段分析归 '+part.unit+'。以上为教学关联，无真实执行回执。')}
 ${part.claim==='F404.2'?jump('核验本句所用条件','W04',{build:'G1',fromSentence:'F404.2'}):''}
 ${active.id==='F404'||active.id==='F607'?jump('另开条件试算','B02',{build:'G1',origin:1512}):''}
 ${active.id==='F303'?btn('在本句旁搜索','find'):''}
 ${ids.some(id=>id.startsWith('E11.'))?mrEndControls():ids.includes('E07.block')?mrTrack():''}
 </aside>`;
}
function report(st){
 const sel=mrReportSelection(st);
 if(!sel)return top('原句位置不可用','双汊渡口 · R1')+jump('重开报告','M06');
 const {n,lines,active}=sel;
 const lost=n===3&&st.returnLostAnchor;
 if(lost)return '<div class="mr-fallback"><h1 id="mr-chapter" tabindex="-1">03　'+mrTitles[3]+'</h1><p role="status">原句位置已失效，请在本章重新选择</p></div>'+
 '<article class="mr-body light">'+all(lines,line=>mrAction('mrSentence',line.id,'<small>'+mrLabel(line)+'</small><span>'+esc(mrFull(line))+'</span>',false,'mr-sentence'))+'</article>';
 return top(mrPartial()?'双汊渡口 · 部分复盘':'双汊渡口 · 双方复盘','合成教学 · FG-01 · G1 · 赛后全图 · 定义 V1')+
 mrNotice()+mrPair()+`<div class="mr-grid">
 <nav class="mr-nav m-directory" role="group" aria-label="章节" data-roving>
 ${all(mrTitles.slice(1),(title,i)=>mrAction('mrChapter',String(i+1),'<b>'+pad(i+1)+'</b>'+title,n===i+1))}</nav>
 <div class="mr-paper">
 <article class="mr-body light">
 <h2 id="mr-chapter" tabindex="-1">${pad(n)}　${mrTitles[n]}</h2>
 <p class="m-note">A 为玩家一，B 为玩家二。点一句话，核对各段依据。</p>
 ${all(lines,line=>mrAction('mrSentence',line.id,`<small>${mrLabel(line)}</small><span>${esc(mrFull(line))}</span>`,line===active,'mr-sentence'))}
 </article>
 ${mrReading(st,sel)}
 </div></div>`;
}
function mrGo(page,opts,focus=''){
 go(page,{...opts,origin:null});
 if(s.page!==page)return;
 const target=focus?document.getElementById(focus):document.querySelector(page==='M06'?'.mr-sentence[aria-pressed=true]':page==='M05'?'#mr-question,.mr-topic h3':'.mr-value');
 if(target){target.scrollIntoView({block:page==='M06'&&innerWidth<1200?'start':'nearest',inline:'nearest'});reveal(target)}
}
function mrDispatch(a,d){
 const id=d.id;
 const hot=mrHot(s),src=mrClaims[hot.claim];
 const row=mrExamples.find(x=>x.实例键===id);
 switch(a){
 case 'mrTower':{
  if((s.layer||'L3')[0]===id)return;
  patch({...mrClear(),layer:id+'3'},id==='M'?'比赛事实':'战术判断','mr-question');break;
 }
 case 'mrNext':case 'mrLayer':patch({...mrClear(),layer:id},'','mr-question');break;
 case 'mrInstance':if(row)patch({...mrClear(),...mrFromRow(row)},'','mr-question');break;
 case 'mrSame':case 'mrReturnLayer':if(row)mrGo('M05',mrFromRow(row,s.atom));break;
 case 'mrReport':if(row)mrGo('M06',mrFromRow(row,s.atom));break;
 case 'mrChapter':patch({...mrClear(),ch:id,returnLostAnchor:false},'','mr-chapter');break;
 case 'mrSentence':{
  const reset=mrSent[id]&&mrParts[id][0];
  if(reset){
   patch({...mrClear(),...mrFromClaim(reset),returnLostAnchor:false},'','mr-claim-title');
   const panel=document.getElementById('mr-aside');
   if(panel)panel.scrollTop=0;
  }
  break;
 }
 case 'mrClaim':{
  const part=mrClaims[id];
  if(part){
   const same=part.claim===hot.claim;
   patch(same?{}:{...mrClear(),...mrFromClaim(part)},'','mr-claim-title');
   const panel=document.getElementById('mr-aside');
   if(panel)panel.scrollTop=0;
  }
  break;
 }
 case 'mrAtom':case 'mrOther':case 'mrTopic':{
  if(!mrEvidenceOK(id))return;
  const opts=a!=='mrOther'&&src&&mrWords(src.support).includes(id)?hot:{};
  if(a==='mrTopic')mrGo('M05',{...opts,layer:mrFields[id].主题层,mrTheme:true,atom:id});
  else mrGo('M04',{...opts,clip:id.split('.')[0],atom:id,stat:mrStat(id)||opts.stat});
  break;
 }
 case 'mrField':if(mrFields[id])patch({...mrClear(),atom:id,stat:mrStat(id)},'','mr-field');break;
 case 'mrReturnClaim':if(src)mrGo('M06',{...hot,atom:s.atom});break;
 case 'mrReverse':case 'mrCross':if(mrClaims[id])mrGo('M06',mrFromClaim(mrClaims[id],a==='mrReverse'?s.atom:undefined));break;
 case 'mrAnalyze':case 'mrRead':{
  if(!mrEvidenceOK(id))return;
  const x=mrExamples.find(item=>item.实例键===mrStatExample[mrStat(id)]);
  const target=Object.hasOwn(mrEndClaims,id)?mrEndPick(id):x&&mrWords(x.逐件回查).includes(id)?mrFromRow(x,id):null;
  if(!target){say('本项没有对应记录，请在原件中另选。');return}
  mrGo(a==='mrAnalyze'?'M05':'M06',target);
  break;
 }
 case 'mrPair':mem.m.reportPair=id;patch({},id==='bad'?'已拒绝异版配套':'已按原局同版重配');break;
 case 'mrWindow':mrReadWindow(id);break;
 case 'mrBook':mrBook(id);break;
 }
}

