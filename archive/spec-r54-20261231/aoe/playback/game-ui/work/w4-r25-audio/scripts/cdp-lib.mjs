// Minimal Chrome DevTools Protocol client over Node's built-in WebSocket (Node >= 22). No npm deps.
// Used only by the W4-R18 isolated candidate probes (work/w4-r18-realtime). Never talks to production :54420.
import fs from 'node:fs';
import path from 'node:path';

export const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

export class CDP {
  constructor(wsUrl) { this.wsUrl = wsUrl; this.nextId = 1; this.pending = new Map(); this.handlers = new Map(); this.closed = false; }
  async open() {
    this.ws = new WebSocket(this.wsUrl);
    await new Promise((res, rej) => {
      const t = setTimeout(() => rej(new Error('ws open timeout')), 15000);
      this.ws.addEventListener('open', () => { clearTimeout(t); res(); }, { once: true });
      this.ws.addEventListener('error', (e) => { clearTimeout(t); rej(new Error('ws error ' + (e && e.message || e))); }, { once: true });
    });
    this.ws.addEventListener('message', (ev) => {
      let m; try { m = JSON.parse(ev.data); } catch (_) { return; }
      if (m.id && this.pending.has(m.id)) {
        const p = this.pending.get(m.id); this.pending.delete(m.id); clearTimeout(p.timer);
        if (m.error) p.rej(new Error(m.error.message || JSON.stringify(m.error))); else p.res(m.result);
        return;
      }
      if (m.method) { const hs = this.handlers.get(m.method); if (hs) for (const h of hs) { try { h(m.params, m.sessionId); } catch (e) { console.error('handler error', e); } } }
    });
    this.ws.addEventListener('close', () => { this.closed = true; for (const p of this.pending.values()) { clearTimeout(p.timer); p.rej(new Error('ws closed')); } this.pending.clear(); });
    return this;
  }
  on(method, fn) { if (!this.handlers.has(method)) this.handlers.set(method, []); this.handlers.get(method).push(fn); return () => { const a = this.handlers.get(method) || []; const i = a.indexOf(fn); if (i >= 0) a.splice(i, 1); }; }
  send(method, params = {}, timeoutMs = 60000) {
    if (this.closed) return Promise.reject(new Error('ws closed'));
    const id = this.nextId++;
    return new Promise((res, rej) => {
      const timer = setTimeout(() => { this.pending.delete(id); rej(new Error('CDP timeout ' + method)); }, timeoutMs);
      this.pending.set(id, { res, rej, timer });
      try { this.ws.send(JSON.stringify({ id, method, params })); } catch (e) { this.pending.delete(id); clearTimeout(timer); rej(e); }
    });
  }
  async eval(expression, { awaitPromise = true, returnByValue = true, timeoutMs = 60000 } = {}) {
    const r = await this.send('Runtime.evaluate', { expression, awaitPromise, returnByValue, userGesture: false }, timeoutMs);
    if (r.exceptionDetails) {
      const d = r.exceptionDetails;
      throw new Error('page eval threw: ' + (d.exception && (d.exception.description || d.exception.value) || d.text) + ' :: ' + expression.slice(0, 160));
    }
    return r.result ? r.result.value : undefined;
  }
  close() { try { this.ws.close(); } catch (_) {} }
}

async function httpJson(url, method = 'GET') {
  const res = await fetch(url, { method });
  const txt = await res.text();
  try { return JSON.parse(txt); } catch (_) { return txt; }
}

// Attach to the visible page target of the isolated Chrome (default CDP port 9333, never production).
export async function attachPage({ port = 9333, label = 'page', fresh = false, evidenceDir = null } = {}) {
  const base = `http://127.0.0.1:${port}`;
  let targets = await httpJson(base + '/json/list');
  let t = targets.find((x) => x.type === 'page');
  if (!t) throw new Error('no page target on CDP ' + port);
  if (fresh) {
    // open a new tab for this run (the previous one stays for inspection) and close it at the end via /json/close/<id>
    const n = await httpJson(base + '/json/new?about:blank', 'PUT');
    if (n && n.id) t = n;
  }
  const cdp = await new CDP(t.webSocketDebuggerUrl).open();
  cdp.targetId = t.id; cdp.base = base; cdp.port = port; cdp.label = label;
  return cdp;
}

