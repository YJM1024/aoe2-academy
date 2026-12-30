import fs from 'node:fs'; import path from 'node:path'; import { spawn } from 'node:child_process';
const GUI='/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui'; const TMP=path.resolve('tmp','dbg'); fs.mkdirSync(TMP,{recursive:true});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const srv=spawn(process.execPath,['server.mjs','--port','0'],{cwd:GUI,stdio:['ignore','pipe','pipe']}); let log='',port=0; srv.stdout.on('data',d=>{log+=d;const m=/http:\/\/127\.0\.0\.1:(\d+)\//.exec(log); if(m&&!port)port=+m[1];}); while(!port)await sleep(100); const origin='http://127.0.0.1:'+port;
const prof=path.join(TMP,'p-'+Date.now()); const env={...process.env}; for(const k of Object.keys(env))if(/proxy/i.test(k))delete env[k]; env.NO_PROXY='*'; env.no_proxy='*';
const ch=spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',['--headless=new','--disable-gpu','--no-first-run','--window-size=1920,1080','--force-device-scale-factor=1','--remote-debugging-port=0','--user-data-dir='+prof,'about:blank'],{stdio:['ignore','ignore','pipe'],env}); ch.stderr.on('data',()=>{});
let dev=null; while(!dev){ await sleep(200); const f=path.join(prof,'DevToolsActivePort'); if(fs.existsSync(f)){const l=fs.readFileSync(f,'utf8').trim().split(/\n/); dev={port:+l[0],path:l[1]};}}
const ws=new WebSocket('ws://127.0.0.1:'+dev.port+dev.path); await new Promise(r=>ws.addEventListener('open',r,{once:true})); let id=1; const pend=new Map(); ws.addEventListener('message',e=>{const m=JSON.parse(e.data); if(m.id&&pend.has(m.id)){pend.get(m.id)(m.result||m.error); pend.delete(m.id);}});
let sessionId=null; const cdp=(method,params={})=>new Promise(res=>{const i=id++;pend.set(i,res);ws.send(JSON.stringify({id:i,method,params,...(sessionId?{sessionId}:{})}));});
const js=async(expression)=>{const r=await cdp('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true}); if(r.exceptionDetails) throw new Error(r.exceptionDetails.text+' '+(r.exceptionDetails.exception?.description||'')); return r.result?.value;};
const tid=(await cdp('Target.createTarget',{url:'about:blank'})).targetId; sessionId=(await cdp('Target.attachToTarget',{targetId:tid,flatten:true})).sessionId;
for(const d of ['Runtime','Page','Network']) await cdp(d+'.enable'); await cdp('Emulation.setDeviceMetricsOverride',{width:1920,height:1080,deviceScaleFactor:1,mobile:false});
await cdp('Page.navigate',{url:origin+'/'}); for(let i=0;i<200;i++){await sleep(300); const s=await js('window.__GAME_UI__&&window.__GAME_UI__.state.ready?JSON.stringify({ready:true,frame:window.__GAME_UI__.state.frame}):null'); if(s){console.log('ready',s);break;}}
await js(`window.__kd=[]; window.addEventListener('keydown', e=>window.__kd.push({key:e.key,code:e.code,target:e.target&&e.target.tagName,active:document.activeElement&&document.activeElement.tagName}), true); window.__uid=window.__GAME_UI__; 1`);
await js(`window.__GAME_UI__.api.seekFrame(10)`); await sleep(500);
console.log('active', await js(`JSON.stringify({active:document.activeElement&&document.activeElement.tagName,frame:window.__GAME_UI__.state.frame,vis:document.visibilityState,focus:document.hasFocus(),preset:window.__GAME_UI__.state.preset,debug:window.__GAME_UI__.state.debug})`));
await cdp('Page.bringToFront');
await cdp('Input.dispatchKeyEvent',{type:'rawKeyDown',key:'ArrowRight',code:'ArrowRight',windowsVirtualKeyCode:39,nativeVirtualKeyCode:124});
await cdp('Input.dispatchKeyEvent',{type:'keyUp',key:'ArrowRight',code:'ArrowRight',windowsVirtualKeyCode:39,nativeVirtualKeyCode:124});
await sleep(800);
console.log('after raw', await js(`JSON.stringify({kd:window.__kd,frame:window.__GAME_UI__.state.frame,dataFrame:window.__GAME_UI__.state.dataFrame})`));
await js(`window.dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowRight',code:'ArrowRight',bubbles:true}))`); await sleep(800);
console.log('after synthetic', await js(`JSON.stringify({kd:window.__kd,frame:window.__GAME_UI__.state.frame,dataFrame:window.__GAME_UI__.state.dataFrame})`));
await js(`document.body.dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowRight',code:'ArrowRight',bubbles:true}))`); await sleep(800);
console.log('after body synthetic', await js(`JSON.stringify({kd:window.__kd,frame:window.__GAME_UI__.state.frame,dataFrame:window.__GAME_UI__.state.dataFrame})`));
await cdp('Browser.close').catch(()=>{}); ch.kill(); srv.kill(); process.exit(0);
