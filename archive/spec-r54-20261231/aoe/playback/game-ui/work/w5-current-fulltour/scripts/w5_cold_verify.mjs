#!/usr/bin/env node
// W5 cold verification of one failed-on-demand asset load on the FROZEN snapshot.
// Fresh private upstream + fresh proxy + brand-new Chrome profile/cache, direct seek to one frame.
// Read-only w.r.t. production and the main traversal results. Writes only under work/cold-verify/.
// Usage: node scripts/w5_cold_verify.mjs --frame 6057 --target /renderpack/layers-lite-mask/2653/p2-shadow.png [--out run-6057]
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import crypto from 'node:crypto';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';

for (const k of ['http_proxy', 'HTTP_PROXY', 'https_proxy', 'HTTPS_PROXY', 'all_proxy', 'ALL_PROXY', 'NODE_USE_ENV_PROXY']) delete process.env[k];
process.env.NO_PROXY = process.env.no_proxy = '127.0.0.1,localhost';
const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(SCRIPT_DIR, '..');
const GUI = '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui';
const SNAP = path.join(WORK, 'snapshot');
const CHROME = process.env.SMOKE_CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const EXPECT_APP_SHA = '419c943ac7c5426df4feb1fac8689144d4cafd46a3e1d3a78eb8e7b88424328f';
const SNAP_MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8' };
const argv = process.argv.slice(2);
const opt = (name, def) => { const i = argv.indexOf('--' + name); return i >= 0 && i + 1 < argv.length ? argv[i + 1] : def; };
const FRAME = Number(opt('frame', '0'));
const TARGET = opt('target', '');
const OUTNAME = opt('out', `run-${FRAME}`);
if (!Number.isInteger(FRAME) || FRAME < 0 || FRAME >= 9487 || !TARGET.startsWith('/')) { console.error('usage: --frame N --target /asset/path'); process.exit(2); }
const OUT = path.join(WORK, 'cold-verify', OUTNAME);
fs.mkdirSync(path.join(OUT, 'tmp'), { recursive: true });
const log = (s) => fs.appendFileSync(path.join(OUT, 'run.log'), `${new Date().toISOString()} ${s}\n`);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const sha256 = (buf) => crypto.createHash('sha256').update(buf).digest('hex');
const writeJson = (name, obj) => fs.writeFileSync(path.join(OUT, name), JSON.stringify(obj, null, 2) + '\n');
const startedAt = new Date().toISOString();
const result = { startedAt, frame: FRAME, target: TARGET, out: OUT, checks: {}, ok: false };
let ws = null, chrome = null, upstream = null, proxy = null, sessionId = null;
const pending = new Map(); let nextId = 1;
const events = [];
const access = [];
function addEvent(type, obj) { const e = { ts: new Date().toISOString(), type, ...obj }; events.push(e); try { fs.appendFileSync(path.join(OUT, 'events.jsonl'), JSON.stringify(e) + '\n'); } catch (_) {} }
function cdp(method, params = {}, timeoutMs = 30000) {
  return new Promise((res, rej) => {
    const id = nextId++;
    let timer = null;
    const entry = { method, res: (v) => { if (timer) clearTimeout(timer); res(v); }, rej: (e) => { if (timer) clearTimeout(timer); rej(e); } };
    pending.set(id, entry);
    if (timeoutMs > 0) timer = setTimeout(() => { if (pending.get(id) === entry) { pending.delete(id); rej(new Error(method + ' timeout after ' + timeoutMs + 'ms')); } }, timeoutMs);
    try { ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) })); }
    catch (e) { if (pending.get(id) === entry) pending.delete(id); if (timer) clearTimeout(timer); rej(e); }
  });
}
const js = async (expression, awaitPromise = true, timeoutMs = 30000) => {
  const r = await cdp('Runtime.evaluate', { expression, returnByValue: true, awaitPromise, userGesture: true }, timeoutMs);
  if (r.exceptionDetails) throw new Error('page eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text));
  return r.result?.value;
};
async function waitFor(fn, timeout, label, interval = 200) {
  const t = Date.now(); let le = null;
  while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { le = e; } await sleep(interval); }
  throw new Error('timeout waiting for ' + label + (le ? ' / ' + le.message : ''));
}
const proxies = { '/': 'index.html', '/index.html': 'index.html', '/app.js': 'app.js', '/app.css': 'app.css', '/ui-fonts.js': 'ui-fonts.js' };

