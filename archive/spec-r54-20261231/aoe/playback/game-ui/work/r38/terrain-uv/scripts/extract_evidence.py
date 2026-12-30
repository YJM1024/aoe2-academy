#!/usr/bin/env python3
"""R38 terrain-uv: read-only static evidence extraction (game data + existing disasm evidence).
Writes results/evidence.json. Does NOT start any game, does NOT modify game files or public/.
"""
import os, json, struct, hashlib

ROOT = os.path.expanduser("~/Library/Application Support/Steam/steamapps/common/AoE2DE/AgeOfEmpires2Data/resources/_common")
WORK = "/Users/yangjunmin/dsh-workspaces/aoe"
OUT = os.path.join(WORK, "playback/game-ui/work/r38/terrain-uv/results/evidence.json")
res = {"schema": "r38-terrain-uv/evidence/1"}

# --- 1) shipped terrain DDS headers: mip count / flags ---
dds = {}
texdir = os.path.join(ROOT, "terrain/textures/2x")
for f in sorted(os.listdir(texdir)):
    if not f.endswith(".dds"): continue
    p = os.path.join(texdir, f)
    with open(p, "rb") as fh: h = fh.read(128)
    magic, size, flags, height, width, pitch, depth, mips = struct.unpack_from("<4s7I", h, 0)
    caps = struct.unpack_from("<I", h, 108)[0]
    dds[f] = {"bytes": os.path.getsize(p), "width": width, "height": height, "mip_count": mips,
              "flags": hex(flags), "caps": hex(caps),
              "DDSCAPS_MIPMAP": bool(caps & 0x400000), "DDSCAPS_COMPLEX": bool(caps & 0x8),
              "DDSD_MIPMAPCOUNT": bool(flags & 0x20000),
              "sha256_128B_header": hashlib.sha256(h).hexdigest()[:16]}
def _mip_bytes(w, h, n):
    # DXT1 (BC1): 8 bytes per 4x4 block, block counts round up; small levels are 1 block
    t = 0
    for i in range(n):
        ww = max(1, w >> i); hh = max(1, h >> i)
        t += ((ww + 3) // 4) * ((hh + 3) // 4) * 8
    return t

for f, v in dds.items():
    data = v["bytes"] - 128
    levels = [n for n in range(1, 13) if _mip_bytes(v["width"], v["height"], n) == data]
    v["data_payload_bytes"] = data
    v["data_levels_if_bc1_chain"] = levels[0] if levels else None
    v["d3d11_heuristic_min_filter_available_levels"] = max(1, v["mip_count"]) if v["mip_count"] else 1
res["dds"] = dds

# --- 2) shader lines (shipped Mac d3d11 bytecode, as disassembled in existing evidence) ---
EV = os.path.join(WORK, "work/p1-spec/p1-terrain/evidence")
def grab(name, needles):
    p = os.path.join(EV, "disasm", name)
    out = []
    for ln in open(p, encoding="utf-8", errors="replace"):
        if any(n in ln for n in needles): out.append(ln.rstrip("\n"))
    return {"file": p, "lines": out}
res["shader"] = {
    "TerrainSolid_vs.txt": grab("TerrainSolid_vs.txt", ["dcl_input", "dcl_output", "div o1", "mov o1.xy", "dcl_constant_buffer"]),
    "TerrainBlend_vs.txt": grab("TerrainBlend_vs.txt", ["dcl_input", "dcl_output", "div o1", "mov o1.xy", "mov o2.xy"]),
    "TerrainSolid_ps.txt": grab("TerrainSolid_ps.txt", ["dcl_input", "dcl_sampler", "dcl_resource", "sample", "mov o0"]),
    "TerrainSolidLayer_ps.txt": grab("TerrainSolidLayer_ps.txt", ["dcl_input", "dcl_sampler", "dcl_resource", "sample", "mul r1", "mad o0"]),
    "TerrainBlend_ps.txt": grab("TerrainBlend_ps.txt", ["dcl_input", "dcl_sampler", "dcl_resource", "sample", "lt r0.w", "mov o0"]),
    "TerrainAttributes_ps.txt": grab("TerrainAttributes_ps.txt", ["dcl_input", "dcl_sampler", "sample"]),
}
# searches proving no explicit LOD/bias instructions in these shaders
lod = {}
for name in ["TerrainSolid_ps.txt", "TerrainSolidLayer_ps.txt", "TerrainBlend_ps.txt", "TerrainAttributes_ps.txt"]:
    txt = open(os.path.join(EV, "disasm", name), encoding="utf-8", errors="replace").read()
    lod[name] = {"sample_level": ("sample_level" in txt), "sample_bias": ("sample_bias" in txt),
                 "sample": txt.count(": sample "), "sample_index": ("sample_index" in txt)}
res["lod_ops"] = lod
# reflection sampler names (exact sampler bound per texture)
refl = {}
for name in ["TerrainSolid_ps.json", "TerrainSolidLayer_ps.json", "TerrainBlend_ps.json", "TerrainAttributes_ps.json"]:
    p = os.path.join(EV, "reflection", name)
    lines = [l.strip() for l in open(p, encoding="utf-8", errors="replace") if " t/s " in l]
    refl[name] = lines
res["reflection_bindings"] = refl

# --- 2b) hashes of the implementation baseline read (not modified) ---
import subprocess
app = os.path.join(WORK, "playback/game-ui/public/app.js")
res["baseline_sha256"] = hashlib.sha256(open(app, "rb").read()).hexdigest()
res["baseline_bytes"] = os.path.getsize(app)

# --- 3) CPU vertex generator instruction windows (existing disasm, VA + text) ---
DEF = os.path.join(WORK, "work/p1-spec/p1-terrain/evidence2/disasm")
def win(name, start, end):
    out = []
    for l in open(os.path.join(DEF, name), encoding="utf-8", errors="replace"):
        if ":" not in l: continue
        try: a = int(l.split(":")[0].strip(), 16)
        except ValueError: continue
        if start <= a <= end: out.append(l.rstrip("\n"))
    return out
res["cpu_uv"] = {
    "note": "Mac Mach-O VA base 0x100000000; vertex sampler 0x10295a1d4 writes UV to [rec+0x18]/[rec+0x1c]; vertex fill 0x10295a3d4 computes fmod(col/row,10)/10 and +1 phase for adjacent strips",
    "vertex_sampler_uv_region": win("fn_0x10295a1d4_vertex.txt", 0x10295a1d4, 0x10295a250),
    "vertexfill_row_fmod": win("fn_0x10295a3d4_vertexfill.txt", 0x10295a484, 0x10295a4dc),
    "vertexfill_col_fmod": win("fn_0x10295a3d4_vertexfill.txt", 0x10295a4e0, 0x10295a4f8),
    "vertexfill_plus1_phase": win("fn_0x10295a3d4_vertexfill.txt", 0x10295a5cc, 0x10295a5f4),
}
json.dump(res, open(OUT, "w"), ensure_ascii=False, indent=1)
print("wrote", OUT, "dds:", len(dds), "mips:", sorted({v["mip_count"] for v in dds.values()}))
