'use strict';

// node /任意路径/specs/012-ar-decision-review/proof/model-test.js
// 只用 Node 内置库。期望从题面、另授的教学原量与 E01、E02 条件取数，
// 不用 fixtures.sealed、各组 expect、浏览器快照或被测函数生成答案。
const assert = require('node:assert/strict');
const { inputs, sources, additionalGrants, variants, lesson } = require('../contracts/fixtures.json');
const { E01, E02 } = require('../contracts/branches.json').bench;
const source = sources['TWR-01'];
const { table, weights_pct: weights } = lesson.sites;
const [task, grid, crew, ledger] = E01.rootRows.map(id => source.rows[id].data);
const start = inputs.T1.terms.start_ms;
const reserve = ledger.stock - ledger.locked;
const level = ['低', '中', '高'];
const same = (a, b) => a[0] === b[0] && a[1] === b[1];
const has = (list, cell) => list.some(p => same(p, cell));
const minus = (a, b) => a.filter(p => !has(b, p));
const norm = (a, b) => Math.abs(a[0] - b[0]) + Math.abs(a[1] - b[1]);
const [width, height] = grid.size;
const board = Array.from({length: width * height}, (_, i) => [i % width, Math.floor(i / width)]);
const walk = minus(board, grid.blocked);
const sites = minus(walk, [crew.cell, ...grid.jobs]);
const index = p => walk.findIndex(q => same(q, p));
const area = p => has(board, p) ? board.filter(q => norm(p, q) <= grid.radius_L1) : [];

// D §2 约定的展示路线。用 Floyd 全点对距离反推每一步，独立于前向广搜。
const distance = walk.map(p => walk.map(q => norm(p, q) <= 1 ? norm(p, q) : Infinity));
for (const [k, via] of distance.entries()) {
  for (const row of distance) for (let j = 0; j < walk.length; j++) {
    row[j] = Math.min(row[j], row[k] + via[j]);
  }
}
// 终点到起点沿距离递减的边计数，按终点缓存。
const counts = new Map();
function ways(p) {
  if (same(p, crew.cell)) return 1;
  const i = index(p);
  if (!counts.has(i)) {
    const from = distance[index(crew.cell)];
    const last = walk.filter((q, j) => norm(p, q) === 1 && from[j] === from[i] - 1);
    counts.set(i, last.reduce((sum, q) => sum + ways(q), 0));
  }
  return counts.get(i);
}
function route(cell) {
  const target = index(cell);
  const path = [crew.cell];
  while (!same(path.at(-1), cell)) {
    const [x, y] = path.at(-1);
    const wanted = distance[index([x, y])][target] - 1;
    const next = grid.moves.map(([dx, dy]) => [x + dx, y + dy])
      .find(p => distance[index(p)]?.[target] === wanted);
    assert.ok(next, '题设路线中断 ' + cell);
    path.push(next);
  }
  return path;
}
function timing(cell, at = start) {
  const steps = distance[index(crew.cell)][index(cell)];
  const arrive = at + grid.prepare_ms + steps * grid.step_ms;
  const finish = arrive + grid.build_ms;
  const slack = task.due_ms - finish;
  return {steps, arrive, finish, slack, latest: at + slack};
}
function windowAt(delay, stock = ledger.stock, obscured) {
  const slack = p => timing(p, start + delay).slack;
  const reachable = sites.filter(p => slack(p) >= 0 && stock >= ledger.locked + ledger.cost
    && !(obscured && same(p, obscured)));
  return {
    walk: walk.length, site: sites.length, onTime: reachable.length,
    equal: reachable.filter(p => slack(p) === 0).length, reachable
  };
}
function weighted(id, goal) {
  return table[id].values.reduce((sum, v, i) => sum + v * weights[goal][i], 0) / 100;
}

// 取数边界与变体补丁见 proof/preflight.md §1。同组无序，成对盲测另比整个返回值的顺序。
function original(name) {
  const result = structuredClone(source);
  if (name === 'base') return result;
  const {drop = [], set = {}, add = {}} = variants[name];
  for (const [path, value] of [...drop.map(key => [key, undefined]), ...Object.entries(set)]) {
    const parts = path.split('/');
    const key = parts.pop();
    const parent = parts.reduce((node, part) => node[part], result);
    if (value === undefined) delete parent[key];
    else parent[key] = value;
  }
  Object.assign(result.rows, add);
  assert.notDeepEqual(result, source, name + ' 对照没有改变原件');
  return result;
}
function visible(q, name, review) {
  const input = inputs[q];
  const through = review ? additionalGrants[review].through : input.through;
  const before = ([t, i], [u, j]) => t < u || (t === u && i < j);
  return Object.entries(original(name).rows)
    .filter(([, r]) => r.audience.includes(input.seat) && input.tracks.includes(r.track)
      && !before(r.at, input.from) && !before(through, r.at))
    .map(([id, {at, data}]) => ({id, at, data}))
    .sort((a, b) => a.at[0] - b.at[0] || a.at[1] - b.at[1] || a.id.localeCompare(b.id));
}

