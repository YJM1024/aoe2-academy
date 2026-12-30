#!/usr/bin/env node
// R51 full tour (adapted from R49; same protocol, new default 2ec6dd0a / 426255 B, R50 HP-window default on, new public/hp-window-drops.json).
// 2026-12-29 02:12 CST: Lead fixed server.mjs (route /hp-window-drops.json) -> a235339d / 20465 B; EXPECTED server.mjs updated to the fixed hash before the run.
// W5 R27 current-default full tour (adapted from R14/R26): 9487-frame sequential seek traversal on the DEFAULT path (no query) on the R26 promoted default 20d152b9. R29 workdir; frozen snapshot of production e7daf94b96599ceb69a05818d6578c7b2db6109090075c06da39d80da24236f0 / 282104 B for public/app.js + unchanged index.html/app.css/ui-fonts.js.
// adapted (2026-12-22) from work/w5-r12-fulltour/scripts/w5_full_tour_current.mjs; R14 HUD-NEXT-promoted FREEZE target c6b3250278ccae2afc9d4492c81f04f8142cb67ab3bf2a48915c4985aeac723b.
//
// What changed vs the R10 script:
//  - final frozen target hash/size = c6b3250278ccae2afc9d4492c81f04f8142cb67ab3bf2a48915c4985aeac723b / 250927 B (app.css 0bf0da72…/22176, index.html a89aaf07…/13338, ui-fonts unchanged)
//  - independent work dir work/w5-r14-hudnext; R10/R12 work/results are not touched.
//  - previous frozen target = R10 d5d68549ca59580c19d974b9986a59fb3c87234bb69a9edf014422e2ea9c4783 / 246941 B
//  - frozen snapshot of public/{app.js,index.html,app.css,ui-fonts.js}; an in-process proxy serves ONLY the
//    snapshot for those four paths and forwards every other path to a private, ephemeral-port game-ui server.
//    (same isolation approach as work/w5-r5-regression/scripts/bench-final.mjs)
//  - RESUMABLE: the Node driver performs one seek at a time over CDP and appends each frame record to
//    results/journal/frames.jsonl before requesting the next frame. A restart resumes at the first index
//    without a record (fresh page/browser/server). Per-segment metadata is in results/journal/segments.jsonl,
//    runtime events in results/journal/events.jsonl.
//  - progress is written to logs/tour-progress.log and results/live-state.json (poll while running).
//  - on completion the SAME metrics/checks as the old report are computed from all segments and written to
//    results/full-tour.json + results/full-tour-perframe.json.
//
// Usage:
//   node scripts/w5_full_tour_current.mjs            # run one segment; exits 0 complete+ok, 10 complete+check fail, 2 needs resume
//   node scripts/w5_full_tour_current.mjs --fresh    # archive existing journal/final files first, start from frame 0
//   node scripts/w5_full_tour_current.mjs --limit 5  # smoke: stop after 5 frames of this segment, no finalize
//
// Read-only w.r.t. production: never writes playback/game-ui/public, server.mjs, data, css; only ephemeral
// loopback server/proxy + own headless Chrome profile under work/w5-current-fulltour/tmp/tour.
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import http from 'node:http';
import crypto from 'node:crypto';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';

// The harness shell may export proxy env; this script only talks to its own loopback servers.
for (const k of ['http_proxy', 'HTTP_PROXY', 'https_proxy', 'HTTPS_PROXY', 'all_proxy', 'ALL_PROXY', 'NODE_USE_ENV_PROXY']) delete process.env[k];
process.env.NO_PROXY = process.env.no_proxy = '127.0.0.1,localhost';

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(SCRIPT_DIR, '..');
const GUI = '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui';
const SNAP = path.join(WORK, 'snapshot');
const RESULTS = path.join(WORK, 'results');
const JOURNAL = path.join(RESULTS, 'journal');
const LOGS = path.join(WORK, 'logs');
const TMP = path.join(WORK, 'tmp', 'tour');
const PROGRESS_LOG = path.join(LOGS, 'tour-progress.log');
const FRAMES_FILE = path.join(JOURNAL, 'frames.jsonl');
const SEGMENTS_FILE = path.join(JOURNAL, 'segments.jsonl');
const EVENTS_FILE = path.join(JOURNAL, 'events.jsonl');
const FINAL_STATE_FILE = path.join(RESULTS, 'final-endstate.json');
const LIVE_FILE = path.join(RESULTS, 'live-state.json');
const ACTIVE_FILE = path.join(RESULTS, 'active-session.json');
const CHROME = process.env.SMOKE_CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const EXPECT_APP_SHA = '2ec6dd0a45c6f46efce2738a34ef2a70442e316843b036cfb33942cfd224449d';
const EXPECT_APP_BYTES = 426255;
const EXPECTED = {
  'snapshot/app.js': { sha256: EXPECT_APP_SHA, bytes: EXPECT_APP_BYTES },
  'snapshot/index.html': { sha256: '68584084ddc37b849bf687b752cf121672d6ed5a2c32d94fc95c3258e9dd245a', bytes: 21839 },
  'snapshot/app.css': { sha256: '868f40f1c0d7f4b9e770a0aa8fe4a923e070c1b0158c9c5c3eeea0ac5b3074a3', bytes: 29308 },
  'snapshot/ui-fonts.js': { sha256: '10f6f4ed3a24eed1c3977e101ae305bb2d841464002f1587bb6a781646f13d2b', bytes: 14378 },
  'snapshot/colorlight.js': { sha256: '8a22c920201ddb16a71c67c3925e6025a656be2220b73965a6d4a8a3be126d81', bytes: 32653 },
  'snapshot/colorcompose.js': { sha256: '3f1904942b9e305ca88bd8b19da4e6f25f7a3803e6e65e5f0ffa61e8df15d856', bytes: 15618 },
  'snapshot/audio-music.js': { sha256: '7f28509e9866c3427ee658752ffba6deb4ccd62a8801061353c2fc3cf97309f8', bytes: 16073 },
  'server.mjs': { sha256: 'a235339dbf8238769d5f9a8995ba02bc92d978bcf4c210040185c0ddda6b0b8f', bytes: 20465 },
  'data/timeline.json': { sha256: '9e406e46fb9b16c9548ba16fd7fde79724335e7a70aaa715b33880c561999fed', bytes: 159704 },
};
const MANIFEST_FILE = path.join(RESULTS, 'snapshot-manifest.json');
const MANIFEST = JSON.parse(fs.readFileSync(MANIFEST_FILE, 'utf8'));
const EXPECTED_FRAMES = 9487;
const argv = process.argv.slice(2);
const flag = (name) => argv.includes('--' + name);
const opt = (name, def) => { const i = argv.indexOf('--' + name); return i >= 0 && i + 1 < argv.length ? argv[i + 1] : def; };
const FRESH = flag('fresh');
const LIMIT = Number(opt('limit', '0')) || 0;
const SNAP_MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.gif': 'image/gif', '.webp': 'image/webp', '.wav': 'audio/wav', '.ogg': 'audio/ogg', '.mp3': 'audio/mpeg', '.flac': 'audio/flac', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.ttf': 'font/ttf', '.ico': 'image/x-icon', '.webm': 'video/webm' };
// R51: namespaces that never belong to public/ and must always reach the upstream server, even though their
// names (e.g. /api/x.json, /data/timeline.json) could collide with a file name in the snapshot.
const UPSTREAM_ONLY_PREFIXES = ['/api/', '/data/', '/assetpack/', '/assetpack-lite/', '/renderpack/', '/stats-assets/', '/end-assets/', '/audio-web/', '/ui/', '/ui-afri/', '/uifonts/', '/sprites/', '/ref/', '/assets/'];
let proxyStats = { snapHits: 0, upstream: 0, snapPaths: new Set() };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const sha256 = (buf) => crypto.createHash('sha256').update(buf).digest('hex');
const hashFile = (p) => { const b = fs.readFileSync(p); return { sha256: sha256(b), bytes: b.length }; };
const stamp = () => new Date().toISOString();
const fmtMs = (ms) => (ms == null ? '?' : (ms / 1000).toFixed(1) + 's');

