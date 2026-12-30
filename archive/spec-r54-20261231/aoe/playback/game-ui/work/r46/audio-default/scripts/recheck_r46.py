#!/usr/bin/env python3
# R46-audio-default: read-only re-tabulation for B1 / B3b / B4a.
# Inputs (all read-only, no writes outside this folder):
#   - work/r44/audio-rt/results/r44rt-runtime-v4.json  (current default c377afee runtime probe)
#   - engine-spec/metrics/replica-metrics-v2.21.json   (leaf definitions)
#   - engine-spec/sound/data/w4-44-events-ledger.json   (44-event / 324-candidate set)
#   - game-ui/public/audio/manifest.json               (324 candidate WAV manifest)
#   - game-ui/public/audio/voice-manifest.json         (interface/voice sound manifest)
#   - game-ui/public/ (hashes vs v4 baseline)
# Output: work/r46/audio-default/results/r46-recheck.json
import json, hashlib, os, sys, datetime

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', '..', '..'))
def P(*a): return os.path.join(ROOT, 'playback', *a)
def j(p): return json.load(open(p))
def sha(p):
    h = hashlib.sha256(); h.update(open(p, 'rb').read()); return h.hexdigest(), os.path.getsize(p)

out = {'schema': 'r46-audio-default/recheck/1', 'generated_at': datetime.datetime.now().astimezone().isoformat(),
       'note': 'read-only re-tabulation of existing evidence; no new audio measurement'}

# 1. current default hashes vs R44 v4 baseline
v4 = j(P('game-ui', 'work/r44/audio-rt/results/r44rt-runtime-v4.json'))
hashes = {}
for name, rec in v4['hashes'].items():
    p = P('game-ui', 'public', name)
    s, b = sha(p)
    hashes[name] = {'current_sha256': s, 'v4_sha256': rec['sha256'], 'same': s == rec['sha256'] and b == rec['bytes'], 'bytes': b}
out['current_default_vs_v4'] = hashes
out['all_public_hashes_same_as_v4'] = all(v['same'] for v in hashes.values())
out['v4_file_sha256'] = sha(P('game-ui', 'work/r44/audio-rt/results/r44rt-runtime-v4.json'))[0]

# 2. B1: what the current default actually plays vs the 324-candidate set
cm = j(P('game-ui', 'public/audio/manifest.json'))
cand_media = {}
for e in cm['events']:
    for m in e['candidate_media_ids']:
        cand_media.setdefault(m, []).append(e['event_id_hex'])
vm = j(P('game-ui', 'public/audio/voice-manifest.json'))
vent = {x['key']: x for x in vm['entries']}
vm_events = {x['wwiseEventId'] for x in vm['entries']}
vm_media = {c.get('mediaId') for x in vm['entries'] for c in x['candidates']}
played_keys = ['button_ui', 'notification', 'age_up', 'tech_researched', 'tribute']
played_media = {c['mediaId'] for k in played_keys for c in vent[k]['candidates']}
ledger = j(P('engine-spec', 'sound/data/w4-44-events-ledger.json'))
ev44 = {e['event_id_hex'] for e in ledger['events']}
v4_net = v4['networkSummary']
out['B1'] = {
    'threshold_text': [l for l in []],
    'candidate_set': {'distinct_media': len(cand_media), 'pairs': sum(len(e['candidate_media_ids']) for e in cm['events']), 'events': len(cm['events'])},
    'voice_manifest': {'entries': len(vm['entries']), 'distinct_media': len(vm_media)},
    'played_voice_keys': {k: {'wwiseEventId': vent[k]['wwiseEventId'], 'mediaId': [c['mediaId'] for c in vent[k]['candidates']],
                              'wav': vent[k].get('wav'), 'durationS': vent[k].get('durationS')} for k in played_keys},
    'played_keys_in_44_events': {k: vent[k]['wwiseEventId'] in ev44 for k in played_keys},
    'played_media_overlap_with_324_candidates': sorted(played_media & set(cand_media)),
    'voice_manifest_events_overlap_with_44_events': sorted(vm_events & ev44),
    'voice_manifest_media_overlap_with_324_candidates': len(vm_media & set(cand_media)),
    'v4': {'checks': len(v4['checks']), 'checks_ok': sum(1 for c in v4['checks'] if c['ok']), 'ok': v4['ok'],
           'network_total': v4_net['total'], 'sfx_requests': v4_net['sfx'], 'audioWeb_requests': v4_net['audioWeb'],
           'voice_requests': v4_net['voice'], 'music_requests': v4_net['music'], 'failures': v4_net['failures'],
           'eventSummary': v4['eventSummary'], 'eventKeyCoverage': v4['eventKeyCoverage']},
    'dispatches_by_key': {}, 'dispatches_by_frame': {},
    'candidate_plays_under_default_path': 0,
    'candidate_ratio_under_default_path': '0/324',
}
from collections import Counter
dk = Counter(); df = Counter()
for r in v4['eventRunsDetail']:
    for k in r['dispatchedKeys']:
        dk[k.split('@')[0]] += 1; df[k.split('@')[1]] += 1
