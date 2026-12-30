# R44-sprites 报告：SP-17 / 19 / 31 三通道未接输入取证

日期：2026-12-28。工作目录：`playback/game-ui/work/r44/sprites/`。
基线：`playback/game-ui/public/`（app.js `494cd0d5…`、index.html `68584084…`、app.css `868f40f1…`、colorcompose.js `3f190494…`、colorlight.js `8a22c920…`，本轮只读，未改动）。
本轮性质：**只读取证**。候选仅含一份“数据 + 纯公式函数”的参考模块 `cand/sprites-r44-ref.mjs`，不接入网页，不改公开默认。

## 1. 逐条核对结论

| 规则 | 台账（R41） | 本轮取证结果 | 本轮动作 |
|---|---|---|---|
| SP-17（tint 段） | PARTIAL：常量来源未定 | **`g_spriteTintColors` 的运行时数值已找到**：它是程序镜像内的**静态常量表**，不是对象字段（`0x104d2fab8`，8 个 float4，`__DATA`）。读取函数 `0x10290a71c` 按 `idx<8` 取第 idx 项（越界取第 0 项），每绘制一个精灵层由 setter 整块 8×16 字节上传到着色器（唯一调用 `0x102958054`）。脉动频率常量 `0.0025` 已在 SP-30 内联证实。 | 数值与 tint 公式落进参考模块并自测；**不接默认**：顶点输入 `v1.z`（tint 索引）仍不在当前数据中，无索引则该段永不触发。 |
| SP-17（颜色校正段） | PARTIAL：CC 总开关与通道输入未证 | **`g_optionColorCorrection` 的来源已闭合到选项**：setter 以 `G+0x10` 为参数调用 getter `0x102906f98`（`0x102957fac add x0,x24,#0x10`）。getter 内部先调选项读取入口 `0x1028ebf54(…, 0x23)`，在选项表 `0x1049c7300` 第 40 行核对 `选项号 35 = AO_ColorCorrection`：选项开着取 `[x0+0x7c]` 三个 float，同时 x1 bit32 = `([x0+0x84] != 0)`；选项关则改从 `[[x0+0x2c0]+0x7c]` 取。setter `0x102957fb0` 按 x1 bit32 写 `g_optionColorCorrection` 为 1.0 或 0.0，`0x102957fe4` 把 x0 指向的 3 个 float 写入 `g_terrainTintColor`。 | 来源链已接上（选项号↔名称↔写入点）；**不接默认**：着色段的逐顶点使能 `v6.w`（非 pass3 时取输入 `COLOR2.w`）没有数据来源；预设对象最终取哪一套预设（`colorCorrectionType`）仍未追。 |
| SP-13（damage） | ABSENT | 两层图实证已补齐：①全量素材包 1306 个精灵中 **262 个带 damage 层**，其中 **239 个与网页在用 368 个精灵重合**；网页元数据 `game-ui/data/assetpack/sprite-*.json` 仍 0 个带 damage 页。②损坏图集实测不是单通道蒙版：样本 `9006/atlas-damage.png` 为 RGBA，R/G/B 三通道各自独立覆盖（非零覆盖 29734/20913/20246 像素，全三通道 13062），与着色程序按 `r2.xyz` 三个权重分别赋值一致。 | 公式与强度上限落进参考模块并自测；**不接默认**：强度输入 `v2.x`（`COLOR1.x`）来源仍未证（U-C），网页元数据也无该页。 |
| SP-19 / SP-31（阴影） | PARTIAL：写入端混合与 meta 写端未证 | 本轮未找到新证据：meta 奇偶函数、阴影 pass 输出 `(s,s,s,s)`、阴影表面每帧清零与合成端权重均与此前一致；`g_ShadowStrength` 属预设对象字段（+0xa8，Default 1.0），非用户选项。 | 不改。写入端混合（U-A/U-B）仍是最需运行期证据的一项。 |

## 2. 依据（地址均为已安装 macOS 版程序镜像内的虚拟地址，只读读取）

