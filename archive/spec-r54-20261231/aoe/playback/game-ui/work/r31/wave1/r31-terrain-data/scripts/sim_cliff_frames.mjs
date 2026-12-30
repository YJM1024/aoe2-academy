// R31-TER-DATA (d): static re-run of public/app.js page scheduler for the 18 cliff objects.
// Reads the same data files the page reads; does not load the page or any browser.
// Mirrors app.js (R31 base): draw() drawable building for terrain-object rows,
// apSlotUsable / apFrameFor / apSchedulerPlan (R30 order: drawLevel asc, then value/byte).
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { SceneReader } from '../../../../../server/scene-reader.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, '../../../../../../..');           // workspace root
const UI = path.join(ROOT, 'playback/game-ui');
const DATA = path.join(UI, 'data');
const LITE = path.join(ROOT, 'playback/assetpack-lite/viewer');
const J = (p) => JSON.parse(fs.readFileSync(p, 'utf8'));

const args = process.argv.slice(2);
const arg = (name, def) => { const i = args.indexOf('--' + name); return i >= 0 ? args[i + 1] : def; };
const NOCULL = args.includes('--nocull');
const BUDGET = Number(arg('apmb', 48)) * 1024 * 1024;
const PAGES = Number(arg('appages', 60));
const IMGS = Number(arg('apimgs', 240));
let FRAMES = arg('frames', '1425,4000,7000');
if (FRAMES === 'all') FRAMES = null; else if (FRAMES === 'step64') FRAMES = Array.from({ length: 149 }, (_, i) => i * 64); else FRAMES = FRAMES.split(',').map(Number);
const OUT = arg('out', path.join(HERE, '..', 'out', 'scheduler-report.json'));

const summary = J(path.join(DATA, 'assetpack/summary.json'));
const worldSprites = J(path.join(DATA, 'world-sprites.json'));
const masters = J(path.join(DATA, 'masters-mini.json'));
const camera = J(path.join(DATA, 'camera.json'));
const scene = new SceneReader(path.join(ROOT, 'playback/scene/samples/short-extra-fast'), { cacheLimit: 1 });
const entityIds = scene.entitiesIds();

const AP_SCHED_BASE_BOOST = 1.2, AP_SCHED_LITE_BOOST = 1.0, AP_SCHED_ALPHA = 0.08;
const metaCache = new Map(); let metaMissing = 0;
function apSlotUsable(slot) {
  const s = summary.sprites[String(slot)];
  if (!s || !s.u) return false;
  if (s.lite && !true) return false;                              // liteEnabled = true (default)
  if ((s.liteSource === 'decay-lite' || s.liteSource === 'decay-lite-tight') && !false) return false; // decayLite off
  return true;
}
function apMeta(slot) {
  if (metaCache.has(slot)) return metaCache.get(slot);
  const sum = summary.sprites[String(slot)];
  let meta = null;
  if (sum && sum.u) {
    const p = sum.lite ? (sum.metaUrl || path.join(LITE, 'sprite-' + slot + '.json')) : path.join(DATA, 'assetpack', 'sprite-' + slot + '.json');
    try { meta = J(p); if (sum.lite) { meta.lite = true; meta.liteRoot = sum.liteRoot || '/assetpack-lite/'; } } catch (_) { metaMissing++; meta = null; }
  }
  metaCache.set(slot, meta);
  return meta;
}
function apFrameFor(meta, d) {
  const isLite = !!(meta.lite || meta.materialization === 'lite_frames');
  const pageBase = isLite ? (meta.liteRoot || '/assetpack-lite/') : '/assetpack/';
  const fn = meta.frameNum | 0, fa = Math.max(1, meta.facetNum | 0);
  if (!(fn > 0)) return null;
  const facet = ((Math.trunc(d.facet) || 0) % fa + fa) % fa;
  const frame = ((Math.trunc(d.frame) || 0) % fn + fn) % fn;
  const row = meta.frames[facet * fn + frame];
  if (!row) return null;
  if (row[8]) return { blank: true };
  const pageIndex = row[0];
  const pg = meta.pages[pageIndex];
  if (!pg || !pg.main) return null;
  return { row, pg, pageIndex, mask: row[7] || 0, lite: isLite, url: pageBase + pg.main, root: pageBase, exp: (pg.w || 0) * (pg.h || 0) * 4 };
}

