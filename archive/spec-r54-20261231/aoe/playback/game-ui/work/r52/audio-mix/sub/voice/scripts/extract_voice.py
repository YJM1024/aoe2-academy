#!/usr/bin/env python3
"""Voice line extraction: every HIRC event in the 32 dumped banks -> actions -> play target ->
containers -> CAkSound -> sourceID -> WEM duration (DIDX embedded or pck stream).

Outputs (sub/voice/evidence):
  voice-events.json        per-event: bank, name(if FNV-recovered), action ids, play targets,
                           leaf sound count, sourceIDs, durations (min/max/sum), paths depth
  voice-bank-summary.json  per-bank totals
Usage: python3 scripts/extract_voice.py [bank ...]
"""
import os, sys, json, struct, collections
import xml.etree.ElementTree as ET

WS = "/Users/yangjunmin/dsh-workspaces/aoe"
ROOT = WS + "/playback/game-ui/work/r52/audio-mix"
OUT = ROOT + "/sub/voice/evidence"
sys.path.insert(0, WS + "/playback/audio/scripts")
import wwise_lib as W
sys.path.insert(0, ROOT + "/sub/voice/scripts")

NAMES = {int(k): v for k, v in json.load(open(ROOT + "/results/event-name-hits.json")).items()
         if v.lower().startswith("play_")}
CIVKEYS = {int(k): v for k, v in json.load(open(ROOT + "/results/de-key-civnames.json")).items() if v}

def fval(o, name):
    for f in o.iter("field"):
        if f.get("name") == name:
            return f.get("value")
    return None

def fvals(o, name):
    return [f.get("value") for f in o.iter("field") if f.get("name") == name]


def load_didx(bank):
    bnk = ROOT + "/banks/" + bank + ".bnk"
    if not os.path.exists(bnk):
        return {}, None
    data = open(bnk, "rb").read()
    ch = W.bank_chunks(data)
    didx = {}
    for eid, off, ln in W.didx_entries(data):
        didx[eid] = (off, ln)
    data_body = next((c.body_offset for c in ch if c.tag == "DATA"), None)
    return didx, data


def duration_of(didx, data, data_body, src):
    src = int(src)
    if src not in didx or data is None or data_body is None:
        return None, "nostream"
    off, ln = didx[src]
    blob = data[data_body + off: data_body + off + ln]
    info = W.wem_info(blob)
    if not info:
        return None, "badriff"
    d = W.wem_duration_s(info)
    return (round(d, 4) if d else None), info.codec


