'use strict';
// 009 13C1. 只读本地交互，数据取自可见页面或辅助语义，不接服务。
const {chromium}=require('playwright'), assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const {pathToFileURL}=require('node:url');
const hash=x=>require('node:crypto').createHash('sha256').update(x).digest('hex');
const html=fs.realpathSync(process.argv[2]), role=process.argv[3], widths=process.argv.slice(4).map(Number);
assert.match(role,/^[a-z]+$/);
const testFile=path.join(__dirname,role+'.cjs');
assert.notEqual(testFile,__filename);
const test=require(testFile);
const url=pathToFileURL(html).href, version=hash(fs.readFileSync(html)), suite=hash(fs.readFileSync(testFile));
const prefix=path.join(os.tmpdir(),'aoe13-'+role+'-'+process.pid);
const lines=[];
async function run(browser,width){
 const height=({1440:900,1024:768,768:1024,390:844,320:640,844:390})[width]||820;
 const ctx=await browser.newContext({offline:true,serviceWorkers:'block',locale:'zh-CN',viewport:{width,height},hasTouch:role==='screen',deviceScaleFactor:1});
 const errors=[],files=new Set();
 ctx.on('page',pg=>{
   pg.setDefaultTimeout(10000);
   pg.setDefaultNavigationTimeout(24000);
   pg.on('pageerror',e=>errors.push(e.message));
   pg.on('console',msg=>{if(msg.type()==='error')errors.push(msg.text().slice(0,180))});
 });
 ctx.on('request',r=>{
   let u=r.url().split('#')[0];
   if(/^data:/.test(u))return;
   if(u!==url)errors.push('禁止外部请求 '+u.slice(0,160));
   files.add(u)
 });
 const p=await ctx.newPage();
 const fresh=async (hash='')=>{
   if(hash)assert.match(hash,/^#?(?:[MWKB]|M0[1-7]|W0[1-4]|K0[1-5]|B0[1-4])$/);
   await p.goto('about:blank');
   await p.goto(url+(hash?'#'+hash.replace(/^#/,''):''));
   await p.locator('#main').waitFor({state:'visible'});
 };
 const button=name=>p.getByRole('button',{name,exact:true});
 const act=name=>p.locator('[data-a="'+name+'"]');
 const info={role,width,height,version,suite,browser:browser.version(),offline:true};
 let count=0;
 async function note(id,label,meta){
   assert.match(id,/^AC\d{3}$/);
   assert(label&&typeof label==='string');
   const state=await p.evaluate(()=>{
     const focus=document.activeElement;
     const target=focus?.getAttribute('aria-label')||focus?.textContent||'';
     const h=document.querySelector('dialog[open] h2')||document.querySelector('main h1')||document.querySelector('main h2');
     return {viewport:[innerWidth,innerHeight],route:location.hash,heading:h?.innerText?.trim().slice(0,90),
       focus:[focus?.tagName,focus?.id,focus?.dataset?.a,focus?.tagName==='BODY'?'':target.trim().slice(0,46)]}
   });
   lines.push({id,label,...state,...meta});
 }
 const mark=(id,label,actual)=>note(id,label,{actual,kind:'mark'});
 const check=async(id,label,actual,expected)=>{
   assert.notStrictEqual(expected,undefined,id+' 缺少预期 '+label);
   assert.deepStrictEqual(actual,expected,id+' '+label+' '+JSON.stringify(actual)?.slice(0,210)+' ≠ '+JSON.stringify(expected)?.slice(0,210));
   count++;await note(id,label,{kind:'check',actual,expected});
 };
 const start=lines.length;
 try{
   await fresh();
   await test({p,fresh,check,mark,width,height,assert,button,act});
   assert.equal(hash(fs.readFileSync(html)),version,'检查中 HTML 漂移');
   assert.equal(hash(fs.readFileSync(testFile)),suite,'检查中脚本漂移');
   assert.deepStrictEqual(errors,[]);assert.deepStrictEqual([...files],[url]);
   assert(count>0,'无有效断言');
   const out=prefix+'-'+width+'.json';
   const results=lines.slice(start);
   fs.writeFileSync(out,JSON.stringify({...info,count,files:files.size,errors,results})+'\n');
   console.log('OK',role,width,version,count,[...new Set(results.filter(x=>x.kind==='check').map(x=>x.id))].join(','),out);
 }catch(e){
   console.error('失败',role,width,version,p.url(),errors.slice(-3),JSON.stringify(lines.at(-1))?.slice(0,300));
   try{await p.screenshot({path:prefix+'-fail.png',timeout:3500});console.error(prefix+'-fail.png')}catch{}
   throw e
 }finally{await ctx.close()}
}
(async()=>{
 assert(widths.length&&widths.every(t=>Number.isInteger(t)&&t>=320&&t<=3000));
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--disable-background-networking','--disable-component-update','--no-first-run']});
 try{for(const w of widths)await run(browser,w)}finally{await browser.close()}
})().catch(e=>{console.error(e.stack||e);process.exitCode=1});
