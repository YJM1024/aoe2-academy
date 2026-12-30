#!/usr/bin/env node
// W3-R25 menu-default EXTRA: second bounded run, separate from r25_probe.mjs (which covers default/armed/flag-off/flag-on/1280).
// Here: map interaction parity while the candidate default is armed (selection, pan, zoom, Space), end-prompt Esc precedence,
// then ?mainmenu=0 kill switch and 1280x720 scaled icon. Private ephemeral upstream server.mjs --port 0 (prod data read-only),
// loopback gzip transport overriding only static files. Headless Chrome only. Output: evidence/r25-extra.json + shots/*.png
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { spawn, execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { startTransport, staticRoots } from '../../w5-r22-hud-gate/scripts/transport.mjs';

for (const k of ['http_proxy', 'HTTP_PROXY', 'https_proxy', 'HTTPS_PROXY', 'all_proxy', 'ALL_PROXY', 'NODE_USE_ENV_PROXY']) delete process.env[k];
process.env.NO_PROXY = process.env.no_proxy = '127.0.0.1,localhost';

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(SCRIPT_DIR, '..');
const GUI = path.resolve(WORK, '..', '..');
const BASE = path.join(WORK, 'base');
const CAND = path.join(WORK, 'candidate', 'public');
const SHOTS = path.join(WORK, 'evidence', 'shots');
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const sha = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const shaBuf = (b) => crypto.createHash('sha256').update(b).digest('hex');

const report = { schema: 'w3-r25-menu-default/extra/1', generatedAt: new Date().toISOString(), checks: [], runs: {} };
const check = (name, ok, detail = '') => { const c = { name, ok: !!ok, detail: String(typeof detail === 'string' ? detail : JSON.stringify(detail)).slice(0, 1600) }; report.checks.push(c); console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}  [${c.detail.slice(0, 300)}]`); return ok; };
let server = null, serverLog = '', upPort = 0, chrome = null, ws = null, sessionId = null, nextId = 1, pending = new Map(), profileDir = '', transport = null, origin = '';
let ev, api, state, shot, mouseClick, mouseMove, keyPress, waitFor, runName = 'init', phase = 'init';
const cur = () => { if (!report.runs[runName]) report.runs[runName] = { responses: [], failures: [], consoleErrors: [], consoleWarns: [], logErrors: [], exceptions: [], screenshots: [] }; return report.runs[runName]; };
function cdp(method, params = {}) { return new Promise((res, rej) => { if (!ws || ws.readyState !== 1) return rej(new Error('cdp ws not open (' + method + ')')); const id = nextId++; const ms = method === 'Page.navigate' ? 150000 : 120000; const timer = setTimeout(() => { if (pending.has(id)) pending.delete(id); rej(new Error('cdp timeout ' + ms + 'ms: ' + method)); }, ms); const done = (fn) => (v) => { clearTimeout(timer); fn(v); }; pending.set(id, { res: done(res), rej: done(rej), method }); ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) })); }); }
const KEYS = { Escape: ['Escape', 27, 53], ' ': ['Space', 32, 49], r: ['KeyR', 82, 15] };
keyPress = async (k, modifiers = 0) => { const [code, vk, nvk] = KEYS[k]; const extra = (k === ' ' || k === 'r') ? { text: k, unmodifiedText: k } : {}; await cdp('Input.dispatchKeyEvent', { type: 'keyDown', key: k, code, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: nvk, modifiers, ...extra }); await cdp('Input.dispatchKeyEvent', { type: 'keyUp', key: k, code, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: nvk, modifiers }); await sleep(90); };

async function main() {
  try {
    for (const f of ['app.js', 'app.css', 'index.html', 'ui-fonts.js']) { report['base:' + f] = sha(path.join(BASE, f)); report['candidate:' + f] = sha(path.join(CAND, f)); }
    server = spawn(process.execPath, ['--max-old-space-size=320', path.join(GUI, 'server.mjs'), '--port', '0'], { cwd: GUI, stdio: ['ignore', 'pipe', 'pipe'] });
    server.stdout.on('data', (d) => { serverLog += d.toString(); const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(serverLog); if (m && !upPort) upPort = Number(m[1]); });
    server.stderr.on('data', (d) => { serverLog += d.toString(); });
    const waitLocal = async (fn, timeout, label) => { const t = Date.now(); let last = null; while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { last = e; } await sleep(150); } throw new Error('timeout ' + label + (last ? ': ' + last.message : '')); };
    await waitLocal(() => upPort > 0, 20000, 'upstream port');
    report.upstream = { pid: server.pid, port: upPort };
    const tmp = path.join(WORK, 'tmp', 'chrome-r25x'); fs.mkdirSync(tmp, { recursive: true });
    profileDir = path.join(tmp, 'prof-' + Date.now()); fs.mkdirSync(profileDir, { recursive: true });
    const env = { ...process.env }; for (const k of Object.keys(env)) if (/proxy/i.test(k)) delete env[k]; env.NO_PROXY = env.no_proxy = '127.0.0.1,localhost';
    chrome = spawn(CHROME, ['--headless=new', '--no-proxy-server', '--disable-gpu', '--no-first-run', '--no-default-browser-check', '--hide-scrollbars', '--mute-audio', '--autoplay-policy=no-user-gesture-required', '--password-store=basic', '--use-mock-keychain', '--window-size=1920,1080', '--force-device-scale-factor=1', '--remote-debugging-port=0', '--user-data-dir=' + profileDir, 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'], env });
    chrome.stderr.on('data', () => {});
    const devFile = path.join(profileDir, 'DevToolsActivePort');
    const dev = await waitLocal(() => { if (!fs.existsSync(devFile)) return null; const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); return l.length >= 2 ? { port: +l[0], path: l[1] } : null; }, 25000, 'DevToolsActivePort');
    report.chromePid = chrome.pid; report.headless = true;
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
      else if (m.method === 'Network.requestWillBeSent') reqUrl.set(p.requestId, p.request.url);
      else if (m.method === 'Network.responseReceived') R.responses.push({ phase, url: (p.response?.url || '').replace(origin, ''), status: p.response?.status, mime: p.response?.mimeType, type: p.type });
      else if (m.method === 'Network.loadingFailed') R.failures.push({ phase, url: (reqUrl.get(p.requestId) || '').replace(origin, ''), errorText: p.errorText, type: p.type, canceled: !!p.canceled });
    });
    const { targetId } = await cdp('Target.createTarget', { url: 'about:blank' });
    sessionId = (await cdp('Target.attachToTarget', { targetId, flatten: true })).sessionId;
    for (const d of ['Runtime', 'Page', 'Network']) await cdp(d + '.enable');
    await cdp('Network.setCacheDisabled', { cacheDisabled: true });
    await cdp('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
    ev = async (expression, awaitPromise = false) => { const r = await cdp('Runtime.evaluate', { expression, returnByValue: true, awaitPromise, userGesture: true }); if (r.exceptionDetails) throw new Error('page eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text) + ' :: ' + expression.slice(0, 100)); return r.result?.value; };
    api = (method, ...a) => ev(`window.__GAME_UI__.api.${method}(${a.map((x) => JSON.stringify(x)).join(',')})`, true);
    state = () => ev(`(() => { const s = window.__GAME_UI__.api.getState(); return { ready: s.ready, playing: s.playing, speed: s.speed, frame: s.frame, dataFrame: s.dataFrame, rows: s.rows, renders: s.renders, errors: s.errors || null, statsOpen: s.statsOpen, endOpen: s.endOpen, selectedId: s.selectedId, cam: s.cam && s.cam.cam, cameraManual: !!(s.cam && s.cam.manual) }; })()`);
    shot = async (name, opts = {}) => { let prev = null, tries = 0; for (; tries < (opts.tries || 6); tries++) { const s = await cdp('Page.captureScreenshot', { format: 'png' }); const b = Buffer.from(s.data, 'base64'); if (prev && prev.equals(b)) { prev = b; tries++; break; } prev = b; await sleep(opts.gapMs || 500); } const b = prev; const f = path.join(SHOTS, name); fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, b); const h = shaBuf(b); cur().screenshots.push({ name, bytes: b.length, sha256: h, stableTries: tries }); return { file: path.relative(WORK, f), bytes: b.length, sha256: h, stableTries: tries }; };
    waitFor = async (fn, timeout = 8000, label = 'condition') => { const t = Date.now(); let le = null; while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { le = e; } await sleep(120); } throw new Error('timeout ' + label + (le ? ': ' + le.message : '')); };
    mouseMove = async (x, y) => { await cdp('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y, button: 'none', buttons: 0 }); await sleep(90); };
    mouseClick = async (x, y) => { await mouseMove(x, y); await cdp('Input.dispatchMouseEvent', { type: 'mousePressed', x, y, button: 'left', buttons: 1, clickCount: 1 }); await sleep(45); await cdp('Input.dispatchMouseEvent', { type: 'mouseReleased', x, y, button: 'left', buttons: 0, clickCount: 1 }); await sleep(140); };
    const menuState = () => ev('window.__GAME_UI__.api.getMainMenuState()');
    const boot = async (rel, label, snapshot) => {
      runName = label; report.runs[label] = report.runs[label] || { responses: [], failures: [], consoleErrors: [], consoleWarns: [], logErrors: [], exceptions: [], screenshots: [] };
      if (transport) { try { transport.close(); } catch (_) {} transport = null; }
      transport = await startTransport({ GUI, upPort, app: path.join(snapshot, 'app.js'), snap: snapshot, roots: staticRoots(GUI).concat(snapshot === CAND ? [['/mainmenu/', path.join(CAND, 'mainmenu')]] : []) });
      origin = transport.origin; phase = label + ':boot';
      await cdp('Page.navigate', { url: origin + rel });
      await waitFor(async () => { const s = await ev('window.__GAME_UI__ && window.__GAME_UI__.api ? window.__GAME_UI__.api.getState() : null'); if (s && s.ready) return s; if (s && s.errors) throw new Error('page error ' + JSON.stringify(s.errors)); return null; }, 180000, 'ready ' + label);
      const tf = Date.now(); let fw = null;
      while (Date.now() - tf < 180000) { try { fw = await ev(`(() => ({ l: !!(window.UIFonts && window.UIFonts.isLoaded && window.UIFonts.isLoaded()), s: window.UIFonts && window.UIFonts.stats ? window.UIFonts.stats() : null }))()`); } catch (_) { fw = null; } if (fw && fw.l && fw.s && fw.s.pages === 6 && fw.s.totalPages === 6 && fw.s.decodes === 6) break; await sleep(400); }
      await api('waitAssets', 30000); await sleep(900);
      phase = label + ':ready'; return fw;
    };
    const gotoFrame = async (f) => { await api('seekFrame', f); await api('waitAssets', 25000); await sleep(1800); };

    // ============ 1. CANDIDATE default: map interaction with armed icon
    await boot('/', 'candidate-default', CAND);
    const s0 = await state(); check('CAND default ready, frame 0, paused', s0.ready && s0.frame === 0 && s0.playing === false, s0);
    await gotoFrame(3000);
    const s3 = await state(); report.runs['candidate-default'].at3000 = s3;
    const hit = await api('listHitEntities', 12);
    let clicked = null;
    if (Array.isArray(hit)) { for (const h of hit) { const c = await api('clientPointForEntity', h.id); if (!c || typeof c.x !== 'number') continue; await mouseClick(c.x, c.y); await sleep(500); const s = await state(); if (s.selectedId != null) { clicked = { id: s.selectedId, at: { x: c.x, y: c.y }, topmost: c.topmostId }; break; } } }
    report.runs['candidate-default'].mapClick = clicked;
    check('CAND default: real mouse click on the map still selects an entity (R24 selection path intact with the armed icon and hidden overlay)', s3.frame === 3000 && clicked !== null && clicked.id != null, clicked || { hitCount: Array.isArray(hit) ? hit.length : null });
    const camA = await api('getCameraState'); await cdp('Input.dispatchMouseEvent', { type: 'mouseWheel', x: 700, y: 520, deltaX: 0, deltaY: 180 }); await sleep(600); const camB = await api('getCameraState');
    check('CAND default: wheel over the map still zooms the camera when the menu is closed', JSON.stringify(camA) !== JSON.stringify(camB), { a: JSON.stringify(camA).slice(0, 100), b: JSON.stringify(camB).slice(0, 100) });
    const camC = await api('getCameraState'); await cdp('Input.dispatchMouseEvent', { type: 'mousePressed', x: 700, y: 500, button: 'left', buttons: 1, clickCount: 1 }); await mouseMove(760, 540); await mouseMove(820, 580); await cdp('Input.dispatchMouseEvent', { type: 'mouseReleased', x: 820, y: 580, button: 'left', buttons: 0, clickCount: 1 }); await sleep(400); const camD = await api('getCameraState');
    check('CAND default: left-drag on the map still pans the camera', JSON.stringify(camC) !== JSON.stringify(camD), { c: JSON.stringify(camC).slice(0, 80), d: JSON.stringify(camD).slice(0, 80) });
    await keyPress(' '); await sleep(700); const p1 = await state(); await keyPress(' '); await sleep(400); const p2 = await state();
    check('CAND default: Space still toggles playback when the menu is closed', p1.playing === true && p2.playing === false, { after1: p1.playing, after2: p2.playing });
    await api('pause'); await sleep(200);

    // end-of-replay Esc precedence: with the end prompt open, Esc closes the prompt only, second Esc opens the menu
    await gotoFrame(9486);
    await api('openEndPrompt'); await sleep(700);
    const e0 = await api('getEndState'); await keyPress('Escape'); await sleep(500); const e1 = await api('getEndState'); const m1 = await menuState();
    await keyPress('Escape'); await sleep(800); const m2 = await menuState();
    report.runs['candidate-default'].endPriority = { end0: e0.open, end1: e1.open, menuAfterEsc1: m1.open, menuAfterEsc2: m2.open };
    check('CAND default: with the end prompt open, Esc #1 closes the prompt only (R24 precedence), Esc #2 opens the menu', e0.open === true && e1.open === false && m1.open === false && m2.open === true, report.runs['candidate-default'].endPriority);
    await keyPress('Escape'); await sleep(400);

    // ============ 2. BASE R24 control on the same map/selection flow
    await boot('/', 'base', BASE);
    await gotoFrame(3000);
    const bhit = await api('listHitEntities', 12); let bclicked = null;
    if (Array.isArray(bhit)) { for (const h of bhit) { const c = await api('clientPointForEntity', h.id); if (!c || typeof c.x !== 'number') continue; await mouseClick(c.x, c.y); await sleep(500); const s = await state(); if (s.selectedId != null) { bclicked = { id: s.selectedId, at: { x: c.x, y: c.y } }; break; } } }
    report.runs.base.mapClick = bclicked;
    check('BASE R24 control: same real map click selects the same entity (selection path parity)', bclicked !== null && clicked !== null && bclicked.id === clicked.id, { base: bclicked, cand: clicked });
    await keyPress('Escape'); await sleep(500); const be = await menuState();
    check('BASE R24 control: Esc is a complete no-op (no menu API → getMainMenuState undefined)', be === undefined || (be && be.open === false && be.enabled === undefined), { type: typeof be });

    // ============ 3. ?mainmenu=0 kill switch (full inert)
    await boot('/?mainmenu=0', 'candidate-mainmenu0', CAND);
    const init = await ev(`(() => { const ic = document.querySelector('#menu-open'); const cs = getComputedStyle(ic); const ms = window.__GAME_UI__.api.getMainMenuState(); return { hidden: document.querySelector('#mainmenu').hidden, mmOpen: !!window.__GAME_UI__.state.mmOpen, enabled: ms.enabled, pe: cs.pointerEvents, cursor: cs.cursor, title: ic.title, inlinePE: ic.style.pointerEvents, hit: (() => { const e = document.elementFromPoint(1878.5, 28); return e ? (e.id || e.tagName) : null; })(), mainReqs: performance.getEntriesByType('resource').filter((e) => e.name.includes('/mainmenu/')).length }; })()`);
    report.runs['candidate-mainmenu0'].initial = init;
    check('?mainmenu=0: fully inert — enabled=false, menu hidden, icon keeps pointer-events:none + decoration title, hit at icon is not #menu-open', init.enabled === false && init.hidden === true && init.mmOpen === false && init.pe === 'none' && init.title === '菜单（装饰）' && init.inlinePE === '' && init.hit !== 'menu-open', init);
    const s00 = await shot('cand-mainmenu0-f0.png'); report.runs['candidate-mainmenu0'].f0 = s00;
    const baseF0 = path.join(SHOTS, 'base-f0.png'); const bsha = fs.existsSync(baseF0) ? sha(baseF0) : null;
    check('?mainmenu=0: f0 screenshot byte-identical to R24 base-f0.png', bsha !== null && s00.sha256 === bsha, { cand: s00.sha256.slice(0, 16), base: String(bsha).slice(0, 16) });
    await mouseClick(1878.5, 28); await sleep(500); const a1 = await menuState();
    await keyPress('Escape'); await sleep(500); const a2 = await menuState();
    const byApi = await api('openMainMenu'); const byAct = await api('mainMenuAct', 'stats'); const a3 = await menuState();
    report.runs['candidate-mainmenu0'].inert = { afterClick: a1.open, afterEsc: a2.open, byApi: { open: byApi.open, enabled: byApi.enabled, visible: byApi.visible }, afterAct: { open: a3.open, enabled: a3.enabled }, statsOpen: await ev('window.__GAME_UI__.state.statsOpen') };
    check('?mainmenu=0: real icon click and Esc do nothing; api.openMainMenu/mainMenuAct are no-ops, stats not opened, menu stays hidden', a1.open === false && a2.open === false && byApi.open === false && byApi.enabled === false && byApi.visible === false && a3.open === false && a3.enabled === false && report.runs['candidate-mainmenu0'].inert.statsOpen === false, report.runs['candidate-mainmenu0'].inert);
    check('?mainmenu=0: no /mainmenu/ request, fonts unchanged, no exceptions/console.error', init.mainReqs === 0 && report.runs['candidate-mainmenu0'].exceptions.length === 0 && report.runs['candidate-mainmenu0'].consoleErrors.length === 0, { mainReqs: init.mainReqs, exc: report.runs['candidate-mainmenu0'].exceptions.length, ce: report.runs['candidate-mainmenu0'].consoleErrors.length });

    // ============ 4. scaled viewport 1280x720: icon still clickable at its scaled center
    await cdp('Emulation.setDeviceMetricsOverride', { width: 1280, height: 720, deviceScaleFactor: 1, mobile: false });
    await boot('/', 'candidate-scaled-1280', CAND);
    const rect = await ev(`(() => { const r = document.querySelector('#menu-open').getBoundingClientRect(); return { x: r.x, y: r.y, w: r.width, h: r.height, cx: r.x + r.width / 2, cy: r.y + r.height / 2, hit: (() => { const e = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2); return e ? (e.id || e.tagName) : null; })() }; })()`);
    await mouseClick(rect.cx, rect.cy); await sleep(1100); const ms = await menuState();
    report.runs['candidate-scaled-1280'].rect = rect; report.runs['candidate-scaled-1280'].menu = { open: ms.open, visible: ms.visible, loaded: ms.loaded, fontReady: ms.fontReady };
    check('1280x720: the stage scales the icon (rect ≈ 21.3px); real click at its scaled center still opens the menu', Math.abs(rect.w - 32 * 1280 / 1920) < 0.01 && rect.hit === 'menu-open' && ms.open === true && ms.visible === true && ms.loaded === true, { rect, open: ms.open });
    report.runs['candidate-scaled-1280'].shot = await shot('cand-1280-menu-open.png');
    await keyPress('Escape'); await sleep(300);

    report.ok = report.checks.length > 0 && report.checks.every((c) => c.ok) && !report.fatal;
  } catch (e) {
    report.fatal = String(e?.stack || e); console.error('EXTRA ERROR:', e?.stack || e); check('extra probe completed without fatal error', false, String(e?.message || e).slice(0, 600));
  } finally {
    try { if (ws) await Promise.race([cdp('Browser.close'), sleep(1500)]); } catch (_) {}
    try { ws?.close(); } catch (_) {}
    if (chrome) { const t = Date.now(); while (chrome.exitCode === null && chrome.signalCode === null && Date.now() - t < 5000) await sleep(150); if (chrome.exitCode === null && chrome.signalCode === null) { try { chrome.kill('SIGTERM'); } catch (_) {} await sleep(800); if (chrome.exitCode === null && chrome.signalCode === null) { try { chrome.kill('SIGKILL'); } catch (_) {} } } }
    try { const out = execFileSync('ps', ['-axo', 'pid=,command='], { encoding: 'utf8' }); for (const l of out.split('\n')) { if (!profileDir || !l.includes(profileDir) || l.includes('ps -axo')) continue; const pid = Number(l.trim().split(/\s+/)[0]); if (pid && pid !== server?.pid) { try { process.kill(pid, 'SIGKILL'); } catch (_) {} } } } catch (_) {}
    try { server?.kill('SIGKILL'); } catch (_) {}
    try { transport?.close(); } catch (_) {}
    report.generatedAtEnd = new Date().toISOString();
    report.ok = report.checks.length > 0 && report.checks.every((c) => c.ok) && !report.fatal;
    fs.mkdirSync(path.join(WORK, 'evidence'), { recursive: true });
    fs.writeFileSync(path.join(WORK, 'evidence', 'r25-extra.json'), JSON.stringify(report, null, 2));
    console.log('SUMMARY', report.checks.filter((c) => c.ok).length + '/' + report.checks.length, 'ok=' + report.ok);
    process.exit(report.ok ? 0 : 1);
  }
}
main();
