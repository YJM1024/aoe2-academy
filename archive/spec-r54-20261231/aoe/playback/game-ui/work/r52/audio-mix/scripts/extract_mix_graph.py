import xml.etree.ElementTree as ET, json, collections
r=ET.parse("banks_xml/Base__50c63a23.xml").getroot()
hc=r.find(".//object[@name='HircChunk']")
def fv(o,n,default=None):
    f=o.find("field[@name='%s']"%n)
    if f is None:
        for x in o.iter("field"):
            if x.get("name")==n:
                f=x; break
    return f.get("value") if f is not None else default
res={"buses":{},"fxs":{},"aux":{},"devices":{},"attenuations":{},"conversion":{},"states":[],"switches":[]}
for o in hc.iter("object"):
    nm=o.get("name")
    uid=fv(o,"ulID")
    if nm=="CAkBus":
        b={"id":uid,"parent":(fv(o,"OverrideBusId") if fv(o,"OverrideBusId") not in (None,"0") else None),"props":{},"fx":[],"rtpcs":[],"ducks":[],"recovery":fv(o,"RecoveryTime"),"maxDuck":fv(o,"fMaxDuckVolume")}
        bip=o.find(".//object[@name='BusInitialParams']")
        if bip is not None:
            for p in bip.iter("object"):
                if p.get("name")=="AkPropBundle":
                    pid=fv(p,"pID")
                    if pid is not None: b["props"][pid]=fv(p,"pValue")
        fx=o.find(".//object[@name='BusInitialFxParams']")
        if fx is not None:
            for f in fx.iter("field"):
                if f.get("name") in ("uNumFx",): b["numFx"]=f.get("value")
            for f in fx.iter("field"):
                if f.get("name")=="fxID": b["fx"].append(f.get("value"))
            b["fxraw"]=ET.tostring(fx,encoding="unicode")[:300]
        for rt in o.findall(".//object[@name='RTPC']"):
            pts=[[fv(g,"From"),fv(g,"To"),fv(g,"Interp")] for g in rt.findall(".//object[@name='AkRTPCGraphPoint']")]
            b["rtpcs"].append({"rtpc":fv(rt,"RTPCID"),"param":fv(rt,"ParamID"),"accum":fv(rt,"rtpcAccum"),"scaling":fv(rt,"eScaling"),"n":len(pts),"pts":pts if len(pts)<=8 else pts[:4]+[["...",len(pts)]]})
        for d in o.findall(".//object[@name='AkDuckInfo']"):
            b["ducks"].append({x.get("name"):x.get("value") for x in d if x.tag=="field"})
        res["buses"][uid]=b
    elif nm=="CAkFxShareSet":
        res["fxs"][uid]={"fxID":fv(o,"FxID") or fv(o,"fxID"), "raw":fw if False else None}
    elif nm=="CAkAuxBus":
        res["aux"][uid]={"parent":(fv(o,"OverrideBusId") if fv(o,"OverrideBusId") not in (None,"0") else None)}
print("buses",len(res["buses"]),"fxs",len(res["fxs"]),"aux",list(res["aux"]))
# build tree
ch=collections.defaultdict(list)
for uid,b in res["buses"].items(): ch[b["parent"]].append(uid)
def tree(u,d=0):
    b=res["buses"][u]
    print("  "*d+f"{u} props={b['props']} nfx={len(b['fx'])} nrtpc={len(b['rtpcs'])}")
    for c in ch.get(u,[]): tree(c,d+1)
for root in ch.get(None,[]): tree(root)
json.dump(res,open("results/init-mix-graph.json","w"),indent=1)
print("roots",ch.get(None))
