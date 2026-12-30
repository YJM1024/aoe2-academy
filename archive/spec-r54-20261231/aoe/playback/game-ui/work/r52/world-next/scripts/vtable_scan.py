import struct
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
d=open(BIN,'rb').read()
TEXT_LO=0x100014000; TEXT_HI=0x103e00000
def va2off(va):
    if va<0x1047d8000: return va-0x100000000
    return 0x47d8000+(va-0x1047d8000)
dlo=0x1047d8000; dsz=len(d)-0x47d8000
runs=[]
i=0
while i<dsz-8:
    # 8-byte aligned within data
    va=dlo+i
    if va%8: i+=4; continue
    p=struct.unpack_from('<Q',d,0x47d8000+i)[0]
    if TEXT_LO<=p<TEXT_HI:
        # start run
        j=i; cnt=0
        while j<dsz-8:
            q=struct.unpack_from('<Q',d,0x47d8000+j)[0]
            if TEXT_LO<=q<TEXT_HI:
                cnt+=1; j+=8
            else: break
        if cnt>=16:
            runs.append((dlo+i,cnt))
        i=j
    else:
        i+=8
print("runs>=16:",len(runs))
for base,cnt in runs:
    if base<=0x1049ca000:  # focus below rodata-ish
        pass
# dump candidates whose base <= some; print all with base and slot 0x180 if present
for base,cnt in runs:
    if cnt*8>0x180:
        print(hex(base),cnt)
