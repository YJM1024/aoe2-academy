'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'),{createHash}=require('node:crypto');
const {chromium}=require(require.resolve('playwright',{paths:[__dirname,path.join(require('node:os').homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules')]}));
const folder=__dirname, files='index.html app.js style.css scene.svg course.js drill.js class.js progress.js'.split(' ');
const sha=name=>createHash('sha256').update(fs.readFileSync(path.join(folder,name))).digest('hex');
const hashes=()=>Object.fromEntries(files.map(f=>[f,sha(f)]));
const url=pathToFileURL(path.join(folder,'index.html')).href;
const runs=[],errors=[];
async function walk(b,width,short=false){
 const ctx=await b.newContext({viewport:{width,height:width<500?844:900},offline:true});
 const page=await ctx.newPage();
 page.on('pageerror',e=>errors.push(e.message));
 page.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url())});
 page.setDefaultTimeout(3000);
 const result={width,steps:0,observations:[]}; runs.push(result);
 // 只通过浏览器中可见的操作、文字和控件状态作判断。
 let doing='open';
 const find=a=>page.locator('button[data-act="'+a+'"]:visible').first();
 const text=()=>page.locator('body').innerText();
 async function check(term){
   const actual=await text();assert(actual.includes(term),'缺少 '+term+'，当前页面 '+actual.slice(-340))
 }
 async function no(term){assert(!(await text()).includes(term),'意外出现 '+term)}
 async function snap(tag){
   if(process.env.SHOTS){await page.screenshot({path:path.join(process.env.SHOTS,width+'-'+tag+'.png'),fullPage:true})}
 }
 async function widthCheck(){
   const gap=await page.evaluate(()=>Math.max(document.documentElement.scrollWidth-innerWidth,...Array.from(document.querySelectorAll('dialog[open]'),e=>e.scrollWidth-e.clientWidth)));
   assert(gap<=1,'横向溢出 '+gap+'px'); assert.deepEqual(errors,[])
 }
 async function click(actions){
  for(const a of actions.split(' ')){
   doing=a;await find(a).click();result.steps++;await widthCheck();
  }
 }
 async function choose(id){await click('nav.switch nav.choose.'+id+' nav.start')}
 async function course(t,i=0){
   for(const [j,v] of [...t].entries())await page.locator('input[name="ct-'+j+'"][value="'+v+'"]').check();
   if(i>2)await page.locator('#ct-conf').fill(String(60+5*i));
   await click('ct.check');await no('教练讲评');await click('ct.lock');await check('教练讲评');
 }
 async function six(){
   for(const [i,t] of ['21','12122','21','212','12','212'].entries()){
     if(i)await click('ct.next');await course(t,i);
   }
 }
 async function test(i,answer){
   if(!answer)return click('r.miss r.confirmMiss r.next');
   await page.locator('[name="linAnswer"][value="'+answer+'"]').check();
   await page.locator('[name="linConfidence"]').fill(String([55,70,75,80,90,85][i]));
   await click('r.preview r.lock');await no('申诉已受理');await click('r.review');
   if(i===4&&answer==='check'){await click('r.appeal');await page.reload();await check('核对申诉');await click('r.send');await check('申诉已受理')}
   await click('r.next')
 }
 async function runLin(alternate){
   await find('nav.start').focus();await page.keyboard.press('Enter');await check('周一能学多久');
   await click('r.20');await check('顺延');
   if(!alternate)await click('r.60');
   await click('r.apply r.note0 r.comment');
   await page.locator('[name=linReview]').fill('缺少连续两轮产出。');
   await click('r.course');await snap('course');
   await six();await click('ct.finish');await check(alternate?'1 月 5 日':'1 月 4 日');
   await click('r.start');await snap('quiz');
   for(const [i,a] of (alternate?[null,'check','decline']:['check','decline','decline']).entries())await test(i,a);
   for(let n=1;n<=3;n++){
    await click('r.play');await page.locator('[name=linMemo]').fill('第 '+n+' 场 · 赛后笔记');await click('r.save');
   }
   await click('r.delay');
   for(const [i,a] of ['decline',alternate?'decline':'check','check'].entries())await test(i+3,a);
   const metrics=async()=> (await page.locator('.lr-metric>div').allInnerTexts()).map(x=>x.split(/\s+/).join(' '));
   const first=await metrics();
   if(alternate){await no('本轮判断达标');assert.match(first[0],/0\/1.*覆盖 1\/2/);assert.match(first[1],/1\/2.*覆盖 2\/2/)}
   else{
    assert.match(first[0],/2\/2.*覆盖 2\/2/);assert.match(first[1],/1\/1.*覆盖 1\/2/);
    await no('本轮判断达标');await click('r.verdict');
    const final=await metrics();await check('本轮判断达标');assert.match(final[1],/2\/2.*覆盖 2\/2/);
    assert.match(final[2],/1\/1.*覆盖 1\/2/);assert.equal(final[2],first[2]);
    await click('r.v1');assert.deepEqual(await metrics(),first);await click('r.v2');await snap('report');
    result.observations.push({case:'J2 同秒改判',first,final});
   }
   await click('r.lookup r.finish');await check('后续安排已保存');
   if(alternate)result.observations.push({case:'J2 改期、缺测、误判均保留',first});
 }
 try{
  await page.goto(url);await check('模拟数据');await check('工坊建成');await widthCheck();await snap('home');
  await page.keyboard.press('Tab');await page.keyboard.press('Enter');
  assert.equal(await page.evaluate(()=>document.activeElement.id),'main');
  await click('nav.evidence.0');await check('把握 90%');await page.keyboard.press('Escape');
  await click('nav.day.1');await check('19:50');
  await click('nav.records nav.bookmark nav.home nav.switch');await snap('chooser');await click('nav.close');
  await runLin(false);
  await click('nav.home nav.records');await check('已安排下一步');
  await click('nav.reset nav.close');await check('已安排下一步');
  if(!short){await click('nav.reset nav.confirm');await runLin(true)}
  await choose('an');await click('ct.start');await course('11');await check('先改这一处');
  await click('ct.next');await course('212');await click('ct.next');await course('21');await check('还剩 2 分钟');await click('ct.later');await check('另约清单');
  result.observations.push('J1 错答、补练、重答，余 2 分钟另约');
  await choose('he');await page.locator('[name=ct-0][value="2"]').check();
  await page.reload();assert(await page.locator('[name=ct-0][value="2"]').isChecked());
  await six();await check('结业');result.observations.push('J4 恢复草稿，六卷结业');
  if(!short){
   await click('nav.reset nav.confirm nav.start');
   for(const [i,t] of ['21','12122','21','212'].entries()){await course(t,i);await click('ct.next')}
   await course('22',4);await click('ct.next');await check('先扣占用');await course('1');
   await click('ct.next');await course('11',4);await click('ct.next');await check('用到达时间检验调令');await course('21');
   await click('ct.next');await course('12',4);await click('ct.next');await course('212',5);
   await check('转型课结业');await check('49 分钟');result.observations.push('J4 到位计算与改线两处错误独立补练，跨日完成');
   await choose('an');await click('nav.reset nav.confirm nav.start ct.start');await course('11');
   await click('ct.next');await course('212');await click('ct.next');await course('11');
   await check('暂停自动补练');await click('nav.home');assert.equal((await page.getByText('查看错题',{exact:true}).count()),2);result.observations.push('J1 同错二次暂停');await click('nav.reset nav.confirm nav.start ct.start');await course('21');await check('还剩 8 分钟');
  }
  await choose('zhou');
  const drill=seq=>click(seq.split(' ').map(a=>'drill.'+a).join(' '));
  await drill('start store aim order exec feedback');
  for(let j=0;j<3;j++)await drill('start order exec feedback');
  await drill('start long safe back order exec missing');await check('回执待核');await check('B 脱险仍为 1/1');await snap('drill');
  await drill('recover records');await check('已用 47 分钟');await check('新增 0 张答卷');
  result.observations.push('J3 三次单线解锁双线，原轨补证后 47 分钟，0 张答卷');
  async function twoRooms(){
   await click('k.lock k.wrong k.sign k.sign k.room.b2 k.lock k.sign k.seat.host k.release');
   await check('拒绝揭晓');await check('2/3');await no('甲的个人讲评');await click('k.seat.board');await no('59');await click('k.seat.host');
  }
  await choose('east');await twoRooms();await click('k.deadline k.expire k.release');await check('停止揭晓');await click('nav.home');await check('查看停揭原因');await click('nav.start k.seat.board nav.home');await check('查看课堂状态');
  await click('nav.reset nav.confirm nav.start');await twoRooms();
  await click('k.room.a2 k.sign k.seat.host');await check('3/3');await check('2/2');await no('个人讲评 · 已核验');await snap('host');
  await click('k.release k.room.a1 k.review');await check('甲的个人讲评');await check('行动可行，依据需要补练');await no('乙的个人讲评');
  await click('k.seat.b k.review');await check('本次课堂演示已完成');await check('乙的个人讲评');await no('甲的个人讲评');await click('k.seat.board');await check('59');
  result.observations.push('J5 缺签阻止揭晓，超时停揭，齐签后分别讲评');
  await choose('north');
  const team='k.step.0 k.step.1 k.seat.d k.step.2 k.seat.e k.step.3';
  await click(team+' k.deadline k.expire');await check('0/1');await click('nav.home');await check('查看复盘');
  await click('nav.reset nav.confirm nav.start '+team+' k.seat.c k.leave');await check('离岗被阻止');
  await click('k.seat.e k.step.4 k.step.5 k.step.6 k.seat.c');await check('实收完成回报');
  await click('k.step.7 k.seat.team');await check('已合练北口交接 1 次');
  result.observations.push('J6 超时和提前离岗均受限，收到完成回报后交接一次');
  await click('nav.switch nav.choose.lin nav.records');await check('已安排下一步');
  for(let j=0;j<4;j++){
    await click('nav.source.'+j+' nav.enter.'+j+' nav.back');await check('合成教学片段');await click('nav.close')
  }
  result.observations.push('四个来源可往返，恢复林的记录，取消重置不丢进度');
  console.log(width,result.steps,'ok');
 }catch(e){
   console.error(width,doing,errors, (await text()).slice(-420));throw e
 }finally{await ctx.close()}
}
async function main(){
 const before=hashes();
 const b=await chromium.launch({channel:'chrome',headless:true});
 try{
   await Promise.allSettled([walk(b,1440),walk(b,390,true)]).then(list=>{const err=list.find(r=>r.status==='rejected');if(err)throw err.reason});
   const p=await b.newPage({offline:true,viewport:{width:390,height:844}});
   await p.addInitScript(()=>Object.defineProperty(window,'localStorage',{get(){throw Error('模拟存储停用')}}));
   await p.goto(url);await p.getByText('进度仅在本页保留',{exact:false}).waitFor({timeout:2500});
   await p.locator('[data-act="nav.start"]').click();await p.locator('[data-act="r.apply"]').click();await p.locator('[data-act="r.note0"]').waitFor({timeout:2500});
   assert.deepEqual(hashes(),before);assert.deepEqual(errors,[]);
   const out={time:new Date().toISOString(),browser:await b.version(),sha256:before,storageOff:'提示仅本页保存，可开始与应用计划',runs,errors};
   if(process.argv.includes('--record'))fs.writeFileSync(path.join(folder,'results.json'),JSON.stringify(out,null,2)+'\n');
   console.log('通过',out.browser);
 }finally{await b.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1});
