/* 帝国学院 · 009 · 13C1 */
(()=>{
'use strict';
const names={K01:'探索图谱',K02:'判断与案例',K03:'开局谱',K04:'个人练习',K05:'教练课堂'};

const K=[
 ['事实与术语','整队可动要看谁？','同一构建、同一代的四骑，逐个核规则例外和释放记录。','仅领队可动，不能判整队可动。'],
 ['操作程序','发令就算完成吗？','分别查发令、受理、生效和反馈。双线 A 任务的达标条件是严格早于 160 秒。','159 秒下令，162 秒确认仍迟。撤确认只保留命令。'],
 ['战术方法','入队前两项能交换吗？','核余额和核槽可换序。单槽无占用与同池已到账都要在付款前成立。','少 1 食先查整窗能否补齐。点击过入队不能证明已经受理。'],
 ['条件判断','收到消息后还来得及吗？','核本人收到、整队释放、外路可用及目标。最迟启动减首可动，另核占用。','只推迟收报到 25:22，原肯定不再成立，计算定义仍有效。'],
 ['规律与原则','及时启动一定能到吗？','在同版同目标的可比机会中，逐窗核及时外路与实际到场。不同来源副本按根去重。','一窗压线启动却迟到，就能推翻必达。加全程无中断条件须重新取证。'],
 ['认知模型','诱敌还是临机反打？','事前固定 40 秒截止。39 秒收到外金警报仍兼容两说，下一步查此前独立部署及指令。','若 40.001 秒才收到，就撤下这项事前依据。后续击杀不能证明当时意图。'],
 ['战略意识','换线能兼顾两处吗？','按双方目标、阶段、资源及退路核换线。联合检查同窗占用。','同四骑在两岗同窗且无人接替，撤并行，改查错峰。'],
 ['风格与哲学','守势是主动选择吗？','按本人、时期及对手分组，先证有实质可选方案，再用独立留出局验证。','全是被迫防守就没有偏好分母，只能另列本人陈述。']
].map(([label,q,trace,test],i)=>['K'+i,'知识层',label,q,trace,'',test]);
const livePath=()=>!mem.k.refiled;
const menuPath=()=>livePath()&&!mem.k.hidden07;
const parked=x=>x.kVia==='P07.3'&&(!menuPath()||x.kRev!==undefined&&x.kRev!==(mem.k.navRev||0));
const separate02=x=>Array.isArray(x.batch?.ids)&&!x.batch.ids.includes(2);
// 页面只传入口定位。研究批由导航层在每次切换和历史恢复时按当前资格投影。
const ferryStart={build:'G1',ferry:true};
const casePoint=(at,atom,spot)=>({at,atom,spot,build:'G1',focusId:'m-event',origin:null});
const hasCenter=x=>!!(x.kDemo||x.kAlt||x.kVia||x.kNode!==undefined||x.ferry);
const kSynopsis=x=>x.kSignal?'独立教学 · 应对时机':x.kLesson?'双线任务 · 判断与反馈':x.kPay?'入队与首件 · 即时付款':x.kTech?'科技条件 · 转运':x.econ?'转兵与回收':x.page==='K03'?'开局谱 · 教学模板':x.page==='K02'?`渡口 · ${x.build==='G2'?'G2 条件':'G1'} · ${x.pov==='post'?'赛后':x.pov==='u'&&x.limit!=null?'A 已知至 '+clock(x.limit):'缺送达依据'}`:parked(x)||!hasCenter(x)?'知识图谱 · 探索':`知识图谱 · G1 · ${x.kVia?esc(x.kVia)+' → ':''}${x.kAlt?'K4 反例':'K3 条件判断'}`;

// 第 11 段补录的声明，序号在每个问题内独立。原声明来自同版 questions 表。
const extraInputs=[["X06.b","4","P06.1","条","有本人轨迹时核辨识证据，单有坐标拒绝辨识判断"],
["X06.b","5","P06.5","条","有本人轨迹时核复访间隔与遗漏，断轨只报可证区间"],
["X01.a","3","P01.0","条","遇简称或同名先查目标实体与语言，不明时保留歧义集合"],
["X01.c","4","P02.2","条","引用费用或效率差异时核覆盖，冲突仅显示来源分歧"],
["X02.c","4","P09.1","条","计算净资源时核同窗收支、退还及交存，账不平保留区间或未知"],
["X04.c","4","P04.4","条","依赖持续通行或生产时核退路、干预与可守时长，缺则仅给可达"],
["X08.b","3","P09.1","条","有转产支出时核分资源到账和预留，禁把携带量当可付"],
["X15.a","3","P02.4","条","有禁选或文明池限制时锁选择次序和合法集，被禁移出可选分母"],
["X16.a","4","P02.1","条","开局表要求立即支付时核初始库存与可排条件，不能支付不计操作失败"],
["X17.b","4","P05.0","条","定位单个指令失败时核反馈，无反馈不推断操作错误"],
["X17.a","3","P12.0","条","涉及队友报告时按送达对象核可知，单有发出记录不作已知"],
["X21.b","4","P03.1","条","有局部机制差异时锁对照与舍入次序，混同因素时禁止单项归因"],
["X23.a","4","P02.4","条","目标依赖特殊胜利条件时按房间规则查生效，未定保留分支"],
["X24.b","4","P17.0","选","有本人选择记录可作解释例，单一被迫选择禁止作偏好证据"],
["X17.a","4","P02.3","条","声称有可行替代时核共同占用，缺则只列候选"],
["X17.a","5","P06.0","条","事前归责须核首次可知，缺则仅作赛后复盘"],
["X18.a","4","P06.1","条","诊断辨识时核刺激、视口和未揭晓辨认"],
["X18.a","5","P15.0","条","诊断自我觉察时取本人时点报告，无则只列行为"],
["X02.a","4","P06.4","条","新时点收到复工信号时核受影响工人与有效窗，缺反馈保留未知"],
["X03.b","3","P06.4","条","新时点收到足以更新的信号时核剩余假说，未送达不改原盲答"],
["X18.d","4","X18.a","条","排练习须取当前可用诊断与同难基线，缺材料先排诊断"],
["X18.d","5","X18.b","条","指定练习须取目标、负荷对应的练习档位及替代，不能凭复测成绩出题"]];

function declared(r){
 if(r[0]==='P08.0')return '<p>本位置可独立核操作反馈，目前没有综合问题直接取用。</p>';
 if(r[0][0]!=='X')return '';
 const extra=extraInputs.filter(([node])=>node===r[0]);
 return `<h3>声明输入 · 尚未实取</h3><p>${esc(r[7])}</p>
 ${extra.map(([node,index,address,role,when])=>`<p>${node}.${index} · ${role==='选'?'可选':'条件加查'} ${address}。${when}。</p>`).join('')}`;
}
// K1 可查一般步骤，但不能用目录反查同源待揭题的答案。
function rows(axis){
 if(axis!=='K')return KPX[axis==='P'?'professions':'questions'];
 const limited=Trials.anonymous?.()||Trials.waitingLesson?.();
 if(!limited&&!mem.k.noA)return K;
 const r=[...K[1]];
 if(limited){
  r[3]='发出调拨指令后，物资到账了吗？';
  r[4]='先查调拨是否受理，再查出库和收货入账。各步按同一笔编号匹配。';
  r[6]='只有出库单，收货账上没有可核记录，到账情况待核。';
 }else r[6]='159 秒下令。续产确认缺证，完成时刻暂不可判。';
 return K.map(row=>row[0]==='K1'?r:row);
}
const groups=(action,map,value)=>`<div class="bar k-switch" data-roving>${Object.entries(map).map(([id,t])=>`<button type="button" data-a="${action}" data-id="${esc(id)}" aria-pressed="${id===String(value)}">${esc(t)}</button>`).join('')}</div>`;
const pick=(label,key,opts,value)=>`<label class="k-field">${label}<select data-a="kSet" data-id="${key}" id="k-${key}">${Object.entries(opts).map(([id,t])=>`<option value="${esc(id)}" ${String(value)===id?'selected':''}>${esc(t)}</option>`).join('')}</select></label>`;
const title=(tag,text,sub='')=>`<div class="k-title"><div class="eyebrow">${tag}</div><h1>${text}</h1>${sub?`<p class="muted">${sub}</p>`:''}</div>`;
const kv=(t,v)=>`<div class="k-kv"><span class="muted">${t}</span><strong>${v}</strong></div>`;
const clock=v=>Math.floor(v/60)+':'+String(v%60).padStart(2,'0');
const article=(t,body)=>`<section class="k-paper"><h2>${t}</h2>${body}</section>`;
const tabs=x=>x.pov!=='post'?'':`<nav class="subnav" aria-label="知识图谱">${Object.entries(names).map(([id,t])=>`<button type="button" data-a="kNav" data-id="${id}" ${id===x.page?'aria-current="page"':''}>${t}</button>`).join('')}</nav>`;
const lockPage=p=>p==='K04'||p==='K05';
const current=p=>mem.k[p]||{round:1,answers:{},revealed:false};

const inputs=[
 ['时序 · P03.2','目标 · E06.a','24:48 已立，目标为东门内侧 G/inside，26:00 含等交接。缺目标停最迟计算。'],
 ['时序 · P03.2','收报 · E06.d/receipt','A 席 25:12 收到，先于同刻判断。缺先序停首可动与余量。'],
 ['通路 · P04.1','外路 · E06.b','25:12 已知且可走。G1 同速每秒 2 单位，84 单位用时 42 秒，准备已含。只保证通行至 26:00。'],
 ['互斥 · P02.3','释放 · E06.c','25:12 判断前四骑全部释放。西坡交班、留守及其他占用另核。']
];
function proof(){
 return `<p>合成 · FG-01/A · A 席 · G1 南外路</p>
 <h3>一项条件判断 · K3 · R@1</h3>
 <p>综合问题 X03.a 只查初始时限。实际从三个专业位置读到四项依据，支持同一窗。目录放置不增证。</p>
 ${inputs.map(([key,name,value],id)=>`<button class="k-trace" data-a="kRead" data-id="${id}">${key} → ${name}</button>`).join('')}
 ${kv('首可动 · 五项取最晚','25:12')}${kv('最迟启动 · 含等','26:00 − 42 秒 = 25:18')}${kv('初始余量','25:18 − 25:12 = +6 秒')}
 <p>只判这一次的时间条件。改为 25:22 才收到就已迟 4 秒。消息是否看懂、替岗是否落实还要另查。</p>`;
}
const countView=x=>{
 const v=Trials.studyCount?.(x);
 if(!v)return '<p>本次可比机会待核，请查跨局研究。</p>';
 return `<p>G1 · 本次授权的可比范围</p>${kv('及时走外路 / 可判机会',esc(v.use))}${kv('出现 / 可判局',esc(v.game))}${kv('按期 / 可判终点',esc(v.due))}
 <p>同局两窗分别核机会，按局去重。缺到达、缺选择分别列出，不补成失败。先查实际成员再判分母。</p>`;
};
const kData=alt=>alt?[
 ['K4 · 原则','及时启动必达？','已被反驳','在相同构建、目标和合格窗中，有一窗及时走外路却迟到。不能教成每次都行。'],
 ['FG-02/A · 正例','提前 5 秒到','25:13 启动','目标 26:00，实到 25:55。支持这一例，不证明必然。'],
 ['FG-02/B · 反例','晚 3 秒到','29:18 压线启动','新信号打开第二窗。最迟 29:18，实际 29:18 启动。目标 30:00，实到 30:03。即使还有未决窗也足以反驳必达。'],
 ['研究 · 逐窗判','机会与分母','分开采用与按期','同局一早一晚，采用看实际路径和启动，按期另查到达。不能由结果倒推选择。'],
 ['K3 · 条件判断','外路启动窗口','另核本局时间','反例只推翻普遍保证。FG-01 是否有启动机会由本身的四项依据判断。']
]:[
 ['K3 · 条件判断','外路启动窗口','R@1 · 余 6 秒','A 席在 25:12 收报，四骑均已释放。目标为 26:00 在东门内侧交接，按南外路最迟 25:18 启动。西坡接防仍缺凭据。'],
 ['FG-01/A · A 席','收报与释放','均为 25:12','取本人收报、全队释放、目标已立、路线已知和可用的最晚时刻。不能据收报推断已辨认。'],
 ['G1 · 同行','外路通行','84 单位 · 42 秒','四骑同行，每秒 2 单位，准备已含。通行只保证至交接时刻。换构建需重查。'],
 ['X03.a · 时限','来得及吗？','三处供给 · 四项依据','时序、通路、互斥对应四项实读。要不要多探一次另问 X03.d，不能只看余量。'],
 ['P03.2 · 数量与机制','过程与关键路径','分类不增加证据','在同一组教学关系里查讲授与限制。两条都从 R@1 指向这里，和正式编目分别维护。']
];
const kEdges=alt=>alt?[
 ['pos',1,'支持','实际 25:13 及时出发且按期，仅本窗成立。'],
 ['neg',2,'反驳','实启 1758000 毫秒等于最晚，首达 1803000 毫秒晚于目标 1800000。'],
 ['study',3,'查验','从独立机会回看路径和终点，两项用各自的分母。'],
 ['scope',4,'区别','普遍保证与个案余量分开取证。']
]:[
 ['fact',1,'支持','收报与释放分别有据，且先于判断。'],
 ['route',2,'限定','在通行保证范围内，交接时刻减行程。换版不可套用。'],
 ['input',3,'供给','从时序 P03.2、通路 P04.1、互斥 P02.3 查证。专业分类本身不供值。'],
 ...(!mem.k.noTeach?[['teach',4,'讲授','先教合并前提求最早，再从截止倒推最晚。仅教学示意，不写回正式目录。']]:[]),
 ['limit',4,'限制','只讲时间瓶颈。未核接防和替补，不得据此说应该出发。']
];
const kEdgeLabel=(item,data)=>`${data[item[1]<3?item[1]:0][1]} → ${item[2]} → ${data[item[1]<3?0:item[1]][1]}`;
function edgeProof(x,key){
 const data=kData(x.kAlt),edge=kEdges(x.kAlt).find(row=>row[0]===key);
 if(!edge)return patch({kChosen:null},'这条关系已停用，请重新查证','k-node-0');
 const teaching=['teach','limit'].includes(key);
 const ref=teaching?'R@1 → P03.2@1':kEdgeLabel(edge,data);
 show(edge[2]+' · 关系依据',`<h3>${ref}</h3>${kv('角色 · 方向',edge[2]+' · '+(edge[1]<3?'入':'出'))}
 ${teaching?kv('谓词 · 关系版','分类 · Relation/'+key+'@1'):''}
 ${kv('范围',teaching?'G1 教学域 · 本次有效':'G1 · 合成示例')}
 <p>${edge[3]}</p>${teaching?`<p>两端与关系分别核准，只作导航，计证据 0 份。</p>${key==='teach'?btn('撤下讲授关系','kDropTeach'):''}`:x.kAlt?countView(x):proof()}`);
}

const diagram=()=>`<section class="k-headmap dark" aria-label="初始余量怎样计算">
 <div class="split"><h2>从可动到出发</h2><span>点选任一步查条件</span></div>
 <div class="k-reasoning">
 <button type="button" data-a="kBasis" data-id="ready">${icon('eye',20)}<strong>首可动</strong><span>核收报、释放与通路</span></button>
 <button type="button" data-a="kBasis" data-id="limit">${icon('map',20)}<strong>最迟启动</strong><span>交接期限减同行耗时</span></button>
 <svg class="k-converge" viewBox="0 0 80 120" preserveAspectRatio="none" aria-hidden="true"><path d="M0 28 Q28 28 35 44 T55 60 H78 M0 92 Q28 92 35 76 T55 60 M66 52 L78 60 66 68"/></svg>
 <button type="button" class="k-yield" data-a="kBasis" data-id="remain">${icon('clock',20)}<strong>初始余量</strong><span>最迟启动减首可动</span></button>
 </div>
 <div class="bar">${jump('在示例中查','K01',{kDemo:true,build:'G1'},'primary')}${jump('看外路反例','K01',{kAlt:true,kNode:2,build:'G1'})}<small>公开合成题 · 双汊渡口</small></div></section>`;
function kBasis(which){
 const [heading,method,limit]={
  ready:['首可动','核对目标已立、本人收到、整队已释放、道路已知且可用。取这五个时刻中最晚的一个。','同刻还要知道谁先谁后。看到信号不代表已送到本人。'],
  limit:['最迟启动','先看目标是允许等时，还是必须严格早于截止。允许等时，就从交接期限扣除行程和额外准备。','速度、距离与通行保证都要核同一版本。严格早于截止时还要提前一个最小刻度。'],
  remain:['初始余量','最迟启动减首可动。正数表示还有时间，零表示只剩压线机会，负数表示按该路已迟。','时限之外还要看替班、损失和退路。要判断实际是否到场，必须另查终态。']
 }[which];
 show(heading,`<p>${method}</p><p>${limit}</p>${jump('用渡口示例演算','K01',{kDemo:true,build:'G1'},'primary')}`);
}

const pathText=()=>`一条主张 · ${livePath()?'两处放置':'一处放置'} · 证据按原窗核`;
const estate=()=>`<section class="k-paper k-control"><h2>核对目录版本</h2>
 <p>正式位置第 ${livePath()?1:2} 版 · ${livePath()?'主类 P07.3，另见 P03.2':'P03.2 已升为主类'}。${livePath()&&mem.k.hidden07?'菜单已隐藏主类，正式编目仍有两处。':''}</p>
 <div class="bar">${livePath()?btn(mem.k.hidden07?'显示主类菜单':'隐藏主类菜单','kMenu')+btn('撤原主类并升 P03.2','kRefile'):btn('重新取教学目录','kRefetch')}</div>
 <p class="muted">本段演示有权编目员视角。改变菜单只改导航；撤正式位置须同时立新主类，原目录路径随之停用。</p></section>`;

// 公开合成例中，收藏与原题分别核验。目录位置、现有菜单和观察点都不提供实绩。
function knowledgeResume(x){
 if(x.kSaved!=='knowledge')return true;
 const row=svOne(svRecords(),r=>r.id==='knowledge');
 return row&&x.kVia==='K3'&&x.kRule==='R@1'&&x.build==='G1'&&x.pov==='post'&&
  row.page===x.page&&row.person===svProfile().who&&row.space===svProfile().space&&row.generation===generation&&
  row.action==='svContinue'&&row.section==='saved'&&row.task==='S02'&&row.seat==='post'&&row.purpose==='resume'&&row.build===x.build&&
  svSame(row.source,['ER06','knowledge-k3',1])&&svSame(row.target,['47','K3',1,0]);
}
const kField=(id,subject,value)=>{
 const list=REPORT.fields.filter(r=>r['原子']===id);
 return list.length===1&&list[0]['证据主体与对象']===subject&&list[0]['原字段及游戏时界']===value;
};
const timeProof=()=>!mem.proof?.cut&&kField('E06.a','A a9～a12','1488立东门内侧G/inside交接 截止1560含等')&&
 kField('E06.d','A决策端','有效收报1512')&&kField('E06.c','A a9～a12','W警戒1480起 可调1512')&&
 kField('E06.b','A','1512已知且可启 S保证至1560 F仅条件');
const startedProof=()=>kField('E08.start','A四骑','1540 started 另证选S');
const arrivalProof=()=>kField('E08.arrive','A四骑','1582 arrived 东门内侧G/inside E08/arrival');
const breachProof=()=>mem.m.breach!==false&&kField('E09.breach','G','1570破口易手');
const caseQuestions={
 times:'核四个时刻',place:'四骑到了哪里？',handover:'比交接晚多久？',breach:'比破口晚多久？',
 elapsed:'两端相隔多久？',road:'启动时选哪条路？',move:'途中有中断吗？',audit:'另查首报时龄'
};
const canReview=x=>x.page==='K02'&&x.pov==='post'&&x.build!=='G2'&&!x.kLesson&&!x.kSignal&&!x.kTech&&!x.kPay&&!mem.proof?.cut;
function caseAnswer(id){
 // 单次点击只取所问凭据。时限四证不包含观察，审计也不进入讲解回执。
 const proof=(key,answer,limit)=>`<p class="muted">合成赛后 · G1 · FG-01/A/1 · A 席</p><h3>${answer}</h3><p>${limit}</p>${kv('本次实读',key)}`;
 const missing='<p>本项凭据不完整，暂不提供结论。</p>';
 switch(id){
  case 'times':
   return startedProof()&&arrivalProof()&&kField('E08.order','A四骑','1540 issued')&&kField('E08.accept','A四骑','1540 accepted')&&
    kField('E08.sequence','A四骑','1540同刻先令再受理后启动')?
    proof('E08.order、accept、sequence、start、arrive · actual','25:40 下令、受理、实启，26:22 到齐。','前三项均在 1540000 毫秒，先下令，再受理，后启动。到齐为 1582000 毫秒。地点和经过另取。'):missing;
  case 'place':
   return arrivalProof()?proof('F411.1 → E08.arrive → C3.arrival → proof-arrival · E08/arrival','四骑于 26:22 抵达东门内侧。','同代 a9～a12，1582000 毫秒，G/inside。双汊渡口是地图名，手选渡口 F 只改变观察点。缺过点记录，无法判定是否途经 F。'):missing;
  case 'handover':
   return arrivalProof()&&kField('E06.a','A a9～a12','1488立东门内侧G/inside交接 截止1560含等')?
    proof('F413.1 · E08.arrive、E06.a','比计划交接晚 22 秒。','1582000 − 1560000 ＝ 22000 毫秒。交接目标为 26:00，包含等时。'):missing;
  case 'breach':
   return arrivalProof()&&breachProof()?proof('F412.2 · E08.arrive、E09.breach','比破口晚 12 秒。','1582000 − 1570000 ＝ 12000 毫秒。以 26:10 的破口为参照。'):missing;
  case 'elapsed':
   return startedProof()&&arrivalProof()?proof('F414.1 · E08.start、E08.arrive','实启到实到相隔 42 秒。','1582000 − 1540000 ＝ 42000 毫秒。实隔与预计耗时同值，也不能补出逐段轨迹。'):missing;
  case 'road':
   return startedProof()?proof('F409.4 · E08.start、C2.move','25:40 启动时选南外路 S。','只证出发时的选择，途中是否改道另查。'):missing;
  case 'move':
   return kField('E08.journey','A四骑','1540至1582无中断 无中途坐标')?
    proof('F411.2 · E08.journey','本次调动途中没有中断行军。','未提供中途坐标，不能判定经过哪些节点。'):missing;
  case 'audit':
   return svPersonal()&&kField('E06.seen','A侦察单位','观察1510 另题审计')&&kField('E06.d','A决策端','有效收报1512')?
    proof('W/F1/receipt-audit/1 · E06.seen、E06.d/receipt','首报间隔 2 秒。','本题另获审计许可。同一信号、同钟同版，25:10 侦察观察，25:12 送达。1512000 − 1510000 ＝ 2000 毫秒。'):missing;
  default:return missing;
 }
}
function caseActions(x){
 if(!canReview(x))return '';
 const canArrive=arrivalProof(),personal=svPersonal();
 const choices=Object.entries(caseQuestions).filter(([id])=>id==='audit'?personal:id==='breach'?canArrive&&breachProof():
  ['times','place','handover','elapsed'].includes(id)?canArrive:true);
 return `<p>单独核对实绩、位置和比较依据。查每一项时只读本题获准的记录。</p>
 ${canArrive?'':'<p>到场原件待复核，暂停到场、两项时间差和实隔。</p>'}
 <div class="bar" id="k-cases">${choices.map(([id,name])=>btn(name,'kCase',{id},'quiet')).join('')}${personal?btn('核查证据范围','proofReview',{},'quiet'):''}</div>`;
}
function graph(x){
 if(!knowledgeResume(x))return title('我的学院','此项续读暂不可用','请从当前获准的收藏重新选择。');
 if(hasCenter(x)&&!x.kAlt&&!timeProof())return title('知识图谱','原时限依据待核')+directory(x);
 if(parked(x))return title('知识图谱','原目录路径已停用','重新选择当前可用位置。')+directory({...x,kQ:'',kRoot:'',kPage:0})+estate();
 if(!hasCenter(x))return title('知识图谱　/　从一个问题开始','收到消息后，来得及吗？','先确认目标、本人收报、整队释放和路线，再算最迟启动。少一项就先找证据。')+
 `<div class="k-start">${diagram()}
 ${article('其他学习问题',`<p>受理了就一定能生效吗？去开局谱查第一处偏差。</p><div class="bar">${jump('查入队条件','K03')}</div><div class="k-sep"></div><p>两个任务同时待办，先处理哪条线？</p>${jump('两线怎样兼顾？','K04')}`)}</div>`+directory(x)+estate();
 const alt=!!x.kAlt,n=kData(alt),i=Number(x.kNode||0),curr=n[i],chosen=x.kChosen;
 const edges=kEdges(alt),selected=edges.find(e=>e[0]===chosen);
 const node=j=>`<button type="button" class="k-node k-n${j}" id="k-node-${j}" data-a="kNode" data-id="${j}" aria-pressed="${j===i}"><span>${n[j][0]}</span><strong>${n[j][1]}</strong><small>${n[j][2]}</small></button>`;
 const edge=entry=>`<button type="button" class="k-edge${entry[0]==='neg'?' k-neg':''}" id="k-edge-${entry[0]}" data-a="kEdge" data-id="${entry[0]}" aria-pressed="${chosen===entry[0]}" aria-label="${kEdgeLabel(entry,n)}，查依据"><span class="k-arrow" aria-hidden="true">→</span>${entry[2]}<span class="k-sentence">${kEdgeLabel(entry,n)}${entry[1]===4&&!alt?`<br>分类 · 出 · G1 教学域<br>R@1 → P03.2@1 · Relation/${entry[0]}@1`:''}</span></button>`;
 const pair=j=>`<div class="k-neighbor k-p${j}">${node(j)}<div class="k-relations">${edges.filter(e=>e[1]===j&&!(e[0]==='teach'&&x.kFold)).map(edge).join('')}</div></div>`;
 const board=`<div class="k-map dark ${x.kList?'k-linear':''}">
 <div class="split k-maphead"><span class="bar">${icon('graph')} ${alt?'命题与证据':'判断依据与用途'}</span><span class="k-mode">${btn(x.kList?'切换关系图':'切换列表','kList',{},'quiet')}</span></div>
 <div class="k-plot" id="k-plot">${node(0)}${[1,2,3,4].map(pair).join('')}</div>
 <div class="k-foot">${selected?'选中 · '+kEdgeLabel(selected,n):'点节点看内容，点关系核方向和依据。'}${alt?'虚线加短杠表示反驳。':`<div class="bar">${mem.k.noTeach?`<span>讲授路径已停用</span>${btn('重取合法关联','kRenewTeach')}`:btn(x.kFold?'展开讲授':'折叠讲授','kFold')}</div>`}</div></div>`;
 const actions=alt?[btn('核对分母','kProof',{id:'cases'}),jump('看正例片段','M04',{...ferryStart,separate02:separate02(x),clip:'FG-02/A',origin:null}),jump('看反例片段','M04',{...ferryStart,separate02:separate02(x),clip:'FG-02/B',origin:null},'primary'),jump('查看跨局研究','M07',ferryStart),jump('试算补侦','K02',ferryStart)]:
 [btn('查看依据','kProof',{id:'time'}),jump('定位收报 25:12','M04',casePoint(1512,'E06.d','F')),jump('查外路规则','W02',{build:'G1',topic:'route'}),btn('查三处供给','kProof',{id:'time'}),btn('查 P03.2','kFind',{id:'P03.2'})];
 const detail=`<aside class="k-paper k-detail" id="k-inspect" tabindex="-1"><div class="eyebrow">${curr[0]}</div><h2>${curr[1]}</h2>
 <strong class="k-figure ${alt&&[0,2].includes(i)?'warn':'accent'}">${!alt&&!i?'+6 秒':curr[2]}</strong><p>${curr[3]}</p>
 <div class="bar">${actions[i]}${alt?(i===3?'':actions[3]):jump('试算补侦','K02',ferryStart,'primary')}</div>
 <div class="k-sep"></div>${btn(alt?'回到时限判断':'看反例 · 压线出发却晚到','kFlip',{},'quiet')}${btn('返回所选节点','kNodeBack',{},'quiet k-graph-back')}</aside>`;
 const heading=title('知识图谱　/　G1 合成渡口',alt?'及时走外路，就一定能按期到达吗？':'收到消息后，还有时间再探一次吗？',alt?(separate02(x)?'FG-02 为独立教学示例，不计入本批分母。':'FG-02 的两个窗口，一次早到，一次晚到。'):'条件判断 · R@1 · '+pathText());
 const saved=x.kSaved==='knowledge'?'<p class="muted" id="k-saved">我的学院 · 知识收藏 · 47 条件判断 · K3 · R@1 · G1 外路启动窗口</p>':'';
 return heading+saved+`<div class="k-grid k-explore">${board}${detail}</div>`+directory(x)+estate();
}
const routeFor=id=>/^(P07\.3|P03\.2|K3)$/.test(id)?'R':/^X03\./.test(id)?'K02':id==='K4'?'H':/^X16\./.test(id)||id==='K2'?'K03':/^X06\./.test(id)||id==='K1'?'K04':'';
function directory(x){
 const axis=x.kAxis||'P',q=x.kQ||'',root=x.kRoot||'',page=x.kPage||0;
 const data=rows(axis).filter(row=>row[0]!=='P07.3'||menuPath()),roots=Object.fromEntries(data.map(r=>[r[0].split('.')[0],r[1]]));
 const set=data.filter(r=>(!root||r[0].split('.')[0]===root)&&[...r.slice(0,4),/^(P03\.2|P07\.3|K3|X03\.a)$/.test(r[0])?'南外路 启动窗口 R@1':''].join(' ').toLowerCase().includes(q.toLowerCase())).sort((a,b)=>Number(b[0].toLowerCase()===q.toLowerCase())-Number(a[0].toLowerCase()===q.toLowerCase()));
 const next=page*4+4<set.length;
 const destinations={R:'查看 R@1',H:'查看反例',K02:'查补侦',K03:'开局示例',K04:'双线复习'};
 return `<section class="k-paper k-dir" id="k-dir"><div class="split"><h2 id="k-dir-title" tabindex="-1">知识目录</h2>${groups('kAxis',{K:'K 知识层',P:'P 专业',X:'X 综合问题'},axis)}</div>
 <form class="k-search" data-a="kSearch">
 ${axis!=='K'?`<label class="k-field">分类<select name="root">${[['','全部分类'],...Object.entries(roots)].map(([k,v])=>`<option value="${k}" ${root===k?'selected':''}>${esc(k+' '+v)}</option>`).join('')}</select></label>`:''}
 <label class="k-field k-grow">查地址或问题<input type="search" name="q" value="${esc(q)}" placeholder="例如 ${axis==='P'?'外路':axis==='X'?'X03.a':'K3'}"></label>
 <button type="submit" class="primary">${icon('search',18)} 查询</button>${q||root?btn('清空','kAxis',{id:axis}):''}</form>
 <div class="bar k-short">查同一项判断 ${['K3',...(menuPath()?['P07.3']:[]),'P03.2','X03.a'].map(id=>btn(id,'kFind',{id},'quiet')).join('')}</div>
 <div class="split"><p class="muted">${set.length?`第 ${page*4+1}–${Math.min(page*4+4,set.length)} 项 / 共 ${set.length} 项`:'当前条件无匹配'} · 目录位置不计作已答</p><div class="bar">${page?btn('上一页','kPage',{id:page-1}):''}${next?btn('下一页','kPage',{id:page+1}):''}</div></div>
 ${set.slice(page*4,page*4+4).map(r=>`<div class="k-result"><strong class="accent">${esc(r[0])}</strong><div><b>${esc(r[2])}</b> <small class="muted">${esc(r[1])}</small><p>${esc(r[3])}</p></div>
 <div class="bar">${btn('看判据','kCriteria',{id:r[0]})}${routeFor(r[0])?btn(r[0]==='X03.a'?'查时限供给':destinations[routeFor(r[0])],'kRoute',{id:r[0]},'quiet'):'<small class="muted">仅目录</small>'}</div></div>`).join('')}</section>`;
}

function responseWindow(x){
 const receipt=x.kReceipt==='early'?102000:104000,track=x.kTrack||'full';
 const latest=113000-10000,slack=latest-receipt;
 const read=slack<0?'无机会':track==='gap'?'响应未知':track==='acted'?'已有准时响应':'有机会，未执行';
 const note=slack<0?'送达比最晚下令晚 1 秒，这条信号没有留下行动窗。不能要求此前响应。':
 track==='gap'?'命令轨断档。保留时间条件，缺口不计作未响应。':
 track==='acted'?'103 秒已有合法响应，撤回未执行判断，复核练习和知识分母。动作是否完成另查。':
 '从 102 秒至 103 秒含等，已排查等效动作、在途与替代，完整记录未见响应。还要比较其他目标，不直接判失误。';
 return title('独立合成题　/　应对时机','消息到达时，还能行动吗？','威胁在第 100 秒出现。目标在 113 秒到期，允许恰好抵达。动作需 10 秒。')+
 `<div class="k-grid">${article('选择当时的记录',`<div class="k-choices">
 ${pick('本人收到','kReceipt',{late:'104 秒',early:'102 秒'},x.kReceipt||'late')}
 ${pick('命令记录','kTrack',{full:'完整，未见行动',gap:'关键命令断档',acted:'补入 103 秒响应'},track)}
 ${pick('另看赛后结果','kOutcome',{win:'胜',loss:'负'},x.kOutcome||'win')}
 </div><p>同一人可以控制，资源与道路已核。假定收到在先，核完时间资格再查行动。</p>
 ${kv('最晚下令','113 − 10 = 103 秒')}${kv('首次余量',`<span id="k-reaction-margin">${slack<0?'−':'+'}${Math.abs(slack)/1000} 秒</span>`)}
 ${jump('查看渡口时限','K02',{build:'G1'})}`)}
 <aside class="k-paper k-detail" id="k-reaction" aria-live="polite"><div class="eyebrow">按当时条件判断</div>
 <h2>${read}</h2><p>${note}</p><small>赛后胜负不改变当时可用的证据。</small></aside></div>`;
}


const baseTrial={bRec:'now',bFree:'now',bOrder:'known',bPrep:'0',bScout:'4',bMoney:'ok',bExit:'yes',bResponse:'change',bGuard:'off',bNear:'full',bOpen:'no',bAlert:'yes',bZoom:'all',bProof:'route',start:1518000};
const kPaired=()=>Trials.pairOk?.()===true&&Number.isSafeInteger(kPairVersion());
const kPairVersion=()=>Trials.pairEpoch?.();
const kClockMs=value=>value==null?'待核':clock(Math.floor(value/1000))+(value%1000?'.'+String(value%1000).padStart(3,'0'):'');
const kTimeAmount=value=>Math.abs(value)%1000===0?Math.abs(value/1000)+' 秒':Math.abs(value)+' 毫秒';
function timingInputs(x){
 const b={...baseTrial,...Object.fromEntries(Object.keys(baseTrial).filter(k=>x[k]!==undefined).map(k=>[k,x[k]]))};
 const times={now:1512000,edge:1518000,edge1:1518001,late:1522000,beyond:1541000,missing:null};
 const rec=times[b.bRec],free=times[b.bFree],missing=[];
 if(rec==null)missing.push('收报缺证');
 if(free==null)missing.push('整队释放缺证');
 if(b.bOrder==='unknown')missing.push('同刻先后待核');
 // 缺件会撤下精确首动与余量，但不抹除其余有权时刻给出的下界。
 const lower=Math.max(1488000,1512000,rec??0,free??0);
 return {b,rec,free,missing,lower,ready:missing.length?null:lower};
}
function probe(x){
 if(x.kSignal&&x.pov==='post')return responseWindow(x);
 if(x.kLesson)return Trials.lessonCounter?.(x)||article('反馈范围','本题暂不可用。');
 if(x.kPay)return immediate(x);
 if(x.kTech)return technology(x);
 if(!timeProof())return title('时限依据','原时限待核','请重新核对目标、收报、释放和外路凭据。');

 const post=x.pov==='post',g=x.build==='G2',known=post||x.pov==='u'&&x.limit>=1512;
 const build=g?'G2':'G1',at=kClockMs;
 const {b,rec,free,missing,lower,ready}=timingInputs(x);
 const {bRec,bFree,bOrder,bPrep,bScout,bMoney,bExit,bResponse,bGuard,bNear}=b;
 const pairEpoch=kPairVersion(),paired=kPaired();
 const routeOpts={build,topic:'route',origin:x.origin};
 if(known&&(!g||paired))Object.assign(routeOpts,b,{pairEpoch});
 const routeLink=jump('查外路','W02',routeOpts);
 if(!known)return title('南外路　/　'+build,'目前能核对哪些条件？','缺本席有效送达，不能判断首可动或个人责任。')+
 article('独立规则',kv('外路距离',g?'100 单位':'84 单位')+routeLink+(g&&!paired?'<p>两版外路未配对。</p>':'<div>'+jump('试算出发','B02',{build,pairEpoch})+'</div>'));
 const buildSelect=pick('查阅规则','build',{G1:'G1 · 规则基线',G2:'G2 · 另案'},build);
 const originalLink=jump('查原局时限','K02',{build:'G1'});
 const wikiLink=post?jump('比较两版规则','W03',routeOpts):'';
 const stale=g&&x.pairEpoch!==undefined&&x.pairEpoch!==pairEpoch;
 if(g&&(!paired||stale||x.bCompare!=='yes'||x.pairEpoch==null)){
  const overlay=paired?`<div id="k-inherit">
  ${stale?'<p>配对依据已更新，请重新确认。</p>':''}
  <p>仅更换距离。下列是拟沿用的条件，确认后再计算时限。</p>
  ${kv('本人收报与整队释放',at(rec)+' / '+at(free))}
  ${kv('同刻先后',bOrder==='known'?'条件先于判断':'待核')}
  ${kv('首次可动',ready===null?'待核，首可动不早于 '+at(lower):at(ready))}
  ${kv('额外准备',bPrep+' 毫秒')}
  ${kv('补侦上界',bScout==='unknown'?'待核':bScout+' 秒')}
  ${kv('保留拟启，另核能否采用',at(b.start))}
  <p>四骑同速每秒 2 单位，目标 26:00 含等，外路此前通畅。${b.bOpen==='yes'?'另设期限后仍通畅。':'期限后通行未证。'}</p></div>`:
  '<p id="k-no-pair">两版外路未配对。限看各自的距离和规则，重取对应依据后再另立比较。</p>';
  return title('另查构建　/　G2','南外路有多远？','只查规则，不采用原局时限与案例。')+
   article('查证或另立比较',`${buildSelect}${kv('外路距离','100 单位')}${kv('G2 同速通行 · 不计额外准备','100 ÷ 2 = 50 秒')}${overlay}
   <div class="bar">${paired?btn('确认沿用条件','kCompare',{},'primary'):''}${routeLink}${wikiLink}${originalLink}</div>`);
 }
 const travel=Math.ceil((g?100:84)*1000/2),duration=travel+Number(bPrep),latest=1560000-duration;
 const margin=ready===null?null:latest-ready,blocked=lower>latest;
 const scout=bScout==='unknown'?null:Number(bScout)*1000;
 const remain=scout===null||margin===null?null:margin-scout;
 const hard=[],gaps=[...missing];
 if(margin!==null&&margin<0)hard.push('初始已迟 '+kTimeAmount(margin));
 else if(blocked)hard.push('初始至少迟 '+kTimeAmount(lower-latest));
 if(scout===null)gaps.push('耗时上界待补');
 if(remain!==null&&remain<0)hard.push('查后超时 '+kTimeAmount(remain));
 else if(remain===null&&scout!==null&&lower+scout>latest)hard.push('按上界查完至少超时 '+kTimeAmount(lower+scout-latest));
 if(bMoney==='over')hard.push('超预算 1 单位');
 if(bGuard==='on')hard.push('西坡禁离且无替班');
 if(bGuard==='unknown')gaps.push('留守要求已定，替补待核');
 if(bExit==='no')hard.push('无退路');
 if(bExit==='unknown')gaps.push('退路待补');
 if(bResponse==='unknown')gaps.push('无报动作待补');
 if(bNear==='now'&&bResponse!=='same')gaps.push('当前能走，近路全程待核');
 const verdict=hard.length?'排除这次查法':bResponse==='same'?'不改变选择，无需另查':gaps.length?'暂不能确定':'可列为候选';
 const stat=remain===null?'时间待核':remain<0?'晚 '+kTimeAmount(remain):'余 '+kTimeAmount(remain);
 const sign=margin===null?'待核':(margin>0?'+':margin<0?'-':'')+kTimeAmount(margin);
 const proposed={build,...b,bCompare:g?'yes':'no',pairEpoch};
 const original=!g&&bRec==='now'&&bFree==='now'&&bOrder==='known'&&bPrep==='0';
 const intro=ready===null?(blocked?`首可动不早于 ${at(lower)}，至少迟 ${kTimeAmount(lower-latest)}。精确余量待核。`:'首可动待核，不能判定有无机会。'):margin<0?`首可动 ${at(ready)}，已迟 ${kTimeAmount(margin)}。`:`首可动 ${at(ready)}，到 ${at(latest)} 还剩 ${kTimeAmount(margin)}。`;
 const heading=title(`A 席　/　${g?'G2 比较':original?'G1 合成渡口':'G1 另问'}　/　东门交接`,'还能再探一次吗？',intro+' 目标为 26:00，允许等时。');
 const cross=`<div class="bar">${routeLink}${wikiLink}
 ${original?btn('查时限依据','kProof',{id:'time'}):originalLink}</div>`;
 const initial=article('先查时间条件',`<div class="k-choices">
 ${buildSelect}${pick('本人收报','bRec',{now:'25:12',edge:'25:18 · 另问',edge1:'25:18.001 · 另问',late:'25:22 · 另问',missing:'缺送达'},bRec)}
 ${pick('四骑全部释放','bFree',{now:'25:12',late:'25:22 · 另问',beyond:'25:41 · 另问',missing:'缺释放'},bFree)}
 ${pick('同刻先后','bOrder',{known:'条件先于判断',unknown:'同刻先后未知'},bOrder)}
 ${pick('额外准备','bPrep',{0:'无需另加',6000:'6 秒',6001:'6.001 秒'},bPrep)}</div>
 ${g?'<p>G2 为另立试算。换版后须重新核对路线、释放、问题范围和知识修订，不能把 G1 案例直接发布为 G2 讲解。</p>':''}
 <p class="muted">${original?'25:12 判断前已取得送达与释放。':'另立试题，首可动取各项已具备的最晚时点，缺项时只用已知下界。'} 路线在 25:12 已知且可用，保证到交接。</p>
 ${routeKey('S','通畅时 '+travel/1000+' 秒')}
 ${kv('同速每秒 2 单位',(g?100:84)+' ÷ 2 = '+travel/1000+' 秒')}
 ${Number(bPrep)?kv('行程加额外准备',duration+' 毫秒'):''}
 ${kv('首可动 → 最迟启动',at(ready)+' → '+at(latest))}${kv('初始余量',`<span id="k-margin">${sign}</span>`)}
 ${missing.length?`<p id="k-lower">首可动不早于 ${at(lower)}。${blocked?'外路必迟，至少迟 '+kTimeAmount(lower-latest)+'。':'暂不能判定有无机会。'}${missing.join('、')}，精确余量待核。</p>`:''}
 ${cross}`);
 const compare=article('改变查法 · 另案',`${routeKey('F','须证全程通畅')}
 <p>另问侦察能否改变选择。有效报告须证明近路全程通畅，才可按 36 ÷ 2 = 18 秒估算。无有效报告按预留动作走。</p>
 <div class="k-choices">
 ${pick('查证、送达与切换上界','bScout',{4:'4 秒',6:'6 秒',7:'7 秒',unknown:'未知'},bScout)}
 ${pick('扣除新增成本后','bMoney',{ok:'余额 0 单位',over:'余额 −1 单位'},bMoney)}
 ${pick('能否安全退出','bExit',{yes:'有退路',no:'无退路',unknown:'未知'},bExit)}
 ${pick('证实近路 / 无有效报告','bResponse',{change:'近路 / 外路',same:'外路 / 外路',unknown:'近路 / 未知'},bResponse)}
 ${pick('近路报告范围','bNear',{full:'全程通畅',now:'仅当前能走'},bNear)}
 ${pick('西坡约束','bGuard',{off:'留守代价待核',on:'禁离且无替班',unknown:'留守已定，替补待核'},bGuard)}
 </div><div class="bar">${btn('试超预算且退路未知','kStress')}${btn('恢复初始条件','kReset',{},'quiet')}</div>`);
 const result=`<aside class="k-paper k-detail" id="k-answer" aria-live="polite"><div class="eyebrow">查后走外路 · 保证余量</div>
 <strong class="k-figure ${remain===null||remain<0?'warn':'accent'}">${stat}</strong><h2>${verdict}</h2>
 ${hard.length?'<p class="warn">'+hard.join(' · ')+'</p>':''}${gaps.length?'<p>'+gaps.join(' · ')+'</p>':''}
 <p>${remain===null?'不能用平均耗时作保证。':at(latest)+' − '+at(ready)+' − '+bScout+' 秒。'}${blocked?'立即走外路也已迟，另核守底。':hard.length?'先核立即行动与守底。':bResponse==='same'?'两种报告都走外路。':!gaps.length?'至 '+at(latest)+' 未获有效报告就停查，按预留外路行动。同刻须先收报。':'缺证时不能保证查后撤回。'}</p>
 <p>另比立即行动和有限等待。留守损失与替班另核，不能据余量直接离岗。</p>
 ${post?`<small>带至战情室的拟启为 ${at(b.start)}，${b.bOpen==='yes'?'另设期限后仍通畅':'期限后路况待核'}。拟启不改变最早可动时间。</small>`:''}
 <div class="bar">${jump('试算出发','B02',proposed,'primary')}${post&&!g&&svPersonal()?btn('分步核对试算','proofRace'):''}</div></aside>`;
 const actual=post&&!g?article('回查 G1 · 原局与异局',`${caseActions(x)}
 ${separate02(x)?'<p>FG-02 为另查示例，未计入当前研究范围。</p>':''}<div class="bar">${startedProof()?jump('定位实启 25:40','M04',casePoint(1540,'E08.start','W')):''}${arrivalProof()?jump('定位到齐 26:22','M04',casePoint(1582,'E08.arrive','G')):''}${btn('查原时限','kProof',{id:'time'})}${jump('看反例 FG-02/B','K01',{...ferryStart,kAlt:true,kNode:2})}${jump('查看跨局研究','M07',ferryStart)}${btn('核对分母','kProof',{id:'cases'})}</div>`):'';
 return heading+`<div class="k-grid k-probe"><div class="stack">${initial}${compare}</div>${result}</div>`+actual+
 (post&&!g?(Trials.studyView?.(x)||'')+`<div class="bar k-others">${jump('转兵与回收','K02',{econ:'EC',ecGame:'EC-01'})}${jump('开局与付款','K03')}${jump('应对是否错过','K02',{kSignal:true,origin:null,build:'G1'})}</div>`:'');
}


// K02 只取即时库存。后账、受理和换序属于原组回位，本窗口清代时一并清除。
function paymentAnchor(x){
 const item=mem.k.payAnchors?.[x.kPayRef];
 return item?.kFood===x.kPay?item:null;
}
function immediate(x){
 const qty=x.kPay==='49'?49:50;
 return title('独立教学 · 入队与首件','60 秒能立即付 50 食吗？','只核此时同池的到账与预留。')+
 article('即时付款',`${kv('已交存 · 无预留',qty+' 食')}${kv('扣费需求','50 食')}${kv('本次资格',qty<50?'差 1 食，不能付':'可以支付')}
 <p>查交存记录、是否有已落实的替代来源和同池预约。单槽空闲，人口满足。此处不取后账，不能据此判定整个窗口。</p>
 <p class="muted">X16.a.4 · 取 P02.1 的库存与扣费次序 · 练习规则 v31</p>
 ${paymentAnchor(x)?btn('返回该组付款条件','kReturnPay'):'<p>原组定位已失效，请从开局谱重新选择。</p>'}`);
}
function technology(x){
 const two=x.kSlot!=='one',prior=x.kPrior==='done',seconds=(prior?0:12)+(two?30:50);
 return title('转运 · G1','前置研究怎样影响工期？','甲可走共同前置路线。换文明或房规须重新核准。')+
 article('从零时起算',`<div class="k-choices">${pick('研究槽','kSlot',{two:'双槽',one:'单槽'},two?'two':'one')}${pick('前置 A','kPrior',{todo:'尚未开工',done:'已生效'},prior?'done':'todo')}</div>
 ${kv('剩余成本',(prior?50:90)+' 食，60 金')}${kv('B、C 两项',two?'并行，取较长的 30 秒':'串行，20 + 30 = 50 秒')}${kv('目标生效',seconds+' 秒')}
 <p>前置 A 扣 40 食，需 12 秒。A 生效后才开放 B 与 C，两项合计另付 50 食和 60 金。只付款不能当作生效。</p>
 <div class="bar">${jump('比较科技路线','W03',{topic:'tech',build:'G1'})}${jump('对谁起效','W03',{topic:'attack',build:'G1'})}</div>`);
}
function opening(x){
 const poor=x.kFood==='49',cash=x.kCash||'ok',actual=x.kAccept||'62',only=actual==='only',late=actual==='64';
 const deposit={ok:64000,edge:63000,tick:63001}[cash];
 const unknown=poor&&deposit==null,swap=x.kSwap;
 const ready=poor?deposit:60000,accepted=poor?deposit:only?null:Number(actual)*1000;
 const stamp=v=>v%1000?(v/1000).toFixed(3)+' 秒':v/1000+' 秒';
 const excess=accepted==null?null:accepted-63000;
 const diff=excess==null?'待核':excess===0?'恰好压线':excess===1?'晚 1 毫秒':(excess>0?'晚 ':'余 ')+stamp(Math.abs(excess));
 const result=unknown?'支付时点待核':poor?(excess>0?'付款窗'+diff:'付款窗压线可行'):only?'只有付款资格':late?'足额却受理晚 1 秒':'按计划完成';
 const explain=unknown?(cash==='missing'?'只证 60 秒不能付。先补同池同窗连续变点及先后，误窗与责任待核。':'63 秒入账与扣款同刻，缺少先后，不能认定能付。'):poor?
 (excess>0?'先错过付款窗，生效延误是后继。停用原窗催排建议，先查交存与替代来源。':'补款先于同刻扣费，付款与生效均可压线。'):'';
 const caseNames={record:'原记录',poor:'少 1 食',remove:'移去后账',late:'足额却晚排',only:'只留余额'};
 const switches=`<div class="bar k-cases">${Object.entries(caseNames).map(([id,t])=>btn(t,'kExample',{id})).join('')}</div>`;
 return title('公开开局谱　/　独立合成教学','入队与首件','核余额和空槽都在付款前完成。受理时扣 50 食，排程按立即开工、无中断、10 秒生效。')+
 `<div class="k-grid"><div class="stack">${article('核对起点',`${switches}<div class="k-choices">
 ${pick('60 秒已交存食物','kFood',{49:'49 食物',50:'50 食物'},poor?'49':'50')}
 ${poor?pick('同池后续入账','kCash',{ok:'64 秒先补 1 食',missing:'移除入账证据',edge:'63 秒先补 1 食',tick:'63.001 秒先补 1 食',unordered:'63 秒先后不明'},cash):pick('实际回执','kAccept',{62:'62 秒受理',64:'64 秒受理',only:'仅有余额'},actual)}
 </div><p class="muted">公开计划 · 单槽空闲，人口、文明和工作者均满足。同池无预留。${poor&&!unknown?'完整账至所选时刻才补足。':''}</p>`)}
 ${article('对照所选模板',`<div class="bar k-order"><b>${swap?'核余额 → 核槽位':'核槽位 → 核余额'}</b>${btn('交换检查顺序','kSwap',{},'quiet')}</div>
 <div id="k-payment" tabindex="-1">
 ${kv('60 秒 · 支付资格',poor?'差 1 食':'可以支付')}
 ${kv('最早受理 → 最早生效',ready==null?'待核':stamp(ready)+' → '+stamp(ready+10000))}
 ${kv('付款受理窗 60～63 秒',accepted==null?'无可核受理':stamp(accepted)+(poor?' · 推算':' · 实际受理'))}
 ${kv('生效目标 ≤ 73 秒',accepted==null?'无可核生效':stamp(accepted+10000)+(poor?' · 推算':' · 实际生效'))}
 ${kv('两端距上限',diff)}</div>
 <div class="bar"><button id="k-checkpay" class="primary" type="button" data-a="kInspectPay">查首差</button>${!poor&&!only?btn('查受理原件','kSource',{id:'paid'})+btn('查生效原件','kSource',{id:'done'}):''}</div>`)}
 </div>${article('首个差异',`<div id="k-first" aria-live="polite"><h3 class="${unknown||excess>0?'warn':'accent'}">${result}</h3><p>${poor?explain:only?'60 秒足额。缺受理和终态回执，实际完成待核。':late?'全程可付。核实警报改派、占人、输入和反馈，暂无触发证据，不归责。':'入队和生效分别有据，各比上限早 1 秒。'}</p></div>
 <p>${poor?'此支只核排程，不承接原记录。':'不由受理推断点击或实启。'}允许换序，偏离不自动建立变体。</p>
 <div class="bar">${btn('恢复模板','kOpenReset')}${jump('前提','K01',{kAxis:'K',kQ:'K2'})}${jump('科技条件','K02',{kTech:true,build:'G1',origin:null})}</div>`)}
 </div>`;
}
/*@include lesson.inc*/

function act(name,d,el){
 const id=d.id,p=s.page,round=current(p);
 if(Trials.lessonAct?.(name,d,el)||Trials.studyAct?.(name,d,el))return;
 if(name==='kInspectPay'&&p==='K03'){
  const item={kFood:s.kFood||'50',kCash:s.kCash||'ok',kAccept:s.kAccept||'62',kSwap:!!s.kSwap};
  const index=(mem.k.payAnchors??=[]).push(item)-1;
  go('K02',{kPay:item.kFood,kPayRef:index,origin:null});return;
 }
 if(name==='kReturnPay'&&p==='K02'){
  const item=paymentAnchor(s);
  if(item)go('K03',{...item,focusId:'k-checkpay',origin:null});
  else say('原组定位不可用，请从开局谱重新选择。');
  return;
 }
 switch(name){
 case 'kBasis':kBasis(id);break;
 case 'kNav':if(id!==p)go(id,(s.batch||s.studyTrail)&&['K01','K02'].includes(id)?ferryStart:{build:'G1'});else say('当前为'+names[p]);break;
 case 'kSet':{
  const change={[id]:el.value};
  if(id==='build'){change.bCompare='no';change.pairEpoch=kPairVersion()}
  if(id==='kFood'){change.kCash='ok';change.kAccept='62'}
  patch(change,id==='build'&&el.value==='G2'?'新构建只查规则，请明确比较条件':'已按当前条件重算');
  break}
 case 'kCompare':if(!kPaired()){patch({bCompare:'no'},'两版外路未配对');break}patch({bCompare:'yes',pairEpoch:kPairVersion()},'只替换外路距离，比较条件已确认','k-build');break;
 case 'kStress':patch({bMoney:'over',bExit:'unknown'},'已排除超预算查法，仍缺退路凭据');break;
 case 'kReset':patch({...baseTrial,build:'G1',bCompare:'no',pairEpoch:kPairVersion()},'已恢复 G1 教学基线','k-build');break;
 case 'kExample':case 'kOpenReset':{
  const poor=['poor','remove'].includes(id);
  patch({kFood:poor?'49':'50',kAccept:id==='late'?'64':id==='only'?'only':'62',kCash:id==='remove'?'missing':'ok',kSwap:false},'已回查当前条件下的付款与生效','k-payment');break}
 case 'kSource':{
  if(s.kFood==='49'||s.kAccept==='only')return;
  const paid=Number(s.kAccept||62),amount=id==='paid'?paid:paid+10;
  show(id==='paid'?'受理原件':'生效原件',`<p>入队与首件 · ${paid===62?'原记录':'足额却晚排'} · 独立合成回执</p>${kv(id==='paid'?'付款受理':'首件生效',amount*1000+' 毫秒')}<p>${id==='paid'?'同池扣除 50 食。点击、实际开工各自需要回执。':'此处另有终态确认，未从受理顺推实绩。'}</p>`);break}
 case 'kSwap':patch({kSwap:!s.kSwap},'检查次序改变，付款条件不变');break;
 case 'kCase':
  if(canReview(s)&&Object.hasOwn(caseQuestions,id))show(caseQuestions[id],caseAnswer(id));
  break;
 case 'kProof':show(id==='time'?'初始余量 · R@1':'可比机会与分母',id==='time'?proof():countView(s));break;
 case 'kRead':{
  const [key,field,value]=inputs[id];show(field,`<p>${key} · G1 · FG-01/A · 同一授权窗</p><p>${value}</p>`+
  (id==='2'?jump('查 G1 路线原件','W02',{topic:'route',build:'G1'}):''));
  break}
 case 'kList':patch({kList:!s.kList},s.kList?'已切换关系图':'已切换文字列表');break;
 case 'kNode':patch({kNode:Number(id)},kData(s.kAlt)[id][3],innerWidth<960?'k-inspect':'');break;
 case 'kNodeBack':patch({},'','k-node-'+(s.kNode||0));break;
 case 'kFlip':go('K01',{...ferryStart,kAlt:!s.kAlt,kNode:s.kAlt?0:2,kList:s.kList});break;
 case 'kEdge':patch({kChosen:id},'','k-edge-'+id);edgeProof(s,id);break;
 case 'kFold':patch({kFold:!s.kFold,kChosen:s.kChosen==='teach'?null:s.kChosen},'共享节点仍可查');break;
 case 'kDropTeach':mem.k.noTeach=true;patch({kChosen:null,kFold:false},'讲授关系停用，限制关系与两端仍可查','k-node-0');break;
 case 'kRenewTeach':mem.k.noTeach=false;patch({kChosen:null,kFold:false},'已按当前教学授权重取关联','k-edge-teach');break;
 case 'kMenu':case 'kRefile':case 'kRefetch':{
  if(name==='kMenu')mem.k.hidden07=!mem.k.hidden07;
  else{mem.k.hidden07=false;mem.k.refiled=name==='kRefile'}
  mem.k.navRev=(mem.k.navRev||0)+1;
  patch({kPage:0,kQ:'外路',kRoot:'',kAxis:'P',kVia:null,kChosen:null},'已重新取得当前目录','k-dir-title');break}
 case 'kAxis':patch({kAxis:id,kQ:'',kRoot:'',kPage:0},'已切换目录');break;
 case 'kSearch':{const f=new FormData(el);patch({kRoot:f.get('root')||'',kQ:f.get('q').trim(),kPage:0},'已更新检索结果','k-dir-title');break}
 case 'kPage':patch({kPage:Number(id)},'目录第 '+(Number(id)+1)+' 页','k-dir-title');break;
 case 'kFind':patch({kAxis:id[0],kQ:id,kRoot:'',kPage:0},'已定位 '+id,'k-dir-title');break;
 case 'kCriteria':{
 const r=rows(id[0]).find(row=>row[0]===id);
 show(id+' · '+r[2],`<p class="muted">${esc(r[1])} · ${id[0]==='K'?'独立教学条目 · 实体 '+(44+Number(id[1])):'目录判据'}</p><h3>${esc(r[3])}</h3><p>${esc(r[4])}</p><p>${esc(r[6])}</p>${r[5]?'<p>条件加查 · '+esc(r[5])+'</p>':''}${declared(r)}<p class="muted">此处只读定义，逐层陈列不表示已证明层间推广。</p>`);break}
 case 'kRoute':{
 const r=routeFor(id);
 if(r==='R'||r==='H')go('K01',{...ferryStart,kVia:id,kRev:mem.k.navRev||0,kAlt:r==='H',kNode:0});
 else go(r,r==='K02'?{...ferryStart,kVia:id}:{build:'G1',newJourney:true});
 break}
/*@include lesson-actions.inc*/
 }
}
reg('K',{view(x){
 return (Trials.lessonRestricted?.()?'':tabs(x))+(x.page==='K01'?graph(x):x.page==='K02'?probe(x):x.page==='K03'?opening(x):lesson(x));
},context(x){
 if(x.page==='K01'&&!knowledgeResume(x))return '知识图谱 · 暂不可用';
 if((lockPage(x.page)||x.kLesson)&&kOtherScope())return '合成练习 · 暂不可用';
 return lockPage(x.page)?'X06-AB · 合成复习 · '+((current(x.page).abandoned||(x.kRound&&x.kRound!==current(x.page).round))?'已结束':current(x.page).revealed?'已揭晓':'149 秒冻结'):kSynopsis(x);
},act});
})();
