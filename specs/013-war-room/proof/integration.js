'use strict'
// Synthetic exercise only. No service login, real players or real-time advice.
const assert = require('node:assert/strict')
const [A, B, C, D, E, F, G] = [
  'core',
  'event',
  'profile',
  'planning',
  'simulate',
  'team',
  'evaluation',
].map((name) => require('../kit/' + name))
const copy = structuredClone
function ok(x) {
  assert.equal(x?.ok, true, JSON.stringify(x))
  return x
}
const coach = { authorized: true, between: true, finalized: true, shared: false, paused: false }
const relief = (d) => d.plans.find((p) => p.id === 'relief')

for (const input of [
  { format: '自办约赛，末轮主队确认选权', parties: ['小满', '秋分'], state: '等待最终签表' },
  {
    format: '校队不等人练习',
    parties: [
      { id: '东', seats: ['前', '后'] },
      { id: '西', seats: ['北'] },
    ],
    state: '中途进入',
  },
  { format: '三组临时联盟，次局另议', parties: ['红', '黄', '蓝'], state: '积分相同，未裁' },
]) {
  const r = ok(A.open(input))
  for (const side of r.parties) {
    const d = ok(D.read(r, { party: side.id }))
    assert.equal(d.status, 'conditional')
    assert.equal(d.formal, false)
    assert.equal(d.right, null)
    assert.ok(d.plans.some((p) => p.tasks.length > 0 && p.tasks.every((t) => t.steps.length)))
    assert.ok(d.plans.every((p) => p.map === null))
    assert.equal(B.read(r).status, 'conditional')
    assert.equal(C.read(r, null).parties.length, r.parties.length)
    assert.equal(F.exercise(r).ok, false)
    assert.equal(G.read(r, { coach, sim: E.sample() }).guide, false)
  }
}
console.log('3 local formats, seven foci, no private identity required')

// P01/P02 share one room, and never manufacture reported outcomes from simulations.
for (const kind of ['asym', 'tri']) {
  const tri = kind === 'tri',
    raw = B.sample(kind),
    start = ok(A.open(raw))
  const old = JSON.stringify(start),
    step = (r, action) => ok(B.apply(r, action))
  const bp = B.script(start)
  assert.deepEqual(
    bp.map((x) => [x.party, x.type, x.value]),
    [
      ['A', 'protect', 'M1'],
      ['B', 'ban', 'M3'],
      ['A', 'map', 'M1'],
      ['A', 'civ', 'C1'],
      ['A', 'civ', 'C2'],
      ['B', 'civ', 'C1'],
      ...(tri ? [['C', 'civ', 'C1']] : []),
    ],
  )
  const p = step(start, bp[0])
  assert.equal(B.apply(p, { ...bp[1], value: 'M1' }).ok, false)
  const playing = bp.slice(1).reduce(step, p)
  const v = B.read(playing),
    oldBP = copy(v)
  assert.equal(v.node, 'play')
  const sim = E.sample(),
    first = ok(G.freeze(playing, { party: 'A', sim }))
  const plan = ok(D.read(playing, { party: 'A', mode: 'deep', sim }))
  const card = relief(plan)
  assert.deepEqual(
    card.tasks.map((t) => t.role),
    ['前哨', '后备'],
  )
  assert.equal(card.check.slack, 4000)
  assert.equal(card.check.remaining, 20)
  assert.equal(G.freeze(playing, { party: 'A', sim: { ...sim, load: 61 } }).ok, false)
  const group = ok(F.exercise(playing, 'camp', playing.revision))
  const t = (x) => F.ticket(group, x)
  assert.equal(F.canSend(group, t('A1'), t('A2')), true)
  assert.equal(F.canSend(group, t('A1'), t('B1')), false)
  if (tri) assert.equal(F.canSend(group, t('C1'), t('B1')), false)
  const due = group.clock.ms + 50,
    sig = '转向北口'
  let box = ok(F.report(group, t('A1'), t('A2'), 'r7', sig, due))
  for (const [i, name] of ['delivered', 'received', 'confirmed'].entries()) {
    box.clock = { ms: due, seq: i + 1 }
    box = ok(F.collect(box, t('A2'), 'r7', name))
    const seen = ok(F.view(box, t('A2'))).inbox[0]
    assert.equal(seen.stage, name)
    assert.equal(seen.body, i ? sig : undefined)
    assert.equal(ok(F.view(box, t('B1'))).inbox.length, 0)
    // Receipt phase in service time gates an independent, hypothetical in-game acknowledgement.
    const move = { ...sim, ack: seen.confirmed ? 308000 : null }
    const afterReceipt = ok(D.read(playing, { party: 'A', mode: 'deep', sim: move }))
    assert.equal(!!relief(afterReceipt), i === 2)
    const local = x => x.plans.filter(p => p.id !== 'relief')
    assert.deepEqual(local(afterReceipt), local(plan))
    assert.equal(E.check(move).ok, i === 2)
  }
  const released = F.revoke(box, 'A2')
  assert.equal(F.view(released, t('A2')).ok, false)
  const fresh = F.reissue(released, 'A2')
  assert.equal(ok(F.view(fresh, F.ticket(fresh, 'A2'))).inbox.length, 0)
  let sealed = box
  for (const { seat } of v.lineup) {
    assert.equal(F.advance(sealed).ok, false)
    const vote = seat === 'C1' ? 'claim' : seat === 'B1' ? 'rush' : 'hold'
    const next = ok(F.seal(sealed, t(seat), vote))
    for (const { seat: y } of v.lineup)
      if (seat !== y) assert.deepEqual(F.view(next, t(y)), F.view(sealed, t(y)))
    sealed = next
  }
  const actual = ok(F.advance(sealed))
  assert.equal(actual.history[0].reserve, tri ? 'occupied' : 'free')
  assert.equal(actual.history[0].effects[0].fallback, tri ? 'home' : 'reserve')
  const base = E.base(playing.parties.map((x) => x.id))
  base.revision = playing.revision
  base.origin = box.binding
  base.parent = JSON.stringify([v.game, v.starts[0].id, 'cut300'])
  const fork = (id, move) => {
    let s = ok(E.fork(base, id, { plan: sim, ops: [] }))
    for (const side of base.parties)
      s = ok(E.seal(s, side, side === 'A' ? 'support' : side === 'B' ? move : 'claim', 1))
    return ok(E.advance(s))
  }
  const l = fork('left', 'feint'),
    r = fork('right', 'withdraw')
  const before = copy(E.seatView(l, 'A'))
  assert.equal(E.compare(l, r).first, 1)
  assert.equal(E.undo(r).status, 'undone')
  assert.deepEqual(E.seatView(l, 'A'), before)
  assert.equal(before.available, 20)
  assert.deepEqual(B.read(playing), oldBP)
  const w = tri ? 'C' : 'A'
  const pend = step(playing, { id: 'r1', type: 'report', winner: w })
  const confirm = { type: 'confirm', target: 'r1', id: 'k1' }
  const after = step(pend, confirm)
  assert.equal(step(after, confirm), after)
  const options = { party: 'A', sim: { ...sim, third: tri }, first, coach }
  const between = ok(G.read(after, options))
  assert.equal(between.guide, true)
  assert.deepEqual(between.outcome.used, ['M1'])
  assert.equal(between.outcome.map, 'M2')
  assert.deepEqual(between.first, plan)
  assert.deepEqual(
    relief(between.next).tasks.map((t) => t.role),
    ['后备', '前哨'],
  )
  assert.equal(relief(between.next).check.fallback, tri ? 'home' : 'reserve')
  const u = step(after, { type: 'undo', target: 'k1', id: 'u1' })
  for (const item of [pend, u]) {
    assert.deepEqual(B.read(item).used, [])
    assert.deepEqual(B.read(item).score, start.state.score)
    assert.equal(G.read(item, options).next, null)
    assert.deepEqual(B.read(item).picks, v.picks)
  }
  const change = copy(u.raw)
  if (tri) change.format.maxParties = 2
  else change.format.equal = true
  const blocked = ok(A.revise(u, change, u.revision))
  assert.equal(blocked.conflicts[0].code, tri ? 'TOO_MANY' : 'UNEQUAL')
  assert.equal(D.read(blocked, { sim }).plans.length, 0)
  assert.equal(F.exercise(blocked).ok, false)
  assert.equal(G.read(blocked, options).guide, false)
  const restored = ok(A.restore(blocked, u, blocked.revision))
  assert.deepEqual(B.read(restored), B.read(u))
  assert.equal(JSON.stringify(start), old)
  assert.deepEqual(B.read(playing), oldBP)
  console.log(kind, 'rights → team → branch → between → undo → rule reversal OK')
}

// checkB
{
  const e = require('../kit/event'),
    c = require('../kit/core'),
    a = require('node:assert/strict')
  let total = 0
  const pool = ['x', 'y', 'z'],
    op = Array.from({ length: 7 }, (_, k) => pool.filter((_, i) => ((k + 1) >> i) & 1))
  for (let first of op)
    for (let mid of op)
      for (let last of op) {
        const slots = [first, mid, last],
          answers = []
        for (let x of first)
          for (let y of mid)
            for (let z of last) if (new Set([x, y, z]).size === 3) answers.push([x, y, z])
        for (let p of [[], ...first.map((x) => [x])]) {
          let all = answers.filter((seq) => p.every((x, i) => seq[i] === x)),
            v = e.enumerate({ pool, slots, prefix: p })
          a.deepEqual([...v.legal].sort(), slots[p.length].filter((x) => !p.includes(x)).sort())
          a.deepEqual([...v.viable].sort(), [...new Set(all.map((seq) => seq[p.length]))].sort())
          a.equal(v.complete, true)
          a.equal(v.solutions.length, all.length)
          total++
        }
      }
  console.log('Independent drafts', total)
  for (let kind of ['asym', 'tri']) {
    let start = c.open(e.sample(kind)),
      bp = e.script(start).reduce((r, a) => e.apply(r, a), start),
      w = kind === 'asym' ? 'A' : 'C'
    let pend = e.apply(bp, { type: 'report', winner: w, id: 'r1' }),
      q = e.apply(pend, { type: 'confirm', id: 'k1' }),
      u = e.apply(q, { type: 'undo', id: 'u1' })
    for (let row of [bp, pend, q, u]) a.equal(row.ok, true, JSON.stringify(row.errors))
    a.equal(e.read(q).score[w], 1)
    a.equal(e.read(q).map, 'M2')
    a.equal(e.read(u).score[w], 0)
    a.deepEqual(e.read(u).used, [])
    a.equal(e.read(start).score[w], 0)
  }
}

