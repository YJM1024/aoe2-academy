'use strict';
module.exports=async({p,fresh,check,mark,button,act})=>{
 const click=async(...list)=>{for(const name of list)await button(name).click()};
 const main=p.locator('#main');
 const read=()=>main.innerText();
 const opt=(key,id)=>main.locator('[data-a=bSet][data-key="'+key+'"][data-id="'+id+'"]').click();
 const back=async target=>{await p.goBack();await p.waitForURL(url=>url.hash==='#'+target);await main.waitFor()};
 const has=async(id,label,...parts)=>{
  const body=(await read()).replace(/\s+/g,' ');
  await check(id,label,parts.map(t=>body.includes(t)?t:null),parts);
 };
 const lacks=async(id,label,...parts)=>{
  const body=await read();
  await check(id,label,parts.filter(x=>body.includes(x)),[]);
 };
 const b1=()=>fresh('B01');
 const enter=async()=>{await b1();await click('选择来访队','看局间变化')};
 const amend=()=>click('增加接收方复述','保存修订草案','核对三人占用');
 const permit=()=>click('核准三人占用','返回局间复述');
 let id='AC006';
 await b1();
 await mark(id,'前·无本人的对手材料，冷开个人预案');
 await has(id,'本人条件、停止点与独立演练','陌生对手','先守生产','下次分配食物前复核');
 await click('手建局面','带入两线试算');
 await has(id,'木、槽、人口联合核，没有转接承诺','缺 10 木','槽位重叠 1 秒','人口缺 1');
 await click('第 10 秒');
 await has(id,'推后只解除槽冲突','缺 10 木','人口缺 1','只清槽冲突');
 await click('返回个人预案','选择来访队');
 await has(id,'无确认样本，名单和规则来自首图原版','只用己方条件案','计划 P@1','三人固定','禁输送','无场外替补');
 await mark(id,'前·赛前项目经赛务取席位和七局框');
 await click('回查比分和禁选');
 await has(id,'赛制与同席','SER-3@1','SET@1','第 1 局 · 阿拉伯 · 队长乙','6 个未消耗');
 await click('查看来访队样本');
 await has(id,'原始七局，两类不合，一类缺证','候选 7 局','阵容不同','位置不可比','首次接触画面缺失');
 await click('确认本批样本');
 await has(id,'三次命中与反例','同侧合流 3/4','转向另一侧已有目标');
 await click('带回赛前预案');
 await has(id,'计划可核同版反例','3/4 次同侧合流','曾有一次转向','不能预测本局走向');
 await click('甲 · 左侧','意大利','检查并生成预案','保存草案','不列颠','重开赛前草案');
 await has(id,'试排冻结前仍是草案，责任和训练代价','本窗口草案 1','甲 · 意大利','多一个未练岗','来不及则都撤','无场外替补');
 await click('核构建与路线');
 await has(id,'构建不豁免禁输送','赛制禁止输送','缺 10 木');
 await click('核单挑占用');
 await has(id,'回到同支预算','不能同时承诺','人口缺 1');
 await back('W03');await back('B01');
 await has(id,'同版原选择仍在','本窗口草案 1','甲 · 意大利','3/4 次同侧合流');
 await mark(id,'前·撤样停发旧批，再核准余集');
 await click('逐项核样本','撤去首局样本','确认撤样');
 await has(id,'重取剩余样本','待确认','候选 6 局');
 await click('确认本批样本','带回赛前预案');
 await has(id,'旧草案受影响，重签后仍保留转向例','2/3 次同侧合流','曾有一次转向','样本已变');
 await lacks(id,'撤去旧观察和引用','3/4','重开赛前草案');
 await click('看局间变化');await amend();
 await has(id,'团队需独立保家和退路','甲守左','丙守右','乙守中','无替补');
 await p.getByLabel('乙的行进耗时').selectOption('36001');
 await has(id,'乙超 1 毫秒，本版无可承诺的支援','到场迟 1 毫秒');
 await p.getByLabel('乙的行进耗时').selectOption('36000');await permit();
 await has(id,'按本图另核，每人尚未确认','占用已核准','局间本人确认 0 / 3','仅用保家底案');
 await mark(id,'前·换访客，公开示例不得取得本队任务');
 await p.locator('#app [data-a=access]').click();
 await click('切换到访客乙','打开战情室合成示例');
 await lacks(id,'访客看不到预存计划和渡口本人草案','重开渡口预存分支','选择来访队','P@1');
 await click('系列备战');
 await has(id,'访客仅可返回个人练习','当前内容不可用');
 await click('局间与赛后');await lacks(id,'访客没有局间许可','增加接收方复述','赛前 P@1','队长乙');
 id='AC097';
 await fresh('B04');await mark(id,'前·冷开局间先选获准局位');
 await has(id,'直达选择器','选择本队的局间任务','P@1');
 await click('核对下一局');
 await mark(id,'前·三局两胜，首图有效负');
 const score=async(label,n,pool,phase)=>has(id,label,n,'我方余 '+pool+' 个文明',phase);
 await score('败方主场与余池','0 比 1',6,'第二局 · 竞技场');
 await opt('first','loss');
 await score('同笔重收','0 比 1',6,'第二局 · 竞技场');
 await opt('first','void');
 await score('无效重开','0 比 0',9,'原人原文明');
 await click('甲丙互换文明');await opt('first','win');
 await score('同一池互换文明不算合规重开','0 比 0',9,'重开绑定冲突');
 await opt('first','pending');
 await score('待裁冻结','0 比 0',9,'待裁定');
 await lacks(id,'待裁不给承诺或对手选择','增加接收方复述','模拟提前开赛','对手暗选');
 await opt('first','win');
 await score('待裁不解除原绑定','0 比 0',9,'重开绑定冲突');
 await click('原图原席原文明');await opt('first','win');
 await score('首胜','1 比 0',6,'第二局 · 四湖');
 await opt('second','win');
 await score('连胜即止','2 比 0',3,'系列结束');
 await lacks(id,'无第三局卡','第三局 · 竞技场','模拟提前开赛');
 await opt('second','loss');
 await score('胜负互见第三局','1 比 1',3,'第三局 · 竞技场');
 await opt('first','loss');
 await score('更正首局使后继失效','0 比 1',6,'后继待复核');
 await click('重核后继局位');await opt('second','win');
 await score('首负次胜','1 比 1',3,'第三局 · 四湖');
 await click('回查系列');
 await has(id,'系列赛务同局位对账','第 2 局 · 竞技场 · 队长乙','1 比 1','3 个未消耗');
 await back('B04');await opt('second','loss');
 await score('连败停止','0 比 2',3,'系列结束');
 // 第二版 C09。不能靠尚未生效的首局隐藏后继，重开不能自动恢复绑定。
 const forward=async target=>{await p.goForward();await p.waitForURL(url=>url.hash==='#'+target);await main.waitFor()};
 const account=async name=>{await p.locator('#app [data-a=access]').click();await click(name)};
 const blocked=async name=>{
  await score(name,'1 比 0',6,'后继待复核');
  await lacks(id,name+' · 暂无后继卡','第二局 · 四湖','第二局 · 竞技场','模拟提前开赛','增加接收方复述','已冻结 P@2');
 };
 const blockedM=async name=>{
  await has(id,name,'改判后待复核','1 比 0','6 个未消耗');
  await lacks(id,name+' · 不宣布图位','四湖 · 下一局','竞技场 · 下一局','第 2 局 · 四湖','第 2 局 · 竞技场');
 };
 for(const path of [[],['pending'],['pending','void','pending']]){
  const name='后继重判 · '+(path.join('→')||'直接');
  await enter();await mark(id,'前·'+name);
  await opt('second','win');await score(name+' · 首负次胜','1 比 1',3,'第三局 · 四湖');
  for(const step of path){
   await opt('first',step);
   await score(name+' · 暂无生效前缀','0 比 0',9,step==='void'?'无效重开':'待裁定');
   await lacks(id,name+' · 不可提前重核','重核后继局位','增加接收方复述');
  }
  await opt('first','win');await blocked(name);
  await opt('first','win');await blocked(name+' · 重送');
  await click('回查系列');await blockedM(name+' · M02');
  await back('B04');await blocked(name+' · 后退');
  await forward('M02');await blockedM(name+' · 前进');
  await click('核对局间调整');await blocked(name+' · 主动回卡');
  if(path.length===1){
   await account('切换到访客乙');await click('打开战情室合成示例','局间与赛后');
   await lacks(id,'访客不继承历史裁定','后继待复核','重核后继局位','1 比 0');
   await account('切回教甲');await click('局间与赛后');
   await blocked(name+' · 原身份重入仍未核');
   await opt('first','pending');await opt('first','win');
   await blocked(name+' · 第二次待裁');
   await click('回查系列');await blockedM(name+' · 第二次重核前');await click('核对局间调整');
  }
  await click('重核后继局位');await score(name+' · 重核不冒认原结果','1 比 0',6,'第二局 · 四湖');
  await back('M02');
  await has(id,name+' · 旧赛务帧重读新水位','四湖 · 下一局','1 比 0','6 个未消耗');
  await forward('B04');await opt('second','loss');
  await score(name+' · 新后继计一次','1 比 1',3,'第三局 · 竞技场');
 }
 for(const replay of ['甲丙互换文明','换图重开']){
  const checkConflict=async label=>{
   await score(replay+' · '+label,'0 比 0',9,'重开绑定冲突');
   await check(id,replay+' · '+label+' 保留实际选择',await button(replay).getAttribute('aria-pressed'),'true');
   await lacks(id,replay+' · '+label+' 不发后继','第二局 · 四湖','核对下一局 · 竞技场','模拟提前开赛','重核后继局位');
  };
  await enter();await mark(id,'前·重开后连续改绑 '+replay);
  await click('重开',replay,'待裁','重开');await opt('first','win');
  await checkConflict('待裁后重开试图判胜');
  await click('回查系列');
  await has(id,replay+' · M02 重开绑定','0 比 0','9 个未消耗','重开绑定冲突');
  await lacks(id,replay+' · M02 后继未开','四湖 · 下一局','竞技场 · 下一局');
  await click('核对局间调整');await checkConflict('M02 主动返回');
  await click('待裁','重开');await opt('first','loss');await checkConflict('第二次待裁后试图判负');
  if(replay==='换图重开'){
   await account('切到空工作区');await account('重验教甲的教学许可');await click('局间与赛后');
   await checkConflict('切域归来');
  }
  await click('原图原席原文明');await score(replay+' · 原绑定恢复仍待裁','0 比 0',9,'仍须另取有效裁定');
  await opt('first','win');await score(replay+' · 有效重开后计一次','1 比 0',6,'第二局 · 四湖');
  await click('回查系列');await has(id,replay+' · 恢复后新水位','1 比 0','6 个未消耗','四湖 · 下一局');
  await lacks(id,replay+' · 恢复后无旧警报','重开绑定冲突','改判后待复核');
 }
 await enter();await mark(id,'前·重开绑定和后继复核同时阻断');
 await opt('second','win');await click('重开','换图重开','待裁','重开');await opt('first','win');
 await score('先核原绑定','0 比 0',9,'重开绑定冲突');
 await click('原图原席原文明');await opt('first','win');await blocked('原绑定已核，后继仍须核');
 await click('重核后继局位');await score('两项均解除，才发第二局卡','1 比 0',6,'第二局 · 四湖');
 id='AC098';
 await b1();
 await mark(id,'前·同版竞技场原卡与复述卡');
 await click('选择来访队','对照竞技场原卡');
 await has(id,'赛前原约','原版按乙发令接应');
 await click('修订 P@2','甲 · 左侧');
 await has(id,'复述不等援','回过仍守左','不等乙');
 await click('乙 · 队长');await has(id,'实收与可行性缺一不可','亲自收到本轮复述','独立行动');
 await click('丙 · 右侧');await has(id,'另一侧不等','也守右，不等乙');
 await click('看局间变化');
 await has(id,'赛程变化独列，丙反馈保留性质','赛程变化','丙自述','不判漏报');
 await amend();await permit();
 await click('甲 · 左侧','甲确认本人任务','乙 · 队长','乙确认本人任务');
 await has(id,'漏丙只用已签底案','还缺丙','仅用保家底案');
 await lacks(id,'漏签不能冻结','重核并冻结');
 await click('丙 · 右侧','丙确认本人任务','重核并冻结');
 await has(id,'同版逐人签齐，仍不声称局内已收','3 / 3','已冻结 P@2','不证明比赛中消息已收');
 await mark(id,'前·短时窗内已冻结，身份切换后按同一版重验');
 await main.locator('summary').filter({hasText:'演练许可边界'}).click();
 await click('到开赛前 1 毫秒');await has(id,'早开前只读本席冻结件','19:02:29.999','已冻结 P@2');
 await account('切换到访客乙');await click('打开战情室合成示例','局间与赛后');
 await lacks(id,'访客不继承冻结或确认','已冻结 P@2','3 / 3','19:02:29.999','核对三人占用');
 await account('切回教甲');await click('局间与赛后');
 await has(id,'原主体验原窗口，时刻不倒退','已冻结 P@2','3 / 3','19:02:29.999');
 await lacks(id,'不回到可再签旧版','重核并冻结','甲确认本人任务','乙确认本人任务','增加接收方复述');
 await click('演练复述时机','甲 · 左侧');
 const sealed=await main.ariaSnapshot();
 await has(id,'独立接令与发出','711000 已发','没有送达回证');
 for(const [msg,result] of Object.entries({ok:true,late:false,empty:false,same:false,first:true,last:false,old:false,wrong:false,gone:false})){
  await mark(id,'前·只改乙实收 '+msg);
  await click('乙 · 队长','换一组练习条件');await opt('bsMsg',msg);await click('回本人视角');
  await has(id,'乙独立支援 '+msg,result?'可独立接左':'本轮保家');
  await click('甲 · 左侧');
  await check(id,'甲文字、读屏顺序、选择和动作未变 '+msg,(await main.ariaSnapshot())===sealed,true);
 }
 await click('换一组练习条件','听到未回','回本人视角');
 await has(id,'已听见仍有漏回路径','未及时回话','守左，不等乙');
 await click('乙 · 队长');
 await has(id,'甲未发，乙保家','本轮保家','决定前未收到本轮有效回复');
 await click('甲 · 左侧','换一组练习条件','听到并已发','回本人视角');
 await click('乙 · 队长','换一组练习条件','711999 实收','行进多 1 毫秒','回本人视角');
 await has(id,'实收无法保证到场','750001 毫秒','本轮保家');
 await click('换一组练习条件','退路断开','回本人视角');
 await has(id,'无独立退路','退路不通','本轮保家');
 await mark(id,'前·改判废止原卡和 B03 已确认占用');
 await click('查看局间卡');await opt('first','win');
 await score('改判后的份额','1 比 0',6,'第二局 · 四湖');
 await back('B02');await back('B04');
 await lacks(id,'旧局间帧重读，无原版冻结许可','已冻结 P@2','重核并冻结','3 / 3');
 await opt('first','loss');await amend();
 await has(id,'同图重开不恢复旧占用','乙只能守中或接应一路','核准三人占用');
 await lacks(id,'原签字和旧核准均失效','本版占用已核准','本轮分工已冻结');
 await p.getByLabel('乙单独退出').selectOption('no');
 await has(id,'退路取消，支援否决','乙无法独立撤回');
 await account('切到空工作区');await account('重验教甲的教学许可');
 await click('局间与赛后','核对三人占用');
 await has(id,'切域重入不豁免已证否决','乙无法独立撤回');
 await lacks(id,'无退路不能核准','核准三人占用');
 await p.getByLabel('乙单独退出').selectOption('yes');await permit();
 await has(id,'补齐证据后重核，不恢复已废确认','0 / 3','仅用保家底案');
 await enter();await amend();await permit();
 await click('甲 · 左侧','甲确认本人任务','保底失效');
 await has(id,'保底失效清确认，停止发卡','保底失效，不发卡','0 / 3');
 await lacks(id,'保底失效不发本人卡','甲确认本人任务','甲 · 查左出口','沿用原口令','增加接收方复述');
 await click('已确认可用');await opt('first','win');
 await has(id,'裁定改变后不错误恢复旧版','第二局 · 四湖','其他局次的复述与回执不沿用');
 await opt('first','loss');await lacks(id,'改回原图重核签字','3 / 3','已冻结 P@2');
 await mark(id,'R05 · 前 · 旧本人卡、演练和占用页不能跨确认轮次发卡');
 await b1();await click('选择来访队','对照竞技场原卡','修订 P@2','演练复述时机','查看局间卡');
 await amend();await permit();await click('条件变化');
 await back('B03');await has(id,'R05 · 失效占用页按新代次撤回','原核对已失效');
 await lacks(id,'R05 · 旧页不重发占用或角色','核准三人占用','乙守中','甲守左');
 await back('B04');await has(id,'R05 · 旧窗口也显示未核准','房间或席位未核准，停止发卡');
 await back('B02');await has(id,'R05 · 旧分席演练无接应许可','暂停本人任务');
 await lacks(id,'R05 · 旧分席条件不发指令','可独立接左','换一组练习条件');
 await back('B01');await has(id,'R05 · 旧版本对照不显示当时任务','暂停本人任务');
 await lacks(id,'R05 · 原位对照不恢复建议','先看中区','赛前 P@1','修订 P@2');
 await forward('B02');await click('查看局间卡');await has(id,'R05 · 前进与显式回核同样未批准','房间或席位未核准，停止发卡');
 await click('核实无误','核对三人占用');await permit();
 await has(id,'R05 · 原图未改判也须重核且重签','资格已补齐，待重签','局间本人确认 0 / 3');
 await back('B03');await p.getByLabel('乙单独退出').selectOption('no');
 await click('返回局间复述');await has(id,'R05 · 乙无退路停签','支援条件未满足','乙无法独立撤回');
 await click('重开');await opt('first','loss');
 await has(id,'R05 · 回原地图保留退出否决','支援条件未满足','乙无法独立撤回');
 await lacks(id,'R05 · 已知退路否决不得恢复主卡','赛前 P@1 · 乙只接一路','重核并冻结');
 await click('核对三人占用');await p.getByLabel('乙单独退出').selectOption('yes');
 await click('返回局间复述');await has(id,'R05 · 退路补证不恢复批准','资格已补齐，待重签','局间本人确认 0 / 3');
 // R05 · 任一资格失效，赛果只改分数，不代替事件核准。
 const r05Off=async(what,why,where)=>{
  const label='R05 · '+what+' · '+where;
  await has(id,label+' 清退签字',why,'局间本人确认 0 / 3');
  await lacks(id,label+' 不能发卡或代签','赛前 P@1 · 乙只接一路','仅用保家底案','沿用原口令','增加接收方复述','查左出口','丙确认本人任务','重核并冻结','已冻结 P@2');
  await check(id,label+' 保留实际否决',await button(what).getAttribute('aria-pressed'),'true');
 };
 const r05Ready=async why=>{
  await has(id,'R05 · '+why+' 资格已核，未重新给卡','资格已补齐，待重签','0 / 3');
  await lacks(id,'R05 · '+why+' 旧签字无效','仅用保家底案','赛前 P@1 · 乙只接一路','重核并冻结','已冻结 P@2','占用已核准');
  await amend();
  await has(id,'R05 · '+why+' 回核本图占用','乙只能守中或接应一路','核准三人占用');
  await permit();
  await has(id,'R05 · '+why+' 重新批准占用后清零','占用已核准','0 / 3','资格已补齐，待重签');
  await click('乙确认本人任务','甲 · 左侧','甲确认本人任务');
  await has(id,'R05 · '+why+' 缺丙不冻结','2 / 3','还缺丙');
  await lacks(id,'R05 · '+why+' 不复活前轮签收','已冻结 P@2','重核并冻结');
  await click('丙 · 右侧','丙确认本人任务','重核并冻结');
  await has(id,'R05 · '+why+' 补齐且再验才启用','已冻结 P@2','3 / 3');
 };
 for(const [what,why,renew] of [['保底失效','保底失效，不发卡','已确认可用'],['条件变化','房间或席位未核准，停止发卡','核实无误']]){
  await fresh('B04');await click('核对下一局');await amend();await permit();
  await mark(id,'R05 · 前 · 第二版退件 '+what+' 后待裁再首负');
  await click('乙确认本人任务',what);
  await r05Off(what,why,'首次');
  await opt('first','pending');await opt('first','loss');
  await r05Off(what,why,'待裁后恢复原局');
  await click('回查系列');await has(id,'R05 · 仅恢复赛务 '+what,'0 比 1','6 个未消耗','竞技场 · 下一局');
  await click('核对局间调整');await r05Off(what,why,'M02 主动返回');
  await back('M02');await back('B04');await r05Off(what,why,'历史页');
  await click(renew);await r05Ready(what);
 }
 for(const flip of [true,false]){
  const first=flip?'条件变化':'保底失效',other=flip?'保底失效':'条件变化';
  await enter();await amend();await permit();
  await mark(id,'R05 · 前 · 双否决切图、跨域与撤改，先改'+first);
  await main.locator('summary').filter({hasText:'演练许可边界'}).click();
  await click('到开赛前 1 毫秒',first,other);
  await has(id,'R05 · 同时否决 '+first,'保底也已失效','房间或席位未核准','19:02:29.999');
  await opt('first','win');await has(id,'R05 · 更改主场不恢复未核席位 '+first,'第二局 · 四湖','房间或席位未核准，停止发卡');
  await click('重开','换图重开','待裁','重开');await opt('first','loss');
  await has(id,'R05 · 先核重开地图 '+first,'0 比 0','重开绑定冲突');
  await account('切到空工作区');await account('重验教甲的教学许可');await click('局间与赛后');
  await click('原图原席原文明');await opt('first','loss');
  await has(id,'R05 · 跨域原图恢复不重置否决及时刻 '+first,'保底也已失效','房间或席位未核准','19:02:29.999');
  await click(flip?'已确认可用':'核实无误');
  await r05Off(first,flip?'房间或席位未核准，停止发卡':'保底失效，不发卡','只补另一处');
  await opt('second','win');await opt('first','win');await opt('first','loss');
  await has(id,'R05 · 重核旧后继 '+first,'后继待复核');
  await click('重核后继局位');await r05Off(first,flip?'房间或席位未核准，停止发卡':'保底失效，不发卡','后继重核后');
  await click(flip?'核实无误':'已确认可用');
  await has(id,'R05 · 两项资格明确恢复仍须重签 '+first,'资格已补齐，待重签','局间本人确认 0 / 3','19:02:29.999');
  await click('模拟提前开赛并关闭辅助');
  await has(id,'R05 · 到点关停 '+first,'当前内容不可用','19:02:30 起停止局间辅助');
  await lacks(id,'R05 · 晚到无恢复 '+first,'资格已补齐','仅用保家底案','增加接收方复述');
 }
 id='AC099';
 const closed=async label=>{
  const body=await p.locator('body').innerText();
  const names=await p.locator('button:visible').allInnerTexts();
  await check(id,label,[names,body.includes('当前内容不可用'),/核对下一局|甲确认|乙确认|核准三人|系列备战|导出|分享|重试|试算|赛前预案|重开赛前|检查并生成|接收方复述/.test(body)], [['模拟赛后重新核权'],true,false]);
 };
 for(const [edge,reason] of Object.entries({'换教练身份':'当前席位不提供局间辅助','实战暂停':'暂停期间仍停止辅助','撤回本队授权':'当前内容不可用','到 19:03 关闭':'19:03 起停止辅助'})){
  await enter();await mark(id,'前·'+edge);
  if(edge==='到 19:03 关闭'){
   await main.locator('summary').filter({hasText:'演练许可边界'}).click();await click('未提前开赛，至截止前 1 毫秒');
   await has(id,'许可最末一毫秒','19:02:59.999','余 1 秒');
  }else await main.locator('summary').filter({hasText:'演练许可边界'}).click();
  await click(edge);
  await has(id,edge,reason);await closed(edge+'清退按钮与旧正文');
 }
 await enter();await amend();await permit();
 await mark(id,'前·先报开赛，确认消息后到达');
 await main.locator('summary').filter({hasText:'演练许可边界'}).click();
 await click('发送本人确认，开赛后才抵达');
 await check(id,'不同许可代次拒收',await p.locator('#toast').innerText(),'晚到回复已丢弃。');
 await closed('迟到回执不更新旧版');
 await b1();const oldLink=p.url();
 await click('选择来访队','看局间变化');await amend();await permit();await click('甲 · 左侧','甲确认本人任务');
 await mark(id,'前·复述进行中过早开赛，旧栈含 B03、B04、B01');
 await main.locator('summary').filter({hasText:'演练许可边界'}).click();
 await click('到开赛前 1 毫秒');await has(id,'早开前可读','19:02:29.999','1 / 3');
 await click('模拟提前开赛并关闭辅助');
 await has(id,'提前开赛立即闭锁','19:02:30 起停止局间辅助');
 await closed('跨模块、导出、共享、重试和旧计划入口撤去');
 await p.goBack();await closed('后退旧占用页');
 await p.goBack();await closed('后退旧局间页');
 await p.goForward();await closed('前进仍不重发');
 await p.goto(oldLink);await closed('本窗口原项目链接不可重开');
 id='AC100';
 await mark(id,'前·独立重核赛后用途');
 await click('模拟赛后重新核权');
 await has(id,'原卡、完整累计和独立时差','首差 · 第二笔晚 2 秒','12:10 到期','缺 20 木','12:12','12:31 · 晚 1 秒','12:32 转向','不能归因');
 await lacks(id,'赛后不重发旧卡','仅用保家底案','增加接收方复述','个人预案','赛前预案');
 await click('回查实际裁定');
 await has(id,'回到第二局生效记录','第二局 · 竞技场','原卡 P@2','已复述');
 await click('复核第二局执行');
 for(const [name,ms] of Object.entries({'乙实收':711999,'首笔实付':720000,'第二笔实付':732000,'到场':751000,'对手转向':752000})){
  await mark(id,'前·按原字段回查'+name);
  await click('查'+name);
  await check(id,'进入原证 '+name,new URL(p.url()).hash,'#M04');
  await has(id,'同局同版 '+name,name,'第二局竞技场',ms+' 毫秒','P@2');
  await back('B04');
  await has(id,'回原差异行 '+name,'首差 · 第二笔晚 2 秒');
  await check(id,'焦点还原 '+name,await p.locator(':focus').innerText(),'查'+name);
 }
 for(const [track,removed] of [['缺首笔','查首笔实付'],['缺复述','查乙实收']]){
  await mark(id,'前·切换 '+track);
  await click(track);
  await has(id,'保留独立证据 '+track,'首差待核','12:12 · 20 木 · 晚 2 秒','12:31 · 晚 1 秒','甲轨显示已发');
  await lacks(id,'失证不续用旧判断 '+track,'首差 · 第二笔','缺 20 木',removed);
  await click('查第二笔实付');await has(id,'独立定位有效 '+track,'732000 毫秒','独立交易标识');await back('B04');
  await has(id,'原差异仍待核 '+track,'首差待核');
 }
 await click('已取消');
 await has(id,'改核退出','12:08 合法取消','退出轨缺失','取消后扣款');
 await lacks(id,'取消后停止原约判词','晚 2 秒','晚 1 秒');
 await click('先迟付再取消');await has(id,'早先偏差保留','首差 · 首笔晚 1 毫秒');
 await click('第二笔压线');await has(id,'压线不算迟付','首差 · 到场晚 1 秒');
 await click('第二笔超 1 毫秒');await has(id,'翻转回第二笔','首差 · 第二笔晚 1 毫秒');
 await click('两项压线');await has(id,'核验范围无偏离','范围内未见偏差');
 await click('完整');await has(id,'从完整原题重取','首差 · 第二笔晚 2 秒');
 // 第八版。底页同为 B01，必须核对实际任务、原位和详情，不能靠相同页址判定。
 id='AC101';
 const access=p.locator('#app [data-a=access]'),dlg=p.locator('#panel'),note=p.locator('#svNote');
 const deskRow=k=>dlg.locator('[data-a=svContinue][data-id="'+k+'"]');
 const groups=()=>dlg.locator('details[id^=svAt-][open]').evaluateAll(xs=>xs.map(x=>x.id.slice(5)).sort());
 const names={plan:'重开赛前计划',branch:'重开渡口分支',report:'续读报告'};
 const details={plan:'赛前计划 P@1',branch:'独立预置版 1 · FG-01',report:'第 03 章 F303'};
 const settle=()=>p.evaluate(async()=>{await document.fonts.ready;await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r())))});
 const baseValues=async()=>[new URL(p.url()).hash,await main.locator('h1').first().innerText(),
   await main.locator('[data-key=press][aria-pressed=true]').getAttribute('data-id'),
   await main.locator('[data-key=recover][aria-pressed=true]').getAttribute('data-id')];
 const beforeBase=['#B01','停追，先保本地采集','home','3'];
 const enterDesk=async label=>{
  await b1();await click('本家受压','3 秒');
  await check(id,label+' 底页原条件',await baseValues(),beforeBase);
  await access.click();await dlg.locator('[data-a=desk]').click();await note.fill('临时核对左侧采集');
  await check(id,label+' 原始折叠与私注',[await groups(),await note.inputValue()],[[],'临时核对左侧采集']);
 };
 const closeDesk=async (label,mouse=false)=>{
  if(mouse)await dlg.getByRole('button',{name:'关闭当前层',exact:true}).click();
  else await p.keyboard.press('Escape');
  await dlg.waitFor({state:'hidden'});await settle();
  await check(id,label+' 关层直接回资料按钮及原条件',[await access.evaluate(e=>document.activeElement===e),
    await baseValues(),await note.count()],[true,beforeBase,0]);
 };
 const checkRow=async (k,label,opened)=>{
  await dlg.waitFor({state:'visible'});await settle();
  const row=deskRow(k);
  const state=await row.evaluate((e,body)=>{
   const section=e.closest('.sv-row'),detail=section.querySelector('details'),text=detail.querySelector('p');
   const panel=e.closest('dialog'),box=panel.getBoundingClientRect(),head=panel.querySelector('.panel-head').getBoundingClientRect();
   const top=Math.max(0,box.top+panel.clientTop,head.bottom),bottom=Math.min(innerHeight,box.top+panel.clientTop+panel.clientHeight);
   const left=Math.max(0,box.left+panel.clientLeft),right=Math.min(innerWidth,box.left+panel.clientLeft+panel.clientWidth);
   const within=(b,m=0)=>b.left-m>=left&&b.top-m>=top&&b.right+m<=right&&b.bottom+m<=bottom;
   const css=getComputedStyle(e),outline=parseFloat(css.outlineWidth),pad=outline+parseFloat(css.outlineOffset);
   const a=e.getBoundingClientRect(),b=section.getBoundingClientRect();
   const ring=outline>0&&css.outlineStyle!=='none'&&!['transparent','rgba(0, 0, 0, 0)'].includes(css.outlineColor)&&within(a,pad);
   return [panel.querySelector('#ptitle').innerText,e.innerText,e.dataset.id,detail.id,detail.open,
     text.checkVisibility({visibilityProperty:true,opacityProperty:true})&&text.innerText.includes(body),
     document.activeElement===e,within(a),document.elementFromPoint(a.x+a.width/2,a.y+a.height/2)?.closest('button')===e,
     ring,within(b.height<=bottom-top?b:section.querySelector('strong').getBoundingClientRect())];
  },details[k]);
  await check(id,label+' 原行、展开、正文、焦点、几何、私注与底页同次取证',[state,await groups(),await note.inputValue(),await baseValues()],
    [['我的学院',names[k],k,'svAt-'+k,true,true,true,true,true,true,true],opened.slice().sort(),'',beforeBase]);
 };
 const land=async(k,label)=>{
  await dlg.waitFor({state:'hidden'});await settle();
  await check(id,label+' 任务页及清私注',[new URL(p.url()).hash,await note.count()],[k==='report'?'#M06':'#B01',0]);
  if(k==='plan'){
   await has(id,label+' 首图原版','计划 P@1','SER-3@1','SET@1','原席乙负责机动','乙 · 法兰克','首图赛前 0 比 0，余 9 个文明');
   await check(id,label+' 原席激活',await button('乙 · 队长').getAttribute('aria-pressed'),'true');
   await lacks(id,label+' 不与个人分支串接','west@3','已冻结 P@2');
  }else if(k==='branch'){
   await has(id,label+' 独立分支','本人预存分支','A 席','未关联备战计划','west@3','ferry@1','n0@1','n1@1','拟启 25:22','西坡 2 倍','1522000 毫秒');
   await lacks(id,label+' 不填系列或原计划','SER-3@1','计划 P@1');
  }else await has(id,label+' 原句与原章','F303','续投令','第 03 章');
 };
 await enterDesk('R5 只开本人层');await closeDesk('R5 只开本人层');
 for(const k of ['plan','branch','report']){
  const tag='R5 B01 → '+k;
  await mark(id,tag+' 前·底页带有非默认现场与恢复耗时');
  await enterDesk(tag);
  if(k==='report')await deskRow(k).press('Enter');else await deskRow(k).click();
  await land(k,tag);
  if(k==='branch'){
   await click('重开渡口预存分支');
   await has(id,tag+' 续开本人分支仍见原版本','本人分支 west@3','ferry@1 · n0@1 → n1@1','原拟启 25:22');
   await check(id,tag+' 仅显式进入 B02 时重开原镜头',[new URL(p.url()).hash,await p.locator('#b-time').inputValue(),
    await button('西坡 2 倍').getAttribute('aria-pressed'),(await p.locator('#b-source').innerText()).includes('42 秒')],['#B02','25:22','true',true]);
   await back('B01');await land(k,tag+' 从 B02 先回 B01');
  }
  await p.goBack();await checkRow(k,tag,[k]);
  if(k==='plan'){
   await p.goForward();await land(k,tag+' 再次前进');await p.goBack();await checkRow(k,tag+' 二次后退',[k]);
   await note.fill('本次换到独立分支');await deskRow('branch').click();
   await land('branch',tag+' 换行');await p.goBack();await checkRow('branch',tag+' 只还焦新行',['plan','branch']);
  }
  await closeDesk(tag,k==='branch');
 }

};
