// Cross-check probe bar sets against the rule table: active window = latest drop <= f with frameTime(f) < expiry.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const WORK = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const GUI = path.resolve(WORK, '../../..');
const ft = JSON.parse(fs.readFileSync(path.join(GUI, 'data/timeline.json'), 'utf8')).frameTimes;
const T = JSON.parse(fs.readFileSync(path.join(WORK, 'cand/snapshot/hp-window-drops.json'), 'utf8')).dropsByEntity;
const P = JSON.parse(fs.readFileSync(path.join(WORK, 'results/probe/probe-hpwin.json'), 'utf8'));
function active(id, f) { const a = T[id]; if (!a) return false; let lo = 0, hi = a.length - 1, ans = -1; while (lo <= hi) { const m = (lo + hi) >> 1; if (a[m][0] <= f) { ans = m; lo = m + 1; } else hi = m - 1; } return ans >= 0 && ft[f] < a[ans][1]; }
const out = { generatedAt: new Date().toISOString(), frames: [] };
for (const f of [0, 126, 4749, 6495, 9402]) {
  const d = P.variants.default.frames.find((x) => x.frame === f).info.hp.ids.map((b) => b.id);
  const l = P.variants.legacy.frames.find((x) => x.frame === f).info.hp.ids.map((b) => b.id);
  const ds = new Set(d), ls = new Set(l);
  out.frames.push({ frame: f, defaultBars: d.length, legacyBars: l.length,
    defaultAllActive: d.every((id) => active(id, f)), legacyExpiredCount: l.filter((id) => !active(id, f)).length,
    legacySubsetOfDefault: l.every((id) => ds.has(id)), onlyDefaultCount: d.filter((id) => !ls.has(id)).length,
    activePositiveIds: Object.keys(T).filter((id) => Number(id) > 0 && active(id, f)).length });
}
fs.writeFileSync(path.join(WORK, 'results/probe/probe-analysis.json'), JSON.stringify(out, null, 2));
console.log(JSON.stringify(out.frames, null, 0));
