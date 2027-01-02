'use strict';
// 仅点按可见控件，核对原件与独立复算预期。正反案例都从同一题面出发。
module.exports=async({p,fresh,button,check,mark,assert,width})=>{
 const lab=p.locator('main .ec-lab'),panel=p.locator('dialog[open]');
 const clean=t=>t.replace(/\s+/g,'');
 const read=async(node=lab)=>clean(await node.innerText());
 let id;
 const enter=async(n,name)=>{
   id='AC0'+n;
   await fresh('M01');
   await mark(id,'前 · '+name,await p.locator('main h1').innerText());
   await button(name).click();
 };
 const hit=async(...names)=>{
  for(const name of names){
    await mark(id,'前 · '+name,(await read()).slice(0,260));
    await button(name).click();
  }
 };
 const expect=async(label,values,excluded=[],node=lab)=>{
   const actual=await read(node);
   const extract=names=>names.map(clean).filter(v=>actual.includes(v));
   await check(id,label,[p.url().split('#').pop(),extract(values),extract(excluded)],
      [label.split(' ')[0],values.map(clean),[]]);
   await check(id,'排版未越过视口 · '+label,await p.locator('html').evaluate(h=>h.scrollWidth<=h.clientWidth),true);
 };
 const source=async(name,values)=>{
   await hit(name);
   const route=p.url().split('#').pop();
   await expect(route+' 查证 · '+name,values,[],panel);
   await p.keyboard.press('Escape');
   await panel.waitFor({state:'hidden'});
   await check(id,'关闭回同字段 · '+name,await p.locator(':focus').innerText(),name);
 };
 const back=async(page)=>{
   await hit('返回上页');
   await p.waitForURL(u=>u.hash==='#'+page);
 };
 await enter(57,'经济转兵');
 await expect('M05 未交存',['付款前的木账','未交存，不入账','60 木','缺 20 木']);
 await source('查交存',['80 − 20 − 80 ＝ −20 木','E2']);
 await button('先交存').press('Enter');
 await expect('M05 先交存',['付款前已到账','90 木','余 10 木']);
 await hit('已净扣，仍未交');
 await expect('M05 另案不重扣',['已净扣预留','未交存，不入账','余 0 木']);
 for(const name of ['库存口径不明','同刻缺序']){
  await hit(name);await expect('M05 '+name,['能否付足待核'],['余 0 木','缺 20 木']);
 }
 await hit('恢复原题');await expect('M05 复原',['缺 20 木','60 木']);
 id='AC058';await hit('两座同时在做吗');
 await expect('M05 合并并裁窗',['并行 10 秒','A 忙40 秒','B 忙25 秒','交集[20,30)']);
 await source('查工作段',['[0,20)、[15,30)、[40,50)','[0,30)、[40,50)','[20,40)、[50,55)']);
 await hit('仅接边');await expect('M05 接边',['并行 0 秒','B 忙10 秒','[50,60)']);
 await source('查工作段',['[50,65)','[50,60)','无交集']);
 await hit('撤 B 工作轨');await expect('M05 缺轨',['A 忙40 秒','B 忙待核','并行待核'],['并行 0 秒']);
 await hit('恢复原题');await expect('M05 重取',['B 忙25 秒','并行 10 秒']);

 id='AC059';await hit('什么时候收回');
 const recover=['首次非负10 秒','持续非负30 秒','亏后回正10 秒'];
 await expect('M05 首次与持续',[...recover,'0 秒−60 木','20 秒−5 木','30 秒+20 木']);
 await hit('截止 20 秒');await expect('M05 缩短观察',['首次非负10 秒','持续非负期内无','亏后回正10 秒'],['30 秒+20 木']);
 await hit('截止 30 秒','撤 20 秒金额');await expect('M05 撤中段',['首次非负10 秒','持续非负待核','20 秒金额缺失']);
 await hit('查三项口径');await expect('K02 缺项跨页',['持续非负待核','20 秒补 0','补 −1']);
 await source('查回收口径',['E3','顺找首次非负','全非负的连续后缀']);
 await hit('撤 10 秒金额');await expect('K02 改撤另一格',['首次非负待核','持续非负30 秒']);
 await hit('恢复原题');await expect('K02 复原',recover);
 await hit('回分析页');await expect('M05 带回复原原账',recover);
 await enter(60,'第二座靶场');
 await expect('M03 原局',['EC-01','01:40.000','02:25.000']);
 await hit('收到转兵信号');
 const original=['EC-01','01:40.000 · 支付点','99000 已先入 30 木','可用 90 木，计划付后余 10 木'];
 await expect('M04 本人支付点',original,['101000','140000','渡口']);
 await hit('立即支付');await expect('M05 按计划',['没有实际扣款回执','预留未扣20 木','可用 90 木，计划付后余 10 木']);
 await source('查木账',['wood80','held20','credited99000','price80']);
 await hit('查工期');await expect('W03 时限',['最早 140000','余 5000 毫秒','最晚实启 110000']);
 await source('查计算依据',['research_ms20000、30000','build_ms25000','train_ms10000','deadline145000']);
 await hit('只改单槽');await expect('W03 原条件不动',['最早 140000','最早 160000','超 15000 毫秒']);
 await hit('查条件');await expect('K02 区分支付与工期',['可用 90 木','最早 140000','另查扩建实启和首件交付']);
 await hit('查两线','到账延后 1 毫秒');
 await expect('B02 单改到账',['到账 100001','可用 60 木，缺 20 木','不能发出可执行排程'],['超 15000 毫秒']);
 await hit('只改单槽');await expect('B02 单改槽数',['可用 90 木，余 10 木','最早 160000','超 15000 毫秒'],['缺 20 木']);
 await hit('迟到账且单槽');await expect('B02 同时否决',['缺 20 木','超 15000 毫秒']);
 await hit('只恢复资金');await expect('B02 仅余时限否决',['余 10 木','超 15000 毫秒'],['缺 20 木']);
 await hit('同刻顺序未知');await expect('B02 同刻不补款',['资金先后待核'],['缺 20 木']);
 await hit('只换 ER2');await expect('B02 换版不写回',['第二研究 36000','最早 146000','超 1000 毫秒','最早 140000']);

 await hit('回原事件');await expect('M04 原事件保持原实绩隔离',original,['146000','160000','101000']);
 await hit('看实际');
 const track=[['扩建下令','order',100000],['扩建实启','start',101000],['建筑完工','building_done',126000],['科技齐备','tech_done',130000],['首件开工','first_work',130000],['首件交付','delivered',140000]];
 for(const [name,key,t] of track){
   await hit(name+' · '+t);
   await expect('M04 '+name,['原字段'+key,' · '+t,'EC-01']);
   await source('查当前原件',[key+t,'work_closedtrue']);
 }
 await hit('看净差');await expect('B02 对照独立',['10 秒+10 木','20 秒−5 木','30 秒+20 木','不能签投资回收']);
 await back('M04');await expect('M04 上一步是原字段',['原字段delivered','首件按期']);
 await hit('回原事件','定位实启');await expect('M04 实启位置',['原字段start','01:41.000 · 101000']);
 id='AC061';await hit('看六局');
 const base=['采用 1/2 · 按期 2/3','合格01、05、06','01 / 01、06','01、05 / 01、05、06'];
 await expect('M07 原成员和分母',base);
 const expected=[
  ['+10',140000,'合格',101000,140000],['−20',140000,'资金不足','未证','未证'],
  ['+10',160000,'时间否决','未证','未证'],['−20 或 +10',140000,'同刻缺序','未证','未证'],
  ['+10',140000,'合格','未证',143000],['+10',140000,'合格',111000,146000]];
 const matrices=async cmp=>{
   const rows=await lab.locator('.ec-row:not(.ec-label)').evaluateAll(nodes=>nodes.map(el=>[...el.children].map(c=>c.innerText.split('\n').at(-1).trim())));
   const wanted=expected.map((fields,i)=>['EC-0'+(i+1),...fields.map(String),...(cmp?[(i===2?'166000':'146000')+' · 时间否决']:[])]);
   await check(id,cmp?'六局时间否决，原观察仍在':'逐局核资金、时限、资格、实启和交付',rows,wanted);
 };
 await matrices(false);
 await source('查研究依据',['EC-01','free_wood_less_price10','earliest_ms140000','start_ms101000','arrival_ms140000']);
 await hit('EC-04','查付款资格');await expect('M04 同刻未知不泄露',['EC-04','同刻顺序待核','余额待核'],['余 10 木','缺 20 木','−20 或 +10']);
 await back('M07');await expect('M07 保留原成员',['EC-04 · X 席原件','同刻缺序']);
 await hit('EC-05','比较规则','试换 ER2');
 await expect('W04 新版无合格分母',[...base,'采用 — · 按期 —','六局时间均否决','EC-05 · X 席原件'],['0/0','100%']);
 await matrices(true);

 await hit('解释两率');await expect('K02 另案的空分母',[...base,'采用 — · 按期 —','同刻先后仍待核']);
 await back('W04');
 await hit('切回 ER1');await expect('W04 重核原快照',[...base,'EC-05 · X 席原件'],['采用 — · 按期 —']);
 await matrices(false);
 await hit('查实启轨');await expect('M04 实启未知',['EC-05','实启覆盖不全','原字段start','扩建下令 · 101000'],['定位实启']);
 assert.match(await read(),/扫描不完整。实启覆盖不全，采用未知/);
 await back('W04');
 await hit('查首件交付');await expect('M04 交付独立',['EC-05','02:23.000 · 143000','原字段delivered','首件按期']);
 await hit('看六局','EC-06','查实启轨');await expect('M04 错过实启时限',['EC-06','原字段start','111000','110000']);
 assert.match(await read(),/扫描完整。窗内未见实启，判为未及时采用/);
 await hit('首件交付 · 146000');await expect('M04 迟交',['EC-06','首件迟交','不能由此推断']);
 // C04 · 当前比较行、原付款点及上一帧分别验。先由 01 进入，三页均改查 02。
 await enter(60,'第二座靶场');
 await hit('收到转兵信号','看六局','EC-02');
 const paid2=['EC-02','01:40.000 · 支付点','截至支付点未入账','可用 60 木，按计划还缺 20 木'];
 const move=async(direction,page)=>{
   await mark(id,'浏览器'+direction+' · 从 '+p.url().split('#').pop());
   if(direction==='后退')await p.goBack();else await p.goForward();
   await p.waitForURL(u=>u.hash==='#'+page);
 };
 const selected=async(page,game,diff)=>{
   await expect(page+' 回到所选行与原假设',[game+' · X 席原件',...base,...(diff?['采用 — · 按期 —','第二项研究为 36000']:[])],diff?[]:['采用 — · 按期 —']);
   await check(id,page+' 选中局唯一',await lab.locator('.ec-row button[aria-pressed=true]').allInnerTexts(),[game]);
 };
 for(const page of ['M07','W04','K02']){
   const diff=page!=='M07';
   if(page==='W04')await hit('比较规则','试换 ER2');
   if(page==='K02')await hit('解释两率');
   id='AC061';await selected(page,'EC-02',diff);
   await hit('回原事件');
   await expect('M04 '+page+' 主动回 01 原点',[...original,'X 席本人','信号 e · 窗 1','游戏时间 100000'],['缺 20 木','EC-02','146000']);
   await back(page);await selected(page,'EC-02',diff);
   await hit('查付款资格');
   await expect('M04 '+page+' 查 02 当前凭证',paid2,['100001','余 10 木','99000']);
   await source('查木账',['EC-02','not_credited','截至支付点未入账','缺 20 木']);
   await move('后退',page);await selected(page,'EC-02',diff);
   await move('前进','M04');await expect('M04 '+page+' 前进重取 02',paid2,['100001','99000']);
   await hit('回原事件');await expect('M04 02 查证后原点仍属 01',original,['EC-02']);
   await back('M04');await expect('M04 同页上一步回 02',paid2,['99000']);
   await back(page);await selected(page,'EC-02',diff);
 }
 await hit('EC-05','查首件交付');
 await expect('M04 赛后事实跟随当前选行',['EC-05','首件按期','原字段delivered','143000']);
 await hit('回原事件');await expect('M04 赛后事实没有替换付款来处',original,['EC-05','143000']);
 await enter(61,'对照六局转兵');
 const noOrigin=async context=>check(id,context+' 独立入口没有返回来处',await button('回原事件').count(),0);
 await noOrigin('M07');await selected('M07','EC-01',false);
 await hit('EC-02','比较规则','试换 ER2');await noOrigin('W04');await selected('W04','EC-02',true);
 await hit('解释两率');await noOrigin('K02');await selected('K02','EC-02',true);
 await hit('查实启轨');await noOrigin('M04 未选付款点先查轨');
 await expect('M04 02 实启轨',['EC-02','原字段start','该字段待核'],['101000','定位实启']);
 await back('K02');await hit('查付款资格');
 await expect('M04 主动选择 02 付款点',paid2,['99000','100001','回原事件']);
 await hit('看六局','EC-01','比较规则','试换 ER2','解释两率','查付款资格');
 await expect('M04 反向改读 01',original,['EC-02','100001']);
 await hit('回原事件');await expect('M04 反向返回 02 本人付款点',paid2,['EC-01','99000','100001']);
 await hit('看六局','EC-01','查首件交付');
 id='AC060';
 const rights=async name=>{
  if(!await lab.locator('details[open]').count())await lab.locator('summary').filter({hasText:'演示资料范围'}).click();
  await hit(name);
 };
 await rights('只见进度');
 await expect('M04 撤交付保留进度',['首件开工 · 130000','建筑完工 · 126000','交付结论已撤回'],['140000','看六局','看净差']);
 await p.goBack();
 await expect('M04 浏览器退回不能复活',['交付结论已撤回'],['140000','看六局']);
 await rights('仅保留本人前缀');await expect('M04 仅本人前缀',original,['看实际','定位实启','101000','看六局','130000']);
 await hit('查条件');await expect('K02 前缀跨页', ['最早 140000'], ['看实际','定位实启','101000','看六局']);
 await p.locator('nav:visible').getByRole('link',{name:'比赛中心'}).first().click();
 await button('对照六局转兵').click();
 await expect('M07 从比赛库另行取件仍被拒',['当前内容不可用'],['1/2','2/3','143000','试换 ER2']);
 await noOrigin('M07 缩权后独立进入');
 // 权限变化只能由本域显式重开。访客及另一组比赛的重授不恢复整组。
 const settings=async name=>{
   await mark(id,'前 · '+name,await p.locator('main h1').innerText());
   await p.locator('#app [data-a="access"]').click();
   await panel.getByRole('button',{name,exact:true}).click();
   await panel.waitFor({state:'hidden'});
 };
 const rejected=async label=>{
   await button('对照六局转兵').click();
   await expect('M07 '+label,['当前内容不可用'],['EC-01','1/2','2/3','143000','试换 ER2','回原事件']);
 };
 await settings('切换到访客乙');
 await expect('M01 访客工作区无私件',['本空间暂无资料'],['EC-01','143000','回原事件'],p.locator('main'));
 await button('打开比赛中心合成示例').click();
 await rejected('访客公开空间不得查整组');
 await check(id,'访客无教甲的授权演示',await lab.locator('summary').count(),0);
 await settings('切回教甲');
 await rejected('换人归来仍拒绝整组');
 await settings('缩小比赛范围 · 撤一局并重查');
 await expect('M01 另一组撤权',['8 局'],['EC-01','143000'],p.locator('main'));
 await rejected('缩小外组不授予本组');
 await hit('选其他材料');
 await p.locator('summary').filter({hasText:'样本可见范围'}).click();
 await button('重新授权并查库').click();
 await expect('M01 渡口组重新授权',['9 局'],['EC-01','143000'],p.locator('main'));
 await rejected('渡口获权不恢复 EC 整组');
 await hit('选其他材料');await button('第二座靶场').click();await hit('收到转兵信号');await expect('M04 单独重开前缀',original,['101000','143000','看六局','看实际']);
 await rights('模拟重新获权');await expect('M04 重开前',original,['101000']);
 await hit('看实际','首件交付 · 140000');await expect('M04 另取原件',['原字段delivered','首件按期']);
 await hit('看六局');await selected('M07','EC-01',false);
 await hit('EC-02','回原事件');await expect('M04 重授后独立新原点',original,['EC-02','143000']);
 await enter(63,'多轮施压');
 const good=['只列续压候选','余量2～13 秒','净增 +25'];
 await expect('M05 同窗同池',good);
 await source('查时间',['28 − 26 至 35 − 22 秒','2000～13000 毫秒']);
 await source('查增减',['70 − 20 − 15 − 10 ＝ +25']);
 await hit('账 B');await expect('M05 先手独立净额',['停此线','2～13 秒','净增 −5']);
 await source('查增减',['70 − 35 − 20 − 20 ＝ −5']);

 await hit('恢复 20:18–20:25');await expect('M05 B 账与早窗',['停此线','−8～3 秒','先手待核','净增 −5']);
 await hit('账 A');await expect('M05 A 账与早窗',['续压待核','−8～3 秒','净增 +25']);
 await hit('是否续压','缺成本');await expect('K02 撤成本不撤时间',['续压待核','−8～3 秒','净额待核'],['净增 +25']);
 await hit('恢复 20:28–20:35');await expect('K02 缺账保留稳早',['续压待核','稳早','净额待核']);
 await hit('账 A','恢复 20:26–20:35');await expect('K02 含等不足稳早',['0～13 秒','先手待核','续压待核']);
 await hit('双方同在 20:26');await expect('K02 等时停',['停此线','0～0 秒','无法抢先']);
 await hit('恢复原题','保底缺 1');await expect('K02 正账破底',['停此线','已破底','净增 +25']);
 await hit('保底为 0');await expect('K02 保底含等',good);
 await hit('恢复原题','回分析页');await expect('M05 补全同基线',good);
 await hit('试演续压','账 B','退出待核');await expect('B02 独立否决与待核并列',['停此线','净增 −5','退出待核']);
 await back('M05');await expect('M05 试演不改原账',good);
};


