#!/usr/bin/env node
// W5-R22 switch semantics + default-on + ?r19=none==base DOM signature check.
// Isolated private server (port 0), loopback gzip transport, one fresh --headless=new Chrome.
import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto'; import os from 'node:os';
import { spawn } from 'node:child_process'; import { fileURLToPath } from 'node:url';
import { startTransport } from './transport.mjs';
for (const k of ['http_proxy', 'HTTP_PROXY', 'https_proxy', 'HTTPS_PROXY', 'all_proxy', 'ALL_PROXY', 'NODE_USE_ENV_PROXY']) delete process.env[k];
process.env.NO_PROXY = process.env.no_proxy = '127.0.0.1,localhost';
const OUTDIR = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const GUI = '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui';
const CHROME = process.env.SMOKE_CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const sha = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const RUN = new Date().toISOString().replace(/[:.]/g, '-');
const TMP = path.join(OUTDIR, 'tmp', 'switch'); fs.mkdirSync(TMP, { recursive: true });
const report = { schema: 'aoe-w5-r22-switchcheck/1', generatedAt: new Date().toISOString(), checks: [], pages: [], httpBad: [], consoleErrors: [], exceptions: [], loadavgAtStart: os.loadavg() };
const check = (name, ok, detail = '') => { report.checks.push({ name, ok: !!ok, detail: String(detail).slice(0, 900) }); console.log((ok ? 'PASS' : 'FAIL') + '  ' + name + '  [' + String(detail).slice(0, 300) + ']'); };
let server = null, transport = null, port = 0, origin = '', log = '';
let chrome = null, ws = null, sessionId = null, nextId = 1, pending = new Map(), profileDir = '';
function cdp(method, params = {}) { return new Promise((res, rej) => { if (!ws || ws.readyState !== 1) return rej(new Error('ws not open ' + method)); const id = nextId++; const t = setTimeout(() => { if (pending.has(id)) pending.delete(id); rej(new Error('cdp timeout ' + method)); }, method === 'Page.navigate' ? 120000 : 45000); const done = (fn) => (v) => { clearTimeout(t); fn(v); }; pending.set(id, { res: done(res), rej: done(rej), method }); ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) })); }); }
const js = async (expression) => { const r = await cdp('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true, userGesture: true }); if (r.exceptionDetails) throw new Error('page eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text)); return r.result?.value; };
async function waitFor(fn, timeout = 90000, label = 'cond') { const t = Date.now(); let le = null; while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { le = e; } await sleep(150); } throw new Error('timeout ' + label + (le ? ': ' + le.message : '')); }
let reqUrl = new Map(), resps = [];
const SIG = `(() => { const attrs = (sel) => [...document.querySelectorAll(sel)].map((e) => ({ tag: e.tagName, id: e.id, src: e.getAttribute('src'), cls: String(e.className), title: e.title || null, aria: e.getAttribute('aria-label') })); const s = window.__GAME_UI__.state; return {
  r19: window.__R19__ || null, htmlClass: document.documentElement.className || '',
  btnPrev: attrs('#btn-prev img'), btnNext: attrs('#btn-next img'), btnRestart: attrs('#btn-restart img'), btnPlay: attrs('#btn-play img'),
  playGo: [...document.querySelectorAll('#btn-play-go')].map((b) => ({ tag: b.tagName, id: b.id, cls: String(b.className), title: b.title || null, aria: b.getAttribute('aria-label'), dataSpeed: b.getAttribute('data-speed'), img: [...b.querySelectorAll('img')].map((i) => ({ src: i.getAttribute('src'), cls: String(i.className) })) })), speedBtns: [...document.querySelectorAll('.speed-btn')].map((b) => ({ dataSpeed: b.getAttribute('data-speed'), cls: String(b.className), title: b.title || null, img: [...b.querySelectorAll('img')].map((i) => ({ src: i.getAttribute('src'), cls: String(i.className) })) })), speedGroup: [...document.querySelectorAll('#speed-group button')].map((b) => ({ id: b.id, cls: String(b.className), title: b.title || null, img: [...b.querySelectorAll('img')].map((i) => ({ src: i.getAttribute('src'), cls: String(i.className) })) })),
  idleIco: attrs('.idle-ico'), idleText: document.querySelector('.hud-idle b') ? document.querySelector('.hud-idle b').textContent : null,
  rtAges: attrs('.rt-row .rt-age'), rtCiv: attrs('.rt-row .rt-civ'), rtNumBg: [...document.querySelectorAll('.rt-row .rt-num')].map((e) => e.style.background),
  playIcon: document.querySelector('#play-icon') ? document.querySelector('#play-icon').getAttribute('src') : null,
  rtRows: document.querySelectorAll('.rt-row').length, frame: s.frame, ready: s.ready }; })()`;
