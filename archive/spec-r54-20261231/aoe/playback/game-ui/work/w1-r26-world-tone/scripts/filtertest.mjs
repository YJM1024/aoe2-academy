#!/usr/bin/env node
// R26-B filter probe v2: exactness of feComponentTransfer table vs R25 LUT, rounding mode, guard via filter graph,
// timing in --disable-gpu and GPU mode. Uses a real-ish synthetic gradient/photo-like canvas 1920x1080.
import fs from 'node:fs'; import path from 'node:path'; import { spawn } from 'node:child_process'; import { fileURLToPath } from 'node:url';
const DIR = path.dirname(fileURLToPath(import.meta.url));
const TMP = path.join(DIR, 'tmp-ft'); fs.mkdirSync(TMP, { recursive: true });
for (const k of ['http_proxy','HTTP_PROXY','https_proxy','HTTPS_PROXY','all_proxy','ALL_PROXY','NODE_USE_ENV_PROXY']) delete process.env[k];
process.env.NO_PROXY = '127.0.0.1,localhost';
const GPU = process.argv.includes('--gpu');
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const RUN = new Date().toISOString().replace(/[:.]/g, '-');
const profile = path.join(TMP, 'p-' + RUN); fs.mkdirSync(profile, { recursive: true });
const chrome = spawn(CHROME, ['--headless=new', ...(GPU ? ['--enable-gpu', '--use-angle=metal'] : ['--disable-gpu']), '--hide-scrollbars', '--mute-audio', '--no-first-run', '--disable-extensions', '--window-size=1920,1080', '--force-device-scale-factor=1', '--remote-debugging-port=0', '--user-data-dir=' + profile, 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] }); chrome.stderr.on('data', () => {});
let ws, nextId = 1; const pending = new Map(); let sessionId = null;
const cdp = (method, params = {}, timeout = 30000) => new Promise((res, rej) => { const id = nextId++; const tm = setTimeout(() => rej(new Error('cdp timeout ' + method)), timeout); pending.set(id, { res: (v) => { clearTimeout(tm); res(v); }, rej: (e) => { clearTimeout(tm); rej(e); }, method }); ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) })); });
const js = async (expression, timeout) => { const r = await cdp('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true, timeout: timeout || 30000 }, (timeout || 30000) + 5000); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result?.value; };
const log = (...a) => process.stderr.write(a.join(' ') + '\n');
try {
  const devFile = path.join(profile, 'DevToolsActivePort'); let dev = null;
  for (let i = 0; i < 100 && !dev; i++) { if (fs.existsSync(devFile)) { const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); if (l.length >= 2) dev = { port: +l[0], path: l[1] }; } if (!dev) await sleep(150); }
  ws = new WebSocket('ws://127.0.0.1:' + dev.port + dev.path); await new Promise((res, rej) => { ws.addEventListener('open', res, { once: true }); ws.addEventListener('error', rej, { once: true }); });
  ws.addEventListener('message', (ev) => { const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString()); if (m.id) { const p = pending.get(m.id); if (!p) return; pending.delete(m.id); m.error ? p.rej(new Error(m.method + ': ' + m.error.message)) : p.res(m.result); } });
  const { targetId } = await cdp('Target.createTarget', { url: 'about:blank' });
  sessionId = (await cdp('Target.attachToTarget', { targetId, flatten: true })).sessionId;
  for (const d of ['Runtime', 'Page']) await cdp(d + '.enable');
  await cdp('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  const lut = JSON.parse(fs.readFileSync(path.join(DIR, '..', 'analysis', 'lut-r25.json'), 'utf8'));
  const res = await js(`(async () => {
    const LUT = ${JSON.stringify(lut)};
    const out = {};
    out.gl = (() => { try { const c = document.createElement('canvas'); const g = c.getContext('webgl'); if (!g) return null; const e = g.getExtension('WEBGL_debug_renderer_info'); return e ? g.getParameter(e.UNMASKED_RENDERER_WEBGL) : 'webgl-no-debug'; } catch (e) { return 'err ' + e; } })();
    // synthetic photo-like image: smooth gradients + noise + structure
    const mk = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
    const bg = mk(1920, 1080); const bx = bg.getContext('2d');
    const id = bx.createImageData(1920, 1080); const d = id.data;
    let s = 99991;
    for (let y = 0; y < 1080; y++) for (let x = 0; x < 1920; x++) {
      s = (s * 1103515245 + 12345) & 0x7fffffff; const n = ((s >> 8) & 255);
      const i = (y * 1920 + x) * 4;
      const base = Math.round(60 + 90 * Math.sin(x / 300) * Math.sin(y / 200) + 40 * Math.sin((x + y) / 90));
      d[i] = Math.max(0, Math.min(255, base + n * 0.25)); d[i+1] = Math.max(0, Math.min(255, base * 0.8 + n * 0.22 + 20)); d[i+2] = Math.max(0, Math.min(255, base * 0.55 + n * 0.15));
      // plant some pure/near black patches
      if ((x >> 5) % 11 === 0 && y > 100 && y < 300) { d[i] = 0; d[i+1] = 0; d[i+2] = 0; }
      if ((x >> 4) % 17 === 0 && y > 400 && y < 520) { d[i] = 8; d[i+1] = 5; d[i+2] = 10; }
      d[i+3] = 255;
    }
    bx.putImageData(id, 0, 0);
    window.__BG = bg; window.__TONE = id;
    const T = (ch, v) => LUT[ch][v];
    const F = (ch, k) => LUT[ch].map(v => ((v + k) / 255).toFixed(7)).join(' ');
    const mkSvg = (tables, guard) => '<svg xmlns="http://www.w3.org/2000/svg" width="0" height="0" style="position:absolute;left:0;top:0"><defs>' +
      '<filter id="tf" color-interpolation-filters="sRGB" x="0" y="0" width="100%" height="100%"><feComponentTransfer>' +
      '<feFuncR type="table" tableValues="' + tables[0] + '"/><feFuncG type="table" tableValues="' + tables[1] + '"/><feFuncB type="table" tableValues="' + tables[2] + '"/>' +
      (guard ? '</feComponentTransfer>' : '</feComponentTransfer>') + '</filter>' +
      (guard ? '<filter id="tg" color-interpolation-filters="sRGB" x="0" y="0" width="100%" height="100%">' +
        '<feComponentTransfer result="tone"><feFuncR type="table" tableValues="' + tables[0] + '"/><feFuncG type="table" tableValues="' + tables[1] + '"/><feFuncB type="table" tableValues="' + tables[2] + '"/></feComponentTransfer>' +
        '<feComponentTransfer in="SourceGraphic" result="m1"><feFuncR type="table" tableValues="' + '0 '.repeat(11) + '1 '.repeat(244) + '1' + '"/><feFuncG type="table" tableValues="' + '0 '.repeat(11) + '1 '.repeat(244) + '1' + '"/><feFuncB type="table" tableValues="' + '0 '.repeat(11) + '1 '.repeat(244) + '1' + '"/></feComponentTransfer>' +
        '<feColorMatrix in="m1" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  1 1 1 0 0" result="mask"/>' +
        '<feComposite in="tone" in2="mask" operator="in" result="toneIn"/><feComposite in="SourceGraphic" in2="mask" operator="out" result="origOut"/>' +
        '<feMerge><feMergeNode in="toneIn"/><feMergeNode in="origOut"/></feMerge></filter>' : '') + '</defs></svg>';
    // compare with/without +0.5 bias
    const test = async (bias) => {
      document.getElementById('svgw')?.remove();
      const tbl = [F('R', bias), F('G', bias), F('B', bias)];
      document.body.insertAdjacentHTML('beforeend', mkSvg(tbl, bias === 0 ? false : false).replace('<defs>', '<defs>').replace(/^<svg/, '<svg id="svgw"'));
      const c = mk(1920, 1080); document.body.appendChild(c); const x = c.getContext('2d');
      x.drawImage(bg, 0, 0);
      x.save(); x.filter = 'url(#tf)'; x.drawImage(c, 0, 0); x.restore();
      const g = x.getImageData(0, 0, 1920, 1080).data;
      let eq = 0, lo = 0, hi = 0, maxd = 0; const hist = {};
      for (let i = 0; i < g.length; i += 4) { for (let ch = 0; ch < 3; ch++) { const v = d[i+ch]; const e = T(['R','G','B'][ch], v); const dd = g[i+ch] - e; if (dd === 0) eq++; else { if (dd < 0) lo++; else hi++; if (Math.abs(dd) > maxd) maxd = Math.abs(dd); hist[dd] = (hist[dd] || 0) + 1; } } }
      c.remove();
      return { bias, eq, lo, hi, maxd, hist };
    };
    out.tblBias0 = await test(0);
    out.tblBias05 = await test(0.5);
    out.tblBias025 = await test(0.25);
    // guard filter graph: compare with JS reference (guard max<=10 keep original)
    const svgG = mkSvg([F('R', 0.5), F('G', 0.5), F('B', 0.5)], true).replace(/^<svg/, '<svg id="svgg"');
    document.body.insertAdjacentHTML('beforeend', svgG);
    out.hasGuardFilter = !!document.getElementById('tg');
    const c2 = mk(1920, 1080); document.body.appendChild(c2); const x2 = c2.getContext('2d');
    x2.drawImage(bg, 0, 0);
    x2.save(); x2.filter = 'url(#tg)'; x2.drawImage(c2, 0, 0); x2.restore();
    const g2 = x2.getImageData(0, 0, 1920, 1080).data;
    let geq = 0, gne = 0, gmax = 0, guardPx = 0, gSigned = {};
    for (let i = 0; i < g2.length; i += 4) {
      const r = d[i], gg = d[i+1], b = d[i+2]; const guarded = Math.max(r, gg, b) <= 10;
      if (guarded) guardPx++;
      for (let ch = 0; ch < 3; ch++) {
        const e = guarded ? d[i+ch] : T(['R','G','B'][ch], d[i+ch]);
        const dd = g2[i+ch] - e;
        if (dd === 0) geq++; else { gne++; if (Math.abs(dd) > gmax) gmax = Math.abs(dd); gSigned[dd] = (gSigned[dd] || 0) + 1; }
      }
    }
    out.guardFilter = { geq, gne, gmax, guardPx, gSigned };
    c2.remove();
    // timing: filtered self-draws (bias .5 graph) vs plain drawImage, with rAF yield between
    const tm = () => { const c = mk(1920, 1080); document.body.appendChild(c); const x = c.getContext('2d'); x.drawImage(bg, 0, 0); return { c, x }; };
    const t1 = tm(); const t2 = tm();
    // warm
    for (let k = 0; k < 3; k++) { t1.x.save(); t1.x.filter = 'url(#tg)'; t1.x.drawImage(t1.c, 0, 0); t1.x.restore(); await new Promise(r => requestAnimationFrame(r)); }
    const filtered = [];
    for (let k = 0; k < 15; k++) { const t0 = performance.now(); t1.x.save(); t1.x.filter = 'url(#tg)'; t1.x.drawImage(t1.c, 0, 0); t1.x.restore(); filtered.push(performance.now() - t0); await new Promise(r => requestAnimationFrame(r)); }
    for (let k = 0; k < 3; k++) { t2.x.drawImage(t2.c, 0, 0); await new Promise(r => requestAnimationFrame(r)); }
    const plain = [];
    for (let k = 0; k < 15; k++) { const t0 = performance.now(); t2.x.drawImage(t2.c, 0, 0); plain.push(performance.now() - t0); await new Promise(r => requestAnimationFrame(r)); }
    // rAF interval with filter vs without while looping 60 frames
    out.timing = { filteredMs: filtered, plainMs: plain };
    // CSS filter: put bg in a canvas in DOM, set style.filter = url(#tg), measure rAF deltas
    document.body.innerHTML = '';
    document.body.insertAdjacentHTML('beforeend', svgG.replace('id="svgg"', 'id="svgg"'));
    const dc = mk(1920, 1080); document.body.appendChild(dc); dc.style.position = 'absolute'; dc.style.left = '0'; dc.style.top = '0';
    const dx = dc.getContext('2d'); dx.drawImage(bg, 0, 0);
    const rafDeltas = (n) => new Promise((res) => { const a = []; let last = performance.now(); let k = 0; const loop = (t) => { a.push(t - last); last = t; if (++k < n) requestAnimationFrame(loop); else res(a); }; requestAnimationFrame(loop); });
    out.rafBeforeCss = await rafDeltas(30);
    dc.style.filter = 'url(#tg)';
    await new Promise(r => requestAnimationFrame(r));
    out.cssComputed = getComputedStyle(dc).filter;
    out.rafAfterCss = await rafDeltas(30);
    // CSS filter exactness: screenshot pixel compare? do via drawImage of DOM not possible; rely on ctx test.
    window.__DC = dc;
    return out;
  })()`, 120000);
  log('GPU=' + GPU, JSON.stringify({ gl: res.gl, tblBias0: res.tblBias0, tblBias05: res.tblBias05, tblBias025: res.tblBias025, guardFilter: { ...res.guardFilter, gSigned: undefined }, cssComputed: res.cssComputed }, null, 1));
  const st = (a) => { const s = [...a].sort((x, y) => x - y); return { n: a.length, p50: s[Math.floor(a.length * 0.5)], p90: s[Math.floor(a.length * 0.9)], min: s[0], max: s[a.length - 1] }; };
  log('timing filtered', JSON.stringify(st(res.timing.filteredMs)), '\n timing plain', JSON.stringify(st(res.timing.plainMs)));
  log('raf before css', JSON.stringify(st(res.rafBeforeCss)), '\n raf after css', JSON.stringify(st(res.rafAfterCss)));
  fs.writeFileSync(path.join(DIR, '..', 'analysis', 'filtertest-' + (GPU ? 'gpu' : 'nogpu') + '.json'), JSON.stringify(res, null, 1));
  await cdp('Browser.close', {}, 5000);
} catch (e) { console.error('FT ERROR', e.stack || e); }
process.exit(0);
