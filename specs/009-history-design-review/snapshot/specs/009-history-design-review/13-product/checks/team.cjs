'use strict';
// 从可见控件读取本人的任务、实收、占用与取消回执。每档均重新开文档。
module.exports=async({p,fresh,check,mark,width,assert,button})=>{
 let id='AC090';
 const click=name=>button(name).click(),pick=async(key,value)=>{
   const input=p.locator('#bt-'+key);
   await input.focus();
   await input.selectOption(String(value));
   assert.equal(await p.locator(':focus').getAttribute('id'),'bt-'+key);
 };
 const text=async(selector='#main')=>(await p.locator(selector).innerText()).replace(/\s+/g,' ').trim();
 const before=async(label,selector='#main h1')=>mark(id,'前 · '+label,await text(selector));
 const matches=async(label,selector,...wanted)=>{
  const value=await text(selector);
  const evidence=wanted.map(word=>value.includes(word)?value.slice(value.indexOf(word),value.indexOf(word)+word.length):value.slice(0,170));
  await check(id,label,evidence,wanted);
 };
 const field=(k,...values)=>matches('核 '+k,'#bt-'+k,...values);
 const no=async(name,label)=>check(id,label||('不得出现 '+name),await button(name).isVisible(),false);
 const title=name=>matches('当前任务定位','#main h1',name);
 const entry=async()=>{await fresh('B03');await click('西线双派 · 队长甲')};
 const actor=async who=>click(who==='甲'?'甲 · 队长':'乙 · 接手人');
 const widthCheck=async(label)=>{
  const issue=await p.locator('main .bt').evaluate(el=>{
   const bad=[...el.querySelectorAll('button,select,summary,input')].filter(e=>e.getClientRects().length&&[e.getBoundingClientRect().width,e.getBoundingClientRect().height].some(n=>n<43.99)).map(e=>e.id||e.innerText);
   return [document.documentElement.scrollWidth>innerWidth,bad];
  });
  await check(id,'屏宽和点击区 · '+label,issue,[false,[]]);
 };
 // R05 · B03 的否决、B04 的已签确认和赛务改判分属不同业务记录。
 const first=v=>p.locator('main [data-a=bSet][data-key=first][data-id='+v+']').click();
 const startArena=async()=>{
  await fresh('B01');await click('选择来访队');await click('看局间变化');
  await click('增加接收方复述');await click('保存修订草案');await click('核对三人占用');
 };
 const noCurrent=async label=>{
  const bad=(await text()).match(/甲守左|丙守右|乙守中|核准三人占用|人手和时间可覆盖|本版占用已核准|已冻结 P@2|本轮分工已冻结/g)||[];
  await check(id,'R05 · '+label+' · 不发当前任务或核准动作',bad,[]);
 };
 const history=async(dir,route)=>{
  if(dir==='back')await p.goBack();else await p.goForward();
  await p.waitForURL(url=>url.hash==='#'+route);
  await p.locator('#main h1').waitFor();
 };
 const unissued=async label=>{
  const bad=(await text()).match(/赛前 P@1 · 乙只接一路|仅用保家底案|占用已核准|重核并冻结|已冻结 P@2|[甲乙丙]撤回本人确认|[甲乙丙]确认本人任务/g)||[];
  await check(id,'R05 · '+label+' · 未重核前无现行卡或旧签名',bad,[]);
 };
 const restrict=async label=>{
  await click('资料范围与设置');await click('切换到访客乙');await click('打开战情室合成示例');await click('团队接力');
  await matches('R05 · '+label+' · 访客中性拒绝','#main','当前内容不可用');
  await check(id,'R05 · '+label+' · 切人不见分工和否决',/保底失效|房间或席位未核准|已有复述|三人占用|乙无法独立撤回|乙守中|保家条件未核/.test(await text()),false);
  await click('资料范围与设置');await click('切回教甲');await click('局间与赛后');
 };
 id='AC098';
 await startArena();await before('R05 · 保家先失效，经待裁再恢复首负');
 await pick('home','lost');await pick('east','two');await pick('exitPlan','no');await pick('window','36001');
 await matches('R05 · 四项独立冲突同时成立','#bt-joint','保家条件未核','需两队，只有一队','乙无法独立撤回','到场迟 1 毫秒');
 await check(id,'R05 · 保家已失效时不建议转回保家',/改保家|改为各守本家/.test(await text('#bt-joint')),false);
 await noCurrent('四项独立冲突');await click('返回局间复述');
 await matches('R05 · 首次拦截','#main','保底失效，不发卡','局间本人确认 0 / 3');
 await first('pending');await history('back','B03');await noCurrent('待裁退回原占用');
 await matches('R05 · 待裁后原占用入口已停','#main','原核对已失效');await history('forward','B04');
 await first('loss');
 await matches('R05 · 首负恢复仍未取回保家凭据','#main','保底失效，不发卡','局间本人确认 0 / 3');
 await unissued('首负恢复');await history('back','B03');await noCurrent('同图重入仍是旧入口');await history('forward','B04');
 await first('void');await click('换图重开');await first('pending');await first('void');
 await matches('R05 · 再次重开保留换图冲突','#main','重开绑定冲突','0 比 0');await unissued('重开换图');
 await click('原图原席原文明');await first('win');await matches('R05 · 新局位为四湖','#main','第二局 · 四湖');
 await click('团队接力');await click('核对竞技场分工');await noCurrent('四湖从独立入口不发竞技场任务');
 await matches('R05 · 不能跨地图使用原核准','#main','当前局位不能核准竞技场分工');
 await click('返回局间复述');await first('loss');await restrict('回原图仍需重新取证');
 await matches('R05 · 回原人原图保留否决','#main','保底失效，不发卡','局间本人确认 0 / 3');
 await unissued('原人重验');await click('核对三人占用');
 await matches('R05 · 补核页不能直接重签','#main','只可补核原条件','保家条件未核','需两队，只有一队','乙无法独立撤回','到场迟 1 毫秒');
 await noCurrent('补核阶段');
 const optionValues=async()=>p.locator('#bt-east,#bt-home,#bt-exitPlan,#bt-window').evaluateAll(els=>els.map(el=>el.value));
 await check(id,'R05 · 退回后四项可见值没有恢复默认',await optionValues(),['two','lost','no','36001']);
 await pick('home','ok');await pick('east','one');await pick('window','36000');
 await matches('R05 · 只修三项仍不能核准','#bt-joint','乙无法独立撤回');await noCurrent('仍缺一路退路');
 await p.locator('#bt-exitPlan').selectOption('yes');
 await matches('R05 · 补回最后依据先停在待重签','#main','资格已补齐，待重签');await noCurrent('补证完成');
 await click('返回局间复述');await unissued('尚未重新保存修订');
 await click('增加接收方复述');await click('保存修订草案');await click('核对三人占用');
 await matches('R05 · 仅作为重签候选','#main','仅供重核占用和本人复述','人手和时间可覆盖');
 await check(id,'R05 · 逐项修复后重核使用新值',await optionValues(),['one','ok','yes','36000']);
 await click('核准三人占用');await click('返回局间复述');
 await matches('R05 · 重核后无旧确认','#main','资格已补齐，待重签','占用已核准','局间本人确认 0 / 3');
 for(const [index,seat] of ['甲 · 左侧','乙 · 队长','丙 · 右侧'].entries()){
  await click(seat);await click(seat[0]+'确认本人任务');
  await matches('R05 · 只计本次 '+seat+' 的复述','#main','局间本人确认 '+(index+1)+' / 3','资格已补齐，待重签');
  if(index<2)await no('重核并冻结','R05 · '+seat+' 未齐不发卡');
 }
 await click('重核并冻结');await matches('R05 · 全员重签后才恢复本版','#main','已冻结 P@2','3 / 3');
 await first('pending');await first('loss');await history('back','B03');await noCurrent('已冻结版改判后退回');
 await matches('R05 · 冻结件不能给历史入口授权','#main','原核对已失效');await history('forward','B04');
 await check(id,'R05 · 旧冻结和三份签名已清退',/已冻结 P@2|3 \/ 3|占用已核准/.test(await text()),false);
 for(const [deny,reason,renew] of [['条件变化','房间或席位未核准，停止发卡','核实无误'],['保底失效','保底失效，不发卡','已确认可用']]){
  await startArena();await click('核准三人占用');await click('返回局间复述');await click('乙确认本人任务');
  await matches('R05 · '+deny+' 前已有批准及乙的确认','#main','占用已核准','局间本人确认 1 / 3');
  await click(deny);await history('back','B03');await noCurrent(deny+' 后回已核准页');
  await matches('R05 · '+deny+' 后回原占用页已关闭','#main','原核对已失效');await history('forward','B04');
  await first('pending');await first('loss');await unissued(deny+' 后再次首负');
  await click('团队接力');await click('核对竞技场分工');await noCurrent(deny+' 后重新选独立入口');
  await matches('R05 · '+deny+' 从独立入口见当前否决','#main',reason);
  await click('返回局间复述');await click(renew);await matches('R05 · '+deny+' 显式更新后仍需重新签字','#main','资格已补齐，待重签','局间本人确认 0 / 3');
  await unissued(deny+' 后更新资格');
 }
 id='AC090';
 await fresh('B02');
 await before('从试算另开团队题。返回仍须落在原入口');
 await click('核对西线占用');
 await title('四骑不能同时去两地');
 await field('count','显示 3 行，按承诺号合计 2 项');
 await field('conflict','重叠 4 秒','首违 +28 秒','[+28, +32)','峰值需 8 骑，可用 4，缺 4','同号争用 4 骑');
 await field('loadResult','甲的峰值 61 / 60','超 1 单位','计 2 次');
 await widthCheck('双派');
 await p.locator('#bt-more-pieces summary').click();
 await matches('同段原值','#bt-more-pieces','[+20, +28) 秒','[+28, +32) 秒','需 8，缺 4，同号 4','[+32, +36) 秒');
 await p.locator('#bt-more-pieces summary').click();
 await before('去掉重复行，容量增加，换席再换人','#bt-conflict');
 await pick('duplicate','no');await field('count','显示 2 行，按承诺号合计 2 项');
 await field('conflict','峰值需 8 骑，可用 4，缺 4');
 await pick('duplicate','yes');await pick('capacity','8');await field('conflict','可用 8，缺 0','同号争用 4 骑');
 await pick('seats','switch');await field('loadResult','甲的峰值 61 / 60','超 1 单位');
 await pick('seats','other');await field('loadResult','甲的峰值 35 / 60','另核传令、空档和路程');
 await field('conflict','同号争用 4 骑');
 await click('恢复双派试案');await click('东线只观察');await field('loadResult','余 15 单位');
 await before('放弃东线接应，按容量和操作上限分别否决','#bt-conflict');
 await click('只派西线');await field('conflict','峰值需 4 骑，可用 4，缺 0','同号争用 0 骑');
 await pick('capacity',3);await field('conflict','首违 +20 秒','需 4 骑，可用 3，缺 1');
 await pick('capacity',4);await pick('load',34);await field('loadResult','35 / 34','超 1 单位');
 await pick('load',60);await field('loadResult','35 / 60','余 25 单位');
 await before('接边只消交叠，人马转场另核','#bt-conflict');
 await click('东线移至 +32');
 await matches('原东线保留八秒','#bt-pane','[+32, +40) 秒','无正长度交叠','先放后接、转场和空档待核');
 for(const [v,expected] of [['zero','已证先释放、零转场、控制者空闲'],['late','迟 1 毫秒'],['busy','控制者未空闲'],['zero','已证先释放']]){
   await pick('travel',v);await field('conflict',expected);
 }
 await click('只派西线');await click('返回上页');await button('核对西线占用').waitFor();
 await check(id,'回同一试算入口',[await button('核对西线占用').evaluate(el=>document.activeElement===el),new URL(p.url()).hash],[true,'#B02']);
 await click('核对西线占用');await field('conflict','只派西线','峰值需 4 骑');
 id='AC091';
 await before('独立转单 X，付款与新增收益不可互借');
 await click('独立转账练习');
 await field('payment','乙缺 9 木，净款在途','只到 +22，甲余 0，乙余 0');
 await matches('原单和损耗','#bt-pane','转单 X','扣 10，其中损耗 1','预定 +23 到账，尚无实收');
 await widthCheck('付款');
 for(const [action,...expected] of [['+23 收后再付','已收可付，乙余 0 木','0 + 9 − 9 = 0 木'],['+23 先付后收','乙缺 9 木'],['+23 先后未明','同刻顺序待核','先收再付余 0','先付则缺 9']]){
   await before(action,'#bt-payment');await click(action);await field('payment',...expected);
 }
 await click('+23 收后再付');
 for(const [v,expected] of [['twice','同一分批重复回单只计一次'],['other','收单 Y 不能冲抵转单 X'],['same','乙余 0 木']]){
  await pick('voucher',v);await field('payment',expected);
 }
 await before('赛制否决，高于到账凭据','#bt-payment');
 await pick('legal','no');await field('payment','禁止输送','不记划出或到账');
 await pick('legal','yes');await field('payment','乙余 0 木');
 await field('gain','甲 −10 木','乙 +16 木，全队 +6 木');
 await pick('floor',8);await pick('credit','missing');await field('gain','甲超过底线 2 木，否决','全队差待核');
 await pick('floor',10);await pick('credit',9);await field('gain','全队 +6 木');await field('payment','乙余 0 木');
 id='AC093';
 await before('单派的独守退出窗口，从早知至临界');
 await click('核接力和退路');await field('margin','余 6 秒','30 − 4 − max(20, 20)');
 const put=async t=>{await p.locator('#bt-ms').fill(t);await click('应用时刻')};
 const times=async(label,signal,free,calc,outcome)=>{
  const pair=await p.locator('#bt-signal,#bt-free').evaluateAll(fields=>fields.map(f=>[f.value,f.selectedOptions[0].label]));
  await check(id,label+' · 两框数值和选中项、已应用输入',
   [pair,await p.locator('#bt-ms').inputValue()],[[signal,free],String(Number(free[0])/1000)]);
  await matches(label+' · 可见算式与决定','#bt-margin',calc,outcome);
 };
 const preset=t=>[String(t),'+'+t/1000+' 秒'];
 const paired=(t,mode)=>[String(t),'+'+t/1000+' 秒 · '+mode];
 await before('退件复现 · 27.125 作为两项共同值，改回 20 秒','#bt-margin');
 await put('27.125');
 await times('自填首可撤改点，另一栏独立',preset(20000),preset(27125),'max(20, 27.125) = −1.125 秒','晚 1125 毫秒');
 await check(id,'共同动态项明确标同步',await p.locator('#bt-signal option[value="27125"]').innerText(),'+27.125 秒 · 同步');
 await pick('signal',27125);
 await times('明确选择同步',paired(27125,'同步'),preset(27125),'max(27.125, 27.125) = −1.125 秒','晚 1125 毫秒');
 await field('clock-mode','同步调整');
 await pick('free',20000);
 await times('共同值复位',preset(20000),preset(20000),'max(20, 20) = +6 秒','余 6 秒，能撤改');
 await click('去核本人任务');
 await field('condition','条件齐全');
 await field('exit-proof','失约可知 +20 秒，首可撤改 +20 秒','余 6 秒');
 await click('确认本人任务');await matches('20 秒复位可签本人','#bt-pane','甲已确认，乙尚未受邀');
 await click('撤回本人确认');await click('重查退路');
 await before('反向 · 先回调失约可知点，首可撤改点不变','#bt-margin');
 await put('27.125');await pick('signal',20000);
 await times('反向解除同步',preset(20000),preset(27125),'max(20, 27.125) = −1.125 秒','晚 1125 毫秒');
 await field('clock-mode','独立调整');await click('请求与签收');await no('确认本人任务');
 await field('exit-proof','失约可知 +20 秒，首可撤改 +27.125 秒','晚 1125 毫秒');
 await click('重查退路');await pick('signal',27125);await click('固定失约可知点');
 await times('明确固定相等时刻',paired(27125,'固定'),preset(27125),'max(27.125, 27.125) = −1.125 秒','晚 1125 毫秒');
 await before('固定自填值后，更换另一个自填值并步进','#bt-margin');
 await put('25.625');await times('原值保留',paired(27125,'固定'),preset(25625),'max(27.125, 25.625) = −1.125 秒','晚 1125 毫秒');
 await click('加 1 毫秒');await times('单步调整不拖动固定栏',paired(27125,'固定'),preset(25626),'max(27.125, 25.626) = −1.125 秒','晚 1125 毫秒');
 await pick('free',20000);await times('固定时回到预置值',paired(27125,'固定'),preset(20000),'max(27.125, 20) = −1.125 秒','晚 1125 毫秒');
 await click('请求与签收');await field('exit-proof','失约可知 +27.125 秒，首可撤改 +20 秒','晚 1125 毫秒');
 await field('condition','停止承诺','无已证退路');await no('确认本人任务');
 await click('重查退路');
 await put('27.125');await field('clock-mode','独立调整');await put('25.5');
 await times('偶然同刻不能改成绑定',paired(27125,'固定'),preset(25500),'max(27.125, 25.5) = −1.125 秒','晚 1125 毫秒');
 await click('随撤改点同步');await times('从固定值重新同步',paired(25500,'同步'),preset(25500),'max(25.5, 25.5) = +0.5 秒','余 0.5 秒');
 await click('减 1 毫秒');await times('同步步进',paired(25499,'同步'),preset(25499),'max(25.499, 25.499) = +0.501 秒','余 0.501 秒');
 await pick('signal',20000);await pick('free',20000);await field('clock-mode','独立调整');
 await pick('free',26000);await field('margin','余 0 秒，能撤改');
 await widthCheck('撤改');
 await before('迟 1 毫秒，耗时确值和上界分别验','#bt-margin');
 await pick('free',26001);await field('margin','晚 1 毫秒','−0.001 秒');
 await click('请求与签收');await field('condition','停止承诺','无已证退路');await no('确认本人任务');
 await click('核接力和退路');await pick('duration','bound');await field('margin','不能保证，未证必迟');
 await pick('duration','exact');await pick('free',20000);await pick('signal',26001);await field('margin','晚 1 毫秒');
 await pick('signal',26000);await field('margin','余 0 秒，能撤改');
 await before('手输非法毫秒、重输和步进','#bt-margin');
 await p.locator('#bt-ms').fill('26.0001');await field('margin','暂停接力确认');await click('应用时刻');
 await field('error','最多三位小数');await check(id,'错误回到输入框',await p.locator(':focus').getAttribute('id'),'bt-ms');
 await click('请求与签收');await field('condition','请先应用或撤销首可撤改点的输入');await no('确认本人任务');
 await click('核接力和退路');await click('恢复已核时刻');await field('margin','余 0 秒');
 await p.locator('#bt-ms').fill('26.001');await click('应用时刻');await field('margin','晚 1 毫秒');
 await click('减 1 毫秒');await field('margin','余 0 秒');await click('加 1 毫秒');await field('margin','晚 1 毫秒');
 await pick('free',26000);await field('margin','余 0 秒');
 await before('共同入战窗口分别取两端、单端及倒置','#bt-sync');
 for(const [v,...expected] of [['safe','保证共同 5 秒','[0, +1] 秒'],['risk','仅可能接上','[−4, +1] 秒'],['late','必迟','[−3, −1] 秒'],['hi','至少余 0 秒'],['lo','必迟'],['open','最晚到达待核'],['invalid','到达上下界冲突'],['safe','保证共同 5 秒']]){
  await pick('relay',v);await field('sync',...expected);
 }
 await pick('safety',4);await field('buffer','−1 进度单位','停止承诺');
 await pick('safety',3);await field('buffer','恰好守线');
 await pick('exit','missing');await click('请求与签收');await field('condition','独守条件待核');await no('确认本人任务');
 await click('核接力和退路');await pick('exit','ok');await click('请求与签收');
 await field('condition','条件齐全');
 id='AC094';
 const invite=async()=>{
   await click('确认本人任务');await matches('甲只签本人','#bt-pane','甲已确认，乙尚未受邀');
   await click('请求接手');await field('state','待乙答复','本案预留 0 骑');
   await no('联合确认');await no('接受接手任务','队长不能替乙签');
 };
 const accept=async()=>{
   await actor('乙');await field('task','最迟 +25 到位','失约时甲改独守');
   await click('接受接手任务');await field('state','乙已接受，甲待核实收','预留 0 骑');await no('核实回执');
   await actor('甲');
 };
 await before('覆盖与排他岗分别否决，本人授权不可混用','#bt-condition');
 await pick('cover',29999);await field('condition','覆盖差 1 毫秒');await no('确认本人任务');
 await pick('cover',30000);await pick('other','busy');await field('condition','另有排他任务');await no('确认本人任务');
 await pick('other','free');await field('condition','条件齐全');
 await before('只请求、接受未收、甲核收、队长联合确认','#bt-state');
 await invite();await field('pending','乙尚无义务');
 await accept();await no('联合确认');await click('核实回执');
 await field('delivery','甲 +19 秒实收','先收后判');await field('state','预留 0 骑');
 await click('联合确认');await field('state','已核准，待复述','已预留 4 骑');
 await field('committed','乙覆盖至 +30 秒','实际接管仍待实证');
 await field('balance','自由 20 木','实付 0，余额 100','西预留 60','无关东预留 20');
 await widthCheck('核准');
 await before('实付只解同笔，不重复扣账。卡须双方复述','#bt-balance');
 await click('模拟西线实付 10 木');await field('balance','自由 20 木','实付 10，余额 90','西预留 50');
 await click('核对接力卡');await title('逐人复述后才能发卡');await field('copies','0 / 2');
 await click('复述甲守西，失约改独守');await field('copies','1 / 2');await no('冻结西线卡');
 await actor('乙');await click('复述乙接替，过窗停接');await field('copies','2 / 2');await no('冻结西线卡');
 await actor('甲');await click('冻结西线卡');await title('西线单派卡已冻结');await field('state','已冻结','已预留 4 骑');
 await click('返回协作簿');await field('state','已冻结');await click('撤案');await click('保留计划');
 await field('state','已冻结');await field('balance','自由 20 木');
 await before('停卡、解除余款、旧链接和实际占用逐一验','#bt-state');
 await check(id,'保留计划后键盘焦点返回撤案',await button('撤案').evaluate(el=>document.activeElement===el),true);
 await p.keyboard.press('Enter');await button('确认撤案').waitFor();await click('确认撤案');
 await field('state','已停用','预留 0 骑');await field('stop','旧卡停用','待乙复述取消','不得另派');
 await field('balance','自由 70 木','实付 10，余额 90','西预留 0','无关东预留 20');
 await no('另开西线新案');await click('再查撤案回执');await field('balance','自由 70 木','实付 10');
 await click('返回上页');await p.locator('main h1').filter({hasText:'旧卡已停用'}).waitFor();
 await title('旧卡已停用');await no('冻结西线卡');
 await click('重查协作簿');await field('stop','待乙复述取消');
 await click('核对接力卡');await title('旧卡已停用');await click('重查协作簿');
 const visitGuest=async()=>{
  await click('资料范围与设置');await click('切换到访客乙');
  await check(id,'空工作区无原协作内容',/四骑|西线第|已冻结|占用已核准|局间本人确认/.test(await text()),false);
  await click('打开战情室合成示例');await click('团队接力');
  await matches('访客不能取原项目','#main','当前内容不可用');
  await check(id,'访客无旧任务、记录及签收字段',/四骑|西线第|重查西线|三人占用|禁输送|本人确认|余额 90/.test(await text()),false);
  await click('资料范围与设置');await click('切回教甲');
 };
 const reopenWest=async()=>{await click('团队接力');await click('重查西线协作簿')};
 await before('撤案后同窗切人和工作区，再重查原簿不恢复预留','#bt-balance');
 await visitGuest();await reopenWest();await field('state','第 3 版','已停用','预留 0 骑');
 await field('balance','实付 10，余额 90','自由 70 木');await field('stop','待乙复述取消','不得另派');
 await no('另开西线新案');await click('核对接力卡');await title('旧卡已停用');await click('重查协作簿');
 await actor('乙');await field('state','已停用');await click('复述取消');
 await field('stop','待四骑实际释放');await no('核实四骑释放');await actor('甲');
 await click('核实四骑释放');await field('stop','待核转场可达');await no('另开西线新案');
 await click('核实转场可达');await field('stop','可另约，须重签');
 await p.locator('#bt-more-log summary').click();
 await matches('本版签收、支付、停卡、释放有序可查','#bt-more-log','乙已接受','甲 +19 秒实收','同时预留四骑','独立木账实付 10','甲已撤案','乙已复述取消','已查四骑实际释放');
 await click('另开西线新案');await field('state','第 4 版','未约请','预留 0 骑');
 await before('新案迟收、未收、同刻无序再重验','#bt-state');
 await invite();await accept();
 for(const [v,word] of [['late','迟 1 毫秒，仅条件案'],['none','未见有效送达'],['unclear','同刻先序待核'],['edge','甲 +20 秒实收']]){
  await pick('receipt',v);await no('联合确认');await click('核实回执');await field('delivery',word);
  await field('state','预留 0 骑');if(v!=='edge')await no('联合确认');
  if(v==='edge')await field('condition','条件齐全','已核实收');
  else await field('condition','停止承诺',v==='none'?'未证甲实收':word);
 }
 await click('联合确认');await field('state','已预留 4 骑');
 await actor('乙');await no('撤案');await click('撤回同意');await click('确认撤回');
 await field('stop','乙已撤回同意','旧卡停用');
 await before('独立重开，拒绝、超时及改条件后旧约失效','#bt-state');
 await entry();await click('只派西线');await click('请求与签收');await invite();await actor('乙');await click('拒绝接手');
 await field('stop','乙已拒绝');await actor('甲');await click('另开西线新案');
 await invite();await click('模拟超时');await field('stop','超时无回复');await click('另开西线新案');
 await invite();await accept();await click('核实回执');await pick('cover',29999);
 await field('state','第 6 版','未约请','预留 0 骑');await no('联合确认');await pick('cover',35000);
 await field('condition','条件齐全');await no('联合确认');
 await before('已改签收条件并恢复原值，切域再进也须重签','#bt-state');
 await visitGuest();await click('团队接力');await click('西线双派 · 队长甲');await click('请求与签收');
 await field('state','第 6 版','未约请','预留 0 骑');await no('联合确认');
 await entry();await click('只派西线');await click('核接力和退路');
 await before('共同动态项回调至 20，完整签收从乙回执核到本人卡','#bt-margin');
 await put('27.125');await pick('signal',27125);await pick('free',20000);await click('请求与签收');
 await invite();await accept();await click('核实回执');await click('联合确认');await field('exit-proof','失约可知 +20 秒，首可撤改 +20 秒','余 6 秒');
 await click('核对接力卡');await field('exit-proof','失约可知 +20 秒，首可撤改 +20 秒','余 6 秒');
 await click('复述甲守西，失约改独守');await field('copies','1 / 2');
 await actor('乙');await visitGuest();await reopenWest();
 await field('state','已核准，待复述','已预留 4 骑');await field('task','甲，先报西线');
 await click('核对接力卡');await field('copies','1 / 2');await no('冻结西线卡');
 await actor('乙');await click('复述乙接替，过窗停接');await actor('甲');await click('冻结西线卡');await title('西线单派卡已冻结');
 await click('模拟西线实付 10 木');await actor('乙');await click('撤回同意');await click('确认撤回');await title('旧卡已停用');
 await click('重查协作簿');await field('balance','自由 70 木','实付 10，余额 90');
 await before('乙从卡片撤回，换人再回不能重新领取','#bt-stop');
 await visitGuest();await reopenWest();await field('stop','乙已撤回同意','待乙复述取消');
 await field('balance','自由 70 木','实付 10，余额 90');await click('核对接力卡');await title('旧卡已停用');
 await entry();await click('只派西线');await click('核接力和退路');
 await put('24.444');await pick('signal',24444);await click('固定失约可知点');await put('25.625');
 await click('请求与签收');await invite();await accept();await click('核实回执');
 await before('固定非预置时刻已核，输入另一时刻但不应用，再切人','#bt-exit-proof');
 await click('重查退路');await p.locator('#bt-ms').fill('28.888');await click('请求与签收');await no('联合确认');
 await visitGuest();await reopenWest();await field('state','已核实收','本案预留 0 骑');
 await field('exit-proof','失约可知 +24.444 秒，首可撤改 +25.625 秒','余 0.375 秒');
 await click('重查退路');
 await times('已核原值恢复，临时输入清退',paired(24444,'固定'),preset(25625),'max(24.444, 25.625) = +0.375 秒','余 0.375 秒');
 await click('请求与签收');await click('联合确认');await click('核对接力卡');
 await field('exit-proof','失约可知 +24.444 秒，首可撤改 +25.625 秒','余 0.375 秒');
 await fresh('B01');await click('选择来访队');await click('看局间变化');
 await before('交接反例 · 另案局间不能沿用已改的联合占用和个人复述');
 await click('增加接收方复述');await click('保存修订草案');await click('核对三人占用');
 await field('joint','留中与接应互斥');
 for(const [key,bad,ok,word] of [['east','two','one','需两队，只有一队'],['home','lost','ok','保家条件未核'],['exitPlan','no','yes','乙无法独立撤回'],['window','36001','36000','到场迟 1 毫秒']]){
   await pick(key,bad);await field('joint',word);await no('核准三人占用');
   await pick(key,ok);await field('joint','人手和时间可覆盖');
 }
 await click('核准三人占用');await click('返回局间复述');
 await click('乙确认本人任务');await matches('本版已有一份个人复述','#main','局间本人确认 1 / 3');
 await click('返回上页');await p.locator('#bt-joint').waitFor();await pick('home','lost');
 await click('返回局间复述');
 await matches('改保家条件停止发卡并清原复述','#main','保底失效，不发卡','局间本人确认 0 / 3');
 await click('核对三人占用');await pick('home','ok');await click('核准三人占用');await click('返回局间复述');
 await matches('重新核准不复活旧复述','#main','占用已核准','局间本人确认 0 / 3');
 await click('甲 · 左侧');await click('甲确认本人任务');
 await before('改判前后的联合承诺 · 切域确认有效，改判清退旧版本');
 await visitGuest();await click('选择来访队');await click('看局间变化');
 await matches('回同一授权域读取本版','#main','占用已核准','局间本人确认 1 / 3');
 await first('pending');await title('待裁定');await no('重核并冻结');
 await first('win');await title('第二局 · 四湖');await check(id,'异图不带旧承诺',/占用已核准|局间本人确认 1|已冻结 P@2/.test(await text()),false);
 await first('loss');await title('第二局 · 竞技场');await click('增加接收方复述');await click('保存修订草案');
 await matches('再回原图也要重核','#main','先重核本版占用','局间本人确认 0 / 3');
 await click('核对三人占用');await pick('exitPlan','no');await no('核准三人占用');
 await visitGuest();await click('选择来访队');await click('看局间变化');await click('核对三人占用');
 await field('joint','乙无法独立撤回');await no('核准三人占用');await pick('exitPlan','yes');
 await click('核准三人占用');await click('返回局间复述');
 await matches('补回独立退出后重核，无旧签收','#main','占用已核准','局间本人确认 0 / 3');
 await before('切访客并重开公开练习，不读团队任务');
 await click('资料范围与设置');await click('切换到访客乙');
 await click('打开战情室合成示例');await click('团队接力');
 await matches('访客不能取旧团队项目','#main','当前内容不可用');
 await check(id,'没有旧任务或本人签收内容',/四骑|西线第|甲已撤案|三人占用|禁输送|本人确认/.test(await text()),false);
 // 第八版。仅打开 S02 与经目标页折返的入口相同，关闭后的任务均按原席位、版本和实收核验。
 const tool=p.locator('#app .tools [data-a=access]'),desk=p.locator('#panel[open]'),note=p.locator('#svNote');
 const openRows=()=>desk.locator('.sv-row details[open]').evaluateAll(items=>items.map(item=>item.id).sort());
 const painted=()=>p.evaluate(async()=>{await document.fonts.ready;await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))});
 const openDesk=async label=>{
  await tool.click();await p.locator('#pbody [data-a=desk]').click();
  await check(id,label+' · 只开本人层前态',[await text('#ptitle'),await openRows(),await note.inputValue()],['我的学院',[],'']);
  await note.fill('仅此层的测试私注');
 };
 const closeDesk=async(label,route,escape)=>{
  if(escape)await p.keyboard.press('Escape');else await click('关闭当前层');
  await painted();
  const result=await tool.evaluate(e=>{
   const b=e.getBoundingClientRect(),hit=document.elementFromPoint(b.x+b.width/2,b.y+b.height/2);
   return [location.hash,document.activeElement===e,e.contains(hit),b.left>=0&&b.top>=0&&b.bottom<=innerHeight&&b.right<=innerWidth];
  });
  await check(id,label+' · 一次关闭仅回底页资料按钮',[...result,await desk.count(),await p.locator('#pbody').innerText(),await note.count()],
   ['#'+route,true,true,true,0,'',0]);
 };
 const directClose=async(label,route,escape)=>{
  const content=await p.locator('#main').ariaSnapshot();await before(label,'#bt-state');await openDesk(label);
  await closeDesk(label,route,escape);
  await check(id,label+' · 职责、状态和可用动作未变',await p.locator('#main').ariaSnapshot()===content,true);
 };
 await fresh('B01');await click('选择来访队');await click('团队接力');await click('西线双派 · 队长甲');
 await click('只派西线');await click('请求与签收');await invite();await actor('乙');await click('接受接手任务');
 await directClose('乙接受后未获甲实收 · Esc','B03',true);
 await field('state','乙已接受，甲待核实收','预留 0 骑');await field('task','乙，接手任务是守西');await no('核实回执');
 await actor('甲');await pick('receipt','late');await click('核实回执');await directClose('甲实收过点 · 关闭键','B03',false);
 await field('delivery','甲 +20.001 秒实收','迟 1 毫秒');await no('联合确认');
 await pick('receipt','edge');await no('联合确认');await click('核实回执');await field('delivery','甲 +20 秒实收','先收后判');
 await click('联合确认');await click('核对接力卡');await actor('乙');await click('复述乙接替，过窗停接');
 await directClose('乙先复述 · 关闭键','B04',false);await field('copies','1 / 2','本人已复述');await no('冻结西线卡');
 await actor('甲');await directClose('甲尚未复述 · Esc','B04',true);await field('copies','1 / 2','请核对触发');await no('冻结西线卡');
 await click('复述甲守西，失约改独守');await click('冻结西线卡');await field('state','已冻结','已预留 4 骑');
 id='AC098';
 await fresh('B01');await click('选择来访队');await click('演练复述时机');
 await before('第二局 · 决定前后各一毫秒，只有收件人乙改选');
 const compareSeats={};
 for(const [option,decision] of [['711999 实收','可独立接左'],['712001 才收','本轮保家']]){
  await click('乙 · 队长');await click('换一组练习条件');await click(option);await click('回本人视角');
  await matches('乙 · '+option,'#main',decision,'712000 决定','750000 毫秒',option.startsWith('711')?'711999 收到':'迟到消息不重启本轮');
  for(const [seat,duty,evidence] of [['甲 · 左侧','守左，不等乙','711000 已发'],['丙 · 右侧','守右，不等乙','只听见接左']]){
   await click(seat);await matches(seat+' · '+option,'#main',duty,evidence);
   const own=await p.locator('#main').ariaSnapshot();
   await check(id,seat+' · 看不到乙实收和决定 '+option,/711999|712001|可独立接左|本轮保家/.test(own),false);
   if(compareSeats[seat])await check(id,seat+' · 消息翻转不变更本人读屏内容和动作',own===compareSeats[seat],true);
   compareSeats[seat]=own;
  }
 }
 id='AC101';
 const original=async()=>[await p.locator('#w-ver').inputValue(),await p.locator('#w-q').inputValue(),(await text('#w-computed')).includes('UnitType/u2@1')];
 const planRow=p.locator('#panel [data-a=svContinue][data-id=plan]');
 for(const [tag,prior] of [['直点计划',''],['先开计划','plan'],['只开分支','branch']]){
  await fresh('W01');await p.locator('#w-ver').selectOption('G2');await p.locator('#w-q').fill('斥候');await click('查询');
  await before(tag+' · 查三人占用后沿原计划逐层退回');await openDesk(tag);
  if(prior)await desk.locator('#svAt-'+prior+' summary').click();
  await check(id,tag+' · 原筛选和本人层',[await original(),await openRows(),await planRow.innerText(),(await note.inputValue()).length>0],
   [['G2','斥候',true],prior?['svAt-'+prior]:[],'重开赛前计划',true]);
  await planRow.click();await matches(tag+' · 首图本人任务','#main','赛前计划 P@1','SER-3@1','SET@1','首图阿拉伯','马厩开局留改线预算');
  await click('核对三人占用');await matches(tag+' · 无局间修订不发占用许可','#main','先在局间保存本版修订');await no('核准三人占用');
  await history('back','B01');await matches(tag+' · 先回原计划','#main','赛前计划 P@1','首图阿拉伯','马厩开局留改线预算');
  await check(id,tag+' · 不越过备战原行',[await desk.count(),await p.locator(':focus').innerText()],[0,'核对三人占用']);
  await history('back','W01');await desk.waitFor();await painted();
  const status=await planRow.evaluate(el=>{
   const row=el.closest('.sv-row'),slot=row.querySelector('details'),body=slot.querySelector('p'),area=el.closest('dialog');
   const rc=el.getBoundingClientRect(),b=area.getBoundingClientRect(),r=row.getBoundingClientRect(),css=getComputedStyle(el);
   const left=Math.max(0,b.left+area.clientLeft),right=Math.min(innerWidth,b.left+area.clientLeft+area.clientWidth);
   const top=Math.max(0,area.querySelector('.panel-head').getBoundingClientRect().bottom),bottom=Math.min(innerHeight,b.top+area.clientTop+area.clientHeight);
   const inside=(box,d=0)=>box.left-d>=left&&box.right+d<=right&&box.top-d>=top&&box.bottom+d<=bottom;
   const ring=parseFloat(css.outlineWidth),pad=ring+parseFloat(css.outlineOffset);
   return [row.dataset.slot,slot.id,slot.open,body.checkVisibility({visibilityProperty:true,opacityProperty:true})&&body.innerText.includes('赛前计划 P@1'),
    el.innerText,document.activeElement===el,inside(rc),el.contains(document.elementFromPoint(rc.x+rc.width/2,rc.y+rc.height/2)),
    ring>0&&css.outlineStyle!=='none'&&css.outlineColor!=='rgba(0, 0, 0, 0)'&&inside(rc,pad),
    inside(r.height<=bottom-top?r:row.querySelector('strong').getBoundingClientRect())];
  });
  await check(id,tag+' · 只还焦本人计划并展开，保留仍合法的原展开项',[await text('#ptitle'),status,await openRows(),await note.inputValue(),await original()],
   ['我的学院',['plan','svAt-plan',true,true,'重开赛前计划',true,true,true,true,true],
    prior==='branch'?['svAt-branch','svAt-plan']:['svAt-plan'],'',['G2','斥候',true]]);
  await closeDesk(tag,'W01',prior==='plan');await check(id,tag+' · 原筛选未改',await original(),['G2','斥候',true]);
 }
 // 320 宽退件。编辑时提示区缩短，邻接输入和提交控件会在点击前上移。
 id='AC093';
 await entry();await click('只派西线');await click('核接力和退路');await pick('signal',26000);
 const positionOfApply=()=>button('应用时刻').evaluate(e=>e.getBoundingClientRect().top+scrollY);
 const timeBox=p.locator('#bt-ms');
 await before('精度退件 · 保持应用键位置并撤下旧余量','#bt-margin');
 await timeBox.focus();await painted();const previousTop=await positionOfApply();
 await timeBox.fill('26.0001');await painted();
 await check(id,'四位小数输入后应用键未上移且旧计算已停',[await positionOfApply()>=previousTop-1,await text('#bt-margin')],[true,'时刻尚未应用，暂停接力确认。']);
 await click('应用时刻');
 await check(id,'鼠标提交拒绝第四位小数并定位输入',[await text('#bt-error'),await timeBox.getAttribute('aria-invalid'),await p.locator(':focus').getAttribute('id')],['请输入 20～30 秒，最多三位小数。','true','bt-ms']);
 await timeBox.fill('26.001');await timeBox.press('Enter');await field('margin','晚 1 毫秒','−0.001 秒');
 await timeBox.fill('26.000');await timeBox.press('Enter');await field('margin','余 0 秒，能撤改');
};
