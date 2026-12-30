#!/usr/bin/env python3
"""Simulate the single-multiply fog layer from old-off screenshots + per-frame 120x120 visibility grids.
Class masks reconstructed with the same affine tile->screen map as the canvas compositor (validated: class2 == unchanged
for 100% of its pixels). Pixels hidden/overlaid by halo DOM HUD are kept equal to the old live screenshot (the new
scheme only changes class0, and class1 keeps the identical multiply colour). Sweeps the class0 multiply colour and
reports world/full SSIM, MAE and fog-region deltas vs the old live screenshots."""
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe')
sys.path.insert(0, str(ROOT / 'verification/pixel-baseline'))
import measure_ssim as ms
W = Path(__file__).resolve().parent.parent
OLD = ROOT / 'playback/game-ui/work/w1-fog-fast-default/shots'
REF = ROOT / 'playback/reference'
X0, Y0, X1, Y1 = 340, 100, 1530, 940
specs = json.load(open(W / 'scripts/specs18.json'))
cams = json.load(open(ROOT / 'playback/engine-spec/camera/reference-cameras.json'))['references'][:18]


def masks_for(sp):
    pk = np.fromfile(W / f'tmp/vis-{sp["frame"]}.bin', dtype=np.uint8)
    cl = np.zeros(14400, dtype=np.uint8)
    for t in range(14400):
        cl[t] = (int(pk[t >> 2]) >> ((t & 3) * 2)) & 3
    grid = cl.reshape(120, 120)
    kk = 48.0 * sp['s']; u = sp['u']; v = sp['v']
    px = np.arange(1920, dtype=np.float64) + 0.5; py = np.arange(1080, dtype=np.float64) + 0.5
    A = (px[None, :] - 960) / kk + u
    B = (py[:, None] - 540) / kk + v
    tx = np.floor(A * 0.5 - B).astype(np.int32); ty = np.floor(A * 0.5 + B).astype(np.int32)
    ok = (tx >= 0) & (tx < 120) & (ty >= 0) & (ty < 120)
    cls = np.zeros((1080, 1920), dtype=np.uint8)
    cls[ok] = grid[ty[ok], tx[ok]]
    return cls


def mul8(v, k):
    return np.floor(v.astype(np.float32) * np.array(k, dtype=np.float32) / 255.0 + 0.5).astype(np.uint8)


def build_cache():
    cache = {}
    for i, sp in enumerate(specs, 1):
        ref = ms.load_rgb_1920x1080(str(REF / cams[i - 1]['path']))
        off = ms.load_rgb_1920x1080(str(OLD / f'defaultoff-hd-{i:02d}.png')).astype(np.uint8)
        live = ms.load_rgb_1920x1080(str(OLD / f'defaultlive-hd-{i:02d}.png')).astype(np.uint8)
        cls = masks_for(sp)
        c0 = cls == 0
        is0 = (live[..., 0] == 8) & (live[..., 1] == 4) & (live[..., 2] == 0)
        clean0 = c0 & is0            # class0 actually visible on the map canvas (not hidden by DOM HUD)
        fog = (live != off).any(axis=2)  # pixels the old live fog visibly changed
        cache[i] = dict(ref=ref, off=off, live=live, cls=cls, clean0=clean0, fog=fog)
        print(f'ref{i:02d}: class0 on canvas={int(clean0.sum())} fog-affected px={int(fog.sum())}', flush=True)
    return cache


