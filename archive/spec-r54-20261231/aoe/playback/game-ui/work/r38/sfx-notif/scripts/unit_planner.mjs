import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url));
const G = path.resolve(HERE, '../../../../'); 
const M = await import(path.resolve(HERE, '../cand/audio-sfx-events.js'));
const logs = JSON.parse(fs.readFileSync(path.join(G, 'data/logs.json'), 'utf8'));
const entries = logs.entries;
const R = [];
const ok = (name, cond, info) => { R.push({ name, ok: !!cond, info }); if (!cond) console.log('FAIL', name, info); };
// isAgeTech matches 0x103224b38: (t&0xffff)-0x65 < 3 unsigned
ok('ageTech101', M.isAgeTech(101) === true); ok('ageTech103', M.isAgeTech(103) === true);
ok('ageTech100', M.isAgeTech(100) === false); ok('ageTech104', M.isAgeTech(104) === false);
ok('ageTech0', M.isAgeTech(0) === false);
// aggregate over whole log for local=1
let counts = {};
for (const e of entries) { const s = M.soundForEntry(e, 1); if (!s) continue; const k = e.branch + ':' + s.key; counts[k] = (counts[k] || 0) + 1; }
console.log(JSON.stringify(counts));
ok('p1 age_up 3', counts['notificationresearchdone:?age_up'] === 3, counts);
ok('p1 tech_researched 45', counts['notificationresearchdone:?tech_researched'] === 45, counts);
ok('p1 notification others', counts['notificationresearchdone:?notification'] === 336 - 48, counts);
ok('p1 tribute > 0', (counts['tribute:?tribute'] || 0) > 0, counts);
// planner: forward step across an event
let p = M.planAdvance(1530, 1540, entries, 1);
ok('advance picks frame 1534', p.advance && p.events.some((x) => x.sound.key === '?age_up' && x.entry.frame === 1534), p.events.length);
p = M.planAdvance(1540, 1530, entries, 1); ok('backward is silent', p.advance === false);
p = M.planAdvance(1500, 1540, entries, 1, 10); ok('big jump is silent', p.advance === false);
p = M.planAdvance(1534, 1534, entries, 1); ok('same frame silent', p.advance === false);
p = M.planAdvance(1534, 1535, entries, 1); ok('event at prev frame not replayed', p.advance && p.events.length === 0, p.events.length);
// no double count across consecutive steps: sum over steps 1500..1600
let tot = 0; for (let f = 1501; f <= 1600; f++) tot += M.planAdvance(f - 1, f, entries, 1).events.length;
let direct = 0; for (const e of entries) if (e.frame > 1500 && e.frame <= 1600 && M.soundForEntry(e, 1)) direct++;
ok('no gaps/dups over consecutive steps', tot === direct, { tot, direct });
// other-player entries
const other = entries.find((e) => e.branch === 'notificationresearchdone' && e.ownerId !== 1);
ok('other player -> notification', M.soundForEntry(other, 1).key === '?notification' && M.soundForEntry(other, 1).channel === 9);
ok('traindone silent', M.soundForEntry({ branch: 'notificationtraindone', ownerId: 1 }, 1) === null);
const third = entries.find((e) => e.branch === 'tribute' && e.ownerId === 1 && e.senderId === 1);
ok('tribute self silent-or-string', third === undefined);
const tribOther = entries.find((e) => e.branch === 'tribute' && e.ownerId !== 1 && e.senderId !== 1);
if (tribOther) ok('tribute other players silent', M.soundForEntry(tribOther, 1) === null);
fs.writeFileSync(path.join(HERE, '../results/unit-planner.json'), JSON.stringify({ at: new Date().toISOString(), counts, failures: R.filter((r) => !r.ok), total: R.length, pass: R.filter((r) => r.ok).length }, null, 1));
console.log('PASS', R.filter((r) => r.ok).length, '/', R.length);
