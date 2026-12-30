// R51 r51-hpgeo-data: read-only probe of what the offline scene rows / data files
// actually contain, for the R50 hp-bar geometry asks (overlay anchor, entity rects,
// integer hp/maxHp, UI scale).
// Usage: node verify_offline_fields.mjs [gameUiDir]
// Writes nothing. Prints one JSON document to stdout.
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const guiDir = process.argv[2] || path.resolve(import.meta.dirname, '../../..');
const { SceneReader } = await import(pathToFileURL(path.join(guiDir, 'server/scene-reader.mjs')).href);
const sceneDir = path.join(guiDir, '../scene/samples/short-extra-fast');
const sr = new SceneReader(sceneDir, { cacheLimit: 4, validateHash: false });
const ids = sr.entitiesIds();

const FRAMES = [0, 500, 1425, 2338, 4515, 6306, 7413, 9486];
const out = { sceneDir, frames: FRAMES, rows: {}, hp: {}, sprites: {}, sections: {}, staticTables: {} };

// ---- per-row probes -------------------------------------------------------
let tot = 0, nonInt = 0, diffTruncRound = 0, mhMissing = 0, mhNonInt = 0, mhN = 0;
let spEntries = 0, spOffNonzero = 0, hpDiff = 0, rowsWithHp = 0;
const examples = [];
const KEYS = new Set();
for (const f of FRAMES) {
  const { rows } = sr.rowsAtInternal(f);
  for (const { index, row } of rows) {
    for (const k of Object.keys(row)) KEYS.add(k);
    if (row.hpDisplay !== null && row.hpDisplay !== undefined) {
      tot++; rowsWithHp++;
      const r1 = Math.round(row.hpDisplay * 10) / 10;
      if (Math.abs(row.hpDisplay - Math.round(row.hpDisplay)) > 1e-6) nonInt++;
      if (Math.trunc(r1) !== Math.trunc(row.hpDisplay)) {
        diffTruncRound++;
        if (examples.length < 10) examples.push({ frame: f, id: ids[index], raw: row.hpDisplay, serverRounded: r1,
          truncRaw: Math.trunc(row.hpDisplay), truncServer: Math.trunc(r1) });
      }
      if (row.hpDisplay !== row.hp) hpDiff++;
    }
    if (row.maxHp !== null && row.maxHp !== undefined) { mhN++; if (!Number.isInteger(row.maxHp)) mhNonInt++; } else mhMissing++;
    for (const s of (row.sprites || [])) { spEntries++; if (s.offsetX || s.offsetY) spOffNonzero++; }
  }
}
out.rows.rowKeys = [...KEYS].sort();
out.rows.framesSampled = FRAMES.length;
out.rows.rowsWithHp = rowsWithHp;
out.hp.totalWithHp = tot;
out.hp.nonIntegerRawHp = nonInt;
out.hp.hpDisplayDiffersFromHp = hpDiff;
out.hp.maxHpPresent = mhN;
out.hp.maxHpNonInteger = mhNonInt;
out.hp.maxHpMissing = mhMissing;
out.hp.serverRounding0p1ChangesTruncatedInt = diffTruncRound;
out.hp.examples = examples;
out.sprites.entriesSampled = spEntries;
out.sprites.nonzeroOffsetXY = spOffNonzero;

// ---- targeted entities (R50 offset evidence) -----------------------------
const wanted = new Map([[2338, [3940]], [2375, [3940]], [1463, [3890]], [1666, [4003]]]);
out.rows.targets = [];
for (const [f, want] of wanted) {
  const { rows } = sr.rowsAtInternal(f);
  const byId = new Map(rows.map(({ index, row }) => [ids[index], row]));
  for (const id of want) {
    const r = byId.get(id);
    if (!r) continue;
    out.rows.targets.push({ frame: f, id, hp: r.hp, hpDisplay: r.hpDisplay, maxHp: r.maxHp,
      worldX: r.worldX, worldY: r.worldY, worldZ: r.worldZ, type: r.type, masterId: r.masterId,
      sprites: r.sprites });
  }
}

// ---- section / static-table probes ----------------------------------------
const sec = sr.section('sprites');
out.sections.scene = sr.manifest.sections.map((s) => s.name);
out.sections.hasUiScaleSetting = false;
const mp = sr.section('map');
out.sections.mapKeys = Object.keys(mp);
out.sections.mapHasSettings = Object.prototype.hasOwnProperty.call(mp, 'settings');
const fin = sr.section('final');
out.sections.finalKeys = Object.keys(fin);
out.sections.finalWorldKeys = fin.world ? Object.keys(fin.world) : null;

let nzBox = 0, withDl = 0, nn = 0;
for (const e of sec.entries) {
  if (!e) continue; nn++;
  if (e.boxX1 || e.boxY1 || e.boxX2 || e.boxY2) nzBox++;
  if (e.drawList && e.drawList.length) withDl++;
}
out.staticTables.sprites = { count: sec.count, nonNull: nn, nonzeroBox: nzBox, withDrawList: withDl };
out.staticTables.hpBarSpriteEntries = [1096, 1102, 1109, 1119].map((id) => {
  const e = sec.entries[id];
  return e ? { id, frameNum: e.frameNum, facetNum: e.facetNum, boxX1: e.boxX1, boxY1: e.boxY1,
    boxX2: e.boxX2, boxY2: e.boxY2, drawListLen: (e.drawList || []).length } : { id, missing: true };
});

// data/*.json files: any UI-scale-like keys?
const dataDir = path.join(guiDir, 'data');
const dataFiles = fs.readdirSync(dataDir).filter((n) => n.endsWith('.json'));
const uiScaleHits = [];
for (const fn of dataFiles) {
  const txt = fs.readFileSync(path.join(dataDir, fn), 'utf8');
  if (/uiScale|ui_scale|UIScale|"uiscale"|"uiMag"/i.test(txt)) uiScaleHits.push(fn);
}
out.staticTables.dataFiles = dataFiles.length;
out.staticTables.dataFilesWithUiScaleKey = uiScaleHits;

// server.mjs rounding line (informational)
const srv = fs.readFileSync(path.join(guiDir, 'server.mjs'), 'utf8').split('\n');
out.server = { hpRoundLine: srv.find((l) => l.includes('x.hpDisplay')) || null };

console.log(JSON.stringify(out, null, 1));
sr.close();
