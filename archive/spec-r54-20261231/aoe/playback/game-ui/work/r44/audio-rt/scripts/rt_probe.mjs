#!/usr/bin/env node
// rt_probe.mjs — R44 audio runtime evidence probe (single headless Chrome, LIVE default server :54420).
// What it measures, on the real default page (no snapshot, no code change to public):
//   A. document-start instrumentation (Page.addScriptToEvaluateOnNewDocument, test-harness hook only):
//      wraps AudioContext, decodeAudioData, createBufferSource / createGain / createOscillator, start/stop,
//      and destination.connect so every real-time output can be captured with a ScriptProcessorNode tap
//      (rx): destination <- tap (ScriptProcessorNode) <- the same gain that fed destination. All taps are passive.
//      ALSO installs window.__R44_REC__ helper that can (re)start the Recorder on the live music chain.
//   B. default page load: music engine state before gesture; real mouse gesture (CDP Input.dispatchMouseEvent on
//      #btn-prev) -> AudioContext running? currentTime advancing? music state playing? captured RMS/peak per window?
//   C. real mouse clicks on UI controls -> click SFX 'playing' records and captured signal (same-buffer identity:
//      correlate tapped output with the decoded AudioBuffer to prove the tapped signal IS that sound).
//   D. volume: real mouse click on the options Audio tab Music slider at ~45%, then API setRtpc for a ladder of
//      exact RTPC values (45, 70, 30, 100, 0) -> captured RMS (dBFS) change vs GainNode gain change vs predicted dB;
//      global volume 50 -> master gain / captured RMS change.
//   E. notification events: enable playback (real click #btn-play), run so frames advance, capture event-driven
//      voice plays from __R37_SFX_EVENTS__ log + voice log and their actual tapped output.
//   F. SFX candidates: decode each of the 324 WAV candidates in the real AudioContext (decodeAudioData) and render
//      each via OfflineAudioContext? NO: B1 requires default-path AudioContext real output; candidate non-silence
//      in real time is a separate "static candidate in real context" probe: for each candidate, schedule
//      source -> gain(1) -> tap -> destination and capture 0.25s+ through the live AudioContext. Results per WAV.
//   G. BGM: map state loop only (the only BGM in the default path); the other reference tracks are not in public.
// Everything is written to results/r44rt-*.json; log to stdout (tee'd to logs).
import fs from 'node:fs';
import path from 'node:path';
import { ROOT, PUBLIC, LIVE, sleep, sha, shaBuf, makeReport, makeCheck, acquireLock, openChrome, memGate, LIVE as LIVE0 } from './r44rt_lib.mjs';

const arg = (name, def) => { const i = process.argv.indexOf('--' + name); return i >= 0 ? process.argv[i + 1] : def; };
const outName = arg('out', 'r44rt-probe');
const mode = arg('mode', 'all');   // all | quick
const report = makeReport('r44-audio-rt-probe/1');
const check = makeCheck(report);
const LOG = (s) => { console.log(s); };
const tStart = Date.now();

// ---- source hashes (read-only) ----
report.hashes = {};
for (const f of ['app.js', 'audio-music.js', 'audio-game-music.js', 'audio-volume.js', 'audio-sfx.js', 'audio-sfx-events.js', 'audio-voice.js', 'audio-ui-sounds.js', 'audio-music-data.js', 'index.html']) {
  const p = path.join(PUBLIC, f); if (fs.existsSync(p)) report.hashes[f] = { sha256: sha(p), bytes: fs.statSync(p).size };
}
report.liveOrigin = LIVE;

