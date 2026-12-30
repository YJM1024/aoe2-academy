#!/usr/bin/env python3
"""Add bus, output-bus, aux-send, loop, action-fade, media-index and attenuation facts to hirc-full-graph.json."""
import os, glob, json, collections
import xml.etree.ElementTree as ET
BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', '..', '..'))
XMLDIR = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'banks_xml')
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'evidence'))
g = json.load(open(os.path.join(OUT, 'hirc-full-graph.json')))

def F(o,name):
    for x in o.iter('field'):
        if x.get('name')==name: return x.get('value')
    return None
def vals(o,name):
    return [x.get('value') for x in o.iter('field') if x.get('name')==name]

media = {}      # bank -> {id: {size, off}}
buses = {}      # id -> {...}
aux = {}
# per-object extra capture
extras = collections.defaultdict(dict)
for fn in sorted(glob.glob(os.path.join(XMLDIR,'*.xml'))):
    root = ET.parse(fn).getroot()
    bid = os.path.basename(fn)[:-4]
    hc = root.find(".//object[@name='HircChunk']")
    if hc is None: continue
    for o in hc.iter('object'):
        nm = o.get('name','')
        if not nm.startswith('CAk'): continue
        uid = F(o,'ulID')
        if uid is None: continue
        if nm=='CAkSound':
            e = extras[uid]
            e['bank']=bid
            e['playlistFlag']=F(o,'ePlaylistFlag')
            e['srcBits2']=F(o,'uSourceBits')
            nbp = o.find(".//object[@name='NodeBaseParams']")
            if nbp is not None:
                e['nbpBits']=vals(nbp,'byBitVector')
                e['nbpFadeOut']=F(nbp,'eFadeCurve')
                e['auxIDs']=[F(x,'ulAudioNodeID') for x in nbp.iter('field') if x.get('name')=='ulAudioNodeID']
                # aux send arrays
                auxs=[]
                for a in nbp.iter('object'):
                    if a.get('name','')=='CAkAuxBusIDList' or a.get('name','')=='AuxBusIDList':
                        auxs=[v for v in vals(a,'ulAuxBusID')]
                e['auxBusIDs']=auxs
                e['outputBus']=F(nbp,'OutputBusHash') or F(nbp,'ulBusID')
            adv = o.find(".//object[@name='AdvSettingsParams']")
            if adv is not None:
                e['advBits']=F(adv,'byBitVector')
                e['virtualQueue']=F(adv,'eVirtualQueueBehavior'); e['belowThreshold']=F(adv,'eBelowThresholdBehavior')
                e['maxInstances']=F(adv,'u16MaxNumInstance')
            e['posBits']=F(o.find(".//object[@name='PositioningParams']"),'uBitsPositioning') if o.find(".//object[@name='PositioningParams']") is not None else None
            if o.find(".//object[@name='PositioningParams']") is not None:
                e['bits3d']=F(o.find(".//object[@name='PositioningParams']"),'uBits3d')
            e['ranged']=vals(o,'pValue')[:8] if False else None
            # RTPC count and curve list names
            rt=o.find(".//object[@name='InitialRTPC']")
            if rt is not None:
                e['rtpcProps']=[F(x,'rtpcID') for x in rt.iter('object')]
        elif nm=='CAkBus':
            buses[uid]={'bank':bid,'props':{},'bits':F(o,'byBitVector'),'out':F(o,'OutputBusHash'),
                        'parents':vals(o,'OverrideBusId')}
            for x in o.iter('object'):
                if x.get('name','').startswith('AkPropBundle'):
                    for it in x.findall('./list/object'):
                        buses[uid]['props'][F(it,'pID')]=F(it,'pValue')
        elif nm=='CAkRanSeqCntr':
            e=extras[uid]; e['bank']=bid
            e['modeBits']=F(o,'byBitVector')
            e['rtpc']=[F(x,'rtpcID') for x in o.iter('object') if x.get('name','')=='AkRtpcID'] if False else None
        elif nm=='CAkSwitchCntr':
            e=extras[uid]; e['bank']=bid
    # media index (DIDX handled by wwiser as MediaIndex?)
    mi = root.find(".//object[@name='MediaIndex']")
    if mi is not None:
        md={}
        for it in mi.iter('object'):
            if it.get('name','')=='MediaHeader' or it.tag=='object':
                did=F(it,'id'); sz=F(it,'uSize')
                if did is not None: md[did]={'size':sz,'offset':F(it,'uOffset')}
        media[bid]=md
print('buses', busses if False else len(buses), 'media banks', len(media), sum(len(v) for v in media.values()), 'extra', len(extras))
json.dump({'media':media,'buses':buses,'extras':extras}, open(os.path.join(OUT,'hirc-enrich-raw.json'),'w'))
