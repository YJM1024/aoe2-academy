import fs from 'node:fs'; import path from 'node:path'; import { spawn } from 'node:child_process';
const GUI='/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui'; const TMP=path.resolve('tmp','music-b'); fs.mkdirSync(TMP,{recursive:true});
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
await cdp('Input.dispatchKeyEvent', { type: 'keyDown', key: 'Shift', code: 'ShiftLeft', windowsVirtualKeyCode: 16, nativeVirtualKeyCode: 16 });
await cdp('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Shift', code: 'ShiftLeft', windowsVirtualKeyCode: 16, nativeVirtualKeyCode: 16 });
await sleep(200);
const tl = await js('window.__GAME_UI__.api.getTimeline()');
const fB = tl.findIndex((v,i)=> v < 62884.5 && i+1<tl.length && tl[i+1] >= 62884.5);
console.log('fB', fB, 'tl[fB]', tl[fB], 'tl[fB+1]', tl[fB+1]);
await js(`window.__GAME_UI__.api.seekFrame(${fB}); 1`); await sleep(400);
const ma = await js('window.__GAME_UI__.api.getMusicState()');
console.log('paused', JSON.stringify({world:ma.worldMs,track:ma.currentTrack,cur:ma.currentTime,target:ma.targetFileS,playing:ma.playing,paused:ma.paused,ready:ma.readyState,err:ma.error,gesture:ma.userGesture}));
const t0=Date.now();
await js('window.__GAME_UI__.api.play(); 1');
const samples=[];
for(let i=0;i<60;i++){ await sleep(200); const me = await js('window.__GAME_UI__.api.getMusicState()'); const st = JSON.parse(await js('JSON.stringify(window.__GAME_UI__.api.getState())')); samples.push({ms:Date.now()-t0, world:me.worldMs, frame:st.frame, track:me.currentTrack, cur:Math.round(me.currentTime*1000)/1000, target:Math.round(me.targetFileS*1000)/1000, playing:me.playing, paused:me.paused}); if(me.worldMs>=62884.5 && me.currentTrack==='B') break; }
await js('window.__GAME_UI__.api.pause(); 1'); await sleep(200);
const tail=samples[samples.length-1];
console.log('SAMPLES', JSON.stringify(samples));
const pass = tail.playing===true && tail.world>=62884.5 && tail.track==='B' && Math.abs(tail.cur-tail.target)<1.5;
console.log('MUSIC-BOUNDARY-RESULT', JSON.stringify({pass, last:tail, nSamples:samples.length, totalMs:Date.now()-t0}));
await cdp('Browser.close').catch(()=>{}); ch.kill(); srv.kill(); process.exit(pass?0:2);
