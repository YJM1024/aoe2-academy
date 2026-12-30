#!/usr/bin/env python3
"""Dump widgetui JSON widget tree (read-only). Usage: wdump.py <json> [maxdepth] [--align]"""
import json, sys

def walk(w, dep=0, maxd=99, out=None, parent_abs=None):
    vp = w.get("ViewPort", {})
    al = vp.get("alignment", "?")
    x, y, wd, ht = vp.get("xorigin"), vp.get("yorigin"), vp.get("width"), vp.get("height")
    # absolute position assuming parent TopLeft + direct offset (for reference only; Centre anchors need parent size)
    extra = []
    if parent_abs and al == "TopLeft":
        extra.append(f"abs=({parent_abs[0]+x},{parent_abs[1]+y})")
    for k in ("Text", "TextAnchor", "Material"):
        if k in w:
            extra.append(f"{k}={w[k]!r}"[:60])
    sm = w.get("StateMaterials")
    if sm:
        mats = []
        for k, v in sm.items():
            if isinstance(v, dict):
                if "Material" in v:
                    mats.append(f"{k}:{v['Material']}")
                elif "Font" in v:
                    f = v["Font"]
                    mats.append(f"{k}:Font{f.get('FontIndex')}/{f.get('PointSize')}")
        if mats:
            extra.append("SM[" + "; ".join(mats) + "]")
        if "UserStates" in sm:
            extra.append(f"UserStates={sm['UserStates']}")
    if "Font" in w:
        f = w["Font"]
        extra.append(f"Font{f.get('FontIndex')}/{f.get('PointSize')}")
    print("  " * dep + f"{w.get('Type')} {w.get('Name')} {al}({x},{y}) {wd}x{ht} " + " ".join(extra))
    child_parent = None
    if al == "TopLeft" and x is not None:
        base = parent_abs or (0, 0)
        child_parent = (base[0] + x, base[1] + y)
    for c in w.get("ChildWidgets", []):
        walk(c.get("Widget", c), dep + 1, maxd, out, child_parent)

if __name__ == "__main__":
    path = sys.argv[1]
    maxd = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 99
    d = json.load(open(path))
    col = d.get("Collection") or d
    if col.get("ViewPort"):
        print("COLLECTION", col.get("Name"), col["ViewPort"])
    for w in col.get("Widgets", []):
        walk(w.get("Widget", w), 0, maxd)
