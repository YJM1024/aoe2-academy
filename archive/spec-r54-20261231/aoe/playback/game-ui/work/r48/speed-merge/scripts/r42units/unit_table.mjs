#!/usr/bin/env node
// R42-TER unit check: the candidate's TER_LAYER_TYPES is data-identical to the engine terrain table
// (134 entries: index -> [pictName, overlayMaskName or blend_mask_01.png fallback]), the 4 ids the replay uses
// keep the R41 values, and every referenced mask exists under playback/assets/extracted/terrain/masks.
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url)); const ROOT = path.resolve(HERE, '..', '..', '..', '..', '..', '..', '..'); // R44 gate-final: HERE=.../work/r44/gate-final/scripts/r42units -> 7 ups = aoe
const cand = fs.readFileSync(path.resolve(HERE, '../../cand/app.js'), 'utf8');
const m = cand.match(/const TER_LAYER_TYPES = (\{[^\n]*\});/);
if (!m) { console.log('FAIL anchor'); process.exit(1); }
const table = JSON.parse(m[1].replace(/(\d+):/g, '"$1":').replace(/'/g, '"'));
const src = JSON.parse(fs.readFileSync('/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r41/color-terrain/cand/assets/terrain/terrain-types.json', 'utf8'));
const expect = {}; for (const e of src) expect[e.index] = [e.pictName, e.overlayMaskName || 'blend_mask_01.png'];
const keys = Object.keys(expect).map(Number), got = Object.keys(table).map(Number);
const same = keys.length === got.length && keys.every(k => String(table[k]) === String(expect[k]));
console.log(same ? 'PASS' : 'FAIL', 'entries', got.length, 'engine-terrain-table entries', keys.length);
const old = { 3: ['g_ds3', 'dirt.png'], 6: ['g_des', 'dirt.png'], 11: ['g_ds2', 'dirt.png'], 41: ['g_gr5', 'blend_mask_01.png'] };
const oldSame = Object.entries(old).every(([k, v]) => JSON.stringify(table[k]) === JSON.stringify(v));
console.log(oldSame ? 'PASS' : 'FAIL', 'four replay ids unchanged vs R41');
const masks = new Set(fs.readdirSync(path.join(ROOT, 'playback/assets/extracted/terrain/masks')));
const usedMasks = [...new Set(Object.values(table).map(v => v[1]))];
const missMasks = usedMasks.filter(x => !masks.has(x));
console.log(missMasks.length === 0 ? 'PASS' : 'FAIL', 'masks referenced', usedMasks.length, 'missing on disk', missMasks.length);
const texs = new Set(fs.readdirSync(path.join(ROOT, 'playback/assets/extracted/terrain/textures')).map(f => f.replace(/\.png$/, '')));
const usedTex = [...new Set(Object.values(table).map(v => v[0]))];
console.log('distinct layer textures', usedTex.length, 'in extracted pack', usedTex.filter(x => texs.has(x)).length, 'not in extracted pack (only served by ?terlayer path for ids used by the replay):', usedTex.filter(x => !texs.has(x)).length);
const fallback = Object.values(table).filter(v => v[1] === 'blend_mask_01.png').length;
console.log('entries with empty overlayMaskName -> blend_mask_01.png:', fallback);
const ok = same && oldSame && missMasks.length === 0; process.exit(ok ? 0 : 1);
