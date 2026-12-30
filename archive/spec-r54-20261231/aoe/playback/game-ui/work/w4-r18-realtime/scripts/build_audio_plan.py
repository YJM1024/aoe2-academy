#!/usr/bin/env python3
"""Build the W4-R18 realtime candidate audio plan from EXISTING evidence only.

Inputs (all read-only, in the production tree):
  - playback/game-ui/public/audio/manifest.json          (44-event candidate pool, decoded WAV info)
  - playback/engine-spec/sound/data/events44-enriched.json (per-candidate waveform-template scores, trigger inference)
  - playback/audio/round2/evidence/state-audio-triggers.raw.json.gz (round2 state-diff trigger rows)
  - playback/audio/round2/web/manifest.json              (BGM preview tracks + world->file mapping)

Gate (v1, deliberately conservative; NOT full 44-event truth):
  An event is scheduled only when there is an EXCLUSIVE candidate that is PRESENT in the reference audio:
    * candidate.shared_with_events == []           (not a candidate of any other event)
    * waveforms[media].max_global_score_8k >= 0.20 (present in reference by template score)
    * the highest-scoring exclusive+present candidate is the single variant used for this event
      (the real Wwise random variation / weights are NOT known; we pin one WEM and say so).
  Events whose only present candidates are shared are EXCLUDED (ambiguous attribution).
Nothing here asserts game-true event occurrence: triggers are round2 state-diff inferences.

Outputs:
  audio-data/audio-plan.json    plan + triggers (flat [[frame, eventIndex], ...])
  audio-data/build-summary.json machine-readable gate summary
"""
import gzip, hashlib, json, sys, time
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parent                      # .../work/w4-r18-realtime
AOE = WORK.parents[3]                   # .../aoe   (w4-r18-realtime -> work -> game-ui -> playback -> aoe)
# NOTE: WORK = playback/game-ui/work/w4-r18-realtime ; parents[0]=work, [1]=game-ui, [2]=playback, [3]=aoe
assert (AOE / 'playback' / 'game-ui' / 'public' / 'audio' / 'manifest.json').exists(), AOE

MANIFEST = AOE / 'playback/game-ui/public/audio/manifest.json'
ENRICHED = AOE / 'playback/engine-spec/sound/data/events44-enriched.json'
TRIGGERS = AOE / 'playback/audio/round2/evidence/state-audio-triggers.raw.json.gz'
BGMMAN = AOE / 'playback/audio/round2/web/manifest.json'
MIN_SCORE = 0.20
DEFAULTS = {'bgmGain': 0.35, 'sfxGain': 0.8, 'maxVoices': 24, 'lookaheadMs': 60, 'minGapMs': 300,
            'policy': 'event-retrigger-gap-300ms+voice-cap-24: per-event same-sound retrigger guard, CANDIDATE anti-stack mixing policy (not original-game evidence); ?mingap=0 for raw'}
POLICY_MIN_GAP_MS = 300
POLICY_VOICE_CAP = 24


