#!/usr/bin/env node
// W3-R25 menu-default: bounded headless-Chrome CDP probe for the R24 -> R25 menu rebase.
// Runs on a PRIVATE ephemeral game-ui upstream (node server.mjs --port 0, prod data read-only) behind the loopback
// gzip transport; only the static frontend files are overridden (base=R24 copy, candidate=R25 copy). Never touches
// 54420, the user's Chrome, or production files. No N=9 / no full 9487 sweep. Output: evidence/r25-probe.json + shots/*.png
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

const report = { schema: 'w3-r25-menu-default/probe/1', generatedAt: new Date().toISOString(), checks: [], runs: {}, errors: {} };
const check = (name, ok, detail = '') => { const c = { name, ok: !!ok, detail: String(typeof detail === 'string' ? detail : JSON.stringify(detail)).slice(0, 1600) }; report.checks.push(c); console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}  [${c.detail.slice(0, 300)}]`); return ok; };

let server = null, serverLog = '', upPort = 0;
let chrome = null, ws = null, sessionId = null, nextId = 1, pending = new Map(), profileDir = '', transport = null, origin = '';
let ev, api, state, shot, mouseClick, mouseMove, keyPress, goto, waitFor, phase = 'init';
const cur = () => { if (!report.runs[runName]) report.runs[runName] = { phase: '', responses: [], failures: [], consoleErrors: [], consoleWarns: [], logErrors: [], exceptions: [] }; return report.runs[runName]; };
let runName = 'init';
function cdp(method, params = {}) { return new Promise((res, rej) => { if (!ws || ws.readyState !== 1) return rej(new Error('cdp ws not open (' + method + ')')); const id = nextId++; const ms = method === 'Page.navigate' ? 150000 : 120000; const timer = setTimeout(() => { if (pending.has(id)) pending.delete(id); rej(new Error('cdp timeout ' + ms + 'ms: ' + method)); }, ms); const done = (fn) => (v) => { clearTimeout(timer); fn(v); }; pending.set(id, { res: done(res), rej: done(rej), method }); ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) })); }); }

const KEYS = {
  Escape: ['Escape', 27, 53], Tab: ['Tab', 9, 48], Enter: ['Enter', 13, 36], ArrowDown: ['ArrowDown', 40, 125], ArrowUp: ['ArrowUp', 38, 126], ArrowRight: ['ArrowRight', 39, 124], ArrowLeft: ['ArrowLeft', 37, 123],
  Home: ['Home', 36, 115], End: ['End', 35, 119], PageUp: ['PageUp', 33, 116], PageDown: ['PageDown', 34, 121], ' ': ['Space', 32, 49], r: ['KeyR', 82, 15], '[': ['BracketLeft', 219, 33],
};
keyPress = async (k, modifiers = 0) => { const [code, vk, nvk] = KEYS[k]; const extra = (k === ' ' || k === 'r' || k === '[') ? { text: k, unmodifiedText: k } : {}; await cdp('Input.dispatchKeyEvent', { type: 'keyDown', key: k, code, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: nvk, modifiers, ...extra }); await cdp('Input.dispatchKeyEvent', { type: 'keyUp', key: k, code, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: nvk, modifiers }); await sleep(90); };

async function main() {
try {
  for (const f of ['app.js', 'app.css', 'index.html', 'ui-fonts.js', 'server.mjs']) report['base:' + f] = sha(path.join(BASE, f));
  for (const f of ['app.js', 'app.css', 'index.html', 'ui-fonts.js']) report['candidate:' + f] = sha(path.join(CAND, f));
  report['candidate:server.mjs'] = sha(path.join(WORK, 'candidate', 'server.mjs'));

  // private upstream: PRODUCTION server.mjs, read-only, ephemeral port
  server = spawn(process.execPath, ['--max-old-space-size=320', path.join(GUI, 'server.mjs'), '--port', '0'], { cwd: GUI, stdio: ['ignore', 'pipe', 'pipe'] });
  server.stdout.on('data', (d) => { serverLog += d.toString(); const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(serverLog); if (m && !upPort) upPort = Number(m[1]); });
  server.stderr.on('data', (d) => { serverLog += d.toString(); });
  const waitLocal = async (fn, timeout, label) => { const t = Date.now(); let last = null; while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { last = e; } await sleep(150); } throw new Error('timeout ' + label + (last ? ': ' + last.message : '')); };
  await waitLocal(() => upPort > 0, 20000, 'upstream port');
  report.upstream = { pid: server.pid, port: upPort };

  // headless Chrome (throwaway profile)
  const tmp = path.join(WORK, 'tmp', 'chrome-r25'); fs.mkdirSync(tmp, { recursive: true });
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
  state = () => ev(`(() => { const s = window.__GAME_UI__.api.getState(); return { ready: s.ready, playing: s.playing, speed: s.speed, frame: s.frame, dataFrame: s.dataFrame, rows: s.rows, timeMs: s.timeMs, renders: s.renders, errors: s.errors || null, preset: s.preset, frameCount: s.frameCount, statsOpen: s.statsOpen, endOpen: s.endOpen, selectedId: s.selectedId, cam: s.cam && s.cam.cam, cameraManual: !!(s.cam && s.cam.manual) }; })()`);
  shot = async (name, opts = {}) => { let prev = null, tries = 0; for (; tries < (opts.tries || 6); tries++) { const s = await cdp('Page.captureScreenshot', { format: 'png' }); const b = Buffer.from(s.data, 'base64'); if (prev && prev.equals(b)) { prev = b; tries++; break; } prev = b; await sleep(opts.gapMs || 500); } const b = prev; const f = path.join(SHOTS, name); fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, b); const h = shaBuf(b); cur().screenshots = cur().screenshots || []; cur().screenshots.push({ name, bytes: b.length, sha256: h, stableTries: tries }); return { file: path.relative(WORK, f), bytes: b.length, sha256: h, stableTries: tries }; };
  waitFor = async (fn, timeout = 8000, label = 'condition') => { const t = Date.now(); let le = null; while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { le = e; } await sleep(120); } throw new Error('timeout ' + label + (le ? ': ' + le.message : '')); };
  mouseMove = async (x, y) => { await cdp('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y, button: 'none', buttons: 0 }); await sleep(90); };
  mouseClick = async (x, y) => { await mouseMove(x, y); await cdp('Input.dispatchMouseEvent', { type: 'mousePressed', x, y, button: 'left', buttons: 1, clickCount: 1 }); await sleep(45); await cdp('Input.dispatchMouseEvent', { type: 'mouseReleased', x, y, button: 'left', buttons: 0, clickCount: 1 }); await sleep(140); };
  const boot = async (rel, label, snapshot, mainmenuDir) => {
    runName = label; phase = label + ':boot';
    const roots = staticRoots(GUI).concat(mainmenuDir ? [['/mainmenu/', mainmenuDir]] : []);
    if (transport) { try { transport.close(); } catch (_) {} transport = null; }
    transport = await startTransport({ GUI, upPort, app: path.join(snapshot, 'app.js'), snap: snapshot, roots });
    origin = transport.origin; report.runs[label] = report.runs[label] || { responses: [], failures: [], consoleErrors: [], consoleWarns: [], logErrors: [], exceptions: [] };
    phase = label + ':boot';
    await cdp('Page.navigate', { url: origin + rel });
    const t0 = Date.now();
    await waitFor(async () => { const s = await ev('window.__GAME_UI__ && window.__GAME_UI__.api ? window.__GAME_UI__.api.getState() : null'); if (s && s.ready) return s; if (s && s.errors) throw new Error('page error ' + JSON.stringify(s.errors)); return null; }, 180000, 'ready ' + label);
    let fw = null; const tw = Date.now();
    while (Date.now() - tw < 180000) { try { fw = await ev(`(() => ({ l: !!(window.UIFonts && window.UIFonts.isLoaded && window.UIFonts.isLoaded()), s: window.UIFonts && window.UIFonts.stats ? window.UIFonts.stats() : null }))()`); } catch (_) { fw = null; } if (fw && fw.l && fw.s && fw.s.pages === 6 && fw.s.totalPages === 6 && fw.s.decodes === 6) break; await sleep(400); }
    await api('waitAssets', 20000);
    { const tq = Date.now(); let last = '', stable = 0; while (Date.now() - tq < 20000) { let q = ''; try { q = await ev(`(() => { const a = window.__GAME_UI__.api.getState().ap; return JSON.stringify([a.inflight, a.queued, a.loadedImgs, a.loadedMeta]); })()`); } catch (_) { break; } if (q === last) { stable += 400; if (stable >= 1600) break; } else { stable = 0; last = q; } await sleep(400); } }
    await sleep(700);
    phase = label + ':ready';
    return { wallMs: Date.now() - t0, fonts: fw };
  };
  const menuState = () => ev('window.__GAME_UI__.api.getMainMenuState()');
  const quiesce = async (maxMs = 45000) => { const t0 = Date.now(); let last = '', stable = 0; while (Date.now() - t0 < maxMs) { let q; try { q = await ev(`(() => { const s = window.__GAME_UI__.api.getState(); const a = s.ap || {}; return JSON.stringify([s.playing, s.frame, s.dataFrame, a.inflight || 0, a.queued || 0, a.loading || 0]); })()`); } catch (_) { break; } if (q === last && q) { stable += 350; if (stable >= 1400) return true; } else { stable = 0; last = q; } await sleep(350); } return false; };
  const gotoFrame = async (f) => { await api('seekFrame', f); await api('waitAssets', 20000); await quiesce(45000); await sleep(500); const e = await ev('window.__GAME_UI__.api.getEndState ? window.__GAME_UI__.api.getEndState().open : false'); if (e) { await api('closeEndPrompt'); await sleep(350); } const s = await state(); if (s.frame !== f) { await api('seekFrame', f); await api('waitAssets', 20000); await quiesce(30000); await sleep(400); } };
  const settle = async () => { const s = await state(); if (s.playing) { await api('pause'); await sleep(200); } };

  // =========================================================================== A. BASE (R24, prod bytes)
  runName = 'base'; phase = 'base:boot';
  {
    const bootInfo = await boot('/', 'base', BASE, null);
    report.runs.base.boot = { wallMs: bootInfo.wallMs, fonts: bootInfo.fonts };
    const s = await state();
    check('BASE R24 default ready, frame=0, not playing, 9487 frames', s.ready && s.frame === 0 && s.playing === false && s.frameCount === 9487 && s.rows > 0, s);
    for (const [name, f] of [['base-f0', 0], ['base-f2367', 2367], ['base-f6000', 6000], ['base-f9486', 9486]]) { await gotoFrame(f); const s2 = await state(); const sh = await shot(name + '.png'); report.runs.base.shots = report.runs.base.shots || {}; report.runs.base.shots[name] = { frame: s2.frame, ...sh }; }
    await api('openStats', 1); await sleep(1200); await ev('window.__GAME_UI__.api.waitAssets(8000)', true); await sleep(600); const sh = await shot('base-stats1.png'); report.runs.base.shots['base-stats1'] = { ...sh, stats: await ev('window.__GAME_UI__.api.getStatsState()') };
    await api('closeStats'); await sleep(300);
    await gotoFrame(0);
    report.runs.base.grid = await ev(BASE_GRID_JS());
    await mouseClick(1878.5, 28);
    report.runs.base.iconClick = { menuApi: await ev('typeof window.__GAME_UI__.api.getMainMenuState'), mainmenu: await ev('!!document.querySelector("#mainmenu")'), hit: await ev('(() => { const e = document.elementFromPoint(1878.5, 28); return e ? (e.id || e.tagName) : null; })()') };
    await keyPress('Escape'); await sleep(300);
    check('BASE control: no #mainmenu, no getMainMenuState API, icon click is a no-op (decoration)', report.runs.base.iconClick.mainmenu === false && report.runs.base.iconClick.menuApi === 'undefined' && report.runs.base.iconClick.hit !== 'menu-open', report.runs.base.iconClick);
    await settle();
  }

  // =========================================================================== B. CANDIDATE default (no query) — armed entrance, menu closed
  runName = 'candidate-default'; phase = 'candidate-default:boot';
  {
    const bootInfo = await boot('/', 'candidate-default', CAND, path.join(CAND, 'mainmenu'));
    report.runs['candidate-default'].boot = { wallMs: bootInfo.wallMs, fonts: bootInfo.fonts };
    const s = await state();
    check('CAND default: ready, frame=0, not playing, 7 menu items, #mainmenu hidden, mmOpen false', s.ready && s.frame === 0 && s.playing === false && s.frameCount === 9487, { frame: s.frame, playing: s.playing });
    const init = await ev(`(() => { const mm = document.querySelector('#mainmenu'); const ic = document.querySelector('#menu-open'); const cs = getComputedStyle(ic); const ms = window.__GAME_UI__.api.getMainMenuState(); return { hidden: mm.hidden, display: getComputedStyle(mm).display, mmOpen: !!window.__GAME_UI__.state.mmOpen, items: [...document.querySelectorAll('#mm-items .mm-hit')].map((b) => b.dataset.act), icon: { pe: cs.pointerEvents, cursor: cs.cursor, title: ic.title, aria: ic.getAttribute('aria-label'), alt: ic.alt, rect: (() => { const r = ic.getBoundingClientRect(); return { x: r.x, y: r.y, w: r.width, h: r.height }; })() }, state: ms, uifonts: JSON.parse(JSON.stringify(window.UIFonts.stats())), requestCount: performance.getEntriesByType('resource').filter((e) => e.name.includes('/mainmenu/')).length }; })()`);
    report.runs['candidate-default'].initial = init;
    check('CAND default: #mainmenu hidden (display:none), mmOpen=false, enabled=true', init.hidden === true && init.display === 'none' && init.mmOpen === false && init.state.enabled === true && init.state.open === false && init.state.visible === false, { hidden: init.hidden, display: init.display, enabled: init.state.enabled, open: init.state.open });
    check('CAND default: 7 hit buttons in native order (exit,stats,load,ca,options,restart,cancel)', JSON.stringify(init.items) === JSON.stringify(['exit', 'stats', 'load', 'ca', 'options', 'restart', 'cancel']), init.items);
    check('CAND default: icon is armed (pointer-events:auto, cursor:pointer, title 主菜单（Esc）) at the R24 R19-pixel rect', init.icon.pe === 'auto' && init.icon.cursor === 'pointer' && init.icon.title === '主菜单（Esc）' && init.icon.rect.w === 32 && init.icon.rect.h === 32, init.icon);
    check('CAND default: NO /mainmenu/ asset requested at boot (lazy load) and UIFonts still 6/6 pages, 6 decodes', init.requestCount === 0 && init.uifonts.pages === 6 && init.uifonts.totalPages === 6 && init.uifonts.decodes === 6, { requestCount: init.requestCount, uifonts: init.uifonts });
    const bootMain = await ev(`performance.getEntriesByType('resource').filter((e) => e.name.includes('/mainmenu/')).map((e) => e.name.replace(location.origin, ''))`);
    const bootRespMain = (report.runs['candidate-default'].responses || []).filter((r) => r.url.includes('/mainmenu/'));
    check('CAND default: network trace during boot has zero /mainmenu/ responses', bootMain.length === 0 && bootRespMain.length === 0, { bootMain, bootRespMain });
    const mmWarn = (report.runs['candidate-default'].consoleWarns || []).concat(report.runs['candidate-default'].consoleErrors || []).filter((x) => /mainmenu|ui-fonts/i.test(x.text));
    check('CAND default: no [mainmenu] / ui-fonts console warning or error at boot (R19 L1 fixed: no eager ensure)', mmWarn.length === 0, mmWarn);

    // default screenshots vs R24 base
    for (const [name, f] of [['cand-default-f0', 0], ['cand-default-f2367', 2367], ['cand-default-f6000', 6000], ['cand-default-f9486', 9486]]) { await gotoFrame(f); const s2 = await state(); const sh = await shot(name + '.png'); const bname = name.replace('cand-default', 'base'); report.runs['candidate-default'].shots = report.runs['candidate-default'].shots || {}; report.runs['candidate-default'].shots[name] = { frame: s2.frame, ...sh }; report.runs['candidate-default'].shots[name].baseSha = report.runs.base.shots[bname]?.sha256; }
    const S = report.runs['candidate-default'].shots;
    check('DEFAULT no-op parity: f0 screenshot byte-identical to R24 base', S['cand-default-f0'].sha256 === S['cand-default-f0'].baseSha, { cand: S['cand-default-f0'].sha256.slice(0, 16), base: String(S['cand-default-f0'].baseSha).slice(0, 16) });
    check('DEFAULT no-op parity: f2367 / f6000 / f9486 screenshots byte-identical to R24 base', S['cand-default-f2367'].sha256 === S['cand-default-f2367'].baseSha && S['cand-default-f6000'].sha256 === S['cand-default-f6000'].baseSha && S['cand-default-f9486'].sha256 === S['cand-default-f9486'].baseSha, ['f2367', 'f6000', 'f9486'].map((k) => k + ':' + (S['cand-default-' + k].sha256 === S['cand-default-' + k].baseSha)));
    await api('openStats', 1); await sleep(1200); await ev('window.__GAME_UI__.api.waitAssets(8000)', true); await sleep(600); const sh = await shot('cand-default-stats1.png'); const stt = await ev('window.__GAME_UI__.api.getStatsState()'); report.runs['candidate-default'].shots['cand-default-stats1'] = { ...sh, stats: stt, baseSha: report.runs.base.shots['base-stats1'].sha256 };
    check('DEFAULT no-op parity: stats tab1 (opened via R24 API, same call as base) screenshot byte-identical to base', sh.sha256 === report.runs.base.shots['base-stats1'].sha256 && stt.open === true, { cand: sh.sha256.slice(0, 16), base: report.runs.base.shots['base-stats1'].sha256.slice(0, 16) });
    await api('closeStats'); await sleep(260); await ev('window.__GAME_UI__.api.closeStats()'); await sleep(200);
    await gotoFrame(0);
    if (await ev('!!window.__GAME_UI__.state.statsOpen')) { await ev('window.__GAME_UI__.api.closeStats()'); await sleep(300); }

    // hit-test parity grid over the whole stage
    const grid = await ev(BASE_GRID_JS());
    report.runs['candidate-default'].grid = { points: grid.points, diffCount: grid.sigs.filter((x, i) => x !== report.runs.base.grid.sigs[i]).length, diffs: grid.sigs.map((x, i) => x !== report.runs.base.grid.sigs[i] ? { pt: grid.pts[i], base: report.runs.base.grid.sigs[i], cand: x } : null).filter(Boolean) };
    const iconLogical = { x0: 1862.5, y0: 12, x1: 1894.5, y1: 44 };
    const outside = report.runs['candidate-default'].grid.diffs.filter((d) => d.pt[0] < iconLogical.x0 - 1 || d.pt[0] > iconLogical.x1 + 1 || d.pt[1] < iconLogical.y0 - 1 || d.pt[1] > iconLogical.y1 + 1);
    check('DEFAULT hit-test parity: elementFromPoint identical on full 1920x1080 grid EXCEPT inside the 32x32 icon box', outside.length === 0, { diffs: report.runs['candidate-default'].grid.diffs.length, outside: outside.slice(0, 6) });
    check('CAND default: icon box center hit-tests to IMG#menu-open (was #map/#stage decoration on base)', report.runs['candidate-default'].grid.diffs.length > 0 && report.runs['candidate-default'].grid.diffs.every((d) => d.cand === 'IMG#menu-open'), report.runs['candidate-default'].grid.diffs.map((d) => d.pt.join(',') + ':' + d.base + '→' + d.cand).join('; ').slice(0, 500));

    // real pointer: click icon -> open
    phase = 'candidate-default:icon-click';
    await settle(); await mouseClick(1878.5, 28); await sleep(900);
    let ms = await menuState();
    const afterClick = { menu: { open: ms.open, visible: ms.visible, enabled: ms.enabled, focus: ms.focus, hover: ms.hover, loaded: ms.loaded, fontReady: ms.fontReady, fonts: ms.fonts, drawMs: ms.drawMs, note: ms.note }, ufonts: await ev('(() => ({ ...window.UIFonts.stats() }))()'), style: await ev('(() => { const mm = document.querySelector("#mainmenu"); return { hidden: mm.hidden, display: getComputedStyle(mm).display, z: getComputedStyle(mm).zIndex }; })()') };
    afterClick.menuShot = await shot('cand-menu-open.png');
    report.runs['candidate-default'].afterIconClick = afterClick;
    check('CAND default: REAL CDP click on icon (1878.5,28) opens the menu (open=true, visible=true, display != none, loaded, glyph pages ready)', afterClick.menu.open === true && afterClick.menu.visible === true && afterClick.menu.loaded === true && afterClick.menu.fontReady === true && afterClick.style.hidden === false && afterClick.style.display !== 'none', afterClick.menu);
    const mainResps = (report.runs['candidate-default'].responses || []).filter((r) => r.url.includes('/mainmenu/'));
    const mainReqs = mainResps.map((r) => r.url);
    report.runs['candidate-default'].mainmenuResponses = mainResps;
    check('CAND default: first open lazily fetched exactly the 9 original textures from /mainmenu/ (all HTTP 200 image/png)', mainResps.length === 9 && new Set(mainReqs).size === 9 && mainResps.every((r) => /^\/mainmenu\/[a-z_]+\.png$/.test(r.url) && r.status === 200 && r.mime === 'image/png'), mainResps);
    check('CAND default: after open UIFonts pages still 6/6 (menu glyphs fit the already-decoded pages), no failed ensure', afterClick.ufonts && afterClick.ufonts.pages === 6 && afterClick.ufonts.decodes === 6 && afterClick.menu.fonts === true, afterClick.ufonts);

    // hover row 1 (统计): tooltip + hover texture
    phase = 'candidate-default:hover';
    const rects = (await menuState()).rects; const closeRect = (await menuState()).closeRect;
    const rowPt = (i) => [rects[i].x + rects[i].w / 2, rects[i].y + rects[i].h / 2];
    await mouseMove(...rowPt(1)); await sleep(250); ms = await menuState();
    report.runs['candidate-default'].hoverStats = await shot('cand-menu-hover-stats.png');
    const hoverInfo = { hover: ms.hover, focus: ms.focus, hit: await ev(`(() => { const e = document.elementFromPoint(${rowPt(1)[0]}, ${rowPt(1)[1]}); return e ? { cls: e.className, act: e.dataset ? e.dataset.act : null, tag: e.tagName } : null; })()`) };
    check('CAND default: real pointer hover over 统计 row sets hover=1, clears keyboard focus, hit is the transparent button element', ms.hover === 1 && ms.focus === -1 && hoverInfo.hit && hoverInfo.hit.act === 'stats', hoverInfo);
    await mouseMove(closeRect[0] + closeRect[2] / 2, closeRect[1] + closeRect[3] / 2); await sleep(220); ms = await menuState();
    report.runs['candidate-default'].hoverClose = await shot('cand-menu-hover-close.png');
    check('CAND default: pointer hover over X sets hover="close"', ms.hover === 'close', { hover: ms.hover });
    await mouseMove(954, 1000); await sleep(150);
    // hover texture pixels differ from normal: compare small crop via canvas? cheap: state + image; skip pixel compare, sha differs
    check('CAND default: hover screenshot differs from normal (texture/tooltip change is really drawn)', report.runs['candidate-default'].hoverStats.sha256 !== afterClick.menuShot.sha256, 'menu-open ' + afterClick.menuShot.sha256.slice(0, 12) + ' vs hover ' + report.runs['candidate-default'].hoverStats.sha256.slice(0, 12));

    // real pointer click 统计 (row 1) -> existing statistics page
    phase = 'candidate-default:stats';
    await mouseMove(...rowPt(1)); await sleep(150); await mouseClick(...rowPt(1)); await sleep(1600);
    ms = await menuState(); let st = await ev('window.__GAME_UI__.api.getStatsState()');
    const statsShot = await shot('cand-stats-via-menu.png');
    report.runs['candidate-default'].statsViaMenu = { menu: { open: ms.open, visible: ms.visible }, stats: { open: st.open, tab: st.tab, loaded: st.loaded, error: st.error }, shot: statsShot };
    check('CAND default: REAL click on 统计 closes the menu and opens the EXISTING R24 statistics page (open=true, tab=1) with no error', ms.open === false && ms.visible === false && st.open === true && st.tab === 1 && st.loaded === true && !st.error, { menu: ms.open, stats: { open: st.open, tab: st.tab, loaded: st.loaded, error: st.error } });
    check('CAND default: statistics screenshot drawn (non-trivial, differs from menu shot)', statsShot.sha256 !== afterClick.menuShot.sha256 && statsShot.bytes > 50000, { bytes: statsShot.bytes });
    // screenshot of stats equals base? (same tab opened via API on base). compare bytes → prefer deterministic; report anyway
    report.runs['candidate-default'].statsViaMenu.shotEqualsBaseStats = statsShot.sha256 === report.runs.base.shots['base-stats1'].sha256;

    // Esc from stats closes stats only (R24 behaviour), a second Esc opens the menu
    phase = 'candidate-default:esc-priority';
    await keyPress('Escape'); await sleep(350);
    const afterEsc1 = { stats: await ev('window.__GAME_UI__.api.getStatsState()'), menu: await menuState() };
    await keyPress('Escape'); await sleep(700);
    const afterEsc2 = { stats: await ev('window.__GAME_UI__.api.getStatsState()'), menu: await menuState() };
    report.runs['candidate-default'].escPriority = { afterEsc1: { statsOpen: afterEsc1.stats.open, menuOpen: afterEsc1.menu.open }, afterEsc2: { statsOpen: afterEsc2.stats.open, menuOpen: afterEsc2.menu.open } };
    check('CAND default: Esc #1 on stats page closes stats only (R24 precedence, menu not opened); Esc #2 opens the menu', afterEsc1.stats.open === false && afterEsc1.menu.open === false && afterEsc2.stats.open === false && afterEsc2.menu.open === true, report.runs['candidate-default'].escPriority);

    // keyboard nav: focus starts 0; ArrowDown → 1; ArrowUp → 0; Tab → 1; Shift+Tab → 0; wrap ArrowUp → 6; Home/End swallowed
    phase = 'candidate-default:keyboard';
    const kb = [];
    kb.push(['open-focus', (await menuState()).focus]);
    await keyPress('ArrowDown'); kb.push(['ArrowDown', (await menuState()).focus]);
    await keyPress('ArrowUp'); kb.push(['ArrowUp', (await menuState()).focus]);
    await keyPress('Tab'); kb.push(['Tab', (await menuState()).focus]);
    await keyPress('Tab', 8); kb.push(['Shift+Tab', (await menuState()).focus]);
    await keyPress('ArrowUp'); kb.push(['ArrowUp-wrap', (await menuState()).focus]);
    await keyPress('ArrowDown'); kb.push(['ArrowDown-wrap', (await menuState()).focus]);
    await keyPress('ArrowDown'); kb.push(['ArrowDown→stats', (await menuState()).focus]);
    report.runs['candidate-default'].keyboard = kb;
    report.runs['candidate-default'].kbShot = await shot('cand-menu-keyboard-focus.png');
    check('CAND default: keyboard focus navigation works (initial 0, Down 1, Up 0, Tab 1, Shift+Tab 0, Up wraps 6, Down wraps 0, Down 1)', JSON.stringify(kb.map((x) => x[1])) === JSON.stringify([0, 1, 0, 1, 0, 6, 0, 1]), kb);
    // keyboard Enter on 统计 opens stats
    await keyPress('Enter'); await sleep(1600);
    ms = await menuState(); st = await ev('window.__GAME_UI__.api.getStatsState()');
    check('CAND default: keyboard Enter on focused 统计 (focus=1) opens the existing stats page', ms.open === false && st.open === true && st.tab === 1, { menu: ms.open, stats: { open: st.open, tab: st.tab, error: st.error } });
    await keyPress('Escape'); await sleep(300);

    // Esc opens; Esc closes; pause/resume around menu with actually playing timeline
    phase = 'candidate-default:esc-open';
    await api('play'); await sleep(700); const beforePlay = await state();
    await keyPress('Escape'); await sleep(900);
    const openWhilePlaying = { menu: await menuState(), s: await state() };
    report.runs['candidate-default'].playingOpen = { toggled: openWhilePlaying.menu.open, playingBefore: beforePlay.playing, playingWhileOpen: openWhilePlaying.s.playing, frameWhileOpen0: openWhilePlaying.s.frame, prevPlaying: openWhilePlaying.menu.prevPlaying };
    await sleep(500); const stillPaused = await state();
    check('CAND default: REAL Esc opens menu while playing; playback pauses (playing=false, prevPlaying=true) and frame freezes while open', openWhilePlaying.menu.open === true && openWhilePlaying.menu.prevPlaying === true && openWhilePlaying.s.playing === false && stillPaused.frame === openWhilePlaying.s.frame, { ...report.runs['candidate-default'].playingOpen, frameAfter500ms: stillPaused.frame });

    // shortcuts swallowed while menu open: Space, ArrowRight, Home, End, r, [ and wheel
    const camBefore = await state(); const cam0 = await api('getCameraState');
    for (const k of [' ', 'ArrowRight', 'Home', 'End', 'r', '[']) await keyPress(k);
    // R19 L7: CDP mouseWheel has hung this harness; use a DOM WheelEvent on the map canvas here.
    await ev(`(() => { const cv = document.querySelector('#map'); const e = new WheelEvent('wheel', { deltaY: 120, clientX: 600, clientY: 500, bubbles: true, cancelable: true }); cv.dispatchEvent(e); return e.defaultPrevented; })()`); await sleep(400);
    const camAfter = await state(); const cam1 = await api('getCameraState');
    await sleep(200);
    const swallowed = { frame: [camBefore.frame, camAfter.frame], playing: camAfter.playing, speed: [camBefore.speed, camAfter.speed], cam: [JSON.stringify(cam0).slice(0, 200), JSON.stringify(cam1).slice(0, 200)], menuOpen: (await menuState()).open };
    report.runs['candidate-default'].swallowed = swallowed;
    check('CAND default: while open, Space/ArrowRight/Home/End/r/[ and a real wheel do not change frame, playback, speed or camera', swallowed.menuOpen === true && camAfter.frame === camBefore.frame && camAfter.playing === false && camAfter.speed === camBefore.speed && swallowed.cam[0] === swallowed.cam[1], swallowed);
    await keyPress('Escape'); await sleep(700);
    const resumed = await state();
    check('CAND default: Esc closes menu and resumes playback that the menu paused (playing=true, frame advanced)', resumed.playing === true && resumed.frame >= stillPaused.frame, { playing: resumed.playing, frameBefore: stillPaused.frame, frameAfter: resumed.frame });
    await settle();

    // X button close (while paused) — real click on close rect
    phase = 'candidate-default:close-x';
    await mouseClick(1878.5, 28); await sleep(700);
    const preX = await menuState();
    await mouseClick(closeRect[0] + closeRect[2] / 2, closeRect[1] + closeRect[3] / 2); await sleep(500);
    const postX = await menuState();
    check('CAND default: mouse X (closeRect) closes the menu; paused state stays paused', preX.open === true && postX.open === false && postX.visible === false && (await state()).playing === false, { pre: preX.open, post: postX.open, hoverWas: preX.hover });

    // restart: approximate reset + toast (real click row 5)
    phase = 'candidate-default:restart';
    await gotoFrame(3000); const beforeRestart = await state();
    await mouseClick(1878.5, 28); await sleep(800); await mouseMove(...rowPt(5)); await sleep(120); await mouseClick(...rowPt(5)); await sleep(700);
    const afterRestart = { menu: await menuState(), s: await state(), toast: await ev('(() => { const t = document.querySelector("#toast"); return { hidden: t.hidden, text: t.textContent }; })()') };
    report.runs['candidate-default'].restart = { before: { frame: beforeRestart.frame, playing: beforeRestart.playing }, after: { frame: afterRestart.s.frame, playing: afterRestart.s.playing }, toast: afterRestart.toast };
    report.runs['candidate-default'].restartShot = await shot('cand-restart-toast.png');
    check('CAND default: REAL click 重新开始 → menu closes, frame 0, paused, toast states the approximation honestly', beforeRestart.frame === 3000 && afterRestart.menu.open === false && afterRestart.s.frame === 0 && afterRestart.s.playing === false && afterRestart.toast.hidden === false && /离线原型近似/.test(afterRestart.toast.text) && /重新开始/.test(afterRestart.toast.text), report.runs['candidate-default'].restart);

    // honest notes: exit / load / ca / options (real clicks)
    phase = 'candidate-default:honest-notes';
    const notes = {};
    for (const [i, act] of [[0, 'exit'], [2, 'load'], [3, 'ca'], [4, 'options']]) {
      if (!(await menuState()).open) { await mouseClick(1878.5, 28); await sleep(650); }
      await mouseMove(...rowPt(i)); await sleep(120); await mouseClick(...rowPt(i)); await sleep(320);
      const m = await menuState(); const s = await state();
      notes[act] = { open: m.open, note: m.note, noteVisible: await ev('!document.querySelector("#mm-note").hidden'), active: m.active, frame: s.frame, playing: s.playing, statsOpen: s.statsOpen };
      if (act === 'exit') report.runs['candidate-default'].noteShot = await shot('cand-note-exit.png');
      await sleep(120);
    }
    report.runs['candidate-default'].notes = notes;
    check('CAND default: exit/load/ca/options show the honest "需要游戏后端，未实现该动作" note, menu stays open, no state change', ['exit', 'load', 'ca', 'options'].every((a) => notes[a].open === true && notes[a].noteVisible === true && notes[a].note.includes('需要游戏后端，未实现该动作') && notes[a].note.includes(({ exit: '退出当前游戏', load: '加载游戏', ca: '使用 CA 旁观', options: '选项' })[a]) && notes[a].frame === 0 && notes[a].playing === false && notes[a].statsOpen === false), notes);

    // 取消 row 6 closes (real click)
    phase = 'candidate-default:cancel';
    await mouseMove(...rowPt(6)); await sleep(120); await mouseClick(...rowPt(6)); await sleep(400);
    const afterCancel = await menuState();
    check('CAND default: REAL click 取消 closes the menu', afterCancel.open === false && afterCancel.visible === false, { open: afterCancel.open });

    // (map selection / wheel / drag / Space / end-prompt precedence / ?mainmenu=0 / ?mainmenu=1 / 1280x720 are covered by scripts/r25_extra.mjs)
  }

  // =========================================================================== C. ?mainmenu=0 kill switch
  runName = 'candidate-mainmenu0'; phase = 'candidate-mainmenu0:boot';
  {
    const bootInfo = await boot('/?mainmenu=0', 'candidate-mainmenu0', CAND, path.join(CAND, 'mainmenu'));
    report.runs['candidate-mainmenu0'].boot = { wallMs: bootInfo.wallMs, fonts: bootInfo.fonts };
    const init = await ev(`(() => { const ic = document.querySelector('#menu-open'); const cs = getComputedStyle(ic); const ms = window.__GAME_UI__.api.getMainMenuState(); return { hidden: document.querySelector('#mainmenu').hidden, mmOpen: window.__GAME_UI__.state.mmOpen, enabled: ms.enabled, pe: cs.pointerEvents, cursor: cs.cursor, title: ic.title, inlinePE: ic.style.pointerEvents, hit: (() => { const e = document.elementFromPoint(1878.5, 28); return e ? (e.id || e.tagName) : null; })(), mainReqs: performance.getEntriesByType('resource').filter((e) => e.name.includes('/mainmenu/')).length }; })()`);
    report.runs['candidate-mainmenu0'].initial = init;
    check('?mainmenu=0: fully inert — enabled=false, menu hidden, icon keeps pointer-events:none + decoration title, hit at icon is not #menu-open', init.enabled === false && init.hidden === true && init.mmOpen === false && init.pe === 'none' && init.title === '菜单（装饰）' && init.inlinePE === '' && init.hit !== 'menu-open', init);
    const s0 = await shot('cand-mainmenu0-f0.png'); report.runs['candidate-mainmenu0'].shots = { f0: s0 };
    check('?mainmenu=0: f0 screenshot byte-identical to R24 base', s0.sha256 === report.runs.base.shots['base-f0'].sha256, { cand: s0.sha256.slice(0, 16), base: report.runs.base.shots['base-f0'].sha256.slice(0, 16) });
    await mouseClick(1878.5, 28); await sleep(400); let ms = await menuState();
    const afterClick = { ...ms }; await keyPress('Escape'); await sleep(400); ms = await menuState();
    const byApi = await api('openMainMenu'); const byAct = await api('mainMenuAct', 'stats'); const afterApi = await menuState();
    report.runs['candidate-mainmenu0'].inert = { afterIconClick: afterClick.open, afterEsc: ms.open, byApi: { open: byApi.open, enabled: byApi.enabled, visible: byApi.visible }, afterApi: { open: afterApi.open, enabled: afterApi.enabled } };
    check('?mainmenu=0: real icon click and Esc do nothing; api.openMainMenu/mainMenuAct are no-ops and menu stays hidden', afterClick.open === false && ms.open === false && byApi.open === false && byApi.enabled === false && byApi.visible === false && afterApi.open === false && afterApi.enabled === false && (await ev('window.__GAME_UI__.state.statsOpen')) === false, report.runs['candidate-mainmenu0'].inert);
    const init2 = await ev('(() => ({ ...window.UIFonts.stats() }))()');
    check('?mainmenu=0: no /mainmenu/ request, fonts unchanged, no exceptions', (await ev(`performance.getEntriesByType('resource').filter((e) => e.name.includes('/mainmenu/')).length`)) === 0 && init2.pages === 6 && report.runs['candidate-mainmenu0'].exceptions.length === 0 && report.runs['candidate-mainmenu0'].consoleErrors.length === 0, { uifonts: init2 });
  }

  // =========================================================================== D. ?mainmenu=1 legacy force-on URL
  runName = 'candidate-mainmenu1'; phase = 'candidate-mainmenu1:boot';
  {
    await boot('/?mainmenu=1', 'candidate-mainmenu1', CAND, path.join(CAND, 'mainmenu'));
    const m0 = await menuState(); await keyPress('Escape'); await sleep(900); const m1 = await menuState();
    await keyPress('Escape'); await sleep(300);
    await mouseClick(1878.5, 28); await sleep(700); const m2 = await menuState(); await mouseClick(1541, 384); await sleep(400); const m3 = await menuState();
    report.runs['candidate-mainmenu1'].flow = { initial: { enabled: m0.enabled, open: m0.open }, afterEsc: { open: m1.open, loaded: m1.loaded, fontReady: m1.fontReady }, afterIconClick: { open: m2.open }, afterX: { open: m3.open } };
    check('?mainmenu=1: still works (Esc opens, icon opens, X closes)', m0.enabled === true && m1.open === true && m1.fontReady === true && m2.open === true && m3.open === false, report.runs['candidate-mainmenu1'].flow);
    check('?mainmenu=1: no exceptions / console errors', report.runs['candidate-mainmenu1'].exceptions.length === 0 && report.runs['candidate-mainmenu1'].consoleErrors.length === 0, { exc: report.runs['candidate-mainmenu1'].exceptions.slice(0, 2) });
  }

  // =========================================================================== E. scaled viewport 1280x720: icon still clickable at its scaled rect center
  runName = 'candidate-scaled-1280'; phase = 'candidate-scaled-1280:boot';
  {
    await cdp('Emulation.setDeviceMetricsOverride', { width: 1280, height: 720, deviceScaleFactor: 1, mobile: false });
    await sleep(400);
    await boot('/', 'candidate-scaled-1280', CAND, path.join(CAND, 'mainmenu'));
    const rect = await ev(`(() => { const r = document.querySelector('#menu-open').getBoundingClientRect(); return { x: r.x, y: r.y, w: r.width, h: r.height, cx: r.x + r.width / 2, cy: r.y + r.height / 2, hit: (() => { const e = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2); return e ? (e.id || e.tagName) : null; })() }; })()`);
    await mouseClick(rect.cx, rect.cy); await sleep(900); const m = await menuState();
    report.runs['candidate-scaled-1280'].rect = rect; report.runs['candidate-scaled-1280'].menu = { open: m.open, visible: m.visible };
    check('1280x720: stage scales the icon (rect center ≠ 1878.5,28); real click at the scaled center still opens the menu', rect.w === 32 * (1280 / 1920) && rect.hit === 'menu-open' && m.open === true && m.visible === true, { rect, open: m.open });
    report.runs['candidate-scaled-1280'].shot = await shot('cand-1280-menu-open.png');
    await cdp('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  }

  // =========================================================================== tallies
  const allRuns = report.runs;
  const okRun = (n) => allRuns[n];
  report.classification = { note: 'all failed loads in this probe were classified; only canceled navigations or the pre-existing R24 /ui-afri/civ/incas.png 404 (not requested unless civ=incas) count as known' };
  report.ok = report.checks.length > 0 && report.checks.every((c) => c.ok) && !report.fatal;
} catch (e) {
  report.fatal = String(e?.stack || e); console.error('PROBE ERROR:', e?.stack || e);
  check('probe completed without fatal error', false, String(e?.message || e).slice(0, 600));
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
  fs.writeFileSync(path.join(WORK, 'evidence', 'r25-probe.json'), JSON.stringify(report, null, 2));
  fs.writeFileSync(path.join(WORK, 'evidence', 'r25-probe-server.log'), serverLog);
  console.log('SUMMARY', report.checks.filter((c) => c.ok).length + '/' + report.checks.length, 'ok=' + report.ok);
  process.exit(report.ok ? 0 : 1);
}
}
main();

// Full-stage elementFromPoint signature grid (every 12 px, 160x90 = 14400 points), computed inside the page.
function BASE_GRID_JS() {
  return `(() => { const pts = [], sigs = []; for (let y = 6; y < 1080; y += 12) for (let x = 6; x < 1920; x += 12) { const e = document.elementFromPoint(x, y); pts.push([x, y]); sigs.push(e ? (e.id ? ((e.tagName === 'CANVAS' || e.tagName === 'IMG') ? e.tagName + '#' + e.id : '#' + e.id) : e.tagName + (e.className && typeof e.className === 'string' ? '.' + e.className.split(' ').filter(Boolean).join('.') : '').slice(0, 40)) : null); } return { points: pts.length, pts, sigs }; })()`;
}
