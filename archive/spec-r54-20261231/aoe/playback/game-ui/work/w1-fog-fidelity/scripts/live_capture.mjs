#!/usr/bin/env node
// W1 world-gap LIVE A/B: loads the real viewer with a given ?grade= URL, captures the 18 reference cameras.
// Usage: node live_capture.mjs <label> <specs18.json> <origin> <outdir> [ids,comma] [query-suffix e.g. fog=dim]
import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto'; import { spawn } from 'node:child_process'; import { fileURLToPath } from 'node:url';
const DIR = path.dirname(fileURLToPath(import.meta.url));
const mode = process.argv[2] || 'base'; const specsFile = process.argv[3] || path.join(DIR, 'specs18.json'); const origin = process.argv[4] || 'http://127.0.0.1:54420';
const OUT = process.argv[5] || path.join(DIR, 'shots'); const only = process.argv[6] ? new Set(process.argv[6].split(',')) : null; const QUERY = process.argv[7] || '';
fs.mkdirSync(OUT, { recursive: true }); const TMP = path.join(DIR, 'tmp-live'); fs.mkdirSync(TMP, { recursive: true });
const LOGF = path.join(DIR, `capture-${mode}.log`); const LOG = (m) => { try { fs.appendFileSync(LOGF, `${new Date().toISOString()} ${m}\n`); } catch (_) {} };
fs.writeFileSync(LOGF, '');
const CHROME = process.env.SMOKE_CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const RUN = new Date().toISOString().replace(/[:.]/g, '-'); const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const specs = JSON.parse(fs.readFileSync(specsFile, 'utf8')).filter((s) => !only || only.has(s.name));
const url = origin + '/' + (QUERY ? '?' + QUERY : '');
let chrome = null, ws = null, sessionId = null, nextId = 1; const pending = new Map(); const errors = [];
const cdp = (method, params = {}) => new Promise((res, rej) => { const id = nextId++; pending.set(id, { res, rej, method }); ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) })); });
const js = async (expression) => { const r = await cdp('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result?.value; };
const api = (method, ...a) => js(`window.__GAME_UI__.api.${method}(${a.map((x) => JSON.stringify(x)).join(',')})`);
async function waitFor(fn, timeout = 90000, label = 'condition') { const t = Date.now(); let le = null; while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { le = e; } await sleep(200); } throw new Error('timeout ' + label + (le ? ': ' + le.message : '')); }
try {
  LOG(`start mode=${mode} url=${url} n=${specs.length}`);
  const profile = path.join(TMP, 'p-' + mode + '-' + RUN); const cache = path.join(TMP, 'c-' + mode + '-' + RUN); fs.mkdirSync(profile, { recursive: true }); fs.mkdirSync(cache, { recursive: true });
  chrome = spawn(CHROME, ['--headless=new', '--disable-gpu', '--hide-scrollbars', '--mute-audio', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-default-apps', '--disable-background-networking', '--disable-component-update', '--disable-sync', '--disable-breakpad', '--disable-crash-reporter', '--password-store=basic', '--use-mock-keychain', '--window-size=1920,1080', '--force-device-scale-factor=1', '--remote-debugging-port=0', '--user-data-dir=' + profile, '--disk-cache-dir=' + cache, '--crash-dumps-dir=' + path.join(TMP, 'crash'), 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'], env: { ...process.env, TEMP: TMP, TMP, TMPDIR: TMP } });
  chrome.stderr.on('data', () => {});
  const devFile = path.join(profile, 'DevToolsActivePort'); LOG('wait devtools');
  const dev = await waitFor(() => { if (!fs.existsSync(devFile)) return null; const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); return l.length >= 2 ? { port: +l[0], path: l[1] } : null; }, 30000, 'DevToolsActivePort'); LOG('devtools ' + dev.port);
  ws = new WebSocket('ws://127.0.0.1:' + dev.port + dev.path); await new Promise((res, rej) => { ws.addEventListener('open', res, { once: true }); ws.addEventListener('error', rej, { once: true }); }); LOG('ws open');
  ws.addEventListener('message', (ev) => { const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString()); if (m.id) { const p = pending.get(m.id); pending.delete(m.id); m.error ? p.rej(new Error(m.method + ': ' + m.error.message)) : p.res(m.result); return; } if (m.method === 'Runtime.exceptionThrown') errors.push('exception: ' + (m.params.exceptionDetails?.exception?.description || m.params.exceptionDetails?.text || '').slice(0, 300)); if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') errors.push('console.error: ' + (m.params.args || []).map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 300)); });
  const { targetId } = await cdp('Target.createTarget', { url: 'about:blank' }); sessionId = (await cdp('Target.attachToTarget', { targetId, flatten: true })).sessionId; LOG('attached');
  for (const d of ['Runtime', 'Page', 'Network']) await cdp(d + '.enable'); await cdp('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  await cdp('Page.navigate', { url }); LOG('navigating ' + url);
  await waitFor(async () => { const s = await js('window.__GAME_UI__ && window.__GAME_UI__.api ? window.__GAME_UI__.api.getState() : null'); return s && s.ready ? s : (s && s.errors ? (() => { throw new Error('page error ' + s.errors); })() : null); }, 90000, 'ready'); LOG('ready');
  await api('waitAssets', 20000); await sleep(500); LOG('assets');
  // W1-FOG-FIDELITY: warm-up pass so async player-colour/aux layers are fully loaded before the first measured shot
  // (without it, hd-01 could be captured in the pre-player-layer state: 43,834 px differ, world SSIM .5474 vs .5530).
  { const sp0 = specs[0]; await api('seekFrame', sp0.frame); await sleep(150); await js(`(()=>window.__GAME_UI__.api.setManualCamera(${sp0.u},${sp0.v},${sp0.s}))()`); await sleep(2500); LOG('warmup done'); }
  const out = [];
  for (const sp of specs) {
    LOG('seek ' + sp.name + ' ' + sp.frame);
    await api('seekFrame', sp.frame); await sleep(100);
    const camRes = await js(`(()=>window.__GAME_UI__.api.setManualCamera(${sp.u},${sp.v},${sp.s}))()`);
    await sleep(900);
    // W1-FOG-FIDELITY: stability gate. World repaint is async (terrain first, then player-colour/aux layers arrive and
    // trigger another rAF draw); a single shot at +800ms could catch a half-materialised world (e.g. hd-18 bright
    // outlier with missing buildings in 4/17 runs of the first warm-up batch). Require two consecutive identical frames.
    let buf = null, tries = 0, lastReason = '';
    for (let k = 0; k < 18; k++) {
      const r1 = await cdp('Page.captureScreenshot', { format: 'png', fromSurface: true, captureBeyondViewport: false }); const b1 = Buffer.from(r1.data, 'base64');
      await sleep(420);
      const r2 = await cdp('Page.captureScreenshot', { format: 'png', fromSurface: true, captureBeyondViewport: false }); const b2 = Buffer.from(r2.data, 'base64');
      tries++;
      if (b1.equals(b2)) { buf = b2; break; }
      buf = b2;
    }
    const st = await api('getState'); LOG(`state ${sp.name} renders=${st.renders} errors=${JSON.stringify(st.errors)} cam=${JSON.stringify(st.cam && st.cam.cam)} stableChecks=${tries}`);
    const file = `${mode}-${sp.name}.png`; fs.writeFileSync(path.join(OUT, file), buf);
    out.push({ mode, name: sp.name, frame: sp.frame, file, width: buf.readUInt32BE(16), height: buf.readUInt32BE(20), sha256: crypto.createHash('sha256').update(buf).digest('hex'), renders: st.renders, pageErrors: st.errors || null, layers: st.layers });
    LOG('shot ' + sp.name + ' ' + out[out.length - 1].sha256.slice(0, 16));
  }
  fs.writeFileSync(path.join(DIR, `capture-${mode}-report.json`), JSON.stringify({ at: new Date().toISOString(), mode, url, origin, canvas: null, out, errors }, null, 2));
  LOG('DONE errors=' + errors.length);
  try { await Promise.race([cdp('Browser.close'), sleep(1500)]); } catch (_) {} try { ws.close(); } catch (_) {} chrome = null;
  process.exit(errors.length ? 1 : 0);
} catch (e) { LOG('ERROR ' + (e.stack || e)); try { chrome?.kill(); } catch (_) {} process.exit(1); }
