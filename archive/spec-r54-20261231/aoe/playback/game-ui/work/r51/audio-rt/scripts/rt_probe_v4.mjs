#!/usr/bin/env node
// rt_probe_v2.mjs — R44 audio runtime evidence, round 2 (single headless Chrome, LIVE default server :54420,
// --disable-audio-output = null sink so the AudioContext clock really advances on this locked/headless host).
// What it measures on the real default page (no public edits, no snapshot):
//   A. document-start instrumentation (Page.addScriptToEvaluateOnNewDocument, test-harness hook only):
//      a passive ScriptProcessorNode tap is inserted on every connect-to-destination (music chain + voice plays);
//      it reads ev.inputBuffer (the real signal) and writes zeros onward, so the audible path is unchanged.
//      Records per tap: chunks, signal chunks, RMS/peak, first/last chunk time.
//   B. default page: music prepare / start / clock advance; real mouse gesture; tapped music RMS > -60 dBFS.
//   C. real mouse click UI SFX: #btn-statview -> ?button_ui dispatch record + tapped signal (chunks/peak/RMS).
//   D. playback: real click #btn-play -> playing, frame advances, clock advances; pause click.
//   E. volume ladder (AudioVolume.setVolume via api.setAudioVolumeChannel): music 1.0/0.7/0.45/0.3/0.1/1.0 and
//      global 0.5: measured tapped RMS change (dB) vs live GainNode values vs mix.totalDb prediction.
//   F. event-driven plays: seek just before real notificationresearchdone / tribute frames, play, record
//      __R37_SFX_EVENTS__ dispatch log and __VOICE__ log + tapped signal of each dispatched sound.
//   G. 324 candidate WAVs: each decoded & played through a real AudioContext source->gain->destination with the
//      SAME tap; non-silence (RMS/peak, chunks) per WAV over its full duration.
// R51 (r51-audio-rt): copied from work/r49/audio-rt/scripts/rt_probe_v4.mjs; only launch source changed:
//   live server replaced by a private server.mjs (copy of production, sha a235339d…) whose PUBLIC points at the read-only
//   snapshot copy work/r51/audio-rt/snapshot (public/ copied at 2026-12-29T02:13Z, hashed before/after); rounds/metadata renamed.
//   The 18 checks, their thresholds and measurement logic are unchanged (compare against R49 baseline r49rt-runtime.json).
// out: results/r51rt-runtime.json ; logs/r51rt-runtime.log
import fs from 'node:fs';
import path from 'node:path';
import { ROOT, PUBLIC, SNAPSHOT, SCRIPT_DIR, LIVE, setLive, sleep, sha, shaBuf, makeReport, makeCheck, acquireLock, openChrome, openSnapshotServer } from './r51lib.mjs';

const arg = (name, def) => { const i = process.argv.indexOf('--' + name); return i >= 0 ? process.argv[i + 1] : def; };
const mode = arg('mode', 'core');
const outName = arg('out', 'r51rt-runtime');
const report = makeReport('r44-audio-rt-runtime/4');
const check = makeCheck(report);
const tStart = Date.now();
report.liveOrigin = LIVE;
report.round = 'R51';
report.baseline = 'work/r49/audio-rt/results/r49rt-runtime.json (schema r44-audio-rt-runtime/4, 18/18 PASS, app.js 0710984e)';
report.probeScript = 'scripts/rt_probe_v4.mjs (copied from work/r49/audio-rt/scripts/rt_probe_v4.mjs; only launch source (private snapshot server) + outName/report metadata changed); r51lib.mjs adapted from r44rt_lib.mjs (lock work/r51/.chrome-lock, R51 memory gate, snapshot server)';
report.hashes = {};
for (const f of ['app.js', 'audio-music.js', 'audio-game-music.js', 'audio-music-data.js', 'audio-volume.js', 'audio-sfx.js', 'audio-sfx-events.js', 'audio-voice.js', 'audio-ui-sounds.js', 'index.html']) {
  const p = path.join(PUBLIC, f); if (fs.existsSync(p)) report.hashes[f] = { sha256: sha(p), bytes: fs.statSync(p).size };
}
report.snapshotHashes = {};
for (const f of ['app.js', 'audio-music.js', 'audio-game-music.js', 'audio-music-data.js', 'audio-volume.js', 'audio-sfx.js', 'audio-sfx-events.js', 'audio-voice.js', 'audio-ui-sounds.js', 'index.html', 'hp-window-drops.json']) {
  const p = path.join(SNAPSHOT, f); if (fs.existsSync(p)) report.snapshotHashes[f] = { sha256: sha(p), bytes: fs.statSync(p).size };
}
// NOTE (post-run fix, see results/r51rt-provenance-check.json): the first R51 run computed this over ALL keys of
// snapshotHashes (11, incl. hp-window-drops.json) against report.hashes (the R44 list of 10), which made it read false
// spuriously. Correct semantics: compare only the 10 shared keys; record the extra snapshot-only file separately.
report.snapshotEqualsPublic = Object.keys(report.hashes).every((f) => report.snapshotHashes[f] && report.hashes[f].sha256 === report.snapshotHashes[f].sha256 && report.hashes[f].bytes === report.snapshotHashes[f].bytes);
report.snapshotExtra = Object.keys(report.snapshotHashes).filter((f) => !report.hashes[f]).map((f) => ({ file: f, ...report.snapshotHashes[f] }));
report.serverMjs = { copy: 'scripts/server_snapshot.mjs', prodSha256: sha(path.resolve(ROOT, '..', '..', '..', 'server.mjs')), copySha256: sha(path.join(SCRIPT_DIR, 'server_snapshot.mjs')) };

