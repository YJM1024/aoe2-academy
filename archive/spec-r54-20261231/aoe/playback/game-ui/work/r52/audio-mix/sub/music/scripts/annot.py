from lib import *
import struct
def strrefs(ins_list):
    """return dict address->string for adrp+add pairs inside ins_list"""
    out={}
    # track adrp reg values
    regs={}
    for i in ins_list:
        m=i.mnemonic; o=i.op_str
        if m=='adrp':
            reg=o.split(',')[0].strip(); page=int(o.split('#')[1],0)
            regs[reg]=page
        elif m=='add' and '#' in o:
            parts=[p.strip() for p in o.split(',')]
            if len(parts)==3 and parts[0] in regs:
                try: off=int(parts[2].lstrip('#'),0); out[i.address]=regs[parts[0]]+off
                except: pass
        elif m=='ldr' and '[' in o:
            pass
    return out
def ann_func(va):
    ins=disasm_func(va)
    refs=strrefs(ins)
    lines=[]
    for i in ins:
        s=fmt(i)
        if i.address in refs:
            t=refs[i.address]
            cs=cstr(t,70)
            s+='   ; '+hex(t)+(' "'+cs[:70]+'"' if cs and cs.isprintable() else '')
        lines.append(s)
    return lines, ins
