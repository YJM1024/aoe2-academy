// Evaluate the reconstructed damage-window state at the exact frames of the HP-bar trial reference evidence
// (work/hpbar-trial/shots-fit/report.json hp1 rows) against evidence_access PRES/ABS entity ids.
import { SceneReader } from '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/server/scene-reader.mjs';
import fs from 'node:fs';
const GUI = '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/';
const OUT = GUI + 'work/r46/fx-rules/results/';
const s = new SceneReader('/Users/yangjunmin/dsh-workspaces/aoe/playback/scene/samples/short-extra-fast', { cacheLimit: 1 });
const tl = JSON.parse(fs.readFileSync(GUI + 'data/timeline.json', 'utf8')); const ft = tl.frameTimes;
const rep = JSON.parse(fs.readFileSync(GUI + 'work/hpbar-trial/shots-fit/report.json', 'utf8'));
const frames = {}; for (const r of rep.rows) if (r.pass === 'hp1') frames[r.id] = { f: r.frame, cam: r.cam, sel: r.sel };
const ev = Object.fromEntries(JSON.parse(fs.readFileSync(GUI + 'work/w2-hpbar-promotion/tmp/evidence_access.json', 'utf8')).map((x) => [x.id, x]));
const ids = s.entitiesIds();
const targetFrames = new Set(Object.values(frames).map((x) => x.f));
const last = new Map(); const exp = new Map(); // int hp, expiry ms
const snaps = {};
for (let f = 0; f <= 7500; f++) {
  const { rows } = s.rowsAtInternal(f); const now = ft[f];
  for (const { index, row } of rows) {
    const hp = row.hpDisplay; if (hp === null || hp === undefined) continue;
    const cur = Math.trunc(hp); const id = ids[index]; const o = last.get(id);
    if (o !== undefined && cur < o) exp.set(id, now + 3000);
    last.set(id, cur);
  }
  if (targetFrames.has(f)) {
    const snap = { frame: f, time: now, entities: {} };
    for (const { index, row } of rows) {
      const id = ids[index]; const e = exp.get(id);
      snap.entities[id] = { o: row.ownerId, t: row.type, hp: row.hpDisplay, mh: row.maxHp, d: !!row.dead, st: row.state, b: row.built, x: row.worldX, y: row.worldY, inWin: e !== undefined && now < e, last: last.get(id) };
    }
    snaps[f] = snap;
  }
}
const result = { rule: 'int-hp damage window at trial reference frames', frames: {} };
for (const [rid, { f, cam, sel }] of Object.entries(frames)) {
  const e = ev[rid]; if (!e) continue;
  const sn = snaps[f];
  const classify = (id) => {
    const x = sn.entities[id]; if (!x) return { id, absent: true };
    const k = 48 * cam.s; const u = x.x + x.y, v = (x.y - x.x) / 2;
    const sx = 960 + (u - cam.u) * k, sy = 540 + (v - cam.v) * k;
    return { id, o: x.o, t: x.t, hp: Math.round(x.hp * 100) / 100, mh: x.mh, d: x.d, st: x.st, b: x.b, inWin: x.inWin, last: x.last, sx: Math.round(sx), sy: Math.round(sy), onscreen: sx > -32 && sx < 1920 && sy > -16 && sy < 1080 };
  };
  result.frames[rid] = { frame: f, time: ft[f], cam: { u: cam.u, v: cam.v, s: cam.s }, sel, PRES: e.pres_ids.map(classify), ABS: e.abs_ids.map(classify) };
}
fs.writeFileSync(OUT + 'hpwin-trial.json', JSON.stringify(result, null, 1));
for (const [rid, r] of Object.entries(result.frames)) {
  const p = r.PRES, a = r.ABS;
  console.log('==', rid, 'frame', r.frame, 't', r.time);
  console.log(' PRES:', p.map((x) => `${x.id}[o${x.o} t${x.t} hp${x.hp}/${x.mh} win=${x.inWin} ${x.sx},${x.sy}]`).join(' '));
  console.log(' ABS :', a.map((x) => `${x.id}[o${x.o} t${x.t} hp${x.hp}/${x.mh} win=${x.inWin} ${x.sx},${x.sy}]`).join(' '));
}
