#!/usr/bin/env python3
"""Read-only arithmetic from the shader/binary facts (no fitting, no candidate).
attr.x = sat(2*(R-0.5)+0.5), attr.y = sat(5*(G-0.5)+0.5)   (border off)
factor = attr.x * (w + (1-w)*attr.y)                        (else branch, AO_Fog=0)
Codes from 0x10295f0d8: 0->(b1,b2)=(0,0); 0xF->(FF,FF); other nonzero->(0,FF); 0x40->(70,70)."""
def sat(x): return max(0.0,min(1.0,x))
def cx(v): return sat(2*(v-0.5)+0.5)
def cy(v): return sat(5*(v-0.5)+0.5)
codes={0x0:(0,0),0xF:(0xFF,0xFF),'other':(0,0xFF),0x40:(0x70,0x70)}
for w in (1.515,0.7,1.0):
    print("w=%.3f"%w)
    for name,(b1,b2) in codes.items():
        for order in ('RGBA R=b1,G=b2','BGRA R=b2,G=b1'):
            vb1=b1/255.0; vb2=b2/255.0
            R,G=(vb1,vb2) if order.startswith('RGBA') else (vb2,vb1)
            ax,ay=cx(R),cy(G); f=ax*(w+(1-w)*ay)
            print("  code %-6s %-16s attr.x=%.3f attr.y=%.3f factor=%.3f" % (name,order,ax,ay,f))
print()
print("with gamma 1/2.2 (pow factor^0.4545): 0.698 -> factor %.3f; 0.535 -> %.3f; 0.7->%.3f" % (0.698**2.2, 0.535**0.454545, 0.7**0.454545))
