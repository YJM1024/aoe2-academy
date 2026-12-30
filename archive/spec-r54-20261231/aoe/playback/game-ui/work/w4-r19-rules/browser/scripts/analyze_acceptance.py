#!/usr/bin/env python3
"""W4-R19 headless acceptance analysis.

Reads evidence/probe-plans-*.json (written by scripts/probe-plans.mjs) and checks the
observed WebAudio behaviour against the three plans (R18 default, candidate A full-HIRC,
candidate B present-only). Writes data/headless-acceptance.json and prints a compact table.
Read-only w.r.t. everything except data/headless-acceptance.json.
"""
import json
import math
import os
import statistics as st

WORK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # w4-r19-rules
EVID = os.path.join(WORK, 'browser', 'evidence')
OUT = os.path.join(WORK, 'data', 'headless-acceptance.json')

ACTS = ['R18_default_plan', 'B_present_only', 'A_pure_data', 'A_pure_data_voices48']
PLAN_FILE = {
    'R18_default_plan': os.path.join(WORK, 'browser', 'r18v2-copy', 'audio-data', 'audio-plan.json'),
    'B_present_only': os.path.join(WORK, 'candidate', 'audio-plan-v2b-present-only.json'),
    'A_pure_data': os.path.join(WORK, 'candidate', 'audio-plan-v2-pure-data.json'),
    'A_pure_data_voices48': os.path.join(WORK, 'candidate', 'audio-plan-v2-pure-data.json'),
}
PLAN_KIND = {'R18_default_plan': 'r18_pinned_reference', 'B_present_only': 'B_present_only', 'A_pure_data': 'A_full_hirc', 'A_pure_data_voices48': 'A_full_hirc'}


def load_plan(path):
    p = json.load(open(path))
    ev_by_pair = {}
    for e in p['events']:
        ev_by_pair[(e['eventHex'], e['mediaId'])] = e
    by_idx = p['events']
    row_keys = set()
    for f, pi in p['triggers']:
        e = by_idx[pi]
        row_keys.add((e['eventHex'], e['mediaId'], f))
    return p, ev_by_pair, row_keys


def rms_stats(rows, idx):
    run = [r for r in rows if r[idx['ctxState']] == 'running' and r[idx['rmsDbfs']] is not None]
    rms = [r[idx['rmsDbfs']] for r in run]
    pk = [r[idx['peakDbfs']] for r in run if r[idx['peakDbfs']] is not None]
    if not rms:
        return None
    out = {
        'samplesRunning': len(run), 'rmsMeanDbfs': round(st.mean(rms), 2), 'rmsMaxDbfs': round(max(rms), 2),
        'rmsMinDbfs': round(min(rms), 2), 'rmsEnergyMeanDbfs': round(10 * math.log10(sum(10 ** (x / 10) for x in rms) / len(rms)), 2),
        'peakMaxDbfs': round(max(pk), 2), 'ratioAboveMinus60': round(sum(1 for x in rms if x > -60) / len(rms), 4),
        'ratioAboveMinus40': round(sum(1 for x in rms if x > -40) / len(rms), 4),
    }
    return out


