#!/usr/bin/env node
// W5-R19: build instrumented / ablation variants of the frozen app.js snapshot (sha c6b32502...).
// PRODUCTION FILES ARE NEVER TOUCHED. All variants are served only by the isolated snapshot proxy.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const DIR = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(DIR, '..');
const OPT2 = process.argv.includes('--opt2');
const src = fs.readFileSync(path.join(ROOT, OPT2 ? 'variants/app.opt2-cellcache.js' : 'snapshot/app.js'), 'utf8');
fs.mkdirSync(path.join(ROOT, 'variants'), { recursive: true });

function rep(s, from, to, what) {
  const n = s.split(from).length - 1;
  if (n !== 1) throw new Error('anchor count ' + n + ' for ' + what + ' :: ' + from.slice(0, 80));
  return s.replace(from, to);
}

// ---------------------------------------------------------------- stage timers
let s = src;
s = rep(s, "  const t0 = performance.now();\n  const cv = $('#map'), ctx = cv.getContext('2d');",
  "  const t0 = performance.now();\n  { const T = (window.__W5R19_STAGES__ ||= { acc: {}, last: {}, n: 0 }); window.__W5R19_STAGE_CUR__ = T; }\n  const __cv = $('#map'), ctx = __cv.getContext('2d');", 'draw head');
// rollback the ctx rename (keep original line untouched semantics)
s = rep(s, "  const __cv = $('#map'), ctx = __cv.getContext('2d');", "  const cv = $('#map'), ctx = cv.getContext('2d');", 'ctx rename undo');
s = rep(s, "  const t0 = performance.now();\n  { const T = (window.__W5R19_STAGES__ ||= { acc: {}, last: {}, n: 0 }); window.__W5R19_STAGE_CUR__ = T; }",
  "  const t0 = performance.now();\n  const __T = (window.__W5R19_STAGES__ ||= { acc: {}, last: {}, n: 0 }); let __p = t0;\n  const __lap = (name) => { const __n = performance.now(); const __d = __n - __p; __T.acc[name] = (__T.acc[name] || 0) + __d; __T.last[name] = __d; __p = __n; };", 'stage helper');
s = rep(s, "  ctx.fillStyle = bg; ctx.fillRect(0, 0, 1920, 1080);\n  const s = cam.s, hw = 48 * s, hh = 24 * s, W = 120, H = 120;",
  "  ctx.fillStyle = bg; if (!W5SKIP.has('bg')) ctx.fillRect(0, 0, 1920, 1080);\n  __lap('bg');\n  const s = cam.s, hw = 48 * s, hh = 24 * s, W = 120, H = 120;", 'bg lap');
s = rep(s, "  }\n  // terrain diamonds\n  for (let y = 0; y < H; y++) {\n    for (let x = 0; x < W; x++) {",
  "  }\n  __lap('patterns');\n  // terrain diamonds\n  for (let y = 0; y < (W5SKIP.has('terrain') ? 0 : H); y++) {\n    for (let x = 0; x < (W5SKIP.has('terrain') ? 0 : W); x++) {", 'terrain loop head');
s = rep(s, "  // ---- GOSCENE2 draw list: ActiveSprite(spriteId,frame,order,offset) -> World.sprites + drawList leaves ----",
  "  __lap('terrain');\n  // ---- GOSCENE2 draw list: ActiveSprite(spriteId,frame,order,offset) -> World.sprites + drawList leaves ----", 'terrain lap');
s = rep(s, "  rs.candidates = candidates.length; rs.drawables = drawables.length;",
  "  rs.candidates = candidates.length; rs.drawables = drawables.length;\n  __lap('build');", 'build lap');
s = rep(s, "  // W2 FLM trial: burning-building overlay (damageSprites entries, flag 0) is drawn after all entity drawables, before markers.\n  if (ST.flmEnabled) drawFlmOverlay(rows, ctx, ms);",
  "  __lap('entities');\n  // W2 FLM trial: burning-building overlay (damageSprites entries, flag 0) is drawn after all entity drawables, before markers.\n  if (ST.flmEnabled && !W5SKIP.has('flm')) drawFlmOverlay(rows, ctx, ms);\n  __lap('flm');", 'entities lap');
s = rep(s, "  // selection ring: union bbox of all hit boxes for the selected entity",
  "  __lap('markers');\n  // selection ring: union bbox of all hit boxes for the selected entity", 'markers lap');
s = rep(s, "  ST.drawnSampleIds = sampleDrawn; ST.apDrawnIds = apDrawn; ST.drawnUnionIds = drawn;",
  "  __lap('selection');\n  ST.drawnSampleIds = sampleDrawn; ST.apDrawnIds = apDrawn; ST.drawnUnionIds = drawn;", 'selection lap');
s = rep(s, "  // top/bottom soft vignette to seat HUD panels\n  const vg = ctx.createLinearGradient(0, 0, 0, 1080);",
  "  __lap('frameStats');\n  // top/bottom soft vignette to seat HUD panels\n  const vg = ctx.createLinearGradient(0, 0, 0, 1080);", 'frameStats lap');
s = rep(s, "  ctx.fillStyle = vg; ctx.fillRect(0, 0, 1920, 1080);\n  // W1 world-gap opt-in post-grade",
  "  ctx.fillStyle = vg; if (!W5SKIP.has('vignette')) ctx.fillRect(0, 0, 1920, 1080);\n  __lap('vignette');\n  // W1 world-gap opt-in post-grade", 'vignette lap');
s = rep(s, "  if (fogGridNow) {\n    const tFog0 = performance.now();",
  "  if (fogGridNow && !W5SKIP.has('fog')) {\n    const tFog0 = performance.now();", 'fog gate');
