'use strict'
// Hand oracles from preflight P04. No private room data is part of a comparison.
const assert = require('node:assert/strict')
const path = require('node:path')
const fs = require('node:fs')
const vm = require('node:vm')
const core = require('../kit/core.js')
const P = require('../kit/profile.js')
const clone = x => JSON.parse(JSON.stringify(x))
const raw = P.sample()
const ref = (r, id) => r.state.evidence.find(e => e.id === id)
const edit = fn => { const r = clone(raw); fn(r); return r }
const out = (r = raw, who = 'A1', options) => {
  const room = core.open(r)
  assert.equal(room.ok, true)
  const x = P.read(room, who, options)
  assert.equal(x.ok, true)
  return x
}
const first = x => x.parties[0].current.players[0].match
const versus = (x, a, b) => x.matchups.find(p => p.from === a && p.to === b)
const modify = (id, changes) => out(edit(r => Object.assign(ref(r, id).value, changes)))
const named = out()
const m = first(named)

for (const [kind, n] of [['duel', 2], ['asym', 2], ['tri', 3]]) {
  const r = core.sample(kind)
  const t = out(r)
  assert.equal(t.parties.length, n)
  assert.equal(t.matchups.length, n * (n - 1))
  for (const [i, p] of t.parties.entries()) for (const period of [p.current, p.history]) {
    assert.deepEqual(period.players.map(x => x.seat), r.parties[i].seats)
    for (const stats of [period.team, ...period.players]) {
      assert.equal(stats.status, 'empty')
      assert.ok(stats.reasons.includes('NO_SCOPE'))
      assert.equal(stats.match.preference, null)
      assert.equal(stats.ranked.execution.rate, null)
    }
  }
}
const bare = out({ format: '自办赛', parties: ['甲', '乙'], state: '局间' }, null)
assert.deepEqual(bare.parties[0].current.players, [])
assert.ok(bare.parties[1].history.team.reasons.includes('NO_SEATS'))
assert.equal(P.read(core.open(raw), 'stranger').errors[0].code, 'DENIED')
assert.deepEqual(out(raw, null).scope, null)
assert.equal(out(edit(r => { delete r.state.cut })).scope, null)
console.log('C01 OK · 2/2/3 parties, empty 8/8/12 cells and seatless')

for (const id of ['A1', 'A2', 'B1', 'C1']) {
  const t = out(raw, id)
  assert.deepEqual(t, named) // all rows deliberately shared
  for (const p of t.parties) for (const period of [p.current, p.history]) {
    for (const s of [period.team, ...period.players]) {
      assert.equal(s.match.status, 'sample')
      assert.ok(s.match.sources.every(r => r.refs.every(e => e.source && e.at.ms < t.cut.ms)))
      assert.equal(s.match.eligible, s.match.known + s.match.unknown)
      assert.equal(s.match.known, s.match.chosen + s.match.declined)
    }
  }
}
assert.deepEqual([m.imports, m.unique, m.duplicates, m.starts, m.series, m.eligible, m.known, m.chosen, m.declined, m.unknown],
  [7, 6, 1, 5, 2, 5, 4, 3, 1, 1])
assert.deepEqual([m.preference, m.bounds, m.counter], [[3,4], {low:[3,5], high:[4,5]}, ['a3']])
assert.deepEqual(m.excluded.map(x => x.reason), ['FORCED'])
assert.deepEqual(m.sources[0].refs.map(x => x.id), ['a1', 'a1-copy'])
assert.deepEqual([m.execution.rate, m.execution.late, m.forcedExecution.rate], [[2,3], 1, [1,1]])
assert.equal(m.sources[1].outcome, 'late')
assert.deepEqual(versus(named, 'A', 'B').current.players[0].match, m)
assert.equal(versus(named, 'A', 'C').current.players[0].match.preference, null)
assert.deepEqual(versus(named, 'B', 'A').current.players[0].match.preference, [0,1])
assert.deepEqual(versus(named, 'C', 'B').current.players[0].match.preference, [1,1])
assert.deepEqual(named.parties[0].history.players[0].match.preference, [1,1])
assert.deepEqual(named.parties[0].history.players[0].ranked.preference, [0,1])
console.log('C02 OK · P04 7 → 6 → 5 → 4 → 3, 3/5…4/5, 2/3 on time, six directed pairs')

