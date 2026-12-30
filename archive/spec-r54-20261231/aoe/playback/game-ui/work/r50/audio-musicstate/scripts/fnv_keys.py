#!/usr/bin/env python3
"""Match bank switch keys and game-code ids to FNV1/FNV1a hashes of candidate names."""
import json,sys
def fnv1(s):
    h=2166136261
    for c in s.encode():
        h=(h*16777619)&0xffffffff; h^=c
    return h
def fnv1a(s):
    h=2166136261
    for c in s.encode():
        h=((h^c)*16777619)&0xffffffff
    return h
keys={221232726:'key0',290285391:'key1',979765101:'key2',1048449605:'key3',1258712283:'key4',1668749452:'key5',2201105581:'key6',2245897240:'key7',4212191649:'key8'}
names=sys.argv[1:] or ['credits','frontend','history','lobby','lose','map','win','no','unknown','ingame','menu','Music','music','ambience','ambiance','Animal','Weapon','Battle','Narrator','narrator','frontend_menu','MUSIC','game','gameover','paused','pause','result','results','victory','defeat']
out={}
for n in names:
    for f,fn in (('fnv1',fnv1),('fnv1a',fnv1a)):
        h=fn(n)
        if h in keys: out[keys[h]]=(n,f)
        if h in (0xedf036d6,0xd6c13b27,0x476fe31a,3991942870,0x6377188c): out[hex(h)]=(n,f)
print(json.dumps({'switch_keys_found':out},ensure_ascii=False,indent=1))
