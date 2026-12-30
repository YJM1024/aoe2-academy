"""Compact state-by-state summary of music from extracted trees."""
import json, sys, os
R=os.path.join(os.path.dirname(__file__),'..','results')
def load(bn):
    d=json.load(open(os.path.join(R,f'music-tree-{bn}.json')))
    return d,{o['id']:o for o in d['objects']}
STATE={221232726:'lose',290285391:'lobby',979765101:'win',1048449605:'map',1258712283:'history',1668749452:'no',2201105581:'credits',2245897240:'0x85ddac18',4212191649:'frontend'}

def walk_ranseq(o, objs, depth=0, out=None):
    """Print playlist structure of a CAkMusicRanSeqCntr."""
    if out is None: out=[]
    pl=o.get('playlist') or []
    if not pl:
        out.append('  '*depth+f"RanSeq {o['id']} (empty playlist)"); return out
    def rec(item, d, isroot=False):
        t=item.get('eRSType'); loop=item.get('Loop'); w=item.get('Weight'); n=item.get('NumChildren')
        if isroot:
            out.append('  '*d+f"RanSeq {o['id']} root eRSType={t} Loop={loop} Weight={w} AvoidRepeat={item.get('AvoidRepeatCount')} numChildren={n}")
        else:
            out.append('  '*d+f"item seg={item.get('SegmentID')} eRSType={t} Loop={loop} Weight={w} AvoidRepeat={item.get('AvoidRepeatCount')} usingW={item.get('bIsUsingWeight')} shuffle={item.get('bIsShuffle')} LoopMin={item.get('LoopMin')} LoopMax={item.get('LoopMax')}")
        if item.get('children'):
            for c in item['children']:
                rec(c,d+1)
            return
        seg=objs.get(item.get('SegmentID'))
        if seg and seg['name']=='CAkMusicSegment':
            mark=[(m.get('fPosition') or m.get('Position'),m.get('uPosition') ) for m in seg.get('markers',[])]
            out.append('  '*d+f"  segment {seg['id']} duration={seg.get('duration')} markers={len(mark)} props={seg['node'].get('props_val')} meter={seg['node'].get('meter')} bMeterInfoFlag={seg['node'].get('bMeterInfoFlag')}")
            for ch in seg['node'].get('children',[]):
                tr=objs.get(ch)
                if tr and tr['name']=='CAkMusicTrack':
                    src=tr.get('sources',[])
                    it=tr.get('items',[])
                    sm=','.join(f"{s.get('ulPluginID')}/{(s.get('media') or {}).get('sourceID')}/{s.get('StreamType')}" for s in src)
                    su=','.join(f"{x.get('fSrcDuration')}/{x.get('fPlayAt')}/{x.get('fBeginTrimOffset')}/{x.get('fEndTrimOffset')}" for x in it)
                    out.append('  '*d+f"  track {tr['id']} src=[{sm}] trim=[{su}] init={tr.get('initial')} props={tr.get('node',{}).get('props')}")
                    if tr.get('node',{}).get('stingers'):
                        out.append('  '*d+f"   stingers={tr['node']['stingers']}")
                elif tr:
                    out.append('  '*d+f"  child {ch} is {tr['name']}")
        else:
            seg=objs.get(item.get('SegmentID'))
            out.append('  '*d+f"  (leaf {item.get('SegmentID')} -> {(seg or {}).get('name')})")
    rec(pl[0], 0, True)
    return out

def main(bn):
    d,objs=load(bn)
    out=[]
    for o in d['objects']:
        if o['name']=='CAkMusicSwitchCntr':
            out.append(f"## MusicSwitchCntr {o['id']} args={o['arguments']} init={o['initial']}")
            leaves=[n for n in o['decision_tree'] if n.get('uTestValue') is not None and n.get('uTreeDepth')=='0']
            for n in o['decision_tree']:
                if n.get('uTestValue') in STATE:
                    out.append(f"leaf {STATE[n['uTestValue']]} key={n['uTestValue']} -> {n.get('uTargetID')} node={n.get('uNodeID')}")
            out.append('node='+json.dumps({k:v for k,v in o['node'].items() if k not in ('stingers',)},ensure_ascii=False))
            for r in o['rules']:
                out.append('rule '+json.dumps(r,ensure_ascii=False))
            out.append(f"stingers total {len(o['node'].get('stingers',[]))}")
    for o in d['objects']:
        if o['name']=='CAkMusicRanSeqCntr':
            out+=walk_ranseq(o,objs)+['']
    return '\n'.join(out)

if __name__=='__main__':
    bn=sys.argv[1]
    print(main(bn))
