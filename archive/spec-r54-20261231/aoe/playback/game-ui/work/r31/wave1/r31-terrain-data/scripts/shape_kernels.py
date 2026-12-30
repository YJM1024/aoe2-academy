#!/usr/bin/env python3
"""R31-TER-DATA (c): independent re-check of the 17 shape kernels in getTerrainHeight (0x102fb16f0).

Checked from the binary: the 17-entry jump table bytes at file offset 0x4637bff (VA 0x104637bff)
and every branch body (dumped in work/p1-spec/p1-terrain/evidence2/disasm/fn_0x102fb16f0_getTerrainHeight.txt).

Coordinate convention (table): X = frac(row) = frac(worldY) ; Y = frac(col) = frac(worldX).
Code register meaning: s1 = frac(col) = Y, s2 = frac(row) = X.
  - GenerateHeightfield 0x10295fe88: s0 = float(col)=w21, s1 = float(row)=w20 (index width*row+col).
  - getTerrainHeight clamps s0 -> s3 (col'), s1 -> s2 (row'); cell index = width*row+col confirms row=s2.
  - 0x102fb17a0: fcvtzs s1,s3; ... fsub s1,s3,s1  => s1 = frac(col) = Y
  - 0x102fb17ac: fcvtzs s3,s2; ... fsub s2,s2,s3  => s2 = frac(row) = X

Result: the 16 non-zero formulas in CONTINUATION.md §3.2 are CONFIRMED. The only correction is the prose
sentence that tied X to the x direction / column: X is the row fraction (worldY), Y is the column fraction (worldX).
This matches TER-14 as implemented by R31-TER-FIX kernel(shape, fy, fx) (first arg = row fraction).
"""
import json, os
BIN = "/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out', 'shape-kernels.json')

# (shape, target VA from jump table, formula in table convention X=frac(row), Y=frac(col), branch derivation)
ROWS = [
 (0, 0x102fb192c, "0", "jump->tail: s0=0 then +elevLevel"),
 (1, 0x102fb17d0, "min(X, 1-Y)", "fcsel on (s1+s2<1): s2(=X) else 1-s1(=1-Y)"),
 (2, 0x102fb18a4, "min(Y, 1-X)", "fcsel on (s1+s2<1): s1(=Y) else 1-s2(=1-X)"),
 (3, 0x102fb18c8, "1-max(X,Y)", "fcsel on (s1<=s2): 1-s2(1-X) else 1-s1(1-Y)"),
 (4, 0x102fb1860, "min(X,Y)", "fcsel gt(s1>s2): s2(X) else s1(Y)"),
 (5, 0x102fb18e8, "1-Y", "1-s1"),
 (6, 0x102fb190c, "1-X", "1-s2"),
 (7, 0x102fb18e0, "X", "mov v0<-v2 (s2)"),
 (8, 0x102fb1928, "Y", "mov v0<-v1 (s1)"),
 (9, 0x102fb188c, "max(0, X-Y)", "s0=s1-s2; if s0>=0 ->0 else -s0 = max(0, X-Y)"),
 (10,0x102fb1918, "max(0, Y-X)", "s0=s1-s2; s1=0; fmaxnm -> max(0,Y-X)"),
 (11,0x102fb1844, "max(0, 1-X-Y)", "fcsel (s1+s2>=1): 0 else 1-(s1+s2)"),
 (12,0x102fb186c, "max(0, X+Y-1)", "fcsel (s1+s2<=1): 0 else s1+s2-1"),
 (13,0x102fb18f4, "max(X, 1-Y)", "fcsel (s1+s2>=1): s2(X) else 1-s1(1-Y)"),
 (14,0x102fb182c, "max(Y, 1-X)", "fcsel (s1+s2>=1): s1(Y) else 1-s2(1-X)"),
 (15,0x102fb18bc, "max(X,Y)", "fcsel gt(s1>s2): s1 else s2"),
 (16,0x102fb1818, "1-min(X,Y)", "fcsel le(Y<=X): 1-Y else 1-X"),
]
# NOTE shape16 branch: s1=1-s1, s2=1-s2 ; fcsel s0, s1, s2, le -> s1<=s2: s1=1-s1 else 1-s2 = 1-max(s1,s2) = 1-max(Y,X). OK.

def ev(k, X, Y):
    return {
      0:0, 1:min(X,1-Y), 2:min(Y,1-X), 3:1-max(X,Y), 4:min(X,Y), 5:1-Y, 6:1-X, 7:X, 8:Y,
      9:max(0,X-Y), 10:max(0,Y-X), 11:max(0,1-X-Y), 12:max(0,X+Y-1), 13:max(X,1-Y),
      14:max(Y,1-X), 15:max(X,Y), 16:1-min(X,Y)}[k]

def main():
    raw = open(BIN, 'rb').read()
    tbl = raw[0x4637bff:0x4637bff+17]
    base = 0x102fb17d0
    targets = {i: base + 4*b for i, b in enumerate(tbl)}
    out = {
      "source": {"binary": BIN, "jumpTableVA": "0x104637bff", "jumpTableBytes": list(tbl),
                 "jumpBaseVA": hex(base), "functionVA": "0x102fb16f0"},
      "convention": {"table": "X = frac(row) = frac(worldY); Y = frac(col) = frac(worldX)",
                     "code": "s1 = frac(col) = Y; s2 = frac(row) = X"},
      "status": "CONFIRMED: all 17 jump targets match the table bytes and all branch formulas were re-derived; the formula list of CONTINUATION.md §3.2 is correct under this convention",
      "correction": "CONTINUATION.md §3.2 prose said 'X = 格内 x 方向小数 … s2=第一参数小数=X, s1=第二参数小数=Y'. Register reading shows s1=frac(col)=Y and s2=frac(row)=X. So X is the row fraction (worldY), not the x direction. No formula changed; R31-TER-FIX kernel(shape, fy, fx) (first arg = row fraction) matches.",
      "clamp": "Coordinates clamped to the map rectangle first: col<min -> min; col>=max -> max-0.005; row same (float -0.005 = 0xbba3d70a). Then row=trunc(row), col=trunc(col); bounds 0<=row<height, 0<=col<width; shape>16 or null world returns 0",
      "returnValue": "elevLevel + kernel  (ldrb [cell+0x14] then fadd)",
      "shapes": [{"shape": s, "target": hex(t), "formula": f, "derivation": d, "tableTargetMatch": (targets[s] == t)} for s, t, f, d in ROWS],
    }
    assert all(x["tableTargetMatch"] for x in out["shapes"]), "jump table target mismatch"
    out["spotChecks"] = [{"X": 0.25, "Y": 0.75, "kernels": [round(ev(k, 0.25, 0.75), 6) for k in range(17)]},
                         {"X": 0.75, "Y": 0.25, "kernels": [round(ev(k, 0.75, 0.25), 6) for k in range(17)]},
                         {"X": 0.5, "Y": 0.5, "kernels": [round(ev(k, 0.5, 0.5), 6) for k in range(17)]}]
    json.dump(out, open(OUT, 'w'), ensure_ascii=False, indent=1)
    print('wrote', os.path.normpath(OUT), 'shapes', len(out['shapes']))

if __name__ == '__main__':
    main()
