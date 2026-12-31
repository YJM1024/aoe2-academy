/* 本地合成课，按 B1 同版题的最近一次复核逐题通关。 */
(() => {
  'use strict';
  const {btn, esc, icon} = UI;
  const group = (label, valid, ...options) => ({label, valid, options});
  const quiz = (title, minutes, text, fields, why) => ({title, minutes, text, fields, why});
  const signal = group('第 0 秒只收到第二座工坊完工的消息。能确认什么？', [2],
    '敌军已经出发，必须立刻停下扩张', '产能上限提高，是否来袭仍未确定');
  const rules = '有敌军时，第 12 秒过桥，第 40 秒抵达东口。此刻至少一队到位就能守住。第 0 秒可花 10 点查桥，正常确报有敌或无人，也可能断信。同秒可行动，恰好达限有效。两路畅通，无收入，启动扣款不退。';
  const sequence = [
    quiz('工坊建好，已经开工了吗？', 2, '两位斥候分别传回消息。请按各自收到的记录，判断能否确认第一批已经启动生产。', [
      group('甲 · 只见工坊完工', [2], '能确认，建成便会生产', '不能确认，缺少启动记录'),
      group('乙 · 另有第一批启动生产的记录', [1], '能确认，已记录实际启动', '不能确认，要等第一批出厂')
    ], '甲只能确认建成，工坊也可能一直空着。乙掌握启动记录，可以确认开工。要确认出厂，还要另找完成记录。'),
    quiz('四次接报，哪一步有了新证据？', 10, '一座工坊最多开一条线。连续两轮每座各产一批，才算双线持续。三人队进入唯一攻击通道才算威胁。按收到消息的时刻判断。', [
      group('0 秒 · 第一座可用，第二座刚完工', [1], '最多开两条线，实际生产情况未知', '两条线已经持续出兵'),
      group('6 秒 · 获知第二座在第 4 秒启动一批', [2], '第 4 秒我就知道它在生产', '此刻才知道开过工，当前状态未知'),
      group('22 秒 · 核实第 10、20 秒两座各出厂一批', [1], '这两轮双线持续，去向未知', '两轮产出足以确认敌军正向我方进攻'),
      group('26 秒 · 三人队进入攻击通道', [2], '可以确认我方即将失守', '威胁成立，能否守住尚不确定'),
      group('若重查记录，哪项能推翻“双线持续”？', [2], '第二轮没有拍到另一座工坊', '完整记录显示第二轮有一座零产出')
    ], '0 秒只证产能上限。第 4 秒发生的启动，6 秒才获知。22 秒有两轮产出，26 秒才证威胁。未拍到画面不能证明零产出，完整记录中的零产出才能推翻判断。'),
    quiz('最迟何时启动？', 2, '库存 70 点，已占 20 点。调动需 50 点，准备 9 秒，路程 6 秒。最迟第 25 秒到位。费用、时间都允许刚好达限。', [
      group('可支多少，付得起吗？', [2], '可支 70 点，付完还余 20 点', '可支 50 点，刚好够付'),
      group('最迟何时付款并开始准备？', [1], '第 10 秒启动，第 25 秒到', '第 19 秒启动，第 25 秒到')
    ], '已占要先扣除，70 − 20 ＝ 50 点。准备和行军都耗时，25 − 9 − 6 ＝ 10 秒。第 10 秒启动仍然赶得上。'),
    quiz('留在前线，还是调兵回守？', 5, '库存 100 点，已占 20 点。正常第 16 秒确报。选择一套能守住东口的方案，无须追求最低花费。', [
      signal,
      group('可支额度与两队最迟启动时刻', [1], '80 点 · 原队第 10 秒，近卫第 20 秒', '100 点 · 原队第 22 秒，近卫第 28 秒'),
      group('选择调令与取舍', [2,3],
        '先查桥以便少调兵。见敌第 16 秒调原队，花 70 点，第 46 秒到。无人只花 10 点继续扩张，断信继续等。',
        '花 10 点查桥，争取少调兵。见敌第 16 秒急调近卫，共花 80 点，第 36 秒到。无人只花 10 点继续扩张。断信到第 20 秒就急调，花 80 点，第 40 秒到。',
        '不依赖回报。第 0 秒直接调原队，花 60 点，第 30 秒到。即使无人也接受这笔开支，换取 10 秒余量。')
    ], '可支 80 点。原队耗时 30 秒，最迟第 10 秒动。近卫耗时 20 秒，最迟第 20 秒动。先侦能省下无敌时的调动费，有敌或断信都要及时急调。直接调原队也能稳守。'),
    quiz('回报推迟，还能等吗？', 5, '仍有库存 100 点、已占 20 点，仍只收到工坊完工消息。现在已知正常确报会推迟到第 24 秒。', [
      group('等到确报才急调近卫，结果如何？', [1], '第 44 秒到，晚 4 秒', '第 32 秒到，早 8 秒'),
      group('怎样改线才能守住？', [2,3],
        '保留补侦，等第 24 秒再急调，花 80 点',
        '取消补侦，第 10 秒调原队，花 60 点，第 40 秒到',
        '若已付侦察费，第 20 秒先急调，花 80 点，第 40 秒到')
    ], '最快也要准备 12 秒、行军 8 秒。等到第 24 秒再出发，24 ＋ 20 ＝ 44，晚 4 秒。可以放弃补侦，第 10 秒调原队。若已补侦，最迟第 20 秒急调。'),
    quiz('结课作业 · 经费少了 10 点', 8, '恢复到正常第 16 秒确报，只把库存改为 90 点，仍占用 20 点。请交一张能守住东口的调令。', [
      signal,
      group('先侦察、见敌再急调，首先会遇到什么问题？', [1],
        '可支 70 点，补侦后余 60 点，急调差 10 点', '可支 90 点，开支够用，但近卫会晚到'),
      group('提交你的调令', [2,3],
        '花 10 点查桥，第 16 秒见敌再急调，总花费 80 点，第 36 秒到',
        '不补侦，第 10 秒调原队，花 60 点，第 40 秒到',
        '不补侦，第 20 秒急调近卫，花 70 点，第 40 秒到')
    ], '完工仍不能证明来袭。90 − 20 ＝ 70 点。先侦再急调虽能按时到达，却差 10 点。直接调原队或近卫都付得起，两种调令均能在第 40 秒到位。')
  ];
  const practice = {
    base: quiz('补练 · 看懂生产记录', 4, '区分排队、实际启动和完成。每条消息只选有证据支持的结论。', [
      group('队列显示等待', [2], '已经开工', '已排队，尚缺启动记录'),
      group('任务发出实启回执', [1], '已开工，未证完成', '这一批已经出厂'),
      group('收到这批产品的出厂记录', [2], '只能证明排队', '可以确认这一批完成')
    ], '等待、实启、完成是三个时点。看到工坊建成时，先去核对这一批是否真的启动。'),
    signal: quiz('补练 · 区分观察和推断', 4, '只知道新增一座工坊，没有生产明细。', [
      group('哪种情况与消息并不矛盾？', [1], '新增工坊一直空着', '新增工坊尚未建成'),
      group('据此能判断停产吗？', [2], '没有看见就能判断停产', '还要核对实际生产记录')
    ], '完工不保证开工，缺记录也不能反推停产。'),
    arithmetic: quiz('补练 · 先扣占用，再倒推时间', 2, '库存 80，已占 30。限第 30 秒到位，准备和路程各 10 秒。', [
      group('怎样算可支和最迟启动？', [1], '80 − 30 ＝ 50 点，30 − 10 − 10 ＝ 10 秒', '80 点，30 − 10 ＝ 20 秒')
    ], '先扣占用，时间里要同时计入准备和行军。'),
    switch: quiz('补练 · 用到达时间检验调令', 5, '即使同秒启动，近卫从准备到到位也要 20 秒。最晚第 40 秒到，假设确报改为第 23 秒。', [
      group('哪一条能推翻“等确报也来得及”？', [2], '第 23 秒比第 40 秒早', '23 ＋ 20 ＝ 43，晚 3 秒'),
      group('经费足够，仍无回报时如何修正？', [1], '最迟第 20 秒急调，不再等', '等收到消息再决定')
    ], '要看赶到的时刻。回报推迟时，先按最晚可行动时间重新下令。'),
    cost: quiz('补练 · 核对总费用', 3, '可支 69 点，补侦 10 点，急调 70 点，调原队要 60 点。', [
      group('只核付款，哪一种方案可行？', [2], '不侦察，直接急调', '不侦察，直接调原队')
    ], '直接急调仍差 1 点。原队只要 60 点，可以支付。')
  };

  const styles = `<style>
  .ct-page .ct-box{min-width:0}
  .ct-page fieldset{min-width:0;border:0;padding:0;margin:0}
  .ct-page legend{display:block;padding:0 0 9px;font-weight:650;line-height:1.55}
  .ct-page .ct-pick{display:flex;align-items:flex-start;gap:10px;min-height:46px;line-height:1.6;cursor:pointer}
  .ct-page .ct-pick input{width:18px;height:18px;flex:none;margin:4px 0 0;accent-color:#1c6146}
  .ct-page .ct-pick:has(:checked){border-color:#34785c;background:#edf6ed}
  .ct-page .ct-pick:focus-within{outline:2px solid #276549;outline-offset:2px}
  .ct-page .ct-conf{width:92px;min-height:44px;margin:0 6px;border:1px solid #9baea2;border-radius:9px;padding:7px}
  .ct-page .ct-side{align-self:start;min-width:0}
  .ct-page .ct-line{padding:10px 0;border-bottom:1px solid #e3e7df}
  .ct-page .ct-line p{margin-top:4px}
  .ct-page .ct-route{border-left:3px solid #bd904b;padding-left:14px}
  .ct-page summary{cursor:pointer;min-height:44px;padding:11px 0}
  .ct-page .ct-numbers{font-variant-numeric:tabular-nums}
  </style>`;
  function state(s) {
    if (!s.c || !s.c.log) {
      s.lessons = 0;
      s.c = {stage:s.id === 'an' ? 'intro' : 'edit', ix:0, spent:0,
        endDay:0, endMinute:s.id === 'lin' ? 8 : 0, log:[], fix:''};
    }
    return s.c;
  }
  const item = c => c.fix ? practice[c.fix] : sequence[c.ix];
  const limit = s => s.id === 'an' ? 10 : s.id === 'he' ? 45 :
    (s.c.endDay === 0 && s.monday === 20 ? 20 : 60);
  const left = s => limit(s) - s.c.endMinute;
  const finished = s => s.lessons === (s.id === 'an' ? 1 : 6);
  const time = c => '1 月 ' + (4 + c.endDay) + ' 日 ' +
    (c.endMinute === 60 ? '20:00' : '19:' + String(c.endMinute).padStart(2, '0'));
  const key = (c, field) => 'course-' + c.log.length + '-' + field;
  const task = row => row.fix ? practice[row.fix] : sequence[row.ix];
  const last = c => c.log[c.log.length - 1];
  const confidence = c => !c.fix && c.ix >= 3;
  const hasError = (q, values) => q.fields.findIndex((f, i) => !f.valid.includes(values[i]));
  function target(ix, error) {
    if (ix === 0) return 'base';
    if (ix === 1 || ((ix === 3 || ix === 5) && error === 0)) return 'signal';
    if (ix === 2 || (ix === 3 && error === 1) || (ix === 4 && error === 0)) return 'arithmetic';
    return ix === 5 ? 'cost' : 'switch';
  }
  function next(s) {
    const c = s.c, record = last(c);
    if (finished(s)) return null;
    if (record.pass) return record.fix ? {ix:c.ix, fix:'', title:'重新答题'} :
      {ix:c.ix + 1, fix:'', title:'下一题'};
    const fix = record.fix || target(record.ix, record.error);
    if (record.fix || c.log.some(row => row.ix === c.ix && row.fix === fix)) return null;
    return {ix:c.ix, fix, title:'开始补练'};
  }
  function answers(q, row) {
    return (row.conf != null ? `<p>答前信心 <b>${esc(String(row.conf))}%</b></p>` : '') +
      q.fields.map((field, i) => `<div class="ct-line"><b>${field.label}</b><p>${field.options[row.values[i]-1]}</p></div>`).join('');
  }
  function side(s) {
    const c = s.c;
    return `<aside class="panel stack ct-side">
      <h2>本次进度</h2>
      <div class="between"><span>${s.id === 'an' ? '入课检查' : '转型课'}</span><b>${s.lessons} / ${s.id === 'an' ? 1 : 6} 题</b></div>
      <div class="bar"><i style="width:${100 * s.lessons / (s.id === 'an' ? 1 : 6)}%"></i></div>
      <div class="ct-numbers"><p>今日还剩 <b>${left(s)} 分钟</b></p>
      <p class="mini muted">${s.id === 'lin' ? time(c) + ' · 上海<br>另计课前复盘 8 分钟' : '每日 ' + limit(s) + ' 分钟 · 每周 0 场 · 同时 1 项'}</p></div>
      <p class="mini muted">课内累计 ${c.spent} 分钟 · 已交 ${c.log.length} 份<br>已见练习只计课内进度，异局与实战另测。</p>
      ${s.id !== 'an' ? '<details><summary>课程安排 · 共 32 分钟</summary><p>入课检查 2 分钟，辨认消息 10 分钟，改线练习 12 分钟，结课作业 8 分钟。前一题通过后再继续，补练和重答单独计时。</p></details>' : ''}
      ${c.log.length ? `<div><h3>已交答卷</h3>${c.log.map((row, i) => `<details><summary>第 ${i+1} 卷 · ${row.fix ? '补练' : '第 ' + (row.ix+1) + ' 题'} · ${row.pass ? '通过' : '未通过'}</summary><p><b>${task(row).title}</b></p>${answers(task(row), row)}<p class="mini muted">本次用时 ${row.minutes} 分钟</p></details>`).join('')}</div>` : ''}
    </aside>`;
  }
  function intro() {
    return `<section class="panel stack ct-box"><h1>工坊建好，已经在出兵了吗？</h1>
      <p>阿宁，已接入的学习记录为空。今天先用两条消息，练习区分建成与开工。无需战绩，也不用等教练排课。</p>
      <div class="notice stack"><h2>转型课 · 入课检查</h2><p>会看局内时钟即可。正反两项一起交，预计 2 分钟。通过后再安排 10 分钟的信号课。</p></div>
      <details><summary>先读基础示范</summary><p>建成的工坊可能空置。排队只代表等待，任务启动才证明开工，有出厂记录才确认完成。只读示范不计成绩。</p></details>
      <div class="row">${btn('手选入课', 'ct.start')}</div></section>`;
  }
  function form(c) {
    const q = item(c);
    return `<section class="panel stack ct-box"><h1>${q.title}</h1>
      ${confidence(c) ? `<label class="notice">答前信心 <input id="ct-conf" class="ct-conf" data-draft="${key(c,'conf')}" type="number" min="0" max="100" step="1" inputmode="numeric" required>% <span class="mini">填 0 至 100 的整数，不计分</span></label>` : ''}
      <p>${q.text}</p>
      ${confidence(c) ? `<div class="ct-route"><p><b>调回原队</b>　60 点 · 准备 18 秒 · 路程 12 秒</p><p><b>急调近卫</b>　70 点 · 准备 12 秒 · 路程 8 秒</p></div><p class="muted">${rules}</p>` : ''}
      ${q.fields.map((field,i) => `<fieldset><legend>${field.label}</legend><div class="choices">${field.options.map((choice,j) => `<label class="choice ct-pick"><input type="radio" name="ct-${i}" data-draft="${key(c,i)}" value="${j+1}" required><span>${choice}</span></label>`).join('')}</div></fieldset>`).join('')}
      <div class="row">${btn('核对答卷','ct.check')}<span class="mini muted">每组单选，核对后可修改。</span></div>
    </section>`;
  }
  function confirm(c) {
    const q = item(c);
    return `<section class="panel stack ct-box"><h1>核对答卷</h1><h2>${q.title}</h2>
      ${answers(q, c.pending)}<div class="warn">锁定后不能修改。本次计入 ${q.minutes} 分钟。</div>
      <div class="row">${btn('确认锁答','ct.lock')}${btn('返回修改','ct.edit','secondary')}</div></section>`;
  }
  function feedback(row) {
    const explanation = task(row).why;
    if (row.fix || row.ix < 3) return explanation;
    const choice = row.values.at(-1);
    if (!row.pass) {
      const cause = target(row.ix, row.error);
      if (cause === 'signal') return '完工后工坊也可能一直空着。先把“已经出发”改成“袭击待核”，再依题设核调令。';
      if (cause === 'arithmetic') return (row.ix === 4 ? '从实际收到回报时开始计算，准备和行军缺一不可。' : '先扣资源占用，再把准备和行军时间都计入。') + explanation;
      if (row.ix === 3) return '等到第 16 秒调原队，16 ＋ 30 ＝ 46，晚 6 秒。断信后也没有保底调令。' + explanation;
      if (row.ix === 4 && row.conf >= 80) return '你对这次判断很有把握。先找一条能推翻它的时间记录，再做一次变体。' + explanation;
      return explanation;
    }
    if (row.ix === 3) return choice === 2
      ? '你的侦察费换来了少调一次兵的可能。无人只花 10 点，见敌第 36 秒到，断信也能第 40 秒到。两种急调都用满 80 点。'
      : '你用 60 点换来 10 秒余量。直接调原队，即使断信也能守住，代价是无人来袭时也收不回这笔钱。';
    if (row.ix === 4) return (choice === 2 ? '你及时取消补侦，选择了花 60 点的原队。' : '你在确报之前已下令，80 点恰好够支付两笔费用。') + explanation;
    return (choice === 2 ? '你调回原队，按时到位且还剩 10 点。' : '你急调近卫，刚好花完 70 点，也刚好按时到位。') + explanation;
  }
  function result(s) {
    const c = s.c, row = last(c), q = item(c), step = next(s);
    let title = row.pass ? '本题通过' : '本题未通过';
    let onward = '';
    if (finished(s)) {
      if (s.id === 'an') {
        title = '入课检查通过';
        onward = `<div class="warn">还剩 ${left(s)} 分钟，下一课需 10 分钟。信号课保留待排，下一步要找两处连续产出的记录。</div>
          ${c.later ? '<p>已将信号课列入另约清单，未占用今天的时间。</p>' : '<div>' + btn('另约时间','ct.later','secondary') + '</div>'}`;
      } else {
        title = '转型课结业';
        onward = `<p>六道已见练习全部通过，课内共用 ${c.spent} 分钟。异局迁移和保持仍需单独检验。</p>` +
          (s.id === 'lin' ? `<p>模拟结业时间 · ${time(c)}。继续查看首测安排。</p><div>${btn('继续首测','ct.finish')}</div>` :
            '<p>下一步建议换一场同档、从未见过的独立对局，再试一次。</p>');
      }
    } else if (step) {
      const upcoming = item(step), tomorrow = left(s) < upcoming.minutes;
      onward = `<p>接下来 · ${upcoming.title} · ${upcoming.minutes} 分钟</p>` +
        (tomorrow ? `<p class="warn">今天还剩 ${left(s)} 分钟，放不下完整练习。可模拟顺延到次日。</p>` : '') +
        `<div>${btn(tomorrow ? '次日继续' : step.title, 'ct.next')}</div>`;
    } else {
      title = '暂停自动补练';
      onward = '<p class="warn">这个错点已经补练过一次。保留原卷和待学项，先回看基础规则，再另约诊断。</p>';
    }
    return `<section class="panel stack ct-box"><h1>${title}</h1>
      <p class="mini muted">第 ${c.log.length} 卷已锁定 · ${q.title}${row.conf != null ? ' · 信心 ' + esc(String(row.conf)) + '%' : ''}</p>
      ${row.pass ? '' : `<div class="warn"><b>先改这一处</b><p>${q.fields[row.error].label}</p><p>你的选择 · ${q.fields[row.error].options[row.values[row.error]-1]}</p></div>`}
      <div class="notice"><h3>教练讲评</h3><p>${feedback(row)}</p></div>${onward}
      <div>${btn('返回个人页','nav.home','ghost')}</div></section>`;
  }
  function view(s) {
    const c = state(s);
    const main = c.stage === 'intro' ? intro() : c.stage === 'check' ? confirm(c) :
      c.stage === 'result' ? result(s) : form(c);
    return `${styles}<div class="stack ct-page"><div class="between">
      <span class="eyebrow">转型课 · ${c.fix ? '针对补练' : c.ix === 0 ? '入课检查' : '第 ' + (c.ix+1) + ' 题'} · B1 合成练习</span>
      <span class="row mini">${icon('clock')} ${item(c).minutes} 分钟</span></div>
      <div class="split">${main}${side(s)}</div></div>`;
  }
  function invalid(msg, selector) {
    UI.toast(msg);
    requestAnimationFrame(() => document.querySelector(selector)?.focus());
    return 'stay';
  }
  function act(s, a) {
    const c = state(s), q = item(c);
    if (a === 'ct.start' && c.stage === 'intro') {
      c.stage = 'edit';
      s.statusText = '入课检查中';
    } else if (a === 'ct.check' && c.stage === 'edit') {
      let conf = null;
      if (confidence(c)) {
        const input = document.querySelector('#ct-conf');
        if (!input || !input.validity.valid || !Number.isInteger(input.valueAsNumber))
          return invalid('请填写 0 至 100 的整数信心值', '#ct-conf');
        conf = input.valueAsNumber;
        s.drafts[key(c,'conf')] = String(conf);
      }
      const values = q.fields.map((f,i) => Number(document.querySelector('input[name="ct-' + i + '"]:checked')?.value));
      const missing = values.findIndex((n,i) => !q.fields[i].options[n-1]);
      if (missing >= 0) return invalid('请完成第 ' + (missing+1) + ' 组选择', 'input[name="ct-' + missing + '"]');
      values.forEach((n,i) => { s.drafts[key(c,i)] = String(n); });
      c.pending = {values, conf};
      c.stage = 'check';
    } else if (a === 'ct.edit' && c.stage === 'check') {
      delete c.pending;
      c.stage = 'edit';
    } else if (a === 'ct.lock' && c.stage === 'check' && c.pending) {
      if (left(s) < q.minutes) return UI.toast('本时段余量不足，暂不能交卷');
      const error = hasError(q, c.pending.values);
      const row = {...c.pending, ix:c.ix, fix:c.fix, minutes:q.minutes, error, pass:error === -1};
      q.fields.forEach((f,i) => { delete s.drafts[key(c,i)]; });
      delete s.drafts[key(c,'conf')];
      delete c.pending;
      c.log.push(row);
      c.endMinute += row.minutes;
      c.spent += row.minutes;
      c.stage = 'result';
      if (row.pass && !row.fix) s.lessons = c.ix + 1;
      if (finished(s)) {
        if (s.id !== 'lin') s.done = true;
        s.statusText = s.id === 'an' ? '入课通过 · 信号课待排' : '转型课结业 · 6/6';
      } else {
        s.statusText = (s.id === 'an' ? '入课检查' : '转型课 ' + s.lessons + '/6') +
          (row.pass ? row.fix ? ' · 待重答' : ' · 可继续' : next(s) ? ' · 待补练' : ' · 暂停补练');
      }
    } else if (a === 'ct.next' && c.stage === 'result') {
      const step = next(s);
      if (!step) return;
      if (left(s) < item(step).minutes) {
        c.endDay++;
        c.endMinute = 0;
      }
      c.stage = 'edit';
      c.ix = step.ix;
      c.fix = step.fix;
      s.statusText = c.fix ? '补练中' : '转型课 · 第 ' + (c.ix+1) + ' 题';
    } else if (a === 'ct.later' && s.id === 'an' && finished(s)) {
      c.later = true;
      s.statusText = '入课通过 · 信号课另约';
    } else if (a === 'ct.finish' && s.id === 'lin' && finished(s)) {
      s.courseDone = true;
      s.page = 'progress';
      s.statusText = '课程完成 · 待首测';
    }
  }
  function summary(s) {
    if (!s.c?.log?.length) return '';
    return (s.id === 'an' ? (s.lessons ? '入课检查通过' : '入课检查未通过') : '转型课通过 ' + s.lessons + '/6 题') +
      ' · ' + s.c.log.length + ' 份已见练习 · 累计 ' + s.c.spent + ' 分钟';
  }
  window.Course = {view, act, summary};
})();
