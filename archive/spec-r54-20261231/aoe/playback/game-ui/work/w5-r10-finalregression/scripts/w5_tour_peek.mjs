#!/usr/bin/env node
// Read-only peek at the resumable W5 current full tour.
// Adapted from work/w5-regression-2026-12-22/scripts/w5_tour_peek.mjs.
// Reads results/live-state.json (written every 5-15 s by the Node driver) and, when the active segment's
// headless Chrome is alive, also reads window.__w5tour in-page state through its DevTools port.
// No side effects on the page/tour. Usage:
//   node scripts/w5_tour_peek.mjs [--watch] [--wait-done <ms>] [--profile <dir>]
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(SCRIPT_DIR, '..');
const RESULTS = path.join(WORK, 'results');
const argv = process.argv.slice(2);
const flag = (name) => argv.includes(name);
const opt = (name, def) => { const i = argv.indexOf('--' + name); return i >= 0 && argv[i + 1] ? argv[i + 1] : def; };
const watch = flag('--watch');
const waitDoneMs = Number(opt('--wait-done', '0'));
let profile = opt('--profile', '');
if (!profile) { try { profile = JSON.parse(fs.readFileSync(path.join(RESULTS, 'active-session.json'), 'utf8')).profile || ''; } catch (_) {} }

function readLive() {
  try { return JSON.parse(fs.readFileSync(path.join(RESULTS, 'live-state.json'), 'utf8')); } catch (e) { return { noLiveState: true, error: e.message }; }
}
async function readPage() {
  if (!profile) return { page: 'no-active-profile' };
  try {
    const devFile = path.join(profile, 'DevToolsActivePort');
    const [port, wsPath] = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/);
    const list = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
    const target = list.find((t) => t.type === 'page' && /^http:\/\/127\.0\.0\.1:/.test(t.url));
    if (!target) return { page: 'no-page-target' };
    const ws = new WebSocket(target.webSocketDebuggerUrl);
    await new Promise((res, rej) => { ws.addEventListener('open', res, { once: true }); ws.addEventListener('error', rej, { once: true }); });
    let nextId = 1; const pending = new Map();
    ws.addEventListener('message', (ev) => { const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString()); if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); } });
    const ev = (expression) => new Promise((res, rej) => { const id = nextId++; pending.set(id, (m) => m.error ? rej(new Error(JSON.stringify(m.error))) : res(m.result.result?.value)); ws.send(JSON.stringify({ id, method: 'Runtime.evaluate', params: { expression, returnByValue: true, awaitPromise: true } })); });
    let out;
    try {
      out = await ev(`JSON.stringify((() => { const T = window.__w5tour; if (!T) return { noTour: true }; const ST = window.__GAME_UI__ ? window.__GAME_UI__.state : null; return { i: T.i, last: T.last, done: T.done, n: T.n, elapsedMs: Math.round(performance.now() - T.start), raf: T.raf, renders: ST ? ST.renders : null, frame: ST ? ST.frame : null, dataFrame: ST ? ST.dataFrame : null, bad: window.__GAME_UI__ && ST ? undefined : undefined, wErrTotal: T.wErrTotal, rejTotal: T.rejTotal, maxMs: T.maxMs, maxFrame: T.maxFrame, heapMB: performance.memory ? Math.round(performance.memory.usedJSHeapSize / 1048576) : null, loopEnd: T.loopEnd }; })())`);
    } finally { try { ws.close(); } catch (_) {} }
    return { page: JSON.parse(out) };
  } catch (e) { return { page: 'unavailable', error: e.message }; }
}
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const t0 = Date.now();
for (;;) {
  const live = readLive();
  const page = await readPage();
  console.log(new Date().toISOString(), JSON.stringify({ live, page }));
  if (live.done) break;
  if (!watch && !waitDoneMs) break;
  if (waitDoneMs && Date.now() - t0 > waitDoneMs) break;
  await sleep(15000);
}