const controls = [];
function corrupt(label, clean, check, edit) {
  check(clean);
  const changed = structuredClone(clean);
  edit(changed);
  assert.notDeepEqual(changed, clean, label + ' 负控未生效');
  assert.throws(() => check(changed), assert.AssertionError, label + ' 错误未检出');
  controls.push(label);
}
function fields(actual, expected, label) {
  for (const [key, value] of Object.entries(expected)) {
    assert.deepEqual(actual[key], value, label + '.' + key);
  }
}
function cells(actual, expected, label) {
  assert.ok(Array.isArray(actual), label + ' 格集缺失');
  const sort = list => [...list].sort(([x, y], [u, v]) => y - v || x - u);
  assert.deepEqual(sort(actual), sort(expected), label);
}
function countGrid(actual, delay, stock, obscured) {
  const {reachable, ...counts} = windowAt(delay, stock, obscured);
  fields(actual, counts, '开动延后 ' + delay);
  cells(actual.reachable, reachable, '按时格 ' + delay);
}

// 先跑独算及负控，再加载原型。固定锚点防止样例和模型一起漂移。
assert.deepEqual([inputs.T1.through, crew.object, grid.size, task.allow_equal], [[724000, 1], [-7, 1], [9, 7], true]);
assert.deepEqual([0, 1, 1000].map(d => windowAt(d).onTime), [48, 42, 42]);
assert.equal(sites.reduce((n, p) => n + Math.max(0, timing(p).slack + 1), 0), 166048);
assert.deepEqual([weighted('B', 'balanced'), weighted('C', 'balanced'), weighted('D', 'growth')], [91, 95, 93.25]);
corrupt('按时格等量错换', windowAt(0), x => countGrid(x, 0), x => { x.reachable[0] = [8, 6]; });
corrupt('等时误判失败', windowAt(0), x => countGrid(x, 0), x => { x.onTime -= x.equal; });

const grant = {phase: 'review', confirmed: true, revealAllowed: true, contentAllowed: true, exposureRecorded: true};
const gates = Object.keys(grant).filter(k => k !== 'phase');
function testGate(lab, q) {
  const frozen = {rows: visible(q, 'base')};
  assert.deepEqual(lab.project(q), frozen, q + ' 默认投影字段');
  assert.deepEqual(lab.project(q, {phase: 'frozen'}), frozen, q + ' 冻结投影');
  assert.deepEqual(lab.project(q, {...grant, phase: 'frozen'}), frozen, q + ' 有许可但未进讲评');
  for (let mask = 0; mask < 15; mask++) {
    const request = {phase: 'review'};
    gates.forEach((k, i) => { request[k] = Boolean((1 << i) & mask); });
    assert.equal(lab.project(q, request), null, q + ' 联合条件 ' + mask);
  }
  for (const k of gates) {
    const missing = {...grant};
    delete missing[k];
    for (const bad of [missing, {...grant, [k]: 1}, {...grant, [k]: 'true'}]) {
      assert.equal(lab.project(q, bad), null, q + ' 缺失或非布尔 ' + k);
    }
  }
  for (const phase of ['open', 'pending', 'locked', 'unavailable', 'invalid']) {
    assert.equal(lab.project(q, {...grant, phase}), null, q + ' 错阶段 ' + phase);
  }
  for (const extra of [{through: [772000, 1]}, {seat: 'world'}, {id: 't.hidden'}]) {
    assert.equal(lab.project(q, {...grant, ...extra}), null, q + ' 多给字段');
  }
}
function siteReview(name) {
  const rows = visible('T1', name, 'siteReview');
  const order = rows.find(r => r.data.kind === 'buildOrder');
  const hold = rows.some(r => r.data.kind === 'recordedHold');
  const full = original(name).coverage.orders.complete;
  const orderState = order ? 'inWindow' : full ? 'noOrder' : 'undetermined';
  if (order) {
    assert.deepEqual(order.data.actor, crew.object);
    assert.ok(order.at[0] >= start && order.at[0] <= timing(order.data.cell).latest);
  }
  return {rows, orderState, sites: lesson.sites, origin: order?.data.cell ?? null,
    choice: hold ? 'explicitHold' : order ? 'observed' : orderState};
}
function projectSites(lab) {
  testGate(lab, 'T1');
  const baseline = JSON.stringify(lab.project('T1'));
  for (const name of ['base', ...E01.unchanged]) {
    assert.deepEqual(visible('T1', name), visible('T1', 'base'), name + ' 同前缀条件');
    assert.equal(JSON.stringify(lab.project('T1', {}, name)), baseline, name + ' 盲题差异');
    assert.deepEqual(lab.project('T1', grant, name), siteReview(name), name + ' 获准讲评');
    assert.equal(JSON.stringify(lab.project('T1', {}, name)), baseline, name + ' 讲评返回');
  }
  assert.equal(lab.project('T1', grant, 'T.hidden'), null, '异题变体');
  assert.equal(lab.project('unknown', grant), null, '未知题');
}
const frozenSite = {rows: visible('T1', 'base')};
corrupt('答前多发原令', frozenSite, x => assert.deepEqual(x, frozenSite),
  x => x.rows.push(siteReview('base').rows.find(r => r.id === 't.order')));
