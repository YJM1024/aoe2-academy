#!/usr/bin/env node
// R25 damage rebase probe: headless Chrome A/B screenshots of the viewer with/without ?dmg=on.
// Adapted from playback/game-ui/work/w2-r19-flm/scripts/dmg-probe.mjs (same CDP bootstrap / manual-camera path),
// R19-only per-frame getImageData pixel probes removed so timing is not polluted.
// Usage: NO_PROXY=127.0.0.1,localhost node dmg-probe.mjs jobs.json http://127.0.0.1:54500 [reportfile]
// jobs.json: [{ name, query, outDir, camera:{u,v,s}, frames:[...], perf?:{repeats:3} }]
import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto';
import { spawn } from 'node:child_process'; import { fileURLToPath } from 'node:url';
const DIR = path.dirname(path.dirname(fileURLToPath(import.meta.url))); // work/w2-r25-damage
const TMP = path.join(DIR, 'tmp'); fs.mkdirSync(TMP, { recursive: true });
const CHROME = process.env.SMOKE_CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const RUN = new Date().toISOString().replace(/[:.]/g, '-');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const origin = process.argv[3] || 'http://127.0.0.1:54500';
const reportFile = process.argv[4] || path.join(DIR, 'dmg-probe-report.json');
let chrome = null, ws = null, sessionId = null, nextId = 1; const pending = new Map(); let errors = []; let responses = [];
const cdp = (method, params = {}) => new Promise((res, rej) => { const id = nextId++; pending.set(id, { res, rej, method }); ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) })); });
const js = async (expression) => { const r = await cdp('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result?.value; };
const api = (method, ...a) => js(`window.__GAME_UI__.api.${method}(${a.map((x) => JSON.stringify(x)).join(',')})`);
async function waitFor(fn, timeout = 120000, label = 'condition') { const t = Date.now(); let le = null; while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { le = e; } await sleep(200); } throw new Error('timeout ' + label + (le ? ': ' + le.message : '')); }
const report = { at: new Date().toISOString(), origin, jobs: [] };
try {
  const profile = path.join(DIR, 'tmp/chrome-profile-' + RUN); const cache = path.join(DIR, 'tmp/chrome-cache-' + RUN); fs.mkdirSync(profile, { recursive: true }); fs.mkdirSync(cache, { recursive: true });
  chrome = spawn(CHROME, ['--headless=new', '--disable-gpu', '--hide-scrollbars', '--mute-audio', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-default-apps', '--disable-background-networking', '--disable-component-update', '--disable-sync', '--disable-breakpad', '--disable-crash-reporter', '--password-store=basic', '--use-mock-keychain', '--window-size=1920,1080', '--force-device-scale-factor=1', '--remote-debugging-port=0', '--user-data-dir=' + profile, '--disk-cache-dir=' + cache, '--crash-dumps-dir=' + path.join(DIR, 'tmp/crash'), 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'], env: { ...process.env, TEMP: TMP, TMPDIR: TMP, TMP } });
  chrome.stderr.on('data', () => {});
  const devFile = path.join(profile, 'DevToolsActivePort'); const dev = await waitFor(() => { if (!fs.existsSync(devFile)) return null; const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); return l.length >= 2 ? { port: +l[0], path: l[1] } : null; }, 25000, 'DevToolsActivePort');
  ws = new WebSocket('ws://127.0.0.1:' + dev.port + dev.path); await new Promise((res, rej) => { ws.addEventListener('open', res, { once: true }); ws.addEventListener('error', rej, { once: true }); });
  ws.addEventListener('message', (ev) => { const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString()); if (m.id) { const p = pending.get(m.id); pending.delete(m.id); m.error ? p.rej(new Error(m.method + ': ' + m.error.message)) : p.res(m.result); return; } if (m.method === 'Runtime.exceptionThrown') errors.push('exception: ' + (m.params.exceptionDetails?.exception?.description || m.params.exceptionDetails?.text || '').slice(0, 300)); if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') errors.push('console.error: ' + (m.params.args || []).map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 300)); if (m.method === 'Network.responseReceived') { const u = m.params.response.url; if (u.startsWith(origin)) responses.push({ url: u.slice(origin.length), status: m.params.response.status, type: m.params.type, fromCache: m.params.response.fromDiskCache || m.params.response.fromPrefetchCache || false }); } });
  const { targetId } = await cdp('Target.createTarget', { url: 'about:blank' }); sessionId = (await cdp('Target.attachToTarget', { targetId, flatten: true })).sessionId;
  for (const d of ['Runtime', 'Page', 'Network']) await cdp(d + '.enable'); await cdp('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  for (const job of jobs) {
    errors = []; responses = [];
    const outDir = path.join(DIR, job.outDir); fs.mkdirSync(outDir, { recursive: true });
    const url = origin + '/?' + (job.query || '');
    await cdp('Page.navigate', { url });
    await waitFor(async () => { const s = await js('window.__GAME_UI__ && window.__GAME_UI__.api ? window.__GAME_UI__.api.getState() : null'); return s && s.ready ? s : (s && s.errors ? (() => { throw new Error('page error ' + s.errors); })() : null); }, 120000, 'ready ' + job.name);
    await api('waitAssets', 30000); await sleep(400);
    const jr = { name: job.name, query: job.query || '', url, shots: [], perf: null };
    report.jobs.push(jr);
    for (const frame of job.frames) {
      await api('seekFrame', frame); await sleep(200);
      await api('waitAssets', 15000);
      await js(`window.__GAME_UI__.api.setManualCamera(${job.camera.u},${job.camera.v},${job.camera.s})`);
      await sleep(350); await api('waitAssets', 5000); await sleep(250);
      const state = await js(`(()=>{const s=window.__GAME_UI__.state; const fs=s.frameStats||{}; const a=window.__GAME_UI__.api; return {frame:s.frame,timeMs:s.timeline.frameTimes[s.frame],cam:{...s.cam},renders:s.renders,lastRenderMs:s.lastRenderMs,renderMsAvg:s.renderMsAvg,apUsable:fs.apUsableCalls||0,apDrawables:fs.apDrawables||0,rows:s.rows.length,dmgMode:!!s.dmgMode,dmgGamma:typeof AP_DMG_GAMMA!=='undefined'?AP_DMG_GAMMA:null,dmgApplied:s.dmgApplied||0,dmgFrames:s.dmgFrames||0,dmgErr:s.dmgErr||null,dmgMiss:[...(s.dmgMiss||[])],dmgLoaded:[...(s.dmgImgs||[])].filter(([,v])=>v&&v.complete&&v.naturalWidth).length,dmgKey:s.dmgKey||null,apDmgApplied:fs.apDmgApplied||0,dmgBuilt:s.dmgBuilt||0,dmgCacheHits:s.dmgCacheHits||0,dmgIds:[...(s.dmgIds||[])],dmgInfo:(()=>{const _h=a.listHitEntities(1000);const m={};for(const h of _h)m[h.id]=h;return [...(s.dmgIds||[])].map(i=>{const h=m[i];return [i,h?h.type:null,h?h.spriteId:null,h?h.ownerId:null];});})(),ent4063:(()=>{const e=a.getEntity(4063);return e?{o:e.o,m:e.m,s:e.s,hp:e.hp,mh:e.mh,x:e.x,y:e.y,z:e.z,sp:e.sp}:null;})(),disp4063:a.getDisplayPosition(4063),hit4063:a.listHitEntities(500).filter(h=>h.id===4063),camState:a.getCameraState(),heap:s.heap||null};})()`);
      state.errors = errors.slice();
      const r = await cdp('Page.captureScreenshot', { format: 'png', fromSurface: true, captureBeyondViewport: false }); const buf = Buffer.from(r.data, 'base64');
      const file = `${job.name}-f${frame}.png`; fs.writeFileSync(path.join(outDir, file), buf);
      const rec = { frame, file: path.posix.join(job.outDir, file), bytes: buf.length, sha256: crypto.createHash('sha256').update(buf).digest('hex'), state };
      jr.shots.push(rec); console.log('SHOT', job.name, frame, 'bytes', buf.length, 'sha', rec.sha256.slice(0, 12), 'renders', state.renders, 'lastMs', state.lastRenderMs);
      console.log('   DMG', JSON.stringify({ mode: state.dmgMode, gamma: state.dmgGamma, applied: state.dmgApplied, thisFrame: state.apDmgApplied, frames: state.dmgFrames, err: state.dmgErr, miss: state.dmgMiss, loaded: state.dmgLoaded, built: state.dmgBuilt, cacheHits: state.dmgCacheHits, ids: state.dmgIds.length, keys: state.dmgKey }));
      if (job.perf) {
        // exploratory: N same-camera redraws, read built-in renderMs (ends before minimap).
        const reps = job.perf.repeats || 3; const samples = [];
        for (let k = 0; k < 10; k++) { // warm
          const r0 = await js('window.__GAME_UI__.state.renders');
          await js(`window.__GAME_UI__.api.setManualCamera(${job.camera.u},${job.camera.v},${job.camera.s})`); await sleep(120);
          if (await js('window.__GAME_UI__.state.renders') > r0) { await js('0'); }
        }
        await sleep(200);
        for (let k = 0; k < reps; k++) {
          const before = await js('({r:window.__GAME_UI__.state.renders, t:performance.now()})');
          // force a redraw that touches the whole draw() path without changing the image
          await js(`window.__GAME_UI__.api.setManualCamera(${job.camera.u},${job.camera.v},${job.camera.s})`);
          await waitFor(async () => (await js('window.__GAME_UI__.state.renders')) > before.r, 5000, 'redraw'); await sleep(60);
          const after = await js('({r:window.__GAME_UI__.state.renders, last:window.__GAME_UI__.state.lastRenderMs, total:window.__GAME_UI__.state.lastRenderTotalMs, dmgBuilt:window.__GAME_UI__.state.dmgBuilt||0, dmgApplied:window.__GAME_UI__.state.dmgApplied||0})');
          samples.push({ beforeR: before.r, lastRenderMs: after.last, lastRenderTotalMs: after.total, dmgBuilt: after.dmgBuilt, dmgApplied: after.dmgApplied });
        }
        jr.perf = { frame, repeats: reps, samples };
        console.log('   PERF', JSON.stringify(samples));
      }
    }
    const err404 = responses.filter((x) => x.status >= 400 && x.status !== 304);
    jr.http = { responses: responses.length, err404: err404.slice(0, 20), dmgAtlas: responses.filter((x) => /atlas-damage/.test(x.url)).slice(0, 20) };
    jr.errors = errors.slice();
    console.log('HTTP', job.name, 'responses', responses.length, 'errors4xx+', err404.length, err404.slice(0, 5).map((x) => x.status + ' ' + x.url).join(' | '));
  }
  fs.writeFileSync(reportFile, JSON.stringify(report, null, 1));
  try { await Promise.race([cdp('Browser.close'), sleep(1800)]); } catch (_) {}
  try { ws.close(); } catch (_) {} chrome = null;
  const nerr = report.jobs.reduce((a, j) => a + (j.errors || []).length, 0);
  console.log('DONE errors=' + nerr); process.exit(nerr ? 1 : 0);
} catch (e) { console.error('PROBE ERROR', e.stack || e); try { chrome?.kill(); } catch (_) {} process.exit(1); }
