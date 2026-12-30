#!/usr/bin/env python3
"""Walk the original game data dir; count files/sizes by category path (read-only)."""
import os, sys, json, collections, time

ROOT = '/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE'
DATA = os.path.join(ROOT, 'AgeOfEmpires2Data')

def scan(base, maxdepth=99):
    out = []
    for dirpath, dirnames, filenames in os.walk(base):
        rel = os.path.relpath(dirpath, base)
        depth = 0 if rel == '.' else rel.count(os.sep) + 1
        if depth > maxdepth:
            dirnames[:] = []
            continue
        for f in filenames:
            p = os.path.join(dirpath, f)
            try:
                st = os.stat(p)
            except OSError:
                continue
            out.append((os.path.join(rel, f), st.st_size))
    return out

if __name__ == '__main__':
    t0 = time.time()
    rows = scan(DATA)
    print('files', len(rows), 'bytes', sum(s for _, s in rows), 'sec', round(time.time()-t0, 1))
    cat = collections.Counter()
    for rel, sz in rows:
        parts = rel.split(os.sep)
        if parts[0] in ('resources', 'modes', 'wwise', 'widgetui', 'extras', 'Docs', 'SoftwareLicenses', 'certificates', 'Schema'):
            if parts[0] == 'resources':
                key = '/'.join(parts[:3]) if len(parts) > 3 else '/'.join(parts[:2])
            elif parts[0] == 'modes':
                key = '/'.join(parts[:2])
            elif parts[0] == 'widgetui':
                key = '/'.join(parts[:1])
            else:
                key = parts[0]
        else:
            key = parts[0]
        cat[key] += 1
    for k, v in sorted(cat.items(), key=lambda x: -x[1])[:70]:
        print('%7d %s' % (v, k))
    with open('data/resource-tree.tsv', 'w') as f:
        for rel, sz in rows:
            f.write('%s\t%d\n' % (rel, sz))
