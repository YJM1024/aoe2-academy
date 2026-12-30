#!/usr/bin/env python3
"""R52 sfx: build full event→action→target graph from wwiser XML + per-object attribute facts."""
import os, sys, json, glob, collections
import xml.etree.ElementTree as ET

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
XMLDIR = os.path.join(BASE, 'banks_xml')
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'evidence'))

def fields(o):
    return {f.get('name'): f.get('value') for f in o.findall('field')}

def first_field(o, name, deep=True):
    f = o.find("field[@name='%s']" % name)
    if f is not None: return f.get('value')
    if deep:
        for x in o.iter('field'):
            if x.get('name') == name:
                return x.get('value')
    return None

def sub(o, name):
    return o.find("object[@name='%s']" % name)

def dsub(o, name):
    return o.find(".//object[@name='%s']" % name)

def propbundle(node):
    """read AkPropBundle<AkPropValue,unsigned char> list of (pID,pValue)"""
    out = {}
    if node is None: return out
    lst = node.find('list')
    if lst is None: return out
    for it in lst.findall('object'):
        f = {x.get('name'): x.get('value') for x in it.findall('field')}
        pid = f.get('pID'); v = f.get('pValue')
        out[str(pid)] = v
    return out

PROP_NAMES = {'0':'Volume','1':'Pitch','2':'LPF','3':'HPF','5':'MakeUpGain','6':'Priority','8':'UserAuxSendVolume0',
              '36':'InitialDelay','43':'Positioning_CenterPercent','57':'PriorityDistanceOffset',
              '58':'DelayTime','59':'TransitionTime','60':'Probability','74':'Loop','75':'AttenuationID'}

def parse_bank(fn):
    root = ET.parse(fn).getroot()
    hc = root.find(".//object[@name='HircChunk']")
    bid = os.path.basename(fn)[:-4]
    objs = {}
    order = []
    for o in hc.iter('object'):
        nm = o.get('name','')
        if not nm.startswith('CAk'): continue
        uid = first_field(o, 'ulID')
        if uid is None: continue
        objs[uid] = (nm, o)
        order.append(uid)
    return bid, objs, order

def extract_sound(o):
    d = {}
    src = o.find(".//object[@name='AkBankSourceData']")
    if src is not None:
        f = fields(src)
        d['pluginID'] = f.get('ulPluginID')
        d['streamType'] = f.get('StreamType')
        mi = src.find("object[@name='AkMediaInformation']")
        if mi is not None:
            mf = fields(mi)
            d['sourceID'] = mf.get('sourceID'); d['cacheID'] = mf.get('cacheID')
            d['inMemorySize'] = mf.get('uInMemoryMediaSize'); d['sourceBits'] = mf.get('uSourceBits')
    nbp = o.find(".//object[@name='NodeBaseParams']")
    if nbp is not None:
        d['directParent'] = first_field(nbp, 'DirectParentID')
        d['overrideBus'] = first_field(nbp, 'OverrideBusId')
        d['overrideParentFX'] = first_field(nbp, 'bIsOverrideParentFX')
        nf = nbp.find("object[@name='NodeInitialFxParams']")
        if nf is not None: d['numFx'] = first_field(nf, 'uNumFx')
        nil = nbp.find("object[@name='NodeInitialParams']")
        if nil is not None:
            b = nil.find("object[@name='AkPropBundle<AkPropValue,unsigned char>']")
            d['props'] = propbundle(b)
            r = nil.find("object[@name='AkPropBundle<RANGED_MODIFIERS<AkPropValue>>']")
            d['rangedProps'] = propbundle(r) if r is not None else {}
        pos = nbp.find("object[@name='PositioningParams']")
        if pos is not None:
            d['posBits'] = first_field(pos, 'uBitsPositioning')
            d['bits3d'] = first_field(pos, 'uBits3d')
        adv = nbp.find("object[@name='AdvSettingsParams']")
        if adv is not None:
            ff = fields(adv)
            d['maxInstances'] = ff.get('u16MaxNumInstance')
            d['virtualQueue'] = ff.get('eVirtualQueueBehavior')
            d['belowThreshold'] = ff.get('eBelowThresholdBehavior')
            d['advBits'] = ff.get('byBitVector')
        # first byBitVector is on nbp itself (duplicate name) -> gather via iter fields named byBitVector
        bits = nbp.findall("field[@name='byBitVector']")
        d['nbpBits'] = [b.get('value') for b in bits]
        rt = nbp.find("object[@name='InitialRTPC']")
        d['numRTPC'] = first_field(rt, 'uNumCurves') if rt is not None else None
        sc = nbp.find("object[@name='StateChunk']")
        if sc is not None:
            d['numStates'] = first_field(sc, 'ulNumStateProps')
        # children
    # RTPC curves details
    rt = o.find(".//object[@name='InitialRTPC']")
    curves = []
    if rt is not None:
        for it in rt.findall('./list/object'):
            cf = fields(it)
            curves.append(cf)
    if curves: d['rtpc'] = curves
    return d

