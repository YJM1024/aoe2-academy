import pickle,sys
ptrs=pickle.load(open('/tmp/_fixups.pkl','rb'))
def val(w): return None if w>>63 else 0x100000000 + (w & 0xFFFFFFFFF)
va=int(sys.argv[1],0); n=int(sys.argv[2],0) if len(sys.argv)>2 else 0x100
for i in range(0,n,8):
    w=ptrs.get(va+i)
    if w is None: print("%#x slot%#x missing"%(va+i,i)); continue
    if w>>63: print("%#x slot%#x BIND"%(va+i,i)); continue
    v=val(w); print("%#x slot%#x %#x"%(va+i,i,v))
