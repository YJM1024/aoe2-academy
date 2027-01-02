'use strict';
module.exports=async({p,fresh,check,mark,width,button,act,assert})=>{
 const l=q=>p.locator(q),read=q=>l(q).innerText(),dialog=()=>read('#pbody');
 const tool=()=>l('#app [data-a="access"]').click();
 const press=key=>p.keyboard.press(key);
 const desk=async()=>{await tool();await act('desk').click()};
 const pick=(name,id)=>l('[data-a="'+name+'"][data-id="'+id+'"]');
 const audience=async()=>{await act('share').click();await act('svAudience').click();await l('[data-a=svView] button[type=submit]').click()};
 const closeAll=async()=>{
  for(let n=0;n<6&&await l('#panel').isVisible();n++)await l('#panel [aria-label="关闭当前层"]').click();
  await l('#panel').waitFor({state:'hidden'})
 };
 const historyBack=async hash=>{
  await p.goBack();await p.waitForURL('**#'+hash);await l('#main').waitFor()
 };
 const route=()=>new URL(p.url()).hash;
 const extract=(text,parts)=>parts.map(part=>text.includes(part)?part:null);
 const expectText=async(id,label,q,parts)=>{
  const value=await read(q);
  await check(id,label,extract(value,parts),parts)
 };
 const snapshot=()=>p.evaluate(()=>{
  const rows=Array.from(document.querySelectorAll('#app input:not([type=hidden]),#app select,#app [aria-pressed=true],#app [aria-current=page],#app [aria-selected=true]')).filter(e=>e.getClientRects().length);
  return {route:location.hash,context:document.querySelector('.context')?.innerText.trim(),
   head:document.querySelector('#main h1')?.innerText,scroll:Math.round(scrollY),
   focus:document.activeElement?.getAttribute('data-a'),
   fields:rows.map(row=>[row.getAttribute('aria-label')||row.tagName,row.name,row.value,row instanceof HTMLSelectElement?row.selectedOptions[0]?.textContent:row.innerText?.slice(0,32)])}
 });
 // 额外检查共享任务在大字下的重排。窄至 320 时只复查共享区，正式动作双走按 1440 和 390。
 async function sharedSize(name,limit=width){
  const dims=await l('#panel').evaluate(node=>{
   const box=node.getBoundingClientRect();
   const hits=Array.from(node.querySelectorAll('button,summary,input:not([type=hidden]),select,textarea')).filter(e=>e.getClientRects().length).map(e=>{
    const {width,height,left,right}=e.getBoundingClientRect();
    return [e.id||e.name||e.textContent.slice(0,16),width,height,left,right]
   });
   return {width:box.width,inner:node.scrollWidth,count:hits.length,
    bad:hits.filter(([,w,h,left,right])=>w<43.98||h<43.98||left<box.left-1||right>box.right+1)}
  });
  await mark('AC002','大字展开 · '+name,dims);
  await check('AC002',name+' 面板未横溢且可见控件均达 44×44',[dims.count>0,dims.inner<=dims.width+1,dims.width<=limit,dims.bad],[true,true,true,[]])
 }
 await fresh('M01');
 await tool();await pick('pref','large').click();
 await sharedSize('工具');await closeAll();
 await l('.tools [data-a=find]').click();await sharedSize('搜索');await closeAll();
 await desk();await sharedSize('我的学院');await closeAll();
 await tool();await audience();await sharedSize('分享预览');await closeAll();
 await tool();await act('verify').click();await pick('svRead','M').click();await sharedSize('查证');await closeAll();
 if(width===320)return;
 // R5、R6 旧版反例。看面板、具体操作和还焦，单独的井号不能证明回到任务。
 const taskHead=async()=>[await l('#panel[open]').count(),await l('#ptitle').textContent()];
 const taskButton=async (label,title,row,id='AC101')=>{
  await check(id,label+' 返回共享任务',await taskHead(),[1,title]);
  const state=await row.evaluate(el=>{
   const b=el.getBoundingClientRect(),d=el.closest('dialog'),r=d.getBoundingClientRect();
   return [document.activeElement===el,b.top>=d.querySelector('.panel-head').getBoundingClientRect().bottom-1,
    b.bottom<=Math.min(innerHeight,r.bottom)+1,b.left>=r.left-1&&b.right<=r.right+1]
  });
  await check(id,label+' 焦点落在原行且控件全可见',state,[true,true,true,true])
 };
 const taskExit=async (label,base,id='AC101')=>{
  await press('Escape');await l('#panel').waitFor({state:'hidden'});
  await check(id,label+' 关闭任务回原触发点与底页',await snapshot(),base)
 };
 await fresh('M01');
 await l('#app [data-a=access]').focus();const r5FieldBase=await snapshot();
 await tool();await act('verify').click();await pick('svRead','M').click();
 await mark('AC002','前·R5-S04 从场次来源进入 M03 后退至原字段',await dialog());
 await button('查看场次来源').click();
 await expectText('AC002','R5-S04 核对打开的原场次','#main',['FG-01','130 秒']);
 await historyBack('M01');await taskButton('R5-S04 场次来源','场次来源',button('查看场次来源'),'AC002');
 await press('Escape');await taskButton('R5-S04 上一层','异议与复核',pick('svRead','M'),'AC002');
 await taskExit('R5-S04 场次来源',r5FieldBase,'AC002');
 await fresh('W01');await tool();await act('verify').click();
 const oldField=button('核对升级后的伤害显示');
 await mark('AC002','前·R5-S04 直接从查证列表比旧显示');
 await oldField.click();await expectText('AC002','R5-S04 独立旧图和现值','#main',['显示修订 1','左侧旧值 · 13 hp','16 hp']);
 await historyBack('W01');await taskButton('R5-S04 查证列表直达','异议与复核',oldField,'AC002');
 await fresh('B01');await button('选择来访队').click();
 const sourceRule=button('查赛制出处');
 await mark('AC002','前·R5-S04 由赛制页直接进入字段，未访问列表');
 await sourceRule.click();await button('查看赛制出处').click();
 await expectText('AC002','R5-S04 核当前系列','#main',['SER-3@1','SET@1']);
 await historyBack('B01');await taskButton('R5-S04 赛制页直达','赛制出处',button('查看赛制出处'),'AC002');
 await press('Escape');
 await check('AC002','R5-S04 一次关闭回原卡，不虚构查证列表',[await l('#panel[open]').count(),await sourceRule.evaluate(el=>el===document.activeElement)],[0,true]);
 await fresh('W01');
 await l('#app [data-a=access]').focus();const r5Base=await snapshot();
 await desk();const r5Report=pick('svContinue','report');
 await mark('AC101','前·R5-S02 从 W01 续读第 03 章报告，再后退至本人原行',await dialog());
 await r5Report.click();await expectText('AC101','R5-S02 先核报告正文','#main',['F303','续投令','6 秒']);
 await historyBack('W01');await taskButton('R5-S02 第 03 章','我的学院',r5Report);
 await taskExit('R5-S02 第 03 章',r5Base);
 const cells=[
 ['M','FG-01','G1',['双汊渡口','1 对 1','Ferry-1'],['双汊渡口','第 03 章','F303'],['两份素材','一场','FG-01','G1']],
 ['W','斥候','G2',['Technology/t1@1','UnitType/u2@1','旧称斥候'],['外路启动窗口','已收藏知识','K3'],['科技原码 t1','单位原码 u2','G2 标准']],
 ['K','时限','G1',['X03.a','25:18'],['题三','已见','只复习'],['外路 84','最迟 25:18','同速 2']],
 ['B','已存方案','G1',['P@1','三局两胜','SET@1'],['首图阿拉伯','计划 P@1','SET@1'],['计划 P@1','三局两胜','三人固定','禁输送']]
 ];
 for(const [m,term,version,matches,saved,proof] of cells){
  await fresh(m+'01');
  const primary=l('nav[aria-label="一级导航"]:visible');
  await check('AC002',m+'01 仅四个一级入口',await primary.locator('a').allTextContents(),['比赛中心','游戏 Wiki','知识图谱','战情室']);
  if(m==='M'){
   await l('#main [name=q]').fill('FG-01');await press('Enter');await pick('mPickRow','1').click()
  }else if(m==='W')await act('wScout').click();
  else if(m==='K')await button('在示例中查').click();
  else await button('本家受压').click();
  for(let op=1;op<=4;op++){
   const label=m+'01 → S0'+op;
   const trigger=op===1?'find':'access',start=l('#app [data-a="'+trigger+'"]');
   await start.focus();
   const prior=await snapshot();
   await mark('AC002','前·'+label,prior);
   await press('Enter');
   if(op===1){
    await l('#panel [name=build]').selectOption(version);
    await l('#term').fill(term);await press('Enter');
    await expectText('AC002',label+' 本域已用条件','#svApplied',[version,term]);
    await expectText('AC002',label+' 结果','#svResults',matches);
    if(m==='W'){
     await l('#panel select[name=kind]').selectOption('科技');await l('#term').press('Enter');
     await check('AC002','明确限定科技才只剩原码 t1',await act('svHit').allTextContents(),['查看 t1'])
    }
   }
   if(op===2){
    await act('desk').click();
    await expectText('AC002',label+' 本人确切位置','#pbody',saved);
    const [entry,expected]={M:['report','续投令早于首轮最后一车被毁 6 秒'],W:['knowledge','K3 · 外路启动窗口'],K:['exercise','不计未见迁移'],B:['plan','按 SER-3@1 和 SET@1 重开首图阿拉伯']}[m];
    await l('#svAt-'+entry+' summary').click();
    await expectText('AC002',label+' 核对位置的具体内容','#svAt-'+entry+' p',[expected]);
    const row=pick('svContinue',entry),prefix='R5-S02 '+label;
    await l('#svNote').fill('本次备注不进历史');
    await row.click();
    const [page,readback]={M:['M06',['F303','6 秒']],W:['K01',['外路启动窗口','25:18']],K:['K04',['题三 · 已见，只复习','149 秒']],B:['B01',['计划 P@1','SER-3@1','SET@1']]}[m];
    await check('AC002',prefix+' 进入对应目标页',[route(),await l('#panel[open]').count()],['#'+page,0]);
    await expectText('AC002',prefix+' 读到目标内容','#main',readback);
    if(m==='K'){
     await original('R5-S02 本人复习','个人 / a-1@1');await act('kReveal').click();
     await expectText('AC002',prefix+' 合法揭晓后返回','#main',['本人原答','162 秒确认'])
    }
    await historyBack(m+'01');await taskButton(prefix,'我的学院',row,'AC002');
    await check('AC002',prefix+' 展开原槽位、不恢复临时私注',[await l('#svAt-'+entry+'[open]').count(),await l('#svNote').inputValue()],[1,'']);
    await expectText('AC002',prefix+' 本人原行','#svAt-'+entry+' p',[expected]);
    await taskExit(prefix,prior,'AC002')
   }
   if(op===3){
    await audience();
    await expectText('AC002',label+' 受众交集','#svPreview',['乙 · 已开放题面','题三','149 秒','未签发'])
   }
   if(op===4){
    await act('verify').click();await pick('svRead',m).last().click();
    await expectText('AC002',label+' 指定字段','#pbody',proof);
    const title=await read('#ptitle'),prefix='R5-S04 '+label;
    const [page,values]={M:['M03',['FG-01','130 秒']],W:['W01',['斥候','先遣']],K:['K02',['25:18','25:12']],B:['M02',['SER-3@1','SET@1']]}[m];
    const jump=button('查看'+title);await jump.click();
    await check('AC002',prefix+' 打开获准原件',[route(),await l('#panel[open]').count()],['#'+page,0]);
    await expectText('AC002',prefix+' 核正文','#main',values);
    await act('back').click();await l('#panel').waitFor({state:'visible'});
    await taskButton(prefix,title,jump,'AC002');
    await expectText('AC002',prefix+' 重新核对字段','#pbody',proof);
    await press('Escape');await taskButton(prefix+' 上一层','异议与复核',pick('svRead',m),'AC002');
    await taskExit(prefix,prior,'AC002')
   }
   await closeAll();
   await check('AC002',label+' 退出还原原工作区、字段、页、焦点和滚动',await snapshot(),prior)
  }
 }

 await fresh('M01');
 await mark('AC002','前·原控件移除，字段仍合法');
 await tool();await act('verify').click();await act('svRead').click();await act('svExpand').click();await act('svBrief').click();
 await check('AC002','改摘要后回到同一字段标题',[await read('#svTitle'),await l('#svTitle:focus').count()],['FG-01 · 双汊渡口 · G1',1]);
 await button('查看场次来源').click();await historyBack('M01');
 await taskButton('R5-S04 摘要','场次来源',button('查看场次来源'),'AC002');
 await expectText('AC002','R5-S04 摘要仍在原字段','#pbody',['FG-01','已改为摘要显示']);
 await mark('AC002','前·撤下列表目标');
 await act('svRemove').click();
 await check('AC002','移除后停在合法列表，不代选其他项目',[await l('#svList:focus').count(),await act('svRead').count(),(await dialog()).includes('没有可查项目')],[1,0,true]);
 await closeAll();
 await fresh('K01');
 await mark('AC102','前·从教学空间选练习修订、受众、只读期限并预览');
 await tool();await audience();
 const preview=()=>read('#svPreview'),submit=()=>l('form[data-a=svView] button').click();
 const change=async(name,value)=>{await l('#panel [name="'+name+'"]').selectOption(value)};
 await check('AC102','可见交集不含题四、私评、原片和未揭信息，预览未签发',(await preview()).replace(/\s+/g,' '),'乙 · 已开放题面 · 19:02:59 题三 甲席独控 149 秒事件后冻结。什么还需核实？打算先处理哪边，什么条件下改主意？ 只读至 19:03:00 前。仅预览，未签发。');
 await change('at','19:03:00');
 await check('AC102','改时刻先撤上次内容',await preview(),'已清除上次预览，请重新查看。');
 await submit();await check('AC102','正点闭止',await preview(),'当前内容不可用');
 await change('at','19:02:59');await change('person','c');await submit();
 await check('AC102','丙不继承',await preview(),'当前内容不可用');
 await change('person','b');await change('end','19:00:00');await submit();
 await check('AC102','起止相等不可预览',await preview(),'截止须晚于开始时间。');
 await change('end','19:02:00');await change('at','19:01:59');await submit();
 await expectText('AC102','本人缩短期限可重查','#svPreview',['题三','19:02:00 前','未签发']);
 const close=()=>l('#panel [aria-label="关闭当前层"]').click();
 await close();await pick('svVisit','a').click();
 await expectText('AC102','预置入口一有权','#pbody',['乙 · 已开放题面','题三']);
 await close();await pick('svRevoke','a').click();await act('svConfirm').click();
 await mark('AC102','撤入口一，试浏览器后退',await dialog());
 await p.goBack();
 await l('#panel').waitFor({state:'hidden'});
 await check('AC102','旧预览和旧入口不回显',await l('#svPreview').count(),0);
 await tool();await act('share').click();await pick('svVisit','a').click();
 await check('AC102','在新授权核验前，旧入口不可读',await dialog(),'当前内容不可用');
 await close();await pick('svVisit','b').click();
 await expectText('AC102','独立入口二仍可核验题三','#pbody',['乙 · 已开放题面','题三']);
 await close();await pick('svRevoke','grant').click();await act('svConfirm').click();
 await pick('svVisit','b').click();
 await check('AC102','再撤整份授权，入口二也关闭',await dialog(),'当前内容不可用');
 await closeAll();await desk();
 await expectText('AC102','本人的原练习保留','#pbody',['题三','X06-AB','已见']);


 await fresh('K05');
 await mark('AC102','前·课堂未揭，仅开放本人进度，退出后核练习');
 await tool();
 await check('AC102','未揭课堂没有分享和查证旁路',[await act('share').count(),await act('verify').count()],[0,0]);
 await closeAll();await act('kQuit').click();await act('kEnd').click();
 await tool();await audience();
 await expectText('AC102','结束原轮后只预览另获准练习','#svPreview',['乙 · 已开放题面','题三','149 秒','未签发']);
 const clean=async(id,label,forbidden)=>{
  const aria=await l('body').ariaSnapshot(),visible=await read('body');
  const actual=[await p.title(),aria,visible].map(text=>forbidden.filter(key=>text.includes(key)));
  await check(id,label+' · 标题、辅助语义和可见面',actual,[[],[],[]])
 };
 const identity=id=>l('#pbody [data-a=svIdentity][data-id="'+id+'"]').click();
 const settingsInModal=()=>l('#panel .panel-head [data-a=access]').click();
 // S02 下级书签离场不复用校验表。两种终态用轮号定位，不能误落同名项目。
 await fresh('W01');await desk();await act('proofBookmark').click();
 await mark('AC101','前·R5-S02 书签复位到齐事件');
 await act('proofRead').click();
 await check('AC101','R5-S02 书签原事件',[route(),await l('#m-event').inputValue(),(await read('#main')).includes('26:22')],['#M04','E08.arrive',true]);
 await historyBack('W01');await taskButton('R5-S02 书签','我的学院',act('proofBookmark'));
 await check('AC101','R5-S02 不复用校验表',await l('#pr-guard').count(),0);
 for(const cls of [false,true]){
  const label='R5-S02 '+(cls?'课堂':'个人')+'终态';
  await fresh(cls?'K05':'K04');await act('kQuit').click();await act('kEnd').click();
  await desk();const row=cls?button('查看课堂第 1 轮'):pick('svOutcome','1');
  await mark('AC101','前·'+label+' 原轮只读');
  await row.click();await expectText('AC101',label+' 读原号','#main',['第 1 轮','本轮已结束','已交回执 0 份']);
  await p.goBack();await taskButton(label,'我的学院',row);
  await p.goForward();await l('#panel').waitFor({state:'hidden'});
  await expectText('AC101',label+' 前进仍为原终态','#main',['本轮已结束','不可续交']);
  await p.goBack();await taskButton(label+' 再退','我的学院',row)
 }
 for(const where of ['guest','blank','expire']){
  const label='R5-S02 续读后 '+where;
  await fresh('W01');await desk();await l('#svNote').fill('绝不恢复这条私注');
  await pick('svContinue','report').click();
  await mark('AC015','前·'+label);
  await expectText('AC015',label+' 旧章可读','#main',['F303','续投令']);
  await tool();
  if(where==='expire')await act('expire').click();else await identity(where);
  await p.goBack();await p.goForward();await p.goBack();
  await clean('AC015',label+' 前后退均无旧本人行和正文',['F303','续投令','我的计划','外路启动窗口','绝不恢复这条私注','教学 W']);
  await check('AC015',label+' 旧面板和私注均清空',[await l('#panel[open]').count(),await l('#pbody').textContent(),await l('#svNote').count()],[0,'',0])
 }
 await fresh('M01');await tool();await act('verify').click();await pick('svRead','M').click();
 await mark('AC002','前·R5-S04 移除原字段后重验返回位置');
 await button('查看场次来源').click();await tool();await act('verify').click();
 await pick('svRead','M').click();await act('svRemove').click();await closeAll();
 await historyBack('M01');
 await check('AC002','R5-S04 字段已移除，返回合法列表且不代选',[await taskHead(),await l('#svList:focus').count(),await act('svRead').count(),(await dialog()).includes('没有可查项目')],[[1,'异议与复核'],1,0,true]);
 await fresh('W01');await tool();await act('verify').click();await pick('svRead','W').click();
 await mark('AC008','前·R5-S04 旧称检索依据跳转，到构建差异撤原文');
 await expectText('AC008','R5-S04 先见有据的旧称','#pbody',['t1','u2','旧称']);
 await button('查看词条原码与构建').click();await button('构建变化').click();
 await button('更名与增删').click();await l('#w-noRename').check();
 await historyBack('W01');await p.goBack();
 await taskButton('R5-S04 旧称撤去','词条原码与构建',button('查看词条原码与构建'),'AC008');
 await check('AC008','R5-S04 同字段重读只余科技，旧细节不恢复',extract(await dialog(),['t1','旧称','u2']),['t1',null,null]);

 // 第二版：同一查询及未应用的草稿跨越断点，可用的背景操作须真实改选。
 await fresh('M04');
 const homeViewport=p.viewportSize();
 const fit=async(w,modalExpected)=>{
  await p.setViewportSize({width:w,height:w<960?844:900});
  await l(modalExpected?'#panel[open]:modal':'#panel[open]:not(:modal)').waitFor();
  await p.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
  const state=await l('#panel').evaluate(node=>({
    modal:node.matches(':modal'),side:node.getBoundingClientRect().left>0,
    width:node.offsetWidth,focus:node.contains(document.activeElement),
    onScreen:node.getBoundingClientRect().right<=innerWidth+1
  }));
  await mark('AC008','重排到 '+w,state);
  await check('AC008','断点 '+w+' 面板状态和焦点',[state.modal,state.onScreen,state.focus],[modalExpected,true,true]);
  await check('AC008','断点 '+w+' 保留生效条件和待提交词',[await read('#svApplied'),await l('#term').inputValue(),await read('#svResults')],[activeQuery,'待提交的词',activeRows]);
  await sharedSize('重排 '+w+' · 搜索',w)
 };
 await p.setViewportSize({width:390,height:844});
 await l('.m-spots button[data-id=F]').click();
 await l('#app [data-a=find]').click();
 await l('#term').fill('FG-01');await press('Enter');
 const activeQuery=await read('#svApplied'),activeRows=await read('#svResults');
 await expectText('AC008','从 M04 查合成比赛条目','#svResults',['双汊渡口','Ferry-1']);
 await l('#term').fill('待提交的词');
 await fit(390,true);await fit(959,true);await fit(960,false);await fit(1440,false);
 await l('.m-spots button[data-id=W]').click();
 await check('AC008','恢复宽屏后背景改选西坡，搜索仍保留',[await l('.m-spots [aria-pressed=true]').getAttribute('data-id'),await read('#svApplied'),await l('#term').inputValue()],['W',activeQuery,'待提交的词']);
 await fit(390,true);
 await l('#term').press('Enter');
 await expectText('AC008','回窄屏明确提交才采用草稿','#svApplied',['待提交的词','无命中','G1']);
 await l('#term').fill('FG-01');await press('Enter');
 await settingsInModal();await identity('guest');
 await p.setViewportSize({width:1440,height:900});await p.goBack();
 await clean('AC015','查找中换人再恢复宽屏不能恢复旧命中',['FG-01','待提交的词','Ferry-1','双汊渡口','教学 W']);
 await check('AC015','切访客后面板已清空',[await l('#panel[open]').count(),await l('#term').count()],[0,0]);
 await p.setViewportSize(homeViewport);


 // 先在合成词录撤旧称，再从另一次检索及字段复核查实际获准子集。
 await fresh('W04');
 await button('更名与增删').click();
 await l('#w-noRename').check();
 await mark('AC008','前·撤更名依据后重查 G2');
 await l('#app [data-a=find]').click();
 await l('#panel [name=build]').selectOption('G2');
 await l('#term').fill('斥候');await press('Enter');
 await check('AC008','撤名后 G2 旧称不能命中先遣，科技保留',await act('svHit').allTextContents(),['查看 t1']);
 await l('#term').fill('先遣');await press('Enter');
 await check('AC008','独立规范名仍能回到 u2',await act('svHit').allTextContents(),['查看 u2']);
 await closeAll();await tool();await act('verify').click();await pick('svRead','W').last().click();
 await check('AC008','查证也不能声称有旧称依据',[(await dialog()).includes('旧称'),(await dialog()).includes('u2'),(await dialog()).includes('t1')],[false,false,true]);
 await closeAll();await l('#w-noRename').uncheck();
 await l('#app [data-a=find]').click();
 await l('#panel [name=build]').selectOption('G2');
 await l('#term').fill('斥候');await press('Enter');
 await check('AC008','补回后明确重查，才可再列两义',await act('svHit').allTextContents(),['查看 t1','查看 u2']);

 for(const [page,action,detail,forbidden] of [
  ['M01','blank','FG-01',['FG-01','Ferry-1','可查字段','正在核对来源','双汊渡口','比赛库 · R-FERRY']],
  ['K01','expire','A 席',['外路','时限','知识图谱','正在核对来源','25:12','25:18','教学 W','教甲']]
 ]){
  await fresh(page);
  await mark('AC015','前·'+page+' 打开依据详情后换域或撤权');
  await tool();await act('verify').click();await pick('svRead',page[0]).last().click();
  await expectText('AC015','前·'+page+' 旧详情可见，核对在途','#pbody',[detail,'正在核对来源']);
  await settingsInModal();
  if(action==='blank')await identity(action);else await act('expire').click();
  await clean('AC015',page+' 先清投影',forbidden);
  await check('AC015',page+' 清弹窗并回合法焦点',[await l('#panel[open]').count(),await l('main h1:focus').count()],[0,1]);
  if(action==='blank'){
   await l('#svLate').filter({hasText:'已丢弃先前空间的迟回'}).waitFor();
   await expectText('AC015','旧域迟回被拒','#main',['已丢弃先前空间的迟回']);
  }else{
   await p.waitForTimeout(1475);
   await check('AC015','过期后停在中性页',await read('main h1'),'当前内容不可用')
  }
  await p.goBack();
  await clean('AC015',page+' 退回与迟到回包',forbidden);
  await press('/');
  if(action==='blank'){
   await check('AC015','试快捷检索，只给中性拒绝',await dialog(),'当前内容不可用');
   await closeAll();
   await tool();await identity('owner');
   await expectText('AC015','另验身份再选材料','#main',['FG-01']);
   await check('AC015','原详情不可自动打开',await l('#panel[open]').count(),0)
  }else{
   await check('AC015','失权时不可用检索或旧入口',[await l('#panel[open]').count(),await act('find').count()],[0,0]);
   await act('restart').click();
   await check('AC015','新选公开样例无旧弹窗',[route(),await l('#panel[open]').count()],['#M04',0])
  }
 }


 await fresh('M06');
 const keyOpen=async loc=>{await loc.focus();await press('Enter')};
 const sentence=pick('mrSentence','F303');
 await mark('AC008','前·从第 03 章本句进入，仅键盘');
 await keyOpen(pick('mrChapter','3'));await keyOpen(sentence);
 await check('AC008','续投原句已选中',[await sentence.getAttribute('aria-pressed'),(await sentence.innerText()).includes('玩家二的续投令早于首轮最后一车被毁 6 秒')],['true',true]);
 await keyOpen(button('在本句旁搜索'));
 const term=l('#term'),applied=()=>read('#svApplied');
 const cdp=await p.context().newCDPSession(p);
 const initial=await applied();
 await cdp.send('Input.imeSetComposition',{text:'续投',selectionStart:2,selectionEnd:2});
 await check('AC008','浏览器输入法组合保持原分类和焦点',[await term.inputValue(),await applied(),await l('#term:focus').count(),route()],['续投',initial,1,'#M06']);
 await press('Enter');
 await check('AC008','组词确认键不查询或跳转',[await applied(),route()],[initial,'#M06']);
 await cdp.send('Input.insertText',{text:'续投'});await cdp.detach();
 await check('AC008','提交词后未主动发查询',await applied(),initial);
 const replaceTerm=async text=>{
  await term.focus();await press('ControlOrMeta+a');await p.keyboard.insertText(text);
  // macOS 的网页输入框也支持 Home / Shift+End。
  if(await term.inputValue()!==text){await press('Home');await press('Shift+End');await p.keyboard.insertText(text)}
  await press('Enter')
 };
 await replaceTerm('续投');
 await expectText('AC008','键盘提交续投命中三条依据','#svResults',['F303','E04.order','E05.destroy']);
 await replaceTerm('无此检索');
 await expectText('AC008','无命中时保留生效条件','#svApplied',['无此检索','无命中','G1','比赛中心']);
 await keyOpen(act('svClear'));
 await expectText('AC008','清空回获准分类','#svApplied',['比赛中心','分类索引','G1']);
 const scope=l('#panel [data-a=svScope][aria-pressed=true]');
 await scope.focus();await press('ArrowDown');await press('Enter');
 await check('AC008','改域清除原命中，原构建不变',[await l('#svResults').count(),await l('#panel [name=build]').inputValue(),await scope.getAttribute('data-id')],[0,'G1','W']);
 await replaceTerm('外圈');await expectText('AC008','跨域查外圈只命中本版规则','#svResults',['外路','outer1','G1']);
 await scope.focus();await press('ArrowUp');await press('Enter');await replaceTerm('Ｅ０４．ＯＲＤＥＲ');
 await expectText('AC008','保留全角原词','#svApplied',['Ｅ０４．ＯＲＤＥＲ']);
 await keyOpen(pick('svHit','E04.order'));
 await check('AC008','查到下令，位置待核不猜地点',[route(),await l('#m-event').inputValue(),await l('.m-spots [aria-pressed=true]').count()],['#M04','E04.order',0]);
 await expectText('AC008','原始下令时刻与原件','.m-index',['24:18','E04.order']);
 await keyOpen(l('#m-sequence summary'));
 await keyOpen(l('#m-sequence [data-a=mPick][data-id="E05.destroy"]'));
 await expectText('AC008','再选末车被毁时刻','.m-index',['24:24','E05.destroy']);
 await check('AC008','文字表、图面和事件选择一致',[await l('#m-event').inputValue(),await l('#m-sequence [aria-pressed=true]').getAttribute('data-id'),await l('.m-spots [aria-pressed=true]').getAttribute('data-id')],['E05.destroy','E05.destroy','G']);
 await historyBack('M06');
 await check('AC008','先还原原词和命中行焦点',[await term.inputValue(),await l('#panel :focus').getAttribute('data-id')],['Ｅ０４．ＯＲＤＥＲ','E04.order']);
 await press('Escape');await l('#panel').waitFor({state:'hidden'});
 await check('AC008','回第 03 章原句而非相同事件的第 02 章',[await sentence.getAttribute('aria-pressed'),await pick('mrChapter','3').getAttribute('aria-pressed'),await l('#main [data-a=find]:focus').count()],['true','true',1]);


 await mark('AC008','前·再查末车，放弃本次句定位');
 await keyOpen(button('在本句旁搜索'));await replaceTerm('E05.destroy');await keyOpen(pick('svHit','E05.destroy'));
 await check('AC008','第二条原证独立到场',[route(),await l('#m-event').inputValue()],['#M04','E05.destroy']);
 await tool();await act('svChapter').click();
 await l('#panel').waitFor({state:'hidden'});await act('back').click();
 await l('#mr-chapter:focus').waitFor();
 await check('AC008','失效仅回第 03 章，不默认选择任何句',[route(),(await read('#mr-chapter')).slice(0,2),await l('[data-a=mrSentence][aria-pressed=true]').count(),await l('#panel[open]').count()],['#M06','03',0,0]);
 await expectText('AC008','提示重选','#main',['原句位置已失效','请在本章重新选择']);
 await tool();await pick('pref','list').click();await closeAll();
 await check('AC008','偏好变更也不带回失效句',[await l('#mr-chapter').count(),await l('[data-a=mrSentence][aria-pressed=true]').count()],[1,0]);
 await keyOpen(sentence);
 await check('AC008','重选后才恢复合法原句',await sentence.getAttribute('aria-pressed'),'true');
// 第二版：身份重验、原轮只读与投屏隔离。每次独立起点内，换人、换空间与重开全在本页，不刷新。
 const noAnswer=()=>l('[data-a=kSubmit],[data-a=kConfirm],[data-a=kReveal]').count();
 const roundText=(label,parts)=>expectText('AC101',label,'#main',parts);
 const privateKeys=['个人 / a-','L@3 / ca-','L@3 / cb-','原答私记','甲房私记','乙房私记','计划 P@1'];
 const switchAndRead=async (where,label,fromDesk=false)=>{
  if(!fromDesk)await desk();
  await mark('AC101','前·'+label+' 同窗重验，离开前看终态',await dialog());
  await identity(where);
  await p.goBack();
  await clean('AC101',label+' 新域的历史不能带出旧答',privateKeys);
  await desk();
  await expectText('AC101',label+' 其他身份或空间无本人历史','#pbody',['暂无本人记录']);
  await identity('owner');await desk()
 };
 async function original(reason,receipt,option=1){
  const form=l('form[data-a=kSubmit]');
  for(const value of ['A140','B146','A','B'])await form.locator('input[value="'+value+'"]').check();
  await form.locator('[name=choice]').selectOption({index:option});
  for(const [key,value] of Object.entries({reason,check:'先检查 B，再找 A 的确认时间',defer:'延后分支任务',exit:'未能确认则停止加码',confidence:'81'})){
   await form.locator('[name='+key+']').fill(value)
  }
  await form.locator('[type=submit]').click();
  await expectText('AC101',reason+' 提交前核本人内容','#pbody',[reason,'信心 81%']);
  await act('kConfirm').click();
  await expectText('AC101',reason+' 首次锁答的确切回执','#main',[receipt,'等待揭晓']);
  await check('AC101',reason+' 锁后移除表单',await form.count(),0)
 };
 const classroom=async (first,round,label='')=>{
  const room=first==='甲'?'a':'b',receipt='L@3 / c'+room+'-'+round+'@1';
  await pick('kRole',room).click();
  await tool();await check('AC101',label+first+'房只见阅读偏好，关闭个人入口',[await act('desk').count(),await act('share').count(),await act('verify').count(),await act('svIdentity').count(),await act('pref').count()],[0,0,0,0,4]);
  await closeAll();
  await original(label+first+'房私记'+round,receipt,room==='a'?1:2);
  await pick('kRole','host').click()
 };
 const continueOriginal=()=>pick('svContinue','exercise').click();
 // R04 · 每个反例只在最前冷开一次。旧答、撤权、换域与终结都在本页完成。
 const r04After=['152 秒','159 秒下令','162 秒','本人原答 · 已锁定','回看双线教材','查下令与完成的反例','联合未达标','原答私记','甲房私记','乙房私记'];
 const r04NoLinks=async label=>{
  const actions=['share','verify','svContinue','svOutcome','svAudience','svView','svVisit','svRead','svHit'];
  await check('AC102','R04 '+label+' · 无共享、查证、旧答或普通索引',await l(actions.map(a=>'[data-a='+a+']').join(',')).count(),0)
 };
 const r04CheckRound=async(label,page,progress,visible)=>{
  await check('AC101','R04 '+label+' · 留在原课次',route(),'#'+page);
  await roundText('R04 '+label+' · 未解除同源限制',visible);
  await clean('AC101','R04 '+label+' · 不含讲评和旧答',r04After);
  await tool();await r04NoLinks(label+' 设置');
  await act('desk').click();
  await expectText('AC101','R04 '+label+' · S02 只有本轮进度','#pbody',[progress,'未揭晓前，其他学习记录暂不可读']);
  await r04NoLinks(label+' S02');await closeAll();
  await press('/');
  await l('#term').fill('149');await press('Enter');
  await expectText('AC101','R04 '+label+' · S01 可查冻结前一项','#pbody',['149 秒 · 镜头中心首次进入 B 区']);
  for(const hidden of ['152','162','渡口']){
   await l('#term').fill(hidden);await press('Enter');
   await check('AC101','R04 '+label+' · S01 查 '+hidden+' 无越界项且无总数',(await read('#pbody section')).replace(/\s+/g,' '),'仅搜本轮题面 · 甲席至 149 秒 本轮题面没有命中，请清空或换词。')
  }
  await r04NoLinks(label+' S01');await closeAll()
 };
 const r04Off=async (label,account,next)=>{
  await expectText('AC101','R04 '+label+' · 切换后确认当前授权域','.context',[account]);
  await clean('AC101','R04 '+label+' · 不接收原题及回执',[...r04After,'个人 / a-','课堂 L@3','公开个人 / p-','X06-AB']);
  await press('/');
  await check('AC101','R04 '+label+' · 斜线检索中性拒绝',[await dialog(),await l('#term').count()],['当前内容不可用',0]);
  await closeAll();
  await tool();await r04NoLinks(label+' 异域设置');await act('desk').click();
  await expectText('AC101','R04 '+label+' · S02 仅可重验','#pbody',['本空间暂无本人记录',account]);
  await r04NoLinks(label+' 异域 S02');
  await identity(next)
 };
 const r04Expire=async (label,viaBlank=false)=>{
  await mark('AC101','前·R04 '+label+' 由 S01 进入设置撤销访问');
  await press('/');await l('#term').fill('146');await press('Enter');
  await settingsInModal();await act('expire').click();
  await check('AC101','R04 '+label+' · 撤权清题面与旧搜索',[await read('main h1'),await l('#panel[open]').count(),await l('#term').count()],['当前内容不可用',0,0]);
  await act('restart').click();await p.goBack();
  await r04Off(label+' 访客','访客乙 · 公开',viaBlank?'blank':'owner');
  if(viaBlank){
   await r04Off(label+' 空白','访客乙 · 空白','demo');
   await r04Off(label+' 重入公开','访客乙 · 公开','owner')
  }
 };
 const r04Open=async label=>{
  await tool();await audience();
  await check('AC102','R04 '+label+' · S03 恢复仅题面分享',(await preview()).replace(/\s+/g,' '),'乙 · 已开放题面 · 19:02:59 题三 甲席独控 149 秒事件后冻结。什么还需核实？打算先处理哪边，什么条件下改主意？ 只读至 19:03:00 前。仅预览，未签发。');
  await closeAll();await tool();await act('verify').click();await pick('svRead','K').click();
  await expectText('AC102','R04 '+label+' · S04 可按权查证','#pbody',['时限的适用范围','外路 84','25:18']);
  await closeAll();await press('/');await l('#panel [name=build]').selectOption('G1');await l('#term').fill('时限');await press('Enter');
  await expectText('AC101','R04 '+label+' · S01 恢复普通检索','#svResults',['时限问题','X03.a','25:18']);await closeAll()
 };
 const r04Result=['152 秒脱险 · 提前 3 秒','162 秒确认 · 晚 2 秒'];
 const r04Lock=async who=>original('R04 原答私记'+who,'个人 / a-1@1');
 for(const [first,prior] of [['甲',false],['乙',true]]){
  const label=first+'先交 · '+(prior?'旧个人讲评':'无旧个人答');
  await fresh(prior?'K04':'K05');
  if(prior){
   await r04Lock(label);await act('kReveal').click();
   await roundText('R04 '+label+' · 讲评原值',[...r04Result,'原答私记'+label]);
   await pick('kNav','K05').click()
  }
  await classroom(first,1,'R04 ');await r04Expire(label,prior);
  await r04CheckRound(label,'K05','已交回执 1 份',['课堂 L@3 · 第 1 轮','原答 1/2 份','等待提交']);
  await act('kReveal').click();await expectText('AC101','R04 '+label+' · 单房不能统一揭晓','#pbody',['不得提前揭晓']);await closeAll();
  if(prior){
   await classroom('甲',1,'R04 ');await act('kReveal').click();await act('kPublish').click();
   await roundText('R04 '+label+' · 两房齐后才统一揭晓',['原答 2/2 份','本轮已统一揭晓',...r04Result])
  }else{
   await act('kQuit').click();await act('kEnd').click();
   await roundText('R04 '+label+' · 主持放弃后旧轮不揭晓',['本轮已结束','已交回执 1 份','不可续交或揭晓'])
  }
  await r04Open(label);await desk();await continueOriginal();
  if(!prior){
   await roundText('R04 '+label+' · 结束后另起个人首答',['个人练习 · 第 1 轮','你的方案']);
   await r04Lock(label);await act('kReveal').click()
  }
  await roundText('R04 '+label+' · S02 本人原答及合法讲评',['个人 / a-1@1','原答私记'+label,...r04Result])
 }
 for(const prior of [false,true]){
  const label='个人先锁 · '+(prior?'旧课堂讲评':'无旧课堂答');
  await fresh(prior?'K05':'K04');
  if(prior){
   await classroom('乙',1,'R04 ');await classroom('甲',1,'R04 ');await act('kReveal').click();await act('kPublish').click();
   await roundText('R04 '+label+' · 先核已揭课堂',[...r04Result,'本轮已统一揭晓']);
   await desk();await continueOriginal()
  }
  await r04Lock(label);await r04Expire(label,!prior);
  await r04CheckRound(label,'K04','本人已锁答',['个人练习 · 第 1 轮','个人 / a-1@1','等待揭晓']);
  await check('AC101','R04 '+label+' · 不能重复作答或改为放弃',[await act('kSubmit').count(),await act('kQuit').count()],[0,0]);
  await act('kReveal').click();
  await roundText('R04 '+label+' · 本人合法揭晓',[...r04Result,'原答私记'+label]);
  await r04Open(label);
  await pick('kNav','K05').click();
  if(prior){
   await roundText('R04 '+label+' · 恢复既有课堂讲评',['课堂 L@3 · 第 1 轮','本轮已统一揭晓',...r04Result])
  }else{
   await roundText('R04 '+label+' · 可以另开新课堂',['课堂 L@3 · 第 1 轮','原答 0/2 份']);
   await clean('AC101','R04 '+label+' · 原个人揭晓不能带入新课堂',r04After)
  }
 }
 // 同一账号在公开空间开题，重验教学空间后，S02 也不能显示同源旧讲评。
 await fresh('K04');await r04Lock('教学域');await act('kReveal').click();
 await roundText('R04 教学域已揭晓',[...r04Result,'原答私记教学域']);
 await desk();await identity('blank');await identityFromMain();await pick('kNav','K04').click();
 await original('R04 原答私记公开域','公开个人 / p-1@1');
 await r04Expire('教甲公开待揭');
 await r04Off('教学空间不可取旧讲评','教甲 · 教学 W','blank');
 await r04Off('空工作区不借号','教甲 · 空白','demo');
 await r04CheckRound('原公开题重验','K04','本人已锁答',['公开个人练习 · 第 1 轮','公开个人 / p-1@1','等待揭晓']);
 await act('kReveal').click();await roundText('R04 公开域揭晓后核公开答',[...r04Result,'原答私记公开域']);
 await desk();await identity('owner');await desk();await continueOriginal();
 await roundText('R04 结束后恢复教学域旧原答',['个人 / a-1@1','原答私记教学域',...r04Result]);
 await clean('AC101','R04 教学域旧答没有混入公开答',['公开个人 / p-1@1','原答私记公开域']);

 // 访客乙自己也是交卷者。失权后公开示例不得代选该身份或恢复旧回执。
 await fresh('K01');await desk();await identity('guest');await identityFromMain();
 await pick('kNav','K04').click();await original('R04 原答私记访客','公开个人 / p-1@1');
 await mark('AC101','前·R04 访客本人的公开答卷尚未揭晓');
 await tool();await act('expire').click();await act('restart').click();
 await tool();
 await check('AC101','R04 匿名设置只列两种显式重验',await l('#pbody [data-a=svIdentity]').allTextContents(),['切回教甲','重验访客乙公开许可']);
 await closeAll();await r04Off('匿名','匿名 · 公开','guestPublic');
 await r04CheckRound('访客本人重验','K04','本人已锁答',['公开个人练习 · 第 1 轮','公开个人 / p-1@1','等待揭晓']);
 await act('kReveal').click();await roundText('R04 访客本人可取回原答及合法结果',['原答私记访客',...r04Result]);
 await tool();await act('expire').click();await act('restart').click();
 await desk();await expectText('AC101','R04 已揭晓后匿名 S02 仍无旧答','#pbody',['匿名 · 公开','本空间暂无本人记录']);
 await clean('AC101','R04 已揭晓后仍不能自动回到旧讲评',[...r04After,'公开个人 / p-1@1']);
 await identity('owner');await desk();await continueOriginal();
 await roundText('R04 从匿名另选教甲后为本人第 1 轮',['个人练习 · 第 1 轮','你的方案']);
 await clean('AC101','R04 教甲首答前不读访客旧答',[...r04After,'公开个人 / p-1@1']);

 await fresh('M01');await pick('mPickRow','1').click();
 await mark('AC102','前·R03 已选 FG-01，撤共享入口一后继续选局',await read('.st-picked'));
 await tool();await act('share').click();await pick('svRevoke','a').click();await act('svConfirm').click();
 await pick('svVisit','a').click();
 await check('AC102','R03 已撤入口不再开放',await dialog(),'当前内容不可用');
 await closeAll();await pick('mPickRow','3').click();
 await expectText('AC102','R03 原选项保留，新列表可继续勾选','.st-picked',['已选 2 局','FG-01、FG-03']);

 await fresh('W01');await desk();await continueOriginal();
 await mark('AC101','前·个人第 1 轮未交，主动放弃');
 await act('kQuit').click();await act('kEnd').click();
 for(const where of ['guest','blank']){
  await switchAndRead(where,'个人弃答 · '+where);
  await expectText('AC101','切回教甲后保留个人终态','#pbody',['个人练习 · 第 1 轮 · 本轮已结束 · 已交回执 0 份']);
  await check('AC101','仅可查看原轮，不能重新续交',await pick('svContinue','exercise').count(),0);
  await pick('svOutcome','1').click();
  await roundText('按原号重验',['本轮已结束','已交回执 0 份','不可续交']);
  await check('AC101','旧练习没有重写入口',await noAnswer(),0)
 }
 await act('kAgain').click();await roundText('显式另开新轮',['第 2 轮','合成复习']);
 await original('原答私记2','个人 / a-2@1',2);await act('kReveal').click();
 await switchAndRead('guest','另开后仍隔离第一轮');
 await pick('svOutcome','1').click();await roundText('原轮仍终止',['第 1 轮','本轮已结束','已交回执 0 份']);
 await check('AC101','不能借新轮改原答',await noAnswer(),0);
 await desk();await pick('svOutcome','2').click();
 await roundText('新轮原答有独立号',['原答私记2','个人 / a-2@1']);

 await fresh('W01');await desk();await continueOriginal();
 await original('原答私记1','个人 / a-1@1');
 await act('kReveal').click();
 await roundText('本人首轮已见',['原答私记1','162 秒确认 · 晚 2 秒']);
 await pick('kEvidence','gap').click();
 for(const where of ['blank','guest']){
  await switchAndRead(where,'已揭后撤证 · '+where);
  await expectText('AC101','已揭的一轮可读，不可再交','#pbody',['个人练习 · 第 1 轮 · 已完成讲评','已交回执 1 份']);
  await continueOriginal();
  await roundText('重开仍是原答，撤证没有自动补齐',['原答私记1','个人 / a-1@1','确认待核','152 秒脱险 · 提前 3 秒']);
  await check('AC101','第 1 轮不能改写或自动恢复 A 反馈',[await noAnswer(),(await read('#main')).includes('162 秒确认')],[0,false])
 }
 await pick('kEvidence','restore').click();
 await roundText('补证复验才恢复 A 反馈',['162 秒确认 · 晚 2 秒','原答私记1']);
 await pick('kNav','K05').click();
 await classroom('甲',1);await classroom('乙',1);
 await act('kReveal').click();await act('kPublish').click();
 await pick('kRole','screen').click();
 const neverShow=[...privateKeys,'教甲','教学 W','个人练习','继续复习','我的计划','我的学院','查试算进度'];
 await clean('AC101','投屏只读公共内容',neverShow);
 await roundText('投屏核公开讲解',['课堂投屏 · 公共内容','162 秒确认 · 晚 2 秒','152 秒脱险 · 提前 3 秒']);
 await tool();
 await check('AC101','投屏设置不含个人、查证、共享或身份切换',[await act('desk').count(),await act('share').count(),await act('verify').count(),await act('svIdentity').count(),await act('pref').count()],[0,0,0,0,4]);
 await clean('AC101','设置与语义树均不含私答',neverShow);
 await closeAll();await press('/');
 await check('AC101','投屏不能快捷打开检索',await l('#term').count(),0);
 await p.goBack();await p.goBack();
 await clean('AC101','投屏连退不召回本人记录和原席',neverShow);
 await roundText('保留投屏的合成讲评',['课堂投屏 · 公共内容','162 秒确认 · 晚 2 秒']);
 await button('退出投屏').click();
 await desk();await continueOriginal();
 await roundText('退出公共投屏后本人账户单独核原件',['原答私记1','个人 / a-1@1']);
 for(const [first,other] of [['甲','乙'],['乙','甲']]){
  await fresh('K05');
  await mark('AC101','前·课堂第 1 轮 '+first+' 房先交后主持人放弃');
  await classroom(first,1);
  await act('kQuit').click();await act('kEnd').click();
  for(const where of ['guest','blank']){
   await switchAndRead(where,first+'房交后主持放弃 · '+where);
   await expectText('AC101','课堂原轮结束 1 份','#pbody',['课堂 L@3 · 第 1 轮 · 已结束 · 已交回执 1 份']);
   await button('查看课堂第 1 轮').click();
   await roundText('回原轮仅保留终态',['已交回执 1 份','不可续交或揭晓']);
   await check('AC101','弃课后不可重写、重复揭晓或切原席',[await noAnswer(),await act('kRole').count()],[0,0]);
  }
  await act('kAgain').click();
  await roundText('原回执不抵扣新轮待交',['第 2 轮','原答 0/2 份']);
  await classroom(other,2);await classroom(first,2);
  await act('kReveal').click();await act('kPublish').click();
  await roundText('第二轮独立揭晓',['第 2 轮','本轮已统一揭晓']);
  await switchAndRead('guest','第 2 轮揭晓后再查第 1 轮');
  await button('查看课堂第 1 轮').click();
  await roundText('新轮不改变原轮',['第 1 轮','本轮已结束','已交回执 1 份']);
  await check('AC101','未复用新轮成绩',await noAnswer(),0)
 }

 for(const [id,page,values] of [['report','M06',['F303','续投令','6 秒']],['knowledge','K01',['外路启动窗口','25:18']],['exercise','K04',['题三 · 已见，只复习','149 秒','个人练习']],['plan','B01',['计划 P@1','SER-3@1','SET@1','首图阿拉伯']]]){
  await fresh('W01');
  await l('#app [data-a=access]').focus();const start=await snapshot();
  await desk();await mark('AC101','前·从本人列表重开 '+id,await dialog());
  await pick('svContinue',id).click();
  await check('AC101','指定项目进入对应模块',route(),'#'+page);
  await expectText('AC101','实际定位 '+id,'#main',values);
  if(id==='report')await check('AC101','精确续读',[await sentence.getAttribute('aria-pressed'),await pick('mrChapter','3').getAttribute('aria-pressed')],['true','true']);
  if(id==='exercise'){
   await tool();await act('desk').click();
   await expectText('AC101','个人复习待锁，仅本人进度','#pbody',['个人练习','未交','未揭晓']);
   await closeAll();await act('kQuit').click();await act('kEnd').click();
   await desk();await expectText('AC101','放弃后仅终态和回执数','#pbody',['本轮已结束','已交回执 0 份']);
   await check('AC101','旧轮不能续答',await pick('svContinue','exercise').count(),0);
   await closeAll();await historyBack('W01');
   await check('AC101','R5-S02 原练习已放弃，退到学习记录标题',[await taskHead(),await l('#svLearning:focus').count(),await pick('svContinue','exercise').count(),await read('#toast')],[[1,'我的学院'],1,0,'原位置已变化，请在当前列表重新选择。']);
   await expectText('AC101','R5-S02 重取终态不还原旧题','#pbody',['本轮已结束','已交回执 0 份']);
   await taskExit('R5-S02 练习放弃',start)
  }else{
   await historyBack('W01');
   await taskButton('R5-S02 W01 续读 '+id,'我的学院',pick('svContinue',id));
   await taskExit('R5-S02 W01 续读 '+id,start);
   await check('AC101','重开后可退回原模块',route(),'#W01')
  }
 }
 for(const action of ['guest','blank']){
  await fresh('B01');
  await desk();await pick('svContinue','plan').click();
  const modified=l('[data-a=bSet][data-key=side][data-id=left]');
  await modified.click();
  await check('AC101','前·未存方案已试改',await modified.getAttribute('aria-pressed'),'true');
  await desk();await l('#svNote').fill('暂记左线压力');
  await mark('AC101','前·'+action+' 清理临时私注与未存试算',await l('#svNote').inputValue());
  await identity(action);
  await p.goBack();await desk();
  const noPrivate=['P@1','SET@1','首图阿拉伯','外路启动窗口','个人练习','暂记左线压力','F303','左路没替代'];
  await clean('AC101',action+' 回退无旧域',noPrivate);
  await expectText('AC101',action+' 新域未导入记录','#pbody',['暂无本人记录']);
  await check('AC101','旧备注与试算控件不再存在',[await modified.count(),await l('#svNote').count()],[0,0]);
  await identity('owner');await desk();
  await check('AC101','重验后不能自动恢复私注',await l('#svNote').inputValue(),'');
  await pick('svContinue','plan').click();
  await check('AC101','重开本人独立计划，未存试改消失',await modified.getAttribute('aria-pressed'),'false')
 }


 for(const empty of [false,true]){
  for(const [m] of cells){
   const page=m+'01',label=(empty?'空工作区':'无历史')+' · '+page;
   await fresh(page);
   await mark('AC001','前·'+label,await snapshot());
   await check('AC001',label+' 冷开未带来处',[route(),await act('back').count(),await act('origin').count()],['#'+page,0,0]);
   if(empty){
    await tool();await identity('blank');await desk();
    await clean('AC001',label+' 清除最近任务',['FG-01','SER-3','X06-AB','F303','外路启动窗口']);
    await expectText('AC001','空空间无私人最近项','#pbody',['暂无本人记录']);
    await closeAll();await identityFromMain();
    await check('AC001','另取公开示例返回原入口',route(),'#'+page)
   }
   await expectText('AC001',label+' 声明合成','#app .mast',['合成演示']);
   if(m==='M'){
    await button('打开概览').click();
    await expectText('AC001',label+' 合法场次原值','#main',['130 秒','09:40','09:00'])
   }else if(m==='W'){
    await act('wOuter').click();await pick('wOpen','outer1').click();
    await expectText('AC001',label+' 独立查外圈','#main',['84 距离单位','42 秒'])
   }else if(m==='K'){
    await button('在示例中查').click();await button('试算补侦').first().click();
    await expectText('AC001',label+' 从提问定位条件','#main',['25:18','25:12'])
   }else{
    await act('bsManual').click();
    await expectText('AC001',label+' 无录像手建','#main',['独立单挑','100 木','9 / 10']);
    await act('bsTry').click();
    await expectText('AC001',label+' 由手建局面算约束','#main',['缺 10 木','人口缺 1','槽位重叠 1 秒'])
   }
  }
 }
 async function identityFromMain(){await l('#main [data-a=svIdentity][data-id=demo]').click()}

 // 第八版 R5。保持旧检查顺序，新增同次触发、到站、退回及关闭的联合检查。
 const c8Rows={
  report:['续读报告','M06',['F303','6 秒'],'第 03 章 F303'],
  knowledge:['继续读外路启动窗口','K01',['外路启动窗口','25:18'],'K3 · 外路启动窗口'],
  exercise:['继续复习','K04',['题三 · 已见，只复习','149 秒'],'本人的 X06-AB · 题三'],
  plan:['重开赛前计划','B01',['P@1','SER-3@1','SET@1'],'赛前计划 P@1'],
  branch:['重开渡口分支','B01',['预置版 1','25:22','西坡 2 倍'],'个人分支 west@3']
 };
 const c8Button=id=>pick('svContinue',id);
 const c8Opened=()=>l('#panel details[id^=svAt-][open]').evaluateAll(nodes=>nodes.map(el=>el.id.slice(5)).sort());
 const c8Paint=()=>p.evaluate(async()=>{
  await document.fonts.ready;
  await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve())))
 });
 const c8Measure=el=>{
  const box=e=>e.getBoundingClientRect(),m=el.closest('dialog'),row=el.closest('.sv-row'),details=row.querySelector('details');
  const b=box(el),r=box(row),d=box(m),v=window.visualViewport;
  const top=Math.max(box(m.querySelector('.panel-head')).bottom,d.top+m.clientTop,v.offsetTop),
    bottom=Math.min(d.top+m.clientTop+m.clientHeight,v.offsetTop+v.height),
    left=Math.max(d.left+m.clientLeft,v.offsetLeft),right=Math.min(d.left+m.clientLeft+m.clientWidth,v.offsetLeft+v.width);
  const fits=(rect,pad=0)=>rect.top-pad>=top&&rect.bottom+pad<=bottom&&rect.left-pad>=left&&rect.right+pad<=right;
  const style=getComputedStyle(el),outline=parseFloat(style.outlineWidth),gap=outline+parseFloat(style.outlineOffset);
  const hit=(x,y)=>document.elementFromPoint(x,y);
  const text=details.querySelector('p');
  return {
   location:[row.dataset.slot,details.id,el.innerText],open:details.open,
   readable:text.checkVisibility({visibilityProperty:true,opacityProperty:true}),text:text.innerText,
   active:el===document.activeElement,hit:hit((b.left+b.right)/2,(b.top+b.bottom)/2)?.closest('button')===el,
   bounds:[b.left,b.top,b.right,b.bottom],port:[left,top,right,bottom],ring:gap,
   shown:fits(b)&&outline>0&&style.outlineStyle!=='none'&&!['transparent','rgba(0, 0, 0, 0)'].includes(style.outlineColor)&&fits(b,gap),
   whole:r.height<=bottom-top?fits(r):fits(box(row.querySelector('strong'))),
   note:m.querySelector('#svNote').value
  }
 };
 const c8Return=async(tag,id,opened,prior)=>{
  await p.goBack();await l('#panel[open]').waitFor();await c8Paint();
  const item=await c8Button(id).evaluate(c8Measure);
  const expected=[...new Set([...opened,id])].sort();
  await mark('AC101',tag+' · 本趟原行、滚区及焦点环',item);
  const [action,,,content]=c8Rows[id];
  await check('AC101',tag+' · 详情并集、焦点和底页同次成立',[
   await taskHead(),item.location,item.open,item.readable,item.text.includes(content),await c8Opened(),
   item.active,item.hit,item.shown,item.whole,item.note,route(),await read('#main h1'),
   (await dialog()).includes('教甲 · 教学 W')
  ],[[1,'我的学院'],[id,'svAt-'+id,action],true,true,true,expected,true,true,true,true,'',prior.route,prior.head,true])
 };
 const c8Trip=async(tag,id,opened,prior,keyboard)=>{
  await l('#svNote').fill('第八版短记');
  const [action,page,parts]=c8Rows[id],row=c8Button(id);
  await check('AC101',tag+' · 出发前原行与已开项',[await row.innerText(),await c8Opened(),await l('#svNote').inputValue()],[action,opened,'第八版短记']);
  if(keyboard)await row.press('Enter');else await row.click();
  await check('AC101',tag+' · 核目标与资料值',[route(),extract(await read('#main'),parts),await l('#svNote').count()],['#'+page,parts,0]);
  if(id==='exercise'){
   await original(tag+' 独立复习','个人 / a-1@1');
   await p.goBack();await l('#panel[open]').waitFor();
   await check('AC101',tag+' · 锁后未揭不能返回本人层',[await act('svContinue').count(),await act('abandon').count(),await l('#svNote').count()],[0,0,0]);
   await closeAll();await act('kReveal').click();
   await roundText(tag+' · 揭晓后仍见本人原答',['本人原答','独立复习','162 秒确认'])
  }
  if(id==='branch'){
   await button('重开渡口预存分支').click();
   await check('AC101',tag+' · 原支原时刻',[route(),await l('#b-time').inputValue()],['#B02','25:22']);
   await historyBack('B01');
   await check('AC101',tag+' · 先到本人的 B01 入口',[await l('#panel[open]').count(),await l(':focus').innerText()],[0,'重开渡口预存分支'])
  }
  await c8Return(tag,id,opened,prior)
 };
 for(const [base,id,other] of [
  ['W04','report','knowledge'],['B01','report',null],['M04','branch','plan'],
  ['K01','exercise','report'],['M01','knowledge','plan'],['M06','plan','branch']
 ]){
  const tag='C8 R5 '+base+' → '+id;
  await fresh(base);await l('#app [data-a=access]').focus();
  const prior=await snapshot();
  await mark('AC101','前·'+tag,prior);
  await desk();if(other)await l('#svAt-'+other+' summary').click();
  const start=other?[other]:[];
  await c8Trip(tag,id,start,prior,id==='report');
  if(base==='W04'){
   await p.goForward();await l('#panel').waitFor({state:'hidden'});
   await expectText('AC101',tag+' · 前进仍在原句','#main',['F303','6 秒']);
   await c8Return(tag+' 二次后退',id,start,prior);
   await c8Trip(tag+' 改点分支','branch',['knowledge','report'],prior,false)
  }
  await taskExit(tag,prior)
 }
 await fresh('W01');await desk();
 await check('AC101','C8 R5 未出站前无强制展开',await c8Opened(),[]);
 await press('Escape');await l('#panel').waitFor({state:'hidden'});
 await check('AC101','C8 R5 未出站时一步关层',await l('#app [data-a=access]:focus').count(),1);
 await desk();await identity('blank');await desk();
 await expectText('AC001','C8 R5 同人空白空间清单为空','#pbody',['暂无本人记录','教甲 · 空白']);
 await check('AC001','C8 R5 空清单没有动作或旧展开',[await c8Opened(),await act('svContinue').count(),await l('#svNote').count()],[[],0,0]);
 // 第九版 R7。以原字级核每一行的字框，不能只看按钮或展开状态。
 const c9Title={report:'双汊渡口 · 第 03 章',knowledge:'外路启动窗口',exercise:'双线任务 · 题三',plan:'来访队 · 首图阿拉伯',branch:'渡口回援 · 预置分支'};
 const c9View=async(w,h)=>{await p.setViewportSize({width:w,height:h});await c8Paint()};
 const c9Measure=el=>{
  const panel=el.closest('dialog'),head=panel.querySelector('.panel-head'),row=el.closest('.sv-row');
  const title=row.querySelector('strong'),d=row.querySelector('details'),text=d.querySelector('p'),v=visualViewport;
  const outer=panel.getBoundingClientRect(),button=el.getBoundingClientRect(),box=row.getBoundingClientRect();
  const l=Math.max(outer.left+panel.clientLeft,v.offsetLeft,0),t=Math.max(outer.top+panel.clientTop,head.getBoundingClientRect().bottom,v.offsetTop,0);
  const r=Math.min(outer.left+panel.clientLeft+panel.clientWidth,v.offsetLeft+v.width,innerWidth);
  const b=Math.min(outer.top+panel.clientTop+panel.clientHeight,v.offsetTop+v.height,innerHeight);
  const fits=(rect,gap=0)=>rect.top-gap>=t&&rect.bottom+gap<=b&&rect.left-gap>=l&&rect.right+gap<=r;
  const hit=(rect,node)=>[rect.top+1,(rect.top+rect.bottom)/2,rect.bottom-1].every(y=>
   [rect.left+1,(rect.left+rect.right)/2,rect.right-1].every(x=>node.contains(document.elementFromPoint(x,y))));
  const rect=z=>[z.left,z.top,z.right,z.bottom];
  const lines=node=>{
   const range=document.createRange();range.selectNodeContents(node);
   return [...range.getClientRects()].filter(line=>line.width>0&&line.height>0)
  };
  const ink=lines(title),body=lines(text),style=getComputedStyle(el);
  const ring=parseFloat(style.outlineOffset)+parseFloat(style.outlineWidth);
  const edge=[0,1].every(i=>{
   const x=(button.left+button.right)/2,y=(button.top+button.bottom)/2;
   // 焦点环在按钮的边框之外，左侧会落在本层的留白。该点只允许命中按钮或其所在面板内的直属祖先。
   const side=node=>panel.contains(node)&&node.contains(el)&&!head.contains(node);
   return side(document.elementFromPoint(x,i?button.top-ring+1:button.bottom+ring-1))&&
    side(document.elementFromPoint(i?button.left-ring+1:button.right+ring-1,y))
  });
  return {
   view:[innerWidth,innerHeight],port:[l,t,r,b],headline:ink.map(rect),button:rect(button),row:rect(box),details:body.map(rect),
   header:getComputedStyle(head).position,scroll:panel.scrollTop,
   visible:body.map((line,i)=>fits(line)&&hit(line,text)?i:-1).filter(i=>i>=0),
   facts:[row.dataset.slot,d.id,title.innerText,el.innerText,getComputedStyle(title).fontSize,el===document.activeElement,
    title.checkVisibility({visibilityProperty:true,opacityProperty:true})&&ink.length>0&&ink.every(line=>fits(line)&&hit(line,title)),
    button.width>=44&&button.height>=44&&fits(button,ring)&&el.contains(document.elementFromPoint((button.left+button.right)/2,(button.top+button.bottom)/2)),
    ring,edge&&style.outlineStyle!=='none'&&parseFloat(style.outlineWidth)>0&&!['transparent','rgba(0, 0, 0, 0)'].includes(style.outlineColor),
    box.height>b-t||fits(box),panel.scrollWidth<=panel.clientWidth,d.open,body.length>0&&text.checkVisibility({visibilityProperty:true,opacityProperty:true}),
    document.getElementById('svNote').value,panel.classList.contains('docked')],
   text:text.innerText
  }
 };
 const c9Read=async(tag,id,state)=>{
  const button=c8Button(id),summary=l('#svAt-'+id+' summary');
  await press('Tab');await c8Paint();
  const key=await summary.evaluate(e=>e===document.activeElement&&e.contains(document.elementFromPoint(
   e.getBoundingClientRect().left+8,e.getBoundingClientRect().top+8)));
  await check('AC101',tag+' · 键盘按视觉顺序到详情标题',key,true);
  const observed=new Set();
  const samples=[];
  const [x,y,right,bottom]=state.port;
  // 离线 Chrome 在切到短窗后下半部可能不送达滚轮。用滚区内上方的实点，仍须验证真位移。
  await p.mouse.move((x+right)/2,y+(bottom-y)*.4);
  for(let n=0;n<12;n++){
   const after=await button.evaluate(c9Measure);
   for(const line of after.visible)observed.add(line);
   samples.push([after.scroll,after.visible]);
   if(n>0&&observed.size===state.details.length)break;
   await p.mouse.wheel(0,65);
   await p.waitForFunction(before=>document.getElementById('panel').scrollTop>before,after.scroll);
   await c8Paint()
  }
  await mark('AC101',tag+' · 滚读可见字行序号',samples);
  await check('AC101',tag+' · 详情从首行到末行均完整命中过，未被旧动作抢焦',
   [[...observed].sort((a,b)=>a-b),await summary.evaluate(e=>e===document.activeElement),await read('#svAt-'+id+' p'),samples[1][0]-samples[0][0]],
   [state.details.map((_,i)=>i),true,state.text,65]);
  await press('End');
  await p.waitForFunction(()=>{const d=document.getElementById('panel');return d.scrollHeight-d.clientHeight-d.scrollTop<=1});
  await c8Paint();
  await check('AC101',tag+' · End 可到面板末尾且焦点留在本行',
   await summary.evaluate(e=>{const d=e.closest('dialog');return e===document.activeElement&&Math.abs(d.scrollHeight-d.clientHeight-d.scrollTop)<=1}),true);
  await press('Shift+Tab');await c8Paint()
 };
 const c9Inspect=async(tag,id,opened,large,w,h)=>{
  const item=await c8Button(id).evaluate(c9Measure);
  const [action,,,part]=c8Rows[id];
  await mark('AC101',tag+' · 当前面板、字框及焦点环',item);
  await check('AC101',tag+' · 同趟标题字框、环四边与正文资格',
   [item.view,item.facts,item.text.includes(part),await c8Opened(),route(),await taskHead()],
   [[w,h],[id,'svAt-'+id,c9Title[id],action,large?'17.5px':'14px',true,true,true,4,true,true,true,true,true,'',w>=960],true,[...opened],'#M04',[1,'我的学院']]);
  return item
 };
 const c9Home=async(tag,large)=>{
  await fresh('M04');await mark('AC101',tag+' · 打开资料范围与本人记录');
  if(large){await tool();await pick('pref','large').click();await closeAll()}
  await l('#app [data-a=access]').focus();
  const base=await snapshot();
  await desk();
  return base
 };
 const c9Size=[width,width===390?844:900];
 for(const large of [false,true]){
  const tag='C9 R7 M04 '+(large?'大字':'常规');
  const base=await c9Home(tag,large),origin=await l('#m-event').inputValue(),opened=[];
  for(const [index,id] of ['knowledge','report','plan','branch','exercise'].entries()){
   const keyboard=(index%2===0)===(width===390);
   const label=tag+' · '+id+(keyboard?' 键盘':' 指针');
   await c8Trip(label,id,[...opened],base,keyboard);
   opened.push(id);opened.sort();
   await c9Inspect(label+' 初次',id,opened,large,...c9Size);
   for(const [w,h] of [[844,390],[390,844],[320,280],[960,220],[320,180],c9Size]){
    const step=label+' '+w+'×'+h;
    await c9View(w,h);
    const state=await c9Inspect(step,id,opened,large,w,h);
    if(w===320&&h===180){
     await c9Read(step,id,state);
     await c9Inspect(step+' 滚读后退一键',id,opened,large,w,h)
    }
   }
  }
  await c9View(320,180);await press('Home');await c8Paint();
  const close=l('#panel [aria-label="关闭当前层"]');
  await p.waitForFunction(()=>document.getElementById('panel').scrollTop===0);
  await check('AC101',tag+' · 极矮屏可滚回首屏命中关闭',await close.evaluate(e=>{
   const b=e.getBoundingClientRect(),p=e.closest('dialog'),d=p.getBoundingClientRect();
   return b.top>=d.top+p.clientTop&&b.bottom<=Math.min(innerHeight,d.top+p.clientTop+p.clientHeight)
    &&e.contains(document.elementFromPoint((b.left+b.right)/2,(b.top+b.bottom)/2))
  }),true);
  await close.click();await l('#panel').waitFor({state:'hidden'});
  await c9View(...c9Size);
  await check('AC101',tag+' · 关闭复位到原底页与资料按钮',
   [route(),await read('#main h1'),await l('#m-event').inputValue(),await l('#app [data-a=access]:focus').count(),await l('#pbody').textContent()],
   ['#M04',base.head,origin,1,''])
 }
 const c9Lost='C9 R7 M04 原复习已结束';
 await c9Home(c9Lost,true);
 await l('#svNote').fill('旧复习不能带走');
 await continueOriginal();await act('kQuit').click();await act('kEnd').click();await historyBack('M04');await l('#panel[open]').waitFor();
 for(const [w,h] of [[320,180],[960,220],c9Size]){
  await c9View(w,h);
  await check('AC101',c9Lost+' · '+w+'×'+h+' 只回合法分区及终态',
   [await c8Button('exercise').count(),await l('#svAt-exercise').count(),await l('#svLearning').evaluate(e=>{
    const b=e.getBoundingClientRect();
    return document.activeElement===e&&e.contains(document.elementFromPoint((b.left+b.right)/2,(b.top+b.bottom)/2))
   }),(await dialog()).includes('本轮已结束'),await l('#svNote').inputValue()],[0,0,true,true,''])
 }
 await c8Button('report').click();await tool();await act('expire').click();
 await c9View(320,180);await p.goBack();await c9View(...c9Size);await p.goForward();await p.goBack();await c8Paint();
 await clean('AC101','C9 R7 M04 缩放中撤权与旧定位失效',['教学 W','F303','续投令','旧复习不能带走','外路启动窗口']);
 await check('AC101','C9 R7 撤权后不再还焦旧行',[await l('#panel[open]').count(),await l('#pbody').textContent(),await act('svContinue').count()],[0,'',0])
}
