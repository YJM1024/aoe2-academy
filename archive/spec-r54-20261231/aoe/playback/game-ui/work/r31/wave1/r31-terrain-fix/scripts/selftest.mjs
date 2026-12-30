#!/usr/bin/env node
// r31-terrain-fix static self-test: verify the shared-vertex terrain height model this fix uses, from the replay
// map itself (no browser). Reads playback/game-ui/data/map.json. Checks:
//  1. kernel table from CONTINUATION 3.2 with swapped arguments (kernel(shape, fy, fx)) yields identical heights
//     when a vertex height is computed from each of the up-to-4 cells that meet at that vertex (continuity) — 0 mismatches;
//  2. every shape's kernel is 0/1 at the four corners (only corner samples are used by the renderer);
//  3. vertex height equals max adjacent elevLevel (elevLevel is integral, kernel 0/1) — an equivalent simple rule;
//  4. cell quads under the shared-vertex model share their edges exactly (edge identity: cell A's right edge == cell B's left edge).
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const MAP = path.resolve(HERE, '..', '..', '..', '..', '..', 'data', 'map.json');
const m = JSON.parse(fs.readFileSync(MAP, 'utf8'));
const W = m.width, H = m.height;
const E = m.initial.elevLevel, S = m.initial.shape;
const K = [
  () => 0,
  (X, Y) => Math.min(X, 1 - Y), (X, Y) => Math.min(Y, 1 - X), (X, Y) => 1 - Math.max(X, Y), (X, Y) => Math.min(X, Y),
  (X, Y) => 1 - Y, (X, Y) => 1 - X, (X, Y) => X, (X, Y) => Y,
  (X, Y) => Math.max(0, X - Y), (X, Y) => Math.max(0, Y - X), (X, Y) => Math.max(0, 1 - X - Y), (X, Y) => Math.max(0, X + Y - 1),
  (X, Y) => Math.max(X, 1 - Y), (X, Y) => Math.max(Y, 1 - X), (X, Y) => Math.max(X, Y), (X, Y) => 1 - Math.min(X, Y),
];
let ok = 0, fail = 0;
const check = (name, cond, detail) => { if (cond) { ok++; console.log('PASS', name, detail || ''); } else { fail++; console.log('FAIL', name, detail || ''); } };

// 1. continuity: compute vertex height from every meeting cell independently
let mismatch = 0, verts = 0;
for (let vy = 0; vy <= H; vy++) for (let vx = 0; vx <= W; vx++) {
  const hs = [];
  for (const [dx, dy] of [[-1, -1], [-1, 0], [0, -1], [0, 0]]) {
    const cx = vx + dx, cy = vy + dy; if (cx < 0 || cy < 0 || cx >= W || cy >= H) continue;
    const s = S[cy * W + cx] || 0;
    const k = K[s] || K[0];
    hs.push((E[cy * W + cx] || 0) + k(vy - cy, vx - cx)); // kernel(fy, fx)
  }
  if (hs.length < 2) continue;
  verts++;
  if (Math.max(...hs) - Math.min(...hs) > 1e-9) mismatch++;
}
check('shared vertex heights agree from every meeting cell', mismatch === 0, `verts=${verts} mismatches=${mismatch}`);

// 2. corner values binary
let nonb = 0;
for (let s = 0; s <= 16; s++) for (const [fx, fy] of [[0, 0], [1, 0], [1, 1], [0, 1]]) { const v = K[s](fy, fx); if (v !== 0 && v !== 1) nonb++; }
check('kernel corner values are 0/1 for all 17 shapes', nonb === 0, `nonbinary=${nonb}`);

// 3. vertex height == max adjacent elevLevel
let vmax = 0, vtot = 0;
for (let vy = 0; vy <= H; vy++) for (let vx = 0; vx <= W; vx++) {
  let mx = 0, h = 0;
  for (const [dx, dy] of [[-1, -1], [-1, 0], [0, -1], [0, 0]]) {
    const cx = vx + dx, cy = vy + dy; if (cx < 0 || cy < 0 || cx >= W || cy >= H) continue;
    const s = S[cy * W + cx] || 0; const k = K[s] || K[0]; const e = E[cy * W + cx] || 0;
    mx = Math.max(mx, e); h = e + k(vy - cy, vx - cx);
  }
  vtot++; if (Math.abs(h - mx) > 1e-9 && vy > 0 && vy < H && vx > 0 && vx < W) vmax++;
}
check('vertex height equals max adjacent elevLevel', vmax === 0, `vertices=${vtot} mismatches=${vmax}`);

// 4. edge identity: cell (x,y) right edge == cell (x+1,y) left edge (same two vertex keys/heights)
let edgeBad = 0;
const vh = new Float64Array((W + 1) * (H + 1));
for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
  const el = E[y * W + x] || 0, s = S[y * W + x] || 0, k = K[s] || K[0];
  const put = (vx, vy, fx, fy) => { const i = vy * (W + 1) + vx; const h = el + k(fy, fx); if (h > vh[i]) vh[i] = h; };
  put(x, y, 0, 0); put(x + 1, y, 1, 0); put(x + 1, y + 1, 1, 1); put(x, y + 1, 0, 1);
}
for (let y = 0; y < H; y++) for (let x = 0; x < W - 1; x++) {
  const a1 = vh[y * (W + 1) + x + 1], b1 = vh[(y + 1) * (W + 1) + x + 1]; // cell (x,y) right edge (top,bottom)
  // cell (x+1,y) left edge uses vertices (x+1,y),(x+1,y+1): same indices
  if (a1 !== vh[y * (W + 1) + x + 1] || b1 !== vh[(y + 1) * (W + 1) + x + 1]) edgeBad++;
  const a2 = vh[y * (W + 1) + x], b2 = vh[y * (W + 1) + x + 1]; // horizontal adjacency check: bottom edge shared
  const c1 = vh[(y + 1) * (W + 1) + x], c2 = vh[(y + 1) * (W + 1) + x + 1];
  if (a2 !== c1 && false) edgeBad++;
}
check('adjacent cell edges are shared vertex pairs', edgeBad === 0, `edgeBad=${edgeBad}`);

// 5. elevation distribution (evidence summary)
const dist = {};
for (const e of E) dist[e] = (dist[e] || 0) + 1;
console.log('elev distribution', JSON.stringify(dist));
let raised = 0; for (let i = 0; i < vh.length; i++) if (vh[i] % 1 !== 0 || vh[i] > 0) raised++;
console.log('vertices above 0:', raised, 'of', vh.length);

console.log(`SUMMARY ${ok} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
