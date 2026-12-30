#!/usr/bin/env node
// W5-R21 frame-payload capture (TRANSPORT-ONLY adapter; no production app/server/data modified).
// /api/frame?i=N is a pure function of N on the server (server.mjs framePayload(f), timeline read-only), except for the
// diagnostic field `serverMs` which app.js never reads (0 occurrences). This host makes the server's single big
// res.end() cost ~2s per frame over loopback (see probe_loop*.mjs), so the tour's 9487 sequential fetches would take 5h.
// Here we fetch every payload once from a fresh private ephemeral server with bounded concurrency, verify shape, store
// gzip + raw sha256; the tour transport serves those identical bytes (gzip) to Chrome. This is a transport cache only:
// the page, app.js (85d7aa84), rendering, assertions and timings in the page are unchanged; frame timing from the tour
// must NOT be used as performance evidence.
// Usage: node scripts/capture_frames.mjs [--conc 24] [--from 0] [--to 9486]
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import http from 'node:http';
import zlib from 'node:zlib';
import crypto from 'node:crypto';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';

for (const k of ['http_proxy', 'HTTP_PROXY', 'https_proxy', 'HTTPS_PROXY', 'all_proxy', 'ALL_PROXY', 'NODE_USE_ENV_PROXY']) delete process.env[k];
process.env.NO_PROXY = process.env.no_proxy = '127.0.0.1,localhost';

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(SCRIPT_DIR, '..');
const GUI = path.resolve(WORK, '..', '..');
const RESULTS = path.join(WORK, 'results');
const LOGS = path.join(WORK, 'logs'); fs.mkdirSync(LOGS, { recursive: true });
const CACHE = path.join(RESULTS, 'frames-cache'); fs.mkdirSync(CACHE, { recursive: true });
const TMP = path.join(WORK, 'tmp', 'framecache'); fs.mkdirSync(TMP, { recursive: true });
const MANIFEST = path.join(CACHE, 'manifest.jsonl');
const LOGF = path.join(LOGS, 'frames-cache.log');
const argv = process.argv.slice(2);
const opt = (n, d) => { const i = argv.indexOf('--' + n); return i >= 0 && i + 1 < argv.length ? argv[i + 1] : d; };
const CONC = Number(opt('conc', '24'));
const FROM = Number(opt('from', '0'));
const TO = Number(opt('to', '9486'));
const EXPECT_APP_SHA = '85d7aa842841e0106cff9e216fcf30910d533312155aa36afe1463d24b56b97e';
const sha256 = (b) => crypto.createHash('sha256').update(b).digest('hex');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const stamp = () => new Date().toISOString();
const logLine = (s) => { const l = stamp() + ' ' + s; console.log(l); try { fs.appendFileSync(LOGF, l + '\n'); } catch (_) {} };
const shaFile = (p) => sha256(fs.readFileSync(p));

if (shaFile(path.join(GUI, 'public', 'app.js')) !== EXPECT_APP_SHA) { console.error('production app.js sha mismatch; abort'); process.exit(1); }
const serverSha = shaFile(path.join(GUI, 'server.mjs'));
const timelineSha = shaFile(path.join(GUI, 'data', 'timeline.json'));

// resume: read existing manifest
const done = new Map();
if (fs.existsSync(MANIFEST)) {
  for (const line of fs.readFileSync(MANIFEST, 'utf8').split('\n')) {
    if (!line.trim()) continue;
    try { const r = JSON.parse(line); if (r && Number.isInteger(r.i) && fs.existsSync(path.join(CACHE, r.i + '.json.gz'))) done.set(r.i, r); } catch (_) {}
  }
}
const todo = []; for (let i = FROM; i <= TO; i++) if (!done.has(i)) todo.push(i);
logLine(`CAPTURE start from=${FROM} to=${TO} conc=${CONC} already=${done.size} todo=${todo.length} serverSha=${serverSha.slice(0, 12)} timelineSha=${timelineSha.slice(0, 12)}`);

const upstream = spawn(process.execPath, ['--max-old-space-size=320', path.join(GUI, 'server.mjs'), '--port', '0'], { cwd: GUI, stdio: ['ignore', 'pipe', 'pipe'], env: { ...process.env, TMP, TMPDIR: TMP } });
let upLog = '';
upstream.stdout.on('data', (d) => { upLog += d.toString(); });
upstream.stderr.on('data', (d) => { upLog += d.toString(); });
let upPort = 0;
for (let t = 0; t < 150; t++) { const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(upLog); if (m) { upPort = Number(m[1]); break; } await sleep(100); }
if (!upPort) { console.error('upstream did not start: ' + upLog.slice(0, 500)); try { upstream.kill('SIGKILL'); } catch (_) {} process.exit(1); }
logLine('upstream port ' + upPort + ' pid ' + upstream.pid);

