// W4-R15 real-time audio probe server (independent isolation experiment; production untouched).
// Serves probe pages + the read-only production audio-engine.js/manifest/WAVs and records POSTed results.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(HERE, '..');
const GAMEUI = path.resolve(WORK, '..', '..');
const PUBLIC = path.join(GAMEUI, 'public');
const BGM = path.resolve(GAMEUI, '..', 'audio', 'round2', 'web');
const EVIDENCE = path.join(WORK, 'evidence');
const PORT = Number(process.env.PORT || 8787);

const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.json': 'application/json; charset=utf-8', '.wav': 'audio/wav', '.md': 'text/plain; charset=utf-8' };

function safeJoin(root, rel) {
  const abs = path.resolve(root, '.' + path.posix.normalize('/' + rel));
  if (!abs.startsWith(root + path.sep) && abs !== root) return null;
  return abs;
}

function sendFile(res, abs) {
  if (!abs || !fs.existsSync(abs) || !fs.statSync(abs).isFile()) { res.writeHead(404); res.end('not found'); return; }
  const st = fs.statSync(abs);
  res.writeHead(200, { 'Content-Type': MIME[path.extname(abs)] || 'application/octet-stream', 'Content-Length': st.size, 'Cache-Control': 'no-store' });
  fs.createReadStream(abs).pipe(res);
}

const server = http.createServer((req, res) => {
  const u = new URL(req.url, `http://127.0.0.1:${PORT}`);
  const p = decodeURIComponent(u.pathname);
  if (req.method === 'POST' && p === '/__result') {
    const label = (u.searchParams.get('label') || 'result').replace(/[^A-Za-z0-9_.-]/g, '_');
    const chunks = [];
    let size = 0;
    req.on('data', (c) => { size += c.length; if (size > 20 * 1024 * 1024) { req.destroy(); return; } chunks.push(c); });
    req.on('end', () => {
      try {
        const body = Buffer.concat(chunks).toString('utf8');
        JSON.parse(body); // validate
        fs.mkdirSync(EVIDENCE, { recursive: true });
        const out = path.join(EVIDENCE, label + '.json');
        fs.writeFileSync(out, body + '\n');
        res.writeHead(200, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({ ok: true, bytes: body.length, out }));
        process.stdout.write(`[srv] result ${label} ${body.length} bytes ${new Date().toISOString()}\n`);
      } catch (e) { res.writeHead(400); res.end(String(e)); }
    });
    return;
  }
  if (req.method === 'GET' && p === '/__ping') { res.writeHead(200); res.end('pong'); return; }
  if (req.method === 'GET' && p === '/' ) { res.writeHead(200, { 'Content-Type': 'text/plain' }); res.end('w4-r15 probe server\n/probe/clock.html\n/probe/playback.html\n'); return; }
  if (p.startsWith('/probe/')) return sendFile(res, safeJoin(HERE, p.slice('/probe/'.length)));
  if (p === '/audio-engine.js') return sendFile(res, path.join(PUBLIC, 'audio-engine.js'));
  if (p.startsWith('/audio/')) return sendFile(res, safeJoin(path.join(PUBLIC, 'audio'), p.slice('/audio/'.length)));
  if (p.startsWith('/audio-web/')) return sendFile(res, safeJoin(BGM, p.slice('/audio-web/'.length)));
  res.writeHead(404); res.end('not found');
});
server.listen(PORT, '127.0.0.1', () => process.stdout.write(`[srv] listening 127.0.0.1:${PORT} public=${PUBLIC} bgm=${BGM}\n`));
