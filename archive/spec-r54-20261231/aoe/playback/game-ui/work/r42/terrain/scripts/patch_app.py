# R42-TER: patch cand/app.js so the layer table (TER-16/TER-18) is the complete engine terrain table
# (134 entries from work/r41/color-terrain/cand/assets/terrain/terrain-types.json) instead of the 4 hardcoded ids.
import json, re, sys, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
p = root / 'cand' / 'app.js'
s = p.read_text(encoding='utf-8')
table = json.loads((root / 'scripts' / 'ter_layer_types.gen.json').read_text(encoding='utf-8'))
lit = json.dumps(table, ensure_ascii=False, separators=(',', ':')).replace('{"', '{ "').replace('}}', '} }')
lit = '{' + ', '.join(f'{k}: {json.dumps(v, ensure_ascii=False)}' for k, v in sorted(table.items(), key=lambda kv: int(kv[0]))) + '}'
old = "const TER_LAYER_TYPES = { 3: ['g_ds3', 'dirt.png'], 6: ['g_des', 'dirt.png'], 11: ['g_ds2', 'dirt.png'], 41: ['g_gr5', 'blend_mask_01.png'] };"
new = ("// R42-TER TER-16/TER-18: layer id -> [layer texture, mask] for ALL 134 engine terrain entries (terrain-types.json), not the 4 ids this replay uses.\n"
       "// layer texture = entry.pictName; mask = entry.overlayMaskName, empty name -> blend_mask_01.png (TER-18). ?terlayer=0 still turns the whole layer path off.\n"
       "const TER_LAYER_TYPES = " + lit + ";")
if old not in s:
    sys.exit('anchor TER_LAYER_TYPES not found')
s = s.replace(old, new, 1)
oldc = " * — TER-04/TER-16. Only the four layer ids occurring in this replay are tabulated (TER_LAYER_TYPES); any other\n * layer id keeps the base-only path and is listed in TER_LAYER.diag.unk. */"
newc = " * — TER-04/TER-16. R42-TER: the whole 134-entry engine terrain table is tabulated (TER_LAYER_TYPES, TER-18); a\n * layer id outside it keeps the base-only path and is listed in TER_LAYER.diag.unknownLayerIds. */"
if oldc in s:
    s = s.replace(oldc, newc, 1)
    print('comment updated')
p.write_text(s, encoding='utf-8')
print('patched', p, 'size', p.stat().st_size)
