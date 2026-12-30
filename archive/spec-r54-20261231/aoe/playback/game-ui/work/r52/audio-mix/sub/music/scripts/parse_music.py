import xml.etree.ElementTree as ET, json, os, sys, glob

BASE = "/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/audio-mix"
MUSIC_BANKS = ["Base__61a7d0be","Base__4dd01702","Pompeii__28a8799c"]
ALSO = ["Base__0ddf6936","Base__1dfb86e3","Base__50c63a23","DLC1__1a5d40fa","DLC2__f0c80102","DLC3__73d1ce6c","DLC4__ccacf0d8","DLC7__c71e78f8","DLCParis__d713d4c7","Pompeii__39953bd4","Pompeii__91034fa1"]

def fields(obj):
    d={}
    for f in obj.findall('field'):
        d[f.get('name')]=f.get('value')
    return d

def fval(elem):
    return elem.get('value') if elem is not None else None

def getpath(obj,*names):
    cur=obj
    for n in names:
        cur=cur.find('object[@name="%s"]'%n)
        if cur is None: return None
    return cur

def textof(el): return el.get('value') if el is not None else None

# Parse object XML file into music objects
def parse_bank(path):
    tree=ET.parse(path)
    root=tree.getroot()
    objs=[]
    # all HIRC objects are nested under <object name="HIRC"><list name="pObjects"> maybe
    # find all CAk* objects
    for o in root.iter('object'):
        n=o.get('name','')
        if n.startswith('CAk') or n=='AkMusicSwitchCntr' or n=='CAkMusicSwitchCntr':
            objs.append(o)
    return root

if __name__=='__main__':
    for bn in MUSIC_BANKS:
        root=parse_bank(f"{BASE}/banks_xml/{bn}.xml")
        # list distinct names
        from collections import Counter
        c=Counter(o.get('name') for o in root.iter('object'))
        print(bn, {k:v for k,v in c.items() if 'Music' in k or 'Stinger' in k or 'Dialogue' in k})