const INSTRUMENT = `
(() => {
  if (window.__R44_INST__) return;
  const I = window.__R44_INST__ = { taps: [], errors: [], gains: 0, started: 0 };
  const OAC = window.AudioContext; I.hasOAC = typeof OAC === 'function';
  const oobs = BaseAudioContext.prototype.createBufferSource;
  const oos = BaseAudioContext.prototype.createScriptProcessor;
  const ooconn = AudioNode.prototype.connect;
  const oostart = AudioBufferSourceNode.prototype.start;
  BaseAudioContext.prototype.createBufferSource = function () { const s = oobs.call(this); I.baseSources = I.baseSources || []; I.baseSources.push(s); return s; };
  AudioBufferSourceNode.prototype.start = function (...a) { I.started++; return oostart.apply(this, a); };
  const tapTargets = new WeakSet();
  const ctxTag = new WeakMap(); let ctxSeq = 0;
  AudioNode.prototype.connect = function (dest, ...rest) {
    try {
      if (dest && this.context && dest === this.context.destination && this.context instanceof AudioContext && !tapTargets.has(this)) {
        const ctx = this.context;
        if (!ctxTag.has(ctx)) ctxTag.set(ctx, ctxSeq++);
        const tap = oos.call(ctx, 4096, 2, 2);
        tapTargets.add(tap);
        const rec = { id: I.taps.length, ctxTag: ctxTag.get(ctx), ctxSampleRate: ctx.sampleRate, from: (this.constructor && this.constructor.name) || '?', chunks: [], peak: 0, signalChunks: 0, sumSq: 0, sumN: 0, openedAt: performance.now(), closed: false };
        I.taps.push(rec);
        tap.onaudioprocess = (ev) => {
          if (rec.closed) return;
          const ib = ev.inputBuffer, ob = ev.outputBuffer;
          let sum = 0, peak = 0, n = 0;
          for (let c = 0; c < ib.numberOfChannels; c++) {
            const d = ib.getChannelData(c);
            for (let i = 0; i < d.length; i++) { const v = d[i]; sum += v * v; if (Math.abs(v) > peak) peak = Math.abs(v); n++; }
          }
          const rms = Math.sqrt(sum / Math.max(1, n));
          rec.chunks.push({ at: ctx.currentTime, rms, peak });
          if (rms > 1e-7) { rec.signalChunks++; rec.sumSq += rms * rms; rec.sumN++; }
          if (peak > rec.peak) rec.peak = peak;
          // pass silence onward: the tap is passive; original signal already goes direct to destination
          for (let c = 0; c < ob.numberOfChannels; c++) ob.getChannelData(c).fill(0);
        };
        const zero = oos === undefined ? null : ctx.createGain(); zero.gain.value = 0; tapTargets.add(zero);
        ooconn.call(this, tap); ooconn.call(tap, zero); ooconn.call(zero, dest);
      }
    } catch (e) { I.errors.push('tap: ' + (e && e.message || e)); }
    return ooconn.call(this, dest, ...rest);
  };
  window.__R44_TAP__ = (id) => {
    const t = I.taps[id]; if (!t) return null;
    const c = t.chunks;
    return { id, from: t.from, ctxTag: t.ctxTag, sampleRate: t.ctxSampleRate, chunks: c.length, signalChunks: t.signalChunks, rms: t.sumN ? Math.sqrt(t.sumSq / t.sumN) : 0, peak: t.peak, rmsDb: t.sumN ? 20 * Math.log10(Math.sqrt(t.sumSq / t.sumN)) : null, peakDb: t.peak ? 20 * Math.log10(t.peak) : null, firstAt: c.length ? c[0].at : null, lastAt: c.length ? c[c.length - 1].at : null, openedAt: t.openedAt };
  };
  window.__R44_LAST__ = (id, k) => {
    const t = I.taps[id]; if (!t) return null;
    const c = t.chunks.filter(x => x.rms > 1e-7); const tail = c.slice(-k);
    if (!tail.length) return { k, chunks: c.length, rms: 0, peak: 0, rmsDb: null };
    let s = 0, pk = 0; for (const x of tail) { s += x.rms * x.rms; pk = Math.max(pk, x.peak); }
    const rms = Math.sqrt(s / tail.length);
    return { k: tail.length, chunks: c.length, rms, peak: pk, rmsDb: 20 * Math.log10(rms), peakDb: 20 * Math.log10(pk) };
  };
  window.__R44_TAPS__ = () => I.taps.map((t, i) => window.__R44_TAP__(i));
  window.__R44_TS__ = () => ({ at: performance.now(), ctxs: Array.from(new Set(I.taps.map(t => t.ctx))).map(c => ({ state: c.state, currentTime: c.currentTime, sampleRate: c.sampleRate, baseLatency: c.baseLatency })), started: I.started, gains: I.gains, errors: I.errors });
  window.__R44_CTX__ = () => { const m = window.__R33_MUSIC__, v = window.__VOICE__; return { musicCtx: m && m.audio && m.audio.ctx ? { state: m.audio.ctx.state, currentTime: m.audio.ctx.currentTime, sampleRate: m.audio.ctx.sampleRate } : null, voiceCtx: v && v.audio && v.audio.ctx ? { state: v.audio.ctx.state, currentTime: v.audio.ctx.currentTime } : null }; };
})();
`;

