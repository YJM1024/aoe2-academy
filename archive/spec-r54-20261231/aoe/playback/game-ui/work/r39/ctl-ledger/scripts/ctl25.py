#!/usr/bin/env python3
"""W-07 / W-08 static scans on the Mac arm64 game binary.
A) movz/movk pairs materialising 0x52494d20 (" MIR") and the string-event enqueue helper's FourCC patterns.
B) adrp+add references to the global UI dispatcher singleton slot 0x105708280, then nearby accesses to +0xa18/+0xa38/+0xa40.
C) direct adrp+ldr of [rd, #0x280] on page 0x105708000 (offset-0 load after adrp+add).
"""
import struct
BIN='/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II'
d=open(BIN,'rb').read(); TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
t=d[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
N=len(t)

def reg(w): return w & 0x1f

# A) movz/movk chains producing 0x52494d20
hits=[]
for off in range(0,N-8,4):
    w=struct.unpack_from('<I',t,off)[0]
    if (w & 0x7f800000)==0x52800000:  # movz wd,#imm16,lsl
        imm=((w>>5)&0xffff); hw=((w>>21)&3)
        if hw==0 and imm==0x4d20:
            rd=reg(w)
            w2=struct.unpack_from('<I',t,off+4)[0]
            if (w2 & 0xff800000)==0xf2800000 and reg(w2)==rd:
                imm2=(w2>>5)&0xffff; hw2=((w2>>21)&3)
                if hw2==1 and imm2==0x5249:
                    hits.append(hex(TEXT_VA+off))
print('A) movz w,#0x4d20 + movk w,#0x5249,lsl16 sites:',len(hits),hits)

# A2) any movz/movk that builds the low half 0x4d20 or high 0x5249 at all, report counts
c1=c2=0
for off in range(0,N-4,4):
    w=struct.unpack_from('<I',t,off)[0]
    if (w & 0x7f800000)==0x52800000 and ((w>>5)&0xffff)==0x4d20: c1+=1
    if (w & 0xff800000)==0xf2800000 and ((w>>5)&0xffff)==0x5249: c2+=1
print('A2) movz low16=0x4d20 count',c1,' movk imm=0x5249 count',c2)

# B) adrp+add -> 0x105708280
refs=[]
for off in range(0,N-8,4):
    w=struct.unpack_from('<I',t,off)[0]
    if (w & 0x9f000000)==0x90000000:
        rd=reg(w); imm=((w>>5)&0x7ffff)<<2 | ((w>>29)&3)
        if imm & (1<<20): imm-=(1<<21)
        pc=TEXT_VA+off
        page=(pc & ~0xfff)+(imm<<12)
        if page!=0x105708000: continue
        w2=struct.unpack_from('<I',t,off+4)[0]
        if (w2 & 0xffc00000)==0x91000000 and (w2&0x1f)==rd:
            imm12=(w2>>10)&0xfff; sh=(w2>>22)&1
            if page+(imm12<<(12*sh))==0x105708280:
                refs.append((pc,rd))
print('B) adrp+add -> 0x105708280 sites:',len(refs))
# for each, find ldr reg after add into the same register, then look within +-0x400 for disp 0xa18/0xa38/0xa40 accesses
found=[]
for pc,rd in refs:
    o=pc-TEXT_VA
    loaded=False
    for k in range(8, 300, 4):
        w=struct.unpack_from('<I',t,o+k)[0]
        # ldr xT,[xRd,#0]  (0xf9400000) with rn=rd
        if (w & 0xffc00000)==0xf9400000 and ((w>>5)&0x1f)==rd:
            loaded=True; reg_t=reg(w)
            # scan following 0x600 bytes for ldr/st with disp in {0xa18,0xa38,0xa40} and rn=reg_t
            for j in range(k+4, k+0x600, 4):
                ww=struct.unpack_from('<I',t,o+j)[0]
                if (ww & 0xffc00000) in (0xb9400000,0xf9400000,0xb9000000,0xf9000000) and ((ww>>5)&0x1f)==reg_t and ((ww>>10)&0xfff) in (0xa18,0xa38,0xa40):
                    found.append((hex(pc),hex(TEXT_VA+pc-TEXT_VA+j),hex((ww>>10)&0xfff)))
            break
print('  consumers (site, access, disp):',len(found))
for f in found[:60]: print('   ',f)
