// Count entities with an active damage window per frame (sweep over [dropFrame, expiry) intervals involving world time).
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const WORK = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const GUI = path.resolve(WORK, '../../..');
const ft = JSON.parse(fs.readFileSync(path.join(GUI, 'data/timeline.json'), 'utf8')).frameTimes;
function counts(tbl) {
  // for each drop [frame, expiry] -> active frames f with frameTime(f) < expiry and f >= dropFrame
  const diff = new Int32Array(ft.length + 1);
  for (const arr of Object.values(tbl.dropsByEntity)) for (const [f, exp] of arr) {
    // last frame with frameTime < exp
    let lo = f, hi = ft.length - 1, ans = f - 1;
    while (lo <= hi) { const m = (lo + hi) >> 1; if (ft[m] < exp) { ans = m; lo = m + 1; } else hi = m - 1; }
    if (ans >= f) { diff[f]++; diff[ans + 1]--; }
  }
  const out = new Int32Array(ft.length); let cur = 0;
  for (let i = 0; i < ft.length; i++) { cur += diff[i]; out[i] = cur; }
  return out;
}
const R = JSON.parse(fs.readFileSync(path.join(WORK, 'results/hp-window-drops.rebuilt.json'), 'utf8'));
const D = JSON.parse(fs.readFileSync(path.join(WORK, 'results/r46-hp-window-drops.json'), 'utf8'));
const cr = counts(R), cd = counts(D);
const anchors = [126, 127, 4740, 4749, 4750, 6490, 6494, 6495, 7413, 7985, 7990, 8110, 8116, 9400, 9402, 9486];
const rows = anchors.map((f) => ({ frame: f, rebuilt: cr[f], r46: cd[f] }));
let maxR = 0, maxRf = 0, maxD = 0, maxDf = 0;
for (let i = 0; i < ft.length; i++) { if (cr[i] > maxR) { maxR = cr[i]; maxRf = i; } if (cd[i] > maxD) { maxD = cd[i]; maxDf = i; } }
const out = { generatedAt: new Date().toISOString(), rule: 'active windows per frame = number of entities whose latest dropFrame<=f satisfies frameTime(f) < expiry', anchors: rows, maxRebuilt: { frame: maxRf, windows: maxR }, maxR46: { frame: maxDf, windows: maxD }, frame0: { rebuilt: cr[0], r46: cd[0] } };
fs.writeFileSync(path.join(WORK, 'results/window-stats.json'), JSON.stringify(out, null, 2));
console.log(JSON.stringify(out, null, 1));
