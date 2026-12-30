import struct, sys
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/audio-mix/sub/flow/scripts')
from lib import data, SEGS, BASE, func_start_for

def _adrp_page(pc, w):
    immlo=(w>>29)&3; immhi=(w>>5)&0x7ffff
    imm=(immhi<<2)|immlo
    if imm&(1<<20): imm-=1<<21
    return (pc & ~0xfff)+(imm<<12)

def _decode_adrp_use(pc, w, rd, page):
    """Return (dest_va) if insn at pc uses reg rd as base with an immediate that yields an address."""
    # add imm 64: 100100010x
    if (w & 0xff800000)==0x91000000:
        rn=w&0x1f
        if rn!=rd: return None
        imm=(w>>10)&0xfff; sh=(w>>22)&3
        if sh: imm<<=12
        return page+imm
    # ldr/str unsigned imm 64: 1111100xx1 imm12 -> 0xf9000000-ish (ldr x) / 0xf9000000 str.  Pattern: (w & 0xffc00000)==0xf9000000 (ldr) or 0xf9000000? Let's use bit decode:
    # Load/store register (unsigned immediate): size=11 (64-bit) bits31-30, 111001 bits29-24... opc bits23-22, imm12 21-10, rn 9-5
    if (w & 0x3b000000)==0x39000000:   # 64-bit loads/stores incl ldr/str/ldrb? no
        rn=(w>>5)&0x1f
        if rn==rd:
            imm=(w>>10)&0xfff
            scale=1<<((w>>30)&3)
            return page+imm*scale
    # 32-bit ldr/str (w reg): size=10 -> bits31-30=10: 0x39000000 mask covers both; ok above included
    # ldr literal not needed
    return None

def adrp_xrefs(target_va, max_scan=8):
    hits=[]
    for name,vmaddr,vmsize,fileoff,filesize,prot in SEGS:
        if not (prot & 4): continue
        for o in range(fileoff, fileoff+filesize-4, 4):
            w,=struct.unpack_from('<I',data,o)
            if (w & 0x9f000000)!=0x90000000: continue
            pc=BASE+o
            page=_adrp_page(pc,w)
            if abs(page-target_va)>0x200000: continue
            rd=w&0x1f
            for k in range(1,max_scan):
                o2=o+4*k
                if o2>=fileoff+filesize: break
                w2,=struct.unpack_from('<I',data,o2)
                v=_decode_adrp_use(BASE+o2,w2,rd,page)
                if v is not None:
                    if v==target_va:
                        hits.append((BASE+o, BASE+o2, func_start_for(BASE+o)))
                    # stop tracking if rd overwritten? skip
    return hits