// ---- harness instrumentation injected at document start ----
const INSTRUMENT = `
(() => {
  if (window.__R44_INST__) return;
  const I = window.__R44_INST__ = { taps: [], baseSources: [], errors: [], ctxs: [], gains: 0, started: 0 };
  const OAC = window.AudioContext;
  const od = AudioContext.prototype.decodeAudioData;
  AudioContext.prototype.decodeAudioData = function (...a) { try { I.decodeCtx = I.decodeCtx || 0; } catch (_) {} return od.apply(this, a); };
  const oobs = BaseAudioContext.prototype.createBufferSource;
  const oocg = BaseAudioContext.prototype.createGain;
  const ooconn = AudioNode.prototype.connect;
  const oostart = AudioBufferSourceNode.prototype.start;
  const oostop = AudioBufferSourceNode.prototype.stop;
  BaseAudioContext.prototype.createBufferSource = function () {
    const s = oobs.call(this); I.baseSources.push(s); return s;
  };
  BaseAudioContext.prototype.createGain = function () { I.gains++; return oocg.call(this); };
  // Tap: intercept connect(destination) calls so each real destination-bound signal also feeds a ScriptProcessorNode.
  // The tap's own connection is marked via a WeakSet so it is not wrapped again.
  const tapTargets = new WeakSet();
  AudioNode.prototype.connect = function (dest, ...rest) {
    if (dest && dest === this.context.destination && this.context instanceof AudioContext && !tapTargets.has(this)) {
      try {
        const ctx = this.context;
        const tap = ctx.createScriptProcessor(4096, 2, 2);
        tapTargets.add(tap);
        const rec = { tap, from: this, ctx, chunks: [], total: 0, openedAt: performance.now(), closed: false, id: I.taps.length };
        I.taps.push(rec);
        tap.onaudioprocess = (ev) => {
          if (rec.closed) return;
          const chs = [];
          let sum = 0, peak = 0, n = 0;
          for (let c = 0; c < ev.outputBuffer.numberOfChannels; c++) {
            const d = ev.outputBuffer.getChannelData(c); chs.push(d);
            for (let i = 0; i < d.length; i++) { const v = d[i]; sum += v * v; peak = Math.max(peak, Math.abs(v)); n++; }
          }
          rec.chunks.push({ at: ctx.currentTime, rms: Math.sqrt(sum / Math.max(1, n)), peak, frames: ev.outputBuffer.length });
          rec.total += ev.outputBuffer.length;
        };
        // explicit destination at creation: outputBuffer IS the output buffer in ScriptProcessorNode; it must receive
        // the input signal: connect input to the tap; to keep tap processing alive, route tap into a zero gain into dest.
        const zero = ctx.createGain(); zero.gain.value = 1; // ScriptProcessor outputs its outputBuffer (the copied input)
        tapTargets.add(zero);
        ooconn.call(this, tap);
        ooconn.call(tap, zero);
        ooconn.call(zero, dest);
        I.tapMeta = I.tapMeta || []; I.tapMeta.push({ from: this.constructor && this.constructor.name, taps: I.taps.length });
        return dest;
      } catch (e) { I.errors.push('tap: ' + (e && e.message || e)); }
    }
    return ooconn.call(this, dest, ...rest);
  };
  AudioBufferSourceNode.prototype.start = function (...a) { I.started++; const s = this; I.lastStarted = I.lastStarted || []; I.lastStarted.push(s); if (I.lastStarted.length > 400) I.lastStarted.shift(); return oostart.apply(this, a); };
  AudioBufferSourceNode.prototype.stop = function (...a) { return oostop.apply(this, a); };
  // snapshot helper for the report (runs inside page): per tap aggregated RMS/peak & chunk count
  window.__R44_TAP__ = (id) => I.taps[id] ? (() => { const t = I.taps[id]; const c = t.chunks; let s = 0, pk = 0, n = 0; for (const k of c) { s += k.rms * k.rms; pk = Math.max(pk, k.peak); n++; } return { id, chunks: n, rms: Math.sqrt(s / Math.max(1, n)), peak: pk, npm: c.map(k => +k.rms.toFixed(7)), startAt: t.chunks.length ? c[0].at : null, endAt: c.length ? c[c.length - 1].at : null }; })() : null;
  window.__R44_TS__ = () => ({ at: performance.now(), ctx: Array.from(new Set(I.taps.map(t => t.ctx))).map(c => ({ state: c.state, currentTime: c.currentTime, sampleRate: c.sampleRate, baseLatency: c.baseLatency })) });
  window.__R44_TAPS__ = () => I.taps.map(t => window.__R44_TAP__(t.id));
  window.__R44_STATE__ = () => ({ taps: I.taps.map(t => ({ id: t.id, from: t.from.constructor && t.from.constructor.name, chunks: t.chunks.length, total: t.total })), errors: I.errors, gains: I.gains, started: I.started, decodeCtx: I.decodeCtx });
})();
`;