async function main() {
  log(`START frame=${FRAME} target=${TARGET}`);
  // fresh private upstream from live data; snapshot overrides all UI bytes
  upstream = spawn(process.execPath, ['--max-old-space-size=320', path.join(GUI, 'server.mjs'), '--port', '0'], { cwd: GUI, stdio: ['ignore', 'pipe', 'pipe'], env: { ...process.env, TMP: path.join(OUT, 'tmp'), TMPDIR: path.join(OUT, 'tmp') } });
  let upLog = ''; upstream.stdout.on('data', (d) => { upLog += d.toString(); }); upstream.stderr.on('data', (d) => { upLog += d.toString(); });
  const upPort = await waitFor(() => { const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(upLog); return m ? Number(m[1]) : null; }, 20000, 'upstream port');
  fs.writeFileSync(path.join(OUT, 'upstream.log'), upLog);

  // proxy: frozen four UI files; forward data/render assets. Deliberately NO retry here: this cold check observes natural load.
  proxy = http.createServer((req, res) => {
    const u = new URL(req.url, 'http://x');
    const file = proxies[u.pathname];
    if (file && req.method === 'GET') {
      const body = fs.readFileSync(path.join(SNAP, file));
      res.writeHead(200, { 'content-type': SNAP_MIME[path.extname(file)] || 'application/octet-stream', 'content-length': body.length, 'cache-control': 'no-store' });
      access.push({ ts: new Date().toISOString(), method: req.method, url: req.url, status: 200, source: 'snapshot', bytes: body.length }); return res.end(body);
    }
    const t0 = Date.now();
    const p = http.request({ host: '127.0.0.1', port: upPort, path: req.url, method: req.method, agent: false, headers: { ...req.headers, host: '127.0.0.1:' + upPort, connection: 'close' } }, (r) => {
      const a = { ts: new Date().toISOString(), method: req.method, url: req.url, status: r.statusCode, source: 'upstream', bytes: Number(r.headers['content-length'] || 0), ms: Date.now() - t0 };
      access.push(a); try { fs.appendFileSync(path.join(OUT, 'access.jsonl'), JSON.stringify(a) + '\n'); } catch (_) {}
      r.on('error', (e) => { addEvent('upstreamResponseError', { url: req.url, message: String(e.message || e) }); try { res.destroy(); } catch (_) {} });
      try { res.writeHead(r.statusCode, r.headers); } catch (_) { r.resume(); return; }
      r.pipe(res);
    });
    p.on('error', (e) => {
      const a = { ts: new Date().toISOString(), url: req.url, status: 502, error: e.code || null, message: String(e.message || e) };
      access.push(a); addEvent('proxyError', a);
      try { res.writeHead(502); res.end(String(e)); } catch (_) {}
    });
    if (req.method === 'GET' || req.method === 'HEAD') p.end(); else req.pipe(p);
  });
  await new Promise((res, rej) => { proxy.once('error', rej); proxy.listen(0, '127.0.0.1', res); });
  const origin = `http://127.0.0.1:${proxy.address().port}`;
  const appBody = await (await fetch(origin + '/app.js')).arrayBuffer();
  result.served = { appSha256: sha256(Buffer.from(appBody)), appBytes: appBody.byteLength, origin, upstreamPort: upPort };
  result.checks.servedFrozenApp = result.served.appSha256 === EXPECT_APP_SHA;

  // brand-new Chrome profile + disk cache + cache disabled via CDP
  const profile = path.join(OUT, 'profile'), cacheDir = path.join(OUT, 'cache');
  fs.mkdirSync(profile, { recursive: true }); fs.mkdirSync(cacheDir, { recursive: true });
  chrome = spawn(CHROME, ['--headless=new', '--autoplay-policy=no-user-gesture-required', '--disable-gpu', '--hide-scrollbars', '--mute-audio', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-default-apps', '--disable-background-networking', '--disable-component-update', '--disable-sync', '--disable-breakpad', '--disable-crash-reporter', '--password-store=basic', '--use-mock-keychain', '--window-size=1920,1080', '--force-device-scale-factor=1', '--remote-debugging-port=0', '--user-data-dir=' + profile, '--disk-cache-dir=' + cacheDir, 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'], env: { ...process.env, TMP: path.join(OUT, 'tmp'), TMPDIR: path.join(OUT, 'tmp') } });
  result.pids = { upstream: upstream.pid, chrome: chrome.pid, driver: process.pid };
  const dev = await waitFor(() => { const f = path.join(profile, 'DevToolsActivePort'); if (!fs.existsSync(f)) return null; const l = fs.readFileSync(f, 'utf8').trim().split(/\r?\n/); return l.length >= 2 ? { port: +l[0], path: l[1] } : null; }, 30000, 'DevToolsActivePort');
  ws = new WebSocket('ws://127.0.0.1:' + dev.port + dev.path);
  await new Promise((res, rej) => { ws.addEventListener('open', res, { once: true }); ws.addEventListener('error', rej, { once: true }); });
  ws.addEventListener('message', (ev) => {
    const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString());
    if (m.id) { const p = pending.get(m.id); if (!p) return; pending.delete(m.id); m.error ? p.rej(new Error(p.method + ': ' + m.error.message)) : p.res(m.result); return; }
    if (m.method === 'Runtime.exceptionThrown') addEvent('exception', { text: String(m.params.exceptionDetails?.exception?.description || m.params.exceptionDetails?.text || '').slice(0, 500) });
    else if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') addEvent('consoleError', { text: (m.params.args || []).map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 500) });
    else if (m.method === 'Log.entryAdded') addEvent('logEntry', { level: m.params.entry.level, text: (m.params.entry.text || '').slice(0, 250), url: m.params.entry.url || '' });
    else if (m.method === 'Network.loadingFailed') addEvent('networkFailure', { errorText: m.params.errorText, type: m.params.type, canceled: !!m.params.canceled });
  });
  ws.addEventListener('close', () => { for (const [id, p] of pending) { pending.delete(id); try { p.rej(new Error('ws closed waiting ' + p.method)); } catch (_) {} } });
  const { targetId } = await cdp('Target.createTarget', { url: 'about:blank' }, 15000);
  sessionId = (await cdp('Target.attachToTarget', { targetId, flatten: true }, 15000)).sessionId;
  for (const d of ['Runtime', 'Page', 'Network', 'Log']) await cdp(d + '.enable', {}, 15000);
  await cdp('Network.setCacheDisabled', { cacheDisabled: true }, 15000);
  await cdp('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false }, 15000);
  await cdp('Page.bringToFront', {}, 15000);
  const tNav = Date.now();
  await cdp('Page.navigate', { url: origin + '/' }, 30000);
  await waitFor(async () => { try { const s = await js('window.__GAME_UI__ && window.__GAME_UI__.api && window.__GAME_UI__.api.getState ? window.__GAME_UI__.api.getState() : null', true, 15000); return s && s.ready ? s : null; } catch (_) { return null; } }, 90000, 'page ready');
  await sleep(700); await js('window.__GAME_UI__.api.waitAssets(20000)', true, 25000); await sleep(500);
  const initial = JSON.parse(await js(`(() => { const s = window.__GAME_UI__.api.getState(); return JSON.stringify({frame:s.frame,frameCount:s.frameCount,rows:s.rows,renders:s.renders,preset:s.preset,debug:s.debug,apFailedImgs:s.apFailedImgs,apLoadedImgs:s.apLoadedImgs,apFailedMeta:s.apFailedMeta,apLoadedMeta:s.apLoadedMeta,loadMs:s.loadMs,errors:s.errors}); })()`));
  result.initial = initial; result.readyMs = Date.now() - tNav;
  log(`READY ${JSON.stringify(initial)} readyMs=${result.readyMs}`);

  const exprSeek = `(async () => { const api = window.__GAME_UI__.api, ST = window.__GAME_UI__.state; const t0 = performance.now(); let err = null; try { await api.seekFrame(${FRAME}); } catch (e) { err = String(e && e.message || e); } const seekMs = performance.now() - t0; let asErr = null; try { await api.waitAssets(20000); } catch (e) { asErr = String(e && e.message || e); } return JSON.stringify({ frame: ST.frame, dataFrame: ST.dataFrame, rows: ST.rows ? ST.rows.length : -1, renders: ST.renders, seekMs: Math.round(seekMs * 10) / 10, err, asErr, apFailedImgs: ST.apFailedImgs, apLoadedImgs: ST.apLoadedImgs, apFailedMeta: ST.apFailedMeta, apLoadedMeta: ST.apLoadedMeta }); })()`;
  const exprProbe = `(() => { const ST = window.__GAME_UI__.state; const e = ST.apImgs.get(${JSON.stringify(TARGET)}); return JSON.stringify({ frame: ST.frame, renders: ST.renders, apFailedImgs: ST.apFailedImgs, apLoadedImgs: ST.apLoadedImgs, apFailedMeta: ST.apFailedMeta, apLoadedMeta: ST.apLoadedMeta, apInflight: ST.apInflight || 0, apImgsCount: ST.apImgs.size, targetKeyPresent: !!e, target: e ? { hasImg: !!e.img, done: !!e.done, err: !!e.err, loading: !!e.loading, queued: !!e.queued, naturalWidth: e.img ? e.img.naturalWidth : 0, naturalHeight: e.img ? e.img.naturalHeight : 0, complete: e.img ? e.img.complete : null, src: e.img ? e.img.src : null } : null }); })()`;
  const seek = JSON.parse(await js(exprSeek, true, 60000)); result.seek = seek; log(`SEEK ${JSON.stringify(seek)}`);
  const polls = []; let probe = null, loaded = false;
  for (let k = 0; k < 32; k++) {
    probe = JSON.parse(await js(exprProbe, true, 15000)); polls.push({ tMs: Date.now() - tNav, ...probe });
    if (probe.target && probe.target.hasImg && probe.target.naturalWidth > 0) { loaded = true; break; }
    if (probe.target && probe.target.err) break;
    await sleep(250);
  }
  await sleep(600);
  const finalProbe = JSON.parse(await js(exprProbe, true, 15000));
  result.polls = polls; result.final = finalProbe;
  try { const shot = await cdp('Page.captureScreenshot', { format: 'png' }, 20000); fs.writeFileSync(path.join(OUT, `frame-${FRAME}.png`), Buffer.from(shot.data, 'base64')); result.screenshot = `frame-${FRAME}.png`; } catch (e) { addEvent('screenshotError', { message: String(e.message || e) }); }
  await sleep(300);
  const targetAccess = access.filter((a) => a.url && a.url.split('?')[0] === TARGET);
  const proxyErrors = access.filter((a) => a.status === 502 || a.error);
  const logErrors = events.filter((e) => e.type === 'logEntry' && e.level === 'error');
  result.accessTarget = targetAccess;
  result.proxyErrors = proxyErrors;
  result.events = events;
  result.checks.targetHttp200 = targetAccess.some((a) => a.status === 200);
  result.checks.cacheHasDecodedImage = !!(finalProbe.target && finalProbe.target.hasImg && finalProbe.target.naturalWidth > 0);
  result.checks.noFailedImgs = finalProbe.apFailedImgs === 0;
  result.checks.noProxyErrors = proxyErrors.length === 0;
  result.checks.seekFrameReached = finalProbe.frame === FRAME && seek.frame === FRAME && seek.err === null;
  result.checks.servedFrozenApp = result.checks.servedFrozenApp === true;
  result.ok = Object.values(result.checks).every(Boolean);
  result.finishedAt = new Date().toISOString();
  result.durationMs = Date.parse(result.finishedAt) - Date.parse(startedAt);
  // For reporting: baseline 404 for incas.png is not an asset used by this verification; still list it verbatim.
  result.logErrors = logErrors;
  writeJson('result.json', result);
  fs.writeFileSync(path.join(OUT, 'access-all.json'), JSON.stringify(access, null, 2) + '\n');
  log(`RESULT ok=${result.ok} checks=${JSON.stringify(result.checks)} final=${JSON.stringify(finalProbe)} targetAccess=${JSON.stringify(targetAccess)} logErrors=${logErrors.length}`);
}
main().catch((e) => { result.error = String(e?.stack || e); try { log('ERROR ' + result.error); } catch (_) {} try { writeJson('result.json', result); } catch (_) {} process.exitCode = 1; }).finally(async () => {
  try { if (ws) ws.close(); } catch (_) {}
  for (const [name, p] of [['chrome', chrome], ['upstream', upstream]]) { try { if (p && p.exitCode === null) { p.kill('SIGTERM'); await sleep(500); if (p.exitCode === null && p.pid) { try { process.kill(p.pid, 'SIGKILL'); } catch (_) {} } } } catch (_) {} }
  try { if (proxy) proxy.close(); } catch (_) {}
  try { fs.writeFileSync(path.join(OUT, 'access-all.json'), JSON.stringify(access, null, 2) + '\n'); } catch (_) {}
  try { fs.writeFileSync(path.join(OUT, 'run.log'), fs.readFileSync(path.join(OUT, 'run.log'), 'utf8') + `${new Date().toISOString()} END ok=${result.ok} error=${result.error || ''}\n`); } catch (_) {}
  await sleep(300); process.exit(process.exitCode || (result.ok ? 0 : 1));
});