def extract_ranseq(o):
    iv = o.find("object[@name='RanSeqCntrInitialValues']")
    d = {}
    for n in ('sLoopCount','sLoopModMin','sLoopModMax','fTransitionTime','fTransitionTimeModMin','fTransitionTimeModMax',
              'wAvoidRepeatCount','eTransitionMode','eRandomMode','eMode','byBitVector'):
        d[n] = first_field(iv if iv is not None else o, n, deep=False)
    ch = dsub(o, 'Children')
    if ch is not None:
        d['children'] = [x.get('value') for x in ch.findall("field[@name='ulChildID']")]
    pl = dsub(o, 'CAkPlayList')
    items = []
    if pl is not None:
        for it in pl.findall('./list/object'):
            f = fields(it); items.append([f.get('ulPlayID'), f.get('weight')])
    d['playlist'] = items
    # node params
    nbp = o.find(".//object[@name='NodeBaseParams']")
    if nbp is not None:
        d['directParent'] = first_field(nbp,'DirectParentID'); d['overrideBus'] = first_field(nbp,'OverrideBusId')
        nil = nbp.find("object[@name='NodeInitialParams']")
        if nil is not None:
            d['props'] = propbundle(nil.find("object[@name='AkPropBundle<AkPropValue,unsigned char>']"))
        adv = nbp.find("object[@name='AdvSettingsParams']")
        if adv is not None: d['maxInstances'] = first_field(adv,'u16MaxNumInstance')
    return d

def extract_switch(o):
    iv = o.find("object[@name='SwitchCntrInitialValues']")
    d = {}
    for n in ('eGroupType','ulGroupID','ulDefaultSwitch','bIsContinuousValidation'):
        d[n] = first_field(iv if iv is not None else o, n, deep=False)
    ch = dsub(o, 'Children')
    if ch is not None:
        d['children'] = [x.get('value') for x in ch.findall("field[@name='ulChildID']")]
    sl = o.find(".//list[@name='SwitchList']")
    groups = []
    if sl is not None:
        for pkg in sl.findall('object'):
            pf = fields(pkg)
            nl = pkg.find("object[@name='NodeList']")
            ids = [x.get('value') for x in nl.findall("field[@name='NodeID']")] if nl is not None else []
            groups.append({'switchID': pf.get('ulSwitchID'), 'items': ids})
    d['switchGroups'] = groups
    rp = o.find(".//list[@name='rParams']")
    params = []
    if rp is not None:
        for it in rp.findall('object'):
            f = fields(it)
            params.append([f.get('ulNodeID'), f.get('byBitVector'), f.get('FadeOutTime'), f.get('FadeInTime')])
    d['switchParams'] = params
    nbp = o.find(".//object[@name='NodeBaseParams']")
    if nbp is not None:
        d['directParent'] = first_field(nbp,'DirectParentID'); d['overrideBus'] = first_field(nbp,'OverrideBusId')
        adv = nbp.find("object[@name='AdvSettingsParams']")
        if adv is not None: d['maxInstances'] = first_field(adv,'u16MaxNumInstance')
    return d

def extract_actor(o):
    d = {}
    ch = dsub(o, 'Children')
    if ch is not None:
        d['children'] = [x.get('value') for x in ch.findall("field[@name='ulChildID']")]
    nbp = o.find(".//object[@name='NodeBaseParams']")
    if nbp is not None:
        d['directParent'] = first_field(nbp,'DirectParentID'); d['overrideBus'] = first_field(nbp,'OverrideBusId')
        pos = nbp.find("object[@name='PositioningParams']")
        if pos is not None:
            d['posBits'] = first_field(pos,'uBitsPositioning'); d['bits3d'] = first_field(pos,'uBits3d')
        nil = nbp.find("object[@name='NodeInitialParams']")
        if nil is not None:
            d['props'] = propbundle(nil.find("object[@name='AkPropBundle<AkPropValue,unsigned char>']"))
    return d

