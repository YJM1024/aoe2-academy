#!/usr/bin/env python3
import sys,struct,pickle,re
sys.path.insert(0,'.')
import aoe,ui
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_LITTLE_ENDIAN
d=aoe.data()
def cstr(va):
    i=va-aoe.BASE; e=d.find(b'\0',i); return d[i:e].decode('utf8','replace')
targets={}
for nm in [b'VideoWebM',b'videoQuad',b'VideoSubtitleElement',b'Video_ps',b'Video_vs',b'HUDIcons',b'HUDOverlayWires',b'HUDTerrainWires',b'HUDStatusBars',b'MouseIcon',b'widgetui',b'mdsf_font',b'mdsf_font_multiple',b'font_ps',b'font_vs']:
    i=d.find(nm)
    if i>=0: targets[aoe.BASE+i]=nm.decode()
pages={v&~0xfff for v in targets}
md=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
code=d[0:0x47d8000]; base=aoe.BASE
found={}
for ins in md.disasm(code, base):
    if ins.mnemonic=='adrp':
        try: v=int(ins.op_str.split(',')[1].replace('#',''),0)
        except: continue
        if v in pages:
            reg=ins.op_str.split(',')[0]
            nxt=list(md.disasm(code[ins.address-base+4:ins.address-base+28], ins.address+4))
            for x in nxt[:5]:
                for k,nm in targets.items():
                    if k&~0xfff==v and x.mnemonic=='add' and x.op_str.startswith(reg+', '+reg+', #0x%x'%(k&0xfff)):
                        found.setdefault(k,[]).append(x.address)
for k,nm in targets.items():
    r=found.get(k,[])
    print(hex(k),nm,[hex(x) for x in r[:12]],'fns',sorted(set(hex(ui.fstart(x)) for x in r)))
