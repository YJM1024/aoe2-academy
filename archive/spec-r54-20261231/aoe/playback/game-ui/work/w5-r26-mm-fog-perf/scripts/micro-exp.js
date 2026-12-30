(() => {
  const cv = document.createElement('canvas'); cv.width = 348; cv.height = 189; document.body.appendChild(cv);
  const ctx = cv.getContext('2d');
  const X0 = 1729.5 - 1555.5, Y0 = 978 - 889.5, SX = 170.5 / 120, SY = 0.75;
  const mx = (x, y) => X0 + (x + y - 120) * SX, my = (x, y) => Y0 + (y - x) * SY;
  const eax = SX + 0.35, eay = SY + 0.15;
  const W = 120, H = 120;
  // synthetic masks with varying explored fraction
  function mkMask(frac) { const a = new Uint8Array(14400); for (let i = 0; i < 14400; i++) a[i] = (i % 100) < frac * 100 ? 1 : 0; return a; }
  const masks = [mkMask(1), mkMask(0.5), mkMask(0.01)];
  const time = (fn, n) => { for (let i = 0; i < 3; i++) fn(); const t = []; for (let i = 0; i < n; i++) { const a = performance.now(); fn(); t.push(performance.now() - a); } t.sort((a, b) => a - b); return { med: +t[n >> 1].toFixed(2), min: +t[0].toFixed(2), max: +t[n - 1].toFixed(2) }; };
  const out = {};
  for (const [mi, mask] of masks.entries()) {
    let nu = 0; for (let i = 0; i < 14400; i++) if (!mask[i]) nu++;
    const r = { unexplored: nu };
    r.build = time(() => { const p = new Path2D(); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { if (mask[y * W + x]) continue; const px = mx(x, y), py = my(x, y); p.moveTo(px, py - eay); p.lineTo(px + eax, py); p.lineTo(px, py + eay); p.lineTo(px - eax, py); p.closePath(); } window.__p = p; }, 15);
    const p = window.__p;
    r.fillPath = time(() => { ctx.clearRect(0, 0, 348, 189); ctx.fillStyle = '#010000'; ctx.fill(p); }, 15);
    // offscreen mask canvas per mask
    const mc = document.createElement('canvas'); mc.width = 348; mc.height = 189; const mctx = mc.getContext('2d'); mctx.fillStyle = '#010000'; mctx.fill(p);
    r.drawImageOffscreen = time(() => { ctx.clearRect(0, 0, 348, 189); ctx.drawImage(mc, 0, 0); }, 30);
    // putImageData path: build ImageData once per mask
    const id = new ImageData(new Uint8ClampedArray(348 * 189 * 4), 348, 189);
    r.putImageDataRaw = time(() => { ctx.clearRect(0, 0, 348, 189); ctx.putImageData(id, 0, 0); }, 15);
    // full terrain fill + mask as one offscreen composed canvas
    const tc = document.createElement('canvas'); tc.width = 348; tc.height = 189; const tctx = tc.getContext('2d');
    const paths = new Map(); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const c = ['#e4a252', '#e2a152', '#dd9e52'][(x + y) % 3]; let q = paths.get(c); if (!q) { q = new Path2D(); paths.set(c, q); } const px = mx(x, y), py = my(x, y); q.moveTo(px, py - eay); q.lineTo(px + eax, py); q.lineTo(px, py + eay); q.lineTo(px - eax, py); q.closePath(); }
    r.terrainFill = time(() => { tctx.clearRect(0, 0, 348, 189); for (const [c, q] of paths) { tctx.fillStyle = c; tctx.fill(q); } }, 15);
    r.composedDraw = time(() => { ctx.clearRect(0, 0, 348, 189); ctx.drawImage(tc, 0, 0); }, 30);
    out['mask_' + mi] = r;
  }
  return out;
})()
