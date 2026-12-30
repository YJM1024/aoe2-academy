#!/usr/bin/env python3
"""Resolve WEM source ids not embedded in a bank from pck stream tables (en/* & root *.pck).
Writes evidence/stream-sources.json: {pck: {id: duration_s}} for ids referenced by bank sounds.
"""
import sys, json, glob, os, collections
WS = "/Users/yangjunmin/dsh-workspaces/aoe"
sys.path.insert(0, WS + "/playback/audio/scripts")
import wwise_lib as W
ROOT = WS + "/playback/game-ui/work/r52/audio-mix"
OUT = ROOT + "/sub/voice/evidence"
WW = "/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/AgeOfEmpires2Data/wwise/"
# gather all sourceIDs referenced by CAkSound in the en voice & root banks (missing durations)
import xml.etree.ElementTree as ET
need = set()
for fn in os.listdir(ROOT + "/banks_xml"):
    # fast regex scan for sourceID
    txt = open(ROOT + "/banks_xml/" + fn, encoding="utf-8", errors="replace").read()
    import re
    for m in re.finditer(r'name="sourceID" value="(\d+)"', txt):
        need.add(int(m.group(1)))
print("needed source ids", len(need))
res = {}
for p in sorted(glob.glob(WW + "**/*.pck", recursive=True)):
    rel = os.path.relpath(p, WW)
    try:
        pk = W.parse_akpk(p)
    except Exception as e:
        print("ERR", rel, e); continue
    hit = [s for s in pk.streams if s.id in need]
    if not hit:
        print(rel, "streams", len(pk.streams), "hits 0"); continue
    d = {}
    for s in hit:
        try:
            blob = W.read_entry(p, s)
            info = W.wem_info(blob)
            if info:
                dur = W.wem_duration_s(info)
                d[s.id] = round(dur, 4) if dur else None
        except Exception as e:
            pass
    res[rel] = d
    print(rel, "streams", len(pk.streams), "hits", len(hit), "durations", sum(1 for v in d.values() if v))
json.dump(res, open(OUT + "/stream-sources.json", "w"))
