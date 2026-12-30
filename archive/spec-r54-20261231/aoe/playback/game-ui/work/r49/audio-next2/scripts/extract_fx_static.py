#!/usr/bin/env python3
"""R49-audio-next2: static extraction of init-bank FX share sets, bus->FX wiring and RTPC curves.
Read-only on the r46 init bank XML / bnk. Writes results/init-fx-static.json.
"""
import re, json, struct, sys, os
ROOT='/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r46/bgm-mix/banks/x_50c63a23'
XML=os.path.join(ROOT,'banks.xml')
BNK=os.path.join(ROOT,'50c63a23.bnk')
s=open(XML,encoding='utf-8',errors='replace').read()
raw=open(BNK,'rb').read()

# ---- 1. FX share sets, with raw pParamBlock bytes pulled from the bnk at the XML-reported offset
def blocks(s):
    out=[]
    for m in re.finditer(r'<object name="CAkFx(?:ShareSet|Custom)" index="\d+">', s):
        nxt=re.search(r'\n\t\t\t<object name="CAk', s[m.end():])
        out.append(s[m.start(): (m.end()+nxt.start()) if nxt else len(s)])
    return out
fx={}
for blk in blocks(s):
    uid=re.search(r'name="ulID" value="(\d+)"', blk).group(1)
    fxm=re.search(r'name="fxID" value="(\d+)" valuefmt="0x[0-9A-F]+ \[([^\]]+)\]"', blk)
    fxid=int(fxm.group(1)); fxname=fxm.group(2).strip()
    size=int(re.search(r'name="uSize" value="(\d+)"', blk).group(1))
    off=re.search(r'name="pParamBlock" value="(\d+)" valuefmt="[^"]*"[^>]*offset="(\d+)"', blk)
    # wwiser emits gap with no offset attr sometimes; derive offset from the uSize field's offset + 4
    so=re.search(r'<field offset="(\d+)" type="u32" name="uSize" value="%d"'%size, blk)
    poff=int(off.group(2)) if off else (int(so.group(1))+4 if so else None)
    pblock=raw[poff:poff+size].hex() if poff is not None else None
    fields=[]
    for fm in re.finditer(r'<field offset="(\d+)" type="(f32|u8|u16|u32|tid|var|sid)" name="([^"]+)" value="([^"]*)"(?: valuefmt="[^"]*")?/>', blk):
        if fm.group(3) in ('eHircType','dwSectionSize','ulID','fxID','uSize'): continue
        fields.append({'off':int(fm.group(1)),'type':fm.group(2),'name':fm.group(3),'value':fm.group(4)})
    # plugin RTPC + propertyValues
    rtpc=[]
    rtail=blk[blk.find('name="InitialRTPC"'):] if 'name="InitialRTPC"' in blk else ''
    for rm in re.finditer(r'<object name="RTPC" index="(\d+)">(.*?)</object>\s*</list>', rtail, re.S):
        rb=rm.group(2)
        rtpc.append({'rtpc': re.search(r'name="RTPCID" value="(\d+)"',rb).group(1),
                     'param': re.search(r'name="ParamID" value="(\d+)"',rb).group(1),
                     'accum': re.search(r'name="rtpcAccum" value="(\d+)"',rb).group(1),
                     'scaling': re.search(r'name="eScaling" value="(\d+)"',rb).group(1),
                     'points': [[float(g.group(1)),float(g.group(2)),int(g.group(3))] for g in re.finditer(r'name="From" value="([-\d.eE+]+)"/>\s*<field[^>]*name="To" value="([-\d.eE+]+)"/>\s*<field[^>]*name="Interp" value="(\d+)"',rb)]})
    props=[]
    for pm in re.finditer(r'<object name="PluginPropertyValue" index="\d+">(.*?)</object>', rtail, re.S):
        pb=pm.group(1)
        props.append({'propertyId': re.search(r'name="propertyId" value="(\d+)"',pb).group(1),
                      'rtpcAccum': re.search(r'name="rtpcAccum" value="(\d+)"',pb).group(1),
                      'fValue': float(re.search(r'name="fValue" value="([-\d.eE+]+)"',pb).group(1))})
    fx[uid]={'shareId':uid,'fxId':fxid,'fxName':fxname,'paramBlockSize':size,'paramBlockOffset':poff,
             'paramBlockHex':pblock,'fields':fields,'rtpc':rtpc,'propertyValues':props}

