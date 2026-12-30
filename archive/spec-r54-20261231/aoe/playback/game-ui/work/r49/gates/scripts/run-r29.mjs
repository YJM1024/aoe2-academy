#!/usr/bin/env node
// R29-C3: private ephemeral game-ui upstream + loopback gzip transport serving the frozen R28-C6 snapshot,
// then the rewritten unified C3 probe (new C6 default semantics). Read-only on public/, server.mjs, data/.
import path from 'node:path';
import fs from 'node:fs';
import crypto from 'node:crypto';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { startTransport } from './transport.mjs';

for (const k of ['http_proxy', 'HTTP_PROXY', 'https_proxy', 'HTTPS_PROXY', 'all_proxy', 'ALL_PROXY', 'NODE_USE_ENV_PROXY']) delete process.env[k];
process.env.NO_PROXY = process.env.no_proxy = '127.0.0.1,localhost';

const DIR = path.dirname(fileURLToPath(import.meta.url));
const GUI = path.resolve(DIR, '..', '..', '..', '..');           // playback/game-ui
const SNAP = path.resolve(DIR, '..', 'tmp', 'snap');
const LOGS = path.join(DIR, '..', 'logs');
const RESULTS = path.join(DIR, '..', 'results');
const LOCK = path.resolve(DIR, '..', '..', '.chrome-lock');
const sha = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));


// R44: Chrome serial lock (work/r44/.chrome-lock) + memory gate (available = free+inactive+purgeable+speculative >= 1700 MB default).
import os from 'node:os';
import { execFileSync } from 'node:child_process';
const vmstat = () => { try { const out = execFileSync('vm_stat', { encoding: 'utf8' }); const page = Number(/page size of (\d+) bytes/.exec(out)?.[1] || 16384); const g = (k) => { const m = new RegExp('^' + k + ':\\s*(\\d+)', 'm').exec(out); return m ? Number(m[1]) : 0; }; const f = g('Pages free'), ina = g('Pages inactive'), pur = g('Pages purgeable'), sp = g('Pages speculative'); return { freeMB: Math.round(f * page / 1048576), availableMB: Math.round((f + ina + pur + sp) * page / 1048576) }; } catch (e) { return { error: String(e && e.message || e) }; } };
const pidAlive = (pid) => { try { process.kill(pid, 0); return true; } catch (e) { return false; } };
async function acquireLock() {
  if (process.env.R49_LOCK_HELD === '1') { console.log('[lock] held by r49-gates wrapper (R49_LOCK_HELD=1), not re-acquiring', LOCK); return { release: () => {} }; }
  fs.mkdirSync(path.dirname(LOCK), { recursive: true });
  for (let attempt = 1; attempt <= 240; attempt++) {
    try {
      fs.mkdirSync(LOCK);
      const claim = path.join(LOCK, 'owner-r44-c3.json');
      fs.writeFileSync(claim, JSON.stringify({ by: 'r44-c3', pid: process.pid, at: new Date().toISOString(), attempt }, null, 1));
      console.log('[lock] acquired', LOCK, 'attempt', attempt);
      return { release: () => { try { fs.unlinkSync(claim); } catch (_) {} try { fs.rmdirSync(LOCK); console.log('[lock] released'); } catch (e) { console.log('[lock] rmdir failed: ' + e.message); } } };
    } catch (e) {
      if (e.code !== 'EEXIST') throw e;
      // stale owner check: only stale when the recorded owner pid is gone and no other owner claim is alive
      let stale = false;
      try {
        const files = fs.readdirSync(LOCK).filter((f) => /^owner-.*\.json$/.test(f));
        const alive = [];
        for (const f of files) { try { const j = JSON.parse(fs.readFileSync(path.join(LOCK, f), 'utf8')); if (j.pid && pidAlive(j.pid)) alive.push(f); } catch (_) {} }
        if (files.length && alive.length === 0) stale = true;
      } catch (_) { stale = true; }
      if (stale) {
        console.log('[lock] stale lock (no live owner) — reclaiming attempt', attempt);
        try { for (const f of fs.readdirSync(LOCK)) fs.unlinkSync(path.join(LOCK, f)); fs.rmdirSync(LOCK); } catch (er) { console.log('[lock] reclaim failed', er.message); }
        await sleep(1500); continue;
      }
      if (attempt % 10 === 1) console.log('[lock] busy attempt', attempt, new Date().toISOString());
      await sleep(30000);
    }
  }
  throw new Error('could not acquire Chrome lock');
}
async function waitMem(minMB) {
  for (let i = 0; i < 180; i++) { const v = vmstat(); if (v.availableMB >= minMB) return v; if (i % 10 === 0) console.log('[mem] waiting available', v.availableMB, '<', minMB); await sleep(2000); }
  throw new Error('memory gate failed: available < ' + minMB + ' ' + JSON.stringify(vmstat()));
}

