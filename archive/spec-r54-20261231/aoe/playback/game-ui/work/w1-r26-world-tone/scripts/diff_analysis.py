import json, numpy as np
from PIL import Image

W = 'playback/game-ui/work/w1-r26-world-tone'
R25 = 'playback/game-ui/work/w1-r25-world'
SL = (slice(100, 940), slice(340, 1530))

def rgb(p): return np.asarray(Image.open(p).convert('RGB'), dtype=np.int16)

lut = json.load(open(W + '/analysis/lut-r25.json'))
L = np.stack([np.array(lut[c]) for c in 'RGB'])  # 3x256

rows = []
for i in range(1, 19):
    f = rgb(f'{W}/shots/filter/filter-hd-{i:02d}.png')
    b = rgb(f'{W}/shots/base/base-hd-{i:02d}.png')
    a = rgb(f'{R25}/shots/wtone2-hd-{i:02d}.png')
    if i in (4, 6):
        a = rgb(f'{R25}/shots/wtone2b-hd-{i:02d}.png')
    d = np.abs(f - a)
    nz = (d.max(-1) > 0)
    # ROI stats
    roi = d[SL]
    # guard rule per pixel (source = base shot)
    g = b.max(-1) <= 10
    rec = dict(i=i, n_px_diff_any=int(nz.sum()), n_px_diff_roi=int((roi.max(-1) > 0).sum()), max_diff=int(d.max()),
               roi_max=int(roi.max()), mean_abs_roi=float(roi.mean()))
    # filter vs base: expected LUT mapping on non-guard pixels
    exp = np.stack([L[c][b[..., c]] for c in range(3)], -1)  # int expected (unbiased)
    # compare f vs exp on non-guard
    ng = ~g
    dd = f - exp
    rec['nonguard_px'] = int(ng.sum()); rec['nonguard_mean_diff'] = float(np.abs(dd[ng]).mean()) if ng.any() else 0
    rec['nonguard_exact_frac'] = float((dd[ng] == 0).mean()) if ng.any() else 1
    rec['nonguard_max_diff'] = int(np.abs(dd[ng]).max()) if ng.any() else 0
    gd = np.abs(f - b)[g]
    rec['guard_px'] = int(g.sum()); rec['guard_changed_px'] = int((gd.max(-1) > 0).sum()); rec['guard_max_diff'] = int(gd.max()) if g.any() else 0
    # where guard changed: list coords
    if rec['guard_changed_px']:
        ch = (np.abs(f - b).max(-1) > 0) & g
        ys, xs = np.nonzero(ch)
        rec['guard_changed_sample'] = [[int(y), int(x), b[y, x].tolist(), f[y, x].tolist()] for y, x in list(zip(ys, xs))[:8]]
    rows.append(rec)
    print(i, rec['n_px_diff_roi'], rec['roi_max'], rec['nonguard_exact_frac'], rec['nonguard_max_diff'], rec['guard_changed_px'], rec['guard_max_diff'], rec.get('guard_changed_sample'))

json.dump(rows, open(W + '/analysis/filter_vs_r25_diff.json', 'w'), indent=1)
print('total')
print('pixels differing filter vs R25 corrected wtone2: frames any =', sum(r['n_px_diff_any'] > 0 for r in rows), '/18',
      'ROI max per-frame =', max(r['roi_max'] for r in rows))
