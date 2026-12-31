(() => {
  'use strict';
  const {btn, esc} = UI;
  const b = (text, key, type) => btn(text, 'r.' + key, type);
  const row = (...items) => `<div class="row">${items.join('')}</div>`;
  const panel = html => `<section class="panel stack">${html}</section>`;
  const small = html => `<p class="muted mini">${html}</p>`;
  const box = (html, warn=false) => `<div class="${warn?'warn':'notice'}">${html}</div>`;
  const heading = (title, when) => `<div class="stack"><p class="eyebrow">林 · 模拟学习　/　${when}</p><h1>${title}</h1></div>`;
  const detail = (title, html) => `<details class="lr-detail"><summary>${title}</summary><div class="stack">${html}</div></details>`;
  const split = (main, aside) => `<div class="split">${panel(main)}${panel(aside)}</div>`;
  const line = (title, html) => `<div class="lr-line"><strong>${title}</strong><div>${html}</div></div>`;
  const style = `<style>
    .lr .lr-line {display:grid;grid-template-columns:5em 1fr;gap:10px;align-items:baseline}
    .lr .lr-line + .lr-line,.lr .lr-detail {border-top:1px solid #e3e7df;padding-top:12px}
    .lr .lr-detail summary {cursor:pointer;color:#185542;font-weight:600;min-height:44px;line-height:1.5;padding:10px 0}
    .lr .lr-detail[open] summary {margin-bottom:8px}
    .lr .choice {text-align:left;width:100%;min-height:44px}
    .lr label.choice {display:flex;align-items:flex-start;gap:10px}
    .lr label.choice:has(input:checked) {border-color:#21614a;background:#edf5ef}
    .lr input[type=radio]{flex:0 0 18px;width:18px;height:18px;margin:4px 0 0;accent-color:#21614a}
    .lr input[type=number] {width:7em;padding:9px;border:1px solid #84998c;border-radius:8px;font:inherit;min-height:44px;background:#fff;color:inherit}
    .lr textarea {display:block;margin-top:6px;width:100%;max-width:100%;box-sizing:border-box;resize:vertical;padding:10px;border:1px solid #84998c;border-radius:8px;font:inherit;background:#fff;color:inherit}
    .lr .lr-count {font-size:1.55em;font-weight:650;color:#154d3c;line-height:1.45;font-variant-numeric:tabular-nums}
    .lr .lr-step {padding-left:15px;border-left:3px solid #c8a357}
    .lr .lr-metric {display:grid;grid-template-columns:repeat(auto-fit,minmax(min(130px,100%),1fr));gap:12px}
    .lr .lr-metric > div {padding:14px;background:#f6f7f2;border-radius:12px}
    .lr {overflow-wrap:anywhere}
  </style>`;
  const questions = [
    ['I12',18],['I13',23],['I12C',22],['I14',21],['I15',20],['I14C',19]
  ];
  const games = [
    ['全窗未收到完工消息','记录完整，这场没有触发机会。单列为无机会。'],
    ['+3 秒下令，+4 秒开始移动，+18 秒到防区','可支 70，调防需 60。发令至到位用 15 秒，最晚可在 +5 秒下令。本次余 2 秒。'],
    ['+4 秒下令，+5 秒开始移动，后续位置记录中断','能证实移动。到位时间待核，先补查原队在防区的位置回执。']
  ];
  const notes = [
    '第二座完工后一直空着，也会发来同一条消息。只能确认建成。',
    '没看见出兵，所以两座工坊肯定都停产了。'
  ];
  function propose(r) {
    const short = r.limit === 20;
    return heading('这周，怎么安排练习？','1 月 4 日 · 周一 19:00') +
      split(`<h2>周一能学多久？</h2>
        <div class="row">${[20,60].map(n=>`<button class="btn ${(r.limit||60)===n?'primary':'secondary'}" data-act="r.${n}" aria-pressed="${(r.limit||60)===n}">${n} 分钟</button>`).join('')}</div>
        <div class="between"><h3>试排差异</h3><span class="pill">尚未应用</span></div>
        ${line('周一',short?'40 → 20 分钟 · 保留复盘、入课和辨认消息。':'40 分钟 · 复盘 8、入课 2、辨认消息 10、改线 12、作业 8。')}
        ${line('周二',short?'50 → 20 分钟 · 接着学改线和作业，19:20 结束。':'50 分钟 · 自主排位 40、赛后复盘 10。')}
        ${line('周三',short?'0 → 50 分钟 · 接收周二的排位和复盘。':'候补或休息')}
        ${line('周四、六','各 50 分钟 · 自主排位和复盘。')}
        ${box(short?'周二还剩 40 分钟，放不下完整的 50 分钟，首场整组顺延一天。':'与原计划相同。周一先留出 20 分钟，结业后再排首测。')}
        ${row(b('应用计划并开始复盘','apply'))}`,
        `<h2>首周预留</h2><div class="lr-count">190 分钟 · 3 场</div>
        <p>上海时间 19:00 起。其余每天最多 60 分钟，每周最多 10 场。排位在结业后开放。</p>
        ${detail('为什么先练判断？','<p>四题中答对三题，八成以上把握的两题只对一题。先回看九成把握的错题，再练何时补侦、何时直接调防。</p><p>双线恢复用时 16 秒和 28 秒，按时 1/2。两次操作无法解释这道错题。</p>')}`);
  }
  function note(r) {
    return heading('哪一步推断需要改？','个人复盘 · 8 分钟') + panel(`
      <div class="lr-step"><h2>「对手两座工坊都在持续出兵。」</h2>
      ${small('原错答 Q3 · 当时信心 90% · 仅有已见题和原答，无原局录像。')}</div>
      <p>当时只收到第二座工坊完工的消息，没看到出兵。选一句写进笔记，说明哪种情况也能解释这条消息。</p>
      ${r.comment ? `<p>我的笔记　${notes[r.note]}</p>
        ${box((r.note===0?'这条反例成立。':'没看到出兵也不能推断停产。')+'第二座空置时，完工消息依然成立。要确认持续生产，还要核对两处连续产出的记录。',r.note!==0)}
        <label>下次先查什么？（选填）<textarea rows="2" name="linReview" maxlength="200" data-draft="lrReview"></textarea></label>
        ${row(b('保存笔记并进入转型课','course'),b('修改笔记','edit','secondary'))}` :
        `<div class="choices">${notes.map((n,i)=>`<button class="choice ${r.note===i?'selected':''}" aria-pressed="${r.note===i}" data-act="r.note${i}">${n}</button>`).join('')}</div>
        ${row(btn('对照讲评','r.comment','primary',r.note==null))}`}
      ${small('已见复习 · 笔记单独保存，保留原错答，不加分。')}`);
  }
  const date = day => '1 月 ' + (4+day) + ' 日';
  const time = n => (19+Math.floor(n/60))+':'+String(n%60).padStart(2,'0');
  function schedule(s) {
    const end = s.c?.endDay ?? (s.monday===20?1:0);
    const minute = s.c?.endMinute ?? (s.monday===20?20:40);
    const day = end+(minute>40?1:0);
    const start = minute>40?0:minute;
    const first = Math.max(1,day+1), second = Math.max(3,first+1);
    return {day,start,end,minute,days:[first,second,Math.max(5,second+1)]};
  }
  const period = i => i<3?'首测':'延迟测验';
  const title = i => i%3===2?'同源反转对照':period(i)+' · 第 '+(i%3+1)+' 卷';
  const when = (s,i,lock=false) => {
    const {day,start}=schedule(s);
    return date(day+(i<3?0:7))+' '+time(start+i%3*8+(lock?(i%3===2?3:7):0));
  };
  function begin(s, late) {
    const {end,minute,day,start} = schedule(s);
    const on = day+(late?7:0);
    return heading(late?'七天后，还能作出同样的判断吗？':'换到新局，试试你的判断',late?'三场赛后复盘已保存':'转型课已结业')+
      panel(`<h2>${date(on)}　${time(start)}–${time(start+20)}</h2>
        <p>${date(end)} ${time(minute)} 课内结业。${late?'本期与首测相隔七天，次周另排 20 分钟。':day>end?'结业当天余量不足 20 分钟，顺延到次日。':'余量允许，结业后追加 20 分钟。'}</p>
        ${line('独立新局','先做两份各 8 分钟的无提示测验。模拟两局未见且来源独立。')}
        ${line('反转对照','再用 4 分钟，只改回报时间。单列为复习。')}
        ${small(late?'沿用首测题规，次周预留 20 分钟、0 场。':'首周含此次测验共 '+(178+(s.c?.spent??32))+' 分钟、3 场。按模拟时间推进。')}
        ${row(late?b('推进到延迟测验','delay'):b('追加 20 分钟并开始首测','start'))}`);
  }
  const answer = a => a==='check'?'先补侦':'直接调防';
  const logic = a => a==='check'?
    '只确认建成。立即花 10 补侦，确报安全就继续扩张，见敌同秒调防。到 +20 仍断信也调防，调防时总花费 70。':
    '只确认建成。放弃补侦，立即花 60 调防，+20 到位。如果没有来袭也承担这笔费用。';
  const rules = '见敌须在 +40 秒内到位，含第 40 秒。确报能在最迟启动时刻或更早改变调令，就必须先查。更晚则不能花侦察费。收到确报同秒可下令，无额外延迟。';
  function question(s,r,i) {
    const R=questions[i][1], d=r.draft;
    const form=`<h2>你会怎么做？</h2>
      <div class="choices">${['check','decline'].map(a=>`<label class="choice"><input type="radio" name="linAnswer" value="${a}" data-draft="lrChoice${i}" ${s.drafts['lrChoice'+i]===a?'checked':''}><span><strong>${answer(a)}</strong><br>${logic(a)}</span></label>`).join('')}</div>
      <label class="row">答前信心 <input type="number" inputmode="numeric" min="0" max="100" step="1" required name="linConfidence" data-draft="lrConfidence${i}" value="${esc(s.drafts['lrConfidence'+i]??'')}" placeholder="0–100"> %</label>
      ${r.error?`<p role="alert" class="warn">${r.error}</p>`:''}
      ${row(b('核对答卷','preview'),b('模拟超时','miss','ghost'))}`;
    const confirm=d?`<h2>核对答卷</h2><h3>${answer(d.a)} · 信心 ${d.confidence}%</h3><p>${logic(d.a)}</p>
      ${box('确认后锁定原卷，不能修改答案和信心。',true)}
      ${row(b('确认锁答','lock'),b('返回修改','editAnswer','secondary'))}`:'';
    return heading(title(i),when(s,i)+' · '+(i%3===2?'已见复习 · 4 分钟':'独立异局 · 8 分钟'))+
      panel(`<div class="lr-step"><h2>补侦可在 +${R} 秒确报</h2>
      <p>+0 收到第二座工坊完工的消息，未见出兵。侦察会回报来袭或安全，也可能断信。</p></div>
      <strong>可支 70 点　·　补侦 10 点　·　调防 60 点，耗时 20 秒</strong>
      <p>${rules}</p>
      ${r.miss?box('模拟本卷到期未交，不生成答卷，不能回补本题。',true)+row(b('确认模拟超时','confirmMiss','danger'),b('继续作答','cancelMiss','secondary')):confirm||form}`);
  }
  function feedback(i,a) {
    const R=questions[i][1];
    return R<=20 ? `确报最晚可在 +20 秒改变调令。先查后见敌，${R}＋20＝${R+20} 秒到，${R===20?'恰好达限':'余 '+(20-R)+' 秒'}。确报安全时只花 10 点。${a==='decline'?'直接调防能守住，但失去省下调防费的机会。':''}` :
      `等到确报再调，${R}＋20＝${R+20} 秒，晚 ${R-20} 秒。即使 +20 无条件调也要多花 10 点，消息已无法改变调令。直接调防花 60 点，+20 到位。`;
  }
  function receipt(s,r,i) {
    const q=r.sheets[i];
    const special=i===4 && q.a==='check';
    const go=b(i===2?'进入自主实践':i===5?'查看成长报告':'下一卷','next');
    let body;
    if(q.missed) body=box('已到期未交。缺测，无原卷、无成绩，保留这次空缺。',true)+row(go);
    else {
      body=`<h2>${answer(q.a)} · 信心 ${q.confidence}%</h2><p>${logic(q.a)}</p>${small('模拟回执 · '+questions[i][0]+' · '+when(s,i,true)+' 已锁卷，原答只读。')}`;
      if(!r.reveal) body+=row(b('查看讲评','review'));
      else if(!special) body+=box('<strong>'+(q.pass?'通过':'未通过')+'</strong>　'+feedback(i,q.a),!q.pass)+row(go);
      else if(r.appealed) body+=box('申诉已受理 · 模拟受理号 S04-15。整卷待核，暂停晋级。先完成反转对照，再看报告。',true)+row(go);
      else if(r.appeal) body+=`<h3>核对申诉 · 到位时限</h3><p>初判 41 秒。按原题同秒下令条款，确报 +20 秒即可调防，加 20 秒移动，应在 +40 秒到位。请复核答前送达的题规。</p>
        ${row(b('确认提交模拟申诉','send'),b('取消申诉','cancel','secondary'))}`;
      else body+=box('初判未通过 · 评阅记录按 +20 收报、+21 下令、+41 到位，判定晚 1 秒。',true)+
        `<h3>查原卷 · +20 秒确报</h3><p>${rules}</p>${row(b('对多计的 1 秒提出异议','appeal'))}`;
    }
    return heading(title(i),q.missed?'模拟超时':'本人原卷 · 已锁定')+panel(body);
  }
  function practice(s,r) {
    const j=r.logs.length, [event,text]=games[j];
    const day=schedule(s).days[j];
    return heading('自主排位 · 第 '+(j+1)+' 场',date(day)+' · '+(r.played?'19:40 赛后复盘':'19:00 赛前约定'))+
      panel(r.played?`<h2>${event}</h2>
        ${small('模拟比赛已结束 · 本人独控 40 分钟，以下为预置赛后记录。')}
        <div class="lr-step"><h3>我的复盘笔记</h3><p>${text}</p></div>
        <label>补充观察（选填）<textarea rows="2" name="linMemo" maxlength="200" data-draft="lrMemo${j}"></textarea></label>
        ${small('复盘用时 10 分钟。赛后回忆不能补作局中判断的依据。')}
        ${row(b('保存本场笔记','save'))}`:
      `<h2>找到第一条符合条件的消息</h2>
        <p>本人独控，第一次收到对方第二处同类生产设施完工消息时，还没有持续出兵的证据，并且能补侦或调防。</p>
        ${box('如果选择调防，核对原队能否在收报后 20 游戏秒内到达防区，含第 20 秒。')}
        ${small('模拟 40 分钟独立开局，局中无指导。结束后查看预置回执，再用 10 分钟复盘。')}
        ${row(b('模拟完成本场排位','play'))}
        ${j?detail('已存的赛后笔记',logbook(r)):''}`);
  }
  const logbook = r => r.logs.map((memo,j)=>line('第 '+(j+1)+' 场',
    `<strong>${games[j][0]}</strong><p>${games[j][1]}</p>${memo?'<p>'+esc(memo)+'</p>':''}`)).join('');
  function verdict(r,i,version) {
    const q=r.sheets[i];
    if(!q||q.missed) return '缺测';
    if(i===4&&r.appealed) return version===1?'待核':'通过';
    return q.pass?'通过':'未过';
  }
  function tally(r,j,v) {
    const result = [j,j+1].map(i=>verdict(r,i,v));
    const n = result.filter(x=>x==='通过').length;
    const m = n+result.filter(x=>x==='未过').length;
    return {n,m,score:m?n+'/'+m:'未测',range:n*50+'%–'+(n+2-m)*50+'%'};
  }
  function metric(name,{score,m,range},sub) {
    return `<div><strong>${name}</strong><div class="lr-count">${score}</div><p>覆盖 ${m}/2</p>${small(range+' · '+sub)}</div>`;
  }
  function original(s,r,i,v) {
    const q=r.sheets[i], [id,R]=questions[i];
    const status=verdict(r,i,v);
    const label=title(i)+'　'+status;
    if(q.missed) return detail(label,small('到期未交，未生成答卷，保留缺测。'));
    return detail(label,`<p>${id} · ${when(s,i,true)} 已锁卷 · 回报 +${R} 秒<br><strong>${answer(q.a)} · 信心 ${q.confidence}%</strong></p>
      <p>${logic(q.a)}</p>${small(rules)}
      ${status==='待核'?box('初判额外增加 1 秒，按 +41 秒记未过。已受理同秒条款申诉，暂不采信该判。',true):box(feedback(i,q.a),status==='未过')}`);
  }
  function report(s,r) {
    const v=r.version, pending=r.appealed&&v===1;
    const a=tally(r,0,v), d=tally(r,3,v);
    const ok=a.n+d.n===4;
    const failed=a.n+d.n<a.m+d.m;
    const next=(failed?'先按未过原卷补练调防时点和支出取舍。':'')+
      (a.m+d.m+(pending?1:0)<4?'另约未见新局补测，原空缺保留。':'');
    const desc=ok?'两期各通过两卷。课内必修、先修及否决检查通过，生产信号判断可进入下一阶段。':
      (pending?'延迟第 2 卷申诉待核，暂停晋级。':'两期尚未各通过两卷，暂缓晋级。')+next;
    const scheduled=schedule(s);
    const stamp=date(scheduled.day+7+(v===2?1:0))+' '+time(scheduled.start+25);
    const counts=r.sheets.filter(x=>!x.missed).length;
    const logs=detail('三场实战与笔记',logbook(r));
    const archive=detail('逐卷查看原答与裁决',r.sheets.map((q,i)=>original(s,r,i,v)).join(''));
    const initial=detail('复盘笔记与课程',`<p>Q3 原答仍记错。我的笔记　${notes[r.note]}</p>
      ${r.reviewNote?'<p>下次先查　'+esc(r.reviewNote)+'</p>':''}
      <p>讲评提醒　完工只证实建成，要确认双线持续生产还要核对连续产出。</p>
      <p>转型课已结业。六项课内练习与反转对照都按已见复习记录。</p>`);
    const version=v===2?box('<strong>申诉改判生效</strong>　模拟补回原题投递回执。两名独立评阅人按同一原规确认，收到消息同秒可调防，20＋20＝40 秒恰好达限。复核同规卷并核对重算结果后替代原判，原答、信心和锁卷时刻不变。'):'';
    let action;
    if(pending) action=r.rejudged?row(b('查看第 2 版','v2')):row(b('推进一天，查看复核结果','verdict'));
    else if(s.done) action=box('后续安排已保存。'+(ok?'保留下一阶段判断练习。':next)+'另约同条件实战，原机会保留待核。')+row(btn('回到我的学院','nav.home','secondary'));
    else if(r.lookup) action=box('模拟补查完成。第三场仍缺原队位置回执，保留待核。另约一场同条件实战和复盘，预估 50 分钟，时段待定。',true)+row(b('保存后续安排','finish'));
    else action=`<p>先查 ${date(scheduled.days[2])} 原队的到位反馈，再决定是否另约实战。</p>${row(b('补查第三场到位反馈','lookup'))}`;
    return heading('成长报告 · 第 '+v+' 版','截至 '+stamp+' · 上海时间')+
      panel(`<div class="between"><h2>${ok?'本轮判断达标':pending?'先核对同秒条款':'回看缺口'}</h2>
        ${v===2?b('回看第 1 版','v1','secondary'):''}</div><p>${desc}</p>
        <div class="lr-metric">${metric('首测通过',a,'独立新局')+metric('延迟通过',d,pending?'一卷待核':d.m<2?'含缺测':'独立新局')+metric('实战按时到位',{m:1,score:'1/1',range:'50%–100%'},'可判 1/3 场')}</div>
        ${small('通过数 ÷ 已判数。覆盖为已判数 ÷ 适格机会。区间按缺口全未过和全通过两端计算。')}
        ${version}${action}`)+
      panel(`<h2>证据与局限</h2>
        <p>三场两次机会，命令和移动都有记录，到位反馈只有一次。局中判断理由覆盖 0/2，实战改善未测。</p>
        <p>本轮留测及对照已锁 ${counts} 卷，缺测 ${6-counts} 份。反转对照另记复习，申诉不增卷。独立留测最多四卷，样本少，不能推算升分。</p>
        ${archive}${logs}${initial}`);
  }
  function init(s) {
    if(!s.r?.sheets) s.r={limit:60,logs:[],sheets:[]};
    return s.r;
  }
  function stage(s,r) {
    if(!s.applied) return 'plan';
    if(!s.noteDone) return 'note';
    if(!s.courseDone) return 'course';
    return r.step||'begin';
  }
  function view(s) {
    const r=init(s);
    const display={
      plan:()=>propose(r),note:()=>note(r),course:()=>heading('转型课','复盘已完成')+row(b('继续课程','course')),
      begin:()=>begin(s,false),late:()=>begin(s,true),question:()=>question(s,r,r.sheets.length),
      receipt:()=>receipt(s,r,r.sheets.length-1),game:()=>practice(s,r),report:()=>report(s,r)
    };
    return style+'<div class="stack lr">'+display[stage(s,r)]()+'</div>';
  }
  function act(s,a,el) {
    if(!a.startsWith('r.')) return;
    const r=init(s), k=a.slice(2), step=stage(s,r), i=r.sheets.length;
    const byName=n=>document.querySelector('[name="'+n+'"]');
    if(step==='plan') {
      if(k==='20'||k==='60') {
        r.limit=Number(k);
        requestAnimationFrame(()=>document.querySelector('[data-act="r.'+k+'"]')?.focus({preventScroll:true}));
        return 'stay';
      }
      if(k==='apply') {
        s.applied=true; s.monday=r.limit; s.statusText='首周计划已应用 · 回看 Q3';
      }
    } else if(step==='note'||step==='course') {
      if((k==='note0'||k==='note1')&&!r.comment) {
        r.note=Number(k.slice(-1));
        requestAnimationFrame(()=>document.querySelector('[data-act="r.comment"]')?.focus({preventScroll:true}));
        return 'stay';
      }
      if(k==='comment'&&r.note!=null) r.comment=true;
      if(k==='edit') r.comment=false;
      if(k==='course'&&r.comment) {
        if(!s.noteDone) {
          r.reviewNote=byName('linReview').value.trim().slice(0,200);
          delete s.drafts.lrReview;
        }
        s.noteDone=true; s.page='course'; s.statusText='复盘已保存 · 转型课';
      }
    } else if((step==='begin'&&k==='start')||(step==='late'&&k==='delay')) {
      r.step='question'; s.statusText=title(i);
    } else if(step==='question') {
      if(k==='preview'&&!r.miss&&!r.draft) {
        const pick=document.querySelector('[name="linAnswer"]:checked')?.value;
        const input=byName('linConfidence');
        r.error=!['check','decline'].includes(pick)?'请选择调防方案。':
          !input.value.trim()||!input.validity.valid?'请填写 0–100 的整数信心。':'';
        if(r.error) {
          requestAnimationFrame(()=>byName(pick?'linConfidence':'linAnswer')?.focus());
          return 'stay';
        }
        s.drafts['lrChoice'+i]=pick;
        s.drafts['lrConfidence'+i]=input.value;
        r.draft={a:pick,confidence:Number(input.value)};
      }
      if(k==='editAnswer'&&r.draft) delete r.draft;
      if(k==='miss'&&!r.draft) r.miss=true;
      if(k==='cancelMiss') r.miss=false;
      if((k==='lock'&&r.draft)||(k==='confirmMiss'&&r.miss)) {
        const q=r.miss?{missed:true}:{...r.draft,pass:i!==4&&((questions[i][1]<=20)===(r.draft.a==='check'))};
        r.sheets.push(q);
        r.step='receipt'; r.reveal=false;
        s.statusText=title(i)+(q.missed?' · 缺测':' · 已锁卷');
        for(const key of ['draft','miss','error']) delete r[key];
        delete s.drafts['lrChoice'+i]; delete s.drafts['lrConfidence'+i];
      }
    } else if(step==='receipt') {
      const q=r.sheets[i-1];
      if(k==='review'&&!q.missed) r.reveal=true;
      if(i===5&&q.a==='check'&&r.reveal&&!r.appealed) {
        if(k==='appeal') r.appeal=true;
        if(k==='cancel') r.appeal=false;
        if(k==='send'&&r.appeal) {
          r.appealed=true; r.appeal=false; s.statusText='原卷申诉已受理 · 待核';
        }
        return;
      }
      if(k==='next'&&(r.reveal||q.missed)) {
        if(i===3) {r.step='game'; s.statusText='首测结束 · 进入自主实践';}
        else if(i===6) {r.step='report'; r.version=1; s.statusText=r.appealed?'成长报告 · 申诉待核':'成长报告 · 安排下一步';}
        else {r.step='question'; s.statusText=title(i);}
        r.reveal=false;
      }
    } else if(step==='game') {
      if(k==='play') {r.played=true; s.statusText='第 '+(r.logs.length+1)+' 场结束 · 待复盘';}
      if(k==='save'&&r.played) {
        delete s.drafts['lrMemo'+r.logs.length];
        r.logs.push(byName('linMemo').value.trim().slice(0,200));
        r.played=false;
        s.statusText='已完成 '+r.logs.length+'/3 场实践与复盘';
        if(r.logs.length===3) r.step='late';
      }
    } else if(step==='report') {
      if(k==='verdict'&&r.appealed&&!r.rejudged) {
        r.rejudged=true; r.version=2; s.statusText='成长报告 · 改判已生效';
      }
      if(r.rejudged&&['v1','v2'].includes(k)) r.version=Number(k[1]);
      if(r.appealed&&r.version===1) return;
      if(k==='lookup') r.lookup=true;
      if(k==='finish'&&r.lookup) {
        s.done=true; s.statusText='已保存后续安排 · 可回看成长报告';
      }
    }
  }
  function milestone(s) {
    const r=s.r;
    if(!r||!s.courseDone) return 0;
    if(r.step==='report') return 5;
    if(r.sheets.length>3||['game','late'].includes(r.step)) return 1+r.logs.length;
    return 0;
  }
  function summary(s) {
    if(!s.applied) return '';
    const r=s.r, facts=['周一上限 '+s.monday+' 分钟'];
    if(s.noteDone) facts.push('Q3 笔记已存');
    if(s.courseDone) facts.push('转型课已结业');
    if(r.logs.length) facts.push('实战复盘 '+r.logs.length+'/3');
    if(r.version) {
      const d=tally(r,3,r.rejudged?2:1);
      facts.push('首测 '+tally(r,0,1).score,'延迟 '+d.score+'（覆盖 '+d.m+'/2）','实战到位覆盖 1/2');
    }
    if(r.appealed) facts.push(r.rejudged?'改判已生效':'申诉待核');
    if(s.done) facts.push('已安排下一步');
    return facts.join(' · ');
  }
  window.Progress={view,act,milestone,summary};
})();
