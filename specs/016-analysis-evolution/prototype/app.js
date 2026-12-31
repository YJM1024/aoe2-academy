(() => {
  'use strict';
  const simulator = window.Sim19;
  const content = document.getElementById('content');
  const notice = document.getElementById('notice');
  const nav = document.getElementById('views');
  let view = 'core';
  let timer;
  const pages = {
    core: ['定义', '双靶场生产分析', 'M12 3l9 5-9 5-9-5zM3 8v9l9 5 9-5V8M12 13v9', coreView],
    features: ['特征', '核查并行区间', 'M4 3v17h17M8 13v3m5-10v10m5-6v6', featureView],
    templates: ['模板', '选择分析问题', 'M3 4h18v16H3zM3 10h18M10 10v10', templateView],
    plan: ['计划', '估算执行计划', 'M3 4h7v6H3zM14 14h7v6h-7zM6 10v7h8M10 7h8v7', planView],
    run: ['运行', '处理超时账单', 'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M10 8l6 4-6 4z', runView],
    monitor: ['监控', '追踪抢攻误判', 'M2 12h5l3-8 4 16 3-8h5', monitorView],
    evolution: ['演化', '比较纠偏策略', 'M6 8v8M8 6h3a6 6 0 0 1 6 6v4M9 6a3 3 0 1 1-6 0 3 3 0 1 1 6 0M9 18a3 3 0 1 1-6 0 3 3 0 1 1 6 0M20 18a3 3 0 1 1-6 0 3 3 0 1 1 6 0', evolutionView],
    release: ['发布重算', '限域重算与发布', 'M12 16V3m-6 6 6-6 6 6M4 14v6h16v-6', releaseView]
  };
  const groups = { core: '分析设计', plan: '执行与巡检', evolution: '版本管理' };
  const icon = d => `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${d}"/></svg>`;
  const arrow = icon('M4 12h15m-6-6 6 6-6 6');
  const clean = text => String(text ?? '—').replaceAll('&','&amp;').replaceAll('<','&lt;')
    .replaceAll('>','&gt;').replaceAll('"','&quot;');
  nav.innerHTML = Object.entries(pages).map(([key,[label,,path]]) =>
    `${groups[key] ? `<div class="group">${groups[key]}</div>` : ''}
    <button type="button" data-view="${key}">${icon(path)}${label}</button>`).join('');
  const tag = (label, tone='') => `<span class="tag ${tone}">${clean(label)}</span>`;
  const panel = (title, body, extra='', kind='') => `<section class="panel ${kind}">
    <div class="panel-head"><h2>${title}</h2>${extra}</div>${body}</section>`;
  const grid = (first, second) => `<div class="split"><div class="stack">${first}</div><div class="stack">${second}</div></div>`;
  const action = (key,label,value,style='',selected) => `<button type="button" data-action="${key}"
    ${value !== undefined ? `data-value="${clean(value)}"` : ''} class="${style}"
    ${selected !== undefined ? `aria-pressed="${!!selected}"` : ''}>${label}</button>`;
  const options = (key,list,current,label,style='choices') => `<div role="group" aria-label="${label}" class="${style}">${
    list.map(([v,name])=>action(key,name,v,'',current===v)).join('')}</div>`;
  const nextLink = (key,label) => `<button type="button" class="go" data-go="${key}">${label}${arrow}</button>`;
  const note = (text,tone='') => `<p class="note ${tone}">${text}</p>`;
  const hint = text => `<p class="hint">${text}</p>`;
  const list = rows => `<dl>${rows.map(([k,v])=>`<div><dt>${k}</dt><dd>${v}</dd></div>`).join('')}</dl>`;
  const stats = rows => `<div class="stats">${rows.map(([k,v,u])=>`<div><div>${k}</div>
    <strong>${clean(v)}</strong>${u ? `<small>${u}</small>` : ''}</div>`).join('')}</div>`;
  const table = (head, rows) => `<table><thead><tr>${head.map(h=>`<th scope="col">${h}</th>`).join('')}</tr></thead><tbody>${
    rows.map(row=>`<tr>${row.map((v,i)=>i ? `<td>${v}</td>` : `<th scope="row">${v}</th>`).join('')}</tr>`).join('')}</tbody></table>`;
  const span = pair => `[${pair[0]}, ${pair[1]})`;
  const segments = ranges => ranges == null ? '—' : ranges.length
    ? ranges.map(r=>`<span class="interval">${span(r)}</span>`).join(' ') : '空集';
  const ms = value => value == null ? '—' : `${value} ms`;
  const words = {KNOWN:'已核实', UNKNOWN:'未知', NOT_APPLICABLE:'不适用', USE_DENIED:'用途受限', RESTRICTED:'无权读取'};
  const reason = {
    base:'两座同方独立设施有连续训练记录。并行时长可核，真实动机仍未知。',
    point:'5000 ms 时只观测到两座设施同时训练，无法确定持续时长。',
    same:'两条记录都属于 R1。需要两座独立设施才能求交。',
    caption:'标题只供展示。请改用获准参与计算的生产记录。',
    disjoint:'两座设施的训练记录完整，区间没有交集，并行时长为 0 ms。',
    revoked:'当前输入的读取许可已撤销，关联结果和计划均不可查。'
  };
  const sources = [['base','连续记录'],['point','同刻观测'],['disjoint','区间相离'],['same','同一设施'],['caption','仅有标题'],['revoked','撤销读权']];
  const windows = ['A17','A18','A19'].map(a=>[a,a]);
  const statusTag = c => tag(words[c.status],c.status==='KNOWN' ? 'good' : 'warn');
  const sourceControls = c => options('source',sources,c.source,'证据场景','choices pair') +
    note(reason[c.source],c.status==='KNOWN'?'':'warn');
  const blocked = c => panel('证据检查',sourceControls(c) + nextLink('core','返回定义检查输入'), statusTag(c));

  function timeline({core:c,features:f}){
    const [lo,hi] = c.window;
    const valid = c.status==='KNOWN';
    const width = (a,b) => `left:${a/200}%;width:${(b-a)/200}%`;
    const rows = [['靶场 R1',c.R1],['靶场 R2',c.R2],['全窗并行',f.parallel],['窗内并行',f.clipped]];
    const axis = `<div class="ticks">${[0,5,10,15,20].map(n=>`<span>${n}</span>`).join('')}</div>`;
    const chart = valid ? `<div class="plot" role="img" aria-label="训练时间轴，单位秒。${
      rows.map(([name,r])=>name+(r.length ? r.map(([a,b])=>a/1000+' 至 '+b/1000).join('、') : '无')).join('。')}">
      <div class="scale"><span>时间 / 秒</span>${axis}<span>时长</span></div>
      <div class="tracks">
        <div class="selection"><div class="highlight" style="${width(lo,hi)}"></div></div>
        ${rows.map(([name,r],i)=>`<div class="row line${i}">
          <b>${name}</b><div class="track">${r.map(([a,b])=>`<i title="${name}  ${span([a,b])} ms" style="${width(a,b)}"></i>`).join('')}</div>
          <span>${r.reduce((sum,[a,b])=>sum+b-a,0)/1000} s</span>
        </div>`).join('')}
      </div></div>` : `<div class="no-chart">${statusTag(c)}<strong>${reason[c.source]}</strong></div>`;
    return panel('生产时间轴 · 预览',
      `<div class="chart-caption"><span class="legend"><i></i>目标窗 ${span(c.window)} ms</span><span>含起点，不含终点</span></div>`+
      chart + (valid ? stats([['全窗并行',f.overlap_ms,'ms'],['窗内并行',f.local_ms,'ms'],['至少一座活跃',f.busy_ms,'ms'],['合计投入',f.facility_ms,'设施毫秒']]) : ''),
      options('manifest',windows,c.manifest,'选择窗口','segmented'),'timeline');
  }
  function coreView(s){
    const c=s.core;
    const inspect = panel('证据场景',sourceControls(c)+
      (c.status==='RESTRICTED' ? '' : list([['视角','P1 · 复盘'],['可知截止','20000 ms'],['分析范围','[0, 20000) ms']])),statusTag(c));
    const desc = c.status==='RESTRICTED' ? '' : panel('对象与约束',
      list([['分析对象','设施组合 P12 · 组合层'],['输入特征','每座设施的连续训练段'],['可用条件','同方、已建成、身份独立，记录覆盖全窗']]) +
      nextLink('features','检查区间与证据'));
    const boundary = c.status==='RESTRICTED' ? '' : panel('问题边界',
      `<p>两座靶场同时训练了多久？</p>${hint('求交集可核算并行。解释抢攻还需要施压目标和时机。')}`);
    return grid(timeline(s)+desc,inspect+boundary);
  }
  function featureView(s){
    const {core:c,features:f}=s;
    if(c.status!=='KNOWN')return blocked(c);
    const rows=[['R1 训练',segments(c.R1)],['R2 训练',segments(c.R2)],['全窗交集',segments(f.parallel)],['目标窗',span(c.window)],['窗内交集',segments(f.clipped)]];
    const comparison = c.manifest==='A17' ? '切到 A18，对照窗内总时长和两段依据。' :
      (f.sameScalar ? '相对 A17，时长相同。' : '相对 A17，时长改变。') +
      (f.sameSupport ? '窗内区间与窗口不变。' : '窗口或交集改变，须更新依据。');
    return grid(timeline(s) + panel('区间推导',list(rows),tag('毫秒')),
      panel('窗内时长',`<div class="total">${ms(f.local_ms)}</div>` +
        hint(f.clipped.length ? f.clipped.map(([a,b])=>`(${b} − ${a})`).join(' + ') + ' ms' : '完整记录中无交集') +
        note(comparison)+hint('局部计算需要拿到完整的并行区间。单独交付全窗总时长，无法还原窗口内的分布。')+
        nextLink('templates','查看模板如何使用特征'),tag(c.manifest,'good')) +
      panel('证据场景',sourceControls(c)));
  }
  function templateView({core:c,templates:t,plan:p}){
    if(c.status!=='KNOWN')return blocked(c);
    const labels = {OFF:t.enabled?'单问跳过':'未启用',SUPPORT:'命中',REJECT:'未命中',PENDING:'待核'};
    const active = key => t.obligations.includes(key) ? tag('必答','good') : tag('未加入');
    const requires = {NET_AND_PLAN:['扩军','净增兵力与扩充计划'],LOSS_MATCH:['补损','已核损失与对应补充'],TARGET_AND_TIME:['抢攻','施压目标与抢先时机']};
    const checks = t.obligations.includes('why');
    const single = p.mode!=='all';
    const reference = t.checked ? t.missing.map(code=>[requires[code][0],'缺'+requires[code][1]]) : Object.values(requires);
    const checkStatus = t.checked ? '已核' : checks ? (p.executed?'未运行':'预览') : '未加入';
    const message = single ? '单问只执行选中的公共问题，跳过动机核查。' :
      !checks ? '启用动机核查且存在并行记录时，才逐项核对扩军、补损与抢攻。' :
      t.checked ? '材料清单已核，三组支持依据都不齐。真实动机未知。' :
      p.executed ? '预算不足，动机核查未运行。下列材料要求尚待核验。' :
      '预览所需材料。执行计划后才能确认缺项。';
    return grid(panel('问题清单',
      options('template',[[false,'仅公共问题'],[true,'加查动机依据']],t.enabled,'选择模板')+
      table(['问题','使用的依据','要求'],[
        ['全窗并行','两座设施的连续训练记录',active('full')],
        ['动机核查','三类解释的支持材料',active('why')],
        ['局部并行','全窗交集与选定窗口',active('local')]])+
      note(single?'计划已限制为单问。恢复完整分析后再核模板适用性。': checks ? '全窗确认并行后，优先核查动机依据，再求局部时长。' :
        t.enabled ? '本例未满足正并行条件，保留公共问题。' : '移除专属模板后，全窗和局部问题仍要回答。')+
      nextLink('plan','按问题估算预算'),tag('专属模板 · '+labels[t.detector])),
      panel('动机依据',note(message,checks&&p.executed?'warn':'')+(checks?list(reference):''),tag(checkStatus))+
      panel('当前输入',list([['清单',c.manifest],['记录',sources.find(([v])=>v===c.source)[1]],['目标窗',span(c.window)+' ms']])+nextLink('core','更换输入')));
  }
  function planView({core:c,templates:t,plan:p,features:f}){
    if(c.status!=='KNOWN')return blocked(c);
    const status={READY:'待执行',PARTIAL:'部分完成',COMPLETED:'全部完成',BLOCKED:'已阻断'};
    const steps = [['F','全窗 F','规范两份记录、求交与计时',5],['W','动机 W','核对支持材料',1],
      ['L','局部 L',p.mode==='local'?'规范记录、求交、裁窗与计时':'复用前三步，裁窗与计时',p.mode==='local'?5:2]]
      .filter(([id])=>p.completed.includes(id)||p.pending.includes(id));
    const sufficient=p.required<=p.budget;
    const stepStatus=id=>!p.executed ? tag('待执行') : p.completed.includes(id) ? tag('已完成','good') : tag('未运行','warn');
    const controls = options('mode',[['all','完整分析'],['full','单问全窗'],['local','单问局部']],p.mode,'请求范围')+
      `<h3>可用预算 · WORK</h3>` + options('budget',[5,6,7,8].map(v=>[v,v]),p.budget,'预算')+
      note(sufficient ? `预算足够，本次预计使用 ${p.required} WORK。` :
        `还差 ${p.required-p.budget} WORK。按问题完整预留，预算不足的整条路线不执行。`, sufficient?'':'warn')+
      action('compute',p.executed?'重查本次执行':'执行模拟',undefined,'primary wide')+
      hint((p.mode!=='all'?'单问只处理选中问题，跳过专属模板。':'')+'新计划从冷启动计算。重查同一计划沿用原回执。');
    const output = {F:['全窗并行',ms(f.overlap_ms)],W:['动机依据','三组均缺证，动机未知'],L:['窗内并行',ms(f.local_ms)]};
    const result = stats([['逻辑调用',p.logical,'次'],['所需预算',p.required,'WORK'],['实算',p.computed,'次'],['复用',p.reuse,'次']])+
      table(['问题','执行步骤','开销','进度'],steps.map(([id,name,text,cost])=>[name,text,cost,stepStatus(id)]))+
      (p.executed ? list([...p.completed.map(id=>output[id]),['剩余预算',p.remaining+' WORK'],['待办',p.pending.map(id=>({F:'全窗',L:'局部',W:'动机'})[id]).join('、')||'无'],['恢复检查点',p.resume||'无需接续']]) : hint('执行后可查看已完成的问题、剩余预算和恢复位置。'))+
      hint('WORK 是模拟程序计算单位，复用不扣点。此处没有模型调用。');
    return grid(panel('请求与预算',controls,tag(c.manifest))+nextLink('templates','调整模板'),
      panel('执行明细',result,tag(status[p.status],p.status==='COMPLETED'?'good':p.executed?'warn':''))+
        nextLink('run','另看模型超时演练'));
  }
  function runView({run:r}){
    const names={HOLD:'已预占',TIMEOUT_UNKNOWN:'超时待对账',COMPLETED:'已核账',REPEAT:'重复回执',CONFLICT:'账单冲突',SETTLED:'争议已结'};
    const actions=[['timeout','模拟超时'],['retry','尝试重发'],['receipt','接收迟到回执'],['repeat','再收相同账单'],['dispute','注入 350 MU 冲突'],['settle','核清争议']];
    const preferred={HOLD:'timeout',TIMEOUT_UNKNOWN:'receipt',COMPLETED:'repeat',REPEAT:'dispute',CONFLICT:'settle'};
    const ledger = stats([['已发请求',r.sends,'次'],['占用',r.held,'MU'],['已入账',r.posted,'MU'],['可用',r.available,'MU']])+
      `<div class="budget" aria-hidden="true"><i style="width:${r.posted/6}%"></i><b style="width:${r.held/6}%"></b></div>`+
      list([['预算上限','600 MU'],['保守预占','120 × 2 + 40 × 1 + 30 × 4 = 400 MU'],
        ['最终费用',r.event==='SETTLED' ? '原账 300 + 补差 50 = 350 MU' : r.feeKnown ? '100 × 2 + 20 × 1 + 20 × 4 = 300 MU' : '未知 · 待核实']]) +
      note(r.domainFrozen ? '同一账单改报 350 MU。保留原账 300 MU，冻结新发，等待裁决。' :
        r.event==='TIMEOUT_UNKNOWN' ? '远端状态未知。保留预占，禁止重复发单。' :
        r.feeKnown ? '缓存输入已从普通输入扣除，输出含推理。重复回执不重扣。' :
        '预算已预占，请求尚未发送。MU 为本题模拟费用单位，未接入真实服务。',r.domainFrozen||r.event==='TIMEOUT_UNKNOWN'?'warn':'');
    return grid(panel('单次调用账本',ledger,tag(names[r.event],r.feeKnown?'good':'warn'))+
      panel('独立材料 · 补损候选',`<p>损失 2 人，随后补入 2 人。说明中提到“空出来的两个位置补齐”。</p>`+
        hint(r.reading==='replace' ? '回执核验后，可保留补损这一候选读法。实际动机未知。' : '等待有效回执。相同数量无法证明真实动机。')),
      panel('重放账单事件',`<div class="stack compact">${actions.map(([key,name],i)=>
        action(key,`<span>${i+1}</span>${name}`,undefined,key===preferred[r.event]?'primary step':'step')).join('')}</div>`+
        hint('可反复接收同一回执，观察请求数与确认金额。'))+nextLink('monitor','查看独立巡检案例'));
  }
  function monitorView({monitor:m}){
    const received=id=>m.feedback.includes(id);
    const cards = [['e1','自动巡检','仅凭正并行就给出抢攻。'],['e2','读者反馈','报告没有给出施压目标与时机。']].map(([id,name,desc])=>
      `<div class="event"><div><strong>${name} · ${id}</strong>${hint(desc)}</div>${action('feedback',received(id)?'重复投递':'接收反馈',id,received(id)?'':'primary')}</div>`).join('');
    return grid(panel('异常收件箱',cards+hint('先接收 e1，再重投 e1，最后接收 e2。两份反馈定位到同一个出错结果。'),tag('发现样本 J1'))+
      panel('合并结果',stats([['有效事件',m.events],['问题记录',m.findings],['独立来源',m.independent],['已收至序号',m.cursor]])+
        list([['投递次数',m.received],['已接收事件',m.feedback.join('、')||'无'],['去重后开销',m.work+' WORK']])+
        (m.trigger?note('已触发整理，隔离错误解释及其依赖。并行时长单独核对。','warn'):hint('接收事件后按出错结果和判据归并。'))),
      panel('出错位置',list([['旧规则','AT0 · 隔离重放'],['判断对象','双靶场 P12'],['症状','无依据报抢攻']])+
        hint('单个错误足以提出纠正。验证新规则还需要独立样本。'))+
      panel('候选修订 PF1','<p>给出解释前，逐类检查必需的两项证据。无充分依据时保留未知。</p>'+
        nextLink('evolution','在留出组比较策略')));
  }
  function evolutionView({evolution:e}){
    const verdict={IDLE:'待比较',SIM_PASS:'合成域达线',REJECT:'拒绝',BLOCK_BEFORE_OPEN:'开验前拦截'};
    const passed=e.status==='SIM_PASS';
    const test = options('evaluate',[['AT1','AT1 · 逐类核证'],['ATbad','ATbad · 全答未知'],['polluted','H8 同源污染']],e.arm,'评测输入')+
      hint('重选同一方案沿用原报告。更换方案会重新评测，发布演练回到停用状态。');
    let body = note('选择一种输入，在八个独立机会中与旧规则 AT0 比较。');
    if(e.status==='BLOCK_BEFORE_OPEN'){
      body = note('拒绝开验。H8 与发现样本 J1 同源，不能删掉一题后按七题通过。换回未暴露的独立组后再评。','warn');
    }else if(e.status!=='IDLE'){
      const labels={A:'抢攻',E:'扩军',R:'补损',U:'缺证'};
      const hits=e.answers.map((a,i)=>`<div class="${a===e.reference[i]?'hit':'miss'}"><b>H${i+1}</b>
        <strong>${labels[a]}</strong><span>参考${labels[e.reference[i]]}</span></div>`).join('');
      body = table(['策略','全对','错报抢攻','开销','p95'],[
        ['AT0',e.baseline.exact+' / 8',e.baseline.wrongA,e.baseline.work+' WORK',e.baseline.p95+' ms'],[e.arm,e.exact+' / 8',e.wrongA,e.work+' WORK',e.p95+' ms']])+
        `<div class="answers">${hits}</div>`+
        note(passed ? 'AT1 达到本题门槛。可以另批限域试算，尚未批准发布。' :
          '拒绝该版。全部保留未知虽避免了错报，也漏掉了六个有充分证据的机会。',passed?'':'warn');
    }
    const ref = panel('比较判据',list([['正确集合','至少 7 / 8，较旧版至少多 2 项'],['每类正确','至少 1 / 2，且不低于旧版'],['错误抢攻','0 项'],['缺证时误报','0 项'],['每组上限','16 WORK · p95 ≤ 25 ms']])+
      hint('仅核对支持哪些解释。真实动机始终未知，合成组结果不代表线上准确率。'));
    return grid(panel('留出组检验',test+body+(passed?nextLink('release','进入限域重算'):''),tag(verdict[e.status],passed?'good':e.status==='IDLE'?'':'warn')),
      ref+panel('候选规则 AT1',list([['抢攻','目标与施压时机'],['扩军','净增与扩充计划'],['补损','损失与对应补入']])));
  }
  function releaseView({release:r,evolution:e}){
    const eligible=e.status==='SIM_PASS';
    const active=r.status==='ON';
    const reset=action('releaseReset','重置发布');
    if(r.status==='RESTRICTED')return panel('发布记录',note('已撤权，当前记录不可读取。重置发布可另开一次演练。','warn')+reset,tag('无权读取','warn'));
    const controls=(buttons)=>`<div class="actions">${buttons.join('')}</div>`;
    const auth=panel('1　批准试算范围',
      (eligible ? hint('仅限 H1–H8 的分析用途。更新 8 份依据与 1 份汇总，增量和同版全量分别预留 16 WORK。') :
        note('需要先让 AT1 在独立组达线。','warn')+nextLink('evolution','返回 GP1 比较策略'))+
      controls([action('approve','批准限域试算',undefined,eligible&&!r.approved?'primary':'')]),
      tag(r.approved?'已批准':'待批准',r.approved?'good':''));
    const faults=[['skip','漏换 H1 依据'],['window','沿用 A17 窗口'],['edge','旧空查缺反向边'],['empty','漏掉补录结果'],['target','错用全量件']];
    const diff = r.diff.length ? note(r.diff.map(clean).join(' · '),'warn') : '';
    const rebuild=panel('2　核对重算结果',
      options('rebuild',faults,r.fault,'注入差异','choices faults') +
      hint('同场景沿用原核差报告。更换故障按同一协议重开独立演练，原终审失效。仅演示流程，不实发或重复消耗授权。无故障重算回到 H1–H8。')+
      action('rebuild','无故障重算并核对','clean',r.approved&&!r.reviewed?'primary':'')+
      (r.incremental || r.full ? list([['增量',clean(r.incremental)],['同版全量',clean(r.full)]]) : '')+diff+
      (r.fault==='clean'&&!r.diff.length ? note('两路一致。H1 和 H2 的值相同，依据仍要更新。') : ''));
    const review=panel('3　复核与切换',
      controls([action('review','模拟独立终审',undefined,r.fault==='clean'&&!r.reviewed?'primary':''),
        action('publish','模拟索引故障',false),action('publish','核验并切换',true,r.reviewed&&!active?'primary':'')])+
      hint('待发件必须是获批的增量结果。索引不全时两个目标都不切换。'),
      tag(active?'原终审已用':r.reviewed?'终审通过':'未签收',r.reviewed?'good':''));
    const summary = panel(active?'当前生效':'当前停用',
      list([['事件序号',r.sequence],[active?'分析清单':'停用清单',clean(r.manifest)],[active?'报告':'停用报告',clean(r.report)],['教学用途','停用']])+
      (r.revoked ? note('序 4 独有依据已撤权。序 5 使用独立来源，仍可保留。','warn') : '')+
      `<h3>切换记录</h3><ol class="history">${r.history.map(entry=>`<li>${clean(entry)}</li>`).join('')}</ol>`,
      tag(active?'分析启用':'已停用',active?'good':'warn'));
    const delivery = panel('序 4 · 消费者确认',r.delivery.length ? list([
      ['通知',r.delivery.map((x,i)=>(i?'乙':'甲')+(x==='ACK'?'已确认':'未确认')).join(' · ')],
      ['报告甲',r.used?'已读且采用':r.read?'已读，未证实采用':'未证实读取或采用']])+
      controls([action('retryDelivery','补投乙'),action('read','甲读回'),action('use','甲采用')]) :
      hint('成功切到 AT1 后，可补发未确认的通知并核对实际采用。'));
    const restore=panel('4　验证回退',hint('先切到独立合格的 AT2。可直接回退到 AT1，或先撤掉 AT1 的依据再尝试回退。')+
      controls([action('next','切至 AT2'),action('revoke','撤销 AT1 依据'),action('rollback','申请回退到 AT1')])+
      (r.rollbackTo ? note(`前序 ${r.prior}，回退目标 ${r.rollbackTo}。`) : '')+
      `<div class="reset-line">${reset}<span>仅重开发布演练</span></div>`);
    return grid(auth+rebuild+review+restore,summary+delivery);
  }

  function render(s){
    const [label,title,,draw] = pages[view];
    const scope = {
      core:'D04 · 设施组合',features:'D04 · 生产记录',templates:'D04 · 问题范围',plan:'D04 · 程序计算',
      run:'M1 · 独立账单',monitor:'J1 · 独立巡检',evolution:'GP1 · 合成评测',release:'GP1 · 限域演练'
    };
    nav.querySelectorAll('button').forEach(el=>{
      if(el.dataset.view===view)el.setAttribute('aria-current','page');
      else el.removeAttribute('aria-current');
    });
    document.getElementById('location').textContent=label;
    document.title=label+' · 分析工作台 · 帝国学院';
    content.innerHTML=`<div class="heading"><h1>${title}</h1>${tag(scope[view])}</div>${draw(s)}`;
  }
  function announce(text){
    clearTimeout(timer);
    notice.textContent=text;
    notice.classList.toggle('visible',Boolean(text));
    timer=setTimeout(()=>notice.classList.remove('visible'),4800);
  }
  document.addEventListener('click',event=>{
    const el=event.target.closest('button');
    if(!el)return;
    const {view:key,go,action:name,value}=el.dataset;
    if(key || go || name==='reset'){
      view=key||go||'core';
      render(name==='reset'?simulator.reset():simulator.state());
      announce(name==='reset'?'演练已重置。':'');
      window.scrollTo(0,0);
      if(go)content.focus({preventScroll:true});
      return;
    }
    const input=name==='budget'?Number(value):value==='true'?true:value==='false'?false:value;
    const next=simulator.act(name,input);
    render(next);
    announce(next.notice);
    // Only restore focus to the exact action, including its value, after rerender.
    const anchor=Array.from(content.querySelectorAll('button')).find(b=>b.dataset.action===name && b.dataset.value===value);
    (anchor||content).focus({preventScroll:true});
  });
  render(simulator.state());
})();
