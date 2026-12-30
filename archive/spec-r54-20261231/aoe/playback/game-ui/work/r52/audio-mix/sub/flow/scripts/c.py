import sys,re
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/audio-mix/sub/flow/scripts')
from lib import *
def compact(va, maxbytes=30000, only=None):
    ins=disasm_func(va,maxbytes)
    adrp={}; out=[]
    for i in ins:
        s=f"{i.address:#x}: {i.mnemonic:8s} {i.op_str}"
        if i.mnemonic=='adrp':
            try:
                r=int(i.op_str.split(',')[0].strip()[1:]); adrp[r]=i.operands[1].imm
            except Exception: pass
        elif i.mnemonic in ('add','ldr','str','ldp','stp','ldrb','strb','ldrh','strh','ldrsw','ldrsh'):
            parts=[p.strip() for p in i.op_str.split(',')]
            try:
                base=parts[1] if len(parts)>1 else ''
                if base.startswith(('x','w')) and base[1:].isdigit():
                    rn=int(base[1:])
                    if rn in adrp and len(parts)>2 and parts[2].startswith('#'):
                        imm=int(parts[2][1:],0)
                        a=(adrp[rn]+imm)&0xffffffffffffffff
                        if 0x100000000<=a<0x106000000:
                            st=cstr(a,150)
                            if len(st)>1 and all(32<=ord(c)<127 for c in st): s+=f'  ; "{st}"'
            except Exception: pass
        if i.mnemonic in ('bl','b'):
            try: t=int(i.op_str[1:],16); s+=f"   -> {t:#x}" + (f" (fn {func_start_for(t):#x})" if func_start_for(t) else '')
            except Exception: pass
        if only:
            if any(w in s for w in only): out.append(s)
        else: out.append(s)
    return out
if __name__=='__main__':
    va=int(sys.argv[1],16); mb=int(sys.argv[2],0) if len(sys.argv)>2 else 30000
    only=sys.argv[3].split(',') if len(sys.argv)>3 else None
    print('\n'.join(compact(va,mb,only)))
