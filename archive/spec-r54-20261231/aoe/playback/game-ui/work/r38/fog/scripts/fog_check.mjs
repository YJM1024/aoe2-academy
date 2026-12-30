#!/usr/bin/env node
// r38-fog: rule-level check of the corrected R30_FOG rule block (no browser).
// Extracts the R30_FOG module from a candidate/public app.js and checks the corrected rules against
// the instruction-level reading of 0x102960114 and the static water_def.json record.
// Usage: node scripts/fog_check.mjs [app.js path] [--out results/fog-rule-check.json]
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { fileURLToPath } from 'node:url';

const WORK = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const argv = process.argv.slice(2);
const outIdx = argv.indexOf('--out');
const outFile = outIdx >= 0 ? argv[outIdx + 1] : 'results/fog-rule-check.json';
const src = argv.find((a, i) => !a.startsWith('--') && i !== outIdx + 1 && a !== process.argv[0] && a !== process.argv[1]) || path.join(WORK, 'cand/app.js');
const s = fs.readFileSync(path.resolve(WORK, src), 'utf8');
const i = s.indexOf('const FOG_Q = new URLSearchParams(location.search)');
const k0 = s.indexOf('const R30_FOG = (() => {', i);
const j = s.indexOf('})();', k0);
if (i < 0 || k0 < 0 || j < 0) throw new Error('R30_FOG block not found in ' + src);
const block = s.slice(i, j + 5);

function load(search = '') {
  const ctx = { location: { search }, console, URLSearchParams, Uint8Array, Float32Array, Math, BigInt, Number, Map, Set, Error, Promise, Date, encodeURIComponent };
  vm.createContext(ctx);
  vm.runInContext(block + '\n;globalThis.__R = R30_FOG;', ctx);
  return ctx.__R;
}

const results = {};
function check(name, cond, detail) { results[name] = !!cond; if (!cond) results['FAIL ' + name] = detail === undefined ? true : detail; }

const F = load('?fog=engine');
const B = load('');
check('default OFF without ?fog=engine', B.state.enabled === false);
check('?fog=engine turns state.enabled on', F.state.enabled === true);

// ---- FOG-04: water type record fields (7 classes, stride 0xc, +0x18/+0x1c/+0x20) ----
{
  const t = new Uint8Array(0x120);
  t[0 * 0xc + 0x18] = 0; t[0 * 0xc + 0x1c] = 25; t[0 * 0xc + 0x20] = 0;
  t[6 * 0xc + 0x18] = 64; t[6 * 0xc + 0x1c] = 255; t[6 * 0xc + 0x20] = 10;
  const e0 = F.tableEntry(t, 0), e6 = F.tableEntry(t, 6);
  check('FOG-04 class0 -> {reflectivity,height_mult,opacity}',
    e0 && e0.reflectivity === 0 && e0.height_mult === 25 && e0.opacity === 0, JSON.stringify(e0));
  check('FOG-04 class6 -> {reflectivity,height_mult,opacity}',
    e6 && e6.reflectivity === 64 && e6.height_mult === 255 && e6.opacity === 10, JSON.stringify(e6));
  check('FOG-04 out of range -> null', F.tableEntry(t, 7) === null && F.tableEntry(null, 0) === null);
  // static default table equals game water_def.json Default record (read from the local game install)
  const wdPath = '/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/AgeOfEmpires2Data/resources/_common/terrain/water_json/water_def.json';
  let staticOk = false, detail = 'water_def missing';
  if (fs.existsSync(wdPath)) {
    const wt = JSON.parse(fs.readFileSync(wdPath, 'utf8')).water_types[0].water_types_def;
    staticOk = wt.length === F.WATER_DEFAULT.length && wt.every((r, k) => {
      const d = F.WATER_DEFAULT[k];
      return d.name === r.name && d.reflectivity === r.reflectivity && d.height_mult === r.height_mult && d.opacity === r.opacity;
    });
    detail = staticOk ? 'match' : 'mismatch';
  }
  check('WATER_DEFAULT equals water_def.json Default (7 classes)', staticOk, detail);
  check('WATER_DEFAULT has no RGB fields', F.WATER_DEFAULT.every((r) => !('r' in r) && !('g' in r) && !('b' in r) && Object.keys(r).length === 4));
}

