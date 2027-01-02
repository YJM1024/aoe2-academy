
// X06-AB@1 · 教材事件与截止按游戏毫秒登记。可知前缀独立于后轨。
const roles={host:'主持人',a:'甲房学员',b:'乙房学员',screen:'投屏'};
const options=['先核 B，留出 A 的切回时间','远程续办 A，再核 B','暂不定唯一顺序','另解'];
const before=[
 ['A140',140000,'A 到达可暂离检查点'],
 ['B144',144000,'B 收到危险提示'],
 ['B146',146000,'向 B 下令撤离'],
 ['B149',149000,'镜头中心首次进入 B 区']
];
const edges={A:160000,B:155000},freezeAt=149000;
const left=(key)=> (edges[key]-freezeAt)/1000;
const overlap=Math.max(0,Math.min(edges.A,edges.B)-Math.max(before[0][1],before[1][1]))/1000;
const signalName=([,t,msg])=>`${t/1000} 秒 · ${msg}`;
const todoName={A:'A 续产确认',B:'B 脱险'};
const kCount=r=>r.count??Object.keys(r.answers).length;
const kOpts=(page,round,role)=>({kPage:page,kRound:round,kRole:role,origin:null});
// 席位来自本轮会话。历史帧只带定位，不能授权回到另一名学员或教练视角。

// 同一教材只能有一个未结的本人任务或课堂。轮号和历史位置不提供读写权限。
const kWaiting=()=>Trials.waitingLesson?.()||'';
const kOwn=()=>Trials.ownLesson?.()||'';
const kAnonymous=()=>!!Trials.anonymous?.();
const kOtherScope=()=>kAnonymous()||!!kWaiting()&&!kOwn();
const kCurrentTask=page=>!kAnonymous()&&!!page&&kOwn()===page&&kWaiting()===page&&mem.lock===page;
const kBlocked=page=>kAnonymous()||!!kWaiting()&&!kCurrentTask(page);
const kUnavailable=()=>article('同源练习暂不可用',
 (kAnonymous()?'<p>请先在「资料范围」重验原账号的访问许可。</p>':'<p>请在原账号和工作区完成待揭练习，再查本题。当前空间不会显示其他人的进度或答案。</p>'+
 '<p>可在「资料范围」切换账号。原来使用公开示例的，请在原账号的空工作区重新进入公开示例。</p>'));
function kGate(x){
 return lockPage(x.page)&&kBlocked(x.page);
}

const kSeat=x=>{
 const page=lockPage(x.page)?x.page:x.kPage;
 return page==='K04'?'self':page==='K05'?(mem.k.K05?.seat||'host'):'';
};
Trials.lessonSeat=()=>kSeat(s);
Trials.lessonRestricted=()=>['a','b','screen'].includes(kSeat(s));
const kInRound=(x,r)=>x.kRound===r.round;
const kClass=()=>svMine()?'L@3':'公开示范';
const kLabel=(page,n)=>`${page==='K05'?'课堂 '+kClass():svMine()?'个人练习':'公开个人练习'} · 第 ${n} 轮`;
function kReceipt(page,id,n){
 const own=page==='K04';
 const label=svMine()?(own?'个人 / a':'L@3 / c'+id):(own?'公开个人 / p':'公开示范 / r'+id);
 return label+'-'+n+'@1 · '+(roles[id]||'本人');
}
const kScope=x=>kOpts(x.page,current(x.page).round,kSeat(x));
function kValid(x){
 const r=current(x.kPage);
 return !kAnonymous()&&!kWaiting()&&!mem.lock&&x.kPage==='K04'&&r.round===x.kRound&&r.revealed&&!r.abandoned&&!Trials.lessonRestricted();
}
const kTaskText=key=>`${todoName[key]} · 严格早于 ${edges[key]/1000} 秒 · 距截止 ${left(key)} 秒`;
const kHead=()=>`<div class="lesson-pair">${['A','B'].map(key=>`<div><b>${todoName[key]}</b><p>严格早于 ${edges[key]/1000} 秒</p><strong>距截止 ${left(key)} 秒</strong></div>`).join('')}</div>
<p>两项待办重叠 ${overlap} 秒（144 至 155 秒前）。这段时间不代表可以等待，也不证明操作实际并行。</p>`;
const kSignals=()=>`<ol class="k-events">${before.map(row=>`<li><b>${row[1]/1000} 秒</b>${row[2]}</li>`).join('')}</ol>`;
const kPrompt=()=>article('149 秒 · 甲席独控',kHead()+kSignals()+`<p>两线资源与控制均足够，两项都要保。还要核实什么？打算先处理哪边，什么条件下改主意？</p>`);

