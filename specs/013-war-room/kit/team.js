// F · Deterministic permission and receipt exercises. State and tickets are fixtures,
// never authentication. Only the scoped result of view/read belongs on a seat's screen.
(() => {
  'use strict'
  const node = typeof module !== 'undefined' && module.exports
  const core = node ? require('./core.js') : globalThis.WR.core
  const event = node ? require('./event.js') : globalThis.WR.event
  const sim = node ? require('./simulate.js') : globalThis.WR.simulate
  const obj = x => x !== null && typeof x === 'object' && !Array.isArray(x)
  const id = x => typeof x === 'string' && x.length > 0 && x.trim() === x
  const messageId = x => id(x) && /^[mr][1-9][0-9]*$/.test(x)
  const nat = x => Number.isSafeInteger(x) && x >= 0
  const pos = x => nat(x) && x > 0
  const point = (ms,seq) => ({ms,seq})
  const stamp = x => obj(x) && nat(x.ms) && (x.seq == null || nat(x.seq))
  const by = (a,b) => stamp(a) && stamp(b) && (a.ms < b.ms ||
    (a.ms === b.ms && nat(a.seq) && nat(b.seq) && a.seq <= b.seq))
  const before = (a,b) => by(a,b) && (a.ms !== b.ms || a.seq !== b.seq)
  const cp = x => JSON.parse(JSON.stringify(x))
  const fail = (code = 'DENIED') => ({ok:false,code})
  const distinct = xs => Array.isArray(xs) && xs.every(id) && new Set(xs).size === xs.length
  const modules = ['replay','wiki','knowledge','training','simulation']
  const staff = ['leader','coach','reviewer','student','manager','observer','guest']
  const stages = ['pre','play','paused','pending','between','post','drill']
  const one = (xs,fn) => {
    if (!Array.isArray(xs)) return null
    const found = xs.filter(x => obj(x) && fn(x))
    return found.length === 1 ? found[0] : null
  }

  // A separate decision, scoped to the next game and its current, confirmed predecessor.
  function guide(v,g) {
    return !!(v?.ok === true && v.status === 'ready' && v.node === 'between' &&
      v.ended === false && pos(v.game) && v.game > 1 && id(v.map) &&
      Array.isArray(v.results) && v.completed === v.game-1 && v.results.length === v.completed &&
      v.results.every((x,i) => x?.slot === i+1 && id(x.confirmation)) &&
      Array.isArray(v.starts) && !v.starts.length && v.report === null &&
      g?.authorized === true && g.between === true && g.finalized === true &&
      g.shared === false && g.paused === false)
  }

  function member(s,who) { return one(s?.grants,g => g.id === who) }
  const started = (g,t) => by(point(g.since,g.sinceSeq),t)
  // Only B's public-1 rule set, entrants and accepted public event prefix identify
  // this host exercise. No evidence rows or raw room revision enter the binding.
  const bound = s => JSON.stringify([s.room,s.version,s.origin,s.event,s.lineup])
  function sameOrigin(s,room,space='local') {
    if (s?.ok !== true || room?.ok !== true || !id(space) || !Array.isArray(s.origin?.log) ||
        s.binding !== bound(s) || !Array.isArray(room.raw?.state?.log)) return false
    const {format,parties,state} = room.raw, e = format?.event
    return e?.kind === 'public-1' && s.room === JSON.stringify([false,space,e.edition,e.series,
      s.event.game,s.event.starts.at(-1)?.id ?? null]) &&
      JSON.stringify(s.origin) === JSON.stringify({format,parties,log:state.log.slice(0,s.origin.log.length)})
  }
  function ticket(s,who) {
    const g = member(s,who)
    if (!g) return null
    return {room:s.room,version:s.version,origin:JSON.stringify(s.origin),id:who,person:g.person,role:g.role,party:g.party,epoch:g.epoch}
  }
  function matches(a,b) {
    return obj(a) && obj(b) && ['room','version','origin','id','person','role','party','epoch'].every(k => a[k] === b[k])
  }
  function current(s,t) {
    if (s?.ok !== true || !obj(t) || !id(t.id) || !id(s.room) || !pos(s.version) || !stages.includes(s.phase) ||
        s.open !== true || s.online !== true || !stamp(s.clock) || s.binding !== bound(s) || !matches(t,ticket(s,t.id))) return null
    const g = member(s,t.id)
    if (!g || !id(g.person) || !pos(g.epoch) || g.active !== true || g.source !== true ||
        !started(g,s.clock) || !nat(g.expires) || s.clock.ms >= g.expires ||
        !one(s.grants,x => x.person === g.person && x.active === true) ||
        !distinct(g.modules) || !id(g.party)) return null
    if (g.role === 'seat') {
      const seat = one(s.lineup,x => x.seat === t.id)
      if (!seat || seat.player !== t.person || seat.party !== t.party || g.control !== true) return null
    } else if (!staff.includes(g.role) || g.control !== false) return null
    if (g.role === 'guest' ? g.member !== false : g.member !== true) return null
    if (g.role === 'observer' && (g.observe !== true || !nat(s.delay))) return null
    return g
  }

  // Global sharing and team-only communication are independent windows. Keep all
  // evidence in JSON; accessors only adapt assignment on a live exercise result.
  const scopes = ['sharing','team']
  const initial = () => ({epoch:1,changed:point(0,0),enabled:true})
  function validWindow(s,key) {
    const w = s?.channels?.[key]
    return pos(w?.epoch) && nat(w.changed?.seq) && by(w.changed,s.clock) &&
      typeof w.enabled === 'boolean' && w.enabled === s[key]
  }
  const host = s => s?.ok === true && s.open === true && s.online === true &&
    stamp(s.clock) && nat(s.clock.seq) && s.binding === bound(s)
  function watch(target,key,onChange) {
    let value = target[key]
    Object.defineProperty(target,key,{enumerable:true,configurable:Array.isArray(target),
      get:() => value,
      set(next) { if (next !== value) value = onChange(next,value) }
    })
  }
  function storedMessage(m) {
    if (obj(m)) watch(m,'active',() => false) // A withdrawn issue is never reactivated.
    return m
  }
  // The guide issue is private host state. A closed grant can never be made
  // current by editing the template back, including after a JSON round trip.
  // The editable draft cannot prove an issue. Only issue() and the pre-issued
  // exercise fixture install this independent, host-only record.
  const issuedCopy = s => JSON.stringify([s.binding,s.guideEpoch,s.card])
  function retire(s) {
    if (s.guideReceipt != null && !s.guideClosed) {
      s.guideReceipt = null
      s.guideClosed = true
      s.guideEpoch = pos(s.guideEpoch+1) ? s.guideEpoch+1 : null
    }
  }
  // Test every existing artifact against the prospective roster, not the form
  // of the edit. A temporary network outage alone does not revoke messages.
  function recheck(s,patch = {}) {
    const next={...s,...patch,online:true}
    const eligible = (t,at) => {
      const g=current(next,t)
      return g && g.modules.includes('simulation') && started(g,at) ? g : null
    }
    if (Array.isArray(s.messages)) for (const m of s.messages) {
      if (m?.active !== true) continue
      const a=eligible(m.from,m.sent), b=eligible(m.to,m.sent)
      if (a?.role !== 'seat' || b?.role !== 'seat' || a.send !== true || b.receive !== true) m.active=false
    }
    if (Array.isArray(s.seals)) s.seals=s.seals.filter(v =>
      eligible(v?.actor,v?.at)?.role === 'seat' && by(v.at,next.clock))
    const q=s.card
    if (!q) return
    const issuer=eligible(q.from,q.issued), receiver=eligible(q.to,q.issued)
    if (issuer?.role !== 'coach' || receiver?.role !== 'seat' || issuer.party !== receiver.party ||
        issuer.guidance !== true || receiver.guidance !== true || receiver.receive !== true ||
        !by(q.issued,next.clock) || next.clock.ms >= q.until) retire(s)
  }

  function observeIssue(s) {
    // These latches can only be reset by constructing a fresh host state.
    watch(s,'guideReceipt',() => null)
    watch(s,'guideClosed',() => true)
    watch(s,'sharedOnce',() => true)
    const same = (a,b) => JSON.stringify(a) === JSON.stringify(b)
    function track(x,change) {
      if (!obj(x) && !Array.isArray(x)) return
      for (const key of Object.keys(x)) {
        track(x[key],change)
        watch(x,key,(next,old) => {
          const value = next === undefined ? null : cp(next)
          if (!same(value,old)) change(key,value)
          track(value,change)
          return value
        })
      }
    }
    function field(key,change) {
      const attach = value => track(value,(k,v) => { if (s[key] === value) change({...value,[k]:v}) })
      attach(s[key])
      watch(s,key,(next,old) => {
        const value = next === undefined ? null : cp(next)
        if (!same(old,value)) change(value)
        attach(value)
        return value
      })
    }
    // An initial exercise fixture may be enabled once. Subsequent closures
    // always invalidate that issue. Unrelated policy switches stay independent.
    const policy = value => {
      if (s.phase !== 'between' && value?.[s.phase] !== true) retire(s)
    }
    function window(value) {
      if (s.phase === 'between' && value?.shared === true) s.sharedOnce = true
      if (value?.authorized !== true || value.paused !== false ||
          (s.phase === 'between' && !guide(s.event,value))) retire(s)
    }
    function time(value) { recheck(s,{clock:value}) }
    field('policy',policy)
    field('window',window)
    field('clock',time)
    field('card',() => retire(s))
    for (const key of ['online','planVersion','version','room','binding'])
      watch(s,key,next => { retire(s);return next })
  }
  function controlled(s) {
    for (const key of scopes) watch(s,key,next => {
      const w = s.channels?.[key]
      if (!host(s) || !validWindow(s,key) || typeof next !== 'boolean' || !pos(w.epoch+1)) {
        if (obj(s.channels)) s.channels[key] = null
        return false
      }
      s.channels[key] = {epoch:w.epoch+1,changed:cp(s.clock),enabled:next}
      return next
    })
    // Direct edits may narrow a link, but only relate() can issue a new one.
    for (const r of Array.isArray(s.relations) ? s.relations : []) if (obj(r)) {
      for (const key of ['ally','share']) watch(r,key,next => { r.enabled=false; return next })
    }
    if (Array.isArray(s.messages)) s.messages.forEach(storedMessage)
    function withdraw(predicate) {
      if (Array.isArray(s.messages)) for (const m of s.messages) if (obj(m) && predicate(m)) m.active=false
    }
    watch(s,'open',next => { retire(s); withdraw(() => true); return next })
    watch(s,'phase',next => {
      if (next === 'between' && s.window?.shared === true) s.sharedOnce = true
      retire(s)
      if (next !== 'paused') withdraw(m => m.phase !== next)
      return next
    })
    // A whole table, a replaced entry, one property and a module index all
    // route through the same prospective authorization check.
    function grants(rows) {
      if (!Array.isArray(rows)) return
      function replace(i,value) {
        if (s.grants !== rows) return
        const proposed=rows.slice()
        proposed[i]=value
        recheck(s,{grants:proposed})
      }
      function attach(g,i) {
        if (!obj(g)) return
        function update(key,value) {
          if (rows[i] === g) replace(i,{...g,[key]:value})
        }
        function bindModules(list) {
          if (Array.isArray(list)) list.forEach((_,j) => watch(list,j,next => {
            if (g.modules === list) {
              const proposed=list.slice()
              proposed[j]=next
              update('modules',proposed)
            }
            return next
          }))
        }
        bindModules(g.modules)
        for (const key of ['send','receive','source','member','control','active','guidance',
          'expires','since','sinceSeq','epoch','person','id','role','party','modules']) watch(g,key,next => {
          const value=key==='modules' && Array.isArray(next) ? [...next] : next
          update(key,value)
          if (key==='modules') bindModules(value)
          return value
        })
      }
      rows.forEach((g,i) => {
        attach(g,i)
        watch(rows,i,next => {
          const value=next === undefined ? null : cp(next)
          replace(i,value)
          attach(value,i)
          return value
        })
      })
    }
    grants(s.grants)
    watch(s,'grants',next => {
      const value=next === undefined ? null : cp(next)
      recheck(s,{grants:value})
      grants(value)
      return value
    })
    observeIssue(s)
    return s
  }
  const snapshot = s => controlled(cp(s))
  function channel(s,key,enabled) {
    if (!host(s) || !scopes.includes(key) || typeof enabled !== 'boolean' || !validWindow(s,key)) return fail()
    const next = snapshot(s)
    next[key] = enabled
    return validWindow(next,key) && next[key] === enabled ? next : fail()
  }
  function resume(s) {
    if (!host(s) || !scopes.every(k => validWindow(s,k)) || !stages.includes(s.phase) ||
        !Array.isArray(s.relations) || !Array.isArray(s.messages) || !Array.isArray(s.grants) ||
        !Array.isArray(s.lineup) || !Array.isArray(s.items) || !Array.isArray(s.seals)) return fail()
    const next = snapshot(s)
    recheck(next)
    if (next.phase === 'between' && next.window?.shared === true) next.sharedOnce=true
    const t=next.card?.to
    if (next.guideReceipt != null && !card(next,current(next,t),t,next.clock)) retire(next)
    for (const m of next.messages) {
      if (!obj(m)) return fail()
      // Validate stored evidence in its issue phase during a pause. The actual
      // state stays paused; neither read nor collect can use it until resumed.
      if (!inWindow(next.phase === 'paused' ? {...next,phase:m.phase} : next,m)) m.active = false
    }
    return next
  }

  // Current authority is checked again even for historical cutoffs and duplicate requests.
  function rotate(s,who,active) {
    const old = member(s,who)
    if (s?.ok !== true || !old || !pos(old.epoch) || !pos(old.epoch+1) || !stamp(s.clock) || !Array.isArray(s.seals)) return fail()
    const next = snapshot(s), g = member(next,who)
    g.active = active
    g.since = s.clock.ms
    g.sinceSeq = s.clock.seq ?? null
    g.epoch++
    next.seals = next.seals.filter(x => x?.actor?.id !== who)
    return next
  }
  const revoke = (s,who) => rotate(s,who,false)
  const reissue = (s,who) => rotate(s,who,true)

  const edge = (s,from,to) => one(s.relations,x => x.from === from && x.to === to)
  // A relationship window belongs to one ordered party pair. Reopening never
  // rebinds an old delivery, including after serialization of the host state.
  function relate(s,from,to,ally,share) {
    if (s?.ok !== true || s.open !== true || s.online !== true || !stamp(s.clock) || !nat(s.clock.seq) ||
        !id(from) || !id(to) || from === to || typeof ally !== 'boolean' || typeof share !== 'boolean' ||
        s.binding !== bound(s) || !s.lineup.some(x => x.party === from) || !s.lineup.some(x => x.party === to)) return fail()
    const prior = edge(s,from,to)
    if (!pos(prior?.epoch) || !pos(prior.epoch+1) || !by(prior.changed,s.clock)) return fail()
    const next = snapshot(s)
    Object.assign(edge(next,from,to),{ally,share,epoch:prior.epoch+1,changed:cp(s.clock),enabled:ally && share})
    return next
  }

  function inWindow(s,m) {
    if (!obj(m) || !messageId(m.ref) || m.active !== true || m.phase !== s.phase ||
        !canSend(s,m.from,m.to) || !nat(m.sent?.seq) || !by(m.sent,s.clock) ||
        !nat(m.due) || m.due < m.sent.ms || !started(member(s,m.from.id),m.sent) ||
        !started(member(s,m.to.id),m.sent) || m.sharingEpoch !== s.channels.sharing.epoch ||
        !by(s.channels.sharing.changed,m.sent)) return false
    if (m.from.party === m.to.party)
      return m.teamEpoch === s.channels.team.epoch && by(s.channels.team.changed,m.sent)
    const link = edge(s,m.from.party,m.to.party)
    return pos(m.relationEpoch) && m.relationEpoch === link?.epoch && by(link.changed,m.sent)
  }

  function canSend(s,from,to) {
    const a = current(s,from), b = current(s,to)
    if (!a || !b || a.role !== 'seat' || b.role !== 'seat' || a.id === b.id ||
        !a.modules.includes('simulation') || !b.modules.includes('simulation') ||
        a.send !== true || b.receive !== true || !validWindow(s,'sharing') || !s.sharing ||
        !['drill','play'].includes(s.phase)) return false
    if (a.party === b.party) return validWindow(s,'team') && s.team
    const link = edge(s,a.party,b.party)
    return link?.ally === true && link.share === true && link.enabled === true &&
      pos(link.epoch) && by(link.changed,s.clock)
  }

  function receipt(s,m,t,cut) {
    if (!matches(m?.to,t) || !inWindow(s,m) || !before(m.sent,m.delivered) ||
        m.delivered.ms < m.due || !by(m.delivered,cut)) return null
    const row = {ref:m.ref,stage:'delivered'}
    if (!before(m.delivered,m.received) || !by(m.received,cut) || !id(m.body)) return row
    row.stage = 'received'
    row.body = m.body
    row.received = point(m.received.ms,m.received.seq ?? null)
    if (before(m.received,m.confirmed) && by(m.confirmed,cut)) {
      row.stage = 'confirmed'
      row.confirmed = point(m.confirmed.ms,m.confirmed.seq ?? null)
    }
    return row
  }

  // Host exercise only. A reference identifies one recipient and one issue.
  function report(s,from,to,ref,body,due) {
    if (!canSend(s,from,to) || !Array.isArray(s.messages) || !nat(s.clock.seq) ||
        !messageId(ref) || !id(body) || !nat(due)) return fail()
    const prior = s.messages.filter(x => x?.ref === ref && x.to?.id === to.id)
    if (prior.length) {
      const x = prior[0]
      return prior.length === 1 && matches(x.to,to) && matches(x.from,from) &&
        inWindow(s,x) && body === x.body && due === x.due ? snapshot(s) : fail()
    }
    if (due < s.clock.ms) return fail()
    const next = snapshot(s)
    next.messages.push(storedMessage({ref,body,due,active:true,phase:s.phase,from:cp(from),to:cp(to),
      sharingEpoch:s.channels.sharing.epoch,teamEpoch:from.party === to.party ? s.channels.team.epoch : null,
      relationEpoch:from.party === to.party ? null : edge(s,from.party,to.party).epoch,
      sent:cp(s.clock),delivered:null,received:null,confirmed:null}))
    return next
  }

  function collect(s,t,ref,step) {
    if (!current(s,t) || !id(ref) || !['delivered','received','confirmed'].includes(step) || !nat(s.clock.seq)) return fail()
    const m = one(s.messages,x => x.ref === ref && matches(x.to,t))
    if (!m) return fail()
    if (step === 'delivered') {
      const next = snapshot(s)
      const row = one(next.messages,x => x.ref === ref && matches(x.to,t))
      if (row.delivered === null) row.delivered = cp(s.clock)
      return receipt(s,row,t,s.clock) ? next : fail()
    }
    const row = receipt(s,m,t,s.clock)
    if (!row) return fail()
    if (row[step]) return snapshot(s)
    if (m[step] !== null || !before(step === 'received' ? m.delivered : m.received,s.clock) ||
        (step === 'confirmed' && !row.received) || !id(m.body)) return fail()
    const next = snapshot(s)
    one(next.messages,x => x.ref === ref && matches(x.to,t))[step] = cp(s.clock)
    return next
  }

  function windowOpen(s,g) {
    if (g.guidance !== true || !['leader','coach','seat'].includes(g.role) || !g.modules.includes('simulation')) return false
    if (g.role === 'seat' && g.receive !== true) return false
    if (s.phase === 'between') return s.sharedOnce === false && guide(s.event,s.window)
    return ['drill','pre','play','post'].includes(s.phase) && s.policy?.[s.phase] === true &&
      s.window?.authorized === true && s.window.paused === false
  }

  // Closed, local program edition. The caller can choose an order but cannot
  // author any part of the rendered guidance, including a fallback explanation.
  const orders = {
    hold:['留守原岗','原岗需要留守'],
    main:['沿主路到前哨接手，主路封闭就留守原岗',
      '演练设定第 308 秒出发，直达用 18 秒，到达后距交接截止还有 4 秒。'],
    detour:['经备用区绕行到前哨，备用区被占就留守原岗',
      '演练设定第 308 秒出发，先走 4 秒，再走 18 秒，恰好赶上第 330 秒交接。']
  }
  function program(order) {
    if (!id(order) || !Object.prototype.hasOwnProperty.call(orders,order)) return fail()
    const [text,note] = orders[order]
    const plan = {...sim.sample(),ack:'solo',move:order === 'hold' ? 'hold' : 'support'}
    if (order === 'hold') Object.assign(plan,{costs:[0],load:0})
    if (order === 'detour') plan.route='detour'
    return {catalog:'F19.1',order,plan,text,note}
  }
  const samePlan = (a,b) => a === b || (!!a && !!b && typeof a === 'object' && typeof b === 'object' &&
    Array.isArray(a) === Array.isArray(b) && Object.keys(a).length === Object.keys(b).length &&
    Object.keys(b).every(k => Object.prototype.hasOwnProperty.call(a,k) && samePlan(a[k],b[k])))
  const draftKeys = ['catalog','order','text','note','plan','explanation','version','phase','purpose',
    'from','to','approved','rights','publicOnly','until','issued','guideEpoch']
  function approvedProgram(q) {
    if (!obj(q) || !Object.keys(q).every(k => draftKeys.includes(k))) return null
    const p = program(q.order)
    if (p.ok === false || p.catalog !== q.catalog || q.text !== p.text || q.note !== p.note ||
        !samePlan(q.plan,p.plan) || !['ok','invalid','timeout'].includes(q.explanation)) return null
    const result = sim.check(p.plan)
    if (!result.ok || result.stage !== 'solo' || (p.order === 'hold' ? result.cost !== 0 :
        result.duty !== 'handoff' || result.slack !== (p.order === 'main' ? 4000 : 0))) return null
    return p
  }

  // Optional procedure card. An unavailable explanation cannot replace an authority check.
  function card(s,g,t,cut) {
    const q = s.card
    if (g?.role !== 'seat' || !pos(s.guideEpoch) || q?.guideEpoch !== s.guideEpoch || s.guideClosed !== false ||
        s.guideReceipt !== issuedCopy(s) || g.receive !== true || !windowOpen(s,g) || !matches(q.to,t)) return null
    const coach = current(s,q.from)
    if (coach?.role !== 'coach' || coach.party !== g.party || !windowOpen(s,coach) ||
        q.phase !== s.phase || !pos(q.version) || q.version !== s.planVersion ||
        q.approved !== true || q.publicOnly !== true || q.rights !== true || q.purpose !== 'guide' ||
        !nat(q.until) || s.clock.ms >= q.until || !by(q.issued,cut) || !started(g,q.issued) || !started(coach,q.issued) ||
        !samePlan(q.from,ticket(s,coach.id)) || !samePlan(q.to,ticket(s,g.id))) return null
    const p = approvedProgram(q)
    if (!p) return null
    return q.explanation === 'ok' ? {version:q.version,text:p.text,note:p.note} : {version:q.version,text:p.text}
  }

  // Only an explicit, currently authorized issue creates a replacement. Never
  // copy a client-supplied issue time or reuse a retired issue number.
  function issue(s,draft=s?.card) {
    if (!host(s) || !approvedProgram(draft) || !pos(s.guideEpoch) || !pos(s.guideEpoch+1)) return fail()
    const next=cp(s)
    next.guideEpoch++
    next.guideClosed=false
    next.card={...cp(draft),issued:cp(s.clock),guideEpoch:next.guideEpoch}
    next.guideReceipt=issuedCopy(next)
    const t=next.card.to
    if (!card(next,current(next,t),t,next.clock)) return fail()
    return controlled(next)
  }

  function visible(s,g,t,cut,space,area) {
    const end = g.role === 'observer' ? point(cut.ms-s.delay,cut.seq) : cut
    const list = []
    for (const x of s.items) {
      if (!obj(x) || !id(x.ref) || messageId(x.ref) || !id(x.body) || x.active !== true || x.room !== s.room ||
          x.module !== area || x.space !== space || !by(x.at,x.publish) || !by(x.publish,end)) continue
      if (space === 'personal') {
        if (x.kind !== 'private' || !matches(x.owner,t)) continue
      } else if (g.role === 'guest') {
        if (x.kind !== 'excerpt' || !matches(x.link,t) || x.approved !== true) continue
      } else if (x.kind === 'public') {
        if (x.approved !== true || g.public !== true) continue
      } else if (x.kind === 'lesson') {
        if (x.party !== g.party || g.lessons !== true || x.approved !== true ||
            g.role === 'observer' || !['pre','post','drill'].includes(s.phase)) continue
      } else continue
      list.push({ref:x.ref,kind:x.kind,body:x.body})
    }
    return list
  }

  function view(s,t,cut = s?.clock,opts = {}) {
    const g = current(s,t)
    if (!g || !obj(opts)) return fail()
    if (!stamp(cut) || !(by(cut,s.clock) || (cut.ms === s.clock.ms && cut.seq == null))) return fail('CUTOFF')
    if (!Array.isArray(s.items) || !Array.isArray(s.messages) || !Array.isArray(s.seals)) return fail()
    const {space='team',module:area='simulation',offset=0,limit=10} = opts
    if (!nat(offset) || !pos(limit) || limit > 100 ||
        Object.keys(opts).some(k => !['space','module','offset','limit'].includes(k))) return fail('INVALID')
    if (!modules.includes(area) || !g.modules.includes(area) ||
        !(space === 'team' || (space === 'personal' && g.personal === true && !['guest','observer'].includes(g.role)))) return fail()
    const team = space === 'team' && area === 'simulation'
    const inbox = team && g.role === 'seat' ? s.messages.map(m => receipt(s,m,t,cut)).filter(Boolean) : []
    const published = visible(s,g,t,cut,space,area)
    const own = team && g.role === 'seat' && s.phase === 'drill' &&
      one(s.seals,x => matches(x.actor,t) && by(x.at,cut))
    const sealed = own && id(own.move) ? own.move : null
    const guidance = team ? card(s,g,t,cut) : null
    const actions = []
    if (team && windowOpen(s,g) && (g.role !== 'seat' || guidance)) actions.push('guide')
    if (team && g.role === 'seat' && s.phase === 'drill' && !sealed) actions.push('seal')
    if (team && ['pre','post','drill'].includes(s.phase)) {
      if (g.role === 'manager') actions.push('manage')
      if (g.role === 'coach') actions.push('draft')
      if (g.role === 'reviewer') actions.push('review')
      if (g.role === 'leader') actions.push('publish')
    }
    const rows = [...published,...inbox]
    const page = rows.slice(offset,offset+limit).map(x => x.ref)
    const unread = inbox.filter(x => x.stage === 'delivered').length
    const origins = {published:'source',inbox:'participant',guidance:'program',hints:'program',export:'source'}
    const outputs = {published,inbox,sealed,guidance,actions,page,total:rows.length,unread,origins,
      hints:guidance ? [guidance.text] : [],sound:false,denial:null}
    // Visible timeline marker only. Never a cache key or write precondition.
    const version = JSON.stringify([t.room,t.version,t.id,t.epoch,area,space,
      rows.map(x => [x.ref,x.stage ?? x.kind]),sealed !== null,guidance?.version ?? null])
    return {ok:true,...outputs,version,cache:'no-store',export:g.export === true && g.role === 'seat' ?
      published.filter(x => x.kind === 'lesson').map(x => ({ref:x.ref,body:x.body})) : []}
  }

  // Re-resolve every reference, never reuse the previous response body.
  function read(s,t,ref,op,cut = s?.clock,opts = {}) {
    const v = view(s,t,cut,opts)
    if (!v.ok || !id(ref) || !['detail','fragment','retry','reopen','link','export'].includes(op)) return fail()
    const row = one(op === 'export' ? v.export : [...v.published,...v.inbox],x => x.ref === ref)
    return row ? {ok:true,row} : fail()
  }

  // One independent vote per exercise seat. Only the coordinator can advance the set.
  const mover = (s,g) => s.lineup.filter(x => x?.party === g.party).at(-1)?.seat === g.id
  function seal(s,t,move) {
    const g = current(s,t)
    if (s?.phase !== 'drill' || g?.role !== 'seat' || !g.modules.includes('simulation') ||
        !Array.isArray(s.seals) || !['hold','switch','rush','delay','feint','withdraw','refuse','claim'].includes(move)) return fail()
    if (!mover(s,g) && move !== 'hold') return fail('REPLAN')
    const prior = one(s.seals,x => matches(x.actor,t))
    if (prior) return prior.move === move ? snapshot(s) : fail('SEALED')
    const next = snapshot(s)
    next.seals.push({actor:cp(t),move,at:cp(s.clock)})
    return next
  }

  function advance(s) {
    if (s?.phase !== 'drill' || !Array.isArray(s.lineup) || !s.lineup.length || !Array.isArray(s.seals) ||
        !distinct(s.lineup.map(x => x?.seat)) || !s.lineup.every(x => id(x.party))) return fail()
    const votes = []
    for (const {seat,party} of s.lineup) {
      const vote = one(s.seals,x => x.actor?.id === seat)
      if (!vote) return fail('WAIT')
      const g = current(s,vote.actor)
      if (g?.role !== 'seat' || g.party !== party || !g.modules.includes('simulation') ||
          !by(vote.at,s.clock) || !seal(s,vote.actor,vote.move).ok) return fail()
      votes.push({party,seat,move:vote.move})
    }
    if (votes.length !== s.seals.length) return fail()
    // This explicit exercise nominates one mover per party. Other seats can only hold.
    const parties = [...new Set(votes.map(x => x.party))]
    const root = sim.base(parties)
    root.operators = parties.map(party => ({party,seat:votes.filter(x => x.party === party).at(-1).seat}))
    root.origin = s.binding
    root.revision = s.version
    const plan = {...sim.sample(),ack:null}
    let b = sim.fork(root,'joint',{plan,ops:[]})
    for (const {party,seat,move} of votes) {
      if (!root.operators.some(x => x.seat === seat)) {
        if (move !== 'hold') return fail('REPLAN')
      } else b = sim.seal(b,party,move,1)
      if (!b.ok) return fail('REPLAN')
    }
    return sim.advance(b)
  }

  function create(room,space,version,fixture) {
    if (room?.ok !== true || !id(space) || !pos(version)) return fail('INVALID')
    const v = event.read(room)
    if (v.status !== 'ready' || v.ended !== false || !Array.isArray(v.lineup) ||
        !distinct(v.lineup.map(x => x.player)) || v.lineup.some(x => staff.includes(x.seat)) ||
        room.parties.some(p => !v.lineup.some(x => x.party === p.id))) return fail('RECHECK')
    const {edition,series} = room.raw.format.event
    const roomKey = JSON.stringify([fixture,space,edition,series,v.game,v.starts.at(-1)?.id ?? null])
    const party = room.parties[0].id
    function grant(who,role,person,party) {
      const seat = role === 'seat'
      const internal = !['observer','guest'].includes(role)
      return {id:who,role,person,party,epoch:1,since:0,sinceSeq:0,expires:110000,member:role !== 'guest',
        control:seat,observe:role === 'observer',active:true,source:true,
        modules: internal ? [...modules] : ['simulation'],personal:internal,public:role !== 'guest',
        export:seat,lessons:['seat','leader','coach','reviewer','student'].includes(role),
        guidance:['seat','leader','coach'].includes(role),send:seat,receive:seat}
    }
    const grants = [...v.lineup.map(x => grant(x.seat,'seat',x.player,x.party)),
      ...staff.map(role => grant(role,role,'demo-'+role,party))]
    if (!distinct(grants.map(x => x.person))) return fail('RECHECK')
    const relations = room.parties.flatMap(a => room.parties.filter(b => b.id !== a.id)
      .map(b => ({from:a.id,to:b.id,ally:false,share:false,epoch:1,changed:point(0,0),enabled:false})))
    const s = {ok:true,room:roomKey,version,phase:'drill',open:true,online:true,clock:point(105001,9),
      event:v,lineup:cp(v.lineup),grants,delay:5000,sharing:true,team:true,relations,
      channels:{sharing:initial(),team:initial()},
      policy:{pre:false,play:false,drill:false,post:false},
      window:{authorized:true,between:false,finalized:false,shared:false,paused:false},
      planVersion:1,guideEpoch:1,guideReceipt:null,guideClosed:false,sharedOnce:false,card:null,messages:[],items:[],seals:[]}
    s.origin = cp({format:room.raw.format,parties:room.raw.parties,log:room.raw.state.log})
    s.binding = bound(s)
    const a = v.lineup[0].seat, b = v.lineup.filter(x => x.party === party)[1]?.seat
    if (fixture && b) {
      s.messages.push({ref:'m1',active:true,phase:'drill',from:ticket(s,a),to:ticket(s,b),body:'乙换线',
        sharingEpoch:1,teamEpoch:1,relationEpoch:null,
        sent:point(100000,0),due:104000,delivered:point(104000,1),received:point(104000,2),confirmed:point(104000,3)})
      s.card = {guideEpoch:1,from:ticket(s,'coach'),to:ticket(s,b),phase:'drill',purpose:'guide',approved:true,
        version:1,publicOnly:true,rights:true,issued:point(100000,0),until:109000,
        ...program('hold'),explanation:'timeout'}
      s.guideReceipt=issuedCopy(s)
    }
    function item(ref,kind,body,extra={}) {
      return {room:s.room,ref,kind,body,active:true,approved:true,at:point(100000,0),
        publish:point(100000,0),module:'simulation',space:'team',...extra}
    }
    s.items = [item('p1','public','第一轮开始')]
    if (fixture) s.items.push(item('l1','lesson','核对席位',{party}),
      item('g1','excerpt','公开节选',{link:ticket(s,'guest')}),
      item('n1','private','本人评议',{owner:ticket(s,b ?? a),space:'personal'}),
      item('d1','draft','未审草稿',{approved:false}),
      ...modules.slice(0,-1).map(area => item(area,'public','合成入口 '+area,{module:area})))
    return controlled(s)
  }
  const exercise = (room,space='local',version=1) => create(room,space,version,false)
  function sample(kind='tri') {
    if (!['duel','asym','tri'].includes(kind)) return fail('INVALID')
    return create(core.open(event.sample(kind)),'sample',1,true)
  }
  const team = Object.freeze({guide,program,issue,canSend,ticket,view,read,report,collect,revoke,reissue,channel,resume,relate,seal,advance,exercise,sample,sameOrigin})
  ;(globalThis.WR ??= {}).team = team
  if (node) module.exports = team
})()
