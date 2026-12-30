import sys
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data=open(BIN,'rb').read()
TEXT_OFF=0x14000; TEXT_VA=0x100014000
for a in sys.argv[1:]:
    va=int(a,0); off=TEXT_OFF+(va-TEXT_VA)
    b=data[off:off+120]
    z=b.find(b'\0')
    print(hex(va), b[:z] if z>0 else b[:60])
