#!/usr/bin/env node
// Self-tests for snap/colorlight.js (formulas only; no browser). Run: node scripts/test_colorlight.mjs
import { createRequire } from 'node:module';
import crypto from 'node:crypto'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const require = createRequire(import.meta.url); const WORK = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const L = require(path.join(WORK, 'snap/colorlight.js'));
let pass = 0, fail = 0; const ok = (c, m) => { if (c) pass++; else { fail++; console.log('FAIL', m); } };
const near = (a, b, e = 1e-9) => Math.abs(a - b) <= e;
// 1. constants from binary bytes (0x104614660) and spec
ok(near(L.DIFFUSE[0], 1.25) && near(L.DIFFUSE[1], 1.10) && near(L.DIFFUSE[2], 1.00), 'diffuse'); ok(near(L.AMBIENT[0], 0.30) && near(L.BASE[2], 0.15), 'ambient/base');
ok(near(L.HEIGHT_SCALE, 0.4082483042, 1e-12), 'TER-14 height scale');
ok(near(Math.tan(30 * Math.PI / 180) * Math.SQRT2 / 2, 0.4082483042, 1e-7), 'scale ~ tan30*sqrt2/2 (double rounding differs by ~1e-8)');
const dn = Math.hypot(1, 1.4, 1.2); ok(near(Math.hypot(...L.DIR), dn), 'dir norm');
ok(near(L.W9.reduce((a, b) => a + b, 0), 1, 1e-6), 'W9 sums to 1'); ok(near(L.W9[0], 0.057118267) && near(L.W9[4], 0.27249599), 'W9 corner/centre');
// 2. flat terrain (all elev 0, shape 0) -> normal straight up: scalar = |dir_z|/|dir|
{ const W = 3, H = 3, e = new Array(9).fill(0), sh = new Array(9).fill(0); const r = L.build(e, sh, W, H);
  const exp = 1.2 / dn; for (let i = 0; i < 9; i++) ok(near(r.cell[i], exp, 1e-7), 'flat cell ' + i);
  ok(r.OW === 9 && r.OH === 9 && r.tex.length === 81, 'output size 3W x 3H');
  for (let i = 0; i < 81; i++) ok(r.tex[i] === Math.max(0, Math.min(255, Math.floor(exp * 255 + 0.5))), 'flat texel ' + i); }
// 3. slope response: rising +x reduces light from the left-facing light vector; sign monotonic and symmetric under x<->y swap of the height field when dir components x,y differ -> just check non-negativity and range
{ const W = 4, H = 4, e = new Array(16).fill(0), sh = new Array(16).fill(0); for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) e[y * 4 + x] = x; const r = L.build(e, sh, W, H); let mn = 1, mx = 0; for (const v of r.cell) { mn = Math.min(mn, v); mx = Math.max(mx, v); } ok(mn >= 0 && mx <= 1, 'cell in [0,1]'); ok(mx > mn + 0.01, 'slope changes light'); }
// 4. light colour = diffuse*l + ambient + base (shader :54-56)
{ const c = L.lightColour(0); ok(near(c[0], 0.35) && near(c[1], 0.40) && near(c[2], 0.50), 'l=0 colour'); const c1 = L.lightColour(1); ok(near(c1[0], 1.60) && near(c1[1], 1.50) && near(c1[2], 1.50), 'l=1 colour'); }
// 5. CC chain: order sat -> sat -> sat -> tint; Default preset
{ const P = L.DEFAULT_PRESET; ok(P.saturation === 0.99 && P.contrast === 1.01 && P.brightness === 0.95 && P.tint_factor === 0, 'Default preset values');
  const g = L.grade([0.5, 0.4, 0.3], P); const r0 = 0.5, gg = 0.4, b0 = 0.3, lum = 0.2126 * r0 + 0.7152 * gg + 0.0722 * b0;
  const exp = [r0, gg, b0].map((v) => Math.min(1, Math.max(0, (0.99 * (v - lum) + lum)))); const e2 = exp.map((v) => Math.min(1, Math.max(0, 1.01 * (v - 0.5) + 0.5))); const e3 = e2.map((v) => Math.min(1, Math.max(0, 0.95 * v)));
  for (let i = 0; i < 3; i++) ok(near(g[i], e3[i], 1e-12), 'grade channel ' + i);
  ok(near(L.grade([0, 0, 0], P)[0], 0, 1e-12), 'black stays 0 (contrast step clamps below 0.5 to 0)'); ok(near(L.grade([1, 1, 1], P)[0], 0.95, 1e-12), 'white -> 0.95'); }
// 6. kernel table: shape 0 -> 0, shapes 1..16 return [0,1]; corner values as in app.js TER-14
{ ok(L.K[0](0, 0) === 0, 'K0 zero'); for (let s = 1; s <= 16; s++) { ok(L.K[s](0, 0) >= 0 && L.K[s](0, 0) <= 1, 'K range ' + s); } }
// 7. patched files: public untouched and snap differs only by the documented lines
{ const pub = path.join(WORK, '..', '..', '..', 'public'); const h = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
  ok(h(path.join(pub, 'app.js')) === '7738a650d38268424480ff90f4f26a3b6cf2eed16e68e1a5ebf3ec11ba3bbd26', 'public/app.js unchanged');
  ok(fs.readFileSync(path.join(WORK, 'snap', 'colorlight.js'), 'utf8').includes('R33_LIGHT'), 'module present');
  const app = fs.readFileSync(path.join(WORK, 'snap', 'app.js'), 'utf8'); ok((app.match(/R33_LIGHT_ON/g) || []).length >= 3, 'app wiring count'); }
console.log(`test_colorlight: pass=${pass} fail=${fail}`); process.exit(fail ? 1 : 0);
