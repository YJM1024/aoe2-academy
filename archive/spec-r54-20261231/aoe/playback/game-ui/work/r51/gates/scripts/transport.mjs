// W5-R21 transport adapter: loopback gzip static proxy in front of a private ephemeral game-ui upstream server.
// Why: this host's raw loopback to the Node game-ui server is throttled (~100 KB/s measured 2026-12-23), while the
// gzip/static loopback proxy used by R19 anchors/bench boots the page in seconds. Read-only: serves the same bytes
// from disk (or the explicit `app` override), only content-encoding differs. All transport counters are recorded
// separately from behavior results; timing is never treated as performance evidence.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';
import crypto from 'node:crypto';
function require_sha(b) { return crypto.createHash('sha256').update(b).digest('hex'); }

export function staticRoots(GUI) {
  const REPO = path.resolve(GUI, '..', '..');
  return [
    ['/data/', path.join(GUI, 'data')],
    ['/assetpack/', path.join(REPO, 'playback', 'assetpack')],
    ['/assetpack-lite/', path.join(REPO, 'playback', 'assetpack-lite')],
    ['/renderpack/', path.join(REPO, 'playback', 'renderpack')],
    ['/stats-assets/', path.join(REPO, 'playback', 'ui-review', 'stats-assets')],
    ['/end-assets/', path.join(REPO, 'playback', 'ui-review', 'end-assets')],
    ['/ui/', path.join(REPO, 'playback', 'ui', 'extracted', 'materials')],
    ['/ui-afri/', path.join(GUI, 'data', 'ui-afri')],
    ['/sprites/', path.join(REPO, 'playback', 'web')],
    ['/ref/', path.join(REPO, 'playback', 'reference', 'game')],
    ['/assets/', path.join(REPO, 'playback', 'assets', 'extracted')],
    ['/uifonts/', path.join(REPO, 'playback', 'ui', 'extracted', 'fonts')],
  ];
}

