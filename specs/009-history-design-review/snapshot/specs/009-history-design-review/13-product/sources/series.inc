 // SER-3 赛务题和单挑手建题分域。仅本窗口保存，独立于渡口存档。
 const bsSeats={甲:'甲 · 左侧',乙:'乙 · 队长',丙:'丙 · 右侧'};
 const bsPreset=(s={})=>svPersonal()?jump('重开渡口预存分支','B02',{build:'G1',bPreset:'fixed',origin:null,...(s.branch==='saved'?{bFromWest:true}:{})}):'';
 const bsDenied=()=>ribbon('战情室 · 资料范围','当前内容不可用','可另开独立练习，手建单挑起点。',jump('回个人练习','B01',{origin:null}));
 const bsSchedule=(name='回查系列',slot=1)=>jump(name,'M02',{study:'SER-3',slot,seat:'乙',origin:null});
 const bsTeam=()=>jump('核对三人占用','B03',{mode:'series',origin:null,btEpoch:bsJointEpoch()});
 const bsToStudy=()=>jump('逐项核样本','M07',{study:'SER-3',slot:s.slot||1,seat:'乙',origin:null});
 const bsRules=()=>btn('查赛制出处','svRead',{id:'B'});
 const bsMsg=(label,text,warn=false)=>'<div class="b-result'+(warn?' warn':'')+'"><strong>'+label+'</strong>'+text+'</div>';
 const bsMore=(title,body)=>'<details class="bs-more"><summary>'+title+'</summary><div class="stack">'+body+'</div></details>';
 function personal(){
  // S02 预存支直达单独的原件。预置示例号与私人分支的保存修订分别核对。
  if(s.branch!=null){
   if(!svTaskPersonal()||s.branch!=='saved'||s.plan!=null||s.build!=='G1')return bsDenied();
   return ribbon('教学 W　/　A 席　·　FG-01　/　独立预置版 1','本人预存分支','渡口回援 · 单挑 G1。拟启是试算，未关联备战计划。')+
    grid(panel('核对已存位置',bsMsg('拟启 25:22','西坡 2 倍 · 仅恢复阅读镜头。')+bar(bsPreset(s))),
     panel('保存依据',lines([['本人分支','west@3'],['起点','ferry@1 · n0@1'],['已存节点','n1@1 · 拟启 1522000 毫秒']])+'<p>西坡镜头不代表到场位置。进入试算后可查路线依据。</p>'));
  }
  const mode=s.press||'unclear',time=Number(s.recover||1),room=6-3-1-time;
  const title=mode==='home'?'停追，先保本地采集':mode==='clear'&&room>=0?'沿一路试探，不加第二线':mode==='clear'?'错峰观察，暂不追击':'先守生产，回程补看一次';
  const plan=mode==='home'?'家中受压，转到已核的备用木点。没有替代就收回外队。':mode==='clear'?(room>=0?'家中稳定，外露目标可安全接近。只投入第一批，遇封口即回。':'恢复时间超窗。保留一路，等下个空档再核目标。'):'家中稳定，前侧尚未查明。在下一次分配食物前决定是否继续。';
  return cover('1 对 1　/　开放图　/　陌生对手　·　预案示意',title,plan,false,mode==='home'?1:mode==='clear'&&room>=0?2:0)+
   grid(panel('我的任务',bar(btn('手建局面','bsManual',{},'primary'),svPersonal()?jump('选择来访队','B01',{mode:'series',seat:'乙',origin:null}):'')+
   (s.bsManual?bsManual():'')+choices('改变现场信号','press',{unclear:'没看清',clear:'可安全接近',home:'本家受压'},mode)+
   path([['先查两处木点','按已练的马厩开局走，留够房屋、马厩和接续生产的木料。先查本家替代采集点。'],
   [title,plan],['下次分配食物前复核','看不清、对方封口或需要两处同时操作就收回外队。保村民生产，留升级预算。']])+
   bar(jump('核两线投入','B02',{mode:'solo',origin:null}),jump('另试渡口回援','B02',{build:'G1',origin:null})))+
   '<p class="muted">个人练习 · 无同难度本人记录，时间只作假设。'+btn('查计划依据','bSource',{id:'one'},'quiet')+'</p>',
   panel('能插入一次观察吗',choices('恢复主线耗时','recover',{1:'1 秒',3:'3 秒'},time)+
   bsMsg(room<0?'缺 1 秒':'余 1 秒','窗口 6 秒 − 操作 3 秒 − 切换 1 秒 − 恢复 '+time+' 秒',room<0)+
   '<div>'+(room<0?'改为错峰，目标是否仍有效要重新检查。':'只核操作负荷，家中和目标条件仍要成立。')+'</div>')+bsPreset()+saves());
 }
 function bsManual(){
  return '<div class="bs-form stack"><h3>手建局面 · 独立单挑</h3><div>G1 教学规则 · 游戏 0 毫秒。本人控左席，对手未知。只查两项生产能否并行，单槽立即释放。</div>'+
   choices('本人木料','bsWood',{100:'100 木',110:'110 木'},s.bsWood||100)+choices('已用人口','bsPop',{8:'8 / 10',9:'9 / 10'},s.bsPop||9)+
   bar(btn('带入两线试算','bsTry',{},'primary'),btn('收起手建','bsFold'))+'</div>';
 }
 const bsVisits=()=>Trials.visiting?.()||{frozen:false,rows:[],rev:0};
 function bsProfile(v){
  const ok=v.frozen&&['3/4','2/3'].includes(v.rate);
  return panel('来访队 · 首次前压',(ok?
   bsMsg(v.rate+' 次同侧合流','样本版 '+v.rev+' · 两个系列，限有两路可选时。另一侧已有目标时，曾有一次转向。')+
   '<p>只见一股先保生产。合流次数不能预测本局走向。'+(v.rate==='2/3'?'撤去一局后，已重新核准余集。':'近七局中阵容、位置各不合一局，首次画面缺一局。')+'</p>':
   bsMsg('只用己方条件案','未取得可用的同版样本。先保家，确认自己能接应再转向。',true))+bsToStudy());
 }
 function preSeries(){
  if(!svPersonal())return bsDenied();
  if(s.plan!=null&&(s.plan!=='P@1'||s.branch!=null||!svTaskPersonal()))return bsDenied();
  if(s.bsMap==='arena'&&bsReviewOnly())return bsReturnForReview();
  if(s.bsMap==='arena')return ribbon('SER-3@1　/　SET@1　·　第二局竞技场','原卡和局间复述','查左出口、看中区、守右路。只争一处。')+
   grid(panel('本人任务',choices('对照版本','bsCompare',{one:'赛前 P@1',two:'修订 P@2'},s.bsCompare||'one')+
    (s.bsCompare==='two'?'<div>条件演练 · '+(bsJointFrozen()?'已冻结':'不作正式承诺')+'</div>'+bsSeat(s.bsRole||'乙'):'<p>原版按乙发令接应。另一侧守本地。无法接续生产，停止追加。</p>')),
    panel('另行核准',bar(jump('演练复述时机','B02',{mode:'series',origin:null}),bsTeam(),jump('看局间变化','B04',{mode:'series',origin:null}))));
  const side=s.side||'right',left=side==='left',both=side==='both',swap=s.pick==='early',who=s.seat||'乙',dest=left?'左':'右';
  const v=bsVisits(),draft=mem.b.bsDraft;
  const stamp=v.frozen?'v'+v.rev+':'+v.rate:'own',live=draft&&draft.stamp===stamp;
  const saved=live&&s.bsOpened===draft.n,preview=s.bsPreview===stamp;
  const target=both?'赶不上就各保家':'乙接'+dest+'，另一路先保家';
  const call=both?'两路都赶不上，乙回复「都撤」。':left?'甲没替代、丙可换。两路都来得及，先左。':'甲可换、丙没替代。两路都来得及，先右。';
  const tasks={甲:'单靶场接续生产，先查主金与替代点。只见一股继续查，见第二股才报「左双」并报能否改采。',乙:'马厩开局留改线预算。先看能否赶到，再看有无替代，条件相同先左。',丙:'查侧面通路与备用木点。只见一股继续查，见第二股才报「右双」并报能否改采。'};
  const answer=who==='乙'?call:((who==='甲')===left&&!both)?'收到「接'+dest+'」且仍能接应才留在集合口，未确认就撤回。':both?'撤回护采集，不等乙。':'撤回生产区，转至已确认的替代点，不能等乙。';
  const versions=Object.entries(squads).map(([k,label])=>[k,swap?label.replace('不列颠','意大利').replace(/^意大利(?=、立陶宛)/,'不列颠'):label]);
  const roster=versions[0][1].split('、')[Object.keys(bsSeats).indexOf(who)];
  const summary=cover('SER-3@1　/　SET@1　·　赛前计划 P@1　/　首图阿拉伯 · 分线示意',target,call,true,both?0:left?1:2);
  return summary+grid(panel('首图 · 三人只合一路',
    (s.plan==='P@1'?'<div>教学 W · 原席乙负责机动 · 首图赛前 0 比 0，余 9 个文明。切席试读不改原计划。</div>':'')+
    '<p class="muted">本队 · 来访队 · 局位 '+(s.slot||1)+' 进入，回看首图。资料截至开赛前，按已核赛前许可演练。'+(saved?'本窗口草案 '+draft.n:'')+'</p>'+
    choices('按席位读卡','seat',bsSeats,who)+
    choices('同时求援','side',{right:'右路没替代',left:'左路没替代',both:'两路来不及'},side)+
    path([[who+' · '+roster,tasks[who]],['听到求援后',answer],['何时停止','乙改派前先取消并获原侧复述。来不及则都撤。下一轮投入前仍未确认，各自保家。固定三人，无场外替补。']])+
    (v.frozen?'<p>反例提醒 · 来访队曾转去另一侧，只见一股不要等援。</p>':'')+
    bar(jump('看局间变化','B04',{mode:'series',origin:null},'primary'),bsSchedule('回查比分和禁选',s.slot||1),jump('对照竞技场原卡','B01',{mode:'series',bsMap:'arena',origin:null})))+
    panel('三局两胜 · 试排不计出场',
     choices('甲的首图文明','pick',{hold:'不列颠',early:'意大利'},swap?'early':'hold')+
     lines(versions)+bar(btn('检查并生成预案','bsPrepare',{},'primary'))+
     (preview?bsMsg('首图合法 · 后两图都能排满',swap?'甲在四湖要补练不列颠，多一个未练岗。':'保留意大利给四湖，维持三图已练分工。',swap)+
      '<p>主线 · '+target+'。备用 · 各守生产区，放弃合流。乙只有一支机动队，排除双接。试排不改 P@1 或正式消耗。</p>'+btn('保存草案','bsSave'):'')+
     (live?btn('重开赛前草案','bsOpen'):draft?'<p>样本已变，请重查后另存。</p>':'')+
     '<small>仅本窗口，另存会更新本题草案。刷新或撤权即清除。</small>'),
    bsProfile(v)+panel('赛制和占用',
     '<p>三人固定，禁输送。首局败方主场第二局，打平才开另一图。开局共同揭晓，暗选不参考对方答案。</p>'+
     bar(bsRules(),jump('核构建与路线','W03',{build:'G1',topic:'route',project:'SER-3',origin:null}),
     jump('演练复述时机','B02',{mode:'series',origin:null}),bsTeam())+
     bsMore('禁选与个人练习','<p>我方禁海岛，对方禁游牧。我方取竞技场，客方得四湖。各自交十文明，互划一个。客方划本方蒙古，我方划客方立陶宛。本方立陶宛仍可选。</p>'+
      bar(jump('改练陌生对手','B01',{origin:null}),jump('单挑核两线','B02',{mode:'solo',origin:null}))))+bsPreset());
 }
 // 同一版只取本人前缀，切换乙接收条件时，甲与丙页面不受影响。
 const bsDuties={
  甲:['查左出口','听见本轮「接左」才回「左收到」。回过仍守左，不出门，不等乙。没听到或来不及回也守左。'],
  乙:['先看中区','决定前亲自收到本轮复述，还要能独立行动，才接这一侧。缺项、过点、撤令或失去退路就保家。不能指望两侧出门。'],
  丙:['守右侧通路','听见「接左」也守右，不等乙。若接右，本人听见才回「右收到」，仍守右。']
 };
 function bsSeat(who){
  return '<div class="bs-seat">'+choices('本人卡','bsRole',bsSeats,who)+path([[who+' · '+bsDuties[who][0],bsDuties[who][1]]])+'</div>';
 }
 function bsDrill(){
  if(!svPersonal())return bsDenied();
  if(bsReviewOnly())return bsReturnForReview();
  const who=s.bsRole||'乙',msg=s.bsMsg||'ok',budget=s.bsBudget||'ok';
  if(s.bsEdit){
   const controls=who==='乙'?choices('本轮 · 乙的回话记录','bsMsg',{ok:'711999 实收',late:'712001 才收',empty:'判断前未收',same:'同刻无序',first:'同刻先收',last:'同刻先定',old:'只收上轮',wrong:'侧别错误',gone:'实收缺证'},msg)+
     choices('乙的独立条件','bsBudget',{ok:'条件齐全',late:'行进多 1 毫秒',blocked:'退路断开',cancel:'原令取消'},budget):
     who==='甲'?choices('本人记录','bsSent',{sent:'听到并已发',silent:'听到未回',none:'本轮没听见'},s.bsSent||'sent'):
     choices('本人记录','bsHeard',{yes:'听见接左',no:'未听见'},s.bsHeard||'yes');
   return ribbon('局间演练 · 已另核对照许可','给'+who+'换一组条件','游戏判断点 712000 毫秒。只改本次练习，赛务和本人签字不变。')+
    panel('对照条件',controls+btn('回本人视角','bsEdit',{},'primary'));
  }
  const arrival=712000+2000+(budget==='late'?36001:36000);
  const send=who==='甲',ready=(msg==='ok'||msg==='first')&&budget==='ok';
  const drill=who==='乙'?lines([['本人所知',({ok:'711999 收到本轮左侧回复。',first:'712000 先收到，再决定。',same:'712000 同刻，先后未证。',gone:'无可核依据。',wrong:'只有另一侧回复。',old:'只有上轮回复。'})[msg]||'决定前未收到本轮有效回复。']])+bsMsg(ready?'可独立接左':'本轮保家',ready?'只接一侧，不靠甲让位、出门或输送。':msg==='gone'||msg==='same'?'实收先后待核，演练不冒险。':!['ok','first'].includes(msg)?'本轮决定前没有有效回话。不能推定对方漏回，迟到消息不重启本轮。':budget==='blocked'?'退路不通，停止接应。':budget==='cancel'?'旧回话不能恢复已撤令的行动。':'独自行进会超过时限。',!ready)+
    lines([['独行试算','712000 决定 ＋ 2000 改令 ＋ '+(arrival-714000)+' 行进 ＝ '+arrival+' 毫秒，最晚 750000。'],['另核','本人预算、反应、本家安全与占用无冲突。决定时刻不当作实启。']]):
    send?bsMsg('守左，不等乙',s.bsSent==='none'?'没有听到本轮接左。':s.bsSent==='silent'?'听到了，未及时回话。':'710000 听到，711000 已发「左收到」。没有送达回证。'):
    bsMsg('守右，不等乙',s.bsHeard==='no'?'本轮没有听见口令。':'只听见接左。');
  return ribbon('第二局 · 竞技场　/　局间演练','回了话，谁能出门？','判断点为游戏 712000 毫秒。同刻要核先后。只按本人听到或发出的消息决定。')+
   grid(panel('换席演练',bsSeat(who)+drill+bar(btn('换一组练习条件','bsEdit'))),panel('独立试算','切换题设不会变更比分或本人确认。开赛停止辅助。'+bar(bsTeam(),jump('查看局间卡','B04',{mode:'series',origin:null}))));
 }
 // 同一工作区重入时只带回当前赛务链、已提交决定及仍未解除的否决。
 // 草案试排、材料快照、预览、席位切换和历史定位不随之回填。
 Trials.seriesCapture=()=>{
  const b=mem.b,kept={};
  for(const k of ['series','bsReplay','bsClock','bsNoBase','bsUnfit','bsNeedsSigning','btEpoch']){
   if(b[k]!=null)kept[k]=b[k];
  }
  // 占用否决来自核算所在的局位。即使预案已经作废，也不能因其作废而复原有利条件。
  const y=b.teamSeries;
  if(y&&btSeriesErrors(y).length)kept.teamSeries={...y,approved:false};
  if(b.bsStored&&b.revise){
   Object.assign(kept,{revise:true,bsStored:true});
   if(y?.approved&&y.approvalEpoch===bsJointEpoch()&&!btSeriesErrors(y).length){
    kept.teamSeries=y;
    kept.ack=(b.ack||[]).slice();
    kept.bsFrozen=!!b.bsFrozen&&Object.keys(bsSeats).every(w=>kept.ack.includes(w));
   }
  }
  return copy(kept);
 };
 // M02 和 B04 按同一有效前缀取比分、余池与悬置状态。演练不改正式赛务。
 Trials.seriesStatus=()=>bsTable();
 function bsTable(){
  const {first='loss',second='pending',stale=false}=mem.b.series||{},replay=mem.b.bsReplay;
  const win=first==='win',valid=win||first==='loss',two=valid&&second!=='pending',draw=two&&second!==first;
  const next=win?'四湖':'竞技场',last=win?'竞技场':'四湖',map=two?last:next;
  const score=(+win+Number(two&&second==='win'))+' 比 '+(Number(first==='loss')+Number(two&&second==='loss'));
  const title=!valid?(first==='void'?'无效重开':'待裁定'):stale?'后继待复核':two&&!draw?'系列结束':(draw?'第三局 · ':'第二局 · ')+map;
  const active=valid&&!stale&&(!two||draw);
  return {first,second,stale,replay,valid,win,two,draw,next,last,map,score,title,active,remain:9-3*Number(valid)-3*Number(two)};
 }
 function bsDecisions(x){
  const replay=mem.b.bsReplay;
  return panel('模拟裁定 · 有效局才计分',
   choices('首局 · 阿拉伯','first',{loss:'我方负',win:'我方胜',void:'重开',pending:'待裁'},x.first)+
   (replay?choices('首图重开 · 核原绑定','bsReplay',{same:'原图原席原文明',switch:'甲丙互换文明',map:'换图重开'},replay)+
    (replay==='same'?'<p>重开绑定一致，仍须另取有效裁定。</p>':bsMsg('重开绑定冲突','原图、原人及逐人文明不得调换。冻结至原件核实。',true)):'')+
   (x.stale?btn('重核后继局位','bsClearStale'):x.valid?choices('第二局 · '+x.next,'second',{pending:'未结算',win:'我方胜',loss:'我方负'},x.second):'')+
   lines([['首局文明',x.valid?'已用 '+squads.阿拉伯:x.first==='void'?'原人原文明，地图重生成':'封存待核'],
    ['第二局',x.stale?'暂停沿用原局':x.valid?(x.two?'已用 · ':'候选 · ')+squads[x.next]:'未定'],
    ['第三局',x.stale||!x.valid?'冻结':x.draw?x.last+' · '+squads[x.last]:x.two?'不再出卡':'打平才开']])+
   '<small>只读赛务练习。暗选至开局共同揭晓，己方预排不扣池。重复裁定只计一次。</small>'+
   bar(bsSchedule('回查系列',x.two||x.stale?2:1),jump('看赛前计划','B01',{mode:'series',origin:null})));
 }
 function bsArenaOpen(){
  const x=bsTable();
  return svPersonal()&&x.active&&x.first==='loss'&&!x.two;
 }
 const bsUnverified=()=>!!mem.b.bsNoBase||!!mem.b.bsUnfit;
 function bsJointEligible(){return bsArenaOpen()&&!bsUnverified()&&!!mem.b.revise&&!!mem.b.bsStored}
 function bsJointCanCorrect(){
  return bsArenaOpen()&&!bsUnverified()&&!!mem.b.teamSeries&&btSeriesErrors(mem.b.teamSeries).length>0;
 }
 function bsReviewOnly(){
  return !bsArenaOpen()||bsUnverified()||!bsJointHome()||bsJointCanCorrect()||!!mem.b.bsNeedsSigning;
 }
 function bsReturnForReview(){
  return ribbon('SER-3@1 · 竞技场第二局','暂停本人任务','先查现行裁定、资格和占用，再看本轮任务。',jump('查看局间卡','B04',{mode:'series',origin:null}));
 }
 function bsJointFrozen(){return bsJointEligible()&&bsJointPassed()&&!mem.b.bsNeedsSigning&&!!mem.b.bsFrozen}
 function bsJointPassed(){return typeof bsJointReady==='function'&&bsJointReady()}
 function bsReset(){
  // 只停签字和修订。裁定、地图、提案变化均不证明资格恢复。
  Object.assign(mem.b,{ack:[],revise:false,bsStored:false,bsFrozen:false});
  if(typeof bsJointReset==='function')bsJointReset();
 }
 function bsWindow(){
  const ms=mem.b.bsClock||120000,t='19:0'+Math.floor(ms/60000)+':'+String(Math.floor(ms/1000)%60).padStart(2,'0')+(ms%1000?'.999':'');
  return panel('局间许可 · 模拟队长与上场本人',
   bsMsg('余 '+Math.ceil((180000-ms)/1000)+' 秒','赛务演练 · '+t+'，2026-12-20 UTC+08:00。19:00 含起，19:03 不含止。')+
   '<div>开赛、房间共享、撤权或窗口到点，取最早一项停用。赛后另核权，只读历史。教练无权，暂停不恢复。</div>'+
   (ms<150000?bar(btn('模拟提前开赛并关闭辅助','startGame',{id:'early'},'primary')):'')+
   bar(btn('到 19:03 关闭','startGame',{id:'cutoff'}))+
   bsMore('演练许可边界',
    (ms<150000&&bsJointEligible()&&bsJointPassed()&&!bsJointFrozen()&&!(mem.b.ack||[]).includes(s.bsRole||'乙')?btn('发送本人确认，开赛后才抵达','bsLate',{id:s.bsRole||'乙'}):'')+
    (ms<149999?btn('到开赛前 1 毫秒','bsClock',{id:149999}):'')+
    (ms<179999?btn('未提前开赛，至截止前 1 毫秒','bsClock',{id:179999}):'')+
    bar(btn('换教练身份','startGame',{id:'coach'}),btn('实战暂停','startGame',{id:'pause'}),btn('撤回本队授权','startGame',{id:'revoked'}))));
 }
 function bsNext(){
  const who=s.bsRole||'乙',ack=mem.b.ack||[],frozen=bsJointFrozen(),all=ack.length===3;
  const approved=bsJointPassed(),changed=!!mem.b.revise,stored=bsJointEligible();
  const ready=stored&&approved&&all&&!mem.b.bsUnfit&&!mem.b.bsNoBase;
  const invalid=bsUnverified(),resign=!!mem.b.bsNeedsSigning;
  const gates=()=>choices('保底资格','bsNoBase',{ok:'已确认可用',no:'保底失效'},mem.b.bsNoBase?'no':'ok')+
     choices('房间和席位','bsUnfit',{ok:'核实无误',no:'条件变化'},mem.b.bsUnfit?'no':'ok');
  if(invalid||!bsJointHome())return panel('重核局间资格',
    bsMsg(mem.b.bsUnfit?'房间或席位未核准，停止发卡':'保底失效，不发卡','局间本人确认 0 / 3。补回本图资格，再重核占用和逐人复述。',true)+
    (!bsJointHome()&&mem.b.bsUnfit?'<p>保底也已失效，须另核保家条件。</p>':'')+
    (invalid?gates():bsTeam()));
  if(bsJointCanCorrect())return panel('重核三人占用',
    bsMsg('支援条件未满足',btSeriesErrors(mem.b.teamSeries).join('。')+'。局间本人确认 0 / 3。',true)+bsTeam());
  if(resign&&!stored)return panel('重核局间资格',
    bsMsg('资格已补齐，待重签','局间本人确认 0 / 3。旧卡已停用。另存修订，重新核对三人占用和本人任务。',true)+
    (changed?btn('保存修订草案','bsRev',{},'primary'):choices('重新提交本图修订','revise',{read:'增加接收方复述'},'')));
  const note=changed?(frozen?'已冻结 P@2':'仅用保家底案'):'赛前 P@1 · 乙只接一路';
  let body=bsMsg(resign?'资格已补齐，待重签':note,resign?'旧版仍停用。以下仅供重核占用与逐人复述。':frozen?'已重核本图人数、许可、占用与退路。复述卡片不证明比赛中消息已收。':
     changed?'新版未生效。保家底案须另有三人已签和仍有效的许可。':'乙明确回复接哪边。未确认各自保家。',changed&&!frozen)+
    '<div>赛程变化 · 阿拉伯换竞技场，改用埃塞俄比亚、条顿、葡萄牙。开局、出口和中区分工照旧，只争一处。</div>'+
    '<div>首局两侧都等乙，乙去了左侧。丙自述只听见「右双」。无录音，不判漏报。缺替代与路况，也不能判乙选错。</div>';
  if(!frozen&&!resign)body+=choices('相对赛前竞技场卡','revise',{base:'沿用原口令',read:'增加接收方复述'},changed?'read':'base');
  if(changed){
   body+=lines([['P@1 · 保留','乙发令。甲查左出口，乙看中区，丙守右。'],['只改一句','本侧复述后仍守本地。乙决定前实收，且可独立行动才接应。取消或无法接续生产，停追加。无人替补。']]);
   if(!stored)body+=btn('保存修订草案','bsRev',{},'primary');
   else {
    body+='<div>P@2 · '+(approved?'占用已核准':'先重核本版占用')+'。局间本人确认 '+ack.length+' / 3，'+(all?'三人已齐':'还缺'+Object.keys(bsSeats).filter(w=>!ack.includes(w)).join('、'))+'。</div>'+
     (approved?bsSeat(who):bsTeam());
    if(approved&&!frozen)body+=bar(btn(ack.includes(who)?who+'撤回本人确认':who+'确认本人任务','bAck',{id:who},'primary'))+
     gates()+(ready?btn('重核并冻结','bsFreeze',{},'primary'):'');
   }
   if(!resign)body+=bar(jump('演练复述时机','B02',{mode:'series',origin:null}),jump('对照原图预案','B01',{mode:'series',bsMap:'arena',origin:null}));
  }else body+='<div>改变裁定会重置相关确认。P@1 独立保留。</div>';
  return panel('核对下一局 · 竞技场',body);
 }
 function series(){
  if(!mem.b.post&&!svPersonal())return bsDenied();
  if(s.mode==='team'&&!mem.b.post)return team();
  if(mem.b.post)return review();
  if(!s.mode&&!mem.b.series)return ribbon('局间与赛后 · 独立演练','选择本队的局间任务','已获准查看队长乙的下一局。开赛后立即停显。')+
    panel('阿拉伯首图负 · 竞技场第二局','<p>SER-3@1 · SET@1 · 赛前 P@1。三人固定，禁输送。</p>'+bar(jump('核对下一局','B04',{mode:'series',slot:2,seat:'乙',origin:null},'primary'),bsSchedule()));
  const x=bsTable(),summary=ribbon('SER-3@1 · 乙　/　3 对 3　·　禁输送',x.score+'　'+x.title,'我方余 '+x.remain+' 个文明。首局败方主场第二局。');
  const content=!x.active?panel(x.title,x.stale?'改判后原图与后继局位不等。冻结原卡，重核后继。':x.first==='void'?'同图原人原文明重开，不扣文明，旧地形及位置失效。':x.valid?'已分胜负。未用阵容不记出场。':'没有生效裁定，暂停后续局位。'):
   x.first==='loss'&&!x.two?bsNext():mem.b.bsUnfit?panel('重核局间资格','房间或席位未核准，停止发卡。请按原局位重核资格。'):
   panel('本图预案 · P@1',bsMsg(x.map,squads[x.map])+
    (x.map==='四湖'?'甲查本水域供给，乙守陆路，丙查另一水域。断供先转陆地，未确认不跨区。':'甲查左出口，乙看中区，丙守右。未确认各自保家。')+
    '<p>本图独立确认。其他局次的复述与回执不沿用。</p>');
  return summary+grid(content+(x.active?bsWindow():''),bsDecisions(x));
 }
 // 赛后授权只读本局历史。首差和单笔时差分别判定。
 const bsTracks={full:'完整',missing:'缺首笔',ack:'缺复述',cancel:'已取消',firstLate:'先迟付再取消',edge:'第二笔压线',ms:'第二笔超 1 毫秒',both:'两项压线'};
 function bsAfter(){
  const track=mem.b.bsAfter||'full',cancel=['cancel','firstLate'].includes(track);
  const r=track==='ack'?null:711999,p1=track==='missing'?null:track==='firstLate'?720001:720000,
   p2=track==='ms'?730001:['edge','both'].includes(track)?730000:732000,arr=track==='both'?750000:751000;
  const gap=(ms,due)=>ms===null?'缺依据':ms===due?'按时':ms>due?'晚 '+((ms-due)%1000?(ms-due)+' 毫秒':((ms-due)/1000)+' 秒'):'提前';
  const unknown=!r||!p1;
  const label=unknown?'首差待核':p1>720000?'首差 · 首笔'+gap(p1,720000):cancel?'12:08 合法取消':
   p2>730000?'首差 · 第二笔'+gap(p2,730000):arr>750000?'首差 · 到场'+gap(arr,750000):'范围内未见偏差';
  const note=!r?'乙决定前是否收到复述待核。不能倒推该保家或判甲漏回。':!p1?'不能确认前段支付或累计金额。':
   cancel?'12:08 撤令已送达。其后停止原约判断，另查停止追加、撤单、退回与实退。':p2>730000?
   '12:10 到期，应累计 40 木。完整账显示仅 20，缺 20 木。'+tick(p2)+' 补齐。':
   '12:10 按期累计 40 木。到场另核。';
  const points={
   R:[r,'乙实收','本轮「左收到」。判断点 712000 毫秒之前，本人已收到。'],
   P1:[p1,'首笔实付','乙的中区任务，原账本扣 20 木。'],
   P2:[p2,'第二笔实付','乙的中区任务，原账本另扣 20 木。以独立交易标识定位。'],
   Arr:[arr,'到场','乙席同批次到达原目标区。未提供起效依据。'],
   Turn:[752000,'对手转向','来自获准对方轨，不推断动机。']
  };
  return {track,cancel,r,p1,p2,arr,gap,unknown,label,note,points};
 }
 function review(){
  const {track,cancel,r,p1,p2,arr,gap,unknown,label,note,points}=bsAfter();
  const row=(id,due)=>[points[id][1],tick(due)+' 或更早',points[id][0]?tick(points[id][0])+(id==='Arr'?'':' · 20 木')+(cancel&&id!=='P1'?' · 已撤令':' · '+gap(points[id][0],due)):'缺支付轨'];
  return ribbon('独立赛后练习　/　SER-3@1　·　竞技场第二局','复核执行首差','只读乙席历史。假定足窗已签且开赛冻结 P@2。赛果 1 比 1，余 3。未沿用局间模拟回执。')+
   grid(panel('检查乙的中区任务',choices('重取证据轨','proofTrack',bsTracks,track)+
     bsMsg(label,note,unknown||cancel)+
     (unknown?'<p>以下只列独立时差，不作履约判断。</p>':'')+
     compare('当时冻结版 P@2 · 游戏时钟','赛后观测',[
      ['有效复述','判断前乙实收',r?'711999 毫秒':'待核'],row('P1',720000),row('P2',730000),row('Arr',750000),['对手','可能回撤','12:32 转向']])+
     '<p>独立授权的甲轨显示已发且守左。'+(r?'乙的可达、反应、预算、独立退路均已证。':'甲发出不证明乙实收。')+
     (cancel?'取消后扣款须区分已不可逆指令和新指令。退出轨缺失，另查。':'')+'支付和到场分轨。对方转向另记，不能归因于己方时差。</p>'),
     panel('重看原记录',bar(...Object.entries(points).filter(([,pt])=>pt[0]).map(([id,pt])=>jump('查'+pt[1],'M04',{clip:'SER-3',at:pt[0]/1000,spot:id,origin:null,seat:'乙'})))+
      '<div>支付按同一持有者、任务和账本代次。缺同源战术记录，不能据此解释路线。</div>'+bsSchedule('回查实际裁定',2)));
 }
 Trials.seriesEvent=state=>{
  const pt=bsAfter().points[state.spot];
  if(!mem.b.post||!pt?.[0]||pt[0]!==state.at*1000)return panel('当前记录不可用','返回原局位重取。');
  return ribbon('SER-3@1 · 第二局竞技场　/　赛后原证 · 只读',pt[1]+' · '+tick(pt[0]),pt[2])+
   panel('核对定位',lines([['游戏时刻',pt[0]+' 毫秒'],['轨道',state.spot==='Turn'?'对方 · 转向':'乙席 · 中区任务 t2'],
     ['事件',state.spot+' · 同刻本字段唯一记录'],['计划','当时冻结版 P@2']])+jump('返回执行复核','B04',{mode:'series',origin:null}));
 };