for (const d of [RESULTS, JOURNAL, LOGS, TMP]) fs.mkdirSync(d, { recursive: true });

function logLine(msg) { const l = `${stamp()} ${msg}`; console.log(l); try { fs.appendFileSync(PROGRESS_LOG, l + '\n'); } catch (_) {} }

if (FRESH) {
  const arch = path.join(TMP, 'archive-' + new Date().toISOString().replace(/[:.]/g, '-'));
  fs.mkdirSync(arch, { recursive: true });
  if (fs.existsSync(JOURNAL)) fs.renameSync(JOURNAL, path.join(arch, 'journal'));
  for (const f of [FINAL_STATE_FILE, LIVE_FILE, ACTIVE_FILE, path.join(RESULTS, 'full-tour.json'), path.join(RESULTS, 'full-tour-perframe.json')]) { try { if (fs.existsSync(f)) fs.renameSync(f, path.join(arch, path.basename(f))); } catch (_) {} }
  if (fs.existsSync(PROGRESS_LOG)) { try { fs.renameSync(PROGRESS_LOG, path.join(arch, 'tour-progress.log')); } catch (_) {} }
  for (const d of [RESULTS, JOURNAL, LOGS, TMP]) fs.mkdirSync(d, { recursive: true });
  console.log(`archived previous journal/results to ${arch}`);
}

// ---------- journal helpers ----------
function repairJsonl(file) {
  if (!fs.existsSync(file)) return 0;
  const buf = fs.readFileSync(file);
  if (buf.length === 0 || buf[buf.length - 1] === 0x0a) return 0;
  const idx = buf.lastIndexOf(0x0a);
  const keep = idx >= 0 ? idx + 1 : 0;
  fs.truncateSync(file, keep);
  return 1;
}
function readJsonl(file) {
  if (!fs.existsSync(file)) return [];
  const out = []; let bad = 0;
  for (const line of fs.readFileSync(file, 'utf8').split('\n')) {
    if (!line.trim()) continue;
    try { out.push(JSON.parse(line)); } catch (_) { bad++; }
  }
  if (bad) out.badLines = bad;
  return out;
}
function appendJsonl(file, obj) { fs.appendFileSync(file, JSON.stringify(obj) + '\n'); }
const repairedAtStart = { frames: repairJsonl(FRAMES_FILE), segments: repairJsonl(SEGMENTS_FILE), events: repairJsonl(EVENTS_FILE) };

function loadFrameRecords() {
  const raw = readJsonl(FRAMES_FILE);
  const seen = new Set(); const first = []; let dup = 0; let orderOk = true; let prev = -1;
  for (const r of raw) {
    if (typeof r.i !== 'number') continue;
    if (seen.has(r.i)) { dup++; continue; }
    seen.add(r.i); first.push(r);
    if (r.i < prev) orderOk = false;
    prev = r.i;
  }
  // ignore anything beyond expected count (never expected)
  const within = first.filter((r) => r.i >= 0 && r.i < EXPECTED_FRAMES);
  return { rawCount: raw.length, badLines: raw.badLines || 0, dupRecords: dup, records: within, seen, orderOk };
}
function firstMissing(seen) { for (let i = 0; i < EXPECTED_FRAMES; i++) if (!seen.has(i)) return i; return -1; }
function nextSegmentId() {
  const segs = readJsonl(SEGMENTS_FILE);
  let m = 0; for (const s of segs) if (typeof s.seg === 'number' && s.seg > m) m = s.seg;
  return m + 1;
}
function writeLive(obj) {
  const tmp = LIVE_FILE + '.tmp-' + process.pid;
  fs.writeFileSync(tmp, JSON.stringify(obj, null, 2) + '\n'); fs.renameSync(tmp, LIVE_FILE);
}
function hashNow(rel) { const p = path.join(GUI, rel); return fs.existsSync(p) ? hashFile(p) : null; }
function verifyTestedAssets() {
  // R51: every static file in the frozen public snapshot is checked (the proxy serves the whole snapshot tree).
  const res = { checkedAt: stamp(), ok: true, assets: {}, diskNow: {}, problems: [], fileCount: 0 };
  const snapKeys = Object.keys(MANIFEST.files).filter((k) => k.startsWith('snapshot/'));
  for (const key of snapKeys) {
    const rel = key.slice('snapshot/'.length); const p = path.join(SNAP, rel);
    if (!fs.existsSync(p)) { res.problems.push('missing ' + key); res.ok = false; continue; }
    const h = hashFile(p); res.assets[key] = h; res.fileCount++;
    const want = MANIFEST.files[key];
    if (want && (h.sha256 !== want.sha256 || h.bytes !== want.bytes)) { res.problems.push(`${key} mismatch ${h.sha256}/${h.bytes}`); res.ok = false; }
    res.diskNow['public/' + rel] = hashNow('public/' + rel);
  }
  for (const f of ['server.mjs', 'data/timeline.json', 'data/map.json', 'data/meta.json', 'data/hud-players.json']) {
    const h = hashNow(f); res.diskNow[f] = h; const e = EXPECTED[f] || MANIFEST.files[f];
    if (!h || (e && (h.sha256 !== e.sha256 || h.bytes !== e.bytes))) { res.problems.push(`${f} mismatch ${h && h.sha256}`); res.ok = false; }
  }
  for (const key of Object.keys(EXPECTED)) {
    const h = res.assets[key] || (res.diskNow[key] = hashNow(key));
    if (!h || h.sha256 !== EXPECTED[key].sha256 || h.bytes !== EXPECTED[key].bytes) { res.problems.push(`expected ${key} mismatch ${h && h.sha256}`); res.ok = false; }
  }
  return res;
}

let SEG = nextSegmentId();
let SEG_KIND = 'traverse';
const startedAt = stamp();
let cdpEvents = [];
function addEvent(type, data) {
  const ev = { ts: stamp(), seg: SEG, type, ...data };
  cdpEvents.push(ev);
  try { appendJsonl(EVENTS_FILE, ev); } catch (_) {}
}

// ---------- per-segment state ----------
let upstream = null, proxy = null, upPort = 0, origin = '';
let upLog = ''; let chrome = null, ws = null, sessionId = null, nextId = 1; let pending = new Map();
let profile = '', cacheDir = '';
let lastWErrTotal = 0, lastRejTotal = 0;

