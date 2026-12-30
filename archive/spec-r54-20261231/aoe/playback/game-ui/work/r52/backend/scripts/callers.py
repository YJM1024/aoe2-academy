import sys
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/spec-flow/scripts')
from lib import find_bl_callers
import macho
for a in sys.argv[1:]:
    t=int(a,0); r=find_bl_callers(t)
    print("%#x callers: %s"%(t, ", ".join("%#x(fn %#x)"%(x, macho.func_containing(x)[0]) for x in r[:20])))
