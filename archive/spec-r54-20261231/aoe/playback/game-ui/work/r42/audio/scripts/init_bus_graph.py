#!/usr/bin/env python3
"""R42-AUDIO evidence: read init bank wwiser XML (bank-50c63a23-init.xml, v172) -> bus tree
with FNV-1(lowercase) verified names, static volume props and RTPC curves.
Writes results/init-bus-graph.json. Read-only on the evidence XML."""
import xml.etree.ElementTree as ET, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.abspath(os.path.join(HERE, "../../../../../.."))
XML = os.path.join(WS, "work/p1-spec/p1-music/evidence/bank-50c63a23-init.xml")
OUT = os.path.join(HERE, "..", "results", "init-bus-graph.json")

def fnv1_lower(s):
    h = 2166136261
    for b in s.lower().encode("utf-8"):
        h = ((h * 16777619) & 0xffffffff) ^ b
    return h

# name candidates to verify by hash (FNV-1 lower), not assumed
CAND_NAMES = {
    "master": "Master Audio Bus", "master2": "master audio bus", "master3": "Master",
    "sfx1": "sfx", "sfx2": "SFX", "vo1": "Vo", "vo2": "vo", "vo3": "Voice", "vo4": "VO",
    "narration1": "Narration", "narration2": "narration", "narration3": "Narrator",
    "ui1": "UI", "ui2": "ui", "ambience1": "ambience", "music1": "music", "music2": "Music",
}

def fval(f):
    return f.get("value") if f is not None else None

def main():
    r = ET.parse(XML).getroot()
    buses = [o for o in r.iter("object") if o.get("name") == "CAkBus"]
    name_by_hash = {}
    for label, nm in CAND_NAMES.items():
        name_by_hash.setdefault(fnv1_lower(nm), set()).add(nm)
    out = {"schema": "r42-init-bus-graph/1", "source": os.path.relpath(XML, WS), "busCount": len(buses), "buses": {}}
    for b in buses:
        bid = fval(b.find("field[@name='ulID']"))
        iv = b.find("object[@name='BusInitialValues']")
        parent = fval(iv.find("field[@name='OverrideBusId']"))
        props = {}
        for p in iv.iter("object"):
            if p.get("name") == "AkPropBundle":
                pid = p.find("field[@name='pID']"); pv = p.find("field[@name='pValue']")
                if pid is not None and pv is not None:
                    label = (pid.get("valuefmt") or "").split("[")[-1].rstrip("]")
                    props[label] = float(pv.get("value"))
        # only bus-volume-like props kept; others recorded too
        curves = []
        for c in iv.iter("object"):
            if c.get("name") == "RTPC":
                pts = []
                for o in c.iter("object"):
                    if o.get("name") == "AkRTPCGraphPoint":
                        pts.append([float(fval(o.find("field[@name='From']"))), float(fval(o.find("field[@name='To']"))),
                                    (o.find("field[@name='Interp']").get("valuefmt") or "").split("[")[-1].rstrip("]")])
                curves.append({
                    "rtpc": fval(c.find("field[@name='RTPCID']")),
                    "rtpcType": (c.find("field[@name='rtpcType']").get("valuefmt") or ""),
                    "accum": (c.find("field[@name='rtpcAccum']").get("valuefmt") or ""),
                    "param": (c.find("field[@name='ParamID']").get("valuefmt") or ""),
                    "curveId": fval(c.find("field[@name='rtpcCurveID']")),
                    "scaling": (c.find("field[@name='eScaling']").get("valuefmt") or ""),
                    "points": pts,
                })
        out["buses"][bid] = {
            "parent": parent if parent != "0" else None,
            "namesByHash": {k: sorted(v) for k, v in name_by_hash.items() if False},
            "nameCandidatesVerified": sorted(name_by_hash.get(int(bid), [])),
            "staticProps": props,
            "curves": curves,
        }
    with open(OUT, "w") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    # summary
    for bid, b in out["buses"].items():
        if b["nameCandidatesVerified"] or b["curves"] or b["staticProps"]:
            print(bid, b["nameCandidatesVerified"], "parent", b["parent"], b["staticProps"], "curves:",
                  [(c["rtpc"], c["scaling"], [(p[0], p[1], p[2]) for p in c["points"]]) for c in b["curves"]])
    print("written", OUT)

if __name__ == "__main__":
    main()
