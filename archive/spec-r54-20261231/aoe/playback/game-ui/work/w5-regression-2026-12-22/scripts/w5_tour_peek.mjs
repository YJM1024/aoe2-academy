#!/usr/bin/env node
// Read-only peek at the in-page traversal state of a still-running w5_full_tour Chrome.
// The traversal loop runs inside the page; this script only reads window.__w5tour (no side effects).
// Usage: node scripts/w5_tour_peek.mjs [--watch] [--profile <dir>] [--wait-done <ms>]
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const OUTDIR = path.resolve(SCRIPT_DIR, '..');
const argv = process.argv.slice(2);
const flag = (name) => argv.includes(name);
const opt = (name, def) => { const i = argv.indexOf(name); return i >= 0 && argv[i + 1] ? argv[i + 1] : def; };
const watch = flag('--watch');
const waitDoneMs = Number(opt('--wait-done', '0'));
let profile = opt('--profile', '');
if (!profile) {
  const tour = path.join(OUTDIR, 'tmp', 'tour');
  const dirs = fs.readdirSync(tour).filter((d) => d.startsWith('profile-')).sort();
  profile = path.join(tour, dirs[dirs.length - 1]);
}
const devFile = path.join(profile, 'DevToolsActivePort');
const [port, wsPath] = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/);
const list = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
const target = list.find((t) => t.type === 'page' && /^http:\/\/127\.0\.0\.1:/.test(t.url));
if (!target) { console.error('no page target', list.map((t) => [t.type, t.url])); process.exit(2); }
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise((res, rej) => { ws.addEventListener('open', res, { once: true }); ws.addEventListener('error', rej, { once: true }); });
let nextId = 1; const pending = new Map();
ws.addEventListener('message', (ev) => { const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString()); if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); } });
const ev = (expression) => new Promise((res, rej) => { const id = nextId++; pending.set(id, (m) => m.error ? rej(new Error(JSON.stringify(m.error))) : res(m.result.result?.value)); ws.send(JSON.stringify({ id, method: 'Runtime.evaluate', params: { expression, returnByValue: true, awaitPromise: true } })); });
const stateExpr = `JSON.stringify((() => { const T = window.__w5tour; if (!T) return { noTour: true }; const ST = window.__GAME_UI__.state; return { i: T.i, done: T.done, stop: T.stop, elapsed: Math.round(performance.now() - T.start), raf: T.raf, renders: ST.renders, bad: T.bad.length, maxMs: T.maxMs, maxFrame: T.maxFrame, heapMB: performance.memory ? Math.round(performance.memory.usedJSHeapSize / 1048576) : null, n: T.n, msLen: T.ms.length }; })())`;
const t0 = Date.now();
for (;;) {
  const s = await ev(stateExpr);
  console.log(new Date().toISOString(), s);
  if (s.noTour) break;
  const st = JSON.parse(s);
  if (st.done) break;
  if (!watch && !waitDoneMs) break;
  if (waitDoneMs && Date.now() - t0 > waitDoneMs) break;
  await new Promise((r) => setTimeout(r, 15000));
}
ws.close();
