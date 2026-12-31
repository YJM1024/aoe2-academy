// 17C · One synthetic question. Only the authorized A projection supplies observations.
(() => {
  'use strict'
  const core = typeof module !== 'undefined' && module.exports ? require('./core.js') : globalThis.WR.core
  const obj = x => x !== null && typeof x === 'object' && !Array.isArray(x)
  const id = x => typeof x === 'string' && x !== '' && x === x.trim()
  const uint = x => Number.isSafeInteger(x) && x >= 0
  const epoch = x => uint(x) && x <= 8640000000000000
  const error = (code, path) => ({ ok: false, errors: [{ code, path }] })
  const key = JSON.stringify
  const reference = e => ({ id: e.id, source: e.source, at: e.at })
  const ordered = (a, b) => a.ms < b.ms || (a.ms === b.ms && uint(a.seq) && uint(b.seq) && a.seq <= b.seq)
  const tick = x => obj(x) && uint(x.ms) && (x.seq == null || uint(x.seq))
  const metric = 'north-v1'
  const conditions = ['build', 'mode', 'map', 'level', 'rules', 'metric']

  function windowOf(cut, window) {
    if (cut && !epoch(cut.ms)) return error('INVALID', 'cut.ms')
    if (window !== '1y' && window !== '2y') {
      if (!obj(window) || !epoch(window.from) || !epoch(window.to) || window.from > window.to) return error('INVALID', 'window')
      if (!cut || window.to > cut.ms) return error('CUTOFF', 'window.to')
      return { from: window.from, to: window.to }
    }
    if (!cut) return null
    const start = new Date(cut.ms), day = start.getUTCDate()
    start.setUTCFullYear(start.getUTCFullYear() - Number(window[0]))
    if (day !== start.getUTCDate()) start.setUTCDate(0) // Feb 29 → Feb 28
    return { from: Math.max(0, start.getTime()), to: cut.ms }
  }

  // Actor identity is independent of a seat label, display name and registration order.
  const binding = p => obj(p) && [p.player, p.role, p.civ].every(id)
  const rosterKey = list => Array.isArray(list) && list.length && list.every(binding)
    ? key(list.map(p => key([p.player, p.role, p.civ])).sort()) : null

  function identity(party, roster) {
    return (party.seats ?? []).map(seat => {
      const rows = roster.filter(p => obj(p) && p.seat === seat)
      const x = rows[0]
      if (rows.length !== 1 || x.party !== party.id || !id(x.player) ||
        roster.filter(p => p?.player === x.player).length !== 1) return { seat, reason: 'IDENTITY' }
      return { seat, player: x.player, name: id(x.name) ? x.name : null,
        role: id(x.role) ? x.role : null, civ: id(x.civ) ? x.civ : null,
        reason: !id(x.role) ? 'ROLE' : !id(x.civ) ? 'CIV' : null }
    })
  }

  function canonical(value) {
    if (Array.isArray(value)) return value.map(canonical)
    if (!obj(value)) return value
    return Object.fromEntries(Object.keys(value).sort().map(k => [k, canonical(value[k])]))
  }

  function observations(view, room, issues) {
    const index = new Map()
    for (const e of view.evidence) {
      const x = e.value
      if (e.kind !== 'fact' || x?.type !== 'profile.opportunity') continue
      const party = room.parties.find(p => p.id === x.party)
      const issue = reason => issues.push({ reason, ref: reference(e) })
      if (!party || !(x.seat === null || party.seats?.includes(x.seat))) { issue('SUBJECT'); continue }
      if (x.against != null && (x.against === x.party || !room.parties.some(p => p.id === x.against))) {
        issue('DIRECTION'); continue
      }
      if (![x.edition, x.series, x.start, x.metric, x.opportunity].every(id) || !uint(x.slot) || !x.slot) { issue('KEY'); continue }
      if (!['match', 'ranked'].includes(x.layer)) { issue('LAYER'); continue }
      const k = key([x.edition, x.series, x.slot, x.start, x.party, x.seat, x.metric, x.opportunity])
      if (!index.has(k)) index.set(k, [])
      index.get(k).push(e)
    }
    const rows = []
    for (const group of index.values()) {
      const first = group[0], value = first.value
      const refs = group.map(reference)
      const same = group.every(e => key(canonical(e.value)) === key(canonical(value)))
      if (!same) {
        issues.push({ reason: 'DISPUTED', refs })
        continue
      }
      rows.push({ ...value, refs, published: Math.min(...refs.map(r => r.at.ms)) })
    }
    return rows
  }

  function excluded(x, scope, actor, opponent) {
    if (x.version !== 1) return 'VERSION'
    if (!epoch(x.startedMs) || x.startedMs > x.published) return 'START_TIME'
    if (x.edition === scope.edition && x.layer !== 'match') return 'LAYER'
    if (x.result !== 'confirmed') return 'UNCONFIRMED'
    if (x.basis !== 'record') return 'NO_RECORD'
    if (!rosterKey(actor) || rosterKey(actor) !== rosterKey(x.members)) return 'ROSTER'
    if (opponent && (!rosterKey(opponent) || rosterKey(opponent) !== rosterKey(x.opponents))) return 'OPPONENT'
    const diff = conditions.find(k => x[k] !== scope[k])
    if (diff) return diff.toUpperCase()
    if (x.right !== true) return 'RIGHT'
    if (!Array.isArray(x.choices) || !x.choices.every(c => c === 'north' || c === 'hold') || !x.choices.includes('north') ||
      new Set(x.choices).size !== x.choices.length) return 'CHOICES'
    if (!tick(x.seen) || !tick(x.last) || !ordered(x.seen, x.last)) return 'SIGNAL'
    if (x.action != null && (!id(x.action) || !x.choices.includes(x.action) ||
      !tick(x.decided) || !ordered(x.seen, x.decided) || !ordered(x.decided, x.last))) return 'DECISION'
    if (x.free === false || x.choices.length === 1) return 'FORCED'
    if (x.free !== true) return 'FREEDOM'
    return null
  }

  const pair = (n, d) => d ? [n, d] : null
  const bounds = (n, unknown, total) => total ? { low: [n, total], high: [n + unknown, total] } : null
  function delivery(x) {
    if (x.committed === false) return 'uncommitted'
    if (x.committed !== true) return 'unverified'
    if (x.cancelled === true) return 'cancelled'
    if (x.cancelled !== false || !uint(x.dueMs) || x.dueMs < x.decided.ms) return 'unknown'
    if (uint(x.arrivedMs) && x.arrivedMs >= x.decided.ms)
      return x.arrivedMs <= x.dueMs ? 'onTime' : 'late'
    if (x.arrivedMs === null && x.trackComplete === true && uint(x.throughMs) && x.throughMs >= x.dueMs)
      return 'missed'
    return 'unknown'
  }

  function execution(rows) {
    const result = { onTime: 0, late: 0, missed: 0, cancelled: 0, unknown: 0, unverified: 0, uncommitted: 0 }
    for (const x of rows) result[delivery(x)]++
    const known = result.onTime + result.late + result.missed
    const due = known + result.unknown
    return { ...result, known, due, committed: due + result.cancelled,
      rate: pair(result.onTime, known), bounds: bounds(result.onTime, result.unknown, due) }
  }

  function count(rows, scope, actor, opponent) {
    const accepted = [], excludedRows = [], forced = []
    for (const x of rows) {
      const reason = excluded(x, scope, actor, opponent)
      if (reason) {
        excludedRows.push({ reason, refs: x.refs })
        if (reason === 'FORCED' && x.action === 'north') forced.push(x)
      } else accepted.push(x)
    }
    const selected = accepted.filter(x => x.action === 'north')
    const declined = accepted.filter(x => x.action != null && x.action !== 'north')
    const known = selected.length + declined.length
    const eligible = accepted.length, unknown = eligible - known
    const imports = rows.reduce((n, x) => n + x.refs.length, 0)
    return {
      status: known ? 'sample' : eligible ? 'unknown' : 'empty',
      imports, unique: rows.length, duplicates: imports - rows.length, excluded: excludedRows,
      starts: new Set(accepted.map(x => key([x.edition, x.series, x.slot, x.start]))).size,
      series: new Set(accepted.map(x => key([x.edition, x.series]))).size,
      eligible, known, chosen: selected.length, declined: declined.length, unknown,
      preference: pair(selected.length, known), bounds: bounds(selected.length, unknown, eligible),
      execution: execution(selected), forcedExecution: execution(forced),
      counter: declined.map(x => x.refs[0].id),
      sources: accepted.map(x => ({ edition: x.edition, series: x.series, slot: x.slot, start: x.start,
        startedMs: x.startedMs, opportunity: x.opportunity, refs: x.refs, action: x.action ?? null,
        against: id(x.against) ? x.against : null,
        outcome: x.action === 'north' ? delivery(x) : null }))
    }
  }

  function read(room, viewer, options = {}) {
    if (!obj(room) || room.ok !== true || !Array.isArray(room.parties)) return error('HISTORY', 'room')
    if (!obj(options)) return error('INVALID', 'options')
    if (viewer == null && options.cut != null) return error('DENIED', 'seat')
    const view = viewer == null ? { ok: true, cut: null, evidence: [] } : core.view(room, viewer, options.cut)
    if (!view.ok) return view
    const range = windowOf(view.cut, options.window === undefined ? '1y' : options.window)
    if (range?.ok === false) return range
    const manifest = view.evidence.filter(e => e.kind === 'fact' && e.value?.type === 'profile.scope')
    const x = manifest[0]?.value
    const usable = manifest.length === 1 && x.version === 1 && id(x.edition) &&
      conditions.every(k => id(x[k])) && x.metric === metric && Array.isArray(x.roster)
    const scope = usable ? { ref: reference(manifest[0]), edition: x.edition,
      ...Object.fromEntries(conditions.map(k => [k, x[k]])) } : null
    const issues = []
    const rows = usable ? observations(view, room, issues) : []
    const subjects = room.parties.map(p => ({ id: p.id, roster: identity(p, usable ? x.roster : []) }))
    const problem = !view.cut ? 'NO_CUT' : !manifest.length ? 'NO_SCOPE' : !usable ? 'INVALID_SCOPE' : null

    function cells(subject, other) {
      function stats(period, person) {
        const actors = person ? [person] : subject.roster
        const seat = person?.seat ?? null
        const subset = rows.filter(r => r.party === subject.id && r.seat === seat &&
          (!other || r.against === other.id) && (period === 'current' ? r.edition === scope.edition :
            r.edition !== scope.edition && (!epoch(r.startedMs) || (range.from <= r.startedMs && r.startedMs <= range.to))))
        const layer = k => count(subset.filter(r => r.layer === k), scope, actors, other?.roster)
        const match = layer('match'), ranked = layer('ranked')
        const status = match.known + ranked.known ? 'sample' : match.eligible + ranked.eligible ? 'unknown' : 'empty'
        const reasons = [problem, !actors.length && 'NO_SEATS', ...actors.map(p => p.reason),
          other && !rosterKey(other.roster) && 'OPPONENT',
          !subset.length && 'NO_EVIDENCE', subset.length && status === 'empty' && 'NO_COMPARABLE',
          status === 'unknown' && 'NO_DECISION'].filter(Boolean)
        return { ...(person ?? {}), status, reasons: [...new Set(reasons)], match, ranked }
      }
      function period(p) { return { team: stats(p, null), players: subject.roster.map(who => stats(p, who)) } }
      return { current: period('current'), history: period('history') }
    }
    return { ok: true, cut: view.cut, scope, range, issues, use: 'descriptive',
      parties: subjects.map(p => ({ id: p.id, ...cells(p) })),
      matchups: subjects.flatMap(p => subjects.filter(q => p.id !== q.id)
        .map(q => ({ from: p.id, to: q.id, ...cells(p, q) }))) }
  }

  // Only a B-accepted path may witness this game's candidate. Never commit a probe.
  function checkCandidate(event, room, first, scope) {
    let left = 128, incomplete = false, reachedMap = false
    function walk(parent, b) {
      if (!b.ok || b.game !== first.game || b.status !== 'ready') { incomplete = true; return false }
      if (b.map !== null && b.map !== scope.map) return false
      if (b.map === scope.map) reachedMap = true
      if (!b.right) return b.map === scope.map && b.picks.length === b.lineup.length
      const { type, party, seat, choices } = b.right
      let values
      if (type === 'protect' || type === 'ban') values = choices
      else if (type === 'map') values = choices.filter(m => m === scope.map)
      else if (type === 'civ') {
        const actor = scope.roster.find(p => p.party === party && p.seat === seat)
        values = choices.filter(c => c === actor?.civ)
      } else { incomplete = true; return false }
      const log = parent.raw.state.log
      let i = log.length
      while (log.some(a => a.id === 'profile-probe-' + i)) i++
      for (const value of values) {
        if (left-- <= 0) { incomplete = true; return false }
        const next = event.apply(parent, { type, party, seat, value, id: 'profile-probe-' + i })
        if (!next.ok) { incomplete = true; continue }
        if (walk(next, event.read(next))) return true
      }
      return false
    }
    // A indexes even discarded descendants. Probe only under an independent root.
    const scratch = core.open(room.raw)
    if (!scratch.ok) return error('UNVERIFIED', 'event.right')
    if (walk(scratch, event.read(scratch))) return null
    if (incomplete) return error('UNVERIFIED', 'event.right')
    return reachedMap ? error('CIV', 'event.right') : error('MAP', 'event.right')
  }

  // Optional bridge for the public B exercise. Re-read both projections at the same room head.
  // D supplies an independent candidate context. No historical cut on a present-day lineup.
  function forEvent(room, viewer, context, window = '1y') {
    const event = typeof module !== 'undefined' && module.exports ? require('./event.js') : globalThis.WR.event
    if (!event) return error('EVENT', 'event')
    const report = read(room, viewer, { window })
    if (!report.ok) return report
    if (!report.scope) return error('SCOPE', 'scope')
    const b = event.read(room)
    if (!b.ok || b.status !== 'ready' || !b.lineup || b.shortages?.length) return error('EVENT', 'event.status')
    const view = core.view(room, viewer)
    const s = view.evidence.find(e => e.id === report.scope.ref.id).value
    const format = room.raw.format
    if (s.edition !== format.event.edition || key(canonical(s.format)) !== key(canonical(format)))
      return error('RULES', 'scope.format')
    if (!obj(context) || !Array.isArray(context.roles) || context.roles.length !== b.lineup.length ||
      conditions.some(k => context[k] !== s[k])) return error('CONTEXT', 'context')
    if (s.roster.length !== b.lineup.length) return error('LINEUP', 'scope.roster')
    for (const row of b.lineup) {
      const same = p => p?.party === row.party && p?.seat === row.seat
      const actor = s.roster.find(same), position = context.roles.find(same)
      if (!binding(actor) || actor.player !== row.player) return error('LINEUP', 'scope.roster')
      if (actor.role !== position?.role || actor.civ !== position.civ) return error('ROLE', 'context.roles')
      const pick = b.picks.find(same)
      if (pick && pick.civ !== actor.civ) return error('CIV', 'event.picks')
    }
    if (b.map !== null ? b.map !== s.map : !b.available.includes(s.map)) return error('MAP', 'event.map')
    for (const e of view.evidence) {
      const r = e.value
      if (e.kind !== 'fact' || r?.type !== 'profile.opportunity' || r.edition !== s.edition ||
        r.series !== format.event.series || r.result !== 'confirmed') continue
      const game = b.results.find(g => g.slot === r.slot && g.start === r.start && g.confirmation === r.confirmation)
      if (!game || game.map !== r.map) return error('RESULT', 'event.results')
      function players(party, seat, members) {
        const people = game.lineup.filter(p => p.party === party && (seat === null || p.seat === seat))
        return people.length && rosterKey(members) && people.length === members.length && people.every(p =>
          members.some(m => m.player === p.player && m.civ === game.picks.find(c => c.seat === p.seat)?.civ))
      }
      if (!players(r.party, r.seat, r.members) || r.party === r.against ||
        (r.against != null && !players(r.against, null, r.opponents)))
        return error('RESULT', 'event.results')
    }
    const failure = checkCandidate(event, room, b, s)
    if (failure) return failure
    return { ...report, alignment: b.map && b.picks.length === b.lineup.length ? 'locked' : 'candidate' }
  }

  // Entirely fictional. The seven A1 imports follow proof/preflight.md P04.
  function sample() {
    const raw = core.sample('tri')
    const cut = Date.UTC(2026, 6, 1)
    const data = raw.state.evidence
    raw.state.cut = { ms: cut, seq: 2 }
    const roster = [
      { party: 'A', seat: 'A1', player: 'p01', name: '林岚', role: '机动', civ: 'C1' },
      { party: 'A', seat: 'A2', player: 'p02', name: '周澄', role: '边路', civ: 'C2' },
      { party: 'B', seat: 'B1', player: 'p03', name: '陈海', role: '独立', civ: 'C3' },
      { party: 'C', seat: 'C1', player: 'p04', name: '沈松', role: '独立', civ: 'C4' }
    ]
    const context = { build: 'demo-1', mode: '2+1+1', map: 'M1', level: 'demo-even', rules: 'open-1', metric }
    function add(id, value) {
      const at = { ms: cut - 5000, seq: 0 }, allow = roster.map(p => p.seat)
      data.push({ id, kind: 'fact', source: '合成登记/' + id, at, value, allow,
        known: Object.fromEntries(allow.map(s => [s, { ms: cut - 1000, seq: 1 }])) })
    }
    add('scope', { type: 'profile.scope', version: 1, edition: 'cup-26', roster, ...context })
    function make(party, seat, against, i, action, period = 'current', layer = 'match') {
      const past = period === 'history'
      const pick = (side, who) => roster.filter(p => p.party === side && (!who || who === p.seat))
        .map(({ player, role, civ }) => ({ player, role, civ }))
      const day = 86400000
      return {
        type: 'profile.opportunity', version: 1, ...context, layer, party, seat, against,
        members: pick(party, seat), opponents: pick(against),
        edition: layer === 'ranked' ? 'ladder-25' : past ? 'cup-25' : 'cup-26',
        series: i <= 3 ? 's1' : 's2', slot: ((i - 1) % 3) + 1, start: 'g' + i, opportunity: 'north-1',
        startedMs: cut - (past ? 220 : 20) * day + i * day,
        result: 'confirmed', basis: 'record', right: true, free: true, choices: ['north', 'hold'],
        seen: { ms: 308000, seq: 1 }, last: { ms: 312000, seq: 3 },
        action, decided: action ? { ms: 309000, seq: 2 } : null,
        committed: action === 'north', cancelled: false, dueMs: 330000,
        arrivedMs: action === 'north' ? i === 2 ? 331000 : 327000 : null
      }
    }
    const a = ['north', 'north', 'hold', 'north', null, 'north']
    a.forEach((action, i) => {
      const x = make('A', 'A1', 'B', i + 1, action)
      if (i === 5) { x.free = false; x.choices = ['north'] }
      add('a' + (i + 1), x)
      if (!i) add('a1-copy', JSON.parse(JSON.stringify(x)))
    })
    for (const p of raw.parties) {
      const against = { A: 'C', B: 'A', C: 'B' }[p.id]
      for (const seat of [null, ...p.seats]) {
        const label = p.id + '-' + (seat ?? 'team')
        if (seat !== 'A1') add(label + '-now', make(p.id, seat, against, 1, p.id === 'B' ? 'hold' : 'north'))
        add(label + '-then', make(p.id, seat, against, 2, p.id === 'C' ? 'hold' : 'north', 'history'))
        if (seat) add(label + '-ladder', make(p.id, seat, against, 1, 'hold', 'history', 'ranked'))
      }
    }
    return raw
  }

  const profile = Object.freeze({ read, forEvent, sample })
  ;(globalThis.WR ??= {}).profile = profile
  if (typeof module !== 'undefined' && module.exports) module.exports = profile
})()
