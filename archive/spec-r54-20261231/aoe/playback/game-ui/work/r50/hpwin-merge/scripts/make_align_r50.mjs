#!/usr/bin/env node
// Derive scripts/align_r50.mjs from work/r48/e1b-align/scripts/align_r48.mjs (same method, new snapshot/lock/output).
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const WORK = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
let s = fs.readFileSync(path.join(WORK, '../../r48/e1b-align/scripts/align_r48.mjs'), 'utf8');
const rep = (a, b) => { if (!s.includes(a)) throw new Error('missing: ' + a.slice(0, 70)); s = s.split(a).join(b); };
rep("const SNAP = path.join(GUI, 'work/r47/tour/snapshot'); // verified byte-identical to public (459 files) before run",
    "const SNAP = path.join(GUI, 'work/r50/hpwin-merge/cand/snapshot'); // R50 candidate snapshot (public 0710984e + HPWIN patch + hp-window-drops.json)");
rep("const RESULTS = path.join(WORK, 'results');", "const RESULTS = path.join(WORK, 'results', 'e1b');");
rep("const LOCK = path.join(GUI, 'work/r48/.chrome-lock');", "const LOCK = path.join(GUI, 'work/r50/.chrome-lock');");
rep("const EXPECT_APP_SHA = 'c377afeeb2c9ea0b3c71c3d094d17d7232c7d6aaf29a8d8f798cdded14fe9f99';",
    "const PUBLIC_APP_SHA = '0710984e9dce0c5703478eaa67e9f3f78a562e2023ad2b6fee8c08f759fb0b0e';\nconst EXPECT_APP_SHA = '2ec6dd0a45c6f46efce2738a34ef2a70442e316843b036cfb33942cfd224449d';");
rep("const EXPECT_APP_BYTES = 419757;", "const EXPECT_APP_BYTES = 426255;");
rep("`r48-e1b-align ${stamp()} pid=${process.pid}\\n`", "`r50-hpwin-merge ${stamp()} pid=${process.pid}\\n`");
rep("schema: 'aoe-r48-e1b-align-run/1'", "schema: 'aoe-r50-hpwin-merge-e1b-run/1'");
rep("workDir: 'playback/game-ui/work/r48/e1b-align'", "workDir: 'playback/game-ui/work/r50/hpwin-merge'");
rep("snapshot: 'work/r47/tour/snapshot (verified byte-identical to public at start/end)'",
    "snapshot: 'work/r50/hpwin-merge/cand/snapshot (public 0710984e + HPWIN default-on patch; verified at start/end vs EXPECT_APP_SHA)'");
// verifySnapshot in R48 compared PUB vs SNAP; here SNAP deliberately differs (app.js patched + extra hp-window-drops.json).
// Rewrite it to check the candidate snapshot self-consistency instead of equality with public.
const vsStart = s.indexOf('function verifySnapshot() {');
const vsEnd = s.indexOf('\n}', vsStart) + 2;
if (vsStart < 0 || vsEnd < 2) throw new Error('verifySnapshot not found');
const NEW_VS = `function verifySnapshot() {
  const rels = walk(PUB); const snapRels = walk(SNAP);
  const missing = snapsOnlyMissing(rels, snapRels); // public files absent from snapshot
  const extra = snapRels.filter((r) => !rels.includes(r) || r === 'hp-window-drops.json' || r === 'app.js.base0710984e');
  const mism = []; let n = 0;
  // every public file other than app.js must be byte-identical to the snapshot entry (shared read-only file)
  for (const r of rels) { if (r === 'app.js' || r === 'app.js.orig') continue; const c = cmpFile(r); n++; if (!c.equal) mism.push(r); }
  const app = { rel: 'app.js', shaPub: sha(fs.readFileSync(path.join(PUB, 'app.js'))), shaSnap: sha(fs.readFileSync(path.join(SNAP, 'app.js'))), bytesSnap: fs.statSync(path.join(SNAP, 'app.js')).size };
  const appOk = app.shaSnap === EXPECT_APP_SHA && app.bytesSnap === EXPECT_APP_BYTES;
  const pubOk = app.shaPub === PUBLIC_APP_SHA;
  const drops = fs.existsSync(path.join(SNAP, 'hp-window-drops.json')) ? sha(fs.readFileSync(path.join(SNAP, 'hp-window-drops.json'))) : null;
  return { checkedAt: stamp(), publicFiles: rels.length, snapshotFiles: snapRels.length, compared: n, missing, extra, mismatches: mism, app, publicUnchanged: pubOk, appOk, dropsSha256: drops, ok: missing.length === 0 && mism.length === 0 && appOk && pubOk };
}
function snapsOnlyMissing(rels, snapRels) { return rels.filter((r) => !snapRels.includes(r)); }`;
s = s.slice(0, vsStart) + NEW_VS + s.slice(vsEnd);
fs.writeFileSync(path.join(WORK, 'scripts/align_r50.mjs'), s);
console.log('written', s.length);
