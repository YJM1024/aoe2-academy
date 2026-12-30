import sys
p = 'cand/app.js'
s = open(p, encoding='utf-8').read()


def rep(old, new, cnt=1):
    global s
    assert s.count(old) == cnt, (s.count(old), old[:80])
    s = s.replace(old, new, cnt)


# 1. ?r38=0 fallback flag
rep("      ST.liteLayers = liteLayersParam === null ? false : ['1', 'true', 'on', 'yes'].includes(String(liteLayersParam).toLowerCase());\n",
    "      ST.liteLayers = liteLayersParam === null ? false : ['1', 'true', 'on', 'yes'].includes(String(liteLayersParam).toLowerCase());\n"
    "      // R38-SP: ?r38=0 falls back to the pre-R38 approximate layers (?layers=off turns layers off entirely)\n"
    "      ST.r38Exact = !['0', 'false', 'off', 'no'].includes(String(q.get('r38') || 'on').toLowerCase());\n")

helpers = r'''
/* R38-SP: sprite team-colour pass (p1-sprites SP-17 pass 1 team block) and the shadow composite weight
   (p1-color COL-05 / SP-31: g_ShadowColor black, g_ShadowStrength 1.0).
   Team colours: built-in constructor table (SP-36), key order P1,P2,P3,P4,P8,P5,P6,P7; runtime colorId 0..7 maps to
   P1..P8, so colour id 4 is P8 (orange) and id 7 is P7 (grey). gTeamLuminance=1.0, gTeamColorMode=1 (SP-35 defaults).
   Mask M is the raw SLD player-mask value 0..1 used as the shader interpolant, not an alpha overlay.
   The per-frame meta texture, tint/terrain-attribute vertex inputs, colour correction and damage inputs are absent from
   the web pipeline; only the team block + hard alpha cut are applied here (see REPORT.md boundary list). */
const R38_TEAM_INIT = [[0, 0, 1], [1, 0.094, 0.094], [0.039, 0.659, 0.137], [0.855, 0.855, 0.114], [0.452, 0.903, 0.903], [0.572, 0.106, 1], [0.5, 0.5, 0.5], [0.96, 0.58, 0.072]];
function r38TeamColour(cid) { return R38_TEAM_INIT[cid] || [1, 1, 1]; }
function r38TeamPixel(R, G, B, M, T) {
  const a = 1, gl = 1, mode = 1;
  const L = gl * (0.299 * R + 0.587 * G + 0.114 * B);
  let t1, t2;
  if (mode > 0) { t1 = a + M * (0.5 - a); t2 = 0.5 + M * (a - 0.5); } else { t1 = a; t2 = 0.5; }
  let shaded, fac;
  if (L < t1) { const u = L / t1; shaded = [u * T[0], u * T[1], u * T[2]]; fac = 2 * t2; }
  else { const u = (1 - L) / (1 - t1); shaded = [u * (T[0] - 1) + 1, u * (T[1] - 1) + 1, u * (T[2] - 1) + 1]; fac = 2 * ((2 * L - 1) * (0.5 - t2) + t2); }
  const sd = [R * gl * fac, G * gl * fac, B * gl * fac];
  return [M * shaded[0] + (1 - M) * sd[0], M * shaded[1] + (1 - M) * sd[1], M * shaded[2] + (1 - M) * sd[2]];
}
function r38PlayerComposite(sc, img, gx, gy, gw, gh, want, playerImg, cid) {
  ST.r38Calls = (ST.r38Calls || 0) + 1; ST.r38Pixels = (ST.r38Pixels || 0) + gw * gh;
  sc.globalAlpha = 1; sc.globalCompositeOperation = 'source-over';
  sc.clearRect(0, 0, sc.canvas.width, sc.canvas.height);
  sc.drawImage(img, gx, gy, gw, gh, 0, 0, gw, gh);
  const md = sc.getImageData(0, 0, gw, gh), d = md.data;
  if (!ST.r38MaskC) ST.r38MaskC = document.createElement('canvas');
  const mc = ST.r38MaskC; if (mc.width !== gw || mc.height !== gh) { mc.width = gw; mc.height = gh; }
  const mx = mc.getContext('2d', { willReadFrequently: true });
  mx.globalCompositeOperation = 'source-over'; mx.imageSmoothingEnabled = true; mx.imageSmoothingQuality = 'high';
  mx.clearRect(0, 0, gw, gh);
  // raw full-resolution L layer: the crop rect is the same 1:1 grid as the main atlas (SP-19/31)
  mx.drawImage(playerImg, gx, gy, gw, gh, 0, 0, gw, gh);
  const kd = mx.getImageData(0, 0, gw, gh).data;
  const T = r38TeamColour(cid);
  for (let j = 0; j < d.length; j += 4) {
    if (d[j + 3] < 128) { d[j + 3] = 0; continue; }
    const M = kd[j] / 255;
    if (M <= 0) { d[j + 3] = 255; continue; }
    const o = r38TeamPixel(d[j] / 255, d[j + 1] / 255, d[j + 2] / 255, M, T);
    for (let c = 0; c < 3; c++) { const v = o[c] < 0 ? 0 : (o[c] > 1 ? 1 : o[c]); d[j + c] = Math.round(v * 255); }
    d[j + 3] = 255;
  }
  sc.putImageData(md, 0, 0);
  sc.globalCompositeOperation = 'source-over';
}
function r38ShadowDraw(ctx, shadowImg, want, gx, gy, gw, gh, dx, dy, dw, dh) {
  // Shadow pass writes intensity s into an A8 surface; the composite takes w = clamp(s,0,0.375)*2 and
  // lerp(scene, scene*g_ShadowColor, w) with g_ShadowColor black = scene*(1-w). Canvas 'multiply' with a factor
  // image (255*(1-w)) expresses that product on the already drawn scene. Meta parity (round(meta.w*32) odd ->
  // discard) cannot be evaluated: the per-frame meta texture is not available (SP-29), so no parity discard.
  if (!ST.r38ShadowC) ST.r38ShadowC = document.createElement('canvas');
  const c = ST.r38ShadowC; if (c.width !== gw || c.height !== gh) { c.width = gw; c.height = gh; }
  const x = c.getContext('2d', { willReadFrequently: true });
  x.globalCompositeOperation = 'source-over'; x.globalAlpha = 1; x.clearRect(0, 0, gw, gh);
  if (want.full) x.drawImage(shadowImg, gx, gy, gw, gh, 0, 0, gw, gh);
  else x.drawImage(shadowImg, gx / 4, gy / 4, gw / 4, gh / 4, 0, 0, gw, gh);
  const im = x.getImageData(0, 0, gw, gh), p = im.data;
  for (let j = 0; j < p.length; j += 4) {
    const sv = p[j] / 255; const w = (sv < 0.375 ? sv : 0.375) * 2; const f = Math.round(255 * (1 - w));
    p[j] = f; p[j + 1] = f; p[j + 2] = f; p[j + 3] = 255;
  }
  x.putImageData(im, 0, 0);
  ctx.save(); ctx.globalCompositeOperation = 'multiply'; ctx.globalAlpha = 1;
  ctx.drawImage(c, 0, 0, gw, gh, dx, dy, dw, dh);
  ctx.restore();
  ST.r38ShadowCalls = (ST.r38ShadowCalls || 0) + 1;
}
'''
rep("function apLayerEnabled() {", helpers + "function apLayerEnabled() {")