def main():
    acts = []
    for name in ACTS:
        a = json.load(open(os.path.join(EVID, 'probe-plans-%s.json' % name)))
        plan, ev_by_pair, row_keys = load_plan(PLAN_FILE[name])
        t = a['taken']
        cols = t['cols']
        idx = {c: i for i, c in enumerate(cols)}
        rows = t['samples']
        voices = t['voices']
        stLoaded, stSeek, stEnd, stPaused = a['stLoaded'], a['stSeek'], a['stEnd'], a['stPaused']
        rt0, rtS, rtE, rtP = stLoaded['rt'], stSeek['rt'], stEnd['rt'], stPaused['rt']
        # voices validation against the plan that the page actually loaded
        bad_pair, bad_frame, durations_ok = [], [], 0
        for v in voices:
            e = ev_by_pair.get((v['eventHex'], v['mediaId']))
            if not e:
                bad_pair.append(v['id'])
                continue
            if (v['eventHex'], v['mediaId'], v['frame']) not in row_keys:
                bad_frame.append(v['id'])
            if abs(float(e['durationS']) * 1000 - float(v['durationMs'])) <= 1.0:
                durations_ok += 1
        # multi-voice groups (same trigger instance = eventHex + trigger time)
        groups = {}
        for v in voices:
            groups.setdefault((v['eventHex'], v['trigT']), []).append(v)
        multi = {k: vv for k, vv in groups.items() if len(vv) >= 2}
        multi_same_ctx = sum(1 for vv in multi.values() if len({round(x['ctxStartMs'], 1) for x in vv}) == 1)
        # sequence pairs: voices for sequence events (0x76a4b8bb, 0x41dc0898)
        seq = {}
        for v in voices:
            if v['eventHex'] in ('0x76a4b8bb', '0x41dc0898'):
                seq.setdefault(v['eventHex'], []).append(v)
        seqpairs = []
        for ev, vv in seq.items():
            vv = sorted(vv, key=lambda x: x['trigT'])
            for i in range(len(vv) - 1):
                a1, a2 = vv[i], vv[i + 1]
                if a1['mediaId'] != a2['mediaId']:
                    seqpairs.append({'event': ev, 'first': a1['mediaId'], 'second': a2['mediaId'], 'firstTriggT': a1['trigT'], 'secondTriggT': a2['trigT'], 'withinTriggerSequence': (a2['trigT'] - a1['trigT']) <= 1500,
                                     'deltaTriggTMs': a2['trigT'] - a1['trigT'], 'deltaCtxStartMs': round(a2['ctxStartMs'] - a1['ctxStartMs'], 2),
                                     'firstDurationMs': a1['durationMs'], 'firstFrame': a1['frame'], 'secondFrame': a2['frame']})
        # drops
        drops = rtE.get('drops') or []
        drops_by_event = {}
        for d in drops:
            drops_by_event[d['eventHex']] = drops_by_event.get(d['eventHex'], 0) + 1
        # rows processed by engine in the observed window (from nextIdx)
        rows_processed = rtE['nextIdx'] - rtS['nextIdx']
        kept = rtE['stats']['scheduled']
        thr = rtE['stats']['throttled']
        cap = rtE['stats']['droppedVoiceCap']
        late = rtE['stats']['droppedLate']
        nobuf = rtE['stats']['droppedNoBuffer']
        accounted = kept + thr + cap + late + nobuf
        last = rows[-1]
        # context state timeline
        states = []
        for r in rows:
            s = r[idx['ctxState']]
            if not states or states[-1][0] != s:
                states.append([s, r[idx['wallMs']], 1])
            else:
                states[-1][2] += 1
        acts.append({
            'name': name, 'kind': PLAN_KIND[name],
            'url': a['url'],
            'plan': {'schema': plan.get('schema'), 'eventsGated': len(plan['events']), 'eventsExcluded': len(plan.get('excluded') or []), 'triggers': plan.get('triggerCount', len(plan['triggers'])),
                     'gate': plan.get('gate'), 'defaults': plan.get('defaults')},
            'loadedPlanUrl': rt0.get('planUrl'),
            'engineVersion': rt0.get('version'), 'optIn': rt0.get('optIn'), 'mode': rt0.get('mode'),
            'loadState': rt0.get('loadState'), 'loadError': rt0.get('loadError'),
            'config': rt0.get('cfg'), 'nTrig': rt0.get('nTrig'),
            'load': {'sfx': {k: rt0['load']['sfx'].get(k) for k in ('loaded', 'ms', 'bytes', 'fetchMs', 'decodeMs', 'complete')},
                     'sfxFailed': rt0['load']['sfx'].get('failed'),
                     'bgm': {k: rt0['load']['bgm'].get(k) for k in ('loaded', 'total', 'ms', 'bytes', 'failed')},
                     'ms': rt0['load'].get('ms')},
            'network': {'requests': len(a['requests']), 'sfxRequests': len([r for r in a['requests'] if '/audio/sfx/' in r['url']]),
                        'sfxDistinct': len(set(r['url'] for r in a['requests'] if '/audio/sfx/' in r['url'])),
                        'planRequests': [r['url'] for r in a['requests'] if 'plan' in r['url'] and r['url'].split('?')[0].endswith('.json') and 'audio-plan' in r['url']]},
            'errors': {'engineErrors': rtE.get('errors'), 'engineErrorsAtLoad': rt0.get('errors'), 'appErrors': a['stEnd'].get('errorsApp'),
                       'exceptions': len(a['exceptions']), 'console': len(a['console']),
                       'logEntries': [e.get('text') for e in a['logEntries']],
                       'failedRequests': [f.get('url', '') + ' ' + str(f.get('status') or f.get('errorText') or '') for f in a['failedRequests']]},
            'window': {
                'seekFrame': a['seekFrame'], 'firstSampleFrame': rows[0][idx['frame']], 'lastSampleFrame': last[idx['frame']],
                'lastSampleWallMs': last[idx['wallMs']], 'samples': len(rows),
                'ctxStates': states,
                'rowsProcessed': rows_processed, 'keptScheduled': kept, 'throttled': thr, 'droppedVoiceCap': cap, 'droppedLate': late, 'droppedNoBuffer': nobuf,
                'accountedEqualsRows': accounted == rows_processed,
                'ended': rtE['stats']['ended'], 'stoppedAtEnd': rtE['stats']['stopped'], 'maxVoicesSeen': rtE['stats']['maxVoicesSeen'],
                'activeAtEnd': rtE['voices']['active'], 'nextIdxAtSeek': rtS['nextIdx'], 'nextIdxAtEnd': rtE['nextIdx'],
                'atTake': {'scheduled': last[idx['scheduled']], 'active': last[idx['active']], 'ended': last[idx['ended']], 'droppedVoiceCap': last[idx['droppedVoiceCap']], 'maxActiveSampled': max(r[idx['active']] for r in rows)},
                'paused': {'scheduled': rtP['stats']['scheduled'], 'ended': rtP['stats']['ended'], 'stopped': rtP['stats']['stopped'], 'droppedVoiceCap': rtP['stats']['droppedVoiceCap']},
                'dropsLogged': len(drops), 'dropsByEvent': drops_by_event,
                'bgm': {'trackId': rtE['bgm'].get('trackId'), 'playRate': rtE['bgm'].get('playRate'), 'baseWorldMs': rtE['bgm'].get('baseWorldMs')},
                'frameAtEnd': a['stEnd'].get('frame'), 'timeMsAtEnd': a['stEnd'].get('timeMs'),
            },
            'voices': {
                'pool': len(voices), 'distinctEvents': len({v['eventHex'] for v in voices}), 'events': sorted({v['eventHex'] for v in voices}),
                'groups': len(groups), 'multiVoiceGroups': len(multi), 'multiVoiceGroupsSameCtxStart': multi_same_ctx,
                'multiVoiceExamples': [{'event': k[0], 'trigT': k[1], 'mediaIds': [x['mediaId'] for x in vv], 'durationsMs': [x['durationMs'] for x in vv], 'ctxStartMs': vv[0]['ctxStartMs']} for k, vv in sorted(multi.items(), key=lambda kv: (kv[0][0], kv[0][1]))[:6]],
                'sequencePairs': seqpairs,
                'badPlanPairs': bad_pair, 'badPlanFrames': bad_frame, 'durationsMatchPlanMs': durations_ok,
                'distinctMediaIds': len({v['mediaId'] for v in voices}),
                'windowEventsInPlanRows': sorted({plan['events'][pi]['eventHex'] for f, pi in plan['triggers'][rtS['nextIdx']:rtE['nextIdx']]}),
                'windowEventsWithoutScheduledVoice': sorted({plan['events'][pi]['eventHex'] for f, pi in plan['triggers'][rtS['nextIdx']:rtE['nextIdx']]} - {v['eventHex'] for v in voices}),
                'schedulingErrorMs': {'min': round(min(v['schedulingErrorMs'] for v in voices), 2), 'max': round(max(v['schedulingErrorMs'] for v in voices), 2)},
            },
            'rms': rms_stats(rows, idx),
            'marks': t.get('marks'),
            'timing': {'readyMs': a.get('readyMs'), 'waitLoadMs': a.get('waitLoadMs'), 'loadObservedMs': a.get('loadObservedMs'), 'totalMs': a.get('totalMs')},
        })
    out = {'schema': 'aoe2de-w4-r19-headless-acceptance/1', 'capturedAt': None, 'source': 'browser/evidence/probe-plans-*.json', 'acts': acts}
    # capturedAt from summary
    s = json.load(open(os.path.join(EVID, 'probe-plans-summary.json')))
    out['capturedAt'] = s['capturedAt']
    out['cdpPort'] = s['cdpPort']
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, 'w'), indent=1)
    print('wrote', OUT)

    # print table
    hdr = ['act', 'load', 'kept', 'thr', 'cap', 'rows', 'ended', 'maxV', 'rmsMean', 'peakMax', 'multiGrp', 'seqPairs']
    print(' | '.join(hdr))
    for a in acts:
        w = a['window']; r = a['rms'] or {}
        print(' | '.join(str(x) for x in [a['name'], a['loadState'], w['keptScheduled'], w['throttled'], w['droppedVoiceCap'], w['rowsProcessed'], w['ended'], w['maxVoicesSeen'], r.get('rmsMeanDbfs'), r.get('peakMaxDbfs'), a['voices']['multiVoiceGroups'], len(a['voices']['sequencePairs'])]))


if __name__ == '__main__':
    main()