const kText={reason:'选择理由或缺失依据',check:'如何复查，何时切回',defer:'可延后的任务',exit:'撤销方案的条件与保底动作'};
// 错误只随本席未交草稿保存。每个字段预留通知区，首次提交失败时原位更新。
const kErrorId=key=>'lesson-error-'+key;
const kInvalid=(draft,key)=>draft.issue?.[0]===key?' aria-invalid="true" aria-describedby="'+kErrorId(key)+'"':'';
const kMessage=(draft,key)=>`<div class="lesson-error" id="${kErrorId(key)}" role="alert" aria-live="assertive" aria-atomic="true">${draft.issue?.[0]===key?esc(draft.issue[1]):''}</div>`;
function kIssue(form,failure){
 for(const field of form.querySelectorAll('[aria-invalid="true"]')){
  field.removeAttribute('aria-invalid');
  field.removeAttribute('aria-describedby');
 }
 for(const box of form.querySelectorAll('.lesson-error'))if(box.textContent)box.replaceChildren();
 if(!failure)return;
 const [key,text]=failure,box=form.querySelector('#'+kErrorId(key)),fields=form.querySelectorAll('[name="'+key+'"]');
 for(const field of fields){
  field.setAttribute('aria-invalid','true');
  field.setAttribute('aria-describedby',box.id);
 }
 say('');
 box.textContent=text;
 reveal(fields[0]);
 keepVisible(box);
}
function kForm(role,r){
 const draft=r.draft?.role===role?r.draft:{};
 const box=(name,val,label)=>`<label><input type="checkbox" name="${name}" data-live="kDraft"${kInvalid(draft,name)} value="${val}" ${draft[name]?.includes(val)?'checked':''}><span>${label}</span></label>`;
 return `<form data-a="kSubmit" data-id="${role}" class="k-paper lesson-form" autocomplete="off" novalidate>
 <h2>你的方案</h2>
 <fieldset><legend>可见依据 · 至少一条</legend>${kMessage(draft,'signal')}${before.map(row=>box('signal',row[0],signalName(row))).join('')}</fieldset>
 <fieldset><legend>还要核实的待办 · 至少一项</legend>${kMessage(draft,'todo')}${Object.entries(todoName).map(([val,label])=>box('todo',val,label)).join('')}</fieldset>
 <div><label class="k-field">行动次序<select data-live="kDraft" name="choice"${kInvalid(draft,'choice')}><option value="">选择方案或明确弃定</option>${options.map((t,i)=>`<option value="${t}" ${draft.choice===t?'selected':''}>${i+1} · ${t}</option>`).join('')}</select></label>${kMessage(draft,'choice')}</div>
 ${Object.entries(kText).map(([key,text])=>`<div><label class="k-field">${text}${key==='reason'?`<textarea data-live="kDraft" name="reason"${kInvalid(draft,key)} rows="2" maxlength="500">${esc(draft.reason)}</textarea>`:`<input data-live="kDraft" name="${key}"${kInvalid(draft,key)} maxlength="240" value="${esc(draft[key])}">`}</label>${kMessage(draft,key)}</div>`).join('')}
 <div><label class="k-field">答前信心（0–100%）<input data-live="kDraft" name="confidence"${kInvalid(draft,'confidence')} inputmode="numeric" value="${esc(draft.confidence)}" placeholder="输入整数百分比"></label>${kMessage(draft,'confidence')}</div>
 <p class="muted">所有栏均须填写。${role==='self'?'确认锁答后无法改写。':'锁答时一并确认本房。切换演示视角会清除未交草稿。'}</p>
 <button type="submit" class="primary">${icon('lock',18)} 锁定本次答案</button></form>`;
}
function kRead(el){
 const f=new FormData(el);
 return {role:el.dataset.id,signal:f.getAll('signal'),todo:f.getAll('todo'),choice:f.get('choice'),
  ...Object.fromEntries([...Object.keys(kText),'confidence'].map(key=>[key,f.get(key)]))};
}
const kRules={
 signal:a=>a.signal.length&&a.signal.every(id=>before.some(row=>row[0]===id))?'':'请勾选可见依据',
 todo:a=>a.todo.length&&a.todo.every(id=>Object.hasOwn(todoName,id))?'':'请勾选待办',
 choice:a=>options.includes(a.choice)?'':'请选择行动次序',
 ...Object.fromEntries(Object.entries(kText).map(([key,text])=>[key,a=>a[key]?.trim()?'':'请填写'+text])),
 confidence:a=>/^\d+$/.test(a.confidence)&&Number(a.confidence)<=100?'':'请填写 0 至 100 之间的整数信心'
};
function kError(answer){
 for(const [key,rule] of Object.entries(kRules)){
  const text=rule(answer);
  if(text)return [key,text];
 }
}
function kAnswer(a){
 return `<div class="lesson-reason"><strong>${esc(a.choice)} · 信心 ${Number(a.confidence)}%</strong>
 <p>${before.filter(r=>a.signal.includes(r[0])).map(signalName).join('、')}</p><p>待办 · ${a.todo.map(t=>todoName[t]).join('、')}</p>
 ${Object.entries(kText).map(([key,label])=>`<p><span class="muted">${label}</span><br>${esc(a[key])}</p>`).join('')}</div>`;
}

