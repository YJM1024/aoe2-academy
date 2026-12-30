#!/usr/bin/env node
// R52 hpraw: read-only offline scan of the GOSCENE2 actor rows (short-extra-fast sample) for the effect of the
// server's 0.1 rounding on the integer HP the engine's world health bar uses.
// Engine: HealthBarDraw 0x1030cae38 — int HP = fcvtzs(hpDisplay) (0x1030caed8 / 0x1030caeec, or the 0x1030caf98 /
// 0x1030cafa4 branch), gate cmp w23,#1 @0x1030cb188, fill ratio ucvtf(intHp)/ucvtf(intMax) @0x1030cb424.
// Current default: server.mjs compactRow row.hp = round(hpDisplay*10)/10; app.js hpBarSpec ratio = r.hp/r.mh and
// fill = round(fillW*ratio) (both read the rounded value).
// Writes one JSON document to stdout. No browser, no server, no network, no file writes.
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const guiDir = process.argv[2] || path.resolve(import.meta.dirname, '../../../..');
const { SceneReader } = await import(pathToFileURL(path.join(guiDir, 'server/scene-reader.mjs')).href);
const sceneDir = path.join(guiDir, '../scene/samples/short-extra-fast');
const sr = new SceneReader(sceneDir, { cacheLimit: 1, validateHash: false });
const ids = sr.entitiesIds();
const tl = JSON.parse((await import('node:fs')).readFileSync(path.join(guiDir, 'data/timeline.json'), 'utf8'));
const N = tl.frameTimes.length;

const ANCHORS = [1425, 1463, 1546, 1666, 1751, 1901, 2338, 2375, 6306, 6323, 6469, 6502, 6527, 6567, 6594, 6618, 6622, 7413];
const anchorSet = new Set(ANCHORS);
const FILLW = 28; // s14=1: w24=32, border=2 -> fillW = 32-2*2

const out = {
  schema: 'r52-hpraw/scan/1',
  sceneDir,
  frames: N,
  rule: {
    engineIntHp: 'trunc(f32 hpDisplay) (fcvtzs toward zero)',
    currentWireHp: 'round(hpDisplay*10)/10 (server.mjs compactRow)',
    curFillPx: 'Math.round(28 * (round(hpDisplay*10)/10 / maxHp))  [app.js drawHpBars fillW=28, ratio=r.hp/r.mh, rounded hp NOT truncated]',
    rawFillPx: 'Math.round(28 * (trunc(hpDisplay) / maxHp))  [engine: fcvtzs int HP / int maxHp, then a fill-pixel proxy]',
  },
  totals: { rows: 0, rowsWithHp: 0, rowsWithHpFinite: 0, rowsMaxHpMissing: 0, maxHpNonInteger: 0,
    nonIntegerRawF32: 0, roundedEqualsRaw: 0, roundedDiffers: 0, truncDiffers: 0, gateDiffers: 0, fillPxDiffers: 0,
    entitiesTruncDiffers: 0, entitiesGateDiffers: 0, entitiesFillPxDiffers: 0,
    fillPxDiffersRoundOnlyBothTruncate: 0, fillPxDiffersNoTruncVsTrunc: 0 },
  byFrameTruncDiffers: {},
  byFrameFillPxDiffers: {},
  entitySets: { trunc: new Set(), gate: new Set(), fillPx: new Set() },
  anchorDiffs: [],
  examples: [],
  maxAbsDiff: 0,
  diffSamples: [],
};
let prevKey, prevRaw, prevRounded;

