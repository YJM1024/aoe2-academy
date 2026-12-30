#!/usr/bin/env node
// R42-TER evidence collection (read-only on the installed game and on public/).
// Outputs results/evidence.json with provenance (paths, hashes, offsets).
import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto';
const HERE = path.dirname(new URL(import.meta.url).pathname);
const ROOT = path.resolve(HERE, '..', '..', '..', '..', '..', '..');      // aoe
const GUI = path.join(ROOT, 'playback', 'game-ui');
const GAME = '/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE';
const RES = path.join(GAME, 'AgeOfEmpires2Data', 'resources', '_common', 'terrain');
const BIN = path.join(GAME, 'Age Of Empires II.app', 'Contents', 'MacOS', 'Age Of Empires II');
const sha = (b) => crypto.createHash('sha256').update(b).digest('hex');
const out = { generatedAt: new Date().toISOString() };

// 1) COL-02: diffuse/ambient/base constants, read straight from the arm64 binary (VA -> file offset; __TEXT at 0x100000000, fileoff 0)
{
  const buf = fs.readFileSync(BIN);
  const va = 0x104614660n, off = Number(va - 0x100000000n);
  const b = buf.subarray(off, off + 36);
  const f = []; for (let i = 0; i < 9; i++) f.push(b.readFloatLE(i * 4));
  out.col02 = { binary: BIN, sha256: sha(buf), size: buf.length, vaddr: '0x' + va.toString(16), fileOffset: '0x' + off.toString(16),
    bytesHex: b.toString('hex'), diffuse: f.slice(0, 3), ambient: f.slice(3, 6), base: f.slice(6, 9),
    interpretation: 'contiguous float triples: diffuse(0..2), ambient(3..5), base(6..8); COL-02 formula diffuse*l+ambient+base' };
}

// 2) COL-22: shipped colorpresets.json vs game colorcorrection.json (19 presets, every field)
{
  const a = JSON.parse(fs.readFileSync(path.join(GUI, 'public', 'colorpresets.json'), 'utf8'));
  const raw = fs.readFileSync(path.join(RES, 'colorcorrection_json', 'colorcorrection.json'));
  const g = JSON.parse(raw.toString('utf8'));
  const gl = g.correction_types || g.correctionTypes || g;
  const al = Array.isArray(a.presets) ? a.presets : (Array.isArray(a) ? a : a.correction_types || Object.values(a));
  const namesA = al.map(p => p.name), namesG = Array.isArray(gl) ? gl.map(p => p.name) : Object.keys(gl);
  let diffs = 0, fields = 0;
  const pick = (src, n) => Array.isArray(src) ? src.find(p => p.name === n) : src[n];
  for (const p of al) { const q = pick(gl, p.name); if (!q) { diffs++; continue; } for (const k of Object.keys(p)) { fields++; if (JSON.stringify(p[k]) !== JSON.stringify(q[k])) diffs++; } }
  out.col22 = { gameFile: path.join(RES, 'colorcorrection_json', 'colorcorrection.json'), gameSha256: sha(raw),
    shipped: 'public/colorpresets.json', shippedSha256: sha(fs.readFileSync(path.join(GUI, 'public', 'colorpresets.json'))),
    presets: al.length, fieldsCompared: fields, differingFields: diffs, names: namesA, gameNames: namesG };
}

// 3) COL-14/15: water definitions exist in the installed game; list type names + Default water type
{
  const raw = fs.readFileSync(path.join(RES, 'water_json', 'water_def.json'));
  const w = JSON.parse(raw.toString('utf8'));
  const types = Object.keys(w);
  out.water = { gameFile: path.join(RES, 'water_json', 'water_def.json'), gameSha256: sha(raw), topKeys: types,
    waterTypeCount: Array.isArray(w.water_types) ? w.water_types.length : (w.water_types ? Object.keys(w.water_types).length : null) };
}

// 4) TER-17 / TER-18: blend names in the binary's fixed table order and files present on disk; terrain table coverage
{
  const blends = fs.readdirSync(path.join(ROOT, 'playback', 'assets', 'extracted', 'terrain', 'blends')).sort();
  const masks = fs.readdirSync(path.join(ROOT, 'playback', 'assets', 'extracted', 'terrain', 'masks')).sort();
  const tt = JSON.parse(fs.readFileSync(path.join(GUI, 'work', 'r41', 'color-terrain', 'cand', 'assets', 'terrain', 'terrain-types.json'), 'utf8'));
  const used = new Set(tt.map(e => e.overlayMaskName || 'blend_mask_01.png'));
  out.terrain = { terrainTypes: tt.length, distinctMasksUsed: used.size,
    masksMissingOnDisk: [...used].filter(m => !masks.includes(m)),
    nullMaskEntries: tt.filter(e => !e.overlayMaskName).map(e => e.index),
    layerIdsUsedByThisReplay: [...new Set(JSON.parse(fs.readFileSync(path.join(GUI, 'data', 'map.json'), 'utf8')).initial.layerType)].filter(x => x >= 0),
    blendFilesOnDisk: blends, maskFilesOnDisk: masks,
    nineNameTable: ['WaterWater','WaterShore','LandLand','FarmLand','snowland','IceWater','RoadLand','ShallowsWater','Reserved'],
    extraBlendOnDisk: blends.filter(b => !['waterwater','watershore','landland','farmland','snowland','icewater','roadland','shallowswater','reserved'].includes(b.replace('.png',''))) };
}
fs.writeFileSync(path.join(HERE, '..', 'results', 'evidence.json'), JSON.stringify(out, null, 1));
console.log(JSON.stringify(out, null, 1).slice(0, 3000));