// --- app.js worldToScreen with default camera from camera.json (paused: no display interpolation) ---
function makeCam(f) {
  const fr = camera.frames[f] || camera.frames[0];
  return { u: fr[0], v: fr[1], s: 1, cx: 960, cy: 540, k: 48 };
}
function w2s(cam, x, y) { return [cam.cx + (x + y - cam.u) * cam.k * cam.s, cam.cy + ((y - x) / 2 - cam.v) * cam.k * cam.s]; }

function buildDrawables(f) {
  const rows = scene.rowsAtInternal(f).rows;
  const cam = makeCam(f);
  const drawables = [];
  for (const { index, row: x } of rows) {
    if (x.type === 20) continue;
    const [sx, sy] = w2s(cam, x.worldX, x.worldY);
    if (!NOCULL && (sx < -160 || sx > 2080 || sy < -180 || sy > 1260)) continue;     // R30-FOG default off
    const r = { i: entityIds[index], o: x.ownerId, m: x.masterId, t: x.type, x: x.worldX, y: x.worldY, f: x.facet ?? 0, s: x.spriteId, z: x.worldZ ?? 0, sp: x.sprites };
    const pushSlot = (slot, frame, order, ox, oy, source, baseIdx) => {
      const ws = worldSprites.entries[slot];
      if (!ws) return false;
      const pict = ws[0], dl = ws[7] || [];
      if (dl.length) {
        let any = false;
        for (let di = 0; di < dl.length; di++) {
          const d = dl[di]; const dws = worldSprites.entries[d[0]]; if (!dws) continue;
          const dpict = dws[0];
          if (!dpict || dpict === 'X') continue;
          const facet = d[4] >= 0 ? d[4] : r.f;
          const fr = (d[1] >= 0 && d[1] !== d[0]) ? d[1] : (frame ?? 0);
          drawables.push({ r, slot: d[0], pict: dpict, frame: fr, facet, order: order ?? 0, dl: dws[5] ?? 20, idx: baseIdx + di, source });
          any = true;
        }
        return any;
      }
      if (!pict || pict === 'X') return false;
      drawables.push({ r, slot, pict, frame: frame ?? 0, facet: r.f, order: order ?? 0, dl: ws[5] ?? 20, idx: baseIdx, source });
      return true;
    };
    let added = false;
    if (x.sprites && x.sprites.length) {
      for (let i = 0; i < x.sprites.length; i++) { const a = x.sprites[i]; if (pushSlot(a.spriteId, a.frame, a.order, a.offsetX, a.offsetY, 'activeSprite', i * 100)) added = true; }
    } else {
      const m = masters.masters[x.ownerId + ':' + x.masterId];
      if (m) {
        if (x.dead && m.d >= 0) added = pushSlot(m.d, 0, 60, 0, 0, 'master:deathSpriteId', 0);
        if (!added && m.s >= 0) added = pushSlot(m.s, 0, 60, 0, 0, 'master:spriteId', 0);
        if (!added && m.sp >= 0) added = pushSlot(m.sp, 0, 60, 0, 0, 'master:spawningSpriteId', 0);
      }
      if (!added && x.spriteId >= 0) added = pushSlot(x.spriteId, 0, 60, 0, 0, 'raw:spriteId', 0);
    }
  }
  drawables.sort((a, b) => a.dl - b.dl || (a.r.y - a.r.x) - (b.r.y - b.r.x) || a.order - b.order || a.r.i - b.r.i || a.idx - b.idx);
  return { rows: rows.length, drawables };
}

