'use strict';
// 离线交互核对。只驱动实际控件，读公开的只读模拟快照和可见文本。除 --record 外不写入交付目录。
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'),{createHash}=require('node:crypto');
const resolvePath=path.join(require('node:os').homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules');
const {chromium}=require(require.resolve('playwright',{paths:[__dirname,resolvePath]}));
const root=path.resolve(__dirname,'../prototype'), record=process.argv.includes('--record');
const names=['index.html','style.css','app.js','sim.js'];
const urls=names.map(n=>pathToFileURL(path.join(root,n)).href);
const digest=file=>createHash('sha256').update(fs.readFileSync(file)).digest('hex');
const hashes=()=>Object.fromEntries(names.map(n=>[n,digest(path.join(root,n))]));
const runs=[],errors=[],before=hashes(),eq=assert.deepEqual;
async function walk(browser,width){
 const viewport={width,height:width===390?844:900};
 const ctx=await browser.newContext({viewport,offline:true,reducedMotion:'reduce'});
 const page=await ctx.newPage();
 const run={viewport,actions:0,views:[],observations:[]};runs.push(run);
 let last='open';
 page.setDefaultTimeout(10000);
 page.on('pageerror',err=>errors.push(err.message));
 page.on('request',r=>{if(!urls.includes(r.url()))errors.push('Unexpected '+r.url())});
 page.on('requestfailed',r=>errors.push(r.url()+' failed'));
 async function body(){return (await page.locator('#content').innerText()).replace(/\s+/g,' ')}
 async function see(re){assert.match(await body(),re,last)}
 async function state(){return await page.evaluate(()=>window.Sim19.state())}
 async function click(sel,key=false){
  last=sel;const l=page.locator(sel);
  assert.equal(await l.count(),1,sel);
  assert(await l.isVisible(),sel);
  if(key){await l.focus(); await l.press('Enter')}else await l.click();
  run.actions++;
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth+1),'horizontal scroll '+sel);
  return state()
 }
 async function view(id,key=false){
  await click('[data-view="'+id+'"]',key);
  assert((await body()).length>42);
  if(!run.views.includes(id))run.views.push(id);
 }
 const act=(a,v)=>click('[data-action="'+a+'"]'+(v===undefined?'':'[data-value="'+v+'"]'));
 function note(s){run.observations.push(s)}
 async function chart(target){
  const pixels=await page.evaluate(()=>{
   const rect=s=>document.querySelector(s).getBoundingClientRect();
   let x=rect('.line0 .track'),h=rect('.highlight');
   return {lo:h.left-x.left,hi:h.right-x.left,w:x.width,ticks:Array.from(document.querySelectorAll('.ticks span')).map(n=>{
    const r=n.getBoundingClientRect();return [n.innerText,r.left+r.width/2-x.left,r.height]
   })};
  });
  assert(pixels.w>100);for(const [pos,t] of [[pixels.lo,target[0]],[pixels.hi,target[1]]])
   assert(Math.abs(pos-t*pixels.w/20000)<=1.1,JSON.stringify(pixels));
  eq(pixels.ticks.map(x=>x[0]),['0','5','10','15','20']);
  pixels.ticks.forEach(([label,ctr,h])=>{assert(Math.abs(ctr-Number(label)*pixels.w/20)<=1.1);assert(h<26)});
 }
 async function shot(tag){
  if(process.env.AOE19_SHOTS) await page.screenshot({path:path.join(process.env.AOE19_SHOTS,width+'-'+tag+'.png')});
 }
 try{
  await page.goto(urls[0]); await page.locator('[data-view=core]').waitFor();
  eq(await page.locator('[data-view]').count(),8);
  const start=await state(); await view('core');
  await shot('core');await chart([5000,11000]);
  await see(/双靶场/);
  await view('features',true);await see(/3000 ms/);await see(/5000, 6000/);
  let s=await act('manifest','A18');await chart([8000,14000]);eq(s.features.clipped,[[8000,10000],[13000,14000]]);
  await see(/13000, 14000/);await see(/3000 ms/);
  s=await act('manifest','A19');await chart([10000,14000]);eq(s.features.local_ms,1000);await see(/1000 ms/);
  await act('manifest','A17');
  note('键盘进入特征。A17 与 A18 同为 3000 ms，页面区间不同。A19 为 1000 ms。');
  for(const [input,expected,re] of [['point','UNKNOWN',/同刻|时长/],['same','NOT_APPLICABLE',/设施/],['disjoint','KNOWN',/0 ms/],['caption','USE_DENIED',/展示|标题/],['revoked','RESTRICTED',/撤销|受限/]]){
   await view('core');s=await act('source',input);eq(s.core.status,expected);await see(re);
   eq(s.features.local_ms,input==='disjoint'?0:null);
  }
  await view('features');assert(!/3000 ms|13000, 14000/.test(await body()));
  await view('plan');eq(await page.locator('[data-action=compute]:enabled').count(),0);
  await view('core');await act('source','base');note('单点、同主体、无交集、展示字段、撤权及恢复均已区分。');
  await view('templates');s=await act('template',true);eq(s.templates.obligations,['full','local','why']);eq(s.templates.intent,'UNKNOWN');assert(!(await body()).includes('材料清单已核'));
  await view('plan');
  for(const budget of [5,6,7,8]){
    await act('budget',budget); const p=(await act('compute')).plan;
    eq(p.completed,budget===5?['F']:budget===8?['F','W','L']:['F','W']);
    eq(p.remaining,budget===7?1:0);if(budget===7||budget===6)eq(p.resume,'s5');
    await view('templates');if(budget>5){await see(/补损/);await see(/材料清单已核/)}
    else {await see(/动机核查未运行/); assert(!(await body()).includes('材料清单已核'))}
    await view('plan');
  }
  note('三问优先顺序 F→W→L，预算 5、6、7、8 各保留正确去向。');
  await view('plan');await act('mode','local');await act('budget',5);s=await act('compute');eq([s.plan.computed,s.plan.reuse],[5,0]);
  await view('templates');await act('template',false);await view('plan');await act('mode','all');await act('budget',6);
  s=await act('compute');eq([s.plan.computed,s.plan.remaining,s.plan.resume],[5,1,'s5']);await see(/s5/);
  await act('budget',7);s=await act('compute');eq([s.plan.logical,s.plan.computed,s.plan.reuse,s.plan.remaining],[10,7,3,0]);await see(/实算/);
  eq((await act('compute')).plan,s.plan);
  note('单问 5，预算 6 留待办 s5，预算 7 实算 7 复用 3，重复执行未重复记账。');
  await view('run');
  for(const [k,h,p,known] of [['timeout',400,0,false],['retry',400,0,false],['receipt',0,300,true],['repeat',0,300,true],['dispute',100,300,false],['settle',0,350,true]]){
   const t=(await act(k)).run;eq([t.sends,t.held,t.posted,t.feeKnown],[1,h,p,known]);
   if(k==='retry')assert.match(await page.locator('#notice').innerText(),/拒绝|重发/);
  }
  await see(/250/);note('超时拒重发，实结 300，异额只补占 100，裁决净结 350、可用 250。');
  await view('monitor');await act('feedback','e1');await act('feedback','e1');let m=(await act('feedback','e2')).monitor;
  eq([m.received,m.events,m.findings,m.independent],[3,2,1,1]);await see(/触发/);note('三投递、两反馈、一发现、一来源。');
  await view('evolution');s=await act('evaluate','ATbad');eq([s.evolution.status,s.evolution.exact],['REJECT',2]);await see(/漏掉/);
  s=await act('evaluate','polluted');eq(s.evolution.status,'BLOCK_BEFORE_OPEN');await see(/同源/);
  await view('release');eq((await act('approve')).release.approved,false);
  await view('evolution');s=await act('evaluate','AT1');eq([s.evolution.status,s.evolution.exact],['SIM_PASS',8]);await see(/8\s*\/\s*8/);
  note('全未知命中 2/8 被拒。同源开验前拦截，不能批试算。合成候选 8/8。');
  await view('release');let r=(await act('approve')).release;eq([r.approved,r.reviewed,r.sequence],[true,false,2]);
  eq((await act('publish',true)).release.sequence,2);
  for(const k of ['skip','edge','window','empty','target']){
   r=(await act('rebuild',k)).release;
   assert(r.diff.length && !r.reviewed && r.sequence===2);
   assert((await body()).includes(r.diff[0]));
  }
  async function verify(){
   r=(await act('rebuild','clean')).release;eq(r.diff,[]);assert(!r.reviewed);
   await see(/两路一致/);r=(await act('review')).release;assert(r.reviewed);
  }
  await verify();eq((await act('rebuild','clean')).release,r);
  r=(await act('rebuild','skip')).release;assert(!r.reviewed);eq((await act('publish',true)).release.sequence,2);
  await verify();r=(await act('publish',false)).release;eq([r.sequence,r.failedIndex],[2,true]);await see(/索引缺失/);
  async function enable(){
   r=(await act('publish',true)).release;eq([r.sequence,r.report,r.manifest,r.delivery],[4,'69/i1','AT1',['ACK','FAILED']]);
  }
  await enable();note('批准范围后不能直接生效。故障五种均可见，终审后换件须重验。故障序 3 保持 2，恢复到 4。');
  r=(await act('retryDelivery')).release;eq([r.delivery,r.read,r.used],[['ACK','ACK'],false,false]);
  r=(await act('read')).release;eq([r.read,r.used],[true,false]);
  r=(await act('use')).release;assert(r.used);await see(/已读且采用/);
  eq((await act('next')).release.sequence,5);r=(await act('rollback')).release;
  eq([r.sequence,r.prior,r.rollbackTo,r.manifest],[6,5,4,'AT1']);await see(/回退至序 4/);
  await act('releaseReset');await act('approve');await verify();await enable();await act('next');await act('revoke');
  r=(await act('rollback')).release;eq([r.sequence,r.revoked,r.manifest],[5,true,'AT2']);await see(/已撤权/);
  await act('releaseReset');await act('approve');await verify();await enable();await act('revoke');await see(/无权读取/);assert(!(await body()).includes('69/i1'));
  note('确认、实读、采用分开。合法回退记 6。撤旧权保留独立的 5，撤当前权封锁结果。');
  await act('reset');await see(/双靶场/);
  s=await state();for(const k of ['core','plan','run','monitor','evolution','release'])eq(s[k],start[k]);
  eq(run.views.length,8);await shot('reset');note('已恢复初始状态。');
 }catch(e){console.error(width,last,errors, (await body()).slice(0,550));throw e}
 finally{await ctx.close()}
}
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true});
 const version=browser.version();
 try{for(const width of [1440,390])await walk(browser,width)}finally{await browser.close()}
 eq(errors,[]);eq(before,hashes());
 const out={scope:'016 r1 · 本地合成演练',node:process.version,chrome:version,offline:true,prototype:before,probe:digest(__filename),runs,errors};
 const file=path.join(__dirname,'results.json');
 if(record)fs.writeFileSync(file,JSON.stringify(out,null,2)+'\n');
 else if(fs.existsSync(file)){
  const ref=JSON.parse(fs.readFileSync(file));for(const k of ['prototype','probe','runs','errors'])eq(out[k],ref[k]);
 }
 console.log(JSON.stringify({chrome:version,views:runs.map(r=>r.views.length),steps:runs.map(r=>r.actions),errors,record}));
})().catch(e=>{console.error(e);process.exitCode=1});
