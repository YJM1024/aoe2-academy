#!/usr/bin/env node
// r50-hpwin-merge behaviour probe: default ON (no query) and fallback ?hpwin=legacy / ?hpwin=off on the candidate
// snapshot; for each variant seek to a frame whose rebuild window differs from the legacy cumulative map, read
// api.getHpState() (bars actually specified + skipped), capture a screenshot, and diff default vs fallback.
// Also loads the unpatched baseline snapshot (public 0710984e) at frame 0 (no active damage window) and compares
// screenshots byte-for-byte with the candidate default at the same frame.
// Usage: node probe_hpwin.mjs   (requires work/r50/.chrome-lock held by caller)
import fs from 'node:fs';
import path from 'node:path';
import { createHarness, makeReport, makeCheck, sleep, shaBuf } from './r30_lib.mjs';

const GATE = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const candSnap = path.join(GATE, 'cand/snapshot');
const baseSnap = path.join(GATE, 'cand/base-snapshot');
const report = makeReport('aoe-r50-hpwin-merge-probe/1', candSnap);
const check = makeCheck(report);
report.variants = {};
const sleepMs = sleep;

async function runVariant(label, snap, query, frames) {
  const r = makeReport('aoe-r50-hpwin-merge-probe-variant/1', snap);
  const H = createHarness(r, { snap, minFree: Number(process.env.R30_MIN_FREE || 300), waitFreeMs: 120000 });
  const ck = makeCheck(r);
  const out = { label, query, snap, frames: [], networkDropsFetch: 0, networkHttp: [] };
  try {
    await H.start();
    await H.goto(H.origin + '/' + query, label);
    await H.api('setSpeed', 1);
    for (const f of frames) {
      const before = { ex: r.exceptions.length, ce: r.consoleErrors.length, le: r.logErrors.length, he: r.httpErrors.length };
      await H.api('seekFrame', f);
      await H.waitFor(async () => { const s = await H.api('getState'); return s.playing === false && s.frame === f && s.dataFrame === f && s.rows > 0; }, 90000, label + ' seek ' + f);
      await H.api('waitAssets', 8000).catch(() => {});
      await sleep(700);
      const info = await H.ev(`(() => { const api = window.__GAME_UI__.api; const st = api.getState(); const hp = api.getHpState();
        return { frame: st.frame, dataFrame: st.dataFrame, playing: st.playing, timeMs: st.timeMs, rows: st.rows,
          hp: { enabled: hp.enabled, mode: hp.mode, bars: (hp.bars || []).length, ids: (hp.bars || []).map(b => ({ id: b.id, x: b.x, y: b.y, w: b.w, h: b.h, color: b.color, ratio: b.ratio })), skipped: hp.diag ? hp.diag.skipped : null, windowMs: hp.diag ? hp.diag.windowMs : null, worldMs: hp.diag ? hp.diag.worldMs : null },
          errors: st.errors || null }; })()`);
      const shotFile = `${label}-f${f}.png`;
      const sf = await H.shot(shotFile);
      const after = { ex: r.exceptions.length, ce: r.consoleErrors.length, le: r.logErrors.length, he: r.httpErrors.length };
      out.frames.push({ frame: f, info, shot: path.relative(GATE, sf), sha256: shaBuf(fs.readFileSync(sf)), errorsDelta: { exceptions: after.ex - before.ex, consoleErrors: after.ce - before.ce, logErrors: after.le - before.le, httpErrors: after.he - before.he } });
    }
    out.requests = (r.network.responses || []).filter((x) => /hp-window-drops/.test(x.url)).map((x) => ({ url: x.url, status: x.status }));
    out.errors = { exceptions: r.exceptions.length, consoleErrors: r.consoleErrors.length, logErrors: r.logErrors.length, httpErrors: r.httpErrors.length, networkFailures: (r.network.failures || []).filter((f) => !f.canceled).length };
    out.preflight = r.preflight;
  } catch (e) { out.fatal = String(e && e.stack || e).slice(0, 2000); r.fatal = out.fatal; }
  finally { try { await H.close(); } catch (_) {} }
  try { fs.mkdirSync(path.join(GATE, 'results', 'probe'), { recursive: true }); fs.writeFileSync(path.join(GATE, 'results', 'probe', `variant-${label}.json`), JSON.stringify(r, null, 2)); } catch (_) {}
  return out;
}

