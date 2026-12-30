import sys
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/audio-mix/sub/flow/scripts')
from ann import annotate
def A(va, maxbytes=30000, out=None):
    return '\n'.join(annotate(va, maxbytes, out))
if __name__=='__main__':
    print(A(int(sys.argv[1],16), int(sys.argv[2]) if len(sys.argv)>2 else 30000, sys.argv[3] if len(sys.argv)>3 else None))
