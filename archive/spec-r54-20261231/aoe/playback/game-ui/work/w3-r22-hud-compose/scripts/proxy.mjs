// W3-R22-HUD-COMPOSE: loopback accelerator in front of the READ-ONLY isolated server (54522 -> 54523).
// The environment's loopback throughput is ~125 KB/s per connection (measured on a trivial Node server),
// so boot (20 MB hud-players.json + app.js + assets) would otherwise take minutes. This proxy only
// GET-forwards to the isolated server, gzip-compresses text/JSON responses and caches them in memory.
import http from 'node:http'; import zlib from 'node:zlib';
const ORIGIN = process.env.W3_PROXY_ORIGIN || 'http://127.0.0.1:54522';
const PORT = Number(process.env.W3_PROXY_PORT || 54523);
const GZ = /^(text\/|application\/(json|javascript|xml)|image\/svg)/i;
const cache = new Map(); const inflight = new Map(); let cacheBytes = 0; const CACHE_MAX = 512 * 1024 * 1024;
const stats = { hits: 0, misses: 0, bytesRaw: 0, bytesWire: 0, errors: 0 };
function fetchUp(url) {
  return new Promise((resolve, reject) => {
    const rq = http.get(ORIGIN + url, { headers: { 'accept-encoding': 'identity' } }, (resp) => {
      const chunks = []; resp.on('data', (c) => chunks.push(c)); resp.on('end', () => resolve({ status: resp.statusCode, headers: resp.headers, buf: Buffer.concat(chunks) })); resp.on('error', reject);
    });
    rq.on('error', reject); rq.setTimeout(600000, () => rq.destroy(new Error('upstream timeout')));
  });
}
const server = http.createServer(async (req, res) => {
  try {
    if (req.method !== 'GET' && req.method !== 'HEAD') { res.writeHead(405); res.end('read-only accelerator'); return; }
    if (req.url === '/__proxy_stats') { res.writeHead(200, { 'content-type': 'application/json' }); res.end(JSON.stringify({ ...stats, cacheEntries: cache.size, cacheBytes, inflight: inflight.size })); return; }
    const key = req.url;
    let ent = cache.get(key);
    if (ent) stats.hits++;
    else {
      stats.misses++;
      let p = inflight.get(key);
      if (!p) { p = fetchUp(key).finally(() => inflight.delete(key)); inflight.set(key, p); }
      const up = await p;
      const ct = up.headers['content-type'] || '';
      const canCache = up.status === 200 && !key.startsWith('/api/');
      const gz = GZ.test(ct) && up.buf.length > 1024 ? zlib.gzipSync(up.buf, { level: 5 }) : null;
      const hdrs = { 'content-type': ct, 'cache-control': 'no-cache', 'x-accelerator': 'w3-r22' };
      if (up.headers['x-fog-frame']) hdrs['x-fog-frame'] = up.headers['x-fog-frame'];
      if (gz) hdrs['content-encoding'] = 'gzip';
      hdrs['content-length'] = String(gz ? gz.length : up.buf.length);
      ent = { status: up.status, headers: hdrs, gz, buf: up.buf };
      if (canCache) { if (cacheBytes + ent.buf.length < CACHE_MAX) { cache.set(key, ent); cacheBytes += ent.buf.length; } else { cache.set(key, ent); } }
    }
    stats.bytesRaw += ent.buf.length;
    const accepts = /\bgzip\b/.test(req.headers['accept-encoding'] || '');
    const body = ent.gz && accepts ? ent.gz : ent.buf;
    stats.bytesWire += body.length;
    res.writeHead(ent.status, ent.headers);
    if (req.method === 'HEAD') res.end(); else res.end(body);
  } catch (e) { stats.errors++; res.writeHead(502, { 'content-type': 'text/plain' }); res.end('accelerator error: ' + (e && e.message)); }
});
server.listen(PORT, '127.0.0.1', () => console.log('w3-r22 accelerator listening on http://127.0.0.1:' + PORT + ' -> ' + ORIGIN));
