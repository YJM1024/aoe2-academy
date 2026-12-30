#!/usr/bin/env python3
"""Merge pck stream durations into voice-events.json (events whose sources are streamed, not embedded)."""
import json
ROOT = "/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/audio-mix"
OUT = ROOT + "/sub/voice/evidence"
ev = json.load(open(OUT + "/voice-events.json"))
streams = json.load(open(OUT + "/stream-sources.json"))
# build id->duration (prefer language-local pck for en_* banks, root for root banks) -- ids are unique in practice
rootd, end = {}, {}
for pck, d in streams.items():
    tgt = end if pck.startswith("en/") else rootd
    for k, v in d.items():
        if v:
            tgt[int(k)] = v
# map event->source ids is not stored in event record; re-read from bank xml summary? Instead add per-event source ids.
# Re-parse cheaply: event record has 'targets'; need sources. We stored only counts. Add a field by re-running extraction quickly on source ids.
print("stream ids", len(rootd), len(end))
json.dump({"root": rootd, "en": end}, open(OUT + "/stream-durations-by-id.json", "w"))
