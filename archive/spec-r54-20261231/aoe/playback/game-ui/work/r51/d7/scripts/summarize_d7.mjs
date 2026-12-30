#!/usr/bin/env node
// R51: summarize work/r51/d7/results/r51-d7-r*.json and compare frame1200 PNG sha256 with the R26 golden and the R50 D7 rounds.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const R26 = path.resolve(ROOT, '..', '..', 'w5-r26-perf');
const GOLDEN = '6ab53c212269b1866b5a36f12c1c4f4efbb0e00a8b789c60ff956e5c89ec4cd4';
const N = Number(process.env.ROUNDS || 9);
const TAG = process.env.TAG || 'r51-d7';
const R50D7 = path.resolve(ROOT, '..', '..', 'r50', 'd7');
const sha = (buf) => crypto.createHash('sha256').update(buf).digest('hex');
const rows = [];
for (let i = 1; i <= N; i++) {
  const jp = path.join(ROOT, 'results', `${TAG}-r${i}.json`);
  const pp = path.join(ROOT, 'shots', `${TAG}-r${i}-frame1200.png`);
  const row = { round: i, json: path.relative(ROOT, jp), png: path.relative(ROOT, pp), jsonExists: fs.existsSync(jp), pngExists: fs.existsSync(pp) };
  try {
    const r = JSON.parse(fs.readFileSync(jp, 'utf8'));
    row.label = r.label; row.generated_at = r.generated_at; row.finishedAt = r.finishedAt;
    row.durationMs = r.finishedAt && r.generated_at ? Date.parse(r.finishedAt) - Date.parse(r.generated_at) : null;
    row.fatal = r.fatal || null;
    row.consoleErrors = r.consoleErrors || [];
    row.shotSha256 = r.shot?.sha256 || null; row.shotBytes = r.shot?.bytes ?? null;
    row.shotWidth = r.shot?.width ?? null; row.shotHeight = r.shot?.height ?? null;
    row.beforeFrame = r.before?.frame ?? null; row.playing = r.before?.playing ?? null;
    row.beforeDataFrame = r.beforeFrameStats?.frame ?? null;
    row.afterDataFrame = r.afterFrameStats?.frame ?? null;
    row.gotoFrameMs = r.gotoFrameMs ?? null; row.windowMs = r.windowMs ?? null;
    row.heapMB = r.before?.heapMB ?? null; row.rendersBefore = r.before?.renders ?? null; row.rendersAfter = r.after?.renders ?? null;
    row.inputs = { appSha256: r.inputs?.appSha256, appCssSha256: r.inputs?.appCssSha256, indexHtmlSha256: r.inputs?.indexHtmlSha256, uiFontsSha256: r.inputs?.uiFontsJsSha256, query: r.inputs?.query, frame: r.inputs?.frame, playMs: r.inputs?.playMs, disableGpu: r.inputs?.disableGpu, chromeHeadless: r.inputs?.chromeHeadless };
    row.loadavgAtStart = r.loadavgAtStart; row.loadavgAtEnd = r.loadavgAtEnd;
  } catch (e) { row.parseError = String(e); }
  if (fs.existsSync(pp)) {
    const buf = fs.readFileSync(pp);
    row.pngBytesOnDisk = buf.length; row.pngSha256OnDisk = sha(buf);
    row.pngWidth = buf.readUInt32BE(16); row.pngHeight = buf.readUInt32BE(20);
  }
  row.matchesGolden = row.pngSha256OnDisk === GOLDEN;
  rows.push(row);
}
const goldenFiles = [];
for (let i = 1; i <= 9; i++) {
  const p = path.join(R26, 'shots', 'perf', `r26-final-clean-r${i}-frame1200.png`);
  if (fs.existsSync(p)) {
    const b = fs.readFileSync(p);
    goldenFiles.push({ file: path.relative(ROOT, p), bytes: b.length, sha256: sha(b), matchesGolden: sha(b) === GOLDEN });
  }
}
const goldenPaths = [...new Set(goldenFiles.map((x) => x.sha256))];
const g = goldenFiles.find((x) => x.matchesGolden);
const goldenPng = g ? fs.readFileSync(path.join(ROOT, g.file)) : null;
const allMatch = rows.length === N && rows.every((r) => r.matchesGolden && r.pngExists && r.shotSha256 === r.pngSha256OnDisk);
const allNoErr = rows.every((r) => Array.isArray(r.consoleErrors) && r.consoleErrors.length === 0 && !r.fatal);
const appSha = [...new Set(rows.map((r) => r.inputs?.appSha256))];
const summary = {
  schema: 'aoe-r51-d7-summary/1', generated_at: new Date().toISOString(), tag: TAG, n: N,
  golden: { sha256: GOLDEN, bytes: 3351844, source: path.relative(ROOT, path.join(R26, 'shots', 'perf', 'r26-final-clean-r1-frame1200.png')), r26Files: goldenFiles, r26DistinctShas: goldenPaths, r26All9Match: goldenFiles.length === 9 && goldenFiles.every((x) => x.matchesGolden) },
  rounds: rows,
  verdict: {
    allRoundsGolden: allMatch, allConsoleErrorsEmpty: allNoErr,
    distinctPngShas: [...new Set(rows.map((r) => r.pngSha256OnDisk))],
    distinctAppShas: appSha,
    d7PassByLiteralThreshold: allMatch && allNoErr && appSha.length === 1 && appSha[0] === '2ec6dd0a45c6f46efce2738a34ef2a70442e316843b036cfb33942cfd224449d',
    ratio: allMatch && allNoErr ? 1.0 : 0.0,
  },
};
if (goldenPng && rows.every((r) => r.pngExists)) {
  summary.byteCompare = rows.map((r) => {
    const b = fs.readFileSync(path.join(ROOT, r.png));
    return { round: r.round, sameBytes: Buffer.compare(b, goldenPng) === 0, len: b.length, goldenLen: goldenPng.length };
  });
}
// R50 D7 comparison (previous default 0710984e, N=9 rounds)
try {
  const r50 = [];
  for (let i = 1; i <= 9; i++) {
    const p = path.join(R50D7, 'shots', `r50-d7-r${i}-frame1200.png`);
    if (fs.existsSync(p)) { const b = fs.readFileSync(p); r50.push({ round: i, sha256: sha(b), bytes: b.length }); }
  }
  const distinct = [...new Set(r50.map((x) => x.sha256))];
  const r51Distinct = [...new Set(rows.map((r) => r.pngSha256OnDisk))];
  summary.vsR50 = {
    r50Dir: path.relative(ROOT, R50D7), r50Rounds: r50.length, r50DistinctShas: distinct,
    sameAsR50Png: r51Distinct.length === 1 && r51Distinct[0] === distinct[0],
    r51DistinctShas: r51Distinct,
    verdict: 'D7 compares each R51 round among themselves (determinism) and the frame-1200 PNG against the literal R26 golden; the R50 D7 set (14dd070b...) is recorded for change attribution only and is NOT the pass threshold for R51 (default changed after hpwin merge).',
    byteCompareToR50: rows.map((r) => { const b = fs.readFileSync(path.join(ROOT, r.png)); const g = fs.existsSync(path.join(R50D7, 'shots', 'r50-d7-r1-frame1200.png')) ? fs.readFileSync(path.join(R50D7, 'shots', 'r50-d7-r1-frame1200.png')) : null; return { round: r.round, sameBytesAsR50: g ? Buffer.compare(b, g) === 0 : null, len: b.length, r50Len: g ? g.length : null }; }),
  };
} catch (e) { summary.vsR50 = { error: String(e) }; }
fs.writeFileSync(path.join(ROOT, 'results', 'd7-summary.json'), JSON.stringify(summary, null, 1));
console.log(JSON.stringify(summary.verdict, null, 1));
console.log('round  sha256                                                            bytes      errs  frame(data/before/after) gotoMs windowMs heapMB');
for (const r of rows) console.log(String(r.round).padStart(2), r.pngSha256OnDisk, String(r.pngBytesOnDisk).padStart(8), String(r.consoleErrors?.length ?? '?').padStart(3), `${r.beforeDataFrame}/${r.beforeFrame}/${r.afterDataFrame}`.padStart(18), String(r.gotoFrameMs).padStart(6), String(r.windowMs).padStart(6), String(r.heapMB).padStart(6), r.matchesGolden ? 'GOLDEN' : 'DIFF', r.fatal ? 'FATAL' : '');
