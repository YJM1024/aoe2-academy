import sys, bisect
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/audio-mix/sub/flow/scripts')
from lib import *
def next_func(fs):
    i=bisect.bisect_right(FUNC_STARTS,fs)
    return FUNC_STARTS[i] if i<len(FUNC_STARTS) else len(data)
def fn_summary(va, maxbytes=40000):
    fs=func_start_for(va)
    end=next_func(fs)
    if end-fs>maxbytes: end=fs+maxbytes
    ins=list(md.disasm(read(fs,end-fs),fs))
    strs=[]; calls=[]
    adrp={}
    for i in ins:
        if i.mnemonic=='adrp':
            try:
                rd=int(i.op_str.split(',')[0].strip()[1:]); adrp[rd]=i.operands[1].imm
            except Exception: pass
        elif i.mnemonic in ('add','ldr','str','ldp','stp','ldrb','strb','ldrh','ldrsw','ldrsh'):
            ops=[p.strip() for p in i.op_str.split(',')]
            if len(ops)>1 and ops[1].startswith(('x','w')) and ops[1][1:].isdigit():
                rn=int(ops[1][1:])
                if rn in adrp and len(ops)>2 and ops[2].startswith('#'):
                    try:
                        imm=int(ops[2][1:],0)
                        a=adrp[rn]+imm
                        if 0x104000000<=a<0x105600000:
                            s=cstr(a,200)
                            if len(s)>=3 and all(32<=ord(ch)<127 for ch in s):
                                strs.append(s)
                    except Exception: pass
        if i.mnemonic in ('bl','b'):
            try:
                t=int(i.op_str,16)
                if fs<=t<end: continue
                calls.append(t)
            except Exception: pass
    return dict(fn=fs,end=end,size=end-fs,insns=len(ins),strs=list(dict.fromkeys(strs)),calls=list(dict.fromkeys(calls)))
