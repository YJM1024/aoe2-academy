// E · Offline counterfactuals. Only seatView is a player projection. No engine or official score writer.
(() => {
  'use strict'
  const obj = x => x !== null && typeof x === 'object' && !Array.isArray(x)
  const text = x => typeof x === 'string' && x.trim() === x && x.length > 0
  const natural = x => Number.isSafeInteger(x) && x >= 0
  const bool = x => typeof x === 'boolean'
  const has = (o, k) => Object.prototype.hasOwnProperty.call(o, k)
  const list = xs => Array.isArray(xs) && Object.keys(xs).length === xs.length
  const pair = xs => list(xs) && xs.length === 2 && natural(xs[0]) && natural(xs[1]) && xs[0] <= xs[1]
  const fail = (code, path) => ({ok:false, codes:[code], path})
  class Fault extends Error {
    constructor(code, path) { super(code); this.result = fail(code, path) }
  }
  function need(test, path, code = 'INVALID') {
    if (!test) throw new Fault(code, path)
  }
  function attempt(fn) {
    try { return fn() } catch (e) {
      if (e instanceof Fault) return e.result
      throw e
    }
  }
  function copy(x, path = '$', seen = new Set()) {
    if (x === null || bool(x) || typeof x === 'string' || Number.isFinite(x)) return x
    need((list(x) || obj(x)) && !seen.has(x), path)
    seen.add(x)
    const out = Array.isArray(x) ? Array.from(x, (v, i) => copy(v, path + '.' + i, seen))
      : Object.fromEntries(Object.entries(x).map(([k,v]) => [k,copy(v, path + '.' + k, seen)]))
    seen.delete(x)
    return out
  }
  function equal(a, b) {
    if (a === b) return true
    if (!a || !b || typeof a !== 'object' || typeof b !== 'object' || Array.isArray(a) !== Array.isArray(b)) return false
    return Object.keys(a).length === Object.keys(b).length && Object.keys(a).every(k => has(b,k) && equal(a[k], b[k]))
  }
  function add(a, b) {
    need(natural(a + b), 'sum', 'OVERFLOW')
    return a + b
  }
  const excess = (amount, capacity) => Math.max(0, amount - capacity)
  const layer = 'hypothesis'

  // Editable S1 topology. Times are given per directed edge, never inferred from pixels.
  function board() {
    return {
      nodes:[{id:'home',x:10,y:80}, {id:'reserve',x:35,y:25}, {id:'front',x:90,y:42}],
      edges:[
        {from:'home',to:'front',open:true,travel:[18000,18000],crowd:[0,0],exposure:'open',source:'synthetic-main'},
        {from:'home',to:'reserve',open:true,travel:[4000,4000],crowd:[0,0],exposure:'covered',source:'synthetic-link'},
        {from:'reserve',to:'front',open:true,travel:[18000,18000],crowd:[0,0],exposure:'partial',source:'synthetic-side'}
      ],
      marks:[{seat:'A2',node:'home',at:308000}],
      path:['home','front'], depart:308000, deadline:330000
    }
  }
  function trace(m) {
    need(obj(m) && list(m.nodes) && list(m.edges) && list(m.marks) && list(m.path) && m.path.length >= 2, 'map')
    need(natural(m.depart) && natural(m.deadline), 'map.time')
    const nodes = new Set(), edges = new Map()
    m.nodes.forEach((n, i) => {
      need(obj(n) && text(n.id) && !nodes.has(n.id) && Number.isFinite(n.x) && Number.isFinite(n.y), 'nodes.' + i)
      nodes.add(n.id)
    })
    m.marks.forEach((v, i) => need(obj(v) && text(v.seat) && nodes.has(v.node) && natural(v.at), 'marks.' + i))
    m.path.forEach((v, i) => need(nodes.has(v), 'path.' + i))
    m.edges.forEach((e,i) => {
      const p = 'edges.' + i
      need(obj(e) && nodes.has(e.from) && nodes.has(e.to) && e.from !== e.to, p)
      const key = JSON.stringify([e.from,e.to])
      need(!edges.has(key), p, 'DUPLICATE')
      need(e.open == null || bool(e.open), p + '.open')
      need(e.source == null || text(e.source), p + '.source')
      need(e.travel == null || pair(e.travel), p + '.travel')
      need(e.crowd == null || pair(e.crowd), p + '.crowd')
      need(e.exposure == null || text(e.exposure), p + '.exposure')
      edges.set(key,e)
    })
    const segments = []
    let arrival = [m.depart, m.depart]
    const codes = new Set()
    for (let i = 1; i < m.path.length; i++) {
      const from = m.path[i-1], to = m.path[i], e = edges.get(JSON.stringify([from,to]))
      const code = e?.open === false && e.source ? 'BLOCKED'
        : !e?.open || !e.source || !e.travel || !e.crowd ? 'UNKNOWN' : null
      if (code) codes.add(code)
      const duration = code ? null : e.travel.map((v,k) => add(v, e.crowd[k]))
      arrival = duration && arrival ? duration.map((v,k) => add(v, arrival[k])) : null
      segments.push({from,to,code,duration,arrival,exposure:e?.exposure ?? null,source:e?.source ?? null})
    }
    if (arrival && arrival[1] > m.deadline) codes.add(arrival[0] > m.deadline ? 'LATE' : 'RISK')
    const latest = arrival ? m.deadline - (arrival[1] - m.depart) : null
    return {ok:!codes.size,layer,codes:[...codes],segments,arrival,latest,
      slack:arrival ? m.deadline - arrival[1] : null}
  }
  const route = m => attempt(() => trace(copy(m)))

  function sample() {
    return {wood:100,costs:[80],capacity:60,load:60,depart:308000,deadline:330000,
      travel:[18000,18000],geometry:true,route:'main',ack:308000,third:false,retreat:false}
  }
  // One exercise timeline. Explicit custom timelines need proof of order at a tie.
  function receipt(q) {
    if (q.ack === 'solo') return 'solo'
    const s = has(q,'signal') ? q.signal : {sent:300000,delivered:306000,received:308000,seq:[0,1,2,3,4]}
    need(obj(s), 'signal')
    const order = s.seq
    need(order === undefined || (list(order) && order.length === 5 && order.every(v => v === null || natural(v))), 'signal.seq')
    const at = [s.sent,s.delivered,s.received,q.ack,q.depart]
    need(at.every(v => v === null || natural(v)), 'signal.time')
    const stage = ['none','sent','delivered','received','confirmed']
    for (let i = 0; i < 4; i++) {
      if (at[i] === null || at[i] > q.depart || (at[i] === q.depart &&
          !(natural(order?.[i]) && natural(order?.[4]) && order[i] < order[4]))) return stage[i]
      if (i > 0 && (at[i] < at[i-1] || (at[i] === at[i-1] &&
          !(natural(order?.[i-1]) && natural(order?.[i]) && order[i-1] < order[i])))) return stage[i]
    }
    return 'confirmed'
  }
  function evaluate(q) {
    need(obj(q),'request')
    for (const k of ['wood','capacity','load','depart','deadline']) need(natural(q[k]),k)
    for (const k of ['third','retreat','geometry']) need(bool(q[k]),k)
    need(list(q.costs) && q.costs.length && q.costs.every(natural), 'costs')
    need(pair(q.travel), 'travel')
    need(['main','detour','blocked','unknown'].includes(q.route), 'route')
    need(q.ack === 'solo' || q.ack === null || natural(q.ack), 'ack')
    const map = board()
    map.depart = q.depart
    map.deadline = q.deadline
    map.marks[0].at = q.depart
    if (q.route === 'detour') map.path.splice(1,0,'reserve')
    map.edges[0].travel = map.edges[2].travel = [...q.travel]
    if (q.route === 'blocked') map.edges[0].open = false
    if (q.route === 'unknown') map.edges = []
    if (!q.geometry) for (const e of map.edges) { e.source = null; e.travel = null }
    if (q.third) map.edges[1].open = false
    const r = trace(map), codes = [...r.codes], stage = receipt(q)
    const cost = q.costs.reduce(add,0)
    const shortage = excess(cost,q.wood), overload = excess(q.load,q.capacity)
    if (shortage) codes.push('WOOD')
    if (overload) codes.push('OVERLOAD')
    if (!['confirmed','solo'].includes(stage)) codes.push('ACK')
    if (q.retreat) codes.push('RETREAT')
    return {...r,ok:!codes.length,codes,map,stage,cost,shortage,overload,
      remaining:codes.length ? q.wood : q.wood - cost,
      fallback:q.third || q.retreat ? 'home' : 'reserve',
      duty:q.retreat ? 'restore' : codes.length ? 'retain' : 'handoff'}
  }
  const check = q => attempt(() => evaluate(copy(q)))

  // S2. Replay a single branch in proven order. Rejections never generate stock.
  function account(owner, kind, amount) { return {owner,kind,amount} }
  function book() {
    return {accounts:[account('A','wood',100)],limits:[account('A2','attention',60)],
      transfers:[],ops:[]}
  }
  function process(b) {
    need(obj(b) && list(b.ops) && list(b.transfers), 'book')
    const key = (owner,kind) => JSON.stringify([owner,kind])
    function index(rows, path) {
      need(list(rows),path)
      const map = new Map()
      rows.forEach((v,i) => {
        need(obj(v) && text(v.owner) && text(v.kind) && natural(v.amount),path+'.'+i)
        const id = key(v.owner,v.kind)
        need(!map.has(id),path+'.'+i,'DUPLICATE')
        map.set(id,{...account(v.owner,v.kind,v.amount),min:v.amount})
      })
      return map
    }
    const funds = index(b.accounts,'accounts'), slots = index(b.limits,'limits')
    const rights = new Set()
    b.transfers.forEach((v,i) => {
      need(obj(v) && text(v.from) && text(v.to) && text(v.kind) && bool(v.cancel) && v.from !== v.to, 'transfers.'+i)
      const id = JSON.stringify([v.from,v.to,v.kind])
      need(!rights.has(id),'transfers.'+i,'DUPLICATE')
      rights.add(id)
    })
    const seen = new Map(), active = new Map(), rows = [], codes = new Set()
    let previous = null
    function expire(at) {
      for (const [id,v] of active) if (v.until != null && v.until <= at) {
        v.source.amount = add(v.source.amount,v.amount)
        active.delete(id)
      }
    }
    for (const [i,v] of b.ops.entries()) {
      const path = 'ops.' + i
      need(obj(v) && text(v.id) && natural(v.at) && natural(v.seq) && text(v.type),path)
      if (seen.has(v.id)) {
        need(equal(seen.get(v.id),v),path+'.id','ID_CONFLICT')
        continue
      }
      need(!previous || previous.at < v.at || (previous.at === v.at && previous.seq < v.seq),path,'ORDER')
      previous = v
      seen.set(v.id,v)
      expire(v.at)
      const row = {id:v.id,at:v.at,seq:v.seq,type:v.type,ok:true}
      rows.push(row)
      const reject = (code,detail = {}) => { codes.add(code); Object.assign(row,{ok:false,code},detail) }
      if (v.type === 'tick') continue
      if (['cancel','receive','release','consume','drop'].includes(v.type)) {
        need(text(v.ref),path+'.ref')
        row.ref = v.ref
        const prior = active.get(v.ref)
        if (!prior) { reject('CLOSED'); continue }
        const type = {cancel:'send',receive:'send',release:'reserve',consume:'reserve',drop:'hold'}[v.type]
        if (prior.type !== type) { reject('REFERENCE'); continue }
        const {source,target,amount,loss,eta,cancel} = prior
        let changed = source
        if (v.type === 'receive') {
          if (v.at < eta) { reject('EARLY'); continue }
          changed = target
          changed.amount = add(changed.amount, amount - loss)
          Object.assign(row,{loss,credit:amount-loss})
        } else if (v.type === 'consume') {
          row.spent = amount // the reservation already reduced available stock
        } else {
          if (v.type === 'cancel' && !cancel) { reject('NO_REFUND'); continue }
          source.amount = add(source.amount,amount)
          row.released = amount
        }
        Object.assign(row,{owner:changed.owner,kind:changed.kind,after:changed.amount,min:changed.min})
        active.delete(v.ref)
        continue
      }
      need(['spend','reserve','send','hold','income'].includes(v.type),path+'.type')
      need(text(v.owner) && text(v.kind) && natural(v.amount) && v.amount > 0,path)
      const {id,type,owner,kind,amount} = v
      const source = (type === 'hold' ? slots : funds).get(key(owner,kind))
      Object.assign(row,{owner,kind,amount})
      if (!source) { reject('ACCOUNT'); continue }
      Object.assign(row,{before:source.amount,after:source.amount,min:source.min})
      if (type === 'income') {
        if (!text(v.source)) { reject('NO_SOURCE'); continue }
        row.after = source.amount = add(source.amount,amount)
        continue
      }
      const pending = {id,type,source,amount}
      if (type === 'send') {
        need(text(v.to) && natural(v.eta) && v.eta >= v.at && natural(v.loss) && v.loss <= amount, path+'.transfer')
        const grant = b.transfers.find(g => g.from === owner && g.to === v.to && g.kind === kind)
        if (!grant) { reject('NO_TRANSFER'); continue }
        const target = funds.get(key(v.to,kind))
        if (!target) { reject('ACCOUNT'); continue }
        Object.assign(pending,{target,loss:v.loss,eta:v.eta,cancel:grant.cancel})
        row.debit = amount
      }
      if (type === 'reserve' || type === 'hold') {
        need(natural(v.until) && v.until > v.at,path+'.until')
        pending.until = v.until
      }
      const shortage = excess(amount,source.amount)
      if (shortage) {
        delete row.debit
        reject(type === 'hold' ? 'CAPACITY' : 'FUNDS',
          {shortage,occupiedBy:[...active.values()].filter(x => x.source === source).map(x => x.id)})
        continue
      }
      row.after = source.amount -= amount
      row.min = source.min = Math.min(source.min,source.amount)
      if (type !== 'spend') active.set(id,pending)
    }
    return {ok:!codes.size,layer,codes:[...codes],rows,accounts:[...funds.values()],limits:[...slots.values()],
      active:[...active.keys()].map(id => seen.get(id))}
  }
  const ledger = b => attempt(() => process(copy(b)))

  // S3. Internal branch snapshots are coordinator-only. The synthetic drill publishes
  // strategic choices after the barrier, never the other side's stock or pending votes.
  function base(parties = ['A','B','C']) {
    return {origin:'demo/game1/start1',parent:'demo/cut300',revision:1,epoch:1,
      source:'synthetic',at:300000,parties:[...parties],transfers:[],limits:[],
      operators:arguments.length ? [] : [{party:'A',seat:'A2'},{party:'B',seat:'B1'},{party:'C',seat:'C1'}],
      accounts:parties.map(p => account(p,'wood',100))}
  }
  function focus(root,party,opponent) {
    return attempt(() => {
      validBase(root)
      const r = copy(root)
      need(r.parties.includes(party) && r.parties.includes(opponent) && party !== opponent, 'roles')
      r.parties = [party,opponent,...r.parties.filter(p => p !== party && p !== opponent)]
      return r
    })
  }
  function validBase(root) {
    need(obj(root) && text(root.origin) && text(root.parent) && text(root.source), 'base')
    for (const k of ['revision','epoch','at']) need(natural(root[k]),'base.'+k)
    need(list(root.parties) && root.parties.length >= 2 && root.parties.every(text) &&
      new Set(root.parties).size === root.parties.length,'base.parties')
    need(list(root.accounts) && list(root.limits) && list(root.transfers),'base.inventory')
    need(list(root.operators) && root.operators.every(o => obj(o) && root.parties.includes(o.party) && text(o.seat)) &&
      new Set(root.operators.map(o => o.seat)).size === root.operators.length &&
      new Set(root.operators.map(o => o.party)).size === root.operators.length,'base.operators')
  }
  function trial(root, ops) {
    return process({accounts:root.accounts,limits:root.limits,transfers:root.transfers,ops})
  }
  function timed(ops,id,at,data) {
    const last = ops.reduce((n,v) => v.at === at && natural(v.seq) ? Math.max(n,v.seq) : n,-1)
    const seq = add(last,1)
    return {id,at,seq,...data}
  }
  function start(root,id,scenario) {
    validBase(root)
    need(text(id),'id')
    need(obj(scenario) && list(scenario.ops),'scenario')
    const {plan,ops} = scenario
    evaluate(plan)
    need(plan.depart >= root.at && plan.deadline > root.at,'window')
    need(!plan.third || root.parties.length >= 3,'third')
    need(ops.every(v => obj(v) && v.at <= root.at && text(v.id) && !v.id.startsWith('@')), 'ops')
    const budget = trial(root,[...ops,timed(ops,'@0',root.at,{type:'tick'})])
    if (root.limits.some(x => ['attention','movement'].includes(x.kind)))
      need(root.operators.some(x => x.party === root.parties[0]),'base.operators','OPERATOR')
    const opening = root.accounts.find(x => x.owner === root.parties[0] && x.kind === 'wood')
    need(opening && opening.amount === plan.wood,'plan.wood','BASE_STOCK')
    return {ok:true,layer,id,root,scenario,round:1,clock:root.at,history:[],pending:[],ops:[...ops],budget,status:'active'}
  }
  function fork(root,id,scenario = {plan:sample(),ops:[]}) {
    return attempt(() => start(copy(root),id,copy(scenario)))
  }
  function active(b) {
    need(obj(b) && b.ok && b.status === 'active' && b.layer === layer && list(b.history) && list(b.pending), 'branch','CLOSED')
    validBase(b.root)
  }
  const actions = ['hold','support','switch','rush','delay','feint','withdraw','refuse','claim']
  function seat(b,party) {
    active(b)
    const i = b.root.parties.indexOf(party)
    need(i !== -1,'party','DENIED')
    const own = b.pending.find(x => x.party === party)
    return {ok:true,layer,party,round:b.round,clock:b.clock,
      available:b.budget.accounts.find(x => x.owner === party && x.kind === 'wood')?.amount ?? null,
      own:own ? {actor:own.actor,move:own.move} : null,
      actions:actions.filter(move => move !== 'support' || i === 0),
      history:b.history.map(h => ({round:h.round,at:h.at,revealed:h.revealed,
        reserve:h.reserve,own:h.effects[i]}))}
  }
  const seatView = (b,party) => attempt(() => copy(seat(b,party)))

  function respond(view) {
    const last = view.history.at(-1)
    if (last?.revealed.some(x => x.party !== view.party && x.move === 'withdraw')) return 'hold'
    if (last?.reserve === 'occupied' || last?.reserve === 'contested') return 'switch'
    if (view.actions.includes('support')) return last ? 'hold' : 'support'
    return last ? 'withdraw' : 'feint'
  }
  function put(b,party,choice,round) {
    const view = seat(b,party)
    need(round === b.round,'round','STALE')
    const actor = choice === 'ai' ? 'ai' : 'human'
    const move = actor === 'ai' ? respond(view) : choice
    need(view.actions.includes(move),'choice','ACTION')
    if (view.own) {
      need(view.own.actor === actor && view.own.move === move,'choice','SEALED')
      return b
    }
    b.pending.push({party,actor,move})
    return b
  }
  const seal = (b,party,choice,round) => attempt(() => put(copy(b),party,choice,round))

  function step(b) {
    active(b)
    const {root,scenario,round,clock} = b
    const {plan} = scenario
    const votes = root.parties.map(p => b.pending.find(x => x.party === p))
    need(votes.every(Boolean),'round','WAIT')
    const revealed = votes.map(({party,move}) => ({party,move}))
    const last = b.history.at(-1)
    const at = add(clock,plan.deadline - root.at)
    const withdrawn = revealed[1].move === 'withdraw'
    const claims = revealed.filter(x => x.move === 'claim')
    const reserve = claims.length > 1 ? 'contested' : claims.length || plan.third ? 'occupied' : 'free'
    const effects = votes.map(({party,move},i) => {
      const blocked = reserve !== 'free' && (claims.length !== 1 || claims[0].party !== party || plan.third)
      const fallback = blocked ? 'home' : 'reserve'
      const alternatives = blocked ? ['hold','switch'] : ['hold','switch','claim']
      const effect = {party,move,fallback,alternatives,duty:move}
      if (move === 'claim') effect.duty = blocked ? 'hold' : 'occupy'
      if (i > 0) return effect
      if (move !== 'support') {
        if (withdrawn && last?.effects[0].duty === 'handoff') {
          effect.duty = 'restore'
          effect.fallback = 'home'
        }
        return effect
      }
      const departure = add(clock,plan.depart-root.at)
      const preview = trial(root,[...b.ops,timed(b.ops,'@preview',departure,{type:'tick'})])
      const wallet = preview.accounts.find(x => x.owner === party && x.kind === 'wood')
      const q = {...plan,third:blocked,wood:wallet.amount}
      const operator = root.operators.find(o => o.party === party)?.seat
      const loads = preview.limits.filter(x => x.owner === operator && ['attention','movement'].includes(x.kind))
      const attention = loads.find(x => x.kind === 'attention')
      if (attention) {
        const cap = root.limits.find(x => x.owner === operator && x.kind === 'attention').amount
        q.load = add(q.load,cap-attention.amount)
        q.capacity = Math.min(cap,q.capacity)
      }
      // A fresh exercise window never inherits a teammate's old acknowledgement.
      if (round > 1 && q.ack !== 'solo') q.ack = null
      const run = evaluate(q)
      effect.check = {codes:run.codes,overload:run.overload,shortage:run.shortage,slack:run.slack,
        arrival:run.arrival?.map(t => add(t,clock-root.at)) ?? null}
      const busy = loads.some(x => x.kind === 'movement' && x.amount < 1)
      if (busy) effect.check.codes.push('MOVEMENT')
      effect.duty = busy && run.duty === 'handoff' ? 'retain' : run.duty
      if (operator) effect.operator = operator
      if (effect.duty === 'handoff') for (const {kind} of loads) {
        const amount = kind === 'attention' ? plan.load : 1
        if (amount && effect.check.arrival[1] > departure)
          b.ops.push(timed(b.ops,'@'+kind+round,departure,
            {type:'hold',owner:operator,kind,amount,until:effect.check.arrival[1]}))
      }
      if (effect.duty === 'handoff' && run.cost > 0) {
        b.ops.push(timed(b.ops,'@cost'+round,departure,
          {type:'spend',owner:party,kind:'wood',amount:run.cost}))
      }
      // Only the public outcome, after reveal, triggers a stop. Accepted costs stay spent.
      if (withdrawn && (effect.duty === 'handoff' || last?.effects[0].duty === 'handoff')) effect.duty = 'restore'
      if (effect.duty === 'restore') effect.fallback = 'home'
      return effect
    })
    b.ops.push(timed(b.ops,'@end'+round,at,{type:'tick'}))
    b.budget = trial(root,b.ops)
    b.history.push({round,at,votes,revealed,reserve,effects})
    b.round++
    b.clock = at
    b.pending = []
    return b
  }
  const advance = b => attempt(() => step(copy(b)))

  function compare(a,b) {
    return attempt(() => {
      active(a); active(b)
      need(equal(a.root,b.root) && a.id !== b.id,'root','BASE')
      need(!a.pending.length && !b.pending.length,'round','SEALED')
      let first = equal(a.scenario,b.scenario) ? null : 0
      for (let i = 0; first === null && i < Math.max(a.history.length,b.history.length); i++)
        if (!equal(a.history[i],b.history[i])) first = i+1
      const result = x => ({id:x.id,clock:x.clock,last:x.history.at(-1)?.effects ?? [],
        accounts:x.budget.accounts,open:x.budget.active,codes:x.budget.codes})
      return copy({ok:true,layer,first,left:result(a),right:result(b)})
    })
  }
  function undo(b) {
    return attempt(() => {
      active(b)
      return {ok:true,layer,id:b.id,status:'undone'}
    })
  }
  function reopen(b,current,id) {
    return attempt(() => {
      active(b)
      validBase(current)
      need(!b.pending.length,'round','SEALED')
      need(current.source === b.root.source && current.epoch === b.root.epoch,
        'source','REVOKED')
      const {revision,transfers,...rest} = current
      const old = {...b.root,revision,transfers}
      need(equal({...rest,revision,transfers},old) &&
        (revision === b.root.revision ? equal(current,b.root) : revision > b.root.revision && id !== b.id),'root','BASE')
      const x = start(copy(current),id,copy(b.scenario))
      for (const h of b.history) {
        h.votes.forEach(v => put(x,v.party,v.actor === 'ai' ? 'ai' : v.move,x.round))
        step(x)
      }
      return x
    })
  }

  const simulate = Object.freeze({board,route,sample,check,book,ledger,base,focus,fork,seatView,seal,advance,compare,undo,reopen})
  ;(globalThis.WR ??= {}).simulate = simulate
  if (typeof module !== 'undefined' && module.exports) module.exports = simulate
})()