def simulate_policy(pairs, ft, durations_s):
    """Pure-python simulation of the engine default policy (per-event min gap, voice cap) for reporting only."""
    last = {}
    kept = []
    for f, idx in pairs:
        t = ft[f]
        if t - last.get(idx, -10 ** 12) < POLICY_MIN_GAP_MS:
            continue
        last[idx] = t
        kept.append((t, idx))
    active = []
    dropped_cap = 0
    max_conc = 0
    max_per_frame = 0
    per_frame = Counter()
    per_event = Counter()
    for t, idx in kept:
        active = [e for e in active if e > t]
        if len(active) >= POLICY_VOICE_CAP:
            dropped_cap += 1
            continue
        active.append(t + durations_s[idx] * 1000.0)
        max_conc = max(max_conc, len(active))
        per_frame[t] += 1
        per_event[idx] += 1
    if per_frame:
        max_per_frame = max(per_frame.values())
    return {'minGapMs': POLICY_MIN_GAP_MS, 'voiceCap': POLICY_VOICE_CAP, 'kept': len(kept) - dropped_cap, 'keptByEvent': dict(per_event),
            'droppedByVoiceCap': dropped_cap, 'maxConcurrent': max_conc, 'maxKeptPerFrame': max_per_frame}


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    man = json.loads(MANIFEST.read_text())
    enr = {e['event_id_hex']: e for e in json.loads(ENRICHED.read_text())['events']}
    bgmman = json.loads(BGMMAN.read_text())
    raw = json.loads(gzip.open(TRIGGERS, 'rt').read())
    rows = raw['triggers']

    # --- dedup exactly like the evidence analysis: (frame, entityId, spriteId, eventId, trigger) ---
    seen = set()
    per_event = defaultdict(list)
    for r in rows:
        k = (r['frame'], r['entityId'], r['spriteId'], r['eventId'], r['trigger'])
        if k in seen:
            continue
        seen.add(k)
        per_event[r['eventId']].append((r['frame'], r['timeMs'], r['trigger']))

    events = []
    excluded = []
    event_index_by_hex = {}
    for e in man['events']:
        hx = e['event_id_hex']
        ee = enr[hx]
        eid = ee['event_id']
        scores = {c['media_id']: c.get('max_global_score_8k', 0.0) for c in ee['wem_candidates']}
        cands = []
        for c in e['candidates']:
            mid = c['media_id']
            sc = scores.get(mid, 0.0)
            cands.append({
                'mediaId': mid, 'score': round(sc, 4), 'exclusive': not bool(c.get('shared_with_events')),
                'sharedWithEvents': c.get('shared_with_events') or [], 'wav': c.get('wav'),
                'durationS': c.get('duration_s'), 'wavSha256': c.get('wav_sha256'),
                'rmsDbfs': c.get('rms_dbfs'), 'peakDbfs': c.get('peak_dbfs'),
            })
        eligible = [c for c in cands if c['exclusive'] and c['score'] >= MIN_SCORE]
        eligible.sort(key=lambda c: -c['score'])
        cnt = len(per_event.get(eid, []))
        if eligible:
            pick = eligible[0]
            idx = len(events)
            event_index_by_hex[hx] = idx
            events.append({
                'idx': idx, 'eventHex': hx, 'eventId': eid, 'kind': ee.get('kind'),
                'triggerMode': ee.get('kind'),
                'mediaId': pick['mediaId'], 'score': pick['score'], 'exclusive': True,
                'wavUrl': pick['wav'], 'wavSha256': pick['wavSha256'], 'durationS': pick['durationS'],
                'rmsDbfs': pick['rmsDbfs'], 'peakDbfs': pick['peakDbfs'],
                'triggerCountDedup': cnt,
                'candidateCount': len(cands),
                'eligibleCandidateCount': len(eligible),
                'eligibleCandidates': [{'mediaId': c['mediaId'], 'score': c['score']} for c in eligible],
                'inDat': ee.get('in_dat'), 'hircKnown': ee.get('hirc_known'),
                'soundNums': [s.get('sound_num') for s in ee.get('sound_nums', [])],
                'confidence': ee.get('confidence'),
                'note': 'single pinned WEM (highest-scoring exclusive+present candidate); true Wwise random variation weights unknown',
            })
        else:
            present = sorted([c for c in cands if c['score'] >= MIN_SCORE], key=lambda c: -c['score'])
            max_excl = max([c['score'] for c in cands if c['exclusive']], default=0.0)
            max_any = max([c['score'] for c in cands], default=0.0)
            if present and not any(c['exclusive'] for c in present):
                reason = 'only_shared_present_candidates (ambiguous attribution)'
            elif not present:
                reason = 'no_candidate_present_in_reference (max score < 0.20)'
            else:
                reason = 'not_gated'
            excluded.append({
                'eventHex': hx, 'eventId': eid, 'kind': ee.get('kind'), 'triggerCountDedup': cnt,
                'reason': reason, 'maxExclusiveScore': round(max_excl, 4), 'maxAnyScore': round(max_any, 4),
                'presentCandidates': [{'mediaId': c['mediaId'], 'score': c['score'], 'exclusive': c['exclusive'],
                                       'sharedWithEvents': c['sharedWithEvents']} for c in present[:8]],
            })

    # --- triggers for gated events only: flat [[frame, eventIdx], ...], sorted by (frame, idx) ---
    pairs = []
    timed = []
    for ev in events:
        for (frame, tms, trig) in per_event.get(ev['eventId'], []):
            pairs.append((frame, ev['idx']))
            timed.append((tms, ev['idx']))
    pairs.sort()
    pairs = [[f, i] for f, i in pairs]
    timed.sort()
    fcount = Counter(f for f, _ in pairs)

    # --- BGM tracks: preview WAVs + world mapping (approximate, NOT 1:1) ---
    bgm_source = bgmman.get('world_time_mapping', {})
    seg_by_track = {s['track']: s for s in bgm_source.get('segments', [])}
    tracks = []
    for t in bgmman['tracks']:
        s = seg_by_track[t['id']]
        tracks.append({
            'id': t['id'], 'file': t['file'], 'url': '/audio-web/' + t['url'], 'durationS': t['duration_s'],
            'worldStartMs': s['world_start_ms'], 'worldEndMs': s['world_end_ms'],
            'worldEndMsInReplay': 773272.0, 'rate': s['file_s_per_world_s'],
            'fileS': s['file_s'], 'sha256': t.get('sha256'), 'approximate': True,
            'confidence': s.get('confidence'),
        })
    last_frame = 773272.0
    for tr in tracks:
        eff_end = min(tr['worldEndMs'], last_frame)
        tr['effectiveWorldEndMs'] = eff_end
        tr['fileOffsetAtLastFrameS'] = round((max(0.0, eff_end - tr['worldStartMs'])) / 1000.0 * tr['rate'], 4)

    plan = {
        'schema': 'aoe2de-w4-r18-realtime-plan/1',
        'generatedAt': time.strftime('%Y-%m-%dT%H:%M:%S%z'),
        'generatedBy': 'playback/game-ui/work/w4-r18-realtime/scripts/build_audio_plan.py',
        'status': 'CANDIDATE / ISOLATED PROBE ONLY — not merged; evidence-gated single-WEM pinning; trigger times are round2 state-diff inferences, BGM world mapping is approximate preview',
        'inputs': {str(p.relative_to(AOE)): sha256(p) for p in (MANIFEST, ENRICHED, TRIGGERS, BGMMAN)},
        'gate': {
            'name': 'exclusive-and-present-v1', 'minScore': MIN_SCORE, 'requireExclusive': True,
            'variantPolicy': 'single-pinned-highest-score-exclusive-present',
            'evidenceUsed': ['HIRC candidate child sets (static over-approximation)', 'round2 waveform-template max_global_score_8k (present/absent)', 'round2 state-diff trigger rows (inference, not engine-verified)'],
            'knownLimits': [
                'NOT all 44 events: only exclusive+present candidates can be attributed without ambiguity',
                'NOT game-verified: no PostEvent truth; no engine state-machine gating; no distance culling / play-limit/cacheTime evaluated',
                'single WEM per event pinned; real random variation selection not reproduced',
                'shared present candidates excluded (2 events) rather than guessed',
                'BGM preview WAVs and world mapping are approximate (not 1:1 accepted)',
            ],
        },
        'defaults': DEFAULTS,
        'bgmSource': bgm_source.get('choose_track'),
        'tracks': tracks,
        'events': events,
        'excluded': excluded,
        'triggerCount': len(pairs),
        'triggers': pairs,
    }
    outdir = WORK / 'audio-data'
    outdir.mkdir(exist_ok=True)
    out = outdir / 'audio-plan.json'
    out.write_text(json.dumps(plan, ensure_ascii=False, separators=(',', ':')))

    # internal consistency: every non-skipped dedup row for gated events present in pairs
    assert len(pairs) == sum(e['triggerCountDedup'] for e in events)
    assert all(pairs[i] <= pairs[i + 1] for i in range(len(pairs) - 1))
    stats = {
        'schema': 'aoe2de-w4-r18-plan-summary/1', 'generatedAt': plan['generatedAt'],
        'planSha256': sha256(out), 'planBytes': out.stat().st_size,
        'eventsTotalInManifest': len(man['events']), 'eventsGated': len(events), 'eventsExcluded': len(excluded),
        'excludedReasons': dict(Counter(x['reason'] for x in excluded)),
        'triggersDedupTotalAll44': sum(len(v) for v in per_event.values()),
        'triggersDedupGated': len(pairs),
        'triggersByEvent': {e['eventHex']: e['triggerCountDedup'] for e in events},
        'gatedEventMediaScores': {e['eventHex']: e['score'] for e in events},
        'defaultPolicySimulation': simulate_policy(pairs, json.loads((AOE / 'playback/game-ui/data/timeline.json').read_text())['frameTimes'], [e['durationS'] for e in events]),
        'triggerFrameStats': {
            'distinctFrames': len(fcount), 'maxPerFrame': max(fcount.values()),
            'p50': sorted(fcount.values())[len(fcount) // 2],
            'p95': sorted(fcount.values())[int(len(fcount) * 0.95)],
            'p99': sorted(fcount.values())[int(len(fcount) * 0.99)],
            'topFrames': fcount.most_common(8),
        },
        'triggersByMode': dict(Counter(e['triggerMode'] for e in events)),
        'inputs': plan['inputs'],
    }
    (outdir / 'build-summary.json').write_text(json.dumps(stats, ensure_ascii=False, indent=1))
    print(json.dumps({k: stats[k] for k in ('planSha256', 'planBytes', 'eventsGated', 'eventsExcluded', 'excludedReasons', 'triggersDedupGated', 'triggerFrameStats')}, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
