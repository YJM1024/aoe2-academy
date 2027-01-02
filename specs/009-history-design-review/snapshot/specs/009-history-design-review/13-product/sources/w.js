/* 帝国学院 · 009 · 13C1 · 词录及地图选自 12A-origin.json */
(()=>{
const material={"words":{"G1":[{"kind":"Technology","id":"goal","revision":1,"code":"goal","name":"转运","modes":["standard"],"meaning":"研究目标","aliases":[]},{"kind":"UnitType","id":"goal","revision":1,"code":"goal","name":"转运","modes":["standard"],"meaning":"搬运单位","aliases":[]},{"kind":"UnitType","id":"u1","revision":1,"code":"u1","name":"斥候","modes":["standard"],"meaning":"侦察单位","aliases":[]},{"kind":"GameRule","id":"outer1","revision":1,"code":"outer","name":"外路","modes":["standard"],"meaning":"外路距离与通行规则","aliases":["/commonAliases/0"]},{"kind":"GameRule","id":"short1","revision":1,"code":"short","name":"近路","modes":["standard"],"meaning":"近路距离与通行规则","aliases":[]},{"kind":"Map","id":"coast1","revision":1,"code":"coast","name":"海岸","modes":["standard","custom"],"meaning":"海岸随机模板","aliases":[]},{"kind":"Map","id":"coast2","revision":1,"code":"coast","name":"海岸","modes":["standard","custom"],"meaning":"海岸固定模板","aliases":[]},{"kind":"UnitType","id":"archer","revision":1,"code":"archer","name":"弓手","modes":["standard"],"meaning":"远射单位","aliases":[]},{"kind":"BuildingType","id":"target","revision":1,"code":"target","name":"箭楼","modes":["standard"],"meaning":"防御设施","aliases":[]}],"G2":[{"kind":"GameRule","id":"outer2","revision":1,"code":"outer","name":"外路","modes":["standard"],"meaning":"外路距离与通行规则","aliases":[]},{"kind":"GameRule","id":"short2","revision":1,"code":"short","name":"近路","modes":["standard"],"meaning":"近路距离与通行规则","aliases":[]},{"kind":"Technology","id":"t1","revision":1,"code":"t1","name":"斥候","modes":["standard"],"meaning":"侦察科技","aliases":[]},{"kind":"UnitType","id":"u2","revision":1,"code":"u2","name":"先遣","modes":["standard"],"meaning":"侦察单位","aliases":["/aliases/0","/units/titleProof/0","/units/domains","/units/edges/0"]}]},"maps":{"coast1":{"pack":"A-grid","build":"G1","generator":"随机","catalog":["s","w","c","x"],"profiles":[["s","standard",2,2,"small",80,80],["w","standard",2,4,"wide",96,80],["c","custom",2,2,"c1",72,72],["x","custom",4,4,"c4",120,96]],"foodTotal":{"s":100,"w":160,"c":0,"x":240}},"coast2":{"pack":"B-grid","build":"G1","generator":"固定","catalog":["s","c"],"profiles":[["s","standard",2,2,"small",88,88],["c","custom",2,2,"c2",80,72]],"foodTotal":{"s":120,"c":140}}},"units":{"released":[["old","u1"],["new","u2"]],"expected":[["u1","old"],["u2","new"]],"titles":{"old":"旧卫","u1":"斥候","new":"新卫","u2":"先遣"},"edges":[["u1","u2","all"]],"domains":{"u1":["all"],"u2":["all"]},"titleProof":[["u1","u2","斥候","先遣"]],"stats":{"u1":{"build":"G1","mode":"standard","age":"early","upgrade":false,"name":"斥候","hp":30},"u2":{"build":"G2","mode":"standard","age":"early","upgrade":false,"name":"先遣","hp":35}},"auditedNoPeer":[["old"],["new"]]},"defaultWood":100,"commonAliases":[["GameRule","outer1","zh-CN","外圈","outerAlias"]],"aliases":[["u1","u2","zh-CN","斥候","rename"],["goal","goal","zh-CN","转接","unconfirmed"]]};
// 同文档内按教材与来源分别保存停用状态。只读许可不从导航帧继承。
const sources={
 pair:true,pairEpoch:1,rename:true,nameEpoch:1,
 directory:true,permit:1,coverage:true,continuity:true,sea:true,
 release:true,observation:true,wood:{coast1:true,coast2:true}
};
Trials.pairOk=()=>sources.pair;
Trials.pairEpoch=()=>sources.pairEpoch;
Trials.renameOk=()=>sources.rename;
Trials.renameEpoch=()=>sources.nameEpoch;
function changeSource(key,epoch,ok){
 if(sources[key]!==ok){sources[key]=ok;sources[epoch]++}
}
function permit(){
 return sources.directory&&svPersonal()&&s.wPermit===sources.permit;
}
const pedigreePage=x=>x.pedigree||x.page==='W04'&&x.pane==='family';
Trials.wStamp=x=>{
 if(!x.page.startsWith('W'))return;
 if(pedigreePage(x))x.wPermit=sources.permit;
 if(x.page==='W02'&&x.entry==='u2')x.wName=sources.nameEpoch;
};
Trials.wRevalidate=x=>{
 if(!x.page.startsWith('W')||x.econ==='EC')return;
 if(x.page==='W01'&&x.wName!==sources.nameEpoch){
  x.wName=sources.nameEpoch;
  x.wp=0;
 }
 if(x.page==='W02'){
  if(x.entry==='u2'&&x.q?.trim()==='斥候'&&(!sources.rename||x.wName!==sources.nameEpoch))x.staleAlias=true;
  if(x.entry==='coast1'||x.entry==='coast2')x.noWood=!sources.wood[x.entry];
  x.missing=!sources.observation;
 }
 if(x.page==='W03'){
  // 先保存入站题目。切到 G1 科技题时，不得把未编辑的 G2 路线重建成 G1。
  if(x.topic==='route'&&!x.route)x.route=inbound();
  const draft=x.wEdits?.route;
  // 外路配对到期不影响独立近路，近路切回外路时仍须按当前配对重验。
  if(draft&&draft.pairEpoch!==sources.pairEpoch&&draft.fields.routebuild==='G2'&&draft.fields.road==='outer'){
   delete x.wEdits.route;
   x.wRouteChanged=true;
  }
  const r=x.route;
  if(r){
   r.unpaired=!sources.pair;
   if(r.borrow&&(!sources.pair||r.pairEpoch!==sources.pairEpoch)){
    r.borrow=false;
    x.wRouteChanged=true;
   }
  }
 }
 if(x.page==='W04'){
  x.unpaired=!sources.pair;
  x.noRename=!sources.rename;
  x.omitPatch=!sources.release;
  x.omitMerge=!sources.sea;
  x.line=!sources.directory?'deny':!sources.coverage?'gap':!sources.continuity?'noa':'full';
 }
 if(pedigreePage(x)&&(!sources.directory||x.wPermit!==sources.permit||!svPersonal())){
  x.focusB=false;x.grp=0;x.branch=null;
 }
};
function changeReading(key,v){
 switch(key){
 case 'unpaired':changeSource('pair','pairEpoch',!v);break;
 case 'noRename':changeSource('rename','nameEpoch',!v);break;
 case 'noWood':if(Object.hasOwn(sources.wood,s.entry))sources.wood[s.entry]=!v;break;
 case 'missing':sources.observation=!v;break;
 case 'omitPatch':sources.release=!v;break;
 case 'omitMerge':if(permit())sources.sea=!v;break;
 case 'line':
  if(!permit())break;
  if(v==='deny')changeSource('directory','permit',false);
  else{
   sources.coverage=v!=='gap';
   if(sources.coverage)sources.continuity=v!=='noa';
  }
  break;
 }
}
const nav=['资料索引','实体详情','规则比较','构建变化'],pages=['W01','W02','W03','W04'];
const kindName={GameRule:'机制',Technology:'科技',UnitType:'单位',BuildingType:'建筑',Map:'地图'};
const post=()=>s.pov==='post';
const opts=(a,v)=>a.map(([k,t])=>'<option value="'+esc(k)+'" '+(String(v)===String(k)?'selected':'')+'>'+esc(t)+'</option>').join('');
const sel=(k,title,a,v,auto=false)=>'<label class="w-control">'+title+'<select id="w-'+k+'" name="'+k+'" '+(auto?'data-a="wSet" data-key="'+k+'"':'')+'>'+opts(a,v)+'</select></label>';
const choice=(k,title,on,auto=false)=>'<label class="w-check"><input type="checkbox" name="'+k+'" id="w-'+k+'" '+(on?'checked':'')+(auto?' data-a="wSet" data-key="'+k+'"':'')+'>'+title+'</label>';
const num=(k,title,v,max=99999999)=>'<label class="w-control">'+title+'<input id="w-'+k+'" name="'+k+'" type="number" required min="0" max="'+max+'" step="1" value="'+v+'"></label>';
const seg=(key,a,v)=>'<div class="bar" data-roving>'+a.map(([k,t])=>'<button type="button" id="w-'+key+'-'+k+'" data-a="wSet" data-key="'+key+'" data-value="'+k+'" aria-pressed="'+(v===k)+'">'+t+'</button>').join('')+'</div>';
const proof=(title,where,detail)=>btn('查看依据 · '+title,'wProof',{title,where,detail},'quiet');
const note=(t,p)=>'<div class="w-note"><strong>'+t+'</strong><div>'+p+'</div></div>';
const pair=(a,b)=>'<div class="w-pair"><div>'+a+'</div><div>'+b+'</div></div>';
const section=(t,p)=>'<section class="w-section"><h2>'+t+'</h2>'+p+'</section>';
const submit=(label)=>'<button class="primary" type="submit">'+label+'</button>';
const form=(action,items,label,reset=true)=>'<form class="w-search" data-a="'+action+'">'+items+submit(label)+btn('取消编辑','wCancel')+(reset?btn('重置为左列','wReset'):'')+'</form><div id="w-draft" role="status" hidden>条件未应用。重新应用后再查结果，或取消编辑。</div>';
const learned=()=>!post()?'当时可知　':s.origin!=null?'原局 G1 · '+clock(s.origin)+'　':'独立查阅　';
const hh=n=>clock(Math.floor(n/1000))+(n%1000?'.'+String(n%1000).padStart(3,'0'):'');
const shortRef=r=>r.kind+'/'+r.id+'@'+r.revision;
const verOpts=[['G1','G1'],['G2','G2']];
const published=v=>v+' · 标准包 '+v.slice(1)+' · 中文 · 资料册 book'+v.slice(1)+'@1';
function index(){
 const build=s.unset?'':s.build,raw=s.q||'',q=raw.trim(),kind=s.kind||'',p=s.wp||0;
 const list=(material.words[build]||[]).filter(r=>(!kind||r.kind===kind)&&(!q||[r.code,r.name,r.id].includes(q)||
  (!s.noAlias&&((r.id==='outer1'&&q===material.commonAliases[0][3])||(sources.rename&&r.id==='u2'&&q===material.aliases[0][3])))));
 const key=r=>q?r.code+'|'+shortRef(r):r.kind+'|'+r.name+'|'+shortRef(r);
 list.sort((a,b)=>key(a).localeCompare(key(b),'zh-CN'));
 const items=list.slice(p*4,p*4+4).map(r=>{
  const hit=q&&q!==r.name&&!([r.code,r.id].includes(q))?' · '+(r.id==='u2'?'旧称':'别名')+'「'+esc(q)+'」':'';
  return '<button type="button" class="w-row" data-a="wOpen" data-id="'+r.id+'" data-kind="'+r.kind+'"><span>'+kindName[r.kind]+'</span><strong>'+r.name+' <small>'+shortRef(r)+'</small></strong><span>'+r.meaning+hit+'</span>'+icon('next')+'</button>'
 }).join('');
 return '<h1>游戏 Wiki</h1><p>先选构建，再按词义打开原条。标准模式 · 简体中文</p>'+
 form('wFind',sel('ver','构建',[['','未指定'],...verOpts],build)+sel('kind','分类',[['','全部类型'],...Object.entries(kindName)],kind)+
 '<label class="w-grow">名称或原码<input name="q" id="w-q" type="search" maxlength="60" placeholder="外圈、斥候、转运…" value="'+esc(raw)+'"></label>'+choice('noAlias','仅用规范名和原码',s.noAlias),'查询',false)+
 '<div class="bar">'+btn('外圈 · G1','wOuter')+btn('斥候 · G2','wScout')+btn('清空检索','wClear')+'</div>'+
 '<div id="w-computed">'+(!build?note('先选择要查的构建','保留检索词与分类。'):
 '<p>'+published(build)+'</p><div class="split"><h2>'+(list.length>1&&q?'请按类型和含义选择':'词条目录')+'</h2><span>共 '+list.length+' 条</span></div>'+
 (items||note('当前条件没有命中','检查原码或清空检索，其他版本须另选。'))+
 (list.length>4?'<div class="bar">'+(p?btn('上一页','wPage',{id:p-1}):'')+' 第 '+(p+1)+' / '+Math.ceil(list.length/4)+' 页 '+((p+1)*4<list.length?btn('下一页','wPage',{id:p+1}):'')+'</div>':''))+'</div>';
}
function detail(){
 if(s.staleAlias)return '<h1>原入口已失效</h1>'+note('请按规范名或原码重选','不能从旧检索词续读本条。')+jump('重查原检索','W01',{build:'G2',q:s.q||'',kind:s.kind||''});
 if(s.pedigree)return member(s.pedigree);
 const v=s.build,r=material.words[v]?.find(row=>s.entry?row.id===s.entry&&(!s.type||row.kind===s.type):row.code==='outer');
 if(!r)return '<h1>选择资料</h1>'+jump('查阅词条','W01');
 const intro='<h1>'+r.name+' · '+kindName[r.kind]+'</h1><p>'+learned()+'查阅 '+v+' · '+shortRef(r)+' · 中文</p>'+
 '<p>'+r.meaning+(s.q?'。检索词「'+esc(s.q)+'」':'')+'</p>';
 if(r.kind==='GameRule')return intro+routeDetail(r);
 if(r.kind==='Map')return intro+maps(r.id);
 const scouting=['u1','u2','t1'].includes(r.id),tech=r.kind==='Technology'&&r.id==='goal';
 return intro+note('基础 · '+published(v),scouting?(r.id==='u2'&&sources.rename&&!s.noAlias?'有据旧称「斥候」。侦察科技另有身份。':'同名不能证明升级关系。'):
 tech?'研究 A 后，甲可同时准备 B 和 C。乙要查独立替代 D。':r.kind==='UnitType'&&r.id==='goal'?'与同码科技分列，不能用来试排研究。':'先核基础属性、升级和结算顺序，再对照观测。')+
 proof('词义',v+' · /words/'+v+' · '+shortRef(r),r.name+' · '+r.meaning+(r.id==='u2'&&sources.rename&&!s.noAlias?' · /aliases/0，/units/titleProof/0 与对应域、边':''))
 +(['archer','target'].includes(r.id)?stats():tech?jump('比较转运排程','W03',{topic:'tech',build:'G1'}):r.id==='u2'||r.id==='u1'?jump('查更名与生命变化','W04',{pane:'names'}):'');
}
function routeDetail(r){
 const near=r.code==='short',v=s.build,length=near?36:v==='G1'?84:100,duration=Math.ceil(length*1000/2);
 const linked=svPersonal()&&!near&&v==='G1'&&s.q?.trim()==='外圈'&&!s.kind&&s.entry==='outer1';
 const routeOpts={...inherited(s),build:v,topic:'route',road:near?'near':'outer',...(linked?{wikiTerm:s.q}:{})};
 const read=post()&&!near;
 const pins=linked?'<p>原条 duration · 外圈 · 不限类型 · 按原码和引用排序（code,ref）· 行 13</p>':'';
 return note('按条件推导 · '+duration/1000+' 秒',length+' 距离单位 × 1000 ÷ 2，向上取整加准备 0，得 '+duration+' 毫秒。四骑同速且全程通畅。')+
 proof('路线条件值',v+' · /layouts/'+v+'/'+r.code+'_u · rules@1 / speed_u_per_s',length+' 距离单位 · 速度 2 单位/秒 · 4 人 · '+duration+' 毫秒。仅说明演练条件。')+
 '<div class="bar">'+jump('另试路线条件','W03',routeOpts,'primary')+(post()?jump('比较 G1 与 G2','W04',{build:'G1'}):'')+'</div>'+
 '<p>独立规则图 · 不代表实战轨迹或当时可见地区。</p>'+ferryArt({static:true,build:v})+routeKey('S','四骑同速且通畅时 '+(v==='G1'?42:50)+' 秒')+routeKey('F','全程通畅才为 18 秒')+
 section('同版案例',pins+(read&&linked&&!s.filterCase?
 '<p>FG-01/A · G1 · 与外圈绑定的独立教学窗。只看当时获准的席位和对象。</p>'+
 jump('查看 lead 第 2 代 · 25:12','M04',{at:1512,limit:1512,build:'G1',pov:'u',wikiCase:'case1',origin:null}):
 '<p>当前条件下没有可看的片段。保留合法行程，不借用其他构建。</p>')+
 (read&&linked?choice('filterCase','只看其他窗口',s.filterCase,true):''))+
 (post()?jump('回目录重选','W01',{build:v,q:s.q||'',kind:s.kind||'',noAlias:!!s.noAlias}):'');
}
function maps(id){
 const m=material.maps[id],sig=s.profile||'s',row=m.profiles.find(p=>p[0]===sig);
 const wood=s.wood||'default',unknown=wood==='default'&&s.noWood;
 const qty=wood==='default'?material.defaultWood:Number(wood);
 const src=wood==='default'?'同版默认 /defaultWood':'显式输入 wood';
 return sel('profile','双人规格 · '+m.pack,m.profiles.filter(p=>p[2]<=2).map(p=>[p[0],(p[1]==='standard'?'标准':'自定义')+' · '+p[4]]),sig,true)+
 note('模板 · '+m.pack+' · '+m.generator+' · '+row[5]+'×'+row[6]+' 格',m.foodTotal[sig]+' 食 · 双人 · '+row[4]+'。生成实况须另查。')+
 proof('地图规格','G1 · /maps/'+id+'/profiles · foodTotal/'+sig,m.pack+' · '+row[4]+' · '+row[5]+'×'+row[6]+' 格 · '+m.foodTotal[sig]+' 食')+
 jump('切到 '+(id==='coast1'?'B-grid 固定模板':'A-grid 随机模板'),'W02',{build:'G1',entry:id==='coast1'?'coast2':'coast1'})+
 section('初始木材 · '+m.pack+' 独立配置练习','<p>两包各用一份配置练习。移除默认仅影响当前包，换回本包后仍须补证。</p>'+sel('wood','初始木材',[['default','未传，采用默认'],['100','显式 100'],['0','显式 0']],wood,true)+choice('noWood','移除默认依据',s.noWood,true)+
 (unknown?note('默认值待核','请补同版配置，或明确指定木材。'):note(qty+' 木',src+' · 配置签名'+(qty?'与有据默认相同':'独立，零有效'))+
 proof('初始木材','G1 · /cfg · '+src,'配置版本 1 · 速度 1.50 · 木材 '+qty+'。可撤该来源，不连带另一输入。')))+
 '<details id="w-sample"><summary>另查生成样本的已测席</summary>'+sample()+'</details>';
}
function sample(){
 const seats=[[10,12],[15,s.missing?null:false],[11,null]],full=seats.filter(l=>!l.includes(null));
 const known=seats.flat().filter(n=>n!==null),hits=known.filter(Boolean).length;
 return '<div class="stack"><p>独立双人样本，六份材料各去重复、失败、重抽一份，余三布局。原初态重跑不加权。</p>'+
 choice('missing','移除 202 的不可达观测',s.missing,true)+
 note('完整布局等权 '+full.reduce((a,b)=>a+b.filter(Boolean).length*50,0)/full.length+'%','完整 '+full.length+' / 3 布局。已测席可达 '+hits+' / '+known.length+'，应测 6 席。')+
 '<table><caption>种子与路径长 · 距离单位</caption><thead><tr><th>种子</th><th>席一</th><th>席二</th></tr></thead><tbody>'+
 seats.map(([a,b],i)=>'<tr><th>'+101*(i+1)+'</th><td>'+a+'</td><td>'+(b===null?'缺测':b===false?'不可达':b)+'</td></tr>').join('')+'</tbody></table></div>';
}
const init={civ:'a',slot:'2',done:false,food:90,gold:60,deadline:45000,free:0};
function schedule(t,left){
 const a=t.civ==='a',name=a?'甲':t.civ==='b'?'乙':'文明未知';
 const head='<b>'+(left?'左 · 基线':'右 · 假设')+' · '+name+'</b><p>'+t.food+' 食 '+t.gold+' 金 · '+t.slot+' 槽 · '+(t.done?'A 已生效':'A 未研究')+' · 截止 '+t.deadline+' 毫秒</p>';
 if(t.civ==='?')return head+note('文明待核','缺少研究方，补文明后再核路线。');
 const f=a?(t.done?50:90):0,g=a?60:100;
 const route=a?'甲禁用 D，共同先修 A 只需一次。':'乙的 B 与 C 互斥。独立 D 无需 A。';
 const lack=[f>t.food?'缺 '+(f-t.food)+' 食':'',g>t.gold?'缺 '+(g-t.gold)+' 金':''].filter(Boolean).join('，');
 if(lack)return head+note(lack,route+'需 '+f+' 食 '+g+' 金。无后续收入，无法排程。');
 const start=t.done?0:12000;
 const seq=a&&!t.done?[['A',1,0,start,40,0]]:[];
 if(!a)seq.push(['D',1,0,45000,0,100]);
 else{
   const second=t.slot==='2'?Math.max(t.free,start):Infinity;
   // 单槽串行也要纳入比较。按完工点择早，平局优先 B、C。
   const plans=[[['B',1,start,start+20000,50,0],['C',2,second,second+30000,0,60]],
    [['C',1,start,start+30000,0,60],['B',2,second,second+20000,50,0]],
    [['B',1,start,start+20000,50,0],['C',1,start+20000,start+50000,0,60]]];
   const end=arr=>Math.max(...arr.map(i=>i[3]));
   seq.push(...plans.sort((a,b)=>end(a)-end(b))[0]);
 }
 const end=Math.max(...seq.map(i=>i[3])),margin=t.deadline-end;
 const text=end/1000+' 秒 · '+(margin>0?'余 '+margin+' 毫秒':margin===0?'恰好达标':'晚 '+(-margin)+' 毫秒');
 let food=t.food,gold=t.gold;
 return head+note(text,route+'余 '+(t.food-f)+' 食 '+(t.gold-g)+' 金。')+
 '<ol class="w-ledger">'+seq.map(([n,slot,start,finish,f,g])=>'<li>'+n+' · 槽 '+slot+' · '+start+'～'+finish+' 毫秒<br>付 '+(g?g+' 金':f+' 食')+'，余 '+(food-=f)+' 食 '+(gold-=g)+' 金</li>').join('')+'</ol>'+
 proof((left?'左':'右')+'侧排程','G1 · Technology/goal@1 · tech · slots',name+' · '+text+'。'+seq.map(([n,i,t,end])=>n+' 槽'+i+' 从 '+t+' 到 '+end).join('，')+' 毫秒。');
}
function tech(){
 const t=s.trial||init;
 return '<p><b>G1 · 转运研究</b>　早期，开工支付，完成即生效。实验室第一槽从零可用，无在研、未来收入与延迟。起止和含等截止均为游戏毫秒。</p>'+
 form('wTrial',sel('civ','文明',[['a','甲'],['b','乙'],['?','未知']],t.civ)+sel('slot','可用槽',[['2','双槽'],['1','单槽']],t.slot)+
 num('food','食物',t.food)+num('gold','黄金',t.gold)+num('deadline','截止毫秒',t.deadline)+num('free','第二槽释放毫秒',t.free)+
 choice('done','A 已生效',t.done),'应用条件')+
 pair(schedule(init,true),'<div id="w-computed">'+schedule(t,false)+'</div>')+
 section('先修、禁用与替代','<div class="w-tree"><b>A<br>40 食 · 12 秒</b><span>→</span><div><b>B　50 食 · 20 秒</b><b>C　60 金 · 30 秒</b></div><span>→</span><b>甲<br>全部满足</b></div>'+
 '<p>甲先做 A，再做 B 和 C，取较晚生效点。乙选 D，100 金，45 秒。各槽结束时即可接下一项。缴费本身不能跳过先修。</p>')+
 '<details id="w-resume"><summary>另算在研 · 已付 A，进度待核</summary>'+resume()+'</details>';
}
function resume(){
 const single=s.single,progress=s.progress||'?',base=5000+12000+(single?50000:30000),lo=base-(progress==='?'?5000:+progress),hi=progress==='?'?base:lo;
 return '<div class="stack"><p>独立题 · 甲 · 当前 5000 毫秒，余 50 食 60 金。单列已付 40 食，截止 45000 含等。</p>'+
 sel('progress','A 已做毫秒',['?','0','1999','2000','5000'].map(v=>[v,v==='?'?'未知':v]),progress,true)+choice('single','单槽续排',single,true)+
 note('绝对完成 '+(lo===hi?hi:lo+'～'+hi)+' 毫秒',lo>45000?'确定超时 · 至少晚 '+(lo-45000)+' 毫秒':hi>45000?'按期待核':hi===45000?'恰好达标':'按期')+'</div>';
}
const atkInit={hit:'4999',target:'building',noTime:false,unordered:false,extra:'6'};
function stats(){
 return section('属性与升级','<p>标准 G1 · 甲 · 早期 · 步长 1 hp。弓手生命 40，攻击 8→10，防护 1。箭楼生命 180，攻击 5→7，防护 3。</p>'+
 note('5000 毫秒起攻击加 2','本题有升级先于结算的独立依据。受击量不能倒推出箭楼攻击。')+
 proof('升级生效','G1 · stats-unit / stats-building / stats-upgrade / stats-order','基础攻击加 2 hp · 生效 5000 毫秒 · 同刻升级先于结算')+
 jump('进入单弹计算','W03',{build:'G1',topic:'attack'}));
}
function hitCalc(x,t){
 const atk=8+(t>=5000?2:0),base=Math.max(0,atk-3);
 const plus=x.target==='building'?Math.max(0,+x.extra-2):0;
 const value=Math.max(1,Math.floor((base+plus)*3/2));
 return {value,formula:'⌊('+base+(x.target==='building'?'＋'+plus:'')+')×3/2⌋＝'+value+' hp'};
}
const whereHit=x=>'G1 · layout1 · hit.hp · UnitType/archer@1 → '+(x.target==='building'?'BuildingType':'UnitType')+'/target@1 · attack / '+(x.target==='building'?'armorBuilding':'armorUnit')+' / order / tech';
function hitSide(x,right){
 const side=right?'右':'左',dest=x.target==='building'?'建筑':'单位',calc=hitCalc(x,x.hit);
 const bad=!x.target||x.noTime,both=x.unordered&&x.hit==='5000';
 const result=bad?(!x.target?'缺少目标':'生效时点待核'):both?'同刻顺序未知':calc.value+' hp';
 const why=bad?'重新选择后应用，当前无确定值。':both?'先结算或先升级，分别为 '+hitCalc(x,4999).value+' 或 '+calc.value+' hp。':calc.formula;
 return '<b>'+side+' · '+(!x.target?'目标未选':dest)+' · '+x.hit+' 毫秒</b>'+
 note(result,why)+(bad?'':proof(side+'侧单弹',whereHit(x),why+' · '+x.hit+' 毫秒 · 基础 8 对 3'+(dest==='建筑'?'，额外 '+x.extra+' 对 2':'')+' · 5000 毫秒生效'+(both?'，同刻无序':'，升级先于结算')))+
 (right&&!bad&&!both?jump('查升级原条','W02',{entry:'archer',build:'G1'}):'');
}
const oldRecord={...atkInit,hit:'5000'};
const field='左侧 G1 · layout1 · 建筑单弹 · 显示修订 1';
const recheck='请求 5000 毫秒，误取 4999 毫秒。升级在 5000 毫秒先于结算生效。';
const defect=()=>section('核对旧显示 · 合成错例','<p>'+field+'。请求 5000 毫秒时，这个数值仍来自前一毫秒。点数值核验。</p>'+
 btn('左侧旧值 · 13 hp','wErratum',{},'primary')+btn('重新核对当前修订','wCurrent')+
 (s.currentHit?note('当前修订 · 16 hp',hitCalc(oldRecord,5000).formula+'。演示仅重读，旧图仍保留。'):''));
function attack(){
 const x=s.attack||{...atkInit,hit:s.hit||'5000',target:s.target||'building'};
 return '<p>G1 · 甲 · 早期 · 弓手确定命中一弹。基础攻防 8 对 3，建筑另算 6 对 2。5000 毫秒升级先于结算，攻击者基础攻加 2。</p>'+
 (s.compareOld&&svPersonal()?defect():'')+
 form('wAttack',sel('target','作用目标',[['building','建筑'],['unit','单位'],['','未选']],x.target)+
 sel('hit','结算毫秒',[['4999','4999 毫秒'],['5000','5000 毫秒']],x.hit)+sel('extra','建筑额外攻击',[['6','6 hp'],['4','4 hp']],x.extra)+
 choice('noTime','清除科技生效时点',x.noTime)+choice('unordered','撤同刻顺序',x.unordered),'应用攻击')+
 pair(hitSide(atkInit,false),'<div id="w-computed">'+hitSide(x,true)+'</div>')+
 '<p>按通道扣防，最低 0。求和后乘 3/2，向下取整，至少 1 hp。单位不读建筑额外通道。</p>'+
 '<details id="w-observe"><summary>另查独立观测 · 箭楼受击</summary><div class="stack">'+
 sel('after','结算后生命',[['104','104 hp'],['105','105 hp'],['gap','缺结算']],s.after||'104',true)+
 choice('lateObs','知晓延后到 5002 毫秒',s.lateObs,true)+
 (s.lateObs||s.after==='gap'?note('该观测不入选','补同轨结算与可知证据后重查。'):
 note('实损 '+(120-Number(s.after||104))+' hp','120 → '+(s.after||104)+'。本例固定按 5000 毫秒建筑理论 16 hp，'+(s.after==='105'?'有分歧，保留两值。':'数值一致。'))+
 proof('观测','OBS1 · P1 · a17 第 1 代 / b28 第 2 代 · p4 / event9','5000 命中，5001 知晓及截止，序 1、2、3。已隔离其他损益。'))+
 '</div></details>';
}
function erratum(){
 show('异议与复核 · '+field,
 '<form class="stack" data-a="wPreview" data-dirty-guard><p>'+whereHit(oldRecord)+'</p><p>'+recheck+'</p>'+
 note('实得 13 hp · 步长 1 hp','基础攻防 8 对 3，建筑额外 6 对 2。当前修订核验值 16 hp。')+
 '<label class="w-control">预期值（hp）<input type="number" name="expected" min="1" max="9999" required step="1" value="16"></label>'+
 '<label class="w-control">复现步骤<input type="text" name="steps" required maxlength="240" pattern=".*\\S.*" value="左 G1 建筑单弹，比较 4999 和 5000 毫秒"></label>'+
 '<div class="bar">'+submit('预览勘误')+btn('放弃草稿','discardPanel')+'</div></form>');
}
function preview(data){
 show('勘误预览 · 仅本人可见','<div class="stack"><p>'+field+' · '+whereHit(oldRecord)+'</p><p>'+recheck+'</p>'+
 note('实得 13 hp · 预期 '+esc(data.get('expected'))+' hp','步长 1 hp。'+esc(data.get('steps')))+
 '<p>4999 毫秒 · '+hitCalc(oldRecord,4999).formula+'<br>5000 毫秒 · '+hitCalc(oldRecord,5000).formula+'</p>'+
 '<p>影响范围仅含本人读到这次旧显示的比较栏。未改写原件、实战或答卷。尚未提交，无受理回执或重算。</p>'+
 btn('取消预览，回原字段','closeAllPanels')+btn('继续编辑','close')+'</div>');
}
const receipt={now:1512000,edge:1518000,edge1:1518001,late:1522000,missing:null};
const released={now:1512000,late:1522000,beyond:1541000,missing:null};
const baseRoute={routebuild:'G1',road:'outer',pass:'clear',start:1512000,borrow:false,open:false,rec:'now',release:'now',order:'known',prep:0};
const inherited=x=>Object.fromEntries(['bRec','bFree','bOrder','bPrep','bOpen','start','bScout','bMoney','bExit','bResponse','bGuard','bNear','bAlert','bZoom','bProof'].filter(k=>x[k]!=null).map(k=>[k,x[k]]));
function inbound(){
 const x={...baseRoute,routebuild:s.build,road:s.road||'outer',unpaired:!sources.pair};
 if(s.bRec in receipt)x.rec=s.bRec;
 if(s.bFree in released)x.release=s.bFree;
 if(s.bOrder==='unknown')x.order=s.bOrder;
 if(['6000','6001'].includes(String(s.bPrep)))x.prep=Number(s.bPrep);
 if(Number.isInteger(s.start)&&s.start>=1512000&&s.start<=1540000)x.start=s.start;
 x.open=s.bOpen==='yes';
 return x;
}
const crossed=x=>({...inherited(s),build:x.routebuild,pairEpoch:sources.pairEpoch,bRec:x.rec,bFree:x.release,bOrder:x.order,bPrep:String(x.prep),start:x.start,bOpen:x.open?'yes':'no'});
function timingFacts(x){
 const g2=x.routebuild==='G2',near=x.road==='near',borrowing=g2&&x.borrow&&!near&&sources.pair&&x.pairEpoch===sources.pairEpoch;
 const timed=(post()||s.pov==='u'&&s.limit>=1512)&&(!g2||borrowing)&&!s.project;
 const len=near?36:g2?100:84,prep=timed?x.prep:0,t=Math.ceil(len*1000/2)+prep;
 const latest=1560000-t,rec=receipt[x.rec],release=released[x.release];
 const gaps=[rec==null?'收报':null,release==null?'释放':null,x.order==='unknown'?'同刻先后':null].filter(Boolean);
 // 任务下界和路线可用下界独立于送达、人员释放。收报时点有证但先后未知时，只作独立下界，不给精确首动。
 const lower=Math.max(1488000,1512000,rec??0,release??0);
 const ready=gaps.length?null:lower;
 const least=x.pass==='speed'?1+prep:t;
 const late=lower+least-1560000;
 return {len,prep,t,latest,borrowing,timed,gaps,lower,ready,late};
}
function routeValue(x,left=false){
 const v=x.routebuild,g2=v==='G2',near=x.road==='near';
 const {len,prep,t,latest,borrowing,timed,gaps,lower,ready,late}=timingFacts(x);
 const premise=x.pass==='clear';
 const src=v+' · /layouts/'+v+'/'+(near?'short':'outer')+'_u · rules@1';
 const header='<b>'+(left?'左 · G1 基线':'右 · '+v+(g2&&!borrowing?' 独立查阅':' 假设'))+'</b>'+
 routeKey(near?'F':'S',premise?'通畅时 '+t/1000+' 秒':({closed:near?'近路封锁':'南外路封锁',unknown:'全程通行待核',speed:'速度待核'})[x.pass]);
 const refusal=timed&&late>0?'排除按期交接 · 至少迟 '+late+' 毫秒':'';
 const gap=timed&&gaps.length?'缺'+gaps.join('、')+'依据。首可动与精确余量待核。':'';
 if(!premise)return header+note(x.pass==='closed'?'封闭 · 不适用':x.pass==='unknown'?'通行未知':'条件待核','无确定行程。请补'+(x.pass==='speed'?'速度':'通行')+'依据。'+gap+(refusal||''));
 const detail=len+' 距离单位 × 1000 ÷ 2，向上取整，另加准备 '+prep+' 毫秒。';
 const read=header+note(t/1000+' 秒 · '+t+' 毫秒',detail)+
 proof((left?'左':'右')+'侧行程',src,detail+(borrowing?'另有外路配对，按 G1 只替换距离。':g2?'按独立四路登记。':'四骑同速 · courier → drill · road · route.travel_ms'));
 if(!timed)return read+'<p>'+(g2?(!sources.pair&&!near?'外路未配对，不做换距。':'')+'仅查 G2 定义，不含原局时限及案例。':s.project?'备战独立条件，不引用原局。':'当前仅可查静态值。')+'</p>';
 const slack=latest-x.start;
 const point=n=>n===0?'压线 · 余 0 毫秒':n>0?'余 '+n+' 毫秒':'晚 '+(-n)+' 毫秒';
 const tr=borrowing?'仅替换外路距离 · ':'';
 if(ready==null)return read+'<p>'+tr+'最迟 '+hh(latest)+'</p>'+
 note(refusal||'机会待核',gap+'可证下界 '+hh(lower)+'。'+(refusal?'按现有下界已超过期限。':'不能确认按期，也未证必迟。'));
 const initial=latest-ready;
 return read+'<p>'+tr+'最迟 '+hh(latest)+' · 首可动 '+hh(ready)+' · 初始'+(initial>=0?'余量 ＋'+initial+' 毫秒':'已迟 '+(-initial)+' 毫秒')+'</p>'+
 (x.start<ready?note('原拟启 '+hh(x.start)+' 失效','早于首可动，'+(ready>1540000?'本题刻度内无可选点。':'请主动重选。')):
 note('拟启 '+hh(x.start)+' · '+point(slack),
 slack>=0||x.open?(slack<0?'假设截止后仍通畅，':'')+'预计到达 '+hh(x.start+t)+'（'+(x.start+t)+' 毫秒）':'截止后通行未证，不能外推到达。'));
}
function routeLinks(x){
 const g2=x.routebuild==='G2',ret=post()&&s.origin!=null;
 const {timed,ready}=timingFacts(x);
 const fromG1='<div class="bar">'+jump('核原局路线','W02',{build:'G1',entry:'outer1'})+
 jump('核原局时限','W03',{build:'G1',topic:'route',checkedBase:true})+'</div>';
 const outer=timed&&x.road==='outer'&&x.pass==='clear';
 const follow=outer?jump(g2?'查 G2 时限条件':'核时限与反例','K02',crossed(x),'primary'):'';
 const next=outer&&(ready==null||x.start>=ready)?
 jump(ready==null?'带缺项核对时限':'带此假设去推演','B02',{...crossed(x),bCompare:'yes'}):'';
 return (ret?fromG1:'')+'<div class="bar">'+follow+next+
 (post()?jump('查看构建差异','W04',{build:'G1',wikiTerm:s.wikiTerm||''}):'')+'</div>';
}
function route(){
 const x=s.route||inbound();
 const starts=[...new Set([1512000,1516000,1518000,1518001,1519000,1522000,x.start])].sort((a,b)=>a-b);
 const offer=post()||s.pov==='u'&&s.limit>=1512;
 if(s.project==='SER-3')return '<p>系列赛第三案 · 比赛外准备。赛制禁止输送，试算不能解除禁令。</p>'+
 routeValue(baseRoute,true)+note('两项同时投入缺 10 木','现有 100，需 60＋50 木。不能把同一余额算两次。')+
 jump('核单挑占用','B02',{mode:'solo',origin:null});
 return '<p>'+learned()+'G1 固定演练 · 四骑同速，每秒 2 距离单位。'+(offer?'时限题按 25:12 路线就绪、26:00 含等，通行保证最远到截止。左侧收报及释放均为 25:12，准备 0 毫秒。':'')+'</p>'+
 (s.wRouteChanged?'<p class="w-note">外路配对依据已变化。请核对现有条件，另行确认比较。</p>':'')+
 form('wRoute',sel('routebuild','右侧构建',verOpts,x.routebuild)+sel('road','路线',[['outer','南外路'],['near','近路']],x.road)+
 sel('pass','通行条件',[['clear','假设通畅'],['closed','封锁'],['unknown','通行未知'],['speed','速度缺证']],x.pass)+
 (offer?sel('rec','收报时刻',Object.entries(receipt).map(([k,n])=>[k,n==null?'缺证':hh(n)]),x.rec)+
 sel('release','整队释放',Object.entries(released).map(([k,n])=>[k,n==null?'缺证':hh(n)]),x.release)+
 sel('order','收报与判断先后',[['known','先收报再判断'],['unknown','同刻先后未知']],x.order)+
 sel('prep','额外准备毫秒',[['0','0'],['6000','6000'],['6001','6001']],x.prep)+
 sel('start','拟启时刻',starts.map(n=>[n,hh(n)]),x.start)+
 choice('borrow','另立 G2 比较 · 仅换外路距离，沿用 G1 四骑同速及所选收报、释放、先后、准备与通行条件，26:00 含等',x.borrow)+
 choice('unpairedRoute','移除 G2 外路配对',x.unpaired)+choice('open','假设截止后仍通畅',x.open):''),'应用路线')+
 pair(routeValue(baseRoute,true),'<div id="w-computed"><div id="w-route-right">'+routeValue(x)+'</div></div>')+
 '<div id="w-route-links">'+routeLinks(x)+'</div>';
}
const hp={a:40,a2:42,b:50,b1:30,b2:22,c:12,d:16,cd:25};
const side=k=>['a','b','c','d'].includes(k)?'L':'R';
const visit=k=>jump('查 '+k+' · '+hp[k]+' hp','W02',{pedigree:k});
function member(k){
 const end=side(k);
 return '<h1>'+k+' · 单位生命</h1><p>谱'+(end==='L'?'左':'右')+' · pedigree-'+end+' · UnitType/'+k+'@1</p>'+
 note(hp[k]+' hp','独立教学字段 · 步长 1 hp · 生命周期与补丁生效需另核。')+
 proof('生命','pedigree-book-'+end+'@1 · /hp/'+k, k+' · '+hp[k]+' hp · 与组关系分开取证。')+
 (k==='cd'?(sources.coverage&&sources.sea?section('分别核前身',visit('c')+visit('d')):note('合并关系待核','仅能重查独立生命值。')):'')+
 btn('返回上一条','back');
}
function lineage(){
 const mode=s.line||'full',g=s.focusB?1:+(s.grp||0);
 if(!svPersonal())return note('当前内容不可用','请重新选择已获准的材料。');
 if(mode==='deny')return note('当前内容不可用',btn('以新许可重开独立目录','wReopen'));
 const head='<p>独立单位目录 · 谱左与谱右各首修订。生命为各册独立教学值。</p>'+
 sel('line','证据条件',[['full','双侧完整'],['noa','撤 A 配对'],['gap','目录覆盖不足'],['deny','模拟目录失权']],mode,true);
 if(mode==='gap')return head+note('覆盖待核','不能从缺件推断删除。请补两侧清单。');
 const rel=proof('组关系','pedigree-book-L/R@1 · /released · /groups/'+'ABC'[g],['全域延续 · 原名同为甲','b 陆、海分别到 b1、b2','cd 陆、海前身分别为 c、d'][g]);
 const a=note('a 40 hp → a2 42 hp',mode==='noa'?'未配对，停止求差。':'A · 延续，右侧增加 '+(hp.a2-hp.a)+' hp。')+
 pair(visit('a'),visit('a2'))+(mode==='noa'?'':rel);
 const b=note('B · 拆分','陆支 b1、海支 b2 均有对应依据。两支不合计，不作差。')+
 pair('<button type="button" id="w-split" data-a="wSplit">b · 50 hp，选择分支</button>',s.branch?visit(s.branch):'请从左侧选支查看生命。')+rel;
 const c=choice('omitMerge','撤海支移交依据',s.omitMerge,true)+(s.omitMerge?
 note('合并关系待核','缺海支移交依据，不给完整关系。独立获准的对象值可分别核。')+visit('c')+visit('d'):
 note('C · 合并','陆支 c、海支 d 合为 cd。前身分开查，不能证明补丁何时生效。')+visit('cd')+rel);
 return head+choice('focusB','按右侧 b2 取整组',s.focusB,true)+
 '<div id="w-group" class="stack">'+[a,b,c][g]+'</div>'+
 (s.focusB?'第 1 / 1 页':'<div class="bar">'+(g?btn('上一组','wGroup',{id:g-1}):'')+'第 '+(g+1)+' / 3 页'+(g<2?btn('下一组','wGroup',{id:g+1}):'')+'</div>');
}
function names(){
 const u=material.units.stats;
 return '<p>G1 与 G2 标准 · 早期 · 无升级。对应成立才求差。</p>'+choice('noRename','撤更名原文',s.noRename,true)+
 pair('G1 · '+u.u1.name+' u1 · '+u.u1.hp+' hp','G2 · '+u.u2.name+' u2 · '+u.u2.hp+' hp')+
 note(s.noRename?'未配对，生命差待核':'斥候更名为先遣 · 增加 '+(u.u2.hp-u.u1.hp)+' hp','另有覆盖证的新卫 new 为新增，旧卫 old 退出。')+
 proof('目录','G1 / G2 · /units/released、stats、auditedNoPeer'+(s.noRename?'':'、titleProof、edges'),'同口径，原册与独立拆并教材分开。');
}
function endpoints(){
 const source=k=>proof(k==='G1'?'左端':'右端',k+' · layout'+k[1]+' · /layouts/'+k+'/outer_u',(k==='G1'?84:100)+' 距离单位，四骑同速每秒 2 单位，通畅无准备。');
 return (s.fromSentence?note('核验原句 F404.2','只读原估时的原句仍保留原出处。'): '')+
 choice('unpaired','移除外路对应依据',s.unpaired,true)+
 pair('G1 · 左侧 · pub1@1'+note('84 距离单位 · 42 秒',source('G1')),'G2 · 右侧 · pub2@1'+note('100 距离单位 · 50 秒',source('G2')))+
 (s.unpaired?note('未配对','不求差，不做换距假设。'):note('右侧增加 16 距离单位 · 多用 8 秒','同速且通畅。依赖旧距离的时限判断需复核，原局仍用 G1。'))+
 '<div class="bar">'+jump('查 G1 路线','W02',{build:'G1'})+jump('查 G2 路线','W02',{build:'G2'})+
 (svPersonal()?jump('核 G1 单弹旧显示','W03',{build:'G1',topic:'attack',target:'building',hit:'5000',compareOld:true}):'')+'</div>';
}
// 生效练习独立于 G1/G2 两条定义及拆分教材，按 UTC 整秒。
const periods=[{version:'甲',mark:'教学|同域|甲|1|standard',hash:'5dfe6795834d1702a9dda511a38fc32548dcd2615a48b67531866e33421eb775',start:36000,end:37800,span:'[10:00, 10:30)'},{version:'乙',mark:'教学|同域|乙|1|standard',hash:'e7b0d8c44bfcd44493a66bf0bfd306b3d55f790efc2b6bbedc3498286e02c1cb',start:37800,end:39600,span:'[10:30, 11:00)'}];
function effective(){
 const scope=s.stampChoice||'37800',window=periods.find(p=>+scope>=p.start&&+scope<p.end);
 const lost=window?.version==='乙'&&s.omitPatch;
 const ctx='2026-12-29 UTC · 独立教学公告 · 同域标准模式 · 规则包首修订';
 return note('端点可查，中间补丁未证','仅知 G1 与 G2 定义。不能把这次变化归给中间某个补丁，公告日期不能替代启用时刻。')+
 section('独立练习 · 生效到哪一秒','<p>'+ctx+'。按启用回执，起点计入，终点不计。与单位谱系、旧局版本分开核验。</p>'+
 sel('stampChoice','读取时刻',[['37799','10:29:59'],['37800','10:30:00'],['39599','10:59:59'],['39600','11:00:00']],scope,true)+
 choice('omitPatch','移除乙版补丁生效证',s.omitPatch,true)+
 '<div id="w-release">'+(lost?note('当前时刻缺补丁生效证','停止该范围投放，不退回甲。补证后重查。'):
 window?note('适用'+window.version+'版',window.span+' UTC'):'<p>已超出演练覆盖时段，不能指定版本。</p>')+'</div>'+
 pair(...periods.map((p,i)=>i&&s.omitPatch?'乙 · 缺证':proof(p.version+'版生效',ctx+' · 生效表第 '+(i+1)+' 行',p.version+' · '+p.span+' UTC · 本版启用回执 '+(i+1)+' · 适用范围仅限本练习。合成构建标识 '+p.mark+'，指纹 SHA-256 '+p.hash))));
}
function changes(){
 const k=s.pane||'route';
 return '<h1>构建变化</h1>'+seg('pane',[['route','外路条件'],['names','更名与增删'],['family','单位谱系'],['effective','补丁生效范围']],k)+
 ({route:endpoints,names,family:lineage,effective})[k]();
}
const currentTopic=()=>!post()?'route':s.topic||'tech';
const topicNames={tech:'文明与科技',attack:'单位与建筑',route:'路线与交接'};
function doneEdits(topic=currentTopic()){
 const edits={...s.wEdits};
 delete edits[topic];
 return {wEdits:edits};
}
function resetQuestion(){
 const topic=currentTopic();
 const current=topic==='tech'?{trial:{...init}}:
  topic==='attack'?{attack:{...atkInit}}:{route:{...baseRoute},build:'G1',wRouteChanged:false};
 patch({...doneEdits(),...current},topicNames[topic]+'已重置，其他题保留原条件');
}
function compare(){
 const topic=currentTopic();
 return '<h1>规则比较</h1>'+(post()?seg('topic',Object.entries(topicNames),topic):'')+
 (post()&&!s.project?'<span class="muted">各题分别保留输入。重置只恢复当前题的右列。</span>':'')+
 ({tech,attack,route})[topic]();
}
function range(){
 if(pedigreePage(s)&&!permit())return '当前内容不可用';
 if(s.page==='W04')return s.pane==='family'?'独立谱系':s.pane==='effective'?'独立生效演练':'G1 与 G2';
 if(s.pedigree)return '谱'+(side(s.pedigree)==='L'?'左':'右');
 if(s.page==='W03')return s.topic==='route'&&(s.route?.routebuild||s.build)==='G2'?'左 G1 · 右 G2':'G1';
 return s.unset?'构建待选':s.build;
}
function view(){
 const i=pages.indexOf(s.page),normal=post(),locked=pedigreePage(s)&&!permit();
 if(locked)return '<div class="w-article"><h1>当前内容不可用</h1>'+
 (svPersonal()?btn(sources.directory?'重新选择独立目录':'以新许可重开独立目录','wReopen'):'')+
 jump('返回资料索引','W01',{build:'G1'})+'</div>';
 const navButtons=nav.map((n,j)=>j===i?'<button type="button" aria-current="page" data-a="wTop">'+n+'</button>':jump(n,pages[j],j===2?{build:'G1'}:{})).join('');
 const links=normal?'<div class="subnav">'+navButtons+'</div>':'';
 const econ=i===2||i===3?jump(i===2?'另查转兵排程':'另比转兵规则',s.page,{econ:'EC',ecGame:'EC-01',origin:null}):'';
 const directory=normal?'<aside class="w-index"><details id="w-mobile" '+(innerWidth>=1200?'open':'')+'><summary>专题目录</summary><div>'+jump('渡口与整队','W02',{build:'G1'})+
 jump('海岸地图 · G1','W02',{entry:'coast1',build:'G1'})+jump('研究排程 · G1','W03',{build:'G1'})+
 jump('单次命中 · G1','W03',{build:'G1',topic:'attack'})+jump('谱系与变更','W04',{pane:'family'})+'</div></details></aside>':'';
 const article=[index,detail,compare,changes][i]();
 return links+'<div class="w-layout '+(normal?'':'w-frozen')+'">'+directory+'<article class="w-article">'+article+(normal?econ:'')+'</article>'+
 '<aside class="w-aside"><h3>'+icon('source')+' 资料范围</h3><b>'+range()+' · 合成教学</b>'+
 '<p>'+['查规范名、原码或已核别名。同名对象按类型分列。','定义、条件值和实战分别取证。来源最近核验时点与真实争议库尚未接入。','试算只对所列前提成立。右列改动须先应用，原局保留原值。','先查两端，再核对应。比较不更改历史适用范围。'][i]+'</p>'+
 (normal&&i===0?jump('比较文明与科技 · G1','W03',{build:'G1'}):'')+'</aside></div>';
}
function act(a,d,el){
 const f=el.tagName==='FORM'?new FormData(el):null;
 switch(a){
 case 'wTop':document.querySelector('.w-article h1')?.scrollIntoView({block:'center'});break;
 case 'wFind':patch({build:f.get('ver')||s.build,unset:!f.get('ver'),q:f.get('q'),kind:f.get('kind'),noAlias:f.has('noAlias'),wp:0},'已应用检索条件');break;
 case 'wClear':patch({q:'',kind:'',noAlias:false,wp:0});break;
 case 'wScout':case 'wOuter':patch({build:a==='wScout'?'G2':'G1',unset:false,q:a==='wScout'?'斥候':'外圈',kind:'',noAlias:false,wp:0});break;
 case 'wPage':patch({wp:+d.id},'已切换到第 '+(+d.id+1)+' 页','w-computed');break;
 case 'wOpen':go('W02',{entry:d.id,type:d.kind,build:s.build,q:s.q||'',kind:s.kind||'',noAlias:!!s.noAlias});break;
 case 'wSet':{const v=d.value??(el.type==='checkbox'?el.checked:el.value);
 if(d.key==='topic'){
  if(!post()||!Object.hasOwn(topicNames,v))return;
  patch({topic:v,build:v==='route'?(s.route?.routebuild||'G1'):'G1'},
   topicNames[v]+(s.wEdits?.[v]?'，输入尚未应用':'，已按当前依据重读'));
  break;
 }
 changeReading(d.key,v);
 patch({[d.key]:v,...(d.key==='pane'&&v==='family'?{wPermit:sources.permit}:{}),...(d.key==='line'?{branch:null,grp:0,focusB:false}:{}),...(d.key==='focusB'?{branch:null}:{})},'已更新条件');break}
 case 'wCancel':patch(s.page==='W03'?doneEdits():{},'已恢复上次应用的条件');break;
 case 'wReset':resetQuestion();break;
 case 'wTrial':{
  const t={civ:f.get('civ'),slot:f.get('slot'),done:f.has('done'),food:+f.get('food'),gold:+f.get('gold'),deadline:+f.get('deadline'),free:+f.get('free')};
  patch({...doneEdits('tech'),trial:t},'右列已应用');
  say('右列，'+$id('w-computed').querySelector('strong').textContent);break
 }
 case 'wAttack':patch({...doneEdits('attack'),attack:{target:f.get('target'),hit:f.get('hit'),extra:f.get('extra')||'6',noTime:f.has('noTime'),unordered:f.has('unordered')}},'已重算右侧单弹');break;
 case 'wRoute':{
  const v=f.get('routebuild'),road=f.get('road');
  if(v==='G2'&&road==='outer'&&$id('w-unpairedRoute')&&!$id('w-unpairedRoute').disabled)
   changeSource('pair','pairEpoch',!f.has('unpairedRoute'));
  const x={routebuild:v,road,pass:f.get('pass'),start:+(f.get('start')||1512000),
   unpaired:!sources.pair,pairEpoch:sources.pairEpoch,borrow:v==='G2'&&road==='outer'&&f.has('borrow')&&sources.pair,
   open:f.has('open'),rec:f.get('rec')||'now',release:f.get('release')||'now',prep:+(f.get('prep')||0),order:f.get('order')||'known'};
  patch({...doneEdits('route'),route:x,build:v,wRouteChanged:false},'已应用右侧路线');break
 }
 case 'wErratum':if(svPersonal())erratum();break;
 case 'wPreview':if(svPersonal())preview(f);break;
 case 'wCurrent':patch({currentHit:true},'已按当前修订重新核对');break;
 case 'wGroup':patch({grp:+d.id,branch:null},'已切换到第 '+(+d.id+1)+' 组',d.id==='1'?'w-split':'w-group');break;
 case 'wReopen':
  if(!svPersonal())return;
  changeSource('directory','permit',true);
  if(s.page==='W02')go('W04',{pane:'family',build:'G1'});
  else patch({wPermit:sources.permit,pane:'family',grp:0,focusB:false,branch:null},'已按新许可重查独立目录');
  break;
 case 'wSplit':show('b · 50 hp，选择一支','<p>本题陆、海两条分支分别读取，不合计。</p><div class="bar">'+btn('陆支 b1','wBranch',{id:'b1'})+btn('海支 b2','wBranch',{id:'b2'})+btn('取消选支','close')+'</div>');break;
 case 'wBranch':patch({branch:d.id},'已选 '+d.id,'w-split');break;
 case 'wProof':show(d.title,'<div class="stack"><p>合成教学 · '+esc(d.where)+'</p><strong>'+esc(d.detail)+'</strong><p>仅限所列条件。未接正式核验与争议库。</p>'+btn('回原字段','close')+'</div>');break;
 }
}
reg('W',{view,context:()=>nav[pages.indexOf(s.page)]+' · '+range(),act,mount(){
 const dir=$id('w-mobile');
 if(dir)dir.addEventListener('keydown',ev=>{
  if(ev.key==='Escape'&&dir.open){ev.preventDefault();dir.open=false;dir.querySelector('summary').focus()}
 });
 const form=document.querySelector('.w-article form');
 if(!form)return;
 function adapt(){
  if($id('w-extra'))$id('w-extra').disabled=$id('w-target').value!=='building';
  if($id('w-free'))$id('w-free').disabled=$id('w-slot').value==='1';
  if($id('w-borrow')){
   const disabled=$id('w-routebuild').value!=='G2'||$id('w-road').value!=='outer';
   if(disabled)$id('w-unpairedRoute').checked=!sources.pair;
   $id('w-unpairedRoute').disabled=disabled;
   const off=disabled||$id('w-unpairedRoute').checked;
   if(off)$id('w-borrow').checked=false;
   $id('w-borrow').disabled=off;
  }
 }
 const topic=s.page==='W03'?currentTopic():null;
 const controls=[...form.elements].filter(el=>el.name&&el.matches('select,input'));
 function pause(){
  $id('w-computed').hidden=true;$id('w-draft').hidden=false;
  if($id('w-route-links'))$id('w-route-links').hidden=true;
 }
 const saved=topic&&s.wEdits?.[topic];
 if(saved){
  for(const el of controls){
   if(!Object.hasOwn(saved.fields,el.name))continue;
   const value=saved.fields[el.name];
   if(el.type==='checkbox')el.checked=value;
   else el.value=value;
  }
  pause();
 }
 adapt();
 const draft=()=>{
  adapt();
  if(topic){
   const fields=Object.fromEntries(controls.map(el=>[el.name,el.type==='checkbox'?el.checked:el.value]));
   (s.wEdits??={})[topic]={fields,...(topic==='route'?{pairEpoch:sources.pairEpoch}:{})};
  }
  pause();
 };
 form.addEventListener('input',draft);form.addEventListener('change',draft);
}});
})();



