// R48-audio-next self-test. Run: node scripts/test_r48_next.mjs
import assert from 'node:assert/strict';
import {
  parseR48Flag, R48_DATA, busStaticProps, staticVolumeDb, staticBusVolumeDb, busesWithStaticVolume,
  narrationTrigger, createNarratorTrigger, auxSendModel, auxSendStaticDb,
} from '../cand/audio-r48-next.js';
import { createMixRules, MIX_RULES_DATA, chainDb, duckDbAt, parseMixRulesFlag, meterParams } from '../../../r47/audio-mixrules/cand/audio-mixrules.js';

let pass = 0, fail = 0;
function t(name, fn) {
  try { fn(); pass++; console.log('PASS', name); }
  catch (e) { fail++; console.log('FAIL', name, '—', e.message); }
}
const close = (a, b, eps = 1e-6) => assert.ok(Math.abs(a - b) < eps, `${a} != ${b}`);

t('flag: default off with empty / unrelated query', () => {
  assert.equal(parseR48Flag('').on, false);
  assert.equal(parseR48Flag('?mixrules=1').on, false);
  assert.equal(parseR48Flag(null).on, false);
});
t('flag: on values', () => {
  for (const v of ['1', 'true', 'on', 'yes', 'TRUE', 'Yes']) assert.equal(parseR48Flag('?r48mix=' + v).on, true);
  assert.equal(parseR48Flag('?r48mix=0').on, false);
  assert.equal(parseR48Flag('?r48mix=maybe').on, false);
});
t('R47 default remains off (no location in node)', () => {
  assert.equal(parseMixRulesFlag('').on, false);
  assert.equal(MIX_RULES_DATA.buses['4238406678'], undefined);
});
t('narrator bus static Volume +5 (pID0) is present in data; BusVolume absent', () => {
  const p = busStaticProps('930427193');
  assert.equal(p.Volume, 5);
  assert.equal(p.BusVolume, undefined);
  assert.equal(staticVolumeDb('930427193'), 5);
  assert.equal(staticBusVolumeDb('930427193'), 0);
});
t('all other buses have no static Volume', () => {
  for (const id of Object.keys(R48_DATA.allBusStaticProps)) if (id !== '930427193') assert.equal(staticVolumeDb(id), 0, id);
});
t('static BusVolume table matches R47 data', () => {
  for (const [id, p] of Object.entries(R48_DATA.allBusStaticProps)) {
    if (p.BusVolume != null && id !== '4238406678') assert.equal(MIX_RULES_DATA.buses[id]?.busVolumeDb, p.BusVolume, id);
  }
});
t('observation only: R47 chainDb(narrator) = 0 and does not include pID0', () => {
  const c = chainDb('930427193', MIX_RULES_DATA.rtpcInit);
  assert.equal(c.ok, true);
  close(c.db, 0);
  assert.deepEqual(busesWithStaticVolume(), [{ id: '930427193', db: 5 }]);
close(c.db + staticVolumeDb('930427193'), 5);
});
t('R47 does not carry aux bus 4238406678 (gap R48 documents)', () => {
  assert.equal(Object.keys(MIX_RULES_DATA.buses).length, 31);
  assert.equal(Object.keys(R48_DATA.allBusStaticProps).length, 32);
});
t('narration trigger mapping', () => {
  const tr = narrationTrigger();
  assert.equal(tr.playEvent, '2542349378');
  assert.equal(tr.stopEvent, '2498583036');
  assert.equal(tr.soundId, '79314125');
  assert.equal(tr.busId, '930427193');
});
t('trigger ignores unknown events, and no-mix is a no-op', () => {
  const mix = createMixRules({ enabled: true });
  const trig = createNarratorTrigger(mix);
  assert.equal(trig.onEvent('12345', 0), 'ignore');
  assert.equal(trig.active, false);
  assert.equal(duckDbAt('3991942870', mix.source, 600, MIX_RULES_DATA).db, 0);
  const empty = createNarratorTrigger(null);
  assert.equal(empty.play(), 'no-mix');
  assert.equal(empty.stop(), 'no-mix');
  assert.equal(empty.onEvent('2542349378', 0), 'no-mix');
});
t('play event starts R47 duck envelope (music bus)', () => {
  const mix = createMixRules({ enabled: true });
  const trig = createNarratorTrigger(mix);
  assert.equal(trig.onEvent('2542349378', 0), 'duck-on');
  assert.equal(trig.active, true);
  close(duckDbAt('3991942870', mix.source, 250, MIX_RULES_DATA).db, -7.5, 1e-3);
  close(duckDbAt('3991942870', mix.source, 500, MIX_RULES_DATA).db, -15, 1e-4);
  close(duckDbAt('3991942870', mix.source, 1200, MIX_RULES_DATA).db, -15, 1e-4);
  close(duckDbAt('3991942870', mix.source, 3000, MIX_RULES_DATA).db, -15, 1e-4); // signal still active: held until stop
});
t('stop event ends signal: recovery 1000 ms then 500 ms fade-in', () => {
  const mix = createMixRules({ enabled: true });
  const trig = createNarratorTrigger(mix);
  trig.play(0); trig.stop(1000);
  assert.equal(trig.active, false);
  close(duckDbAt('3991942870', mix.source, 1500, MIX_RULES_DATA).db, -15, 1e-4); // still held
  close(duckDbAt('3991942870', mix.source, 2000, MIX_RULES_DATA).db, -15, 1e-4); // recovery start
  close(duckDbAt('3991942870', mix.source, 2250, MIX_RULES_DATA).db, -7.5, 1e-3); // mid fade-in
  close(duckDbAt('3991942870', mix.source, 2500, MIX_RULES_DATA).db, 0, 1e-4);   // done
});
t('trigger targets the 4 duck targets of the narrator bus', () => {
  const rules = MIX_RULES_DATA.buses['930427193'].ducks;
  assert.deepEqual(rules.map((d) => d.bus).sort(), ['1551306167', '30729851', '393239870', '3991942870']);
});
t('aux send model: -9 dB send, -4 dB aux BusVolume, 266 senders, RoomVerb share', () => {
  const m = auxSendModel();
  assert.equal(m.auxBusId, '4238406678');
  assert.equal(m.sendDb, -9);
  assert.equal(m.auxBusVolumeDb, -4);
  assert.equal(m.makeUpGainDb, -4);
  assert.equal(m.senderCount, 266);
  assert.equal(m.fx.shareSet, '48620415');
  assert.equal(m.fx.fxId, '7733251');
  assert.equal(m.fx.type, 'RoomVerb');
  assert.equal(auxSendStaticDb(), -13);
});
t('aux senders: 266 unique ids, histogram sums to 266, all top bus ids exist in R47', () => {
  const s = R48_DATA.auxSenders;
  assert.equal(s.length, 266);
  assert.equal(new Set(s).size, 266);
  const h = R48_DATA.auxSend.topBusHistogram;
  assert.equal(Object.values(h).reduce((a, b) => a + b, 0), 266);
  for (const id of Object.keys(h)) assert.ok(MIX_RULES_DATA.buses[id], 'bus ' + id);
  const byType = Object.values(R48_DATA.auxSend.byType).reduce((a, b) => a + b, 0);
  assert.equal(byType, 266);
});
t('aux sends never belong to narrator/music/UI buses (top bus set)', () => {
  const h = Object.keys(R48_DATA.auxSend.topBusHistogram);
  for (const bad of ['930427193', '3991942870', '1551306167', '1534528548']) assert.ok(!h.includes(bad), bad);
});
t('aux bus RTPC curves are both BusVolume Exp1 / Linear with init 100', () => {
  const cs = R48_DATA.auxBusStatic.rtpcCurves;
  assert.equal(cs.length, 2);
  for (const c of cs) { assert.equal(c.param, 'BusVolume'); assert.deepEqual(c.points, [[0, -1, 'Exp1'], [100, 0, 'Linear']]); }
  assert.equal(R48_DATA.auxBusStatic.rtpcCurves[0].rtpc, '2295491857');
  assert.equal(R48_DATA.auxBusStatic.rtpcCurves[1].rtpc, '1564184899');
});
t('R47 meter data still present for 9 share sets (unchanged, not evaluated)', () => {
  assert.equal(Object.keys(meterParams(MIX_RULES_DATA)).length, 9);
});

console.log(`\n${fail === 0 ? 'PASS' : 'FAIL'} ${pass} passed, ${fail} failed`);
process.exit(fail === 0 ? 0 : 1);
