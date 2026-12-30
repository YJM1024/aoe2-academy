import pickle,sys
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/spec-flow/scripts')
ptrs=pickle.load(open('/tmp/_fixups.pkl','rb'))
def val(w): return None if w>>63 else 0x100000000 + (w & 0xFFFFFFFFF)
for a in sys.argv[1:]:
    va=int(a,0)
    print("== %#x"%va)
    for i in range(0,0x40,8):
        k=va-i*8
        w=ptrs.get(k)
        print(" %#x idx=%d %s"%(k,-i, hex(val(w)) if w is not None and val(w) else ('bind' if w and w>>63 else 'raw=%s'%hex(w) if w is not None else 'missing')))
