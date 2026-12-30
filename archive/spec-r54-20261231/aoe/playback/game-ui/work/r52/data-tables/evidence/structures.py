#!/usr/bin/env python3
"""Read-only structural facts of resources/_common/dat tables (bytes only)."""
import struct, os
D = "/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/AgeOfEmpires2Data/resources/_common/dat"
def u32(b, o): return struct.unpack_from('<I', b, o)[0]
if __name__ == '__main__':
    b = open(os.path.join(D, 'view_icm.dat'), 'rb').read()
    print('view_icm', len(b), len(b)//32768, min(b), max(b))
    b = open(os.path.join(D, 'PatternMasks.dat'), 'rb').read()
    print('PatternMasks', len(b), len(b)//4100, set(u32(b, 4100*i) for i in range(40)))
    for n in ('TileEdge.Dat', 'BlkEdge.Dat'):
        b = open(os.path.join(D, n), 'rb').read()
        offs = struct.unpack('<17I', b[:68])
        print(n, len(b), offs[0], offs[-1], all(offs[i] < offs[i+1] for i in range(16)))
    b = open(os.path.join(D, 'blendomatic_x1.dat'), 'rb').read()
    print('blendomatic', len(b), u32(b,0), u32(b,4), u32(b,8))
    for n in ('FilterMaps.dat', 'LoQMaps.dat'):
        b = open(os.path.join(D, n), 'rb').read()
        print(n, len(b), u32(b,0), u32(b,4))
    b = open(os.path.join(D, 'lightMaps.dat'), 'rb').read()
    print('lightMaps', len(b), u32(b,0), (len(b)-72)//4096)
