import os,re,json,collections
D="banks_xml"
# top-level object names (those with fewer spaces indentation than children): parse with ET streaming
import xml.etree.ElementTree as ET
res={}
for fn in sorted(os.listdir(D)):
    p=os.path.join(D,fn)
    # find top-level: root/object children names
    txt=open(p,encoding="utf-8",errors="replace").read(2000000)
    # skip header objects; count HIRC benic types by CAk names at any depth but under HircChunk
    res[fn]=None
# use regex counts of key classes per file
keys=["CAkSound","CAkEvent","CAkActionPlay","CAkActionPlayEvent","CAkActionStop","CAkRanSeqCntr","CAkSwitchCntr","CAkActorMixer","CAkMusicSegment","CAkMusicTrack","CAkMusicPlaylistContainer","CAkMusicSwitchContainer","CAkMusicRanSeqPlaylistItem","CAkStinger","CAkBus","CAkFxShareSet","CAkFxCustom","CAkAuxBus","CAkAttenuation","CAkConversionTable","CAkAudioDevice","CAkMusicState","CAkMusicStateGroup","CAkMusicTransition","AkMusicTransitionRule","AkMusicMarkerWwise","CAkDialogueEvent","CAkFeedbackBus","CAkLayerContainer","CAkPositioning","RTPC","InitialRTPC","CAkActionSetState","CAkActionSetGameParameter","CAkActionSetSwitch","CAkActionTrigger","CAkActionSeek","CAkActionSetFX","CAkActionResetBusVolume","CAkActionBreak","CAkActionSetActive"]
rows={}
for fn in sorted(os.listdir(D)):
    txt=open(os.path.join(D,fn),encoding="utf-8",errors="replace").read()
    c={k:len(re.findall(r'<object name="%s"'%k,txt)) for k in keys}
    rows[fn]=c
json.dump(rows,open("results/bank-classification.json","w"),indent=1)
hdr=["CAkSound","CAkEvent","CAkRanSeqCntr","CAkSwitchCntr","CAkMusicSegment","CAkMusicTrack","CAkMusicPlaylistContainer","CAkStinger","CAkBus","CAkFxShareSet","CAkAuxBus","CAkAttenuation","CAkConversionTable","CAkAudioDevice","AkMusicTransitionRule","CAkDialogueEvent"]
print("file\t"+"\t".join(h.replace("CAk","") for h in hdr))
for fn,c in rows.items():
    print(fn.replace(".xml","")+"\t"+"\t".join(str(c.get(h,0)) for h in hdr))