# 2. base layer URLs to raw full-resolution layers when files are present
old_base = """  const base = `/data/assetpack/layers/${slot}/p${fr.pageIndex}`;
  if (ST.layers.shadow && (fr.mask & 2) && pg.shadow) {"""
new_base = """  // R38-SP: use the full-resolution raw SLD L layers (layer resolution is the composite's 1:1 pixel grid, SP-19/31);
  // the half/quarter-resolution derived pngs stay only as the ?r38=0 fallback. The app-served meta page carries the raw
  // pack paths (pg.player / pg.shadow) and the raw page size (pg.w / pg.h).
  if (ST.r38Exact && pg.shadow) {
    if (ST.layers.shadow && (fr.mask & 2)) out.shadow = { url: '/assetpack/' + pg.shadow, exp: pg.w * pg.h * 4, full: true };
    if (ST.layers.player && pg.player && (fr.mask & 16) && cid >= 0 && cid < 8) out.player = { url: '/assetpack/' + pg.player, exp: pg.w * pg.h * 4, full: true, mask: true, cid };
    if (out.shadow || out.player) return out;
  }
  const base = `/data/assetpack/layers/${slot}/p${fr.pageIndex}`;
  if (ST.layers.shadow && (fr.mask & 2) && pg.shadow) {"""
rep(old_base, new_base)

# 3. shadow draw: one added else-if branch (existing block untouched)
rep("""                ctx.globalAlpha = 1; // R28-C4: 受损精灵 alpha 0.75 无引擎证据，删
                if (shadowImg) {""",
    """                ctx.globalAlpha = 1; // R28-C4: 受损精灵 alpha 0.75 无引擎证据，删
                if (shadowImg && ST.r38Exact && want.shadow && want.shadow.full) {
                  r38ShadowDraw(ctx, shadowImg, want.shadow || {}, gx, gy, gw, gh, dx, dy, dw, dh);
                  if (isDecay) { rs.apDecayShadowUsed++; ST.apDecayShadowDraws++; }
                } else if (shadowImg) {""")

# 4. player: dedicated branch before the legacy block
old4 = "                if (playerImg) {\n                  if (isDecay) { rs.apDecayPlayerUsed++; ST.apDecayPlayerDraws++; if (want.player && want.player.mask) { rs.apDecayTintCalls++; ST.apDecayTintCalls++; } }"
new4 = ("                if (playerImg && ST.r38Exact && want.player.full) {\n"
        "                  const sc = apScratchFor(gw, gh);\n"
        "                  r38PlayerComposite(sc, img, gx, gy, gw, gh, want.player, playerImg, cid);\n"
        "                  ctx.drawImage(ST.apScratch, 0, 0, gw, gh, dx, dy, dw, dh);\n"
        "                  rs.apLayerCompositeCalls++;\n"
        "                  if (isDecay) { rs.apDecayPlayerUsed++; ST.apDecayPlayerDraws++; if (want.player.mask) { rs.apDecayTintCalls++; ST.apDecayTintCalls++; } }\n"
        "                } else if (playerImg) {\n"
        "                  if (isDecay) { rs.apDecayPlayerUsed++; ST.apDecayPlayerDraws++; if (want.player && want.player.mask) { rs.apDecayTintCalls++; ST.apDecayTintCalls++; } }")
rep(old4, new4)

open(p, 'w', encoding='utf-8').write(s)
print('patched ok', len(s))
