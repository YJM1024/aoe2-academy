#!/usr/bin/env python3
"""Find ADRP-based references to a NUL string in the Mac binary text (read-only)."""
import sys, re, struct
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
BIN = "/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
data=open(BIN,'rb').read()
def va_to_off(va):
    ncmds = struct.unpack_from('<I', data, 16)[0]; off=32
    for _ in range(ncmds):
        cmd, cmdsize = struct.unpack_from('<II', data, off)
        if cmd==0x19:
            vmaddr,vmsize,fileoff,filesize=struct.unpack_from('<QQQQ',data,off+24)
            if vmaddr<=va<vmaddr+vmsize: return fileoff+(va-vmaddr)
        off+=cmdsize
needle = sys.argv[1].encode()
targets=[]
idx=0
while True:
    i=data.find(needle, idx)
    if i<0: break
    # make sure null-terminated around
    if (i==0 or data[i-1]==0) and data[i+len(needle)]==0:
        # map file offset to VA
        ncmds = struct.unpack_from('<I', data, 16)[0]; off=32; va=None
        for _ in range(ncmds):
            cmd, cmdsize = struct.unpack_from('<II', data, off)
            if cmd==0x19:
                vmaddr,vmsize,fileoff,filesize=struct.unpack_from('<QQQQ',data,off+24)
                if fileoff<=i<fileoff+filesize: va=vmaddr+(i-fileoff); break
            off+=cmdsize
        targets.append(va)
    idx=i+1
print("string VAs:", [hex(t) for t in targets])
md=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN); md.detail=True; md.skipdata=True
text=data[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
TARGETS=set(targets)
import collections
adrp={}
hits=[]
for ins in md.disasm(text, TEXT_VA):
    if ins.mnemonic=='adrp':
        m=re.search(r'(x\d+), #(-?0x[0-9a-f]+)', ins.op_str)
        if m: adrp[m.group(1)]=int(m.group(2),16)
    elif ins.mnemonic in ('add','ldr','str','ldrb','ldrh','ldrq','ldp','stp'):
        for t in TARGETS:
            if abs(t - (ins.address & ~0xfff)) <= 0x200000 or True:
                pass
        # compute add xD, xN, #imm
        m=re.match(r'(x\d+), (x\d+), #(0x[0-9a-f]+)$', ins.op_str)
        if m and m.group(2) in adrp:
            val=adrp[m.group(2)]+int(m.group(3),16)
            if val in TARGETS: hits.append((ins.address, ins.mnemonic, ins.op_str, val))
        # ldr xD, [xN, #imm]
        m=re.match(r'(x\d+), \[(x\d+), #(0x[0-9a-f]+)\]$', ins.op_str)
        if m and m.group(2) in adrp and ins.mnemonic.startswith('ldr'):
            val=adrp[m.group(2)]+int(m.group(3),16)
            if val in TARGETS or (val in [0]): pass
for h in hits:
    print("xref %x: %s %s -> %x" % h)
# also dump qwords in data pointing at string
for t in targets:
    pat=struct.pack('<Q', t)
    j=0; pp=[]
    while True:
        j=data.find(pat,j)
        if j<0: break
        pp.append(j); j+=1
    print("ptr-to %x at file offs:"%t, [hex(p) for p in pp[:20]])
