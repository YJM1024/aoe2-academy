(() => {
  const X0 = 1729.5 - 1555.5, Y0 = 978 - 889.5, SX = 170.5 / 120, SY = 0.75;
  const mx = (x, y) => X0 + (x + y - 120) * SX, my = (x, y) => Y0 + (y - x) * SY;
  const eax = SX + 0.35, eay = SY + 0.15;
  const W = 120, H = 120;
  function mkMask(frac) { const a = new Uint8Array(14400); for (let i = 0; i < 14400; i++) a[i] = (i % 100) < frac * 100 ? 1 : 0; return a; }
  const mask = mkMask(0.4); // ~60% unexplored = 8640
  const time = (fn, n) => { for (let i = 0; i < 2; i++) fn(); const t = []; for (let i = 0; i < n; i++) { const a = performance.now(); fn(); t.push(performance.now() - a); } t.sort((a, b) => a - b); return { med: +t[n >> 1].toFixed(2), min: +t[0].toFixed(2), max: +t[n - 1].toFixed(2) }; };
  const out = {};
  let nu = 0; for (let i = 0; i < 14400; i++) if (!mask[i]) nu++; out.unexplored = nu;

  out.A_current_moveTo = time(() => { const p = new Path2D(); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { if (mask[y * W + x]) continue; const px = mx(x, y), py = my(x, y); p.moveTo(px, py - eay); p.lineTo(px + eax, py); p.lineTo(px, py + eay); p.lineTo(px - eax, py); p.closePath(); } window.__pA = p; }, 7);
  // B: SVG path string -> new Path2D(str)
  const tB0 = performance.now(); let s = '';
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { if (mask[y * W + x]) continue; const px = mx(x, y), py = my(x, y); s += `M${px} ${py - eay}L${px + eax} ${py}L${px} ${py + eay}L${px - eax} ${py}Z`; }
  const tB1 = performance.now(); const pB = new Path2D(s); const tB2 = performance.now();
  out.B_svgString = { strBuildMs: +(tB1 - tB0).toFixed(2), pathParseMs: +(tB2 - tB1).toFixed(2), strLen: s.length };
  window.__pB = pB; window.__sB = s;
  out.B_pathOnly = time(() => { window.__pB = new Path2D(window.__sB); }, 7);
  out.B_full = time(() => { let q = ''; for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { if (mask[y * W + x]) continue; const px = mx(x, y), py = my(x, y); q += `M${px} ${py - eay}L${px + eax} ${py}L${px} ${py + eay}L${px - eax} ${py}Z`; } window.__pB = new Path2D(q); }, 7);
  // C: rects (for reference, not same geometry) - fillRect 3x1.5 per tile
  const cv = document.createElement('canvas'); cv.width = 348; cv.height = 189; document.body.appendChild(cv); const ctx = cv.getContext('2d');
  out.C_fillRectApprox = time(() => { ctx.clearRect(0, 0, 348, 189); ctx.fillStyle = '#010000'; for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { if (mask[y * W + x]) continue; const px = mx(x, y), py = my(x, y); ctx.fillRect(px - eax, py - eay, 2 * eax, 2 * eay); } }, 7);
  // D: fill both Path2D objects to compare raster output hashes (toDataURL)
  ctx.clearRect(0, 0, 348, 189); ctx.fillStyle = '#010000'; ctx.fill(window.__pA); const imgA = ctx.getImageData(0, 0, 348, 189).data;
  ctx.clearRect(0, 0, 348, 189); ctx.fillStyle = '#010000'; ctx.fill(window.__pB); const imgB = ctx.getImageData(0, 0, 348, 189).data;
  let diff = 0, maxd = 0; for (let i = 0; i < imgA.length; i++) { const d = Math.abs(imgA[i] - imgB[i]); if (d) { diff++; if (d > maxd) maxd = d; } }
  out.D_AB_diffBytes = diff; out.D_AB_maxd = maxd;
  // E: cached path fill per draw: drawImage of offscreen mask vs fill path
  const mc = document.createElement('canvas'); mc.width = 348; mc.height = 189; const mctx = mc.getContext('2d'); mctx.fillStyle = '#010000'; mctx.fill(window.__pA);
  out.E_fillPathPerDraw = time(() => { ctx.clearRect(0, 0, 348, 189); ctx.fillStyle = '#010000'; ctx.fill(window.__pA); ctx.getImageData(0, 0, 1, 1); }, 10);
  out.E_drawImagePerDraw = time(() => { ctx.clearRect(0, 0, 348, 189); ctx.drawImage(mc, 0, 0); ctx.getImageData(0, 0, 1, 1); }, 10);
  // F: string join variant: array of strings join
  out.F_StringJoinPath = time(() => { const a = []; for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { if (mask[y * W + x]) continue; const px = mx(x, y), py = my(x, y); a.push('M' + px + ' ' + (py - eay) + 'L' + (px + eax) + ' ' + py + 'L' + px + ' ' + (py + eay) + 'L' + (px - eax) + ' ' + py + 'Z'); } window.__pF = new Path2D(a.join('')); }, 7);
  // G: integer-rounded coordinates string
  out.G_rounded = time(() => { const a = []; for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { if (mask[y * W + x]) continue; const px = mx(x, y), py = my(x, y); a.push('M' + (Math.round(px * 100) / 100) + ' ' + (Math.round((py - eay) * 100) / 100) + 'L' + (Math.round((px + eax) * 100) / 100) + ' ' + (Math.round(py * 100) / 100) + 'L' + (Math.round(px * 100) / 100) + ' ' + (Math.round((py + eay) * 100) / 100) + 'L' + (Math.round((px - eax) * 100) / 100) + ' ' + (Math.round(py * 100) / 100) + 'Z'); } window.__pG = new Path2D(a.join('')); }, 7);
  return out;
})()
