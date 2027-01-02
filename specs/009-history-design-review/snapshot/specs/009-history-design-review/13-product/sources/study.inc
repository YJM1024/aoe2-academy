/* 教学原件。字段顺序见 10A-{prefix,action,result}.csv 与研究出站的 observations。
   不将物理行号当作身份，不从到达反推实启。 */
const ferrySignals=[
 [1,'a',1,1488000,1512000,1512000,1560000,1540000,'外路',1582000,'m1'],
 [2,'b',1,1499000,1500000,1505000,1560000,1513000,'外路',1555000,'m2'],
 [2,'c',2,1749000,1754000,1750000,1800000,1758000,'外路',1803000,'m3'],
 [3,'d',1,1499000,1510000,1500000,1560000,1518000,'外路',1560000,'m4'],
 [4,'e',1,1489000,1500000,1490000,1560000,1510000,'外路',null,'m5'],
 [5,'f',1,1508000,1509000,1511000,1560000,1540000,'近路',1558000,'m6'],
 [6,'g',1,1509000,1513000,1510000,1560000,null,null,1561000,null]
];
const studyToggle=(a,id,name,value)=>`<button type="button" data-a="${a}" data-id="${esc(id)}" aria-pressed="${id===value}">${esc(name)}</button>`;
const truth=b=>b==null?'未知':b?'是':'否';
const ratio=arr=>{const n=arr.filter(a=>a!=null).length;return n?arr.filter(Boolean).length+'/'+n:'不可算'};
const ferryModes={original:'原始记录',unknown:'03 路径未知',short:'03 改近路',missing:'05 缺外路耗时'};
// 研究只在本窗口持有。每次确认或改查产生一份独立记录，返回不读“最近一批”。
// 0 只代表独立打开的获权全批。其余均为本次查阅的编号，-1 表示已不可用。
let studySession=0,studySerial=0;
const studies=new Map();
const studyOwner=()=>JSON.stringify([svProfile().who,svProfile().space]);
const ferryBatch=fields=>({
 study:'R-FERRY',rev:'V1',build:'G1',actor:'U',slot:1,epoch:studySession,
 owner:studyOwner(),snapshot:ferryKey(),ids:sourceIds(),omitted:[],query:'',filter:'全部构建',pg:0,
 unit:'window',path:'original',counter:false,scope:'all',preview:false,...fields
});
function validFerry(b){
 if(!b||b.study!=='R-FERRY'||b.rev!=='V1'||b.build!=='G1'||b.actor!=='U'||b.slot!==1||
    b.epoch!==studySession||b.owner!==studyOwner()||b.snapshot!==ferryKey())return false;
 const {ids,omitted,scope,pg,filter,query,path}=b;
 if(!Array.isArray(ids)||!ids.length||!Array.isArray(omitted)||!Number.isInteger(pg)||
    typeof query!=='string'||!['全部构建','G1','G2'].includes(filter)||!['page','result','partial','all'].includes(scope)||
    !['game','window'].includes(b.unit)||typeof b.counter!=='boolean'||typeof b.preview!=='boolean'||
    !Object.hasOwn(ferryModes,path)||(path==='missing'?!ids.includes(5):path!=='original'&&!ids.includes(3)))return false;
 // 重新按原筛选、排序和页位取合法成员，手工排除与实际成员必须能还原本次选择。
 const view=libraryPage({query,filter:filter==='全部构建'?'all':filter,pg});
 if(view.pg!==pg||view.query!==query||scope==='all'&&view.count!==sourceIds().length||
    (scope==='partial')!==!!omitted.length)return false;
 const same=(a,list)=>a.length===list.length&&a.every((id,i)=>id===list[i]);
 const chosen=scope==='page'?view.rows.filter(i=>ids.includes(i)):view.ids.filter(i=>!omitted.includes(i));
 return same(chosen,ids)&&same(view.ids.filter(i=>omitted.includes(i)),omitted);
}
function rememberFerry(b){
 if(!validFerry(b))return -1;
 studies.set(++studySerial,copy(b));
 return studySerial;
}
// 能接着查、能在本题读数和主动另开是三个不同判断。旁题只持回程编号。
function studySurface(x){
 if(!x||x.pov!=='post'||mem.blocked||mem.lock||mem.b.post||mem.sealed||mem.proof?.cut||
    emptySpace()||classroomRestricted()||x.prefix||x.wikiCase||x.recordReview||x.project||
    x.econ||x.ecTask||x.ecGame||x.study==='SER-3'||x.kRound||x.lostMatch)return 'outside';
 switch(x.page){
  case 'M01':case 'M03':case 'M05':case 'M06':
  case 'W01':case 'W02':case 'W03':case 'W04':return 'return';
  case 'B02':return x.bPreset||x.mode==='series'?'outside':'return';
  case 'M04':
   return !x.clip||/^E\d{2}$/.test(x.clip)||ferrySignals.some(row=>signalKey(row)===x.clip)?'return':'outside';
  case 'K01':case 'K02':
   if(x.kSignal||x.kLesson||x.kPay||x.kTech)return 'outside';
   break;
  case 'M07':break;
  default:return 'outside';
 }
 return x.build==='G1'?'read':'return';
}
function batchFor(st){
 if(studySurface(st)!=='read')return null;
 const b=studies.get(st.studyTrail);
 return validFerry(b)&&(!b.preview||st.page==='M07')?copy(b):null;
}
// 原件取值与研究回程分开。比赛库和图谱只核材料本身；研究行另外绑定对应的已确认批。
const signalKey=([id,,win])=>fg(id)+'/'+(win===2?'B':'A');
const signalFact=id=>id===1?'F1':'fv1';
const libraryClip=(caption,key)=>jump(caption,'M04',{clip:key,windowSource:'library',origin:null});
function signalFor(x){
 if(x?.page!=='M04'||x.build!=='G1'||studySurface(x)!=='return')return null;
 return ferrySignals.find(row=>signalKey(row)===x.clip&&sourceIds().includes(row[0]));
}
const windowStamp=([id,src,win])=>JSON.stringify([
 studySession,studyOwner(),ferryKey(),fg(id),'U',1,src,win,'G1',signalFact(id)
]);
function openWindow(from,to){
 const row=signalFor(to);
 if(!row)return;
 const source=from.page==='K01'?'example':to.windowSource;
 const raw=source==='library'&&(from.page==='M01'||from.page==='M04'&&signalFor(from)?.[0]===row[0]);
 const trial=source==='study'&&['M07','K02'].includes(from.page);
 if(!raw&&!trial&&source!=='example')return;
 to.windowRef={source,stamp:windowStamp(row),...(trial?{batch:from.studyTrail}:{})};
}
Trials.studyJourney=(from,to,kind)=>{
 const incoming=to.studyTrail;
 delete to.batch;delete to.studyTrail;
 if(!from){studies.clear();studySession++}
 const surface=studySurface(to);
 if(surface==='outside')return;
 if(kind==='go'&&to.page==='M04'&&to.clip)openWindow(from,to);
 const own=kind==='history'||kind==='patch'||(kind==='go'&&to.page==='M07'&&incoming!==undefined);
 const fresh=kind==='new'||kind!=='history'&&studySurface(from)==='outside';
 // 独立入口才可首次建全批。历史、页内修改和沿途查阅缺少原编号时拒读。
 let ref=fresh?0:own?incoming:from?.studyTrail;
 if(fresh&&!studies.has(0))studies.set(0,ferryBatch({independent:true}));
 const b=studies.get(ref);
 if(!validFerry(b)){to.studyTrail=-1;return}
 if(ref===0&&to.page==='M07')ref=rememberFerry(b);
 to.studyTrail=ref;
 if(to.page==='M07')to.preview=b.preview;
 // 图谱、判断页只需要成员来区分另查示例。跨页按钮不能签发或替换批次。
 if(surface==='read'&&ref>0&&!b.preview)to.batch={ids:[...b.ids]};
};
function observation(row,path){
  const [id,src,win,goal,recv,free,end,start,raw,arrive,root]=row;
  const key=signalKey(row),fact=signalFact(id);
  const route=id===3&&path==='unknown'?null:id===3&&path==='short'?'近路':raw;
  const travel=id===5&&path==='missing'?null:42000;
  const ready=Math.max(goal,recv,free),latest=travel==null?null:end-travel,eligible=latest!=null&&ready<=latest;
  const scanned=src!=='g',inside=eligible&&start!=null&&start>=ready&&start<=latest;
  const adopt=!eligible?null:inside&&route==='外路'?true:!scanned||inside&&route==null?null:false;
  const delta=arrive==null?null:arrive-end,timely=delta==null?null:delta<=0;
  return {key,id,src,win,goal,recv,free,end,start,route,arrive,root,fact,scanned,travel,ready,latest,eligible,adopt,delta,timely};
}
function rowsFor(b){
 const ids=b.ids;
 const observations=ferrySignals.filter(([i])=>ids.includes(i)).map(row=>observation(row,b.path));
 const excluded=ids.filter(i=>i>6||i===5&&b.path==='missing');
 return {ids,observations,excluded,...ferryStats(observations)};
}
function ferryStats(observations){
 const rows=observations.filter(r=>r.eligible),games=[...new Set(rows.map(r=>r.id))].map(id=>{
  const list=rows.filter(r=>r.id===id),flags=list.map(r=>r.adopt);
  return {id,list,ever:flags.includes(true)?true:flags.includes(null)?null:false};
 });
 const rates={use:ratio(rows.map(r=>r.adopt)),game:ratio(games.map(r=>r.ever)),due:ratio(rows.map(r=>r.timely))};
 return {rows,games,rates};
}
function armDiff(rows){
 const both=rows.filter(r=>r.adopt!=null&&r.timely!=null);
 const a=both.filter(r=>r.adopt).map(r=>r.timely),b=both.filter(r=>!r.adopt).map(r=>r.timely);
 const num=a.filter(Boolean).length*b.length-b.filter(Boolean).length*a.length,den=a.length*b.length;
 const gcd=(x,y)=>y?gcd(y,x%y):x,div=gcd(Math.abs(num),den)||1;
 const exact=!den?'不可比':!num?'0':signed(num/div)+(den===div?'':'/'+(den/div));
 return {a:ratio(a),b:ratio(b),exact,count:both.length};
}
Trials.studyCount=st=>{
 if(studySurface(st)!=='read')return null;
 const b=batchFor(st);
 return validFerry(b)?rowsFor(b).rates:{use:'不可用',game:'不可用',due:'不可用'};
};
const studyRowId=r=>'study-window-'+r.src;
const showStudyRow=(b,r)=>!b.counter||r.adopt!=null&&r.timely!=null&&r.adopt!==r.timely;
const studyClip=(r,caption=r.key,cls='')=>{
 const target={clip:r.key,windowSource:'study',origin:null,pov:'post'};
 return `<button type="button" id="${studyRowId(r)}" class="${esc(cls)}" data-a="goto" data-page="M04" data-opts="${esc(JSON.stringify(target))}">${esc(caption)}</button>`;
};
const ferryName=b=>[b.scope==='all'?b.snapshot:'所选 '+b.ids.map(fg).join('、'),ferryModes[b.path]].join(' · ');

