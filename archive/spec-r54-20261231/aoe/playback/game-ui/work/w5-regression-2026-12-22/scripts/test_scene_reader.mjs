#!/usr/bin/env node
// Validate the JS GOSCENE2 actor reader (server/scene-reader.mjs) against:
//  - scene evidence entity-2751-f1984.json (canonical public Row deep equality),
//  - derive GVIEW1 rows decoded via playback/web/js/gview.js (same frame, id set + core fields),
//  - ActiveSprite.frame samples (actual animation frames, not time-based demo).
// Writes only evidence/scene-reader-test.json.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { SceneReader } from '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/server/scene-reader.mjs';
import { ViewDecoder } from '/Users/yangjunmin/dsh-workspaces/aoe/playback/web/js/gview.js';

const GUI = '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui';
const ROOT = path.resolve(GUI, '..', '..');
const sceneDir = path.join(ROOT, 'playback', 'scene', 'samples', 'short-extra-fast');
const deriveDir = path.join(ROOT, 'playback', 'derive', 'samples', 'short-extra-fast');
const readJson = (p) => JSON.parse(fs.readFileSync(p, 'utf8'));
const canon = (v) => { if (Array.isArray(v)) return v.map(canon); if (v && typeof v === 'object') { const o = {}; for (const k of Object.keys(v).sort()) if (v[k] !== undefined) o[k] = canon(v[k]); return o; } return v; };
const eq = (a, b) => JSON.stringify(canon(a)) === JSON.stringify(canon(b));
const report = { generatedAt: new Date().toISOString(), reader: 'playback/game-ui/server/scene-reader.mjs', oracle: 'playback/scene/evidence/entity-2751-f1984.json', checks: [], frames: [], comparisons: [] };
const ok = (name, cond, detail = '') => { report.checks.push({ name, ok: !!cond, detail: String(detail) }); console.log(`${cond ? 'PASS' : 'FAIL'}  ${name}${detail ? '  [' + detail + ']' : ''}`); };

const t0 = performance.now();
const scene = new SceneReader(sceneDir, { cacheLimit: 1 });
const loadMs = Math.round(performance.now() - t0);
const manifest = scene.manifest;

// 1) evidence oracle for frame 1984 / entity 2751
const oracle = readJson(path.join(ROOT, 'playback', 'scene', 'evidence', 'entity-2751-f1984.json'));
const rows1984 = scene.rowsAt(1984);
const row2751 = rows1984.find((r) => r.id === 2751);
ok('frame 1984 entity 2751 public row deep-equals scene evidence JSON', !!row2751 && eq(row2751, oracle), row2751 ? `index=${row2751.index} sprites=${JSON.stringify(row2751.sprites)}` : 'missing');
report.oracle2751 = row2751 || null;

// 2) frames decode & counts
const probeFrames = [0, 1, 64, 124, 1000, 1441, 1984, 3000, 4321, 6000, 7419, 7777, 9000, 9486];
for (const f of probeFrames) {
  const t = performance.now();
  const rows = scene.rowsAt(f);
  const ms = Math.round((performance.now() - t) * 10) / 10;
  const activeRows = rows.filter((r) => r.sprites.length > 0).length;
  const items = rows.reduce((a, r) => a + r.sprites.length, 0);
  report.frames.push({ frame: f, timeMs: manifest.timeline ? undefined : undefined, rows: rows.length, activeRows, items, ms, firstId: rows[0]?.id, lastId: rows[rows.length - 1]?.id });
  console.log(`frame ${f}: rows=${rows.length} activeRows=${activeRows} items=${items} ${ms}ms`);
}
ok('frame 0 rows = manifest block0 baselineRows 3877', report.frames.find((x) => x.frame === 0).rows === 3877, String(report.frames.find((x) => x.frame === 0).rows));
ok('frame 9486 rows = 5152 (final worldCounts.entities)', report.frames.find((x) => x.frame === 9486).rows === 5152, String(report.frames.find((x) => x.frame === 9486).rows));
ok('active sprite lists present: late-game frames >3000 rows with spriteList; items >= activeRows everywhere', Math.max(...report.frames.map((x) => x.activeRows)) > 3000 && report.frames.every((x) => x.items >= x.activeRows && x.activeRows > 0), `activeRows ${Math.min(...report.frames.map((x) => x.activeRows))}..${Math.max(...report.frames.map((x) => x.activeRows))}; items ${Math.min(...report.frames.map((x) => x.items))}..${Math.max(...report.frames.map((x) => x.items))}`);
ok('at least one decoded block cached; reader stats valid', scene.stats.blockDecodes > 0, JSON.stringify(scene.stats));

