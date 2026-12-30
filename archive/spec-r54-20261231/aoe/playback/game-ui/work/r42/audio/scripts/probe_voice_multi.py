#!/usr/bin/env python3
"""R42-VOI-04 probe: dump the object graph for the three multi_source_unresolved voice keys."""
import sys, os, struct, json
WS = "/Users/yangjunmin/dsh-workspaces/aoe"
sys.path.insert(0, os.path.join(WS, "playback/audio/scripts"))
import wwise_lib as W

GAME = os.path.expanduser("~/Library/Application Support/Steam/steamapps/common/AoE2DE/AgeOfEmpires2Data")
WW = os.path.join(GAME, "wwise")
BASE = os.path.join(WW, "Base.pck")
BANK0 = 0x0ddf6936

def fnv1_lower(s):
    h = 2166136261
    for b in s.lower().encode("utf-8"):
        h = ((h * 16777619) & 0xffffffff) ^ b
    return h

def load():
    pk = W.parse_akpk(BASE, root=WW)
    be = next(b for b in pk.banks if b.id == BANK0)
    data = W.read_entry(BASE, be)
    objs = W.parse_hirc(W.hirc_raw(data))
    byid = {}
    for o in objs:
        byid.setdefault(struct.unpack_from("<I", o.body, 0)[0], o)
    ev = W.parse_event_actions(objs)
    return data, objs, byid, ev

if __name__ == "__main__":
    data, objs, byid, ev = load()
    names = {"under_attack_conversion": "Play_Monk_Attacking", "under_attack_animals": "Play_Animal_Attack", "random_laugh": "Play_Taunt_11_Random"}
    for key, nm in names.items():
        eid = fnv1_lower(nm)
        print("=== %s %s eid=0x%08x actions=%s" % (key, nm, eid, [hex(a) for a in ev.get(eid, [])]))
        for a in ev.get(eid, []):
            ao = byid[a]
            print("  action", hex(a), "type", ao.type, "len", len(ao.body), ao.body[:20].hex())
            tgt = struct.unpack_from("<I", ao.body, 6)[0]
            o = byid.get(tgt)
            print("  target", hex(tgt), "type", o.type if o else None, "len", len(o.body) if o else None)
            print("   body:", o.body.hex())

