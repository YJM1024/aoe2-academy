#!/usr/bin/env node
// W1-FOG-FAST candidate preview server: serves ONLY the work-dir candidate app.js + snapshot shell,
// proxies every other path (API, ui/, data/) to the already-running read-only production server.
// Usage: node serve-candidate.mjs [port=54431] [upstream=http://127.0.0.1:54420] [app=variants/fog-fast.js]
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const DIR = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const PORT = +(process.argv[2] || 54431), UP = process.argv[3] || 'http://127.0.0.1:54420';
const APPF = path.resolve(DIR, process.argv[4] || 'variants/fog-fast.js');
const SNAP = path.join(DIR, 'snapshot');
const MIME = { '.js': 'text/javascript; charset=utf-8', '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json', '.png': 'image/png', '.svg': 'image/svg+xml', '.ico': 'image/x-icon' };
const STATIC = { '/app.js': APPF, '/app.css': path.join(SNAP, 'app.css'), '/ui-fonts.js': path.join(SNAP, 'ui-fonts.js'), '/': path.join(SNAP, 'index.html'), '/index.html': path.join(SNAP, 'index.html') };
const srv = http.createServer(async (req, res) => {
  try {
    const u = new URL(req.url, 'http://x');
    if (req.method === 'GET' && STATIC[u.pathname]) {
      const buf = fs.readFileSync(STATIC[u.pathname]);
      res.writeHead(200, { 'content-type': MIME[path.extname(STATIC[u.pathname])] || 'application/octet-stream', 'cache-control': 'no-store', 'content-length': buf.length }); res.end(buf); return;
    }
    const chunks = []; for await (const c of req) chunks.push(c);
    const up = await fetch(UP + req.url, { method: req.method, headers: { ...(req.headers.host ? {} : {}), accept: req.headers.accept || '*/*', 'content-type': req.headers['content-type'] || 'application/octet-stream' }, body: ['GET', 'HEAD'].includes(req.method) ? undefined : Buffer.concat(chunks) });
    res.writeHead(up.status, { 'content-type': up.headers.get('content-type') || 'application/octet-stream', 'cache-control': 'no-store' });
    res.end(Buffer.from(await up.arrayBuffer()));
  } catch (e) { res.writeHead(502, { 'content-type': 'text/plain' }); res.end('candidate proxy error: ' + e.message); }
});
srv.listen(PORT, '127.0.0.1', () => console.log(`[serve-candidate] http://127.0.0.1:${PORT}/ app=${path.basename(APPF)} upstream=${UP}`));
