import xml.etree.ElementTree as ET, json, os
BASE="/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/audio-mix/banks_xml"
OUT="/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/audio-mix/sub/music/results"
def F(o):
    return {x.get('name'):x.get('value') for x in o.findall('field')}
def child(o,name):
    for c in o:
        if c.tag=='object' and c.get('name')==name: return c
    return None
def children(o,name='object'):
    return o.findall(name)

BANKS=sorted(f[:-4] for f in os.listdir(BASE) if f.endswith('.xml'))
data={}
for bn in BANKS:
    root=ET.parse(os.path.join(BASE,bn+'.xml')).getroot()
    hc=root.find(".//object[@name='HircChunk']")
    if hc is None:
        print('no HIRC',bn); continue
    objs={}
    for o in hc.iter('object'):
        nm=o.get('name','')
        if not nm.startswith('CAk'): continue
        f=F(o)
        uid=f.get('ulID')
        if uid: objs[uid]=(nm,o)
    data[bn]=objs

# global object index across banks
allobjs={}
for bn,objs in data.items():
    for uid,(nm,o) in objs.items():
        allobjs.setdefault(uid,[]).append((bn,nm,o))

def resolve(uid):
    return allobjs.get(str(uid),[])

# containers summary
summary={}
for bn,objs in data.items():
    c={}
    for uid,(nm,o) in objs.items():
        if nm in ('CAkMusicSwitchCntr','CAkMusicRanSeqCntr','CAkMusicSegment','CAkMusicTrack','CAkStinger','CAkDialogueEvent','CAkSwitchCntr'):
            c.setdefault(nm,0); c[nm]+=1
    summary[bn]=c
print(json.dumps(summary,indent=1))
json.dump(summary,open(OUT+'/music-object-counts.json','w'))
