// sanity2: create AudioContext after a real CDP mouse gesture; measure clock over 2.5s.
import { CDP, sleep } from './cdp-lib.mjs';
const port = Number(process.argv[2] || 9341);
const list = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
const page = list.find((t) => t.type === 'page');
const cdp = await new CDP(page.webSocketDebuggerUrl).open();
await cdp.send('Page.enable'); await cdp.send('Runtime.enable');
await cdp.send('Page.navigate', { url: 'data:text/html,<body style="margin:0"><button id=b style="width:400px;height:200px">b</button><script>window.G=0;document.getElementById("b").onclick=()=>{G++}</script></body>' });
await sleep(600);
// real trusted click
await cdp.send('Input.dispatchMouseEvent', { type: 'mousePressed', x: 100, y: 100, button: 'left', buttons: 1, clickCount: 1 });
await sleep(30);
await cdp.send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: 100, y: 100, button: 'left', buttons: 0, clickCount: 1 });
await sleep(100);
const clicked = await cdp.eval('window.G');
const res = await cdp.eval(`(async () => {
  const out = { clicked: window.G };
  const ac = new AudioContext({ latencyHint: 'interactive' });
  out.state0 = ac.state; out.sr = ac.sampleRate;
  const osc = ac.createOscillator(); const g = ac.createGain(); g.gain.value = 0.05; const an = ac.createAnalyser(); an.fftSize = 1024;
  osc.frequency.value = 440; osc.connect(g); g.connect(an); an.connect(ac.destination); osc.start();
  const buf = new Float32Array(1024);
  const read = () => { an.getFloatTimeDomainData(buf); let ss = 0; for (let i = 0; i < 1024; i++) { const v = buf[i]; ss += v * v; } return Math.round(20 * Math.log10(Math.max(Math.sqrt(ss / 1024), 1e-9))); };
  out.t0 = ac.currentTime;
  try { out.r = await Promise.race([ac.resume().then(() => 'resolved'), new Promise((r) => setTimeout(() => r('timeout'), 3000))]); } catch (e) { out.err = String(e); }
  await new Promise((r) => setTimeout(r, 400));
  out.t1 = ac.currentTime; out.state = ac.state; out.p1 = read(); out.outLat = ac.outputLatency; out.baseLat = ac.baseLatency;
  await new Promise((r) => setTimeout(r, 2200));
  out.t2 = ac.currentTime; out.state2 = ac.state; out.p2 = read(); out.outLat2 = ac.outputLatency;
  try { const ts = ac.getOutputTimestamp(); out.outTs = { c: ts.contextTime, p: ts.performanceTime }; } catch (e) {}
  try { out.sinkId = ac.sinkId; } catch (e) {}
  try { ac.close(); } catch (e) {}
  return out;
})()`, { awaitPromise: true, timeoutMs: 30000 });
console.log(JSON.stringify(res, null, 1));
cdp.close();
