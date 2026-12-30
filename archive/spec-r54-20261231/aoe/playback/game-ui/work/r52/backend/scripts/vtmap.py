import sys,re
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/spec-flow/scripts')
from lib import read
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_LITTLE_ENDIAN
md=Cs(CS_ARCH_ARM64,CS_MODE_LITTLE_ENDIAN)
lo,hi=int(sys.argv[1],0),int(sys.argv[2],0)
ins=list(md.disasm(read(lo,hi-lo),lo))
for i,ci in enumerate(ins):
    m=re.search(r'#0x(1a80|1a90)\b',ci.op_str)
    if m and ci.mnemonic=='ldr' and '[x' in ci.op_str:
        # scan next 8 instrs for vtable slot load
        for j in range(i+1,min(i+14,len(ins))):
            cj=ins[j]
            mm=re.search(r'#0x([0-9a-f]+)\]',cj.op_str)
            if cj.mnemonic=='ldr' and mm and int(mm.group(1),16)>=0x10 and int(mm.group(1),16)<0x400 and '[' in cj.op_str and 'x29' not in cj.op_str and 'sp' not in cj.op_str:
                print("%x %s %s -> %x: %s %s"%(ci.address,ci.mnemonic,ci.op_str,cj.address,cj.mnemonic,cj.op_str))
                break
