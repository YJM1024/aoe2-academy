'use strict'

// Run with node proof/core.js. The cases are hand-entered, independent of sample().
const assert = require('node:assert/strict')
const core = require('../kit/core.js')
const { open, revise, restore, view, descends, advancedThrough, exposedThrough } = core
assert.equal(globalThis.WR.core, core)

function check(label, body) {
  try {
    const detail = body()
    console.log(label + ' OK' + (detail ? ' — ' + detail : ''))
  } catch (error) {
    console.error(label + ' FAILED')
    throw error
  }
}

function accepted(result) {
  assert.equal(result.ok, true, JSON.stringify(result.errors))
  return result
}

function rejected(result, code, path) {
  assert.deepEqual(result, { ok: false, errors: [{ code, path }] })
}

function changed(input, edit) {
  const copy = structuredClone(input)
  edit(copy)
  return copy
}

function immutable(value) {
  if (value === null || typeof value !== 'object') return
  assert.ok(Object.isFrozen(value))
  Object.values(value).forEach(immutable)
}

const formations = [
  [{ id: 'A', seats: ['A1'] }, { id: 'B', seats: ['B1'] }],
  [{ id: 'A', seats: ['A1', 'A2'] }, { id: 'B', seats: ['B1'] }],
  [{ id: 'A', seats: ['A1', 'A2'] }, { id: 'B', seats: ['B1'] }, { id: 'C', seats: ['C1'] }]
]

function fixture(n = 0) {
  return {
    format: {
      text: '林场周赛。三局两胜，阵容见报名单。',
      bestOf: 3, stop: 'firstMajority', equal: false, maxParties: 3,
      maps: ['东', '西', '南'], civs: ['X', 'Y']
    },
    parties: structuredClone(formations[n]),
    state: {
      node: '局间', game: 2, score: n === 2 ? { A: 1, B: 0, C: 0 } : { A: 1, B: 0 },
      gameMs: 0, cut: { ms: 101, seq: 4 }, evidence: []
    }
  }
}

function observed() {
  const input = fixture()
  input.state.evidence.push({
    id: 'obs', kind: 'fact', source: '己方观察', value: { zone: '北', count: 1 },
    at: { ms: 100, seq: 0 }, allow: ['A1'], known: { A1: { ms: 100, seq: 2 } }
  })
  return input
}

function projection(room, seat, cut, expected) {
  const result = view(room, seat, cut)
  assert.deepEqual(result, { ok: true, seat, cut, evidence: expected })
  return result
}

check('A01', () => {
  const raw = { format: '自办', parties: ['甲', '乙'], state: '赛前' }
  const room = accepted(open(raw))
  assert.equal(exposedThrough(room), 0)
  assert.deepEqual(room.raw, raw)
  assert.equal(room.format.text, '自办')
  assert.equal(room.format.stop, null)
  assert.equal(room.state.node, '赛前')
  assert.deepEqual(room.parties, [{ id: '甲', seats: null }, { id: '乙', seats: null }])
  assert.equal(room.state.score, null)
  assert.deepEqual(room.state.evidence, [])
  for (const path of ['parties[0].seats', 'parties[1].seats', 'format.maps', 'state.score', 'state.cut']) {
    assert.ok(room.unknown.includes(path), path)
  }
  const partial = fixture()
  delete partial.state.score.B
  delete partial.parties[1].seats
  const next = accepted(open(partial))
  assert.deepEqual(next.state.score, { A: 1, B: null })
  assert.equal(next.parties[1].seats, null)
  assert.ok(next.unknown.includes('state.score.B'))
  assert.ok(next.unknown.includes('parties[1].seats'))
  assert.deepEqual(next.conflicts, [])
  const zero = accepted(open(changed(partial, p => { p.state.score.A = 0 })))
  assert.deepEqual(zero.state.score, { A: 0, B: null })
  rejected(view(zero, 'B1'), 'DENIED', 'seat')
})

check('A02', () => {
  const nodes = ['赛前', '小组赛第七轮', '局内', '局间', '雨停后复赛待裁']
  for (const [index, parties] of formations.entries()) {
    const demo = core.sample(['duel', 'asym', 'tri'][index])
    assert.deepEqual(accepted(open(demo)).parties, parties)
    for (const node of nodes) {
      const data = fixture(index)
      data.state.node = node
      const result = accepted(open(data))
      assert.deepEqual(result.raw, data)
      assert.deepEqual(result.format, data.format)
      assert.deepEqual(result.parties, parties)
      assert.deepEqual(result.state, data.state)
      assert.deepEqual(result.conflicts, [])
      const clause = '雨停后迎风方可申请加赛，须裁判核准。'
      data.format.weatherClause = clause
      const extra = accepted(open(data))
      assert.equal(extra.raw.format.weatherClause, clause)
      assert.ok(extra.unknown.includes('format.weatherClause'))
      assert.deepEqual(extra.format, result.format)
      assert.deepEqual(extra.state, result.state)
    }
  }
  return '3 formations × 5 entry points'
})

check('A03', () => {
  const original = observed()
  const first = accepted(open(original))
  const tests = [
    ...['format', 'parties', 'state'].map(k => [k, p => { delete p[k] }, 'REQUIRED']),
    ['format', p => { p.format = [] }],
    ['format.text', p => { p.format.text = '  ' }],
    ['format.equal', p => { p.format.equal = 'false' }],
    ['format.maxParties', p => { p.format.maxParties = 0 }],
    ['format.bestOf', p => { p.format.bestOf = '3' }],
    ['format.stop', p => { p.format.stop = 'sometimes' }],
    ['format.maps', p => { p.format.maps = '东' }],
    ['format.maps[1]', p => { p.format.maps[1] = '东' }, 'DUPLICATE'],
    ['format.civs[1]', p => { p.format.civs[1] = true }],
    ['parties', p => { p.parties = [] }],
    ['parties[1].id', p => { p.parties[1].id = 'A' }, 'DUPLICATE'],
    ['parties[1].seats', p => { p.parties[1].seats = [] }],
    ['parties[1].seats[0]', p => { p.parties[1].seats = ['A1'] }, 'DUPLICATE'],
    ['state', p => { p.state = false }],
    ['state.node', p => { p.state.node = '' }],
    ['state.score.B', p => { p.state.score.B = -1 }],
    ['state.score.C', p => { p.state.score.C = 0 }, 'REFERENCE'],
    ['state.game', p => { p.state.game = 1.5 }],
    ['state.gameMs', p => { p.state.gameMs = Number.MAX_SAFE_INTEGER + 1 }],
    ['state.cut.ms', p => { p.state.cut.ms = -1 }],
    ['state.cut.seq', p => { p.state.cut.seq = NaN }],
    ['state.evidence', p => { p.state.evidence = {} }],
    ['state.evidence[0].kind', p => { p.state.evidence[0].kind = 'probably' }],
    ['state.evidence[0].source', p => { delete p.state.evidence[0].source }],
    ['state.evidence[0].allow[0]', p => { p.state.evidence[0].allow[0] = 'C1' }, 'REFERENCE'],
    ['state.evidence[0].known.A1', p => { p.state.evidence[0].known.A1.ms = 99 }, 'ORDER'],
    ['state.evidence[0].at.ms', p => { p.state.evidence[0].at.ms = true }],
    ['state.evidence[1].id', p => { p.state.evidence.push(p.state.evidence[0]) }, 'DUPLICATE']
  ]
  for (const [path, edit, code = 'INVALID'] of tests) {
    const invalid = changed(original, edit)
    rejected(open(invalid), code, path)
    rejected(revise(first, invalid, 1), code, path)
    assert.deepEqual(first.raw, original)
    assert.deepEqual(accepted(open(original)), first)
  }
  return tests.length + ' invalid inputs, each checked at intake and revision'
})

check('A04', () => {
  for (const [index, key, value, code] of [[1, 'equal', true, 'UNEQUAL'], [2, 'maxParties', 2, 'TOO_MANY']]) {
    const raw = fixture(index)
    const original = accepted(open(raw))
    const modified = changed(raw, p => { p.format[key] = value })
    const conflict = accepted(revise(original, modified, 1))
    const back = accepted(restore(conflict, original, 2))
    assert.deepEqual(original, { ...back, revision: 1, parent: null, restoredFrom: null })
    assert.deepEqual([back.revision, back.parent, back.restoredFrom], [3, 2, 1])
    assert.deepEqual(back.raw, raw)
    assert.deepEqual(back.conflicts, [])
    assert.deepEqual(conflict, {
      ...original, revision: 2, parent: 1, raw: modified, format: modified.format,
      conflicts: [{ code, path: 'format.' + key }]
    })
    assert.deepEqual(accepted(open(modified)).conflicts, [{ code, path: 'format.' + key }])
  }
})

const visibleObservation = {
  id: 'obs', kind: 'fact', source: '己方观察', value: { zone: '北', count: 1 }, at: { ms: 100, seq: 0 }
}