def process(bank, acc_events, acc_summary):
    xmlf = ROOT + "/banks_xml/" + bank + ".xml"
    root = ET.parse(xmlf).getroot()
    hc = root.find(".//object[@name='HircChunk']")
    lst = [c for c in hc if c.tag == "list"][0]
    objs = {}
    counts = collections.Counter()
    for o in lst:
        nm = o.get("name", "")
        uid = fval(o, "ulID")
        if nm.startswith("CAk") and uid is not None:
            objs[uid] = o
            counts[nm] += 1
    # index by type for quick lookup
    types = {uid: o.get("name") for uid, o in objs.items()}

    def children(uid):
        o = objs.get(uid)
        if o is None:
            return []
        out = []
        for f in o.iter("field"):
            n = f.get("name")
            if n in ("ulChildID", "NodeID", "ulPlayID"):
                out.append(f.get("value"))
        return out

    def leaves(root_uid, maxdepth=12, types_out=None, cstat=None, cids=None):
        # DFS over containers -> CAkSound sourceIDs
        seen = set()
        stack = [(root_uid, 0)]
        sounds = []
        while stack:
            u, d = stack.pop()
            if u in seen or d > maxdepth:
                continue
            seen.add(u)
            o = objs.get(u)
            if o is None:
                continue
            t = o.get("name")
            if t == "CAkSound":
                sounds.append(u)
                continue
            if cstat is not None:
                cstat[t] = cstat.get(t, 0) + 1
                if t not in ("CAkActorMixer",) and cids is not None:
                    cids.add(u)
            for c in children(u):
                stack.append((c, d + 1))
        return sounds

    didx, data = load_didx(bank)
    data_body = None
    if data is not None:
        ch = W.bank_chunks(data)
        data_body = next((c.body_offset for c in ch if c.tag == "DATA"), None)
    dest_cache = {}
    sound_src = {}
    for uid, o in objs.items():
        if o.get("name") == "CAkSound":
            s = fval(o, "sourceID")
            sound_src[uid] = s

    def info_for(sounds):
        srcs = []
        for s in sounds:
            src = sound_src.get(s)
            if src is not None:
                srcs.append(src)
        key = tuple(sorted(set(srcs)))
        if key in dest_cache:
            return dest_cache[key]
        durs = []
        codecs = collections.Counter()
        missing = 0
        for src in key:
            d, extra = duration_of(didx, data, data_body, int(src))
            if d is None:
                missing += 1
            else:
                durs.append(d)
                codecs[extra] += 1
        res = {"n_src": len(key), "durs": durs, "missing": missing, "codecs": dict(codecs), "srcs": list(key)}
        dest_cache[key] = res
        return res

    def container_detail(cids):
        out = {}
        for c in cids:
            o = objs.get(c)
            if o is None: continue
            t = o.get("name")
            if t == "CAkRanSeqCntr":
                out.setdefault("ranseq", []).append({"id": c,
                    "mode": fval(o, "eMode"), "randmode": fval(o, "eRandomMode"),
                    "children": len(fvals(o, "ulChildID")), "loop": fval(o, "sLoopCount")})
            elif t == "CAkSwitchCntr":
                out.setdefault("switch", []).append({"id": c, "group": fval(o, "ulGroupID"),
                    "default": fval(o, "ulDefaultSwitch"),
                    "switches": [[f.get("value") for f in p.iter("field") if f.get("name") in ("ulSwitchID",)] + [f.get("value") for f in p.iter("field") if f.get("name") in ("NodeID",)] for p in o.iter("object") if p.get("name") == "CAkSwitchPackage"]})
            elif t == "CAkLayerCntr":
                out.setdefault("layer", []).append({"id": c, "children": len(fvals(o, "ulChildID"))})
        return out

    events = [(uid, o) for uid, o in objs.items() if o.get("name") == "CAkEvent"]
    bank_sounds = set()
    n_leaf_total = 0
    for uid, o in events:
        acts = [f.get("value") for f in o.iter("field") if f.get("name") == "ulActionID"]
        # events in XML may also be read via .//Action; use fields (works for both layouts)
        targets = []
        for a in acts:
            ao = objs.get(a)
            if ao is None:
                continue
            t = ao.get("name")
            if t == "CAkActionPlay":
                targets.append(fval(ao, "idExt"))
            elif t == "CAkActionPlayEvent":
                targets.append(("EVENT", fval(ao, "idExt")))
        soundset = []
        cstat = {}
        cids = set()
        for t in targets:
            if isinstance(t, tuple):
                continue
            soundset.extend(leaves(t, cstat=cstat, cids=cids))
        soundset = list(dict.fromkeys(soundset))
        bank_sounds.update(soundset)
        ii = info_for(soundset)
        durs = ii["durs"]
        name = NAMES.get(int(uid))
        rec = {
            "bank": bank, "id": int(uid), "name": name,
            "actions": acts, "targets": [t if not isinstance(t, tuple) else f"event:{t[1]}" for t in targets],
            "sounds": len(soundset), "sources": ii["n_src"],
            "dur_min": min(durs) if durs else None, "dur_max": max(durs) if durs else None,
            "dur_sum": round(sum(durs), 3) if durs else None,
            "missing": ii["missing"], "source_ids": sorted(set(str(x) for x in info_for(soundset)["srcs"])), "containers": cstat,
            "container_detail": container_detail(cids),
        }
        acc_events.append(rec)
        n_leaf_total += len(soundset)
    acc_summary[bank] = {
        "objects": dict(counts), "events": len(events),
        "named_events": sum(1 for uid, _ in events if int(uid) in NAMES),
        "sounds_with_didx_duration": sum(1 for src in sound_src.values() if src in didx),
        "sounds": len(sound_src), "events_leaf_sounds_sum": n_leaf_total,
    }
    print(bank, "events", len(events), "sounds", len(sound_src), "named", acc_summary[bank]["named_events"], flush=True)


def main():
    banks = sys.argv[1:]
    if not banks:
        banks = sorted(f[:-4] for f in os.listdir(ROOT + "/banks_xml") if f.endswith(".xml"))
    ev_path = OUT + "/voice-events.json"
    sm_path = OUT + "/voice-bank-summary.json"
    acc = json.load(open(ev_path)) if (banks != [] and os.path.exists(ev_path) and len(banks) < 5) else []
    sm = json.load(open(sm_path)) if os.path.exists(sm_path) and len(banks) < 5 else {}
    if len(banks) >= 5:
        acc = []; sm = {}
    acc = [e for e in acc if e["bank"] not in set(banks)]
    for b in banks:
        process(b, acc, sm)
    json.dump(acc, open(ev_path, "w"))
    json.dump(sm, open(sm_path, "w"), indent=1)
    print("wrote", len(acc), "events")

if __name__ == "__main__":
    main()
