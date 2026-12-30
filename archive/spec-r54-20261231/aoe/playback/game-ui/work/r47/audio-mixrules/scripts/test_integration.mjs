// R47-audio-mixrules integration self-test (flag ON): candidate audio-game-music.js createGainChain on a stub
// AudioContext; verifies the music chain bus gains equal the bank state when ?mixrules=1 and the pristine
// documented values when the flag is off. Run: node scripts/test_integration.mjs
import assert from 'node:assert/strict';
const near = (a, b, e = 1e-6) => assert.ok(Math.abs(a - b) <= e, `${a} !~ ${b}`);

// --- flag OFF import (no location -> flag off) ---
const off = await import('../cand/audio-game-music.js');
const mkCtx = () => ({ createGain: () => ({ gain: { value: 0 }, connect() {}, disconnect() {} }) });
const gOff = off.createGainChain(mkCtx(), { music: 50, global: 100 });
const docDb = gOff.mix.buses.map((b) => b.db);
const offNodeDb = gOff.buses.map((b) => 20 * Math.log10(b.node.gain.value));
near(offNodeDb[2], docDb[2], 1e-6); // music bus = documented mixGains value
console.log('flag off: music bus dB', docDb[2].toFixed(4), 'matches documented', offNodeDb[2].toFixed(4));

// Flag-on needs a fresh module graph: subprocess is simplest.
import { execFileSync } from 'node:child_process';
const code = `
import assert from 'node:assert/strict';
globalThis.location = { search: '?mixrules=1' };
const m = await import('../cand/audio-mixrules.js');
const g = await import('../cand/audio-game-music.js');
assert.equal(m.mixRulesEnabled(), true);
const mkCtx = () => ({ createGain: () => ({ gain: { value: 0 }, connect() {}, disconnect() {} }) });
const chain = g.createGainChain(mkCtx(), { music: 50, global: 100 });
const db = (i) => 20 * Math.log10(chain.buses[i].node.gain.value);
const want = (id, r1) => { const r = m.busCurvesDb(id, r1, m.MIX_RULES_DATA); assert.ok(r.ok); return r.db; };
const rt = Object.assign({}, m.defaultRtpc(), { '1006694123': 50, '2115185289': 100 });
for (let i = 0; i < chain.buses.length; i++) {
  const id = chain.buses[i].id; const w = want(id, rt); const got = db(i);
  assert.ok(Math.abs(got - w) < 1e-6, id + ' ' + got + ' != ' + w);
}
console.log('flag on: bus dbs', chain.buses.map((b, i) => b.id + '=' + db(i).toFixed(3)).join(' '));
// music RTPC update mirrors into the registry
chain.update({ music: 100, global: 100 });
assert.ok(Math.abs(db(2)) < 1e-6);
chain.update({ music: 50, global: 100 });
assert.ok(Math.abs(db(2) - want('3991942870', rt)) < 1e-6);
// duck: narrator on -> music bus falls by 15 dB at t>=500 ms; off -> recovers after recovery+fadeIn
const reg = m.getMixRules();
reg.registerMusicGraph(chain);
reg.setClockMs(0); reg.duckOn('930427193', 0);
chain.refreshDuck(); assert.ok(Math.abs(db(2) - (want('3991942870', rt) - 15)) > 0.1); // at t=0 fraction 0
reg.setClockMs(250); chain.refreshDuck(); const at250 = db(2);
reg.setClockMs(500); chain.refreshDuck(); const at500 = db(2);
reg.duckOff('930427193', 1000); reg.setClockMs(1200); chain.refreshDuck(); const at1200 = db(2);
reg.setClockMs(2250); chain.refreshDuck(); const at2250 = db(2);
reg.setClockMs(3000); chain.refreshDuck(); const at3000 = db(2);
const base = want('3991942870', rt);
assert.ok(at500 < base - 10, 'duck applied');
assert.ok(Math.abs(at500 - (base - 15)) < 1e-3, 'full duck -15 dB at 500ms');
assert.ok(Math.abs(at1200 - (base - 15)) < 1e-3, 'hold through recovery');
assert.ok(Math.abs(at2250 - (base - 7.5)) < 2e-2, 'fade-in midpoint -7.5: got ' + (at2250 - base));
assert.ok(Math.abs(at3000 - base) < 1e-3, 'recovered');
console.log(JSON.stringify({ base: +base.toFixed(3), at250: +(at250 - base).toFixed(3), at500: +(at500 - base).toFixed(3), at1200: +(at1200 - base).toFixed(3), at2250: +(at2250 - base).toFixed(3), at3000: +(at3000 - base).toFixed(3) }));
`;
execFileSync(process.execPath, ['--input-type=module', '-e', code], { cwd: new URL('..', import.meta.url).pathname + 'cand', stdio: 'inherit' });
console.log('PASS integration');
