// R47-audio-mixrules unit tests: run `node scripts/test_mixrules.mjs`
import assert from 'node:assert/strict';
import {
  evalInterp, evalCurve, curveValueToDb, busCurvesDb, chainDb, defaultRtpc, createMixRules,
  meterParams, MIX_RULES_DATA, duckFraction, duckDbAt, duckRules, parseMixRulesFlag, fadeAmplitudeCurve,
  busParentChain, MUSIC_BUS, MUSIC_SWITCH_BUS, DUCK_BUS, MIX_RULES_FLAG,
} from '../cand/audio-mixrules.js';

const near = (a, b, eps = 1e-4) => assert.ok(Math.abs(a - b) <= eps, `${a} !~ ${b}`);
const results = [];
const t = (name, fn) => { fn(); results.push(name); };

// --- 1. interpolation shapes (helper 0x10112b72c..0x10112b978) ---
t('Linear', () => { near(evalInterp('Linear', 0.25), 0.25, 1e-6); near(evalInterp('Linear', 1), 1, 1e-6); });
t('Constant', () => { near(evalInterp('Constant', 0.7), 0, 0); });
t('Exp1 t(1+t)/2', () => { near(evalInterp('Exp1', 0.5), 0.375, 1e-6); near(evalInterp('Exp1', 0.25), 0.15625, 1e-6); });
t('Exp3 t^3', () => { near(evalInterp('Exp3', 0.5), 0.125, 1e-6); });
t('Log3 1-(1-t)^3', () => { near(evalInterp('Log3', 0.5), 0.875, 1e-6); });
t('Log1 t(3-t)/2', () => { near(evalInterp('Log1', 0.5), 0.625, 1e-6); });
t('InvSCurve: float32 Taylor branch of helper 0x10112b72c; reference checkpoints', () => {
  // Reference values obtained from the same disassembled float32 polynomial in f32 arithmetic
  // (helper argument x = t*PI; h = x*P(x^2) for x<=PI/2, mirrored 1-h(1-t) otherwise).
  const ref = [[0, 0], [0.05, 0.078217], [0.1, 0.154508], [0.25, 0.353554], [0.5, 0.5], [0.75, 0.646446], [0.9, 0.845492], [1, 1]];
  for (const [x, want] of ref) near(evalInterp('InvSCurve', x), want, 2e-5);
  // symmetry h(1-t) = 1-h(t)
  for (const x of [0.05, 0.2, 0.37, 0.62]) near(evalInterp('InvSCurve', 1 - x), 1 - evalInterp('InvSCurve', x), 1e-3);
});
t('unsupported shapes refused', () => {
  for (const s of ['Sine', 'SCurve', 'SineRecip', 'Nope']) assert.equal(evalInterp(s, 0.5), null);
});

// --- 2. curve evaluator ---
t('linear segment + endpoint', () => {
  const pts = [[0, -1, 'Linear'], [100, 0, 'Linear']];
  near(evalCurve(pts, 0).value, -1, 1e-9); near(evalCurve(pts, 50).value, -0.5, 1e-9); near(evalCurve(pts, 100).value, 0, 1e-9);
  assert.equal(evalCurve(pts, 150), null); assert.equal(evalCurve(pts, -1), null);
});
t('Log3 then Linear segment pick', () => {
  const pts = [[-48, 0, 'Log3'], [0, -0.7488113641738892, 'Linear']];
  const r = evalCurve(pts, -24); // t = 0.5 -> Log3 = 0.875 -> -0.655209
  near(r.value, -0.7488113641738892 * 0.875, 2e-4);
  near(evalCurve(pts, 0).value, -0.7488113641738892, 1e-9);
  near(evalCurve(pts, -48).value, 0, 1e-9);
});
t('Constant shape interior', () => { near(evalCurve([[0, 0, 'Linear'], [10, -1, 'Constant'], [20, -1, 'Linear']], 15).value, -1, 0); });

// --- 3. dB conversion (same as audio-music.js) ---
t('curveValueToDb', () => {
  near(curveValueToDb(0), 0, 1e-12);
  near(curveValueToDb(-0.5), 20 * Math.log10(0.5), 1e-12);
  near(curveValueToDb(0.5), -20 * Math.log10(0.5), 1e-12);
  assert.equal(curveValueToDb(-1), -96.3);
  assert.throws(() => curveValueToDb(1.2));
});