check('A05', () => {
  const data = observed()
  const room = accepted(open(data))
  for (const [ms, seq, visible] of [
    [99, 9, false], [100, 0, false], [100, 1, false], [100, null, false],
    [100, 2, true], [100, 3, true], [101, null, true], [101, 4, true]
  ]) {
    projection(room, 'A1', { ms, seq }, visible ? [visibleObservation] : [])
  }
  assert.deepEqual(view(room, 'A1'), view(room, 'A1', { ms: 101, seq: 4 }))
  rejected(view(room, 'A1', { ms: 101, seq: 5 }), 'CUTOFF', 'cut')
  rejected(view(room, 'A1', { ms: 102, seq: 0 }), 'CUTOFF', 'cut')
  rejected(view(room, 'A1', { ms: '100' }), 'INVALID', 'cut.ms')

  for (const key of ['allow', 'known', 'at']) {
    const missing = changed(data, p => { delete p.state.evidence[0][key] })
    projection(accepted(open(missing)), 'A1', data.state.cut, [])
  }
  for (const clock of ['at', 'known']) {
    const noOrder = changed(data, p => {
      const row = p.state.evidence[0]
      if (clock === 'at') delete row.at.seq
      else delete row.known.A1.seq
    })
    const pending = accepted(open(noOrder))
    projection(pending, 'A1', { ms: 100, seq: 3 }, [])
    const at = { ms: 100, seq: clock === 'at' ? null : 0 }
    projection(pending, 'A1', { ms: 101, seq: 0 }, [{ ...visibleObservation, at }])
  }
  const withoutCut = accepted(open(changed(data, p => { delete p.state.cut })))
  assert.deepEqual(view(withoutCut, 'A1'), { ok: true, seat: 'A1', cut: null, evidence: [] })
  rejected(view(withoutCut, 'A1', { ms: 99, seq: 1 }), 'CUTOFF', 'cut')
  const noOrder = accepted(open(changed(data, p => { p.state.cut = { ms: 100 } })))
  assert.deepEqual(view(noOrder, 'A1'), { ok: true, seat: 'A1', cut: { ms: 100, seq: null }, evidence: [] })
  rejected(view(noOrder, 'A1', { ms: 100, seq: 2 }), 'CUTOFF', 'cut')
})

check('A06', () => {
  const data = observed()
  const cut = data.state.cut
  const at = { ms: 100, seq: 0 }
  const rows = [
    { id: 'i', kind: 'inference', source: '队长', value: '可能换线', at },
    { id: 'a', kind: 'assumption', source: '演练', value: '假定后撤', at },
    { id: 'c', kind: 'counter', source: '队友', value: '另一线有人', at }
  ]
  const privateItem = { id: 'b', kind: 'fact', source: '乙', value: '私有', at }
  data.state.evidence.push(
    ...rows.map(row => ({ ...row, allow: ['A1'], known: { A1: at } })),
    { ...privateItem, allow: ['B1'], known: { B1: at } },
    { id: 'u', kind: 'fact', source: '裁判', value: '未收', at, allow: ['A1'], known: {} },
    { id: 'f', kind: 'fact', source: '赛后', value: '胜负', at: { ms: 102, seq: 0 },
      allow: ['A1'], known: { A1: { ms: 102, seq: 1 } } }
  )
  const baseline = accepted(open(data))
  const visible = projection(baseline, 'A1', cut, [visibleObservation, ...rows])
  const other = projection(baseline, 'B1', cut, [privateItem])
  rejected(view(baseline, 'C1'), 'DENIED', 'seat')
  for (const id of ['b', 'u', 'f']) {
    const variant = changed(data, p => { p.state.evidence.find(row => row.id === id).value = '替换内容' })
    const room = accepted(revise(baseline, variant, 1))
    assert.equal(JSON.stringify(view(room, 'A1')), JSON.stringify(visible))
    if (id === 'b') projection(room, 'B1', cut, [{ ...privateItem, value: '替换内容' }])
    else assert.deepEqual(view(room, 'B1'), other)
  }
  const removed = changed(data, p => { p.state.evidence.splice(4) })
  assert.equal(JSON.stringify(view(accepted(open(removed)), 'A1')), JSON.stringify(visible))
  const replaced = changed(data, p => { p.state.evidence[0].value.zone = '南' })
  const updated = accepted(revise(baseline, replaced, 1))
  projection(updated, 'A1', cut, [{ ...visibleObservation, value: { zone: '南', count: 1 } }, ...rows])
  assert.deepEqual(view(updated, 'B1'), other)
  assert.deepEqual(view(baseline, 'A1'), visible)
})

check('A07', () => {
  const input = observed()
  const retained = structuredClone(input)
  const room = accepted(open(input))
  assert.deepEqual(input, retained)
  input.state.evidence[0].value.count = 999
  input.parties[0].seats.push('A2')
  input.format.maps.pop()
  assert.deepEqual(room.raw, retained)
  immutable(room)
  assert.throws(() => { room.raw.state.score.A = 30 }, TypeError)
  assert.throws(() => { room.state.evidence[0].value.zone = '无效' }, TypeError)
  const result = projection(room, 'A1', retained.state.cut, [visibleObservation])
  immutable(result)
  assert.throws(() => { result.evidence[0].value.count++ }, TypeError)
  const reopened = accepted(open(JSON.parse(JSON.stringify(room.raw))))
  assert.deepEqual(reopened, room)
  const input2 = changed(retained, p => { p.state.node = '局内' })
  const next = accepted(revise(room, input2, 1))
  assert.deepEqual(next.raw, input2)
  assert.equal(next.state.node, '局内')
  assert.equal(room.state.node, '局间')
  input2.state.score.B = 3
  assert.equal(next.state.score.B, 0)
  rejected(revise(next, retained, 1), 'STALE', 'revision')
  rejected(restore(next, room, 1), 'STALE', 'revision')
  rejected(restore(next, reopened, 2), 'HISTORY', 'revision')
  rejected(revise(structuredClone(next), retained, 2), 'HISTORY', 'revision')
  assert.deepEqual(accepted(restore(next, room, 2)).raw, retained)
  assert.deepEqual(room.raw, retained)
  assert.deepEqual(view(room, 'A1'), result)
  checkHostHistory()
  checkExposure()
  checkAmendments()
  checkResends()
  checkCuts()
  checkManualCuts()
  checkMajority()
  checkFragments()
  checkChoosers()
  checkProgressIdentity()
  checkDraftEvidence()
})

function checkHostHistory() {
  const raw = observed()
  Object.assign(raw.state, {node:'play', game:1})
  const p = accepted(open(raw)), other = accepted(open(raw))
  const serialized = JSON.stringify(p)
  const publicBefore = JSON.stringify(view(p, 'B1'))
  assert.equal(descends(p,p), true)
  assert.equal(descends(p,other), false)
  for (const foreign of [null, undefined, {}, structuredClone(p), JSON.parse(serialized), raw, 'play']) {
    assert.equal(descends(foreign,foreign), false)
    assert.equal(descends(p,foreign), false)
    assert.equal(descends(foreign,p), false)
    assert.equal(advancedThrough(foreign,'play'), null)
    assert.equal(exposedThrough(foreign), null)
  }
  for (const node of [null, undefined, '', '  ', 1, {}, ['play']])
    assert.equal(advancedThrough(p,node), null)
  rejected(revise(p,raw,0),'STALE','revision')
  rejected(revise(p,changed(raw,x => { x.state.game = 0 }),1),'INVALID','state.game')
  for (const old of [p,other]) rejected(restore(p,old,1),'HISTORY','revision')
  assert.equal(advancedThrough(p,'play'), 0)

  // Editing only the cutoff already leaves the live opening, even on the old handle.
  const later = accepted(revise(p,changed(raw,x => { x.state.cut.ms++ }),1))
  assert.equal(advancedThrough(p,'play'), 1)
  const replay = accepted(revise(p,raw,1))
  const pending = accepted(revise(later,changed(later.raw,x => { x.state.node = 'pending' }),2))
  assert.equal(descends(pending,p), true)
  assert.equal(descends(pending,later), true)
  assert.equal(descends(p,pending), false)
  assert.equal(descends(pending,replay), false)
  assert.equal(descends(later,replay), false)
  rejected(restore(pending,replay,3),'HISTORY','revision')
  assert.equal(advancedThrough(p,'pending'), 0)
  const restored = accepted(restore(pending,p,3))
  assert.equal(descends(restored,pending), true)
  assert.equal(advancedThrough(p,'pending'), 1)

  // Count the departing parent only, preserve the maximum across sibling branches.
  const third = accepted(revise(replay,changed(raw,x => { x.state.game = 3 }),2))
  assert.equal(advancedThrough(third,'play'), 1)
  const back = accepted(restore(third,p,3))
  const lower = accepted(revise(p,raw,1))
  for (const r of [p,later,pending,replay,third,restored,back,lower]) {
    assert.equal(advancedThrough(r,'play'), 3)
    assert.equal(advancedThrough(r,'pending'), 1)
    assert.equal(advancedThrough(r,'Play'), 0)
  }
  assert.equal(advancedThrough(other,'play'), 0)
  assert.equal(advancedThrough(accepted(open(JSON.parse(serialized).raw)),'play'), 0)
  assert.equal(JSON.stringify(p), serialized)
  assert.equal(JSON.stringify(view(p,'B1')), publicBefore)
  assert.deepEqual(back, {...p,revision:4,parent:3,restoredFrom:1})

  const short = accepted(open({format:'临时赛',parties:['甲','乙'],state:'play'}))
  const custom = accepted(revise(short,{...short.raw,state:{node:'__proto__',game:2}},1))
  assert.equal(advancedThrough(custom,'play'), 0)
  assert.equal(advancedThrough(custom,'__proto__'), 0)
  accepted(restore(custom,short,2))
  assert.equal(advancedThrough(short,'__proto__'), 2)

  // A second module instance can consume the same input, never the first host's handles.
  const page = {}
  require('node:vm').runInNewContext(require('node:fs').readFileSync(require.resolve('../kit/core.js'),'utf8'),page)
  const second = page.WR.core, local = accepted(second.open(raw))
  assert.equal(second.advancedThrough(local,'play'), 0)
  assert.equal(second.advancedThrough(p,'play'), null)
  assert.equal(advancedThrough(local,'play'), null)
  assert.equal(exposedThrough(local), null)
  assert.equal(second.exposedThrough(p), null)
  assert.equal(descends(local,local), false)
  assert.equal(second.descends(p,p), false)
  const child = accepted(second.revise(local,raw,1))
  assert.equal(second.advancedThrough(local,'play'), 1)
  assert.equal(second.descends(child,local), true)
  assert.equal(advancedThrough(p,'play'), 3)

  const pre = accepted(open(changed(raw,x => { x.state.node = 'pre' })))
  const firstStart = accepted(revise(pre,raw,1))
  const edited = accepted(revise(firstStart,later.raw,2))
  const reported = accepted(revise(edited,pending.raw,3))
  const confirmed = accepted(revise(reported,changed(reported.raw,x => {
    Object.assign(x.state,{node:'between',game:2,score:{A:1,B:0}})
  }),4))
  const retried = accepted(revise(pre,raw,1))
  assert.deepEqual(firstStart,retried)
  assert.equal(descends(confirmed,firstStart), true)
  assert.equal(descends(confirmed,retried), false)
  for (const room of [pre,firstStart,edited,reported,confirmed,retried])
    assert.equal(advancedThrough(room,'play'), 1)
}