// ---- SPEC 3.7: 9-weight 3x3 convolution over the 3W x 3H float buffer, rect-limited, same layout as 0x320 ----
{
  const w3 = 6, h3 = 6; // W=H=2 cells
  const constSrc = new Float32Array(w3 * h3).fill(1);
  const out = F.convolve9(constSrc, w3, h3);
  check('conv const 1 -> byte2 255, byte3 0, byte0/1 untouched', out[(0 * w3 + 0) * 4 + 2] === 255 && out[(0 * w3 + 0) * 4 + 3] === 0 && out[0] === 0 && out[1] === 0);
  check('conv output length = 3W*3H*4', out.length === w3 * h3 * 4);
  const zero = F.convolve9(new Float32Array(w3 * h3), w3, h3);
  check('conv const 0 -> 0', zero.every((v) => v === 0));
  // single pulse at centre of a 3x3 neighborhood: 3x3 all-weight sum = 1
  const pulse = new Float32Array(w3 * h3); pulse[1 * w3 + 1] = 1;
  const p = F.convolve9(pulse, w3, h3);
  const pv = (x, y) => p[(y * w3 + x) * 4 + 2];
  check('conv pulse: center weight 0.272496 -> 69', pv(1, 1) === Math.floor(0.27249598503112793 * 255 + 0.5), pv(1, 1));
  check('conv pulse: edge weight 0.124758 -> 32', pv(2, 1) === Math.floor(0.12475775182247162 * 255 + 0.5) && pv(0, 1) === 32, pv(2, 1));
  check('conv pulse: corner weight 0.057118 -> 15', pv(2, 2) === Math.floor(0.05711826682090759 * 255 + 0.5), pv(2, 2));
  // weights: exact float bit patterns 0x3d69f4d8 / 0x3dff80fe / 0x3e8b8498 (Float32 views of the immediates)
  const f32s = new Float32Array(new Uint32Array([0x3d69f4d8, 0x3dff80fe, 0x3e8b8498]).buffer);
  check('CONV9 = [corner,edge,corner,edge,center,edge,corner,edge,corner] from immediate bit patterns',
    F.CONV9.length === 9 && F.CONV9.every((v, k) => v === [f32s[0], f32s[1], f32s[0], f32s[1], f32s[2], f32s[1], f32s[0], f32s[1], f32s[0]][k]),
    Array.from(F.CONV9).join(','));
  // rect-limited: only cells inside [colStart,colEnd)x[rowStart,rowEnd) are recomputed, rest stays zero
  const one = new Float32Array(w3 * h3).fill(1);
  const r = F.convolve9(one, w3, h3, { colStart: 1, rowStart: 1, colEnd: 2, rowEnd: 2 });
  const rv = (x, y) => r[(y * w3 + x) * 4 + 2];
  check('conv rect limits output to 3x3 pixels inside [1,2)x[1,2) cells', rv(3, 3) === 255 && rv(5, 5) === 255 && rv(2, 3) === 0 && rv(3, 2) === 0 && rv(0, 0) === 0,
    { in: rv(3, 3), in2: rv(5, 5), left: rv(2, 3), top: rv(3, 2), out: rv(0, 0) });
  // boundary clamp: with source at row 0 the top and bottom neighbors both read row 0
  const row0 = new Float32Array(w3 * h3); row0[0] = 1; // top-left pixel only
  const c = F.convolve9(row0, w3, h3);
  const cv = (x, y) => c[(y * w3 + x) * 4 + 2];
  // (0,0) reads neighbors all row0: indices (0,0)x4 + (0,1)x2 + (0,2)x1 ... = corner*4(?) — check only that it is non-zero and clamped
  check('conv clamp keeps edge pixels in range 0..255', cv(0, 0) > 0 && cv(0, 1) > 0 && cv(0, 0) <= 255);
  // persistent out buffer: only the rect is rewritten, pixels outside keep their earlier bytes (object 0x320 in-place)
  const keep = new Uint8Array(w3 * h3 * 4).fill(0xAA);
  const k2 = F.convolve9(new Float32Array(w3 * h3).fill(1), w3, h3, { colStart: 1, rowStart: 1, colEnd: 2, rowEnd: 2 }, keep);
  const kv = (x, y, c) => k2[(y * w3 + x) * 4 + c];
  check('conv in-place: rect records rewritten, outside bytes preserved',
    kv(3, 3, 2) === 255 && kv(3, 3, 3) === 0 && kv(3, 3, 0) === 0xAA && kv(0, 0, 0) === 0xAA && kv(2, 3, 2) === 0xAA && kv(3, 2, 2) === 0xAA,
    { in: kv(3, 3, 2), out00: kv(0, 0, 0), left: kv(2, 3, 2) });
  // non-multiple-of-3 dimensions rejected
  let threw = false; try { F.convolve9(new Float32Array(16), 4, 4); } catch (e) { threw = true; }
  check('conv rejects non-3x dimensions', threw);
}