corrupt('缺段误判无令', siteReview('T.gap'), x => assert.deepEqual(x, siteReview('T.gap')),
  x => { x.choice = x.orderState = 'noOrder'; });

// 作用域允许包含阻挡，路线不能经过阻挡。逐格核坐标，不只核数量。
function checkPoint(point, cell, {delay = 0, stock = ledger.stock, obscured} = {}) {
  const label = '格 ' + cell + ' 延后 ' + delay + ' 库存 ' + stock;
  const placeable = has(sites, cell);
  const time = placeable && timing(cell, start + delay);
  const fail = !placeable || time.slack < 0 || stock < ledger.cost + ledger.locked;
  const status = fail ? 'fail' : obscured && same(cell, obscured) ? 'unknown' : 'pass';
  fields(point, {cell, status}, label);
  if (status !== 'pass') assert.ok(point.reason, label + ' 缺未通过原因');
  if (placeable) fields(point, {...time, path: route(cell), ways: ways(cell)}, label);
  else fields(point, {path: [], steps: null, ways: 0, arrive: null, finish: null, slack: null, latest: null}, label);
  cells(point.area, area(cell), label + ' 作用域');
  cells(point.jobs, grid.jobs.filter(job => has(area(cell), job)), label + ' 作业点');
}
function checkBoard(lab) {
  const delays = new Set([0, 1000, task.due_ms - start]);
  for (const p of sites) {
    const d = timing(p).slack;
    if (d >= 0) { delays.add(d); delays.add(d + 1); }
  }
  for (const delay of delays) {
    for (const cell of board) checkPoint(lab.point(cell, delay), cell, {delay});
    countGrid(lab.compare({delay}), delay);
  }
  for (const cell of [[-1, 3], [width, 0], [0, height], [2, 0.5], [true, 2], ['3', 3], [NaN, 1]]) {
    const point = lab.point(cell);
    assert.equal(point.status, 'fail', '非法格 ' + cell);
    assert.ok(point.reason, '非法格应给原因');
  }
  return delays.size * board.length;
}
function checkComparison(actual, options = {}) {
  const {goal = 'balanced', cap = '高', moves = {}, delay = 0, stock = ledger.stock, obscured} = options;
  const label = JSON.stringify(options);
  countGrid(actual, delay, stock, obscured);
  const ids = Object.keys(table);
  assert.deepEqual(actual.rows.map(r => r.id).sort(), ids, label + ' 四点各出现一次');
  assert.deepEqual(actual.weights, weights[goal], label + ' 权重');
  const rated = [];
  for (const id of ids) {
    const row = actual.rows.find(r => r.id === id);
    const base = table[id];
    const cell = moves[id] ?? base.cell;
    checkPoint(row, cell, options);
    cells(row.lost, minus(area(base.cell), area(cell)), label + id + ' 移出');
    cells(row.gained, minus(area(cell), area(base.cell)), label + id + ' 移入');
    const valid = same(cell, base.cell) && !delay && stock === ledger.stock && !obscured;
    if (!valid) {
      fields(row, {score: null, values: null, load: null}, label + id + ' 非基准');
      assert.notEqual(row.eligible, true, label + ' 未估误荐');
      continue;
    }
    const eligible = cap === 'unknown' ? null : level.indexOf(base.load) <= level.indexOf(cap);
    const score = weighted(id, goal);
    fields(row, {score, values: base.values, load: base.load, eligible}, label + id);
    rated.push({id, score, eligible});
  }
  // 教学演示只对原四点齐全时排名。能力未知撤个人推荐，保留局面值。
  const ranked = rated.length === ids.length ? rated.sort((a, b) => b.score - a.score) : [];
  fields(actual, {valueLeader: ranked[0]?.id ?? null, leader: ranked.find(r => r.eligible)?.id ?? null}, label);
}
function checkEdits(lab) {
  const baseline = lab.compare();
  const saved = structuredClone(baseline);
  checkComparison(baseline);
  for (const goal of Object.keys(weights)) for (const cap of [...level, 'unknown']) {
    checkComparison(lab.compare({goal, cap}), {goal, cap});
  }
  for (const id of Object.keys(table)) for (const cell of board) {
    const options = {moves: {[id]: [...cell]}};
    checkComparison(lab.compare(structuredClone(options)), options);
  }
  const edit = {moves: {[E01.moveFrom]: E01.move}};
  const cases = [edit, {...edit, obscured: E01.occluded.cell}, {moves: {C: [6, 3]}},
    {moves: {B: [0, 0], D: [8, 6]}}, {delay: 1000}, {stock: 79}, {stock: 80},
    // 整数坐标越界保留该行及失败原因。格式错误拒绝整份请求。
    {moves: {C: [-1, 3]}}, {obscured: [5, 3]}, {stock: 79, obscured: [5, 3]}];
  for (const options of cases) {
    const originalOptions = structuredClone(options);
    checkComparison(lab.compare(options), originalOptions);
    assert.deepEqual(options, originalOptions, '输入对象被改写');
    assert.deepEqual(baseline, saved, '原四点被污染');
    assert.deepEqual(lab.compare(), saved, '回到基准后未恢复');
  }
  for (const bad of [{goal: 'win'}, {cap: '优'}, {delay: -1}, {delay: 0.5}, {delay: 16001},
    {stock: '80'}, {stock: -1}, {moves: {E: [5, 2]}}, {moves: {C: [0.5, 3]}}]) {
    assert.equal(lab.compare(bad), null, '非法配置 ' + JSON.stringify(bad));
  }
  const c = result => result.rows.find(r => r.id === 'C');
  corrupt('非原格沿用95分', lab.compare(edit), x => checkComparison(x, edit), x => { c(x).score = 95; });
  corrupt('同距离伪路线', baseline, checkComparison, x => { c(x).path[1] = [2, 2]; });
  corrupt('超负荷误荐', lab.compare({cap: '中'}), x => checkComparison(x, {cap: '中'}), x => { x.leader = 'C'; });
}

