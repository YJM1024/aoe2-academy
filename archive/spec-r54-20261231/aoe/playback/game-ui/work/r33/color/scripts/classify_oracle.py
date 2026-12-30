# R33-COL: run the ORIGINAL terrain-class function 0x102fb05c4 on the replay map bytes (120x120).
# Cell struct: stride 64, terrainType byte at +0x14. Struct: +0x08 cell ptr, +0x30 width, +0x34 height.
# Output: out/terrain-class.json  {W,H,cls:[...]}  (values as returned by the original code, 0..16)
import sys, json, struct; sys.path.insert(0,'/private/tmp/pycam')
from unicorn import *; from unicorn.arm64_const import *
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data=open(BIN,'rb').read(); TEXT_OFF=0x14000; TEXT_VA=0x100014000
m=json.load(open('/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/data/map.json'))
W,H=m['width'],m['height']; tt=m['initial']['terrainType']
BASE=0x30000000; RET=BASE+0x500
mu=Uc(UC_ARCH_ARM64, UC_MODE_ARM)
mu.mem_map(0x102fb0000,0x10000); o=TEXT_OFF+(0x102fb0000-TEXT_VA); mu.mem_write(0x102fb0000, data[o:o+0x10000])
mu.mem_map(BASE,0x400000)
OBJ=BASE+0x1000; CELLS=BASE+0x20000; STK=BASE+0x3f0000
mu.mem_write(OBJ+8, struct.pack('<Q', CELLS)); mu.mem_write(OBJ+0x30, struct.pack('<i', W)); mu.mem_write(OBJ+0x34, struct.pack('<i', H))
for i,t in enumerate(tt): mu.mem_write(CELLS+i*64+0x14, bytes([t & 0xff]))
mu.reg_write(UC_ARM64_REG_SP, STK); mu.reg_write(UC_ARM64_REG_LR, RET)
cls=[]
for y in range(H):
    for x in range(W):
        mu.reg_write(UC_ARM64_REG_X0, OBJ); mu.reg_write(UC_ARM64_REG_W1, x); mu.reg_write(UC_ARM64_REG_W2, y)
        mu.emu_start(0x102fb05c4, RET)
        cls.append(mu.reg_read(UC_ARM64_REG_W0))
json.dump({'W':W,'H':H,'cls':cls,'note':'classifier 0x102fb05c4 over data/map.json initial.terrainType'}, open('out/terrain-class.json','w'))
from collections import Counter
print(Counter(cls))
print(Counter(tt).most_common())
for t in sorted(set(tt)):
    sub=[cls[i] for i in range(W*H) if tt[i]==t]
    print('img terrainType',t,'->',Counter(sub).most_common(8))
