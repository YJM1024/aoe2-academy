#!/usr/bin/env node
// r43-audio-exp1 — unit test for the Exp1 + dB-scaling candidate (audio-music.js / audio-game-music.js /
// audio-volume.js). Imports the candidate modules from --snap (default tmp/snap-cand, else cand/) and the
// delivered baseline modules from public/ for equivalence / difference checks.
// Evidence table: work/r42/audio-evidence/results/exp1-engine-samples.json (static disassembly replay).
// Usage: node scripts/unit_exp1.mjs [--snap <dir>]
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const DIR = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(DIR, '..');
const arg = (name, def) => { const i = process.argv.indexOf('--' + name); return i >= 0 ? process.argv[i + 1] : def; };
const SNAP = path.resolve(arg('snap', process.env.R43_SNAP || (fs.existsSync(path.join(ROOT, 'tmp', 'snap-cand', 'audio-music.js')) ? path.join(ROOT, 'tmp', 'snap-cand') : path.join(ROOT, 'cand'))));
// r43-merge-audio: after promotion public/ already holds the candidate, so allow a frozen pre-promotion baseline
// (--base / R43_BASE) to keep the old-vs-new comparison reproducible; default unchanged (public/).
const BASE = path.resolve(arg('base', process.env.R43_BASE || path.resolve(ROOT, '..', '..', '..', 'public')));
const EV = path.resolve(ROOT, '..', '..', 'r42', 'audio-evidence', 'results', 'exp1-engine-samples.json');
const out = [];
const check = (name, ok, detail = '') => { out.push({ name, ok: !!ok, detail: String(detail).slice(0, 1200) }); console.log((ok ? 'PASS  ' : 'FAIL  ') + name + (ok ? '' : '  [' + String(detail).slice(0, 500) + ']')); return ok; };
const near = (a, b, eps) => typeof a === 'number' && typeof b === 'number' && Math.abs(a - b) <= eps;

const C = await import(pathToFileURL(path.join(SNAP, 'audio-music.js')).href);
const G = await import(pathToFileURL(path.join(SNAP, 'audio-game-music.js')).href);
const V = await import(pathToFileURL(path.join(SNAP, 'audio-volume.js')).href);
const O = await import(pathToFileURL(path.join(BASE, 'audio-music.js')).href + '?base');
const OG = await import(pathToFileURL(path.join(BASE, 'audio-game-music.js')).href + '?base');
const ev = JSON.parse(fs.readFileSync(EV, 'utf8'));
const d45 = C.musicVolumeCurveDb(45);
const rows = (k) => ev.curves[k];

check('exports: db96_3ToDb / curveValueToDb alias / evalRtpPoints / musicVolumeCurveDb / globalVolumeDb still exported', typeof C.db96_3ToDb === 'function' && C.curveValueToDb === C.db96_3ToDb && typeof C.evalRtpPoints === 'function' && typeof C.musicVolumeCurveDb === 'function' && typeof C.globalVolumeDb === 'function');
check('SPEC scaling field: every bus curve is scaling="dB" (checked, no linear-scaling curve exists in audio-music-data.js)', Object.values(C.SPEC.buses).every((b) => b.curves.every((c) => c.scaling === 'dB')) && Object.values(C.SPEC.buses).flatMap((b) => b.curves).length === 9);

