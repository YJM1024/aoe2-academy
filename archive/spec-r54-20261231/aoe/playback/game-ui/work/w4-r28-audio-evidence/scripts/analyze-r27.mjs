// W4-R27 analysis: read work/w4-r27-audio/evidence/r27-*.json and produce r27-numbers.json + a readable
// console table. Pure numeric/instrument evidence from headless Chrome (--disable-audio-output => null sink).
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(HERE, '..');
const EV = path.join(WORK, 'evidence');
const P = (process.env.W4_EV_PREFIX || 'r27-');
const read = (n) => JSON.parse(fs.readFileSync(path.join(EV, P + n + '.json'), 'utf8'));

function rmsStats(samples, cols) {
  const iR = cols.indexOf('rmsDbfs');
  const vals = samples.map((s) => s[iR]).filter((v) => typeof v === 'number' && isFinite(v));
  const heard = vals.filter((v) => v > -60); // "signal" threshold, same convention as R25 report
  const mean = (a) => a.length ? a.reduce((x, y) => x + y, 0) / a.length : null;
  const r1 = (v) => v == null ? null : Math.round(v * 100) / 100;
  return { n: vals.length, signalSamples: heard.length, meanDbfs: r1(mean(heard)), minDbfs: heard.length ? r1(Math.min(...heard)) : null, maxDbfs: heard.length ? r1(Math.max(...heard)) : null, meanAll: r1(mean(vals.filter((v) => v > -180))) };
}

function act(code) {
  const ev = read(code);
  const cols = ev.taken ? ev.taken.cols : (ev.acts ? Object.values(ev.acts)[0].taken.cols : null);
  return { ev, cols };
}

