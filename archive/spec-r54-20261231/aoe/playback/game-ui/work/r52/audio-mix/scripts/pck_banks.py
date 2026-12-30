import os,struct,json,sys
root="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/AgeOfEmpires2Data/wwise"
out={}
for dirpath,dirs,files in os.walk(root):
    for fn in sorted(files):
        if not fn.endswith(".pck"): continue
        p=os.path.join(dirpath,fn)
        with open(p,"rb") as f:
            head=f.read(0x40)
            if head[:4]!=b"AKPK": continue
            hsz,ver,lang_size,sb_size,stream_size,ext_size=struct.unpack_from("<6I",head,4)
            tables_off=0x1C+lang_size
            f.seek(tables_off); buf=f.read(sb_size)
            n=struct.unpack_from("<I",buf,0)[0]
            banks=[]
            for i in range(n):
                eo=4+i*20
                if eo+20>len(buf): break
                eid,bs,sz,doff,lang=struct.unpack_from("<5I",buf,eo)
                banks.append([eid,sz,doff,lang])
            rel=os.path.relpath(p,root)
            out[rel]=banks
for k,v in sorted(out.items()):
    if v: print(k,len(v),[(hex(b[0]),b[1]) for b in v][:8])
json.dump(out,open("results/pck-banks.json","w"),indent=1)
print("total pcks",len(out),"with banks",sum(1 for v in out.values() if v),"banks",sum(len(v) for v in out.values()))
