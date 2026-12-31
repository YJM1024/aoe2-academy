// B · Public, synthetic arbitration only. Start from a WR.core room, never a seat's private evidence.
(() => {
  'use strict'
  const core = typeof module !== 'undefined' && module.exports ? require('./core.js') : globalThis.WR.core
  const obj = x => x !== null && typeof x === 'object' && !Array.isArray(x)
  const id = x => typeof x === 'string' && x.trim() !== '' && x.trim() === x
  const own = (x, k) => Object.prototype.hasOwnProperty.call(x, k)
  const ids = a => Array.isArray(a) && a.every(id) && new Set(a).size === a.length
  const uint = x => Number.isSafeInteger(x) && x >= 0
  const same = (a, b) => Object.keys(a).length === Object.keys(b).length &&
    Object.entries(a).every(([k, v]) => own(b, k) && b[k] === v)
  const pairs = (list, fn) => Object.fromEntries(list.map(v => [v, fn(v)]))
  const copy = x => JSON.parse(JSON.stringify(x))
  class Issue extends Error {
    constructor(code, path) { super(code); this.detail = {code, path} }
  }
  function check(value, code, path) { if (!value) throw new Issue(code, path) }
  const run = fn => {
    try { return fn() } catch (e) {
      if (!(e instanceof Issue)) throw e
      return {ok:false, errors:[e.detail]}
    }
  }
  function fields(x, required, optional, path) {
    check(obj(x), 'INVALID', path)
    for (const k of required) check(own(x, k), 'MISSING', path + '.' + k)
    for (const k of Object.keys(x)) check(required.includes(k) || optional.includes(k), 'UNSUPPORTED', path + '.' + k)
  }

  // A slot is one demand on a named no-repeat group. "trained" never changes legality.
  function enumerate(input) {
    return run(() => {
      fields(input, ['pool','slots'], ['prefix','limit'], 'input')
      const {pool,slots,prefix=[],limit=10000} = input
      check(ids(pool) && Array.isArray(slots) && Array.isArray(prefix) &&
        prefix.length <= slots.length && prefix.every(id) && uint(limit), 'INVALID', 'input')
      const demands = slots.map((s, i) => {
        if (s === null) return null
        const d = Array.isArray(s) ? {choices:s} : s
        fields(d, ['choices'], ['group','trained'], 'slots[' + i + ']')
        check(ids(d.choices) && (!own(d,'trained') || ids(d.trained)) &&
          (!own(d,'group') || id(d.group)), 'INVALID', 'slots[' + i + ']')
        return {group:d.group ?? '', choices:d.choices.filter(c => pool.includes(c)), trained:d.trained}
      })
      const path = [], solutions = [], gaps = [], taken = new Map()
      const blocked = i => taken.get(demands[i].group) ?? new Set()
      const options = i => i === demands.length ? [] : demands[i].choices.filter(c => !blocked(i).has(c))
      function push(c) {
        const i = path.length, set = blocked(i)
        taken.set(demands[i].group, set.add(c))
        path.push(c)
      }
      const unknown = {ok:true,status:'conditional',complete:false,legal:[],viable:[],solutions:[],gaps:[],visited:0}
      for (const c of prefix) {
        if (demands[path.length] === null) return unknown
        check(options(path.length).includes(c), 'PREFIX', 'prefix[' + path.length + ']')
        push(c)
      }
      if (demands.includes(null)) return {...unknown,legal:demands[path.length] ? options(path.length) : []}
      const legal = options(path.length), viable = new Set()
      let visited = 0, complete = true
      // Explicit stack. Stop at the node budget, even if no leaf has been reached.
      const stack = [{i:path.length}]
      while (stack.length) {
        const top = stack.at(-1)
        if (!top.values) {
          if (visited >= limit) { complete = false; break }
          visited++
          top.values = options(top.i)
          top.next = 0
          if (top.i === demands.length) {
            if (prefix.length < path.length) viable.add(path[prefix.length])
            solutions.push([...path])
            gaps.push(path.flatMap((c,i) => demands[i].trained && !demands[i].trained.includes(c) ? [i] : []))
          }
        }
        if (top.next < top.values.length) {
          push(top.values[top.next++])
          stack.push({i:path.length})
        } else {
          stack.pop()
          if (stack.length) blocked(top.i - 1).delete(path.pop())
        }
      }
      const status = !complete ? 'truncated' : prefix.length === demands.length ? 'finished'
        : solutions.length ? 'solved' : 'dead'
      return {ok:true,status,complete,legal,viable:[...viable],solutions,gaps,visited}
    })
  }

  // This constructor adds explicit, editable rules. read() never installs them on an arbitrary room.
  function sample(kind = 'asym') {
    const input = core.sample(kind)
    const [first, second] = input.parties
    const roster = input.parties.flatMap(({id:party,seats}) => seats.map(seat =>
      ({party,seat,player:'person-' + seat,bench:[]})))
    input.format.text = '公开合成约赛。报名序固定，逐方逐席选文明。首局保护、禁用、选图各一次，次局用余图，决胜图另定。' +
      '有效局一方独得一分，先得两分或满三局停止，同分及平局送裁。重开原人原图原文明，地图重新生成。'
    input.format.stop = 'firstMajority'
    input.format.event = {
      kind:'public-1', edition:'exercise', series:kind, roster,
      turns:[{type:'protect',party:first.id},{type:'ban',party:second.id}],
      order:[{pick:first.id},{sole:true},{fixed:'M4'}], civs:'partyGame', draw:'ruling'
    }
    input.state.log = []
    return input
  }

  const E = 'format.event'
  function rules(room) {
    const r = room.raw.format.event, f = room.format, members = room.parties.map(p => p.id)
    fields(r, ['kind','edition','series','roster','turns','order','civs','draw'], ['tieNote'], E)
    if (own(r,'tieNote')) check(id(r.tieNote), 'INVALID', E + '.tieNote')
    check(r.kind === 'public-1', 'UNSUPPORTED', E + '.kind')
    check(id(r.edition) && id(r.series), 'INVALID', E + '.series')
    check(['partyGame','partySeries'].includes(r.civs), 'UNSUPPORTED', E + '.civs')
    check(['ruling','zero'].includes(r.draw), 'UNSUPPORTED', E + '.draw')
    check(members.length >= 2, 'MISSING', 'parties')
    check(Array.isArray(r.roster), 'INVALID', E + '.roster')
    const lineup = room.parties.flatMap(({id:party,seats}) =>
      seats.map((seat,i) => ({party,seat,position:i+1})))
    check(lineup.length === r.roster.length, 'LINEUP', E + '.roster')
    const players = []
    lineup.forEach((line,i) => {
      const m = r.roster[i], path = E + '.roster[' + i + ']'
      fields(m, ['party','seat','player','bench'], [], path)
      check(m.seat === line.seat && m.party === line.party, 'LINEUP', path)
      check((id(m.player) || m.player === null) && ids(m.bench), 'PLAYER', path)
      if (m.player !== null) players.push(m.player)
      players.push(...m.bench)
      line.player = m.player
    })
    check(ids(players), 'DUPLICATE', E + '.roster')
    check(Array.isArray(r.turns), 'INVALID', E + '.turns')
    r.turns.forEach((turn, i) => {
      const path = E + '.turns[' + i + ']'
      fields(turn, ['type','party'], [], path)
      check(['protect','ban'].includes(turn.type) && members.includes(turn.party), 'TURN', path)
    })
    check(Array.isArray(r.order) && r.order.length === f.bestOf, 'ORDER', E + '.order')
    const fixed = []
    r.order.forEach((o,i) => {
      const path = E + '.order[' + i + ']'
      const home = o?.loserHome
      const preassigned = obj(home) && members.length === 2 && i === 1 && r.draw === 'ruling' &&
        r.order[0].fixed && !r.turns.length && f.maps.length === 2 && Object.keys(home).length === 2 &&
        members.every(k => own(home,k) && f.maps.includes(home[k])) && ids(Object.values(home))
      check(obj(o) && Object.keys(o).length === 1 &&
        (members.includes(o.pick) || o.sole === true || id(o.fixed) ||
          preassigned || (o.loser === true && i > 0 && members.length === 2 && r.draw === 'ruling')), 'ORDER', path)
      if (o.fixed) fixed.push(o.fixed)
    })
    check(ids(fixed) && !fixed.some(m => f.maps.includes(m)), 'RESERVE', E + '.order')
    const costs = r.turns.filter(t => t.type === 'ban').length
    check(f.maps.length >= r.turns.length, 'MAP_CAPACITY', 'format.maps')
    let size = f.maps.length - costs
    for (const o of r.order) if (!o.fixed) {
      check(o.sole ? size === 1 : size > 0, 'MAP_CAPACITY', 'format.maps')
      size--
    }
    for (const p of room.parties)
      check(f.civs.length >= p.seats.length, 'CIV_CAPACITY', 'format.civs')
    check(Array.isArray(room.raw.state.log), 'INVALID', 'state.log')
    return {r, f, members, lineup}
  }

  // Fold from slot 1. The raw log remains append-only. Only effective slots enter totals.
  function fold(room, extra) {
    const {r,f,members,lineup} = rules(room)
    const slots = [], decisions = new Map(), protectedMaps = [], banned = [], removed = []
    const log = room.raw.state.log
    const turn = () => r.turns[protectedMaps.length + banned.length]
    const current = () => slots.at(-1)
    const available = () => f.maps.filter(m => !banned.includes(m) && !slots.some(s => s.confirmation && s.map === m))
    const threshold = Math.floor(f.bestOf / 2) + 1
    function begin(previous) {
      const o = r.order[slots.length]
      const home = o.loserHome && o.loserHome[members.find(p => p !== current().winner)]
      slots.push({slot:slots.length+1, lineup:copy(previous), map:o.fixed ?? home ?? (o.sole && !turn() ? available()[0] : null),
        picks:[], starts:[], report:null, confirmation:null, winner:null})
    }
    begin(lineup)
    let score, ended, winner
    function settle() {
      score = pairs(members, () => 0)
      ended = false
      winner = null
      for (const s of slots) {
        if (!s.confirmation) break
        if (s.winner !== null) score[s.winner]++
        const high = Math.max(...Object.values(score))
        if (s.slot === f.bestOf || (f.stop === 'firstMajority' && high >= threshold)) {
          ended = true
          const leaders = members.filter(p => score[p] === high)
          winner = leaders.length === 1 ? leaders[0] : null
          removed.push(...slots.splice(s.slot))
          break
        }
      }
      if (!ended && current().confirmation) begin(current().lineup)
    }
    settle()
    function right() {
      const s = current(), o = r.order[s.slot-1]
      if (ended || s.report || s.starts.length) return null
      if (turn()) return {...turn(),seat:null,choices:available().filter(m => !protectedMaps.includes(m))}
      if (!s.map) {
        const party = o.loser ? members.find(p => p !== slots.at(-2).winner) : o.pick
        return {type:'map',party,seat:null,choices:available()}
      }
      const {party,seat} = s.lineup[s.picks.length]
      const picks = r.civs === 'partySeries' ? slots.flatMap(g => g.picks) : s.picks
      return {type:'civ',party,seat,choices:f.civs.filter(c => !picks.some(p => p.party === party && p.civ === c))}
    }
    function decide(a, path) {
      const fail = (pass,code,k='type') => check(pass,code,path + '.' + k)
      fail(obj(a) && id(a.id), 'INVALID', 'id')
      const previous = decisions.get(a.id)
      if (previous) { fail(same(previous,a), 'ID_REUSE','id'); return false }
      const s = current()
      const shape = (keys=[],optional=[]) => fields(a, ['id','type',...keys], optional, path)
      const validWinner = () => fail(a.winner === null || members.includes(a.winner), 'WINNER','winner')
      if (a.type === 'correct' || a.type === 'undo') {
        shape(a.type === 'correct' ? ['target','winner'] : [], a.type === 'undo' ? ['target'] : [])
        const target = own(a,'target') ? a.target : slots.filter(g => g.confirmation).at(-1)?.confirmation
        const g = slots.find(g => id(target) && g.confirmation === target)
        fail(g, 'TARGET','target')
        if (a.type === 'undo') {
          removed.push(...slots.splice(g.slot))
          g.confirmation = null
          g.winner = null
        } else {
          validWinner()
          fail(a.winner !== null || r.draw === 'zero','DRAW','winner')
          const next = r.order[g.slot]
          if (g.winner !== a.winner && (next?.loser || next?.loserHome)) removed.push(...slots.splice(g.slot))
          g.confirmation = a.id
          g.winner = a.winner
        }
        settle()
      } else if (ended) fail(false, 'ENDED')
      else if (['protect','ban','map','civ'].includes(a.type)) {
        shape(['party','value'], ['seat'])
        const next = right()
        fail(next && a.type === next.type, 'TURN')
        fail(next.party === a.party, 'PARTY','party')
        fail((own(a,'seat') ? a.seat : null) === next.seat, 'SEAT','seat')
        fail(next.choices.includes(a.value), 'CHOICE','value')
        if (a.type === 'protect') protectedMaps.push(a.value)
        if (a.type === 'ban') banned.push(a.value)
        if (a.type === 'map') s.map = a.value
        if (a.type === 'civ') {
          s.picks.push({party:a.party,seat:a.seat,civ:a.value})
          if (s.picks.length === s.lineup.length) s.starts.push({id:a.id,resumes:[]})
        }
        if (!turn() && r.order[s.slot-1].sole) s.map = available()[0]
      } else if (a.type === 'sub') {
        shape(['party','seat','player'])
        fail(s.slot > 1 && !s.picks.length && !s.starts.length, 'WINDOW')
        const i = s.lineup.findIndex(l => l.seat === a.seat && l.party === a.party)
        fail(i >= 0 && r.roster[i].bench.includes(a.player) && s.lineup[i].player !== a.player, 'PLAYER','player')
        s.lineup[i].player = a.player
      } else if (a.type === 'report') {
        shape(['winner'], ['target'])
        fail(s.starts.length && !s.report, 'REPORT')
        fail(!own(a,'target') || a.target === s.starts.at(-1).id, 'TARGET','target')
        validWinner()
        s.report = {id:a.id,winner:a.winner}
      } else if (a.type === 'confirm') {
        shape([], ['target'])
        fail(s.report && (!own(a,'target') || a.target === s.report.id), 'TARGET','target')
        fail(s.report.winner !== null || r.draw === 'zero', 'DRAW')
        s.confirmation = a.id
        s.winner = s.report.winner
        settle()
      } else if (a.type === 'restart' || a.type === 'resume') {
        shape(['target'])
        const start = s.starts.at(-1)
        fail(start && a.target === start.id, 'TARGET','target')
        if (a.type === 'resume') {
          fail(!s.report, 'REPORT')
          start.resumes.push(a.id)
        } else {
          start.voidBy = a.id
          s.report = null
          s.starts.push({id:a.id,resumes:[]})
        }
      } else fail(false, 'UNSUPPORTED')
      decisions.set(a.id,a)
      return true
    }
    log.forEach((a,i) => decide(a,'state.log[' + i + ']'))
    const changed = extra === undefined ? false : decide(extra,'action')
    const s = current(), next = right()
    const results = slots.filter(g => g.confirmation).map(g => ({edition:r.edition,series:r.series,
      slot:g.slot,start:g.starts.at(-1).id,confirmation:g.confirmation,winner:g.winner,map:g.map,
      picks:g.picks,lineup:g.lineup}))
    const draw = s.report?.winner === null && r.draw === 'ruling'
    const status = ended ? (winner === null ? 'ruling' : 'ended') :
      draw ? 'ruling' : s.report ? 'pending' : next && !next.choices.length ? 'conflict' : 'ready'
    const issues = status === 'conflict' ? [{code:'EMPTY',path:'format.civs'}] :
      status === 'ruling' ? [{code:ended?'TIE':'DRAW',path:'state.log'}] : []
    const node = ended ? 'post' : s.report ? 'pending' : s.starts.length ? 'play' :
      s.slot > 1 ? 'between' : 'pre'
    // A conservative full-length check. Immediate drafting rights do not guarantee a complete route.
    const shortages = room.parties.flatMap(p => {
      if (ended || r.civs === 'partyGame') return []
      const needed = f.bestOf * p.seats.length
      return needed <= f.civs.length ? [] : [{party:p.id,needed,have:f.civs.length}]
    })
    return {changed,node, view:{ok:true,status,node,issues,game:s.slot,completed:results.length,score,
      ended,winner,results,shortages,used:results.map(g => g.map),available:available(),protected:protectedMaps,banned,
      map:ended ? null : s.map,right:next,lineup:s.lineup,picks:s.picks,starts:s.starts,
      report:ended ? null : s.report,removed}}
  }

  function fallback(room, status, issues) {
    return {ok:true,status,node:room.state.node,issues,game:room.state.game,score:room.state.score,completed:null,ended:null,
      winner:null,results:null,used:null,available:null,protected:null,banned:null,map:null,right:null,
      lineup:null,picks:null,starts:null,report:null,removed:[],shortages:null}
  }
  function read(room) {
    if (!room?.ok || !room.raw || !room.state || !room.format || !Array.isArray(room.parties))
      return {ok:false,errors:room?.errors ?? [{code:'ROOM',path:'room'}]}
    if (room.conflicts.length) return fallback(room,'conflict',room.conflicts)
    // Missing authority and unknown extensions are not defaults. No event is inferred from a score.
    const gaps = room.unknown.filter(k => !['format.event','state.log','state.cut','state.cut.seq','state.gameMs'].includes(k))
    if (!room.raw.format.event) gaps.push('format.event')
    if (!own(room.raw.state,'log')) gaps.push('state.log')
    if (gaps.length) return fallback(room,'conditional',gaps.map(path => ({code:'REVIEW',path})))
    const replay = run(() => fold(room))
    if (replay.errors) {
      const gap = ['UNSUPPORTED','MISSING'].includes(replay.errors[0].code)
      return fallback(room,gap ? 'conditional' : 'conflict',replay.errors)
    }
    const {view,node} = replay
    if (room.state.game !== view.game || !same(view.score, room.state.score))
      return fallback(room,'conflict',[{code:'TOTAL',path:room.state.game !== view.game?'state.game':'state.score'}])
    if (node !== room.state.node)
      return fallback(room,'conditional',[{code:'NODE',path:'state.node'}])
    return copy(view)
  }

  // Provenance is process-local, never serialized into a room. A successful
  // core.revise below vouches for the exact A parent, not just its visible fields.
  const directPrefixes = new WeakSet(), firstStarts = new WeakSet()
  function openingEligible(room) {
    if (!firstStarts.has(room)) return false
    // A sees *all* successful departures from play, including plain revisions
    // and restores on sibling branches that never pass through B.apply.
    const advanced = core.advancedThrough(room,'play')
    // A pre-match or BP branch may also import results without leaving play.
    const exposed = core.exposedThrough(room)
    return advanced !== null && advanced < room.state.game &&
      exposed !== null && exposed < room.state.game
  }
  function trackOpening(room, next, before, view) {
    if (!next.ok) return next
    if (!directPrefixes.has(room)) {
      if (room.revision !== 1 || room.parent !== null || room.restoredFrom !== null ||
          room.raw.state.log.length !== 0 || before.status !== 'ready' ||
          before.game !== 1 || before.node !== 'pre' ||
          (room.state.gameMs !== null && room.state.gameMs !== 0)) return next
    }
    directPrefixes.add(next)
    const last = next.raw.state.log.at(-1)
    if (last.type === 'civ' && view.node === 'play' && view.status === 'ready' &&
        view.starts.length === 1 && view.starts[0].id === last.id &&
        next.state.gameMs === 0 && uint(next.state.cut?.seq)) firstStarts.add(next)
    return next
  }
  function apply(room, action) {
    const before = read(room)
    if (!before.ok) return before
    if (before.results === null) return {ok:false,errors:before.issues}
    return run(() => {
      check(obj(action),'INVALID','action')
      const {changed,node,view} = fold(room,action)
      if (!changed) return room
      const state = {...room.raw.state,log:[...room.raw.state.log,action],game:view.game,score:view.score,node}
      if (view.game !== before.game || view.starts.at(-1)?.id !== before.starts.at(-1)?.id)
        state.gameMs = view.game < before.game ? null : 0
      // A receipt belongs to the previous occupant. Never restore it on reversal or inspect its value.
      const replaced = new Set(view.lineup.filter((line,i) => line.player !== before.lineup[i].player)
        .map(line => line.seat))
      if (replaced.size && state.evidence) state.evidence = state.evidence.map(row => {
        const clean = {...row}
        if (row.allow) clean.allow = row.allow.filter(seat => !replaced.has(seat))
        if (row.known) clean.known = Object.fromEntries(Object.entries(row.known).filter(([seat]) => !replaced.has(seat)))
        return clean
      })
      const next = core.revise(room,{...room.raw,state},room.revision)
      return trackOpening(room,next,before,view)
    })
  }
  // Generate a reproducible path through outstanding BP only. No reports, confirmations or implicit rights.
  function script(room) {
    const actions = []
    if (!core.descends(room,room)) return actions
    // Even an uncommitted last pick identifies a start in A's per-root index.
    // Keep every preview step in a separate temporary room.
    let preview = core.open(room.raw)
    while (true) {
      const v = read(preview)
      if (!v.ok || v.status !== 'ready' || !v.right || v.shortages.length) return actions
      const {type,party,seat,choices} = v.right
      let i = preview.raw.state.log.length + 1
      while (preview.raw.state.log.some(a => a.id === 'bp-' + i)) i++
      const action = {id:'bp-' + i,type,party,seat,value:type === 'ban' ? choices.at(-1) : choices[0]}
      preview = apply(preview,action)
      if (!preview.ok) return []
      actions.push(action)
    }
  }

  // Separate, public, pre-series civilization bans. The caller supplies every target explicitly.
  // A single turn affects all its targets atomically. Hidden or simultaneous turns are unsupported.
  function civDraft(input) {
    return run(() => {
      fields(input,['pools','turns','log'],[],'input')
      const {pools,turns,log} = input
      check(obj(pools) && Object.keys(pools).length && Object.keys(pools).every(id) &&
        Object.values(pools).every(ids), 'INVALID','pools')
      check(Array.isArray(turns) && Array.isArray(log) && log.length <= turns.length,'INVALID','turns')
      const remaining = copy(pools), guards = pairs(Object.keys(pools),() => [])
      let right = null
      turns.forEach((t,i) => {
        const path = 'turns[' + i + ']'
        fields(t,['type','party','targets'],[],path)
        check(['protect','ban'].includes(t.type) && own(pools,t.party) && id(t.party) &&
          ids(t.targets) && t.targets.length > 0 && t.targets.every(p => own(pools,p)), 'TURN',path)
        if (i > log.length) return
        const choices = remaining[t.targets[0]].filter(c => t.targets.every(p =>
          remaining[p].includes(c) && !guards[p].includes(c)))
        if (i === log.length) {
          right = {...t,targets:[...t.targets],choices}
          return
        }
        const a = log[i], key = 'log[' + i + ']'
        fields(a,['type','party','value'],[],key)
        check(t.type === a.type && t.party === a.party, 'TURN',key)
        check(choices.includes(a.value), 'CHOICE',key + '.value')
        for (const p of t.targets) {
          if (t.type === 'protect') guards[p].push(a.value)
          else remaining[p] = remaining[p].filter(c => c !== a.value)
        }
      })
      return {ok:true,remaining,protected:guards,right,complete:!right}
    })
  }

  // One fixed schedule. Every unresolved result is a separate possibility, never a forecast.
  function standings(input) {
    return run(() => {
      fields(input,['parties','games','points','advance'],['limit'],'input')
      const {parties,games,points,advance,limit=10000} = input
      check(ids(parties) && parties.length && Array.isArray(games) && uint(limit) &&
        uint(advance) && advance > 0 && advance <= parties.length, 'INVALID','input')
      fields(points,['win','loss'],['draw'],'points')
      check(Object.values(points).every(Number.isSafeInteger),'POINTS','points')
      const pending = [], totals = pairs(parties,() => 0), seen = new Set()
      const draw = r => obj(r) && Object.keys(r).length === 1 && r.draw === true
      const add = (out, {a,b}, winner) => {
        for (const p of [a,b]) {
          out[p] += draw(winner) ? points.draw : p === winner ? points.win : points.loss
          check(Number.isSafeInteger(out[p]),'POINTS','totals.' + p)
        }
      }
      games.forEach((g,i) => {
        const path = 'games[' + i + ']'
        fields(g,['id','a','b','result'],[],path)
        check(id(g.id) && !seen.has(g.id), 'DUPLICATE', path + '.id')
        seen.add(g.id)
        check(parties.includes(g.a) && parties.includes(g.b) && g.a !== g.b,'REFERENCE',path)
        if (g.result === null) pending.push(g)
        else {
          check([g.a,g.b].includes(g.result) || (own(points,'draw') && draw(g.result)), 'RESULT',path+'.result')
          add(totals,g,g.result)
        }
      })
      function cut(out) {
        const boundary = Object.values(out).sort((a,b) => b-a)[advance-1]
        const higher = parties.filter(p => out[p] > boundary)
        const level = parties.filter(p => out[p] === boundary)
        const tied = higher.length + level.length > advance
        return {qualified:tied ? higher : [...higher,...level],ruling:tied ? level : [],
          seats:tied ? advance - higher.length : 0, out:parties.filter(p => out[p] < boundary)}
      }
      const cases = [], base = own(points,'draw') ? 3 : 2
      const indices = pending.map(() => 0)
      let complete = false
      while (cases.length < limit) {
        const scores = {...totals}
        const when = pending.map((g,i) => {
          const result = [g.a,g.b,{draw:true}][indices[i]]
          add(scores,g,result)
          return {id:g.id,result}
        })
        cases.push({when,scores,...cut(scores)})
        let n = indices.length-1
        while (n >= 0 && ++indices[n] === base) indices[n--] = 0
        if (n < 0) { complete = true; break }
      }
      return {ok:true,totals,complete,cases,
        qualified:complete ? parties.filter(p => cases.every(c => c.qualified.includes(p))) : null,
        out:complete ? parties.filter(p => cases.every(c => c.out.includes(p))) : null}
    })
  }

  // Imported ordered bracket only. Null is an unknown slot. Only a recorded bye advances a party.
  function schedule(input) {
    return run(() => {
      fields(input,['parties','fixtures'],[],'input')
      const {parties,fixtures} = input
      check(ids(parties) && Array.isArray(fixtures),'INVALID','input')
      const rows = new Map()
      fixtures.forEach((f,i) => {
        const path = 'fixtures[' + i + ']'
        fields(f,['id','a','b'],['winner'],path)
        check(id(f.id) && !rows.has(f.id),'DUPLICATE',path+'.id')
        function resolve(ref) {
          if (ref === null) return {party:null,ref}
          if (parties.includes(ref)) return {party:ref,ref}
          check(obj(ref) && Object.keys(ref).length === 1,'REFERENCE',path)
          if (ref.bye === true) return {party:null,bye:true,ref}
          const key = Object.keys(ref)[0], from = rows.get(ref[key])
          check(['winner','loser'].includes(key) && from && !(key === 'loser' && from.bye),'REFERENCE',path)
          return {party:from[key],ref}
        }
        const a = resolve(f.a), b = resolve(f.b)
        check(!(a.bye && b.bye) && !(a.party && a.party === b.party) &&
          !(obj(f.a) && obj(f.b) && same(f.a,f.b)), 'PAIR',path)
        const bye = Boolean(a.bye || b.bye)
        const ready = Boolean((a.bye || a.party) && (b.bye || b.party))
        let winner = bye && ready ? (a.party ?? b.party) : null, loser = null
        if (own(f,'winner') && f.winner !== null) {
          check(ready && [a.party,b.party].includes(f.winner),'RESULT',path+'.winner')
          winner = f.winner
          if (!bye) loser = a.party === winner ? b.party : a.party
        }
        rows.set(f.id,{id:f.id,a,b,bye,winner,loser,
          status:winner ? (bye ? 'bye' : 'settled') : ready ? 'ready' : 'conditional'})
      })
      return {ok:true,fixtures:copy([...rows.values()])}
    })
  }
  const api = Object.freeze({sample,read,apply,script,openingEligible,enumerate,civDraft,standings,schedule})
  ;(globalThis.WR ??= {}).event = api
  if (typeof module !== 'undefined' && module.exports) module.exports = api
})()