def extract_layer(o):
    d = {}
    ch = dsub(o, 'Children')
    if ch is not None:
        d['children'] = [x.get('value') for x in ch.findall("field[@name='ulChildID']")]
    # layer-specific fields
    for f in o.iter('field'):
        n = f.get('name')
        if n in ('ulNumLayers','ulNumAssoc','bIsContinuousValidation'):
            d[n] = f.get('value')
    return d

def extract_event(o):
    iv = o.find("object[@name='EventInitialValues']")
    d = {}
    for n in ('instanceLimit','cooldownTime','ulActionListSize','gap20_0'):
        d[n] = first_field(iv if iv is not None else o, n)
    acts = []
    for lst in o.iter('list'):
        if lst.get('name') == 'actions':
            for a in lst.findall('object'):
                acts.append(first_field(a, 'ulActionID'))
    d['actions'] = acts
    return d

def extract_action(o, nm):
    d = {}
    for n in ('ulActionType','idExt','idExt_4'):
        d[n] = first_field(o, n)
    for n in ('bIsBus','eFadeCurve'):
        v = None
        for f in o.iter('field'):
            if f.get('name') == n: v = f.get('value'); break
        d[n] = v
    # fade time etc
    for f in o.iter('field'):
        n = f.get('name')
        if n in ('fadeTime','bankID','bankType') or 'Fade' in (n or '') or n and n.startswith('eFade'):
            d.setdefault('extra', {})[n] = f.get('value')
    # property bundle on action (AkPropBundle<AkPropValue,unsigned char> under ActionInitialValues)
    aiv = o.find("object[@name='ActionInitialValues']")
    if aiv is not None:
        for ch in aiv:
            if ch.tag == 'object' and ch.get('name', '').startswith('AkPropBundle<AkPropValue'):
                d['props'] = propbundle(ch)
    return d

def main():
    events = collections.defaultdict(list)
    actions = {}
    sounds = {}
    rans = {}
    swi = {}
    actors = {}
    layers = {}
    events_by_bank = collections.defaultdict(list)
    counts = collections.Counter()
    for fn in sorted(glob.glob(os.path.join(XMLDIR, '*.xml'))):
        bid, objs, order = parse_bank(fn)
        for uid in order:
            nm, o = objs[uid]
            if nm == 'CAkEvent':
                events[uid].append(dict(bank=bid, **extract_event(o)))
                events_by_bank[bid].append(uid)
                counts['events'] += 1
            elif nm.startswith('CAkAction'):
                actions[uid] = dict(bank=bid, type=nm, **extract_action(o, nm))
                counts['actions'] += 1
            elif nm == 'CAkSound':
                sounds[uid] = dict(bank=bid, **extract_sound(o))
                counts['sounds'] += 1
            elif nm == 'CAkRanSeqCntr':
                rans[uid] = dict(bank=bid, **extract_ranseq(o))
                counts['ranseq'] += 1
            elif nm == 'CAkSwitchCntr':
                swi[uid] = dict(bank=bid, **extract_switch(o))
                counts['switch'] += 1
            elif nm == 'CAkActorMixer':
                actors[uid] = dict(bank=bid, **extract_actor(o))
                counts['actormixer'] += 1
            elif nm == 'CAkLayerCntr':
                layers[uid] = dict(bank=bid, **extract_layer(o))
                counts['layer'] += 1
    print(counts, 'events', len(events), 'actions', len(actions), 'sounds', len(sounds),
          'ranseq', len(rans), 'switch', len(swi), 'actors', len(actors), 'layers', len(layers))
    os.makedirs(OUT, exist_ok=True)
    json.dump({'events': events, 'actions': actions, 'sounds': sounds, 'rans': rans,
               'switch': swi, 'actors': actors, 'layers': layers},
              open(os.path.join(OUT, 'hirc-full-graph.json'), 'w'), ensure_ascii=False)
    print('written', os.path.join(OUT, 'hirc-full-graph.json'))

if __name__ == '__main__':
    main()
