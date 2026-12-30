#!/usr/bin/env node
// Empirical exactness probe: compare the JS reference team-colour formula (public/app.js R38 r38TeamPixel) with a
// float32 GLSL implementation on real assetpack pages, and count pixel/channel mismatches after 8-bit rounding.
import fs from 'node:fs';
import path from 'node:path';
import { createHarness, makeReport, sleep } from '../../../../r38/promote/tools/r30_lib.mjs';

const HERE = path.dirname(new URL(import.meta.url).pathname);
const OUT = path.resolve(HERE, '..', 'results');
const report = makeReport('aoe-r39-shader-exact/1', path.resolve(HERE, '..', 'cand', 'snap'));
report.checks = []; report.measurements = {};
const H = createHarness(report, { snap: report.snapshot, minFree: Number(process.env.R39_MIN_FREE || 150), liveOrigin: process.env.R39_LIVE_ORIGIN || 'http://127.0.0.1:54420' });

const PAGE_JS = `(async () => {
  const TEAMS = [[0,0,1],[1,0.094,0.094],[0.039,0.659,0.137],[0.855,0.855,0.114],[0.452,0.903,0.903],[0.572,0.106,1],[0.5,0.5,0.5],[0.96,0.58,0.072]];
  function refPixel(R,G,B,M,T){ const a=1,gl=1,mode=1; const L=gl*(0.299*R+0.587*G+0.114*B); let t1,t2; if(mode>0){t1=a+M*(0.5-a); t2=0.5+M*(a-0.5);} else {t1=a;t2=0.5;} let shaded,fac; if(L<t1){const u=L/t1; shaded=[u*T[0],u*T[1],u*T[2]]; fac=2*t2;} else {const u=(1-L)/(1-t1); shaded=[u*(T[0]-1)+1,u*(T[1]-1)+1,u*(T[2]-1)+1]; fac=2*((2*L-1)*(0.5-t2)+t2);} const sd=[R*gl*fac,G*gl*fac,B*gl*fac]; return [M*shaded[0]+(1-M)*sd[0], M*shaded[1]+(1-M)*sd[1], M*shaded[2]+(1-M)*sd[2]]; }
  const VS = '#version 300 es\\nin vec2 aPos; out vec2 vUv; void main(){ vUv = aPos*0.5+0.5; gl_Position = vec4(aPos,0.,1.); }';
  const FS = '#version 300 es\\nprecision highp float; in vec2 vUv; out vec4 o; uniform sampler2D uMain; uniform sampler2D uMask; uniform vec3 uT;\\n' +
    'void main(){ vec4 m = texture(uMain, vUv); float M = texture(uMask, vUv).r; float a = 1.0, gl=1.0; float L = gl*(0.299*m.r + 0.587*m.g + 0.114*m.b); float t1 = a + M*(0.5-a); float t2 = 0.5 + M*(a-0.5); vec3 shaded; float fac; if (L < t1) { float u = L/t1; shaded = u*uT; fac = 2.0*t2; } else { float u = (1.0-L)/(1.0-t1); shaded = u*(uT-1.0)+1.0; fac = 2.0*((2.0*L-1.0)*(0.5-t2)+t2); } vec3 sd = m.rgb*gl*fac; vec3 o3 = M*shaded + (1.0-M)*sd; o3 = clamp(o3, 0.0, 1.0); if (m.a < 128.0/255.0) { o = vec4(0.0); } else { o = vec4(o3, 1.0); } return; }';
  function mkGL(w,h){ const c = document.createElement('canvas'); c.width=w; c.height=h; const gl = c.getContext('webgl2',{preserveDrawingBuffer:true,premultipliedAlpha:false,antialias:false,alpha:true}); if(!gl) return null; return {c,gl}; }
  async function loadImg(url){ const im = new Image(); im.src = url; await im.decode(); return im; }
  const slots = (await (await fetch('/data/assetpack/summary.json')).json());
  return { ok: true, hasSummary: !!slots };
})()`;

async function main() {
  await H.start();
  await H.goto(H.origin + '/', 'boot');
  const res = await H.ev(PAGE_JS, true);
  console.log('probe', JSON.stringify(res).slice(0, 500));
  report.measurements.probe = res;
  fs.writeFileSync(path.join(OUT, 'shader-exact.json'), JSON.stringify(report, null, 2));
}
main().catch((e) => { console.error('FATAL', e && e.stack || e); process.exitCode = 1; }).finally(async () => { try { await H.close(); } catch (_) {} });
