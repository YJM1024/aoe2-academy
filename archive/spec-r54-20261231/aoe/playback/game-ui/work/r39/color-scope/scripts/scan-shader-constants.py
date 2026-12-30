#!/usr/bin/env python3
# R39 color-scope: case-sensitive scan of the game's D3D11 shader blobs for colour-correction constant names.
# Reproduces the COL-09/COL-21 statement: the post-process constants live only in CombineTerrainSpriteSMP_{ps,vs}.so;
# additionally records the two spellings that also appear in the sprite programs.
import glob, os, re, json, sys
root = sys.argv[1] if len(sys.argv) > 1 else '/Users/yangjunmin/dsh-workspaces/aoe/work/p1-spec/p1-tools/cache/win-shaders-d3d11'
names = ["gPostSaturation","gPostContrast","gPostBrightness","gPostTintFactor","gPostTintColor","g_OptionGammaIntensity",
         "g_VignetteIntensity","g_VignetteColor","g_TerrainTintColor","g_terrainTintColor","g_BloomTerrainCorrection",
         "g_OptionColorCorrection","g_optionColorCorrection","vLightColor"]
files = sorted(glob.glob(os.path.join(root, '*.so')))
out = {'root': root, 'shaderFiles': len(files), 'case': 'exact bytes', 'hits': {}}
for n in names:
    hits = {}
    for f in files:
        c = open(f, 'rb').read().count(n.encode())
        if c: hits[os.path.basename(f)] = c
    out['hits'][n] = hits
print(json.dumps(out, indent=1))
