 // B03 练习的项目、账和本人分别保留。历史帧只持有组件位置，签收按本窗口的当前簿取。
 const teamDefault={dispatch:'two',duplicate:'yes',seats:'one',capacity:'4',load:'60',travel:'unknown',
  signal:20000,free:20000,duration:'exact',exit:'ok',relay:'safe',safety:'3',cover:'35000',other:'free',
  cash:'before',voucher:'same',legal:'yes',floor:'10',teamFloor:'0',credit:'9'};
 const btNew=(version=3)=>({...teamDefault,version,actor:'甲',stage:'draft',events:[],copyBy:[],receipt:'early'});
 const btGet=()=>mem.b.teamBook??(mem.b.teamBook=btNew());
 // 仅保留同一教学空间已受理的约请、决定、实收、预留和停用回执。
 // 编辑中的时刻、同步选择、临时演练角色、独立转账试算不随切域回填。
 const btLedgerFields=['version','stage','events','mine','copyBy','receipt','reason','spent','hadHold','repeat','release','route',
  'signal','free','dispatch','seats','capacity','load','travel','duration','exit','relay','safety','cover','other'];
 function btCaptureRow(row){
  const clean=btNew(row.version);
  const fields=row.stage==='draft'&&!row.mine?['events']:btLedgerFields;
  for(const key of fields)if(Object.hasOwn(row,key))clean[key]=copy(row[key]);
  return clean;
 }
 Trials.teamCapture=()=>mem.b.teamBook?{teamBook:btCaptureRow(mem.b.teamBook),teamArchive:(mem.b.teamArchive||[]).map(btCaptureRow)}:{};
 const btStages={draft:'未约请',invite:'待乙答复',accept:'乙已接受，甲待核实收',check:'已核实收',approved:'已核准，待复述',frozen:'已冻结',cancel:'已停用'};
 const btTabs={occupy:'查冲突',exit:'核接力和退路',sign:'请求与签收',money:'独立转账练习'};
 const btTimers={early:19000,edge:20000,late:20001,unclear:20000};
 const btLocked=x=>['approved','frozen','cancel'].includes(x.stage);
 const btRoles={甲:'甲 · 队长',乙:'乙 · 接手人'};
 const btFmt=t=>(t<0?'−':t>0?'+':'')+Math.abs(t)/1000;
 const btIssue=(title,text,bad,id)=>'<div class="b-result'+(bad?' warn':'')+'" id="bt-'+id+'"><strong>'+title+'</strong><div>'+text+'</div></div>';
 function btGroup(label,key,items,value){
  return '<div class="b-pick"><span>'+label+'</span><div class="bar" role="group" aria-label="'+label+'" data-roving>'+
   Object.entries(items).map(([id,text])=>'<button type="button" data-a="btSet" data-key="'+key+'" data-id="'+id+'" aria-pressed="'+(id===String(value))+'">'+text+'</button>').join('')+'</div></div>';
 }
 const btSel=(label,key,items,x,lock=false)=>'<label class="b-sel"><span>'+label+'</span><select data-a="btSet" id="bt-'+key+'" data-key="'+key+'"'+(lock?' disabled':'')+'>'+
  Object.entries(items).map(([id,text])=>'<option value="'+id+'"'+(String(x[key])===id?' selected':'')+'>'+text+'</option>').join('')+'</select></label>';
 const btFields=(...html)=>'<div class="b-fields">'+html.join('')+'</div>';
 const btMove=(label,tab)=>btn(label,'btSet',{key:'tab',id:tab},'primary');
 const btCard=(x,text='核对接力卡')=>jump(text,'B04',{mode:'team',btVersion:x.version,origin:null});
 const btToTeam=(x,text='返回协作簿')=>jump(text,'B03',{mode:'team',btTab:'sign',btVersion:x.version,origin:null});
 const btInfo=(label,body,id)=>'<details id="bt-more-'+id+'"><summary>'+label+'</summary><div class="stack">'+body+'</div></details>';
 // 裁定或资格变更会停掉旧版核准。已知的保家、机动、撤回和到达限制保留到逐项复核。
 function bsJointHome(){return !mem.b.bsNoBase&&mem.b.teamSeries?.home!=='lost'}
 const bsJointEpoch=()=>mem.b.btEpoch||0;
 function btDropApproval(){
  if(mem.b.teamSeries){
   mem.b.teamSeries.approved=false;
   delete mem.b.teamSeries.approvalEpoch;
  }
  mem.b.ack=[];mem.b.bsFrozen=false;
 }
 function bsJointReset(){
  mem.b.btEpoch=bsJointEpoch()+1;
  btDropApproval();
 }
 function btSeriesData(){return mem.b.teamSeries??(mem.b.teamSeries={east:'one',home:'ok',exitPlan:'yes',window:'36000',approved:false})}
 function btSeriesErrors(y){
  const fallback=y.home==='ok'&&!mem.b.bsNoBase&&!mem.b.bsUnfit&&!mem.b.bsNeedsSigning;
  return [mem.b.bsNoBase?'保底失效，停止发卡':'',mem.b.bsUnfit?'房间或席位未核准':'',y.east==='two'?'乙同时去两侧，需两队，只有一队':'',y.home==='lost'?'保家条件未核，相关任务停用':'',
   y.exitPlan==='no'?'乙无法独立撤回，删去支援'+(fallback?'，改为各守本家':''):'',
   712000+2000+Number(y.window)>750000?'到场迟 1 毫秒，'+(fallback?'改保家':'停止支援'):''].filter(Boolean)
 }
 function bsJointReady(){
  const y=mem.b.teamSeries;
  return bsJointEligible()&&!!y?.approved&&y.approvalEpoch===bsJointEpoch()&&btSeriesErrors(y).length===0;
 }
 function btSeriesBlock(){
  if(s.btEpoch!==bsJointEpoch())return '原核对已失效';
  if(!bsArenaOpen())return '当前局位不能核准竞技场分工';
  if(mem.b.bsUnfit)return '房间或席位未核准，停止发卡';
  if(mem.b.bsNoBase)return '保底失效，不发卡';
  if(!bsJointEligible()&&!bsJointCanCorrect())return mem.b.bsNeedsSigning?'资格已补齐，待重签':'先在局间保存本版修订';
  return '';
 }
 function btSeries(){
  const blocked=btSeriesBlock(),back=jump('返回局间复述','B04',{mode:'series',origin:null});
  if(blocked)return ribbon('合成演练 · SER-3 · 禁输送',blocked,'请从局间核对当前裁定和资格。旧核准和旧确认不能沿用。',back,false);
  const eligible=bsJointEligible(),frozen=bsJointFrozen(),y=btSeriesData(),errors=btSeriesErrors(y),can=eligible&&!frozen;
  const title=errors[0]||(frozen?'本轮分工已冻结':bsJointReady()&&eligible?'本版占用已核准，另核每人复述':'乙只能守中或接应一路');
  const task=errors.length?'':lines([['甲守左','听到本轮「接左」就回「左收到」，守左，不等下一句。'],['丙守右','右侧照看本家，不等待。换到右侧题，与甲交换职责。'],
    ['乙守中','只动用一队。最迟 11:52 先实收有效复述，确认能独自支援和撤回才接应。否则留中保家。']]);
  return ribbon('合成演练 · SER-3 第二局 · 竞技场 · '+(eligible?'预案第 2 版':'补核原条件')+' · 禁输送',title,
   frozen?'已锁定本版条件。实际行动还需本人收到有效信号。':!eligible?'只可补核原条件。须返回局间保存本版修订，才能核准。':
   errors.length?'占用未核准，先补齐下列条件。':mem.b.bsNeedsSigning?'仅供重核占用和本人复述，三人重签前不发卡。':'局间核对 · 队长乙。只核候选条件，双方各自保家，不能等对方出门。','',!errors.length)+grid(
   panel(errors.length?'待核条件':'三人分工',task+
   btFields(btSel('同时占用乙的机动队','east',{one:'两路择一',two:'两路齐派'},y,frozen),
   btSel('三方保家条件','home',{ok:'各自可守',lost:'撤去保家依据'},y,frozen),
   btSel('乙单独退出','exitPlan',{yes:'已核可撤',no:'撤去退路'},y,frozen),
   btSel('乙的行进耗时','window',{36000:'36 秒',36001:'36.001 秒'},y,frozen))+
   btIssue(errors.length?'退回重查':'人手和时间可覆盖',errors.join('。')||'留中与接应互斥。甲丙各守一侧，乙至多接一路。',!!errors.length,'joint')+
   '<p>从 11:52 决定，改令 2 秒，再行进 '+(Number(y.window)/1000)+' 秒。到场期限 12:30，含当刻。固定三人，无替补。各守一侧时不占乙的机动队。</p>'),
   panel('全队核对','<p>队长核占用后，每人另在局间复述，才能冻结。演练不会送出消息或派兵。</p>'+
    (can&&!errors.length&&!bsJointReady()?btn('核准三人占用','btApproveSeries',{},'primary'):'')+
    btInfo('另题 · 只知耗时上界','合计至多 3 秒，11:52 决定，最晚 11:55 到。期限收紧至 11:54.999 失去保证，不能断定必迟。','bound')+back+jump('回系列备战','B01',{mode:'series',origin:null})));
 }
 // 同一承诺多次投影按号折叠。西线跨期，重复行和同人换席均不改变可用量。
 function btOccupancy(x){
  const west={key:'西',lo:20000,hi:32000,units:'ABCD',who:'甲',cost:35}, rows=[west];
  if(x.duplicate==='yes')rows.push({...west});
  if(x.dispatch!=='west'){
   const t=x.dispatch==='shift'?32000:28000;
   rows.push({key:'东',lo:t,hi:t+8000,units:x.dispatch==='watch'?'':'ABCD',who:x.seats==='other'?'丙':'甲',cost:x.dispatch==='watch'?10:26});
  }
  const jobs=[...new Map(rows.map(r=>[r.key,r])).values()];
  const cuts=[...new Set(jobs.flatMap(r=>[r.lo,r.hi]))].sort((a,b)=>a-b);
  const parts=cuts.slice(1).map((hi,i)=>{
   const lo=cuts[i],active=jobs.filter(r=>r.lo<=lo&&lo<r.hi);
   const units=active.map(r=>r.units).join(''),need=units.length;
   const load=active.filter(r=>r.who==='甲').reduce((n,r)=>n+r.cost,0);
   return {lo,hi,need,short:Math.max(0,need-Number(x.capacity)),repeat:need-new Set(units).size,load,excess:Math.max(0,load-Number(x.load))};
  });
  const peak=parts.reduce((best,p)=>p.need>best.need? p : best);
  const load=parts.reduce((best,p)=>p.load>best.load? p : best);
  const first=parts.find(p=>p.short||p.repeat||p.excess);
  const common=parts.find(p=>p.repeat);
  const shift=x.dispatch==='shift';
  const turn=shift?({unknown:'先放后接、转场和空档待核',zero:'已证先释放、零转场、控制者空闲',late:'转场需 1 毫秒，迟 1 毫秒',busy:'控制者未空闲，不能接用'})[x.travel]:'';
  const blockers=[first?.short?'首段人手不足':'',common?'两路争同四骑':'',load.excess?'操作者超负荷':'',shift&&x.travel!=='zero'?turn:'',
   x.dispatch!=='west'&&x.seats==='other'?'另派丙还要核传令、空档和路程':''].filter(Boolean);
  return {rows,jobs,parts,peak,load,first,common,turn,blockers};
 }
 function btConflict(x,o){
  const {common,peak,load,jobs,first,turn,blockers}=o;
  const heading=common?'重叠 '+(common.hi-common.lo)/1000+' 秒，争同代四骑':x.dispatch==='west'?'只派西线，放弃东线接应':x.dispatch==='watch'?'东线只观察，放弃接应':'无正长度交叠';
  const period=p=>'['+btFmt(p.lo)+', '+btFmt(p.hi)+')';
  const text=(first?'首违 '+btFmt(first.lo)+' 秒。':'')+(common?'冲突段 '+period(common)+'。':'')+
   '峰值需 '+peak.need+' 骑，可用 '+x.capacity+'，缺 '+peak.short+'。同号争用 '+peak.repeat+' 骑，两个缺口不相加。'+turn;
  const task=jobs.concat(x.duplicate==='yes'?[jobs[0]]:[]).map((r,i)=>[r.key+'线'+(i>=jobs.length?' · 同笔复显':''),period(r)+' 秒 · '+r.who+'操作 '+r.cost+' · '+(r.units?'同代 A–D 四骑':'本地观察')]);
  return grid(panel('同一支人马的去向',btGroup('派遣方案','dispatch',{two:'同支双派',west:'只派西线',shift:'东线移至 +32',watch:'东线只观察'},x.dispatch)+
   btIssue(heading,text,!!blockers.length,'conflict')+
   gantt([20,32],jobs[1]?[jobs[1].lo/1000,jobs[1].hi/1000]:[32,32],!!common,20,40,['西线','东线'])+
   '<div>横轴为游戏 20:00 后的秒数，两段到右端点就结束。'+(common?'斜纹为同一队的争用时段。':'')+'</div>'+lines(task)+
   '<div id="bt-count">显示 '+o.rows.length+' 行，按承诺号合计 '+jobs.length+' 项。西线跨期只算一项。</div>'+
   btFields(btSel('西线显示','duplicate',{yes:'重复一行',no:'只显示一次'},x),
   btSel('可用兵力','capacity',{3:'3 骑',4:'4 骑',8:'8 骑'},x),
   turn?btSel('东线接用条件','travel',{unknown:'尚无释放证明',zero:'先放，零转场，人空闲',late:'先放，转场 1 毫秒',busy:'控制者忙'},x):'')+
   btInfo('逐段核查原值',lines(o.parts.map(r=>[period(r)+' 秒','需 '+r.need+'，缺 '+r.short+'，同号 '+r.repeat+'。甲负荷 '+r.load+'。']))+
    '<div>同代 A、B、C、D 在每段只能各用一次。扩大总数不会改派另一批。释放和转场要另有证明。</div>','pieces')),
   panel('谁能同时操作',btFields(btSel('甲的负荷上限','load',{60:'60 单位',34:'34 单位'},x),
   jobs.length>1?btSel('东线控制者','seats',{one:'仍由甲操作',switch:'甲换另一席',other:'换丙，上限 26'},x):'')+
    btIssue('甲的峰值 '+load.load+' / '+x.load,(load.excess?'超 '+load.excess:'余 '+(Number(x.load)-load.load))+' 单位。'+
     (x.seats==='other'&&jobs.length>1?'丙另核传令、空档和路程，不能借走西线四骑。':'同一人换席不会增加能力。')+
     '各项均有信号和响应机会，计 '+jobs.length+' 次。',!!load.excess,'loadResult')+
    '<div>本次签收只针对单派西线。'+(blockers.length?blockers.join('。')+'。':'人手无冲突，还需核接力与撤改。')+'</div>'+
    btMove('下一步核接力','exit')+btMove('直接查签收条件','sign')));
 }
 const btArrivals={safe:[24000,25000],risk:[24000,29000],late:[26000,28000],hi:[null,25000],lo:[26000,null],open:[24000,null],invalid:[25001,25000]};
 function btCheck(x){
  const o=btOccupancy(x),[lo,hi]=btArrivals[x.relay],sure=hi!=null&&hi<=25000,wrong=lo!=null&&hi!=null&&lo>hi;
  const sync=wrong?'到达上下界冲突':sure?'保证共同 5 秒':lo!=null&&lo>25000?'必迟':hi!=null?'仅可能接上':'最晚到达待核';
  const delta=wrong?'先核到达上下界。':lo!=null&&hi!=null?'余量 ['+btFmt(25000-hi)+', '+btFmt(25000-lo)+'] 秒。':
    (hi==null?'最多余 '+btFmt(25000-lo):'至少余 '+btFmt(25000-hi))+' 秒。';
  const margin=30000-4000-Math.max(x.signal,x.free);
  const pending=x.freeDraft!=null;
  const escape=pending?'时刻尚未应用，暂停接力确认':margin<0?(x.duration==='exact'?'晚 '+(-margin)+' 毫秒':'不能保证，未证必迟'):'余 '+margin/1000+' 秒，能撤改';
  const why=[pending?'请先应用或撤销首可撤改点的输入':'',x.dispatch!=='west'?'先改为只派西线':'',...o.blockers,wrong||!sure?sync:'',margin<0?'无已证退路':'',
    x.exit==='missing'?'独守条件待核':'',Number(x.safety)>3?'进度跌破保底':'',+x.cover<30000?'乙覆盖差 1 毫秒':'',x.other==='busy'?'乙另有排他任务':''].filter(Boolean);
  const r=x.receipt,t=btTimers[r],badReceipt=t===undefined?'未证甲实收':r==='unclear'?'同刻先序待核':t>20000?'迟 '+(t-20000)+' 毫秒，仅条件案':'';
  if(x.stage==='check'&&badReceipt)why.push(badReceipt);
  const arrive=t===undefined?'未见有效送达':('甲 '+btFmt(t)+' 秒实收。'+(badReceipt||'已证先收后判，未过截止。'));
  return {o,sync,delta,margin,escape,why,badReceipt,arrive};
 }
 const btPresets={20000:'+20 秒',25000:'+25 秒',26000:'+26 秒',26001:'+26.001 秒'};
 // 同值不等于同步。动态项明确标识为同步，固定后失约时刻独立保有自己的选项。
 function btClockLists(x){
  const release={...btPresets,[x.free]:btFmt(x.free)+' 秒'},signal={...btPresets};
  const syncValue=!Object.hasOwn(btPresets,x.free)&&(x.follow||x.signal!==x.free)?x.free:null;
  if(syncValue!==null)signal[syncValue]=btFmt(syncValue)+' 秒 · 同步';
  if(!x.follow&&!Object.hasOwn(btPresets,x.signal))signal[x.signal]=btFmt(x.signal)+' 秒 · 固定';
  return {signal,release,syncValue};
 }
 function btEscape(x,c){
  const {signal,release}=btClockLists(x);
  return grid(panel('失约时，甲还能改独守吗',
   '<p>约定 +25 检查入战。未见接管就不离岗，已知失约即改独守，最迟 +30 生效。</p>'+
   btFields(btSel('失约可知点','signal',signal,x),btSel('首可撤改点','free',release,x))+
   bar('<span id="bt-clock-mode">'+(x.follow?'同步调整，失约可知点随首可撤改点变化。':'独立调整，两个时刻取较晚者。')+'</span>',
    btn(x.follow?'固定失约可知点':'随撤改点同步','btSync'))+
   btIssue(c.escape,x.freeDraft!=null?'请应用时刻或恢复已核时刻。':'最迟 +26 启动。余量 30 − 4 − max('+x.signal/1000+', '+x.free/1000+') = '+btFmt(c.margin)+' 秒。'+
    (x.duration==='bound'?'按最慢情形核保证。':'撤改确需 4 秒，含通知和改令。'),c.margin<0||x.freeDraft!=null,'margin')+
    '<form class="bt-time" data-a="btApply"><label class="b-sel"><span>首可撤改点 · 20:00 后的秒数</span>'+
    '<input type="text" id="bt-ms" inputmode="decimal" value="'+esc(x.freeDraft??(x.free/1000))+'" aria-describedby="bt-error" data-live="btDirty"></label>'+
    bar(btn('减 1 毫秒','btStep',{id:'-1'}),btn('加 1 毫秒','btStep',{id:'1'}),'<button type="submit">应用时刻</button>',btn('恢复已核时刻','btDiscard'))+
    '<span id="bt-error" role="alert">输入 20～30，最多三位小数。</span></form>'+
   btFields(btSel('撤改耗时','duration',{exact:'确需 4 秒',bound:'至多 4 秒'},x),
   btSel('独守方案','exit',{ok:'有独立凭据',missing:'撤掉路径证明'},x))+
   '<div>'+(x.exit==='ok'?'独守人员、授权、路径、成本和反馈均已核，不占未释放的四骑。':'独守路径待核，停止接力承诺。')+'</div>'),
   panel('两人能同守多久',btSel('乙到达并生效','relay',{safe:'+24 至 +25',risk:'+24 至 +29',late:'+26 至 +28',hi:'只知最晚 +25',lo:'只知最早 +26',open:'只知最早 +24',invalid:'下界比上界晚 1 毫秒'},x)+
   btIssue(c.sync,'甲守至 +30，须共同守 5 秒，余量为 +25 减到达时刻。'+c.delta,c.sync!=='保证共同 5 秒','sync')+
   btSel('最坏应答损失','safety',{3:'3 进度单位',4:'4 进度单位'},x)+
   '<div id="bt-buffer">可用 9 − 保底 6 − 损失 '+x.safety+' = '+btFmt((3-Number(x.safety))*1000)+' 进度单位。'+(x.safety==='4'?'停止承诺。':'恰好守线。')+'木材不能抵进度。</div>'+btMove('去核本人任务','sign')));
 }
 // 同一笔真实收款只能入账一次。无同刻先序时分别保留收后付、先付后收的余额。
 function btTransfer(x){
  const order={id:'X',from:'甲',to:'乙',pool:'乙仓',rev:1,amount:10,fee:1,fromStock:10,toStock:0,purchase:9};
  if(x.legal==='no')return {denied:true};
  const payAt=x.cash==='before'?22000:23000;
  const receipt={id:x.voucher==='other'?'Y':'X',from:'甲',to:'乙',pool:'乙仓',rev:1,part:1,amount:9,time:23000};
  const records=x.voucher==='twice'?[receipt,{...receipt}]:[receipt];
  const matched=records.filter(r=>['id','from','to','pool','rev'].every(k=>r[k]===order[k]));
  const credits=[...new Map(matched.map(r=>[r.part,r])).values()];
  const atNode=credits.filter(r=>r.time<=payAt),amount=atNode.reduce((n,r)=>n+r.amount,0);
  const pending=payAt>=receipt.time&&(!atNode.length||amount>order.amount-order.fee);
  const orders=x.cash==='same'?[true,false]:[x.cash==='after'];
  const balances=orders.map(first=>order.toStock-order.purchase+atNode
   .filter(r=>r.time<payAt||first).reduce((n,r)=>n+r.amount,0));
  return {denied:false,pending,inTransit:payAt<receipt.time,ambiguous:new Set(balances).size>1,
   short:Math.max(0,-Math.min(...balances)),remainder:Math.max(...balances),amount,
   fromBalance:order.fromStock-order.amount,paid:!pending&&balances.every(b=>b>=0)};
 }
 function btMoney(x){
  const {denied,pending,inTransit,ambiguous,short,remainder,amount,fromBalance,paid}=btTransfer(x);
  const reverse=x.cash==='reverse';
  const result=denied?'禁止输送，本案排除':inTransit?'乙缺 '+short+' 木，净款在途':pending?'缺少同号回执，暂停核销':ambiguous?'同刻顺序待核':short?'先付后收，乙缺 '+short+' 木':'已收可付，乙余 '+remainder+' 木';
  const detail=denied?'赛制先否决，不记划出或到账。':inTransit?'只到 +22，甲余 '+fromBalance+'，乙余 0，不能提前用 +23 的款。':pending?'收单 Y 不能冲抵转单 X。本案可证的乙余额不足，待补 X。':
   ambiguous?'先收再付余 '+remainder+'。先付则缺 '+short+'，不能确认可付。':reverse?'付款当刻尚未入账，后到款不能补写原结果。':
   '乙余额 0 + '+amount+' − 9 = '+remainder+' 木。'+(x.voucher==='twice'?'同一分批重复回单只计一次。':'');
  const noBill=x.credit==='missing',low=+x.floor<10,team=Number(x.credit)+7-10;
  const title=low?'甲超过底线 '+(10-Number(x.floor))+' 木，否决':noBill?'乙与全队待核':team<Number(x.teamFloor)?'全队未达底线':'三条底线均达标';
  return grid(panel('乙何时能用这笔木材','<p>单局练习 · 转单 X。甲有 10 木，乙有 0 木。甲 +20 扣 10，其中损耗 1。乙拟付 9 木。</p>'+
   btGroup('乙的付款时点','cash',{before:'+22 在途',after:'+23 收后再付',reverse:'+23 先付后收',same:'+23 先后未明'},x.cash)+
   btIssue(result,detail,!paid,'payment')+
   btFields(btSel('回执凭据','voucher',{same:'转单 X',other:'另一转单 Y',twice:'转单 X，重复回单'},x),
   btSel('本题规则','legal',{yes:'允许输送',no:'禁止输送'},x))+
   (denied?'':lines([['甲 · X','+20 扣 10 含费 1，余 0 木'],['乙',inTransit?'预定 +23 到账，尚无实收':pending?'仅有 +23 转单 Y 的凭据':'+23 收到 X 的 9 木']]))+
   '<div>只核转单，不计另一题的外增。SER-3 全程禁输送。</div>'),
   panel('另题 · 合作划算吗','<div>与 +30 的独守比较。甲含费付 10，乙另增 7，双方没有新预留。</div>'+
   btFields(btSel('甲最多能损失','floor',{10:'10 木',8:'8 木'},x),btSel('全队至少新增','teamFloor',{0:'0 木',7:'7 木'},x),
   btSel('乙的账','credit',{9:'已收 9 木',0:'全额在途',3:'实收 3 木',2:'实收 2 木',missing:'撤去乙账'},x))+
   btIssue(title,'甲 −10 木。'+(noBill?'乙差待核，全队差待核。':
    '乙 +'+(Number(x.credit)+7)+' 木，全队 '+btFmt(1000*team)+' 木。未清 '+(9-Number(x.credit))+' 木。')+
    '乙最低 0。团队不能替甲承担超限。',low||noBill||team<Number(x.teamFloor),'gain')+btMove('回查派遣','occupy')));
 }
 const btLog=x=>btInfo('查本版协作记录',x.events.length?'<ol>'+x.events.map(e=>'<li>'+esc(e)+'</li>').join('')+'</ol>':'尚无记录。','log');
 const btTask=(x)=>'<p id="bt-task">'+(x.actor==='甲'?'甲，先报西线。须在 +20 前或当刻收到乙同意，弃东守西。未核实际接管前不离岗。':'乙，接手任务是守西。甲须在 +20 前或当刻收到同意。最迟 +25 到位，与甲同守至少 5 秒，失约时甲改独守。')+'</p>';
 const btAsk=(x)=>btn(x.actor==='甲'?'撤案':'撤回同意','btAsk');
 const btStage=x=>'<div id="bt-state" class="bt-state" tabindex="-1">西线第 '+x.version+' 版 · '+(x.stage==='check'&&btCheck(x).badReceipt?'回执未达标':btStages[x.stage])+' · '+(x.stage==='approved'||x.stage==='frozen'?'西线已预留 4 骑':'本案预留 0 骑')+'</div>';
 const btReceipt=x=>btSel('演练记录 · 甲实收时点','receipt',{early:'+19，已实收',edge:'+20，先收后判',unclear:'+20，先序未知',late:'+20.001，迟到',none:'尚无回执'},x);
 const btActAs=x=>btGroup('授权角色演练','actor',btRoles,x.actor);
 const btNext=x=>'<div>当前只处理这份单局合成计划。局内实收与计划签收分别核对，演练不会发送消息、派兵或转账。</div>';
 function btSign(x,c){
  const captain=x.actor==='甲',status=x.stage,valid=!c.why.length,have=status==='check',accept=status==='accept'||have;
  let main=btActAs(x)+btStage(x)+btTask(x);
  if(status==='cancel')return btCancelled(x);
  if(btLocked(x))return grid(panel('我的承诺',main+btIssue('甲乙本版任务共同生效','演练实收 '+btFmt(btTimers[x.receipt])+' 秒，乙覆盖至 '+btFmt(+x.cover)+' 秒。只核计划，实际接管仍待实证。',false,'committed')+btExitProof(x,c)+
   bar(btCard(x),btAsk(x))+btLog(x)),btBudget(x));
  main+=btFields(btSel('乙承诺覆盖至','cover',{35000:'+35 秒',30000:'+30 秒',29999:'+29.999 秒'},x),
   btSel('乙的其他任务','other',{free:'无冲突',busy:'同期排他岗'},x));
  if(status==='draft'){
   if(captain&&valid)main+=x.mine?bar(btn('请求接手','btInvite',{},'primary'),btn('撤回本人确认','btUndoMine')):btn('确认本人任务','btMine',{},'primary');
   main+='<div>'+(x.mine?'甲已确认，乙尚未受邀。':captain?'甲要先核对本人任务。':'尚未收到邀请，只能由甲发起。')+'</div>';
  }
  if(status==='invite'){
   main+=btIssue('目前仅有请求','乙尚无义务。不能因为发出邀请就派兵。',true,'pending');
   main+=captain?bar(btn('模拟超时','btTimeout'),btAsk(x)):bar(valid?btn('接受接手任务','btAccept',{},'primary'):'',btn('拒绝接手','btDecline'));
  }
  if(accept){
   main+='<div>乙在演练 +18 接受并发出同意。甲收到与否另核。</div>';
   if(captain){
    main+=btReceipt(x);
    main+=btIssue(have?(c.badReceipt?'停止联合确认':'实收与覆盖达标'):'待甲核实回执',have?c.arrive:'乙发出不代表甲收到。只查本版同一收件人。',!have||!!c.badReceipt,'delivery');
    if(!have&&valid)main+=btn('核实回执','btReceive',{},'primary');
    if(have&&!c.badReceipt&&valid)main+=btn('联合确认','btCommit',{},'primary');
   }else main+='<div>乙已同意，联合确认由甲核齐后处理。</div>';
   main+=bar(btAsk(x));
  }
  return grid(panel('我的任务',main+btLog(x)),panel('核对全队',btIssue(valid?'单派西线，部署条件齐全':'停止承诺',valid?(have?'已核实收。':'还需核实甲收到回复的时间。')+'乙须覆盖至 +30，核准后还要逐人复述。':c.why.join('。'),!valid,'condition')+
   lines([['核占用','单派需 4 骑，西线用到 +32。'],['入战',c.sync]])+btExitProof(x,c)+
   '<div>改变任务条件须重签，原签不能沿用。</div>'+bar(btMove('重查占用','occupy'),btMove('重查退路','exit'))+btNext(x)));
 }
 function btExitProof(x,c){
  return '<div id="bt-exit-proof">'+(x.freeDraft!=null?'首可撤改点尚未应用。':
   '失约可知 '+btFmt(x.signal)+' 秒，首可撤改 '+btFmt(x.free)+' 秒。')+c.escape+'。</div>';
 }
 function btBudget(x){
  const spent=x.spent?10:0,cancel=x.stage==='cancel',hold=cancel?0:60-spent,balance=100-spent;
  return panel('独立撤案账 · 木材',btIssue('自由 '+(balance-hold-20)+' 木','共池 100，实付 '+spent+'，余额 '+balance+'。西预留 '+hold+'，无关东预留 20。',false,'balance')+
   '<div>本账另算，西线原预留 60。实扣时同额解预留。撤案只解未付部分，已付不自动退回。</div>'+
   (!spent&&!cancel&&x.actor==='甲'?btn('模拟西线实付 10 木','btSpend'):''));
 }
 function btCancelled(x){
  const captain=x.actor==='甲';
  const gap=x.hadHold?!x.repeat?'待乙复述取消':!x.release?'待四骑实际释放':!x.route?'待核转场可达':'':'';
  return grid(panel('本版停用回执',btActAs(x)+btStage(x)+btIssue(x.reason,'旧卡停用。'+(gap?gap+'，不得另派。':'可另约，须重签。'),!!gap,'stop')+
   (x.hadHold?'<div>甲已知悉取消。'+(x.release?'原四骑已释放。':'实际仍占西线四骑。')+'旧预留已解，不能当作实退。</div>':'')+
   bar(...[
    gap&&!captain&&!x.repeat?btn('复述取消','btRepeatStop',{},'primary'):'',
    gap&&captain&&x.repeat&&!x.release?btn('核实四骑释放','btRelease',{},'primary'):'',
    gap&&captain&&x.release&&!x.route?btn('核实转场可达','btRoute',{},'primary'):'',
    !gap&&captain?btn('另开西线新案','btRenew',{},'primary'):'',
    captain?btn('再查撤案回执','btCheckStop'):'',btCard(x)])+btLog(x)),
   x.hadHold?btBudget(x):panel('保留原岗','没有联合承诺，不新增预留。双方按独立可行条件保家。'));
 }
 function btCardView(x){
  const frozen=x.stage==='frozen',waiting=x.stage==='approved',live=(waiting||frozen)&&x.version===s.btVersion;
  const title=!live?'旧卡已停用':frozen?'西线单派卡已冻结':'逐人复述后才能发卡';
  if(!live)return ribbon('单局合成演练 · 西线协作',title,'只可重查当前获准计划。',btToTeam(x,'重查协作簿'),false);
  const told=x.copyBy.includes(x.actor),complete=x.copyBy.length===2;
  return ribbon('单局合成演练 · 赛前 · 西线第 '+x.version+' 版 · 仅此窗口',title,'联合确认锁定四骑。本人复述不能替代实际到场。')+
   grid(panel('本人的职责',btActAs(x)+btStage(x)+btTask(x)+btExitProof(x,btCheck(x))+
    (frozen?'<p>游戏 +25 核入战。失约即改独守，未见接管不离岗。</p>':
     '<div id="bt-copies">本版复述 '+x.copyBy.length+' / 2。'+(told?'本人已复述。':'请核对触发、接替和退出。')+'</div>'+
     (!told?btn(x.actor==='甲'?'复述甲守西，失约改独守':'复述乙接替，过窗停接','btCopy',{},'primary'):'')+
     (complete&&x.actor==='甲'?btn('冻结西线卡','btFreeze',{},'primary'):''))+bar(btToTeam(x),btAsk(x))),btBudget(x));
 }
 function team(){
  if(mem.b.post)return ribbon('赛后核查','协作演练已关闭','请按赛后许可复核原事实。',jump('查看赛后记录','B04',{mode:'series',origin:null}),false);
  if(!svPersonal())return ribbon('战情室','当前内容不可用','可从获准入口重新选择。',jump('返回个人预案','B01',{origin:null}),false);
  if(s.mode==='series')return '<div class="bt">'+btSeries()+'</div>';
  if(s.mode==='solo')return ribbon('单挑 · 个人预算','由本人核对全部占用','单挑没有接手任务。',jump('核两线投入','B02',{mode:'solo',origin:null}));
  const saved=mem.b.teamBook;
  if(s.mode!=='team')return ribbon('合成演练 · 赛前 · 当前窗口','先选一份团队任务','核对同一队伍的预算、接替和退出。选择合成任务只进入演练，计划签收另行确认。')+
    grid(panel('单局 · 西线守备',saved&&(saved.stage!=='draft'||saved.mine)?
     '<p>西线第 '+saved.version+' 版 · '+(saved.stage==='cancel'?'已停用，仅能核对停用与释放记录。':'请重查本版任务和签收情况。')+'</p>'+btToTeam(saved,'重查西线协作簿'):
     '<p>甲要把四骑同时派往两地。先对照时段，核算只派西线能否接上。</p>'+jump('西线双派 · 队长甲','B03',{mode:'team',origin:null},'primary')),
    panel('系列 · 三人分工','<p>按当前裁定核对竞技场分工，系列禁输送。</p>'+jump('核对竞技场分工','B03',{mode:'series',origin:null,btEpoch:bsJointEpoch()})));
  const x=btGet();
  if(s.page==='B04')return '<div class="bt">'+btCardView(x)+'</div>';
  if(s.btVersion!=null&&s.btVersion!==x.version)return ribbon('合成演练 · 西线','原案已停用','请按当前版重查任务。',btToTeam(x,'核对当前协作簿'),false);
  const c=btCheck(x),locked=btLocked(x),items=locked?{sign:'请求与签收',money:'独立转账练习'}:btTabs;
  const tab=Object.hasOwn(items,s.btTab)?s.btTab:locked?'sign':'occupy',money=tab==='money';
  const title=money?'在途的木材能花吗':locked?btStages[x.stage]:c.o.common?'四骑不能同时去两地':
   c.why[0]||'只派西线，逐人确认接力';
  const summary=money?'独立练习 · 允许与禁止输送分别试算，不计入西线计划。':locked?'所有变更按当前协作记录核对，原卡不得替代新案。':
   c.o.common?'西线已占四骑，东线从 20:28 起也要这四骑。先核这 4 秒的冲突。':'西线用兵到 20:32。接力另核至 20:30，甲在确认接管前守原岗。';
  return '<div class="bt">'+ribbon('合成演练 · 单局 · '+(money?'转账':('西线第 '+x.version+' 版 · '+btRoles[x.actor]))+' · 赛前可核 · 游戏 20:00 后偏移秒',
   title,summary,locked||money?'':btn('恢复双派试案','btReset'),money||locked&&x.stage!=='cancel'||!locked&&!c.why.length)+
   btGroup('核对任务','tab',items,tab)+'<section id="bt-pane" tabindex="-1">'+
   (money?btMoney(x):tab==='sign'?btSign(x,c):tab==='exit'?btEscape(x,c):btConflict(x,c.o))+'</section>'+
   '<div class="bar">'+jump('另选团队任务','B03',{mode:'',origin:null})+jump('看系列赛条件','B01',{mode:'series',origin:null})+'</div></div>';
 }
