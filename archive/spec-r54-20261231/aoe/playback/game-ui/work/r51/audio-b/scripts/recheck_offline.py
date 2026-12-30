#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R51 audio-b: re-measure the two offline leaves (B2, B3a) on the current default.

Copied from work/r49/audio-b/scripts/recheck_offline.py; only output/tmp paths, output
file name, schema/round and the embedded baseline helper changed (R51 rerun on app.js 2ec6dd0a).
Adds an explicit baseline assertion (APP_JS_SHA = 2ec6dd0a...).

Inputs (read-only):
  - game wwise Base.pck (sha256 must equal audit), offsets/sizes from w4-pck-wem-audit.json per_wem
  - live default server http://127.0.0.1:54420/audio/manifest.json  (the manifest the default page fetches)
  - public/audio/sfx/*.wav (served by the same server)
  - fresh vgmstream-cli r2168 downloaded to tmp (same sha256 as the 2026-12-22 decoder)
Method:
  B2: for each of 324 candidate WEMs: read Base.pck[offset,size], verify wem sha256, decode with vgmstream -i,
      measure pcm, compare wav sha256 to the live-served WAV and to the 2026-12-22 decode record.
  B3a: fetch live manifest; 44 events, every event >=1 candidate, 378 pairs, 324 distinct;
       each candidate wav URL served 200 with sha256 == manifest wav_sha256; each distinct wav freshly decoded non-silent.
No default/public writes. tmp WAV/WEM removed as we go.
"""
import hashlib, json, os, subprocess, sys, time, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r51baseline as r49baseline
import numpy as np

WS = '/Users/yangjunmin/dsh-workspaces/aoe'
SOUND = WS + '/playback/engine-spec/sound'
OUT = WS + '/playback/game-ui/work/r51/audio-b/results'
TMP = WS + '/playback/game-ui/work/r51/audio-b/tmp/decode'
VG = WS + '/playback/game-ui/work/r51/audio-b/tmp/vgm/vgmstream-cli'
LIVE = 'http://127.0.0.1:54420'
PCK = '/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/AgeOfEmpires2Data/wwise/Base.pck'

def sha_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()

def db(x): return float(20 * np.log10(max(x, 1e-20)))

def measure(wav):
    import wave
    with wave.open(wav, 'rb') as w:
        ch, sw, sr, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        raw = w.readframes(n)
    a = np.frombuffer(raw, dtype='<i2').astype(np.float32) / 32768.0
    rms = float(np.sqrt(np.mean(a * a))) if len(a) else 0.0
    peak = float(np.max(np.abs(a))) if len(a) else 0.0
    return sr, ch, sw * 8, n, db(rms), db(peak), hashlib.sha256(raw).hexdigest()

def main():
    t0 = time.time()
    os.makedirs(TMP, exist_ok=True); os.makedirs(OUT, exist_ok=True)
    audit = json.load(open(SOUND + '/data/w4-pck-wem-audit.json'))
    old = json.load(open(SOUND + '/data/w4-decode-results.json'))
    oldpm = {p['media_id']: p for p in old['per_wem']}
    per_wem = audit['candidate_wem_verification']['per_wem']
    pcks = {p['path']: p for p in audit['pcks']}   # keys are relative to wwise_dir; 'Base.pck' not 'en/Base.pck'
    pck_sha = sha_file(PCK)
    pck_ok = pck_sha == pcks['Base.pck']['sha256']
    vg_version = subprocess.run([VG, '-V'], capture_output=True, text=True, timeout=20).stdout.splitlines()[0][:80]
    vg_sha = sha_file(VG)
    manifest_raw = urllib.request.urlopen(LIVE + '/audio/manifest.json', timeout=30).read()
    manifest = json.loads(manifest_raw)
    manifest_sha = hashlib.sha256(manifest_raw).hexdigest()
    APP_JS_SHA = '2ec6dd0a45c6f46efce2738a34ef2a70442e316843b036cfb33942cfd224449d'
    disk_app_sha = sha_file(WS + '/playback/game-ui/public/app.js')
    assert disk_app_sha == APP_JS_SHA, 'default app.js is not 2ec6dd0a: ' + disk_app_sha
    print('APP_JS_SHA_ASSERT_OK', disk_app_sha, os.path.getsize(WS + '/playback/game-ui/public/app.js'), flush=True)
    disk_manifest_sha = sha_file(WS + '/playback/game-ui/public/audio/manifest.json')

    # ---- B3a structure from live manifest ----
    events = manifest['events']
    pairs = sum(len(e['candidates']) for e in events)
    distinct = {}
    for e in events:
        for c in e['candidates']:
            distinct.setdefault(c['media_id'], []).append((e['event_id_hex'], c))
    ev_with = sum(1 for e in events if len(e['candidates']) >= 1)
    # urls served
    served_ok = 0; served_bad = []
    for mid, lst in distinct.items():
        c = lst[0][1]
        try:
            r = urllib.request.urlopen(LIVE + c['wav'], timeout=30)
            b = r.read()
            ok = (r.status == 200 and hashlib.sha256(b).hexdigest() == c['wav_sha256'])
        except Exception as ex:
            ok = False; b = b''
        if ok: served_ok += 1
        else: served_bad.append(mid)
    # ---- B2: re-decode all distinct WEMs ----
    res = []
    fails = []
    sha_matches_old = 0; sha_matches_public = 0; pcm_matches_old = 0
    for i, mid in enumerate(sorted(per_wem)):
        rec = per_wem[mid]
        occ = rec['embedded_occurrences'][0]
        entry = {'media_id': mid, 'ok': False}
        try:
            if occ['pck'] != 'Base.pck': raise ValueError('pck ' + occ['pck'])
            with open(PCK, 'rb') as f:
                f.seek(occ['pck_abs_offset']); blob = f.read(occ['size'])
            if hashlib.sha256(blob).hexdigest() != rec['sha256']: raise ValueError('wem sha mismatch')
            wem = TMP + '/' + mid + '.wem'; wav = TMP + '/' + mid + '.wav'
            open(wem, 'wb').write(blob)
            cp = subprocess.run([VG, '-i', '-o', wav, wem], capture_output=True, text=True, timeout=90)
            if cp.returncode != 0 or not os.path.exists(wav) or os.path.getsize(wav) <= 44:
                raise RuntimeError('vgmstream exit=%d %s' % (cp.returncode, (cp.stderr or '')[-200:]))
            sr, ch, bits, frames, rms_db, peak_db, pcm_sha = measure(wav)
            wav_sha = sha_file(wav)
            pub = WS + '/playback/game-ui/public/audio/sfx/' + mid + '.wav'
            pub_sha = sha_file(pub) if os.path.exists(pub) else None
            entry.update({'ok': True, 'native_sr': sr, 'channels': ch, 'bits': bits, 'frames': frames,
                          'duration_s': round(frames / sr, 4), 'rms_dbfs': round(rms_db, 2),
                          'peak_dbfs': round(peak_db, 2), 'non_silent': peak_db > -80.0,
                          'wav_sha256': wav_sha, 'pcm_sha256': pcm_sha,
                          'wav_sha_matches_20261222': wav_sha == oldpm[mid]['wav_sha256'],
                          'pcm_sha_matches_20261222': pcm_sha == oldpm[mid]['pcm_sha256'],
                          'wav_sha_matches_public': wav_sha == pub_sha,
                          'manifest_wav_sha256_match': wav_sha == distinct.get(mid, [[None, {}]])[0][1].get('wav_sha256', '?') if mid in distinct else None})
            if wav_sha == oldpm[mid]['wav_sha256']: sha_matches_old += 1
            if wav_sha == pub_sha: sha_matches_public += 1
            if pcm_sha == oldpm[mid]['pcm_sha256']: pcm_matches_old += 1
            os.remove(wem); os.remove(wav)
        except Exception as ex:
            entry['error'] = str(ex)[:300]; fails.append(entry)
        res.append(entry)
        if (i + 1) % 40 == 0: print('decoded', i + 1, '/', len(per_wem), flush=True)
    ok = [r for r in res if r['ok']]
    non_sil = [r for r in ok if r['non_silent']]
    # every distinct wav in manifest must be among decoded ok
    missing_in_decode = [mid for mid in distinct if not any(r['media_id'] == mid and r['ok'] for r in res)]
    # 4 BGM decode coverage (from round2 web manifest + files on disk)
    bm = json.load(open(WS + '/playback/audio/round2/web/manifest.json'))
    bgm = []
    for t in bm['tracks']:
        p = WS + '/playback/audio/round2/web/' + t['file']
        bgm.append({'id': t['id'], 'file': t['file'], 'exists': os.path.exists(p),
                    'sha_match': sha_file(p) == t['sha256'] if os.path.exists(p) else False,
                    'duration_s': t.get('duration_s'), 'sample_rate': t.get('sample_rate'), 'channels': t.get('channels')})
    out = {
        'schema': 'aoe2de-r51-audio-offline-recheck/1',
        'round': 'R51',
        'baseline': r49baseline.collect(),
        'generated_at': time.strftime('%Y-%m-%dT%H:%M:%S%z'),
        'generated_by': 'playback/game-ui/work/r51/audio-b/scripts/recheck_offline.py',
        'inputs': {'pck_sha256': pck_sha, 'pck_sha_matches_audit': pck_ok,
                   'vgmstream_sha256': vg_sha, 'vgmstream_version': vg_version,
                   'vgmstream_same_sha_as_20261222': vg_sha == old['tool']['sha256'],
                   'manifest_url': LIVE + '/audio/manifest.json', 'manifest_sha256': manifest_sha,
                   'manifest_equals_on_disk': manifest_sha == disk_manifest_sha},
        'B2': {'distinct_wems': len(per_wem), 'decoded_ok': len(ok), 'decode_failed': len(fails),
               'wav_sha_matches_20261222': sha_matches_old, 'pcm_sha_matches_20261222': pcm_matches_old,
               'wav_sha_matches_public': sha_matches_public,
               'non_silent': len(non_sil), 'failed_media': [f['media_id'] for f in fails],
               'bgm4': bgm, 'bgm4_ok': sum(1 for b in bgm if b['exists'] and b['sha_match']),
               'per_wem': [{'media_id': r['media_id'], 'ok': r.get('ok'), 'sr': r.get('native_sr'), 'ch': r.get('channels'),
                            'frames': r.get('frames'), 'duration_s': r.get('duration_s'), 'rms_dbfs': r.get('rms_dbfs'),
                            'peak_dbfs': r.get('peak_dbfs'), 'non_silent': r.get('non_silent'),
                            'wav_sha256': r.get('wav_sha256'), 'wav_sha_matches_public': r.get('wav_sha_matches_public'),
                            'wav_sha_matches_20261222': r.get('wav_sha_matches_20261222'),
                            'manifest_wav_sha256_match': r.get('manifest_wav_sha256_match')} for r in res]},
        'B3a': {'events': len(events), 'events_with_candidate': ev_with, 'candidate_pairs': pairs,
                'distinct_wems_in_manifest': len(distinct),
                'served_wav_ok_sha': served_ok, 'served_wav_bad': served_bad,
                'missing_in_decode': missing_in_decode,
                'all_events_have_non_silent_candidate': all(any(r['ok'] and r['non_silent'] for r in res if r['media_id'] == c['media_id']) for e in events for c in e['candidates'][:1]) and all(len(e['candidates']) >= 1 for e in events)},
        'elapsed_s': round(time.time() - t0, 1),
    }
    json.dump(out, open(OUT + '/r51-offline-recheck.json', 'w'), ensure_ascii=False, indent=1)
    print(json.dumps({k: out[k] for k in ('inputs', 'B2', 'B3a')}, ensure_ascii=False, default=lambda o: '<omitted>')[:2500])
    print('B2 summary:', {k: out['B2'][k] for k in out['B2'] if k != 'per_wem'})
    print('B3a summary:', out['B3a'])
    print('elapsed', out['elapsed_s'])

if __name__ == '__main__':
    main()
