#!/usr/bin/env node
// R47 speedmap gate — run all screenshot comparisons and write results/screenshot-compare.json
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { compare } from './compare_png.mjs';
const WORK = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const S = (f) => path.join(WORK, 'shots', f);
const pairs = [
  ['baseline/default: cand default URL f0 vs public f0', 'cand-default-f0-paused-1920x1080.png', 'public-default-f0-paused-1920x1080.png'],
  ['baseline/default: cand default URL f1200 vs public f1200', 'cand-default-f1200-paused-1920x1080.png', 'public-default-f1200-paused-1920x1080.png'],
  ['baseline/default: cand default URL f5000 vs public f5000', 'cand-default-f5000-paused-1920x1080.png', 'public-default-f5000-paused-1920x1080.png'],
  ['switch off: cand ?speedmap=0 f0 vs cand default f0', 'cand-speedmap0-f0-paused-1920x1080.png', 'cand-default-f0-paused-1920x1080.png'],
  ['switch off: cand ?speedmap=0 f1200 vs cand default f1200', 'cand-speedmap0-f1200-paused-1920x1080.png', 'cand-default-f1200-paused-1920x1080.png'],
  ['switch off: cand ?speedmap=0 f5000 vs cand default f5000', 'cand-speedmap0-f5000-paused-1920x1080.png', 'cand-default-f5000-paused-1920x1080.png'],
  ['switch off: cand ?speedmap=0 f1200 vs public f1200', 'cand-speedmap0-f1200-paused-1920x1080.png', 'public-default-f1200-paused-1920x1080.png'],
  ['switch off: cand ?speedmap=true f0 vs cand default f0', 'cand-speedmaptrue-f0-paused-1920x1080.png', 'cand-default-f0-paused-1920x1080.png'],
  ['switch off: cand ?speedmap=true f1200 vs cand default f1200', 'cand-speedmaptrue-f1200-paused-1920x1080.png', 'cand-default-f1200-paused-1920x1080.png'],
  ['switch on 1x: cand ?speedmap=1 f0 vs public f0', 'cand-speedmap1-f0-paused-1920x1080.png', 'public-default-f0-paused-1920x1080.png'],
  ['switch on 1x: cand ?speedmap=1 f1200 vs public f1200', 'cand-speedmap1-f1200-paused-1920x1080.png', 'public-default-f1200-paused-1920x1080.png'],
  ['switch on 1x: cand ?speedmap=1 f5000 vs public f5000', 'cand-speedmap1-f5000-paused-1920x1080.png', 'public-default-f5000-paused-1920x1080.png'],
  ['switch on 1x: cand ?speedmap=1 f1200 vs cand default f1200', 'cand-speedmap1-f1200-paused-1920x1080.png', 'cand-default-f1200-paused-1920x1080.png'],
  ['legacy: cand ?speedfit=1 f0 vs public ?speedfit=1 f0', 'cand-speedfit1-f0-paused-1920x1080.png', 'public-speedfit1-f0-paused-1920x1080.png'],
  ['legacy: cand ?speedfit=1 f1200 vs public ?speedfit=1 f1200', 'cand-speedfit1-f1200-paused-1920x1080.png', 'public-speedfit1-f1200-paused-1920x1080.png'],
  ['legacy: cand ?speedfit=1 f5000 vs public ?speedfit=1 f5000', 'cand-speedfit1-f5000-paused-1920x1080.png', 'public-speedfit1-f5000-paused-1920x1080.png'],
  ['legacy: cand ?speedfit=1 f1200 vs cand default f1200', 'cand-speedfit1-f1200-paused-1920x1080.png', 'cand-default-f1200-paused-1920x1080.png'],
  ['both flags: cand ?speedmap=1&speedfit=1 f0 vs cand default f0', 'cand-both1-f0-paused-1920x1080.png', 'cand-default-f0-paused-1920x1080.png'],
  ['legacy ?speedfit=1 on public: f1200 vs public default f1200', 'public-speedfit1-f1200-paused-1920x1080.png', 'public-default-f1200-paused-1920x1080.png'],
];
const extra = JSON.parse(fs.readFileSync(path.join(WORK, 'results', 'extra-pairs.json'), 'utf8'));
for (const e of extra) pairs.push([e.label, e.a, e.b]);
const out = [];
for (const [label, a, b] of pairs) {
  const r = compare(S(a), S(b), true); r.label = label; r.aFile = a; r.bFile = b;
  l: { if (!fs.existsSync(S(a)) || !fs.existsSync(S(b))) { r.missing = true; break l; } }
  out.push(r);
  console.log((r.identical ? 'IDENTICAL ' : r.diffPixels + 'px ' + r.diffPct + '% max ' + r.maxChannelDiff + ' ') + '| ssml ' + r.ssimGray + ' | ' + label);
}
fs.writeFileSync(path.join(WORK, 'results', 'screenshot-compare.json'), JSON.stringify({ schema: 'aoe-r47-speedmap-gate-compare/1', generated_at: new Date().toISOString(), pairs: out }, null, 1));
