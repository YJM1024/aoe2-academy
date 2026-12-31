// A · Synthetic, local intake. Never send a room (including raw) to a seat.
(() => {
  'use strict'
  const parents = new WeakMap()
  // Each open() owns one host-only history shared by all its branches.
  const histories = new WeakMap()
  const own = (o, k) => Object.prototype.hasOwnProperty.call(o, k)
  const record = o => o !== null && typeof o === 'object' && !Array.isArray(o)
  const text = s => typeof s === 'string' && s.trim().length > 0
  const id = s => text(s) && s === s.trim()
  const uint = n => Number.isSafeInteger(n) && n >= 0
  const positive = n => uint(n) && n > 0

  function freeze(o) {
    if (o && typeof o === 'object' && !Object.isFrozen(o)) {
      Object.values(o).forEach(freeze)
      Object.freeze(o)
    }
    return o
  }

  class InputError extends Error {
    constructor(code, path) { super(code); this.issue = { code, path } }
  }
  function check(condition, path, code = 'INVALID') {
    if (!condition) throw new InputError(code, path)
  }
  function run(operation) {
    try { return freeze(operation()) } catch (e) {
      if (!(e instanceof InputError)) throw e
      return freeze({ ok: false, errors: [e.issue] })
    }
  }

  // Reject values JSON would silently convert, e.g. NaN to null or sparse arrays.
  function copy(v, path = '', stack = new Set()) {
    if (v === null || typeof v === 'boolean' || typeof v === 'string' || Number.isFinite(v)) return v
    check(typeof v === 'object' && !stack.has(v), path || '$')
    stack.add(v)
    const proto = Object.getPrototypeOf(v)
    check(Array.isArray(v) || proto === null || Object.getPrototypeOf(proto) === null, path || '$')
    const out = Array.isArray(v)
      ? Array.from(v, (x, i) => copy(x, path + '[' + i + ']', stack))
      : Object.fromEntries(Object.entries(v).map(([k, x]) => [k, copy(x, path ? path + '.' + k : k, stack)]))
    stack.delete(v)
    return out
  }

  function ids(list, path, seen = new Set(), nonempty = false) {
    check(Array.isArray(list) && (!nonempty || list.length > 0), path)
    list.forEach((s, i) => {
      const key = path + '[' + i + ']'
      check(id(s), key)
      check(!seen.has(s), key, 'DUPLICATE')
      seen.add(s)
    })
    return list
  }

  function time(v, path) {
    if (v == null) return null
    check(record(v), path)
    check(uint(v.ms), path + '.ms')
    check(v.seq == null || uint(v.seq), path + '.seq')
    return { ms: v.ms, seq: v.seq ?? null }
  }
  function by(a, b) {
    return a && b && (a.ms < b.ms ||
      (a.ms === b.ms && a.seq !== null && b.seq !== null && a.seq <= b.seq))
  }
  // An unordered cutoff includes strictly earlier milliseconds only.
  function within(cut, limit) {
    return !cut || (limit && (by(cut, limit) || (cut.ms === limit.ms && cut.seq === null)))
  }

  function evidence(rows, seats) {
    if (rows == null) return []
    check(Array.isArray(rows), 'state.evidence')
    const seen = new Set()
    return rows.map((r, i) => {
      const p = 'state.evidence[' + i + ']'
      check(record(r), p)
      check(id(r.id), p + '.id')
      check(!seen.has(r.id), p + '.id', 'DUPLICATE')
      seen.add(r.id)
      check(['fact', 'inference', 'assumption', 'counter'].includes(r.kind), p + '.kind')
      check(text(r.source), p + '.source')
      check(r.value != null, p + '.value')
      const at = time(r.at, p + '.at')
      const allow = ids(r.allow ?? [], p + '.allow')
      allow.forEach((s, j) => check(seats.has(s), p + '.allow[' + j + ']', 'REFERENCE'))
      check(r.known == null || record(r.known), p + '.known')
      const known = Object.fromEntries(Object.entries(r.known ?? {}).map(([seat, receipt]) => {
        const key = p + '.known.' + seat
        check(seats.has(seat), key, 'REFERENCE')
        const t = time(receipt, key)
        check(!at || !t || t.ms > at.ms || (t.ms === at.ms &&
          (at.seq === null || t.seq === null || t.seq >= at.seq)), key, 'ORDER')
        return [seat, t]
      }))
      return { id: r.id, kind: r.kind, source: r.source, value: r.value, at, allow, known }
    })
  }

  const uncertain = Number.MAX_SAFE_INTEGER
  const draft = new Set(['protect','ban','map','civ','sub'])
  const sessions = new Set(['restart','resume'])
  const observations = new Set(['report',...sessions])
  const live = new Set([...observations,'confirm'])
  const references = new WeakMap()

  // JSON object order has no meaning. Array order, including the log, does.
  function same(x,y) {
    if (x === y) return true
    if (!x || !y || typeof x !== 'object' || typeof y !== 'object' ||
        Array.isArray(x) !== Array.isArray(y)) return false
    const keys = Object.keys(x)
    return keys.length === Object.keys(y).length && keys.every(k => own(y,k) && same(x[k],y[k]))
  }

  // B treats identical resends as no-ops. Keep the first occurrence in order
  // without changing raw; a conflicting or unidentified action is ambiguous.
  function effectiveLog(rows) {
    if (!Array.isArray(rows)) return null
    const unique = new Map(), confirmedAt = new Map()
    let reports = 0, retriedConfirmation = false, crossedReport = false
    for (const row of rows) {
      if (!id(row?.id)) return null
      if ((own(row,'target') || ['correct','restart','resume'].includes(row.type)) && !id(row.target))
        return null
      if (!unique.has(row.id)) {
        unique.set(row.id,row)
        if (row.type === 'report') reports++
        if (row.type === 'confirm') confirmedAt.set(row.id,reports)
      } else {
        if (!same(row,unique.get(row.id))) return null
        if (row.type === 'confirm') {
          retriedConfirmation = true
          if (reports > confirmedAt.get(row.id)) crossedReport = true
        }
      }
    }
    return {log:[...unique.values()],retriedConfirmation,crossedReport}
  }

  // Raw identity is immutable throughout one open root. Check before choosing
  // a parser, inferring a target or considering a later confirmation. Drafts
  // can be tried on alternate branches, but cannot reuse a progress ID.
  function remember(map,key,value) {
    if (map.has(key)) return same(map.get(key),value)
    map.set(key,value)
    return true
  }

  // Retain the initial public series boundary even if a later form omits it.
  // Action IDs are local to this root. No host index enters a seat projection.
  function seriesIndex(room) {
    const e = room.raw.format.event
    if (e?.kind !== 'public-1' || !Array.isArray(e.turns) || !Array.isArray(e.order)) return null
    return {e,parties:room.parties,starts:new Map(),touched:new Set(),known:new Map(),openings:new Map(),
      traces:new Map(),priorDrafts:new Map(),drafts:new Map(),outstanding:new Map(),confirmations:new Map()}
  }

  // Gaps can remove evidence, never replace or reorder it. Compare complete
  // actions, including the actor, seat and choice, not just the last pick.
  function subsequence(part,whole) {
    let i = 0
    for (const action of whole) if (same(part[i],action)) i++
    return i === part.length
  }

  // Drafts alone are proposals. Once progress arrives, bind the whole draft
  // path to its opening and preceding decision. A fragment needs an anchor.
  function proposeDraft(index,target,previous,rows) {
    const trace = index.traces.get(target) ?? {paths:[],observed:false}
    if (trace.observed || trace.paths.some(p => p.previous === previous && same(p.rows,rows))) return
    trace.paths.push({previous,rows:rows.slice()})
    index.traces.set(target,trace)
  }

  function anchorDraft(index,target,rows,previous,complete) {
    const prior = index.traces.get(target)
    const choices = complete && !prior?.observed ? [{previous,rows:rows.slice()}] : prior?.paths
    if (!choices) return false
    // Several speculative branches can use the same last ID. A partial
    // receipt narrows the candidates instead of choosing whichever came first.
    const paths = choices.filter(p => {
      const earlier = index.openings.get(p.previous)
      return subsequence(rows,p.rows) && (!earlier || subsequence(p.rows,earlier))
    })
    if (!paths.length) return false
    if (paths.length === 1 && !index.openings.has(paths[0].previous))
      index.openings.set(paths[0].previous,paths[0].rows)
    index.traces.set(target,{paths,observed:true})
    return true
  }

  // Detached reports and full pending snapshots share the same host record.
  // A complete, already settled prefix does not submit its reports again.
  function observeReport(index,report,target,full) {
    if (!id(target)) return false
    const old = index.outstanding.get(target)
    if (old) {
      if (!same(old.report,report)) return false
      if (full) old.full = true
      return true
    }
    for (const [otherTarget,{report:other}] of index.outstanding) {
      if (other.id === report.id) return false
      // Alternate picks after the same decision are rival drafts of one game.
      // A witnessed restart instead supplies a distinct attempt.
      if (index.drafts.has(target) && index.drafts.get(target) === index.drafts.get(otherTarget))
        return false
    }
    index.outstanding.set(target,{report,full})
    return true
  }

  function closeReport(index,ref,full) {
    const entry = ref && index.outstanding.get(ref.target)
    // A detached old confirmation cannot settle a live report after undo.
    if (entry && (full || !entry.full) && same(entry.report,ref.report))
      index.outstanding.delete(ref.target)
  }

  // A pending snapshot is a receipt even when it came from restore. Only a
  // matching continuation can settle it by replaying an existing confirmation.
  function receiveState(index,progress,continued) {
    if (progress.pending) {
      const witness = index.known.get(progress.pending.id)
      if (!witness || !observeReport(index,progress.pending,witness.target,true)) return false
    }
    if (continued) {
      const settled = progress.refs.find(ref => ref.report?.id === continued.id)
      // A correction can replace the confirmation ID without replacing
      // the original report or opening. Follow the verified effective ref.
      const target = settled ? index.known.get(continued.id)?.target : progress.restarts?.get(continued.id)
      if (target) closeReport(index,{report:continued,target},true)
    }
    return true
  }

  function fromFirst(room, log, index) {
    const e = room.raw.format.event
    if (e?.kind !== 'public-1' || room.parties.some(p => !p.seats)) return false
    let i = 0
    if (index) {
      const first = index.e.order[0]
      if (!first || !same(index.parties,room.parties) ||
          index.e.edition !== e.edition || index.e.series !== e.series ||
          !same(index.e.turns,e.turns) || !same(first,e.order?.[0])) return false
      for (const turn of index.e.turns) {
        const a = log[i++]
        if (!turn || !a || turn.type !== a.type || turn.party !== a.party) return false
      }
      if (first.pick) {
        const map = log[i++]
        if (map?.type !== 'map' || map.party !== first.pick) return false
      }
    }
    for (const p of room.parties) for (const seat of p.seats) {
      const a = log[i++]
      if (a?.type !== 'civ' || a.seat !== seat || (index && a.party !== p.id)) return false
    }
    return true
  }

  // A transport may move previously observed session rows after confirmation.
  // Only skip an exact, continuous chain anchored before the declared game.
  // Any intervening draft ends the exception, so its own target is checked.
  function lateSessions(index,log,game) {
    const late = new Set()
    for (let i=1;i<log.length;i++) {
      if (log[i-1].type !== 'confirm' || !sessions.has(log[i].type)) continue
      const first = i
      let valid = true, target = log[i].target
      while (sessions.has(log[i]?.type)) {
        const a = log[i++]
        if (a.target !== target || !(index.starts.get(target) < game) ||
            !same(index.known.get(a.id)?.action,a)) valid = false
        if (a.type === 'restart') target = a.id
      }
      if (valid) for (let j=first;j<i;j++) late.add(log[j].id)
    }
    return late
  }

  // A fixed map or the same chooser can recur. Bind both explicit targets
  // and implicit last picks, in either arrival order.
  function linkSeries(index,log,progress,late) {
    let through = 0, start = null, previous = null
    const seats = index.parties.flatMap(p => p.seats)
    const decisions = []
    let picked = 0, gap = false, active = false
    const owners = new Map()
    const moved = new Map()
    if (late.size) for (const a of log)
      if (late.has(a.id) && a.type === 'restart') moved.set(a.target,a.id)
    function bind(key,slot) {
      if (!key) return
      const highest = Math.max(index.starts.get(key) ?? 0,slot)
      index.starts.set(key,highest)
      if (index.touched.has(key)) through = Math.max(through,highest)
    }
    for (const a of log) {
      if (late.has(a.id)) continue
      if (draft.has(a.type)) {
        if (active) return uncertain
        decisions.push(a)
      }
      if (a.type === 'civ') {
        const position = seats.indexOf(a.seat)
        if (position < picked) return uncertain
        if (position !== picked) gap = true
        picked = position + 1
        if (picked === seats.length) {
          start = a.id
          if (!gap) {
            if (!index.drafts.has(start)) index.drafts.set(start,previous)
            proposeDraft(index,start,previous,decisions)
          }
        }
      }
      if (draft.has(a.type)) continue
      const witness = {action:a,target:null}
      if (observations.has(a.type)) {
        active = true
        // A verified old restart moved behind the confirmation still belongs
        // before its original report. Keep that report on the same attempt.
        if (a.type === 'report' && !a.target && moved.size) {
          const original = index.known.get(a.id)?.target
          while (original && start !== original && moved.has(start)) {
            const next = moved.get(start)
            moved.delete(start)
            start = next
          }
        }
        witness.target = start ?? a.target ?? index.known.get(a.id)?.target
        if (start && a.target && a.target !== start) return uncertain
        const complete = !gap && picked === seats.length
        if (!complete && !index.starts.has(witness.target)) return uncertain
        if (!anchorDraft(index,witness.target,decisions,previous,complete)) return uncertain
        for (const key of [start,a.target]) if (key) {
          index.touched.add(key)
          through = Math.max(through,index.starts.get(key) ?? 0)
        }
        if (a.type === 'report') {
          owners.set(a.id,witness.target)
          const voided = progress.restarts?.get(a.id)
          if (voided && voided !== witness.target) return uncertain
          if (!index.known.has(a.id) && progress.pending?.id !== a.id) {
            if (!observeReport(index,a,witness.target,true)) return uncertain
            if (voided) closeReport(index,{report:a,target:voided},true)
          }
        }
        if (a.type === 'restart') {
          start = a.id
          index.traces.set(start,index.traces.get(witness.target))
        }
      }
      if (['confirm','undo','correct'].includes(a.type)) {
        const old = index.priorDrafts.get(a.id)
        if (old && !subsequence(decisions,old)) return uncertain
        if (!old) index.priorDrafts.set(a.id,decisions.slice())
        previous = a.id
        // A correction can leave the current map and partial lineup intact.
        // Reuse the branch's original decision when rescanning older rows.
        if (a.type !== 'correct' || progress.cleared?.has(a.id)) {
          picked = 0
          gap = false
          active = false
          start = null
        }
      }
      if (!remember(index.known,a.id,witness)) return uncertain
    }
    for (const ref of progress.refs) {
      const target = owners.get(ref.report?.id)
      bind(target,ref.slot)
      if (target && index.known.get(ref.id)?.action.type === 'confirm') {
        const first = !index.confirmations.has(ref.id)
        if (!remember(index.confirmations,ref.id,{report:ref.report,target})) return uncertain
        if (first) closeReport(index,index.confirmations.get(ref.id),true)
      }
    }
    if (start && !gap) bind(start,progress.slot)
    return through
  }

  // An unanchored fragment has no implicit slot one. Exact known resends
  // are safe. New observations need an independently located start.
  function fragment(index,log) {
    let through = 0, implied = null
    const decisions = [], earlier = new Set()
    const lastSeat = index.parties.at(-1)?.seats?.at(-1)
    for (const a of log) {
      if (draft.has(a.type)) {
        if (earlier.has(a.id)) return uncertain
        decisions.push(a)
        if (a.type === 'civ') implied = a.seat === lastSeat ? a.id : null
        continue
      }
      const witness = index.known.get(a.id)
      if (index.known.has(a.id) && !same(witness?.action,a)) return uncertain
      if (observations.has(a.type)) {
        // Even an exact resend may follow picks from a different opening.
        const target = a.target ?? witness?.target
        if (implied && target !== implied) return uncertain
        if (!anchorDraft(index,target,decisions,null,false)) return uncertain
        for (const path of index.traces.get(target).paths)
          for (const row of path.rows) earlier.add(row.id)
        if (!witness) {
          if (!index.starts.has(target)) return uncertain
          index.touched.add(target)
          through = Math.max(through,index.starts.get(target))
        }
        if (a.type === 'report' && !observeReport(index,a,target,false)) return uncertain
        if (a.type === 'restart') implied = a.id
      } else {
        const prior = index.priorDrafts.get(a.id)
        if (!witness || !prior || !subsequence(decisions,prior)) return uncertain
        for (const row of prior) earlier.add(row.id)
        if (a.type === 'confirm') closeReport(index,index.confirmations.get(a.id),false)
        if (a.type === 'confirm' || a.type === 'undo') implied = null
      }
    }
    return through
  }

  function sameBounds(room,parent) {
    return room.format.stop === parent.format.stop && room.format.bestOf === parent.format.bestOf &&
      room.raw.format.event?.kind === parent.raw.format.event?.kind &&
      room.raw.format.event?.draw === parent.raw.format.event?.draw &&
      same(room.raw.format.event?.order,parent.raw.format.event?.order) &&
      same(room.parties.map(p => p.id),parent.parties.map(p => p.id))
  }

  // A correction can make a suffix unreachable even without a dependent map.
  // Only trim on a witnessed majority in the same fixed series, never on a
  // post/game label. This updates references, not the official outcome.
  function majoritySlot(room,refs) {
    const {stop,bestOf} = room.format
    if (stop !== 'firstMajority' || !bestOf || refs.length > bestOf) return Infinity
    const counts = new Map(room.parties.map(p => [p.id,0]))
    for (const [i,ref] of refs.entries()) {
      if (ref.slot !== i+1) return Infinity
      const value = ref.source?.winner
      if (value === null && room.raw.format.event?.draw === 'zero') continue
      if (!counts.has(value)) return Infinity
      const n = counts.get(value)+1
      if (n > Math.floor(bestOf/2)) return i+1
      counts.set(value,n)
    }
    return Infinity
  }

  // Only locate an existing reference. B owns adjudication and scoring.
  function amendment(progress, action, room, parent, full) {
    const {refs,pending,dependent} = progress
    const target = own(action,'target') ? action.target : action.type === 'undo' ? refs.at(-1)?.id : null
    if (!id(target)) return null
    const index = refs.findIndex(ref => ref.id === target)
    if (index < 0) return null
    const ref = refs[index]
    if (action.type === 'undo') return {...progress,refs:refs.slice(0,index),pending:ref.report,slot:ref.slot}
    if (!room.state.game) return null

    const stable = full && sameBounds(room,parent)
    const next = room.raw.format.event?.order?.[ref.slot]
    const reset = stable &&
      (next?.loser === true || record(next?.loserHome)) &&
      id(ref.source?.winner) && id(action.winner) && ref.source.winner !== action.winner
    let active = refs.slice(0,reset ? index + 1 : refs.length)
    active[index] = {...ref,id:action.id,source:action}
    const end = stable && majoritySlot(room,refs) >= refs.length ? majoritySlot(room,active) : Infinity
    // Reaching a majority at the last confirmation can still remove the
    // next unconfirmed game's draft even though the reference count is unchanged.
    const discarded = reset || end <= active.length
    if (end < active.length) active = active.slice(0,end)
    const trimmed = active.length < refs.length
    return {...progress,refs:active,pending:discarded ? null : pending,dependent:dependent || trimmed,
      cleared:discarded ? new Set(progress.cleared).add(action.id) : progress.cleared,
      slot:trimmed ? active.length+1 : progress.slot}
  }

  // Restore keeps the verified cursor and does not count old games twice.
  // Reconcile its pending receipts against this root's current observations.
  function exposure(room, parent, restored, history) {
    const {index,actions,links} = history
    const saved = restored && references.get(restored)
    if (restored) {
      if (!saved) return uncertain
      references.set(room,saved)
      if (!index) return 0
    }
    const {node,game,gameMs,score} = room.state
    const current = effectiveLog(room.raw.state.log ?? [])
    const prior = effectiveLog(parent?.raw.state.log ?? [])
    if (!current || !prior) return uncertain
    const {log,retriedConfirmation,crossedReport} = current
    for (const a of log)
      if (!remember(actions,a.id,draft.has(a.type) ? null : a)) return uncertain
    // In an indexed series a trailing session action may be an old replay.
    // Let the log cursor or the fragment's opening target locate it below.
    // An unindexed manual tail has only its declared game as a fallback.
    const sessionTail = sessions.has(log.at(-1)?.type)
    const started = node === 'pending' || node === 'post' ||
      (node === 'play' && (gameMs > 0 || (!index && sessionTail)))
    let seen = positive(game) ? game - (started ? 0 : 1) : 0
    if (!game && (started || node === 'between' || (node === 'play' && sessionTail))) return uncertain
    if (Object.values(score ?? {}).reduce((n,v) => n + (v ?? 0), 0) > seen) return uncertain
    const full = fromFirst(room,log,index)
    const priorFull = index && parent && fromFirst(parent,prior.log,index)
    const origin = priorFull ? parent : references.get(parent)?.origin
    const late = index && full ? lateSessions(index,log,game) : null
    // Only a complete ancestor's verified prefix can establish continuation.
    const base = index && full ? origin : parent
    const prefix = base === parent ? prior.log : base ? effectiveLog(base.raw.state.log).log : []
    const append = base && prefix.length <= log.length && prefix.every((a,i) => same(a,log[i]))
    const continued = append ? references.get(base)?.pending : null
    if (saved) {
      if (!full) return fragment(index,log)
      return receiveState(index,saved,continued) ? 0 : uncertain
    }
    function finish(progress,confirmed=progress.refs.length) {
      // One ID cannot account for two claimed settlements. A stale resend in
      // a later *unsettled* slot is harmless and never restores a reference.
      if (retriedConfirmation && (!full || crossedReport) &&
          (!game || confirmed < (node === 'post' ? game : game - 1)))
        return uncertain
      references.set(room,index && !full ? {...progress,origin} : progress)
      if (index && full) {
        seen = Math.max(seen,linkSeries(index,log,progress,late))
        if (!receiveState(index,progress,continued)) return uncertain
      }
      return seen
    }
    if (index && !full && log.some(a => !draft.has(a.type))) {
      seen = Math.max(seen,fragment(index,log))
      // A repeated confirmation inside a partial resend needs independent
      // support. Count only still-active decisions present in an ordered
      // subset of the complete parent. Never re-install these references.
      let confirmed = 0
      if (retriedConfirmation && !crossedReport && priorFull) {
        if (subsequence(log,prior.log)) {
          const ids = new Set(log.map(a => a.id))
          confirmed = references.get(parent)?.refs.filter(ref => ids.has(ref.id)).length ?? 0
        }
      }
      return finish({refs:[],pending:null,dependent:false,slot:1},confirmed)
    }
    // A fragment has no confirmation cursor, even when its rows look identical.
    // Only extend a complete ancestor's verified prefix. Otherwise replay from one.
    const progress = append ? references.get(base) : {refs:[],pending:null,dependent:false,slot:1}
    if (!progress || (progress.dependent && (!full || !sameBounds(room,base)))) return uncertain
    const {refs} = progress
    const events = (append ? log.slice(prefix.length) : log)
      .filter(a => !draft.has(a?.type) && !late?.has(a.id))
    // Manual increments can begin in a later game. Keep the actual cursor
    // across unconfirmed reports, resumes, BP-only edits and idempotent retries.
    let slot = refs.length + 1
    if (append && !full) slot = Math.max(slot,progress.slot,parent.state.game ?? 0)
    if (!events.length) return finish({...progress,slot})
    if (!game || (append && !full && !parent.state.game)) return uncertain
    if (append && events.length === 1 && ['correct','undo'].includes(events[0]?.type)) {
      if (!remember(links,events[0].id,events[0].target ?? refs.at(-1)?.id)) return uncertain
      const next = amendment({...progress,slot},events[0],room,base,full)
      return next ? finish(next) : uncertain
    }

    let {pending,restarts} = progress
    const active = refs.slice()
    for (const action of events) {
      if (!live.has(action?.type) || slot >= uncertain) return uncertain
      seen = Math.max(seen,slot)
      if (action.type === 'report') {
        if (pending) return uncertain
        if (!remember(links,action.id,slot)) return uncertain
        pending = action
      }
      if (action.type === 'restart') {
        // Only a full, anchored restart voids the actual pending attempt.
        // Keep that fact on its branch for later restore and continuation.
        if (index && pending) restarts = new Map(restarts).set(pending.id,action.target)
        pending = null
      }
      if (action.type === 'confirm') {
        // Only the outstanding report can advance a series. An unindexed
        // manual increment can start mid-game with an implicit confirmation.
        if (own(action,'target') && action.target !== pending?.id) return uncertain
        if (!pending && (index || full || !append || prior.log.length || action !== events[0] ||
            parent.state.node !== 'play' || !parent.state.game)) return uncertain
        if (!remember(links,action.id,pending?.id ?? null)) return uncertain
        active.push({id:action.id,slot,report:pending,source:pending})
        pending = null
        slot++
      }
    }
    return finish({...progress,refs:active,pending,restarts,slot})
  }

  function intake(input, parent, restored = null) {
    const raw = copy(input)
    check(record(raw), '$')
    for (const key of ['format', 'parties', 'state']) check(raw[key] != null, key, 'REQUIRED')
    const unknown = [], conflicts = []
    function field(o, scope, name, valid) {
      const path = scope + '.' + name
      if (!own(o, name) || o[name] == null) { unknown.push(path); return null }
      check(valid(o[name]), path)
      return o[name]
    }
    function extra(o, result, scope) {
      for (const key of Object.keys(o)) if (!own(result, key)) unknown.push(scope + key)
    }
    const f = typeof raw.format === 'string' ? { text: raw.format } : raw.format
    check(record(f), 'format')
    check(text(f.text), 'format.text')
    const format = {
      text: f.text,
      bestOf: field(f, 'format', 'bestOf', positive),
      stop: field(f, 'format', 'stop', x => ['firstMajority', 'all'].includes(x)),
      maps: field(f, 'format', 'maps', Array.isArray),
      civs: field(f, 'format', 'civs', Array.isArray),
      equal: field(f, 'format', 'equal', x => typeof x === 'boolean'),
      maxParties: field(f, 'format', 'maxParties', positive)
    }
    if (format.maps) ids(format.maps, 'format.maps')
    if (format.civs) ids(format.civs, 'format.civs')
    extra(f, format, 'format.')
    check(Array.isArray(raw.parties) && raw.parties.length > 0, 'parties')
    const teams = new Set(), seats = new Set()
    const parties = raw.parties.map((v, i) => {
      const path = 'parties[' + i + ']'
      const p = typeof v === 'string' ? { id: v } : v
      check(record(p), path)
      check(id(p.id), path + '.id')
      check(!teams.has(p.id), path + '.id', 'DUPLICATE')
      teams.add(p.id)
      const row = { id: p.id, seats: field(p, path, 'seats', Array.isArray) }
      if (row.seats) ids(row.seats, path + '.seats', seats, true)
      extra(p, row, path + '.')
      return row
    })
    if (format.equal && new Set(parties.filter(p => p.seats).map(p => p.seats.length)).size > 1)
      conflicts.push({ code: 'UNEQUAL', path: 'format.equal' })
    if (format.maxParties !== null && teams.size > format.maxParties)
      conflicts.push({ code: 'TOO_MANY', path: 'format.maxParties' })

    const s = typeof raw.state === 'string' ? { node: raw.state } : raw.state
    check(record(s), 'state')
    check(text(s.node), 'state.node')
    const points = field(s, 'state', 'score', record)
    if (points) for (const k of Object.keys(points)) check(teams.has(k), 'state.score.' + k, 'REFERENCE')
    const state = {
      node: s.node,
      game: field(s, 'state', 'game', positive),
      score: points && Object.fromEntries([...teams].map(k => [k, field(points, 'state.score', k, uint)])),
      gameMs: field(s, 'state', 'gameMs', uint),
      cut: time(field(s, 'state', 'cut', record), 'state.cut'),
      evidence: evidence(s.evidence, seats)
    }
    if (state.cut?.seq === null) unknown.push('state.cut.seq')
    extra(s, state, 'state.')
    extra(raw, { format, parties, state }, '')
    const room = {
      ok: true, revision: (parent?.revision ?? 0) + 1, parent: parent?.revision ?? null,
      restoredFrom: restored?.revision ?? null, raw, format, parties, state, unknown, conflicts
    }
    freeze(room)
    const history = parent ? histories.get(parent) : {byNode:new Map(), exposed:0,
      index:seriesIndex(room),actions:new Map(),links:new Map()}
    history.exposed = Math.max(history.exposed, exposure(room,parent,restored,history))
    if (parent) {
      const {byNode} = history
      const { node, game } = parent.state
      if (text(node) && positive(game)) byNode.set(node, Math.max(byNode.get(node) ?? 0, game))
    }
    histories.set(room, history)
    parents.set(room, parent)
    return room
  }

  const open = input => run(() => intake(input, null))
  function advancedThrough(room, node) {
    if (!histories.has(room) || !text(node)) return null
    return histories.get(room).byNode.get(node) ?? 0
  }
  const exposedThrough = room => histories.get(room)?.exposed ?? null
  function descends(room, source) {
    if (!parents.has(room) || !parents.has(source)) return false
    for (let p = room; p; p = parents.get(p)) if (p === source) return true
    return false
  }
  function current(room, expected) {
    check(parents.has(room), 'revision', 'HISTORY')
    check(expected === room.revision, 'revision', 'STALE')
  }
  function revise(room, input, expected) {
    return run(() => {
      current(room, expected)
      return intake(input, room)
    })
  }
  function restore(room, old, expected) {
    return run(() => {
      current(room, expected)
      check(old !== room && descends(room, old), 'revision', 'HISTORY')
      check(JSON.stringify(old.state.evidence) === JSON.stringify(room.state.evidence),
        'state.evidence', 'RECHECK')
      check(within(old.state.cut, room.state.cut), 'state.cut', 'RECHECK')
      return intake(old.raw, room, old)
    })
  }

  // Evidence-only projection. Identity, current entitlement and receipt are distinct.
  function view(room, seat, cut = room?.state?.cut) {
    return run(() => {
      check(parents.has(room) && room.parties.some(p => p.seats?.includes(seat)), 'seat', 'DENIED')
      const limit = room.state.cut
      const at = time(cut, 'cut')
      check(within(at, limit), 'cut', 'CUTOFF')
      const visible = room.state.evidence
        .filter(e => e.allow.includes(seat) && own(e.known, seat) && by(e.at, at) && by(e.known[seat], at))
        .map(({ id, kind, source, value, at }) => ({ id, kind, source, value, at }))
      return { ok: true, seat, cut: at, evidence: visible }
    })
  }

  function sample(kind = 'duel') {
    const sizes = { duel: [1, 1], asym: [2, 1], tri: [2, 1, 1] }
    if (!own(sizes, kind)) throw new RangeError('duel | asym | tri')
    const parties = sizes[kind].map((n, i) => {
      const id = 'ABC'[i]
      return { id, seats: Array.from({ length: n }, (_, j) => id + (j + 1)) }
    })
    return {
      format: { text: kind === 'tri' ? '三方独立取胜，打满三局，胜局最多者胜，同分待裁。'
        : '两方三局两胜，先获两胜即止。', bestOf: 3, stop: kind === 'tri' ? 'all' : 'firstMajority',
        maps: ['M1', 'M2', 'M3'],
        civs: ['C1', 'C2', 'C3', 'C4', 'C5', 'C6'], equal: kind === 'duel', maxParties: parties.length },
      parties,
      state: { node: 'pre', game: 1, score: Object.fromEntries(parties.map(p => [p.id, 0])),
        gameMs: 0, cut: { ms: 0, seq: 0 }, evidence: [] }
    }
  }

  const core = Object.freeze({ open, revise, restore, view, sample, advancedThrough, exposedThrough, descends })
  ;(globalThis.WR ??= {}).core = core
  if (typeof module !== 'undefined' && module.exports) module.exports = core
})()
