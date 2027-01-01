/* 017 r1 · T015. Offline, synthetic projections only. No persisted user data.
 * One session, independent clocks. The work and bill pages share only M1.
 * View/section ids are presentation keys, never production authority. */
(() => {
  'use strict';
  const metric = (label, value, detail = '', tone = 'neutral') => ({label, value: String(value), detail, tone});
  const link = (view, label) => ({view, label});
  const table = (columns, rows, caption) => ({columns, rows, caption});
  const action = (id, label, when = true, why = '', tone = 'neutral') =>
    ({id, label, tone, ...(when ? {} : {disabledReason: why || '请先完成前一步'})});
  const view = (title, lead, metrics, sections) => ({title, lead, metrics, sections});
  const accept = (message, code = 'ok') => ({ok:true, code, message});
  const reject = (message, code = 'blocked') => ({ok:false, code, message});
  const copy = value => JSON.parse(JSON.stringify(value));
  const profiles = [
    // examples/loads.json: id, label, games, copies, sessions, imports/min, slots, service seconds.
    ['local','本地单局',1,1,1,0,1,30],
    ['100k','十万局',100000,3,20,3,2,30],
    ['1m','百万局',1000000,3,80,12,8,30],
    ['10m','千万局',10000000,3,200,48,32,30],
    ['multi','多用户',1000000,3,500,12,8,30]
  ].map(([id,label,games,copies,sessions,imports_min,slots,service_s]) =>
    ({id,label,games,copies,sessions,imports_min,slots,service_s,full_games:games,storage_mu_gib_month:20}));
  const first = () => ({
    revision:0, events:[],
    g:{reader:'a', revoked:false, renewed:false, source:true, stack:[], anchor:0, late:false, mismatch:false},
    queue:0, m:{t:0, canceled:false, independent:false, selected:0, entries:[['hM','预占',400]]},
    release:0, recovery:'idle', replica:null, capacity:{...profiles[0]}
  });
  let s = first();

  // core.fixture, navigation.fixture and access D01..05. Only a has the additional
  // original navigation grants. New grants authorize an excerpt, not earlier hops.
  const path = ['比赛中心','录像','决策','知识图谱','同版 Wiki','战情室','异局训练'];
  const routeNotes = [
    's1 · 14/g1@1，选中比赛行 g1，列 replay，焦点 openReplay。',
    '轨 track1 · 同刻第 2 组 ev2。双镜暂停无声，事件面板，焦点 openDecision。',
    '只见 N17/d1@1 的已知前缀。未揭晓，不能提交或携带后验信息。',
    '另授 47/k1@1。设施在场仍需核实可用条件。两个入口同根只计一次，反例另核。',
    '按 N03/b1@1 和 08/rules1@1 核对 12/building1@1 的可用条件，不取最新版本。',
    '另授 73/plan1@1 备战预览。同一父态 120 木，两支分别用 90 和 45，不合并消耗或回写原局。',
    '另授异局 14/g2@1 的 71/ex2@1 题面。seat2 截止 6000 ms · 序 1。这里只预览，不作答或揭晓。'
  ];
  const permitted = (key,g=s.g) => g.source &&
    ((key==='a' && !g.revoked) || key==='b' || (key==='c' && g.renewed));
  const readers = () => Number(permitted('a') || permitted('c')) + Number(permitted('b'));
  const readerName = () => !permitted(s.g.reader) ? '不可用' : s.g.reader==='b' ? 'u2 可读' : 'u1 可读';
  function clearReader(key) {
    Object.assign(s.g,{reader:key, stack:[], anchor:0, late:false, mismatch:false});
    s.events = s.events.filter(e => !['access','data'].includes(e.view));
  }
  function dataView() {
    const g=s.g, i=g.anchor;
    if (!permitted(g.reader) || g.reader!=='a') {
      const ok=permitted(g.reader);
      return view('数据',ok?'当前只获准查看答案摘录。':'已清除原视图、回程与旧响应。',[
        metric('当前读者',readerName(),'',ok?'good':'warn'),
        metric('回程层数','0'), metric('旧视图','已清场')
      ],[{
        id:'data.route', title:ok?'独立读取':'访问已关闭',
        note:ok?'N22/res1@1 · answer 受限摘录。仅限复核，未继承原读者的复盘导航。':'404 unavailable · 旧链接不能恢复权限。',
        links:[link('access','检查读者许可')]
      }]);
    }
    return view('数据','按另授的只读路径逐层进入，再沿原路返回。后四层展示合成接入，未接真实内容。',[
      metric('当前入口',path[i],readerName()),metric('回程层数',g.stack.length+' / 6'),
      metric('原局截止','9000 ms · 序 2','seat1 · 玩家视角')
    ],[{
      id:'data.route', title:'跨模块往返', path, index:i, note:routeNotes[i],
      actions:[
        action('data.next',i<6?'进入'+path[i+1]:'已到末层',i<6,'已到末层，请逐级返回'),
        action('data.back',i?'返回'+path[i-1]:'返回上层',i>0,'当前为起始页')
      ], links:[link('access','检查访问权')]
    },{
      id:'data.anchor', title:'原局定位',
      note:'每次返回重验原签、版本、席位与视角，清掉目标层。异局和推演不继承原局事实。',
      table:table(['定位项','确认值'],[
        ['比赛与轨道','s1 · g1 · track1@1'],['原局实例','42 · 第 1 代 · 18/obj1@1'],
        ['版本','21/f1@1 · 35/t1@1 · b1 · rules1@1'],
        ['原局截止','9000 ms · 序 2 · seat1'],
        ...(i===1?[['双镜','A (18,23) ×2 · B (44,31) ×1'],['活动镜头','B · 暂停无声 · map1-grid']]:[])
      ],'已确认的原局位置')
    },{
      id:'data.proof', title:'近似输入对照',
      note:(g.late?'送达序 3 已排除。':'发生、可知与送达均为同刻第 2 项。')+
        (g.mismatch?'第 2 代不能代替原实例。':'同号仍须核对代次。'),
      actions:[action('data.late','改为同刻送达序 3'),action('data.wrong','换同号第 2 代')]
    }]);
  }
  function accessView() {
    const g=s.g, count=readers();
    const status=k=>permitted(k)?'可读':'不可用';
    return view('权限','独立管理视角。两条消费许可共用一个来源，撤一条只影响其依赖链。',[
      metric('有效读者',count+' / 2','',count?'good':'warn'),
      metric('当前视图',readerName()),metric('原链',permitted('a')?'有效':'已封'),
      metric('共同来源',g.source?'有效':'已撤')
    ],[{
      id:'access.readers',title:'许可与新读',
      note:'u1 属于 team1，u2 独立获权。旧链失效后需另开合法视图，重新签发不能恢复旧链接。',
      table:table(['读者','许可','复核摘录'],[
        ['u1','gr1@1 · 第 1 代',status('a')],['u2','gr2@1 · 第 1 代',status('b')],
        ...(g.renewed?[['u1','gr1@2 · 第 2 代',status('c')]]:[])
      ],'当前许可判定'),
      actions:[
        action('access.revoke','撤去 gr1 原许可',g.source,'共同来源已撤','warn'),
        action('access.old','试旧回程与迟到响应',g.revoked||!g.source,'请先撤权'),
        action('access.u2','以 u2 新开读取'),
        ...(g.reader==='b'&&g.source&&(!g.revoked||g.renewed)?[action('access.u1','以 u1 新开读取')]:[]),
        action('access.renew','另签 gr1 第 2 代',g.revoked&&g.source,'需先撤原代且有合法来源'),
        action('access.source','撤共同来源',true,'','warn')
      ],links:[link('data','查看当前读者')]
    },{
      id:'access.boundary',title:'受控范围',
      note:!g.source?'双方均拒。受控投影、搜索、缓存、旧回程、旧回执和导出后段均关闭。':
        g.revoked?'原链 404 unavailable。旧缓存、通知、导出后段与回执不可见。已交付独立件不能保证追回，另按 ER07 处置。':
        '只授 answer 字段，不授导出。受控传输须逐段复核，已交付的独立件另查许可和处置。'
    }]);
  }
  function accessStep(id) {
    const g=s.g;
    switch(id) {
      case 'data.next':
        g.stack.push(g.anchor);
        return accept('已重验只读位置，进入'+path[++g.anchor]+'。');
      case 'data.back':
        g.anchor=g.stack.pop();
        return accept('已清目标层，恢复'+path[g.anchor]+(g.anchor===1?'双镜，暂停无声。':'原位置。'));
      case 'data.late':
        g.late=true;
        return reject('送达序 3 超过截止序 2，已排除，原位置不动。','late_delivery');
      case 'data.wrong':
        g.mismatch=true;
        return reject('同号第 2 代与原实例不符，拒绝替换。','wrong_generation');
      case 'access.revoke':
        if (g.revoked) return accept('重复撤原代，不影响独立许可或新签。','replay');
        g.revoked=true;
        if (g.reader==='a') clearReader(null);
        return accept('00:01 撤去 gr1 原代，原链 404 unavailable，u2 仍可新开。');
      case 'access.old':
        return reject('404 unavailable · 旧回程、旧回执及迟到响应均拒绝。','unavailable');
      case 'access.u2':
        if (!permitted('b')) return reject('404 unavailable · 共同来源已撤。','unavailable');
        clearReader('b');
        return accept('u2 可读 · gr2@1 新视图，仅复核摘录。');
      case 'access.u1':
        clearReader(g.revoked?'c':'a');
        return accept('u1 已另开授权视图，未沿用其他读者的位置。');
      case 'access.renew':
        if (g.renewed) return accept('原签发已完成，不增代。','replay');
        g.renewed=true;
        clearReader('c');
        return accept('00:03 另签 gr1@2，u1 新视图只读摘录。旧许可仍封。');
      case 'access.source':
        g.source=false;
        clearReader(null);
        return accept('共同来源已撤，双方均拒。已清受控投影。');
    }
  }

  // jobs.queue is separate from the single paid work item in jobs.M1 / models.M1.
  const queues = [
    ['运行中','A1 · A2 · B1 · B2','sA 借满四槽，1、2 仅供导入。'],
    ['待让位','A1 · A2 · B1 · B2','sB 的 I1、D1 等待。B2、A2 在完整断点让位，不强杀。'],
    ['已让位','A1 · D1 · B1 · I1','两空间各用两槽，A2、B2 排队。'],
    ['暂停中','A1 · D1 · B1 · I1','B1、B2 停新派。B1 等待完整断点和在途核清。'],
    ['已暂停','A1 · D1 · 空闲 · I1','B1 已到断点。B2 暂停，A2 不能占普通槽。'],
    ['已恢复','A1 · D1 · B1 · I1','复核冻结件、前驱、水位、权限和额度。B1 第 2 代，原工作续办，A2、B2 等待。']
  ];
  const qSteps = ['enqueue','yield','pause','checkpoint','resume'];
  const mTitle = m => m.canceled ? '已取消' :
    m.selected ? '已选定' : m.t===35 ? '旧件隔离' : m.t===30 ? '已接管' :
    m.t===10 ? '已超时' : m.t===1 ? '已实发' : '已预占';
  function bill(m) {
    let held=0,posted=0;
    for (const [,kind,v] of m.entries) {
      if (kind==='实结') posted+=v;
      else held+=kind==='预占'?v:-v;
    }
    const frozen=m.t===42||m.t===43;
    return {held,posted,free:600-held-posted,frozen,
      state:frozen?'争议冻结':m.t>=44?'已裁定':m.t>=40?'已核账':m.t?'费用待核':'已预占'};
  }
  function jobsView() {
    const q=s.queue, m=s.m, t=m.t, [status,slots,note]=queues[q];
    const lease=m.canceled?'已封代':m.selected?'已交件':t>=30?'a2 · 第 2 代':'a1 · 第 1 代';
    return view('任务','四槽排队与 M1 付费任务独立。只有 M1 与模型页共用一次发送和一份账。',[
      metric('批次',status,q===5?'B1 第 2 代':'B1 第 1 代'),
      metric('槽位',(q===4?3:4)+' / 4'),metric('M1',mTitle(m),'+'+t+' 秒'),
      metric('持有状态',lease,'选定 '+m.selected+' 件')
    ],[{
      id:'jobs.queue',title:'四槽排队',note,
      metrics:[metric('按槽号排列',slots,q===4?'3 号槽保留空闲':'1、2 导入 · 3、4 普通')],
      actions:qSteps.map((key,i)=>action('jobs.'+key,
        ['互动与导入入队','在断点让位','暂停批次','核清断点','恢复批次'][i],q===i,q>i?'本步已完成':'请先完成前一步'))
    },{
      id:'jobs.lease',title:'M1 · 失联接管',
      note:t<10?'先到模型页实发并触发超时。':
        m.canceled?'取消后原占用留到核账，迟到件不得采用。':
        t<30?'到 30 秒由 a2 接管，或选 20 秒取消分支。':
        t<35?'a2 仅核原凭据，不得另发。请试旧持有人交件。':
        t<36?'原件已隔离。由 a2 复核来源、计划与资格后，才可选定。':
        'a2 核验 a1 产物，只选一次候选件。未签业务答案。',
      table:table(['约束','M1 记录'],[
        ['工作','s1 · 67/runM@1 · all · ["M1","SM","classify",1,0]'],
        ['输出','i1 / candidate · 选定 '+m.selected+' 件'],
        ['a1','第 1 代 · [0,30) 秒'+(m.canceled?' · 20 秒取消':'')],
        ['a2',!m.canceled&&t>=30?'第 2 代 · [30,60) 秒 · 仅复核':'未创建'],
        ['原件',t<35?'尚未返回':m.canceled?'仅留账据':m.selected?'由 a2 选定':'拒绝 a1 旧写入']
      ],'一次尝试不能替代另一代写入'),
      actions:[
        action('jobs.takeover','30 秒接管',t===10,'先实发并超时，尚未取消'),
        action('jobs.cancel','20 秒取消',t===10,'只在超时后、接管前可选','warn'),
        action('jobs.late','试旧租约迟交',t>=20,'先接管或取消'),
        action('jobs.select','a2 复核选定',t===35&&!m.canceled,'需接管并收到原件，且未取消')
      ], links:[link('models',t<10?'去实发与超时':'查 M1 原账')]
    }]);
  }
  function modelsView() {
    const m=s.m, t=m.t, b=bill(m);
    return view('模型','M1 · 模拟账户 acctM，限额 600 MU。超时只查原发送，核验候选件和结算费用分别判断。',[
      metric('费用状态',b.state,'+'+t+' 秒',b.frozen?'bad':t>0&&t<40?'warn':'neutral'),
      metric('预占',b.held+' MU'),metric('实结',b.posted+' MU'),
      metric('可用',b.free+' MU',b.frozen?'余额冻结，不可新派':'上限扣除占用与实结')
    ],[{
      id:'models.bill',title:'发送与核账',
      note:'实发 '+Number(t>0)+' 次 · 选定 '+m.selected+' 件 · 实结 '+b.posted+' MU · 可用 '+b.free+' MU。'+
        (!t?'已占 hM。先模拟唯一一次发送。':t<10?'等待回执，下一步模拟超时。':
          t<35?'转任务页接管或取消，再试迟到原件。':t===35&&!m.canceled?'转任务页由 a2 复核选定。':
          t<40?'按原始收费事实核对 bM。':m.canceled?'仅核账，取消后无交付。':
          b.frozen?'同一收费事实出现异额，冻结本域，补占 100 MU 等待裁定。':
          t<42?'重放同额不再扣款，可注入异额。':'已补记差额 50 MU，重复裁定不重复收取。'),
      metrics:[metric('发送','实发 '+Number(t>0)+' 次',t?'sM · 仅此一次':'预占不等于实发'),
        metric('业务',mTitle(m),'选定 '+m.selected+' 件'),
        metric('独立程序',m.independent?'已完成':'可运行','不占 M1 额度')],
      actions:[
        action('models.send',t?'试重复发送':'实发 sM'),
        action('models.timeout','10 秒超时',t===1,'只在首次实发后触发'),
        action('models.program','执行独立程序'),
        action('models.settle',t>=40?'重放 300 MU':'按原账结 300 MU',t>=35&&(m.canceled||!!m.selected),'先在任务页处理迟到原件'),
        action('models.dispute',t>=42?'重放异额':'注入冲突 350 MU',!m.canceled&&t>=40,'需主线结账 300 MU','warn'),
        action('models.resolve',t>=44?'重放裁定':'裁定 350 MU',t>=42,'需出现同项争议')
      ], links:[link('jobs','检查 M1 租约与迟交')]
    },{
      id:'models.entries',title:'追加分录',
      note:'同一事实按 bdM / mock / acctM / rM / inference / 2027-01 去重。实结按净额计，重放不能再扣。',
      table:table(['分录','动作','金额'],m.entries.map(([id,k,v])=>[id,k,v+' MU']),'M1 · 唯一账据')
    }]);
  }
  function jobStep(id) {
    const m=s.m;
    if (qSteps.includes(id.slice(5))) return accept(queues[++s.queue][2]);
    switch(id) {
      case 'models.program':
        m.independent=true; return accept('独立程序已完成，M1 不变。');
      case 'models.send':
        if (m.t) return reject('禁止重发，实发 1 次。只查 sM 原凭据。','no_resend');
        m.t=1; return accept('实发 1 次，sM 已留 N25。');
      case 'models.timeout':
        m.t=10; return accept('实发后超时，保留 400 MU。请到任务页接管或取消。','timeout');
      case 'jobs.takeover':
        m.t=30; return accept('a2 第 2 代接管，仅核原件。');
      case 'jobs.cancel':
        m.t=20; m.canceled=true;
        return accept('第 2 代已封，停交付，保留预占查原账。');
      case 'jobs.late':
        if (m.t<35) m.t=35;
        return reject(m.canceled?'已取消，迟交拒绝。仅留核账凭据。':
          '旧租约迟交拒绝，a1 不能提交。'+(m.selected?'已选件不变。':'保留原件供 a2 复核。'),'stale_lease');
      case 'jobs.select':
        m.t=36; m.selected=1; return accept('a2 复核通过，选定 1 件，未重发。');
      case 'models.settle':
        if (m.t>=40) {
          if (m.t===40) m.t=41;
          return accept('原账已登记，重复回执不再扣款。','replay');
        }
        m.t=40; m.entries.push(['uM','释放',400],['bM','实结',300]);
        return accept('按 bM 实结 300 MU。'+(m.canceled?'取消后只核账，选定 0 件。':'同额重放不再扣。'));
      case 'models.dispute':
        if (m.t>=42) {
          if (m.t===42) m.t=43;
          return accept('原争议已登记，不叠加占用，不重开。','replay');
        }
        m.t=42; m.entries.push(['hD','预占',100]);
        return reject('异额 350 MU 已隔离，实结 300 MU，补占 100 MU，冻结本域。','conflict');
      case 'models.resolve':
        if (m.t>=44) {m.t=45; return accept('裁定 cM 已登记，实结仍为 350 MU。','replay');}
        m.t=44; m.entries.push(['uD','释放',100],['bM2','实结',50]);
        return accept('按 cM 只补 50 MU，实结 350 MU，可用 250 MU。');
    }
  }

  // Pure slot constraint only. Use common denominators through the threshold
  // comparison to avoid a float changing a 600-second boundary.
  const fmt = x => String(Number(x.toFixed(4)));
  function estimate(p) {
    const {games,full_games,copies,imports_min:r,slots,service_s:d,storage_mu_gib_month:price}=p;
    const base16=games+2592*full_games;
    const cost=Math.ceil(base16*copies*10*price/(16*7*1024));
    const local=p.id==='local';
    const excess=Math.max(0,2*r*d-60*slots);
    const spare=60*slots-r*d;
    const q=excess*300/(60*d);
    const clear=!excess?0:spare<=0?null:excess*300/spare;
    const status=local?'单件':clear===null?'无余量':clear>600?'超出目标':clear===600?'临界达标':'目标内';
    const tone=clear===null?'bad':clear>600?'warn':'good';
    const curve=[{seconds:0,queue:0},{seconds:300,queue:q}];
    if (clear>0 && clear<600) curve.push({seconds:300+clear,queue:0});
    curve.push({seconds:900,queue:Math.max(0,(excess*300-600*spare)/(60*d))});
    return {q,clear,status,tone,cost,curve,base16,local};
  }
  const fields = p => [
    ['full_games','保留全量','局',0,p.games],
    ['imports_min','常态导入','件/分',0,p.id==='local'?0:10000],
    ['slots','导入槽','个',1,10000],
    ['service_s','每件占槽','秒',1,600],
    ['storage_mu_gib_month','基准库单价','MU / GiB·月',0,10000]
  ].map(([id,label,unit,min,max])=>({id,label,unit,type:'number',value:String(p[id]),min,max,step:1,readOnly:max===0}));
  function capacityView() {
    const p=s.capacity, c=estimate(p), local=c.local;
    const peak=local?'单件无突发':fmt(c.q)+' 件';
    const clear=local?'不适用':c.clear===null?'无法清回':fmt(c.clear)+' 秒';
    return view('容量成本','五档合成假设。只估算导入槽和基准库，未计写入、控制、模型等瓶颈。',[
      metric('峰末积压',peak,local?'只导入一次':'双倍持续 300 秒'),
      metric('清回时间',clear,local?'无持续到达':'目标 ≤ 600 秒',c.tone),
      metric('基准库月费',c.cost+' MU','含 30% 余量'),
      metric('槽位状态',c.status,p.label,c.tone)
    ],[{
      id:'capacity.form',title:'切换与重算',
      note:'换档会替换草稿。参数取整，留空不代表零。单局只算一次，不可改常态导入。',
      fields:[{id:'profile',type:'select',label:'负载档位',value:p.id,
        options:profiles.map(({id,label})=>({value:id,label}))},...fields(p)],
      actions:[action('capacity.load','加载档位并替换草稿'),action('capacity.apply','按参数重算')]
    },{
      id:'capacity.result',title:p.label+' · 已应用',
      note:local?'一次导入预计占槽 '+p.service_s+' 秒。':
        '从空队列起算。峰末 '+peak+'，回落后'+(c.clear===null?'无法清回。':'需 '+clear+' 清回。')+
        '仅导入槽，积压按等效件估算。'+(p.id==='multi'?'多用户原档还受单写限制。':''),
      ...(!local?{curve:c.curve}:{}),
      table:table(['参数','最近一次合法值'],[
        ['规模',p.games+' 局 · '+p.sessions+' 会话'],['全量保留',p.full_games+' 局'],
        ['单份基准库',fmt(c.base16/16)+' MiB'],['订量',fmt(c.base16*p.copies*10/(16*7*1024))+' GiB · '+p.copies+' 份'],
        ['月费口径','基准库 '+c.cost+' MU · 单价 '+p.storage_mu_gib_month+' MU / GiB·月'],
        ['导入',p.imports_min+' 件/分 · '+p.slots+' 槽 · '+p.service_s+' 秒/件'],
        ['纯槽能力',fmt(p.slots/p.service_s)+' 件/秒'],['峰末积压',peak],['清回时间',clear]
      ],'已应用假设与结果')
    }]);
  }
  function capacityStep(id,input) {
    const p=profiles.find(p=>p.id===input.profile);
    if (!p) return reject('档位无效，保留上次结果。','profile');
    if (id==='capacity.load') {
      s.capacity={...p};
      return accept('已加载'+p.label+'，按本档初值计算。');
    }
    if (s.capacity.id!==p.id) return reject('请先加载所选档位，保留上次结果。','profile');
    const draft={...p}, defs=fields(p);
    for (const {id:key,label,min,max} of defs) {
      const v=input[key];
      if (typeof v!=='string'||!/^\d+$/.test(v)||Number(v)<min||Number(v)>max)
        return reject(label+'须为 '+min+' 至 '+max+' 的整数，保留上次结果。',key);
      draft[key]=Number(v);
    }
    if (Object.keys(input).length!==defs.length+1) return reject('字段不符，保留上次结果。','fields');
    s.capacity=draft;
    return accept('已重算'+p.label+'，纯槽假设为'+estimate(draft).status+'。');
  }

  // The recovery probe uses its own s1 snapshot and its own clock, never
  // the permissions selected by the interactive reader in the data page.
  const groupStatus=['待尝试','序 3 失败','索引已补','序 4 成功'];
  const head=()=>s.release===3?'[4,4,4,4]':'[2,2,2,2]';
  const recovery={
    idle:['尚未注障','基线 40','独立灾备副本。先隔离旧主，再核禁止线与日志。'],
    stopped:['隔离停流','仅有 42、43','旧主已隔离，停读写、派发和外送。独立证据要求禁止线 41，最新 43。'],
    blocked:['禁止线未落实','缺 41','缺 41 撤权记录，日志不连续。保留隔离，不能按旧备份放行。'],
    ready:['待实读','41 → 42 → 43','已核禁止线 41、三块、清旧导出与索引。旧会话失效，在途账和待发已隔离，外发重放 0。'],
    missing:['缺块停流','41 → 42 → 43','重检时 part-2 缺失。即使日志齐全也不能接流，须补块并重建索引。'],
    hot:['热恢复已接流','追平 43 · 禁止线 41','1 月 1 日 01:00 UTC，1200 秒。u1 拒绝，u2 以 gr2@1 新视图可读。'],
    cold:['冷恢复停流','追平 43 · 禁止线 41','1 月 6 日 00:40 UTC，432000 秒。数据已还原，两份旧许可已到期，无合法对照。'],
    renew:['冷恢复已接流','追平 44 · 禁止线 41','独立分支另授 N37/gr-cold@1。u1 拒绝，u2 新会话只可读受限摘录。旧许可均不复活。']
  };
  // recovery.json §base, hot, cold, renew. This is a deterministic drill:
  // evidence booleans supplied by the scenario stand in for external probes.
  const blocks=['root-1','part-1','part-2'];
  function replica(cold=false) {
    return {log:[41,42,43],latest:43,deny:41,erased:true,blocks:[...blocks],
      indexed:true,clock:cold?'2027-01-06T00:40:00Z':'2027-01-01T01:00:00Z',
      grant:'gr2@1',newSession:true,oldAccepted:0};
  }
  function probe(p) {
    const continuous=p.log.length===p.latest-40 && p.log.every((v,i)=>v===41+i);
    if (!continuous||p.deny!==41||!p.erased) return 'deny_gap';
    if (!blocks.every(k=>p.blocks.includes(k))||!p.indexed) return 'missing_block';
    const old=p.grant==='gr2@1'&&p.clock<'2027-01-02T00:00:00Z';
    const renewed=p.grant==='N37/gr-cold@1'&&p.latest===44&&
      p.clock>='2027-01-06T00:39:00Z'&&p.clock<'2027-01-07T00:00:00Z';
    return !p.oldAccepted && p.newSession && (old||renewed) ? 'open' : 'expired';
  }
  function releaseView() {
    const k=s.release, r=s.recovery, p=s.replica, [name,proof,reason]=recovery[r];
    const d=k===3?4:0;
    return view('发布恢复','四域发布和灾备为独立场景。发布按组生效，灾备先核独立禁止线。',[
      metric('发布',groupStatus[k],head(),k===1?'bad':'neutral'),
      metric('投递','每人 '+d+' 条','教学 2'),
      metric('灾备',name,proof,['hot','renew'].includes(r)?'good':r==='idle'?'neutral':'warn')
    ],[{
      id:'release.group',title:'四域切换',
      note:'当前头 '+head()+' · 教学 2 · 每人 '+d+' 条。'+
        ['先模拟缺图谱清单索引。','图谱清单索引缺失，整组回滚。','补齐并重验，须以新序号放行。','两名接收方各四条。投递不能证明实读或采用。'][k],
      table:table(['域与槽','索引','成功头'],['report.content','report.manifest','graph.content','graph.manifest']
        .map((key,i)=>[key,i===3&&k===1?'缺失':k===0?'待验':'齐备',d?'4':'2']),'四个域头逐项对照'),
      actions:[
        action('release.fail','缺索引试发布',k===0,'序 3 已使用','warn'),
        action('release.repair','补齐并复核',k===1,'需序 3 失败'),
        action('release.publish','序 4 整组发布',k>=2,'需先补索引')
      ]
    },{
      id:'recovery.gate',title:'禁止线与接流',note:reason,
      metrics:[metric('副本状态',name),metric('日志',proof)],
      ...(p?{table:table(['独立核验项','恢复候选'],[
        ['归档 / 最新',p.log.join(' · ')+' / '+p.latest],
        ['禁止线',p.deny===41?'已应用 41 · revoke-a':'未追平 41'],
        ['已核实物',p.blocks.join(' · ')],
        ['新读对照',r==='hot'||r==='renew'?'u2 · '+p.grant+' · 受限摘录':r==='cold'?'旧权到期':'未放行']
      ],'s1 恢复候选 · 独立于权限页')}:{}),
      actions:[
        action('recovery.start','隔离旧主',r==='idle','已隔离或完成恢复'),
        action('recovery.check','试缺 41 恢复',r==='stopped'||r==='blocked','先隔离旧主'),
        action('recovery.repair','补 41 并重建',r==='blocked','需先试缺 41 恢复'),
        action('recovery.open','热恢复实读',r==='ready'||r==='missing','需补齐并重建'),
        ...(r==='ready'?[action('recovery.block','模拟缺 part-2')]:[]),
        ...(r==='missing'?[action('recovery.restore','补回 part-2')]:[]),
        action('recovery.cold','独立冷恢复',!['cold','renew'].includes(r),'冷恢复已执行'),
        action('recovery.renew','另授冷端新权',r==='cold','先走独立冷恢复')
      ]
    }]);
  }
  function releaseStep(id) {
    switch(id) {
      case 'release.fail': s.release=1; return reject('缺 graph.manifest 索引，维持 [2,2,2,2]，新增 0 条。','missing_index');
      case 'release.repair': s.release=2; return accept('已补索引，原头仍为 [2,2,2,2]。');
      case 'release.publish':
        if (s.release===3) return accept('已发布，重放不增加投递。','replay');
        s.release=3; return accept('[4,4,4,4] · 每人 4 条 · 教学 2。');
      case 'recovery.start':
        s.replica={...replica(),log:[42,43],deny:40,erased:false,indexed:false};
        s.recovery='stopped'; return accept('已隔离旧主，旧凭据禁止接入。');
      case 'recovery.check':
        s.recovery='blocked'; return reject('缺 41，拒绝恢复。',probe(s.replica));
      case 'recovery.repair':
        s.replica=replica(); s.recovery='ready'; return accept('日志追平 43，禁止线 41。实读前仍停流。');
      case 'recovery.restore':
        s.replica=replica(); s.recovery='ready'; return accept('三块核齐，已重建，需重新实读。');
      case 'recovery.block':
        s.replica.blocks.pop(); s.replica.indexed=false; s.recovery='missing';
        return reject('缺 part-2，保留停流。','missing_block');
      case 'recovery.cold': s.replica=replica(true); break;
      case 'recovery.renew':
        s.replica={...s.replica,latest:44,log:[...s.replica.log,44],grant:'N37/gr-cold@1'}; break;
      case 'recovery.open': break;
    }
    const result=probe(s.replica);
    if (result!=='open') {
      if (result==='expired') {
        s.recovery='cold'; return reject('冷端数据可还原，旧权到期，拒绝接流。',result);
      }
      return reject('归档或实物不完整，拒绝接流。',result);
    }
    s.recovery=s.replica.latest===44?'renew':'hot';
    return accept(s.recovery==='hot'?'切前复核通过，热恢复已接流。':'切前追平 44，N37/gr-cold@1 新视图实读通过。');
  }

  // Only active conditions drive the monitor. A rejected test may be the
  // intended outcome, and recorded events are not proof of a business commit.
  function read() {
    const m=s.m, b=bill(m), q=s.queue, r=s.recovery, k=s.release, c=estimate(s.capacity);
    const faults=[];
    if (m.t>=10&&m.t<35) faults.push(['jobs',m.canceled?'M1 已取消':m.t===30?'M1 已接管':'M1 失联',
      m.canceled?'取消后查迟到件':m.t===30?'核查迟到原件':'接管并查原件']);
    if (m.t===35&&!m.canceled) faults.push(['jobs','M1 旧件隔离','a2 复核选定']);
    if (m.t>=10&&m.t<40) faults.push(['models','M1 费用待核','核原账，不重发']);
    if (b.frozen) faults.push(['models','M1 争议冻结','核实裁定']);
    if (q===1||q===3) faults.push(['jobs',queues[q][0],'等待完整断点']);
    if (k===1||k===2) faults.push(['release',groupStatus[k],k===1?'补图谱清单索引':'重验后放行']);
    if (!['hot','idle','renew'].includes(r)) faults.push(['release',recovery[r][0],
      {stopped:'核禁止线',blocked:'补 41 并重建',ready:'切前实读',missing:'补 part-2 并重建',cold:'另核新权'}[r]]);
    if (c.clear===null||c.clear>600) faults.push(['capacity',c.status,'调整纯槽假设']);
    const n=faults.length, count=readers()+' / 2', slots=(q===4?3:4)+' / 4';
    const summary=[
      metric('有效读者',count,'独立核权',readers()?'good':'warn'),
      metric('任务队列',slots,'已用槽位'),
      metric('M1 可用',b.free+' MU',b.frozen?'争议冻结':'已占 '+b.held+' MU',b.frozen?'bad':'neutral'),
      metric('待处置',n,'当前异常',n?'warn':'good')
    ];
    const tiles=[
      ['data','数据',!permitted(s.g.reader)?'已关闭':s.g.reader==='a'?path[s.g.anchor]:'受限摘录','逐层返回'],
      ['jobs','任务',slots,queues[q][0]+' · '+mTitle(m)],
      ['models','模型',b.free+' MU',b.state],
      ['access','权限',count,'独立许可'],
      ['monitor','监控',n+' 项','处置追踪'],
      ['capacity','容量成本',s.capacity.label,c.status],
      ['release','发布恢复',head(),recovery[r][0]]
    ];
    const overview=view('系统总览','从工作台复盘进入各项独立演练。',summary,[{
      id:'overview.map',title:'运行全景',
      metrics:tiles.map(([key,label,value,detail])=>metric(label,value,detail,
        (key==='monitor'?n:faults.some(row=>row[0]===key))?'warn':'neutral')),
      table:table(['工作面','当前状态','核验重点'],tiles.map(row=>row.slice(1)),'七个工作面'),
      links:tiles.map(([key,label])=>link(key,label))
    },{
      id:'overview.guide',title:'演练路径',
      note:'先在数据页逐层往返，再到权限页撤去一条许可。任务与模型共用 M1，监控追踪当前异常。四槽排队、四域发布、灾备和容量分别独立，复位可重走其他分支。'
    }]);
    const monitor=view('监控','从当前异常跳到来源页。处置后重新核本轮状态，历史事件仅作追溯。',[
      metric('待处置',n+' 项','',n?'warn':'good'),metric('M1',mTitle(m),b.state),
      metric('发布',groupStatus[k],head()),metric('灾备',recovery[r][0],recovery[r][1])
    ],[{
      id:'monitor.status',title:'当前异常',
      note:n?'各项按当前状态重算，处理后从本表移除。':'暂无待处置项。可在任务、模型或发布恢复页注入故障。',
      ...(n?{table:table(['问题','下一步'],faults.map(row=>row.slice(1)),'待处置项目')}:{}),
      links:tiles.filter(([key])=>n?faults.some(f=>f[0]===key):['jobs','models','release'].includes(key))
        .map(([key,label])=>link(key,'前往'+label))
    },{
      id:'monitor.log',title:'最近事件',note:'最近八项，最新在前。撤权或切换读者时清除相关旧记录。',
      ...(s.events.length?{table:table(['序号','来源','结果'],s.events.slice(-8).reverse().map(e=>
        [String(e.n),tiles.find(row=>row[0]===e.view)[1],e.message]),'演练事件')}:{})
    }]);
    const views={
      overview,data:dataView(),jobs:jobsView(),models:modelsView(),access:accessView(),
      monitor,capacity:capacityView(),release:releaseView()
    };
    // Promote one forward action per exercise. Probes, alternate branches and
    // replays stay accessible without visually recommending a duplicate.
    const recommended={
      'data.route':s.g.anchor===6?'data.back':'data.next',
      'jobs.queue':q<5?'jobs.'+qSteps[q]:null,
      'jobs.lease':({10:'jobs.takeover',20:'jobs.late',30:'jobs.late',35:m.canceled?null:'jobs.select'})[m.t],
      'models.bill':({0:'models.send',1:'models.timeout',10:m.independent?null:'models.program',
        35:m.canceled?'models.settle':null,36:'models.settle',40:m.canceled?null:'models.dispute',
        41:m.canceled?null:'models.dispute',42:'models.resolve',43:'models.resolve'})[m.t],
      'access.readers':!s.g.source?null:!s.g.revoked?'access.revoke':!s.g.reader?'access.u2':
        !s.g.renewed?'access.renew':'access.old',
      'capacity.form':'capacity.apply',
      'release.group':['release.fail','release.repair','release.publish'][k],
      'recovery.gate':({idle:'recovery.start',stopped:'recovery.check',blocked:'recovery.repair',
        ready:'recovery.open',missing:'recovery.restore',hot:'recovery.cold',cold:'recovery.renew'})[r]
    };
    for (const page of Object.values(views)) for (const section of page.sections)
      for (const a of section.actions||[]) a.secondary=a.id!==recommended[section.id];
    return copy({revision:s.revision,summary,events:s.events,views});
  }
  function dispatch(id,input={}) {
    const state=read();
    let owner,control;
    for (const [key,v] of Object.entries(state.views)) {
      for (const section of v.sections) {
        const button=section.actions?.find(a=>a.id===id);
        if (button) {owner=key;control=button;}
      }
    }
    if (!control) return {...reject('当前无此操作。','unavailable'),state};
    if (control.disabledReason) return {...reject(control.disabledReason,'out_of_order'),state};
    if (!input||typeof input!=='object'||Array.isArray(input)||
      (owner!=='capacity'&&Object.keys(input).length))
      return {...reject('操作参数无效。','invalid'),state};
    const step={data:accessStep,access:accessStep,jobs:jobStep,models:jobStep,
      release:releaseStep,capacity:capacityStep}[owner];
    const result=step(id,input);
    s.events.push({n:++s.revision,view:owner,code:result.code,message:result.message,
      tone:result.ok?'good':'warn'});
    return {...result,state:read()};
  }
  window.Sim20=Object.freeze({read,dispatch,reset(){s=first();return read();}});
})();