// 反馈是材料级状态，跨页和后退均须重新读。另设条件独立于原证，不可补缺。
function kActual(){
 const gap=!!mem.k.noA,a=gap?null:162000,b=152000;
 return {a,b,gap,late:gap?null:(a-edges.A)/1000,spare:(edges.B-b)/1000};
}
function kResults(controls){
 const {a,b,gap,late,spare}=kActual();
 const note=gap?'待核 · 无同根确认':'未达标 · 0/1';
 return `<div class="lesson-results" id="k-resolution" tabindex="-1">
 ${kv('B · 146 秒下令',`${b/1000} 秒脱险 · 提前 ${spare} 秒`)}
 ${kv('A · 159 秒下令',gap?'确认待核':`${a/1000} 秒确认 · 晚 ${late} 秒`)}
 ${kv('联合达标',note)}
 <p>B 达标 1/1，覆盖 1/1。${gap?'A 按时率未测，覆盖 0/1。先补 A 反馈再核联合结果。':'A 达标 0/1，覆盖 1/1。'}</p>
 <p>首访、下令、生效分开核对。镜头到访不能证明看到或辨认，缺轨也不能断言走神。</p>
 ${controls&&svMine()?btn(gap?'补回 A 反馈并重核':'撤去 A 反馈','kEvidence',{id:gap?'restore':'gap'}):''}
 </div>`;
}
function kCompare(r){
 const cases={remote:159500,equal:160000},t=cases[r.compare],margin=(edges.A-t)/1000;
 return `<div class="lesson-comparison"><h3>单改确认时刻</h3><p>另设远程确认，B 保持原条件。严格早于 160 秒才过。</p>
 ${groups('kLessonCompare',{remote:'159.5 秒确认',equal:'160 秒确认'},r.compare||'')}
 <p role="status">${!t?'请选择一项作对照。':`假设 A 在 ${t/1000} 秒确认，${margin>0?`提前 ${margin} 秒，按时，联合达标`:'恰好等时，未按时，联合未达标'}。`}</p></div>`;
}
function kWhy(choice){
 const messages=[
 '先核 B 要给 A 留足切回、操作和确认时间。若上界为 3 秒，最迟 156.999 秒开始，改为 6 秒则为 153.999 秒。',
 '先远程续办 A 须能远程操作，不抢控制和资源，还留有 B 复查窗。',
 '暂不定序时，写清缺少的上界、补证顺序和保底动作。上界未证时无法保证，也不能断言必迟。',
 '另解须由复核人依据同一题面与题规判断。'
 ];
 return `<p>${messages[options.indexOf(choice)]}</p>
 <details><summary>比较两条可行的退路</summary>
 <p>若先核 B 最迟 152 秒完成，再办 A 至多 3 秒，则 A 最迟 155 秒。另设先办 A 至多 2 秒，再核 B 至多 3 秒，则 A 最迟 151 秒，B 最迟 154 秒。</p>
 <p>前者留给 A 的余量较少，后者留给 B 的余量较少。仅在各自耗时和资源假设获证时成立。不能用教材后效推定耗时上界。</p></details>`;
}

