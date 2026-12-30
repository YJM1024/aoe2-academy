from pathlib import Path
p = Path('cand/app.js'); s = p.read_text(encoding='utf-8')
orig = s

def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:80], s.count(old))
    s = s.replace(old, new, count)

# 1) state + helpers after CAM constants
anchor = "const CAM_Z_STEP = 0.125;                   // wheel step, 0x15b4700 cases 0/1\n"
assert s.count(anchor) == 1
helpers = r"""
/* R39-CAM-SMOOTH (CAM-04/05/06/07): engine camera position state machine.
   State: position (world x,y = [cam+0x228]/[+0x22c]); a running timed move [cam+0x24c..+0x26c]:
   start, displacement, d0 (initial distance), progress, T (duration, -1 = default curve).
   Evidence: 0x172c430 (begin), 0x1748fd0 (advance), 0x1748800 (immediate), 0xf561a0 (three tiers). */
const CAM_SMOOTH = { on: false, x: 0, y: 0, tr: null, lastTarget: null, hist: [], histCount: 0 };
const CAM_SMOOTH_T = -1;                    // CAM-07 call site 0xf5646e passes duration 0xffffffff (-1)
const CAM_HH_RATIO = 0.4082483;             // CAM-17 heightfield z per elevation unit (TER_HZ)
const CAM_IMMEDIATE_EPS = 0.05;             // CAM-05 constant EXE-R 0x369ff50
function camSmoothOn() { return ST.camSmooth !== false; }
function camWorldOf(fr) { return [(fr[0] - 2 * fr[1]) / 2, (fr[0] + 2 * fr[1]) / 2]; }   // u=x+y, v=(y-x)/2
/* CAM-04 h: 0x10420e0(world+0x98, x, y, 1) — the clamp's height term. Its exact return (elevation level vs
   interpolated height field) is NOT fully proven; this implementation uses the tile elevation level (elevLevel). */
function camClampHeight(x, y) {
  const m = ST.map, el = m && m.initial && m.initial.elevLevel;
  if (!el) return 0;
  const W = m.width || 120, H = m.height || 120;
  const cx = Math.max(0, Math.min(W - 1, Math.floor(x))), cy = Math.max(0, Math.min(H - 1, Math.floor(y)));
  return el[cy * W + cx] || 0;
}
/* 0x1748800: immediate set with CAM-04 clamps + 10-entry position history (|dx|>3.0 or |dy|>3.0). */
function camImmediateSet(tx, ty) {
  const m = ST.map || {}, W = m.width || 120, H = m.height || 120;
  const h = camClampHeight(tx, ty);
  const nx = tx < 0 ? 0 : Math.min(tx, 0.5 * h + W);           // upper: 0.5*h + [world+0x98] map_max_x (0x5b40) taken as map width
  const ny = ty < -0.5 * h ? -0.5 * h : Math.min(ty, H);       // lower -0.5*h, upper map_max_y (0x5b44) taken as map height
  if (Math.abs(nx - CAM_SMOOTH.x) > 3.0 || Math.abs(ny - CAM_SMOOTH.y) > 3.0) {
    if (CAM_SMOOTH.hist.length >= 10) CAM_SMOOTH.hist.shift();
    CAM_SMOOTH.hist.push([CAM_SMOOTH.x, CAM_SMOOTH.y]); CAM_SMOOTH.histCount++;
  }
  CAM_SMOOTH.x = nx; CAM_SMOOTH.y = ny; CAM_SMOOTH.tr = null;
  return [nx, ny];
}
/* 0x172c430: timed move begin. CAM-05 clamp target to [0, mapDim-0.05] on both axes (mapDim = map width/height). */
function camTimedBegin(tx, ty) {
  const m = ST.map || {}, W = m.width || 120, H = m.height || 120;
  const nx = Math.min(Math.max(tx, 0), W - CAM_IMMEDIATE_EPS);
  const ny = Math.min(Math.max(ty, 0), H - CAM_IMMEDIATE_EPS);
  const dx = nx - CAM_SMOOTH.x, dy = ny - CAM_SMOOTH.y, d0 = Math.sqrt(dx * dx + dy * dy);
  CAM_SMOOTH.tr = { sx: CAM_SMOOTH.x, sy: CAM_SMOOTH.y, tx: nx, ty: ny, dx, dy, d0, prog: 0, T: CAM_SMOOTH_T };
  return CAM_SMOOTH.tr;
}
/* 0x1748fd0: advance a timed move by dt (seconds). p = min(progress, d0-progress); p<0 => snap to target.
   T>0: delta=(p/T)*dt ; T<=0: delta=(3*p/d0+0.5)*d0*dt ; position = start + (progress/d0)*displacement. */
function camTimedAdvance(dt) {
  const tr = CAM_SMOOTH.tr; if (!tr) return;
  const d0 = tr.d0; const p = Math.min(tr.prog, d0 - tr.prog);
  if (p < 0) { CAM_SMOOTH.x = tr.tx; CAM_SMOOTH.y = tr.ty; CAM_SMOOTH.tr = null; return; }
  let delta;
  if (tr.T > 0) delta = (p / tr.T) * dt; else delta = (3 * (p / d0) + 0.5) * d0 * dt;
  tr.prog += delta;
  const r = tr.prog / d0;
  CAM_SMOOTH.x = tr.sx + r * tr.dx; CAM_SMOOTH.y = tr.sy + r * tr.dy;
  if (r >= 1) { CAM_SMOOTH.x = tr.tx; CAM_SMOOTH.y = tr.ty; CAM_SMOOTH.tr = null; }
}
/* 0xf561a0 three tiers: both axes |trunc(delta)|<=2 no move; any axis >14 immediate; else timed move (T=-1). */
function camFollowTarget(tx, ty) {
  const ax = Math.abs(Math.trunc(tx - CAM_SMOOTH.x)), ay = Math.abs(Math.trunc(ty - CAM_SMOOTH.y));
  if (ax <= 2 && ay <= 2) return;
  if (ax > 14 || ay > 14) { camImmediateSet(tx, ty); return; }
  if (CAM_SMOOTH.tr) return;                                  // an active transition is advanced, not restarted (trigger cadence unproven)
  camTimedBegin(tx, ty);
}
function camSmoothArrive(prev, f) {
  if (!camSmoothOn() || !ST.cameraEnabled || ST.cameraManual) return;
  const tr = ST.cameraTrack, fr = tr && tr.frames && tr.frames[f]; if (!fr) return;
  const [tx, ty] = camWorldOf(fr);
  const consecutive = CAM_SMOOTH.on && prev != null && f === prev + 1 && ST.playing;
  if (!consecutive) { CAM_SMOOTH.x = tx; CAM_SMOOTH.y = ty; CAM_SMOOTH.on = true; CAM_SMOOTH.tr = null; CAM_SMOOTH.lastTarget = [tx, ty]; applyFrameCamera(f, 0); return; }
  const times = ST.timeline.frameTimes; const dt = Math.max(0, (times[f] - times[prev]) / 1000);
  const changed = !CAM_SMOOTH.lastTarget || CAM_SMOOTH.lastTarget[0] !== tx || CAM_SMOOTH.lastTarget[1] !== ty;
  if (changed) { CAM_SMOOTH.tr = null; camFollowTarget(tx, ty); CAM_SMOOTH.lastTarget = [tx, ty]; }
  else if (!CAM_SMOOTH.tr) camFollowTarget(tx, ty);
  camTimedAdvance(dt);
  applyFrameCamera(f, 0);
}
/* CAM-17: sprite height lift = 24.000 px per elevation unit at s=1 (48*sqrt(1.5)*0.4082483). r.z is the replay height
   field value (elevation-level unit assumed; ?camz=0 restores the old assetpack-only lift). */
function spriteScreen(r) {
  const z = (ST.camEntityZ !== false && r && r.z) ? r.z * CAM_HH_RATIO : 0;
  return worldToScreen(r.x, r.y, z);
}
"""
rep(anchor, anchor + helpers)

