import json
m=json.load(open('playback/game-ui/data/map.json'))
W=m['width']; H=m['height']; init=m['initial']
el=init['elevLevel']; sh=init['shape']
def K(s,X,Y):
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
S=3
GW=W*S+1; GH=H*S+1
h=[0.0]*(GW*GH)
for cy in range(H):
    for cx in range(W):
        e=el[cy*W+cx]; s=sh[cy*W+cx]
        for j in range(S+1):
            fy=j/S
            for i in range(S+1):
                fx=i/S
                h[(cy*S+j)*GW + cx*S+i] = e+K(s,fy,fx)
print("grid",GW,GH,"max",max(h))
# continuity check: each sub-vertex value equals formula from all adjacent cells
dis=0; mx=0
for cy in range(H):
    for cx in range(W):
        e=el[cy*W+cx]; s=sh[cy*W+cx]
        for j in range(S):
            for i in range(S):
                # interior sub-vertices of this cell (i,j in 1..S-1 → shared)
                pass
# exhaustive: evaluate each vertex from all cells meeting it and compare to stored
for gy in range(GH):
    for gx in range(GW):
        vals=set()
        for cy in (gy//S - (1 if gy%S==0 else 0), gy//S):
            for cx in (gx//S - (1 if gx%S==0 else 0), gx//S):
                if 0<=cx<W and 0<=cy<H:
                    fx=gx/S-cx; fy=gy/S-cy
                    if -1e-12<=fx<=1+1e-12 and -1e-12<=fy<=1+1e-12:
                        vals.add(round(el[cy*W+cx]+K(sh[cy*W+cx],fy,fx),6))
        if vals and abs(max(vals)-h[gy*GW+gx])>1e-9: dis+=1; mx=max(mx,abs(max(vals)-h[gy*GW+gx]))
print("vertices",GW*GH,"discontinuity count",dis,"max",mx)
# compare against bilinear from R31 corner heights
import math
diffs=[]; big=0
for cy in range(H):
    for cx in range(W):
        e=el[cy*W+cx]; s=sh[cy*W+cx]
        c00=h[(cy*3)*GW+cx*3]; c10=h[(cy*3)*GW+cx*3+3]; c01=h[(cy*3+3)*GW+cx*3]; c11=h[(cy*3+3)*GW+cx*3+3]
        # bilinear
        for j in range(1,3):
            for i in range(1,3):
                u=i/3; v=j/3
                bil=(c00*(1-u)*(1-v)+c10*u*(1-v)+c01*(1-u)*v+c11*u*v)
                vv=h[(cy*3+j)*GW+cx*3+i]
                d=abs(vv-bil); diffs.append(d)
                if d>1e-9: big+=1
diffs.sort()
print("interior subvertex count",len(diffs),"nonzero diffs",big,"max (height units)",diffs[-1],"p99.9",diffs[int(len(diffs)*0.999)])
print("max px lift diff (CAM_Z_LIFT*0.8426971):", diffs[-1]*0.8426971*48*math.sqrt(1.5))
