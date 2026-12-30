#!/usr/bin/env python3
"""Extract the Wwise curve-evaluation code from the installed AoE2:DE main binary.

Reads the original game binary read-only; writes evidence under ../results.
Requires capstone (run with .venv-mac/bin/python).

Addresses (arm64, VA = file offset + 0x100000000; __TEXT has file offset 0 == VA 0x100000000):
  0x101136258  CAkConversionTable::Set/init  (copies header byte 0xc = eScaling, then calls builder)
  0x101136414  per-segment coefficient builder  (points: 12 bytes each: From float, To float, Interp int;
                                                 coefficients: k=1/(x1-x0), d=0.5*(y1-y0) for Exp1)
  0x10112b44c  value lookup + scaling            (scaling byte == 2 -> dB)
  0x10112b72c  interpolation helper              (interp 6 == Exp1: (t*t+t)*d + y0)
  0x10112b580  fast log10 used by the dB scaling (20*log10(1+y))
"""
import json, os, struct
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN

BIN = ("/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/"
       "AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "results")

RANGES = {
    "builder":   (0x101136414, 0x101136578),
    "evaluator": (0x10112b44c, 0x10112b614),
    "helper":    (0x10112b72c, 0x10112b978),
    "constructor": (0x101136258, 0x101136414),
}

def main():
    os.makedirs(OUT, exist_ok=True)
    data = open(BIN, "rb").read()
    md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
    for name, (a, b) in RANGES.items():
        lines = [f"{i.address:#x}: {i.mnemonic}\t{i.op_str}"
                 for i in md.disasm(data[a - 0x100000000:b - 0x100000000], a)]
        open(os.path.join(OUT, f"asm-{name}.txt"), "w").write("\n".join(lines) + "\n")
    out = {
        "binary": BIN,
        "ranges": {k: [hex(v[0]), hex(v[1])] for k, v in RANGES.items()},
        "points_layout": "12 bytes: [0] From f32 [4] To f32 [8] Interp enum",
        "interp_enum": {"4": "Linear", "6": "Exp1", "9": "Constant", "2": "Log1"},
        "scaling_enum_byte_0xc": {"0": "none", "2": "linear->dB: 20*log10(1+v) via fast polynomial", "3": "dB->linear"},
        "source": "disassembly of installed arm64 main binary; see asm-*.txt",
    }
    json.dump(out, open(os.path.join(OUT, "curve-disassembly-index.json"), "w"), indent=1)
    print("written", os.path.abspath(OUT))

if __name__ == "__main__":
    main()
