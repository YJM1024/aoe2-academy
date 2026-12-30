// W3-R19-MENUS F3 (light): baseline c6 copy, same click point as probe A (1878.5,28) with no menu feature present.
// Shows that the 08/09/10 screenshot difference in trial-default is caused by click-through onto the world canvas
// (pre-existing c6 behaviour of the decorative icon with pointer-events:none), not by any menu/candidate logic.
// Headless Chrome --headless=new + raw CDP only. Writes evidence/baseline-click.json + shots baseline-after-click/C1,C2.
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
const BASE = 'http://127.0.0.1:54631';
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
const R = { script: 'baseline_click.mjs', startedAt: new Date().toISOString(), shots, consoleMsgs, pageErrors };
const briefState = async () => { const s = await api('getState'); return { frame: s.frame, playing: s.playing, timeMs: s.timeMs }; };
const allStats = async () => { const s = await api('getStatsState'); return { open: s.open, tab: s.tab, loading: s.loading, headers: s.headers, tabs: s.tabs }; };
const finish = async (code) => { R.finishedAt = new Date().toISOString(); fs.writeFileSync(path.join(outDir, 'baseline-click.json'), JSON.stringify(R, null, 1)); try { await Promise.race([cdp('Browser.close'), sleep(1500)]); } catch (_) {} try { ws.close(); } catch (_) {} await sleep(300); try { chrome.kill(); } catch (_) {} process.exit(code); };
try {
  const profile = path.join(TMP, 'chrome-profile-r19-baselineclick-' + RUN); fs.mkdirSync(profile, { recursive: true });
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
  R.profile = profile; R.userAgent = await js('navigator.userAgent');
  await cdp('Page.navigate', { url: BASE + '/' });
  await waitFor(async () => { const s = await js('window.__GAME_UI__ && window.__GAME_UI__.api ? window.__GAME_UI__.api.getState() : null'); return s && s.ready ? s : null; }, 180000, 'viewer ready');
  await api('waitAssets', 30000); await sleep(500);
  const B = R.baseline = {};
  B.initial = { state: await briefState(), hasMainmenuDom: await js("!!document.querySelector('#mainmenu')"), hasMenuOpenId: await js("!!document.querySelector('#menu-open')"), hasOpenMainMenuApi: await js("typeof (window.__GAME_UI__ && window.__GAME_UI__.api ? window.__GAME_UI__.api.openMainMenu : undefined)"), icon: await js(`(()=>{const e=document.querySelector('.menu-ico[src$="MenuMenuNormal.png"]'); return e?{tag:e.tagName,id:e.id||'',title:e.title,pointerEvents:getComputedStyle(e).pointerEvents,rect:(()=>{const r=e.getBoundingClientRect(); return {x:r.x,y:r.y,w:r.width,h:r.height};})()}:null;})()`) };
  console.log('initial:', JSON.stringify(B.initial));
  await api('seekFrame', 9486); await sleep(900); await neutral();
  if ((await api('getEndState')).open) { await api('closeEndPrompt'); await sleep(500); await neutral(); }
  B.beforeClick = { state: await briefState(), stats: await allStats() };
  const pt = B.initial.icon && B.initial.icon.rect ? { cx: B.initial.icon.rect.x + B.initial.icon.rect.w / 2, cy: B.initial.icon.rect.y + B.initial.icon.rect.h / 2 } : { cx: 1878.5, cy: 28 };
  const hit = await js(`(()=>{const e=document.elementFromPoint(${pt.cx},${pt.cy}); return e ? {tag:e.tagName, id:e.id, cls:String(e.className && e.className.baseVal !== undefined ? e.className.baseVal : e.className).slice(0,80)} : null;})()`);
  B.clickPoint = { x: pt.cx, y: pt.cy, elementFromPointInBaseline: hit };
  await click(pt.cx, pt.cy); await sleep(700); await neutral();
  B.afterSameClick = { shot: await shot('baseline-after-click', 'C1-end-hud-after-same-point-click.png'), state: await briefState(), stats: await allStats() };
  await key('Escape', 'Escape', 27); await sleep(600); await neutral();
  B.afterEsc = { shot: await shot('baseline-after-click', 'C2-after-esc.png'), state: await briefState(), stats: await allStats() };
  console.log('baseline click element:', JSON.stringify(hit), 'C1:', B.afterSameClick.shot.sha256.slice(0, 16), 'C2:', B.afterEsc.shot.sha256.slice(0, 16));
  console.log('DONE baseline_click'); await finish(0);
} catch (e) { R.error = String(e.stack || e); try { fs.writeFileSync(path.join(outDir, 'baseline-click-partial.json'), JSON.stringify(R, null, 1)); } catch (_) {} try { chrome?.kill(); } catch (_) {} console.error('ERROR', e.stack || e); process.exit(1); }
