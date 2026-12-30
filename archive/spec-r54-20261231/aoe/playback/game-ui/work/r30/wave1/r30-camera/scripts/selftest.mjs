// Static self-test for R30-CAM changes: extract camera/zoom functions from snap/app.js and exercise them in Node.
import fs from 'node:fs';
const src = fs.readFileSync(new URL('../snap/app.js', import.meta.url), 'utf8');
const take = (name) => { const i = src.indexOf('function ' + name); if (i < 0) throw new Error('missing ' + name); let d = 0, j = src.indexOf('{', i); for (let k = j; k < src.length; k++) { if (src[k] === '{') d++; else if (src[k] === '}') { d--; if (!d) return src.slice(i, k + 1); } } throw new Error('brace'); };
const st = { cameraZoom: 1.0, zoomTier: 1, zoomRenderQuery: null, zoomTransition: null, zoomAnchor: null };
const cv = { width: 1920, height: 1080 };
const ctx = { ST: st, cam: { u: 0, v: 0, s: 1 }, $: () => cv, CAM_Z_MIN: 0.75, CAM_Z_MAX: 1.25, CAM_PX_PER_CELL: 48, CAM_Z_LIFT: 48 * Math.sqrt(1.5), CAM_Z_WINDOW_US: 1250000, requestAnimationFrame: () => {} };
const code = ['CAM_Z_MIN','CAM_Z_MAX','CAM_PX_PER_CELL','CAM_Z_LIFT','CAM_Z_WINDOW_US'].map(n => `const ${n}=ctx.${n};`).join('')
  + 'const ST=ctx.ST, cam=ctx.cam, $=ctx.$;\n' + ['clampZoom','zoomToScale','zoomTargetZoom','viewW','viewH','viewCx','viewCy','worldToScreen','screenToWorld'].map(take).join('\n');
new Function('ctx', code + '\nctx.f={clampZoom,zoomToScale,viewW,viewH,viewCx,viewCy,worldToScreen,screenToWorld};')(ctx);
const f = ctx.f, ok = (c, m) => { if (!c) { console.log('FAIL', m); process.exitCode = 1; } else console.log('ok', m); };
ok(Math.abs(f.worldToScreen(0,0)[0] - 960) < 1e-9 && Math.abs(f.worldToScreen(0,0)[1] - 540) < 1e-9, 'centre 960/540 by canvas');
ok(Math.abs(f.worldToScreen(1,0)[0] - 1008) < 1e-9 && Math.abs(f.worldToScreen(1,0)[1] - 516) < 1e-9, 'world +x -> (+48,-24)');
ok(Math.abs(f.worldToScreen(1,0,1)[1] - (516 - 48*Math.sqrt(1.5))) < 1e-9, 'z lifts by 58.7878*s');
const r = f.screenToWorld(f.worldToScreen(3,7,1)[0], f.worldToScreen(3,7,1)[1], 1);
ok(Math.abs(r[0]-3)<1e-9 && Math.abs(r[1]-7)<1e-9, 'screenToWorld inverts with z');
ok(f.clampZoom(0.5)===0.75 && f.clampZoom(2)===1.25 && f.clampZoom(1)===1, 'zoom clamp [0.75,1.25]');
ok(f.zoomToScale(1)===1 && f.zoomToScale(0.75)===0.75 && f.zoomToScale(1.25)===1.25, 'tier1 scale=z, multiplier 1 (unconfirmed conservative)');
st.zoomTier = 2; ok(Math.abs(f.zoomToScale(0.75)-0.5)<1e-9 && Math.abs(f.zoomToScale(1.25)-1.5)<1e-9, 'tier2 scale=2z-1');
st.zoomTier = 1; st.zoomRenderQuery = true; ok(f.zoomToScale(1)===2, 'tier1 with render query true -> 2z');
cv.width = 1280; cv.height = 720; st.zoomRenderQuery = null; ctx.cam.s = 1;
ok(f.viewCx()===640 && f.viewCy()===360 && Math.abs(f.worldToScreen(0,0)[0]-640)<1e-9, 'centre follows actual canvas size');
// CAM-14 transition curve: extract steps and emulate endUs at a fixed "now".
const trCode = ['zoomTransitionStep'].map(take).join('\n');
const tr = { start: 0.8, target: 1.2, endUs: 0, }; st.zoomTransition = { ...tr, endUs: 0 }; ctx.cam.s = 1;
const fn = new Function('ctx', 'const CAM_Z_WINDOW_US=ctx.CAM_Z_WINDOW_US; const ST=ctx.ST,cam=ctx.cam; const zoomToScale=ctx.f.zoomToScale; const applyZoomAnchor=()=>{};' + trCode + '; return zoomTransitionStep;')(ctx);
const nowMs = 1250; st.zoomTransition = { start: 0.8, target: 1.2, endUs: nowMs * 1000 };
const still = fn(nowMs + 0.001); // now > end -> snap
ok(st.cameraZoom === 1.2 && !st.zoomTransition && ctx.cam.s === 1.2, 'transition snap at end');
const t0 = nowMs - 5000; st.zoomAnchor = null;
st.zoomTransition = { start: 0.8, target: 1.2, endUs: t0 * 1000 + 1250000 }; fn(t0 + 1249.9);
ok(Math.abs(st.cameraZoom - 1.2) < 1e-6, 'elapsed~1250 -> progress t~1 -> target');
st.zoomTransition = { start: 0.8, target: 1.2, endUs: t0 * 1000 + 1250000 }; fn(t0 + 360);
const p360 = 0.5 * 1 + 0.5 * 0; const exp360 = 0.8 + 0.4 * (1 - Math.pow(1 - p360, 4));
ok(Math.abs(st.cameraZoom - exp360) < 1e-9, 'elapsed=360 -> t=0.5 -> ease 0.9375');
console.log('CAM-14 check done');
// CAM-03 immediate path: no transition object, clamp applied.
st.cameraZoom = 1; st.zoomTransition = null; ctx.cam.s = 1;