// ---- 1. music curve: 10/25/50/75/90/100 % against the evidence table ----
{
  const m = rows('music_3991942870');
  let worstDb = 0, worstY = 0;
  for (const pct of [10, 25, 50, 75, 90, 100]) {
    const r = m.find((x) => x.percent === pct);
    const got = C.musicVolumeCurveDb(pct);
    const evl = C.evalRtpPoints([[0, -1, 'Exp1'], [100, 0, 'Linear']], pct);
    worstDb = Math.max(worstDb, Math.abs(got - r.dB_exact));
    worstY = Math.max(worstY, Math.abs(evl.value - r.raw_y));
    check(`music ${pct}%: curve y=${r.raw_y} (float32 exact) -> dB ${r.dB_exact.toFixed(4)} (got ${got.toFixed(4)}, |diff|=${Math.abs(got - r.dB_exact).toExponential(2)})`, Math.abs(got - r.dB_exact) <= 0.02 && evl.value === r.raw_y, JSON.stringify({ got, r, evl }));
  }
  check('music curve worst |dB - evidence exact| <= 0.02 dB (and float32 y bit-equal)', worstDb <= 0.02 && worstY === 0, JSON.stringify({ worstDb, worstY }));
  check('music interior values: 50% -8.52, 25% -16.12, 75% -3.66, 10% -25.19, 90% -1.36 (rounded 2dp)', [50, 25, 75, 10, 90].map((p) => C.musicVolumeCurveDb(p).toFixed(2)).join(',') === '-8.52,-16.12,-3.66,-25.19,-1.36', [50, 25, 75, 10, 90].map((p) => C.musicVolumeCurveDb(p).toFixed(2)).join(','));
  check('music curve monotonic decreasing with parameter 10..100', [10, 25, 50, 75, 90, 100].every((p, i, a) => i === 0 || C.musicVolumeCurveDb(p) > C.musicVolumeCurveDb(a[i - 1])), [10, 25, 50, 75, 90, 100].map((p) => C.musicVolumeCurveDb(p).toFixed(3)).join(','));
}

// ---- 2. low endpoint -1 -> -96.3 unchanged; 100% -> 0 dB ----
check('music 0%: endpoint -1 keeps the protected -96.3 dB (old == new)', C.musicVolumeCurveDb(0) === -96.3 && O.musicVolumeCurveDb(0) === -96.3);
check('global 0%: endpoint -1 keeps -96.3 dB (old == new)', C.globalVolumeDb(0) === -96.3 && O.globalVolumeDb(0) === -96.3);
check('music 100% -> 0 dB (old == new)', C.musicVolumeCurveDb(100) === 0 && O.musicVolumeCurveDb(100) === 0);
check('global 100% -> 0 dB (old == new)', C.globalVolumeDb(100) === 0 && O.globalVolumeDb(100) === 0);
check('db96_3ToDb direct: -1 -> -96.3, 0 -> 0, -0.5 -> 20log10(0.5) = -6.0206, +0.5 -> -20log10(0.5) = +6.0206', C.db96_3ToDb(-1) === -96.3 && C.db96_3ToDb(0) === 0 && near(C.db96_3ToDb(-0.5), 20 * Math.log10(0.5), 1e-12) && near(C.db96_3ToDb(0.5), -20 * Math.log10(0.5), 1e-12), JSON.stringify([C.db96_3ToDb(-1), C.db96_3ToDb(0), C.db96_3ToDb(-0.5), C.db96_3ToDb(0.5)]));
check('db96_3ToDb still throws outside [-1,1]', (() => { let a = false, b = false; try { C.db96_3ToDb(-1.01); } catch (e) { a = e instanceof RangeError; } try { C.db96_3ToDb(1.01); } catch (e) { b = e instanceof RangeError; } return a && b; })());

// ---- 3. Linear / Constant / other shapes unchanged ----
{
  const LIN = [[0, -1, 'Linear'], [100, 0, 'Linear']];
  for (const x of [0, 25, 50, 75, 100]) {
    const n = C.evalRtpPoints(LIN, x), o = O.evalRtpPoints(LIN, x);
    check(`Linear x=${x}: unchanged (${o.value} -> ${n.value})`, n && o && n.value === o.value && n.shape === o.shape && n.exact === o.exact, JSON.stringify({ n, o }));
  }
  const CON = [[0, -1, 'Constant'], [100, 0, 'Linear']];
  for (const x of [25, 50, 99]) {
    const n = C.evalRtpPoints(CON, x), o = O.evalRtpPoints(CON, x);
    check(`Constant x=${x}: unchanged (value ${n && n.value})`, n && o && n.value === o.value && n.shape === 'Constant' && n.exact === o.exact);
  }
  for (const shape of ['Log1', 'Log3', 'Exp3']) {
    const n = C.evalRtpPoints([[0, -1, shape], [100, 0, 'Linear']], 50), o = O.evalRtpPoints([[0, -1, shape], [100, 0, 'Linear']], 50);
    check(`${shape} interior still refused (null, exact:false)`, n.value === null && n.exact === false && n.shape === shape && JSON.stringify(n) === JSON.stringify(o), JSON.stringify(n));
  }
  check('out-of-range and empty points return null as before', C.evalRtpPoints([[0, -1, 'Exp1'], [100, 0, 'Linear']], 101) === null && C.evalRtpPoints([], 1) === null && C.evalRtpPoints([[0, -1, 'Exp1'], [100, 0, 'Linear']], -1) === null);
}

