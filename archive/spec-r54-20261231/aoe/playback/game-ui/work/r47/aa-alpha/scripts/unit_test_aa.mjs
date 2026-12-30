// R46-world-gap COL-12 unit test: closed form (evalPixel) vs literal instruction transliteration (evalAsm)
import fs from 'node:fs';
import vm from 'node:vm';
const src = fs.readFileSync(new URL('../cand/colorantialias.js', import.meta.url), 'utf8');
const sandbox = { window: {}, URLSearchParams, Math, parseFloat, Object, Array, Uint8Array, Float32Array, performance };
sandbox.window.location = { search: '?aa=1' };
vm.createContext(sandbox);
vm.runInContext(src, sandbox);
const AA = sandbox.window.COLOR_AA;

function rng(seed) { let s = seed >>> 0; return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; }

let fails = 0, maxDiff = 0, n = 0;
const rand = rng(12345);
// 40 synthetic images: smooth gradient, hard-edged blocks (alpha 0/1), semi-transparent shapes, noise
for (let t = 0; t < 40; t++) {
  const W = 48, H = 36, d = new Float32Array(W * H * 4);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const i = (y * W + x) * 4;
    let r, g, b, a;
    if (t < 10) { r = x / W; g = y / H; b = 0.5; a = 1; }
    else if (t < 20) { const on = ((x >> 3) + (y >> 3)) & 1; r = on ? 0.9 : 0.1; g = on ? 0.2 : 0.8; b = 0.4; a = 1; }
    else if (t < 30) { const disc = (x - 24) * (x - 24) + (y - 18) * (y - 18) < 100; a = disc ? 1 : 0; r = disc ? 0.8 : 0.2; g = 0.5; b = disc ? 0.1 : 0.6; }
    else { r = rand(); g = rand(); b = rand(); a = rand(); }
    d[i] = r; d[i + 1] = g; d[i + 2] = b; d[i + 3] = a;
  }
  const img = AA.makeImage(W, H, d);
  const cfgs = [
    { antiAlias: 1, edgeBlur: 0, edgeBlurIntensity: 0, unsharp: 0, unsharpIntensity: 0 },          // reference machine
    { antiAlias: 1, edgeBlur: 1, edgeBlurIntensity: 100 / 66, unsharp: 0, unsharpIntensity: 0 },   // mac local preset
    { antiAlias: 1, edgeBlur: 1, edgeBlurIntensity: 100 / 66, unsharp: 1, unsharpIntensity: 0.5 },
    { antiAlias: 0, edgeBlur: 1, edgeBlurIntensity: 1, unsharp: 0, unsharpIntensity: 0 },
  ];
  for (const cfg of cfgs) {
    const p = Object.assign({}, AA.PRESET_DEFAULT, cfg, { W, H });
    for (let k = 0; k < 60; k++) {
      const x = Math.floor(rand() * W), y = Math.floor(rand() * H);
      const a = AA.evalPixel(img, x, y, p), b = AA.evalAsm(img, x, y, p);
      n++;
      for (let c = 0; c < 3; c++) { const dd = Math.abs(a.rgb[c] - b.rgb[c]); if (dd > maxDiff) maxDiff = dd; if (dd > 1e-4) { fails++; if (fails < 10) console.log('MISMATCH', t, JSON.stringify(cfg), x, y, c, a.rgb[c], b.rgb[c]); } }
    }
  }
}
console.log(JSON.stringify({ test: 'closed-form vs asm transliteration', samples: n, maxDiff, fails }));
if (fails) process.exit(1);

// invariants: with antiAlias=0 and edgeBlur=0 and unsharp=0 the output equals the centre sample (identity)
{
  const W = 16, H = 16, d = new Float32Array(W * H * 4);
  for (let i = 0; i < W * H; i++) { d[i * 4] = (i % 7) / 7; d[i * 4 + 1] = (i % 5) / 5; d[i * 4 + 2] = 0.3; d[i * 4 + 3] = 1; }
  const img = AA.makeImage(W, H, d);
  const p = Object.assign({}, AA.PRESET_DEFAULT, { antiAlias: 0, edgeBlur: 0, unsharp: 0, W, H });
  let m = 0;
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const r = AA.evalPixel(img, x, y, p); for (let c = 0; c < 3; c++) m = Math.max(m, Math.abs(r.rgb[c] - d[(y * W + x) * 4 + c])); }
  console.log('identity(AA off, EdgeBlur off, Unsharp off) maxDiff =', m);
  if (m > 1e-6) process.exit(2);
}
// constant image: all taps equal -> edge 0 -> clamp(negative) = 0 -> mask may 1 but r0==c -> output constant
{
  const W = 8, H = 8, d = new Float32Array(W * H * 4).fill(0.5);
  const img = AA.makeImage(W, H, d);
  const p = Object.assign({}, AA.PRESET_DEFAULT, AA.REF_OPTS, { W, H });
  let m = 0;
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const r = AA.evalPixel(img, x, y, p); for (let c = 0; c < 3; c++) m = Math.max(m, Math.abs(r.rgb[c] - 0.5)); }
  console.log('constant image maxDiff =', m); if (m > 1e-6) process.exit(3);
}
console.log('UNIT OK');
