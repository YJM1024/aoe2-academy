#!/usr/bin/env python3
"""Map Mach-O imported symbols to their __got slots and arm64 stubs (read-only)."""
import struct
DATA=open("/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II",'rb').read()
ncmds=struct.unpack_from('<I',DATA,16)[0]; off=32
segs={}; sections=[]; symtab=None; dysym=None; indirect=None
for _ in range(ncmds):
    cmd,cmdsize=struct.unpack_from('<II',DATA,off)
    if cmd==0x19:
        seg=DATA[off+8:off+24].split(b'\0')[0].decode(); va,sz,fo,fs=struct.unpack_from('<QQQQ',DATA,off+24)
        segs[seg]=(va,sz,fo,fs)
        nsect=struct.unpack_from('<I',DATA,off+64)[0]
        so=off+72
        for s in range(nsect):
            sectname=DATA[so:so+16].split(b'\0')[0].decode(); segname=DATA[so+16:so+32].split(b'\0')[0].decode()
            addr,size=struct.unpack_from('<QQ',DATA,so+32); offset=struct.unpack_from('<I',DATA,so+48)[0]
            sections.append((segname,sectname,addr,size,offset))
            so+=80
    elif cmd==0x2: symtab=struct.unpack_from('<IIII',DATA,off+8)
    elif cmd==0xb: dysym=struct.unpack_from('<IIIIIIIIIIIIIIIIIIII',DATA,off+8)
    elif cmd==0x1d or cmd==0x8000001d or cmd==0x8000001f or cmd==0x1e or cmd==0x1f:
        # LC_CODE_SIGNATURE 0x1d; LC_DYLD_CHAINED_FIXUPS 0x80000034
        pass
    off+=cmdsize
symoff,nsyms,stroff,strsize=symtab
def symname(i):
    e=Dw=symoff+i*16
    strx=struct.unpack_from('<I',DATA,symoff+i*16)[0]
    return DATA[stroff+strx:DATA.find(b'\0',stroff+strx)].decode('latin1')
sect_by_name={(s[0],s[1]):s for s in sections}
def _indirect():
    # LC_DYSYMTAB fields: ... indirectsymoff at index 12, nindirectsyms index 13
    return dysym[12], dysym[13]
indoff,nind=_indirect()
# find __got / __la_symbol_ptr sections: for arm64 chained fixups? assume classic binds
res={}
for (segname,sectname,addr,size,offset) in sections:
    if sectname in ('__got','__la_symbol_ptr','__auth_got'):
        import struct as st
    # build map
slots={}
for (segname,sectname,addr,size,offset) in sections:
    if sectname not in ('__got','__la_symbol_ptr','__auth_got'): continue
    n=size//8
    for k in range(n):
        idx=struct.unpack_from('<I',DATA,indoff+4*( (offset-0)//8 + k ))[0] if False else None
# simpler: walk indirect symbol table globally; entries correspond to sections in order __got, __la_symbol_ptr...
inow=0
for (segname,sectname,addr,size,offset) in sections:
    if sectname not in ('__got','__la_symbol_ptr','__auth_got'): continue
    n=size//8
    for k in range(n):
        si=struct.unpack_from('<I',DATA,indoff+4*(inow+k))[0]
        if si < nsyms:
            slots[addr+k*8]=symname(si)
    inow+=n
# stubs: each 12 bytes, pattern adrp/ldr/br; map stub -> got slot
stubs={}
for (segname,sectname,addr,size,offset) in sections:
    if sectname!='__stubs': continue
    for k in range(size//12):
        a=addr+k*12
        w0,w1=struct.unpack_from('<II',DATA,offset+k*12)
        # decode adrp
        rd=w0&0x1f; immlo=(w0>>29)&3; immhi=(w0>>5)&0x7ffff; imm=(immhi<<2)|immlo
        if imm>>20: imm-=1<<21
        page=(a&~0xfff)+(imm<<12)
        # ldr x?, [x?, #imm12]*8
        if (w1 & 0xffc00000)==0xf9400000:
            imm12=(w1>>10)&0xfff
            slot=page+imm12*8
            nm=slots.get(slot)
            if nm: stubs[a]=nm
print('stubs mapped',len(stubs),'slots',len(slots))
if __name__=='__main__':
    import sys
    q=sys.argv[1] if len(sys.argv)>1 else ''
    for a,n in sorted(stubs.items()):
        if q in n: print(hex(a),n)