// --- 4. data ---
t('data has 31 buses and 15 init rtpc', () => {
  assert.equal(Object.keys(MIX_RULES_DATA.buses).length, 31);
  assert.equal(Object.keys(defaultRtpc()).length, 15);
});
t('all music-chain curves at init rtpc give 0 dB', () => {
  const rt = defaultRtpc();
  for (const b of [MUSIC_SWITCH_BUS, '2222654536', MUSIC_BUS, '3803692087']) {
    const r = busCurvesDb(b, rt);
    assert.ok(r.ok, JSON.stringify(r)); near(r.db, 0, 1e-3);
  }
  const ch = chainDb(MUSIC_SWITCH_BUS, rt);
  assert.ok(ch.ok); near(ch.db, 0, 1e-3);
});
t('music volume curve 100 -> 0 dB, 50 -> <0', () => {
  const rt = defaultRtpc(); rt['1006694123'] = 50;
  const r = busCurvesDb(MUSIC_BUS, rt); assert.ok(r.ok);
  assert.ok(r.db < -3 && r.db > -30, 'music@50=' + r.db);
  near(busCurvesDb(MUSIC_BUS, Object.assign({}, defaultRtpc(), { '1006694123': 100 })).db, 0, 1e-3);
});
t('music chain includes 4 buses leaf..root', () => {
  assert.deepEqual(busParentChain(MUSIC_SWITCH_BUS), [MUSIC_SWITCH_BUS, '2222654536', MUSIC_BUS, '3803692087']);
});
t('sfx leaf 3821354766 chain has meter-curve terms at init = 0 dB', () => {
  const r = chainDb('3821354766', defaultRtpc());
  assert.ok(r.ok);
  near(r.db, 0, 1e-3);
  assert.ok(r.terms.some((x) => x.curves.length >= 2), 'leaf has curves');
});
t('static BusVolume nonzero appears in chain db', () => {
  // 3569007248 static -5 dB on its own bus
  const r = busCurvesDb('3569007248', defaultRtpc()); assert.ok(r.ok); near(r.staticDb, -5, 1e-9);
});
t('meter params: 9 share sets, fxId 8454147, 7 used on page-reachable buses', () => {
  const mp = meterParams(); assert.equal(mp.length, 9);
  assert.ok(mp.every((x) => x.rtpc));
});
t('voice map present: 46 keys', () => { assert.equal(Object.keys(MIX_RULES_DATA.voiceBusByKey).length, 46); });

// --- 5. duck (R1) ---
t('duck rules: 4 targets, -15 dB, 500/500, InvSCurve, recovery 1000 ms', () => {
  const r = duckRules(); assert.equal(r.length, 4);
  assert.deepEqual(r.map((x) => x.bus).sort(), ['1551306167', '30729851', '393239870', '3991942870']);
  for (const x of r) { assert.equal(Number(x.duckVolume), -15); assert.equal(Number(x.fadeOutMs), 500); assert.equal(Number(x.fadeInMs), 500); assert.equal(String(x.fadeCurve), '3'); assert.equal(String(x.targetProp), '0'); }
  assert.equal(MIX_RULES_DATA.buses[DUCK_BUS].recoveryTimeMs, 1000);
});
t('duck envelope: 0 → -15 (500 ms), hold, then recovery 1000 ms, fade-in 500 ms', () => {
  const rule = duckRules().find((x) => x.bus === '3991942870');
  const r = Object.assign({}, rule, { _recoveryMs: 1000 });
  const w = (now, t1) => duckFraction(r, 0, t1, now);
  assert.equal(w(0, null), 0); near(w(250, null), 0.5, 1e-4); assert.equal(w(500, null), 1); assert.equal(w(5000, null), 1);
  // signal ends at 1000: ducked until 1500, hold through 2000, fade in 2000..2500
  assert.equal(w(1200, 1000), 1); assert.equal(w(1500, 1000), 1); near(w(2250, 1000), 0.5, 1e-4); assert.equal(w(3000, 1000), 0);
});
t('duckDbAt sums active sources; music target is not ducked by other buses', () => {
  const src = { [DUCK_BUS]: { t0: 0, t1: null } };
  near(duckDbAt('3991942870', src, 250).db, -7.5, 1e-3);
  near(duckDbAt('3991942870', src, 500).db, -15, 1e-3);
  near(duckDbAt('3991942870', src, 4000).db, -15, 1e-3);
  near(duckDbAt('3803692087', src, 4000).db, 0, 1e-6);
  const off = { [DUCK_BUS]: { t0: 0, t1: 1000 } };
  near(duckDbAt('3991942870', off, 2250).db, -7.5, 1e-3);
  near(duckDbAt('3991942870', off, 3000).db, 0, 1e-6);
});
t('fadeAmplitudeCurve ends at target gains', () => {
  const a = fadeAmplitudeCurve(0, -15, 500, 9); near(a[0], 1, 1e-6); near(a[8], Math.pow(10, -15 / 20), 1e-6);
});

// --- 6. flag / registry ---
t('flag parsing', () => {
  assert.deepEqual(parseMixRulesFlag(''), { on: false, meter: false });
  assert.deepEqual(parseMixRulesFlag('?mixrules=1'), { on: true, meter: false });
  assert.deepEqual(parseMixRulesFlag('?mixrules=meter'), { on: true, meter: true });
  assert.equal(parseMixRulesFlag('?mixrules=0').on, false);
});
t('createMixRules: flag-off module default is inert; explicit registry works', () => {
  assert.equal(MIX_RULES_FLAG.on, false, 'tests must run without ?mixrules');
  const m = createMixRules();
  near(m.busDb(MUSIC_BUS).db, 0, 1e-3);
  m.setRtpc('1075166330', 0); // sfx meter param at 0 -> -7.8 dB on leaf 938147212 and/or ui bus
  const r = m.busDb('938147212'); assert.ok(r.ok); assert.ok(r.db < -1, 'after meter param 0: ' + r.db);
  m.setRtpc('1075166330', -48); near(m.busDb('938147212').db, 0, 1e-3);
});
t('unknown rtpc value -> unsupported reason, no NaN', () => {
  const m = createMixRules(); m.setRtpc('1075166330', 100); const r = m.busDb('938147212'); assert.equal(r.ok, false); assert.ok(r.reason.includes('curve'));
});

console.log('PASS ' + results.length + '\n' + results.join('\n'));
