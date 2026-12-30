#!/usr/bin/env python3
"""Scan CAkSound positioning bits + attenuation refs per bank, and emit per-bank histograms.
Reads banks_xml only (regex over CAkSound blocks) to keep memory low."""
import re, os, json, collections
ROOT="/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/audio-mix"
OUT=ROOT+"/sub/voice/evidence"
res={}
for fn in sorted(os.listdir(ROOT+"/banks_xml")):
    if not fn.endswith(".xml"): continue
    txt=open(ROOT+"/banks_xml/"+fn,encoding="utf-8",errors="replace").read()
    # split by CAkSound blocks
    blocks=re.split(r'<object name="CAkSound"', txt)[1:]
    hist=collections.Counter(); att=collections.Counter()
    for b in blocks:
        b=b[:b.find('<object name="CAkSound"') if '<object name="CAkSound"' in b else len(b)]
        m=re.search(r'name="uBitsPositioning" value="(\d+)"', b)
        bits=int(m.group(1)) if m else 0
        hist[bits]+=1
        for a in re.findall(r'name="AttenuationID" value="(\d+)"', b): att[a]+=1
    res[fn[:-4]]={"uBitsPositioning": dict(hist), "attenuation_ids": dict(att)}
json.dump(res,open(OUT+"/sound-positioning.json","w"),indent=1)
for k,v in res.items(): print(k, v["uBitsPositioning"], list(v["attenuation_ids"].items())[:4])
