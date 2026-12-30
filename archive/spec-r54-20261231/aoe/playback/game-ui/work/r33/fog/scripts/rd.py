import sys, struct
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data=open(BIN,'rb').read()
def read(va,n=96):
    return data[va-0x100000000:va-0x100000000+n]
for a in sys.argv[1:]:
    kind,va=a.split('@'); va=int(va,16)
    if kind=='s':
        b=read(va,120); s=b.split(b'\0')[0]; print(hex(va),repr(s[:110]))
    elif kind=='q':
        b=read(va,64); print(hex(va),' '.join(hex(x) for x in struct.unpack('<8Q',b)))
    elif kind=='d':
        b=read(va,32); print(hex(va),struct.unpack('<4d',b),b.hex())
    else:
        b=read(va,64); print(hex(va),b.hex())
