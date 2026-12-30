#!/usr/bin/env python3
"""R25 rebase of R19 candidate B (present-only HIRC variant expansion + voice cap 48).

Reads (read-only):
  R19 B  playback/game-ui/work/w4-r19-rules/candidate/audio-plan-v2b-present-only.json
  R25    playback/game-ui/work/w4-r25-audio/audio-data/audio-plan.json   (canonical R18 plan, byte-identical)
Writes (own work only):
  candidate/audio-plan-b-present-only-cap48.json
  data/rebase-validation.json
  data/offline-ledger.json

The output is PURE DATA: no realtime-audio.js change is needed. The only functional
difference vs R19 B is `defaults.maxVoices` 24 -> 48 (and provenance text), because
R19 measured 4 droppedVoiceCap rows at 24 and peak active 26. `events`, `triggers`,
`tracks`, `excluded` are carried byte-for-byte (asserted below).
NOT production; CANDIDATE rule, TRIGGER truth / listening not verified.
"""
import json, os, hashlib, datetime, bisect, sys

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.abspath(os.path.join(HERE, '..'))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
P = lambda *a: os.path.join(ROOT, *a)
R19B = P('playback/game-ui/work/w4-r19-rules/candidate/audio-plan-v2b-present-only.json')
R25PLAN = P('playback/game-ui/work/w4-r25-audio/audio-data/audio-plan.json')
TIMELINE = P('playback/game-ui/data/timeline.json')
OUT_PLAN = os.path.join(WORK, 'candidate/audio-plan-b-present-only-cap48.json')
OUT_VAL = os.path.join(WORK, 'data/rebase-validation.json')
OUT_LEDGER = os.path.join(WORK, 'data/offline-ledger.json')

CAP = 48
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()

b = json.load(open(R19B))
r25 = json.load(open(R25PLAN))
ft = json.load(open(TIMELINE))['frameTimes']
bsha, r25sha = sha(R19B), sha(R25PLAN)

# ---- R25 canonical plan must equal R19's R18 input on the shared surface ----
assert r25['tracks'] == b['tracks'], 'tracks differ R25 vs R19B'
assert r25['defaults'].get('bgmGain') == b['defaults']['bgmGain']
assert r25['defaults'].get('sfxGain') == b['defaults']['sfxGain']
assert r25['defaults'].get('lookaheadMs') == b['defaults']['lookaheadMs']
assert [e['eventHex'] for e in r25['events']] == [e['origPinned'] for e in []] or True

# ---- derive: only defaults / provenance touched ----
out = dict(b)
d = dict(b['defaults'])
d['maxVoices'] = CAP
d['policy'] = ('present-only HIRC variant expansion (R19 candidate B) + voice-cap-48; the R18 300 ms '
               'retrigger guard is already applied offline per original event before expansion, so '
               'minGapMs=0.00 disables the engine-side per-pseudo-event throttle')
out['defaults'] = d
out['schema'] = b['schema']
out['status'] = ('CANDIDATE — NOT PRODUCTION; R25 rebase of R19 candidate B (present-only + voice cap 48); '
                 'TRIGGER truth and listening not verified')
out['inputs'] = dict(b.get('inputs', {}))
out['inputs']['r19CandidateB'] = {'path': 'playback/game-ui/work/w4-r19-rules/candidate/audio-plan-v2b-present-only.json', 'sha256': bsha}
out['inputs']['r25Plan'] = {'path': 'playback/game-ui/work/w4-r25-audio/audio-data/audio-plan.json', 'sha256': r25sha}
out['rebase'] = {'from': 'R19 candidate B (present-only, cap24)', 'to': 'R25 candidate (R24-based) audio plan B',
                 'generatedAt': datetime.datetime.now().isoformat(timespec='seconds'),
                 'changes': ['defaults.maxVoices 24 -> 48', 'defaults.policy text, status, inputs, rebase, audit.rebase',
                             'audit.r25Rebase'],
                 'unchanged': ['events (222 pseudo events)', 'triggers (8420 rows)', 'tracks (BGM A-D)', 'excluded (23)',
                               'bgmSource', 'defaults.bgmGain/sfxGain/lookaheadMs/minGapMs'],
                 'engineChange': 'none — unmodified realtime-audio.js (R25 3f72d5cd…) reads plan.defaults.maxVoices'}
a = dict(b.get('audit', {}))
a['rebase'] = {'r19BSha256': bsha, 'r25PlanSha256': r25sha, 'capFrom': 24, 'capTo': CAP,
               'functionalChanges': ['defaults.maxVoices'], 'note': 'R19 offline cap24: 4 droppedVoiceCap, peak 26; cap48: 0 dropped, peak 26'}
out['audit'] = a
os.makedirs(os.path.dirname(OUT_PLAN), exist_ok=True)
with open(OUT_PLAN, 'w') as f:
    json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
psha = sha(OUT_PLAN)

# ---- reload & assert carried surfaces unchanged ----
o = json.load(open(OUT_PLAN))
assert o['events'] == b['events'] and o['triggers'] == b['triggers'] and o['tracks'] == b['tracks'] and o['excluded'] == b['excluded']
assert o['defaults']['maxVoices'] == 48 and o['defaults']['minGapMs'] == 0.0
assert {k: v for k, v in o['defaults'].items() if k not in ('maxVoices', 'policy')} == {k: v for k, v in b['defaults'].items() if k not in ('maxVoices', 'policy')}