// checkC
{
  const c = require('../kit/core'),
    p = require('../kit/profile'),
    a = require('node:assert/strict')
  let base = p.sample(),
    ro = c.open(base),
    main = p.read(ro, 'A1'),
    stats = (d) => d.parties.find((r) => r.id === 'A').current.players.find((r) => r.seat === 'A1').match
  let x = stats(main)
  a.deepEqual(
    [x.eligible, x.known, x.chosen, x.execution.rate, x.bounds],
    [5, 4, 3, [2, 3], { low: [3, 5], high: [4, 5] }],
  )
  for (let mask = 0; mask < 128; mask++) {
    let r = structuredClone(base)
    r.state.evidence = r.state.evidence.filter((e, i) => i === 0 || i > 7 || mask & (1 << (i - 1)))
    let prev = p.read(c.open(r), 'A1'),
      t = stats(prev)
    let [one, two, no, three, unknown] = [
      +!!(mask & 3),
      (mask >> 2) & 1,
      (mask >> 3) & 1,
      (mask >> 4) & 1,
      (mask >> 5) & 1,
    ]
    let yes = one + two + three,
      known = yes + no
    a.deepEqual([t.eligible, t.known, t.chosen], [known + unknown, known, yes], 'mask ' + mask)
    a.deepEqual(prev.parties.slice(1), main.parties.slice(1))
    let alt = structuredClone(base)
    for (let i = 1; i <= 7; i++) if (!(mask & (1 << (i - 1)))) alt.state.evidence[i].allow = ['B1']
    a.deepEqual(p.read(c.open(alt), 'A1'), prev)
    a.deepEqual(p.read(ro, 'A1'), main)
  }
  console.log('P04 128 subsets and permission pairs + restore OK')
}

// checkD
{
  const [c, b, p, d, e] = ['core', 'event', 'profile', 'planning', 'simulate'].map((n) =>
      require('../kit/' + n),
    ),
    a = require('node:assert/strict')
  let n = 0
  for (const key of ['duel', 'asym', 'tri']) {
    const r = c.open(b.sample(key))
    for (const { id, seats } of r.parties) {
      const init = () =>
        d.read(r, { party: id, sim: { ...e.sample(), ack: seats.length === 1 ? 'solo' : 308000 } })
      const base = init()
      for (const wood of [79, 80])
        for (const load of [60, 61])
          for (const depart of [311999, 312000, 312001])
            for (const ack of [308000, null])
              for (const third of key === 'tri' ? [true, false] : [false]) {
                const sim = { ...e.sample(), wood, load, depart, ack, third }
                const x = d.read(r, { party: id, sim })
                a.equal(
                  x.plans.some((p) => p.id === 'relief'),
                  e.check(sim).ok && (seats.length !== 1 || ack === 'solo'),
                  JSON.stringify({ id, sim, ok: x.ok }),
                )
                for (const plan of x.plans) {
                  a.deepEqual(plan.tasks.map((t) => t.seat).sort(), seats.slice().sort())
                  for (let i = 0; i < 8; i++) a.equal(d.tree(x, plan.id, i).depth, i)
                }
                a.deepEqual(init(), base)
                n++
              }
    }
  }
  console.log('D↔E', n)
}

// checkE
{
  const s = require('../kit/simulate'),
    a = require('node:assert/strict')
  const init = s.sample(),
    ref = s.check(init)
  let k = 0
  for (const wood of [0, 79, 80, 100, 160])
    for (const costs of [[80], [80, 80]])
      for (const load of [59, 60, 61])
        for (const depart of [308000, 311999, 312000, 312001, 313000])
          for (const route of ['main', 'detour'])
            for (const ack of [308000, null]) {
              const x = { ...init, wood, costs, load, depart, route, ack }
              const y = s.check(x)
              const expected =
                wood >= costs.length * 80 &&
                load <= 60 &&
                ack === 308000 &&
                depart <= (route === 'main' ? 312000 : 308000)
              a.equal(y.ok, expected, JSON.stringify([x, y]))
              a.deepEqual(s.check(init), ref)
              k++
            }
  for (let p of Object.keys(init)) {
    let t = structuredClone(init)
    delete t[p]
    a.ok(!s.check(t).ok, p)
    a.deepEqual(s.check(init), ref)
  }
  console.log('E', k, 'and', Object.keys(init).length, 'deletions, each restored')
}

// seal
{
  const s = require('../kit/simulate'),
    a = require('node:assert/strict'),
    ids = ['A', 'B', 'C']
  let count = 0
  const perm = (v) =>
    v.length ? v.flatMap((x) => perm(v.filter((y) => y !== x)).map((r) => [x, ...r])) : [[]]
  for (let [one, opp, other] of perm(ids))
    for (let response of ['withdraw', 'feint', 'delay'])
      for (let third of ['claim', 'hold']) {
        let vals = { [one]: 'support', [opp]: response, [other]: third },
          root = s.focus(s.base(ids), one, opp)
        let b0 = s.fork(root, 'left'),
          res = null
        for (let order of perm(ids)) {
          let b = b0
          for (let p of order) {
            let old = b
            b = s.seal(b, p, vals[p], 1)
            for (let y of ids) if (y !== p) a.deepEqual(s.seatView(b, y), s.seatView(old, y))
            a.equal(s.advance(old).ok, false)
          }
          let r = s.advance(b)
          a.equal(r.ok, true)
          a.equal(s.seatView(r, one).available, 20)
          a.equal(r.history[0].reserve, third === 'claim' ? 'occupied' : 'free')
          a.equal(r.history[0].effects[0].duty, response === 'withdraw' ? 'restore' : 'handoff')
          if (res) a.deepEqual(res.history, r.history)
          res = r
          count++
        }
      }
  console.log('Sealed', count, 'perspective, order, response, third side')
}

// checkF
{
  const b = require('../kit/event'),
    a = require('../kit/core'),
    f = require('../kit/team'),
    assert = require('node:assert/strict')
  let pos = 0,
    neg = 0,
    cases = 0
  for (const k of ['asym', 'tri']) {
    let r = a.open(b.sample(k)),
      bp = b.script(r).reduce(b.apply, r),
      pr = b.apply(bp, { type: 'report', winner: 'A', id: 'r' }),
      after = b.apply(pr, { type: 'confirm', id: 'c' }),
      last = b.apply(after, { type: 'undo', id: 'u' })
    for (const row of [r, bp, pr, after, last])
      for (let m = 0; m < 32; m++) {
        const w = {
          authorized: !!(m & 1),
          between: !!(m & 2),
          finalized: !!(m & 4),
          shared: !!(m & 8),
          paused: !!(m & 16),
        }
        const g = f.guide(b.read(row), w)
        assert.equal(g, row === after && m === 7)
        g ? pos++ : neg++
      }
    let s = f.sample(k),
      t = f.ticket(s, 'A2'),
      v = f.ticket(s, 'observer')
    for (let ms = 103950; ms <= 105000; ms += 5)
      for (let seq = 0; seq < 5; seq++) {
        const p = { ms, seq },
          out = f.view(s, t, p),
          other = f.view(s, v, p)
        const expected =
          ms < 104000 || (ms === 104000 && !seq)
            ? undefined
            : ms === 104000 && seq < 3
              ? seq === 1
                ? 'delivered'
                : 'received'
              : 'confirmed'
        assert.equal(out.inbox[0]?.stage, expected)
        assert.equal(
          other.published.some((x) => x.ref === 'p1'),
          ms >= 105000,
        )
        let z = structuredClone(s)
        z.messages[0].body = 'change'
        assert.deepEqual(other, f.view(z, v, p))
        if (!out.inbox[0]?.body) assert.deepEqual(out, f.view(z, t, p))
        cases++
      }
    assert.equal(f.view(f.revoke(s, 'A2'), t, s.clock).ok, false)
  }
  console.log({ pos, neg, cases })
}

// checkG
{
  const [c, b, d, e, f, g] = ['core', 'event', 'planning', 'simulate', 'team', 'evaluation'].map((k) =>
      require('../kit/' + k),
    ),
    a = require('node:assert/strict')
  let cases = 0
  for (let k of ['tri', 'asym']) {
    const r = c.open(b.sample(k)),
      start = b.script(r).reduce(b.apply, r)
    // Capture all parties before any outcome is reported on the shared opening.
    const before = r.parties.map(({ id: party, seats }) => {
      const sim = { ...e.sample(), ack: seats.length === 1 ? 'solo' : 308000 },
        first = g.freeze(start, { party, sim }),
        expected = d.read(start, { party, sim, mode: 'deep' })
      a.equal(first.ok, true)
      return {party, sim, first, expected}
    })
    for (const {party, sim, first, expected} of before) {
      for (let { id: w } of r.parties) {
        let p = b.apply(start, { type: 'report', winner: w, id: 'r' }),
          q = b.apply(p, { type: 'confirm', id: 'k' }),
          u = b.apply(q, { type: 'undo', id: 'u' })
        for (let i = 0; i < 32; i++) {
          const coach = {
              authorized: !!(i & 1),
              between: !!(i & 2),
              finalized: !!(i & 4),
              paused: !!(i & 8),
              shared: !!(i & 16),
            },
            opts = { first, sim, party, coach }
          for (const row of [p, q, u]) {
            let y = g.read(row, opts)
            let ok = row === q && i === 7
            a.equal(y.guide, ok, JSON.stringify([k, w, party, i, y.errors]))
            if (ok) {
              a.deepEqual(y.first, expected)
              a.equal(y.next.game, 2)
              a.equal(y.outcome.map, 'M2')
              a.equal(y.outcome.score[w], 1)
            } else {
              a.equal(y.first, null)
              a.equal(y.next, null)
            }
            cases++
          }
        }
      }
    }
  }
  console.log('G public projection and first', cases)
}

