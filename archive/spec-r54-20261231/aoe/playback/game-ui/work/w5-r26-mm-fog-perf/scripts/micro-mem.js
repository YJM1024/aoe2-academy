(() => {
  const SX = 170.5 / 120, SY = 0.75, X0 = 174, Y0 = 88.5, eax = SX + 0.35, eay = SY + 0.15;
  function mkPath(seed) { let d = ''; for (let y = 0; y < 120; y++) for (let x = 0; x < 120; x++) { if ((x * 7 + y * 13 + seed) % 10 < 4) continue; const px = X0 + (x + y - 120) * SX, py = Y0 + (y - x) * SY; d += 'M' + px + ' ' + (py - eay) + 'L' + (px + eax) + ' ' + py + 'L' + px + ' ' + (py + eay) + 'L' + (px - eax) + ' ' + py + 'Z'; } return new Path2D(d); }
  const mb = () => performance.memory ? Math.round(performance.memory.usedJSHeapSize / 1048576 * 10) / 10 : null;
  const r = { before: mb() };
  let kept = []; for (let i = 0; i < 3; i++) kept.push(mkPath(i));
  r.after3 = mb();
  for (let i = 3; i < 20; i++) kept.push(mkPath(i));
  r.after20 = mb();
  r.keptLen = kept.length;
  return r;
})()
