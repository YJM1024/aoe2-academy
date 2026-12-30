"""Extract complete music object tree from wwiser XML of all banks (read-only)."""
import xml.etree.ElementTree as ET, json, os
BASE="/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/audio-mix"
OUT=os.path.join(BASE,"sub/music/results")

def F(o):
    return {x.get('name'):x.get('value') for x in o.findall('field')}
def child(o,name):
    for c in o:
        if c.tag=='object' and c.get('name')==name: return c
    return None

def load_index():
    idx={}
    for f in sorted(os.listdir(os.path.join(BASE,'banks_xml'))):
        if not f.endswith('.xml'): continue
        bn=f[:-4]
        root=ET.parse(os.path.join(BASE,'banks_xml',f)).getroot()
        hc=root.find(".//object[@name='HircChunk']")
        if hc is None: continue
        for o in hc.iter('object'):
            nm=o.get('name','')
            if not nm.startswith('CAk'): continue
            flds=F(o)
            uid=flds.get('ulID')
            if uid:
                idx.setdefault(uid,[]).append((bn,o))
    return idx

IDX=load_index()

def parse_rules(o):
    """Find AkMusicTransitionRule list anywhere under o."""
    out=[]
    for r in o.iter('object'):
        if r.get('name')=='AkMusicTransitionRule':
            d={}
            # direct children fields
            sr=r.find('object[@name="AkMusicTransSrcRule"]')
            dr=r.find('object[@name="AkMusicTransDstRule"]')
            f=[x for x in r if x.tag=='field']
            # gather srcIDs/dstIDs lists
            src=[];dst=[]
            cur=None
            for x in r:
                if x.tag=='field':
                    n=x.get('name')
                    if n=='uNumSrc': cur='src'
                    elif n=='uNumDst': cur='dst'
                elif x.tag=='object' and x.get('name')=='AkMusicTransSrcRule':
                    d['src']=F(x); cur=None
                elif x.tag=='object' and x.get('name')=='AkMusicTransDstRule':
                    d['dst']=F(x); cur=None
            # trans ids appear as fields before/among; re-parse sequentially
            src=[];dst=[];mode=None;last=None
            for x in r:
                if x.tag=='field':
                    n=x.get('name')
                    if n=='uNumSrc': mode='src'; continue
                    if n=='uNumDst': mode='dst'; continue
                    if n in ('srcID','dstID'):
                        if mode=='src': src.append(x.get('value'))
                        else: dst.append(x.get('value'))
            d['srcIDs']=src; d['dstIDs']=dst
            out.append(d)
    return out

def parse_node_params(mn):
    """MusicNodeParams -> relevant fields."""
    d={}
    f=F(mn)
    d['uFlags']=f.get('uFlags')
    ch=mn.find('object[@name="Children"]')
    d['children']=[x.get('value') for x in ch.findall('field') if x.get('name')=='ulChildID'] if ch is not None else []
    nb=mn.find('object[@name="NodeBaseParams"]')
    if nb is not None:
        nf=F(nb)
        d['OverrideBusId']=nf.get('OverrideBusId')
        d['DirectParentID']=nf.get('DirectParentID')
        d['byBitVector']=nf.get('byBitVector')
        ip=nb.find('object[@name="NodeInitialParams"]')
        if ip is not None:
            for pb in ip.findall('object'):
                if pb.get('name','').startswith('AkPropBundle'):
                    props=[]
                    for p in pb.iter('object'):
                        if p.get('name')=='AkPropBundle':
                            pf=F(p)
                            props.append((pf.get('pID'),pf.get('pValue')))
                    d['props_'+('ranged' if 'RANGED' in pb.get('name','') else 'val')]=props
        # positioning
        pp=nb.find('object[@name="PositioningParams"]')
        if pp is not None: d['positioning']=F(pp)
        # initial rtpc
        ir=nb.find('object[@name="InitialRTPC"]')
        if ir is not None:
            d['rtpc_count']=F(ir).get('uNumCurves')
        # state chunk
        sc=nb.find('object[@name="StateChunk"]')
        if sc is not None: d['statechunk']=F(sc)
    mi=mn.find('object[@name="AkMeterInfo"]')
    if mi is not None: d['meter']=F(mi)
    d['bMeterInfoFlag']=f.get('bMeterInfoFlag')
    st=mn.find('list[@name="pStingers"]')
    d['stingers']=[]
    if st is not None:
        for s in st.findall('object'):
            d['stingers'].append(F(s))
    return d

