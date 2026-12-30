#!/usr/bin/env node
// R39 menus-default probe: headless Chrome (CDP) against a PRIVATE ephemeral game-ui server.
// Only the static frontend files are overridden (base = public/app.js, cand = work/r39/menus-default/cand/app.js);
// public/ is never written. Checks: MEN-06 default availability, F10/Esc toggle, icon entrance, ?mainmenu=0 kill switch.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { startTransport, staticRoots } from '../../../w5-r22-hud-gate/scripts/transport.mjs';

for (const k of ['http_proxy', 'HTTP_PROXY', 'https_proxy', 'HTTPS_PROXY', 'all_proxy', 'ALL_PROXY', 'NODE_USE_ENV_PROXY']) delete process.env[k];
process.env.NO_PROXY = process.env.no_proxy = '127.0.0.1,localhost';

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(SCRIPT_DIR, '..');
const GUI = path.resolve(WORK, '..', '..', '..');
const PUBLIC = path.join(GUI, 'public');
const CAND = path.join(WORK, 'cand');
const SHOTS = path.join(WORK, 'shots');
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const sha = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const shaBuf = (b) => crypto.createHash('sha256').update(b).digest('hex');

const report = { schema: 'r39-menus-default/probe/1', generatedAt: new Date().toISOString(), checks: [], runs: {}, hashes: {} };
const check = (name, ok, detail = '') => { const c = { name, ok: !!ok, detail: typeof detail === 'string' ? detail : JSON.stringify(detail) }; report.checks.push(c); console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}  ${String(c.detail).slice(0, 400)}`); return ok; };

let server = null, serverLog = '', upPort = 0;
let chrome = null, ws = null, sessionId = null, nextId = 1, pending = new Map(), profileDir = '', transport = null, origin = '';
let ev, api, state, shot, keyPress, waitFor, phase = 'init';
let runName = 'init';
const cur = () => { if (!report.runs[runName]) report.runs[runName] = { responses: [], failures: [], consoleErrors: [], consoleWarns: [], logErrors: [], exceptions: [] }; return report.runs[runName]; };

function cdp(method, params = {}) { return new Promise((res, rej) => { if (!ws || ws.readyState !== 1) return rej(new Error('cdp ws not open (' + method + ')')); const id = nextId++; const ms = method === 'Page.navigate' ? 150000 : 60000; const timer = setTimeout(() => { if (pending.has(id)) pending.delete(id); rej(new Error('cdp timeout ' + ms + 'ms: ' + method)); }, ms); const done = (fn) => (v) => { clearTimeout(timer); fn(v); }; pending.set(id, { res: done(res), rej: done(rej), method }); ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) })); }); }

const KEYS = { Escape: ['Escape', 27, 53], F10: ['F10', 121, 109], Tab: ['Tab', 9, 48], Enter: ['Enter', 13, 36], ArrowDown: ['ArrowDown', 40, 125], ArrowUp: ['ArrowUp', 38, 126] };
keyPress = async (k, modifiers = 0) => { const [code, vk, nvk] = KEYS[k]; await cdp('Input.dispatchKeyEvent', { type: 'keyDown', key: k, code, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: nvk, modifiers }); await cdp('Input.dispatchKeyEvent', { type: 'keyUp', key: k, code, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: nvk, modifiers }); await sleep(160); };
let mouseClick;

async function main() {
  try {
    report.hashes['public/app.js'] = sha(path.join(PUBLIC, 'app.js'));
    report.hashes['cand/app.js'] = sha(path.join(CAND, 'app.js'));
    for (const f of ['app.css', 'index.html', 'ui-fonts.js']) report.hashes['public/' + f] = sha(path.join(PUBLIC, f));

    server = spawn(process.execPath, ['--max-old-space-size=320', path.join(GUI, 'server.mjs'), '--port', '0'], { cwd: GUI, stdio: ['ignore', 'pipe', 'pipe'] });
    server.stdout.on('data', (d) => { serverLog += d.toString(); const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(serverLog); if (m && !upPort) upPort = Number(m[1]); });
    server.stderr.on('data', (d) => { serverLog += d.toString(); });
  const waitLocal = async (fn, timeout, label) => { const t = Date.now(); let last = null; while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { last = e; } await sleep(150); } throw new Error('timeout ' + label + (last ? ': ' + last.message : '')); };
    await waitLocal(() => upPort > 0, 20000, 'upstream port');
    report.upstream = { pid: server.pid, port: upPort };

    const tmp = path.join(SCRIPT_DIR, '..', 'tmp', 'chrome'); fs.mkdirSync(tmp, { recursive: true });
    profileDir = path.join(tmp, 'prof-' + Date.now()); fs.mkdirSync(profileDir, { recursive: true });
    const env = { ...process.env }; for (const k of Object.keys(env)) if (/proxy/i.test(k)) delete env[k]; env.NO_PROXY = env.no_proxy = '127.0.0.1,localhost';
    chrome = spawn(CHROME, ['--headless=new', '--no-proxy-server', '--disable-gpu', '--no-first-run', '--no-default-browser-check', '--hide-scrollbars', '--mute-audio', '--autoplay-policy=no-user-gesture-required', '--password-store=basic', '--use-mock-keychain', '--window-size=1920,1080', '--force-device-scale-factor=1', '--remote-debugging-port=0', '--user-data-dir=' + profileDir, 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'], env });
    chrome.stderr.on('data', () => {});
    const devFile = path.join(profileDir, 'DevToolsActivePort');
    const dev = await waitLocal(() => { if (!fs.existsSync(devFile)) return null; const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); return l.length >= 2 ? { port: +l[0], path: l[1] } : null; }, 25000, 'DevToolsActivePort');
    report.chromePid = chrome.pid;
    ws = new WebSocket('ws://127.0.0.1:' + dev.port + dev.path);
    await new Promise((res, rej) => { const t = setTimeout(() => rej(new Error('ws open timeout')), 15000); ws.addEventListener('open', () => { clearTimeout(t); res(); }, { once: true }); ws.addEventListener('error', (e) => { clearTimeout(t); rej(new Error('ws error ' + (e?.message || e?.type))); }, { once: true }); });
    ws.addEventListener('close', () => { for (const [, p] of pending) { try { p.rej(new Error('ws closed awaiting ' + p.method)); } catch (_) {} } pending.clear(); });
    const reqUrl = new Map();
    ws.addEventListener('message', (evt) => {
      const m = JSON.parse(typeof evt.data === 'string' ? evt.data : Buffer.from(evt.data).toString());
      if (m.id) { const p = pending.get(m.id); pending.delete(m.id); if (!p) return; m.error ? p.rej(new Error((p.method || '') + ': ' + m.error.message)) : p.res(m.result); return; }
      if (m.sessionId && sessionId && m.sessionId !== sessionId) return;
      const p = m.params || {}; const R = cur();
      if (m.method === 'Runtime.exceptionThrown') R.exceptions.push({ phase, text: String(p.exceptionDetails?.exception?.description || p.exceptionDetails?.text || '').slice(0, 600) });
      else if (m.method === 'Runtime.consoleAPICalled') { const txt = (p.args || []).map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 600); if (p.type === 'error') R.consoleErrors.push({ phase, text: txt }); else if (p.type === 'warning') R.consoleWarns.push({ phase, text: txt }); }
      else if (m.method === 'Log.entryAdded' && p.entry?.level === 'error') R.logErrors.push({ phase, text: (p.entry.text || '').slice(0, 250), url: (p.entry.url || '').replace(origin, '') });
      else if (m.method === 'Network.requestWillBeSent') reqUrl.set(p.requestId, p.request.url);
      else if (m.method === 'Network.responseReceived') { const r = { phase, url: (p.response?.url || '').replace(origin, ''), status: p.response?.status, mime: p.response?.mimeType, type: p.type }; R.responses.push(r); }
      else if (m.method === 'Network.loadingFailed') R.failures.push({ phase, url: (reqUrl.get(p.requestId) || '').replace(origin, ''), errorText: p.errorText, type: p.type, canceled: !!p.canceled });
    });
    const { targetId } = await cdp('Target.createTarget', { url: 'about:blank' });
    sessionId = (await cdp('Target.attachToTarget', { targetId, flatten: true })).sessionId;
    for (const d of ['Runtime', 'Page', 'Network', 'Log']) await cdp(d + '.enable');
    await cdp('Network.setCacheDisabled', { cacheDisabled: true });
    await cdp('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });

    ev = async (expression, awaitPromise = false) => { const r = await cdp('Runtime.evaluate', { expression, returnByValue: true, awaitPromise, userGesture: true }); if (r.exceptionDetails) throw new Error('page eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text) + ' :: ' + expression.slice(0, 100)); return r.result?.value; };
    api = (method, ...a) => ev(`window.__GAME_UI__.api.${method}(${a.map((x) => JSON.stringify(x)).join(',')})`, true);
    state = () => ev(`(() => { const a = window.__GAME_UI__.api; const s = a.getState(); const st = a.getStatsState ? a.getStatsState() : null; return { ready: s.ready, playing: s.playing, frame: s.frame, rows: s.rows, frameCount: s.frameCount, statsOpen: st ? st.open : null, endOpen: a.getEndState ? a.getEndState().open : null }; })()`);
    const mm = () => ev(`(() => { const s = window.__GAME_UI__.api.getMainMenuState(); const el = document.getElementById('mainmenu'); const ico = document.getElementById('menu-open'); return { open: s.open, enabled: s.enabled, visible: !!(el && !el.hidden), loaded: s.loaded, fonts: s.fonts, fontReady: s.fontReady, focus: s.focus, hover: s.hover, iconPE: ico ? getComputedStyle(ico).pointerEvents : null, iconCursor: ico ? getComputedStyle(ico).cursor : null, items: Array.from(document.querySelectorAll('#mm-items .mm-item')).map(b => ({ act: b.dataset.act, hidden: b.hidden, w: b.style.width, h: b.style.height })) }; })()`);
    shot = async (name) => { let prev = null; for (let i = 0; i < 6; i++) { const s = await cdp('Page.captureScreenshot', { format: 'png' }); const b = Buffer.from(s.data, 'base64'); if (prev && prev.equals(b)) { prev = b; break; } prev = b; await sleep(450); } const f = path.join(SHOTS, name); fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, prev); const h = shaBuf(prev); cur().screenshots = cur().screenshots || []; cur().screenshots.push({ name: path.basename(name), bytes: prev.length, sha256: h }); return { file: 'shots/' + name, bytes: prev.length, sha256: h }; };
    waitFor = async (fn, timeout = 8000, label = 'condition') => { const t = Date.now(); let le = null; while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { le = e; } await sleep(120); } throw new Error('timeout ' + label + (le ? ': ' + le.message : '')); };
    mouseClick = async (x, y) => { await cdp('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y, button: 'none', buttons: 0 }); await sleep(80); await cdp('Input.dispatchMouseEvent', { type: 'mousePressed', x, y, button: 'left', buttons: 1, clickCount: 1 }); await sleep(45); await cdp('Input.dispatchMouseEvent', { type: 'mouseReleased', x, y, button: 'left', buttons: 0, clickCount: 1 }); await sleep(160); };

    const boot = async (label, rel, appFile) => {
      runName = label; phase = label + ':boot';
      if (transport) { try { transport.close(); } catch (_) {} transport = null; }
      transport = await startTransport({ GUI, upPort, app: appFile, snap: PUBLIC });
      origin = transport.origin;
      await cdp('Page.navigate', { url: origin + rel });
      await waitFor(async () => { const s = await ev('window.__GAME_UI__ && window.__GAME_UI__.api ? window.__GAME_UI__.api.getState() : null'); if (s && s.ready) return s; if (s && s.errors) throw new Error('page error ' + JSON.stringify(s.errors)); return null; }, 180000, 'ready ' + label);
      // wait fonts + assets quiet (same stable-wait as R25 probe)
      let fw = null; const tw = Date.now();
      while (Date.now() - tw < 120000) { try { fw = await ev(`(() => ({ l: !!(window.UIFonts && window.UIFonts.isLoaded && window.UIFonts.isLoaded()), s: window.UIFonts && window.UIFonts.stats ? window.UIFonts.stats() : null }))()`); } catch (_) { fw = null; } if (fw && fw.l && fw.s && fw.s.pages === 6 && fw.s.totalPages === 6 && fw.s.decodes === 6) break; await sleep(400); }
      await api('waitAssets', 20000);
      { const tq = Date.now(); let last = '', stable = 0; while (Date.now() - tq < 20000) { let q = ''; try { q = await ev(`(() => { const a = window.__GAME_UI__.api.getState().ap; return JSON.stringify([a.inflight, a.queued, a.loadedImgs, a.loadedMeta]); })()`); } catch (_) { break; } if (q === last) { stable += 400; if (stable >= 1600) break; } else { stable = 0; last = q; } await sleep(400); } }
      await sleep(900);
      if (await state().then((s) => s.playing)) { await api('pause'); await sleep(200); }
      cur().boot = await state();
      return { fonts: fw };
    };

    // ---------------- A. candidate, default URL (no query) — MEN-06 requirement
    runName = 'cand-default'; phase = 'cand-default:boot';
    await boot('cand-default', '/', path.join(CAND, 'app.js'));
    let s = await state(), m = await mm();
    check('cand default boot: ready, frame 0, not playing, 9487 frames', s.ready && s.frame === 0 && s.playing === false && s.frameCount === 9487, s);
    check('cand default: MM enabled', m.enabled === true, m.enabled);
    check('cand default: panel hidden at boot (spec: no panel open at start)', m.visible === false && m.open === false, { visible: m.visible, open: m.open });
    check('cand default: menu icon entrance armed', m.iconPE === 'auto' && m.iconCursor === 'pointer', { pe: m.iconPE, cursor: m.iconCursor });
    check('cand default: 7 item hit areas exist', m.items.length === 7, m.items.map((i) => i.act).join(','));
    let sh = await shot('cand-default-boot.png'); report.runs['cand-default'].bootShot = sh;

    phase = 'cand-default:F10-open';
    await keyPress('F10');
    await waitFor(async () => { const q = await mm(); return q.open && q.visible && q.loaded && q.fontReady && q.fonts; }, 30000, 'menu open after F10');
    m = await mm();
    check('cand default: F10 opens menu (open+visible+loaded+fonts)', m.open && m.visible && m.loaded && m.fonts && m.fontReady === true, m);
    check('cand default: playing false while menu open', (await state()).playing === false, await state());
    check('cand default: focus starts on first visible row', m.focus === 0, m.focus);
    sh = await shot('cand-default-open-F10.png'); report.runs['cand-default'].f10Shot = sh;

    phase = 'cand-default:Esc-close';
    await keyPress('Escape');
    await waitFor(async () => { const q = await mm(); return !q.open && !q.visible; }, 5000, 'menu closed after Esc');
    m = await mm();
    check('cand default: Esc closes open menu', !m.open && !m.visible, m);

    phase = 'cand-default:Esc-open';
    await keyPress('Escape');
    await waitFor(async () => { const q = await mm(); return q.open && q.visible; }, 5000, 'menu open after Esc');
    m = await mm();
    check('cand default: Esc opens menu (spec: Esc and menu icon are the two entries)', m.open && m.visible, m);
    await keyPress('Escape'); await waitFor(async () => !(await mm()).open, 5000, 'closed again');

    phase = 'cand-default:icon-open';
    const ico = await ev(`(() => { const r = document.getElementById('menu-open').getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2, w: r.width, h: r.height }; })()`);
    report.runs['cand-default'].iconRect = ico;
    await mouseClick(ico.x, ico.y);
    await waitFor(async () => { const q = await mm(); return q.open && q.visible; }, 5000, 'menu open after icon click');
    m = await mm();
    check('cand default: menu icon click opens menu', m.open && m.visible, { ico, open: m.open });
    sh = await shot('cand-default-open-icon.png'); report.runs['cand-default'].iconShot = sh;

    phase = 'cand-default:F10-close';
    await keyPress('F10');
    await waitFor(async () => !(await mm()).open, 5000, 'menu closed after F10');
    m = await mm();
    check('cand default: F10 closes open menu', !m.open && !m.visible, m);

    // operate a row: open via F10, ArrowDown -> focus 1 (stats), Enter activates stats
    phase = 'cand-default:operate';
    await keyPress('F10'); await waitFor(async () => (await mm()).open, 5000, 'reopen');
    await keyPress('ArrowDown');
    m = await mm();
    check('cand default: ArrowDown moves focus to stats row (index 1)', m.focus === 1, m.focus);
    await keyPress('Enter');
    await waitFor(async () => { const q = await state(); return q.statsOpen === true; }, 15000, 'stats open after Enter on stats row');
    s = await state(); m = await mm();
    check('cand default: Enter on stats row opens stats screen and closes menu', s.statsOpen === true && !m.open, { statsOpen: s.statsOpen, mmOpen: m.open });
    await waitFor(async () => { const l = await ev(`document.querySelectorAll('#stats-hotspots button').length`); return l > 0; }, 15000, 'stats hotspots');
    sh = await shot('cand-default-stats-from-menu.png'); report.runs['cand-default'].statsShot = sh;
    await api('closeStats'); await sleep(400);
    check('cand default: stats closed again', (await state()).statsOpen === false, await state());

    // cancel row returns and resumes nothing-to-resume; Esc closes with resume semantics tested via playing state
    phase = 'cand-default:resume';
    await keyPress('F10'); await waitFor(async () => (await mm()).open, 5000, 'reopen for resume test');
    await api("play"); await sleep(500);
    const before = await state();
    await keyPress('Escape'); await waitFor(async () => !(await mm()).open, 5000, 'close after play');
    await sleep(300); const after = await state();
    report.runs['cand-default'].resume = { before: before.playing, after: after.playing };
    report.runs['cand-default'].consoleErrors = cur().consoleErrors; report.runs['cand-default'].exceptions = cur().exceptions; report.runs['cand-default'].failures = cur().failures;
    check('cand default: no page exceptions', cur().exceptions.length === 0, cur().exceptions);
    check('cand default: no console errors', cur().consoleErrors.length === 0, cur().consoleErrors);
    check('cand default: no failed requests', cur().failures.length === 0, cur().failures);
    const errs = (cur().responses || []).filter((r) => r.status >= 400); report.runs['cand-default'].http4xx = errs;
    check('cand default: no HTTP >=400 responses', errs.length === 0, errs);
    await api("pause"); await sleep(200);

    // ---------------- B. candidate with ?mainmenu=0 kill switch
    runName = 'cand-off'; phase = 'cand-off:boot';
    await boot('cand-off', '/?mainmenu=0', path.join(CAND, 'app.js'));
    m = await mm();
    check('cand ?mainmenu=0: MM disabled', m.enabled === false, m.enabled);
    check('cand ?mainmenu=0: icon not clickable (decoration)', m.iconPE !== 'auto', m.iconPE);
    await keyPress('F10'); await sleep(300); m = await mm();
    check('cand ?mainmenu=0: F10 ignored', !m.open && !m.visible, m);
    await keyPress('Escape'); await sleep(300); m = await mm();
    check('cand ?mainmenu=0: Esc ignored', !m.open && !m.visible, m);
    sh = await shot('cand-mainmenu0.png'); report.runs['cand-off'].bootShot = sh;
    check('cand ?mainmenu=0: no exceptions', cur().exceptions.length === 0 && cur().consoleErrors.length === 0, { ex: cur().exceptions, ce: cur().consoleErrors });

    // ---------------- C. candidate with ?mainmenu=1 (old trial URL still forces on)
    runName = 'cand-on'; phase = 'cand-on:boot';
    await boot('cand-on', '/?mainmenu=1', path.join(CAND, 'app.js'));
    m = await mm();
    check('cand ?mainmenu=1: MM enabled', m.enabled === true, m.enabled);
    await keyPress('F10'); await waitFor(async () => (await mm()).open, 5000, 'open with old url');
    m = await mm();
    check('cand ?mainmenu=1: F10 opens menu', m.open && m.visible, m);
    check('cand ?mainmenu=1: no exceptions', cur().exceptions.length === 0 && cur().consoleErrors.length === 0, { ex: cur().exceptions, ce: cur().consoleErrors });

    // ---------------- D. base (public, untouched): default URL has menu disabled — the conflict being fixed
    runName = 'base-default'; phase = 'base-default:boot';
    await boot('base-default', '/', path.join(PUBLIC, 'app.js'));
    m = await mm();
    check('base default: MM disabled (R38 conflict reproduced)', m.enabled === false, m.enabled);
    await keyPress('F10'); await sleep(300); m = await mm();
    check('base default: F10 does not open menu', !m.open && !m.visible, m);
    await keyPress('Escape'); await sleep(300); m = await mm();
    check('base default: Esc does not open menu', !m.open && !m.visible, m);
    sh = await shot('base-default-boot.png'); report.runs['base-default'].bootShot = sh;

    report.verdict = report.checks.every((c) => c.ok) ? 'PASS' : 'FAIL';
  } catch (e) {
    report.error = String(e && e.stack || e);
    try { report.failureState = { phase, runName, page: await ev(`({ st: window.__GAME_UI__ ? window.__GAME_UI__.api.getState() : null, mm: window.__GAME_UI__ ? window.__GAME_UI__.api.getMainMenuState() : null })`) }; } catch (_) {}
    report.verdict = 'ERROR';
    console.error('PROBE ERROR', e);
  } finally {
    try { if (ws) ws.close(); } catch (_) {}
    try { if (chrome) chrome.kill('SIGKILL'); } catch (_) {}
    try { if (server) server.kill('SIGKILL'); } catch (_) {}
    try { if (transport) transport.close(); } catch (_) {}
    fs.mkdirSync(path.join(WORK, 'results'), { recursive: true });
    fs.writeFileSync(path.join(WORK, 'results', 'probe.json'), JSON.stringify(report, null, 2));
    console.log('verdict', report.verdict, 'checks', report.checks.length, 'failed', report.checks.filter((c) => !c.ok).length);
    try { fs.rmSync(path.join(SCRIPT_DIR, '..', 'tmp'), { recursive: true, force: true }); } catch (_) {}
  }
}
main();
