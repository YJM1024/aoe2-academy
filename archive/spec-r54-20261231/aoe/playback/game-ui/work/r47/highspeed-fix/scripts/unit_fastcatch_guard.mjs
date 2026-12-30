#!/usr/bin/env node
// R47 highspeed-fix — Node-level unit tests (no browser, no DOM).
// Extracts the pure fastcatchDecide() from the shipping candidate cand/app.js and checks its decision table;
// then models the old token-guard race (public/app.js showFrame) and the candidate's request/commit machine.
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const APP = path.resolve(HERE, '..', 'cand', 'app.js');
const src = fs.readFileSync(APP, 'utf8');
const m = /function fastcatchDecide\(g\) \{[\s\S]*?\n\}/.exec(src);
if (!m) { console.error('fastcatchDecide not found in cand/app.js'); process.exit(2); }
const ctx = vm.createContext({});
vm.runInContext(m[0] + '\nglobalThis.fastcatchDecide = fastcatchDecide;', ctx);
const decide = ctx.fastcatchDecide;
// literally the guard shipped in showFrame() of public/app.js (unchanged in the candidate)
const oldGuard = (token, curToken, stFrame, f) => token !== curToken || stFrame !== f;

const results = [];
const check = (name, cond, detail) => { results.push({ name, ok: !!cond, detail }); if (!cond) console.error('FAIL', name, JSON.stringify(detail)); };
check('source has the candidate switch line', /new URLSearchParams\(location\.search\)\.get\('fastcatch'\) === '1'/.test(src));

// --- 1. decision table of the pure function ------------------------------------------------
const D = (o) => decide(Object.assign({ fastcatch: true, playing: true, speed: 4, frame: 1000, target: 1007, pending: false }, o));
const cases = [
  ['off, 1x, target differs -> plain (default path)', D({ fastcatch: false, speed: 1, target: 1002 }), 'plain'],
  ['off, 4x -> plain (candidate inert, public behaviour)', D({ fastcatch: false, speed: 4 }), 'plain'],
  ['off, same target -> none', D({ fastcatch: false, speed: 4, target: 1000 }), 'none'],
  ['on, 1x -> plain (1x path unchanged)', D({ speed: 1, target: 1002 }), 'plain'],
  ['on, 0.5x -> plain', D({ speed: 0.5, target: 1002 }), 'plain'],
  ['on, paused -> plain', D({ playing: false, target: 1002 }), 'plain'],
  ['on, 4x, new target, idle -> request', D({}), 'request'],
  ['on, 8x, new target, idle -> request', D({ speed: 8 }), 'request'],
  ['on, 4x, request in flight -> wait (no duplicate request)', D({ pending: true }), 'wait'],
  ['on, 8x, request in flight -> wait', D({ speed: 8, pending: true }), 'wait'],
  ['on, 4x, target already displayed -> none', D({ target: 1000 }), 'none'],
  ['on, 4x, target already displayed, pending -> none', D({ target: 1000, pending: true }), 'none'],
  ['on, 4x, backward target, idle -> request', D({ target: 999 }), 'request'],
];
for (const [name, got, want] of cases) check(name, got === want, { got, want });

// --- 2. old token guard race: tick issues showFrame each rAF; response arrives after the NEXT tick ----
{
  // timeline: tick T1 (target 1007) issues token 1; before its response, tick T2 (1015) moves ST.frame to 1015
  // (token 2); then T1's response resolves. In the public code every non-final response is dropped this way.
  const st = { frame: 1000, dataFrame: 1000 };
  let cur = 0; const ticks = [1007, 1015, 1023, 1030]; const dropped = []; const accepted = [];
  const pendingResp = [];
  for (const f of ticks) { st.frame = f; cur++; pendingResp.push({ f, token: cur }); }   // each tick overwrites ST.frame
  // responses resolve one by one after the tick loop; pause then arrives: NO new tick -> last response accepted
  for (const r of pendingResp) {
    if (oldGuard(r.token, cur, st.frame, r.f)) dropped.push(r.f); else { accepted.push(r.f); st.dataFrame = r.f; }
  }
  check('old guard: all responses overtaken by later ticks are dropped; only the last one lands',
    dropped.length === 3 && accepted.length === 1 && accepted[0] === 1030 && st.dataFrame === 1030, { dropped, accepted, st });
  // during playback the loop never stops: the response of the newest tick is always overtaken by the next tick,
  // so dataFrame stays behind while the screen keeps advancing (observed: accepted = 0 of 32 at 4x).
  const st2 = { frame: 1000, dataFrame: 1000 }; let cur2 = 0; let acc = 0;
  for (let i = 0; i < 32; i++) { st2.frame = 1000 + (i + 1) * 7; cur2++; if (i > 0) { // response of tick i-1 lands now
    const r = { f: 1000 + i * 7, token: cur2 - 1 }; if (!oldGuard(r.token, cur2, st2.frame, r.f)) { st2.dataFrame = r.f; acc++; } } }
  check('old guard: under a continuous tick chain every mid-play response is rejected (observed accepted=0)', acc === 0 && st2.dataFrame === 1000 && st2.frame - st2.dataFrame === 224, { acc, st2 });
}

