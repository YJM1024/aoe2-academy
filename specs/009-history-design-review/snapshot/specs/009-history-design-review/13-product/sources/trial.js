/* 帝国学院 · 009 13C1 · 渡口书签、凭据与分步试算。仅合成许可事件。 */
(()=>{
 const gate=()=>svPersonal();
 const bar=(...items)=>'<div class="bar">'+items.join('')+'</div>';
 const text=(x,cls='')=>'<p class="'+cls+'">'+x+'</p>';
 const label=(name,value)=>'<div><dt>'+name+'</dt><dd>'+value+'</dd></div>';
 const rows=(...items)=>'<dl class="pr-rows">'+items.join('')+'</dl>';
 const panel=(title,x)=>show(title,'<section class="pr-sheet">'+x+'</section>');
 const ms=t=>clock(Math.floor(t/1000))+(t%1000?'.'+String(t%1000).padStart(3,'0'):'');
 const route={G1:84,G2:100},duration=k=>Math.ceil(1000*route[k]/2),deadline=1560000;
 const latest=k=>deadline-duration(k);
 const anchor={at:1582,origin:1582,atom:'E08.arrive',spot:'F',originSpot:'F',originAtom:'E08.arrive',build:'G1',pov:'post',limit:null};
 const packet=(request,slot,condition,target)=>({request,slot,condition,target,epoch:generation,snapshot:'G1/F1/T1/V1/R1',grant:generation});
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 let serial=0,activeRevision=1;
 // 每项只改变一处。到齐和渡口观察点分别校验，实启和受理同刻仍应区分。
 const bindings={
   space:['工作区','W','教学组乙'],person:['本人','教甲','教乙'],slot:['席位','A','B'],purpose:['用途','赛后回顾','训练'],
   page:['目标页','时刻工作台','分层分析'],kind:['对象类型','事件','任务'],ref:['事件','E08','E09'],
   revision:['事件修订',1,2],field:['事件字段','arrived','started'],match:['教学局','FG-01','FG-02'],build:['构建','G1','G2'],
   facts:['事实版','F1','F2'],analysis:['分析版','T1','T2'],definition:['定义版','V1','V2'],report:['报告版','R1','R2'],
   question:['所问题目','FG-01/A/1/S','FG-01/A/1/F'],branch:['分支','原局','试算一'],
   clock:['时基','游戏毫秒','录像毫秒'],at:['游戏时刻',1582000,1582001],order:['同刻次序','到场登记后','到场登记前'],
   item:['同刻子项','四骑到齐','到达回执'],pov:['视角','赛后','A 席当时'],cutoff:['可知截止',1680000,1680001],
   coordinate:['坐标系','渡口教学图@1','渡口教学图@2'],selection:['对象代次','a9～a12 首代','a9 第二代'],
   track:['轨道','A','双方'],scene:['观察位置','渡口','东门']
 };
 const original=Object.fromEntries(Object.entries(bindings).map(([k,v])=>[k,v[1]]));
 const guards={current:'当前入口未获许可',requested:'所求入口未获许可',source:'来处凭据已失效',target:'目标凭据已失效',generation:'许可已换代',channel:'改由其他渠道领取',expired:'已到有效期末',release:'揭晓未授权'};
 function bookmark(){
   const options=o=>Object.entries(o).map(([k,v])=>'<option value="'+k+'">'+esc(typeof v==='string'?v:v[0]+'改为 '+v[2])+'</option>').join('');
   panel('渡口书签 · 回到原事件',
     text('这份获准的书签从私人试算回到原局。先核来处、目标和现有许可，再对照每一项。')+
     rows(label('持有人','W 空间 · 教甲 · A 席'),label('原位置','FG-01 · 到场登记后 · 26:22'),label('原资料','G1 · F1 / T1 / V1 / R1 · 赛后'))+
     '<form class="pr-sheet" data-a="proofResolve"><label>模拟再次打开时的变化<select id="pr-change" name="binding"><option value="">保持原样</option><option value="focus">原焦点按钮已下线</option>'+
     options(bindings)+'</select></label><label>本次许可<select id="pr-guard" name="guard"><option value="">两端均在有效期内</option>'+options(guards)+
     '</select></label>'+bar(btn('尝试复位','proofRead',{},'primary'),btn('打开旧修订','proofOutdated'))+'</form>');
 }
 function resolve(change='',guard=''){
   const target=copy(original);
   if(bindings[change])target[change]=bindings[change][2];
   if(!gate()||guard||mem.proof)return disable();
   const key=Object.keys(original).find(k=>!same(target[k],original[k]));
   if(!key)return arrive(change==='focus');
   const [name,before,after]=bindings[key];
   const query=packet(++serial,'lesson','initial','FG-01/A/1/S');
   mem.prRead=query;
   panel('书签没有自动复位',text(name+'不符。未沿用旧答，也没有选取邻近事件。')+
     rows(label('书签',name+' · '+before),label('本次解析',name+' · '+after))+
     text('可重取独立获准的历史原件，或从当前材料目录重新选局。')+
     bar(btn('另取获准历史','proofHistory'),btn('另开当前材料','proofCurrent'))+
     '<hr>'+text('合成演练 · 原讲解请求仍在途中。','pr-muted')+btn('撤去讲解和原值读权','proofDisable'));
 }
 function arrive(noFocus=false){
   go('M04',anchor);
   if(s.page!=='M04'||s.atom!==anchor.atom||mem.proof)return;
   const old=$id('m-event'),title=$id('m-title')||app.querySelector('h1');
   reveal(!noFocus&&old?old:title);
   if(noFocus||!old)say('原控件已变更，已返回同一到场事件的标题。');
 }
 function disable(){
   const previous=mem.prRead?{request:mem.prRead.request,epoch:mem.prRead.epoch}:null;
   resetScope('proof','M04',{proof:{cut:'closed'}});
   if(previous){
     // 待发队列只留不透明关联号。已切代的响应不得申请正文或改写界面。
     setTimeout(()=>{
       if(!gate()||mem.proof||mem.prRead?.request!==previous.request||previous.epoch!==generation)return;
       panel('时限复核',text('可动余量 '+(latest('G1')-1512000)/1000+' 秒。'));
     },260);
   }
 }
 const scope={
   M04:'原局事件',M06:'报告引文',W02:'路线资料',W03:'构建比较',K02:'时限讲解',B02:'私人分支'
 };
 // 保留禁读和终态由外壳按同窗身份处理，不重建任何旧正文、试算或授权。
 const routeTo=(page,opts={})=>go(page,{...opts,origin:null,pov:'post'});
 function cut(kind){
   const page=scope[s.page]?s.page:'K02';
   const keep=kind==='prefix'?mem.proof.links:siteLinks();
   const gapTicket=kind==='receipt'?issueGap(activeRevision):null;
   // 局部禁读时清除所有投影与草稿。留获准的定位，不转存其原文。
   resetScope('proof',page,{proof:{cut:kind,links:keep,watermark:activeRevision,gapTicket}},
     {returnAnchor:keep[page],origin:null});
 }
 // 原证、原轨时点和缺证另问各核各自的用途。原估时的字段键不能单独证明最晚启动点。
 // 对计算界只记目标子项和镜头。原计划的交接截止可独立重取，旧题最晚启动须原题全证。
 const originalWindow=['prefix','E06.a','road','free','E06.d','G1'];
 const boundaries={
   'E06.a:due':{needs:['E06.a'],at:()=>deadline/1000},
   'E06.b':{needs:originalWindow,at:()=>latest('G1')/1000}
 };
 function pin(st){
   const point=Trials.matchOrigin?.(st);
   if(!point)return null;
   const bound=boundaries[point.originAtom];
   if(!bound)return point;
   const {origin,...locator}=point;
   return origin===bound.at()?locator:null;
 }
 function resolvePin(locator,ok){
   if(!locator)return null;
   const bound=boundaries[locator.originAtom];
   if(!bound)return locator;
   return ok(...bound.needs)?{...locator,origin:bound.at()}:null;
 }
 function siteLinks(){
   // 原局位置仅取本页或由本页带入的精确来处。与另选的原句、原单字段、资料版本分开。
   const origin=pin(s);
   const keys={M04:origin?.originAtom||'select',M06:'F404.4',W02:'G1',W03:'G1/G2',
     K02:'X03.a',B02:'外路',origin,race:s.page==='B02'&&s.race===true};
   if(s.page==='M04'&&s.clip&&s.atom?.startsWith(s.clip+'.')&&REPORT.fields.some(f=>f['原子']===s.atom)){
     keys.M04=s.atom;keys.clip=s.clip;keys.origin=null;
   }
   for(const item of [...frames.slice(0,idx).map(f=>f.s),s]){
     if(!item||item.pov!=='post'||item.clip)continue;
     if(item.page==='M06'&&REPORT.claims.some(c=>c.claim===item.claim))keys.M06=item.claim;
     if(item.page==='W02'&&item.build in route)keys.W02=item.build;
   }
   return keys;
 }
 // 只模拟教学样例中另行签发的一组授权。普通未读到收报时没有这一组。
 function issueGap(v){
   return {actor:'教甲',space:'W',seat:'A',build:'G1',task:'FG-01/A/1/S',at:1512000,
     grant:v,topic:'F1-gap',manifest:v,exam:v,review:v,decision:v,
     fact:'FG01-withdraw@1',context:'FG01-withdraw@1',missing:'missing-receipt@1'};
 }
 const domain=()=>{
   const {cut,asked,watermark,gapTicket,conflict}=mem.proof;
   const sources=new Set(['E08','E06.a','free','road','after','wiki','G2','lesson','scenario']);
   if(mem.m.control!==false)sources.add('control');
   if(mem.m.breach!==false)sources.add('E09.breach');
   if(Trials.pairOk?.())sources.add('compare');
   if(cut!=='prefix')sources.add('prefix');
   else for(const k of ['E06.a','free','road'])sources.delete(k);
   if(cut!=='rule')sources.add('G1');
   if(cut==='rule')sources.add('E06.d');
   if(cut==='review'){
     const r=reviewRights(mem.proof.review);
     if(!r.plan)sources.delete('E06.a');
     if(r.receipt)sources.add('E06.d');
     if(r.arrive)sources.add('arrive');
   }else sources.add('arrive');
   const ok=(...list)=>list.every(x=>sources.has(x));
   if(cut==='receipt'&&!conflict)sources.add('F1-withdraw');
   if(watermark===activeRevision&&gate()&&same(gapTicket,issueGap(watermark))&&ok('F1-withdraw','lesson','prefix'))sources.add('gap-use');
   const canAsk=ok('E06.a','free','road','prefix','G1','F1-withdraw','gap-use');
   return {ok,canAsk,canRead:canAsk&&asked===generation};
 };
 const spots={W:'西坡',F:'渡口',G:'东门',S:'南外路'};
 const historical={
   'E04.first':'冲车抵门','E04.order':'续投下令','E05.destroy':'末车被毁','E07.scout':'西坡观察',
   'E07.free':'护卫或分兵','E07.commit':'渡口派令','E07.block':'渡口控制','E07.receipt':'封路确认',
   'E06.seen':'侦察单位观察','E09.attack':'第二波压门'
 };
 const raw={
   'E06.a:due':['整队交接目标','26:00 · 整队交接的截止点，目标定于 24:48。','E06.a'],
   'E06.a':['交接计划','24:48 定下任务。26:00 整队到达东门内侧，压线有效。','E06.a'],
   'E06.b':['原估时','25:12 的路线表把南外路估为 42 秒，含编队启动，通行保证至截止。此处仅核原话，不据此签发路线规则。','road'],
   'E06.c':['原岗释放','25:12 西坡四骑可调。替班待核。','free'],
   'E06.d':['本席收报','25:12 有效首报送达决策端。消息正文和侦察观察须另核。','E06.d'],
   'E08.order':['下令','25:40 · 先下令。','E08'],
   'E08.accept':['受理','25:40 · 接受回防指令。','E08'],
   'E08.start':['实启','25:40 · 四骑在西坡实际启动。','E08'],
   'E08.arrive':['到齐','26:22 · 东门内侧四骑到齐。','arrive'],
   'E08.sequence':['同刻顺序','25:40 · 下令、受理、实际启动依次登记。','E08'],
   'E09.breach':['破口','26:10 · 东门被突破。','E09.breach']
 };
 // 报告被局部撤证后仅显示按字段复核的独立摘述，不把残留分句拼成完整原句。
 // 时间、对象和条件只取本条 support 指向的原证。没有足够依据的整条关闭。
 const excerpts={
   'F401.1':'24:48 定下换防目标，西坡四骑最晚于 26:00 整队抵达东门内侧。',
   'F401.2':'按换防计划，西坡四骑恰在 26:00 整队抵达东门内侧也算按期。',
   'F402.2':'25:12，玩家一收到仍有效的首报。',
   'F403.3':'按事前估时，西坡四骑走外路不需另做准备。',
   'F403.4':'西坡四骑的警戒岗尚未见可靠替班。',
   'F404.1':'南外路有通行保证，保证仅到交接截止。',
   'F404.2':'按原路线表估计，四骑走南外路含启动共需 42 秒。这里只查原估时。',
   'F404.3':'按换防计划与外路估时，从 26:00 倒推至 25:18。',
   'F404.4':'按换防计划与外路估时，四骑可调且玩家一收到消息后有 6 秒余量可按期出发。',
   'F406.1':'若收报即调四骑走南外路，预计 25:54 抵达东门内侧。',
   'F408.1':'若东门换防优先，可在收到风险信号后按外路时限调动四骑。',
   'F408.2':'若西坡必须持续警戒，应先核实四骑的替班。',
   'F409.2':'25:40，玩家一下达四骑回防令。',
   'F409.3':'四骑回防令于 25:40 受理。',
   'F409.4':'四骑于 25:40 经外路启动。',
   'F409.5':'四骑回防的登记顺序是先下令、再受理、后启动。',
   'F411.1':'四骑于 26:22 抵达东门内侧。',
   'F412.1':'东门于 26:10 被突破。',
   'F412.2':'四骑晚于东门破口 12 秒到达。',
   'F413.1':'四骑比计划交接时刻晚到 22 秒。',
   'F414.1':'四骑从启动到抵达相隔 42 秒。起止时差不能证明走过哪条路。'
 };
 const outlet={
   'F401.1':[],'F401.2':[],'F402.2':[],'F403.3':[],'F403.4':[],
   'F404.1':[],'F404.2':[],'F404.3':originalWindow,'F404.4':originalWindow,
   'F406.1':['G1','prefix'],'F408.1':['G1','prefix'],'F408.2':[],
   'F409.2':[],'F409.3':[],'F409.4':[],'F409.5':[],
   'F411.1':[],'F412.1':[],'F412.2':[],'F413.1':[],'F414.1':[]
 };
 function line(key){
   const row=REPORT.claims.find(c=>c.claim===key),{ok}=domain();
   if(!row||!excerpts[key]||!outlet[key]||!ok(...outlet[key]))return null;
   if(mem.proof.review){
     const r=reviewRights(mem.proof.review);
     if(key==='F411.1'&&(!r.place||mem.proof.review.issue==='words')||
       key==='F412.2'&&!r.breachDiff||key==='F413.1'&&!r.planDiff||
       key==='F406.1'&&!r.plan)return null;
   }
   const atoms=row.support.split(' ');
   return atoms.every(x=>raw[x]&&ok(raw[x][2]))?{excerpt:excerpts[key],atoms}:null;
 }
 function lookup(page,name,ref){
   return btn(name,'proofRoute',{page,ref});
 }
 function atomLink(id){
   return lookup('M04',raw[id][0]+' · '+id,id);
 }
 function facts(ref){
   const {ok}=domain();
   const {links}=mem.proof,id=ref||links.M04,atom=raw[id]||
     (historical[id]?[historical[id],'此处单核这次登记，不用于补齐其他依据。',id==='E07.block'?'control':'after']:null);
   const source=REPORT.fields.find(x=>x['原子']===id.split(':')[0]);
   const locator=id===links.M04?links.origin:null;
   const origin=resolvePin(locator,ok);
   const rebound=origin?Trials.matchReturn(origin):null;
   const trace=rebound&&!rebound.lostMatch?'<section id="pr-origin">'+rows(
     label('本次定位',clock(rebound.at)+' · '+esc(rebound.atom)),
     label('观察点',esc(spots[rebound.spot]||'未指定')),
     label('所选成员',rebound.horse&&rebound.horse!=='0'?'a'+esc(rebound.horse)+' · 首代':'整队 · 首代'),
     label('路线示意',mem.m.mapLost?'连通资料缺失，保留文字事件':'原位置可重查'))+'</section>':'';
   const active=!!(atom&&source&&ok(atom[2]));
   const prompt=(!active&&!origin&&id==='select')?'没有精确的原局来处，请重选记录。':'这项记录当前不可用，请重选可独立核实的记录。';
   const position=locator&&!trace?text('原时间轴定位已停用，以下只查独立原件。','pr-muted'):trace;
   const entry=active?position+text('<strong>'+atom[0]+' · '+id+'</strong>')+text(trace?atom[1].replace(/^\d\d:\d\d · /,''):atom[1])+
     text('赛后 · '+source['证据主体与对象']+' · '+source['原字段及游戏时界'],'pr-muted'):
     text(prompt);
   return entry+
     (active&&id==='E08.arrive'?rows(ok('E06.a')?label('比交接晚',(1582000-deadline)/1000+' 秒'):'',ok('E09.breach')?label('比破口晚',(1582000-1570000)/1000+' 秒'):'')+text('只比较仍可查证的独立记录。不能用起止时差证明走过哪条路。'):'')+
     '<h2>逐点核对</h2>'+bar(...Object.keys(raw).filter(x=>ok(raw[x][2])&&x!==id).map(atomLink))+
     bar(lookup('M06','回查到场原句','F411.1'));
 }
 function citation(ref){
   const key=ref||mem.proof.links.M06,entry=line(key);
   return (entry?text('<strong>报告第 4 章 · '+key+'</strong>')+text('独立摘述 · '+entry.excerpt)+bar(...entry.atoms.map(atomLink)):
     text('旧引文已停用。不能借其他结论继续引用。','pr-warn'))+
     '<h2>仍可独立查证的摘述</h2>'+text('换防片段 · 按本次许可重取')+
     '<div class="pr-claims">'+Object.keys(outlet).filter(id=>id!==key&&line(id)).map(id=>lookup('M06',id+' · '+line(id).excerpt,id)).join('')+'</div>';
 }
 function buildView(ref){
   const key=ref||mem.proof.links.W02,{ok}=domain();
   return (ok(key)?
     text('<strong>'+key+' · 南外路 S</strong>')+rows(label('路程',route[key]+' 个距离单位'),label('四骑同速','每秒 2 个单位'),label('准备为零',duration(key)/1000+' 秒'))+
     text('资料原件 · Recording/'+key+'@1 · layouts.'+key+'.outer_u。耗时按毫秒向上取整。'+(key==='G2'?'这是独立资料，不能代入原局。':'只查资料，不能由此推定本席余量。')):
     text('G1 外路核验值停用。实启和到场时差不能补证。','pr-warn'))+
     bar(...['G1','G2'].filter(k=>k!==key&&ok(k)).map(k=>lookup('W02','独查 '+k+' 资料',k)),ok('road')?atomLink('E06.b'):'')+
     '<details><summary>另查两条近路</summary>'+text('只查独立静态定义。四骑同速每秒 2 个单位且全程畅通时，按毫秒向上取整。')+
     rows(...['G1','G2'].map(k=>label(k+' · 近路',k+'/short_u · 36 个距离单位 · '+Math.ceil(36*1000/2)+' 毫秒')))+
     text('未证明原局近路全程可用，不能据此替代南外路的时限。')+'</details>';
 }
 function compare(){
   const {ok}=domain();
   return (ok('G1','G2','compare')?text('只比规则。两组均假定四骑同速每秒 2 个单位，无准备。')+
     rows(label('G1 外路',duration('G1')/1000+' 秒'),label('G2 外路',duration('G2')/1000+' 秒'),label('另一版多用',(duration('G2')-duration('G1'))/1000+' 秒')):
     text('版本差已停用。当前不足以核对两侧外路。','pr-warn'))+
     bar(...['G1','G2'].filter(k=>ok(k)).map(k=>lookup('W02','独查 '+k+' 资料',k)));
 }
 function gap(){
   const {canRead,canAsk}=domain();
   if(mem.proof.cut!=='receipt')return text('时限讲解暂停。现有依据不能支持这道题。','pr-warn');
   const withdraw=btn('再撤共同前缀','proofPrefix');
   if(!canAsk)return mem.proof.conflict?text('送达和撤回记录冲突。两种判断都暂停。','pr-warn')+withdraw:
     text('当前内容不可用')+bar(btn('重核新题许可','proofReissue'),withdraw);
   const intro=text('原时限讲解已停用。不得根据事后确认补收报。');
   return intro+(canRead?
     text('<strong>算术最迟 '+ms(latest('G1'))+' · 余量未定</strong>')+
     text('交接截止 26:00，减去当前复核的外路 42 秒。缺本席最早有效送达，无法判断当时是否有机会。')+
     '<details><summary>核对新题的依据</summary>'+text('新事实与决策上下文 · FG01-withdraw@1。缺证单 · missing-receipt@1。A 席，G1，截止取证 25:12。新题许可、三项支持和批准件同批有效。')+
     bar(...['E06.a','E06.b','E06.c'].map(atomLink),lookup('W02','独查 G1 资料','G1'))+'</details>':
     text('另有独立许可，只问缺收报时能否算出最迟出发。')+btn('另提缺证题','proofAsk',{},'primary'))+
     bar(withdraw,btn('模拟送达记录冲突','proofConflict'),btn('撤去新题许可','proofRevokeGap'));
 }
 function projection(page){
   if(page==='M07'&&mem.proof.cut==='rule'&&Trials.studyIndependent)return Trials.studyIndependent();
   if(page==='M07'&&canStudyAgain(mem.proof)&&mem.proof.studyEpoch===generation)return Trials.studyWithdrawal();
   const id=s.returnAnchor||mem.proof.links[page];
   switch(page){
     case 'M04':return facts(id);
     case 'M06':return citation(id);
     case 'K02':return gap();
     case 'W02':return buildView(id);
     case 'W03':return compare();
     case 'B02':return text('这份私人试算缺少有效依据。出发建议、分支估算和确认均已停用。','pr-warn')+
       bar(lookup('K02','核对依赖的时限','X03.a'),lookup('M04','另查实际启动','E08.start'));
     default:return text('当前内容不可用');
   }
 }
 function refresh(proof){
   if(proof.pending)return text('已取得新材料。仍需核对读权和证据，重算后方可进入。')+
     text(proof.pending.build==='G2'?'送来的是 G2，不能用来恢复 G1。请退回后另取同域批准。':
       (proof.cut==='rule'?'已另核 G1 外路的独立出处及子规则。':'已另取当前前缀及新送达记录。')+'将核对清单、审核和启用决定，不续用旧答。')+
     bar(proof.pending.build==='G1'?btn('重算并重开原位置','proofRebuild',{},'primary'):'',btn('先不使用','proofCancel'));
   return bar(btn(proof.cut==='rule'?'取得同域规则和新批准':'取得新送达和新批准','proofRenew'),
     proof.cut==='rule'?btn('核对另一构建的规则','proofRenew',{id:'G2'}):'');
 }
 function rebuild(p){
   const receipt=p.pending;
   if(!receipt||receipt.epoch!==generation||receipt.key!==p.cut||p.watermark!==activeRevision||!gate())return;
   const first=Math.max(receipt.free,receipt.delivered);
   if(receipt.build!==original.build||receipt.slot!==original.slot||receipt.watermark!==p.watermark+1||
      !['manifest','exam','review','decision'].every(k=>receipt[k]===receipt.watermark)||
      !Number.isInteger(first)||first>latest(receipt.build))return;
   const page=s.page,ref=s.returnAnchor||p.links[page]||'';
   const via=page==='M04'&&ref===p.links.M04;
   // 只有同域批准、送达、可调与时限重算全部通过，才按新证据重建原计算界。
   const renewed=new Set(['prefix','E06.a','road','free','E06.d',receipt.build]);
   const origin=resolvePin(p.links.origin,(...needs)=>needs.every(k=>renewed.has(k)));
   const opts={M07:{},M06:{ch:ref.charAt(1),sentence:ref.split('.')[0],claim:ref},
     K02:{},W02:{build:ref},W03:{topic:'route'},B02:p.links.race?{race:true,build:'G1',bOpen:'yes'}:{start:1518000,bOpen:'no'}};
   if(page==='M04'){
     if(via&&p.links.clip)opts.M04={clip:p.links.clip,atom:ref};
     else if(via&&origin)opts.M04=Trials.matchReturn(origin);
     else if(!via&&raw[ref]){
       // 查证时另选的原子只重取同一原单。单独的交接截止是时间轴子项。
       opts.M04=ref==='E06.a:due'?Trials.matchReturn({origin:1560,originAtom:ref,originSpot:'G',originHorse:null}):
         {clip:ref.split('.')[0],atom:ref};
     }else opts.M04={lostMatch:true};
   }else if(origin&&['K02','W02','W03','B02'].includes(page)){
     const target=Trials.matchReturn(origin);
     if(!target?.lostMatch)Object.assign(opts[page],origin);
   }
   const lost=page==='M04'&&(!opts.M04||opts.M04.lostMatch);
   activeRevision=receipt.watermark;
   resetScope('proof',page,{proofRenewed:true},lost?{lostMatch:true}:opts[page]);
   if(!lost&&page==='M04'&&opts.M04.focusId)reveal($id(opts.M04.focusId));
   say(lost?'原事件无法精确恢复，请重新选择。':'已按新许可、同域规则和凭据重算。旧草稿未恢复。');
 }
 // 同一局的不同读者。时限题不读取观察；赛后仅取各项获准的范围。
 const rights={planDiff:'交接比较',breachDiff:'破口比较',seen:'原观察',arrival:'到场',plan:'交接计划',receipt:'唯一送达',place:'到场地点'};
 const arrivalTicket=()=>({key:'proof-arrival',build:'G1',slot:'A',task:'FG-01/A/1',field:'E08/arrival',team:['a9','a10','a11','a12'],place:'G/inside',at:1582000});
 const mistakes={
   ford:['原件误标渡口',{place:'F'}],outside:['原件误标门外',{place:'G/outside'}],
   gate:['原件只写东门',{place:'G'}],task:['原件换任务',{task:'FG-01/A/2'}],
   team:['原件少一骑',{team:['a9','a10','a11']}],time:['原件晚一毫秒',{at:1582001}],
   slot:['原件换席',{slot:'B'}],build:['原件换构建',{build:'G2'}],words:['讲解误写渡口',null]
 };
 const intact=r=>same(r.ticket,arrivalTicket());
 function reviewRights(r){
   const enabled=id=>!r.off[id];
   const arrive=enabled('arrival')&&intact(r),place=arrive&&enabled('place');
   const plan=enabled('plan'),receipt=enabled('receipt'),seen=enabled('seen');
   const planDiff=arrive&&plan&&enabled('planDiff');
   const breachDiff=arrive&&mem.m.breach!==false&&enabled('breachDiff');
   return {arrive,place,plan,receipt,seen,planDiff,breachDiff};
 }
 function reviewActual(r,timesOnly){
   const {arrive,place,plan,planDiff,breachDiff}=reviewRights(r);
   const t=arrive?r.ticket.at:null;
   if(timesOnly&&!arrive)return text('四项登记缺件，整份时点回执已暂停。可从原局另查独立实启。','pr-warn');
   if(timesOnly)return text('赛后时点 · review-E08 · FG-01/A/1 · 游戏毫秒。')+
     rows(label('下令','E08.order · 25:40 · 1540000'),label('受理','E08.accept · 25:40 · 1540000'),
       label('实启','E08.start · 25:40 · 1540000'),label('到齐','E08.arrive · '+ms(t)+' · '+t));
   const spot=mem.proof.links.origin?.originSpot;
   return rows(label('原计划',plan?'C1.plan · E06.a · 26:00 在东门内侧整队交接。':'当前不可用'),
     label('实际启动','E08.start · 25:40 实启 · 西坡'),
     label('到场',arrive?'E08.arrive · '+ms(t)+(place?' · 东门内侧 G/inside':' · 未取地点'):'当前不可用'),
     planDiff?label('与计划比较','晚交接 '+(t-deadline)/1000+' 秒 · F413.1'):'',
     breachDiff?label('与破口比较','晚破口 '+(t-1570000)/1000+' 秒 · F412.2'):'',
     arrive?label('起止两端','实隔 '+(t-1540000)/1000+' 秒'):'',
     spot?label('原观察点',esc(spots[spot]||spot)+' · 仅为手选场景'):'')+
     (place?text('C3.arrival → proof-arrival → E08/arrival。已核 FG-01/A/1、首代 a9～a12 与游戏时钟。','pr-muted'):'')+
     text('选南外路另据 C2.move，行军未中断另据 E08.journey。手选渡口和两端时差都不能说明是否经过渡口。','pr-muted');
 }
 function reviewPane(page,ref,p){
   const r=p.review,{arrive,plan,receipt,seen}=reviewRights(r);
   if(ref==='actual')return reviewActual(r,true);
   if(ref==='audit')return text('首报审计 · W/F1/receipt-audit/1')+
     rows(label('侦察观察',seen?'E06.seen · 25:10':'当前不可用'),label('有效首报',receipt?'E06.d/receipt · 25:12':'当前不可用'))+
     (seen&&receipt?text('同一信号、同版同钟，先观察后送达。时龄 '+(1512000-1510000)+' 毫秒。'):text('时龄停用。另一端不能补证。','pr-warn'));
   if(page==='M07')return Trials.studyIndependent?.({arrival:arrive})||text('当前内容不可用');
   if(page==='M04'&&(!ref||ref==='review'||ref==='E08.arrive'))return reviewActual(r,false);
   if(page==='K02'||page==='B02'){
     if(!plan||!receipt)return text('原时限讲解暂停，依赖的试算和确认均已停用。','pr-warn');
     const goal=1488000,delivery=1512000,free=1512000,routeKnown=1512000,routeReady=1512000;
     const first=Math.max(goal,delivery,free,routeKnown,routeReady);
     return text('本人时限 · W/F1/time/1')+
       text('E06.a 交接 26:00 含等，E06.b 外路 42 秒，E06.c 全队可调，E06.d/receipt 有效送达。25:12 首次可动。')+
       text('<strong>最迟 '+ms(latest('G1'))+' · 余 '+(latest('G1')-first)/1000+' 秒</strong>')+
       (page==='B02'?text('按原条件整队立即动身，预计 '+ms(first+duration('G1'))+' 抵达。未核替班，不给离岗承诺。'):'');
   }
   return projection(page);
 }
 function reviewCard(p){
   const r=p.review,view=s.returnAnchor,page=s.page;
   const current=view==='actual'?'仅查四个时点':view==='audit'?'查首报时龄':'';
   const status=r.issue?(r.issue==='words'?'讲解错句已隔离。暂停 F411.1 及其索引和教学引用，独立原证另查。':
     '到场原件已隔离。停止到场、两项比较、行军间隔和相关研究回执。独立实启及交接计划另查。'):'';
   const review=r.issue?text(status,'pr-warn')+
     (r.phase==='sent'?text('S04 · 已受理。按第 66 项读账核对原行、引用、预览和投递去向。')+btn('核准更正','proofApprove'):
       r.phase==='checked'?text('S04 · 更正已核准。待按当前许可重签，暂不开放原结果。')+btn('重签并重算','proofReissueReview'):
       btn('送交复核','proofEscalate')):'';
   const nav={...scope,M07:'独查研究记录'};
   const entries=Object.entries(nav).map(([key,title])=>{
     const ref=key==='M04'?'review':key==='M06'?'F411.1':p.links[key];
     return key===page&&view===ref?'<strong>'+title+'</strong>':lookup(key,title,ref);
   });
   return (current?'<h2>'+current+'</h2>':'')+
     '<section class="pr-sheet" id="pr-evidence">'+reviewPane(page,view,p)+'</section>'+
     review+(r.fixed?text('已按新修订重签。只开放当前仍有权的材料。','pr-muted'):'')+
     '<h2>另查一项</h2>'+bar(...entries,
       view!=='actual'?lookup('M04','仅查四个时点','actual'):'',
       view!=='audit'?lookup('M04','查首报时龄','audit'):'',idx?btn('上一步','back'):'')+
     '<hr><h2>模拟变更</h2>'+text('改变资料范围会关闭旧的查阅记录。恢复一项时重新核验该项。','pr-muted')+
     bar(...Object.entries(rights).map(([id,name])=>btn((r.off[id]?'恢复':'撤')+name,'proofRight',{id})))+
     (r.issue?'':bar(...Object.entries(mistakes).map(([id,[name]])=>btn(name,'proofMistake',{id}))))+
     (r.issue||Object.values(r.off).some(Boolean)?text('先解决错件并恢复各项许可，再重开原位置。','pr-muted'):btn('重验并返回原位置','proofEndReview'));
 }
 const canStudyAgain=p=>p.cut==='receipt'&&gate()&&!mem.hide5&&!p.conflict&&p.watermark===activeRevision&&!!Trials.studyWithdrawal;
 function reviewAct(a,d,p){
   const r=p.review;
   if(a==='proofRoute'){
     if(scope[d.page]||d.page==='M07')routeTo(d.page,{returnAnchor:d.ref});
     return;
   }
   if(a==='proofRight'&&Object.hasOwn(rights,d.id))r.off[d.id]=!r.off[d.id];
   else if(a==='proofMistake'&&!r.issue&&Object.hasOwn(mistakes,d.id)){
     r.ticket={...arrivalTicket(),...mistakes[d.id][1]};
     r.issue=d.id;r.phase='open';delete r.fixed;
   }else if(a==='proofEscalate'&&r.phase==='open')r.phase='sent';
   else if(a==='proofApprove'&&r.phase==='sent')r.phase='checked';
   else if(a==='proofReissueReview'&&r.phase==='checked'&&r.issue){
     if(r.issue!=='words')r.ticket=arrivalTicket();
     delete r.issue;delete r.phase;
     r.fixed=true;p.watermark=++activeRevision;
   }else if(a==='proofEndReview'&&!r.issue&&!Object.values(r.off).some(Boolean)){
     const v=p.watermark+1;
     p.pending={key:p.cut,epoch:generation,build:'G1',slot:'A',watermark:v,
       manifest:v,exam:v,review:v,decision:v,free:1512000,delivered:1512000};
     s.page=p.home;s.returnAnchor=p.links[p.home];
     rebuild(p);return;
   }else return;
   resetScope('proof',s.page,{proof:p},{returnAnchor:s.returnAnchor});
 }
 function render(){
   if(!mem.proof||mem.blocked)return false;
   const {cut,links}=mem.proof,page=s.page,closed=cut==='closed';
   const title=closed?'当前内容不可用':(page==='M07'?'独立研究记录':scope[page])||'当前内容不可用';
   const chosen=s.returnAnchor||links?.[page];
   const nav=closed?'':'<nav aria-label="重查原定位" class="bar">'+Object.keys(scope)
     .map(k=>k===page&&chosen===links[k]?'<strong aria-current="page">'+scope[k]+'</strong>':lookup(k,scope[k],links[k])).join('')+'</nav>';
   document.title=title+' · 帝国学院';
   document.body.classList.add('day');
   app.innerHTML='<main class="frame light pr-page" id="main" tabindex="-1"><div class="pr-sheet">'+
     (closed?'':text('双汊渡口 · 教学局 FG-01 · 赛后独立查证','pr-muted'))+
     '<h1 tabindex="-1" id="pr-title">'+title+'</h1>'+
     (closed?btn('重新核验身份','proofFresh'):cut==='review'?reviewCard(mem.proof):
       projection(page)+'<hr><h2>返回原定位</h2>'+nav+
       (idx?bar(btn('上一步','back')):'')+
       (cut==='rule'&&page!=='M07'&&Trials.studyIndependent?bar(btn('独查研究记录','proofResearch')):'')+
       (page!=='M07'&&canStudyAgain(mem.proof)?btn('另取研究许可','proofStudy'):'')+
       '<hr><h2>补齐凭据</h2>'+refresh(mem.proof))+
     '</div></main>';
   scrollTo(0,0);reveal($id('pr-title'));
   return true;
 }
 // 合成服务按批交回。用户可以在第一批尚未交回时变参，两次均另设截止后畅通。
 // 教甲在教学 W 的这一个题目，原始已确认为 25:18。受理只写入最后一次确认的毫秒值。
 // 换域由 shell 按人、空间保管该事实，旧代的在查项、失败项和迟回都不能作为回执。
 const accepted=()=>mem.acceptedStart??1518000;
 const hasDispatch=()=>gate()&&!mem.proof&&(live(mem.dispatch)||Number.isInteger(mem.acceptedStart));
 const freshSlot=(name,t)=>({ticket:{...packet(++serial,name,t,'FG-01/A/1/S'),revision:activeRevision},state:'wait'});
 function live(d){
   return d&&gate()&&!mem.proof&&d.revision===activeRevision&&d.epoch===generation&&d.build==='G1'&&d.snapshot==='G1/F1/T1/V1/R1';
 }
 function accept(d,reply,status='ok'){
   if(!live(d)||!reply||reply.condition!==d.start||reply.grant!==generation||
     !same(d[reply.slot]?.ticket,reply)||d[reply.slot].state!=='wait')return false;
   const slot=d[reply.slot];
   slot.state=status;
   if(status==='ok')slot.value=reply.slot==='time'?reply.condition+duration(d.build)-deadline:duration(d.build);
   return true;
 }
 function request(d,t){
   d.late=[d.time,d.proof].filter(x=>x?.state==='wait').map(x=>copy(x.ticket));
   d.start=t;
   d.time=freshSlot('time',t);d.proof=freshSlot('proof',t);
   d.note='正在分别核对时限和依据。';
 }
 function approved(d={epoch:generation,build:'G1',snapshot:'G1/F1/T1/V1/R1',revision:activeRevision}){
   request(d,accepted());d.late=[];
   accept(d,d.time.ticket);accept(d,d.proof.ticket);
   d.note='已按当前许可重验。';
   return d;
 }
 function currentRead(){
   if(!live(mem.dispatch))mem.dispatch=approved();
   return mem.dispatch;
 }
 const complete=d=>live(d)&&d.time.state==='ok'&&d.proof.state==='ok';
 function nextResponse(d,fail){
   if(!live(d))return;
   for(const key of ['time','proof'])accept(d,d[key].ticket,key===fail?'timeout':'ok');
   d.note=fail?'仅一项未完成。可以单独重试。':'两项已核对。';
 }
 function progress(d,readonly=false){
   function result(key,name){
     const part=d[key],waiting=part.state==='wait',missing=part.state==='timeout';
     const value=key==='proof'?'G1 南外路 · 84 ÷ 2 = '+part.value/1000+' 秒。无准备，按毫秒向上取整。':
       (part.value===0?'恰到':part.value%1000?'超 '+part.value+' 毫秒':'超 '+part.value/1000+' 秒')+
       ' · 条件到达 '+ms(deadline+part.value);
     return '<div class="pr-result" aria-busy="'+waiting+'"><h3>'+name+'</h3>'+
       text(waiting?'正在核验…':missing?'加载失败 · 已超时':value,missing?'pr-warn':'')+
       (missing?btn('只重试'+name,'proofRetry',{id:key,from:readonly?'desk':'room'}):'')+'</div>';
   }
   return text('拟启 '+ms(d.start)+' · G1 · 另设期限后仍畅通')+
     '<div class="pr-pair">'+result('time','时限')+result('proof','依据详情')+'</div>'+
     text(d.note,'pr-muted')+text('最近已确认 '+ms(accepted())+'。已受理的选择仅在本窗口保留。');
 }
 function dispatch(){
   if(!gate()||mem.proof)return '';
   if(!s.race)return btn('分步核对试算','proofRace');
   const d=currentRead();
   const busy=d.time.state==='wait'||d.proof.state==='wait';
   return '<section class="pr-page pr-sheet"><h1>核对出发条件</h1>'+
     text('双汊渡口 · 私人试算。先选拟启，再接收本次结果。等候中也能改拟启。')+
     bar(btn('试 25:18.001','proofSubmit',{id:1518001}),btn('试 25:22','proofSubmit',{id:1522000}))+
     '<section id="pr-status" tabindex="-1" class="pr-sheet">'+progress(d)+'</section>'+
     (busy?'<h2>接收本次回复</h2>'+text('合成演练可指定哪一项超时。','pr-muted')+
       bar(btn('两项都到','proofReceive'),btn('依据详情超时','proofReceive',{id:'proof'}),btn('时限超时','proofReceive',{id:'time'})):'')+
     (d.late.length?btn('接收上次迟回','proofLate'):'')+
     bar((complete(d)&&d.start!==accepted()?btn('确认本次试算','proofConfirm',{},'primary'):'<button type="button" disabled>确认本次试算</button>'),
       btn('撤销试改','proofUndo'),btn('查看受理记录','proofReceipt'))+
     jump('查看已确认的分支','B02',{start:accepted(),build:'G1',bOpen:'yes'})+'</section>';
 }
 const open=()=>{
   if(gate()&&!mem.proof)panel('核对凭据',
     text('渡口换防 · 合成演练。可以重查书签，或观察凭据改变后还能依据什么作判断。')+
     bar(btn('核对渡口书签','proofBookmark'),btn('分步核对试算','proofRace'),btn('查到场与首报','proofReview'))+
     '<hr><h3>模拟来源撤回</h3>'+text('本次会关闭旧讲解并清除临时编辑，独立获准的材料可以重新取用。')+
     bar(btn('撤回本席收报','proofCut',{id:'receipt'}),btn('撤回 G1 外路规则','proofCut',{id:'rule'})));
 };
 function act(a,d,el,e){
   if(Trials.ecAct?.(a,d,el,e))return true;
   if(!a?.startsWith('proof'))return false;
   if(!gate()){if(a==='proofOpen')svDenied();return true;}
   const p=mem.proof,r=mem.dispatch;
   if(p){
     if(p.cut==='closed'){
       if(a==='proofFresh')resetScope('proof','M01',{proofRenewed:true});
       return true;
     }
     if(p.cut==='review'){reviewAct(a,d,p);return true;}
     switch(a){
     case 'proofStudy':
       if(canStudyAgain(p)){p.studyEpoch=generation;routeTo('M07');}
       return true;
     case 'proofRoute':
       if(scope[d.page])routeTo(d.page,{returnAnchor:d.ref});
       return true;
     case 'proofResearch':if(p.cut==='rule'&&Trials.studyIndependent)routeTo('M07');return true;
     case 'proofPrefix':cut('prefix');return true;
     case 'proofConflict':p.conflict=true;delete p.asked;delete p.pending;break;
     case 'proofRevokeGap':delete p.gapTicket;delete p.asked;break;
     case 'proofReissue':if(!p.conflict&&p.cut==='receipt')p.gapTicket=issueGap(p.watermark);break;
     case 'proofAsk':if(domain().canAsk)p.asked=generation;break;
     case 'proofRenew':{
       const v=p.watermark+1;
       p.pending={key:p.cut,epoch:generation,build:d.id||'G1',slot:'A',watermark:v,
         manifest:v,exam:v,review:v,decision:v,free:1512000,delivered:1512000};break;
     }
     case 'proofCancel':delete p.pending;break;
     case 'proofRebuild':rebuild(p);return true;
     default:return true;
     }
     paint();return true;
   }
   switch(a){
   case 'proofOpen':open();return true;
   case 'proofReview':{
     const links=siteLinks(),home=scope[s.page]?s.page:'M04';
     const review={ticket:arrivalTicket(),off:{}};
     resetScope('proof','M04',{proof:{cut:'review',watermark:activeRevision,links,home,review}},{returnAnchor:'review'});return true;
   }
   case 'proofBookmark':bookmark();return true;
   case 'proofRead':
   case 'proofResolve':resolve($id('pr-change').value,$id('pr-guard').value);return true;
   case 'proofOutdated':resolve('facts',$id('pr-guard').value);return true;
   case 'proofHistory':arrive();return true;
   case 'proofCurrent':routeTo('M01');return true;
   case 'proofDisable':disable();return true;
   case 'proofCut':cut(d.id);return true;
   case 'proofRace':
     go('B02',{race:true,build:'G1',bOpen:'yes'});return true;
   case 'proofReceipt':
     if(live(r))panel('受理记录',progress(approved(),true));
     return true;
   case 'proofProgress':
     if(hasDispatch())panel('试算进度',progress(currentRead(),true));
     return true;
   }
   if(!live(r))return true;
   switch(a){
   case 'proofSubmit':request(r,+d.id);break;
   case 'proofReceive':nextResponse(r,d.id);break;
   case 'proofLate':
     for(const reply of r.late)accept(r,reply);
     r.late=[];
     r.note='上次回复已丢弃，仍按本次拟启核对。';
     break;
   case 'proofRetry':
     if(r[d.id]?.state!=='timeout')return true;
     r[d.id]=freshSlot(d.id,r.start);accept(r,r[d.id].ticket);
     r.note='仅重取'+(d.id==='time'?'时限':'依据详情')+'，其余结果未改。';
     if(d.from==='desk'){
       patch({},r.note,s.race?'pr-status':'');
       panel('试算进度',progress(r,true));
       return true;
     }
     break;
   case 'proofUndo':approved(r);r.note='试改已撤销。已受理的记录仍有效。';break;
   case 'proofConfirm':
     if(complete(r)&&accepted()!==r.start){mem.acceptedStart=r.start;r.note='本次试算已受理。'}
     break;
   default:return false;
   }
   patch({},r.note,'pr-status');return true;
 }
 Object.assign(Trials,{render,dispatch,hasDispatch,act,open,bar:()=>mem.proofRenewed&&gate()?text('新许可 · 仅重新选取有效材料。','pr-muted'):''});
})();
