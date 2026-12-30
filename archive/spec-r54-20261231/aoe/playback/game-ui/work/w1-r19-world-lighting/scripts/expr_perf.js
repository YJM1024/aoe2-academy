(() => {
  const ST = window.__GAME_UI__.state; const s = window.__GAME_UI__.api.getState();
  return { frame: ST.frame, renders: s.renders, lastRenderMs: s.lastRenderMs, renderMsAvg: s.renderMsAvg, renderTotalMsAvg: s.renderTotalMsAvg, renderMsTotal: s.renderMsTotal,
    ap: { loadedCount: s.ap.loadedCount, pixelsMB: s.ap.pixelsMB, peakPixelsMB: s.ap.peakPixelsMB, peakCommittedMB: s.ap.peakCommittedMB, peakInflight: s.ap.peakInflight, peakLiveCount: s.ap.peakLiveCount, scratchPeakMB: s.ap.scratchPeakMB, loadedImgs: s.ap.loadedImgs, inflight: s.ap.inflight, queued: s.ap.queued, budgetMB: s.ap.budgetMB, admitted: s.ap.admitted, evicted: s.ap.evicted, deferred: s.ap.deferred, auxPixelsMB: s.ap.auxPixelsMB, mainPixelsMB: s.ap.mainPixelsMB, shadowPixelsMB: s.ap.shadowPixelsMB, playerPixelsMB: s.ap.playerPixelsMB },
    heapMB: s.heap ? Math.round(s.heap.usedJSHeapSize/1048576) : null, selectedEffMB: ST.apPlanSnapshot && ST.apPlanSnapshot.selectedEffectiveBytesMB, selectedPages: ST.apPlanSnapshot && ST.apPlanSnapshot.selectedPages, skippedPages: ST.apPlanSnapshot && ST.apPlanSnapshot.skippedPages };
})()
