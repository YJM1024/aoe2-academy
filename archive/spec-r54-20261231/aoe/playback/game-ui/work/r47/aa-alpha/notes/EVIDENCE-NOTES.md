# R47-AA-ALPHA 取证笔记（内部）

## 任务
COL-12 抗锯齿输入透明度语义：原版 AA 的输入 = 合成程序输出（Scene Surface alpha = CombineTerrainSpriteSMP_ps.asm :581 `mov o0.w, r2.y` = (t2.rgb? no) t2 场景 RGB 纹理 alpha > 0 的布尔覆盖度）。R46 候选由 R42 scene 2D canvas alpha 求布尔覆盖度。查清两者的语义差距并修正 ?aa=1 候选。

## 已确认（前一段取证）
1. AA 的 c.w 来自 Scene Surface（屏幕分辨率 B8G8R8A8_UNORM，由合成 CombTerrainSpriteSMP 写 +0x6b0）。合成 o0.w = r2.y；r2.y 在 :53 设成：t2.w（场景 RGB 纹理 alpha）>0 时 = 1.0（:50 mov r3.x,1; :49/:53 取 r3.z→r2.x? 见下），否则 = 0（:51 mov r6.x,0）。
   具体：r0.w(:47)= t2.w>0；r2.w(:48)= t2.w==1；r3.yz(:49)= if(eq) (1,1) else (r2.y,r2.x)（t1 地形属性 x,y）；r3.x=1；r6.yz=(r2.x,r2.y)（t1 x,y）；r6.x=0；:53 r2.xyw = r0.w ? r3.zxzy : r6.zxzy → r2.x = r0.w? r3.z : r6.z ; r2.y = r0.w? r3.x : r6.x = r0.w?1:0 ; r2.w = r0.w? r3.y : r6.y。之后 r2.z 写光照度。:581 `mov o0.w, r2.y` ⇒ **Scene Surface alpha = (t2 场景RGB纹理 alpha > 0) ? 1 : 0**。注意 r2.x 用于地形属性（:53 后 r2.x 是属性选择），r2.y 是布尔。
2. t2 = Scene RGB Texture 是 2W×2H B8G8R8A8_UNORM 表面，由精灵渲染写入（解包坐标 :21-23 v1*0.5/g_zoom + g_smpUVoffset）；采样用 s1 双线性（:24）。
3. SpritesSLD/Sprites 主图：alpha<0.5 丢弃，保留后 alpha=1，再乘顶点 alpha 系数；顶点 alpha 可能非 1（地形属性光照模式≥2 时 rgb 与 alpha 同乘系数）。
4. R42 候选 scene canvas：1920×1080 透明 2D canvas，drawImage 精灵（canvas 会自己做抗锯齿 alpha，半透明边缘）→ alpha 是部分覆盖值，不是二值；而且坐标在屏幕分辨率上（不是 2x 超采样）——但「>0 取布尔」后差别主要在 2x 超采样是否改变边缘 >0 的区域。
5. R46 候选 FS_COV 用 texelFetch(uScene, ivec2(gl_FragCoord.xy),0).a > 0 → 正好是布尔覆盖度。即 R46 已按「>0 则 1」语义实现。**待核**：R46 FS_AA 的 GLSL 转写与 asm 不一致：r2 = wv*((aLR+c+c)*0.166667 - c)+c，asm :35/:40 是 r2 = wv*( (L+R+c)/3?? )：看 asm :26 r4 = 2*(L+R)+2c → r2.xyzw = r4*0.166667 - c = (L+R+c)/3 - c → :40 r2 = wv*r2 + c ✓ 与 GLSL 写法 wv*((aLR+2c)*0.166667 - c)+c 一致（(L+R+2c)/6? no: aLR=L+R; (L+R+2c)*0.166667 = (L+R+2c)/6 = (L+R+c+c)/6 = (L+R+2c)/6 vs (L+R+c)/3 = (L+R+c)*0.166667*2 Hmm 0.166667*2=0.333333=(1/3) ✓ 所以 (aLR+2c)*0.166667 = (L+R+c)*1/6+... 需算：(L+R+c)/3 = (L+R+c)*0.333333 = (aLR + c)*0.333333. GLSL 写 (aLR + c.rgb + c.rgb)*0.166667? 该行是 `((aLR+c.rgb+c.rgb)*0.166667)-c.rgb` = (L+R+2c)/6 ≠ (L+R+c)/3 − c。(L+R+2c)/6 = (L+R+c)/3 − c/3。差 −c+c/3=−2c/3。**这是 R46 GLSL 的真 bug**！需修正 GLSL 为 `((aLR+c.rgb)*0.333333)` 或 `(aLR+c.rgb+c.rgb)*0.166667? ` no.
   正确：t2 = r4b*0.166667 − c，r4b = 2*(L+R)+2c → = (2L+2R+2c)/6 − c = (L+R+c)/3 − c = (aLR + c)*0.3333333 − c。
   GLSL R46 现有：wv*(((aLR+2c)*0.166667)) − c)?? 实际字符串 'vec4 r2=vec4(wv*(((aLR+c.rgb+c.rgb)*0.166667)-c.rgb)+c.rgb, c.a);' → ((L+R+2c)/6 − c) 错。 同样 r0: asm :41 r1 = r1s − r2, r1s = r1*0.166667, r1 = 2*(T+B)+2c → r1s=(T+B+c)/3 ✓; GLSL '((aTB+c.rgb+c.rgb)*0.166667)-r2.rgb' 同错。
   → **R46 的 GLSL 与 JS 闭式/evalAsm 不一致**（JS 闭式用 (T+B+c)/3 ✓）。这解释了 18 帧结果下降的原因之一（也是 9,600 采样单元测试只测 JS 的缘故）。
