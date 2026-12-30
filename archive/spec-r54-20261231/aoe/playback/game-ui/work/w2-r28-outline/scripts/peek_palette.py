#!/usr/bin/env python3
import json
p = json.load(open('/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/data/assetpack/layers/palette.json'))
print(list(p.keys()))
print('teamColors', json.dumps(p.get('teamColors'))[:800])
for k in p:
    if 'out' in k.lower():
        print('OUTKEY', k, p[k])