const without = id => out(edit(r => { r.state.evidence = r.state.evidence.filter(e => e.id !== id) }))
const removed = without('a2')
assert.deepEqual(first(removed).preference, [2,3])
assert.deepEqual(first(removed).bounds, {low:[2,4], high:[3,4]})
assert.deepEqual(removed.parties.slice(1), named.parties.slice(1))
assert.deepEqual(removed.parties[0].history, named.parties[0].history)
assert.deepEqual(removed.parties[0].current.team, named.parties[0].current.team)
assert.deepEqual(removed.parties[0].current.players[1], named.parties[0].current.players[1])
assert.deepEqual(first(without('a1')).preference, [3,4])
const disputed = modify('a1-copy', {action:'hold'})
assert.equal(disputed.issues[0].reason, 'DISPUTED')
assert.deepEqual(first(disputed).preference, [2,3])
const alone = out(edit(r => { r.state.evidence = r.state.evidence.filter(e => ['scope','a5'].includes(e.id)) }))
assert.deepEqual([first(alone).status, first(alone).preference, first(alone).bounds],
  ['unknown', null, {low:[0,1], high:[1,1]}])
const later = modify('a5', {action:'hold', decided:{ms:310000}})
assert.deepEqual(first(later).preference, [3,5])
assert.deepEqual(later.parties[0].history, named.parties[0].history)
const prior = modify('A-A1-then', { action: 'hold' })
assert.deepEqual(prior.parties[0].current, named.parties[0].current)
assert.deepEqual(prior.parties[0].history.players[0].match.preference, [0,1])
assert.deepEqual(prior.parties[0].history.players[0].ranked, named.parties[0].history.players[0].ranked)
assert.deepEqual(out(), named)
console.log('C03 OK · unique deletion 2/3, conflict isolated, missing-only, current/history revisions')

const cases = [
  ['VERSION', {version:2}], ['START_TIME', {startedMs:raw.state.cut.ms}], ['UNCONFIRMED',{result:'void'}],
  ['UNCONFIRMED',{result:'pending'}], ['NO_RECORD',{basis:'score'}], ['BUILD',{build:'demo-0'}],
  ['LEVEL',{level:'elite'}], ['MODE',{mode:'duel'}], ['MAP',{map:'M2'}], ['RULES',{rules:'fixed'}],
  ['METRIC',{metric:'other'}], ['RIGHT',{right:false}], ['FREEDOM',{free:null}],
  ['FORCED',{free:false}], ['FORCED',{choices:['north']}], ['CHOICES',{choices:['hold']}],
  ['CHOICES',{choices:['north','north']}], ['CHOICES',{choices:['north','?']}], ['SIGNAL',{seen:null}],
  ['SIGNAL',{seen:{ms:312001}}], ['SIGNAL',{seen:{ms:312000}}], ['SIGNAL',{seen:{ms:312000,seq:4}}],
  ['DECISION',{decided:{ms:307999}}], ['DECISION',{decided:{ms:312001}}],
  ['DECISION',{decided:{ms:312000}}], ['DECISION',{action:false}],
  ['ROSTER',{members:[{player:'p02',role:'机动',civ:'C1'}]}]
]
for (const [reason, change] of cases) {
  const t = modify('a2', change)
  assert.equal(first(t).excluded[0].reason, reason)
  assert.deepEqual(first(t).preference,[2,3])
  assert.deepEqual(t.parties[0].history, named.parties[0].history)
}
assert.deepEqual(first(modify('a2', {decided:{ms:312000,seq:3}})).preference, [3,4])
assert.deepEqual(first(modify('a2', {seen:{ms:309000,seq:2}})).preference, [3,4])
for (const [change, category, rate] of [
  [{arrivedMs:330000}, 'onTime', [3,3]], [{arrivedMs:330001}, 'late', [2,3]],
  [{arrivedMs:null,throughMs:330000,trackComplete:true}, 'missed', [2,3]],
  [{arrivedMs:null,throughMs:329999,trackComplete:true}, 'unknown', [2,2]],
  [{arrivedMs:null}, 'unknown', [2,2]], [{arrivedMs:308999}, 'unknown', [2,2]],
  [{cancelled:true}, 'cancelled', [2,2]], [{committed:false}, 'uncommitted', [2,2]],
  [{committed:null}, 'unverified', [2,2]]
]) {
  const k = first(modify('a2', change))
  assert.deepEqual(k.preference, [3,4])
  assert.equal(k.sources[1].outcome, category)
  assert.deepEqual(k.execution.rate, rate)
}
console.log('C04 OK · ' + cases.length + ' eligibility exclusions, local ordering, nine execution variants')

