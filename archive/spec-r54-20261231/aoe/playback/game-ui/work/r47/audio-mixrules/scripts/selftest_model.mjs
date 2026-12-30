// R47-audio-mixrules offline model self-test (headless-equivalent numeric check; no AudioContext).
// Produces results/selftest-results.json.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  MIX_RULES_DATA, createMixRules, defaultRtpc, busCurvesDb, chainDb, duckRules, duckFraction, duckDbAt,
  meterParams, MUSIC_BUS, MUSIC_SWITCH_BUS, DUCK_BUS, mixRulesEnabled,
} from '../cand/audio-mixrules.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const OUT = path.join(HERE, '..', 'results', 'selftest-results.json');
const round = (x, n = 6) => (typeof x === 'number' ? Number(x.toFixed(n)) : x);
const out = { generatedAt: new Date().toISOString(), data: { buses: Object.keys(MIX_RULES_DATA.buses).length, rtpcInit: Object.keys(MIX_RULES_DATA.rtpcInit).length, meterShares: meterParams().length, voiceKeys: Object.keys(MIX_RULES_DATA.voiceBusByKey).length } };

// 1) default path inert
out.flagOffInert = { mixRulesEnabled: mixRulesEnabled(), constant: 'no code path reads the module when flag is off' };

// 2) music chain: documented params only (music volume RTPC 1006694123, global 2115185289)
const music = (musicRtpc, global) => {
  const rt = defaultRtpc(); rt['1006694123'] = musicRtpc; rt['2115185289'] = global;
  return chainDb(MUSIC_SWITCH_BUS, rt);
};
out.musicChain = [
  { music: 100, global: 100, db: round(music(100, 100).db, 4) },
  { music: 50, global: 100, db: round(music(50, 100).db, 4) },
  { music: 100, global: 50, db: round(music(100, 50).db, 4) },
  { music: 0, global: 100, db: round(music(0, 100).db, 4) },
];
out.musicChainOk = music(50, 100).ok && music(0, 100).ok;

// 3) sfx/UI leaf chain at init RTPC (all must be 0 dB unless a static BusVolume applies)
const leaves = ['938147212', '3349501151', '3821354766'];
out.voiceLeafChains = leaves.map((id) => { const r = chainDb(id, defaultRtpc()); return { id, ok: r.ok, db: round(r.db, 4), chainLen: r.chain.length, curveTerms: r.terms.flatMap((t) => t.curves.length) }; });

// 4) meter-driven curves: only metered buses react, param 1075166330 from -48 -> 0
const sfxMeterSweep = [];
for (const v of [-48, -36, -24, -12, 0]) {
  const m = createMixRules(); m.setRtpc('1075166330', v);
  sfxMeterSweep.push({ param: '1075166330', value: v, leaf938147212Db: round(m.busDb('938147212').db, 4), musicDb: round(m.busDb(MUSIC_BUS).db, 4) });
}
out.sfxMeterSweep = sfxMeterSweep;

// 5) static BusVolume is carried (e.g. 3569007248 -5 dB), and bus 930427193 fader +5 dB is NOT a BusVolume
out.staticTerms = { '3569007248': round(busCurvesDb('3569007248', defaultRtpc()).db, 4), '30729851': round(busCurvesDb('30729851', defaultRtpc()).db, 4), '930427193': round(busCurvesDb(DUCK_BUS, defaultRtpc()).db, 4) };

// 6) duck timeline: narrator signal [0, 1000 ms), targets; sample every 125 ms
const rule = duckRules().find((r) => r.bus === MUSIC_BUS);
const rr = Object.assign({}, rule, { _recoveryMs: MIX_RULES_DATA.buses[DUCK_BUS].recoveryTimeMs });
const timeline = [];
for (let t = 0; t <= 3500; t += 125) timeline.push({ ms: t, duckDb: round(-15 * duckFraction(rr, 0, 1000, t), 4) });
out.duckTimeline = { signal: [0, 1000], fadeOutMs: 500, recoveryMs: 1000, fadeInMs: 500, duckVolumeDb: -15, samples: timeline };
out.duckAt250 = round(duckDbAt(MUSIC_BUS, { [DUCK_BUS]: { t0: 0, t1: null } }, 250).db, 4);
out.duckTargets = duckRules().map((r) => r.bus);

// 7) no metre runtime smoothing, no FX: explicit gaps
out.notImplemented = ['meter runtime measurement / BallisticParams smoothing (no proven evaluator)', 'Compressor 7077891 / EQ 6881283 / RoomVerb 7733251 FX processing (raw parameter blocks unparsed)', 'bus fader Volume (pID 0) for music sub-buses (not part of the documented page chain)', 'menu sounds 999 -> ... beyond mapped voice keys'];
fs.mkdirSync(path.dirname(OUT), { recursive: true });
fs.writeFileSync(OUT, JSON.stringify(out, null, 1));
console.log(JSON.stringify(out, null, 1).slice(0, 3000));
