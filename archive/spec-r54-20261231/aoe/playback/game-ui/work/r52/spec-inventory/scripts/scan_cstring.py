#!/usr/bin/env python3
"""Scan __cstring: all strings with ref count, plus render-keyword filter.
Outputs: data/cstrings_refs.tsv (va, len, nrefs, string), data/render_string_refs.tsv"""
import sys, re, struct
sys.path.insert(0, 'scripts')
import scan_refs as sr

LO = 0x1040851e0
HI = 0x1040851e0 + 0x1f3025
KEYS = ['Terrain', 'terrain', 'Sprite', 'sprite', 'Water', 'water', 'HUD', 'Particle', 'particle', 'Shadow',
        'Scene', 'Surface', 'antialias', 'AntiAlias', 'bloom', 'Bloom', 'Copy', 'Combine', 'Texture', 'texture',
        'Vertex', 'vertex', 'shader', 'Shader', 'Effect', 'render', 'Render', 'quarter', 'Palette', 'palette',
        'meta', 'Meta', 'widget', 'Widget', 'font', 'Font', 'visibility', 'Visibility', 'light', 'Light',
        'damage', 'Damage', 'option', 'Option', 'fog', 'Fog', 'pipeline', 'Pipeline', 'dds', 'DDS', 'sld',
        'SLD', 'smp', 'SMP', 'fnt', 'FNT', 'pal', 'palx', 'bina', 'per2', 'cur', 'Cursor', 'Minimap', 'MiniMap',
        'minimap', 'bg', 'Background', 'screen', 'Screen', 'Dialog', 'dialog', 'Menu', 'menu', 'xaml', 'Xaml',
        'json', 'png', 'bmp', 'BMP']

if __name__ == '__main__':
    smap, res = sr.scan_string_refs(LO, HI)
    render = {}
    with open('data/cstrings_refs.tsv', 'w') as f:
        for va, s in smap.items():
            refs = res.get(va, [])
            s2 = s.replace('\t', ' ').replace('\n', ' ')
            f.write('%x\t%d\t%d\t%s\n' % (va, len(s), len(refs), s2))
            if any(k in s for k in KEYS):
                render[va] = (s, refs)
    with open('data/render_string_refs.tsv', 'w') as f:
        for va, (s, refs) in render.items():
            f.write('%x\t%s\t%s\n' % (va, s.replace('\t', ' '), ','.join('%x' % r for r in refs)))
    print('strings', len(smap), 'referenced', len(res), 'render_candidates', len(render))
