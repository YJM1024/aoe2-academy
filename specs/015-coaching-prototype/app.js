(() => {
'use strict';
const $ = q => document.querySelector(q);
const esc = s => String(s ?? '').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const paths = {
  check:'M4 12l5 5 11-11', 'arrow-right':'M4 12h16m-7-7 7 7-7 7', left:'M20 12H4m7-7-7 7 7 7',
  clock:'M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0M12 6v6l4 2',
  book:'M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5Q17 3 12 6v14',
  shield:'M12 2l9 4v6q-1 7-9 10-8-3-9-10V6zM8 12l3 3 5-6',
  target:'M20 10a9 9 0 1 1-6-6M16 12a4 4 0 1 1-4-4m0 4 5-5V4l4-3v3h3l-4 3h-3',
  user:'M16 8a4 4 0 1 1-8 0 4 4 0 0 1 8 0M4 21v-2c0-7 16-7 16 0v2',
  calendar:'M3 5h18v16H3zM7 3v4m10-4v4M3 10h18M7 15h2m4 0h2',
  chart:'M4 19v-6m5 6V8m5 11V4m5 15V9', close:'M6 6l12 12M6 18 18 6',
  down:'M6 9l6 6 6-6',right:'M9 6l6 6-6 6',reset:'M3 11a9 9 0 1 1 2 7M3 4v7h7',
  swap:'M4 7h16l-4-4M20 17H4l4 4',
  flag:'M5 22V4q3-2 7 0t8 0v10q-3 2-8 0t-7 0',
  compass:'M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0M16 8l-2.5 5.5L8 16l2.5-5.5Z',
  lock:'M5 10h14v11H5zM8 10V7a4 4 0 1 1 8 0v3m-4 4v3',
  edit:'M15 5l4 4M4 20l5-1L21 7l-4-4L5 15ZM12 20h9',
  layers:'M12 3l10 5-10 5L2 8zM2 12l10 5 10-5M2 16l10 5 10-5',
  play:'M8 5l11 7-11 7z',eye:'M2 12q10-15 20 0-10 15-20 0M15 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0',
  switch:'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
  group:'M14 8a4 4 0 1 1-8 0 4 4 0 0 1 8 0M2 21v-2c0-6 16-6 16 0v2M17 5q6 3 0 6m2 4q4 1 3 6',
  bookmark:'M6 3h12v18l-6-4-6 4z', history:'M3 11a9 9 0 1 1 2 7M3 4v7h7M12 7v5l3 2',
  swords:'M3 3l5 1 12 15m-6-2 5-5m-2 5 4 4M21 3l-5 1-3 4M8 13l-5 7m3-8 5 5',
  route:'M5 21a3 3 0 1 1 0-6 3 3 0 0 1 0 6M19 9a3 3 0 1 1 0-6 3 3 0 0 1 0 6M8 18h9a3 3 0 1 0 0-6H7a3 3 0 0 1 0-6h9'
};
function icon(n){return '<svg aria-hidden="true" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="'+(paths[n]||paths.compass)+'"/></svg>'}
function btn(label,a,k='primary',disabled=false){return '<button type="button" class="btn '+esc(k)+'" data-act="'+esc(a)+'"'+(disabled?' disabled':'')+'>'+esc(label)+'</button>'}
let toastTimer;
function toast(msg){clearTimeout(toastTimer);$('#toast').textContent=msg;toastTimer=setTimeout(()=>$('#toast').textContent='',4000)}
window.UI={icon,btn,esc,toast};
const crest='<svg width="35" height="42" viewBox="0 0 36 42" fill="currentColor" aria-hidden="true"><path d="M2 5 18 1l16 4v17q0 11-16 18Q2 33 2 22Z" stroke="currentColor" fill="none" stroke-width="1.7"/><path d="M8 12h3v4h3V9h3V6h2v3h3v7h3v-4h3v14l-3 3V19h-3v12l-2 1v-8q-2-4-4 0v8l-2-1V19h-3v10l-3-3Z"/></svg>';
// 每个场景保留自己的答题状态与上一次学习位置。课堂席位由课堂模块管理。
const people={
 lin:['林','个人训练','工坊建成后，何时改线？','回看一次误判，练习根据侦察信息调整防守。','progress','target','40 分钟','1 月 4 日','单挑排位 · 1300 分'],
 an:['阿宁','新手入门','工坊建成就会出兵吗？','从两条消息出发，区分建筑完工和实际开工。','course','book','2 分钟','1 月 4 日','新学员 · 无对局记录'],
 zhou:['行舟','多线实操','撤退时，后方停产了吗？','先核对生产的实际启动，再同时照看前线与后方。','drill','swords','47 分钟','1 月 4 日','受控操作 · 独立演练'],
 he:['小禾','转型课程','守住东口，还是继续扩张？','在六次练习中核对敌情、预算和最迟行动时刻。','course','compass','32 分钟','1 月 4 日','策略学习 · 单人课程'],
 east:['东班','双房课堂','两间教室，何时能讲评？','切换甲、乙和主持席，完成独答、签认与讲评。','class','group','30 分钟','1 月 11 日','AI 主持 · 两名学员'],
 north:['北口队','团队演练','听到「收到」就能离岗吗？','从三名队员的视角完成一次防线交接。','class','shield','20 分钟','1 月 12 日','AI 协调 · 三人小队']
};
const nav=[
 ['比赛中心','zhou','赛后回放 · 后方生产','撤退指令已经发出，生产面板还没有恢复记录。要判断任务是否恢复，需回看实际开工信号。','拿这个问题练'],
 ['游戏 Wiki','an','工坊 · 建造与生产','建造完成只表示设施可用。另有第一批产品的启动记录，才能确认已经开始生产。','这条规则怎么用'],
 ['知识图谱','he','扩张与防守 · 决策条件','从设施状态到威胁判断，依次核实生产、通路、侦察代价和调防时限。','进入转型课'],
 ['战情室','north','赛后教学 · 北口换防','守军等待接替，三人收到的消息时间各不相同。获准转入课后的内容仅限这次换防的责任与条件。','参加团队演练']
];
const key='academy.18.web.v1';
let db={active:'lin',cases:{}},persist=true;
try{const obj=JSON.parse(localStorage.getItem(key));if(obj&&Object.hasOwn(people,obj.active)&&obj.cases)db=obj;localStorage.setItem(key,JSON.stringify(db))}catch{persist=false}
function save(){
 if(persist)try{localStorage.setItem(key,JSON.stringify(db))}catch{persist=false}
 $('#storage').textContent=persist?'':'浏览器未开放本地存储。进度仅在本页保留，请勿刷新。';
}
const state=()=>db.cases[db.active]??={id:db.active,page:'home',drafts:{}};
const mod=p=>({progress:window.Progress,course:window.Course,drill:window.Drill,class:window.Classroom})[p];
const record=s=>[...new Set([people[s.id][4],s.id==='lin'?'course':''])].map(k=>mod(k)?.summary?.(s)).filter(Boolean).join(' · ');
function start(s){
 s.page=s.resume||people[s.id][4];s.started=true;
}
function home(s){
 if(mod(s.page))s.resume=s.page;
 s.page='home';
}
function select(id,go=false){
 home(state());db.active=id;const s=state();home(s);if(go)start(s)
}
function head(s){
 return `<div class="wrap top"><button class="brand" data-act="nav.home">${crest}帝国学院</button>
 <nav aria-label="教学来源">${nav.map(([name],i)=>`<button data-act="nav.source.${i}">${name}</button>`).join('')}</nav>
 <div class="tools"><span class="sample">模拟数据</span><button data-act="nav.account" class="identity"><b>${people[s.id][0][0]}</b><span>${people[s.id][0]}</span>${icon('down')}</button></div></div>`
}
function tabs(s){
 return `<div class="toolbar"><div class="row"><h1>我的学院</h1>
 <div class="views">${[['home','训练总览'],['records','学习记录'],['profile','个人画像']].map(([k,l])=>`<button data-act="nav.${k}" ${s.page===k?'aria-current="page"':''}>${l}</button>`).join('')}</div></div>
 <div class="row actions"><button data-act="nav.switch" class="btn secondary">${icon('swap')}切换场景${icon('down')}</button><button class="square" data-act="nav.reset" aria-label="重置当前场景" title="重置当前场景">${icon('reset')}</button></div></div>`
}
const training=[
 ['history','复盘原判断','查找能推翻原判断的证据',8],
 ['eye','入课检查','区分完工与启动',2],
 ['book','辨认生产信号','核实两座工坊的生产情况',10],
 ['route','选择改线时机','权衡侦察、调防和撤退',12],
 ['edit','独立作业','预算变化下的调令',8]
];
const milestone=s=>s.id==='lin'&&s.courseDone?window.Progress.milestone(s):0;
function plan(s){
 const id=s.id, lin=id==='lin',n=s.lessons||0;
 let rows={lin:training,he:training.slice(1),an:[training[1],training[2]],zhou:[['flag','单任务','核对生产是否启动',8],['target','单线训练','三次按时恢复生产',24],['swords','双线训练','同时保护前线和后方',15]],east:[['edit','独立作答','逐人锁定同一份原卷'],['check','逐房签认','核对成员与房间'],['group','课堂讲评','主持放行后查看本人反馈']],north:[['flag','报告敌情','核对本人接收时刻'],['group','协调交接','复述并核实接替安排'],['shield','确认换防','检查原守卫能否离岗']]}[id];
 let step=[n>=1,n>=2,n>=5,n>=6].filter(Boolean).length+(lin&&s.noteDone?1:0);
 if(lin&&s.courseDone){
   step=milestone(s);
   rows=[['target','首测','首次独立迁移判断',20],...[1,2,3].map(i=>['swords','模拟排位 · 第 '+i+' 场','完成观察与赛后记录',50]),['clock','延迟复测','间隔七天后重新判断',20],['chart','成长报告','查卷与调整后续安排']];
 }
 const numbered=!['zhou','east','north'].includes(id);
 const brief=lin&&!s.courseDone&&s.monday===20;
 if(brief&&step<3)rows=rows.slice(0,3);
 if(s.done&&id!=='an')step=rows.length;
 return `<section class="panel list"><div class="between"><h2>${lin&&s.courseDone?'后续安排':brief&&step>=3?'课程安排':lin?'今日安排':'训练步骤'}</h2><span class="muted mini">${numbered?step+' / '+rows.length+' 已完成':esc(s.statusText||people[id][6])}</span></div>
 ${rows.map(([ic,name,desc,t],i)=>{
 const status=numbered?i<step?'已完成':i>step?'未解锁':id==='an'&&i===1?'待排期':s.done?'查看记录':s.statusText?.includes('暂停补练')?'查看错题':s.started?'继续':'待开始':s.done||s.k?.stopped||s.k?.timeout?'已结束':'';
 return `<button class="task" data-act="nav.step.${i}" data-label="${name}" data-detail="${desc}" data-status="${status}"><span class="tile color${i%4}">${icon(i<step&&numbered?'check':ic)}</span><span><strong>${name}</strong><small>${desc}</small></span><span class="duration">${t?icon('clock')+t+' 分钟':''}</span><span class="taskstate ${i===step&&numbered?'current':''}">${status==='未解锁'?icon('lock'):''}${status}</span>${icon('right')}</button>`}).join('')}</section>`
}
function actionLabel(s){
 if(s.k?.stopped)return s.k.seat==='host'?'查看停揭原因':'查看课堂状态';
 if(s.k?.timeout)return '查看复盘';
 if(s.statusText?.includes('暂停补练'))return '查看错题';
 return s.done?(s.id==='lin'?'查看成长报告':'查看结果'):s.started?'继续训练':'开始训练';
}
function overview(s){
 const [name,mode,title,intro,,ic,time,date,who]=people[s.id],lin=s.id==='lin';
 const label=actionLabel(s);
 const now=s.statusText||intro;
 return `<div class="dashboard">
 <section class="hero"><div class="heroCopy">
 <div class="eyebrow">${icon('flag')} ${lin?'今日训练':mode} <i></i> ${lin?'战术判断':esc(name)}</div>
 <h2>${title}</h2><p>${esc(now)}</p>
 <div class="row"><button class="btn primary" data-act="nav.start">${label}${icon('arrow-right')}</button>
 <button class="why" data-act="nav.why">${lin?'为什么先练这个':'查看说明'}${icon('right')}</button></div></div></section>
 <section class="panel profile"><div class="between"><h2>${lin?'训练画像':'本次训练'}</h2><button class="text" data-act="nav.profile">查看详情${icon('right')}</button></div>
 <div class="learner"><span class="seal">${icon(ic)}</span><div><strong>${name}</strong><p class="muted mini">${who}</p></div>${lin?'<b class="goal">目标 1500</b>':''}</div>
 ${lin?`<div class="measures">${[['判断准确率',3,4],['双线按时恢复',1,2]].map(([l,k,n],i)=>`<button data-act="nav.evidence.${i}" class="metric"><span class="between"><span>${l}</span><b>${k} <em>/ ${n}</em></b></span><span class="bar"><i style="width:${100*k/n}%"></i></span></button>`).join('')}</div><p class="mini muted">计划前基线 · 历史记录覆盖范围未核实</p>`:`<div class="stack"><p>${intro}</p><div class="row"><span class="pill">原计划 ${time}</span><span class="pill">开始于 ${date}</span></div></div>`}
 </section>${plan(s)}<aside class="stack">${lin?calendar(s):`<section class="panel stack"><h2>学习进度</h2><p>${esc(record(s)||'尚无本次训练记录。')}</p>${btn('学习记录','nav.records','secondary')}</section>`}
 <section class="panel stack"><div class="between"><h2>更多场景</h2><button class="text" data-act="nav.switch">全部六项${icon('right')}</button></div>
 ${(lin?['zhou','east']:['lin',s.id==='north'?'he':'north']).map(k=>`<button class="other" data-act="nav.choose.${k}"><span class="tile">${icon(people[k][5])}</span><span><strong>${people[k][1]}</strong><small>${people[k][0]} · ${people[k][6]}</small></span>${icon('right')}</button>`).join('')}
 </section></aside></div>`
}
function calendar(s){
 const short=s.monday===20,sel=s.day||0;
 const games=[short?2:1,3,5], when=games.includes(sel)?'模拟排位与复盘':!sel?'复盘与转型课':short&&sel===1?'改线与作业':'候补或休息';
 const duration=games.includes(sel)?50:!sel?short?20:40:short&&sel===1?20:0;
 return `<section class="panel calendar"><div class="between"><h2>首周计划</h2><span class="muted mini">2027 年 1 月</span></div>
 <div class="days">${[...'一二三四五六日'].map((d,i)=>`<button data-act="nav.day.${i}" aria-label="1 月 ${i+4} 日 周${d}" aria-pressed="${sel===i}"><small>${d}</small><strong>${i+4}</strong><i class="${(!i||short&&i===1)?'lesson':games.includes(i)?'game':''}"></i></button>`).join('')}</div>
 <div class="schedule"><span>${icon('calendar')}${when}</span><b>${duration?'19:00 – 19:'+duration:'未安排'}</b></div>
 <div class="between"><span class="mini muted">${s.applied?'初始安排':'建议安排'} · 190 分钟 · 3 场</span><button class="text" data-act="nav.week">详情${icon('right')}</button></div></section>`
}
function evidence(i){
 const rows=i?[['第一次 · 16 秒','早 4 秒','按时'],['第二次 · 28 秒','晚 8 秒','超时']]:[['第 1 题','把握 70%','正确'],['第 2 题','把握 60%','正确'],['第 3 题','把握 90%','错误'],['第 4 题','把握 80%','正确']];
 return `<div class="stack"><p>${i?'恢复生产的时限是 20 游戏秒，恰好 20 秒也算按时。':'计划前四次无提示作答，八成以上把握的两次只答对了一次。'}</p>
 <div>${rows.map(([a,b,c])=>`<div class="evrow"><strong>${a}</strong><span class="muted">${b}</span><span class="pill ${['错误','超时'].includes(c)?'amber':''}">${c}</span></div>`).join('')}</div>
 <p class="notice">${i?'两次都有恢复记录。样本太少，无法衡量近期趋势，也不能据此推断判断失误的原因。':'第 3 题只收到第二座工坊完工的消息，林判断为两条线在持续出兵。只有原答，未提供原局录像。'}</p></div>`
}
function history(s){
 const isProfile=s.page==='profile',lin=s.id==='lin',p=people[s.id];
 const lines=s.log||[];
 return `<div class="split"><section class="panel stack"><h2>${isProfile?'训练依据':'本次学习记录'}</h2>
 ${isProfile&&lin?`<p>单挑排位 · B1 构建 · 计划前基线</p><h3>判断准确率　3 / 4</h3>${evidence(0)}<h3>双线按时恢复　1 / 2</h3>${evidence(1)}<p class="mini muted">开始前没有迁移或保持测验，历史记录的总量和时间分布未知。</p>`:
 isProfile?`<p>${p[8]} · ${p[6]}</p><p>${p[3]}</p><p class="notice">${s.id==='an'?'已授权的来源没有历史对局，仍可手选入门练习。':'当前演示只有本次活动记录，未提供可推算排位变化的完整战绩。'}</p>`:
 `<p class="notice">${esc(record(s)||'还没有提交记录。开始训练后，学习进度会显示在这里。')}</p>${lines.slice().reverse().map((l,i)=>`<div class="log"><span>${String(lines.length-i).padStart(2,'0')}</span>${esc(l)}</div>`).join('')}`}</section>
 <aside class="panel stack"><p class="eyebrow">${p[0]} · ${p[1]}</p><h2>${p[2]}</h2><p>${esc(s.statusText||p[3])}</p>
 ${btn(actionLabel(s),'nav.start')}
 ${btn(s.saved?'取消收藏':'收藏当前训练','nav.bookmark','secondary')}
 ${btn('返回训练总览','nav.home','ghost')}</aside></div>`
}
let focusBack;
function modal(title,html){
 const box=$('#overlay');
 if(!box.open)focusBack=document.activeElement;
 box.innerHTML=`<div class="pop"><div class="between"><h2 id="dialog-title">${esc(title)}</h2><button class="square" data-act="nav.close" aria-label="关闭">${icon('close')}</button></div>${html}</div>`;
 if(!box.open)box.showModal();
 box.scrollTop=0;box.querySelector('button').focus({preventScroll:true})
}
function close(){if($('#overlay').open)$('#overlay').close()}
function chooser(s){
 return `<p class="muted mini">每个场景单独保存进度。课堂可在同一设备上切换席位。</p><div class="choices">${Object.entries(people).map(([id,p])=>`<button class="choice other ${s.id===id?'selected':''}" data-act="nav.choose.${id}"><span class="tile">${icon(p[5])}</span><span><strong>${p[1]} · ${p[0]}</strong><small>${p[2]}</small></span>${db.cases[id]?.saved?icon('bookmark'):''}${icon(s.id===id?'check':'right')}</button>`).join('')}</div>`
}
function lessonSource(i){
 const [name,id,title,desc,cta]=nav[i];
 modal(name,`<div class="stack"><p class="eyebrow">合成教学片段 · B1</p><h2>${title}</h2><p>${desc}</p><p class="mini muted">切换到${people[id][0]}的${people[id][1]}场景，原场景进度保留。</p>${btn(cta,'nav.enter.'+i)}</div>`)
}
function navigation(s,a,el){
 const [,act,arg]=a.split('.'),p=people[s.id],i=Number(arg);
 switch(act){
  case 'close':return close();
  case 'switch':return modal('切换场景',chooser(s));
  case 'source':return lessonSource(i);
  case 'account':return modal('我的学院',`<div class="stack"><p>${p[0]} · ${p[8]}</p>${btn('我的计划','nav.home','secondary')}${btn('学习记录','nav.records','secondary')}${btn('收藏与继续','nav.saved','secondary')}${btn('账户与资料','nav.profile','secondary')}<p class="mini muted">本地演示 · 模拟账户 · 上海时间</p></div>`);
  case 'saved':return modal('收藏与继续',`<div class="stack">${Object.entries(db.cases).filter(([,v])=>v.saved||v.started).map(([id,v])=>btn(people[id][0]+' · '+people[id][1]+(v.saved?' · 已收藏':''),'nav.resume.'+id,'secondary')).join('')||'<p>还没有收藏或开始的训练。</p>'}${btn(s.saved?'取消当前收藏':'收藏当前训练','nav.bookmark')}</div>`);
  case 'reset':return modal('重置当前场景？',`<p>清除${p[0]}的模拟进度、草稿与收藏，其他场景保留。</p><div class="row">${btn('取消','nav.close','secondary')}${btn('确认重置','nav.confirm','danger')}</div>`);
  case 'evidence':return modal(i?'双线按时恢复':'判断准确率',evidence(i));
  case 'step':return modal(el.dataset.label,`<p>${esc(el.dataset.detail)}</p><p class="notice">${esc(el.dataset.status||s.statusText||p[1])} · ${el.dataset.status==='未解锁'?'完成前面的步骤后开放。':el.dataset.status==='待排期'?'下一课需要 10 分钟，请另约时间。':'按当前进度进入本次训练。'}</p>${btn(actionLabel(s),'nav.start')}`);
  case 'why':return modal(s.id==='lin'?'为什么先练判断？':p[1],`<p>${s.id==='lin'?'林在第 3 题有九成把握，但把设施完工推成了持续出兵。先回看这次判断的依据，再练情报有延迟时如何安排侦察和调防。':p[3]}</p>${btn('查看训练依据','nav.profile','secondary')}`);
  case 'week':return modal('首周计划',`<p>1 月 4 日至 10 日 · 上海时间</p><p>${s.monday===20?'周一、周二各练 20 分钟，周三、四、六各安排 40 分钟模拟排位和 10 分钟复盘。':'周一 40 分钟，周二、四、六各一场模拟排位和一次赛后复盘，共三组，每组 50 分钟。'}</p><p class="notice">原计划 190 分钟。顺利结业后另排首测 20 分钟，延迟复测计入下周。补练时间另计。</p>${btn(s.applied?'回到学习进度':'调整可用时间','nav.start')}`);
  case 'enter':select(nav[i][1],true);state().source=i;break;
  case 'back':lessonSource(s.source);return;
  case 'bookmark':s.saved=!s.saved;toast(s.saved?'已收藏本次训练':'已取消收藏');break;
  case 'confirm':delete db.cases[s.id];toast('当前场景已重置');break;
  case 'choose':select(arg);break;
  case 'resume':select(arg,true);break;
  case 'home':case 'profile':case 'records':home(s);s.page=act;break;
  case 'day':s.day=i;break;
  case 'start':start(s);break;
  default:return;
 }
 close();render(act==='day'||act==='bookmark'?a:null)
}
function render(keep){
 const s=state(),p=people[s.id],active=mod(s.page),main=$('#main');
 if(active)s.resume=s.page;
 $('#head').innerHTML=head(s);
 main.innerHTML=active?`<div class="trail between"><div class="row"><button class="text" data-act="nav.home">${icon('left')}我的学院</button><span class="muted">/</span><strong>${p[1]} · ${p[0]}</strong>${s.source!=null?`<button data-act="nav.back" class="text">回到${nav[s.source][0]}</button>`:''}</div><div class="row actions"><button data-act="nav.switch" class="text">${icon('swap')}切换场景</button><button class="square" data-act="nav.reset" aria-label="重置当前场景" title="重置当前场景">${icon('reset')}</button></div></div><article>${active.view(s)}</article>`:tabs(s)+(s.page==='home'?overview(s):history(s));
 main.querySelectorAll('[data-draft]').forEach(el=>{
   const v=s.drafts[el.dataset.draft];if(v==null)return;
   if(el.type==='radio')el.checked=el.value===v;else el.value=v
 });
 document.title=(active?p[1]:s.page==='home'?'我的学院':s.page==='profile'?'个人画像':'学习记录')+' · 帝国学院';
 save();
 if(keep==='init')return;
 const same=keep&&Array.from(main.querySelectorAll('[data-act]')).find(el=>el.dataset.act===keep);
 if(same){same.focus({preventScroll:true});return}
 const heading=main.querySelector('h1')||main;heading.tabIndex=-1;heading.focus({preventScroll:true});window.scrollTo(0,0)
}
document.addEventListener('input',e=>{
 const el=e.target;if(el.dataset.draft){state().drafts[el.dataset.draft]=el.value;save()}
});
document.addEventListener('click',e=>{
 const el=e.target.closest('button[data-act]');if(!el||el.disabled)return;
 const a=el.dataset.act,s=state();
 $('#toast').textContent='';
 if(a.startsWith('nav.'))return navigation(s,a,el);
 const module=mod(s.page);if(!module)return;
 const before=s.statusText;
 const result=module.act(s,a,el);
 if(s.statusText&&s.statusText!==before){(s.log??=[]).push(s.statusText)}
 render(result==='stay'?a:null)
});
$('#overlay').addEventListener('close',()=>{if(focusBack?.isConnected&&!$('#overlay').open)focusBack.focus({preventScroll:true})});
$('#overlay').addEventListener('click',e=>{if(e.target===$('#overlay'))close()});
document.addEventListener('DOMContentLoaded',()=>render('init'))
})();
