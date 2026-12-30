import fs from 'node:fs'; import path from 'node:path'; import { spawn } from 'node:child_process'; import { fileURLToPath } from 'node:url'; import { startTransport } from './transport.mjs';
for (const k of ['http_proxy','HTTP_PROXY','https_proxy','HTTPS_PROXY','all_proxy','ALL_PROXY','NODE_USE_ENV_PROXY']) delete process.env[k]; process.env.NO_PROXY=process.env.no_proxy='127.0.0.1,localhost';
const WORK=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..'); const GUI=path.resolve(WORK,'..','..','..');
const sleep=(ms)=>new Promise(r=>setTimeout(r,ms));
let upLog=''; let up=0;
const server=spawn(process.execPath,['--max-old-space-size=320',path.join(GUI,'server.mjs'),'--port','0'],{cwd:GUI,stdio:['ignore','pipe','pipe']});
server.stdout.on('data',d=>{upLog+=d; const m=/http:\/\/127\.0\.0\.1:(\d+)\//.exec(upLog); if(m) up=Number(m[1]);}); server.stderr.on('data',d=>{upLog+=d;});
for(let i=0;i<200&&!up;i++) await sleep(150);
let proc=null, tr=null, ws=null;
try{
tr=await startTransport({GUI,upPort:up,app:path.join(WORK,'snap','app.js.orig'),snap:path.join(WORK,'snap')});
const prof=path.join(WORK,'tmp','prof2-'+Date.now()); fs.mkdirSync(prof,{recursive:true});
proc=spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',['--headless=new','--no-proxy-server','--disable-gpu','--remote-debugging-port=0','--window-size=1920,1080','--mute-audio','--no-first-run','--user-data-dir='+prof,'about:blank'],{stdio:['ignore','ignore','pipe']}); proc.stderr.on('data',()=>{});
const devFile=path.join(prof,'DevToolsActivePort'); let dev=null; for(let i=0;i<150&&!dev;i++){await sleep(200); if(fs.existsSync(devFile)){const l=fs.readFileSync(devFile,'utf8').trim().split(/\r?\n/); if(l.length>=2) dev={port:+l[0],path:l[1]};}}
ws=new WebSocket(`ws://127.0.0.1:${dev.port}${dev.path}`); await new Promise((r,j)=>{ws.addEventListener('open',r,{once:true}); ws.addEventListener('error',j,{once:true});});
let nid=0; const pend=new Map(); let evlog=[];
ws.addEventListener('message',ev=>{const m=JSON.parse(typeof ev.data==='string'?ev.data:Buffer.from(ev.data).toString()); if(m.id){const p=pend.get(m.id); pend.delete(m.id); if(!p)return; m.error?p.rej(new Error(m.error.message)):p.res(m.result);} else if(m.method==='Runtime.exceptionThrown'){evlog.push('EXC '+JSON.stringify(m.params.exceptionDetails).slice(0,400));} else if(m.method==='Runtime.consoleAPICalled'){evlog.push('CON '+m.params.type+' '+JSON.stringify(m.params.args).slice(0,300));} else if(m.method==='Log.entryAdded'){evlog.push('LOG '+JSON.stringify(m.params.entry).slice(0,300));} else if(m.method==='Network.loadingFailed'){evlog.push('FAIL '+m.params.errorText);} });
const send=(method,params={},sessionId)=>new Promise((res,rej)=>{const id=++nid; pend.set(id,{res,rej}); ws.send(JSON.stringify({id,method,params,...(sessionId?{sessionId}:{})}));});
const {targetId}=await send('Target.createTarget',{url:'about:blank'}); const {sessionId}=await send('Target.attachToTarget',{targetId,flatten:true});
await send('Runtime.enable',{},sessionId); await send('Network.enable',{},sessionId); await send('Page.enable',{},sessionId); await send('Log.enable',{},sessionId);
await send('Page.addScriptToEvaluateOnNewDocument',{source:"window.__errs=[]; window.addEventListener('error',e=>window.__errs.push(String(e.message||e.error&&e.error.stack||'').slice(0,500)+' @'+(e.filename||'')+':'+e.lineno)); window.addEventListener('unhandledrejection',e=>window.__errs.push('REJ '+String(e.reason&&e.reason.stack||e.reason).slice(0,500)));"},sessionId);
await send('Emulation.setDeviceMetricsOverride',{width:1920,height:1080,deviceScaleFactor:1,mobile:false},sessionId);
await send('Page.navigate',{url:tr.origin+'/'},sessionId);
const evf=async(e)=>{const r=await Promise.race([send('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true},sessionId), sleep(15000).then(()=>({timeout:true}))]); return r.timeout?'EVAL-TIMEOUT':(r.result?.value ?? r);};
for(let i=0;i<16;i++){await sleep(5000); const s=await evf(`({ui:!!window.__GAME_UI__, errs:window.__errs, rs:document.readyState, scripts:[...document.scripts].map(s=>s.src.split('/').pop()), pend: performance.getEntriesByType('resource').filter(r=>r.responseEnd===0).map(r=>r.name.replace(/^https?:\\/\\/[^/]+/,'')), done: performance.getEntriesByType('resource').length})`); console.log('t'+((i+1)*5), JSON.stringify(s).slice(0,900)); if(s && s.ui) break;}
console.log('EVLOG', evlog.slice(0,30).join('\n'));
console.log('UPSTREAM', upLog.slice(-800));
console.log('STATS', JSON.stringify({hits:tr.transport.staticHits, api: tr.transport.apiForwarded, errs: tr.transport.apiErrors, apiGz: tr.transport.apiGz, apiSent: tr.transport.apiSentBytes}));
}catch(e){console.log('ERR', String(e&&e.stack||e));}
try{ws?.close();}catch(_){}
try{proc?.kill('SIGKILL');}catch(_){}
try{server?.kill('SIGKILL');}catch(_){}
try{tr?.close();}catch(_){}
process.exit(0);