function dutyResult(duty) {
  const {target, holdUntil_ms} = E01.conditional;
  if (duty === null) return {status: 'unknown', start: null, finish: null, slack: null,
    remaining: reserve, alternativeFinish: null};
  const at = holdUntil_ms + duty;
  const {finish, slack} = timing(table[target].cell, at);
  const pass = slack >= 0;
  const fallback = timing(table.A.cell, at);
  return {status: pass ? 'pass' : 'fail', start: at, finish, slack,
    remaining: pass ? reserve - ledger.cost : reserve,
    alternativeFinish: pass || fallback.slack < 0 ? null : fallback.finish};
}
function branches(lab) {
  const latestA = timing(table.A.cell).latest - E01.conditional.holdUntil_ms;
  const duties = [0, ...E01.conditional.dutyAtStartCell_ms, null, latestA, latestA + 1];
  for (const duty of duties) fields(lab.branch(duty), dutyResult(duty), '值守 ' + duty);
  const b = lesson.parallel;
  const available = b.stock - b.locked;
  const [first, second] = b.branches;
  for (const cost of [second, b.replaceSecond, b.replaceSecond + 1, second]) {
    // E04 独立算例，两支各自继承同一前缀。此处不从 E01 借工人或账本。
    fields(lab.budget(cost), {exclusive: [available - first, available - cost],
      joint: available - first - cost}, '合并 ' + cost);
  }
  for (const invalid of [-1, 0.5, false, '0']) {
    assert.equal(lab.budget(invalid), null, '库存格式');
    assert.equal(lab.branch(invalid), null, '值守格式');
  }
  fields(lab.branch(0), dutyResult(0), '跨题后恢复');
  corrupt('报告缺失却扣款', lab.branch(null), x => fields(x, dutyResult(null), '未知分支'),
    x => { x.remaining -= ledger.cost; });
}