function cdp(method, params = {}, timeoutMs = 0) {
  return new Promise((res, rej) => {
    if (!ws || ws.readyState !== 1) { rej(new Error('ws not open (' + method + ')')); return; }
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
const api = (method, ...a) => js(`window.__GAME_UI__.api.${method}(${a.map((x) => JSON.stringify(x)).join(',')})`);
async function waitFor(fn, timeout = 60000, label = 'condition', interval = 200) {
  const t = Date.now(); let le = null;
  while (Date.now() - t < timeout) {
    try { const v = await fn(); if (v) return v; } catch (e) { le = e; }
    await sleep(interval);
  }
  throw new Error('timeout waiting for ' + label + (le ? ' / ' + le.message : ''));
}

function collectPageErrors(r) {
  if (typeof r.wErrTotal === 'number' && r.wErrTotal > lastWErrTotal) {
    const arr = Array.isArray(r.wErr) ? r.wErr : [];
    const n = Math.min(arr.length, r.wErrTotal - lastWErrTotal);
    for (const t of arr.slice(arr.length - n)) addEvent('windowError', { text: String(t).slice(0, 500) });
    lastWErrTotal = r.wErrTotal;
  }
  if (typeof r.rejTotal === 'number' && r.rejTotal > lastRejTotal) {
    const arr = Array.isArray(r.rej) ? r.rej : [];
    const n = Math.min(arr.length, r.rejTotal - lastRejTotal);
    for (const t of arr.slice(arr.length - n)) addEvent('unhandledRejection', { text: String(t).slice(0, 500) });
    lastRejTotal = r.rejTotal;
  }
}

const OBSERVE_EXPR = (i) => `(async () => {
  const T = window.__w5tour, ST = window.__GAME_UI__.state, api = window.__GAME_UI__.api;
  const i = ${Number(i)};
  const t0 = performance.now(); const r0 = ST.renders; let err = null;
  try { await api.seekFrame(i); } catch (e) { err = String((e && e.message) || e); }
  const dur = performance.now() - t0;
  const rows = ST.rows ? ST.rows.length : -1;
  const frame = ST.frame, dataFrame = ST.dataFrame;
  const ok = err === null && frame === i && dataFrame === i && rows > 0;
  let toast = '';
  if (!ok) { const t = document.querySelector('#toast'); toast = t && !t.hidden ? String(t.textContent || '').slice(0, 300) : ''; }
  T.i = i; T.last = i;
  const drawDelta = ST.renders - r0;
  if (dur > T.maxMs) { T.maxMs = Math.round(dur * 100) / 100; T.maxFrame = i; }
  if (i === T.n - 1) { T.done = true; T.loopEnd = performance.now(); }
  return JSON.stringify({ i, ms: Math.round(dur * 10) / 10, fetch: ST.lastFetchMs || 0, rows, drawDelta, ok, frame, dataFrame, err, toast,
    raf: T.raf, renders: ST.renders, wErrTotal: T.wErrTotal, rejTotal: T.rejTotal, wErr: T.wErr.slice(-20), rej: T.rej.slice(-20),
    heapMB: performance.memory ? Math.round(performance.memory.usedJSHeapSize / 1048576) : null });
})()`;

const INSTALL_EXPR = `(() => {
  const api = window.__GAME_UI__.api, ST = window.__GAME_UI__.state;
  const T = window.__w5tour = { start: performance.now(), i: -1, last: -1, done: false, stop: false, n: ST.timeline.frameTimes.length,
    raf: 0, renders0: ST.renders, maxMs: 0, maxFrame: -1, wErrTotal: 0, rejTotal: 0, wErr: [], rej: [], loopEnd: null };
  window.addEventListener('error', (e) => { T.wErrTotal++; T.wErr.push(String(e.message || e.error || '')); if (T.wErr.length > 50) T.wErr.shift(); });
  window.addEventListener('unhandledrejection', (e) => { T.rejTotal++; T.rej.push(String((e.reason && e.reason.message) || e.reason)); if (T.rej.length > 50) T.rej.shift(); });
  (function rf() { T.raf++; requestAnimationFrame(rf); })();
  T.raf0 = T.raf; T.start = performance.now();
  return JSON.stringify({ n: T.n, start: T.start, raf0: T.raf0, renders0: T.renders0 });
})()`;

// ---------- progress ----------
let progressTimer = null;
function progressState(extra = {}) {
  const j = loadFrameRecords();
  const counts = { covered: j.seen.size, total: EXPECTED_FRAMES };
  const records = j.records;
  let lastMs = null, heapMB = null, lastIndex = null, bad = 0;
  for (const r of records) { if (r.seg === SEG) { lastMs = r.ms; heapMB = r.heapMB; lastIndex = r.i; } if (!r.ok) bad++; }
  let sum = 0; for (const r of records) if (typeof r.ms === 'number') sum += r.ms;
  const avgAll = records.length ? sum / records.length : null;
  const remaining = counts.total - counts.covered;
  const st = {
    updatedAt: stamp(), seg: SEG, kind: SEG_KIND, startedAt,
    covered: counts.covered, total: counts.total, pct: Math.round((counts.covered / counts.total) * 10000) / 100,
    lastIndex, failedSoFar: bad, elapsedSec: Math.round((Date.now() - segStartMs) / 100) / 10,
    avgMsAll: avgAll == null ? null : Math.round(avgAll * 100) / 100,
    etaSec: avgAll && remaining > 0 ? Math.round((remaining * avgAll) / 1000) : 0,
    lastMs, heapMB, loadavg: os.loadavg().map((x) => Math.round(x * 100) / 100),
    badThisSegment: records.filter((r) => r.seg === SEG && !r.ok).length, ...extra,
  };
  writeLive(st);
  return st;
}
let segStartMs = Date.now();
function progressTick(force = false) {
  if (!force && Date.now() - lastProgressMs < 15000) return;
  lastProgressMs = Date.now();
  try {
    const st = progressState();
    const line = `PROGRESS seg=${st.seg} ${st.kind} covered=${st.covered}/${st.total} (${st.pct}%) last=${st.lastIndex} segElapsed=${fmtMs(st.elapsedSec * 1000)} avgMs=${st.avgMsAll} eta=${fmtMs(st.etaSec * 1000)} lastMs=${st.lastMs} heapMB=${st.heapMB} bad=${st.failedSoFar} loadavg=${st.loadavg.join('/')}`;
    console.log(line); fs.appendFileSync(PROGRESS_LOG, `${stamp()} ${line}\n`);
  } catch (e) { console.log('progressTick error', e.message); }
}
let lastProgressMs = 0;

// ---------- cleanup ----------
async function cleanup() {
  if (progressTimer) { clearInterval(progressTimer); progressTimer = null; }
  try { if (ws && ws.readyState === 1) await Promise.race([cdp('Browser.close', {}, 3000), sleep(1500)]); } catch (_) {}
  try { ws?.close(); } catch (_) {}
  try { chrome?.kill(); } catch (_) {}
  try { upstream?.kill(); } catch (_) {}
  try { proxy?.close(); } catch (_) {}
  try { fs.unlinkSync(ACTIVE_FILE); } catch (_) {}
  await sleep(500);
  try { if (chrome && chrome.exitCode === null) chrome.kill('SIGKILL'); } catch (_) {}
  try { if (upstream && upstream.exitCode === null) upstream.kill('SIGKILL'); } catch (_) {}
}

// ---------- final report ----------
function finalize() {
  const j = loadFrameRecords();
  const segs = readJsonl(SEGMENTS_FILE);
  // R27 finalize fix: a segment's lifecycle records (started -> loaded -> ended, or started -> failed) are snapshots.
  // The old "Object.assign last wins" merge let a bookkeeping 'failed' (finalize's own ENOENT) erase an 'ended'
  // record, and let seg1/seg2's later websocket 'failed' records erase their 'loaded' records. Merge per seg with
  // phase precedence instead, and keep the failure list separately (evidence is not discarded).
  const PHASE_RANK = { started: 1, failed: 2, loaded: 3, ended: 4 };
  const segById = new Map();
  for (const s of segs) {
    const cur = segById.get(s.seg) || { seg: s.seg };
    const prevRank = PHASE_RANK[cur.phase] || 0, newRank = PHASE_RANK[s.phase] || 0;
    if (newRank >= prevRank) Object.assign(cur, s); else { if (s.error) cur.prevErrors = [...(cur.prevErrors || []), s.error.slice(0, 200)]; if (s.phase === 'started' || s.startedAt) cur.startedAt = s.startedAt || cur.startedAt; }
    segById.set(s.seg, cur);
  }
  const segList = [...segById.values()].sort((a, b) => a.seg - b.seg);
  const traverseEnded = segList.filter((s) => s.kind === 'traverse' && s.phase === 'ended');
  const segmentFailures = segs.filter((s) => s.phase === 'failed').map((s) => ({ seg: s.seg, endedAt: s.endedAt, error: (s.error || '').slice(0, 300) }));
  const events = readJsonl(EVENTS_FILE);
  const evOf = (t) => events.filter((e) => e.type === t);
  const records = j.records.slice().sort((a, b) => a.i - b.i);
  const count = records.length;
  const bad = records.filter((r) => !r.ok).map((r) => ({ i: r.i, frame: r.frame, dataFrame: r.dataFrame, rows: r.rows, err: r.err, toast: r.toast }));
  const okCount = count - bad.length;
  const sorted = records.map((r) => r.ms).slice().sort((a, b) => a - b);
  const pct = (p) => sorted.length ? sorted[Math.min(sorted.length - 1, Math.floor(p * (sorted.length - 1)))] : null;
  const sumMs = records.reduce((a, r) => a + r.ms, 0);
  const drawsObserved = records.filter((r) => r.drawDelta > 0).length;
  const fetchSorted = records.map((r) => r.fetch).sort((a, b) => a - b);
  const topSlow = records.map((r) => ({ i: r.i, ms: r.ms, fetch: r.fetch, rows: r.rows, draws: r.drawDelta })).sort((a, b) => b.ms - a.ms).slice(0, 25);
  const rowVals = records.map((r) => r.rows);
  const rowStats = { min: Math.min(...rowVals), max: Math.max(...rowVals), sum: rowVals.reduce((a, b) => a + b, 0), zero: rowVals.filter((r) => r <= 0).length };
  const finalState = JSON.parse(fs.readFileSync(FINAL_STATE_FILE, 'utf8'));
  const sEnd = finalState.after;
  const endPrompt = finalState.endPrompt;
  const manifest = JSON.parse(fs.readFileSync(path.join(RESULTS, 'snapshot-manifest.json'), 'utf8'));
  const firstStart = segList.find((s) => s.phase === 'started');
  const firstTraverse = traverseEnded[0] || segList.find((s) => s.kind === 'traverse' && s.initial);
  const snapshotNow = verifyTestedAssets();
  const testedSnapshotHash = manifest.files['snapshot/app.js'];
  const diskAtCapture = manifest.files['public/app.js'];
  const initial = firstTraverse?.initial || null;

  const startedSegs = segList.filter((s) => s.phase === 'started' || s.startedAt);
  const unclean = startedSegs.filter((s) => !s.phase || s.phase === 'started').map((s) => s.seg);
  const firstIdx = records.length ? records[0].i : null;
  const lastIdx = records.length ? records[records.length - 1].i : null;
  const allPresent = count === EXPECTED_FRAMES && records.every((r, k) => r.i === k);
  const completedInOrder = allPresent && j.orderOk && j.dupRecords === 0;
  const gaps = EXPECTED_FRAMES - count;
  const wallMs = traverseEnded.reduce((a, s) => a + (s.loopWallMs || 0), 0);

  const report = {
    schema: 'aoe-w5-full-tour/1',
    generatedAt: stamp(),
    target: { app: 'public/app.js', sha256: EXPECT_APP_SHA, bytes: EXPECT_APP_BYTES, servedFrom: 'frozen snapshot copy through in-process proxy; upstream game-ui server on ephemeral port for every other path', targetLabel: 'R51 new default (R50 hpwin-merge promoted): app.js 2ec6dd0a… / 426255 B (no query string; default path), together with the byte-identical R51 snapshot of the complete public/ tree (460 files, 291,001,747 B, includes hp-window-drops.json)' },
    node: process.version, platform: process.platform, browser: CHROME,
    loadavgAtStart: firstStart?.loadavgAtStart || null, loadavgAtEnd: os.loadavg(), generatedAtLocal: new Date().toLocaleString('sv-SE', { timeZone: 'Asia/Shanghai' }),
    checks: [], hashes: {}, exceptions: evOf('exception').map((e) => e.text),
    consoleErrors: evOf('consoleError').map((e) => e.text),
    logEntries: evOf('logEntry').map((e) => ({ level: e.level, text: e.text, url: e.url })).slice(0, 40),
    logEntryCount: evOf('logEntry').length,
    networkFailures: evOf('networkFailure').map((e) => ({ errorText: e.errorText, type: e.type, canceled: e.canceled })),
    networkFailuresCount: evOf('networkFailure').length,
    windowErrors: evOf('windowError').map((e) => e.text), unhandledRejections: evOf('unhandledRejection').map((e) => e.text),
    exceptionCount: evOf('exception').length, consoleErrorCount: evOf('consoleError').length,
  };
  // hashes: tested frozen bytes + disk at capture/finalize + served bytes recorded in each segment
  report.hashes = {}; // R51: full snapshot hash table lives in snapshotManifest.files; keep the salient app.js entries here
  for (const f of ['app.js', 'index.html', 'app.css', 'ui-fonts.js', 'colorlight.js', 'colorcompose.js', 'audio-music.js']) report.hashes['snapshot/' + f] = snapshotNow.assets['snapshot/' + f];
  report.hashes['public/app.js'] = diskAtCapture;
  report.hashes['public/app.js@finalize'] = hashNow('public/app.js');
  report.hashes['public/index.html@finalize'] = hashNow('public/index.html');
  report.hashes['public/app.css@finalize'] = hashNow('public/app.css');
  report.hashes['server.mjs@finalize'] = hashNow('server.mjs');
  report.hashes['data/timeline.json@finalize'] = hashNow('data/timeline.json');
  report.snapshotFileCount = snapshotNow.fileCount;
  report.snapshotTotalBytes = MANIFEST.totalBytes;
  report.hashes['served:/app.js'] = firstTraverse?.servedAssets?.['/app.js'] || null;
  report.snapshotManifest = manifest;
  report.servedAssetsFirstSegment = firstTraverse?.servedAssets || null;
  report.servedAssetsStable = (() => {
    const withServed = segList.filter((s) => s.servedAssets);
    if (!withServed.length) return false;
    const ref = JSON.stringify(withServed[0].servedAssets);
    return withServed.every((s) => JSON.stringify(s.servedAssets) === ref);
  })();
  report.integrity = {
    snapshotUnchangedAtFinalize: snapshotNow.ok, snapshotProblems: snapshotNow.problems,
    diskEqualsSnapshotAtCapture: manifest.snapshotEqualsDiskAtCapture,
    diskAppEqualsSnapshotAtFinalize: (report.hashes['public/app.js@finalize']?.sha256 || null) === EXPECT_APP_SHA,
    allServedAssetHashesMatchSnapshot: (() => { const a = firstTraverse?.servedAssets || {}; const ks = Object.keys(a); return ks.length >= 20 && ks.every((k) => a[k] && a[k].matchesSnapshot === true); })(),
    servedAssetsChecked: Object.keys(firstTraverse?.servedAssets || {}).length,
    proxySnapshotSegments: segList.filter((s) => s.proxySnapshot).map((s) => ({ seg: s.seg, ...s.proxySnapshot })),
  };

  report.initial = initial;
  report.coverage = { requested: EXPECTED_FRAMES, attempted: count, firstIndex: firstIdx, lastIndex: lastIdx, completedInOrder, dataOk: okCount, failed: rawFailed(bad), gaps, drawObservedFrames: drawsObserved, drawObservedPct: count ? Math.round((drawsObserved / count) * 10000) / 100 : 0 };
  // ----- E1a strict evaluation (v2.20 threshold semantics; report does not write the ledger) -----
  {
    const drawOk = records.filter((r) => r.drawDelta >= 1).length;
    const zeroDraw = records.filter((r) => !(r.drawDelta >= 1)).map((r) => ({ i: r.i, drawDelta: r.drawDelta, ms: r.ms, fetch: r.fetch, rows: r.rows, ok: r.ok, frame: r.frame, dataFrame: r.dataFrame, seg: r.seg, neighbors: (() => { const idx = records.findIndex((x) => x.i === r.i); const a = records[idx - 1], b = records[idx + 1]; return { prev: a ? { i: a.i, drawDelta: a.drawDelta, ms: a.ms } : null, next: b ? { i: b.i, drawDelta: b.drawDelta, ms: b.ms } : null }; })() }));
    const e1aPass = completedInOrder && count === EXPECTED_FRAMES && bad.length === 0 && drawOk === count;
    report.e1a = {
      leaf: 'E1a', threshold: '9487 帧逐个顺序 seek：每帧 dataOk、frame/dataFrame 一致、drawDelta ≥ 1、0 failed / 0 gaps',
      state: e1aPass ? 'PASS' : 'FAIL',
      pass: e1aPass,
      ratio: e1aPass ? 1 : (count ? drawOk / count : 0),
      ratioRule: 'PASS -> 1.0; FAIL -> frames with drawDelta >= 1 / 9487 (same proportional rule as v2.13: 9486/9487 = 0.9998946)',
      weight: 4,
      scoreRaw: 4 * (e1aPass ? 1 : (count ? drawOk / count : 0)),
      frames: count, dataOk: okCount, failed: bad.length, gaps,
      completedInOrder, drawObservedFrames: drawOk, drawZeroFrames: zeroDraw,
      drawDeltaHistogram: (() => { const h = {}; for (const r of records) h[r.drawDelta] = (h[r.drawDelta] || 0) + 1; return h; })(),
      note: 'computed by scripts/w5_full_tour_r51.mjs finalize on the R51 2ec6dd0a frozen snapshot; ledger update is owned by the ledger line',
    };
    report.e1b = { leaf: 'E1b', state: 'NOT_RUN', ratio: 0, reason: 'this tour is sequential seek only: no per-frame pixel comparison against references and no natural continuous whole-film playback' };
    report.e4 = { leaf: 'E4', state: 'NOT_RUN', ratio: 0, reason: 'this tour produces no pixel anchors; E4 counts pixel anchors measured on the current default' };
  }
  report.timing = {
    wallMs: Math.round(wallMs), sumSeekMs: Math.round(sumMs), avgMs: Math.round((sumMs / Math.max(1, count)) * 100) / 100,
    p50Ms: pct(0.5), p90Ms: pct(0.9), p95Ms: pct(0.95), p99Ms: pct(0.99), maxMs: records.length ? Math.max(...records.map((r) => r.ms)) : null,
    maxFrame: records.length ? records.reduce((a, r) => (r.ms > a.ms ? r : a)).i : null,
    sumLastFetchMs: records.reduce((a, r) => a + r.fetch, 0), fetchP50: fetchSorted[Math.floor(fetchSorted.length * 0.5)] ?? null,
    fetchP95: fetchSorted[Math.floor(fetchSorted.length * 0.95)] ?? null, fetchMax: fetchSorted.length ? fetchSorted[fetchSorted.length - 1] : null,
    resumedSegments: traverseEnded.length,
    calendarElapsedMs: firstStart ? Date.parse(stamp()) - Date.parse(firstStart.startedAt) : null,
  };
  report.rows = rowStats;
  report.liveness = {
    rafCallbacksDuringTour: traverseEnded.reduce((a, s) => a + (s.rafDelta || 0), 0),
    renders0: traverseEnded.length ? traverseEnded[0].renders0 : null,
    rendersEnd: traverseEnded.length ? traverseEnded[traverseEnded.length - 1].rendersEnd : null,
    rendersDuringTour: traverseEnded.reduce((a, s) => a + (s.rendersDelta || 0), 0),
  };
  report.after = sEnd;
  report.endPromptAtFinal = endPrompt;
  report.finalStateMeta = finalState.meta || null;
  report.bad = bad;
  report.topSlow = topSlow;
  report.resumability = {
    schema: 'aoe-w5-current-fulltour-journal/1', segmentsStarted: startedSegs.length, segmentsCompleted: startedSegs.filter((s) => s.phase === 'ended').length,
    traverseSegments: traverseEnded.map((s) => ({ seg: s.seg, startIndex: s.startIndex, endIndex: s.endIndex, loopWallMs: s.loopWallMs, badThisSegment: s.badThisSegment })).slice(0, 200),
    finalVerifySegments: segList.filter((s) => s.kind === 'final-verify').map((s) => ({ seg: s.seg, phase: s.phase, replay: s.replay })),
    uncleanTerminations: unclean, uncleanCount: unclean.length, duplicateFrameRecords: j.dupRecords, badJournalLines: j.badLines + j.rawCount - j.records.length - j.dupRecords,
    journalRecords: count, archivedBeforeStart: FRESH ? true : false,
    // R27: all non-ended segment attempts preserved verbatim (websocket drops that were resumed by seconds
    // within the journal, and the finalize-time bookkeeping failure that never touched frame data).
    segmentFailures,
  };

  // ----- same 8 checks as old w5_full_tour.mjs (target hash updated; traversal now resumable) -----
  const checks = [];
  const check = (name, ok, detail = '') => { const c = { name, ok: !!ok, detail: String(detail).slice(0, 1200) }; checks.push(c); console.log(`CHECK ${ok ? 'PASS' : 'FAIL'}  ${name}  [${c.detail}]`); };
  check(`tested app.js snapshot is ${EXPECT_APP_SHA.slice(0,8)}… (${EXPECT_APP_BYTES}B) and was byte-identical to public/app.js at capture (R51 new default)`,
    snapshotNow.assets['snapshot/app.js']?.sha256 === EXPECT_APP_SHA && snapshotNow.assets['snapshot/app.js']?.bytes === EXPECT_APP_BYTES && manifest.snapshotEqualsDiskAtCapture === true,
    `${snapshotNow.assets['snapshot/app.js']?.sha256}/${snapshotNow.assets['snapshot/app.js']?.bytes}; disk at capture=${diskAtCapture.sha256}; disk at finalize=${report.hashes['public/app.js@finalize']?.sha256}`);
  check('all 460 snapshot files are unchanged at finalize and every sampled static asset matches the snapshot', snapshotNow.ok === true && snapshotNow.fileCount === MANIFEST.fileCount && snapshotNow.problems.length === 0 && report.integrity.allServedAssetHashesMatchSnapshot === true, JSON.stringify({ fileCount: snapshotNow.fileCount, problems: snapshotNow.problems.slice(0, 5), checked: report.integrity.servedAssetsChecked }));
  check('served /app.js equals snapshot/disk hash (every captured segment)', report.hashes['served:/app.js']?.sha256 === EXPECT_APP_SHA && report.servedAssetsStable && report.servedAssetsStable === true, JSON.stringify({ served: report.hashes['served:/app.js'], stableAcrossSegments: report.servedAssetsStable, first: firstTraverse?.servedAssets }));
  check('default load ready: frameCount=9487, frame=0, preset=native, debug=false',
    initial && initial.ready === true && initial.frameCount === 9487 && initial.frame === 0 && initial.preset === 'native' && initial.debug === false && !initial.errors,
    JSON.stringify(initial));
  check('traversal completed all 9487 frames in order 0..9486', completedInOrder && lastIdx === EXPECTED_FRAMES - 1 && count === EXPECTED_FRAMES, JSON.stringify(report.coverage));
  check('every attempted frame: ST.frame===i && ST.dataFrame===i && rows>0 && no in-page error', bad.length === 0, JSON.stringify(bad.slice(0, 5)));
  check('no runtime exception / console.error / page window error during traversal', report.exceptions.length === 0 && report.consoleErrors.length === 0 && report.windowErrors.length === 0 && report.unhandledRejections.length === 0,
    JSON.stringify({ exceptions: report.exceptions.slice(0, 3), consoleErrors: report.consoleErrors.slice(0, 3), wErr: report.windowErrors.slice(0, 5), rej: report.unhandledRejections.slice(0, 5) }));
  check('render pipeline stayed active: rAF callbacks and draws observed during traversal', report.liveness.rafCallbacksDuringTour > 0 && report.liveness.rendersDuringTour > 0, JSON.stringify(report.liveness));
  check('final frame auto-opened end prompt (title/buttons)', endPrompt && endPrompt.open === true, JSON.stringify({ open: endPrompt?.open, title: endPrompt?.title, buttons: endPrompt?.buttons || endPrompt?.btns }));
  report.checks = checks;
  report.ok = checks.every((c) => c.ok);
  report.finalizedAt = stamp();

  fs.writeFileSync(path.join(RESULTS, 'full-tour-perframe.json'), JSON.stringify({ schema: 'aoe-w5-full-tour-perframe/1', count, ms: records.map((r) => r.ms), lastFetchMs: records.map((r) => r.fetch), rows: records.map((r) => r.rows), drawDelta: records.map((r) => r.drawDelta), index: records.map((r) => r.i) }));
  fs.writeFileSync(path.join(RESULTS, 'full-tour.json'), JSON.stringify(report, null, 2));
  const summary = { ok: report.ok, coverage: report.coverage, timing: report.timing, liveness: report.liveness, rows: report.rows, resumability: { segmentsStarted: report.resumability.segmentsStarted, uncleanCount: report.resumability.uncleanCount } };
  console.log('SUMMARY ' + JSON.stringify(summary));
  logLine(`FINAL ok=${report.ok} covered=${count}/${EXPECTED_FRAMES} failed=${bad.length} gaps=${gaps} drawObserved=${drawsObserved} avgMs=${report.timing.avgMs} p50=${report.timing.p50Ms} p90=${report.timing.p90Ms} max=${report.timing.maxMs}@${report.timing.maxFrame} checks=${checks.filter((c) => c.ok).length}/${checks.length}`);
  writeLive({ updatedAt: stamp(), done: true, ok: report.ok, covered: count, total: EXPECTED_FRAMES, pct: 100, failedSoFar: bad.length, report: path.join(RESULTS, 'full-tour.json') });
  return report.ok ? 0 : 10;
}
function rawFailed(bad) { return bad.length; }

// ---------- main ----------
let exitCode = 0;
try {
  // initial journal state
  const j0 = loadFrameRecords();
  let startIndex = firstMissing(j0.seen);
  if (startIndex === -1 && fs.existsSync(FINAL_STATE_FILE)) {
    logLine(`ALL FRAMES COVERED (${j0.seen.size}) and final-endstate exists; finalizing only.`);
    exitCode = finalize();
  } else {
    SEG_KIND = startIndex === -1 ? 'final-verify' : 'traverse';
    SEG = nextSegmentId();
    segStartMs = Date.now(); lastProgressMs = 0;
    appendJsonl(SEGMENTS_FILE, { seg: SEG, kind: SEG_KIND, phase: 'started', startedAt, startIndex, node: process.version, pid: process.pid, loadavgAtStart: os.loadavg(), limit: LIMIT || null });
    logLine(`SEGMENT ${SEG} START kind=${SEG_KIND} startIndex=${startIndex} coveredBefore=${j0.seen.size}/${EXPECTED_FRAMES} pid=${process.pid} node=${process.version} loadavg=${os.loadavg().join('/')}`);
    writeLive({ updatedAt: stamp(), seg: SEG, kind: SEG_KIND, startedAt, covered: j0.seen.size, total: EXPECTED_FRAMES, pct: Math.round((j0.seen.size / EXPECTED_FRAMES) * 10000) / 100, startingAt: startIndex });

    // 1) integrity of frozen tested bytes + current inputs
    const va = verifyTestedAssets();
    if (!va.ok) {
      const msg = 'tested-input integrity failure: ' + va.problems.join('; ');
      logLine('FATAL ' + msg);
      appendJsonl(SEGMENTS_FILE, { seg: SEG, kind: SEG_KIND, phase: 'failed', error: msg, endedAt: stamp(), startIndex });
      throw new Error(msg);
    }
    if ((va.diskNow['public/app.js']?.sha256 || null) !== EXPECT_APP_SHA) logLine(`WARN disk public/app.js differs from frozen R51 snapshot at segment start: ${va.diskNow['public/app.js'] && va.diskNow['public/app.js'].sha256} (tour still serves frozen snapshot; reported)`);

    // 2) private upstream server (live data; its public is never requested by the browser thanks to proxy)
    upstream = spawn(process.execPath, ['--max-old-space-size=320', path.join(GUI, 'server.mjs'), '--port', '0'], { cwd: GUI, stdio: ['ignore', 'pipe', 'pipe'], env: { ...process.env, TMP, TMPDIR: TMP } });
    upstream.stdout.on('data', (d) => { upLog += d.toString(); });
    upstream.stderr.on('data', (d) => { upLog += d.toString(); });
    await waitFor(() => { const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(upLog); if (m) { upPort = Number(m[1]); return true; } return false; }, 20000, 'upstream port');
    fs.writeFileSync(path.join(LOGS, `server-seg${SEG}.log`), upLog);

    // 3) in-process snapshot proxy (R51: serves EVERY file of the frozen public/ tree from snapshot/)
    proxyStats = { snapHits: 0, upstream: 0, snapPaths: new Set() };
    proxy = http.createServer((req, res) => {
      const u = new URL(req.url, 'http://x');
      let p;
      try { p = decodeURIComponent(u.pathname); } catch (_) { p = u.pathname; }
      const upstreamOnly = UPSTREAM_ONLY_PREFIXES.some((x) => p.startsWith(x));
      let override = null;
      if (!upstreamOnly && (req.method === 'GET' || req.method === 'HEAD')) {
        const rel = (p === '/' || p === '/index.html') ? 'index.html' : p.slice(1);
        const cand = path.resolve(SNAP, rel);
        if (cand === SNAP || cand.startsWith(SNAP + path.sep)) {
          try { if (fs.statSync(cand).isFile()) override = cand; } catch (_) {}
        }
      }
      if (override) {
        let body; try { body = fs.readFileSync(override); } catch (e) { res.writeHead(404); return res.end('missing ' + override); }
        proxyStats.snapHits++; proxyStats.snapPaths.add('/' + path.relative(SNAP, override).split(path.sep).join('/'));
        res.writeHead(200, { 'content-type': SNAP_MIME[path.extname(override).toLowerCase()] || 'application/octet-stream', 'content-length': body.length, 'cache-control': 'no-store' });
        return res.end(req.method === 'HEAD' ? undefined : body);
      }
      proxyStats.upstream++;
      const p2 = http.request({ host: '127.0.0.1', port: upPort, path: req.url, method: req.method, headers: { ...req.headers, host: '127.0.0.1:' + upPort } }, (r) => {
        r.on('error', () => { try { res.destroy(); } catch (_) {} });
        try { res.writeHead(r.statusCode, r.headers); } catch (_) { r.resume(); return; }
        r.pipe(res);
      });
      p2.on('error', (e) => {
        // transport evidence for the report: only the upstream proxy can answer 502
        try { fs.appendFileSync(path.join(RESULTS, 'journal', 'proxy-errors.jsonl'), JSON.stringify({ ts: stamp(), seg: SEG, url: req.url, code: e.code || null, message: String(e.message || e) }) + '\n'); } catch (_) {}
        try { res.writeHead(502); res.end(String(e)); } catch (_) {}
      });
      req.pipe(p2);
    });
    await new Promise((res, rej) => { proxy.once('error', rej); proxy.listen(0, '127.0.0.1', res); });
    origin = `http://127.0.0.1:${proxy.address().port}`;
    const servedAssets = {};
    const SERVED_LIST = [['/', 'index.html'], ['/index.html', 'index.html'], ['/app.js', 'app.js'], ['/app.css', 'app.css'], ['/ui-fonts.js', 'ui-fonts.js'], ['/colorpipe.js', 'colorpipe.js'], ['/colorlight.js', 'colorlight.js'], ['/colorcompose.js', 'colorcompose.js'], ['/colorpresets.json', 'colorpresets.json'], ['/audio-music.js', 'audio-music.js'], ['/audio-music-data.js', 'audio-music-data.js'], ['/audio-game-music.js', 'audio-game-music.js'], ['/audio-sfx.js', 'audio-sfx.js'], ['/audio-sfx-events.js', 'audio-sfx-events.js'], ['/audio-ui-sounds.js', 'audio-ui-sounds.js'], ['/audio-voice.js', 'audio-voice.js'], ['/audio-volume.js', 'audio-volume.js'], ['/audio-engine.js', 'audio-engine.js'], ['/options-data.js', 'options-data.js'], ['/mainmenu/options/options.js', 'mainmenu/options/options.js'], ['/mainmenu/options/options-data.js', 'mainmenu/options/options-data.js']];
    for (const [pt, rel] of SERVED_LIST) {
      const b = Buffer.from(await (await fetch(origin + pt)).arrayBuffer());
      const mf = MANIFEST.files['snapshot/' + rel];
      servedAssets[pt] = { sha256: sha256(b), bytes: b.length, snapshotFile: rel, matchesSnapshot: !!mf && mf.sha256 === sha256(b) && mf.bytes === b.length };
    }
    if (servedAssets['/app.js'].sha256 !== EXPECT_APP_SHA) throw new Error('proxy served app.js hash mismatch: ' + servedAssets['/app.js'].sha256);

    // 4) fresh headless Chrome (flags same as old w5_full_tour.mjs)
    const RUN = new Date().toISOString().replace(/[:.]/g, '-');
    profile = path.join(TMP, `profile-s${SEG}-${RUN}`); cacheDir = path.join(TMP, `cache-s${SEG}-${RUN}`);
    fs.mkdirSync(profile, { recursive: true }); fs.mkdirSync(cacheDir, { recursive: true });
    chrome = spawn(CHROME, ['--headless=new', '--autoplay-policy=no-user-gesture-required', '--disable-gpu', '--hide-scrollbars', '--mute-audio', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-default-apps', '--disable-background-networking', '--disable-component-update', '--disable-sync', '--disable-breakpad', '--disable-crash-reporter', '--password-store=basic', '--use-mock-keychain', '--window-size=1920,1080', '--force-device-scale-factor=1', '--remote-debugging-port=0', '--user-data-dir=' + profile, '--disk-cache-dir=' + cacheDir, 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'], env: { ...process.env, TMP, TMPDIR: TMP } });
    chrome.stderr.on('data', () => {});
    fs.writeFileSync(ACTIVE_FILE, JSON.stringify({ seg: SEG, kind: SEG_KIND, startedAt, profile, chromePid: chrome.pid, upstreamPid: upstream.pid, upstreamPort: upPort, proxyPort: proxy.address().port, origin }, null, 2));
    const devFile = path.join(profile, 'DevToolsActivePort');
    const dev = await waitFor(() => { if (!fs.existsSync(devFile)) return null; const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); return l.length >= 2 ? { port: +l[0], path: l[1] } : null; }, 30000, 'DevToolsActivePort');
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
    ws.addEventListener('close', () => { for (const [id, p] of pending) { pending.delete(id); try { p.rej(new Error('websocket closed while awaiting ' + p.method)); } catch (_) {} } });

    const { targetId } = await cdp('Target.createTarget', { url: 'about:blank' }, 15000);
    sessionId = (await cdp('Target.attachToTarget', { targetId, flatten: true }, 15000)).sessionId;
    for (const d of ['Runtime', 'Page', 'Network', 'Log']) await cdp(d + '.enable', {}, 15000);
    await cdp('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false }, 15000);
    await cdp('Page.bringToFront', {}, 15000);

    // 5) default path load (no query)
    await cdp('Page.navigate', { url: origin + '/' }, 30000);
    await waitFor(async () => { const s = await js('window.__GAME_UI__ && window.__GAME_UI__.api && window.__GAME_UI__.api.getState ? window.__GAME_UI__.api.getState() : null', true, 15000); return s && s.ready ? s : null; }, 120000, 'ready', 250);
    await sleep(700); await api('waitAssets', 20000); await sleep(500);
    const s0 = await api('getState');
    const initial = { ready: s0.ready, frame: s0.frame, frameCount: s0.frameCount, preset: s0.preset, debug: s0.debug, rows: s0.rows, renders: s0.renders, loadMs: s0.loadMs, errors: s0.errors, apLoaded: s0.ap ? s0.ap.loadedCount : null, heapMB: s0.heap ? Math.round(s0.heap.usedJSHeapSize / 1048576) : null };
    const serverInfo = { upstreamPid: upstream.pid, upstreamPort: upPort, proxyPort: proxy.address().port, origin, chromePid: chrome.pid };
    logLine(`SEGMENT ${SEG} READY segKind=${SEG_KIND} servedAppSha=${servedAssets['/app.js'].sha256} initial=${JSON.stringify(initial)} origin=${origin} chromePid=${chrome.pid}`);
    const proxySnapshot = { snapHits: proxyStats.snapHits, upstreamRequests: proxyStats.upstream, distinctSnapshotPaths: proxyStats.snapPaths.size };
    appendJsonl(SEGMENTS_FILE, { seg: SEG, kind: SEG_KIND, phase: 'loaded', at: stamp(), servedAssets, initial, server: serverInfo, startIndex, proxySnapshot: proxySnapshot });
    logLine(`PROXY-SNAPSHOT seg=${SEG} ` + JSON.stringify(proxySnapshot));

    // 6) instrumentation
    const inst = JSON.parse(await js(INSTALL_EXPR, true, 15000));
    if (inst.n !== EXPECTED_FRAMES) throw new Error('page frameCount ' + inst.n + ' != expected ' + EXPECTED_FRAMES);
    const raf0 = inst.raf0, renders0 = inst.renders0;
    let lastFrameR = null, lastRecordAt = null; let badThisSegment = 0;

    const observe = async (i, journalIt) => {
      const r = JSON.parse(await js(OBSERVE_EXPR(i), true, 90000));
      collectPageErrors(r);
      if (journalIt) {
        const rec = { i: r.i, ms: r.ms, fetch: r.fetch, rows: r.rows, drawDelta: r.drawDelta, ok: r.ok, frame: r.frame, dataFrame: r.dataFrame, err: r.err, toast: r.toast, seg: SEG, ts: stamp(), heapMB: r.heapMB };
        appendJsonl(FRAMES_FILE, rec);
        if (!r.ok) badThisSegment++;
      }
      lastFrameR = r; lastRecordAt = stamp();
      return r;
    };

    if (SEG_KIND === 'traverse') {
      progressTimer = setInterval(() => { try { progressTick(); } catch (_) {} }, 5000);
      let doneThisSeg = 0;
      for (let i = startIndex; i < EXPECTED_FRAMES; i++) {
        if (LIMIT && doneThisSeg >= LIMIT) break;
        await observe(i, true); doneThisSeg++;
        if (!lastFrameR.ok) logLine(`FRAME-BAD seg=${SEG} i=${i} frame=${lastFrameR.frame} dataFrame=${lastFrameR.dataFrame} rows=${lastFrameR.rows} err=${lastFrameR.err} toast=${lastFrameR.toast}`);
        progressTick();
      }
      const jNow = loadFrameRecords();
      // loopEnd is set in-page when frame n-1 completes; for a partial/limit segment use now
      const tNow = JSON.parse(await js('JSON.stringify({ now: performance.now(), loopEnd: window.__w5tour.loopEnd })'));
      const loopEnd = tNow.loopEnd || tNow.now;
      const seg = { seg: SEG, kind: SEG_KIND, phase: 'ended', endedAt: stamp(), startIndex, endIndex: lastFrameR ? lastFrameR.i : startIndex - 1, attemptedThisSegment: doneThisSeg, badThisSegment, loopWallMs: Math.round(loopEnd - inst.start), raf0, rafEnd: lastFrameR ? lastFrameR.raf : raf0, rafDelta: lastFrameR ? lastFrameR.raf - raf0 : 0, renders0, rendersEnd: lastFrameR ? lastFrameR.renders : renders0, rendersDelta: lastFrameR ? lastFrameR.renders - renders0 : 0, lastRecordAt, coveredAfter: jNow.seen.size };
      if (!LIMIT && jNow.seen.size === EXPECTED_FRAMES && !fs.existsSync(FINAL_STATE_FILE)) {
        // final frame was just processed in this segment: collect final state/prompt right now (same as old script after loop)
        const sEnd = await api('getState');
        const endState = JSON.parse(await js('JSON.stringify(window.__GAME_UI__.api.getEndState())', true, 15000));
        const fsDoc = { meta: { writtenAt: stamp(), seg: SEG, replay: false, reason: 'after final frame in same segment' }, after: sEnd, endPrompt: endState };
        fs.writeFileSync(FINAL_STATE_FILE, JSON.stringify(fsDoc, null, 2));
        appendJsonl(SEGMENTS_FILE, seg);
        progressTimer && clearInterval(progressTimer); progressTimer = null;
        logLine(`SEGMENT ${SEG} END kind=traverse start=${startIndex} end=${seg.endIndex} badThisSeg=${badThisSegment} loopWallMs=${seg.loopWallMs} endPromptOpen=${endState.open} covered=${jNow.seen.size}/${EXPECTED_FRAMES}`);
        exitCode = finalize();
      } else {
        appendJsonl(SEGMENTS_FILE, seg);
        logLine(`SEGMENT ${SEG} END kind=traverse start=${startIndex} end=${seg.endIndex} attempted=${doneThisSeg} badThisSeg=${badThisSegment} loopWallMs=${seg.loopWallMs} covered=${jNow.seen.size}/${EXPECTED_FRAMES}${LIMIT ? ' (limit smoke: no finalize)' : ''}`);
        if (!LIMIT) {
          if (jNow.seen.size === EXPECTED_FRAMES) exitCode = finalize();
          else { logLine(`SEGMENT ${SEG} incomplete; next run resumes at ${firstMissing(jNow.seen)}`); exitCode = 2; }
        } else exitCode = 0;
      }
    } else if (SEG_KIND === 'final-verify') {
      // All 9487 frame records exist but final prompt/state was not captured (hard kill between last record and final write).
      // Replay the final frame in a fresh page, then capture end state. Not appended to frames journal.
      const r = await observe(EXPECTED_FRAMES - 1, false);
      await sleep(300);
      const sEnd = await api('getState');
      const endState = JSON.parse(await js('JSON.stringify(window.__GAME_UI__.api.getEndState())', true, 15000));
      const fsDoc = { meta: { writtenAt: stamp(), seg: SEG, replay: true, reason: 'verification segment: final frame re-seeked in fresh page', replayedFinalOk: r.ok, replayedFinal: { i: r.i, frame: r.frame, dataFrame: r.dataFrame, rows: r.rows, ok: r.ok, err: r.err } }, after: sEnd, endPrompt: endState };
      fs.writeFileSync(FINAL_STATE_FILE, JSON.stringify(fsDoc, null, 2));
      appendJsonl(SEGMENTS_FILE, { seg: SEG, kind: SEG_KIND, phase: 'ended', endedAt: stamp(), startIndex, replay: true, replayedFinalOk: r.ok, loopWallMs: null, endPromptOpen: endState.open });
      logLine(`SEGMENT ${SEG} END kind=final-verify replay=true replayedFinalOk=${r.ok} endPromptOpen=${endState.open}`);
      exitCode = finalize();
    }
  }
} catch (e) {
  const msg = String(e?.stack || e);
  logLine(`SEGMENT ${SEG} FAILED kind=${SEG_KIND}: ${msg.split('\n')[0]}`);
  try { appendJsonl(SEGMENTS_FILE, { seg: SEG, kind: SEG_KIND, phase: 'failed', endedAt: stamp(), error: msg.slice(0, 2000), startIndex: (() => { try { const j = loadFrameRecords(); return firstMissing(j.seen); } catch (_) { return null; } })() }); } catch (_) {}
  try { const jj = loadFrameRecords(); writeLive({ updatedAt: stamp(), seg: SEG, kind: SEG_KIND, failed: true, error: msg.split('\n')[0], covered: jj.seen.size, total: EXPECTED_FRAMES, pct: Math.round((jj.seen.size / EXPECTED_FRAMES) * 10000) / 100 }); } catch (_) {}
  console.error('TOUR ERROR:', msg);
  exitCode = 2;
} finally {
  await cleanup();
}
process.exit(exitCode);