// 单独运行的作者假设演算，不是六局登记观察，不计入原页面实走。
// node checks/economy.cjs --scan try-economy.html 1440 390
// 仅在浏览器首次取本地文件时交一份内存副本，不覆盖文件、不读写已运行的页面状态。
if(require.main===module) runScanCases().catch(error=>{console.error(error.stack);process.exitCode=1});
async function runScanCases(){
 const {chromium}=require('playwright'),assert=require('node:assert/strict');
 const fs=require('node:fs'),hash=data=>require('node:crypto').createHash('sha256').update(data).digest('hex');
 const [kind,path,...sizes]=process.argv.slice(2);
 assert.equal(kind,'--scan');
 assert.ok(sizes.length&&sizes.every(v=>['1440','390','320'].includes(v)));
 const file=fs.realpathSync(path),url=require('node:url').pathToFileURL(file).href;
 const html=fs.readFileSync(file,'utf8');
 const original=JSON.parse(html.match(/,REPORT=(\{[^\n]+\});\n/)[1]).economy;
 const input=JSON.stringify(original);
 assert.equal(html.split(input).length,2);
 assert.deepEqual([original.build,original.fact,original.rules,original.plan.decision,original.plan.deadline],['EC1','EF1','ER1',100000,145000]);
 const get=(doc,game)=>doc.rows.find(r=>r.game===game);
 const six=get(original,'EC-06');
 assert.deepEqual([six.start,six.work_closed,six.delivered],[111000,true,146000]);
 const cases=[
   // 06 的观测实启、全窗扫描、应判及可判分数，均为独立题。
   [111000,false,'未知','1/1'],[111000,true,'超窗','1/2'],
   [100000,false,'及时','2/2'],[100000,true,'及时','2/2'],
   [110000,false,'及时','2/2'],[110000,true,'及时','2/2'],
   [110001,false,'未知','1/1'],[110001,true,'超窗','1/2'],
   [null,false,'未知','1/1'],[null,true,'未采用','1/2']
 ];
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--disable-background-networking','--disable-component-update','--no-first-run']});
 try{
  console.log('独立假设演算，未改变已登记样本',hash(html),browser.version());
  for(const size of sizes){
   const width=Number(size),height=({1440:900,390:844,320:640})[width];
   for(const [start,work_closed,verdict,ratio] of cases){
    const hypothetical=JSON.parse(input);
    Object.assign(get(hypothetical,'EC-06'),{start,work_closed});
    const body=html.replace(input,JSON.stringify(hypothetical));
    const ctx=await browser.newContext({offline:true,serviceWorkers:'block',locale:'zh-CN',viewport:{width,height}});
    try{
     const page=await ctx.newPage(),errors=[],requests=[];
     page.setDefaultTimeout(10000);
     page.on('pageerror',error=>errors.push(error.message));
     await ctx.route('**/*',async route=>{
      const target=route.request().url().split('#')[0];
      requests.push(target);
      if(target!==url)return route.abort();
      return route.fulfill({status:200,contentType:'text/html; charset=utf-8',body});
     });
     await page.goto(url+'#M01');
     const click=name=>page.getByRole('button',{name,exact:true}).click();
     await click('对照六局转兵');await click('EC-06');
     const main=page.locator('main');
     const ratioText=await main.locator('.ec-answer').first().innerText();
     const source=await main.locator('.ec-source').innerText();
     const actual=[ratioText,source.match(/采用(未知|及时|超窗)|未采用/)?.[0]];
     const expected=['采用 '+ratio+' · 按期 2/3',verdict==='未采用'?verdict:'采用'+verdict];
     const label=JSON.stringify({width,start,work_closed});
     assert.deepEqual(actual,expected,label);
     await click('查实启轨');
     const view=await main.innerText();
     assert.ok(view.includes('EC-06')&&view.includes('扩建实启 · '+(start??'待核')),label+' 选行与时刻');
     assert.ok(view.includes(work_closed?'扫描完整':'扫描不完整'),label+' 扫描');
     assert.ok(view.includes(verdict==='未知'?'采用未知':verdict==='及时'?'判为及时采用':'判为未及时采用'),label+' 实启判定');
     await click('查当前原件');
     const detail=(await page.getByRole('dialog').innerText()).replace(/\s+/g,'');
     assert.ok(detail.includes('work_closed'+work_closed)&&detail.includes('start'+(start??'未证')),label+' 实启取证');
     await page.keyboard.press('Escape');
     await click('首件交付 · 146000');
     assert.ok((await main.innerText()).includes('首件迟交'),label+' 交付凭证');
     assert.deepEqual(requests,[url]);assert.deepEqual(errors,[]);
     console.log('OK',label,actual.join(' · '),'独立交付迟');
    }finally{await ctx.close()}
   }
   // 第八版。保留原十题，追加合法空扫、反序、独立研究、同一时刻及库存边界。
   const extra=[];
   const row=(name,index,patch,expected)=>extra.push({name,change:doc=>Object.assign(doc.rows[index],patch),expected});
   for(const work_closed of [false,true]){
    row('06 早于决定 '+work_closed,5,{work_closed,start:99999},'冲突');
    row('05 无实启 '+work_closed,4,{work_closed},work_closed?'1/3':'1/2');
   }
   for(const key of ['building_done','first_work','delivered','tech_done']){
    for(const t of [110000,110001])row('05 空扫 '+key+' '+t,4,{work_closed:true,[key]:t},
      key!=='tech_done'&&t<=110000?'冲突':'1/3');
    row('05 缺扫 '+key,4,{work_closed:false,[key]:110000},'1/2');
   }
   for(const [name,i,change] of [
    ['05 独立研究早于决定',4,{tech_done:99999,delivered:null}],
    ['05 研究晚于交付',4,{tech_done:143001}],
    ['05 研究晚于首件开工',4,{tech_done:142001,first_work:142000}],
    ['05 缺启仍须顺序',4,{order:143001}],
    ['06 布尔混入时点',5,{start:true}],
    ['06 数字冒充覆盖',5,{work_closed:1}],
    ['03 资格外成员错序',2,{order:102000,start:101000}],
    ['06 未登记列',5,{surplus:12}],
    ['06 重复局号',5,{game:'EC-05'}]])row(name,i,change,'冲突');
   row('05 同刻研究与交付',4,{tech_done:143000},'1/2');
   row('05 同刻完工和交付',4,{building_done:143000,first_work:143000},'1/2');
   row('04 交存时刻未证',3,{deposit_ms:null},'1/2');
   for(const [wood,count,bounds,rate] of [
    [69,'0、6、0','−31 或 −1 木 · 不足','采用 — · 按期 —'],
    [70,'3、2、1','−30 或 0 木 · 先后待核','采用 1/2 · 按期 2/3'],
    [99,'3、2、1','−1 或 +29 木 · 先后待核','采用 1/2 · 按期 2/3'],
    [100,'5、1、0','0 或 +30 木 · 足额','采用 1/3 · 按期 2/3']
   ])extra.push({name:'独立库存 '+wood,change:doc=>{doc.plan.wood=wood},expected:{count,bounds,rate}});
   extra.push({name:'原 80 木再取',change:()=>{},expected:'1/2'});
   for(const {name,change,expected} of extra){
    const hypothetical=JSON.parse(input);
    change(hypothetical);
    const ctx=await browser.newContext({offline:true,serviceWorkers:'block',locale:'zh-CN',viewport:{width,height}});
    try{
     const page=await ctx.newPage(),errors=[],requests=[];
     page.setDefaultTimeout(10000);
     page.on('pageerror',e=>errors.push(e.message));
     await ctx.route('**/*',route=>{
      const target=route.request().url().split('#')[0];requests.push(target);
      return target!==url?route.abort():route.fulfill({status:200,contentType:'text/html; charset=utf-8',body:html.replace(input,JSON.stringify(hypothetical))});
     });
     await page.goto(url+'#M01');
     const click=name=>page.getByRole('button',{name,exact:true}).click();
     const main=page.locator('main'),read=()=>main.innerText();
     if(name.startsWith('06 早于决定')){
      await click('第二座靶场');await click('收到转兵信号');
      const cash=await read();
      assert.match(cash,/计划付后余 10 木/);assert.doesNotMatch(cash,/409|冲突|99999/);
      await click('看六局');
     }else await click('对照六局转兵');
     const seen=await read();
     if(expected==='冲突'){
      assert.match(seen,/409[\s\S]+观察资料冲突/,name);
      assert.doesNotMatch(seen,/采用 |按期 |比较规则|ER2|EC-0|Econ-1|原观察|1\/2|2\/3/,name);
      if(name==='06 早于决定 false'){
       await click('选其他材料');await click('第二座靶场');await click('收到转兵信号');
       await main.locator('summary').filter({hasText:'演示资料范围'}).click();
       await click('仅保留本人前缀');
       await page.locator('nav:visible').getByRole('link',{name:'比赛中心'}).first().click();
       await click('对照六局转兵');
       const denied=await read();
       assert.match(denied,/当前内容不可用/);assert.doesNotMatch(denied,/409|冲突|Econ-1|ER2|1\/2/);
      }
     }else if(typeof expected==='object'){
      assert.ok(seen.includes('独立试算')&&seen.includes(expected.count)&&seen.includes(expected.rate),name);
      assert.doesNotMatch(seen,/R-EC|Econ-1|比较规则|原观察/);
      const line=main.locator('dl div').filter({hasText:'EC-04'});
      assert.ok((await line.innerText()).includes(expected.bounds),name);
     }else{
      assert.ok(seen.includes('采用 '+expected+' · 按期 2/3'),name);
      if(name==='04 交存时刻未证'){
       await click('EC-04');
       const reason=await main.locator('.ec-source').innerText();
       assert.match(reason,/时刻缺证/);assert.doesNotMatch(reason,/同刻缺序/);
      }
      await click('比较规则');await click('试换 ER2');
      assert.ok((await read()).includes('采用 — · 按期 —'),name);
     }
     assert.deepEqual(requests,[url]);assert.deepEqual(errors,[]);
     console.log('OK',width,name,JSON.stringify(expected));
    }finally{await ctx.close()}
   }
   console.log('PASS 追加',width,extra.length);
  }
  assert.equal(fs.readFileSync(file,'utf8'),html);
  assert.equal(JSON.stringify(original),input);
  console.log('PASS',sizes.length*cases.length,'仅作者假设，原输入与文件未变');
 }finally{await browser.close()}
}

