#!/usr/bin/env node
// R39: exactness probe — float32 GLSL replication of R38 r38TeamPixel/r38ShadowDraw vs the JS double reference, real pages.
// Usage: node shader_exact.mjs [--pages 10,102,...] [--teams 0..7]
import fs from 'node:fs';
import path from 'node:path';
import { createHarness, makeReport, sleep } from '../tools/gpu_lib.mjs';

const HERE = path.dirname(new URL(import.meta.url).pathname);
const OUT = path.resolve(HERE, '..', 'results');
const arg = (n, d) => { const i = process.argv.indexOf('--' + n); return i >= 0 ? process.argv[i + 1] : d; };
const PAGES = (arg('pages', '10,102,10220,171,1949,1249,10222,1288') || '').split(',').filter(Boolean);
const report = makeReport('aoe-r39-shader-exact/2', path.resolve(HERE, '..', 'cand', 'snap'));
report.checks = []; report.measurements = {};
const H = createHarness(report, { snap: report.snapshot, minFree: Number(process.env.R39_MIN_FREE || 120), liveOrigin: process.env.R39_LIVE_ORIGIN || 'http://127.0.0.1:54420' });

const PAGE_JS = `(async () => {
  const PAGES = ${JSON.stringify(PAGES)};
  const TEAMS = [[0,0,1],[1,0.094,0.094],[0.039,0.659,0.137],[0.855,0.855,0.114],[0.452,0.903,0.903],[0.572,0.106,1],[0.5,0.5,0.5],[0.96,0.58,0.072]];
  function refPixel(R,G,B,M,T){ const a=1,gl=1,mode=1; const L=gl*(0.299*R+0.587*G+0.114*B); let t1,t2; if(mode>0){t1=a+M*(0.5-a); t2=0.5+M*(a-0.5);} else {t1=a;t2=0.5;} let shaded,fac; if(L<t1){const u=L/t1; shaded=[u*T[0],u*T[1],u*T[2]]; fac=2*t2;} else {const u=(1-L)/(1-t1); shaded=[u*(T[0]-1)+1,u*(T[1]-1)+1,u*(T[2]-1)+1]; fac=2*((2*L-1)*(0.5-t2)+t2);} const sd=[R*gl*fac,G*gl*fac,B*gl*fac]; return [M*shaded[0]+(1-M)*sd[0], M*shaded[1]+(1-M)*sd[1], M*shaded[2]+(1-M)*sd[2]]; }
  const VS = '#version 300 es\\nin vec2 aPos; out vec2 vUv; void main(){ vUv = aPos*0.5+0.5; gl_Position = vec4(aPos,0.,1.); }';
  const FS = '#version 300 es\\nprecision highp float; in vec2 vUv; out vec4 o; uniform sampler2D uMain; uniform sampler2D uMask; uniform vec3 uT;\\n' +
    'void main(){ vec4 m = texture(uMain, vUv); float M = texture(uMask, vUv).r; float a = 1.0, gl=1.0; float L = gl*(0.299*m.r + 0.587*m.g + 0.114*m.b); float t1 = a + M*(0.5-a); float t2 = 0.5 + M*(a-0.5); vec3 shaded; float fac; if (L < t1) { float u = L/t1; shaded = u*uT; fac = 2.0*t2; } else { float u = (1.0-L)/(1.0-t1); shaded = u*(uT-1.0)+1.0; fac = 2.0*((2.0*L-1.0)*(0.5-t2)+t2); } vec3 sd = m.rgb*gl*fac; vec3 o3 = M*shaded + (1.0-M)*sd; o3 = clamp(o3, 0.0, 1.0); if (m.a < 128.0/255.0) { o = vec4(0.0); } else { o = vec4(o3, 1.0); } }';
  const FS_SHADOW = '#version 300 es\\nprecision highp float; in vec2 vUv; out vec4 o; uniform sampler2D uMain;\\n' +
    'void main(){ float s = floor(texture(uMain, vUv).r * 255.0 + 0.5); float f = s <= 95.0 ? 255.0 - 2.0*s : 64.0; o = vec4(vec3(f/255.0), 1.0); }';
  function mkGL(w,h){ const c = document.createElement('canvas'); c.width=w; c.height=h; const gl = c.getContext('webgl2',{preserveDrawingBuffer:true,premultipliedAlpha:false,antialias:false,alpha:true}); if(!gl) return null; return {c,gl}; }
  async function loadImg(url){ const im = new Image(); im.url = url; im.src = url; await im.decode(); return im; }
  function prog(gl, fs){ const sh=(t,s)=>{const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(o));return o;}; const p=gl.createProgram();gl.attachShader(p,sh(gl.VERTEX_SHADER,VS));gl.attachShader(p,sh(gl.FRAGMENT_SHADER,fs));gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(p));return p; }
  const out = { pages: [], renderer: null };
  const sum = await (await fetch('/assetpack/summary.json')).json().catch(() => null);
  const metas = {};
  const files = await (await fetch('/assetpack/manifest.json')).json().catch(() => null);
  // read manifest/content list to find metadata filename by sprite id — fall back to direct try
  async function metaFor(sid){ for (const cand of ['/data/assetpack/sprite-' + sid + '.json']) { try { const r = await fetch(cand); if (r.ok) return await r.json(); } catch (_) {} } return null; }
  for (const sid of PAGES) {
    try {
      const meta = await metaFor(sid); if (!meta) { out.pages.push({ sid, err: 'nometa' }); continue; }
      const pg = meta.pages[0];
      const main = await loadImg('/assetpack/' + pg.main); const mask = await loadImg('/assetpack/' + pg.player); const shadow = await loadImg('/assetpack/' + pg.shadow);
      const w = main.naturalWidth, h = main.naturalHeight;
      const mc = document.createElement('canvas'); mc.width = w; mc.height = h; const cx = mc.getContext('2d', { willReadFrequently: true }); cx.drawImage(main, 0, 0); const d = cx.getImageData(0, 0, w, h).data;
      cx.clearRect(0,0,w,h); cx.drawImage(mask, 0, 0); const kd0 = cx.getImageData(0,0,w,h).data;
      cx.clearRect(0,0,w,h); cx.drawImage(shadow, 0, 0); const sd0 = cx.getImageData(0,0,w,h).data;
      const G = mkGL(w, h); if (!G) { out.pages.push({ sid, err: 'nogl' }); continue; }
      const { gl, c } = G; out.renderer = gl.getParameter(gl.RENDERER); out.vendor = gl.getParameter(gl.VENDOR);
      const vsBuf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, vsBuf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1, 1,-1, -1,1, 1,1]), gl.STATIC_DRAW);
      const pTeam = prog(gl, FS); const pSh = prog(gl, FS_SHADOW);
      function tex(img, fmt) { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); if (fmt === 'rgba8') gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, img); else gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, gl.RED, gl.UNSIGNED_BYTE, img); return t; }
      const tM = tex(main, 'rgba8'); const tK = tex(mask, 'r8'); const tS = tex(shadow, 'r8');
      gl.viewport(0, 0, w, h); gl.disable(gl.BLEND); gl.disable(gl.DITHER);
      gl.useProgram(pTeam);
      const loc = (p, n) => gl.getAttribLocation(p, 'aPos'); gl.bindBuffer(gl.ARRAY_BUFFER, vsBuf); gl.enableVertexAttribArray(loc(pTeam,'aPos')); gl.vertexAttribPointer(loc(pTeam,'aPos'), 2, gl.FLOAT, false, 0, 0);
      gl.uniform1i(gl.getUniformLocation(pTeam,'uMain'), 0); gl.uniform1i(gl.getUniformLocation(pTeam,'uMask'), 1);
      gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tM); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, tK);
      // readback of full-size float RGBA8 via framebuffer? drawing into the default framebuffer of an alpha canvas: readPixels gives premultiplied? with alpha:true and premultipliedAlpha:false the drawing buffer holds straight alpha.
      const stat = { sid, w, h, teams: [], shadowMismatch: 0, shadowSamples: 0, outOfRange: 0, alphaBad: 0 };
      for (let ti = 0; ti < TEAMS.length; ti++) {
        gl.uniform3f(gl.getUniformLocation(pTeam,'uT'), ...TEAMS[ti]);
        gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
        const buf = new Uint8Array(w * h * 4); gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, buf);
        let mm = 0, maxd = 0, sample = [], alphaBadT = 0, checked = 0;
        for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
          const j = (y * w + x) * 4; const gj = j; // texImage2D row0 = image top; framebuffer y=0 = image row 0
          if (d[j+3] < 128) { if (buf[gj+3] !== 0) alphaBadT++; continue; }
          const M = kd0[j] / 255; const T = TEAMS[ti];
          if (M <= 0) { // CPU: keep original rgb, alpha 255
            const o = [d[j], d[j+1], d[j+2]];
            if (Math.abs(buf[gj]-o[0])+Math.abs(buf[gj+1]-o[1])+Math.abs(buf[gj+2]-o[2]) > 0) { mm++; if (sample.length < 4) sample.push([x,y,o,[buf[gj],buf[gj+1],buf[gj+2]],'M0']); }
            continue;
          }
          const o = refPixel(d[j]/255, d[j+1]/255, d[j+2]/255, M, T).map(v => { const c = Math.max(0, Math.min(1, v)); return Math.round(c * 255); });
          const dd = Math.max(Math.abs(buf[gj]-o[0]), Math.abs(buf[gj+1]-o[1]), Math.abs(buf[gj+2]-o[2]));
          if (dd > 0) { mm++; if (dd > maxd) maxd = dd; if (sample.length < 4) sample.push([x,y,o,[buf[gj],buf[gj+1],buf[gj+2]],'team',ti]); }
        }
        stat.teams.push({ ti, mismatch: mm, maxd, alphaBad: alphaBadT, samples: sample });
      }
      // shadow
      gl.useProgram(pSh); gl.bindBuffer(gl.ARRAY_BUFFER, vsBuf); gl.enableVertexAttribArray(loc(pSh,'aPos')); gl.vertexAttribPointer(loc(pSh,'aPos'), 2, gl.FLOAT, false, 0, 0);
      gl.uniform1i(gl.getUniformLocation(pSh,'uMain'), 0); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tS); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
      const sbuf = new Uint8Array(w * h * 4); gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, sbuf);
      let sm = 0, sSamp = []; for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const j = (y*w+x)*4; const gj = ((h-1-y)*w+x)*4; const s = sd0[j]; const ww = (s/255 < 0.375 ? s/255 : 0.375) * 2; const f = Math.round(255*(1-ww)); if (sbuf[gj] !== f || sbuf[gj+1] !== f || sbuf[gj+2] !== f || sbuf[gj+3] !== 255) { sm++; if (sSamp.length < 4) sSamp.push([x,y,s,f,[sbuf[gj],sbuf[gj+1],sbuf[gj+2],sbuf[gj+3]]]); } }
      stat.shadowMismatch = sm; stat.shadowSamples = sSamp; stat.maskStats = { total: w*h, alpha0: (()=>{let a=0;for(let i=3;i<d.length;i+=4)if(d[i]<128)a++;return a;})(), Mzero: (()=>{let a=0;for(let i=0;i<kd0.length;i+=4)if(kd0[i]===0)a++;return a;})() };
      out.pages.push(stat);
    } catch (e) { out.pages.push({ sid, err: String(e && e.stack || e).slice(0, 300) }); }
  }
  return out;
})()`;

