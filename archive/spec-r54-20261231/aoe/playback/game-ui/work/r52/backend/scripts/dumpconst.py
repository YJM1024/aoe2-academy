import sys,struct
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/spec-flow/scripts')
from lib import read
for a in sys.argv[1:]:
    va=int(a,0)
    b=read(va, 0x108)
    print("== %#x"%va)
    for i in range(0,0x50,16):
        print("  +%02x %s"%(i, b[i:i+16].hex(' ')))