def parse_playlist_item(n):
    f=F(n)
    d={'SegmentID':f.get('SegmentID'),'playlistItemID':f.get('playlistItemID'),'NumChildren':f.get('NumChildren'),
       'eRSType':f.get('eRSType'),'Loop':f.get('Loop'),'LoopMin':f.get('LoopMin'),'LoopMax':f.get('LoopMax'),
       'Weight':f.get('Weight'),'AvoidRepeatCount':f.get('wAvoidRepeatCount'),
       'bIsUsingWeight':f.get('bIsUsingWeight'),'bIsShuffle':f.get('bIsShuffle')}
    kids=[]
    for l in n.findall('list'):
        if l.get('name')=='pPlayList':
            for k in l.findall('object'):
                if k.get('name')=='AkMusicRanSeqPlaylistItem':
                    kids.append(parse_playlist_item(k))
    d['children']=kids
    return d

def obj_info(o):
    nm=o.get('name'); f=F(o)
    res={'name':nm,'id':f.get('ulID')}
    if nm=='CAkMusicSwitchCntr':
        iv=o.find('object[@name="MusicSwitchCntrInitialValues"]')
        fv=F(iv)
        res['initial']=fv
        args=[]
        for a in iv.iter('object'):
            if a.get('name')=='AkGameSync': args.append(F(a))
        res['arguments']=args
        # decision tree flat
        nodes=[]
        for dt in iv.iter('object'):
            if dt.get('name')=='AkDecisionTree':
                def rec(lst,depth):
                    for n in lst.findall('object'):
                        nf=F(n)
                        nodes.append({'depth':depth,**nf})
                        for l in n.findall('list'):
                            rec(l,depth+1)
                for l in dt.findall('list'): rec(l,0)
        res['decision_tree']=nodes
        tn=iv.find('object[@name="MusicTransNodeParams"]')
        if tn is not None:
            nf=F(tn)
            res['numRules']=nf.get('numRules')
            res['rules']=parse_rules(tn)
            mn=tn.find('object[@name="MusicNodeParams"]')
            res['node']=parse_node_params(mn)
        # playlist items maybe directly present? no
    elif nm=='CAkMusicRanSeqCntr':
        iv=o.find('object[@name="MusicRanSeqCntrInitialValues"]')
        if iv is not None:
            res['initial']=F(iv)
            tn=iv.find('object[@name="MusicTransNodeParams"]')
            if tn is not None:
                res['rules']=parse_rules(tn)
                mn=tn.find('object[@name="MusicNodeParams"]')
                res['node']=parse_node_params(mn)
            pl=iv.find('list[@name="pPlayList"]')
            res['playlist']=[parse_playlist_item(k) for k in pl.findall('object')] if pl is not None else []
    elif nm=='CAkMusicSegment':
        iv=o.find('object[@name="MusicSegmentInitialValues"]')
        if iv is not None:
            res['duration']=F(iv).get('fDuration')
            mn=iv.find('object[@name="MusicNodeParams"]')
            res['node']=parse_node_params(mn)
            mk=iv.find('list[@name="pArrayMarkers"]')
            res['markers']=[]
            if mk is not None:
                for k in mk.findall('object'):
                    res['markers'].append(F(k))
            res['numMarkers']=F(iv).get('ulNumMarkers')
    elif nm=='CAkMusicTrack':
        iv=o.find('object[@name="MusicTrackInitialValues"]')
        if iv is not None:
            res['initial']={k:v for k,v in F(iv).items()}
            srcs=[]
            pl=iv.find('list[@name="pSource"]')
            if pl is not None:
                for s in pl.findall('object'):
                    d=F(s)
                    mi=s.find('object[@name="AkMediaInformation"]')
                    d['media']=F(mi) if mi is not None else None
                    srcs.append(d)
            res['sources']=srcs
            items=[]
            for it in iv.iter('object'):
                if it.get('name')=='AkTrackSrcInfo': items.append(F(it))
            res['items']=items
            nbp=iv.find('object[@name="NodeBaseParams"]')
            if nbp is not None:
                nf=F(nbp)
                res['node']={'OverrideBusId':nf.get('OverrideBusId'),'DirectParentID':nf.get('DirectParentID'),'byBitVector':nf.get('byBitVector')}
                ip=nbp.find('object[@name="NodeInitialParams"]')
                if ip is not None:
                    props=[]
                    for p in ip.iter('object'):
                        if p.get('name')=='AkPropBundle':
                            pf=F(p); props.append((pf.get('pID'),pf.get('pValue')))
                    res['node']['props']=props
                pp=nbp.find('object[@name="PositioningParams"]')
                if pp is not None: res['node']['positioning']=F(pp)
    elif nm=='CAkStinger':
        res.update(F(o))
    elif nm=='CAkDialogueEvent':
        iv=o.find('object[@name="DialogueEventInitialValues"]')
        if iv is not None:
            res['initial']=F(iv)
            args=[]
            for a in iv.iter('object'):
                if a.get('name')=='AkGameSync': args.append(F(a))
            res['arguments']=args
            nodes=[]
            for dt in iv.iter('object'):
                if dt.get('name')=='AkDecisionTree':
                    def rec(lst,depth):
                        for n in lst.findall('object'):
                            nf=F(n); nodes.append({'depth':depth,**nf})
                            for l in n.findall('list'): rec(l,depth+1)
                    for l in dt.findall('list'): rec(l,0)
            res['decision_tree']=nodes
    elif nm=='CAkSwitchCntr':
        iv=o.find('object[@name="SwitchCntrInitialValues"]')
        if iv is not None:
            res['initial']=F(iv)
            nb=iv.find('object[@name="NodeBaseParams"]')
            if nb is not None:
                nf=F(nb)
                res['node']={'OverrideBusId':nf.get('OverrideBusId'),'DirectParentID':nf.get('DirectParentID')}
                ip=nb.find('object[@name="NodeInitialParams"]')
                props=[]
                for p in ip.iter('object') if ip is not None else []:
                    if p.get('name')=='AkPropBundle':
                        pf=F(p); props.append((pf.get('pID'),pf.get('pValue')))
                res['node']['props']=props
            ch=iv.find('object[@name="Children"]')
            res['node']['children']=[x.get('value') for x in ch.findall('field') if x.get('name')=='ulChildID'] if ch is not None else []
            pk=iv.find('list[@name="SwitchList"]')
            res['switches']=[]
            if pk is not None:
                for k in pk.findall('object'):
                    d=F(k)
                    nl=k.find('object[@name="NodeList"]')
                    d['nodes']=[x.get('value') for x in nl.findall('field') if x.get('name')=='NodeID'] if nl is not None else []
                    res['switches'].append(d)
    return res

