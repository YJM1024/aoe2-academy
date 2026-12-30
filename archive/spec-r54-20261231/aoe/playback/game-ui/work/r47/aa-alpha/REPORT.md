# R47-AA-ALPHA 抗锯齿输入透明度语义取证与候选修正（2026-12-28）

结论：原版抗锯齿程序的输入透明度已由引擎指令确认——它取的是合成程序写出的「场景表面」透明度，该值只有「有精灵覆盖」与「无覆盖」两种取值，不含半透明过渡。把 R47 候选（沿用 `?aa=1`，默认关）的透明度语义改为与原版一致，并修正了上一轮候选在颜色计算中的一处转写错误。18 帧对照中，候选把被改动像素拉近原版参考的幅度明显增大，并且这次整幅世界区亮度相似度也由降转升；但整体幅度仍很小，本轮仍**不建议进默认**。

## 1. 规则与依据

- 原版顺序（SPEC COL-12）：世界绘制 → 合成 CombineTerrainSpriteSMP → 场景表面 → 抗锯齿程序 → 界面尾段 → 条件泛光。
- 合成程序输出透明度：`CombineTerrainSpriteSMP_ps.asm` :47–53、:581 `mov o0.w, r2.y`。其中 `r2.y` 由「场景色纹理 t2 的 alpha 是否大于 0」决定，取值为 1.0 或 0.0（:49 `mov r3.x, 1`、:51 `mov r6.x, 0`、:53 的选择）。即：场景表面的 alpha 是**布尔覆盖度**，不是部分覆盖值。
- 场景色纹理 `t2` 的 alpha 来源：精灵主图 alpha<0.5 丢弃、≥0.5 置 1，再乘顶点 alpha 系数（p1-sprites SP-19/SP-21）；地形属性模式 ≥2 时 rgb 与 alpha 同乘 `1−0.05·sat(attr.b+0.25)²`。因此原版进入合成的 alpha 本来就基本是二值的。
- 抗锯齿程序读取的是「场景表面」——即合成的输出，不是另一个缓冲。故原版 AA 的输入 c.w 是上述布尔值。
- 常量与门控同 R46：参考采集机 AO_AntiAlias=1、AO_EdgeBlur=0、AO_Unsharp=0；Default 预设 blur_border [1.0,1.1]、blur_radius 0.75、blur_smoothness 0.375、blur_intensity 2.0、aa_sample_size 1.5。

## 2. 对照结论：「布尔覆盖度」与「原始 alpha」在语法上不等价，但原版只给布尔值

R47 候选的场景缓冲来自 R42 合成的 2D canvas，canvas 的 `drawImage` 会产出**部分覆盖**的 alpha（0–1），且设备像素比 1（非原版 2W×2H 表面）、NEAREST 采样。R46/R47 候选的 FS_COV 已按 `a>0 ? 1 : 0` 求布尔覆盖度，这是与原版 `o0.w` 语义一致的做法。

为检验「直接沿用 canvas 原始 alpha」是否会更好，本线加了仅用于诊断的 `?aa_cov=raw`（不是产品选项）：FS_COV 增 uniform `uRaw`，raw 时 `c=a`，默认布尔。4 帧诊断（hd-01、08、12、18）：

| 帧 | 原始 alpha 与布尔改动像素数 | 全幅 MAE 布尔 | 全幅 MAE 原始 | 更近 | 更远 |
|---|---|---|---|---|---|
| hd-01 | 0 | 34.4073 | 34.4073 | 0 | 0 |
| hd-08 | 608 | 33.9058 | 33.8984 | 497 | 109 |
| hd-12 | 0 | 23.1032 | 23.1032 | 0 | 0 |
| hd-18 | 749 | 40.6604 | 40.6637 | 462 | 286 |

合计改动 1,357 像素（占 4 帧 829 万像素的 0.016%），原始 alpha 只在 1 帧全幅 MAE 略低、1 帧略高，方向不稳定；平均 33.0192 → 33.0181，差 0.0011 灰阶。**结论：改用原始 alpha 没有稳定的收益，且与引擎输出语义不符，不采纳；产品路径保持布尔覆盖度。** 顺带说明：hd-01、hd-12 两帧原始 alpha 与布尔完全一致，说明该场景缓冲的 alpha 在这些帧里已基本二值；差异仅出现在少数边缘像素。

## 3. 本轮修复的转写错误（R46 遗留）

R46 的 JS 闭式实现与逐指令转写一致（单元测试通过），但 WebGL 着色器字符串的系数转写少了一个 ×2 因子：

