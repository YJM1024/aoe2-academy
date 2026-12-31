(() => {
  'use strict';
  const { btn, esc } = UI;
  const east = { a: '甲', b: '乙', host: '主持', board: '公共屏' };
  const north = { c: '丙 · 原守卫', d: '丁 · 指挥', e: '戊 · 接替', team: '团队小结' };
  const pass = { a: 'A', b: 'B' };
  const rooms = { a1: '房一', a2: '房二', b2: '房二' };
  const label = (seat, room) => east[seat] + ' · ' + rooms[seat + room];
  const go = (seat, room, kind) => btn('切到' + label(seat, room), 'k.room.' + seat + room, kind);
  const swap = (seat, kind) => btn('切到' + (east[seat] || north[seat]), 'k.seat.' + seat, kind);
  const home = () => btn('返回我的学院', 'nav.home', 'secondary');
  const time = m => '19:' + String(m).padStart(2, '0');
  const style = `<style>
    .k-class { min-width:0; overflow-wrap:anywhere }
    .k-class .k-line,.k-class .k-tabs {display:flex;gap:8px;flex-wrap:wrap;align-items:center}
    .k-class .k-tabs {border-bottom:1px solid #dddcd1;padding-bottom:14px}
    .k-class .k-tab {font:inherit;font-size:14px;font-weight:600;cursor:pointer;border:1px solid #cad6cb;
      color:#255345;background:#fffefa;border-radius:10px;min-height:42px;padding:8px 14px}
    .k-class .k-tab[aria-pressed=true] {background:#164e40;color:white;border-color:#164e40;cursor:default}
    .k-class .k-tab:hover:not(:disabled) {border-color:#205641;background:#ebf3ec}
    .k-class .k-tab:focus-visible {outline:3px solid #ac721b;outline-offset:3px}
    .k-class .k-slab {border:1px solid #e5e4d8;border-radius:14px;padding:16px;background:#faf9f2;display:grid;gap:9px}
    .k-class .k-log {margin:0; padding:0; list-style:none}
    .k-class .k-log li {display:grid;grid-template-columns:3em minmax(0,1fr);gap:8px;padding:11px 0;border-top:1px solid #e7e6dc}
    .k-class .k-log b {color:#806021;font-variant-numeric:tabular-nums}
    .k-class .k-counts {display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
    .k-class .k-counts p {text-align:center;background:#f2f5ee;border-radius:12px;padding:12px 0;font-size:14px}
    .k-class .k-counts b {display:block;font-size:22px;color:#1c5547}
    .k-class .k-small {display:grid;gap:7px}
    .k-class .k-actions {display:flex;gap:9px;flex-wrap:wrap}
    .k-class .k-actions .btn {white-space:normal}
    .k-class .k-clock {font-variant-numeric:tabular-nums;color:#765516;background:#faf0d8;padding:6px 12px;border-radius:10px;font-weight:600}
    @media(max-width:540px){.k-class .k-tab {padding:8px 10px}.k-class .k-tabs {gap:6px}.k-class .k-tabs .mini{width:100%}}
  </style>`;
  function frame(k, title, roleNames, caption, body) {
    return `${style}<section class="stack k-class">
      <div class="between"><h1>${title}</h1><span class="k-clock">${caption}</span></div>
      <div class="k-tabs" role="group" aria-label="模拟身份切换">
        <span class="mini muted">同机模拟 · 切换视角</span>
        ${Object.entries(roleNames).map(([id, name]) =>
          `<button type="button" class="k-tab" data-act="k.seat.${id}" aria-pressed="${k.seat === id}" ${k.seat === id ? 'disabled' : ''}>${name}</button>`).join('')}
      </div>
      ${k.note ? `<p class="${k.refused ? 'warn' : 'notice'}" role="status">${esc(k.note)}</p>` : ''}
      ${body}</section>`;
  }

  // A single immutable answer per learner. Each room signs a reference to that answer.
  function startEast() {
    return { seat: 'a', room: 1, minute: 4, locks: {}, signs: {}, seen: {},
      drafts: { a: { scout: true, certain: true }, b: { scout: false, certain: false } } };
  }
  function counts(k) {
    const signed = key => Boolean(k.locks[key[0]] && k.signs[key] === k.locks[key[0]].id);
    const room1 = signed('a1'), room2 = signed('a2') && signed('b2');
    return { signed, room1, room2, ready: room1 && room2,
      closed: k.stopped ? 2 : Number(room1) + Number(room2),
      papers: Object.keys(k.locks).length, signs: Object.keys(rooms).filter(signed).length };
  }
  const question = `<div class="k-slab">
    <h3>第 8 秒，留不留前哨？</h3>
    <p>+0 看见对手第二处生产设施完工，未见队列或出兵。现有 100 木，锁定 30，原计划已付，无新收入。</p>
    <p>空闲斥候查东桥花 10 木，+8 回报或失视。另一队加固花 60 木、用 12 秒。内撤免费、用 5 秒。两队可同时行动，通路畅通。</p>
    <p>若两队敌军过桥或无法排除危险，须在 +20 前加固完或撤完，含当秒。确认安全可继续发展。</p>
  </div>`;
  function myAnswer(k) {
    const who = k.seat, draft = k.locks[who] || k.drafts[who];
    const plan = draft.scout
      ? '先查桥。安全就发展，遇敌加固共花 70 木，+20 完工。失视立刻撤，+13 撤完。'
      : '立即花 60 木加固。+8 查余工，正常 +12 完工。余工超过 12 秒或不明就撤，+13 撤完。';
    const claim = draft.certain
      ? '第二处已完工，说明对手已在两线持续出兵。'
      : '只能确认完工。设施可能闲置，要看连续产出才能判断是否持续出兵。';
    const editable = !k.locks[who] && !k.stopped;
    return `<div class="k-small">
      <div class="between"><h3>${editable ? '我的模拟草稿' : '我的原答'}</h3><span class="pill">答前信心 ${who === 'a' ? 90 : 60}%</span></div>
      <p><strong>依据</strong>　${claim}</p>
      <p><strong>调令</strong>　${plan}</p>
      ${editable ? `<div class="k-actions">${btn('换一条依据', 'k.claim', 'secondary')}${btn('换一条调令', 'k.plan', 'secondary')}</div>` : ''}
    </div>`;
  }
  function privateReview(k) {
    const l = k.locks[k.seat];
    return `<div class="panel stack">
      <p class="eyebrow">${east[k.seat]}的个人讲评 · 已核验回执 ${l.id} 与讲评许可</p>
      <h2>${l.certain ? '行动可行，依据需要补练' : '依据和调令均通过'}</h2>
      <p>${l.certain ? '完工不等于持续出兵。设想第二处一直闲置，眼前画面仍然相同。先找启动记录，再找连续产出。' : '你区分了完工与持续出兵。复查与退出条件明确，能在期限内行动。'}</p>
      <div class="notice">${l.scout
        ? '查桥并加固花 10＋60＝70 木，+8 再开工刚好 +20 完成。失视时撤退，+13 完成。'
        : '立刻加固花 60 木，正常 +12 完工，代价是无险也花了木材。+8 若进度不明就改撤，+13 完成。'}</div>
      ${myAnswer(k)}
      <p class="mini muted">本轮只计一卷。课后另做个人作业与复述，课堂复习不计独立迁移。</p>
      ${k.seen.a && k.seen.b ? '<p class="notice">本次课堂演示已完成。可回到题面或返回我的学院。</p>' : ''}
      <div class="k-actions">${swap(k.seat === 'a' ? 'b' : 'a')}${btn('返回题面', 'k.paper', 'secondary')}${home()}</div>
    </div>`;
  }
  function eastStudent(k, c) {
    const who = k.seat, key = who + k.room, lock = k.locks[who], signed = c.signed(key);
    if (k.review && k.released && k.seen[who]) return privateReview(k);
    const other = k.room === 1 ? 2 : 1;
    const head = `<div class="between"><h2>${label(who, k.room)} · 私页</h2><span class="pill">第 1 轮 · 已见复习</span></div>`;
    let controls;
    if (k.stopped) {
      controls = `<p class="warn">本轮已结束，未揭晓。关联作业暂停，请另约复习。</p>
        <p>${lock ? '已封存本人回执 ' + lock.id + '。' : '截止时未交，无卷无分。'}</p>
        <div class="k-actions">${!signed ? btn(lock ? '尝试补签' : '尝试迟交', 'k.late', 'secondary') : ''}${home()}</div>`;
    } else if (k.released) {
      controls = `<p class="notice">已统一揭晓。请用本人回执 ${lock.id} 申请个人讲评。</p>
        <div class="k-actions">${btn('查看讲评', 'k.review')}${swap('board', 'secondary')}</div>`;
    } else if (!lock) {
      controls = `<p class="mini muted">已填入本席示例，可切换依据和调令。请核对后锁答，锁定后不能修改。</p>
        ${myAnswer(k)}<div class="k-actions">${btn('确认锁答', 'k.lock')}</div>`;
    } else {
      const next = key === 'a1' ? go('b', 2) : key === 'b2' ? go('a', 2) :
        (!c.signed('a1') ? go('a', 1) : swap('host'));
      controls = `<div class="notice">已锁卷 · 本人回执 ${lock.id}　${time(lock.minute)}<br>
        ${who === 'a' ? '房一' + (c.signed('a1') ? '已签' : '待签') + ' · ' : ''}房二${c.signed(who + '2') ? '已签' : '待签'}。暂不能查看讲评。</div>
        <div class="k-actions">${signed ? next : btn('确认本房 · 签 ' + lock.id, 'k.sign')}
          ${signed ? btn('重传本房签认', 'k.sign', 'secondary') : btn('模拟错签', 'k.wrong', 'secondary')}</div>
        ${myAnswer(k)}`;
    }
    return `<div class="split"><div class="panel stack">${head}${!lock && !k.stopped ? question : ''}${controls}
      ${lock && !k.stopped ? `<details><summary>重看题面</summary>${question}</details>` : ''}</div>
      <aside class="panel stack"><h3>我的课堂</h3>
        <p>每人只交一卷，到每间房用同一张回执签认。签齐自动关房，主持统一揭晓后才能查看个人讲评。</p>
        <p class="mini muted">1 月 11 日 · 上海时间<br>收卷与签认从 19:04 起，19:12 截止。截止时刻不再受理。</p>
        ${who === 'a' ? btn('进入房' + (other === 1 ? '一' : '二'), 'k.room.a' + other, 'secondary') : ''}
        ${key === 'a2' && signed && c.signed('a1') && !k.stopped && !k.released ? '' : swap('host', 'secondary')}
      </aside></div>`;
  }
  function host(k, c) {
    const room = (name, keys, closed) => `<div class="k-slab">
      <div class="between"><h3>${name}</h3><span class="pill">${closed ? '已关 · 回执已收' : k.stopped ? '到期已关' : '开放中'}</span></div>
      ${keys.map(x => `<p>${east[x[0]]}　${c.signed(x) ? '已签' : k.locks[x[0]] ? '已锁 · 缺签' : '缺卷'}</p>`).join('')}</div>`;
    const first = ['a1', 'b2', 'a2'].find(key => !c.signed(key));
    let actions;
    if (k.stopped) {
      actions = `<p class="warn">到期后两房已关，仍缺 ${2 - c.papers} 卷、${3 - c.signs} 签。原轮停止揭晓，暂停关联作业，不能补签。</p>
        <div class="k-actions">${btn('申请统一揭晓', 'k.release', 'secondary')}${home()}</div>`;
    } else if (k.released) {
      actions = `<p class="notice">19:12 已统一揭晓 · 本轮仅登记一次。请切到学员私页，分别查看讲评。</p>
        <div class="k-actions">${go('a', 1)}${go('b', 2, 'secondary')}${swap('board', 'secondary')}</div>`;
    } else if (k.confirm) {
      actions = `<div class="warn">推进至 19:12 将关齐两房，缺项无法补交，本轮将停止揭晓。确认结束收卷？</div>
        <div class="k-actions">${btn('继续收卷', 'k.cancel')}${btn('确认到期关房', 'k.expire', 'danger')}</div>`;
    } else {
      actions = `<p>${first ? '仍缺签认。可切到相应学员继续，也可提前申请验证限制。' : '签认与关闭回执齐备。申请时会将课堂推进至 19:12，再核验资格并登记统一决定。'}</p>
        <div class="k-actions">${first ? go(first[0], first[1]) : ''}${btn('申请统一揭晓', 'k.release', first ? 'secondary' : 'primary')}
        ${first ? btn('推进至 19:12', 'k.deadline', 'ghost') : ''}</div>`;
    }
    return `<div class="panel stack"><div class="between"><h2>主持台 · 逐房核验</h2><span class="pill">受托 AI · 第 1 轮</span></div>
      <div class="k-counts"><p>锁卷<b>${c.papers}/2</b></p><p>签认<b>${c.signs}/3</b></p><p>关房<b>${c.closed}/2</b></p></div>
      <div class="grid2">${room('房一', ['a1'], c.room1)}${room('房二', ['a2', 'b2'], c.room2)}</div>
      ${actions}<p class="mini muted">1 月 11 日 · 题版 1 · 名单版 1 · 签齐自动关房。主持核验本轮各席本人原卷、两房关闭回执、全班资格与委托，仅查看进度。</p></div>`;
  }
  function eastView(k) {
    const c = counts(k);
    const board = `<div class="panel stack"><h2>东班 · 公共屏</h2>${k.stopped
      ? '<p>本轮已结束，请查看补课安排。</p>'
      : !k.released ? '<p>暂不能讲评。请在个人页面完成作答与签认，等待统一揭晓。</p>' + question
      : '<h3>若锁定量变为 31 木，还能先查再加固吗？</h3><p>可支 69 木，查桥后只剩 59，离加固还差 1 木。已派斥候时，遇险或失视就撤，+13 撤完。</p><p>回到原题锁定 30 木的条件，先查能在安全时省下 50 木。直接加固在 +12 完工，比查桥后加固的 +20 早 8 秒。</p>'}
      <div class="k-actions">${swap('host', 'secondary')}</div></div>`;
    return frame(k, '守东口 · 双房课堂', east, time(k.minute),
      k.seat === 'board' ? board : k.seat === 'host' ? host(k, c) : eastStudent(k, c));
  }
  function reject(k, msg) { k.note = msg; k.refused = true; }
  function eastAct(s, k, action, arg) {
    const c = counts(k), who = k.seat, key = who + k.room;
    if (action === 'room' && Object.hasOwn(rooms, arg)) {
      k.seat = arg[0]; k.room = Number(arg[1]); k.confirm = false; k.review = false;
    } else if (who === 'host' && !k.released) {
      if (action === 'release') {
        if (!c.ready || k.stopped) return reject(k, k.stopped
          ? '拒绝揭晓。到期关房不能补足缺项。' : '拒绝揭晓。请先核对缺卷、缺签或缺少关闭回执的房间。');
        k.minute = 12; k.released = true;
        s.statusText = '已统一揭晓 · 分别查看讲评';
      } else if (action === 'deadline' && !c.ready && !k.stopped) k.confirm = true;
      else if (action === 'cancel') k.confirm = false;
      else if (action === 'expire' && k.confirm && !c.ready) {
        k.confirm = false; k.minute = 12; k.stopped = true;
        s.statusText = '到期停揭 · 另约复习';
      }
    } else if (pass[who]) {
      const l = k.locks[who];
      if (k.stopped) return reject(k, '已到 19:12，本轮不再受理新交卷或签认。');
      if (k.released) {
        if (action === 'review' && l && c.ready) {
          k.review = true; k.seen[who] = true;
          k.minute = k.seen.a && k.seen.b ? 15 : 13;
          s.done = Boolean(k.seen.a && k.seen.b);
          s.statusText = s.done ? '课堂讲评完成' : '已揭晓 · 查看个人讲评';
        } else if (action === 'paper') k.review = false;
      } else if (!l && k.minute < 12) {
        const draft = k.drafts[who];
        if (action === 'claim') draft.certain = !draft.certain;
        if (action === 'plan') draft.scout = !draft.scout;
        if (action === 'lock') {
          k.minute = Math.max(k.minute, who === 'a' ? 9 : 10);
          k.locks[who] = { ...draft, id: pass[who], minute: k.minute };
          s.statusText = '收卷与逐房签认中';
        }
      } else if (l && k.minute < 12) {
        if (action === 'wrong') return reject(k, '签认被拒。回执与本人的锁卷不符，请改用 ' + l.id + '。');
        if (action === 'sign') {
          if (c.signed(key)) { k.note = '已核对原签认。重复发送不增加签数。'; return; }
          k.signs[key] = l.id;
          if (key === 'a2') k.minute = Math.max(k.minute, 11);
          k.note = rooms[key] + '签认成功，已关联本人回执 ' + l.id + '。';
        }
      }
    }
  }

  // Only dispatch receipts and local actions to the seats that can see them.
  const duty = {
    c: '+2 前向指挥报时点、地点、对象和方向。实收接管完成回报后才可离岗。',
    d: '收到报点后，+5 前完整回读，指派接替席在 +12 前接管北口警戒。',
    e: '收到指派后，+7 前确认，+12 前接管指定位置的警戒，并向原守卫回报。'
  };
  const steps = [
    ['c', '开始演练', 0],
    ['c', '发送报点', 2],
    ['d', '回读并指派', 4],
    ['e', '确认收到', 6],
    ['e', '前往北口', 10],
    ['e', '启用警戒', 10],
    ['e', '发送完成回报', 11],
    ['c', '离岗', 12]
  ];
  const log = {
    c: [[1, 0, '北坡出现两队敌骑，正向内移动。'],
        [2, 1, '已报点 · 零秒，北坡两队敌骑向内。'],
        [2, 2, '指挥已接收报点。'],
        [3, 4, '收到回读 · 零秒，北坡两队敌骑向内。'],
        [7, 11, '实收完成回报 · 北口警戒已接管。'],
        [8, 11, '收到回报后离岗。']],
    d: [[2, 2, '收到报点 · 零秒，北坡两队敌骑向内。'],
        [3, 3, '已向观察席完整回读，并令接替席在 +12 前接管北口警戒。'],
        [3, 4, '观察席收到回读，接替席收到指派。'],
        [4, 6, '收到接替席确认 · 收到。']],
    e: [[3, 4, '收到指派 · +12 前接管北口警戒。'],
        [4, 5, '已回复指挥 · 收到。'],
        [4, 6, '指挥已收到确认。'],
        [5, 10, '控制回执 · 已到北口。'],
        [6, 10, '状态回执 · 北口警戒已生效。'],
        [7, 10, '已向原守卫发出接管完成回报。'],
        [7, 11, '原守卫已收到完成回报。']]
  };
  const teamText = '已合练北口交接 1 次。下次练确认后未到位的处置。';
  function northView(k) {
    const who = k.seat, n = k.step, finished = n === steps.length || k.timeout;
    const clock = n ? '+' + (k.timeout ? 12 : steps[n - 1][2]) + ' 秒' : '19:06 开始';
    const wrap = html => frame(k, '守北口 · 三人交接', north, clock, html);
    if (who === 'team') return wrap(`<div class="panel stack"><h2>团队小结</h2>
      <p>${finished ? teamText : '演练结束后发布小结。各席记录仅本人可见。'}</p>
      <div class="k-actions">${swap(finished ? 'c' : steps[n][0], 'secondary')}${home()}</div></div>`);
    const local = log[who].filter(([from]) => n >= from);
    const history = local.length ? `<ol class="k-log">${local.map(([, second, text]) =>
      `<li><b>+${second}</b><span>${text}</span></li>`).join('')}</ol>` : '<p class="muted">暂无本席消息。</p>';
    let next;
    if (finished) {
      const result = {
        c: k.timeout ? '报点 1/1。未收到完成回报，继续守北口。' : '报点 1/1。你等到了完成回报才离岗，保留这个动作。',
        d: '复述 1/1。地点、职责和期限都已交代，接替席确认已实收。',
        e: k.timeout ? '接替 0/1。全程可执行，只确认未接管。另排一次到位、启用警戒、回报的补练，再按原标准复核。'
          : '接替 1/1。已到位、启用警戒并发出完成回报。'
      };
      next = `<div class="${k.timeout && who === 'e' ? 'warn' : 'notice'}">本人复盘 · ${result[who]}</div>
        <div class="k-actions">${swap('team')}${home()}</div>`;
    } else if (k.confirm) {
      next = `<p class="warn">若现在等到 +12，接管窗口将关闭。确认本次只回复「收到」？</p>
        <div class="k-actions">${btn('继续接管', 'k.cancel')}${btn('确认等到 +12', 'k.expire', 'danger')}</div>`;
    } else {
      const [actor, label] = steps[n];
      next = `<div class="k-actions">
        ${who === actor ? btn(label, 'k.step.' + n) : swap(actor)}
        ${who === 'c' && n > 0 && n < 7 ? btn('尝试提前离岗', 'k.leave', 'secondary') : ''}
        ${who === 'e' && n === 4 ? swap('c', 'secondary') + btn('只确认，等到 +12', 'k.deadline', 'ghost') : ''}
      </div>`;
    }
    return wrap(`<div class="split">
      <section class="panel stack">
        <div class="between"><h2>${north[who]}</h2><span class="pill">${finished ? '个人复盘' : n ? '本席记录' : '席位已核验'}</span></div>
        ${!n ? '<p>1 月 12 日 · 19:00–19:20。三席已就位，通信、控制与时钟已校准。开始后主持静默。</p>' : history}
        ${next}
      </section>
      <aside class="panel stack"><h3>本席职责</h3><p>${duty[who]}</p>
        <p class="mini muted">共用演练钟，时限含当秒。按钮触发模拟通信与控制回执，换席不耗时。三人合练不生成个人答卷。</p>
        ${finished ? '<p class="mini muted">19:08–19:20 复盘。下次换情境再测，不计实战成绩。</p>' : ''}
      </aside></div>`);
  }
  function northAct(s, k, action, arg) {
    if (k.timeout || k.step >= steps.length) return;
    if (action === 'leave' && k.seat === 'c' && k.step > 0 && k.step < 7) {
      return reject(k, '离岗被阻止。本席尚未收到接管完成回报，继续警戒。');
    }
    if (k.step === 4 && k.seat === 'e') {
      if (action === 'deadline') k.confirm = true;
      if (action === 'cancel') k.confirm = false;
      if (action === 'expire' && k.confirm) {
        k.confirm = false; k.timeout = true;
        s.statusText = '本次演练已结束 · 查看复盘';
      }
    }
    if (action !== 'step' || k.confirm || steps[k.step][0] !== k.seat || String(k.step) !== arg) return;
    k.step++;
    s.done = k.step === steps.length;
    s.statusText = s.done ? '合练结束 · 查看复盘' : '北口交接 · 演练中';
  }
  function state(s) {
    if (!s.k || !s.k.seat) s.k = s.id === 'east' ? startEast() : { seat: 'c', step: 0 };
    return s.k;
  }
  function act(s, a) {
    const [prefix, action, arg] = a.split('.');
    if (prefix !== 'k') return;
    const k = state(s), isEast = s.id === 'east';
    k.note = ''; k.refused = false;
    if (action === 'seat' && Object.hasOwn(isEast ? east : north, arg)) {
      k.seat = arg; k.confirm = false; k.review = false;
      if (isEast) k.room = arg === 'b' ? 2 : 1;
    } else if (isEast) eastAct(s, k, action, arg);
    else northAct(s, k, action, arg);
  }
  function summary(s) {
    const k = s.k;
    if (!k || !k.seat) return '';
    if (s.id === 'north') return k.timeout || s.done ? teamText : k.step ? '北口交接演练中。' : '';
    if (k.stopped) return '东口课堂已结束，停止揭晓，关联作业暂停。';
    if (k.released) return '东口课堂已统一揭晓。个人讲评仅在本人私页查看。';
    return counts(k).papers ? '东口课堂收卷与签认中，尚未揭晓。' : '';
  }
  window.Classroom = { view: s => s.id === 'east' ? eastView(state(s)) : northView(state(s)), act, summary };
})();
