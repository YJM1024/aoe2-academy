#!/usr/bin/env python3
"""Build function -> referenced strings index from data/rodata_refs.tsv and fn starts.
Outputs data/fn_strings.tsv (fn_va, n_strings, joined strings)
Also symbol map fn_va -> nearest symbol."""
import sys, bisect, pickle
sys.path.insert(0, 'scripts')
import macho

starts = macho.fn_starts()
print('fn starts', len(starts))
# symbols
lc = macho.load_commands()
symoff, nsyms, stroff, strsize = lc['symtab']
import struct
D = macho.D
strtab = D[stroff:stroff + strsize]
sym = {}
for i in range(nsyms):
    n_strx, n_type, n_sect, n_desc, n_value = struct.unpack_from('<IBBHQ', D, symoff + i * 16)
    if (n_type & 0x0e) != 0x0e and n_value >= 0x100000000:
        e = strtab.find(b'\0', n_strx)
        nm = strtab[n_strx:e].decode('latin1', 'replace')
        if nm:
            sym.setdefault(n_value, nm)

fn_strings = {}
nref = 0
for line in open('data/rodata_refs.tsv'):
    if line.count('\t') < 3:
        continue
    va, nrefs, refs, s = line.rstrip('\n').split('\t', 3)
    for r in refs.split(','):
        rv = int(r, 16)
        i = bisect.bisect_right(starts, rv) - 1
        if i < 0:
            continue
        f = starts[i]
        fn_strings.setdefault(f, []).append(s)
        nref += 1
print('funcs with strings', len(fn_strings), 'refs', nref)
with open('data/fn_strings.tsv', 'w') as fh:
    for f in sorted(fn_strings):
        ss = sorted(set(fn_strings[f]))
        fh.write('%x\t%d\t%s\t%s\n' % (f, len(ss), sym.get(f, ''), ' | '.join(x[:80] for x in ss)))
pickle.dump(fn_strings, open('data/fn_strings.pkl', 'wb'))