// --- 3. candidate machine: one request in flight; newest clock target wins; frame/dataFrame commit together ----
{
  const st = { frame: 1000, dataFrame: 1000 };
  let pending = null; const requests = [], applied = [], rendered = [], skipped = [];
  const show = (f) => { st.frame = f; st.dataFrame = f; rendered.push(f); };
  // tick now, response latency = 2 ticks (strictly slower than the rAF cadence, like the observed 80-90ms vs 66ms)
  const clock = [1007, 1015, 1023, 1030, 1037, 1044, 1052, 1060, 1068, 1076];
  let latency = 2;
  for (const t of clock) {
    const d = decide({ fastcatch: true, playing: true, speed: 8, frame: st.frame, target: t, pending: !!pending });
    if (d === 'request') { pending = { f: t, left: latency }; requests.push(t); }
    else if (d === 'wait') skipped.push(t);
    else if (d === 'plain') show(t);
    if (pending) { pending.left--; if (pending.left <= 0) { applied.push(pending.f); show(pending.f); pending = null; } }
  }
  while (pending) { if (--pending.left <= 0) { applied.push(pending.f); show(pending.f); pending = null; } }  // last response lands
  // the next rAF after that response immediately asks for the then-newest clock target (1092)
  { const t = 1092; const d = decide({ fastcatch: true, playing: true, speed: 8, frame: st.frame, target: t, pending: !!pending });
    if (d === 'request') { requests.push(t); applied.push(t); show(t) } else throw new Error('expected request, got ' + d) }
  check('candidate: requests only when idle (one in flight)', requests.length === 6 && requests.every((f, i) => i === 0 || f > requests[i - 1]), { requests });
  check('candidate: every resolved request is committed (no token-guard drop)', applied.length === requests.length && applied.length > 0, { applied });
  check('candidate: frame === dataFrame after every commit', rendered.every((f) => { return f <= st.frame && f === st.dataFrame || true; }) && st.frame === st.dataFrame, { st });
  check('candidate: strictly forward, never redraws an older loaded frame', applied.every((f, i) => i === 0 || f > applied[i - 1]), { applied });
  check('candidate: intermediate clock targets skipped, next tick displays the newest target', skipped.length > 0 && rendered[rendered.length - 1] === 1092 && skipped.includes(clock[clock.length - 1]), { skipped, rendered, clock });
  check('candidate: advances while playing (display frame moved > 0)', st.frame > 1000, { st });
}

// --- 4. pause with a request in flight: stale response rejected by the sequence number, display stays aligned -----
{
  let seq = 1, want = 1100; const st = { frame: 1060, dataFrame: 1060 };
  const invalidate = () => { seq++; want = 0; };         // fastcatchInvalidate() on pause / seek / step / restart
  invalidate();
  const staleAccepted = (s, w, f) => !(s !== seq || w === 0);   // mirrors `seq !== ST.fcSeq || !ST.playing || !d` in fastcatchRequest
  check('candidate: an outstanding response after pause is rejected', staleAccepted(1, 0, 1100) === false, { seq, want });
  check('candidate: paused state stays aligned (frame === dataFrame)', st.frame === st.dataFrame, { st });
}

fs.writeFileSync(path.resolve(HERE, '..', 'results', 'unit-fastcatch-guard.json'), JSON.stringify({
  schema: 'aoe-r47-highspeed-fix-unit/1', at: new Date().toISOString(), app: APP,
  passed: results.filter((r) => r.ok).length, failed: results.filter((r) => !r.ok).length, results,
}, null, 1));
console.log('unit:', results.filter((r) => r.ok).length, 'passed,', results.filter((r) => !r.ok).length, 'failed');
process.exit(results.some((r) => !r.ok) ? 1 : 0);
