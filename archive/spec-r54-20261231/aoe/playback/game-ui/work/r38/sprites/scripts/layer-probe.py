import sys, glob, os, json
sys.path.insert(0, '/Users/yangjunmin/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/lib/python3.12/site-packages')
from PIL import Image
base = '/Users/yangjunmin/dsh-workspaces/aoe/playback'
for f in sorted(glob.glob(base + '/game-ui/data/assetpack/layers/10/*'))[:4]:
    im = Image.open(f); print(os.path.basename(f), im.size, im.mode)
j = json.load(open(base + '/game-ui/data/assetpack/sprite-10.json'))
print('raw page w/h', j['pages'][0]['w'], j['pages'][0]['h'])
r = json.load(open(base + '/assetpack/sprites/10/meta.json'))
print('raw meta page', r['pages'][0]['width'], r['pages'][0]['height'], r['cell'])
# lite pack pages for base-used slots?
for sid in ['10']:
    for f in sorted(glob.glob(base + '/renderpack/layers-lite-mask/%s/*' % sid))[:3]:
        im = Image.open(f); print('renderpack', os.path.basename(f), im.size, im.mode)
