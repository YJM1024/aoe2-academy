#!/usr/bin/env python3
"""Rebase the R19 SLD damage-layer candidate onto the current R24 default app.js.

Source of truth: variants/shell/app.js == playback/game-ui/public/app.js at build time
(R24 sha256 ccf4f90c...). The three hunks are transplanted from
playback/game-ui/work/w2-r19-flm/scripts/make_candidate.py; R19-only per-frame
getImageData pixel probes (window.__dmgPx0/1, __dmgDbg4063) are dropped so the
performance measurement is not polluted by debug readbacks.

Usage: python3 scripts/make_candidate.py [out] [--base path]
Emits: variants/candidate-app.js, patch/damage-layer-r25.patch (diff vs R24 base).
"""
import sys, hashlib, subprocess, os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = '/Users/yangjunmin/dsh-workspaces/aoe/'
BASE = os.path.join(HERE, 'variants/shell/app.js')
OUT = os.path.join(HERE, 'variants/candidate-app.js')
args = [a for a in sys.argv[1:] if not a.startswith('--')]
if args:
    OUT = args[0]
if '--base' in sys.argv:
    BASE = sys.argv[sys.argv.index('--base') + 1]

src = open(BASE, encoding='utf-8').read()
base_sha = hashlib.sha256(src.encode()).hexdigest()
assert base_sha == 'ccf4f90cfce0b5d1f0200262f719821d60e10cae269668219d314c3bdbcbd273', ('unexpected base sha', base_sha)

# ---- 1) ST query block: right before the W2 HP-bar trial block (anchor exists in R24) ----
anchor1 = """    {
      // W2 HP-bar trial: opt-in ?hp=1 (default OFF; ?hp=0 explicit OFF)."""
assert src.count(anchor1) == 1, 'HP-bar anchor missing/changed in R24'
block = """    {
      // R25 (rebase of R19) damage-layer trial: opt-in ?dmg=on (default OFF). `dmgg` = display-space gamma exponent
      // (1 = multiply straight in sRGB; 0.4545 = linear-space multiply then gamma encode; 0.40 = fitted).
      const q = new URLSearchParams(location.search);
      const dq = String(q.get('dmg') || '').toLowerCase();
      ST.dmgMode = ['1', 'on', 'true', 'yes'].includes(dq);
      ST.dmgBuildingsOnly = ['1', 'on', 'true', 'yes'].includes(String(q.get('dmgb') || '').toLowerCase()); // ?dmgb=1: only object type 80 (buildings)
      ST.dmgImgs = new Map(); ST.dmgMiss = new Set(); ST.dmgCache = new Map(); ST.dmgApplied = 0; ST.dmgFrames = 0; ST.dmgAppliedFrame = -1;
    }
"""
src = src.replace(anchor1, block + anchor1, 1)