function checkAmendments() {
  const blocked = Number.MAX_SAFE_INTEGER
  const r1 = {type:'report',id:'r1',winner:'A'}, k1 = {type:'confirm',id:'k1'}
  const r2 = {type:'report',id:'r2',winner:'B'}, k2 = {type:'confirm',id:'k2'}
  const x = {type:'correct',id:'x',winner:'B',target:'k1'}
  const u = {type:'undo',id:'u'}
  const sub = {type:'sub',id:'s'}, protect = {type:'protect',id:'p'}
  const raw = (log,game=2,node='between') => changed(fixture(),d => {
    Object.assign(d.state,{game,node,log,score:{A:0,B:0}})
  })
  const append = (p,items,game=2,node='between') =>
    accepted(revise(p,raw([...p.raw.state.log,...items],game,node),p.revision))
  const amend = (log,action,expectedBefore=2) => {
    const p = accepted(open(raw(log,3)))
    assert.equal(exposedThrough(p),expectedBefore)
    return exposedThrough(append(p,[action],3))
  }
  const known = [r1,k1,r2,k2]
  const missing = [r1,{type:'confirm'},r2,{type:'confirm'}]
  const noTarget = {type:'correct',id:'c',winner:'乙'}
  assert.equal(amend(missing,noTarget,blocked),blocked)
  assert.equal(amend(known,noTarget),blocked)
  assert.equal(amend(missing,u,blocked),blocked)
  for (const target of [null,'',' ',' k1','k1 ',0,{},['k1'],'foreign','r1']) {
    for (const action of [x,u]) assert.equal(amend(known,{...action,target}),blocked)
  }
  for (const log of [[r1,k1,r2,{...k2,id:'k1'}],[{...r1,id:'k1'},k1,r2,k2]]) {
    assert.equal(amend(log,x,blocked),blocked)
    assert.equal(amend(log,u,blocked),blocked)
  }
  assert.equal(amend(known,{...x,id:'k2'}),blocked)
  assert.equal(amend(known,x),2)
  assert.equal(amend(known,u),2)
  assert.equal(amend(known,{...u,target:'k1'}),2)

  // The earlier correction remains a seen prefix even if JSON keys are reordered.
  const fresh = () => accepted(open(raw([r1,k1])))
  const modified = append(fresh(),[x])
  const reordered = modified.raw.state.log.map(a => Object.fromEntries(Object.entries(a).reverse()))
  const play = accepted(revise(modified,raw(reordered,2,'play'),modified.revision))
  assert.equal(exposedThrough(play),1)
  const reported = append(play,[sub,protect,r2],2,'pending')
  assert.equal(exposedThrough(reported),2)
  for (const actions of [[x,sub],[sub,x],[protect,x,sub]]) {
    const branch = append(fresh(),actions)
    assert.equal(exposedThrough(branch),1)
    assert.equal(exposedThrough(append(branch,[{type:'map',id:'m'},r2],2,'pending')),2)
  }
  const nested = append(fresh(),[{...x,extra:{order:['a','b'],tag:'z'}}])
  const equal = changed(nested.raw,d => { d.state.log[2].extra = {tag:'z',order:['a','b']} })
  assert.equal(exposedThrough(accepted(revise(nested,equal,2))),1)
  const different = changed(equal,d => { d.state.log[2].extra.order.reverse() })
  assert.equal(exposedThrough(accepted(revise(nested,different,2))),blocked)

  // Only the current reference is addressable. Undo alone follows the last live slot.
  const firstTwo = accepted(open(raw(known,3)))
  const update = append(firstTwo,[x],3)
  const laterUndo = append(update,[u],2,'pending')
  const earlierUndo = append(laterUndo,[{...u,id:'u2',target:'x'}],1,'pending')
  assert.equal(exposedThrough(earlierUndo),2)
  assert.equal(exposedThrough(append(earlierUndo,[{...u,id:'u3'}],1,'pending')),blocked)
  const stale = append(fresh(),[x])
  assert.equal(exposedThrough(append(stale,[{...u,target:'k1'}])),blocked)
  const root = fresh()
  const restored = accepted(restore(append(root,[x]),root,2))
  assert.equal(exposedThrough(append(restored,[{...u,target:'k1'}],1,'pending')),1)
}

function checkResends() {
  const blocked = Number.MAX_SAFE_INTEGER
  const r = {id:'r',type:'report',winner:'A'}, k = {id:'k',type:'confirm'}
  const x = {id:'x',type:'correct',target:'k',winner:'B'}
  const u = {id:'u',type:'undo'}, k2 = {id:'k2',type:'confirm'}
  const r2 = {id:'r2',type:'report',winner:'B'}
  const map = {id:'m',type:'map'}, civ = {id:'c',type:'civ'}
  const reordered = a => Object.fromEntries(Object.entries(a).reverse())
  const raw = (log,node='between',game=2) => changed(fixture(),d => {
    Object.assign(d.state,{log,node,game,score:{A:0,B:0}})
  })
  const step = (p,log,node,game) => accepted(revise(p,raw(log,node,game),p.revision))
  const add = (p,actions,node,game) => step(p,[...p.raw.state.log,...actions],node,game)
  const confirmed = () => accepted(open(raw([r,k])))
  for (const retry of [[r],[k],[r,k],[k,r,k],[map,k,map,r,civ,k]]) {
    const q = confirmed()
    const p = add(q,[map,civ],'play')
    const log = retry.map(reordered)
    const resent = add(q,log)
    assert.deepEqual(resent.raw.state.log,[r,k,...log])
    assert.equal(exposedThrough(p),1)
    assert.equal(advancedThrough(p,'play'),0)
    assert.equal(exposedThrough(accepted(open(resent.raw))),1)
    // Noisy old prefix, clean new one. The correction must remain a single append.
    const clean = resent.raw.state.log.filter((a,i,all) => all.findIndex(b => b.id === a.id) === i)
    const corrected = step(resent,[...clean,x,reordered(x),k,r])
    assert.equal(exposedThrough(corrected),1)
    assert.equal(exposedThrough(add(corrected,[r2,r,k,x,r2],'pending')),2)
  }

  // A stale message is a no-op even after its target has been removed.
  const changedOnce = add(confirmed(),[x])
  const undone = add(changedOnce,[u,reordered(u),x,k],'pending',1)
  const reconfirmed = add(undone,[k2])
  const stale = add(reconfirmed,[r,k,x,u,reordered(u),k2,u])
  assert.equal(exposedThrough(stale),1)
  const fresh = add(stale,[{...x,id:'fresh',target:'k2'}])
  assert.equal(exposedThrough(fresh),1)
  assert.equal(exposedThrough(add(fresh,[{...u,id:'bad',target:'k'}])),blocked)

  for (const type of ['restart','resume']) {
    const a = {type,id:'session',target:'start'}
    const q = accepted(open(raw([a,r,k])))
    const p = add(q,[map,civ,reordered(a)],'play')
    assert.equal(exposedThrough(p),1)
    const again = add(p,[a,k,r],'play')
    assert.equal(exposedThrough(again),1)
    assert.equal(advancedThrough(again,'play'),2)
  }

  // Old implicit confirm while a new report is still pending versus a claim
  // that two distinct settlements share one implicit confirmation ID.
  const pending = add(confirmed(),[r2,k],'pending')
  assert.equal(exposedThrough(pending),2)
  assert.equal(exposedThrough(add(pending,[k2],'between',3)),2)
  assert.equal(exposedThrough(add(confirmed(),[r2,k],'between',3)),blocked)
  for (const a of [{...r,winner:'B'},{...k,target:'r'},{...x,id:'k'},
                   {type:'correct',id:'bad',winner:'A'},{type:'report',id:' '},
                   {type:'restart',id:'bad'},{type:'resume',id:'bad'},{type:'undo',id:'u',target:null}])
    assert.equal(exposedThrough(add(confirmed(),[a])),blocked)
  const detail = {...r,note:{a:[1,2],b:0}}
  const nested = accepted(open(raw([detail,k])))
  assert.equal(exposedThrough(add(nested,[{...r,note:{b:0,a:[1,2]}}])),1)
  assert.equal(exposedThrough(add(nested,[{...r,note:{b:0,a:[2,1]}}])),blocked)
}

