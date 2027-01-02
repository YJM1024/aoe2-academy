/* 009 · 页内工作区。只模拟公开材料，所有身份与时间均为题设。 */
const svOwner={who:'教甲',space:'教学 W'};
const svProfile=()=>mem.profile||svOwner;
const svMine=()=>svProfile().who===svOwner.who&&svProfile().space===svOwner.space;
const svEmpty=()=>svProfile().space==='空白';
const svLimited=()=>!!Trials.lessonRestricted?.();
const svAlias=()=>!s.noAlias&&Trials.renameOk?.()!==false;
const svOpen=()=>!svLimited()&&!mem.lock&&!restricted()&&!mem.blocked&&!svEmpty();
const svPersonal=()=>svOpen()&&svMine()&&!mem.b.post;
// 受限进度只交回原主体和空间。另一个身份没有本页锁，仍不能取同源讲评。
// svOpen / svPersonal 还供独立的资料、备战等模块使用，保留它们原有的领域许可。
const svWaiting=()=>Trials.waitingLesson?.()||mem.lock||'';
const svInRound=()=>!!mem.lock&&mem.lock===Trials.ownLesson?.()&&mem.lock===svWaiting();
const svTaskOpen=()=>svOpen()&&!svWaiting();
const svTaskPersonal=()=>svPersonal()&&!svWaiting();
const svBar=(...content)=>'<div class="bar">'+content.join('')+'</div>';
const svStack=body=>'<div class="stack sv-work">'+body+'</div>';
const svLine=body=>'<p class="muted">'+body+'</p>';
const svChoices=(choices,key)=>Object.entries(choices).map(([value,label])=>'<option value="'+value+'"'+(key===value?' selected':'')+'>'+label+'</option>').join('');
const svDenied=()=>show('资料范围','<p>当前内容不可用</p>');
function sharedLabel(){
 if(svLimited())return ({screen:'公共投屏',a:'甲房学员',b:'乙房学员'})[Trials.lessonSeat?.()]||'本轮课堂';
 return svProfile().who+' · '+svProfile().space}
