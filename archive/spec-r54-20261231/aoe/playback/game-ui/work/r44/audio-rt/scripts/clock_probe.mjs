#!/usr/bin/env node
// clock_probe.mjs — why does AudioContext.currentTime freeze? Try a handful of Chrome flag variants on about:blank
// (no page load needed: create a bare AudioContext + oscillator -> destination). Reports clock delta over 1.5 s wall
// and ScriptProcessor callback count per variant. Serial through work/r44/.chrome-lock.
import fs from 'node:fs';
import path from 'node:path';
import { ROOT, acquireLock, openChrome, makeReport, sleep } from './r44rt_lib.mjs';

const VARIANTS = [
  { name: 'baseline', args: [] },
  { name: 'fake-device', args: ['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream'] },
  { name: 'inprocess-audio', args: ['--disable-features=AudioServiceOutOfProcess'] },
  { name: 'fake+inprocess', args: ['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream', '--disable-features=AudioServiceOutOfProcess'] },
  { name: 'mute-audio', args: ['--mute-audio'] },
  { name: 'disable-audio-output', args: ['--disable-audio-output'] },
  { name: 'no-autoplay-policy', args: ['--autoplay-policy=no-user-gesture-required'] },
];
const TEST = `(async () => {
  const out = { at: performance.now() };
  try {
    const ctx = window.__PH_CTX__ || (window.__PH_CTX__ = new AudioContext());
    out.createdState = ctx.state;
    if (ctx.state === 'suspended') { try { await ctx.resume(); } catch (e) { out.resumeErr = String(e); } }
    out.stateAfterResume = ctx.state;
    if (!window.__PH_OSC__) {
      const osc = ctx.createOscillator(); osc.frequency.value = 440;
      const g = ctx.createGain(); g.gain.value = 0.2;
      const tap = ctx.createScriptProcessor(4096, 2, 2);
      window.__PH_CHUNKS__ = 0; window.__PH_OSC__ = osc; window.__PH_TAP__ = tap;
      tap.onaudioprocess = (ev) => { window.__PH_CHUNKS__++; };
      osc.connect(g); g.connect(tap); tap.connect(ctx.destination); osc.start();
    }
    out.t0 = ctx.currentTime; out.chunks0 = window.__PH_CHUNKS__;
    await new Promise(r => setTimeout(r, 1500));
    out.t1 = ctx.currentTime; out.chunks1 = window.__PH_CHUNKS__;
    out.delta = out.t1 - out.t0; out.stateEnd = ctx.state; out.wallDeltaMs = performance.now() - out.at;
    return out;
  } catch (e) { out.err = String(e && e.stack || e); return out; }
})()`;

async function main() {
  const report = { schema: 'r44-clock-probe/1', at: new Date().toISOString(), variants: [] };
  const log = (s) => console.log(s);
  const release = await acquireLock({ log });
  try {
    for (const v of VARIANTS) {
      const rep = makeReport('r44-clock-probe-one/1');
      let H = null;
      try {
        H = await openChrome({ report: rep, profileTag: 'clock-' + v.name, extraArgs: v.args });
        const r = await H.ev(TEST, true);
        report.variants.push({ name: v.name, args: v.args, result: r });
        log('VARIANT ' + v.name + ' -> ' + JSON.stringify(r));
        await H.close(); H = null;
      } catch (e) {
        report.variants.push({ name: v.name, args: v.args, error: String(e && e.message || e).slice(0, 300) });
        log('VARIANT ' + v.name + ' ERROR ' + String(e && e.message || e).slice(0, 200));
        try { if (H) await H.close(); } catch (_) {}
      }
      await sleep(500);
    }
    fs.writeFileSync(path.join(ROOT, 'results', 'r44rt-clock-probe.json'), JSON.stringify(report, null, 1));
  } finally { release(); }
}
main().catch((e) => { console.error(e); process.exit(1); });
