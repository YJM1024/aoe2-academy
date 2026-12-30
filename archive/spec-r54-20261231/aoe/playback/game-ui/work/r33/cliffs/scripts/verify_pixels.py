#!/usr/bin/env python3
"""Pixel-verify the cliff sprite draws in a candidate screenshot.

For a frame, each cliff that falls inside the viewport is expected at
anchor (sx, sy) = worldToScreen(worldX, worldY) with the lite manifest's
304x228 cell drawn at (sx - anchorX, sy - anchorY), ts = 1, s = 1.
This script crops the screenshot at that rectangle and compares it with
the source cell of the facet from the assetpack-lite page.
Usage: verify_pixels.py <screenshot.png> <record.json> --frames 8700
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
WORK = HERE.parent
GUI = WORK.parents[2]  # playback/game-ui
REPO = GUI.parents[1]  # aoe
LITE = REPO / "playback" / "assetpack-lite"

CLIFF_IDS = [-1, 2, 3, 4, 6, 8, 10, 11, 12, 14, 16, 18, 19, 20, 22, 24, 26, 27]


def main():
    rec_path = Path(sys.argv[1])
    shot_path = Path(sys.argv[2])
    rec = json.loads(rec_path.read_text())
    f = rec["frame"]
    cam = rec["cliffs"]["hit"][0]  # only used for ids; use camera from record
    camstate = rec["cliffs"]["cam"]
    cu = camstate["cam"]["u"] if "cam" in camstate else camstate["u"]
    cv = camstate["cam"]["v"] if "cam" in camstate else camstate["v"]
    s = camstate["cam"]["s"] if "cam" in camstate else camstate["s"]
    img = Image.open(shot_path).convert("RGB")
    pg0 = Image.open(LITE / "pages" / "1575" / "p000.png").convert("RGBA")
    pg1 = Image.open(LITE / "pages" / "1575" / "p001.png").convert("RGBA")
    # from viewer/sprite-1575.json: facet -> (page, x)
    cells = {}
    v = json.loads((LITE / "viewer" / "sprite-1575.json").read_text())
    for i, row in enumerate(v["frames"]):
        if row:
            cells[i] = (row[0], row[1], row[2], row[3], row[4], row[5], row[6])
    rows = {r["id"]: r for r in rec["cliffs"]["rows"]}
    out = []
    for cid in CLIFF_IDS:
        r = rows.get(cid)
        if not r:
            continue
        x, y, facet = r["x"], r["y"], r["f"]
        sx = 960 + ((x + y) - cu) * 48 * s
        sy = 540 + (((y - x) / 2) - cv) * 48 * s
        cell = cells.get(facet)
        if not cell:
            out.append({"id": cid, "facet": facet, "verdict": "no-art-in-lite-for-facet"})
            continue
        page, gx, gy, gw, gh, ax, ay = cell[:7]
        dx, dy = sx - ax * s, sy - ay * s
        dw, dh = gw * s, gh * s
        box = (int(round(dx)), int(round(dy)), int(round(dx + dw)), int(round(dy + dh)))
        vis = box[2] > 0 and box[0] < 1920 and box[3] > 0 and box[1] < 1080
        if not vis:
            out.append({"id": cid, "facet": facet, "anchor": [round(sx, 2), round(sy, 2)], "box": box, "verdict": "offscreen"})
            continue
        page_img = pg0 if page == 0 else pg1
        src = page_img.crop((gx, gy, gx + gw, gy + gh))
        # visible part of rect
        vx0, vy0 = max(0, box[0]), max(0, box[1])
        vx1, vy1 = min(1920, box[2]), min(1080, box[3])
        region = img.crop((vx0, vy0, vx1, vy1))
        src_c = src.crop((vx0 - box[0], vy0 - box[1], vx1 - box[0], vy1 - box[1]))
        a = np.array(src_c)
        b = np.array(region)
        alpha = a[:, :, 3] >= 128
        n = int(alpha.sum())
        if n == 0:
            out.append({"id": cid, "facet": facet, "box": box, "verdict": "alpha-zero-in-visible-part"})
            continue
        diff = np.abs(a[:, :, :3].astype(int) - b.astype(int)).sum(axis=2)
        exact = float((diff[alpha] == 0).mean())
        mean = float(diff[alpha].mean())
        # also compare against base screenshot? not available here; report only candidate
        out.append({"id": cid, "facet": facet, "anchor": [round(sx, 2), round(sy, 2)], "box": box,
                    "opaquePx": n, "exactEqualFrac": round(exact, 4), "meanAbsDiff": round(mean, 3),
                    "verdict": "cell-pixels-present" if exact > 0.5 else "differs"})
    print(json.dumps({"frame": f, "shot": str(shot_path), "cells": out}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
