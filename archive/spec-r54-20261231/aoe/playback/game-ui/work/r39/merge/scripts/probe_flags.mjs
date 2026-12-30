#!/usr/bin/env node
// R38-PROMOTE: interface-level rollback/switch verification on the promoted public through the
// live 54420 server (R38_LIVE_ORIGIN) or a private snapshot harness when unset.
// For each query: boot -> wait ready -> read the switch state -> capture a screenshot.
// Also selects an entity at frame 7413 to compare the default selection card with ?selcard2=0.
import fs from 'node:fs';
import path from 'node:path';
import { createHarness, makeReport, makeCheck, sleep, shaBuf } from './r30_lib.mjs';
const GATE = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const snap = path.resolve(GATE, '..', '..', '..', 'public');
const report = makeReport('aoe-r38-promote-flags/1', snap);
const check = makeCheck(report);
const H = createHarness(report, { snap, minFree: Number(process.env.R38_MIN_FREE || 150), liveOrigin: process.env.R38_LIVE_ORIGIN || null });
const specs = JSON.parse(fs.readFileSync(path.join(GATE, 'scripts', 'specs18.json'), 'utf8'));
const spec02 = specs.find((s) => s.name === 'hd-02');   // frame 1463, paused reference look
const spec18 = specs.find((s) => s.name === 'hd-18');   // frame 7413, selected entity 3740
const EXPR = `(() => {
  const api = window.__GAME_UI__.api; const st = api.getState(); const S = window.__GAME_UI__.state;
  const rt = document.querySelector('#record-table'); const row = document.querySelector('#record-rows .rt-row');
  const sp = document.querySelector('#score-panel'); const sb = document.querySelector('#sel-bg');
  const ev = window.__R37_SFX_EVENTS__;
  return { search: location.search, ready: st.ready, frame: st.frame, playing: st.playing,
    r38Exact: S.r38Exact === true, scorelist: window.__SCORELIST__ === true, scorePanelHidden: sp ? sp.hidden : null,
    selcard2: api.getCtlSelectionState().selcard2, selState: api.getCtlSelectionState().state,
    fog: api.getFogState(), notifsfx: ev ? { enabled: ev.enabled, reason: ev.disableReason() } : null,
    recordRowTop: row ? row.style.top : null, recordHidden: rt ? rt.hidden : null,
    layers: S.layers ? { player: S.layers.player, shadow: S.layers.shadow } : null,
    errors: st.errors || null };
})()`;
const log = (m) => console.log('[' + new Date().toISOString().slice(11, 19) + '] ' + m);

