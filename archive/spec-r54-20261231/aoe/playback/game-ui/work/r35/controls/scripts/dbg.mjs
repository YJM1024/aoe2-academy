import fs from 'node:fs'; import path from 'node:path'; import { spawn } from 'node:child_process'; import { fileURLToPath } from 'node:url'; import { startTransport } from './transport.mjs';
for (const k of ['http_proxy','HTTP_PROXY','https_proxy','HTTPS_PROXY','all_proxy','ALL_PROXY','NODE_USE_ENV_PROXY']) delete process.env[k];
process.env.NO_PROXY = process.env.no_proxy = '127.0.0.1,localhost';
const WORK = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const GUI = path.resolve(WORK, '..','..','..');
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
let log=''; const server = spawn(process.execPath, ['--max-old-space-size=512', path.join(GUI,'server.mjs'), '--port','0'], { cwd: GUI, stdio:['ignore','pipe','pipe'] });
let up=0; server.stdout.on('data',d=>{log+=d; const m=/http:\/\/127\.0\.0\.1:(\d+)\//.exec(log); if(m&&!up) up=+m[1];}); server.stderr.on('data',d=>log+=d);
for(let i=0;i<50&&!up;i++) await sleep(200);
console.log('up',up);
const tr = await startTransport({ GUI, upPort: up, app: path.join(WORK,'snap','app.js.orig'), snap: path.join(WORK,'snap') });
console.log('origin', tr.origin);
const prof = path.join(WORK,'tmp','chrome','dbg-'+Date.now()); fs.mkdirSync(prof,{recursive:true});
const env = {...process.env}; for (const k of Object.keys(env)) if(/proxy/i.test(k)) delete env[k];
const proc = spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new','--no-proxy-server','--disable-gpu','--no-first-run','--hide-scrollbars','--mute-audio','--autoplay-policy=no-user-gesture-required','--remote-debugging-port=0','--window-size=1920,1080','--force-device-scale-factor=1','--user-data-dir='+prof,'about:blank'], {stdio:['ignore','ignore','pipe'], env});
proc.stderr.on('data',()=>{});
let dev=null; const df=path.join(prof,'DevToolsActivePort');
for(let i=0;i<100&&!dev;i++){ await sleep(200); if(fs.existsSync(df)){ const l=fs.readFileSync(df,'utf8').trim().split(/\r?\n/); if(l.length>=2) dev={port:+l[0],path:l[1]}; } }
console.log('dev', dev && dev.port);
const ws = new WebSocket(`ws://127.0.0.1:${dev.port}${dev.path}`); await new Promise(r=>ws.addEventListener('open',r,{once:true}));
let nid=0; const pend=new Map(); const evs=[];
ws.addEventListener('message', ev=>{ const m=JSON.parse(ev.data); if(m.id){ const p=pend.get(m.id); pend.delete(m.id); m.error?p.rej(new Error(m.error.message)):p.res(m.result); } else { if(['Runtime.exceptionThrown','Runtime.consoleAPICalled','Log.entryAdded','Network.loadingFailed'].includes(m.method)) evs.push(JSON.stringify(m).slice(0,500)); } });
const send=(method,params={},sessionId)=>new Promise((res,rej)=>{ const id=++nid; pend.set(id,{res,rej}); ws.send(JSON.stringify({id,method,params,...(sessionId?{sessionId}:{})})); });
const {targetId}=await send('Target.createTarget',{url:'about:blank'});
const {sessionId}=await send('Target.attachToTarget',{targetId,flatten:true});
const ts=(m,p)=>send(m,p,sessionId);
await ts('Runtime.enable'); await ts('Page.enable'); await ts('Network.enable'); await ts('Log.enable');
await ts('Emulation.setDeviceMetricsOverride',{width:1920,height:1080,deviceScaleFactor:1,mobile:false});
await ts('Page.navigate',{url: tr.origin + '/'});
for(let i=0;i<30;i++){ await sleep(1000); const r=await ts('Runtime.evaluate',{expression:'JSON.stringify({u:typeof window.__GAME_UI__, s:window.__GAME_UI__&&window.__GAME_UI__.api?window.__GAME_UI__.api.getState():null, err:window.__lastErr||null, ready:document.readyState})',returnByValue:true}); console.log(i, (r.result.value||'').slice(0,300)); if(evs.length){ console.log(evs.slice(0,6).join('\n')); evs.length=0; } }
console.log(evs.slice(0,10).join('\n'));
try{ await send('Browser.close'); }catch(_){}
proc.kill('SIGKILL'); server.kill('SIGKILL'); tr.close();