def build(bn,o):
    info=obj_info(o)
    # recursively add child objects by id
    return info

if __name__=='__main__':
    banks={}
    for bn in ['Base__61a7d0be','Base__4dd01702','Pompeii__28a8799c']:
        root=ET.parse(os.path.join(BASE,'banks_xml',bn+'.xml')).getroot()
        hc=root.find(".//object[@name='HircChunk']")
        objs=[]
        for o in hc.iter('object'):
            if o.get('name','').startswith('CAk') and o.get('name') in ('CAkMusicSwitchCntr','CAkMusicRanSeqCntr','CAkMusicSegment','CAkMusicTrack','CAkStinger','CAkDialogueEvent','CAkSwitchCntr'):
                objs.append(build(bn,o))
        # media index
        media={}
        for mh in root.iter('object'):
            if mh.get('name')=='MediaHeader':
                ff=F(mh); media[ff.get('id')]=ff
        banks[bn]={'objects':objs,'media_index':media}
    # save split: tree summary (large) to one file per bank
    for bn,d in banks.items():
        json.dump(d,open(os.path.join(OUT,'music-tree-'+bn+'.json'),'w'),indent=1)
    # summary counts
    print({bn:{'objs':len(d['objects']),'media':len(d['media_index'])} for bn,d in banks.items()})
