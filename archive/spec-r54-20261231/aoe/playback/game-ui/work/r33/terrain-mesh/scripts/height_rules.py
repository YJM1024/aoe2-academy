import json, math, sys
m=json.load(open('playback/game-ui/data/map.json'))
W=m['width']; H=m['height']; init=m['initial']
el=init['elevLevel']; sh=init['shape']
assert len(el)==W*H==len(sh)
def K(s,X,Y):
    # X = frac(row)=fy, Y = frac(col)=fx  (R31 terrain-data verified)
    if s==0: return 0.0
    if s==1: return min(X,1-Y)
    if s==2: return min(Y,1-X)
    if s==3: return 1-max(X,Y)
    if s==4: return min(X,Y)
    if s==5: return 1-Y
    if s==6: return 1-X
    if s==7: return X
    if s==8: return Y
    if s==9: return max(0,X-Y)
    if s==10: return max(0,Y-X)
    if s==11: return max(0,1-X-Y)
    if s==12: return max(0,X+Y-1)
    if s==13: return max(X,1-Y)
    if s==14: return max(Y,1-X)
    if s==15: return max(X,Y)
    if s==16: return 1-min(X,Y)
    return 0.0
def cell(x,y): return el[y*W+x], sh[y*W+x]
# rule 1: engine heightfield at integer vertex = height of cell at (vx,vy) [clamped]
# rule 2: R31 max over adjacent cells of elev+k(corner)
def adj(vx,vy):
    out=[]
    for cy in (vy-1,vy):
        for cx in (vx-1,vx):
            if 0<=cx<W and 0<=cy<H:
                fx=vx-cx; fy=vy-cy
                e,s=cell(cx,cy); out.append(e+K(s,fy,fx))
    return out
diff=0; mx=0; mx2=0; n=0
for vy in range(H+1):
    for vx in range(W+1):
        cx=min(vx,W-1); cy=min(vy,H-1)
        e,s=cell(cx,cy); h1=e+K(s,0,0)  # frac 0 at origin
        a=adj(vx,vy); h2=max(a) if a else h1
        d=abs(h1-h2); n+=1
        if d>1e-9: diff+=1; mx=max(mx,d)
        # also min
        if a: mx2=max(mx2, max(a)-min(a))
print("vertices",n,"engine-vs-R31max diffs",diff,"max",mx, "adjacent spread max", mx2)
# distribution of k(0,0) by shape
from collections import Counter
c=Counter((s,K(s,0,0)) for s in set(sh))
print(sorted(c.items()))
# spreads: how many vertices have adjacent cells giving unequal values
uneq=0
for vy in range(H+1):
    for vx in range(W+1):
        a=adj(vx,vy)
        if a and max(a)-min(a)>1e-9: uneq+=1
print("vertices with nonzero adjacent spread:",uneq)

# --- sub-vertex continuity check: vertices on 1/3 grid, each cell evaluates kernel at its own local frac ---
def local(x, y):
    cx=min(x//1, W-1); cy=min(y//1, H-1) if False else None
def cellvals(vx3, vy3):
    # vx3,vy3 integer coordinates in 1/3 units; returns list of heights from adjacent cells
    out=[]
    for cy in (vy3//3 - 1, vy3//3):
        for cx in (vx3//3 - 1, vx3//3):
            if 0<=cx<W and 0<=cy<H:
                fx=vx3/3-cx; fy=vy3/3-cy
                if fx<0 or fx>1 or fy<0 or fy>1: continue
                e,s=cell(cx,cy); out.append((e,s,fx,fy,K(s,fy,fx)))
    return out
import random
random.seed(1)
cnt=0; diff=0; maxd=0; examples=[]
for _ in range(40000):
    vx3=random.randint(0,3*W); vy3=random.randint(0,3*H)
    cs=cellvals(vx3,vy3)
    vals=set(round(e+k,6) for e,s,fx,fy,k in cs)
    if len(vals)>1:
        diff+=1
        if len(examples)<12: examples.append((vx3,vy3,cs))
    cnt+=1
print("sampled",cnt,"disagree",diff)
for ex in examples[:8]: print(ex)
