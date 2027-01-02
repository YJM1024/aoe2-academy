'use strict';
// 009 13C1 · 只读可见结果，通过真实表单与回退核对。
module.exports=async ({p,fresh,mark,check,button,act,width,assert})=>{

 const main=p.locator('#main'),panel=p.locator('#panel'),form=p.locator('form[data-a=kSubmit]'),submit=form.locator('[type=submit]');
 const read=async(root=main)=>(await root.innerText()).replace(/\s+/g,' ');
 const click=async name=>button(name).click();
 const field=key=>form.locator(`[name="${key}"]`);
 const focus=()=>p.locator(':focus').getAttribute('name');
 const has=async(id,label,words,absent=[],root=main)=>{
  const text=await read(root),actual=words.map(word=>text.includes(word)?word:null);
  const leaks=absent.filter(word=>text.includes(word));
  await check(id,label,{actual,leaks},{actual:words,leaks:[]});
 };
 const hidden=['162 秒','152 秒','159 秒','156 秒','晚 2 秒','提前 3 秒','远程确认','act.terminal','覆盖 0/1','晚到'];
 const noFuture=async(id,label)=>{
  const labels=await p.locator('body :is([aria-label],[title],[alt],[placeholder])').evaluateAll(els=>els.map(el=>['aria-label','title','alt','placeholder'].map(key=>el.getAttribute(key)||'').join(' ')).join(' '));
  const publicText=(await read(p.locator('body')))+' '+labels;
  await check(id,label,hidden.filter(t=>publicText.includes(t)),[]);
 };
 async function fill(reason,index=1,confidence='70'){
  for(const value of ['A140','B144','B146','A','B'])await form.locator(`input[value="${value}"]`).check();
  await field('choice').selectOption({index});
  for(const [key,value] of Object.entries({reason,check:'立即核 B 并查 A 返回点',defer:'推迟非必要操作',exit:'无法及时切回时优先保底',confidence})){
   await field(key).fill(value);
  }
 }
 async function commit(id,who,reason,confidence='70'){
  await submit.click();
  await has(id,who+' · 确认层重读本人内容',[reason,`信心 ${confidence}%`,'立即核 B 并查 A 返回点','推迟非必要操作','无法及时切回时优先保底','确认后不可改写'],hidden,panel);
  await click('确认锁答');
  await has(id,who+' · 锁答后只见回执与等待',['已锁答','交卷回执','等待揭晓'],[reason,...hidden]);
  await check(id,who+' · 不能覆盖原答',await form.count(),0);
 }
 async function desk(){
  await act('access').first().click();
  await click('我的学院');
 }
 async function close(){
  await p.keyboard.press('Escape');
  if(await panel.isVisible())await p.keyboard.press('Escape');
 }
 async function roomAnswer(id,who,n=1){
  await click(who+'房学员');
  await mark(id,who+'先看第 '+n+' 轮题面');
  await has(id,who+'独答前缀',["第 "+n+" 轮","149 秒所列事件后冻结"],["甲私人","乙私人",...hidden]);
  const reason=who+'私人'+n;
  await fill(reason,who==='甲'?1:2);
  await commit(id,who,reason);
  await has(id,who+' · 本人轮次号',['L@3 / c'+(who==='甲'?'a':'b')+'-'+n+'@1','已确认本房']);
  await click('主持人');
 }

 const projected=['152 秒脱险 · 提前 3 秒','162 秒确认 · 晚 2 秒'];
 const secrets=['甲私人','乙私人','70%','立即核 B 并查 A 返回点','B 危险送达 vision.receipts'];

 // C07 · 投屏退出前，主页面、读屏名称、模态、快捷键、浏览器旧栈逐一核验。
 const sensitive=['教甲','我的学院','我的私注','教学 W','继续复习','重开赛前计划','个人单练','课外自答','沿两条待办核生效','改为核对反馈','计划 P@1','双汊渡口','先远程续办 A 须能','乙的未交草稿','远程操作不抢控制'];
 const forbiddenEntries='[data-a=desk],[data-a=svContinue],[data-a=svIdentity],[data-a=share],[data-a=proofBookmark],[data-a=find],[data-a=kNav],[data-a=home]';
 async function inspectPublic(id,caption,isScreen=true){
  const disallowed=isScreen?[...sensitive,...secrets,'原答 · 已锁定','个人练习','本轮交卷回执','另开一轮复习','L@3 / ca','L@3 / cb','甲房学员','乙房学员']:sensitive.filter(t=>!t.includes('操作不抢控制')&&!t.includes('远程续办'));
  const capture=async part=>{
   const visible=await read(p.locator('body'));
   const tree=await p.locator('body').ariaSnapshot();
   await check(id,caption+' · '+part+'无私人域、历史或另一席位入口',[
    disallowed.filter(word=>visible.includes(word)),disallowed.filter(word=>tree.includes(word)),
    await p.locator(forbiddenEntries).count()
   ],[[],[],0]);
  };
  await capture('页面');
  await p.keyboard.press('/');
  await check(id,caption+' · 斜线不唤起全站搜索',await panel.isVisible(),false);
  await act('access').first().click();
  await panel.waitFor({state:'visible'});
  await capture('设置');
  await close();
  await panel.waitFor({state:'hidden'});
 }
 async function screenHistory(id){
  await mark(id,'投屏 · 检查旧学员栈和旧搜索面板');
  await inspectPublic(id,'投屏');
  for(const action of ['goBack','goBack','goForward','goForward']){
   await p[action]();
   await has(id,'投屏 '+action+' 后不借用旧席位',['课堂投屏 · 公共内容','退出投屏',...projected],[...sensitive,...secrets,'本人原答','回看双线教材','另开一轮复习'],p.locator('body'));
   await check(id,'投屏 '+action+' 后无旧层',[await panel.isVisible(),await p.locator(forbiddenEntries).count()],[false,0]);
  }
 }

 // 同窗换账号和换空间必须重核当前主体，不能重置教学 W 里的旧回执或来源缺口。
 async function changeProfile(key){
  await act('access').first().click();
  await panel.locator(`[data-a="svIdentity"][data-id="${key}"]`).click();
  await panel.waitFor({state:'hidden'});
 }
 async function checkAway(id,key,caption){
  await mark(id,caption+' · 连续切换，不重新载入文件');
  await changeProfile(key);
  await has(id,caption+' · 空域不可见旧答',['空工作区'],['个人单练','沿两条待办核生效','讲评','课外自答','甲私人','乙私人','a-1@1','L@3 / ca','L@3 / cb']);
  await p.goBack();
  await has(id,caption+' · 后退仍在新域',['空工作区'],['个人单练','课外自答','L@3','a-1@1','甲私人','乙私人']);
  await desk();
  await has(id,caption+' · 没有继承旧课次',['本空间暂无本人记录'],['查看课堂第 1 轮','继续复习','查看个人第 1 轮','我的计划'],panel);
  await close();
 }
 async function recheckClass(caption,key){
  await checkAway('AC083',key,caption);
  await changeProfile('owner');
  await click('教练课堂');
  await endCase(caption+' · 重验教甲教学 W 后',1);
  await desk();
  await has('AC083',caption+' · 终态回执仍在',['课堂 L@3 · 第 1 轮 · 已结束 · 已交回执 1 份','个人练习 · 第 1 轮 · 已完成讲评 · 已交回执 1 份'],['甲私人','乙私人','个人单练'],panel);
  await click('查看个人第 1 轮');
  await has('AC083',caption+' · 本人原答与信心保留',['个人 / a-1@1','个人单练','信心 70%','已另存 · 查本人订正',...projected],['可上传','锁定本次答案']);
  await check('AC083',caption+' · 本人不可改首答',[await form.count(),await act('kReveal').count(),await main.locator('[name=message]').inputValue()],[0,0,'查本人订正']);
  await desk();
  await click('查看课堂第 1 轮');
  await endCase(caption+' · 从本人记录回教室',1);
 }

 async function publish(id,n){
  await has(id,'逐人完成后尚未揭晓',['原答 2/2 份','房内确认 2/2 处','已锁 2/2 房'],[...hidden,...secrets]);
  await click('统一揭晓');
  await has(id,'主持人重核本轮许可',['第 '+n+' 轮','全员和主持许可已核'],[...hidden,...secrets],panel);
  await click('确认统一揭晓');
  await has(id,'主持人收到统一决定',['本轮已统一揭晓',...projected],secrets);
  await click('投屏');
  await has(id,'投屏仅公共讲评',projected,[...secrets,'本人原答','原证字段','回看双线教材','复述原因']);
  await inspectPublic(id,'讲评后公共面板');
  await click('退出投屏');
  await click('甲房学员');
  await has(id,'甲只读本人原答与统一结果',['甲私人'+n,...projected],['乙私人','回看双线教材']);
  await click('主持人');
 }

 // R04 · 复用同一浏览器窗口。每个 fresh 都在独立场景最前，撤权、回访和领回期间不重置。
 const r4Home=key=>p.locator(`[data-a=home][data-id="${key}"]:visible`).first().click();
 const r4Private=['先验私答','重入锁答','未交草稿甲','课堂私答乙','本人原答 · 已锁定','复述原因','原证字段与时标','152000','162000','159000','156.999','153.999'];
 async function r4Clean(id,caption,root=main){
  const txt=(await read(root))+' '+(await root.ariaSnapshot());
  await check(id,'R04 '+caption+' · 显示及读屏不带旧答、未来轨或判据',
   [...hidden,...r4Private,'159秒下令','162秒确认','162秒生效'].filter(w=>txt.includes(w)),[]);
 }
 async function r4Expire(id,caption){
  await mark(id,'R04 '+caption+' · 撤销访问并在同窗重入');
  await act('access').first().click();
  await click('模拟撤销访问');
  await has(id,'R04 '+caption+' · 撤权后旧课和回执均被清退',['当前内容不可用'],['X06-AB','L@3','锁答','已交回执',...hidden,...r4Private]);
  await click('重新进入公开示例');
  await panel.waitFor({state:'hidden'});
 }
 async function r4Unavailable(id,caption){
  await has(id,'R04 '+caption+' · 异域同源题无权解锁',['同源练习暂不可用'],['第 1 轮','L@3','已交回执','甲房学员','已揭晓','个人 / a-1@1']);
  await r4Clean(id,caption);
  await check(id,'R04 '+caption+' · 无交卷、揭晓、原答或恢复控件',
   await main.locator('[data-a=kSubmit],[data-a=kRole],[data-a=kReveal],[data-a=kAgain],[data-a=kEvidence],[data-a=kEnd],[data-a=kRevise]').count(),0);
 }
 async function r4Desk(id,caption,progress){
  await act('access').first().click();
  await check(id,'R04 '+caption+' · 不能分享或查证',
     await panel.locator('[data-a=share],[data-a=verify],[data-a=svContinue],[data-a=svOutcome]').count(),0);
  await click('我的学院');
  await has(id,'R04 '+caption+' · 当前权限下不显示其他课次',[progress],['继续复习','查看个人第','查看课堂第','重开赛前计划',...hidden,...r4Private],panel);
  await close();
 }

 async function r4Guest(id,caption,detail=false){
  await r4Expire(id,caption);
  await r4Desk(id,caption+' · 访客','本空间暂无本人记录');
  await r4Home('M');
  await click('双线任务');
  await r4Unavailable(id,caption+' · 访客 M04');
  await r4Home('K');
  if(detail){
   await click('K 知识层');
   await main.locator('[data-a=kCriteria][data-id=K1]').click();
   await r4Clean(id,caption+' · 访客 K1 独立例',panel);
   await close();
   await main.locator('[data-a=kRoute][data-id=K1]').click();
  }else await click('个人练习');
  await r4Unavailable(id,caption+' · 访客 K04');
  await click('教练课堂');
  await r4Unavailable(id,caption+' · 访客 K05');
  await p.goBack();await r4Unavailable(id,caption+' · 访客退回 K04');
  await p.goForward();await r4Unavailable(id,caption+' · 访客前进 K05');
  await changeProfile('owner');
  await r4Clean(id,caption+' · 恢复本人许可');
  await p.goBack();await r4Clean(id,caption+' · 退旧入口');
 }
 async function r4Prefix(id,caption,source){
  await act('find').first().click();
  for(const [term,want] of [['１６２','本轮题面没有命中'],['危险','B 收到危险提示']]){
   await panel.locator('#term').fill(term);
   await click('查找');
   await has(id,'R04 '+caption+' · 只搜许可前缀 '+term,['仅搜本轮题面',want],[...hidden,...r4Private],panel);
  }
  await close();
  await click('到比赛库搜题面');
  await main.locator('input[name=term]').fill('152');
  await click('查询');
  await has(id,'R04 '+caption+' · 比赛库过滤后效',['本轮题面没有命中'],[...hidden,...r4Private]);
  await click('查题内片段');
  await has(id,'R04 '+caption+' · M04 原观察前缀',['镜头中心首次进入 B 区','距截止 11 秒','距截止 6 秒'],[...hidden,...r4Private]);
  await r4Clean(id,caption+' · 题内 M04');
  await click('回原题');
  await check(id,'R04 '+caption+' · 原题返回有效',new URL(p.url()).hash,'#'+source);
 }

 for(const [first,second] of [['甲','乙'],['乙','甲']])for(const old of [false,true]){
  const id='AC082',caption=`${first}先交 · ${old?'已有个人讲评':'无个人历史'}`;
  await fresh(old?'K04':'K05');
  await mark(id,'R04 '+caption+' · 同源课堂未揭');
  if(old){
   await fill('先验私答',1,'86');await commit(id,'R04 先验题','先验私答','86');
   await click('揭晓讲评');
   await click('查下令与完成的反例');await click('查 A 的原片段');
   await has(id,'R04 '+caption+' · 旧讲评与片段本来可见',projected);
   await click('回原题');await click('教练课堂');
  }
  await roomAnswer(id,first);
  await r4Guest(id,caption,old);
  await has(id,'R04 '+caption+' · 仅回原课原进度',['课堂 L@3 · 第 1 轮','已锁 1/2 房','原答 1/2 份','房内确认 1/2 处'],['先验私答',...hidden]);
  await r4Desk(id,caption,'已交回执 1 份');
  await click('个人练习');
  await has(id,'R04 '+caption+' · 跨个人入口须先确认放弃',['退出本轮练习','已交回执 1 份'],[...hidden,...r4Private],panel);
  await click('留在本轮');
  await click('统一揭晓');
  await has(id,'R04 '+caption+' · 未齐仍拒揭晓',['仍在等待确认','已锁 1/2 房'],hidden,panel);
  await close();await click('投屏');
  await inspectPublic(id,'R04 '+caption+' · 投屏等待');
  await r4Clean(id,caption+' · 公共投屏');
  await click('退出投屏');
  if(old)await r4Prefix(id,caption,'K05');
  if(first==='甲'){
   await click('放弃本轮');await click('确认放弃');
   await has(id,'R04 '+caption+' · 合法放弃后不再收卷',['本轮已结束','已交回执 1 份'],['统一揭晓','锁定本次答案',...hidden]);
  }else{
   await roomAnswer(id,second);
   await publish(id,1);
   await has(id,'R04 '+caption+' · 主持合法揭晓后原结果可见',['本轮已统一揭晓',...projected]);
  }
  await desk();await click('继续复习');
  if(old){
   await has(id,'R04 '+caption+' · 原许可下重读本人旧答',['个人 / a-1@1','先验私答','信心 86%',...projected],['锁定本次答案']);
  }else{
   await has(id,'R04 '+caption+' · 首次进入个人须另答',['你的方案','第 1 轮','149 秒所列事件后冻结'],hidden);
   await fill('重入锁答');await commit(id,'R04 本人首次','重入锁答');await click('揭晓讲评');
  }
  await click('回看双线教材');
  await has(id,'R04 '+caption+' · 恢复 M04 后轨',['原教材后轨',...projected]);
 }

 for(const old of [false,true]){
  const id='AC080',caption='个人已锁未揭 · '+(old?'已有课堂讲评':'无课堂历史');
  await fresh(old?'K05':'K04');
  await mark(id,'R04 '+caption+' · 个人未揭限制课堂');
  if(old){
   await roomAnswer(id,'乙');await roomAnswer(id,'甲');await publish(id,1);
   await click('个人练习');
  }
  await fill('重入锁答',2,'34');await commit(id,'R04 个人锁定','重入锁答','34');
  await r4Guest(id,caption,old);
  await has(id,'R04 '+caption+' · 原回执只读',['个人 / a-1@1','等待揭晓','已锁答'],['锁定本次答案',...hidden,...r4Private]);
  await r4Desk(id,caption,'本人已锁答');
  await click('教练课堂');
  await has(id,'R04 '+caption+' · 不能借教室解锁',['本轮尚未结束'],['确认放弃并离开','投屏',...hidden],panel);
  await close();
  await r4Prefix(id,caption,'K04');
  await click('揭晓讲评');
  await has(id,'R04 '+caption+' · 本人讲评恢复',['重入锁答','信心 34%',...projected]);
  await click('教练课堂');
  if(old){
   await click('投屏');
   await has(id,'R04 '+caption+' · 合法恢复课堂公共讲评',['退出投屏',...projected],['重入锁答','甲私人','乙私人']);
   await click('退出投屏');
  }else{
   await has(id,'R04 '+caption+' · 另开课堂仍冻结',['原答 0/2 份','第 1 轮'],hidden);
   await click('放弃本轮');await click('确认放弃');
   await desk();await click('查看个人第 1 轮');
   await has(id,'R04 '+caption+' · 本人历史回到原答',['重入锁答','信心 34%',...projected]);
  }
 }

 for(const page of ['K04','K05']){
  const id=page==='K04'?'AC080':'AC082';
  await fresh(page);
  await mark(id,'R04 '+page+' · 开题未锁即撤权限');
  if(page==='K04')await fill('未交草稿甲',2,'31');
  await r4Guest(id,page+' 未交');
  if(page==='K04'){
   await check(id,'R04 未交旧草稿和信心已清退，恢复原轮空表',[await field('reason').inputValue(),await field('confidence').inputValue(),await form.locator('[type=checkbox]:checked').count()],['','',0]);
   await click('放弃本次');
  }else{
   await has(id,'R04 未交课堂仍保原名册和课次',['原答 0/2 份','已锁 0/2 房','第 1 轮'],hidden);
   await click('放弃本轮');
  }
  await click('确认放弃');
  await has(id,'R04 '+page+' · 合法放弃可结束空轮',['本轮已结束','已交回执 0 份'],hidden);
  await click(page==='K04'?'教练课堂':'个人练习');
  await has(id,'R04 '+page+' · 另一任务可以开始',['第 1 轮','149 秒所列事件后冻结'],hidden);
 }

 // 另核最快捷的公开复习和教甲公开工作区。两者都能回到自己的未揭题。
 for(const guest of [true,false]){
  const id='AC005',caption=guest?'访客公开':'教甲公开';
  await fresh('K01');
  await changeProfile(guest?'guest':'blank');
  await main.locator('[data-a=svIdentity][data-id=demo]').click();
  await click('个人练习');
  await fill('重入锁答',1,'58');
  await commit(id,'R04 '+caption,'重入锁答','58');
  await r4Expire(id,caption);
  if(guest){
   await has(id,'R04 访客失权 · 匿名域与旧访客分离',['匿名 · 公开'],['公开个人 / p-1@1','重入锁答'],p.locator('.context'));
   await r4Home('K');await click('个人练习');await r4Unavailable(id,'匿名未重验');
   await changeProfile('guestPublic');
  }else{
   await r4Home('K');await click('个人练习');
   await r4Unavailable(id,caption+' · 访客无权');
   await changeProfile('owner');await click('个人练习');
   await r4Unavailable(id,caption+' · 教学 W 不能代开');
   await changeProfile('blank');await main.locator('[data-a=svIdentity][data-id=demo]').click();
  }
  await has(id,'R04 '+caption+' · 原空间保留待揭回执',['公开个人 / p-1@1','等待揭晓'],[...hidden,...r4Private]);
  await click('揭晓讲评');
  await has(id,'R04 '+caption+' · 只有原受理主体可主动恢复',['重入锁答','信心 58%',...projected]);
  if(guest){
   await r4Expire(id,'访客已揭再撤销');
   await r4Home('K');await click('个人练习');await r4Unavailable(id,'匿名不可复读旧讲评');
   await changeProfile('guestPublic');await click('个人练习');
   await has(id,'R04 重验访客许可后才回到已揭本人答卷',['重入锁答','信心 58%','公开个人 / p-1@1',...projected],['锁定本次答案']);
  }
 }

 for(const [first,second] of [['甲','乙'],['乙','甲']]){
  const id='AC082';
  await fresh('K05');
  await mark(id,first+'先交 · 公开合成复习');
  await has(id,'空课次',['第 1 轮','原答 0/2 份','房内确认 0/2 处','已锁 0/2 房'],hidden);
  await roomAnswer(id,first);
  await has(id,'只锁一房',['原答 1/2 份','房内确认 1/2 处','已锁 1/2 房'],[...hidden,...secrets]);
  await click('统一揭晓');
  await has(id,'提前揭晓被拦',['仍在等待确认','不得提前揭晓','已锁 1/2 房'],[...hidden,...secrets],panel);
  await close();
  await click('投屏');
  await has(id,'投屏早揭失败不见私答',['等待主持人统一揭晓'],[...hidden,...secrets]);
  await inspectPublic(id,'未揭投屏面板');
  await click('退出投屏');
  await roomAnswer(id,second);
  await click('模拟乙失去讲评许可');
  await click('统一揭晓');
  await has(id,'齐卷但有人失权不揭',['共同讲评暂不可用','尚缺全员许可'],[...hidden,...secrets],panel);
  await close();
  await click('重新核验全员许可');
  await publish(id,1);
  if(first==='甲'){
   await click('另开一轮复习');
   await click('放弃本轮');await click('确认放弃');
   await act('back').click();
   await button('回最新一轮').waitFor();
   await has(id,'已讲评旧轮只读',['第 1 轮','已交回执 2 份','已完成讲评','不可补交'],[...hidden,...secrets,'锁定本次答案']);
  }
 }

 const endId='AC083';
 const endCase=async(page,receipts)=>{
  await has(endId,page+' · 旧轮只见结束与回执',['第 1 轮','本轮已结束','已交回执 '+receipts+' 份'],[...hidden,...secrets,'149 秒','等待揭晓','统一揭晓','锁定本次答案','揭晓讲评']);
  await check(endId,page+' · 不挂载提交或揭晓动作',await main.locator('[data-a=kSubmit],[data-a=kReveal],[data-a=kRole]').count(),0);
 };
 for(const [first,second] of [['甲','乙'],['乙','甲']]){
  await fresh('K05');await mark(endId,first+'先交 · 班级放弃后个人再讲评');
  await roomAnswer(endId,first);
  await click('放弃本轮');
  await has(endId,'确认放弃范围',['课堂 L@3 · 第 1 轮','已交回执 1 份','两房本轮'],secrets,panel);
  await click('取消');
  await has(endId,'取消没有结束课堂',['已锁 1/2 房']);
  await click('放弃本轮');
  await click('确认放弃');
  await endCase('主持',1);
  await click('转个人练习');
  await fill('个人单练',3);
  await commit(endId,'个人','个人单练');
  await click('揭晓讲评');
  await main.locator('[name=message]').fill('查本人订正');await click('保存订正');
  await has(endId,'个人按独立答卷揭晓',['个人单练',...projected],secrets.filter(v=>v==='甲私人'||v==='乙私人'));
  await act('back').click();
  await button('转个人练习').waitFor();
  await endCase('从个人退回旧课',1);
  await desk();
  await has(endId,'S02 教学记录只显示旧课终态',['课堂 L@3 · 第 1 轮 · 已结束 · 已交回执 1 份'],['甲私人','乙私人',...hidden],panel);
  await click('查看课堂第 1 轮');
  await endCase('从本人历史重看',1);
  await recheckClass(first+'先交后换人','guest');
  await recheckClass(first+'先交后换域','blank');
  await click('另开一轮复习');
  await has(endId,'新轮新号，旧凭据不抵扣',['第 2 轮','原答 0/2 份','房内确认 0/2 处','已锁 0/2 房'],[...secrets,...hidden]);
  await roomAnswer(endId,second,2);
  await click('统一揭晓');
  await has(endId,'旧轮同人回执无效',['仍在等待确认','已锁 1/2 房'],hidden,panel);
  await close();
  await roomAnswer(endId,first,2);
  await publish(endId,2);
  await desk();
  await click('查看课堂第 1 轮');
  await endCase('新课讲评后回旧课',1);
  await has(endId,'旧课顶栏重读对应终态',['已结束'],['已揭晓','149 秒冻结'],p.locator('.context'));
 }

 await fresh('K04');
 await mark(endId,'个人未交放弃');
 await fill('原草稿',2,'99');
 await click('放弃本次');
 await click('确认放弃');
 await endCase('个人',0);
 await checkAway(endId,'guest','个人放弃后换人');await changeProfile('owner');
 await desk();await click('查看个人第 1 轮');await endCase('个人放弃后本人历史',0);
 await checkAway(endId,'blank','个人放弃后换域');await changeProfile('owner');
 await click('个人练习');await endCase('个人放弃后重验本人',0);
 await click('回知识目录');await click('个人练习');
 await endCase('个人重进',0);
 await click('另开一轮复习');
 await has(endId,'个人重做仍属复习',['第 2 轮','合成复习'],['原草稿',...hidden]);
 await check(endId,'个人草稿与信心不继承',[await field('reason').inputValue(),await field('confidence').inputValue(),await form.locator(':checked[type=checkbox]').count()],['','',0]);

 const blind='AC080',route='AC005',proof='AC081';
 await fresh('K01');
 await mark(route,'知识问题进入个人练习');
 await click('两线怎样兼顾？');
 await has(route,'同版同席冻结',['个人练习','X06-AB@1','合成复习','甲席独控','不限交卷时间','149 秒所列事件后冻结'],hidden);
 await mark(blind,'两项计时及前缀核验');
 await has(blind,'严格截止及待办窗交集',['严格早于 160 秒','距截止 11 秒','严格早于 155 秒','距截止 6 秒','两项待办重叠 11 秒','不证明操作实际并行'],hidden);
 await check(blind,'事件前缀与顺序',await main.locator('.k-events b').allTextContents(),['140 秒','144 秒','146 秒','149 秒']);
 await noFuture(blind,'开题未见后效或标尺');
 await submit.click();
 await check(blind,'首次空交聚焦勾选依据',await focus(),'signal');
 await fill('   ',1,'');
 await submit.click();
 await check(blind,'空白理由被拒',await focus(),'reason');
 await field('reason').fill('沿两条待办核生效');
 for(const value of ['', '0.5','101']){
  await field('confidence').fill(value);
  await submit.click();
  await check(blind,'非法信心 '+(value||'空值')+' 不写答卷',[await focus(),await panel.isVisible()],['confidence',false]);
 }
 await field('confidence').fill('0');
 await submit.click();
 await has(blind,'信心零有效，等待确认',['信心 0%','沿两条待办核生效'],hidden,panel);
 await close();
 await check(blind,'Esc 退回编辑',[await field('reason').inputValue(),await field('confidence').inputValue(),await submit.evaluate(e=>e===document.activeElement)],['沿两条待办核生效','0',true]);
 async function search(prefix){
  await mark(blind,prefix+' · 跨域搜索后效');
  await act('find').first().click();
  for(const [term,want] of [['162','本轮题面没有命中'],['危险','B 收到危险提示']]){
   await panel.locator('#term').fill(term);
   await click('查找');
   await has(blind,prefix+' · S01 '+term,['仅搜本轮题面',want],hidden,panel);
  }
  await close();
  await desk();
  await has(blind,prefix+' · S02 裁去同源学习记录',[prefix==='锁前'?'本人未交':'本人已锁答','其他学习记录暂不可读'],[...hidden,'继续复习'],panel);
  await close();
  await click('到比赛库搜题面');
  await has(blind,prefix+' · M01 仅本题',['比赛库 · 题内检索','仅搜本轮题面'],[...hidden,'FG-01','复盘报告']);
  await main.locator('input[name="term"]').fill('162');
  await click('查询');
  await has(blind,prefix+' · M01 拒绝越界',['本轮题面没有命中'],hidden);
  await click('清空');
  await has(blind,prefix+' · 清空恢复前缀',['向 B 下令撤离'],hidden);
  await click('查题内片段');
  await has(blind,prefix+' · M04 只给本人轨',['149 秒','镜头中心首次进入 B 区'],[...hidden,'复盘报告']);
  await noFuture(blind,prefix+' · M04 辅助名称');
  await click('回原题');
 }

 await search('锁前');
 await check(blind,'返回仍保留未交草稿',[await field('reason').inputValue(),await field('confidence').inputValue(),await form.locator('[type=checkbox]:checked').count()],['沿两条待办核生效','0',5]);
 await click('教练课堂');
 await has(blind,'换任务须先确认放弃',['退出本轮练习','个人练习','草稿'],hidden,panel);
 await close();
 await commit(blind,'个人','沿两条待办核生效','0');
 await search('锁后');
 await has(blind,'锁定后未揭晓仍然等待',['已锁答','等待揭晓'],hidden);
 await click('教练课堂');
 await has(blind,'已交无法借换任务绕开限制',['本轮尚未结束'],['确认放弃并离开',...hidden],panel);
 await close();
 await mark(proof,'已有个人回执，主动揭晓');
 await click('揭晓讲评');
 await has(proof,'按教材核 A、B 与联合结果',['A · 159 秒下令',...projected,'未达标 · 0/1','不能证明看到或辨认','缺轨也不能断言走神']);
 await has(route,'本人原答与误因',['本人原答 · 已锁定','信心 0%','沿两条待办核生效','156.999 秒','153.999 秒','缺少生效证明']);
 await main.locator('textarea[name=message]').fill('改为核对反馈');
 await click('保存订正');
 await has(route,'另存订正不改首答',['改为核对反馈','沿两条待办核生效','信心 0%']);
 await click('查下令与完成的反例');
 await has(route,'K02 原题反例',['下令在截止前就算完成吗','只以下令为准','A · 159 秒下令',...projected]);
 await click('查 A 的原片段');
 await has(route,'M04 原题原席追溯',['原教材后轨','镜头回到 A','A 同根续产确认',...projected]);
 await main.locator('summary').filter({hasText:'原证字段与时标'}).click();
 await has(proof,'同根命令与终点分别查毫秒值',['vision.receipts 144000','action.order_ms 146000','act.terminal 152000','action.order_ms 159000','act.terminal 162000']);
 await click('撤去 A 反馈');
 async function gap(page){
  await has(proof,page+' · 缺 A 终点保留 A 令与 B，联合待核',['A · 159 秒下令','确认待核','待核 · 无同根确认','覆盖 0/1',projected[0]],['162 秒','晚 2 秒','162000','确认却晚到','未达标 · 0/1']);
 }
 await gap('M04');
 await act('back').click();
 await button('查 A 的原片段').waitFor();
 await gap('K02');
 await check(route,'退回 K02 原焦点',await p.locator(':focus').innerText(),'查 A 的原片段');
 await act('back').click();
 await button('核对复测资格').waitFor();
 await gap('K04');
 await check(route,'退回原题原焦点',await p.locator(':focus').innerText(),'查下令与完成的反例');


 await checkAway(proof,'blank','撤 A 后切换本人空间');
 await changeProfile('owner');
 await click('个人练习');
 await gap('重验教学许可后的本人讲评');
 await has(blind,'同一人同号只读原文',['个人 / a-1@1','沿两条待办核生效','信心 0%','已另存 · 改为核对反馈'],['锁定本次答案']);
 await check(blind,'同号无输入原答控件',[await form.count(),await act('kReveal').count()],[0,0]);

 await checkAway(proof,'guest','撤 A 后切到访客');
 await main.locator('[data-a=svIdentity][data-id=demo]').click();
 await click('个人练习');
 await has(blind,'访客公开示例与本人旧轮分离',['公开个人练习','第 1 轮'],['个人 / a-1@1','改为核对反馈','沿两条待办核生效',...hidden]);
 await fill('访客只读公开材料',2,'41');
 await commit(blind,'访客','访客只读公开材料','41');
 await click('揭晓讲评');
 await has(blind,'访客有独立编号与原答',['公开个人 / p-1@1','访客只读公开材料','信心 41%'],['个人 / a-1@1','沿两条待办核生效']);
 await gap('公开空间共用教材仍缺证');
 await check(proof,'访客的公开复习不能替教学 W 补证',await act('kEvidence').count(),0);
 await click('教练课堂');
 await has(endId,'公开课不继承教学 W 课堂',['课堂 公开示范','原答 0/2 份'],['L@3','个人单练']);
 await click('放弃本轮');await click('确认放弃');
 await changeProfile('owner');
 await desk();
 await click('继续复习');
 await has(blind,'从本人旧入口重读同一答卷',['个人 / a-1@1','沿两条待办核生效','信心 0%'],['访客只读公开材料','公开个人 / p-1@1','信心 41%']);
 await gap('访客切回后本人历史');
 await click('回看双线教材');await gap('重新进入原教材');
 await click('回原题');await gap('按原题返回');

 await click('补回 A 反馈并重核');
 await has(proof,'重取后复核两条反馈',['A · 159 秒下令',...projected,'未达标 · 0/1']);
 await click('159.5 秒确认');
 await has(proof,'另题早 500ms 通过，原轨不变',['提前 0.5 秒，按时，联合达标',...projected]);
 await click('160 秒确认');
 await has(proof,'等时未达，原轨不变',['恰好等时，未按时，联合未达标',...projected]);
 await click('核对复测资格');
 await has(route,'已见同源只复习，无异局不作迁移',['迁移未测','没有合格异局','同系列','不据此晋级'],[],panel);
 await close();
 await click('教练课堂');
 await has(route,'已看个人讲评的学员回到课堂，另核本轮',['课堂 L@3','合成复习','原答 0/2 份'],hidden);
 await p.goBack();
 await has(route,'同轮号的个人历史不能恢复答案',['课堂 L@3','房内确认 0/2 处'],hidden);
 await close();
 await click('乙房学员');
 await fill('乙的未交草稿',2);
 await click('主持人');
 await click('乙房学员');
 await check(route,'换演示视角清未交私答',[await field('reason').inputValue(),await field('confidence').inputValue()],['','']);
 await fill('远程操作不抢控制',2);
 await click('查题内片段');await noFuture(route,'乙独答中去片段');
 await inspectPublic(route,'乙房片段',false);
 await click('回原题');
 await check(route,'本人同轮返回保留草稿',await field('reason').inputValue(),'远程操作不抢控制');
 await commit(route,'乙','远程操作不抢控制');
 await click('主持人');
 await roomAnswer(route,'甲');
 await click('统一揭晓');
 await click('确认统一揭晓');
 await click('乙房学员');
 await has(route,'乙核另解条件及同一公开结果',['先远程续办 A 须能远程操作','还留有 B 复查窗','远程操作不抢控制',...projected],['甲私人']);

 await inspectPublic(route,'乙房揭晓后',false);
 await click('投屏');await screenHistory('AC082');await click('退出投屏');
 await has(route,'退出投屏只回主持讲评',['本轮已统一揭晓',...projected],['远程操作不抢控制',...secrets]);

 await mark(proof,'先揭晓再撤证 · 个人和全班重取同一教材');
 await click('个人练习');
 await click('撤去 A 反馈');
 await gap('已揭晓后的个人旧题');
 await checkAway(proof,'guest','两房揭晓后撤 A 并换人');
 await changeProfile('owner');
 await click('教练课堂');
 await gap('两房同轮重验');
 await has('AC082','主持人看原课堂回执，不重置空轮',['第 1 轮','原答 2/2 份','本轮已统一揭晓'],['乙的未交草稿','远程操作不抢控制','沿两条待办核生效','锁定本次答案']);
 await click('投屏');await gap('投屏公开讲评');
 await inspectPublic('AC082','投屏撤证后');
 await click('退出投屏');await click('乙房学员');
 await gap('乙独立原答保留，讲评按撤证后重算');
 await has('AC082','乙已锁答卷不重发新号',['L@3 / cb-1@1','远程操作不抢控制'],['甲私人','锁定本次答案']);
 await click('主持人');await click('个人练习');
 await click('补回 A 反馈并重核');
 await click('教练课堂');await click('投屏');
 await has(proof,'补证后投屏按当前来源重算',projected,['确认待核','本人原答',...sensitive]);
 await click('退出投屏');
 await mark(blind,'本人第 1 轮已揭晓，再开新一轮');
 await click('个人练习');await click('另开一轮复习');
 await has(blind,'本人复习新轮不可读旧题',['个人练习 · 第 2 轮','149 秒所列事件后冻结'],[...hidden,'沿两条待办核生效']);
 await fill('第二轮另解',4,'29');await commit(blind,'个人第二轮','第二轮另解','29');
 await click('揭晓讲评');
 await has(blind,'新轮新号作答',['个人 / a-2@1','第二轮另解','信心 29%'],['沿两条待办核生效','个人 / a-1@1']);
 await desk();await click('查看个人第 1 轮');
 await has(endId,'旧轮已讲评，不因另开新轮而重开',['第 1 轮','已完成讲评','已交回执 1 份'],['第二轮另解','锁定本次答案','揭晓讲评']);
 await click('回最新一轮');
 await has(blind,'按当前题号回最新本人答卷',['个人 / a-2@1','第二轮另解','信心 29%'],['锁定本次答案','沿两条待办核生效']);

 // 从冷开标题开始，仅键盘交一份原答，再试订正与早期撤权。
 await fresh('K04');
 await mark(blind,'键盘独答 · 信心 100');
 const kb=key=>p.keyboard.press(key);
 async function tabTo(selector){
  const target=p.locator(selector).first();
  for(let i=0;i<55;i++){
   if(await target.evaluate(el=>el===document.activeElement))return;
   await kb('Tab');
  }
  assert.fail('Tab 未到达 '+selector);
 }
 await tabTo('input[value="A140"]');await kb('Space');
 await tabTo('input[value="A"]');await kb('Space');
 await kb('Tab');await kb('Space');
 await tabTo('select[name="choice"]');await kb('1');
 await check(blind,'键盘选择次序',await field('choice').inputValue(),'先核 B，留出 A 的切回时间');
 for(const [name,value]of Object.entries({reason:'需核实反馈',check:'查两条生效记录',defer:'其他操作',exit:'撤销有冲突的任务',confidence:'100'})){
  await tabTo('[name="'+name+'"]');
  await p.keyboard.insertText(value);
 }
 await tabTo('form[data-a=kSubmit] button[type=submit]');await kb('Enter');
 await has(blind,'键盘确认层',['需核实反馈','信心 100%'],hidden,panel);
 await tabTo('[data-a=kConfirm]');await kb('Enter');
 await has(blind,'键盘锁答',['等待揭晓'],hidden);
 await tabTo('[data-a=kReveal]');await kb('Enter');
 await has(blind,'键盘讲评',['需核实反馈','信心 100%',...projected]);
 await act('access').first().click();await click('模拟撤销访问');
 await has(blind,'撤权清题与私答',['不可用'],['需核实反馈','信心 100%','X06-AB',...hidden]);
 await p.goBack();
 await has(blind,'撤权后退无旧课',['不可用'],['需核实反馈','信心 100%','X06-AB',...hidden]);

 for(const page of ['K04','K05']){
  const id=page==='K04'?blind:'AC082';
  await fresh(page);
  await mark(id,'大字和文字优先复看 · '+width);
  await act('access').first().click();
  await click('大字');await click('优先文字');await close();
  const region=main.locator('#k-lesson');
  const issues=await region.locator('button,summary,input,select,textarea').evaluateAll(nodes=>nodes.flatMap(el=>{
   const b=el.getBoundingClientRect();
   return b.width&&b.height&&(b.width<43.99||b.height<43.99||b.left<0||b.right>innerWidth+0.01)?[[el.outerHTML.slice(0,80),b.width,b.height]]:[];
  }));
  await check(id,'正文控件至少 44 × 44，无遮挡外溢',issues,[]);
  await check(id,'页面无水平滚动',await main.evaluate(el=>el.ownerDocument.documentElement.scrollWidth),width);
  await has(id,'文字仍有任务及时限',['距截止 11 秒','距截止 6 秒','镜头中心首次进入 B 区'],hidden);
 }

 // 整审退回 · 所有首错都必须能关联到当前可见提示。仅聚焦不足以通过。
 async function verifyError(root,id,label,key,text){
  const got=await root.evaluate((form,key)=>{
   const fields=[...form.querySelectorAll('[name]')].filter(n=>n.name===key);
   const description=fields[0]?.getAttribute('aria-describedby')||'';
   const error=description&&document.getElementById(description);
   return {
    focus:document.activeElement===fields[0],
    invalid:fields.length>0&&fields.every(n=>n.getAttribute('aria-invalid')==='true'),
    linked:!!error&&form.contains(error)&&fields.every(n=>n.getAttribute('aria-describedby')===description),
    alert:error?.role||'',live:error?.ariaLive||'',visible:error?.innerText?.trim()||'',
    pending:form.querySelectorAll('[aria-invalid=true]:not([name="'+key+'"])').length
   };
  },key);
  await check(id,'首错 · '+label,got,{focus:true,invalid:true,linked:true,alert:'alert',live:'assertive',visible:text,pending:0});
 }
 await fresh('K04');
 await mark('AC080','整审退回 · 个人信心越界');
 await fill('先保两线',2,'101');
 await submit.click();
 await verifyError(form,'AC080','信心 101 即时播报并关联','confidence','请填写 0 至 100 之间的整数信心');
 async function verifyPrompt(root,id,label,text){
  const box=root.getByRole('alert').filter({hasText:text});
  const sight=await box.evaluate(el=>{
   const b=el.getBoundingClientRect(),f=document.activeElement.getBoundingClientRect();
   const visible=(node,r)=>r.height>0&&r.top>=0&&r.bottom<=innerHeight&&r.left>=0&&r.right<=innerWidth&&
     node.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2));
   return [visible(el,b),visible(document.activeElement,f),el.ariaAtomic];
  });
  await check(id,'首错 · '+label+' · 提示与焦点均未遮挡，只有一条即时提示',
   [sight,await root.getByRole('alert').filter({hasText:/\S/}).count(),await p.locator('#toast').isVisible(),await panel.isVisible()],
   [[true,true,'true'],1,false,false]);
 }
 async function clearError(root,id,label){
  await check(id,'首错 · '+label+' · 提示和关联均清除',[
   await root.locator('[aria-invalid=true],[aria-describedby^="lesson-error-"]').count(),
   await root.locator('[role=alert]').filter({hasText:/\S/}).count()
  ],[0,0]);
 }
 const confidenceIssue='请填写 0 至 100 之间的整数信心';
 await verifyPrompt(form,'AC080','信心 101',confidenceIssue);
 // 旧轻提示 4500 毫秒后消失。本次不再提交，也不改错，观察其后是否仍可读。
 await p.keyboard.press('Tab');
 await p.waitForTimeout(4700);
 await check('AC080','首错 · 移开焦点并等待超过 4.5 秒仍有说明',
   [await form.getByRole('alert').filter({hasText:confidenceIssue}).isVisible(),await field('confidence').inputValue()],[true,'101']);
 await p.keyboard.press('Shift+Tab');
 await verifyError(form,'AC080','重新聚焦仍可读','confidence',confidenceIssue);
 for(const value of ['','-1','0.5','1e2','100.1','101']){
  await field('confidence').fill(value);
  await submit.click();
  await verifyError(form,'AC080','信心 '+(value||'空值')+' 仍不合法','confidence',confidenceIssue);
 }
 await click('查题内片段');await click('回原题');
 await check('AC080','首错 · 题内回查后仍按本人草稿显示',[
  await field('reason').inputValue(),await field('confidence').inputValue(),await field('confidence').getAttribute('aria-invalid'),
  await form.getByRole('alert').filter({hasText:confidenceIssue}).count()],['先保两线','101','true',1]);
 await field('reason').fill('   ');
 await check('AC080','首错 · 编辑其他项未抹去原提示',
  await form.getByRole('alert').filter({hasText:confidenceIssue}).count(),1);
 await submit.click();
 await verifyError(form,'AC080','重交按文序改报理由','reason','请填写选择理由或缺失依据');
 await verifyPrompt(form,'AC080','首错变为理由','请填写选择理由或缺失依据');
 await field('reason').fill('先保两线');
 await clearError(form,'AC080','理由补回');
 await submit.click();
 await verifyError(form,'AC080','再次重交仍拦截越界信心','confidence',confidenceIssue);
 await field('confidence').fill('100');
 await clearError(form,'AC080','信心改成 100');
 await commit('AC080','首错 · 纠正后重交','先保两线','100');
 await click('揭晓讲评');
 const revise=main.locator('form[data-a=kRevise]'),message=revise.locator('textarea');
 await message.fill('   ');await click('保存订正');
 await verifyError(revise,'AC081','空白订正','message','先写下你的订正');
 await verifyPrompt(revise,'AC081','空白订正','先写下你的订正');
 await message.fill('区分下令和确认');
 await clearError(revise,'AC081','补写订正');
 await click('保存订正');
 await has('AC081','首错 · 纠正后订正另存保留原答',['先保两线','信心 100%','已另存 · 区分下令和确认'],['先写下你的订正']);
 await message.fill('');await click('保存订正');
 await verifyError(revise,'AC081','已有订正再次改空','message','先写下你的订正');
 await changeProfile('guest');
 await has('AC081','首错 · 访客不见原答、订正或错误',['空工作区'],['先保两线','区分下令和确认','先写下你的订正']);
 await changeProfile('owner');
 await click('个人练习');
 await check('AC081','首错 · 本人重验只恢复已保存订正',await message.inputValue(),'区分下令和确认');
 await clearError(revise,'AC081','换人后重验');

 await fresh('K04');
 await mark('AC080','整审退回 · 逐项空交并更正');
 for(const [key,error,value] of [
  ['signal','请勾选可见依据'],['todo','请勾选待办'],['choice','请选择行动次序'],
  ['reason','请填写选择理由或缺失依据','缺反馈'],['check','请填写如何复查，何时切回','立即检查'],
  ['defer','请填写可延后的任务','稍后补查'],['exit','请填写撤销方案的条件与保底动作','不可达时保底'],
  ['confidence',confidenceIssue,'0']
 ]){
  if(value&&key!=='confidence')await field(key).fill('  ');
  await submit.click();
  await verifyError(form,'AC080',key+' 首个错误',key,error);
  await verifyPrompt(form,'AC080',key,error);
  if(value)await field(key).fill(value);
  else if(key==='choice')await field(key).selectOption({index:1});
  else await field(key).last().check();
  await clearError(form,'AC080',key+' 修正');
 }
 await submit.click();await has('AC080','首错 · 更正最后一项后才可确认',['缺反馈','稍后补查','信心 0%'],hidden,panel);
 await close();
 await field('confidence').fill('101');
 await submit.click();
 await verifyError(form,'AC080','撤权前重现错误','confidence',confidenceIssue);
 await act('access').first().click();await click('模拟撤销访问');
 await has('AC080','首错 · 失权即清提示和草稿',['当前内容不可用'],['缺反馈',confidenceIssue]);
 await check('AC080','首错 · 失权无草稿表单、错误节点或旧焦点',[
  await form.count(),await p.locator('.lesson-error').count(),await p.locator(':focus[name="confidence"]').count()],[0,0,0]);
 await click('重新进入公开示例');await changeProfile('owner');
 await clearError(form,'AC080','失权重入');
 await check('AC080','首错 · 回原轮次后无跨授权草稿和提示',[
   await field('confidence').inputValue(),await field('reason').inputValue(),await form.locator('input:checked').count()],['','',0]);

 await fresh('K05');
 await mark('AC082','整审退回 · 课堂首错不能跨席');
 await click('甲房学员');
 await fill('甲临时答案',1,'101');await submit.click();
 await verifyError(form,'AC082','甲席信心','confidence',confidenceIssue);
 await verifyPrompt(form,'AC082','甲席信心',confidenceIssue);
 await click('乙房学员');
 await clearError(form,'AC082','换乙房');
 await check('AC082','首错 · 乙房不继承甲席草稿',[await field('reason').inputValue(),await field('confidence').inputValue()],['','']);
 await fill('乙原答',2,'101');await submit.click();
 await verifyError(form,'AC082','乙席信心','confidence',confidenceIssue);
 await field('confidence').fill('0');
 await clearError(form,'AC082','乙席更正');
 await commit('AC082','首错 · 乙房更正后重交','乙原答','0');
 await click('主持人');
 await has('AC082','首错 · 仅计乙卷',['已锁 1/2 房','原答 1/2 份'],[confidenceIssue,'甲临时答案','乙原答']);
 await click('甲房学员');
 await clearError(form,'AC082','回甲席');
 await check('AC082','首错 · 甲旧草稿没有复活',[await field('reason').inputValue(),await field('confidence').inputValue()],['','']);

 // 第八版 · 本人复习的来处与答题状态必须在同一轮连续核实。
 const exButton=panel.locator('[data-a=svContinue][data-id=exercise]');
 const exSlot=panel.locator('#svAt-exercise');
 const exOpen=()=>panel.locator('details[open]').evaluateAll(nodes=>nodes.map(n=>n.id).sort());
 const noteBox=panel.locator('#svNote');
 async function returnedExercise(label){
  await panel.waitFor({state:'visible'});
  await exButton.waitFor({state:'visible'});
  await p.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done()))));
  await check(blind,'R5/R6 '+label+' · 回到底页本人原行且不重放私注',
    [new URL(p.url()).hash,await panel.locator('#ptitle').innerText(),await noteBox.inputValue(),await exOpen()],
    ['#K01','我的学院','',['svAt-exercise','svAt-knowledge']]);
  await has(blind,'R5/R6 '+label+' · 确为本人题三的曝光详情',
   ['本人的 X06-AB · 题三','149 秒冻结','只复习'],['本次私注','两线检查','锁定本次答案'],exSlot);
  const readings=await exButton.evaluate(b=>{
   const wrap=b.closest('.sv-row'),slot=wrap.querySelector('details'),dialog=b.closest('dialog');
   const f=b.getBoundingClientRect(),h=dialog.querySelector('.panel-head').getBoundingClientRect();
   const r=wrap.getBoundingClientRect(),v=dialog.getBoundingClientRect(),s=getComputedStyle(b);
   const pad=parseFloat(s.outlineWidth)+parseFloat(s.outlineOffset);
   const top=Math.max(0,h.bottom,v.top),bottom=Math.min(innerHeight,v.bottom);
   return {
    slot:slot?.id,open:slot?.open,detail:!!slot.querySelector('p')?.getClientRects().length,
    focused:document.activeElement===b,hit:b.contains(document.elementFromPoint((f.left+f.right)/2,(f.top+f.bottom)/2)),
    ring:s.outlineStyle!=='none'&&parseFloat(s.outlineWidth)>0&&f.left-pad>=Math.max(0,v.left)&&f.right+pad<=Math.min(innerWidth,v.right)&&f.top-pad>=top&&f.bottom+pad<=bottom,
    row:r.height>bottom-top||(r.top>=top&&r.bottom<=bottom)
   };
  });
  await check(blind,'R5/R6 '+label+' · 详情、焦点、命中及边界同验',readings,
   {slot:'svAt-exercise',open:true,detail:true,focused:true,hit:true,ring:true,row:true});
 }
 await fresh('K01');
 await mark(blind,'R5/R6 只开知识槽，直接点继续复习，信心首错后尝试后退');
 await desk();
 await panel.locator('#svAt-knowledge summary').click();
 await noteBox.fill('本次私注');
 await check(blind,'R5/R6 进入前仅展开他行，题三折叠可直接进入',
  [await exOpen(),await exButton.isVisible(),await noteBox.inputValue()],[['svAt-knowledge'],true,'本次私注']);
 await exButton.click();
 await has(blind,'R5/R6 K04 题三同版已见，未提交不填旧答',
  ['X06-AB@1','题三 · 已见，只复习','第 1 轮','149 秒所列事件后冻结'],['本次私注',...hidden]);
 await check(blind,'R5/R6 进入时没有代填或锁答',[await field('reason').inputValue(),await field('confidence').inputValue(),await form.locator('input:checked').count()],['','',0]);
 await fill('两线检查',2,'101');
 await submit.click();
 await verifyError(form,blind,'R5/R6 来自个人复习的 101','confidence',confidenceIssue);
 await p.goBack();
 await has(blind,'R5/R6 未交先拦截离开',['退出本轮练习？','留在本轮','确认放弃并离开'],['继续复习','本次私注',...hidden],panel);
 await click('留在本轮');
 await check(blind,'R5/R6 取消退出后草稿与即时提示仍在',
  [await field('confidence').inputValue(),await form.getByRole('alert').filter({hasText:confidenceIssue}).count()],['101',1]);
 await field('confidence').fill('0');
 await clearError(form,blind,'R5/R6 回题更正信心');
 await commit(blind,'R5/R6 本人复习锁答','两线检查','0');
 await p.goBack();
 await has(blind,'R5/R6 已锁未揭不让离开或取消答卷',['本轮尚未结束','留在本轮'],['确认放弃并离开','继续复习','本次私注',...hidden],panel);
 await click('留在本轮');
 await has(blind,'R5/R6 仍在原题待揭',['题三 · 已见，只复习','个人 / a-1@1','等待揭晓'],['继续复习','两线检查',...hidden]);
 await click('揭晓讲评');
 await has(blind,'R5/R6 合法揭晓才见后效和本人原答',['个人 / a-1@1','两线检查','信心 0%',...projected],['锁定本次答案']);
 await p.goBack();await returnedExercise('揭晓后首次后退');
 await p.goForward();
 await has(blind,'R5/R6 前进复读不能重复交卷',['个人 / a-1@1','两线检查','信心 0%',...projected],['锁定本次答案','本次私注']);
 await p.goBack();await returnedExercise('前进后再次返回');
 await p.keyboard.press('Escape');
 await panel.waitFor({state:'hidden'});
 await p.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done()))));
 await check(blind,'R5/R6 关层后的底页可读且实际焦点唯一',[
  new URL(p.url()).hash,await p.locator(':focus').count(),(await p.locator('body').ariaSnapshot()).includes('知识图谱')
 ],['#K01',1,true]);
 await check(blind,'R5/R6 关闭只退回知识入口资料按钮',[
  await panel.isVisible(),new URL(p.url()).hash,await p.locator(':focus').getAttribute('data-a')],[false,'#K01','access']);

 await fresh('K01');
 await mark(endId,'R5/R6 预开本人复习后走放弃终态');
 await desk();await exSlot.locator('summary').click();
 await noteBox.fill('不再续答');
 await check(endId,'R5/R6 放弃前只展开本人复习',await exOpen(),['svAt-exercise']);
 await exButton.click();
 await fill('未交的题三',2,'96');
 await p.goBack();
 await click('确认放弃并离开');
 await p.waitForURL('**#K01');
 await panel.waitFor({state:'visible'});
 await check(endId,'R5/R6 已失效任务不还原旧详情或旧动作',[
  await exSlot.count(),await exButton.count(),await panel.locator('#svLearning:focus').count(),await noteBox.inputValue(),await p.locator('#toast').innerText()
 ],[0,0,1,'','原位置已变化，请在当前列表重新选择。']);
 await has(endId,'R5/R6 放弃后只有终态与合法记录',
  ['学习记录','个人练习 · 第 1 轮 · 本轮已结束 · 已交回执 0 份'],['继续复习','未交的题三','不再续答','信心 96%'],panel);
 await click('查看个人第 1 轮');
 await has(endId,'R5/R6 回第 1 轮没有补答或演示揭晓',
  ['第 1 轮','本轮已结束','已交回执 0 份','不可续交或揭晓'],['未交的题三','锁定本次答案','揭晓讲评',...hidden]);

 // 有真实上游时，关闭本人层和离开知识页必须是两次独立操作。
 await fresh('M01');await r4Home('K');
 await mark(blind,'R5/R6 M01 到 K01，未交和已锁两次后退均留在练习');
 await desk();await panel.locator('#svAt-knowledge summary').click();
 await check(blind,'R5/R6 有来处时题三最初折叠',await exOpen(),['svAt-knowledge']);
 await noteBox.fill('本次私注');await exButton.click();
 await fill('两线检查',2,'101');await submit.click();
 await verifyError(form,blind,'R5/R6 有来处时仍拦截 101','confidence',confidenceIssue);
 await p.goBack();await click('留在本轮');
 await field('confidence').fill('0');
 await commit(blind,'R5/R6 有来处确认本人原答','两线检查','0');
 await p.goBack();
 await has(blind,'R5/R6 待揭时不可借上游退出',['本轮尚未结束','留在本轮'],['确认放弃并离开','我的学院',...hidden],panel);
 await click('留在本轮');await click('揭晓讲评');
 await has(blind,'R5/R6 原轮完整讲评',['两线检查','信心 0%','个人 / a-1@1',...projected]);
 await p.goBack();await returnedExercise('有来处首次返回');
 await p.goForward();await has(blind,'R5/R6 有来处前进只读',['个人 / a-1@1','信心 0%'],['锁定本次答案']);
 await p.goBack();await returnedExercise('有来处再次返回');
 await p.goBack();await panel.waitFor({state:'hidden'});
 await check(blind,'R5/R6 本人层打开时后退只关层，底页仍是 K01',
  [new URL(p.url()).hash,await p.locator('[data-a=access]:focus').count()],['#K01',1]);
 await p.goBack();
 await check(blind,'R5/R6 离开底页必须再退一步，回真实 M01',
  [new URL(p.url()).hash,await panel.isVisible(),await main.isVisible()],['#M01',false,true]);

};