# ---- 2) helper functions before debug API ----
anchor2 = "/* ------------------------------ debug API ------------------------------- */"
assert src.count(anchor2) == 1, 'debug API anchor missing/changed'
helpers = """/* ------------------------- R25 SLD damage-layer trial (R19 port) -------------------------
 * Same formula / fit as R19 (playback/engine-spec/W2-R19-FIRE-DAMAGE-2026-12-22.md):
 *   wR = saturate(2x); wG = saturate(2(x-0.25)); wB = saturate(2(x-0.5)); f = clamp(d.r*wR + d.g*wG + d.b*wB, 0, 0.65); rgb *= (1-f)
 * x = damage intensity, trial input x := damage fraction = 1 - hp/maxHp.
 * Opt-in only (?dmg=on); default draw path unchanged. */
const AP_DMG_GAMMA = (() => { const v = Number(new URLSearchParams(location.search).get('dmgg')); return Number.isFinite(v) && v > 0 ? Math.min(4, Math.max(0.1, v)) : 1; })();
function apDmgImg(slot) {
  let im = ST.dmgImgs.get(slot);
  if (im) return im;
  if (ST.dmgMiss.has(slot)) return null;
  im = new Image();
  im.onload = () => { im._ready = true; requestRender(); };
  im.onerror = () => { ST.dmgMiss.add(slot); };
  im.src = '/assetpack/sprites/' + slot + '/atlas-damage.png';
  ST.dmgImgs.set(slot, im);
  return im;
}
function apDmgOverlay(ctx, slot, gw, gh, damage, dx, dy, dw, dh) {
  const im = apDmgImg(slot);
  if (!im || !im.complete || !im.naturalWidth || im.naturalWidth !== gw || im.naturalHeight !== gh) return false;
  const x = Math.max(0, Math.min(1, damage));
  const wR = Math.min(1, 2 * x), wG = Math.min(1, Math.max(0, 2 * (x - 0.25))), wB = Math.min(1, Math.max(0, 2 * (x - 0.5)));
  const key = slot + ':' + x.toFixed(3) + ':' + gw + 'x' + gh + ':' + AP_DMG_GAMMA;
  let c = ST.dmgCache.get(key);
  if (c) { ST.dmgCacheHits = (ST.dmgCacheHits || 0) + 1; }
  if (!c) {
    try {
      c = document.createElement('canvas'); c.width = gw; c.height = gh;
      const g = c.getContext('2d', { willReadFrequently: true });
      g.globalCompositeOperation = 'source-over'; g.clearRect(0, 0, gw, gh);
      g.drawImage(im, 0, 0, gw, gh);
      const id = g.getImageData(0, 0, gw, gh); const d = id.data;
      for (let i = 0; i < d.length; i += 4) {
        if (!d[i + 3]) continue;
        let f = (d[i] / 255) * wR + (d[i + 1] / 255) * wG + (d[i + 2] / 255) * wB;
        if (f > 0.65) f = 0.65;
        let m = 1 - f; if (AP_DMG_GAMMA !== 1) m = Math.pow(m, AP_DMG_GAMMA);
        const v = Math.round(m * 255);
        d[i] = v; d[i + 1] = v; d[i + 2] = v;
      }
      g.putImageData(id, 0, 0);
    } catch (e) { ST.dmgErr = String((e && e.message) || e); return false; }
    ST.dmgCache.set(key, c);
    if (ST.dmgCache.size > 64) { const k0 = ST.dmgCache.keys().next().value; ST.dmgCache.delete(k0); }
    ST.dmgBuilt = (ST.dmgBuilt || 0) + 1;
    ST.dmgKey = key;
  }
  ST.dmgCanvas = c;
  ctx.save();
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'multiply';
  ctx.drawImage(ST.dmgCanvas, 0, 0, gw, gh, dx, dy, dw, dh);
  ctx.restore();
  return true;
}

"""
src = src.replace(anchor2, helpers + anchor2, 1)

# ---- 3) draw hook: after main/player composite, before ctx.globalAlpha = 1 ----
anchor3 = """                  rs.apLayerCompositeCalls++;
                } else {
                  ctx.drawImage(img, gx, gy, gw, gh, dx, dy, dw, dh);
                }
                ctx.globalAlpha = 1;"""
assert src.count(anchor3) == 1, 'assetpack draw anchor missing/changed in R24'
hook = """                  rs.apLayerCompositeCalls++;
                } else {
                  ctx.drawImage(img, gx, gy, gw, gh, dx, dy, dw, dh);
                }
                if (ST.dmgMode) {
                  const hp = Number(r.hp), mh = Number(r.mh);
                  if (Number.isFinite(hp) && Number.isFinite(mh) && mh > 0 && hp < mh && (!ST.dmgBuildingsOnly || r.t === 80)) {
                    if (ST.dmgAppliedFrame !== f) { ST.dmgAppliedFrame = f; ST.dmgFrames++; }
                    if (!ST.dmgIds) ST.dmgIds = new Set(); ST.dmgIds.add(r.i);
                    if (apDmgOverlay(ctx, d.slot, gw, gh, 1 - hp / mh, dx, dy, dw, dh)) {
                      rs.apDmgApplied = (rs.apDmgApplied || 0) + 1; ST.dmgApplied++;
                    }
                  }
                }
                ctx.globalAlpha = 1;"""
src = src.replace(anchor3, hook, 1)

assert 'window.__dmgPx' not in src and '__dmgDbg4063' not in src
open(OUT, 'w', encoding='utf-8').write(src)
os.makedirs(os.path.join(HERE, 'patch'), exist_ok=True)
patch = os.path.join(HERE, 'patch/damage-layer-r25.patch')
rel_base = os.path.relpath(BASE, HERE)
rel_out = os.path.relpath(OUT, HERE)
p = subprocess.run(['diff', '-u', '--label', 'a/' + rel_base, '--label', 'b/' + rel_out, BASE, OUT], capture_output=True, text=True)
open(patch, 'w', encoding='utf-8').write(p.stdout)
sha = hashlib.sha256(src.encode()).hexdigest()
print('wrote', OUT, len(src), 'sha256', sha)
print('base', base_sha)
print('patch', patch, len(p.stdout), 'sha256', hashlib.sha256(p.stdout.encode()).hexdigest())
