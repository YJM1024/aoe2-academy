#!/usr/bin/env node
// game-ui v1 local server: static HUD page + on-demand GVIEW1 entity blocks.
// Reads read-only playback inputs; writes nothing except stdout. Bind 127.0.0.1 only.
// Usage: node playback/game-ui/server.mjs [--port 8788]
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import zlib from 'node:zlib';
import { fileURLToPath } from 'node:url';
import { SceneReader } from '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/server/scene-reader.mjs';

// R51 r51-audio-rt snapshot server: byte-for-byte copy of playback/game-ui/server.mjs (sha256 a235339d…) with only
// HERE/ROOT/PUBLIC re-pointed: PUBLIC = work/r51/audio-rt/snapshot (read-only copy of public/), DATA = game-ui/data (read-only).
// The static route whitelist is identical to production (app.js, css, color*, audio*, hp-window-drops.json).
const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, '..', '..', '..', '..', '..', '..'); // aoe (so ROOT/playback/scene/... resolves as in production)
const PUBLIC = path.join(HERE, '..', 'snapshot');
const DATA = path.join(HERE, '..', '..', '..', '..', 'data'); // playback/game-ui/data (read-only)
const args = process.argv.slice(2);
const portArg = args.indexOf('--port');
const PORT = portArg >= 0 ? Number(args[portArg + 1]) : 8788;
const HOST = '127.0.0.1';
const T0 = Date.now();
const readJson = (p) => JSON.parse(fs.readFileSync(p, 'utf8'));
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.wav': 'audio/wav', '.flac': 'audio/flac', '.mp3': 'audio/mpeg', '.ogg': 'audio/ogg' };

const timeline = readJson(path.join(DATA, 'timeline.json'));
const mapData = readJson(path.join(DATA, 'map.json'));
const chat = readJson(path.join(DATA, 'chat.json'));
const refs = readJson(path.join(DATA, 'reference.json'));
const meta = readJson(path.join(DATA, 'meta.json'));
const hudPlayers = readJson(path.join(DATA, 'hud-players.json'));
const names = readJson(path.join(DATA, 'names.json'));
const sprites = readJson(path.join(DATA, 'sprites.json'));

// Entity rows: GOSCENE2 actor blocks (playback/scene/samples/short-extra-fast/scene.bin) decoded by
// server/scene-reader.mjs — real per-frame rows incl. ActiveSprite spriteList[]/frame/order/offset.
// GVIEW1 is no longer used for entity rows. Player summaries come from data/hud-players.json (derive join).
const sceneDir = path.join(ROOT, 'playback', 'scene', 'samples', 'short-extra-fast');
const scene = new SceneReader(sceneDir, { cacheLimit: 1 });
const entityIds = scene.entitiesIds();
const frameTimes = timeline.frameTimes;
const stats = { frameRequests: 0, blockDecodes: 0, blockGunzips: 0, errors: 0, startedAt: new Date().toISOString() };

