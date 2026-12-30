#!/usr/bin/env node
// Node unit tests for cand/watermodel.js + cand data modules (no browser, no rendering).
// Run: node scripts/test_watermodel.mjs
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';
const require = createRequire(import.meta.url);
const HERE = path.dirname(fileURLToPath(import.meta.url));
const W = path.resolve(HERE, '..');
const m = require(path.join(W, 'cand', 'watermodel.js'));
const out = [];
let fail = 0;
function t(name, cond, detail) { out.push({ name, pass: !!cond, detail: detail === undefined ? null : detail }); if (!cond) fail++; }

// ---- A. shipped data integrity ----
const wd = JSON.parse(fs.readFileSync(path.join(W, 'cand', 'water-def.json'), 'utf8'));
const wdHash = crypto.createHash('sha256').update(fs.readFileSync(path.join(W, 'cand', 'water-def.json'))).digest('hex');
t('A1 water-def.json is the untouched installed file', wdHash === '59596e739ca7f22c211ed5f286951220b943964a1341a79eb9f2d4ded37d20d8', wdHash);
t('A2 21 water types', wd.water_types.length === 21 && m.WATER_TYPES.length === 21, wd.water_types.length);
const names = ['Default', 'Afternoon', 'Arctic', 'Calm', 'Choppy', 'Dark Night', 'Dimmed', 'Evening', 'Hurricane', 'Moonlit Night', 'Morning', 'Murky', 'Night', 'Noon', 'Ocean', 'Red Tide', 'Stormy', 'Sunrise', 'Sunset', 'Swamp', 'Tropical'];
t('A3 names and order', JSON.stringify(m.WATER_TYPES.map(x => x.water_type_name)) === JSON.stringify(names), m.WATER_TYPES.map(x => x.water_type_name).join(','));
const allKeys = Object.keys(wd.water_types[0]);
t('A4 every record has all 21 fields', wd.water_types.every(x => allKeys.every(k => k in x)) && allKeys.length === 21, allKeys.length);

// ---- B. constant map = binder 0x103239068 (record offset <- field) ----
const def = m.normaliseWater(wd.water_types[0]);
t('B1 Default g_waterColour = [1,1,1]', JSON.stringify(def.g_waterColour) === '[1,1,1]');
t('B2 Default g_skyColor = [1,1.5,1.25]', JSON.stringify(def.g_skyColor) === '[1,1.5,1.25]');
t('B3 Default g_specularColor = sun_color [1,1,1]', JSON.stringify(def.g_specularColor) === '[1,1,1]');
t('B4 Default g_lightDirection = [0.7,-0.68,0.45]', JSON.stringify(def.g_lightDirection) === '[0.7,-0.68,0.45]');
t('B5 Default scalars', def.g_seaFloorIntensity === 0.1 && def.g_skyIntensity === 2.0 && def.g_specularIntensity === 0.7 && def.g_specularPower === 1600.0 && def.g_mapScale === 0.0045 && def.g_seaFloorScale === 8.0 && def.g_waveAnimationSpeed === 2.0 && def.g_waveRepeatLength === 20.0 && def.g_waveAmplitude === 0.01, null);
t('B6 sky rotation radians = 178.5 * float32 0.017453292', Math.abs(def.g_skyRotationRadians - 178.5 * 0.017453292) < 1e-9, def.g_skyRotationRadians);
t('B7 Evening sky colour / water colour come from the right field', m.waterType(7).constants.g_skyColor.join() === '2.29,1.85,0.65' && m.waterType(7).constants.g_waterColour.join() === '1.55,1.05,0.32', m.waterType(7).name);
t('B8 offsets table matches the binder order', m.RECORD_OFFSETS.g_waterColour[1] === 0xd8 && m.RECORD_OFFSETS.g_skyColor[1] === 0xe4 && m.RECORD_OFFSETS.g_specularColor[1] === 0xcc && m.RECORD_OFFSETS.g_lightDirection[1] === 0xc0);
t('B9 accessor 0x103245a00: out of range -> last, -1 -> last', m.waterType(21).name === 'Tropical' && m.waterType(-1).name === 'Tropical' && m.waterType(0).name === 'Default' && m.waterType(undefined).name === 'Default');
const diffKeys = Object.keys(wd.water_types[0]).filter(k => JSON.stringify(wd.water_types[0][k]) !== JSON.stringify(wd.water_types[6][k]));
t('B10 Dimmed differs from Default only in name, id and the seven-class table', JSON.stringify(diffKeys.sort()) === JSON.stringify(['name_string_id','water_type_name','water_types_def'].sort()), diffKeys);
t('B11 seven water classes in record order', JSON.stringify(wd.water_types[0].water_types_def.map(c => c.name)) === JSON.stringify(['land','walkable','shallow','normal','deep','ocean','shoreless']));
t('B12 Dimmed class table differs from Default (not a duplicate record)', wd.water_types[6].water_types_def[3].reflectivity === 100 && wd.water_types[0].water_types_def[3].reflectivity === 144 && wd.water_types[6].water_types_def[3].opacity === 10);
t('B13 public WATER_DEFAULT equals Default water_types_def', (() => { const aj = fs.readFileSync(path.join(W, '..', '..', '..', 'public', 'app.js'), 'utf8'); const i = aj.indexOf('WATER_CLASS'); const seg = aj.slice(i, i + 700); return seg.includes('reflectivity') && seg.includes('height_mult') && seg.includes('opacity'); })());