- 原（R46）`wv*(((aLR+c.rgb+c.rgb)*0.166667)-c.rgb)+c.rgb`，其中 `aLR = L+R`；
- 指令 `:26` `r4 = 2*(L+R)+2c`，`:35` `r2 = r4*0.166667 − c`，即 `(L+R+c)/3 − c`。
- 修正为 `wv*(((aLR*2.0+c.rgb*2.0)*0.166667)-c.rgb)+c.rgb`，r0/aTB 行同样处理（`cand/colorantialias.js` L186–187）。n1/n2/e1/e2/mask/unsharp/edgeBlur 各段核对一致（asm :16–43、:44–95）。
- 仍存的小边界：输出 alpha 恒 1（原版输出 r1.w，alpha 可能非 1），只影响 alpha 通道；原版后续 Bloom 等依赖 alpha 的段未纳入本线评估。

## 4. 18 帧复评（同一 18 帧参考、同一 R45 评分脚本）

采集：`scripts/capture_aa.mjs --variants comp,aa --out results/capture18.json`，ok=true，36 条记录，0 请求失败、0 异常、0 控制台错误。comp 18 帧与 R46 comp 哈希完全一致（18/18），aa 18 帧全部不同（修复生效）。每帧 aaDiag：`on:true, scene:true, composeOn:true, aaPostError:null, aaPost{antiAlias:1,edgeBlur:0,unsharp:0,coverage:true}`；aaPostCalls 19–106（随播放推进）。

| 指标 | comp | aa（R47 修正后） | 变化 |
|---|---|---|---|
| 世界区亮度 SSIM 均值 | 0.63961158 | 0.64104866 | **+0.001437**（18/18 帧升） |
| 整幅亮度 SSIM 均值 | 0.58624214 | 0.58716964 | +0.000928（18/18） |
| 界面区亮度 SSIM 均值 | 0.43558835 | 0.43576064 | +0.000172 |
| 世界区 min–max | 0.466258–0.685212 | 0.467427–0.686738 | — |
| ≥0.98 帧数 | 0/18 | 0/18 | — |
| 关键界面区 ≥0.95 | 0/162 | 0/162 | — |

（R46 同口径：世界区 0.639612 → 0.637760，−0.001852，0/18 帧升。R47 修正后由降转升。）

改动像素（`results/analyze_aa.json`）：合计 498,396 像素（占 18 帧 3,732 万像素的 1.34%），单帧 17,287–37,011。只看被改动像素、以原版参考为目标（`results/edge_err.json`）：更近 315,938、更远 156,869，平均误差变化 **−3.088 灰阶**（R46 −2.017），18/18 帧更近像素占多数（占比 0.61–0.657），平均误差变化 −1.59 至 −3.75。

自测：`node scripts/unit_test_aa.mjs` 通过（9,600 采样最大差 4.65e-6，失败 0；三开关全关恒等、常色恒等）。注意该单测只覆盖 JS 闭式与 JS 指令转写，GLSL 修正由 18 帧改善佐证。

## 5. 性能与内存

- `aaPost.ms` 实测 0–0.1 ms（18 帧），这是 JS 侧提交计时（`performance.now` 包住同步提交），GPU 异步执行未计入，**不是** AA 后处理的真实耗时；未测 GPU 真耗时。候选新增两张 1920×1080 纹理（场景图读取与覆盖度 RGBA8），按 R46 实现沿用；本线未单独测内存。
- 默认关闭，对默认路径零影响。

## 6. 开关与回退

- 产品开关未变：`?aa=1` 且需 `?compose=1`（要 R42 场景缓冲）。缺省为关。
- 诊断开关 `?aa_cov=raw`（仅候选，非产品项）用于本次对照，默认布尔；不入默认路径。
- 候选：`work/r47/aa-alpha/cand/`（public 整份拷贝，仅 `colorantialias.js` 差异 + app.js/index.html 的 R46 AA 接入行；public 未改，app.js 仍 c377afee…、index.html 68584084…）。

## 7. 是否建议默认

**不建议本轮进默认。** 逻辑一致性与方向正确性已坐实（18/18 帧世界区与整幅指标上升、被改动像素 18/18 帧更近多数），但幅度仅 +0.0014，整体仍远未达阈值；待精确对比阶段积累更大基础改善后再考虑并入。剩余边界：场景缓冲分辨率/采样仍与 R42 候选（1x NEAREST vs 原版 2W×2H 双线性 + g_zoom），以及原版后续泛光等段未评估。

## 8. 合规

未改 public、未写 PROJECT-STATUS / 指标账本 / 引擎规范、未碰 .git、未启动原版游戏或 Capture Age；临时 Chrome 用户配置已清理并记 CLEANUP-LOG。

## 9. 产物

`work/r47/aa-alpha/`：REPORT.md、SUMMARY-TO-LEAD.md、CLEANUP-LOG.md、notes/EVIDENCE-NOTES.md、cand/、scripts/（capture_aa.mjs、capture_diag.mjs、raw_cmp.py、run_raw.sh、unit_test_aa.mjs、analyze_aa.py、edge_err.py、score 等）、results/（capture18.json、capture_diag_raw.json、score_comp_vs_aa.json、analyze_aa.json、edge_err.json、raw_cmp.json、r46ref/）、shots/（comp、aa 各 18 帧 + raw 4 帧）、logs/。
