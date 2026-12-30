#!/usr/bin/env python3
"""Resolve string pointer arrays referenced by the playlist descriptor table."""
import sys
sys.path.insert(0,'scripts')
import cfixlib
ptrs=cfixlib.load(); data=cfixlib.data
def cstr(va):
    off=va-0x100000000
    return data[off:off+48].split(b'\0')[0].decode('latin1','replace')
def arr(va,n):
    out=[]
    for i in range(n):
        t=ptrs.get(va+8*i)
        out.append(cstr(t) if t else '?')
    return out
arrs=[(0x104d37458,13,'civs A'),(0x104d37408,3,'civs A2'),(0x104d373c8,4,'civs A3'),(0x104d373a8,4,'civs A4'),(0x104d37528,10,'civs B'),(0x104d37508,4,'civs B2')]
for va,n,label in arrs:
    print(hex(va),label,arr(va,n))
