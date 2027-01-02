'use strict';
// 009 · 交互层。通过真实焦点、按键与控件读回。浏览器仅访问本地 file。
const digest=value=>require('node:crypto').createHash('sha256').update(JSON.stringify(value)).digest('hex');
module.exports=async({p,fresh,check,mark,assert,button,act,width})=>{
 const key=x=>p.keyboard.press(x);
 const app=p.locator('#app'),dialog=p.locator('dialog'),heading=p.locator('#ptitle'),body=p.locator('body');
 const focus=()=>p.evaluate(()=>{const x=document.activeElement;return [x.id,x.dataset?.a,x.dataset?.id].filter(Boolean).join('/')});
 async function tabTo(selector,rev=false){
  for(let i=0;i<70;i++){
   if(await p.evaluate(s=>document.activeElement.matches(s),selector))return;
   await key(rev?'Shift+Tab':'Tab')
  }
  throw new Error('键盘未到达 '+selector+' 最后在 '+await focus())
 }
 async function inView(){
  return p.evaluate(async()=>{
   await new Promise(requestAnimationFrame);
   const x=document.activeElement,b=x.getBoundingClientRect();
   const top=document.elementFromPoint(b.left+b.width/2,b.top+b.height/2);
   return b.top>=-1&&b.bottom<=innerHeight+1&&(top===x||x.contains(top))
  })
 }
 const check105=(label,actual,expected)=>check('AC105',label,actual,expected);
 async function reach(selector,rev=false){
  await tabTo(selector,rev);
  await check105('焦点可见且无顶底栏遮挡 '+selector,await inView(),true)
 }
 const openFrom=async(action,expected,rev=false)=>{
  await reach('dialog [data-a="'+action+'"]',rev);await key('Enter');
  await check105(action+' 打开标题并聚焦',[await heading.innerText(),await focus()],[expected,'ptitle']);
 };
 const backLayer=async(title,trigger,viaBrowser)=>{
  if(viaBrowser)await p.goBack();else await key('Escape');
  await check105((viaBrowser?'浏览器退层':'Esc 退层')+' 回到触发点',[await heading.innerText(),await focus(),await inView()],[title,trigger,true])
 };


 // R5-S02　后退先回本人的操作行，关闭后才回来源。哈希相同也要核浮层、原项和焦点。
 const fromDesk=async (id,entry='W01')=>{
  await fresh(entry);await mark('AC101','R5-S02 前·'+entry+' 本人列表 '+id);
  await p.locator('.tools [data-a=access]').click();await act('desk').click();
  await p.locator('#svAt-'+id+' summary').click();
  await p.locator('[data-a=svContinue][data-id='+id+']').click()
 };
 const resumed=async id=>[new URL(p.url()).hash,await dialog.isVisible(),await heading.textContent(),await focus(),
  await dialog.locator('#svAt-'+id+'[open]').count(),await inView()];
 await fromDesk('report');
 await check('AC101','R5-S02 进入第 03 章并选中 F303',[new URL(p.url()).hash,await p.locator('[data-a=mrSentence][data-id=F303]').getAttribute('aria-pressed')],['#M06','true']);
 await p.goBack();await p.waitForURL('**#W01');
 await check('AC101','R5-S02 浏览器后退至本人原报告行',await resumed('report'),['#W01',true,'我的学院','svContinue/report',1,true]);
 await key('Escape');
 await check('AC101','R5-S02 再关闭回底页设置按钮',[await dialog.isVisible(),await focus(),await inView()],[false,'access',true]);

 const baseHome=p.locator('.tools [data-a=access]');
 const taskOut=async()=>{await baseHome.click();await act('desk').click()};
 const gotoDesk=async id=>p.locator('[data-a=svContinue][data-id='+id+']').click();
 const afterBase=async(entry,label)=>{
  await dialog.waitFor({state:'hidden'});
  await check('AC101','R5-S02 '+label+' · 返回原入口',[new URL(p.url()).hash,await focus(),await inView(),await p.locator('#pbody').textContent()],['#'+entry,'access',true,''])
 };
 const assertDesk=async(entry,id,label)=>{
  await dialog.waitFor({state:'visible'});
  await check('AC101','R5-S02 '+label,await resumed(id),['#'+entry,true,'我的学院','svContinue/'+id,1,true]);
  await check('AC101','R5-S02 '+label+' · 临时私注不随历史恢复',await p.locator('#svNote').inputValue(),'')
 };
 for(const [entry,id,target,detail] of [
  ['M01','report','M06','F303'],['W01','knowledge','K01','外路启动窗口'],['B01','plan','B01','SER-3@1'],
  ['B01','report','M06','F303'],['M04','branch','B01','预存分支']
 ]){
  const title=entry+' → '+id;await fresh(entry);await mark('AC101','R5-S02 前·'+title+' 主动退、前进与再后退');
  if(entry==='M01'){
   await p.locator('#main [name=q]').fill('FG-01');await key('Enter');await button('勾选 FG-01').click()
  }
  if(entry==='B01'&&id==='report'){
   await tabTo('.tools [data-a=access]',true);await key('Enter');
   await tabTo('dialog [data-a=desk]');await key('Enter');
   await tabTo('#svAt-report summary');await key('Enter');
   await tabTo('dialog [data-a=svContinue][data-id=report]');await key('Enter')
  }else{
   await taskOut();await p.locator('#svNote').fill('本窗口暂记，退出不恢复');
   await p.locator('#svAt-'+id+' summary').click();await gotoDesk(id)
  }
  await check('AC101','R5-S02 '+title+' · 验业务目标',[new URL(p.url()).hash,(await p.locator('#main').innerText()).includes(detail),await dialog.isVisible()],['#'+target,true,false]);
  if(id==='branch'){
   await button('重开渡口预存分支').click();
   await check('AC101','R5-S02 先过 B01 再见分支',[new URL(p.url()).hash,await p.locator('#b-time').inputValue()],['#B02','25:22']);
   await p.goBack();await p.waitForURL('**#B01');
   await check('AC101','R5-S02 返回分支所属 B01，不跨帧直达列表',[await dialog.isVisible(),await p.locator(':focus').innerText()],[false,'重开渡口预存分支'])
  }
  await act('back').click();await assertDesk(entry,id,title+' · 上一步');
  if(id==='report'){
   await key('Tab');
   await check('AC101','R5-S02 '+title+' · 未打开其他记录，仅移开焦点',await focus()!=='svContinue/report',true)
  }
  await p.goForward();await dialog.waitFor({state:'hidden'});
  await check('AC101','R5-S02 '+title+' · 前进查看目标',[new URL(p.url()).hash,(await p.locator('#main').innerText()).includes(detail)],['#'+target,true]);
  await p.goBack();await assertDesk(entry,id,title+' · 再后退');
  if(id==='plan')await p.goBack();else await key('Escape');
  await afterBase(entry,title);
  if(entry==='M01')await check('AC101','R5-S02 还原比赛库筛选和选择',[await p.locator('#main [name=q]').inputValue(),await button('勾选 FG-01').getAttribute('aria-pressed')],['FG-01','true'])
 }

 // 仅访问题面后离开，原动作因放弃而不再合法。恢复最新分类和可核回执。
 await fromDesk('exercise','K01');
 await check('AC101','R5-S02 合法进入本人复习，仍待答',[(await p.locator('#main').innerText()).includes('149 秒'),await act('kSubmit').count()],[true,1]);
 await p.goBack();await act('abandon').waitFor();
 await check('AC101','R5-S02 待答不自动恢复历史列表',[await heading.textContent(),await act('svContinue').count()],['退出本轮练习？',0]);
 await act('abandon').click();await p.waitForURL('**#K01');await dialog.waitFor({state:'visible'});
 await check('AC101','R5-S02 结束后原动作已失效，回到学习分类并提示',
   [await heading.textContent(),await focus(),await inView(),await dialog.locator('[data-a=svContinue][data-id=exercise]').count(),
    (await dialog.innerText()).includes('已交回执 0 份'),(await p.locator('#toast').textContent()).includes('位置已变化')],
    ['我的学院','svLearning',true,0,true,true]);
 await button('查看个人第 1 轮').click();
 await check('AC101','R5-S02 原届回执另查且只读',[new URL(p.url()).hash,(await p.locator('#main').innerText()).includes('本轮已结束'),await act('kSubmit').count()],['#K04',true,0]);
 await act('back').click();await dialog.waitFor({state:'visible'});
 await check('AC101','R5-S02 回本人同一轮，不能重新启用失效的继续入口',[await focus(),await inView()],['svOutcome/1',true]);
 await key('Escape');await afterBase('K01','回执');

 // R5-S02　本人原行与底页登录、资料权限分离。已经撤回的页面和列表不可从历史重新发出。
 for(const mode of ['expire','guest']){
  await fromDesk('report','B01');
  await baseHome.click();
  if(mode==='expire')await act('expire').click();
  else await dialog.locator('[data-a=svIdentity][data-id=guest]').click();
  for(const step of ['后退','再退','前进']){
   if(step==='前进')await p.goForward();else await p.goBack();
   const accessible=await body.ariaSnapshot();
   await check('AC101','R5-S02 '+mode+' '+step+' · 旧任务与私有入口不复活',
    [await dialog.isVisible(),await p.locator('#pbody').textContent(),/F303|续投|我的学院|教甲|计划 P@1|本人试卷/.test(accessible),
     (await app.innerText()).includes(mode==='expire'?'当前内容不可用':'空工作区')],
    [false,'',false,true])
  }
 }
 // R5-S01　从另一个任务切入搜索，只恢复查询及命中，不把私注存入搜索历史。
 await fresh('M01');await mark('AC101','R5-S02 前·从本人记录经工具跳转搜索');
 await taskOut();await p.locator('#svNote').fill('原稿的临时备注');
 await dialog.locator('[data-a=access]').click();await dialog.locator('[data-a=find]').click();
 await p.locator('#term').fill('FG-01');await key('Enter');
 await dialog.locator('[data-a=svHit][data-id="FG-01"]').click();
 await p.goBack();await dialog.waitFor({state:'visible'});
 await check('AC101','R5-S02 切换任务后只恢复末次查询与命中，无私注行',
   [await heading.textContent(),await p.locator('#term').inputValue(),await focus(),await p.locator('#svNote').count(),await inView()],['搜索','FG-01','svHit/FG-01',0,true]);
 await key('Escape');await afterBase('M01','搜索关层');

 // R5-S04　查证字段下钻后，按真实访问层数回退。直接入口不虚构上一层。
 for(const directField of [false,true]){
  const caption=directField?'直接从原卡':'在查证列表';
  await fresh('B01');await mark('AC002','R5-S04 前·'+caption+'核赛制出处');
  if(directField){
   await button('选择来访队').click();await button('查赛制出处').click()
  }else{
   await baseHome.click();await act('verify').click();await dialog.locator('[data-a=svRead][data-id=B]').click()
  }
  await button('查看赛制出处').click();
  await check('AC002','R5-S04 '+caption+' · 核到对应系列与赛制',[new URL(p.url()).hash,/SER-3@1/.test(await app.innerText()),/SET@1/.test(await app.innerText())],['#M02',true,true]);
  await p.goBack();await dialog.waitFor({state:'visible'});
  await check('AC002','R5-S04 '+caption+' · 同字段、同一查看动作和可见焦点',
   [await heading.textContent(),await p.locator(':focus').innerText(),await inView(),(await dialog.innerText()).includes('三人固定')],['赛制出处','查看赛制出处',true,true]);
  if(!directField){
   await p.goBack();await dialog.locator('[data-a=svRead]').waitFor();
   await check('AC002','R5-S04 仅退一层到原查证列表',[await heading.textContent(),await focus(),await inView()],['异议与复核','svRead/B',true])
  }
  await key('Escape');
  await check('AC002','R5-S04 '+caption+' · 关闭还焦实际起点',[await dialog.isVisible(),await focus(),await inView()],[false,directField?'svRead/B':'access',true])
 }

 // 两个页面共用一个任务入口时，退过底页再前进，不能丢掉途中原有的本人列表。
 await fresh('M01');await mark('AC101','R5-S02 前·比赛库、概览、本人知识收藏跨页往返');
 await button('打开概览').click();await taskOut();
 await p.locator('#svAt-knowledge summary').click();await gotoDesk('knowledge');
 await p.goBack();await assertDesk('M03','knowledge','第一次返回原知识行');
 await p.goBack();await afterBase('M03','第二次返回概览');
 await p.goBack();await p.waitForURL('**#M01');
 await check('AC101','R5-S02 第三次回到初始比赛库且无弹层',[new URL(p.url()).hash,await dialog.isVisible()],['#M01',false]);
 await p.goForward();await p.waitForURL('**#M03');
 await check('AC101','R5-S02 先前进到原底页',[new URL(p.url()).hash,await dialog.isVisible()],['#M03',false]);
 await p.goForward();await assertDesk('M03','knowledge','继续前进才到本人原知识行');
 await p.goForward();await p.waitForURL('**#K01');
 await check('AC101','R5-S02 前进再次核知识正文',await p.locator('#main').innerText().then(text=>['外路启动窗口','25:18'].map(t=>text.includes(t))),[true,true]);
 await p.goBack();await assertDesk('M03','knowledge','最后仍从原知识行离开');
 await key('Escape');await afterBase('M03','最终回位');

 for(const page of ['M04','M06','K01']){
  await fresh(page);
  await mark('AC105','前·'+page+' 键盘打开搜索、核证与逐层返回');
  await reach('.tools [data-a=find]',true);await key('Enter');
  await check105('搜索标题和输入点',[await heading.innerText(),await focus()],['搜索','term']);
  const q=page==='K01'?'X03.a':'FG-01';
  await p.keyboard.type(q);await key('Enter');
  await check105('查到该项',[await p.locator('#term').inputValue(),(await dialog.innerText()).includes(page==='K01'?'时限问题':'双汊渡口')],[q,true]);
  await key('Escape');
  await check105('搜索关闭回触发点',[await dialog.isVisible(),await focus()],[false,'find']);
  await reach('.tools [data-a=access]');await key('Space');
  await check105('设置打开聚焦标题',[await heading.innerText(),await focus()],['资料范围与设置','ptitle']);
  await key('Tab');const first=await focus();
  await key('Shift+Tab');const last=await focus();
  await key('Tab');
  await check105('首尾反向正向都留在层内',[first,last,await focus(),await dialog.locator(':focus').count(),await inView()],['close','sealedMenu','close',1,true]);
  await openFrom('verify','异议与复核');
  const name=page==='K01'?'时限的适用范围':'场次来源';
  await openFrom('svRead',name);
  await openFrom('svExpand','原始依据');
  await check105('核实原文',(await dialog.innerText()).includes(page==='K01'?'42 秒':'copies = 2'),true);
  await backLayer(name,'svExpand/'+page[0],true);
  await backLayer('异议与复核','svRead/'+page[0],false);
  await backLayer('资料范围与设置','verify',true);
  await key('Escape');
  await check105('关闭设置回触发点',[await dialog.isVisible(),await focus(),await inView()],[false,'access',true]);
 }

 await fresh('M06');
 await mark('AC105','前·键盘章节目录，首尾移动不自动应用');
 const selector='[data-roving] button[data-a=mrChapter]';
 const chapter=p.locator(selector);
 const chapterTitle=()=>p.locator('#mr-chapter').first().innerText();
 await reach(selector);
 const initial=await chapterTitle();
 await key('End');
 await check105('末项只移动焦点',[await chapter.last().evaluate(x=>x===document.activeElement),await chapterTitle()],[true,initial]);
 await key('Home');
 await check105('首项只移动焦点',[await chapter.first().evaluate(x=>x===document.activeElement),await chapterTitle()],[true,initial]);
 await key('ArrowRight');await key('ArrowDown');await key('ArrowLeft');await key('ArrowUp');await key('ArrowRight');
 await check105('方向键依次移动',[await chapter.nth(1).evaluate(x=>x===document.activeElement),await inView(),await chapterTitle()],[true,true,initial]);
 await key('Enter');
 await check105('确认才选中第二章',[await chapter.nth(1).getAttribute('aria-pressed'),await inView(),(await chapterTitle()).startsWith('02')],['true',true,true]);

 await fresh('K01');
 await mark('AC105','前·查证层撤权与后退');
 await reach('.tools [data-a=access]',true);await key('Enter');
 await openFrom('verify','异议与复核');
 await openFrom('svRead','时限的适用范围');
 await openFrom('svExpand','原始依据');
 await openFrom('access','资料范围与设置');
 await reach('dialog [data-a=expire]',true);
 await key('Enter');
 const blocked=async(label)=>{
  const tree=await body.ariaSnapshot();
  await check105(label,[await dialog.isVisible(),await p.title(),await p.locator(':focus').innerText(),await inView(),
   /原始依据|空间与共享|时限的适用范围|教甲|知识图谱|25:18|渡口/.test(tree),await p.locator('#pbody').textContent(),await p.locator('#toast').textContent()],
   [false,'帝国学院 · 内容不可用','当前内容不可用',true,false,'',''])
 };
 await blocked('撤权不走确认，焦点在合法标题，语义树及待播提示均已清除');
 await p.goBack();await blocked('后退不复活旧层');
 await key('Tab');await key('Enter');
 await check105('明确重开进入独立的教学示例',[(await app.innerText()).includes('合成演示'),new URL(p.url()).hash],[true,'#M04']);
 await mark('AC105','前·另试背景点按，不与键盘查证混记');
 await reach('.tools [data-a=access]',true);await key('Enter');
 const top=await dialog.boundingBox();
 await p.mouse.click(8,Math.max(1,top.y/2));
 await check105('遮罩外点击不能打开背后入口',[await dialog.isVisible(),await heading.innerText(),new URL(p.url()).hash],[true,'资料范围与设置','#M04']);
 await key('Escape');

 await fresh('M04');
 await mark('AC105','前·设置内检索，前进及后退保留合法输入，重开不吞焦点');
 await reach('.tools [data-a=access]',true);await key('Space');
 await reach('dialog [data-a=find]');await key('Enter');
 await p.keyboard.type('FG-01');await key('Enter');await reach('dialog [data-a=svHit][data-id="FG-01"]');
 const searchState=async()=>[await p.locator('#term').inputValue(),await focus(),await dialog.evaluate(x=>x.scrollTop),await inView()];
 const prior=await searchState();await key('Enter');
 await check105('选中同一场次，浏览器定位只存页号',[new URL(p.url()).hash,await dialog.isVisible(),(await app.innerText()).includes('FG-01')],['#M03',false,true]);
 for(let i=0;i<2;i++){
  await p.goBack();
  await check105('第 '+(i+1)+' 次后退恢复搜索词、触发点与偏移',await searchState(),prior);
  if(!i){
   await p.goForward();
   await check105('浏览器前进重开选择',[new URL(p.url()).hash,await dialog.isVisible(),(await app.innerText()).includes('FG-01')],['#M03',false,true])
  }
 }
 await backLayer('资料范围与设置','find',false);
 await key('Escape');await key('Enter');
 await check105('快速关开设置保持现层',[await heading.innerText(),await focus()],['资料范围与设置','ptitle']);
 await key('Escape');

 // 三份记录的当前投影全量对照第一份，另按合成时限核各页已知值。
 const forbidden=/25:31|25:47|25:34|25:36|25:10|26:22|26:10|实际启动|定位实启|后轨差|骑兵秒|相对实际|晚 22 秒|实到晚|信息年龄/;
 const baseline={};
 async function prefix(i,step,root=app){
  const text=await root.innerText(),tree=await root.ariaSnapshot();
  const controls=await root.locator('button:visible,summary:visible,select:visible,input:visible,a:visible').evaluateAll(nodes=>
   nodes.map(x=>[x.innerText,x.value,x.min,x.max,x.step,x.getAttribute('title'),x.getAttribute('aria-label'),x.getAttribute('aria-valuetext'),x.disabled]));
  const values=[text,tree,controls];
  const hash=digest(values);
  if(i===0)baseline[step]=hash;
  await check('AC040',step+' · 逐字与首份对照，语义、控件、提示与顺序一致，且无后轨',
    [hash,forbidden.test(JSON.stringify(values))],[baseline[step],false]);
 }
 for(const [i,after] of ['实际启动 25:31，比最迟启动晚 13 秒','实际启动 25:47，比最迟启动晚 29 秒','实启缺证，不能判断实际何时离岗'].entries()){
  await fresh('M04');await mark('AC040','前·练习册 '+(i+1)+'。同一前缀，独立换实启');
  await p.locator('.tools [data-a=access]').click();await act('sealedMenu').click();await act('sealed').nth(i).click();
  await prefix(i,'比赛中心本人');
  await check('AC040','本人起点和席位',[await p.locator('#m-pov').inputValue(),await p.locator('.m-score time').innerText(),(await app.innerText()).includes('25:18')],['u','25:12',true]);
  await button('核对条件').click();
  await prefix(i,'时限');
  await check('AC040','时限中可查最迟与余量',[new URL(p.url()).hash,/25:18/.test(await app.innerText()),/6 秒/.test(await app.innerText())],['#K02',true,true]);
  await button('试算出发').click();

  await prefix(i,'拟启');
  const scale=async()=>p.locator('#b-range').evaluate(x=>[x.min,x.max,x.value,x.getAttribute('aria-valuetext'),document.querySelector('#b-time').value]);
  await check('AC040','标尺首尾、默认值、语义时刻和输入',[new URL(p.url()).hash,...await scale()],['#B02','1512','1540','1518','25:18','25:18']);
  await key('/');await prefix(i,'检索受限',dialog);
  await check('AC040','检索阻断且没有目录或后轨',[await dialog.isVisible(),(await dialog.innerText()).includes('不可用'),await dialog.locator('#term').count()],[true,true,0]);
  await key('Escape');
  await p.locator('.tools [data-a=access]').click();await prefix(i,'资料出口',dialog);
  await check('AC040','无分享、导出或后轨资料',/分享|导出|揭晓|核对凭据/.test(await dialog.innerText()),false);
  await key('Escape');
  await p.locator('#b-time').fill('25:22');await key('Enter');
  await prefix(i,'改拟启');
  await check('AC040','延后四秒独立复算',[await p.locator('#b-time').inputValue(),(await app.innerText()).includes('超 4 秒')],['25:22',true]);
  await act('back').click();await p.waitForURL('**#K02');await prefix(i,'上一步');
  await p.goBack();await prefix(i,'浏览器后退');
  await check('AC040','回到同题同席，清除拟启',[new URL(p.url()).hash,await p.locator('#m-pov').inputValue(),await p.locator('.m-score time').innerText(),await p.locator(':focus').innerText()],['#M04','u','25:12','核对条件']);
  await act('unseal').click();await prefix(i,'申请时',dialog);
  await act('readActual').click();
  await check('AC040','新授权后独立核实际或缺项',await p.locator('main p').nth(1).innerText(),after+'。');
  await p.goBack();
  await check('AC040','后退不复活旧前缀和标尺',[await act('unseal').count(),await p.locator('#b-range').count(),(await app.innerText()).includes(after)],[0,0,true]);
 }


 // 二版回归。只用真实键序移动焦点，窄宽往返时同时核结果和可操作区域。
 const currentViewport=p.viewportSize();
 const size=async(w,h=w>=960?900:844)=>{
  await p.setViewportSize({width:w,height:h});
  await p.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve()))))
 };
 await fresh('M04');
 await mark('AC105','前·四偏好、四个入口的首部键序及跨断点焦点');
 await reach('.tools [data-a=access]',true);await key('Enter');
 for(const id of ['large','compact','motion','list']){
  await tabTo('dialog [data-a=pref][data-id='+id+']');await key('Space')
 }
 await key('Escape');await reach('[data-a=skip]',true);
 await key('Tab');await check105('跳正文之后是学院入口',await p.locator('.brand:focus').count(),1);
 for(const id of ['M','W','K','B']){
  await key('Tab');
  for(const w of [width,width>=760?390:1440,width]){
   await size(w);
   await check105(id+' · '+w+' 宽保持同项、唯一入口组且焦点可见',
    [await p.locator('nav[aria-label=一级导航]').count(),await focus(),await inView(),await p.locator('nav[aria-label=一级导航]').getAttribute('class')],
    [1,'home/'+id,true,w>=760?'top':'bottom dark'])
  }
 }
 await size(390,480);
 await tabTo('[data-a=skipNav]',true);await key('Enter');
 await check105('低高度底栏随文，跳到模块聚焦比赛入口',[await focus(),await p.locator('#app>nav.bottom').count(),await inView()],['home/M',1,true]);
 await key('Tab');
 await size(390);await check105('切高后仍聚焦 Wiki',[await focus(),await inView()],['home/W',true]);
 await size(1440);await check105('从随文底部回宽屏仍可见 Wiki',[await focus(),await inView()],['home/W',true]);
 await size(390);
 await fresh('M04');
 await mark('AC105','前·窄屏查 FG-01，保持搜索并切到宽屏，改选 W 后再切窄');
 await key('/');
 await p.keyboard.type('FG-01');await key('Enter');
 const policyView=async()=>[await dialog.evaluate(x=>x.matches(':modal')),await p.locator('#term').inputValue(),(await dialog.innerText()).includes('双汊渡口'),await focus()];

 await check105('窄屏对话阻断背景且保留查询',await policyView(),[true,'FG-01',true,'term']);
 await size(1440);
 await check105('宽屏搜索靠右，背景已解锁，原词与焦点不变',await policyView(),[false,'FG-01',true,'term']);
 const spotNow=()=>p.locator('.m-spots [aria-pressed=true]').getAttribute('data-id');
 await check105('操作前仍在渡口',await spotNow(),'F');
 await p.locator('.m-spots [data-id=W]').click();
 await check105('点原页真实西坡，检索仍有效',[await spotNow(),...await policyView()],['W',false,'FG-01',true,'mSpot/W']);
 await size(390);
 await check105('切回窄屏保留选点及检索，背景重新禁用',[await spotNow(),...(await policyView()).slice(0,3),await dialog.locator(':focus').count()],['W',true,'FG-01',true,1]);
 await key('Escape');
 await check105('关闭检索回原控件，选择仍在西坡',[await focus(),await spotNow(),await inView()],['find','W',true]);
 await size(currentViewport.width,currentViewport.height);

 // C01. 原地实启和同刻受理不能因同一毫秒合并，原事件与整队实启分别验证。
 const main=p.locator('#main');
 const fold=async key=>{
  const section=p.locator('#m-'+key);
  if(!await section.evaluate(x=>x.open))await section.locator('summary').click()
 };
 const named=async name=>button(name).click();
 const panelAccess=()=>p.locator('.tools [data-a=access]').click();
 const getMatch=async()=>[
  await p.locator('#m-event').inputValue(),await spotNow(),
  (await p.locator('.m-who').innerText()).match(/已选 (a\d+) 首代/)?.[1]||'整队',
  await p.locator('.m-stage .fa-figure').count(),await p.locator('#m-pov').inputValue()
 ];
 for(const atom of ['E08.accept','E08.start']){
  await fresh('M04');await mark('AC024','前·'+atom+' 选西坡 a11，切断连通后核试算返回');
  await p.locator('#m-event').selectOption(atom);
  await p.locator('.m-spots [data-id=W]').click();await fold('objects');await named('a11');
  await act('mText').click();
  const wanted=[atom,'W','a11',0,'post'];
  await check('AC024','当前时刻、首代、缺图与 A 观察点',await getMatch(),wanted);
  await named('核对条件');await named('试算出发');
  await act('actual').click();
  await check('AC039','同刻整队实启保留原局缺图',await getMatch(),['E08.start','W','整队',0,'post']);
  await p.goBack();await act('origin').click();
  await check('AC024','主动返回同刻原字段，保持西坡及 a11',[...await getMatch(),await focus()],[...wanted,'m-event/mPick']);
  await p.goBack();await p.goForward();
  await check('AC024','浏览器前进后退保持所选对象',await getMatch(),wanted)
 }

 // C03. 在同一窗口叠加四种撤证，再分别跨缩域、重开、重授权与身份切换。
 const as=async id=>{
  await panelAccess();await dialog.locator('[data-a=svIdentity][data-id='+id+']').click();await dialog.waitFor({state:'hidden'})
 };
 const noProof=async(label,expect)=>{
  if(new URL(p.url()).hash==='#M01')await named('时刻工作台');
  await fold('remove');
  await check('AC029',label,[
   await p.locator('.m-stage .fa-figure').count(),
   await p.locator('#m-event option[value="E07.block"]').count(),
   await p.locator('#m-event option[value="E09.breach"]').count(),
   await button('恢复结算并重配').count()
  ],expect)
 };
 await fresh('M04');
 await mark('AC029','前·已有整队结算、渡口控制、破口和连通图');
 await noProof('未撤时具备四项',[1,1,1,0]);
 await named('移除控制轨');await named('移除破口记录');await named('移除整份结算');
 await act('mText').click();
 await noProof('同窗四项均已撤',[0,0,0,1]);
 await panelAccess();await act('shrink').click();await noProof('仅撤 FG-05 后原四项不复活',[0,0,0,1]);
 await p.goBack();await fold('permission');await act('reopenList').click();await noProof('只补 FG-05 不补其他证据',[0,0,0,1]);
 await as('guest');await p.goBack();
 await check('AC029','异人空间及后退不显示原资料',[await main.getByText('空工作区',{exact:true}).count(),/E07|E09|FG-01/.test(await body.ariaSnapshot())],[1,false]);
 await as('owner');await noProof('同一主体回原空间，四项仍待核',[0,0,0,1]);
 await named('恢复控制轨');await noProof('只补控制不代补其他原件',[0,1,0,1]);
 await named('恢复破口记录');await named('恢复结算并重配');await act('mText').click();
 await noProof('明确逐件补证后才开放',[1,1,1,0]);

 // C07. 课堂投屏不能从学员页、全局快捷键和上一个主体的工作区找回草稿。
 for(const [seat,profile] of [['a','guest'],['b','blank']]){
  await fresh('K01');
  await mark('AC082','前·学员 '+seat+' 查题内片段，切投屏后再试后退和快捷搜索');
  await named('教练课堂');
  await named(seat==='a'?'甲房学员':'乙房学员');
  const reason='本席待提交的私人字符串'+seat;
  await main.locator('[name=reason]').fill(reason);
  await named('查题内片段');await named('回原题');
  await named('投屏');
  const publicOnly=async label=>{
   const semantic=await body.ariaSnapshot();
   await check('AC082',label,[
    /教甲|教学 W|我的学院|试算|个人练习|本席待提交|计划 P@1|L@3 \/ c[ab]/.test(semantic),
    (await main.innerText()).includes('等待主持人统一揭晓'),await act('desk').count(),await act('home').count(),
    await act('find').count(),await main.locator('[name=reason]').count()
   ],[false,true,0,0,0,0])
  };
  await publicOnly('投屏无学员、教师或账户内容');
  await key('/');await check('AC082','斜线无检索入口',await dialog.isVisible(),false);
  await panelAccess();await publicOnly('投屏设置只能改偏好');await key('Escape');
  await p.goBack();await publicOnly('后退不恢复旧课堂');
  await p.goBack();await publicOnly('再后退不恢复学员原题');
  await p.goForward();await publicOnly('前进不恢复草稿');
  await named('退出投屏');await named('放弃本轮');await named('确认放弃');
  await mark('AC083','前·原轮已结束。切换 '+profile+' 再核教甲身份');
  await as(profile);await p.goBack();
  await check('AC083','异域无旧答或课程信息',/课堂|回执|本席待提交|L@3/.test(await body.ariaSnapshot()),false);
  await as('owner');await named('教练课堂');

  const endStatus=async()=>[(await main.innerText()).includes('第 1 轮'),(await main.innerText()).includes('本轮已结束'),await act('kSubmit').count(),await act('kRole').count()];
  await check('AC083','原课堂只读不可恢复作答',await endStatus(),[true,true,0,0]);
  await named('另开一轮复习');
  await check('AC083','显式新开才进入第 2 轮',[(await main.innerText()).includes('第 2 轮'),(await main.innerText()).includes('0/2')],[true,true]);
  await named('放弃本轮');await named('确认放弃');
  await act('back').click();await p.getByText('回最新一轮').waitFor();
  await check('AC083','浏览器旧帧仍只读',await endStatus(),[true,true,0,0]);
 }

 await mark('AC105','前·已存两轮课堂终态，撤销访问后另开公开记录');
 await panelAccess();await act('expire').click();await act('restart').click();
 await p.goBack();
 await check105('重新打开仅可读公开资料，不能按旧身份恢复内容',
   [(await app.innerText()).includes('访客乙 · 公开'),/教甲|课堂 L@3|第 2 轮|试算草案/.test(await body.ariaSnapshot())],[true,false]);
 await panelAccess();await act('desk').click();
 await check105('公开账户不能继续教甲课堂及本人预案',
   [(await dialog.innerText()).includes('本空间暂无本人记录'),await act('svContinue').count(),await act('share').count()],[true,0,0]);

 // R07. 控件从布局中消失，不能留焦在 body；原对象和一项操作应仍可用。
 await fresh('M04');await size(960,820);
 await mark('AC105','前·R07 失去检查器，切换宽度后再折叠，反向也查');
 const resizeFocus=async(w,h,label,selector)=>{
  await size(w,h);
  await check105('R07 '+label,[await p.locator(selector+':focus').count(),await inView(),(await p.locator('#toast').innerText()).includes('布局已变')],[1,true,true])
 };
 await tabTo('[data-a=mWide]');
 await resizeFocus(959,820,'检查器切单栏，失去按钮回本局标题','#main h1');
 await size(960,820);await tabTo('[data-a=mWide]');await key('Enter');
 await check105('R07 再次进入可收起且仍能切换',[await button('展开检查器').isVisible(),await focus()],[true,'mWide']);
 await resizeFocus(959,820,'已收起时跨宽也回本局标题','#main h1');
 await tabTo('#m-objects summary');
 await resizeFocus(960,820,'详情控件被收起，回当前对象标题','#m-title');
 await size(959,820);await tabTo('#m-objects summary');await key('Enter');
 await check105('R07 反向回窄仍可展开',[await p.locator('#m-objects[open]').count(),await inView()],[1,true]);
 await size(390,599);await tabTo('#nav-jump',true);
 await resizeFocus(390,600,'随文跳转消失则落比赛入口','#primary-nav a[data-id=M]');
 await size(390,599);
 await check105('R07 调回矮屏维持现有导航焦点',[await focus(),await inView()],['home/M',true]);
 await key('Enter');await check105('R07 回位后直接打开比赛列表',new URL(p.url()).hash,'#M01');
 await size(currentViewport.width,currentViewport.height);

 // R01. 同一观察点经不同路径保持，含未揭晓和撤图两种条件。
 const route=()=>new URL(p.url()).hash;
 const observerLinks=[['查路线','W02'],['核对条件','K02'],['试算出发','B02'],['查当时的选择','M05']];
 const verifyObserver=async(label,spot,member,image)=>{
  await check('AC024','R01 '+label,[...await getMatch(),(await main.innerText()).includes('A 当时可知 · 截至 25:12'),
    /25:10|25:34|25:36|26:22|骑兵秒|后轨差/.test(await body.ariaSnapshot())],['E06.d',spot,member,image,'u',true,false])
 };
 for(const [start,spot,who,img] of [['M04','W','a11',0],['M01','G','a9',1]]){
  await fresh(start);await mark('AC024','前·R01 '+start+' A 席查原件，与沿途停留位置区分');
  if(start==='M01'){await named('先看本人时限');await named('进入时刻工作台')}
  else{await act('mText').click();await p.locator('#m-pov').selectOption('u')}
  await p.locator('.m-spots [data-id='+spot+']').click();await fold('objects');await named(who);
  for(const [name,dest] of observerLinks){
   await verifyObserver(start+' 出站 '+name,spot,who,img);
   await named(name);
   await check('AC024','R01 '+dest+' 仅留同席返回与可知前缀',[route(),await act('observe').count(),await act('origin').count(),/25:10|25:34|25:36|26:22|骑兵秒|后轨差/.test(await body.ariaSnapshot())],['#'+dest,1,0,false]);
   await act('observe').click();await verifyObserver(dest+' 主动回位',spot,who,img);
   await p.goBack();await p.goBack();await verifyObserver(dest+' 浏览器回位',spot,who,img);
   await p.goForward();await p.goForward();await verifyObserver(dest+' 前进后回位',spot,who,img)
  }
 }
 for(const [,page] of observerLinks){
  await fresh(page);await check('AC024','R01 冷开 '+page+' 无原观察者和原事件',[await act('observe').count(),await act('origin').count()],[0,0])
 }

 // R04. 每个场景只冷开一次。切换身份、恢复原身份后独答或共同待揭都不可借另一个入口泄题。
 const commitBlind=async token=>{
  const form=main.locator('[data-a=kSubmit]');
  await form.locator('[value=A140]').check();await form.locator('[value=A]').check();
  await form.locator('[name=choice]').selectOption({index:1});
  for(const [name,value] of Object.entries({reason:token,check:'回核',defer:'供给',exit:'余量',confidence:'70'}))await form.locator('[name='+name+']').fill(value);
  await form.locator('[type=submit]').click();await named('确认锁答')
 };
 const hiddenLesson=async()=>/152 秒|162 秒|159 秒|封存的本人理由|封存的另房理由/.test(await body.ariaSnapshot());
 const expireAndRestart=async()=>{await panelAccess();await act('expire').click();await act('restart').click()};
 const home=async id=>p.locator('#primary-nav [data-id='+id+']').click();
 for(const [source,first] of [['K05','a'],['K05','b'],['K04','self']]){
  const title='R04 '+first+' 先交';
  await fresh(first==='b'?'K04':source);await mark('AC082','前·'+title+'，撤权、换人再回原域');
  if(first==='b'){
   await commitBlind('封存的本人理由');await named('揭晓讲评');
   await check('AC082',title+' 此前确有本人答案和讲评',[(await main.innerText()).includes('封存的本人理由'),(await main.innerText()).includes('162 秒确认')],[true,true]);
   await named('教练课堂')
  }
  if(source==='K05')await named(first==='a'?'甲房学员':'乙房学员');
  await commitBlind(source==='K05'?'封存的另房理由':'封存的本人理由');
  if(source==='K05')await named('主持人');
  await expireAndRestart();
  await home('K');await named(source==='K04'?'教练课堂':'个人练习');
  await check('AC082',title+' 他域不能同源答题或看结论',[(await main.innerText()).includes('同源练习暂不可用'),await act('kSubmit').count(),await act('kReveal').count(),await hiddenLesson()],[true,0,0,false]);
  await as('owner');await p.goBack();await p.waitForURL('**#'+source);
  await check('AC082',title+' 重入回原席，后退不出题域',[route(),(await main.innerText()).includes(source==='K05'?'已锁 1/2 房':'等待揭晓'),await hiddenLesson()],['#'+source,true,false]);
  await panelAccess();await named('我的学院');
  await check('AC082',title+' 学院不回旧讲评、分享或异域练习',[await hiddenLesson(),await act('svContinue').count(),await act('svOutcome').count(),await act('share').count(),await act('verify').count()],[false,0,0,0,0]);
  await key('Escape');await key('Escape');
  await named(source==='K04'?'教练课堂':'个人练习');
  await check('AC082',title+' 强制切换只到离开确认或拒绝页',[route(),await dialog.isVisible(),await hiddenLesson()],['#'+source,true,false]);
  await key('Escape');
  if(source==='K04'){
   await named('揭晓讲评');await check('AC082',title+' 原题合法讲评后开放',(await main.innerText()).includes('162 秒确认'),true)
  }else{
   await named('放弃本轮');await named('确认放弃');await named('转个人练习');
   await check('AC082',title+' 结束后个人新答与历史分别恢复',[route(),await act('kSubmit').count(),(await main.innerText()).includes('封存的本人理由')],['#K04',first==='a'?1:0,first==='b'])
  }
 }

 await fresh('M04');await mark('AC082','前·R04 访客本人已有答卷，不能以公开示例重开原身份');
 await as('guest');await as('demo');await home('K');await named('个人练习');await commitBlind('封存的本人理由');
 await expireAndRestart();await p.goBack();await p.waitForURL('**#M04');
 await check('AC082','R04 旧访客重开只到公开预览',[route(),(await app.innerText()).includes('匿名 · 公开'),await hiddenLesson()],['#M04',true,false]);
 await home('K');await named('个人练习');await check('AC082','R04 未验原访客不能读写旧卷',[await act('kSubmit').count(),await act('kReveal').count(),await hiddenLesson()],[0,0,false]);
 await as('guestPublic');
 await check('AC082','R04 访客重新核验后回本人原进度',[route(),await act('kReveal').count(),await act('kSubmit').count(),await hiddenLesson()],['#K04',1,0,false]);
 await named('揭晓讲评');await check('AC082','R04 访客合法揭晓仍是本人原卷',(await main.innerText()).includes('封存的本人理由'),true);

 await fresh('K02');await mark('AC107','前·R06 已确认 25:18.001，另改一个草稿造成超时后重开');
 await named('分步核对试算');await named('试 25:18.001');await named('两项都到');await named('确认本次试算');
 const accepted=async label=>{
  await named('查看受理记录');
  await check('AC107','R06 '+label,
    [(await dialog.innerText()).match(/拟启 25:18.001|超 1 毫秒|26:00.001|42 秒|最近已确认 25:18.001/g),/25:22|超时|恰到/.test(await dialog.innerText())],
    [['拟启 25:18.001','超 1 毫秒','26:00.001','42 秒','最近已确认 25:18.001'],false]);
  await key('Escape')
 };
 const enterTrial=async()=>{
  await panelAccess();await dialog.locator('[data-a=proofOpen]').click();await dialog.locator('[data-a=proofRace]').click()
 };
 await named('试 25:22');await named('时限超时');
 await accepted('新草稿失败仅查原受理');
 await panelAccess();await act('shrink').click();await p.goBack();await p.waitForURL('**#M01');
 await check('AC107','R06 后退不找回旧试算和失败项',[route(),await act('proofLate').count(),await act('proofRetry').count()],['#M01',0,0]);
 await enterTrial();await accepted('仅撤 FG-05，原受理仍超一毫秒');
 await named('试 25:22');await as('guest');await p.goBack();
 await check('AC107','R06 换人后退不能续用私有值',[await act('proofOpen').count(),/25:18.001|26:00.001|25:22/.test(await body.ariaSnapshot())],[0,false]);
 await as('owner');await enterTrial();await accepted('重验本人只取得受理事实，不恢复在查草稿');
 await check('AC107','R06 旧失败和旧响应均清',[await act('proofLate').count(),await act('proofRetry').count(),await main.locator('[aria-busy=true]').count()],[0,0,0]);

 // R03. 三批各从独立列表开始，经外路比较和原记录回到原研究；通用入口另开。
 const fractions=()=>p.locator('.st-rates strong').allInnerTexts();
 const windowKeys=()=>p.locator('.st-records .st-row button').allInnerTexts();
 const choose=async ids=>{
  for(const n of ids)await named('勾选 FG-0'+n);
  await named('预览研究样本');await named('确认冻结并比较')
 };
 for(const [ids,rates] of [[[3],['0/1','0/1','1/1']],[[1,3],['0/2','0/2','1/2']],[[1,3,4],['1/3','1/3','1/2']]]){
  const caption='R03 '+ids.join('＋')+' · ',keys=ids.map(n=>'FG-0'+n);
  await fresh('M01');await mark('AC048','前·'+caption+'冻结，改 03 为近路');
  await choose(ids);await named('03 改近路');await named('按局');
  if(ids.length===1)await named('只看反例');
  const batchView=async label=>check('AC050',caption+label,[route(),await fractions(),await windowKeys(),await button('按局').getAttribute('aria-pressed'),
   await button('只看反例').getAttribute('aria-pressed'),(await main.innerText()).includes('所选 '+keys.join('、')+' · 03 改近路')],
   ['#M07',rates,keys.map(k=>k+'/A'),'true',String(ids.length===1),true]);
  await batchView('原选');
  await named('去图谱查分母');await p.locator('#k-node-2').click();await named('查外路规则');await named('另试路线条件');await named('核时限与反例');
  await check('AC048',caption+'跨 W02、W03 到 K02 仍只核本批',await fractions(),rates);
  await named('试算出发');
  const links=main.locator('button[data-a=goto]:visible');
  await check('AC048',caption+'试算的可见跳转按钮不携带原研究清单',
    [route(),await button('查时限判断').isVisible(),await links.evaluateAll(nodes=>nodes.some(b=>/"(?:batch|studyTrail)"/.test(b.getAttribute('data-opts'))))],
    ['#B02',true,false]);
  await named('查时限判断');await check('AC048',caption+'从试算回时限仍核原批',await fractions(),rates);
  await named('查看跨局研究');await batchView('主动回位');
  if(ids.includes(1)){
   await named('FG-01/A');await named('回查原局实启');await named('核对条件');
   await check('AC048',caption+'材料回时限保留前批',await fractions(),rates);
   await named('查看跨局研究');await batchView('反查原件后返回')
  }
  await p.goBack();await check('AC048',caption+'后退到判断页仍为原批',[route(),await fractions(),await p.locator(':focus').innerText()],['#K02',rates,'查看跨局研究']);
  await p.goForward();await batchView('浏览器前进');
  if(ids.length===1){
   await home('K');await named('判断与案例');
   await check('AC048',caption+'一级导航另行开题无私有筛选',await fractions(),['4/6','3/5','3/6'])
  }else if(ids.length===2){
   await as('guest');await p.goBack();await main.getByText('空工作区',{exact:true}).waitFor();
   await check('AC048',caption+'切人后退无原批和比例',[await fractions(),/FG-01|03 改近路/.test(await body.ariaSnapshot())],[[],false]);
  }else{
   await named('重新选局');await choose([1]);
   await check('AC048',caption+'显式重选 FG-01 后独算三率',[await fractions(),await windowKeys(),await button('按窗').getAttribute('aria-pressed')],[['0/1','0/1','0/1'],['FG-01/A'],'true'])
  }
 }
 await fresh('M07');await check('AC048','R03 冷开回获权基线',[await fractions(),(await windowKeys()).length],[['4/6','3/5','3/6'],7]);


 // C8. 同一次直接续读独立取详情、动作及滚动区域。先开其他行、改点与二次回退不能借用上次观测。
 const returnInfo={
  knowledge:['K01',['外路启动窗口','25:18'],'K3 · 外路启动窗口'],
  report:['M06',['F303','续投令'],'第 03 章 F303'],
  exercise:['K04',['题三 · 已见，只复习','149 秒'],'X06-AB · 题三'],
  plan:['B01',['计划 P@1','SER-3@1','SET@1','原席乙负责机动'],'教学 W 的赛前计划 P@1'],
  branch:['B01',['重开渡口预存分支'],'个人分支 west@3']
 };
 const settled=()=>p.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done()))));
 const openedRows=()=>dialog.locator('.sv-row[data-slot] details[open]').evaluateAll(rows=>rows.map(x=>x.closest('.sv-row').dataset.slot).sort());
 const noteField=dialog.locator('#svNote');
 const readWiki=async()=>[await p.locator('#w-ver').inputValue(),await p.locator('#w-q').inputValue(),(await main.innerText()).includes('UnitType/u2@1')];
 const verifyReturn=async (entry,id,open,label)=>{
  await dialog.waitFor();await settled();
  const slot=dialog.locator('.sv-row[data-slot='+id+']'),detail=slot.locator('details p');
  await check('AC101',label+' · 同一行还焦与展开集',[...await resumed(id),await openedRows(),await detail.isVisible(),
   (await detail.innerText()).includes(returnInfo[id][2]),await noteField.inputValue(),await slot.locator('button:focus.task-return').count()],
   ['#'+entry,true,'我的学院','svContinue/'+id,1,true,open.toSorted(),true,true,'',1]);

  const measure=await slot.evaluate(row=>{
   const panel=row.closest('dialog'),btn=document.activeElement,style=getComputedStyle(btn);
   const b=btn.getBoundingClientRect(),r=row.getBoundingClientRect(),d=panel.getBoundingClientRect();
   const left=Math.max(0,d.left+panel.clientLeft),right=Math.min(innerWidth,d.left+panel.clientLeft+panel.clientWidth);
   const top=Math.max(0,panel.querySelector('.panel-head').getBoundingClientRect().bottom),bottom=Math.min(innerHeight,d.top+panel.clientTop+panel.clientHeight);
   const hit=(x,y)=>btn.contains(document.elementFromPoint(x,y)),x=(b.left+b.right)/2,y=(b.top+b.bottom)/2;
   const fits=r.height<=bottom-top;
   return {button:[b.left,b.top,b.right,b.bottom],row:[r.left,r.top,r.right,r.bottom],area:[left,top,right,bottom],fits,
    valid:[style.outlineWidth,style.outlineOffset,style.outlineStyle,b.left-4>=left,b.right+4<=right,b.top-4>=top,b.bottom+4<=bottom,
     hit(x,y),hit(x,b.top+1),hit(x,b.bottom-1),hit(b.left+1,y),hit(b.right-1,y),
     r.left>=left&&r.right<=right,!fits||r.top>=top&&r.bottom<=bottom]}
  });
  await mark('AC105',label+' · 整行、按钮、可视交集及四边实测',measure);
  await check105(label+' · 环外延 4px 可见，中心及四边命中，能容纳时整行可读',measure.valid,['2px','2px','solid',...Array(11).fill(true)]);
  if(entry==='W01')await check('AC002',label+' · 本人记录下方仍是 G2 斥候',await readWiki(),['G2','斥候',true])
 };

 const activateRow=async(entry,id,previous,keyboard=false)=>{
  const [page,need]=returnInfo[id],label='C8 '+entry+' → '+id;
  await noteField.fill('本次临时记号');
  await mark('AC101','前·'+label+' '+(keyboard?'键盘':'点按'),await openedRows());
  await check('AC101',label+' · 启动前仅有合法前项，私注待清',[await openedRows(),await noteField.inputValue()],[previous.toSorted(),'本次临时记号']);
  if(keyboard){
   await tabTo('dialog [data-a=svContinue][data-id='+id+']',true);
   await key('Enter')
  }else await gotoDesk(id);
  const text=await main.innerText();
  await check('AC101',label+' · 落在独立业务目标',[route(),...need.map(x=>text.includes(x)),await p.locator('#pbody').textContent()],['#'+page,...need.map(()=>true),'']);
  if(id==='exercise'){
   await p.goBack();await named('留在本轮');
   await check('AC101',label+' · 未答后退确认留下',[route(),await act('kSubmit').count(),await dialog.isVisible()],['#K04',1,false]);
   await commitBlind('本人交卷后方可揭晓');
   await check('AC101',label+' · 锁答回执，未见讲评',[await act('kReveal').count(),await act('kSubmit').count(),(await main.innerText()).includes('162 秒确认')],[1,0,false]);
   await p.goBack();await named('留在本轮');
   await check('AC101',label+' · 锁答后退仍待揭晓',[route(),await act('kReveal').count(),await dialog.isVisible()],['#K04',1,false]);
   await named('揭晓讲评');
   await check('AC101',label+' · 合法讲评',(await main.innerText()).includes('162 秒确认'),true)
  }
  await p.goBack();
  await verifyReturn(entry,id,[...previous,id],label+' · 首退');
  return label
 };

 await fresh('W01');await mark('AC002','前·C8 单开与在同一列表内换项');
 await p.locator('#w-ver').selectOption('G2');await p.locator('#w-q').fill('斥候');await named('查询');
 await check('AC002','C8 G2 斥候原始条件',await readWiki(),['G2','斥候',true]);
 await taskOut();await noteField.fill('不随关闭记录');
 await check('AC101','C8 只打开未触发',await openedRows(),[]);
 await key('Escape');await afterBase('W01','C8 单开单关');
 await taskOut();
 await check('AC101','C8 重开仍空白',[await openedRows(),await noteField.inputValue()],[[],'']);
 await activateRow('W01','knowledge',[]);
 await p.goForward();await check('AC101','C8 直接前进到原知识正文',[route(),(await main.innerText()).includes('25:18'),await dialog.isVisible()],['#K01',true,false]);
 await p.goBack();await verifyReturn('W01','knowledge',['knowledge'],'C8 二次退知识');
 await activateRow('W01','plan',['knowledge']);
 await activateRow('W01','branch',['knowledge','plan']);
 await p.goForward();await check('AC101','C8 同是 B01，前进仍进分支',[route(),await button('重开渡口预存分支').count(),await dialog.isVisible()],['#B01',1,false]);
 await p.goBack();await verifyReturn('W01','branch',['knowledge','plan','branch'],'C8 改点后再退分支');
 for(const [w,h] of [[390,300],[390,400],[960,820],[currentViewport.width,currentViewport.height]]){
  await size(w,h);await verifyReturn('W01','branch',['knowledge','plan','branch'],'C8 宽高变为 '+w+'×'+h)
 }
 await key('Escape');await afterBase('W01','C8 改点另行与重排');
 await check('AC002','C8 收层后仍有原条件',await readWiki(),['G2','斥候',true]);

 for(const [entry,id,keyboard] of [['W04','report',false],['B01','report',true],['M04','branch',false],['K01','exercise',false]]){
  await fresh(entry);await taskOut();
  await p.locator('#svAt-knowledge summary').click();
  const label=await activateRow(entry,id,['knowledge'],keyboard);
  await p.goForward();
  await check('AC101',label+' · 前进不残留旧层或可重交表单',[route(),await dialog.isVisible(),await act('kSubmit').count()],['#'+returnInfo[id][0],false,0]);
  await p.goBack();await verifyReturn(entry,id,['knowledge',id],label+' · 二次退');
  if(id==='exercise')await key('Escape');else await named('关闭当前层');
  await settled();await afterBase(entry,label)
 }

 // 有焦点环时窄屏固定工具条可能压到按钮边缘。按住期间不能因自动滚动移走目标。
 await fresh('M04');await size(390,660);
 const spotButton=p.locator('.m-spots [data-id=W]');
 const position=()=>spotButton.evaluate(b=>{
  const r=b.getBoundingClientRect(),bar=document.querySelector('nav.bottom').getBoundingClientRect();
  return [r.left+r.width/2,r.top+r.height/2,r.bottom,bar.top]
 });
 let [mx,my,mb,barTop]=await position();
 await mark('AC105','前·C8 按住时不把西坡按钮滚走',[await spotNow(),mx,my,mb,barTop]);
 await p.mouse.move(10,300);await p.mouse.wheel(0,Math.round(mb-barTop+2));await settled();
 [mx,my,mb,barTop]=await position();
 await check105('C8 指针前西坡下沿位于固定栏上方 1～3px',[await spotNow(),barTop-mb>=1&&barTop-mb<=3],['F',true]);
 await p.mouse.move(mx,my);await p.mouse.down();await settled();
 const held=await position();await p.mouse.up();await settled();
 await check105('C8 按住位置不动，松开确实选中西坡',[held,await spotNow()],[[mx,my,mb,barTop],'W']);
 await size(currentViewport.width,currentViewport.height);

 await fresh('M01');await mark('AC101','前·C8 手动关层后的相邻页、前进与新任务');
 await named('打开概览');await taskOut();await activateRow('M03','knowledge',[]);
 await key('Escape');await settled();await afterBase('M03','C8 主动关闭');
 await p.goBack();await p.waitForURL('**#M01');
 await check('AC101','C8 一次后退恰回比赛库',[route(),await dialog.isVisible()],['#M01',false]);
 await p.goForward();await p.waitForURL('**#M03');
 await check('AC101','C8 一次前进仅回概览',[route(),await dialog.isVisible()],['#M03',false]);
 await p.goForward();await verifyReturn('M03','knowledge',['knowledge'],'C8 前进再获准才返回本人原项');
 await key('Escape');await settled();await taskOut();
 await activateRow('M03','report',[]);
 await key('Escape');await settled();await afterBase('M03','C8 另开并换项');
 await panelAccess();await act('expire').click();await p.goBack();await p.goForward();
 await check('AC101','C8 收层后失权，旧标记前后退不再重建',[await dialog.isVisible(),(await main.innerText()).includes('当前内容不可用'),await act('svContinue').count(),await noteField.count()],[false,true,0,0]);

 // 同样的练习来源，最后不操作关闭键，浏览器后退也必须只收起个人层。
 await fresh('M01');await home('K');await taskOut();
 await activateRow('K01','exercise',[]);
 await p.goForward();await check('AC101','C8 锁答练习前进只读',[route(),await act('kSubmit').count(),(await main.innerText()).includes('162 秒确认')],['#K04',0,true]);
 await p.goBack();await verifyReturn('K01','exercise',['exercise'],'C8 拦退后再次见本人复习');
 await p.goBack();await settled();await afterBase('K01','C8 浏览器只收起本人记录层');
 await p.goBack();await p.waitForURL('**#M01');await check('AC101','C8 浏览器再后退恰回上游比赛库',[route(),await dialog.isVisible()],['#M01',false]);


 // C9. 同一轮独立测标题逐行字框与遮挡，复验横竖屏、停靠及滚读。
 const rows9={knowledge:'外路启动窗口',report:'双汊渡口 · 第 03 章',plan:'来访队 · 首图阿拉伯',branch:'渡口回援 · 预置分支',exercise:'双线任务 · 题三'};
 const inspect9=async(id,open,large,label,w,h)=>{
  await settled();
  const probe=await dialog.locator('.sv-row[data-slot='+id+']').evaluate(row=>{
   const panel=row.closest('dialog'),head=panel.querySelector('.panel-head'),title=row.querySelector('strong');
   const btn=row.querySelector('button'),detail=row.querySelector('details'),desc=detail.querySelector('p');
   const p=panel.getBoundingClientRect(),r=row.getBoundingClientRect(),b=btn.getBoundingClientRect();
   const left=Math.max(0,p.left+panel.clientLeft),right=Math.min(innerWidth,p.left+panel.clientLeft+panel.clientWidth);
   const top=Math.max(0,p.top+panel.clientTop,head.getBoundingClientRect().bottom),bottom=Math.min(innerHeight,p.top+panel.clientTop+panel.clientHeight);
   const inside=(rect,pad=0)=>rect.left-pad>=left&&rect.top-pad>=top&&rect.right+pad<=right&&rect.bottom+pad<=bottom;
   const clear=(rect,node)=>[rect.top+1,(rect.top+rect.bottom)/2,rect.bottom-1].every(y=>node.contains(document.elementFromPoint((rect.left+rect.right)/2,y)));
   const range=document.createRange();range.selectNodeContents(title);
   const ink=[...range.getClientRects()].filter(x=>x.width&&x.height);
   const style=getComputedStyle(btn),rect=x=>[x.left,x.top,x.right,x.bottom];
   return {area:[left,top,right,bottom],row:rect(r),ink:ink.map(rect),button:rect(b),
    checks:{view:[innerWidth,innerHeight],modal:panel.matches(':modal'),title:title.innerText,font:getComputedStyle(title).fontSize,
     inkInside:ink.length>0&&ink.every(q=>inside(q)),inkClear:ink.length>0&&ink.every(q=>clear(q,title)),
     fit:r.height>bottom-top||inside(r),rowKey:row.dataset.slot,details:detail.id,open:detail.open,
     readable:!!desc.getClientRects().length,focus:btn===document.activeElement,action:[btn.dataset.a,btn.dataset.id],
     visible:inside(b,4),hit:clear(b,btn),outline:[style.outlineStyle,style.outlineWidth,style.outlineOffset]}};
  });
  const tag=label+' '+w+'×'+h;
  await mark('AC105',tag+' · 面板内界、整行、逐行标题、按钮与命中',probe);
  await check105(tag+' · 原行和焦点同时入界',probe.checks,{
   view:[w,h],modal:w<960,title:rows9[id],font:large?'17.5px':'14px',inkInside:true,inkClear:true,fit:true,
   rowKey:id,details:'svAt-'+id,open:true,readable:true,focus:true,action:['svContinue',id],visible:true,hit:true,outline:['solid','2px','2px']});
  await check('AC101',tag+' · 展开并集与私注',[await openedRows(),await noteField.inputValue()],[open.toSorted(),'']);
  return probe
 };

 const scroll9=async(id,label,probe)=>{
  const lastLine=()=>dialog.locator('.sv-row[data-slot='+id+'] details p').evaluate(p=>{
   const range=document.createRange();range.selectNodeContents(p);
   const last=[...range.getClientRects()].filter(q=>q.height&&q.width).at(-1);
   return [last.top,last.bottom,p.contains(document.elementFromPoint((last.left+last.right)/2,(last.top+last.bottom)/2))]
  });
  const before=await lastLine(),[x,y,right,end]=probe.area;
  const target=Math.round((probe.area[1]+probe.area[3])/2),distance=Math.round((before[0]+before[1])/2)-target;
  await check105(label+' · 短屏须可滚读到详情末行',[before[1]>probe.area[3],before[2]],[true,false]);
  await p.mouse.move((x+right)/2,(y+end)/2);await settled();await p.mouse.wheel(0,distance);
  await p.waitForFunction(id=>{
   const node=document.querySelector('#svAt-'+id+' p'),r=document.createRange();r.selectNodeContents(node);
   const q=[...r.getClientRects()].at(-1);
   return node.contains(document.elementFromPoint((q.left+q.right)/2,(q.top+q.bottom)/2))
  },id);
  await settled();const after=await lastLine();
  await mark('AC105',label+' · 详情末行滚动前后',[before,after]);
  await check105(label+' · 滚读未被旧焦点拉回',[after[0]>=probe.area[1],after[1]<=probe.area[3],after[2],await focus()],[true,true,true,'svContinue/'+id])
 };
 const checkBase9=async(entry,label)=>{
  if(entry==='W01')await check('AC002',label+' · 底页仍为 G2 斥候',[route(),...await readWiki()],['#W01','G2','斥候',true]);
  else await check('AC002',label+' · 底页保持西坡和 11 号成员',[route(),...await getMatch()],['#M04','E08.start','W','a11',1,'post'])
 };
 for(const large of [true,false])for(const entry of ['W01','M04']){
  const start=[currentViewport.width,currentViewport.height],mode='C9 '+entry+(large?' 大字':' 常规');
  await size(...start);await fresh(entry);await mark('AC101','前·'+mode+' 连续改项与横竖屏');
  if(large){
   await panelAccess();await dialog.locator('[data-a=pref][data-id=large]').click();await key('Escape');await dialog.waitFor({state:'hidden'})
  }
  if(entry==='W01'){
   await p.locator('#w-ver').selectOption('G2');await p.locator('#w-q').fill('斥候');await named('查询')
  }else{
   await p.locator('#m-event').selectOption('E08.start');
   await p.locator('.m-spots [data-id=W]').click();await fold('objects');await named('a11')
  }
  await checkBase9(entry,mode+' 起点');
  await taskOut();const open=[];
  for(const id of Object.keys(rows9)){
   const tag=mode+' '+id,[page,need,detail]=returnInfo[id],at=p.viewportSize();
   await noteField.fill('本次仅临时输入');
   await check('AC101',tag+' · 激活前核本人展开项和私注',[await openedRows(),await noteField.inputValue()],[open.toSorted(),'本次仅临时输入']);
   await gotoDesk(id);open.push(id);
   const text=await main.innerText();
   await check('AC101',tag+' · 目标与个人层清退',[route(),...need.map(x=>text.includes(x)),await dialog.isVisible(),await noteField.count()],['#'+page,...need.map(()=>true),false,0]);
   if(id==='exercise'){
    await commitBlind('限本人复习');
    await check('AC101',tag+' · 先锁答再揭晓',[await act('kSubmit').count(),await act('kReveal').count(),(await main.innerText()).includes('162 秒确认')],[0,1,false]);
    await named('揭晓讲评');
    await check('AC101',tag+' · 接受本人复习',(await main.innerText()).includes('162 秒确认'),true)
   }
   await p.goBack();await dialog.waitFor();await checkBase9(entry,tag);
   await check('AC101',tag+' · 本人原行详情',(await dialog.locator('#svAt-'+id+' p').innerText()).includes(detail),true);
   await inspect9(id,open,large,tag+' 初退',at.width,at.height);
   for(const [w,h] of [[844,390],[390,844]]){
    await size(w,h);await inspect9(id,open,large,tag+' 旋转',w,h)
   }

   await p.goForward();
   await check('AC101',tag+' · 原目标前进只读',[route(),await dialog.isVisible(),await act('kSubmit').count()],['#'+page,false,0]);
   await p.goBack();await dialog.waitFor();await inspect9(id,open,large,tag+' 再退',390,844);
   for(const [w,h] of [[320,261],[960,230],[1440,900],[320,190],[156,240],[390,844]]){
    await size(w,h);const probe=await inspect9(id,open,large,tag+' 再排版',w,h);
    if(w===320&&h===190)await scroll9(id,tag,probe);
    if(w===156&&large&&id==='report')await check105(tag+' · 实际出现分行标题',probe.ink.length>1,true)
   }
  }
  await size(320,190);
  const brief=await inspect9('exercise',open,large,mode+' 短屏点按复习',320,190);
  const [left,top,right,bottom]=brief.button;
  await p.mouse.click((left+right)/2,(top+bottom)/2);
  await check('AC101',mode+' · 矮屏命中已阅复习，不能重复交卷',[route(),(await main.innerText()).includes('162 秒确认'),await act('kSubmit').count()],['#K04',true,0]);
  await p.goBack();await dialog.waitFor();await inspect9('exercise',open,large,mode+' 短屏返回',320,190);
  await size(390,844);
  await noteField.fill('改选私注，焦点不能跳回');
  await size(960,580);await size(390,844);
  await check105(mode+' · 旧回位不抢新焦点',[await focus(),await noteField.inputValue(),await inView()],['svNote','改选私注，焦点不能跳回',true]);
  await key('Escape');await settled();await afterBase(entry,mode+' 关闭');await checkBase9(entry,mode+' 关闭');
  await taskOut();await check('AC101',mode+' · 重开已清笔记和展开集',[await noteField.inputValue(),await openedRows()],['',[]]);
  await gotoDesk('report');await p.goBack();await dialog.waitFor();await size(844,390);await inspect9('report',['report'],large,mode+' 重开',844,390);
  await dialog.locator('[data-a=access]').click();await act('expire').click();
  await size(960,580);await p.goBack();await size(390,844);await p.goForward();await settled();
  await check105(mode+' · 撤权跨断点再退进只见合法标题',[await dialog.isVisible(),await noteField.count(),await act('svContinue').count(),
   await p.locator('#main h1:focus').innerText(),/F303|原席乙|我的学院|本人复习/.test(await body.ariaSnapshot())],[false,0,0,'当前内容不可用',false])
 }
 await size(currentViewport.width,currentViewport.height);

};
