import fs from 'node:fs'; import path from 'node:path'; import { spawn } from 'node:child_process';
const GUI='/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui'; const TMP=path.resolve('tmp','dbg-play'); fs.mkdirSync(TMP,{recursive:true});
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


await cdp('Page.navigate',{url:origin+'/'}); for(let i=0;i<300;i++){await sleep(300); const s=await js('window.__GAME_UI__&&window.__GAME_UI__.api.getState().ready?1:0'); if(s){break;}}
await sleep(800); await js('window.__GAME_UI__.api.waitAssets(20000)'); await sleep(400);
const envq=async()=>await js(`JSON.stringify({vis:document.visibilityState, focus:document.hasFocus(), hidden:document.hidden})`);
const rafTest=async()=>await js(`new Promise(r=>{const t=performance.now(); let done=false; requestAnimationFrame(()=>{done=true; r('raf fired after '+(performance.now()-t).toFixed(1)+'ms')}); setTimeout(()=>{ if(!done) r('NO raf in 1200ms') },1200);})`);
console.log('env before', await envq()); console.log('raf before', await rafTest());
await cdp('Page.bringToFront'); await sleep(300);
console.log('env after bringToFront', await envq()); console.log('raf after bringToFront', await rafTest());
await js('window.__GAME_UI__.api.seekFrame(1254); 1'); await sleep(400);
await js('window.__GAME_UI__.api.play(); 1');
const s1=JSON.parse(await js('JSON.stringify(window.__GAME_UI__.api.getState())'));
await sleep(1500);
const s2=JSON.parse(await js('JSON.stringify(window.__GAME_UI__.api.getState())'));
const m2=JSON.parse(await js('JSON.stringify(window.__GAME_UI__.api.getMusicState())'));
console.log('AFTER play: frame', s1.frame, '->', s2.frame, 'time', s1.timeMs, '->', s2.timeMs, 'playing', s2.playing, 'music', JSON.stringify({track:m2.currentTrack, cur:m2.currentTime, target:m2.targetFileS, world:m2.worldMs, paused:m2.paused, ready:m2.readyState, err:m2.error}));
await js('window.__GAME_UI__.api.pause(); 1');
await cdp('Browser.close').catch(()=>{}); ch.kill(); srv.kill(); process.exit(0);