const ftime=ms=>ms==null?'未见':time(ms/1000);
const fclock=ms=>ms==null?'待补':ftime(ms)+' · '+ms+' 毫秒';
// 单据受限时只取独立时点。到场原件错址或已撤，a 的实启仍可核。
Trials.studyIndependent=({arrival=true}={})=>info(ferrySignals.filter(([id])=>sourceIds().includes(id)).map(
 ([id,src,win,,,,,start,,arrive,root])=>[fg(id)+' · '+src+' 窗 '+win,
  '命令根 '+(root||'未见')+' · 实启 '+ftime(start)+(id===1&&arrival!==true?'':' · 到齐 '+ftime(arrive))]
));
// 从核对凭据明确另取的编辑观察。两批原件中 b～g 同值，a 的新签观察不含送达和旧扫描。
Trials.studyWithdrawal=()=>{
 if(!svMine()||mem.hide5||mem.blocked||mem.proof?.cut!=='receipt'||mem.proof.conflict)return note('当前内容不可用。');
 const next=ferrySignals.map(row=>row[1]==='a'?{id:1,src:'a',fact:'F1-withdraw',eligible:null}:observation(row,'original'));
 const {rows,games,rates}=ferryStats(next),diff=armDiff(rows);
 const sources=list=>list.map(r=>r.src).join('、');
 return '<h2>另获研究许可 · Ferry-1-withdraw</h2>'+
  note('R-FERRY / V1 · 编辑观察 · 第 5 代。7 个窗口，6 个合格。a 缺本席有效送达，资格未定。独立实绩仍可核，不计入本批三率。')+
  info([['按窗及时采用',rates.use],['按局出现',rates.game],['按期到达',rates.due],['按期率差',diff.exact]])+
  chapter('withdraw-members','核对本批分母',info([
   ['采用可判',sources(rows.filter(r=>r.adopt!=null))],['出现可判',games.filter(g=>g.ever!=null).map(g=>fg(g.id)).join('、')],
   ['到齐可判',sources(rows.filter(r=>r.timely!=null))],['采用后按期',diff.a],['未采用时按期',diff.b]
  ])+note('e 缺到齐，g 缺选择。两臂只比较选择与到齐都可判的窗口。'));
};
function original(st){
 const row=signalFor(st),ref=st.windowRef;
 if(!row||!ref||ref.stamp!==windowStamp(row))return note('当前内容不可用。');
 const remembered=studies.get(st.studyTrail);
 const b=validFerry(remembered)?remembered:null;
 const trial=ref.source==='study',example=ref.source==='example';
 const member=b&&!b.preview&&b.ids.includes(row[0]);
 if(trial&&(!member||ref.batch!==st.studyTrail))return note('当前内容不可用。')+jump('重新选局','M01',{studyNew:true});
 const r=observation(row,trial?b.path:'original');
 const other=example&&b&&!b.preview&&!member;
 const label=trial?'本批核对 · '+ferryName(b):example?'独立教学示例 · 原始记录':'独立查阅 · 比赛库原始记录';
 const explanation=other?note('另查 '+fg(r.id)+'，不计入当前研究。保留原批　'+ferryName(b)):
  trial?'':note('按原件核对，研究中的试算不改写记录。另查不改变已选样本。');
 const returnAction=()=>{
  if(!b)return jump('重新选局','M01',{studyNew:true});
  if(b.preview)return jump('回到研究预览','M07');
  if(!st.studyTrail)return jump('对照获准研究','M07');
  // 原件所见和研究分支可以不同。回查时用研究自己的资格、筛选和可见行定位。
  const target=member?observation(row,b.path):null;
  const focusId=target&&(!target.eligible||showStudyRow(b,target))?studyRowId(target):'study-count';
  return jump('打开同批研究','M07',{focusId});
 };
 const adjacent=ferrySignals.filter(t=>t[0]===r.id&&t[2]!==r.win);
 const originals=trial?libraryClip('另查比赛库原件',r.key):example?'':all(adjacent,t=>libraryClip('另查 '+signalKey(t),signalKey(t)));
 const claim={
  a:'26:22 到齐东门内侧。比交接晚 22 秒。'+(mem.m.breach===false?'':'另据破口记录，比破口晚 12 秒。')+
    '从实启至到齐相隔 42 秒。路线与起止时刻都不能证明是否经过渡口。',
  b:'改令仍属 m2。比交接早 5 秒，另一个任务另查。',
  c:'压线走外路，仍晚到 3 秒。及时出发不能保证按期。G1 的条件时限仍成立。',
  d:r.route==null?'压线实启。时差为零，不能据此补回路线。':'恰在截止到齐。采用只按实启和路径判断。',
  e:'及时采用可判，到齐待补。不能算失败。',
  f:r.eligible?'未及时走外路，走近路仍早到 2 秒。不能断言未及时采用就必迟。':'独立近路与早到 2 秒仍可查。缺外路耗时，不作合格反例。',
  g:'启动轨不完整。到齐已知，不能倒推选择。'
 }[r.src];
 const rawRef=r.id===1?'q1 目标 · q2 命令与实启 · C5 查空 · q8 到齐':'signals.csv · '+fg(r.id)+' 行 '+r.src+' · orders / route / start / arrival';
 return top(r.key+' · 交接原窗','合成赛后 · G1 · '+r.fact+' · '+label)+explanation+
 `<div class="m-cols"><section class="stack"><h2>${fg(r.id)} / U / 1 / ${r.src} / ${r.win}</h2>
 ${info([['目标形成',fclock(r.goal)],['收报 / 释放',ftime(r.recv)+' / '+ftime(r.free)],['首可动',fclock(r.ready)],['外路行程',r.travel==null?'缺耗时 · 资格待核':'42000 毫秒'],['最晚实启',fclock(r.latest)],['实启',fclock(r.start)+' · '+(r.route||'路线未知')],['交接目标',fclock(r.end)],['实际到齐',fclock(r.arrive)],['实到减目标',r.delta==null?'缺到齐反馈':signed(r.delta)+' 毫秒']])}
 ${note('原件 V'+pad(r.id)+' · 目标 V'+pad(r.id)+(r.src==='c'?'-c':'')+' · '+rawRef)}
 </section><aside class="m-panel"><h2>${r.root?'命令根 '+r.root:'命令待补'}</h2>
 ${note(claim)}${info([['扫描',r.scanned?'完整':'有缺口'],['及时采用',r.eligible?truth(r.adopt):'不计'],['按期到达',truth(r.timely)]])}
 ${r.id===1?jump('回查原局实启','M04',{at:1540,pov:'post',atom:'E08.start',spot:'W',focusId:'m-event'}):''}
 ${bar(originals,returnAction())}
 </aside></div>`;
}
function studyRates(b,{rates}){
 return `<div class="st-rates">${all([['use','按窗及时采用'],['game','按局出现'],['due','按期到达']],([id,label])=>`<button type="button" data-a="mMembers" data-id="${id}">${label}<strong>${rates[id]}</strong></button>`)}</div>`;
}
function studyMembers(b,id){
 const {rows,games,excluded}=rowsFor(b),byGame=id==='game',data=byGame?games:rows;
 const val=r=>byGame?r.ever:id==='use'?r.adopt:r.timely;
 const list=v=>data.filter(r=>val(r)===v).map(r=>byGame?fg(r.id):r.key).join('、')||'无';
 const known=data.filter(r=>val(r)!=null);
 const text=known.map(r=>byGame?fg(r.id):r.key).join('、')||'无可判成员';
 show(({use:'按窗及时采用',game:'按局出现',due:'按期到达'})[id]+' · '+ratio(data.map(val)),
 info([['分子',list(true)],['分母',text],['明确为否',list(false)],['未知',list(null)],['排除或待核',excluded.map(fg).join('、')||'无']])+
 note(byGame?'同局任一窗有正证即算出现。无正证且另有未判窗的局暂不入分母。':'未知不作否定。关闭后点窗口名查实启、到齐及缺项。'));
}
function studyGaps({rows}){
 const reasons=rows.filter(r=>r.adopt==null||r.timely==null).map(r=>r.key+(r.timely==null?' 缺到齐反馈':r.route==null&&r.scanned?' 缺实启路线':' 缺选择，补启动扫描'));
 return reasons.length?note('待补　'+reasons.join('。')+'。'):'';
}
function studyChoices(b){
 return bar(...Object.entries(ferryModes).filter(([key])=>key==='original'||b.ids.includes(key==='missing'?5:3)).map(([key,label])=>studyToggle('mStudyPath',key,label,b.path)));
}
function studyGrid(b,stats){
 const {rows,games}=stats;
 const filter=r=>showStudyRow(b,r);
 const field=(name,value)=>`<span><small>${name}</small>${value}</span>`;
 const windowRow=r=>`<div class="st-row">${studyClip(r,r.key,'quiet')}${field('最晚',ftime(r.latest))}${field('实启',ftime(r.start)+' '+(r.route||'未知'))}${field('采用',truth(r.adopt))}${field('实到差',r.delta==null?'待补':signed(r.delta/1000)+' 秒')}</div>`;
 const shown=rows.filter(filter);
 const html=b.unit==='game'?all(games.filter(g=>g.list.some(filter)),g=>`<div class="st-by-game"><h3>${fg(g.id)} · 出现　${truth(g.ever)}${g.list.length===2?' · 两窗一早一晚':''}</h3>${all(g.list.filter(filter),windowRow)}</div>`):all(shown,windowRow);
 return `<section class="stack"><div class="split"><h2>核对原窗</h2>${bar(studyToggle('mStudyUnit','window','按窗',b.unit),studyToggle('mStudyUnit','game','按局',b.unit),studyToggle('mStudyFilter',true,'只看反例',!!b.counter))}</div>
 ${b.counter?`<p>只展开 ${shown.length} / ${rows.length} 窗，分母不变。${btn('清空筛选','mStudyAll')}</p>`:''}
 <div class="st-records">${html||note('这批没有这两类反例。')}</div>
 ${note('正为晚，零算按期。每局任一合格窗及时采用即为出现。改令不增票。')}</section>`;
}
function studyCompare(b,stats){
 const x=armDiff(stats.rows),c=stats.rows.some(r=>r.src==='c'),f=stats.rows.some(r=>r.src==='f');
 return `<aside class="m-panel"><h2>两项可判 · ${x.count} 窗</h2>
 ${info([['采用后按期',x.a],['未采用时按期',x.b],['按期率差',x.exact]])}
 ${note((c?'02/B 压线仍迟到。':'')+(f?'05/A 走近路仍早到。':'')+'只描述本批，不推断因果或胜率。')}
 ${stats.rows.length===7&&b.path==='original'?note('若补全两处缺口，差值可能从 −1/10 到 +5/12，方向未定。'):''}
 ${bar(jump('对照知识判断','K02',{ferry:true,pov:'post',build:'G1',origin:null}),jump('去图谱查分母','K01',{ferry:true,build:'G1',kAlt:b.ids.includes(2)}))}
 </aside>`;
}
Trials.studyView=st=>{
 if(studySurface(st)!=='read')return '';
 const b=batchFor(st);
 const pending=studies.get(st.studyTrail);
 if(pending?.preview&&validFerry(pending))return note('研究样本待确认。')+jump('回到研究预览','M07');
 if(!validFerry(b))return note('当前内容不可用。')+jump('重新选局','M01',{studyNew:true});
 const stats=rowsFor(b);
 const dir=stats.observations.filter(r=>r.src==='c'||r.src==='f').map(r=>studyClip(r,r.key+(r.eligible?' · 异局反例':' · 仅查原证')));
 return `<section class="stack st-knowledge"><h3>跨局对照 · ${ferryName(b)}</h3>
 ${b.independent?note('独立查阅，按当前获准的全部样本统计。'):''}
 ${studyRates(b,stats)}${studyGaps(stats)}
 ${b.path==='missing'?note('05 外路耗时待补，资格未定。独立近路仍可核。'):''}
 ${note('按期率差 '+armDiff(stats.rows).exact+'。及时启程和按期到齐要分别查证。')}
 ${bar(...dir,jump('展开跨局研究','M07'))}</section>`;
};
Trials.studyAct=(a,d)=>{
 if(a!=='mMembers')return false;
 const b=batchFor(s);
 if(validFerry(b))studyMembers(b,d.id);
 else say('当前内容不可用');
 return true;
};
function study(st){
 if(st.study==='SER-3')return visitingView(st);
 const b=batchFor(st);
 if(!validFerry(b))return note('当前内容不可用。')+jump('重新选局','M01',{studyNew:true});
 const stats=rowsFor(b),{ids,rows,games,excluded}=stats;
 const missing=stats.observations.find(r=>!r.eligible);
 const count=`${sampleSize(ids)} 份素材 · ${ids.length} 局 · ${games.length} 局 ${rows.length} 个合格窗`;
 const scope=b.scope==='all'?'全部获准':b.scope==='page'?'本页勾选':b.scope==='partial'?'跨页选择':'全选本次结果';
 const exclusions=excluded.length?info(excluded.map(i=>[fg(i),i===5?'外路耗时待补，资格未定':material(i)])):note('所选各局均有合格机会。');
 const criteria=note('仅取 G1 渡口、守方 U、席 1 的合成机会。不同局的 U 不作同一人。按来源局号去重，各独立机会等权，改令不另计。')+
 note('目标形成、收报、释放全满足才能动。最晚为交接截止减 42 秒，两端都算。只有在窗内实启外路才算及时，判否须查全窗口。到齐不晚于目标即按期。')+
 note('反驳“及时必到”和“未及时必迟”各需一例。缺路径或反馈只停相应判定。公开练习已曝光，不能作独立验证。');
 const heading=top(st.preview?'核对本批研究机会':'走外路就能按期交接吗？','赛后 · 合成 · G1 · R-FERRY / V1',jump('重新选局','M01',{studyNew:true}));
 const members=info([['题目','守方及时走外路与整队按期交接'],['来源',b.snapshot+' · 天梯 · 局号升序'],['范围',scope+' · '+(b.filter||'全部构建')+(b.query?' · '+b.query:'')],['成员',ids.map(fg).join('、')]])+(b.omitted?.length?note('手动移出 '+b.omitted.map(fg).join('、')):'')+exclusions;
 if(st.preview)return heading+`<div class="m-cols"><section><h2>${count}</h2>${members}</section><aside class="m-panel"><h2>先锁机会，再读结果</h2>${criteria}${btn('确认冻结并比较','mFreezeStudy',{},'primary')}</aside></div>`;
 return heading+`<div class="stack st-research">
 <div class="split"><h2 id="study-count" tabindex="-1">${count}</h2>${btn('恢复原版','mResetStudy')}</div>
 <div>${b.independent?'独立查阅 · ':''}${scope} · ${ferryName(b)}</div>
 ${studyRates(b,stats)}
 ${studyGaps(stats)}
 ${studyChoices(b)}
 ${b.path==='unknown'?note('只撤 03 实启路线。路仍通，压线实启但采用待核。'):b.path==='short'?note('另证 03 走近路，全扫完整。到齐时刻不变。'):''}
 ${missing?bar(note('05 外路耗时待补，资格未定。仅查独立近路和到齐。'),studyClip(missing,'05/A · 独立原证')):''}
 ${rows.length?`<div class="m-study">${studyGrid(b,stats)}${studyCompare(b,stats)}</div>`:
 `<section><h2>没有合格机会</h2>${exclusions}${note('无可判成员，比例不可算。请回比赛库调整范围。')}</section>`}
 ${chapter('members','样本、排除与方法',members+criteria)}
 ${bar(ecCompare(),resetGrant())}
 </div>`;
}