// ---- W1 phase 2: general visibility/fog layer (?fog=live). Pure-JS port of scene_reader.decode_visibility ----------
// Reads the same GOSCENE2 visibility blocks as playback/scene SceneLight.visibility_at(frame) (RLE keyframe per K=64
// block + per-frame changed-tile deltas), caches decoded blocks, and serves a 2-bit class grid per frame:
//   0 = unexplored, 1 = explored-not-visible, 2 = visible  (120x120 row-major, low 2 bits first -> 3600 B)
// policy=union (default): any of players 1..8 explored/visible (mask 0x1fe); policy=p1: player 1 only (mask 0x2).
// No Python callback at request time; scene.bin is read-only; volume = existing 2.90 MB visibility blocks.
const fogManifest = readJson(path.join(sceneDir, 'manifest.json'));
const FOG_TILES = (fogManifest.visibility && fogManifest.visibility.tileCount) || 14400;
const FOG_BLOCKS = fogManifest.visibilityBlocks || [];
const FOG_DATA_START = (fogManifest.scene && fogManifest.scene.dataStart) || 0;
const FOG_BLOCK_SIZE = fogManifest.visibilityBlockSize || 64;
const FOG_POLICIES = { union: 0x1fe, p1: 0x2, team1: 0x1e }; // W3-R25: team1 = players 1..4 (minimap explored mask)
const fogFd = fs.openSync(path.join(sceneDir, 'scene.bin'), 'r');
const fogStats = { requests: 0, blockDecodes: 0, blocksGunzipped: 0, cacheHits: 0, cacheSize: 0, cacheMax: 4, tiles: 0, errors: 0 };
const fogBlockCache = new Map();
function fogBlock(bi) {
  if (fogBlockCache.has(bi)) { const v = fogBlockCache.get(bi); fogBlockCache.delete(bi); fogBlockCache.set(bi, v); fogStats.cacheHits++; return v; }
  const b = FOG_BLOCKS[bi];
  if (!b) throw new Error('visibility block ' + bi + ' missing');
  const gz = Buffer.allocUnsafe(b.length);
  let off = 0;
  while (off < b.length) { const n = fs.readSync(fogFd, gz, off, b.length - off, FOG_DATA_START + b.offset + off); if (!n) throw new Error('visibility short read'); off += n; }
  const raw = zlib.gunzipSync(gz);
  fogStats.blocksGunzipped++;
  if (raw.length !== b.rawLength) throw new Error(`visibility gunzip rawLength ${raw.length} != ${b.rawLength}`);
  let p = 0;
  const u = () => { let x = 0, s = 0; for (;;) { if (p >= raw.length) throw new Error('visibility uvarint EOF'); const c = raw[p++]; x += (c & 0x7f) * 2 ** s; if (!(c & 0x80)) return x; s += 7; if (s > 63) throw new Error('visibility uvarint too long'); } };
  const u32 = () => { if (p + 4 > raw.length) throw new Error('visibility u32 EOF'); const v = raw.readUInt32LE(p); p += 4; return v; };
  const fc = u();
  if (fc === 0 || fc > 1024) throw new Error('bad visibility fc ' + fc);
  const runs = u();
  if (runs > FOG_TILES) throw new Error('visibility baseline runs ' + runs);
  const base = new Uint32Array(FOG_TILES);
  let filled = 0;
  for (let r = 0; r < runs; r++) {
    const ln = u(), v = u32();
    if (ln === 0 || filled + ln > FOG_TILES) throw new Error('bad visibility run len ' + ln);
    base.fill(v, filled, filled + ln); filled += ln;
  }
  if (filled !== FOG_TILES) throw new Error('visibility baseline len ' + filled);
  const frames = new Array(fc); frames[0] = base; let prev = base;
  for (let fi = 1; fi < fc; fi++) {
    const n = u();
    if (n > FOG_TILES) throw new Error('visibility changed count ' + n);
    const cur = prev.slice();
    for (let j = 0; j < n; j++) { const i = u(), v = u32(); if (i >= FOG_TILES) throw new Error('visibility tile index ' + i); cur[i] = v; }
    frames[fi] = cur; prev = cur;
  }
  if (p !== raw.length) throw new Error('visibility trailing ' + (raw.length - p) + ' bytes');
  if (fc !== b.endFrame - b.startFrame) throw new Error(`visibility fc ${fc} != block span ${b.endFrame - b.startFrame}`);
  fogBlockCache.set(bi, { frames });
  fogStats.blockDecodes++; fogStats.cacheSize = fogBlockCache.size;
  while (fogBlockCache.size > fogStats.cacheMax) fogBlockCache.delete(fogBlockCache.keys().next().value);
  return { frames };
}
function fogGrid(frame, policy) {
  const mask = FOG_POLICIES[policy];
  if (mask === undefined) throw new Error('bad policy');
  const bi = Math.floor(frame / FOG_BLOCK_SIZE), b = FOG_BLOCKS[bi];
  if (!b || frame < b.startFrame || frame >= b.endFrame) throw new Error('frame not covered by visibility blocks');
  const val = fogBlock(bi).frames[frame - b.startFrame];
  const out = Buffer.alloc(FOG_TILES >> 2);
  for (let i = 0; i < FOG_TILES; i++) {
    const v = val[i];
    const c = ((v & 0x7fff) & mask) ? 2 : (((v >>> 16) & 0x7fff) & mask) ? 1 : 0;
    out[i >> 2] |= c << ((i & 3) * 2);
  }
  fogStats.requests++; fogStats.tiles += FOG_TILES; fogStats.cacheSize = fogBlockCache.size;
  return out;
}

