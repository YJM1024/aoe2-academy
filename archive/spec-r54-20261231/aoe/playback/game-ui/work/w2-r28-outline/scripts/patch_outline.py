# W2-R28 outline trial: patch a COPY (snapshot-new/app.js) of default app.js. Never touches public/.
import sys
W = '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/w2-r28-outline/'
p = W + 'snapshot-new/app.js'
s = open(p, encoding='utf-8').read()
def rep(old, new, cnt=1):
    global s
    assert s.count(old) == cnt, (s.count(old), old[:80])
    s = s.replace(old, new, cnt)

# A) opt-in draw state
rep("  hitList = [];\n  const drawn = new Set(), sampleDrawn = new Set(), apDrawn = new Set();",
    "  hitList = [];\n  const drawn = new Set(), sampleDrawn = new Set(), apDrawn = new Set();\n  const outlineDraws = ST.outlineEnabled ? [] : null; // W2-R28 outline trial: opt-in only")

# B) assetpack branch push the actually drawn cell
rep("                hitList.push({ id: r.i, r, x0: dx, y0: dy, x1: dx + dw, y1: dy + dh, graphic: true });\n                apDrawn.add(r.i);",
    "                hitList.push({ id: r.i, r, x0: dx, y0: dy, x1: dx + dw, y1: dy + dh, graphic: true });\n                if (outlineDraws) outlineDraws.push({ r, img, sx: gx, sy: gy, sw: gw, sh: gh, dx, dy, dw, dh });\n                apDrawn.add(r.i);")

# C) sample branch
rep("        hitList.push({ id: r.i, r, x0: dx, y0: dy, x1: dx + dw, y1: dy + dh, graphic: true });\n        sampleDrawn.add(r.i);",
    "        hitList.push({ id: r.i, r, x0: dx, y0: dy, x1: dx + dw, y1: dy + dh, graphic: true });\n        if (outlineDraws) outlineDraws.push({ r, img, sx: cell.col * sample.cellW, sy: cell.row * sample.cellH, sw: sample.cellW, sh: sample.cellH, dx, dy, dw, dh });\n        sampleDrawn.add(r.i);")

# D) run the outline pass after the main entity loop (same place the engine resolves pass 2 against pass 1)
rep("  // W2 FLM trial: burning-building overlay",
    "  if (ST.outlineEnabled && outlineDraws && outlineDraws.length) drawOcclusionOutlines(ctx, outlineDraws);\n  // W2 FLM trial: burning-building overlay")

# E) query param (default OFF)
rep("    {\n      // W2 HP-bar trial: opt-in ?hp=1",
    "    {\n      // W2-R28-OUTLINE trial: opt-in ?outline=1 (default OFF; any other value off). Candidate only, not promoted.\n      const oq = new URLSearchParams(location.search).get('outline');\n      ST.outlineQuery = oq;\n      ST.outlineEnabled = oq !== null && ['1', 'true', 'on', 'yes'].includes(String(oq).toLowerCase());\n      ST.outlineDiag = null;\n    }\n    {\n      // W2 HP-bar trial: opt-in ?hp=1")

rep("  if (ST.frameStats && ST.hpEnabled) ST.frameStats.hp = ST.hpDiag || null;",
    "  if (ST.frameStats && ST.hpEnabled) ST.frameStats.hp = ST.hpDiag || null;\n  if (ST.frameStats && ST.outlineEnabled) ST.frameStats.outline = ST.outlineDiag || null;")

