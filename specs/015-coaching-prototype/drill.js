(() => {
  'use strict';
  const fresh = () => ({ phase: 'intro', day: 1, spent: 0, log: [] });
  const title = i => ['单任务 · 选择对象', '单线 1 / 3 · 场景甲', '单线 2 / 3 · 场景甲', '单线 3 / 3 · 场景乙', '双线 · 撤退与续产'][i];
  const cost = i => i === 4 ? 15 : 8;
  const btn = (label, action, kind) => UI.btn(label, 'drill.' + action, kind);
  const tick = n => '+' + n + ' 秒';
  const passed = r => r.feedback != null && r.feedback <= 20;
  const bLine = r => 'B 脱险 1/1 · ' + tick(r.depart) + ' 下令并移动，' + tick(r.safe) + ' 全员入区';
  const root = i => i === 3 ? '乙' : '甲';
  // 每次启动只有一个本地演练号。补查只更新在途项，不另开机会。
  function next(d) {
    if (!d.log.length) return 0;
    let streak = [];
    for (const r of d.log) {
      if (!r.i || r.i === 4) streak = [];
      else streak.push(r);
    }
    const three = streak.slice(-3);
    if (three.length === 3 && new Set(three.map(r => r.run)).size === 3 &&
        new Set(three.map(r => root(r.i))).size >= 2 && three.every(passed)) return 4;
    return Math.min(3, three.length + 1);
  }
  const css = `<style>
    .dz-layout{display:grid;grid-template-columns:minmax(0,1.45fr) minmax(292px,1fr);gap:16px;align-items:start}
    .dz-layout>*{min-width:0}
    .dz-map{width:100%;display:block;border-radius:14px;background:#e2ebcf}
    .dz-stage{display:flex;gap:6px;list-style:none;padding:0;margin:0}
    .dz-stage li{flex:1;border-top:4px solid #dce4df;padding-top:6px;color:#616f69;font-size:.84rem}
    .dz-stage .dz-past{border-color:#39745c;color:#285e48}
    .dz-stage .dz-now{border-color:#ce932e;color:#84570b;font-weight:700}
    .dz-line{display:grid;grid-template-columns:1fr auto;gap:5px 12px;align-items:center}
    .dz-line small{grid-column:1/-1;font-size:.86rem;color:#566a60}
    .dz-line .bar{grid-column:1/-1}
    .dz-late{color:#9b4b23}
    .dz-time{font-size:1.15em;font-weight:700;font-variant-numeric:tabular-nums;color:#235642}
    .dz-old summary{cursor:pointer;font-weight:600}
    .dz-old p{margin-top:8px}
    .dz-entry{border-left:3px solid #c6dbce;padding-left:14px;line-height:1.72}
    @media(max-width:830px){.dz-layout{grid-template-columns:minmax(0,1fr)}.dz-layout .panel{padding:16px}.dz-stage li{font-size:.78rem}}
  </style>`;
  function field(r, overview) {
    const dual = overview || r.i === 4;
    const p = r.safe ? 418 : r.depart ? 286 : 228;
    const grove = [[23,44],[38,27],[55,45],[160,34],[179,46],[191,25],[272,173],[256,157],[291,162],[450,34],[470,54],[32,165],[178,166]];
    const trees = grove.map(([x,y]) => `<g transform="translate(${x} ${y})"><ellipse rx="11" ry="4" fill="#b5c9a4"/><path d="M0 0v-11" stroke="#85694a" stroke-width="3"/><path d="M0-26l-10 21h20z" fill="#427259"/><path d="M0-26v21h10z" fill="#5f8e6e"/></g>`).join('');
    const hut = (x, y, color) => `<g transform="translate(${x} ${y})"><ellipse rx="46" ry="12" cy="16" fill="#b8c7a0"/><path d="M-33-13H16V17H-33Z" fill="#fff6d6"/><path d="M16-13L32-24V6L16 17Z" fill="#c99b6d"/><path d="M-40-11L-20-35H17L23-11Z" fill="${color}"/><path d="M17-35L39-24L23-11Z" fill="#8c6243"/><path d="M-18 17V4a8 8 0 0 1 16 0V17" fill="#80583e"/><path d="M-13-34V-58l21 6-21 6" fill="#dba944" stroke="#80583e" stroke-width="2"/></g>`;
    const production = r.feedback ? '已开工' : r.exec ? '待确认' : r.order ? '已发令' : r.i ? '中断' : '待命';
    return `<svg viewBox="0 0 490 202" class="dz-map" role="img" aria-label="模拟场地，兵营 A ${production}，${dual ? (r.safe ? '小队已入安全区' : '小队可走两条撤路') : '东边为仓库'}">
      <path d="M-10 135Q106 105 155 129T320 128T506 80" stroke="#d8e5be" stroke-width="51" fill="none"/>
      <path d="M-5 122Q80 113 237 101" stroke="#d3c09a" stroke-width="12" fill="none"/>
      ${trees}${hut(96,100,r.feedback ? '#46785c' : '#b95f3e')}
      <g font-family="inherit" font-size="19" font-weight="650" text-anchor="middle" fill="#1f4839">
      <text x="99" y="148">兵营 A</text><text x="99" y="174" font-size="17">${production}</text>
      ${dual ? `
      <circle cx="418" cy="102" r="46" fill="#b1d2b0" stroke="#428461" stroke-dasharray="6 5" stroke-width="2"/>
      <path d="M227 101H387" stroke="${r.depart === 1 ? '#32614d' : '#ac9b76'}" stroke-width="7" stroke-linecap="round"/>
      <path d="M227 98Q303-28 402 84" stroke="${r.depart === 2 ? '#32614d' : '#ac9b76'}" fill="none" stroke-width="7" stroke-linecap="round"/>
      <text x="316" y="28" font-size="17">长路 8 秒</text><text x="319" y="129" font-size="17">短路 6 秒</text>
      <text x="418" y="175">安全区</text><text x="225" y="145">小队 B</text>
      <g fill="#385976" stroke="#fff9dc" stroke-width="3" transform="translate(${p} ${r.depart === 2 && !r.safe ? 47 : 99})"><circle cx="-10" cy="4" r="9"/><circle cx="10" cy="4" r="9"/><circle cy="-11" r="9"/></g>` :
      `${hut(343,100,'#799480')}<text x="343" y="148">仓库</text><text x="343" y="174" font-size="17">储备充足</text>`}
      </g></svg>`;
  }
  function line(label, limit, time, detail, result) {
    return `<div class="dz-line"><strong>${label}</strong><span class="${time > limit ? 'dz-late' : ''}">${result || '限 ' + tick(limit)}</span>
      <div class="bar"><i style="width:${Math.min(100, time / limit * 100)}%;${time > limit ? 'background:#b56132' : ''}"></i></div>
      <small>${detail}</small></div>`;
  }
  function telemetry(r) {
    const a = [r.i ? '+0 中断' : '+0 信号送达', r.order && '+' + r.order + ' 下令', r.exec && '+' + r.exec + ' 执行',
      r.feedback ? '+' + r.feedback + ' 实启' : r.exec && '实启待核'].filter(Boolean).join(' → ');
    const b = r.safe ? bLine(r) : r.depart ? tick(r.depart) + ' 本人下令，队伍已移动' : '两条路畅通，全员须存活入区';
    return (r.i === 4 ? line('前线 B · 脱险', 10, r.safe || r.t, b, r.safe && '按时') : '') +
      line('后方 A · ' + (r.i ? '恢复原任务' : '启动生产'), 20, r.t, a, r.feedback ? (passed(r) ? '按时' : '晚 1 秒') : '');
  }
  function controls(d) {
    const r = d.current;
    const resume = r.i ? '恢复' : '实启';
    const intro = ['本次要在 20 游戏秒内让兵营 A 实际开工。资源与人口充足。', '订单仍有效，要求在中断后 20 游戏秒内恢复兵营 A 的原任务。'];
    switch (d.phase) {
      case 'aim': return [intro[0], btn('选中兵营 A','aim') + btn('选中仓库','store','secondary')];
      case 'store': return ['当前选中仓库。这里只有物资调拨，无法发出续产命令。', btn('选中兵营 A','aim')];
      case 'route': return ['前线警报打断了后方生产。小队 B 须在 +10 秒内全员脱险，兵营 A 须在 +20 秒内恢复。含截止时刻。', btn('走长路','long') + btn('走短路','short','secondary')];
      case 'move': return ['小队已沿' + (r.depart === 2 ? '长路' : '短路') + '移动。到达前仍有队员留在区外。', btn('核对全队到达','safe')];
      case 'safe': return ['小队全员存活入区。后方仍中断，可远程操作或切回后方。下令到开工需要 3 秒。', btn('切回后方','back') + btn('远程续产','remote','secondary')];
      case 'command': return [r.i === 4 ? '镜头已回到兵营 A。队列还在等待，下令到开工需要 3 秒。' : r.i ? intro[1] : '已选中兵营 A。训练队列等待接令。', btn('下令续产','order') + (r.i === 4 && !r.wait ? btn('再等 1 秒','delay','secondary') : '')];
      case 'issued': return [tick(r.order) + ' 已向兵营 A 发送续产命令。还没有执行记录。', btn('核对执行','exec')];
      case 'exec': return ['命令已执行，队列正在准备。还要看原任务的生产状态。', btn('查看' + resume + '反馈','feedback') + btn('模拟缺回执','missing','secondary')];
      case 'missing': return ['缺少' + resume + '回执，A 待核。已保留本次命令和执行记录，不能晋级。' + (r.safe ? 'B 脱险仍为 1/1。' : ''), btn('补查原轨','recover')];
      case 'result': {
        if (r.i === 4 && passed(r)) return ['两线均按时。B 脱险 1/1，A 恢复 1/1。' + (r.safe === 10 && r.feedback === 20 ? '两条线都刚好赶上。' : '') + ' 本次只记操作，新增答卷 0 张。', btn('查看训练记录','records')];
        const i = next(d);
        const note = !passed(r) ? 'A 首次实启晚 1 秒，恢复 0/1。B 脱险保持 1/1。退回单线，从这次失守后重新计三次。' :
          !r.i ? '兵营 A 已在 +18 秒实际开工，单任务通过。接下来练被打断后恢复生产。' :
          i === 4 ? '单线连续三次按时，覆盖甲、乙两组，无提示且回执完整。并发上限为 2，可以试双线。' :
          '同一任务在 ' + tick(r.feedback) + ' 恢复。最近单线连续完成 ' + r.i + '/3，继续下一次独立演练。';
        return [note, d.spent + cost(i) > 60 ? btn('进入次日','tomorrow') : btn(i === 4 ? '开始双线' : '开始单线','start')];
      }
    }
  }
  function records(d) {
    return d.log.map(r => `<div class="dz-entry"><strong>${title(r.i)} · ${passed(r) ? '通过' : '后方迟到'}</strong>
      <p class="mini muted">第 ${r.day} 天 · 演练 ${r.run} · ${cost(r.i)} 分钟 · 无提示${r.recovered ? ' · 已补查原轨' : ''}</p>
      ${r.safe ? `<p>${bLine(r)} · ${r.remote ? '远程' : '返镜'}续产</p>` : ''}
      <p>A ${r.i ? '中断' : '信号送达'} +0，选中兵营后 +${r.order} 下令，+${r.exec} 执行，+${r.feedback} 同一任务实启。${passed(r) ? '按时' : '晚 1 秒'}。</p></div>`).join('');
  }
  const source = `<details class="panel dz-old"><summary>赛后复习 · 159 秒下令，为什么还迟了？</summary>
    <p>旧教材在本人席 149 秒暂停。原答指出前线脱险和后方续产两项待办，切回耗时未知。两窗从 144 到 155 秒重叠 11 秒。</p>
    <p>B 在 152 秒脱险。A 在 159 秒发令，162 秒才确认，未满足旧题“严格早于 160 秒”的要求。原答解释正确，教材操作仍然迟到。已见教材只供复习，不计本人实操。</p></details>`;
  function view(s) {
    const d = s.d || fresh();
    const intro = d.phase === 'intro';
    const r = d.current || {i:0, t:0};
    const final = d.phase === 'records';
    const settled = d.phase === 'result';
    const step = Math.min(r.i,4);
    const header = `<div class="between"><h1>恢复原任务</h1><span class="pill">第 ${d.day} 天 · 已用 ${d.spent} 分钟 · 余 ${60-d.spent} 分钟</span></div>`;
    if (final) return css + `<div class="stack">${header}<div class="panel stack"><h2>行舟的训练记录</h2>
      <div class="notice">最近一次双线 · B 脱险 1/1，A 恢复 1/1。共 ${d.log.length} 段实操，0 场排位，新增 0 张答卷。</div>
      ${records(d)}<div class="row">${btn('回到双线反馈','return','secondary')}${UI.btn('返回我的学院','nav.home')}</div></div>${source}</div>`;
    const [note, actions] = intro ? ['从单任务开始。独立完成三次单线中断恢复，覆盖两个场景组，再练双线。每次按同一任务的实际开工时间判断。',btn('开始单任务','start')] : controls(d);
    const i = settled ? next(d) : 0;
    const style = d.phase === 'missing' || (settled && !passed(r)) ? 'warn' : settled ? 'notice' : '';
    return css + `<div class="stack">${header}
      <ol class="dz-stage">${['单任务','单线 ①','单线 ②','单线 ③','双线'].map((name,n) => `<li class="${n<step || n===step && settled && passed(r) ? 'dz-past' : n===step ? 'dz-now' : ''}">${name}</li>`).join('')}</ol>
      <div class="dz-layout"><section class="panel stack">
      <div class="between"><h2>${intro ? '前线与后方' : title(r.i)}</h2><span class="dz-time">${intro ? '模拟场地' : tick(r.t)}</span></div>
      ${field(r,intro)}${intro ? '<p class="muted">保护前线小队，同时让后方恢复生产。规则、通路及安全区先修已通过。</p>' : telemetry(r)}
      </section><section class="panel stack">
      <span class="eyebrow">本人独控 · 无提示 · 模拟回执</span>
      <h2>${intro ? '今天练什么' : settled ? '本次反馈' : d.phase === 'missing' ? '回执待核' : '现场操作'}</h2>
      <div class="${style}" role="status">${note}</div>
      ${r.recovered ? '<p class="mini muted">已从本次原轨补回实启回执，只计一次。</p>' : ''}
      <div class="row">${actions}</div>
      <p class="mini muted">${intro ? '单任务 8 分钟 · 单线每次 8 分钟 · 双线 15 分钟' : settled && !s.done ? (d.spent + cost(i) > 60 ? '余量不足，下一次顺延至模拟次日。' : '下次占用 ' + cost(i) + ' 分钟') : '按操作推进游戏秒，期限含截止时刻。'}${!intro && !settled ? ' 本段占用 ' + cost(r.i) + ' 分钟。' : ''}</p>
      </section></div>
      ${d.log.length && !s.done ? `<details class="panel dz-old"><summary>已结算 ${d.log.length} 段 · 查看本人记录</summary><div class="stack">${records(d)}</div></details>` : ''}
      ${intro || settled ? source : ''}</div>`;
  }
  function act(s,a) {
    const d = s.d || (s.d = fresh());
    const r = d.current;
    const action = a.slice(6);
    if (!a.startsWith('drill.')) return;
    const valid = {intro:['start'],aim:['aim','store'],store:['aim'],route:['long','short'],move:['safe'],safe:['back','remote'],command:['order','delay'],issued:['exec'],exec:['feedback','missing'],missing:['recover'],result:['records','start','tomorrow'],records:['return']};
    if (!valid[d.phase].includes(action)) return;
    switch(action) {
      case 'tomorrow':
        if (s.done || d.spent + cost(next(d)) <= 60) return;
        d.day++; d.spent = 0;
        break;
      case 'start': {
        const i = next(d);
        if (s.done || d.spent + cost(i) > 60) return;
        d.current = {i, day:d.day, run:60+d.log.length, t:0};
        d.phase = ['aim','command','command','command','route'][i];
        s.statusText = title(i) + ' · 进行中';
        break;
      }
      case 'store': d.phase='store'; break;
      case 'aim': r.t=2; d.phase='command'; break;
      case 'short': case 'long': r.t=r.depart=action==='short'?1:2; d.phase='move'; break;
      case 'safe': r.t=r.safe=r.depart===1?7:10; d.phase='safe'; break;
      case 'back': r.t+=7; d.phase='command'; break;
      case 'delay':
        if (r.i!==4 || r.wait) return;
        r.wait=true; r.t++; break;
      case 'remote': case 'order':
        r.remote=action==='remote';
        r.t=r.order=r.i===4 ? r.t+(r.remote?5:0) : [15,13,16,17][r.i];
        d.phase='issued'; break;
      case 'exec': r.t=r.exec=r.order+1; d.phase='exec'; break;
      case 'missing':
        d.phase='missing'; s.statusText=title(r.i)+' · 回执待核'; break;
      case 'feedback': case 'recover':
        r.recovered=action==='recover';
        r.t=r.feedback=r.order+3;
        d.spent+=cost(r.i);
        d.log.push({...r}); d.phase='result';
        s.done=r.i===4 && passed(r);
        s.statusText=s.done?'双线均按时 · 查看记录':passed(r)?title(r.i)+' · 通过':'A 晚 1 秒 · 重练单线';
        break;
      case 'records': if (s.done) d.phase='records'; break;
      case 'return': d.phase='result'; break;
    }
    if (!['records','return','start'].includes(action)) return 'stay';
  }
  function summary(s) {
    const d=s.d;
    if (!d || !d.log.length && d.phase!=='missing') return '';
    const fact = s.done ? '双线脱险、恢复各 1/1' : d.phase==='missing' ? (d.current.safe?'B 已脱险，':'')+'A 回执待核' : s.statusText;
    return '无提示实操已结算 ' + d.log.length + ' 段 · ' + fact + ' · 新增答卷 0 张';
  }
  window.Drill={view,act,summary};
})();
