// Reconstruct the original HP-bar damage window (HealthBarDraw 0x1030cae38) as a pure function of replay HP values.
// Engine rule: per entity old [e+0x250] (int hp), expiry [e+0x254]; on a draw where int hp < old hp:
//   expiry = clock + 3000 (0x1030cb148 add w8,w0,#0xbb8); old = cur. Visible while clock < expiry (0x1030cb168).
// The web viewer must rebuild this state after a seek because original state lives in the live entity objects.
// Output: per entity list of [frame, intHp] change events + all frame times (ms). Clock source = replay world ms.
import { SceneReader } from '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/server/scene-reader.mjs';
import fs from 'node:fs';
const GUI = '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/';
const OUT = GUI + 'work/r46/fx-rules/cand/hpwin/';
const s = new SceneReader('/Users/yangjunmin/dsh-workspaces/aoe/playback/scene/samples/short-extra-fast', { cacheLimit: 1 });
const tl = JSON.parse(fs.readFileSync(GUI + 'data/timeline.json', 'utf8'));
const ft = tl.frameTimes;
const ids = s.entitiesIds();
const last = new Map();
const changes = new Map();
let drops = 0;
for (let f = 0; f < ft.length; f++) {
  const { rows } = s.rowsAtInternal(f);
  for (const { index, row } of rows) {
    const hp = row.hpDisplay;
    if (hp === null || hp === undefined || !Number.isFinite(hp)) continue;
    const cur = Math.trunc(hp);
    const id = ids[index];
    const old = last.get(id);
    if (old !== undefined && cur !== old) {
      let ev = changes.get(id); if (!ev) { ev = []; changes.set(id, ev); }
      ev.push([f, cur]);
      if (cur < old) drops++;
    }
    last.set(id, cur);
  }
}
const events = {};
let bytes = 0;
for (const [id, ev] of changes) { events[id] = ev; bytes += ev.length; }
const out = { schema: 'r46-fx-rules/hp-window-events/1', rule: 'int hp changes from rowsAtInternal (hpDisplay trunc); expiry = frameTime(dropFrame)+3000; visible iff time<expiry', frames: ft.length, entities: Object.keys(events).length, changeEntries: bytes, drops, events };
fs.mkdirSync(OUT, { recursive: true });
fs.writeFileSync(OUT + 'hp-window-events.json', JSON.stringify(out));
fs.writeFileSync(OUT + 'hp-window-times.json', JSON.stringify(ft));
console.error(JSON.stringify({ ...out, events: undefined }));
