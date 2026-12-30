// Analyze probe-optin-*.json: compare L0/L1/L2 legacy preview behavior and verify L3 (?audio=1) / L4 (runtime opt-in).
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(HERE, '..');
const EVID = path.join(WORK, 'evidence');
const read = (n) => JSON.parse(fs.readFileSync(path.join(EVID, n), 'utf8'));
const NAMES = ['L0_baseline_default', 'L1_candidate_default', 'L2_candidate_audio0', 'L3_candidate_audio1', 'L4_candidate_runtime_on'];
const results = read('probe-optin-results.json');
const GATED = new Set(results.gatedMediaIds.map((s) => s.toLowerCase()));
const round = (v, d = 2) => (typeof v === 'number' && Number.isFinite(v) ? Math.round(v * 10 ** d) / 10 ** d : v);
const uniq = (arr) => [...new Set(arr)];
const mean = (a) => (a.length ? a.reduce((s, v) => s + v, 0) / a.length : null);
const sum = (a) => a.reduce((s, v) => s + v, 0);

function reqSummary(reqs) {
  const paths = reqs.map((r) => { try { return new URL(r.url).pathname; } catch (_) { return r.url; } });
  const sfx = uniq(paths.filter((p) => p.startsWith('/audio/sfx/')));
  const audioWeb = uniq(paths.filter((p) => p.startsWith('/audio-web/')));
  const other = uniq(paths.filter((p) => !p.startsWith('/audio/sfx/') && !p.startsWith('/audio-web/')));
  const sfxIds = sfx.map((p) => p.replace(/^\/audio\/sfx\//, '').replace(/\.wav$/, '').toLowerCase());
  return {
    total: reqs.length,
    realtimeAudioJs: paths.filter((p) => p === '/realtime-audio.js').length,
    planJson: paths.filter((p) => p === '/realtime/audio-plan.json').length,
    sfxCount: sfx.length, sfx, audioWeb, otherCount: other.length, otherInteresting: other.filter((x) => !/^\/(assetpack|renderpack|ui|uifonts|data|api|app|favicon|audio\/|render-)/.test(x)),
    sfxAllGated: sfxIds.every((id) => GATED.has(id)),
    sfxUngated: sfxIds.filter((id) => !GATED.has(id)),
    failed: reqs.filter((r) => r.status >= 400).map((r) => ({ path: (() => { try { return new URL(r.url).pathname; } catch (_) { return r.url; } })(), status: r.status })),
  };
}

function rtSlim(rt) {
  if (!rt) return null;
  return {
    mode: rt.mode, optIn: rt.optIn, enabled: rt.enabled, ownsMusic: rt.ownsMusic, mounted: rt.mounted, gesture: rt.gesture,
    loadState: rt.loadState, loadError: rt.loadError, ctx: rt.ctx, nTrig: rt.nTrig, stats: rt.stats,
    bgm: rt.bgm, activeVoices: rt.activeVoices, errors: rt.errors, plan: rt.plan, musicOn: rt.musicOn, only: rt.only, planUrl: rt.planUrl,
  };
}

function legacySummary(ev) {
  const C = Object.fromEntries(ev.taken.cols.map((c, i) => [c, i]));
  const S = ev.taken.samples;
  const playing = S.filter((s) => s[C.musicPlaying] === 1);
  const f = playing[0], l = playing[playing.length - 1];
  const deltas = playing.map((s) => (typeof s[C.targetFileS] === 'number' && typeof s[C.currentTime] === 'number' && s[C.src] ? s[C.targetFileS] - s[C.currentTime] : null)).filter((v) => v !== null);
  const absDeltas = deltas.map((v) => Math.abs(v));
  const playWall = f && l ? l[C.wallMs] - f[C.wallMs] : null;
  const playWorld = f && l ? l[C.timeMs] - f[C.timeMs] : null;
  const playAudio = f && l ? l[C.currentTime] - f[C.currentTime] : null;
  const w = ev.stEnd;
  return {
    name: ev.name, url: ev.url, readyMs: ev.readyMs,
    w4Type: w.w4Type, w4Version: w.w4Version, apiHasRealtime: w.apiHasRealtime, apiHasRuntimeEnable: w.apiHasRuntimeEnable,
    musicKeys0: ev.st0.musicKeys, musicKeysSeek: ev.stSeek.musicKeys, musicKeysEnd: w.musicKeys,
    musicKeysEqual: JSON.stringify(ev.st0.musicKeys) === JSON.stringify(w.musicKeys),
    hasRealtimeKeyInMusicState: ev.st0.musicKeys.includes('realtime') || w.musicKeys.includes('realtime'),
    rt0: rtSlim(ev.st0.rt), rtEnd: rtSlim(w.rt), ac0: ev.st0.ac, acEnd: w.ac,
    sampleCount: S.length, playingSamples: playing.length,
    playingFirst: f ? { wallMs: f[C.wallMs], frame: f[C.frame], timeMs: f[C.timeMs], musicPlaying: f[C.musicPlaying], currentTime: f[C.currentTime], targetFileS: f[C.targetFileS], track: f[C.track], currentTrack: f[C.currentTrack], src: f[C.src], plays: f[C.plays], tries: f[C.seeks], switches: f[C.switches], paused: f[C.paused], readyState: f[C.readyState], networkState: f[C.networkState], userGesture: f[C.userGesture], hasRealtimeKey: f[C.hasRealtimeKey] } : null,
    playingLast: l ? { wallMs: l[C.wallMs], frame: l[C.frame], timeMs: l[C.timeMs], currentTime: l[C.currentTime], targetFileS: l[C.targetFileS], track: l[C.track], src: l[C.src], plays: l[C.plays], readyState: l[C.readyState], hasRealtimeKey: l[C.hasRealtimeKey] } : null,
    playingUniq: {
      srcs: uniq(playing.map((s) => s[C.src])), tracks: uniq(playing.map((s) => s[C.track])), currentTracks: uniq(playing.map((s) => s[C.currentTrack])),
      paused: uniq(playing.map((s) => s[C.paused])), readyState: uniq(playing.map((s) => s[C.readyState])), networkState: uniq(playing.map((s) => s[C.networkState])),
      plays: uniq(playing.map((s) => s[C.plays])), switches: uniq(playing.map((s) => s[C.switches])), userGesture: uniq(playing.map((s) => s[C.userGesture])),
      hasRealtimeKey: uniq(playing.map((s) => s[C.hasRealtimeKey])), acCreated: uniq(playing.map((s) => s[C.acCreated])), acResumed: uniq(playing.map((s) => s[C.acResumed])),
      ctxState: uniq(playing.map((s) => s[C.ctxState])), rms: uniq(playing.map((s) => s[C.rmsDbfs])), activeVoices: uniq(playing.map((s) => s[C.activeVoices])), scheduled: uniq(playing.map((s) => s[C.scheduled])),
      seeksRange: [Math.min(...playing.map((s) => s[C.seeks] || 0)), Math.max(...playing.map((s) => s[C.seeks] || 0))],
    },
    playRate: {
      playWallS: playWall ? round(playWall / 1000, 3) : null, playWorldS: playWorld ? round(playWorld / 1000, 3) : null, playAudioS: playAudio ? round(playAudio / 1000, 3) : null,
      worldPerWall: playWall ? round(playWorld / playWall, 4) : null, audioPerWall: playWall ? round(playAudio / playWall, 4) : null,
    },
    audioVsTargetS: {
      n: deltas.length, mean: round(mean(deltas), 4), min: round(Math.min(...deltas), 4), max: round(Math.max(...deltas), 4),
      absMean: round(mean(absDeltas), 4), absMax: round(Math.max(...absDeltas), 4), fracWithin60ms: round(absDeltas.filter((v) => v <= 0.06).length / absDeltas.length, 3),
    },
    stSeekMusic: ev.stSeek.music, stEndMusic: w.music,
    requests: reqSummary(ev.requests),
    console: { console: ev.console.length, exceptions: ev.exceptions.length, logEntries: ev.logEntries.map((e) => ({ level: e.level, text: String(e.text).slice(0, 140), url: String(e.url || '').slice(0, 100) })), failed: ev.failedRequests.slice(0, 12) },
  };
}

function engineSummary(ev) {
  const C = Object.fromEntries(ev.taken.cols.map((c, i) => [c, i]));
  const S = ev.taken.samples;
  const clickIdx = (() => { const m = (ev.taken.marks || []).find((x) => x[0] === 'clickedPlay'); return m ? m[2] : 0; })();
  const after = S.slice(clickIdx);
  const run = S.filter((s) => s[C.ctxState] === 'running' && typeof s[C.ctxMs] === 'number' && typeof s[C.wallMs] === 'number');
  const runAfter = run.filter((s) => s[C.wallMs] >= (S[clickIdx] ? S[clickIdx][C.wallMs] : -1));
  let slope = null, driftAbsMax = null, driftSamples = null;
  if (runAfter.length > 2) {
    const a = runAfter[0], b = runAfter[runAfter.length - 1];
    const dW = b[C.wallMs] - a[C.wallMs], dC = b[C.ctxMs] - a[C.ctxMs];
    slope = dC / dW;
    const drifts = runAfter.map((s) => s[C.ctxMs] - a[C.ctxMs] - (s[C.wallMs] - a[C.wallMs]));
    driftAbsMax = Math.max(...drifts.map(Math.abs)); driftSamples = drifts.length;
  }
  // world vs ctx slope (engine world clock)
  let worldSlope = null, worldDriftAbsMax = null;
  if (runAfter.length > 2) {
    const a = runAfter[0], b = runAfter[runAfter.length - 1];
    worldSlope = (b[C.worldMs] - a[C.worldMs]) / (b[C.ctxMs] - a[C.ctxMs]);
    const drifts = runAfter.map((s) => s[C.worldMs] - a[C.worldMs] - (s[C.ctxMs] - a[C.ctxMs]));
    worldDriftAbsMax = Math.max(...drifts.map(Math.abs));
  }
  const rmsRun = runAfter.filter((s) => typeof s[C.rmsDbfs] === 'number').map((s) => s[C.rmsDbfs]);
  const linAvg = rmsRun.length ? mean(rmsRun.map((d) => 10 ** (d / 10))) : null;
  const runAfter2 = S.slice(clickIdx).filter((s) => s[C.ctxState] === 'running');
  const activeVoices = S.map((s) => s[C.activeVoices]).filter((v) => typeof v === 'number');
  const bgmTracks = uniq(S.map((s) => s[C.bgmTrack]).filter((v) => v));
  const last = S[S.length - 1];
  const w = ev.stEnd;
  return {
    name: ev.name, url: ev.url, readyMs: ev.readyMs, waitLoadMs: ev.waitLoadMs ?? null,
    w4Type: w.w4Type, w4Version: w.w4Version, apiHasRealtime: w.apiHasRealtime, apiHasRuntimeEnable: w.apiHasRuntimeEnable,
    enableReturn: ev.enableReturn ?? null,
    st0: { frame: ev.st0.frame, rt: rtSlim(ev.st0.rt), ac: ev.st0.ac },
    stBeforeEnable: ev.stBeforeEnable ? { frame: ev.stBeforeEnable.frame, timeMs: ev.stBeforeEnable.timeMs, rt: rtSlim(ev.stBeforeEnable.rt), ac: ev.stBeforeEnable.ac } : null,
    stLoaded: ev.stLoaded ? { rt: rtSlim(ev.stLoaded.rt), ac: ev.stLoaded.ac } : null,
    stEnabled: ev.stEnabled ? { rt: rtSlim(ev.stEnabled.rt), ac: ev.stEnabled.ac } : null,
    stSeek: { frame: ev.stSeek.frame, timeMs: ev.stSeek.timeMs, rt: rtSlim(ev.stSeek.rt), ac: ev.stSeek.ac },
    stEnd: { frame: w.frame, timeMs: w.timeMs, playing: w.playing, rt: rtSlim(w.rt), ac: w.ac, rtProbe: w.rtProbe, music: w.music, musicKeys: w.musicKeys },
    samples: { total: S.length, afterClick: after.length, ctxRunningAfterClick: runAfter2.length, ctxRunningTotal: run.length },
    clock: { wallSpanS: runAfter.length > 1 ? round((runAfter[runAfter.length - 1][C.wallMs] - runAfter[0][C.wallMs]) / 1000, 3) : null, slopeCtxPerWall: round(slope, 5), driftAbsMaxMs: round(driftAbsMax, 2), driftSamples, worldPerCtx: round(worldSlope, 5), worldDriftAbsMaxMs: round(worldDriftAbsMax, 2) },
    rms: { n: rmsRun.length, meanDb: linAvg != null ? round(10 * Math.log10(linAvg), 2) : null, maxDb: rmsRun.length ? round(Math.max(...rmsRun), 2) : null, minDb: rmsRun.length ? round(Math.min(...rmsRun), 2) : null, soundingFracAbove60: rmsRun.length ? round(rmsRun.filter((d) => d > -60).length / rmsRun.length, 3) : null, fracAbove70: rmsRun.length ? round(rmsRun.filter((d) => d > -70).length / rmsRun.length, 3) : null },
    voices: { maxSeen: activeVoices.length ? Math.max(...activeVoices) : null },
    bgmTracks, lastSample: last ? { wallMs: last[C.wallMs], frame: last[C.frame], timeMs: last[C.timeMs], ctxState: last[C.ctxState], ctxMs: last[C.ctxMs], worldMs: last[C.worldMs], rmsDbfs: last[C.rmsDbfs], activeVoices: last[C.activeVoices], bgmTrack: last[C.bgmTrack], scheduled: last[C.scheduled], droppedLate: last[C.droppedLate], droppedCap: last[C.droppedCap], throttled: last[C.throttled], kept: last[C.kept], musicPlaying: last[C.musicPlaying], currentTime: last[C.currentTime], paused: last[C.paused], src: last[C.src], hasRealtimeKey: last[C.hasRealtimeKey] } : null,
    requests: reqSummary(ev.requests),
    console: { console: ev.console.length, exceptions: ev.exceptions.length, logEntries: ev.logEntries.map((e) => ({ level: e.level, text: String(e.text).slice(0, 140), url: String(e.url || '').slice(0, 100) })), failed: ev.failedRequests.slice(0, 12) },
  };
}

const summary = { generatedAt: new Date().toISOString(), acts: {} };
for (const n of NAMES) {
  const ev = read('probe-optin-' + n + '.json');
  const isLegacy = ev.kind === 'legacy';
  summary.acts[n] = isLegacy ? legacySummary(ev) : engineSummary(ev);
}
const con = read('probe-optin-console.json');
summary.consoleAll = { console: con.console, exceptions: con.exceptions, logEntries: con.logEntries, failedRequests: con.failedRequests };
fs.writeFileSync(path.join(EVID, 'probe-optin-summary.json'), JSON.stringify(summary, null, 1) + '\n');

// ---- compact printout ----
const L = (o) => console.log(JSON.stringify(o));
for (const n of ['L0_baseline_default', 'L1_candidate_default', 'L2_candidate_audio0']) {
  const a = summary.acts[n];
  L({ act: n, url: a.url, w4Type: a.w4Type, w4Version: a.w4Version, apiHasRealtime: a.apiHasRealtime, hasRealtimeKeyInMusicState: a.hasRealtimeKeyInMusicState, musicKeysEqual: a.musicKeysEqual, musicKeys: a.musicKeysEnd.join(','), rt0: a.rt0 && { mode: a.rt0.mode, enabled: a.rt0.enabled, ownsMusic: a.rt0.ownsMusic, loadState: a.rt0.loadState, ctx: a.rt0.ctx, stats: a.rt0.stats, nTrig: a.rt0.nTrig }, rtEnd: a.rtEnd && { mode: a.rtEnd.mode, loadState: a.rtEnd.loadState, ctx: a.rtEnd.ctx }, ac0: a.ac0, acEnd: a.acEnd });
  L({ act: n, playingSamples: a.playingSamples, playingUniq: a.playingUniq, playRate: a.playRate, audioVsTargetS: a.audioVsTargetS, playingFirst: a.playingFirst, playingLast: a.playingLast });
  L({ act: n, realtimeAudioJs: a.requests.realtimeAudioJs, planJson: a.requests.planJson, sfxCount: a.requests.sfxCount, sfx: a.requests.sfx, audioWeb: a.requests.audioWeb, otherCount: a.requests.otherCount, otherInteresting: a.requests.otherInteresting, failed: a.requests.failed, console: a.console });
  L({ act: n, stSeekMusic: { frame: null, music: a.stSeekMusic }, stEndMusic: a.stEndMusic });
}
for (const n of ['L3_candidate_audio1', 'L4_candidate_runtime_on']) {
  const a = summary.acts[n];
  L({ act: n, url: a.url, w4Type: a.w4Type, w4Version: a.w4Version, apiHasRealtime: a.apiHasRealtime, apiHasRuntimeEnable: a.apiHasRuntimeEnable, enableReturn: a.enableReturn, readyMs: a.readyMs, waitLoadMs: a.waitLoadMs });
  L({ act: n, st0: a.st0, stBeforeEnable: a.stBeforeEnable, stLoaded: a.stLoaded && { rt: a.stLoaded.rt, ac: a.stLoaded.ac }, stEnabled: a.stEnabled && { rt: a.stEnabled.rt, ac: a.stEnabled.ac } });
  L({ act: n, stSeek: { frame: a.stSeek.frame, timeMs: a.stSeek.timeMs, rt: { mode: a.stSeek.rt.mode, loadState: a.stSeek.rt.loadState, ctx: a.stSeek.rt.ctx, stats: a.stSeek.rt.stats }, ac: a.stSeek.ac } });
  L({ act: n, stEnd: { frame: a.stEnd.frame, timeMs: a.stEnd.timeMs, playing: a.stEnd.playing, rt: { mode: a.stEnd.rt.mode, optIn: a.stEnd.rt.optIn, enabled: a.stEnd.rt.enabled, ownsMusic: a.stEnd.rt.ownsMusic, mounted: a.stEnd.rt.mounted, gesture: a.stEnd.rt.gesture, loadState: a.stEnd.rt.loadState, loadError: a.stEnd.rt.loadError, ctx: a.stEnd.rt.ctx, nTrig: a.stEnd.rt.nTrig, stats: a.stEnd.rt.stats, bgm: a.stEnd.rt.bgm, activeVoices: a.stEnd.rt.activeVoices, errors: a.stEnd.rt.errors, plan: a.stEnd.rt.plan, musicOn: a.stEnd.rt.musicOn }, ac: a.stEnd.ac, rtProbe: a.stEnd.rtProbe, music: a.stEnd.music } });
  L({ act: n, samples: a.samples, clock: a.clock, rms: a.rms, voices: a.voices, bgmTracks: a.bgmTracks, lastSample: a.lastSample });
  L({ act: n, realtimeAudioJs: a.requests.realtimeAudioJs, planJson: a.requests.planJson, sfxCount: a.requests.sfxCount, sfx: a.requests.sfx, audioWeb: a.requests.audioWeb, otherCount: a.requests.otherCount, otherInteresting: a.requests.otherInteresting, failed: a.requests.failed, console: a.console });
}
L({ consoleAll: { console: summary.consoleAll.console.length, exceptions: summary.consoleAll.exceptions.length, logEntries: summary.consoleAll.logEntries.map((e) => ({ level: e.level, text: e.text, url: e.url })), failedRequests: summary.consoleAll.failedRequests.slice(0, 30) } });
