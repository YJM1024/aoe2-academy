import sys, struct, bisect
sys.path.insert(0,'/private/tmp/pycam')
import capstone
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data=open(BIN,'rb').read()
BASE=0x100000000
md=capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
md.detail=True
def parse_func_starts():
    ncmds,=struct.unpack_from('<I',data,16); off=32
    fs=None; segs=[]
    for _ in range(ncmds):
        cmd,cmdsize=struct.unpack_from('<II',data,off)
        if cmd==0x26:
            doff,dsize=struct.unpack_from('<II',data,off+8); fs=(doff,dsize)
        if cmd==0x19:
            name=data[off+8:off+24].rstrip(b'\0').decode()
            vmaddr,vmsize,fileoff,filesize=struct.unpack_from('<QQQQ',data,off+24)
            prot=struct.unpack_from('<I',data,off+60)[0]
            segs.append((name,vmaddr,vmsize,fileoff,filesize,prot))
        off+=cmdsize
    starts=[]
    if fs:
        doff,dsize=fs; p=doff; end=doff+dsize
        cur=segs[0][1]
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
def func_end_for(va):
    fs=func_start_for(va)
    i=bisect.bisect_right(FUNC_STARTS,fs)
    return FUNC_STARTS[i] if i<len(FUNC_STARTS) else fs+0x400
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
    b=read(va,maxlen)
    if not b: return None
    try: return b.split(b'\0')[0].decode('utf-8')
    except: return b.split(b'\0')[0].decode('latin1')
def disasm_func(va,maxbytes=80000):
    fs=func_start_for(va)
    end=func_end_for(va)
    if end-fs>maxbytes: end=fs+maxbytes
    code=read(fs,end-fs)
    return list(md.disasm(code,fs))
def fmt(ins):
    return "%08x: %-8s %s"%(ins.address,ins.mnemonic,ins.op_str)
