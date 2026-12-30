import sys,struct,re
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/spec-flow/scripts')
from lib import read
import macho
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_LITTLE_ENDIAN
md=Cs(CS_ARCH_ARM64,CS_MODE_LITTLE_ENDIAN)
off=int(sys.argv[1],0)
# search over __TEXT for ldr/str of 0x5e8
import capstone
seen={}
lo=0x102a00000; hi=0x103d00000
# use read whole range
buf=read(lo,hi-lo)
for i in range(0,len(buf)-4,4):
    w=int.from_bytes(buf[i:i+4],'little')
    # unsigned imm12 ldr/str: size bits 31-30, opc 29-27, 01x111001
    if (w & 0x3b000000)==0x39000000:
        imm=((w>>10)&0xfff)
        mult=8 if (w>>30)==3 else 4
        if imm*mult==off and (w>>22)&3==1:  # integer
            a=lo+i
            fn=macho.func_containing(a)
            seen.setdefault(fn[0] if fn else 0,[]).append(a)
for fn,addrs in sorted(seen.items()):
    print(hex(fn),len(addrs),[hex(x) for x in addrs][:6])
