import fs from 'node:fs'; import path from 'node:path';
import { ROOT, acquireLock, openChrome, makeReport } from './r44rt_lib.mjs';
const TEST = `(async () => {
  const out = {};
  try {
    const ctx = new AudioContext();
    out.state = ctx.state;
    const osc = ctx.createOscillator(); osc.frequency.value = 440;
    const g = ctx.createGain(); g.gain.value = 0.2;
    const tap = ctx.createScriptProcessor(4096, 2, 2);
    const zero = ctx.createGain(); zero.gain.value = 0;
    let chunks = 0, sum = 0, n = 0, peak = 0;
    tap.onaudioprocess = (ev) => { chunks++; const ib = ev.inputBuffer; for (let c = 0; c < ib.numberOfChannels; c++) { const d = ib.getChannelData(c); for (let i = 0; i < d.length; i++) { const v = d[i]; sum += v*v; peak = Math.max(peak, Math.abs(v)); n++; } } for (let c = 0; c < ev.outputBuffer.numberOfChannels; c++) ev.outputBuffer.getChannelData(c).fill(0); };
    osc.connect(g); g.connect(tap); tap.connect(zero); zero.connect(ctx.destination);
    osc.start();
    const t0 = ctx.currentTime;
    await new Promise(r => setTimeout(r, 2000));
    out.t1 = ctx.currentTime; out.t0 = t0; out.delta = ctx.currentTime - t0; out.chunks = chunks; out.rms = Math.sqrt(sum / Math.max(1,n)); out.peak = peak; out.samples = n;
    return out;
  } catch (e) { out.err = String(e && e.stack || e); return out; }
})()`;
const report = { schema: 'r44-tap-test/1', variants: [] };
const release = await acquireLock({ log: (s) => console.log(s) });
const variants = [ {name:'nullsink', args:['--disable-audio-output']}, {name:'baseline', args:[]} ];
for (const v of variants) {
  let H = null; const rep = makeReport('x/1');
  try { H = await openChrome({ report: rep, profileTag: 'taptest-' + v.name, extraArgs: v.args });
    const r = await H.ev(TEST, true); report.variants.push({ name: v.name, args: v.args, result: r }); console.log('RESULT', v.name, JSON.stringify(r));
    await H.close(); H = null;
  } catch (e) { console.log('ERR', e.message); try { if (H) await H.close(); } catch (_) {} }
}
fs.writeFileSync(path.join(ROOT, 'results', 'r44rt-tap-test.json'), JSON.stringify(report, null, 1));
release();