s = rep(s, "  if (ST.hpEnabled) drawHpBars(rows, ctx);\n  ST.renders++;",
  "  __lap('fog');\n  if (ST.hpEnabled && !W5SKIP.has('hp')) drawHpBars(rows, ctx);\n  __lap('hp');\n  ST.renders++;", 'fog lap');
s = rep(s, "  const tMini = performance.now();\n  drawMinimap();\n  const tEnd = performance.now();",
  "  const tMini = performance.now();\n  if (!W5SKIP.has('minimap')) drawMinimap();\n  const tEnd = performance.now();", 'minimap gate');
s = rep(s, "  ST.renderTotalMs += totalMs; ST.lastRenderTotalMs = Math.round(totalMs * 10) / 10;",
  "  ST.renderTotalMs += totalMs; ST.lastRenderTotalMs = Math.round(totalMs * 10) / 10;\n  __lap('minimap'); __T.n = (__T.n || 0) + 1; __T.total = (__T.total || 0) + totalMs; __T.lastTotal = totalMs; __T.lastAt = performance.now();", 'minimap lap');
// pattern create loop gate
s = rep(s, "    for (const [pict, tex] of Object.entries(TERRAIN_TEX)) {\n      const pat = ctx.createPattern(tex, 'repeat'); if (pat) { pat.setTransform(tM); terrPatterns.set(pict, pat); }",
  "    for (const [pict, tex] of Object.entries(W5SKIP.has('patterns') ? {} : TERRAIN_TEX)) {\n      const pat = ctx.createPattern(tex, 'repeat'); if (pat) { pat.setTransform(tM); terrPatterns.set(pict, pat); }", 'pattern gate');
// entity drawables gate: only the draw loop, so counters still run
s = rep(s, "  for (const d of drawables) {\n    const r = d.r;\n    rs.bySource[d.source] = (rs.bySource[d.source] || 0) + 1;",
  "  for (const d of (W5SKIP.has('entities') ? [] : drawables)) {\n    const r = d.r;\n    rs.bySource[d.source] = (rs.bySource[d.source] || 0) + 1;", 'entities gate');
// W5SKIP flag + HUD hooks just before window.__GAME_UI__ assignment
const hook = `
/* ===================== W5-R19 instrumentation (work copy only) ===================== */
;const W5SKIP = new Set(String(new URLSearchParams(location.search).get('w5skip') || '').split(',').filter(Boolean));
;(() => {
  const H = (window.__W5R19_HUD__ = window.__W5R19_HUD__ || { acc: {}, last: {}, n: {}, ticks: [] });
  const wrap = (f, name) => function (...a) {
      const t = performance.now();
      let r;
      try { r = f.apply(this, a); } catch (e) { H.err = H.err || {}; H.err[name] = String(e && e.stack || e).slice(0, 300); throw e; }
      const d = performance.now() - t;
      H.acc[name] = (H.acc[name] || 0) + d; H.last[name] = d; H.n[name] = (H.n[name] || 0) + 1;
      if (name === 'tick') { H.ticks.push({ at: Math.round(t * 100) / 100, frame: (window.__GAME_UI__ && window.__GAME_UI__.state) ? window.__GAME_UI__.state.frame : -1, ms: Math.round(d * 1000) / 1000 }); if (H.ticks.length > 4000) H.ticks.splice(0, 2000); }
      return r;
    };
  updateHUD = wrap(updateHUD, 'updateHUD');
  drawHudText = wrap(drawHudText, 'drawHudText');
  updateSelection = wrap(updateSelection, 'updateSelection');
  updateRecordTableDom = wrap(updateRecordTableDom, 'updateRecordTableDom');
  updateLogs = wrap(updateLogs, 'updateLogs');
  updateChat = wrap(updateChat, 'updateChat');
  showFrame = wrap(showFrame, 'showFrame');
  ensureFrame = wrap(ensureFrame, 'ensureFrame');
  drawScoreboard = wrap(drawScoreboard, 'drawScoreboard');
  drawRecordTable = wrap(drawRecordTable, 'drawRecordTable');
  drawMinimap = wrap(drawMinimap, 'drawMinimap');
  tick = wrap(tick, 'tick');
  requestRender = wrap(requestRender, 'requestRender');
  draw = wrap(draw, 'draw');
  drawSelectionCard = wrap(drawSelectionCard, 'drawSelectionCard');
  applyFrameCamera = wrap(applyFrameCamera, 'applyFrameCamera');
  drawHpBars = wrap(drawHpBars, 'drawHpBars');
  window.__W5R19_WRAPPED__ = Object.keys(H.n);
})();
`;
s = rep(s, "window.__GAME_UI__ = { api, state: ST };", hook + "\nwindow.__GAME_UI__ = { api, state: ST };", 'hook insert');
// drawHudText skip gate (first statement after clearRect would still clear; gate at top for clean attribution)
s = rep(s, "function drawHudText() {\n  const cv = $('#hudtext'); if (!cv) return; const ctx = cv.getContext('2d'); ctx.clearRect(0, 0, 1920, 1080);",
  "function drawHudText() {\n  if (W5SKIP.has('hudtext')) return;\n  const cv = $('#hudtext'); if (!cv) return; const ctx = cv.getContext('2d'); ctx.clearRect(0, 0, 1920, 1080);", 'hudtext gate');
s = rep(s, "function updateHUD() {\n  const f = ST.frame, ms = ST.timeline.frameTimes[f];",
  "function updateHUD() {\n  if (W5SKIP.has('updatehud')) return;\n  const f = ST.frame, ms = ST.timeline.frameTimes[f];", 'updatehud gate');

fs.writeFileSync(path.join(ROOT, 'variants', OPT2 ? 'app.profile-opt2.js' : 'app.profile-stock.js'), s);
console.log('variants/app.profile.js', s.length, 'bytes; anchors OK');