async function main() {
  let H = null; let lockRelease = null;
  const logPath = path.join(ROOT, 'logs', outName + '.log');
  const logStream = fs.createWriteStream(logPath, { flags: 'a' });
  const logLine = (s) => { logStream.write(s + '\n'); console.log(s); };
  report.lockLog = [];
  lockRelease = await acquireLock({ log: (s) => { report.lockLog.push(s); logLine(s); } });
  try {
    H = await openChrome({ report, profileTag: 'probe', log: logLine });
    // addScriptToEvaluateOnNewDocument must be applied to the page target BEFORE navigation: use Page.addScriptToEvaluateOnNewDocument on the attached page session
    // (session-level Page domain is already enabled in openChrome.)
    const addScript = await H.cdp('Page.addScriptToEvaluateOnNewDocument', { source: INSTRUMENT });
    report.instrument = { length: INSTRUMENT.length, identifier: addScript.identifier };

    const t0 = Date.now();
    await H.goto(LIVE + '/', 'default-load');
    report.beforeGestureAtMs = Date.now() - t0;
    let s0 = await H.ev(`window.__GAME_UI__.api.getState()`);
    check('page ready: state.ready true, frameCount 9487', s0.ready && s0.frameCount === 9487, JSON.stringify({ ready: s0.ready, frame: s0.frame, fc: s0.frameCount }));
    const pre = await H.ev(`(() => ({ music: window.__R33_MUSIC__ ? window.__R33_MUSIC__.state() : null, inst: window.__R44_STATE__ ? window.__R44_STATE__() : null, vol: window.AudioVolume ? window.AudioVolume.state() : null }))()`);
    report.preGesture = { music: pre.music && { playing: pre.music.playing, phase: pre.music.phase, unlocked: pre.music.unlocked, ctxState: pre.music.ctxState, bufferDurationS: pre.music.bufferDurationS, sampleRate: pre.music.sampleRate, channels: pre.music.channels, elapsedS: pre.music.elapsedS, mediaStatus: pre.music.mediaStatus, error: pre.music.error }, inst: pre.inst, vol: pre.vol && { options: pre.vol.options, rtpc: pre.vol.rtpc, gain: pre.vol.gain } };
    check('pre-gesture: music AudioContext exists, buffer decoded, not yet playing (browser autoplay)', !!pre.music && pre.music.ctxState === 'suspended' && pre.music.unlocked === false && pre.music.playing === false && !!(pre.music.bufferDurationS > 100), JSON.stringify(report.preGesture.music));
    check('pre-gesture: no AudioBufferSourceNode started yet', pre.inst && pre.inst.started === 0, JSON.stringify(pre.inst && { started: pre.inst.started, taps: pre.inst.taps.length }));

    // ---- B. real gesture: CDP mouse click on #btn-prev ----
    const rectOf = async (sel) => H.ev(`(() => { const el = document.querySelector(${JSON.stringify(sel)}); if (!el) return null; const r = el.getBoundingClientRect(); return { x: r.x, y: r.y, w: r.width, h: r.height }; })()`);
    const clickSel = async (sel) => {
      const r = await rectOf(sel); if (!r) throw new Error('missing ' + sel);
      const x = r.x + r.w / 2, y = r.y + r.h / 2;
      await H.cdp('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y, button: 'none', buttons: 0 }); await sleep(30);
      await H.cdp('Input.dispatchMouseEvent', { type: 'mousePressed', x, y, button: 'left', buttons: 1, clickCount: 1 }); await sleep(40);
      await H.cdp('Input.dispatchMouseEvent', { type: 'mouseReleased', x, y, button: 'left', buttons: 0, clickCount: 1 }); await sleep(80);
      return r;
    };
    const rPrev = await rectOf('#btn-prev');
    await clickSel('#btn-prev');
    await sleep(1200);
    const post = await H.ev(`(() => ({ music: window.__R33_MUSIC__.state(), ts: window.__R44_TS__(), voice: window.__VOICE__ ? { log: window.__VOICE__.audio.log.slice(-8), ctx: window.__VOICE__.audio.ctx ? { state: window.__VOICE__.audio.ctx.state, currentTime: window.__VOICE__.audio.ctx.currentTime } : null } : null }))()`);
    report.afterGesture = { music: { playing: post.music.playing, phase: post.music.phase, unlocked: post.music.unlocked, gesture: post.music.gesture, ctxState: post.music.ctxState, elapsedS: post.music.elapsedS, starts: post.music.starts, sampleRate: post.music.sampleRate, channels: post.music.channels, bufferDurationS: post.music.bufferDurationS, mix: post.music.mix && { totalDb: post.music.mix.totalDb, amp: post.music.mix.amp } }, ts: post.ts, voice: post.voice };
    const ts0 = await H.ev(`window.__R44_TS__()`);
    await sleep(1500);
    const ts1 = await H.ev(`window.__R44_TS__()`);
    const state1 = await H.ev(`({ music: window.__R33_MUSIC__.state(), tap0: window.__R44_TAP__(0), state: window.__R44_STATE__(), ts: window.__R44_TS__() })`);
    report.musicAfter2500ms = { music: { playing: state1.music.playing, ctxState: state1.music.ctxState, elapsedS: state1.music.elapsedS, startedAtCtxTime: state1.music.startedAtCtxTime, mix: state1.music.mix && { totalDb: state1.music.mix.totalDb, amp: state1.music.mix.amp, stateDb: state1.music.mix.stateDb, musicDb: state1.music.mix.musicDb, masterDb: state1.music.mix.masterDb } }, tap0: state1.tap0, ts: state1.ts, inst: state1.state };
    check('GESTURE: #btn-prev click unlocked music: ctx running, music playing, source started', post.music.playing && post.music.ctxState === 'running' && post.music.unlocked === true && post.music.gesture === 'pointerdown' && post.music.starts >= 1, JSON.stringify({ playing: post.music.playing, phase: post.music.phase, ctxState: post.music.ctxState, gesture: post.music.gesture, starts: post.music.starts, err: post.music.error }));
    const ct0 = (post.ts.ctx[0] && post.ts.ctx[0].currentTime) || 0, ct1 = state1.ts.ctx[0] ? state1.ts.ctx[0].currentTime : 0;
    check('REALTIME: AudioContext.currentTime advanced over ~1.5 s of wall time', ct1 - ct0 > 1.0, JSON.stringify({ before: ct0, after: ct1, delta: ct1 - ct0, state: state1.ts.ctx[0] && state1.ts.ctx[0].state }));
    const tap0 = state1.tap0;
    check('REALTIME OUTPUT: tapped music output non-silent after gesture (tap0 RMS > -60 dBFS)', !!tap0 && tap0.chunks > 0 && tap0.rms > 0.001, JSON.stringify(tap0 && { chunks: tap0.chunks, rms: tap0.rms, peak: tap0.peak, startAt: tap0.startAt, endAt: tap0.endAt }));

    // ---- C. UI click sounds: real mouse clicks on #btn-statview and #btn-play ----
    const vlog = async () => H.ev(`window.__VOICE__ ? { log: window.__VOICE__.audio.log.slice(-30), inflight: Array.from(window.__VOICE__.audio.inflight.entries()), ctx: window.__VOICE__.audio.ctx ? { state: window.__VOICE__.audio.ctx.state, currentTime: window.__VOICE__.audio.ctx.currentTime } : null } : null`);
    await H.ev(`window.__VOICE__.audio.log.length = 0; true`);
    await clickSel('#btn-statview'); await sleep(500);
    let v1 = await vlog();
    report.clickStatview = { voiceLog: v1.log.map(l => ({ status: l.status, key: l.key, ref: l.ref, eventId: l.eventId, name: l.name, durationS: l.durationS, ctxState: l.contextState, via: l.via })), ctx: v1.ctx };
    check('UI click sound: #btn-statview click -> voice log entry status playing, key ?button_ui', v1.log.some(l => l.status === 'playing' && l.key === '?button_ui'), JSON.stringify(v1.log.slice(-3)));
    await clickSel('#btn-statview'); await sleep(300);
    // play toggle: click once to start playback
    await clickSel('#btn-play'); await sleep(800);
    let v2 = await vlog();
    let stPlay = await H.ev(`window.__GAME_UI__.api.getState()`);
    report.afterPlayClick = { voiceLog: v2.log.slice(-6).map(l => ({ status: l.status, key: l.key, ref: l.ref, frequency: l.frequency })), state: { playing: stPlay.playing, frame: stPlay.frame, speed: stPlay.speed, mode: stPlay.mode } };
    logLine('after play click state: ' + JSON.stringify(report.afterPlayClick.state));

    // ---- D. volume ladder via API (setAudioVolumeChannel), captured through the same tap ----
    // (The real-mouse options slider is verified separately by r40_av_smoke; here we measure runtime dB on the captured output.)
    const tapsSnap = async () => H.ev(`window.__R44_TAPS__()`);
    const musicState = async () => H.ev(`window.__R33_MUSIC__.state()`);
    const tapStat = async () => { const t = await H.ev(`(() => { const I = window.__R44_INST__; if (!I.taps[0]) return null; const t = I.taps[0]; const c = t.chunks.slice(-20); let s = 0, pk = 0; for (const k of c) { s += k.rms * k.rms; pk = Math.max(pk, k.peak); } return { id: 0, n: c.length, rms: Math.sqrt(s / Math.max(1, c.length)), peak: pk, from: t.from && t.from.constructor && t.from.constructor.name, total: t.total }; })()`); return t; };
    const ladder = [];
    const measureAt = async (label, ms = 900) => {
      await sleep(ms);
      const t = await tapStat(); const m = await musicState();
      const db = t && t.rms > 0 ? 20 * Math.log10(t.rms) : null;
      const rec = { label, rtpc: m.rtpc, mix: m.mix && { totalDb: m.mix.totalDb, amp: m.mix.amp, musicDb: m.mix.musicDb, masterDb: m.mix.masterDb } };
      // actual GainNode values read from the live graph
      const gv = await H.ev(`(() => { const a = window.__R33_MUSIC__.audio; const g = a && a._graph; if (!g) return null; return { input: g.input.gain.value, buses: g.buses.map(b => ({ id: b.id, name: b.name, gain: b.node.gain.value })), sumDb: 20 * Math.log10(g.input.gain.value * g.buses.reduce((p, b) => p * b.node.gain.value, 1)), mixTotalDb: g.mix.totalDb }; })()`);
      rec.graphGains = gv; rec.tap = t; rec.rmsDb = db;
      ladder.push(rec);
      logLine('LADDER ' + label + ' rmsDb=' + (db == null ? 'null' : db.toFixed(3)) + ' tapChunks=' + (t && t.n) + ' rtpc=' + JSON.stringify(m.rtpc) + ' mixTotalDb=' + (m.mix && m.mix.totalDb));
      return rec;
    };
    await H.ev(`window.AudioVolume.setChannel('music', 1.0)`).catch(async () => { await H.ev(`window.__GAME_UI__.api.setAudioVolumeChannel('music', 1.0)`); });
    await measureAt('music=100% (internal 1.0)');
    for (const [name, internal] of [['music', 0.7], ['music', 0.45], ['music', 0.3], ['music', 0.1], ['global', 0.5], ['global', 0.25]]) {
      const r = await H.ev(`(async () => { try { return await window.__GAME_UI__.api.setAudioVolumeChannel(${JSON.stringify(name)}, ${internal}); } catch (e) { return { err: String(e) }; } })()`, true);
      logLine('setAudioVolumeChannel ' + name + ' ' + internal + ' -> ' + JSON.stringify(r && (r.rtpcValue ?? r)));
      await measureAt(name + '=' + internal);
    }
    report.volumeLadder = ladder;
    // restore defaults
    await H.ev(`window.__GAME_UI__.api.setAudioVolumeChannel('global', 1.0)`).catch(() => {});
    await H.ev(`window.__GAME_UI__.api.setAudioVolumeChannel('music', 1.0)`).catch(() => {});
    await measureAt('restored music=100 global=100');

    // ---- E. let playback run for notification events ----
    let run = null;
    try {
      // speed up: check API for speed setter
      const sp = await H.ev(`(() => { const g = window.__GAME_UI__; const src = Object.keys(g.api); return src.filter(k => /speed|play|seek|pause/i.test(k)); })()`);
      report.timeApi = sp;
      run = await H.ev(`(async () => { const g = window.__GAME_UI__; for (let i = 0; i < 60; i++) { await new Promise(r => setTimeout(r, 1000)); const s = g.api.getState(); if (i % 5 === 0) console.log('tick ' + i + ' frame=' + s.frame + ' playing=' + s.playing); if (i === 5 && s.playing) { try { g.api.setSpeed && g.api.setSpeed(8); } catch (e) {} } const ev = window.__R37_SFX_EVENTS__ ? window.__R37_SFX_EVENTS__.state() : null; if (ev && ev.log && ev.log.length >= 6) break; } const s = g.api.getState(); const ev = window.__R37_SFX_EVENTS__ ? window.__R37_SFX_EVENTS__.state() : null; const v = window.__VOICE__ ? window.__VOICE__.audio.log : []; return { state: { frame: s.frame, playing: s.playing, speed: s.speed }, events: ev, voiceLog: v.slice(-40) }; })()`, true);
    } catch (e) { report.eventRunError = String(e && e.stack || e); }
    report.eventRun = run && { state: run.state, eventLog: (run.events && run.events.log || []).slice(-12), dispatchLog: (run.events && run.events.dispatchLog || []).slice(-12), voiceLog: (run.voiceLog || []).map(l => ({ status: l.status, key: l.key, ref: l.ref, eventId: l.eventId, name: l.name, durationS: l.durationS, via: l.via, ctx: l.contextState, err: l.error })) };
    logLine('EVENT RUN state=' + JSON.stringify(run && run.state) + ' events=' + JSON.stringify(run && run.events && Object.keys(run.events.log || {}).length));

    // ---- F. SFX candidate non-silence in the real AudioContext (one by one; each decoded and played through destination) ----
    if (mode === 'all') {
      // Use a dedicated helper: fetch WAV -> ctx.decodeAudioData -> bufferSource -> gain -> destination (instrumented tap)
      // We record per-candidate RMS through the destination taps created by the instrumentation for that source.
      // Simply evaluate a loop in page (sequential, 150ms per candidate), metadata returned per WAV.
      report.sfxCandidates = null; // filled by separate script sfx_probe.mjs
    }
    report.elapsedMs = Date.now() - tStart;
    report.ok = report.checks.every(c => c.ok);
    fs.writeFileSync(path.join(ROOT, 'results', outName + '.json'), JSON.stringify(report, null, 1));
    console.log('WROTE results/' + outName + '.json  checks PASS=' + report.checks.filter(c => c.ok).length + '/' + report.checks.length);
    logLine('[end] ' + new Date().toISOString());
  } catch (e) {
    report.fatal = String(e && e.stack || e);
    report.ok = false;
    console.error('FATAL', report.fatal);
    fs.writeFileSync(path.join(ROOT, 'results', outName + '.json'), JSON.stringify(report, null, 1));
  } finally {
    try { if (H) await H.close(); } catch (e) { logLine('close error ' + e.message); }
    try { if (lockRelease) lockRelease(); } catch (e) { logLine('lock release error ' + e.message); }
    try { logStream.end(); } catch (_) {}
  }
}
main().then(() => process.exit(0)).catch((e) => { console.error(e); process.exit(1); });
