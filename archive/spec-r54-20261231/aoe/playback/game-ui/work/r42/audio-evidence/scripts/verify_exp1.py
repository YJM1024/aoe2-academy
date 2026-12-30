#!/usr/bin/env python3
"""Reference evaluation of the two curve shapes found in the init bank, following
the arm64 game code disassembled by extract_curve_evidence.py.

Outputs ../results/exp1-engine-samples.json:
  * exact:  y = y0 + 0.5*t*(t+1)*(y1-y0); dB = 20*log10(1+y)
  * engine: same, then the engine's own fast log10 polynomial (bit-hack log2 +
            polynomial) in float32, as at 0x10112b580-0x10112b604.
No runtime was started; this is arithmetic replay of the static instructions.
"""
import json, math, os, struct

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "results")


def f32(x):
    return struct.unpack("<f", struct.pack("<f", x))[0]


def bits(x):
    return struct.unpack("<I", struct.pack("<f", x))[0]


def frombits(w):
    return struct.unpack("<f", struct.pack("<I", w & 0xFFFFFFFF))[0]


def engine_db_from_lin(v):
    """0x10112b580-0x10112b608, scaling byte == 2, v in [-1, 1]."""
    s3 = 1.0 if v < 0 else -1.0                       # fcsel s3, s2(+1), s1(-1), lt -> +1 when negative
    a = f32(f32(max(-1.0, min(1.0, v))) * s3 + 1.0)  # fmadd s0, s0, s3, s2
    w8 = bits(a)
    m = frombits(0x3F800000 | (w8 & 0x7FFFFF))       # bfxil into 1.0
    e = (w8 >> 23) - 127
    c1 = frombits(0x3F943D3B)
    c2 = frombits(0xBF943D3B)
    num = f32(f32(m * m) * f32(c1 * m) + c2)         # fmadd s4, s4, s5, s6
    den = f32(m + 1.0)                               # fadd s2, s0, s2
    den = f32(m * den + den)                         # fmadd s2, s0, s2, s2
    den = f32(m * den + den)                         # fmadd s0, s0, s2, s2
    log2v = f32(num / den)                           # fdiv s0, s4, s0
    log10v = f32(f32(float(e)) * frombits(0x3E9A209B) + log2v)   # log10(2)
    return f32(f32(20.0 * s3) * log10v)              # fmul s1, s3, s0 ; fmul s0


def curve(pct, y0, y1):
    t = f32(pct / 100.0)
    y = f32(y0 + 0.5 * t * (t + 1.0) * (y1 - y0))
    exact = 20.0 * math.log10(1.0 + y) if 1.0 + y > 0 else None
    eng = engine_db_from_lin(y) if 1.0 + y > 0 else None
    return {"percent": pct, "t": t, "raw_y": y, "dB_exact": exact, "dB_engine_poly": eng}


def main():
    curves = [("music_3991942870", -1.0, 0.0),
              ("sound_393239870", -1.0, 0.0),
              ("voice_1534528548", -1.0, 0.0),
              ("ui_1551306167", -0.999, 0.0)]
    out = {"source": "static disassembly, see asm-builder.txt / asm-evaluator.txt / asm-helper.txt",
           "raw_formula": "y = y0 + 0.5*t*(t+1)*(y1-y0), t=(pct-x0)/(x1-x0)",
           "scale_formula": "dB = 20*log10(1+y)  (0x10112b580 branch, scaling==2)",
           "curves": {}}
    for name, y0, y1 in curves:
        out["curves"][name] = [curve(p, y0, y1) for p in (0, 10, 25, 50, 75, 90, 100)]
    json.dump(out, open(os.path.join(OUT, "exp1-engine-samples.json"), "w"), indent=1)
    for name, _, _ in curves:
        print(name)
        for r in out["curves"][name]:
            print("  %3d%%  y=%-10.6f dB_exact=%s dB_engine=%s" % (
                r["percent"], r["raw_y"],
                "None" if r["dB_exact"] is None else "%.4f" % r["dB_exact"],
                "None" if r["dB_engine_poly"] is None else "%.4f" % r["dB_engine_poly"]))


if __name__ == "__main__":
    main()