async function main() {
  await H.start();
  await H.goto(H.origin + '/', 'boot');
  const res = await H.ev(PAGE_JS, true);
  console.log('renderer', res.renderer, res.vendor);
  for (const p of res.pages) {
    if (p.err) { console.log(p.sid, 'ERR', p.err); continue; }
    console.log('page', p.sid, p.w + 'x' + p.h, 'teams mism', p.teams.map((t) => t.mismatch + (t.alphaBad ? '/a' + t.alphaBad : '') + (t.maxd ? ' max' + t.maxd : '')).join(' '), 'shadow', p.shadowMismatch, 'mask', JSON.stringify(p.maskStats));
    if (p.teams.some((t) => t.mismatch)) console.log('  sample', JSON.stringify(p.teams.find((t) => t.mismatch)?.samples));
    if (p.shadowMismatch) console.log('  shadowSample', JSON.stringify(p.shadowSamples));
  }
  report.measurements.probe = res;
  report.checks.push({ id: 'probe ran', ok: !!res.pages.length });
  fs.writeFileSync(path.join(OUT, 'shader-exact.json'), JSON.stringify(report, null, 2));
}
main().catch((e) => { console.error('FATAL', e && e.stack || e); process.exitCode = 1; }).finally(async () => { try { await H.close(); } catch (_) {} });
