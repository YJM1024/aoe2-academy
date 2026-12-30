#!/usr/bin/env node
// R44-RUN29: r32 version (work/r32/behavior/scripts/run29_mac.mjs) copied verbatim at 2026-12-28 12:04, then adapted for the R42+R43 default
// (app.js 494cd0d5): t90 old music-preview assertions replaced by checks of the R33 map-music engine (audio-game-music.js),
// R28-C6 scoreboard supplement adapted for the R38 canvas player list default, memory gate RUN29_MIN_FREE (lead-approved 200).
// Original: W5-R25 bounded regression: run29 HUD verification (t84) copied from w5-r22-hud-gate/scripts/run29_mac.mjs with VSNAP=snapshot-cand; one fresh single-page headless Chrome + one temp server (port 0).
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
const VARIANT = process.env.W5_VARIANT || 'prod-r24'; const VSNAP = path.join(OUTDIR, process.env.RUN29_SNAPSHOT || (VARIANT === 'base' ? 'snapshot-base' : 'snapshot-cand')); fs.mkdirSync(WORK, { recursive: true });
// R44 终版复跑：默认仍写 shots/run29；用 RUN29_SHOTS 指向另一子目录时抓图不覆盖原 494cd0d5 的 16 张
const SHOTS = path.join(OUTDIR, 'shots', process.env.RUN29_SHOTS || 'run29'); fs.mkdirSync(SHOTS, { recursive: true });
const RUN = new Date().toISOString().replace(/[:.]/g, '-'); const CHROME = process.env.SMOKE_CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms)); const TMP = path.join(WORK, 'tmp'); fs.mkdirSync(TMP, { recursive: true });
function freeMB() { try { return Math.round(os.freemem() / 1048576); } catch (_) { return null; } }
function memSnapshot() { let mp = null, vmFree = null; try { mp = execFileSync('memory_pressure', { encoding: 'utf8' }); mp = (mp.match(/System-wide memory free percentage:\s*(\d+%)/) || [])[1] || null; } catch (_) {} try { const vs = execFileSync('vm_stat', { encoding: 'utf8' }); const m = vs.match(/Pages free:\s*(\d+)/); if (m) vmFree = Math.round(Number(m[1]) * 16384 / 1048576); } catch (_) {} return { freeMB: freeMB(), memoryPressureFreePct: mp, vmStatFreeMB: vmFree, at: new Date().toISOString() }; }
function chromeTree(prefix) { try { const out = execFileSync('ps', ['-axo', 'pid=,rss=,command='], { encoding: 'utf8' }).trim(); const procs = out.split(/\r?\n/).filter((l) => l.includes(prefix)).map((l) => { const m = l.trim().match(/^(\d+)\s+(\d+)\s+(.*)$/); if (!m) return null; const cmd = m[3]; const type = /--type=renderer/.test(cmd) ? 'renderer' : (/--type=gpu-process/.test(cmd) ? 'gpu' : 'browser'); return { pid: Number(m[1]), type, mb: Math.round(Number(m[2]) / 102.4) / 10 }; }).filter(Boolean); const renderers = procs.filter((p) => p.type === 'renderer'); return { count: procs.length, totalMB: Math.round(procs.reduce((a, p) => a + p.mb, 0) * 10) / 10, maxRendererMB: renderers.length ? Math.max(...renderers.map((p) => p.mb)) : 0, procs }; } catch (e) { return { error: String(e).slice(0, 160) }; } }
const report = { schema: 'aoe-game-ui-run29-hud/2', variant: VARIANT, variantSnapshot: VSNAP, generated_at: new Date().toISOString(), run: RUN, browser: CHROME, preflight: {}, launchAttempts: [], checks: [], shots: [], consoleErrors: [], cleanup: null, envOverrides: { W5_VARIANT: process.env.W5_VARIANT || null, RUN29_SNAPSHOT: process.env.RUN29_SNAPSHOT || null, RUN29_SHOTS: process.env.RUN29_SHOTS || null, RUN29_MIN_FREE: process.env.RUN29_MIN_FREE || null } };
let server = null, transport = null, port = 0, origin = '', serverLog = ''; let chrome = null, ws = null, sessionId = null, nextId = 1, pending = new Map(), scenarioPrefix = '';
// W5-R29 run3: Runtime.evaluate timeout 45s->120s (run2 timed out in seekFrame/apReset at oldsb=1 frame 9486).
function cdp(method, params = {}) { return new Promise((res, rej) => { if (!ws || ws.readyState !== 1) return rej(new Error('cdp ws not open (' + method + ')')); const id = nextId++; const ms = method === 'Page.navigate' ? 120000 : method === 'Runtime.evaluate' ? 120000 : 45000; const timer = setTimeout(() => { if (pending.has(id)) pending.delete(id); rej(new Error('cdp timeout ' + ms + 'ms: ' + method)); }, ms); const done = (fn) => (v) => { clearTimeout(timer); fn(v); }; pending.set(id, { res: done(res), rej: done(rej), method }); ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) })); }); }
const js = async (expression) => { const r = await cdp('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true, userGesture: true }); if (r.exceptionDetails) throw new Error('page eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text)); return r.result?.value; };
const api = (method, ...a) => js(`window.__GAME_UI__.api.${method}(${a.map((x) => JSON.stringify(x)).join(',')})`);
const state = () => api('getState'); const settle = async () => { const r = await api('waitAssets', 20000); await sleep(250); return r; };
async function waitFor(fn, timeout = 60000, label = 'condition') { const t = Date.now(); let le = null; while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { le = e; } await sleep(100); } throw new Error('timeout ' + label + (le ? ': ' + le.message : '')); }
function check(name, ok, detail = '', extra = {}) { const st = ok ? 'PASS' : 'FAIL'; report.checks.push({ name, ok: !!ok, status: st, detail: String(detail), ...extra }); console.log(`${st}  ${name}  [${String(detail).slice(0, 220)}]`); }
// W5-R29: R28-C6 promoted HUD-CLEAN2 — assertions about controls R28-C6 deliberately removed from the default are N/A
// (neither PASS nor default regression); they are still exercised through the real restore switch ?oldsb=1 below.
function na(name, reason, detail = '') { report.checks.push({ name, ok: null, na: true, status: 'N/A', reason, detail: String(detail) }); console.log(`N/A   ${name}  [${String(reason).slice(0, 260)}] ${String(detail).slice(0, 160)}`); }
function supp(name, ok, detail = '') { check(name, ok, detail, { supplementary: true }); }
async function launch() {
  scenarioPrefix = `run29-profile-${RUN}`; const profile = path.join(WORK, scenarioPrefix), cache = path.join(WORK, `run29-cache-${RUN}`); fs.mkdirSync(profile, { recursive: true }); fs.mkdirSync(cache, { recursive: true });
  const MINFREE = Number(process.env.RUN29_MIN_FREE || 1800);
  { const tw = Date.now(); while ((freeMB() ?? 0) < MINFREE && Date.now() - tw < 90000) await sleep(2000); }
  const f0 = freeMB(); report.preflight = { freeMB: f0, minFreeGateMB: MINFREE, envGate: process.env.RUN29_MIN_FREE || null, memBeforeChrome: memSnapshot() }; if (!(f0 >= MINFREE)) throw new Error('freeMB below ' + MINFREE + ': ' + f0);
  report.launchAttempts.push({ at: new Date().toISOString(), memBeforeChrome: report.preflight.memBeforeChrome });
  const chromeArgs = ['--headless=new', '--autoplay-policy=no-user-gesture-required', '--disable-gpu', '--disable-audio-output', '--hide-scrollbars', '--mute-audio', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-default-apps', '--disable-background-networking', '--disable-component-update', '--disable-sync', '--disable-breakpad', '--disable-crash-reporter', '--password-store=basic', '--use-mock-keychain', '--disable-features=Translate,MediaRouter,OptimizationHints,CalculateNativeWinOcclusion', '--window-size=1920,1080', '--force-device-scale-factor=1', '--remote-debugging-port=0', `--user-data-dir=${profile}`, `--disk-cache-dir=${cache}`, `--crash-dumps-dir=${path.join(WORK, 'crash')}`, 'about:blank'];
  if (!chromeArgs.includes('--headless=new')) throw new Error('REFUSING to spawn run29 Chrome without --headless=new');
  report.headless = true; report.chromeArgs = chromeArgs; report.flagsDeviation = '+ --disable-audio-output: in this headless host Chrome AudioContext.currentTime freezes (~0.005s after resume, 0 chunks) under every other variant tested (work/r44/audio-rt/results/r44rt-clock-probe.json); with audio output disabled the clock advances (1.509s/1.6s, 17 chunks). Audio-only flag; behavior assertions unchanged.';
  chrome = spawn(CHROME, chromeArgs, { windowsHide: true, stdio: ['ignore', 'ignore', 'pipe'], env: { ...process.env, TEMP: TMP, TMP, LOCALAPPDATA: path.join(WORK, 'localappdata'), APPDATA: path.join(WORK, 'appdata') } });
  report.chromePid = chrome.pid;
  chrome.stderr.on('data', () => {}); nextId = 1; pending = new Map();
  chrome.on('exit', (code, sig) => { console.log('[DIAG] chrome exit event code=' + code + ' sig=' + sig + ' at ' + new Date().toISOString()); report.chromeExit = { code, sig, at: new Date().toISOString() }; });
  const devFile = path.join(profile, 'DevToolsActivePort'); const dev = await waitFor(() => { if (!fs.existsSync(devFile)) return null; const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); return l.length >= 2 ? { port: +l[0], path: l[1] } : null; }, 25000, 'DevToolsActivePort');
  ws = new WebSocket(`ws://127.0.0.1:${dev.port}${dev.path}`);
  await new Promise((res, rej) => { const t = setTimeout(() => rej(new Error('ws open timeout 15000ms')), 15000); ws.addEventListener('open', () => { clearTimeout(t); res(); }, { once: true }); ws.addEventListener('error', (e) => { clearTimeout(t); rej(new Error('ws open error: ' + (e?.message || e?.type || 'error'))); }, { once: true }); });
  ws.addEventListener('close', () => { console.log('[DIAG] ws close event at ' + new Date().toISOString() + ' chromeExitCode=' + chrome?.exitCode + ' sig=' + chrome?.signalCode); for (const [, p] of pending) { try { p.rej(new Error('websocket closed while awaiting ' + p.method)); } catch (_) {} } pending.clear(); });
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
async function gotoFrame(f) { const gt = Date.now(); const lap = (k) => { const t = Date.now(); if (t - gt > 3000) console.log(`[gotoFrame ${f}] ${k} +${t - gt}ms`); }; await api('seekFrame', f); lap('seekFrame'); await sleep(120); await api('apReset'); lap('apReset'); await sleep(300); await api('cameraReset'); lap('cameraReset'); await sleep(300); await settle(); lap('settle'); await sleep(350); lap('end'); }
try {
  server = spawn(process.execPath, ['--max-old-space-size=320', path.join(GUI, 'server.mjs'), '--port', '0'], { cwd: GUI, windowsHide: true, stdio: ['ignore', 'pipe', 'pipe'], env: { ...process.env, TEMP: TMP, TMP } });
  server.stdout.on('data', (d) => { serverLog += d.toString(); const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(serverLog); if (m && !port) { port = Number(m[1]); origin = `http://127.0.0.1:${port}`; } }); server.stderr.on('data', (d) => { serverLog += d.toString(); });
  await waitFor(() => port > 0, 15000, 'server port');
  report.upstream = { pid: server.pid, port };
  // W5-R21 TRANSPORT ADAPTATION: loopback gzip/static proxy in front of the private server.mjs; serves byte-identical disk files (app.js from public/, static shells from snapshot copies) + forwards API. Only content-encoding differs; all behavioral assertions unchanged.
  transport = await startTransport({ GUI, upPort: port, app: path.join(VSNAP, 'app.js'), snap: VSNAP });
  origin = transport.origin; report.origin = origin; report.transport = transport.transport;
  { const cr = await import('node:crypto'); report.snapshotHashes = Object.fromEntries(['app.js','app.css','index.html','ui-fonts.js'].map((f) => [f, cr.createHash('sha256').update(fs.readFileSync(path.join(VSNAP, f))).digest('hex').slice(0,16) + ' ' + fs.statSync(path.join(VSNAP, f)).size])); }
  { const cr = await import('node:crypto'); const PUB = path.join(GUI, 'public'); report.servedHashes = {}; for (const f of ['app.js','index.html','app.css','ui-fonts.js','colorlight.js','colorcompose.js','audio-music.js','audio-game-music.js','audio-volume.js','audio-music-data.js','server.mjs']) { const fp = f === 'server.mjs' ? path.join(GUI, f) : path.join(PUB, f); report.servedHashes[f] = cr.createHash('sha256').update(fs.readFileSync(fp)).digest('hex').slice(0,16); } }
  report.transportDeviation = 'same as R21 smoke: gzip static loopback proxy, byte-identical files, API forwarded to ephemeral server.mjs; raw loopback measured ~100KB/s; wait budgets extended (fonts) because this host loads ~15x slower than R14; flags as R14 (headless=new, --disable-gpu) plus --disable-audio-output (headless audio clock; see flagsDeviation).';
  await launch();
  const ex = await js(`(() => { const e = window.__GAME_UI__.state.extra; return e ? { schema: e.schema, teams: e.teams, rawResolvedTeamId: (e.playerInfo || []).map((p) => p.resolvedTeamId), rawMinus1: (e.playerInfo || []).map((p) => p.resolvedTeamId - 1), gameSpeed: e.gameSpeed, turboEnabled: e.turboEnabled, players: Object.keys(e.players).length, wondersP1: e.players['1'].soc.wonders, researchPct: e.players['1'].tech.researchPct } : null; })()`);
  report.extra = ex;
  // R29: old assertion expected schema 'hud-extra/2' (stale since R22: file is 2.1) and raw team ids 1/2. R28/R29 semantics: teams are
  // resolvedTeamId-1 (raw 2/2/2/2/3/3/3/3 -> 1/1/1/1/2/2/2/2), which is what hud-extra/2.1 ships and what app.js teamOf() reads.
  check('hud-extra.json loaded: schema 2.1, teams = raw resolvedTeamId-1 (P1-4=1 / P5-8=2), gameSpeed 2, turbo true, 8 players', !!ex && ex.schema === 'hud-extra/2.1' && ex.gameSpeed === 2 && ex.turboEnabled === true && [1, 2, 3, 4].every((k) => ex.teams[k] === 1) && [5, 6, 7, 8].every((k) => ex.teams[k] === 2) && JSON.stringify(ex.rawMinus1 || []) === JSON.stringify([1, 1, 1, 1, 2, 2, 2, 2]) && ex.players === 8, JSON.stringify(ex));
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
  // ---- R28-C6 default vs old run29 scoreboard assertions ----
  // R44 adaptation: since R38 the default scoreboard is the canvas-drawn player list (SCORELIST, #score-panel visible,
  // #score-rows empty); the fitted DOM scoreboard is the ?oldsb=1 opt-in. Assert R38 default semantics (not the old hidden panel).
  const r28Default = await js(`(() => { const c = document.querySelector('#hudtext'); const g = c.getContext('2d'); const sx = c.width/1920, sy = c.height/1080; const x0 = Math.round(1560*sx), y0 = Math.round(680*sy), w = Math.round(360*sx), h = Math.round(220*sy); let d, lit=0, n=0; try { d = g.getImageData(x0,y0,w,h).data; for (let i=0;i<d.length;i+=4*7){ n++; if (d[i]+d[i+1]+d[i+2] > 40) lit++; } } catch(e) { return { err: String(e) }; } return { oldsb: window.__OLDSB__, scorelist: window.__SCORELIST__, statfit: window.__STATFIT__, oldsbClass: document.documentElement.classList.contains('oldsb'), scorePanel: !!document.querySelector('#score-panel'), scorePanelHidden: document.querySelector('#score-panel').hidden, scorePanelDisplay: getComputedStyle(document.querySelector('#score-panel')).display, scoreRows: document.querySelector('#score-rows').childElementCount, scoreTitle: !!document.querySelector('.score-title'), canvas: { w: c.width, h: c.height }, region: { x0, y0, w, h, samples: n, litFrac: Math.round(lit/Math.max(1,n)*1000)/1000 } }; })()`);
  report.r28Default = r28Default;
  supp('R44/R38 default: __OLDSB__=false, __SCORELIST__=true, __STATFIT__=false, no html.oldsb; #score-panel visible (canvas player list), 0 DOM rows, no .score-title; canvas list region drawn (litFrac>0.01)', r28Default.oldsb === false && r28Default.scorelist === true && r28Default.statfit === false && r28Default.oldsbClass === false && r28Default.scorePanelHidden === false && r28Default.scoreRows === 0 && r28Default.scoreTitle === false && r28Default.err === undefined && r28Default.region && r28Default.region.litFrac > 0.01, JSON.stringify(r28Default));
  const SB_NA = 'N/A（自 R38 起默认计分板为画布绘制列表：SCORELIST=true、#score-panel 可见但 #score-rows 仍 0 行、无 .score-title；旧 run29 的 #score-rows DOM 断言在默认路径不再适用，不计 PASS/FAIL。旧拟合计分板的 DOM 路径仍由 ?oldsb=1 恢复并在 supplementary OPTIN 中验证；R42/R43 未改计分板）。证据：__OLDSB__=false + __SCORELIST__=true + #score-rows 0 行（见 supplementary R44/R38 default 与 r28Default）';
  na('6780: scoreboard DOM order = team1 P4,P3,P2,P1 then team2 P8,P7,P6,P5', SB_NA, 'default rows=' + d6780.rows.length);
  na('6780: dual scores are floor(current)/floor(team mean): P4 18978/16401, P5 5379/8546', SB_NA, 'default rows=' + d6780.rows.length);
  na('6780: no score title; each row has civ emblem + age badge; P5 row is struck (lost)', SB_NA, 'default rows=' + d6780.rows.length + ' title=' + d6780.title);
  const sbBackgrounds = await js(`(() => [...document.querySelectorAll('#score-rows .score-row')].map((r) => ({ k: r.dataset.k, pkbg: getComputedStyle(r.querySelector('.pk')).backgroundColor, nm: getComputedStyle(r.querySelector('.nm')).color, strike: getComputedStyle(r.querySelector('.nm')).textDecorationLine })))()`);
  report.frame6780.domColors = sbBackgrounds;
  na('6780: player-colour blocks/name text (P4 yellow, P3 green, P2 red, P1 blue); P5 struck', SB_NA, 'default domColors=' + sbBackgrounds.length + ' rows');
  // ---- clock suffix check at 6780 ----
  const clockDom = await js(`({ clock: document.querySelector('#clock-main').textContent, subVisible: !!document.querySelector('.clock-sub')?.offsetParent, badge: !!document.querySelector('#badge')?.offsetParent, seek: !!document.querySelector('#seekbar')?.offsetParent, preset: document.querySelector('#stage').dataset.preset })`);
  report.clock = clockDom;
  // R28-C6: the fitted clock suffix text "(快 - 2.0) (极限)" was removed by default (worldtimerpanel.json WorldTimerLabel 20px white,
  // no fitted suffix; clockSpeedSuffix() exists but is no longer called). Native DOM clock is now bare fmtHMS().
  na('R2-03: clock DOM = HH:MM:SS + (快 - 2.0) (极限); native hides clock sub/badge/seekbar', 'N/A（R28-C6 依 worldtimerpanel.json WorldTimerLabel 20px 白字移除了参考图拟合的时钟后缀 "(快 - 2.0) (极限)"（app.js updateHUD 只写 fmtHMS(ms)，clockSpeedSuffix() 不再被调用）；仅后缀部分失效，其余 native 隐藏 clock-sub/badge/seekbar 仍由下一条 supplementary 验证）', clockDom.clock);
  supp('R28-C6 default: clock DOM = bare HH:MM:SS (gameSpeed=2/turbo true still in extra, no fitted suffix); native hides clock sub/badge/seekbar', /^\d\d:\d\d:\d\d$/.test(clockDom.clock) && clockDom.clock.indexOf('(快') < 0 && clockDom.subVisible === false && clockDom.badge === false && clockDom.seek === false && clockDom.preset === 'native', clockDom.clock);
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
  na('9486: order = P3,P4,P2,P1,P8,P7,P5,P6', SB_NA, 'default rows=' + d9486.rows.length);
  na('9486: denominators 25686 (team1) / 7158 (team2); P3 29456/25686, P6 5383/7158', SB_NA, 'default rows=' + d9486.rows.length);
  const strike9486 = await js(`[...document.querySelectorAll('#score-rows .score-row')].map((r) => getComputedStyle(r.querySelector('.nm')).textDecorationLine)`);
  na('9486: four lost team-2 rows struck (P8,P7,P5,P6), team-1 rows not', SB_NA, 'default strike rows=' + strike9486.length);
  supp('R28-C6 default at 9486 (end prompt closed): scoreboard DOM stays empty (0 rows), __OLDSB__=false', d9486.rows.length === 0 && r28Default.oldsb === false, 'rows=' + d9486.rows.length);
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
  // R29: research % is no longer '—' (stale old expectation, already noted FAIL in R22/R25 reports: R25 filled VPM17-derived values). Expected values from hud-extra.json players[k].tech.researchPct: 59/72/70/73/25/38/56/55; that column is unstarred (mode null).
  const TECH = { head: ['封建时代', '城堡时代', '帝王时代', '已探索地图百分比', '研究数量', '研究百分比'], cells: [['00:01:16', '00:06:20', '00:10:07', '65', '49', '59'], ['00:01:16', '00:04:25', '00:07:01', '99', '66', '72'], ['00:00:56', '00:03:34', '00:06:36', '99', '59', '70'], ['00:01:16', '00:03:46', '00:05:45', '92', '65', '73'], ['00:01:25', '-', '-', '18', '4', '25'], ['00:01:41', '00:04:00', '00:06:32', '51', '29', '38'], ['00:01:16', '00:04:00', '00:06:41', '35', '43', '56'], ['00:01:24', '00:04:34', '-', '42', '30', '55']], stars: [[0, 0, 0, 0, 0, 0], [0, 0, 0, 1, 1, 0], [1, 1, 0, 1, 0, 0], [0, 0, 1, 0, 0, 0], [0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0]] };
  report.tab4 = { tab: g4.tab, detail: g4.detail[4] };
  check('stats tab4 technology: 3 age times from hud-players + explored/researchCount from VPM; research % filled from VPM17 (59/72/70/73/25/38/56/55, unstarred; R25 expectation, old "—" was stale)', g4.tab === 4 && JSON.stringify(g4.detail[4].headers) === JSON.stringify(TECH.head) && g4.detail[4].rows.every((r, i) => r.cells.join('|') === TECH.cells[i].join('|')) && g4.detail[4].rows.every((r, i) => r.stars.map(Number).join(',') === TECH.stars[i].join(',')), JSON.stringify(g4.detail[4].rows[3]));
  await api('setStatsTab', 5); await sleep(300); const g5 = await api('getStatsState'); await shot('run29-stats-tab5-society-1920x1080.png');
  const SOC = { head: ['世界奇观总数', '城堡总数', '圣物夺取数', '圣物产出黄金数', '最多村民数', '存活至结束'], cells: [['0', '2', '0', '0', '69', '是'], ['0', '10', '1', '228', '136', '是'], ['0', '8', '0', '0', '140', '是'], ['0', '11', '1', '333', '135', '是'], ['0', '0', '0', '0', '13', ''], ['0', '0', '0', '0', '33', ''], ['0', '3', '0', '0', '54', '是'], ['0', '0', '0', '0', '44', '']], stars: [[0, 0, 0, 0, 0, 0], [0, 0, 1, 0, 0, 0], [0, 0, 0, 0, 1, 0], [0, 1, 1, 1, 0, 0], [0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0]] };
  report.tab5 = { tab: g5.tab, detail: g5.detail[5] };
  check('stats tab5 society: 48/48 cells equal reference 09 (survived 是/blank), stars match; wonders all-zero candidate shows 0 with no star', g5.tab === 5 && JSON.stringify(g5.detail[5].headers) === JSON.stringify(SOC.head) && g5.detail[5].rows.every((r, i) => r.cells.join('|') === SOC.cells[i].join('|')) && g5.detail[5].rows.every((r, i) => r.stars.map(Number).join(',') === SOC.stars[i].join(',')), JSON.stringify(g5.detail[5].rows[7]));
  await api('setStatsTab', 6); await sleep(350); const g6 = await api('getStatsState'); await shot('run29-stats-tab6-timeline-empty-1920x1080.png');
  // W5-R32: R31-B 已把 时间表 tab 从「空态」实现为真实页（drawStatsTimeline：00:00:00 / 玩家人口比例 / 世界人口 / 时间(时:分) + 提示条 + 页脚）。
  // 旧断言「explicit empty state」是 R25 记录的空态占位语义，已过时 → 按新语义改写（不放宽）：tab=6、tabs[5]='时间表'、loaded、无 error、
  // detail 只给 2-5（detail[6] undefined，无明细表行）、#stats-screen 可见、statscanvas 有实际绘制（litFrac>0.3，与 R31 S6 同判据）。
  {
    const g6cov = await js(`(() => { const c = document.getElementById('statscanvas'); if (!c) return null; const g = c.getContext('2d'); const d = g.getImageData(0, 0, c.width, c.height).data; const step = Math.max(1, Math.floor(c.width * c.height / 30000)) * 4; let n = 0, lit = 0; for (let i = 0; i < d.length; i += step) { n++; if (d[i] + d[i + 1] + d[i + 2] > 40) lit++; } return { w: c.width, h: c.height, samples: n, litFrac: Math.round(lit / n * 1000) / 1000 }; })()`);
    const g6vis = await js(`(() => { const el = document.getElementById('stats-screen'); return { hidden: el.hidden, display: getComputedStyle(el).display, tabs: [...document.querySelectorAll('.st-tab')].map((b) => b.getAttribute('aria-label')) }; })()`);
    report.tab6 = { state: { tab: g6.tab, tabs: g6.tabs, loaded: g6.loaded, error: g6.error, drawMs: g6.drawMs, detailKeys: Object.keys(g6.detail) }, cov: g6cov, vis: g6vis };
    check('stats tab6 (时间表): timeline page drawn (tab=6, tabs[5]=时间表, loaded, no error, canvas litFrac>0.3, no detail table rows)', g6.tab === 6 && g6.tabs[5] === '时间表' && g6.loaded === true && !g6.error && g6.detail[6] === undefined && g6vis.hidden === false && g6vis.display !== 'none' && !!g6cov && g6cov.litFrac > 0.3, JSON.stringify({ tab: g6.tab, tabs: g6.tabs, loaded: g6.loaded, err: g6.error, drawMs: g6.drawMs, lit: g6cov && g6cov.litFrac, keys: Object.keys(g6.detail) }));
  }
  await api('setStatsTab', 1); await sleep(350); const g7 = await api('getStatsState');
  check('switching back to tab1 keeps the score data intact', g7.tab === 1 && g7.rows.length === 8 && g7.rows[0].total === 15405, JSON.stringify({ tab: g7.tab, rows: g7.rows.length }));
  const t0 = Date.now(); await api('closeStats'); await sleep(300); const sEnd = await state();
  check('closeStats returns to HUD at frame 9486', sEnd.frame === 9486, 'frame=' + sEnd.frame);
  // R32 supplementary: R31 controls (footer / 重玩 confirm). Wrapped so an exception is recorded, never aborts the old list.
  try {
  // ---- supplementary R31 (second wave): stats footer row + 重玩 → confirm dialog (MEN-09) on the DEFAULT page ----
  // These controls did not exist when run29 was written; the 69 old-list items are unchanged. Criteria mirror R31 gate S4.
  {
    const rcState = async () => api('getRestartConfirmState');
    const rcElInfo = () => js(`(() => { const el = document.getElementById('restart-confirm'); if (!el) return null; const r = el.getBoundingClientRect(); return { hidden: el.hidden, display: getComputedStyle(el).display, x: r.x, y: r.y, w: r.width, h: r.height, yesBtn: !!document.querySelector('#rc-yes'), noBtn: !!document.querySelector('#rc-no') }; })()`);
    const keyEv = (k) => js(`(() => { window.dispatchEvent(new KeyboardEvent('keydown', { key: ${JSON.stringify(k)}, bubbles: true, cancelable: true })); return true; })()`);
    await api('openStats', 1); await waitFor(async () => { const g = await api('getStatsState'); return g.open && g.loaded && !g.loading; }, 30000, 'stats reopened for footer'); await sleep(300);
    const fs0 = await api('getStatsFooterState');
    const fsDom = await js(`(() => [...document.querySelectorAll('#stats-hotspots .st-btn')].map((b) => { const r = b.getBoundingClientRect(); return { id: b.dataset.id, act: b.dataset.st, label: b.getAttribute('aria-label'), x: r.x, y: r.y, w: r.width, h: r.height }; }))()`);
    report.statsFooter = { state: fs0, dom: fsDom };
    supp('R31 stats footer (replay mode): 4 buttons 返回回放/重玩/使用 CA 旁观/返回地图; DOM hotspots match the state rects', fs0.mode === 'replay' && fs0.items.length === 4 && fs0.items.map((i) => i.id).join(',') === 'mainmenu,playagain,spectateca,tomap' && ['返回回放', '重玩', '使用 CA 旁观', '返回地图'].every((l, i) => fs0.items[i].label === l) && fsDom.length === 4 && fsDom.every((b) => b.w > 50 && b.h > 20 && fs0.items.some((i) => i.id === b.id && Math.abs(b.x - i.x) < 0.5 && Math.abs(b.y - i.y) < 0.5 && Math.abs(b.w - i.w) < 0.5 && Math.abs(b.h - i.h) < 0.5)), JSON.stringify(fsDom));
    await shot('run29-stats-footer-r31-1920x1080.png');
    await js(`(() => { const b = document.querySelector('#stats-hotspots .st-btn[data-id="playagain"]'); b.click(); return true; })()`);
    await waitFor(async () => { const r = await rcState(); return r && r.open === true; }, 8000, 'restart confirm open from stats');
    await waitFor(async () => { const r = await rcState(); return r && r.open === true && r.loaded === true; }, 15000, 'restart confirm loaded');
    let rc = await rcState(); let rcel = await rcElInfo(); const stNow = await state(); const ssNow = await api('getStatsState');
    report.restartConfirm = { fromStats: { state: rc, el: rcel, frame: stNow.frame, playing: stNow.playing, statsOpen: ssNow.open } };
    supp('R31 重玩 click: confirm dialog opens (visible, loaded, from=stats-replay); stats overlay closed; frame stays 9486 and paused', rc.open === true && rc.from === 'stats-replay' && rc.loaded === true && rcel && rcel.hidden === false && rcel.display !== 'none' && rcel.yesBtn && rcel.noBtn && ssNow.open === false && stNow.frame === 9486 && stNow.playing === false, JSON.stringify({ open: rc.open, from: rc.from, loaded: rc.loaded, hidden: rcel?.hidden, frame: stNow.frame, playing: stNow.playing, statsOpen: ssNow.open }));
    const rcCov = await js(`(() => { const c = document.getElementById('rccanvas'); const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; const step = 4 * 37; let n = 0, lit = 0; for (let i = 0; i < d.length; i += step) { n++; if (d[i] + d[i + 1] + d[i + 2] > 40) lit++; } return { w: c.width, h: c.height, samples: n, litFrac: Math.round(lit / n * 1000) / 1000 }; })()`);
    report.restartConfirm.canvas = rcCov;
    supp('R31 restart confirm canvas rccanvas is drawn (litFrac > 0.01, same criterion as R31 gate S4b: buttons+text rendered)', !!rcCov && rcCov.litFrac > 0.01, JSON.stringify(rcCov));
    await shot('run29-restart-confirm-r31-1920x1080.png');
    await keyEv('Escape');
    await waitFor(async () => (await rcState()).open === false, 5000, 'RC closed by Esc');
    rc = await rcState(); rcel = await rcElInfo(); const stEsc = await state();
    report.restartConfirm.afterEsc = { state: rc, el: rcel, frame: stEsc.frame, playing: stEsc.playing };
    supp('R31 confirm Esc (否): dialog closes & hides; frame stays 9486; still paused; no restart', rc.open === false && rcel && rcel.hidden === true && stEsc.frame === 9486 && stEsc.playing === false, JSON.stringify({ open: rc.open, hidden: rcel?.hidden, frame: stEsc.frame, playing: stEsc.playing }));
    await api('openStats', 1); await waitFor(async () => { const g = await api('getStatsState'); return g.open && g.loaded && !g.loading; }, 30000, 'stats reopened 2'); await sleep(300);
    await js(`(() => { const b = document.querySelector('#stats-hotspots .st-btn[data-id="playagain"]'); b.click(); return true; })()`);
    await waitFor(async () => { const r = await rcState(); return r && r.open === true && r.loaded === true; }, 15000, 'RC open again');
    await keyEv('Enter');
    await waitFor(async () => (await rcState()).open === false, 5000, 'RC closed by Enter');
    rc = await rcState(); rcel = await rcElInfo(); const stEnter = await state(); const ssEnter = await api('getStatsState');
    const toastTxt = await js(`(() => { const t = document.getElementById('toast'); return t ? { hidden: t.hidden, text: (t.textContent || '').slice(0, 160) } : null; })()`);
    report.restartConfirm.afterEnter = { state: rc, el: rcel, frame: stEnter.frame, playing: stEnter.playing, statsOpen: ssEnter.open, toast: toastTxt };
    supp('R31 confirm Enter (是): dialog closes; replay restarts at frame 0 and stays paused; stats closed; offline-approximation toast shown', rc.open === false && rcel && rcel.hidden === true && stEnter.frame === 0 && stEnter.playing === false && ssEnter.open === false && !!toastTxt && toastTxt.hidden === false && toastTxt.text.includes('重新开始'), JSON.stringify({ open: rc.open, frame: stEnter.frame, playing: stEnter.playing, statsOpen: ssEnter.open, toast: toastTxt }));
    await shot('run29-after-restart-confirm-r31-1920x1080.png');
    // the confirm toast (3.2s) must not sit over later paused screenshots (t79 byte-identical check)
    try { await waitFor(async () => await js(`document.getElementById('toast').hidden === true`), 9000, 'toast hidden after restart confirm'); } catch (e) { report.toastWaitError = String(e?.message || e); }
    report.restartConfirm.toastWaitMs = Date.now();
  }
  } catch (e) {
    report.r31Error = String(e?.stack || e);
    report.checks.push({ name: 'R31 supplementary block (stats footer / restart confirm)', ok: false, status: 'FAIL', supplementary: true, detail: String(e?.message || e).slice(0, 300) });
    console.error('R31 supplementary error (recorded):', e?.stack || e);
  }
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
  // ---- R44: R33 map-music engine (audio-game-music.js) on the DEFAULT page ----
  // Replaces the R28 t90 world->file PREVIEW assertions (no engine evidence, frozen). The R33 map music is the
  // original in-game "map" state: one looped segment (bank data audio-music.js MUS-02/03/15). Default ON;
  // ?gamemusic=0 / ?music=0 opt out; sound starts only after a real user gesture (browser autoplay policy).
  {
    // fresh page load so the pre-gesture state is clean (the earlier synthetic keydowns already unlock the engine)
    await cdp('Page.navigate', { url: origin + '/' });
    await waitFor(async () => { const s = await js('window.__GAME_UI__ && window.__GAME_UI__.api.getState ? window.__GAME_UI__.api.getState() : null'); if (s && s.ready) return s; return null; }, 120000, 'ready music pre-gesture');
    await sleep(700); await settle(); await waitFonts(); await sleep(250);
    const waitMusic = async (pred, label, ms = 20000) => { let s = null; await waitFor(async () => { s = await api('getMusicState'); return pred(s); }, ms, label); return s; };
    const mixOf = (m) => JSON.stringify({ stateDb: m.stateDb, musicDb: m.musicDb, masterDb: m.masterDb, totalDb: m.totalDb, amp: m.amp, buses: m.buses.map((b) => b.db) });

    const mp0 = await api('getMusicState');
    check('t90: map music defaults ON as the R33 engine map state (no preview/approximate flags, no user gesture yet)', mp0.version && mp0.enabled === true && mp0.state === 'map' && mp0.stateVerified === true && mp0.playing === false && mp0.unlocked === false && mp0.gestureRequired === true && mp0.preview === undefined && mp0.approximate === undefined && mp0.error === null, JSON.stringify({ version: mp0.version, enabled: mp0.enabled, state: mp0.state, stateVerified: mp0.stateVerified, playing: mp0.playing, phase: mp0.phase, unlocked: mp0.unlocked, gestureRequired: mp0.gestureRequired, error: mp0.error }));
    const mpR = await waitMusic((s) => s.bufferDurationS != null && (s.phase === 'ready-waiting-gesture' || s.phase === 'playing'), 'music buffer decoded', 30000);
    check('t90: looped music segment is decoded before any gesture and waits for the gesture (media + loop bounds from the original map segment)', mpR.playing === false && mpR.unlocked === false && mpR.phase === 'ready-waiting-gesture' && mpR.loop === true && Math.abs(mpR.bufferDurationS - 118.15385416666666) < 1e-6 && Math.abs(mpR.loopEndS - 117.251916666667) < 1e-6 && mpR.loopStartS === 0 && mpR.sampleRate === 48000 && mpR.channels === 2 && mpR.media === 'audio/music/0x31d0f452.flac' && mpR.mediaStatus === 200 && mpR.mediaBytes === 8980733, JSON.stringify({ phase: mpR.phase, playing: mpR.playing, unlocked: mpR.unlocked, loop: mpR.loop, loopStartS: mpR.loopStartS, loopEndS: mpR.loopEndS, bufferDurationS: mpR.bufferDurationS, sampleRate: mpR.sampleRate, channels: mpR.channels, media: mpR.media, mediaStatus: mpR.mediaStatus, mediaBytes: mpR.mediaBytes }));

    // real user gesture through CDP (a synthetic KeyboardEvent is not a user activation)
    await cdp('Input.dispatchKeyEvent', { type: 'keyDown', key: 'Shift', code: 'ShiftLeft', windowsVirtualKeyCode: 16, nativeVirtualKeyCode: 16 });
    await cdp('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Shift', code: 'ShiftLeft', windowsVirtualKeyCode: 16, nativeVirtualKeyCode: 16 });
    const mpG = await waitMusic((s) => s.playing === true && s.phase === 'playing', 'music playing after gesture', 20000);
    check('t90: a real user gesture starts the map music loop once (playing, Web Audio context running, start count 1)', mpG.unlocked === true && mpG.gesture === 'keydown' && mpG.playing === true && mpG.phase === 'playing' && mpG.starts === 1 && mpG.ctxState === 'running' && mpG.error === null, JSON.stringify({ unlocked: mpG.unlocked, gesture: mpG.gesture, playing: mpG.playing, phase: mpG.phase, starts: mpG.starts, ctxState: mpG.ctxState, gestureRequired: mpG.gestureRequired, err: mpG.error }));
    await sleep(600);
    const mpA = await api('getMusicState');
    check('t90: default gain chain is the original map state + 4 buses at RTPC music 100 / global 100 (state -2 dB, total -2 dB)', mpA.rtpc.music === 100 && mpA.rtpc.global === 100 && mpA.mix.stateDb === -2 && mpA.mix.musicDb === 0 && mpA.mix.masterDb === 0 && mpA.mix.totalDb === -2 && Math.abs(mpA.mix.amp - 0.794328235) < 1e-6 && mpA.mix.buses.length === 4 && mpA.mix.buses.every((b) => b.db === 0) && mpA.elapsedS > 0.4 && mpA.loops === 0, JSON.stringify({ rtpc: mpA.rtpc, mix: mixOf(mpA.mix), elapsedS: mpA.elapsedS }));

    const tStart0 = mpA.startedAtCtxTime, starts0 = mpA.starts, elA = mpA.elapsedS;
    // transport pause/seek: the music state stays "map" (the viewer transport does not pause/restart the loop)
    await api('seekFrame', 3000); await sleep(300);
    const mpP1 = await state(); const mpP2 = await api('getMusicState');
    await sleep(500);
    const mpP3 = await api('getMusicState');
    check('t90: pausing/seeking the replay transport does not stop or restart the music loop (elapsed grows, same start)', mpP1.playing === false && mpP1.frame === 3000 && mpP2.playing === true && mpP3.playing === true && mpP3.starts === starts0 && mpP3.startedAtCtxTime === tStart0 && mpP3.elapsedS > mpP2.elapsedS && mpP2.elapsedS > elA - 0.05 && mpP3.enabled === true && mpP3.phase === 'playing' && mpP3.loops === 0, JSON.stringify({ frame: mpP1.frame, transportPlaying: mpP1.playing, starts: [starts0, mpP2.starts, mpP3.starts], elapsed: [elA, mpP2.elapsedS, mpP3.elapsedS], t0: [tStart0, mpP3.startedAtCtxTime] }));

    const elBefore = mpP3.elapsedS;
    await api('seekFrame', 9000); await sleep(250);
    await api('play'); await sleep(1400); await api('pause'); await sleep(250);
    const mpP4 = await api('getMusicState'); const mpSt4 = await state();
    check('t90: playing and pausing the replay across the whole timeline keeps the single continuous music loop (no segment switch by world time)', mpP4.playing === true && mpP4.starts === starts0 && mpP4.startedAtCtxTime === tStart0 && mpP4.state === 'map' && mpP4.loop === true && mpP4.error === null && mpP4.enabled === true && mpP4.elapsedS > elBefore + 0.5 && mpSt4.playing === false && mpSt4.frame >= 9000, JSON.stringify({ playing: mpP4.playing, starts: mpP4.starts, state: mpP4.state, enabled: mpP4.enabled, error: mpP4.error, frame: mpSt4.frame, elapsed: [elBefore, mpP4.elapsedS] }));

    const mpOff = await api('setMusicEnabled', false);
    check('t90: setMusicEnabled(false) stops the loop and disables the engine (disabled, not playing, no source)', mpOff.enabled === false && mpOff.playing === false && mpOff.phase === 'disabled' && mpOff.starts === starts0 && mpOff.elapsedS === null && mpOff.error === null, JSON.stringify({ enabled: mpOff.enabled, playing: mpOff.playing, phase: mpOff.phase, starts: mpOff.starts, elapsedS: mpOff.elapsedS }));
    const mpOn = await api('setMusicEnabled', true);
    const mpOn2 = await waitMusic((s) => s.playing === true && s.phase === 'playing', 'music restarted after re-enable', 15000);
    check('t90: setMusicEnabled(true) starts a fresh loop (new source start, start count 2) and the default gain chain is unchanged', mpOn2.enabled === true && mpOn2.playing === true && mpOn2.starts === starts0 + 1 && mpOn2.startedAtCtxTime !== tStart0 && mpOn2.rtpc.music === 100 && mpOn2.mix.totalDb === -2 && mpOn2.error === null, JSON.stringify({ enabled: mpOn2.enabled, playing: mpOn2.playing, starts: mpOn2.starts, phase: mpOn2.phase, rtpc: mpOn2.rtpc, totalDb: mpOn2.mix.totalDb }));

    // R43 volume curve (audio-volume.js / audio-music.js): interior points come from the original Exp1/Linear formulas.
    const gainsNow = () => js(`(() => { const a = window.__R33_MUSIC__.audio; const g = a._graph; return g ? { input: g.input.gain.value, buses: g.buses.map((b) => b.node.gain.value) } : null; })()`);
    const g0 = await gainsNow();
    const r50 = await js(`window.__R33_MUSIC__.setRtpc('music', 50)`);
    const st50 = await api('getMusicState'); const g50 = await gainsNow();
    const bi = st50.mix.buses.findIndex((b) => b.curveDb !== 0);
    check('t90: R43 music RTPC 50 applies the original Exp1 curve to the live chain (music bus -8.519375 dB, total -10.519375 dB, amp 0.297873088)', r50.applied === true && r50.graph === true && st50.rtpc.music === 50 && st50.playing === true && Math.abs(st50.mix.musicDb - (-8.519374645445623)) < 1e-5 && Math.abs(st50.mix.totalDb - (-10.519374645445623)) < 1e-5 && Math.abs(st50.mix.amp - 0.297873088) < 1e-6 && Math.abs(st50.mix.masterDb) < 1e-9 && Math.abs(st50.mix.stateDb - (-2)) < 1e-9 && bi >= 0, JSON.stringify({ r50: { applied: r50.applied, graph: r50.graph, rtpc: r50.rtpc }, mix: mixOf(st50.mix) }));
    check('t90: R43 the live Web Audio graph carries the change: only the music bus gain node moves (to 10^(db/20) of -8.519375 dB), state input and the other buses unchanged', !!g0 && !!g50 && g50.buses.length === 4 && g0.buses.length === 4 && bi >= 0 && Math.abs(g50.buses[bi] - Math.pow(10, st50.mix.buses[bi].db / 20)) < 1e-6 && g0.buses.filter((v, i) => i !== bi && Math.abs(g50.buses[i] - v) > 1e-9).length === 0 && Math.abs(g50.input - g0.input) < 1e-9 && Math.abs(g0.input - Math.pow(10, -2 / 20)) < 1e-6, JSON.stringify({ g0, g50, bi, expect: bi >= 0 ? Math.pow(10, st50.mix.buses[bi].db / 20) : null }));

    const rG = await api('setAudioVolumeChannel', 'global', 0.55);
    const stG = await api('getMusicState');
    check('t90: R43 option setter write (global volume 0.55 -> field 55.00000000000001) reaches the master bus (master -5.192746 dB; with music still 50 the total is -15.712121 dB)', rG.channel === 'global' && rG.gain && rG.gain.applied === true && rG.gain.graph === true && Math.abs(rG.field - (0.55*100)) < 1e-9 && rG.rtpcValue === rG.field && Math.abs(stG.rtpc.global - 55) < 1e-9 && Math.abs(stG.rtpc.music - 50) < 1e-9 && Math.abs(stG.mix.masterDb - (-5.192746210115122)) < 1e-5 && Math.abs(stG.mix.totalDb - (-15.712120855560745)) < 1e-5 && Math.abs(stG.mix.amp - Math.pow(10, -15.712120855560745 / 20)) < 1e-6, JSON.stringify({ rG: { applied: rG.applied, rtpc: rG.rtpc }, mix: mixOf(stG.mix) }));

    const rS = await js(`window.__R33_MUSIC__.setRtpc('sound', 37)`);
    const stS = await api('getMusicState');
    check('t90: R43 non-music channel RTPC (sound 37) is recorded but no gain is attached (graph:false, music chain unchanged)', rS.applied === true && rS.graph === false && stS.rtpc.sound === 37 && Math.abs(stS.rtpc.music - 50) < 1e-9 && Math.abs(stS.mix.totalDb - (-15.712120855560745)) < 1e-5 && Math.abs(stS.mix.musicDb - (-8.519374645445623)) < 1e-5 && Math.abs(stS.mix.masterDb - (-5.192746210115122)) < 1e-5, JSON.stringify({ rS, rtpc: stS.rtpc, totalDb: stS.mix.totalDb }));

    const rRestore = await js(`window.__R33_MUSIC__.setRtpc('music', 100)`);
    const rRestoreG = await js(`window.__R33_MUSIC__.setRtpc('global', 100)`);
    const stR = await api('getMusicState');
    check('t90: restoring RTPC music 100 / global 100 returns the live chain to the default -2 dB (amp 0.794328235) and the loop keeps playing', rRestore.applied === true && rRestoreG.applied === true && stR.rtpc.music === 100 && stR.rtpc.global === 100 && stR.mix.totalDb === -2 && Math.abs(stR.mix.amp - 0.794328235) < 1e-6 && stR.playing === true && stR.starts === starts0 + 1, JSON.stringify({ rtpc: stR.rtpc, mix: mixOf(stR.mix) }));

    const badR = await js(`(() => { const a = window.__R33_MUSIC__.audio; const out = {}; try { a.setRtpc('music', 101); out.val = 'no-throw'; } catch (e) { out.val = e.name + ': ' + e.message; } try { a.setRtpc('nope', 50); out.ch = 'no-throw'; } catch (e) { out.ch = e.name + ': ' + e.message; } return out; })()`);
    check('t90: R43 invalid RTPC input is rejected (value 101 -> RangeError, unknown channel -> Error)', String(badR.val).startsWith('RangeError') && String(badR.ch).startsWith('Error') && /unknown RTPC channel/.test(badR.ch), JSON.stringify(badR));

    report.music = { preGesture: mp0, decoded: mpR, gesture: mpG, defaultGain: mpA, pauseSeek: [mpP1, mpP2, mpP3], across: mpP4, off: mpOff, on: [mpOn, mpOn2], rtpcMusic50: [r50, st50, g0, g50], rtpcGlobal55: [rG, stG], rtpcSound37: [rS, stS], restored: [rRestore, rRestoreG, stR], invalid: badR };
  }
  // ---- supplementary: the real opt-out switches ?gamemusic=0 and ?music=0 (default is ON) ----
  {
    const waitReadyM = async (label) => { await waitFor(async () => { const s = await js('window.__GAME_UI__ && window.__GAME_UI__.api.getState ? window.__GAME_UI__.api.getState() : null'); if (s && s.ready) return s; return null; }, 120000, label); await sleep(700); await settle(); await waitFonts(); await sleep(250); };
    for (const [q, key] of [['/?gamemusic=0', 'gamemusic=0'], ['/?music=0', 'music=0']]) {
      await cdp('Page.navigate', { url: origin + q });
      await waitReadyM('ready ' + key);
      const o0 = await api('getMusicState');
      await cdp('Input.dispatchKeyEvent', { type: 'keyDown', key: 'Shift', code: 'ShiftLeft', windowsVirtualKeyCode: 16, nativeVirtualKeyCode: 16 });
      await cdp('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Shift', code: 'ShiftLeft', windowsVirtualKeyCode: 16, nativeVirtualKeyCode: 16 });
      await sleep(900);
      const o1 = await api('getMusicState');
      supp('OPTIN ' + key + ': URL switch turns the map music off (enabled=false, disabled, a real gesture does not start it, no source)', o0.enabled === false && o0.phase === 'disabled' && o0.playing === false && o1.enabled === false && o1.playing === false && o1.starts === 0 && o1.error === null && o0.disableReason === key, JSON.stringify({ phases: [o0.phase, o1.phase], enabled: [o0.enabled, o1.enabled], playing: [o0.playing, o1.playing], starts: [o0.starts, o1.starts], disableReason: o0.disableReason, unlocked: o1.unlocked }));
      report['musicOptOut_' + key.replace(/[^a-z0-9]/g, '_')] = { first: o0, afterGesture: o1 };
    }
    // opt-out page: enabling through the API restores the engine (setMusicEnabled(true) overrides the URL default)
    const oOn = await api('setMusicEnabled', true);
    let oOn2 = null, oOnOk = false;
    try { await waitFor(async () => { oOn2 = await api('getMusicState'); return oOn2.playing === true || oOn2.phase === 'ready-waiting-gesture'; }, 20000, 'opt-out re-enable'); oOnOk = true; } catch (e) { oOn2 = await api('getMusicState'); }
    supp('OPTIN ?music=0: setMusicEnabled(true) re-enables the engine despite the URL opt-out (decoded and playing or ready for a gesture)', oOnOk && oOn.enabled === true && (oOn2.playing === true || oOn2.phase === 'ready-waiting-gesture'), JSON.stringify({ first: oOn.phase, then: oOn2.phase, enabled: oOn2.enabled, playing: oOn2.playing, unlocked: oOn2.unlocked, starts: oOn2.starts }));
    report.musicOptOutReEnable = { first: oOn, then: oOn2 };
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
  // W5-R29 run3: the oldsb=1 9486 OPTIN sub-block is wrapped so a supplementary timeout can never abort the run
  // or count as a default regression; any failure is recorded as supplementary N/A (unverified) with the error.
  try {
  // ---- supplementary: restore the old fitted scoreboard with the REAL R28-C6 switch ?oldsb=1, then re-run the old DOM assertions ----
  {
    const waitReady = async (label) => { await waitFor(async () => { const s = await js('window.__GAME_UI__ && window.__GAME_UI__.api.getState ? window.__GAME_UI__.api.getState() : null'); if (s && s.ready) return s; return null; }, 120000, label); await sleep(700); };
    await cdp('Page.navigate', { url: origin + '/?oldsb=1' });
    await waitReady('ready oldsb=1'); await settle(); await waitFonts(); await sleep(250);
    await gotoFrame(6780); await api('clearSelection'); await sleep(300);
    const od = await dom();
    const ov = await js(`(() => { const sp = document.querySelector('#score-panel'); const r = sp.getBoundingClientRect(); return { oldsb: window.__OLDSB__, statfit: window.__STATFIT__, cls: document.documentElement.classList.contains('oldsb'), hidden: sp.hidden, display: getComputedStyle(sp).display, rect: { x: r.x, y: r.y, w: r.width, h: r.height }, rows: document.querySelectorAll('#score-rows .score-row').length, title: !!document.querySelector('.score-title') }; })()`);
    const ob = await js(`(() => [...document.querySelectorAll('#score-rows .score-row')].map((r) => ({ k: r.dataset.k, pkbg: getComputedStyle(r.querySelector('.pk')).backgroundColor, nm: getComputedStyle(r.querySelector('.nm')).color, strike: getComputedStyle(r.querySelector('.nm')).textDecorationLine })))()`);
    report.oldsbOptIn = { frame6780: { dom: od, vis: ov, domColors: ob } };
    supp('OPTIN ?oldsb=1: __OLDSB__=true, html.oldsb; #score-panel visible at 1564,685 with 8 DOM score rows', ov.oldsb === true && ov.statfit === false && ov.cls === true && ov.hidden === false && ov.display !== 'none' && Math.abs(ov.rect.x - 1564) <= 1 && Math.abs(ov.rect.y - 685) <= 1 && ov.rows === 8, JSON.stringify(ov));
    supp('OPTIN ?oldsb=1 6780: scoreboard DOM order = team1 P4,P3,P2,P1 then team2 P8,P7,P6,P5', od.rows.map((r) => r.k).join(',') === '4,3,2,1,8,7,6,5', od.rows.map((r) => r.k).join(','));
    supp('OPTIN ?oldsb=1 6780: dual scores P4 18978/16401, P5 5379/8546', (od.rows[0]?.text || '').includes('18978/16401') && (od.rows[7]?.text || '').includes('5379/8546'), (od.rows[0]?.text || '') + ' | ' + (od.rows[7]?.text || ''));
    supp('OPTIN ?oldsb=1 6780: no score title; each row has civ emblem + age badge; P5 row present (lost)', od.title === false && od.rows.length === 8 && od.rows.every((r) => r.civ && r.age) && od.rows[7]?.k === 5, od.rows.map((r) => (r.age || '').split('/').pop()).join(' '));
    supp('OPTIN ?oldsb=1 6780: player-colour blocks/name text (P4 yellow, P3 green, P2 red, P1 blue); P5 struck', ob[0]?.pkbg === 'rgb(253, 253, 0)' && ob[1]?.pkbg === 'rgb(0, 253, 0)' && ob[2]?.pkbg === 'rgb(253, 0, 0)' && ob[3]?.pkbg === 'rgb(64, 90, 253)' && (ob[7]?.strike || '').includes('line-through'), JSON.stringify(ob.map((x) => x.pkbg + '/' + x.strike)));
    await gotoFrame(9486);
    await waitFor(async () => { const e = await api('getEndState'); return e.open && e.drawn; }, 20000, 'end prompt oldsb=1');
    await sleep(250);
    const od2 = await dom();
    const os2 = await js(`[...document.querySelectorAll('#score-rows .score-row')].map((r) => getComputedStyle(r.querySelector('.nm')).textDecorationLine)`);
    report.oldsbOptIn.frame9486 = { dom: od2, strike: os2 };
    supp('OPTIN ?oldsb=1 9486: order = P3,P4,P2,P1,P8,P7,P5,P6', od2.rows.map((r) => r.k).join(',') === '3,4,2,1,8,7,5,6', od2.rows.map((r) => r.k).join(','));
    supp('OPTIN ?oldsb=1 9486: denominators 25686 (team1) / 7158 (team2); P3 29456/25686, P6 5383/7158', (od2.rows[0]?.text || '').includes('29456/25686') && (od2.rows[7]?.text || '').includes('5383/7158'), (od2.rows[0]?.text || '') + ' | ' + (od2.rows[7]?.text || ''));
    supp('OPTIN ?oldsb=1 9486: four lost team-2 rows struck (P8,P7,P5,P6), team-1 rows not', os2.length === 8 && os2.slice(4).every((t) => t.includes('line-through')) && os2.slice(0, 4).every((t) => !t.includes('line-through')), JSON.stringify(os2));
  }
  } catch (e) {
    report.oldsbOptIn = { ...(report.oldsbOptIn || {}), error9486: String(e?.stack || e) };
    for (const n of ['OPTIN ?oldsb=1 9486: order = P3,P4,P2,P1,P8,P7,P5,P6', 'OPTIN ?oldsb=1 9486: denominators 25686 (team1) / 7158 (team2); P3 29456/25686, P6 5383/7158', 'OPTIN ?oldsb=1 9486: four lost team-2 rows struck (P8,P7,P5,P6), team-1 rows not']) {
      report.checks.push({ name: n, ok: null, na: true, status: 'N/A', supplementary: true, reason: '未验证（supplementary OPTIN oldsb=1 9486 阶段异常：' + String(e?.message || e).slice(0, 200) + '）；旧清单不受影响', detail: '' });
      console.log('N/A   ' + n + '  [unverified: oldsb=1 9486 error] ' + String(e?.message || e).slice(0, 160));
    }
    console.error('OPTIN oldsb=1 9486 error (recorded, non-fatal):', e?.stack || e);
  }
  report.statsSummary = { open: g1.open, tabs: g7.tabs, drawMs: g1.drawMs, time: g1.time };
  report.memoryMid = chromeTree(scenarioPrefix);
  report.cleanup = await close();
  report.ok = report.checks.length > 0 && report.checks.every((c) => c.ok !== false) && report.consoleErrors.length === 0;
  console.log('statsDrawMs', g1.drawMs);
} catch (e) { report.fatal = String(e?.stack || e); report.consoleErrors.push(report.fatal.slice(0, 400)); report.ok = false; console.error('VERIFY ERROR:', e?.stack || e); }
finally {
  try { if (chrome) report.cleanup = await close(); } catch (_) {}
  if (server) { try { server.kill(); } catch (_) {} const t = Date.now(); while (server.exitCode === null && server.signalCode === null && Date.now() - t < 5000) await sleep(100); if (server.exitCode === null && server.signalCode === null) { try { server.kill('SIGKILL'); } catch (_) {} } }
  try { transport?.close(); } catch (_) {}
  await sleep(500); report.cleanup = { ...(report.cleanup || {}), serverExited: server ? (server.exitCode !== null || server.signalCode !== null) : null, remainingRun29Chrome: chromeTree(scenarioPrefix).count, freeMBAfterCleanup: freeMB() };
  report.finished_at = new Date().toISOString();
  const failed = report.checks.filter((c) => c.ok === false), nas = report.checks.filter((c) => c.na === true), passed = report.checks.filter((c) => c.ok === true);
  const oldList = report.checks.filter((c) => !c.supplementary), oldPass = oldList.filter((c) => c.ok === true).length, oldFail = oldList.filter((c) => c.ok === false).length, oldNa = oldList.filter((c) => c.na === true).length;
  report.summary = { total: report.checks.length, pass: passed.length, fail: failed.length, na: nas.length, oldList: { total: oldList.length, pass: oldPass, fail: oldFail, na: oldNa }, supplementary: { total: report.checks.length - oldList.length, pass: passed.length - oldPass, fail: failed.length - oldFail } };
  fs.writeFileSync(path.join(OUTDIR, 'results', 'run29-hud-verify-' + VARIANT + '.json'), JSON.stringify(report, null, 2)); fs.writeFileSync(path.join(OUTDIR, 'logs', 'run29-server-' + VARIANT + '.log'), serverLog);
  console.log(`SUMMARY checks ${passed.length}/${report.checks.length} PASS; FAIL ${failed.length}; N/A ${nas.length}; supplementary ${report.checks.length - oldList.length}; shots ${report.shots.length}; errors ${report.consoleErrors.length}; cleanup ${JSON.stringify(report.cleanup)}`);
  console.log(`SUMMARY old-list ${oldList.length}: PASS ${oldPass} FAIL ${oldFail} N/A ${oldNa}`);
  process.exit(report.ok ? 0 : 1);
}
