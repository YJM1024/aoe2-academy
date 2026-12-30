#!/usr/bin/env node
// r40_av_smoke.mjs — R40-AV candidate browser self-test (one headless Chrome via scripts/r30_lib.mjs).
// Checks the two implementation lines:
//   (A) interface ClickSound from the shipped widgetui table (SFX-03 / VOI-05..07): real mouse clicks on the replay
//       page's controls play exactly the manifest entry the widgetui field names; hover plays nothing; no-sound/dsd
//       default; the options screen (canvas) tab/footer clicks; and the manifest still resolves ?button_gfx.
//   (B) player volume options -> Wwise global parameters (MUS-16/18/19/20): the Audio page sliders (real mouse click on
//       the options canvas Audio tab) write option integers 0..100, call the volume setter immediately, and the
//       music/global RTPC values reach the music engine (global linear applied; music Exp1 interior now evaluated with
//       the original float32 formula + log dB scaling — r43-audio-exp1 adapts the old 'gain refused' expectations);
//       sound/voice/narrator recorded with graph:false; persistence; apply.
// Usage: R30_MIN_FREE=200 node scripts/r40_av_smoke.mjs --snap tmp/snap-cand
import fs from 'node:fs'; import path from 'node:path';
import { snapshotDir, labelFor, makeReport, makeCheck, makeNa, createHarness, finish, freeMB, sleep, GATE, sha } from './r30_lib.mjs';

const arg = (name, def) => { const i = process.argv.indexOf('--' + name); return i >= 0 ? process.argv[i + 1] : def; };
const snap = snapshotDir(arg('snap', path.join(GATE, 'tmp', 'snap-cand')));
const label = arg('out', process.env.R30_LABEL || 'r40-av-smoke-' + labelFor(snap));
const minFree = Number(process.env.R30_MIN_FREE || 200);
const report = makeReport('aoe-r40-av-smoke-r43/1', snap);
report.minFree = minFree;
const check = makeCheck(report); const na = makeNa(report);
const H = createHarness(report, { snap, minFree });

const state = () => H.api('getState');
const vol = () => H.ev(`window.AudioVolume ? window.AudioVolume.state() : null`);
const voiceLog = () => H.ev(`(() => { const v = window.__VOICE__; return v && v.audio ? { log: v.audio.log.slice(-40), inflight: [...v.audio.inflight.entries()], hasCtx: !!v.audio.ctx, ctxState: v.audio.ctx ? v.audio.ctx.state : null } : null; })()`);
const clearVoiceLog = () => H.ev(`(() => { const v = window.__VOICE__; if (v && v.audio) v.audio.log.length = 0; return true; })()`);

async function clickSel(sel) {
  const r = await H.ev(`(() => { const el = document.querySelector(${JSON.stringify(sel)}); if (!el) return null; const r = el.getBoundingClientRect(); return { x: r.x, y: r.y, w: r.width, h: r.height, vis: !!(el.offsetParent || r.width > 0) }; })()`);
  if (!r) throw new Error('missing ' + sel);
  await H.mouseClick(r.x + r.w / 2, r.y + r.h / 2);
  await sleep(120);
  return r;
}
const lastKey = async (ref) => { const v = await voiceLog(); const hit = (v.log || []).filter((l) => l.ref === ref || l.key === ref); return { count: hit.length, last: hit[hit.length - 1] || null, all: v.log || [] }; };

