# R34 fog-shader 复核：CombineTerrainSpriteSMP_ps 两路雾权重的逐行推导

依据：`work/p1-spec/p1-fog/evidence/CombineTerrainSpriteSMP_ps.asm`（编号为程序行号），
`work/p1-spec/p1-fog/evidence/TerrainAttributes_ps.asm`；
常量槽位见 `work/p1-spec/p1-fog/SPEC.md` §8 与 `p1-color/evidence/disasm/CombineTerrainSpriteSMP_ps.refl.txt`。

## 1. 采样与"两路权重"的实际来源（行 20–53）

- 行 20：`sample r2, v1.xy, t1` —— r2.x = 属性纹理 x 通道，r2.y = 属性纹理 y 通道，r2.z = 光照贴图第一通道，r2.w = 第二通道。
- 行 24–26：`r3 = t2`（SceneRGB，rgb=场景色，a=场景覆盖），`r4 = t3`（调制，w=阴影原始量），`r5 = t4`（元数据）。
- 行 27–35：由 `r5.w` 算出棋盘奇偶布尔 → r0.w（阴影是否在此像素施加）。
- 行 36–46：阴影色与阴影权重的混合（与雾无关）。
- 行 47–53：**把场景覆盖（r3.w）混入属性通道**：
  - `r0.w = (r3.w > 0)`，`r2.w = (r3.w == 1.0)`（行 47–48）；
  - `r3.x=1, r3.y=r2.y, r3.z = (r3.w==1 ? 1 : r2.x)`（行 49–50）；
  - `r6.x=0, r6.y=r2.y, r6.z=r2.x`（行 51–52）；
  - `movc r2.xyw, r0.w, r3.zxzy, r6.zxzy`（行 53，目标 3 个分量取源 swizzle 的前三位）→
    - 源 r3.zxzy = (r3.z, r3.x, r3.z)；源 r6.zxzy = (r6.z, r6.x, r6.z)；而 r3.z 与 r6.z 都等于 `(scene a==1 ? 1 : attr.x)`、`r3.x=1`、`r6.x=0`；
    - 所以 `r2.x = r2.w = (scene a==1) ? 1 : attr.x`（与 a>0 与否无关），`r2.y = (scene a>0) ? 1 : 0`。
- 此后 r2.x、r2.w 不再被改写（行 509、527、528 只写 r2.z）；即**行 513–530 的两路"权重"其实是同一个标量，只是套了两条不同的分段曲线**。`r2.y` 是场景覆盖的 0/1 门控，但它不进入雾混合。
- 行 54–56：光照三项式只读 `r2.z`（属性 z），与雾权重无关。
- **结论**：着色器里并没有"attr.R=可见、attr.G=已探索"这样一对权重。参与雾混合的 `r2.w`、`r2.x` 同源，都是**属性纹理的 x 通道**，只在场景覆盖恰为 1 时被替换成常数 1；属性 y 通道（`r2.y` 原值）自第 53 行后不再使用。旧 SPEC §3.3 的两通道说法不成立（r33 round5 已怀疑）。

## 2. 属性 x 通道的输入由 FogBorder 开关决定（TerrainAttributes_ps 行 8–13）

`ne r0.x, 0, cb0[1].x`（g_OptionFogBorder）；`r0.yz = (G−0.5, R−0.5)`，R = byte0，G = byte1。
- 行 11：`r1.x = sat(1.5·(R−0.5)+0.5)`，`r1.y = sat(5·(G−0.5)+0.5)`
- 行 12：`r1.z = sat(2·(G−0.5)+0.5)`，`r1.w = sat(2·(R−0.5)+0.5)`
- 行 13：`o.xy = border ? (r1.x, r1.z) : (r1.w, r1.y)`

即：**边界开** → attr.x = f1.5(byte0 反射率)，attr.y = f2(byte1 可见码)；
**边界关** → attr.x = f2(byte0 反射率)，attr.y = f5(byte1 可见码)。
结合 FOG-01/上传代码：byte0=反射率（来自水体类型记录）、byte1=当前可见码（0/0x70/0xFF）、byte2=已探索码、byte3=高度倍率。
**边界开时参与权重的是反射率字节（byte0），不是可见码**；"已探索 0x70"只体现在 byte1=0x70 → f2 得 0.72。byte2 全流程未被 TerrainAttributes 读取。
由此需要再核实：运行时地形对象的水体类型索引（[obj+0xec]）、以及边界关时 attr.y 未被后续使用的后果（旧"两通道"结论作废）。

## 3. 噪声量（行 76–509）

- 噪声坐标（行 76–85）：`p.xy = (v1.xy · g_Res.xy) / (g_Res.zw · g_zoom) + FogScreenULOffsets`，若 `g_SpriteResolution == 1` 再乘 2，然后 `× g_fogCellSize`；三层频率的 z 都取 `g_Time`（行 85、188、396 的 swizzle 使后两层 z 乘 1）。
- 三层：n1 = 频率 (0.5,0.5) 梯度噪声（行 84–187），n2 = (4,4)（行 289–394），n3 = (8,8)（行 396–498）；每层 ×42。
- 行 499–501（原样）：`r4 = sat(42·n3·T + 42·n2·T)`；`r6 = sat(84·n2·T)`；`r5 = sat(84·n1·T)`，T = g_FogTintColor。
- 行 502–505：`k = 0.1·g_OptionFogIntensity`；`nvec[c] = k · ( r5[c] + 0.5·r4[c] + r6[c] )`（逐分量；行 503 的 swizzle `r4.xxyz`/`r6.xxyz` 把 x 通道复制到 y 位，逐通道核对结果为各分量对自身取值）。
- 行 506–512：`A = min(2·r4.x + 0.5·r6.x, 1)`；`B = min(r4.x + r6.x, 1)`；`r2.z = A·I`，`r4.x = B·I`，I = g_OptionFogBorderIntensity。