// Install console/exception/network collectors on a page CDP connection.
export function installCollectors(cdp) {
  const col = { console: [], exceptions: [], logEntries: [], failedRequests: [], requests: [] };
  cdp.on('Runtime.consoleAPICalled', (p) => {
    const txt = (p.args || []).map((a) => a.value !== undefined ? (typeof a.value === 'string' ? a.value : JSON.stringify(a.value)) : (a.description || a.type || '')).join(' ').slice(0, 1200);
    col.console.push({ type: p.type, text: txt, t: Date.now() });
    if (col.console.length > 500) col.console.splice(0, col.console.length - 500);
  });
  cdp.on('Runtime.exceptionThrown', (p) => {
    const d = p.exceptionDetails || {};
    col.exceptions.push({ text: String(d.text || '').slice(0, 500), desc: String((d.exception && (d.exception.description || d.exception.value)) || '').slice(0, 1500), url: d.url || null, line: d.lineNumber, t: Date.now() });
  });
  cdp.on('Log.entryAdded', (p) => {
    const e = p.entry || {};
    col.logEntries.push({ level: e.level, source: e.source, text: String(e.text || '').slice(0, 800), url: (e.url || '').slice(0, 200), t: Date.now() });
    if (col.logEntries.length > 500) col.logEntries.splice(0, col.logEntries.length - 500);
  });
  cdp.on('Network.responseReceived', (p) => {
    const r = p.response || {};
    if (r.status >= 400) col.failedRequests.push({ url: String(r.url).slice(0, 220), status: r.status, mime: r.mimeType });
    if (col.requests.length < 4000) col.requests.push({ url: String(r.url).slice(0, 220), status: r.status, mime: r.mimeType });
  });
  cdp.on('Network.loadingFailed', (p) => { col.failedRequests.push({ url: 'loadingFailed', errorText: String(p.errorText || '').slice(0, 120), type: p.type }); });
  return col;
}

export async function openPage(cdp, url, { readyExpr = null, readyTimeoutMs = 90000, pollMs = 250 } = {}) {
  await cdp.send('Page.enable');
  await cdp.send('Runtime.enable');
  await cdp.send('Log.enable');
  await cdp.send('Network.enable');
  await cdp.send('Page.navigate', { url });
  if (!readyExpr) return;
  const t0 = Date.now();
  let last = null;
  for (;;) {
    try { const ok = await cdp.eval('(() => { try { return !!(' + readyExpr + '); } catch (e) { return false; } })()', { awaitPromise: false }); if (ok) return Date.now() - t0; } catch (e) { last = e; }
    if (Date.now() - t0 > readyTimeoutMs) throw new Error('ready timeout after ' + readyTimeoutMs + 'ms; last=' + (last && last.message));
    await sleep(pollMs);
  }
}

// Trusted mouse click at the center of an element (real pointerdown/mouseup -> user activation -> AudioContext.resume()).
export async function clickElement(cdp, selector) {
  const r = await cdp.eval(`(() => { const el = document.querySelector(${JSON.stringify(selector)}); if (!el) return null; const b = el.getBoundingClientRect(); return { x: b.x + b.width / 2, y: b.y + b.height / 2, w: b.width, h: b.height, visible: b.width > 0 && b.height > 0 && el.offsetParent !== null }; })()`, { awaitPromise: false });
  if (!r || !r.visible) throw new Error('element not clickable: ' + selector + ' ' + JSON.stringify(r));
  await cdp.send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: r.x, y: r.y, button: 'none', buttons: 0 });
  await sleep(30);
  await cdp.send('Input.dispatchMouseEvent', { type: 'mousePressed', x: r.x, y: r.y, button: 'left', buttons: 1, clickCount: 1 });
  await sleep(40);
  await cdp.send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: r.x, y: r.y, button: 'left', buttons: 0, clickCount: 1 });
  return r;
}

export async function pressKey(cdp, key, code, keyCode) {
  await cdp.send('Input.dispatchKeyEvent', { type: 'keyDown', key, code, windowsVirtualKeyCode: keyCode, nativeVirtualKeyCode: keyCode });
  await sleep(30);
  await cdp.send('Input.dispatchKeyEvent', { type: 'keyUp', key, code, windowsVirtualKeyCode: keyCode, nativeVirtualKeyCode: keyCode });
}

export function saveEvidence(workDir, name, data) {
  const dir = path.join(workDir, 'evidence');
  fs.mkdirSync(dir, { recursive: true });
  const f = path.join(dir, name);
  fs.writeFileSync(f, JSON.stringify(data, null, 1) + '\n');
  return f;
}
