/* 帝国学院 · 009 · 13C1 */
(()=>{
'use strict';
const pages = {M01:'比赛库',M02:'系列赛',M03:'双方概览',M04:'时刻工作台',M05:'分层分析',M06:'报告',M07:'跨局研究'};
const lessons = {'X06-AB':'双线任务',E:'经济转兵',W:'多轮施压'};
const names = {W:'西坡',F:'渡口',S:'南外路',G:'东门'};
const views = {post:'赛后全图',u:'A 当时可知',b:'B 当时可知',other:'无收报依据'};
const pad=x=>String(x).padStart(2,'0'), time=t=>pad(Math.floor(t/60))+':'+pad(t%60);
const signed=n=>n>0?'+'+n:String(n).replace('-','−');
const all=(a,f)=>a.map(f).join('');
const group=(field,labels,value,desc)=>`<div class="bar m-pick" role="group" data-roving aria-label="${esc(desc)}">${all(Object.entries(labels),([id,name])=>`<button type="button" data-a="mSet" data-key="${field}" data-id="${esc(id)}" aria-pressed="${id===String(value)}">${esc(name)}</button>`)}</div>`;
const top=(title,kicker,tail='')=>`<div class="split m-heading"><div><div class="eyebrow">${esc(kicker)}</div><h1>${esc(title)}</h1></div>${tail}</div>`;
const opts=(labels,value)=>all(Object.entries(labels),([x,name])=>`<option value="${esc(x)}"${String(value)===x?' selected':''}>${esc(name)}</option>`);
const info=data=>`<dl class="m-data">${all(data,([k,v])=>`<div><dt>${esc(k)}</dt><dd>${esc(v)}</dd></div>`)}</dl>`;
const note=str=>`<p class="m-note">${esc(str)}</p>`;
const bar=(...items)=>`<div class="bar">${items.join('')}</div>`;
const chapter=(id,title,body)=>`<details id="m-${id}"><summary>${esc(title)}</summary>${body}</details>`;
const lessonLinks=()=>bar(...Object.entries(lessons).map(([clip,title])=>clip==='X06-AB'?jump(title,'M04',{clip,origin:null}):jump(title,'M05',{econ:'EC',ecTask:clip==='E'?'E2':'W1',origin:null})));
const events=[
 [1420,'首轮冲车抵门','观测','G','E04.first','B · r1、r2','第一批到达东门。另有同代门耐久读数 1600。'],
 [1458,'第二批续投下令','命令','','E04.order','B · p2','后续器械已下令生产。r3 另已待命，不能据此认定开工时刻或所在位置。'],
 [1464,'末车 r2 被毁','观测','G','E05.destroy','A · a5～a8','出击队摧毁 B 的 r2，距续投令 6 秒。另一辆 r1 在 24:08 被毁。'],
 [1488,'交接计划生效','任务','G','E06.a','A · a9～a12','四骑最迟 26:00 整队到东门内侧交接，允许等时。'],
 [1490,'发现西坡四骑','观测','W','E07.scout','B · 侦察','B 先前看到东门反击，这一次在西坡看到四骑。'],
 [1496,'护卫还是分兵','选择','F','E07.free','B · b4～b6','三骑能加到门前护卫，也能去占渡口。同一批不能两用。护卫 h 另计。'],
 [1496,'派三骑去渡口','命令','F','E07.commit','B · b4～b6','B 下达占渡任务，限制通行。仅有派令还不能确认抵达或协同。'],
 [1510,'侦察单位看到动向','观测','F','E06.seen','A · 侦察','三骑向渡口移动。这里只确认原观察，尚不能计入决策端。'],
 [1512,'四骑还有 6 秒可动身','收报','F','E06.d','A · 决策端','首报已有效送达，先于同刻决定。四骑可调，外路行程含整队启动。'],
 [1518,'外路最晚启动','计算界','S','E06.b','A · a9～a12','现在整队出发，按 42 秒行程预计 26:00 交接，恰好压线。'],
 [1534,'渡口已被控制','观测','F','E07.block','B · 渡口','B 控制渡口，近路阻断。尚无 A 收到确认的依据。'],
 [1536,'封路确认送达','收报','F','E07.receipt','A · 决策端','A 刚确认近路封锁。距外路最迟启动已过 18 秒。截止后通行未定。'],
 [1540,'四骑接到回防令','命令','W','E08.order','A · a9～a12','① 下令。此前从 25:12 起至此刻前，完整任务窗查无回防令。'],
 [1540,'回防令受理','受理','W','E08.accept','A · a9～a12','② 受理。与下令、启动各自登记，三项同刻有先后。'],
 [1540,'四骑从西坡实启','实启','W','E08.start','A · a9～a12','③ 实际启动。行军记录另证选择南外路，不能由两端时刻推定路线。'],
 [1550,'第二波压门','观测','G','E09.attack','B · r3、r4、h','第二波接触东门，距上一批接触 130 秒。相隔时间不能当作停战时间。'],
 [1560,'整队交接目标','计算界','G','E06.a:due','A · a9～a12','24:48 已定东门内侧整队交接。须另查实际是否到齐。'],
 [1570,'东门被突破','观测','G','E09.breach','B · 东门','B 取得入口控制。城门旧损、第二轮强度也可能影响结果。'],
 [1582,'四骑抵达东门内侧','到场','G','E08.arrive','A · a9～a12','到齐地点是东门 G 内侧。手选镜头不改实到地点。提前到场能否守住仍待证。']
];
const mAtom=e=>e[4].split(':')[0];
const mClock=st=>st.at??1512;
const mBlocked=st=>st.pov==='post'?mem.m.control!==false&&mClock(st)>=1534&&mClock(st)<1590:st.pov==='u'&&mClock(st)===1536;
const mCanRead=(st,e)=>{
 const [at,,,,key]=e;
 if(st.pov==='post')return !(key==='E09.breach'&&mem.m.breach===false||key==='E07.block'&&mem.m.control===false);
 if(at>Math.min(mClock(st),st.limit??mClock(st)))return false;
 if(st.pov==='u')return [1488,1512,1518,1536].includes(at);
 return st.pov==='b'&&['E07.scout','E07.free','E07.commit'].includes(key);
};
function visible(st){return events.filter(e=>mCanRead(st,e))}
// 返回键带原同刻子项、观察区和成员。地图连通材料是当前的供给，历史帧不能补回它。
function mReturnKey(at,key,place,member){
 const records=events.filter(e=>e[0]===at&&mCanRead({pov:'post'},e));
 const record=key?records.find(e=>e[4]===key):records.length===1?records[0]:null;
 const horse=String(member??'0');
 if(!record||!['0','9','10','11','12'].includes(horse)||(at<1512&&horse!=='0'))return null;
 const spot=place||record[3];
 if(spot&&!Object.hasOwn(names,spot))return null;
 return {origin:at,originAtom:record[4],originSpot:spot,originHorse:horse};
}
Trials.matchOrigin=st=>{
 if(!st||st.lostMatch||st.generationGap||st.wikiCase||st.clip||st.econ||st.pov&&st.pov!=='post')return null;
 if(st.page==='M04'&&!st.returnAnchor){
  const e=anchor(st);
  return e[4]?mReturnKey(e[0],e[4],st.spot,e[0]>=1512?st.horse:null):null;
 }
 return mReturnKey(st.origin,st.originAtom,st.originSpot,st.originHorse);
};
Trials.matchReturn=st=>{
 const key=Trials.matchOrigin(st);
 return !key?{lostMatch:true,build:'G1',origin:null}:{at:key.origin,atom:key.originAtom,spot:key.originSpot,
  horse:key.originHorse,build:'G1',origin:null,focusId:'m-event'};
};
// 受限回查只核当前席位可读的记录，不借用赛后索引。无收报轨仍可回到原镜头。
Trials.matchObserver=st=>{
 const {pov,limit}=st;
 const base={pov,limit,at:limit,origin:null,build:'G1'};
 const unavailable={...base,lostMatch:true};
 // G2 可以是另行试算的条件，原席轨仍只认 FG-01 的 G1。
 const comparing=st.build==='G2'&&['W02','W03','K02','B02'].includes(st.page);
 if(!['u','b','other'].includes(pov)||!Number.isInteger(limit)||st.build!=='G1'&&!comparing||st.clip||st.econ||st.wikiCase||st.generationGap||st.lostMatch)return unavailable;
 if(st.page==='M03'&&pov==='u'&&limit===1512&&st.at===1512)
  return {...base,atom:'E06.d',spot:'F',horse:'0',focusId:'m-event'};
 const local=st.page==='M04', current=local?anchor(st):null;
 const at=local?current[0]:st.origin, atom=local?current[4]:st.originAtom;
 const spot=local?st.spot||current[3]:st.originSpot, horse=local?String(at>=1512&&st.horse||'0'):st.originHorse;
 if(at!==limit||spot!==''&&!Object.hasOwn(names,spot)||!['0','9','10','11','12'].includes(horse))return unavailable;
 if(horse!=='0'&&(pov!=='u'||at<1512))return unavailable;
 if(!local&&pov!=='other'&&!(pov==='u'&&at===1512&&atom==='E06.d'))return unavailable;
 const e=anchor({...base,atom});
 if(atom!==e[4]||!atom&&pov!=='other'&&!(pov==='u'&&at===1534))return unavailable;
 return {...base,atom,spot,horse,focusId:pov==='other'?'m-pov':'m-event'};
};
function anchor(st){
 const at=mClock(st),several=visible(st).filter(e=>e[0]===at);
 if(st.atom||several.length){
  const x=st.atom?several.find(e=>e[4]===st.atom):several.find(e=>e[4]==='E08.start')||several[0];
  if(x)return x;
 }
 if(st.pov==='other')return [at,'只有路线条件','缺收报','','','观察者','缺收报与释放记录，无法确认启动窗口。'];
 if(st.pov==='u'&&at===1534)return [at,'通行状态待核','暂无新消息','F','','A · 决策端','此前只知三骑朝渡口移动，此刻没有新的通行确认。'];
 return [at,'此刻没有可用事件','缺轨','','','待核','缺当前子项。可重选有证据的事件，不补画两点之间的位置。'];
}
function mPlace(st,spot){
 const t=mClock(st), a=st.pov==='u'||st.pov==='post',b=st.pov==='b';
 switch(spot){
 case 'F':return st.pov==='post'&&t===1582?'渡口是当前镜头。四骑到齐东门内侧，是否途经渡口待核。':mBlocked(st)?'近路封锁。不能按 18 秒通行。':a&&t===1512?'当时可用，持续通行待核。':b?'候选占领点，能否控制尚待核。':'此刻通行情况待核。';
 case 'W':return t===1540&&['E08.order','E08.accept'].includes(st.atom)?'此项只核令与受理，实启分列。':a&&t>=1540?'四骑已离开，原岗损失待核。':a&&t>=1512?'四骑可调。是否有可靠替班待核。':b?'观察到四骑。':'西侧起点。';
 case 'G':return a&&t===1582?'四骑已到内侧。':a&&t>=1488?'东门内侧整队交接目标 26:00。':'路线终点。';
 case 'S':return a&&t>=1512?'南侧外路。原计划只保证截止前通行。':'经南侧去东门。';
 default:return '这条记录没有精确位置。';
 }
}
function mWhich(st,spot){
 const selected=anchor(st), related=visible(st).filter(e=>e[3]===spot&&(e[0]<mClock(st)||e[0]===mClock(st)&&events.indexOf(e)<=events.indexOf(selected)));
 return `<div class="m-site"><h3>镜头 · ${spot} ${names[spot]}</h3>${note(mPlace(st,spot))}${related.length?chapter('related','查本地已知事件',bar(...related.map(e=>btn(time(e[0])+' '+e[1],'mPick',{id:e[4]},'quiet')))):''}</div>`;
}
function mAxis(st,list){
 const lo=list[0]?.[0]??0,hi=Math.max(mClock(st),list.at(-1)?.[0]??0,lo+1);
 return {lo,hi};
}
const mEventName={
 'E04.first':'首轮抵门','E04.order':'续投下令','E05.destroy':'末车被毁','E06.a':'交接计划',
 'E07.scout':'发现四骑','E07.free':'分兵选择','E07.commit':'分兵令','E06.seen':'侦察发现',
 'E06.d':'动向送达','E06.b':'外路时限','E07.block':'渡口受控','E07.receipt':'确认封路',
 'E08.order':'回防令','E08.accept':'受理','E08.start':'实际启动','E09.attack':'再压东门',
 'E06.a:due':'交接目标','E09.breach':'破口','E08.arrive':'东门到齐'
};
function rail(st,e){
 const list=visible(st),at=e[0],key=e[4];
 if(!list.length)return note('这里没有可用事件轨。');
 const {lo,hi}=mAxis(st,list), pct=t=>((t-lo)*100/(hi-lo)).toFixed(3)+'%';
 const idx=list.indexOf(e), prev=idx>=0?list[idx-1]:list.filter(x=>x[0]<at).pop(), next=idx>=0?list[idx+1]:list.find(x=>x[0]>at);
 const step=(ev,label,dir)=>`<button type="button" ${ev?'data-a="mPick" data-id="'+ev[4]+'"':'disabled'} id="m-${dir}" aria-label="${label}">${icon(dir,18)}<span>${label}</span></button>`;
 const pickList=idx>=0?list:[...list,e].sort((x,y)=>x[0]-y[0]);
 const ticks=all(list,([t,,kind,,k])=>`<i style="left:${pct(t)}" class="${k===key?'m-now ':''}${kind==='命令'?'m-order':kind==='计算界'?'m-bound':''}"></i>`);
 const rows=all(list,([t,title,kind,place,id,subject])=>`<button type="button" data-a="mPick" data-id="${id}" aria-pressed="${id===key}"><span>${time(t)}</span><span>${title}<small>${subject} · ${place||'位置待核'}</small></span><small>${kind}<br>${id.split(':')[0]}</small></button>`);
 const rk=st.pov==='b'?'':`<div class="m-route-pair">${routeKey('S',st.pov==='u'&&at<1512?'耗时待核':'通畅时 42 秒')}${routeKey('F',mBlocked(st)?'近路封锁':'全程通行待核')}</div>`;
 return `<section class="m-rail" aria-label="事件顺序">
 <div class="m-prevnext">${step(prev,'上一事件','back')}<select aria-label="选择事件" data-a="mPick" id="m-event">${opts(Object.fromEntries(pickList.map(([t,title,,,k])=>[k,time(t)+'  '+(mEventName[k]||'本刻待核')])),key)}</select>${step(next,'下一事件','next')}</div>
 ${hi>lo+1?`<div class="m-track" aria-hidden="true" data-graphic><div data-a="mRail">${ticks}<b style="left:${pct(at)}"></b></div>
 <footer><span>${time(lo)}</span><span>● 记录　⚑ 命令　□ 计算界</span><span>${time(hi)}</span></footer></div>`:''}
 <details id="m-sequence" ${pref.list||mem.m.mapLost?'open':''}><summary>逐条看事件 · ${list.length} 条</summary>
 ${rk}${note('事件顺序 · 同刻无先序记录时不推断先后。点选查本项与缺口。')}
 <div class="m-sequence">${rows}</div></details>
 ${st.pov==='post'?chapter('time','键入时刻',`<label for="m-clock">片段内游戏钟，分:秒</label><div class="bar"><input id="m-clock" value="${time(at)}" size="7" maxlength="5">${btn('查这个时刻','mSeek')}</div><p role="alert" id="m-clock-error"></p>`):''}
 </section>`;
}
function mRouteProof(){
 return info([['E06.a','24:48 已定东门内侧整队交接，26:00 到齐仍算按期'],['E06.b','南外路含整队启动共 42 秒，通畅保证至截止'],['E06.c','西坡四骑 25:12 可调，替班未证'],['E06.d/receipt','25:12 送达有效，先于同刻决定'],['首次余量','1560 − 42 − 1512 ＝ 6 秒']]);
}
function mActionSteps(){
 return chapter('march','查行动轨 · 四项登记',`<div class="m-sequence">${all(events.filter(e=>e[4].startsWith('E08.')),e=>`<button type="button" data-a="mPick" data-id="${e[4]}" aria-pressed="${anchor(s)[4]===e[4]}"><span>${time(e[0])}</span><span>${e[1]}</span><small>${e[4]}</small></button>`)}</div>`+
 note('四骑是同一项任务。E08.sequence 证明同刻先下令、再受理、后启动。E08.start 记选南外路 S，E08.journey 记途中无中断，没有中途坐标。'));
}
function mSignal(st,e,reference='reference'){
 const at=e[0],after=st.pov==='post',control=mem.m.control!==false,breach=mem.m.breach!==false;
 if(st.pov==='other')return note('路线只能作有条件的比较。');
 if(!e[4]&&st.pov==='post')return '';
 if(st.pov==='b')return note('B 只见自身侦察与任务，无法确认对手的计划。');
 if(at===1582&&after)return info([['整队实到','26:22 · arrived'],['相对交接','26:00 · 晚 22 秒'],['相对破口',breach?'26:10 · 晚 12 秒':'缺破口记录，待核']])+
 chapter(reference,'比什么晚',note('交接计划 E06.a 要求整队到东门内侧。1582 − 1560 ＝ 22 秒。')+note(breach?'E09.breach 单独记下破口，1582 − 1570 ＝ 12 秒。':'仍可核交接差，不能据其他事件推算破口差。'));
 if(at===1550)return note(control?'控渡与压门重合 20 秒。没有直接拦截证据。':'缺控制轨，重合时长待核。');
 if(at===1540)return info([['登记',({ 'E08.order':'① 下令 · issued','E08.accept':'② 受理 · accepted','E08.start':'③ 实启 · started'})[e[4]]||'缺件'],['整队交接','26:00 · 允许等时']]);
 if(at>=1512&&at<1540)return info([['整队交接','26:00 · 允许等时'],['外路最晚','25:18'],[at>1518?'已超时':'现在出发余量',Math.abs(1518-at)+' 秒']]);
 return '';
}
function mReferenceLinks(st,e){
 if(!e[4])return '';
 const atom=mAtom(e), r=REPORT.layers.find(row=>row['逐件回查'].split(' ').includes(atom)&&['renew','accept','start','order','arrival','overlap','interval','slack'].includes(row['实例键'])&&!(row['实例键']==='overlap'&&mem.m.control===false));
 const claim=r?.['落句']||REPORT.claims.find(row=>row.support===atom)?.claim||REPORT.claims.find(row=>row.support.split(' ').includes(atom)&&mrValid(row))?.claim;
 const send={atom,claim,sentence:claim?.split('.')[0],ch:claim?.slice(1,2),build:'G1',origin:null};
 return bar(...[r?jump('查该项分析','M05',{...send,layer:r['层'],instance:r['实例键']},'quiet'):'',claim?jump('查关联原句','M06',send,'quiet'):'',jump('查原件字段','M04',{...send,clip:atom.split('.')[0]},'quiet')]);
}
function mWithdraw(st){
 return chapter('remove','查缺证时能判断什么',bar(st.pov==='post'&&svPersonal()?btn('核查证据范围','proofReview'):'',btn(mem.m.breach===false?'恢复破口记录':'移除破口记录','mBreach'),btn(mem.m.control===false?'恢复控制轨':'移除控制轨','mControl'))+mEndButtons());
}
function mEndButtons(){
 const k=mem.m.end||'ok';
 return bar(k!=='gap'&&k!=='none'?btn('移除结束记录','mEnd',{id:'gap'}):'',k!=='none'?btn('移除整份结算','mEnd',{id:'none'}):'',k!=='ok'?btn('恢复结算并重配','mEnd',{id:'ok'}):'');
}
function mObjects(st,e){
 const at=e[0], a=st.pov==='u'||st.pov==='post';
 if(!a||at<1512)return '';
 const horse=st.horse, label=horse&&horse!=='0'?'a'+horse+' · 首代':'整队 · 首代';
 const choices={0:'整队',9:'a9',10:'a10',11:'a11',12:'a12'};
 const state=st.generationGap?'对象已换代。停止跟随，保留原代事件。':at>=1582?'已到东门 G 内侧。':at===1540?(e[4]==='E08.start'?'从西坡 W 启动。':'同刻先查命令，实启另见登记。'):at>1540?'途中没有坐标。':'西坡 W 可调，原岗替班未证。';
 const known=visible(st).filter(x=>x[4].startsWith('E08.')&&(x[0]<at||x[0]===at&&events.indexOf(x)<=events.indexOf(e)));
 return chapter('objects','查四骑 · a9～a12 首代',group('horse',choices,horse||'0','查看同代成员')+
 `<p class="m-object-state">${label} · ${time(at)} · ${state}</p>`+
 (st.generationGap?'':bar(...known.map(x=>btn(time(x[0])+' '+x[1],'mPick',{id:x[4]},'quiet'))))+
 (st.pov==='post'?bar(btn(st.generationGap?'回原代核对':'试换同号下一代','mGeneration')):''));
}
function stage(st){
 if(st.lostMatch)return top('请重新选择原事件','双汊渡口 · '+views[st.pov])+note('无法核实原来的事件、人物或观察位置。请从可读事件中另选一项。')+
   bar(...visible(st).map(e=>jump(time(e[0])+' '+e[1],'M04',{at:e[0],atom:e[4],origin:null,focusId:'m-event'})));
 if(st.wikiCase)return st.wikiCase==='case1'&&st.at===1512&&st.limit===1512&&st.build==='G1'&&st.pov==='u'?top('资料例局 · 同代观察','独立材料 · case1')+info([['构建','G1'],['席位','seat1'],['地图','map1'],['对象','lead 第 2 代'],['轨道','observed'],['时刻','1512000 ms'],['截止','1512000 ms']])+note('仅查该席本窗。上一步回原词条。'):note('当前内容不可用。');
 if(st.clip&&cards[st.clip])return dossier(st.clip);
 if(st.clip)return exercise(st);
 const e=anchor(st),[at,title,kind,place,key,subject,comment]=e, pov=st.pov, post=pov==='post', spot=st.spot||place;
 const member=at>=1512&&st.horse&&st.horse!=='0'&&!st.generationGap?'a'+st.horse:'';
 const outgoing={origin:at,originSpot:spot,originAtom:key,originHorse:member?st.horse:'0',build:'G1'};
 const choices=all(Object.entries(names),([id,label])=>`<button type="button" data-a="mSpot" data-id="${id}" aria-pressed="${spot===id}"><b>${id}</b>${label}</button>`);
 const prefix=pov==='u'&&at===1512;
 const menus=mem.sealed?{u:views.u,post:'申请赛后核对'}:views;
 const canRoute=((post&&!!key)||prefix||pov==='other')&&!st.generationGap;
 return `<div class="m-stage ${at===1582&&post?'m-arrival':''} ${st.wide?'m-wide':''}">
 <div class="m-score"><div><strong>● 法兰克</strong><span>玩家一 · A</span></div><div><time>${time(at)}</time><h1>双汊渡口</h1></div><div><strong>不列颠 ◆</strong><span>玩家二 · B</span></div></div>
 <div class="m-view split"><label>${icon('eye',19)}<select id="m-pov" data-a="mPov" aria-label="观察视角">${opts(menus,pov)}</select></label>
 ${btn(st.wide?'展开检查器':'收起检查器','mWide',{},'quiet m-widectl')}</div>
 <div class="m-scene">${mem.m.mapLost?note('已停在最后选中点。缺少连通资料，只列获准事件。'):`<div class="m-art">${ferryArt({at,pov,route:spot,blocked:mBlocked(st),showRule:pov!=='b'&&(pov!=='u'||at>=1512)})}</div>`}
 <div class="m-spots" role="group" data-roving aria-label="选择图上地点">${choices}</div></div>
 ${rail(st,e)}
 <aside class="m-inspect">
 <div class="split m-index"><span>${time(at)}　·　${kind}</span><span>${mAtom(e)||'缺项'}</span></div>
 <h2 id="m-title" aria-live="polite" aria-atomic="true">${title}</h2>
 <div class="m-who">${subject}${key.startsWith('E08.')?' · 首代':''}${place?'　'+place+' '+names[place]:''}${member?' · 已选 '+member+' 首代':''}</div>
 <p class="m-comment">${comment}</p>
 ${mSignal(st,e)}
 ${prefix?bar(jump('查当时的选择','M05',{...outgoing,layer:'L3',prefix:true,at:1512,limit:1512},'primary')):''}
 ${bar(btn('查看依据','mProof',{},'primary'),canRoute?jump('查路线','W02',outgoing):'')}
 ${canRoute&&(at>=1512||pov==='other')?`<div class="bar m-next">${jump('核对条件','K02',outgoing,'quiet')}${jump('试算出发','B02',outgoing,'quiet')}</div>`:''}
 ${st.spot?mWhich(st,spot):''}
 ${post?mReferenceLinks(st,e):''}
 ${post&&key.startsWith('E08.')?mActionSteps():''}
 ${mObjects(st,e)}
 ${post?mWithdraw(st)+bar(btn(mem.m.mapLost?'恢复路线示意':'试撤连通资料','mText'),jump('另看转兵回放','M04',{clip:'EC-01',econ:'EC',ecGame:'EC-01',origin:null}))+chapter('cases','更多教学片段',lessonLinks()):note(pov==='other'?'只提供条件路线。':views[pov]+' · 截至 '+time(at))}
 </aside></div>`;
}
function proofPanel(){
 const e=anchor(s),[at,title,kind,place,,subject,comment]=e,proof=mAtom(e);
 const post=s.pov==='post',arrival=post&&proof==='E08.arrive',plan=proof==='E06.a';
 const field=post&&proof&&REPORT.fields.find(f=>f['原子']===proof);
 const parts=[['材料','合成 FG-01 · F1 · G1'],['读取',views[s.pov]],['主体',subject]];
 if(s.horse&&s.horse!=='0'&&at>=1512&&!s.generationGap)parts.push(['已选成员','a'+s.horse+' 首代']);
 parts.push(['定位',proof?proof+' · '+kind:'本刻没有独立记录'],['游戏钟',at*1000+' 毫秒'],
  ['事件区域',arrival||plan?'东门内侧 · G/inside':names[place]||'位置待核']);
 if(s.spot)parts.push(['手选镜头',names[s.spot]]);
 if(field)parts.push([proof,field['原字段及游戏时界']]);
 let extra='';
 if(plan||arrival)parts.push(['交接任务','FG-01/A/1 · a9～a12 首代'],['计划','E06.a → C1.plan · 24:48 立，26:00 到齐仍算按期']);
 if(arrival){
  parts.push(['到场凭据','C3.arrival → proof-arrival → E08/arrival']);
  extra=mSignal(s,e,'proof-reference')+info([['两端实隔','1582000 − 1540000 ＝ 42000 毫秒'],['外路估时','84 单位 ÷ 每秒 2 单位 ＝ 42 秒，含启动']])+
   note('选南外路 S 据 C2.move，途中无中断据 E08.journey。两段时长相等，仍无法判断是否经过渡口。');
 }else if(proof==='E06.d'||proof==='E06.b')extra=mRouteProof();
 else if(post&&proof==='E06.seen')extra=note('仅查原观察 E06.d/observation。要查时龄还需另核同一信号的有效送达和先后。');
 else if(s.pov==='other')extra=note('仅 G1 规则。近路须全程开放，耗时 18 秒。南外路条件耗时 42 秒。');
 show('原始依据 · '+(proof||'无本刻记录'),`<div class="m-proof stack"><h3>${time(at)}　${title}</h3><p>${comment}</p>${info(parts)}${extra}</div>`);
}
/*@include library.inc*/

function mPrefix(st){
 if(st.page==='M03')return top('双汊渡口','FG-01 · G1 · A 本人可知 · 25:12')+note('四骑能调，最迟 26:00 整队到东门内侧交接。对手计划待核。')+jump('进入时刻工作台','M04',{at:1512,limit:1512,atom:'E06.d'},'primary');
 return top('四骑还来得及吗？','双汊渡口 · A 本人可知 · 25:12 · 战术 L3')+`<div class="m-cols"><section class="stack"><h2>能赶上，但只有 6 秒来决定</h2>${mRouteProof()}${note('最晚 25:18 启动，立即出发预计 25:54 到东门内侧。能赶上不等于应当离岗。')}${bar(btn('申请赛后核对','mReveal',{},'primary'))}</section></div>`;
}
function overview(st){
 const tab=st.stat||'age', keep=(mem.m.end||'ok')==='ok', hasResign=mem.m.end!=='none';
 const missing=!!st.noFeedback, capacity=missing?290:300, use=240/capacity;
 const values={age:[['研发开始','07:30','06:50'],['生效','09:40','09:00'],['历时','130 秒','130 秒'],['进入城堡时代','18:40','18:00']],
 wood:[['期初 / 期末','120 / 180 木','未给'],['入账','140 ＋ 160 木','未给'],['支出','100 ＋ 140 木','未给'],['库存净变','+60 木','不可判'],['预留后可用','20 木','不可判']],
 job:[['忙 / 可判','240 / '+capacity+' 设施秒','缺轨'],['利用率',(use*100).toFixed(missing?2:0)+'%','缺轨'],['闲置','50 设施秒','缺轨'],['满人口','30 秒','缺轨'],['队列受阻',missing?'待核':'10 设施秒','缺轨']],
 pop:[['满人口','30 秒','缺轨'],['该窗忙时','50 设施秒','缺轨'],['该窗受阻',missing?'待核':'10 设施秒','缺轨']],
 labor:[['停采','11:08 至 11:38','缺轨'],['停采总量','60 人秒','缺轨'],['历时','30 秒','缺轨'],['木材损失','未知','缺轨']],
 fight:[['第一波','出击 a5～a8','冲车 r1、r2'],['第二波','四骑回援','r3、r4 压门'],['渡口','25:36 确认',mem.m.control===false?'控制待核':'25:34 控制'],['东门','26:22 援兵到内侧',mem.m.breach===false?'破口待核':'26:10 破口']],
 end:[['局内结果',keep?'认输 · 负':hasResign?'认输 · 胜负待核':'胜负待核',keep?'B 胜':'胜负待核'],['结束时间',keep?'28:00':'待核',keep?'28:00':'待核'],['赛事裁定',hasResign?'不适用':'待核',hasResign?'不适用':'待核']]};
 const foot={age:'A 比 B 晚 40 秒生效。双方开研到生效各为 130 秒，进入城堡时代也相差 40 秒。',wood:'12:00 至 15:00。120 ＋ 300 − 240 ＝ 180 木。若为 15:10 的计划预留 160，余 20 木可另用。没有实付记录，B 缺账，双方差值待核。',job:'12:00 至 15:00。a3 忙 144、闲 26，a4 从 13:00 起忙 96、闲 24 设施秒。'+(missing?'缺 a3 的 10 秒反馈，比例变高不能说明提效。':'a3 另有 10 秒受阻。'),pop:'14:04 至 14:34 满人口。'+(missing?'其中 10 秒缺反馈。':'只有 a3 在 14:24 至 14:34 证实受阻。'),labor:'两名木工各停采 30 秒，合计 60 人秒。另查 12:00 后的账，不能把停采折成该窗木损。',fight:'23:40 与 25:50 两波接触相隔 130 秒。无法推断期间停战。',end:keep?'末读 → A 认输 → 局内结束。结束和胜方有独立记录。':hasResign?'只有末读和认输。未获独立结算，胜负与时长待核。':'结算材料已移除，胜负与时长待核。'};
 const choices={age:'双方进程',wood:'木材账',job:'设施与人口',pop:'满人口',labor:'停采',fight:'交战',end:'结算'};
 const [atom,instance,layer,claim]={
 age:['E04.build','castleA','M6','F207.2'],
 wood:[st.atom==='E03.wood'?'E03.wood':'E03.reserve','wood','M3','F502.2'],
 job:[st.atom==='E03.a4'?'E03.a4':'E03.a3','capacity','M3','F503.7'],
 pop:['E03.pop','pop','M3','F504.2'],labor:['E02.reply','labor','M3','F507.2'],
 fight:['E04.first','interval','L5','F304.3'],end:['E11.end','end','M7','F103.5']}[tab]||[];
 if(!atom)return note('没有这个统计项，请重选。')+group('stat',choices,tab,'统计项');
 const target=tab==='end'?mrEndPick(st.atom):{stat:tab,atom,instance,layer,claim,sentence:claim.split('.')[0],ch:claim.slice(1,2)};
 const endings={'E11.last':'末读','E11.resign':'认输','E11.end':'独立结束','E11.sequence':'同刻顺序','E11.event':'赛事裁定'};
 const available=Object.fromEntries(Object.entries(endings).filter(([k])=>mrEvidenceOK(k)));
 const testCap=['job','pop'].includes(tab);
 return top('双汊渡口','FG-01 · G1 · F1 · 单挑',jump('进入时刻工作台','M04',{at:1512},'primary'))+
 `<div class="m-cols"><section class="stack">${group('stat',choices,tab,'统计项')}
 <div class="m-compare"><div><strong>同局对照</strong><strong>● A 法兰克</strong><strong>◆ B 不列颠</strong></div>${all(values[tab],row=>`<div>${all(row,x=>`<span>${x}</span>`)}</div>`)}</div>
 ${note(foot[tab])}${tab==='end'?mEndButtons():''}
 ${tab==='end'&&hasResign?group('atom',available,target.atom,'核对结算字段')+(mrEvidenceOK(target.atom)?'':note('所选结算字段已缺失。可以另选已获准的字段，或查看原句缺口。')):''}
 ${testCap?bar(btn(missing?'补齐反馈':'试删 10 秒反馈','mFeedback')):''}
 ${tab==='wood'?group('atom',{'E03.wood':'查账面余额','E03.reserve':'查计划预留'},atom,'木材原字段'):''}
 ${tab==='job'?group('atom',{'E03.a3':'查 a3','E03.a4':'查 a4'},atom,'原设施'):''}
 ${testCap&&missing?note('独立试算。补齐反馈后可回原版查分析。'):bar(
 (tab==='end'&&!mrEvidenceOK(target.atom))?'':jump('查这项原证','M04',{...target,clip:target.atom.split('.')[0]}),
 jump('查看分层依据','M05',target),jump('读复盘报告','M06',target))}
 </section><aside class="m-panel"><h2>定位交接时刻</h2>${all(visible(st).filter(e=>[1512,1518,1534,1536,1582].includes(e[0])||e[4]==='E08.start'),e=>`<div class="m-result">${jump(time(e[0]),'M04',{at:e[0],atom:e[4]},'quiet')}<span>${e[1]}</span></div>`)}</aside></div>`;
}

/*@include report.inc*/
/*@include study.inc*/
function exercise(st){
 if(st.clip==='X06-AB')return top('两条线，哪一条先复查？','双线任务 · 合成练习')+Trials.lessonClip(st);
 if(st.clip==='SER-3')return mem.b.post?Trials.seriesEvent(st):note('当前内容不可用。');
 if(st.clip==='E')return economics(st);
 if(st.clip==='W')return pressure(st);
 return original(st);
}
/*@include economy.inc*/

const renderers={M01:library,M02:series,M03:overview,M04:stage,M05:tower,M06:report,M07:study};
function view(st){
 if(st.wikiCase)return st.page==='M04'?stage(st):note('当前内容不可用。');
 if(st.pov==='u'&&st.limit===1512&&(st.page==='M03'||st.page==='M05'&&st.prefix&&st.layer==='L3'))return mPrefix(st);
 if(st.pov!=='post'&&(st.page!=='M04'||st.clip))return note('当前内容不可用。');
 if(st.pov!=='post'&&st.limit!=null&&mClock(st)>st.limit)return note('当前内容不可用。');
 const selected=st.page==='M04'&&st.clip?'':st.page;
 const nav=st.pov==='post'&&!mem.lock&&!mem.b.post?`<nav class="subnav m-nav" aria-label="比赛中心栏目">${all(Object.entries(pages),([page,name])=>page===selected?`<span aria-current="page">${name}</span>`:jump(name,page,{origin:null,build:'G1'}))}</nav>`:'';
 return nav+renderers[st.page](st);
}
function context(st){
 if(st.lostMatch)return 'FG-01 · G1 · 请选择事件';
 if(st.wikiCase)return 'case1 · G1 · seat1';
 if(st.page==='M04')return st.clip&&cards[st.clip]?'FG-01 · G1 · 赛后原件':st.clip?(lessons[st.clip]||st.clip)+' · 合成片段':'FG-01 · G1 · '+time(mClock(st))+' · '+views[st.pov];
 return pages[st.page]+(st.page==='M02'||st.study==='SER-3'?' · SER-3':['M03','M05','M06'].includes(st.page)?' · FG-01 · G1':' · R-FERRY');
}
function mSelect(e){
 const [at,,,,atom]=e;
 patch({at,atom,...(s.pov==='post'?{}:{limit:at})},'','m-event');
}
function mAround(rows){
 if(rows.length===1)mSelect(rows[0]);
 else show('选择邻近事件',`<div class="stack">${all(rows,([t,title,,,key])=>btn(time(t)+'　'+title,'mPick',{id:key}))}</div>`);
}
function act(a,d,el,event){
 if(Trials.lessonAct?.(a,d,el,event))return;
 /*@include report-actions.inc*/
 /*@include economy-actions.inc*/
 switch(a){
 case 'mRail':{
 const rect=el.getBoundingClientRect(),rows=visible(s),x=event.clientX-rect.left;
 if(!rows.length||!rect.width)return;
 const {lo,hi}=mAxis(s,rows);
 const dist=t=>Math.abs((t-lo)*rect.width/(hi-lo)-x);
 const nearest=rows.reduce((a,b)=>dist(a[0])<=dist(b[0])?a:b);
 mAround(rows.filter(row=>dist(row[0])<=Math.max(22,dist(nearest[0])+.01)));
 break;}
 case 'mSeek':{
 const raw=$id('m-clock').value.trim(),ok=/^\d\d:[0-5]\d$/.test(raw),at=ok?Number(raw.slice(0,2))*60+Number(raw.slice(-2)):NaN;
 const rows=visible(s).filter(e=>e[0]===at);
 if(rows.length)mAround(rows);
 else {$id('m-clock-error').textContent=ok?'没有可用的同刻记录。请从事件表重选。':'请输入分和秒，例如 25:12。';$id('m-clock').focus()}
 break;}
 case 'mPick':{
 const key=el.tagName==='SELECT'?el.value:d.id, e=visible(s).find(e=>e[4]===key);
 if(e)mSelect(e);
 break;}
 case 'mSpot':if(names[d.id])patch({spot:d.id,wide:false},names[d.id]+' · '+mPlace(s,d.id));break;
 case 'mWide':patch({wide:!s.wide});break;
 case 'mProof':proofPanel();break;
 case 'mReveal':
 case 'mPov':{
 const pov=a==='mReveal'?'post':el.value,t=mClock(s);
 const at=pov==='b'?1496:pov==='u'&&![1512,1534,1536].includes(t)?1512:t;
 const atom=pov==='b'?'E07.free':null;
 patch({page:'M04',pov,at,atom,prefix:false,spot:null,wide:false,horse:null,generationGap:false,limit:pov==='post'?null:at},views[pov]+' · '+time(at),'m-pov');break;}
 case 'mText':{
 const on=!mem.m.mapLost;
 mem.m.mapLost=on;
 patch({},on?'切换为文字事件。':'恢复路线示意。');
 if($id('m-sequence'))$id('m-sequence').open=on||pref.list;
 break;}
 case 'mGeneration':patch({generationGap:!s.generationGap});break;
 case 'mEnd':
 if(['gap','none','ok'].includes(d.id)){
 mem.m.end=d.id;
 patch({},d.id==='ok'?'已重新核对时序及局内结束。':'缺少独立结算，按可用材料重查。');
 }
 break;
 case 'mBreach':mem.m.breach=mem.m.breach===false;patch({},mem.m.breach?'已补破口。':'破口差待核。');break;
 case 'mControl':mem.m.control=mem.m.control===false;patch({},mem.m.control?'已补控制轨。':'重合时长待核。');break;
 case 'mFeedback':patch({noFeedback:!s.noFeedback},'已重算有效覆盖');break;
 case 'mSet':{
 const key=d.key,id=d.id;
 if(key==='scope')patch({scope:id,path:'original'},'已按当前范围重算');
 else if(['stat','atom','horse','layer','ch','path','pair','scout','deposit','work','deadline','rec','bill','safe'].includes(key))patch({[key]:id,...(key==='stat'?{atom:null}:{}),...(key==='horse'?{generationGap:false}:{})},el.textContent+' · 已更新');
 break;}
 /*@include study-actions.inc*/
 }
}
reg('M',{view,context,act});
})();

