// r49-audio-next2 self-test: Meter ballistic state machine (static transcription).
// Run: node work/r49/audio-next2/scripts/test_r49_meter.mjs
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  parseR49Flag, r49Enabled, createBallistic, ballisticParamsFor,
  R49_DATA_SCHEMA, R49_ONE_NINTH, R49_FLAG,
} from '../cand/audio-r49-meter.js';

const here = path.dirname(fileURLToPath(import.meta.url));
const model = JSON.parse(fs.readFileSync(path.join(here, '../results/meter-ballistic-model.json'), 'utf8'));
let pass = 0, fail = 0;
function t(name, fn) {
  try { fn(); pass++; console.log('PASS', name); }
  catch (e) { fail++; console.log('FAIL', name, '-', e.message); }
}
const close = (a, b, eps = 1e-4) => assert.ok(Math.abs(a - b) <= eps, `${a} !~ ${b}`);

t('schema', () => assert.equal(model.schema, R49_DATA_SCHEMA));
t('flag default off', () => { assert.equal(parseR49Flag(''), false); assert.equal(parseR49Flag('?r49meter=0'), false); assert.equal(parseR49Flag('?r49meter=1'), true); assert.equal(parseR49Flag('?r49meter=meter'), true); });
t('flag state default false', () => assert.equal(r49Enabled(), false));
t('9 meter shares', () => assert.equal(Object.keys(model.shares).length, 9));
t('one ninth constant', () => close(R49_ONE_NINTH, 1 / 9, 1e-9));

const params = ballisticParamsFor(model, '3824137899');
t('params for 3824137899', () => { assert.equal(params.attack, 0.25); assert.equal(params.hold, 0.25); assert.equal(params.release, 0.25); assert.equal(params.min, -48); assert.equal(params.max, 0); });
t('params for unknown null', () => assert.equal(ballisticParamsFor(model, 'no-such'), null));

// --- behaviour: attack 0.25 s, hold 0.25 s, release 0.25 s, range [-48, 0] dB.
// Engine rate: S.counter = 48000 (NOT proven; matcher-run with 1-s windows below uses dt=1 s calls).
t('rise: 10 dB per attack-second', () => {
  const b = createBallistic(params); b.S.counter = 1000;   // test rate: dt = samples/1000 (engine contract: unsigned integer frame counts)
  const v = b.step(100, -20);   // dt=0.1 s → +40*0.1 = +4 dB from -48 → -44
  close(v, -44, 1e-4);
  close(b.S.current, -44, 1e-4);
});
t('rise clamps at input', () => {
  const b = createBallistic(params); b.S.counter = 1000;
  const v = b.step(2000, -20);   // 2 s rise would be +80 dB, clamp to -20
  close(v, -20, 1e-4);
  assert.equal(b.S.subStep, 0);
  assert.ok(b.S.hist.every(h => h === -48));
});
t('input clamp to [min,max]', () => {
  const b = createBallistic(params); b.S.counter = 1000;
  b.step(1000, -100); close(b.S.current, -48, 1e-4);
  b.step(2000, 5); close(b.S.current, 0, 1e-4);
});
t('fall: inside hold the value holds the peak, current stays at value', () => {
  const b = createBallistic(params); b.S.counter = 1000;
  b.step(2000, -6);              // rise → value=-6, current=-6
  assert.equal(b.S.current, -6);
  const v1 = b.step(100, -48);   // subStep 0.1 < hold 0.25: tail → max(value=-6, cur-10*0.1/0.25)
  close(v1, -6, 1e-5);
  assert.ok(b.S.subStep > 0);
});
t('release decay: 10 dB/release-second after hold window (input steady at -48)', () => {
  const b = createBallistic(params); b.S.counter = 1000;
  b.step(2000, -6);               // rise to -6, value=current=-6
  b.step(100, -48);               // subStep 0.1<hold 0.25: value stays -6, current -6
  const v = b.step(200, -48);     // subStep 0.3>=hold → scan: value=-48, current=max(-48, -6-8)=-14
  close(v, -14, 1e-4);
  const v2 = b.step(50, -48);     // dt=0.05: -14-2=-16
  close(v2, -16, 1e-4);
});
t('hold window expiry triggers history scan and resets subStep to hold*(8-w10)/9', () => {
  const b = createBallistic(params); b.S.counter = 1000;
  b.step(2000, -12);             // value=current=-12, hist all -48
  b.step(300, -48);              // subStep 0.3 >= hold → scan with input -48
  assert.ok(b.S.subStep < 0.25 && b.S.subStep > 0);
  assert.ok(b.S.current <= -12, 'decays');
});
t('release == 0 → current = value immediately', () => {
  const p = Object.assign({}, params, { release: 0 });
  const b = createBallistic(p); b.S.counter = 1000;
  b.step(2000, -10);
  b.step(100, -48);
  close(b.S.current, -10, 1e-5);
});
t('after expiry current falls to the scanned value (runmax) but not below', () => {
  const b = createBallistic(params); b.S.counter = 1000;
  b.step(2000, -30);              // value=current=-30, hist all -48
  for (let i = 0; i < 40; i++) b.step(50, -48);
  assert.ok(b.S.current >= b.S.value - 1e-6, `${b.S.current} < ${b.S.value}`);
});
t('history slots hold within [min,max]', () => {
  const b = createBallistic(params); b.S.counter = 1000;
  b.step(2000, -6);
  for (let i = 0; i < 50; i++) b.step(10, -48);
  for (const h of b.S.hist) assert.ok(h >= -48 && h <= 0, String(h));
});
console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
