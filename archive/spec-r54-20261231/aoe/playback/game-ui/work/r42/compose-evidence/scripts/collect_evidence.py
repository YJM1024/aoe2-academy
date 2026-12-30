#!/usr/bin/env python3
"""R42 compose-evidence: collect read-only binary facts into results/evidence.json.
Every entry carries: what is claimed, the VA/file offset, the raw bytes, and the
artifact (report line) that quotes them. Nothing outside this work dir is written.
"""
import json, hashlib, os, re, struct
from datetime import datetime, timezone

BIN = '/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II'
GAME = '/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE'
GUI = '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui'
SPEC = '/Users/yangjunmin/dsh-workspaces/aoe/work/p1-spec'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results')
buf = open(BIN, 'rb').read()
BASE = 0x100000000

def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''): h.update(c)
    return h.hexdigest()

def va_bytes(va, n):
    off = va - BASE
    return buf[off:off+n]

def insn(va, n=0x80):
    return {'va': hex(va), 'fileOffset': hex(va - BASE), 'hex': va_bytes(va, n).hex()}

out = {
    'generatedAt': datetime.now(timezone.utc).isoformat(),
    'provenance': {
        'binary': BIN, 'binarySha256': sha(BIN), 'binarySize': len(buf),
        'imageBase': '0x100000000', 'mapping': '__TEXT file offset == VA - 0x100000000 (Mach-O LC_SEGMENT_64 verified by scripts/disasm.py)',
        'specDir': SPEC, 'guiDir': GUI,
        'disassembler': 'capstone 5.0.7 (arm64), scripts/disasm.py; raw byte windows in every entry are re-readable without capstone',
    },
    'questions': [
        {'id': 'Q-A', 'rule': ['COL-06'], 'text': 'scene colour buffer alpha: what does the engine alpha mean and where does it come from; does the web 2D straight alpha match?'},
        {'id': 'Q-B', 'rule': ['COL-05', 'COL-06'], 'text': 'shadow metadata: layout of t4 meta and t3 modulation; parity rule; which pass writes them'},
        {'id': 'Q-C', 'rule': ['COL-10', 'COL-07', 'COL-08', 'TER-12', 'COL-16'], 'text': 'screen option / preset values to render constants: AA/EdgeBlur/Unsharp, AO_Bloom, brightness, ColorMod, Vignette, Gamma, colour preset selection and defaults'},
    ],
    'A_sceneAlpha': {
        'status': 'partially proven (buffer identity, lifetime, alpha arithmetic); blend state still UNPROVEN',
        'A1_buffer': {
            'claim': 'g_SceneRGBTexture (t2 of the composite) is the render object field +0x698, named "Scene RGB Surface", screen-sized, B8G8R8A8_UNORM (DXGI 87), not sRGB.',
            'evidence': ['work/p1-spec/p1-color/SPEC.md COL-18 table; p1-color/evidence/surface-create-0x10290ad10.txt',
                         'work/p1-spec/p1-engine/evidence/disasm-0x10290c5c0.txt lines 92-100 (0x10290c72c ldr x2,[x20,#0x698] -> bind g_SceneRGBTexture at 0x10417c2b6)'],
        },
        'A2_frame_clear': {
            'claim': 'Every rendered frame the world function 0x10290c5c0 clears Scene RGB (+0x698), meta (+0x6a8) and shadow/modulation (+0x6a0) to zero before drawing.',
            'va': '0x10290c63c..0x10290c680', 'snippet': insn(0x10290c63c, 0x48)['hex'],
            'note': 'ldr x0,[x20,#0x698]; movi v0..v3 = 0; bl 0x103434bcc; then +0x6a8 and +0x6a0 identically',
        },
        'A3_world_entry_handoff': {
            'claim': '0x102957910 loads +0x698 into renderer field +0x1f8 and q0=[+0x6a0,+0x6a8] into +0x200 (three surfaces as a group to the sprite renderer).',
            'va': '0x10295793c..0x102957948', 'snippet': insn(0x10295793c, 0x10)['hex'],
        },
        'A4_sprites_pass1_alpha': {
            'claim': 'SpritesSLD_ps main pass (passID==1) hard-cuts the sprite alpha at 0.5 (discard when alpha<0.5), then forces surviving alpha to 1.0 and multiplies by vertex alpha v1.w: r1.w = (alpha>=0.5 ? 1.0 : 0) * v1.w; later the whole RGBA (incl. alpha) is multiplied by the sprite light coefficient (1-0.05*sat(attr+0.25)^2).',
            'artifact': 'work/p1-spec/p1-color/evidence/asm/SpritesSLD_ps.asm lines 89-93 (IL 89-93), 159-167, 221',
            'quote': ['89: lt r0.w, r1.w, 0.500000f', '90: discard_nz r0.w', '91: ge r0.w, r1.w, 0.500000f', '92: and r0.w, r0.w, 0x3f800000', '93: mul r1.w, r0.w, v1.w',
                      '164: mul r1.xyzw, r1.xyzw, r2.xxxx', '221: mov o0.xyzw, r1.xyzw'],
            'consequence': 'Engine scene alpha is NOT a continuous anti-aliased coverage bitmap: coverage is binary (0/1); alpha = vertex alpha coefficient x light coefficient (0.95..1). The web 2D canvas alpha comes from PNG antialiased edges and is straight alpha - these two are not the same quantity.',
        },
        'A5_unproven_blend': {
            'claim': 'How pass 1 combines with the Scene RGB surface (RT blend state: src alpha / one / one-minus-src-alpha / premult) is NOT in the shader text; no evidence yet.',
            'prior': ['work/p1-spec/p1-sprites/SPEC.md U-02 / R2-U-02 / R3-U-03; p1-engine frame-pipeline.md section 4'],
            'next': ['runtime frame capture of the Scene RGB RT together with the D3D11 (or Metal translated) blend descriptor of the sprite pass',
                     'or static read of the D3D11->Metal state factory / blend-state table referenced by the sprite draw submit (0x102957e94 callers)'],
        },
    },
    'B_shadowMeta': {
        'status': 'layout + parity rule proven from shader text; writer of the meta buffer and v1.w flag semantics UNPROVEN',
        'B1_surfaces': {
            't3_g_ModulationTexture': {'field': '+0x6a0', 'name': 'Shadow Surface', 'format': 'A8_UNORM (65)', 'used_as': 'w (alpha of B8G8R8A8 sample view) -> weight', 'cleared_each_frame_at': '0x10290c66c..0x10290c680'},
            't4_g_MetaTexture': {'field': '+0x6a8', 'name': 'Sprite depth/metadata buffer', 'format': 'B8G8R8A8_UNORM (87)', 'used_as': '.w (alpha) quantised parity', 'cleared_each_frame_at': '0x10290c654..0x10290c668'},
        },
        'B2_composite_parity': {
            'artifact': 'work/p1-spec/p1-color/evidence/asm/CombineTerrainSpriteSMP_ps.asm IL 26-46',
            'formula': 'q = round_ni(meta.w*32); odd = (2*frac(q*0.5) > 0); weight = clamp(mod.w,0,0.375)*2; w_eff = CC ? weight*ShadowStrength : weight; scene_shaded = scene + w_eff*(scene*ShadowColor - scene); result = odd ? scene_shaded : scene',
            'quote': ['24: sample r3.xyzw, r1.yzyy, t2.xyzw, s1  (t2 = g_SceneRGBTexture, r3.w = scene alpha)', '25: sample r4.xyzw, r1.yzyy, t3.xyzw, s1  (t3 = g_ModulationTexture, r4.w = shadow weight source)',
                      '26: sample r5.xyzw, r1.yzyy, t4.xyzw, s0  (t4 = g_MetaTexture, s0 point, r5.w = meta alpha)', '27: mul r0.w, r5.w, 32.000000f', '28: round_ni r0.w, r0.w', '33: frc r0.w, r0.w', '34: mul r0.w, r0.w, r1.y', '35: lt r0.w, 0.000000f, r0.w',
                      '42: mul r5.x, r4.x, cb0[12].x', '43: movc r2.w, r1.x, r5.x, r4.x', '44: mad r1.yzw, r3.xxyz, r1.yyzw, -r3.xxyz', '45: mad r1.yzw, r2.wwww, r1.yyzw, r3.xxyz',
                      '46: movc r1.yzw, r0.wwww, r1.yzw, r3.xxyz', '63: add r1.xyz, -r0.xyzx, r1.yzwy', '64: mad r0.xyz, r3.wwww, r1.xyzx, r0.xyzx'],
            'note': 'movc src0=true -> src1. r0.w is 1 for ODD round(meta.w*32). So the composite selects the shaded colour when q is ODD.',
        },
        'B3_new_terrain_path': {
            'artifact': 'CombineTerrainSpriteSMP_ps.asm IL 41-43, 57-62',
            'claim': 'NEW (not in COL-05 text): the modulation texture also darkens the LIT TERRAIN colour before the scene-alpha mix. Only when CC != 0. Weight is sat(w*ShadowStrength) on the terrain path (mov_sat), while the scene path uses the unsaturated w*ShadowStrength.',
            'quote': ['25: sample r4.xyzw, r1.yzyy, t3.xyzw, s1  (t3 = g_ModulationTexture = Shadow Surface, r4.w = shadow strength)', '26: sample r5.xyzw, r1.yzyy, t4.xyzw, s0  (t4 = g_MetaTexture, r5.w = meta alpha -> parity)',
                      '36: ge r1.y, 0.000000f, r4.w', '37: max r1.z, r4.w, 0.000000f', '38: min r1.z, r1.z, 0.375000f', '39: add r1.z, r1.z, r1.z', '40: movc r4.x, r1.y, 0, r1.z',
                      '42: mul r5.x, r4.x, cb0[12].x  (weight * g_ShadowStrength)', '41: and r1.yzw, r1.xxxx, cb0[12].yyzw  (CC ? g_ShadowColor : 0)',
                      '57: mov_sat r5.x, r5.x  (terrain weight is saturated; scene weight r2.w at IL43 is NOT saturated)', '58: mov r5.yzw, cb0[12].yyzw',
                      '59: mov r4.yzw, (0,0,0,0)', '60: movc r4.xyzw, r1.xxxx, r5.xyzw, r4.xyzw', '61: mad r3.xyz, r0.xyzx, r4.yzwy, -r0.xyzx', '62: mad r0.xyz, r4.xxxx, r3.xyzx, r0.xyzx'],
            'formula': 'r0 = terrainLit (IL 56); w = (mod.w<=0)?0:clamp(mod.w,0,0.375)*2 (IL 37-40, mod=t3 sample r4); t = CC ? sat(w*ShadowStrength) : 0 (IL 57-60); r0 := r0 + t*(r0*ShadowColor - r0) (IL 61-62) -> terrain is darkened by the same shadow weight BEFORE the scene-alpha mix (IL 63-64). No parity gate on the terrain path.',
            'consequence': 'The R42 compose candidate currently applies the shadow weight only to the scene layer (alpha=w black), never to the terrain. Per this block the engine also modulates the lit terrain by the same modulation weight (when CC on).',
        },
        'B4_shadow_pass_discard': {
            'artifact': 'work/p1-spec/p1-sprites/evidence/shader/SpriteShadows_ps.asm IL 15-28, 70',
            'formula': 'metaUV=(0.5*v2.x+0.5, -0.5*v2.y+0.5); q=round(meta.a*32); odd=(2*frac(q/2)>0); if (v1.w != 0 && odd) discard; out = sample(shadow slice).x replicated to rgba',
            'quote': ['16: sample r0.xyzw, r0.xyxx, t8.xyzw, s0', '17: mul r0.x, r0.w, 32.000000f', '18: round_ni r0.x, r0.x', '25: lt r0.x, 0.000000f, r0.x',
                      '26: ne r0.y, (0,0,0,0), v1.w', '27: and r0.x, r0.y, r0.x', '28: discard_nz r0.x', '70: mov o0.xyzw, r0.xxxx'],
            'binding': 't8 = g_metaTexture (SpriteShadows_ps.json bindings: g_shadowAtlases bindPoint 0 count 8, g_metaTexture bindPoint 8 count 1)',
            'open_question': 'Shadow pass discards ODD where the vertex flag v1.w != 0, while the composite chooses the shaded colour at ODD. Both cannot be observed as one net "odd = dark" rule unless the meta buffer changes between the two draws or v1.w means something else. Net semantics of the parity pair is therefore UNPROVEN; a runtime capture (meta + modulation + scene RGB of one frame) closes it.',
        },
        'B5_writers_unproven': 'Which pass writes +0x6a8 (meta) and what values the vertex attributes carry (pass 0/3 output o0=v6; v6 = TEXCOORD2 = pass3 ? v5 : v4) is still unresolved: p1-sprites R2-U-05 / R3-U-03.',
    },
    'C_options': {
        'status': 'gamma mapping & option table rows verified in binary; absence of AO_Brightness / AO_ColorMod established; factory defaults UNPROVEN',
        'C1_option_name_table': {
            'tableStart': '0x1049c7300 (row stride 16: [0..7] name pointer, [8..11] int option id, [12..15] 0)',
            'rows': {
                'AO_AntiAlias': {'row': '0x1049c73c0', 'id': 8, 'namePtr': '0x104174393'},
                'AO_Fog': {'row': '0x1049c7400', 'id': 10}, 'AO_Bloom': {'row': '0x1049c7410', 'id': 11},
                'AO_EdgeBlur': {'row': '0x1049c7440', 'id': 15}, 'AO_FogBorder': {'row': '0x1049c7460', 'id': 17},
                'AO_FogIntensity': {'row': '0x1049c7530', 'id': 30}, 'AO_BloomIntensity': {'row': '0x1049c7550', 'id': 32},
                'AO_EdgeBlurIntensity': {'row': '0x1049c7560', 'id': 33}, 'AO_FogBorderIntensity': {'row': '0x1049c7570', 'id': 34},
                'AO_ColorCorrection': {'row': '0x1049c7580', 'id': 35}, 'AO_ColorCorrectionIntensity': {'row': '0x1049c7590', 'id': 36},
                'AO_DistanceFog': {'id': 37}, 'AO_DistanceFogIntensity': {'id': 38}, 'AO_Vignette': {'row': '0x1049c75c0', 'id': 39},
                'AO_VignetteIntensity': {'row': '0x1049c75d0', 'id': 40}, 'AO_Unsharp': {'row': '0x1049c75e0', 'id': 41},
                'AO_UnsharpIntensity': {'row': '0x1049c75f0', 'id': 42}, 'AO_GammaIntensity': {'row': '0x1049c7600', 'id': 43},
                'AO_GameResolutionScale': {'row': '0x1049c73b0', 'id': 7},
            },
            'scan': 'All 54 AO_* identifier strings in the binary: no AO_Brightness, no AO_ColorMod, no AO_Shadow* option exists in this build. Brightness contrast saturation etc come from the colour-correction preset (colorcorrection.json) via gPost* constants, not from a user option.',
        },
        'C2_gamma_mapping': {
            'reader': '0x102903814 reads option 43 via float getter 0x1028ed474 (bl at 0x102903968), stores 1.0/value at [x20,#0x140] (object +0x150) at 0x102903974 (fdiv s0, 1.0, s0).',
            'getter': '0x1028ed474: for option 0x2b (43): s0 = (float)int value via 0x1028ebff0; s1 = s0/100.0; s0 = powf(2.5, s1) [bl 0x102a4fe8c with s0=2.5, s1=value/100]; then clamp: if result > 2.5 -> 2.5; if result < 0.4 -> 0.4; return that.',
            'formula': 'g_OptionGammaIntensity = 1.0 / clamp(powf(2.5, raw/100.0), 0.4, 2.5); raw=0 -> powf(2.5,0)=1 -> exponent 1.0 (identity).',
            'bytes': insn(0x1028ed500, 0x40)['hex'],
            'quote': ['0x1028ed50c mov w8,#0x42c80000 (100.0)', '0x1028ed514 fdiv s1, s0, s1', '0x1028ed518 fmov s8,#2.5', '0x1028ed51c fmov s0,#2.5',
                      '0x1028ed520 bl 0x102a4fe8c', '0x1028ed524 fcmp s0,s8', '0x1028ed528 fcsel s1,s8,s0,gt', '0x1028ed52c/0x1028ed530 mov w8,#0x3ecccd.. (0.4)', '0x1028ed53c fcsel s0,s2,s1,mi'],
            'helper': '0x102a4fe8c is the compiler-expanded powf: early exits for y==0 (returns 1.0 at 0x102a4ffb0-0x102a4ffbc/0x102a50014) and x==1, table-driven 2^fraction at 0x104619fa8/0x104619d40, exponent via log2. Called with two float args (s0 base, s1 exponent) from 14 sites.',
            'confidence': 'high for powf(base=2.5, exp=raw/100) with clamp [0.4,2.5]; the helper is identified by its structure, not by a symbol name.',
            'consequence_for_reference_machine': 'crash report AO_GammaIntensity=0 -> exponent exactly 1.0; candidate identity is the engine value for this machine. UI shows 1.00 for raw 0 (consistent with COL-17).',
        },
        'C3_constant_write_offsets': {
            'writer': 'frame function 0x10290c5c0 writes combine constants from the preset object (x22)',
            'map': {'gPostGamma': 'x22+0x30', 'gPostSaturation': '+0x34', 'gPostContrast': '+0x38', 'gPostBrightness': '+0x3c', 'gPostTintFactor': '+0x40', 'gPostTintColor': '+0x44', 'g_TerrainTintColor': '+0x7c', 'g_BloomTerrainCorrection': '+0x78 (=0.95)', 'g_ShadowStrength': '+0xa8', 'g_ShadowColor': '+0xac', 'g_VignetteIntensity': '+0xb8', 'g_VignetteBorder': '+0xbc', 'g_VignetteRadius': '+0xc0', 'g_CloudSize': '+0xb8?'},
            'preset_json_default': {'file': GAME + '/AgeOfEmpires2Data/resources/_common/terrain/colorcorrection_json/colorcorrection.json', 'sha256': sha(GAME + '/AgeOfEmpires2Data/resources/_common/terrain/colorcorrection_json/colorcorrection.json'), 'default_gamma_1.0': 1.0},
            'note': 'gPostGamma is written by the frame writer but the composite shader never reads cb0[4].y etc; shader uses cb0[4].x = g_OptionGammaIntensity for the gamma exponent (IL578). Verify constants actually consumed: cb0[1].w CC, cb0[1].y BloomTerrainCorrection, cb0[1].x ColorCorrectionIntensity -> NOT read by combine shader (only .w/.y/.x? see C4).',
        },
        'C4_cc_intensity_unused': {
            'claim': 'CombineTerrainSpriteSMP_ps reads cb0[1] at .w (IL566/IL13 CC flag), .x (IL13 g_OptionBloom flag) and .y (IL17 g_OptionBloomIntensity). cb0[1].z = g_OptionColorCorrectionIntensity (off 24, option 36 /200) has NO read in the shader text -> the five-step chain and everything else is NOT scaled by colour correction intensity in this shader.',
            'cb0_layout_first_two_vectors': 'cb0[0] off 0 g_default_transform; cb0[1] off 16: x=g_OptionBloom(16) y=g_OptionBloomIntensity(20) z=g_OptionColorCorrectionIntensity(24) w=g_OptionColorCorrection(28)',
            'artifact': 'work/p1-spec/p1-color/evidence/disasm/CombineTerrainSpriteSMP_ps.refl.txt offsets 16/20/24/28; asm IL13, 17, 566',
        },
        'C4b_terrain_precorrection': {
            'artifact': 'CombineTerrainSpriteSMP_ps.asm IL 12-19',
            'formula': 'c = t0.rgb; if (CC) c *= g_TerrainTintColor (cb0[11].xyz, off 176); if (g_OptionBloom != 0) c *= (1 - (1 - g_BloomTerrainCorrection) * g_OptionBloomIntensity);  [Bloom factor = 1 - (1-0.95)*1.0 = 0.95 when Bloom is on and preset=Default]',
            'quote': ['13: ne r1.xy, 0, cb0[1].wxww', '14: movc r2.xyz, r1.xxxx, cb0[11].xyzx, (1,1,1)', '15: mul r0.xyz, r0.xyzx, r2.xyzx', '16: add r0.w, -cb0[11].w, 1.0', '17: mul r0.w, r0.w, cb0[1].y', '18: mad_sat r2.xyz, r0.wwww, -r0.xyzx, r0.xyzx', '19: movc r0.xyz, r1.yyyy, r2.xyzx, r0.xyzx'],
            'conclusion_for_reference_machine': 'crash report: AO_Bloom=0, AO_ColorCorrection=1; Default preset terrain_tint_color=[1,1,1] -> both factors are identity for the reference frames. The candidate leaving pre-correction off is numerically right for this machine; it must be switched on for a user with Bloom enabled (0.95 terrain multiply).',
        },
        'C5_defaults': {
            'status': 'UNPROVEN (factory defaults)',
            'reference_machine_snapshot': {'source': 'playback/reference/evidence/crash-1-Age2CrashReport.txt L114-161',
                'AO_AntiAlias': 1, 'AO_Fog': 0, 'AO_Bloom': 0, 'AO_EdgeBlur': 0, 'AO_FogBorder': 0, 'AO_FogIntensity': 255, 'AO_BloomIntensity': 100,
                'AO_EdgeBlurIntensity': 100, 'AO_FogBorderIntensity': 100, 'AO_ColorCorrection': 1, 'AO_ColorCorrectionIntensity': 100,
                'AO_DistanceFog': 0, 'AO_DistanceFogIntensity': 100, 'AO_Vignette': 0, 'AO_VignetteIntensity': 100, 'AO_Unsharp': 0, 'AO_UnsharpIntensity': 100,
                'AO_GammaIntensity': 0, 'AO_GraphicsPreset': 4},
            'converted_reference_constants': {'g_OptionColorCorrection': 1, 'g_OptionColorCorrectionIntensity': 0.5, 'g_OptionBloom': 0, 'g_OptionBloomIntensity': 0, 'g_OptionVignette': 0, 'g_OptionVignetteIntensity': 1.0, 'g_OptionFog': 0, 'g_OptionFogIntensity': 2.55, 'g_OptionFogBorder': 0, 'g_OptionFogBorderIntensity': 1.0, 'g_OptionGammaIntensity': 1.0, 'g_OptionAntiAlias': 1, 'g_OptionEdgeBlur': 0, 'g_OptionUnsharp': 0},
            'where_user_values_live': 'AdditionalOptions.aop in VFS User Games profile (e.g. ~/Library/Application Support/Feral Interactive/Age Of Empires II/VFS/User/Games/Age of Empires 2 DE/76561198866294449/profile/AdditionalOptions.aop, 2078 bytes) - not plaintext (encrypted/compressed); not decoded this round.',
            'factory_defaults': 'Option registry rows carry name+id only; no default value column found in the 16-byte row. Defaults likely produced in code paths around the option getter when no saved value exists; NOT extracted this round.',
        },
    },
    'already_known_cross_refs': {
        'COL-19': 'work/p1-spec/p1-color/SPEC.md section 10: option->constant conversion table (÷100, ÷200, ÷66, gamma reciprocal)',
        'COL-18': 'surface formats and names table',
        'COL-16': 'colorcorrection.json Default values',
        'SP-28/SP-31': 'p1-sprites SPEC.md metadata/shadow surfaces and parity',
    },
    'runtime_plan': [
        'RenderDoc (or Xcode Metal frame capture / D3D11 PIX on Windows) one frame of a replay: dump g_SceneRGBTexture (+0x698), g_ModulationTexture (+0x6a0), g_MetaTexture (+0x6a8) at the CombineTerrainSpriteSMP draw, plus the RT blend state and the sprite pass vertex buffer (v1.w alpha and the flag).',
        'If a capture is impossible: static read of the D3D11->Metal blend-state factory for the sprite draw (callers of 0x102957e94 / submit at 0x1029561dc) to settle alpha blending; and the pass that writes +0x6a8 to settle meta content.',
        'Option defaults: read the option constructor / default registry in the binary, or run the game once with a fresh profile and dump the aop key-value table (raw option names are in the binary table above).',
    ],
}
os.makedirs(OUT, exist_ok=True)
json.dump(out, open(os.path.join(OUT, 'evidence.json'), 'w'), ensure_ascii=False, indent=1)
print('wrote evidence.json', os.path.getsize(os.path.join(OUT, 'evidence.json')))
