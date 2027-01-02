'use strict';
// 预期独立读取冻结表。只对当前单文件做键盘、点击和可见字段核对。
const fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,path.basename(path.dirname(__dirname))==='13-product'?'../..':'../../../../..');
function csv(file){
 const rows=fs.readFileSync(path.join(root,file),'utf8').trim().split(/\r?\n/).map(line=>{
  let part='',q=false,out=[];
  for(let i=0;i<line.length;i++){
   if(line[i]==='"'){if(q&&line[i+1]==='"'){part+='"';i++}else q=!q}
   else if(line[i]===','&&!q){out.push(part);part=''}
   else part+=line[i];
  }
  out.push(part);return out;
 });
 const header=rows.shift();
 return rows.map(values=>Object.fromEntries(header.map((k,i)=>[k,values[i]])));
}
const examples=csv('13-product/13B1-layers.csv'),fields=csv('13-product/13B1-fields.csv');
const sentences=csv('09-ai-review/09F-sentences.csv'),claims=csv('09-ai-review/09F-claims.csv');
const atoms=JSON.parse(fs.readFileSync(path.join(root,'09-ai-review/09F-input.json'),'utf8')).atoms;
const who={scene:'场景',system:'系统',AB:'双方',A:'A',B:'B'};
const phase={process:'过程',simulation:'条件推演',prior_A:'A 当时可知',prior_B:'B 当时可知',reveal:'揭晓'};
module.exports=async({p,fresh,mark,check,width,assert,button,act})=>{
 const select=(a,id)=>p.locator('[data-a="'+a+'"]'+(id==null?'':'[data-id="'+id+'"]'));
 const hit=async(a,id)=>{await select(a,id).focus();await p.keyboard.press('Enter')};
 const read=sel=>p.locator(sel).innerText();
 const lineOf=id=>sentences.find(s=>s.id===id.split('.')[0]);
 const title=id=>'第 '+lineOf(id).chapter+' 章 · '+lineOf(id).display_unit+' · '+id;
 const field=id=>fields.find(f=>f.原子===id);
 const resume=async()=>{await hit('back');await p.locator('.mr-claim-title').waitFor()};
 const focus=()=>p.evaluate(()=>[document.activeElement.dataset.a,document.activeElement.dataset.id]);
 const chapter=n=>hit('mrChapter',String(n));
 const defaultLayer=async x=>{
  const side=x[0];
  if(!await select('mrLayer',x).count())await hit('mrTower',side);
  await hit('mrLayer',x);
 };
 const material=async(id,key,code)=>{
  const f=field(id);
  await check(code,key+' → '+id+' · 字段、主体和来源',await read('.mr-source-title'),id+' · '+f.证据主体与对象);
  const summary=p.locator('#m-source-range summary');
  await summary.press('Enter');
  const attrs=await p.locator('#m-source-range dd').allInnerTexts();
  await check(code,key+' · 原行、原项和时界',[attrs[0].split('，')[0],attrs[1],attrs[3]],['双汊渡口 · 教学原单第 '+atoms[id].line+' 行',id+' · '+atoms[id].part,f.原字段及游戏时界]);
  await mark(code,key+' · 所见原件',[await read('.mr-value'),await read('.mr-material')]);
 };
 await fresh('M05');
 const L='AC026';
 for(const ex of examples){
  const key=ex.落句,ids=ex.逐件回查.split(' ');
  await mark(L,ex.层+' · '+ex.实例键+' · 打开分层明细');
  await defaultLayer(ex.层);
  if(await select('mrInstance',ex.实例键).count())await hit('mrInstance',ex.实例键);
  const stem=[ex.层,ex.主体,ex.显示单元,key];
  const selected=async()=>{const v=(await read('.mr-example-id')).split(' · ');return [v[0],...v.slice(2)]};
  await check(L,key+' 行、主体、单元、子句',await selected(),stem);
  await check(L,key+' 原件集合',await act('mrAtom').locator('small').allInnerTexts(),ids);
  await mark(L,key+' 结论',await read('.mr-conclusion'));
  await act('mrReport').click();
  await check(L,key+' 原报告定位',await read('.mr-claim-title'),title(key));
  for(const id of ids){
   await mark(L,key+' · 追到 '+id,await read('[data-a="mrClaim"][aria-pressed="true"]'));
   await hit('mrAtom',id);
   await material(id,key,L);
   await resume();
   await check(L,key+' 退回原段原按钮',[await read('.mr-claim-title'),await focus()],[title(key),['mrAtom',id]]);
  }
  await hit('back');
  await p.locator('.mr-example-id').waitFor();
  await check(L,key+' 返回分层原行原列',[await selected(),await focus()],[stem,['mrReport',ex.实例键]]);
 }
 await mark(L,'撤结算并复位');
 await defaultLayer('M7');await hit('mEnd','none');
 await check(L,'M7 撤回结果',await read('.mr-conclusion'),'胜负待核 · 时长待核');
 await hit('mrReport');
 await check(L,'移除整份后禁用依赖，仍可查独立过程',[/B 胜|28:00|玩家二获胜/.test(await read('main')), (await read('main')).includes('1680 秒观测窗')],[false,true]);
 await hit('mEnd','ok');
 await check(L,'补件恢复',/玩家二获胜/.test(await read('.mr-body')),true);
 await mark(L,'全撤原件，确认本地旧原件入口不保留旧标题或恢复部分结算');
 await hit('mrAtom','E11.end');
 await hit('mEnd','none');
 await check(L,'原件页已撤，禁止由整份缺失退回部分结算',[await read('main h1'),await select('mEnd','gap').count(),/E11|末读|认输|28:00|B 胜/.test(await read('main'))],['当前原件不可用',0,false]);
 await hit('mEnd','ok');
 await check(L,'明确恢复核对原字段',await read('.mr-value'),'28:00 · 局内结束 · 1680000 毫秒');
 await mark(L,'只撤独立结束，追六处实际依赖；再查独立原件');
 await hit('mEnd','gap');await hit('mrReturnClaim','F103.5');
 for(const key of ['F103.3','F103.4','F103.5','F215.1','F313.1','F611.3']){
  await chapter(Number(lineOf(key).chapter));await hit('mrSentence',lineOf(key).id);await hit('mrClaim',key);
  await check(L,key+' 所依结束或顺序撤回',[await read('[data-a=mrClaim][aria-pressed=true]'),/B 胜|28:00|玩家二获胜/.test(await read('main'))],['〔依据缺失，暂停本项〕',false]);
 }
 await hit('mrClaim','F611.2');await hit('mrAtom','E08.arrive');
 await check(L,'同句其他独立子项仍可查',await read('.mr-value'),'26:22 · 整队抵达 · 1582000 毫秒');
 await hit('mrReturnClaim','F611.2');await chapter(1);await hit('mrSentence','F103');await hit('mEnd','ok');
 await check(L,'同版记录与顺序重配',await read('[data-a=mrSentence][aria-pressed=true] span'),lineOf('F103').text);
 // 第二版。逐件反查和由同一原单主动改选，共五种出发点、五个目标字段、两个出口。
 const outcomes=[
  ['E11.last','F103.1','第 1680 秒 · 末次观测','末次可读状态在第 1680 秒。只提供观测上限。'],
  ['E11.resign','F103.2','A · 认输信号','A 在第 1680 秒发出认输信号。单凭信号无法确定胜负。'],
  ['E11.end','F103.5','B 胜 · 28:00','28:00，独立局内记录确认比赛结束、B 胜。'],
  ['E11.sequence','F103.4','末读 → A 认输 → 局内结束','28:00 同刻依次为末读、A 认输、局内结束。'],
  ['E11.event','F103.6','本局无赛事裁定','没有赛事通道，本局无赛事裁定。']
 ];
 const route=()=>new URL(p.url()).hash;
 const history=async(page,forward=false)=>{
  if(forward)await p.goForward();else await p.goBack();
  await p.waitForURL('**#'+page);
 };
 const chosen=()=>read('[data-a=mrClaim][aria-pressed=true]');
 const atomTag=()=>read('[data-a=mrAtom][aria-pressed=true] small');
 const activeField=()=>read('[data-a=mrField][aria-pressed=true] small');
 const clause=key=>claims.find(c=>c.claim===key);
 const revertGap={'F103.1':'末次可读状态在第 1680 秒。','F103.2':'玩家一在第 1680 秒发出认输信号。','F103.6':'本局无赛事裁定。'};
 const checkEnd=async(out,entry,mode,label)=>{
  const [id,key,value]=entry,layer=out==='mrAnalyze',code=layer?'AC026':'AC027';
  const supplied=mode==='ok'||mode==='gap'&&Object.hasOwn(revertGap,key);
  const refs=clause(key).support.split(' ').filter(a=>mode==='ok'||mode==='gap'&&!['E11.end','E11.sequence'].includes(a));
  const appText=await read('main');
  const result=layer?(supplied?value:id==='E11.end'?'胜负待核 · 时长待核':id==='E11.sequence'&&mode==='gap'?'缺独立结束 · 同刻顺序待核':'本项依据待核'):
    mode==='ok'?clause(key).segment:mode==='gap'&&supplied?revertGap[key]:'〔依据缺失，暂停本项〕';
  await check(code,label+' · '+mode+' · 业务值、子句和实际依据',
    [route(),layer?(await read('.mr-example-id')).split(' · ').at(-1):await read('.mr-claim-title'),layer?await read('.mr-conclusion'):await chosen(),
     await act('mrAtom').locator('small').allInnerTexts(),await p.locator('[data-a=mrAtom][aria-pressed=true] small').allInnerTexts()],
    [layer?'#M05':'#M06',layer?key:title(key),result,refs,supplied?[id]:[]]);
  if(mode!=='ok')await check(code,label+' · 禁止恢复胜负或局长',[appText.includes('胜负待核'),appText.includes('时长待核'),/28:00|玩家二获胜|B 胜/.test(appText)],[true,true,false]);
 };
 for(const [fromId,fromClaim] of outcomes){
  for(const entry of outcomes){
   const [id,key,,material]=entry;
   for(const out of ['mrRead','mrAnalyze']){
    const dest=out==='mrRead'?'M06':'M05',code=out==='mrRead'?'AC027':'AC026';
    const label=fromClaim+' → '+fromId+' → '+id+' → '+dest+' '+key;
    await fresh('M06');await chapter(1);await hit('mrSentence','F103');await hit('mrClaim',fromClaim);
    await mark(code,label+' · 原引文',await chosen());
    await hit('mrAtom',fromId);
    if(fromId!==id)await hit('mrField',id);
    await check(code,label+' · 先核同单原字段',[await activeField(),await read('.mr-material')],[id,material]);
    await hit(out,id);await checkEnd(out,entry,'ok',label);
    await history('M04');
    await check(code,label+' · 后退保留新选与出口焦点',[await activeField(),await focus()],[id,[out,id]]);
    await history(dest,true);await checkEnd(out,entry,'ok',label+' · 前进');
    if(fromId===id){
     await hit('mEnd','gap');await checkEnd(out,entry,'gap',label+' · 仅撤结束');
     await history('M04');
     const keep=Object.hasOwn(revertGap,key);
     await check(code,label+' · 缺件后退至原单，合法独立项不丢失',
      [await act('mrAnalyze').count(),await act('mrRead').count(),keep?await read('.mr-material'):(await read('main')).includes('所选原字段已缺失')],
      [keep?1:0,keep?1:0,keep?material:true]);
     await history(dest,true);
     await checkEnd(out,entry,'gap',label+' · 前进没有补件');
     await hit('mEnd','ok');await checkEnd(out,entry,'ok',label+' · 先补独立结束');
     await hit('mEnd','none');await checkEnd(out,entry,'none',label+' · 整撤');
     await history('M04');
     await check(code,label+' · 整撤后无原件出口或旧字段',[await read('main h1'),await act('mrField').count(),await act('mrAnalyze').count(),await act('mrRead').count()],['当前原件不可用',0,0,0]);
     await history(dest,true);
     await checkEnd(out,entry,'none',label+' · 全撤前进');
     await hit('mEnd','ok');await checkEnd(out,entry,'ok',label+' · 明确重配');
    }
    await button('回双方概览').press('Enter');
    await check(code,label+' · 回概览仍选当前字段',[route(),await p.locator('[data-key=atom][aria-pressed=true]').getAttribute('data-id')],['#M03',id]);
    await history(dest);await history('M04');await history('M06');
    await check(code,label+' · 返回保留最初引文和焦点',[await read('.mr-claim-title'),await focus()],[title(fromClaim),['mrAtom',fromId]]);
   }
  }
 }
 await fresh('M05');await defaultLayer('M5');
 await check(L,'M5 的先后次序未被 M7 的同刻次序替换',await read('.mr-conclusion'),'续投令早于末车被毁 6 秒');
 // 从主题入口再查同一字段，不能回到本层的第一条示例。
 for(const entry of outcomes){
  const [id,key]=entry;
  await fresh('M06');await chapter(1);await hit('mrSentence','F103');await hit('mrClaim',key);
  await mark(L,'结算主题反查 · '+id,await chosen());
  await hit('mrTopic',id);
  await check(L,key+' · 主题内容',await read('.mr-material'),entry[3]);
  await hit('mrAnalyze',id);
  await checkEnd('mrAnalyze',entry,'ok','从 M7 主题看本项分析');
  await history('M05');await p.locator('.mr-topic').waitFor();
  await hit('mrReturnClaim',key);
  await checkEnd('mrRead',entry,'ok','从 M7 主题返回原报告');
 }
 for(const [id,key,analysis] of [
  ['E03.wood','F502.2','可另用 20 木'],['E03.reserve','F502.2','可另用 20 木'],
  ['E03.a3','F503.7','240/300 设施秒 · 80%'],['E03.a4','F503.7','240/300 设施秒 · 80%'],
  ['E03.pop','F504.2','满人口 30 秒 · 受阻 10 设施秒']]){
  await fresh('M06');await chapter(5);await hit('mrSentence',key.split('.')[0]);await hit('mrClaim',key);
  await mark(L,'同类反查 · '+id,await chosen());
  await hit('mrTopic',id);await hit('mrAnalyze',id);
  await check(L,key+' · 同源字段另验',[await read('.mr-conclusion'),await atomTag(),(await read('.mr-example-id')).split(' · ').at(-1)],[analysis,id,key]);
 }
 const D='AC028';
 await fresh('M05');
 for(const [layer,instance,atom,when] of [['L2','renew','E04.order','24:18 · B 下令 p2 · 1458000 毫秒'],['L2','renew','E05.destroy','24:24 · A 的 a5–a8 摧毁第一批末车 r2 · 1464000 毫秒'],['M6','castleA','E04.build','18:40 · A 进入城堡时代 · 1120000 毫秒'],['M6','castleB','E04.build','18:00 · B 进入城堡时代 · 1080000 毫秒']]){
  await mark(D,layer+' → '+atom+' → '+instance);
  await defaultLayer(layer);await hit('mrInstance',instance);
  await act('mrReport').click();
  const loc=instance==='renew'?'F218.1':instance==='castleA'?'F207.2':'F208.1';
  const timeline=instance==='renew'?'续投令 24:18 · 末车被毁 24:24 · 相差 6 秒':instance==='castleA'?'A 升至城堡时代 18:40':'B 升至城堡时代 18:00';
  await check(D,instance+' M06 第 02 章 · 核原文、子句与时刻',[route(),await read('#mr-chapter'),await read('.mr-claim-title'),await read('[data-a=mrSentence][aria-pressed=true] span'),await chosen(),await read('.mr-time-reading')],['#M06','02　比赛进程与双方战略',title(loc),lineOf(loc).text,clause(loc).segment,timeline]);
  const visibleReading=await p.locator('.mr-time-reading').evaluate(el=>{
   const r=el.getBoundingClientRect();
   const at=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);
   return r.height>0&&r.top>=0&&r.bottom<=innerHeight&&el.contains(at);
  });
  await check(D,instance+' · 时刻在原句落点同屏可见且未盖住',visibleReading,true);
  if(atom==='E04.order')await p.screenshot({path:'/private/tmp/aoe13-report-'+width+'-chapter.png'});
  await select('mrAtom',atom).click();
  await check(D,'核对原件突出时刻',await read('.mr-value'),when);
  await act('mrReturnLayer').click();
  await check(D,'由原件主动回原项',[await select('mrLayer',layer).getAttribute('aria-pressed'),await select('mrInstance',instance).getAttribute('aria-pressed'),(await read('main')).includes('所选原字段 · '+atom)],['true','true',true]);
 }
 const P='AC029';
 await fresh('M05');
 await mark(P,'压门与控渡，撤控制轨并回报告');
 await defaultLayer('L4');
 await check(P,'交集只按后起早止',await read('.mr-conclusion'),'两路重合 20 秒');
 await hit('mControl');
 await check(P,'缺控制轨',await read('.mr-conclusion'),'缺少控制轨，重合时长待核');
 await hit('mrReport');
 await check(P,'原句撤回，独立压门记录可读',[await read('[data-a="mrClaim"][aria-pressed="true"]'),await act('mrAtom').locator('small').allInnerTexts()],['〔依据缺失，暂停本项〕',['E09.attack']]);
 await hit('mrAtom','E09.attack');
 await check(P,'独立压门仍有时间',(await read('.mr-material')).includes('[25:50,26:10)'),true);
 await hit('mrReturnLayer');
 await defaultLayer('L5');await hit('mrInstance','interval');
 await check(P,'接触记录不随控制撤回',[await read('.mr-conclusion'),(await read('main')).includes('不能当作停战时间')],['23:40 → 25:50 · 相隔 130 秒',true]);
 await defaultLayer('L7');
 await check(P,'替代解释保留',await read('.mr-conclusion'),'旧损和第二轮兵力强度');
 await defaultLayer('L4');await hit('mControl');
 await check(P,'恢复控制轨',await read('.mr-conclusion'),'两路重合 20 秒');
 // 第二版。FG-05 的清退和恢复不授予 FG-01 的结算或控制轨。
 const suspended='〔依据缺失，暂停本项〕';
 const nav=page=>p.locator('.m-nav [data-page="'+page+'"]').press('Enter');
 const proofCheck=async(label,control,result)=>{
  await chapter(3);await hit('mrSentence','F308');await hit('mrClaim','F308.1');
  await check(P,label+' · 渡口与东门分轨',[await chosen(),await act('mrAtom').locator('small').allInnerTexts()],
   control?[clause('F308.1').segment,['E07.block','E09.attack']]:[suspended,['E09.attack']]);
  await hit('mrSentence','F313');await hit('mrClaim','F313.1');
  await check(L,label+' · 揭晓与事前解释分离',[await chosen(),await act('mrAtom').locator('small').allInnerTexts()],
   result==='ok'?[clause('F313.1').segment,['E10.control','E11.end','E10.lock']]:[suspended,['E10.control','E10.lock']]);
  await hit('mrClaim','F313.2');
  await check(L,label+' · 认输另按撤证范围核对',await chosen(),result==='none'?suspended:clause('F313.2').segment);
 };
 for(const withdrawn of ['none','gap']){
  await fresh('M05');await defaultLayer('L4');
  await mark(P,'撤 FG-01 控制轨和 '+withdrawn+'，再缩小资料范围',await read('.mr-conclusion'));
  await hit('mControl');await defaultLayer('M7');await hit('mEnd',withdrawn);
  await hit('mrReport');await proofCheck('缩域前',false,withdrawn);
  await p.locator('header [data-a=access]').click();await hit('shrink');
  await check(P,'同人同空间仅撤 FG-05 后的比赛库',[route(),await read('#match-list'),(await read('.ctx')).includes('教甲 · 教学 W')],['#M01','8 局 · 9 份素材',true]);
  await button('打开概览').click();await button('结算').press('Enter');
  await check(L,'重开 FG-01 未补回结算',[(await read('.m-compare')).includes('胜负待核'),/B 胜|28:00/.test(await read('.m-compare'))],[true,false]);
  await button('查看分层依据').press('Enter');
  await check(L,'原局 M7 待核',await read('.mr-conclusion'),'胜负待核 · 时长待核');
  await defaultLayer('L4');
  await check(P,'重开 L4 未补回控制',await read('.mr-conclusion'),'缺少控制轨，重合时长待核');
  await hit('mrReport');await proofCheck('缩域后',false,withdrawn);
  await history('M05');
  await check(P,'浏览器后退仍不补轨',await read('.mr-conclusion'),'缺少控制轨，重合时长待核');
  await history('M06',true);await proofCheck('浏览器前进',false,withdrawn);
  await p.locator('header [data-a=access]').click();await hit('svIdentity','guest');
  await check(P,'访客空域不承接原私人内容',[await p.locator('#match-list').count(),(await read('main')).includes('空工作区')],[0,true]);
  await p.locator('header [data-a=access]').click();await hit('svIdentity','owner');
  await check(P,'切回本人后仍须重查原范围',await read('#match-list'),'8 局 · 9 份素材');
  await button('打开概览').click();await nav('M06');await proofCheck('切回本人',false,withdrawn);
  await nav('M01');await p.locator('#m-permission summary').press('Enter');await hit('reopenList');
  await check(P,'重新授权比赛库仅补 FG-05',await read('#match-list'),'9 局 · 10 份素材');
  await button('打开概览').click();await nav('M06');await proofCheck('重开全库',false,withdrawn);
  if(withdrawn==='none'){
   await hit('mEnd','ok');await proofCheck('只补结算',false,'ok');
   await hit('mrSentence','F308');await hit('mControl');
  }else{
   await hit('mrSentence','F308');await hit('mControl');await proofCheck('只补控制轨',true,'gap');
   await hit('mEnd','ok');
  }
  await proofCheck('明确分步补回',true,'ok');await nav('M05');await defaultLayer('M7');
  await check(L,'重配后才复现胜方和时长',await read('.mr-conclusion'),'B 胜 · 28:00');
  await defaultLayer('L4');await check(P,'补回控制才复现重合',await read('.mr-conclusion'),'两路重合 20 秒');
 }
 const V='AC030';
 await fresh('M06');await chapter(3);await hit('mrSentence','F303');
 await mark(V,'对照同版事实与判断，尝试 F2 和 T1',await read('.mr-pair'));
 await hit('mrPair','bad');
 await chapter(2);await chapter(3);await hit('mrSentence','F303');
 await check(V,'重开第 03 章保持拒配，原句不漂移',[(await read('.mr-pair')).includes('F2 与 T1 拒绝成套'),await read('[data-a="mrSentence"][aria-pressed="true"] span')],[true,lineOf('F303').text]);
 for(const [side,label] of [['M','比赛报告 · F1'],['L','战术报告 · T1']]){
  await hit('mrBook',side);
  await check(V,label+' 仍能独立阅读',[await read('.mr-book strong'),(await read('.mr-book')).includes('F2 与 T1 拒绝成套')],[label+' · FG-01 / G1 · V1 / R1',true]);
  await hit('mrCross',side==='M'?'F218.1':'F218.3');
  await check(V,'单份引用落原子句',await read('.mr-claim-title'),title(side==='M'?'F218.1':'F218.3'));
 }
 await hit('mrPair','ok');
 await check(V,'重验同版后配对',await read('.mr-pair strong'),'R1 · F1 与 T1 配套');
 const Q='AC027';
 // R02。只按上游 support 核定哪些子项仍有依据。以下逐项要求其
 // 可见重述保有正确对象、条件、比较量，不能用旧的残片拼回整句。
 const readings={
  F102:{1:/赛后.*双方/,2:/位置.*阶段.*任务.*1680 秒观测窗/,3:/经济.*侦察.*操作.*观察段/},
  F103:{1:/末次.*1680 秒/,2:/玩家一.*1680 秒.*认输信号/,6:/本局无赛事裁定/},
  F104:{1:/玩家二.*弓手.*骚扰伐木区/,2:/玩家二.*两次.*东门/,3:/玩家一.*摧毁.*首批冲车/,4:/第二轮攻门.*玩家二控制渡口.*重合/,5:/玩家二.*突破后.*保持.*东门入口.*控制/},
  F105:{1:/玩家一.*西坡四骑.*26:22.*抵达东门内侧/},
  F106:{1:/旧损.*第二轮兵力.*可能/,2:/限行.*影响待核/,3:/无法断定.*玩家一.*早到.*守住/},
  F212:{1:/玩家二.*24:56.*三骑.*渡口/,3:/玩家二.*第二批冲车与护卫.*25:50.*东门/},
  F214:{1:/玩家二.*26:10.*突破东门/,2:/玩家二.*突破东门.*控制入口到观察终点/,3:/玩家二控制渡口.*止于 26:30/},
  F307:{2:/玩家一.*25:36.*收到.*封锁确认.*不能代替控制开始时间/},
  F310:{1:/原局玩家一.*四骑.*25:40.*南外路启动/,2:/启动时近路受阻.*全程畅通/,3:/若玩家一.*四骑.*25:40.*近路.*全程畅通.*18 秒.*预计 25:58 抵达/,4:/若玩家一.*四骑.*25:40.*近路.*全程畅通.*预计 25:58 抵达.*原局 26:10 的破口早 12 秒/,5:/原局四骑.*南外路.*实际抵达.*破口晚 12 秒/,6:/原局四骑连续行军 42 秒.*全程畅通.*近路估时 18 秒长 24 秒.*不能.*归因/},
  F311:{1:/玩家一首轮清车有效/,2:/玩家一.*四骑未赶上破口前/,3:/玩家一.*四骑.*内侧反击/,4:/玩家二续投冲车.*限制通行.*第二轮攻门.*重合/,5:/玩家二.*突破后.*维持.*东门入口.*控制/},
  F312:{1:/封锁改变了可用路线/,2:/城门旧损.*第二轮兵力强度.*可能.*东门防守/,3:/缺少.*可比记录.*独立全局复核/,4:/不能证明.*唯一胜因/},
  F313:{2:/玩家一认输.*原因.*未知/},
  F417:{2:/玩家一.*四骑.*东门.*内侧反击/},
  F422:{4:/玩家二派三骑.*可能.*侦察/,5:/玩家二持续攻门.*不足以证明护卫充足/},
  F513:{2:/玩家一.*四骑连续行军 42 秒.*近路全程畅通.*18 秒长 24 秒.*不能.*归因/,4:/可核的时段内.*玩家一.*南外路回援/},
  F514:{1:/玩家二续投.*冲车/,3:/玩家一.*四骑.*西坡至 25:40/,4:/玩家一.*提前调兵.*西坡.*东门.*优先级/},
  F604:{1:/若.*交接期限.*西坡.*外路.*玩家一.*停止套用/},
  F605:{1:/玩家二.*先核实.*预备队.*再分配三骑/,3:/玩家二.*派兵前.*核实.*护卫需求/},
  F606:{2:/若.*已走外路.*护卫不足.*玩家二.*三骑.*护卫.*时间/},
  F616:{1:/若玩家一.*四骑.*25:12.*近路.*一路畅通.*预计 25:30/},
  F617:{2:/无法确认玩家一.*西坡四骑.*尝试渡河/},
  F618:{2:/护卫需求不明.*玩家二不宜.*分兵/},
  F611:{1:/外路抵达时间.*预测.*交接期限.*按原行程通行.*条件/,2:/试算保留原局四骑.*25:40.*26:22.*连续行军/},
  F701:{1:/25:12.*估时.*若近路全程畅通.*玩家一.*近路更快/,2:/玩家一.*25:12.*无法确认.*全程畅通/,3:/若.*通行.*可靠保障.*玩家一.*比较近路/},
  F702:{1:/玩家二.*续投指令早于首轮最后一车被毁/,2:/玩家二.*第二波突破后.*控制东门入口 110 秒/,3:/玩家二控制渡口.*止于 26:30/},
  F705:{2:/无法确认玩家二少三骑护卫.*净代价/,3:/补证玩家二.*24:56.*能否.*选路.*护卫需求.*战损/},
  F706:{2:/玩家一.*四骑 26:22 抵达.*计划交接.*26:00 晚 22 秒.*1582 − 1560 ＝ 22 秒.*缺破口记录/},
  F707:{1:/若.*首次送达失效.*没有.*早期证据.*玩家一.*收到.*消息/,2:/若缺少.*早期消息.*无法判断玩家一.*按期交接/},
  F708:{1:/若.*换防计划缺失.*26:00.*练习假设/,2:/若缺少.*换防计划.*不能评价玩家一.*迟到/}
 };
 const pending={
  F103:/结算材料已撤.*待核/,F214:/破口.*渡口控制.*缺失.*待核/,F215:/缺少独立结束.*待核/,
  F308:/缺少渡口控制轨.*无法核对.*重合/,F309:/缺少破口.*无法计算.*入口控制时长/,
  F313:/缺少结算.*暂停.*对照/,F412:/缺少破口.*无法比较.*抵达/,F613:/缺少渡口控制.*暂停.*封锁与护卫/,F704:/缺少破口.*暂停.*守门/
 };
 const r02=async()=>{
  const variants=new Set(),affected=new Set(),tracked=new Set(),owners=new Set(),retained=new Set();
  const selectSource=async(a,id)=>{
   const area=p.locator('#m-remove');
   if(!await area.locator('summary').count())await nav('M04');
   const choice=area.locator('[data-a='+a+']'+(id?'[data-id='+id+']':''));
   if(!await choice.isVisible())await area.locator('summary').press('Enter');
   await choice.press('Enter');
  };
  await fresh('M04');
  // 从完整材料开始，逐一撤回和补回；取两个相反次序。每次都从真实按钮重读七章。
  const steps=[
   [1,1,'ok'],[1,0,'ok'],[0,0,'ok'],[0,1,'ok'],
   [0,1,'gap'],[0,0,'gap'],[1,0,'gap'],[1,1,'gap'],
   [1,1,'none'],[1,0,'none'],[0,0,'none'],[0,1,'none']
  ];
  let previous=steps[0];
  for(const state of steps){
   const [ctrl,door,end]=state,control=!!ctrl,breach=!!door;
   const tag='R02 '+(control?'有':'缺')+'控制／'+(breach?'有':'缺')+'破口／'+end+' · ';
   await mark(P,tag+'切换并重新打开章节');
   if(previous[0]!==ctrl)await selectSource('mControl');
   if(previous[1]!==door)await selectSource('mBreach');
   if(previous[2]!==end)await selectSource('mEnd',end);
   previous=state;
   await nav('M06');
   const lines={};
   const ok=id=>!(id.startsWith('E11.')&&(end==='none'||end==='gap'&&['E11.end','E11.sequence'].includes(id))||
    !control&&['E07.obstruction','E07.block'].includes(id)||!breach&&id==='E09.breach');
   const can=c=>c.support.split(' ').every(ok);
   for(let ch=1;ch<=7;ch++){
    await chapter(ch);
    const rows=sentences.filter(row=>Number(row.chapter)===ch);
    const snapshot=await p.locator('.mr-sentence').evaluateAll(nodes=>nodes.map(n=>[n.dataset.id,n.querySelector('span').innerText,n.querySelector('small').innerText]));
    await check(Q,tag+'第 '+ch+' 章可见句序',snapshot.map(r=>r[0]),rows.map(r=>r.id));
    for(const [key,text,stamp] of snapshot){
     lines[key]=text;
     const own=claims.filter(c=>c.sentence===key),kept=own.filter(can);
     const hitSource=kept.length!==own.length;
     const neighbor=key==='F102'&&end!=='ok'||key==='F106'&&!control||key==='F312'&&!breach;
     if(!hitSource&&!neighbor){
      assert.equal(text,lineOf(key).text,tag+key+' 无关句不漂移');
      continue;
     }
     const signature=key+'/'+kept.map(c=>c.claim.split('.')[1]).join('');
     if(hitSource){
      affected.add(key);variants.add(signature);
      if(kept.length)retained.add(signature);
     }
     await hit('mrSentence',key);
     const parts=await act('mrClaim').allInnerTexts();
     const pieces=own.map((c,i)=>can(c)?parts[i]:null).filter(Boolean);
     const expected=kept.map(c=>readings[key][c.claim.split('.')[1]]);
     const accurate=own.map((c,i)=>can(c)?readings[key][c.claim.split('.')[1]].test(parts[i])&&parts[i].endsWith('。'):parts[i]===suspended);
     await check(Q,tag+key+' 独立子句 '+signature+' 的主体、条件和量值',
      [parts.length,accurate,stamp.endsWith(kept.length?'重述':'待核'),/〔|前者|后者/.test(text),expected.every(r=>r.test(text))],
      [own.length,own.map(()=>true),true,false,true]);
     if(key==='F310'){
      const forecast='若玩家一的四骑在 25:40 改走近路且全程畅通，按 18 秒估算，预计 25:58 抵达';
      const before=breach?'，比原局 26:10 的破口早 12 秒。':'。';
      await check(P,tag+'F310 逐项查须亮明前提，整段读只提一次',
       [parts[1],parts[2],parts[3],text,text.split('25:58').length-1],
       [control?'玩家一的四骑在 25:40 启动时近路受阻。对照中只假设近路全程畅通。':suspended,
        forecast+'。',breach?forecast+before:suspended,parts[0]+(control?'启动时近路受阻。':'')+forecast+before+(breach?parts[4]:'')+parts[5],1]);
     }else if(kept.length)await check(Q,tag+key+' 重写后可见整句',text,pieces.join(''));
     else await check(Q,tag+key+' 整句暂停，说明缺口',pending[key].test(text),true);
     if(tracked.has(signature))continue;
     tracked.add(signature);
     for(const [index,c] of own.entries()){
      const ids=c.support.split(' ').filter(ok);
      await hit('mrClaim',c.claim);
      await check(P,tag+c.claim+' 逐件核支持集与独立可查项',
       [await read('.mr-claim-title'),await chosen(),await act('mrAtom').locator('small').allInnerTexts(),await act('mrTopic').locator('small').allInnerTexts()],
       [title(c.claim),parts[index],ids,ids]);
      if(!ids.length)continue;
      // 每种不同的剩余子句组合均查引用、主题和反链。最初退回的三句逐件核。
      const targets=['F706','F311','F310'].includes(key)?ids:ids.slice(0,1);
      for(const id of targets){
       const label=tag+c.claim+' · '+id;
       await mark(Q,label+' · 从改写后段落查主题与原件',parts[index]);
       await hit('mrTopic',id);
       await check(Q,label+' · 主题引用及范围',[await read('.mr-topic .mr-citation'),await read('.mr-topic .mr-source-title')],[parts[index],id+' · '+field(id).证据主体与对象]);
       await hit('mrReturnClaim',c.claim);
       await hit('mrAtom',id);
       const ref=select('mrReverse',c.claim);
       if(!await ref.isVisible())await p.locator('#m-source-reverse summary').press('Enter');
       await check(Q,label+' · 原件和反链同读',[await read('.mr-origin .mr-citation'),await ref.locator('.mr-citation').innerText(),await activeField()],[parts[index],parts[index],id]);
       await hit('mrReverse',c.claim);
       await check(Q,label+' · 反查重写整句',[await read('.mr-claim-title'),await chosen(),await atomTag(),await read('[data-a=mrSentence][aria-pressed=true] span')],[title(c.claim),parts[index],id,text]);
       owners.add(c.claim);
      }
     }
    }
   }
   await mark('AC029','R02 逐句快照',{control,breach,end,lines});
   const allLines=Object.values(lines).join('');
   await check(P,tag+'完整七章，撤回不当作否定或保留旧时刻',
    [Object.keys(lines).length,/25:34|26:30/.test(allLines),/26:10|破口[早晚] 12 秒|东门已被突破 12 秒/.test(allLines),/28:00|玩家二获胜/.test(allLines),/认输/.test(allLines),
     lines.F413,lines.F303,(!breach&&/后者|前者|12 秒/.test(lines.F706)),(!control&&/已封近路排除|重合 20 秒/.test(allLines))],
    [109,control,breach,end==='ok',end!=='none',lineOf('F413').text,lineOf('F303').text,false,false]);
   await hit('mrBook','L');
   const quote=key=>p.locator('.mr-book [data-id="'+key+'"] .mr-citation').innerText();
   await check(P,tag+'战术节选保留替代解释，缺控制只撤重合',
    [await quote('F308.1'),control&&breach?(await quote('F312.2'))===lineOf('F312').text:readings.F312[2].test(await quote('F312.2'))],[control?lineOf('F308').text:suspended,true]);
   await p.keyboard.press('Escape');await p.locator('#panel').waitFor({state:'hidden'});
   await hit('mrBook','M');
   await check(P,tag+'比赛节选按结束依据核赛果',await quote('F103.5'),end==='ok'?lineOf('F103').text:suspended);
   await p.keyboard.press('Escape');await p.locator('#panel').waitFor({state:'hidden'});
   await nav('M05');await defaultLayer('L4');
   await check(P,tag+'分层重合不借用压门时界',await read('.mr-conclusion'),control?'两路重合 20 秒':'缺少控制轨，重合时长待核');
   await defaultLayer('L7');
   await check(P,tag+'L7 替代解释与破口实证分开',
    [await read('.mr-conclusion'),(await read('.mr-example')).includes('解释突破')],['旧损和第二轮兵力强度',control&&breach]);
   if(!control&&!breach&&end==='none'){
    await nav('M06');await chapter(3);await hit('mrSentence','F303');
    await button('在本句旁搜索').press('Enter');await p.locator('#term').fill('续投');await p.locator('#term').press('Enter');
    const results=await read('#svResults');
    await check(P,tag+'搜索仍只引用有证的续投句及其两件依据',
     [results.includes(lineOf('F303').text),results.includes('E04.order'),results.includes('E05.destroy'),/25:34|26:30|26:10|28:00|玩家二获胜/.test(results)],[true,true,true,false]);
    await p.keyboard.press('Escape');await p.locator('#panel').waitFor({state:'hidden'});
   }
  }
  await check(P,'R02 对照 33 句 45 种剩余序列，其中 36 种有可独立重述的子句',[affected.size,variants.size,retained.size,owners.has('F706.2'),owners.has('F310.3'),owners.has('F311.5')],[33,45,36,true,true,true]);
  await selectSource('mEnd','ok');await nav('M06');await chapter(3);
  await check(P,'R02 仅补结算仍缺控制，入口主语归玩家二',
   [await select('mrSentence','F313').locator('span').innerText(),(await select('mrSentence','F311').innerText()).includes('玩家二在突破后维持了东门入口的控制。')],[lineOf('F313').text,true]);
  await hit('mrSentence','F308');await hit('mControl');
  await check(P,'R02 补回控制后才恢复原第 03 章',await p.locator('.mr-sentence span').allInnerTexts(),sentences.filter(l=>l.chapter==='03').map(l=>l.text));
  await hit('mControl');
  for(const key of ['F310.3','F311.5']){
   await hit('mrSentence',lineOf(key).id);await hit('mrClaim',key);
   await check(P,'R02 从 F308 再撤控制 · '+key+' 的推演与实际主体',readings[lineOf(key).id][key.split('.')[1]].test(await chosen()),true);
  }
 };
 await r02();
 console.log('report',width,'R02');
 let count=0,parts=0,since=0,seen=new Set();
 const head=async k=>{
  await fresh('M06');await chapter(Number(k));
  since=0;
 };
 for(const k of ['01','02','03','04','05','06','07']){
  await head(k);
  await mark(Q,'第 '+k+' 章 · 逐句核对原文和分项');
  const group=sentences.filter(l=>l.chapter===k);
  await check(Q,k+' 原文，无漏项或改序',await p.locator('.mr-sentence span').allInnerTexts(),group.map(l=>l.text));
  for(const line of group){
   await hit('mrSentence',line.id);
   const own=claims.filter(c=>c.sentence===line.id);
   await check(Q,line.id+' 分段',await act('mrClaim').allInnerTexts(),own.map(c=>c.segment));
   for(const c of own){
    if(since>=8){await head(k);await hit('mrSentence',line.id)}
    const ids=c.support.split(' ');
    await hit('mrClaim',c.claim);
    const view=await p.locator('.mr-reading').evaluate(el=>[el.querySelector('.mr-claim-title').innerText,el.querySelector('h3').innerText,
      el.querySelector('[data-a=mrClaim][aria-pressed=true]').innerText,el.querySelector('.mr-reason').innerText,
      [...el.querySelectorAll('[data-a=mrAtom] small')].map(n=>n.innerText),
      [...el.querySelectorAll('[data-a=mrTopic] small')].map(n=>n.innerText),
      el.innerText.includes('本段分析归 ')&&el.innerText.includes('无真实执行回执')&&el.innerText.split('本段分析归 ')[1].split('。')[0]]);
    await check(Q,'正文 · '+c.claim,view,[title(c.claim),who[c.subject]+' · '+phase[c.phase]+' · '+line.kind,c.segment,'核对条件　'+line.challenge,ids,ids,c.unit]);
    parts++;
    for(const id of ids){
     const f=field(id),src=atoms[id];
     await mark(Q,c.claim+' 当前段 → '+id,await read('[data-a="mrClaim"][aria-pressed="true"]'));
     await hit('mrTopic',id);
     const topic=await p.locator('.mr-topic').evaluate(el=>[el.querySelector('h3').innerText.split(' · ')[0],el.querySelector('.mr-source-title').innerText,el.querySelector('.mr-material').innerText.length>0,el.innerText.includes('没有真实执行记录')]);
     await check(Q,c.claim+' 关联主题',topic,[f.主题层,id+' · '+f.证据主体与对象,true,true]);
     await check(Q,'R02 完整依据 · '+c.claim+' 主题保留原文和段位',[await read('.mr-topic .mr-citation'),await read('.mr-topic .mr-citation b')],[line.text,c.segment]);
     await hit('mrReturnClaim',c.claim);
     await check(Q,c.claim+' 从主题返回当前字段',await read('[data-a="mrAtom"][aria-pressed="true"] small'),id);
     await hit('mrAtom',id);
     await p.locator('#m-source-range summary').press('Enter');
     await p.locator('#m-source-reverse summary').press('Enter');
     const record=await p.locator('#mr-field').evaluate(el=>[el.querySelector('.mr-source-title').innerText,
      el.querySelector('.mr-origin').innerText.split('\n')[0],
      el.querySelector('#m-source-range dd').innerText.split('，')[0],
      el.querySelectorAll('#m-source-range dd')[1].innerText,
      el.querySelectorAll('#m-source-range dd')[3].innerText,
      el.querySelector('#m-source-reverse [aria-pressed="true"] small').innerText,
      el.querySelector('.mr-value').innerText,el.querySelector('.mr-material').innerText]);
     await check(Q,c.claim+' 原子 · '+id,record.slice(0,6),[id+' · '+f.证据主体与对象,title(c.claim)+' · '+who[c.subject],'双汊渡口 · 教学原单第 '+src.line+' 行',id+' · '+src.part,f.原字段及游戏时界,title(c.claim)+' · '+line.kind+' · '+phase[c.phase]]);
     await mark(Q,c.claim+' 原件摘录',record.slice(6));
     const sourceQuote=await p.locator('.mr-origin .mr-citation,#m-source-reverse [aria-pressed="true"] .mr-citation').evaluateAll(nodes=>nodes.map(el=>[el.innerText,el.querySelector('b')?.innerText]));
     await check(Q,'R02 完整依据 · '+c.claim+' 原件和反查均含原文和当前段',sourceQuote,[[line.text,c.segment],[line.text,c.segment]]);
     if(!seen.has(id)){
      await check(Q,id+' 反向子句全集',await act('mrReverse').locator('small').allInnerTexts(),claims.filter(r=>r.support.split(' ').includes(id)).map(r=>title(r.claim)+' · '+lineOf(r.claim).kind+' · '+phase[r.phase]));
      seen.add(id);
     }
     await hit('mrReverse',c.claim);
     const back=await p.locator('.mr-reading').evaluate(el=>[el.querySelector('.mr-claim-title').innerText,el.querySelector('[data-a=mrClaim][aria-pressed=true]').innerText,
       el.querySelector('[data-a=mrAtom][aria-pressed=true] small').innerText,document.activeElement.querySelector('span')?.innerText]);
     await check(Q,c.claim+' 回原引用与原句焦点',back,[title(c.claim),c.segment,id,line.text]);
     count++;since++;
    }
   }
  }
  console.log('report',width,k,count);
 }
 await check(Q,'实走各分句、引用及原字段数',[parts,count,seen.size],[349,795,64]);
 // 第八版 R4。保留上轮操作及顺序，在末尾从赛后报告按新原始凭据另查。
 const vectors=JSON.parse(fs.readFileSync(path.join(root,'09-ai-review/09C-vectors.json'),'utf8'));
 const [prefix,motion,result]=['C1','C2','C3'].map(id=>vectors.responses.find(r=>r.id===id));
 const plan=prefix.cells.plan,dispatch=motion.cells.move;
 const arrived=result.proofs[result.cells.arrival[0]];
 const limit=plan.arrive_by_ms-prefix.cells.route[0],receipt=prefix.cells.msg[0].delivered_ms;
 const recording=async (location,items)=>{
  const content=await read(location);
  return items.filter(item=>content.includes(item));
 };
 const row4=async claim=>{
  await hit('mrSentence',lineOf(claim).id);await hit('mrClaim',claim);
  await check(Q,'R4 章、段、主体与引用 · '+claim,
   [await read('.mr-claim-title'),await chosen(),await read('.mr-reading h3'),await act('mrAtom').locator('small').allInnerTexts()],
   [title(claim),clause(claim).segment,who[clause(claim).subject]+' · '+phase[clause(claim).phase]+' · '+lineOf(claim).kind,clause(claim).support.split(' ')]);
 };
 const claimText=()=>read('.mr-time-reading');
 const boundParts=[result.cells.arrival[0],arrived.locator,arrived.task_root,'首代 '+arrived.units[0]+'～'+arrived.units.at(-1),'东门内侧 '+arrived.target,arrived.at_ms+' 毫秒'];
 const reader=examples.find(r=>r.实例键==='arrival');
 await fresh('M06');await chapter(4);
 await mark(Q,'R4 只按报告第 04 章到场子句，反查 L1 和 M04');
 await row4('F411.1');
 await check(Q,'R4 实到位置与 B1 查验字段',[await claimText(),reader.阅读指引,reader.禁止替换,arrived.units,arrived.task_root,arrived.target],
  ['26:22 · 首代四骑到齐东门内侧 '+plan.target,arrived.at_ms+'到齐东门内侧'+arrived.target,'预计到达或手选渡口F',dispatch.units,dispatch.task_root,'G/inside']);
 await hit('mrSame','arrival');
 await check(L,'R4 L1 选中到齐，链到同任务、同队、同点、同时',
  [await read('.mr-conclusion'),await read('.mr-example-id'),await select('mrInstance','arrival').getAttribute('aria-pressed'),await recording('.mr-witness',boundParts)],
  ['26:22 · 东门内侧','L1 · 执行进度 · '+reader.主体+' · '+reader.显示单元+' · '+reader.落句,'true',boundParts]);
 await hit('mrAtom','E08.arrive');await material('E08.arrive','R4 F411.1',L);
 await check(L,'R4 E08/arrival 核地点，F 只作手选观察点',
  [await recording('.mr-witness',boundParts),await read('.mr-material'),await activeField()],
  [boundParts,'26:22，首代四骑 a9～a12 全队抵达东门内侧 G/inside。手选渡口 F 只改变观察点。没有过点证据，途经与否待核。','E08.arrive']);
 await button('定位 26:22').press('Enter');await p.locator('.m-spots [data-id=F]').click();
 await check(L,'R4 改镜头后实到仍在东门内侧',
  [await p.locator('#m-event').inputValue(),await p.locator('.m-spots [aria-pressed=true]').getAttribute('data-id'),await read('#m-title'),await read('.m-score time')],
  ['E08.arrive','F','四骑抵达东门内侧','26:22']);
 await hit('back');await p.locator('.mr-witness').waitFor();
 await check(L,'R4 返回仍为同凭据及原来处',[await activeField(),await recording('.mr-witness',boundParts),await read('.mr-origin b')],['E08.arrive',boundParts,clause('F411.1').segment]);
 await hit('mrReturnLayer','arrival');await hit('mrReport','arrival');
 await check(Q,'R4 主动返层、返第 04 章仍是原来处',[await read('.mr-claim-title'),await chosen(),await atomTag()],[title('F411.1'),clause('F411.1').segment,'E08.arrive']);
 await mark(Q,'R4 计划与到场、破口和行军间隔分别查证');
 const compareGate='比破口晚 12 秒 · '+arrived.at_ms+' − '+result.cells.gate+' ＝ '+(arrived.at_ms-result.cells.gate)+' 毫秒';
 const comparePlan='比交接晚 22 秒 · '+arrived.at_ms+' − '+plan.arrive_by_ms+' ＝ '+(arrived.at_ms-plan.arrive_by_ms)+' 毫秒';
 for(const [key,expect] of [
  ['F413.1',comparePlan],['F412.2',compareGate],['F414.1','从实启到整队抵达 · '+arrived.at_ms+' − '+motion.cells.start+' ＝ '+(arrived.at_ms-motion.cells.start)+' 毫秒'],
  ['F414.4','实隔与外路估时相同，都不能判断四骑是否途经渡口 F。']
 ]){
  await row4(key);await check(Q,'R4 '+key+' 只比此项',await claimText(),expect);
 }
 for(const [claim,id,labels] of [
  ['F413.1','E06.a',['C1.plan',vectors.common.task_root,'首代 a9～a12','东门内侧 '+plan.target,plan.arrive_by_ms+' 毫秒含等']],
  ['F404.4','E06.b',['C1.route','C1.open','C1.cost','南外路 '+vectors.common.route,'含启动 '+prefix.cells.route[0]+' 毫秒']],
  ['F404.4','E06.c',['C1.free',vectors.common.task_root,'首代 a9～a12',prefix.cells.free.release_ms+' 毫秒可调']],
  ['F402.2','E06.d',['E06.d/receipt','A 决策端',receipt+' 毫秒','有效首报']],
  ['F402.1','E06.seen',['E06.d/observation','A 侦察单位',prefix.cells.seen+' 毫秒','独立审计']],
  ['F409.4','E08.start',['C2.move',dispatch.task_root,'首代 a9～a12','启动时选 '+dispatch.start_route]],
  ['F411.2','E08.journey',['E08.journey','同一任务的途中记录','不提供途经点']]
 ]){
  await mark(Q,'R4 独立片段 · '+claim+' → '+id);
  await row4(claim);await hit('mrAtom',id);await material(id,'R4 '+claim,Q);
  await check(Q,'R4 '+id+' 逐项读证',
   [await recording('.mr-witness',labels),await activeField(),await read('.mr-origin b')],[labels,id,clause(claim).segment]);
  await resume();
  await check(Q,'R4 返回原引文与原按钮 · '+claim,[await read('.mr-claim-title'),await focus()],[title(claim),['mrAtom',id]]);
 }
 await mark(L,'R4 F404.4 到 L3，只问 A 本人余量');
 await row4('F404.4');await hit('mrSame','slack');await hit('mrWindow','time');
 const expectedTime=['W/F1/time/1',vectors.common.question,'25:12 同刻收报后','东门内侧 '+plan.target,
  plan.arrive_by_ms+' 毫秒',prefix.cells.route[0]+' 毫秒',prefix.cells.free.release_ms+' 毫秒可调','首报 '+receipt+' 毫秒已有效送达',
  '最晚 25:18 出发 · '+limit+' 毫秒','初余 '+(limit-Math.max(receipt,prefix.cells.free.release_ms))+' 毫秒'];
 await check(L,'R4 余量只取四项，不含观察、时龄、消息正文、近路和后轨',
  [await recording('.mr-window',expectedTime),await p.locator('.mr-window dt').allInnerTexts(),/侦察|审计|观察|动向|近路|E06\.seen|25:10|1510000|2000 毫秒\s*时龄|E08|26:22/.test(await p.locator('.mr-window').textContent())],
  [expectedTime,['E06.a','E06.b','E06.c','E06.d/receipt'],false]);
 await p.keyboard.press('Escape');await p.locator('#panel').waitFor({state:'hidden'});
 await defaultLayer('M2');
 await check(L,'R4 M2 收报本身不挂观察时刻',[await read('.mr-conclusion'),await act('mrAtom').locator('small').allInnerTexts(),/25:10|1510000|E06\.seen/.test(await p.locator('.mr-example').textContent())],['25:12 · 抵达 A 决策端',['E06.d'],false]);
 await mark(L,'R4 从 M2 明确另问同一信号的送达时龄');
 await hit('mrWindow','audit');
 const audit=['W/F1/receipt-audit/1','E06.d/observation','25:10','E06.d/receipt','25:12',receipt+' − '+prefix.cells.seen+' ＝ '+(receipt-prefix.cells.seen)+' 毫秒','同一信号、同一游戏时钟'];
 await check(L,'R4 观察与送达两端另核，观察时点不代替行动首报',
  [await recording('.mr-audit',audit),await p.locator('.mr-audit dt').allInnerTexts(),/余量|25:18|E08|26:22/.test(await p.locator('.mr-audit').textContent())],[audit,['E06.seen','E06.d'],false]);
 await p.keyboard.press('Escape');await p.locator('#panel').waitFor({state:'hidden'});
 await mark(Q,'R4 只撤破口原件，仍可核实到与计划延迟');
 await nav('M04');if(!await act('mBreach').isVisible())await p.locator('#m-remove summary').press('Enter');await button('移除破口记录').press('Enter');
 await nav('M06');await chapter(4);await hit('mrSentence','F412');await hit('mrClaim','F412.2');
 await check(Q,'R4 破口差暂缺，所选分句无旧时差',[await chosen(),await act('mrAtom').locator('small').allInnerTexts(),await p.locator('.mr-time-reading').count()],[suspended,['E08.arrive'],0]);
 await row4('F413.1');await check(Q,'R4 交接比较仍可读',await claimText(),comparePlan);
 await nav('M04');if(!await act('mBreach').isVisible())await p.locator('#m-remove summary').press('Enter');await button('恢复破口记录').press('Enter');
 await nav('M06');await chapter(4);await row4('F412.2');await check(Q,'R4 重取原件后恢复破口差',await claimText(),compareGate);
};