// diff
{
  const a = require('node:assert/strict'),
    g = require('../kit/evaluation')
  let x = g.sample(),
    n = 0
  for (const p of [null, 311999, 312000, 312001])
    for (const q of [null, 329999, 330000, 330001])
      for (const r of [null, 351999, 352000, 352001]) {
        let t = structuredClone(x),
          vals = [p, q, r]
        vals.forEach((v, i) => (t.observed[i].at = v))
        const y = g.review(t)
        const i = vals.findIndex((v, i) => v === null || v > [312000, 330000, 352000][i])
        a.equal(
          y.status,
          i < 0 ? 'aligned' : vals[i] === null ? 'unknown' : 'located',
          JSON.stringify([vals, y.errors]),
        )
        if (y.status === 'located') a.equal(y.firstDifference, t.observed[i].phase)
        n++
      }
  console.log('G temporal first diff', n)
}

// budget
{
  const [a, b, c, d, e] = ['core', 'event', 'profile', 'planning', 'simulate'].map((n) =>
      require('../kit/' + n),
    ),
    assert = require('node:assert/strict')
  for (const k of ['asym', 'duel', 'tri']) {
    let r = a.open(b.sample(k)),
      x = b.script(r).reduce(b.apply, r)
    let t = [0, 1].map((nodes) =>
      d.read(x, {
        mode: 'custom',
        budget: { nodes, paths: 1, replies: 6 },
        sim: { ...e.sample(), ack: k === 'duel' ? 'solo' : 308000 },
      }),
    )
    assert.deepEqual(t[0].plans, t[1].plans)
    assert.equal(t[0].status, 'ready')
    assert.equal(t[0].plans.length, 3)
    console.log(k, t[0].search.nodes, t[1].search.nodes, t[0].status)
  }
}

// compareL
{
  const a = require('node:assert/strict'),
    e = require('../kit/event'),
    fs = require('node:fs')
  const rows = fs
    .readFileSync(require('node:path').join(__dirname, '../sources.md'), 'utf8')
    .split('\n')
    .filter((l) => /^\|L\d\d\|/.test(l))
    .map((l) => l.split('|').slice(1))
  for (const n of [16, 18]) {
    const games = [],
      p = new Set()
    for (const [i, r, dt, left, right, score, s, maps] of rows.slice(0, n)) {
      p.add(left)
      p.add(right)
      const l = s.split('左').length - 1
      a.equal(maps.split('、').length, 4)
      a.equal(score, l + '-' + (4 - l))
      const award = (idx, w) => games.push({ id: i + '-' + idx, a: left, b: right, result: w })
      Array.from(s).forEach((w, k) => award(k, w === '左' ? left : right))
      if (l !== 2) award('set', l > 2 ? left : right)
    }
    const res = e.standings({ parties: [...p], games, advance: 4, points: { win: 1, loss: 0 } })
    a.equal(res.totals.VIT, 7)
    a.equal(res.totals.NOC, 11)
    a.equal(
      Object.values(res.totals).reduce((x, y) => x + y),
      games.length,
    )
    console.log('L', n, p.size, games.length)
    a.equal(p.size, 9)
    a.equal(games.length, n === 16 ? 77 : 87)
  }
}

// Only participating seats receive the cost and fallback of a replacement order.
{
 const [A,B,D,E]=['core','event','planning','simulate'].map(n=>require('../kit/'+n))
 const a=require('node:assert/strict')
 let rows=0, cards=0, blocked=0
 for (let len=2;len<=5;++len) {
  const raw=B.sample('tri')
  for (let i=3;i<=len;++i) {
   raw.parties[0].seats.push('A'+i)
   raw.format.event.roster.splice(i-1,0,{party:'A',seat:'A'+i,player:'person-A'+i,bench:[]})
  }
  const r=A.open(raw)
  a(r.ok)
  for(const seat of raw.parties[0].seats){
   const lock={plan:'relief',seat,role:'前哨'}
   const get=sim=>D.read(r,{mode:'deep',party:'A',sim,lock})
   const base=get(E.sample())
   a.equal(base.plans.length,3)
   const non=x=>x.plans.filter(p=>p.id!=='relief')
   const local=p=>p.tasks.filter(t=>t.role==='本区值守')
   const response=x=>x.plans.find(p=>p.id==='relief')
   for(const ack of [307999,308000,308001,null])
    for(const third of [false,true])
     for(const load of [60,61])
      for(const wood of [79,80])
       for(const geometry of [false,true]){
        const sim={...E.sample(),ack,load,wood,third,geometry}
        const x=get(sim)
        a(x.ok)
        ++rows
        a.deepEqual(non(x),non(base))
        for(const plan of x.plans)for(const t of plan.tasks){
         if(t.execution==='local-only'){
          ++cards
          a.doesNotMatch(t.fallback,/备用区/)
          a.deepEqual([t.deadline,t.load,t.notify,t.relief,t.cost],[null,null,[],null,0])
         }
        }
        const relief=response(x)
        const possible=ack===308000 && load<=60 && wood>=80 && geometry
        a.equal(!!relief,possible)
        if(!relief)++blocked
        else a.deepEqual(local(relief),local(response(base)))
       }
   a.deepEqual(get(E.sample()),base)
  }
 }
 a.deepEqual([rows,cards,blocked],[896,6964,868])
 console.log('H03 local steps',rows,cards,blocked)
}

// A registration is per slot. The preserved first assessment is series-wide.
{
  const [A, B, G] = ['core','event','evaluation'].map(n => require('../kit/'+n))
  const a = require('node:assert/strict')
  let count = 0
  for (const kind of ['asym','tri']) {
    let room = A.open(B.sample(kind))
    const {edition,series} = room.raw.format.event
    for (let slot=1;slot<=3;slot++) {
      room = B.script(room).reduce(B.apply,room)
      const {lineup,starts,game} = B.read(room)
      a.equal(game,slot)
      const start = starts[0].id
      const manifest = lineup.map(({party,seat,player}) => ({
        id:slot+'-'+seat,edition,series,slot,start,party,seat,player,at:room.state.cut,advice:null,
      }))
      const reg = G.register(room,manifest)
      a.equal(reg.ok,true)
      a.equal(G.register(room,structuredClone(manifest)),reg)
      const first = G.freeze(room)
      a.equal(first.ok,slot===1)
      if(slot!==1)a.equal(first.errors[0].code,'WINDOW')
      const cold = A.open(structuredClone(room.raw))
      a.equal(G.register(cold,manifest).errors[0].code,'WINDOW')
      a.equal(G.freeze(cold).errors[0].code,'WINDOW')
      room = B.apply(room,{id:'r'+slot,type:'report',target:start,winner:slot===2?'B':'A'})
      a.equal(G.register(room,manifest).errors[0].code,'WINDOW')
      room = B.apply(room,{id:'k'+slot,type:'confirm',target:'r'+slot})
      a(room.ok)
      count++
    }
    a.equal(B.read(room).ended,true)
  }
  console.log('Register / Freeze',count)
}

// A numerical match between a log length and an edit count proves nothing.
{
  const [A,B,G,E]=['core','event','evaluation','simulate'].map(name=>require('../kit/'+name))
  const assert=require('node:assert/strict')
  let counters={eligible:0,refused:0,replayed:0}
  const pad=(r,n)=>{
   for(let i=0;i<n;i++){let raw=structuredClone(r.raw);raw.state.cut={ms:i+10,seq:1};r=A.revise(r,raw,r.revision);assert(r.ok)}
   return r
  }
  function receipt(r,expected){
   const v=B.read(r), manifest=v.lineup.map(({party,seat,player})=>({id:'tag-'+seat,edition:r.raw.format.event.edition,series:r.raw.format.event.series,slot:v.game,start:v.starts[0].id,party,seat,player,at:r.state.cut,advice:'hold'}))
   assert.equal(B.openingEligible(r),expected)
   const reg=G.register(r,manifest),first=G.freeze(r,{sim:{...E.sample(),load:61}})
   assert.equal(reg.ok,expected)
   assert.equal(first.ok,expected&&v.game===1)
   if(!expected){assert.equal(first.errors[0].code,'WINDOW');assert.equal(reg.errors[0].code,'WINDOW');counters.refused++}
   else counters.eligible++
   return {first,reg}
  }
  for(const kind of ['duel','asym','tri']){
   const r=A.open(B.sample(kind)), bp=B.script(r)
   const live=bp.reduce(B.apply,r)
   for(let idx=1;idx<=bp.length;idx++){
    const early=bp.slice(0,idx).reduce(B.apply,r)
    const copy=A.open(early.raw)
    for(let gap of [-1,0,1]){
     const f=bp.slice(idx).reduce(B.apply,pad(copy,idx+gap))
     if(!gap)assert.equal(f.revision,f.raw.state.log.length+1)
     receipt(f,false)
    }
   }
   const reshaped=pad(A.open(live.raw),bp.length-1)
   const reverted=A.restore(reshaped,reshaped,reshaped.revision);assert(!reverted.ok)
   let past=A.open(live.raw),again=pad(past,bp.length-1)
   receipt(A.restore(again,past,again.revision),false)
   receipt(live,true)
   const reported=B.apply(live,{type:'report',id:'report',target:bp.at(-1).id,winner:'B'})
   const done=B.apply(reported,{type:'confirm',id:'confirm',target:'report'})
   assert.equal(B.read(done).completed,1)
   const replay=bp.reduce(B.apply,r)
   receipt(replay,false)
   const cold=A.open(done.raw)
   const second=B.script(cold)
   const injected=second.reduce(B.apply,pad(cold,done.raw.state.log.length))
   receipt(injected,false)
   const direct=second.reduce(B.apply,done)
   receipt(direct,true)
   const source=A.open(B.sample(kind))
   const late=bp.reduce(B.apply,source)
   const known=B.apply(late,{type:'report',id:'late',target:bp.at(-1).id,winner:'B'})
   assert.equal(B.read(known).node,'pending')
   receipt(late,false)
   counters.replayed++
  }
  console.log('Opening provenance',counters)
}