function checkCuts() {
  const blocked = Number.MAX_SAFE_INTEGER
  const make = (log,node,game,order=[{fixed:'东'},{fixed:'西'},{fixed:'南'}]) => {
    const input = fixture()
    input.format.event = {kind:'public-1',order}
    Object.assign(input.state,{node,game,log,score:{A:0,B:0}})
    return input
  }
  const record = (p,data) => accepted(revise(p,data,p.revision))
  const root = () => accepted(open(make([],'pre',1)))
  const log = [1,2,3].flatMap(i => [
    {type:'civ',id:'a'+i,seat:'A1'},{type:'civ',id:'b'+i,seat:'B1'},
    {type:'report',id:'r'+i,winner:i===2?'B':'A'},{type:'confirm',id:'k'+i}
  ])
  const repeat = a => [a,Object.fromEntries(Object.entries(a).reverse())]
  // Two choices, one report, one confirmation per game. The metadata lags by one row.
  const lag = i => {
    const prior = Math.max(i-1,0), game = Math.floor(prior/4)+1
    return make(log.slice(0,i),[game===1?'pre':'between','play','play','pending'][prior%4],game)
  }
  for (let end=0; end<=log.length; end++) {
    const expected = Math.floor((end+1)/4)
    assert.equal(exposedThrough(accepted(open(lag(end)))),expected)
    for (let i=0; i<=end; i++) {
      const cut = lag(i)
      cut.state.log = cut.state.log.flatMap(repeat)
      const first = record(root(),cut)
      const done = record(first,lag(end))
      assert.equal(exposedThrough(done),expected)
      assert.equal(exposedThrough(accepted(restore(done,first,done.revision))),expected)
    }
  }
  for (const n of [1,2]) for (let i=-1; i<4*n; i++) {
    const partial = make(log.slice(0,i).flatMap(repeat),'between',n+1)
    if (i<0) delete partial.state.log
    const p = record(root(),partial)
    const full = record(p,make(log.slice(0,4*n),'between',n+1))
    assert.equal(exposedThrough(full),n)
  }
  const one = log.slice(0,4), two = log.slice(0,8)
  const single = make(one,'post',1,[{fixed:'东'}])
  single.format.bestOf=1
  const ended = record(root(),single)
  assert.equal(exposedThrough(record(ended,lag(7))),2)
  const undo = {type:'undo',id:'u',target:'k1'}
  const back = record(record(root(),make(one,'between',2)),make([...one,undo],'pending',1))
  const again = [...one,undo,{type:'confirm',id:'alt'}]
  const retried = record(back,make(again,'post',1))
  assert.equal(exposedThrough(record(retried,make([...again,...log.slice(4,7)],'play',2))),2)

  // A lower declaration cannot by itself invalidate slot two. Repeating its
  // confirmation repairs the header but does not consume another slot.
  const x = {type:'correct',id:'x',target:'k1',winner:'A'}
  const corrected = [...two,x]
  const c = record(record(root(),make(two,'between',3)),make(corrected,'between',2))
  const repaired = record(c,make([...corrected,two.at(-1)],'between',3))
  assert.equal(exposedThrough(repaired),2)
  assert.equal(exposedThrough(record(c,make([...corrected,...log.slice(8,11)],'play',3))),3)
  const order = [{fixed:'东'},{loser:true},{sole:true}]
  const dep = (rows,node,g) => make(rows,node,g,order)
  const retained = record(record(root(),dep(two,'between',3)),dep(corrected,'between',2))
  assert.equal(exposedThrough(record(retained,dep([...corrected,...log.slice(8,11)],'play',3))),3)
  const reset = [...two,{...x,winner:'B'}]
  const landed = record(record(root(),dep(two,'between',3)),dep(reset,'between',2))
  const replay = record(landed,dep([...reset,...log.slice(8)],'between',3))
  assert.equal(exposedThrough(replay),2)
  assert.equal(exposedThrough(record(replay,make(replay.raw.state.log,'between',3))),blocked)
  const manual = (n,log) => ({format:'手录增量',parties:['甲','乙'],state:{node:'play',game:n,log}})
  const partial = record(accepted(open(manual(8,[]))),manual(2,[log[3]]))
  assert.equal(exposedThrough(partial),8)
  assert.equal(exposedThrough(record(partial,manual(2,[log[3],log[6]]))),9)
  assert.equal(exposedThrough(record(accepted(open(manual(null,[]))),manual(2,[log[3]]))),blocked)
  assert.equal(exposedThrough(accepted(open(manual(3,one.flatMap(repeat))))),blocked)
  assert.equal(exposedThrough(accepted(open(make([...one,...log.slice(4,7),one.at(-1)],'between',3)))),blocked)
}

function checkManualCuts() {
  const raw = (game,log) => ({format:'手录增量',parties:['甲','乙'],state:{node:'play',game,log}})
  const add = (p,log) => accepted(revise(p,raw(2,log),p.revision))
  const r = {type:'report',id:'r8',winner:'甲'}, k = {type:'confirm',id:'k8',target:'r8'}
  const next = {type:'report',id:'r9',winner:'乙'}
  const restart = {type:'restart',id:'rp',target:'开局'}
  const resume = {type:'resume',id:'rs',target:'开局'}
  const bp = {type:'civ',id:'b'}
  const retry = Object.fromEntries(Object.entries(r).reverse())
  // Every partition of six tails, with an extra empty edit between writes.
  for (const log of [[r,k,next],[resume,r,k,next],[restart,r,k,next],
    [bp,r,bp,k,next],[r,retry,bp,k,k,next],[{...r,id:'void'},restart,r,k,next]]) {
    for (let mask=0;mask<2**(log.length-1);mask++) {
      let p = accepted(open(raw(8,[])))
      for (let i=1;i<=log.length;i++) {
        if (i<log.length && !(mask & (1<<(i-1)))) continue
        const rows = log.slice(0,i)
        p = add(p,rows)
        const expected = i===log.length ? 9 : rows.some(a => a !== bp) ? 8 : 7
        assert.equal(exposedThrough(p),expected)
        p = add(p,rows)
        assert.equal(exposedThrough(p),expected)
      }
    }
  }
  const first = add(accepted(open(raw(8,[]))),[r])
  const back = accepted(restore(add(first,[r,k]),first,3))
  assert.equal(exposedThrough(add(back,[r,k,next])),9)
  const undo = {type:'undo',id:'u',target:'k8'}
  const pending = add(add(first,[r,k]),[r,k,undo])
  assert.equal(exposedThrough(add(pending,[r,k,undo,{...k,id:'reissued'},next])),9)
}

function checkMajority() {
  for (const stop of ['firstMajority','all']) for (const bestOf of [3,5]) {
    const data = fixture()
    Object.assign(data.format,{bestOf,stop,event:{kind:'public-1',draw:'zero',
      order:Array.from({length:bestOf},(_,i) => ({fixed:'图'+i}))}})
    const winners = bestOf===3 ? ['B','A','B'] : [null,'B','A','A','B']
    const rows = winners.flatMap((winner,i) => [
      {type:'civ',id:'a'+i,seat:'A1'},{type:'civ',id:'b'+i,seat:'B1'},
      {type:'report',id:'r'+i,winner},{type:'confirm',id:'k'+i}
    ])
    const apply = (p,node,game,log) => {
      Object.assign(data.state,{node,game,log})
      return accepted(revise(p,data,p.revision))
    }
    const pre = accepted(open({format:'手录',parties:['甲','乙'],state:'未填局号'}))
    const first = apply(pre,'between',2,rows.slice(0,4))
    assert.equal(exposedThrough(first),1)
    const last = apply(first,'post',bestOf,rows)
    const x = {type:'correct',id:'x',target:bestOf===3?'k0':'k1',winner:'A'}
    const y = {type:'correct',id:'y',target:'x',winner:'B'}
    const early = apply(last,'post',bestOf-1,[...rows,x])
    const reopened = apply(early,'between',bestOf,[...rows,x,y])
    const reported = apply(reopened,'pending',bestOf,[...rows,x,y,{type:'report',id:'replay',winner:'A'}])
    // Even an identical *claim* of post cannot truncate an all-games series.
    assert.equal(exposedThrough(reported),stop==='firstMajority'?bestOf:bestOf+1)
  }
}

