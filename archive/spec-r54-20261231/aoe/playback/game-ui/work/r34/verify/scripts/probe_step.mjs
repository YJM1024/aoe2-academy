// focused probe: ArrowRight step timing (frame vs dataFrame) on a snapshot; optional ?query
import { snapshotDir, makeReport, makeCheck, makeNa, createHarness, finish, sleep } from './r30_lib.mjs';
import fs from 'node:fs';
const arg = (n, d) => { const i = process.argv.indexOf('--' + n); return i >= 0 ? process.argv[i + 1] : d; };
const snap = snapshotDir(arg('snap'));
const label = arg('out', 'probe-step');
const report = makeReport('aoe-r33-probe-step/1', snap);
const check = makeCheck(report); const na = makeNa(report);
const H = createHarness(report, { snap, minFree: Number(process.env.R30_MIN_FREE || 300) });
async function main() {
  try { await H.start(); } catch (e) { console.error('start fail', e.message); try { await H.close(); } catch (_) {} process.exit(2); }
  await H.goto(H.origin + '/', 'default');
  const api = (m, ...a) => H.api(m, ...a);
  const out = [];
  await api('seekFrame', 10);
  for (let i = 0; i < 6; i++) {
    const t0 = Date.now();
    await H.keyPress('ArrowRight');
    let st = await api('getState'); const imm = { frame: st.frame, dataFrame: st.dataFrame, ms: Date.now() - t0 };
    const tw = Date.now(); let settled = null;
    while (Date.now() - tw < 5000) { st = await api('getState'); if (st.dataFrame === st.frame) { settled = Date.now() - tw; break; } await sleep(20); }
    out.push({ i, imm, settledMs: settled, finalFrame: st.frame, finalDataFrame: st.dataFrame });
    await api('seekFrame', 10);
  }
  // ArrowLeft from 11 -> 10
  await api('seekFrame', 11);
  await H.keyPress('ArrowLeft');
  let s = await api('getState'); const immL = { frame: s.frame, dataFrame: s.dataFrame };
  const tw = Date.now(); let settledL = null; while (Date.now() - tw < 5000) { s = await api('getState'); if (s.dataFrame === s.frame) { settledL = Date.now() - tw; break; } await sleep(20); }
  report.measurements = { steps: out, leftImmediate: immL, leftSettledMs: settledL };
  console.log(JSON.stringify(report.measurements, null, 1));
  fs.writeFileSync('results/' + label + '.json', JSON.stringify(report, null, 2));
  await H.close(); process.exit(0);
}
main().catch(async (e) => { console.error(e); try { await H.close(); } catch (_) {} process.exit(1); });
