import sys,struct
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
d=open(BIN,'rb').read()
addr=int(sys.argv[1],16); off=addr-0x100000000
# scan backward for stp x29, x30 with sub sp (prologue)
for i in range(off, off-0x2000, -4):
    w=struct.unpack_from('<I',d,i)[0]
    if w==0xa9fb7bfd or (w & 0xfffffc1f)==0xa9800000:
        pass
    # look for stp x29,x30
    if (w & 0xffc07fff)==0xa9800000 or w==0xa9be7bfd:
        print("candidate prologue",hex(0x100000000+i))
        break
