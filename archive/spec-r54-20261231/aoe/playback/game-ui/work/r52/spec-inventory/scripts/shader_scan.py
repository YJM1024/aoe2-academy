#!/usr/bin/env python3
"""Find all shader-name strings in binary, and shader load code sites.
Also scan .so module names via strings in data dir (authoritative list)."""
import os, re, sys, subprocess
sys.path.insert(0, 'scripts')

DATA = '/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/AgeOfEmpires2Data/resources/_common/shaders/d3d11'
files = sorted(os.listdir(DATA))
print('shader files', len(files))
base = sorted(set(f.rsplit('_', 1)[0] for f in files))
print('basenames', len(base))
ps = [f for f in files if f.endswith('_ps.so')]
vs = [f for f in files if f.endswith('_vs.so')]
print('ps', len(ps), 'vs', len(vs))
print('ps without vs:', [f[:-6] for f in ps if f[:-6] + '_vs.so' not in files])
print('vs without ps:', [f[:-6] for f in vs if f[:-6] + '_ps.so' not in files])
# check file magic and sizes
import struct
for f in files[:3]:
    d = open(os.path.join(DATA, f), 'rb').read(64)
    print(f, len(open(os.path.join(DATA, f),'rb').read()), d[:4])
bases = {}
for b in base:
    bases[b] = [f for f in files if f.startswith(b + '_')]
with open('data/shader-files.tsv','w') as fh:
    for name, fl in sorted(bases.items()):
        fh.write('%s\t%d\t%s\n' % (name, len(fl), ','.join(fl)))
BIN='/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II'
d = open(BIN,'rb').read()
# how many basenames appear in binary (cstring or anywhere)
found = {}
for b in base:
    i = d.find(b.encode())
    found[b] = i
print('basenames found in binary flat:', sum(1 for v in found.values() if v>=0), '/', len(base))
miss = [b for b in base if found[b] < 0]
print('missing:', miss)
