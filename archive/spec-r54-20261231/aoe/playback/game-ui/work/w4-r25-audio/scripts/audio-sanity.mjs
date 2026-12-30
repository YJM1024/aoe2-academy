// Minimal WebAudio sanity probe, independent of the game UI: is a headless Chrome AudioContext clock
// advancing at all right now on this machine? Usage: node audio-sanity.mjs [cdpPort]
import { CDP, sleep } from './cdp-lib.mjs';

const port = Number(process.argv[2] || 9341);
const list = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
const page = list.find((t) => t.type === 'page');
const cdp = await new CDP(page.webSocketDebuggerUrl).open();
await cdp.send('Page.enable'); await cdp.send('Runtime.enable');
await cdp.send('Page.navigate', { url: 'about:blank' });
await sleep(500);
const res = await cdp.eval(`(async () => {
  const out = {};
  const ac = new AudioContext({ latencyHint: 'interactive' });
  out.state0 = ac.state; out.sr = ac.sampleRate; out.t0 = ac.currentTime; out.baseLatency = ac.baseLatency; out.outputLatency = ac.outputLatency;
  out.destMaxCh = ac.destination.maxChannelCount;
  try { out.sinkId = ac.sinkId; } catch (e) {}
  try { const ts = ac.getOutputTimestamp(); out.outTs0 = { c: ts.contextTime, p: ts.performanceTime }; } catch (e) { out.outTsErr = String(e); }
  // silent-ish oscillator -> gain 0.001 -> analyser -> destination
  const osc = ac.createOscillator(); const g = ac.createGain(); g.gain.value = 0.05; const an = ac.createAnalyser(); an.fftSize = 1024;
  osc.frequency.value = 440; osc.connect(g); g.connect(an); an.connect(ac.destination);
  osc.start();
  const buf = new Float32Array(1024);
  const read = () => { an.getFloatTimeDomainData(buf); let ss = 0, pk = 0; for (let i = 0; i < 1024; i++) { const v = buf[i]; ss += v * v; pk = Math.max(pk, Math.abs(v)); } return { rmsDbfs: Math.round(20 * Math.log10(Math.max(Math.sqrt(ss / 1024), 1e-9))), peak: pk }; };
  await new Promise((r) => setTimeout(r, 300));
  out.t1 = ac.currentTime; out.state1 = ac.state; out.p1 = read(); out.at1 = performance.now();
  try { out.r = await Promise.race([ac.resume().then(() => 'resolved'), new Promise((r) => setTimeout(() => r('timeout'), 3000))]); } catch (e) { out.resumeErr = String(e); }
  out.t2 = ac.currentTime; out.state2 = ac.state;
  await new Promise((r) => setTimeout(r, 1500));
  out.t3 = ac.currentTime; out.state3 = ac.state; out.p3 = read(); out.at3 = performance.now();
  try { const ts = ac.getOutputTimestamp(); out.outTs3 = { c: ts.contextTime, p: ts.performanceTime }; } catch (e) {}
  try { out.sinkId3 = ac.sinkId; } catch (e) {}
  out.baseLatency3 = ac.baseLatency; out.outputLatency3 = ac.outputLatency;
  try { ac.close(); out.closed = true; } catch (e) {}
  return out;
})()`, { awaitPromise: true, timeoutMs: 30000 });
console.log(JSON.stringify(res, null, 1));
cdp.close();
