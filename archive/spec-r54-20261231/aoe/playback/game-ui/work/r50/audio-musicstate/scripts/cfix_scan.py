#!/usr/bin/env python3
"""Resolve dyld chained-fixup rebase pointers in a Mach-O arm64 binary and report pointer locations for target VAs."""
import sys, struct
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data=open(BIN,'rb').read()
magic,=struct.unpack_from('<I',data,0)
ncmds,=struct.unpack_from('<I',data,16)
off=32
TEXT_VA=0x100000000
fix_off=None; fix_size=None
segs=[]
for _ in range(ncmds):
    cmd,cmdsize=struct.unpack_from('<II',data,off)
    if cmd==0x80000034:  # LC_DYLD_CHAINED_FIXUPS
        fix_off,fix_size=struct.unpack_from('<II',data,off+8)
    if cmd==0x19:  # LC_SEGMENT_64
        segname=data[off+8:off+24].rstrip(b'\0').decode()
        vmaddr,=struct.unpack_from('<Q',data,off+24)
        vmsize,=struct.unpack_from('<Q',data,off+32)
        fileoff,=struct.unpack_from('<Q',data,off+40)
        filesize,=struct.unpack_from('<Q',data,off+48)
        segs.append((segname,vmaddr,fileoff,filesize))
    off+=cmdsize
print('fixups at',fix_off,fix_size,'segs',segs[:4])
if fix_off is None: sys.exit()
hdr=struct.unpack_from('<7I',data,fix_off)
ver,starts_off,imports_off,symbols_off,imports_count,imports_format,symbols_format=hdr
print('hdr',hdr)
p=fix_off+starts_off
segs_count,=struct.unpack_from('<I',data,p); p+=4
starts=[]
for i in range(segs_count):
    s_off,=struct.unpack_from('<I',data,p); p+=4
    starts.append(s_off)
ptr={}
for s_off in starts:
    if s_off==0: continue
    q=fix_off+starts_off+s_off
    size,page_size,pointer_format,segment_offset,max_valid_pointer,page_count=struct.unpack_from('<IHHQIH',data,q)
    page_start=struct.unpack_from('<%dH'%page_count,data,q+22)
    print('seg',size,page_size,pointer_format,hex(segment_offset),page_count)
    for pi,ps in enumerate(page_start):
        if ps==0xFFFF: continue
        i=ps
        while True:
            loc=segment_offset+pi*page_size+i
            w,=struct.unpack_from('<Q',data,loc)
            if pointer_format==6:  # DYLD_CHAINED_PTR_64_OFFSET
                tgt=w & 0xFFFFFFFFF
                nxt=(w>>51)&0xFFF
                ptr[loc]=tgt
                if nxt==0: break
                i+=nxt*4
            elif pointer_format==2:  # DYLD_CHAINED_PTR_64
                bind=(w>>63)&1
                if not bind:
                    tgt=(w & 0xFFFFFFFFF)  # 36 bits
                    if (w>>51)&0xFFF != 0:
                        pass
                    ptr[loc]=tgt  # vmaddr relative already 0x100...
                nxt=(w>>51)&0xFFF
                if nxt==0: break
                i+=nxt*4
            else:
                # arm64e: 8-byte: auth bit 63, bind 62, next 51..61 (11 bits), target 0..35 (when auth) or 0..35
                bind=(w>>62)&1
                auth=(w>>63)&1
                nxt=(w>>51)&0x7FF
                if not bind:
                    tgt=(w & 0xFFFFFFFFF)
                    if not auth and pointer_format==1:
                        # arm64e plain: target 0..63? use 36 bits too
                        pass
                    ptr[loc]=tgt
                if nxt==0: break
                i+=nxt*4
targets={int(a,0):[] for a in sys.argv[1:]}
for loc,t in ptr.items():
    va = t if t >= TEXT_VA else (t + TEXT_VA)
    if va in targets: targets[va].append(loc)
for k,v in targets.items():
    print(hex(k),'pointer refs at file offsets:',[hex(x) for x in v[:20]],'n=',len(v))
