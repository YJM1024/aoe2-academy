import sys
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/audio-mix/sub/flow/scripts')
from lib import *
def annotate(va, maxbytes=30000, out=None, resolve=True):
    ins=disasm_func(va,maxbytes)
    lines=[]
    # track adrp values by reg
    adrp={}
    for i in ins:
        s=f"{i.address:#x}: {i.mnemonic:8s} {i.op_str}"
        if i.mnemonic=='adrp':
            try:
                r=int(i.op_str.split(',')[0].strip()[1:])
                tgt=i.operands[1].imm
                adrp[r]=tgt
            except Exception: pass
        elif i.mnemonic in ('add','ldr','str','ldp','stp','ldrb','ldrh','ldrsb','ldur','stur','strb','strh','ldrsw','ldrsh'):
            # find reg + imm
            ops=i.op_str
            try:
                parts=[p.strip() for p in ops.split(',')]
                base=parts[1] if len(parts)>1 else ''
                if base.startswith('x') or base.startswith('w'):
                    rn=int(base[1:])
                    if rn in adrp and len(parts)>2 and parts[2].startswith('#'):
                        imm=int(parts[2][1:],0) if not parts[2].startswith('#0x') else int(parts[2][1:],16)
                        addr=(adrp[rn]+imm)&0xffffffffffffffff
                        if 0x100000000<=addr<0x106000000:
                            try:
                                st=cstr(addr,120)
                                if len(st)>2 and all(32<=ord(c)<127 for c in st):
                                    s+=f"   ; -> {addr:#x} \"{st}\""
                            except Exception: pass
            except Exception: pass
        if i.mnemonic=='bl':
            try:
                t=int(i.op_str,16)
                s+=f"   ; -> {t:#x} (func {func_start_for(t):#x})" if func_start_for(t) else ""
            except Exception: pass
        lines.append(s)
    if out:
        open(out,'w').write('\n'.join(lines)+'\n')
    return lines
if __name__=='__main__':
    va=int(sys.argv[1],16); mb=int(sys.argv[2]) if len(sys.argv)>2 else 30000
    out=sys.argv[3] if len(sys.argv)>3 else None
    ls=annotate(va,mb,out)
    print('\n'.join(ls))