// Retained objects across an ordinary host edit must never issue a new receipt.
{
  const coach={authorized:true,between:true,finalized:true,paused:false,shared:false}
  let attempts=0, valid=0
  for(const kind of ['duel','asym','tri'])for(const prepared of [true,false])
    for(const edit of ['revise','restore','cut','report']) {
      const root=A.open(B.sample(kind)),bp=B.script(root)
      const play=bp.reduce(B.apply,root)
      const branch=bp.reduce(B.apply,root)
      const sim=E.sample()
      const v=B.read(play), manifest=v.lineup.map(({party,seat,player})=>({
        id:'uid-'+seat,edition:play.raw.format.event.edition,series:play.raw.format.event.series,
        slot:v.game,start:v.starts[0].id,party,seat,player,at:play.state.cut,advice:'hold'
      }))
      const observations=manifest.map(({id})=>({id,choice:'adopt',actual:'hold',reason:'练习',source:'unit'}))
      const token=prepared?G.register(play,manifest):null
      const sealed=prepared?G.freeze(play,{sim}):null
      const x=copy(play.raw)
      if(edit==='cut')x.state.cut={ms:999,seq:0}
      let r=play
      if(edit==='restore'){
        const prev=bp.slice(0,-1).reduce(B.apply,A.open(root.raw))
        assert.equal(A.restore(play,prev,play.revision).ok,false)
        assert.equal(B.openingEligible(play),true)
        const edited=A.revise(play,x,play.revision)
        r=ok(A.restore(edited,play,edited.revision))
      }else if(edit!=='report')r=ok(A.revise(play,x,play.revision))
      const p=ok(B.apply(r,{type:'report',id:'new-report',winner:'B'}))
      const q=ok(B.apply(p,{type:'confirm',id:'new-confirm',target:'new-report'}))
      for(const late of [play,branch,r,bp.reduce(B.apply,root)]){
        assert.equal(B.openingEligible(late),false)
        const lateReg=G.register(late,manifest),lateSeal=G.freeze(late,{sim:{...sim,load:61}})
        for(const result of [lateReg,lateSeal])assert.equal(result.errors[0].code,'WINDOW')
        assert.equal(G.cohort(q,lateReg,observations).ok,false)
        assert.equal(G.read(q,{first:lateSeal,sim,coach}).first,null)
        attempts++
      }
      const plan=G.read(q,{first:sealed,sim,coach})
      if(prepared){
        assert.equal(G.cohort(q,token,observations).labelled,manifest.length)
        assert.deepEqual(plan.first,D.read(play,{party:'A',mode:'deep',sim}))
        valid++
      }else assert.equal(plan.first,null)
    }
  console.log('Detached revisions',attempts,'blocked and',valid,'early receipts preserved')
}

// Importing a result at a different branch of the same root blocks a late opening.
{
  const coach={authorized:true,between:true,finalized:true,paused:false,shared:false}
  let probes=0, kept=0
  for(const kind of ['duel','asym','tri']){
    const from=A.open(B.sample(kind)),bp=B.script(from),probe=bp.reduce(B.apply,from)
    for(const {id:winner} of from.parties){
      const report={type:'report',id:'r',target:bp.at(-1).id,winner},confirm={type:'confirm',id:'k',target:'r'}
      const pending=ok(B.apply(probe,report)),confirmed=ok(B.apply(pending,confirm))
      for(let i=0;i<bp.length;i++)for(const uploaded of [pending,confirmed])for(const prepared of [true,false]){
        const root=A.open(B.sample(kind)),early=bp.slice(0,i).reduce(B.apply,root),live=bp.slice(i).reduce(B.apply,early)
        const sim=E.sample()
        const entries=B.read(live).lineup.map(({seat,party,player})=>({id:seat,seat,party,player,
          advice:'hold',at:live.state.cut,slot:1,start:bp.at(-1).id,
          edition:root.raw.format.event.edition,series:root.raw.format.event.series}))
        const obs=entries.map(({id})=>({id,choice:'adopt',actual:'hold',reason:'test',source:'test'}))
        const first=prepared?ok(G.freeze(live,{sim})):null
        const reg=prepared?ok(G.register(live,entries)):null
        const imported=ok(A.revise(early,copy(uploaded.raw),early.revision))
        assert.equal(B.read(imported).node,B.read(uploaded).node)
        for(const r of [live,bp.reduce(B.apply,root),imported]){
          assert(!B.openingEligible(r))
          assert.equal(G.freeze(r,{sim:{...sim,load:61}}).errors[0].code,'WINDOW')
          assert.equal(G.register(r,entries).errors[0].code,'WINDOW')
          probes++
        }
        const other=uploaded===pending?ok(B.apply(imported,confirm)):imported
        assert.equal(B.read(other).score[winner],1)
        const retro=G.register(live,entries)
        assert.equal(retro.errors[0].code,'WINDOW')
        const q=ok(B.apply(ok(B.apply(live,report)),confirm))
        assert.equal(G.cohort(q,retro,obs).ok,false)
        if(prepared){
          assert.equal(G.cohort(other,reg,obs).ok,false)
          assert.equal(G.read(other,{first,sim,coach}).first,null)
          assert.equal(G.cohort(q,reg,obs).labelled,entries.length)
          assert.deepEqual(G.read(q,{first,sim,coach}).first,D.read(live,{party:'A',sim,mode:'deep'}))
          kept++
        }
      }
    }
  }
  console.log('Observed sibling results',probes,'blocked and',kept,'originals retained')
}

// An identical import does not consume the following opening.
{
  let checks=0
  for(const kind of ['duel','asym','tri'])
    for(const slot of [1,2])for(const action of ['report','confirm'])
      for(const repeat of [1,2])for(const original of [false,true]){
        const origin=A.open(B.sample(kind))
        let past=origin
        for(let i=1;i<=slot;i++){
          const start=B.script(past).reduce(B.apply,past)
          const pending=ok(B.apply(start,{type:'report',id:'r'+i,winner:i===2?'B':'A'}))
          past=ok(B.apply(pending,{type:'confirm',id:'k'+i,target:'r'+i}))
        }
        const live=B.script(past).reduce(B.apply,past)
        const earlier=original?origin:past
        const x=copy(past.raw)
        const item=x.state.log.findLast(a=>a.type===action)
        for(let i=0;i<repeat;i++)x.state.log.push(Object.fromEntries(Object.entries(item).reverse()))
        const imported=ok(A.revise(earlier,x,earlier.revision))
        assert.deepEqual(B.read(imported),B.read(past))
        assert.equal(A.exposedThrough(live),slot)
        assert.equal(B.openingEligible(live),true)
        const v=B.read(live),manifest=v.lineup.map(({party,seat,player})=>({
          party,seat,player,id:seat,slot:slot+1,start:v.starts[0].id,at:live.state.cut,advice:null,
          edition:live.raw.format.event.edition,series:live.raw.format.event.series
        }))
        const receipt=ok(G.register(live,manifest))
        assert.equal(G.register(live,copy(manifest)),receipt)
        assert.equal(G.freeze(live).errors[0].code,'WINDOW')
        checks++
      }
  console.log('Repeated imports',checks,'later openings preserved')
}

// Splitting a report stream, even under stale position fields, cannot hide the next report.
{
  let cuts=0, bad=0, clean=0, clear=0
  const play=r=>ok(B.script(r).reduce(B.apply,r))
  const log=(holder,l)=>{const x=copy(holder.raw);x.state.log=copy(l);return x}
  const old=(r,x)=>ok(A.revise(r,x,r.revision))
  for(const kind of ['duel','asym','tri']){
    const ref=A.open(B.sample(kind)), forms=[ref], ops=[], ends=[]
    let cursor=ref
    for(let slot=1;slot<=3;slot++){
      const p=play(cursor),winner=slot===2?'B':'A'
      const report={id:'r'+slot,type:'report',target:B.read(p).starts.at(-1).id,winner}
      const pen=ok(B.apply(p,report)),end=ok(B.apply(pen,{type:'confirm',id:'k'+slot,target:report.id}))
      forms.push(p,pen,end)
      ops.push(report)
      ends.push(end)
      cursor=end
    }
    for(let slot=2;slot<=3;slot++){
      const full=forms[3*slot-1].raw.state.log
      // Vary both the split point and the header attached to each part.
      for(let i=0;i<full.length;i++){
        for(const middle of [ref,forms[3*slot-5],forms[3*slot-4],forms[3*slot-3]]){
          for(const final of [ref,forms[3*slot-4],forms[3*slot-2],forms[3*slot-1]]){
            const source=A.open(ref.raw)
            const partial=old(source,log(middle,full.slice(0,i)))
            const r=old(partial,log(final,full))
            if(A.exposedThrough(r)<slot)bad++
            cuts++
          }
        }
      }
      // Use an authentic retained opening. Same-root partial imports cannot authorize a new study.
      for(const variant of ['lag','ended','correct','undo','repeat','full','control']){
        const root=A.open(ref.raw), live=full.slice(0,-1).reduce(B.apply,root)
        assert.equal(B.openingEligible(live),true)
        let prefix=ends[slot-2],parent=root
        if(variant==='correct'){
          const change={id:'x'+slot,type:'correct',target:'k'+(slot-1),winner:slot===2?'A':'B'}
          parent=old(root,prefix.raw)
          prefix=ok(B.apply(prefix,change))
        }
        if(variant==='undo'){
          const u=ok(B.apply(prefix,{id:'u'+slot,type:'undo',target:'k'+(slot-1)}))
          parent=old(root,prefix.raw);parent=old(parent,u.raw)
          prefix=ok(B.apply(u,{type:'confirm',id:'z'+slot,target:'r'+(slot-1)}))
        }
        const mid=copy(prefix.raw)
        if(variant==='ended'){
          mid.format.bestOf=slot-1
          mid.format.event.order=mid.format.event.order.slice(0,slot-1)
        }
        if(variant==='repeat')mid.state.log.push(copy(mid.state.log.at(-1)))
        if(variant!=='control'){
          mid.state.node=variant==='lag'?'pending':'post';mid.state.game=slot-1
        }
        if(variant!=='full')parent=old(parent,mid)
        if(variant==='control'){
          assert.equal(B.openingEligible(live),true);clear++;continue
        }
        const last=log(live,[...prefix.raw.state.log,...full.slice(ends[slot-2].raw.state.log.length)])
        old(parent,last)
        assert(A.exposedThrough(live)>=slot)
        assert(!B.openingEligible(live))
        const v=B.read(live)
        const entries=v.lineup.map(({party,seat,player})=>({id:seat,party,seat,player,slot,
          edition:live.raw.format.event.edition,series:live.raw.format.event.series,
          start:v.starts[0].id,at:live.state.cut,advice:'hold'}))
        const late=G.register(live,entries)
        assert.equal(late.errors[0].code,'WINDOW')
        const reported=ok(B.apply(live,ops[slot-1]))
        const outcome=ok(B.apply(reported,{type:'confirm',id:'k'+slot,target:'r'+slot}))
        assert.equal(G.cohort(outcome,late,[]).ok,false)
        clean++
      }
    }
  }
  assert.equal(bad,0)
  console.log('Segmented results',cuts,bad,clean,clear)
}

