// R34 fog-shader: faithful transcription of the fog colour block of CombineTerrainSpriteSMP_ps
// (lines 76-543 of work/p1-spec/p1-fog/evidence/CombineTerrainSpriteSMP_ps.asm) and of
// TerrainAttributes_ps (lines 8-13).  Every constant is copied from the disassembly; nothing is fitted.
// DRAFT / UNVALIDATED: this file is NOT wired into app.js and NOT part of the candidate.  Its
// snoise() is a hand transcription of the Ashima-style simplex blocks and has not been checked
// against the shader by a reference interpreter; several runtime inputs (g_Time,
// g_FogScreenULOffsets, g_zoom, g_SpriteResolution, g_FogWeakness) have no proven source in the
// page yet.  It exists only as a starting point for the next round; do not cite its numbers.
'use strict';
var FS = (function () {
  function fract(x) { return x - Math.floor(x); }
  function floor(x) { return Math.floor(x); }
  // mod289(x) = x - floor(x/289)*289   (asm lines 102-104, 111-113, ...)
  function mod289(x) { return x - Math.floor(x / 289) * 289; }
  // permute(x) = mod289((x*34+1)*x)   (asm lines 108-110)
  function permute(x) { return mod289((x * 34 + 1) * x); }
  function sat(x) { return x < 0 ? 0 : x > 1 ? 1 : x; }
  // r7 = (r0.w>=?) etc: step(x0.yzx, x0.xyz) -> 1 when a<=b
  function step(a, b) { return a <= b ? 1 : 0; }

  // 3D simplex gradient noise, transcribed from asm lines 84-187 (and the identical blocks for the
  // 4x and 8x octaves).  Input p = (x, y, time) already scaled by the octave frequency:
  //   octave 1: (0.5, 0.5, 1)   octave 2: (4, 4, 1)   octave 3: (8, 8, 1).
  // Return value is the raw dp4 (before the *42 in the shader caller); range approx [-1,1].
  function snoise(p) {
    var Cx = 1 / 6, Cy = 1 / 3;
    var px = p[0], py = p[1], pz = p[2];
    var s = (px + py + pz) * Cy;
    var ix = floor(px + s), iy = floor(py + s), iz = floor(pz + s);
    var t = (ix + iy + iz) * Cx;
    // r5 = p - i + dot(i, 1/6)
    var x0 = [px - ix + t, py - iy + t, pz - iz + t];
    // r7 = (z>=x, x>=y, y>=z); r8 = (y>=x, z>=y, x>=z) (and with 1.0); r7 = !r7
    var g = [step(x0[2], x0[0]), step(x0[0], x0[1]), step(x0[1], x0[2])]; // step(r5.zxy, r5.xyz)
    var l = [1 - g[0], 1 - g[1], 1 - g[2]];
    var i1 = [Math.min(g[0], l[2]), Math.min(g[1], l[0]), Math.min(g[2], l[1])]; // min(g.xyz, l.zxy)
    var i2 = [Math.max(g[0], l[2]), Math.max(g[1], l[0]), Math.max(g[2], l[1])];
    // r8 = x0 - i1 + 1/6 ; r10 = x0 - i2.zxy + 1/3 ; r11 = x0 - 0.5
    var x1 = [x0[0] - i1[0] + Cx, x0[1] - i1[1] + Cx, x0[2] - i1[2] + Cx];
    var x2 = [x0[0] - i2[2] + Cy, x0[1] - i2[0] + Cy, x0[2] - i2[1] + Cy];
    var x3 = [x0[0] - 0.5, x0[1] - 0.5, x0[2] - 0.5];
    // i = mod289(i)
    var mx = mod289(ix), my = mod289(iy), mz = mod289(iz);
    // p = permute(permute(permute(i.z + (0, i1.z, i2.z, 1))
    //                              + i.y + (0, i1.y, i2.y, 1))
    //                      + i.x + (0, i1.x, i2.x, 1))
    var a = [0, i1[2], i2[2], 1], b = [0, i1[1], i2[1], 1], c = [0, i1[0], i2[0], 1];
    var P = [0, 0, 0, 0];
    for (var k = 0; k < 4; k++) P[k] = permute(permute(permute(mz + a[k]) + my + b[k]) + mx + c[k]);
    // j = p - 49*floor(p*(1/49)); x_ = floor(j/7); y_ = floor(j - 7*x_)
    var grad = [];
    for (var i = 0; i < 4; i++) {
      var j = P[i] - 49 * floor(P[i] / 49);
      var x_ = floor(j * (1 / 7));
      var y_ = floor(j - 7 * x_);
      var gx = x_ * (2 / 7) - 0.928571, gy = y_ * (2 / 7) - 0.928571; // lines 139-140 (0.285714 = 2/7)
      var hx = 1 - Math.abs(gx) - 0; // lines 141-142: h = 1 - |x| - |y| (vectors built per component)
      // Build p0..p3 as in lines 143-173: the four corners' gradient vectors.
      // r7 holds x_ for the 4 corners? asm packs (gx, gy) into r7/r6 vectors and then rebuilds
      // per-corner (a.x, a.y, h).  We reproduce that packing literally below.
      grad.push({ x: gx, y: gy, h: hx });
    }
    // The packed-vector transcription of lines 143-173 is performed explicitly to stay faithful:
    // r7 = (gx0, gx1, gx2, gx3'), r6 = (gy0, gy1, gy2, gy3') ... (see asm).  For clarity we
    // compute per-corner from floor/abs exactly as the asm does:
    var xs = [], ys = [], hs = [];
    for (var i2 = 0; i2 < 4; i2++) {
      var j2 = P[i2] - 49 * floor(P[i2] / 49);
      var xa = floor(j2 * (1 / 7));
      var ya = floor(j2 - 7 * xa);
      xs.push(xa * (2 / 7) - 0.928571);
      ys.push(ya * (2 / 7) - 0.928571);
    }
    // h (lines 141-142): h = 1 - |gx| - |gy| componentwise over the four corners
    var h = [];
    for (var i3 = 0; i3 < 4; i3++) h.push(1 - Math.abs(xs[i3]) - Math.abs(ys[i3]));
    // s = floor(a)*2+1 (lines 143-148); sh = -step(h, 0) (lines 149-150): -1 if h<=0 else 0
    // corner order: a.x = xs, a.y = ys (packed as in asm; we use direct per-corner form)
    var corner = [];
    for (var i4 = 0; i4 < 4; i4++) {
      var sx = floor(xs[i4]) * 2 + 1, sy = floor(ys[i4]) * 2 + 1;
      var sh = h[i4] <= 0 ? -1 : 0;
      corner.push([xs[i4] + sx * sh, ys[i4] + sy * sh, h[i4]]);
    }
    // Wait: the asm packs (a.x, a.y, h) per corner with r7/r6; the direct form above matches
    // Ashima's snoise (which the asm is).  Normalisation below is lines 158-173.
    function norm(v) { var d = v[0] * v[0] + v[1] * v[1] + v[2] * v[2]; var r = d > 0 ? 1 / Math.sqrt(d) : 0; return [v[0] * r, v[1] * r, v[2] * r]; }
    // corner vectors in the asm are: c0=(r12.zw, r9.x) etc.; mapping corners to x0..x3:
    // p0 -> x0, p1 -> x1, p2 -> x2, p3 -> x3 (lines 156-165, 182-186 with 174-177)
    var G0 = norm(corner[0]), G1 = norm(corner[1]), G2 = norm(corner[2]), G3 = norm(corner[3]);
    // 0.6 - dot(xi,xi), clamp 0, ^2, ^2 (lines 174-181)
    function fall(xv) { var d = xv[0] * xv[0] + xv[1] * xv[1] + xv[2] * xv[2]; var m = Math.max(0.6 - d, 0); return m * m * m * m; }
    var dots = [G0[0] * x0[0] + G0[1] * x0[1] + G0[2] * x0[2],
                G1[0] * x1[0] + G1[1] * x1[1] + G1[2] * x1[2],
                G2[0] * x2[0] + G2[1] * x2[1] + G2[2] * x2[2],
                G3[0] * x3[0] + G3[1] * x3[1] + G3[2] * x3[2]];
    return fall(x0) * dots[0] + fall(x1) * dots[1] + fall(x2) * dots[2] + fall(x3) * dots[3];
  }

  // TerrainAttributes_ps lines 8-13 (input bytes are normalised 0..1).
  function attrCurves(R, G, fogBorder) {
    var f15 = sat((R - 0.5) * 1.5 + 0.5), f5 = sat((G - 0.5) * 5 + 0.5);
    var f2g = sat((G - 0.5) * 2 + 0.5), f2r = sat((R - 0.5) * 2 + 0.5);
    return fogBorder ? { x: f15, y: f2g } : { x: f2r, y: f5 };
  }

  // Noise vector nvec (lines 76-505) for screen uv, with the shader constants.
  // o = { g_Res:[w,h,1/w,1/h], g_zoom, g_SpriteResolution, g_FogScreenULOffsets:[u,v],
  //       g_fogCellSize, g_Time, g_FogTintColor:[3], g_OptionFogIntensity }
  function noiseVector(uv, o) {
    var px = (uv[0] * o.g_Res[0]) / (o.g_Res[2] * o.g_zoom) + o.g_FogScreenULOffsets[0];
    var py = (uv[1] * o.g_Res[1]) / (o.g_Res[3] * o.g_zoom) + o.g_FogScreenULOffsets[1];
    var m = o.g_SpriteResolution === 1 ? 2 : 1; // line 80-82
    px *= m * o.g_fogCellSize; py *= m * o.g_fogCellSize;
    var T = o.g_FogTintColor, t = o.g_Time;
    var n1 = snoise([px * 0.5, py * 0.5, t]) * 42;            // lines 84-187
    var n2 = snoise([px * 4, py * 4, t]) * 42;                // lines 292-394
    var n3 = snoise([px * 8, py * 8, t]) * 42;                // lines 396-498
    // lines 499-501
    // Lines 291/499-501: r5 held n1*42*T (line 291) and r6 held n2*42*T (line 395); then
    //   r4 = sat(n3*42*T + n2*42*T) ; r6 = sat(n1*42*T + n2*42*T) ; r5 = sat(n1*42*T + n1*42*T).
    // (line 500 uses r1.x = n2*42; line 501 uses r0.w = n1*42 and the old r5 = n1*42*T.)
    var r4 = [0, 0, 0], r6 = [0, 0, 0], r5 = [0, 0, 0];
    for (var i = 0; i < 3; i++) {
      r4[i] = sat(n3 * T[i] + n2 * T[i]);
      r6[i] = sat((n1 * 42) * T[i] + n2 * T[i]);
      r5[i] = sat((n1 * 42) * T[i] + (n1 * 42) * T[i]);
    }
    var k = o.g_OptionFogIntensity * 0.1;                     // line 502
    var out = [0, 0, 0];
    for (var c = 0; c < 3; c++) {
      out[c] = k * (r5[c] + 0.5 * r4[c] + r6[c]);              // lines 503-505
    }
    return { nvec: out, A: Math.min(2 * r4[0] + 0.5 * r6[0], 1), B: Math.min(r4[0] + r6[0], 1),
             raw: { n1: n1, n2: n2, n3: n3, r4: r4, r5: r5, r6: r6 } };
  }

  // Two weight curves (lines 506-530).  a = r2.w, b = r2.x (identical values before the curves).
  function weights(a, b, nv, o) {
    var I = o.g_OptionFogBorderIntensity, A = nv.A, B = nv.B;
    var wa = a;
    if (a > 0 && a < 0.5) wa = 2 * a * I * A;
    else if (a >= 0.5 && b < 1) wa = (2 * a - 1) * (1 - I * A) + I * A; // guard uses b<1 literally
    var wb = b;
    if (b > 0 && b < 0.5) wb = 2 * b * I * B;
    else if (b >= 0.5 && b < 1) wb = (2 * b - 1) * (1 - I * B) + I * B;
    // line 530: border ? (wa, wb) : (a_orig, b_orig)
    return o.g_OptionFogBorder ? { wx: wa, wz: wb } : { wx: a, wz: b };
  }

  // Final composite lines 531-543 (and else branch 546-549).
  // r0 = world colour before the fog block; v1y = screen v (0 top .. 1 bottom, SV_POSITION convention:
  // line 66: add r0.w, -v1.y, 1 => v1.y is the UV with y down? v1 is the interpolated SV_POSITION-derived
  // TEXCOORD in 0..1).  distance fog colour = cb0[13].yzw.
  function composite(r0, rgb, v1y, params) {
    var o = params, T = o.g_FogTintColor;
    var nv = noiseVector([o.uv[0], o.uv[1]], o);
    var w = weights(rgb.a, rgb.b, nv, o);
    var r3 = [0, 1, 2].map(function (i) { return (1 - v1y) * o.g_DistanceFogColor[i]; });
    var r6 = [0, 1, 2].map(function (i) { return 0.5 * r3[i] + o.g_fogFadeAmount * r0[i]; }); // line 531-532
    var r4 = [0, 1, 2].map(function (i) { return nv.nvec[i] + r6[i]; });                       // line 533
    r4 = r4.map(function (v, i) { return r0[i] + w.wx * (v - r0[i]); });                       // 534-535 lerp
    var r3b = [0, 1, 2].map(function (i) { return 0.5 * nv.nvec[i] + r3[i]; });               // line 536
    var res = [0, 1, 2].map(function (i) { return r4[i] + w.wz * (r3b[i] - r4[i]); });        // 537-538
    // 539-542: r4 = wz * (W*r0 + wx*(1-W)*r0), W = g_FogWeakness; final = OptionFog ? r3 : r4
    var W = o.g_FogWeakness || 0;
    var rim = [0, 1, 2].map(function (i) { return w.wz * (W * r0[i] + w.wx * (1 - W) * r0[i]); });
    var out = o.g_OptionFog ? res : rim;
    return { out: out, wx: w.wx, wz: w.wz, nv: nv };
  }

  return { snoise: snoise, attrCurves: attrCurves, noiseVector: noiseVector, weights: weights, composite: composite, sat: sat };
})();
if (typeof module !== 'undefined' && module.exports) module.exports = FS;
if (typeof window !== 'undefined') window.R34_FOGSHADER = FS;
