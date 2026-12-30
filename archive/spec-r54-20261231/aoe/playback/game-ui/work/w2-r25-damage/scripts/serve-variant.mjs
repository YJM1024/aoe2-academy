#!/usr/bin/env node
// R25 damage rebase preview: frozen R24 shell (variants/shell) + candidate app.js; everything else proxied to live :54420 (read-only GET).
// Usage: node scripts/serve-variant.mjs [port=54500] [app=variants/candidate-app.js] [upstream=http://127.0.0.1:54420]
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const DIR = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const PORT = +(process.argv[2] || 54500), APPF = path.resolve(DIR, process.argv[3] || 'variants/candidate-app.js'), UP = process.argv[4] || 'http://127.0.0.1:54420';
const SH = path.join(DIR, 'variants/shell');
const MIME = { '.js': 'text/javascript; charset=utf-8', '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json', '.png': 'image/png', '.svg': 'image/svg+xml', '.ico': 'image/x-icon' };
const map = { '/': path.join(SH, 'index.html'), '/index.html': path.join(SH, 'index.html'), '/app.css': path.join(SH, 'app.css'), '/ui-fonts.js': path.join(SH, 'ui-fonts.js'), '/app.js': APPF };
const srv = http.createServer(async (req, res) => {
  try {
    const u = new URL(req.url, 'http://x');
    if (req.method === 'GET' && map[u.pathname]) {
      const f = map[u.pathname]; const buf = fs.readFileSync(f);
      res.writeHead(200, { 'content-type': MIME[path.extname(f)] || 'application/octet-stream', 'cache-control': 'no-store', 'content-length': buf.length }); res.end(buf); return;
    }
    const chunks = []; for await (const c of req) chunks.push(c);
    const up = await fetch(UP + req.url, { method: req.method, headers: { accept: req.headers.accept || '*/*', 'content-type': req.headers['content-type'] || 'application/octet-stream' }, body: ['GET', 'HEAD'].includes(req.method) ? undefined : Buffer.concat(chunks) });
    res.writeHead(up.status, { 'content-type': up.headers.get('content-type') || 'application/octet-stream', 'cache-control': 'no-store' });
    res.end(Buffer.from(await up.arrayBuffer()));
  } catch (e) { res.writeHead(502, { 'content-type': 'text/plain' }); res.end('variant proxy error: ' + e.message); }
});
srv.listen(PORT, '127.0.0.1', () => console.log(`[serve-variant] http://127.0.0.1:${PORT}/ app=${path.basename(APPF)} upstream=${UP}`));