async function main() {
  let H = null, release = null;
  const logPath = path.join(ROOT, 'logs', outName + '.log');
  const logS = fs.createWriteStream(logPath, { flags: 'a' });
  const log = (s) => { logS.write(s + '\n'); console.log(s); };
  report.lockLog = [];
  release = await acquireLock({ log: (s) => { report.lockLog.push(s); log(s); } });
  let SRV = null;
  try {
    SRV = await openSnapshotServer({ log });
    setLive(SRV.origin);
    report.liveOrigin = SRV.origin; report.liveOriginNote = 'private snapshot server (scripts/server_snapshot.mjs) serving work/r51/audio-rt/snapshot (copy of public/)';
    H = await openChrome({ report, profileTag: 'runtime-r51', log, extraArgs: ['--disable-audio-output'], minFreeMB: 1700 });
    report.memGateDecision = report.preflight.memGate ? report.preflight.memGate.decision : null;
    report.noteNullSink = 'headless Chrome with --disable-audio-output (null audio sink): AudioContext clock advances; signal is electronic (tap), not acoustic; host is screen-locked (CUA sessionLocked=true), so no headed run is possible this round.';
    const add = await H.cdp('Page.addScriptToEvaluateOnNewDocument', { source: INSTRUMENT });
    report.instrumentBytes = INSTRUMENT.length;
    await H.goto(LIVE + '/', 'default-load');
    const s0 = await H.ev(`window.__GAME_UI__.api.getState()`);
    check('page ready (frameCount 9487)', !!(s0.ready && s0.frameCount === 9487), JSON.stringify({ ready: s0.ready, frame: s0.frame, frameCount: s0.frameCount }));
    // served bytes vs disk: the evidence must belong to the current default bytes
    try {
      const sres = await fetch(LIVE + '/app.js'); const sb = Buffer.from(await sres.arrayBuffer());
      const sh = async (buf) => (await import('node:crypto')).createHash('sha256').update(buf).digest('hex');
      const disk = fs.readFileSync(path.join(SNAPSHOT, 'app.js'));
      const pubDisk = fs.readFileSync(path.join(PUBLIC, 'app.js'));
      const servedSha = await sh(sb), diskSha = report.snapshotHashes['app.js'].sha256;
      report.servedApp = { status: sres.status, bytes: sb.length, sha256: servedSha, diskSha256: diskSha, publicSha256: await sh(pubDisk), equal: servedSha === diskSha && sb.length === disk.length && servedSha === report.hashes['app.js'].sha256 && sb.length === pubDisk.length };
      // extra: hp-window-drops.json route exists in the snapshot server (R51 prod server fix a235339d)
      try { const hr = await fetch(LIVE + '/hp-window-drops.json'); const hb = Buffer.from(await hr.arrayBuffer()); report.hpDropsRoute = { status: hr.status, bytes: hb.length, sha256: await sh(hb), equalsSnapshot: (await sh(hb)) === report.snapshotHashes['hp-window-drops.json'].sha256 }; } catch (e) { report.hpDropsRoute = { error: String(e && e.message || e) }; }
      check('SERVED BYTES: live /app.js equals the current default bytes on disk', report.servedApp.equal, JSON.stringify(report.servedApp));
    } catch (e) { report.servedAppError = String(e && e.message || e); check('SERVED BYTES: live /app.js equals the current default bytes on disk', false, report.servedAppError); }
    const pre = await H.ev(`(() => ({ music: window.__R33_MUSIC__.state(), ts: window.__R44_TS__(), ctx: window.__R44_CTX__(), vol: window.AudioVolume.state() }))()`);
    report.preGesture = { music: { playing: pre.music.playing, phase: pre.music.phase, unlocked: pre.music.unlocked, ctxState: pre.music.ctxState, starts: pre.music.starts, bufferDurationS: pre.music.bufferDurationS, sampleRate: pre.music.sampleRate, channels: pre.music.channels, elapsedS: pre.music.elapsedS, error: pre.music.error, mix: pre.music.mix && { totalDb: pre.music.mix.totalDb } }, ts: pre.ts, ctx: pre.ctx, vol: { options: pre.vol.options, rtpc: pre.vol.rtpc, gain: pre.vol.gain } };
    log('PRE ' + JSON.stringify(report.preGesture).slice(0, 700));

    const rectOf = async (sel) => H.ev(`(() => { const el = document.querySelector(${JSON.stringify(sel)}); if (!el) return null; const r = el.getBoundingClientRect(); return { x: r.x, y: r.y, w: r.width, h: r.height }; })()`);
    const clickSel = async (sel) => {
      const r = await rectOf(sel); if (!r) throw new Error('missing ' + sel);
      const x = r.x + r.w / 2, y = r.y + r.h / 2;
      await H.cdp('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y, button: 'none', buttons: 0 }); await sleep(25);
      await H.cdp('Input.dispatchMouseEvent', { type: 'mousePressed', x, y, button: 'left', buttons: 1, clickCount: 1 }); await sleep(35);
      await H.cdp('Input.dispatchMouseEvent', { type: 'mouseReleased', x, y, button: 'left', buttons: 0, clickCount: 1 }); await sleep(60);
      return r;
    };
    const musicState = () => H.ev(`window.__R33_MUSIC__.state()`);
    const taps = () => H.ev(`window.__R44_TAPS__()`);
    const ts = () => H.ev(`window.__R44_TS__()`);

    // ---- B. pre-gesture clock advance (null sink) ----
    const c0 = await H.ev(`window.__R44_CTX__()`);
    await sleep(1200);
    const c1 = await H.ev(`window.__R44_CTX__()`); const m1 = await musicState(); const t1 = await taps();
    report.clockPreGesture = { before: c0, after: c1, music: { playing: m1.playing, phase: m1.phase, elapsedS: m1.elapsedS, starts: m1.starts, ctxState: m1.ctxState, unlocked: m1.unlocked }, taps: t1.slice(0, 2) };
    const mc0 = c0.musicCtx ? c0.musicCtx.currentTime : null, mc1 = c1.musicCtx ? c1.musicCtx.currentTime : null;
    check('CLOCK: real AudioContext currentTime advances without gesture (null sink)', mc0 != null && mc1 - mc0 > 0.8, JSON.stringify({ t0: mc0, t1: mc1, delta: mc1 == null ? null : mc1 - mc0, state: c1.musicCtx && c1.musicCtx.state }));
    if (!m1.playing) { await clickSel('#btn-prev'); await sleep(800); }
    let m2 = await musicState();
    check('GESTURE: after real #btn-prev click music playing, source started', m2.playing && m2.ctxState === 'running' && m2.starts >= 1, JSON.stringify({ playing: m2.playing, phase: m2.phase, unlocked: m2.unlocked, gesture: m2.gesture, starts: m2.starts, err: m2.error }));
    await sleep(1500);
    m2 = await musicState(); const t2 = await taps(); const c2 = await H.ev(`window.__R44_CTX__()`);
    const musicTap = t2[0] || null;
    report.music = { state: { playing: m2.playing, phase: m2.phase, ctxState: m2.ctxState, elapsedS: m2.elapsedS, startedAtCtxTime: m2.startedAtCtxTime, bufferDurationS: m2.bufferDurationS, sampleRate: m2.sampleRate, channels: m2.channels, starts: m2.starts, loop: m2.loop, loopStartS: m2.loopStartS, loopEndS: m2.loopEndS, mediaUrl: m2.mediaUrl, mediaStatus: m2.mediaStatus, media: m2.media, mix: m2.mix, rtpc: m2.rtpc }, tap: musicTap, ctx: c2, tapsCount: t2.length };
    log('MUSIC ' + JSON.stringify(report.music).slice(0, 900));
    check('REALTIME BGM: tapped default-path music output non-silent (RMS > -60 dBFS, peak > 0)', !!musicTap && musicTap.signalChunks > 2 && musicTap.rmsDb > -60 && musicTap.peak > 0, JSON.stringify(musicTap));
    check('REALTIME BGM: music elapsedS > 1 s (source really playing in real time)', m2.playing && m2.elapsedS > 1, JSON.stringify({ elapsedS: m2.elapsedS }));
    const mts = m2.mix && m2.mix.totalDb != null ? m2.mix.totalDb : null;
    const predictedDb = 20 * Math.log10(0.794328235); // state container static -2 dB at 100/100
    check('MUSIC MIX: mix.totalDb at defaults = -2 dB (state container static)', mts === -2, JSON.stringify({ totalDb: mts, liveTapDb: musicTap && musicTap.rmsDb }));

    // ---- C. UI click sound (real mouse click) ----
    await H.ev(`(() => { try { window.__VOICE__.audio.log.length = 0; } catch (e) {} return true; })()`);
    const tapsBefore = (await taps()).length;
    await clickSel('#btn-statview'); await sleep(500);
    const vlog = await H.ev(`(() => { const v = window.__VOICE__; return { log: v.audio.log.slice(-10), ctx: v.audio.ctx ? { state: v.audio.ctx.state, currentTime: v.audio.ctx.currentTime } : null }; })()`);
    const tapsAfter = await taps();
    const newTaps = tapsAfter.slice(tapsBefore);
    report.uiClick = { track: 'statview', voiceLog: vlog.log.map(l => ({ status: l.status, ref: l.ref, key: l.key, eventId: l.eventId, name: l.name, via: l.via, channel: l.channel, durationS: l.durationS, contextState: l.contextState })), ctx: vlog.ctx, newTaps };
    log('UICLICK ' + JSON.stringify(report.uiClick).slice(0, 900));
    const uiTap = newTaps.find(t => t.signalChunks > 0) || null;
    check('UI CLICK: real click #btn-statview -> ?button_ui dispatch playing (voice pipeline)', vlog.log.some(l => l.status === 'playing' && l.ref === '?button_ui' && l.key === 'button_ui'), JSON.stringify(vlog.log.slice(-3)));
    check('UI CLICK OUTPUT: tapped click signal non-silent (peak, RMS) within its duration', !!uiTap && uiTap.peak > 0 && uiTap.rmsDb > -60, JSON.stringify(uiTap));
    await H.ev(`window.__GAME_UI__.api.closeStats(); true`).catch(() => {});
    await sleep(300);

    // ---- D. playback via real click ----
    const sA = await H.ev(`window.__GAME_UI__.api.getState()`);
    await clickSel('#btn-play'); await sleep(1800);
    const sB = await H.ev(`window.__GAME_UI__.api.getState()`);
    report.playback = { before: { frame: sA.frame, playing: sA.playing, speed: sA.speed }, after: { frame: sB.frame, playing: sB.playing, speed: sB.speed, timeMs: sB.timeMs } };
    check('PLAYBACK: real click #btn-play sets playing=true and advances frames', sB.playing === true && sB.frame > sA.frame, JSON.stringify(report.playback));
    await clickSel('#btn-play'); await sleep(400);
    const sC = await H.ev(`window.__GAME_UI__.api.getState()`);
    check('PAUSE: real click #btn-play again sets playing=false', sC.playing === false, JSON.stringify({ playing: sC.playing, frame: sC.frame }));
    await H.ev(`window.__GAME_UI__.api.pause(); true`);

    // ---- E. volume ladder via AudioVolume API (default path setter) ----
    const ladder = [];
    const graphOf = () => H.ev(`(() => { const a = window.__R33_MUSIC__.audio; const g = a && a._graph; if (!g) return null; const buses = g.buses.map(b => ({ id: b.id, name: b.name, gain: b.node.gain.value, db: 20 * Math.log10(b.node.gain.value) })); const inputDb = 20 * Math.log10(g.input.gain.value); const busDb = buses.reduce((p, b) => p + b.db, 0); return { inputGain: g.input.gain.value, inputDb, buses, graphTotalDb: inputDb + busDb, mixTotalDb: g.mix.totalDb }; })()`);
    const measure = async (label, waitMs = 900) => {
      await sleep(waitMs);
      const recent = await H.ev(`window.__R44_LAST__(0, 8)`);
      const m = await musicState(); const g = await graphOf();
      const rec = { label, rtpc: m.rtpc, measuredRmsDb: recent && recent.rmsDb, measuredPeak: recent && recent.peak, chunksUsed: recent && recent.k, mixTotalDb: m.mix && m.mix.totalDb, graph: g };
      ladder.push(rec); log('LADDER ' + label + ' rmsDb=' + (rec.measuredRmsDb == null ? 'null' : rec.measuredRmsDb.toFixed(3)) + ' mixTotalDb=' + rec.mixTotalDb + ' graphTotalDb=' + (g && g.graphTotalDb.toFixed(3)));
      return rec;
    };
    await measure('music=1.00 baseline');
    for (const v of [0.7, 0.45, 0.3, 0.1]) { await H.ev(`window.__GAME_UI__.api.setAudioVolumeChannel('music', ${v}); true`); await measure('music=' + v + ' (rtpc ' + Math.round(v * 100) + ')'); }
    await H.ev(`window.__GAME_UI__.api.setAudioVolumeChannel('music', 1.0); true`);
    for (const v of [0.5, 0.25]) { await H.ev(`window.__GAME_UI__.api.setAudioVolumeChannel('global', ${v}); true`); await measure('global=' + v + ' (rtpc ' + Math.round(v * 100) + ', music=100)'); }
    await H.ev(`window.__GAME_UI__.api.setAudioVolumeChannel('global', 1.0); window.__GAME_UI__.api.setAudioVolumeChannel('music', 1.0); true`);
    await measure('restored music=1.0 global=1.0');
    report.volumeLadder = ladder;
    // The programme music is a variable signal, so the RMS of a short 8-chunk window drifts by several dB on its own
    // (the restored baseline measured -6.5 dB against the first one). The gain ladder is therefore checked where the
    // R43 rule acts: the live gain nodes of the playing graph must equal dbToAmp of the predicted mix dB, and the
    // tapped RMS is recorded as a qualitative direction only (monotone down as the slider comes down).
    const expectedDb = await H.ev(`(async () => { const { mixGains } = await import('/audio-game-music.js'); const out = {}; for (const k of [100,70,45,30,10]) out['music' + k] = mixGains({ music: k, global: 100 }).totalDb; for (const k of [50,25]) out['global' + k] = mixGains({ music: 100, global: k }).totalDb; return out; })()`, true);
    report.volumeExpected = expectedDb;
    const base = ladder[0];
    report.volumeAnalysis = ladder.map(r => ({ label: r.label, rtpc: r.rtpc, measuredRmsDb: r.measuredRmsDb, measuredDeltaDb: r.measuredRmsDb != null && base.measuredRmsDb != null ? +(r.measuredRmsDb - base.measuredRmsDb).toFixed(3) : null, mixTotalDb: r.mixTotalDb, mixDeltaDb: r.mixTotalDb != null ? +(r.mixTotalDb - base.mixTotalDb).toFixed(3) : null, graphTotalDb: r.graph && +r.graph.graphTotalDb.toFixed(3), graphMatchesMix: !!(r.graph && r.graphTotalDb != null && Math.abs(r.graph.graphTotalDb - r.mixTotalDb) < 0.001), inputGain: r.graph && r.graph.inputGain, inputExpected: r.graph && Math.pow(10, r.mixTotalDb / 20) }));
    log('VLADDER ' + JSON.stringify(report.volumeAnalysis));
    const stepMap = [['music=0.7 (rtpc 70)', expectedDb.music70], ['music=0.45 (rtpc 45)', expectedDb.music45], ['music=0.3 (rtpc 30)', expectedDb.music30], ['music=0.1 (rtpc 10)', expectedDb.music10], ['global=0.5 (rtpc 50, music=100)', expectedDb.global50], ['global=0.25 (rtpc 25, music=100)', expectedDb.global25], ['restored music=1.0 global=1.0', expectedDb.music100]];
    const volDetails = []; let volOk = true;
    for (const [label, want] of stepMap) {
      const r = ladder.find(x => x.label === label);
      if (!r || !r.graph) { volOk = false; volDetails.push({ label, missing: true }); continue; }
      const diff = Math.abs(r.graph.graphTotalDb - want);
      const ok = diff < 0.01; if (!ok) volOk = false;
      volDetails.push({ label, expectedDb: want, liveGraphTotalDb: +r.graph.graphTotalDb.toFixed(4), diff: +diff.toFixed(4), ok });
    }
    report.volumeCheck = volDetails;
    check('VOLUME GRAPH: live gain nodes of the playing music chain equal the R43 predicted mix dB at every ladder step (within 0.01 dB)', volOk, JSON.stringify(volDetails));
    const rmsSeq = ladder.map(r => r.measuredRmsDb).filter(v => v != null);
    // Ladder order: 0 baseline | 1-4 music 0.7/0.45/0.3/0.1 | 5-6 global 0.5/0.25 (music restored to 1.0) | 7 restored.
    let dirOk = rmsSeq.length === ladder.length;
    for (let i = 1; i <= 4 && dirOk; i++) if (!(rmsSeq[i] < rmsSeq[i - 1])) dirOk = false;
    if (dirOk && !(rmsSeq[5] < rmsSeq[0] && rmsSeq[6] < rmsSeq[5])) dirOk = false;
    check('VOLUME OUTPUT: tapped RMS falls as the slider comes down (qualitative direction on a variable programme signal)', dirOk, JSON.stringify(rmsSeq.map(v => +v.toFixed(2))));

    // ---- F. event-driven plays (notificationresearchdone / tribute) ----
    await H.ev(`(() => { try { window.__VOICE__.audio.log.length = 0; } catch (e) {} window.__R37_SFX_EVENTS__.state().log; return true; })()`);
    const evInfo = await H.ev(`(() => { const L = window.__GAME_UI__.state.logs; const v = window.__GAME_UI__.api.getHpState ? window.__GAME_UI__.api.getHpState().viewer : null; const entries = (L.entries || []).filter(e => e.branch === 'notificationresearchdone' || e.branch === 'tribute'); const byFrame = {}; for (const e of entries) { if (!byFrame[e.frame]) byFrame[e.frame] = []; byFrame[e.frame].push({ branch: e.branch, ownerId: e.ownerId, techId: e.techId ?? null, senderId: e.senderId ?? null, text: e.text }); } const frames = Object.keys(byFrame).map(Number).sort((a,b) => a-b); return { viewer: v, frames: frames.slice(0, 40), byFrame, total: entries.length }; })()`);
    report.eventInfo = { viewer: evInfo.viewer, total: evInfo.total, framesCount: evInfo.frames.length, framesSample: evInfo.frames.slice(0, 12), lastFrames: evInfo.frames.slice(-5) };
    log('EVENTINFO viewer=' + evInfo.viewer + ' total=' + evInfo.total + ' frames=' + JSON.stringify(evInfo.frames.slice(0, 12)));
    // Choose frames that exercise all four recovered sound keys: notification (other player's research),
    // age_up (local age tech 101..103), tech_researched (local non-age tech), tribute (local is owner or sender).
    // Frames and their viewer-local classification are taken from the page's own loaded log entries below.
    const picks = [654, 1119, 1534, 1930, 6744, 6879].filter(f => evInfo.byFrame[f]);
    report.eventPicks = picks;
    report.eventRuns = [];
    for (const F of picks) {
      const times = await H.ev(`(() => { const times = window.__GAME_UI__.state.timeline.frameTimes; return { atF: times[${F}], atBefore: times[${Math.max(0, F - 4)}] }; })()`);
      const preState = await H.ev(`(async () => { await window.__GAME_UI__.api.seekFrame(${Math.max(0, F - 4)}); await new Promise(r => setTimeout(r, 200)); return window.__GAME_UI__.api.getState(); })()`, true);
      const tapCountBefore = (await taps()).length;
      const voiceLogLenBefore = await H.ev(`window.__VOICE__.audio.log.length`);
      const eventsLenBefore = await H.ev(`window.__R37_SFX_EVENTS__.state().log.length`);
      await clickSel('#btn-play');
      let st = null;
      try {
        const reachExpr = 'window.__GAME_UI__.api.getState()';
        st = await H.waitFor(async () => { const s = await H.ev(reachExpr); return s.frame >= F ? s : null; }, 30000, 'reach frame ' + F);
      } catch (e) { st = await H.ev(`window.__GAME_UI__.api.getState()`); report.eventRuns.push({ frame: F, reachError: e.message, state: st }); }
      await sleep(700);
      const st2 = await H.ev(`window.__GAME_UI__.api.getState()`);
      await H.ev(`window.__GAME_UI__.api.pause(); true`);
      const evLog = await H.ev(`window.__R37_SFX_EVENTS__.state()`);
      const vlogNow = await H.ev(`window.__VOICE__.audio.log.slice(${voiceLogLenBefore})`);
      const evLogNow = evLog.log.slice(eventsLenBefore);
      const tapsNow = (await taps()).slice(tapCountBefore);
      const run = { frame: F, logEntries: evInfo.byFrame[F] || [], expectedTimeMs: times.atF, beforeFrame: preState.frame, beforeTimeMs: preState.timeMs, reachedFrame: st2.frame, appearedAtMs: null, expectedDelayMs: times.atF - times.atBefore, sfxEventsState: { armed: evLog.armed, viewer: evLog.viewer, frames: evLog.frames, steps: evLog.steps, seeks: evLog.seeks, skipped: evLog.skipped }, dispatchLog: evLogNow, voiceLog: vlogNow.map(l => ({ status: l.status, ref: l.ref, key: l.key, eventId: l.eventId, name: l.name, via: l.via, channel: l.channel, durationS: l.durationS, contextState: l.contextState })), newTaps: tapsNow };
      report.eventRuns.push(run);
      log('EVENT frame=' + F + ' reached=' + st2.frame + ' dispatch=' + JSON.stringify(evLogNow).slice(0, 400) + ' voice=' + JSON.stringify(run.voiceLog).slice(0, 500) + ' taps=' + JSON.stringify(tapsNow.map(t => ({ id: t.id, from: t.from, sig: t.signalChunks, rmsDb: t.rmsDb && +t.rmsDb.toFixed(2), peak: t.peak && +t.peak.toFixed(4) }))));
    }
    const evRuns = report.eventRuns.filter(r => !r.reachError);
    const dispatched = evRuns.flatMap(r => r.dispatchLog || []);
    const playedOk = evRuns.flatMap(r => (r.voiceLog || []).filter(l => l.status === 'playing'));
    const evTaps = evRuns.flatMap(r => (r.newTaps || []).filter(t => t.signalChunks > 0 && t.rmsDb > -60));
    report.eventSummary = { runs: evRuns.length, dispatches: dispatched.length, voicePlaying: playedOk.length, nonSilentTaps: evTaps.length, keys: [...new Set(dispatched.map(d => d.key))], statuses: [...new Set(dispatched.map(d => d.status))] };
    check('EVENT PLAYBACK: real playback across notification frames dispatches event sounds (status playing)', dispatched.length > 0 && playedOk.length > 0, JSON.stringify(report.eventSummary));
    check('EVENT OUTPUT: event-driven voice plays produce non-silent tapped real output', evTaps.length > 0, JSON.stringify({ nonSilentTaps: evTaps.length, keys: report.eventSummary.keys }));
    // event-key coverage: all four recovered keys must be dispatched by real playback runs, and each played voice
    // must own a tapped non-silent signal (attach the tap to the voice log by time order: each play has its tap).
    const wantKeys = ['?notification', '?age_up', '?tech_researched', '?tribute'];
    const missingKeys = wantKeys.filter(k => !report.eventSummary.keys.includes(k));
    report.eventKeyCoverage = { want: wantKeys, saw: report.eventSummary.keys, missing: missingKeys };
    check('EVENT KEYS: real playback runs cover all four recovered sound keys (notification, age_up, tech_researched, tribute)', missingKeys.length === 0, JSON.stringify(report.eventKeyCoverage));
    // per-run: count dispatched keys vs tapped signals born in the run window (excluding the ?button_ui click sound)
    report.eventRunsDetail = evRuns.map(r => ({ frame: r.frame, logEntries: (r.logEntries || []).map(e => e.branch + ':' + (e.ownerId ?? '') + (e.techId != null ? '/t' + e.techId : '') + (e.senderId != null ? '/s' + e.senderId : '')), dispatchedKeys: (r.dispatchLog || []).map(d => d.key + '@' + d.frame), voicePlays: (r.voiceLog || []).map(v => v.key + ':' + v.status), taps: (r.newTaps || []).map(t => ({ signals: t.signalChunks, rmsDb: t.rmsDb && +t.rmsDb.toFixed(2), peak: t.peak && +t.peak.toFixed(4) })) }));

    // ---- G. 324 candidate WAVs + 4 BGM preview WAVs through a real AudioContext (null sink), chunked ----
    if (mode === 'all') {
      const manifestUrl = LIVE + '/audio/manifest.json';
      const manifest = await (await fetch(manifestUrl)).json();
      const byMedia = new Map();
      let pairs = 0;
      for (const e of manifest.events || []) for (const c of e.candidates || []) { pairs++; if (!byMedia.has(c.wav)) byMedia.set(c.wav, { wav: c.wav, media: c.media_id, events: [], duration_s: c.duration_s, wav_sha256: c.wav_sha256, manifest_rms_dbfs: c.rms_dbfs }); byMedia.get(c.wav).events.push(e.event_id_hex); }
      const list = [...byMedia.values()];
      report.sfxCandidatesMeta = { from: manifestUrl, pairs, distinctWavs: list.length };
      log('SFX CANDIDATES: pairs=' + pairs + ' distinct=' + list.length);
      // one dedicated real AudioContext for the candidate pass; each WAV: fetch -> decodeAudioData -> source -> gain(1) -> destination.
      // The passive tap is created by the instrumented connect(). Each call handles a bounded chunk so a single CDP
      // Runtime.evaluate stays well under the 180 s command timeout; results accumulate in window.__R44_CAND_OUT__.
      const init = await H.ev(`(async () => {
        window.__R44_CAND_OUT__ = [];
        const ctx = new AudioContext(); window.__R44_CAND_CTX__ = ctx;
        if (ctx.state === 'suspended') { try { await ctx.resume(); } catch (e) {} }
        window.__R44_RUN_CANDS__ = async (list) => {
          const ctx = window.__R44_CAND_CTX__; const out = window.__R44_CAND_OUT__;
          for (const c of list) {
            let rec = { wav: c.wav, media: c.media, events: c.events, manifest_duration_s: c.duration_s };
            try {
              const r = await fetch(c.wav); if (!r.ok) { rec.error = 'http ' + r.status; out.push(rec); continue; }
              const raw = await r.arrayBuffer();
              const buf = await ctx.decodeAudioData(raw);
              rec.decodedS = buf.duration; rec.channels = buf.numberOfChannels; rec.sampleRate = buf.sampleRate;
              const src = ctx.createBufferSource(); src.buffer = buf;
              const g = ctx.createGain(); g.gain.value = 1;
              src.connect(g); g.connect(ctx.destination);
              const tapId = window.__R44_INST__.taps.length - 1;
              src.start();
              await new Promise(res => { let done = false; src.onended = () => { if (done) return; done = true; setTimeout(res, 90); }; setTimeout(() => { if (!done) { done = true; res(); } }, Math.ceil(buf.duration * 1000) + 1500); });
              rec.tap = window.__R44_TAP__(tapId); rec.tapId = tapId;
            } catch (e) { rec.error = String(e && e.message || e).slice(0, 200); }
            out.push(rec);
          }
          return { done: out.length, ctxState: ctx.state, ctxTime: ctx.currentTime };
        };
        return { ctxState: ctx.state, sampleRate: ctx.sampleRate, baseLatency: ctx.baseLatency };
      })()`, true);
      report.candCtxInit = init;
      const CHUNK = 14;
      for (let i = 0; i < list.length; i += CHUNK) {
        const chunk = list.slice(i, i + CHUNK);
        let r = null, lastErr = null;
        for (let attempt = 0; attempt < 3 && !r; attempt++) {
          try { r = await H.ev(`window.__R44_RUN_CANDS__(${JSON.stringify(chunk)})`, true); } catch (e) { lastErr = e; log('chunk ' + i + ' attempt ' + attempt + ' failed: ' + e.message); }
        }
        if (!r) { report.candChunkError = { at: i, error: String(lastErr) }; break; }
        log('CAND PROGRESS ' + r.done + '/' + list.length + ' ctxT=' + r.ctxTime.toFixed(2) + ' state=' + r.ctxState);
        const soFar = await H.ev(`window.__R44_CAND_OUT__`);
        fs.writeFileSync(path.join(ROOT, 'results', 'r44rt-cand-progress.json'), JSON.stringify({ done: soFar.length, at: new Date().toISOString(), out: soFar }, null, 1));
      }
      const out = await H.ev(`window.__R44_CAND_OUT__`);
      const ctxEnd = await H.ev(`(() => { const c = window.__R44_CAND_CTX__; return { state: c.state, currentTime: c.currentTime, sampleRate: c.sampleRate }; })()`);
      report.sfxCandidates = { state: { ctxState: ctxEnd.state, ctxTime: ctxEnd.currentTime, sampleRate: ctxEnd.sampleRate }, out };
      const nonSilent = out.filter(r => r.tap && r.tap.signalChunks > 0 && r.tap.rmsDb != null && r.tap.rmsDb > -60 && r.tap.peak > 0);
      const failed = out.filter(r => r.error || !r.tap);
      report.sfxSummary = { distinctWavs: out.length, nonSilent: nonSilent.length, failed: failed.length, ctxEndState: ctxEnd.state, ctxEndTime: ctxEnd.currentTime, errorsSample: failed.slice(0, 5), nonSilentWavs: nonSilent.map(r => r.wav) };
      log('SFX SUMMARY ' + JSON.stringify({ ...report.sfxSummary, nonSilentWavs: undefined }).slice(0, 600));
      check('CANDIDATES (real AudioContext, null sink): 324/324 distinct WAVs, source -> gain 1 -> destination, tapped signal non-silent (RMS > -60 dBFS)', out.length === 324 && nonSilent.length === out.length && failed.length === 0, JSON.stringify({ ...report.sfxSummary, nonSilentWavs: undefined }));

      // 4 BGM preview WAVs of /audio/manifest.json bgm[] (the candidate previews used by audio-test.html; NOT the default path's map loop)
      const bgmMeta = (manifest.bgm || []).map(b => ({ id: b.id, url: b.url, duration_s: b.duration_s, bytes: b.bytes, sha256: b.sha256 }));
      const bgmOut = await H.ev(`(async () => {
        const out = []; const ctx = window.__R44_CAND_CTX__;
        for (const b of ${JSON.stringify(bgmMeta)}) {
          const rec = { id: b.id, url: b.url, manifest_duration_s: b.duration_s };
          try {
            const r = await fetch(b.url); const raw = await r.arrayBuffer();
            const buf = await ctx.decodeAudioData(raw);
            rec.decodedS = buf.duration; rec.channels = buf.numberOfChannels; rec.sampleRate = buf.sampleRate;
            const src = ctx.createBufferSource(); src.buffer = buf;
            const g = ctx.createGain(); g.gain.value = 1;
            src.connect(g); g.connect(ctx.destination);
            const tapId = window.__R44_INST__.taps.length - 1;
            src.start(0, 0, 2.5);
            await new Promise(res => { let done = false; src.onended = () => { if (done) return; done = true; setTimeout(res, 150); }; setTimeout(() => { if (!done) { done = true; res(); } }, 6000); });
            rec.tap = window.__R44_TAP__(tapId);
            try { src.stop(); } catch (e) {}
          } catch (e) { rec.error = String(e && e.message || e).slice(0, 200); }
          out.push(rec);
        }
        return out;
      })()`, true);
      report.bgmPreview = bgmOut;
      const bgmOk = bgmOut.filter(r => r.tap && r.tap.signalChunks > 0 && r.tap.rmsDb != null && r.tap.rmsDb > -60 && r.tap.peak > 0);
      report.bgmSummary = { tracks: bgmOut.length, nonSilent: bgmOk.length, taps: bgmOut.map(r => r.tap ? { id: r.id, chunks: r.tap.chunks, signalChunks: r.tap.signalChunks, rmsDb: r.tap.rmsDb && +r.tap.rmsDb.toFixed(2), peak: r.tap.peak && +r.tap.peak.toFixed(4), firstAt: r.tap.firstAt, lastAt: r.tap.lastAt } : { id: r.id, error: r.error }) };
      log('BGM PREVIEW SUMMARY ' + JSON.stringify(report.bgmSummary).slice(0, 700));
      check('BGM PREVIEWS (real AudioContext, null sink, 2.5 s from 0 s, gain 1): 4/4 candidate preview WAVs tapped non-silent', bgmOut.length === 4 && bgmOk.length === 4, JSON.stringify(report.bgmSummary));
    }

    // ---- H. default path network hygiene (must hold in both core and all modes) ----
    {
      const resp = (report.network && report.network.responses) || [];
      const sfx = resp.filter(r => /\/audio\/sfx\//.test(r.url));
      const aw = resp.filter(r => /\/audio-web\//.test(r.url));
      const voice = resp.filter(r => /\/audio\/voice\//.test(r.url));
      const music = resp.filter(r => /\/audio\/music\//.test(r.url));
      report.networkSummary = { total: resp.length, sfx: sfx.length, audioWeb: aw.length, voice: voice.length, music: music.length, failures: (report.network.failures || []).length,
        voiceFiles: [...new Set(voice.map(r => r.url.split('/').pop()))], musicFiles: [...new Set(music.map(r => r.url.split('/').pop()))] };
      log('NETWORK ' + JSON.stringify(report.networkSummary));
      check('DEFAULT NETWORK: default path itself requests no candidate SFX WAV and no preview BGM (core run)', sfx.length === 0 && aw.length === 0, JSON.stringify(report.networkSummary));
      check('DEFAULT NETWORK: default path fetched the map music FLAC and the voice files', music.length >= 1 && voice.length >= 1, JSON.stringify({ music: report.networkSummary.musicFiles, voice: report.networkSummary.voiceFiles }));
    }

    report.elapsedMs = Date.now() - tStart;
    report.ok = report.checks.every(c => c.ok);
    fs.writeFileSync(path.join(ROOT, 'results', outName + '.json'), JSON.stringify(report, null, 1));
    log('WROTE results/' + outName + '.json checks PASS=' + report.checks.filter(c => c.ok).length + '/' + report.checks.length + ' elapsedMs=' + report.elapsedMs);
  } catch (e) {
    report.fatal = String(e && e.stack || e);
    report.ok = false;
    console.error('FATAL', report.fatal);
    try { fs.writeFileSync(path.join(ROOT, 'results', outName + '.json'), JSON.stringify(report, null, 1)); } catch (_) {}
  } finally {
    try { if (H) await H.close(); } catch (e) { log('close error ' + e.message); }
    try { if (SRV) await SRV.close(); } catch (e) { log('snapshot server close error ' + e.message); }
    try { if (release) release(); } catch (e) { log('lock release error ' + e.message); }
    try { logS.end(); } catch (_) {}
  }
}
main().then(() => process.exit(0)).catch((e) => { console.error(e); process.exit(1); });
