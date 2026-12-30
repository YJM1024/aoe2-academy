import fs from 'node:fs'; import path from 'node:path';
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const files = fs.readdirSync(path.join(ROOT, 'results')).filter((f) => /^ab120-.*\.json$/.test(f)).sort();
const rows = [];
for (const f of files) {
  const r = JSON.parse(fs.readFileSync(path.join(ROOT, 'results', f), 'utf8'));
  const cps = r.memory.checkpoints; const get = (n) => cps.find((c) => c.name === n);
  const g = get('afterGc'), p = get('prePlay'), pp = get('afterPause'), s120 = cps.filter((c) => c.name.startsWith('play_')).sort((a, b) => a.name.localeCompare(b.name, undefined, { numeric: true })).at(-1);
  const main = (c) => (c?.rss.procs || []).filter((x) => x.type === 'renderer').sort((a, b) => b.rssMB - a.rssMB)[0]?.rssMB;
  rows.push({ f, app: (r.inputs.appSha256 || '').slice(0, 8), err: r.consoleErrors.length, fatal: r.fatal ? 1 : 0,
    rssPre: p?.rss.totalRssMB, rssLastPlay: s120?.rss.totalRssMB, rssPause: pp?.rss.totalRssMB, rssGc: g?.rss.totalRssMB,
    mainPre: main(p), mainLastPlay: main(s120), mainPause: main(pp), mainGc: main(g),
    heapGc: g?.cdp.heapUsage?.usedMB, domGc: g?.cdp.dom?.nodes, lisGc: g?.cdp.dom?.jsEventListeners,
    cvGc: g?.cdp.objects?.HTMLCanvasElement, cvPre: p?.cdp.objects?.HTMLCanvasElement, cvPeak: Math.max(...cps.map((c) => c.cdp.objects?.HTMLCanvasElement || 0)),
    imGc: g?.cdp.objects?.HTMLImageElement, imPre: p?.cdp.objects?.HTMLImageElement,
    nodeGc: g?.cdp.objects?.Node, nodePre: p?.cdp.objects?.Node,
    fps: r.perf?.raf?.observedFpsSteady, drawMs: r.render?.trueDrawMsPerDraw, load0: Math.round(r.loadavgAtStart?.[0] ?? 0), snap: r.memory.snap });
}
console.log(JSON.stringify(rows, null, 1));