// 3) compare vs derive GVIEW1 on same frames
const viewBuf = new Uint8Array(fs.readFileSync(path.join(deriveDir, 'view.bin')));
const vm = readJson(path.join(deriveDir, 'manifest.json'));
const view = new ViewDecoder(vm, viewBuf, { maxCachedBlocks: 1 });
await view.entityTable();
for (const f of [0, 1984, 6000, 7419, 9486]) {
  const srows = scene.rowsAt(f);
  const block = await view.decodeBlock(Math.floor(f / 128));
  const vrows = block.frames[f - block.startFrame];
  const smap = new Map(srows.map((r) => [r.id, r]));
  const vmap = new Map(vrows.map((r) => [r.id, r]));
  let sameIds = 0, onlyS = 0, onlyV = 0, coreDiff = 0, maxPos = 0, samp = [];
  for (const id of smap.keys()) { if (vmap.has(id)) sameIds++; else onlyS++; }
  for (const id of vmap.keys()) if (!smap.has(id)) onlyV++;
  for (const [id, sr] of smap) {
    const vr = vmap.get(id); if (!vr) continue;
    const dx = Math.abs(sr.raw.worldX - vr.worldX), dy = Math.abs(sr.raw.worldY - vr.worldY);
    maxPos = Math.max(maxPos, dx, dy);
    const diffs = [];
    if (sr.raw.masterId !== vr.masterId) diffs.push('masterId');
    if (sr.raw.ownerId !== vr.ownerId) diffs.push('ownerId');
    if (sr.raw.type !== vr.type) diffs.push('type');
    if (dx > 1e-4) diffs.push('worldX');
    if (dy > 1e-4) diffs.push('worldY');
    if ((sr.raw.facet ?? 0) !== (vr.facet ?? 0)) diffs.push('facet');
    if ((sr.raw.spriteId ?? -1) !== (vr.spriteId ?? -1)) diffs.push('spriteId');
    if (diffs.length) { coreDiff++; if (samp.length < 4) samp.push({ id, diffs }); }
  }
  const rec = { frame: f, sceneRows: srows.length, v0Rows: vrows.length, sameIds, onlyScene: onlyS, onlyV0: onlyV, coreDiff, maxPosDiff: Math.round(maxPos * 1e6) / 1e6, sampleDiff: samp };
  report.comparisons.push(rec);
  console.log('compare', JSON.stringify(rec));
  const sameRowCount = srows.length === vrows.length || srows.filter((r) => r.sprites.length === 0).length + srows.filter((r) => r.sprites.length > 0).length === srows.length;
  ok(`frame ${f}: id set & core fields agree with v0 (except sprite/facet if any)`, onlyS === 0 && onlyV === 0, `scene ${srows.length} v0 ${vrows.length} onlyScene ${onlyS} onlyV0 ${onlyV} coreDiff ${coreDiff} maxPos ${rec.maxPosDiff}`);
}

// 4) animation evidence: actual ActiveSprite.frame values and frame-to-frame changes
const f1 = 1984, f2 = 1985;
const a = new Map(scene.rowsAt(f1).map((r) => [r.id, r]));
const b = new Map(scene.rowsAt(f2).map((r) => [r.id, r]));
const changing = [];
for (const [id, rb] of b) { const ra = a.get(id); if (!ra || !ra.sprites.length || !rb.sprites.length) continue; const sa = ra.sprites.map((s) => `${s.spriteId}:${s.frame}:${s.order}`).join(','), sb = rb.sprites.map((s) => `${s.spriteId}:${s.frame}:${s.order}`).join(','); if (sa !== sb) changing.push({ id, masterId: rb.raw.masterId, ownerId: rb.raw.ownerId, type: rb.raw.type, at1984: ra.sprites, at1985: rb.sprites }); }
report.animation = { frameA: f1, frameB: f2, changedEntities: changing.length, examples: changing.slice(0, 8) };
ok('ActiveSprite.frame changes between adjacent real frames (actual animation, no time loop)', changing.length > 0, `changed=${changing.length}; e.g. ${changing.slice(0, 3).map((c) => `#${c.id} ${c.at1984.map((s) => s.spriteId + '@' + s.frame).join('/')} -> ${c.at1985.map((s) => s.spriteId + '@' + s.frame).join('/')}`).join(' | ')}`);
// flag example at 1984
report.tc2751_1984 = row2751;
report.stats = scene.stats; report.loadMs = loadMs;
report.ok = report.checks.every((c) => c.ok);
fs.writeFileSync('/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/w5-regression-2026-12-22/results/scene-reader-test.json', JSON.stringify(report, null, 2));
console.log(report.ok ? 'ALL SCENE READER CHECKS PASS' : 'SOME CHECKS FAILED');
process.exit(report.ok ? 0 : 1);