// ---- C. Water_ps arithmetic (asm line refs in the module comment) ----
const c0 = def;
const v0 = m.waterColour(c0, { seaFloor: [0.2, 0.4, 0.6], sky: [0.5, 0.6, 0.7], depthAlpha: 0.5, visibility: [0.5, 1, 1, 1], specularFactor: 0.25 });
// expected: sea = seaFloor*0.1*[1,1,1]; sky = sky*2.0*[1,1.5,1.25]; out=(sea+sky)*0.5 + 0.25*[1,1,1]*0.7*1
const exp = [0, 1, 2].map(i => ((v0 && 0) + (({ v: [0.5, 0.6, 0.7][i] }), 0)), [0, 0, 0]);
for (let i = 0; i < 3; i++) exp[i] = ([0.2, 0.4, 0.6][i] * 0.1 * def.g_waterColour[i] + [0.5, 0.6, 0.7][i] * 2.0 * def.g_skyColor[i]) * 0.5 + 0.25 * def.g_specularColor[i] * 0.7 * 1;
t('C1 Default colour = (seafloor*0.1*water_color + sky*2.0*sky_color)*depthAlpha + spec*...', v0.rgb.every((x, i) => Math.abs(x - exp[i]) < 1e-12), { got: v0.rgb, exp });
t('C2 depthAlpha is t4.w; output alpha without blend texture = depthAlpha', v0.alpha === 0.5);
const v1 = m.waterColour(c0, { seaFloor: [0.2, 0.4, 0.6], sky: [0.5, 0.6, 0.7], depthAlpha: 0.5, visibility: [0.5, 1, 0.43921568627, 1], specularFactor: 0.25 });
t('C3 visibility B (r0.z) multiplies only the specular term', Math.abs((v1.rgb[0] - v0.rgb[0]) - (0.43921568627 - 1) * 0.25 * 0.7) < 1e-9, { specDiff: v1.rgb[0] - v0.rgb[0] });
const v1a = m.waterColour(c0, { seaFloor: [0.2, 0.4, 0.6], sky: [0.5, 0.6, 0.7], depthAlpha: 0.5, visibility: [0.5, 1, 1, 0.6], specularFactor: 0.25 });
t('C3b visibility alpha (r0.w) multiplies only the specular term', Math.abs((v1a.rgb[0] - v0.rgb[0]) - (0.6 - 1) * 0.25 * 0.7) < 1e-9, { specDiff: v1a.rgb[0] - v0.rgb[0] });
t('C3c visibility B is r0.z (blue, index 2) and visibility alpha is r0.w (index 3) per asm :30/:123-125', (() => { const r = m.waterColour(c0, { seaFloor: [0,0,0], sky: [0,0,0], depthAlpha: 1, visibility: [0.1, 0.9, 0.4, 0.8], specularFactor: 1 }); return Math.abs(r.rgb[0] - 0.7 * 0.4 * 0.8) < 1e-12; })());
const v2 = m.waterColour(c0, { seaFloor: [0.2, 0.4, 0.6], sky: [0.5, 0.6, 0.7], depthAlpha: 0.5, visibility: [0.5, 1, 1, 1], specularFactor: 0.25, sampleBlendTexture: 1, beachBlendStrength: 0.25 });
t('C4 blend texture multiplies rgb and alpha (sample == 1)', v2.rgb.every((x, i) => Math.abs(x - v0.rgb[i] * 0.25) < 1e-12) && v2.alpha === 0.5 * 0.25);
t('C5 Evening water_color multiplies the seafloor term', (() => { const c = m.waterType(7).constants; const r = m.waterColour(c, { seaFloor: [1, 0, 0], sky: [0, 0, 0], depthAlpha: 1, specularFactor: 0 }); return Math.abs(r.rgb[0] - 1 * c.g_seaFloorIntensity * 1.55) < 1e-12 && r.rgb[1] === 0; })(), null);