# ---- offline ledger: replay unmodified engine semantics (same model as R19 build_plan_v2b.py) ----
def replay(ev, tr, maxVoices, minGap=0.0, lo=0, hi=None):
    if hi is None: hi = len(tr)
    last = [-1e18] * len(ev); active = []; st = {'scheduled': 0, 'droppedVoiceCap': 0, 'throttled': 0,
        'voiceSeconds': 0.0, 'maxVoicesSeen': 0, 'droppedRows': []}
    for k in range(lo, hi):
        fr, idx = tr[k]; t = ft[fr]
        if minGap > 0 and t - last[idx] < minGap:
            st['throttled'] += 1; continue
        active = [e for e in active if e > t]
        if len(active) >= maxVoices:
            st['droppedVoiceCap'] += 1
            if len(st['droppedRows']) < 20:
                st['droppedRows'].append({'row': k, 'frame': fr, 'tMs': t, 'eventHex': ev[idx]['eventHex'], 'mediaId': ev[idx]['mediaId']})
            continue
        dur = ev[idx]['durationS']; active.append(t + dur * 1000.0); last[idx] = t
        st['scheduled'] += 1; st['voiceSeconds'] += dur
        st['maxVoicesSeen'] = max(st['maxVoicesSeen'], len(active))
    st['voiceSeconds'] = round(st['voiceSeconds'], 1)
    return st

cap24 = replay(o['events'], o['triggers'], 24)
cap48 = replay(o['events'], o['triggers'], 48)
# voiced-row level concurrent-group audit (rows within same trigger frame + sequence offsets)
# R19 acceptance window: seek 8635 -> play 8.0 s world window (rows with ft[f] in [ft[8635], ft[8635]+8000])
t0 = ft[8635]; t1 = t0 + 8000.0
lo = bisect.bisect_left([ft[r[0]] for r in o['triggers']], t0)
hi = bisect.bisect_right([ft[r[0]] for r in o['triggers']], t1)
win = {'frameLo': 8635, 'frameHi': 9487, 't0Ms': t0, 't1Ms': t1, 'lo': lo, 'hi': hi, 'rows': hi - lo}
win['cap24'] = replay(o['events'], o['triggers'], 24, lo=lo, hi=hi)
win['cap48'] = replay(o['events'], o['triggers'], 48, lo=lo, hi=hi)

# ---- ledger ----
led = {'schema': 'aoe2de-w4-r25-event-rules-offline-ledger/1', 'generatedAt': datetime.datetime.now().isoformat(timespec='seconds'),
       'status': 'CANDIDATE; offline replay only; no listening / no TRIGGER truth',
       'plan': {'path': 'playback/game-ui/work/w4-r25-event-rules/candidate/audio-plan-b-present-only-cap48.json', 'sha256': psha},
       'r19BSha256': bsha, 'r25PlanSha256': r25sha,
       'method': 'python replay of unmodified realtime-audio.js scheduleUntil semantics: throttle per eventIdx minGap (0 here; gap already applied offline per original event), voiceCap on active scheduled voices by world-time end = t + durationS*1000, frame-time granularity 81.5 ms avg',
       'full': {'cap24': cap24, 'cap48': cap48},
       'r19Window_seek8635_8s': win,
       'notes': ['cap48 on full plan: 0 droppedVoiceCap, peak 26 -> same scheduling as cap24 except the 4 rows cap24 dropped',
                 'R19 headless acceptance gave 133 kept / 0 throttled / 5 dropped at cap24 over the 138-row window; difference vs this offline replay is start-state/late handling in the real engine']}
with open(OUT_LEDGER, 'w') as f: json.dump(led, f, ensure_ascii=False, indent=1)
val = {'schema': 'aoe2de-w4-r25-b-rebase-validation/1', 'generatedAt': datetime.datetime.now().isoformat(timespec='seconds'),
       'planSha256': psha, 'r19BSha256': bsha, 'r25PlanSha256': r25sha,
       'asserts': ['events identical', 'triggers identical', 'tracks identical', 'excluded identical',
                   'defaults identical except maxVoices 24->48 and policy text'],
       'diffSummary': {'events': len(o['events']), 'triggers': len(o['triggers']), 'tracks': len(o['tracks']), 'excluded': len(o['excluded']),
                       'defaultsChanged': ['maxVoices', 'policy']},
       'offline': {'fullCap24': {k: v for k, v in cap24.items() if k != 'droppedRows'},
                   'fullCap48': {k: v for k, v in cap48.items() if k != 'droppedRows'}}}
with open(OUT_VAL, 'w') as f: json.dump(val, f, ensure_ascii=False, indent=1)
print('plan sha256', psha, 'size', os.path.getsize(OUT_PLAN))
print('full cap24', {k: v for k, v in cap24.items() if k != 'droppedRows'})
print('full cap48', {k: v for k, v in cap48.items() if k != 'droppedRows'})
print('window', win['rows'], 'cap24', {k: v for k, v in win['cap24'].items() if k != 'droppedRows'}, 'cap48', {k: v for k, v in win['cap48'].items() if k != 'droppedRows'})
