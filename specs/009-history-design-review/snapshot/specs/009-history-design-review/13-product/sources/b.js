/* 帝国学院 · 009 · 13C1 */
(()=>{
 const navItems=[['个人预案','B01',''],['系列备战','B01','series'],['渡口推演','B02',''],['多线预算','B02','solo'],['团队接力','B03',''],['局间与赛后','B04','series']];
 const current=()=>s.page==='B01'?(s.mode==='series'?1:0):s.page==='B02'?(s.mode==='solo'?3:2):s.page==='B03'?4:5;
 const nav=()=>s.pov==='post'&&!mem.b.post?`<nav class="subnav" aria-label="战情室">${navItems.map(([title,page,mode],i)=>i===current()?`<span aria-current="page">${title}</span>`:jump(title,page,{mode,origin:null,build:'G1'})).join('')}</nav>`:'<div class="b-gap"></div>';
 const bar=(...x)=>'<div class="bar">'+x.join('')+'</div>';
 const panel=(name,html)=>`<section class="b-paper stack"><h2>${name}</h2>${html}</section>`;
 const grid=(a,b)=>`<div class="b-grid"><div class="stack">${a}</div><aside class="stack">${b}</aside></div>`;
 const lines=rows=>`<dl class="b-lines">${rows.map(([k,v])=>`<div><dt>${k}</dt><dd>${v}</dd></div>`).join('')}</dl>`;
 const ribbon=(tag,title,summary,action='',accent=true)=>`<section class="b-ribbon dark split"><div><div class="eyebrow">${tag}</div><h1 class="${accent?'accent':'warn'}">${title}</h1><div>${summary}</div></div>${action}</section>`;
 const path=steps=>`<ol class="b-path">${steps.map(([title,summary],i)=>`<li><span class="num">0${i+1}</span><div><h3>${title}</h3><div>${summary}</div></div></li>`).join('')}</ol>`;
 function choices(label,key,items,value){
  return `<div class="b-pick"><span>${label}</span><div class="bar" role="group" aria-label="${label}" data-roving>${Object.entries(items).map(([id,title])=>`<button type="button" data-a="bSet" data-key="${key}" data-id="${id}" aria-pressed="${id===String(value)}">${title}</button>`).join('')}</div></div>`
 }
 const select=(label,key,items,value)=>`<label class="b-sel"><span>${label}</span><select id="b-${key}" data-a="bSet" data-key="${key}">${Object.entries(items).map(([id,title])=>`<option value="${id}" ${id===String(value)?'selected':''}>${title}</option>`).join('')}</select></label>`;
 const compare=(title,head,rows)=>`<table class="b-matrix"><caption>${title}</caption><thead><tr><th scope="col">指标</th><th scope="col">${icon('lock',15)} 基线 · 只读</th><th scope="col">${head}</th></tr></thead><tbody>${rows.map(([k,a,b])=>`<tr ${a!==b?'class="b-change"':''}><th scope="row">${k}</th><td>${a}</td><td>${b}</td></tr>`).join('')}</tbody></table>`;
 const sign=ms=>(ms>0?'+':ms<0?'−':'')+Math.abs(ms)/1000+' 秒';
 const squads={阿拉伯:'不列颠、法兰克、玛雅',竞技场:'埃塞俄比亚、条顿、葡萄牙',四湖:'意大利、立陶宛、日本'};
 // 线条表示预案次序，不代表对手位置、比例尺或移动轨迹。
 function schematic(dual,advance){
  let dots='';
  for(let x=1;x<19;x++)for(let y=1;y<8;y++)dots+=`<circle cx="${x*22}" cy="${y*22}" r="1.1"/>`;
  const names=dual?['甲 · 左路','乙 · 机动','丙 · 右路']:['备用木点','本家','前侧核查'];
  return `<svg aria-hidden="true" data-graphic class="b-map" viewBox="0 0 440 176"><g fill="#486276">${dots}</g>
  <g transform="rotate(-14 240 60)" fill="none" stroke="#2d4b58" stroke-width="1.6">${[0,1,2,3,4].map(i=>`<ellipse cx="207" cy="123" rx="${76+i*15}" ry="${35+i*11}"/>`).join('')}</g>
  <path d="M78 65L212 105 354 44" fill="none" stroke="#b1c0c9" stroke-width="2" stroke-dasharray="5 6"/>
  <g fill="none" stroke="#66e5c2" stroke-width="3" stroke-linejoin="round">
  ${advance===1?'<path d="M212 105 94 70l12 -4m-12 4 8 10"/>':advance===2?'<path d="M212 105 336 52l-12 -3m12 3 -6 11"/>':'<circle cx="212" cy="105" r="29" stroke-dasharray="5 4"/>'}</g>
  ${[[78,65],[212,105],[354,44]].map(([x,y],i)=>`<g transform="translate(${x} ${y})"><circle r="15" fill="#101d2c" stroke="${i===1?'#66e5c2':'#acc0d0'}" stroke-width="2"/><path fill="${i===1?'#66e5c2':'#acc0d0'}" d="M0 -8L8 0 0 8 -8 0Z"/><text text-anchor="middle" font-size="18" y="43" fill="#f0f5f8" stroke="#101d2c" stroke-width="5" paint-order="stroke">${names[i]}</text></g>`).join('')}</svg>`
 }
 function cover(tag,title,note,dual,dir){
  return `<div class="b-cover dark"><div><div class="eyebrow">${tag}</div><h1>${title}</h1><p>${note}</p></div>${schematic(dual,dir)}</div>`
 }
/*@include series.inc*/

 const tick=n=>clock(Math.floor(n/1000))+(n%1000?'.'+String(n%1000).padStart(3,'0'):'');
 const t0=1512000,t1=1540000,deadline=1560000;
 const initial={start:1518000,bRec:'now',bFree:'now',bOrder:'known',bPrep:'0',bGuard:'off',build:'G1',bCompare:'no',pairEpoch:null,bOpen:'no',bZoom:'all',bProof:'route',bScout:'4',bMoney:'ok',bExit:'yes',bResponse:'change',bNear:'full',bAlert:'yes',bError:null};
 const preset={...initial,start:1522000,bZoom:'west',bOpen:'yes'};
 const selected=()=>Object.fromEntries(Object.entries(s.bPreset==='fixed'?preset:initial).map(([key,value])=>[key,s[key]??value]));
 // 切页、切支及回看历史都只读取当前有效的跨版对应。
 const pairing=()=>Trials.pairOk?.()===true&&Number.isSafeInteger(Trials.pairEpoch?.());
 const allowedPair=x=>x.build!=='G2'||(x.bCompare==='yes'&&pairing()&&x.pairEpoch===Trials.pairEpoch());
 const known=()=>s.pov==='post'||(s.pov==='u'&&s.limit!=null&&s.limit>=1512);
 const asTime=n=>n==null?'待核':tick(n);
 const quantity=n=>Math.abs(n)%1000?Math.abs(n)+' 毫秒':Math.abs(n)/1000+' 秒';
 const slack=n=>n==null?'待核':n===0?'压线（0 秒）':(n>0?'余 ':'超 ')+quantity(n);
 const precursor={now:t0,edge:1518000,edge1:1518001,late:1522000,beyond:1541000,missing:null};
 function estimate(x){
  const received=precursor[x.bRec],free=precursor[x.bFree];
  const distance=x.build==='G1'?84:100,travel=Math.ceil(distance*1000/2),duration=travel+Number(x.bPrep);
  const latest=deadline-duration;
  const missing=[received==null?'送达':null,free==null?'四骑释放':null,x.bOrder==='unknown'?'同刻先后':null].filter(Boolean);
  // 缺一项会丢失精确起点，但不能抹去路线与其余前提给出的下界。
  const lower=Math.max(1488000,t0,received??0,free??0);
  const minimumLate=lower-latest;
  const ready=missing.length?null:lower;
  const boundText='首次可动不早于 '+tick(lower)+(minimumLate>0?'，外路至少迟 '+quantity(minimumLate):'，外路能否按期待核');
  const gap=missing.join('、');
  const first=ready==null?null:latest-ready;
  const error=x.bError!=null,early=ready!=null&&x.start<ready;
  const valid=!error&&!early&&ready!=null;
  const margin=valid?latest-x.start:null;
  const arrival=valid&&(margin>=0||x.bOpen==='yes')?x.start+duration:null;
  const title=error?'拟启时刻有误':ready==null?(minimumLate>0?'外路必迟':'首次可动待核'):early?'早于可动 '+quantity(ready-x.start):
    margin===0?'压线到达':'拟启'+slack(margin);
  const result=error?'请输入 25:12 至 25:40，最多三位毫秒。':ready==null?'缺'+gap+'依据。'+boundText+'。':
   early?(ready>t1?'可动在尺外，没有可选点。':'旧拟启保留，不能采用。请重选时刻。'):
   arrival==null?'期限后路况未知，不能估计到达。':(margin<0?'假设续通，条件到达 ':'预计到达 ')+tick(arrival)+'（'+arrival+' 毫秒）';
  return {received,free,distance,travel,duration,latest,ready,lower,minimumLate,boundText,gap,first,error,early,valid,margin,arrival,title,result};
 }
 function saves(){
  if(!svPersonal())return '';
  const saved=mem.b.saved,stale=saved&&!allowedPair(saved);
  const q=(s.bTerm||'').trim().toLowerCase(),fixed='FG-01 · 预置版 1 · 单挑 G1 · 25:22 · 西坡 2 倍';
  const match=name=>name.toLowerCase().includes(q);
  const my=saved&&!stale&&match('FG-01 · 本窗口 · 草案 '+mem.b.version+' · '+saved.build+' · '+tick(saved.start)+' · '+(saved.bZoom==='west'?'西坡 2 倍':'全图'));
  const search=`<form data-a="bSearch" class="b-search"><label for="b-term">查找存档</label><div class="bar"><input id="b-term" type="search" maxlength="40" value="${esc(s.bTerm||'')}" placeholder="构建、时刻或版本"><button type="submit">查找</button>${q?btn('清空','bClear',{},'quiet'):''}</div></form>`;
  if(!match(fixed)&&!my&&!stale)return panel('已存推演',search+'<div>没有命中，请清空或修改条件。</div>');
  return panel('已存推演',search+(match(fixed)?`<div class="b-save"><b>FG-01 · 预置版 1</b><div class="muted">单挑 G1 · 25:22 · 西坡 2 倍</div>${bar(btn('重开预置现场','bLoad',{id:'fixed'}),btn('试开异版镜头','bLoad',{id:'lens'},'quiet'),btn('核对异版','bLoad',{id:'old'},'quiet'))}</div>`:'')+
  (stale?'<div class="b-save">旧草案的外路对应已变，不能沿用。请从独立规则另立新支。'+btn('删除草案','bDelete',{},'quiet')+'</div>':my?`<div class="b-save"><b>本窗口 · 草案 ${mem.b.version}</b><div>${saved.build} · ${tick(saved.start)} · ${saved.bZoom==='west'?'西坡 2 倍':'全图'}</div>${bar(btn('重开我的草案','bLoad',{id:'saved'}),btn('删除草案','bDelete',{},'quiet'))}</div>`:saved?'':'<div>当前窗口还没有另存草案。</div>')+
  '<small class="muted">预置版可在刷新后重开。我的草案仅保留到刷新、重置或撤权前。</small>');
 }
 // 研究返回由 studyJourney 维护，按钮、估时与分支存档不携带研究批。
 function camera(x){
  const west=x.bZoom==='west',route=x.bProof==='route';
  return panel('G1 · 原局依据',(s.bMismatch?'<p class="warn">镜头版本不合，已单独复位为全图。试算条件保留。</p>':'')+(mem.m.mapLost?'<p>连通资料已撤，原局改用文字。镜头待恢复。</p>':`<div class="b-camera" data-graphic>${ferryArt({static:true,pov:'u',at:1512,route:west?'W':'S',zoom:west?2:1})}</div>`+
  choices('示意镜头','bZoom',{all:'全图',west:'西坡 2 倍'},x.bZoom))+
  choices('查看字段','bProof',{route:'外路耗时',signal:'获知与释放'},x.bProof)+
  `<div id="b-source">${route?'E06.b · 南外路 84 示意单位 ÷ 每秒 2 单位＝42 秒。四骑同速，无额外准备，通畅仅保至 26:00。':'E06.a · 24:48 定下东门内侧交接目标。E06.d · 25:12 送达 A 席。E06.c · 西坡 a9～a12 四骑于 25:12 全部释放。'}<br><small class="muted">FG-01 · A 席 · 25:12 冻结 · 原证只查 G1</small></div>`+
  bar(jump('核路线规则','W02',{build:'G1',origin:s.origin}),jump('查时限判断','K02',{build:'G1',origin:s.origin})));
 }
 function scout(x,q){
  const {first,latest,ready}=q;
  const cost=x.bScout==='unknown'?null:Number(x.bScout)*1000;
  const left=cost==null||first==null?null:first-cost;
  const bad=[],gap=[];
  if(first==null){
   gap.push('首次可动待核，缺'+q.gap+'依据');
   if(q.minimumLate>0)bad.push('外路至少迟 '+quantity(q.minimumLate));
   else if(cost!=null&&q.lower+cost>latest)bad.push('即使按最早界出发，查到上界也不能保外路');
  }
  else if(first<0)bad.push('初始已迟 '+quantity(first));
  if(cost==null)gap.push('耗时上界待核');
  else if(left!=null&&left<0)bad.push('按上界查完不能保外路');
  if(x.bGuard==='on')bad.push('西坡禁离，无替班');
  if(x.bGuard==='unknown')gap.push('留守要求已定，替补待核');
  if(x.bMoney==='over')bad.push('超预算 1 单位');
  if(x.bExit==='no')bad.push('无退路');
  if(x.bExit==='unknown')gap.push('退路待核');
  if(x.bResponse==='unknown')gap.push('无报动作待核');
  if(x.bNear==='now'&&x.bResponse!=='same')gap.push('当前能走，近路全程待核');
  const same=x.bResponse==='same';
  const result=bad.length?'排除这次查法':same?'两种回报都走外路，不加查':gap.length?'暂不能保证':'可列为候选';
  return panel('要不要先补侦？',`<p>从首次可动另算，预留外路兜底。侦察和送达按串行上界计，均值不能保时。</p>
   <div class="b-fields">${select('补侦和送达上界','bScout',{4:'4 秒',6:'6 秒',7:'7 秒',unknown:'未知'},x.bScout)}
   ${select('查后预算余额','bMoney',{ok:'0 单位',over:'−1 单位'},x.bMoney)}
   ${select('退路','bExit',{yes:'已核可退',no:'不可退',unknown:'未知'},x.bExit)}
   ${select('好消息能证到哪一步','bNear',{full:'全程通畅',now:'仅当前通行'},x.bNear)}
   ${select('好消息 / 无有效报告','bResponse',{change:'近路 / 外路',same:'外路 / 外路',unknown:'近路 / 未知'},x.bResponse)}</div>
   <div id="b-scout" class="b-result ${bad.length||gap.length?'warn':''}"><strong>${result}</strong>查后外路余量 ${slack(left)}${left==null?'':' · 最晚查毕 '+tick(ready+cost)}<div>${bad.concat(gap).join(' · ')}</div>
   ${same&&bad.length?'两种回报也不改变行动。':''}</div>
   <p>${q.minimumLate>0?'已错过外路最迟启动点。':first==null?'先核可动时刻。':'最晚 '+tick(latest)+' 停查并启动。'} 近路 36 ÷ 2＝18 秒，须证全程可走。无报、迟报或可识别的误报按预案兜底。不能识别误报须另核错走代价。</p>
   <small>同看立即走及低投入方案。本题另设本人负荷可承受，仍须核留守、替补和其他任务，不能直接承诺。</small>`);
 }
 function timeline(start,ready,latest,post,invalid){
  const pos=n=>100*(n-1500000)/40000;
  const mark=(n,name,cls)=>`<i class="${cls}" style="left:${pos(n)}%"></i><span class="b-tick" style="left:clamp(3.4em,${pos(n)}%,100% - 3.4em)">${name}</span>`;
  return `<div class="b-chart" aria-hidden="true" data-graphic><div class="b-stripe">${[1500000,1520000,1530000,1540000].map(n=>`<span>${tick(n)}</span>`).join('')}</div>
  <div class="b-axis">${ready!=null&&ready<=latest?`<u style="left:${pos(ready)}%;width:${pos(latest)-pos(ready)}%"></u>`:''}${mark(latest,'最晚 '+tick(latest),'b-edge')}</div>
  <div class="b-axis">${ready==null?'<span>可动待核</span>':ready<=t1?mark(ready,'可动 '+tick(ready),'b-start'):'<span>可动在尺外</span>'}</div>
  ${invalid?'':`<div class="b-axis">${mark(start,'拟启 '+tick(start),'b-proposed')}</div>`}
  ${post?`<div class="b-axis">${mark(1540000,'实启 25:40','b-observed')}</div>`:''}</div>`
 }
 function buildPicker(x){
  return choices('试算距离','build',{G1:'G1 · 84',G2:'G2 · 100'},x.build);
 }
 function clocks(x,q){
  return `<div class="b-clocks">
   <form data-a="bExact" class="bar" novalidate><label for="b-time">拟启</label><input class="num" id="b-time" data-live="bTyping" value="${esc(s.bPreview!=null?s.bPreview:q.error?x.bError:tick(x.start))}" maxlength="16" autocomplete="off" placeholder="25:18.001" aria-describedby="b-hint" aria-invalid="${q.error||q.early}"><button class="primary" type="submit">应用</button></form>
   <div id="b-hint" class="${q.error||q.early?'warn':'muted'}">${q.error||q.early?q.title+'。'+q.result:'练习范围 25:12 至 25:40。输入或拖动后点应用，精确到毫秒。'}</div>
   <div class="bar" role="group" aria-label="常用拟启时刻"><span class="muted">常用时刻</span>${[1512,1518,1522,1540].map(n=>btn(clock(n),'bTick',{id:n*1000})).join('')}</div>
   <input id="b-range" aria-label="拟启整秒预览" aria-valuetext="${clock(Math.round(x.start/1000))}" data-live="bPreview" data-a="bPreview" type="range" min="1512" max="1540" value="${Math.round(x.start/1000)}">
   <div class="bar" role="group" aria-label="调整已选时间">${btn('前移 1 秒','bStep',{id:-1000})}${btn('前移 1 毫秒','bStep',{id:-1})}${btn('后移 1 毫秒','bStep',{id:1})}${btn('后移 1 秒','bStep',{id:1000})}</div>
   <span id="b-preview">${q.error?'输入有误':(s.bPreview!=null?'未应用 · 仍按 ':'当前拟启 ')+tick(x.start)}</span>
   ${q.early&&q.ready<=t1?btn('移至首次可动','bTick',{id:q.ready},'primary'):''}
   </div>`+
   choices('外路通行','bOpen',{no:'只保证至 26:00',yes:'假设期限后仍畅通'},x.bOpen)+
   `<div class="b-fields">${select('收报送达','bRec',{now:'25:12 · 原记录',edge:'25:18 · 假设',edge1:'25:18.001 · 假设',late:'25:22 · 假设',missing:'缺送达'},x.bRec)}
   ${select('四骑释放','bFree',{now:'25:12 · 原记录',late:'25:22 · 假设',beyond:'25:41 · 尺外',missing:'缺释放'},x.bFree)}
   ${select('同刻先后','bOrder',{known:'条件先于判断',unknown:'先后未知'},x.bOrder)}
   ${select('额外准备','bPrep',{0:'无需另加',6000:'6 秒',6001:'6.001 秒'},x.bPrep)}</div>`;
 }
 function decision(x,q){
  const {received,free,ready,latest,first,margin,distance,travel,duration,title,result}=q;
  const newQuestion=x.bRec!=='now'||x.bFree!=='now'||x.bOrder!=='known';
  return `<div id="b-result" class="b-result ${!q.valid||margin<0?'warn':''}"><strong>${title}</strong>${result}
   <div>最早可动 ${asTime(ready)} · 最迟启动 ${tick(latest)} · 初始余量 ${first==null?'待核':sign(first)}</div>
   ${ready==null?`<div id="b-bound">已知下界 · ${tick(q.lower)} ＋ ${duration} 毫秒${q.minimumLate>0?' ＞ ':q.minimumLate===0?' ＝ ':' ＜ '}26:00。${q.error?q.boundText+'。':''} 缺${q.gap}，精确余量待核。</div>`:''}</div>
   <div>${newQuestion?'另开条件题'+(ready==null?'，先补缺证':'，截至 '+tick(ready))+'。':'原题截至 25:12。'} 取目标、路线、送达和释放均已具备的最早时刻。</div>
   <div class="b-keys">${routeKey('S',distance+' ÷ 2＝'+travel/1000+' 秒')}${routeKey('F','全程通畅待核')}</div>
   <div>目标为四骑在东门内侧交接，26:00 含等。倒扣 ${duration/1000} 秒${x.bPrep!=='0'?'（行程加准备）':''}得最迟启动。初余按首次可动算，拟启另算。</div>`;
 }
 function elapsed(x,q){
  const post=s.pov==='post';
  const {received,free,ready,latest,first,arrival,error,valid,margin}=q;
  const trial=compare('按同一交接目标比较','假设 · '+x.build,[
   ['送达 / 释放','25:12 / 25:12',asTime(received)+' / '+asTime(free)],['外路耗时','42 秒',q.travel/1000+' 秒'],['额外准备','0 秒',Number(x.bPrep)/1000+' 秒'],
   ['首次可动',ready==null?'待核':'25:12',asTime(ready)],['最迟启动','25:18',tick(latest)],['初始余量',first==null?'待核':'+6 秒',first==null?'待核':sign(first)],
   ['启动',post?'实启 25:40':'未选',error?'未应用':'拟启 '+tick(x.start)],
   ['到达',post?'实到 26:22':'未选',arrival==null?'不估算':'条件到达 '+tick(arrival)],
   ['拟启余量','—',margin==null?'不判定':slack(margin)],
   ...(post?[['相对实启','0 秒',!valid?'不比较':sign(x.start-t1)],...(x.bAlert==='yes'?[['西坡少守','0 骑兵秒',valid?4*(t1-x.start)/1000+' 骑兵秒':'不比较']]:[])]:[])
  ]);
  return panel('哪里改变了？',timeline(x.start,ready,latest,post,error)+trial+
   (post?'<p id="b-place">原局四骑于 26:22 抵达东门内侧。渡口 F 是地图观察点，不能由选点、试算或首尾时刻推定途经地点。</p>':'')+
   (post?choices('警戒比较 · 另设四骑全程留守','bAlert',{yes:'按此假设比较',no:'只比出发时差'},x.bAlert)+
     (x.bAlert==='yes'?'<div>西坡少守量＝4 × 提前秒数。实际损失及接替另核。</div>':''):'')+
   choices('西坡约束','bGuard',{off:'未核留守代价',on:'禁离且无替班',unknown:'需留守，替补待核'},x.bGuard)+
   `<div>${x.bGuard==='on'?'西坡硬禁离，无替班，排除回援。':'须另核留守损失、硬性要求及替补。'} 时间可行也不能判定应当离岗。</div>`);
 }
 function diffSaved(x,q){
  const z=mem.b.saved;
  if(!allowedPair(z))return '旧版换距依据已失效，不比较分支。';
  const p=estimate(z),delta=x.start-z.start;
  if(z.build!==x.build)return '构建有别，仅作条件对照，不能合并。';
  if(!q.valid||!p.valid||['bRec','bFree','bOrder','bGuard','bPrep','bScout','bExit','bMoney','bNear','bResponse'].some(k=>z[k]!==x[k]))return '先核拟启与前置条件，暂不比较到达。';
  const timeDiff=x.bOpen===z.bOpen&&q.arrival!=null&&p.arrival!=null;
  const first=delta?'首差为拟启。草案 '+tick(z.start)+'，本支 '+tick(x.start)+'。':'当前与草案拟启均为 '+tick(x.start)+'。';
  const alert=x.bAlert==='yes'&&z.bAlert==='yes';
  return `<div id="b-diff">${first}${timeDiff?'条件到达 '+tick(p.arrival)+' 与 '+tick(q.arrival)+'，'+(delta?'本支'+(delta>0?'晚 ':'早 ')+quantity(delta):'无时差')+'。':'通行前提不同或未保全程，不列到达差。'}
   ${alert?'西坡少守 '+4*(t1-z.start)/1000+' 与 '+4*(t1-x.start)/1000+' 骑兵秒，'+(delta?'本支'+(delta>0?'少撤 ':'多撤 ')+Math.abs(4*delta)/1000+' 骑兵秒。':'无变化。'):''}</div>`;
 }
 function ferry(){
  if(s.race===true&&s.pov==='post')return Trials.dispatch?.()||'';
  const x=selected(),post=s.pov==='post',g2=x.build==='G2',q=estimate(x);
  const reset=btn('恢复原始条件','bReset');
  if(!known())return ribbon('FG-01　/　条件值','缺少本视角的送达依据','只查静态路线，不能推定个人机会。','',false)+panel('路线规则',`<p>G1 · 南外路 84 示意单位，同速每秒 2 单位、全程通畅才需 42 秒。</p>`+bar(jump('核路线规则','W02',{build:'G1'}),btn('回到观察者','observe')));
  if(g2&&!pairing())return ribbon('教学对照　/　仅查看规则','外路对应依据待补','旧换距分支已停。两版仍可各自查阅，补证后重新选择条件。',reset,false)+
    panel('独立路线',buildPicker(x)+'<p>G1 外路 84 单位，G2 外路 100 单位。暂不能互换。</p>'+
    bar(jump('单查 G2 路线','W02',{build:'G2'}),jump('核路线规则','W02',{build:'G1'})));
  if(g2&&!allowedPair(x))return ribbon('教学对照　/　仅查看规则','G2 外路长 100 单位','尚未带入原题条件，不能据此判定个人机会。',reset)+
   panel('要只换距离吗？',buildPicker(x)+
    `${x.bCompare==='yes'?'<p>外路对应已经更新，请重新确认。</p>':''}<div>收报 ${asTime(q.received)}，四骑释放 ${asTime(q.free)}，${x.bOrder==='known'?'条件先于判断':'同刻先后未知'}。沿用本题四骑同速每秒 2 单位、${q.ready==null?'首次可动待核':asTime(q.ready)+' 可动'}、26:00 含等和此前通畅。额外准备 ${x.bPrep/1000} 秒，${x.bOpen==='yes'?'另设期限后仍畅通':'期限后另核'}。仅作条件比较，不提供 G2 实局或反例。</div>`+
    btn('沿用前提，只换距离','bPair',{},'primary'));
  const pending=x.bError!=null||s.bPreview!=null;
  const confirmed=s.bConfirmed&&!pending&&JSON.stringify(x)===JSON.stringify(s.bConfirmed);
  const keep=q.valid&&!pending?(confirmed?btn('保存本窗口草案','bSave',{},'primary'):btn('确认采用拟启','bAccept',{},'primary')):'请先核齐前提并应用合法拟启。';
  const westEntry=s.bFromWest&&s.bPreset==='fixed'&&svTaskPersonal()?
    '<div id="b-west"><b>本人分支 west@3</b> · 教学示例 · 预置版 1<br>ferry@1 · n0@1 → n1@1 · 原拟启 25:22<br><small>当前改动只作试算，不改写原分支。</small></div>':'';
  const editor=panel('计划出发',westEntry+buildPicker(x)+
   (g2?'<p>另案只换距离，保留本题的四骑速度、可动条件和交接目标。无 G2 实局。</p>':'')+
   clocks(x,q)+decision(x,q)+
   bar(btn('还原条件','bRestore'),...(g2&&!pending?[jump('查 G2 条件','K02',{...x,build:'G2',bCompare:'no'},'b-check-pair')]:[]))+
   (!g2&&post?Trials.dispatch?.()||'':''));
  const branch=post&&svPersonal()?panel('假设分支',`<p>${confirmed?'本支拟启已确认。':'试算只作比较，采用后可另存。'} 不改原局、研究样本或比赛计划。</p><div id="b-keep">${keep}</div>${mem.b.saved?diffSaved(x,q):''}`)+saves():'';
  const other=post?panel('另开演练',bar(jump('另试转兵交付','B02',{econ:'EC',ecGame:'EC-01',build:'EC1',origin:null}),svPersonal()?jump('核对西线占用','B03',{mode:'team',origin:null}):'')+'<small>独立教学例，不带走本题的单挑选择。</small>'):'';
  const currentSlot=q.first==null?'首次可动待核':'首次可动时'+(q.first<0?'已迟 '+quantity(q.first):slack(q.first));
  return ribbon('FG-01　/　单挑 A 席　/　'+x.build+' 外路假设',q.title,currentSlot+'。'+q.result.replace(/（\d+ 毫秒）$/,''),reset,q.valid&&q.margin>=0)+
   grid(editor+elapsed(x,q)+scout(x,q),camera(x)+branch+other);
 }
 function gantt(a,b,over,lo,hi,names){
  const pct=t=>100*(t-lo)/(hi-lo);
  return `<div aria-hidden="true" data-graphic class="b-gantt">${[a,b].map((slot,i)=>`<div><b>${names[i]}</b><div><span style="left:${pct(slot[0])}%;width:${pct(slot[1])-pct(slot[0])}%"></span>${over?`<i style="left:${pct(b[0])}%;width:${pct(a[1])-pct(b[0])}%"></i>`:''}</div></div>`).join('')}<div><b>秒</b><div class="b-scale">${[0,1,2,3,4].map(i=>`<span>${lo+(hi-lo)*i/4}</span>`).join('')}</div></div></div>`
 }
 function solo(){
  const single=s.lines==='single',both=!single&&s.lines!=='split',delay=s.shift==='late',unknown=s.pop2==='unknown';
  const pop=Number(s.pop||9),stock=Number(s.wood||100),start=delay?10:9,missing=110-stock,edge=delay&&s.release==='unknown';
  const problems=[missing>0?'缺 '+missing+' 木':'',!delay?'槽位重叠 1 秒':'',!unknown&&pop>8?'人口缺 1':''].filter(Boolean);
  const gaps=[unknown?'后方人口待核':'',edge?'同刻释放先后待核':''].filter(Boolean);
  const ok=single||(!unknown&&(!both||(!problems.length&&!edge)));
  const title=single?'前线余 '+(stock-60)+' 木':both&&problems.length?'不能同时承诺':!ok?'补证后再判定':both?'两线通过本题三项约束':'两支单选都可负担';
  const summary=single?'只算第一笔，人口 '+(pop+1)+' / 10。':both?[...problems,...gaps].join('　·　')||'仍需核对执行负荷与目标。':unknown?'后方人口待核，前线单独够用。':'各自读取同一库存，只能选择一支。';
  return ribbon('手建训练　/　单挑　/　游戏第 0 秒',title,summary,jump('返回个人预案','B01',{origin:null}),ok)+grid(
   panel('支出与生产',choices('如何执行','lines',{single:'只开前线',joint:'同支双线',split:'互斥两支'},s.lines||'joint')+
    (single?'<p>前线单独启用，后方未投入。</p>':gantt([0,10],[start,12],both&&!delay,0,12,['前线','后方']))+
    lines([['前线','60 木 · 单槽 [0,10) 秒 · 人口 +1'],...single?[]:[['后方','50 木 · 同槽 ['+start+',12) 秒 · 人口 '+(unknown?'未知':'+1')]]])+
    (single?'':`<div>${both?delay?edge?'第 10 秒交接，先后未明，须核先放后占。':'第 10 秒先释放再占用，只清槽冲突。':'斜纹段 [9,10) 重叠 1 秒。':'互斥备选，各自占槽。'}</div>`)+
    compare('各项独立核算',single?'仅前线':both?'并发占用':'各支单选',[
     ['可用木材',stock+' 木',single?'余 '+(stock-60)+' 木':both?'60 ＋ 50，'+(missing>0?'缺 '+missing:'余 '+(-missing))+' 木':'前线余 '+(stock-60)+'，后方余 '+(stock-50)],
     ['生产槽','1 个',both&&edge?'先后待核':both&&!delay?'同时需 2 个':'各时段只需 1 个'],
     ['人口',pop+' / 10',single?(pop+1)+' / 10':unknown?'后方未知':both?(pop+2)+' / 10':'各 '+(pop+1)+' / 10']])+
    '<div>同刻预留无先后，按同支合计。人口持续占用。各项需求只作试算，不代表已经支付。</div>'),
   panel('调整起点',choices('已交存木材','wood',{100:'100 木',110:'110 木'},stock)+choices('已占人口','pop',{8:'8 人',9:'9 人'},pop)+
    (single?'':choices('第二项开始','shift',{early:'第 9 秒',late:'第 10 秒'},s.shift||'early')+
    (delay&&both?choices('同刻交接','release',{known:'先放后占',unknown:'先后未证'},s.release||'known'):'')+
    choices('第二项人口','pop2',{known:'另占 1 人',unknown:'尚未核实'},s.pop2||'known'))+btn('恢复冲突例','bSoloReset')));
 }
/*@include team.inc*/

 function act(a,d,el){
  if(s.page==='B02'&&s.mode!=='series'&&s.mode!=='solo'&&!s.bRoot)s.bRoot=selected();
  if(a==='bSet'){
   const key=d.key,v=d.id??el.value;
/*@include series-set.inc*/

   if(s.page==='B02'&&current()===2&&s.mode!=='series'){
    if(key==='build'&&v===s.build)return say('已处于该构建。');
    const part={[key]:v,...(key==='build'?{bCompare:'no',pairEpoch:null,bOpen:'no'}:{}),...(key==='bZoom'?{bMismatch:false}:{})};
    if((key==='bZoom'||key==='bProof')&&s.bConfirmed)part.bConfirmed={...s.bConfirmed,[key]:v};
    const next={...selected(),...part},q=estimate(next);
    const message=key==='bZoom'||key==='bProof'?'已更新原局查看位置。':key==='build'&&v==='G2'?'先核规则，再明确沿用的前提。':q.title+'。'+q.result;
    return patch(part,message);
   }
   const clear=s.page==='B03'&&v!==(s[key]||teamDefault[key])&&s.signed;
   return patch({[key]:v,...(clear?{signed:false}:{})},clear?'改动解除原承诺，需重新确认。':'已更新条件和比较。');
  }
/*@include series-actions.inc*/

  if(a==='bSoloReset')return patch({wood:'100',shift:'early',pop:'9',lines:'joint',release:'known',pop2:'known'},'双线冲突已恢复。');
/*@include team-actions.inc*/

  if(a==='bLoad'&&svPersonal()){
   if(d.id==='old')return show('赛制修订不一致','<p>原支赛制第 1 版，目标项目第 2 版。禁止合并和续算，原稿和当前草案不变。</p>'+btn('查原版预置现场','bLoad',{id:'fixed'}));
   const record=d.id==='saved'?mem.b.saved:preset;
   if(record&&allowedPair(record)){
    const restored=d.id==='lens'?{...record,bZoom:'all'}:record;
    return go('B02',{...restored,origin:null,bConfirmed:restored,bMismatch:d.id==='lens'});
   }
  }
  if(a==='bDelete'&&svPersonal())return show('删除本窗口的草案？','<p>仅删除这份存档。当前打开的试算、预置版和原局均保留。</p>'+bar(btn('取消','close'),btn('确认删除','bRemove')));
  if(a==='bRemove'&&svPersonal()){delete mem.b.saved;return patch({},'已删除本窗口存档。')}
  if(a==='bAccept'&&svPersonal()&&allowedPair(selected())&&estimate(selected()).valid&&s.bPreview==null)return patch({bConfirmed:selected()},'已采用本支试算条件，尚未另存。','b-keep');
  if(['bSave','bCommit'].includes(a)&&svPersonal()&&allowedPair(selected())){
   if(s.bPreview!=null||JSON.stringify(s.bConfirmed)!==JSON.stringify(selected()))return say('请先应用并确认当前拟启。');
   if(mem.b.saved&&a==='bSave')return show('替换本窗口草案？','<p>仅保留最新一次保存的选择、字段与镜头。刷新或撤权后清除。</p>'+bar(btn('取消','close'),btn('替换草案','bCommit')));
   mem.b.saved=selected();mem.b.version=(mem.b.version||0)+1;return patch({bTerm:''},'已在本窗口保存。')
  }
  if(a==='bReset')return patch({...initial,bPreview:null,bRoot:initial,bPreset:null,bMismatch:false,bConfirmed:null},'已恢复 G1 初始条件。');
  if(a==='bRestore')return patch({...(s.bConfirmed||s.bRoot||initial),bPreview:null,bMismatch:false},'恢复至本支最后确认或起始条件，已存版本保留。','b-time');
  if(a==='bPair'&&pairing())return patch({bCompare:'yes',pairEpoch:Trials.pairEpoch(),bConfirmed:null},'已确认本题前提，仅替换距离。','b-time');
  if(a==='bPreview'||a==='bTyping'){
   const input=document.getElementById('b-time');
   if(a==='bPreview'){
    input.value=clock(+el.value);
    el.setAttribute('aria-valuetext',input.value);
   }
   s.bPreview=input.value;
   document.getElementById('b-preview').textContent='尚未应用 · 仍按 '+tick(selected().start);
   document.querySelector('.b-check-pair')?.remove();
   const keep=document.getElementById('b-keep');
   if(keep)keep.textContent='先应用新的拟启，再确认本支。';
   return;
  }
  if(['bTick','bStep','bExact'].includes(a)){
   let t;
   if(a==='bExact'||a==='bStep'){
    const input=document.getElementById('b-time').value.trim(),m=/^25:([0-5][0-9])(?:[.](\d{1,3}))?$/.exec(input);
    t=m?1500000+Number(m[1])*1000+Number((m[2]||'').padEnd(3,'0')):NaN;
    if(!Number.isInteger(t)||t<t0||t>t1)return patch({bError:input,bPreview:null},'请输入范围内的时刻。','b-time');
    if(a==='bStep')t+=Number(d.id);
   }else t=+d.id;
   if(t<t0||t>t1)return say('已到比较尺边界。');
   const q=estimate({...selected(),start:t,bError:null});
   return patch({start:t,bError:null,bPreview:null},'拟启 '+tick(t)+'，'+q.title+'。'+q.result,a==='bExact'?'b-time':'');
  }
 }
 reg('B',{view(){
  if(s.pov!=='post')return nav()+ferry();
  if(s.page==='B02'&&s.mode==='series')return nav()+bsDrill();
  return nav()+[personal,preSeries,ferry,solo,team,series][current()]()
 },context(){return current()===2&&s.mode!=='series'?'FG-01 · G1 / 试算 '+s.build+' · '+(s.pov==='post'?'赛后已揭晓':s.pov==='other'?'缺收报':'A 截止 '+clock(s.limit??1512)):'战情室 · '+((s.postSeries||mem.b.post)?'赛后重新核权':s.mode==='series'&&s.page==='B02'?'分席演练':navItems[current()][0])},act});
})();
