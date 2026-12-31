// A single-machine teaching exercise. The seven sibling modules own all rulings.
(() => {
  'use strict'
  const {core:A,event:B,profile:C,planning:D,simulate:E,team:F,evaluation:G} = globalThis.WR
  const $ = id => document.getElementById(id)
  const esc = x => String(x ?? '').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c])
  const list = (xs,sep=' · ') => xs?.length ? xs.map(esc).join(sep) : '—'
  const join = (xs,fn) => (xs ?? []).map(fn).join('')
  const opt = (v,label,current) => `<option value="${esc(v)}"${v===current?' selected':''}>${esc(label)}</option>`
  const options = (pairs,current) => join(pairs,p=>Array.isArray(p)?opt(p[0],p[1],current):opt(p,p,current))
  const select = (id,pairs,current,label) => `<select id="${id}" aria-label="${esc(label)}">${options(pairs,current)}</select>`
  const button = (id,text,style='',disabled=false) => `<button type="button" id="${id}" class="${style}"${disabled?' disabled':''}>${esc(text)}</button>`
  const tick = (id,name,on=false,disabled=false) => `<label class="row"><input type="checkbox" id="${id}"${on?' checked':''}${disabled?' disabled':''}> ${esc(name)}</label>`
  const num = (id,name,value) => `<label>${esc(name)}<input type="number" id="${id}" min="0" step="1" value="${esc(value)}"></label>`
  const row = (key,value) => `<div class="row"><span class="muted">${esc(key)}</span><span>${value}</span></div>`
  const card = (title,body,id='') => `<section class="card"${id?' id="'+id+'"':''}><h3>${esc(title)}</h3>${body}</section>`
  const phaseNames = {pre:'赛前',mid:'中途',live:'局内',play:'局内',between:'局间',pending:'待判',post:'赛后',custom:'自订节点'}
  const statusNames = {ready:'可演练',pending:'待确认',ruling:'待裁定',ended:'已结束',conditional:'条件方案',conflict:'规则冲突',truncated:'探索未尽','no-full-series':'无法排满'}
  const actionNames = {protect:'保护',ban:'禁用',map:'选图',civ:'文明',report:'上报',confirm:'确认',undo:'撤销确认',correct:'改判',restart:'重开',resume:'续局'}
  const reasons = {UNEQUAL:'人数不等，违反等人数条款',TOO_MANY:'方数超过上限',INVALID:'格式错误',DUPLICATE:'名称或席位重复',CHOICE:'该项不可选',REVIEW:'待补',NODE:'节点待核',UNKNOWN:'路线证据不足',BLOCKED:'道路封闭',RISK:'到达跨线',LATE:'越过交接时限',WOOD:'木材不足',OVERLOAD:'负荷过高',ACK:'未确认',RETREAT:'已撤退',NO_SEATS:'未分席，先做方级计划',DENIED:'无权访问',SEALED:'已有密封行动',BASE:'起点不同',WAIT:'仍待各方提交',RECHECK:'须重新核验',WINDOW:'不在有效窗口',EXERCISE_ONLY:'仅作条件演练',NO_EXERCISE:'未核演练参数',TOTAL:'局号或比分与裁决不符'}
  const explain = code => reasons[code] ?? code
  const what = r => r?.errors?.map(e=>explain(e.code)+' · '+e.path).join(' / ') || r?.codes?.map(explain).join(' / ') || explain(r?.code ?? 'INVALID')
  const receiptNames = {none:'尚未发送',sent:'已发送',delivered:'已送达',received:'已收取',confirmed:'已确认',solo:'独立亲见'}
  const stages = [['plan','作战方案','逐席行动'],['draft','地图与文明','排位与禁选'],['sim','沙盘推演','多方演练'],['team','队内协作','报点与权限'],['result','局间与复盘','核对判决'],['return','原局与学习','逐层返回']]
  const storageKey = 'wr.013.r1.public-intake'
  let room, config, v, focus, seat, page, access, plan, decision, sim, check, lock, mode, records, freezes, group, anchorState, returnRevoked
  const practiceSelections=new Map()
  let windowSelection
  let branches, active, branchNo, comparing, noteTimer, lastFocus, sessionId, pickedNode, assumeSeats, profileDemo=false
  const parties = () => room.parties.map(p=>p.id)
  const side = (p=focus) => room.parties.find(t=>t.id===p)
  const local = () => access==='drill'
  const between = () => v.results!==null && v.node==='between'
  const allowed = () => local() && v.status!=='conflict' && (!between()||!!(review?.guide && review.next))
  const simFor = (p=focus) => ({...sim,ack:side(p).seats?.length===1?'solo':sim.ack})
  const currentMap = () => v.map || plan?.map
  function notify(msg) {
    clearTimeout(noteTimer)
    $('notice').textContent=msg
    $('notice').hidden=false
    noteTimer=setTimeout(()=>$('notice').hidden=true,4200)
  }
  function sheet(title,body,foot='',initial) {
    const dialog=$('sheet')
    if (!dialog.open) lastFocus=document.activeElement?.id
    dialog.innerHTML=`<div class="dialog-head"><h2 id="sheetTitle">${esc(title)}</h2>${button('close','关闭','ghost')}</div>
      <div class="dialog-body stack">${body}<p id="error" class="bad" role="alert" hidden></p>${body.includes('<select')?'<small>选框聚焦时，PageUp / PageDown 可逐项切换。</small>':''}</div>
      ${foot?'<div class="dialog-foot actions">'+foot+'</div>':''}`
    if (!dialog.open) dialog.showModal()
    $(initial||'close')?.focus()
  }
  function error(msg) {
    if (!$('sheet').open) return notify(msg)
    $('error').textContent=msg
    $('error').hidden=false
    $('error').scrollIntoView({block:'nearest'})
  }
  $('sheet').onclose=()=>{
    $('sheet').replaceChildren()
    if(lastFocus) $(lastFocus)?.focus({preventScroll:true})
  }
  function preset(kind) {
    const raw=kind==='custom'?null:B.sample(kind==='P02'?'tri':'asym')
    return {kind,format:raw?.format.text ?? '',parties:raw?.parties.map(p=>[p.id,...p.seats].join(' ')).join('\n')??'',
      state:raw?'首局待选图':'',phase:raw?'pre':'custom',atOpening:false,equal:false,max2:false,game:'',score:'',clock:''}
  }
  function editor(c=config) {
    sheet('三项录入',`<div class="row"><label for="preset">起点</label>${select('preset',[['P01','P01 · 非对称'],['P02','P02 · 三方独立'],['custom','空白自办赛']],c.kind,'起点')}</div>
      <label>01　赛制<textarea id="format" rows="3" placeholder="如，分组循环，末轮场地待裁">${esc(c.format)}</textarea></label>
      <div class="row">${tick('equal','要求等人数',c.equal)}${tick('max2','最多两方',c.max2)}</div>
      <label>02　参赛方<textarea id="parties" rows="3" placeholder="红队 小满 秋分&#10;蓝队 白露">${esc(c.parties)}</textarea></label>
      <small>每方一行，队名后可用空格分隔席位。未分席只写队名。</small>
      <label>03　当前状态 · 手录说明<textarea id="state" rows="2" placeholder="如，半决赛第 2 局，北路失视">${esc(c.state)}</textarea></label>
      ${c.kind!=='custom'?tick('atOpening','已改开赛备注，确认仍从首局零分开始',c.atOpening):''}
      <div class="row"><label for="phase">所处节点（按此项判定）</label>${select('phase',['pre','mid','live','between','custom'].map(k=>[k,phaseNames[k]]),c.phase,'所处节点')}</div>
      <details><summary>已知局号、用时与比分</summary><div class="grid">${num('game','局号',c.game)}${num('clock','局内毫秒',c.clock)}
      <label>按方填分，未知写 ?<input id="points" value="${esc(c.score)}" placeholder="1 0 ?"></label></div></details>
      <small>原样提交保留当前房间。只改人数或方数限制会沿用赛务并撤旧定稿，其余变更另开新房。手录状态默认作条件演练，示例只按报名顺序绑定合成身份。</small>`,
      button('open','进入战情室','primary'),'preset')
  }
  function build(c) {
    const lines=c.parties.trim().split(/\r?\n/).map(x=>x.trim()).filter(Boolean)
    const teams=lines.map(x=>{const [id,...seats]=x.split(/[\s，,、：:]+/);return seats.length?{id,seats}:{id}})
    if(!teams.length) throw Error('请填写参赛方，每方单列一行')
    if(!c.state.trim()) throw Error('请填写当前状态')
    const regular=c.kind!=='custom' && c.format===preset(c.kind).format && c.phase==='pre' &&
      (c.state===preset(c.kind).state || c.atOpening===true) &&
      !c.game && !c.score && !c.clock && teams.length===(c.kind==='P01'?2:3) && teams.every(t=>t.seats?.length)
    let raw
    if(regular) {
      raw=B.sample(c.kind==='P01'?'asym':'tri')
      raw.parties=teams
      const e=raw.format.event
      e.roster=teams.flatMap(t=>t.seats.map(seat=>({party:t.id,seat,player:'person-'+seat,bench:[]})))
      e.turns.forEach((t,i)=>t.party=teams[i].id)
      e.order[0].pick=teams[0].id
      raw.state.score=Object.fromEntries(teams.map(t=>[t.id,0]))
    } else {
      const state={node:c.phase==='custom'||c.phase==='pre'?c.state:phaseNames[c.phase]+' · '+c.state}
      if (c.game) state.game=Number(c.game)
      if (c.clock) state.gameMs=Number(c.clock)
      if (c.score) {
        const tokens=c.score.split(/[\s，,、：:]+/)
        if(tokens.length!==teams.length || tokens.some(x=>!/^([0-9]+|\?)$/.test(x))) throw Error('比分按方逐个填写非负整数，未知写 ?')
        state.score=Object.fromEntries(teams.flatMap((t,i)=>tokens[i]==='?'?[]:[[t.id,Number(tokens[i])]]))
      }
      raw={format:{text:c.format},parties:teams,state}
    }
    if (regular || c.equal) raw.format.equal=c.equal
    if (c.max2) raw.format.maxParties=2
    return raw
  }
  function enter() {
    const c={kind:$('preset').value,format:$('format').value,parties:$('parties').value,state:$('state').value,phase:$('phase').value,
      atOpening:$('atOpening')?.checked??false,equal:$('equal').checked,max2:$('max2').checked,game:$('game').value,clock:$('clock').value,score:$('points').value.trim()}
    try {
      if(Object.keys(c).every(k=>config[k]===c[k])) {
        lastFocus=null
        $('sheet').close()
        draw('focus')
        return
      }
      const raw=build(c)
      const revise=Object.keys(c).every(k=>['equal','max2'].includes(k)||config[k]===c[k]) &&
        (config.equal!==c.equal || config.max2!==c.max2)
      if (revise) raw.state=room.raw.state
      const next=revise?A.revise(room,raw,room.revision):A.open(raw)
      if(!next.ok) return error(what(next))
      lastFocus=null
      $('sheet').close()
      if(revise) {
        config=c
        accept(next,'修订章程')
        page='plan'
      } else fresh(next,c)
      draw('focus')
    } catch(e) {error(e.message)}
  }
  function remember(action) {
    const ruling=B.read(room)
    records.unshift({action,revision:room.revision,status:ruling.status,score:ruling.score,game:ruling.game,
      map:ruling.map,used:ruling.used,issues:ruling.issues,equal:room.format.equal,max:room.format.maxParties})
  }
  function persist() {
    try {
      localStorage.setItem(storageKey,JSON.stringify({config,log:room.raw.state.log??null,latest:room.raw.state,
        series:seriesId,closed:[...sharedGames],usedOpening,teamDenied:[...teamDenied]}))
      notify('已在本机保存三项输入与赛务，不保存演练、授权或首判凭据')
    } catch {notify('此浏览器未允许本机保存，当前房间仍可用')}
  }
  function load() {
    try {
      const saved=JSON.parse(localStorage.getItem(storageKey))
      if(!saved) return notify('本机没有已保存的输入')
      const raw=build(saved.config)
      if(raw.state.log) {
        const {game,node,gameMs,score}=saved.latest
        Object.assign(raw.state,{game,node,score,gameMs,log:saved.log})
      }
      const next=A.open(raw)
      if(!next.ok) return notify(what(next))
      fresh(next,saved.config,'本机冷重开',saved)
      draw('load')
      notify('已重开本机输入，练习与授权均已清空')
    } catch {notify('保存内容不可用，原房间未变')}
  }
  function clearBranches() { branches=[]; active=null; comparing=false; branchNo=0 }
  function fresh(r,c,action='录入',saved=null) {
    config=c; room=r; focus=parties()[0]; seat=side().seats?.[0]; page='plan'; access='drill'
    sessionId=String(Date.now()); mode='deep'; practiceSelections.clear(); lock=null; pickedNode='front'
    sim=E.sample(); freezes=new Map(); records=[]; group=null; anchorState=null; returnRevoked=false; assumeSeats=false; clearBranches()
    cleanMatch(saved)
    remember(action)
  }
  function accept(next,action,type='revision') {
    room=next; remember(action); clearBranches(); group=null; anchorState=null; lock=null
    const b=B.read(room)
    invalidateWindow()
    // An edit ends the preset's automatic grant. A genuine prior receipt survives.
    if(type==='revision') usedOpening=true
    if(type==='confirm' && b.node==='between' && b.game===2 && !usedOpening) {
      // The clean first passage alone carries the exercise's stated starter grant.
      usedOpening=true
      rememberClosure()
      const source=freezes.get(focus)
      if(local() && source?.key.start===b.results[0].start && !sharedGames.has(b.game) &&
        !paused && E.check(simFor()).ok &&
        !room.raw.state.log.some(a=>['restart','undo','correct'].includes(a.type))) {
        signed=windowKey(b)
        approved=signed
      }
    }
    if(b.node==='play' && local()) latestPlay=F.exercise(room)
    if(type==='civ' && b.game===1 && b.node==='play' && b.starts?.length===1) {
      // Close a saved pre-draft copy now, even before reporting the first result.
      // Only the current live passage keeps its one-time permission to confirm.
      rememberClosure()
      if(usedOpening || freezes.size || !local() || b.status!=='ready' ||
        room.state.gameMs!==0 || B.openingEligible?.(room)!==true) return
      for(const p of parties()) {
        const token=G.freeze(room,{party:p,sim:simFor(p)})
        if(token.ok) freezes.set(p,token)
      }
    }
  }
  function switchSide(id) {
    if(id===focus) return
    const keepScenario=between()
    invalidateWindow()
    focus=id; seat=side().seats?.[0]; lock=null; practiceSelections.clear(); clearBranches(); anchorState=null
    if(!keepScenario) {sim=E.sample(); pickedNode='front'}
    assumeSeats=false; draw('focus')
  }
  function compute() {
    v=B.read(room)
    check=E.check(simFor())
    review=local() && (between()||v.ended)?reviewWindow():null
    decision=!allowed()?null:between()?review.next:D.read(room,{party:focus,viewer:null,mode,sim:simFor(),lock})
    // Only a choice made in this window can override the order supplied by G.
    const selected=between()?windowSelection:(practiceSelections.get(v.game)??'relief')
    plan=decision?.plans?.find(p=>p.id===selected) ?? decision?.plans?.[0]
  }
  function points(score) {return parties().map(p=>esc(p)+' '+esc(score?.[p]??'?')).join('　')}
  function draw(target) {
    $('notice').hidden=true
    compute()
    const activeId=target||document.activeElement?.id
    $('top').innerHTML=`<div class="brand">战情室</div><div class="scoreboard" id="score">${join(parties(),(p,i)=>`<button type="button" data-team="${i}" class="side" aria-pressed="${focus===p}"><span>${esc(p)} 方</span><strong>${esc(v.score?.[p]??'?')}</strong></button>`)}</div>
      <div class="actions">${button('edit','编辑赛事','primary')}${button('save','保存')}${button('load','读取')}</div>`
    $('tabs').innerHTML=`${select('focus',parties().map(p=>[p,'聚焦 · '+p]),focus,'聚焦方')}
      ${select('access',[['drill','独立演练'],['live','模拟现场 · 禁指导']],access,'使用环境')}
      ${button('profile','各方画像','ghost',!local())}${button('history','修订记录','ghost')}${button('reset','复位','ghost')}`
    $('rail').innerHTML=join(stages,([key,name,note],i)=>`<button class="step" id="nav-${key}"${page===key?' aria-current="step"':''}${!local() && ['sim','return'].includes(key)?' disabled':''}><b>0${i+1}</b><span>${name}<small>${note}</small></span></button>`)
    const name=stages.find(s=>s[0]===page)[1]
    const openingNote=config.kind==='custom'||config.atOpening||config.state===preset(config.kind).state
    const enteredPhase=config.phase==='pre'?(openingNote?'赛前（手录待核）':'手录待核'):phaseNames[config.phase]
    const node=v.results===null?enteredPhase:phaseNames[v.node]
    const header=`<div class="panel-head"><div><small>${esc(config.kind==='custom'?'自办赛':config.kind)}　·　第 ${esc(v.game??'?')} 局　·　${esc(node??'自订节点')}</small>
      <h1 id="current" tabindex="-1">${name}　${v.status==='conflict'?esc(explain(v.issues[0].code)):esc(currentMap()??'图待定')}${!v.map && plan?.map?' · 假设':''}</h1></div><span class="chip">${local()?esc(statusNames[decision?.status??v.status]??'待核'):'模拟现场 · 禁指导'}</span></div>`
    const view=panels[page]()
    $('center').innerHTML=header+view[0]
    $('inspector').innerHTML=view[1]+facts()
    $('footer').innerHTML=`<span>帝国学院　/　离线合成演练</span><span>选框聚焦时可用 PageUp / PageDown 切换</span><span>修订 ${room.revision}　·　无实赛接入　·　不作真实续演</span>`
    const targetEl=activeId && $(activeId)
    if(targetEl) {
      targetEl.focus({preventScroll:true})
      if(target) targetEl.scrollIntoView({block:'nearest'})
    }
  }
  function facts() {
    const issues=v.issues??[]
    return card('赛情',`${row('录入说明',esc(config.state))}${row('已耗地图',v.used?list(v.used):'待核')}
      ${row('待定',issues.length?esc(issues.length)+' 项':'对手意图与路线')}
      ${issues.length?`<p class="warn">${join(issues.slice(0,2),x=>esc(explain(x.code))+' '+esc(x.path)+' ')}</p>`:''}
      <details><summary>原条款与依据</summary><p>${esc(config.format)}</p>
      <p>限定人数 ${room.format.equal?'相等':room.format.equal===false?'可不等':'未知'} · 方数上限 ${esc(room.format.maxParties??'未知')}</p>
      <p>手录节点 ${esc(phaseNames[config.phase])} · ${esc(config.state)}。赛务按生效日志折叠，地图与应答均为假设。</p>
      ${join(issues,x=>`<p>${esc(explain(x.code))} · ${esc(x.path)}</p>`)}</details>`,'facts')
  }
  const nodes={home:[18,67,'营地',0],front:[50,50,'渡口'],north:[78,28,'北岗',1],south:[79,78,'南营',2],ridge:[38,26,'林隘'],reserve:[60,75,'备用区']}
  const routeNames={main:'渡口直行',detour:'经备用区',blocked:'主路阻断',unknown:'路径未知'}
  const selectedTask=()=>plan?.tasks.find(x=>x.seat===seat)??plan?.tasks[0]
  // A role title alone does not imply a handoff. D may assign the same seat to local work.
  const linked=t=>plan?.id==='relief' && t?.execution!=='local-only' && ['前哨','后备','独立'].includes(t?.role)
  const routeApplies=()=>page==='sim'?!!side().seats || assumeSeats:linked(selectedTask())
  function mapPanel() {
    if(!allowed()) return card('当前范围',local()?(v.status==='conflict'?'请先处理冲突。原条款和已录裁决仍可查询。':'局间窗口关闭，暂无指导。'):'现场禁止指导。当前仅显示公开赛务和经许可的队内通信。')
    const t=selectedTask(), show=routeApplies()
    const marker=show?pickedNode:t?.seat?'home':null
    const detail=show?`<span>${page==='sim'?'独立接应试算':'接应路线'} · ${esc(routeNames[sim.route])}</span><span>${arrivalLabel(check)}</span>`:
      page==='sim'?'<span>未分席 · 请先指定演练假设</span>':
      !t?'<span>暂无行动安排</span>':`<span>${t.seat?'本区任务':'方级安排'} · ${esc(t.goal)}</span><span>${esc(t.path)}</span>`
    const path=sim.route==='detour'?'M18 67 L60 75 L50 50':'M18 67 L50 50'
    const route=show && sim.geometry && sim.route!=='unknown'?`<svg class="routes" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
      <path d="${path}" fill="none" stroke="#091719" stroke-width="1.4" opacity=".82"/>
      <path d="${path}" fill="none" stroke="${check.codes.includes('BLOCKED')?'#ff8c73':'#ffc976'}" stroke-width=".65" stroke-dasharray="1.15 .85" stroke-linecap="round"/></svg>`:''
    return `<div class="map" role="group" aria-label="假设地形，${show&&!between()?'选择节点布置演练':'仅查看地标'}">${route}${join(Object.entries(nodes),([key,[x,y,name,team]])=>
      key==='south'&&parties().length<3?'':`<button type="button" id="pin-${key}" class="pin ${marker===key?'active':''}" style="left:${x}%;top:${y}%"${team!=null?' data-team="'+team+'"':''}${show?' aria-pressed="'+(marker===key)+'"':''}><span>${name}</span></button>`)}</div>
      <div class="legend"><span>假设地形 · 无观测</span>${detail}</div>`
  }
  function arrivalLabel(r) {
    if(!r.arrival) return '中段未知或不通'
    const [early,late]=r.arrival
    if(early!==late) return timeText(early)+' ～ '+timeText(late)+' 抵达 · '+
      (r.codes.includes('RISK')?'跨线风险':r.slack<0?'全程逾期':'最晚仍可达')
    return timeText(late)+' 抵达 · '+(r.slack<0?'超 ':'余 ')+Math.abs(r.slack)/1000+' 秒'
  }
  function taskDetails(t) {
    const joint=linked(t)
    const moving=joint && t.role!=='前哨'
    const paired=joint && t.role!=='独立'
    const when=joint ? t.deadline==null?'待核':esc(t.deadline)+' ms' : '不适用'
    const cost=t.cost==null?(moving?'待核':'不适用'):esc(t.cost)
    const load=moving?esc(t.load??'待核'):'不适用'
    return row('路线',esc(routeNames[t.path]??t.path))+row('最迟起步',when)+
      row('通知',paired?(t.notify.length?list(t.notify):'待核'):'不适用')+
      row('接替',paired && t.role==='前哨'?esc(t.relief??'待核'):'不适用')+
      row('接应木材 / 负荷',cost+' / '+load)+`<p>${esc(t.stop)}</p><p>${esc(t.fallback)}</p>`
  }
  function tasks(p) {
    const t=selectedTask()
    return `<div class="row">${side().seats?select('seat',p.tasks.map(x=>[x.seat,x.seat+' · '+x.role]),t.seat,'查看席位'):'方级安排'}<span class="chip">${esc(t.civ??'文明待定')}</span></div>
      <h3>${esc(t.goal)}</h3><p>${esc(t.trigger)}</p>
      <p>${list(t.steps,' → ')}</p>
      <details><summary>起点、通知与停止</summary>${row('起点',esc(t.start))}${taskDetails(t)}</details>`
  }
  function plans() {
    if(!plan) return card('当前状态',local()?v.node==='between'&&!allowed()?'暂无局间指导':esc(statusNames[v.status]??what(decision)):'现场禁指导，练习方案已隐藏。')
    return card('备选方案',`<p class="muted">${plan.scope==='conditional'?'条件 · ':''}${roles(plan.roles)}${plan.roles.length?'':'方级安排'}</p><div class="stack">${join(decision.plans,p=>`<button class="plan" data-plan="${p.id}" id="plan-${p.id}" aria-pressed="${p===plan}"><strong>${esc(p.title)}</strong>　<small>${p.cost??'?'} 木 · 最坏损失 ${p.worst??'?'} 项</small></button>`)}</div>
      <p>${esc(plan.reason)}</p><details><summary>应答与最坏损失</summary>${reactions(plan.reactions)}</details>${join(decision.search.excluded,x=>`<p class="warn">${esc(x.id==='relief'?'接应前哨':'候选')}已排除 · ${list(x.codes.map(explain))}</p>`)}
      <div class="actions">${button('tree','决策树')}${button('rehearse',between()?'更正条件':linked(selectedTask())?'去推演':'另做接应试算','primary')}</div>`,'plans')
  }
  function planning() {
    const body=plan?`<div class="controls"><div class="stack" style="width:100%"><div class="row"><strong>逐席行动 · ${esc(focus)}</strong><span class="muted">${plan.scope==='conditional'?'条件方案':'练习假设'}</span></div>${tasks(plan)}</div></div>`:''
    return [mapPanel()+body,plans()]
  }
  function history() {
    sheet('修订记录与原判',`<p>从新到旧 · 仅本次会话。赛务日志随手动保存保留。</p>${join(records,r=>card('修订 '+r.revision+' · '+r.action,`<p>${esc(statusNames[r.status])}　${points(r.score)}　已耗 ${list(r.used)}</p>${join(r.issues,x=>esc(explain(x.code))+' '+esc(x.path)+' ')}<small>等人数 ${r.equal?'是':r.equal===false?'否':'待核'} · 方数上限 ${esc(r.max??'待核')}</small>`))}
      ${card('赛务日志',join(room.raw.state.log,a=>`<p>${esc(a.id)}　${esc(actionNames[a.type])} ${esc(a.party??a.winner)} ${esc(a.seat)} ${esc(a.value??a.target)}</p>`)||'暂无裁决')}`)
  }
  const panels={plan:planning}
  const actions={edit:()=>editor(),open:enter,close:()=>$('sheet').close(),save:persist,load,history,reset:()=>{start();notify('已复位至 P01，本机存档保留')}}
  document.addEventListener('click',e=>{
    const b=e.target.closest('button')
    if(!b||b.disabled) return
    if(b.classList.contains('side')) return switchSide(parties()[Number(b.dataset.team)])
    if(b.dataset.plan) {
      if(!decision?.plans?.some(p=>p.id===b.dataset.plan)) return
      if(between()) windowSelection=b.dataset.plan
      else practiceSelections.set(v.game,b.dataset.plan)
      draw();return
    }
    if(b.id.startsWith('nav-') && panels[b.id.slice(4)]) {
      page=b.id.slice(4); draw('current'); $('current').scrollIntoView({block:'nearest'});return
    }
    if(b.id.startsWith('pin-')) {
      if(between()||!routeApplies()) return notify(nodes[b.id.slice(4)][2]+' · 仅查看地标，未改动演练路线')
      pickedNode=b.id.slice(4)
      if(['home','front','reserve'].includes(pickedNode)) sim.route=pickedNode==='reserve'?'detour':'main'
      draw();notify(nodes[pickedNode][2]+(['home','front','reserve'].includes(pickedNode)?' · '+routeNames[sim.route]:' · 地形标记，无观测与通行数据'));return
    }
    if(b.dataset.level!==undefined) return tree(Number(b.dataset.level))
    actions[b.id]?.(b)
  })
  const changes={preset:t=>editor(preset(t.value)),focus:t=>switchSide(t.value),seat:t=>{seat=t.value;draw()},
    access:t=>{invalidateWindow();access=t.value;page='plan';clearBranches();group=null;anchorState=null;lock=null;draw()}}
  document.addEventListener('change',e=>changes[e.target.id]?.(e.target))
  document.addEventListener('keydown',e=>{
    const t=e.target
    if(!(t instanceof HTMLSelectElement) || t.disabled || !['PageDown','PageUp'].includes(e.key) ||
      e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return
    e.preventDefault()
    const n=t.selectedIndex+(e.key==='PageDown'?1:-1)
    if(!t.options[n] || t.options[n].disabled) return
    t.selectedIndex=n
    t.dispatchEvent(new Event('change',{bubbles:true}))
  })
  document.addEventListener('input',e=>{if(e.target.id==='state' && $('atOpening')) $('atOpening').checked=false})


  function timeText(ms) {
    const absolute=Math.abs(ms), pad=x=>String(x).padStart(2,'0')
    return pad(Math.floor(absolute/60000))+':'+pad(Math.floor(absolute/1000)%60)+(absolute%1000?'.'+String(absolute%1000).padStart(3,'0'):'')
  }
  function phaseActions(xs) {
    return join(xs,a=>`<p>${esc(a.party)} ${esc(a.seat)}　${esc(actionNames[a.type])}　${esc(a.value)}</p>`)
  }
  function picks(xs) {return list(xs?.map(x=>x.seat+' / '+x.civ))}
  function roles(xs) {return list(xs?.map(x=>x.seat+' '+x.role))}
  function reactions(xs) {
    return join(xs,x=>card(x.name,`<p>${esc(x.signal)} → ${esc(x.action)}</p>${row('损失',list(x.lost))}`)) || '尚未探索'
  }
  function tree(depth=0) {
    if(!plan || !allowed()) return
    const levels=Array.from({length:8},(_,i)=>D.tree(decision,plan.id,i))
    const n=levels[depth], t=n.data
    const detail=[
      ()=>esc(t.goal)+' · '+esc(t.party),
      ()=>`第 ${esc(t.game??'?')} 局　${points(t.score)}${row('已耗',list(t.used))}`,
      ()=>row('本局假设',esc(t.map??'待定'))+phaseActions(t.actions)+row('图池后续',list(t.after)),
      ()=>row('拟选',picks(t.picks))+phaseActions(t.actions)+join(t.after,r=>row(r.party+' 后续',list(r.pool))),
      ()=>`<h3>${esc(t.title)}</h3><p>${esc(t.reason)}</p>${row('职责',roles(t.roles))}${row('木材代价',esc(t.cost??'?'))}${row('最坏损失项数',esc(t.worst??'?'))}`,
      ()=>join(t.phases,(x,i)=>row('0'+(i+1),esc(x))),
      ()=>reactions(t.reactions),
      ()=>join(t.tasks,x=>card((x.seat??focus)+' · '+x.role,`<p>${esc(x.goal)} · ${esc(x.start)}</p><p>${esc(x.trigger)}</p><p>${list(x.steps,' → ')}</p>${taskDetails(x)}`))
    ][depth]()
    const buttons=join(levels,x=>`<button id="level-${x.depth}" data-level="${x.depth}" aria-pressed="${depth===x.depth}">D${x.depth} ${esc(x.label)}</button>`)
    sheet('决策树 · '+plan.title,`<div class="row">${buttons}</div>
      ${card('D'+depth+' · '+n.label,detail,'levelDetail')}
      <p>探索 ${decision.search.nodes} 个禁选节点 · 未探首手 ${list(n.open)} · 未探应答 ${list(n.untested)}</p>
      <small>${list(n.deeper)}　${esc(plan.undo)}</small>
      ${between()?'<small>局间只读 · 当前定稿</small>':`<div class="row">${select('mode',[['quick','快速'],['standard','标准'],['deep','深入']],mode,'探索预算')}
      ${side().seats?.length>1?select('lock',[['','不锁定'],...side().seats.map(s=>[s,'前哨 · '+s])],lock?.plan===plan.id?lock.seat:'','锁定本方案前哨'):''}</div>`}`,
      between()?'':button('applyPlan','重算','primary'),'level-'+depth)
  }
  function profile(demo=false,id=focus) {
    if(!local()) return
    profileDemo=demo
    const src=demo?A.open(C.sample()):room
    const out=C.read(src,demo?'A1':null)
    const item=out.parties.find(x=>x.id===id)??out.parties[0]
    function stat(x) {
      const m=x.match
      return `<div><strong>${esc(x.seat??'团队')} ${esc(x.name)}</strong>
        ${m.eligible?`<p>自选北口 ${m.chosen}/${m.known} · 机会 ${m.eligible} · 按时 ${m.execution.rate?.join('/')??'缺测'}</p>
        <small>${m.series} 个系列 · ${m.starts} 次开局 · 反证 ${list(m.counter)}</small>
        <details><summary>分母与来源</summary>导入 ${m.imports} · 去重 ${m.duplicates} · 排除 ${m.excluded.length}
        <p>缺测两端 ${m.bounds?m.bounds.low.join('/')+' ～ '+m.bounds.high.join('/'):'待核'}</p>
        <p>${list(m.sources.flatMap(s=>s.refs.map(r=>r.source)))}</p></details>`:'<p class="muted">无可比机会，身份、来源或截点缺证。</p>'}</div>`
    }
    sheet(demo?'独立画像练习 · P04':'各方画像',`<div class="row">
      ${select('profileSide',out.parties.map(x=>x.id),item.id,'画像方')}
      ${button('toggleDemo',demo?'返回当前房':'打开合成样本')}</div>
      <p>${demo?'独立合成档案 · A1 视角 · 无资料写回本房':'仅公开资料 · 不推断未观察的战术'}</p>
      <div class="grid">${join(['current','history'],k=>{
        const label=k==='current'?'当届':'历史', g=item[k]
        return card(label+' · 团队',stat(g.team))+card(label+' · 个人',join(g.players,stat)||'尚未分席')
      })}</div>
      <details><summary>双向对位</summary>${join(out.matchups.filter(m=>[m.from,m.to].includes(item.id)),m=>card(m.from+' → '+m.to,stat(m.current.team)+join(m.current.players,stat)))||'尚无对位资料'}</details>`,'','profileSide')
  }
  function applyEvent(action) {
    const id='op-'+(room.raw.state.log.length+1)
    const next=B.apply(room,{id,...action})
    if(!next.ok) {notify(what(next));return false}
    accept(next,actionNames[action.type]+(action.value?' '+action.value:'')+(action.winner?' '+action.winner:''),action.type)
    return true
  }
  function submitPick() {
    const {type,party,seat}=v.right
    if(applyEvent({type,party,seat,value:$('choice').value})) draw(B.read(room).right?'choice':'goResult')
  }
  function autoPick() {
    const bp=B.script(room)
    for(const a of bp) if(!applyEvent(a)) break
    draw('goResult')
  }
  function draftPanel() {
    const r=v.right, records=room.raw.state.log?.filter(a=>['protect','ban','map','civ'].includes(a.type))??[]
    const cardOne=card('报名顺序',join(room.parties,(p,i)=>row('0'+(i+1)+'　'+p.id,p.seats?list(p.seats):'待分席')))
    const actions=r?`<div class="row">${select('choice',r.choices,r.type==='ban'?r.choices.at(-1):r.choices[0],'合法下一手')}
      ${button('pick','确定本手','primary',!r.choices.length)}${allowed()?button('auto','按示例补齐','',!B.script(room).length):''}</div>
      <small>只列当前合法项。补齐按权利顺序执行，不代填赛果。</small>`:
      `<p>${v.results===null?'条款或进度缺证，暂无自动选权。':v.ended?'系列已结束。':'当前无待选手次。'}</p>${button('goResult','查看局间与复盘','primary')}`
    const title=r?[r.party,r.seat,actionNames[r.type]].filter(Boolean).join(' · '):'当前选权'
    return [cardOne+card(title,actions)+card('公开禁选记录',phaseActions(records)||'尚无选项落定'),
      card('本局池',row('保护',list(v.protected))+row('禁用',list(v.banned))+row('可用',list(v.available))+row('已定',esc(v.map??'待定'))+row('文明',picks(v.picks)))+
      (allowed() && decision.choices?.length?card('后续假设',join(decision.choices,x=>`<details><summary>${esc(x.value??'当前')} → ${esc(x.map)}</summary><p>${picks(x.picks)}</p><small>${esc(x.condition)}</small></details>`)):'')]
  }
  function go(key,target='current') {
    page=key;draw(target);$(target)?.scrollIntoView({block:'nearest'})
  }
  Object.assign(actions,{tree:()=>tree(),profile:()=>profile(),toggleDemo:()=>profile(!profileDemo),pick:submitPick,auto:autoPick,
    rehearse:()=>go('sim'),goResult:()=>go('result'),goDraft:()=>go('draft'),
    goPlan:()=>{if(between() && allowed() && plan) go('plan')},
    applyPlan:()=>{mode=$('mode').value;lock=$('lock')?.value?{seat:$('lock').value,plan:plan.id,role:'前哨'}:null;$('sheet').close();draw('tree')}})
  changes.profileSide=t=>profile(profileDemo,t.value)
  panels.draft=draftPanel



  // S1/S2 edit a proposal. S3 snapshots are isolated from further edits and from B.
  const moves={hold:'留守',support:'接应',switch:'换线',rush:'抢先',delay:'拖延',feint:'佯动',withdraw:'撤退',refuse:'拒战',claim:'转占备用区',ai:'模拟对手'}
  const effects={...moves,handoff:'完成交接',retain:'未出发',restore:'停止追随，恢复原岗',occupy:'占用备用区'}
  const pathLabel=x=>x==='home'?'退回本区':'备用区'
  function inputPlan() {
    const q={...sim}
    for(const [key,id] of [['wood','wood'],['load','loadValue'],['depart','start']]) {
      const el=$(id)
      if(!el.value || !el.checkValidity() || !Number.isSafeInteger(el.valueAsNumber)) {
        el.focus();notify('请填写有效的非负整数');return false
      }
      q[key]=el.valueAsNumber
    }
    Object.assign(q,{route:$('route').value,geometry:$('geometry').checked,
      costs:$('double').checked?[80,80]:[80],travel:$('range').checked?[17000,19000]:[18000,18000],
      third:!!$('third')?.checked,retreat:$('retreat').checked})
    if(!$('ack').disabled) q.ack=$('ack').checked?308000:null
    const test=E.check(q)
    if(test.path){notify(what(test));return false}
    sim=q;return true
  }
  function resultCheck() {
    const r=check
    const details=`${row('到达 / ms',list(r.arrival,' ～ '))}${row('最迟起步 / ms',esc(r.latest??'未知'))}
      ${row('余量',esc(r.slack??'未知')+(r.slack!=null?' ms':''))}${row('木材余量',esc(r.remaining))}${row('木材缺口',esc(r.shortage))}
      ${row('超量',esc(r.overload))}${row('接报',esc(receiptNames[r.stage]))}${row('退路',pathLabel(r.fallback))}
      <small>练习时钟 · 交接 ≤ 330000 ms。核对通过才可确认接应。</small>`
    return card('约束核对',`<strong class="${r.ok?'ok':'bad'}">${r.ok?'可接应':list(r.codes.map(explain))}</strong>
      ${details}${!r.ok?'<p>未确认支出，保持原岗。</p>':''}`,'checkResult')
  }
  function scenario() {
    const solo=side().seats?.length===1
    return card(between()?'局间 · 更正输入':'S2 · 接应条件',`<div class="grid">${num('wood','木材 · 每笔 80',sim.wood)}${num('loadValue','操作负荷 · 上限 60',sim.load)}${num('start','起步 / ms',sim.depart)}
      <label>路线${select('route',Object.entries(routeNames),sim.route,'路线')}</label></div>
      <div class="grid">${tick('ack',solo?'独立席 · 亲见假设':'已确认 · 308000 ms',solo||sim.ack!==null,solo)}
      ${tick('geometry','有几何证据',sim.geometry)}${tick('range','行程 17 ～ 19 秒',sim.travel[0]!==18000)}
      ${tick('double','同支再支出 80 木',sim.costs.length===2)}${tick('retreat','已见撤退',sim.retreat)}
      ${parties().length>=3?tick('third','第三方已占备用区',sim.third):''}</div>
      <div class="actions">${button('defaultSim','还原条件')}${button('check',between()?'应用更正':'核对条件','primary')}</div>
      <small>${between()?'应用或还原后撤销旧定稿和许可，请重新核准。本页只更正输入。':'先核对再看新值。S1 点营地或渡口走主路，点备用区改走支路。手动落点均为假设。'}</small>`)
  }
  const selected=()=>branches.find(x=>x.id===active)
  function branchSummary(b) {
    const view=E.seatView(b,focus)
    if(!view.ok) return '无权查看'
    const prev=view.history.at(-1)
    return `<div class="row"><strong>${esc(b.id)}</strong><span>本方余木 ${view.available}</span></div>
      <p>起步 ${b.scenario.plan.depart} ms · ${esc(routeNames[b.scenario.plan.route])} · 负荷 ${b.scenario.plan.load}</p>
      ${prev?`<small>第 ${prev.round} 轮揭晓</small><p>${list(prev.revealed.map(x=>x.party+' '+moves[x.move]))}</p>
       <p>${esc(effects[prev.own.duty])} · ${pathLabel(prev.own.fallback)}</p>
       ${prev.own.check?.codes.length?list(prev.own.check.codes.map(explain)):''}`:'待统一推进'}`
  }
  function comparePanel() {
    const a=branches.find(b=>b.id!==active),b=selected()
    if(!a||!b||!comparing) return ''
    const diff=E.compare(a,b)
    const label=!diff.ok?'不能比较 · '+what(diff):diff.first===null?'尚无差异':diff.first===0?'首差 · 起始条件':'首差 · 第 '+diff.first+' 轮'
    return card('同起点比较',`<strong>${esc(label)}</strong>${diff.ok?join([a,b],x=>card(x.id+' · '+focus+' 方',branchSummary(x))):''}`,'comparison')
  }
  function branchesPanel() {
    const b=selected()
    const partiesMissing=parties().length<2
    const canFork=!partiesMissing && branches.length<2 && !b?.pending.length
    const nav=`<div class="row">${button('fork','新建分支','primary',!canFork)}${b?select('branch',branches.map(x=>x.id),active,'查看分支'):''}
      ${button('compare','比较','',branches.length!==2 || branches.some(x=>x.pending.length || !x.history.length))}
      ${button('undo','撤回本支','danger',!b)}</div>`
    let control=partiesMissing?'等待另一方配对。':'各方依次在本机提交，密封后统一揭晓。仅模拟流程，无真实身份隔离。'
    if(b) {
      const current=b.root.parties[b.pending.length], view=current && E.seatView(b,current)
      const preview=current?`<p>轮到 <strong>${esc(current)} 方</strong>　·　第 ${view.round} 轮</p>
        <div class="row">${select('move',[...view.actions,'ai'].map(k=>[k,moves[k]]),current===focus?'support':'ai','本方行动')}${button('seal','密封本方行动','primary')}</div>`:'<p>提交齐备，等待统一揭晓。</p>'
      control=`${preview}<div class="actions">${button('advance','推进一轮','primary',!!current)}</div>
        <small>同机轮流操作，未揭晓前仅显示交棒提示。模拟对手依可见历史应答。</small>
        ${b.pending.length?'':branchSummary(b)}`
    }
    return card('S3 · 多方密封',nav+control,'branches')+comparePanel()
  }
  function runPanel() {
    if(local() && between()) return [scenario(),card('局间核准','<p>只查看当前已核准的方案。首次共享后同局不再开窗。</p>'+button('goResult','回局间核准'))]
    if(!allowed()) return [mapPanel(),'']
    const mark=!side().seats?card('未分席 · 仅作独立假设',tick('assumeSeats','假设已有前哨、后备两席，仅试算，不写回本房',assumeSeats)):''
    if(mark && !assumeSeats) return [mapPanel()+mark,card('接应待核','当前无具名席位。方级计划仍可查看，接应须先设练习条件。')]
    return [mapPanel()+mark+scenario()+branchesPanel(),resultCheck()+card('起点',`<p>${esc(focus)} 方　·　修订 ${room.revision}</p>
      <p>各方独立木材，分支冻结练习条件。换方或赛事修订清空分支。同行程复用请新建同起点。</p>
      <small>局内 300000 ms 为独立练习起点，未读取实局状态。</small>`)]
  }
  function fork() {
    if(!inputPlan()) return
    const ps=[focus,...parties().filter(x=>x!==focus)]
    const base=E.base(ps)
    base.revision=room.revision
    base.origin=JSON.stringify([sessionId,v.game,v.starts?.at(-1)?.id??null])
    base.parent=JSON.stringify([room.revision,focus,v.map,room.state.cut,'300000'])
    base.accounts[0].amount=sim.wood
    const b=E.fork(base,'分支 '+(branchNo+1),{plan:simFor(),ops:[]})
    if(!b.ok) {draw('fork');return notify(what(b)+' · 练习起步不早于 300000 ms')}
    branchNo++;branches.push(b);active=b.id;comparing=false;draw('move')
    $('move').scrollIntoView({block:'nearest'})
  }
  function sealOrAdvance(next) {
    const b=selected(), who=b.root.parties[b.pending.length]
    const updated=next?E.advance(b):E.seal(b,who,$('move').value,b.round)
    if(!updated.ok) return notify(what(updated))
    branches[branches.indexOf(b)]=updated; comparing=false
    draw(next?(branches.length===2?'compare':'fork'):updated.pending.length===b.root.parties.length?'advance':'move')
  }
  function focusResult(id) {
    const el=$(id)
    if(!el) return
    el.tabIndex=-1
    el.focus({preventScroll:true})
    el.scrollIntoView({block:'center'})
  }
  function applyConditions(reset) {
    if(!reset && !inputPlan()) return
    if(reset) sim=E.sample()
    if(between()) {
      invalidateWindow(); clearBranches(); draw('goResult')
      notify('已更新输入，请回局间重新核准')
    } else {
      draw()
      if(!reset) focusResult('checkResult')
    }
  }
  Object.assign(actions,{check:()=>applyConditions(false),defaultSim:()=>applyConditions(true),fork,seal:()=>sealOrAdvance(false),advance:()=>sealOrAdvance(true),
    compare:()=>{comparing=true;draw();focusResult('comparison')},
    undo:()=>{
      const b=E.undo(selected())
      if(!b.ok) return notify(what(b))
      branches=branches.filter(x=>x.id!==b.id);active=branches.at(-1)?.id;comparing=false
      draw('fork');notify('已撤回 '+b.id+'，赛务与其他分支未改')
    }})
  changes.branch=t=>{active=t.value;comparing=false;draw()}
  changes.assumeSeats=t=>{assumeSeats=t.checked;clearBranches();draw('assumeSeats')}
  panels.sim=runPanel



  // Match results: only B can change the score. A G receipt is never fabricated on reload.
  let latestPlay, review, seriesId, legacySave, sharedGames, usedOpening, paused, signed, approved, archiveApproved
  // A closure is a fact about the destination slot, even after a ruling is replaced.
  // Positive host assertions belong to exactly one live revision and are never stored.
  function invalidateWindow() {
    signed=null; approved=null; archiveApproved=null; windowSelection=null
  }
  function cleanMatch(saved) {
    latestPlay=null; paused=false; invalidateWindow()
    seriesId=typeof saved?.series==='string'?saved.series:sessionId
    legacySave=saved && typeof saved.series!=='string'?JSON.stringify(saved):null
    teamDenied=new Set(Array.isArray(saved?.teamDenied)?saved.teamDenied:[])
    sharedGames=new Set(Array.isArray(saved?.closed)?saved.closed.filter(n=>Number.isSafeInteger(n)&&n>1):[])
    usedOpening=!!saved?.usedOpening || !!saved?.log?.length
    // Legacy mid-series imports have no record of whether the current window was spent.
    if(saved?.log?.length && !Array.isArray(saved.closed)) sharedGames.add(Math.max(2,room.state.game??2))
  }
  function rememberClosure(opening=true) {
    try {
      const prior=JSON.parse(localStorage.getItem(storageKey))
      if(prior?.series!==seriesId && (!legacySave || JSON.stringify(prior)!==legacySave)) return
      prior.series=seriesId
      prior.closed=[...new Set([...(prior.closed??[]),...sharedGames])]
      if(opening) prior.usedOpening=true
      prior.teamDenied=[...teamDenied]
      localStorage.setItem(storageKey,JSON.stringify(prior))
    } catch {notify('本机关闭记录未写入，本次会话仍保持关闭')}
  }
  function windowKey(b=v) {
    return JSON.stringify([seriesId,room.revision,b.game,b.map,b.results?.map(x=>x.confirmation),
      b.lineup,b.picks,focus,simFor()])
  }
  function policy() {
    const key=windowKey(), shared=sharedGames.has(v.game)
    return {between:between(),paused,shared,finalized:signed===key,authorized:approved===key}
  }
  function canFinalize() {
    return local() && between() && !paused && !sharedGames.has(v.game) && check.ok &&
      F.guide(v,{authorized:true,between:true,finalized:true,shared:false,paused:false})
  }
  const archiveKey=()=>JSON.stringify([seriesId,room.revision,focus,seat,'post'])
  function reviewWindow() {
    if(!local()) return null
    const opts={first:freezes.get(focus),party:focus,sim:simFor(),coach:policy()}
    if(v.ended && latestPlay?.ok && seat && archiveApproved===archiveKey()) {
      const state=structuredClone(latestPlay)
      state.phase='post'
      state.items.push({...state.items[0],ref:'g-review',kind:'lesson',party:focus,body:'复看开局'})
      opts.archive={state,ticket:F.ticket(state,seat)}
    }
    return G.read(room,opts)
  }
  function permissions() {
    if(!local() || !(between()||v.ended)) return ''
    if(v.ended) return card('独立复看许可',
      tick('authorized','允许本席复看',archiveApproved===archiveKey(),!latestPlay?.ok||!freezes.has(focus))+
      '<small>仅复看获准首判，不生成下局卡。</small>','windowStatus')
    const w=policy(), ready=canFinalize()
    const hint=w.shared?'本局已共享，不再开放。':w.paused?'暂停中，解除后须重新核准。':
      !ready?'请核对输入及有效赛务。':!w.finalized?'先确认本次下局定稿，再单独授权。':
      !w.authorized?'请核对本次授权。':'未取得可用定稿。'
    return card('合成许可 · 第 '+v.game+' 局',`
      <p>${review?.guide?'当前窗口开放':'窗口关闭 · '+hint}</p>
      ${tick('finalized','下局已定稿',w.finalized,!ready)}
      ${tick('authorized','允许局间指导',w.authorized,!ready||!w.finalized)}
      ${tick('paused','仅暂停',paused,w.shared)}
      ${tick('shared','已开启首次共享',w.shared,w.shared)}
      <small>原序首局首次确认采用合成开窗假设。首次共享后，同局改判和重开均不再开窗。</small>`,'windowStatus')
  }
  function updatePermission(t) {
    if(!local()) return
    if(v.ended && t.id==='authorized') {
      archiveApproved=t.checked?archiveKey():null
      draw('authorized');return
    }
    if(!between() || sharedGames.has(v.game)) return
    const enabled=canFinalize()
    if(t.id==='shared' && t.checked) {
      sharedGames.add(v.game); usedOpening=true; rememberClosure(); invalidateWindow()
    } else if(t.id==='paused') {
      paused=t.checked; invalidateWindow()
    } else if(t.id==='finalized') {
      invalidateWindow()
      if(t.checked && enabled) signed=windowKey()
    } else if(t.id==='authorized') {
      if(t.checked && enabled && signed===windowKey()) approved=signed
      else invalidateWindow()
    }
    clearBranches()
    draw(t.id==='shared'?'current':t.id==='authorized' && !approved?'finalized':t.id)
  }
  function resultPanel() {
    const scored=v.results??[], last=scored.at(-1), start=v.starts?.at(-1)?.id
    const g=review, pending=v.report, canReport=!!start && !pending && !v.ended
    const commands=v.results===null?'缺少可重放的裁决链，不能由比分倒推确认。':`
      <div class="row">${select('winner',parties(),pending?.winner??parties()[0],'获胜方')}
        ${button('report','上报胜方','primary',!canReport)}
        ${button('confirm','确认赛果','primary',v.status!=='pending')}
        ${button('retract','撤销确认','danger',!last)}</div>
      <p>${pending?'待判 · '+esc(pending.winner)+' 方，确认前不计分':v.ended?(v.winner?'系列结束 · '+esc(v.winner)+' 方胜':'同分待裁'):v.right?'请完成本局禁选后上报。':'已开局，等待本局结果。'}</p>
      <div class="actions">${v.right?button('goDraft','继续禁选','primary'):''}
      ${button('amend','按所选方改判上局','',!last)}${button('restart','本局重赛','',!start||v.ended)}</div>`
    const history=card('已确认',join(scored,s=>row('第 '+s.slot+' 局 · '+s.map,esc(s.winner)+' 方胜 · '+esc(s.confirmation)))||'尚无生效结果')
    let next=''
    if(g?.guide && g.next && plan) {
      const t=selectedTask()
      next=card('局间重排 · '+v.map,`<strong>${esc(plan.title)}</strong>　<small>演练示例 · 仅展示一项</small>
        <p>${roles(plan.roles)}</p><div id="nextFallback">${row('退路 · '+[t.seat,t.role].filter(Boolean).join(' '),esc(t.fallback))}</div>
        ${button('goPlan','看逐席行动','primary')}`,'nextPlan')
    }
    const first=g?.first?.plans.find(x=>x.id==='relief')??g?.first?.plans[0]
    const opening=first?card('首局零时 · 已冻结',`<p>${esc(first.map)}　${esc(first.title)}</p><p>${roles(first.roles)}</p>
      <small>${g.firstActive?'对应当前有效开局':'原开局已失效'} · 不随后续改判重写。</small>`,'firstPlan'):
      local()?card('首局记录','待有效窗口与可核的原始凭据，不能事后补写。'):''
    return [card('第 '+(v.game??'?')+' 局 · '+(v.map??(v.ended?'终局':'图待定')),commands,'outcome')+
      next+history+(local()?card('赛后学习','<p>独立合成题，核对实收、采用与实际动作。</p>'+button('lesson','打开复盘练习')):''),
      permissions()+opening]
  }
  function outcome(type) {
    const action={type}
    if(['report','correct'].includes(type)) action.winner=$('winner').value
    if(type==='report'||type==='restart') action.target=v.starts.at(-1).id
    if(type==='confirm') action.target=v.report.id
    if(type==='undo'||type==='correct') action.target=v.results.at(-1).confirmation
    if(!applyEvent(action)) return
    draw(type==='report'?'confirm':'current')
  }
  function lesson(choice='adopt',late=true) {
    if(!local()) return
    const q=G.sample()
    q.choice=choice
    if(!late) q.observed[1].at=330000
    const r=G.review(q)
    sheet('复盘练习 · P10',`<small>独立合成题 · 甲二 · 不用于本场归因</small>
      <div class="row">${select('adoption',[['adopt','采用'],['reject','否决'],['miss','遗漏']],choice,'当时选择')}
      ${tick('late','交接晚 1 秒',late)}</div>
      ${r.ok?`<p>建议与实际均为接应 · ${r.receipt.confirmed?'已收且确认':'收取待核'}</p>
      ${join(r.stages,s=>row(s.phase,'累计 '+s.spent+' 木 · '+s.observed.at+' / '+s.claim.by+' ms'))}
      <p>首差 ${esc(r.firstDifference??'无可归因差异')} · ${list(r.attribution)}</p>
      ${card(r.lesson.question,list(r.lesson.checks)+'<p>'+esc(r.lesson.transfer)+'</p>')}`:esc(what(r))}`,button('learn','进入学习路径','primary'),'adoption')
  }
  Object.assign(actions,{report:()=>outcome('report'),confirm:()=>outcome('confirm'),retract:()=>outcome('undo'),
    amend:()=>outcome('correct'),restart:()=>outcome('restart'),lesson:()=>lesson(),
    learn:()=>{lastFocus=null;$('sheet').close();go('return')}})
  for(const id of ['authorized','paused','shared','finalized']) changes[id]=updatePermission
  changes.adoption=changes.late=()=>lesson($('adoption').value,$('late').checked)
  panels.result=resultPanel



  // F keeps service-time collection separate from E's game clock.
  let sender, recipient, messageNo, teamGranted=false, teamDenied, groupNo=0
  const teamKey=id=>JSON.stringify([access,id])
  // The host keeps references only. Each ordered pair has its own browsing position.
  const signals=new Map()
  const direction=()=>JSON.stringify([sender,recipient])
  const selectedSignal=()=>signals.get(direction())?.current
  function applyTeamRights(head) {
    // F rechecks both endpoint tickets, phase and every applicable channel epoch.
    const next=head.ok?F.resume(head):head
    if(!next.ok) {notify(what(next));return false}
    const valid=new Set(next.messages.filter(m=>m.active).map(m=>m.ref))
    for(const [key,route] of signals) {
      route.issues=route.issues.filter(issue=>valid.has(issue.ref))
      if(!route.issues.length) signals.delete(key)
      else if(!route.issues.includes(route.current)) route.current=route.issues.at(-1)
    }
    group=next
    return true
  }
  function advanceService(earliest=group.clock.ms) {
    const next=structuredClone(group), ms=Math.max(earliest,group.clock.ms)
    next.clock={ms,seq:ms===group.clock.ms?group.clock.seq+1:1}
    return next
  }
  function prepareGroup() {
    if(group) return
    // New communication scope on every rebuild. Only revocations survive it.
    group=F.exercise(room,JSON.stringify([seriesId,sessionId,access,++groupNo]),room.revision)
    sender=recipient=null;signals.clear();messageNo=0;teamGranted=false
    if(!group.ok) return
    if(!local()) group.phase='play'
    for(const {seat:id} of group.lineup) if(teamDenied.has(teamKey(id))) {
      group=F.revoke(group,id)
      if(!group.ok) return
    }
    sender=group.lineup[0].seat;recipient=group.lineup[1]?.seat
  }
  function teamPanel() {
    prepareGroup()
    const exercise=local()?card('时序练习','独立 P08 · 延迟观察和同刻收取'+button('p08','打开时序练习')):''
    if(!group.ok || !recipient || !local() && v.node!=='play')
      return [card('报点暂不可用','当前缺少有效对局、具名接收席或开放阶段。'),exercise]
    const seats=group.lineup.map(x=>[x.seat,x.party+' 方 · '+x.seat])
    const src=F.ticket(group,sender), dst=F.ticket(group,recipient)
    const send=F.canSend(group,src,dst), inbox=F.view(group,dst)
    const route=send?signals.get(direction()):null, delivery=route?.current
    const seen=inbox.ok && delivery?inbox.inbox.find(x=>x.ref===delivery.ref):null
    const pick=route?.issues.length>1?select('signal',route.issues.map((m,i)=>[String(i+1),'本方向第 '+(i+1)+' 条']),
      String(route.issues.indexOf(delivery)+1),'发送席选择已发报点'):''
    const retry=delivery?`<div class="row">${pick}${button('retrySignal','按原文重试')}</div>
      <small>发送席重试须填写原文。点“发送报点”会另发一条。</small>`:''
    const stamp=t=>t.ms+' / '+t.seq
    const received=card('接收席 · '+recipient,`<p>${!inbox.ok?'访问受限':!seen?'暂无可见报点':esc(receiptNames[seen.stage])}</p>
      ${seen?.body?'<p>'+esc(seen.body)+'</p>':''}
      ${seen?.received?'<small id="receiptTime">实收 '+stamp(seen.received)+(seen.confirmed?' · 确认 '+stamp(seen.confirmed):'')+'（服务毫秒 / 序号）</small>':''}
      <div class="actions">${button('deliver','送达','',!delivery||!inbox.ok||!!seen)}
        ${button('receive','收取','',seen?.stage!=='delivered')}
        ${button('acknowledge','确认收取','primary',seen?.stage!=='received')}</div>
      <small>送达仅见引用，收取后才显示正文。服务时点与起步时钟分开。</small>`,'inbox')
    const third=room.parties.length===3 && local()?tick('link','首方与第三方互通报点',teamGranted):''
    return [card(local()?'同机报点练习':'模拟现场 · 仅队内通信',`<div class="grid">
      <label>发送席${select('sender',seats,sender,'发送席')}</label><label>接收席${select('recipient',seats,recipient,'接收席')}</label></div>
      <label>报点内容<input id="message" placeholder="仅填写本机合成信号" maxlength="140"></label>
      <div class="row"><span class="${send?'ok':'warn'}">${send?'允许报点':'该方向不可投递'}</span>${button('send','发送报点','primary',!send)}</div>
      ${retry}${third}<small>同机模拟席位交接，仅检验许可与收取。通信权不授予输送、胜利或他方知情。</small>`)+received,
      card('席位权限',`<p>接收席 · ${esc(recipient)}　${inbox.ok?'已授权':'已失权'}</p>
        ${button('takeRight','撤销接收权','danger',!inbox.ok)}${button('reissue','重新授权','',inbox.ok)}`)+exercise]
  }
  function sendSignal(retry=false) {
    const body=$('message').value.trim()
    if(!body) return notify('请填写报点内容')
    const issue=retry?selectedSignal():{ref:'r'+(messageNo+1),due:group.clock.ms+50}
    if(!issue) return notify('请选择有效的已发报点')
    const sent=F.report(retry?group:advanceService(),F.ticket(group,sender),F.ticket(group,recipient),issue.ref,body,issue.due)
    if(!sent.ok) return notify(retry?'重试未通过，请核对原文与权限':what(sent))
    group=sent
    if(retry) {draw('retrySignal');notify('已核对原报点，收取进度不变');return}
    messageNo++
    const route=signals.get(direction())??{issues:[]}
    route.issues.push(issue);route.current=issue
    signals.set(direction(),route)
    draw('deliver');notify('已发出，尚未送达')
  }
  function collect(step) {
    const delivery=selectedSignal()
    if(!delivery) return
    const previous=advanceService(delivery.due)
    const next=F.collect(previous,F.ticket(previous,recipient),delivery.ref,step)
    if(!next.ok) return notify(what(next))
    group=next
    draw({delivered:'receive',received:'acknowledge',confirmed:'message'}[step])
  }
  function changeRight(grant) {
    const next=(grant?F.reissue:F.revoke)(group,recipient)
    if(!applyTeamRights(next)) return
    if(grant) teamDenied.delete(teamKey(recipient))
    else teamDenied.add(teamKey(recipient))
    rememberClosure(false)
    draw(grant?'takeRight':'reissue')
  }
  function p08(role='A2',stamp='104000/1',space='team') {
    if(!local()) return
    const demo=F.sample('asym')
    const [ms,seq]=stamp.split('/')
    const view=F.view(demo,F.ticket(demo,role),{ms:Number(ms),seq:seq==='?'?null:Number(seq)},{space})
    const msg=view.inbox?.[0]
    sheet('服务时序 · P08',`<p>独立合成题 · 来源事件 100000 ms · 观察延迟 5000 ms</p>
      <div class="grid">${select('p08Role',[['A2','队友 A2'],['B1','对手 B1'],['observer','延迟观察'],['guest','访客']],role,'练习身份')}
      ${select('p08Space',[['team','团队空间'],['personal','个人空间']],space,'材料空间')}
      ${select('p08Cut',['103999/9','104000/?','104000/0','104000/1','104000/2','104000/3','104001/0','104999/9','105000/0','105001/0'],stamp,'服务毫秒和顺序')}</div>
      ${card('当前可见',!view.ok?'访问受限':row(space==='personal'?'个人材料':'团队材料',list(view.published?.map(x=>x.body)))+row('队内报点',msg?esc(receiptNames[msg.stage])+' · '+esc(msg.ref):'无可见引用')+
      (msg?.body?row('已收正文',esc(msg.body)):'')+row('指导',view.guidance?esc(view.guidance.text):'关闭'))}
      <small>斜线后为同刻序号。顺序缺证时，不读取同刻新增内容。</small>`,'',['p08Cut','p08Space'].includes(document.activeElement.id)?document.activeElement.id:'p08Role')
  }
  Object.assign(actions,{send:()=>sendSignal(),retrySignal:()=>sendSignal(true),
    deliver:()=>collect('delivered'),receive:()=>collect('received'),acknowledge:()=>collect('confirmed'),
    takeRight:()=>changeRight(false),reissue:()=>changeRight(true),p08:()=>p08()})
  Object.assign(changes,{sender:t=>{sender=t.value;draw()},recipient:t=>{recipient=t.value;draw()},
    signal:t=>{
      const route=signals.get(direction()), issue=route?.issues[Number(t.value)-1]
      if(issue) {route.current=issue;draw()}
    },
    link:t=>{
      const [a,,c]=parties(), on=t.checked
      const forward=F.relate(group,a,c,on,on)
      const both=forward.ok?F.relate(forward,c,a,on,on):forward
      if(!applyTeamRights(both)) {t.checked=teamGranted;return}
      teamGranted=on;draw()
    }})
  changes.p08Role=changes.p08Cut=changes.p08Space=()=>p08($('p08Role').value,$('p08Cut').value,$('p08Space').value)
  panels.team=teamPanel

  // Four local, read-only destinations. No deep link is equivalent to access.
  const destinations=['原局','知识与 Wiki','异局训练','推演']
  const modules=['replay','knowledge','training','simulation']
  function newAnchor() {
    const source=F.sample('asym')
    anchorState={source,ticket:F.ticket(source,'A2'),frames:[],index:0,revoked:returnRevoked,failed:false}
  }
  function anchorAt(i) {
    const name=i>=2?'异局训练题':'只读原局'
    return {origin:name+'-'+(v.game??'?')+'-'+sessionId,build:'demo-1',revision:room.revision,
      start:i>=2?'练习-2':v.starts?.at(-1)?.id??'练习-1',at:{ms:[300000,300000,308000,312000][i],seq:i+1},
      view:'A2',camera:{x:[50,50,18,60][i],y:[50,50,67,75][i],scale:[2,2,1,2][i]},
      object:{id:i>=2?'练习岗':'渡口',generation:i>=2?2:1},focus:destinations[i],epoch:anchorState.ticket.epoch}
  }
  function canReturn(i) {
    const {source,ticket}=anchorState
    const visible=module=>F.view(source,ticket,source.clock,{module}).ok
    return !anchorState.revoked && visible(modules[i]) && (i!==1 || visible('wiki'))
  }
  function anchorPanel() {
    if(!local()) return ['原局访问受限','']
    if(!anchorState) newAnchor()
    const {index:i,failed}=anchorState
    const denied=failed||!canReturn(i)
    const a=anchorAt(i)
    const labels=['核对已见时刻与对象代次。','知识条目 · 确认和已收有什么区别？<p>Wiki · 已收仅证明到达本人，接手前还要核对确认和窗口。</p>',
      '换一张练习图，起步 312000 ms，行程 18000 ms，截止 330000 ms。还能接应吗？',
      '约束演练 · '+(E.check({...E.sample(),depart:312000}).ok?'主路正好到界。':'本路不可达。')]
    const visible=denied?'原路返回受限 · 授权不可用':`<p>${labels[i]}</p>
      ${row('局号与开局',esc(a.origin)+' / '+esc(a.start))}${row('构建与修订',a.build+' · '+a.revision)}
      ${row('时点与顺序',a.at.ms+' ms / '+a.at.seq)}${row('视角与授权代次',a.view+' / '+a.epoch)}
      ${row('镜头',[a.camera.x,a.camera.y].join(', ')+' × '+a.camera.scale)}
      ${row('对象与代次',a.object.id+' / '+a.object.generation)}`
    const next=['knowledge','training','drill'][i]
    return [card(denied?'受限':destinations[i],visible,'anchor')+card('逐层返回',`<div class="actions">
      ${button('back','返回上一层','',!i||failed)}
      ${next&&!denied?button(next,'前往'+destinations[i+1],'primary'):''}
      ${button('revoke','撤销访问','danger',denied)}</div>
      <small>独立 P11 合成定位 · 模拟账号 A2 · 不读取真实录像、Wiki、课程或游戏。撤权后本轮路径关闭。</small>`),
      card('学习路径',denied?'原定位已清除。':join(destinations,(x,n)=>row(x,n===i?'当前':n<i?'已访问':'待进入')))]
  }
  function forward() {
    const s=anchorState
    if(s.index>=3 || !canReturn(s.index) || !canReturn(s.index+1)) return
    s.frames.push(anchorAt(s.index));s.index++;draw('back')
  }
  function goBack() {
    const s=anchorState, i=s.index-1
    const result=G.back(s.frames.at(-1),{authorized:canReturn(i),anchor:anchorAt(i)})
    if(!result.ok){s.failed=true;s.frames=[];draw('current');return}
    s.frames.pop();s.index=i;draw(i?'back':'knowledge')
  }
  Object.assign(actions,{knowledge:forward,training:forward,drill:forward,back:goBack,
    revoke:()=>{anchorState.source=F.revoke(anchorState.source,'A2');returnRevoked=anchorState.revoked=true;draw(anchorState.index?'back':'current')}})
  panels.return=anchorPanel

  function start() {const c=preset('P01'); fresh(A.open(build(c)),c); draw()}
  start()
})()