const swap = (i, change) => out(edit(r => Object.assign(ref(r, 'scope').value.roster[i], change)))
const sub = swap(1, {player:'reserve'}) // unchanged name
for (const period of ['current','history']) {
  assert.deepEqual(sub.parties[0][period].players[0], named.parties[0][period].players[0])
  assert.equal(sub.parties[0][period].players[1].status,'empty')
  assert.equal(sub.parties[0][period].team.status,'empty')
}
assert.deepEqual(sub.parties.slice(1), named.parties.slice(1))
assert.equal(versus(sub,'B','A').current.players[0].status, 'empty')
assert.deepEqual(versus(sub,'C','B'), versus(named,'C','B'))
assert.deepEqual(first(swap(0,{name:'改名'})), m)
for (const change of [{player:'p02'},{player:null},{role:'边路'},{role:null},{civ:'C5'}])
  assert.equal(first(swap(0,change)).preference, null)
const opp = swap(2,{player:'new-B'})
assert.equal(versus(opp,'A','B').current.players[0].status, 'empty')
assert.deepEqual(first(opp), m)
assert.deepEqual(versus(opp,'A','C'), versus(named,'A','C'))
const unseated = out(edit(r => { ref(r,'scope').value.roster.pop() }))
assert.equal(unseated.parties[2].current.team.status, 'empty')
assert.deepEqual(unseated.parties.slice(0,2), named.parties.slice(0,2))
console.log('C05 OK · same name, role, duplicate identity, substitute and opponent replacement')

const y = Date.UTC(2025,6,1), d = Date.UTC(2024,6,1)
const timed = ms => edit(r => { ref(r,'A-A1-then').value.startedMs = ms })
const hist = (r,window) => out(r,'A1',{window}).parties[0].history.players[0].match.eligible
assert.deepEqual([hist(timed(y-1),'1y'),hist(timed(y),'1y'),hist(timed(d-1),'2y'),hist(timed(d),'2y')], [0,1,0,1])
assert.deepEqual([hist(timed(y),{from:y,to:y}),hist(timed(y-1),{from:y,to:y})],[1,0])
const leap = core.sample('duel')
leap.state.cut = {ms:Date.UTC(2024,1,29,12,34,56,789),seq:1}
assert.equal(out(leap).range.from, Date.UTC(2023,1,28,12,34,56,789))
const split = out(edit(r => {
  for (const e of r.state.evidence) e.value.title = '同名杯'
  ref(r,'A-A1-then').value.startedMs = y
}))
assert.deepEqual(first(split), m)
assert.equal(split.parties[0].history.players[0].match.sources[0].edition, 'cup-25')
const room = core.open(raw), now = raw.state.cut.ms
for (const [options,code] of [[{cut:{ms:now,seq:3}},'CUTOFF'],[{cut:{ms:now+1}},'CUTOFF'],
  [{window:{from:0,to:now+1}},'CUTOFF'],[{window:'3y'},'INVALID'],[{window:{from:y,to:y-1}},'INVALID']])
  assert.equal(P.read(room,'A1',options).errors[0].code,code)
assert.deepEqual(out(raw,'A1',{window:{from:0,to:0}}).parties[0].current, named.parties[0].current)
console.log('C06 OK · UTC anniversaries, custom, leap, same title, upper-bound errors')