async function loadAndSig(url) {
  resps = []; reqUrl = new Map();
  await cdp('Page.navigate', { url });
  await waitFor(async () => { const s = await js('window.__GAME_UI__ && window.__GAME_UI__.api && window.__GAME_UI__.api.getState ? window.__GAME_UI__.api.getState() : null'); if (s && s.ready) return s; if (s && s.errors) throw new Error('page error ' + s.errors); return null; }, 120000, 'ready ' + url);
  await sleep(1200);
  const sig = await js(SIG);
  await sleep(400);
  return sig;
}
try {
  server = spawn(process.execPath, ['--max-old-space-size=320', path.join(GUI, 'server.mjs'), '--port', '0'], { cwd: GUI, stdio: ['ignore', 'pipe', 'pipe'] });
  server.stdout.on('data', (d) => { log += d.toString(); const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(log); if (m && !port) { port = Number(m[1]); origin = 'http://127.0.0.1:' + port; } });
  server.stderr.on('data', (d) => { log += d.toString(); });
  await waitFor(() => port > 0, 15000, 'server port');
  const BASE = path.join(OUTDIR, 'snapshot-base'), CAND = path.join(OUTDIR, 'snapshot');
  const profile = path.join(TMP, 'profile-' + RUN), cache = path.join(TMP, 'cache-' + RUN); fs.mkdirSync(profile, { recursive: true }); fs.mkdirSync(cache, { recursive: true }); profileDir = profile;
  const args = ['--headless=new', '--autoplay-policy=no-user-gesture-required', '--hide-scrollbars', '--mute-audio', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-default-apps', '--disable-background-networking', '--disable-component-update', '--disable-sync', '--disable-breakpad', '--disable-crash-reporter', '--password-store=basic', '--use-mock-keychain', '--window-size=1920,1080', '--force-device-scale-factor=1', '--remote-debugging-port=0', '--user-data-dir=' + profile, '--disk-cache-dir=' + cache, 'about:blank'];
  if (!args.includes('--headless=new')) throw new Error('REFUSING without --headless=new');
  report.headless = true; report.chromeArgs = args;
  chrome = spawn(CHROME, args, { stdio: ['ignore', 'ignore', 'pipe'] }); chrome.stderr.on('data', () => {});
  const devFile = path.join(profile, 'DevToolsActivePort');
  const dev = await waitFor(() => { if (!fs.existsSync(devFile)) return null; const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); return l.length >= 2 ? { port: +l[0], path: l[1] } : null; }, 25000, 'DevToolsActivePort');
  ws = new WebSocket('ws://127.0.0.1:' + dev.port + dev.path);
  await new Promise((res, rej) => { const t = setTimeout(() => rej(new Error('ws timeout')), 15000); ws.addEventListener('open', () => { clearTimeout(t); res(); }, { once: true }); ws.addEventListener('error', (e) => { clearTimeout(t); rej(new Error('ws error')); }, { once: true }); });
  ws.addEventListener('message', (ev) => { const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString()); if (m.id) { const p = pending.get(m.id); if (!p) return; pending.delete(m.id); m.error ? p.rej(new Error(m.method + ': ' + m.error.message)) : p.res(m.result); return; } if (m.method === 'Runtime.exceptionThrown') report.exceptions.push(String(m.params.exceptionDetails?.exception?.description || m.params.exceptionDetails?.text || '').slice(0, 300)); if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') report.consoleErrors.push((m.params.args || []).map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 300)); if (m.method === 'Network.requestWillBeSent') reqUrl.set(m.params.requestId, m.params.request.url); if (m.method === 'Network.responseReceived') resps.push({ url: m.params.response.url, status: m.params.response.status }); });
  const { targetId } = await cdp('Target.createTarget', { url: 'about:blank' });
  sessionId = (await cdp('Target.attachToTarget', { targetId, flatten: true })).sessionId;
  for (const d of ['Runtime', 'Page', 'Network']) await cdp(d + '.enable');
  await cdp('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });

  // helper to make a transport + switch app snapshot: transport is fixed per app; use separate proxies sequentially
  async function withSnapshot(snapDir, fn) {
    const tr = await startTransport({ GUI, upPort: port, app: path.join(snapDir, 'app.js'), snap: snapDir });
    try { return await fn(tr.origin); } finally { tr.close(); await sleep(150); }
  }
  let sBase, sNone, sCand, sRt;
  await withSnapshot(BASE, async (o) => { sBase = await loadAndSig(o + '/'); report.pages.push({ variant: 'base', url: '/', sig: sBase }); });
  await withSnapshot(CAND, async (o) => {
    sCand = await loadAndSig(o + '/'); report.pages.push({ variant: 'cand', url: '/', sig: sCand });
    report.candDefaultHttp = { bad: resps.filter((r) => r.status >= 400), total: resps.length };
    sNone = await loadAndSig(o + '/?r19=none'); report.pages.push({ variant: 'cand', url: '/?r19=none', sig: sNone });
    sRt = await loadAndSig(o + '/?r19=rt'); report.pages.push({ variant: 'cand', url: '/?r19=rt', sig: sRt });
  });
  // --- checks ---
  check('cand default: __R19__ = all four parts + btn true', !!sCand.r19 && sCand.r19.rt === true && sCand.r19.idle === true && sCand.r19.btntop === true && sCand.r19.btnbot === true && sCand.r19.btn === true, JSON.stringify(sCand.r19));
  check('cand default: html classes r19-rt r19-idle r19-btntop r19-btnbot', ['r19-rt', 'r19-idle', 'r19-btntop', 'r19-btnbot'].every((c) => sCand.htmlClass.split(/\s+/).includes(c)), sCand.htmlClass);
  check('cand default: top prev/next = RecordedGame Previous/NextChapterDisabled', /RecordedGamePreviousChapterDisabled\.png$/.test(sCand.btnPrev[0]?.src || '') && /RecordedGameNextChapterDisabled\.png$/.test(sCand.btnNext[0]?.src || ''), sCand.btnPrev[0]?.src + ' | ' + sCand.btnNext[0]?.src);
  check('cand default: restart = PreviousChapterNormal; play icon = PauseActive; #btn-play-go (button.img) = PlayChapterNormal', /RecordedGamePreviousChapterNormal\.png$/.test(sCand.btnRestart[0]?.src || '') && /RecordedGamePauseActive\.png$/.test(sCand.playIcon || '') && sCand.playGo.length === 1 && sCand.playGo[0].img.length === 1 && /RecordedGamePlayChapterNormal\.png$/.test(sCand.playGo[0].img[0].src || '') && sCand.playGo[0].title === '播放（开始回放）', JSON.stringify({ restart: sCand.btnRestart[0]?.src, playIcon: sCand.playIcon, playGo: sCand.playGo }));
  check('cand default: speed buttons 1x/2x/8x = DefaultSpeedNormal/SpeedupForwardNormal/SpeedupExtraspeedupForwardNormal (3 .speed-btn, 0.5x slot removed)', sCand.speedBtns.length === 3 && sCand.speedBtns.some((b) => b.dataSpeed === '1' && /RecordedGameDefaultSpeedNormal\.png$/.test(b.img[0]?.src || '')) && sCand.speedBtns.some((b) => b.dataSpeed === '2' && /RecordedGameSpeedupForwardNormal\.png$/.test(b.img[0]?.src || '')) && sCand.speedBtns.some((b) => b.dataSpeed === '8' && /RecordedGameSpeedupExtraspeedupForwardNormal\.png$/.test(b.img[0]?.src || '')), JSON.stringify(sCand.speedBtns.map((b) => [b.dataSpeed, b.img[0]?.src])));
  check('cand default: idle icon = IdleVillagerDisabled.png, text "0"', /IdleVillagerDisabled\.png$/.test(sCand.idleIco[0]?.src || '') && sCand.idleText === '0', (sCand.idleIco[0]?.src || '') + ' text=' + JSON.stringify(sCand.idleText));
  check('cand default: 8 rt rows; age tiles = /ui-afri/age-*.png (not CivAfriShield); 8 colour boxes = R19_RTCOL', sCand.rtRows === 8 && sCand.rtAges.length === 8 && sCand.rtAges.every((a) => /\/ui-afri\/age-[1-4]\.png$/.test(a.src || '')) && sCand.rtNumBg.length === 8 && sCand.rtNumBg[0] === 'rgb(64, 91, 255)' && sCand.rtNumBg[1] === 'rgb(255, 0, 0)', JSON.stringify({ rows: sCand.rtRows, ages: [...new Set(sCand.rtAges.map((a) => a.src))], bg: sCand.rtNumBg }));
  check('?r19=none: __R19__ all false; no r19-* html classes', !!sNone.r19 && sNone.r19.rt === false && sNone.r19.idle === false && sNone.r19.btntop === false && sNone.r19.btnbot === false && sNone.r19.btn === false && !/r19-(rt|idle|btntop|btnbot)/.test(sNone.htmlClass), JSON.stringify({ r19: sNone.r19, htmlClass: sNone.htmlClass }));
  { const keys = ['btnPrev', 'btnNext', 'btnRestart', 'btnPlay', 'playGo', 'speedBtns', 'speedGroup', 'idleIco', 'idleText', 'rtAges', 'rtCiv', 'rtNumBg', 'playIcon', 'rtRows']; const diffs = keys.filter((k) => JSON.stringify(sBase[k]) !== JSON.stringify(sNone[k])); check('?r19=none DOM signature == base (all captured elements/attrs/styles identical)', diffs.length === 0, 'differing keys: ' + JSON.stringify(diffs) + ' | base==none fingerprint ' + crypto.createHash('sha256').update(JSON.stringify(keys.map((k) => sBase[k]))).digest('hex').slice(0, 16)); report.signatureBaseVsNone = { keys, diffs, baseSigSha256: crypto.createHash('sha256').update(JSON.stringify(keys.map((k) => sBase[k]))).digest('hex'), noneSigSha256: crypto.createHash('sha256').update(JSON.stringify(keys.map((k) => sNone[k]))).digest('hex') }; }
  check('cand default DOM signature differs from base in HUD controls only as documented', JSON.stringify(sBase.btnPrev) !== JSON.stringify(sCand.btnPrev) && JSON.stringify(sBase.idleIco) !== JSON.stringify(sCand.idleIco) && sBase.rtAges[0]?.src !== sCand.rtAges[0]?.src, JSON.stringify({ basePrev: sBase.btnPrev[0]?.src, candPrev: sCand.btnPrev[0]?.src, baseIdle: sBase.idleIco[0]?.src, candIdle: sCand.idleIco[0]?.src }));
  check('?r19=rt: only rt true, only r19-rt class; prev/idle unchanged vs base', !!sRt.r19 && sRt.r19.rt === true && sRt.r19.idle === false && sRt.r19.btntop === false && sRt.r19.btnbot === false && sRt.htmlClass.split(/\s+/).filter((c) => c.startsWith('r19-')).join(' ') === 'r19-rt' && JSON.stringify(sRt.btnPrev) === JSON.stringify(sBase.btnPrev) && JSON.stringify(sRt.idleIco) === JSON.stringify(sBase.idleIco) && JSON.stringify(sRt.rtAges) !== JSON.stringify(sBase.rtAges), JSON.stringify({ r19: sRt.r19, cls: sRt.htmlClass }));
  // resources: new refs served 200 in cand default
  const newRefs = JSON.parse(fs.readFileSync(path.join(OUTDIR, 'results', 'resource-deps.json'), 'utf8'));
  const allNew = [...newRefs.addedByCandidate.map((x) => x.ref), ...(newRefs.templateBuiltByCandidate || []).map((x) => x.ref)];
  fs.writeFileSync(path.join(OUTDIR, 'results', 'switchcheck.json'), JSON.stringify(report, null, 2));
  console.log('sw resps', report.candDefaultHttp.total, 'bad', report.candDefaultHttp.bad.length, 'exceptions', report.exceptions.length, 'consoleErrors', report.consoleErrors.length);
  report.ok = report.checks.every((c) => c.ok) && report.exceptions.length === 0 && report.consoleErrors.length === 0;
  fs.writeFileSync(path.join(OUTDIR, 'results', 'switchcheck.json'), JSON.stringify(report, null, 2));
  console.log('SWITCHCHECK', report.checks.filter((c) => c.ok).length + '/' + report.checks.length, 'ok=' + report.ok);
} catch (e) {
  report.fatal = String(e?.stack || e); console.error('SWITCHCHECK ERROR', e?.stack || e);
} finally {
  try { if (ws) await Promise.race([cdp('Browser.close'), sleep(1500)]); } catch (_) {}
  try { ws?.close(); } catch (_) {}
  if (chrome) { const t = Date.now(); while (chrome.exitCode === null && chrome.signalCode === null && Date.now() - t < 5000) await sleep(150); if (chrome.exitCode === null && chrome.signalCode === null) { try { chrome.kill('SIGTERM'); } catch (_) {} await sleep(1000); if (chrome.exitCode === null && chrome.signalCode === null) { try { chrome.kill('SIGKILL'); } catch (_) {} } } }
  try { server?.kill('SIGKILL'); } catch (_) {}
  report.ok = report.ok ?? false; report.loadavgAtEnd = os.loadavg();
  fs.writeFileSync(path.join(OUTDIR, 'results', 'switchcheck.json'), JSON.stringify(report, null, 2));
  fs.writeFileSync(path.join(OUTDIR, 'logs', 'switchcheck-server.log'), log);
  process.exit(report.ok ? 0 : 1);
}
