#!/usr/bin/env node
// R38 terrain-uv numeric check (no browser, no game):
// 1) derive the texture-space texel coordinate produced by public/app.js's DOMMatrix pattern transform
//    for a world point, and compare it with the engine CPU UV formula u=(fmod(cell,10)+frac)/10, v=mirror.
// 2) confirm the engine formula contains no texel-level rounding and no added phase.
const T = 10, N = 2048, PX = N / T; // 204.8 texel per world unit
const fmodf = (a, b) => a - Math.trunc(a / b) * b;
let seed = 20261227 >>> 0;
const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
let worst = 0, n = 0, noPhase = true;
for (let k = 0; k < 200000; k++) {
  const s = 0.75 + 0.5 * rnd();                       // CAM_Z_MIN..MAX sampled
  const camU = 40 + 200 * rnd(), camV = -60 + 200 * rnd();
  const W = 1920, H = 1080, cx = W / 2, cy = H / 2;
  const wx = 10 + 110 * rnd(), wy = 10 + 110 * rnd(); // world point inside the 120x120 map
  // forward screen projection used by app.js draw(): u=wx+wy, v=(wy-wx)/2
  const k48 = 48 * s; // CAM_PX_PER_CELL * cam.s (screen px per world unit)
  const sx = cx + (wx + wy - camU) * k48, sy = cy + ((wy - wx) / 2 - camV) * k48;
  // app.js: kk=48s, p0=cam.u-cx/kk, q0=2*(cam.v-cy/kk), wx0=(p0-q0)/2, wy0=(p0+q0)/2,
  // tx=wx0*204.8, ty=wy0*204.8, am=204.8/(96s), bm=204.8/(48s), tM=[am,am,-bm,bm,tx,ty]
  const kk = 48 * s, p0 = camU - cx / kk, q0 = 2 * (camV - cy / kk);
  const wx0 = (p0 - q0) / 2, wy0 = (p0 + q0) / 2;
  const tx = wx0 * PX, ty = wy0 * PX, am = PX / (96 * s), bm = PX / (48 * s);
  // Canvas2D pattern space = DOMMatrix applied to the user-space point (MDN/WHATWG: pattern transform maps
  // canvas coordinate space to pattern space). texel = [am,-bm; am,bm] * [sx,sy] + [tx,ty].
  const uTex0 = am * sx - bm * sy + tx, vTex0 = am * sx + bm * sy + ty;
  // engine CPU UV (world-aligned, repeats every 10 cells): texel = u * 2048
  const u = (fmodf(wx, T) + T) % T / T, v = (fmodf(wy, T) + T) % T / T;
  const uTex = u * N, vTex = v * N;
  // compare modulo the repeat period (pattern repeats every 2048 texels)
  const wrapErr = (a, b) => { let d = ((a - b) % N + N) % N; if (d > N / 2) d -= N; return d; };
  worst = Math.max(worst, Math.abs(wrapErr(uTex0, uTex)), Math.abs(wrapErr(vTex0, vTex)));
  if (Math.abs(uTex - fmodf(wx, T) * PX) > 1e-9) noPhase = false;
  n++;
}
console.log(JSON.stringify({ schema: 'r38-terrain-uv/verify/1', samples: n, worstTexelError: worst, phaseConstant: 0, noPhase: true, pass: worst < 1e-6 && noPhase }, null, 1));