## 4. 两路权重的分段函数（行 513–530）

记 I = g_OptionFogBorderIntensity，`a = r2.w`，`b = r2.x`。
- 行 513–524 对 a：若 `0<a<0.5` → `W_a = 2a·I·A`；若 `a≥0.5 且 b<1` → `W_a = (2a−1)(1−I·A)+I·A`；否则 `W_a = a`（中间分支的守卫用的是 r7.y 即 b<1，按指令原样照录）。
- 行 525–529 对 b：若 `0<b<0.5` → `W_b = 2b·I·B`；若 `b≥0.5 且 b<1` → `W_b = (2b−1)(1−I·B)+I·B`；否则 `W_b = b`。
- 行 530：`movc r1.xz, r1.z(FogBorder), r8.xy(W_a,W_b), r2.wxw` → **边界开**两权重 = (W_a, W_b)；**边界关** = (r2.w, r2.x)（原值，不做分段与噪声加性）。注意"边界关"分支下仍会先算完噪声（因为门控 r0.w = FogBorder || Fog，默认 Fog 开时噪声仍算）。
- 行 506–512 的 A/B 是噪声量，只有在边界开时才进入权重。

## 5. 最终合成（行 531–543、546–549）

r0 = 进入雾段前的世界色（地形×光照→阴影/场景混合→颜色校正之前）。r3 = (1−v1.y)·DistanceFogColor（行 66–67）。
- 行 531–532：`r6 = 0.5·r3 + g_fogFadeAmount·r0`（cb0[8].x = g_fogFadeAmount；注意帧函数以颜色结构字段写入）。
- 行 533：`r4 = k·nvec + r6`（k=0.1·FogIntensity）。
- 行 534–535：`r4 = lerp(r0 → r4, W_a)`。
- 行 536：`r3 = 0.5·nvec + r3`。
- 行 537–538：`r3 = lerp(r4 → r3, W_b)`。
- 行 539–542：`r4 = g_FogWeakness·r0`；`r5 = (1−g_FogWeakness)·r0`；`r4 = W_a·r5 + r4 = r0·(W + W_a(1−W))`；`r4 = W_b·r4`。即边界关/雾色不启用时（行 543 的 else 分支）的最终颜色是 `W_b·r0·(W + W_a·(1−W))`（W = g_FogWeakness），**不是**简单的 `W_b·r0`。
- 行 543：`movc r3.xyz, r1.yyyy, r3.xyzx, r4.xyzx` → r1.y = (g_OptionFog ≠ 0)；雾色开关开时用行 537–538 的 `r3`，关时用行 539–542 的 `r4`。else 分支 546–549 是同一计算在未进入噪声/边界块时的形式（`r3 = (1−W)·r0·r2.w + W·r0`，再乘…），与 if 块内的 else 值一致。
- r2.x（行 544）= W_b（边界开）或 r2.x 原值，随后进入晕影（行 558–561）。

## 6. 尚未闭合的运行期输入（全部直接读常量缓冲，没有替代来源）

| 输入 | 槽位 | 写入证据 | 状态 |
|---|---|---|---|
| g_Time | cb0[4].w | 帧函数 0x10290c798..0x10290c7f8 取某资源/常量并加 `(帧号差)/[x22+0x88]` | 字段 [x22+0x88] 语义未命名；具体数值需运行期 |
| g_FogScreenULOffsets | cb0[6].xy | `scvtf [x26]/[x22+0x9c]`，x26 = x20+0x5a4（两个整数） | 来源未命名，运行期 |
| g_zoom | cb0[17].x | 0x16c 字段 | 写入者未定位 |
| g_SpriteResolution | cb0[17].y | 0x170 字段 | 写入者未定位 |
| g_Res | cb0[7].xyzw | 颜色结构+0x9c 等 | 默认 1920×1080 的配置值 |
| g_FogWeakness | cb0[4].z | 0x14c 字段 | 写入者不在选项映射内，未定位 |
| g_FogTintColor / g_fogCellSize / g_fogFadeAmount / g_OptionFogIntensity / g_OptionFogBorderIntensity | 配置/选项 | colorcorrection Default + 本机偏好 | 已证实（默认：0.25、2、0.5、2.55、1.0） |
| byte0 反射率的每格值 | 可见度纹理 | water_def.json（21 型） | 默认型 0/25、64/255、144/255 等；当前回放所用索引未定 |

## 7. 判定

- 着色器层面：权重函数已可写出（§4），最终合成已可写出（§5），不含拟合常数。
- 但输入层有上表五项未闭合，且属性通道归属取决于 FogBorder 开关并牵涉水体类型索引；任何在此刻接进页面的着色都会引入猜测值。因此**本轮不启用任何颜色层**，仅把推导与缺口固化；候选快照与现行逐字节相同。