for (let f = 0; f < N; f++) {
  const { rows } = sr.rowsAtInternal(f);
  for (const { index, row } of rows) {
    out.totals.rows++;
    const raw = row.hpDisplay;
    if (raw === null || raw === undefined) continue;
    out.totals.rowsWithHp++;
    if (!Number.isFinite(raw)) continue;
    out.totals.rowsWithHpFinite++;
    const mh = row.maxHp;
    if (mh === null || mh === undefined) { out.totals.rowsMaxHpMissing++; continue; }
    if (!Number.isInteger(mh)) out.totals.maxHpNonInteger++;
    const rounded = Math.round(raw * 10) / 10;
    if (rounded === raw) out.totals.roundedEqualsRaw++; else out.totals.roundedDiffers++;
    if (Math.abs(raw - Math.round(raw)) > 1e-6) out.totals.nonIntegerRawF32++;
    const tRaw = Math.trunc(raw), tRnd = Math.trunc(rounded);
    const d = Math.abs(rounded - raw);
    if (d > out.maxAbsDiff) out.maxAbsDiff = d;
    const id = ids[index];
    if (tRaw !== tRnd) {
      out.totals.truncDiffers++;
      out.byFrameTruncDiffers[f] = (out.byFrameTruncDiffers[f] || 0) + 1;
      out.entitySets.trunc.add(id);
      if (out.diffSamples.length < 40) out.diffSamples.push({ frame: f, id, raw, rounded, tRaw, tRnd, mh });
    }
    // current app.js gate: r.hp = rounded (not truncated) >= 1 ; candidate gate: trunc(raw) >= 1
    const gateNow = rounded >= 1 && mh >= 1, gateRaw = tRaw >= 1 && mh >= 1;
    if (gateNow !== gateRaw) {
      out.totals.gateDiffers++;
      out.entitySets.gate.add(id);
    }
    // fill pixels: current = Math.round(28 * (rounded / mh)) (app.js drawHpBars, rounded hp not truncated);
    // candidate = Math.round(28 * (trunc(raw) / mh)). Continuous coverage of the engine is a separate question (R50).
    if (mh >= 1) {
      const cur = Math.max(0, Math.min(FILLW, Math.round(FILLW * (gateNow ? rounded / mh : 0))));
      const nxt = Math.max(0, Math.min(FILLW, Math.round(FILLW * (gateRaw ? tRaw / mh : 0))));
      if (cur !== nxt) {
        out.totals.fillPxDiffers++;
        out.byFrameFillPxDiffers[f] = (out.byFrameFillPxDiffers[f] || 0) + 1;
        out.entitySets.fillPx.add(id);
        if (anchorSet.has(f)) out.anchorDiffs.push({ frame: f, id, raw, rounded, mh, tRaw, tRnd, curFillPx: cur, rawFillPx: nxt, gateNow, gateRaw });
        // breakdown 1: both sides TRUNCATE; only difference is the 0.1 rounding of the wire value
        const pxRoundTruncCur = Math.max(0, Math.min(FILLW, Math.round(FILLW * (tRnd >= 1 ? tRnd / mh : 0))));
        if (pxRoundTruncCur !== nxt) out.totals.fillPxDiffersRoundOnlyBothTruncate++;
        // breakdown 2: current = no truncation, candidate = trunc raw; difference from the missing fcvtzs
        else out.totals.fillPxDiffersNoTruncVsTrunc++;
      }
    }
  }
}

out.totals.entitiesTruncDiffers = out.entitySets.trunc.size;
out.totals.entitiesGateDiffers = out.entitySets.gate.size;
out.totals.entitiesFillPxDiffers = out.entitySets.fillPx.size;
out.entitySets = { truncCount: out.entitySets.trunc.size, gateCount: out.entitySets.gate.size,
  fillPxCount: out.entitySets.fillPx.size, sample: [...out.entitySets.fillPx].slice(0, 30) };
out.anchors = ANCHORS;
out.anchorFrameDiffCounts = Object.fromEntries(ANCHORS.map((f) => [String(f), { trunc: out.byFrameTruncDiffers[f] || 0, fillPx: out.byFrameFillPxDiffers[f] || 0 }]));
out.byFrameTruncDiffers = Object.entries(out.byFrameTruncDiffers).map(([k, v]) => [Number(k), v]).sort((a, b) => a[0] - b[0]);
out.byFrameFillPxDiffers = Object.entries(out.byFrameFillPxDiffers).map(([k, v]) => [Number(k), v]).sort((a, b) => a[0] - b[0]);
out.rule.note = 'fillPx only compares Math.round(fillW*ratio) on the two HP inputs; it does not claim the engine used round.';
console.log(JSON.stringify(out));