function summarizeSimple(code) {
  const { ev, cols } = act(code);
  const S = ev.taken.samples;
  const iState = cols.indexOf('ctxState'), iPlay = cols.indexOf('playing'), iMs = cols.indexOf('ctxMs'), iRms = cols.indexOf('rmsDbfs');
  const running = S.filter((s) => s[iState] === 'running');
  const playing = S.filter((s) => s[iPlay] === 1);
  const playingRunning = playing.filter((s) => s[iState] === 'running');
  const ctxMs = S.map((s) => s[iMs]).filter((v) => typeof v === 'number');
  const stEnd = ev.stEnd || {}, stFinal = ev.stFinal || {};
  const rt = stEnd.rt || stFinal.rt || null;
  const req = (ev.requests || []).map((r) => r.url);
  const audioReq = req.filter((u) => /audio-plan|audio-build-summary|\/audio\/sfx\/|realtime-audio\.js|audio-web\//.test(u));
  const reqByKind = {
    plan: req.filter((u) => /audio-plan\.json/.test(u)).length,
    sfx: req.filter((u) => /\/audio\/sfx\//.test(u)).length,
    audioWeb: req.filter((u) => /\/audio-web\//.test(u)).length,
    engineJs: req.filter((u) => /realtime-audio\.js/.test(u)).length,
  };
  const failed = ev.failedRequests || [];
  return {
    url: ev.url, readyMs: ev.readyMs ?? null, loadWall: ev.loadWall ?? null, waitLoadMs: ev.waitLoadMs ?? null,
    samples: S.length, runningSamples: running.length, playingSamples: playing.length, playingRunningSamples: playingRunning.length,
    ctxMsRange: ctxMs.length ? [Math.round(Math.min(...ctxMs)), Math.round(Math.max(...ctxMs))] : null,
    rms: rmsStats(S, cols),
    rmsPlayingRunning: rmsStats(playingRunning, cols),
    rt: rt ? {
      version: rt.version, mode: rt.mode, ownsMusic: rt.ownsMusic, enabled: rt.enabled, loadState: rt.loadState,
      ctx: rt.ctx ? { state: rt.ctx.state, sampleRate: rt.ctx.sampleRate } : null,
      stats: rt.stats, bgm: rt.bgm ? { trackId: rt.bgm.trackId, paused: rt.bgm.paused, loaded: rt.bgm.loaded } : null,
      maxVoicesSeen: rt.maxVoicesSeen, activeVoices: rt.activeVoices, dropsTotal: rt.dropsTotal,
    } : null,
    music: stFinal.music ? { paused: stFinal.music.paused, currentTime: stFinal.music.currentTime, src: stFinal.music.src, plays: stFinal.music.plays, track: stFinal.music.track, realtime: stFinal.music.realtime || null } : null,
    musicKeys: stFinal.musicKeys || [],
    ac: stFinal.ac || null,
    w4Type: stFinal.w4Type ?? 'undefined', w4Version: stFinal.w4Version ?? null,
    apiHasRealtime: stFinal.apiHasRealtime ?? null,
    reqTotal: req.length, audioReq: audioReq.length, reqByKind,
    failedReq: failed.map((f) => (f.url || '') + ' ' + (f.status || f.errorText)),
    exceptions: (ev.exceptions || []).map((e) => (e.desc || e.text || '').slice(0, 200)),
    consoleWarns: (ev.console || []).filter((c) => c.type === 'warning' || c.type === 'error').map((c) => c.text.slice(0, 200)).slice(0, 12),
  };
}

function summarizeA6() {
  const ev = read('A6_promote_tracks_ABCD');
  const out = {};
  for (const [id, a] of Object.entries(ev.acts)) {
    const cols = a.taken.cols, S = a.taken.samples;
    const iPlay = cols.indexOf('playing'), iRms = cols.indexOf('rmsDbfs'), iState = cols.indexOf('ctxState'), iBgm = cols.indexOf('bgmTrack'), iActive = cols.indexOf('activeVoices');
    const playing = S.filter((s) => s[iPlay] === 1);
    const pr = playing.filter((s) => s[iState] === 'running');
    const bgmTracks = [...new Set(playing.map((s) => s[iBgm]).filter(Boolean))];
    const afterPauseIdx = cols.indexOf('playing');
    out[id] = {
      frame: a.frame, url: a.url,
      samples: S.length, playingSamples: playing.length, playingRunningSamples: pr.length,
      rmsPlayingRunning: rmsStats(pr, cols),
      bgmTracksSeenWhilePlaying: bgmTracks,
      maxActiveVoicesPlaying: Math.max(...playing.map((s) => s[iActive] ?? 0)),
      rtEnd: a.stEnd.rt ? { version: a.stEnd.rt.version, mode: a.stEnd.rt.mode, loadState: a.stEnd.rt.loadState, bgm: a.stEnd.rt.bgm ? { trackId: a.stEnd.rt.bgm.trackId, paused: a.stEnd.rt.bgm.paused } : null, stats: a.stEnd.rt.stats, maxVoicesSeen: a.stEnd.rt.maxVoicesSeen, activeVoices: a.stEnd.rt.activeVoices, dropsTotal: a.stEnd.rt.dropsTotal } : null,
      ctx: a.stEnd.rt && a.stEnd.rt.ctx ? { state: a.stEnd.rt.ctx.state } : null,
    };
  }
  return out;
}

function summarizeLazy() {
  const boot = read('A8_promote_lazy_boot');
  const eager = read('A8_promote_eager_boot');
  const pick = (ev) => ({
    url: ev.url, readyMs: ev.readyMs, loadWall: ev.loadWall, waitLoadMs: ev.waitLoadMs,
    loadState: ev.stLazyBoot?.rt?.loadState ?? ev.stEagerBoot?.rt?.loadState,
    mode: ev.stLazyBoot?.rt?.mode ?? ev.stEagerBoot?.rt?.mode,
    load: ev.stLazyBoot?.rt?.load ?? ev.stEagerBoot?.rt?.load,
    bgmLoadMode: ev.stLazyBoot?.rt?.cfg?.bgmLoadMode ?? ev.stEagerBoot?.rt?.cfg?.bgmLoadMode,
    reqAudioWeb: (ev.requests || []).filter((r) => /\/audio-web\//.test(r.url)).length,
    reqSfx: (ev.requests || []).filter((r) => /\/audio\/sfx\//.test(r.url)).length,
    reqPlan: (ev.requests || []).filter((r) => /audio-plan/.test(r.url)).length,
    failedReq: (ev.failedRequests || []).map((f) => (f.url || '') + ' ' + (f.status || f.errorText)),
    exceptions: (ev.exceptions || []).map((e) => (e.desc || e.text || '').slice(0, 200)),
  });
  return { lazy: pick(boot), eager: pick(eager) };
}

const codes = ['A0_control_default', 'A1_legacy_candidate_default', 'A2_legacy_candidate_audio1', 'A3_promote_default_pregesture', 'A4_promote_default_mix_C', 'A5_promote_pause_seek_resume', 'A7_promote_audio0'];
const out = { generatedAt: new Date().toISOString(), evidencePrefix: P, acts: {} };
for (const c of codes) {
  try { out.acts[c] = summarizeSimple(c); } catch (e) { out.acts[c] = { error: String(e) }; }
}
try { out.A6 = summarizeA6(); } catch (e) { out.A6 = { error: String(e) }; }
try { out.A8 = summarizeLazy(); } catch (e) { out.A8 = { error: String(e) }; }
fs.writeFileSync(path.join(WORK, 'evidence', P + 'numbers.json'), JSON.stringify(out, null, 1) + '\n');

// console table
for (const [k, v] of Object.entries(out.acts)) {
  if (v.error) { console.log(k, 'ERROR', v.error); continue; }
  console.log(k, '| mode', v.rt?.mode ?? '-', '| load', v.rt?.loadState ?? '-', '| ctx', v.rt?.ctx?.state ?? '-', '| running', v.runningSamples, '| playing/running', v.playingRunningSamples,
    '| rms(play-run)', v.rmsPlayingRunning.meanDbfs, 'min', v.rmsPlayingRunning.minDbfs, 'max', v.rmsPlayingRunning.maxDbfs, 'sig', v.rmsPlayingRunning.signalSamples,
    '| ac', JSON.stringify(v.ac), '| audioReq', JSON.stringify(v.reqByKind), '| w4', v.w4Type, v.w4Version, '| rtKeys', v.musicKeys.includes('realtime') ? 'realtime✓' : 'realtime✗',
    '| legacy', v.music ? (v.music.src || '') + ' paused=' + v.music.paused + ' t=' + v.music.currentTime : '-');
}
for (const [id, v] of Object.entries(out.A6)) {
  console.log('A6_' + id, '| rms', v.rmsPlayingRunning.meanDbfs, 'min', v.rmsPlayingRunning.minDbfs, 'max', v.rmsPlayingRunning.maxDbfs, 'sig', v.rmsPlayingRunning.signalSamples,
    '| bgm', JSON.stringify(v.bgmTracksSeenWhilePlaying), '| maxActive', v.maxActiveVoicesPlaying, '| stats', JSON.stringify(v.rtEnd?.stats), '| drops', v.rtEnd?.dropsTotal, '| ctx', v.ctx?.state);
}
console.log('A8 lazy', JSON.stringify({ mode: out.A8.lazy.mode, loadState: out.A8.lazy.loadState, bgmLoadMode: out.A8.lazy.bgmLoadMode, load: out.A8.lazy.load, reqAudioWeb: out.A8.lazy.reqAudioWeb, reqSfx: out.A8.lazy.reqSfx, reqPlan: out.A8.lazy.reqPlan, readyMs: out.A8.lazy.readyMs, waitLoadMs: out.A8.lazy.waitLoadMs }));
console.log('A8 eager', JSON.stringify({ mode: out.A8.eager.mode, loadState: out.A8.eager.loadState, bgmLoadMode: out.A8.eager.bgmLoadMode, load: out.A8.eager.load, reqAudioWeb: out.A8.eager.reqAudioWeb, reqSfx: out.A8.eager.reqSfx, reqPlan: out.A8.eager.reqPlan, readyMs: out.A8.eager.readyMs, waitLoadMs: out.A8.eager.waitLoadMs }));
console.log('wrote', path.join(WORK, 'evidence', P + 'numbers.json'));