for (const who of ['A1','A2','B1','C1']) {
  for (const hide of [
    e => { e.allow = e.allow.filter(s => s !== who) },
    e => { delete e.known[who] },
    e => { e.known[who] = {ms:now,seq:3} },
    e => { e.known[who] = {ms:now} },
    e => { e.at = {ms:now+1,seq:0}; e.known = {} }
  ]) {
    const hidden = edit(r => hide(ref(r,'a2')))
    const before = out(hidden,who)
    const changed = clone(hidden)
    ref(changed,'a2').value = {type:'profile.scope',secret:'不同内容及长度'}
    ref(changed,'a2').source = '未来不可见来源'
    const revised = core.revise(core.open(hidden),changed,1)
    assert.equal(JSON.stringify(P.read(revised,who)), JSON.stringify(before))
    assert.deepEqual(before, removed)
  }
}
for (const kind of ['assumption','inference','counter'])
  assert.deepEqual(out(edit(r => { ref(r,'a2').kind = kind })), removed)
const receipt = edit(r => { ref(r,'a2').known.A1 = {ms:now,seq:2} })
assert.deepEqual(first(out(receipt,'A1',{cut:{ms:now,seq:1}})).preference,[2,3])
assert.deepEqual(first(out(receipt,'A1',{cut:{ms:now,seq:2}})).preference,[3,4])
const revoked = core.revise(room, edit(r => { ref(r,'a2').allow = ['B1'] }),1)
assert.deepEqual(P.read(revoked,'A1'), removed)
assert.deepEqual(P.read(revoked,'B1'), named)
assert.equal(core.restore(revoked,room,2).errors[0].code,'RECHECK')
assert.deepEqual(P.read(room,'A1'), named)
console.log('C07 OK · 20 full hidden replacements, rejection of non-facts, receipt and revocation')

const ctx = vm.createContext({})
for (const f of ['core','profile'])
  vm.runInContext(fs.readFileSync(path.join(__dirname,'../kit',f+'.js'),'utf8'),ctx)
assert.deepEqual(clone(vm.runInContext("WR.profile.read(WR.core.open(WR.profile.sample()), 'A1')",ctx)), named)
assert.deepEqual(P.sample(), raw)
console.log('C08 OK · CommonJS and no-module VM, deterministic fresh sample')