// Only filling in missing prior games leaves the new opening intact.
{
  let tested=0, overcount=0
  for(const kind of ['duel','asym','tri']){
    const play=r=>ok(B.script(r).reduce(B.apply,r))
    for(let slot=2;slot<=3;slot++){
      const source=A.open(B.sample(kind))
      let history=source
      for(let j=1;j<slot;j++)
        history=ok(B.apply(ok(B.apply(play(history),{type:'report',id:'r'+j,winner:j===1?'A':'B'})),{type:'confirm',id:'k'+j}))
      const log=history.raw.state.log
      for(let i=-1;i<log.length;i++){
        const root=A.open(source.raw)
        const correct=log.reduce(B.apply,root)
        const p=play(correct)
        const raw=copy(history.raw)
        if(i<0)delete raw.state.log
        else raw.state.log=raw.state.log.slice(0,i)
        const partial=ok(A.revise(root,raw,root.revision))
        const received=ok(A.revise(partial,history.raw,partial.revision))
        assert.deepEqual(B.read(received),B.read(correct))
        if(A.exposedThrough(received)!==slot-1||!B.openingEligible(p))overcount++
        tested++
      }
    }
  }
  console.log('Full history after partial intake',tested,overcount)
  assert.equal(overcount,0)
}

// An outdated heading cannot undo a valid later confirmation.
{
  let cases=0
  for(const kind of ['duel','asym','tri'])for(const continuation of [false,true]){
    const root=A.open(B.sample(kind))
    let now=root
    for(let j=1;j<=2;j++){
      const p=B.script(now).reduce(B.apply,now)
      now=ok(B.apply(ok(B.apply(p,{type:'report',id:'r'+j,winner:j===1?'A':'B'})),{type:'confirm',id:'k'+j}))
    }
    const live=B.script(now).reduce(B.apply,now)
    const correct={type:'correct',target:'k1',id:'x1',winner:'A'}
    const stale=copy(now.raw)
    stale.state.log.push(correct)
    Object.assign(stale.state,{node:'between',game:2,score:{...stale.state.score,B:0}})
    const old=ok(A.revise(now,stale,now.revision))
    if(continuation){
      const raw=copy(live.raw)
      raw.state.log.splice(now.raw.state.log.length,0,correct)
      raw.state.log.push({type:'report',id:'r3',winner:'A',target:B.read(live).starts[0].id})
      const arrived=ok(A.revise(old,raw,old.revision))
      assert(A.exposedThrough(arrived)>=3)
      assert(!B.openingEligible(live))
    }else{
      const raw=copy(now.raw)
      raw.state.log.push(correct,raw.state.log.at(-1))
      const corrected=ok(A.revise(old,raw,old.revision))
      assert.equal(B.read(corrected).status,'ready')
      assert.equal(A.exposedThrough(corrected),2)
      assert(B.openingEligible(live))
    }
    cases++
  }
  console.log('Retained later confirmations',cases)
}

// A late metadata refresh must not move an in-flight event; a replay is not game four.
{
  const top=A.exposedThrough
  let partial=0,reopened=0
  for(const start of [2,8,69])for(let mask=0;mask<4;mask++){
    const r=A.open({format:'手录尾段',parties:['甲','乙'],state:{node:'play',game:start,log:[]}})
    const series=[{type:'report',id:'r',winner:'甲'},{type:'confirm',id:'k',target:'r'},{type:'report',id:'r2',winner:'乙'}]
    let v=r
    for(let i=0;i<3;i++)if(i===2||(mask>>i)&1){
      const x=copy(r.raw)
      x.state.game=1
      x.state.log=series.slice(0,i+1)
      v=ok(A.revise(v,x,v.revision))
    }
    assert.equal(top(v),start+1)
    partial++
  }
  for(let kind of ['duel','asym','tri'])for(const mode of ['firstMajority','all']){
    const s=B.sample(kind);s.format.stop=mode
    let p=A.open(s)
    for(let i=1;i<=3;i++){
      const start=B.script(p).reduce(B.apply,p)
      const winner=i===2?'A':i===3&&kind==='tri'?'C':'B'
      p=ok(B.apply(ok(B.apply(start,{type:'report',id:'r'+i,winner})),{type:'confirm',id:'k'+i}))
    }
    const early=ok(B.apply(p,{type:'correct',target:'k1',id:'x',winner:'A'}))
    assert.equal(B.read(early).completed,mode==='firstMajority'?2:3)
    const q=ok(B.apply(early,{type:'correct',target:'x',id:'y',winner:'B'}))
    assert.equal(top(q),3)
    if(mode==='firstMajority'){
      const start=B.script(q).reduce(B.apply,q)
      assert.equal(B.openingEligible(start),false)
      const p2=ok(B.apply(start,{type:'report',id:'replayed',winner:'A'}))
      assert.equal(top(p2),3)
    }
    reopened++
  }
  console.log('In-flight progress and revised termination',partial,reopened)
}

// Replacing the whole log with a later slot, including a lone result.
{
 let wrong=0,t=0,refused=0,legit=0
 for(const kind of ['duel','asym','tri']){
   function series(root,slot){
     for(let i=1;i<slot;i++){
        const p=ok(B.script(root).reduce(B.apply,root))
        root=ok(B.apply(ok(B.apply(p,{type:'report',id:'r'+i,target:B.read(p).starts.at(-1).id,winner:i===1?'A':'B'})),{type:'confirm',id:'k'+i,target:'r'+i}))
     }
     return root
   }
   for(const slot of [2,3]){
     for(const home of ['between','root','empty','prev']){
       for(const suffix of ['civ','report']){
         for(const explicit of [true,false]){
           for(const via of ['once','split']){
             const root=ok(A.open(B.sample(kind))),c=series(root,slot),p=ok(B.script(c).reduce(B.apply,c))
             assert.equal(B.openingEligible(p),true)
             const v=B.read(p),start=v.starts.at(-1).id
             const report={type:'report',id:'later',winner:'B',...(explicit?{target:start}:{})}
             const n=home==='prev'?series(root,slot-1):home==='root'?root:c
             let parent=n
             if(home==='empty'){
               const empty=copy(c.raw);empty.state.log=[]
               parent=ok(A.revise(n,empty,n.revision))
             }
             let x=copy(p.raw)
             x.state.log = suffix==='civ'?x.state.log.slice(c.raw.state.log.length):[]
             if(via==='split')parent=ok(A.revise(parent,x,parent.revision))
             x.state.log.push(report)
             const y=ok(A.revise(parent,x,parent.revision))
             const late=G.register(p,v.lineup.map(({party,seat,player})=>({id:'m'+seat,edition:p.raw.format.event.edition,series:p.raw.format.event.series,slot,start,party,seat,player,at:p.state.cut,advice:'hold'})))
             let fail=B.openingEligible(p)||!!late.ok
             const end=ok(B.apply(ok(B.apply(p,report)),{id:'lc',type:'confirm',target:'later'}))
             if(late.ok){assert(G.cohort(end,late,[]).ok)}
             else {assert.equal(late.errors[0].code,'WINDOW');assert(!G.cohort(end,late,[]).ok);refused++}
             t++;if(fail)wrong++
           }
         }
       }
     }
     for(const piece of ['all','bp','report','none']){
       const root=ok(A.open(B.sample(kind))),c=series(root,slot),p=ok(B.script(c).reduce(B.apply,c))
       const raw=copy(c.raw),log=raw.state.log
       raw.state.log=piece==='all'?log:piece==='bp'?log.slice(0,3):piece==='report'?log.filter(k=>k.type==='report').slice(0,1):[]
       const z=ok(A.revise(c,raw,c.revision))
       if(B.openingEligible(p))legit++
     }
   }
 }
 assert.deepEqual([t,wrong,refused,legit],[192,0,192,24])
 console.log('Only current game reports',t,wrong,refused,'older',legit)
}

{
  // The same terminal fragment can arrive before an authentic opening exists.
  let denied=0,late=0,control=0,blocked=0
  for(const kind of ['duel','asym','tri']) for(const fixed of [false,true]){
    const raw=B.sample(kind)
    if(fixed){
      raw.format.text='预排三张独立固定图，不进行首局地图禁选。'
      raw.format.event.turns=[]
      raw.format.event.order=['F1','F2','F3'].map(fixed=>({fixed}))
    }
    const ref=ok(A.open(raw)),before=[ref],played=[],reports=[]
    for(let s=1;s<=3;s++){
      const p=ok(B.script(before.at(-1)).reduce(B.apply,before.at(-1)))
      const rep={id:'r'+s,type:'report',target:B.read(p).starts[0].id,winner:s===2?'B':'A'}
      played.push(p);reports.push(rep)
      before.push(ok(B.apply(ok(B.apply(p,rep)),{id:'k'+s,type:'confirm'})))
    }
    for (const n of [1,2]){
      const c=before[n], p=played[n], pos=c.raw.state.log.length
      const finish=root=>p.raw.state.log.reduce(B.apply,root)
      const check=(origin,x)=>ok(A.revise(origin,x,origin.revision))
      for(const last of ['one','pair','slot','two','confirm','manual']){
        for (const explicit of [true,false])for(const prior of [true,false])for(const rekey of [true,false]){
          const base=ok(A.open(raw)),live=prior?finish(base):null
          if(live)assert(B.openingEligible(live))
          const x=copy(c.raw),rep=copy(reports[n])
          if(!explicit)delete rep.target
          const tail=p.raw.state.log.slice(last==='two'?before[n-1].raw.state.log.length:pos)
          x.state.log=[...copy(last==='one'||last==='manual'?[]:last==='pair'?tail.slice(-1):tail),rep]
          if(last==='manual') {x.format='手录局间记录';x.parties=x.parties.map(t=>({id:t.id}))}
          if(last==='confirm')x.state.log.push({id:'k'+(n+1),type:'confirm'})
          if(rekey)for(const a of x.state.log){a.id='X'+a.id;if(a.target)a.target='X'+a.target}
          check(base,x)
          const result=live||finish(base)
          assert.equal(B.read(result).game,n+1)
          if(B.openingEligible(result))late++;else denied++
        }
      }
      for(const partial of [0,1,pos-1,pos]){
        const base=ok(A.open(raw)), x=copy(c.raw)
        x.state.log=x.state.log.slice(0,partial)
        check(check(base,x),copy(c.raw))
        if(B.openingEligible(finish(base)))control++;else blocked++
      }
    }
  }
  assert.deepEqual([denied,late,control,blocked],[576,0,48,0])
  console.log('Earlier and later receipt',denied,late,control,blocked)
}

