import sys
sys.path.insert(0,'/private/tmp/pycam')
from capstone import *
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data=open(BIN,'rb').read()
TEXT_OFF=0x14000; TEXT_VA=0x100014000
md=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
va=int(sys.argv[1],16); n=int(sys.argv[2]) if len(sys.argv)>2 else 300
start=int(sys.argv[3],16) if len(sys.argv)>3 else va
off=TEXT_OFF+start-TEXT_VA
for ins in md.disasm(data[off:off+n], start):
    print(f"{ins.address:#x}: {ins.mnemonic} {ins.op_str}")
