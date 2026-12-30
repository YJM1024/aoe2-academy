#!/usr/bin/env python3
"""Reconstruct the option descriptor table built by 0x1028f0570 without running it.
Records are 0x14 bytes on stack: [id u32][payload 16 bytes]; flag is payload byte at offset 0x10? see builder strb."""
import struct
from capstone import *
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
d=open(BIN,'rb').read()
md=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
def rd(va,n):
    if 0x100000000<=va<0x1047d8000: off=va-0x100000000
    elif 0x1047d8000<=va<0x104afc000: off=0x47d8000+(va-0x1047d8000)
    else: raise Exception(hex(va))
    return d[off:off+n]
# names table
names={}
base=0x49c7300
for i in range(0,0x2000,16):
    ptr=struct.unpack_from('<Q',d,base+i)[0]; idv=struct.unpack_from('<I',d,base+i+8)[0]
    noff=ptr & 0xffffffff
    if noff==0 or noff>len(d): break
    e=d.find(b'\0',noff,noff+80)
    if e<0: break
    names[idv]=d[noff:e].decode('latin1','replace')
start=0x1028f0570; end=0x1028f1578
ins=[ci for ci in md.disasm(d[start-0x100000000:end-0x100000000], start)]
# stack memory as bytearray
MEM=bytearray(0x1200)
# register values: ints known for x10,x8,x19, and wN for immediates
regs={'sp':0}
x10=0x104; x8=0x1104; x19=0
pages={}
def regoff(op, base_reg):
    # returns (base_reg, imm)
    s=op.strip()
    if s.startswith('sp'): return ('sp',0)
    if s.startswith(base_reg): return (base_reg,0)
    import re
    m=re.match(r'(\w+),\s*#(0x[0-9a-f]+)', s)
    if m: return (m.group(1), int(m.group(2),16))
    raise Exception('regoff '+op)
prev_imm=None
wer={}
for ci in ins:
    m=ci.mnemonic; op=ci.op_str
    if m=='adrp':
        r=op.split(',')[0].strip(); page=int(op.split('#')[1],16); pages[r]=page
    elif m=='add' and op.startswith('x') and '#' in op and len(op.split(','))<=3 and op.split(',')[0].strip() in pages and op.split(',')[1].strip()==op.split(',')[0].strip():
        # add x10, x19, #0x104
        parts=[p.strip() for p in op.split(',')]
        dst=parts[0]; src=parts[1]; imm=int(parts[2].lstrip('#'),0)
        if src=='x19': regs[dst]=imm
        elif src=='sp': regs[dst]=imm
        elif src in pages: pages[dst]=pages[src]+imm
        elif src in regs: regs[dst]=regs[src]+imm
    elif m in ('ldr','ldur') and 'q0' in op:
        # ldr q0, [xR, #off]  or ldur q0, [xR, #off]
        inner=op[op.find('[')+1:op.find(']')]
        parts=[p.strip() for p in inner.split(',')]
        r=parts[0]; off=int(parts[1].lstrip('#'),0) if len(parts)>1 else 0
        src=pages.get(r)
        if src is None: raise Exception('ldr q0 unknown '+op)
        q0=rd(src+off,16)
    elif m=='stur' and op.startswith('q0') or (m=='str' and op.startswith('q0')):
        inner=op[op.find('[')+1:op.find(']')]
        parts=[p.strip() for p in inner.split(',')]
        r=parts[0]; off=int(parts[1].lstrip('#'),0) if len(parts)>1 else 0
        basev = 0 if r=='sp' else regs.get(r, 0)
        if r not in ('sp',):
            basev=regs[r]
        MEM[basev+off:basev+off+16]=q0
    elif m=='strb':
        val=op.split(',')[0].strip()
        inner=op[op.find('[')+1:op.find(']')]
        parts=[p.strip() for p in inner.split(',')]
        r=parts[0]; off=int(parts[1].lstrip('#'),0) if len(parts)>1 else 0
        basev=0 if r=='sp' else regs[r]
        if val=='wzr': MEM[basev+off]=0
        elif val=='w9': MEM[basev+off]=1
    elif m=='str' and op.startswith('w'):
        val=op.split(',')[0].strip()
        inner=op[op.find('[')+1:op.find(']')]
        parts=[p.strip() for p in inner.split(',')]
        r=parts[0]; off=int(parts[1].lstrip('#'),0) if len(parts)>1 else 0
        basev=0 if r=='sp' else regs[r]
        v = wer.get(val)
        if val=='wzr': v=0
        if v is not None: struct.pack_into('<I',MEM,basev+off,v)
    elif m=='stp' and op.startswith('w'):
        ps=[p.strip() for p in op.split(',')]
        if ps[0] in ('w9','w11','w12','w13') and ps[1] in ('w9','w11','w12','w13'):
            inner=op[op.find('[')+1:op.find(']')]
            parts=[p.strip() for p in inner.split(',')]
            r=parts[0]; off=int(parts[1].lstrip('#'),0)
            basev=0 if r=='sp' else regs[r]
            struct.pack_into('<II',MEM,basev+off,wer[ps[0]],wer[ps[1]])
    elif m=='mov' and op.startswith('w') and '#' in op:
        r,imm=op.split(','); wer[r.strip()]=int(imm.strip().lstrip('#'),0)
    elif m=='movk' and op.startswith('w'):
        r,imm=op.split(','); imm=imm.strip()
        sh=int(imm.split('lsl')[1].strip().lstrip('#'),0) if 'lsl' in imm else 0
        imm=int(imm.split(',')[0].lstrip('#'),0)
        wer[r.strip()]=((wer.get(r.strip(),0) & ~(0xffff<<sh)) | (imm<<sh)) & 0xffffffff
# hmm: ids are stored as stp w9,w11 or stp w12,w13 etc; capture all stp w with any regs as imm values (w9=1, w11..w13 from data!)
