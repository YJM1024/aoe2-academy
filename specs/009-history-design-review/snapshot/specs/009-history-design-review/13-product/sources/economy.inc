// 独立小题只持本题快照。六局在教学域按原件的 game 分开取列。
function economics(st){return Trials.ecView({...st,ecTask:st.ecTask||'E2'})}
function pressure(st){return Trials.ecView({...st,ecTask:st.ecTask||'W1'})}
(()=>{
 const {plan:P,rows:games,build,fact,rules}=REPORT.economy;
 const sign=n=>String(n>0?'+'+n:n).replace('-','−');
 const msg=(n,u)=>n==null?'待核':(n<0?'缺 '+(-n):'余 '+n)+' '+u;
 const text=t=>'<p>'+t+'</p>';
 const head=(label,title)=>'<div class="ec-head"><div class="eyebrow">'+label+'</div><h1>'+title+'</h1></div>';
 const controls=(...items)=>'<div class="bar">'+items.join('')+'</div>';
 const group=(key,name,val,entries)=>'<div class="ec-group" role="group" aria-label="'+name+'"><h3>'+name+'</h3>'+controls(...Object.entries(entries).map(([id,label])=>'<button type="button" data-a="ecSet" data-key="'+key+'" data-id="'+id+'" aria-pressed="'+(id===val)+'">'+label+'</button>'))+'</div>';
 const result=t=>'<strong class="ec-answer">'+t+'</strong>';
 const detail=(name,body)=>'<details id="ec-permission"><summary>'+name+'</summary>'+body+'</details>';
 const ledger=rows=>'<dl class="ec-lines">'+rows.map(([label,val])=>'<div><dt>'+label+'</dt><dd>'+val+'</dd></div>').join('')+'</dl>';
 const body=(a,b)=>'<div class="ec-side"><section>'+a+'</section><section>'+b+'</section></div>';
 const entry=(label,page,data={},cls='')=>jump(label,page,{econ:'EC',origin:null,...data},cls);
 const drill=(label,id,page='M05')=>entry(label,page,{ecTask:id});
 const reset=()=>btn('恢复原题','ecReset');
 const evidence=(label,field,html)=>btn(label,'ecEvidence',{id:field})+'<template data-ec="'+field+'">'+html+'</template>';
 const common=(st,opts)=>({ecTask:st.ecTask,ecMode:st.ecMode,ecRec:st.ecRec,ecCost:st.ecCost,ecFloor:st.ecFloor,...opts});
 const modes={E2:'付款前的木账',E1:'两座同时在做吗',E3:'什么时候收回',W1:'是否续压',W2:'两轮结转',two:'投资两道期限'};
 function exercise(st){
  const key=st.ecTask, p=key.startsWith('W'), id=st.ecMode||'base';
  let left='',right='',desc='',title=modes[key];
  const pick=(what,options)=>group('ecMode',what,id,options);
  const learn=label=>st.page==='K02'?entry('回分析页','M05',common(st)):entry(label,'K02',common(st));
  if(key==='E2'){
   const net=id==='net',due=id==='in',gap=['unk','tie'].includes(id);
   const free=gap?null:80-(net?0:20)+(due?30:0);
   desc='本人付款前 · 同一木池';
   left=text('要付 80 木。库存显示 80，另有预留 20，工人携带 30。')+pick('只换一个条件',{base:'未交存',in:'先交存',net:'已净扣，仍未交',unk:'库存口径不明',tie:'同刻缺序'});
   right=result(free==null?'能否付足待核':(free<80?'现在付不起，':'按计划支付后')+msg(free-80,'木'))+
    ledger([['库存 80 木',id==='unk'?'预留是否已扣待核':net?'已净扣预留':'另扣预留 20'],['携带 30 木',id==='tie'?'同刻先后待核':due?'付款前已到账':'未交存，不入账'],['可动用',free==null?'待核':free+' 木']])+
    text(gap?'补齐库存定义和到账先后，再核付款。':'只看付款前已到的木。已扣的预留不再扣第二次。')+
    evidence('查交存','cash',text('原账 · 80 − 20 − 80 ＝ −20 木。')+text(gap?'条件缺证，无法确认足额。':('当前 · 80 − '+(net?0:20)+' ＋ '+(due?30:0)+' − 80 ＝ '+sign(free-80)+' 木。'))+text('独立题 E2 · 账面与同池可用量。没有实付回执。'));
  }
  if(key==='E1'){
   const A=[[0,20],[15,30],[40,50]],B=id==='touch'?[[50,65]]:id==='gap'?null:[[20,40],[50,55]];
   const merge=spans=>spans.slice().sort(([a],[b])=>a-b).reduce((acc,[x,y])=>{
    const lo=Math.max(0,x),hi=Math.min(60,y),tail=acc.at(-1);
    if(lo<hi){if(tail&&lo<=tail[1])tail[1]=Math.max(tail[1],hi);else acc.push([lo,hi])}
    return acc;
   },[]);
   const a=merge(A),b=B&&merge(B),both=b&&merge(a.flatMap(([l,r])=>b.map(([x,y])=>[Math.max(l,x),Math.min(r,y)])));
   const sum=arr=>arr.reduce((total,[x,y])=>total+y-x,0);
   const intervals=arr=>arr?(arr.map(([x,y])=>'['+x+','+y+')').join('、')||'无交集'):'缺 B 工作轨';
   const draw=(name,arr)=>'<div class="ec-interval">'+name+'　'+intervals(arr)+(arr?'<div aria-hidden="true">'+arr.map(([x,y])=>'<i style="left:'+x/0.6+'%;width:'+(y-x)/0.6+'%"></i>').join('')+'</div>':'')+'</div>';
   desc='同方同品 · 观察 [0,60) 秒';
   left=text('两座设施只算有效工作段，先合并同一设施的重叠，再找交集。')+pick('设施 B 的工作轨',{base:'原工作段',touch:'仅接边',gap:'撤 B 工作轨'})+draw('A',a)+draw('B',b)+draw('同时工作',both);
   right=result(b?'并行 '+sum(both)+' 秒':'并行待核')+ledger([['A 忙',sum(a)+' 秒'],['B 忙',b?sum(b)+' 秒':'待核'],['交集',intervals(both)]])+
    text(b?'接边不算同时工作。还要另查实付和首件交付，不能仅凭进度判扩产。':'补同代完整工作轨。缺轨时不能当作空闲。')+
    evidence('查工作段','work',ledger([['A 原段',intervals(A)],['A 合并',intervals(a)],['B 取段',intervals(B)],['B 窗内',intervals(b)],['交集',intervals(both)]])+text('独立题 E1 · 单位秒，含起点不含终点。只看连续正进度，缺单线、双线同窗交付与接岗反馈。'));
  }
  if(key==='E3'||key==='two'){
   const two=key==='two',end=!two&&id==='short'?20:30;
   const raw=(two?[0,10,-5,20]:[-60,10,-5,20]).slice(0,1+end/10);
   if(!two&&(id==='gap'||id==='ten'))raw[id==='gap'?2:1]=null;
   const locate=arr=>{
    const first=arr.findIndex(x=>x>=0),last=arr.findLastIndex(x=>x<0),dip=arr.findIndex(x=>x<0);
    return [first,last===arr.length-1?-1:last+1,dip<0?null:arr.findIndex((x,i)=>i>dip&&x>=0)];
   };
   const [up,down]=[0,-1].map(fill=>locate(raw.map(x=>x??fill)));
   const [one,steady,again]=up.map((n,i)=>n!==down[i]?'待核':n===null?'未亏':n<0?'期内无':n*10+' 秒');
   const limit=id==='tight'?29999:30000;
   desc='已扣成本 · 含末点 '+end+' 秒';
   left=text(two?'另题。新旧各首付 10 木，首次限 10000 毫秒，持续限 '+limit+' 毫秒，均含等。':'同一木池，与可行的维持方案比较。首投已证，每点是结算后的累计差。')+
    pick(two?'只改资格，观察仍到 30 秒':'各案从原账单独开始',two?{base:'持续限 30000',tight:'持续限 29999',gap:'撤首投凭据'}:{base:'截止 30 秒',short:'截止 20 秒',gap:'撤 20 秒金额',ten:'撤 10 秒金额'})+
    ledger(raw.map((x,i)=>[i*10+' 秒',x===null?'金额缺失':sign(x)+' 木']));
   right=result(two?(id==='gap'?'首投待核，不能签回收':up[1]*10000>limit?'持续限差 1 毫秒':'两关都通过'):'持续非负'+(steady.endsWith('秒')?'自 ':' · ')+steady)+
    ledger([['首次非负',one],['持续非负',steady],['亏后回正',again]])+
    text(raw.includes(null)?(id==='gap'?'20 秒补 0，持续从 10 秒起。补 −1 则从 30 秒起。':'10 秒金额可能让首次为 10 或 30 秒。补齐原账再判。'):'点间不变，末点只保证当下。累计差不能再次相加。')+
    controls(evidence('查回收口径','ledger',text(two?'两道期限 · 原线增量 −10、0、0、0，新线 −10、10、−15、25 木。首付证据'+(id==='gap'?'待核。':'齐。'):'独立题 E3 · 同应答，实付、挤占、残值各扣一次。')+text('从首投含当刻顺找首次非负，再从末点倒查全非负的连续后缀。另找初次亏损之后的首个非负点。缺一格时分别补非负和负数检验。')),
    two?entry(st.page==='B02'?'查两道门槛':'改持续期限',st.page==='B02'?'K02':'B02',common(st)):learn('查三项口径'));
  }
  if(key==='W1'){
   const time=st.ecRec||'base',book=st.ecCost||'A',floor=st.ecFloor||'yes';
   const [x,y]={base:[28,35],early:[18,25],tie:[26,35],same:[26,26]}[time],lo=time==='same'?26:22;
   const [from,to]=[x-26,y-lo];
   const cost={A:[20,15,10],B:[35,20,20]}[book],net=cost?70-cost.reduce((a,b)=>a+b,0):null;
   const hard=floor==='no'||to<=0||net!=null&&net<=0;
   const answer=hard?'停此线':from<=0||net==null||floor==='unk'?'续压待核':'只列续压候选';
   desc='本人判断 · 20:00 冻结';
   left=text('上轮止于 20:00。到达即起效，须严格早于对手恢复。恢复和账同时生效。')+
    group('ecRec','对手恢复',time,{base:'恢复 20:28–20:35',early:'恢复 20:18–20:25',tie:'恢复 20:26–20:35',same:'双方同在 20:26'})+
    group('ecCost','同窗成本',book,{A:'账 A',B:'账 B',none:'缺成本'})+
    group('ecFloor','后方与退路',floor,{yes:'保底余 5',zero:'保底为 0',no:'保底缺 1',unk:'退出待核'});
   right=result(answer)+ledger([['起效','20:'+lo+'～20:26'],['恢复','20:'+x+'～20:'+y],['余量',String(from).replace('-','−')+'～'+to+' 秒'],['先手',from>0?'稳早':to<=0?'无法抢先':'先手待核'],['同种资源单位',cost?'账 '+book+'　净增 '+sign(net):'成本缺证，净额待核'],['保底与退出',{yes:'余 5，可退出',zero:'余 0，可退出',no:'缺 1，已破底',unk:'退出待核'}[floor]]])+
    text('先手有保证、净增严格为正、守住后方并可退出，才考虑续压。净增不能当库存。')+
    controls(evidence('查时间','margin',text('独立闭区间 · 恢复减起效。'+x+' − 26 至 '+y+' − '+lo+' 秒，换算 '+(from*1000)+'～'+(to*1000)+' 毫秒。')+text('起效需有证，等时不算抢先。改令不增轮，换目标或已恢复后另起一轮。')),
    evidence('查增减','net',text('相对可行停压，按事件去重。敌方少得 70，同类资源。')+(cost?ledger([['我方新增实付',cost[0]],['放弃产出',cost[1]],['额外补损',cost[2]],['双方差', '70 − '+cost.join(' − ')+' ＝ '+sign(net)]]):text('缺成本，不给净值。补交存与损耗根，重新核同窗对照。'))+text('两账分别设想，不叠加。')),
    evidence('查底线','exit',text('同一目标、同一角色，执行负荷和应答已验。'+(floor==='unk'?'缺安全退出证。':'退出可行，退出损失已计。'))+text('若敌方换源、后方漏产、保底跌破零或到最晚撤点，须重验。')),
    learn('是否续压'),st.page==='B02'?entry('回分析页','M05',common(st)):own()?entry('试演续压','B02',common(st)):'');
  }
  if(key==='W2'){
   const carry=id!=='lost',total=[0,25,20];
   desc='两轮依次发生 · 同种资源单位';
   left=text('单独看已发生的两轮，核上一轮是否完整结转，重叠投入只计一次。')+
    pick('结转与保底',{base:'完整结转',lost:'撤结转凭据',floor:'保底降至 −1'});
   right=result('第二轮停此线')+ledger([['累计差',carry?total.join(' → '):'待核'],['第二轮边际',carry?'20 − 25 ＝ '+sign(total[2]-total[1]):'不能从累计倒算'],['独立分账','第一轮 +25，第二轮 −5'],['后方保底',id==='floor'?'缺 1，第一轮也停':'余 5']])+text('累计领先不能替下一轮付账。先核补给、换源、退出和后方漏产，再与同轮可行替案比。')+learn('核两轮判断');
  }
  const names=p?['W1','W2']:['E2','E1','E3','two'];
  return head('独立练习 · '+desc,title)+body(left,right)+controls(reset(),...names.filter(n=>n!==key).map(n=>drill(modes[n],n,st.page==='K02'?'K02':'M05')),jump('选其他材料','M01',{origin:null}));
 }

 // 前缀计算只消费资金状态与槽数，不从实绩反推。原件在打开各轨时另取。
 const money=arrival=>arrival==null||arrival===P.decision?null:P.wood-P.held+(arrival<P.decision?P.deposit:0);
 function solve(arrival,slots,compare=false){
  const free=money(arrival),delta=free===null?null:free-P.price;
  const [a,r]=P.research_ms,b=compare?36000:r;
  const research=slots===1?a+b:Math.max(a,b),t=P.decision+Math.max(P.build_ms,research)+P.train_ms;
  const margin=P.deadline-t,latest=P.deadline-P.train_ms-P.build_ms;
  const qual=margin<0||delta!==null&&delta<0?false:delta===null?null:true;
  return {free,delta,slots,a,b,research,t,margin,latest,qual};
 }
 const fieldNames={order:'扩建下令',start:'扩建实启',building_done:'建筑完工',tech_done:'科技齐备',first_work:'首件开工',delivered:'首件交付'};
 const scope=()=>mem.m.ecGrant||'full';
 const own=()=>svPersonal();
 const observe=()=>scope()!=='prefix'&&own();
 const complete=()=>observe()&&scope()==='full';
 const noAccess=()=>head('独立教学材料','当前内容不可用')+jump('选其他材料','M01',{origin:null});
 const who=()=>'<p class="ec-tag">合成题设 · X 席本人 · '+build+' / '+fact+' / '+rules+' · 游戏毫秒</p>';
 const remaining=n=>n===null?'待核':n<0?'超 '+(-n)+' 毫秒':'余 '+n+' 毫秒';
 const hint=({qual})=>qual===true?'具备时间与支付条件':qual===null?'资金先后待核':'未通过';
 const slotName=n=>n===1?'单槽':'双槽';
 const fmt=t=>t==null?'未证':String(Math.floor(t/60000)).padStart(2,'0')+':'+String(Math.floor(t/1000)%60).padStart(2,'0')+'.'+String(t%1000).padStart(3,'0');
 function payment(g,q){
  const credit=g.deposit_ms==null?'到账时刻待核':g.deposit_ms<P.decision?g.deposit_ms+' 已先入 '+P.deposit+' 木':g.deposit_ms===P.decision?'同刻顺序待核':'截至支付点未入账';
  return result(q.free===null?'余额待核':'可用 '+q.free+' 木，'+(q.delta<0?'按计划还':'计划付后')+msg(q.delta,'木'))+
   ledger([['先前库存',P.wood+' 木'],['预留未扣',P.held+' 木'],['交存',credit],['计划支出',P.price+' 木']])+
   text('这里只能判能否立即支付。没有实际扣款回执。')+
   evidence('查木账','money',text(g.game+' · X 席本人，支付点 '+P.decision+'，同池。')+ledger([['计划前账 · wood',P.wood],['预留 · held',P.held],['到账 · '+(q.free===null?'pending':g.deposit_ms<P.decision?'credited':'not_credited'),credit],['价格 · price',P.price]])+text(q.free===null?(g.deposit_ms==null?'时刻缺证，补流水后再判。':'同刻缺序，补流水后再判。'):'可用 '+q.free+' 木，按计划'+msg(q.delta,'木')+'。')+text('来源 · 教学计划及本局已收事件。先扣未扣预留，只加已先到账的数额。'));
 }
 function schedule(q,tag,source=false){
  const method=q.slots===1?'串行相加':'并行取较长';
  return '<h2>'+tag+'</h2>'+result(slotName(q.slots)+' · 足额时最早 '+q.t)+
   ledger([['计划支付',q.free==null?'待核':'可用 '+q.free+' 木，'+msg(q.delta,'木')],['研究 '+method,q.a+'、'+q.b+' → '+q.research],['扩建并行',P.build_ms],['最后加首件',P.train_ms],['截止 '+P.deadline+' 含等',remaining(q.margin)]])+
   text(hint(q)+'。'+(q.qual===true?'研究如期时，扩建最晚实启 '+q.latest+'，含等。':'不能发出可执行排程。'))+
   (source?evidence('查计算依据','timing',text('EC1 教学计划 · 游戏毫秒。研究与扩建可同时进行，先决科技齐备。训练在两者都完成后开始。其他资源、人口、地块、劳工和路径均满足，首件资源已另锁。')+
    text(P.decision+' ＋ 较长者（'+q.research+'，'+P.build_ms+'）＋ '+P.train_ms+' ＝ '+q.t+'。')+
    ledger([['research_ms',q.a+'、'+q.b],['build_ms',P.build_ms],['train_ms',P.train_ms],['deadline',P.deadline]])+text('实启上界按截止扣去扩建和训练，不能用交货倒推实启。合成计算，无正式规则包。')):'');
 }
 const cases={base:'原条件',late:'到账延后 1 毫秒',single:'只改单槽',tie:'同刻顺序未知',both:'迟到账且单槽',swap:'只换 ER2'};
 const tagNames={base:'依原条件',late:'到账 100001',single:'只改单槽',tie:'到账 100000 缺序',both:'到账 100001，改为单槽',swap:'ER2 · 第二研究 36000'};
 function trial(g,id){
  return solve(['late','both'].includes(id)?P.decision+1:id==='tie'?P.decision:g.deposit_ms,
    ['single','both'].includes(id)?1:g.slots,id==='swap');
 }
 // 按原局的实启证据判采用。窗外读数不能替代整窗扫描。
 function adoption(g,r){
  if(r.qual!==true)return null;
  if(g.start!=null&&P.decision<=g.start&&g.start<=r.latest)return true;
  return g.work_closed===true?false:null;
 }
 function startReading(g){
  const r=solve(g.deposit_ms,g.slots),act=adoption(g,r);
  const scan=g.work_closed===true?'扫描完整':'扫描不完整';
  const window=P.decision+'～'+r.latest+' 毫秒，含两端。'+scan+'。';
  if(r.qual!==true)return window+'资格未通过或待核，不计入采用。';
  if(act===true)return window+'有窗内实启，判为及时采用。';
  if(act===false)return window+'窗内未见实启，判为未及时采用。';
  return window+'实启覆盖不全，采用未知。'+(g.start==null?'不得从首件交付倒推。':'窗外读数不能排除窗内实启。');
 }
 // 已获权的完整观察先验全批，单局前缀不读取后轨或比较账。
 const instant=x=>Number.isSafeInteger(x)&&x>=0;
 const prefixOK=g=>g!=null&&[1,2].includes(g.slots)&&Object.hasOwn(g,'deposit_ms')&&(g.deposit_ms===null||instant(g.deposit_ms));
 function workOK(g,includeResult){
  const required=['game','order','start','work_closed','deposit_ms','slots'];
  if(includeResult)required.push('delivered');
  const allowed=required.concat(['building_done','tech_done','first_work','net_delta_wood']);
  if(!prefixOK(g)||!required.every(key=>Object.hasOwn(g,key))||typeof g.work_closed!=='boolean')return false;
  if(includeResult&&!Object.keys(g).every(key=>allowed.includes(key)))return false;
  const arrival=includeResult?g.delivered:null;
  const ordered=[P.decision,g.order,g.start,g.building_done,g.first_work,arrival].filter(x=>x!=null);
  if(ordered.some((t,i)=>!instant(t)||i>0&&t<ordered[i-1]))return false;
  const tech=g.tech_done;
  if(tech!=null&&(!instant(tech)||tech<P.decision||[g.first_work,arrival].some(t=>t!=null&&t<tech)))return false;
  const limit=P.deadline-P.train_ms-P.build_ms;
  return !(g.work_closed&&g.start===null&&[g.building_done,g.first_work,arrival].some(t=>t!=null&&t<=limit));
 }
 function validCohort(){
  return games.length===6&&games.every((g,i)=>g?.game==='EC-0'+(i+1)&&workOK(g,true));
 }
 function rejectStudy(){
  return head('合成练习 · 409','观察资料冲突')+text('暂停本组统计与规则比较。请核对原始记录，补齐后从比赛库重新打开。')+jump('选其他材料','M01',{origin:null});
 }
 // 只有完整教学观察能取未决交存的金额上界。换库存时只演算，不复用原研究的名号和引用。
 function cashBounds(g){
  const at=g.deposit_ms,base=P.wood-P.held-P.price;
  const low=base+(at!=null&&at<P.decision?P.deposit:0);
  const high=base+(at==null||at<=P.decision?P.deposit:0);
  return {low,high};
 }
 function stockStudy(){
  const rows=games.map(g=>sample(g)),eligible=rows.filter(row=>row.qual===true).length;
  const ruled=rows.filter(row=>row.qual===false).length;
  return head('合成题设 · 独立试算','入账前库存 '+P.wood+' 木')+
   text('原研究固定 80 木。本次只换库存，按单笔交存的上下界另算，不回写原局。')+
   text('资格合格、排除、待核依次为 '+[eligible,ruled,rows.length-eligible-ruled].join('、')+'。')+
   rates(rows)+ledger(rows.map(row=>[row.g.game,(row.low===row.high?sign(row.low):sign(row.low)+' 或 '+sign(row.high))+' 木 · '+
    (row.margin<0?'工期不及':row.qual===true?'足额':row.qual===false?'不足':'先后待核')]))+
   text('以上是扣除预留与计划价款后的可能差额。下界不负则足额，上界仍负则不足。交存先后另取证。')+
   jump('选其他材料','M01',{origin:null});
 }
 function sample(g,compare=false){
  const r=solve(g.deposit_ms,g.slots,compare);
  const {low,high}=cashBounds(g);
  r.qual=r.margin<0||high<0?false:low>=0?true:null;
  r.delta=low===high?low:null;
  const act=adoption(g,r);
  const done=g.delivered==null?null:g.delivered<=P.deadline;
  return {g,...r,low,high,act,done};
 }
 const roots=arr=>arr.map(o=>o.g.game.slice(3)).join('、')||'无';
 function rates(rows){
  const valid=rows.filter(o=>o.qual),known=valid.filter(o=>o.act!==null),adopt=known.filter(o=>o.act);
  const arrived=valid.filter(o=>o.done!==null),timely=arrived.filter(o=>o.done);
  const ratio=(num,den)=>den.length?num.length+'/'+den.length:'—';
  return result('采用 '+ratio(adopt,known)+' · 按期 '+ratio(timely,arrived))+
   (valid.length?ledger([['合格',roots(valid)],['及时实启 / 有实启结论',roots(adopt)+' / '+roots(known)],['按期 / 有交付结论',roots(timely)+' / '+roots(arrived)]])
    :text((rows.every(o=>o.margin<0)?'六局时间均否决。':'')+'无合格分母，两率留空。'));
 }
 const tracker=(g,field)=>fieldNames[field]+' · '+(g[field]==null?'待核':g[field]);
 // 原付款点只在本人支付页产生。整组默认行、当前选行和赛后字段不能替代来处。
 let grantVersion=1;
 const paymentRef=game=>({game,build,fact,rules,seat:'X',slot:1,source:'e',window:1,
   clock:P.decision,field:'cash',view:'prefix',who:svProfile().who,space:svProfile().space,grantVersion});
 function navigation(st,g){
   const isPayment=st.page==='M04'&&!st.ecReview&&!st.ecTask&&(!st.ecField||st.ecField==='cash');
   const ref=st.ecOrigin||(isPayment?paymentRef(g.game):null);
   const from=ref&&games.find(row=>row.game===ref.game&&Object.entries(paymentRef(row.game)).every(([k,v])=>ref[k]===v));
   const route=(name,row,page,opts={},cls='')=>entry(name,page,{ecGame:row.game,build,
     clip:page==='M04'?row.game:null,ecOrigin:from?ref:null,...opts},cls);
   const paymentPoint=(name,row)=>route(name,row,'M04',{ecField:'cash'});
   const origin=()=>from?paymentPoint('回原事件',from):'';
   const payLink=()=>from?origin():paymentPoint('查看本局支付点',g);
   const pinpoint=(name,row,field)=>route(name,row,'M04',{ecField:field,ecReview:true});
   const next=()=>controls(route('查工期',g,'W03'),route('查条件',g,'K02'),
     own()&&g.game==='EC-01'?route('查两线',g,'B02'):'',payLink());
   const readModes=()=>controls(observe()?pinpoint('看实际',g,'order'):'',
     observe()&&g.start!=null?pinpoint('定位实启',g,'start'):'',
     complete()?route('看六局',g,'M07'):'');
   return {route,paymentPoint,origin,payLink,pinpoint,next,readModes,from};
 }
 const grant=g=>!own()?'':detail('演示资料范围',text('教学演示按本人付款前、工作轨、首件交付和比较账分开。缩小范围会清除返回记录，重新取得许可后须另开原件。')+
    controls(complete()?btn('只见进度','ecGrant',{id:'progress'}):'',observe()?btn('仅保留本人前缀','ecGrant',{id:'prefix'}):'',!complete()?btn('模拟重新获权','ecGrant',{id:'full'}):''));
 function review(st,g){
  const {route,payLink}=navigation(st,g);
  const field=st.ecField,allowed=Object.keys(fieldNames).filter(id=>id!=='delivered'||complete());
  if(!allowed.includes(field))return noAccess();
  const t=g[field];
  const detailText={
   order:'指令独立记录，不能充当实启。',
   start:startReading(g),
   building_done:'建筑完成只证扩建完成。',tech_done:'科技齐备和首件开工分列。',first_work:'首件开始生产，仍需独立交付证据。',
   delivered:t==null?'无独立交付反馈。':(t<=P.deadline?'首件按期。':'首件迟交。')+'不能由此推断前线抵达或归责。'
  };
  return head(g.game+' · 赛后回看',fieldNames[field])+who()+
   body('<h2>执行与反馈</h2>'+allowed.map(id=>'<button class="ec-event" type="button" data-a="ecSet" data-key="ecField" data-id="'+id+'" aria-pressed="'+(field===id)+'">'+tracker(g,id)+'</button>').join(''),
     result(t==null?'该字段待核':fmt(t)+' · '+t)+text(detailText[field])+ledger([['原局',g.game+' / '+fact],['原字段',field],['实启窗覆盖',g.work_closed?'完整':'不完整']])+
     (!complete()?text('仅查工作进度。没有独立反馈，交付结论已撤回。'):'')+
     evidence('查当前原件','event',text(g.game+' · X · 第 1 席，信号 e，第 1 窗。')+ledger([['对应轨',fieldNames[field]],[field,t??'未证'],['work_closed',String(g.work_closed)]])+text(detailText[field])))+
     controls(payLink(),complete()?route('看六局',g,'M07'):'',route('查条件',g,'K02'),complete()&&g.net_delta_wood?route('看净差',g,'B02',{ecNet:true}):'')+grant(g);
 }
 function compare(st,g){
  const {route,paymentPoint,origin,pinpoint}=navigation(st,g);
  const diff=st.ecRule==='swap',wiki=st.page==='W04',lesson=st.page==='K02';
  const baseline=games.map(row=>sample(row)),variant=diff&&games.map(row=>sample(row,true));
  const chosen=baseline.find(o=>o.g===g);
  const why=o=>o.margin<0?'时间否决':o.delta===null?(o.g.deposit_ms==null?'时刻缺证':'同刻缺序'):o.delta<0?'资金不足':'合格';
  const panel=rows=>'<div class="ec-matrix" role="list" aria-label="逐局付款、资格与反馈"><div class="ec-row ec-label" aria-hidden="true"><span>局</span><span>付款差木</span><span>最早</span><span>资格</span><span>实启</span><span>实交</span>'+(diff?'<span>假设最早</span>':'')+'</div>'+
   rows.map((o,i)=>'<div role="listitem" class="ec-row'+(o.g===g?' ec-selected':'')+'"><button type="button" data-a="ecSet" data-key="ecGame" data-id="'+o.g.game+'" aria-pressed="'+(o.g===g)+'">'+o.g.game+'</button>'+
    [['付款差木',o.delta===null?sign(o.low)+' 或 '+sign(o.high):sign(o.delta)],['足额最早',o.t],['原资格',why(o)],['实启',o.g.start??'未证'],['实交',o.g.delivered??'未证'],...(diff?[['假设最早',variant[i].t+' · '+why(variant[i])]]:[])].map(([n,v])=>'<span role="group" aria-label="'+n+'"><small aria-hidden="true">'+n+'</small>'+v+'</span>').join('')+'</div>').join('')+'</div>';
  const line=diff?'只换第二项研究为 36000 毫秒。六局原观察保持 ER1。':'每局一个独立窗口。先判付款与时限，再分别检查实启和交付。';
  return head('R-EC / V1 · Econ-1 · 独立整组回顾',wiki?'比较两版研究时长':lesson?'为何两个分母不同':'六局转兵与首件交付')+who()+
   text(line)+controls(wiki?group('ecRule','比较条件',diff?'swap':'base',{base:'切回 ER1',swap:'试换 ER2'}):route('比较规则',g,'W04',{ecRule:st.ecRule}),
    lesson?route('回六局研究',g,'M07',{ecRule:st.ecRule}):route('解释两率',g,'K02',{ecStudy:true,ecRule:st.ecRule}),origin())+
   body('<h2>原观察 · ER1</h2>'+rates(baseline),diff?'<h2>教学假设 · ER2</h2>'+rates(variant)+text('双槽取较长，最早 '+variant[0].t+'。单槽相加，最早 '+variant[2].t+'。同刻先后仍待核。'):
    '<h2>怎样算入</h2>'+text('采用只看合格且实启可判的局。扩建在 100000～110000 含等实启即算采用。没查到窗内实启，要扫完整窗才能判否。按期只看合格且有独立交付的局，截止 145000 含等。')+text('下令不等于实启，交付也不能反推实启。窗外读数与迟交都不能单独用来归责。'))+
   panel(baseline)+
   '<section class="ec-source"><h2>'+g.game+' · X 席原件</h2>'+
   text(slotName(g.slots)+'，交存 '+(g.deposit_ms??'时刻待核')+'。'+why(chosen)+'。'+(chosen.qual===true?
   (chosen.act==null?'采用未知':chosen.act?'采用及时':g.start==null?'未采用':'采用超窗')+'，'+(chosen.done==null?'交付待核。':chosen.done?'按期交付。':'未按期。'):'不入两分母。'))+
   controls(paymentPoint('查付款资格',g),pinpoint('查扩建下令',g,'order'),pinpoint('查实启轨',g,'start'),pinpoint('查首件交付',g,'delivered'),
    evidence('查研究依据','row',text('整组教学回顾 · R-EC / V1 / Econ-1，资料不完整。按局号锁定 '+g.game+'、X、席 1、信号 e、窗 1。')+
     ledger([['原规则',rules],['付款差 · free_wood_less_price',chosen.delta??(g.deposit_ms==null?'时刻缺证':'同刻缺序')],['最早 · earliest_ms',chosen.t],['实启 · start_ms',g.start??'未知'],['交付 · arrival_ms',g.delivered??'未证']])+
     text(startReading(g))+text('按局取各自的 EF1。此处交付对应原件 delivered，不代表前线抵达。')))+
   '</section>'+grant(g);
 }
 function view(st){
  if(!svOpen()||mem.proof?.cut)return noAccess();
  if(st.ecTask)return Object.hasOwn(modes,st.ecTask)&&(st.page!=='B02'||own())?exercise(st):noAccess();
  const page=st.page,study=st.ecStudy||page==='W04'||page==='M07';
  if(study&&!complete())return noAccess()+grant();
  if(st.ecReview&&!observe())return noAccess();
  if(!Array.isArray(games)||build!=='EC1'||fact!=='EF1'||rules!=='ER1'||!Number.isSafeInteger(P.wood)||P.wood<0)return study?rejectStudy():noAccess();
  if(study){
   if(!validCohort())return rejectStudy();
   if(P.wood!==80)return stockStudy();
  }
  const g=games.find(row=>row?.game===(st.ecGame||st.clip));
  if(!prefixOK(g)||st.clip&&st.clip!==g.game||st.build!==build)return noAccess();
  const {route,paymentPoint,origin,payLink,next,readModes,from}=navigation(st,g);
  if(st.ecOrigin&&!from)return noAccess();
  if(study)return compare(st,g);
  if(st.ecReview)return workOK(g,complete())?review(st,g):rejectStudy();
  const q=solve(g.deposit_ms,g.slots),label=g.game+' · 转兵信号',plan=page==='B02';
  if(page==='M03')return head(label,'来得及扩出第二条线吗')+who()+
   text('01:40.000 收到信号。检查能否立即付 80 木，并在 02:25.000 前含等交出首件。')+
   controls(paymentPoint('收到转兵信号',g),jump('选其他材料','M01',{origin:null}));
  if(page==='M04'||page==='M05'){
   const watch=page==='M04';
   return head(label,watch?'01:40.000 · 支付点':'现在能付吗')+who()+
    body('<h2>本人当时可知</h2>'+text('信号 e · 窗 1。游戏时间 '+P.decision+'，'+slotName(g.slots)+'。目标 '+P.deadline+' 前含等交出首件。')+
      controls(watch?route('立即支付',g,'M05',{},'primary'):payLink(),watch&&from!==g?origin():'',route('查工期',g,'W03'),route('查条件',g,'K02')),payment(g,q))+
    readModes()+grant(g);
  }
  if(page==='K02'){
   return head(label,'有钱就来得及吗')+who()+
    body('<h2>先核支付</h2>'+payment(g,q),schedule(q,'再查时间',true))+
    text('有钱也可能赶不上。单槽时两项研究必须串行。即使排程可行，仍须另查扩建实启和首件交付。')+
    next()+readModes()+grant(g);
  }
  if(plan&&!own())return noAccess();
  if(plan&&st.ecNet)return !complete()||!g.net_delta_wood?noAccess():head(label,'比较账与实际扣款分开')+
    who()+text('相对固定维持方案的累计差，已扣成本。每 10 秒读一次，点间不变。')+
    ledger(g.net_delta_wood.map((x,i)=>[i*10+' 秒',sign(x)+' 木']))+
    text('10 秒一度转正，20 秒再亏，30 秒回正。没有实付凭证，不能签投资回收，也不能承诺末点以后仍赚。')+
    controls(payLink(),drill('另试投资两道期限','two','B02'))+grant(g);
  if(plan||page==='W03'){
   const mode=st.ecBranch||'base',r=trial(g,mode);
   const picks=g.game==='EC-01'?cases:{base:'原条件',swap:'只换 ER2'};
   return head(label,plan?'我的两线推演':'扩建与研究的工期')+who()+
    text((plan?'私人分支，仅本次演练。':'合成排程，未接正式规则库。')+'原局固定。每案从原条件重新开始，迟到账指支付点之后 1 毫秒。')+
    group('ecBranch','选择对照假设',mode,picks)+
    body(schedule(q,'原局 · ER1',true),schedule(r,(plan?'我的假设':'另算')+' · '+tagNames[mode])+
     (mode==='both'?btn('只恢复资金','ecSet',{key:'ecBranch',id:'single'}):''))+
    controls(payLink(),plan?route('查工期',g,'W03'):own()&&g.game==='EC-01'?route('查两线',g,'B02'):'',route('查条件',g,'K02'),
     complete()&&g.net_delta_wood?route('看净差',g,'B02',{ecNet:true}):'')+
    readModes()+grant(g);
  }
  return noAccess();
 }
 Trials.ecView=st=>'<div class="ec-lab">'+view(st)+'</div>';

 Trials.ecAct=(action,d,el)=>{
  if(!['ecSet','ecEvidence','ecReset','ecGrant'].includes(action))return false;
  if(!openStudy()||!el?.isConnected||!el.closest('.ec-lab'))return true;
  if(action==='ecEvidence'){
    const item=[...document.querySelectorAll('.ec-lab template')].find(node=>node.dataset.ec===d.id);
    if(item)show(el.textContent,item.innerHTML);
  }
  if(action==='ecGrant'&&own()){
   const g=games.find(row=>row.game===s.ecGame);
   if(!g)return true;
   if(!['progress','prefix','full'].includes(d.id))return true;
   const unavailable=(s.page==='M07'||s.page==='W04'||s.ecStudy)&&!complete();
   mem.m.ecGrant=d.id;grantVersion++;
   s=unavailable?base('M01'):{...base('M04'),build,econ:'EC',clip:g.game,ecGame:g.game,
     ...(d.id==='progress'?{ecReview:true,ecField:'first_work'}:{ecField:'cash'})};
   clearHistory();paint();say(d.id==='full'?'已重新核权。请重开要看的记录。':'已缩小范围，旧记录已清除。');
  }
  if(action==='ecSet'||action==='ecReset'){
   const update=action==='ecReset'?{ecRec:'base',ecCost:'A',ecFloor:'yes',ecMode:'base'}:{[d.key]:d.id};
   patch(update);
   const answers=[...document.querySelectorAll('.ec-lab .ec-answer')].map(n=>n.textContent);
   const target=d.key==='ecGame'?document.querySelector('.ec-source')?.innerText.split('\n').slice(0,2).join(' '):d.key==='ecBranch'?document.querySelector('.ec-side section:last-child')?.innerText.split('\n').slice(1,4).join(' '):answers.at(-1);
   say(el.textContent+' · '+(target||'已更新'));
  }
  return true;
 };
})();

