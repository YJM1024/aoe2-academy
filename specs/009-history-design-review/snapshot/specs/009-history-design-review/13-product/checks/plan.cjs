'use strict';
// 13C1 · 只从控件进入，按页读出时间、依据及不应出现的内容。
module.exports=async({p,fresh,check,mark,width,button,act})=>{
 p.setDefaultNavigationTimeout(24000);
 const $=s=>p.locator(s), text=async s=>(await $(s).innerText()).replace(/\s+/g,' ').trim();
 const click=name=>button(name).click(), set=(key,value)=>$('#b-'+key).selectOption(value);
 const begin=async(id,label,sel='main h1')=>mark(id,label,await text(sel));
 const read=async(id,label,sel,yes=[],no=[])=>{
  const out=await text(sel);
  await check(id,label,{seen:yes.filter(t=>out.includes(t)),leaks:no.filter(t=>out.includes(t))},{seen:yes,leaks:[]});
 };
 const apply=async value=>{await $('#b-time').fill(value);await $('#b-time').press('Enter')};
 const back=async page=>{await p.goBack();await p.waitForURL('**#'+page)};
 const where=async()=>[await $('#b-time').inputValue(),await text('[data-key=build][aria-pressed=true]')];
 const g2=async()=>{await click('G2 · 100');await click('沿用前提，只换距离')};
 const full=width!==1024&&width!==768;
 if(full){
  await fresh('B02');
  await p.screenshot({path:'/private/tmp/aoe13-plan-'+width+'.png'});
  await begin('AC036','冷开 G1，以闭截止复算默认拟启');
  await check('AC036','默认值、压线时刻和 G1 无历史的返回入口',
   [await where(),await text('main h1'),await act('origin').count(),await act('actual').count(),await act('back').count()],
   [['25:18','G1 · 84'],'压线到达',0,0,0]);
  await read('AC036','按最早可动核初余，不把拟启余量当作初余','#b-result',['1560000 毫秒','最早可动 25:12','最迟启动 25:18','初始余量 +6 秒']);
  await click('后移 1 毫秒');
  await read('AC036','迟 1 毫秒即翻转，未证续通不估算','main',['拟启超 1 毫秒','初始余量 +6 秒','期限后路况未知'],['26:00.001','1560001','预计到达']);
  await click('假设期限后仍畅通');
  await read('AC036','只加续通，先前否决仍成立','#b-result',['拟启超 1 毫秒','条件到达 26:00.001','1560001 毫秒']);
  await click('只保证至 26:00');await apply('25:22');
  await read('AC036','只改拟启超四秒，首次可动不变','main',['拟启超 4 秒','初始余量 +6 秒','期限后路况未知'],['26:04','1564000']);
  await click('假设期限后仍畅通');
  await read('AC036','显式续通才得第二个条件到达','#b-result',['条件到达 26:04','1564000 毫秒']);
  await apply('25:11');
  await check('AC036','越界保留错误值并还焦，停确认',[await $('#b-time').inputValue(),await $('#b-time:focus').count(),await act('bAccept').count()],['25:11',1,0]);
  await read('AC036','保留最迟与首次可动独立事实','main',['拟启时刻有误','最迟启动 25:18','初始余量 +6 秒'],['26:04']);
  await click('恢复原始条件');
  await $('#b-range').focus();await $('#b-range').press('ArrowRight');
  await check('AC036','滑动仅预览，判断与确认分离',[await $('#b-time').inputValue(),await text('main h1'),await act('bAccept').count()],['25:19','压线到达',0]);
  await click('应用');
  await check('AC036','应用才更新一秒差',await text('main h1'),'拟启超 1 秒');
  await click('恢复原始条件');
  await begin('AC037','复算晚收报、晚释放；对比仅推迟拟启','#b-result');
  for(const key of ['bRec','bFree']){
   await set(key,'late');
   await check('AC037',key+' 改起点但保留旧选，不再确认',[await where(),await act('bAccept').count()],[['25:18','G1 · 84'],0]);
   await read('AC037',key+' 缩窄至空窗，停算到达和旧拟启余量','#b-result',['早于可动 4 秒','最早可动 25:22','初始余量 −4 秒'],['预计到达','条件到达']);
   await click('移至首次可动');
   await read('AC037',key+' 手选移至首可动，初迟与拟启均迟','#b-result',['拟启超 4 秒','初始余量 −4 秒'],['26:04']);
   await click('恢复原始条件');
  }
  await set('bRec','missing');
  await read('AC037','缺收报，无判断仍可算术核最迟','#b-result',['首次可动待核','最迟启动 25:18','初始余量 待核'],['预计到达','+6 秒']);
  await set('bRec','edge');
  await read('AC037','压线收到且已先于判断','#b-result',['压线到达','初始余量 0 秒']);
  await set('bRec','edge1');
  await read('AC037','收报越过最迟一毫秒','#b-result',['早于可动 1 毫秒','初始余量 −0.001 秒']);
  await set('bRec','now');await set('bPrep','6001');
  await read('AC037','加准备改变最迟，不改最早','#b-result',['最迟启动 25:11.999','初始余量 −0.001 秒','最早可动 25:12']);
  await click('恢复原始条件');
  await begin('AC041','补侦与送达上界与既有时间否决独立','#b-scout');
  for(const [v,words] of [['4',['可列为候选','余 2 秒']],['7',['排除这次查法','超 1 秒']],['unknown',['暂不能保证','耗时上界待核']]]){
   await set('bScout',v);
   await read('AC041','G1 补侦上界 '+v,'#b-scout',words);
  }
  await g2();
  await read('AC041','G2 既已迟，缺上界仍排除','#b-scout',['排除这次查法','初始已迟 2 秒','耗时上界待核'],['最晚查毕']);
  await click('G1 · 84');
  for(const [k,v,n] of [['bRec','late',4],['bFree','beyond',23]]){
   await set(k,v);
   await read('AC041','G1 '+k+' 既已迟 '+n+' 秒仍列缺口','#b-scout',['排除这次查法','初始已迟 '+n+' 秒','耗时上界待核'],['最晚查毕']);
   if(n===23)await read('AC041','释放推至尺外，不夹回末端','#b-result',['可动在尺外','最早可动 25:41']);
   await set(k,'now');
  }
  await read('AC041','回原题缺上界待核','#b-scout',['暂不能保证','耗时上界待核']);
  await set('bScout','4');
  await read('AC041','只补四秒上界可再选','#b-scout',['可列为候选','余 2 秒']);
  await begin('AC042','查后负预算与退路缺证并列','#b-scout');
  await set('bMoney','over');await set('bExit','unknown');
  await read('AC042','时间足也不能越过预算，缺证并列','#b-scout',['排除这次查法','余 2 秒','超预算 1 单位','退路待核']);
  await set('bExit','no');
  await read('AC042','改无退路，列出两项否决','#b-scout',['超预算 1 单位','无退路']);
  await set('bMoney','ok');await set('bExit','yes');await set('bResponse','same');
  await read('AC042','反馈不改选，不建议另查','#b-scout',['两种回报都走外路，不加查']);
  await set('bResponse','unknown');
  await read('AC042','无报去向待核','#b-scout',['无报动作待核']);
  await set('bResponse','change');await set('bNear','now');
  await read('AC042','只知当前可走不能保证近路','#b-scout',['近路全程待核'],['可列为候选']);
  await set('bNear','full');await click('禁离且无替班');
  await read('AC042','硬锁独立否决','#b-scout',['排除这次查法','西坡禁离']);
  await click('需留守，替补待核');
  await read('AC042','替补未核停确认','#b-scout',['暂不能保证','替补待核']);
  await click('未核留守代价');
  await read('AC042','恢复改变动作、预算与退路，只列候选','#b-scout',['可列为候选']);
  // C06 · 非完整前提下，精确差额和可排除性分开。上下界均按游戏毫秒验。
  await fresh('B02');
  await begin('AC037','缺收报的闭截止边界：准备 6000 与 6001 毫秒，路线起点仍在 25:12');
  await set('bScout','unknown');await set('bRec','missing');await set('bPrep','6000');
  await read('AC037','刚好能压线的下界未证明实际可行','#b-result',['首次可动待核','初始余量 待核','25:12 ＋ 48000 毫秒 ＝ 26:00'],['压线到达','外路必迟','预计到达']);
  await read('AC041','补侦无上界，原始下界刚好相等仍待核','#b-scout',['暂不能保证','耗时上界待核'],['排除这次查法']);
  await set('bPrep','6001');
  const partial=async (why,lower,ms,late,gap)=>{
   await read('AC037',why+'，下界排除而精确未定','#b-result',['外路必迟',lower+' ＋ '+ms+' 毫秒 ＞ 26:00','至少迟 '+late,'缺'+gap,'初始余量 待核'],['预计到达','条件到达','初始余量 −','不能判定机会']);
   await read('AC041',why+'，查后否决与缺口同列','#b-scout',['排除这次查法','至少迟 '+late,'查后外路余量 待核','耗时上界待核','缺'+gap],['暂不能保证','最晚查毕']);
   await check('AC037',why+'，禁止采纳或从旧估算继续',[await act('bAccept').count(),await act('bSave').count()],[0,0]);
  };
  await partial('准备多一毫秒','25:12',48001,'1 毫秒','送达');
  await set('bPrep','0');await set('bRec','edge1');await set('bFree','missing');
  await partial('缺释放，收报晚一毫秒','25:18.001',42000,'1 毫秒','四骑释放');
  await set('bFree','now');await set('bOrder','unknown');
  await partial('收报时刻已知，先后仍未证','25:18.001',42000,'1 毫秒','同刻先后');
  await set('bOrder','known');await set('bRec','missing');await g2();
  await partial('仅换 G2 距离且未证收报','25:12',50000,'2 秒','送达');
  await set('bRec','late');
  await read('AC037','补为 25:22 重新取得精确初余','#b-result',['初始余量 −12 秒','最早可动 25:22'],['至少迟','待核']);
  await set('bRec','missing');await click('G1 · 84');await set('bScout','7');
  await read('AC041','G1 无收报，直接外路待核，补侦耗时上界已不能保时','#b-scout',['排除这次查法','查到上界也不能保外路','缺送达'],['初始已迟','最晚查毕']);
  await set('bRec','now');await set('bScout','4');
  await read('AC041','重取四证并缩短上界，恢复候选','#b-scout',['可列为候选','余 2 秒'],['缺送达']);
  // C06 · 两个方向都要保留缺口、下界和原题输入。
  for(const [k,v,m,low,delay,missing] of [['bFree','beyond','bRec','25:41','23 秒','送达'],['bRec','late','bFree','25:22','4 秒','四骑释放']]){
   await fresh('K02');
   await begin('AC041','由知识原题导入 '+low+' 与缺'+missing);
   await $('#k-bScout').selectOption('unknown');await $('#k-'+k).selectOption(v);await $('#k-'+m).selectOption('missing');
   await read('AC041','知识原题先证下界再列缺项','#k-answer',['排除这次查法','至少迟 '+delay],['暂不能确定']);
   await click('试算出发');
   await partial('知识原题 '+low+' 导入',''+low,42000,delay,missing);
   await set(m,'now');
   await read('AC041','补独立证据后才有精确差 '+delay,'#b-result',['初始余量 −'+delay],['至少迟','待核']);
   await back('K02');
   await check('AC041','退回缺证原题，不写回试算补值',[await $('#k-'+k).inputValue(),await $('#k-'+m).inputValue()],[v,'missing']);
   await read('AC041','退回仍保留原排除','#k-answer',['排除这次查法','至少迟 '+delay]);
  }
  await fresh('B02');
  await begin('AC038','非预置值 25:24.893，25:22 收报，改 G2 后核对 K02 沿用条件');
  await apply('25:24.893');await set('bRec','late');await set('bScout','unknown');await g2();
  await click('假设期限后仍畅通');
  await read('AC038','首动初迟 12 秒，拟启另算','#b-result',['初始余量 −12 秒','最早可动 25:22','1574893 毫秒']);
  await click('查 G2 条件');
  await read('AC038','确认前所借时刻可见','main',['25:22','26:00'],['初始余量 −2 秒']);
  await click('确认沿用条件');
  await check('AC038','K02 沿用晚收报与未知补侦上界',[await $('#k-bRec').inputValue(),await $('#k-bScout').inputValue()],['late','unknown']);
  await read('AC038','K02 保持晚 12 秒','main',['25:22','25:10','已迟 12 秒'],['已迟 2 秒']);
  await click('试算出发');
  await check('AC038','主动返回保留非预置拟启、续通与版本',[await where(),await $('#b-bRec').inputValue(),await $('#b-bScout').inputValue(),await text('[data-key=bOpen][aria-pressed=true]')],[['25:24.893','G2 · 100'],'late','unknown','假设期限后仍畅通']);
  await read('AC038','主动返回 G2 同一题','#b-result',['初始余量 −12 秒','条件到达 26:14.893','1574893 毫秒']);
  await back('K02');await back('B02');
  await check('AC038','两级浏览器返回不借默认值',[await where(),await $('#b-bRec').inputValue()],[['25:24.893','G2 · 100'],'late']);
  // C05 · 撤配对、恢复配对都要使旧的换距确认失效。
  await begin('AC038','已有 G2 草案，撤跨版对应后沿历史、书签与原证检验');
  await click('确认采用拟启');await click('保存本窗口草案');
  await click('核路线规则');await click('比较 G1 与 G2');
  await $('#w-unpaired').check();
  await check('AC038','确实撤去外路对应依据',await $('#w-unpaired').isChecked(),true);
  const noBranch=async label=>{
   await read('AC038',label,'main',['外路对应依据待补','G2 外路 100 单位','G1 外路 84 单位'],['1574893','25:10','初始余量','重开我的草案','沿用前提，只换距离']);
   await check('AC038',label+'，比较与确认均停',[await $('#b-result').count(),await act('bAccept').count(),await act('bSave').count()],[0,0,0]);
  };
  const forward=async page=>{await p.goForward();await p.waitForURL('**#'+page)};
  await back('W02');await back('B02');await noBranch('后退两级不能沿用旧分支');
  await click('G1 · 84');
  await read('AC038','G1 可另算，不能续用旧 G2 草案','main',['初始余量 −4 秒','旧草案的外路对应已变'],['重开我的草案','1574893']);
  await click('G2 · 100');await noBranch('切回旧构建仍不重新授权');
  await forward('W02');await forward('W04');
  await check('AC038','前进不改变已撤状态',await $('#w-unpaired').isChecked(),true);
  await $('#w-unpaired').uncheck();
  await back('W02');await back('B02');
  await read('AC038','补依据后须重新确认实际借用值','main',['收报 25:22','四骑释放 25:12','沿用前提，只换距离'],['初始余量','重开我的草案']);
  await click('沿用前提，只换距离');
  await read('AC038','新配对重算、旧草案仍禁续','main',['最迟启动 25:10','初始余量 −12 秒','旧草案的外路对应已变'],['重开我的草案']);
  await check('AC038','沿用拟启未改',await where(),['25:24.893','G2 · 100']);
  await click('核路线规则');await click('比较 G1 与 G2');
  await $('#w-unpaired').check();await $('#w-unpaired').uncheck();
  await back('W02');await back('B02');
  await read('AC038','撤后再补，旧有确认未跨代次继续','main',['外路对应已经更新，请重新确认。'],['初始余量','25:10','重开我的草案']);
  // W03 主动送入右列实际值。缺项不被 B02 的独立默认值补齐。
  await fresh('B02');
  await begin('AC038','从 G1 原证另开 W03，右列仅换距离，缺送达');
  await click('核路线规则');await click('另试路线条件');
  await $('#w-routebuild').selectOption('G2');await $('#w-borrow').check();
  await $('#w-rec').selectOption('missing');await $('#w-start').selectOption('1518001');
  await click('应用路线');
  await read('AC038','W03 同题独立下界','#w-route-right',['至少迟 2000 毫秒','首可动与精确余量待核']);
  await click('带缺项核对时限');
  await check('AC038','W03 直接导入右列时刻和缺收报',[await where(),await $('#b-bRec').inputValue()],[['25:18.001','G2 · 100'],'missing']);
  await read('AC038','导入后保留两秒独立否决','#b-result',['外路必迟','至少迟 2 秒','初始余量 待核'],['预计到达','初始余量 −2 秒']);
  await back('W03');
  await $('#w-prep').selectOption('6001');await $('#w-release').selectOption('late');await click('应用路线');
  await read('AC038','W03 非预置右列同时换释放和准备，收报仍缺','#w-route-right',['至少迟 18001 毫秒','可证下界 25:22']);
  await click('带缺项核对时限');
  await check('AC038','核延后项与未证项的控件值',[await $('#b-bPrep').inputValue(),await $('#b-bFree').inputValue(),await $('#b-bRec').inputValue()],['6001','late','missing']);
  await read('AC038','B02 对应 1522000 加 56001，至少超出 18001 毫秒','#b-result',['至少迟 18001 毫秒','25:22 ＋ 56001 毫秒 ＞ 26:00','精确余量待核']);
  await click('查 G2 条件');
  await read('AC038','转查 K02 确认前可见实际沿用值','#k-inherit',['25:22','6001 毫秒','25:18.001','待核']);
  await click('确认沿用条件');
  await read('AC038','K02 重验同一缺件组合','#k-lower',['至少迟 18001 毫秒','精确余量待核']);
  await click('试算出发');
  await set('bRec','now');
  await read('AC038','补收报后原有下界兑现为精确迟量','#b-result',['最早可动 25:22','初始余量 −18.001 秒','早于可动 3999 毫秒'],['至少迟','预计到达']);
  await back('K02');await back('B02');await back('W03');
  await check('AC038','后退回未补收报的右列及既有两项',[await $('#w-rec').inputValue(),await $('#w-release').inputValue(),await $('#w-prep').inputValue()],['missing','late','6001']);
  await fresh('B01');
  await begin('AC087','从战情室选择单挑多线');
  await click('多线预算');
  await read('AC087','同支三处同时冲突','main',['缺 10 木','人口缺 1','槽位重叠 1 秒','[9,10)','11 / 10']);
  await click('只开前线');
  await read('AC087','首笔单独可付','main',['前线余 40 木','10 / 10'],['缺 10 木']);
  await click('互斥两支');
  await read('AC087','互斥分算','main',['前线余 40，后方余 50','各 10 / 10'],['缺 10 木','槽位重叠']);
  await click('同支双线');await click('第 10 秒');
  await read('AC087','同支接边只清槽冲突','main',['缺 10 木','人口缺 1','先释放再占用'],['槽位重叠']);
  await click('先后未证');
  await read('AC087','无证不按已释放','main',['同刻释放先后待核','人口缺 1']);
  await click('恢复冲突例');await click('尚未核实');
  await read('AC087','缺人口仍有木与槽两处否决','main',['缺 10 木','槽位重叠 1 秒','后方人口待核'],['人口缺 1']);
  await click('恢复冲突例');await click('110 木');await click('8 人');await click('第 10 秒');
  await read('AC087','逐项补齐','main',['两线通过本题三项约束','余 0 木','10 / 10']);
  await fresh('B02');
  await begin('AC088','同根晚四秒，另设续通并比较警戒差');
  await click('假设期限后仍畅通');
  await click('确认采用拟启');await click('保存本窗口草案');await click('25:22');
  await read('AC088','首差、到达和撤警变化','#b-diff',['首差为拟启','条件到达 26:00 与 26:04','本支晚 4 秒','88 与 72 骑兵秒','少撤 16 骑兵秒']);
  await click('只保证至 26:00');
  await read('AC088','撤续通仍超时，停到达差','main',['拟启超 4 秒','不列到达差'],['本支晚 4 秒','26:04']);
  await click('还原条件');
  await check('AC088','还原上个确认，存档仍可查',[await where(),await button('重开我的草案').count()],[['25:18','G1 · 84'],1]);
  await click('重开预置现场');
  const saved=async label=>{
    await check('AC088',label+'，预置拟启与西坡视野',[await where(),await text('[data-key=bZoom][aria-pressed=true]'),await $('.b-camera .fa-west').count()],[['25:22','G1 · 84'],'西坡 2 倍',1]);
    await read('AC088',label+'，核原规则和条件到达','main',['E06.b','84 示意单位','42 秒','条件到达 26:04']);
  };
  await saved('重开预存分支');
  await click('核对异版');
  await read('AC088','异版禁续','dialog[open]',['禁止合并和续算']);
  await click('查原版预置现场');await saved('手选同版');
  await click('试开异版镜头');
  await read('AC088','镜头单独复位','main',['镜头版本不合','已单独复位为全图','条件到达 26:04']);
  await check('AC088','视图复位，业务不变',[await where(),await text('[data-key=bZoom][aria-pressed=true]')],[['25:22','G1 · 84'],'全图']);
  await p.reload();
  await read('AC088','临时草案刷新消失，预置版仍可查','main',['当前窗口还没有另存草案','预置版 1'],['重开我的草案']);
  await act('access').first().click();await act('desk').click();await act('svContinue').and($('[data-id=branch]')).click();
  await click('重开渡口预存分支');await saved('从我的学院重进原计划');
  await act('access').first().click();
  await $('#pbody [data-a=svIdentity][data-id=guest]').click();
  await $('#main [data-a=svIdentity][data-id=demo]').click();
  await click('渡口推演');
  await read('AC088','访客公开例独立于个人分支，未复用存档或个人入口','main',['计划出发'],['已存推演','预置版 1','核对西线占用','确认采用拟启']);
  await fresh('M04');
  await begin('AC035','A 席截至 25:12 的独立时限，查证据派生影响');
  await $('#m-pov').selectOption('u');
  await click('核对条件');
  await read('AC035','本人时限原题先核独立四证','main',['25:12','25:18','+6 秒'],['25:10','信息年龄','26:22','实启','25:36']);
  await click('试算出发');
  await read('AC035','传入 B02 无原观察、后轨或警戒差','main',['最早可动 25:12','最迟启动 25:18','初始余量 +6 秒'],['25:10','信息年龄','26:22','实启','实到','25:36','骑兵秒']);
  await check('AC035','本人范围无定位实启和原事件',[await act('origin').count(),await act('actual').count()],[0,0]);
  await set('bOrder','unknown');
  await read('AC035','同刻顺序未知，撤本题可动与初余，独立最迟仍在','#b-result',['同刻先后','最迟启动 25:18','最早可动 待核','初始余量 待核'],['预计到达','+6 秒']);
  await read('AC035','撤同刻先后，比较栏也不得残留初始余量','main',['最迟启动 25:18'],['+6 秒','压线到达']);
  await set('bOrder','known');await click('禁离且无替班');
  await read('AC035','补回先后，时间仍可行，硬禁离独立否决','main',['初始余量 +6 秒','排除回援','压线到达']);
  await back('K02');await $('#k-bOrder').selectOption('unknown');await click('试算出发');
  await read('AC035','从缺序原题转入仍缺序','#b-result',['同刻先后','首次可动待核'],['预计到达','+6 秒']);
  await back('K02');await click('恢复初始条件');await $('#k-bScout').selectOption('unknown');
  await $('#k-bFree').selectOption('beyond');await click('试算出发');
  await read('AC041','K02 导入未知耗时与已迟 23 秒的同一题','#b-scout',['排除这次查法','初始已迟 23 秒','耗时上界待核']);
  await set('bFree','now');await click('还原条件');
  await read('AC041','还原导入的独立题而非默认题','#b-scout',['初始已迟 23 秒','耗时上界待核']);
  await back('K02');await click('恢复初始条件');await click('试超预算且退路未知');await click('试算出发');
  await read('AC042','K02 传入超支和退路缺证','#b-scout',['排除这次查法','超预算 1 单位','退路待核']);
  // C04 · 单局 03 的研究筛选只随本次查询，绝不作为 G2 案例。
  await fresh('M01');
  await begin('AC038','只冻结 FG-03，经战情室查 G1 原时限、Wiki 和 G2');
  await $('input[name=q]').fill('FG-03');
  for(const label of ['查询','全选本次结果','预览研究样本','确认冻结并比较','03 改近路','按局','只看反例'])await click(label);
  const three=()=>$('.st-rates strong').allInnerTexts(),wanted=['0/1','0/1','1/1'];
  const study=async label=>{
   const filters=await $('[data-a=mStudyUnit][aria-pressed=true],[data-a=mStudyPath][aria-pressed=true],[data-a=mStudyFilter][aria-pressed=true]').allInnerTexts();
   await check('AC038',label,[await three(),filters.sort(),await $('.st-records .st-row button').allInnerTexts()],[wanted,['03 改近路','按局','只看反例'].sort(),['FG-03/A']]);
  };
  await study('进入前仅单局、近路、按局和反例');
  await click('对照知识判断');await click('试算出发');
  await apply('25:24.893');
  await g2();
  for(const ref of ['查时限判断','核路线规则','查 G2 条件']){
   await begin('AC038','原局 G1 与 G2 试算分开 · '+ref);
   await click(ref);
   const via=ref==='核路线规则',hypothesis=ref==='查 G2 条件';
   if(via){
    await read('AC038','回 Wiki 单查原构建','main',['查阅 G1','42 秒'],['50000 毫秒']);
    await click('另试路线条件');await click('核时限与反例');
   }
   if(hypothesis){
    await click('确认沿用条件');
    await check('AC038','G2 不展示 G1 研究分母',[await three(),await button('查看跨局研究').count()],[[],0]);
    await click('查原局时限');
   }
   await check('AC038',ref+' 重查 G1 仍是原有三率',[await $('#k-build').inputValue(),await three()],['G1',wanted]);
   await click('查看跨局研究');await study(ref+' 主动回原成员及筛选');
   await back('K02');
   if(via){await back('W03');await back('W02')}
   if(hypothesis)await back('K02');
   await back('B02');
   await check('AC038',ref+' 后退复原不同版本拟启',await where(),['25:24.893','G2 · 100']);
  }
 }
 await fresh('M04');
 await begin('AC039','从赛后到场、渡口镜头查规则和反例');
 await $('#m-event').selectOption('E08.arrive');
 await $('.m-spots button[data-id=F]').click();
 await $('#m-objects > summary').click();
 await $('button[data-key=horse][data-id="10"]').click();
 await act('mText').click();
 await read('AC039','非默认成员及文字模式先在原件生效','main',['缺少连通资料','a10']);
 const location=async()=>[await $('#m-event').inputValue(),await $('.m-spots [aria-pressed=true]').getAttribute('data-id'),await $('#m-pov').inputValue()];
 await check('AC039','起点为到场，手选渡口不改东门实到',await location(),['E08.arrive','F','post']);
 await click('查路线');
 await read('AC039','原局规则与时限独立','main',['G1','42 秒']);
 await click('另试路线条件');await click('核时限与反例');
 await read('AC039','原题以交接为限','main',['25:12','25:18','+6 秒']);
 await click('查看跨局研究');await click('只看反例');
 await $('.st-records').getByRole('button',{name:'FG-02/B',exact:true}).click();
 await read('AC039','c 窗压线实启仍晚三秒','main',['1758000','1803000','晚到 3 秒']);
 await back('M07');await read('AC039','回研究保留筛选','main',['分母不变','FG-02/B']);
 await back('K02');await click('试算出发');
 await read('AC039','原局资料撤去，右侧依据不再画图','main',['连通资料已撤，原局改用文字'],['西坡 2 倍示意']);
 await check('AC039','原局图未恢复',await $('.b-camera .fa-figure').count(),0);
 await begin('AC038','原题改 25:22，先只浏览，再显式沿用前提');
 await click('25:22');await click('G2 · 100');
 await read('AC038','G2 只查规则，不自动代入原题','main',['100 单位','尚未带入原题条件'],['最迟启动','初始余量','拟启超']);
 await click('沿用前提，只换距离');
 await read('AC038','G2 只换距离，拟启晚 12 秒，最早迟 2 秒','main',['100 ÷ 2＝50 秒','拟启超 12 秒','最迟启动 25:10','初始余量 −2 秒'],['26:12','1572000']);
 await click('假设期限后仍畅通');
 await read('AC038','另设续通才得条件到达','#b-result',['26:12','1572000 毫秒']);
 const sources=async build=>{
   for(const [name,target,words,absent] of [['核路线规则','W02',['查阅 G1','42 秒','42000 毫秒'],['50000 毫秒']],['查时限判断','K02',['25:18','+6 秒'],['50 秒']]]){
    await click(name);
    await check('AC038',build+' 从原证进入 '+name,new URL(p.url()).hash,'#'+target);
    await read('AC038',build+' 原证仅查 G1','main',words,absent);
    await back('B02');
    await check('AC038',build+' 退回原拟启和分支',await where(),['25:22',build==='G1'?'G1 · 84':'G2 · 100']);
   }
 };
 await sources('G2');
 await click('G1 · 84');await sources('G1');
 await g2();
 for(const [action,field,spot,time,heading] of [['actual','E08.start','W','25:40','四骑从西坡实启'],['origin','E08.arrive','F','26:22','四骑抵达东门内侧']]){
  await begin('AC039','由同一 G2 分支回查 '+time);
  await act(action).click();
  await check('AC039','重取原局时点与焦点 '+time,[await location(),await text('#m-title'),await $('#m-event:focus').count()],[[field,spot,'post'],heading,1]);
  await read('AC039','查原局时间，未夹带拟启 '+time,'.m-index',[time],['25:22']);
  await check('AC039','主动返回核首代成员与断图 '+time,[await $('.m-stage .fa-figure').count(),(await text('.m-who')).includes('a10')],[0,action==='origin']);
  await back('B02');
  await check('AC039','浏览器后退复原原分支与焦点 '+time,[await where(),await act(action).and($(':focus')).count()],[['25:22','G2 · 100'],1]);
 }
 await act('back').click();await p.waitForURL('**#K02');
 await check('AC039','上一步重回原时限题及试算按钮焦点',[await $('#k-build').inputValue(),await text('#k-margin'),await button('试算出发').and($(':focus')).count()],['G1','+6 秒',1]);
 await read('AC039','原题时限仍按 25:18，反例未污染原始分母','main',['25:18','FG-02/B']);
 // 第八版。R4 原始交接与试算分读。R5、R6 两个 B01 目标按各自本人原行归位。
 if(!full)return;
 const tool=$('#app [data-a=access]'),panel=$('#panel');
 const row=id=>$('#panel [data-a=svContinue][data-id="'+id+'"]');
 const paint=()=>p.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done()))));
 const opened=()=>$('#panel .sv-row details[open]').evaluateAll(nodes=>nodes.map(n=>n.id).sort());
 const openDesk=async()=>{
  await tool.click();await $('#pbody [data-a=desk]').click();
  await $('#svNote').waitFor();
 };
 const targetB=async (id,whereFrom,visit=true)=>{
  await p.waitForURL('**#B01');await panel.waitFor({state:'hidden'});
  if(id==='plan'){
   await read('AC088',whereFrom+' · 重取本人赛前计划','main',['来访队','SER-3@1','SET@1','计划 P@1','首图阿拉伯','乙 · 法兰克','0 比 0','余 9 个文明'],['本人预存分支']);
   await check('AC088',whereFrom+' · 计划保留原席',await $('[data-key=seat][aria-pressed=true]').getAttribute('data-id'),'乙');
  }else{
   await read('AC088',whereFrom+' · 预存支无关联计划','main',['本人预存分支','FG-01','拟启 25:22','西坡 2 倍','west@3','ferry@1','n1@1','1522000 毫秒'],['赛前计划 P@1']);
   if(!visit)return;
   await click('重开渡口预存分支');
   await read('AC088',whereFrom+' · 本人修订与示例版分开','#b-west',['本人分支 west@3','教学示例 · 预置版 1','ferry@1 · n0@1 → n1@1','原拟启 25:22']);
   await check('AC088',whereFrom+' · B02 拟启和西坡视图',[await where(),await text('[data-key=bZoom][aria-pressed=true]'),await $('.b-camera .fa-west').count()],[['25:22','G1 · 84'],'西坡 2 倍',1]);
   await read('AC088',whereFrom+' · 原局 G1 依据','#b-source',['E06.b','84 示意单位','42 秒','原证只查 G1']);
   await read('AC088',whereFrom+' · 超四秒仅作试算','#b-result',['拟启超 4 秒','条件到达 26:04','初始余量 +6 秒']);
   await read('AC039',whereFrom+' · G 是交接地点，F 仅是镜头','#b-place',['四骑于 26:22 抵达东门内侧','渡口 F 是地图观察点','不能由选点、试算或首尾时刻推定途经地点'],['抵达渡口']);
   await back('B01');
   await read('AC088',whereFrom+' · 先退该分支','main',['本人预存分支','west@3','拟启 25:22']);
   await check('AC088',whereFrom+' · 回分支入口还焦',await button('重开渡口预存分支').and($(':focus')).count(),1);
  }
 };
 const inspectDesk=async(id,expected,why)=>{
  await $('#panel[open]').waitFor();
  await row(id).waitFor();await paint();
  const observed=await row(id).evaluate(el=>{
   const r=el.closest('.sv-row'),detail=r.querySelector('details'),dlg=el.closest('dialog');
   const head=dlg.querySelector('.panel-head'),b=el.getBoundingClientRect(),t=r.getBoundingClientRect(),d=dlg.getBoundingClientRect();
   const v=window.visualViewport,style=getComputedStyle(el),ring=parseFloat(style.outlineWidth)+parseFloat(style.outlineOffset);
   const bottom=Math.min(v.offsetTop+v.height,d.top+dlg.clientTop+dlg.clientHeight);
   const top=Math.max(v.offsetTop,head.getBoundingClientRect().bottom);
   const left=Math.max(d.left+dlg.clientLeft,v.offsetLeft),right=Math.min(d.left+dlg.clientLeft+dlg.clientWidth,v.offsetLeft+v.width);
   const covered=(a,pad)=>a.top-pad<top||a.bottom+pad>bottom||a.left-pad<left||a.right+pad>right;
   const placed=document.elementFromPoint((b.left+b.right)/2,(b.top+b.bottom)/2);
   return [detail.id,detail.open,detail.querySelector('p').getClientRects().length>0,document.activeElement===el,
    style.outlineStyle!=='none'&&ring>=4,!covered(b,ring),!!placed&&el.contains(placed),t.height>bottom-top||!covered(t,0),
    document.querySelector('#svNote').value,Array.from(dlg.querySelectorAll('.sv-row details[open]')).map(n=>n.id).sort()];
  });
  await check('AC088',why+' · 同次本人行、详情、焦点四边、中心命中、私注与展开集',observed,
   ['svAt-'+id,true,true,true,true,true,true,true,'',expected.map(x=>'svAt-'+x).sort()]);
  await read('AC088',why+' · 原行重取内容','#svAt-'+id+' p',id==='plan'?['计划 P@1','SER-3@1','SET@1']:['独立预置版 1','FG-01','个人分支 west@3','25:22']);
 };
 const closeDesk=async(page,label)=>{
   await p.keyboard.press('Escape');
   await panel.waitFor({state:'hidden'});await paint();
   await check('AC088',label+' · 关层回资料按钮',[new URL(p.url()).hash,await tool.and($(':focus')).count(),await $('#svNote').count()],['#'+page,1,0]);
 };
 const launch=async(id,tag,basePage,useKey=false)=>{
   await $('#svNote').fill('不得写回的临时私注');
   if(useKey)await row(id).press('Enter');else await row(id).click();
   await targetB(id,tag);
   await back(basePage);
 };
 for(const id of ['plan','branch'])for(const prior of ['closed','self','other']){
  const tag=id+' · '+prior,other=id==='plan'?'branch':'plan';
  await fresh('W01');await $('#w-ver').selectOption('G2');await $('#w-q').fill('斥候');await click('查询');
  await begin('AC088','W01 G2 斥候 · '+tag,'#w-computed');
  await openDesk();
  const from=prior==='closed'?[]:[prior==='self'?id:other];
  if(from.length)await $('#svAt-'+from[0]+' summary').click();
  await check('AC088',tag+' · 出发前展开集合',await opened(),from.map(x=>'svAt-'+x));
  await launch(id,tag,'W01');
  await inspectDesk(id,[...new Set([...from,id])],tag);
  if(prior==='closed'&&id==='plan'){
    await p.goForward();await targetB(id,tag+' 前进');await back('W01');await inspectDesk(id,[id],tag+' 二次返回');
    await launch(other,tag+' 改走另一行','W01',true);
    await inspectDesk(other,[id,other],tag+' 改点后的原行');
  }
  await closeDesk('W01',tag);
  await check('AC088',tag+' · 底页版本和关键词未变',[await $('#w-ver').inputValue(),await $('#w-q').inputValue()],['G2','斥候']);
  await read('AC088',tag+' · 原查询结果仍在','#w-computed',['UnitType/u2@1']);
 }
 await fresh('M04');await $('#m-event').selectOption('E08.arrive');await $('.m-spots button[data-id=F]').click();
 await begin('AC039','M04 手选 F，另开本人分支后回原场景','#m-title');
 await openDesk();await launch('branch','M04 键盘重开分支','M04',true);
 await inspectDesk('branch',['branch'],'M04 原事件回位');await closeDesk('M04','M04 关层');
 await check('AC039','G 内侧与 F 镜头不混用',[await location(),await text('#m-title')],[['E08.arrive','F','post'],'四骑抵达东门内侧']);
 await fresh('B02');await apply('25:24.893');await g2();
 await begin('AC088','底页保留另案拟启，S02 只开关及转入赛前计划','#b-result');
 await openDesk();await check('AC088','仅开关不强制展开',await opened(),[]);await closeDesk('B02','只开关');
 await openDesk();await launch('plan','B02 另读 P@1','B02');
 await inspectDesk('plan',['plan'],'B02 原方案回位');await closeDesk('B02','原拟启页关层');
 await check('AC088','另案 G2 原拟启不变',await where(),['25:24.893','G2 · 100']);
 await read('AC038','未另证续通，仍只列迟量','#b-result',['拟启超 14893 毫秒','不能估计到达'],['1574893']);
 await fresh('B02');await click('重开预置现场');
 await check('AC088','另从教学预置例进入不挂私人分支',[await where(),await $('#b-west').count()],[['25:22','G1 · 84'],0]);
};