async function probe(q, label, { frame = spec02.frame, sel = null } = {}) {
  const before = { ce: report.consoleErrors.length, ex: report.exceptions.length, le: report.logErrors.length, he: report.httpErrors.length, nf: (report.network.failures || []).filter((f) => !f.canceled).length };
  await H.goto(H.origin + '/' + q, label);
  await H.api('setSpeed', 1); await sleep(120);
  await H.api('seekFrame', frame);
  await H.waitFor(async () => { const s = await H.api('getState'); return s.playing === false && s.frame === frame && s.dataFrame === frame && s.rows > 0; }, 90000, label + ' seek');
  await H.api('setManualCamera', spec02.u, spec02.v, spec02.s); await sleep(900);
  if (sel != null) { await H.api('setSelectedId', sel); await sleep(500); }
  const info = await H.ev(EXPR);
  const shotFile = 'flags/' + label + '.png';
  const f = await H.shot(shotFile);
  const shotSha = shaBuf(fs.readFileSync(f));
  const after = { ce: report.consoleErrors.length, ex: report.exceptions.length, le: report.logErrors.length, he: report.httpErrors.length, nf: (report.network.failures || []).filter((f) => !f.canceled).length };
  const err = { consoleErrors: after.ce - before.ce, exceptions: after.ex - before.ex, logErrors: after.le - before.le, httpErrors: after.he - before.he, nonCanceledNetworkFailures: after.nf - before.nf };
  const rec = { query: q, label, frame, sel, info, shot: shotFile, shotSha256: shotSha, errors: err };
  log(label + ' ' + JSON.stringify({ q, r38Exact: info.r38Exact, scorelist: info.scorelist, scorePanelHidden: info.scorePanelHidden, selcard2: info.selcard2, fog: info.fog && { engine: info.fog.engine, mode: info.fog.mode }, notifsfx: info.notifsfx, rowTop: info.recordRowTop, err }));
  return rec;
}
async function main() {
  await H.start();
  const rows = [];
  rows.push(await probe('', 'd-default'));
  rows.push(await probe('?r38=1', 'd-r38-1'));
  rows.push(await probe('?r38=1&layers=off', 'd-r38-1-layers-off'));
  rows.push(await probe('?scorelist=0', 'd-scorelist-0'));
  rows.push(await probe('?notifsfx=0', 'd-notifsfx-0'));
  rows.push(await probe('?fog=engine', 'd-fog-engine'));
  rows.push(await probe('?rtfit=1', 'd-rtfit-1'));
  rows.push(await probe('', 'sel-default', { frame: spec18.frame, sel: 3740 }));
  rows.push(await probe('?selcard2=0', 'sel-selcard2-0', { frame: spec18.frame, sel: 3740 }));
  report.measurements.rows = rows;
  const by = Object.fromEntries(rows.map((r) => [r.label, r]));
  check('default: r38Exact OFF (old approximate sprite layers), scorelist on, score panel visible, selcard2 on, fog engine off, notifsfx on',
    by['d-default'].info.r38Exact === false && by['d-default'].info.layers && by['d-default'].info.layers.player === true && by['d-default'].info.layers.shadow === true && by['d-default'].info.scorelist === true && by['d-default'].info.scorePanelHidden === false &&
    by['d-default'].info.selcard2 === true && by['d-default'].info.fog.engine === false && by['d-default'].info.fog.mode === null &&
    by['d-default'].info.notifsfx && by['d-default'].info.notifsfx.enabled === true, JSON.stringify(by['d-default'].info).slice(0, 900));
  check('?r38=1: r38Exact ON (full-res exact sprite path, opt-in trial switch), ready, frame reached, no errors', by['d-r38-1'].info.r38Exact === true && by['d-r38-1'].info.ready === true && by['d-r38-1'].info.frame === spec02.frame && by['d-r38-1'].info.layers.player === true && by['d-r38-1'].info.layers.shadow === true && Object.values(by['d-r38-1'].errors).every((v) => v === 0), JSON.stringify({ r38Exact: by['d-r38-1'].info.r38Exact, layers: by['d-r38-1'].info.layers, errors: by['d-r38-1'].errors }));
  check('?r38=1&layers=off: ?layers=off still wins (player/shadow layers off), r38Exact flag on but no layer draws', by['d-r38-1-layers-off'].info.r38Exact === true && by['d-r38-1-layers-off'].info.layers && by['d-r38-1-layers-off'].info.layers.player === false && by['d-r38-1-layers-off'].info.layers.shadow === false && Object.values(by['d-r38-1-layers-off'].errors).every((v) => v === 0), JSON.stringify({ layers: by['d-r38-1-layers-off'].info.layers, errors: by['d-r38-1-layers-off'].errors }));
  check('?scorelist=0: scorelist off, score panel hidden', by['d-scorelist-0'].info.scorelist === false && by['d-scorelist-0'].info.scorePanelHidden === true, JSON.stringify({ scorelist: by['d-scorelist-0'].info.scorelist, hidden: by['d-scorelist-0'].info.scorePanelHidden }));
  check('?notifsfx=0: events audio module present but disabled with reason', by['d-notifsfx-0'].info.notifsfx && by['d-notifsfx-0'].info.notifsfx.enabled === false && /notifsfx/.test(String(by['d-notifsfx-0'].info.notifsfx.reason)), JSON.stringify(by['d-notifsfx-0'].info.notifsfx));
  check('?fog=engine: fog engine enabled/mode=engine (default off)', by['d-fog-engine'].info.fog.engine === true && by['d-fog-engine'].info.fog.mode === 'engine' && by['d-default'].info.fog.engine === false, JSON.stringify({ on: by['d-fog-engine'].info.fog && { engine: by['d-fog-engine'].info.fog.engine, mode: by['d-fog-engine'].info.fog.mode, live: by['d-fog-engine'].info.fog.live }, off: by['d-default'].info.fog && { engine: by['d-default'].info.fog.engine, mode: by['d-default'].info.fog.mode } }));
  check('?rtfit=1: reference-fitted record geometry applied (row top 58.2 vs default 58.0)', parseFloat(by['d-rtfit-1'].info.recordRowTop) === 58.2 && parseFloat(by['d-default'].info.recordRowTop) === 58, JSON.stringify({ rtfit: by['d-rtfit-1'].info.recordRowTop, def: by['d-default'].info.recordRowTop }));
  check('?selcard2=0: selection-card flag off, owner/stance data still present for selected entity 3740', by['sel-selcard2-0'].info.selcard2 === false && by['sel-default'].info.selcard2 === true && by['sel-default'].info.selState && /葡萄牙/.test(String(by['sel-default'].info.selState.owner)) && by['sel-default'].info.selState.stance === '敌对', JSON.stringify({ def: by['sel-default'].info.selState, off: { selcard2: by['sel-selcard2-0'].info.selcard2 } }).slice(0, 800));
  check('all probes: 0 console errors / exceptions / log errors / HTTP errors / non-canceled network failures', rows.every((r) => Object.values(r.errors).every((v) => v === 0)), JSON.stringify(rows.map((r) => ({ l: r.label, e: r.errors }))));
  report.ok = report.checks.every((c) => c.ok === true);
  fs.mkdirSync(path.join(GATE, 'results'), { recursive: true });
  fs.writeFileSync(path.join(GATE, 'results', 'r38-promote-flags.json'), JSON.stringify(report, null, 2));
  console.log('RESULT ok=', report.ok);
}
main().catch((e) => { console.error('FATAL', e && e.stack || e); report.fatal = String(e && e.stack || e).slice(0, 2000); try { fs.writeFileSync(path.join(GATE, 'results', 'r38-promote-flags.json'), JSON.stringify(report, null, 2)); } catch (_) {} process.exitCode = 1; }).finally(async () => { try { await H.close(); } catch (_) {} });
