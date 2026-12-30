import os,json,collections
import xml.etree.ElementTree as ET
D="banks_xml"
def fv(o,n,default=None):
    f=o.find("field[@name='%s']"%n)
    if f is None:
        for x in o.iter("field"):
            if x.get("name")==n: f=x; break
    return f.get("value") if f is not None else default
allobj={}
actions={}
events={}
for fn in sorted(os.listdir(D)):
    root=ET.parse(os.path.join(D,fn)).getroot()
    hc=root.find(".//object[@name='HircChunk']")
    bid=fn.replace(".xml","")
    for o in hc.iter("object"):
        nm=o.get("name","")
        if not nm.startswith("CAk"): continue
        uid=fv(o,"ulID")
        if nm=="CAkEvent":
            acts=[]
            for a in o.findall(".//object[@name='Action']"):
                acts.append(fv(a,"ulActionID"))
            events.setdefault(uid,[]).append({"bank":bid,"actions":acts,"instanceLimit":fv(o,"instanceLimit"),"cooldown":fv(o,"cooldownTime")})
        elif nm.startswith("CAkAction"):
            d={"type":nm,"id":uid,"bank":bid,"actionType":fv(o,"ulActionType"),"idExt":fv(o,"idExt"),"params":[]}
            for f in o.iter("field"):
                n=f.get("name")
                if n in ("bIsBus","eFadeCurve") or (n and ("Fade" in n or "fade" in n)): d.setdefault("f",{})[n]=f.get("value")
            actions[uid]=d
print("events",len(events),"actions",len(actions))
c=collections.Counter(a["type"] for a in actions.values()); print(c)
# event action resolution
ac=collections.Counter()
for uid,lst in events.items():
    for e in lst:
        for a in e["actions"]:
            t=actions.get(a,{}).get("type","missing")
            ac[t]+=1
print("event->action refs",ac)
# actions not referenced by events
ref=set(a for lst in events.values() for e in lst for a in e["actions"])
print("orphan actions",len([a for a in actions if a not in ref]))
json.dump({"events":events,"actions":actions},open("results/events-actions.json","w"))