const kLinks=opts=>`<div class="bar">${jump('查下令与完成的反例','K02',{...opts,kLesson:true})}${jump('回看双线教材','M04',{...opts,clip:'X06-AB'})}${btn('核对复测资格','kNovel')}</div>`;
const kBack=opts=>jump('回原题',opts.kPage,kOpts(opts.kPage,opts.kRound,opts.kRole));
function kOriginal(a){
 return a?article('本人原答 · 已锁定',`<p>${esc(a.receipt)}</p>${kAnswer(a)}${kWhy(a.choice)}
 <p>先找出理由中越过证据的一步。只凭下令就认为任务完成，缺少生效证明。请逐项核截止、资源和退路，复习不自动判分。</p>`):'';
}
function kFeedback(x,r){
 const own=x.page==='K04',opts=kScope(x);
 return `<div class="stack">${article('统一讲评 · 两项都完成了吗？',kResults(own)+(own?kCompare(r)+kLinks(opts):'<p>仅限本轮公共讲解。原片需要另行授权。</p>'))}
 ${own?article('复述原因',`<form class="stack" data-a="kRevise"><div><label class="k-field">我的订正<textarea name="message" data-live="kRevision"${kInvalid(r.edit||{},'message')} maxlength="500" rows="2">${esc(r.edit?.message??r.note)}</textarea></label>${kMessage(r.edit||{},'message')}</div><button type="submit">保存订正</button></form>${r.note?`<p class="lesson-reason">已另存 · ${esc(r.note)}</p>`:''}`):''}</div>`;
}
function kProgress(r){
 const n=kCount(r);
 return `<p>原答 ${n}/2 份，房内确认 ${n}/2 处，已锁 ${n}/2 房</p>`+
 ['a','b'].map(id=>kv(id==='a'?'甲房 · 甲':'乙房 · 乙',r.answers[id]?'已锁答 · 本房已确认':'待交卷')).join('');
}
function kHost(r){
 const guide=r.revealed?'<p>本轮已统一揭晓。</p>':`<p>本人交卷时一并确认本房。两房都锁答后，由主持人统一揭晓。</p>
 <details><summary>预览投屏范围</summary><p>投屏只读当前题面。统一揭晓后增加公共讲解，不含理由、信心和原片。</p></details>
 <p>共同讲评许可 · ${r.noGrant?'乙暂缺，停止揭晓':'主持人与两房均已核准'}</p>
 ${btn(r.noGrant?'重新核验全员许可':'模拟乙失去讲评许可','kGrant')}
 ${btn('统一揭晓','kReveal',{},'primary')}`;
 return article('全班进度',kProgress(r)+guide);
}
function kEndText(page){
 const r=current(page);
 if(!lockPage(page)||!kInRound(s,r)||!kCurrentTask(page)||r.revealed||r.abandoned||
  (page==='K05'?kSeat(s)!=='host':r.answers.self))return '';
 return `<p>${kLabel(page,r.round)} · 已交回执 ${kCount(r)} 份。</p><p>确认后立即结束${page==='K05'?'两房本轮':'本次练习'}，清除草稿，不能再交卷或揭晓。重做只作复习。</p>`;
}
Trials.lessonEndText=kEndText;
Trials.lessonEnd=page=>{
 if(!kEndText(page))return false;
 const r=current(page);
 mem.k[page]={round:r.round,answers:{},count:kCount(r),abandoned:true,revealed:false};
 mem.lock='';
 return true;
};

function kPast(page,n){
 return mem.k.past?.[page]?.find(item=>item.round===n);
}
const kEnded=(p,r,old)=> title(kLabel(p,r.round),'本轮已结束',`已交回执 ${kCount(r)} 份。${r.abandoned?'不可续交或揭晓。':'已完成讲评，保留原裁决，不可补交。'}`)+
 `<div class="bar">${old?jump('回最新一轮',p):btn('另开一轮复习','kAgain',{},'primary')}${p==='K05'?jump('转个人练习','K04'):''}${jump('回知识目录','K01')}</div>`;
