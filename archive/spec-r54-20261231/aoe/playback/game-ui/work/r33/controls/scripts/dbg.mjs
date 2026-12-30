import fs from 'node:fs'; import path from 'node:path'; import { spawn } from 'node:child_process'; import { fileURLToPath } from 'node:url'; import { startTransport } from './transport.mjs';
for (const k of ['http_proxy','HTTP_PROXY','https_proxy','HTTPS_PROXY','all_proxy','ALL_PROXY','NODE_USE_ENV_PROXY']) delete process.env[k]; process.env.NO_PROXY=process.env.no_proxy='127.0.0.1,localhost';
const WORK=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..'); const GUI=path.resolve(WORK,'..','..','..');
const sleep=(ms)=>new Promise(r=>setTimeout(r,ms));
let log='';
const server=spawn(process.execPath,['--max-old-space-size=320',path.join(GUI,'server.mjs'),'--port','0'],{cwd:GUI,stdio:['ignore','pipe','pipe']});
server.stdout.on('data',d=>{log+=d;}); server.stderr.on('data',d=>{log+=d;});
let up=0; for(let i=0;i<100&&!up;i++){await sleep(150); const m=/http:\/\/127\.0\.0\.1:(\d+)\//.exec(log); if(m) up=Number(m[1]);}
console.log('up',up, log.slice(0,300));
const tr=await startTransport({GUI,upPort:up,app:path.join(WORK,'snap','app.js.orig'),snap:path.join(WORK,'snap')});
const prof=path.join(WORK,'tmp','dbgprof'); fs.mkdirSync(prof,{recursive:true});
const proc=spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',['--headless=new','--no-proxy-server','--disable-gpu','--remote-debugging-port=0','--window-size=1920,1080','--mute-audio','--user-data-dir='+prof,'about:blank'],{stdio:['ignore','ignore','pipe']});
const devFile=path.join(prof,'DevToolsActivePort'); let dev=null; for(let i=0;i<100&&!dev;i++){await sleep(200); if(fs.existsSync(devFile)){const l=fs.readFileSync(devFile,'utf8').trim().split(/\r?\n/); if(l.length>=2) dev={port:+l[0],path:l[1]};}}
console.log('dev',JSON.stringify(dev));
const ws=new WebSocket(`ws://127.0.0.1:${dev.port}${dev.path}`); await new Promise(r=>ws.addEventListener('open',r,{once:true}));
let nid=0; const pend=new Map();
ws.addEventListener('message',ev=>{const m=JSON.parse(ev.data); if(m.id){const p=pend.get(m.id); pend.delete(m.id); m.error?p.rej(new Error(m.error.message)):p.res(m.result);} else if(m.method==='Runtime.consoleAPICalled'||m.method==='Runtime.exceptionThrown'||m.method==='Network.loadingFailed'){console.log('EV',m.method,JSON.stringify(m.params).slice(0,300));}});
const send=(method,params={},sessionId)=>new Promise((res,rej)=>{const id=++nid; pend.set(id,{res,rej}); ws.send(JSON.stringify({id,method,params,...(sessionId?{sessionId}:{})}));});
const {targetId}=await send('Target.createTarget',{url:'about:blank'}); const {sessionId}=await send('Target.attachToTarget',{targetId,flatten:true});
await send('Runtime.enable',{},sessionId); await send('Network.enable',{},sessionId); await send('Page.enable',{},sessionId);
ws.addEventListener('message',ev=>{const m=JSON.parse(ev.data); if(m.method==='Network.requestWillBeSent'){console.log('REQ',m.params.request.url.slice(-60));} if(m.method==='Network.responseReceived'){console.log('RESP',m.params.response.status,m.params.response.url.slice(-50));}});
await send('Page.navigate',{url:tr.origin+'/'},sessionId);
for(let i=0;i<9;i++){await sleep(10000); const evf=async(e)=>{const r=await send('Runtime.evaluate',{expression:e,returnByValue:true},sessionId); return r.result?.value ?? r;}; fs.appendFileSync(path.join(WORK,'tmp','dbg.log'), 't '+(i+1)*10+' '+JSON.stringify(await evf('({ui: !!window.__GAME_UI__, boot: window.__GAME_UI__ ? window.__GAME_UI__.state.booting : null, ready: window.__GAME_UI__ ? window.__GAME_UI__.api.getState().ready : null, txt: (document.querySelector(".boot, #boot")||document.body).innerText.slice(0,40)})'))+'\n'); }
const ev=async(e)=>{const r=await send('Runtime.evaluate',{expression:e,returnByValue:true},sessionId); return r.result?.value ?? r;};
fs.appendFileSync(path.join(WORK,'tmp','dbg.log'),'final '+JSON.stringify(await ev('window.__GAME_UI__ ? (()=>{const s=window.__GAME_UI__.api.getState(); return {ready:s.ready, errors:s.errors, rows:s.rows, frame:s.frame, booting: window.__GAME_UI__.state.booting};})() : {noUi:true, title:document.title, err: window.__err || null, body: document.body.innerText.slice(0,200)}')));
fs.appendFileSync(path.join(WORK,'tmp','dbg.log'),'\nnet '+JSON.stringify({miss:tr.transport.staticMisses?.slice(0,5), hits:tr.transport.staticHits, api: tr.transport.apiForwarded, errs: tr.transport.apiErrors?.slice(0,3)})+'\n');
try{await send('Browser.close');}catch(_){} try{ws.close();}catch(_){}; try{proc.kill('SIGKILL');}catch(_){}; try{server.kill('SIGKILL');}catch(_){}; try{tr.close();}catch(_){}
