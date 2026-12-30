#!/usr/bin/env node
// R52 hpraw: offline byte-identity check of the candidate compactRow vs the public (unpatched) one.
// For the 18 R45 anchor frames + 8 R51 sample frames, build the full frame row arrays with both functions and
// compare JSON strings. Also report the payload size delta with the ?hpraw=1 field present.
// Read-only: no browser, no server, no network. Prints one JSON document to stdout.
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { pathToFileURL } from 'node:url';

const here = path.dirname(new URL(import.meta.url).pathname);
const gui = process.argv[2] ? path.resolve(process.argv[2]) : path.resolve(here, '../../../..');
const cand = path.resolve(here, '../cand');
const pubSrc = fs.readFileSync(path.join(gui, 'server.mjs'), 'utf8');
const candSrc = fs.readFileSync(path.join(cand, 'server.mjs'), 'utf8');

function loadCompact(src) {
  const start = src.indexOf('function compactRow(');
  const end = src.indexOf('\nfunction framePayload');
  if (start < 0 || end < start) throw new Error('compactRow not found');
  const ctx = { entityIds: null, Math, Number, Array, Object };
  vm.createContext(ctx);
  vm.runInContext(src.slice(start, end) + '\nthis.compactRow = compactRow;', ctx);
  return ctx;
}

const ANCHORS = [1425, 1463, 1546, 1666, 1751, 1901, 2338, 2375, 6306, 6323, 6469, 6502, 6527, 6567, 6594, 6618, 6622, 7413];
const R51 = [0, 500, 1425, 2338, 4515, 6306, 7413, 9486];
const FRAMES = [...new Set([...ANCHORS, ...R51])].sort((a, b) => a - b);

const { SceneReader } = await import(pathToFileURL(path.join(gui, 'server/scene-reader.mjs')).href);
const sr = new SceneReader(path.join(gui, '../scene/samples/short-extra-fast'), { cacheLimit: 1, validateHash: false });
const ids = sr.entitiesIds();
const pub = loadCompact(pubSrc), cd = loadCompact(candSrc);
pub.entityIds = cd.entityIds = ids;

const out = { schema: 'r52-hpraw/payload-compare/1', frames: FRAMES, perFrame: [], totals: { rows: 0, rowsWithRaw: 0, defaultByteIdentical: true, rawAddsHpRawOnly: true, defaultBytes: 0, rawBytes: 0 } };
for (const f of FRAMES) {
  const { rows } = sr.rowsAtInternal(f);
  const pubRows = rows.map(({ index, row }) => pub.compactRow(index, row));
  const candDefault = rows.map(({ index, row }) => cd.compactRow(index, row, false));
  const candUndef = rows.map(({ index, row }) => cd.compactRow(index, row));
  const candRaw = rows.map(({ index, row }) => cd.compactRow(index, row, true));
  const s0 = JSON.stringify(pubRows), s1 = JSON.stringify(candDefault), s2 = JSON.stringify(candUndef), s3 = JSON.stringify(candRaw);
  const ident = s0 === s1 && s0 === s2;
  if (!ident) out.totals.defaultByteIdentical = false;
  let nRaw = 0;
  for (let i = 0; i < candRaw.length; i++) {
    const a = { ...candRaw[i] }; const had = Object.prototype.hasOwnProperty.call(a, 'hpRaw'); const rawv = a.hpRaw; delete a.hpRaw;
    if (had) { nRaw++; if (!(Number.isFinite(rawv))) out.totals.rawAddsHpRawOnly = false; }
    if (JSON.stringify(a) !== JSON.stringify(pubRows[i])) out.totals.rawAddsHpRawOnly = false;
    // the raw value must equal the source f32
    if (had && rawv !== rows[i].row.hpDisplay) out.totals.rawAddsHpRawOnly = false;
  }
  out.totals.rows += rows.length; out.totals.rowsWithRaw += nRaw;
  out.totals.defaultBytes += s0.length; out.totals.rawBytes += s3.length;
  out.perFrame.push({ frame: f, rows: rows.length, rowsWithRaw: nRaw, defaultRowsByteIdentical: ident, defaultBytes: s0.length, rawBytes: s3.length });
}
out.totals.defaultBytesIdentical = out.totals.defaultByteIdentical;
out.totals.rawDeltaBytes = out.totals.rawBytes - out.totals.defaultBytes;
console.log(JSON.stringify(out));