# ---- 2. Bus -> fxID list
fxid_to_share={v['fxId']:k for k,v in fx.items()}
buses={}
for m in re.finditer(r'<object name="CAkBus" index="\d+">', s):
    nxt=re.search(r'\n\t\t\t<object name="CAk', s[m.end():])
    blk=s[m.start(): (m.end()+nxt.start()) if nxt else len(s)]
    um=re.search(r'name="ulID" value="(\d+)"', blk)
    if not um: continue
    uid=um.group(1)
    fids=[int(x) for x in re.findall(r'name="fxID" value="(\d+)"', blk)]
    # bus-level fx entries: fxID then bShareSet etc. keep order
    buses[uid]={'fxShareIds':[fxid_to_share.get(f) for f in fids], 'fxIds':fids,
                'dirty': 'bBypass' in blk}

# ---- 3. all RTPCs in init bank: initial values + bus curves keyed by rtpc
rtpc_globals={}
for m in re.finditer(r'<object name="RTPC" index="\d+">', s):
    # only global RTPC manager ones? collect any with RTPCID + rtpcType
    seg=s[m.start():m.start()+1200]
    g=re.search(r'name="RTPCID" value="(\d+)"',seg)
    ty=re.search(r'name="rtpcType" value="(\d+)"',seg)
    if g: rtpc_globals.setdefault(g.group(1),set()).add(ty.group(1) if ty else '?')
bus_curve_index=[]
for m in re.finditer(r'<object name="CAkBus" index="\d+">', s):
    nxt=re.search(r'\n\t\t\t<object name="CAk', s[m.end():])
    blk=s[m.start(): (m.end()+nxt.start()) if nxt else len(s)]
    uid=re.search(r'name="ulID" value="(\d+)"', blk).group(1)
    # RTPC objects inside bus (not fx)
    for rm in re.finditer(r'<object name="RTPC" index="(\d+)">(.*?)</object>\s*</list>', blk, re.S):
        rb=rm.group(2)
        g=re.search(r'name="RTPCID" value="(\d+)"',rb)
        if not g: continue
        bus_curve_index.append({'bus':uid,'rtpc':g.group(1),'param':re.search(r'name="ParamID" value="(\d+)"',rb).group(1) if re.search(r'name="ParamID" value="(\d+)"',rb) else None,
                                'points':[[float(x.group(1)),float(x.group(2)),int(x.group(3))] for x in re.finditer(r'name="From" value="([-\d.eE+]+)"/>\s*<field[^>]*name="To" value="([-\d.eE+]+)"/>\s*<field[^>]*name="Interp" value="(\d+)"',rb)]})
# RTPC manager (global RTPCInitialValues)
rinit=[]
for g in re.finditer(r'<object name="RTPCInitialValues".*?</object>', s, re.S):
    pass
# try locate global RTPC list by field name uNumRTPC
mi=s.find('uNumRTPC')
print('uNumRTPC at', mi)

out={'schema':'r49-audio-next2/init-fx-static-1','source':os.path.join(ROOT,'banks.xml'),
     'fxShareSets':fx,'busFx':{k:{'fxShareIds':v['fxShareIds'],'fxIds':v['fxIds']} for k,v in buses.items() if v['fxIds']},
     'busCurvesByRtpc':bus_curve_index}
json.dump(out, open('results/init-fx-static.json','w'), indent=1)
print('fx sharesets:', len(fx))
for k,v in fx.items():
    print(' ',k, v['fxName'], v['fxId'], 'size',v['paramBlockSize'],'off',v['paramBlockOffset'],'fields',len(v['fields']),'rtpc',[(r['rtpc'],r['param']) for r in v['rtpc']])
print('buses with fx:', len(out['busFx']))
for b,v in out['busFx'].items(): print('  bus',b,v['fxIds'],v['fxShareIds'])
print('bus curves:', len(bus_curve_index), 'distinct rtpc', len(set(c['rtpc'] for c in bus_curve_index)))
