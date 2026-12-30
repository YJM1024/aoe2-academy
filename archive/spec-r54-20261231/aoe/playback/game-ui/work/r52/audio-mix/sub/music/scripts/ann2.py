"""Linear constant/address tracker annotator (arm64) for music-line analysis."""
from lib import *
import struct
from capstone.arm64 import ARM64_OP_REG, ARM64_OP_IMM, ARM64_OP_MEM

def regname(i, op):
    return i.reg_name(op.reg)

def annotate(va, maxbytes=40000, out=None, strings=True, ctx=0):
    fs=func_start_for(va) or va
    ins=disasm_func(fs,maxbytes)
    regs={}  # name -> int
    lines=[]
    def fmt(s):
        return s
    for i in ins:
        s=f"0x{i.address:x}: {i.mnemonic:7s} {i.op_str}"
        try:
            ops=i.operands
            m=i.mnemonic
            # compute value if possible
            val=None
            if m=='adrp':
                val=ops[1].imm
            elif m=='add' and len(ops)==3 and ops[2].type==ARM64_OP_IMM and ops[1].type==ARM64_OP_REG:
                rn=i.reg_name(ops[1].reg)
                if rn in regs: val=(regs[rn]+ops[2].imm)&0xffffffffffffffff
            elif m=='sub' and len(ops)==3 and ops[2].type==ARM64_OP_IMM and ops[1].type==ARM64_OP_REG:
                rn=i.reg_name(ops[1].reg)
                if rn in regs: val=(regs[rn]-ops[2].imm)&0xffffffffffffffff
            elif m=='mov' and len(ops)==2 and ops[1].type==ARM64_OP_REG:
                rn=i.reg_name(ops[1].reg)
                if rn in regs: val=regs[rn]
            elif m=='movz' and len(ops)==2:
                val=(ops[1].imm)<<(ops[2].imm if len(ops)>2 else 0) if len(ops)>1 else None
            elif m=='movk' and len(ops)==2 and ops[0].type==ARM64_OP_REG:
                rn=i.reg_name(ops[0].reg); prev=regs.get(rn,0)
                sh=ops[2].imm if len(ops)>2 else 0
                val=(prev & ~(0xffff<<sh)) | ((ops[1].imm & 0xffff)<<sh)
            elif m=='ldr' and len(ops)==2 and ops[1].type==ARM64_OP_MEM and ops[1].mem.base!=0:
                rn=i.reg_name(ops[1].mem.base); disp=ops[1].mem.disp
                if rn in regs:
                    addr=(regs[rn]+disp)&0xffffffffffffffff
                    if 0x104000000<=addr<0x105900000:
                        try:
                            w=struct.unpack('<I',read(addr,4))[0]
                            val=w
                        except: pass
            if val is not None:
                # record destination
                if ops[0].type==ARM64_OP_REG:
                    regs[i.reg_name(ops[0].reg)]=val
                if 0x104000000<=val<0x106000000:
                    if strings:
                        try:
                            cs=cstr(val,90)
                            if cs and all(32<=ord(ch)<127 for ch in cs) and len(cs)>1:
                                s+=f'   ; -> "{cs}"'
                            else:
                                s+=f'   ; = {val:#x}'
                        except Exception: pass
                    else:
                        s+=f'   ; = {val:#x}'
                elif m!='ldr':
                    s+=f'   ; = {val:#x}' if val>9 else ''
            elif m=='ldr' and len(ops)==2 and ops[1].type==ARM64_OP_MEM and ops[1].mem.base!=0:
                rn=i.reg_name(ops[1].mem.base)
                if rn in regs and i.reg_name(ops[0].reg) in regs:
                    pass
            if m in ('bl','b','cbz','cbnz','tbz','tbnz'):
                try:
                    t=ops[-1].imm if hasattr(ops[-1],'imm') else None
                    if m=='bl' and t: s+=f'   ; -> func {func_start_for(t):#x}'
                except Exception: pass
            # clobber dest only for computed? keep simple: write dest regs
            try:
                if m.startswith('ldr') or m.startswith('ldrb') or m.startswith('ldrh') or m.startswith('ldp') or m.startswith('ldrsw'):
                    pass
            except: pass
        except Exception as e:
            pass
        lines.append(s)
    if out: open(out,'w').write('\n'.join(lines)+'\n')
    return lines
