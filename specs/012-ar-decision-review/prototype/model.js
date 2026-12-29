// 012 r3 · 仅供公开合成课使用。离线演示模拟放行，真实材料必须由服务端裁剪。
(function () {
  'use strict'

  const copy = value => JSON.parse(JSON.stringify(value))
  const own = (obj, key) => Object.prototype.hasOwnProperty.call(obj, key)
  const record = obj => obj !== null && typeof obj === 'object' && !Array.isArray(obj)
    && [Object.prototype, null].includes(Object.getPrototypeOf(obj))
  const only = (obj, fields) => record(obj) && Reflect.ownKeys(obj).every(k => fields.includes(k))
  const pair = cell => Array.isArray(cell) && cell.length === 2 &&
    Number.isSafeInteger(cell[0]) && Number.isSafeInteger(cell[1])
  const same = (a, b) => a[0] === b[0] && a[1] === b[1]
  const contains = (cells, cell) => cells.some(c => same(c, cell))
  const subtract = (a, b) => a.filter(cell => !contains(b, cell))

  // TF1 / grid-1。提问前缀与讲评资料分开。演算只取前缀，不以实际发令时间起算。
  const start = 724000
  const signal = {
    kind: 'siteWindow', task: 'front-site', owner: 'red', allowQueue: false,
    allowCommit: false, allowSubstitute: false, objective: '选择是否投入及建造位置',
    required: false, due_ms: 740000, allow_equal: true
  }
  const grid = {
    size: [9, 7], origin: [0, 0], axes: ['east', 'south'], mask: 'allExcept',
    blocked: [[2, 2], [4, 4], [5, 4], [2, 5], [6, 1]],
    jobs: [[6, 3], [5, 1], [4, 5]], no_site: ['originOfCrew', 'jobs'],
    moves: [[0, -1], [1, 0], [0, 1], [-1, 0]], step_ms: 1000,
    prepare_ms: 2000, build_ms: 6000, footprint: 1, radius_L1: 2
  }
  const crew = {
    object: [-7, 1], owner: 'red', cell: [1, 3], free_ms: start, count: 1, required: 1
  }
  const ledger = {stock: 100, locked: 20, cost: 60, unit: '教学单位'}

  function siteLesson() {
    return {
      basis: '../../../docs/product/DECISION-LAB.md §2.2',
      unit: '手设有利分 0～100，仅按同点、同一基准题设比较，缺项不补。负荷低、中、高。',
      features: ['限制作业', '及时生效', '易保全投入', '保持发展', '可转下一步'],
      weights_pct: {balanced: [20, 20, 20, 20, 20], growth: [5, 5, 15, 60, 15]},
      table: {
        A: {cell: [3, 3], values: [86, 88, 76, 78, 72], load: '中'},
        B: {cell: [4, 2], values: [94, 96, 89, 85, 91], load: '中'},
        C: {cell: [5, 3], values: [100, 98, 94, 86, 97], load: '高'},
        D: {cell: [3, 5], values: [62, 72, 93, 97, 96], load: '低'}
      }
    }
  }

  // 每次生成一份局部资料。先裁时间界和行白名单，再派生讲评，不向页面传内部索引。
  const row = (id, ms, data) => ({id, at: [ms, 1], data})
  const orderAt = (a, b) => a[0] - b[0] || a[1] - b[1]
  function slice(rows, ids, from, through) {
    return rows.filter(r => ids.includes(r.id) && orderAt(r.at, from) >= 0 &&
      orderAt(r.at, through) <= 0)
      .sort((a, b) => orderAt(a.at, b.at) || a.id.localeCompare(b.id, 'en'))
  }

  function siteProjection(review, variant) {
    if (!['base', 'T.other', 'T.noOrder', 'T.gap', 'T.late', 'T.keep', 'T.past'].includes(variant)) return null
    const rows = [
      row('t.crew', start, crew), row('t.grid', start, grid),
      row('t.signal', start, signal), row('t.stock', start, ledger)
    ]
    if (variant === 'T.past') rows.push(row('t.old', 720000, {kind: 'oldSight', object: [-7, 1]}))
    if (variant === 'T.keep') {
      rows.push(row('t.keep', 725000, {kind: 'recordedHold', task: 'front-site', owner: 'red'}))
    } else if (!['T.noOrder', 'T.gap'].includes(variant)) {
      rows.push(row('t.order', variant === 'T.late' ? 729000 : 725000, {
        kind: 'buildOrder', task: 'front-site', owner: 'red', actor: [-7, 1],
        cell: variant === 'T.other' ? [4, 2] : [3, 3]
      }))
    }
    const visible = slice(rows, ['t.crew', 't.grid', 't.signal', 't.stock', 't.order', 't.keep'],
      [start, 1], review ? [740000, 0] : [start, 1])
    if (!review) return {rows: visible}

    // 先查本格的有效发令窗。覆盖不全时，缺行无法证明无令。
    const belongs = ({data}) => data.owner === signal.owner && data.task === signal.task
    const order = visible.find(r => belongs(r) && r.data.kind === 'buildOrder' &&
      same(r.data.actor, crew.object) && inspect(r.data.cell, r.at[0] - start).status === 'pass')
    const hold = visible.some(r => belongs(r) && r.data.kind === 'recordedHold')
    const orderState = order ? 'inWindow' : variant === 'T.gap' ? 'undetermined' : 'noOrder'
    const choice = order ? 'observed' : hold ? 'explicitHold' : orderState
    return {rows: visible, sites: siteLesson(), origin: order ? order.data.cell : null, orderState, choice}
  }

  // 第二问只消费独立核查题设。切换时间是可见条件，隐藏作业及随后查见都不参与演算。
  const checkStart = 760000
  const checkTask = {
    kind: 'checkWindow', objective: '追加投入前是否先查替代点', candidate: [5, 1], other: [4, 5],
    due_ms: 776000, allow_equal: true, check_ms: 12000, issue_ms: 2000, switch_ms: 0,
    observerAvailable: 'unknown', newBudget: 'unknown'
  }
  function checkProjection(review, variant) {
    if (!['base', 'T.hidden', 'T.result', 'T.switch', 'T.switchExact'].includes(variant)) return null
    const switchMs = variant === 'T.switch' ? 3000 : variant === 'T.switchExact' ? 2000 : checkTask.switch_ms
    const rows = [
      row('t.leave', 756000, {kind: 'leftMain', cell: [6, 3], people: 5}),
      row('t.check', checkStart, {...checkTask, switch_ms: switchMs}),
      row('t.hidden', 768000, {kind: 'work', cell: [4, 5], busy: variant !== 'T.hidden'}),
      row('t.seen', 772000, {kind: 'inspection', cell: [5, 1], people: variant === 'T.result' ? 3 : 0})
    ]
    return {rows: slice(rows, ['t.leave', 't.check', 't.seen'],
      [756000, 1], review ? [772000, 1] : [checkStart, 1])}
  }

  function probe(switchMs = checkTask.switch_ms) {
    if (!Number.isSafeInteger(switchMs) || switchMs < 0 || switchMs > checkTask.due_ms - checkStart) return null
    const duration = checkTask.check_ms + checkTask.issue_ms + switchMs
    const finish = checkStart + duration
    const latest = checkTask.due_ms - duration
    const slack = latest - checkStart
    const status = slack >= 0 ? 'pass' : 'fail'
    return {finish, slack, latest, status, attempt: status === 'pass' ? 'unknown' : 'fail'}
  }

  const permissions = ['confirmed', 'revealAllowed', 'contentAllowed', 'exposureRecorded']
  function project(q, gate = {}, variant = 'base') {
    if (!only(gate, ['phase', ...permissions])) return null
    const phase = own(gate, 'phase') ? gate.phase : 'frozen'
    if (!['frozen', 'review'].includes(phase)) return null
    if (permissions.some(k => own(gate, k) && typeof gate[k] !== 'boolean')) return null
    const review = phase === 'review'
    if (review && !permissions.every(k => own(gate, k) && gate[k] === true)) return null
    if (q === 'T1') return copy(siteProjection(review, variant))
    if (q === 'T2') return copy(checkProjection(review, variant))
    return null
  }

  // 按上、右、下、左广搜。首次发现确定示意路线，所有等长前驱都参与计数。
  const [width, height] = grid.size
  const cells = Array.from({length: width * height}, (_, i) => [i % width, Math.floor(i / width)])
  const inside = ([x, y]) => x >= 0 && y >= 0 && x < width && y < height
  const walkable = c => inside(c) && !contains(grid.blocked, c)
  const usable = c => walkable(c) && !same(crew.cell, c) && !contains(grid.jobs, c)
  const key = ([x, y]) => y * width + x
  const sites = cells.filter(usable)
  function search() {
    const first = {cell: crew.cell, steps: 0, parents: [], ways: 1}
    const queue = [first]
    const known = new Map([[key(crew.cell), first]])
    for (const current of queue) {
      for (const [dx, dy] of grid.moves) {
        const next = [current.cell[0] + dx, current.cell[1] + dy]
        if (!walkable(next)) continue
        const steps = current.steps + 1
        let node = known.get(key(next))
        if (!node) {
          node = {cell: next, steps, parents: [], ways: 0}
          known.set(key(next), node)
          queue.push(node)
        }
        if (node.steps === steps) {
          node.parents.push(current)
          node.ways += current.ways
        }
      }
    }
    return known
  }
  const routes = search()
  const areaOf = ([x, y]) => cells.filter(([i, j]) => Math.abs(i - x) + Math.abs(j - y) <= grid.radius_L1)
  const validDelay = delay => Number.isSafeInteger(delay) && delay >= 0 && delay <= signal.due_ms - start

  function inspect(cell, delay, stock = ledger.stock, obscured = null) {
    const result = {
      cell: pair(cell) ? cell : null, steps: null, arrive: null, finish: null, latest: null,
      slack: null, path: [], ways: 0, area: [], jobs: [], status: 'fail', reason: '',
      values: null, score: null, load: null, eligible: false, lost: [], gained: []
    }
    const fail = reason => ({...result, reason})
    if (!pair(cell)) return fail('请输入两个整数坐标')
    if (!inside(cell)) return fail('坐标越界')
    if (!validDelay(delay)) return fail('开动时刻超出题窗或格式错误')
    result.area = areaOf(cell)
    result.jobs = result.area.filter(c => contains(grid.jobs, c))
    if (!walkable(cell)) return fail('阻挡格，无法通行')
    if (same(cell, crew.cell)) return fail('工人起点禁建')
    if (contains(grid.jobs, cell)) return fail('作业点只可通行，禁建')
    const route = routes.get(key(cell))
    if (!route) return fail('没有可达路线')
    for (let node = route; node; node = node.parents[0]) result.path.unshift(node.cell)
    result.steps = route.steps
    result.ways = route.ways
    const depart = Math.max(start + delay, crew.free_ms)
    result.arrive = depart + grid.prepare_ms + route.steps * grid.step_ms
    result.finish = result.arrive + grid.build_ms
    result.slack = signal.due_ms - result.finish
    result.latest = depart + result.slack
    if (result.slack < 0) return fail('预计完工晚于截止')
    if (stock - ledger.locked < ledger.cost) return fail('扣除共同预留后库存不足')
    if (obscured && same(cell, obscured)) {
      return {...result, status: 'unknown', reason: '占用未知，先核查', eligible: null}
    }
    return {...result, status: 'pass', reason: '满足题设建造条件', eligible: null}
  }
  function point(cell, delay = 0) {
    return copy(inspect(cell, delay))
  }

  const levels = ['低', '中', '高']
  function compare(options = {}) {
    if (!only(options, ['goal', 'cap', 'delay', 'moves', 'stock', 'obscured'])) return null
    const {goal = 'balanced', cap = '高', delay = 0, moves = {}, stock = ledger.stock,
      obscured = null} = options
    const {table, weights_pct} = siteLesson()
    if (!['balanced', 'growth'].includes(goal) || ![...levels, 'unknown'].includes(cap) ||
        !validDelay(delay) || !Number.isSafeInteger(stock) || stock < 0 ||
        !only(moves, Object.keys(table)) || Object.values(moves).some(cell => !pair(cell)) ||
        (obscured !== null && (!pair(obscured) || !usable(obscured)))) return null
    const weights = weights_pct[goal]
    const base = delay === 0 && stock === ledger.stock && obscured === null
    const reachable = []
    let equal = 0
    for (const cell of sites) {
      const test = inspect(cell, delay, stock, obscured)
      if (test.status !== 'pass') continue
      reachable.push(cell)
      if (test.slack === 0) equal++
    }
    const rows = Object.entries(table).map(([id, source]) => {
      const cell = own(moves, id) ? moves[id] : source.cell
      const r = {id, ...inspect(cell, delay, stock, obscured)}
      const old = areaOf(source.cell)
      r.lost = subtract(old, r.area)
      r.gained = subtract(r.area, old)
      if (r.status === 'pass' && base && same(cell, source.cell)) {
        r.values = source.values
        r.load = source.load
        // 手设权重为整百分数，先转基点累加，最后一次除法。
        r.score = r.values.reduce((sum, value, i) => sum + value * weights[i] * 100, 0) / 10000
        r.eligible = cap === 'unknown' ? null : levels.indexOf(r.load) <= levels.indexOf(cap)
      }
      return r
    })
    // 副本离开评分表时，其余原点仍可查值，旧组的首选和名次一并撤回。
    function best(group) {
      if (!group.length || rows.some(r => r.score === null)) return null
      const top = Math.max(...group.map(r => r.score))
      const winners = group.filter(r => r.score === top)
      return winners.length === 1 ? winners[0].id : null
    }
    return copy({
      rows, leader: best(rows.filter(r => r.eligible)), valueLeader: best(rows),
      walk: cells.filter(walkable).length, site: sites.length, onTime: reachable.length,
      equal, reachable, weights
    })
  }

  function branch(duty = 0) {
    const available = ledger.stock - ledger.locked
    if (duty === null) return {
      start: null, finish: null, slack: null, status: 'unknown', remaining: available, alternativeFinish: null
    }
    const check = 726000
    if (!Number.isSafeInteger(duty) || duty < 0 || duty > signal.due_ms - check) return null
    const delay = check - start + duty
    const {table} = siteLesson()
    const {finish, slack, status} = inspect(table.C.cell, delay)
    const backup = status === 'fail' ? inspect(table.A.cell, delay) : null
    return {
      start: check + duty, finish, slack, status,
      remaining: status === 'pass' ? available - ledger.cost : available,
      alternativeFinish: backup && backup.status === 'pass' ? backup.finish : null
    }
  }

  // E04 另设的一维资源题。互斥方案各取同一基准，联合时共同锁只算一次。
  function budget(cost2 = 60) {
    if (!Number.isSafeInteger(cost2) || cost2 < 0) return null
    const available = 100 - 20
    const cost1 = 60
    return {exclusive: [available - cost1, available - cost2], joint: available - cost1 - cost2}
  }

  const lab = Object.freeze({project, compare, point, branch, budget, probe})
  if (typeof window !== 'undefined') window.Lab = lab
  if (typeof module !== 'undefined' && module.exports) module.exports = lab
})()