1. **tint 表**：`0x10290a71c lsl w8,w1,#2; cmp w1,#8; csel …; adrp x9,0x104d2f000; add x9,x9,#0xab8; add x0,x9,w8,uxtw #2; ret`（`evidence/r44-tint-getter.txt`）。表内容按 float32 读出：`[0,0,0,0] / [1,0,0,0.75] / [0,0,0,0.5] / [1,1,1,0.3] / [1,1,1,0.15] / [1,1,0.2,0.45] / [0.8,0.65,0.65,0.6] / [0.3,0.3,0.3,0.7]`（原始字节见 `results/evidence.json` 的 `spriteTintColors.raw_hex`）。全镜像只有 `0x102958054` 一处 `BL` 调用它（此前已扫）。
2. **tint 公式**：`playback/engine-spec/shader/evidence/disasm/SpritesSLD_ps.asm` IL 168-182：`idx=int(v1.z)≥1` 才执行；`idx≤2` 时 `k=((sin(t*0.0025)+0.9)*0.27+0.4)*色.a`，否则 `k=色.a`；`rgb=rgb*(1-k)+色.rgb*k`。
3. **CC 开关链**：`0x102906f98` 头部 `mov w1,#0x23; bl 0x1028ebf54`（`evidence/r44-option-getter.txt`）；选项表逐行 16 字节 `[名字指针(低32位+高32位)、选项号、0]`，第 40 行号=35、名 `AO_ColorCorrection`（`results/evidence.json` 的 `optionTable`）；`0x102957fb0–0x102957fe4`（`evidence/r44-setter-cc.txt`）：`tst x1,#0x100000000; fcsel s0,1.0,0.0` → `g_optionColorCorrection`，`memcpy(g_terrainTintColor句柄, sp+0x18, 12)`。
4. **damage 公式**：`SpritesSLD_ps.asm` IL 188-220：`v2.x>0` 才采样 `t5..t8`（按 `v5.w` 切片）；`w = clamp( r* sat(2d) + g*sat(2(d-0.25)) + b*sat(2(d-0.5)), 0, 0.65 )`；`rgb *= 1-w`。
5. **damage 图集数据**：`results/evidence.json` 的 `damageLayers`、`damageAtlasSample`（自写纯 Python PNG 解码器，见 `scripts/extract_evidence.py`）。
6. **顶点属性对应**：`playback/engine-spec/shader/README.md` §3.2（VS `SpritesSLD_vs`：`COLOR`=.x 队色索引/.y outline 索引/.z tint 索引/.w alpha；`COLOR1.x`=damage 强度；`COLOR2`/`TEXCOORD2`= terrainAttr 模式/outline 模式/clip depth）。

## 3. 候选与自测

`cand/sprites-r44-ref.mjs`（仅导出纯函数与常量，不被任何页面加载）：
- `SPRITE_TINT_COLORS`（8×float4，按二进制逐位读回）、`TINT_PULSE_FREQ=0.0025`、`DAMAGE_MAX_WEIGHT=0.65`；
- `spriteTintWeight(idx,timeMs)`、`applySpriteTint(rgb,idx,timeMs)`；
- `damageWeight(d,atlas)`、`applySpriteDamage(rgb,d,atlas)`。

自测 `node scripts/test_ref.mjs` → 22 项全过（`logs/test-ref.log`）：表长度与数值、索引 0/负值关闭、固定项与脉动项在 sin=±1 的手算值、tint 合成、damage 三段阈值（0.2/0.3/0.4/1.0）、钳位 0.65、乘性变暗。`node --check` 通过。
**是否建议并默认**：不并默认、不建议并默认。三项缺的都是输入而非公式：
- tint 索引 `v1.z` 不在角色行数据里（`server/scene-reader.mjs` 的 24 字段无此字段）；
- damage 强度 `v2.x` 无来源（U-C），且网页元数据未带 damage 页；
- CC 的逐顶点使能 `v6.w` 无来源。
按“无依据不进入正式版”保留在参考模块，待数据通道补上后可直接复用。

## 4. 未证边界（逐项保留）

- tint：`g_spriteTintColors` 常数值已证；**触发时间与对象**（哪些状态用 idx 1/2/3…7）未证；`g_timeMillis=0x102a32d84` 是全局毫秒时钟，其更新源未追。
- CC：选项号 35 的名称已证；运行期预设对象 `[obj+0x7c]/[obj+0x84]/[obj+0x2c0]` 的写入方未追；哪套预设被选（COL-U-07）未证；顶点 `v6.w` 未证。参考机快照 CC=1、terrain_tint_color=[1,1,1] 仍只是参考机状态，不是出厂默认。
- damage：262 精灵的 damage 图集存在且是三通道权重图；强度 `v2.x` 的对应游戏状态字段未证（U-C）；网页数据未导出 damage 页与 damage UV/slice。
- 阴影：写入端混合与 meta 写端仍无静态证据（U-A/U-B）。

## 5. 交付物

`REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`、`cand/sprites-r44-ref.mjs`、`results/evidence.json`、`scripts/extract_evidence.py`、`scripts/scan_bin.py`、`scripts/test_ref.mjs`、`logs/test-ref.log`、`evidence/r44-*.txt`（5 份新增反汇编摘录，原 7 份保留）。
