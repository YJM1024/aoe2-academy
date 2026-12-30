#!/usr/bin/env python3
"""R31-TER-DATA: dump the engine's fixed blend-bucket matrix (8x8 int32) used by
GenerateBlendTextureLayers (0x10295cf38) to choose which of the 9 fixed blend textures a cell uses.

Source: local AGE2DE binary at file offset corresponding to VA 0x104d38168 (__DATA_CONST).
Indexing proven by disassembly 0x10295d6cc..0x10295d6fc:
    row  (x8 lsl#5) = desc+0x64 of the covering layer terrain ([sp+0x70] layer terrain id, own type if layer==-1)
    col  (x9 lsl#2) = [sp+0x60]    = desc+0x64 of the cell's own terrainType (set at 0x10295d06c..0x10295d074)
    bucket = matrix[row*8+col] -> 9 buckets at sp+0xd0 (stride 0x18)
"""
import json, os, struct
BIN = "/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
VA = 0x104d38168
VAL_VMADDR = 0x104afc000
VAL_FILEOFF = 0x4afc000
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out', 'blend-matrix.json')
BLEND_NAMES = ["WaterWater", "WaterShore", "LandLand", "FarmLand", "snowland", "IceWater", "RoadLand", "ShallowsWater", "Reserved"]
def main():
    raw = open(BIN, 'rb').read()
    off = VA - VAL_VMADDR + VAL_FILEOFF
    vals = struct.unpack_from('<64i', raw, off)
    rows = [list(vals[r*8:r*8+8]) for r in range(8)]
    out = {
        "source": {"binary": BIN, "va": hex(VA), "fileOffset": hex(off), "vmaddr": hex(VAL_VMADDR), "fileoff": hex(VAL_FILEOFF)},
        "decode": "bucket = matrix[row*8+col]; row = blend_type(desc+0x64) of the covering layer terrain selected for this cell (own type when layer==-1), col = blend_type(desc+0x64) of the cell's own terrainType. Rationale: desc+0x60 is the priority (times 1000 as sort key, matches DAT blend_priority == drawLevel 80..199), desc+0x64 is used as an 0..7 matrix index and matches DAT blend_type 0..7.",
        "blendTextureNames": BLEND_NAMES,
        "matrix8x8": rows,
        "diagonal": [rows[i][i] for i in range(8)],
    }
    json.dump(out, open(OUT, 'w'), ensure_ascii=False, indent=1)
    print('wrote', os.path.normpath(OUT), 'diag', out['diagonal'])
if __name__ == '__main__':
    main()
