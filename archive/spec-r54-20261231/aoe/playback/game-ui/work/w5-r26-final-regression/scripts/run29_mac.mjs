#!/usr/bin/env node
// W5-R25 bounded regression: run29 HUD verification (t84) copied from w5-r22-hud-gate/scripts/run29_mac.mjs with VSNAP=snapshot-cand; one fresh single-page headless Chrome + one temp server (port 0).
// Covers: hud-extra data (team/speed/final stats), R2-04 scoreboard DOM order/dual scores/strike state,
// R2-03 clock suffix, R2-06 TC card + enemy barracks card (selection through the public API),
// and stats tabs 2-5 (military/economy/technology/society) data + screenshots + tab 6 empty state.
// Report -> work/run29-hud-verify.json; shots -> work/run29-shots/.
import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import { spawn, execFileSync } from 'node:child_process'; import { fileURLToPath } from 'node:url';
import { startTransport } from './transport.mjs';
// W5-R21: strip harness proxy env (loopback CDP must never go through 127.0.0.1:50310)
for (const k of ['http_proxy', 'HTTP_PROXY', 'https_proxy', 'HTTPS_PROXY', 'all_proxy', 'ALL_PROXY', 'NODE_USE_ENV_PROXY']) delete process.env[k];
process.env.NO_PROXY = process.env.no_proxy = '127.0.0.1,localhost';
const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url)), GUI = '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui', OUTDIR = path.resolve(SCRIPT_DIR, '..'), WORK = path.join(OUTDIR, 'tmp', 'run29');
const VARIANT = process.env.W5_VARIANT || 'prod-r24'; const VSNAP = path.join(OUTDIR, VARIANT === 'base' ? 'snapshot-base' : 'snapshot-cand'); fs.mkdirSync(WORK, { recursive: true });
const SHOTS = path.join(OUTDIR, 'shots', 'run29'); fs.mkdirSync(SHOTS, { recursive: true });
const RUN = new Date().toISOString().replace(/[:.]/g, '-'); const CHROME = process.env.SMOKE_CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms)); const TMP = path.join(WORK, 'tmp'); fs.mkdirSync(TMP, { recursive: true });
function freeMB() { try { return Math.round(os.freemem() / 1048576); } catch (_) { return null; } }
function chromeTree(prefix) { try { const out = execFileSync('ps', ['-axo', 'pid=,rss=,command='], { encoding: 'utf8' }).trim(); const procs = out.split(/\r?\n/).filter((l) => l.includes(prefix)).map((l) => { const m = l.trim().match(/^(\d+)\s+(\d+)\s+(.*)$/); if (!m) return null; const cmd = m[3]; const type = /--type=renderer/.test(cmd) ? 'renderer' : (/--type=gpu-process/.test(cmd) ? 'gpu' : 'browser'); return { pid: Number(m[1]), type, mb: Math.round(Number(m[2]) / 102.4) / 10 }; }).filter(Boolean); const renderers = procs.filter((p) => p.type === 'renderer'); return { count: procs.length, totalMB: Math.round(procs.reduce((a, p) => a + p.mb, 0) * 10) / 10, maxRendererMB: renderers.length ? Math.max(...renderers.map((p) => p.mb)) : 0, procs }; } catch (e) { return { error: String(e).slice(0, 160) }; } }
const report = { schema: 'aoe-game-ui-run29-hud/1', variant: VARIANT, variantSnapshot: VSNAP, generated_at: new Date().toISOString(), run: RUN, browser: CHROME, preflight: {}, checks: [], shots: [], consoleErrors: [], cleanup: null };
let server = null, transport = null, port = 0, origin = '', serverLog = ''; let chrome = null, ws = null, sessionId = null, nextId = 1, pending = new Map(), scenarioPrefix = '';
function cdp(method, params = {}) { return new Promise((res, rej) => { if (!ws || ws.readyState !== 1) return rej(new Error('cdp ws not open (' + method + ')')); const id = nextId++; const ms = method === 'Page.navigate' ? 120000 : 45000; const timer = setTimeout(() => { if (pending.has(id)) pending.delete(id); rej(new Error('cdp timeout ' + ms + 'ms: ' + method)); }, ms); const done = (fn) => (v) => { clearTimeout(timer); fn(v); }; pending.set(id, { res: done(res), rej: done(rej), method }); ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) })); }); }
const js = async (expression) => { const r = await cdp('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true, userGesture: true }); if (r.exceptionDetails) throw new Error('page eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text)); return r.result?.value; };
const api = (method, ...a) => js(`window.__GAME_UI__.api.${method}(${a.map((x) => JSON.stringify(x)).join(',')})`);
const state = () => api('getState'); const settle = async () => { const r = await api('waitAssets', 20000); await sleep(250); return r; };
async function waitFor(fn, timeout = 60000, label = 'condition') { const t = Date.now(); let le = null; while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { le = e; } await sleep(100); } throw new Error('timeout ' + label + (le ? ': ' + le.message : '')); }
function check(name, ok, detail = '') { report.checks.push({ name, ok: !!ok, detail: String(detail) }); console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}  [${String(detail).slice(0, 220)}]`); }
async function launch() {
  scenarioPrefix = `run29-profile-${RUN}`; const profile = path.join(WORK, scenarioPrefix), cache = path.join(WORK, `run29-cache-${RUN}`); fs.mkdirSync(profile, { recursive: true }); fs.mkdirSync(cache, { recursive: true });
  const MINFREE = Number(process.env.RUN29_MIN_FREE || 1800);
  { const tw = Date.now(); while ((freeMB() ?? 0) < MINFREE && Date.now() - tw < 90000) await sleep(2000); }
  const f0 = freeMB(); report.preflight = { freeMB: f0, minFreeGateMB: MINFREE }; if (!(f0 >= MINFREE)) throw new Error('freeMB below ' + MINFREE + ': ' + f0);
  const chromeArgs = ['--headless=new', '--autoplay-policy=no-user-gesture-required', '--disable-gpu', '--hide-scrollbars', '--mute-audio', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-default-apps', '--disable-background-networking', '--disable-component-update', '--disable-sync', '--disable-breakpad', '--disable-crash-reporter', '--password-store=basic', '--use-mock-keychain', '--disable-features=Translate,MediaRouter,OptimizationHints,CalculateNativeWinOcclusion', '--window-size=1920,1080', '--force-device-scale-factor=1', '--remote-debugging-port=0', `--user-data-dir=${profile}`, `--disk-cache-dir=${cache}`, `--crash-dumps-dir=${path.join(WORK, 'crash')}`, 'about:blank'];
  if (!chromeArgs.includes('--headless=new')) throw new Error('REFUSING to spawn run29 Chrome without --headless=new');
  report.headless = true; report.chromeArgs = chromeArgs;
  chrome = spawn(CHROME, chromeArgs, { windowsHide: true, stdio: ['ignore', 'ignore', 'pipe'], env: { ...process.env, TEMP: TMP, TMP, LOCALAPPDATA: path.join(WORK, 'localappdata'), APPDATA: path.join(WORK, 'appdata') } });
  report.chromePid = chrome.pid;
  chrome.stderr.on('data', () => {}); nextId = 1; pending = new Map();
  const devFile = path.join(profile, 'DevToolsActivePort'); const dev = await waitFor(() => { if (!fs.existsSync(devFile)) return null; const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); return l.length >= 2 ? { port: +l[0], path: l[1] } : null; }, 25000, 'DevToolsActivePort');
  ws = new WebSocket(`ws://127.0.0.1:${dev.port}${dev.path}`);
  await new Promise((res, rej) => { const t = setTimeout(() => rej(new Error('ws open timeout 15000ms')), 15000); ws.addEventListener('open', () => { clearTimeout(t); res(); }, { once: true }); ws.addEventListener('error', (e) => { clearTimeout(t); rej(new Error('ws open error: ' + (e?.message || e?.type || 'error'))); }, { once: true }); });
  ws.addEventListener('close', () => { for (const [, p] of pending) { try { p.rej(new Error('websocket closed while awaiting ' + p.method)); } catch (_) {} } pending.clear(); });
  ws.addEventListener('message', (ev) => { const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString()); if (m.id) { const p = pending.get(m.id); pending.delete(m.id); m.error ? p.rej(new Error(m.method + ': ' + m.error.message)) : p.res(m.result); return; } if (m.method === 'Runtime.exceptionThrown') report.consoleErrors.push('exception: ' + (m.params.exceptionDetails?.exception?.description || m.params.exceptionDetails?.text || '').slice(0, 400)); if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') report.consoleErrors.push('console.error: ' + (m.params.args || []).map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 400)); });
  const { targetId } = await cdp('Target.createTarget', { url: 'about:blank' }); sessionId = (await cdp('Target.attachToTarget', { targetId, flatten: true })).sessionId;
  for (const d of ['Runtime', 'Page', 'Network']) await cdp(d + '.enable');
  await cdp('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  await cdp('Page.navigate', { url: origin + '/' });
  await waitFor(async () => { const s = await js('window.__GAME_UI__ && window.__GAME_UI__.api.getState ? window.__GAME_UI__.api.getState() : null'); if (s && s.ready) return s; if (s && s.errors) throw new Error('page error ' + s.errors); return null; }, 120000, 'ready');
  await sleep(700); await settle(); await waitFonts(); await sleep(250);
}
async function waitFonts() {
  // W5-R21 bounded wait: fonts finish after ready on this host (R14: 3.8s; R21 smoke: ~60s). Bounded 150s, does not change assertions.
  const tw = Date.now(); let fw = null;
  while (Date.now() - tw < 150000) { try { fw = await js(`(() => ({ l: !!(window.UIFonts && window.UIFonts.isLoaded && window.UIFonts.isLoaded()), s: window.UIFonts && window.UIFonts.stats ? window.UIFonts.stats() : null }))()`); } catch (_) { fw = null; } if (fw && fw.l && fw.s && fw.s.pages === 6 && fw.s.totalPages === 6 && fw.s.decodes === 6) break; await sleep(2000); }
  (report.fontWaits = report.fontWaits || []).push({ waitedMs: Date.now() - tw, pages: fw?.s?.pages ?? null, decodes: fw?.s?.decodes ?? null });
  return fw;
}
async function close() { try { await Promise.race([cdp('Browser.close'), sleep(1500)]); } catch (_) {} try { ws?.close(); } catch (_) {} if (chrome) { const t = Date.now(); while (chrome.exitCode === null && chrome.signalCode === null && Date.now() - t < 8000) await sleep(150); if (chrome.exitCode === null && chrome.signalCode === null) { try { chrome.kill(); } catch (_) {} await sleep(1200); } } await sleep(500); const remain = chromeTree(scenarioPrefix); chrome = null; ws = null; sessionId = null; pending = new Map(); return remain; }
async function shot(name) { await sleep(300); const r = await cdp('Page.captureScreenshot', { format: 'png', fromSurface: true, captureBeyondViewport: false }); const buf = Buffer.from(r.data, 'base64'); fs.writeFileSync(path.join(SHOTS, name), buf); const rec = { file: name, bytes: buf.length, width: buf.readUInt32BE(16), height: buf.readUInt32BE(20), sha256: (await import('node:crypto')).createHash('sha256').update(buf).digest('hex') }; report.shots.push(rec); console.log('SHOT', name, rec.width + 'x' + rec.height, Math.round(buf.length / 1024) + 'KB', rec.sha256.slice(0, 12)); return rec; }
async function gotoFrame(f) { await api('seekFrame', f); await sleep(120); await api('apReset'); await sleep(300); await api('cameraReset'); await sleep(300); await settle(); await sleep(350); }
try {
  server = spawn(process.execPath, ['--max-old-space-size=320', path.join(GUI, 'server.mjs'), '--port', '0'], { cwd: GUI, windowsHide: true, stdio: ['ignore', 'pipe', 'pipe'], env: { ...process.env, TEMP: TMP, TMP } });
  server.stdout.on('data', (d) => { serverLog += d.toString(); const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(serverLog); if (m && !port) { port = Number(m[1]); origin = `http://127.0.0.1:${port}`; } }); server.stderr.on('data', (d) => { serverLog += d.toString(); });
  await waitFor(() => port > 0, 15000, 'server port');
  report.upstream = { pid: server.pid, port };
  // W5-R21 TRANSPORT ADAPTATION: loopback gzip/static proxy in front of the private server.mjs; serves byte-identical disk files (app.js from public/, static shells from snapshot copies) + forwards API. Only content-encoding differs; all behavioral assertions unchanged.
  transport = await startTransport({ GUI, upPort: port, app: path.join(VSNAP, 'app.js'), snap: VSNAP });
  origin = transport.origin; report.origin = origin; report.transport = transport.transport;
  report.transportDeviation = 'same as R21 smoke: gzip static loopback proxy, byte-identical files, API forwarded to ephemeral server.mjs; raw loopback measured ~100KB/s; wait budgets extended (fonts) because this host loads ~15x slower than R14; flags identical to R14 (headless=new, --disable-gpu).';
  await launch();
  const ex = await js(`(() => { const e = window.__GAME_UI__.state.extra; return e ? { schema: e.schema, teams: e.teams, gameSpeed: e.gameSpeed, turboEnabled: e.turboEnabled, players: Object.keys(e.players).length, wondersP1: e.players['1'].soc.wonders, researchPct: e.players['1'].tech.researchPct } : null; })()`);
  report.extra = ex;
  check('hud-extra.json loaded: raw team 1-4=1 / 5-8=2, gameSpeed 2, turbo true, 8 players', !!ex && ex.schema === 'hud-extra/2' && ex.gameSpeed === 2 && ex.turboEnabled === true && [1, 2, 3, 4].every((k) => ex.teams[k] === 1) && [5, 6, 7, 8].every((k) => ex.teams[k] === 2) && ex.players === 8, JSON.stringify(ex));
  {
    const s0 = await state(); const dc = s0.ap && s0.ap.decayLite;
    check('t93: decay-lite is OFF by default (summary read=48, merged=0, liteUsable=297, limits 48/60/240)', !!dc && dc.enabled === false && dc.requested === false && dc.summaryLoaded === true && dc.sprites === 48 && dc.merged === 0 && dc.error === null && s0.ap.liteUsable === 297 && s0.ap.budgetMB === 48 && s0.ap.pageSlots === 60 && s0.ap.maxImgs === 240, JSON.stringify(dc) + ' liteUsable=' + s0.ap?.liteUsable);
  }
  const dom = () => js(`(() => { const rows = [...document.querySelectorAll('#score-rows .score-row')].map((r) => ({ k: +r.dataset.k, team: r.dataset.team, text: r.textContent, pk: r.querySelector('.pk')?.textContent, civ: r.querySelector('.civ')?.getAttribute('src'), age: r.querySelector('.age')?.getAttribute('src') })); const cs = rows.length ? getComputedStyle(document.querySelector('#score-rows .score-row .nm')) : null; return { rows, title: !!document.querySelector('.score-title'), panel: !!document.querySelector('#score-panel'), hidden: window.__GAME_UI__.state.scoreboardKey }; })()`);
  // ---- frame 6780 (reference 10) ----
  await gotoFrame(6780); await api('clearSelection'); await sleep(200);
  const s6780 = await state(); await shot('run29-hud-6780-1920x1080.png');
  const d6780 = await dom();
  report.frame6780 = { state: { frame: s6780.frame, timeMs: s6780.timeMs, selectedId: s6780.selectedId }, dom: d6780 };
  check('6780: scoreboard DOM order = team1 P4,P3,P2,P1 then team2 P8,P7,P6,P5', d6780.rows.map((r) => r.k).join(',') === '4,3,2,1,8,7,6,5', d6780.rows.map((r) => r.k).join(','));
  check('6780: dual scores are floor(current)/floor(team mean): P4 18978/16401, P5 5379/8546', d6780.rows[0].text.includes('18978/16401') && d6780.rows[7].text.includes('5379/8546'), d6780.rows[0].text + ' | ' + d6780.rows[7].text);
  check('6780: no score title; each row has civ emblem + age badge; P5 row is struck (lost)', d6780.title === false && d6780.rows.every((r) => r.civ && r.age) && d6780.rows[7].k === 5, d6780.rows.map((r) => r.age.split('/').pop()).join(' '));
  const sbBackgrounds = await js(`(() => [...document.querySelectorAll('#score-rows .score-row')].map((r) => ({ k: r.dataset.k, pkbg: getComputedStyle(r.querySelector('.pk')).backgroundColor, nm: getComputedStyle(r.querySelector('.nm')).color, strike: getComputedStyle(r.querySelector('.nm')).textDecorationLine })))()`);
  report.frame6780.domColors = sbBackgrounds;
  check('6780: player-colour blocks/name text (P4 yellow, P3 green, P2 red, P1 blue); P5 struck', sbBackgrounds[0].pkbg === 'rgb(253, 253, 0)' && sbBackgrounds[1].pkbg === 'rgb(0, 253, 0)' && sbBackgrounds[2].pkbg === 'rgb(253, 0, 0)' && sbBackgrounds[3].pkbg === 'rgb(64, 90, 253)' && sbBackgrounds[7].strike.includes('line-through'), JSON.stringify(sbBackgrounds.map((x) => x.pkbg + '/' + x.strike)));
  // ---- clock suffix check at 6780 ----
  const clockDom = await js(`({ clock: document.querySelector('#clock-main').textContent, subVisible: !!document.querySelector('.clock-sub')?.offsetParent, badge: !!document.querySelector('#badge')?.offsetParent, seek: !!document.querySelector('#seekbar')?.offsetParent, preset: document.querySelector('#stage').dataset.preset })`);
  report.clock = clockDom;
  check('R2-03: clock DOM = HH:MM:SS + (快 - 2.0) (极限); native hides clock sub/badge/seekbar', /^\d\d:\d\d:\d\d \(快 - 2\.0\) \(极限\)$/.test(clockDom.clock) && clockDom.subVisible === false && clockDom.badge === false && clockDom.seek === false && clockDom.preset === 'native', clockDom.clock);
  // ---- frame 9486: end prompt (reference 01), then 返回地图 -> terminal HUD (reference 02) ----
  await gotoFrame(9486);
  await waitFor(async () => { const e = await api('getEndState'); return e.open && e.drawn; }, 20000, 'end prompt');
  await sleep(200);
  const end1 = await api('getEndState');
  const endVis = await js(`(() => { const g=(s)=>getComputedStyle(document.querySelector(s)); return { screenHidden: document.querySelector('#end-screen').hidden, res: g('#res-wood').visibility, hudtext: g('#hudtext').visibility, btnStats: g('#btnStats').visibility, map: g('#map').visibility }; })()`);
  report.endPrompt = { state: end1, visibility: endVis };
  await shot('run29-end-01-replay-complete-1920x1080.png');
  check('9486: end prompt auto-opens over the final frame (ref 01) with the HUD hidden', end1.open === true && end1.drawn === true && endVis.screenHidden === false && endVis.res === 'hidden' && endVis.hudtext === 'hidden' && endVis.btnStats === 'hidden' && endVis.map !== 'hidden', JSON.stringify(end1) + ' ' + JSON.stringify(endVis));
  await js(`(() => { for (const k of [' ', 'ArrowRight', 'ArrowLeft', 'Home', 'End']) window.dispatchEvent(new KeyboardEvent('keydown', { key: k, bubbles: true, cancelable: true })); return true; })()`);
  await sleep(350);
  const endKeys = await api('getEndState'); const stKeys = await state();
  const wheelBlocked = await js(`(() => { const e = new WheelEvent('wheel', { deltaY: -300, bubbles: true, cancelable: true }); return !document.querySelector('#map').dispatchEvent(e); })()`);
  check('end prompt blocks Space/arrows/Home/End/wheel; frame stays 9486 and playback stays paused', endKeys.open === true && stKeys.frame === 9486 && stKeys.playing === false && wheelBlocked === true, JSON.stringify({ open: endKeys.open, frame: stKeys.frame, playing: stKeys.playing, wheelBlocked }));
  await js(`document.querySelector('#end-leave').click()`); await sleep(200);
  const leaveNote = await js(`(() => { const n = document.querySelector('#end-note'); return n.hidden ? '' : n.textContent; })()`);
  const endLeave = await api('getEndState');
  check('离开地图 stays disabled-in-place: prompt remains, no navigation, explicit Chinese note', endLeave.open === true && endLeave.note.indexOf('不可离开地图') >= 0 && leaveNote.indexOf('不可离开地图') >= 0, leaveNote);
  await api('openStats', 1); await waitFor(async () => { const g = await api('getStatsState'); return g.open && g.loaded && !g.loading; }, 30000, 'stats over prompt'); await sleep(300);
  const overVis = await js(`(() => { const g=(s)=>getComputedStyle(document.querySelector(s)); return { stats: g('#stats-screen').visibility, hidden: document.querySelector('#stats-screen').hidden }; })()`);
  check('统计 overlay opens above the end prompt (z 40 > 30) and the prompt state is preserved', overVis.stats !== 'hidden' && overVis.hidden === false && (await api('getEndState')).open === true, JSON.stringify(overVis));
  await api('closeStats'); await sleep(300);
  check('closing stats returns to the still-open end prompt at 9486', (await api('getEndState')).open === true && (await state()).frame === 9486, '');
  await js(`document.querySelector('#end-return').click()`); await sleep(400);
  const endClosed = await api('getEndState'); const s9486 = await state();
  await shot('run29-hud-9486-1920x1080.png');
  const hudBack = await js(`(() => ({ res: getComputedStyle(document.querySelector('#res-wood')).visibility, btnStatsHidden: document.querySelector('#btnStats').hidden, screenHidden: document.querySelector('#end-screen').hidden }))()`);
  report.endPrompt.afterReturn = { state: endClosed, state9486: { frame: s9486.frame, playing: s9486.playing }, hudBack };
  check('返回地图 closes the prompt, keeps frame 9486 (no seek/replay), HUD and 统计 button are back', endClosed.open === false && s9486.frame === 9486 && s9486.playing === false && hudBack.res !== 'hidden' && hudBack.btnStatsHidden === false && hudBack.screenHidden === true, JSON.stringify({ ...hudBack, frame: s9486.frame }));
  const d9486 = await dom(); report.frame9486 = { state: { frame: s9486.frame, timeMs: s9486.timeMs, selectedId: s9486.selectedId }, dom: d9486 };
  check('9486: order = P3,P4,P2,P1,P8,P7,P5,P6', d9486.rows.map((r) => r.k).join(',') === '3,4,2,1,8,7,5,6', d9486.rows.map((r) => r.k).join(','));
  check('9486: denominators 25686 (team1) / 7158 (team2); P3 29456/25686, P6 5383/7158', d9486.rows[0].text.includes('29456/25686') && d9486.rows[7].text.includes('5383/7158'), d9486.rows[0].text + ' | ' + d9486.rows[7].text);
  const strike9486 = await js(`[...document.querySelectorAll('#score-rows .score-row')].map((r) => getComputedStyle(r.querySelector('.nm')).textDecorationLine)`);
  check('9486: four lost team-2 rows struck (P8,P7,P5,P6), team-1 rows not', strike9486.slice(4).every((s) => s.includes('line-through')) && strike9486.slice(0, 4).every((s) => !s.includes('line-through')), JSON.stringify(strike9486));
  // ---- frame 5745 selected TC (reference 14) ----
  await gotoFrame(5745); await api('selectEntity', 2751); await sleep(500);
  const s5745 = await state(); const e5745 = await api('getEntity', 2751); await shot('run29-hud-5745-tc-1920x1080.png');
  const vis5745 = await js(`({ record: !document.querySelector('#record-table').hidden, selbg: !document.querySelector('#sel-bg').hidden, sel: !document.querySelector('#selection').hidden })`);
  report.frame5745 = { state: { frame: s5745.frame, selectedId: s5745.selectedId }, entity: { i: e5745.i, m: e5745.m, o: e5745.o, hp: e5745.hp, mh: e5745.mh, q: e5745.q, pa: e5745.pa }, visibility: vis5745 };
  check('5745: TC entity 2751 selected; hp 4693/4800; q shows villager 293; record table hidden, AFRI selection panel shown, native DOM debug hidden', s5745.selectedId === 2751 && e5745.hp === 4693 && e5745.mh === 4800 && e5745.q[0][0] === 293 && vis5745.record === false && vis5745.selbg === true && vis5745.sel === false, JSON.stringify({ sel: s5745.selectedId, hp: [e5745.hp, e5745.mh], q: e5745.q, ...vis5745 }));
  // ---- frame 7412 enemy barracks (old reference 18) ----
  await gotoFrame(7412); await api('selectEntity', 3740); await sleep(500);
  const s7412 = await state(); const e7412 = await api('getEntity', 3740); await shot('run29-hud-7412-barracks-1920x1080.png');
  report.frame7412 = { state: { frame: s7412.frame, selectedId: s7412.selectedId }, entity: { i: e7412.i, m: e7412.m, o: e7412.o, hp: e7412.hp, mh: e7412.mh } };
  check('7412: enemy barracks entity 3740 (owner P8, hp 1800/1800) selected', s7412.selectedId === 3740 && e7412.m === 12 && e7412.o === 8 && e7412.hp === 1800 && e7412.mh === 1800, JSON.stringify({ sel: s7412.selectedId, m: e7412.m, o: e7412.o, hp: e7412.hp }));
  await api('clearSelection'); await sleep(300); const visAfter = await js(`({ record: !document.querySelector('#record-table').hidden, selbg: !document.querySelector('#sel-bg').hidden })`);
  check('clearSelection restores the default record table (record visible, selection bg hidden)', visAfter.record === true && visAfter.selbg === false, JSON.stringify(visAfter));
  // ---- stats tabs through the visible 统计 button (after 返回地图 closed the prompt) ----
  await gotoFrame(9486);
  await waitFor(async () => { const e = await api('getEndState'); return e.open && e.drawn; }, 20000, 'end prompt re-open');
  await js(`document.querySelector('#end-return').click()`); await sleep(400);
  await js(`(() => { document.querySelector('#btnStats').click(); return true; })()`);
  await waitFor(async () => { const g = await api('getStatsState'); return g.open && g.loaded && !g.loading; }, 30000, 'stats loaded'); await sleep(300);
  const g1 = await api('getStatsState'); await shot('run29-stats-score-1920x1080.png');
  const REF = { 1: [1663, 7989, 5493, 260, 15405], 2: [7290, 13343, 6922, 1300, 28855], 3: [8429, 13881, 6106, 1040, 29456], 4: [5054, 15359, 7186, 1430, 29029], 5: [174, 4924, 333, 0, 5431], 6: [2191, 704, 2488, 0, 5383], 7: [3114, 920, 3421, 390, 7845], 8: [7351, 589, 2036, 0, 9976] };
  check('stats tab1: score page still shows the 40/40 reference-04 values', g1.tab === 1 && g1.rows.length === 8 && g1.rows.every((r) => { const e = REF[r.k]; return r.military === e[0] && r.economy === e[1] && r.technology === e[2] && r.society === e[3] && r.total === e[4]; }), g1.rows.map((r) => r.k + ':' + [r.military, r.economy, r.technology, r.society, r.total].join('/')).join(' '));
  check('stats team column now from raw resolvedTeamId-1: P1-4=1, P5-8=2', g1.rows.every((r) => r.team === (r.k <= 4 ? 1 : 2)) && g1.teamSource.includes('resolvedTeamId'), g1.teamSource);
  const expStars = { 1: [false, false, false, false, false], 2: [false, false, false, false, false], 3: [true, false, false, false, true], 4: [false, true, true, true, false], 5: [false, false, false, false, false], 6: [false, false, false, false, false], 7: [false, false, false, false, false], 8: [false, false, false, false, false] };
  check('stats tab1: crowns P1-4, MVP P3/P8, stars unchanged (P3 military/total, P4 economy/technology/society)', g1.rows.every((r) => r.crown === (r.k <= 4) && r.mvp === (r.k === 3 || r.k === 8) && JSON.stringify(r.stars) === JSON.stringify(expStars[r.k])), JSON.stringify(g1.rows.map((r) => ({ k: r.k, c: r.crown, m: r.mvp, s: r.stars }))));
  // click tab 2 through the hotspot, then API for the rest
  await js(`document.querySelector('.st-tab[data-tab="2"]').click()`); await sleep(350);
  const g2 = await api('getStatsState'); await shot('run29-stats-tab2-military-1920x1080.png');
  const MIL = { head: ['击杀的单位数', '单位损失数', '建筑摧毁数', '建筑损失数', '单位招降数', '最大军队数'], cells: [[121, 343, 8, 1, 0, 84], [425, 245, 54, 0, 0, 358], [431, 222, 87, 0, 1, 360], [208, 46, 71, 0, 0, 365], [13, 46, 0, 15, 0, 8], [157, 371, 0, 45, 0, 123], [185, 296, 0, 81, 1, 146], [497, 470, 1, 79, 0, 176]], stars: [[0, 0, 0, 0, 0, 0], [0, 0, 0, 1, 0, 0], [0, 0, 1, 1, 1, 0], [0, 1, 0, 1, 0, 1], [0, 1, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 1, 0], [1, 0, 0, 0, 0, 0]] };
  report.tab2 = { tab: g2.tab, detail: g2.detail[2] };
  check('stats tab2 military click: active tab=2, headers = reference 05, 48/48 cells equal reference', g2.tab === 2 && JSON.stringify(g2.detail[2].headers) === JSON.stringify(MIL.head) && g2.detail[2].rows.every((r, i) => r.cells.map(Number).join(',') === MIL.cells[i].join(',')) && g2.detail[2].rows.every((r, i) => r.stars.map(Number).join(',') === MIL.stars[i].join(',')), JSON.stringify(g2.detail[2].rows[0]));
  await api('setStatsTab', 3); await sleep(300); const g3 = await api('getStatsState'); await shot('run29-stats-tab3-economy-1920x1080.png');
  const ECO = { head: ['食物采集数', '木材采集数', '石料采集数', '黄金采集数', '贸易利润', '贡品发送/获得数'], cells: [['1569', '169', '0', '2264', '1252', '14000/6600'], ['12566', '5847', '786', '11948', '4439', '3300/10200'], ['13844', '5972', '1079', '9074', '3523', '4200/7100'], ['15099', '6674', '1079', '12188', '5465', '6100/3700'], ['167', '217', '0', '0', '0', '0/0'], ['184', '1137', '0', '3440', '406', '7253/4423'], ['210', '371', '0', '1570', '868', '400/7653'], ['188', '370', '0', '875', '422', '4423/0']], stars: [[0, 0, 0, 0, 0, 1], [0, 0, 0, 0, 0, 1], [0, 0, 1, 0, 0, 0], [1, 1, 1, 1, 1, 0], [0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0]] };
  report.tab3 = { tab: g3.tab, detail: g3.detail[3] };
  check('stats tab3 economy: headers = reference 06, 48/48 cells equal reference, stars incl. P1/P2 tribute', g3.tab === 3 && JSON.stringify(g3.detail[3].headers) === JSON.stringify(ECO.head) && g3.detail[3].rows.every((r, i) => r.cells.join('|') === ECO.cells[i].join('|')) && g3.detail[3].rows.every((r, i) => r.stars.map(Number).join(',') === ECO.stars[i].join(',')), JSON.stringify(g3.detail[3].rows[0]));
  await api('setStatsTab', 4); await sleep(300); const g4 = await api('getStatsState'); await shot('run29-stats-tab4-technology-1920x1080.png');
  const TECH = { head: ['封建时代', '城堡时代', '帝王时代', '已探索地图百分比', '研究数量', '研究百分比'], cells: [['00:01:16', '00:06:20', '00:10:07', '65', '49', '—'], ['00:01:16', '00:04:25', '00:07:01', '99', '66', '—'], ['00:00:56', '00:03:34', '00:06:36', '99', '59', '—'], ['00:01:16', '00:03:46', '00:05:45', '92', '65', '—'], ['00:01:25', '-', '-', '18', '4', '—'], ['00:01:41', '00:04:00', '00:06:32', '51', '29', '—'], ['00:01:16', '00:04:00', '00:06:41', '35', '43', '—'], ['00:01:24', '00:04:34', '-', '42', '30', '—']], stars: [[0, 0, 0, 0, 0, 0], [0, 0, 0, 1, 1, 0], [1, 1, 0, 1, 0, 0], [0, 0, 1, 0, 0, 0], [0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0]] };
  report.tab4 = { tab: g4.tab, detail: g4.detail[4] };
  check('stats tab4 technology: 3 age times from hud-players + explored/researchCount from VPM; research % is — for all (unresolved)', g4.tab === 4 && JSON.stringify(g4.detail[4].headers) === JSON.stringify(TECH.head) && g4.detail[4].rows.every((r, i) => r.cells.join('|') === TECH.cells[i].join('|')) && g4.detail[4].rows.every((r, i) => r.stars.map(Number).join(',') === TECH.stars[i].join(',')), JSON.stringify(g4.detail[4].rows[3]));
  await api('setStatsTab', 5); await sleep(300); const g5 = await api('getStatsState'); await shot('run29-stats-tab5-society-1920x1080.png');
  const SOC = { head: ['世界奇观总数', '城堡总数', '圣物夺取数', '圣物产出黄金数', '最多村民数', '存活至结束'], cells: [['0', '2', '0', '0', '69', '是'], ['0', '10', '1', '228', '136', '是'], ['0', '8', '0', '0', '140', '是'], ['0', '11', '1', '333', '135', '是'], ['0', '0', '0', '0', '13', ''], ['0', '0', '0', '0', '33', ''], ['0', '3', '0', '0', '54', '是'], ['0', '0', '0', '0', '44', '']], stars: [[0, 0, 0, 0, 0, 0], [0, 0, 1, 0, 0, 0], [0, 0, 0, 0, 1, 0], [0, 1, 1, 1, 0, 0], [0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0]] };
  report.tab5 = { tab: g5.tab, detail: g5.detail[5] };
  check('stats tab5 society: 48/48 cells equal reference 09 (survived 是/blank), stars match; wonders all-zero candidate shows 0 with no star', g5.tab === 5 && JSON.stringify(g5.detail[5].headers) === JSON.stringify(SOC.head) && g5.detail[5].rows.every((r, i) => r.cells.join('|') === SOC.cells[i].join('|')) && g5.detail[5].rows.every((r, i) => r.stars.map(Number).join(',') === SOC.stars[i].join(',')), JSON.stringify(g5.detail[5].rows[7]));
  await api('setStatsTab', 6); await sleep(350); const g6 = await api('getStatsState'); await shot('run29-stats-tab6-timeline-empty-1920x1080.png');
  check('stats tab6 (时间表): explicit empty state, no detail rows', g6.tab === 6 && g6.detail[6] === undefined, JSON.stringify({ tab: g6.tab, keys: Object.keys(g6.detail) }));
  await api('setStatsTab', 1); await sleep(350); const g7 = await api('getStatsState');
  check('switching back to tab1 keeps the score data intact', g7.tab === 1 && g7.rows.length === 8 && g7.rows[0].total === 15405, JSON.stringify({ tab: g7.tab, rows: g7.rows.length }));
  const t0 = Date.now(); await api('closeStats'); await sleep(300); const sEnd = await state();
  check('closeStats returns to HUD at frame 9486', sEnd.frame === 9486, 'frame=' + sEnd.frame);
  // ---- t79 display interpolation (playing only; paused / seeking exact) ----
  {
    const it0 = await api('getInterpState');
    check('t79: interpolation defaults ON and is inactive while paused', it0.enabled === true && it0.active === false && it0.t === 0, JSON.stringify(it0));
    await api('seekFrame', 1201); await sleep(250);
    const pNext = await api('getDisplayPosition', 2959);
    await api('seekFrame', 1200); await sleep(300);
    const pCur = await api('getDisplayPosition', 2959);
    report.interp = { pair: { from: 1200, to: 1201, id: 2959, p0: pCur, p1: pNext } };
    check('t79: paused position is the exact row of the current frame', !!pCur && !!pNext && pCur.interp === false && pNext.interp === false && pCur.x !== pNext.x, JSON.stringify({ pCur, pNext }));
    await api('startInterpTrace', 2959, 500);
    await api('play');
    let caught = null; { const tW = Date.now(); while (Date.now() - tW < 6000) { const s = await api('getInterpState'); if (s.active === true && s.t > 0 && s.t < 1) { caught = s; break; } await sleep(30); } }
    await sleep(250);
    await api('pause'); await sleep(250);
    const trace = await api('getInterpTrace');
    report.interp.trace = trace; report.interp.caught = caught;
    const active = trace.filter((s) => s.active === true && s.x !== null && s.x !== undefined && s.t > 0 && s.t < 1);
    const activeFrames = [...new Set(active.map((s) => s.frame))];
    const exactRows = new Map();
    const rowsOf = async (f) => { if (!exactRows.has(f)) { const rr = await fetch(origin + '/api/frame?i=' + f); exactRows.set(f, (await rr.json()).rows); } return exactRows.get(f); };
    const errs = [];
    for (const f of activeFrames) {
      const A = (await rowsOf(f)).find((r) => r.i === 2959); const B = (await rowsOf(f + 1)).find((r) => r.i === 2959);
      if (!A || !B) continue;
      for (const s of active.filter((q) => q.frame === f)) errs.push(Math.abs(s.x - (A.x + (B.x - A.x) * s.t)) + Math.abs(s.y - (A.y + (B.y - A.y) * s.t)));
    }
    report.interp.activeSamples = { n: active.length, frames: activeFrames, ts: active.map((s) => s.t), maxErr: errs.length ? Math.max(...errs) : null };
    check('t79: while playing, drawn positions follow linear x/y interpolation of the same entity id between real frames f and f+1', active.length >= 1 && errs.length === active.length && Math.max(...errs) < 1e-5, JSON.stringify(report.interp.activeSamples));
    const byFr = {}; for (const s of active) (byFr[s.frame] = byFr[s.frame] || []).push(s);
    const multi = Object.values(byFr).filter((a) => a.length >= 2);
    const monoOk = multi.every((a) => a.every((s, i) => i === 0 || s.t >= a[i - 1].t));
    check('t79: sub-frame progress t stays inside (0,1) and advances monotonically across draws within a frame', active.length >= 1 && active.every((s) => s.t > 0 && s.t < 1) && monoOk, JSON.stringify({ byFrame: Object.fromEntries(Object.entries(byFr).map(([k, v]) => [k, v.map((s) => s.t)])), multi: multi.length }));
    const lookSeen = trace.some((s) => s.look === s.frame + 1);
    const frames = [...new Set(trace.map((s) => s.frame))];
    const afterPause = await api('getInterpState');
    report.interp.frames = frames; report.interp.afterPause = afterPause;
    const stP = await state(); report.interp.perf = { renders: stP.renders, renderMsAvg: stP.renderMsAvg, lastRenderMs: stP.lastRenderMs };
    check('t79: frame index stays real integers during interpolation; lookahead is used and dropped on pause', frames.length >= 1 && frames.every((f) => Number.isInteger(f) && f >= 1190 && f <= 1260) && lookSeen && afterPause.lookFrame === null && afterPause.active === false && afterPause.t === 0, JSON.stringify({ frames, lookSeen, afterPause }));
    const sp = await state();
    const exactF = await js(`(async () => { const j = await (await fetch('/api/frame?i=${sp.frame}')).json(); const r = j.rows.find((x) => x.i === 2959); return r ? { x: r.x, y: r.y } : null; })()`);
    const pPaused = await api('getDisplayPosition', 2959);
    const exactOk = exactF === null ? pPaused === null : (!!pPaused && pPaused.interp === false && pPaused.x === exactF.x && pPaused.y === exactF.y);
    check('t79: after pause the display position equals the exact real-frame row (nothing interpolated)', exactOk, JSON.stringify({ frame: sp.frame, pPaused, exactF }));
    const shotOn = await shot('run29-interp-paused-on-1920x1080.png');
    await api('setInterpEnabled', false); await sleep(250);
    const shotOff = await shot('run29-interp-paused-off-1920x1080.png');
    check('t79: paused screenshot is byte-identical with interpolation on vs off', shotOn.sha256 === shotOff.sha256, shotOn.sha256.slice(0, 12) + ' == ' + shotOff.sha256.slice(0, 12));
    await api('setInterpEnabled', true); await sleep(120);
    const seekVal = await js(`({ seek: document.querySelector('#seek').value, frame: document.querySelector('#clock-frame').textContent })`);
    check('t79: seek bar and frame counter still reflect only the real frame index', seekVal.seek === String(sp.frame) && seekVal.frame === String(sp.frame), JSON.stringify(seekVal));
  }
  // ---- t90 music preview (world->file mapping; PREVIEW/approximate, not 1:1) ----
  {
    const tl = await api('getTimeline');
    const mg0 = await api('getMusicState');
    check('t90: music preview defaults ON and flags preview/approximate', mg0.enabled === true && mg0.preview === true && mg0.approximate === true, JSON.stringify(mg0));
    await cdp('Input.dispatchKeyEvent', { type: 'keyDown', key: 'Shift', code: 'ShiftLeft', windowsVirtualKeyCode: 16, nativeVirtualKeyCode: 16 });
    await cdp('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Shift', code: 'ShiftLeft', windowsVirtualKeyCode: 16, nativeVirtualKeyCode: 16 });
    await sleep(150);
    const mgG = await api('getMusicState');
    check('t90: a user gesture is recorded for audio.play()', mgG.userGesture === true, 'userGesture=' + mgG.userGesture);
    const memA = await js('performance.memory ? Math.round(performance.memory.usedJSHeapSize/1048576) : null');
    const fa = tl.findIndex((v) => v >= 30000);
    await api('seekFrame', fa); await sleep(600);
    const ma = await api('getMusicState');
    const expA = Math.round(((tl[fa] - 13702.7) / 1000 * 0.717745) * 1000) / 1000;
    check('t90: paused seek selects track A and the offset matches the world formula', ma.currentTrack === 'A' && Math.abs(ma.targetFileS - expA) < 0.01 && Math.abs(ma.currentTime - ma.targetFileS) < 0.05, JSON.stringify({ world: tl[fa], expA, current: ma.currentTrack, target: ma.targetFileS, cur: ma.currentTime }));
    await api('play'); await sleep(1400);
    const mb = await api('getMusicState');
    check('t90: 1x playback plays track A with audio currentTime near the world formula', mb.playing === true && mb.currentTrack === 'A' && mb.paused === false && Math.abs(mb.currentTime - mb.targetFileS) < 1.2, JSON.stringify({ cur: mb.currentTime, target: mb.targetFileS, paused: mb.paused, ready: mb.readyState, err: mb.error }));
    await api('pause'); await sleep(250);
    const mc = await api('getMusicState');
    check('t90: pause pauses the audio element', mc.playing === false && mc.paused === true, JSON.stringify({ paused: mc.paused, t: mc.currentTime }));
    const fB = tl.findIndex((v, i) => v < 62884.5 && i + 1 < tl.length && tl[i + 1] >= 62884.5);
    await api('seekFrame', fB); await sleep(300);
    await api('play'); await sleep(1400);
    const me = await api('getMusicState');
    check('t90: playing across the A->B world boundary switches to track B by world time', me.playing === true && me.worldMs >= 62884.5 && me.currentTrack === 'B' && Math.abs(me.currentTime - me.targetFileS) < 1.5, JSON.stringify({ world: me.worldMs, track: me.currentTrack, cur: me.currentTime, target: me.targetFileS, ready: me.readyState, err: me.error }));
    await api('pause'); await sleep(200);
    const fc = tl.findIndex((v) => v >= 400000);
    await api('seekFrame', fc); await sleep(600);
    const mf = await api('getMusicState');
    const expC = Math.round(((tl[fc] - 385658.1) / 1000 * 0.971674) * 1000) / 1000;
    check('t90: seek to track C selects C and sets the offset by formula', mf.currentTrack === 'C' && Math.abs(mf.targetFileS - expC) < 0.01, JSON.stringify({ world: tl[fc], expC, current: mf.currentTrack, target: mf.targetFileS }));
    await api('seekFrame', 20); await sleep(300);
    const mg = await api('getMusicState');
    check('t90: world before A start selects no music track and audio stays paused', mg.currentTrack === null && mg.track === null && mg.paused === true, JSON.stringify({ world: mg.worldMs, track: mg.track, ct: mg.currentTrack, paused: mg.paused }));
    const memB = await js('performance.memory ? Math.round(performance.memory.usedJSHeapSize/1048576) : null');
    report.music = { first: mg0, gesture: mgG, a: ma, b: mb, c: mc, across: me, c2: mf, none: mg, usedJSHeapMBBefore: memA, usedJSHeapMBAfter: memB };
    const moff = await api('setMusicEnabled', false);
    check('t90: setMusicEnabled(false) disables music and pauses the audio element', moff.enabled === false && moff.paused === true, JSON.stringify({ enabled: moff.enabled, paused: moff.paused }));
    await api('setMusicEnabled', true);
  }
  await cdp('Page.navigate', { url: origin + '/?interp=0&decay-lite=0' });
  await waitFor(async () => { const s = await js('window.__GAME_UI__ && window.__GAME_UI__.api.getState ? window.__GAME_UI__.api.getState() : null'); if (s && s.ready) return s; return null; }, 120000, 'ready interp=0');
  await sleep(700);
  const qi0 = await api('getInterpState');
  check('t79: ?interp=0 switches display interpolation off', qi0.enabled === false && qi0.query === '0', JSON.stringify(qi0));
  {
    const s0 = await state(); const dc = s0.ap?.decayLite;
    check('t93: ?decay-lite=0 is the explicit fallback (no merge, liteUsable=297)', !!dc && dc.enabled === false && dc.requested === false && dc.query === '0' && dc.summaryLoaded === true && dc.sprites === 48 && dc.merged === 0 && s0.ap.liteUsable === 297, JSON.stringify(dc));
  }
  await cdp('Page.navigate', { url: origin + '/?decay-lite=1&lite=0' });
  await waitFor(async () => { const s = await js('window.__GAME_UI__ && window.__GAME_UI__.api.getState ? window.__GAME_UI__.api.getState() : null'); if (s && s.ready) return s; return null; }, 120000, 'ready decay-lite=1 lite=0');
  await sleep(600);
  {
    const s0 = await state(); const dc = s0.ap?.decayLite;
    check('t93: ?lite=0 overrides ?decay-lite=1 (decay disabled, no merge)', !!dc && dc.enabled === false && dc.requested === true && dc.query === '1' && dc.merged === 0 && s0.ap.liteEnabled === false && s0.ap.liteUsable === 297, JSON.stringify({ cfg: dc, liteEnabled: s0.ap.liteEnabled }));
  }
  report.statsSummary = { open: g1.open, tabs: g7.tabs, drawMs: g1.drawMs, time: g1.time };
  report.memoryMid = chromeTree(scenarioPrefix);
  report.cleanup = await close();
  report.ok = report.checks.length > 0 && report.checks.every((c) => c.ok) && report.consoleErrors.length === 0;
  console.log('statsDrawMs', g1.drawMs);
} catch (e) { report.fatal = String(e?.stack || e); report.consoleErrors.push(report.fatal.slice(0, 400)); report.ok = false; console.error('VERIFY ERROR:', e?.stack || e); }
finally {
  try { if (chrome) report.cleanup = await close(); } catch (_) {}
  if (server) { try { server.kill(); } catch (_) {} const t = Date.now(); while (server.exitCode === null && server.signalCode === null && Date.now() - t < 5000) await sleep(100); if (server.exitCode === null && server.signalCode === null) { try { server.kill('SIGKILL'); } catch (_) {} } }
  try { transport?.close(); } catch (_) {}
  await sleep(500); report.cleanup = { ...(report.cleanup || {}), serverExited: server ? (server.exitCode !== null || server.signalCode !== null) : null, remainingRun29Chrome: chromeTree('w5-r25-bounded-regression/tmp/run29/run29-profile-').count, freeMBAfterCleanup: freeMB() };
  report.finished_at = new Date().toISOString(); fs.writeFileSync(path.join(OUTDIR, 'results', 'run29-hud-verify-' + VARIANT + '.json'), JSON.stringify(report, null, 2)); fs.writeFileSync(path.join(OUTDIR, 'logs', 'run29-server-' + VARIANT + '.log'), serverLog);
  const failed = report.checks.filter((c) => !c.ok); console.log(`SUMMARY checks ${report.checks.length - failed.length}/${report.checks.length}; shots ${report.shots.length}; errors ${report.consoleErrors.length}; cleanup ${JSON.stringify(report.cleanup)}`);
  process.exit(report.ok ? 0 : 1);
}
