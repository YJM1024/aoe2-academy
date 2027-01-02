
 'use strict';
 module.exports=async({p,fresh,mark,check,width,button,act})=>{
 const l=s=>p.locator(s),txt=async sel=>(await l(sel).innerText()).replace(/\s+/g,' ').trim(),tap=async text=>button(text).click();
 const select=(key,v)=>l('#k-'+key).selectOption(v);
 const modal=l('dialog[open]');
 const esc=async()=>{await p.keyboard.press('Escape');await modal.waitFor({state:'hidden'})};
 const back=async selector=>{await act('back').click();await l(selector).waitFor()};
 const seen=async(sel,...words)=>{const body=await txt(sel);return words.filter(t=>body.includes(t))};
 const verify=async(ac,label,sel,...wanted)=>check(ac,label,await seen(sel,...wanted),wanted);
 const focus=()=>p.locator(':focus').getAttribute('id');
 const levels=[
 ['事实与术语','同一代','仅领队可动'],
 ['操作程序','严格早于 160 秒','撤确认只保留命令'],
 ['战术方法','核余额和核槽可换序','少 1 食'],
 ['条件判断','首可动','25:22'],
 ['规律与原则','去重','推翻必达'],
 ['认知模型','外金警报','40.001 秒'],
 ['战略意识','联合检查同窗占用','改查错峰'],
 ['风格与哲学','独立留出局','没有偏好分母']
 ];
 await fresh('K01');
 await mark('AC076','前·冷开，从定义和层级开始');
 await check('AC076','未选例局不报局钟',/25:12|25:18/.test(await txt('main')),false);
 
 const shot=async id=>p.screenshot({animations:'disabled',path:'/private/tmp/aoe13-learn-'+id+'-'+width+'.png'});
 await shot('cold');
 for(const [key,expected] of [['ready','最晚的一个'],['limit','严格早于截止'],['remain','必须另查终态']]){
  await mark('AC076','前·从首屏示意查计算条件 '+key);
  await l(`[data-a="kBasis"][data-id="${key}"]`).click();await verify('AC076','可操作路径 '+key,'dialog[open]',expected);await esc();
 }

 await tap('K 知识层');
 for(const [i,v] of levels.entries()){
  if(i===4)await tap('下一页');
  const id='K'+i;
  await mark('AC076','前·第 '+i+' 层独立核适用、依据与翻转');
  const row=l('.k-result').filter({has:l('[data-a="kCriteria"][data-id="'+id+'"]')});
  await row.getByRole('button',{name:'看判据'}).click();
  await verify('AC076',id+' 独立条目与反例','dialog[open]',...v,'实体 '+(44+i));
  await esc();
  await check('AC076',id+' 查毕仍在目录原行',await l(':focus').getAttribute('data-id'),id);
 }
 await tap('P 专业');
 for(const [via,root] of [['P07.3','P07'],['P03.2','P03']]){
  await mark('AC076','前·'+via+' 分类下查“外路”');
  await l('select[name=root]').selectOption(root);
  await l('input[name=q]').fill('外路');
  await tap('查询');
  await check('AC076',via+' 目录按分类准确命中',await l('.k-result>.accent').allTextContents(),[via]);
  await tap('查看 R@1');
  await verify('AC076',via+' 关联同一项','main','R@1','一条主张','两处放置','+6 秒');
  await tap('查看依据');
  await verify('AC076','从 R 查 X03.a 实际供给','dialog[open]','X03.a','三个专业位置','四项依据','25:18','+6 秒');
  const refs=[['时序','P03.2','E06.a','24:48','26:00'],['时序','P03.2','E06.d/receipt','25:12','先于同刻判断'],['通路','P04.1','E06.b','84 单位','42 秒'],['互斥','P02.3','E06.c','四骑全部释放','另核']];
  for(const [i,ref] of refs.entries()){
   await mark('AC076','前·核原窗 '+via+' 第 '+(i+1)+' 项');
   await act('kRead').nth(i).click();
   await verify('AC076',via+' 实读 '+ref[2],'dialog[open]',...ref,'FG-01/A');
   await p.keyboard.press('Escape');await act('kRead').first().waitFor();
  }
  await esc();
  await back('.k-search:has(input[value="外路"])');
  await check('AC076',via+' 返回原分类、检索和焦点',[await l('select[name=root]').inputValue(),await l('input[name=q]').inputValue(),await l(':focus').getAttribute('data-id')],[root,'外路',via]);
 }
 await mark('AC076','前·综合问题仅查该项时限');
 await tap('X 综合问题');await l('input[name=q]').fill('X03.a');await tap('查询');
 await tap('查时限供给');
 await check('AC076','从 X03.a 取本窗初余',await txt('#k-margin'),'+6 秒');
 await tap('查时限依据');await check('AC076','四个实读位置',await act('kRead').allTextContents(),['时序 · P03.2 → 目标 · E06.a','时序 · P03.2 → 收报 · E06.d/receipt','通路 · P04.1 → 外路 · E06.b','互斥 · P02.3 → 释放 · E06.c']);await esc();
 await mark('AC076','前·另查独立 K4 反例');
 await tap('看反例 FG-02/B');
 await verify('AC076','反例同窗目标和终点','#k-inspect','FG-02/B','29:18','30:00','30:03','反驳必达');
 await back('#k-margin');await check('AC076','返回时 K3 未被推翻',await txt('#k-margin'),'+6 秒');
 await mark('AC076','前·改为释放缺证');
 await select('bFree','missing');await check('AC076','不能因读过目录补件',await txt('#k-margin'),'待核');
 await select('bFree','now');await check('AC076','补证后方可重算',await txt('#k-margin'),'+6 秒');

 await fresh('K01');
 await mark('AC077','前·从实际问题进入，讲授和限制各有独立键');
 await tap('在示例中查');
 await shot('map');
 const graphVisible=width>=1200;
 const relation=async(key,role)=>{
  const selector='#k-edge-'+key;
  await l(selector).press('Enter');
  await verify('AC077',role+' 核方向、角色、范围、两端及边版','dialog[open]','R@1 → P03.2@1',role+' · 出','G1 教学域','分类','Relation/'+key+'@1','计证据 0 份');
  await esc();await check('AC077',role+' Esc 返回关系词',await focus(),'k-edge-'+key);
 };
 await relation('teach','讲授');
 const modeVisible=await act('kList').isVisible();
 if(width===1440||width===390)await check('AC077','按可用宽度选图或逐行',modeVisible,graphVisible);
 if(modeVisible){
  const widths=await l('.k-node').evaluateAll(nodes=>nodes.map(n=>n.getBoundingClientRect().width));
  const edges=await l('.k-edge').evaluateAll(nodes=>nodes.map(n=>n.getBoundingClientRect().width));
  await check('AC077','节点 144～208，关系词保留 72',[widths.length,Math.min(...widths)>=144,Math.max(...widths)<=208,Math.min(...edges)>=72],[5,true,true,true]);
  await tap('切换列表');
 }
 await verify('AC077','文字表示保留同一对端点','#k-plot','外路启动窗口 → 讲授 → 过程与关键路径','外路启动窗口 → 限制 → 过程与关键路径');
 await verify('AC077','文字路径同时标明域与修订','#k-plot','Relation/teach@1','Relation/limit@1','G1 教学域');
 await relation('limit','限制');
 if(modeVisible)await tap('切换关系图');
 await check('AC077','切回可用图式不丢所选边',await l('.k-edge[aria-pressed=true]').getAttribute('id'),'k-edge-limit');
 await mark('AC077','前·收折单支与撤边分开核');
 const kept=async()=>[await l('#k-edge-teach').count(),await l('#k-edge-limit').count(),await txt('#k-node-4 strong')];
 await tap('折叠讲授');await check('AC077','只折一条',await kept(),[0,1,'过程与关键路径']);
 await tap('展开讲授');await check('AC077','原边可重新展开',await kept(),[1,1,'过程与关键路径']);
 await l('#k-edge-teach').click();await tap('撤下讲授关系');
 await check('AC077','禁原路径，回有效中心节点',[...await kept(),await focus(),await modal.count()],[0,1,'过程与关键路径','k-node-0',0]);
 await relation('limit','限制');
 await tap('重取合法关联');await relation('teach','讲授');
 await mark('AC077','前·隐藏菜单与正式更改位置');
 await tap('隐藏主类菜单');
 await check('AC077','菜单仅余另一处，正式编目未动',[await l('.k-result>.accent').allTextContents(),await seen('.k-control','正式编目仍有两处')],[['P03.2'],['正式编目仍有两处']]);
 await tap('显示主类菜单');await check('AC077','重取菜单，显示两处',await l('.k-result>.accent').allTextContents(),['P03.2','P07.3']);
 await tap('撤原主类并升 P03.2');
 await check('AC077','正式换主类，当前路径和新版本',[await l('.k-result>.accent').allTextContents(),await seen('.k-control','第 2 版','P03.2 已升为主类')],[['P03.2'],['第 2 版','P03.2 已升为主类']]);
 await tap('查看 R@1');await verify('AC077','独立判断仍可查','main','一处放置','+6 秒');
 await tap('重新取教学目录');await verify('AC077','重取复验','main','主类 P07.3','两处放置');
 
 await fresh('K02');await shot('time');
 const state=async()=>[await txt('#k-margin'),await txt('#k-answer .k-figure'),await txt('#k-answer h2')];
 const waiting='暂不能确定',proposal='可列为候选',veto='排除这次查法';
 await mark('AC041','前·查侦察边界及初始否决');
 await check('AC041','G1 先扣四秒',await state(),['+6 秒','余 2 秒',proposal]);
 for(const [value,slack,verdict] of [['6','余 0 秒',proposal],['7','晚 1 秒',veto],['unknown','时间待核',waiting]]){
  await mark('AC041','前·其他条件相同时上界为 '+value);
  await select('bScout',value);
  await check('AC041','外路保底与上界 '+value,await state(),['+6 秒',slack,verdict]);
 }
 await mark('AC041','前·G2 只查距离，另确认比较');
 await select('build','G2');
 await check('AC041','未同意不沿用 G1 余量和案例',[await seen('main','100 单位'),await l('#k-margin').count(),/FG-02/.test(await txt('main'))],[['100 单位'],0,false]);
 await tap('确认沿用条件');
 await check('AC041','G2 初迟否决，未知耗时仍单列',[...await state(),await seen('#k-answer','初始已迟 2 秒','耗时上界待补')],['-2 秒','时间待核',veto,['初始已迟 2 秒','耗时上界待补']]);
 await select('build','G1');await check('AC041','退回 G1 不重置耗时',await state(),['+6 秒','时间待核',waiting]);
 for(const [key,v,expected] of [['bRec','late',4],['bFree','beyond',23],['bFree','late',4]]){
  await mark('AC041','前·上界未知，另试 '+key+'='+v);
  await select(key,v);
  await check('AC041','只改首次可动，原题时限仍可另查',await state(),['-'+expected+' 秒','时间待核',veto]);
  await verify('AC041','否决和缺项并存','#k-answer','初始已迟 '+expected+' 秒','耗时上界待补');
  await select(key,'now');
 }
 await select('bScout','4');await check('AC041','补回 4 秒再列候选',await state(),['+6 秒','余 2 秒',proposal]);
 await mark('AC035','前·移去同刻先序');
 await select('bOrder','unknown');await check('AC035','保留最迟，首可动与余量均待核',[...await state(),await seen('main','待核 → 25:18')],['待核','时间待核',waiting,['待核 → 25:18']]);
 await select('bOrder','known');await check('AC035','补回先后',await txt('#k-margin'),'+6 秒');
 await mark('AC037','前·移去送达');await select('bRec','missing');await check('AC037','缺送达不判有无机会',await txt('#k-margin'),'待核');
 await tap('恢复初始条件');
 await mark('AC042','前·超支同时缺退路');
 await tap('试超预算且退路未知');
 await check('AC042','正余量不盖过否决或缺件',[...await state(),await seen('#k-answer','超预算 1 单位','退路待补')],['+6 秒','余 2 秒',veto,['超预算 1 单位','退路待补']]);
 await tap('恢复初始条件');await select('bResponse','same');
 await check('AC042','相同选路不建议补查',await txt('#k-answer h2'),'不改变选择，无需另查');
 await select('bMoney','over');await select('bScout','7');await select('bExit','no');await select('bResponse','unknown');
 await verify('AC042','三项否决及缺动作同列','#k-answer','查后超时 1 秒','超预算 1 单位','无退路','无报动作待补');
 await tap('恢复初始条件');await check('AC042','预算与退路同时恢复',await state(),['+6 秒','余 2 秒',proposal]);

 await fresh('K03');await shot('opening');
 await mark('AC079','前·核原记录及两项实绩');
 const pay=()=>l('#k-payment strong').allTextContents();
 const original=['可以支付','60 秒 → 70 秒','62 秒 · 实际受理','72 秒 · 实际生效','余 1 秒'];
 await check('AC079','同池可付，区分排程与两端实绩',await pay(),original);
 for(const [v,amount] of [['受理','62000'],['生效','72000']]){
  await tap('查'+v+'原件');await verify('AC079','回查'+v+'回执','dialog[open]',amount+' 毫秒','原记录');await esc();
 }
 await tap('交换检查顺序');await check('AC079','换序不改首差',[await txt('.k-order b'),...await pay()],['核余额 → 核槽位',...original]);
 await mark('AC079','前·将 60 秒库存改为 49 食');
 await select('kFood','49');
 const poor=['差 1 食','64 秒 → 74 秒','64 秒 · 推算','74 秒 · 推算','晚 1 秒'];
 await check('AC079','完整账至 64 秒补足，首差与后继',[...await pay(),await txt('#k-first h3'),await act('kSource').count()],[...poor,'付款窗晚 1 秒',0]);
 await tap('查首差');await verify('AC079','重入即时付款，仅查已交存和必要前提','main','49 食','差 1 食，不能付','替代来源','单槽空闲','X16.a.4');
 await check('AC079','即时付款不得读后账',/64 秒|74 秒/.test(await txt('main')),false);
 await back('#k-payment');await check('AC079','回原付款条件与焦点',[...await pay(),await txt(':focus')],[...poor,'查首差']);
 await mark('AC079','前·只保留 60 秒已知余额');
 await tap('移去后账');
 await check('AC079','撤后账仅保无法即时付，首差不明',[...await pay(),await txt('#k-first h3')],['差 1 食','待核','无可核受理','无可核生效','待核','支付时点待核']);
 await verify('AC079','缺口与补件','#k-first','同池同窗连续变点及先后','误窗与责任待核');
 await tap('少 1 食');await check('AC079','补同池连续账，重算原差',await pay(),poor);
 for(const [v,expected,diff] of [['edge','63 秒 → 73 秒','恰好压线'],['tick','63.001 秒 → 73.001 秒','晚 1 毫秒'],['unordered','待核','待核']]){
  await mark('AC079','前·核同刻变点 '+v);await select('kCash',v);
  const actual=await pay();await check('AC079','补账先后 '+v,[actual[1],actual[4]],[expected,diff]);
 }
 await tap('足额却晚排');await verify('AC079','足额另案只定位，不归责','main','64 秒 · 实际受理','74 秒 · 实际生效','暂无触发证据','不自动建立变体');
 await tap('只留余额');await check('AC079','可付不等于已完成',await pay(),['可以支付','60 秒 → 70 秒','无可核受理','无可核生效','待核']);
 await tap('原记录');await check('AC079','回到付款行与两端回执',[...await pay(),await focus()],[...original,'k-payment']);
 await tap('查首差');await verify('AC079','另取 50 食原题','main','已交存','50 食','可以支付');
 await back('#k-payment');await tap('科技条件');await verify('AC079','转运另题的前提','main','90 食','42 秒');
 await select('kSlot','one');await verify('AC079','单槽串行再核','main','62 秒');
 await select('kPrior','done');await verify('AC079','A 已生效单槽','main','50 食','50 秒');
 await select('kSlot','two');await verify('AC079','A 已生效双槽','main','30 秒');

 await fresh('K02');
 await mark('AC035','前·另开应对示例，时间资格不混入渡口');
 await tap('应对是否错过');
 const reaction=async()=>[await txt('#k-reaction-margin'),await txt('#k-reaction h2')];
 await check('AC035','独立应对题，104 秒送达已迟',[...await reaction(),/渡口|25:12/.test(await txt('#k-reaction'))],['−1 秒','无机会',false]);
 await select('kReceipt','early');await check('AC035','102 秒送达且完整扫描无行动',await reaction(),['+1 秒','有机会，未执行']);
 await select('kTrack','gap');await check('AC035','断档不算未执行',await reaction(),['+1 秒','响应未知']);
 await select('kTrack','acted');await check('AC035','补入 103 秒合法响应',await reaction(),['+1 秒','已有准时响应']);
 await verify('AC035','另查完成和分母','#k-reaction','复核练习和知识分母','动作是否完成另查');
 const before=await txt('#k-reaction');await select('kOutcome','loss');
 await check('AC035','改赛后胜负不改此前判断',await txt('#k-reaction'),before);
 await fresh('K01');await tap('X 综合问题');
 for(const [id,terms] of [['X03.b',['P06.4','未送达不改原盲答']],['X06.b',['P06.1','P06.5']],['X16.a',['P02.1','立即支付']]]){
  await mark('AC076','前·核 '+id+' 声明与补录');
  await l('input[name=q]').fill(id);await tap('查询');
  await l(`[data-a="kCriteria"][data-id="${id}"]`).click();
  await verify('AC076','独立声明不表示已取值 '+id,'dialog[open]','声明输入 · 尚未实取',...terms);await esc();
 }



 // 第二版 C04。即时付款题只看当时库存，导航回原组同时验证模板、回执和核查次序。
 const historyTo=async(direction,target)=>{if(direction==='back')await p.goBack();else await p.goForward();await l(target).waitFor()};
 const payCheck=async(label,expected,order)=>{
  await check('AC079',label,[...await pay(),await txt('.k-order b'),await focus()],[...expected,order,'k-checkpay']);
 };
 for(const [branch,expected] of [
  ['tick',['差 1 食','63.001 秒 → 73.001 秒','63.001 秒 · 推算','73.001 秒 · 推算','晚 1 毫秒']],
  ['late',['可以支付','60 秒 → 70 秒','64 秒 · 实际受理','74 秒 · 实际生效','晚 1 秒']],
  ['missing',['差 1 食','待核','无可核受理','无可核生效','待核']],
  ['record',original]
 ]){
  await fresh('K03');await mark('AC079','C04 回查付款，建立原组 '+branch);
  if(branch==='tick'){await tap('少 1 食');await select('kCash','tick')}
  if(branch==='late')await tap('足额却晚排');
  if(branch==='missing')await tap('移去后账');
  if(branch!=='record')await tap('交换检查顺序');
  const order=branch==='record'?'核槽位 → 核余额':'核余额 → 核槽位';
  await check('AC079','回查前付款与回执 '+branch,await pay(),expected);
  await tap('查首差');
  await check('AC079','K02 仅问 60 秒，不披露后账 '+branch,[/63\.001|73\.001|64 秒|74 秒|62 秒|72 秒/.test(await txt('main')),await txt('main .k-kv:first-of-type strong')],[false,expected[0]==='可以支付'?'50 食':'49 食']);
  await tap('返回该组付款条件');await payCheck('主动返回原组 '+branch,expected,order);
  await historyTo('back','[data-a=kReturnPay]');
  await historyTo('back','#k-payment');await payCheck('连续后退回原帧 '+branch,expected,order);
  await historyTo('forward','[data-a=kReturnPay]');
  await historyTo('forward','#k-payment');await payCheck('前进回主动定位 '+branch,expected,order);
  await tap('查首差');await back('#k-payment');await payCheck('从查首差点上一步 '+branch,expected,order);
 }
 await fresh('M01');await mark('AC048','C04 仅冻结 FG-03，原路径与另查示例分开');
 await l('input[name=q]').fill('FG-03');await tap('查询');await tap('全选本次结果');await tap('预览研究样本');await tap('确认冻结并比较');
 const rates=()=>l('.st-rates strong').allInnerTexts();
 const only03=['0/1','0/1','1/1'];
 const readStudy=async label=>{
  await l('[data-a=mStudyUnit]').first().waitFor();
  const selection=await l('[data-a=mStudyUnit][aria-pressed=true],[data-a=mStudyPath][aria-pressed=true],[data-a=mStudyFilter][aria-pressed=true]').allInnerTexts();
  await check('AC050',label,[await rates(),selection.sort(),await l('.st-records .st-row button').allInnerTexts()],[only03,['03 改近路','按局','只看反例'].sort(),['FG-03/A']]);
 };
 await check('AC048','一局原始记录',await rates(),['1/1','1/1','1/1']);
 await tap('03 改近路');await tap('按局');await tap('只看反例');await readStudy('更改路径并限定当前视图');
 await tap('去图谱查分母');await tap('看反例 · 压线出发却晚到');
 await verify('AC050','FG-02 独立查证，不计入原批','main','FG-02 为独立教学示例','晚 3 秒到');
 await l('#k-node-0').click();await tap('核对分母');await check('AC050','K4 只给原批分母',await l('dialog .k-kv strong').allInnerTexts(),only03);await esc();
 await tap('查看跨局研究');await readStudy('K4 主动转回 M07 保留按局、路径和反例');
 await historyTo('back','#k-node-0');await historyTo('forward','[data-a=mStudyUnit][data-id=game]');await readStudy('浏览器前进后退也保留原批');
 await back('#k-node-0');await l('#k-node-2').click();await tap('看反例片段');
 await verify('AC049','独立片段核第二窗','main','FG-02/B','晚到 3 秒');
 await tap('打开同批研究');await readStudy('另查 FG-02 原证后不扩大原批');
 await back('[data-a=goto][data-page=M07]:has-text("打开同批研究")');await back('#k-node-2');await l('#k-node-4').click();await tap('试算补侦');
 await check('AC050','K01 经 K02 的研究分母',await rates(),only03);
 await tap('查看跨局研究');await readStudy('K02 主动转回原批，不能变七窗');
 await back('#k-margin');await tap('看反例 FG-02/B');await tap('查看跨局研究');await readStudy('K02 先另查反例再回原批');

 await back('#k-node-2');await back('#k-margin');
 for(const name of ['比较两版规则','查外路']){
  await mark('AC050','原批进入 '+name+'，回 K02 保留研究条件');
  await tap(name);if(name==='查外路')await tap('另试路线条件');
  await tap('核时限与反例');await check('AC050','从 '+name+' 主动转回时限题',await rates(),only03);
  await tap('查看跨局研究');await readStudy('回查 '+name+' 后的同批原成员');await back('#k-margin');
 }

 // 原研究批只为返回定位。G2 的单题时限不得把 G1 样本带进结果。
 await mark('AC050','C04 研究原批经战情室核原局，再独立核 G2');
 await tap('试算出发');await tap('查时限判断');
 await check('AC050','B02 原局入口回知识页仍是选中一局',await rates(),only03);
 await tap('试算出发');await tap('G2 · 100');await tap('沿用前提，只换距离');await tap('查 G2 条件');
 await check('AC038','G2 尚未确认时无原局分母和另窗入口',[await rates(),await button('看反例 FG-02/B').count()],[[],0]);
 await tap('确认沿用条件');
 await check('AC038','G2 只出当前时限，不把 G1 样本当 G2 依据',[await txt('#k-margin'),await rates(),await button('查看跨局研究').count(),/FG-02|FG-03/.test(await txt('main'))],['-2 秒',[],0,false]);
 await tap('查原局时限');await check('AC050','只有显式回 G1 才读原批',[await txt('#k-margin'),await rates()],['+6 秒',only03]);
 await tap('查看跨局研究');await readStudy('经 G2 后回 G1 仍为 FG-03 单局近路并保留筛选');


 // 第二版 C06。先读已知下界，再撤一项。跨页只能传已显示的条件。
 const setB=(key,value)=>l('#b-'+key).selectOption(value);
 const kInputs=keys=>Promise.all(keys.map(k=>l('#k-'+k).inputValue()));
 for(const [fixed,value,other,lower,delay,gap] of [
  ['bRec','late','bFree','25:22','4 秒','整队释放缺证'],
  ['bFree','beyond','bRec','25:41','23 秒','收报缺证'],
  ['bRec','edge1','bFree','25:18.001','1 毫秒','整队释放缺证']
 ]){
  await fresh('K02');await mark('AC041','C06 保留 '+fixed+' 为 '+lower+'，补侦上界未知，另撤 '+other);
  await select('bScout','unknown');await select(fixed,value);
  await verify('AC041','撤证前有精确否决','#k-answer','初始已迟 '+delay,'耗时上界待补');
  await select(other,'missing');
  await check('AC041','仅失精确值，保留否决 '+lower,await state(),['待核','时间待核',veto]);
  await verify('AC037','保留首动下界与缺证同列','#k-lower',lower,'外路必迟','至少迟 '+delay,gap,'精确余量待核');
  await verify('AC041','补侦否决与缺证并列','#k-answer','初始至少迟 '+delay,'耗时上界待补',gap);
  await tap('试算出发');await verify('AC037','B02 保留同题现有下界','#b-result',lower,'至少迟 '+delay,'初始余量 待核');
  await verify('AC041','B02 未恢复未知上界','#b-scout','排除这次查法','至少迟 '+delay,'耗时上界待核');
  await back('#k-answer');
  await check('AC037','上一步不回填缺证',await kInputs([fixed,other,'bScout']),[value,'missing','unknown']);
  await select(other,'now');await verify('AC041','明确补回独立依据后才有精确值','#k-answer','初始已迟 '+delay);
  await select(fixed,'now');await check('AC041','撤下延迟条件，未知上界仍待核',await state(),['+6 秒','时间待核',waiting]);
  await select('bScout','4');await check('AC041','恢复全部可用条件',await state(),['+6 秒','余 2 秒',proposal]);
 }
 await fresh('K02');await mark('AC037','C06 准备 6000 和 6001 毫秒卡同一下界');
 await select('bRec','missing');await select('bScout','unknown');await select('bPrep','6000');
 await check('AC037','下界恰等不能替代缺送达',await state(),['待核','时间待核',waiting]);
 await verify('AC037','等时仍有可能，未证可行','#k-lower','25:12','暂不能判定','收报缺证');
 await select('bPrep','6001');
 await verify('AC037','增加 1 毫秒即触发必迟','#k-lower','至少迟 1 毫秒','精确余量待核');
 await check('AC041','初始独立否决仍保留',await state(),['待核','时间待核',veto]);
 await tap('比较两版规则');await verify('AC037','K02 到 W03 沿用缺件、准备和精度','#w-route-right','至少迟 1 毫秒','最迟 25:11.999','精确余量待核');
 await tap('核时限与反例');await check('AC037','W03 另开回 K02 时同题',await kInputs(['bRec','bPrep']),['missing','6001']);
 await verify('AC037','回 K02 仍至少迟 1 毫秒','#k-lower','至少迟 1 毫秒');
 await select('bPrep','0');await select('bScout','unknown');await select('build','G2');
 await verify('AC038','换距确认前明确缺证','#k-inherit','待核','25:12','26:00');
 await tap('确认沿用条件');await verify('AC037','G2 缺收报仍至少迟两秒','#k-lower','至少迟 2 秒','精确余量待核');
 await tap('比较两版规则');await l('#w-borrow').check();await tap('应用路线');
 await verify('AC037','W03 对照仍保留 G2 否决','#w-route-right','至少迟 2000 毫秒','精确余量待核');
 await tap('查 G2 时限条件');await tap('确认沿用条件');await verify('AC037','G2 经资料返回未伪造余量','#k-lower','至少迟 2 秒','精确余量待核');
 await select('bRec','now');await check('AC037','补回收报后得精确初余',await txt('#k-margin'),'-2 秒');

 await fresh('B02');await mark('AC038','B02 晚收报与非预置拟启，经 G2 查 K02');
 await l('#b-time').fill('25:24.893');await l('#b-time').press('Enter');
 await setB('bRec','late');await setB('bScout','unknown');await setB('bNear','now');
 await tap('需留守，替补待核');await tap('G2 · 100');await tap('沿用前提，只换距离');await tap('假设期限后仍畅通');
 await verify('AC038','B02 提供基准','#b-result','最早可动 25:22','初始余量 −12 秒','1574893 毫秒');
 await tap('查 G2 条件');
 await verify('AC038','确认前明示实际拟沿用值','#k-inherit','25:22 / 25:12','25:24.893','26:00','0 毫秒','期限后仍通畅');
 await check('AC038','未再次确认不先算',await l('#k-margin').count(),0);
 await tap('确认沿用条件');
 const borrowed=['bRec','bFree','bScout','bGuard','bNear','bPrep'];
 await check('AC038','K02 同一支所有读值',[...await kInputs(borrowed),...await state()],['late','now','unknown','unknown','now','0','-12 秒','时间待核',veto]);
 await verify('AC038','初始否决和三个独立缺口','#k-answer','初始已迟 12 秒','耗时上界待补','替补待核','近路全程待核');
 await tap('试算出发');await verify('AC038','回传已确认拟启和假设','#b-result','最早可动 25:22','初始余量 −12 秒','1574893 毫秒');
 await check('AC038','非默认拟启、收报与侦察原值不改',await Promise.all(['time','bRec','bScout','bNear'].map(v=>l('#b-'+v).inputValue())),['25:24.893','late','unknown','now']);
 await historyTo('back','#k-margin');await historyTo('back','#b-result');
 await verify('AC038','浏览器两级历史还原同支','#b-result','最早可动 25:22','初始余量 −12 秒','1574893 毫秒');
 await historyTo('forward','#k-margin');await check('AC038','前进重读原支',await txt('#k-margin'),'-12 秒');


 // 第二版 C05。回历史既不越权，也不能以新代次替代旧确认。
 await fresh('K02');await mark('AC004','G2 已确认比较，转 W04 单撤外路配对');
 await select('bRec','late');await select('build','G2');await tap('确认沿用条件');
 await check('AC038','撤前有初迟',await txt('#k-margin'),'-12 秒');
 await tap('比较两版规则');await tap('查看构建差异');await l('#w-unpaired').check();
 await verify('AC004','在资料页撤去配对','main','未配对');
 await historyTo('back','#w-route-right');await verify('AC004','资料页保留独立值','#w-route-right','100 距离单位','50 秒','外路未配对');
 await historyTo('back','#k-no-pair');
 const cut=async label=>check('AC004',label,[await seen('main','两版外路未配对','100 单位'),await l('#k-margin').count(),await act('kCompare').count(),await button('试算出发').count(),(await txt('main')).includes('25:10')],[['两版外路未配对','100 单位'],0,0,0,false]);
 await cut('K02 后退不恢复失效时限、旧确认或出站');
 await select('build','G1');await check('AC004','G1 可独立使用',await txt('#k-margin'),'-4 秒');
 await select('build','G2');await cut('换回 G2 仍无配对');
 await historyTo('forward','#w-route-right');await historyTo('forward','#w-unpaired');
 await check('AC004','前进仍是撤证状态',await l('#w-unpaired').isChecked(),true);
 await l('#w-unpaired').uncheck();await back('#w-route-right');await back('#k-inherit');
 await check('AC038','补证后未重签初余',[await seen('#k-inherit','25:22','重新确认'),await l('#k-margin').count()],[['25:22','重新确认'],0]);
 await tap('确认沿用条件');await check('AC038','重签同支后重算',await txt('#k-margin'),'-12 秒');
 await tap('比较两版规则');await l('#w-unpairedRoute').check();await tap('应用路线');
 await l('#w-unpairedRoute').uncheck();await tap('应用路线');await back('#k-inherit');
 await check('AC038','连续撤补不复活旧比较',[await seen('#k-inherit','25:22','重新确认'),await l('#k-margin').count()],[['25:22','重新确认'],0]);



 // 第三版。每一次主动跨页独立核对成员、路径、三率、单位、筛选和可见窗，然后再测历史。
 if([390,1440].includes(width)){
  const studyHome=()=>l('[data-a=home][data-id=K]:visible').first().click();
  const viaSettings=async name=>{await act('access').first().click();await tap(name)};
  const freeze=async ids=>{
   for(const i of ids)await tap('勾选 FG-0'+i);
   await tap('预览研究样本');await tap('确认冻结并比较');
  };
  const whole=['4/6','3/5','3/6'];
  const cleanStudy=async label=>{
   await check('AC048','R03 '+label,[await rates(),/所选 FG|03 改近路/.test(await txt('.st-knowledge'))],[whole,false]);
  };
  for(const [ids,expected,filtered] of [
   [[3],['0/1','0/1','1/1'],true],
   [[1,3],['0/2','0/2','1/2'],false],
   [[1,3,4],['1/3','1/3','1/2'],false]
  ]){
   const prefix='R03 '+ids.join('＋')+' / ',members='所选 '+ids.map(i=>'FG-0'+i).join('、')+' · 03 改近路';
   const verifyStudy=async label=>{
    await l('.st-records').waitFor();
    const active=await l('[data-a=mStudyUnit][aria-pressed=true],[data-a=mStudyPath][aria-pressed=true],[data-a=mStudyFilter][aria-pressed=true]').allInnerTexts();
    await check('AC050',prefix+label,[await rates(),(await txt('.st-research')).includes(members),active.sort(),await l('.st-records .st-row button').allInnerTexts()],
     [expected,true,['03 改近路','按局',...(filtered?['只看反例']:[])].sort(),(filtered?[3]:ids).map(i=>'FG-0'+i+'/A')]);
   };
   const verifyKnowledge=async label=>{
    await l('.st-knowledge').waitFor();
    await check('AC048',prefix+label,[await rates(),await txt('.st-knowledge h3')],[expected,'跨局对照 · '+members]);
   };
   const returnCheck=async(label,name='查看跨局研究')=>{
    await verifyKnowledge(label+' 判断页');
    await tap(name);await verifyStudy(label+' 主动回查');
    await historyTo('back','#k-margin');await verifyKnowledge(label+' 后退');
    await check('AC050',prefix+label+' 后退落在实际来处',await txt(':focus'),name);
    await historyTo('forward','.st-records');await verifyStudy(label+' 前进');
   };
   await fresh('M01');await mark('AC048',prefix+'预览后冻结本次勾选');
   await freeze(ids);await tap('03 改近路');await tap('按局');
   if(filtered)await tap('只看反例');
   await verifyStudy('原批已设');
   for(const [entry,key] of [
    ['查外路规则',''],['查 G1 路线原件',''],['定位收报 25:12','E06.d'],
    ['定位实启 25:40','E08.start'],['定位到齐 26:22','E08.arrive']
   ]){
    await mark('AC050',prefix+entry);
    await tap(key.startsWith('E08')?'对照知识判断':'去图谱查分母');
    if(key){
     if(key==='E06.d')await l('#k-node-1').click();
     await tap(entry);
     await check('AC049',prefix+entry+' 对准事件与焦点',[await l('#m-event').inputValue(),await focus(),await l('.m-spots [aria-pressed=true]').getAttribute('data-id')],[key,'m-event',{'E06.d':'F','E08.start':'W','E08.arrive':'G'}[key]]);
     await tap('核对条件');
    }else{
     if(entry==='查外路规则')await l('#k-node-2').click();
     else{await tap('查看依据');await act('kRead').nth(2).click()}
     await tap(entry);await tap('另试路线条件');await tap('核时限与反例');
    }
    await returnCheck(entry);
   }
   if(ids.includes(1)){
    await tap('FG-01/A');await tap('回查原局实启');
    await check('AC049',prefix+'从窗口进入实启',await l('#m-event').inputValue(),'E08.start');
    await tap('核对条件');await returnCheck('先查 01 原窗');
   }
   await tap('去图谱查分母');await tap('X 综合问题');await l('input[name=q]').fill('X03.a');await tap('查询');await tap('查时限供给');
   await returnCheck('X03.a 取原窗','展开跨局研究');
   await tap('去图谱查分母');await l('#k-node-4').click();await tap('查 P03.2');await tap('查看 R@1');await tap('试算补侦');
   await tap('查原时限');await act('kRead').nth(2).click();await tap('查 G1 路线原件');await tap('另试路线条件');
   await tap('带此假设去推演');await tap('查时限判断');await returnCheck('P03.2 经原件、推演回查');
   await tap('对照知识判断');await select('build','G2');await tap('确认沿用条件');
   await check('AC038',prefix+'另立比较只读 G2 时限',[await txt('#k-margin'),await rates(),/FG-0[1-6]|03 改近路/.test(await txt('main'))],['-2 秒',[],false]);
   await tap('查原局时限');await returnCheck('回 G1 重验原批');
   await tap('对照知识判断');await tap('探索图谱');await tap('判断与案例');await verifyKnowledge('知识子页原批');
   if(ids.length===1){
    await tap('开局与付款');await tap('判断与案例');await cleanStudy('另开付款题再查渡口');
   }else if(ids.length===2){
    await viaSettings('切换到访客乙');await studyHome();
    await check('AC048',prefix+'空工作区不可沿用原批',[await rates(),await button('打开知识图谱合成示例').count(),/FG-0|03 改近路/.test(await txt('main'))],[[],1,false]);
    await tap('打开知识图谱合成示例');await tap('判断与案例');await cleanStudy('换人后独立查阅');
    await viaSettings('切回教甲');await studyHome();await tap('判断与案例');await cleanStudy('切回也不重用旧批');
   }else{
    await tap('查看跨局研究');await tap('重新选局');await freeze([1]);await tap('对照知识判断');
    await check('AC048',prefix+'重选 01 原始记录',[await txt('.st-knowledge h3'),await rates()],['跨局对照 · 所选 FG-01 · 原始记录',['0/1','0/1','0/1']]);
    await studyHome();await tap('判断与案例');await cleanStudy('一级导航另开');
   }
  }
  await fresh('K02');await cleanStudy('独立冷开');
  await fresh('K01');await tap('在示例中查');await tap('试算补侦');await cleanStudy('冷开图谱再查');
  await fresh('M07');await check('AC048','R03 独立研究基线',[await rates(),await button('按窗').getAttribute('aria-pressed'),await l('.st-records .st-row').count()],[whole,'true',7]);
 
  await fresh('M01');await mark('AC050','R03 交换条件设置顺序，切窗后重做 03 改近路');
  await freeze([1,3,4]);await tap('只看反例');await tap('按局');await tap('03 改近路');
  await tap('去图谱查分母');await tap('看反例 · 压线出发却晚到');await tap('看反例片段');
  await verify('AC049','R03 另查 FG-02 保留外部原窗标注','main','另查 FG-02，不计入当前研究','所选 FG-01、FG-03、FG-04 · 03 改近路');
  await tap('打开同批研究');
  await check('AC050','R03 另查 02/B 不增样本，三局筛到一窗',
   [await rates(),await l('.st-records .st-row button').allInnerTexts(),await seen('.st-research','只展开 1 / 3 窗'),await button('按局').getAttribute('aria-pressed')],
   [['1/3','1/3','1/2'],['FG-03/A'],['只展开 1 / 3 窗'],'true']);
  await tap('清空筛选');await tap('按窗');await tap('03 路径未知');await tap('对照知识判断');await tap('定位实启 25:40');await tap('核对条件');await tap('查看跨局研究');
  await check('AC050','R03 未知路径不作未采用，返回保留三局按窗和四号缺反馈',
   [await rates(),await button('按窗').getAttribute('aria-pressed'),await seen('.st-research','FG-04/A 缺到齐反馈','FG-03/A 缺实启路线'),await l('.st-records .st-row button').allInnerTexts()],
   [['1/2','1/2','1/2'],'true',['FG-04/A 缺到齐反馈','FG-03/A 缺实启路线'],['FG-01/A','FG-03/A','FG-04/A']]);
  await tap('03 改近路');await tap('对照知识判断');
  await check('AC050','R03 补近路后重验知识页三率',await rates(),['1/3','1/3','1/2']);
  await tap('应对是否错过');await tap('查看渡口时限');await cleanStudy('另立应对时机题后重新查渡口');
 }


 // R04。跨域期间只显示另一个独立程序例，恢复原任务并合法放弃后再查同源反馈。
 if([1440,390].includes(width)){
  const inspectK1=async()=>{
   await tap('K 知识层');await l('[data-a=kCriteria][data-id=K1]').click();await modal.waitFor();
  };
  for(const [page,alternate,quit] of [['K05','个人练习','放弃本轮'],['K04','教练课堂','放弃本次']]){
   await fresh(page);await mark('AC080','R04 '+page+' 已开题未交，异域查目录');
   await act('access').first().click();await tap('模拟撤销访问');await tap('重新进入公开示例');
   await l('[data-a=home][data-id=K]:visible').first().click();await inspectK1();
   const visible=await txt('body')+' '+await modal.ariaSnapshot();
   await check('AC080','R04 '+page+' 待揭不通过知识层透露反馈',
    [await seen('dialog[open]','调拨指令','到账情况待核'),/15[269] 秒|16[02] 秒|162000|152000|双线 A/.test(visible)],[['调拨指令','到账情况待核'],false]);
   await esc();await tap(alternate);
   await check('AC005','R04 '+page+' 跨域同题无轮次与反馈',
    [(await txt('.context')).includes('合成练习 · 暂不可用'),(await txt('main')).includes('同源练习暂不可用'),/已结束|已揭晓|第 1 轮|16[02] 秒/.test(await txt('main'))],[true,true,false]);
   await act('access').first().click();await tap('切回教甲');
   await check('AC080','R04 '+page+' 只能先领回原任务',p.url().split('#')[1],page);
   await tap(quit);await tap('确认放弃');await tap('回知识目录');await inspectK1();
   await verify('AC080','R04 '+page+' 原轮明确结束才重新开放原例','dialog[open]','严格早于 160 秒','159 秒下令，162 秒确认仍迟');await esc();
  }
 
  await fresh('K04');await mark('AC081','R04 个人合法讲评后撤、补 A 反馈，各查知识层');
  const form=l('form[data-a=kSubmit]');
  for(const key of ['B144','A','B'])await form.locator('input[value="'+key+'"]').check();
  await form.locator('[name=choice]').selectOption({index:1});
  for(const [key,val] of Object.entries({reason:'先核 B 的危险',check:'查回执后切回',defer:'推迟非必要操作',exit:'无切回条件先保底',confidence:'75'}))await form.locator('[name='+key+']').fill(val);
  await tap('锁定本次答案');await tap('确认锁答');await tap('揭晓讲评');
  await verify('AC081','R04 已获反馈后可核实到','main','A · 159 秒下令','162 秒确认');
  await tap('撤去 A 反馈');await tap('探索图谱');await inspectK1();
  await check('AC081','R04 K1 另查已撤反馈时保留下令，撤去实绩',
   [await seen('dialog[open]','159 秒下令','续产确认缺证','暂不可判'),(await txt('dialog[open]')).includes('162')],[['159 秒下令','续产确认缺证','暂不可判'],false]);
  await esc();await tap('个人练习');await tap('补回 A 反馈并重核');await tap('探索图谱');await inspectK1();
  await verify('AC081','R04 补证后目录重现同一项确认','dialog[open]','159 秒下令，162 秒确认仍迟');await esc();
 }


 // 第八版 R4。各题实际点开，分别读各题的依据与禁入内容，关题后核回位。
 if(width===1440||width===390){
  const bodyCheck=async(id,label,sel,required,denied)=>{
   const text=await txt(sel);
   await check(id,'R4 '+label,[required.filter(v=>text.includes(v)),denied.filter(v=>text.includes(v))],[required,[]]);
  };
  await fresh('K02');await mark('AC034','R4 赛后按问题分别取证');
  await bodyCheck('AC035','讲解先查时限','#k-answer',['余 2 秒'],['25:10','26:22','25:40']);
  for(const [name,need,deny] of [
   ['核四个时刻',['下令、受理、实启','26:22 到齐','1540000','1582000','E08.order'],['G/inside','东门内侧','选南外路','交接晚','破口晚']],
   ['四骑到了哪里？',['FG-01/A/1','26:22 抵达东门内侧','a9～a12','G/inside','F411.1','C3.arrival','proof-arrival','E08/arrival','无法判定是否途经 F'],['交接晚','破口晚','抵达渡口']],
   ['比交接晚多久？',['F413.1','E06.a','交接晚 22 秒','1582000 − 1560000 ＝ 22000'],['G/inside','26:10','E09.breach','F412.2']],
   ['比破口晚多久？',['F412.2','E09.breach','破口晚 12 秒','1582000 − 1570000 ＝ 12000'],['G/inside','26:00','E06.a','F413.1']],
   ['两端相隔多久？',['F414.1','相隔 42 秒','1582000 − 1540000 ＝ 42000','不能补出逐段轨迹'],['没有中断','C2.move','G/inside']],
   ['启动时选哪条路？',['F409.4','C2.move','25:40 启动时选南外路 S'],['没有中断','G/inside','26:22']],
   ['途中有中断吗？',['F411.2','E08.journey','没有中断行军','未提供中途坐标'],['C2.move','选南外路','G/inside']],
   ['另查首报时龄',['W/F1/receipt-audit/1','25:10','25:12','1512000 − 1510000 ＝ 2000'],['25:18','26:22','G/inside']],
   ['查时限依据',['K3 · R@1','E06.a','E06.d/receipt','E06.b','E06.c','25:18','+6 秒'],['25:10','E06.seen','时龄','26:22','25:40']]
  ]){
   await tap(name);await bodyCheck('AC034',name,'dialog[open]',need,deny);
   await esc();await check('AC034','R4 '+name+' 回位',await txt(':focus'),name);
  }
  await tap('定位到齐 26:22');await l('.m-spots button[data-id=F]').click();
  await check('AC034','R4 渡口镜头不改原件',[await l('.m-spots [aria-pressed=true]').getAttribute('data-id'),await l('#m-event').inputValue(),await txt('#m-title')],['F','E08.arrive','四骑抵达东门内侧']);
  await l('#m-remove > summary').click();await tap('移除破口记录');await tap('核对条件');
  await check('AC034','R4 撤破口仍可查交接和初余',[await button('比破口晚多久？').count(),await button('比交接晚多久？').count(),await txt('#k-margin')],[0,1,'+6 秒']);
  await tap('比交接晚多久？');await bodyCheck('AC034','原件缺破口','dialog[open]',['交接晚 22 秒'],['E09.breach','12 秒']);await esc();
  await fresh('K02');await tap('核查证据范围');
  const review=(label,yes,no)=>bodyCheck('AC034',label,'#pr-evidence',yes,no);
  await review('两项均获准',['东门内侧 G/inside','晚交接 22 秒','晚破口 12 秒','实隔 42 秒'],['抵达渡口']);
  await tap('撤交接比较');await review('单撤交接比较',['晚破口 12 秒','实隔 42 秒'],['晚交接','F413.1']);
  await tap('撤破口比较');await review('两项均撤',['东门内侧 G/inside','实隔 42 秒'],['晚交接','晚破口']);
  await tap('恢复交接比较');await review('只补交接',['晚交接 22 秒'],['晚破口','F412.2']);
  await tap('恢复破口比较');await tap('撤到场地点');
  await review('地点独立授权',['未取地点','晚交接 22 秒','晚破口 12 秒'],['G/inside','C3.arrival']);
  await tap('恢复到场地点');await tap('原件误标渡口');
  await verify('AC034','R4 原件误标启动隔离','main','到场原件已隔离');
  const held=label=>review(label,['25:40 实启'],['26:22','晚交接','晚破口','实隔 42 秒','G/inside']);
  await held('错址停到场、两差和实隔');await tap('送交复核');await held('受理仍停');
  await tap('核准更正');await held('核准后未重签仍停');
  await tap('重签并重算');await review('重签新修订',['东门内侧 G/inside','晚交接 22 秒','晚破口 12 秒','实隔 42 秒'],['抵达渡口']);
  await tap('查首报时龄');await review('原观察单独可查',['E06.seen','时龄 2000 毫秒'],['25:18','26:22']);
  await tap('撤原观察');await review('撤观察停审计',['时龄停用','25:12'],['25:10','2000 毫秒']);
  await tap('时限讲解');await review('撤观察不改原时限',['最迟 25:18','余 6 秒'],['E06.seen','25:10','26:22']);
  await tap('撤唯一送达');await review('撤送达停讲解',['原时限讲解暂停'],['25:18','余 6 秒']);
  await tap('恢复唯一送达');await review('补送达保留时限',['最迟 25:18','余 6 秒'],['25:10','时龄']);
  await tap('撤交接计划');await review('撤计划停讲解',['原时限讲解暂停'],['25:18','余 6 秒']);
  await tap('原局事件');await review('撤计划不撤破口',['晚破口 12 秒','实隔 42 秒'],['晚交接']);
 }

 // 第八版 R5/R6。每趟直接从 W01 开本人层，只查该次的完整过程。
 if(width===1440||width===390){
  const via=l('#app [data-a=access]'),row=l('.sv-row[data-slot=knowledge]'),read=row.locator('[data-a=svContinue][data-id=knowledge]');
  const opened=()=>l('#panel details[id^=svAt-][open]').evaluateAll(list=>list.map(e=>e.id).sort());
  const settled=()=>p.evaluate(async()=>{await document.fonts.ready;await new Promise(y=>requestAnimationFrame(()=>requestAnimationFrame(y)))});
  const before=async()=>[new URL(p.url()).hash,await l('#w-ver').inputValue(),await l('#w-q').inputValue(),(await txt('#w-computed')).includes('UnitType/u2@1')];
  const page=['#W01','G2','斥候',true];
  const visit=async()=>{
   await fresh('W01');await l('#w-ver').selectOption('G2');await l('#w-q').fill('斥候');await tap('查询');
   await via.click();await tap('我的学院');await l('#svNote').fill('知识回位测试，离开应清除');
  };
  const closeDesk=async label=>{
   await esc();await settled();
   await check('AC101','R5 '+label+' 关闭直接落回资料按钮',[await before(),await via.evaluate(e=>document.activeElement===e),await modal.count()],[page,true,0]);
  };
  await visit();
  await check('AC101','R5 只开本人层，知识原行初始折叠',[await before(),await opened()],[page,[]]);
  await closeDesk('未进目标');
  for(const mode of ['直接点按','先开本人','只开他行']){
   const initial=mode==='直接点按'?[]:mode==='先开本人'?['svAt-knowledge']:['svAt-report'];
   await visit();await mark('AC101','R5 '+mode+' 从本人知识记录续读');
   for(const id of initial)await l('#'+id+' summary').click();
   await check('AC101','R5 '+mode+' 来处',[await before(),await opened(),await read.innerText(),!!await l('#svNote').inputValue()],[page,initial,'继续读外路启动窗口',true]);
   if(mode==='只开他行')await read.press('Enter');else await read.click();
   const target=async label=>{
    await l('#k-saved').waitFor();
    await check('AC101','R5 '+label+' 独立的 G1 题版与时限',
     [new URL(p.url()).hash,await txt('#k-saved'),await seen('#k-inspect','外路启动窗口','25:12','25:18','+6 秒'),/G2|25:10|26:22|知识回位测试/.test(await txt('#main'))],
     ['#K01','我的学院 · 知识收藏 · 47 条件判断 · K3 · R@1 · G1 外路启动窗口',['外路启动窗口','25:12','25:18','+6 秒'],false]);
   };
   const recover=async label=>{
    await p.goBack();await read.waitFor();await settled();
    const visible=await read.evaluate(el=>{
     const group=el.closest('.sv-row'),details=group.querySelector('details'),body=details.querySelector('p'),dialog=el.closest('dialog');
     const g=group.getBoundingClientRect(),a=el.getBoundingClientRect(),b=dialog.getBoundingClientRect(),h=dialog.querySelector('.panel-head').getBoundingClientRect();
     const left=Math.max(0,b.left+dialog.clientLeft),right=Math.min(innerWidth,b.left+dialog.clientLeft+dialog.clientWidth);
     const top=Math.max(h.bottom,b.top+dialog.clientTop,0),bottom=Math.min(innerHeight,b.top+dialog.clientTop+dialog.clientHeight);
     const css=getComputedStyle(el),pad=parseFloat(css.outlineWidth)+parseFloat(css.outlineOffset);
     const inside=(rect,buffer=0)=>rect.top-buffer>=top&&rect.bottom+buffer<=bottom&&rect.left-buffer>=left&&rect.right+buffer<=right;
     const hit=document.elementFromPoint(a.left+a.width/2,a.top+a.height/2);
     return [group.dataset.slot,details.id,details.open,body.checkVisibility({visibilityProperty:true,opacityProperty:true})&&body.innerText.includes('K3 · 外路启动窗口'),
      el===document.activeElement,el.contains(hit),inside(a),css.outlineStyle!=='none'&&parseFloat(css.outlineWidth)>0&&inside(a,pad),
      inside(g.height<=bottom-top?g:group.querySelector('strong').getBoundingClientRect())];
    });
    await mark('AC101','R6 '+label+' 同一趟知识行边界',{button:await read.boundingBox(),row:await row.boundingBox()});
    await check('AC101','R6 '+label+' 原槽详情、动作、焦点、命中、焦点环与整行同验',
     [await txt('#ptitle'),visible,await opened(),await l('#svNote').inputValue(),await before()],
     ['我的学院',['knowledge','svAt-knowledge',true,true,true,true,true,true,true],[...new Set([...initial,'svAt-knowledge'])].sort(),'',page]);
   };
   await target(mode);await recover(mode);
   if(mode==='直接点按'){await p.goForward();await target('再次前进');await recover('再次后退')}
   await closeDesk(mode);
  }
 }

};