// A ruling that leaves the draft intact may fall between two seat choices.
{
  let count=0,blocked=0,trials=0
  for(const kind of ['duel','asym','tri']){
    function next(r,i){
      const p=ok(B.script(r).reduce(B.apply,r))
      return ok(B.apply(ok(B.apply(p,{id:'r'+i,type:'report',winner:i===1?'A':'B'})),{id:'k'+i,type:'confirm'}))
    }
    for(const slot of [2,3])for(let target=1;target<slot;target++){
      const limit=ok(A.open(B.sample(kind))).parties.flatMap(p=>p.seats).length
      for(let cut=0;cut<limit;cut++){
        const root=ok(A.open(B.sample(kind)))
        const c=slot===2?next(root,1):next(next(root,1),2)
        const m=B.script(c).slice(0,cut).reduce(B.apply,c)
        const q=ok(B.apply(m,{id:'cor',type:'correct',target:'k'+target,winner:target===1?'A':'B'}))
        const p=ok(B.script(q).reduce(B.apply,q))
        assert.equal(B.read(p).game,slot)
        assert.equal(B.read(p).node,'play')
        count++
        if(!B.openingEligible(p))blocked++
        ok(B.apply(p,{type:'report',id:'seen',winner:'A'}))
        assert(!B.openingEligible(p))
        trials++
      }
    }
  }
  assert.deepEqual([count,blocked,trials],[27,0,27])
  console.log('Correction during a partial draft',count,blocked,trials)
}

// Repeated map turns are not unique to the first slot.
{
  // The same terminal fragment can arrive before an authentic opening exists.
  let denied=0,late=0,control=0,blocked=0
  for(const kind of ['duel','asym','tri']) for(const fixed of [true]){
    const raw=B.sample(kind)
    if(fixed){
      raw.format.text='三局均由甲选图，无保护和禁用轮次。'
      raw.format.event.turns=[]
      raw.format.event.order=[1,2,3].map(()=>({pick:'A'}))
    }
    const ref=ok(A.open(raw)),before=[ref],played=[],reports=[]
    for(let s=1;s<=3;s++){
      const p=ok(B.script(before.at(-1)).reduce(B.apply,before.at(-1)))
      const rep={id:'r'+s,type:'report',target:B.read(p).starts[0].id,winner:s===2?'B':'A'}
      played.push(p);reports.push(rep)
      before.push(ok(B.apply(ok(B.apply(p,rep)),{id:'k'+s,type:'confirm'})))
    }
    for (const n of [1,2]){
      const c=before[n], p=played[n], pos=c.raw.state.log.length
      const finish=root=>p.raw.state.log.reduce(B.apply,root)
      const check=(origin,x)=>ok(A.revise(origin,x,origin.revision))
      for(const last of ['one','pair','slot','two','confirm','manual']){
        for (const explicit of [true,false])for(const prior of [true,false]){
          const base=ok(A.open(raw)),live=prior?finish(base):null
          if(live)assert(B.openingEligible(live))
          const x=copy(c.raw),rep=copy(reports[n])
          if(!explicit)delete rep.target
          const tail=p.raw.state.log.slice(last==='two'?before[n-1].raw.state.log.length:pos)
          x.state.log=[...copy(last==='one'||last==='manual'?[]:last==='pair'?tail.slice(-1):tail),rep]
          if(last==='manual') {x.format='手录局间记录';x.parties=x.parties.map(t=>({id:t.id}))}
          for(const a of x.state.log){a.id='X'+a.id;if(a.target)a.target='X'+a.target}
          if(last==='confirm')x.state.log.push({id:'k'+(n+1),type:'confirm'})
          check(base,x)
          const result=live||finish(base)
          assert.equal(B.read(result).game,n+1)
          if(B.openingEligible(result))late++;else denied++
        }
      }
      for(const partial of [0,1,pos-1,pos]){
        const base=ok(A.open(raw)), x=copy(c.raw)
        x.state.log=x.state.log.slice(0,partial)
        check(check(base,x),copy(c.raw))
        if(B.openingEligible(finish(base)))control++;else blocked++
      }
    }
  }
  assert.deepEqual([denied,late,control,blocked],[144,0,24,0])
  console.log('The same side chooses maps',denied,late,control,blocked)
}
{
  let blocked=0,total=0
  for(const k of ['duel','asym','tri']) for (const n of [2,3])for(const type of ['report','restart','resume']){
    const base=A.open(B.sample(k));let c=base,first
    for(let i=1;i<n;i++){
      const p1=ok(B.script(c).reduce(B.apply,c))
      if(i===1)first=B.read(p1).starts[0].id
      c=ok(B.apply(ok(B.apply(p1,{id:'r'+i,type:'report',winner:i===1?'A':'B'})),{id:'c'+i,type:'confirm'}))
    }
    const p=ok(B.script(c).reduce(B.apply,c))
    const z=copy(c.raw)
    z.state.log=[...p.raw.state.log.slice(c.raw.state.log.length),{type,id:'rr',target:first,...(type==='report'?{winner:'A'}:{})}]
    ok(A.revise(c,z,c.revision))
    total++;if(!B.openingEligible(p))blocked++
  }
  assert.deepEqual([total,blocked],[18,18])
  console.log('Contradictory targets',total,blocked)
}

// Old progress at a new play header is still older progress.
{
 let n=0,err=0
 for(const kind of ['duel','asym','tri'])for(const t of ['restart','resume'])for(const mode of ['single','complete','twice','twice-full'])for(const step of [1,2]){
    const root=ok(A.open(B.sample(kind)))
    let a=ok(B.script(root).reduce(B.apply,root))
    const old={id:'old',type:t,target:B.read(a).starts.at(-1).id}
    const back=ok(B.apply(a,old))
    let c=ok(B.apply(ok(B.apply(back,{id:'r',type:'report',winner:'A'})),{id:'k',type:'confirm'}))
    if(step===2)c=ok(B.apply(ok(B.apply(B.script(c).reduce(B.apply,c),{id:'r2',type:'report',winner:'B'})),{id:'k2',type:'confirm'}))
    const p=ok(B.script(c).reduce(B.apply,c))
    assert.equal(B.openingEligible(p),true)
    const raw=copy(p.raw)
    raw.state.log=copy(['single','twice'].includes(mode)?[old]:back.raw.state.log)
    if(mode.startsWith('twice'))raw.state.log.push(old)
    ok(A.revise(c,raw,c.revision))
    if(!B.openingEligible(p))err++
    n++
 }
 assert.deepEqual([n,err],[48,0])
 console.log('Old restart or resume beneath next draft',n,err)
}

{
// Genuine first-game IDs differ from the IDs used by any of the three preview tools.
const c=C.sample(), joint=B.sample('tri')
joint.format.event.edition='cup-26'
joint.format.event.roster.forEach((x,i) => {x.player='p0'+(i+1)})
joint.state.cut=c.state.cut
joint.state.evidence=c.state.evidence
const evidence = (x,id) => x.state.evidence.find(r => r.id===id)
evidence(joint,'scope').value.format=copy(joint.format)
const context = {build:'demo-1',mode:'2+1+1',map:'M1',level:'demo-even',rules:'open-1',metric:'north-v1',
  roles:[{party:'A',seat:'A1',role:'机动',civ:'C1'},{party:'A',seat:'A2',role:'边路',civ:'C2'},
    {party:'B',seat:'B1',role:'独立',civ:'C3'},{party:'C',seat:'C1',role:'独立',civ:'C4'}]}

let cases=0,changed=0,allowed=0
for(const kind of ['duel','asym','tri'])for(const path of ['B','C','D']){
 if(kind!=='tri'&&path==='C')continue
 const sample=path==='C'?joint:B.sample(kind)
 const bp=B.script(ok(A.open(sample))).map(a=>({...a,id:'actual-'+a.id}))
 const src=path==='B'?'bp-'+bp.length:path==='D'?'d-'+(bp.length-1):'profile-probe-'+(bp.length-1)
 for(const lookup of [false,true]){
   const r=ok(A.open(sample))
   if(lookup){
     if(path==='B')assert.equal(B.script(r).length,bp.length)
     if(path==='C')ok(C.forEvent(r,'A1',context))
     if(path==='D')ok(D.read(r,{mode:'deep',sim:{...E.sample(),...(kind==='duel'?{ack:'solo'}:{})}}))
   }
   const p=bp.reduce(B.apply,r)
   const b=ok(B.apply(ok(B.apply(p,{id:'real-r',type:'report',winner:'A'})),{id:'real-k',type:'confirm'}))
   const p2=ok(B.script(ok(A.open(b.raw))).reduce(B.apply,b))
   assert.equal(B.openingEligible(p2),true)
   const x=copy(b.raw)
   x.state.log=[{type:'report',id:'stray',winner:'B',target:src}]
   ok(A.revise(b,x,b.revision))
   const verdict=B.openingEligible(p2)
   if(verdict)allowed++
   if(verdict||A.exposedThrough(p2)!==Number.MAX_SAFE_INTEGER)changed++
   cases++
 }
}
assert.deepEqual([cases,changed,allowed],[14,0,0])
console.log('Uncommitted start names',cases,changed,allowed)
}

