import os,struct,json,sys
root="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/AgeOfEmpires2Data/wwise"
banks=json.load(open("results/pck-banks.json"))
out="banks"
os.makedirs(out,exist_ok=True)
for rel,bl in banks.items():
    if not bl: continue
    p=os.path.join(root,rel)
    tag=rel.replace("/","_").replace(".pck","")
    with open(p,"rb") as f:
        for bid,sz,doff,lang in bl:
            f.seek(doff); data=f.read(sz)
            name=f"{tag}__{bid:08x}.bnk"
            assert data[:4]==b"BKHD", (rel,hex(bid),data[:8])
            open(os.path.join(out,name),"wb").write(data)
print("done",len(os.listdir(out)))
