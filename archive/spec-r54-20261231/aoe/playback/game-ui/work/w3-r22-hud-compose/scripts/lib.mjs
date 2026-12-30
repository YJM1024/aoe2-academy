// W3-R22-HUD-COMPOSE: independent headless-only CDP-over-pipe harness (no desktop, no visible window).
// Adapted from R19 cdplib_slow.mjs; all profiles/shots live under this work dir only.
// NOTE: this machine's loopback throughput is ~100-130 KB/s (measured even on a trivial Node server),
// so `launchChrome({intercept:true})` serves static files straight from disk via CDP Fetch.fulfillRequest
// (read-only; same mapping as the isolated server copy) and forwards only /api/* to the real server.
import { spawn } from 'node:child_process'; import fs from 'node:fs'; import fsp from 'node:fs/promises'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const WORK = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const ROOT = '/Users/yangjunmin/dsh-workspaces/aoe';
const COPY = WORK + '/copy', PUB = COPY + '/public', DATA = COPY + '/data';
export const CH = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'application/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.wav': 'audio/wav', '.mp3': 'audio/mpeg', '.woff2': 'font/woff2', '.woff': 'font/woff', '.ttf': 'font/ttf', '.bin': 'application/octet-stream', '.ico': 'image/x-icon', '.gif': 'image/gif', '.txt': 'text/plain; charset=utf-8' };
export function mapPath(p) {
  if (p === '/' || p === '/index.html') return PUB + '/index.html';
  if (['/app.js', '/app.css', '/hud.css', '/ui-fonts.js', '/audio-engine.js', '/audio-test.html'].includes(p)) return PUB + p;
  const rules = [['/data/', DATA + '/'], ['/ui-afri/', DATA + '/ui-afri/'], ['/ui/', ROOT + '/playback/ui/extracted/materials/'], ['/assetpack/', ROOT + '/playback/assetpack/'], ['/assetpack-lite/', ROOT + '/playback/assetpack-lite/'], ['/renderpack/', ROOT + '/playback/renderpack/'], ['/stats-assets/', ROOT + '/playback/ui-review/stats-assets/'], ['/end-assets/', ROOT + '/playback/ui-review/end-assets/'], ['/sprites/', ROOT + '/playback/web/'], ['/ref/', ROOT + '/playback/reference/game/'], ['/assets/', ROOT + '/playback/assets/extracted/'], ['/uifonts/', ROOT + '/playback/ui/extracted/fonts/'], ['/audio-web/', ROOT + '/playback/audio/round2/web/']];
  for (const [pre, base] of rules) if (p.startsWith(pre)) { const rel = p.slice(pre.length); if (!rel || rel.split('/').includes('..')) return null; return base + rel; }
  return undefined; // not a static path -> network (api etc.)
}
export async function launchChrome({ intercept = true } = {}) {
  const env = { ...process.env }; for (const k of Object.keys(env)) if (/proxy/i.test(k)) delete env[k];
  env.NO_PROXY = '*'; env.no_proxy = '*';
  fs.mkdirSync(WORK + '/tmp-chrome', { recursive: true });
  const prof = WORK + '/tmp-chrome/prof-' + Date.now() + '-' + Math.floor(Math.random() * 1e5);
  const chrome = spawn(CH, ['--headless=new', '--no-proxy-server', '--disable-gpu', '--no-first-run', '--disable-extensions', '--disable-background-networking', '--mute-audio', '--remote-debugging-pipe', '--user-data-dir=' + prof, '--window-size=1920,1080', 'about:blank'], { stdio: ['ignore', 'ignore', 'ignore', 'pipe', 'pipe'], env });
  const wpipe = chrome.stdio[3], rpipe = chrome.stdio[4];
  let nid = 0; const pending = new Map(); let buf = '';
  const consoleMsgs = [], exceptions = [], logEntries = [];
  let sessionId = null; let pausedHandler = null; const net = { fulfilled: 0, forwarded: 0, missing: [], bytesServed: 0 };
  const send = (method, params = {}, sid) => new Promise((res, rej) => { const id = ++nid; pending.set(id, { res, rej }); const o = { id, method, params }; if (sid) o.sessionId = sid; wpipe.write(JSON.stringify(o) + '\0'); setTimeout(() => { if (pending.has(id)) { pending.delete(id); rej(new Error('cdp timeout ' + method)); } }, 180000); });
  rpipe.on('data', d => { buf += d.toString('utf8'); let i; while ((i = buf.indexOf('\0')) >= 0) { let msg; try { msg = JSON.parse(buf.slice(0, i)); } catch (e) { buf = buf.slice(i + 1); continue; } buf = buf.slice(i + 1);
    const p = msg.params || {};
    if (msg.method === 'Runtime.consoleAPICalled') consoleMsgs.push({ type: p.type, text: p.args.map(a => a.value != null ? String(a.value) : (a.description || '')).join(' ').slice(0, 500) });
    if (msg.method === 'Runtime.exceptionThrown') exceptions.push((p.exceptionDetails.exception && p.exceptionDetails.exception.description) || p.exceptionDetails.text);
    if (msg.method === 'Log.entryAdded') logEntries.push({ level: p.entry.level, text: (p.entry.text || '').slice(0, 200), url: p.entry.url || '' });
    if (msg.method === 'Fetch.requestPaused' && pausedHandler) { pausedHandler(p).catch(e => { console.error('paused handler error', e); }); }
    if (msg.id && pending.has(msg.id)) { const { res, rej } = pending.get(msg.id); pending.delete(msg.id); msg.error ? rej(new Error(JSON.stringify(msg.error))) : res(msg.result); } } });
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
  ({ sessionId } = await send('Target.attachToTarget', { targetId, flatten: true }));
  const S = (m, p) => send(m, p, sessionId);
  await S('Page.enable'); await S('Network.enable'); await S('Runtime.enable'); await S('Log.enable');
  await S('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  if (intercept) {
    pausedHandler = async (p) => {
      const requestId = p.requestId; const u = p.request.url;
      try {
        if (p.responseStatusCode !== undefined) { await S('Fetch.continueResponse', { requestId }); return; }
        if (p.request.method !== 'GET') { await S('Fetch.continueRequest', { requestId }); return; }
        const url = new URL(u);
        if (url.protocol !== 'http:' && url.protocol !== 'https:') { await S('Fetch.continueRequest', { requestId }); return; }
        const target = mapPath(decodeURIComponent(url.pathname));
        if (target === undefined) { net.forwarded++; await S('Fetch.continueRequest', { requestId }); return; }
        if (target === null) { await S('Fetch.fulfillRequest', { requestId, responseCode: 400, responseHeaders: [{ name: 'Content-Type', value: 'text/plain' }], body: Buffer.from('bad path').toString('base64') }); return; }
        let body; try { body = await fsp.readFile(target); } catch (e) { net.missing.push(url.pathname); await S('Fetch.fulfillRequest', { requestId, responseCode: 404, responseHeaders: [{ name: 'Content-Type', value: 'text/plain' }], body: Buffer.from('not found').toString('base64') }); return; }
        net.fulfilled++; net.bytesServed += body.length;
        const ct = MIME[path.extname(target).toLowerCase()] || 'application/octet-stream';
        await S('Fetch.fulfillRequest', { requestId, responseCode: 200, responseHeaders: [{ name: 'Content-Type', value: ct }, { name: 'Cache-Control', value: 'no-cache' }, { name: 'X-Accelerator', value: 'w3-r22-cdp-disk' }], body: body.toString('base64') });
      } catch (e) { console.error('[intercept] ' + u + ' -> ' + (e && e.message)); try { await S('Fetch.continueRequest', { requestId }); } catch (e2) {} }
    };
    await S('Fetch.enable', { patterns: [{ urlPattern: '*', requestStage: 'Request' }] });
  }
  const ev = async (expression, awaitPromise = false) => { const r = await S('Runtime.evaluate', { expression, returnByValue: true, awaitPromise }); if (r.exceptionDetails) throw new Error('eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text)); return r.result.value; };
  const shot = async (file) => { const s = await S('Page.captureScreenshot', { format: 'png' }); const b = Buffer.from(s.data, 'base64'); if (file) fs.writeFileSync(file, b); return b; };
  const open = async (url, { timeoutMs = 300000 } = {}) => {
    await S('Page.navigate', { url });
    let ready = false; const t0 = Date.now();
    while (Date.now() - t0 < timeoutMs) { await sleep(500); try { ready = await ev('!!(window.__GAME_UI__ && window.__GAME_UI__.state && window.__GAME_UI__.state.ready === true)'); } catch (e) { ready = false; } if (ready) break; }
    if (!ready) { const st = await ev('JSON.stringify({booting:window.__GAME_UI__&&window.__GAME_UI__.state&&window.__GAME_UI__.state.booting,err:(window.__GAME_UI__&&window.__GAME_UI__.state&&window.__GAME_UI__.state.error)||null,step:document.getElementById("load-step")?.textContent})'); throw new Error('boot not ready: ' + st); }
    await ev('(async()=>{ try { await window.__GAME_UI__.api.waitAssets(30000); } catch(e){} if(window.__uiFontsReady) { try { await window.__uiFontsReady; } catch(e){} } return 1; })()', true);
    await sleep(600);
    return { bootMs: Date.now() - t0 };
  };
  return { S, ev, shot, sleep, open, net, consoleMsgs, exceptions, logEntries, close: async () => { try { await send('Browser.close'); } catch (e) {} chrome.kill(); } };
}
