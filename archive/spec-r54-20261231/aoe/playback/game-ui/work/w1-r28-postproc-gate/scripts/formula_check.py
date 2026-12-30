#!/usr/bin/env python3
"""Independent check: apply the report's stated shader formula to the BASE screenshot pixels and compare
with the CAPTURED candidate screenshot, inside the world ROI (340,100)-(1530,940). Only checks that the
candidate implements the stated formula (byte-space assumption); says nothing about engine runtime gates."""
import sys, json
import numpy as np
from PIL import Image
WORK = __import__('pathlib').Path(__file__).resolve().parent.parent

def load(p):
    return np.asarray(Image.open(p).convert('RGB')).astype(np.float64)

def cc(rgb, sat=.99, con=1.01, br=.95):
    c = rgb / 255.0
    l = c[...,0]*.2126 + c[...,1]*.7152 + c[...,2]*.0722
    s = np.clip(l[...,None] + (c - l[...,None])*sat, 0, 1)
    t = np.clip((s - .5)*con + .5, 0, 1)
    b = np.clip(t*br, 0, 1)
    return b*255.0

def vig(rgb, W=1920, H=1080):
    ys, xs = np.mgrid[0:H, 0:W]
    u = (xs+.5)/W; v = (ys+.5)/H
    bw = (1-.85)*1.0; bh = (1-.85)*1.5
    e = np.maximum(0,bw-u)+np.maximum(0,bw-(1-u))+np.maximum(0,bh-v)+np.maximum(0,bh-(1-v))
    f = e[...,None]
    col = np.array([.5,.5,1.0])*255.0
    return rgb + f*(col - rgb)

from PIL import Image as I
def rois(prefix):
    out = {}
    for tag in ('base','new'):
        ip = WORK/'shots'/tag/f'{prefix}{tag}-hd-09.png'
        out[tag] = load(ip)
    return out

for prefix, q in (('cc1-', 'cc'), ('vig1-', 'vig'), ('cc1vig1-', 'both')):
    for hid in ('hd-09','hd-14'):
        A = load(WORK/'shots/base'/f'{prefix}base-{hid}.png')
        B = load(WORK/'shots/new'/f'{prefix}new-{hid}.png')
        pred = A.copy()
        if q in ('vig','both'): pred = vig(pred)
        if q in ('cc','both'): pred = cc(pred)
        x0,y0,x1,y1 = 340,100,1530,940
        pa = pred[y0:y1, x0:x1]; pb = B[y0:y1, x0:x1]
        d = np.abs(pb - pa).max(axis=2)
        print(f'{prefix:9s} {hid} ROI({x1-x0}x{y1-y0}): exact(|d|<=0.5)={100*(d<=0.5).mean():.2f}%  |d|<=1: {100*(d<=1).mean():.2f}%  |d|<=2: {100*(d<=2).mean():.2f}%  maxdiff={d.max():.2f}  mean|d|={d.mean():.3f}')
