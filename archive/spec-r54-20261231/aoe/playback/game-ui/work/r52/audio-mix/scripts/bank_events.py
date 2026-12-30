import os,re,json,collections
import xml.etree.ElementTree as ET
D="banks_xml"
out={}
for fn in sorted(os.listdir(D)):
    root=ET.parse(os.path.join(D,fn)).getroot()
    info={"events":[],"banks":[]}
    for obj in root:
        nm=obj.get("name")
        if nm=="HircChunk":
            for o in obj:
                if o.get("name")=="CAkEvent":
                    d={f.get("name"):f.get("value") for f in o.iter("field")}
                    info["events"].append(d.get("ulID"))
    out[fn.replace(".xml","")]=info
json.dump(out,open("results/bank-events.json","w"),indent=0)
allid=set(); tot=0
for k,v in out.items():
    tot+=len(v["events"]); allid|=set(v["events"])
print("total event objects",tot,"distinct event ids",len(allid))
# check overlaps
c=collections.Counter()
for k,v in out.items():
    for e in set(v["events"]): c[e]+=1
dup=[e for e,n in c.items() if n>1]
print("ids in >1 bank:",len(dup), dup[:10])
