// D · Counterfactual planning. No authority to commit a move, publish advice or advance a match.
(() => {
  'use strict'
  const get = name => typeof module !== 'undefined' && module.exports
    ? require('./' + name + '.js') : globalThis.WR[name]
  const B = get('event'), C = get('profile'), A = get('core')
  const has = (x,k) => Object.prototype.hasOwnProperty.call(x,k)
  const obj = x => x !== null && typeof x === 'object' && !Array.isArray(x)
  const uint = n => Number.isSafeInteger(n) && n >= 0
  const keys = (x,names) => obj(x) && Object.keys(x).every(k => names.includes(k))
  const fail = (path,code = 'INVALID') => ({ok:false,errors:[{code,path}]})
  const copy = x => JSON.parse(JSON.stringify(x))

  // P03. A training gap does not turn a legal leaf into a forbidden one.
  function draft(input) {
    const d = B.enumerate(input)
    if (!d.ok) return d
    const missing = d.legal.filter(x => !d.viable.includes(x))
    return {...d, count:d.complete ? d.solutions.length : null,
      excluded:d.complete ? missing.map(value => ({value,code:'NO_SUFFIX'})) : [],
      unresolved:d.complete ? [] : missing,
      plans:d.solutions.slice().map((path,i) => ({path,gaps:d.gaps[i]}))
        .sort((a,b) => a.gaps.length-b.gaps.length).slice(0,5)}
  }

  // Sequential public protections and bans. Guarantee is for the named party's demands only.
  // true = proved strategy, false = proved refutation, null = not established.
  function contest(input,options) {
    if (!keys(options,['party','slots','limit'])) return fail('options')
    const {party,slots,limit=256} = options
    if (!uint(limit) || limit > 10000) return fail('limit')
    const start = B.civDraft(input)
    if (!start.ok) return start
    if (typeof party !== 'string' || !has(start.remaining,party)) return fail('party')
    const shape = draft({pool:start.remaining[party],slots,limit:0})
    if (!shape.ok) return shape
    let left = limit
    function visit(state,b,depth) {
      if (!left || depth >= 64) return {guarantee:null,complete:false,reason:'LIMIT'}
      left--
      if (!b.right) {
        const d = draft({pool:b.remaining[party],slots,limit:left})
        left -= d.visited
        return {guarantee:d.solutions.length ? true : d.complete ? false : null,complete:d.complete,draft:d}
      }
      const {type,party:actor,choices} = b.right
      const branches = []
      for (const value of choices) {
        if (!left || depth+1 >= 64) break
        const child = {...state,log:[...state.log,{type,party:actor,value}]}
        const step = B.civDraft(child)
        branches.push({value,...visit(child,step,depth+1)})
      }
      const unvisited = choices.slice(branches.length)
      const mine = actor === party
      const decisive = branches.some(x => x.guarantee === mine)
      const settled = !unvisited.length && branches.every(x => x.guarantee !== null)
      return {right:b.right,branches,unvisited,complete:!unvisited.length && branches.every(x => x.complete),
        guarantee:!choices.length ? false : decisive ? mine : settled ? !mine : null}
    }
    const out = visit(input,start,0)
    return {ok:true,visited:limit-left,...out}
  }

  const limits = {
    quick:{nodes:24,paths:1,replies:2},
    standard:{nodes:96,paths:5,replies:6},
    deep:{nodes:512,paths:24,replies:6}
  }
  const kinds = ['relief','hold','fortify']
  const labels = ['赛事','系列','图','文明','全局','阶段','战术','动作']
  const replies = ['抢先','拖延','换线','佯动后撤','拒战','第三方转向']
  const fallback = '留原岗，不跟进，等新信号再查'
  const planTable = {
    relief:['接应前哨','先看前口，留一支接应','确认后只接一路','换防完成即交还原岗，保留下一轮补给'],
    hold:['保生产','守住采集和生产队列','只报威胁，不抽后备','有独立余量再投入，失视就收缩'],
    fortify:['缩短防线','暂停外扩，先守内口','改守本区入口，放弃外点','确认威胁已退再接回生产']
  }

  // Only the first move is varied exhaustively subject to budget. Subsequent choices are
  // one public witness each, not predictions. Replaying a probe cannot change the caller's room.
  function routes(room,b,context,budget,next) {
    const first = b.right
    const paths = [], excluded = [], open = []
    let nodes = 0
    function order(r,protectedMap) {
      const values = [...r.choices]
      if (r.type === 'ban') values.reverse()
      const desired = r.type === 'civ' ? context?.roles.find(x => x.seat === r.seat)?.civ :
        context?.map ?? protectedMap
      if (values.includes(desired)) {
        values.splice(values.indexOf(desired),1)
        if (r.type === 'ban') values.push(desired)
        else values.unshift(desired)
      }
      return values
    }
    const values = first ? order(first,b.protected[0]) : [null]
    if (next !== undefined) {
      if (!first || !values.includes(next)) return fail('next','CHOICE')
      values.unshift(...values.splice(values.indexOf(next),1))
    }
    // A tracks even discarded descendants in its per-root index. Authenticate
    // the original revision before creating a separate scratch root for BP.
    let preview = null
    if (first && budget.nodes && budget.paths) {
      if (!A.descends(room,room)) return fail('revision','HISTORY')
      preview = A.open(room.raw)
      if (!preview.ok) return preview
    }
    for (const value of values) {
      let cursor = preview, v = b
      const actions = []
      // An already-started game needs one path slot, but no further B actions.
      if (paths.length >= budget.paths) {
        if (first) open.push(value)
        continue
      }
      while (v.right && nodes < budget.nodes) {
        const {type,party,seat} = v.right
        const choice = actions.length ? order(v.right,v.protected[0])[0] : value
        const log = cursor.raw.state.log
        let n = log.length
        while (log.some(x => x.id === 'd-' + n)) n++
        const a = {type,party,seat,value:choice,id:'d-' + n}
        nodes++
        cursor = B.apply(cursor,a)
        if (!cursor.ok) return cursor
        actions.push(a)
        v = B.read(cursor)
        if (!v.ok) return v
        if (v.status !== 'ready') return fail('candidate','UNVERIFIED')
      }
      if (v.right) { open.push(value); continue }
      const mapsAfter = v.available.filter(m => m !== v.map)
      const civsAfter = room.parties.map(p => {
        const spent = room.raw.format.event.civs === 'partyGame' ? [] :
          [...b.results.flatMap(g => g.picks),...v.picks].filter(x => x.party === p.id).map(x => x.civ)
        return {party:p.id,pool:room.format.civs.filter(c => !spent.includes(c))}
      })
      paths.push({value,actions,map:v.map,picks:v.picks,mapsAfter,civsAfter,
        protected:v.protected,banned:v.banned,condition:'其他方的选择仅作假设，公开不同即失效'})
    }
    return {ok:true,nodes,paths,excluded,open,
      deeper:paths.some(p => p.actions.length > 1) ? ['未枚举全部后手，逐手按公开结果重算'] : []}
  }

  // Caller supplies a proposed context independently. C accepts it or no estimates survive.
  function align(room,viewer,context) {
    if (!viewer || !context) return {status:'empty',reason:viewer ? 'NO_CONTEXT' : 'NO_VIEWER'}
    const c = C.forEvent(room,viewer,context)
    if (!c.ok) return {status:'empty',reason:c.errors[0].code}
    const summary = cell => {
      const m = cell.match
      return {seat:cell.seat ?? null,known:m.known,chosen:m.chosen,eligible:m.eligible,
        counter:m.counter,execution:m.execution,sources:m.sources}
    }
    return {status:c.alignment,scope:c.scope,matchups:c.matchups.map(x => ({
      from:x.from,to:x.to,current:[x.current.team,...x.current.players].map(summary),
      history:[x.history.team,...x.history.players].map(summary)
    }))}
  }

  // Synthetic stress table. Costs are lost objectives, never inferred historical probabilities.
  const stress = [
    ['前口已被抢占','不冲已占区，留在有掩护的一侧', ['外点'], ['外点','观察'], ['外点']],
    ['未见第二批，窗口将闭','到界取消，恢复生产', ['产能'], [], ['产能']],
    ['另一路出现实证','只接已答复一路，另一侧自行收缩', ['观察'], ['外点','观察'], ['外点']],
    ['对方退出视野','停止追随，各自回原岗', ['产能'], [], ['产能']],
    ['对方不进场','撤销待命，不追加兵力', [], [], ['产能','外点']],
    ['第三方进入备用区','封存备用区，回本区重选，不向他方借账', ['备用区'], ['备用区','外点'], ['备用区']]
  ]
  const localActions = {
    hold:['留在本区生产，不争外点','照原队列生产，投入前复查','各守生产区，不跨区抽调',
      '不追退兵，查本区生产','不加兵，维持生产','不进备用区，核对本区产能'],
    fortify:['守内口，不冲已占区','守口至复查点，未见威胁再恢复生产','各守本区入口，不外援',
      '不追退兵，确认安全后解守','复查威胁，安全才接回生产','守本区内口，不进备用区']
  }
  function reaction(i,kind,opponents,relay) {
    const [signal,linkedAction] = stress[i]
    const action = relay ? linkedAction : localActions[kind][i]
    const lost = [...stress[i][2 + kinds.indexOf(kind)]]
    let codes = [], retreat = null
    if (relay?.check?.ok && (i === 3 || i === 5)) {
      const q = get('simulate').check({...relay.sim,...(i===3 ? {retreat:true} : {third:true})})
      codes = q.codes
      retreat = q.fallback
      if (i === 5 && !q.ok) lost.push('外点')
    }
    return {name:replies[i],opponents,signal,action,lost,codes,retreat}
  }

  function duties(lines,b,lock) {
    const n = lines.length
    let first = ((b.game ?? 1) - 1) % n
    if (lock) first = lines.findIndex(x => x.seat === lock.seat)
    return lines.map((row,i) => ({...row,role:n===1 ? '独立' : first===i ? '前哨' :
      (first+1)%n===i ? '后备' : '本区值守'}))
  }

  function card(row,roles,kind,route,phases,partial,relay) {
    // Only actors in the handoff receive its clock, signal, budget and escape route.
    const sim = relay?.sim, checked = relay?.check
    const reserve = roles.find(x => x.role === '后备')
    const front = roles.find(x => x.role === '前哨')
    const runner = relay && ['独立','后备'].includes(row.role)
    const spotter = relay && row.role === '前哨'
    const other = (spotter ? reserve : runner ? front : null)?.seat ?? null
    const notify = other ? [other] : []
    const goal = spotter ? '确认来路，等接替' : runner ? '接前口，只保一路' :
      kind === 'fortify' ? '守本区入口' : kind === 'hold' ? '保持生产' : '单守本区，缺援即收'
    const steps = spotter ? ['查前口','报位置与退路','见交接完成再撤'] :
      runner ? ['留守','核窗口与路线','可达才出发，到位报接管'] :
        kind === 'relief' ? ['观察本区入口','缺援即退守内口','威胁解除再恢复生产'] : phases
    return {seat:row.seat,player:row.player,role:row.role,
      civ:route?.picks.find(x => x.seat === row.seat)?.civ ?? null,
      start:spotter ? '前口观察区（假设）' : '本区（假设）',goal,steps,
      path:runner ? sim?.route ?? '待查' : '不新增跨区行程',
      cost:runner ? checked?.cost ?? null : 0,load:runner ? sim?.load ?? null : null,
      trigger:runner ? other ? '获准收取并确认，窗口和路线仍有效' : '亲见威胁且仍可达' :
        spotter ? '亲见异动，获权才报点' : '本区出现威胁或下一轮投入前复查',
      deadline:runner || spotter ? checked?.latest ?? null : null,
      due:runner || spotter ? sim?.deadline ?? null : null,notify,
      relief:spotter ? other : null,stop:'已退、失视、超时或失权即停，恢复原岗',
      fallback:route && checked?.ok && checked.fallback === 'reserve' ? '先核备用区，失守则守本区' : '守本区，不假定外路可用',
      execution:partial || (relay && !sim) ? 'conditional' : relay ? 'exercise' : 'local-only'}
  }

  function read(room,o={}) {
    if (!keys(o,['party','viewer','mode','budget','sim','context','lock','next'])) return fail('options')
    const b = B.read(room)
    if (!b.ok) return b
    const {party=room.parties[0].id,viewer=null,mode='standard',lock=null,context=null} = o
    const side = room.parties.find(x => x.id === party)
    if (!side) return fail('party')
    if (viewer!==null) {
      const v = A.view(room,viewer)
      if (!v.ok) return v
    }
    if (context !== null && !obj(context)) return fail('context')
    if (has(o,'next') && typeof o.next!=='string') return fail('next')
    if (typeof mode !== 'string' || !(has(limits,mode) || mode === 'custom')) return fail('mode')
    const budget = mode === 'custom' ? o.budget : limits[mode]
    if ((mode !== 'custom' && has(o,'budget')) || !keys(budget,['nodes','paths','replies']) ||
        !uint(budget.nodes) || budget.nodes>1024 || !uint(budget.paths) || budget.paths>64 ||
        !uint(budget.replies) || budget.replies>6) return fail('budget')
    if (lock !== null && (!keys(lock,['plan','seat','role']) || !kinds.includes(lock.plan) ||
      !side.seats?.includes(lock.seat) || side.seats.length<2 || lock.role !== '前哨')) return fail('lock')
    const sim = o.sim
    let check = null
    if (has(o,'sim')) {
      const e = get('simulate').check(sim)
      if (!e.ok && has(e,'path')) return fail('sim.'+e.path,e.codes[0])
      if (sim.third && room.parties.length<3) return fail('sim.third','PARTIES')
      if (sim.ack === 'solo' && side.seats?.length>1) return fail('sim.ack','PAIR')
      const {map,...out} = e // E's example marker belongs to its board, never to an arbitrary seat.
      check = out
    }
    const result = {ok:true,status:b.status,party,viewer,game:b.game,node:b.node,score:b.score,
      cut:room.state.cut,formal:false,issues:[...b.issues],right:b.right,used:b.used,available:b.available,
      goal:b.results ? (room.format.stop==='all' ? '打满后比较有效积分' : '先获过半胜局，满局按有效积分裁定') : '核对胜负与晋级目标',
      search:{mode,budget,nodes:0,open:[],deeper:[],excluded:[],untested:[]},choices:[],
      history:{status:'empty',reason:'EVENT'},plans:[],preferred:null}
    if (b.ended || ['conflict','ruling','ended','pending'].includes(b.status)) return copy(result)
    const unresolved = b.status !== 'ready'
    if (!unresolved && b.shortages.length) {
      result.status = 'no-full-series'
      result.issues.push(...b.shortages.map(x => ({code:'CIV_CAPACITY',path:'format.civs',...x})))
      return copy(result)
    }
    const search = result.search
    const opponents = room.parties.filter(p => p.id!==party).map(p => p.id)
    const total = opponents.length > 1 ? 6 : opponents.length ? 5 : 0
    search.inapplicable = replies.slice(total)
    let route = null
    if (!unresolved) {
      result.history = align(room,viewer,context)
      const active = result.history.status !== 'empty'
      const r = routes(room,b,active ? context : null,budget,o.next)
      if (!r.ok) return r
      Object.assign(search,{nodes:r.nodes,open:r.open,deeper:r.deeper,excluded:r.excluded})
      result.choices = r.paths
      route = r.paths[0]
      if (!route) {
        search.untested = replies.slice(0,total)
        result.issues.push(budget.paths===0 ? {code:'PATH_LIMIT',path:'budget.paths'} :
          {code:'NODE_LIMIT',path:'budget.nodes'})
        return copy({...result,status:'truncated'})
      }
      if (active && (route.map !== context.map || context.roles.some(x =>
        !route.picks.some(y => x.party===y.party && x.seat===y.seat && x.civ===y.civ))))
        result.history = {status:'empty',reason:'WITNESS'}
    }
    const width = Math.min(total,budget.replies)
    search.untested = replies.slice(width,total)
    const lines = b.lineup?.filter(x => x.party===party) ??
      (side.seats ?? []).map(seat => ({seat,player:null,party}))
    const partial = unresolved || lines.some(x => x.player===null)
    const noSight = lines.length===1 && sim && sim.ack!=='solo'
    if (unresolved && sim) result.issues.push({code:'EXERCISE_ONLY',path:'sim'})
    if (!sim) result.issues.push({code:'NO_EXERCISE',path:'sim'})
    for (const id of kinds) {
      const ownLock = lock?.plan===id ? lock : null
      const move = id === 'relief'
      if (move && !lines.length) {
        search.excluded.push({id,codes:['NO_SEATS'],fallback})
        continue
      }
      if (move && noSight) {
        search.excluded.push({id,codes:['DIRECT_SIGHT'],fallback})
        continue
      }
      if (move && check && (!check.ok || b.node==='play' &&
        (room.state.gameMs===null || room.state.gameMs>sim.depart))) {
        const codes = [...check.codes]
        if (b.node==='play' && (room.state.gameMs===null || room.state.gameMs>sim.depart)) codes.push('CLOCK')
        search.excluded.push({id,codes,check,fallback})
        continue
      }
      const roles = duties(lines,b,ownLock)
      const watch = ownLock ? [] : (result.history.matchups ?? [])
        .filter(x => x.from===party || x.to===party)
        .flatMap(x => x.current.filter(y => y.known).map(y => ({
          from:x.from,to:x.to,seat:y.seat,choices:[y.chosen,y.known],counter:y.counter,
          note:'仅核北口是否有第二股，单次未跟进也要练。记录不推出本局行动。'
        })))
      const [title,...phases] = planTable[id]
      const relay = move ? {sim,check} : null
      const conditional = partial || (move && !sim)
      const tasks = roles.length ? roles.map(x => card(x,roles,id,route,phases,partial,
        ['前哨','后备','独立'].includes(x.role) ? relay : null)) :
        [{seat:null,player:null,role:'本方',start:'当前已知区域',goal:title,steps:phases,
          cost:null,path:'不假定通路',trigger:'先核资格与当前可见威胁',deadline:null,notify:[],relief:null,
          stop:'无法确认权利或风险消退就停',fallback:'维持原安排，申请裁定',execution:'conditional'}]
      const reactions = Array.from({length:width},(_,i) => reaction(i,id,opponents,relay))
      const worst = width ? Math.max(...reactions.map(x => x.lost.length)) : null
      const cost = move ? check?.cost ?? null : 0
      result.plans.push({id,title,phases,map:route?.map ?? null,picks:route?.picks ?? [],roles,tasks,
        scope:conditional ? 'conditional' : 'exercise',lock:ownLock,
        check:move ? check : null,cost,reactions,worst,watch,
        reason:move ? '用一次离岗换取前口接应，撤退即停' : id==='hold' ?
          '不抽人，接受前口可能失守' : '让出外点，换取内口有人防守',
        undo:move ? '起步前可取消，出发后不得假设已花资源回流' : '下轮投入前可重排'})
    }
    if (partial || !sim) result.status = 'conditional'
    else if (search.open.length || search.untested.length) result.status = 'truncated'
    else if (width) {
      result.plans.sort((a,b) => a.worst-b.worst || a.cost-b.cost)
      const best = result.plans[0]
      result.preferred = result.plans.filter(p => p.worst===best.worst && p.cost===best.cost).map(p => p.id)
    }
    return copy(result)
  }

  // A read-only expansion of exactly one level; no simulation or new search on expand.
  function tree(result,id,depth) {
    if (!result?.ok || !uint(depth) || depth>7) return fail('depth')
    const p = result.plans.find(x => x.id===id)
    if (!p) return fail('plan')
    const r = result.choices[0], s = result.search
    const data = [
      () => ({goal:result.goal,party:result.party}),
      () => ({game:result.game,score:result.score,node:result.node,used:result.used}),
      () => ({map:p.map,right:result.right,actions:r?.actions.filter(x => x.type!=='civ') ?? [],after:r?.mapsAfter ?? null}),
      () => ({picks:p.picks,actions:r?.actions.filter(x => x.type==='civ') ?? [],after:r?.civsAfter ?? null}),
      () => ({title:p.title,reason:p.reason,roles:p.roles,cost:p.cost,worst:p.worst}),
      () => ({phases:p.phases}),
      () => ({reactions:p.reactions,check:p.check,watch:p.watch}),
      () => ({tasks:p.tasks})
    ]
    return copy({ok:true,depth,label:labels[depth],next:depth===7 ? null : depth+1,
      scope:p.scope,data:data[depth](),excluded:s.excluded,untested:s.untested,open:s.open,deeper:s.deeper})
  }

  const api = Object.freeze({read,draft,contest,tree})
  ;(globalThis.WR ??= {}).planning = api
  if (typeof module !== 'undefined' && module.exports) module.exports = api
})()
