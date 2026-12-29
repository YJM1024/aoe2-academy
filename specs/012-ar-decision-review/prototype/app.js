/* TWR-01 · 合成复习。内存模拟题次与回执，仅页面交互，刷新即重置。 */
(() => {
  'use strict';

  const $ = s => document.querySelector(s);
  const app = $('#app');
  const esc = s => String(s).replaceAll('&', '&amp;').replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;').replaceAll('"', '&quot;').replaceAll("'", '&#39;');
  const coord = xy => xy ? '(' + xy.join(',') + ')' : '—';
  const cells = xs => xs?.length ? xs.map(coord).join('、') : '无';
  const clock = ms => {
    if (!Number.isFinite(ms)) return '待核';
    const pad = n => String(n).padStart(2, '0');
    return pad(Math.floor(ms / 60000)) + ':' + pad(Math.floor(ms / 1000) % 60)
      + (ms % 1000 ? '.' + String(ms % 1000).padStart(3, '0') : '');
  };
  const slack = ms => ms == null ? '余量未知' : ms === 0 ? '恰好按时'
    : (ms > 0 ? '余 ' : '晚 ') + Math.abs(ms) / 1000 + ' 秒';
  const button = (id, label, cls = '', attrs = '') =>
    `<button type="button" id="${id}" class="${cls}" ${attrs}>${label}</button>`;
  const toggle = (id, label, pressed) => button(id, label, '', 'aria-pressed="' + !!pressed + '"');
  const fold = (label, body, id = '') =>
    `<details${id ? ' id="' + id + '"' : ''}><summary>${label}</summary>${body}</details>`;
  const stats = pairs => '<div class="stats">' + pairs.map(([k, v]) =>
    `<div class="stat"><small>${k}</small><strong>${v}</strong></div>`).join('') + '</div>';
  const check = (id, label) => `<label class="check"><input type="checkbox" id="${id}">${label}</label>`;
  const record = (label, value) => `<div class="record"><strong>${label}</strong><p>${value}</p></div>`;
  const head = (tag, text) => `<div class="eyebrow">${tag}</div><h1 id="prompt" tabindex="-1">${text}</h1>`;
  const mainControls = () => button('exit', '回原局', 'quiet');
  const variants = window.lessonVariants || {};
  const lessons = {
    T1: {
      title: '要投入吗？<br>若建造，请选位置。',
      at: 724000, through: 740000, scene: '前线选址', type: '投入与位置',
      variant: ['T.other', 'T.noOrder', 'T.gap', 'T.late', 'T.keep', 'T.past'].includes(variants.T1) ? variants.T1 : 'base',
      choices: {site: '选址建造', check: '先查', defer: '缓建', keep: '保留',
        decline: '本窗不投', insufficient: '信息不足', abstain: '明确弃答', other: '另拟方案'},
      signals: {'t.signal': '任务与时限', 't.grid': '地形与规则', 't.crew': '工人和起点', 't.stock': '库存和锁定'},
    },
    T2: {
      title: '追加投入前，时间上<br>来得及先查替代点吗？',
      at: 760000, through: 772000, scene: '现场观察', type: '仅核时间',
      variant: ['T.hidden', 'T.result', 'T.switch', 'T.switchExact'].includes(variants.T2) ? variants.T2 : 'base',
      choices: {check: '时间上来得及先查', defer: '推迟判断', keep: '保留', decline: '本窗不投',
        insufficient: '时间依据不足', abstain: '明确弃答', other: '另拟方案', tooLate: '时间上来不及先查'},
      signals: {'t.leave': '离开记录', 't.check': '核查任务与时限'},
    },
  };
  const rowNames = {'t.order': '建造指令', 't.keep': '保留记录', 't.seen': '现场观察'};
  const book = Object.create(null);
  // 每题的原局观看位置与每次复习的表单、讲评构图分开保存。撤权同时清除。
  const anchors = new Map();
  let q, lesson, attempt, state, epoch = 0, page = 0;
  let view, frozenView, draft, review, data, watchingReplay;
  let remaining, startedAt, restartIntro = false;
  const number = () => book[q].length;
  function openLesson(key, watch = true) {
    q = key;
    lesson = lessons[q];
    if (!book[q]) book[q] = [];
    attempt = {receipt: null, confirmed: false, seen: false};
    book[q].push(attempt);
    draft = null;
    view = anchors.get(q)?.view ?? null;
    frozenView = null;
    if (watch) startWatch(false);
    else render('open');
  }
  const intro = () => q === 'T2' && (state === 'watch' || state === 'paused');
  function startWatch(replay, continuing = false) {
    watchingReplay = replay;
    const duration = q === 'T1' ? 1050 : 1650;
    if (!continuing) remaining = duration;
    render('watch', continuing ? '#watch' : '#prompt');
    if (continuing) $('.timeline i').style.animationDelay = (remaining - duration) + 'ms';
    startedAt = performance.now();
    defer(remaining, arrive);
  }
  function pauseIntro() {
    remaining = Math.max(1, remaining - (performance.now() - startedAt));
    const progress = getComputedStyle($('.timeline i')).width;
    render('paused', '#watch');
    $('.timeline i').style.width = progress;
  }
  function arrive() {
    const el = document.activeElement;
    if (el.dataset.cell) view = {...view, cursor: el.dataset.cell.split(',').map(Number)};
    const focus = el.dataset.cell ? '[data-cell][tabindex="0"]'
      : el.dataset.map ? `[data-map="${el.dataset.map}"]` : '#resume';
    anchors.set(q, {view, focus});
    if (watchingReplay) return render('replay', '#resume');
    render('open');
  }

  // 保留旧回复直至返回，交付时核窗口版本和题次，过时代次不重画。
  function defer(ms, fn) {
    const token = epoch, owner = attempt;
    setTimeout(() => { if (epoch === token && attempt === owner) fn(); }, ms);
  }

  function project() {
    const gate = state === 'review' ? review.gate : {phase: 'frozen'};
    const projection = Lab.project(q, gate, lesson.variant);
    if (!projection || !intro()) return projection;
    return {rows: projection.rows.filter(r => r.id === 't.leave')};
  }
  function fact(id) { return data.rows.find(row => row.id === id)?.data; }
  function original() {
    const order = data.rows.find(row => row.id === 't.order');
    if (order && data.origin)
      return `${clock(order.at[0])}，红方下令在 ${coord(data.origin)} 建造。是否开工或建成仍未知。`;
    if (data.choice === 'explicitHold') return '记录表明红方明确选择保留。';
    return data.orderState === 'noOrder' ? '完整命令窗内没有建造令。不能据此推断意图。'
      : '命令覆盖不足，原选择未知。';
  }

  function rowText({id, data: d}) {
    switch (id) {
      case 't.signal': return `红方可决定是否建造，须在 ${clock(d.due_ms)} 前完成，含等时。`;
      case 't.grid': return `左上 (0,0)，向右为 x，向下为 y。每次上下左右走一格。阻挡 ${cells(d.blocked)}。作业点 ${cells(d.jobs)} 可通过。起点与作业点不能建造。占地 1 格，作用距离按横纵格数之和不超过 2 计算。`;
      case 't.crew': return `红方工人 ${d.object.join('#')} 从 ${coord(d.cell)} 出发，${clock(d.free_ms)} 起可调。需 ${d.required} 人。`;
      case 't.stock': return `库存 ${d.stock}，已锁 ${d.locked}，建造需 ${d.cost} 个教学单位。`;
      case 't.order': return `红方向 ${d.actor.join('#')} 下达建造令，位置 ${coord(d.cell)}，只证下令。`;
      case 't.keep': return '红方明确保留。';
      case 't.leave': return `${d.people} 人离开主金 ${coord(d.cell)}，去向未知。`;
      case 't.check': return `先查 ${coord(d.candidate)}，另一处 ${coord(d.other)}。期限 ${clock(d.due_ms)}，含等时。核查 ${d.check_ms / 1000} 秒，下令 ${d.issue_ms / 1000} 秒，切换 ${d.switch_ms / 1000} 秒。观察员与新预算待核。`;
      case 't.seen': return `在 ${coord(d.cell)} 看到 ${d.people} 人。只限这个地点、这一刻。`;
      default: return '';
    }
  }
  function evidence() {
    const rows = data.rows.map(row => record(
      `${clock(row.at[0])} · 第 ${row.at[1]} 组　${lesson.signals[row.id] || rowNames[row.id]} <small>${row.id}</small>`,
      rowText(row) + fold('原始字段', `<p class="muted" style="overflow-wrap:anywhere">${esc(JSON.stringify(row.data))}</p>`)
    )).join('');
    return `<details class="evidence" id="evidence"><summary>查看记录 · ${data.rows.length} 条</summary>
      <p class="muted">TWR-01 · TF1 · 红方 · 截至 ${state === 'review' ? clock(lesson.through) : clock(lesson.at)} · 组内无先后</p>${rows}</details>`;
  }
  function frame() {
    const watch = state === 'watch';
    const paused = state === 'paused';
    const replay = state === 'replay';
    const inReview = state === 'review';
    const title = paused ? '已暂停' : watch ? '观看中' : replay ? '原局已暂停' : inReview ? '原题已暂停' : '自动暂停';
    const at = intro() ? 756000 : lesson.at;
    const scene = watch && q === 'T1' ? '观看片段' : lesson.scene;
    return `<section class="stage" aria-label="红方观看区">
      <div class="bar"><span class="eyebrow">红方</span><h2>${scene}</h2><span class="spacer"></span><span class="clock">${inReview ? '原题 ' : ''}${clock(at)}</span></div>
      <div id="field"></div>
      ${inReview && q === 'T1' ? '<p class="muted">揭晓后可查看至 12:20 的记录。' + original() + '</p>' : ''}
      <div class="transport">${button('watch', paused ? '继续播放' : watch ? '暂停' : '重看', 'icon', watch || paused || replay ? '' : 'disabled')}
        <div class="timeline" aria-hidden="true"><i></i></div><strong>${title}</strong><small>第 1 组</small></div>
      <div class="tools">${!watch && !paused && !replay ? button('inspect', '查看记录', 'quiet') + mainControls() : ''}
        ${inReview ? button('back', '回原题', 'quiet') : ''}
        ${state === 'open' ? button('write', '去作答', 'quiet') : ''}
        ${replay ? button('resume', '返回练习', 'primary') : ''}</div>
      ${!watch && !paused ? evidence() : ''}
    </section>`;
  }
  function drawField() {
    if (q === 'T2') return drawObservations();
    const editing = state === 'open';
    const comparing = state === 'review' && review.tab !== 'branch';
    const row = comparing && review.table.rows.find(r => r.id === review.active);
    const token = page;
    Field.mount($('#field'), {
      grid: fact('t.grid'), crew: fact('t.crew'),
      selected: editing ? draft : state === 'locked' ? attempt.receipt.answer.cell || null : null,
      origin: comparing ? data.origin : null,
      originAt: comparing ? data.rows.find(r => r.id === 't.order')?.at : null,
      sites: comparing ? review.table.rows.map(({id, cell, status}) => ({id, cell, status})) : [],
      active: comparing ? review.active : null,
      path: row && row.status === 'pass' ? row.path : [],
      area: row && row.status === 'pass' ? row.area : [],
      reachable: comparing ? review.table.reachable : [],
      mode: editing ? 'pick' : comparing ? review.moving ? 'move' : 'compare' : 'read',
      view,
      onView: v => { if (page === token) view = v; },
      onPick: xy => {
        if (page !== token) return;
        if (editing) {
          draft = xy;
          $('#choice').value = 'site';
          syncChoice();
          redrawMap();
          announce('草稿位置 ' + coord(xy) + '，尚未提交。');
        } else if (comparing && review.moving) moveTo(xy);
      },
      onSelect: id => {
        if (page !== token || !comparing || review.moving) return;
        review.active = id;
        refresh('[data-cell][tabindex="0"]');
      },
    });
  }
  function redrawMap() {
    const focus = $('#field').contains(document.activeElement);
    page++;
    $('#field').replaceChildren();
    drawField();
    if (focus) $('[data-cell][tabindex="0"]')?.focus({preventScroll: true});
  }

  function input(name, label, hint, attrs = '') {
    return `<label>${label}<input id="${name}" name="${name}" placeholder="${hint}" maxlength="180" required ${attrs}></label>`;
  }
  function brief() {
    if (q === 'T2') return `<p class="lead">红方打算先查 (5,1)，再决定是否追加投入。只核对时间，恰好在截止时完成也算按时。</p>
      ${stats([['核查', '12 秒'], ['下令', '2 秒'], ['切换', fact('t.check').switch_ms / 1000 + ' 秒']])}
      <p class="muted">从 12:40 起算，截止 12:56。观察员和新预算都待核。</p>`;
    return `<p class="lead">从 (1,3) 调一名工人。准备 2 秒，每步 1 秒，建造 6 秒。可先查、暂缓或不投入。</p>
      ${stats([['完工截止', '12:20'], ['库存 / 已锁', '100 / 20'], ['建造需', '60']])}
      <p class="muted">从 12:04 起算，恰好完成也算按时。只能上下左右走，阻挡格不可进，起点和作业点不能建。</p>`;
  }
  function form() {
    const choices = Object.entries(lesson.choices).map(([k, label]) => `<option value="${k}">${label}</option>`).join('');
    const signals = Object.entries(lesson.signals).map(([id, name]) =>
      `<label class="check"><input type="checkbox" name="signals" value="${id}">${name}</label>`).join('');
    return head('轮到你判断 · ' + lesson.type, lesson.title) + brief() + `
      <form id="answer" class="stack" novalidate autocomplete="off">
        ${input('goal', '你的目标', '这次想达成什么？')}
        <fieldset><legend>当时的依据 · 至少选一项</legend><div class="checks">${signals}</div></fieldset>
        <label>你的选择<select id="choice" name="choice" required><option value="">${q === 'T1' ? '请选择或直接点图' : '请选择'}</option>${choices}</select></label>
        ${q === 'T1' ? '<div id="location" hidden><p id="picked" class="note"></p>' + button('pick', '返回地图选点') + '</div>' : ''}
        <div id="other" hidden>${input('otherText', '另拟方案', '具体做法')}</div>
        ${input('reason', '理由', '哪些条件影响了选择？')}
        ${input('action', '拟执行动作', '谁在什么时候做什么？')}
        <div class="pair">${input('check', '复查', '何时再核什么？')}${input('exit', '退出条件', '什么情况下停止？').replace('id="exit"', 'id="stop"')}</div>
        <div id="missing" class="pair" hidden>${input('gap', '依据缺口', '还缺什么？')}${input('fallback', '保底', '未补证时怎么办？')}</div>
        ${input('confidencePct', '答前信心 (%)', '0 至 100 的整数', 'inputmode="numeric"')}
        ${check('lost', '模拟提交后丢失回执')}
        <div id="error" class="error" role="alert"></div>
        <button type="submit" id="submit" class="primary">提交并锁定</button>
        <small class="muted">只在当前页保留。提交后先核回执，再另行申请讲评。</small>
      </form>
      <dialog id="discard"><h2>离开练习？</h2><p>未提交的草稿将清除。</p>
        <div class="actions">${button('cancel-exit', '继续作答')}${button('confirm-exit', '清除并退出', 'primary')}</div></dialog>`;
  }
  function syncChoice() {
    const c = $('#choice').value;
    if ($('#location')) $('#location').hidden = c !== 'site';
    if (c !== 'site') draft = null;
    if ($('#picked')) $('#picked').textContent = draft ? '草稿位置 ' + coord(draft) : '请先在图上选一格。';
    $('#other').hidden = c !== 'other';
    $('#missing').hidden = !['insufficient', 'abstain'].includes(c);
    $('#action').placeholder = ({check: '先查什么？', keep: '留给什么用途？', defer: '等到何时？', decline: '为何这次不投入？'})[c]
      || '谁在什么时候做什么？';
    $('#error').textContent = '';
  }

  function submit() {
    if (state !== 'open' || attempt.receipt) return;
    const f = new FormData($('#answer'));
    const val = n => String(f.get(n) ?? '').trim();
    const fail = (key, message) => {
      const field = $(key);
      const error = $('#error');
      const section = field.closest('fieldset') || field.closest('label') || field;
      section.before(error);
      error.textContent = message;
      field.setAttribute('aria-invalid', 'true');
      field.setAttribute('aria-describedby', 'error');
      field.focus();
      error.scrollIntoView({block: 'nearest'});
    };
    $('#answer').querySelectorAll('[aria-invalid]').forEach(el => {
      el.removeAttribute('aria-invalid');
      el.removeAttribute('aria-describedby');
    });
    const answer = {goal: val('goal'), signals: f.getAll('signals'), choice: val('choice')};
    if (!answer.goal) return fail('#goal', '请先写下你的目标。');
    if (!answer.signals.length || answer.signals.some(id => !Object.hasOwn(lesson.signals, id)))
      return fail('[name="signals"]', '请勾选至少一条当时依据。');
    if (!Object.hasOwn(lesson.choices, answer.choice)) return fail('#choice', '请选择一种判断。');
    if (answer.choice === 'site') {
      if (!inGrid(draft)) return fail('#pick', '请先在地图上选择一格。');
      answer.cell = draft.slice();
    }
    const fields = {reason: '理由', action: '拟执行动作', check: '复查条件', exit: '退出条件'};
    if (answer.choice === 'other') {
      if (!val('otherText')) return fail('#otherText', '请填写另拟方案。');
      answer.otherText = val('otherText');
    }
    if (['insufficient', 'abstain'].includes(answer.choice)) Object.assign(fields, {gap: '依据缺口', fallback: '保底做法'});
    for (const [key, label] of Object.entries(fields)) {
      if (!val(key)) return fail('[name="' + key + '"]', '请填写' + label + '。');
      answer[key] = val(key);
    }
    const confidence = val('confidencePct');
    if (!/^\d{1,3}$/.test(confidence) || Number(confidence) > 100)
      return fail('#confidencePct', '信心须填写 0 至 100 的整数。');
    const lost = $('#lost').checked;
    attempt.receipt = {id: 'R' + number(), answer, confidence: Number(confidence)};
    draft = null;
    render('pending');
    if (!lost) defer(350, lookup);
  }
  function lookup() {
    if (state !== 'pending' || !attempt.receipt) return;
    attempt.confirmed = true;
    render('locked');
  }
  function receipt(r = attempt.receipt) {
    const a = r.answer;
    return record(`回执 ${r.id} · ${lesson.choices[a.choice]} ${a.cell ? coord(a.cell) : ''} · 信心 ${r.confidence}%`,
      esc(a.reason)) + fold('查看锁定答卷',
      record('目标', esc(a.goal)) + record('依据', a.signals.map(k => lesson.signals[k]).join('、'))
      + (a.otherText ? record('另拟方案', esc(a.otherText)) : '')
      + record('行动', esc(a.action)) + record('复查', esc(a.check)) + record('退出', esc(a.exit))
      + (a.gap ? record('依据缺口', esc(a.gap)) + record('保底', esc(a.fallback)) : ''));
  }
  function locked() {
    return head('回执已确认', '已锁定，首答不再更改') + receipt() + `
      <div class="stack">${check('deny', '模拟未获讲评许可')}${check('late', '模拟讲评回复延迟 1.5 秒')}
      ${button('reveal', '申请揭晓', 'primary')}
      <p class="muted">本次复习只在本机模拟授权，获准后另开讲评范围。</p></div>`
      + fold('回看题面', brief());
  }
  function reveal() {
    if (state !== 'locked' || !attempt.confirmed || !attempt.receipt) return;
    if ($('#deny').checked) return announce('已锁定，暂不能查看讲评。', true);
    const grant = () => {
      if (state !== 'locked' || !attempt.confirmed || !attempt.receipt) return;
      attempt.seen = true;
      frozenView = view;
      view = null;
      review = {
        gate: {phase: 'review', confirmed: attempt.confirmed, revealAllowed: true,
          contentAllowed: true, exposureRecorded: attempt.seen},
        tab: 'compare', active: 'C', cap: '高', goal: 'balanced', delay: 0, moves: {},
        history: [], moving: false, duty: undefined, cost: undefined, edit: 0, switchMs: fact('t.check')?.switch_ms ?? 0, report: 'unknown',
      };
      render('review');
    };
    if ($('#late').checked) {
      $('#reveal').disabled = $('#late').disabled = $('#deny').disabled = true;
      announce('正在等待讲评许可…');
      defer(1500, grant);
    } else grant();
  }

  function inGrid(xy) {
    return Array.isArray(xy) && xy.length === 2 &&
      xy.every((n, i) => Number.isInteger(n) && n >= 0 && n < fact('t.grid').size[i]);
  }
  function moveTo(xy) {
    if (!inGrid(xy)) return announce('落点须在图内，x 为 0 至 8，y 为 0 至 6。', true);
    const id = review.active;
    review.history.push({id, moves: {...review.moves}});
    const base = data.sites.table[id].cell;
    if (coord(base) === coord(xy)) delete review.moves[id];
    else review.moves[id] = xy.slice();
    review.edit++;
    review.moving = false;
    refresh('#move');
    const r = review.table.rows.find(r => r.id === id);
    announce(id + ' 副本 ' + coord(xy) + '，' + r.reason + '。', r.status === 'fail');
  }

  const goals = {balanced: '均衡', growth: '发展优先'};
  const caps = {high: '高', medium: '中', low: '低', unknown: '未知'};
  function assessment() {
    const a = attempt.receipt.answer;
    if (q === 'T2') {
      const originalTime = Lab.probe(fact('t.check').switch_ms);
      if (['check', 'tooLate'].includes(a.choice)) {
        const correct = (a.choice === 'check') === (originalTime.status === 'pass');
        return `原题${slack(originalTime.slack)}。你的时间判断与原题计算${correct ? '相符' : '不符'}。人员与预算另核。`;
      }
      if (a.choice === 'insufficient') return '题设时间足以核算，缺的是观察员与预算依据。';
      return '未明确判断时间。保留你的行动取舍，不代填时间判断。';
    }
    if (a.cell) {
      const point = Lab.point(a.cell);
      return `原题 ${coord(a.cell)} · ${point.status === 'pass'
        ? point.steps + ' 步，预计 ' + clock(point.finish) + ' 完工，' + slack(point.slack)
        : point.reason}。只按题设核条件。`;
    }
    if (['keep', 'decline'].includes(a.choice))
      return '不建造，当前可用 80。保留仍可复查，本次不投入则结束。两者没有可比收益分。';
    return '你的选择需要补查执行条件。缺少证据的行动不代填收益或结论。';
  }
  function rankText() {
    const t = review.table;
    if (review.delay) return '开动晚 1 秒，原教学分失效。';
    if (Object.keys(review.moves).length) return '副本已移格，停止四点排名。';
    if (!t.leader) return '未定负荷上限，个人选择待核。';
    const r = t.rows.find(r => r.id === t.leader);
    return `上限${review.cap} · ${r.id} 以 ${r.score} 分居首`;
  }
  function comparison() {
    const {table: t, active, moving, delay, goal, cap} = review;
    const chosen = t.rows.find(r => r.id === active);
    const cards = t.rows.map(r => {
      const status = r.status === 'fail' ? '不可建' : r.eligible === false ? '超出负荷' :
        r.eligible === null ? '执行待核' : '可承担';
      return button('site-' + r.id, `<strong>${r.id}　${coord(r.cell)}</strong>
        <span>${r.score == null ? '无评分' : r.score + ' 分'} · ${status}</span>
        <small>1 人 · 需 60 · ${r.load ? r.load + '负荷' : '负荷待核'}</small>
        <small>最晚开动 ${clock(r.latest)}</small>`, 'site', 'aria-pressed="' + (active === r.id) + '"');
    }).join('');
    const controls = `<div class="chips">目标 ${Object.entries(goals).map(([id, name]) => toggle('goal-' + id, name, goal === id)).join('')}</div>
      <div class="chips">负荷上限 ${Object.entries(caps).map(([id, name]) => toggle('cap-' + id, name, cap === name)).join('')}</div>`;
    const move = moving ? `<div class="stack"><strong>点图移动 ${active} 副本，或输入坐标</strong>
      <div class="pair">${input('x', 'x · 0–8', '横坐标', 'inputmode="numeric"')}${input('y', 'y · 0–6', '纵坐标', 'inputmode="numeric"')}</div>
      <div class="actions">${button('place', '确认落点', 'primary')}${button('cancel', '取消移动')}</div></div>` :
      button('move', '移动副本', 'primary');
    return `<p class="note">原局 · ${original()}</p>${controls}
      <div id="result" role="status"><strong>${rankText()}</strong>
      <p class="muted">${t.valueLeader ? '只比局面，' + t.valueLeader + ' 的分数最高。' : ''}手设教学分仅限同条件四点，不代表胜率。</p></div>
      <div class="sites">${cards}</div>
      <p class="muted">选一张卡看路线与覆盖。四个位置是互斥假设，同一工人不能兼岗。</p>
      <div class="actions">${move}${button('undo', '撤销移格', '', review.history.length ? '' : 'disabled')}</div>
      ${detail(chosen)}
      <div class="chips">${toggle('delay', '晚 1 秒开动', delay)}</div>
      ${stats([['可通行', t.walk + ' 格'], ['可选址', t.site + ' 格'], ['按时可试', t.onTime + ' 格']])}
      <p class="muted">假设 ${clock(lesson.at + delay)} 开动，${t.equal} 格恰好按时。${delay ? '原先等时的 6 格都晚 1 秒。'
        : '另有 44 个按时格没有同口径教学分。'}全部做法不强排。</p>
      ${fold('先查、保留或不投', '<p>先查与缓建需补核耗时和人员。保留可用 80，最晚 12:11 还能复查一步格。本次不投入则结束。缺收益和机会成本证据，无法与建造同表计分。</p>')}`;
  }

  function detail(r) {
    const changed = Object.hasOwn(review.moves, r.id);
    const title = `<h2>${r.id} ${changed ? '副本' : '假设'} ${coord(r.cell)}</h2>`;
    if (r.status !== 'pass') return title + `<p class="error">${r.reason}。仅留草图，未占用资源。请移动或撤销。</p>`;
    const delta = changed ? `<p>相对 ${r.id} 起始点，新增 ${r.gained.length} 格，失去 ${r.lost.length} 格。评分与负荷待核。</p>
      ${fold('查看区域差异', record('新增', cells(r.gained)) + record('失去', cells(r.lost)))}` : '';
    const contributions = r.values ? fold('核对五项加权 · ' + goals[review.goal],
      data.sites.features.map((f, i) => record(f, `${r.values[i]} × ${review.table.weights[i]}% = ${r.values[i] * review.table.weights[i] / 100}`)).join('')
      + `<strong>合计 ${r.score} 分</strong><p>来源为教学四点表，分项由人工设定。</p>`) : '';
    const advice = changed ? '重新核查工地，补齐该格的独立评价。' : {
      A: '若必须覆盖作业点，另查其他落点。',
      B: '出发前核两条等长路线，受阻后重新求路。',
      C: '工人另有任务时，先核释放时间。',
      D: '若要求撤出，先补退路和接应依据。',
    }[r.id];
    return title + `
      ${stats([['最短路', r.steps + ' 步'], ['预计到达', clock(r.arrive)], ['预计完工', clock(r.finish)]])}
      <p>${slack(r.slack)} · 作用域 ${r.area.length} 格 · 覆盖作业点 ${cells(r.jobs)}。</p>${delta}
      ${fold('查路径、占用与退出', record('示意路线 · 等长共 ' + r.ways + ' 条', r.path.map(coord).join(' → '))
        + record('作用域 · 含受阻格', cells(r.area))
        + record('复核', '占地一格。进场前再查工地，假设开动后可用 20。最后一步只示到达方向，实际入口、退路及对手反应未知。' + advice))}
      ${contributions}`;
  }

  function why() {
    const t = review.table;
    const changed = review.delay || Object.keys(review.moves).length;
    const [a, , c] = t.rows;
    const timing = changed ? '条件已改，旧比较已撤下。请返回比较页核新路线和时限。'
      : `同从 12:04 开动，A 走 ${a.steps} 步，${clock(a.finish)} 完工。C 走 ${c.steps} 步，${clock(c.finish)} 才完工。“C 比 A 更早”不成立，及时分不能代替计时。`;
    const weights = changed ? '当前条件不再满足原四点评分范围。'
      : review.goal === 'growth' ? '保持发展占 60%，D 的发展分为 97。改权重不改变施工用时。'
      : review.cap === '中' ? 'C 需要高负荷，超过本次上限。B 只需中负荷，能承担的四点方案里以 B 为先。'
      : '均衡目标把五项各计 20%。负荷上限只筛执行能力，工人和库存相同。';
    return `<p class="badge">静态规则讲解 · 未调用模型</p>
      ${record('当时依据', 't.signal、t.grid、t.crew、t.stock · 红方 12:04。库存 100 扣已锁 20 后余 80，若建造再占 60，余 20。')}
      ${record('你的判断', assessment())}
      ${record('计算 · ' + rankText(), weights)}
      ${record('反例 · 分高就更早建成吗？', timing)}
      ${fold('原局选了哪里？', '<p>' + original() + '</p>')}
      ${record('未知与复查', '施工结果、替代用途及对手行动均无证据。先核人手和通路，受阻则改案或保留。')}`;
  }

  function branch() {
    // 未选择与收到“无需值守”报告是不同的状态。预约题采用另一份独立库存。
    const b = review.duty === undefined ? null : Lab.branch(review.duty);
    const budget = review.cost === undefined ? null : Lab.budget(review.cost);
    const result = !b ? '尚未选择值守条件，不预占人手或建造款。'
      : b.status === 'unknown' ? '报告未到，不预占人手。最迟 12:08 核实，逾时改查近点。'
      : `拟于 ${clock(b.start)} 开动，${clock(b.finish)} 完工，${slack(b.slack)}。`
        + (b.status === 'fail' ? `拒绝占用。可另查 A，预计 ${clock(b.alternativeFinish)} 完工，或保留。` : '假设开动后工人占用至完工。');
    return `<p class="badge">独立假设 · 不写回原局</p>
      <h2>先保留，再试原题 C</h2>
      <p>从 12:04 等到 12:06，不绑定工人。若起点临时需要值守，等任务结束才开动。此处用原坐标 (5,3)，不沿用移格与晚开动设置。</p>
      <div class="chips">${[[0, '无需值守'], [2000, '值守 2 秒'], [2001, '多 1 毫秒'], [null, '未收到']].map(([d, label]) =>
        toggle('duty-' + (d ?? 'unknown'), label, d === review.duty)).join('')}</div>
      <p class="note" id="outcome">${result} 本支余 ${b?.remaining ?? (fact('t.stock').stock - fact('t.stock').locked)}。</p>
      <p class="muted">若工人已在途中，值守将冲突。取消与返程条件未知，应退回分叉重选。</p>
      ${button('rollback', '退回分叉，重选值守条件')}
      <h2>另题 · 两笔预约能并行吗？</h2><p>只算独立教学库存。100 中共同锁定 20，左支要 60。改变右支需求，观察单走与并行的差别。</p>
      <div class="chips">${[60, 20].map(n => toggle('cost-' + n, '右支需 ' + n, n === review.cost)).join('')}</div>
      <div id="budget-outcome">${budget ? stats([['只走左支', '余 ' + budget.exclusive[0]], ['只走右支', '余 ' + budget.exclusive[1]],
        ['并行', budget.joint < 0 ? '缺 ' + -budget.joint : '余 ' + budget.joint]])
        + '<p>' + (budget.joint < 0 ? '超支，拒绝联合，原两支各自不变。' : '刚好可行。撤右支后，只走左支仍余 20。')
        + '共同锁定只扣一次，互斥路径的余额不能相加。</p>'
        : '<p class="note">尚未预约，扣除共同锁定后余 80。请选择右支需求。</p>'}</div>
      ${button('rollback-budget', '退回预约前，重选需求')}`;
  }

  // T2 是另一授权片段。仅用位置卡，既不重建 T1 的格图，也不把查见地点当成工人轨迹。
  function drawObservations() {
    const left = fact('t.leave');
    const seen = fact('t.seen');
    const task = fact('t.check');
    const card = (tag, title, body) => `<div class="card"><div class="eyebrow">${tag}</div>
      <h2>${title}</h2><p>${body}</p></div>`;
    $('#field').innerHTML = `<div class="checkboard">
      ${card('12:36 · 已见', '主金 ' + coord(left.cell), left.people + ' 人离开。去向与原因未明。')}
      ${task ? card('12:40 · 待核', '替代点 ' + coord(task.candidate), '是否先查这里？另一处 ' + coord(task.other) + ' 未核实。') : ''}
      ${seen ? card('揭晓后可见 · 12:52', '现场观察 ' + coord(seen.cell), '这一刻看到 ' + seen.people + ' 人。另一处仍未知。') : ''}
      <p class="muted">只列红方获准观察的地点，位置之间没有已知轨迹。</p></div>`;
  }
  function timePanel() {
    const d = fact('t.check'), seen = fact('t.seen');
    const {switchMs, report} = review;
    const timing = Lab.probe(switchMs);
    const seconds = switchMs / 1000;
    const overtime = timing.status === 'fail';
    const amount = (d.check_ms + d.issue_ms + switchMs) / 1000;
    const equation = `12 ＋ 2 ＋ ${seconds} ＝ ${amount} 秒，${slack(timing.slack)}。`;
    const snapshot = `揭晓后可见 · 12:52 在 ${coord(seen.cell)} 看到 ${seen.people} 人。另一处 ${coord(d.other)} 仍未知。`;
    const reports = {busy: '有人', empty: '无人', unknown: '未核实'};
    if (review.tab === 'branch') {
      const actions = {
        busy: '复核追加的理由和派人条件。不能凭这条报告确认人员身份。',
        empty: '再查另一点前须重核时间。原核查耗时不能套用到别处。',
        unknown: '先暂停追加，等可信报告或改查可验证的地点。'
      };
      return `<p class="badge">独立假设 · 不代表实际所见</p><h2>改变核查报告</h2>
        <p>沿用比较页切换 ${seconds} 秒的假设。${equation}</p>
        <div class="chips">${Object.entries(reports).map(([key, label]) =>
          toggle('report-' + key, label, key === report)).join('')}</div>
        <p class="note" id="outcome">${overtime ? '时限已过，撤销该时序。无论报告如何都先保留，回比较页重选。' : actions[report]}</p>
        <p class="muted">切换已完成时，最晚须在 12:54 开始下令。人员与预算未核，不作任何新增承诺。</p>`;
    }
    if (review.tab === 'why') return `<p class="badge">静态规则讲解 · 未调用模型</p>
      ${record('原题判断', assessment())}
      ${record('计算 · t.check', '原题给 16 秒。核查需 12 秒，下令需 2 秒，切换最多用 2 秒。当前试算为 ' + equation)}
      ${record('查后续 · t.seen', snapshot)}
      ${record('反例 · 能说现场有人吗？', '仅看 12:52 的 (5,1)，当时记录' + (seen.people > 0 ? '支持' : '反驳') + '“这里有人”。')}
      ${record('未知 · t.leave', '五人离开主金只证明当时离开。身份、去向、转采和原因都未证实。')}`;
    return `<p class="note">${snapshot}</p>
      <h2>换线要用多久？</h2>
      <div class="chips">${[0, 2000, 3000].map(ms => toggle('switch-' + ms, ms / 1000 + ' 秒' + (ms === d.switch_ms ? ' · 原题' : ''), ms === switchMs)).join('')}</div>
      <p class="big" id="result">${equation}</p>
      ${stats([['可用窗口', '16 秒'], ['预计下令完毕', clock(timing.finish)], ['最晚开动', clock(timing.latest)]])}
      <p class="${overtime ? 'error' : 'success'}">${overtime
        ? '已经来不及。撤销按时方案，先保留。改查近点要重核耗时。'
        : '只通过时间检查，观察员与新预算仍未知。不能据此安排实际投入。'}</p>
      ${record('对照原答', assessment())}
      <p class="muted">改变切换时间只试算假设，不会改动原题和现场记录。</p>`;
  }
  function reviewPanel() {
    if (q === 'T1') review.table = Lab.compare({goal: review.goal, cap: review.cap === caps.unknown ? 'unknown' : review.cap, delay: review.delay, moves: review.moves});
    const tabs = {compare: '比较', why: '讲评', branch: '推演'};
    const body = q === 'T2' ? timePanel() : review.tab === 'compare' ? comparison() : review.tab === 'why' ? why() : branch();
    return head('已揭晓 · 复习 ' + number(), '比较你的选择') +
      '<div class="tabs">' + Object.entries(tabs).map(([id, label]) => toggle(id, label, id === review.tab)).join('') + '</div>'
      + body + fold('对照本次作答', receipt() + '<p>' + assessment() + '</p>')
      + (number() > 1 ? fold('查看首次锁答', receipt(book[q][0].receipt)) : '')
      + `<div class="actions">${button('redo', '另开复习')}
         ${q === 'T1' ? button('next', '打开下一问', 'primary') : button('first', '回首题复习', 'primary')}</div>`;
  }

  function panel() {
    switch (state) {
      case 'watch': return head('正在观看', '红方视角') + '<p class="lead">遇到可判断的信号将自动暂停。</p>';
      case 'paused': return head('无声暂停', '12:36　红方视角') + '<p>当前停在第 1 组，继续播放后再查看接下来的信号。</p>';
      case 'open': return form();
      case 'pending': return head('等待回执', '尚未确认') + '<p>提交请求已发出。查到原回执前，不能重新提交或查看讲评。</p>'
        + button('lookup', '查原回执', 'primary');
      case 'locked': return locked();
      case 'review': return reviewPanel();
      case 'replay': return head('已回到原局 · 无声暂停', clock(lesson.at) + '　红方视角')
        + '<p class="lead">第 1 组 · 仅回看原锚，后续内容未开放。</p>' + brief();
    }
  }
  function render(next, focus = '#prompt') {
    epoch++;
    page++;
    if (next === 'unavailable' && state !== 'unavailable') restartIntro = intro();
    state = next;
    if (next !== 'review') review = null;
    if (next !== 'open') draft = null;
    app.dataset.state = state;
    if (next === 'unavailable') {
      draft = view = frozenView = data = null;
      anchors.clear();
      delete app.dataset.question;
      app.innerHTML = `<main class="shell"><section class="desk">${head('访问已中止', '当前内容不可用')}
        <p>已关闭当前画面。重新打开时核对模拟许可和回执。</p>${button('reopen', '重新发现并打开', 'primary')}</section></main>`;
      $('#reopen').focus();
      return;
    }
    app.dataset.question = q;
    data = project();
    if (!data) return render('unavailable');
    app.innerHTML = `<header class="mast"><div class="brand"><span class="logo" aria-hidden="true"></span><span>帝国学院</span></div>
      <span class="crumb">决策复盘</span><span class="spacer"></span><span class="badge">原创合成 · 离线复习</span>
      ${button('revoke', '模拟撤权', 'quiet')}</header>
      <main class="shell">${frame()}<section class="desk" aria-label="决策练习">
      <div id="status" role="status" tabindex="-1"></div>${panel()}</section></main>`;
    drawField();
    const target = $(focus) || $('#prompt');
    target.focus({preventScroll: true});
    if (focus === '#prompt' || focus === '#resume') window.scrollTo(0, 0);
    else {
      const bounds = target.getBoundingClientRect();
      if (bounds.top < 0 || bounds.bottom > window.innerHeight) target.scrollIntoView({block: 'nearest'});
    }
  }
  function refresh(focus) { render('review', focus); }
  function announce(text, error = false) {
    const el = $('#status');
    el.className = error ? 'error' : 'success';
    el.textContent = text;
    if (error) el.focus();
  }
  function exit() {
    const anchor = anchors.get(q);
    view = anchor?.view ?? null;
    frozenView = null;
    render('replay', anchor?.focus ?? '#resume');
  }
  function resume() {
    if (state === 'unavailable' && restartIntro) return startWatch(watchingReplay);
    anchors.set(q, {view, focus: '#resume'});
    frozenView = null;
    render(attempt.confirmed ? 'locked' : attempt.receipt ? 'pending' : 'open');
  }
  function reviewAction(id) {
    const r = review;
    if (id === 'back') {
      view = frozenView;
      return render('locked');
    }
    if (id === 'redo') return openLesson(q, false);
    if (id === 'next' && q === 'T1') return openLesson('T2');
    if (id === 'first' && q === 'T2') return openLesson('T1', false);
    if (['compare', 'why', 'branch'].includes(id)) {
      r.tab = id;
      r.moving = false;
    } else if (id.startsWith('switch-')) r.switchMs = Number(id.slice(7));
    else if (id.startsWith('report-')) r.report = id.slice(7);
    else if (id.startsWith('goal-')) r.goal = id.slice(5);
    else if (id.startsWith('cap-')) r.cap = caps[id.slice(4)];
    else if (id.startsWith('site-')) {
      r.active = id.slice(5);
      r.moving = false;
    } else if (id === 'delay') {
      r.delay = r.delay ? 0 : 1000;
      r.moving = false;
      r.edit++;
    } else if (id === 'move') {
      r.moving = true;
      return refresh('[data-cell][tabindex="0"]');
    } else if (id === 'cancel') {
      r.moving = false;
      return refresh('#move');
    } else if (id === 'place') {
      const names = ['#x', '#y'];
      return moveTo(names.map(k => /^\d+$/.test($(k).value.trim()) ? Number($(k).value) : NaN));
    } else if (id === 'undo' && r.history.length) {
      const prev = r.history.pop();
      r.moves = prev.moves;
      r.active = prev.id;
      r.moving = false;
      r.edit++;
      return refresh('#move');
    } else if (id.startsWith('duty-')) r.duty = id === 'duty-unknown' ? null : Number(id.slice(5));
    else if (id.startsWith('cost-')) r.cost = Number(id.slice(5));
    else if (id === 'rollback') r.duty = undefined;
    else if (id === 'rollback-budget') r.cost = undefined;
    else return;
    refresh('#' + id);
  }

  app.addEventListener('submit', e => {
    e.preventDefault();
    if (e.target.id === 'answer') submit();
  });
  app.addEventListener('change', e => {
    if (e.target.id !== 'choice' || state !== 'open') return;
    syncChoice();
    if (q === 'T1') redrawMap();
  });
  app.addEventListener('click', e => {
    const b = e.target.closest('button');
    if (!b || !app.contains(b) || !b.id || b.disabled || b.closest('#field')) return;
    const id = b.id;
    if (id === 'revoke') return render('unavailable');
    if (id === 'reopen' || id === 'resume') return resume();
    if (id === 'watch') {
      if (state === 'watch') return intro() ? pauseIntro() : arrive();
      if (state === 'paused') return startWatch(watchingReplay, true);
      if (state === 'replay') return startWatch(true);
    }
    if (id === 'inspect') {
      const details = $('#evidence');
      details.open = !details.open;
      return details.open ? $('#evidence summary').focus() : b.focus();
    }
    if (id === 'exit') {
      if (state === 'open' && [...new FormData($('#answer')).values()].some(v => v.trim())) return $('#discard').showModal();
      return exit();
    }
    if (id === 'confirm-exit') return exit();
    if (id === 'cancel-exit') return $('#discard').close();
    if (id === 'write') return $('#goal').focus();
    if (id === 'pick') return $('[data-cell][tabindex="0"]')?.focus();
    if (id === 'lookup') return lookup();
    if (id === 'reveal') return reveal();
    if (state === 'review') reviewAction(id);
  });
  app.addEventListener('keydown', e => {
    if (e.repeat && ['Enter', ' '].includes(e.key) && e.target.closest('button')) e.preventDefault();
    if (e.key === 'Escape' && !e.defaultPrevented && review?.moving) {
      e.preventDefault();
      reviewAction('cancel');
    }
  });
  // 浏览器回退缓存只保留安全入口。重新发现不沿用旧图、旧草稿或后验投影。
  window.addEventListener('pagehide', () => render('unavailable'));
  window.addEventListener('pageshow', e => { if (e.persisted) render('unavailable'); });
  openLesson('T1');
})();
