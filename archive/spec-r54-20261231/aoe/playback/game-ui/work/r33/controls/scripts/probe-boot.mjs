import fs from 'node:fs'; import path from 'node:path'; import { spawn } from 'node:child_process'; import { fileURLToPath } from 'node:url'; import { startTransport } from './transport.mjs';
for (const k of ['http_proxy','HTTP_PROXY','https_proxy','HTTPS_PROXY','all_proxy','ALL_PROXY','NODE_USE_ENV_PROXY']) delete process.env[k]; process.env.NO_PROXY=process.env.no_proxy='127.0.0.1,localhost';
const WORK=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..'); const GUI=path.resolve(WORK,'..','..','..');
const sleep=(ms)=>new Promise(r=>setTimeout(r,ms));
const LOG=path.join(WORK,'tmp','boot.log'); fs.writeFileSync(LOG,'start '+new Date().toISOString()+'\n');
const log=(...a)=>fs.appendFileSync(LOG, a.join(' ')+'\n');
let upLog=''; let up=0;
let server=spawn(process.execPath,['--max-old-space-size=320',path.join(GUI,'server.mjs'),'--port','0'],{cwd:GUI,stdio:['ignore','pipe','pipe']});
server.stdout.on('data',d=>{upLog+=d; const m=/http:\/\/127\.0\.0\.1:(\d+)\//.exec(upLog); if(m) up=Number(m[1]);}); server.stderr.on('data',d=>{upLog+=d;});
for(let i=0;i<200&&!up;i++) await sleep(150);
log('up',up);
let proc=null, tr=null, ws=null;
try{
tr=await startTransport({GUI,upPort:up,app:path.join(WORK,'snap','app.js.orig'),snap:path.join(WORK,'snap')});
const prof=path.join(WORK,'tmp','profboot-'+Date.now()); fs.mkdirSync(prof,{recursive:true});
proc=spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',['--headless=new','--no-proxy-server','--disable-gpu','--disable-renderer-backgrounding','--disable-backgrounding-occluded-windows','--disable-background-timer-throttling','--remote-debugging-port=0','--window-size=1920,1080','--mute-audio','--no-first-run','--user-data-dir='+prof,'about:blank'],{stdio:['ignore','ignore','pipe']});
proc.stderr.on('data',()=>{});
const devFile=path.join(prof,'DevToolsActivePort'); let dev=null; for(let i=0;i<150&&!dev;i++){await sleep(200); if(fs.existsSync(devFile)){const l=fs.readFileSync(devFile,'utf8').trim().split(/\r?\n/); if(l.length>=2) dev={port:+l[0],path:l[1]};}}
log('dev',JSON.stringify(dev));
ws=new WebSocket(`ws://127.0.0.1:${dev.port}${dev.path}`); await new Promise((r,j)=>{ws.addEventListener('open',r,{once:true}); ws.addEventListener('error',j,{once:true});});
let nid=0; const pend=new Map(); const reqs={}; const done=new Set();
ws.addEventListener('message',ev=>{const m=JSON.parse(typeof ev.data==='string'?ev.data:Buffer.from(ev.data).toString()); if(m.id){const p=pend.get(m.id); pend.delete(m.id); if(!p)return; m.error?p.rej(new Error(m.error.message)):p.res(m.result);} else if(m.method==='Runtime.exceptionThrown'){log('EXC',JSON.stringify(m.params).slice(0,300));} else if(m.method==='Runtime.consoleAPICalled'&&m.params.type==='error'){log('CONSOLE',JSON.stringify(m.params.args).slice(0,300));} else if(m.method==='Network.loadingFailed'){log('FAIL',m.params.requestId,m.params.errorText);} else if(m.method==='Network.requestWillBeSent'){reqs[m.params.requestId]=[Date.now(),m.params.request.url.replace(/^http:\/\/[^/]+/,'')];} else if(m.method==='Network.responseReceived'){done.add(m.params.requestId); const r=reqs[m.params.requestId]; if(r) log('RESP', m.params.response.status, ((Date.now()-r[0])/1000).toFixed(1)+'s', r[1]);}  });
const send=(method,params={},sessionId)=>new Promise((res,rej)=>{const id=++nid; pend.set(id,{res,rej}); ws.send(JSON.stringify({id,method,params,...(sessionId?{sessionId}:{})}));});
const {targetId}=await send('Target.createTarget',{url:'about:blank'}); const {sessionId}=await send('Target.attachToTarget',{targetId,flatten:true});
await send('Runtime.enable',{},sessionId); await send('Network.enable',{},sessionId); await send('Page.enable',{},sessionId);
await send('Emulation.setDeviceMetricsOverride',{width:1920,height:1080,deviceScaleFactor:1,mobile:false},sessionId);
await send('Page.navigate',{url:tr.origin+'/'},sessionId);
log('navigated',new Date().toISOString());
const evf=async(e)=>{const r=await Promise.race([send('Runtime.evaluate',{expression:e,returnByValue:true},sessionId), sleep(20000).then(()=>({timeout:true}))]); return r.timeout?'EVAL-TIMEOUT':(r.result?.value ?? r);};
for(let i=0;i<28;i++){await sleep(5000); const s=await evf('({ui: !!window.__GAME_UI__, boot: window.__GAME_UI__ ? window.__GAME_UI__.state.booting : null, ready: window.__GAME_UI__ ? window.__GAME_UI__.api.getState().ready : null, txt: document.body.innerText.slice(0,50)})'); log('t'+((i+1)*5), JSON.stringify(s).slice(0,120), 'pending='+JSON.stringify(Object.entries(reqs).filter(([k])=>!done.has(k)).map(([k,v])=>v[1]+'@'+Math.round((Date.now()-v[0])/1000)))); if(s && s.ready) break;}
log('stats', JSON.stringify({hits:tr.transport.staticHits, api: tr.transport.apiForwarded, miss: tr.transport.staticMisses.slice(0,8), errs: tr.transport.apiErrors.slice(0,4), fch: tr.transport.frameCacheHits}));
}catch(e){log('ERR', String(e&&e.stack||e));}
try{ws?.close();}catch(_){}
try{proc?.kill('SIGKILL');}catch(_){}
try{server?.kill('SIGKILL');}catch(_){}
try{tr?.close();}catch(_){}
log('done');
process.exit(0);
