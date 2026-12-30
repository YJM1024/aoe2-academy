#!/usr/bin/env node
// r50-hpwin-merge: re-apply the three R46 HPWIN patches onto the current default app.js (0710984e).
// R46 engine basis: HealthBarDraw 0x1030cae38 — [e+0x250] last integer HP, [e+0x254] expiry;
//   0x1030cb148 expiry = clock + 3000 when int hp strictly drops; 0x1030cb168 visible iff clock < expiry.
// Default flips to ON (no query parameter), opt-out via ?hpwin=legacy (or ?hpwin=off).
// Usage: node apply_hpwin.mjs <src-app.js> <dst-app.js>
import fs from 'node:fs';
import crypto from 'node:crypto';

const [src, dst] = process.argv.slice(2);
if (!src || !dst) { console.error('usage: apply_hpwin.mjs <src-app.js> <dst-app.js>'); process.exit(2); }
const sha = (b) => crypto.createHash('sha256').update(b).digest('hex');
let s = fs.readFileSync(src, 'utf8');
if (!s.includes('function drawHpBars(rows, ctx) {')) throw new Error('anchor drawHpBars not found');
if (/HPWIN_REBUILD|hpwinDrops|hpwinInWindow/.test(s)) throw new Error('source already patched');

// ---- Patch 1: HPWIN_REBUILD flag + drops loader + binary-search lookup, inserted before HP_R30 definition ----
// R46 originally sat right before `/* ---------------------- R30-FX-... */` / above drawHpBars; we anchor on the
// unique line that introduces HP_R30 (identical text in both defaults).
const ANCHOR = "const HP_R30 = {\n  MODES: ['classic', 'default', 'always'],";
const I1 = s.indexOf(ANCHOR);
if (I1 < 0 || s.indexOf(ANCHOR, I1 + 1) >= 0) throw new Error('HP_R30 anchor not unique/found');
const BLOCK = `// R50-HPWIN-MERGE (default ON): rebuild the HealthBarDraw damage-window state after a seek.
// Engine: HealthBarDraw 0x1030cae38 — [e+0x250] last integer HP, [e+0x254] expiry; 0x1030cb148 expiry = clock + 3000
// on a strict integer HP drop; 0x1030cb168 visible iff clock < expiry (no renewal without a new drop). The original
// fields are live per frame; the viewer only sees visited frames, so ST.hpDamage is rebuilt from a precomputed
// per-entity drop timeline (hp-window-drops.json: { dropsByEntity: { id: [[dropFrame, expiryMs], ...] } }).
// Default (no query): rebuild ON. Fallback to the legacy cumulative behaviour: ?hpwin=legacy or ?hpwin=off.
// Provenance: work/r46/fx-rules/cand/hpwin (R46), merged onto default 0710984e by work/r50/hpwin-merge.
const HPWIN_PARAM = new URLSearchParams(location.search).get('hpwin');
const HPWIN_REBUILD = !(HPWIN_PARAM === 'legacy' || HPWIN_PARAM === 'off');
let HPWIN_DROPS = null;
function hpwinDrops() {
  if (HPWIN_DROPS) return HPWIN_DROPS;
  HPWIN_DROPS = {};
  try {
    const x = new XMLHttpRequest(); x.open('GET', 'hp-window-drops.json', false); x.send();
    if (x.status === 200) HPWIN_DROPS = JSON.parse(x.responseText).dropsByEntity || {};
  } catch (e) { console.warn('[r50-hpwin] hp-window-drops.json load failed', e); }
  return HPWIN_DROPS;
}
function hpwinInWindow(id, frame, timeMs) {
  const d = hpwinDrops()[id];
  if (!d || !d.length) return false;
  let lo = 0, hi = d.length - 1, ans = -1;
  while (lo <= hi) { const mid = (lo + hi) >> 1; if (d[mid][0] <= frame) { ans = mid; lo = mid + 1; } else hi = mid - 1; }
  return ans >= 0 && timeMs < d[ans][1];
}
`;
s = s.slice(0, I1) + BLOCK + s.slice(I1);

// ---- Patch 2: do not accumulate ST.hpDamage when rebuilding ----
const P2_OLD = `    if (Number.isFinite(r.hp)) {
      if (Number.isFinite(st.last) && r.hp < st.last) st.expiry = now + HP_R30.DAMAGE_WINDOW_MS;
      st.last = r.hp;
    }`;
const P2_NEW = `    if (Number.isFinite(r.hp) && !HPWIN_REBUILD) {
      if (Number.isFinite(st.last) && r.hp < st.last) st.expiry = now + HP_R30.DAMAGE_WINDOW_MS;
      st.last = r.hp;
    }`;
if (s.split(P2_OLD).length !== 2) throw new Error('patch2 anchor not unique/found: ' + s.split(P2_OLD).length);
s = s.replace(P2_OLD, P2_NEW);

// ---- Patch 3: window test uses the rebuilt timeline when enabled ----
const P3_OLD = `    const inWin = now < st.expiry;`;
const P3_NEW = `    const inWin = HPWIN_REBUILD ? hpwinInWindow(r.i, ST.frame, now) : now < st.expiry;`;
if (s.split(P3_OLD).length !== 2) throw new Error('patch3 anchor not unique/found: ' + s.split(P3_OLD).length);
s = s.replace(P3_OLD, P3_NEW);

import path from 'node:path';
fs.mkdirSync(path.dirname(path.resolve(dst)), { recursive: true });
fs.writeFileSync(dst, s);
console.log(JSON.stringify({ dst, bytes: Buffer.byteLength(s, 'utf8'), sha256: sha(s) }));
