# r33-fog round 5 — what the "state→colour table" really is (static, from macOS binary + game data)

## 1. Accessor 0x103245a00 returns a WATER TYPE RECORD, not a colour row
- `evid evidence/disasm ../../../../work... ` see `work/p1-spec/p1-fog/evidence2/disasm_table_accessor.txt` lines 72-98:
  0x103245a00: x9 = [global 0x1059eeaf8]; ldp x0,x9,[x9,#0x90]; compute count = ((end-begin)>>5)*0x38e338e3;
  if (idx < count) return x0 + idx*0x120 (else last element; -1 → last element). Empty → 0.
  → 21 elements of 0x120 B = 21 water_types of water_def.json (21 entries, "Default" first).
- call site 0x10323ad98: `ldr w0,[x21,#0xec]` (index field of the terrain object) → accessor. 0x103236664 increments [obj+0xec].
- 0x10323ada4: `umaddl x8, w24(category 0..6), w27(0xc), x0` → x8 = record + category*12.
  ldp w9,w10,[x8,#0x18] → byte0 = [rec+0x18+cat*12], w10 → byte3 = [rec+0x1c+cat*12]; ldr w8,[x8,#0x20] → category buffer = [rec+0x20+cat*12].
  i.e. an INLINE array of 7 structs × 12 B starting at rec+0x18, three consecutive u32 per entry.
  Indices 0..6 = water_types_def[7] of the water type: land, walkable, shallow, normal, deep, ocean, shoreless (water_def.json).
  Current app.js tableEntry(table, category) = table[category*0xc+0x18], [+0x1c], [+0x20] is INDEX-CORRECT for a 0x120 record.
  installTable slicing 0x120 keeps what is needed. (No stride bug.)

## 2. Field names (strings beside parser 0x103242c14)
- 0x10420c9f7 "water_types", 0x10420ca03 "water_type_name", 0x10420ca25 "normalFileName", 0x10420cb94 "height_mult", 0x10420cba0 "reflectivity", 0x104094fa6 "opacity".
- parser 0x1032446cc/0x103244744/0x1032447b8: umull x8, idx(w26), w25(0xc); stores w0 to ptr+idx*12;
  ptrs loaded from [sp+0x28] (=record+0x1c), [sp+0x20] (=record+0x18), [sp+0x18] (=record+0x20) built at 0x103242f48-0x103242f64.
  Name order in debug branch: "height_mult"→+0x1c, "reflectivity"→+0x18, "opacity"→+0x20.
  → byte0 = reflectivity, byte3 = height_mult, category-buffer byte = opacity (third u32).
- Default water type values (water_def.json): land(0,25,0) walkable(64,255,24) shallow/normal/deep/ocean(144,255,32) shoreless(64,255,10) as reflectivity/height_mult/opacity.
- All 21 water types in water_def.json have 7-entry water_types_def with same three ints per entry.
- Conclusion: FOG-04/05's "调色表" is the water definition record. It is NOT a fog colour palette; no rgb there.
  Its values ARE statically readable from the shipped game data water_def.json (values depend on active water type index [obj+0xec]; default 0).

## 3. What feeds the visibility texture channels (update loop 0x10295f024-0x10295f09c)
- code == 0xF → byte1 = 0xFF (csetm eq of cmp 0xf); byte2 = 0xFF (csetm ne of cmp 0)
- code != 0 (and != 0xf) → byte1 = 0, byte2 = 0xFF. 0x40 special-cased → byte1=byte2=0x70.
- byte0/byte3 = written by upload 0x10323ab48 (above): reflectivity, height_mult of the cell's water class.
- visibility texture RGBA order = (byte0=reflectivity, byte1=visible-flag 0xFF/0x70/0, byte2=explored-flag 0xFF/0x70/0, byte3=height_mult).

## 4. TerrainAttributes_ps (evidence T0 = g_VisibilityTexture, sample → r1.xyzw = (R,G,B,A)=(b0,b1,b2,b3))
- r0.yz = (r1.y-0.5, r1.x-0.5) = (G_in-0.5, R_in-0.5)
- r1.xy = sat(r0.zy*(1.5,5)+(0.5,0.5))  → (f1.5(R_in), f5(G_in))
- r1.zw = sat(r0.yz*(2,2)+(0.5,0.5))    → (f2(G_in), f2(R_in))
- movc o0.xy = border ? (r1.x, r1.z) : (r1.w, r1.y)
  ⇒ border on: attrR = f1.5(input R=byte0=reflectivity); attrG = f2(input G=byte1=visible flag)
  ⇒ border off: attrR = f2(byte0); attrG = f5(byte1)
- So attr x comes from the reflectivity byte (byte0) and attr y from the visible flag (byte1). NOT "R=visible, G=explored" as SPEC §3.2/§3.3 stated.
  (SPEC wrote "R=visibility, G=explored" — the input R is byte0 = reflectivity in the record; G is byte1 = visible flag.
   byte2 = explored flag is never read by TerrainAttributes; explored appears only through code 0x80→G=0/hidden and 0x40→0x70.)

## 5. CombineTerrainSpriteSMP_ps final weights (lines 506-543, 561-581) — corrected reading
- r1.zw at line 72 re-set: r1.z = (g_OptionFogBorder cb0[3].x != 0), r1.w = (g_OptionVignette cb0[3].z != 0).
- line 530: movc r1.xz, r1.zzzz, r8.xxyy, r2.wxw  → border ON uses (r8.x,r8.y); border OFF uses (r2.w,r2.x).
  At that point r2.w/r2.x were overwritten at 48/52/53 from r3.w (t2 g_SceneRGBTexture alpha ==1?) and r0.w (meta noise boolean from t4) → NOT attribute channels.
  The attribute-derived weights live in r2.w = attr alpha? (r2 = t1 sample = attribute tex: r2.xy = attr xy, r2.zw = lightmap1/2).
  Line 513-529: conditions use r2.w (lightmap2?) and r2.x (attr x); r6.xz/r7.xy compare to 0.5/1.0. → unresolved which weight is fog/explored
  (this needs a dedicated pass; do NOT trust SPEC §3.3 "two-channel weights from attribute R/G" without re-check).

## 6. Fog colour itself
- g_FogTintColor cb0[5] (+80) default (0.25,0.25,0.25) from colorcorrection.json is the fog colour the Combine shader mixes toward, plus procedural noise ×g_OptionFogIntensity×0.1; distance fog g_DistanceFogColor; these are all in colorcorrection.json and shader constants. No per-cell colour table exists.
