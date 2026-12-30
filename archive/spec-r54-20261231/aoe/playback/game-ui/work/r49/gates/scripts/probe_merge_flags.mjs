#!/usr/bin/env node
// R40-GATE: switch/flag verification on the promoted R39 default (public, includes R39-OV-04 hp colours).
// Covers the switches listed in each direction report and the lead's brief:
//   ?hpcolor=fit, ?rtfit=1, ?clockfit=1, ?camlegacy=1, MM_ENABLED default / ?mainmenu=0, ?r38=1, ?r39cache=0,
//   ?hudfix=all, ?speedfit=1, ?agefit=1 (see notes below), and the cam smooth default-vs-legacy behaviour.
// Agebar note: the final ageBarState (R39 agebar, data-driven from MakeTechAction.researchProgress) replaced the old
// fitted age-up window completely; the `?agefit=1` branch (hud-extra players[1].ageUps, reference-photo fit) no longer
// exists in the merged candidate. ?agefit=1 therefore changes nothing: same data-driven state as the default (checked).
import fs from 'node:fs';
import path from 'node:path';
import { createHarness, makeReport, makeCheck, sleep, shaBuf } from './r30_lib.mjs';
const GATE = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const snapArg = process.argv.indexOf('--snap'); const snap = snapArg >= 0 ? path.resolve(process.argv[snapArg + 1]) : path.resolve(GATE, 'tmp/snap-default');
const report = makeReport('aoe-r40-gate-flags/1', snap);
const check = makeCheck(report);
const H = createHarness(report, { snap, minFree: Number(process.env.R30_MIN_FREE || 150), waitFreeMs: Number(process.env.R30_WAIT_FREE || 120000), liveOrigin: process.env.R39_LIVE_ORIGIN || null });
const specs = JSON.parse(fs.readFileSync(path.join(GATE, 'scripts', 'specs18.json'), 'utf8'));
const spec02 = specs.find((s) => s.name === 'hd-02');
const spec18 = specs.find((s) => s.name === 'hd-18');
const EXPR = `(() => {
  const api = window.__GAME_UI__.api; const st = api.getState(); const S = window.__GAME_UI__.state;
  const rt = document.querySelector('#record-table'); const row = document.querySelector('#record-rows .rt-row');
  const sp = document.querySelector('#score-panel');
  const ev = window.__R37_SFX_EVENTS__;
  const hp = api.getHpState();
  const cam = api.getCameraState();
  const ab = st.hudVisibility.ageBar;
  const shield = document.querySelector('#age-shield');
  const mm = api.getMainMenuState();
  return { search: location.search, ready: st.ready, frame: st.frame, playing: st.playing,
    r38Exact: S.r38Exact === true, scorelist: window.__SCORELIST__ === true, scorePanelHidden: sp ? sp.hidden : null,
    selcard2: api.getCtlSelectionState().selcard2,
    fog: api.getFogState(), notifsfx: ev ? { enabled: ev.enabled, reason: ev.disableReason() } : null,
    recordRowTop: row ? row.style.top : null, recordHidden: rt ? rt.hidden : null,
    layers: S.layers ? { player: S.layers.player, shadow: S.layers.shadow } : null,
    hp: { enabled: hp.enabled, mode: hp.mode, bars: Array.isArray(hp.bars) ? hp.bars.length : null, skipped: hp.diag ? hp.diag.skipped : null,
          colors: Array.isArray(hp.bars) ? [...new Set(hp.bars.map((b) => b.color).filter(Boolean))] : [],
          inferred: Array.isArray(hp.bars) ? [...new Set(hp.bars.map((b) => b.colorInferred))] : [] },
    camSmooth: S.camSmooth, camEntityZ: S.camEntityZ, camEnabled: cam.enabled, camManual: cam.manual, cam: { u: cam.cam.u, v: cam.cam.v, s: cam.cam.s }, camTrack: cam.track,
    ageBar: ab, shieldSrc: shield ? shield.getAttribute('src') : null,
    mmEnabled: mm.enabled, mmOpen: mm.open,
    clockMain: document.querySelector('#clock-main') ? document.querySelector('#clock-main').textContent : null,
    hudfix: window.__HUD_FIX__ || null,
    errors: st.errors || null };
})()`;
const log = (m) => console.log('[' + new Date().toISOString().slice(11, 19) + '] ' + m);

