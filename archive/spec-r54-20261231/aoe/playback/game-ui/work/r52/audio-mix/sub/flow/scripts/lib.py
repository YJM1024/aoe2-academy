import sys, struct, bisect
sys.path.insert(0,'/private/tmp/pycam')
import capstone
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data=open(BIN,'rb').read()
BASE=0x100000000
md=capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
md.detail=True

# ---- code ranges from LC_FUNCTION_STARTS ----
def parse_func_starts():
    ncmds,=struct.unpack_from('<I',data,16); off=32
    fs=None; segs=[]
    for _ in range(ncmds):
        cmd,cmdsize=struct.unpack_from('<II',data,off)
        if cmd==0x26:  # LC_FUNCTION_STARTS
            doff,dsize=struct.unpack_from('<II',data,off+8); fs=(doff,dsize)
        if cmd==0x19:  # LC_SEGMENT_64
            name=data[off+8:off+24].rstrip(b'\0').decode()
            vmaddr,vmsize,fileoff,filesize=struct.unpack_from('<QQQQ',data,off+24)
            prot=struct.unpack_from('<I',data,off+60)[0]
            segs.append((name,vmaddr,vmsize,fileoff,filesize,prot))
        off+=cmdsize
    starts=[]
    if fs:
        doff,dsize=fs; p=doff; end=doff+dsize
        cur=segs[0][1]
        # text segment base: __TEXT vmaddr = BASE
        while p<end:
            v,=struct.unpack_from('<B',data,p); p+=1
            if v==0: break
            cur+=v
            starts.append(cur)
        # uleb128 
        p=doff; cur=segs[0][1]; starts=[]
        while p<end:
            b=data[p]; p+=1
            if b==0: break
            val=b&0x7f; shift=7
            while b&0x80:
                b=data[p]; p+=1
                val|=(b&0x7f)<<shift; shift+=7
            cur+=val
            starts.append(cur+BASE)
    return starts,segs
FUNC_STARTS,SEGS=parse_func_starts()
def func_start_for(va):
    i=bisect.bisect_right(FUNC_STARTS,va)-1
    return FUNC_STARTS[i] if i>=0 else None
def seg_for(va):
    for s in SEGS:
        if s[1]<=va<s[1]+s[2]:
            return s
    return None
def read(va,n):
    s=seg_for(va)
    if not s: return b''
    fo=s[3]+(va-s[1]); return data[fo:fo+n]
def cstr(va,maxlen=300):
    b=read(va,maxlen); return b.split(b'\0')[0].decode('latin1')
def disasm(va,count=200,end=None):
    code=read(va,count*4)
    out=[]
    for i in md.disasm(code,va):
        out.append(i)
        if end and i.address>=end: break
        if len(out)>=count: break
    return out
def disasm_func(va,maxbytes=20000):
    fs=func_start_for(va)
    # find next start
    i=bisect.bisect_right(FUNC_STARTS,fs)
    end=FUNC_STARTS[i] if i<len(FUNC_STARTS) else fs+maxbytes
    if end-fs>maxbytes: end=fs+maxbytes
    code=read(fs,end-fs)
    return list(md.disasm(code,fs))

def find_adrp_add_xrefs(target_va):
    """Find all adrp+add instructions that compute target_va. Returns list of (insn_va, func_start)."""
    # We scan text segment for adrp; compute page; then scan next few instructions for add.
    text=read(0x100000000,0)
    hits=[]
    # build over all code: iterate bytes at 4-aligned
    tseg=seg_for(target_va)
    # Scan all executable segments
    for name,vmaddr,vmsize,fileoff,filesize,prot in SEGS:
        if not (prot & 4): continue
        start=fileoff; end=fileoff+filesize
        # use capstone fast pass for adrp only is costly; manual decode of adrp/add
        page=target_va & ~0xfff
        # brute every 4 bytes
        for o in range(start,end-4,4):
            w,=struct.unpack_from('<I',data,o)
            # adrp: 1xx10000
            if (w & 0x9f000000)==0x90000000:
                immlo=(w>>29)&3; immhi=(w>>5)&0x7ffff
                imm=(immhi<<2)|immlo
                if imm&(1<<20): imm-=1<<21
                pc=BASE+o
                tgt=(pc & ~0xfff)+(imm<<12)
                if tgt==page or abs(tgt-page)<=0xfff:
                    # look at next 1-6 insns for add with this rd
                    rd=w&0x1f
                    # next 8 insns
                    for k in range(1,10):
                        o2=o+4*k
                        if o2>=end: break
                        w2,=struct.unpack_from('<I',data,o2)
                        # add (immediate) 64-bit: 100100010x
                        if (w2 & 0xff800000)==0x91000000:
                            rn=w2&0x1f
                            if rn==rd:
                                imm2=(w2>>10)&0xfff
                                shift=(w2>>22)&3
                                if shift==1: imm2<<=12
                                val=(tgt+imm2)&0xffffffffffffffff
                                if val==target_va:
                                    hits.append((BASE+o2,func_start_for(BASE+o2),BASE+o))
    return hits

def bl_callers(target_va, limit=200):
    """scan all executable segments for BL/B target."""
    res=[]
    for name,vmaddr,vmsize,fileoff,filesize,prot in SEGS:
        if not (prot & 4): continue
        for o in range(fileoff, fileoff+filesize-4, 4):
            w,=struct.unpack_from('<I',data,o)
            if (w & 0xfc000000)==0x94000000 or (w & 0xfc000000)==0x14000000:
                imm=w & 0x3ffffff
                if imm & (1<<25): imm-=1<<26
                pc=BASE+o
                if pc+imm*4==target_va:
                    res.append((pc, func_start_for(pc)))
                    if len(res)>=limit: return res
    return res