// ---- 4. global curve (Linear) unchanged at endpoints/interior includes old vs new difference ----
{
  for (const x of [0, 25, 50, 75, 100]) {
    const n = C.globalVolumeDb(x), o = O.globalVolumeDb(x);
    if (x === 0 || x === 100) check(`global ${x}%: unchanged (${o})`, n === o);
    else check(`global ${x}%: follows original log dB (old linear ${o} -> new ${n}; = 20log10(1+(-(1-x/100))))`, near(n, 20 * Math.log10(1 + (-1 + x / 100)), 1e-12) && n !== o, JSON.stringify({ n, o }));
  }
  check('global 50% = -6.0206 dB (was -48.15 with v*96.3)', near(C.globalVolumeDb(50), -6.020599913279624, 1e-12));
}

// ---- 5. UI / sound / voice bus evidence via the generic evaluator ----
{
  // UI 1551306167: 0 -> -0.999 (Exp1), 100 -> 0 (Linear)
  const UI = [[0, -0.999, 'Exp1'], [100, 0, 'Linear']];
  const ui = rows('ui_1551306167');
  for (const pct of [10, 25, 50, 75, 90, 100]) {
    const r = ui.find((x) => x.percent === pct);
    const y = C.evalRtpPoints(UI, pct);
    const db = C.db96_3ToDb(y.value);
    check(`UI bus ${pct}%: y=${y.value} vs evidence ${r.raw_y}; dB ${db.toFixed(4)} vs ${r.dB_exact.toFixed(4)} (|d|=${Math.abs(db - r.dB_exact).toExponential(2)})`, Math.abs(db - r.dB_exact) <= 0.02 && Math.abs(y.value - r.raw_y) <= 1e-6, JSON.stringify({ y, db, r }));
  }
  const y0 = C.evalRtpPoints(UI, 0);
  check('UI bus 0%: endpoint y=-0.999 -> -60.0 dB, NOT the -96.3 music endpoint (no special guard; evidence exact -60.0001)', y0.value === -0.999 && near(C.db96_3ToDb(y0.value), 20 * Math.log10(0.001), 1e-9), JSON.stringify({ y0, db: C.db96_3ToDb(y0.value) }));
  for (const key of ['sound_393239870', 'voice_1534528548']) {
    let w = 0;
    for (const r of rows(key).filter((r) => r.percent > 0 && r.percent < 100)) {
      const y = C.evalRtpPoints([[0, -1, 'Exp1'], [100, 0, 'Linear']], r.percent);
      w = Math.max(w, Math.abs(C.db96_3ToDb(y.value) - r.dB_exact));
    }
    check(`${key}: same Exp1 formula reproduces evidence interiors (worst |dB| diff ${w.toExponential(2)})`, w <= 0.02);
  }
}

// ---- 6. default 100/100 equivalence with the baseline (R42) module ----
{
  const n = C.musicVolumeCurveDb(100), o = O.musicVolumeCurveDb(100);
  const nm = G.mixGains({ music: 100, global: 100 }), om = OG.mixGains({ music: 100, global: 100 });
  check('DEFAULT 100/100: mixGains totalDb/amp identical to baseline R42 (stateDb -2, musicDb 0, masterDb 0)', nm.ok && om.ok && nm.totalDb === om.totalDb && nm.amp === om.amp && nm.musicDb === 0 && nm.masterDb === 0 && nm.stateDb === om.stateDb && nm.totalDb === -2, JSON.stringify({ n, o, nmTotal: nm.totalDb, omTotal: om.totalDb }));
  check('DEFAULT 100/100: bus amp identical to baseline (4 buses + state all identical)', JSON.stringify(nm.buses) === JSON.stringify(om.buses));
  const ng = G.dbToAmp(nm.totalDb), og = OG.dbToAmp(om.totalDb);
  check('DEFAULT 100/100: Web Audio gain value identical (10^(-2/20) = 0.7943282347)', ng === og && near(ng, Math.pow(10, -2 / 20), 1e-15), JSON.stringify({ ng, og }));
  const baseState = new OG.GameMusicAudio({ enabled: false }).state();
  const candState = new G.GameMusicAudio({ enabled: false }).state();
  check('DEFAULT: state().mix { totalDb, amp, stateDb, musicDb, masterDb, buses } identical to baseline', JSON.stringify(candState.mix) === JSON.stringify(baseState.mix) && JSON.stringify(candState.rtpc) === JSON.stringify(baseState.rtpc), JSON.stringify({ baseState: baseState.mix && baseState.mix.totalDb, candState: candState.mix && candState.mix.totalDb }));
  check('old vs new differ only at interior values (old: music 50 null; new: -8.5194)', O.musicVolumeCurveDb(50) === null && near(C.musicVolumeCurveDb(50), -8.519374645445623, 1e-12));
  check('old global 50 -48.15 -> new -6.0206 (linear scaling replaced by original log dB)', O.globalVolumeDb(50) === -48.15 && near(C.globalVolumeDb(50), -6.020599913279624, 1e-12));
}