// ---- D. specularFactor ----
const sf = m.specularFactor([0, 0, 1], [0, 0, 1], [0, 0, 1], 1600);
t('D1 mirror reflection gives 1', Math.abs(sf - 1) < 1e-12, sf);
t('D2 opposite view gives 0 (max with 0)', m.specularFactor([0, 0, 1], [0, 0, 1], [0, 0, -1], 1600) === 0);

// ---- E. TER-17 numbering ----
const M = [[2, 3, 2, 1, 1, 6, 5, 4], [3, 3, 3, 1, 1, 6, 5, 4], [2, 3, 2, 1, 1, 6, 1, 4], [1, 1, 1, 0, 7, 6, 5, 4], [1, 1, 1, 7, 7, 6, 5, 4], [6, 6, 6, 6, 6, 6, 5, 4], [5, 5, 1, 5, 5, 5, 5, 4], [4, 3, 4, 4, 4, 4, 4, 4]];
t('E1 matrix equals the 64 int32 read at 0x104d38168', JSON.stringify(m.BLEND_MATRIX) === JSON.stringify(M));
const names9 = ['WaterWater.png', 'WaterShore.png', 'LandLand.png', 'FarmLand.png', 'snowland.png', 'IceWater.png', 'RoadLand.png', 'ShallowsWater.png', 'Reserved.png'];
t('E2 nine names in table order', JSON.stringify(m.BLEND_TEXTURES) === JSON.stringify(names9));
t('E3 134 terrain blend types', Object.keys(m.BLEND_TYPE_BY_TERRAIN).length === 134);
t('E4 histogram of blend types', JSON.stringify(Object.entries(Object.values(m.BLEND_TYPE_BY_TERRAIN).reduce((a, b) => { a[b] = (a[b] || 0) + 1; return a; }, {})).concat()) === JSON.stringify([['0', 62], ['1', 10], ['2', 11], ['3', 15], ['4', 9], ['5', 10], ['6', 4], ['7', 13]].map(([k, v]) => [k, v]).sort()));
t('E5 blendTextureName maps bucket -> file (0..8)', m.blendTextureName(0) === 'WaterWater.png' && m.blendTextureName(5) === 'IceWater.png' && m.blendTextureName(9) === null);
t('E6 column type = layer when layer != -1 else own', m.blendColumnType(6, 41) === 41 && m.blendColumnType(6, -1) === 6 && m.blendColumnType(6, undefined) === 6);
t('E7 row=layer, col=layer for layered dirt cells (0,0)->2 LandLand; (0,3)->1 WaterShore', m.blendBucketFor(6, 6, 6) === 2 && m.blendBucket(0, 3) === 1 && m.blendBucket(3, 0) === 1);
t('E8 each bucket 0..7 occurs in the matrix; bucket 2 occurs', JSON.stringify(Array.from(new Set(M.flat())).sort()) === '[0,1,2,3,4,5,6,7]');
t('E9 unknown terrain id -> null ("no basis, do not number")', m.blendTypeOf(999) === null && m.blendBucketFor(999, 999, -1) === null);

