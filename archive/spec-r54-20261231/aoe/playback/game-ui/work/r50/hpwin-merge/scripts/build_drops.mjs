#!/usr/bin/env node
// r50-hpwin-merge: read-only rebuild of hp-window-drops.json from the current replay data and compare with the
// R46 table (byte equality). Rule: HealthBarDraw 0x1030cae38 — int HP = trunc(hpDisplay); strict integer drop opens
// expiry = frameTime(dropFrame) + 3000 (0x1030cb148); visible iff timeMs < expiry (0x1030cb168).
// Usage: node build_drops.mjs <out.json> [<compare-with.json>]
import fs from 'node:fs';
import crypto from 'node:crypto';
import { SceneReader } from '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/server/scene-reader.mjs';

const GUI = '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/';
const [out, cmp] = process.argv.slice(2);
if (!out) { console.error('usage: build_drops.mjs <out.json> [<compare-with.json>]'); process.exit(2); }
const s = new SceneReader('/Users/yangjunmin/dsh-workspaces/aoe/playback/scene/samples/short-extra-fast', { cacheLimit: 1 });
const tl = JSON.parse(fs.readFileSync(GUI + 'data/timeline.json', 'utf8'));
const ft = tl.frameTimes;
const ids = s.entitiesIds();
const last = new Map();
const dropsByEntity = {};
let drops = 0;
for (let f = 0; f < ft.length; f++) {
  const { rows } = s.rowsAtInternal(f);
  for (const { index, row } of rows) {
    const hp = row.hpDisplay;
    if (hp === null || hp === undefined || !Number.isFinite(hp)) continue;
    const cur = Math.trunc(hp);
    const id = ids[index];
    const old = last.get(id);
    if (old !== undefined && cur < old) {
      (dropsByEntity[id] ||= []).push([f, ft[f] + 3000]);
      drops++;
    }
    last.set(id, cur);
  }
}
const outObj = {
  schema: 'r46-fx-rules/hp-window-drops/1',
  rule: 'per entity [[dropFrame, expiryMs=frameTime+3000],...]; binary search last dropFrame<=f; visible iff frameTime(f)<expiryMs',
  frames: ft.length,
  entities: Object.keys(dropsByEntity).length,
  drops,
  dropsByEntity,
};
const text = JSON.stringify(outObj);
fs.writeFileSync(out, text);
const sha = (b) => crypto.createHash('sha256').update(b).digest('hex');
const report = { at: new Date().toISOString(), out, bytes: Buffer.byteLength(text), sha256: sha(text), frames: ft.length, entities: outObj.entities, drops };
if (cmp) {
  const a = fs.readFileSync(cmp);
  report.compare = { file: cmp, bytes: a.length, sha256: sha(a), byteEqual: a.length === Buffer.byteLength(text) && a.equals(Buffer.from(text)) };
  if (!report.compare.byteEqual) {
    const A = JSON.parse(a.toString()), B = JSON.parse(text);
    report.compare.schemaEqual = A.schema === B.schema && A.rule === B.rule && A.frames === B.frames && A.entities === B.entities && A.drops === B.drops;
    report.compare.entityKeySetsEqual = JSON.stringify(Object.keys(A.dropsByEntity).sort()) === JSON.stringify(Object.keys(B.dropsByEntity).sort());
    const ka = Object.keys(A.dropsByEntity), kb = Object.keys(B.dropsByEntity);
    report.compare.keyOrderSample = { a: ka.slice(0, 10), b: kb.slice(0, 10) };
  }
}
console.log(JSON.stringify(report, null, 2));
