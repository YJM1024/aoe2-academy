#!/usr/bin/env python3
"""r44-sprites: re-extract the facts used in REPORT.md from read-only inputs.
Inputs (read-only):
  - macOS game binary (path below)
  - playback/assetpack/sprites/<id>/meta.json + atlas-damage.png
  - playback/game-ui/data/assetpack/sprite-<id>.json
Outputs: results/evidence.json
"""
import json, os, struct, sys, hashlib
from pathlib import Path

AOE = Path(__file__).resolve().parents[6]
ROOT = AOE / 'playback'
BIN = Path('/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II')
BASE = 0x100000000

def rd(va, n):
    with open(BIN, 'rb') as f:
        f.seek(va - BASE); return f.read(n)

def decode_png(path):
    import zlib
    b = Path(path).read_bytes()
    assert b[:8] == b'\x89PNG\r\n\x1a\n'
    pos = 8; idat = b''; w = h = bit = ct = None
    while pos < len(b):
        ln = struct.unpack('>I', b[pos:pos+4])[0]; typ = b[pos+4:pos+8]; data = b[pos+8:pos+8+ln]; pos += 12 + ln
        if typ == b'IHDR':
            w, h, bit, ct, _, _, il = struct.unpack('>IIBBBBB', data)
            assert bit == 8 and il == 0 and ct in (0, 2, 4, 6), (bit, ct, il)
        elif typ == b'IDAT': idat += data
        elif typ == b'IEND': break
    ch = {0: 1, 2: 3, 4: 2, 6: 4}[ct]
    raw = zlib.decompress(idat); stride = w * ch
    out = bytearray(h * stride); prev = bytearray(stride)
    for y in range(h):
        ft = raw[y*(stride+1)]; line = bytearray(raw[y*(stride+1)+1:(y+1)*(stride+1)])
        if ft == 1:
            for i in range(ch, stride): line[i] = (line[i] + line[i-ch]) & 255
        elif ft == 2:
            for i in range(stride): line[i] = (line[i] + prev[i]) & 255
        elif ft == 3:
            for i in range(stride): line[i] = (line[i] + ((line[i-ch] if i >= ch else 0) + prev[i]) // 2) & 255
        elif ft == 4:
            for i in range(stride):
                a = line[i-ch] if i >= ch else 0; b2 = prev[i]; c = prev[i-ch] if i >= ch else 0
                pa = abs(b2 - c); pb = abs(a - c); pc = abs(a + b2 - 2*c)
                pr = a if (pa <= pb and pa <= pc) else (b2 if pb <= pc else c)
                line[i] = (line[i] + pr) & 255
        out[y*stride:(y+1)*stride] = line; prev = line
    return w, h, ch, bytes(out)

def main():
    out = {}
    # 1) g_spriteTintColors: static float4[8] at 0x104d2fab8 (referenced by 0x10290a71c)
    raw = rd(0x104d2fab8, 8 * 16)
    vals = struct.unpack('<32f', raw)
    out['spriteTintColors'] = {
        'va': '0x104d2fab8', 'section': '__DATA_CONST',
        'items': [[round(x, 7) for x in vals[i*4:(i+1)*4]] for i in range(8)],
        'raw_hex': raw.hex(),
    }
    # 2) terrain tint / option CC binding evidence: 3 floats copied to g_terrainTintColor
    out['terrainTint'] = {'getter': '0x102906f98', 'copyCaller': '0x102957fb0', 'copyTo': 'g_terrainTintColor', 'status': 'source object fields unresolved'}
    # 3) damage layer availability: assetpack (full) vs game-ui data (lite web metadata)
    full = ROOT / 'assetpack' / 'sprites'
    lite = ROOT / 'game-ui' / 'data' / 'assetpack'
    full_ids = [p.name for p in full.iterdir() if p.is_dir()]
    dmg_present, unk_present, total = 0, 0, 0
    for sid in full_ids:
        mp = full / sid / 'meta.json'
        if not mp.exists(): continue
        try: m = json.loads(mp.read_text())
        except Exception: continue
        total += 1
        L = m.get('layers') or {}
        if isinstance(L, dict):
            d = L.get('damage') or {}
            if isinstance(d, dict) and d.get('present'): dmg_present += 1
            u = L.get('unknown04') or {}
            if isinstance(u, dict) and u.get('present'): unk_present += 1
    lite_n, lite_dmg = 0, 0
    for p in sorted(lite.glob('sprite-*.json')):
        try: d = json.loads(p.read_text())
        except Exception: continue
        lite_n += 1
        for pg in d.get('pages', []):
            if isinstance(pg, dict) and 'damage' in pg: lite_dmg += 1; break
    out['damageLayers'] = {
        'assetpack_sprites_total': total,
        'assetpack_damage_present': dmg_present,
        'assetpack_unknown04_present': unk_present,
        'lite_sprite_json_total': lite_n,
        'lite_sprite_json_with_damage': lite_dmg,
    }
    # 4) sample damage atlas content: sprites with damage layer
    sample = {}
    for sid in ('9006', '9007', '9008'):
        p = full / sid / 'atlas-damage.png'
        if not p.exists(): continue
        try:
            w, h, ch, px = decode_png(p)
            n = w * h
            nza = 0; rgbnz = 0; sums = [0, 0, 0]
            rvals = {}
            for i in range(n):
                o = i * ch
                r, g = px[o], px[o+1]
                a = px[o+ch-1]
                if a > 0:
                    nza += 1; sums[0] += r; sums[1] += g
                    if ch >= 3: sums[2] += px[o+2]
                    if r or g or (ch >= 3 and px[o+2]): rgbnz += 1
                    rvals[r] = rvals.get(r, 0) + 1
            top = sorted(rvals.items(), key=lambda kv: -kv[1])[:6]
            sample[sid] = {'size': [w, h], 'channels': ch, 'pixels': n, 'alpha_nonzero': nza, 'rgb_nonzero_alpha': rgbnz,
                           'mean_rgb': [round(v / max(1, nza), 2) for v in sums] if nza else None,
                           'top_r_values': top}
        except Exception as e:
            sample[sid] = {'error': str(e)}
    out['damageAtlasSample'] = sample
    outp = AOE / 'playback' / 'game-ui' / 'work' / 'r44' / 'sprites' / 'results' / 'evidence.json'
    outp.parent.mkdir(parents=True, exist_ok=True)
    outp.write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(json.dumps({k: (v if k != 'spriteTintColors' else v['items']) for k, v in out.items()}, ensure_ascii=False, indent=1))

if __name__ == '__main__':
    main()