// Do not reuse the empty cursor of an unanchored fragment at re-entry.
{
 let bad=0,total=0,open=0,check=0
 for(const kind of ['duel','asym','tri'])for(const slot of [2,3])
 for(const edit of ['plain','seats','series','turns','edition'])
 for(const interim of [false,true])for(const timing of ['early','later']){
    function course(r){
       for(let j=1;j<slot;j++){
         const p=ok(B.script(r).reduce(B.apply,r))
         r=ok(B.apply(ok(B.apply(p,{id:'r'+j,type:'report',winner:j===1?'A':'B'})),{id:'k'+j,type:'confirm'}))
       }
       return r
    }
    const root=ok(A.open(B.sample(kind))),c=course(root)
    const actual=ok(B.script(c).reduce(B.apply,c))
    const change=(parent,x)=>ok(A.revise(parent,x,parent.revision))
    const q=copy(c.raw)
    if(edit==='plain')q.format='手录'
    if(edit==='seats')q.parties=q.parties.map(({id})=>({id}))
    if(edit==='series')q.format.event.series='edited'
    if(edit==='edition')q.format.event.edition='edited'
    if(edit==='turns')q.format.event.turns=[]
    let v=change(c,q)
    if(interim)v=change(v,q)
    if(timing==='later')v=change(v,c.raw)
    if(B.openingEligible(actual))open++
    const x=copy(actual.raw)
    x.state.log.slice(c.raw.state.log.length).forEach((action,j)=>{action.id='fresh'+j})
    const rep={type:'report',id:'new',winner:'B'}
    x.state.log.push(rep)
    change(v,x)
    if(B.openingEligible(actual))bad++
    const view=B.read(actual)
    const late=G.register(actual,view.lineup.map(({party,seat,player})=>({id:seat,party,seat,player,slot,
          edition:actual.raw.format.event.edition,series:actual.raw.format.event.series,
          start:view.starts[0].id,at:actual.state.cut,advice:'hold'})))
    const outcome=ok(B.apply(ok(B.apply(actual,rep)),{id:'seal',type:'confirm'}))
    if(!late.ok && !G.cohort(outcome,late,[]).ok)check++
    total++
 }
 assert.deepEqual([total,open,bad,check],[120,120,0,120])
 console.log('Return from a fragment to a complete source',total,open,bad,check)
}

{
 let n=0,blocked=0,kept=0
 for(const k of ['duel','asym','tri'])for(const target of ['not-there',null,'other-slot',0]){
    const root=ok(A.open(B.sample(k))),p=ok(B.script(root).reduce(B.apply,root))
    const c=ok(B.apply(ok(B.apply(p,{type:'report',id:'first',winner:'A'})),{type:'confirm',id:'decide',target:'first'}))
    const live=ok(B.script(c).reduce(B.apply,c))
    if(B.openingEligible(live))kept++
    const x=copy(c.raw);x.state.log.at(-1).target=target
    const z=ok(A.revise(root,x,root.revision))
    if(!B.openingEligible(live))blocked++
    n++
 }
 assert.deepEqual([n,kept,blocked],[12,12,12])
 console.log('Confirmation missing its report',n,kept,blocked)
}

{
 let n=0
 for(const [from,to] of [['A1','C1'],['A2','C1'],['C1','A1'],['C1','A2']])for(const stage of [0,1,2,3]){
    let s=ok(F.exercise(ok(A.open(B.sample('tri')))))
    const flip=(a,b)=>{s=ok(F.relate(s,from[0],to[0],a,b))}
    const tick=t=>s.clock={ms:t,seq:1}
    const send=(id,due)=>ok(F.report(s,F.ticket(s,from),F.ticket(s,to),id,id+' notice',due))
    const step=(id,op)=>F.collect(s,F.ticket(s,to),id,op)
    const show=()=>F.view(s,F.ticket(s,to),s.clock).inbox
    tick(100000);flip(true,true);s=send('r1',100005)
    const steps=['delivered','received','confirmed']
    for(let i=0;i<stage;i++){tick(100005+i);s=ok(step('r1',steps[i]))}
    tick(100010);flip(true,false);tick(100012);flip(true,true)
    assert.deepEqual(show(),[])
    for (const op of steps)assert(!step('r1',op).ok)
    s=send('r2',100016);tick(100016);s=ok(step('r2','delivered'));tick(100017);s=ok(step('r2','received'))
    assert.deepEqual(show().map(row=>row.body),['r2 notice'])
    n++
 }
 console.log('Closed communication does not revive',n)
}

// A single isolated report tied to an old slot is not two unresolved reports.
// Keep all variants on independent roots. Each test begins at game two.
{
 const expected={full:0,slice:0,split:0,single:3,exact:3,retry:3,reversed:0,fresh:0,siblings:0}
 const counts={}
 for(const kind of ['duel','asym','tri'])for(const variant of Object.keys(expected)) {
   const root=ok(A.open(B.sample(kind))),p=ok(B.script(root).reduce(B.apply,root))
   const r={type:'report',id:'r1',winner:'A',target:B.read(p).starts[0].id}
   const conf=ok(B.apply(ok(B.apply(p,r)),{id:'k',type:'confirm',target:r.id}))
   const live=ok(B.script(conf).reduce(B.apply,conf))
   const other={...r,id:'other',winner:'B'}, third={...r,id:'third'}
   assert(B.openingEligible(live))
   const put=(q,log)=>ok(A.revise(q,{...p.raw,state:{...p.raw.state,log}},q.revision))
   if(variant==='split'||variant==='siblings'){
     const v=put(root,[r])
     put(variant==='split'?v:root,[other])
   } else {
     const cases={single:[other],exact:[r],retry:[r,r],fresh:[third,other],reversed:[other,r],
       full:[...p.raw.state.log,r,other],slice:[r,other]}
     put(root,cases[variant])
   }
   counts[variant]=(counts[variant]||0)+Number(B.openingEligible(live))
 }
 assert.deepEqual(counts,expected)
 console.log('Conflicting same-opening reports and controls',27)
}

// Test the host grant transition independently of message timing.
{
 let n=0,closed=0,preserved=0
 for(const kind of ['asym','tri'])for(const [from,to] of [['A1','A2'],['A2','A1'],...kind==='tri'?[['A1','C1'],['C1','A2']]:[]])
 for(const key of ['team','sharing'])for(const stage of [0,1,2,3]){
   let s=ok(F.exercise(ok(A.open(B.sample(kind))))), t=id=>F.ticket(s,id)
   const cross=from[0]!==to[0], affected=!cross||key==='sharing'
   const tick=()=>s.clock={ms:s.clock.ms+1,seq:1}
   s.clock={ms:100000,seq:1}
   if(cross)s=ok(F.relate(s,from[0],to[0],true,true))
   const fire=id=>F.report(s,t(from),t(to),id,'text '+id,s.clock.ms+1)
   const step=(id,i)=>F.collect(s,t(to),id,['delivered','received','confirmed'][i])
   const inbox=()=>F.view(s,t(to),s.clock).inbox
   tick();s=ok(fire('r1'))
   for(let i=0;i<stage;i++){tick();s=ok(step('r1',i))}
   tick();s=ok(F.channel(s,key,false));s=ok(F.resume(JSON.parse(JSON.stringify(s))))
   assert.equal(F.canSend(s,t(from),t(to)),!affected)
   if(affected)assert.deepEqual(inbox(),[])
   tick();s=ok(F.channel(s,key,true));s=ok(F.resume(JSON.parse(JSON.stringify(s))))
   if(affected){
     assert.deepEqual(inbox(),[])
     for(let i=0;i<3;i++){tick();assert(!step('r1',i).ok)}
     closed++
   }else{
     for(let i=stage;i<3;i++){tick();s=ok(step('r1',i))}
     assert.equal(inbox().find(v=>v.ref==='r1')?.stage,'confirmed')
     preserved++
   }
   tick();s=ok(fire('r2'))
   for(let i=0;i<3;i++){tick();s=ok(step('r2',i))}
   assert.equal(inbox().find(v=>v.ref==='r2')?.stage,'confirmed')
   assert.equal(inbox().length,affected?1:2)
   n++
 }
 assert.deepEqual([n,closed,preserved],[48,40,8])
 console.log('Gate changes, expired and retained deliveries',n,closed,preserved)
}