# 2) applyFrameCamera smooth branch
old = """  const k = interpActive() ? clamp(t, 0, 1) : 0;
  const nx = tr.frames[Math.min(f + 1, tr.frames.length - 1)];
  cam.u = fr[0] + ((nx ? nx[0] : fr[0]) - fr[0]) * k;
  cam.v = fr[1] + ((nx ? nx[1] : fr[1]) - fr[1]) * k;
  cam.s = zoomToScale(ST.cameraZoom);   /* R30-CAM CAM-13: scale from zoom value, not zoom directly */
  return true;"""
new = """  if (camSmoothOn()) {
    if (!CAM_SMOOTH.on) { const w = camWorldOf(fr); CAM_SMOOTH.x = w[0]; CAM_SMOOTH.y = w[1]; CAM_SMOOTH.on = true; CAM_SMOOTH.tr = null; CAM_SMOOTH.lastTarget = w; }
    cam.u = CAM_SMOOTH.x + CAM_SMOOTH.y; cam.v = (CAM_SMOOTH.y - CAM_SMOOTH.x) / 2;
    cam.s = zoomToScale(ST.cameraZoom);
    return true;
  }
  const k = interpActive() ? clamp(t, 0, 1) : 0;
  const nx = tr.frames[Math.min(f + 1, tr.frames.length - 1)];
  cam.u = fr[0] + ((nx ? nx[0] : fr[0]) - fr[0]) * k;
  cam.v = fr[1] + ((nx ? nx[1] : fr[1]) - fr[1]) * k;
  cam.s = zoomToScale(ST.cameraZoom);   /* R30-CAM CAM-13: scale from zoom value, not zoom directly */
  return true;"""
