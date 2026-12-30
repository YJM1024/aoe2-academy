#!/usr/bin/env python3
"""Enumerate all CAkDialogueEvent objects in the 32 dumped banks: arguments, keys,
leaf node -> CAkSound -> sourceID -> duration. Writes evidence/dialogue-events.json."""
import os, sys, json, collections
import xml.etree.ElementTree as ET
ROOT = "/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/audio-mix"
OUT = ROOT + "/sub/voice/evidence"
sys.path.insert(0, "/Users/yangjunmin/dsh-workspaces/aoe/playback/audio/scripts")
import wwise_lib as W

def fval(o, n):
    for f in o.iter("field"):
        if f.get("name") == n:
            return f.get("value")
    return None

stream = json.load(open(OUT + "/stream-durations-by-id.json"))
stream = {k: {int(i): d for i, d in v.items()} for k, v in stream.items()}
didx_cache = {}
def didx_for(bank):
    if bank in didx_cache: return didx_cache[bank]
    p = ROOT + "/banks/" + bank + ".bnk"
    data = open(p, "rb").read()
    ch = W.bank_chunks(data)
    db = next((c.body_offset for c in ch if c.tag == "DATA"), None)
    d = {e[0]: (e[1], e[2]) for e in W.didx_entries(data)}
    didx_cache[bank] = (d, data, db)
    return didx_cache[bank]

def duration(bank, src):
    d, data, db = didx_for(bank)
    src = int(src)
    if src in d and db is not None:
        off, ln = d[src]
        info = W.wem_info(data[db+off:db+off+ln])
        if info:
            x = W.wem_duration_s(info)
            if x: return round(x, 4), "didx"
    for k in ("root", "en"):
        if src in stream.get(k, {}):
            return round(stream[k][src], 4), "stream:" + k
    return None, "unresolved"

out = []
for fn in sorted(f for f in os.listdir(ROOT + "/banks_xml") if f.endswith(".xml")):
    bank = fn[:-4]
    root = ET.parse(ROOT + "/banks_xml/" + fn).getroot()
    lst = [c for c in root.find(".//object[@name='HircChunk']") if c.tag == "list"][0]
    objs = {fval(o, "ulID"): o for o in lst if o.get("name", "").startswith("CAk") and fval(o, "ulID")}
    for o in lst:
        if o.get("name") != "CAkDialogueEvent": continue
        uid = fval(o, "ulID")
        args = []
        for a in o.findall(".//object[@name='AkGameSync']"):
            args.append({"group": int(fval(a, "ulGroup")), "type": fval(a, "eGroupType"),
                         "type_fmt": a.find("field[@name='eGroupType']").get("valuefmt", "")})
        nodes = o.findall(".//object[@name='Node']")
        leaves = []
        for n in nodes:
            nid = fval(n, "audioNodeId")
            if not nid: continue
            t = objs.get(nid)
            rec = {"key": int(fval(n, "key")), "audioNodeId": int(nid), "weight": fval(n, "uWeight"),
                   "prob": fval(n, "uProbability")}
            if t is None:
                rec["target"] = None
            else:
                src = fval(t, "sourceID")
                d, how = duration(bank, src) if src is not None else (None, "nosrc")
                rec.update({"target_type": t.get("name"), "sourceID": int(src) if src else None,
                            "duration": d, "duration_src": how,
                            "pos_bits": fval(t, "uBitsPositioning"), "bus": fval(t, "OverrideBusId"),
                            "lang_specific": fval(t, "bIsLanguageSpecific")})
            leaves.append(rec)
        durs = [x["duration"] for x in leaves if x.get("duration")]
        out.append({
            "bank": bank, "id": int(uid), "probability": fval(o, "uProbability"),
            "depth": fval(o, "uTreeDepth"),
            "mode": (o.find(".//field[@name='uMode']").get("valuefmt", "") if o.find(".//field[@name='uMode']") is not None else ""),
            "arguments": args, "node_count": len(nodes), "leaf_count": len(leaves),
            "keys": [x["key"] for x in leaves],
            "dur_min": min(durs) if durs else None, "dur_max": max(durs) if durs else None,
            "leaves": leaves,
        })
json.dump(out, open(OUT + "/dialogue-events.json", "w"), indent=1)
for x in out:
    print(x["bank"], x["id"], "args", x["arguments"], "keys", x["leaf_count"], "dur", x["dur_min"], x["dur_max"])
print("wrote", len(out))
