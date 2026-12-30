import json, sys
import numpy as np
D = '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r46/bgm-mix/'
g = json.load(open(D + 'results/r46-window-gain.json'))
n = json.load(open(D + 'results/r46-window-ncc.json'))
print('gain keys', list(g.keys()), 'ncc keys', list(n.keys()))
for s in g['segments']:
    w = s['windows']
    gs = np.array([x['g_db'] for x in w])
    le = np.array([x['local_expl'] for x in w])
    print(s['key'], 'n', len(w), 'gain q10/50/90', np.percentile(gs, [10, 50, 90]).round(2), 'local_expl med', round(float(np.median(le)), 3))
for s in n['segments']:
    print('ncc seg', s['key'], list(s.keys()))
    w = s.get('windows') or s.get('rows') or []
    print(' sample', w[:2])