async function main() {
  const frames = [0, 126, 4749, 6495, 9402];
  const results = {};
  // candidate default ON
  results.default = await runVariant('cand-default', candSnap, '', frames);
  // candidate fallback legacy
  results.legacy = await runVariant('cand-legacy', candSnap, '?hpwin=legacy', frames);
  // candidate fallback off
  results.off = await runVariant('cand-off', candSnap, '?hpwin=off', frames);
  // unpatched current default (public 0710984e) for the frame-0 screenshot equality
  results.base0 = await runVariant('base-default', baseSnap, '', [0]);

  // checks
  const byFrame = (v) => Object.fromEntries(v.frames.map((x) => [x.frame, x]));
  const def = byFrame(results.default), leg = byFrame(results.legacy), off = byFrame(results.off);
  check('default (no query): page loads, all target frames reachable, 0 exceptions/console errors/http errors/failed requests',
    results.default.frames.length === frames.length && Object.values(results.default.errors).every((v) => v === 0),
    JSON.stringify(results.default.errors));
  check('default: hp-window-drops.json fetched with 200 (rebuild table loaded)', results.default.requests.some((r) => r.status === 200), JSON.stringify(results.default.requests));
  check('fallback ?hpwin=legacy: no hp-window-drops.json request; 0 errors', results.legacy.requests.length === 0 && Object.values(results.legacy.errors).every((v) => v === 0), JSON.stringify({ req: results.legacy.requests, err: results.legacy.errors }));
  check('fallback ?hpwin=off: no hp-window-drops.json request; 0 errors', results.off.requests.length === 0 && Object.values(results.off.errors).every((v) => v === 0), JSON.stringify({ req: results.off.requests, err: results.off.errors }));
  for (const f of [4749, 6495, 9402]) {
    check(`frame ${f}: default draws >=1 hp bar`, def[f] && def[f].info.hp.bars >= 1, JSON.stringify({ bars: def[f] && def[f].info.hp.bars }));
  }
  check('frames 0 / 126 (no drawable active damage window): default draws 0 bars and matches legacy + unpatched baseline', [0, 126].every((f) => def[f] && def[f].info.hp.bars === 0 && def[f].sha256 === leg[f].sha256), JSON.stringify([0, 126].map((f) => ({ f, def: def[f].info.hp.bars, leg: leg[f].info.hp.bars, same: def[f].sha256 === leg[f].sha256 }))));
  check('frames 4749/6495/9402: default and fallback bar sets differ (window rebuild actually changes drawn bars)', [4749, 6495, 9402].every((f) => JSON.stringify(def[f].info.hp.ids) !== JSON.stringify(leg[f].info.hp.ids)), JSON.stringify(frames.map((f) => ({ f, def: def[f].info.hp.bars, leg: leg[f].info.hp.bars, off: off[f].info.hp.bars }))));
  check('legacy and off produce identical screenshot hashes at all frames', frames.every((f) => leg[f].sha256 === off[f].sha256), JSON.stringify(frames.map((f) => ({ f, leg: leg[f].sha256.slice(0, 10), off: off[f].sha256.slice(0, 10) }))));
  check('default vs legacy screenshots differ at 4749/6495/9402 (rebuild changes pixels)', [4749, 6495, 9402].every((f) => def[f].sha256 !== leg[f].sha256), JSON.stringify(frames.map((f) => ({ f, def: def[f].sha256.slice(0, 10), leg: leg[f].sha256.slice(0, 10) }))));
  // frame 0: no active damage window per window-stats -> candidate default == unpatched default byte-identical
  const b0 = results.base0.frames[0], c0 = def[0];
  check('frame 0 (no active damage window): candidate default screenshot byte-identical to unpatched public 0710984e', b0 && c0 && b0.sha256 === c0.sha256, JSON.stringify({ base0: b0 && b0.sha256, cand0: c0 && c0.sha256, baseBars: b0 && b0.info.hp.bars, candBars: c0 && c0.info.hp.bars }));
  report.variants = results;
  report.ok = report.checks.length > 0 && report.checks.every((c) => c.ok === true) && !report.fatal;
  fs.mkdirSync(path.join(GATE, 'results', 'probe'), { recursive: true });
  fs.writeFileSync(path.join(GATE, 'results', 'probe', 'probe-hpwin.json'), JSON.stringify(report, null, 2));
  console.log('RESULT ok=', report.ok);
  if (!report.ok) process.exitCode = 1;
}
main().catch((e) => { console.error('FATAL', e && e.stack || e); try { fs.writeFileSync(path.join(GATE, 'results', 'probe', 'probe-hpwin.json'), JSON.stringify(report, null, 2)); } catch (_) {} process.exitCode = 1; });