rep(old, new)

# 3) reset state in resetCam and setCameraEnabled
rep("  ST.cameraManual = false; ST.zoomAnchor = null;\n  if (ST.cameraEnabled && ST.cameraTrack) { applyFrameCamera(ST.frame, ST.interpT); requestRender(); return; }",
    "  ST.cameraManual = false; ST.zoomAnchor = null; CAM_SMOOTH.on = false;\n  if (ST.cameraEnabled && ST.cameraTrack) { applyFrameCamera(ST.frame, ST.interpT); requestRender(); return; }")
rep("  setCameraEnabled(on) { ST.cameraEnabled = !!on; ST.cameraManual = false; if (ST.cameraEnabled) applyFrameCamera(ST.frame, 0); requestRender(); return api.getCameraState(); },",
    "  setCameraEnabled(on) { ST.cameraEnabled = !!on; ST.cameraManual = false; CAM_SMOOTH.on = false; if (ST.cameraEnabled) applyFrameCamera(ST.frame, 0); requestRender(); return api.getCameraState(); },")

# 4) hook in showFrame: after rows assigned
rep("    ST.dataFrame = f; ST.rows = d.rows;\n", "    ST.dataFrame = f; ST.rows = d.rows;\n    camSmoothArrive(prevFrame, f);\n")

# 5) query params
rep("    const camOff = camParam !== null && ['0', 'false', 'off', 'no', 'free', 'manual'].includes(String(camParam).toLowerCase());\n",
    "    const camOff = camParam !== null && ['0', 'false', 'off', 'no', 'free', 'manual'].includes(String(camParam).toLowerCase());\n    /* R39-CAM-SMOOTH: default = engine S-curve camera (CAM-06/07). ?camlegacy=1 (or ?camlin=1) restores the old\n       per-frame linear camera interpolation for comparison; ?camz=0 disables the sprite height lift (CAM-15/17). */\n    ST.camSmooth = !['1', 'true', 'linear', 'legacy'].includes(String(q.get('camlegacy') ?? q.get('camlin') ?? '').toLowerCase());\n    ST.camEntityZ = !['0', 'false', 'off', 'no'].includes(String(q.get('camz') ?? '1').toLowerCase());\n")

# 6) sprite projection sites
rep("    const [sx, sy] = worldToScreen(r.x, r.y);\n    if (sx < -400 || sx > 2320 || sy < -400 || sy > 1480) continue;",
    "    const [sx, sy] = spriteScreen(r);\n    if (sx < -400 || sx > 2320 || sy < -400 || sy > 1480) continue;")
rep("    const [sx, sy] = worldToScreen(r.x, r.y);\n    const spec = hpBarSpec(r, sx, sy, selId,",
    "    const [sx, sy] = spriteScreen(r);\n    const spec = hpBarSpec(r, sx, sy, selId,")
rep("    if (r.t === 20) continue;\n    const [sx, sy] = worldToScreen(r.x, r.y);",
    "    if (r.t === 20) continue;\n    const [sx, sy] = spriteScreen(r);")
rep("    const [sx, sy] = worldToScreen(r.x, r.y);\n    // 1) assetpack real SLD atlas",
    "    const [sx, sy] = spriteScreen(r);\n    // 1) assetpack real SLD atlas")
rep("dy = sy + d.offY * s - ay * ts * s - 24 * (r.z || 0) * s;", "dy = sy + d.offY * s - ay * ts * s;")

p.write_text(s, encoding='utf-8')
print('patched bytes', len(orig), '->', len(s))
