#!/usr/bin/env python3
"""Voice-line inventory: per bank -> events -> actions -> target objects -> reachable sounds -> WEM durations.
Source: banks_xml (HIRC XML dump) + banks/*.bnk (DIDX/DATA) for durations. Read-only w.r.t. game install.
Writes evidence/bank-object-inventory.json, evidence/event-sound-map.json.
"""
import os, sys, json, struct, collections, re
import xml.etree.ElementTree as ET

WS = "/Users/yangjunmin/dsh-workspaces/aoe"
ROOT = WS + "/playback/game-ui/work/r52/audio-mix"
sys.path.insert(0, WS + "/playback/audio/scripts")
import wwise_lib as W

def fnv1(s):
    h = 2166136261
    for c in s.lower().encode():
        h = (h * 16777619) & 0xffffffff
        h ^= c
    return h

HITS = {int(k): v for k, v in json.load(open(ROOT + "/results/event-name-hits.json")).items()}
# keep only names that look like sound events (Play_*)
NAMES = {k: v for k, v in HITS.items() if v.lower().startswith("play_")}

def field(obj, name):
    for f in obj.iter("field"):
        if f.get("name") == name:
            return f.get("value")
    return None

def parse_bank(fn):
    path = ROOT + "/banks_xml/" + fn
    root = ET.parse(path).getroot()
    hc = root.find(".//object[@name='HircChunk']")
    lst = [c for c in hc if c.tag == "list"][0]
    return root, lst

def main(bankname):
    fn = bankname + ".xml"
    bnk = ROOT + "/banks/" + bankname + ".bnk"
    data = open(bnk, "rb").read() if os.path.exists(bnk) else b""
    didx = {}
    if data:
        chunks = W.bank_chunks(data)
        for tag, pos, size, body_off in [(c.tag, c.pos, c.size, c.body_offset) for c in chunks]:
            pass
        # didx
        for eid, off, ln in W.didx_entries(data):
            didx[eid] = (off, ln)
        data_body = next((c.body_offset for c in chunks if c.tag == "DATA"), None)
    else:
        data_body = None
    root, lst = parse_bank(fn)
    objs = {}
    counts = collections.Counter()
    events = {}
    for o in lst:
        nm = o.get("name")
        counts[nm] += 1
        uid = field(o, "ulID")
        if nm.startswith("CAk"):
            objs[uid] = (nm, o)
        if nm == "CAkEvent":
            acts = [field(a, "ulActionID") for a in o.findall(".//object[@name='Action']")]
            events[uid] = acts
    # action target map
    actions = {}
    for o in lst:
        if o.get("name", "").startswith("CAkAction"):
            actions[field(o, "ulID")] = (o.get("name"), field(o, "idExt"), o)
    print(bankname, "objects", len(objs), "events", len(events), counts.most_common(12))

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "en_Base__6558328e")
