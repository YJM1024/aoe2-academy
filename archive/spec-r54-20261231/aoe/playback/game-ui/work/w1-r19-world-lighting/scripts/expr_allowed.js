(() => {
  const ST = window.__GAME_UI__.state;
  const allowed = ST.apPlan ? [...ST.apPlan.allowed] : [];
  const names = {};
  for (const u of allowed) { const m = u.match(/\/(?:assetpack-lite\/pages|assetpack\/sprites|renderpack\/[^/]+)\/(\d+)\//); if (m) { const e = ST.worldSprites.entries[Number(m[1])]; names[m[1]] = e ? e[0] : '?'; } }
  const fs = ST.frameStats || {};
  return { frame: ST.frame, budget: ST.apBudget/1048576, allowed, names, snap: ST.apPlanSnapshot && { selectedPages: ST.apPlanSnapshot.selectedPages, skippedPages: ST.apPlanSnapshot.skippedPages, demandPages: ST.apPlanSnapshot.demandPages, effMB: ST.apPlanSnapshot.selectedEffectiveBytesMB, selectedImages: ST.apPlanSnapshot.selectedImages }, apDrawables: fs.apDrawables, liteDraws: ST.apLiteDraws, planSkippedCalls: fs.apPlanSkippedCalls, apNotDrawnTop: (fs.apNotDrawnTop||[]).filter(e=>e.why==='plan-skipped') };
})()
