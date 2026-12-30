#!/usr/bin/env python3
"""Dump binary health-bar colour index tables with original.pal RGB for the record."""
import json
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
PAL="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/AgeOfEmpires2Data/resources/_common/palettes/original.pal"
BASE=0x100000000
b=open(BIN,'rb').read()
lines=open(PAL).read().splitlines()
assert lines[0]=='JASC-PAL' and lines[2]=='256'
cols=[tuple(int(x) for x in l.split()) for l in lines[3:259]]
hx=lambda i:'#%02x%02x%02x'%cols[i]
out=["# Health-bar colour tables (binary index tables + original.pal JASC-PAL)",
     "# original.pal sha256 08251deb0ba2ebab6ac7326053ab12934d33d1215889c6f13c65e88d91fbc939",
     "# Runtime lookup: [0x105695e20] -> [+0x318] -> +0xc: u32[256] (alpha 0xff forced when high byte 0).",
     "# SetHealthBarColors 0x10340b2a4: [obj+0x638]=fill idx, [obj+0x63c]=trough idx, [obj+0x640]=third idx.",
     "# Classic(vis==1): fill=0xf1(241 green), trough=0x24(36 red) from bytes 0x104d38000+0x164/+0x163.",
     "# Dropdown 1..3 -> table 0x104a0b590 -> C,B,D; else table A indexed by player-1 (or 8 bytes).",
     "# SubmitStatusBar 0x1029145c4: fill and trough submitted with alpha byte 0x80; third idx = 0 -> white."]
for name,va in [("A",0x104654590),("B",0x1046545d0),("C",0x104654610),("D",0x104654650)]:
    vals=[int.from_bytes(b[va-BASE+4*i:va-BASE+4*i+4],'little') for i in range(16)]
    out.append(f"\n## Table {name} @0x{va:x}")
    for i,v in enumerate(vals):
        out.append(f"  [{i:2d}] idx={v:3d}  {hx(v)}")
    out.append("  raw u32: "+", ".join(str(v) for v in vals))
out.append("\n## Classic mode constants (byte @ 0x104d38000)")
for off in (0x160,0x161,0x162,0x163,0x164):
    v=b[0x104d38000-BASE+off]
    out.append(f"  +0x{off:x} = {v} (0x{v:02x}) -> {hx(v)}")
open('evidence/hp-color-tables.txt','w').write("\n".join(out)+"\n")
print("\n".join(out))