function checkFragments() {
  // Synthetic logs isolate attribution. No B result or winner is used as an oracle.
  for (const i of [0,1,2]) for (const fixed of [true,false]) {
    const seed = fixture(i)
    const turns = fixed ? [] : [{type:'protect',party:'A'}]
    seed.format.event = {kind:'public-1',edition:'试',series:String(i),turns,
      order:[fixed ? {fixed:'东'} : {pick:'A'},{fixed:'西'},{fixed:'南'}]}
    Object.assign(seed.state,{node:'pre',game:1,log:[]})
    for (const key of Object.keys(seed.state.score)) seed.state.score[key] = 0
    const civs = n => seed.parties.flatMap(p => p.seats.map(seat =>
      ({type:'civ',id:n+'-'+seat,party:p.id,seat,value:'文明'})))
    const prior = n => [
      ...(!fixed && n===1 ? [{...turns[0],id:'protect'},{type:'map',id:'map',party:'A'}] : []),
      ...civs(n),{type:'report',id:'r'+n,winner:n===1?'A':'B'},
      {type:'confirm',id:'k'+n,target:'r'+n}
    ]
    const write = (p,node,game,log,manual=false) => {
      const raw = changed(seed,x => {
        Object.assign(x.state,{node,game,log})
        if (manual) { x.format = '手录'; x.parties = x.parties.map(p => p.id) }
      })
      return accepted(revise(p,raw,p.revision))
    }
    for (const n of [2,3]) {
      const prefix = n===2 ? prior(1) : [...prior(1),...prior(2)]
      const picks = civs(n)
      const direct = root => {
        const q = write(root,'between',n,prefix)
        return write(q,'play',n,[...prefix,...picks])
      }
      checkReportReceipts({seed,n,prefix,picks,write,direct})
      checkRestoredReports({seed,n,prefix,picks,write})
      // A confirmation must name the currently pending report, if it names
      // anything. Neither an older game nor a voided report can supply it.
      const old = prefix.slice(0,-2), report = prefix.at(-2)
      const confirm = {type:'confirm',id:'extra'}
      const reset = {type:'restart',id:'reset',target:old.at(-1).id}
      for (const [rows,valid] of [
        [[report,confirm],true],[[report,{...confirm,target:report.id}],true],
        [[confirm],false],[[report,{...confirm,target:'missing'}],false],
        [[report,{...confirm,target:n===3?'r1':old.at(-1).id}],false],
        [[report,reset,confirm],false],
        [[report,reset,{...report,id:'fresh'},{...confirm,target:report.id}],false],
        [[report,{...report,id:'second'},confirm],false],
        [[report,confirm,{...confirm,id:'duplicate'}],false]
      ]) for (const split of [false,true]) {
        const root = accepted(open(seed)), p = direct(root)
        const log = [...old,...rows]
        const base = split ? write(root,'between',n,log.slice(0,-1)) : root
        write(base,'between',n,log)
        assert.equal(exposedThrough(p),valid?n-1:Number.MAX_SAFE_INTEGER)
      }
      // An unchanged log in a manual or foreign series is still a fragment.
      // Returning to the real series must recover the old cursor before adding
      // the renamed opening, with or without an intermediate complete version.
      for (const mode of ['manual','series','seats']) for (const direct of [true,false])
        for (const history of ['normal','correct','undo','retry']) {
          const root = accepted(open(seed))
          let c = write(root,'between',n,prefix)
          const rows = prefix.slice()
          if (history==='correct') rows.push({type:'correct',id:'x',target:'k1',winner:'A'})
          if (history==='undo') {
            rows.push({type:'undo',id:'u'})
            c = write(c,'pending',n-1,rows)
            rows.push({type:'confirm',id:'again',target:'r'+(n-1)})
          }
          if (history==='retry') rows.push(prefix.at(-1))
          c = write(c,'between',n,rows)
          const p = write(c,'play',n,[...rows,...picks])
          const partial = changed(c.raw,x => {
            if (mode==='manual') x.format = '手录'
            if (mode==='series') x.format.event.series = '另外一场'
            if (mode==='seats') x.parties = x.parties.map(p => p.id)
          })
          const u = accepted(revise(c,partial,c.revision))
          const base = direct ? u : accepted(revise(u,c.raw,u.revision))
          write(base,'play',n,[...rows,...picks])
          assert.equal(exposedThrough(p),n-1)
          write(base,'play',n,[...rows,...picks.map(a => ({...a,id:'X'+a.id})),
            {type:'report',id:'new',winner:'B'}])
          assert.equal(exposedThrough(p),n)
          assert.equal(advancedThrough(p,'play'),0)
          if (history==='correct' || history==='undo') {
            const other = accepted(revise(root,partial,root.revision))
            assert.equal(exposedThrough(accepted(revise(other,c.raw,other.revision))),Number.MAX_SAFE_INTEGER)
          }
        }
      // At zero clock the last log row can be an old restart or resume.
      // Full prefixes, detached fragments and moved resends agree on its slot.
      for (const type of ['restart','resume']) {
        const first = prior(1).slice(0,-2)
        const signal = {type,id:'old',target:first.at(-1).id}
        const tail = {type:'resume',id:'old-plus',target:type==='restart'?signal.id:signal.target}
        const log = [...first,signal,tail,...prefix.slice(first.length)]
        const scene = () => {
          const a = write(accepted(open(seed)),'play',1,first)
          const b = write(a,'play',1,[...first,signal])
          const c = write(b,'between',n,log)
          const p = write(c,'play',n,[...log,...picks])
          return {c,p}
        }
        for (const rows of [[signal],[signal,tail],[...first,signal],[...first,signal,tail],
          [...log,signal],[...prefix,signal],[...prefix,signal,tail]]) {
          const {c,p} = scene()
          write(c,'play',n,rows)
          write(c,'play',n,rows.flatMap(a => [a,Object.fromEntries(Object.entries(a).reverse())]))
          assert.equal(exposedThrough(p),n-1)
          assert.equal(advancedThrough(p,'play'),1)
        }
        for (const test of ['current','clock','pending','conflict','depart']) {
          const {c,p} = scene()
          const raw = changed(p.raw,x => {
            x.state.log = test==='current' ? [{type,id:'fresh',target:picks.at(-1).id}]
              : test==='conflict' ? [...picks,signal] : [signal]
            if (test==='clock') x.state.gameMs = 1
            if (test==='pending') x.state.node = 'pending'
          })
          const q = test==='depart'?p:c
          accepted(revise(q,raw,q.revision))
          assert.equal(advancedThrough(p,'play'),test==='depart'?n:1)
          if (test==='depart') assert.equal(exposedThrough(p),n-1)
          else assert.ok(exposedThrough(p)>=n)
        }
      }
      // Preserve every partial lineup through an unrelated correction, including
      // subsequent full rescans. A real early stop discards the unfinished draft.
      for (let take=1;take<picks.length;take++) for (const winner of ['A','B']) {
        const root = accepted(open(seed))
        const partial = [...prefix,...picks.slice(0,take)]
        const m = write(root,'between',n,partial)
        const amended = [...partial,{type:'correct',id:'x',target:'k1',winner}]
        const stopped = n===3 && winner==='B'
        const q = write(m,stopped?'post':'between',stopped?2:n,amended)
        let p = q
        const rows = amended.slice()
        if (stopped) {
          rows.push({type:'correct',id:'y',target:'x',winner:'A'})
          p = write(q,'between',n,rows)
        }
        const remaining = stopped ? picks.map(a => ({...a,id:'again-'+a.id})) : picks.slice(take)
        rows.push(...remaining)
        p = write(p,'play',n,rows)
        assert.equal(exposedThrough(p),n-1)
        const r = write(p,'pending',n,[...rows,{type:'report',id:'fresh',winner:'A'}])
        assert.equal(exposedThrough(r),n)
      }
      for (const explicit of [false,true]) for (const before of [false,true]) {
        const report = {type:'report',id:'new',winner:'B'}
        if (explicit) report.target = picks.at(-1).id
        const whole = [...picks,report]
        const renamed = whole.map(a => ({...a,id:'X'+a.id,...(a.target ? {target:'X'+a.target} : {})}))
        for (const [fragment,manual] of [
          [[report]],[[picks.at(-1),report]],[whole],[renamed],
          [[...renamed,{type:'confirm',id:'Xk',target:'Xnew'}]],
          [[...civs(n-1),...whole]],[whole,true],[[report],true],
          [n===3 ? [...prior(2),...whole] : [...whole,{type:'confirm',id:'ok'}]]
        ]) {
          const root = accepted(open(seed))
          let p
          if (!before) p = direct(root)
          write(root,'between',n,fragment,manual)
          if (before) p = direct(root)
          assert.ok(exposedThrough(p)>=n)
          assert.equal(advancedThrough(p,'play'),0)
          assert.equal(exposedThrough(accepted(open(seed))),0)
        }
      }
      // Genuine previous prefixes and isolated known old resends are harmless.
      const root = accepted(open(seed))
      const p = direct(root)
      const between = write(root,'between',n,prefix)
      for (let length=0;length<=prefix.length;length++) {
        const part = write(root,'between',n,prefix.slice(0,length))
        write(part,'between',n,prefix)
        assert.equal(exposedThrough(p),n-1)
      }
      for (const old of prefix.filter(a => ['report','confirm'].includes(a.type))) {
        write(between,'between',n,[Object.fromEntries(Object.entries(old).reverse())])
        assert.equal(exposedThrough(p),n-1)
      }
      const replacement = {type:'report',id:'x',winner:'B',target:picks.at(-1).id}
      const response = JSON.stringify(view(p,'A1'))
      write(between,'play',n,[replacement])
      assert.equal(exposedThrough(p),n)
      assert.equal(JSON.stringify(view(p,'A1')),response)
    }
  }
}

