#!/usr/bin/env python3
"""Extract the Wwise Meter ballistic state machine constant table + per-share params.

Evidence: Age Of Empires II (macOS arm64, Wwise 2025.1.6 static lib).
  - AkMeterFX.cpp path string @ file 0x410e7e5 (VA 0x10410e7e5) referenced from 0x1010f71a0..0x1010f748c.
  - Ballistic step function entry 0x1010f71a0 (reads [x1,#8] hold, [x1,#0xc] attack, [x1,#0x10] release).
  - Called from ExecuteA 0x1010f7a74 and ExecuteB(0x1010f8ce4, 0x1010f8d08, 0x1010f8d38, 0x1010f8d74, 0x1010f8da4).
Outputs results/meter-ballistic-model.json (switching-curve table read from 0x1010f7264..0x1010f738c).
"""
import json, struct, os, pathlib
HERE = pathlib.Path(__file__).resolve().parent
RES = HERE.parent / 'results'
BIN = '/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II'
d = open(BIN, 'rb').read()
TEXT_VA = 0x100000000

def f32(va):
    return struct.unpack_from('<f', d, va - TEXT_VA)[0]

def u32(va):
    return struct.unpack('<I', struct.pack('<f', f32(va)))[0]

# Switching-curve table: 8 float constants assembled by fmov/movk at 0x1010f72f0..0x1010f7384.
# 0x1010f72f0: w11 = 0x3de38e39 (0x8e39 | 0x3de3<<16) -> 1/9; then 0x1010f7308: (8-i) multiplier.
C_ONE_NINTH = struct.unpack('<f', bytes.fromhex('398ee33d'))[0]

# Attach each share's ballistics (from results/init-fx-static.json: field offsets within param block).
fx = json.load(open(RES / 'init-fx-static.json'))
shares = {}
for sid, s in fx['fxShareSets'].items():
    if str(s['fxId']) != '8454147':
        continue
    f = {x['name']: x['value'] for x in s['fields']}
    shares[sid] = {
        'gameParam': int(f['BallisticParams.uGameParamID']),
        'attack': float(f['BallisticParams.fAttack']),
        'hold': float(f['BallisticParams.fHold']),
        'release': float(f['BallisticParams.fRelease']),
        'min': float(f['BallisticParams.fMin']),
        'max': float(f['BallisticParams.fMax']),
        'infiniteHold': int(f['MeterParams.bInfiniteHold']),
    }

model = {
    'schema': 'r49-audio-next2/meter-ballistic-1',
    'disasm': {
        'fn': '0x1010f71a0',
        'callers': ['0x1010f7a74', '0x1010f8ce4', '0x1010f8d08', '0x1010f8d38', '0x1010f8d74', '0x1010f8da4'],
        'params_struct': 'x1: +8 fHold (seconds), +0xc fAttack (seconds), +0x10 fRelease (seconds)',
        'state_struct': 'x2: +0 fTimeAccum (seconds, fixed-point counter), +4 fSubStepTime, +8 fPolled, +0xc fCurrent, +0x10 fHoldHistory[8]',
        'frame_time': 'w0 = unsigned 32-bit frame time (ms), ucvtf -> float; divided by fTimeAccum(ucvtf u32) to get per-call time fraction',
    },
    'constants': {
        'oneNinth': C_ONE_NINTH,
    },
    'shares': shares,
    'callsites_note': 'ExecuteA (0x1010f767c) polls: when channel count==1 or mode bit, takes max over channels then dB = 20*log10(rms)-? (see disasm 0x1010f79c8..0x1010f7a44); else per-channel. Feeds fCurrent; then clamps to [fMin,fMax]; writes global game param.',
}
out = RES / 'meter-ballistic-model.json'
json.dump(model, open(out, 'w'), ensure_ascii=False, indent=1)
print(out, len(shares), 'shares')
