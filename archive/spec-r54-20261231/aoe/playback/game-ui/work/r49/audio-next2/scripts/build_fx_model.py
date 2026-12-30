#!/usr/bin/env python3
"""Build results/fx-static-model.json: static pParamBlock fields for Compressor/EQ/Meter/RoomVerb done in r49,
plus the unresolved compressor field-name table (candidate, not proven).

Sources:
  results/init-fx-static.json  (wwiser XML parse of init bank 0x50c63a23 FxShareSets; exact bytes)
  work/r46/bgm-mix/results/r46-engine-rules.json (fxShareSets ballistic mGameParam)
  work/r47/audio-mixrules/cand/audio-mixrules-data.js (bus fx attachment order & RTPC curves)
"""
import json, pathlib, re, struct
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
RES = ROOT / 'results'
WORK = ROOT.parent.parent
fx = json.load(open(RES / 'init-fx-static.json'))
r46 = json.load(open(WORK / 'r46/bgm-mix/results/r46-engine-rules.json'))

# wwiser reads the init-bank pParamBlock starting after uNumBankData/uNumCurves (offset of first float).
# For Compressor 2652646462 the block body is 31 bytes after the u16 gap header: observed hex body.
comp = fx['fxShareSets']['2652646462']
body = bytes.fromhex(comp['paramBlockHex'])
# Candidate decode from Wwise UI docs (NOT proven by engine binary): first 5 floats + 3 flags.
cand = [struct.unpack_from('<f', body, 4 * i)[0] for i in range(5)]
cand_fields = [
    ('fThresholdDb', cand[0], 'candidate: Wwise Compressor Threshold (range -96.3..0)'),
    ('fRatio', cand[1], 'candidate: Ratio (range 1..50)'),
    ('fAttackSeconds', cand[2], 'candidate: Attack time; unit (s/ms) not proven'),
    ('fReleaseSeconds', cand[3], 'candidate: Release time; unit not proven'),
    ('fMakeUpGainDb', cand[4], 'candidate: Output Gain dB; or 3.0 may be another field'),
]
eq = fx['fxShareSets']['1531465071']
bands = []
f = eq['fields']
cur = None
for x in f:
    if x['name'] == 'uNumBands':
        n = int(x['value'])
    if x['name'] == 'fBandFrequency':
        cur = {'uBandRolloff': None, 'fBandFrequency': float(x['value'])}
        bands.append(cur)
    elif x['name'] == 'uBandGainDb' and cur is not None:
        cur['fBandGainDb'] = float(x['value'])
    elif x['name'] == 'fBandQFactor' and cur is not None:
        cur['fBandQFactor'] = float(x['value'])
    elif x['name'] == 'uBandRolloff' and cur is not None and cur.get('uBandRolloff') is None:
        cur['uBandRolloff'] = int(x['value'])

out = {
    'schema': 'r49-audio-next2/fx-static-model-1',
    'compressor': {
        'shareId': '2652646462', 'fxId': '7077891', 'objectType': 'inherited (bShareSet=0)',
        'paramBlockBytes': len(body), 'paramBlockHex': comp['paramBlockHex'],
        'rawFloats': cand, 'candidateFields': [{'name': n, 'value': v, 'note': note} for n, v, note in cand_fields],
        'fieldNamesProven': False,
        'attachedBuses': ['3569007248 (FX index 0)', '3569408380 (FX index 0)'],
        'rtpcOnPlugin': 'none (uNumCurves=0 in param block; bus-level RTPC applies to BusVolume only)',
    },
    'eq': {
        'shareId': '1531465071', 'fxId': '6881283', 'paramBlockBytes': len(eq['paramBlockHex']),
        'fOutputGain': 0.0, 'bProcessLFE': 0, 'uNumBands': 3,
        'uBandEnabledBitfield': '6 (binary 110 → band0 off, band1 on, band2 on)',
        'uBandDynamicsEnabledBitfield': '0',
        'bands': bands,
        'rtpc': eq['rtpc'], 'propertyValues': eq['propertyValues'],
        'rtpcSemanticsProven': False,
        'note': 'ParamID 203/303 in plugin RTPC likely index GainBand N; mapping not provable from public SDK docs',
    },
    'meter': {
        'shares': {sid: s for sid, s in fx['fxShareSets'].items() if str(s['fxId']) == '8454147'},
        'model': 'results/meter-ballistic-model.json',
    },
    'roomVerb': {'shareId': '48620415', 'fxId': '7733251', 'paramBlockBytes': len(fx['fxShareSets']['48620415']['paramBlockHex']),
                 'note': 'all 45 fields parsed (init-fx-static.json); DSP (algorithm) not provable statically without symbols'},
}
json.dump(out, open(RES / 'fx-static-model.json', 'w'), ensure_ascii=False, indent=1)
print('wrote', RES / 'fx-static-model.json')
print('compressor raw floats', cand)
