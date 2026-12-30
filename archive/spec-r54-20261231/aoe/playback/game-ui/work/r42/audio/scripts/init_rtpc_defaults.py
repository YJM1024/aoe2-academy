#!/usr/bin/env python3
"""R42-AUDIO evidence: initial values of the five volume game parameters from the init bank
(bank 0x50c63a23, v172, RTPCMgr list). Writes results/init-rtpc-defaults.json.
Read-only on the evidence XML. MUS-20 / MUS-17."""
import xml.etree.ElementTree as ET, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.abspath(os.path.join(HERE, "../../../../../.."))
XML = os.path.join(WS, "work/p1-spec/p1-music/evidence/bank-50c63a23-init.xml")
OUT = os.path.join(HERE, "..", "results", "init-rtpc-defaults.json")

VOL = {"global": "2115185289", "music": "1006694123", "sound": "1564184899",
       "voice": "2295491857", "narrator": "1170731527"}

def main():
    r = ET.parse(XML).getroot()
    out = {"schema": "r42-init-rtpc-defaults/1",
           "source": "work/p1-spec/p1-music/evidence/bank-50c63a23-init.xml (bank 0x50c63a23, v172) RTPCMgr",
           "initialValues": {}, "volumeChannels": {}}
    for o in r.iter("object"):
        if o.get("name") == "RTPCRamping":
            rid = o.find("field[@name='RTPC_ID']").get("value")
            out["initialValues"][rid] = float(o.find("field[@name='fValue']").get("value"))
    for ch, rid in VOL.items():
        out["volumeChannels"][ch] = {"rtpc": rid, "initial": out["initialValues"].get(rid)}
    json.dump(out, open(OUT, "w"), indent=1)
    for ch, v in out["volumeChannels"].items():
        print(ch, v)
    print("written", OUT)

if __name__ == "__main__":
    main()
