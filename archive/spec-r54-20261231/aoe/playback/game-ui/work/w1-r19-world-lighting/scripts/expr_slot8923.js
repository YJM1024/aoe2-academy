(() => {
  const ST = window.__GAME_UI__.state;
  const slot = 8923;
  const ws = ST.worldSprites.entries[slot];
  const r = ST.rows.find(r => r.i === 3726);
  const sp = ST.apSummary && ST.apSummary.sprites ? ST.apSummary.sprites[String(slot)] : null;
  const fs = ST.frameStats || {};
  const keys = Object.keys(fs);
  const extra = {};
  for (const k of keys) if (typeof fs[k] !== 'object' && /8923|3726|missing|fail|marker|blank/i.test(k)) extra[k] = fs[k];
  return { frame: ST.frame, row: r ? { i: r.i, x: r.x, y: r.y, sp: r.sp, t: r.t, o: r.o, m: r.m, f: r.f, s: r.s } : null,
    ws: ws || null, ap: sp || null, apEligibleFrame: ST.apEligibleFrame, preset: ST.preset, apSummaryKeys: ST.apSummary ? Object.keys(ST.apSummary) : null,
    markersVisible: ST.showMarkers, draws: ST.apDrawables, entitiesWithSample: fs.entitiesWithSample, entitiesWithAssetpack: fs.entitiesWithAssetpack, entitiesDrawnTotal: fs.entitiesDrawnTotal,
    apBlank: fs.apBlank, apUnsupportedCalls: fs.apUnsupportedCalls, apPendingImg: fs.apPendingImg, apPendingMeta: fs.apPendingMeta, apDeferredCalls: fs.apDeferredCalls, apFrameNullCalls: fs.apFrameNullCalls,
    spriteKeysAround: ST.apSummary && ST.apSummary.sprites ? Object.keys(ST.apSummary.sprites).filter(k => k === String(slot)) : null,
    screenshotHash: ST.lastRenderHash || null };
})()
