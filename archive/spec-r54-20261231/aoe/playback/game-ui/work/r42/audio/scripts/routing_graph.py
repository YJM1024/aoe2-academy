#!/usr/bin/env python3
"""R42-AUDIO routing evidence: for the 3 multi-candidate containers and their sound objects, walk the
DirectParentID chain in the wwiser XML until a node with a non-zero OverrideBusId is found.
Writes results/voice-routing.json. Read-only on the XML dump (/tmp/r42-sfx/banks.xml)."""
import re, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
XML = os.environ.get("R42_BANKS_XML", "/tmp/r42-sfx/banks.xml")
OUT = os.path.join(HERE, "..", "results", "voice-routing.json")
TYPES = {"CAkSound": 2, "CAkRanSeqCntr": 5, "CAkActorMixer": 7, "CAkBus": 8, "CAkDialogueEvent": 12, "CAkState": 1, "CAkEvent": 4, "CAkAction": 3}
idd = re.compile(r'name="ulID" value="(\d+)"')
busd = re.compile(r'name="OverrideBusId" value="(\d+)"')
pard = re.compile(r'name="DirectParentID" value="(\d+)"')

def fval(lines, start, name):
    for j in range(start, min(start + 250, len(lines))):
        if f'name="{name}"' in lines[j]:
            m = re.search(r'value="([^"]*)"', lines[j])
            return m.group(1) if m else None
    return None

def main():
    lines = open(XML, encoding="utf-8", errors="replace").readlines()
    objs = {}
    for i, l in enumerate(lines):
        m = idd.search(l)
        if m and i > 0:
            for t in ("CAkSound", "CAkRanSeqCntr", "CAkActorMixer"):
                if f'name="{t}"' in lines[i-4] or f'name="{t}"' in lines[i-3] or f'name="{t}"' in lines[i-2]:
                    uid = m.group(1)
                    objs[uid] = {"type": t, "line": i, "bus": fval(lines, i, "OverrideBusId"), "parent": fval(lines, i, "DirectParentID")}
                    break
    res = {}
    for k, v in objs.items():
        res[k] = v
    # chain walk for given starts
    starts = sys.argv[1:] or ["1803405", "796235772", "541720857"]
    chains = {}
    for s in starts:
        chain = []
        cur = s
        for _ in range(30):
            o = objs.get(cur)
            if not o: chain.append({"id": cur, "missing": True}); break
            chain.append({"id": cur, "type": o["type"], "bus": o["bus"], "parent": o["parent"]})
            cur = o["parent"]
            if not cur or cur == "0": break
            # stop at first non-zero bus? keep walking fully
        chains[s] = chain
    out = {"schema": "r42-voice-routing/1", "source": "Base.pck 0x0ddf6936 HIRC DirectParentID/OverrideBusId (wwiser XML)", "chains": chains,
           "nodes": {k: objs[k] for k in set(sum(([c["id"] for c in ch] for ch in chains.values()), [])) if k in objs}}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, "w"), indent=1)
    for s, ch in chains.items():
        print(s, [(c.get("id"), c.get("type"), c.get("bus")) for c in ch])

if __name__ == "__main__":
    main()
