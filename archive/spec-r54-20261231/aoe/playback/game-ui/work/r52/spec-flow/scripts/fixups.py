#!/usr/bin/env python3
"""Walk dyld chained fixups (arm64e, pointer_format 1) to find data pointers to code VAs."""
import struct, sys
P="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
D=open(P,'rb').read()
ncmds=struct.unpack_from('<I',D,16)[0]; off=32
SEGS=[]; CF=None
for _ in range(ncmds):
    cmd,cs=struct.unpack_from('<II',D,off)
    if cmd==0x19:
        seg=D[off+8:off+24].split(b'\0')[0].decode()
        va,sz,fo,fs=struct.unpack_from('<QQQQ',D,off+24)
        SEGS.append((seg,va,sz,fo,fs))
    elif cmd==0x80000034:
        CF=struct.unpack_from('<II',D,off+8)
    off+=cs
FIXOFF,FIXSIZE=CF
ver,starts_off,imports_off,symbols_off,imports_count,imports_format,symbols_format=struct.unpack_from('<7I',D,FIXOFF)
STARTS=FIXOFF+starts_off
seg_count=struct.unpack_from('<I',D,STARTS)[0]
seg_off=struct.unpack_from('<%dI'%seg_count,D,STARTS+4)
BASE=SEGS[1][1]  # __TEXT vmaddr = image base (0x100000000)

def va_of_fileoff(fo):
    for seg,va,sz,fo0,fs in SEGS:
        if fo0<=fo<fo0+fs: return va+(fo-fo0)
    return None

def walk(verbose=False):
    for si in range(seg_count):
        so=seg_off[si]
        if so==0: continue
        base=STARTS+so
        size,page_size,pointer_format,segment_offset,max_valid,page_count=struct.unpack_from('<IHHQIH',D,base)
        if verbose: print("seg",si,SEGS[si][0],"pf",pointer_format,"pc",page_count, file=sys.stderr)
        for pi in range(page_count):
            ps=struct.unpack_from('<H',D,base+22+pi*2)[0]
            if ps==0xFFFF: continue
            fo=segment_offset+pi*page_size+ps*4
            while fo+8<=len(D):
                raw=struct.unpack_from('<Q',D,fo)[0]
                auth=(raw>>63)&1; bind=(raw>>62)&1; nxt=(raw>>51)&0x7ff
                if bind:
                    yield (va_of_fileoff(fo), None, ('bind',auth))
                else:
                    if auth:
                        target=BASE+(raw & 0xffffffff)  # arm64e auth rebase: target is 32-bit offset
                    else:
                        target=BASE+(raw & ((1<<43)-1))
                        hi=(raw>>43)&0xff
                        if hi: target |= hi<<56
                    yield (va_of_fileoff(fo), target, ('rebase',auth))
                if nxt==0: break
                fo+=nxt*4
if __name__=='__main__':
    targets=set(int(a,0) for a in sys.argv[1:])
    allp=list(walk(verbose=True))
    print("total fixups", len(allp), file=sys.stderr)
    for dva,tgt,info in allp:
        if tgt in targets:
            print("data %x -> fn %x %s"%(dva,tgt,info))
    # sanity: count targets in __text
    c=sum(1 for d,t,i in allp if t and 0x100014000<=t<0x103dc0000)
    print("code targets", c, file=sys.stderr)
