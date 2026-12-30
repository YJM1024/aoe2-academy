// W3-R19-MENUS final-build check (headless Chrome --headless=new + raw CDP only).
// Purpose: after the last tiny strictness edit to public/index.html (decorative icon keeps its original title in the
// default/no-flag path; mmBind sets the opt-in title when ?mainmenu=1), re-confirm on the FINAL build:
//   1) baseline icon title (reference: '菜单（装饰）')
//   2) trial no-flag: same title, pointer-events none, menu bound but closed, frame-0 screenshot byte-identical to baseline/01
//   3) trial ?mainmenu=1: title switched to '主菜单（Esc）', pointer-events auto/cursor pointer, icon click opens menu, Esc closes it.
// Writes evidence/final-build-check.json and evidence/shots/final-build-default/D1-f0-hud.png.
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';
const DIR = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const TMP = path.join(DIR, 'tmp'); fs.mkdirSync(TMP, { recursive: true });
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const RUN = new Date().toISOString().replace(/[:.]/g, '-');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const outDir = path.resolve(path.join(DIR, 'evidence', 'shots')); fs.mkdirSync(outDir, { recursive: true });
const BASE = 'http://127.0.0.1:54631', TRIAL = 'http://127.0.0.1:54632';
const sha = (buf) => crypto.createHash('sha256').update(buf).digest('hex');
let chrome = null, ws = null, sessionId = null, nextId = 1;
const pending = new Map(); const consoleMsgs = []; const pageErrors = [];
const cdp = (method, params = {}) => new Promise((res, rej) => { const id = nextId++; const limit = method === 'Page.captureScreenshot' ? 300000 : 180000; const timer = setTimeout(() => { pending.delete(id); rej(new Error('CDP timeout ' + method)); }, limit); pending.set(id, { res: (v) => { clearTimeout(timer); res(v); }, rej: (e) => { clearTimeout(timer); rej(e); }, method }); ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) })); });
const js = async (expression) => { const r = await cdp('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true }); if (r.exceptionDetails) throw new Error('evaluate: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text)); return r.result.value; };
const api = (method, ...a) => js(`window.__GAME_UI__.api.${method}(${a.map((x) => JSON.stringify(x)).join(',')})`);
async function waitFor(fn, timeout = 120000, label = 'condition') { const t = Date.now(); let le = null; while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { le = e; } await sleep(250); } throw new Error('timeout waiting ' + label + (le ? ' / ' + le.message : '')); }
const shots = {};
async function shot(sub, name) { const r = await cdp('Page.captureScreenshot', { format: 'png', fromSurface: true, captureBeyondViewport: false }); const buf = Buffer.from(r.data, 'base64'); const dir = path.join(outDir, sub); fs.mkdirSync(dir, { recursive: true }); const file = path.join(dir, name); fs.writeFileSync(file, buf); const h = sha(buf); shots[sub + '/' + name] = { bytes: buf.length, sha256: h }; return { path: file, bytes: buf.length, sha256: h }; }
async function mouse(type, x, y, extra = {}) { let base; if (type === 'mouseMoved') base = { type, x, y, button: 'none', buttons: 0 }; else if (type === 'mousePressed') base = { type, x, y, button: 'left', buttons: 1, clickCount: 1 }; else if (type === 'mouseReleased') base = { type, x, y, button: 'left', buttons: 0, clickCount: 1 }; else base = { type, x, y, button: 'none', buttons: 0 }; await cdp('Input.dispatchMouseEvent', { ...base, ...extra }); }
async function click(x, y) { await mouse('mouseMoved', x, y); await sleep(80); await mouse('mousePressed', x, y); await sleep(50); await mouse('mouseReleased', x, y); await sleep(140); }
async function key(k, code, vk, modifiers = 0) { await cdp('Input.dispatchKeyEvent', { type: 'rawKeyDown', key: k, code, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: vk, modifiers }); await cdp('Input.dispatchKeyEvent', { type: 'keyUp', key: k, code, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: vk, modifiers }); await sleep(150); }
async function neutral() { await mouse('mouseMoved', 6, 6); await sleep(220); }
function cleanEnv() { const e = { ...process.env }; for (const k of ['http_proxy', 'https_proxy', 'HTTP_PROXY', 'HTTPS_PROXY', 'all_proxy', 'ALL_PROXY', 'NO_PROXY', 'no_proxy', 'NODE_USE_ENV_PROXY']) delete e[k]; e.TEMP = TMP; e.TMP = TMP; e.TMPDIR = TMP; return e; }
const R = { script: 'final_build_check.mjs', startedAt: new Date().toISOString(), shots, consoleMsgs, pageErrors };
async function launch() {
  const profile = path.join(TMP, 'chrome-profile-r19-final-' + RUN); fs.mkdirSync(profile, { recursive: true });
  chrome = spawn(CHROME, ['--headless=new', '--disable-gpu', '--hide-scrollbars', '--mute-audio', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-background-networking', '--disable-component-update', '--disable-sync', '--use-mock-keychain', '--no-proxy-server', '--window-size=1920,1080', '--force-device-scale-factor=1', '--remote-debugging-port=0', '--user-data-dir=' + profile, '--crash-dumps-dir=' + path.join(TMP, 'crash'), 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'], env: cleanEnv() });
  chrome.stderr.on('data', () => {});
  const devFile = path.join(profile, 'DevToolsActivePort');
  const dev = await waitFor(() => { if (!fs.existsSync(devFile)) return null; const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); return l.length >= 2 ? { port: +l[0], path: l[1] } : null; }, 25000, 'DevToolsActivePort');
  ws = new WebSocket('ws://127.0.0.1:' + dev.port + dev.path);
  await new Promise((res, rej) => { ws.addEventListener('open', res, { once: true }); ws.addEventListener('error', rej, { once: true }); });
  ws.addEventListener('message', (ev) => { const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString());
    if (m.method === 'Runtime.consoleAPICalled') consoleMsgs.push({ type: m.params.type, text: m.params.args.map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 300) });
    if (m.method === 'Runtime.exceptionThrown') pageErrors.push(String(m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text).slice(0, 500));
    if (m.id) { const p = pending.get(m.id); pending.delete(m.id); m.error ? p.rej(new Error(p.method + ': ' + m.error.message)) : p.res(m.result); } });
  const { targetId } = await cdp('Target.createTarget', { url: 'about:blank' }); sessionId = (await cdp('Target.attachToTarget', { targetId, flatten: true })).sessionId;
  for (const d of ['Runtime', 'Page']) await cdp(d + '.enable');
  await cdp('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  R.profile = profile;
}
async function goto(url) {
  await cdp('Page.navigate', { url });
  await waitFor(async () => { const s = await js('window.__GAME_UI__ && window.__GAME_UI__.api ? window.__GAME_UI__.api.getState() : null'); return s && s.ready ? s : null; }, 180000, 'viewer ready');
  await api('waitAssets', 30000); await sleep(500);
}
const finish = async (code) => { R.finishedAt = new Date().toISOString(); fs.writeFileSync(path.join(DIR, 'evidence', 'final-build-check.json'), JSON.stringify(R, null, 1)); try { await Promise.race([cdp('Browser.close'), sleep(1500)]); } catch (_) {} try { ws.close(); } catch (_) {} await sleep(300); try { chrome.kill(); } catch (_) {} process.exit(code); };
const iconInfo = () => js(`(()=>{const e=document.querySelector('#menu-open') || document.querySelector('.menu-ico[src$="MenuMenuNormal.png"]'); if(!e) return null; const c=getComputedStyle(e); return {found:true, id:e.id||'', title:e.title, pointerEvents:c.pointerEvents, cursor:c.cursor, alt:e.alt};})()`);
try {
  await launch(); R.userAgent = await js('navigator.userAgent');
  console.log('== A baseline'); await goto(BASE + '/');
  R.baseline = { icon: await iconInfo() }; console.log(' baseline icon:', JSON.stringify(R.baseline.icon));
  console.log('== B trial no-flag'); await goto(TRIAL + '/');
  R.trialDefault = { icon: await iconInfo(), mm: (({ enabled, open, loaded, fontReady }) => ({ enabled, open, loaded, fontReady }))(await api('getMainMenuState')), state: (({ frame, playing }) => ({ frame, playing }))(await api('getState')) };
  await api('seekFrame', 0); await sleep(700); await neutral();
  R.trialDefault.frame0 = { shot: await shot('final-build-default', 'D1-f0-hud.png'), state: (({ frame, playing }) => ({ frame, playing }))(await api('getState')) };
  R.trialDefault.frame0.sha256EqualsBaseline01 = R.trialDefault.frame0.shot.sha256 === JSON.parse(fs.readFileSync(path.join(DIR, 'evidence', 'comparisons.json'), 'utf8')).shots.baseline['01-f0-hud.png'].sha256;
  console.log(' trial no-flag icon:', JSON.stringify(R.trialDefault.icon), 'mm.enabled:', R.trialDefault.mm.enabled, 'D1:', R.trialDefault.frame0.shot.sha256.slice(0, 16), 'bytes:', R.trialDefault.frame0.shot.bytes);
  console.log('== C trial opt-in'); await goto(TRIAL + '/?mainmenu=1');
  await waitFor(async () => { const i = await iconInfo(); return i && i.title === '主菜单（Esc）' && i.pointerEvents === 'auto' ? i : null; }, 30000, 'opt-in icon bound (title/pointer-events)');
  R.trialOptin = { icon: await iconInfo(), mmBeforeOpen: (({ enabled, open, loaded, fontReady }) => ({ enabled, open, loaded, fontReady }))(await api('getMainMenuState')) };
  const r = await js(`(()=>{const r=document.querySelector('#menu-open').getBoundingClientRect(); return {cx:r.x+r.width/2, cy:r.y+r.height/2};})()`);
  await click(r.cx, r.cy); await waitFor(async () => (await api('getMainMenuState')).open, 20000, 'menu open via icon');
  R.trialOptin.afterIconClick = { mm: (({ enabled, open, visible, focus, hover }) => ({ enabled, open, visible, focus, hover }))(await api('getMainMenuState')) };
  await key('Escape', 'Escape', 27); await waitFor(async () => !(await api('getMainMenuState')).open, 10000, 'menu closed via Esc');
  R.trialOptin.afterEsc = { mm: (({ enabled, open, visible }) => ({ enabled, open, visible }))(await api('getMainMenuState')) };
  console.log(' opt-in icon:', JSON.stringify(R.trialOptin.icon), 'open after click:', R.trialOptin.afterIconClick.mm.open, 'open after Esc:', R.trialOptin.afterEsc.mm.open);
  console.log('DONE final_build_check'); await finish(0);
} catch (e) { R.error = String(e.stack || e); try { fs.writeFileSync(path.join(DIR, 'evidence', 'final-build-check-partial.json'), JSON.stringify(R, null, 1)); } catch (_) {} try { chrome?.kill(); } catch (_) {} console.error('ERROR', e.stack || e); process.exit(1); }
