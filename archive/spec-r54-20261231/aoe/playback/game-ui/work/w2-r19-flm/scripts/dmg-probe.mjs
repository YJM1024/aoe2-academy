#!/usr/bin/env node
// W2 FLM trial: headless-Chrome A/B screenshots of the viewer with/without the ?flm=1 burning-building overlay.
// Usage: NO_PROXY=127.0.0.1,localhost node flm-probe.mjs jobs.json http://127.0.0.1:54420
// jobs.json: [{ name, query, outDir, camera:{u,v,s}, frames:[...] }]  (query may be "" for the default view)
// Adapted from playback/game-ui/work/ref-camera-probe.mjs (same CDP bootstrap / manual-camera path).
import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto';
import { spawn } from 'node:child_process'; import { fileURLToPath } from 'node:url';
const DIR = path.dirname(path.dirname(fileURLToPath(import.meta.url))); // work/w2-r19-flm
const TMP = path.join(DIR, 'tmp'); fs.mkdirSync(TMP, { recursive: true });
const CHROME = process.env.SMOKE_CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const RUN = new Date().toISOString().replace(/[:.]/g, '-');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const origin = process.argv[3] || 'http://127.0.0.1:54420';
let chrome = null, ws = null, sessionId = null, nextId = 1; const pending = new Map(); let errors = [];
const cdp = (method, params = {}) => new Promise((res, rej) => { const id = nextId++; pending.set(id, { res, rej, method }); ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) })); });
const js = async (expression) => { const r = await cdp('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result?.value; };
const api = (method, ...a) => js(`window.__GAME_UI__.api.${method}(${a.map((x) => JSON.stringify(x)).join(',')})`);
async function waitFor(fn, timeout = 120000, label = 'condition') { const t = Date.now(); let le = null; while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { le = e; } await sleep(200); } throw new Error('timeout ' + label + (le ? ': ' + le.message : '')); }
const report = { at: new Date().toISOString(), origin, jobs: [] };
try {
  const profile = path.join(DIR, 'chrome-profile-' + RUN); const cache = path.join(DIR, 'chrome-cache-' + RUN); fs.mkdirSync(profile, { recursive: true }); fs.mkdirSync(cache, { recursive: true });
  chrome = spawn(CHROME, ['--headless=new', '--disable-gpu', '--hide-scrollbars', '--mute-audio', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-default-apps', '--disable-background-networking', '--disable-component-update', '--disable-sync', '--disable-breakpad', '--disable-crash-reporter', '--password-store=basic', '--use-mock-keychain', '--window-size=1920,1080', '--force-device-scale-factor=1', '--remote-debugging-port=0', '--user-data-dir=' + profile, '--disk-cache-dir=' + cache, '--crash-dumps-dir=' + path.join(DIR, 'crash'), 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'], env: { ...process.env, TEMP: TMP, TMP, TMPDIR: TMP } });
  chrome.stderr.on('data', () => {});
  const devFile = path.join(profile, 'DevToolsActivePort'); const dev = await waitFor(() => { if (!fs.existsSync(devFile)) return null; const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); return l.length >= 2 ? { port: +l[0], path: l[1] } : null; }, 25000, 'DevToolsActivePort');
  ws = new WebSocket('ws://127.0.0.1:' + dev.port + dev.path); await new Promise((res, rej) => { ws.addEventListener('open', res, { once: true }); ws.addEventListener('error', rej, { once: true }); });
  ws.addEventListener('message', (ev) => { const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString()); if (m.id) { const p = pending.get(m.id); pending.delete(m.id); m.error ? p.rej(new Error(m.method + ': ' + m.error.message)) : p.res(m.result); return; } if (m.method === 'Runtime.exceptionThrown') errors.push('exception: ' + (m.params.exceptionDetails?.exception?.description || m.params.exceptionDetails?.text || '').slice(0, 300)); if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') errors.push('console.error: ' + (m.params.args || []).map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 300)); });
  const { targetId } = await cdp('Target.createTarget', { url: 'about:blank' }); sessionId = (await cdp('Target.attachToTarget', { targetId, flatten: true })).sessionId;
  for (const d of ['Runtime', 'Page', 'Network']) await cdp(d + '.enable'); await cdp('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  for (const job of jobs) {
    errors = [];
    const outDir = path.join(DIR, job.outDir); fs.mkdirSync(outDir, { recursive: true });
    const url = origin + '/?' + (job.query || '');
    await cdp('Page.navigate', { url });
    await waitFor(async () => { const s = await js('window.__GAME_UI__ && window.__GAME_UI__.api ? window.__GAME_UI__.api.getState() : null'); return s && s.ready ? s : (s && s.errors ? (() => { throw new Error('page error ' + s.errors); })() : null); }, 120000, 'ready ' + job.name);
    await api('waitAssets', 30000); await sleep(400);
    const jr = { name: job.name, query: job.query || '', url, shots: [] };
    report.jobs.push(jr);
    for (const frame of job.frames) {
      await api('seekFrame', frame); await sleep(200);
      await api('waitAssets', 15000);
      await js(`window.__GAME_UI__.api.setManualCamera(${job.camera.u},${job.camera.v},${job.camera.s})`);
      await sleep(350); await api('waitAssets', 5000); await sleep(250);
      const state = await js(`(()=>{const s=window.__GAME_UI__.state; const fs=s.frameStats||{}; return {frame:s.frame,timeMs:s.timeline.frameTimes[s.frame],cam:s.cam,renders:s.renders,flmEnabled:s.flmEnabled,flmPhase:s.flmPhase,flmError:s.flmError,flmLoaded:s.flmLoaded,flm:fs.flm||null,apUsable:fs.apUsableCalls||0,apDrawables:fs.apDrawables||0,rows:s.rows.length,dmgMode:s.dmgMode,dmgGamma:typeof AP_DMG_GAMMA!=='undefined'?AP_DMG_GAMMA:null,dmgApplied:s.dmgApplied,dmgFrames:s.dmgFrames,dmgErr:s.dmgErr||null,dmgMiss:[...(s.dmgMiss||[])].length,dmgLoaded:[...(s.dmgImgs||[])].filter(([,v])=>v&&v.complete&&v.naturalWidth).length,dmgKey:s.dmgKey||null,apDmgApplied:fs.apDmgApplied||0,dmgKeys:[...(s.dmgImgs||[])].map(([k,v])=>[k,v.complete,v.naturalWidth,v.naturalHeight]),dmgMissList:[...(s.dmgMiss||[])],ent4063:(()=>{const e=window.__GAME_UI__.api.getEntity(4063);return e?{o:e.o,m:e.m,s:e.s,hp:e.hp,mh:e.mh,x:e.x,y:e.y,z:e.z,sp:e.sp}:null;})(),disp4063:window.__GAME_UI__.api.getDisplayPosition(4063),dbg4063:window.__dmgDbg4063||null,dbgOv:window.__dmgOv||null,appliedIds:[...(s.dmgAppliedIds||[])],apDrawnHas: s.apDrawnIds?s.apDrawnIds.has(4063):null,hit4063:window.__GAME_UI__.api.listHitEntities(500).filter(h=>h.id===4063),dmgBuilt:s.dmgBuilt||0,dmgCacheHits:s.dmgCacheHits||0,dmgIds:[...(s.dmgIds||[])],dmgInfo:(()=>{const _h=window.__GAME_UI__.api.listHitEntities(1000);const m={};for(const h of _h)m[h.id]=h;return [...(s.dmgIds||[])].map(i=>{const h=m[i];return [i,h?h.type:null,h?h.spriteId:null,h?h.ownerId:null];});})(),camState:window.__GAME_UI__.api.getCameraState(),px:{p0:window.__dmgPx0,p1:window.__dmgPx1,canvas:window.__dmgCanvasPx,geo:window.__dmgPxGeo}};})()`);
      const r = await cdp('Page.captureScreenshot', { format: 'png', fromSurface: true, captureBeyondViewport: false }); const buf = Buffer.from(r.data, 'base64');
      const file = `${job.name}-f${frame}.png`; fs.writeFileSync(path.join(outDir, file), buf);
      const rec = { frame, file: path.posix.join(job.outDir, file), bytes: buf.length, sha256: crypto.createHash('sha256').update(buf).digest('hex'), state };
      jr.shots.push(rec); console.log('SHOT', job.name, frame, 'flm', JSON.stringify(state.flm && { ent: state.flm.entities.map((e) => [e.id, e.entrySpriteId, e.dmgPct, e.animFrame, e.drawn, e.skipped]), drawnLeaves: state.flm.drawnLeaves }), 'renders', state.renders); console.log('   DMG', JSON.stringify({mode:state.dmgMode,gamma:state.dmgGamma,applied:state.dmgApplied,thisFrame:state.apDmgApplied,frames:state.dmgFrames,err:state.dmgErr,miss:state.dmgMiss,loaded:state.dmgLoaded,key:state.dmgKey}));
    }
    jr.errors = errors.slice();
  }
  fs.writeFileSync(path.join(DIR, 'dmg-probe-report.json'), JSON.stringify(report, null, 1));
  try { await Promise.race([cdp('Browser.close'), sleep(1800)]); } catch (_) {}
  try { ws.close(); } catch (_) {} chrome = null;
  const nerr = report.jobs.reduce((a, j) => a + (j.errors || []).length, 0);
  console.log('DONE errors=' + nerr); process.exit(nerr ? 1 : 0);
} catch (e) { console.error('PROBE ERROR', e.stack || e); try { chrome?.kill(); } catch (_) {} process.exit(1); }