6. n1 GLSL 'n1=dot((aTB*2.0+c.rgb*2.0)*0.166667' = (T+B+c)/3 ✓（aTB*2=2(T+B)；+2c → /6 → (T+B+c)/3 ✓ 对的）。n2 ✓。所以只有 r2/r0 两行错。
7. e1: asm :18/:20/:21/:22/:23 r2 = 2*(T+B) − 4c; abs; *0.25; dot 0.33; *3−0.1 ✓ GLSL 同。wh=clamp(e2/n2)*0.5 ✓。
8. R46 FS_AA mask 段与 asm 对应正确（p1/s1、eq/lt/and、movc、mad mix）。unsharp/edgeBlur 段看起来一致。
9. R46 FS_AA 最后输出 alpha 恒 1（o=vec4(clamp(rgb),1.0)），原版输出 r1/out 的 alpha（c.w 是布尔覆盖度 0/1；经 mix 后 r1.w 可能非 1）。受影响仅 alpha，随后 UI 尾段/主画布显示不受影响——但若后续还有依赖 alpha 的段（Bloom 等）可能受影响。本线只关心 rgb。屏幕最终以 alpha 1 呈现没问题（网页画布不透明）。可注记。
10. g_zoom：this+0x16c，surface-create 中写；combine sample 坐标 v1*0.5/g_zoom + g_smpUVoffset。R42 候选用 NEAREST 采 t2（texelFetch 屏幕坐标 1:1），原版是 2x 表面双线性 + zoom。属另一端（场景缓冲分辨率）的差距。

## 决定性对照实验（计划）
- 在 R47 候选加 ?aa_cov=二值(默认) 与 ?aa_cov=raw 模式：raw 直接用 scene alpha（不 >0 取 1）→ 检验「布尔覆盖度 vs 原始 alpha」是否差别。
- 修复 GLSL 的 r2/r0 系数错误（对齐 asm :35/:40/:41/:42）与 JS 闭式/evalAsm 一致。重拷 18 帧 + 评分 + 性能。
- 性能：aa=1&compose=1 vs compose=1 18 帧耗时（页面 ST.aaPost.ms 计时、截图总时长）。
