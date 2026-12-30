import fs from 'node:fs'; import path from 'node:path';
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const files = fs.readdirSync(path.join(ROOT, 'results')).filter((f) => /^ab120-.*\.json$/.test(f)).sort();
for (const f of files) {
  const r = JSON.parse(fs.readFileSync(path.join(ROOT, 'results', f), 'utf8'));
  const cps = r.memory.checkpoints;
  console.log('==', f, 'app', (r.inputs.appSha256 || '').slice(0, 8), 'playMs', r.inputs.playMs, 'loadavg0', r.loadavgAtStart?.[0], 'errors', r.consoleErrors.length, 'fatal', r.fatal ? 'YES' : 'no');
  for (const c of cps) {
    const major = (c.rss.procs || []).filter((p) => p.type === 'renderer').sort((a, b) => b.rssMB - a.rssMB)[0];
    const o = c.cdp.objects || {};
    console.log(c.name.padEnd(11), 'rss', String(c.rss.totalRssMB).padStart(7), 'main', String(major?.rssMB).padStart(6), 'heapU', String(c.cdp.heapUsage?.usedMB).padStart(6), 'tot', String(c.cdp.heapUsage?.totalMB).padStart(6), 'domNodes', String(c.cdp.dom?.nodes).padStart(5), 'lis', String(c.cdp.dom?.jsEventListeners).padStart(4), 'objs', JSON.stringify({ Node: o.Node, El: o.Element, Cv: o.HTMLCanvasElement, Im: o.HTMLImageElement, Path2D: o.Path2D, F32: o.Float32Array, F64: o.Float64Array, Map: o.Map, Set: o.Set }));
    if (c.name === 'afterGc' && c.footprint) console.log('   footprint:\n' + c.footprint.text.split('\n').slice(0, 16).map((x) => '   | ' + x).join('\n'));
  }
}
