#!/usr/bin/env python3
"""Recompute the offline ledger from the installed candidate plan (read-only check).

Replays the same semantics the unmodified R25 realtime-audio.js uses when scheduling:
  - per eventIdx minGapMs throttle (candidate plan sets 0; the R18 300 ms guard was applied
    offline per original event before HIRC variant expansion)
  - voice cap: drop when currently active scheduled voices >= maxVoices
    (active end = trigT + durationS * 1000, pruned by world time t)
Prints recomputed counts and fails (exit 1) if they do not match data/offline-ledger.json.
Does not write anything.

Usage: python3 scripts/verify_ledger.py
"""
import json, os, sys, bisect

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.abspath(os.path.join(HERE, '..'))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
PLAN = os.path.join(WORK, 'candidate/audio-plan-b-present-only-cap48.json')
LEDGER = os.path.join(WORK, 'data/offline-ledger.json')
ft = json.load(open(os.path.join(ROOT, 'playback/game-ui/data/timeline.json')))['frameTimes']
plan = json.load(open(PLAN))
led = json.load(open(LEDGER))


def replay(ev, tr, maxVoices, minGap=0.0, lo=0, hi=None):
    if hi is None:
        hi = len(tr)
    last = [-1e18] * len(ev)
    active = []
    st = {'scheduled': 0, 'droppedVoiceCap': 0, 'throttled': 0, 'voiceSeconds': 0.0, 'maxVoicesSeen': 0}
    for k in range(lo, hi):
        fr, idx = tr[k]
        t = ft[fr]
        if minGap > 0 and t - last[idx] < minGap:
            st['throttled'] += 1
            continue
        active = [e for e in active if e > t]
        if len(active) >= maxVoices:
            st['droppedVoiceCap'] += 1
            continue
        dur = ev[idx]['durationS']
        active.append(t + dur * 1000.0)
        last[idx] = t
        st['scheduled'] += 1
        st['voiceSeconds'] += dur
        st['maxVoicesSeen'] = max(st['maxVoicesSeen'], len(active))
    st['voiceSeconds'] = round(st['voiceSeconds'], 1)
    return st


def cmp(name, got, want):
    bad = {k: (got.get(k), v) for k, v in want.items() if got.get(k) != v}
    print(f'{name}: {got}  ' + ('OK' if not bad else f'MISMATCH {bad}'))
    return not bad


ok = True
d = plan['defaults']
print('plan defaults:', {k: d[k] for k in ('maxVoices', 'minGapMs', 'lookaheadMs', 'bgmGain', 'sfxGain')})
assert d['maxVoices'] == 48 and d['minGapMs'] == 0.0
want_keys = ('scheduled', 'droppedVoiceCap', 'throttled', 'voiceSeconds', 'maxVoicesSeen')
full24 = replay(plan['events'], plan['triggers'], 24)
full48 = replay(plan['events'], plan['triggers'], 48, d['minGapMs'])
ok &= cmp('full cap24 (counterfactual)', full24, {k: led['full']['cap24'][k] for k in want_keys})
ok &= cmp('full cap48 (candidate default)', full48, {k: led['full']['cap48'][k] for k in want_keys})
# R19/R25 acceptance window: start frame 8635 (t=629270 ms), 8.0 s of world time
t0 = ft[8635]
t1 = t0 + 8000.0
times = [ft[r[0]] for r in plan['triggers']]
lo = bisect.bisect_left(times, t0)
hi = bisect.bisect_right(times, t1)
w24 = replay(plan['events'], plan['triggers'], 24, lo=lo, hi=hi)
w48 = replay(plan['events'], plan['triggers'], 48, 0.0, lo, hi)
print(f'window frame 8635..{ft.index(t1) if t1 in ft else "?"} t=[{t0},{t1}) rows={hi-lo} (ledger rows={led["r19Window_seek8635_8s"]["rows"]})')
ok &= (hi - lo) == led['r19Window_seek8635_8s']['rows']
ok &= cmp('window cap24', w24, {k: led['r19Window_seek8635_8s']['cap24'][k] for k in want_keys})
ok &= cmp('window cap48', w48, {k: led['r19Window_seek8635_8s']['cap48'][k] for k in want_keys})
print('LEDGER MATCH' if ok else 'LEDGER MISMATCH')
sys.exit(0 if ok else 1)
