/* 帝国学院 · 009 · 13C1 */
'use strict';
const $id=id=>document.getElementById(id), app=$id('app'), modal=$id('panel'), bodyPanel=$id('pbody'), toast=$id('toast');
const pages={M:'比赛中心',W:'游戏 Wiki',K:'知识图谱',B:'战情室'},homes={M:'M01',W:'W01',K:'K01',B:'B01'},symbols={M:'match',W:'book',K:'graph',B:'flag'};
const valid=page=>/^(M0[1-7]|W0[1-4]|K0[1-5]|B0[1-4])$/.test(page);
const mods={},reg=(id,obj)=>mods[id]=obj,copy=x=>JSON.parse(JSON.stringify(x));
const esc=x=>String(x??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'","&#39;");
function btn(text,action,data={},cls=''){
 let a=Object.entries(data).map(([k,v])=>'data-'+k+'="'+esc(v)+'"').join(' ');
 return '<button type="button" class="'+esc(cls)+'" data-a="'+esc(action)+'" '+a+'>'+esc(text)+'</button>';
}
function jump(text,page,opts={},cls=''){
 // 研究批由导航层保管并重验，按钮只描述目的地，不下发来源筛选及成员。
 const {batch,studyTrail,...target}=opts;
 return btn(text,'goto',{page,opts:JSON.stringify(target)},cls)
}
const base=page=>({page,build:'G1',pov:'post',limit:null,origin:null});
let s=base('M04'),mem={m:{},w:{},k:{},b:{}},pref={large:false,motion:false,list:false,compact:false},generation=1,next=1,idx=0,frames=[],layers=[],opener=null,announceTimer,lateTimer,asking=null;
const clock=v=>Math.floor(v/60)+':'+String(Math.floor(v%60)).padStart(2,'0');
let actuation=null;
const sourceControl=()=>actuation?.isConnected?actuation:document.activeElement;
const restricted=()=>s.pov!=='post';
function say(message){
 clearTimeout(announceTimer);
 toast.textContent=message||'';toast.hidden=!message;
 if(message&&document.activeElement.matches('button,input,select,textarea,summary,a'))keepVisible(document.activeElement);
 if(message)announceTimer=setTimeout(()=>{toast.hidden=true;toast.textContent=''},4500)
}
function actions(root=document){return [...root.querySelectorAll('a,button,input,select,textarea,summary,[tabindex]')]}

// 按同一对象与控件复位。不同的同名按钮或相邻时点不能代选。
function actionKey(el,includeName=true){
 return JSON.stringify([el.tagName,el.id,el.getAttribute('name'),el.getAttribute('type'),
   el.getAttribute('value'),el.closest('details')?.id,el.closest('nav')?.id||el.closest('nav')?.className,
   Object.entries(el.dataset).sort(),includeName&&el.matches('button,a,summary')?el.textContent.trim():'']);
}
function pathTo(el,root=app){
 if(!el||!root.contains(el))return null;
 const key=actionKey(el),same=actions(root).filter(x=>actionKey(x)===key);
 const action=el.dataset.a&&actionKey(el,false);
 const unique=action&&actions(root).filter(x=>actionKey(x,false)===action).length===1?action:null;
 return {id:el.id,key,unique,n:same.length,num:same.indexOf(el),delta:el.getBoundingClientRect().top};
}
function recover(p,root=app){
 if(!p)return null;
 if(p.id&&root.contains($id(p.id)))return $id(p.id);
 const same=actions(root).filter(el=>actionKey(el)===p.key);
 if(same.length===p.n)return same[p.num];
 // 在同一对象上切换状态，唯一同一动作可能换了动词（展开／收起）。
 if(!same.length&&p.unique){
  const matching=actions(root).filter(el=>actionKey(el,false)===p.unique);
  if(matching.length===1)return matching[0]
 }
 return null
}
const primaryTitle=()=>app.querySelector('#main h1')||app.querySelector('#main h2')||$id('main');
const enabledOnScreen=el=>el?.isConnected&&!!el.getClientRects().length&&!el.matches(':disabled,[hidden]')&&getComputedStyle(el).visibility!=='hidden';
// 指针按下时浏览器可能先把焦点交给按钮。等松开后再复量，避免按钮在按下和松开之间滚走。
let pressedControl=null;
document.addEventListener('pointerdown',e=>{pressedControl=e.target.closest('button,a,input,select,textarea,summary')},true);
for(const event of ['pointerup','pointercancel'])document.addEventListener(event,()=>{
 const el=pressedControl;pressedControl=null;
 if(el)requestAnimationFrame(()=>{if(document.activeElement===el)keepVisible(el)})
},true);
window.addEventListener('blur',()=>{pressedControl=null});
// 按实排字框量取全部标题行，行首留白不计入必须与操作同时显示的范围。
function panelTarget(el,row,room){
 const button=el.getBoundingClientRect(),ring={first:button.top-4,last:button.bottom+4};
 if(!row)return ring;
 const box=row.getBoundingClientRect();
 if(box.height<=room)return {first:Math.min(box.top,ring.first),last:Math.max(box.bottom,ring.last)};
 const title=row.querySelector(':scope > strong');
 if(!title)return ring;
 const range=document.createRange();
 range.selectNodeContents(title);
 const text=range.getBoundingClientRect();
 return {first:Math.min(text.top,ring.first),last:Math.max(text.bottom,ring.last)}
}
function keepVisible(el){
 if(el===pressedControl||!enabledOnScreen(el)||el===modal||el===$id('main'))return;
 const b=el.getBoundingClientRect();
 if(modal.contains(el)){
  const head=modal.querySelector('.panel-head'),sticky=getComputedStyle(head).position==='sticky';
  if(sticky&&head.contains(el))return;
  const box=modal.getBoundingClientRect(),v=window.visualViewport,edge=box.top+modal.clientTop;
  const top=Math.max(sticky?head.getBoundingClientRect().bottom:edge,v?.offsetTop||0);
  const bottom=Math.min(edge+modal.clientHeight,v?v.offsetTop+v.height:innerHeight),room=bottom-top;
  const row=el.classList.contains('task-return')&&el.closest('.sv-row[data-slot]');
  let bounds=panelTarget(el,row,room);
  if(row&&Math.ceil(bounds.last-bottom)>Math.floor(bounds.first-top)){
   // 标题与操作确实不能一起入界时才相邻排列。不折叠详情，也不接管用户的滚动。
   svBriefRow(row,true);
   bounds=panelTarget(el,row,room)
  }
  if(bounds.first<top)modal.scrollTop+=Math.floor(bounds.first-top);
  else if(bounds.last>bottom)modal.scrollTop+=Math.ceil(bounds.last-bottom);
  return
 }
 if(el.closest('nav.bottom,.context,.mast,.skip')){
  if(b.top<0||b.bottom>innerHeight)el.scrollIntoView({block:'nearest',behavior:'instant'});
  return
 }
 const rect=app.querySelector('.context'),bar=app.querySelector('nav.bottom');
 const top=rect&&getComputedStyle(rect).position==='sticky'?rect.offsetHeight+6:6,
  bottom=innerHeight-(bar&&getComputedStyle(bar).position==='fixed'?bar.offsetHeight:0)-6;
 const toastBox=toast.hidden?null:toast.getBoundingClientRect();
 const edge=toastBox&&toastBox.left<b.right&&toastBox.right>b.left?Math.min(bottom,toastBox.top-6):bottom;
 if(b.top<top||b.bottom>edge)scrollBy(0,b.top-top-Math.max(0,(edge-top-b.height)/2));
}
function revealTask(el){
 if(!enabledOnScreen(el))return;
 el.classList.add('task-return');
 keepVisible(el);reveal(el);
 // 只复量这一帧仍活动的动作，不让过期重排抢焦或带回旧层。
 requestAnimationFrame(()=>{if(document.activeElement===el&&modal.open&&modal.contains(el))keepVisible(el)})
}
function reveal(el,focus=true){
 if(!enabledOnScreen(el))return;
 if(focus){
  if(!el.matches('button,a,input,select,textarea,summary,[tabindex]'))el.tabIndex=-1;
  el.focus({preventScroll:true})
 }
 keepVisible(el)
}

function snapshot(){
 const trigger=sourceControl();
 const e=modal.open&&(!docked()||!app.contains(trigger))?opener:trigger;
 return {s:copy(s),y:scrollY,w:innerWidth,focus:pathTo(e),
  open:[...app.querySelectorAll('details[id]')].map(d=>[d.id,d.open]),
  scroll:[...app.querySelectorAll('[id]')].filter(x=>x.scrollLeft||x.scrollTop).map(x=>[x.id,x.scrollLeft,x.scrollTop])};
}
function restore(frame,target){
 if(frame){
  for(let [id,o] of frame.open)if($id(id))$id(id).open=o||((pref.list||mem.m.mapLost)&&id==='m-sequence');
  for(let [id,x,y] of frame.scroll)if($id(id))$id(id).scrollTo(x,y);
  scrollTo(0,frame.y);
 }
 if(frame?.s?.returnLostAnchor&&s.page==='M06'&&!target){
  reveal($id('mr-chapter')||primaryTitle());say('原句位置已失效，请在本章重新选择。');return
 }
 const el=(target&&$id(target))||recover(frame?.focus);
 if(enabledOnScreen(el)){
  if(frame?.focus&&!target&&frame.w!==innerWidth&&!el.closest('nav.bottom,.context'))
   scrollBy(0,el.getBoundingClientRect().top-frame.focus.delta);
  reveal(el)
 }else{
  const lost=!!(frame?.focus||target);
  const title=primaryTitle();
  if(lost){reveal(title);say('原控件已变化，已返回本页标题。')}
  else if(title){title.tabIndex=-1;title.focus({preventScroll:true})}
 }
}

function docked(){return modal.open&&modal.classList.contains('docked')}
function layoutPanel(){
 const dock=innerWidth>=960&&layers.some(x=>['搜索','我的学院','空间与共享','异议与复核'].includes(x.title))
   &&!layers.at(-1)?.dirty&&!classroomRestricted();
 if(modal.open&&docked()===dock)return;
 const el=document.activeElement,y=modal.scrollTop;
 if(modal.open)modal.close();
 document.documentElement.classList.toggle('has-dock',dock);
 modal.classList.toggle('docked',dock);
 if(dock)modal.show();else modal.showModal();
 modal.scrollTop=y;
 if(modal.contains(el)&&enabledOnScreen(el))reveal(el);
 else if(!dock)reveal($id('ptitle'))
}
// 宽度变化时，浏览器可能先因控件被隐藏把焦点放回 body，随后才触发 resize。
let lastFocus=null;
function refitSurface(){
 const before=document.activeElement===document.body?lastFocus:document.activeElement;
 const removedJump=before?.id==='nav-jump'&&before.isConnected;
 placeNavigation();
 if(modal.open){
  for(const row of bodyPanel.querySelectorAll('.sv-row.sv-brief'))svBriefRow(row,false);
  layoutPanel()
 }
 if(before&&before!==document.body&&(removedJump||before.isConnected)&&!enabledOnScreen(before)
   &&(document.activeElement===document.body||document.activeElement===before)){
  const jump=removedJump&&$id('primary-nav')?.querySelector('a');
  const section=before.closest('aside,article,section')?.querySelector('h1,h2,h3');
  const target=modal.contains(before)?$id('ptitle'):jump||(enabledOnScreen(section)?section:primaryTitle());
  if(enabledOnScreen(target)){
   reveal(target);say('布局已变，已转到'+(jump?'比赛中心':target===primaryTitle()?'本页标题':'当前区域标题')+'。')
  }
 }
 requestAnimationFrame(()=>keepVisible(document.activeElement));
}
function dismiss(){
 document.documentElement.classList.remove('has-dock');modal.classList.remove('docked');
 layers=[];if(modal.open)modal.close();bodyPanel.replaceChildren();$id('ptitle').textContent='';opener=null;asking=null;
}
function saveLayer(){
 const l=layers.at(-1);if(!l)return;
 l.scroll=modal.scrollTop;l.bodyScroll=bodyPanel.scrollTop;l.html=bodyPanel.innerHTML;
 l.focus=pathTo(sourceControl(),modal);
 l.inputs=[...bodyPanel.querySelectorAll('input,textarea,select')].map(x=>[x.value,x.checked]);
}
function fill(layer,restoreFocus=false){
 $id('ptitle').textContent=layer.title;bodyPanel.innerHTML=layer.html;
 $id('previous').hidden=layers.length<2;modal.querySelector('[data-a=access]').hidden=layer.title==='资料范围与设置'||!!mem.b.post;
 layoutPanel();
 if(layer.inputs)bodyPanel.querySelectorAll('input,textarea,select').forEach((x,i)=>{
  if(layer.inputs[i]){x.value=layer.inputs[i][0];x.checked=layer.inputs[i][1]}
 });
 bodyPanel.scrollTop=layer.bodyScroll||0;modal.scrollTop=layer.scroll||0;
 const el=restoreFocus&&recover(layer.focus,modal);
 reveal(enabledOnScreen(el)?el:$id('ptitle'));
}

// 同一页的多层对话共用一枚浏览器标记。压入对话只记页令，不把内容写进历史。
let closingMark=null,blockedBack=null,resting=false;
function retireMark(){
 if(!history.state?.panel||closingMark)return;
 closingMark=history.state.token;history.back()
}
function forgetTask(frame){
 delete frame.search;delete frame.task;delete frame.taskFocus
}
function show(title,html){
 // 我的学院直接由资料工具接手。单开再关和从续读返回时都只收起一次。
 if(title==='我的学院'&&layers.length)layers=[];
 else if(layers.length)saveLayer();
 else{
  // 主动新开会截断原来的前进路径，不能借用上次任务的回位键。
  forgetTask(frames[idx]);
  opener=sourceControl();
  if(resting)stamp(true);
  else if(!history.state?.panel&&!blockedBack)pushMark(true)
 }
 layers.push({title,html});fill(layers.at(-1))
}
function closePanel(force=false,fromPop=false){
 if(!layers.length)return;
 if(!force&&layers.at(-1)?.dirty){
  show('放弃未提交的更改？','<p>尚未提交，可返回继续填写。</p><div class="bar">'+btn('继续编辑','close',{},'primary')+btn('放弃更改','dropChanges')+'</div>');
  if(fromPop)pushMark(true);
  return
 }
 const wasTask=layers.pop().title==='我的学院'||frames[idx].task;
 if(layers.length){fill(layers.at(-1),true);if(fromPop)pushMark(true);return}
 const el=opener;dismiss();
 if(enabledOnScreen(el))reveal(el);
 else {reveal(primaryTitle());say('原控件已变化，已返回本页标题。')}
 if(!fromPop){
  // 长历史中浏览器可能已裁掉底页。手动收起个人层只退役本标记，不发跨页后退。
  if(wasTask&&history.state?.panel)stamp(false,true);
  else retireMark()
 }
}
function closeAllPanels(){
 if(layers.length){layers=[layers[0]];closePanel(true)}
}
modal.addEventListener('cancel',e=>{e.preventDefault();closePanel()});
modal.addEventListener('input',e=>{if(e.target.closest('[data-dirty-guard]')&&layers.length)layers.at(-1).dirty=true});
document.addEventListener('focusin',e=>{
 const el=e.target;lastFocus=el;
 if(!el.matches('button,a,input,select,textarea,summary'))return;
 requestAnimationFrame(()=>{if(document.activeElement===el)keepVisible(el)})
});
window.addEventListener('resize',refitSurface);
window.visualViewport?.addEventListener('resize',refitSurface);
function cyclePanel(e){
 const all=actions(modal).filter(x=>x.tabIndex>=0&&enabledOnScreen(x));
 if(!all.length)return;
 const i=all.indexOf(document.activeElement);
 if(i<0||i===(e.shiftKey?0:all.length-1)){
  e.preventDefault();reveal(all[e.shiftKey?all.length-1:0]);
 }
}

// 只呈现一组一级导航。固定底栏沿页首顺序，随文时提供跳过正文的入口。
function placeNavigation(){
 const nav=$id('primary-nav'),head=app.querySelector('.row-top'),tools=head?.querySelector('.tools');
 if(!nav||!head||!tools)return;
 const narrow=innerWidth<760;
 const active=document.activeElement,refocus=nav.contains(active);
 nav.className=narrow?'bottom dark':'top';
 const visible=window.visualViewport?.height||innerHeight;
 const flow=narrow&&(visible<600||innerHeight-visible>100||nav.offsetHeight>visible/3);
 if(flow&&nav.parentElement!==app)app.append(nav);
 if(!flow&&nav.parentElement!==head)head.insertBefore(nav,tools);
 const jump=$id('nav-jump');
 if(flow&&!jump)head.insertAdjacentHTML('beforebegin','<a id="nav-jump" class="skip" href="#primary-nav" data-a="skipNav">跳到模块</a>');
 if(!flow)jump?.remove();
 if(refocus&&document.activeElement!==active)reveal(active);
}
function navHtml(){
 return Object.keys(homes).map(k=>'<a href="#'+homes[k]+'" data-a="home" data-id="'+k+'" '+(s.page[0]===k?'aria-current="page"':'')+'>'+icon(symbols[k])+'<span>'+pages[k]+'</span></a>').join('')
}

function economyPage(x=s){return x.econ==='EC'||/^EC-0[1-6]$/.test(x.clip||'')}
function emptySpace(){return mem.profile?.space==='空白'}
function openStudy(){return !classroomRestricted()&&!mem.lock&&!mem.blocked&&!mem.b.post&&!restricted()&&!emptySpace()&&!mem.proof?.cut}
function stopScreen(){
 const closed=mem.blocked==='game',message=({
  cutoff:'局间许可已到期，19:03 起停止辅助。',coach:'当前席位不提供局间辅助。',
  pause:'对局暂停期间仍停止辅助。',revoked:'当前内容不可用'
 })[mem.closedReason]||'下一局已开始，19:02:30 起停止局间辅助。';
 const controls=closed?btn('模拟赛后重新核权','postSeries',{},'primary'):btn('重新进入公开示例','restart',{},'primary');
 app.innerHTML='<main id="main" class="frame dark reset" tabindex="-1">'+icon('academy',44)+'<p class="eyebrow">帝国学院　合成演示</p><h1>当前内容不可用</h1>'+(closed?'<p>'+message+'</p>':'')+'<div class="bar">'+controls+'</div></main>';
 document.body.classList.remove('day');scrollTo(0,0);reveal(primaryTitle());
}
function paint(frame=null,target='',keepPanel=false){
 if(!keepPanel)dismiss();
 say('');lockPage();
 for(const [key,cls] of Object.entries({large:'large',motion:'reduced',list:'lists',compact:'compact'}))
  document.documentElement.classList.toggle(cls,!!pref[key]&&(key!=='compact'||!pref.large));
 document.title=mem.blocked?'帝国学院 · 内容不可用':pages[s.page[0]]+' · 帝国学院';
 if(mem.blocked)return stopScreen();
 if(Trials.render?.())return;
 if(s.page[0]==='W')Trials.wRevalidate?.(s);
 const key=s.page[0],mod=mods[key],dark=key==='M',nav=navHtml();
 const empty=emptySpace(),econ=!empty&&openStudy()&&economyPage();
 const limited=classroomRestricted();
 const suffix=!limited&&typeof sharedLabel==='function'?sharedLabel():'';
 const label=s.recordReview?'西坡 · 赛后复习':empty?'空工作区':econ?(s.ecTask?'独立题 · 合成教学':'EC1 · 合成教学'):mod.context(s);
 const scope=limited?(Trials.lessonSeat()==='screen'?'仅投屏':'限本房'):empty?'':mem.b.post?'赛后只读':mem.lock?'限本轮题面':restricted()?'限当时可知':'获准教学';
 const context=[label,suffix,scope].filter(Boolean).join(' · ');
 const hasOrigin=openStudy()&&!econ&&s.origin!=null&&s.page!=='M04',
  actual=hasOrigin&&s.page==='B02'&&s.mode!=='solo',
  same=actual&&s.origin===1540&&s.originAtom==='E08.start'&&s.originSpot==='W'&&(!s.originHorse||s.originHorse==='0'),
  prev=idx>0&&!mem.lock&&!limited;
 const controls=(hasOrigin?btn(same?'回原事件 · 同为实启 25:40':'回原事件 '+clock(s.origin),'origin',{},'quiet'):'')+
   (actual&&!same?btn('定位实启 25:40','actual',{},'quiet'):'')+
   (restricted()&&s.page!=='M04'?btn('返回观察者','observe',{},'quiet'):'')+
   (mem.sealed?btn('申请揭晓','unseal',{},'quiet'):'');
 const view=s.recordReview?readStudy():empty?sharedEmpty():econ?(Trials.ecView?.(s)||''):mod.view(s);
 const top=limited?'<header class="mast dark"><div class="frame row-top"><span class="brand">'+icon('academy',32)+' 帝国学院</span><div class="tools"><span class="demo">合成演示</span><button type="button" class="access" data-a="access" aria-label="阅读偏好">'+icon('settings')+'</button></div></div></header>':mem.b.post?'<header class="mast dark"><div class="frame row-top"><span class="brand">'+icon('academy',32)+' 帝国学院</span><span class="demo">合成演示 · 赛后只读</span></div></header>':'<header class="mast dark"><div class="frame row-top"><a class="brand" href="#M01" data-a="home" data-id="M">'+icon('academy',32)+'<span>帝国学院</span></a><nav id="primary-nav" class="top" aria-label="一级导航">'+nav+'</nav><div class="tools"><span class="demo">合成演示</span><button type="button" class="find" data-a="find" aria-label="搜索">'+icon('search')+'</button><button type="button" class="access" data-a="access" aria-label="资料范围与设置">'+icon('settings')+'<span>资料范围</span></button></div></div></header>';
 app.innerHTML=top+
 '<div class="context dark"><div class="frame row-sub">'+(prev?'<button type="button" class="back" data-a="back" aria-label="返回上页">'+icon('back',18)+'<span>上一步</span></button>':'')+'<span class="ctx">'+esc(context)+'</span><div class="bar">'+controls+'</div></div></div>'+
 '<main id="main" class="frame mod-'+key.toLowerCase()+' '+(dark?'dark':'light')+'" tabindex="-1">'+(openStudy()&&svPersonal()&&!econ&&!s.recordReview?Trials.bar?.()||'':'')+view+'</main>';
 placeNavigation();
 document.body.classList.toggle('day',!dark);
 if((pref.list||mem.m.mapLost)&&$id('m-sequence'))$id('m-sequence').open=true;
 document.querySelectorAll('[data-roving]').forEach(g=>{
  const bs=[...g.querySelectorAll('button:not([disabled])')];
  const chosen=bs.find(el=>el.getAttribute('aria-pressed')==='true'||el.getAttribute('aria-selected')==='true')||bs[0];
  bs.forEach(el=>el.tabIndex=el===chosen?0:-1)
 });
 if(!empty&&!econ&&!s.recordReview)mod.mount?.(s);
 if(!frame)scrollTo(0,0);
 restore(frame,target);
}

function marker(panel=false){return {gen:generation,i:idx,token:frames[idx].token,panel}}
function stamp(panel=false,closed=false){resting=closed;history.replaceState({...marker(panel),closed},'','#'+s.page)}
function pushMark(panel=false){resting=false;history.pushState(marker(panel),'','#'+s.page)}
function clearHistory(){
 delete mem.dispatch;
 closingMark=blockedBack=null;generation++;idx=0;frames=[{token:next++}];stamp()
}
function remember(traversing=false){
 const frame=snapshot(),prior=frames[idx];
 if(openStudy()){
  if(traversing&&(prior.task||prior.search)){
   // 返回底页、移焦或继续后退都未打开另一行。前进仍按实际出站位置重验。
   frame.taskFocus=prior.taskFocus;
   if(prior.task)frame.task=prior.task;
   if(prior.search)frame.search=prior.search
  }else if(!traversing&&modal.open&&modal.contains(sourceControl())){
   if(layers.at(-1)?.title==='搜索'){
    // 从其他任务切入搜索，只保留当前查询，不复制其他任务的内容和输入。
    const viaSettings=layers.length===2&&layers[0].title==='资料范围与设置';
    saveLayer();frame.search=copy(layers.slice(viaSettings?-2:-1))
   }else{
    // 续读与查证只记获准回位键。不能把原列表和私注复制进页面栈。
    const task=svTaskAnchor(sourceControl());
    if(task)frame.task=task
   }
   if(frame.task||frame.search)frame.taskFocus=frame.focus
  }
 }
 frames[idx]={...frame,token:prior.token}
}
function studyTransition(from,to,kind){
 const fresh=kind==='new'||to.studyNew||to.newJourney;
 delete to.studyNew;delete to.newJourney;
 Trials.studyJourney?.(from,to,fresh?'new':kind)
}
function patch(part,notice='',targetId=''){
 let frame=snapshot();const old=s.pov;
 const fromBody=docked()&&app.contains(document.activeElement);
 const savedOpen=fromBody&&pathTo(opener);
 if(mem.sealed&&part.pov==='post'){
  const chooser=$id('m-pov');if(chooser)chooser.value=old;
  return askReveal()
 }
 const from=s;
 s={...s,...part};
 studyTransition(from,s,old!==s.pov?'new':'patch');
 if(old!==s.pov){
  frame=null;s.origin=s.originSpot=s.originAtom=s.originHorse=null;clearHistory()
 }
 const retain=fromBody&&frame&&frame.s.page===s.page&&openStudy()&&layers.at(-1)?.title==='搜索'&&
  layers.slice(0,-1).every(l=>l.title==='资料范围与设置')&&restoreFind(layers.at(-1));
 paint(frame,targetId,!!retain);if(notice)say(notice);
 if(retain)opener=recover(savedOpen);
 else retireMark()
}
function insideRound(page,opts){
 if(!mem.lock||!opts.kRound||opts.kRound!==(mem.k[mem.lock]?.round||1))return false;
 return page===mem.lock||(opts.kPage===mem.lock&&(page==='M01'||(page==='M04'&&opts.clip==='X06-AB')))
}
function sameClassSeat(page,opts){
 if(!classroomRestricted())return true;
 return opts.kRound===mem.k.K05?.round&&opts.kRole===Trials.lessonSeat?.()&&(
   page==='K05'||(opts.kPage==='K05'&&(page==='M01'||(page==='M04'&&opts.clip==='X06-AB')))
 )
}
function canVisit(page,opts){
 if(mem.blocked||!valid(page)||!sameClassSeat(page,opts))return false;
 if(mem.b.post&&!(page==='B04'||(page==='M02'&&opts.study==='SER-3')||(page==='M04'&&opts.clip==='SER-3'))){
  say('当前内容不可用');return false
 }
 if(mem.lock&&!insideRound(page,opts)){
  const info=Trials.lessonEndText?.(mem.lock)??'<p>退出将放弃本轮，未交草稿会清除。</p>';
  show(info?'退出本轮练习？':'本轮尚未结束',(info||'<p>请先返回原题，等待主持或讲评。</p>')+'<div class="bar">'+btn('留在本轮','close')+(info?btn('确认放弃并离开','abandon',{},'primary'):'')+'</div>');
  asking={page,opts};return false
 }

 const prefix=page==='M05'&&s.pov==='u'&&s.limit===1512&&opts.layer==='L3'&&opts.prefix===true;
 const route=page==='W03'&&opts.topic==='route';
 if(restricted()&&(!(['M04','K02','W02','B02'].includes(page)||prefix||route)||opts.clip||
   economyPage(opts)||opts.mode==='solo'||(opts.pov&&opts.pov!==s.pov)||
   (page==='M04'&&opts.at!=null&&s.limit!=null&&opts.at>s.limit))){
  show('当前仅查看受限视角','<p>请在原时刻重新选择可用视角，再访问其他材料。</p>'+
   (s.wikiCase?btn('回到本例','close'):btn('回到观察者选择','observe',{},'primary')));return false
 }
 if(mem.hide5&&opts.clip==='FG-05/A'){say('当前内容不可用');return false}
 return true
}
function go(page,opts={}){
 if(!canVisit(page,opts))return;
 if(s.outcome==='gap'&&!opts.outcome&&!economyPage(opts)){
  if(page==='M06')opts={outcome:'gap'};
  if(page==='M05')opts={layer:'M7',outcome:'gap'};
  if(page==='M03')opts={stat:'end',outcome:'gap'};
 }
 remember();
 const from=s;
 const {build,pov,limit,origin,originAtom,originSpot,originHorse}=from;
 // 保留可重验任务的浏览器层。先回任务内原行，关层才回来源页。
 const replacePanel=history.state?.panel&&!frames[idx].search&&!frames[idx].task;
 s={page,build,pov,limit,origin,originAtom,originSpot,originHorse,...opts};
 if(economyPage())s.build=s.ecTask?'exercise':'EC1';
 else if(page[0]==='M'||page==='K01'||page==='B01')s.build='G1';
 if(page[0]==='W')Trials.wStamp?.(s);
 // 搜索、个人页与一级入口另开任务。当前证据面板、例局及相邻研究沿同一次查阅核验。
 const fromTask=modal.contains(sourceControl())&&layers.some(l=>['搜索','我的学院','空间与共享','异议与复核'].includes(l.title));
 studyTransition(from,s,fromTask||pov!==s.pov?'new':'go');
 const prefix=restricted()&&pov===s.pov&&!s.wikiCase;
 if(prefix&&from.page!=='M04'&&page!=='M04'&&origin!=null)
  Object.assign(s,{origin,originAtom,originSpot,originHorse});
 const keepsEvent=['M04','W02','W03','K02','B02','W04'].includes(page)||(prefix&&page==='M05'&&s.layer==='L3');
 if(!keepsEvent||s.clip||s.mode==='solo'||economyPage()||s.origin==null)
  s.origin=s.originAtom=s.originSpot=s.originHorse=null;
 lockPage();
 if(pov==='post'&&s.pov!=='post'&&!s.wikiCase)clearHistory();
 else{
  idx++;frames.splice(idx,Infinity,{token:next++});
  if(replacePanel)stamp();else pushMark()
 }
 paint(null,opts.focusId||'')
}
function back(){
 if(modal.open)closePanel();
 else if(mem.lock)canVisit(homes[s.page[0]],{});
 else if(idx>0)history.back()
}

window.addEventListener('popstate',e=>{
 const t=e.state,leavingClosed=resting;
 resting=!!t?.closed;
 if(mem.blocked||!t||t.gen!==generation||frames[t.i]?.token!==t.token){
  blockedBack=null;stamp(modal.open);return
 }
 if(blockedBack){
  const previous=blockedBack;
  if(t.i<idx){history.forward();return}
  if(t.i===idx&&mem.lock&&frames[previous.i]?.token===previous.token){
   // 已在合法题面，本次确认不再压栈。再次按浏览器后退等同取消本层。
   if(modal.open&&asking?.backTo)closePanel(false,true);
   else{
    const dest=frames[previous.i].s;
    canVisit(dest.page,copy(dest));
    if(asking)asking.backTo=previous.token
   }
   blockedBack=null;return
  }
  blockedBack=null
 }
 // 仅在确实遇到相邻同一底页时合并，不能按固定步数跨过其他任务。
 if(t.i===idx&&!modal.open&&!t.panel&&leavingClosed&&!resting){
  if(idx>0)history.back();
  return
 }
 if(resting){
  // 返回曾出站的个人层，仍须按原来处和现权重建。单开未出站的重复位置略过。
  if(frames[idx]?.task&&t.i===idx){t.panel=true;stamp(true)}
  else if(t.i===idx&&!modal.open&&frames[idx+1]){history.forward();return}
  else if(frames[t.i]?.task&&t.i<idx)t.panel=true
 }
 if(t.i===idx&&!t.panel){
  if(closingMark===t.token){
   closingMark=null;
   if(modal.open)pushMark(true)
  }else if(modal.open)closePanel(false,true);
  return
 }
 const frame=frames[t.i];
 if(!frame?.s||!sameClassSeat(frame.s.page,frame.s)){stamp();return}
 if(mem.lock&&!insideRound(frame.s.page,frame.s)){
  // 先沿原栈回到锁题位置，再开确认层。回退途中连续压栈会挤掉真实来处。
  if(t.i<idx){blockedBack=t;history.forward();return}
  stamp();canVisit(frame.s.page,copy(frame.s));
  return
 }
 if(t.i!==idx)remember(true);
 idx=t.i;const from=s;s=copy(frame.s);studyTransition(from,s,'history');
 paint(t.panel&&frame.taskFocus?{...frame,focus:frame.taskFocus}:frame);
 if(t.panel){
  if(openStudy()&&frame.search&&restoreFind()){
   opener=document.activeElement;layers=copy(frame.search);fill(layers.at(-1),true);return
  }
  if(openStudy()&&frame.task){
   opener=document.activeElement;
   if(restoreTask(frame.task)){if(resting)stamp(true);return}
   opener=null
  }
  // 回位授权或材料已失效。本次历史位置降为仍可访问的底页。
  forgetTask(frame);stamp()
 }
});
const pendingLesson=k=>['K04','K05'].find(p=>k?.[p]&&!k[p].revealed&&!k[p].abandoned)||'';
Trials.ownLesson=()=>mem.blocked?'':pendingLesson(mem.k);
Trials.anonymous=()=>mem.profile?.who==='匿名';
function lockPage(){
 if(mem.blocked||emptySpace()||Trials.anonymous()||(s.page!=='K04'&&s.page!=='K05'))return;
 // 同源练习从开题起生效，异域不能借同号任务获取讲评。
 const waiting=Trials.waitingLesson();
 if(waiting&&(!Trials.ownLesson()||waiting!==s.page))return;
 const current=mem.k[s.page]??={round:1,answers:{},revealed:false};
 s.kRound??=current?.round||1;
 mem.lock=current?.revealed||current?.abandoned||s.kRound!==(current?.round||1)?'':s.page;
}

// 演示授权的业务事实独立于历史页。本闭包只留窗口内的合成资料，页面不能用旧帧改写。
// 跨域共用的原件缺项要继续生效。答卷、案件及菜单偏好只交还同一主体在同一空间的记录。
const classroomRestricted=()=>!!Trials.lessonRestricted?.();
const resetMemory=(()=>{
 const byOwner=new Map();
 const identity=p=>JSON.stringify([p.who,p.space]);
 Trials.waitingLesson=()=>{
  const current=identity(svProfile());
  const ignoreSaved=!mem.blocked&&!mem.proof&&!mem.b.post&&!emptySpace();
  const here=Trials.ownLesson();
  if(here)return here;
  for(const [owner,stored] of byOwner){
   if(owner===current&&ignoreSaved)continue;
   const pending=pendingLesson(stored.k);
   if(pending)return pending
  }
  return ''
 };
 const allow=(obj,keys)=>Object.fromEntries(keys.filter(k=>obj?.[k]!==undefined).map(k=>[k,copy(obj[k])]));
 function retain(){
  if(mem.blocked||mem.b.post||mem.proof||emptySpace()||classroomRestricted())return;
  const k=allow(mem.k,['past','hidden07']);
  for(const code of ['K04','K05']){
   const r=mem.k[code];
   if(r)k[code]=allow(r,['round','answers','abandoned','revealed','count','noGrant','note'])
  }
  const b=svMine()?copy({...Trials.teamCapture?.(),...Trials.seriesCapture?.()}):{};
  byOwner.set(identity(svProfile()),{k,b,svRemoved:copy(mem.svRemoved||{}),acceptedStart:mem.acceptedStart});
 }
 return (mode,extra)=>{
  retain();
  let profile=copy(extra.profile||svProfile());
  if(mem.blocked==='expired'&&mode==='public'){
   // 若公开身份本人也有旧答，重开只给无记录的预览。取原卷须另选对应身份。
   const guest=byOwner.get(identity(profile));
   if(guest?.k.K04||guest?.k.K05)profile={who:'匿名',space:'公开'}
  }
  const blocked=['expired','game'].includes(mode)?mode:null;
  const reopen=mode==='listRenewed';
  const hide5=mode==='small'||(!reopen&&!!mem.hide5);
  const m=allow(mem.m,['breach','control','end','noFeedback','mapLost','ecGrant','visitsRev','libraryRev','recovered']);
  if(reopen)m.recovered=true;
  const k=allow(mem.k,['noA','noTeach','refiled','navRev']);
  const canRead=!blocked&&mode!=='post'&&!extra.proof&&profile.space!=='空白';
  const saved=canRead&&byOwner.get(identity(profile));
  const owned=saved?copy(saved):{};
  return {...extra,profile,blocked,hide5,m,w:{},k:{...k,...owned.k},b:owned.b||{},svRemoved:owned.svRemoved,acceptedStart:owned.acceptedStart};
 };
})();
function resetScope(mode,page='M04',extraMem={},extraPage={}){
 const staleStudy=mode==='small'?Trials.studyPending?.():null;
 const fresh=resetMemory(mode,extraMem);
 clearTimeout(lateTimer);say('');app.replaceChildren();document.title='帝国学院';dismiss();s={...base(page),...extraPage};
 mem=fresh;
 // 重验原空间通过后，先回本轮合法座席。清空阅览栈不等于任务结束。
 const pending=Trials.ownLesson();
 if(pending)s={...base(pending),kRound:mem.k[pending].round,kRole:pending==='K04'?'self':'host'};
 Trials.studyJourney?.(null,s,'new');
 if(mode==='post'){mem.b.series={first:'loss',second:'win'};s.postSeries=true;mem.b.post=true}
 clearHistory();paint();
 if(mode==='small'){
  const stale=generation-1;
  say('可见范围已更新，已从第一页重新读取。');
  lateTimer=setTimeout(()=>{if(stale===generation-1&&mem.hide5&&!mem.blocked&&s.page==='M01'){
   $id('late')?.remove();const note=document.createElement('p');note.id='late';note.className='late';note.setAttribute('role','status');
   note.textContent=staleStudy?.()||'原查询的迟到结果已丢弃，列表仍按新范围显示。';$id('main').prepend(note)
  }},550);
 }
}

/*@include shared.inc*/
function settingsHtml(){
 const practice=openStudy()&&svPersonal()&&!economyPage()?'<section><h3>渡口 · 对照练习</h3><div class="bar">'+
  (Trials.open?btn('核对凭据','proofOpen'):'')+btn('只看当时 · 换一份记录','sealedMenu')+'</div></section>':'';
 return accessHtml()+practice
}
function sealedMenu(){
 show('只看当时的选择','<p>三份合成记录在 A 席收到消息前后给出同样的材料。先按当时所知试算，再单独申请查看赛后记录。</p><p>切换会清除本窗口的试算和返回位置。已看过的题仅作复习。</p><div class="bar">'+
  ['一','二','三'].map((k,i)=>btn('练习册'+k,'sealed',{id:i})).join('')+'</div>')
}
function askReveal(){
 if(!mem.sealed)return;
 show('查看这份记录的赛后资料？','<p>这会结束本次限时点阅读，按新取得的教学许可查实启。看过的记录只供复习。</p><div class="bar">'+
  btn('继续试算','close')+btn('另取赛后许可','readActual',{},'primary')+'</div>')
}
function revealStudy(){
 if(!mem.sealed)return;
 // 练习只持记录索引。另取赛后许可时才读取该份合成原件的实启字段。
 const record={began:[1531000,1547000,null][mem.sealed.slot]};
 resetScope('read','M04',{profile:mem.profile,hide5:mem.hide5,revealedRecord:record},{recordReview:true});
}
function readStudy(){
 const {began}=mem.revealedRecord;
 const line=began==null?'实启缺证，不能判断实际何时离岗。':
  '实际启动 '+clock(began/1000)+'，比最迟启动晚 '+((began-1518000)/1000)+' 秒。';
 return '<section class="stack"><p class="eyebrow">赛后 · 合成练习 · A 席</p><h1>西坡四骑何时动身</h1><p>'+line+'</p><p>核对记录中的启动字段。给定 26:00 截止和 42 秒路时，最迟应在 25:18 启动。到场和实际路线均需另查。</p><p>这是独立练习，不改写渡口原局。已登记本窗口的揭晓，本题仅供复习。</p><div class="bar">'+btn('换一份练习','sealedMenu')+btn('回公开示例','restart')+'</div></section>'
}

function actRoot(a,d,el,e){
 if(mem.blocked&&!(mem.blocked==='game'?a==='postSeries':a==='restart'))return;
 if(classroomRestricted()&&['home','find','lookup','desk','share','verify','proofOpen','restart','shrink','reopenList'].includes(a))return;
 /*@include shared-actions.inc*/
 if(Trials.act?.(a,d,el,e))return;
 switch(a){
 case 'skip':reveal(primaryTitle());break;
 case 'skipNav':$id('primary-nav')?.querySelector('a')?.focus();break;
 case 'goto':go(d.page,JSON.parse(d.opts||'{}'));break;
 case 'home':go(homes[d.id],{build:'G1',pov:'post',limit:null,origin:null,newJourney:true});break;
 case 'back':back();break;
 case 'abandon':{
  const dest=asking,key=mem.lock;
  if(!dest||!key)return;
  if(Trials.lessonEnd){if(!Trials.lessonEnd(key))return}
  else mem.k[key]={...mem.k[key],abandoned:true};
  mem.lock='';dismiss();
  if(dest.backTo&&frames[idx-1]?.token===dest.backTo){
   remember();history.back()
  }else go(dest.page,dest.opts);
  break
 }
 case 'discardPanel':closePanel(true);break;
 case 'closeAllPanels':closeAllPanels();break;
 case 'dropChanges':layers.pop();closePanel(true);break;
 case 'close':closePanel();break;
 case 'access':if(layers.at(-1)?.title==='资料范围与设置')closePanel();else show('资料范围与设置',settingsHtml());break;
 case 'pref':{
  pref[d.id]=!pref[d.id];
  const saved=layers.slice(0,-1),frame=snapshot();
  paint(frame);opener=document.activeElement;
  layers=[...saved,{title:'资料范围与设置',html:settingsHtml()}];fill(layers.at(-1));
  reveal(bodyPanel.querySelector('[data-a=pref][data-id="'+d.id+'"]'));break
 }
 case 'proofOpen':if(openStudy())Trials.open?.();break;
 case 'sealedMenu':if(openStudy())sealedMenu();break;
 case 'sealed':if(openStudy()&&/^[012]$/.test(d.id)){
  resetScope('practice','M04',{profile:mem.profile,hide5:mem.hide5,sealed:{slot:Number(d.id)}},
   {pov:'u',at:1512,limit:1512,spot:'F'});
 }break;
 case 'unseal':askReveal();break;
 case 'readActual':revealStudy();break;
 case 'actual':go('M04',{at:1540,spot:'W',atom:'E08.start',build:'G1',origin:null,focusId:'m-event'});break;
 case 'origin':go('M04',Trials.matchReturn?.(s)||{lostMatch:true});break;
 case 'observe':go('M04',Trials.matchObserver?.(s)||{lostMatch:true,at:s.limit??1512,origin:null});break;
 case 'shrink':resetScope('small','M01',{profile:mem.profile});break;
 case 'reopenList':resetScope('listRenewed','M01');break;
 case 'expire':resetScope('expired');break;
 case 'startGame':resetScope('game','B04',{closedReason:d.id});break;
 case 'postSeries':resetScope('post','B04');break;
 case 'restart':
  // 失权后的公开入口没有上一次的教学许可。重新认领本人档案须另行选择并重核。
  resetScope('public','M04',mem.blocked==='expired'?{profile:{who:'访客乙',space:'公开'}}:{});
  break;
 default:mods[s.page[0]]?.act?.(a,{...el.dataset},el,e);
 }
}
for(const [type,sel] of [['click','[data-a]'],['change','[data-a]'],['submit','form[data-a]'],['input','[data-live]']]){
 document.addEventListener(type,e=>{
  if(e.isComposing||!(e.target instanceof Element))return;
  const el=e.target.closest(sel);
  if(!el)return;
  if(type==='click'&&el.matches('input,textarea,select,form'))return;
  if(type==='change'&&!el.matches('input,select,textarea'))return;
  if(type==='click'&&el.matches('a')&&(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey))return;
  if(type==='submit'||type==='click')e.preventDefault();
  if(type==='click'&&el.matches('button,a')&&document.activeElement!==el)el.focus({preventScroll:true});
  // 浏览器点按不一定把焦点交给按钮。只在本次同步分发内持有实际动作。
  const previous=actuation;
  actuation=type==='click'?el:null;
  try{actRoot(type==='input'?el.dataset.live:el.dataset.a,el.dataset,el,e)}
  finally{actuation=previous}
 })
}
document.addEventListener('keydown',e=>{
 if(e.isComposing||e.altKey||e.ctrlKey||e.metaKey)return;
 if(!modal.open&&!classroomRestricted()&&e.key==='/'&&!e.shiftKey&&!e.repeat&&!e.target.closest('input,textarea,select,form,[contenteditable]')){
  const search=app.querySelector('.tools [data-a=find]');
  if(enabledOnScreen(search)){e.preventDefault();reveal(search);find()}
  return
 }
 if(modal.open&&e.key==='Escape'){e.preventDefault();closePanel();return}
 if(modal.open&&!docked()&&e.key==='Tab'){cyclePanel(e);return}
 const g=e.target.closest('[data-roving]');if(!g||!e.target.matches('button'))return;
 let list=[...g.querySelectorAll('button:enabled')].filter(enabledOnScreen),n=list.indexOf(e.target);
 if(['ArrowRight','ArrowDown'].includes(e.key))n++;
 else if(['ArrowLeft','ArrowUp'].includes(e.key))n--;
 else if(e.key==='Home')n=0;else if(e.key==='End')n=list.length-1;else return;
 e.preventDefault();list.forEach(b=>b.tabIndex=-1);let b=list[(n+list.length)%list.length];b.tabIndex=0;reveal(b)
});
function start(){
 history.scrollRestoration='manual';
 const p=location.hash.slice(1);s=base(valid(p)?p:Object.hasOwn(homes,p)?homes[p]:'M04');
 studyTransition(null,s,'new');clearHistory();paint()
}