function checkDraftEvidence() {
  for (const i of [0,1,2]) {
    const seed = fixture(i)
    const turns = [{type:'protect',party:'A'},{type:'ban',party:'B'}]
    seed.format.event = {kind:'public-1',turns,order:[{pick:'A'},{fixed:'西'},{fixed:'南'}]}
    Object.assign(seed.state,{node:'pre',game:1,log:[]})
    for (const key of Object.keys(seed.state.score)) seed.state.score[key] = 0
    const seats = n => seed.parties.flatMap(p => p.seats.map(seat =>
      ({id:n+'-'+seat,type:'civ',party:p.id,seat,value:'X'})))
    const opening = [{...turns[0],id:'protect',value:'东'},{...turns[1],id:'ban',value:'西'},
      {type:'map',party:'A',id:'map',value:'东'},...seats(1)]
    function send(p,log,game,node) {
      const raw = changed(seed,x => Object.assign(x.state,{node,game,log}))
      return accepted(revise(p,raw,p.revision))
    }
    for (const n of [1,2]) {
      const bp = n===1 ? opening : [...opening,{type:'report',id:'r1',winner:'B'},
        {type:'confirm',id:'k1'}, {type:'sub',id:'sub',party:'A',seat:'A1',player:'替补'},...seats(2)]
      const target = bp.at(-1).id
      const r = {type:'report',id:'r',target,winner:'A'}, k = {type:'confirm',id:'k',target:'r'}
      const x = {type:'correct',id:'cor',target:k.id,winner:'A'}
      const fresh = {...r,id:'new',winner:'B'}
      const sendDraft = (p,log) => send(p,log,n,'play')
      const sendHistory = (p,log) => send(p,log,n+1,'between')
      const alter = (rows,field) => rows.map(a => a.id===n+'-A1'?{...a,...field}:a)
      function settle(root) {
        const c = sendHistory(root,[...bp,r,k])
        const q = sendHistory(c,[...bp,r,k,x])
        const h = send(q,[...bp,r,k,x,...seats(n+1)],n+1,'play')
        assert.equal(exposedThrough(h),n)
        return {q,h}
      }
      for (const action of [r,k,x,fresh,{type:'restart',id:'s',target},{type:'resume',id:'v',target}]) {
        const part = bp.slice(1)
        const variants = [alter(part,{value:'Y'}),alter(part,{party:'B'}),alter(part,{seat:'B1'}),
          alter(part,{id:'new-pick'}),alter(part,{type:'sub'}),[...part].reverse(),
          part.map(a => a.id==='ban'?{...a,value:'改禁'}:a),
          part.map(a => a.id==='map'?{...a,party:'B'}:a)]
        if (n===2) variants.push(part.map(a => a.id==='sub'?{...a,player:'另一人'}:a))
        for (const rows of [part,...variants]) {
          const {q,h} = settle(accepted(open(seed)))
          sendHistory(q,[...rows,action])
          assert.equal(exposedThrough(h),rows===part?n:Number.MAX_SAFE_INTEGER)
        }
      }
      // Unchanged omissions remain independently identifiable when the
      // report supplies the opening. A conflicting retained choice is fatal.
      for (const rows of [bp,bp.slice(1),bp.filter(a => a.id!=='ban'),bp.slice(0,-1),[]]) {
        const {q,h} = settle(accepted(open(seed)))
        sendHistory(q,[...rows,fresh])
        assert.equal(exposedThrough(h),n)
      }
      for (const id of ['protect','ban','map',n+'-A1']) {
        const {q,h} = settle(accepted(open(seed)))
        sendHistory(q,[...bp.map(a => a.id===id?{...a,value:'改选'}:a),fresh])
        assert.equal(exposedThrough(h),Number.MAX_SAFE_INTEGER)
      }
      const extra = {id:'extra',type:'sub',party:'A',seat:'A1',player:'另一人'}
      const moved = {...bp.find(a => a.id===n+'-A1'),value:'Y'}
      for (const rows of [[...bp,r,extra],[...bp,r,extra,k],[...bp,r,k,extra,x],[fresh,moved]]) {
        const {q,h} = settle(accepted(open(seed)))
        sendHistory(q,rows)
        assert.equal(exposedThrough(h),Number.MAX_SAFE_INTEGER)
      }
      // Alternate branches can reuse the final pick ID. Only a receipt
      // commits the draft. The first speculative branch must not win by order.
      for (const trialFirst of [false,true]) for (const conflict of [false,true]) {
        const root = accepted(open(seed)), alt = alter(bp,{value:'Y'})
        for (const rows of trialFirst?[alt,bp]:[bp,alt]) sendDraft(root,rows)
        assert.equal(exposedThrough(root),n-1)
        sendDraft(root,[...(conflict?alt:bp).slice(1),r])
        sendHistory(root,[...bp,r,k])
        assert.equal(exposedThrough(root),conflict?Number.MAX_SAFE_INTEGER:n)
      }
    }
  }
}

function checkProgressIdentity() {
  // Exercise identities across revisions, not just duplicates in one array.
  const blocked = Number.MAX_SAFE_INTEGER
  const retry = row => Object.fromEntries(Object.entries(row).reverse())
  for (const i of [0,1,2]) for (const manual of [false,true]) {
    const seed = fixture(i)
    const picks = manual ? [] : seed.parties.flatMap(p => p.seats.map(seat =>
      ({type:'civ',id:'open-'+seat,party:p.id,seat,value:'X'})))
    if (manual) seed.format = '手录'
    else seed.format.event = {kind:'public-1',turns:[],order:[{fixed:'东'}]}
    const target = picks.at(-1)?.id ?? '手填开局'
    Object.assign(seed.state,{node:'pre',game:1,log:[]})
    for (const key of Object.keys(seed.state.score)) seed.state.score[key] = 0
    function send(p,log,settled=true) {
      const raw = changed(seed,x => Object.assign(x.state,{node:settled?'between':'pending',game:settled?2:1,log}))
      return accepted(revise(p,raw,p.revision))
    }
    const moved = {type:'report',id:'moved',winner:'A'}
    const first = send(accepted(open(seed)),[...picks,moved],false)
    const other = picks.map(a => ({...a,id:'other-'+a.id}))
    const rebound = send(first,[...other,{...moved,id:'another'},{type:'confirm',id:'prior'},...picks,moved])
    assert.equal(exposedThrough(rebound),blocked)
    for (const explicit of [false,true]) for (const path of ['direct','sibling','restore']) {
      const bare = {id:'r',type:'report',winner:'A'}, k = {id:'k',type:'confirm'}
      const report = explicit ? {...bare,target} : bare
      const confirmation = explicit ? {...k,target:'r'} : k
      const toggled = explicit ? bare : {...bare,target}
      const changedWinner = {...report,winner:'B'}
      const newKey = {...confirmation,id:'again'}
      const pending = [...picks,report], settled = [...pending,confirmation]
      const tests = [
        [false,[...picks,changedWinner,confirmation],blocked],
        [false,[...picks,toggled,confirmation],blocked],
        [true,[...picks,changedWinner,newKey],blocked],
        [true,[...picks,toggled,newKey],blocked],
        [true,[...pending,explicit?k:{...k,target:'r'}],blocked],
        [true,[...picks,{...report,id:'another'},explicit?{...k,target:'another'}:k],blocked],
        [true,[...picks,{type:'resume',id:'r',target}],blocked],
        [true,[...picks,{type:'civ',id:'k'}],blocked],
        [false,settled.map(retry),1],
        [true,[...settled.map(retry),report,confirmation],1],
        [true,[...pending,newKey],1]
      ]
      if (!manual) tests.push([true,[toggled],blocked],[true,[changedWinner],blocked])
      for (const [history,log,expected] of tests) {
        const root = accepted(open(seed))
        let previous = send(root,pending,false)
        if (history) {
          previous = send(previous,settled)
          if (!manual) previous = send(previous,[report])
        }
        assert.equal(exposedThrough(previous),1)
        const base = path==='sibling' ? root : path==='restore'
          ? accepted(restore(previous,root,previous.revision)) : previous
        assert.equal(exposedThrough(send(base,log)),expected)
        assert.equal(exposedThrough(root),expected)
      }
    }
  }
}