function plan(f, drawables) {
  const pages = new Map();
  for (const d of drawables) {
    if (!apSlotUsable(d.slot)) continue;
    const meta = apMeta(d.slot); if (!meta) continue;
    const fr = apFrameFor(meta, d); if (!fr || fr.blank) continue;
    const kind = fr.lite ? 'lite' : 'base';
    let it = pages.get(fr.url);
    if (!it) pages.set(fr.url, it = { key: fr.url, url: fr.url, kind, slot: d.slot, pageIndex: fr.pageIndex, exp: fr.exp, pg: fr.pg, ents: new Set(), drawables: 0, minDl: d.dl, layers: new Map() });
    it.ents.add(d.r.i ?? ('ix' + d.r.ix)); it.drawables++; if (d.dl < it.minDl) it.minDl = d.dl;
    // layersOn=false (layerPalette absent): no aux images
  }
  const pageList = [...pages.values()];
  const bundles = pageList.map((p) => {
    const auxBytes = 0;
    const score = (p.kind === 'base' ? AP_SCHED_BASE_BOOST : AP_SCHED_LITE_BOOST) * (p.ents.size + AP_SCHED_ALPHA * p.drawables);
    return { p, aux: [], auxBytes, effExp: p.exp + auxBytes, images: 1, score, dl: p.minDl ?? 20 };
  });
  bundles.sort((a, b) => (a.dl - b.dl) || (b.score / b.effExp) - (a.score / a.effExp) || b.score - a.score || a.p.key.localeCompare(b.p.key));
  const chosen = []; let effBytes = 0, images = 0;
  for (const b of bundles) {
    if (chosen.length >= PAGES) break;
    if (images + b.images > IMGS) continue;
    if (effBytes + b.effExp > BUDGET) continue;
    chosen.push(b); effBytes += b.effExp; images += b.images;
  }
  const chosenUrls = new Set(chosen.map((b) => b.p.url));
  const all = pageList.map((p) => ({ url: p.url, kind: p.kind, slot: p.slot, exp: p.exp, ents: p.ents.size, drawables: p.drawables, minDl: p.minDl, chosen: chosenUrls.has(p.url) }));
  // cliff-specific
  const cliffPages = all.filter((x) => x.slot === 1575);
  const cliffs = drawables.filter((d) => d.slot === 1575);
  return {
    frame: f, demandPages: pageList.length, selectedPages: chosen.length, images, effBytes,
    budgetMB: BUDGET / 1048576, pageSlots: PAGES, imgCap: IMGS,
    cliffDrawables: cliffs.length, cliffFacets: cliffs.map((d) => d.facet).sort((a, b) => a - b),
    cliffPagesDemanded: cliffPages.length, cliffPagesChosen: cliffPages.filter((x) => x.chosen).length,
    cliffPages, skippedPages: pageList.length - chosen.length,
    chosenCliffRank: chosen.map((b, i) => b.p.slot === 1575 ? i : -1).filter((i) => i >= 0),
  };
}

const frames = FRAMES || Array.from({ length: 9487 }, (_, i) => i);
const out = { generatedBy: 'sim_cliff_frames.mjs', settings: { budgetMB: BUDGET / 1048576, pageSlots: PAGES, imgCap: IMGS, layerPalette: false, liteEnabled: true, decayLite: false, fog: false, camera: 'camera.json paused' }, metaMissing, frames: [] };
const t0 = Date.now();
let minChosen = Infinity, badFrames = [];
for (const f of frames) {
  const { rows, drawables } = buildDrawables(f);
  const r = plan(f, drawables);
  r.rows = rows;
  out.frames.push(r);
  if (r.cliffDrawables > 0) {
    minChosen = Math.min(minChosen, r.cliffPagesChosen);
    if (r.cliffPagesChosen < r.cliffPagesDemanded) badFrames.push({ f, demand: r.cliffPagesDemanded, chosen: r.cliffPagesChosen, cliffDrawables: r.cliffDrawables, demandPages: r.demandPages, selectedPages: r.selectedPages });
  }
}
out.summary = { framesRun: frames.length, ms: Date.now() - t0, minCliffPagesChosenWhenDemanded: minChosen === Infinity ? null : minChosen, badFrames: badFrames.slice(0, 60), badFrameCount: badFrames.length, metaMissing };
fs.writeFileSync(OUT, JSON.stringify(out));
const withCliff = out.frames.filter((x) => x.cliffDrawables > 0);
console.log(JSON.stringify({ settings: out.settings, metaMissing, framesRun: frames.length, ms: out.summary.ms, framesWithCliffDrawables: withCliff.length, minChosen, bad: badFrames.length, sample: withCliff.slice(0, 5).map((x) => ({ f: x.frame, cliffDrawables: x.cliffDrawables, demand: x.cliffPagesDemanded, chosen: x.cliffPagesChosen, pages: x.demandPages, sel: x.selectedPages, rank: x.chosenCliffRank })) }, null, 1));
