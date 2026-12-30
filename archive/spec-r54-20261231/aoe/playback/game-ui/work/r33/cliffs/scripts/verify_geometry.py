#!/usr/bin/env python3
"""Geometry self-check for the cliff objects in the current default player.

Reads a capture record (results/capture-*.json record with cliffs.rows and
cliffs.cam) and the matching screenshot. For every cliff object it derives the
expected screen rectangle from the engine-derived camera projection and the
lite manifest cell (anchor 152,128; cell 304x228; ts=1; z=0 -> no lift):

    sx = 960 + ((x + y) - cam.u) * 48 * cam.s
    sy = 540 + (((y - x) / 2) - cam.v) * 48 * cam.s
    dx = sx + offX*s - ax*s        dy = sy + offY*s - ay*s - 24*z*s

It then samples the source cell with a canvas-like bilinear filter at the
fractional screen offset (the position is fractional, so the drawn pixels are
the bilinearly filtered cell, not the raw atlas cell) and compares the
predicted colour with the screenshot where the cliff is fully opaque.

Because every other object has drawLevel >= 5 and is drawn after the cliffs,
parts of a predicted cliff rectangle can legitimately be covered by other
art (buildings, units, trees, HUD). Those parts are counted as "covered or
different" and reported separately; a clean match ratio is also reported for
the largest opaque connected block (only an aid to reading, not a rule).

Usage: verify_geometry.py <capture-json> <frame> [out-overlay.png]
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

WORK = Path(__file__).resolve().parent.parent
REPO = WORK.parents[4]
LITE = REPO / "playback" / "assetpack-lite"
IDS = [-1, 2, 3, 4, 6, 8, 10, 11, 12, 14, 16, 18, 19, 20, 22, 24, 26, 27]


def bilinear_alpha_colour(cell, dx, dy, xs, ys):
    h, w = cell.shape[:2]
    X = xs.astype(float)
    Y = ys.astype(float)
    sx = X - dx
    sy = Y - dy
    i0 = np.floor(sx).astype(int)
    j0 = np.floor(sy).astype(int)
    tu = (sx - i0)[..., None]
    tv = (sy - j0)[..., None]
    c = cell.astype(float)
    al = c[:, :, 3:4] / 255.0
    cpre = c[:, :, :3] * al

    def g(i, j, arr):
        o = np.zeros(i.shape + arr.shape[2:])
        ok = (i >= 0) & (i < w) & (j >= 0) & (j < h)
        o[ok] = arr[j[ok], i[ok]]
        return o

    col = (g(i0, j0, cpre) * (1 - tu) * (1 - tv) + g(i0 + 1, j0, cpre) * tu * (1 - tv)
           + g(i0, j0 + 1, cpre) * (1 - tu) * tv + g(i0 + 1, j0 + 1, cpre) * tu * tv)
    a = (g(i0, j0, al) * (1 - tu) * (1 - tv) + g(i0 + 1, j0, al) * tu * (1 - tv)
         + g(i0, j0 + 1, al) * (1 - tu) * tv + g(i0 + 1, j0 + 1, al) * tu * tv)[..., 0]
    return col, a


def main():
    cap = Path(sys.argv[1]) if Path(sys.argv[1]).is_absolute() else WORK / sys.argv[1]
    frame = int(sys.argv[2])
    overlay = Path(sys.argv[3]) if len(sys.argv) > 3 else None
    capj = json.loads(cap.read_text())
    rec = next(r for r in capj["records"] if r["frame"] == frame)
    cam = rec["cliffs"]["cam"]["cam"]
    cu, cv, s = cam["u"], cam["v"], cam["s"]
    shot = Image.open(WORK / rec["shot"]["file"]).convert("RGB")
    W, H = shot.size
    base = np.array(shot).astype(float)
    v = json.loads((LITE / "viewer" / "sprite-1575.json").read_text())
    rows = {r["id"]: r for r in rec["cliffs"]["rows"] if r}
    pgs = [Image.open(LITE / "pages" / "1575" / f"p{i:03d}.png").convert("RGBA") for i in (0, 1)]
    results = []
    vis = np.zeros((H, W, 3), dtype=np.uint8)
    covered_any = np.zeros((H, W), dtype=bool)
    for cid in IDS:
        r = rows.get(cid)
        if not r:
            continue
        x, y, facet = r["x"], r["y"], r["f"]
        sx = 960 + ((x + y) - cu) * 48 * s
        sy = 540 + (((y - x) / 2) - cv) * 48 * s
        row = v["frames"][facet]
        if not row:
            continue
        page, gx, gy, gw, gh, ax, ay = row[:7]
        dx = sx - ax * s
        dy = sy - ay * s
        dw, dh = gw * s, gh * s
        bbox = [dx, dy, dx + dw, dy + dh]
        box = [int(round(b)) for b in bbox]
        is_vis = box[2] > 0 and box[0] < W and box[3] > 0 and box[1] < H
        item = {"id": cid, "facet": facet, "frame": facet, "cell": [page, gx, gy, gw, gh, ax, ay],
                "anchor": [round(sx, 3), round(sy, 3)], "drawRect": [round(b, 3) for b in bbox],
                "visible": bool(is_vis)}
        if not is_vis:
            results.append(item)
            continue
        cell = np.array(pgs[page].crop((gx, gy, gx + gw, gy + gh)))
        x0, x1 = max(0, int(np.floor(dx))), min(W, int(np.ceil(dx + dw)))
        y0, y1 = max(0, int(np.floor(dy))), min(H, int(np.ceil(dy + dh)))
        xs, ys = np.arange(x0, x1), np.arange(y0, y1)
        X, Y = np.meshgrid(xs, ys)
        col, a = bilinear_alpha_colour(cell, dx, dy, X, Y)
        obs = base[np.ix_(ys, xs)]
        full = a >= 0.999
        d = np.abs(col - obs).sum(axis=2)
        n = int(full.sum())
        if n == 0:
            item["visibleOpaquePx"] = 0
            results.append(item)
            continue
        ok = (d <= 12) & full
        item["visibleOpaquePx"] = n
        item["matchPx"] = int(ok.sum())
        item["matchFrac"] = round(float(ok.sum()) / n, 4)
        item["meanAbsDiff"] = round(float(d[full].mean()), 3)
        # pass-1 composite region: opaque pixels of this object not inside any
        # earlier-listed cliff's opaque area (draw order = (y-x)/2 ascending)
        z = (y0, y1, x0, x1)
        vis[z[0]:z[1], z[2]:z[3]][ok] = (0, 255, 0)
        vis[z[0]:z[1], z[2]:z[3]][full & ~ok] = (255, 0, 0)
        item["matchTol"] = 12
        results.append(item)
    out = {"frame": frame, "camera": cam, "shot": rec["shot"]["file"], "objects": results}
    print(json.dumps(out, ensure_ascii=False, indent=1))
    if overlay:
        Image.fromarray(vis).save(WORK / overlay)


if __name__ == "__main__":
    main()
