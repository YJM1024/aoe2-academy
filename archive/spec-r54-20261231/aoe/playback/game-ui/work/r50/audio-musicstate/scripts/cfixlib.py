"""Decode dyld chained-fixup pointers of the Mac AoE2DE binary. Returns dict: file_offset -> target VA, and target->[(loc_va, raw)]."""
import struct
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data=open(BIN,'rb').read()
def load():
    ncmds,=struct.unpack_from('<I',data,16); off=32; fix_off=None
    for _ in range(ncmds):
        cmd,cmdsize=struct.unpack_from('<II',data,off)
        if cmd==0x80000034: fix_off,fix_size=struct.unpack_from('<II',data,off+8)
        off+=cmdsize
    hdr=struct.unpack_from('<7I',data,fix_off); ver,starts_off,imports_off,symbols_off,ic,ifmt,sfmt=hdr
    p=fix_off+starts_off
    segs_count,=struct.unpack_from('<I',data,p); p+=4
    starts=struct.unpack_from('<%dI'%segs_count,data,p)
    ptrs={}
    for s_off in starts:
        if s_off==0: continue
        q=fix_off+starts_off+s_off
        size,page_size,pointer_format,segment_offset,max_valid_pointer,page_count=struct.unpack_from('<IHHQIH',data,q)
        page_start=struct.unpack_from('<%dH'%page_count,data,q+22)
        for pi,ps in enumerate(page_start):
            if ps==0xFFFF: continue
            i=ps
            while True:
                loc=segment_offset+pi*page_size+i
                w,=struct.unpack_from('<Q',data,loc)
                bind=(w>>63)&1; nxt=(w>>51)&0xFFF
                if not bind:
                    tgt=(w & 0xFFFFFFFFF)
                    va=tgt if tgt>=0x100000000 else tgt+0x100000000
                    ptrs[0x100000000+loc]=va
                if nxt==0: break
                i+=nxt*4
    return ptrs
if __name__=='__main__':
    ptrs=load()
    print(len(ptrs))