// ---- FOG-01/FOG-02 unchanged mapping must still hold after edit ----
{
  check('encode 0x40 -> (0x70,0x70)', JSON.stringify(F.encodePair(0x40)) === JSON.stringify([0x70, 0x70]));
  check('encode 0xF -> (0xff,0xff)', JSON.stringify(F.encodePair(0xf)) === JSON.stringify([0xff, 0xff]));
  check('encode 0x80 -> (0x00,0xff)', JSON.stringify(F.encodePair(0x80)) === JSON.stringify([0x00, 0xff]));
  check('encode 0 -> (0,0)', JSON.stringify(F.encodePair(0)) === JSON.stringify([0, 0]));
  const cell = (1n << 61n) | (1n << 29n);
  const w = { width: 120, height: 120, cells: new Array(14400).fill(0n), maskA: 0n, maskB: 0n, objFlag89: false, mapGuard81: false, mapGuard82: false, globalMode: false, liveVisible: false, liveExplored: false, mapByte5fdcBit0: false, mapState: 0 };
  w.cells[0] = cell;
  check('query visible+explored -> 0xF', F.query(w, 0, 0) === 0xf);
  check('query out of bounds -> 0', F.query(w, -1, 0) === 0 && F.query(w, 120, 0) === 0 && F.query(w, 0, 120) === 0);
  check('query unseen -> 0', F.query(w, 5, 5) === 0);
  check('query explored only (bit29) -> 0 (no visible bit, mapState 0; old r30 test)', (() => { w.cells[1] = 1n << 29n; return F.query(w, 1, 0) === 0; })());
  check('query maskA intersect -> 0x80', (() => { const wm = Object.assign({}, w, { cells: w.cells.slice(), maskA: 1n }); wm.cells[2] = 1n; return F.query(wm, 2, 0) === 0x80; })());
  check('curve border=false R=0.5 -> [0.5,0.5]', JSON.stringify(F.curve(0.5, 0.5, false)) === JSON.stringify([0.5, 0.5]));
  check('curve border=true G=0.75 -> 1', F.curve(0.5, 0.75, true)[1] === 1);
}

const ok = Object.entries(results).filter(([k]) => !k.startsWith('FAIL ')).length;
const bad = Object.entries(results).filter(([k]) => k.startsWith('FAIL '));
const report = { schema: 'r38-fog/fog-rule-check/1', source: path.relative(WORK, path.resolve(WORK, src)), generatedAt: new Date().toISOString(), checks: ok, failed: bad.length, tests: results };
fs.mkdirSync(path.dirname(path.resolve(WORK, outFile)), { recursive: true });
fs.writeFileSync(path.resolve(WORK, outFile), JSON.stringify(report, null, 1));
console.log(JSON.stringify({ ok: bad.length === 0, checks: ok, failed: bad.map(([k]) => k), out: outFile }, null, 1));
process.exit(bad.length === 0 ? 0 : 1);
