import sys,re,subprocess
sys.path.insert(0,'/private/tmp/pycam')
from capstone import *
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data=open(BIN,'rb').read()
TEXT_OFF=0x14000; TEXT_VA=0x100014000
md=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
start=int(sys.argv[1],16); n=int(sys.argv[2])
off=TEXT_OFF+start-TEXT_VA
regs={}
out=[]
for ins in md.disasm(data[off:off+n], start):
    m=ins.mnemonic; o=ins.op_str
    if m=='adrp':
        r,imm=o.split(', #'); regs[r.strip()]=int(imm,16)
    elif m=='add' and ', #' in o and o.split(',')[0].strip() in regs:
        r=o.split(',')[0].strip()
        try: regs[r]=regs[r]+int(o.rsplit('#',1)[1],16)
        except: pass
    elif 'ldr' in m and '[' in o and '#0x' in o:
        r=o.split(',')[0].strip(); base=o.split('[')[1].split(',')[0].strip()
        try: off2=int(o.split('#')[-1].replace(']',''),16)
        except: off2=None
        if base in regs and off2 is not None:
            va=regs[base]+off2
            if 0x104000000<=va<0x105000000:
                b=data[va-0x100000000:va-0x100000000+80].split(b'\0')[0]
                if len(b)>=4 and all(32<=c<127 for c in b):
                    out.append((hex(ins.address),hex(va),b.decode()))
for x in out: print(*x,sep=' | ')
