(() => {
  const ST = window.__GAME_UI__.state;
  const meta = ST.apMeta.get(8923);
  if (!meta) return { err: 'no meta', apMetaHas: ST.apMeta.has(8923) };
  const fn = meta.frameNum | 0, fa = Math.max(1, meta.facetNum | 0);
  const row = meta.frames[17];
  const pg = row ? meta.pages[row[0]] : null;
  const url = pg && pg.main ? (meta.liteRoot || '/assetpack-lite/') + pg.main : null;
  const imgEntry = url && ST.apImgs.get(url) ? { ...ST.apImgs.get(url), img: !!ST.apImgs.get(url).img } : null;
  return { fn, fa, nrames: meta.frames.length, row17: row, row0: meta.frames[0], pg, url, imgEntry: imgEntry ? JSON.parse(JSON.stringify({ hasImg: !!(imgEntry.img), px: imgEntry.px })) : null,
    allowed: ST.apPlan ? [...ST.apPlan.allowed].filter(u => u === url) : null, planHas: ST.apPlan ? ST.apPlan.allowed.has(url) : null,
    liteRoot: meta.liteRoot, keys: Object.keys(meta).slice(0, 40),
    rowsNonBlank: meta.frames.map((r, i) => r && !r[8] ? i : -1).filter(i => i >= 0).slice(0, 40),
    drawables: ST.apDrawables, liteDraws: ST.apLiteDraws };
})()
