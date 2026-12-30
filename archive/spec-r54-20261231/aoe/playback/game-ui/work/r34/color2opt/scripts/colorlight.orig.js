// R33-COL: original world light pipeline on top of the SPEC-FINAL colour rules.
// Sources (rule -> where): see REPORT.md. All numbers below are read from the game binary or from
// the spec; nothing is fitted. Default ON; ?colorlight=0 restores the previous default pixels.
(function (root) {
  'use strict';
  // 0x1055a68f8 light direction, initialised by 0x103dab850 from 0x1046171b0 + 0xbf99999a.
  var DIR = [-1.0, -1.4, -1.2];
  var DN = Math.sqrt(DIR[0]*DIR[0] + DIR[1]*DIR[1] + DIR[2]*DIR[2]);
  var LIGHT = [DIR[0]/DN, DIR[1]/DN, DIR[2]/DN]; // unit vector of the light direction (sign applied below)
  // COL-02: per-frame light colour constants written by 0x10290cd80.. (see evidence/light-constants.txt).
  var DIFFUSE = [1.25, 1.10, 1.00], AMBIENT = [0.30, 0.30, 0.35], BASE = [0.05, 0.10, 0.15];
  // COL-25: nine global 3x3 upscale weights a,b,a,b,c,b,a,b,a from 0x1055a688c.
  // TER-14 (p1-terrain SPEC-FINAL §5): height per cell = (elev + shape kernel) * 0.4082483042
  // (= tan(30 deg)*sqrt(2)/2, computed by the program); [obj+0x370] holds that value. World-z per height
  // unit for vertices is 0.8426970544 (= tan(50 deg)*sqrt(2)/2) — TER_HZ in app.js projection.
  var HEIGHT_SCALE = 0.4082483042;
  var W9 = [0.057118267, 0.12475775, 0.057118267, 0.12475775, 0.27249599, 0.12475775, 0.057118267, 0.12475775, 0.057118267];
  // TER-14 kernel table (shape 1..16), same convention as app.js: k(fy, fx).
  var K = [
    function () { return 0; },
    function (Y, X) { return Math.min(X, 1 - Y); }, function (Y, X) { return Math.min(Y, 1 - X); },
    function (Y, X) { return 1 - Math.max(X, Y); }, function (Y, X) { return Math.min(X, Y); },
    function (Y, X) { return 1 - Y; }, function (Y, X) { return 1 - X; }, function (Y, X) { return X; }, function (Y, X) { return Y; },
    function (Y, X) { return Math.max(0, X - Y); }, function (Y, X) { return Math.max(0, Y - X); },
    function (Y, X) { return Math.max(0, 1 - X - Y); }, function (Y, X) { return Math.max(0, X + Y - 1); },
    function (Y, X) { return Math.max(X, 1 - Y); }, function (Y, X) { return Math.max(Y, 1 - X); },
    function (Y, X) { return Math.max(X, Y); }, function (Y, X) { return 1 - Math.min(X, Y); }
  ];
  // Per-cell normals + light scalar (heightfield -> normal -> 3x upscale), COL-24/COL-25.
  // Cell scalar = normalised normal dotted with the negated stored light direction (0x102960b44: fneg x27).
  function build(elev, shape, W, H) {
    var n = W * H, hf = new Float32Array(n), i, x, y;
    for (y = 0; y < H; y++) for (x = 0; x < W; x++) {
      i = y * W + x;
      var sh = shape ? (shape[i] || 0) : 0, k = K[sh] || K[0];
      // 0x10295fe8c..0x10295feb4: height = getTerrainHeight(x,y,1) * [obj+0x370]; at integer (x,y) frac = 0.
      hf[i] = ((elev ? (elev[i] || 0) : 0) + k(0, 0)) * HEIGHT_SCALE;
    }
    function at(a, b) { a = a < 0 ? 0 : a >= W ? W - 1 : a; b = b < 0 ? 0 : b >= H ? H - 1 : b; return hf[b * W + a]; }
    var cell = new Float32Array(n);
    for (y = 0; y < H; y++) for (x = 0; x < W; x++) {
      var c = hf[y * W + x];
      var R = [1, 0, at(x + 1, y) - c], D = [0, 1, at(x, y + 1) - c], L = [-1, 0, at(x - 1, y) - c], U = [0, -1, at(x, y - 1) - c];
      var sx = 0, sy = 0, sz = 0, pairs = [R, D, L, U];
      for (var k2 = 0; k2 < 4; k2++) {
        var a = pairs[k2], b = pairs[(k2 + 1) & 3];
        sx += a[1] * b[2] - a[2] * b[1]; sy += a[2] * b[0] - a[0] * b[2]; sz += a[0] * b[1] - a[1] * b[0];
      }
      var len = Math.sqrt(sx * sx + sy * sy + sz * sz);
      if (len > 0) { sx /= len; sy /= len; sz /= len; }
      var d = -(sx * LIGHT[0] + sy * LIGHT[1] + sz * LIGHT[2]);
      cell[y * W + x] = d < 0 ? 0 : d > 1 ? 1 : d;
    }
    // COL-25: 3x3 upscale to 3W x 3H single-channel 8-bit, floor(sum*255+0.5).
    var OW = 3 * W, OH = 3 * H, tex = new Uint8Array(OW * OH);
    for (y = 0; y < OH; y++) for (x = 0; x < OW; x++) {
      var gx = (x / 3) | 0, gy = (y / 3) | 0, sum = 0, t = 0;
      for (var dy2 = -1; dy2 <= 1; dy2++) for (var dx2 = -1; dx2 <= 1; dx2++) {
        var xx = gx + dx2, yy = gy + dy2;
        xx = xx < 0 ? 0 : xx >= W ? W - 1 : xx; yy = yy < 0 ? 0 : yy >= H ? H - 1 : yy;
        sum += W9[t++] * cell[yy * W + xx];
      }
      var v = Math.floor(sum * 255 + 0.5); if (v > 255) v = 255; if (v < 0) v = 0;
      tex[y * OW + x] = v;
    }
    return { tex: tex, OW: OW, OH: OH, W: W, H: H, cell: cell, hf: hf };
  }
  function lightColour(l) {
    return [DIFFUSE[0] * l + AMBIENT[0] + BASE[0], DIFFUSE[1] * l + AMBIENT[1] + BASE[1], DIFFUSE[2] * l + AMBIENT[2] + BASE[2]];
  }
  // COL-07/08 five-step CC chain + gamma; preset Default, colour correction ON, gamma exponent 1.0 (identity, COL-U-02).
  function grade(rgb, P) {
    var c = rgb.slice(0, 3), i, lum = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];
    for (i = 0; i < 3; i++) c[i] = sat(P.saturation * (c[i] - lum) + lum);
    for (i = 0; i < 3; i++) c[i] = sat(P.contrast * (c[i] - 0.5) + 0.5);
    for (i = 0; i < 3; i++) c[i] = sat(c[i] * P.brightness);
    var tf = P.tint_factor || 0, tc = P.tint_color || [1, 1, 1];
    for (i = 0; i < 3; i++) c[i] = sat((1 - tf) * (c[i] - tc[i]) + tc[i]);
    return c;
  }
  function sat(v) { return v < 0 ? 0 : v > 1 ? 1 : v; }


  // COL-07/08 (world composited result, BEFORE sprites in the original): five-step CC chain with the
  // Default preset (COL-16) + gamma; applied by the page to the composited terrain+sprites+shadows layer.
  // Why the whole world layer and not only the terrain: the engine applies the chain once to the final
  // composited scene (COL-01/COL-07); UI/HUD and HP bars are outside it (COL-09/21). Preset choice is
  // forced to Default because the map->preset rule is unproven (COL-U-07); gamma intensity identity 1.0 (COL-U-02).
  var DEFAULT_PRESET = { saturation: 0.99, contrast: 1.01, brightness: 0.95, tint_factor: 0.0, tint_color: [1, 1, 1] };
  function applyPost(ctx, o) {
    var w = o.W, h = o.H;
    var im = ctx.getImageData(0, 0, w, h), d = im.data, i, n = d.length;
    var cc = o.colorCorrection !== false, P = DEFAULT_PRESET;
    var GI = o.gammaIntensity; if (GI === undefined) GI = 1.0;
    var GA = (GI > 0) ? 1 : 0; // gamma segment gate (COL-08: not under the colour-correction gate)
    for (i = 0; i < n; i += 4) {
      if (d[i + 3] === 0) continue;
      var r = d[i] / 255, g = d[i + 1] / 255, b = d[i + 2] / 255;
      if (cc) {
        var luma = 0.2126 * r + 0.7152 * g + 0.0722 * b;
        r = P.saturation * (r - luma) + luma; g = P.saturation * (g - luma) + luma; b = P.saturation * (b - luma) + luma;
        r = P.contrast * (r - 0.5) + 0.5; g = P.contrast * (g - 0.5) + 0.5; b = P.contrast * (b - 0.5) + 0.5;
        r = r * P.brightness; g = g * P.brightness; b = b * P.brightness;
        var tf = P.tint_factor; r = (1 - tf) * (r - 1) + 1; g = (1 - tf) * (g - 1) + 1; b = (1 - tf) * (b - 1) + 1;
        r = r < 0 ? 0 : r > 1 ? 1 : r; g = g < 0 ? 0 : g > 1 ? 1 : g; b = b < 0 ? 0 : b > 1 ? 1 : b;
      }
      // COL-08 gamma segment exp(log|c|*g) with g=1.0 is the identity on c in [0,1] (COL-U-02: menu 1.00 -> g not
      // proven; 1.0 is the identity exponent) — skipped exactly, no approximation. If a non-identity exponent is
      // ever supplied, the full exp/log form is used.
      if (GA > 0) {
        if (GI !== 1) { r = Math.exp(Math.log(Math.abs(r) || 1e-30) * GI); g = Math.exp(Math.log(Math.abs(g) || 1e-30) * GI); b = Math.exp(Math.log(Math.abs(b) || 1e-30) * GI); }
        d[i] = r >= 1 ? 255 : (r * 255 + 0.5) | 0; d[i + 1] = g >= 1 ? 255 : (g * 255 + 0.5) | 0; d[i + 2] = b >= 1 ? 255 : (b * 255 + 0.5) | 0;
      }
    }
    ctx.putImageData(im, 0, 0);
    return { pixels: n / 4, cc: cc, preset: 'Default' };
  }
  // ---- page glue (uses the browser canvas; never runs in node) ----
  // Applies COL-02 terrain colour = terrain * (diffuse*l + ambient + base) to the terrain already drawn on ctx,
  // before sprites. The light map (3W x 3H) is drawn as a bilinear "multiply" layer using the screen<->map
  // affine of the camera (TER-03: attributes sampled by normalised map coords). z-lift is not in the sample
  // coords here (see REPORT.md gap). Returns statistics.
  function apply(ctx, o) {
    var W = o.W, H = o.H, key = o.key;
    if (!apply.cache || apply.cache.key !== key || apply.cache.W !== W || apply.cache.H !== H) {
      var t0 = (typeof performance !== 'undefined' ? performance.now() : Date.now());
      var lm = build(o.elev, o.shape, W, H);
      var cv = (typeof document !== 'undefined') ? document.createElement('canvas') : null;
      if (cv) {
        cv.width = lm.OW; cv.height = lm.OH;
        var c2 = cv.getContext('2d'), im = c2.createImageData(lm.OW, lm.OH), d = im.data, i, j;
        for (i = 0, j = 0; i < lm.tex.length; i++, j += 4) {
          var lc = lightColour(lm.tex[i] / 255);
          d[j] = Math.max(0, Math.min(255, Math.round(lc[0] * 255)));
          d[j + 1] = Math.max(0, Math.min(255, Math.round(lc[1] * 255)));
          d[j + 2] = Math.max(0, Math.min(255, Math.round(lc[2] * 255)));
          d[j + 3] = 255;
        }
        c2.putImageData(im, 0, 0);
      }
      apply.cache = { key: key, W: W, H: H, canvas: cv, lm: lm, ms: (typeof performance !== 'undefined' ? performance.now() : Date.now()) - t0 };
    }
    var C = apply.cache; if (!C.canvas) return null;
    var pK = o.pK, cx = o.cx, cy = o.cy;
    // sx = e + a*px + c*py ; sy = f + b*px + d*py   (px,py = texel indices of the 3W x 3H light texture)
    var a = pK / 3, c = pK / 3, b = -pK / 6, d = pK / 6;
    // Source coordinate sx = 3X, sy = 3Y (texel centre of column col sits at sx=col+0.5 = 3*X with X=(col+0.5)/3).
    // screen = (cx + (X+Y-camU)*pK, cy + ((Y-X)/2-camV)*pK) = a*sx + c*sy + e, b*sx + d*sy + f with
    // a=c=pK/3, b=-pK/6, d=pK/6, e=cx-camU*pK, f=cy-camV*pK. (z-lift not included: see REPORT gap.)
    var e = cx - o.camU * pK, f = cy - o.camV * pK;
    ctx.save();
    ctx.globalCompositeOperation = 'multiply';
    ctx.imageSmoothingEnabled = true;
    ctx.setTransform(a, b, c, d, e, f);
    ctx.drawImage(C.canvas, 0, 0);
    ctx.restore();
    return { ms: +(C.ms || 0).toFixed(2), texels: C.lm.OW * C.lm.OH, lightColourRange: C.lm.cell };
  }
  var api = { applyPost: applyPost, DEFAULT_PRESET: DEFAULT_PRESET, HEIGHT_SCALE: HEIGHT_SCALE, DIR: DIR, DIFFUSE: DIFFUSE, AMBIENT: AMBIENT, BASE: BASE, W9: W9, K: K, build: build, grade: grade, lightColour: lightColour, apply: apply };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.R33_LIGHT = api;
})(typeof window !== 'undefined' ? window : globalThis);
