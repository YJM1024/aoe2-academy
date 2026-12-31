// G · Synthetic host calculations only. B owns outcomes. F owns live access.
// All projections below are new values. Neither a decision nor a receipt writes to B.
(() => {
  'use strict'
  const get = name => typeof module !== 'undefined' && module.exports
    ? require('./' + name + '.js') : globalThis.WR[name]
  const A = get('core'), B = get('event'), D = get('planning'), E = get('simulate')
  const obj = x => x !== null && typeof x === 'object' && !Array.isArray(x)
  const has = (o,k) => Object.prototype.hasOwnProperty.call(o,k)
  const id = x => typeof x === 'string' && x.trim() === x && x.length > 0
  const uint = n => Number.isSafeInteger(n) && n >= 0
  const list = a => Array.isArray(a) && Object.keys(a).length === a.length
  const keys = (x,names) => obj(x) && Object.keys(x).every(k => names.includes(k))
  const exact = (x,names) => keys(x,names) && names.every(k => has(x,k))
  const clone = x => JSON.parse(JSON.stringify(x))
  const error = (path,code='INVALID') => ({ok:false,errors:[{path,code}]})
  function same(x,y) {
    if (x === y) return true
    if (!x || !y || typeof x !== 'object' || typeof y !== 'object' ||
        Array.isArray(x)!==Array.isArray(y)) return false
    const xs = Object.keys(x)
    return xs.length === Object.keys(y).length && xs.every(k => has(y,k) && same(x[k],y[k]))
  }
  const knownRoom = room => room?.ok === true && obj(room.raw) && Array.isArray(room.parties) &&
    Array.isArray(room.conflicts) && Array.isArray(room.unknown) && obj(room.state) && obj(room.format)
  const point = t => exact(t,['ms','seq']) && uint(t.ms) && uint(t.seq)
  const before = (x,y) => x.ms < y.ms || x.ms === y.ms && x.seq <= y.seq

  // Retain the public opening D projection out of band. No raw evidence, seat view or
  // editable client copy is used to recover history. A cold load needs a new host binding.
  const archive = new WeakMap(), openings = new WeakMap()
  // A matching revision count is only a consistency check. Both writes require
  // B's live opening object. Earlier receipts stay readable after the window shuts.
  const direct = (room,b) => typeof B.openingEligible === 'function' &&
    B.openingEligible(room) === true && b.status === 'ready' && b.node === 'play' &&
    room.revision === room.raw.state.log.length + 1 && room.state.gameMs === 0 &&
    new Set(room.raw.state.log.map(a => a.id)).size === room.raw.state.log.length &&
    point(room.state.cut) && b.starts.length === 1 && !b.starts[0].resumes.length &&
    room.raw.state.log.at(-1).id === b.starts[0].id && A.view(room,b.lineup[0].seat).ok
  function descended(room,source) {
    // An ancestry check must never advance the shared opening window.
    return typeof A.descends === 'function' && A.descends(room,source) === true
  }
  function freeze(room,o={}) {
    if (!knownRoom(room) || !keys(o,['party','sim'])) return error('freeze')
    const b = B.read(room)
    if (!direct(room,b) || b.game !== 1) return error('opening','WINDOW')
    const party = has(o,'party') ? o.party : room.parties[0].id
    if (!room.parties.some(p => p.id === party)) return error('party')
    const byParty = openings.get(room) ?? new Map()
    const prior = byParty.get(party)
    if (prior) return same(prior.sim,o.sim) ? prior.receipt : error('opening','ID_REUSE')
    const d = D.read(room,{...o,mode:'deep'})
    if (!d.ok) return d
    const {edition,series} = room.raw.format.event
    const key = Object.freeze({edition,series,slot:b.game,start:b.starts[0].id,party:d.party})
    const receipt = Object.freeze({ok:true,key})
    archive.set(receipt,{room,plan:clone(d)})
    byParty.set(party,{sim:has(o,'sim') ? clone(o.sim) : undefined,receipt})
    openings.set(room,byParty)
    return receipt
  }
  function historical(room,o,b,party) {
    const saved = archive.get(o.first)
    if (!saved || party !== saved.plan.party || !point(room.state.cut) ||
        !before(saved.plan.cut,room.state.cut)) return null
    const original = saved.room.raw
    if (!same(room.raw.format,original.format) || !same(room.raw.parties,original.parties) ||
        !same(room.raw.state.log.slice(0,original.state.log.length),original.state.log)) return null
    if (!descended(room,saved.room)) return null
    return {plan:clone(saved.plan),validStart:b.results[0].start === o.first.key.start}
  }

  // Synthetic, separate post-match permission. Use F's state bound to the final
  // start. Dynamic removal, expiry, substitution and module rights still apply.
  function archiveAllowed(room,b,o,party) {
    if (!b.ended || !exact(o.archive,['state','ticket'])) return false
    const {state:s,ticket:t} = o.archive, last = b.results.at(-1)
    if (s?.phase !== 'post' || !obj(t) || t.party !== party || t.role !== 'seat' ||
        !get('team').sameOrigin(s,room) ||
        s.room !== JSON.stringify([false,'local',last.edition,last.series,last.slot,last.start]) ||
        (o.viewer != null && o.viewer !== t.id) || !same(s.lineup,last.lineup) ||
        s.event?.game !== last.slot || !list(s.event.starts) || s.event.starts.at(-1)?.id !== last.start ||
        s.event.map !== last.map || !same(s.event.picks,last.picks) || !same(s.event.lineup,last.lineup) ||
        !same(s.event.results,b.results.slice(0,-1)) ||
        !last.lineup.some(x => x.party === party && x.seat === t.id && x.player === t.person)) return false
    const f = get('team').view(s,t)
    return f.ok && f.published.some(x => x.kind === 'lesson' && x.ref === 'g-review')
  }

  // publicRefs is the host's current *public* catalogue for this exercise, not a
  // list of requested private items. An entitlement alone does not make an item public.
  function publicPlan(room,o,party) {
    const {viewer=null,context=null,publicRefs=[]} = o
    if (!list(publicRefs) || !publicRefs.every(id) || new Set(publicRefs).size !== publicRefs.length)
      return error('publicRefs')
    const visible = viewer === null ? {ok:true,evidence:[]} : A.view(room,viewer)
    if (!visible.ok) return visible
    const allow = new Set(visible.evidence.filter(x => publicRefs.includes(x.id)).map(x => x.id))
    const evidence = room.state.evidence.filter(x => allow.has(x.id))
    const projected = A.open({...room.raw,state:{...room.raw.state,evidence}})
    if (!projected.ok) return projected
    return D.read(projected,{party,viewer,context,sim:o.sim,mode:'deep'})
  }
  function read(room,o={}) {
    if (!knownRoom(room) || !keys(o,['first','party','sim','coach','archive','viewer','context','publicRefs']))
      return error('read')
    const b = B.read(room)
    if (!b.ok) return b
    const out = {ok:true,outcome:b,guide:false,first:null,firstActive:null,next:null}
    const party = has(o,'party') ? o.party : room.parties[0].id
    const review = archiveAllowed(room,b,o,party)
    const window = get('team').guide(b,o.coach) === true
    if (!review && !window) return out
    if (!room.parties.some(p => p.id === party)) return error('party')
    if (window) {
      // No fallback to a cached card on a failed scenario check.
      if (!E.check(o.sim).ok) return out
      const next = publicPlan(room,o,party)
      if (!next.ok) return next
      if (next.status !== 'ready' || !next.plans.length) return out
      out.guide = true
      out.next = next
    }
    const opening = historical(room,o,b,party)
    if (opening) {
      out.first = opening.plan
      out.firstActive = opening.validStart
    }
    return out
  }

  // One pre-registered decision per row. Evaluate recommendations only on the exact
  // game, occupant and executed path. No link to a practice branch or an unplayed line.
  const paths = ['relief','hold','fortify']
  const decisions = ['adopt','reject','miss','none','unknown']
  const action = v => v === null || paths.includes(v)
  const registrations = new WeakMap(), byStart = new WeakMap()
  function register(room,manifest) {
    if (!knownRoom(room) || !list(manifest) || !manifest.length) return error('manifest')
    const b = B.read(room)
    if (!direct(room,b)) return error('manifest','WINDOW')
    const prior = byStart.get(room)
    if (prior) return same(prior.manifest,manifest) ? prior.receipt : error('manifest','ID_REUSE')
    const {edition,series} = room.raw.format.event
    const ids = new Set(), units = new Set()
    for (const [i,m] of manifest.entries()) {
      if (!exact(m,['id','edition','series','slot','start','party','seat','player','at','advice']) ||
          !id(m.id) || m.edition !== edition || m.series !== series || m.slot !== b.game ||
          m.start !== b.starts[0].id || !id(m.player) || !same(m.at,room.state.cut) || !action(m.advice) ||
          !b.lineup.some(p => p.party === m.party && p.seat === m.seat && p.player === m.player))
        return error('manifest.' + i)
      const unit = JSON.stringify([m.slot,m.start,m.party,m.seat,m.at.ms,m.at.seq])
      if (ids.has(m.id) || units.has(unit)) return error('manifest.' + i,'DUPLICATE')
      ids.add(m.id)
      units.add(unit)
    }
    const receipt = Object.freeze({ok:true,edition,series,slot:b.game,start:b.starts[0].id})
    const saved = {manifest:clone(manifest),room,receipt}
    registrations.set(receipt,saved)
    byStart.set(room,saved)
    return receipt
  }
  function cohort(room,registration,observations) {
    if (!knownRoom(room) || !list(observations)) return error('cohort')
    const saved = registrations.get(registration), b = B.read(room)
    if (!saved || !b.results || !descended(room,saved.room) ||
        !point(room.state.cut) || !before(saved.room.state.cut,room.state.cut) ||
        !same(saved.room.raw.format,room.raw.format) || !same(saved.room.raw.parties,room.raw.parties) ||
        !same(room.raw.state.log.slice(0,saved.room.raw.state.log.length),saved.room.raw.state.log))
      return error('outcome','UNVERIFIED')
    const manifest = saved.manifest, ids = new Map(manifest.map(m => [m.id,m])), evidence = new Map()
    for (const [i,row] of observations.entries()) {
      const m = ids.get(row?.id)
      if (!m || !exact(row,['id','choice','actual','reason','source']) || !decisions.includes(row.choice) ||
          !action(row.actual) || !id(row.reason) || !id(row.source) ||
          (m.advice === null ? row.choice !== 'none' : row.choice === 'none'))
        return error('observations.' + i)
      if (evidence.has(row.id)) return error('observations.' + i,'DUPLICATE')
      evidence.set(row.id,row)
    }
    const rows = manifest.map(m => {
      const r = evidence.get(m.id)
      const slot = b.results.find(x => x.slot === m.slot && x.start === m.start)
      const member = slot?.lineup.some(p => p.party === m.party && p.seat === m.seat && p.player === m.player)
      const choice = r?.choice ?? 'lost'
      const deviation = m.advice && r?.actual ? r.actual !== m.advice : null
      const eligible = choice === 'adopt' && deviation === false && member
      const result = member ? {confirmation:slot.confirmation,winner:slot.winner} : null
      const label = eligible ? slot.winner === null ? 'draw' : slot.winner === m.party ? 'win' : 'loss' : null
      return {...m,choice,actual:r?.actual ?? null,reason:r?.reason ?? null,source:r?.source ?? null,
        deviation,result,label}
    })
    const count = predicate => rows.filter(predicate).length
    return clone({ok:true,rows,total:manifest.length,offered:count(x => x.advice !== null),
      choices:Object.fromEntries([...decisions,'lost'].map(k => [k,count(x => x.choice===k)])),
      deviated:count(x => x.deviation===true),unresolved:count(x => x.result===null),
      labelled:count(x => x.label!==null)})
  }

  // P10. The first two rows set a continuous budget of 80 then 20 wood. Arrival
  // means presence by the checkpoint, reply is an explicit scenario, not a prior.
  const promise = [
    {phase:'出发',spent:80,by:312000,reply:'换线'},
    {phase:'交接',spent:20,by:330000,reply:'换线'},
    {phase:'复位',spent:0,by:352000,reply:'回撤'}
  ]
  const replies = ['换线','回撤','拒战','转向']
  function sample() {
    const F = get('team'), state = F.sample('asym')
    return {state,ticket:F.ticket(state,'A2'),cut:{ms:104000,seq:3},
      choice:'adopt',actual:'relief',observed:[
        {phase:'出发',spent:80,at:311000,reply:'换线',source:'观察-1'},
        {phase:'交接',spent:20,at:331000,reply:'换线',source:'观察-2'},
        {phase:'复位',spent:0,at:350000,reply:'回撤',source:'观察-3'}
      ]}
  }
  // Separate P08 service clock. It is never subtracted from a game timestamp.
  function review(input) {
    if (!exact(input,['state','ticket','cut','choice','actual','observed']) || !point(input.cut) ||
        !decisions.slice(0,3).includes(input.choice) || !action(input.actual) || !list(input.observed))
      return error('review')
    const F = get('team')
    const f = F.view(input.state,input.ticket,input.cut)
    if (!f.ok || input.state.phase !== 'drill' || input.ticket.id !== 'A2' ||
        input.ticket.role !== 'seat' || input.ticket.party !== 'A' ||
        input.ticket.person !== 'person-A2' || input.ticket.room !== F.sample('asym').room ||
        !f.published.some(x => x.kind === 'lesson' && x.ref === 'l1')) return error('review','DENIED')
    const message = f.inbox.filter(m => m.ref === 'm1')
    if (message.length > 1) return error('review','DENIED')
    const received = message[0]?.received ?? null, confirmed = message[0]?.confirmed ?? null
    const evidence = new Map()
    for (const [i,row] of input.observed.entries()) {
      if (!exact(row,['phase','spent','at','reply','source']) || !id(row.source) ||
          !promise.some(p => p.phase===row.phase) || evidence.has(row.phase) ||
          !(row.spent === null || uint(row.spent)) || !(row.at === null || uint(row.at)) ||
          !(row.reply === null || replies.includes(row.reply))) return error('observed.'+i)
      evidence.set(row.phase,row)
    }
    let committed = 0, spent = 0, latest = null, complete = true, firstDifference = null
    const attribution = new Set()
    const adopted = input.choice === 'adopt'
    if (!adopted) attribution.add(input.choice === 'reject' ? '已否决' : '遗漏')
    if (!confirmed) attribution.add('协作待核')
    const stages = []
    for (const claim of promise) {
      const r = evidence.get(claim.phase)
      if (r?.at != null) {
        if (latest !== null && r.at < latest) return error('observed.at','ORDER')
        latest = r.at
      }
      committed += claim.spent
      spent = spent !== null && r?.spent != null ? spent + r.spent : null
      if (spent !== null && !uint(spent)) return error('observed.spent','OVERFLOW')
      const diff = [], gaps = []
      for (const [field,match] of [['spent',r?.spent === claim.spent],['at',r?.at <= claim.by],
        ['reply',r?.reply === claim.reply]]) {
        if (r?.[field] == null) gaps.push(field)
        else if (!match) diff.push(field)
      }
      if (gaps.length) {
        complete = false
        attribution.add('证据不足')
      }
      if (diff.includes('reply')) attribution.add('判断假设不符')
      if (adopted && diff.some(k => k !== 'reply')) attribution.add('执行差异')
      if (adopted && complete && !firstDifference && diff.length) firstDifference = claim.phase
      stages.push({phase:claim.phase,claim,observed:r ?? null,committed,spent,gaps,diff})
    }
    const status = !adopted ? 'uncommitted' : firstDifference ? 'located' : complete ? 'aligned' : 'unknown'
    const lesson = {question:'何时该放弃接手？',checks:['是否实收并确认','剩余行程能否赶上交接','退路是否仍可用'],
      transfer:'换未见地图，独立决定接手或留守，再核依据与停止条件。'}
    return clone({ok:true,synthetic:true,advice:'relief',receipt:{received,confirmed,
      body:received ? message[0].body : null},choice:input.choice,actual:input.actual,
      deviation:input.actual === null ? null : input.actual !== 'relief',
      stages,status,firstDifference,attribution:[...attribution],lesson})
  }

  // A synthetic, host-only check at one return edge. A child never receives the frame.
  function back(anchor,current) {
    const fields = ['origin','build','revision','start','at','view','camera','object','focus','epoch']
    const valid = a => exact(a,fields) && ['origin','build','start','view','focus'].every(k => id(a[k])) &&
      uint(a.revision) && a.revision > 0 && uint(a.epoch) && a.epoch > 0 && point(a.at) &&
      exact(a.camera,['x','y','scale']) && Number.isFinite(a.camera.x) && Number.isFinite(a.camera.y) &&
      Number.isFinite(a.camera.scale) && a.camera.scale > 0 &&
      exact(a.object,['id','generation']) && id(a.object.id) && uint(a.object.generation)
    if (!exact(current,['authorized','anchor']) || current.authorized !== true ||
        !valid(anchor) || !valid(current.anchor) || !same(anchor,current.anchor)) return error('return','UNAVAILABLE')
    return {ok:true,anchor:clone(anchor)}
  }
  const api = Object.freeze({freeze,read,register,cohort,sample,review,back})
  ;(globalThis.WR ??= {}).evaluation = api
  if (typeof module !== 'undefined' && module.exports) module.exports = api
})()