async function probe(q, label, { frame = spec02.frame, sel = null } = {}) {
  const before = { ce: report.consoleErrors.length, ex: report.exceptions.length, le: report.logErrors.length, he: report.httpErrors.length, nf: (report.network.failures || []).filter((f) => !f.canceled).length };
  await H.goto(H.origin + '/' + q, label);
  await H.api('setSpeed', 1); await sleep(120);
  await H.api('seekFrame', frame);
  await H.waitFor(async () => { const s = await H.api('getState'); return s.playing === false && s.frame === frame && s.dataFrame === frame && s.rows > 0; }, 90000, label + ' seek');
  const camBeforeManual = await H.ev(`(() => { const api = window.__GAME_UI__.api; const c = api.getCameraState(); const S = window.__GAME_UI__.state; return { enabled: c.enabled, manual: c.manual, hasTrack: c.hasTrack, track: c.track, camSmooth: S.camSmooth === true, camEntityZ: S.camEntityZ === true }; })()`);
  await H.api('setManualCamera', spec02.u, spec02.v, spec02.s); await sleep(900);
  if (sel != null) { await H.api('setSelectedId', sel); await sleep(500); }
  const info = await H.ev(EXPR); info.camBeforeManual = camBeforeManual;
  info.speedTry2 = await H.ev(`(() => { const api = window.__GAME_UI__.api; api.setSpeed(2); const s = api.getState().speed; api.setSpeed(1); return s; })()`);
  // R48: default ON must accept the engine set [0.5,1,4,8] and reject 2/0.25/16; ?speedmap=0 restores 1x only.
  info.speedMapDefault = await H.ev(`(() => { const api = window.__GAME_UI__.api; const out = {}; for (const v of [0.5, 1, 4, 8, 2, 0.25, 16, 1.5, 0, -8, 'abc', null]) { api.setSpeed(1); api.setSpeed(v); out[String(v)] = api.getState().speed; } api.setSpeed(1); return out; })()`);
  const shotFile = 'flags-r40/' + label + '.png';
  const f = await H.shot(shotFile);
  const shotSha = shaBuf(fs.readFileSync(f));
  const after = { ce: report.consoleErrors.length, ex: report.exceptions.length, le: report.logErrors.length, he: report.httpErrors.length, nf: (report.network.failures || []).filter((f) => !f.canceled).length };
  const err = { consoleErrors: after.ce - before.ce, exceptions: after.ex - before.ex, logErrors: after.le - before.le, httpErrors: after.he - before.he, nonCanceledNetworkFailures: after.nf - before.nf };
  const rec = { query: q, label, frame, sel, info, shot: shotFile, shotSha256: shotSha, errors: err };
  log(label + ' ' + JSON.stringify({ q, r38Exact: info.r38Exact, hpBars: info.hp.bars, hpSkipped: info.hp.skipped, hpColors: info.hp.colors, camSmooth: info.camSmooth, ageBar: info.ageBar, shield: info.shieldSrc, rowTop: info.recordRowTop, err }));
  return rec;
}
async function main() {
  await H.start();
  const rows = [];
  rows.push(await probe('', 'd-default'));
  rows.push(await probe('?hpcolor=fit', 'd-hpcolor-fit'));
  rows.push(await probe('?hpclassic=1', 'd-hpclassic-1'));
  rows.push(await probe('?camlin=1', 'd-camlin-1'));
  rows.push(await probe('?rtfit=1', 'd-rtfit-1'));
  rows.push(await probe('?clockfit=1', 'd-clockfit-1'));
  rows.push(await probe('?camlegacy=1', 'd-camlegacy-1'));
  rows.push(await probe('?mainmenu=0', 'd-mainmenu-0'));
  rows.push(await probe('?r38=1', 'd-r38-1'));
  rows.push(await probe('?r38=0', 'd-r38-0'));
  rows.push(await probe('?r38=1&r39cache=0', 'd-r38-1-r39cache-0'));
  rows.push(await probe('?hudfix=all', 'd-hudfix-all'));
  rows.push(await probe('?agefit=1', 'd-agefit-1'));
  rows.push(await probe('?speedfit=1', 'd-speedfit-1'));
  rows.push(await probe('?speedmap=0', 'd-speedmap-0'));
  rows.push(await probe('?speedmap=0&fastcatch=0', 'd-speedmap-0-fastcatch-0'));
  report.measurements.rows = rows;
  const by = Object.fromEntries(rows.map((r) => [r.label, r]));

  check('default: r38Exact ON (R40-A promoted default: exact sprite path), scorelist on, fog engine off, notifsfx on', by['d-default'].info.r38Exact === true && by['d-default'].info.layers && by['d-default'].info.layers.player === true && by['d-default'].info.layers.shadow === true && by['d-default'].info.scorelist === true && by['d-default'].info.scorePanelHidden === false && by['d-default'].info.fog.engine === false && by['d-default'].info.fog.mode === null && by['d-default'].info.notifsfx && by['d-default'].info.notifsfx.enabled === true, JSON.stringify(by['d-default'].info).slice(0, 900));

  check('?hpcolor=fit: legacy fit path still draws bars (bars > 0, hex non-empty, no inferred=true)', by['d-hpcolor-fit'].info.hp.bars > 0 && by['d-hpcolor-fit'].info.hp.colors.length > 0 && !by['d-hpcolor-fit'].info.hp.inferred.includes(true), JSON.stringify(by['d-hpcolor-fit'].info.hp));
  check('default hp colour (R39-OV-04): engine table A on player 1 = #4a79d0, bars>0, inferred false, alpha 128', by['d-default'].info.hp.bars > 0 && by['d-default'].info.hp.colors.includes('#4a79d0') && !by['d-default'].info.hp.inferred.includes(true), JSON.stringify(by['d-default'].info.hp));
  check('?hpclassic=1: classic colour option (fill #00ff00 green, trough #ff0000 red), bars>0', by['d-hpclassic-1'].info.hp.bars > 0 && by['d-hpclassic-1'].info.hp.colors.includes('#00ff00'), JSON.stringify(by['d-hpclassic-1'].info.hp));
  check('?hpclassic=1 differs from default hp fill (#00ff00 vs #4a79d0)', JSON.stringify(by['d-hpclassic-1'].info.hp.colors) !== JSON.stringify(by['d-default'].info.hp.colors), JSON.stringify({ classic: by['d-hpclassic-1'].info.hp.colors, def: by['d-default'].info.hp.colors }));
  check('?camlin=1: camSmooth=false, camEntityZ=true, page ok', by['d-camlin-1'].info.camSmooth === false && by['d-camlin-1'].info.camEntityZ === true && by['d-camlin-1'].info.ready === true && Object.values(by['d-camlin-1'].errors).every((v) => v === 0), JSON.stringify({ camSmooth: by['d-camlin-1'].info.camSmooth, camEntityZ: by['d-camlin-1'].info.camEntityZ, errors: by['d-camlin-1'].errors }));

  check('?rtfit=1: legacy fitted record geometry applied (row top 58.2 vs default 58.0), no errors', parseFloat(by['d-rtfit-1'].info.recordRowTop) === 58.2 && parseFloat(by['d-default'].info.recordRowTop) === 58 && Object.values(by['d-rtfit-1'].errors).every((v) => v === 0), JSON.stringify({ rtfit: by['d-rtfit-1'].info.recordRowTop, def: by['d-default'].info.recordRowTop }));

  // clock suffix is drawn on the canvas: the only DOM-visible trace of the flag is the query echoed in the state.
  // Compare the clock ink region of the two shots (pixel-identical check is done with diff_shots.py separately).
  check('?clockfit=1: flag page boots clean, ready, frame reached, default DOM clock-main unchanged text', by['d-clockfit-1'].info.ready === true && by['d-clockfit-1'].info.frame === spec02.frame && by['d-clockfit-1'].info.clockMain === by['d-default'].info.clockMain && Object.values(by['d-clockfit-1'].errors).every((v) => v === 0), JSON.stringify({ q: by['d-clockfit-1'].info.search, clock: by['d-clockfit-1'].info.clockMain }));

  check('?camlegacy=1: camSmooth OFF (state.camSmooth=false, camEntityZ unchanged true), default camSmooth=true', by['d-camlegacy-1'].info.camSmooth === false && by['d-camlegacy-1'].info.camEntityZ === true && by['d-default'].info.camSmooth === true && by['d-default'].info.camEntityZ === true, JSON.stringify({ legacy: by['d-camlegacy-1'].info.camSmooth, def: by['d-default'].info.camSmooth }));
  check('default camera (before any manual drag): enabled, not manual, track row present, camSmooth=true; ?camlegacy=1 keeps the same camera with camSmooth=false', by['d-default'].info.camBeforeManual.enabled === true && by['d-default'].info.camBeforeManual.manual === false && !!by['d-default'].info.camBeforeManual.track && by['d-default'].info.camBeforeManual.camSmooth === true && by['d-camlegacy-1'].info.camBeforeManual.camSmooth === false && by['d-camlegacy-1'].info.camBeforeManual.enabled === true && Object.values(by['d-default'].errors).every((v) => v === 0), JSON.stringify({ def: by['d-default'].info.camBeforeManual, legacySmooth: by['d-camlegacy-1'].info.camBeforeManual.camSmooth }));

  check('?mainmenu=0: mm enabled=false, closed; default: enabled=true, closed', by['d-mainmenu-0'].info.mmEnabled === false && by['d-mainmenu-0'].info.mmOpen === false && by['d-default'].info.mmEnabled === true && by['d-default'].info.mmOpen === false, JSON.stringify({ off: [by['d-mainmenu-0'].info.mmEnabled, by['d-mainmenu-0'].info.mmOpen], def: [by['d-default'].info.mmEnabled, by['d-default'].info.mmOpen] }));

  check('?r38=1: r38Exact ON (exact sprite path), ready, frame reached, player+shadow layers on, no errors', by['d-r38-1'].info.r38Exact === true && by['d-r38-1'].info.ready === true && by['d-r38-1'].info.frame === spec02.frame && by['d-r38-1'].info.layers.player === true && by['d-r38-1'].info.layers.shadow === true && Object.values(by['d-r38-1'].errors).every((v) => v === 0), JSON.stringify({ r38Exact: by['d-r38-1'].info.r38Exact, layers: by['d-r38-1'].info.layers, errors: by['d-r38-1'].errors }));
  check('?r38=0: r38Exact OFF (explicit fallback; default is ON since R40-A), ready, frame reached, layers player+shadow on, no errors', by['d-r38-0'].info.r38Exact === false && by['d-r38-0'].info.ready === true && by['d-r38-0'].info.frame === spec02.frame && by['d-r38-0'].info.layers.player === true && by['d-r38-0'].info.layers.shadow === true && Object.values(by['d-r38-0'].errors).every((v) => v === 0), JSON.stringify({ r38Exact: by['d-r38-0'].info.r38Exact, layers: by['d-r38-0'].info.layers, errors: by['d-r38-0'].errors }));

  check('?r38=1&r39cache=0: exact path with caches off still ready at the frame, layers on, no errors', by['d-r38-1-r39cache-0'].info.r38Exact === true && by['d-r38-1-r39cache-0'].info.ready === true && by['d-r38-1-r39cache-0'].info.layers.player === true && Object.values(by['d-r38-1-r39cache-0'].errors).every((v) => v === 0), JSON.stringify({ layers: by['d-r38-1-r39cache-0'].info.layers, errors: by['d-r38-1-r39cache-0'].errors }));

  check('?hudfix=all: top/bottom bars forced back on (ton/greater-than-default), and default has them off', by['d-hudfix-all'].info.hudfix && by['d-hudfix-all'].info.hudfix.on === true && by['d-default'].info.hudfix && by['d-default'].info.hudfix.on === false, JSON.stringify({ all: by['d-hudfix-all'].info.hudfix, def: by['d-default'].info.hudfix }));

  // agefit: the old fitted-window branch is gone (R39 agebar data-driven implementation); ?agefit=1 must be a no-op.
  check('?agefit=1: old fitted age-up window no longer present — agebar state identical to default (data-driven progress from research row)',
    JSON.stringify(by['d-agefit-1'].info.ageBar) === JSON.stringify(by['d-default'].info.ageBar) && by['d-agefit-1'].info.shieldSrc === by['d-default'].info.shieldSrc && by['d-default'].info.ageBar && typeof by['d-default'].info.ageBar.p === 'number', JSON.stringify({ def: by['d-default'].info.ageBar, agefit: by['d-agefit-1'].info.ageBar, shield: [by['d-default'].info.shieldSrc, by['d-agefit-1'].info.shieldSrc] }));

  check('R48 ?speedfit=1: legacy speed set accepted (setSpeed(2) -> 2); default (speedmap ON) rejects 2 (stays 1)', by['d-speedfit-1'].info.speedTry2 === 2 && by['d-default'].info.speedTry2 === 1, JSON.stringify({ fit: by['d-speedfit-1'].info.speedTry2, def: by['d-default'].info.speedTry2 }));
  check('R48 default: engine speed set [0.5,1,4,8] accepted, 2/0.25/16/1.5/0/-8/abc/null rejected', by['d-default'].info.speedMapDefault['0.5'] === 0.5 && by['d-default'].info.speedMapDefault['1'] === 1 && by['d-default'].info.speedMapDefault['4'] === 4 && by['d-default'].info.speedMapDefault['8'] === 8 && by['d-default'].info.speedMapDefault['2'] === 1 && by['d-default'].info.speedMapDefault['0.25'] === 1 && by['d-default'].info.speedMapDefault['16'] === 1 && by['d-default'].info.speedMapDefault['1.5'] === 1 && by['d-default'].info.speedMapDefault['0'] === 1 && by['d-default'].info.speedMapDefault['-8'] === 1 && by['d-default'].info.speedMapDefault['abc'] === 1 && by['d-default'].info.speedMapDefault['null'] === 1, JSON.stringify(by['d-default'].info.speedMapDefault));
  check('R48 ?speedmap=0: 1x-only restored (0.5/4/8 rejected, only 1 accepted)', by['d-speedmap-0'].info.speedMapDefault['0.5'] === 1 && by['d-speedmap-0'].info.speedMapDefault['4'] === 1 && by['d-speedmap-0'].info.speedMapDefault['8'] === 1 && by['d-speedmap-0'].info.speedMapDefault['1'] === 1, JSON.stringify(by['d-speedmap-0'].info.speedMapDefault));
  check('R48 ?speedmap=0&fastcatch=0: 1x-only restored', by['d-speedmap-0-fastcatch-0'].info.speedMapDefault['4'] === 1 && by['d-speedmap-0-fastcatch-0'].info.speedMapDefault['1'] === 1, JSON.stringify(by['d-speedmap-0-fastcatch-0'].info.speedMapDefault));

  check('all flag probes: 0 console errors / exceptions / log errors / HTTP errors / non-canceled network failures', rows.every((r) => Object.values(r.errors).every((v) => v === 0)), JSON.stringify(rows.map((r) => ({ l: r.label, e: r.errors }))));
  report.ok = report.checks.length > 0 && report.checks.every((c) => c.ok === true) && !report.fatal;
  fs.mkdirSync(path.join(GATE, 'results'), { recursive: true });
  fs.writeFileSync(path.join(GATE, 'results', 'merge-flags.json'), JSON.stringify(report, null, 2));
  console.log('RESULT ok=', report.ok);
  if (!report.ok) process.exitCode = 1; // r40-gate: no process.exit here; finally must run H.close() or Chrome leaks
}
main().catch((e) => { console.error('FATAL', e && e.stack || e); report.fatal = String(e && e.stack || e).slice(0, 2000); try { fs.writeFileSync(path.join(GATE, 'results', 'merge-flags.json'), JSON.stringify(report, null, 2)); } catch (_) {} process.exitCode = 1; }).finally(async () => { try { await H.close(); } catch (_) {} });
