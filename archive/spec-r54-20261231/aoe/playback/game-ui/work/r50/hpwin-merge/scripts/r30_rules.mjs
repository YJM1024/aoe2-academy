#!/usr/bin/env node
// r30_rules.mjs — R30 P0 rule-change acceptance (tolerant PASS / FAIL / NA).
// Usage: node r30_rules.mjs [--snap DIR] [--query "?cam=1"] [--out NAME]
//   env: R30_SNAP (snapshot dir, default work/r30/integrated/snap), R30_QUERY (query string, default ""),
//        R30_LABEL (result file name, default r30-rules-<variant>), R30_MIN_FREE (default 1200 MB).
// Rules covered: CAM-01/CAM-03/CAM-12/CAM-13/CAM-15/CAM-17/CAM-23 (camera: default VIEWLOCK follow with no ?cam param,
// zoom default & shared clamp 0.75..1.25 on wheel and API, world projection height term, screen centre from canvas),
// R28-C1 defaults (?tint / ?fog=fit / ?fog=live off unless explicitly requested), last-frame 9486 stop, frame-exact
// seek/pause. Every check is recorded with its measured value so a reader can see WHY it passed or failed.
import fs from 'node:fs';
import path from 'node:path';
import { snapshotDir, labelFor, makeReport, makeCheck, makeNa, createHarness, finish, freeMB, sleep, GATE } from './r30_lib.mjs';

const arg = (name, def) => { const i = process.argv.indexOf('--' + name); return i >= 0 ? process.argv[i + 1] : def; };
const snap = snapshotDir(arg('snap'));
const query = arg('query', process.env.R30_QUERY || '');
const label = arg('out', process.env.R30_LABEL || 'r30-rules-' + labelFor(snap) + (query ? '-q' : ''));
const minFree = Number(process.env.R30_MIN_FREE || 1200);
const report = makeReport('aoe-r30-rules/1', snap);
report.query = query; report.minFree = minFree;
const check = makeCheck(report); const na = makeNa(report);
const H = createHarness(report, { snap, minFree });

const near = (a, b, eps) => Math.abs(a - b) <= eps;

