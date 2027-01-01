'use strict';
// Offline UI acceptance. Interact through visible controls only.
// Run without flags to compare the observations with the recorded candidate.
const fs = require('node:fs');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {createHash} = require('node:crypto');
const assert = require('node:assert/strict');
const cache = path.join(require('node:os').homedir(), '.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules');
const {chromium} = require(require.resolve('playwright', {paths:[__dirname, cache]}));
const root = path.resolve(__dirname, '../prototype');
const names = ['index.html','style.css','app.js','sim.js'];
const urls = names.map(n=>pathToFileURL(path.join(root,n)).href);
const sha = p=>createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const source = ()=>Object.fromEntries([...names.map(n=>['prototype/'+n,path.join(root,n)]),['proof/walk.cjs',__filename]].map(([k,p])=>[k,sha(p)]));
const record = process.argv.includes('--record');
const file = path.join(__dirname,'results.json');
const shots = process.env.AOE20_SHOTS;
const before = source();
const runs = [];
const errors = [];
const views = ['overview','data','jobs','models','access','monitor','capacity','release'];
async function walk(browser,width){
  const viewport = {width,height:width===390?844:900};
  const ctx = await browser.newContext({viewport, offline:true, locale:'zh-CN', reducedMotion:'reduce'});
  const page = await ctx.newPage();
  const main = page.locator('main');
  const out = {viewport, views:[], navigation:0, actions:[], observations:[]};
  runs.push(out);
  const seen = new Set();
  let last = 'open';
  const $ = s=>page.locator(s);
  const field = id=>$('[data-field="'+id+'"]');
  const compact = s=>s.replace(/\s+/g,' ').trim();
  const read = async()=>compact(await main.innerText());
  page.setDefaultTimeout(15000);
  page.on('pageerror',e=>errors.push(e.message));
  page.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
  page.on('request',r=>{seen.add(r.url());if(!urls.includes(r.url()))errors.push('unexpected '+r.url())});
  page.on('requestfailed',r=>errors.push('failed '+r.url()));
  async function has(...items){
    const body=await read();
    for(const x of items)assert(typeof x==='string'?body.includes(x):x.test(body),last+' → '+x+'\n'+body.slice(0,950));
  }
  async function check(){
    const info = await page.evaluate(()=>{
      const vw=document.documentElement.clientWidth, rect=document.querySelector('main').getBoundingClientRect();
      const spill=Array.from(document.querySelectorAll('main button,main select,main input')).filter(x=>{
        const r=x.getBoundingClientRect();
        return r.width && (r.left< -1 || r.right>vw+1);
      }).map(b=>b.innerText||b.name||b.tagName);
      return [document.documentElement.scrollWidth-vw,rect.left,rect.right-vw,spill];
    });
    assert(info[0]<=1 && info[1]>=-1 && info[2]<=1 && !info[3].length,last+': horizontal overflow '+JSON.stringify(info));
    assert.deepEqual(errors,[]);
  }
  async function show(id){
    await $('main[data-view="'+id+'"]').waitFor({state:'visible'});
    assert.match(await $('body').innerText(),/合成演练/);
    if(!out.views.includes(id))out.views.push(id);
    await check();
  }
  async function snap(label){
    if(!shots)return;
    await page.evaluate(()=>window.scrollTo(0,0));
    await page.screenshot({path:path.join(shots,width+'-'+label+'.png'),timeout:24000,animations:'disabled'});
  }
  async function go(id){
    last='nav '+id;
    if(await $('#menu').isVisible() && await $('#menu').getAttribute('aria-expanded')==='false')await $('#menu').click();
    await $('#nav a[href="#'+id+'"]').click();
    await show(id);
    out.navigation++;
  }
  async function hit(id,code){
    last=id;
    const b=$('button[data-action="'+id+'"]');
    await b.click();
    const got=await $('#feedback').getAttribute('data-code');
    const notice=compact(await $('#feedback').innerText());
    if(code)assert.equal(got,code,id+' '+notice);
    if(id!=='reset')assert(notice.length>0,id+' missing feedback');
    out.actions.push([id,got]);
    await check();
    return notice;
  }
  const note=t=>out.observations.push(t);
  try {
    await page.goto(urls[0]);
    await show('overview');
    await snap('overview');
    await go('data');
    for(let i=1;i<=6;i++){
      await hit('data.next');
      await has(new RegExp(i+'\\s*/\\s*6'));
    }
    await has('异局训练');
    for(let i=0;i<5;i++)await hit('data.back');
    await has('18/obj1@1','A (18,23) ×2','B (44,31) ×1','暂停无声','9000 ms · 序 2');
    await hit('data.late','late_delivery');
    await hit('data.wrong','wrong_generation');
    await has('18/obj1@1');
    await hit('data.back');
    await has(/0\s*\/\s*6/,'比赛中心');
    note('六层往返，镜头与对象保留。同刻迟达、对象换代拒绝');
    await hit('data.next');
    await go('access');
    await hit('access.revoke');
    await hit('access.old','unavailable');
    await go('data');
    await has('404 unavailable');
    assert.doesNotMatch(await read(),/obj1|18,23|44,31/);
    await go('access');
    await hit('access.u2');
    await go('data');
    await has('u2 可读','受限摘录');
    await go('access');
    await hit('access.renew');
    await has('gr1@2');
    await hit('access.old','unavailable');
    assert.match(await hit('access.source'),/双方均拒/);
    await go('data');
    await has('404 unavailable');
    note('撤原代清场，独立路径可读，重签不救旧键，禁源双拒');
    await hit('reset');
    await show('overview');
    await go('jobs');
    for(const k of ['enqueue','yield','pause','checkpoint'])await hit('jobs.'+k);
    await has('A1 · D1 · 空闲 · I1');
    await hit('jobs.resume');
    await has('A1 · D1 · B1 · I1','B1 第 2 代');
    note('四槽让位与排空，B1 第 2 代恢复');
    await go('models');
    await hit('models.send');
    await hit('models.timeout','timeout');
    await hit('models.send','no_resend');
    await hit('models.program');
    await has('已完成','费用待核','实发 1 次','可用 200 MU');
    await go('monitor');
    await has(/待核|超时|未决/);
    await go('overview');
    await has(/待核|超时|未决/);
    await snap('pending');
    await go('jobs');
    await hit('jobs.takeover');
    await hit('jobs.late','stale_lease');
    await has('选定 0 件');
    await hit('jobs.select');
    await go('models');
    for(const [id,spent,free,code] of [['settle',300,300],['dispute',300,200,'conflict'],['resolve',350,250]]){
      await hit('models.'+id,code);
      await hit('models.'+id,'replay');
      await has('选定 1 件','实结 '+spent+' MU','可用 '+free+' MU','实发 1 次');
      if(id==='dispute')await has('争议冻结');
    }
    await snap('models');
    await go('monitor');
    await has(/350|已裁定|裁定/);
    note('超时保持一次发送，独立程序完成。接管、选件、重复核账、争议及裁定后余 250 MU');
    await hit('reset');await go('models');
    await hit('models.send');await hit('models.timeout');
    await go('jobs');await hit('jobs.cancel');await hit('jobs.late','stale_lease');
    await go('models');await hit('models.settle');
    await has('选定 0 件','实结 300 MU','可用 300 MU');
    note('取消后迟交拒绝，仍结 300 MU');
    await go('capacity');
    for(const [profile,games,copies,backlog] of [['local',1,1,0],['100k',1e5,3,10],['1m',1e6,3,40],['multi',1e6,3,40],['10m',1e7,3,160]]){
      await field('profile').selectOption(profile);
      await hit('capacity.load');
      const price=Math.ceil(games*162.0625*copies/0.7/1024*20);
      await has('基准库 '+price+' MU',games+' 局',profile==='local'?'单件无突发':backlog+' 件');
      if(profile!=='local')await has('600 秒');
    }
    await field('service_s').fill('32');
    await go('monitor');
    await go('capacity');
    assert.equal(await field('service_s').inputValue(),'32');
    await has('160 件','600 秒');
    await hit('capacity.apply');
    await has('180 件','900 秒');
    await snap('capacity');
    await field('service_s').fill('0');
    await hit('capacity.apply','service_s');
    assert.equal(await field('service_s').getAttribute('aria-invalid'),'true');
    await has('180 件','900 秒');
    await field('service_s').fill('40');
    await hit('capacity.apply');
    await has('240 件','无法清回');
    await field('storage_mu_gib_month').fill('0');
    await hit('capacity.apply');
    await has('基准库 0 MU');
    note('五档基准库逐档重算。160/180/240 件，600/900/无法清回；保留草稿与最近一次合法值，零单价');
    await go('release');
    await hit('release.fail','missing_index');
    await has('[2,2,2,2]','每人 0 条');
    await go('monitor');
    await has(/索引|缺件/);
    await $('main [data-section="monitor.status"] a[href="#release"]').click();out.navigation++;
    await show('release');
    await hit('release.repair');
    await has('[2,2,2,2]','每人 0 条');
    await hit('release.publish');
    await has('[4,4,4,4]','每人 4 条','教学 2');
    await hit('recovery.start');await hit('recovery.check','deny_gap');
    await has('缺 41');
    await hit('recovery.repair');await has('待实读');
    await hit('recovery.block','missing_block');await hit('recovery.open','missing_block');
    await hit('recovery.restore');
    await hit('recovery.open');await has('热恢复已接流','u1 拒绝','u2');
    await hit('recovery.cold','expired');await has('冷恢复停流');
    await hit('recovery.renew');await has('追平 44','N37/gr-cold@1','冷恢复已接流');
    note('四槽2→2→4，每人 0→4 条。缺 41 或缺块停流，热恢复与冷端另授分开');
    await go('capacity');await field('service_s').fill('31');
    await page.reload();await show('capacity');
    assert.equal(await field('profile').inputValue(),'local');
    assert.equal(await field('service_s').inputValue(),'30');
    await go('models');await has('实发 0 次','选定 0 件');
    await go('monitor');await has('暂无待处置');
    await go('data');await has('u1 可读','18/obj1@1');
    await go('release');await has('[2,2,2,2]','尚未注障');
    note('刷新清草稿、账、撤权、发布和故障状态');
    assert.deepEqual([...seen].sort(),[...urls].sort());
    assert.deepEqual([...out.views].sort(),[...views].sort());
    console.log(width,out.views.length,'views',out.actions.length,'actions',out.navigation,'navigation');
  } catch(e) {
    console.error(width,last,await page.url(),(await read().catch(()=>'' )).slice(0,850));
    await snap('error').catch(()=>{});
    throw e;
  } finally {await ctx.close();}
}
(async()=>{
  const browser=await chromium.launch({channel:'chrome',headless:true});
  try {
    for(const width of [1440,390])await walk(browser,width);
    assert.deepEqual(source(),before);
    assert.deepEqual(errors,[]);
    const same={hashes:before,runs,errors};
    const env={browser:browser.version(),node:process.version,platform:process.platform};
    if(record)fs.writeFileSync(file,JSON.stringify({env,...same},null,2)+'\n');
    else {
      const {env:original,...expected}=JSON.parse(fs.readFileSync(file,'utf8'));
      assert.deepEqual(same,expected);
    }
    console.log('PASS offline',env,record?'recorded':'compared');
  } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
