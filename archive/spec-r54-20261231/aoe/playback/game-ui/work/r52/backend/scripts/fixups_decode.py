import struct, sys
B="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
D=open(B,'rb').read()
def segs():
    ncmds=struct.unpack_from('<I',D,16)[0]; off=32; out=[]
    for _ in range(ncmds):
        cmd,cs=struct.unpack_from('<II',D,off)
        if cmd==0x19:
            seg=D[off+8:off+24].split(b'\0')[0].decode()
            va,sz,fo,fs=struct.unpack_from('<QQQQ',D,off+24)
            out.append((seg,va,sz,fo,fs))
        off+=cs
    return out
SEGS=segs()
def va2off(va):
    for seg,va0,sz,fo,fs in SEGS:
        if seg=='__PAGEZERO': continue
        if va0<=va<va0+fs: return fo+(va-va0)
    return None
def off2va(off):
    for seg,va0,sz,fo,fs in SEGS:
        if seg=='__PAGEZERO': continue
        if fo<=off<fo+fs: return va0+(off-fo),seg
    return None,None
# locate LC_DYLD_CHAINED_FIXUPS linkedit data
def linkfix():
    ncmds=struct.unpack_from('<I',D,16)[0]; off=32
    for _ in range(ncmds):
        cmd,cs=struct.unpack_from('<II',D,off)
        if cmd==0x80000034:
            dataoff,datasize=struct.unpack_from('<II',D,off+8)
            return dataoff,datasize
        off+=cs
    return None
def decode_all():
    dataoff,datasize=linkfix()
    base=dataoff
    ver,starts_off,imports_off,symbols_off,imports_count,imports_format,symbols_format=struct.unpack_from('<IIIIIII',D,base)
    starts=base+starts_off
    seg_count=struct.unpack_from('<I',D,starts)[0]
    seg_off=[struct.unpack_from('<I',D,starts+4+4*i)[0] for i in range(seg_count)]
    ptrs={}
    for si,so in enumerate(seg_off):
        if so==0: continue
        sb=starts+so
        size,page_size,pointer_format,segment_offset,max_valid,page_count=struct.unpack_from('<IHHQIH',D,sb)
        segname,va0,sz,fo,fs=SEGS[si]
        for pi in range(page_count):
            ps=struct.unpack_from('<H',D,sb+22+2*pi)[0]
            if ps==0xFFFF: continue
            # page_start: low 15 bits offset, high bit multi
            page_off=sb+22+2*pi
            off_in_page=ps & 0x7fff
            if ps & 0x8000:
                # multi: use dyld_chained_starts_in_segment overload: offset to 16-bit entries after the array
                idx=page_off+4*(pi)  # n/a: dyld uses starts_in_segment->page_start[page_count] ... complicated
                pass
            p=segment_offset + pi*page_size + off_in_page  # absolute file offset
            while True:
                off64=p
                if p >= fo+fs: break
                w=struct.unpack_from('<Q',D,off64)[0]
                ptrs[va0+(p-fo)]=w
                nxt=(w>>51)&0xFFF
                if nxt==0: break
                p+=nxt*4
    return ptrs,pointer_format
if __name__=='__main__':
    ptrs,pf=decode_all()
    print("decoded",len(ptrs),"ptrs format",pf)
    import pickle
    pickle.dump(ptrs,open('/tmp/_fixups.pkl','wb'))