function sharedEmpty(){
 return svStack('<p class="eyebrow">空工作区</p><h1>'+pages[s.page[0]]+'</h1><p>本空间暂无资料。可另开公开合成示例，原工作区不会导入示例记录。</p>'+svBar(btn('打开'+pages[s.page[0]]+'合成示例','svIdentity',{id:'demo'},'primary'))+'<p id="svLate" role="status"></p>'+svLine(({M:'选一场对局，查看发生了什么。',W:'指定构建，核对规则。',K:'从一个问题开始。',B:'无录像也能手建局面。'})[s.page[0]]))
}
function svAccount(){
 if(Trials.anonymous?.())return '<h3>账户与资料</h3>'+svLine(sharedLabel()+'。请重新验证账户后继续。')+
 svBar(btn('切回教甲','svIdentity',{id:'owner'}),btn('重验访客乙公开许可','svIdentity',{id:'guestPublic'}));
 return '<h3>账户与资料</h3>'+svLine(sharedLabel()+'。切换将清除私注、临时试算和本窗口返回记录。')+
 svBar(svProfile().who==='教甲'?btn('切换到访客乙','svIdentity',{id:'guest'}):btn('切回教甲','svIdentity',{id:'owner'}),
 svEmpty()?btn('打开公开合成示例','svIdentity',{id:'demo'}):btn('切到空工作区','svIdentity',{id:'blank'}),
 !svMine()&&svProfile().who==='教甲'?btn('重验教甲的教学许可','svIdentity',{id:'owner'}):'')
}
function svReportAnchor(){
 const previous=idx>0&&frames[idx-1];
 return svTaskOpen()&&s.page==='M04'&&previous?.search&&previous.s.page==='M06'&&previous.s.ch==='3'&&previous.s.sentence==='F303'?previous:null
}
function accessHtml(){
 const preferences=[['large','大字'],['compact','紧凑'],['motion','减少动态'],['list','优先文字']].map(([k,t])=>'<button type="button" data-a="pref" data-id="'+k+'" aria-pressed="'+!!pref[k]+'">'+t+(pref[k]?' · 已选':'')+'</button>').join('');
 if(svLimited())return svStack('<h3>阅读偏好</h3>'+svBar(preferences)+svLine('只调整本窗口的阅读方式。'));
 const controls=svInRound()?'<p>练习未揭晓，只可查题面和本人进度。</p>':restricted()?'<p>按当前视角查看，其他资料暂不可用。</p>':'';
 return svStack('<h3>'+sharedLabel()+'</h3>'+controls+
 svBar(btn('搜索与阅读','find'),!restricted()?btn('我的学院','desk'):'',svTaskPersonal()?btn('空间与共享','share'):'',svTaskOpen()?btn('看依据','verify'):'')+
 (svReportAnchor()?svBar(btn('报告返回位置 · 只保留章节','svChapter')):'')+
 '<h3>阅读偏好</h3>'+svBar(preferences)+svLine('仅在当前窗口生效。大字优先，图文共用同一选中位置。')+
 (!mem.lock&&!restricted()?svAccount():'')+
 '<h3>模拟资料范围</h3>'+svLine('公开合成材料，刷新重置。演示不提供真实保密或赛事服务。')+
 svBar(svPersonal()&&!mem.hide5?btn('缩小比赛范围 · 撤一局并重查','shrink'):'',btn('模拟撤销访问','expire'),svPersonal()?btn('模拟下一局开赛','startGame'):'',svPersonal()?btn('重新进入公开示例','restart'):''))
}
/* 检索只含本轮已核的示例，可以另行选择构建，绝不自动跟换。 */
function svIndex(){
 const sentence=REPORT.sentences.find(x=>x.id==='F303');
 const rows=[
 ['M03','FG-01','双汊渡口','比赛','G1','天梯练习 · 1 对 1，双视角同场','赛后 · R-FERRY · Ferry-1',{}],
 ['M06','F303','续投 · 第 03 章','报告','G1',sentence.text,'赛后 · R1 · 03b',{ch:'3',sentence:sentence.id}],
 ['M04','E04.order','续投令 · 24:18','事件','G1','玩家二下令，发令与执行分开看。','赛后 · FG-01 · F1',{at:1458,atom:'E04.order'}],
 ['M04','E05.destroy','首轮最后一车被毁 · 24:24','事件','G1','续投后再看摧毁时刻。','赛后 · FG-01 · F1',{at:1464,atom:'E05.destroy'}],
 ['M07','U','渡口研究','研究','G1','查看采用和反例。','研究 · 赛后',{}],
 ['W01','u1','斥候 · 侦察单位','单位','G1','独立核本版原码。','资料 · UnitType/u1@1',{q:'斥候',kind:'UnitType',wp:0}],
 ['W01','t1','斥候 · 侦察科技','科技','G2','科技，需先选定含义再求值。','资料 · Technology/t1@1',{q:'斥候',kind:'Technology',wp:0}],
 ['W01','u2',!svAlias()?'先遣':'先遣 · 旧称斥候','单位','G2','侦察单位，与同名科技分列。','资料 · UnitType/u2@1',{q:!svAlias()?'先遣':'斥候',noAlias:!svAlias(),kind:'UnitType',wp:0}],
 ['W02','outer1',s.noAlias?'渡口外路':'外圈 · 渡口外路','规则','G1','路线长 84，另核通行条件。','资料 · layout1',{entry:'outer1',type:'GameRule',noAlias:!!s.noAlias}],
 ['K02','X03.a','时限问题 · 渡口回援','知识','G1','同速、零准备、外路畅通到截止，最迟 25:18 启动。','讲解 · A 席 · 25:12',{}],
 ['K01','K3','外路启动窗口','知识','G1','补侦会消耗多少余量？','知识 · 条件判断',{kVia:'K3',kNode:0}]
 ];
 if(svTaskPersonal())rows.push(['B01','P@1','已存方案 · 来访队','计划','G1','三局两胜，首图阿拉伯，禁输送。','本人 · SER-3@1 · SET@1',{mode:'series',plan:'P@1',seat:'乙'}]);
 return rows
}
function svSearchPolicy(){
 return JSON.stringify([generation,svProfile().space,svProfile().who,svAlias(),Trials.renameEpoch?.(),!!mem.hide5,svWaiting(),s.pov])
}
function restoreFind(layer){
 const item=layer||frames[idx]?.search?.at(-1);
 return svTaskOpen()&&!mem.b.post&&!mem.proof?.cut&&item?.svPolicy===svSearchPolicy()
}
const svNorm=x=>x.normalize('NFKC').toLowerCase().replace(/\s+/g,' ').trim();
function find(term='',params={}){
 if(svLimited()||mem.blocked||mem.b.post||mem.proof?.cut||restricted()||svEmpty()||(svWaiting()&&!svInRound()))return svDenied();
 const html=findHtml(term,params);
 if(modal.open&&layers.at(-1)?.title==='搜索'){
  layers.at(-1).html=html;bodyPanel.innerHTML=html;bodyPanel.scrollTop=0
 }else show('搜索',html);
 const active=layers.at(-1);
 if(active?.title==='搜索')active.svPolicy=svSearchPolicy();
 $id('term')?.focus();
}
function findHtml(term='',{scope=s.page[0],build=(!s.unset&&['G1','G2'].includes(s.build)?s.build:''),kind='all',pending=false}={}){
 const ext={...pages,all:'全部获准模块'}, versions={'':'请选择',G1:'G1',G2:'G2'}, kinds={all:'全部类别',科技:'科技',单位:'单位',事件:'事件',比赛:'比赛',报告:'报告',规则:'规则',研究:'研究',知识:'知识',计划:'计划'};
 const entry='<form class="stack" data-a="lookup" autocomplete="off"><label for="term">'+(mem.lock?'查找已开放的题面':'查找获准的合成材料')+'</label><input type="search" name="term" id="term" maxlength="72" placeholder="'+(mem.lock?'输入题面用词':'例如，渡口')+'" value="'+esc(term)+'">';
 const submit=svBar('<button type="submit" class="primary">查找</button>',btn('清空','svClear'))+'</form>';
 if(mem.lock)return svStack(entry+submit+(Trials.lessonSearch?.(term)||'<p>本轮其他资料暂不可用。</p>'));
 const scopeGroup='<div role="group" class="bar" data-roving aria-label="查找范围"><input type="hidden" name="scope" value="'+scope+'">'+Object.entries(ext).map(([key,title])=>'<button type="button" data-a="svScope" data-id="'+key+'" tabindex="'+(scope===key?0:-1)+'" aria-pressed="'+(scope===key)+'">'+title+'</button>').join('')+'</div>';
 const selectors=scopeGroup+svBar(...[['build','构建',versions,build],['kind','类别',kinds,kind]].map(([key,label,values,value])=>'<label>'+label+'<select data-a="svFilter" name="'+key+'">'+svChoices(values,value)+'</select></label>'));
 const form=entry+selectors+submit;
 if(!build)return svStack(form+'<p role="status" id="svApplied">请选择可查的资料构建。仅展示 G1 和 G2 的合成索引。</p>');
 if(pending)return svStack(form+'<p role="status" id="svApplied">条件已改，请重新查找。</p>');
 const q=svNorm(term);
 const matches=svIndex().filter(([page,id,title,type,edition,text,ref])=>
  (scope==='all'||scope===page[0])&&edition===build&&(kind==='all'||kind===type)&&
  svNorm([id,title,type,text,ref].join(' ')).includes(q)).map((row,i)=>({row,i,rank:svNorm(row[1])===q?0:svNorm(row[2]).startsWith(q)?1:2})).sort((a,b)=>a.rank-b.rank||a.i-b.i);
 const status=[ext[scope],build,'标准 · 中文',kinds[kind],q?'“'+esc(term)+'”':'分类索引',matches.length?matches.length+' 项':'无命中，清空或修改条件'].join(' · ');
 const groups=Object.keys(pages).map(key=>{
  const rows=matches.filter(x=>x.row[0][0]===key);
  return !rows.length?'':'<section><h3>'+pages[key]+'</h3>'+rows.map(({row:[page,id,title,type,edition,text,ref]})=>'<div class="sv-row"><strong>'+esc(title)+'</strong><p>'+esc(text)+'</p>'+svLine(esc([id,type,edition,ref].join(' · ')))+btn('查看 '+id,'svHit',{id,build:edition})+'</div>').join('')+'</section>'
 }).join('');
 return svStack(form+'<p id="svApplied" role="status">'+status+'</p><div id="svResults">'+groups+'</div>')
}
let svComposing=false,svJustEnded=false;
document.addEventListener('compositionstart',e=>{if(e.target.id==='term')svComposing=true});
document.addEventListener('compositionend',e=>{
 if(e.target.id==='term'){svComposing=false;svJustEnded=true;setTimeout(()=>{svJustEnded=false},0)}
});
document.addEventListener('keydown',e=>{
 if(e.target.id==='term'&&e.key==='Enter'&&(e.isComposing||svComposing||svJustEnded||e.keyCode===229)){
  if(!e.isComposing)e.preventDefault();
  e.stopPropagation()
 }
},true);
document.addEventListener('focusin',e=>{if(e.target.id==='term')svComposing=false});
const svLocations={
 report:['核对章节','按 G1 / F1 / T1 / V1 / R1 从第 03 章 F303 续读。'+REPORT.sentences.find(row=>row.id==='F303').text],
 knowledge:['核对知识条目','K3 · 外路启动窗口。收报且可动后，核对南外路能否在截止前到达。此处收藏条件判断。'],
 exercise:['核对曝光','本人的 X06-AB · 题三，已见材料，149 秒冻结。重复作答只复习，不计未见迁移。'],
 plan:['核对计划修订','教学 W 的赛前计划 P@1。按 SER-3@1 和 SET@1 重开首图阿拉伯，另存的试排不会替换此版。'],
 branch:['核对预存位置','独立预置版 1 · FG-01。个人分支 west@3，按 25:22 与西坡两倍镜头重开。']
};
const svEntries={
 report:['续读报告','双汊渡口 · 第 03 章','F303 · 续投与首轮最后一车 · R1','M06',{ch:'3',sentence:'F303'}],
 knowledge:['继续读外路启动窗口','外路启动窗口','已收藏知识 · K3 · G1','K01',{kVia:'K3',kNode:0,kRule:'R@1',kSaved:'knowledge'}],
 exercise:['继续复习','双线任务 · 题三','已见 · 只复习 · X06-AB 第 1 修订 · 149 秒','K04',{kRound:1,kSaved:'题三'}],
 plan:['重开赛前计划','来访队 · 首图阿拉伯','计划 P@1 · SER-3@1 · SET@1 · 三局两胜','B01',{mode:'series',plan:'P@1',seat:'乙'}],
 branch:['重开渡口分支','渡口回援 · 预置分支','拟启 25:22 · 西坡两倍镜头 · 独立试算','B01',{mode:'personal',branch:'saved'}]
};
function svPersonalRound(n){
 const active=mem.k.K04;
 return active?.round===n?active:mem.k.past?.K04?.find(r=>r.round===n)
}
function svEndedRows(){
 const visible=[...(mem.k.past?.K04||[]),mem.k.K04].filter(r=>r&&(r.abandoned||r.count!=null||r.revealed));
 return visible.sort((a,b)=>b.round-a.round).map(r=>{
  const completed=r.abandoned?'本轮已结束':'已完成讲评';
  const n=r.count??Object.keys(r.answers||{}).length;
  return '<div class="sv-row">'+svLine('个人练习 · 第 '+r.round+' 轮 · '+completed+' · 已交回执 '+n+' 份')+
    btn('查看个人第 '+r.round+' 轮','svOutcome',{id:r.round})+'</div>'
 }).join('')
}
// 合成清单仅有五个固定位置。键在本窗口由原记录生成；控件短码只用于找到当前行。
// 独立报告槽对应第 03 章，不复用第 02 章的写入例。预置图版与私人支修订分列。
const svBindings={
 report:{section:'saved',source:['ER06','report-03',1],target:['69','R1',1,'03','F303'],seat:'post',purpose:'resume'},
 knowledge:{section:'saved',source:['ER06','knowledge-k3',1],target:['47','K3',1,0],seat:'post',purpose:'resume'},
 exercise:{section:'learning',source:['N30','self',1],target:['71','X06-AB',1,3,149000,'review'],seat:'self',purpose:'review'},
 plan:{section:'plans',source:['73','P',1],target:['SER-3',1,'SET',1,1],seat:'乙',purpose:'openPlan'},
 branch:{section:'plans',source:['74','west',3],target:['N34','ferry',1,'n0',1,'n1',1,'FG-01',1,1522000,null],seat:'A',purpose:'openBranch'}
};
function svRecords(){
 if(!svTaskPersonal())return [];
 return Object.entries(svBindings).filter(([id])=>id!=='exercise'||(!svPersonalRound(1)?.abandoned&&(!mem.k.K04||mem.k.K04.round===1))).map(([id,b])=>
  ({...b,id,generation,person:svProfile().who,space:svProfile().space,task:'S02',action:'svContinue',build:'G1',page:svEntries[id][3]}))
}
function svSame(a,b){
 if(a===b)return true;
 if(!a||!b||typeof a!=='object'||typeof b!=='object'||Array.isArray(a)!==Array.isArray(b))return false;
 return Object.keys(a).length===Object.keys(b).length&&Object.keys(a).every(k=>Object.hasOwn(b,k)&&svSame(a[k],b[k]))
}
function svOne(list,predicate){
 const matched=list.filter(predicate);
 return matched.length===1?matched[0]:null
}
function svMatch(list,key){return svOne(list,row=>svSame(row,key))}
function svDesk(records){
 if(svLimited())return '<p>当前内容不可用</p>';
 if(svInRound())return svStack(Trials.lessonHistory?.()||'<p>本轮只显示本人进度。</p>');
 if(!svTaskPersonal())return svStack('<p>本空间暂无本人记录可读。</p>'+svAccount());
 const item=id=>{
  if(!svOne(records,r=>r.id===id))return '';
  const [label,name,location]=svEntries[id];
  const [summary,body]=svLocations[id];
  return '<div class="sv-row" data-slot="'+id+'"><strong>'+name+'</strong>'+svLine(location)+'<details id="svAt-'+id+'"><summary>'+summary+'</summary><p>'+body+'</p></details>'+btn(label,'svContinue',{id})+'</div>'
 };
 return svStack(svLine(sharedLabel()+' · 合成记录 · 2026-12-29（东八区）')+
  '<h3 id="svSaved" tabindex="-1">收藏与继续</h3>'+item('report')+item('knowledge')+btn('核对渡口书签','proofBookmark')+
  '<h3 id="svLearning" tabindex="-1">学习记录</h3>'+item('exercise')+svEndedRows()+(Trials.lessonHistory?.()||'')+
  '<h3 id="svPlans" tabindex="-1">我的计划</h3>'+item('plan')+item('branch')+svLine('按原版本独立重开。未保存的改动不带入。')+
  '<label>我的私注 · 计划 P@1<input type="text" id="svNote" maxlength="160" autocomplete="off"></label>'+svLine('仅本人临时查看，退出即清，不带入分享。')+
  svAccount())
}
// 原按钮在本人行内移动。视觉、键盘和辅助语义按同一顺序，保留展开与当前焦点。
function svBriefRow(row,brief){
 const button=row.querySelector(':scope > button[data-a=svContinue]');
 if(!button||row.classList.contains('sv-brief')===brief)return;
 const target=brief?row.querySelector(':scope > strong').nextElementSibling:null;
 row.classList.toggle('sv-brief',brief);
 if(button===target||button.nextElementSibling===target)return;
 if(row.moveBefore)row.moveBefore(button,target);
 else{
  const refocus=document.activeElement===button;
  row.insertBefore(button,target);
  if(refocus)button.focus({preventScroll:true})
 }
}
function svContinue(id,el){
 const record=svActionRecord(el);
 if(!record||record.id!==id||!svMatch(svRecords(),record))return svDenied();
 const [,,,page,opts]=svEntries[id];
 go(page,{origin:null,build:'G1',...opts})
}
/* 乙仅见题面。模拟预览与访问既有入口分别核验，题面不携带后轨。 */
const svLedger={closed:{},revoked:false};
const svShareTime=Object.freeze({'19:02:59':'19:02:59','19:03:00':'19:03:00'});
const svAccess={a:'入口一',b:'入口二'};
function svShare(){
 return svStack('<p>选择允许分享的材料。预览不创建链接，原件和讲评不会随题面发送。</p>'+btn('选双线练习 · 题三','svAudience')+svLinks())
}
function svLinks(){
 return '<h3>已发给乙的入口</h3>'+svLine('练习 · 只读 · 第 2 代许可 · 19:00 至 19:03 前（东八区）')+
 Object.entries(svAccess).map(([id,title])=>svBar(btn('核验'+title,'svVisit',{id}),!svLedger.revoked&&!svLedger.closed?.[id]?btn('撤销'+title,'svRevoke',{id}):'')).join('')+
 (!svLedger.revoked?btn('停止这份授权','svRevoke',{id:'grant'}):'')
}
function svAudience(){
 return svStack('<p>双线任务 · 练习第 1 修订 · 题三 · 甲席 149 秒事件后冻结</p>'+svLine('用途为练习，限已开放题面，只读。2026-12-29 19:00 起，有效至所选时刻前（东八区）。')+
 '<form class="stack" data-a="svView"><label>接收者<select data-a="svPreviewChange" name="person">'+svChoices({b:'学员乙',c:'访客丙'},'b')+'</select></label>'+
 '<label>截止<select name="end" data-a="svPreviewChange">'+svChoices({'19:03:00':'19:03:00','19:02:00':'19:02:00','19:00:00':'19:00:00'},'19:03:00')+'</select></label>'+
 '<label>查看时刻<select data-a="svPreviewChange" name="at">'+svChoices({'19:01:59':'19:01:59',...svShareTime},'19:02:59')+'</select></label>'+
 '<button type="submit" class="primary">按接收者预览</button></form><div id="svPreview" role="status"></div>')
}
function svProjection({person,at,end},entry){
 if(!svTaskPersonal()||person!=='b'||svLedger.revoked||at<'19:00:00'||at>=end||end>'19:03:00'||(entry&&(!Object.hasOwn(svAccess,entry)||svLedger.closed?.[entry])))return '<p>当前内容不可用</p>';
 return '<div class="sv-row"><strong>乙 · 已开放题面 · '+esc(at)+'</strong><h3>题三　甲席独控</h3><p>149 秒事件后冻结。什么还需核实？打算先处理哪边，什么条件下改主意？</p>'+svLine('只读至 '+esc(end)+' 前。'+(entry?'':'仅预览，未签发。'))+'</div>'
}
function svRevoke(id){
 const text=id==='grant'?'停止对乙的第 2 代许可及其全部入口':'仅取消'+svAccess[id];
 show('确认撤销？',svStack('<p>'+text+'。原练习和学习记录保留。</p>'+svBar(btn('取消','close'),btn('确认撤销','svConfirm',{id},'primary'))))
}
function svConfirm(id){
 if(id==='grant')svLedger.revoked=true;
 else svLedger.closed={...svLedger.closed,[id]:true};
 // 清空可能复原旧入口的页面副本和弹层，只重新读取本人的合法项目。
 const anchor=opener;
 dismiss();clearHistory();
 // 代次已换。比赛库重发当前列表凭据，分步试算回查最近已受理的选择。
 if(s.race||s.page==='M01')paint();
 reveal(anchor?.isConnected?anchor:app.querySelector('[data-a=access]')||$id('main'));
 show('空间与共享','<p role="status">已撤销。原练习仍在。</p>'+svShare())
}
const svEvidence={
 M:['场次来源','FG-01 · 双汊渡口 · G1','赛后 1 对 1。目录中有两份素材，按局号只计一场。','R-FERRY · V1 · Ferry-1。列表首项 FG-01，copies = 2。报告按 G1、F1、T1、V1、R1 另核。','M03',{}],
 W:['词条原码与构建','斥候 · G2 标准 · 中文','科技原码 t1，规范名斥候。单位原码 u2，规范名先遣，旧称斥候。','Technology/t1@1 与 UnitType/u2@1。后者需旧称及更名依据，未选义项不求值。','W01',{build:'G2',q:'斥候',kind:'',wp:0}],
 K:['时限的适用范围','渡口回援 · A 席 · G1','25:12 已收报且可动。假设同速 2、准备为零、外路 84 至 26:00 通畅，最迟 25:18 启动。','X03.a · T1.06。84 ÷ 2 = 42 秒，26:00 − 42 秒 = 25:18。还剩 6 秒，只证时限，离岗与守门后效另核。','K02',{build:'G1'}],
 B:['赛制出处','计划 P@1 · 阿拉伯首局','首图固定，三局两胜，三人固定，禁输送。只有有效局消耗文明。','赛务章程 SET@1 的阵容、计分和对局条款，适用 SER-3@1。预排不证明出场。','M02',{}]
};
function svReadSource(key){
 if(key==='W'&&!svAlias()){
  return ['词条原码与构建','斥候 · G2 标准 · 中文','科技原码 t1，规范名斥候。','Technology/t1@1。按当前有效原码和规范名查阅。','W01',{build:'G2',q:'斥候',kind:'Technology',noAlias:true,wp:0}]
 }
 return svEvidence[key]
}
function svVerify(){
 const key=s.page[0],active=!mem.svRemoved?.[key]&&(key!=='B'||svTaskPersonal());
 return svStack('<h3 id="svList" tabindex="-1">可查字段</h3>'+
 (active?btn(svEvidence[key][0],'svRead',{id:key}):svLine('当前列表没有可查项目，请重新选择。'))+
 (key==='W'&&svTaskPersonal()?jump('核对升级后的伤害显示','W03',{build:'G1',topic:'attack',target:'building',hit:'5000',compareOld:true}):'')+
 (Trials.hasDispatch?.()?btn('查试算进度','proofProgress'):''))
}
function svDetail(key,brief=false){
 const [label,title,text,proof,page,opts]=svReadSource(key);
 return svStack('<h3 id="svTitle" tabindex="-1">'+title+'</h3><p>'+text+'</p>'+
 (brief?svLine('已改为摘要显示，位置已更新。'):btn('展开原始依据','svExpand',{id:key}))+
 svBar(jump('查看'+label,page,opts),btn('从查证列表移除','svRemove',{id:key}))+
 svLine('只整理本次查证列表，不改原材料。'))
}
let svRequest=0;
function svRead(key){
 const current=++svRequest,epoch=generation;
 show(svEvidence[key][0],svDetail(key)+'<p id="svReadState" role="status">正在核对来源修订…</p>');
 const slot=layers.at(-1);slot.svKind='field';
 setTimeout(()=>{
  if(generation!==epoch||current!==svRequest||!svTaskOpen()||!layers.includes(slot)){
   if(generation!==epoch&&svEmpty()&&!mem.blocked&&$id('svLate'))$id('svLate').textContent='已丢弃先前空间的迟回。';
   return
  }
  const text='已重核 · '+svEvidence[key][1];
  slot.html=slot.html.replace('正在核对来源修订…',text);
  if(layers.at(-1)===slot&&$id('svReadState'))$id('svReadState').textContent=text
 },1400)
}
// 返回只带任务内的位置，不保留列表正文、回执内容、表单或私注。
function svActionRecord(el){
 const layer=layers.at(-1);
 if(layer?.svKind!=='desk'||!bodyPanel.contains(el))return null;
 return svOne(layer.records,r=>r.action===el.dataset.a&&r.id===el.dataset.id&&el.closest('.sv-row')?.dataset.slot===r.id)
}
function svDeskPosition(){
 return {scroll:modal.scrollTop,bodyScroll:bodyPanel.scrollTop,
  expanded:[...bodyPanel.querySelectorAll('.sv-row[data-slot] details[open]')].map(el=>
   svActionRecord(el.closest('.sv-row').querySelector('button[data-a=svContinue]'))).filter(Boolean)}
}
function svTaskAnchor(active){
 if(!svTaskOpen()||!bodyPanel.contains(active))return;
 const {a,id,page,opts}=active.dataset;
 const top=layers.at(-1),key=s.page[0];
 const position={generation,page:s.page,who:svProfile().who,space:svProfile().space,scroll:modal.scrollTop,bodyScroll:bodyPanel.scrollTop};
 if(top.svKind==='field'&&a==='goto'&&page===svReadSource(key)[4]){
  const list=layers.at(-2);
  return {...position,kind:'field',brief:!!top.svBrief,viaList:list?.svKind==='verify',listScroll:list?.scroll||0,listBody:list?.bodyScroll||0}
 }
 if(top.svKind==='verify'&&a==='goto'&&key==='W'&&page==='W03')return {...position,kind:'verify'};
 if(!svTaskPersonal())return;
 if(top.svKind==='desk'){
  const link={...position,...svDeskPosition(),kind:'desk',action:a};
  if(a==='svContinue')return {...link,id,record:svActionRecord(active)};
  if(a==='svOutcome')return {...link,id};
  if(a==='goto'&&page==='K05')return {...link,round:JSON.parse(opts).kRound}
 }
 if(['proofRead','proofResolve','proofHistory','proofCurrent'].includes(a)){
  const list=layers.findLast(layer=>layer.svKind==='desk');
  if(list?.bookmark)return {...position,...list.bookmark,kind:'desk',action:'proofBookmark'}
 }
}
function restoreTask(t){
 if(!svTaskOpen()||t.generation!==generation||t.page!==s.page||t.space!==svProfile().space||t.who!==svProfile().who)return false;
 const atRow=(el,heading)=>{
  if(enabledOnScreen(el))revealTask(el);
  else{revealTask(heading);say('原位置已变化，请在当前列表重新选择。')}
  return true
 };
 if(t.kind==='desk'){
  if(!svTaskPersonal())return false;
  const records=svRecords(),match=svMatch(records,t.record);
  const desk={title:'我的学院',svKind:'desk',records,html:svDesk(records)};
  layers=[desk];fill(desk);
  if(t.action==='svContinue'&&!match){
   return atRow(null,$id(({saved:'svSaved',learning:'svLearning',plans:'svPlans'})[t.record?.section])||$id('ptitle'))
  }
  const opened=new Set(t.expanded.map(key=>svMatch(records,key)).filter(Boolean));
  if(match)opened.add(match);
  for(const el of bodyPanel.querySelectorAll('.sv-row[data-slot]')){
   const entry=svOne(records,r=>r.id===el.dataset.slot);
   el.querySelector('details').open=opened.has(entry)
  }
  bodyPanel.scrollTop=t.bodyScroll;modal.scrollTop=t.scroll;
  if(match){
   const item=svOne([...bodyPanel.querySelectorAll('.sv-row[data-slot]')],el=>el.dataset.slot===match.id);
   const button=item&&svOne([...item.querySelectorAll('button')],el=>svActionRecord(el)===match);
   return atRow(button,item?.querySelector('strong')||$id('ptitle'))
  }
  const row=[...bodyPanel.querySelectorAll('button')].find(({dataset:d})=>
   d.a===t.action&&(t.action==='goto'?d.page==='K05'&&JSON.parse(d.opts).kRound===t.round:d.id===t.id));
  return atRow(row,t.id==='exercise'||t.action==='goto'||t.action==='svOutcome'?$id('svLearning'):$id('ptitle'))
 }
 const key=s.page[0],detail=t.kind==='field';
 const list={title:'异议与复核',svKind:'verify',html:svVerify(),scroll:detail?t.listScroll:t.scroll,bodyScroll:detail?t.listBody:t.bodyScroll};
 // 赛制页也能直接打开字段。只有从查证列表进来时才还原这一层。
 if(!detail||t.viaList||mem.svRemoved?.[key]){
  layers=[list];fill(list);
  if(!detail)return atRow(bodyPanel.querySelector('[data-a=goto][data-page=W03]'),$id('svList'));
  const row=bodyPanel.querySelector('[data-a=svRead]');
  if(!row)return atRow(null,$id('svList'));
  list.focus=pathTo(row,modal)
 }
 const field={title:svEvidence[key][0],svKind:'field',svBrief:t.brief,html:svDetail(key,t.brief),scroll:t.scroll,bodyScroll:t.bodyScroll};
 layers.push(field);fill(field);
 return atRow(bodyPanel.querySelector('[data-a=goto]'),$id('svTitle'))
}