// Compact wire row: i=entity id, ix=global index, sp=ActiveSprite list [spriteId,frame,order,offsetX,offsetY].
function compactRow(index, x) {
  const id = entityIds[index];
  const row = { i: id, ix: index, m: x.masterId, o: x.ownerId, t: x.type, x: Math.round(x.worldX * 100) / 100, y: Math.round(x.worldY * 100) / 100, f: x.facet ?? 0, s: x.spriteId };
  if (x.worldZ !== null && x.worldZ !== undefined) row.z = Math.round(x.worldZ * 100) / 100;
  if (x.hpDisplay !== null && x.hpDisplay !== undefined) row.hp = Math.round(x.hpDisplay * 10) / 10;
  if (x.maxHp !== null && x.maxHp !== undefined) row.mh = x.maxHp;
  if (x.state !== null && x.state !== undefined) row.st = x.state;
  if (x.dead) row.d = 1;
  if (x.built !== null) row.b = x.built ? 1 : 0;
  if (x.buildProgress !== null && x.buildProgress !== undefined) row.bp = Math.round(x.buildProgress * 1000) / 1000;
  if (x.sprites && x.sprites.length) row.sp = x.sprites.map((a) => [a.spriteId, a.frame, a.order, a.offsetX, a.offsetY]);
  if (x.queue && x.queue.length) row.q = x.queue.map((q) => [q.unitId, q.techId, q.unitCount]);
  if (x.action) row.a = [x.action.model, x.action.fields];
  if (x.productionAction) row.pa = [x.productionAction.model, x.productionAction.fields];
  return row;
}

function framePayload(f) {
  const t0 = performance.now();
  const { bi, rows } = scene.rowsAtInternal(f);
  stats.blockDecodes = scene.stats.blockDecodes;
  stats.blockGunzips = scene.stats.blocksGunzipped;
  return {
    frame: f, timeMs: frameTimes[f], block: bi,
    rows: rows.map(({ index, row }) => compactRow(index, row)),
    world: hudPlayers.frames[f]?.w || null,
    serverMs: Math.round((performance.now() - t0) * 10) / 10,
  };
}

function send(res, code, body, type = 'text/plain; charset=utf-8') {
  res.writeHead(code, { 'Content-Type': type, 'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff' });
  res.end(body);
}
function serveFile(res, file, allowMissing = false) {
  fs.readFile(file, (err, buf) => {
    if (err) { if (allowMissing) return send(res, 404, 'not found'); return send(res, 404, 'not found'); }
    const ext = path.extname(file).toLowerCase();
    res.writeHead(200, { 'Content-Type': MIME[ext] || 'application/octet-stream', 'Cache-Control': 'no-cache', 'X-Content-Type-Options': 'nosniff' });
    res.end(buf);
  });
}
function safeJoin(base, rel) {
  const p = path.resolve(base, rel);
  if (p !== base && !p.startsWith(base + path.sep)) return null;
  return p;
}
const ALLOWED_DATA = new Set(['timeline.json', 'camera.json', 'reference-cameras.json', 'map.json', 'chat.json', 'reference.json', 'meta.json', 'hud-players.json', 'hud-extra.json', 'names.json', 'sprites.json', 'hud-layout.json', 'world-sprites.json', 'masters-mini.json', 'logs.json', 'sample-by-pict.json', 'font-msdf-mini.json', 'font-msdf-mini.png', 'ui-fonts.json', 'lite-frame-masks.json']);