export const MIME2 = { '.json': 'application/json; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.html': 'text/html; charset=utf-8', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.gif': 'image/gif', '.bin': 'application/octet-stream', '.ttf': 'font/ttf', '.woff': 'font/woff', '.woff2': 'font/woff2', '.mp3': 'audio/mpeg', '.ogg': 'audio/ogg', '.wav': 'audio/wav', '.webm': 'video/webm', '.mp4': 'video/mp4', '.txt': 'text/plain; charset=utf-8', '.ico': 'image/x-icon' };
export const GZ_EXT = new Set(['.json', '.js', '.mjs', '.css', '.html', '.svg', '.txt', '.ttf', '.woff', '.woff2']);


// R21 transport-only workaround: this host's loopback stalls ~2s on large single res.end writes but
// streams small chunked writes promptly. Same bytes, same headers; only write granularity changes.
function sendChunked(res, buf, chunk = 8192) {
  return new Promise((resolve) => {
    let off = 0;
    const pump = () => {
      if (off >= buf.length) { res.end(); return resolve(); }
      const end = Math.min(off + chunk, buf.length);
      const ok = res.write(buf.subarray(off, end));
      off = end;
      if (!ok) res.once('drain', pump); else setImmediate(pump);
    };
    pump();
  });
}

export async function startTransport({ GUI, upPort, app, snap, roots, onError, frameCache }) {
  const STATIC_ROOTS = roots || staticRoots(GUI);
  const transport = { mode: 'loopback-gzip-static-proxy', staticHits: 0, staticGz: 0, staticRawBytes: 0, staticSentBytes: 0, apiForwarded: 0, apiGz: 0, apiRawBytes: 0, apiSentBytes: 0, staticMisses: [], apiErrors: [] };
  // W5-R21 optional transport-only frame cache: /api/frame?i=N is a pure function of N (server.mjs framePayload(f)),
  // so a pre-captured gzip snapshot of the JSON bytes can be served instead of the ~2s single-write loopback read.
  // Any other API (or a missing cache entry) is forwarded unchanged to the private ephemeral server.
  let frameIndex = null, frameDir = null;
  if (frameCache && frameCache.dir) {
    try {
      const idx = JSON.parse(fs.readFileSync(path.join(frameCache.dir, 'index.json'), 'utf8'));
      frameIndex = idx.byIndex || {}; frameDir = frameCache.dir;
      transport.frameCacheDir = frameDir; transport.frameCacheEntries = Object.keys(frameIndex).length;
      transport.frameCacheHits = 0; transport.frameCacheMisses = 0; transport.frameCacheRawBytes = 0; transport.frameCacheSentBytes = 0; transport.frameCacheDegraded = 0;
    } catch (e) { transport.frameCacheError = String(e && e.message || e); }
  }
  const proxy = http.createServer((req, res) => {
    const u = new URL(req.url, 'http://x');
    // Any file that exists in the snapshot directory is served from it (top-level modules such as
    // /colorpipe.js, /audio-music.js, /audio-*.js and /audio/** data). This is transport-only: it
    // never modifies the candidate, it just mirrors the snapshot the server would have served.
    let override = u.pathname === '/app.js' ? app
      : (u.pathname === '/' || u.pathname === '/index.html') ? path.join(snap, 'index.html')
      : null;
    if (!override && req.method === 'GET' && !u.pathname.startsWith('/api/')) {
      let rel = null; try { rel = decodeURIComponent(u.pathname.slice(1)); } catch (_) {}
      if (rel && !rel.includes('\0') && !rel.includes('..')) {
        const f = path.resolve(snap, rel);
        if (f.startsWith(path.resolve(snap) + path.sep) && fs.existsSync(f) && fs.statSync(f).isFile()) override = f;
      }
    }
    if (override && req.method === 'GET') {
      let body; try { body = fs.readFileSync(override); } catch (e) { res.writeHead(404); return res.end('missing ' + override); }
      if (path.basename(override) === 'hp-window-drops.json') { transport.hpwinDropsServed = (transport.hpwinDropsServed || 0) + 1; transport.hpwinDropsSha256 = require_sha(body); }
      res.writeHead(200, { 'content-type': MIME2[path.extname(override)] || 'application/octet-stream', 'content-length': body.length, 'cache-control': 'no-store', 'x-r21-source': path.basename(override) });
      return res.end(body);
    }
    if (req.method === 'GET') {
      for (const [pre, dir] of STATIC_ROOTS) {
        if (!u.pathname.startsWith(pre)) continue;
        let rel; try { rel = decodeURIComponent(u.pathname.slice(pre.length)); } catch (e) { break; }
        if (rel.includes('\0')) break;
        const file = path.resolve(dir, rel);
        if (file !== dir && !file.startsWith(dir + path.sep)) break;
        fs.stat(file, (serr, st) => {
          if (serr || !st.isFile()) { transport.staticMisses.push(u.pathname); return forward(); }
          fs.readFile(file, (err, buf) => {
            if (err) { res.writeHead(404, { 'content-type': 'text/plain' }); return res.end('not found'); }
            const ext = path.extname(file).toLowerCase();
            let body = buf; const h = { 'content-type': MIME2[ext] || 'application/octet-stream', 'cache-control': 'no-store' };
            const ae = String(req.headers['accept-encoding'] || '');
            if (GZ_EXT.has(ext) && /\bgzip\b/.test(ae) && buf.length > 512) { body = zlib.gzipSync(buf, { level: 5 }); h['content-encoding'] = 'gzip'; h['vary'] = 'Accept-Encoding'; transport.staticGz++; }
            h['content-length'] = body.length; transport.staticHits++; transport.staticRawBytes += buf.length; transport.staticSentBytes += body.length;
            res.writeHead(200, h); res.end(body);
          });
        });
        return;
      }
    }
    if (frameIndex && req.method === 'GET' && u.pathname === '/api/frame' && [...u.searchParams.keys()].length === 1 && u.searchParams.has('i')) {
      const key = u.searchParams.get('i'); const ent = Object.prototype.hasOwnProperty.call(frameIndex, key) ? frameIndex[key] : null;
      if (ent) {
        fs.readFile(path.join(frameDir, key + '.json.gz'), (err, gz) => {
          if (err) { transport.frameCacheMisses++; transport.frameCacheError = 'read ' + key + ': ' + err.message; return forward(); }
          const ae = String(req.headers['accept-encoding'] || '');
          if (/\bgzip\b/.test(ae)) {
            transport.frameCacheHits++; transport.frameCacheRawBytes += ent.rawBytes || 0; transport.frameCacheSentBytes += gz.length;
            res.writeHead(200, { 'content-type': 'application/json; charset=utf-8', 'content-encoding': 'gzip', 'vary': 'Accept-Encoding', 'cache-control': 'no-store', 'content-length': gz.length, 'x-r21-source': 'frames-cache' });
            return sendChunked(res, gz);
          }
          const raw = zlib.gunzipSync(gz);
          transport.frameCacheHits++; transport.frameCacheDegraded++; transport.frameCacheRawBytes += ent.rawBytes || 0; transport.frameCacheSentBytes += raw.length;
          res.writeHead(200, { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', 'content-length': raw.length, 'x-r21-source': 'frames-cache' });
          return sendChunked(res, raw);
        });
        return;
      }
      transport.frameCacheMisses++;
    }
    forward();
    function forward() {
      transport.apiForwarded++;
      const fwdHeaders = { ...req.headers, host: '127.0.0.1:' + upPort, 'accept-encoding': 'identity' };
      const p = http.request({ host: '127.0.0.1', port: upPort, path: req.url, method: req.method, headers: fwdHeaders }, (r) => {
        const chunks = []; r.on('data', (c) => chunks.push(c));
        r.on('end', () => {
          const b = Buffer.concat(chunks); const ct = String(r.headers['content-type'] || ''); const ae = String(req.headers['accept-encoding'] || '');
          let out = b; const h = { ...r.headers }; delete h['transfer-encoding']; delete h['connection']; delete h['content-encoding'];
          if (r.statusCode === 200 && /(json|javascript|css|text\/html|svg)/.test(ct) && /\bgzip\b/.test(ae) && b.length > 512) { out = zlib.gzipSync(b, { level: 5 }); h['content-encoding'] = 'gzip'; h['vary'] = 'Accept-Encoding'; transport.apiGz++; }
          h['content-length'] = out.length; transport.apiRawBytes += b.length; transport.apiSentBytes += out.length;
          res.writeHead(r.statusCode, h); res.end(out);
        });
      });
      p.on('error', (e) => { transport.apiErrors.push({ path: req.url, code: e.code || null, message: String(e.message || e) }); if (onError) { try { onError(req.url, e); } catch (_) {} } res.writeHead(502); res.end(String(e)); });
      p.setTimeout(120000, () => { try { p.destroy(new Error('upstream timeout')); } catch (_) {} });
      req.pipe(p);
    }
  });
  await new Promise((res, rej) => { proxy.once('error', rej); proxy.listen(0, '127.0.0.1', res); });
  const origin = 'http://127.0.0.1:' + proxy.address().port;
  return { proxy, origin, port: proxy.address().port, transport, close: () => { try { proxy.close(); proxy.closeAllConnections?.(); } catch (_) {} } };
}
