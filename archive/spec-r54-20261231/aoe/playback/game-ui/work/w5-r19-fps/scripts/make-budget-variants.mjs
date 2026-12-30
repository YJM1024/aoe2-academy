// W5-R19 follow-up: work-only budget variants derived from the opt2-cellcache variant.
//  - opt2-b16 / b8 / b4 : cell-cache LRU budget lowered to 16 MiB / 8 MiB / 4 MiB (tint cache kept).
//  - opt2-notint        : tint secondary cache lookup/store disabled (tint recomputed on every cell miss); budget 32 MiB.
//  - opt2-notint-b16    : same as notint with 16 MiB cell budget.
// Usage: node scripts/make-budget-variants.mjs
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
const ROOT = path.resolve(import.meta.dirname, '..');
const src = fs.readFileSync(path.join(ROOT, 'variants', 'app.opt2-cellcache.js'), 'utf8');
const sha = (b) => crypto.createHash('sha256').update(b).digest('hex');
const once = (hay, needle, label) => { const n = hay.split(needle).length - 1; if (n !== 1) throw new Error(label + ': expected exactly 1 match, found ' + n); };
function rep(s, a, b, label) { once(s, a, label); return s.replace(a, b); }
const BUD = 'while (ST.apCellCacheBytes > 33554432 && ST.apCellCache.size > 1)';
once(src, BUD, 'budget line');
const variants = {};
variants['opt2-b16'] = src.replace(BUD, 'while (ST.apCellCacheBytes > 16777216 && ST.apCellCache.size > 1)');
variants['opt2-b8'] = src.replace(BUD, 'while (ST.apCellCacheBytes > 8388608 && ST.apCellCache.size > 1)');
variants['opt2-b4'] = src.replace(BUD, 'while (ST.apCellCacheBytes > 4194304 && ST.apCellCache.size > 1)');
let notint = rep(src, 'let __tc = ST.apTintCache.get(__tk);', 'let __tc = null; /* W5-R19 notint: tint secondary cache lookup disabled */', 'tint lookup');
notint = rep(notint, 'ST.apTintCache.set(__tk, __tc);', '/* W5-R19 notint: tint secondary cache store disabled */', 'tint store');
variants['opt2-notint'] = notint;
variants['opt2-notint-b16'] = notint.replace(BUD, 'while (ST.apCellCacheBytes > 16777216 && ST.apCellCache.size > 1)');
const lines = [];
for (const [name, s] of Object.entries(variants)) {
  if (s === src) throw new Error(name + ': unchanged');
  const f = path.join(ROOT, 'variants', 'app.' + name + '.js');
  fs.writeFileSync(f, s);
  lines.push(name + ' ' + s.length + ' bytes sha256 ' + sha(s));
  console.log(lines[lines.length - 1]);
}
lines.push('opt2-cellcache(baseline) sha256 ' + sha(src));
fs.writeFileSync(path.join(ROOT, 'variants', 'budget-variants.sha256'), lines.join('\n') + '\n');
