1030cae38: sub sp, sp, #0xd0
1030cae3c: stp d15, d14, [sp, #0x30]
1030cae40: stp d13, d12, [sp, #0x40]
1030cae44: stp d11, d10, [sp, #0x50]
1030cae48: stp d9, d8, [sp, #0x60]
1030cae4c: stp x28, x27, [sp, #0x70]
1030cae50: stp x26, x25, [sp, #0x80]
1030cae54: stp x24, x23, [sp, #0x90]
1030cae58: stp x22, x21, [sp, #0xa0]
1030cae5c: stp x20, x19, [sp, #0xb0]
1030cae60: stp x29, x30, [sp, #0xc0]
1030cae64: add x29, sp, #0xc0
1030cae68: mov x20, x2
1030cae6c: mov x21, x1
1030cae70: mov x19, x0
1030cae74: ldr x8, [x0, #0x20]
1030cae78: ldr x0, [x8, #8]
1030cae7c: bl #0x10337f164
1030cae80: ldr x8, [x19, #0x10]
1030cae84: ldrh w9, [x8, #0x20]
1030cae88: cmp w9, #0xb
1030cae8c: b.eq #0x1030cb504
1030cae90: cmp w9, #0x25
1030cae94: b.eq #0x1030cb504
1030cae98: ldrb w9, [x19, #0xf]
1030cae9c: cmp w9, #0x50
1030caea0: b.ne #0x1030caeac
1030caea4: ldr x9, [x19, #0x7b8]
1030caea8: cbnz x9, #0x1030cb504
1030caeac: ldrb w9, [x8, #0xfc]
1030caeb0: tbz w9, #1, #0x1030caebc
1030caeb4: ldrb w8, [x8, #0xf9]
1030caeb8: cbz w8, #0x1030cb504
1030caebc: str x0, [sp, #0x18]
1030caec0: ldrh w23, [x19, #0x140]
1030caec4: ldrh w24, [x19, #0x142]
1030caec8: ldr x8, [x19]
1030caecc: ldr x8, [x8, #0xd0]
1030caed0: mov x0, x19
1030caed4: blr x8
1030caed8: fcvtzs w22, s0
1030caedc: ldr x8, [x19]
1030caee0: ldr x8, [x8, #0xd8]
1030caee4: mov x0, x19
1030caee8: blr x8
1030caeec: fcvtzs w12, s0
1030caef0: cmp w22, w12
1030caef4: csel w13, w22, w12, lt
1030caef8: ldr x8, [x19, #0x10]
1030caefc: ldrb w9, [x8, #0xf9]
1030caf00: stp w24, w23, [sp, #8]
1030caf04: cbz w9, #0x1030caf38
1030caf08: mov w26, #1
1030caf0c: ldrh w9, [x19, #0x148]
1030caf10: ldrh w10, [x8, #0x86]
1030caf14: cmp w9, w10
1030caf18: b.ne #0x1030caf24
1030caf1c: mov x9, #0
1030caf20: b #0x1030caf90
1030caf24: ldrh w10, [x8, #0x88]
1030caf28: cmp w9, w10
1030caf2c: b.ne #0x1030caf80
1030caf30: mov w9, #1
1030caf34: b #0x1030caf90
1030caf38: mov w26, #0
1030caf3c: ldrh w9, [x8, #0x20]
1030caf40: mov w28, #1
1030caf44: cmp w9, #0x3f
1030caf48: b.hi #0x1030cb534
1030caf4c: mov w10, #1
1030caf50: lsl x10, x10, x9
1030caf54: mov x11, #0x620
1030caf58: movk x11, #0xa000, lsl #16
1030caf5c: movk x11, #0x342, lsl #32
1030caf60: movk x11, #0x2400, lsl #48
1030caf64: tst x10, x11
1030caf68: b.eq #0x1030cb3a0
1030caf6c: ldrb w9, [x19, #0x164]
1030caf70: cmp w9, #2
1030caf74: b.ls #0x1030cb3cc
1030caf78: mov w26, #2
1030caf7c: b #0x1030caf0c
1030caf80: ldrh w10, [x8, #0x8a]
1030caf84: cmp w9, w10
1030caf88: b.ne #0x1030cb3d8
1030caf8c: mov w9, #2
1030caf90: mov w28, #0
1030caf94: ldr s0, [x19, #0x150]
1030caf98: fcvtzs w13, s0
1030caf9c: add x9, x8, x9, lsl #2
1030cafa0: ldr s0, [x9, #0x8c]
1030cafa4: fcvtzs w12, s0
1030cafa8: mov w27, #1
1030cafac: stp w13, w12, [sp, #0x10]
1030cafb0: ldrh w8, [x8, #0x20]
1030cafb4: cmp w8, #0x31
1030cafb8: ccmp w8, #0x1b, #4, ne
1030cafbc: b.ne #0x1030cafc4
1030cafc0: mov w27, #1
1030cafc4: adrp x22, #0x1047df000
1030cafc8: ldr x22, [x22, #0x10]
1030cafcc: ldr x0, [x22]
1030cafd0: mov w1, #0x50
1030cafd4: bl #0x1028ebf54
1030cafd8: mov x23, x0
1030cafdc: ldr x0, [x22]
1030cafe0: mov w1, #0x74
1030cafe4: bl #0x1028ebf54
1030cafe8: mov x24, x0
1030cafec: ldr x0, [sp, #0x18]
1030caff0: mov x1, x19
1030caff4: bl #0x10340e098
1030caff8: mov x25, x0
1030caffc: ldrb w8, [x19, #0x14c]
1030cb000: tbnz w8, #0, #0x1030cb034
1030cb004: cmp w25, #0xf
1030cb008: b.ne #0x1030cb03c
1030cb00c: mov w22, #0
1030cb010: tbz w8, #5, #0x1030cb040
1030cb014: cmp w23, #2
1030cb018: b.eq #0x1030cb040
1030cb01c: adrp x8, #0x105708000
1030cb020: add x8, x8, #0x280
1030cb024: ldr x0, [x8]
1030cb028: bl #0x102cabfbc
1030cb02c: tbnz w0, #0, #0x1030cb03c
1030cb030: ldrb w8, [x19, #0x14c]
1030cb034: cmp w8, #0x11
1030cb038: b.ne #0x1030cb054
1030cb03c: mov w22, #0
1030cb040: cmp w23, #1
1030cb044: csinc w8, w27, wzr, eq
1030cb048: cmp w26, #1
1030cb04c: b.ne #0x1030cb06c
1030cb050: b #0x1030cb094
1030cb054: tst w8, #8
1030cb058: cset w22, eq
1030cb05c: cmp w23, #1
1030cb060: csinc w8, w27, wzr, eq
1030cb064: cmp w26, #1
1030cb068: b.eq #0x1030cb094
1030cb06c: tbnz w8, #0, #0x1030cb094
1030cb070: ldr x0, [x19, #0x20]
1030cb074: bl #0x103402048
1030cb078: tbnz w0, #0, #0x1030cb090
1030cb07c: ldr x0, [x19, #0x20]
1030cb080: ldr x1, [sp, #0x18]
1030cb084: mov w2, #1
1030cb088: bl #0x1034023a4
1030cb08c: cbz w0, #0x1030cb094
1030cb090: mov w22, #1
1030cb094: ldrb w8, [x19, #0xf]
1030cb098: cmp w8, #0x46
1030cb09c: b.lo #0x1030cb0e0
1030cb0a0: ldr x8, [x19, #0x10]
1030cb0a4: ldrh w8, [x8, #0x392]
1030cb0a8: and w8, w8, #0xfffe
1030cb0ac: cmp w8, #4
1030cb0b0: b.ne #0x1030cb0e0
1030cb0b4: ldr s0, [x19, #0x5e0]
1030cb0b8: fcvtzs w8, s0
1030cb0bc: ldr w9, [x19, #0x258]
1030cb0c0: cmp w9, w8
1030cb0c4: b.le #0x1030cb0dc
1030cb0c8: adrp x9, #0x1059ef000
1030cb0cc: add x9, x9, #0xa54
1030cb0d0: ldr w9, [x9]
1030cb0d4: add w9, w9, #0x64
1030cb0d8: str w9, [x19, #0x25c]
1030cb0dc: str w8, [x19, #0x258]
1030cb0e0: mov x0, x19
1030cb0e4: bl #0x1030cc9a8
1030cb0e8: mov x27, x0
1030cb0ec: cmp w25, #0xf
1030cb0f0: ccmp w23, #2, #4, eq
1030cb0f4: csinc w9, w22, wzr, ne
1030cb0f8: cmp w24, #0
1030cb0fc: csinc w8, w28, wzr, eq
1030cb100: tbnz w9, #0, #0x1030cb390
1030cb104: ldp w23, w25, [sp, #0x10]
1030cb108: cbz w8, #0x1030cb170
1030cb10c: ldr w8, [x19, #0x250]
1030cb110: cmp w8, w23
1030cb114: ccmp w23, w25, #0, ne
1030cb118: ccmp w23, #0, #4, lt
1030cb11c: b.eq #0x1030cb154
1030cb120: tbnz w28, #0, #0x1030cb130
1030cb124: ldr w9, [x19, #0x168]
1030cb128: cmp w9, #1
1030cb12c: b.lt #0x1030cb154
1030cb130: cmp w8, w23
1030cb134: b.le #0x1030cb150
1030cb138: adrp x8, #0x105708000
1030cb13c: add x8, x8, #0x280
1030cb140: ldr x0, [x8]
1030cb144: bl #0x102cabefc
1030cb148: add w8, w0, #0xbb8
1030cb14c: str w8, [x19, #0x254]
1030cb150: str w23, [x19, #0x250]
1030cb154: adrp x8, #0x105708000
1030cb158: add x8, x8, #0x280
1030cb15c: ldr x0, [x8]
1030cb160: bl #0x102cabefc
1030cb164: ldr w8, [x19, #0x254]
1030cb168: cmp w0, w8
1030cb16c: csinc w22, w22, wzr, ge
1030cb170: orr w8, w22, w27
1030cb174: tbz w8, #0, #0x1030cb504
1030cb178: adrp x24, #0x105708000
1030cb17c: add x24, x24, #0x280
1030cb180: ldr x0, [x24]
1030cb184: bl #0x102cabff4
1030cb188: cmp w23, #1
1030cb18c: b.lt #0x1030cb504
1030cb190: ldp w9, w8, [sp, #8]
1030cb194: add w8, w8, w21
1030cb198: add w9, w9, w20
1030cb19c: sxth w20, w8
1030cb1a0: sxth w21, w9
1030cb1a4: ldr x8, [x19, #0x10]
1030cb1a8: cmp w0, #3
1030cb1ac: mov w9, #0x108
1030cb1b0: mov w10, #0x5c
1030cb1b4: csel x9, x10, x9, eq
1030cb1b8: mov w10, #0x104
1030cb1bc: mov w11, #0x58
1030cb1c0: csel x10, x11, x10, eq
1030cb1c4: mov w11, #0x100
1030cb1c8: mov w12, #0x54
1030cb1cc: csel x11, x12, x11, eq
1030cb1d0: ldr s0, [x8, x9]
1030cb1d4: ldr s1, [x8, x11]
1030cb1d8: ldr s2, [x8, x10]
1030cb1dc: fminnm s3, s1, s2
1030cb1e0: fmov s4, #0.50000000
1030cb1e4: fcmp s3, s4
1030cb1e8: fcsel s9, s4, s2, mi
1030cb1ec: fcsel s10, s4, s1, mi
1030cb1f0: fadd s1, s10, s10
1030cb1f4: fcmp s0, s1
1030cb1f8: fcsel s8, s1, s0, mi
1030cb1fc: ldrb w9, [x19, #0xf]
1030cb200: cmp w9, #0x50
1030cb204: b.eq #0x1030cb21c
1030cb208: ldrh w8, [x8, #0x18]
1030cb20c: fmov s0, #1.50000000
1030cb210: fmul s0, s10, s0
1030cb214: cmp w8, #0x451
1030cb218: fcsel s8, s8, s0, eq
1030cb21c: ldr x8, [x19, #0x20]
1030cb220: ldr x8, [x8, #8]
1030cb224: ldr x23, [x8, #0x98]
1030cb228: fneg s11, s9
1030cb22c: add x1, sp, #0x26
1030cb230: add x2, sp, #0x24
1030cb234: mov x0, x23
1030cb238: mov v0.16b, v10.16b
1030cb23c: mov v1.16b, v11.16b
1030cb240: mov x3, x20
1030cb244: mov v2.16b, v8.16b
1030cb248: mov x4, x21
1030cb24c: bl #0x102fb16a4
1030cb250: fmov s12, #1.00000000
1030cb254: add x1, sp, #0x2e
1030cb258: add x2, sp, #0x2c
1030cb25c: fmov s2, #1.00000000
1030cb260: mov x0, x23
1030cb264: mov v0.16b, v10.16b
1030cb268: mov v1.16b, v11.16b
1030cb26c: mov x3, x20
1030cb270: mov x4, x21
1030cb274: bl #0x102fb16a4
1030cb278: add x1, sp, #0x2a
1030cb27c: add x2, sp, #0x28
1030cb280: fmov s2, #1.00000000
1030cb284: mov x0, x23
1030cb288: mov v0.16b, v10.16b
1030cb28c: mov v1.16b, v9.16b
1030cb290: mov x3, x20
1030cb294: mov x4, x21
1030cb298: bl #0x102fb16a4
1030cb29c: str wzr, [sp, #0x20]
1030cb2a0: fmov s9, #0.50000000
1030cb2a4: add x1, sp, #0x20
1030cb2a8: add x2, sp, #0x22
1030cb2ac: fmov s0, #0.50000000
1030cb2b0: fmov s1, #0.50000000
1030cb2b4: movi v2.2d, #0000000000000000
1030cb2b8: mov x0, x23
1030cb2bc: mov w3, #0
1030cb2c0: mov w4, #0
1030cb2c4: bl #0x102fb16a4
1030cb2c8: ldr x0, [x24]
1030cb2cc: bl #0x102ca1954
1030cb2d0: fmov s10, #2.00000000
1030cb2d4: fsub s0, s10, s0
1030cb2d8: fcmp s0, s12
1030cb2dc: fcsel s11, s12, s0, mi
1030cb2e0: ldr x0, [x24]
1030cb2e4: bl #0x102ca2680
1030cb2e8: cmp w0, #0
1030cb2ec: fcsel s13, s10, s12, ne
1030cb2f0: cmp w25, #1
1030cb2f4: b.lt #0x1030cb504
1030cb2f8: ldrh w20, [sp, #0x26]
1030cb2fc: ldr h12, [sp, #0x28]
1030cb300: ldr h10, [sp, #0x22]
1030cb304: ldr x0, [x24]
1030cb308: bl #0x102cabf58
1030cb30c: adrp x23, #0x105695000
1030cb310: add x23, x23, #0xe38
1030cb314: ldr x8, [x23]
1030cb318: cbz x8, #0x1030cb504
1030cb31c: fmov s0, #-1.00000000
1030cb320: fadd s0, s11, s0
1030cb324: fadd s0, s0, s0
1030cb328: fmov s1, #2.50000000
1030cb32c: fsub s1, s1, s13
1030cb330: fmadd s0, s0, s1, s13
1030cb334: fcvtzs w24, s0, #5
1030cb338: fcvtzs w8, s0, #2
1030cb33c: add w9, w24, w24, lsr #31
1030cb340: sub w9, w20, w9, lsr #1
1030cb344: str w9, [sp, #0x18]
1030cb348: sxth w25, w9
1030cb34c: sshll v0.4s, v12.4h, #0
1030cb350: scvtf s0, s0
1030cb354: fadd s1, s8, s9
1030cb358: sshll v2.4s, v10.4h, #0
1030cb35c: scvtf s2, s2
1030cb360: fmul s1, s1, s2
1030cb364: fmov s2, #-2.00000000
1030cb368: fmadd s0, s1, s2, s0
1030cb36c: fcvtzs w26, s0
1030cb370: sub w28, w26, w8
1030cb374: add w22, w28, #1
1030cb378: ldr s14, [x0, #0x16c]
1030cb37c: ldrsh w8, [x19, #0x1c0]
1030cb380: tbnz w8, #0x1f, #0x1030cb3e0
1030cb384: mov x0, x19
1030cb388: bl #0x1030cd158
1030cb38c: b #0x1030cb3e8
1030cb390: ldp w23, w25, [sp, #0x10]
1030cb394: orr w8, w22, w27
1030cb398: tbnz w8, #0, #0x1030cb178
1030cb39c: b #0x1030cb504
1030cb3a0: mov w10, #1
1030cb3a4: lsl x9, x10, x9
1030cb3a8: mov x10, #0x8180
1030cb3ac: movk x10, #1, lsl #32
1030cb3b0: movk x10, #0x8001, lsl #48
1030cb3b4: tst x9, x10
1030cb3b8: b.eq #0x1030cb534
1030cb3bc: ldrb w9, [x19, #0x164]
1030cb3c0: mov w26, #1
1030cb3c4: cmp w9, #3
1030cb3c8: b.hs #0x1030caf0c
1030cb3cc: mov w26, #0
1030cb3d0: mov w27, #0
1030cb3d4: b #0x1030cafac
1030cb3d8: mov w28, #0
1030cb3dc: b #0x1030cafa8
1030cb3e0: ldr x0, [x19, #0x20]
1030cb3e4: bl #0x10340b3fc
1030cb3e8: mov x20, x0
1030cb3ec: ldr x21, [x23]
1030cb3f0: scvtf s0, w25
1030cb3f4: fmul s8, s14, s0
1030cb3f8: sxth w8, w22
1030cb3fc: scvtf s0, w8
1030cb400: fmul s10, s14, s0
1030cb404: scvtf s0, w24
1030cb408: fmul s11, s14, s0
1030cb40c: sub w8, w26, w8
1030cb410: add w8, w8, #4
1030cb414: scvtf s0, w8
1030cb418: fmul s12, s14, s0
1030cb41c: fadd s9, s14, s14
1030cb420: ldp w9, w8, [sp, #0x10]
1030cb424: ucvtf s0, w9
1030cb428: ucvtf s1, w8
1030cb42c: fdiv s13, s0, s1
1030cb430: ldr x0, [x19, #0x20]
1030cb434: bl #0x10340b404
1030cb438: orr w1, w20, #0x80000000
1030cb43c: orr w2, w0, #0x80000000
1030cb440: mov x0, x21
1030cb444: mov v0.16b, v8.16b
1030cb448: mov v1.16b, v10.16b
1030cb44c: mov v2.16b, v11.16b
1030cb450: mov v3.16b, v12.16b
1030cb454: mov v4.16b, v9.16b
1030cb458: mov v5.16b, v13.16b
1030cb45c: mov w3, #-0x80000000
1030cb460: bl #0x1029145c4
1030cb464: ldrsb w8, [x19, #0x198]
1030cb468: cmn w8, #1
1030cb46c: cset w9, gt
1030cb470: and w9, w9, w27
1030cb474: cmp w9, #1
1030cb478: b.ne #0x1030cb504
1030cb47c: ldr w9, [sp, #0x18]
1030cb480: add w9, w24, w9
1030cb484: sub w9, w9, #1
1030cb488: add w10, w28, #0xf
1030cb48c: add w11, w26, #0xe
1030cb490: ldr x0, [x23]
1030cb494: sxth w10, w10
1030cb498: scvtf s0, w10
1030cb49c: fmul s1, s14, s0
1030cb4a0: sxth w9, w9
1030cb4a4: sub w9, w9, w25
1030cb4a8: scvtf s0, w9
1030cb4ac: fmul s2, s14, s0
1030cb4b0: sxth w9, w11
1030cb4b4: sub w9, w9, w10
1030cb4b8: add w9, w9, #4
1030cb4bc: scvtf s0, w9
1030cb4c0: fmul s3, s14, s0
1030cb4c4: and w8, w8, #0xff
1030cb4c8: ucvtf s0, w8
1030cb4cc: mov w8, #0xd70a
1030cb4d0: movk w8, #0x3c23, lsl #16
1030cb4d4: fmov s4, w8
1030cb4d8: fmul s5, s0, s4
1030cb4dc: adrp x8, #0x104d38000
1030cb4e0: add x8, x8, #0x160
1030cb4e4: ldrb w8, [x8]
1030cb4e8: orr w1, w8, #0x80000000
1030cb4ec: mov v0.16b, v8.16b
1030cb4f0: mov v4.16b, v9.16b
1030cb4f4: mov w2, #0x82
1030cb4f8: movk w2, #0x8000, lsl #16
1030cb4fc: mov w3, #-0x80000000
1030cb500: bl #0x1029145c4
1030cb504: ldp x29, x30, [sp, #0xc0]
1030cb508: ldp x20, x19, [sp, #0xb0]
1030cb50c: ldp x22, x21, [sp, #0xa0]
1030cb510: ldp x24, x23, [sp, #0x90]
1030cb514: ldp x26, x25, [sp, #0x80]
1030cb518: ldp x28, x27, [sp, #0x70]
1030cb51c: ldp d9, d8, [sp, #0x60]
1030cb520: ldp d11, d10, [sp, #0x50]
1030cb524: ldp d13, d12, [sp, #0x40]
1030cb528: ldp d15, d14, [sp, #0x30]
1030cb52c: add sp, sp, #0xd0
1030cb530: ret 
1030cb534: mov x27, x26
