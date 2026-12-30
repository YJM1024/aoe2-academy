#!/usr/bin/env python3
"""For each caller of 0x102b03f14 (music state dispatcher) print state arg and referenced string constants in preceding 0x200 bytes."""
import sys,re
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data=open(BIN,'rb').read()
md=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
callers=[0x1032c0e80,0x1032f00bc,0x1032f2ad8,0x103524cd0,0x10363ce0c,0x103661378,0x103668874,0x1036719a0,0x10368ab5c,0x10368da9c,0x1036b2588,0x1036be508,0x1036dfc20,0x1036e0634,0x1036ee6cc,0x10370d2b8,0x1037102c0,0x1037102ec,0x103729078,0x1037333d8]
STATES={0:'no?',1:'credits',2:'frontend',3:'history',4:'lobby',5:'lose',6:'map',7:'win',8:'8->?'}
def cstr(va):
    o=va-0x100000000
    if o<0 or o>=len(data): return None
    s=data[o:o+90].split(b'\0')[0]
    try: t=s.decode('utf-8')
    except: return None
    if len(t)<2: return None
    return t
for c in callers:
    start=c-0x180
    off=0x14000+(start-0x100014000)
    ins=list(md.disasm(data[off:off+0x1c0],start))
    # find last mov w1,#n before call
    st=None
    for i,insn in enumerate(ins):
        if insn.address==c:
            for j in range(i-1,max(0,i-40),-1):
                if ins[j].mnemonic=='mov' and ins[j].op_str.startswith('w1,'):
                    st=ins[j].op_str.split(',')[1].strip(); break
    # find adrp/add immediate pairs within preceding window referencing rodata
    strs=[]
    for i,insn in enumerate(ins):
        if insn.mnemonic=='adrp':
            m=re.match(r'(\w+), #(0x[0-9a-f]+)', insn.op_str)
            if not m: continue
            reg,page=m.group(1),int(m.group(2),16)
            for k in range(i+1,min(i+8,len(ins))):
                if ins[k].mnemonic=='add' and ins[k].op_str.startswith(reg+', '+reg+', #'):
                    imm=int(ins[k].op_str.split('#')[1],16)
                    s=cstr(page+imm)
                    if s and (' ' in s or len(s)>=5) and not s.startswith('Byte'): strs.append(s[:60])
                    break
    print(hex(c),'state',st,STATES.get(int(st) if st and st.isdigit() else -1), '|', sorted(set(strs))[:6])