function checkRestoredReports({seed,n,prefix,picks,write}) {
  const r = prefix.at(-2), k = prefix.at(-1), target = prefix.at(-3).id
  const pending = prefix.slice(0,-1), other = {...r,id:'other',target}
  const send = (p,log) => write(p,'between',n,log)
  const back = (p,old) => accepted(restore(p,old,p.revision))
  function scene() {
    const m = write(accepted(open(seed)),'pending',n-1,pending)
    const c = send(m,prefix), h = write(c,'play',n,[...prefix,...picks])
    assert.equal(exposedThrough(h),n-1)
    return {m,c,h}
  }
  // Restoring a pending ancestor and submitting its raw input are both
  // receipts. An old confirmation fragment cannot override that state.
  for (const restoreOld of [false,true]) for (const reverse of [false,true])
    for (const full of [false,true]) for (const winner of ['A','B']) {
      const {m,c,h} = scene()
      const log = [...(full ? pending.slice(0,-1) : []),{...other,winner}]
      const q = send(reverse ? send(c,log) : c,[k])
      const v = restoreOld ? back(q,m) : write(q,'pending',n-1,pending)
      const next = send(v,[k])
      if (!reverse) send(next,log)
      assert.equal(exposedThrough(h),Number.MAX_SAFE_INTEGER)
      assert.equal(advancedThrough(h,'play'),0)
    }
  for (const mode of ['same','confirmed','corrected','reissue','repeat','fragment','paired','undo','failed']) {
    const {m,c,h} = scene()
    let base = c
    if (mode==='same') base = back(c,m)
    if (mode==='confirmed') base = back(back(c,m),c)
    if (mode==='corrected') {
      const x = send(c,[...prefix,{type:'correct',id:'cor',target:k.id,winner:r.winner}])
      base = back(back(x,m),x)
    }
    if (mode==='reissue') base = send(back(c,m),[...pending,{...k,id:'fresh'}])
    if (mode==='repeat') base = back(back(back(c,m),c),m)
    if (mode==='fragment' || mode==='paired') {
      const f = send(c,mode==='fragment'?[r]:[r,k])
      base = back(send(f,[k]),f)
    }
    if (mode==='undo') {
      const rows = [...prefix,{type:'undo',id:'undo',target:k.id}]
      const u = write(c,'pending',n-1,rows), fresh = {...k,id:'fresh'}
      base = send(back(send(u,[...rows,fresh]),u),[fresh])
    }
    if (mode==='failed') rejected(restore(c,m,0),'STALE','revision')
    send(base,mode==='same'?[r,r]:[other])
    const clash = ['repeat','fragment','undo'].includes(mode)
    assert.equal(exposedThrough(h),clash ? Number.MAX_SAFE_INTEGER : n-1,mode)
  }
  // Only the actual full restart releases the voided attempt. Restoring
  // its prior pending version and replaying just the restart ID must not.
  for (const mode of ['full','restore','append','detached','sibling']) {
    const {m,c,h} = scene()
    const restart = {id:'reset',type:'restart',target}
    const replay = q => write(q,'play',n-1,[...pending,restart])
    const started = replay(back(c,m))
    let base = started
    if (mode!=='full') {
      const v = back(started,m)
      if (mode==='restore') base = back(v,started)
      if (mode==='append') base = replay(v)
      if (mode==='detached') base = send(v,[restart])
      if (mode==='sibling') base = replay(c)
    }
    send(base,[other])
    assert.equal(exposedThrough(h),['detached','sibling'].includes(mode)?Number.MAX_SAFE_INTEGER:n-1,mode)
  }
}

function checkReportReceipts({seed,n,prefix,picks,write,direct}) {
  const known = prefix.at(-2), confirmation = prefix.at(-1), target = prefix.at(-3).id
  const x = {...known,id:'x',target}
  const y = {...x,id:'y',winner:x.winner==='A'?'B':'A'}
  const earlier = prefix.slice(0,-2)
  const send = (p,rows) => write(p,'between',n,rows)
  const retry = a => Object.fromEntries(Object.entries(a).reverse())
  for (const pair of [[known,y],[x,y],[x,{...y,id:x.id}],[x,{...x,id:'z'}]]) {
    for (const [a,b] of [pair,pair.slice().reverse()]) {
      for (const path of ['full','pair','split','sibling','mixed','reverse','resend','restored']) {
        const root = accepted(open(seed)), p = direct(root)
        if (path==='full') send(root,[...earlier,a,b])
        if (path==='pair') send(root,[a,b])
        if (path==='split') send(send(root,[a]),[b])
        if (path==='sibling') { send(root,[a]); send(root,[b]) }
        if (path==='mixed') send(send(root,[...earlier,a]),[b])
        if (path==='reverse') send(send(root,[a]),[...earlier,b])
        if (path==='resend') send(send(root,[a,retry(a)]),[retry(a),b,retry(b)])
        if (path==='restored') {
          const first = send(root,[a])
          send(accepted(restore(first,root,first.revision)),[b])
        }
        assert.equal(exposedThrough(p),Number.MAX_SAFE_INTEGER,path)
        assert.equal(advancedThrough(p,'play'),0)
      }
    }
  }
  // Previous results are historical. One isolated report for a known older
  // opening and its retries do not imply a result for the current opening.
  for (const old of [known,y]) {
    const root = accepted(open(seed)), p = direct(root)
    const q = send(root,[old])
    send(q,[retry(old),old])
    send(root,prefix)
    if (n===3) send(q,[{...x,id:'unrelated',target:prefix[prefix.findIndex(a => a.id==='r1')-1].id}])
    assert.equal(exposedThrough(p),n-1)
  }
  const root = accepted(open(seed)), p = direct(root)
  send(send(root,[known,confirmation]),[y])
  assert.equal(exposedThrough(p),n-1)
  // A confirmation of an older report must not clear an unrelated one.
  send(send(root,[confirmation]),[x])
  assert.equal(exposedThrough(p),Number.MAX_SAFE_INTEGER)
  // A genuine pending → confirmed replay closes the same report again.
  // The incidental scan of a historical prefix in another draft does not.
  const replay = accepted(open(seed))
  send(replay,prefix)
  const again = send(send(replay,prefix.slice(0,-1)),prefix)
  send(again,[y])
  assert.equal(exposedThrough(replay),n-1)
  // Undo makes the original report pending again. The old confirmation
  // cannot close it from a detached fragment. A fresh full confirmation can.
  for (const reissue of [false,true]) {
    const c = send(accepted(open(seed)),prefix)
    const h = write(c,'play',n,[...prefix,...picks])
    const undo = [...prefix,{type:'undo',id:'u',target:confirmation.id}]
    const u = write(c,'pending',n-1,undo)
    send(u,[confirmation])
    if (reissue) send(u,[...undo,{...confirmation,id:'new-confirmation'}])
    send(c,[y])
    assert.equal(exposedThrough(h),reissue?n-1:Number.MAX_SAFE_INTEGER)
  }
  const twin = accepted(open(seed))
  const alternate = earlier.map(a => a.type==='civ' ? {...a,id:'alt-'+a.id} : a)
  write(twin,'play',n-1,earlier)
  write(twin,'play',n-1,alternate)
  send(twin,[x,{...y,target:alternate.at(-1).id}])
  assert.equal(exposedThrough(twin),Number.MAX_SAFE_INTEGER)
  // A legitimate restart creates a distinct attempt, even at the same slot.
  const fresh = accepted(open(seed))
  const restarted = [...earlier,x,{id:'again',type:'restart',target}]
  const a = write(fresh,'play',n-1,restarted)
  const next = [...restarted,{...y,target:'again'},{...confirmation,target:y.id}]
  const b = send(a,next)
  assert.equal(exposedThrough(write(b,'play',n,[...next,...picks])),n-1)
}