async function main() {
  try { await H.start(); } catch (e) {
    if (e.code === 'MEM_GATE') { report.preflight.refused = true; report.preflight.reason = e.message; console.log('REFUSED  ' + e.message); na('harness launch', 'free memory below gate', e.message); finish(report, label, check); try { await H.close(); } catch (_) {} process.exit(2); }
    throw e;
  }
  const base = (await H.goto(H.origin + '/' + query, 'load' + (query || ''))).fonts || {};
  report.fontWaits = base;
  // ---- 1. API surface ----
  const caps = await H.ev(`(() => { const a = window.__GAME_UI__ && window.__GAME_UI__.api; return a ? Object.keys(a).sort() : null; })()`);
  report.api = { keys: caps };
  if (!caps) { check('page exposes window.__GAME_UI__.api', false, 'missing API object'); finish(report, label, check); return; }
  const need = ['getState', 'getCameraState', 'setCameraZoom', 'setCameraEnabled', 'setManualCamera', 'seekFrame', 'play', 'pause', 'getInterpState', 'getFogState', 'getTimeline'];
  const missing = need.filter((k) => !caps.includes(k));
  check('page API exposes the fields this gate needs', missing.length === 0, 'missing: ' + JSON.stringify(missing));

  // ---- 2. default camera: VIEWLOCK follow with NO ?cam param ----
  const s0 = await H.api('getState');
  const cam0 = await H.api('getCameraState');
  report.sample0 = { state: { frame: s0.frame, playing: s0.playing, frameCount: s0.frameCount, cam: s0.cam, hudVisibility: s0.hudVisibility }, camera: cam0 };
  check('frameCount is 9487 (frames 0..9486)', s0.frameCount === 9487, 'frameCount=' + s0.frameCount);
  if (query === '') {
    check('CAM track: default camera enabled without ?cam param', cam0.enabled === true && cam0.hasTrack === true && cam0.manual === false, JSON.stringify({ enabled: cam0.enabled, hasTrack: cam0.hasTrack, manual: cam0.manual, frames: cam0.frames }));
  } else {
    na('CAM default-follow check (non-default query)', 'query override ' + query, JSON.stringify({ enabled: cam0.enabled }));
  }
  // track semantics: the snapshot may expose the raw VIEWLOCK (x,y) pair (base form) or the already
  // transformed (u,v) pair. Accept both, but require the camera to be consistent with the exposed track.
  const trackKind = (c) => {
    if (!c || !c.track) return 'none';
    const t = c.track, k = c.cam;
    if (near(k.u, t.u + t.v, 0.05) && near(k.v, (t.v - t.u) / 2, 0.05)) return 'raw-xy';
    if (near(k.u, t.u, 0.05) && near(k.v, t.v, 0.05)) return 'uv';
    return 'inconsistent';
  };
  const tr0 = cam0.track;
  const kind0 = trackKind(cam0);
  report.trackKind = kind0;
  check('track maps to cam consistently (raw x,y→u=x+y,v=(y−x)/2, or explicitly exposes u,v)', kind0 === 'raw-xy' || kind0 === 'uv', tr0 ? ('kind=' + kind0 + ' track=' + JSON.stringify(tr0) + ' cam=' + JSON.stringify(cam0.cam)) : 'no track at this frame');
  const camMatchesTrack = (c) => { const k = trackKind(c); return k === 'raw-xy' || k === 'uv'; };

  // follow: advance to a different frame with a different VIEWLOCK position and see the camera move to it
  const times = await H.api('getTimeline');
  report.timeline = { count: times && times.length, first: times && times[0], last: times && times[times.length - 1] };
  check('timeline holds 9487 strictly increasing frame times', !!times && times.length === 9487 && times.every((t, i) => i === 0 || t > times[i - 1]), 'len=' + (times && times.length));
  const fA = 300, fB = 6000;
  await H.api('seekFrame', fA); const cA = await H.api('getCameraState');
  await H.api('seekFrame', fB); const cB = await H.api('getCameraState');
  const follows = !!cA.track && !!cB.track && (cA.track.u !== cB.track.u || cA.track.v !== cB.track.v) && (cA.cam.u !== cB.cam.u || cA.cam.v !== cB.cam.v) && camMatchesTrack(cA) && camMatchesTrack(cB) && near(cA.cam.s, 1, 0.05) === true;
  report.follow = { fA: cA, fB: cB, kinds: [trackKind(cA), trackKind(cB)] };
  if (query === '') check('default camera follows the VIEWLOCK track across frames (no manual step)', !!follows, 'A=' + JSON.stringify(cA.cam) + ' track=' + JSON.stringify(cA.track) + ' kind=' + trackKind(cA) + ' B=' + JSON.stringify(cB.cam) + ' track=' + JSON.stringify(cB.track) + ' kind=' + trackKind(cB));
  else na('default camera follows track across frames', 'query override ' + query, '');
  // manual override: drag / setManualCamera switches to free camera and clears enabled
  await H.api('setManualCamera', 120, 80, 1); const cm = await H.api('getCameraState');
  check('manual camera: setManualCamera disables VIEWLOCK follow', cm.enabled === false && cm.manual === true, JSON.stringify({ enabled: cm.enabled, manual: cm.manual, cam: cm.cam }));
  const cr = await H.api('setCameraEnabled', true); // re-follow
  await H.api('setCameraEnabled', true);

  // ---- 3. zoom default and shared clamp (CAM-03: [0.75, 1.25]) ----
  const cdef = await H.api('getCameraState');
  report.zoomDefault = cdef.zoom;
  const zdefOk = cdef.zoom === 1 || cdef.zoom === 0.75 || cdef.zoom === 1.25 || (cdef.zoom >= 0.75 && cdef.zoom <= 1.25);
  check('CAM-23 zoom default: neutral 1 (fitted legacy default removed; inside CAM-03 range)', near(cdef.zoom, 1, 1e-9), 'zoom=' + cdef.zoom);
  await H.api('setCameraZoom', 0.1); await sleep(150); const z1 = await H.api('getCameraState');
  await H.api('setCameraZoom', 9); await sleep(150); const z2 = await H.api('getCameraState');
  report.zoomClamp = { low: z1.zoom, lowCamS: z1.cam.s, high: z2.zoom, highCamS: z2.cam.s };
  check('CAM-03 API clamp: below 0.75 clamps to 0.75', near(z1.zoom, 0.75, 1e-9), 'zoom=' + z1.zoom);
  check('CAM-03 API clamp: above 1.25 clamps to 1.25', near(z2.zoom, 1.25, 1e-9), 'zoom=' + z2.zoom);
  check('CAM-03 API zoom reaches the projection factor s (cam.s follows zoom)', near(z1.cam.s, 1, 1e-9) === false && near(z1.cam.s, 0.75, 1e-9) && near(z2.cam.s, 1.25, 1e-9), 'low s=' + z1.cam.s + ' high s=' + z2.cam.s);
  await H.api('setCameraZoom', 1.9); const z3 = await H.api('getCameraState');
  // wheel clamp: dispatch a large negative deltaY (zoom-in direction) and read zoom back
  await H.ev(`(() => { const cv = document.querySelector('#map'); const r = cv.getBoundingClientRect(); cv.dispatchEvent(new WheelEvent('wheel', { deltaY: -600, clientX: r.left + r.width/2, clientY: r.top + r.height/2, bubbles: true, cancelable: true })); return true; })()`);
  await sleep(1500); const zw = await H.api('getCameraState');
  report.zoomWheel = { before: z3.zoom, after: zw.zoom, camS: zw.cam.s, deltaY: -600 };
  check('CAM-03 wheel zoom shares the API clamp (after wheel zoom-in, zoom ≤ 1.25)', zw.zoom <= 1.25 + 1e-9 && near(zw.zoom, zw.cam.s, 1e-9) === true, 'zoom=' + zw.zoom + ' cam.s=' + zw.cam.s);
  // wait for a zoom transition to settle (animated zoom in the camera line lasts ~1.25 s)
  const settleZoom = async () => {
    const t = Date.now(); let cur = null, lastKey = null, same = 0;
    while (Date.now() - t < 8000) {
      cur = await H.api('getCameraState');
      let tr = null; try { tr = await H.api('zoomTransitionState'); } catch (_) {}
      const key = cur.zoom + '|' + cur.cam.s;
      if (key === lastKey) same++; else { same = 0; lastKey = key; }
      if (tr) { if (!tr.active && same >= 2) return cur; }
      else if (same >= 6) return cur;
      await sleep(250);
    }
    return cur;
  };
  const wheelBy = (dy) => H.ev(`(() => { const cv = document.querySelector('#map'); const r = cv.getBoundingClientRect(); cv.dispatchEvent(new WheelEvent('wheel', { deltaY: ${dy}, clientX: r.left + r.width/2, clientY: r.top + r.height/2, bubbles: true, cancelable: true })); return true; })()`);
  // zoom-in: start from neutral 1.0, one large wheel-in, settle → must not exceed the shared max
  await H.api('setCameraZoom', 1); await sleep(100);
  for (let i = 0; i < 4; i++) { await wheelBy(-600); await sleep(120); }
  const zInWheel = await settleZoom();
  report.zoomWheelIn = { zoom: zInWheel.zoom, camS: zInWheel.cam.s };
  check('CAM-03 wheel zoom-in shares the API clamp (settled zoom ≤ 1.25 and zoom==cam.s)', zInWheel.zoom > 1 && zInWheel.zoom <= 1.25 + 1e-9 && near(zInWheel.cam.s, zInWheel.zoom, 1e-9), 'zoom=' + zInWheel.zoom + ' cam.s=' + zInWheel.cam.s);
  // zoom-out: from 1.0, one large wheel-out, settle → must clamp at 0.75 and keep zoom/cam.s in step
  await H.api('setCameraZoom', 1); await sleep(100);
  // the wheel handler moves one notch step per event (0.125); send enough notches to exceed the lower bound
  for (let i = 0; i < 6; i++) { await wheelBy(600); await sleep(120); }
  const zLowWheel = await settleZoom();
  report.zoomWheelLow = { zoom: zLowWheel.zoom, camS: zLowWheel.cam.s };
  check('CAM-03 wheel zoom-out clamps at 0.75 and keeps zoom/cam.s in step', near(zLowWheel.zoom, 0.75, 1e-9) && near(zLowWheel.cam.s, 0.75, 1e-9), 'zoom=' + zLowWheel.zoom + ' cam.s=' + zLowWheel.cam.s);
  await H.api('setCameraZoom', 1);

  // ---- 4. defaults OFF for fitted experiments (R28-C1) ----
  const s1 = await H.api('getState'); const fog = await H.api('getFogState'); const mm = await H.api('getMinimapState'); const interp = await H.api('getInterpState');
  report.defaults = { ap: s1.ap, fog, mm, interp, layerPolicy: await H.api('getLayerPolicy').catch(() => null), hudVisibility: s1.hudVisibility, stateCam: s1.cam };
  // We can read module-scope constants only by evaluating the page source text: parse app.js served bytes.
  const src = await (async () => { try { return await (await fetch(H.origin + '/app.js')).text(); } catch (_) { return ''; } })();
  report.sourceLen = src.length;
  if (query === '' && src.length) {
    // R44-r2 (2026-12-28): r1 asserted the R28-era default (legacy terrain UV) and the assertion went stale when
    // R41 color-terrain promoted world UV (TER-15: TERRAIN_UV_MODE default on, ?terrain=legacy turns it off;
    // R41 left no gate record for the switch, so this r2 check reads both the served source and the default boot's
    // own network traffic). The other default-off checks below are unchanged by R41/R39/R40 and still assert OFF.
    const worldTex = report.network.responses.filter((r) => r.phase === 'load' && /^\/assetpack\/terrain\/textures\//.test(r.url) && r.status === 200);
    const legacyTex = report.network.responses.filter((r) => r.phase === 'load' && /^\/data\/terrain\/g_/.test(r.url));
    const uvSource = /get\('terrain'\)\s*!==\s*'legacy'/.test(src);
    report.measurements.terrainWorldUV = { uvSource, worldTex: worldTex.length, legacyTex: legacyTex.length };
    check('default: terrain world UV on (R41 TER-15) with ?terrain=legacy kill switch present', uvSource && worldTex.length > 0 && legacyTex.length === 0, JSON.stringify({ uvSource, worldTex: worldTex.length, legacyTex: legacyTex.length }));
    check('default: native minimap fitted mode off (MINIMAP_MODE native only on explicit ?minimap=native)', /get\('minimap'\)[^;]*===\s*'native'/.test(src), 'native opt-in form present');
    check('default: minimap fog fitted mask off (MM_FOG on only with ?mmfog=on)', /get\('mmfog'\)[^;]*===\s*'on'/.test(src), 'mmfog opt-in form present');
    check('default: fog fit/live off (FOG_LIVE only with ?fog=live)', /const FOG_LIVE = FOG_Q === 'live'/.test(src) || /FOG_LIVE\s*=\s*false/.test(src), 'FOG_LIVE default-off form present');
    // default-off means TINT_MODE is null unless the URL explicitly names a tint preset; the colorpipe line may add
    // its own guard in front of the same opt-in expression, which still keeps the default null.
    const tintOff = /const TINT_MODE = [^;]*TINT_PRESETS\[TINT_Q\][^;]*\?\s*TINT_Q\s*:\s*null/.test(src) || /TINT_MODE\s*=\s*null/.test(src);
    check('default: warm tint off (TINT_MODE only for explicit preset)', tintOff, 'tint default-off form: ' + tintOff);
    // R44-r2 (2026-12-28): R40-A promoted the exact shadow/player layer path to default ON (?r38=0 falls back to the
    // quarter-resolution approximate layers); r1 expected approximate layers OFF. Assert the current default:
    // source default-on form + runtime switch value + this boot's traffic (exact atlas-shadow requested, no approximate pngs).
    const s1Exact = await H.ev('window.__GAME_UI__.state && window.__GAME_UI__.state.r38Exact');
    const approxReq = report.network.responses.filter((r) => r.phase === 'load' && /\/data\/assetpack\/layers\/.*\.png/.test(r.url));
    const exactReq = report.network.responses.filter((r) => r.phase === 'load' && /\/assetpack\/sprites\/\d+\/atlas-shadow\.png/.test(r.url));
    const exactForm = /get\('r38'\)\s*===\s*null\s*\?\s*true\s*:/.test(src);
    report.measurements.exactLayerDefault = { r38Exact: s1Exact, exactForm, exactShadowReq: exactReq.length, approxLayerReq: approxReq.length, layers: s1.ap.layers };
    check('default: exact shadow/player layers on (R40-A), approximate frame layers not requested', s1Exact === true && exactForm && exactReq.length > 0 && approxReq.length === 0, JSON.stringify({ r38Exact: s1Exact, exactForm, exactShadowReq: exactReq.length, approxLayerReq: approxReq.length, layers: s1.ap.layers }));
    check('default: lite approximate layers OFF', s1.ap.liteLayers.enabled === false, JSON.stringify(s1.ap.liteLayers));
    check('default: minimap native off (getMinimapState.mode legacy)', mm.mode === 'legacy' && mm.mmFog === false, JSON.stringify({ mode: mm.mode, mmFog: mm.mmFog }));
    check('default: fog compositor off (no live/fit fog)', fog.live === false && (fog.mode === null || fog.mode === 'off'), JSON.stringify({ mode: fog.mode, live: fog.live }));
  } else if (query !== '') {
    na('default-off assumptions', 'non-default query ' + query, '');
  }

  // ---- 5. world projection includes height term + centre from canvas (CAM-15/CAM-17/CAM-23) ----
  // Evaluate the page's own projection if exposed, else infer from source text + a rendered probe of a known entity.
  const proj = await H.ev(`(() => { try { if (typeof worldToScreen === 'function') return { kind: 'function', text: String(worldToScreen).slice(0, 600) }; } catch (_) {} return { kind: 'module-scope-not-global' }; })()`);
  report.projection = proj;
  // Probe: a known entity at a known frame. Its drawn screen position (from clientPointForEntity) vs a hand model with/without z.
  const hits = await H.api('listHitEntities', 40);
  report.hitSample = hits.slice(0, 8);
  check('hit list available for projection probe (drawn entities found)', Array.isArray(hits) && hits.length > 0, 'hits=' + (hits && hits.length));
  // Source-level: extract the page's own worldToScreen/projection function text from the served app.js.
  const fnBody = (() => {
    const m = /function\s+worldToScreen\s*\(([^)]*)\)\s*\{/.exec(src);
    if (!m) return null;
    let i = m.index + m[0].length, depth = 1, end = -1;
    for (; i < src.length; i++) { const ch = src[i]; if (ch === '{') depth++; else if (ch === '}') { depth--; if (depth === 0) { end = i + 1; break; } } }
    return end > 0 ? { params: m[1], body: src.slice(m.index, Math.min(end, m.index + 3000)) } : null;
  })();
  report.projectionFn = fnBody ? { params: fnBody.params, body: fnBody.body.slice(0, 800) } : null;
  const projText = fnBody ? fnBody.body : '';
  const zParam = fnBody ? (String(fnBody.params).split(',').map((q) => q.trim())[2] || '').replace(/=.*$/, '').trim() : '';
  const hasZParam = !!zParam;
  const hasZTerm = zParam ? new RegExp('\\b' + zParam.replace(/[$]/g, '\\$') + '\\b').test(projText.slice(projText.indexOf('{') + 1)) : false;
  check('CAM-17: world projection takes a height term (3rd parameter used in the body)', hasZParam && hasZTerm, fnBody ? ('params=(' + fnBody.params + ') heightParam=' + zParam + ' usedInBody=' + hasZTerm) : 'worldToScreen not found in served app.js');
  const centreFromCanvas = !!fnBody && !/\b960\b/.test(projText) && !/\b540\b/.test(projText) && /\/\s*2|width\s*\*\s*0\.5/i.test(projText);
  check('CAM-23: screen centre is derived from the canvas rather than literal 960/540 in the projection', fnBody ? centreFromCanvas : false, fnBody ? ('literals960/540=' + (/return\s*\[\s*960\s*\+/.test(projText))) : 'function not found');
  // numerical probe of the height term (z=0 vs z=1 must differ vertically only) when projection is callable in page scope
  if (proj && proj.kind === 'function') {
    let probe = null;
    try { probe = await H.ev(`(() => { try { const a = worldToScreen(100, 100, 0), b = worldToScreen(100, 100, 1); return { a, b }; } catch (e) { return { err: String(e) }; } })()`); } catch (_) {}
    report.projectionProbe = probe;
    if (probe && !probe.err && Array.isArray(probe.a) && Array.isArray(probe.b)) {
      const dx = Math.abs(probe.b[0] - probe.a[0]), dy = probe.a[1] - probe.b[1];
      check('CAM-15: height +1 moves the screen point up (~58.79 px at s=1) with no horizontal change', dx < 1e-6 && dy > 40 && dy < 80, JSON.stringify({ dx, dyUp: dy }));
    }
  } else {
    na('CAM-15 numerical height probe', 'worldToScreen is module-scoped (not a global after bundling/module evaluation)', 'checked source text instead');
  }

  // ---- 6. last frame and exact seek/pause ----
  await H.api('seekFrame', 9486); const e1 = await H.api('getState');
  check('seekFrame(9486) lands on the last real frame', e1.frame === 9486 && e1.playing === false, JSON.stringify({ frame: e1.frame, playing: e1.playing }));
  await H.api('seekFrame', 9485); const e2 = await H.api('getState');
  check('seekFrame(9485) is frame-exact (one frame back)', e2.frame === 9485, 'frame=' + e2.frame);
  const reach = await H.api('testIndexReachability');
  report.reachability = reach;
  check('all 9487 frame indices reachable and only real frames (monotonic)', reach && reach.checked === 9487 && reach.ok === 9487 && reach.bad === 0 && reach.mono === true, JSON.stringify(reach));
  // play to the end: from near-end, playback must stop at 9486 and never exceed it
  await H.api('seekFrame', 9483); await H.api('setSpeed', 4); await H.api('play');
  let maxF = 0, st = null; const t0 = Date.now();
  while (Date.now() - t0 < 15000) { st = await H.api('getState'); if (st.frame > maxF) maxF = st.frame; if (st.playing === false) break; await sleep(200); }
  report.playToEnd = { final: st && st.frame, maxF, playing: st && st.playing, ms: Date.now() - t0 };
  check('playback stops at the last frame 9486 (never beyond)', st && st.frame === 9486 && maxF <= 9486 && st.playing === false, JSON.stringify(report.playToEnd));
  // pause is frame-exact: pause then two state reads keep the same frame
  await H.api('seekFrame', 2000); await H.api('play'); await sleep(900); const before = await H.api('getState'); await H.api('pause'); await sleep(30); const p1 = await H.api('getState'); await sleep(400); const p2 = await H.api('getState');
  report.pause = { before: before.frame, p1: p1.frame, p2: p2.frame, playing: p2.playing };
  check('pause freezes the frame exactly (no drift after pause)', p2.playing === false && p1.frame === p2.frame, JSON.stringify(report.pause));
  // display interpolation while playing is allowed, paused display equals exact frame (lookFrame must be null when paused)
  const ip = await H.api('getInterpState'); report.interpPaused = ip;
  check('paused display state is exact (interp not active while paused)', ip && ip.playing === false && (ip.active === false || ip.t === 0), JSON.stringify({ active: ip && ip.active, t: ip && ip.t, frame: ip && ip.frame }));

  // ---- 7. network/exceptions ----
  report.httpErrorsCount = report.httpErrors.length; report.exceptionsCount = report.exceptions.length;
  const fatalNet = report.httpErrors.filter((e) => e.type === 'Document' || /app\.(js|css)$/.test(e.url));
  check('no fatal network errors on document/app assets', fatalNet.length === 0, JSON.stringify(fatalNet.slice(0, 3)));
  check('no uncaught page exceptions', report.exceptions.length === 0, JSON.stringify(report.exceptions.slice(0, 2)));
  // classify each check by the work line that owns the behaviour, so a single-line snapshot can be read fairly
  // (e.g. the camera snapshot is not expected to switch the defaults of the other lines).
  const areaOf = (n) => /^default:/.test(n) ? 'defaults' : /CAM-|track|camera|zoom/i.test(n) ? 'camera' : /seek|playback|pause|timeline|reachab|frame/i.test(n) ? 'time' : 'general';
  report.areas = {};
  for (const c of report.checks) { const a = areaOf(c.name); (report.areas[a] = report.areas[a] || { pass: 0, fail: 0, na: 0 }); if (c.na) report.areas[a].na++; else if (c.ok) report.areas[a].pass++; else report.areas[a].fail++; }
  report.areaOwners = { camera: 'wave1/r30-camera', defaults: 'wave1/r30-defaults', time: 'wave1/r30-time' };
  finish(report, label, check);
  try { await H.close(); } catch (_) {}
  process.exit(report.ok ? 0 : 1);
}
main().catch(async (e) => { report.fatal = String(e && e.stack || e).slice(0, 2000); console.error('FATAL', report.fatal); try { await H.close(); } catch (_) {} finish(report, label, check); process.exit(1); }).finally(async () => { try { await H.close(); } catch (_) {} });
