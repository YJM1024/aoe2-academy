import sys, struct, re
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/spec-flow/scripts')
from lib import read
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
import macho
MD=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
def fn(va, show=None, filt=None):
    f0,f1=macho.func_containing(va)
    n=f1-f0
    ins=list(MD.disasm(read(f0,n), f0))
    print("func %x..%x  %d insns"%(f0,f1,len(ins)))
    for ci in ins:
        if filt and not re.search(filt, ci.mnemonic+" "+ci.op_str): continue
        print("%x: %-7s %s"%(ci.address, ci.mnemonic, ci.op_str))
if __name__=='__main__':
    va=int(sys.argv[1],0)
    filt=sys.argv[2] if len(sys.argv)>2 else None
    fn(va, filt=filt)
