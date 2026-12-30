// r30_lib.mjs — shared harness for R30 acceptance scripts (adapted from work/w5-r28-hud-gate/scripts/r28_smoke.mjs).
// One fresh single-page headless Chrome + one temp server.mjs (port 0) + loopback gzip static transport.
// NEVER run two instances at once; a free-memory gate (R30_MIN_FREE, default 1200 MB) refuses to launch when the
// host cannot afford another Chrome. Loopback CDP must never go through the harness proxy.
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import crypto from 'node:crypto';
import { spawn, execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { startTransport } from './transport.mjs';

// Loopback CDP must never go through the harness proxy (same as the r29 harness).
for (const k of ['http_proxy', 'HTTP_PROXY', 'https_proxy', 'HTTPS_PROXY', 'all_proxy', 'ALL_PROXY', 'NODE_USE_ENV_PROXY']) delete process.env[k];
process.env.NO_PROXY = process.env.no_proxy = '127.0.0.1,localhost';

export const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
// r33-merge adaptation: GATE is this merge dir; tmp/shots/results stay inside work/r33/merge.
export const GATE = path.resolve(SCRIPT_DIR, '..');
export const WORK = GATE;
export const GUI = path.resolve(GATE, '..', '..', '..');   // .../playback/game-ui
export const BASE = path.join(GUI, 'public');
export const CHROME = process.env.SMOKE_CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
export const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
export const sha = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
export const shaBuf = (b) => crypto.createHash('sha256').update(b).digest('hex');
export const freeMB = () => { try { return Math.round(os.freemem() / 1048576); } catch (_) { return null; } };

export function snapshotDir(cliArg) {
  return path.resolve(cliArg || process.env.R30_SNAP || path.join(WORK, 'integrated', 'snap'));
}
export function labelFor(snap) {
  return process.env.R30_LABEL || path.basename(snap) === 'snap' ? (process.env.R30_LABEL || path.basename(path.dirname(snap))) : path.basename(snap);
}

// ---- report/check helpers (PASS / FAIL / NA with details) ----
export function makeReport(schema, snap) {
  return { schema, generatedAt: new Date().toISOString(), snapshot: snap, snapshotExists: fs.existsSync(path.join(snap, 'app.js')), checks: [], measurements: {}, phases: [], network: {}, exceptions: [], consoleErrors: [], logErrors: [], httpErrors: [], shotFiles: [] };
}
export function makeCheck(report) {
  return function check(name, ok, detail = '') {
    const c = { name, ok: !!ok, status: ok ? 'PASS' : 'FAIL', detail: String(typeof detail === 'string' ? detail : JSON.stringify(detail)).slice(0, 1200) };
    report.checks.push(c); console.log(`${c.status}  ${name}  [${c.detail.slice(0, 260)}]`); return c.ok;
  };
}
export function makeNa(report) {
  return function na(name, reason, detail = '') {
    const c = { name, ok: null, na: true, status: 'N/A', reason, detail: String(detail).slice(0, 1200) };
    report.checks.push(c); console.log(`N/A   ${name}  [${String(reason).slice(0, 200)}]`); return c;
  };
}

export const KEYS = { Escape: ['Escape', 27, 53], Tab: ['Tab', 9, 48], Enter: ['Enter', 13, 36], '[': ['BracketLeft', 219, 33], ']': ['BracketRight', 221, 30], ' ': ['Space', 32, 49], ArrowRight: ['ArrowRight', 39, 124], ArrowLeft: ['ArrowLeft', 37, 123], r: ['KeyR', 82, 15], s: ['KeyS', 83, 1], End: ['End', 35, 119], Home: ['Home', 36, 115] };

export function createHarness(report, { snap, minFree = 1200, waitFreeMs = 15000, liveOrigin = null } = {}) {
  let server = null, serverLog = '', upPort = 0, transport = null, origin = '';
  let chrome = null, ws = null, sessionId = null, nextId = 1, pending = new Map(), profileDir = '', chromeArgs = [];
  let phase = 'init';
  const reqUrl = new Map();
  const phaseMark = (label) => { phase = label; report.phases.push({ label, at: new Date().toISOString() }); };
  const cdp = (method, params = {}) => new Promise((res, rej) => {
    if (!ws || ws.readyState !== 1) return rej(new Error('cdp ws not open (' + method + ')'));
    const id = nextId++;
    const ms = method === 'Page.navigate' ? 120000 : 120000;
    const timer = setTimeout(() => { if (pending.has(id)) pending.delete(id); rej(new Error('cdp timeout ' + ms + 'ms: ' + method)); }, ms);
    const done = (fn) => (v) => { clearTimeout(timer); fn(v); };
    pending.set(id, { res: done(res), rej: done(rej), method });
    ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) }));
  });
  const waitLocal = async (fn, timeout, label) => { const t = Date.now(); let last = null; while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { last = e; } await sleep(150); } throw new Error('timeout ' + label + (last ? ': ' + last.message : '')); };
  const ev = async (expression, awaitPromise = false) => { const r = await cdp('Runtime.evaluate', { expression, returnByValue: true, awaitPromise, userGesture: true }); if (r.exceptionDetails) throw new Error('page eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text) + ' :: ' + expression.slice(0, 100)); return r.result?.value; };
  const api = (method, ...a) => ev(`window.__GAME_UI__.api.${method}(${a.map((x) => JSON.stringify(x)).join(',')})`, true);
  const waitFor = async (fn, timeout = 8000, label = 'condition') => { const t = Date.now(); let le = null; while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { le = e; } await sleep(120); } throw new Error('timeout ' + label + (le ? ': ' + le.message : '')); };
  const shot = async (name) => { const s = await cdp('Page.captureScreenshot', { format: 'png' }); const b = Buffer.from(s.data, 'base64'); const f = path.join(GATE, 'shots', name); fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, b); report.shotFiles.push({ file: path.relative(GATE, f), bytes: b.length, sha256: shaBuf(b), phase }); return f; };
  const mouseClick = async (x, y) => { await cdp('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y, button: 'none', buttons: 0 }); await sleep(50); await cdp('Input.dispatchMouseEvent', { type: 'mousePressed', x, y, button: 'left', buttons: 1, clickCount: 1 }); await sleep(40); await cdp('Input.dispatchMouseEvent', { type: 'mouseReleased', x, y, button: 'left', buttons: 0, clickCount: 1 }); await sleep(60); };
  const keyPress = async (k) => { const [code, vk, nvk] = KEYS[k]; const charKey = k === '[' || k === ']' || k === ' ' || k === 'r' || k === 's'; const extra = charKey ? { text: k, unmodifiedText: k } : {}; await cdp('Input.dispatchKeyEvent', { type: 'keyDown', key: k, code, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: nvk, ...extra }); await cdp('Input.dispatchKeyEvent', { type: 'keyUp', key: k, code, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: nvk }); await sleep(70); };

  async function start() {
    // ---- memory gate (checked BEFORE any server / Chrome spawn) ----
    report.preflight = { ...(report.preflight || {}), minFreeGateMB: minFree, freeMB: freeMB(), checkedAt: new Date().toISOString() };
    { const tw = Date.now(); while ((freeMB() ?? 0) < minFree && Date.now() - tw < waitFreeMs) await sleep(1000); }
    const f0 = freeMB(); report.preflight.freeMB = f0;
    if (!(f0 >= minFree)) { const e = new Error('MEM_GATE: free memory ' + f0 + ' MB < ' + minFree + ' MB (set R30_MIN_FREE to override only with a real justification)'); e.code = 'MEM_GATE'; throw e; }
    if (liveOrigin) {
      // ---- promoted/live mode: load the real running server directly (no snapshot proxy, no private server) ----
      origin = liveOrigin; report.origin = origin; report.live = true; report.upstream = null;
    } else {
    // ---- private server + loopback transport ----
    server = spawn(process.execPath, ['--max-old-space-size=320', path.join(GUI, 'server.mjs'), '--port', '0'], { cwd: GUI, stdio: ['ignore', 'pipe', 'pipe'] });
    server.stdout.on('data', (d) => { serverLog += d.toString(); });
    server.stderr.on('data', (d) => { serverLog += d.toString(); });
    await waitLocal(() => /http:\/\/127\.0\.0\.1:(\d+)\//.test(serverLog), 15000, 'upstream port');
    upPort = Number(/http:\/\/127\.0\.0\.1:(\d+)\//.exec(serverLog)[1]);
    transport = await startTransport({ GUI, upPort, app: path.join(snap, 'app.js'), snap });
    origin = transport.origin;
    report.upstream = { pid: server.pid, port: upPort }; report.origin = origin;
    const servedApp = Buffer.from(await (await fetch(origin + '/app.js')).arrayBuffer());
    report.hashes = report.hashes || {};
    for (const f of ['app.js', 'app.css', 'index.html', 'ui-fonts.js']) if (fs.existsSync(path.join(snap, f))) report.hashes['snapshot/' + f] = { sha256: sha(path.join(snap, f)), bytes: fs.statSync(path.join(snap, f)).size };
    report.hashes['served:/app.js'] = { sha256: shaBuf(servedApp), bytes: servedApp.length };
    }
    // ---- re-check free memory right before spawning Chrome (host memory is volatile; a burst of other work can collapse it) ----
    { let low = Number.POSITIVE_INFINITY; for (let i = 0; i < 5; i++) { const v = freeMB() ?? 0; if (v < low) low = v; await sleep(400); } report.preflight.memBeforeChrome = low; if (!(low >= minFree)) { const e = new Error('MEM_GATE: free memory before Chrome ' + low + ' MB < ' + minFree + ' MB'); e.code = 'MEM_GATE'; throw e; } }
    // ---- headless Chrome (single instance) ----
    const tmp = path.join(WORK, 'tmp', 'chrome-r30'); fs.mkdirSync(tmp, { recursive: true });
    profileDir = path.join(tmp, 'prof-' + process.pid + '-' + Date.now()); fs.mkdirSync(profileDir, { recursive: true });
    const env = { ...process.env }; for (const k of Object.keys(env)) if (/proxy/i.test(k)) delete env[k]; env.NO_PROXY = env.no_proxy = '127.0.0.1,localhost';
    chromeArgs = ['--headless=new', '--no-proxy-server', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows', '--disable-background-timer-throttling', '--disable-gpu', '--no-first-run', '--no-default-browser-check', '--hide-scrollbars', '--mute-audio', '--autoplay-policy=document-user-activation-required', '--password-store=basic', '--use-mock-keychain', '--window-size=1920,1080', '--force-device-scale-factor=1', '--remote-debugging-port=0', '--user-data-dir=' + profileDir, 'about:blank'];
    if (process.env.R30_GPU === '1') chromeArgs = chromeArgs.filter((a) => a !== '--disable-gpu');
    if (!chromeArgs.includes('--headless=new')) throw new Error('REFUSING without --headless=new');
    chrome = spawn(CHROME, chromeArgs, { stdio: ['ignore', 'ignore', 'pipe'], env });
    const errLog = fs.createWriteStream(path.join(GATE, 'logs', 'chrome-r30-stderr.log'), { flags: 'a' }); report.chromeStderr = path.relative(GATE, path.join(GATE, 'logs', 'chrome-r30-stderr.log')); chrome.stderr.on('data', (d) => { errLog.write(d); });
    report.chromePid = chrome.pid; report.headless = true;
    const devFile = path.join(profileDir, 'DevToolsActivePort');
    const dev = await waitLocal(() => { if (!fs.existsSync(devFile)) return null; const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); return l.length >= 2 ? { port: +l[0], path: l[1] } : null; }, 30000, 'DevToolsActivePort');
    report.preflight.memAtDevtools = freeMB();
    ws = new WebSocket('ws://127.0.0.1:' + dev.port + dev.path);
    await new Promise((res, rej) => { const t = setTimeout(() => rej(new Error('ws open timeout')), 30000); ws.addEventListener('open', () => { clearTimeout(t); report.preflight.memAtWsOpen = freeMB(); res(); }, { once: true }); ws.addEventListener('error', (e) => { clearTimeout(t); rej(new Error('ws error ' + (e?.message || e?.type))); }, { once: true }); });
    ws.addEventListener('close', () => { for (const [, p] of pending) { try { p.rej(new Error('ws closed awaiting ' + p.method)); } catch (_) {} } pending.clear(); });
    ws.addEventListener('message', (evt) => {
      const m = JSON.parse(typeof evt.data === 'string' ? evt.data : Buffer.from(evt.data).toString());
      if (m.id) { const p = pending.get(m.id); pending.delete(m.id); if (!p) return; m.error ? p.rej(new Error((p.method || '') + ': ' + m.error.message)) : p.res(m.result); return; }
      if (m.sessionId && sessionId && m.sessionId !== sessionId) return;
      const p = m.params || {};
      if (m.method === 'Runtime.exceptionThrown') report.exceptions.push({ phase, text: String(p.exceptionDetails?.exception?.description || p.exceptionDetails?.text || '').slice(0, 600) });
      else if (m.method === 'Runtime.consoleAPICalled' && p.type === 'error') report.consoleErrors.push({ phase, text: (p.args || []).map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 500) });
      else if (m.method === 'Log.entryAdded' && p.entry?.level === 'error') report.logErrors.push({ phase, text: (p.entry.text || '').slice(0, 250), url: (p.entry.url || '').replace(origin, '') });
      else if (m.method === 'Network.requestWillBeSent') reqUrl.set(p.requestId, p.request.url);
      else if (m.method === 'Network.responseReceived') { const r = { phase, url: (p.response?.url || '').replace(origin, ''), status: p.response?.status, mime: p.response?.mimeType, type: p.type }; if (r.status >= 400) report.httpErrors.push(r); (report.network.responses = report.network.responses || []).push(r); }
      else if (m.method === 'Network.loadingFailed') { const f = { phase, url: (reqUrl.get(p.requestId) || '').replace(origin, ''), errorText: p.errorText, type: p.type, canceled: !!p.canceled }; (report.network.failures = report.network.failures || []).push(f); }
    });
    const { targetId } = await cdp('Target.createTarget', { url: 'about:blank' });
    sessionId = (await cdp('Target.attachToTarget', { targetId, flatten: true })).sessionId;
    for (const d of ['Runtime', 'Page', 'Network', 'Log']) await cdp(d + '.enable');
    await cdp('Network.setCacheDisabled', { cacheDisabled: true });
    await cdp('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  }

  async function close() {
    try { if (ws) await Promise.race([cdp('Browser.close'), sleep(1500)]); } catch (_) {}
    try { ws?.close(); } catch (_) {}
    if (chrome) { const t = Date.now(); while (chrome.exitCode === null && chrome.signalCode === null && Date.now() - t < 5000) await sleep(150); if (chrome.exitCode === null && chrome.signalCode === null) { try { chrome.kill('SIGTERM'); } catch (_) {} await sleep(800); if (chrome.exitCode === null && chrome.signalCode === null) { try { chrome.kill('SIGKILL'); } catch (_) {} } } }
    try { const out = execFileSync('ps', ['-axo', 'pid=,command='], { encoding: 'utf8' }); for (const l of out.split('\n')) { if (!profileDir || !l.includes(profileDir) || l.includes('ps -axo')) continue; const pid = Number(l.trim().split(/\s+/)[0]); if (pid && pid !== server?.pid) { try { process.kill(pid, 'SIGKILL'); } catch (_) {} } } } catch (_) {}
    try { server?.kill('SIGKILL'); } catch (_) {}
    try { transport?.close(); } catch (_) {}
  }

  async function goto(url, label) {
    phaseMark(label);
    await cdp('Page.navigate', { url });
    try { await cdp('Page.bringToFront'); } catch (_) {}
    await waitFor(async () => { const s = await ev('window.__GAME_UI__ && window.__GAME_UI__.api ? window.__GAME_UI__.api.getState() : null'); if (s && s.ready) return s; if (s && s.errors) throw new Error('page error ' + JSON.stringify(s.errors)); return null; }, 180000, 'ready ' + label);
    const tw = Date.now(); let fw = null;
    while (Date.now() - tw < 180000) { try { fw = await ev(`(() => ({ l: !!(window.UIFonts && window.UIFonts.isLoaded && window.UIFonts.isLoaded()), s: window.UIFonts && window.UIFonts.stats ? window.UIFonts.stats() : null }))()`); } catch (_) { fw = null; } if (fw && fw.l && fw.s && fw.s.pages === 6 && fw.s.totalPages === 6 && fw.s.decodes === 6) break; await sleep(500); }
    await api('waitAssets', 20000);
    { const tq = Date.now(); let last = ''; let stable = 0; while (Date.now() - tq < 20000) { let q = ''; try { q = await ev(`(() => { const a = window.__GAME_UI__.api.getState().ap; return JSON.stringify([a.inflight, a.queued, a.loadedImgs, a.loadedMeta]); })()`); } catch (_) { break; } if (q === last) { stable += 400; if (stable >= 1600) break; } else { stable = 0; last = q; } await sleep(400); } }
    await sleep(500);
    return { fontWaitMs: Date.now() - tw, fonts: fw };
  }

  return { start, close, goto, ev, api, waitFor, shot, mouseClick, keyPress, cdp, phaseMark, get origin() { return origin; }, get transport() { return transport; }, get serverLog() { return serverLog; }, get phase() { return phase; } };
}

export function finish(report, label, check) {
  report.generatedAtEnd = new Date().toISOString();
  report.ok = report.checks.length > 0 && report.checks.every((c) => c.ok === true || c.na === true) && !report.fatal;
  fs.mkdirSync(path.join(GATE, 'results'), { recursive: true }); fs.mkdirSync(path.join(GATE, 'logs'), { recursive: true });
  fs.writeFileSync(path.join(GATE, 'results', label + '.json'), JSON.stringify(report, null, 2));
  const pass = report.checks.filter((c) => c.ok === true).length, fail = report.checks.filter((c) => c.ok === false).length, na = report.checks.filter((c) => c.na).length;
  console.log('SUMMARY', label, pass + '/' + report.checks.length, 'pass=' + pass + ' fail=' + fail + ' na=' + na, 'ok=' + report.ok);
}
