#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R51 audio-b: default snapshot helper (copied from work/r49/audio-b/scripts/r49baseline.py; OUT -> work/r51/audio-b/results, schema prefix r51, snapshot file name r51-public-hashes-*).

Collects (read-only):
  - sha256+bytes of every file under playback/game-ui/public/ (relative path sorted)
  - sha256+bytes of the current default app.js and the other public audio-related files
  - sha256 of the live server's served /app.js and /audio/manifest.json (if the server answers)
Writes an immutable per-run snapshot results/r49-public-hashes-<UTC>.json (plus a copy at
results/r49-public-hashes.json) and returns a compact baseline dict for embedding.
"""
import hashlib
import json
import os
import time
import urllib.request

WS = '/Users/yangjunmin/dsh-workspaces/aoe'
PUB = WS + '/playback/game-ui/public'
OUT = WS + '/playback/game-ui/work/r51/audio-b/results'
LIVE = 'http://127.0.0.1:54420'
KEY_FILES = ['app.js', 'index.html', 'app.css', 'audio-music.js', 'audio-game-music.js',
             'audio-music-data.js', 'audio-volume.js', 'audio-sfx.js', 'audio-sfx-events.js',
             'audio-voice.js', 'audio-ui-sounds.js']
KEY_AUDIO = ['audio/manifest.json', 'audio/voice-manifest.json', 'audio/event-variants.json',
             'audio/unit-voice.json']


def sha_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def collect():
    files = {}
    for root, _dirs, names in os.walk(PUB):
        for n in names:
            p = os.path.join(root, n)
            rel = os.path.relpath(p, PUB).replace(os.sep, '/')
            files[rel] = {'sha256': sha_file(p), 'bytes': os.path.getsize(p)}
    out = {'schema': 'aoe2de-r51-audio-public-hashes/1',
           'at': time.strftime('%Y-%m-%dT%H:%M:%S%z'),
           'at_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
           'public_dir': 'playback/game-ui/public',
           'file_count': len(files),
           'files': dict(sorted(files.items()))}
    snap_name = 'r51-public-hashes-' + time.strftime('%Y%m%dT%H%M%SZ', time.gmtime()) + '.json'
    snap_path = OUT + '/' + snap_name
    with open(snap_path, 'w') as fh:
        fh.write(json.dumps(out, ensure_ascii=False, indent=1))
    if not os.path.exists(OUT + '/r51-public-hashes.json'):
        with open(OUT + '/r51-public-hashes.json', 'w') as fh:
            fh.write(json.dumps(out, ensure_ascii=False, indent=1))
    key = {k: files[k] for k in KEY_FILES + KEY_AUDIO if k in files}
    key['public_hashes_file'] = 'playback/game-ui/work/r51/audio-b/results/' + snap_name
    key['public_hashes_file_sha256'] = sha_file(snap_path)
    key['public_file_count'] = len(files)
    live = {}
    for path, label in [('/app.js', 'app_js'), ('/audio/manifest.json', 'audio_manifest')]:
        try:
            r = urllib.request.urlopen(LIVE + path, timeout=10)
            b = r.read()
            live[label] = {'url': LIVE + path, 'status': r.status, 'bytes': len(b),
                           'sha256': hashlib.sha256(b).hexdigest()}
        except Exception as ex:  # server may be down; record and continue
            live[label] = {'url': LIVE + path, 'error': str(ex)[:200]}
    key['hp_window_drops'] = files.get('hp-window-drops.json')
    return {'schema': 'aoe2de-r51-audio-baseline/1', 'at': out['at'], 'at_utc': out['at_utc'],
            'default': 'playback/game-ui/public/app.js',
            'app_js_sha256': files['app.js']['sha256'], 'app_js_bytes': files['app.js']['bytes'],
            'public_key_files': key, 'live_server': live}


if __name__ == '__main__':
    b = collect()
    print(json.dumps({'app_js_sha256': b['app_js_sha256'], 'app_js_bytes': b['app_js_bytes'],
                      'public_file_count': b['public_key_files']['public_file_count'],
                      'live_server': b['live_server']}, ensure_ascii=False))