const server = http.createServer(async (req, res) => {
  try {
    const u = new URL(req.url, `http://${HOST}:${PORT}`);
    const p = decodeURIComponent(u.pathname);
    if (req.method !== 'GET' && req.method !== 'HEAD') return send(res, 405, 'method not allowed');
    if (p === '/' || p === '/index.html') return serveFile(res, path.join(PUBLIC, 'index.html'));
    if (p === '/api/health') return send(res, 200, JSON.stringify({ ok: true, service: 'aoe-game-ui', version: '1.0.0', frames: frameTimes.length, uptimeMs: Date.now() - T0, stats }), 'application/json; charset=utf-8');
    if (p === '/api/meta') return send(res, 200, JSON.stringify({ meta, stats, frameCount: frameTimes.length, firstMs: frameTimes[0], lastMs: frameTimes[frameTimes.length - 1], chatEntries: chat.entries.length, refs: refs.refs, sprites: { samples: Object.keys(sprites.samples).length, match: Object.keys(sprites.match).length } }), 'application/json; charset=utf-8');
    if (p === '/api/frame') {
      const f = Number(u.searchParams.get('i'));
      if (!Number.isInteger(f) || f < 0 || f >= frameTimes.length) return send(res, 400, JSON.stringify({ error: 'frame out of range' }), 'application/json; charset=utf-8');
      stats.frameRequests++;
      const payload = framePayload(f);
      return send(res, 200, JSON.stringify(payload), 'application/json; charset=utf-8');
    }
    if (p === '/api/visibility') {
      const f = Number(u.searchParams.get('frame'));
      if (!Number.isInteger(f) || f < 0 || f >= frameTimes.length) return send(res, 400, JSON.stringify({ error: 'frame out of range' }), 'application/json; charset=utf-8');
      const policy = u.searchParams.get('policy') || 'union';
      if (!Object.prototype.hasOwnProperty.call(FOG_POLICIES, policy)) return send(res, 400, JSON.stringify({ error: 'policy must be union|p1' }), 'application/json; charset=utf-8');
      let grid;
      try { grid = fogGrid(f, policy); } catch (e) { fogStats.errors++; stats.errors++; console.error('[fog]', e.message); return send(res, 500, JSON.stringify({ error: e.message }), 'application/json; charset=utf-8'); }
      res.writeHead(200, { 'Content-Type': 'application/octet-stream', 'Content-Length': grid.length, 'Cache-Control': 'public, max-age=86400', 'X-Fog-Frame': String(f), 'X-Fog-Policy': policy, 'X-Fog-Format': '2bit-120x120-rowmajor-low2-first', 'X-Content-Type-Options': 'nosniff' });
      return res.end(req.method === 'HEAD' ? undefined : grid);
    }
    if (p.startsWith('/data/')) {
      const name = p.slice('/data/'.length);
      if (name.startsWith('assetpack/') || name.startsWith('terrain/') || name.startsWith('end/')) { const f = safeJoin(DATA, name); return f ? serveFile(res, f) : send(res, 400, 'bad path'); }
      if (!ALLOWED_DATA.has(name)) return send(res, 404, 'not found');
      return serveFile(res, path.join(DATA, name));
    }
    if (p.startsWith('/assetpack/')) {
      const f = safeJoin(path.join(ROOT, 'playback', 'assetpack'), p.slice('/assetpack/'.length));
      return f ? serveFile(res, f) : send(res, 400, 'bad path');
    }
    if (p.startsWith('/assetpack-lite/')) {
      const f = safeJoin(path.join(ROOT, 'playback', 'assetpack-lite'), p.slice('/assetpack-lite/'.length));
      return f ? serveFile(res, f) : send(res, 400, 'bad path');
    }
    // t88 lite single-mask layers: read-only overlay pack built by asset-research under playback/renderpack
    // (layers-lite-mask manifest + L8 player masks + 1/4-res shadows). Never written by game-ui.
    if (p.startsWith('/renderpack/')) {
      const f = safeJoin(path.join(ROOT, 'playback', 'renderpack'), p.slice('/renderpack/'.length));
      return f ? serveFile(res, f) : send(res, 400, 'bad path');
    }
    // t81 final-stats overlay: read-only view of the ui-review stats asset pack (photos/statics are not copied into game-ui).
    if (p.startsWith('/stats-assets/')) {
      const f = safeJoin(path.join(ROOT, 'playback', 'ui-review', 'stats-assets'), p.slice('/stats-assets/'.length));
      return f ? serveFile(res, f) : send(res, 400, 'bad path');
    }
    // t89 end prompt: read-only view of the ui-review end-asset pack (originals not copied).
    if (p.startsWith('/end-assets/')) {
      const f = safeJoin(path.join(ROOT, 'playback', 'ui-review', 'end-assets'), p.slice('/end-assets/'.length));
      return f ? serveFile(res, f) : send(res, 400, 'bad path');
    }
    // t90 music preview: read-only WAV/JSON from playback/audio/round2/web (PREVIEW; world times approximate; NOT 1:1).
    // <audio> needs HTTP Range/206 for seeking; stream from disk (never buffer the file in memory). No Range header (e.g. Audio() initial probe) -> 200 + Accept-Ranges.
    if (p.startsWith('/audio-web/')) {
      const f = safeJoin(path.join(ROOT, 'playback', 'audio', 'round2', 'web'), p.slice('/audio-web/'.length));
      if (!f) return send(res, 400, 'bad path');
      let st; try { st = fs.statSync(f); } catch (_) { return send(res, 404, 'not found'); }
      if (!st.isFile()) return send(res, 404, 'not found');
      const type = f.toLowerCase().endsWith('.json') ? 'application/json; charset=utf-8' : 'audio/wav';
      const baseHeaders = { 'Content-Type': type, 'Accept-Ranges': 'bytes', 'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff' };
      const rng = req.headers.range;
      if (rng) {
        const m = /^bytes=(\d*)-(\d*)$/.exec(String(rng).trim());
        if (!m) { res.writeHead(416, { 'Content-Range': 'bytes */' + st.size }); return res.end(); }
        let start, end;
        if (m[1] === '') { const n = Number(m[2]); start = Math.max(0, st.size - n); end = st.size - 1; }
        else { start = Number(m[1]); end = m[2] === '' ? st.size - 1 : Math.min(Number(m[2]), st.size - 1); }
        if (!Number.isFinite(start) || !Number.isFinite(end) || start > end || start >= st.size) { res.writeHead(416, { 'Content-Range': 'bytes */' + st.size }); return res.end(); }
        res.writeHead(206, { ...baseHeaders, 'Content-Length': end - start + 1, 'Content-Range': 'bytes ' + start + '-' + end + '/' + st.size });
        if (req.method === 'HEAD') return res.end();
        fs.createReadStream(f, { start, end }).pipe(res); return;
      }
      res.writeHead(200, { ...baseHeaders, 'Content-Length': st.size });
      if (req.method === 'HEAD') return res.end();
      fs.createReadStream(f).pipe(res); return;
    }
    if (p.startsWith('/ui/')) {
      const f = safeJoin(path.join(ROOT, 'playback', 'ui', 'extracted', 'materials'), p.slice('/ui/'.length));
      return f ? serveFile(res, f) : send(res, 400, 'bad path');
    }
    // t80: game-ui-owned CivAfri panel copies (from widgetui/textures/ingame/panels/AFRI) + civ techtree emblems.
    // Kept outside the frozen playback/ui extracted pack so CivAsia stays available unchanged at /ui/.
    if (p.startsWith('/ui-afri/')) {
      const f = safeJoin(path.join(DATA, 'ui-afri'), p.slice('/ui-afri/'.length));
      return f ? serveFile(res, f) : send(res, 400, 'bad path');
    }
    if (p.startsWith('/sprites/')) {
      const f = safeJoin(path.join(ROOT, 'playback', 'web'), p.slice('/sprites/'.length));
      return f ? serveFile(res, f) : send(res, 400, 'bad path');
    }
    if (p.startsWith('/ref/')) {
      const f = safeJoin(path.join(ROOT, 'playback', 'reference', 'game'), p.slice('/ref/'.length));
      return f ? serveFile(res, f) : send(res, 400, 'bad path');
    }
    if (p.startsWith('/assets/')) {
      const f = safeJoin(path.join(ROOT, 'playback', 'assets', 'extracted'), p.slice('/assets/'.length));
      return f ? serveFile(res, f) : send(res, 400, 'bad path');
    }
    if (p === '/app.js' || p === '/app.css' || p === '/hud.css' || p === '/ui-fonts.js' || p === '/colorpipe.js' || p === '/colorpresets.json' || p === '/audio-music.js' || p === '/audio-music-data.js' || p === '/audio-sfx.js' || p === '/audio-voice.js' || p === '/colorlight.js' || p === '/colorcompose.js' || p === '/audio-game-music.js' || p === '/audio-sfx-events.js' || p === '/audio-volume.js' || p === '/audio-ui-sounds.js' || p === '/hp-window-drops.json') return serveFile(res, safeJoin(PUBLIC, p.slice(1)));
    // R38: game-ui-owned original player-colour icons (rank block of the right-hand player list). Flat
    // directory only: exactly player_<colour>.png, no subdirectories, no traversal, no other extensions.
    if (p.startsWith('/ui-player/')) {
      const name = p.slice('/ui-player/'.length);
      if (!/^player_[a-z]+\.png$/.test(name)) return send(res, 400, 'bad path');
      const f = safeJoin(path.join(PUBLIC, 'ui-player'), name);
      return f ? serveFile(res, f) : send(res, 400, 'bad path');
    }
    if (p.startsWith('/audio/')) { const f = safeJoin(path.join(PUBLIC, 'audio'), p.slice('/audio/'.length)); return f ? serveFile(res, f) : send(res, 400, 'bad path'); } // R30: public audio (sfx/music/voice) and data manifests
    if (p.startsWith('/mainmenu/')) { const f = safeJoin(path.join(PUBLIC, 'mainmenu'), p.slice('/mainmenu/'.length)); return f ? serveFile(res, f) : send(res, 400, 'bad path'); } // w3-r25-menu-default: original UI textures (local copy, read-only)
    // W3: read-only view of the original extracted font atlas pages (no copies in game-ui).
    if (p.startsWith('/uifonts/')) {
      const f = safeJoin(path.join(ROOT, 'playback', 'ui', 'extracted', 'fonts'), p.slice('/uifonts/'.length));
      return f ? serveFile(res, f) : send(res, 400, 'bad path');
    }
    return send(res, 404, 'not found');
  } catch (e) {
    stats.errors++;
    console.error('[error]', e?.stack || e);
    send(res, 500, 'internal error: ' + (e?.message || e));
  }
});
server.listen(PORT, HOST, () => {
  const addr = server.address();
  console.log(`aoe-game-ui v1 listening on http://${HOST}:${addr.port}/`);
  console.log(`read-only inputs: scene actor blocks=${path.join(sceneDir, 'scene.bin')} (${scene.fileSize} B, fd-sliced reads, cacheLimit=${scene.cacheLimit}); players cache=${path.join(DATA, 'hud-players.json')}; world sprites=${path.join(DATA, 'world-sprites.json')}`);
  console.log(`scene header/sections validated; entity table=${entityIds.length}; rows source=GOSCENE2 actor blocks (no GVIEW1 rows)`);
  console.log(`frames=${frameTimes.length} ${frameTimes[0]}..${frameTimes[frameTimes.length - 1]} ms ; chat=${chat.entries.length} ; sprite samples=${Object.keys(sprites.samples).length} ; matched spriteIds=${Object.keys(sprites.match).length}`);
  console.log('Ctrl+C to stop; single local instance; no external network.');
});
process.on('SIGINT', () => { server.close(() => process.exit(0)); });
process.on('SIGTERM', () => { server.close(() => process.exit(0)); });