// ---- 7. audio-game-music.js setRtpc / applied: interiors now applied ----
{
  const gm = new G.GameMusicAudio({ enabled: false });
  let r = gm.setRtpc('music', 45);
  check('setRtpc music 45: applied true, graph true, rtpc.music=45, graphRtpc.music=45, mix.musicDb = curve(45)', r.applied === true && r.graph === true && gm.rtpc.music === 45 && gm.graphRtpc.music === 45 && r.mix.ok === true && r.mix.musicDb === d45 && r.mix.masterDb === 0, JSON.stringify({ r: { applied: r.applied, graph: r.graph, musicDb: r.mix && r.mix.musicDb }, d45 }));
  check('setRtpc music 45: mixGains(45,100) totalDb = -2 + dB(45); state() reports same (no graph yet)', r.mix.totalDb === G.mixGains({ music: 45, global: 100 }).totalDb && gm.state().mix.musicDb === d45 && gm.state().mix.totalDb === Math.round(r.mix.totalDb * 1e6) / 1e6, JSON.stringify({ stateMix: gm.state().mix, totalDb: r.mix.totalDb }));
  r = gm.setRtpc('global', 50);
  check('setRtpc global 50: applied, masterDb -6.0206, totalDb = -2 + dB(45) + dB(50)', r.applied === true && r.mix.masterDb === -6.020599913279624 && r.mix.totalDb === G.mixGains({ music: 45, global: 50 }).totalDb, JSON.stringify(r.mix && { m: r.mix.musicDb, g: r.mix.masterDb, t: r.mix.totalDb }));
  r = gm.setRtpc('music', 100);
  check('setRtpc music back 100: applied, musicDb 0, totalDb = -2 + dB(50)', r.applied === true && r.mix.musicDb === 0 && r.mix.totalDb === G.mixGains({ music: 100, global: 50 }).totalDb);
  r = gm.setRtpc('sound', 30);
  check('setRtpc sound 30: unchanged recorded-only (graph:false, reason no-bus-graph-for-channel)', r.applied === true && r.graph === false && r.reason === 'no-bus-graph-for-channel' && gm.rtpc.sound === 30);
  r = gm.setRtpc('voice', 40);
  check('setRtpc voice 40: unchanged recorded-only', r.applied === true && r.graph === false && gm.rtpc.voice === 40);
  r = gm.setRtpc('narrator', 20);
  check('setRtpc narrator 20: unchanged recorded-only', r.applied === true && r.graph === false && gm.rtpc.narrator === 20);
  check('setRtpc music/global log has rtpc entries (not rtpc-refused) for interiors', gm.log.filter((l) => l.ev === 'rtpc').length >= 4 && gm.log.every((l) => l.ev !== 'rtpc-refused'));
  let threw = false; try { gm.setRtpc('music', 101); } catch (e) { threw = e instanceof RangeError; } check('setRtpc range 0..100 still throws RangeError', threw);
}