function checkChoosers() {
  for (const i of [0,1,2]) for (const mode of ['same','alternate','loser']) {
    if (mode==='loser' && i===2) continue
    const seed = fixture(i)
    const order = [{pick:'A'},{pick:mode==='alternate'?'B':'A'},{pick:'A'}]
    if (mode==='loser') order[1] = order[2] = {loser:true}
    seed.format.event = {kind:'public-1',edition:'试',series:String(i),turns:[],order}
    Object.assign(seed.state,{node:'pre',game:1,log:[]})
    for (const key of Object.keys(seed.state.score)) seed.state.score[key] = 0
    const rows = (n,party) => [
      {type:'map',id:n+'-map',party,value:'图'+n},
      ...seed.parties.flatMap(p => p.seats.map(seat =>
        ({type:'civ',id:n+'-'+seat,party:p.id,seat,value:'文明'})))
    ]
    for (const n of mode==='alternate'?[3]:[2,3]) {
      const old = rows(1,'A'), picks = rows(n,'A')
      const restart = {type:'restart',id:'restart',target:old.at(-1).id}
      const resume = {type:'resume',id:'resume',target:restart.id}
      const report = {type:'report',id:'r1',winner:n===2?'B':'A'}
      const prefix = [...old,restart,resume,report,{type:'confirm',id:'k1'}]
      if (n===3) prefix.push(...rows(2,mode==='same'?'A':'B'),
        {type:'report',id:'r2',winner:'B'},{type:'confirm',id:'k2'})
      function put(root,log,node='between') {
        const raw = changed(seed,x => Object.assign(x.state,{game:n,log,node}))
        return accepted(revise(root,raw,root.revision))
      }
      const next = root => put(put(root,prefix),[...prefix,...picks],'play')
      for (const type of ['report','resume','restart']) {
        const renamed = picks.map(a => ({...a,id:'X'+a.id}))
        const signal = {type,id:'new',target:renamed.at(-1).id}
        if (type==='report') signal.winner = 'B'
        for (const before of [true,false]) {
          const root = accepted(open(seed))
          if (before) put(root,[...renamed,signal])
          const p = next(root)
          if (!before) put(root,[...renamed,signal])
          assert.equal(exposedThrough(p),Number.MAX_SAFE_INTEGER)
        }
        const root = accepted(open(seed)), p = next(root)
        put(root,[...picks.slice(1),{...signal,target:restart.target}])
        assert.equal(exposedThrough(p),Number.MAX_SAFE_INTEGER)
      }
      // Exact old actions still need the correct implied opening. A restart
      // changes this reference even when the restart itself is a resend.
      const root = accepted(open(seed)), prior = put(root,prefix)
      const p = put(prior,[...prefix,...picks],'play')
      put(root,[...old.slice(1),restart,resume,report])
      const retries = prefix.filter(a => !['map','civ'].includes(a.type)).flatMap(a => [a,a])
      put(prior,retries)
      assert.equal(exposedThrough(p),n-1)
      put(root,[...picks.slice(1),report])
      assert.equal(exposedThrough(p),Number.MAX_SAFE_INTEGER)
      if (n===3) {
        const clean = put(accepted(open(seed)),prefix)
        const k = prefix.find(a => a.id==='k1')
        put(clean,[k,k])
        assert.equal(exposedThrough(clean),Number.MAX_SAFE_INTEGER)
      }
    }
  }
}

function checkExposure() {
  const blocked = Number.MAX_SAFE_INTEGER
  const data = (node,game,log=[],gameMs=0,score={A:0,B:0}) => changed(fixture(),x => {
    Object.assign(x.state,{node,game,log,gameMs,score})
  })
  const step = (room,raw) => accepted(revise(room,raw,room.revision))
  const bp = ['protect','ban','map','civ','civ'].map((type,i) => ({type,id:'p'+i}))
  const r = {type:'report',id:'r',winner:'A'}, k = {type:'confirm',id:'k'}
  const undo = {type:'undo',id:'u',target:'k'}
  const correct = {type:'correct',id:'x',target:'k',winner:'B'}
  const start = data('play',1,bp)
  const next = data('between',2,[...bp,r,k],0,{A:1,B:0})
  // A confirmation at the largest safe slot cannot advance to slot + 1.
  for (const game of [blocked-2,blocked-1,blocked]) {
    const p = accepted(open(data('play',game)))
    const q = step(p,data('post',game,[k,r]))
    const expected = game === blocked ? blocked : game+1
    assert.equal(exposedThrough(q),expected)
    assert.equal(exposedThrough(p),expected)
    assert.ok(Number.isSafeInteger(exposedThrough(q)))
  }
  // Check intake before the snapshot has ever served as a parent.
  for (const [raw,expected] of [
    [start,0],[next,1],[data('play',3),2],[data('between',3),2],
    [data('play',3,[],1),3],[data('pending',3),3],[data('post',3),3],
    [data('pending',null),blocked],[data('post',null),blocked],
    [data('pre',1,[],0,{A:1,B:0}),blocked]
  ]) assert.equal(exposedThrough(accepted(open(raw))),expected)

  // Inject the whole later history into the pre-match room or an early BP prefix.
  // Nothing leaves the real opening. The old pointer and a replay must still close.
  for (const prefix of [[],bp.slice(0,2)]) for (const [input,limit] of [
    [data('pending',1,[...bp,r]),1],[next,1],[data('post',2,[...bp,r,k]),2],
    [data('play',1,bp,1),1],
    [data('play',1,[...bp,{type:'restart',id:'z',target:'p4'}]),1],
    [data('play',1,[...bp,{type:'resume',id:'z',target:'p4'}]),1],
    [data('pending',1,[...bp,r,k,undo]),blocked],
    [data('between',2,[...bp,r,k,correct]),blocked],
    [data('play',1,[...bp,r,k,undo,{type:'restart',id:'z',target:'p4'}]),blocked],
    [data('pre',1,[...bp,{type:'unresolved'}]),blocked]
  ]) {
    const root = accepted(open(data('pre',1)))
    const early = prefix.length ? step(root,data('pre',1,prefix)) : root
    const p = step(early,start)
    const snapshot = JSON.stringify(p), visible = JSON.stringify(view(p,'A1'))
    rejected(revise(early,input,0),'STALE','revision')
    assert.equal(exposedThrough(p),0)
    const imported = step(early,input)
    assert.equal(exposedThrough(p),limit)
    assert.equal(advancedThrough(p,'play'),0)
    assert.equal(descends(imported,p),false)
    const replay = step(root,start)
    assert.equal(exposedThrough(replay),limit)
    const back = accepted(restore(imported,early,imported.revision))
    assert.equal(exposedThrough(back),limit)
    assert.equal(JSON.stringify(p),snapshot)
    assert.equal(JSON.stringify(view(p,'A1')),visible)
    assert.equal(exposedThrough(accepted(open(root.raw))),0)
  }

  // Single accepted appends preserve the next slot, even after a known correction.
  const root = accepted(open(data('pre',1)))
  let p = root
  for (let i=1; i<=bp.length; i++) {
    p = step(p,data(i === bp.length ? 'play' : 'pre',1,bp.slice(0,i)))
    assert.equal(exposedThrough(p),0)
  }
  const pending = step(p,data('pending',1,[...bp,r]))
  assert.equal(exposedThrough(root),1)
  const confirmed = step(pending,next)
  const amended = step(confirmed,data('between',2,[...bp,r,k,correct],0,{A:0,B:1}))
  const log = [...bp,r,k,correct,{type:'sub',id:'s'}]
  const sub = step(amended,data('between',2,log))
  const same = step(sub,sub.raw)
  const two = step(same,data('play',2,[...log,{type:'civ',id:'s2'}]))
  for (const room of [root,p,confirmed,amended,sub,same,two]) assert.equal(exposedThrough(room),1)
  assert.equal(exposedThrough(accepted(restore(two,amended,two.revision))),1)
  const rewrite = step(confirmed,data('pending',1,[...bp,{...r,winner:'B'},k,undo]))
  assert.equal(exposedThrough(rewrite),blocked)
  assert.equal(exposedThrough(root),blocked)
}

check('A08', () => {
  const input = observed()
  const original = accepted(open(input))
  for (const edit of [
    p => { p.state.evidence[0].allow = [] },
    p => { delete p.state.evidence[0].known.A1 },
    p => { p.state.evidence = [] }
  ]) {
    const revised = accepted(revise(original, changed(input, edit), 1))
    projection(revised, 'A1', input.state.cut, [])
    rejected(restore(revised, original, 2), 'RECHECK', 'state.evidence')
    projection(revised, 'A1', input.state.cut, [])
    const reentered = accepted(revise(revised, input, 2))
    projection(reentered, 'A1', input.state.cut, [visibleObservation])
  }
  for (const cut of [{ ms: 99, seq: 0 }, { ms: 100, seq: 1 }, { ms: 100, seq: null }, null]) {
    const restricted = accepted(revise(original, changed(input, p => { p.state.cut = cut }), 1))
    projection(restricted, 'A1', cut, [])
    rejected(restore(restricted, original, 2), 'RECHECK', 'state.cut')
    projection(restricted, 'A1', cut, [])
    const widened = accepted(revise(restricted, input, 2))
    projection(widened, 'A1', input.state.cut, [visibleObservation])
    const back = accepted(restore(widened, restricted, 3))
    assert.deepEqual(back.state.cut, cut)
    projection(back, 'A1', cut, [])
  }
  assert.deepEqual(original.raw, input)
  // A rejected rollback and a lineage read cannot advance the private branch.
  const hidden = accepted(revise(original,changed(input,x => {
    x.state.node = 'play'
    x.state.evidence[0].value.zone = '南'
  }),1))
  rejected(restore(hidden,original,2),'RECHECK','state.evidence')
  assert.equal(descends(hidden,original), true)
  assert.equal(advancedThrough(original,'play'), 0)
  assert.deepEqual(view(hidden,'B1'), view(original,'B1'))
  assert.equal(view(hidden,'A1').evidence[0].value.zone, '南')
  accepted(revise(hidden,hidden.raw,2))
  assert.equal(advancedThrough(original,'play'), 2)
  assert.deepEqual(view(hidden,'B1'), view(original,'B1'))
})
