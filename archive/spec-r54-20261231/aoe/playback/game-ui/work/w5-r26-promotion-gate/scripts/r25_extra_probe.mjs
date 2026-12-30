#!/usr/bin/env node
// W5-R25 promotion gate — small targeted probe on snapshot-new (final promoted files):
//  (1) ?mainmenu=0 kill switch: mainmenu disabled, icon not clickable, Esc opens nothing, zero /mainmenu/ requests;
//  (2) #score-panel computed left: default 1562 (html.hudfix-score), ?hudfix=off 1564 (no class) — R25 HUD-next patch.
// Headless only, private ephemeral server + loopback gzip transport; read-only on production.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { startTransport } from './transport.mjs';
for (const k of ['http_proxy', 'HTTP_PROXY', 'https_proxy', 'HTTPS_PROXY', 'all_proxy', 'ALL_PROXY', 'NODE_USE_ENV_PROXY']) delete process.env[k];
process.env.NO_PROXY = process.env.no_proxy = '127.0.0.1,localhost';
const WORK = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const GUI = path.resolve(WORK, '..', '..');
const SNAP = path.join(WORK, 'snapshot-new');
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const sha = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const report = { schema: 'w5-r25-promotion-gate/extra-probe/1', generatedAt: new Date().toISOString(), checks: [], measurements: {}, exceptions: [], consoleErrors: [], logErrors: [], httpErrors: [], responses: [] };
const check = (name, ok, detail) => { report.checks.push({ name, ok: !!ok, detail: String(typeof detail === 'string' ? detail : JSON.stringify(detail)).slice(0, 800) }); console.log((ok ? 'PASS  ' : 'FAIL  ') + name + ' [' + report.checks.at(-1).detail.slice(0, 220) + ']'); };
let server = null, upPort = 0, serverLog = '', tr = null, ws = null, chrome = null, profileDir = '', sid = null, nid = 0; const pending = new Map(); let reqUrl = new Map(); let phase = 'init';
try {
  report.hashes = {}; for (const f of ['app.js', 'app.css', 'index.html', 'ui-fonts.js']) report.hashes['snapshot-new/' + f] = sha(path.join(SNAP, f));
  for (const f of ['public/app.js', 'public/app.css', 'public/index.html', 'public/ui-fonts.js', 'server.mjs']) report.hashes[f] = sha(path.join(GUI, f));
  check('snapshot-new 4 files == current production public/ 4 files (sha)', ['app.js', 'app.css', 'index.html', 'ui-fonts.js'].every((f) => report.hashes['snapshot-new/' + f] === report.hashes['public/' + f]), report.hashes);
  server = spawn(process.execPath, ['--max-old-space-size=320', path.join(GUI, 'server.mjs'), '--port', '0'], { cwd: GUI, stdio: ['ignore', 'pipe', 'pipe'] });
  server.stdout.on('data', (d) => { serverLog += d.toString(); const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(serverLog); if (m && !upPort) upPort = Number(m[1]); });
  server.stderr.on('data', (d) => { serverLog += d.toString(); });
  for (let i = 0; i < 100 && !upPort; i++) await sleep(150);
  tr = await startTransport({ GUI, upPort, app: path.join(SNAP, 'app.js'), snap: SNAP });
  const tmp = path.join(WORK, 'tmp', 'extra'); fs.mkdirSync(tmp, { recursive: true });
  profileDir = path.join(tmp, 'prof-' + Date.now()); fs.mkdirSync(profileDir, { recursive: true });
  const env = { ...process.env }; for (const k of Object.keys(env)) if (/proxy/i.test(k)) delete env[k]; env.NO_PROXY = env.no_proxy = '127.0.0.1,localhost';
  const args = ['--headless=new', '--no-proxy-server', '--disable-gpu', '--no-first-run', '--no-default-browser-check', '--hide-scrollbars', '--mute-audio', '--remote-debugging-port=0', '--window-size=1920,1080', '--force-device-scale-factor=1', '--user-data-dir=' + profileDir, 'about:blank'];
  if (!args.includes('--headless=new') || !args.includes('--disable-gpu')) throw new Error('headless guard');
  chrome = spawn(CHROME, args, { stdio: ['ignore', 'ignore', 'pipe'], env }); chrome.stderr.on('data', () => {});
  const devFile = path.join(profileDir, 'DevToolsActivePort'); let dev = null;
  for (let i = 0; i < 150 && !dev; i++) { await sleep(200); if (fs.existsSync(devFile)) { const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); if (l.length >= 2) dev = { port: +l[0], path: l[1] }; } }
  if (!dev) throw new Error('no devtools');
  ws = new WebSocket('ws://127.0.0.1:' + dev.port + dev.path);
  await new Promise((res, rej) => { ws.addEventListener('open', res, { once: true }); ws.addEventListener('error', rej, { once: true }); });
  ws.addEventListener('message', (ev) => { const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString());
    if (m.id) { const p = pending.get(m.id); pending.delete(m.id); if (p) { m.error ? p.rej(new Error(m.error.message)) : p.res(m.result); } return; }
    if (m.sessionId !== sid) return; const p = m.params || {};
    if (m.method === 'Network.requestWillBeSent') reqUrl.set(p.requestId, p.request.url);
    else if (m.method === 'Network.responseReceived') { const u = (p.response.url || '').replace(tr.origin, ''); report.responses.push({ phase, url: u, status: p.response.status }); if (p.response.status >= 400) report.httpErrors.push({ phase, url: u, status: p.response.status }); }
    else if (m.method === 'Runtime.exceptionThrown') report.exceptions.push(String(p.exceptionDetails?.exception?.description || p.exceptionDetails?.text || '').slice(0, 400));
    else if (m.method === 'Log.entryAdded' && (p.entry?.level === 'error' || p.entry?.level === 'warning')) report.logErrors.push({ phase, level: p.entry.level, text: (p.entry.text || '').slice(0, 200), url: (p.entry.url || '').replace(tr.origin, '') });
    else if (m.method === 'Runtime.consoleAPICalled' && p.type === 'error') report.consoleErrors.push({ phase, text: (p.args || []).map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 300) });
  });
  const send = (method, params = {}, sessionId) => new Promise((res, rej) => { const id = ++nid; pending.set(id, { res, rej }); ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) })); });
  const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
  sid = (await send('Target.attachToTarget', { targetId, flatten: true })).sessionId;
  const t = (m, p) => send(m, p, sid);
  for (const d of ['Runtime', 'Page', 'Network', 'Log']) await t(d + '.enable');
  await t('Network.setCacheDisabled', { cacheDisabled: true });
  await t('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  const ev = async (expr, awaitP = false) => { const r = await t('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: awaitP, userGesture: true }); if (r.exceptionDetails) throw new Error('page eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text)); return r.result?.value; };
  const goto = async (url, ph) => { phase = ph; await t('Page.navigate', { url }); for (let i = 0; i < 600; i++) { try { const s = await ev('window.__GAME_UI__ && window.__GAME_UI__.api ? window.__GAME_UI__.api.getState() : null'); if (s && s.ready) break; } catch (_) {} await sleep(150); } await ev('window.__GAME_UI__.api.waitAssets(20000)', true); await sleep(400); };
  const key = async (k, code, vk) => { await t('Input.dispatchKeyEvent', { type: 'keyDown', key: k, code, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: vk }); await t('Input.dispatchKeyEvent', { type: 'keyUp', key: k, code, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: vk }); };
  const click = async (x, y) => { await t('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y, button: 'none', buttons: 0 }); await sleep(50); await t('Input.dispatchMouseEvent', { type: 'mousePressed', x, y, button: 'left', buttons: 1, clickCount: 1 }); await sleep(40); await t('Input.dispatchMouseEvent', { type: 'mouseReleased', x, y, button: 'left', buttons: 0, clickCount: 1 }); await sleep(80); };
  const scoreInfo = () => ev(`(() => { const el = document.querySelector('#score-panel'); const r = el.getBoundingClientRect(); const cs = getComputedStyle(el); return { left: cs.left, top: cs.top, width: cs.width, height: cs.height, rect: { x: r.x, y: r.y, w: r.width, h: r.height }, htmlClass: document.documentElement.className, bg: cs.backgroundImage.slice(0, 120), border: cs.borderTopWidth, shadow: cs.boxShadow.slice(0, 120), query: location.search }; })()`);

  // ---- default: score panel computed left 1562 (hudfix-score on) ----
  await goto(tr.origin + '/', 'default');
  const sd = await scoreInfo(); report.measurements.scoreDefault = sd;
  check('default: html has hudfix-score class; #score-panel computed left == 1562px, top 685px, width 356px, height 214px', /hudfix-score/.test(sd.htmlClass) && sd.left === '1562px' && sd.top === '685px' && sd.width === '356px' && sd.height === '214px', sd);
  // ---- ?hudfix=off: left 1564, no class ----
  await goto(tr.origin + '/?hudfix=off', 'hudfix-off');
  const so = await scoreInfo(); report.measurements.scoreHudfixOff = so;
  check('?hudfix=off: html lacks hudfix-score; #score-panel computed left == 1564px (base rule, no 2px side effect)', !/hudfix-score/.test(so.htmlClass) && so.left === '1564px', so);
  // ---- ?mainmenu=0 kill switch: new page (state must re-init per load) ----
  await goto(tr.origin + '/?mainmenu=0', 'mainmenu-0');
  const m0 = await ev(`(() => { const s = window.__GAME_UI__.api.getMainMenuState(); const ic = document.querySelector('#menu-open'); const cs = getComputedStyle(ic); const el = document.querySelector('#mainmenu'); return { enabled: s.enabled, open: s.open, visible: s.visible, hiddenAttr: el.hidden, icon: { pointerEvents: cs.pointerEvents, cursor: cs.cursor, title: ic.title, inline: ic.style.pointerEvents || null } }; })()`);
  await ev('window.focus(); document.activeElement && document.activeElement.blur && document.activeElement.blur(); 1');
  await key('Escape', 'Escape', 27); await sleep(400);
  const m0Esc = await ev('(() => { const s = window.__GAME_UI__.api.getMainMenuState(); return { open: s.open, visible: s.visible }; })()');
  // real click at the icon centre must not open (pointer-events none → hit falls through)
  const ic = await ev(`(() => { const r = document.querySelector('#menu-open').getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; })()`);
  const hit0 = await ev(`(() => { const e = document.elementFromPoint(${ic.x}, ${ic.y}); return e ? { id: e.id || null, tag: e.tagName } : null; })()`);
  await click(ic.x, ic.y); await sleep(400);
  const m0Click = await ev('(() => { const s = window.__GAME_UI__.api.getMainMenuState(); return { open: s.open, visible: s.visible }; })()');
  // API is no-op as well
  const m0Api = await ev('(async () => { const r = await window.__GAME_UI__.api.openMainMenu(); const s = window.__GAME_UI__.api.getMainMenuState(); return { returned: r && r.open, open: s.open, visible: s.visible }; })()', true);
  await sleep(300);
  const m0Urls = [...new Set(report.responses.filter((r) => r.phase === 'mainmenu-0' && /^\/mainmenu\//.test(r.url)).map((r) => r.url))];
  report.measurements.mainmenu0 = { m0, esc: m0Esc, click: m0Click, api: m0Api, iconCentre: ic, hit0, mainmenuRequests: m0Urls };
  check('?mainmenu=0: enabled=false, open=false/visible=false, #mainmenu stays hidden, icon pointer-events none (not armed; cursor/title not set)', m0.enabled === false && m0.open === false && m0.visible === false && m0.hiddenAttr === true && m0.icon.pointerEvents === 'none' && m0.icon.inline === null && !/主菜单/.test(m0.icon.title || ''), m0);
  check('?mainmenu=0: REAL Esc → stays closed; REAL click on icon centre (elementFromPoint = ' + (hit0 && hit0.id || hit0 && hit0.tag) + ', not the icon) → stays closed; api.openMainMenu() no-op → open false; zero /mainmenu/ requests', m0Esc.open === false && m0Esc.visible === false && hit0 && hit0.id !== 'menu-open' && m0Click.open === false && m0Click.visible === false && m0Api.open === false && m0Api.returned !== true && m0Urls.length === 0, { esc: m0Esc, click: m0Click, api: m0Api, hit0, urls: m0Urls });
  // ---- sanity on ?mainmenu=0 after reload: default again on plain URL would need reload; also record ?mainmenu=1 compat (explicit) ----
  await goto(tr.origin + '/?mainmenu=1', 'mainmenu-1');
  const m1 = await ev('(() => { const s = window.__GAME_UI__.api.getMainMenuState(); return { enabled: s.enabled, open: s.open }; })()');
  report.measurements.mainmenu1 = m1;
  check('?mainmenu=1 compat: enabled=true, closed at boot', m1.enabled === true && m1.open === false, m1);
  // ---- final classification ----
  const realHttpErr = report.httpErrors.filter((e) => !/\/ui-afri\/civ\/incas\.png$/.test(e.url));
  const realLog = report.logErrors.filter((e) => !/\/ui-afri\/civ\/incas\.png$/.test(e.url || ''));
  check('no runtime exceptions / console.error; only HTTP error is pre-existing incas.png 404; no other Log errors/warnings', report.exceptions.length === 0 && report.consoleErrors.length === 0 && realHttpErr.length === 0 && realLog.length === 0, { exceptions: report.exceptions, consoleErrors: report.consoleErrors, realHttpErr, realLog, logCount: report.logErrors.length });
  report.ok = report.checks.length > 0 && report.checks.every((c) => c.ok);
} catch (e) { report.ok = false; report.fatal = String(e && e.stack || e); console.error(e); }
finally {
  try { if (ws) { await Promise.race([send('Browser.close'), sleep(1500)]); } } catch (_) {}
  try { ws?.close(); } catch (_) {}
  if (chrome) { for (let i = 0; i < 40 && chrome.exitCode === null; i++) await sleep(100); if (chrome.exitCode === null) { try { chrome.kill('SIGTERM'); } catch (_) {} await sleep(600); if (chrome.exitCode === null) { try { chrome.kill('SIGKILL'); } catch (_) {} } } }
  try { server?.kill('SIGKILL'); } catch (_) {}
  try { tr?.close(); } catch (_) {}
  report.finishedAt = new Date().toISOString();
  fs.writeFileSync(path.join(WORK, 'results', 'r25-extra-probe.json'), JSON.stringify(report, null, 2));
  fs.writeFileSync(path.join(WORK, 'logs', 'r25-extra-probe-server.log'), serverLog);
  console.log((report.ok ? 'ALL OK ' : 'SOME FAIL ') + report.checks.filter((c) => c.ok).length + '/' + report.checks.length);
  process.exit(report.ok ? 0 : 1);
}