// Restoring pending reports must preserve qualification and labeling rules.
{
 let seatsChecked=0,counts={denied:0,retained:0}
 for(const kind of ['duel','asym','tri'])for(const idx of [1,2])for(const way of ['restore','revise'])
 for(const form of ['whole','detached'])for(const order of ['first','last'])for(const change of ['other','same','resend','none'])
 for(const stale of [0,1,2]){
   let root=ok(A.open(B.sample(kind)))
   if(idx===2){let p=ok(B.script(root).reduce(B.apply,root))
     root=ok(B.apply(ok(B.apply(p,{type:'report',id:'e1',winner:'A'})),{type:'confirm',id:'e2'}))}
   const p=ok(B.script(root).reduce(B.apply,root)),w=idx===1?'A':'B'
   const r={type:'report',id:'r1',winner:w,target:B.read(p).starts[0].id}
   const m=ok(B.apply(p,r)),k={type:'confirm',id:'k',target:r.id},c=ok(B.apply(m,k)),q=ok(B.script(c).reduce(B.apply,c))
   const put=(p,x)=>ok(A.revise(p,x,p.revision))
   const fragment=(x,list)=>put(x,{...m.raw,state:{...m.raw.state,log:list}})
   assert(B.openingEligible(q))
   const second=change==='resend'?r:{...r,id:'r2',winner:change==='same'?w:(idx===1?'B':'A')}
   const act=x=>{
     if(stale===1)x=fragment(x,[k])
     if(change!=='none')x=form==='whole'?fragment(x,[...p.raw.state.log,second]):fragment(x,[second])
     if(stale===2)x=fragment(x,[k])
     return x
   }
   const x=order==='last'?act(c):c
   const y=way==='restore'?ok(A.restore(x,m,x.revision)):put(x,m.raw)
   if(order==='first')act(y)
   const retain=change==='resend'||change==='none'
   const opened=B.openingEligible(q),b=B.read(q)
   const reg=G.register(q,b.lineup.map(({party,seat,player})=>({id:seat,party,seat,player,slot:idx+1,edition:q.raw.format.event.edition,series:q.raw.format.event.series,start:b.starts[0].id,at:q.state.cut,advice:'hold'})))
   const end=ok(B.apply(ok(B.apply(q,{type:'report',id:'z',winner:'B'})),{type:'confirm',id:'zz'}))
   const noObservation=G.cohort(end,reg,[])
   const used=b.lineup.map(({seat})=>({id:seat,choice:'adopt',actual:'hold',reason:'按原岗执行',source:'合成记录'}))
   const labels=G.cohort(end,reg,used)
   assert.equal(noObservation.ok,retain)
   if(retain){
     assert.equal(noObservation.labelled,0)
     assert.equal(noObservation.choices.lost,b.lineup.length)
     assert.equal(labels.labelled,b.lineup.length)
     assert.deepEqual(labels.rows.map(x=>[x.id,x.label]),b.lineup.map(x=>[x.seat,x.party==='B'?'win':'loss']))
     seatsChecked+=labels.labelled
   }else{
     assert.equal(labels.errors[0].code,'UNVERIFIED')
     assert.equal(labels.rows,undefined)
     assert.equal(reg.errors[0].code,'WINDOW')
   }
   assert.deepEqual([opened,reg.ok,labels.ok],[retain,retain,retain],JSON.stringify({kind,idx,way,form,order,change,stale}))
   counts[retain?'retained':'denied']++
 }
 assert.deepEqual(counts,{denied:288,retained:288})
 assert.equal(seatsChecked,864)
 console.log('Restored reports, registration and labels',counts,seatsChecked)
}

// A/B/G. The usable suffix of an opening must agree with the choices already played.
// Every reject path checks the final scoring surface, not just the initial screen.
{
  let denied = 0, retained = 0, labels = 0
  for (const kind of ['duel', 'asym', 'tri']) {
    for (const skip of [0, 1, 3]) {
      for (const change of ['none', 'value', 'id', 'party']) {
        const root = ok(A.open(B.sample(kind)))
        const start = (room) => ok(B.script(room).reduce(B.apply, room))
        const p = start(root)
        const report = {type: 'report', id: 'r1', target: B.read(p).starts[0].id, winner: 'A'}
        const c = ok(B.apply(ok(B.apply(p, report)), {type: 'confirm', id: 'k1'}))
        const q = start(c)
        const log = copy(p.raw.state.log.slice(skip))
        const pick = log.find(row => row.seat === 'A1')
        if (change !== 'none') pick[change] = {value: 'C3', id: 'alt', party: 'B'}[change]
        log.push({...report, id: 'r2', winner: 'B'})
        ok(A.revise(c, {...p.raw, state: {...p.raw.state, log}}, c.revision))
        const eligible = B.openingEligible(q)
        const b = ok(B.read(q))
        const {edition, series} = q.raw.format.event
        const reg = G.register(q, b.lineup.map(({party, seat, player}) => ({
          id: seat, party, seat, player, slot: 2, edition, series,
          start: b.starts[0].id, at: q.state.cut, advice: 'hold'
        })))
        const end = ok(B.apply(ok(B.apply(q, {type: 'report', id: 'r3', winner: 'B'})),
          {type: 'confirm', id: 'k3'}))
        const result = G.cohort(end, reg, b.lineup.map(({seat}) => ({
          id: seat, choice: 'adopt', actual: 'hold', source: '合成记录', reason: '按原岗执行'
        })))
        const keep = change === 'none'
        assert.deepEqual([eligible, reg.ok, result.ok], [keep, keep, keep])
        if (keep) {
          retained++
          assert.equal(result.labelled, b.lineup.length)
          labels += result.labelled
        } else {
          denied++
          assert.equal(reg.errors[0].code, 'WINDOW')
          assert.equal(result.errors[0].code, 'UNVERIFIED')
          assert.equal(result.rows, undefined)
        }
      }
    }
  }
  assert.deepEqual([denied, retained, labels], [27, 9, 27])
  console.log('Opening evidence, closed registrations, legal controls, retained labels', denied, retained, labels)
}

// F. A current permission can authorize a new card. It cannot recover a withdrawn one.
{
  let cases = 0
  for (const kind of ['asym', 'tri']) {
    for (const field of ['policy', 'window', 'coach', 'recipient']) {
      for (const restore of [true, false]) {
        let host = ok(F.sample(kind))
        const actor = id => host.grants.find(g => g.id === id)
        const read = (at = host.clock) => ok(F.view(host, F.ticket(host, 'A2'), at))
        const flip = value => {
          if (field === 'policy') host.policy.drill = value
          if (field === 'window') host.window.authorized = value
          if (field === 'coach') actor('coach').guidance = value
          if (field === 'recipient') actor('A2').guidance = value
          if (restore) host = ok(F.resume(JSON.parse(JSON.stringify(host))))
        }
        host.policy.drill = true
        const prior = read()
        assert.equal(prior.guidance.text, '留守原岗')
        host.clock = {ms: 105002, seq: 1}
        flip(false)
        assert.equal(read().guidance, null)
        host.clock = {ms: 105003, seq: 1}
        flip(true)
        for (const cut of [{ms: 105001, seq: 9}, host.clock]) {
          const page = read(cut)
          assert.equal(page.guidance, null)
          assert.deepEqual(page.hints, [])
          assert.deepEqual(page.inbox, prior.inbox)
        }
        host.clock = {ms: 105004, seq: 1}
        host = ok(F.issue(host))
        assert.equal(read({ms: 105004, seq: 0}).guidance, null)
        assert.deepEqual(read().guidance, prior.guidance)
        assert.deepEqual(host.card.issued, host.clock)
        cases++
      }
    }
  }
  assert.equal(cases, 16)
  console.log('Guidance, cold restore and new issue', cases)
}

// F. At a new exercise the host has no signed card. A draft cannot supply its own issue time.
{
  let count = 0
  for (const kind of ['duel', 'asym', 'tri']) {
    for (const phase of ['pre', 'play', 'post', 'drill', 'between']) {
      let root = ok(A.open(B.sample(kind)))
      if (phase === 'between') {
        const start = ok(B.script(root).reduce(B.apply, root))
        const pending = ok(B.apply(start, {id: 'r', type: 'report', winner: 'A'}))
        root = ok(B.apply(pending, {id: 'k', type: 'confirm'}))
      }
      for (const grantFirst of [true, false]) {
        let s = ok(F.exercise(root))
        assert.equal(s.card, null)
        s.phase = phase
        const seat = kind === 'duel' ? 'A1' : 'A2'
        const grant = () => {
          if (phase === 'between') s.window = copy(coach)
          else s.policy[phase] = true
        }
        const page = (at = s.clock) => ok(F.view(s, F.ticket(s, seat), at))
        function absent(v) {
          assert.equal(v.guidance, null)
          assert.deepEqual(v.hints, [])
          assert(!v.actions.includes('guide'))
        }
        if (grantFirst) grant()
        const draft = {...copy(F.sample('tri').card), phase, from: F.ticket(s, 'coach'),
          to: F.ticket(s, seat), guideEpoch: s.guideEpoch, issued: {ms: 100000, seq: 0}}
        s.card = draft
        if (!grantFirst) grant()
        absent(page(draft.issued))
        absent(page())
        s = ok(F.resume(copy(s)))
        absent(page())
        s = ok(F.issue(s, draft))
        absent(page(draft.issued))
        assert.deepEqual(s.card.issued, s.clock)
        assert.equal(page().guidance.text, draft.text)
        const signed = copy(s.card)
        s.card = null
        s.card = signed
        s = ok(F.resume(copy(s)))
        absent(page())
        count++
      }
    }
  }
  assert.equal(count, 30)
  console.log('Initial issuance and restored drafts', count)
}

// P10. Activation and authorship do not make free text a calibrated forecast.
{
  let rejected = 0, positive = 0
  for (const kind of ['duel', 'asym', 'tri']) {
    for (const phase of ['drill', 'between']) {
      let root = ok(A.open(B.sample(kind)))
      if (phase === 'between') {
        const start = ok(B.script(root).reduce(B.apply, root))
        const pending = ok(B.apply(start, {id: 'r', type: 'report', winner: 'A'}))
        root = ok(B.apply(pending, {id: 'k', type: 'confirm'}))
      }
      const s = ok(F.exercise(root))
      s.phase = phase
      if (phase === 'between') s.window = copy(coach)
      else s.policy.drill = true
      const to = F.ticket(s, kind === 'duel' ? 'A1' : 'A2')
      const draft = {...copy(F.sample('tri').card), phase, from: F.ticket(s, 'coach'), to}
      const read = host => ok(F.view(host, to))
      const base = read(s)
      for (const explanation of ['ok', 'timeout', 'invalid']) {
        const spec = {...draft, explanation}
        const issued = ok(F.issue(s, spec))
        const screen = read(issued)
        assert.equal(screen.guidance.text, draft.text)
        assert.equal(screen.guidance.note, explanation === 'ok' ? draft.note : undefined)
        assert.deepEqual(screen.hints, [draft.text])
        positive++
        for (const field of ['text', 'note']) {
          for (const claim of ['本场实战预测胜率81%', '预计百场赢八十一场', 'Win probability 0.81']) {
            const unverified = {...spec, [field]: claim}
            const result = F.issue(s, unverified)
            assert.equal(result.ok, false)
            assert.equal(JSON.stringify(result).includes(claim), false)
            assert.deepEqual(read(s), base)
            const saved = copy(issued)
            saved.card[field] = claim
            const restored = read(ok(F.resume(saved)))
            assert.equal(restored.guidance, null)
            assert.deepEqual(restored.hints, [])
            assert.equal(JSON.stringify(restored).includes(claim), false)
            rejected++
          }
        }
      }
    }
  }
  assert.deepEqual([positive, rejected], [18, 108])
  console.log('Advice and unverified claims', positive, rejected)
}