// B × C bridge. Current context is provided separately by D and compared against both A and B.
const event = require('../kit/event.js')
const context = {
  build:'demo-1',mode:'2+1+1',map:'M1',level:'demo-even',rules:'open-1',metric:'north-v1',
  roles:[{party:'A',seat:'A1',role:'机动',civ:'C1'}, {party:'A',seat:'A2',role:'边路',civ:'C2'},
    {party:'B',seat:'B1',role:'独立',civ:'C3'}, {party:'C',seat:'C1',role:'独立',civ:'C4'}]
}
const joint = event.sample('tri')
joint.format.maps = ['M2','M1','M3']
joint.format.event.edition = 'cup-26'
joint.format.event.roster.forEach((p,i) => { p.player = 'p0' + (i + 1) })
joint.format.event.roster[1].bench = ['reserve']
joint.state.cut = clone(raw.state.cut)
joint.state.evidence = clone(raw.state.evidence)
ref(joint,'scope').value.format = clone(joint.format)
const base = core.open(joint)
const align = (r, ctx = context) => P.forEvent(r,'A1',ctx)
const reject = (r, reason, ctx) => {
  const result = align(r,ctx)
  assert.equal(result.ok, false)
  assert.equal(result.errors[0].code, reason)
  assert.equal(result.parties,undefined)
}
assert.equal(align(base).alignment,'candidate')
reject(base,'CONTEXT',{...context, build:'later'})
reject(base,'ROLE',{...context, roles:context.roles.map(p => ({...p, role:'未知'}))})
const altered = clone(joint)
altered.format.text += ' 补充条款。'
reject(core.open(altered),'RULES')
const play = event.script(base).reduce(event.apply, base)
reject(event.script(base).filter(a => a.type !== 'civ').reduce(event.apply, base),'MAP')
const pending = event.apply(play,{type:'report',winner:'A',id:'r1'})
reject(pending,'EVENT')
const next = event.apply(pending,{type:'confirm',id:'k1'})
assert.equal(event.read(next).map,'M1')
assert.deepEqual(first(align(next)),m)
const subbed = event.apply(next,{type:'sub',party:'A',seat:'A2',player:'reserve',id:'s1'})
assert.equal(event.read(subbed).lineup[1].player,'reserve')
reject(subbed,'LINEUP')
assert.equal(P.read(subbed,'A2').scope,null)
assert.equal(P.forEvent(subbed,'A2',context).errors[0].code,'SCOPE')
assert.deepEqual(first(P.read(subbed,'A1')),m)
assert.deepEqual(first(align(next)),m)
const wrongPicks = event.script(next).reduce(event.apply,next)
reject(wrongPicks,'CIV')
const approvedPicks = event.script(next).map(a => ({...a,value:context.roles.find(p => p.seat === a.seat).civ}))
const locked = approvedPicks.reduce(event.apply,next)
assert.equal(align(locked).alignment,'locked')
const record = clone(next.raw)
const game = event.read(next).results[0]
const firstGame = ref(record,'a2').value
Object.assign(firstGame,{series:'tri',slot:1,start:game.start,confirmation:game.confirmation,map:game.map})
firstGame.opponents[0].civ = 'C1'
const confirmed = core.open(record)
assert.equal(align(confirmed).ok,true)
assert.deepEqual(first(align(confirmed)).preference,[2,3]) // map M2 is not M1
const undone = event.apply(confirmed,{type:'undo',target:'k1',id:'u1'})
assert.equal(undone.ok,true)
reject(undone,'EVENT')
const revised = event.apply(confirmed,{type:'correct',target:'k1',winner:'C',id:'k2'})
assert.equal(revised.ok,true)
reject(revised,'RESULT')
assert.deepEqual(first(align(confirmed)).preference,[2,3])
console.log('C09 OK · B/C live lineup, candidate/locked, same-series result and retraction')

// Independent table for candidates with no civ yet selected. M1 is the only map for slot 2.
function candidate(room, civs, policy) {
  const raw = clone(room.raw), ctx = clone(context), s = ref(raw,'scope').value
  if (policy) {
    raw.format.event.civs = policy
    s.format = clone(raw.format)
  }
  for (const [i,civ] of civs.entries()) ctx.roles[i].civ = s.roster[i].civ = civ
  return [core.open(raw),ctx]
}
for (const [civs,policy,code] of [
  [['C99'],'partyGame','CIV'], [['C2'],'partyGame','CIV'], [['C1','C2'],'partySeries','CIV'],
  [['C3','C4'],'partySeries',null], [['C1','C2'],'partyGame',null]
]) {
  const [r,c] = candidate(next,civs,policy)
  if (code) reject(r,code,c)
  else assert.equal(align(r,c).alignment,'candidate')
  assert.deepEqual(event.read(r).picks,[])
}
const protectedM1 = event.apply(base,{id:'m1',type:'protect',party:'A',value:'M1'})
assert.deepEqual(event.read(protectedM1).right.choices, ['M2','M3'])
assert.equal(align(protectedM1).alignment,'candidate')
const bannedM1 = event.apply(event.script(base).slice(0,1).reduce(event.apply,base),
  {id:'no',type:'ban',party:'B',value:'M1'})
reject(bannedM1,'MAP')
const wide = clone(joint)
wide.format.maps = Array.from({length:15}, (_,i) => 'T' + (i+1)).concat('M1')
wide.format.event.order[1] = {pick:'B'}
ref(wide,'scope').value.format = clone(wide.format)
const [many, ctxMany] = candidate(core.open(wide),['C99'])
reject(many,'UNVERIFIED',ctxMany)
assert.equal(align(base).alignment,'candidate')
assert.deepEqual(event.read(base).picks,[])
console.log('C10 OK · out-of-pool, same-side duplicate, reuse, protection, ban and incomplete search')

