"""Compare reference HUD screenshots' Idle button region with the four IdleVillager faces.
Usage: python3 probe_idle_faces.py [ref_glob ...]
Read-only measurement; used only to record which face the reference shows (not used to fit anything).
"""
from PIL import Image
import glob, os, sys, json

ROOT = '/Users/yangjunmin/dsh-workspaces/aoe'
mats = os.path.join(ROOT, 'playback/ui/extracted/materials/')
names = ['Normal', 'Hover', 'Active', 'Disabled']
faces = {k: Image.open(mats + f'IdleVillager{k}.png').convert('RGBA') for k in names}

pats = sys.argv[1:] or [os.path.join(ROOT, 'playback/reference/evidence/*.png')]
out = []
for pat in pats:
    for r in sorted(glob.glob(pat)):
        try:
            im = Image.open(r).convert('RGB')
        except Exception:
            continue
        if im.size != (1920, 1080):
            continue
        crop = im.crop((523, 11, 558, 46))
        im2 = crop.load()
        scores = {}
        for k in names:
            f = faces[k].resize((35, 35))
            fg = f.load()
            s = 0
            n = 0
            for y in range(35):
                for x in range(35):
                    r1, g1, b1, a1 = fg[x, y]
                    if a1 < 128:
                        continue
                    r2, g2, b2 = im2[x, y]
                    s += abs(r1 - r2) + abs(g1 - g2) + abs(b1 - b2)
                    n += 1
            scores[k] = round(s / max(n, 1), 1)
        best = min(scores, key=scores.get)
        out.append({'file': os.path.basename(r), 'scores': scores, 'best': best})
print(json.dumps(out, ensure_ascii=False, indent=1))