// ---- 8. audio-volume.js VolumeState -> real GameMusicAudio -> gain db ----
{
  const gm = new G.GameMusicAudio({ enabled: false });
  const vs = new V.VolumeState({ musicApi: () => gm, persist: null });
  let r = vs.setSlider('MusicVolume', 0.45);
  check('VolumeState.setSlider music 0.45: option 45, rtpc 45, gain.music.applied true, graph true, db = totalDb(45,100)', vs.options.music === 45 && Math.abs(r.rtpcValue - 45) < 1e-9 && r.gain.applied === true && r.gain.graph === true && near(r.gain.db, gm.state().mix.totalDb, 1e-6) && r.gain.reason === undefined, JSON.stringify({ option: r.option, gain: r.gain }));
  check('MusicVolume 45%: engine state musicDb = curve(45) (~' + d45 + ' dB) and totalDb ~' + (G.mixGains({ music: 45, global: 100 }).totalDb).toFixed(4), gm.rtpc.music === 45 && gm.state().mix.musicDb === C.musicVolumeCurveDb(45), JSON.stringify(gm.state().mix.musicDb));
  r = vs.setSlider('MusicVolume', 0.25);
  check('MusicVolume 25%: gain.db ~ -16.1236-2=-18.1236; engine musicDb -16.1236', r.gain.applied === true && near(r.gain.db, C.musicVolumeCurveDb(25) - 2, 1e-12) && near(gm.state().mix.musicDb, -16.123599479677743, 1e-12), JSON.stringify({ db: r.gain.db, musicDb: gm.state().mix.musicDb }));
  for (const [opt, pct] of [[10, 10], [50, 50], [75, 75], [90, 90], [100, 100]]) {
    r = vs.setSlider('MusicVolume', opt / 100);
    check(`MusicVolume ${pct}%: applied true and gain.db within 0.02 of evidence exact dB -2 state`, r.gain.applied === true && Math.abs(r.gain.db - (rows('music_3991942870').find((x) => x.percent === pct).dB_exact - 2)) <= 0.02, JSON.stringify({ db: r.gain.db, option: r.option }));
  }
  r = vs.setSlider('MusicVolume', 0);
  check('MusicVolume 0%: option 0, gain applied true, db = -2 + (-96.3) = -98.3 (endpoint preserved)', vs.options.music === 0 && r.gain.applied === true && near(r.gain.db, -98.3, 1e-9) && gm.state().mix.musicDb === -96.3, JSON.stringify({ gain: r.gain, musicDb: gm.state().mix.musicDb }));
  r = vs.setSlider('SoundVolume', 0.3);
  check('SoundVolume 30%: unchanged recorded-only graph:false (no SFX bus graph)', r.gain.applied === true && r.gain.graph === false && r.gain.reason === 'no-bus-graph-for-channel' && gm.rtpc.sound === 30);
  check('Voice/Narrator: unchanged no-bus-graph-for-channel (no bus graph attached)', vs.setVolume('voice', 0.7).gain.graph === false && vs.setVolume('narrator', 0.2).gain.graph === false && gm.graphRtpc.music === 0, '');
  const vs2 = new V.VolumeState({ musicApi: () => gm, persist: null });
  vs2.applyOptions();
  check('applyOptions default 100: music applied, db = -2.0 (same as baseline default)', vs2.gain.music && vs2.gain.music.applied === true && vs2.gain.music.db === -2 && gm.state().mix.totalDb === -2, JSON.stringify(vs2.gain.music));
}

// ---- 9. browser module surfaces unchanged (wiring) ----
check('candidate modules still expose install artifacts (MUSIC_API, GAME_MUSIC_VERSION, AUDIO_VOLUME_VERSION)', typeof C.MUSIC_API === 'object' && typeof G.GAME_MUSIC_VERSION === 'string' && typeof V.AUDIO_VOLUME_VERSION === 'string' && typeof G.GameMusicAudio === 'function' && typeof V.VolumeState === 'function');

const ok = out.every((c) => c.ok);
fs.mkdirSync(path.join(ROOT, 'results'), { recursive: true });
fs.writeFileSync(path.join(ROOT, 'results', 'unit-exp1-r43.json'), JSON.stringify({ schema: 'r43-audio-exp1-unit/1', generatedAt: new Date().toISOString(), snap: SNAP, evidence: EV, ok, pass: out.filter((c) => c.ok).length, total: out.length, checks: out }, null, 2));
console.log('UNIT', ok ? 'PASS' : 'FAIL', out.filter((c) => c.ok).length + '/' + out.length, 'snap=' + SNAP);
process.exit(ok ? 0 : 1);
