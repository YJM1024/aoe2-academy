#!/usr/bin/env python3
"""R42-AUDIO: bus routing for every candidate sound object in the shipped voice manifest.
Reads the wwiser XML dump of Base.pck bank 0x0ddf6936 (R42_BANKS_XML) and walks DirectParentID /
OverrideBusId. Writes results/voice-routing-all.json (evidence only; read-only on inputs)."""
import re, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
XML = os.environ.get("R42_BANKS_XML", "/tmp/r42-sfx/banks.xml")
MAN = os.path.join(HERE, "..", "..", "..", "..", "public", "audio", "voice-manifest.json")
OUT = os.path.join(HERE, "..", "results", "voice-routing-all.json")
TYPE_BY_HIRC = {"1": "CAkState", "2": "CAkSound", "3": "CAkAction", "4": "CAkEvent", "5": "CAkRanSeqCntr", "7": "CAkActorMixer", "8": "CAkBus"}

def main():
    lines = open(XML, encoding="utf-8", errors="replace").readlines()
    objstart = {}
    for i, l in enumerate(lines):
        m = re.search(r'<object name="(CAk\w+)"', l)
        if not m: continue
        # fields of this object: ulID / OverrideBusId / DirectParentID within the object header (before next object at shallower depth is hard; limit window)
        off = None; bus = None; par = None; typ = m.group(1)
        j = i + 1
        while j < len(lines) and j < i + 120:
            s = lines[j]
            if s.strip().startswith("<object ") and s.count(" ") < l.count(" ") + 1 and j > i + 2:
                # sibling object deeper inside node base params is fine with same depth; stop at any object of shallower/equal depth once we have fields
                if "ulID" not in "\n".join(lines[i:j]) and j > i + 20: break
            if off is None:
                mm = re.search(r'name="ulID" value="(\d+)"', s)
                if mm: off = mm.group(1)
            if bus is None:
                mm = re.search(r'name="OverrideBusId" value="(\d+)"', s)
                if mm: bus = mm.group(1)
            if par is None:
                mm = re.search(r'name="DirectParentID" value="(\d+)"', s)
                if mm: par = mm.group(1)
            if off and bus is not None and par is not None: break
            j += 1
        if off and typ in ("CAkSound", "CAkRanSeqCntr", "CAkActorMixer"):
            objstart[off] = {"type": typ, "bus": bus, "parent": par}
    man = json.load(open(MAN))
    out = {"schema": "r42-voice-routing-all/1", "source": os.path.basename(XML) + " wwiser dump of Base.pck bank 0x0ddf6936", "nodes": objstart, "entries": {}}
    for e in man["entries"]:
        rows = []
        for c in e.get("candidates", []):
            so = str(int(c["soundObject"], 16))
            chain = []
            cur = so
            for _ in range(30):
                o = objstart.get(cur)
                if not o:
                    chain.append({"id": cur, "missing": True}); break
                chain.append({"id": cur, "type": o["type"], "bus": o["bus"], "parent": o["parent"]})
                cur = o["parent"]
                if not cur or cur == "0": break
            rows.append({"soundObject": c["soundObject"], "chain": chain})
        out["entries"][e["key"]] = rows
    json.dump(out, open(OUT, "w"), indent=1)
    # summary: first non-zero bus per sound object, and coverage
    cov = 0; tot = 0
    for k, rows in out["entries"].items():
        for r in rows:
            tot += 1
            bus = next((c["bus"] for c in r["chain"] if c.get("bus") and c["bus"] != "0"), None)
            if bus: cov += 1
            else: print("NO BUS", k, r["soundObject"], r["chain"][:3])
    print("sound objects", tot, "with a bus", cov, "nodes", len(objstart))

if __name__ == "__main__":
    main()
