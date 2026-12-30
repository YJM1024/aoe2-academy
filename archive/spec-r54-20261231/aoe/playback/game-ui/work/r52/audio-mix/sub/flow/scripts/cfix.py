import sys, struct
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r50/audio-musicstate/scripts')
import cfixlib
PTRS=cfixlib.load()
def ptr(va):
    return PTRS.get(va)