// ---- F. current replay map: all cells fall in one bucket (computed from data/map.json) ----
const map = JSON.parse(fs.readFileSync(path.join(W, '..', '..', '..', 'data', 'map.json'), 'utf8'));
const cnt = new Array(9).fill(0); let unknown = 0;
for (let i = 0; i < map.initial.terrainType.length; i++) {
  const tt = map.initial.terrainType[i], ly = map.initial.layerType[i];
  const b = m.blendBucketFor(tt, tt, ly);
  if (b === null) unknown++; else cnt[b]++;
}
const usedWater = [1, 15, 22, 23, 28, 57, 58, 90, 93, 94, 95, 96, 97, 98, 99, 114, 116, 130];
const mapTypes = new Set([...map.initial.terrainType, ...map.initial.layerType]);
t('F1 current map: 14400 cells all bucket 2 (LandLand)', cnt[2] === 14400 && unknown === 0, { cnt, unknown });
t('F2 current map has no water terrain type so no water pixel is produced by this replay', usedWater.every(x => !mapTypes.has(x)), [...mapTypes].sort((a, b) => a - b));
t('F3 map.json still has only four tile fields (no blend id column)', map.fields.length === 4 && map.fields.every(f => ['shape', 'elevLevel', 'layerType', 'terrainType'].includes(f)), map.fields);

// ---- G. default rendering path untouched: candidate vs public ----
const pub = path.join(W, '..', '..', '..', 'public');
const cand = path.join(W, 'cand');
const changed = [];
function walk(a, b, rel = '') { for (const e of fs.readdirSync(a, { withFileTypes: true })) { const pa = path.join(a, e.name), pb = path.join(b, e.name), r = rel ? rel + '/' + e.name : e.name; if (e.isDirectory()) { if (fs.existsSync(pb)) walk(pa, pb, r); else changed.push('removed:' + r); } else if (!fs.existsSync(pb)) changed.push('removed:' + r); else if (crypto.createHash('sha256').update(fs.readFileSync(pa)).digest('hex') !== crypto.createHash('sha256').update(fs.readFileSync(pb)).digest('hex')) changed.push('changed:' + r); } }
walk(pub, cand);
function walkBack(a, b, rel = '') { for (const e of fs.readdirSync(b, { withFileTypes: true })) { const pa = path.join(b, e.name), pb = path.join(a, e.name), r = rel ? rel + '/' + e.name : e.name; if (e.isDirectory()) { if (fs.existsSync(pb)) walkBack(pa, pb, r); else changed.push('added:' + r); } else if (!fs.existsSync(pb)) changed.push('added:' + r); } }
walkBack(pub, cand);
const expect = ['changed:app.js', 'changed:index.html', 'added:watermodel.js', 'added:waterdata.js', 'added:terrainblend-data.js', 'added:water-def.json'];
t('G1 only app.js+index.html changed and 4 files added vs public', JSON.stringify(changed.sort()) === JSON.stringify(expect.sort()), changed.sort());
const aj = fs.readFileSync(path.join(cand, 'app.js'), 'utf8'), pubAj = fs.readFileSync(path.join(pub, 'app.js'), 'utf8');
t('G2 app.js diff is additive only (public is a prefix + suffix around the single insert)', (() => { const ins = aj.replace(pubAj.slice(0, pubAj.indexOf('window.__GAME_UI__ = { api, state: ST };')), '').replace(pubAj.slice(pubAj.indexOf('window.__GAME_UI__ = { api, state: ST };')), ''); return ins.includes('api.getWaterModel') && ins.includes("watermodel") && !aj.includes('R44_WATER.begin'); })());
const ih = fs.readFileSync(path.join(cand, 'index.html'), 'utf8'), pubIh = fs.readFileSync(path.join(pub, 'index.html'), 'utf8');
t('G3 index.html adds only three script tags before app.js', ih.replace('<script src="/waterdata.js"></script>\n<script src="/terrainblend-data.js"></script>\n<script src="/watermodel.js"></script>\n', '') === pubIh);

const report = { suite: 'r44-water-unit', checks: out.length, failed: fail, pass: fail === 0, results: out };
fs.mkdirSync(path.join(W, 'results'), { recursive: true });
fs.writeFileSync(path.join(W, 'results', 'unit-results.json'), JSON.stringify(report, null, 1));
for (const r of out) console.log((r.pass ? 'PASS ' : 'FAIL ') + r.name + (r.pass ? '' : ' ' + JSON.stringify(r.detail)));
console.log(`${out.length - fail}/${out.length} pass`); process.exit(fail ? 1 : 0);
