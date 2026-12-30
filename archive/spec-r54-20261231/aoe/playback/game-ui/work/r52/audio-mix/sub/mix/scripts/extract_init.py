import xml.etree.ElementTree as ET, json, sys, os
INIT="../../banks_xml/Base__50c63a23.xml"
r=ET.parse(INIT).getroot()
hirc=r.find(".//object[@name='HircChunk']").find("list[@name='listLoadedItem']")

def F(e, name):
    for x in e.findall("field"):
        if x.get("name")==name: return x.get("value")
    return None

def bits(e, name="byBitVector"):
    out={}
    for x in e.findall("field"):
        if x.get("name")==name:
            for b in x.findall("field"):
                out[b.get("name")]=b.get("value")
            out["_value"]=x.get("value")
            return out
    return None

def props(bip):
    out=[]
    if bip is None: return out
    for pb in bip.iter("object"):
        if pb.get("name")!="AkPropBundle": continue
        pid=F(pb,"pID"); pv=F(pb,"pValue"); pf=F(pb,"pValuefmt") or ""
        out.append({"id":int(pid), "idfmt":pf, "value":float(pv) if pv is not None else None})
    return out

def rtpcs(e):
    out=[]
    for rt in e.findall(".//object[@name='RTPC']"):
        pts=[]
        for g in rt.findall(".//object[@name='AkRTPCGraphPoint']"):
            pts.append({"from":float(F(g,"From")),"to":float(F(g,"To")),"interp":int(F(g,"Interp")),
                        "interpfmt":(g.find("field[@name='Interp']").get("valuefmt") or "")})
        out.append({"rtpc":int(F(rt,"RTPCID")), "rtpcType":int(F(rt,"rtpcType") or 0), "accum":int(F(rt,"rtpcAccum") or 0),
                    "param":int(F(rt,"ParamID")), "paramfmt":(rt.find("field[@name='ParamID']").get("valuefmt") or ""),
                    "curveId":int(F(rt,"rtpcCurveID")), "scaling":int(F(rt,"eScaling") or 0),
                    "scalingfmt":(rt.find("field[@name='eScaling']").get("valuefmt") or ""), "points":pts})
    return out

res={"source":"banks_xml/Base__50c63a23.xml","buses":{},"auxbus":{},"fxs":{},"devices":{},"attenuation":{},"plugins":[],"stmg":{},"misc":{}}
for it in hirc:
    nm=it.get("name")
    d={x.get("name"):x.get("value") for x in it.findall("field")}
    uid=d.get("ulID")
    if nm in ("CAkBus","CAkAuxBus"):
        biv=it.find("object[@name='BusInitialValues']")
        bip=biv.find(".//object[@name='BusInitialParams']")
        pos=bip.find("object[@name='PositioningParams']")
        aux=bip.find("object[@name='AuxParams']")
        fx=it.find(".//object[@name='BusInitialFxParams']")
        fxl=[]
        if fx is not None:
            for c in fx.findall(".//object[@name='FXChunk']"):
                fxl.append({"index":int(F(c,"uFXIndex")),"fxID":int(F(c,"fxID")),"fxIDfmt":(c.find("field[@name='fxID']").get("valuefmt") or ""),
                            "bBypass":F(c,"bBypass"), "bShareSet":F(c,"bShareSet")})
        ducks=[]
        for dk in it.findall(".//object[@name='AkDuckInfo']"):
            ducks.append({k.replace(" ",""):(float(v) if k in ("DuckVolume",) else (int(v) if v is not None and v.lstrip("-").isdigit() else v)) for k,v in ((x.get("name"),x.get("value")) for x in dk.findall("field"))})
        b={"name":nm, "id":int(uid), "parent":int(F(biv,"OverrideBusId")), "device":int(F(biv,"idDeviceShareset") or 0),
           "props":props(bip.find(".//list[@name='pProps']")), "positioning":bits(pos,"uBitsPositioning") if pos is not None else None,
           "auxParams":bits(aux,"byBitVector") if aux is not None else None,
           "reflectionsAuxBus":int(F(aux,"reflectionsAuxBus") or 0) if aux is not None else None,
           "behavior":bits(bip,"byBitVector") if bip is not None else None,
           "u16MaxNumInstance":int(F(bip,"u16MaxNumInstance") or 0),
           "uChannelConfig":{**{x.get("name"):x.get("value") for x in bip.findall("field[@name='uChannelConfig']/field")}, "raw":F(bip,"uChannelConfig")},
           "hdr":bits(bip,"byBitVector") if bip is not None else None,
           "recoveryTimeMs":int(F(biv,"RecoveryTime") or 0), "fMaxDuckVolume":float(F(biv,"fMaxDuckVolume") or -96),
           "ducks":ducks, "fx":fxl,
           "rtpcs":rtpcs(it.find("object[@name='InitialRTPC']") if it.find("object[@name='InitialRTPC']") is not None else it)}
        # state chunk counts
        sc=it.find(".//object[@name='StateChunk']")
        if sc is not None:
            b["stateChunk"]={"props":int(F(sc,"ulNumStateProps") or 0),"groups":int(F(sc,"ulNumStateGroups") or 0)}
        (res["auxbus"] if nm=="CAkAuxBus" else res["buses"])[str(uid)]=b
    elif nm=="CAkFxShareSet":
        fbi=it.find("object[@name='FxBaseInitialValues']")
        f={"id":int(uid),"fxID":int(F(fbi,"fxID")),"fxIDfmt":(fbi.find("field[@name='fxID']").get("valuefmt") or ""),
           "size":int(F(fbi,"uSize") or 0), "rtpcs":rtpcs(it),
           "stateChunk":{"props":int(F(it.find('.//object[@name="StateChunk"]'),"ulNumStateProps") or 0) if it.find('.//object[@name="StateChunk"]') is not None else 0}}
        # parameter blocks: clone whole XML minus StateChunk into structured generic
        pb={}
        for child in fbi:
            if child.tag!="object": continue
            cn=child.get("name")
            if cn in ("InitialRTPC","StateChunk"): continue
            if cn=="AkMeterFXParams":
                pb={"type":cn,"fields":{x.get("name"):x.get("value") for x in child.findall("field")}}
            else:
                def flat(o, pre=""):
                    out={}
                    for c in o:
                        if c.tag=="field": out[pre+c.get("name")]=c.get("value")
                        elif c.tag=="object":
                            nm=c.get("name")
                            if nm=="EQModuleParams": out[pre+nm+"["+c.get("index")+"]"]={x.get("name"):x.get("value") for x in c.findall("field")}
                            elif nm=="RTPCParams" or nm=="InvariantParams" or nm=="AlgorithmTunings": out.update(flat(c, pre+nm+"."))
                            elif nm=="RTPCMgr": 
                                for r0 in c.findall("object[@name='RTPC']"):
                                    out.update(flat(r0, pre+nm+"."))
                            elif nm=="AkRTPCGraphPoint": out[pre+nm+"."+str(c.get("index"))]={x.get("name"):x.get("value") for x in c.findall("field")}
                            else: out.update(flat(c, pre+nm+"."))
                    return out
                pb={"type":cn,"fields":flat(child)}
        f["params"]=pb
        res["fxs"][str(uid)]=f
    elif nm=="CAkAudioDevice":
        fbi=it.find("object[@name='AudioDeviceInitialValues']")
        res["devices"][str(uid)]={"id":int(uid),"fields":{x.get("name"):x.get("value") for x in fbi.iter("field")}, "rtpcs":rtpcs(it)}
    elif nm=="CAkAttenuation":
        ai=it.find("object[@name='AttenuationInitialValues']")
        curves=[]
        for ct in ai.iter("object"):
            if ct.get("name")=="CAkConversionTable":
                pts=[{"from":float(F(g,"From")),"to":float(F(g,"To")),"interp":int(F(g,"Interp")),
                      "interpfmt":(g.find("field[@name='Interp']").get("valuefmt") or "")} for g in ct.findall(".//object[@name='AkRTPCGraphPoint']")]
                curves.append({"scaling":int(F(ct,"eScaling")),"scalingfmt":(ct.find("field[@name='eScaling']").get("valuefmt") or ""),"points":pts})
        ctu=[int(F(ai,"curveToUse[%d]"%i)) for i in range(24)]
        res["attenuation"][str(uid)]={"id":int(uid),"bIsHeightSpreadEnabled":int(F(ai,"bIsHeightSpreadEnabled")),"bIsConeEnabled":int(F(ai,"bIsConeEnabled")),
            "NumCurves":int(F(ai,"NumCurves")),"curveToUse":ctu,"curves":curves}