def summarize(cache, out_for, base=None):
    ws = []; fs = []; mae_l = []; mae_rgb = []; fog_mae = []; fog_max = []; fog_mean = []; froi_mae = []; allmax = []
    per_world = []
    for i, c in cache.items():
        out = out_for(c)
        yref = ms.rgb_to_luma(c['ref']); yout = ms.rgb_to_luma(out); yoff = ms.rgb_to_luma(c['off'])
        w = float(ms.mean_ssim_luma(yref[Y0:Y1, X0:X1], yout[Y0:Y1, X0:X1])); ws.append(w); per_world.append(w)
        fs.append(float(ms.mean_ssim_luma(yref, yout)))
        mae_l.append(float(np.abs(yref[Y0:Y1, X0:X1] - yout[Y0:Y1, X0:X1]).mean()))
        mae_rgb.append(float(np.abs(c['ref'][Y0:Y1, X0:X1].astype(np.float32) - out[Y0:Y1, X0:X1].astype(np.float32)).mean()))
        fog = c['fog']
        fog_mae.append(float(np.abs(c['ref'][fog].astype(np.float32) - out[fog].astype(np.float32)).mean()))
        diff = np.abs(out.astype(np.int16) - c['live'].astype(np.int16)).max(axis=2)
        fog_max.append(int(diff[fog].max())); fog_mean.append(float(diff[fog].mean())); allmax.append(int(diff.max()))
        m = np.zeros_like(fog); m[Y0:Y1, X0:X1] = fog[Y0:Y1, X0:X1]
        froi_mae.append(float(np.abs(c['ref'][m].astype(np.float32) - out[m].astype(np.float32)).mean()))
    r = dict(world=float(np.mean(ws)), full=float(np.mean(fs)), world_min=float(min(ws)), world_max=float(max(ws)),
             mae_luma=float(np.mean(mae_l)), mae_rgb=float(np.mean(mae_rgb)), fog_mae_rgb=float(np.mean(fog_mae)),
             froi_mae_rgb=float(np.mean(froi_mae)), fog_vs_oldlive_max=int(max(fog_max)), fog_vs_oldlive_mean=float(np.mean(fog_mean)),
             max_abs_vs_oldlive=int(max(allmax)), per_world=per_world)
    return r


def pr(name, r, base=None):
    s = f'{name:26s} world={r["world"]:.6f} full={r["full"]:.6f} mae_luma={r["mae_luma"]:.3f} mae_rgb={r["mae_rgb"]:.3f} fog_mae={r["fog_mae_rgb"]:.3f} fogROI_mae={r["froi_mae_rgb"]:.3f} | vs oldlive: fog max={r["fog_vs_oldlive_max"]} mean={r["fog_vs_oldlive_mean"]:.3f} allmax={r["max_abs_vs_oldlive"]}'
    if base: s += f' | dWorld={r["world"]-base["world"]:+.6f} dFull={r["full"]-base["full"]:+.6f} n_world_up={sum(1 for a,b in zip(r["per_world"],base["per_world"]) if a>b)}/18'
    print(s)


def main():
    cache = build_cache()
    base = summarize(cache, lambda c: c['live'])
    pr('OLD defaultlive 19cefd', base)
    offr = summarize(cache, lambda c: c['off']); pr('old OFF baseline', offr)
    sim = lambda k: (lambda c: _apply(c, k))
    rows = []
    cands = [(0, 0, 0), (8, 4, 0), (16, 8, 4), (24, 10, 0), (32, 16, 0), (40, 20, 0), (48, 24, 0), (64, 32, 0), (96, 48, 0), (128, 64, 0), (24, 12, 0), (20, 10, 0), (16, 12, 0), (32, 24, 8), (48, 40, 16), (64, 48, 16), (80, 56, 24)]
    for k in cands:
        r = summarize(cache, sim(k)); pr(f'single k={k}', r, base); r['k'] = k; rows.append(r)
    json.dump(dict(old_live={kk: vv for kk, vv in base.items()}, old_off={kk: vv for kk, vv in offr.items() if kk != 'per_world'},
                   sweep=[{kk: vv for kk, vv in r.items() if kk != 'per_world'} for r in rows]),
              open(W / 'results/simulate-singlepass.json', 'w'), indent=1)


def _apply(c, k):
    out = c['live'].copy()
    out[c['clean0']] = mul8(c['off'][c['clean0']], k)
    return out


if __name__ == '__main__':
    main()