# F) pass implementation: engine formula only.
func = r'''// W2-R28-OUTLINE trial: opt-in outline pass (?outline=1; default OFF, never called when off).
// Engine basis (only): SpritesSLD_ps passID==2, engine-spec/shader/README.md section 3.6 --
//   count = sum over (du,dv) in {-1,+1} of [diffuse(same slice, texel + (du*p,dv*p)).a >= 0.5];
//   if !(0 < count < 4) discard; o0 = (g_spriteOutlineColors[int(v1.y)].rgb, 1).
// i.e. the outline is the 0<count<4 diagonal-alpha boundary of EACH drawn sprite, coloured from the engine palette.
// Colours = resources/_common/palettes/spritecolors.json OutlineColors FloatRGB * 255 (roster order: Gaia,P1..P8).
// Not reproduced (no engine evidence / not exposed here): meta 2-bit code gate (v3.y / code==0|2), exact p=1/g_viewSizes.w
// scaling, MSAA/alpha-blend state, and any OcclusionMode trigger (only community text, not binary-proven).
const OUTLINE_RGB = { 0: [0, 0, 255], 1: [255, 0, 0], 2: [4, 165, 20], 3: [215, 215, 30], 4: [126, 242, 225], 5: [150, 15, 250], 6: [99, 103, 112], 7: [255, 150, 5], 8: [255, 255, 255] };
function drawOcclusionOutlines(ctx, list) {
  const W = 1920, H = 1080;
  const oc = ST.outlineCanvas || (ST.outlineCanvas = document.createElement('canvas'));
  if (oc.width !== W || oc.height !== H) { oc.width = W; oc.height = H; }
  const octx = oc.getContext('2d');
  const im = ST.outlineImageData || (ST.outlineImageData = octx.createImageData(W, H));
  const od = im.data; od.fill(0);
  const cv = ST.outlineCv || (ST.outlineCv = document.createElement('canvas'));
  const cc = cv.getContext('2d', { willReadFrequently: true });
  let drawnPx = 0, edgeTotal = 0; const byCid = {};
  for (const e of list) {
    const w = Math.max(1, Math.round(e.dw)), h = Math.max(1, Math.round(e.dh));
    if (w > 1500 || h > 1100) continue;
    const x0 = Math.round(e.dx), y0 = Math.round(e.dy);
    if (x0 + w <= 0 || y0 + h <= 0 || x0 >= W || y0 >= H) continue;
    if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
    cc.clearRect(0, 0, w, h); cc.imageSmoothingEnabled = true;
    const img = e.img;
    const cw = img.naturalWidth || img.width, ch = img.naturalHeight || img.height;
    const sw = Math.min(e.sw, cw - e.sx), sh = Math.min(e.sh, ch - e.sy);
    if (!(sw > 0 && sh > 0)) continue;
    cc.drawImage(img, e.sx, e.sy, sw, sh, 0, 0, w, h);
    const d = cc.getImageData(0, 0, w, h).data;
    const m = new Uint8Array(w * h);
    for (let p = 0, j = 3; p < w * h; p++, j += 4) m[p] = d[j] >= 128 ? 1 : 0; // alpha >= 0.5
    const cid = colorIdOf(e.r.o);
    const rgb = OUTLINE_RGB[cid] || OUTLINE_RGB[8];
    for (let yy = 0; yy < h; yy++) {
      const sy = y0 + yy; if (sy < 0 || sy >= H) continue;
      for (let xx = 0; xx < w; xx++) {
        if (!m[yy * w + xx]) continue;
        let cnt = 0;
        if (xx > 0 && yy > 0 && m[(yy - 1) * w + (xx - 1)]) cnt++;
        if (xx < w - 1 && yy > 0 && m[(yy - 1) * w + (xx + 1)]) cnt++;
        if (xx > 0 && yy < h - 1 && m[(yy + 1) * w + (xx - 1)]) cnt++;
        if (xx < w - 1 && yy < h - 1 && m[(yy + 1) * w + (xx + 1)]) cnt++;
        if (!(cnt > 0 && cnt < 4)) continue; // pass 2 discard condition
        edgeTotal++;
        const sx = x0 + xx; if (sx < 0 || sx >= W) continue;
        const q = (sy * W + sx) * 4;
        od[q] = rgb[0]; od[q + 1] = rgb[1]; od[q + 2] = rgb[2]; od[q + 3] = 255;
        drawnPx++; byCid[cid] = (byCid[cid] || 0) + 1;
      }
    }
  }
  octx.putImageData(im, 0, 0);
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  ctx.drawImage(oc, 0, 0);
  ctx.restore();
  ST.outlineDiag = { entries: list.length, edgeTotal, px: drawnPx, byCid };
}
'''
rep("function draw() {", func + "function draw() {")
open(p, 'w', encoding='utf-8').write(s)
print('patched bytes', len(s))