let server = null, upPort = 0, serverLog = '';
let lock = null;
const main = async () => {
  lock = await acquireLock();
  const MEM_MIN = Number(process.env.R44C3_MIN_AVAIL_MB || 1700);
  const mem = await waitMem(MEM_MIN);
  fs.writeFileSync(path.join(RESULTS, 'preflight' + (process.env.R44_C3_TAG ? '-' + process.env.R44_C3_TAG : '') + '.json'), JSON.stringify({ memMinMB: MEM_MIN, mem, osFreeMB: Math.round(os.freemem() / 1048576), at: new Date().toISOString() }, null, 1));
  console.log('[preflight] mem', JSON.stringify(mem), 'osFreeMB', Math.round(os.freemem() / 1048576), 'snap', SNAP);
  fs.mkdirSync(LOGS, { recursive: true });
  const snapHashes = {};
  for (const f of ['app.js', 'app.css', 'index.html', 'ui-fonts.js']) snapHashes[f] = { sha256: sha(path.join(SNAP, f)), bytes: fs.statSync(path.join(SNAP, f)).size };
  fs.writeFileSync(path.join(RESULTS, 'snapshot-hashes' + (process.env.R44_C3_TAG ? '-' + process.env.R44_C3_TAG : '') + '.json'), JSON.stringify(snapHashes, null, 1));
  server = spawn(process.execPath, ['--max-old-space-size=320', path.join(GUI, 'server.mjs'), '--port', '0'], { cwd: GUI, stdio: ['ignore', 'pipe', 'pipe'] });
  server.stdout.on('data', (d) => { serverLog += d.toString(); const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(serverLog); if (m && !upPort) upPort = Number(m[1]); });
  server.stderr.on('data', (d) => { serverLog += d.toString(); });
  for (let i = 0; i < 150 && !upPort; i++) await sleep(150);
  if (!upPort) throw new Error('upstream server did not start: ' + serverLog);
  const trErrPath = path.join(LOGS, 'r29-c3-transport-errors' + (process.env.R44_C3_TAG ? '-' + process.env.R44_C3_TAG : '') + '.jsonl');
  try { fs.rmSync(trErrPath, { force: true }); } catch (_) {}
  const tr = await startTransport({ GUI, upPort, app: path.join(SNAP, 'app.js'), snap: SNAP, onError: (url, e) => { try { fs.appendFileSync(trErrPath, JSON.stringify({ at: new Date().toISOString(), url, code: e?.code || null, message: String(e?.message || e) }) + '\n'); } catch (_) {} } });
  const origin = tr.origin;
  const expect = sha(path.join(SNAP, 'app.js'));
  fs.writeFileSync(path.join(LOGS, 'r29-c3-server.log'), serverLog);
  console.log('ORIGIN', origin, 'EXPECT', expect, 'upstreamPid', server.pid);
  const code = await new Promise((res) => {
    const ch = spawn(process.execPath, [path.join(DIR, 'probe-r29.mjs')], { cwd: DIR, stdio: 'inherit', env: { ...process.env, R29_ORIGIN: origin, R29_EXPECT_APP_SHA: expect, R29_GUI: GUI, R29_SNAP: SNAP, R29_TR_ERR: trErrPath, R44_C3_TAG: process.env.R44_C3_TAG || '' } });
    ch.on('exit', res);
  });
  try { tr.close(); } catch (_) {}
  try { server.kill('SIGKILL'); } catch (_) {}
  try { lock && lock.release(); } catch (_) {}
  process.exit(code ?? 1);
};
main().catch((e) => { console.error(e?.stack || e); try { server?.kill('SIGKILL'); } catch (_) {} try { lock && lock.release(); } catch (_) {} process.exit(1); });