out['B1']['dispatches_by_key'] = dict(dk)
out['B1']['dispatches_by_frame'] = dict(df)
out['B1']['taps'] = [{'frame': r['frame'], 'taps': len(r['taps']), 'rmsDb': [t['rmsDb'] for t in r['taps']]} for r in v4['eventRunsDetail']]
allrms = [t['rmsDb'] for r in v4['eventRunsDetail'] for t in r['taps']]
out['B1']['taps_summary'] = {'n': len(allrms), 'min': min(allrms), 'max': max(allrms), 'all_gt_-60': all(x > -60 for x in allrms)}

# leaf text from v2.21
m = j(P('engine-spec', 'metrics/replica-metrics-v2.21.json'))
def find_leaf(o):
    if isinstance(o, dict):
        if o.get('id') == 'B1' and 'threshold' in o: return o
        for v in o.values():
            r = find_leaf(v)
            if r: return r
    elif isinstance(o, list):
        for v in o:
            r = find_leaf(v)
            if r: return r
leafs = {}
for leaf_id in ('B1', 'B3b', 'B4a', 'B4b'):
    def f(o, lid=leaf_id):
        if isinstance(o, dict):
            if o.get('id') == lid and 'threshold' in o: return o
            for v in o.values():
                r = f(v)
                if r: return r
        elif isinstance(o, list):
            for v in o:
                r = f(v)
                if r: return r
    L = f(m)
    leafs[leaf_id] = {k: L.get(k) for k in ('id', 'name', 'kind', 'weight', 'threshold', 'threshold_origin', 'state', 'score', 'ratio', 'measured', 'source')}
    leafs[leaf_id]['boundary_head'] = (L.get('boundary') or '')[:600]
out['leaves_v221'] = leafs
out['B1']['threshold_relation'] = {
    'leaf_title_threshold': '首探针 2.5 s / RMSE > −60 dBFS',
    'leaf_column_threshold': '默认路径 AudioContext 真实输出：324/324 个候选非静音',
    'reading_A_literal_324': 'measured 0/324 candidate WAVs played (default path /audio/sfx/ requests = 0) -> FAIL on the 324/324 denominator',
    'reading_B_title_default_sfx': 'default path real SFX (5 voice keys: button_ui + notification/age_up/tech_researched/tribute) tapped non-silent, min tap RMS %.2f dBFS > -60 dBFS -> title condition met for those keys, but not over 324 candidates' % min(allrms),
    'recommendation': 'keep NOT_RUN 0 as scored in v2.21 and ask ledger line to rule: the default path does not request the 324-candidate set, so R44 v4 cannot satisfy the threshold column; neither should the threshold be rewritten without engine evidence.',
}

# 3. B3b: ledger summary
ls = ledger.get('summary', {})
out['B3b'] = {'ledger_summary': ls,
              'events_trigger_time_verified': sum(1 for e in ledger['events'] if e.get('trigger_time_verified')),
              'events_actual_playback_verified': sum(1 for e in ledger['events'] if e.get('actual_playback_verified')),
              'events_present_ge_020': sum(1 for e in ledger['events'] if e.get('audio_presence_ge_0.20_round2')),
              'events': len(ledger['events'])}

# 4. B4a: music states (static facts from audio-game-music.js / audio-music.js headers are in REPORT)
out['B4a'] = {'claimed_states_in_spec': ['credits', 'frontend', 'history', 'lobby', 'lose', 'map', 'win', 'no', 'unknown'],
              'implemented_state_in_default': 'map only',
              'v4_music_requests': v4_net['musicFiles'], 'v4_audioWeb_requests': v4_net['audioWeb'],
              'switch_switches': '?gamemusic=0 or ?music=0',
              'win_lose_switch_applied': False,
              'win_lose_switch_reason': 'MUS-U-01 state switch timing unproven; audio-game-music.js header says page stays in map state'}

os.makedirs(os.path.dirname(P('game-ui', 'work/r46/audio-default/results/r46-recheck.json')), exist_ok=True)
dst = P('game-ui', 'work/r46/audio-default/results/r46-recheck.json')
json.dump(out, open(dst, 'w'), ensure_ascii=False, indent=1)
print('wrote', dst)
print('all hashes same as v4:', out['all_public_hashes_same_as_v4'])
print('taps:', out['B1']['taps_summary'])
print('dispatches:', out['B1']['dispatches_by_key'], sum(dk.values()))
print('overlap:', out['B1']['played_media_overlap_with_324_candidates'], out['B1']['voice_manifest_events_overlap_with_44_events'])
print('B1 leaf state:', leafs['B1']['state'], leafs['B1']['threshold'])
print('B3b:', out['B3b']['events_trigger_time_verified'], out['B3b']['events_present_ge_020'])
