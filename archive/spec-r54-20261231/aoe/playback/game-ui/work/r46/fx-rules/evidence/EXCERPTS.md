# Evidence excerpts (read-only source: work/p1-spec/p1-overlays/evidence/disasm/orig_HealthBarDraw_1030cae38.asm)

## Damage-window state update (0x1030cb108–0x1030cb174)

    1030cb10c: ldr w8, [x19, #0x250]        ; last integer HP
    1030cb110: cmp w8, w23                  ; w23 = current integer HP (from 0x1030cb0b8.. or [sp+0x10])
    1030cb144: bl  #0x102cabefc             ; world clock (ms)
    1030cb148: add w8, w0, #0xbb8           ; expiry = clock + 3000
    1030cb14c: str w8, [x19, #0x254]
    1030cb150: str w23, [x19, #0x250]
    1030cb154..16c: clock(); cmp w0, w8 ; csinc w22, w22, wzr, ge
    ; -> w22 = 1 when clock < expiry (strictly before expiry)

## Integer HP for the comparison

    1030cb0b8: fcvtzs w8, s0                ; float hp -> int (truncate toward zero)
    1030cb0b4: ldr s0, [x19, #0x5e0]        ; class >= 0x46 building branch only

## Other gates in the same function (not yet mapped to replay rows)

- 0x1030cb0ec–0x1030cb0f4: w9 = (rel != 0xF) && (M == 2) ? w22 : 1 ; w24==0 -> w8 = w28
- 0x1030cb0e0 / 0x1030cc9a8: w27 = helper(entity) — own/selected path; class < 0x46 always returns 0 in this helper
- 0x1030cb170: (w22 | w27) == 0 -> skip
- 0x1030cb188 / 0x1030cb2f0: hp < 1 / maxHp < 1 -> skip
- 0x1030cae88 / 0x1030cae90: type 0x0b / 0x25 -> skip

## Caller-per-frame meaning

The engine updates [e+0x250]/[e+0x254] inside the per-frame draw for every entity it visits, so the fields are
always live. The web viewer only draws the frame the user visits; ST.hpDamage starts empty after a seek.
