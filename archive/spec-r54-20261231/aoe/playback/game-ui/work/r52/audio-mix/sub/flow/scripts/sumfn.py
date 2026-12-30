import sys
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/audio-mix/sub/flow/scripts')
from lib import *
def sm(fs, show_calls=True):
    from fninfo import fn_summary
    s=fn_summary(fs)
    calls=', '.join(hex(c) for c in s['calls'])
    print(f"{fs:#x} size={s['size']:#x} insns={s['insns']}")
    if s['strs']: print("  strs:", ' | '.join(s['strs'])[:1200])
    if show_calls: print("  calls:", calls[:1500])
if __name__=='__main__':
    for a in sys.argv[1:]: sm(int(a,16))
