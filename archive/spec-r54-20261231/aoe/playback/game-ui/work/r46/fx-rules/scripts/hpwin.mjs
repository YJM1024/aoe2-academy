// Offline HP damage-window reconstruction from replay rows (pure rule simulation):
// mirrors drawHpBars accounting: per entity last hp & expiry = time + 3000 on hp decrease (0x1030cb148).
import { SceneReader } from '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/server/scene-reader.mjs';
import fs from 'node:fs';
const GUI = '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/';
const OUT = '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r46/fx-rules/results/';
const s = new SceneReader('/Users/yangjunmin/dsh-workspaces/aoe/playback/scene/samples/short-extra-fast', { cacheLimit: 1 });
const tl = JSON.parse(fs.readFileSync(GUI + 'data/timeline.json', 'utf8'));
const ft = tl.frameTimes;
const specs = JSON.parse(fs.readFileSync(GUI + 'work/r45/ab/scripts/specs18.json', 'utf8'));
const bv = JSON.parse(fs.readFileSync(GUI + 'work/w2-r25-hpbar/tmp/bar_verdicts.json', 'utf8'));
// target: every frame with PRES bars in bar_verdicts (x offsets applied)
const targets = {}; // frame -> {rid -> [ids]}
for (const [rid, rows] of Object.entries(bv)) {
  const sp = specs.find((x) => x.name === 'hd-' + rid); if (!sp) continue;
  const pres = rows.filter((r) => r[r.length - 1] === 'PRES').map((r) => r[0]);
  if (!pres.length) continue;
  (targets[sp.frame] ||= { rid, ids: [] }).ids.push(...pres);
}
const maxF = Math.max(...Object.keys(targets).map(Number));
const ids = s.entitiesIds();
const state = new Map(); // entity id -> {last, expiry, drops:[{f,t,from,to}]}
const snaps = {};
const t0 = Date.now();
for (let f = 0; f <= maxF; f++) {
  const { rows } = s.rowsAtInternal(f);
  const now = ft[f];
  for (const { index, row } of rows) {
    const hp = row.hpDisplay;
    if (hp === null || hp === undefined || !Number.isFinite(hp)) continue;
    const id = ids[index];
    let st = state.get(id);
    if (!st) { st = { last: hp, expiry: -Infinity, drops: [] }; state.set(id, st); }
    if (Number.isFinite(st.last) && hp < st.last) { st.expiry = now + 3000; st.drops.push([f, Math.round(now), st.last, hp]); }
    st.last = hp;
  }
  if (targets[f]) {
    const snap = { frame: f, frameTime: now, rid: targets[f].rid, entities: {} };
    for (const { index, row } of rows) {
      const id = ids[index];
      const st = state.get(id);
      snap.entities[id] = { i: id, o: row.ownerId, t: row.type, hp: row.hpDisplay, mh: row.maxHp, d: !!row.dead, st: row.state, b: row.built, x: row.worldX, y: row.worldY, inWin: st ? now < st.expiry : false, last: st?.last, drops: st?.drops.slice(-4) };
    }
    snaps[f] = snap;
  }
  if (f % 1000 === 0) console.error('frame', f, (Date.now() - t0) + 'ms');
}
console.error('done', (Date.now() - t0) + 'ms');
for (const f of Object.keys(snaps)) {
  const sn = snaps[f];
  console.log('==', sn.rid, 'frame', f, 't', sn.frameTime);
  for (const id of targets[f].ids) {
    const e = sn.entities[id];
    console.log('  ', e.i, 'owner', e.o, 'type', e.t, 'hp', +(+e.hp).toFixed(2), '/', e.mh, 'inWin', e.inWin, 'last', e.last, 'drops', JSON.stringify(e.drops));
  }
}
fs.writeFileSync(OUT + 'hpwin-targets.json', JSON.stringify({ targets, snaps }, null, 1));
