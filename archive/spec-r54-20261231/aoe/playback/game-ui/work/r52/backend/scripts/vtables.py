import pickle, struct, sys
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/spec-flow/scripts')
ptrs=pickle.load(open('/tmp/_fixups.pkl','rb'))
def val(w):
    if w>>63: return None
    return 0x100000000 + (w & 0xFFFFFFFFF)
# make dict of va->value for all fixup sites
m={}
for k,w in ptrs.items():
    v=val(w)
    if v and 0x100014000 <= v < 0x103dc4000:
        m[k]=v
# find runs of consecutive 8-byte text pointers
keys=sorted(m)
runs=[]; cur=[]
for k in keys:
    if cur and k==cur[-1]+8: cur.append(k)
    else:
        if len(cur)>=8: runs.append(cur)
        cur=[k]
if len(cur)>=8: runs.append(cur)
print("vtable runs >=8:", len(runs))
for r in sorted(runs, key=lambda r:-len(r))[:60]:
    print("%#x len=%d first=%s"%(r[0],len(r),[hex(m[x]) for x in r[:3]]))
pickle.dump({r[0]:[m[x] for x in r] for r in runs}, open('/tmp/_vtables.pkl','wb'))