// T2 只从自己的冻结点开题，切换耗时不借首问工人、路网、库存或手给分。
const inspect = source.rows['t.check'].data;
const t2Start = inputs.T2.terms.start_ms;
const duration = inspect.due_ms - t2Start;
const cutoff = duration - inspect.issue_ms - inspect.check_ms;
function expectedProbe(switchMs) {
  const slack = cutoff - switchMs;
  return {finish: inspect.due_ms - slack, latest: t2Start + slack, slack,
    status: slack < 0 ? 'fail' : 'pass', attempt: slack < 0 ? 'fail' : 'unknown'};
}
assert.deepEqual([inputs.T2.from, inputs.T2.through, duration, cutoff, inspect.allow_equal],
  [[756000, 1], [760000, 1], 16000, 2000, true]);
assert.deepEqual([inspect.observerAvailable, inspect.newBudget], ['unknown', 'unknown']);
const frozenTiming = {rows: visible('T2', 'base')};
corrupt('越界读到世界轨', frozenTiming, x => assert.deepEqual(x, frozenTiming),
  x => x.rows.push({id: 't.hidden', at: source.rows['t.hidden'].at, data: source.rows['t.hidden'].data}));
corrupt('时间够误作可派人', expectedProbe(cutoff), x => assert.deepEqual(x, expectedProbe(cutoff)),
  x => { x.attempt = 'pass'; });

function checkTiming(lab) {
  testGate(lab, 'T2');
  const baseline = JSON.stringify(lab.project('T2'));
  const review = JSON.stringify(lab.project('T2', grant));
  const variants = ['base', ...E02.unchanged, 'T.switch', 'T.switchExact'];
  for (const name of variants) {
    const before = lab.project('T2', {}, name);
    const after = lab.project('T2', grant, name);
    assert.deepEqual(before, {rows: visible('T2', name)}, name + ' 核查前缀');
    assert.deepEqual(after, {rows: visible('T2', name, 'checkReview')}, name + ' 核查后验');
    if (E02.unchanged.includes(name)) assert.equal(JSON.stringify(before), baseline, name + ' 盲题差异');
    if (name === 'T.hidden') assert.equal(JSON.stringify(after), review, '暗处变化影响了讲评');
    if (name === 'T.result') assert.notEqual(JSON.stringify(after), review, '可见查证变更未生效');
    const ms = before.rows.find(r => r.id === 't.check').data.switch_ms;
    assert.deepEqual(lab.probe(ms), expectedProbe(ms), name + ' 题设与计时');
  }
  assert.equal(lab.project('T2', grant, 'T.other'), null, '借用 T1 变体');
  assert.deepEqual(lab.probe(), expectedProbe(inspect.switch_ms), '默认切换时间');
  for (let ms = 0; ms <= duration; ms++) {
    assert.deepEqual(lab.probe(ms), expectedProbe(ms), '切换 ' + ms + ' ms');
  }
  for (const bad of [-1, 0.5, duration + 1, null, '0', false, NaN, Infinity]) {
    assert.equal(lab.probe(bad), null, '切换时间无效 ' + bad);
  }
  assert.deepEqual(lab.project('T1'), frozenSite, '第二问后重取第一问');
  assert.deepEqual(lab.project('T2'), frozenTiming, '重取第二问');
}

const lab = require('../prototype/model.js');
projectSites(lab);
const gridCases = checkBoard(lab);
checkEdits(lab);
branches(lab);
checkTiming(lab);
console.log('T1 通过，盲题成对变体', E01.unchanged.length, '逐格与时点组合', gridCases,
  '四点移格', board.length * Object.keys(table).length, '目标与能力组合', Object.keys(weights).length * (level.length + 1));
console.log('T2 通过，盲题成对变体', E02.unchanged.length, '切换用时取值', duration + 1,
  '0、2、3 秒切换后的余量（ms）', E02.switch_ms.map(ms => lab.probe(ms).slack));
console.log('负控均检出', controls.length, controls.join('、'));
console.log('仅核两题合成投影、格图、四点比较、E01/E02 和 E04 库存算式。首答、回程和图层交互另验。');
console.log('未验任意局机会识别、真实鉴权与独立分发、时延、引擎、模型服务和教学效果。');