async function main() {
  try { await H.start(); } catch (e) {
    if (e.code === 'MEM_GATE') { report.preflight.refused = true; report.preflight.reason = e.message; console.log('REFUSED ' + e.message); na('harness launch', 'free memory below gate', e.message); finish(report, label, check); try { await H.close(); } catch (_) {} process.exit(2); }
    throw e;
  }
  const boot = await H.goto(H.origin + '/', 'default-load');
  report.measurements = { boot: { fontWaitMs: boot.fontWaitMs } };
  const s0 = await state();
  check('default load ready, native preset, frame 0, frameCount 9487', s0.ready && s0.preset === 'native' && s0.frame === 0 && s0.frameCount === 9487, JSON.stringify({ ready: s0.ready, preset: s0.preset, frame: s0.frame, fc: s0.frameCount }));
  const av0 = await H.ev(`({ has: !!window.AudioVolume, hasVoice: !!window.__VOICE__, hasMusic: !!window.__R33_MUSIC__, table: window.AUDIO_UI_SOUNDS ? { rows: window.AUDIO_UI_SOUNDS.clickSoundRows, mouse: window.AUDIO_UI_SOUNDS.mouseoverSoundFieldOccurrences } : null })`);
  report.measurements.globals = av0;
  check('modules installed: AudioVolume, __VOICE__, __R33_MUSIC__, widgetui table 284 rows/0 mouseover', av0.has && av0.hasVoice && av0.hasMusic && av0.table && av0.table.rows === 284 && av0.table.mouse === 0, JSON.stringify(av0));
  const v0 = await vol();
  report.measurements.volumeInitial = { options: v0.options, rtpc: v0.rtpc, gain: v0.gain };
  check('volume defaults: 4 options = 100 (proven 0 dB endpoint), five RTPC = 100', v0.options.music === 100 && v0.options.sound === 100 && v0.options.voice === 100 && v0.options.narrator === 100 && v0.rtpc.global === 100 && v0.rtpc.music === 100 && v0.rtpc.sound === 100 && v0.rtpc.voice === 100 && v0.rtpc.narrator === 100, JSON.stringify(v0.options));
  check('option ids 4/5/9/53 and slider names', v0.optionIds.music === 4 && v0.optionIds.sound === 5 && v0.optionIds.voice === 9 && v0.optionIds.narrator === 53 && v0.sliders.music === 'MusicVolume' && v0.sliders.narrator === 'NarratorVolumeSlider', JSON.stringify(v0.optionIds));

  // ---- A. widgetui ClickSound: real mouse on the replay page ----
  await clearVoiceLog();
  await clickSel('#btn-prev');    // PreviousChapter ?button_ui, but frame 0 prev may be no-op; the click still fires the capture listener
  let a = await lastKey('?button_ui');
  report.measurements.clickPrev = { ref: '?button_ui', count: a.count, last: a.last && { status: a.last.status, key: a.last.key, eventId: a.last.eventId, channel: a.last.channel } };
  check('REAL CLICK #btn-prev -> ?button_ui (widgetui commandpanel PreviousChapter) dispatch record', a.count >= 1 && a.all[0].ref === '?button_ui' && (a.all[0].status === 'playing' || a.all[0].status === 'decode-failed' || a.all[0].status === 'audio-unavailable' || a.all[0].status === 'play-failed'), JSON.stringify(a.all.slice(0, 3)));
  await clearVoiceLog();
  await clickSel('#btn-play'); await sleep(150); await clickSel('#btn-play'); await sleep(150);   // pause Pause ?button_ui (toggle)
  a = await lastKey('?button_ui');
  check('REAL CLICK #btn-play twice -> 2 × ?button_ui (Pause)', a.count === 2, JSON.stringify({ count: a.count, keys: a.all.map((x) => x.ref) }));
  await clearVoiceLog();
  await clickSel('#btn-statview'); await sleep(300); await clickSel('#btn-statview'); await sleep(200);   // opens stats / cycles
  a = await lastKey('?button_ui');
  let ost = await H.api('getStatsState');
  report.measurements.clickStatview = { count: a.count, statsOpen: ost && ost.open };
  check('REAL CLICK #btn-statview -> ?button_ui (ButtonSwitchStatView)', a.count >= 1 && a.all[0].ref === '?button_ui', JSON.stringify({ count: a.count, refs: a.all.map((x) => x.ref), stats: ost && ost.open }));
  if (ost && ost.open) {
    await clearVoiceLog();
    const dots = await H.ev(`(() => { const t = document.querySelector('.st-tab[data-tab="2"]'); if (!t) return null; const r = t.getBoundingClientRect(); return { x: r.x, y: r.y, w: r.width, h: r.height, tab: t.dataset.tab }; })()`);
    if (dots) { await H.mouseClick(dots.x + dots.w / 2, dots.y + dots.h / 2); await sleep(200); }
    a = await lastKey('?button_tab');
    report.measurements.clickStatsTab = { count: a.count, refs: a.all.map((x) => x.ref), tabAfter: (await H.api('getStatsState')).tab };
    check('REAL CLICK stats tab (data-tab=2) -> ?button_tab (screenachievements ButtonMilitaryTab)', a.count >= 1 && a.all[0].ref === '?button_tab' && a.all[0].key === 'button_tab', JSON.stringify({ count: a.count, refs: a.all.map((x) => x.ref) }));
    await clearVoiceLog();
    const fb = await H.ev(`(() => { const t = document.querySelector('.st-btn[data-st="back"]'); if (!t) return null; const r = t.getBoundingClientRect(); return { x: r.x, y: r.y, w: r.width, h: r.height }; })()`);
    if (fb) { await H.mouseClick(fb.x + fb.w / 2, fb.y + fb.h / 2); await sleep(200); }
    a = await lastKey('?button_select');
    report.measurements.clickStatsFooter = { count: a.count, refs: a.all.map((x) => x.ref) };
    check('REAL CLICK stats footer button -> ?button_select (widgetui ButtonMainMenu has no ClickSound -> default)', a.count >= 1 && a.all[0].ref === '?button_select', JSON.stringify({ count: a.count, refs: a.all.map((x) => x.ref) }));
    // close stats if still open
    const still = await H.api('getStatsState'); if (still && still.open) { await H.api('closeStats'); await sleep(150); }
  }

  // ---- B. Audio page sliders: real mouse on the options canvas Audio tab ----
  const opt = await H.api('openOptions', 2);   // tab index 2 = Audio
  await sleep(500);
  const geom = await H.ev(`(() => {
    const cv = document.getElementById('optcanvas'); const r = cv.getBoundingClientRect();
    const s = window.OptionsScreen.state();
    const W = window.OptionsScreen;
    // geometry is internal to options.js; derive slider track positions from the same build data through the debug hook of the candidate:
    return { rect: { x: r.x, y: r.y, w: r.width, h: r.height }, state: s, tab: s.tab, audio: W.audioState ? W.audioState() : null };
  })()`);
  report.measurements.optionsOpen = { tabName: geom.state.tabName, values: geom.state.values.Audio && Object.fromEntries(Object.entries(geom.state.values.Audio).filter(([k]) => /Volume/.test(k)).map(([k, v]) => [k, { num: v.num, text: v.text, frac: v.frac }])) };
  check('options Audio page opens: tabName=Audio, 4 volume sliders show 100%', geom.state.tabName === 'Audio' && geom.state.values.Audio && geom.state.values.Audio.MusicVolume.num === 100 && geom.state.values.Audio.SoundVolume.num === 100 && geom.state.values.Audio.NarratorVolumeSlider.num === 100 && geom.state.values.Audio.VoiceVolumeSlider.text === '100%', JSON.stringify(report.measurements.optionsOpen));
  // The Audio page layout (build() in options.js): left panel x=293.5-19=274.5 w=404; r33Stack top=206: heading 35, each slider 73;
  // slider track x0 = panel.x + 31, x1 = panel.x + panel.w - 19, y = t + 40 (per r33Stack: cy=t+18, ty=t+40)
  function trackXY(panelX, panelW, t) { const S = 1920 / 1920; return { x0: panelX + 31, x1: panelX + panelW - 19, y: t + 40 }; }
  const trMusic = trackXY(274.5, 404, 206 + 35);
  const trSound = trackXY(274.5, 404, 206 + 35 + 73);
  const r0 = geom.rect; const px = (x) => r0.x + x * r0.w / 1920, py = (y) => r0.y + y * r0.h / 1080;
  // click at 45% of the music track: internal 0.45 -> option 45 -> setter -> RTPC music 45 (Exp1 interior applied since r43)
  await H.mouseClick(px(trMusic.x0 + (trMusic.x1 - trMusic.x0) * 0.45), py(trMusic.y)); await sleep(250);
  let v1 = await vol(); let ost1 = await H.api('getOptionsState');
  report.measurements.musicClick = { options: v1.options, rtpc: v1.rtpc, gain: v1.gain, sliderText: ost1.values.Audio.MusicVolume.text, num: ost1.values.Audio.MusicVolume.num };
  const mOpt = v1.options.music;   // pixel-rounded click lands a hair below 45% (CDP canvas rounding): derive the exact check from the slider's own value
  check('REAL CLICK music slider ~45%: option integer = trunc(internal*100); RTPC music = internal*100 float (0..100); slider shows option%', mOpt >= 43 && mOpt <= 46 && Math.trunc(v1.rtpc.music) === mOpt && Math.abs(v1.fields.music - v1.rtpc.music) < 1e-9 && ost1.values.Audio.MusicVolume.num === mOpt && ost1.values.Audio.MusicVolume.text === mOpt + '%', JSON.stringify(report.measurements.musicClick));
  check('music interior RTPC recorded in engine; music gain chain applies the Exp1 interior (r43: applied true, graph true, no reason)', v1.gain.music && v1.gain.music.applied === true && v1.gain.music.graph === true && v1.gain.music.reason === undefined, JSON.stringify(v1.gain.music));
  const ms = await H.api('getMusicState');
  const expMusicDb = await H.ev(`window.__R30_MUSIC__.musicVolumeCurveDb(${Number(ms.rtpc.music)})`);
  report.measurements.musicInteriorExpected = { rtpc: ms.rtpc.music, expMusicDb };
  check('music engine rtpc.music == slider option after write; musicDb = original curve dB at that RTPC (not 0), global 100 -> masterDb 0', Math.abs(ms.rtpc.music - v1.rtpc.music) < 1e-9 && ms.rtpc.global === 100 && ms.mix && typeof expMusicDb === 'number' && Math.abs(ms.mix.musicDb - expMusicDb) < 1e-9 && ms.mix.musicDb <= expMusicDb + 1e-12 && Math.abs(ms.mix.musicDb - expMusicDb) < 1e-12 && ms.mix.musicDb >= -10.5 && ms.mix.musicDb <= -8.5 && ms.mix.masterDb === 0, JSON.stringify({ rtpc: ms.rtpc, mix: ms.mix.musicDb, expMusicDb }));
  // click sound slider at 30%: internal 0.30 -> option 30 -> sfx_volume 30, graph:false
  await H.mouseClick(px(trSound.x0 + (trSound.x1 - trSound.x0) * 0.30), py(trSound.y)); await sleep(250);
  let v2 = await vol();
  report.measurements.soundClick = { options: v2.options, rtpc: v2.rtpc, gain: v2.gain };
  const sOpt = v2.options.sound;
  check('REAL CLICK sound slider ~30%: option integer, sfx_volume RTPC = internal*100, graph:false (no SFX bus graph)', sOpt >= 28 && sOpt <= 31 && Math.trunc(v2.rtpc.sound) === sOpt && Math.abs(v2.fields.sound - v2.rtpc.sound) < 1e-9 && v2.gain.sound && v2.gain.sound.graph === false && v2.gain.sound.applied === true, JSON.stringify(report.measurements.soundClick));
  // API path for voice/narrator (same slider write callback as the canvas click)
  const rv = await H.api('setAudioVolumeSlider', 'VoiceVolumeSlider', 0.7); await sleep(50);
  const rn = await H.api('setAudioVolumeSlider', 'NarratorVolumeSlider', 0.2); await sleep(50);
  check('setAudioVolumeSlider voice 0.7 -> option 70, vo_volume 70; narrator 0.2 -> option 20, narrator_volume 20', rv.option === 70 && Math.abs(rv.rtpcValue - 70) < 1e-9 && rv.rtpcName === 'vo_volume' && rn.option === 20 && Math.abs(rn.rtpcValue - 20) < 1e-9 && rn.rtpcName === 'narrator_volume', JSON.stringify({ rv, rn }).slice(0, 500));
  // clamp + trunc
  const c1 = await H.api('setAudioVolumeSlider', 'MusicVolume', 5); const c2 = await H.api('setAudioVolumeSlider', 'MusicVolume', 0.999);
  check('clamp >1 -> 100 (RTPC 100); trunc 0.999 -> option 99 (RTPC 99.9)', Math.abs(c1.rtpcValue - 100) < 1e-9 && c2.option === 99 && Math.abs(c2.rtpcValue - 99.9) < 1e-9, JSON.stringify({ c1: [c1.option, c1.rtpcValue], c2: [c2.option, c2.rtpcValue] }));
  // click sound on options canvas: Audio tab is current; real click on another tab (Graphics index 1) -> screenoptions ?button_tab; then back to Audio
  await clearVoiceLog();
  const tab2 = await H.ev(`(() => { const r = document.getElementById('optcanvas').getBoundingClientRect(); return { x: r.x + (262.5 + 225 * 1 + 125) * r.width / 1920, y: r.y + 45 * r.height / 1080 }; })()`);
  await H.mouseClick(tab2.x, tab2.y); await sleep(200);
  a = await lastKey('?button_tab');
  const tabAfter = (await H.api('getOptionsState')).tab;
  check('REAL CLICK options tab (Graphics, canvas) -> ?button_tab (screenoptions.json TabsAnchor) tab switched', a.count >= 1 && a.all[0].ref === '?button_tab' && tabAfter === 1, JSON.stringify({ count: a.count, refs: a.all.map((x) => x.ref), tabAfter }));
  // confirm (apply all four options): click footer 确认 at 277.5..527.5, y 930..965 in 1920x1080 canvas space
  await clearVoiceLog();
  const conf = await H.ev(`(() => { const r = document.getElementById('optcanvas').getBoundingClientRect(); return { x: r.x + 402.5 * r.width / 1920, y: r.y + 947.5 * r.height / 1080 }; })()`);
  await H.mouseClick(conf.x, conf.y); await sleep(250);
  a = await lastKey('?button_select');
  const closed = (await H.api('getOptionsState')).open;
  // music currently 99 (from the c2 test), sound 30, voice 70, narrator 20 -> applyOptions writes them again
  const v3 = await vol();
  report.measurements.confirm = { closed, clickRefs: a.all.map((x) => x.ref), options: v3.options, rtpc: v3.rtpc };
  check('REAL CLICK options 确认: footer button -> ?button_select (ButtonConfirm no ClickSound -> default), closes, re-applies 4 options', a.count >= 1 && a.all[0].ref === '?button_select' && closed === false && v3.rtpc.music === 99 && Math.abs(v3.rtpc.sound - sOpt) < 1e-9 && v3.rtpc.voice === 70 && v3.rtpc.narrator === 20, JSON.stringify({ ...report.measurements.confirm, sOpt }));
  check('log records both paths: set-volume / slider / apply-options', (v3.log || []).some((l) => l.ev === 'slider') && (v3.log || []).some((l) => l.ev === 'set-volume') && (v3.log || []).some((l) => l.ev === 'apply-options'), JSON.stringify((v3.log || []).slice(-6).map((l) => l.ev)));
  // persistence: reload -> localStorage restores option integers
  await H.goto(H.origin + '/', 'reload-persist');
  const v4 = await vol();
  report.measurements.afterReload = { options: v4.options, rtpc: v4.rtpc };
  check('reload: option integers restored from localStorage (music 99, sound=sOpt, voice 70, narrator 20)', v4.options.music === 99 && v4.options.sound === sOpt && v4.options.voice === 70 && v4.options.narrator === 20, JSON.stringify(v4.options));
  // global channel via API -> master curve linear 0→-1, 100→0 at RTPC 50 gives curve value -0.5 -> original dB scaling 20*log10(0.5) = -6.0206
  const g50 = await H.api('setAudioVolumeChannel', 'global', 0.5);
  const ms2 = await H.api('getMusicState');
  report.measurements.global50 = { gain: g50.gain, rtpc: ms2.rtpc };
  check('setAudioVolumeChannel global 0.5: RTPC global 50 applied on master (curve linear 0→−1, 100→0)', Math.abs(g50.rtpcValue - 50) < 1e-9 && g50.gain.applied === true && ms2.rtpc.global === 50, JSON.stringify(report.measurements.global50).slice(0, 400));
  const exp99 = await H.ev(`({ m: window.__R30_MUSIC__.musicVolumeCurveDb(99), g: window.__R30_MUSIC__.globalVolumeDb(50) })`);
  report.measurements.mixAfter99 = exp99;
  check('music 99: engine rtpc.music 99 recorded; musicDb = Exp1 curve dB at 99 (~-0.13 dB, not 0); global 50 -> masterDb 20*log10(0.5) = -6.0206', ms2.rtpc.music === 99 && ms2.mix && Math.abs(ms2.mix.musicDb - exp99.m) < 1e-9 && ms2.mix.musicDb < 0 && ms2.mix.musicDb > -0.2 && Math.abs(ms2.mix.masterDb - exp99.g) < 1e-9 && Math.abs(ms2.mix.masterDb - (-6.020599913279624)) < 1e-9, JSON.stringify({ rtpc: ms2.rtpc, musicDb: ms2.mix && ms2.mix.musicDb, masterDb: ms2.mix && ms2.mix.masterDb, exp99 }));
  // ---- C. hover makes no click sound; disabled controls silent ----
  await H.goto(H.origin + '/', 'hover-check');
  await clearVoiceLog();
  const pr = await H.ev(`(() => { const r = document.querySelector('#btn-prev').getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; })()`);
  await H.cdp('Input.dispatchMouseEvent', { type: 'mouseMoved', x: pr.x, y: pr.y, button: 'none', buttons: 0 }); await sleep(200);
  const hv = await voiceLog();
  check('HOVER #btn-prev -> no sound event logged (widgetui never writes MouseoverSound; default button_mouseover has 0 actions)', (hv.log || []).length === 0, JSON.stringify((hv.log || []).slice(0, 2)));
  const dsd = await H.ev(`(() => { const v = window.__VOICE__; const out = {}; for (const sel of ['#btn-prev', '#btn-play', '#btn-statview', '#menu-open', '.rg-check', '.st-tab']) { const e = document.querySelector(sel); out[sel] = e ? v.clickSoundFor(e) : null; } return out; })()`);
  report.measurements.widgetMap = dsd;
  check('DOM → widgetui mapping: #btn-prev ?button_ui, .rg-check (CheckBox no ClickSound) ?button_select, #menu-open ?button_ui', dsd['#btn-prev'].key === '?button_ui' && dsd['#btn-prev'].widget === 'commandpanel.json:PreviousChapter' && dsd['.rg-check'].key === '?button_select' && dsd['.rg-check'].widget === 'commandpanel.json:ViewLock' && dsd['#menu-open'].key === '?button_ui' && dsd['#menu-open'].widget === 'menupanel.json:Menu', JSON.stringify(dsd));

  // ---- whole run bookkeeping ----
  report.measurements.finalVolume = await vol();
  check('whole run: no runtime exceptions / console.error', report.exceptions.length === 0 && report.consoleErrors.length === 0, JSON.stringify({ ex: report.exceptions.slice(0, 2), ce: report.consoleErrors.slice(0, 2) }));
  const failAll = (report.network.failures || []).filter((f) => !f.canceled);
  check('whole run: no non-canceled network failures', failAll.length === 0, JSON.stringify(failAll.slice(0, 3)));
  await H.shot('r40-av-smoke-' + labelFor(snap) + '-final.png');
  check('smoke completed without fatal error', true, '');
  finish(report, label, check);
  try { await H.close(); } catch (_) {}
  process.exit(report.ok ? 0 : 1);
}
main().catch(async (e) => { report.fatal = String(e && e.stack || e).slice(0, 2000); console.error('FATAL', report.fatal); try { await H.close(); } catch (_) {} finish(report, label, check); process.exit(1); }).finally(async () => { try { await H.close(); } catch (_) {} });