const otherMetric = out(edit(r => {
  const x = clone(ref(r,'a2'))
  x.id = 'a2-south'
  x.source = '合成登记/其他问题'
  x.value.metric = 'south-v1'
  r.state.evidence.push(x)
}))
assert.deepEqual(first(otherMetric).preference,[3,4])
assert.deepEqual(otherMetric.issues,[])
assert.equal(first(otherMetric).excluded[1].reason,'METRIC')
const self = clone(confirmed.raw)
Object.assign(ref(self,'a2').value,{against:'A',opponents:ref(self,'A-team-now').value.members})
assert.equal(out(self).issues[0].reason,'DIRECTION')
reject(core.open(self),'RESULT')
assert.equal(modify('a2',{against:'Z'}).issues[0].reason,'DIRECTION')
console.log('C11 OK · independent metric and invalid directions')

// Enumerate every assignment of north, hold, unknown to the five P04 opportunities.
for (let i = 0; i < 243; i++) {
  const input = clone(raw)
  let n = i, yes = 0, no = 0
  for (let j = 1; j <= 5; j++) {
    const action = [null,'hold','north'][n % 3]
    if (action === 'hold') no++
    if (action === 'north') yes++
    for (const e of input.state.evidence.filter(e => e.id === 'a' + j || (j === 1 && e.id === 'a1-copy'))) {
      e.value.action = action
      e.value.decided = action ? {ms:309000,seq:1} : null
      e.value.committed = action === 'north'
      e.value.arrivedMs = action === 'north' ? 327000 : null
    }
    n = Math.floor(n / 3)
  }
  const result = first(out(input))
  assert.deepEqual(result.preference, yes + no ? [yes,yes + no] : null)
  assert.deepEqual(result.bounds, {low:[yes,5],high:[5-no,5]})
}
console.log('C12 OK · 243 ternary choices')

// C13. An attempted draft must leave no session target in the official A root.
// Derive the real actions elsewhere so that independent B scripting is not the variable.
function actual(r) {
  const actions = event.script(core.open(r.raw)).map(a => ({...a, id: 'actual-' + a.id}))
  const played = actions.reduce(event.apply, r)
  assert.equal(event.openingEligible(played), true)
  return played
}
for (const game of [1,2]) for (const probe of [false,true]) for (const genuine of [false,true]) {
  const seed = event.sample('tri')
  seed.format.event.edition = 'cup-26'
  if (game === 2) seed.format.maps = ['M2','M1','M3'] // M1 becomes the second-game candidate
  seed.format.event.roster.forEach((x,i) => { x.player = 'p0' + (i+1) })
  seed.state.cut = clone(raw.state.cut)
  seed.state.evidence = clone(raw.state.evidence)
  ref(seed,'scope').value.format = clone(seed.format)
  const r = core.open(seed)
  if (game === 1 && probe) assert.equal(align(r).alignment,'candidate')
  const p1 = actual(r)
  const start = event.read(p1).starts[0].id
  assert.equal(start,'actual-bp-7')
  const report = event.apply(p1,{type:'report',id:'r1',target:start,winner:'A'})
  const c = event.apply(report,{type:'confirm',id:'k1',target:'r1'})
  assert.equal(event.read(c).game,2)
  assert.equal(event.openingEligible(p1),false)
  if (game === 2 && probe) assert.equal(align(c).alignment,'candidate')
  const p2 = actual(c)
  assert.equal(core.exposedThrough(p2),1)
  const visible = core.view(p2,'A1')
  const changed = clone(c.raw)
  const target = genuine ? start : game === 1 ? 'profile-probe-6' : 'profile-probe-12'
  changed.state.log = [{id:'stray',type:'report',winner:'B',target}]
  assert.ok(core.revise(c, changed, c.revision).ok)
  assert.equal(core.exposedThrough(p2),genuine ? 1 : Number.MAX_SAFE_INTEGER)
  assert.equal(event.openingEligible(p2),genuine)
  assert.equal(core.advancedThrough(p2,'play'),1)
  assert.deepEqual(core.view(p2,'A1'), visible)
}
console.log('C13 OK · independent draft root before game 1 and between games, 8 controls')
