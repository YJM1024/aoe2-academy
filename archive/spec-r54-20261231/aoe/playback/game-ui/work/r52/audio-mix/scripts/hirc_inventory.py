import os,re,json,collections
import xml.etree.ElementTree as ET
D="banks_xml"
rows={}
for fn in sorted(os.listdir(D)):
    root=ET.parse(os.path.join(D,fn)).getroot()
    hc=root.find(".//object[@name='HircChunk']")
    types=collections.Counter()
    ev=[]; 
    for o in hc.iter('object'):
        nm=o.get("name")
        if nm and (nm.startswith("CAk") or nm=="AkMusicTransitionRule" or nm.startswith("Ak")):
            types[nm]+=1
        if nm=="CAkEvent":
            f=o.find("field[@name='ulID']")
            if f is not None: ev.append(int(f.get("value")))
    rows[fn.replace(".xml","")]={"types":dict(types),"events":len(ev),"eventIds":ev}
json.dump(rows,open("results/hirc-inventory.json","w"))
# aggregate
agg=collections.Counter()
allEv=collections.Counter()
for k,v in rows.items():
    for t,n in v["types"].items(): agg[t]+=n
    for e in v["eventIds"]: allEv[e]+=1
print("events total",sum(r["events"] for r in rows.values()),"distinct",len(allEv),"dups",sum(1 for e,n in allEv.items() if n>1))
print("CAk types:",{k:n for k,n in agg.most_common() if k.startswith("CAk")})
