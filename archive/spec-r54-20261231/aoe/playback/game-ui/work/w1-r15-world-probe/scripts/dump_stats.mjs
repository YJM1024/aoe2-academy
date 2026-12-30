#!/usr/bin/env node
// Dump getFrameStats + state for selected frames from live origin (read-only).
import fs from 'node:fs'; import path from 'node:path'; import { spawn } from 'node:child_process';
const DIR = path.dirname(new URL(import.meta.url).pathname); const OUT = path.join(DIR, '..', 'analysis');
const origin = process.argv[2] || 'http://127.0.0.1:54420'; const frames = (process.argv[3] || '6306,1425,6469,7413').split(',').map(Number);
const specs = JSON.parse(fs.readFileSync(process.argv[4] || '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/w1-world-gpu/scripts/specs18.json','utf8'));
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const TMP = fs.mkdtempSync('/tmp/w1r15-'); let chrome, ws; let nextId=1; const pending=new Map(); let sessionId=null;
const cdp=(method,params={})=>new Promise((res,rej)=>{const id=nextId++;pending.set(id,{res,rej,method});ws.send(JSON.stringify({id,method,params,...(sessionId?{sessionId}:{})}));});
const js=async(expression)=>{const r=await cdp('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw new Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result?.value;};
const api=(m,...a)=>js(`window.__GAME_UI__.api.${m}(${a.map(x=>JSON.stringify(x)).join(',')})`);
async function waitFor(fn,timeout=90000){const t=Date.now();while(Date.now()-t<timeout){try{const v=await fn();if(v)return v;}catch(e){}await sleep(200);}throw new Error('timeout');}
try{
  const profile=path.join(TMP,'p'); fs.mkdirSync(profile,{recursive:true});
  chrome=spawn(CHROME,['--headless=new','--disable-gpu','--hide-scrollbars','--mute-audio','--no-first-run','--window-size=1920,1080','--force-device-scale-factor=1','--remote-debugging-port=0','--user-data-dir='+profile,'about:blank'],{stdio:['ignore','ignore','pipe']}); chrome.stderr.on('data',()=>{});
  const devFile=path.join(profile,'DevToolsActivePort');
  const dev=await waitFor(()=>{if(!fs.existsSync(devFile))return null;const l=fs.readFileSync(devFile,'utf8').trim().split(/\r?\n/);return l.length>=2?{port:+l[0],path:l[1]}:null;},30000);
  ws=new WebSocket('ws://127.0.0.1:'+dev.port+dev.path); await new Promise((res,rej)=>{ws.addEventListener('open',res,{once:true});ws.addEventListener('error',rej,{once:true});});
  ws.addEventListener('message',(ev)=>{const m=JSON.parse(typeof ev.data==='string'?ev.data:Buffer.from(ev.data).toString());if(m.id){const p=pending.get(m.id);pending.delete(m.id);m.error?p.rej(new Error(m.method+': '+m.error.message)):p.res(m.result);}});
  const {targetId}=await cdp('Target.createTarget',{url:'about:blank'}); sessionId=(await cdp('Target.attachToTarget',{targetId,flatten:true})).sessionId;
  for(const d of ['Runtime','Page']) await cdp(d+'.enable'); await cdp('Emulation.setDeviceMetricsOverride',{width:1920,height:1080,deviceScaleFactor:1,mobile:false});
  await cdp('Page.navigate',{url:origin+'/'});
  await waitFor(async()=>{const s=await js('window.__GAME_UI__ && window.__GAME_UI__.api ? window.__GAME_UI__.api.getState() : null');return s&&s.ready?s:null;},90000);
  await api('waitAssets',20000); await sleep(500);
  for(const f of frames){
    const sp=specs.find(s=>s.frame===f); await api('seekFrame',f); await sleep(200); if(sp){await api('setManualCamera',sp.u,sp.v,sp.s); await sleep(1500);}
    const fs1=await js('window.__GAME_UI__.api.getFrameStats()'); const st=await api('getState');
    fs.writeFileSync(path.join(OUT,`frameStats-${f}.json`), JSON.stringify(fs1));
    fs.writeFileSync(path.join(OUT,`state-${f}.json`), JSON.stringify(st));
    console.log('frame',f,'stats keys',Object.keys(fs1||{}).length,'drawables',Array.isArray(fs1?.drawables)?fs1.drawables.length:typeof fs1?.drawables,'drawnTotal',fs1?.entitiesDrawnTotal,'state keys',Object.keys(st).length);
  }
  try{await Promise.race([cdp('Browser.close'),sleep(1000)]);}catch(_){} try{ws.close();}catch(_){} chrome=null; process.exit(0);
}catch(e){console.error(e.stack||e); try{chrome?.kill();}catch(_){} process.exit(1);}
