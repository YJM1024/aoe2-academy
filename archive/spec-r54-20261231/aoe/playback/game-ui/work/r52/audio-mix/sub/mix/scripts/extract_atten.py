import xml.etree.ElementTree as ET, json, glob, os
files=['banks_xml/Base__50c63a23.xml','banks_xml/Base__0ddf6936.xml','banks_xml/Pompeii__39953bd4.xml']
def F(e,name):
    x=e.find("field[@name='%s']"%name)
    return x.get("value") if x is not None else None
out={"tables":[],"note":"CAkAttenuation in init (1), base (7), Pompeii (5). curveToUse[24] indices by AttenuationInitialValues; -1/-2 per Wwise ( -1 = none/inherit, -2 = ? )"}
for f in files:
    r=ET.parse(os.path.join('../..',f)).getroot()
    hirc=r.find(".//object[@name='HircChunk']").find("list[@name='listLoadedItem']")
    it=None
    for it0 in hirc:
        if it0.get('name')=='CAkAttenuation':
            it=it0
            ai=it.find("object[@name='AttenuationInitialValues']")
            ctu=[int(F(ai,"curveToUse[%d]"%i)) for i in range(24)]
            curves=[]
            for ct in ai.findall(".//object[@name='CAkConversionTable']"):
                pts=[]
                for g in ct.findall(".//object[@name='AkRTPCGraphPoint']"):
                    ip=g.find("field[@name='Interp']")
                    pts.append({"from":float(F(g,"From")),"to":float(F(g,"To")),"interp":int(F(g,"Interp")),"interpfmt":ip.get("valuefmt") or ""})
                curves.append({"scaling":int(F(ct,"eScaling")),"scalingfmt":(ct.find("field[@name='eScaling']").get("valuefmt") or ""),"points":pts})
            out["tables"].append({"bank":f.split('/')[-1],"id":int(F(it,"ulID")),"bIsHeightSpreadEnabled":int(F(ai,"bIsHeightSpreadEnabled")),
                "bIsConeEnabled":int(F(ai,"bIsConeEnabled")),"NumCurves":int(F(ai,"NumCurves")),"curveToUse":ctu,"curves":curves})
json.dump(out,open("results/attenuations.json","w"),indent=1)
print("tables",len(out["tables"]))
for t in out["tables"]:
    print(t["bank"],t["id"],"n",t["NumCurves"],"heightSpread",t["bIsHeightSpreadEnabled"],"cone",t["bIsConeEnabled"],
          "ctu",[(i,v) for i,v in enumerate(t["curveToUse"]) if v>=0])
    for i,c in enumerate(t["curves"]):
        print("   c%d sc=%s pts=%d %s"%(i,c["scalingfmt"],len(c["points"]),[(p["from"],p["to"],p["interp"]) for p in c["points"]][:12]))
