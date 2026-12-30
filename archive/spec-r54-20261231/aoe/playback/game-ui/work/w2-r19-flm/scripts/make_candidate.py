"""Build variants/candidate-app.js from variants/shell/app.js (byte-identical upstream) + R19 opt-in ?dmg=on patch.
Only adds an opt-in branch; default path untouched (verify: without ?dmg, code is not executed)."""
import sys, hashlib, io
ROOT='/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/w2-r19-flm/'
src=open(ROOT+'variants/shell/app.js',encoding='utf-8').read()
out=sys.argv[1] if len(sys.argv)>1 else ROOT+'variants/candidate-app.js'

# ---- 1) ST query block (after the flm trial block, before HP-bar trial) ----
anchor="""    {
      // W2 HP-bar trial: opt-in ?hp=1 (default OFF; ?hp=0 explicit OFF)."""
assert src.count(anchor)==1
block = """    {
      // R19 damage-layer trial: opt-in ?dmg=on (default OFF). `dmgg` = display-space gamma exponent
      // (1 = multiply straight in sRGB; 0.4545 = linear-space multiply then gamma encode; 0.40 = fitted).
      const q = new URLSearchParams(location.search);
      const dq = String(q.get('dmg') || '').toLowerCase();
      ST.dmgMode = ['1', 'on', 'true', 'yes'].includes(dq);
      ST.dmgBuildingsOnly = ['1', 'on', 'true', 'yes'].includes(String(q.get('dmgb') || '').toLowerCase()); // ?dmgb=1: only object type 80 (buildings)
      ST.dmgImgs = new Map(); ST.dmgMiss = new Set(); ST.dmgCache = new Map(); ST.dmgApplied = 0; ST.dmgFrames = 0; ST.dmgAppliedIds = null; ST.dmgAppliedFrame = -1;
    }
"""
src=src.replace(anchor, block+anchor, 1)

# ---- 2) helper functions before debug API ----
anchor2="/* ------------------------------ debug API ------------------------------- */"
assert src.count(anchor2)==1
helpers = """/* ------------------------- R19 SLD damage-layer trial -------------------------
 * Recovers the engine's "charred" look for damaged buildings: the decoded SLD damage layer (atlas-damage.png,
 * shipped beside each sprite's atlas-main.png for 258 sprites) is a 3-channel per-pixel modifier mask.
 * From playback/engine-spec/shader/README.md §3.3 (SpritesSLD_ps, t5..t8):
 *   wR = saturate(2x); wG = saturate(2(x-0.25)); wB = saturate(2(x-0.5)); f = clamp(d.r*wR + d.g*wG + d.b*wB, 0, 0.65); rgb *= (1-f)
 * x = damage intensity. Trial input x := damage fraction = 1 - hp/maxHp (the same damage% the FLM model uses).
 * Applied AFTER main/player-colour composite. Opt-in only (?dmg=on); default draw path unchanged. */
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
  if (Number(slot) === 8706) window.__dmgOv = { slot, gw, gh, ok: !!(im && im.complete && im.naturalWidth && im.naturalWidth === gw && im.naturalHeight === gh), nat: im ? [im.complete, im.naturalWidth, im.naturalHeight] : null, damage, dx, dy, dw, dh };
  if (!im || !im.complete || !im.naturalWidth || im.naturalWidth !== gw || im.naturalHeight !== gh) return false;
  const x = Math.max(0, Math.min(1, damage));
  const wR = Math.min(1, 2 * x), wG = Math.min(1, Math.max(0, 2 * (x - 0.25))), wB = Math.min(1, Math.max(0, 2 * (x - 0.5)));
  const key = slot + ':' + x.toFixed(3) + ':' + gw + 'x' + gh + ':' + AP_DMG_GAMMA;
  let c = ST.dmgCache.get(key);
  if (c) { rs_dmg_cache_hits: { ST.dmgCacheHits = (ST.dmgCacheHits || 0) + 1; } }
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
  if (Number(slot) === 8706) { try { window.__dmgPx0 = Array.from(ctx.getImageData(Math.round(dx + dw / 2), Math.round(dy + dh * 0.55), 1, 1).data); } catch (e) { window.__dmgPx0 = ['err', String((e && e.message) || e)]; } }
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'multiply';
  ctx.drawImage(ST.dmgCanvas, 0, 0, gw, gh, dx, dy, dw, dh);
  ctx.restore();
  if (Number(slot) === 8706) { try { window.__dmgPx1 = Array.from(ctx.getImageData(Math.round(dx + dw / 2), Math.round(dy + dh * 0.55), 1, 1).data); window.__dmgCanvasPx = Array.from(ST.dmgCanvas.getContext('2d').getImageData(Math.round(gw / 2), Math.round(gh * 0.55), 1, 1).data); window.__dmgPxGeo = [Math.round(dx + dw / 2), Math.round(dy + dh * 0.55), gw, gh]; } catch (e) { window.__dmgPx1 = ['err', String((e && e.message) || e)]; } }
  return true;
}

"""
src=src.replace(anchor2, helpers+anchor2, 1)

# ---- 3) draw hook: after main/player composite, before ctx.globalAlpha = 1 ----
anchor3="""                  rs.apLayerCompositeCalls++;
                } else {
                  ctx.drawImage(img, gx, gy, gw, gh, dx, dy, dw, dh);
                }
                ctx.globalAlpha = 1;"""
assert src.count(anchor3)==1
hook="""                  rs.apLayerCompositeCalls++;
                } else {
                  ctx.drawImage(img, gx, gy, gw, gh, dx, dy, dw, dh);
                }
                if (ST.dmgMode && r.i === 4063) { const _im = ST.dmgImgs.get(d.slot); window.__dmgDbg4063 = { f, cs: cam.s, cu: cam.u, cv: cam.v, manual: ST.cameraManual, enabled: ST.cameraEnabled, slot: d.slot, gw, gh, hp: r.hp, mh: r.mh, has: ST.dmgAppliedIds ? ST.dmgAppliedIds.has(r.i) : null, im: _im ? [_im.complete, _im.naturalWidth, _im.naturalHeight] : null, key: ST.dmgKey, applied: ST.dmgApplied, miss: ST.dmgMiss.has(d.slot) }; }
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
src=src.replace(anchor3, hook, 1)
open(out,'w',encoding='utf-8').write(src)
print('wrote',out,len(src),hashlib.sha256(src.encode()).hexdigest()[:16], 'dmgMode occurrences', src.count('dmgMode'))
