// R47-audio-mixrules headless Chrome probe (dump-dom mode): static server on loopback + Chrome --headless=new
// --dump-dom, reading the PROBE JSON left in #out by probe.html. Shared Chrome lock, temp profile removed.
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import { spawn, execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url));
const W = path.resolve(HERE, '..'); const R47 = path.resolve(W, '..');
const LOCK = path.join(R47, '.chrome-lock');
const CHROME = process.env.SMOKE_CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.json': 'application/json' };
const availMB = () => { try { const o = execFileSync('vm_stat', { encoding: 'utf8' }); const page = Number(/page size of (\d+) bytes/.exec(o)?.[1] || 16384); const g = (k) => Number(new RegExp('^' + k + ':\\s*(\\d+)', 'm').exec(o)?.[1] || 0); return (g('Pages free') + g('Pages inactive') + g('Pages purgeable') + g('Pages speculative')) * page / 1048576; } catch { return 0; } };
let released = false;
const release = () => { if (released) return; released = true; try { fs.unlinkSync(path.join(LOCK, 'owner.json')); fs.rmdirSync(LOCK); } catch {} };
let gotLock = false;
for (let i = 0; i < 30 && !gotLock; i++) { try { fs.mkdirSync(LOCK); fs.writeFileSync(path.join(LOCK, 'owner.json'), JSON.stringify({ by: 'r47-audio-mixrules', pid: process.pid })); gotLock = true; } catch (e) { if (e.code !== 'EEXIST') throw e; await sleep(8000); } }
if (!gotLock) { console.log('LOCK_BUSY'); process.exit(3); }
let server; let profileDir;
try {
  if (availMB() < 1700) throw new Error('memory gate: ' + Math.round(availMB()));
  server = http.createServer((req, res) => {
    const u = new URL(req.url, 'http://x'); const base = path.join(W, 'tmp', 'probe'); const f = path.join(base, path.normalize(u.pathname).replace(/^\/+/, ''));
    if (!f.startsWith(base) || !fs.existsSync(f)) { res.writeHead(404); res.end('nf'); return; }
    res.writeHead(200, { 'content-type': MIME[path.extname(f)] || 'application/octet-stream', 'cache-control': 'no-store' }); res.end(fs.readFileSync(f));
  });
  await new Promise((r) => server.listen(0, '127.0.0.1', r));
  const port = server.address().port;
  profileDir = path.join(W, 'tmp', 'chrome-profile-' + process.pid + '-' + Date.now()); fs.mkdirSync(profileDir, { recursive: true });
  const dom = execFileSync(CHROME, ['--headless=new', '--no-proxy-server', '--no-first-run', '--no-default-browser-check', '--autoplay-policy=no-user-gesture-required', '--user-data-dir=' + profileDir, '--virtual-time-budget=5000', '--dump-dom', 'http://127.0.0.1:' + port + '/probe.html?mixrules=1'], { encoding: 'utf8', timeout: 45000, maxBuffer: 16 * 1024 * 1024 });
  const m = /PROBE (\{.*?\})<\/pre>/s.exec(dom);
  if (!m) { console.log('NO_PROBE_OUTPUT', dom.slice(0, 1200)); process.exitCode = 1; }
  else {
    const parsed = JSON.parse(m[1]); parsed.generatedAt = new Date().toISOString();
    fs.writeFileSync(path.join(W, 'results', 'browser-probe.json'), JSON.stringify(parsed, null, 1));
    console.log(JSON.stringify(parsed, null, 1));
  }
} finally {
  try { server && server.close(); } catch {}
  await sleep(300);
  try { profileDir && fs.rmSync(profileDir, { recursive: true, force: true, maxRetries: 6, retryDelay: 300 }); } catch {}
  release();
}
