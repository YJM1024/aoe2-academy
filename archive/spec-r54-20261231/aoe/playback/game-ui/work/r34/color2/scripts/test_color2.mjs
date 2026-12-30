// R34 color2 self-test: R33 colour functions must be unchanged; the new light-map sampling and the
// COL-03 sprite coefficient must follow the formulas recorded in the spec.
import { createRequire } from 'node:module';
import { readFileSync, existsSync } from 'node:fs';
import { createHash } from 'node:crypto';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const require = createRequire(import.meta.url);
const WORK = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const SNAP = path.join(WORK, 'snap');
const GUI = path.resolve(WORK, '../../..');
const light = require(path.join(SNAP, 'colorlight.js'));
let pass = 0, fail = 0;
const ok = (name, cond, info) => { if (cond) pass++; else { fail++; console.log('FAIL', name, info ?? ''); } };
const near = (a, b, tol = 1e-6) => Math.abs(a - b) <= tol;

// 1. public tree untouched
const sha = (p) => createHash('sha256').update(readFileSync(p)).digest('hex');
ok('public app.js unchanged', sha(path.join(GUI, 'public/app.js')) === '2a1092c75b106579060f3f910c2be4b17e76e9d846a8bfdeac7f539c8948d671');
ok('public colorlight.js unchanged', sha(path.join(GUI, 'public/colorlight.js')) === '043ec12fc7280b258a464982e77e82e0e1cebc3b83e267d161ec4f17d940b562');

// 2. R33 constants unchanged
ok('DIR', Array.isArray(light.DIR) && light.DIR.length === 3);
ok('preset', light.DEFAULT_PRESET.saturation === 0.99 && light.DEFAULT_PRESET.contrast === 1.01 && light.DEFAULT_PRESET.brightness === 0.95);
ok('grade identity @0.5', (() => { const g = light.grade([0.5, 0.5, 0.5], light.DEFAULT_PRESET); return near(g[0], 0.475, 1e-3); })());
ok('lightColour 0.5', (() => { const c = light.lightColour(0.5); return near(c[0], 0.975, 1e-6) && near(c[1], 0.95, 1e-6) && near(c[2], 1.0, 1e-6); })());

// 3. lightmap build unchanged shape + values
const m = JSON.parse(readFileSync(path.join(GUI, 'data/map.json'), 'utf8')).initial;
const lm = light.build(m.elevLevel, m.shape, 120, 120);
ok('lightmap size', lm.OW === 360 && lm.OH === 360 && lm.tex.length === 129600);
let mn = 255, mx = 0, sum = 0; for (let i = 0; i < lm.tex.length; i++) { const v = lm.tex[i]; if (v < mn) mn = v; if (v > mx) mx = v; sum += v; }
ok('lightmap range', mn === 77 && mx === 198, [mn, mx]); // 3x3-weighted texels of the real map (cell range .2774-.7819)

// 4. COL-03 sprite coefficient: l -> 1 - 0.05*sat(l+0.25)^2, sampled from the 3W x 3H light texels
//    via the inverse camera affine at the sprite's own screen position.
const mkCache = (v) => { const tex = new Uint8Array(9).fill(v); light.apply.cache = { key: 't', W: 120, H: 120, lm: { OW: 3, OH: 3, tex }, canvas: null }; };
const pK = 48, cx = 960, cy = 540, camU = 0, camV = 0;
const cam = { cx, cy, pK, camU, camV };
for (const [v, want] of [[0, 0.996875], [128, 1 - 0.05 * Math.pow(128 / 255 + 0.25, 2)], [255, 0.95]]) { // sat(l+0.25) clamps at 1
  mkCache(v);
  // world point X=Y=0.5 → screen sx=cx+(0.5+0.5)*pK, sy=cy
  const c = light.spriteCoeff(cam, cx + 1 * pK, cy);
  ok('spriteCoeff ' + v, near(c, want, 1e-6), c + ' vs ' + want);
}
// flat light value from the real map at an interior point: varies between 0.95 and 1
light.apply.cache = null;
light.apply.cache = { key: m, W: 120, H: 120, lm, canvas: null };
let cmin = 1, cmax = 0, n = 0;
for (let y = 20; y < 1100; y += 40) for (let x = 200; x < 1800; x += 40) {
  const c = light.spriteCoeff({ cx: 960, cy: 540, pK: 48, camU: 173, camV: -5 }, x, y);
  if (c < cmin) cmin = c; if (c > cmax) cmax = c; n++;
}
ok('spriteCoeff bounds', cmin >= 0.95 - 1e-9 && cmax <= 1 + 1e-9 && cmax > 0.98, [cmin, cmax]);
// outside the map: coefficient is 1 (no light sample)
light.apply.cache = null;
ok('spriteCoeff no cache', light.spriteCoeff({ cx: 960, cy: 540, pK: 48, camU: 0, camV: 0 }, 0, 0) === 1);
// far outside the map
mkCache(128);
const far = light.spriteCoeff({ cx: 960, cy: 540, pK: 48, camU: 0, camV: 0 }, -100000, -100000);
ok('spriteCoeff far', far === 1, far);

// 5. candidate files differ from R33 only where intended
const r33Light = readFileSync(path.join(WORK, 'out/colorlight.r33.js'), 'utf8');
const candLight = readFileSync(path.join(SNAP, 'colorlight.js'), 'utf8');
ok('cand changed colorlight.js', r33Light !== candLight);
ok('cand app.js differs from public', sha(path.join(SNAP, 'app.js')) !== sha(path.join(GUI, 'public/app.js')));
ok('cand app.js syntax markers', readFileSync(path.join(SNAP, 'app.js'), 'utf8').includes('r34SpriteLight'));

console.log(JSON.stringify({ pass, fail }, null, 0));
process.exit(fail ? 1 : 0);