function getFrame(i) {
  return new Promise((resolve, reject) => {
    const req = http.get({ host: '127.0.0.1', port: upPort, path: '/api/frame?i=' + i, agent: false, headers: { 'accept-encoding': 'identity' } }, (res) => {
      const chunks = []; res.on('data', (c) => chunks.push(c));
      res.on('end', () => resolve({ status: res.statusCode, ct: String(res.headers['content-type'] || ''), buf: Buffer.concat(chunks) }));
    });
    req.setTimeout(30000, () => { try { req.destroy(new Error('timeout')); } catch (_) {} });
    req.on('error', reject);
  });
}

async function one(i) {
  let lastErr = '';
  for (let attempt = 1; attempt <= 4; attempt++) {
    try {
      const t0 = Date.now();
      const r = await getFrame(i);
      if (r.status !== 200) { lastErr = 'status ' + r.status; await sleep(300 * attempt); continue; }
      const obj = JSON.parse(r.buf.toString('utf8'));
      if (obj.frame !== i || typeof obj.timeMs !== 'number' || !Array.isArray(obj.rows) || obj.block === undefined) { lastErr = 'shape mismatch frame=' + obj.frame; await sleep(200 * attempt); continue; }
      const rawSha = sha256(r.buf);
      const gz = zlib.gzipSync(r.buf, { level: 5 });
      const file = path.join(CACHE, i + '.json.gz');
      fs.writeFileSync(file + '.tmp', gz); fs.renameSync(file + '.tmp', file);
      const rec = { i, rawBytes: r.buf.length, gzBytes: gz.length, rawSha256: rawSha, rows: obj.rows.length, block: obj.block, fetchMs: Date.now() - t0, serverMs: obj.serverMs ?? null, capturedAt: stamp(), attempt };
      fs.appendFileSync(MANIFEST, JSON.stringify(rec) + '\n');
      done.set(i, rec);
      return rec;
    } catch (e) { lastErr = String(e && e.message || e); await sleep(200 * attempt); }
  }
  throw new Error('frame ' + i + ' failed: ' + lastErr);
}

let next = 0, ok = 0, fail = 0; const tStart = Date.now(); let lastLog = 0;
async function worker() {
  while (true) {
    const k = next++; if (k >= todo.length) return;
    const i = todo[k];
    try { await one(i); ok++; }
    catch (e) { fail++; logLine('FAIL ' + String(e.message || e).slice(0, 300)); }
    if (done.size % 100 === 0 && Date.now() - lastLog > 1500) {
      lastLog = Date.now(); const el = (Date.now() - tStart) / 1000; const rate = ok / Math.max(el, 0.001);
      logLine(`PROGRESS captured=${done.size} thisRun=${ok} fail=${fail} elapsed=${el.toFixed(0)}s rate=${rate.toFixed(2)}/s eta=${((todo.length - ok) / Math.max(rate, 0.001)).toFixed(0)}s gzMB=${(Array.from(done.values()).reduce((a, r) => a + r.gzBytes, 0) / 1048576).toFixed(0)} heapMB=${(process.memoryUsage().rss / 1048576).toFixed(0)}`);
    }
  }
}
await Promise.all(Array.from({ length: CONC }, () => worker()));
const el = (Date.now() - tStart) / 1000;
logLine(`CAPTURE workers done ok=${ok} fail=${fail} elapsed=${el.toFixed(0)}s rate=${(ok / Math.max(el, 0.001)).toFixed(2)}/s totalEntries=${done.size}`);

// index.json for the transport proxy (byIndex: i -> sizes/sha)
const byIndex = {}; let rawTotal = 0, gzTotal = 0;
for (const [i, r] of done) { byIndex[i] = { rawBytes: r.rawBytes, gzBytes: r.gzBytes, rawSha256: r.rawSha256 }; rawTotal += r.rawBytes; gzTotal += r.gzBytes; }
const index = { schema: 'aoe-w5-r21-frames-cache/1', generatedAt: stamp(), range: [FROM, TO], entries: done.size, byIndex, totals: { rawBytes: rawTotal, gzBytes: gzTotal }, source: 'fresh private read-only server.mjs /api/frame?i=N (ephemeral port 0) captured with bounded concurrency', serverSha256: serverSha, timelineSha256: timelineSha, appSha256AtCapture: EXPECT_APP_SHA, concurrency: CONC, caveat: 'pure function of i except diagnostic serverMs (unused by app.js); transport-only adapter, not performance evidence', log: LOGF };
fs.writeFileSync(path.join(CACHE, 'index.json'), JSON.stringify(index));

try { upstream.kill('SIGKILL'); } catch (_) {}
for (let t = 0; t < 50 && upstream.exitCode === null && upstream.signalCode === null; t++) await sleep(100);
logLine(`CAPTURE index written entries=${done.size} rawMB=${(rawTotal / 1048576).toFixed(1)} gzMB=${(gzTotal / 1048576).toFixed(1)} upstreamExited=${upstream.exitCode !== null || upstream.signalCode !== null}`);
process.exit(fail === 0 && done.size === (TO - FROM + 1) ? 0 : 2);