res["plugins"]=[{"id":int(F(p,"ulPluginID")),"idfmt":(p.find("field[@name='ulPluginID']").get("valuefmt") or ""),"dll":F(p,"pDLLName")} for p in r.find(".//object[@name='PluginChunk']").iter("object") if p.get("name")=="IAkPlugin"]
g=r.find(".//object[@name='GlobalSettingsChunk']")
st={}
for x in g.findall("field"): st[x.get("name")]=x.get("value")
st["stateGroups"]=[{x.get("name"):x.get("value") for x in sg.findall("field")} for sg in g.findall(".//object[@name='AkStateGroup']")]
st["switchGroups"]=[{x.get("name"):x.get("value") for x in sg.findall("field")} for sg in g.findall(".//object[@name='SwitchGroups']")]
st["params"]=[{x.get("name"):x.get("value") for x in p.findall("field")} for p in g.findall(".//object[@name='RTPCRamping']")]
res["stmg"]=st
sc=r.find(".//object[@name='StateChunk']")
env=r.find(".//object[@name='EnvSettingsChunk']")
res["env"]={x.get("name"):x.get("value") for x in env.findall("field")}
res["platform"]={x.get("name"):x.get("value") for x in r.find(".//object[@name='CustomPlatformChunk']").findall("field")}
json.dump(res,open("results/init-full.json","w"),indent=1)
print("buses",len(res["buses"]),"aux",len(res["auxbus"]),"fx",len(res["fxs"]),"dev",len(res["devices"]),"att",len(res["attenuation"]))
print("stmg params",len(res["stmg"]["params"]))
for p in res["stmg"]["params"]: print(" ",p)
print("root", [k for k,v in res["buses"].items() if v["parent"]==0])
for k,v in res["buses"].items():
    print(k, "parent",v["parent"], "dev",v["device"], "fx",[(x["fxID"],x["bShareSet"],x["bBypass"]) for x in v["fx"]], "rtpc",[(x["rtpc"],x["param"],x["accum"],x["scaling"],len(x["points"])) for x in v["rtpcs"]], "props",[(p["id"],p["value"]) for p in v["props"]], "duck",len(v["ducks"]), "maxinst",v["u16MaxNumInstance"], "state",v.get("stateChunk"))
