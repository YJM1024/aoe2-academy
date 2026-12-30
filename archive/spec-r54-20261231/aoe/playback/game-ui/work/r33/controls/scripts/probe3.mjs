import fs from 'node:fs'; import path from 'node:path'; import { spawn } from 'node:child_process'; import { fileURLToPath } from 'node:url'; import { startTransport } from './transport.mjs';
for (const k of ['http_proxy','HTTP_PROXY','https_proxy','HTTPS_PROXY','all_proxy','ALL_PROXY','NODE_USE_ENV_PROXY']) delete process.env[k]; process.env.NO_PROXY=process.env.no_proxy='127.0.0.1,localhost';
const WORK=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..'); const GUI=path.resolve(WORK,'..','..','..');
const sleep=(ms)=>new Promise(r=>setTimeout(r,ms));
let up=0,upLog='';
const server=spawn(process.execPath,['--max-old-space-size=320',path.join(GUI,'server.mjs'),'--port','0'],{cwd:GUI,stdio:['ignore','pipe','pipe']});
server.stdout.on('data',d=>{upLog+=d; const m=/http:\/\/127\.0\.0\.1:(\d+)\//.exec(upLog); if(m) up=Number(m[1]);}); server.stderr.on('data',d=>{upLog+=d;});
for(let i=0;i<200&&!up;i++) await sleep(150);
let proc=null,tr=null,ws=null;
try{
 tr=await startTransport({GUI,upPort:up,app:path.join(WORK,'snap','app.js'),snap:path.join(WORK,'snap')});
 const prof=path.join(WORK,'tmp','prof3-'+Date.now()); fs.mkdirSync(prof,{recursive:true});
 proc=spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',['--headless=new','--no-proxy-server','--disable-gpu','--remote-debugging-port=0','--window-size=1920,1080','--mute-audio','--no-first-run','--user-data-dir='+prof,'about:blank'],{stdio:['ignore','ignore','pipe']}); proc.stderr.on('data',()=>{});
 const devFile=path.join(prof,'DevToolsActivePort'); let dev=null; for(let i=0;i<150&&!dev;i++){await sleep(200); if(fs.existsSync(devFile)){const l=fs.readFileSync(devFile,'utf8').trim().split(/\r?\n/); if(l.length>=2) dev={port:+l[0],path:l[1]};}}
 ws=new WebSocket(`ws://127.0.0.1:${dev.port}${dev.path}`); await new Promise((r,j)=>{ws.addEventListener('open',r,{once:true}); ws.addEventListener('error',j,{once:true});});
 let nid=0; const pend=new Map();
 ws.addEventListener('message',ev=>{const m=JSON.parse(typeof ev.data==='string'?ev.data:Buffer.from(ev.data).toString()); if(m.id){const p=pend.get(m.id); pend.delete(m.id); if(!p)return; m.error?p.rej(new Error(m.error.message)):p.res(m.result);}});
 const send=(method,params={},sessionId)=>new Promise((res,rej)=>{const id=++nid; const t=setTimeout(()=>{pend.delete(id); rej(new Error('timeout '+method));},180000); pend.set(id,{res:(v)=>{clearTimeout(t);res(v);},rej:(e)=>{clearTimeout(t);rej(e);}}); ws.send(JSON.stringify({id,method,params,...(sessionId?{sessionId}:{})}));});
 const {targetId}=await send('Target.createTarget',{url:'about:blank'}); const {sessionId}=await send('Target.attachToTarget',{targetId,flatten:true});
 await send('Runtime.enable',{},sessionId); await send('Page.enable',{},sessionId); await send('Network.enable',{},sessionId);
 await send('Emulation.setDeviceMetricsOverride',{width:1920,height:1080,deviceScaleFactor:1,mobile:false},sessionId);
 await send('Page.navigate',{url:tr.origin+'/?ctl=1'},sessionId);
 const ev=async(e)=>{const r=await send('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true},sessionId); if(r.exceptionDetails) throw new Error(JSON.stringify(r.exceptionDetails).slice(0,400)); return r.result?.value;};
 const t0=Date.now(); for(;;){await sleep(1000); let s; try{ s=await ev('!!window.__GAME_UI__ && window.__GAME_UI__.api.getState().ready'); }catch(_){} if(s) break; if(Date.now()-t0>150000) throw new Error('not ready');}
 console.log('booted in', ((Date.now()-t0)/1000).toFixed(1)+'s');
 await ev('window.__GAME_UI__.api.seekFrame(5745)'); await sleep(500); await ev('window.__GAME_UI__.api.waitAssets(15000)');
 const rows=await ev('window.__GAME_UI__.state.rows.map(r=>({i:r.i,m:r.m,o:r.o,hp:r.hp,mh:r.mh}))');
 const pick=rows.find(r=>r.m===109);
 await ev(`window.__GAME_UI__.api.selectEntity(${pick.i})`); await sleep(600);
 const info=await ev(`(()=>{const cv=document.querySelector('#hudtext'); const ctx=cv.getContext('2d'); const d=ctx.getImageData(263,908,650,172).data; let n=0; for(let i=3;i<d.length;i+=4) if(d[i]>0) n++;
   const sel=document.getElementById('selection'); const rt=document.getElementById('record-table'); const sb=document.getElementById('sel-bg');
   const r=cv.getBoundingClientRect();
   return {nonEmpty:n, canvasRect:{x:r.x,y:r.y,w:r.width,h:r.height}, z:getComputedStyle(cv).zIndex, selHidden:sel.hidden, rtHidden:rt.hidden, sbgHidden:sb.hidden, font: !!window.__GAME_UI__.state.font, url:(cv.toDataURL('image/png').length)};})()`);
 console.log('info', JSON.stringify(info));
 const dataUrl=await ev(`document.querySelector('#hudtext').toDataURL('image/png')`);
 fs.writeFileSync(path.join(WORK,'tmp','hudtext-canvas.png'), Buffer.from(dataUrl.split(',')[1],'base64'));
 const s1=await send('Page.captureScreenshot',{format:'png'},sessionId); fs.writeFileSync(path.join(WORK,'tmp','shot1.png'), Buffer.from(s1.data,'base64'));
 await send('Page.bringToFront',{},sessionId); await sleep(1000);
 const s2=await send('Page.captureScreenshot',{format:'png', fromSurface:true, captureBeyondViewport:false},sessionId); fs.writeFileSync(path.join(WORK,'tmp','shot2.png'), Buffer.from(s2.data,'base64'));
 await ev('window.__GAME_UI__.api.requestRender && window.__GAME_UI__.api.requestRender()'); await sleep(800);
 const s3=await send('Page.captureScreenshot',{format:'png'},sessionId); fs.writeFileSync(path.join(WORK,'tmp','shot3.png'), Buffer.from(s3.data,'base64'));
 const info2=await ev(`(()=>{const cv=document.querySelector('#hudtext'); const ctx=cv.getContext('2d'); const d=ctx.getImageData(263,908,650,172).data; let n=0; for(let i=3;i<d.length;i+=4) if(d[i]>0) n++; return {nonEmpty:n};})()`);
 console.log('after shots', JSON.stringify(info2));
}catch(e){console.log('ERR', String(e&&e.stack||e));}
try{ws?.close();}catch(_){}
try{proc?.kill('SIGKILL');}catch(_){}
try{server?.kill('SIGKILL');}catch(_){}
try{tr?.close();}catch(_){}
process.exit(0);
