#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R49 audio-b: B3b boundary recheck

Copied from work/r45/audio-b/scripts/recheck_presence.py; only output path, output file
name and embedded baseline changed.
 (presence arm only) + 4 BGM offline RMS on unchanged files.

- Presence arm: from audio/round2/analysis/evidence/global-matches-8k.json (max NCC per media template)
  and public/audio/manifest.json (event -> candidate list) recompute per-event max score and whether
  an exclusive candidate (shared with no other event) reaches the 0.20 threshold. Compare with ledger.
- Trigger arm: this file cannot verify it — no boolean in ledger is true; here we only count ledger flags.
- 4 BGM offline: read the 4 WAVs under playback/audio/round2/web, verify sha vs manifest.json, measure RMS/peak.
"""
import hashlib, json, os, sys, time, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r51baseline as r49baseline
import numpy as np
WS = '/Users/yangjunmin/dsh-workspaces/aoe'
OUT = WS + '/playback/game-ui/work/r51/audio-b/results'
def db(x): return float(20 * np.log10(max(x, 1e-20)))
def sha_file(p):
    h = hashlib.sha256(); h.update(open(p, 'rb').read()); return h.hexdigest()
def main():
    t0 = time.time()
    APP_JS_SHA = '2ec6dd0a45c6f46efce2738a34ef2a70442e316843b036cfb33942cfd224449d'
    dsha = sha_file(WS + '/playback/game-ui/public/app.js')
    assert dsha == APP_JS_SHA, 'default app.js is not 2ec6dd0a: ' + dsha
    print('APP_JS_SHA_ASSERT_OK', dsha, flush=True)
    g = json.load(open(WS + '/playback/audio/round2/analysis/evidence/global-matches-8k.json'))['media']
    m = json.load(open(WS + '/playback/game-ui/public/audio/manifest.json'))
    led = json.load(open(WS + '/playback/engine-spec/sound/data/w4-44-events-ledger.json'))['events']
    ledby = {e['event_id_hex']: e for e in led}
    share = {}
    for e in m['events']:
        for c in e['candidates']:
            share.setdefault(c['media_id'], set()).add(e['event_id_hex'])
    per = []
    present = 0; exclusive_present = 0
    for e in m['events']:
        scores = []
        for c in e['candidates']:
            mid = c['media_id']
            gs = g.get(mid, {}).get('max_score', 0.0)
            scores.append((mid, gs, len(share[mid]) == 1))
        mx = max([s[1] for s in scores] or [0.0])
        is_present = mx >= 0.20
        is_excl = any(s[2] and s[1] >= 0.20 for s in scores)
        present += is_present; exclusive_present += is_excl
        per.append({'event_id_hex': e['event_id_hex'], 'candidates': len(e['candidates']),
                    'max_score_8k': round(mx, 4), 'present_ge_0.20': is_present,
                    'has_exclusive_candidate_ge_0.20': is_excl,
                    'ledger_present': ledby[e['event_id_hex']].get('audio_presence_ge_0.20_round2')})
    mism = [p for p in per if p['present_ge_0.20'] != p['ledger_present']]
    # 4 BGM offline RMS from the unchanged WAVs
    bm = json.load(open(WS + '/playback/audio/round2/web/manifest.json'))
    bgm = []
    for t in bm['tracks']:
        p = WS + '/playback/audio/round2/web/' + t['file']
        sha = sha_file(p)
        with wave.open(p, 'rb') as w:
            ch, sr, n = w.getnchannels(), w.getframerate(), w.getnframes()
            a = np.frombuffer(w.readframes(n), dtype='<i2').astype(np.float32) / 32768.0
        rms = float(np.sqrt(np.mean(a * a))); peak = float(np.max(np.abs(a)))
        bgm.append({'id': t['id'], 'file': t['file'], 'sha_match_manifest': sha == t['sha256'],
                    'frames': n, 'sample_rate': sr, 'channels': ch, 'duration_s': round(n / sr, 3),
                    'rms_dbfs': round(db(rms), 2), 'peak_dbfs': round(db(peak), 2),
                    'non_silent': peak > 0.001, 'pcm_finite': bool(np.isfinite(a).all())})
    out = {'schema': 'aoe2de-r51-audio-presence-bgm-recheck/1',
           'round': 'R51',
           'baseline': r49baseline.collect(),
           'generated_at': time.strftime('%Y-%m-%dT%H:%M:%S%z'),
           'generated_by': 'playback/game-ui/work/r51/audio-b/scripts/recheck_presence.py',
           'presence': {'events': len(per), 'present_ge_0.20': present, 'exclusive_present_ge_0.20': exclusive_present,
                        'mismatch_vs_ledger': len(mism),
                        'ledger_trigger_time_verified': sum(1 for e in led if e.get('trigger_time_verified')),
                        'ledger_actual_playback_verified': sum(1 for e in led if e.get('actual_playback_verified')),
                        'per_event': per},
           'bgm4_offline': bgm,
           'elapsed_s': round(time.time() - t0, 2)}
    json.dump(out, open(OUT + '/r51-presence-bgm-recheck.json', 'w'), ensure_ascii=False, indent=1)
    print('presence', present, 'exclusive', exclusive_present, 'mismatch', len(mism))
    print('bgm', [(b['id'], b['rms_dbfs'], b['non_silent'], b['sha_match_manifest']) for b in bgm])
    print('ledger trigger', out['presence']['ledger_trigger_time_verified'], 'playback', out['presence']['ledger_actual_playback_verified'])
if __name__ == '__main__':
    main()
