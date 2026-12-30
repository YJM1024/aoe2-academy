#!/usr/bin/env node
// R52 hpraw offline rule test (no browser, no server, no network).
// 1. Loads the candidate server.mjs compactRow text in a vm sandbox with a stub entityIds and asserts:
//    - with withRawHp=false/undefined the row object is deep-equal to the unpatched rule (hp = round*10/10, no hpRaw key)
//    - with withRawHp=true the row adds hpRaw === raw f32 and keeps hp identical.
// 2. Loads the candidate app.js HP block (HP_R30 .. hpBarColor) in a vm sandbox with stub engine-free helpers and
//    asserts hpBarSpec under ?hpraw=1 vs no query:
//    - flag off: hp = r.hp, ratio = r.hp/r.mh (legacy);
//    - flag on:  hp = trunc(hpRaw), ratio = trunc(hpRaw)/r.mh, gate uses trunc(hpRaw) >= 1.
// 3. Uses the real SceneReader rows for the frames named in R50 fill_rule_compare (07-3929, 08-3940) to check the
//    candidate fill pixel under Math.round(fillW*ratio) moves to the reference value.
// Usage: node test_hpraw_rules.mjs [guiDir]
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import assert from 'node:assert/strict';
import { pathToFileURL } from 'node:url';

const here = path.dirname(new URL(import.meta.url).pathname);
const guiDir = process.argv[2] ? path.resolve(process.argv[2]) : path.resolve(here, '../../../..');
const candDir = path.resolve(here, '../cand');
const serverSrc = fs.readFileSync(path.join(candDir, 'server.mjs'), 'utf8');
const appSrc = fs.readFileSync(path.join(candDir, 'app.js'), 'utf8');

const results = [];
const check = (name, ok, detail = '') => { results.push({ name, ok: !!ok, detail: typeof detail === 'string' ? detail : JSON.stringify(detail) }); console.log((ok ? 'PASS  ' : 'FAIL  ') + name + (detail ? '  [' + (typeof detail === 'string' ? detail : JSON.stringify(detail)) + ']' : '')); };

// ---------- 1. server compactRow ----------
{
  const start = serverSrc.indexOf('function compactRow(index, x, withRawHp)');
  const end = serverSrc.indexOf('\nfunction framePayload');
  assert.ok(start > 0 && end > start, 'compactRow found');
  const fnSrc = serverSrc.slice(start, end);
  const ctx = { entityIds: [1, 2, 3, 4, 5, 6, 7, 8], Math, Number, Array, Object };
  vm.createContext(ctx);
  vm.runInContext(fnSrc + '\nthis.compactRow = compactRow;', ctx);
  const sample = { masterId: 10, ownerId: 1, type: 70, worldX: 1.2345, worldY: 2.3456, worldZ: null, hpDisplay: 12.5, maxHp: 45, state: 2, dead: false, built: true, buildProgress: null, sprites: null, queue: null, action: null, productionAction: null, facet: 0, spriteId: 100 };
  const off1 = ctx.compactRow(0, sample, undefined);
  const off2 = ctx.compactRow(0, sample, false);
  const on = ctx.compactRow(0, sample, true);
  check('server: default (no hpraw) row has no hpRaw key', !Object.prototype.hasOwnProperty.call(off1, 'hpRaw'));
  check('server: withRawHp undefined and false give identical rows', JSON.stringify(off1) === JSON.stringify(off2));
  check('server: legacy row.hp stays round(hpDisplay*10)/10', off1.hp === 12.5, off1.hp);
  const s2 = { ...sample, hpDisplay: 19.749999955296516 };
  const on2 = ctx.compactRow(0, s2, true);
  check('server: hpraw=1 adds hpRaw equal to the raw f32', on2.hpRaw === s2.hpDisplay, on2.hpRaw);
  check('server: hpraw=1 keeps row.hp unchanged', on2.hp === Math.round(s2.hpDisplay * 10) / 10, on2.hp);
  check('server: hpraw=1 row is default row plus hpRaw only', JSON.stringify(Object.keys(on2).filter((k) => k !== 'hpRaw')) === JSON.stringify(Object.keys(off1)));
  const noHp = { ...sample, hpDisplay: null };
  const on3 = ctx.compactRow(0, noHp, true);
  check('server: hpraw=1 with hpDisplay null adds no hpRaw', !Object.prototype.hasOwnProperty.call(on3, 'hpRaw') && !Object.prototype.hasOwnProperty.call(on3, 'hp'));
}