function kStudyLinks(x){
 const opts=kScope(x);
 return `<div class="bar">${jump('查题内片段','M04',{...opts,clip:'X06-AB'})}${jump('到比赛库搜题面','M01',opts)}</div>`;
}
function lesson(x){
 if(kGate(x))return title('公开合成材料','双线任务')+kUnavailable();
 const p=x.page,r=current(p),room=p==='K05',role=kSeat(x),host=role==='host',screen=role==='screen',me=r.answers[role],done=r.revealed;
 if(x.kRound&&x.kRound!==r.round){
  const old=kPast(p,x.kRound);
  return old?kEnded(p,old,true):title('合成复习','原轮次不可用')+jump('回最新一轮',p);
 }
 if(r.abandoned)return kEnded(p,r,false);
 const label=kLabel(p,r.round);
 const hdr=title(`${x.kSaved==='题三'?'题三 · 已见，只复习　/　':''}X06-AB@1　/　合成复习　/　${label}`,room?'双线任务 · 教练课堂':'双线任务 · 个人练习',
  `甲席独控 · ${done?'已揭晓，仅供复习，不计迁移':'149 秒所列事件后冻结'} · ${room?'模拟课堂，现实交卷截止 2026-12-29 10:05（UTC+8）':'不限交卷时间'}`);
 const bar=screen?`<div class="split k-role"><b>课堂投屏 · 公共内容</b>${btn('退出投屏','kRole',{id:'host'})}</div>`:
 room?`<div class="split k-role"><b>演示视角</b>${groups('kRole',roles,role)}</div>`:'';
 const state=room&&!done&&!screen?`<p class="lesson-progress">${host?'主持人 · 已锁 '+kCount(r)+'/2 房，'+(r.noGrant?'共同讲评暂停':kCount(r)===2?'待统一揭晓':'等待提交'):roles[role]+(me?' · 本房已确认':' · 待独立作答')}。</p>`:'';
 const left=kPrompt()+(done?kOriginal(me):'')+(!screen&&!done?kStudyLinks(x):'')+(host&&done?kHost(r):'');
 const right=done?kFeedback(x,r):host?kHost(r):screen?article('课堂投屏','<p>等待主持人统一揭晓。</p>'):me?article('已锁答',`<p>本轮交卷回执 · ${esc(me.receipt)}</p>
 <p>等待揭晓 · ${room?'已确认本房，请等待主持人统一揭晓。':'交卷后无法改写，可查看讲评。'}</p>${room?'':btn('揭晓讲评','kReveal',{},'primary')}`):kForm(role,r);
 const action=done?(!room||host?btn('另开一轮复习','kAgain'):''):kEndText(p)?btn(room?'放弃本轮':'放弃本次','kQuit',{},'quiet'):'';
 const content=host&&!done?`<div class="stack">${right}${action}</div><div class="stack">${left}</div>`:`<div class="stack">${left}${action}</div>${right}`;
 return hdr+bar+state+`<div id="k-lesson" class="k-grid k-training" tabindex="-1">${content}</div>`;
}

Trials.lessonSearch=term=>{
 if(kOtherScope())return '<p>同源练习暂不可用。</p>';
 if(!kCurrentTask(mem.lock))return '';
 const key=String(term||'').normalize('NFKC').toLowerCase().replace(/\s+/g,'');
 const rows=[...before.map(signalName),kTaskText('A'),kTaskText('B')].filter(line=>line.toLowerCase().replace(/\s+/g,'').includes(key));
 return `<section class="stack"><p>仅搜本轮题面 · 甲席至 149 秒</p>${rows.length?`<ul>${rows.map(v=>`<li>${v}</li>`).join('')}</ul>`:'<p>本轮题面没有命中，请清空或换词。</p>'}</section>`;
};
Trials.lessonHistory=()=>{
 if(kOtherScope())return '<p>同源练习暂不可用。</p>';
 if(Trials.lessonRestricted())return '<p>本席仅开放当前课堂。</p>';
 const r=current('K05');
 if(mem.lock){
  const locked=current(mem.lock),who=kSeat(s);
  return `<p>${kLabel(mem.lock,locked.round)} · ${who==='host'?`已交回执 ${kCount(locked)} 份`:who==='screen'?'投屏仅见题面':locked.answers[who]?'本人已锁答':'本人未交'}</p><p>未揭晓前，其他学习记录暂不可读。</p>`;
 }
 const ended=[...(mem.k.past?.K05||[]),...(r.abandoned?[r]:[])].filter(t=>t.abandoned);
 return ended.map(t=>`<p>${kLabel('K05',t.round)} · 已结束 · 已交回执 ${kCount(t)} 份</p>${jump('查看课堂第 '+t.round+' 轮','K05',{kRound:t.round})}`).join('');
};
const kSame=x=>kCurrentTask(x.kPage)&&kInRound(x,current(mem.lock))&&x.kRole===kSeat(x)&&kSeat(x)!=='screen';
const kResume=()=>!kCurrentTask(mem.lock)?kUnavailable():jump('回到本轮',mem.lock,{kRound:current(mem.lock).round,kRole:kSeat(s)});
Trials.lessonView=x=>!kSame(x)?kResume():`<div class="stack lesson-clip"><h1>比赛库 · 题内检索</h1>
 <form data-a="kQuery" class="bar"><label class="k-field">题面词或时刻<input type="search" name="term" maxlength="64" value="${esc(x.kQuery)}"></label>
 <button type="submit">查询</button>${btn('清空','kClear')}</form>
 ${Trials.lessonSearch(x.kQuery)}<div class="bar">${kBack(x)}${jump('查题内片段','M04',{...kOpts(x.kPage,x.kRound,x.kRole),clip:'X06-AB'})}</div></div>`;
