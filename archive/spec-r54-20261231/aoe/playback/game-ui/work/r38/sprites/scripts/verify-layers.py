# R38-SP: verify for every app-served base sprite meta that the raw full-resolution player/shadow PNGs exist,
# are L (8-bit grey), and have exactly the page w x h the app meta declares.
import json, glob, os, struct, sys
base = '/Users/yangjunmin/dsh-workspaces/aoe/playback'
app = base + '/game-ui/data/assetpack'
raw = base + '/assetpack'
def png(path):
    b = open(path, 'rb').read(33)
    assert b[:8] == b'\x89PNG\r\n\x1a\n', path
    w, h = struct.unpack('>II', b[16:24]); depth, ct = b[24], b[25]
    return w, h, depth, ct
ok = 0; miss = []; bad = []; liteSlot = 0; baseSlots = 0; noMeta = 0
for f in sorted(glob.glob(app + '/sprite-*.json')):
    j = json.load(open(f)); sid = os.path.basename(f)[7:-5]
    if j.get('lite'): liteSlot += 1; continue
    baseSlots += 1
    if len(j['pages']) != 1: bad.append((sid, 'multipage', len(j['pages']))); continue
    p = j['pages'][0]
    if not (p.get('player') and p.get('shadow')): bad.append((sid, 'no paths')); continue
    for role in ('player', 'shadow'):
        fp = raw + '/' + p[role]
        if not os.path.exists(fp): miss.append((sid, role)); continue
        w, h, depth, ct = png(fp)
        if w != p['w'] or h != p['h'] or depth != 8 or ct != 0: bad.append((sid, role, w, h, p['w'], p['h'], depth, ct))
    ok += 1
print(json.dumps({'appMetaFiles': len(glob.glob(app + '/sprite-*.json')), 'baseSlots': baseSlots, 'liteTagged': liteSlot,
  'baseSlotsWithRawLayers': ok, 'missing': miss[:10], 'missingCount': len(miss), 'bad': bad[:10], 'badCount': len(bad)}, ensure_ascii=False))
