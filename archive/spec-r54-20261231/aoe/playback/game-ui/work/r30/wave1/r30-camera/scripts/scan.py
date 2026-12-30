import sys, struct
TEXT='/Users/yangjunmin/dsh-workspaces/aoe/replay-format/engine-deep/evidence/dynamic/memdump/text_mem.bin'
BASE=0x1000
data=open(TEXT,'rb').read()
def callers(target):
    out=[]
    for i in range(len(data)-5):
        if data[i]==0xE8:
            rel=struct.unpack_from('<i',data,i+1)[0]
            va=BASE+i
            if va+5+rel==target: out.append(va)
    return out
def raw_disp(val, mask=True):
    b=struct.pack('<I',val)
    out=[]; i=0
    while True:
        j=data.find(b,i)
        if j<0: break
        out.append(BASE+j); i=j+1
    return out
if __name__=='__main__':
    for a in sys.argv[1:]:
        t=int(a,0)
        print('callers of',hex(t),[hex(x) for x in callers(t)][:60])