Trials.lessonCounter=x=>{
 if(kAnonymous()||kWaiting())return title('合成复习','双线任务')+kUnavailable();
 if(!kValid(x))return title('合成复习','当前讲评不可用')+jump('回个人练习','K04');
 const opts=kOpts(x.kPage,x.kRound,x.kRole);
 return title('双线任务 · X06-AB@1 · 合成复习','下令在截止前就算完成吗？','分别核对下令时刻和同根操作的生效反馈。')+
 article('条件与反例',`<p>题规要求严格早于 160 秒确认续产。${mem.k.noA?'现有材料只证下令，无法确认本例的完成情况。':'A 在截止前已下令，续产确认却晚到。只以下令为准会把一次失败计成成功。'}</p>
 ${kResults(true)}<div class="bar">${jump('查 A 的原片段','M04',{...opts,clip:'X06-AB'},'primary')}${kBack(x)}</div>`);
};

Trials.lessonClip=x=>{
 if(kOtherScope())return kUnavailable();
 const prefix=`<div class="stack lesson-clip">${kPrompt()}`;
 if(mem.lock&&!kSame(x))return kResume();
 if(mem.lock)return prefix+`<div class="bar">${kBack(x)}${jump('到比赛库搜题面','M01',kOpts(x.kPage,x.kRound,x.kRole))}</div></div>`;
 if(!kValid(x))return prefix+jump('去锁答与复习','K04',{origin:null},'primary')+'</div>';
 const {gap,a,b}=kActual();
 return prefix+article('甲席 · 原教材后轨',`<ol class="k-events">
 <li><b>144 → 146 秒</b>B 危险送达至下令，间隔 2 秒。</li>
 <li><b>149 秒</b>镜头首访 B，距送达 5 秒。</li>
 <li><b>${b/1000} 秒</b>B 脱险确认，距下令 6 秒。</li>
 <li><b>156 秒</b>镜头回到 A。未证实际中断点，恢复耗时不明。</li>
 <li><b>159 秒</b>A 续产下令，距截止 1 秒。</li>
 ${gap?'':`<li><b>${a/1000} 秒</b>A 同根续产确认，距回镜 6 秒。</li>`}</ol>
 <details><summary>原证字段与时标</summary>
 <p>合成教材第 1 版 · 游戏毫秒。取同一控制者、同一任务根。</p>
 <p>B 危险送达 vision.receipts 144000，行动 action.order_ms 146000，终点 act.terminal ${b}。</p>
 <p>A 行动 action.order_ms 159000，沿 act.chain 查 ${gap?'终点待核。':`act.terminal ${a}。`}</p></details>
 ${kResults(true)}${kBack(x)}`)+'</div>';
};
Trials.lessonAct=(name,d,el)=>{
 if(lockPage(s.page)&&(kGate(s)||!kInRound(s,current(s.page)))&&['kRole','kDraft','kSubmit','kConfirm','kReveal','kPublish','kGrant','kQuit','kEnd','kAgain','kNovel','kLessonCompare','kRevise','kRevision','kEvidence'].includes(name))return true;
 if(name==='kEvidence'){
  const ok=s.page==='K04'?kValid(kScope(s)):kValid(s);
  if(ok&&svMine()){
   mem.k.noA=d.id==='gap';
   patch({},mem.k.noA?'已撤 A 确认，保留 B 和 A 下令':'已重取 A 反馈并重核两项','k-resolution');
  }
  return true;
 }
 if(name==='kQuery'||name==='kClear'){
  if(mem.lock&&s.page==='M01'&&kSame(s))patch({kQuery:name==='kClear'?'':String(new FormData(el).get('term')).trim()},'仅检索本轮题面');
  return true;
 }
 return false;
};

function kCanWrite(page,r,id){
 return lockPage(page)&&kCurrentTask(page)&&kInRound(s,r)&&!r.abandoned&&!r.revealed&&!r.answers[id]&&kSeat(s)===id&&(page==='K04'?id==='self':['a','b'].includes(id));
}