// ---------- 2. app hpBarSpec under both flag states ----------
function loadHpBlock(search) {
  const start = appSrc.indexOf('const HPWIN_PARAM =');
  const end = appSrc.indexOf('function drawHpBars(');
  assert.ok(start > 0 && end > start, 'HP block found');
  const src = appSrc.slice(start, end);
  const ctx = {
    URLSearchParams, Math, Number, String, Object, Array, Set,
    location: { search },
    teamOf: () => 1, playerOf: () => ({ k: 1 }), colorIdOf: () => 1,
  };
  vm.createContext(ctx);
  vm.runInContext(src + '\nthis.hpBarSpec = hpBarSpec;', ctx);
  return ctx.hpBarSpec;
}
const specOff = loadHpBlock('');
const specOn = loadHpBlock('?hpraw=1');
const env = { mode: 'always', viewer: 1, inWindow: true, scale: 1 };
const base = { i: 3929, t: 70, o: 1, m: 109, s: 1, d: 0, hp: 12.5, mh: 45 };
let a, b;
a = specOff({ ...base }, 500, 400, null, env);
b = specOn({ ...base, hpRaw: 12.5 }, 500, 400, null, env);
check('app: flag off uses rounded r.hp for the ratio', a && a.hp === 12.5 && a.ratio === 12.5 / 45, a && { hp: a.hp, ratio: a.ratio });
check('app: flag on uses trunc(hpRaw) for the ratio', b && b.hp === 12 && b.ratio === 12 / 45, b && { hp: b.hp, ratio: b.ratio });
check('app: flag off spec has no hpRaw field leak', a && !('hpRaw' in a));
a = specOff({ ...base, hp: 13.8 }, 500, 400, null, env);
check('app: flag off on 13.75 uses rounded 13.8', a && a.hp === 13.8, a && a.hp);
b = specOn({ ...base, hp: 13.8, hpRaw: 13.75 }, 500, 400, null, env);
check('app: flag on on 13.75 uses trunc 13', b && b.hp === 13 && b.ratio === 13 / 45, b && { hp: b.hp, ratio: b.ratio });
// gate: hp in [0,1) must not draw for the engine (int hp < 1); a rounded 0.96..0.999 becomes 1.0 and must not draw either,
// while a raw 1.0.. would. Check raw 0.97: rounded->1.0 passes old gate, raw trunc->0 blocks.
a = specOff({ ...base, hp: 1, mh: 45 }, 500, 400, null, env);
b = specOn({ ...base, hp: 1, hpRaw: 0.97, mh: 45 }, 500, 400, null, env);
check('app: raw 0.97 draws under the old rounded gate but not under ?hpraw=1', !!a && b === null, { off: !!a, on: !!b });
// fill pixels at 28px fillW (s14=1)
const fill = (spec) => Math.max(0, Math.min(spec.fillW, Math.round(spec.fillW * spec.ratio)));
a = specOff({ ...base }, 500, 400, null, env);
check('app: 3929 rounded fill pixels = 8 (R50 cur_round)', fill(a) === 8, fill(a));
b = specOn({ ...base, hpRaw: 12.5 }, 500, 400, null, env);
check('app: 3929 raw fill pixels = 7 (R50 ref_run)', fill(b) === 7, fill(b));
a = specOff({ ...base, i: 3940, hp: 13.8 }, 500, 400, null, env);
b = specOn({ ...base, i: 3940, hp: 13.8, hpRaw: 13.75 }, 500, 400, null, env);
check('app: 3940 rounded fill pixels = 9 (R50 cur_round)', fill(a) === 9, fill(a));
check('app: 3940 raw fill pixels = 8 (R50 ref_run)', fill(b) === 8, fill(b));

// ---------- 3. real rows: 07-3929 and 08-3940 ----------
{
  const { SceneReader } = await import(pathToFileURL(path.join(guiDir, 'server/scene-reader.mjs')).href);
  const sr = new SceneReader(path.join(guiDir, '../scene/samples/short-extra-fast'), { cacheLimit: 1, validateHash: false });
  const ids = sr.entitiesIds();
  function rowAt(f, id) { const { rows } = sr.rowsAtInternal(f); for (const { index, row } of rows) if (ids[index] === id) return row; return null; }
  for (const [f, id, expOff, expOn] of [[2338, 3929, 8, 7], [2375, 3940, 9, 8]]) {
    const r = rowAt(f, id);
    check(`rows: frame ${f} id ${id} present with hpDisplay`, !!r && Number.isFinite(r.hpDisplay), r && r.hpDisplay);
    if (!r) continue;
    const wireOff = { hp: Math.round(r.hpDisplay * 10) / 10, mh: r.maxHp };
    const wireOn = { hp: wireOff.hp, mh: r.maxHp, hpRaw: r.hpDisplay };
    const s0 = specOff({ i: id, t: r.type, o: r.ownerId, m: r.masterId, s: r.spriteId, d: r.dead ? 1 : 0, ...wireOff }, 500, 400, null, env);
    const s1 = specOn({ i: id, t: r.type, o: r.ownerId, m: r.masterId, s: r.spriteId, d: r.dead ? 1 : 0, ...wireOn }, 500, 400, null, env);
    check(`rows: frame ${f} id ${id} fill ${expOff} -> ${expOn}`, fill(s0) === expOff && fill(s1) === expOn, { off: s0 && fill(s0), on: s1 && fill(s1), raw: r.hpDisplay, rounded: wireOff.hp });
  }
}

const pass = results.filter((r) => r.ok).length;
console.log(`SUMMARY ${pass}/${results.length} pass, ${results.length - pass} fail`);
fs.writeFileSync(path.resolve(here, '../results/unit-hpraw-rules.json'), JSON.stringify({ generatedAt: new Date().toISOString(), pass, total: results.length, results }, null, 2));
process.exit(pass === results.length ? 0 : 1);
