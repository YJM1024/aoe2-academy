(() => {
  const ST = window.__GAME_UI__.state;
  const plan = ST.apPlan, snap = ST.apPlanSnapshot || {};
  const fs = ST.frameStats || {};
  const meta = ST.apMeta.get(8923);
  const row = meta && meta.frames[17]; const pg = row ? meta.pages[row[0]] : null;
  const url = pg ? (meta.liteRoot || '/assetpack-lite/') + pg.main : null;
  const keysSnap = Object.keys(snap);
  const small = {};
  for (const k of keysSnap) { const v = snap[k]; if (v == null || typeof v !== 'object') small[k] = v; else if (Array.isArray(v)) small[k] = 'array:' + v.length; else small[k] = 'obj:' + Object.keys(v).length; }
  return { frame: ST.frame, renders: ST.renders, planFrame: plan && plan.frame, planSnap: small, url,
    allowedHas: plan ? plan.allowed.has(url) : null, allowedN: plan ? plan.allowed.size : null,
    allowedSample: plan ? [...plan.allowed].slice(0, 10) : null,
    apImgsHas: ST.apImgs.has(url), apImgsN: ST.apImgs.size, apImgs8923: [...ST.apImgs.keys()].filter(u => u.includes('8923')),
    apDeferredHas: ST.apDeferred.has(url), apDeferredN: ST.apDeferred.size,
    planSkippedCalls: fs.apPlanSkippedCalls, deferredCalls: fs.apDeferredCalls, imgStartedCalls: fs.apImgStartedCalls, pendingImg: fs.apPendingImg,
    notDrawnTop: fs.apNotDrawnTop, liteDraws: ST.apLiteDraws, apDrawables: fs.apDrawables, entitiesDrawnTotal: fs.entitiesDrawnTotal,
    diag8923: fs.apNotDrawnTop ? fs.apNotDrawnTop.filter(e => e.slot === 8923) : null,
    snapDetail: { demandPages: snap.demandPages, base: snap.demandBasePages, lite: snap.demandLitePages, budget: snap.budgetMB, chosenMainN: Array.isArray(snap.chosenMain) ? snap.chosenMain.length : null, chosenAuxN: Array.isArray(snap.chosenAux) ? snap.chosenAux.length : null } };
})()
