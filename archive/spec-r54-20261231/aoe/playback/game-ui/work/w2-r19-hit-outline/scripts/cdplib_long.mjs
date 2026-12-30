// Minimal CDP-over-pipe harness for the live 54420 UI (headless Chrome, proxy env stripped, fresh profile).
import { spawn } from 'node:child_process'; import fs from 'node:fs';
const CH = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
export async function launchLive(url = 'http://127.0.0.1:54420/?stats=1') {
  const env = { ...process.env }; for (const k of Object.keys(env)) if (/proxy/i.test(k)) delete env[k];
  env.NO_PROXY = '*'; env.no_proxy = '*';
  const prof = new URL('../tmp-chrome/cal-prof-' + Date.now(), import.meta.url).pathname; fs.mkdirSync(new URL('../tmp-chrome/', import.meta.url), { recursive: true });
  const chrome = spawn(CH, ['--headless=new', '--no-proxy-server', '--disable-gpu', '--no-first-run', '--remote-debugging-pipe', '--user-data-dir=' + prof, '--window-size=1920,1080', 'about:blank'], { stdio: ['ignore', 'ignore', 'ignore', 'pipe', 'pipe'], env });
  const wpipe = chrome.stdio[3], rpipe = chrome.stdio[4];
  let nid = 0; const pending = new Map(); let buf = ''; const consoleMsgs = [], exceptions = [], logEntries = [];
  rpipe.on('data', d => { buf += d.toString('utf8'); let i; while ((i = buf.indexOf('\0')) >= 0) { let msg; try { msg = JSON.parse(buf.slice(0, i)); } catch (e) { buf = buf.slice(i + 1); continue; } buf = buf.slice(i + 1);
    const p = msg.params || {};
    if (msg.method === 'Runtime.consoleAPICalled') consoleMsgs.push({ type: p.type, text: p.args.map(a => a.value != null ? String(a.value) : (a.description || '')).join(' ').slice(0, 500) });
    if (msg.method === 'Runtime.exceptionThrown') exceptions.push((p.exceptionDetails.exception && p.exceptionDetails.exception.description) || p.exceptionDetails.text);
    if (msg.method === 'Log.entryAdded') logEntries.push({ level: p.entry.level, text: (p.entry.text || '').slice(0, 200), url: p.entry.url || '' });
    if (msg.id && pending.has(msg.id)) { const { res, rej } = pending.get(msg.id); pending.delete(msg.id); msg.error ? rej(new Error(JSON.stringify(msg.error))) : res(msg.result); } } });
  const send = (method, params = {}, sessionId) => new Promise((res, rej) => { const id = ++nid; pending.set(id, { res, rej }); const o = { id, method, params }; if (sessionId) o.sessionId = sessionId; wpipe.write(JSON.stringify(o) + '\0'); setTimeout(() => { if (pending.has(id)) { pending.delete(id); rej(new Error('cdp timeout ' + method)); } }, 180000); });
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true });
  const S = (m, p) => send(m, p, sessionId);
  await S('Page.enable'); await S('Network.enable'); await S('Network.setCacheDisabled', { cacheDisabled: true }); await S('Runtime.enable'); await S('Log.enable');
  await S('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  const ev = async (expression, awaitPromise = false) => { const r = await S('Runtime.evaluate', { expression, returnByValue: true, awaitPromise }); if (r.exceptionDetails) throw new Error('eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text)); return r.result.value; };
  const shot = async (file) => { const s = await S('Page.captureScreenshot', { format: 'png' }); const b = Buffer.from(s.data, 'base64'); if (file) fs.writeFileSync(file, b); return b; };
  await S('Page.navigate', { url });
  let ready = false; const t0 = Date.now();
  while (Date.now() - t0 < 120000) { await sleep(500); try { ready = await ev('!!(window.__GAME_UI__ && window.__GAME_UI__.state.ready === true)'); } catch (e) { ready = false; } if (ready) break; }
  if (!ready) { const st = await ev('JSON.stringify({booting:window.__GAME_UI__&&window.__GAME_UI__.state.booting,err:window.__GAME_UI__&&window.__GAME_UI__.state.error||null,step:document.getElementById("load-step")?.textContent})'); chrome.kill(); throw new Error('boot not ready: ' + st); }
  // stats overlay auto-open at ?stats=1; wait for it + fonts
  const t1 = Date.now(); let st = null;
  while (Date.now() - t1 < 1200) { await sleep(400); st = JSON.parse(await ev('JSON.stringify({open:window.__GAME_UI__.state.statsOpen,tab:window.__GAME_UI__.state.statsTab,loaded:window.__GAME_UI__.state.statsLoaded})')); if (st.open && st.loaded) break; }
  await ev('(async()=>{ if(window.__uiFontsReady) { try { await window.__uiFontsReady; } catch(e){} } return 1; })()', true);
  await sleep(500);
  return { S, ev, shot, sleep, consoleMsgs, exceptions, logEntries, close: async () => { try { await send('Browser.close'); } catch (e) {} chrome.kill(); }, stats: st, bootMs: Date.now() - t0 };
}
