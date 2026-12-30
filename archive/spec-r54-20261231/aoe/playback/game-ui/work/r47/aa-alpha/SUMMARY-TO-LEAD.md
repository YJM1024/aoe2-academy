# R47-AA-ALPHA 交 Lead 摘要（2026-12-28）

结论：COL-12 抗锯齿的输入透明度语义已由引擎指令坐实（场景表面 alpha = 布尔覆盖度），候选 `?aa=1` 的该语义与之一致；同时修正了 R46 候选 GLSL 转写的一处系数错误，18 帧复评由「指标下降」转为「指标上升」（世界区亮度 SSIM +0.001437，18/18 帧升；被改动像素平均误差 −3.088 灰阶，18/18 帧更近多数）。幅度仍很小，**不建议本轮进默认**。

## 逐项

- **语义结论（题面核心）：原版 AA 的输入 c.w 是合成程序输出透明度，只有 0/1 两值，不是部分覆盖值。** 依据：`CombineTerrainSpriteSMP_ps.asm` :47–53、:581 `mov o0.w, r2.y`，r2.y = (场景色纹理 t2 alpha>0)?1:0；t2 的 alpha 来源为精灵主图 alpha 二值化（p1-sprites SP-19/SP-21）与顶点 alpha。R46 候选 FS_COV 的 `a>0?1:0` 语义正确，保留。
- **「canvas 原始 alpha」与布尔覆盖度不等价，但无稳定收益、不采纳。** 诊断开关 `?aa_cov=raw`（非产品项）4 帧（hd-01/08/12/18）：改动合计 1,357 像素，hd-01/hd-12 两帧二者完全一致；hd-08 原始 alpha 全幅 MAE 33.9058→33.8984（更近 497/更远 109），hd-18 40.6604→40.6637（更近 462/更远 286），方向不稳定。产品路径保持布尔。
- **修正 R46 转写错误。** R46 GLSL 两行把 `2*(L+R)+2c` 错写成 `L+R+2c`（少 ×2 因子），而 JS 闭式与 evalAsm 正确，单测未覆盖 GLSL。已改为 `aLR*2.0+c.rgb*2.0` / `aTB*2.0+c.rgb*2.0`（cand/colorantialias.js L186–187）。其它段（n1/n2/e1/e2/mask/unsharp/edgeBlur）逐条核对一致。**R46 的「整幅指标下降」主因归于此错误。**
- **18 帧复评（同一 18 参考帧、R45 评分脚本）：** 世界区亮度 SSIM 0.63961158→0.64104866（+0.001437，18/18 升；R46 为 −0.001852、0/18）；整幅 0.58624214→0.58716964（+0.000928，18/18）；界面区 0.43558835→0.43576064；≥0.98 仍 0/18；关键界面区 ≥0.95 仍 0/162（均值 0.4779→0.4781）。
- **改动像素：** 498,396（1.34%），单帧 17,287–37,011；更近 315,938 / 更远 156,869，平均误差 −3.088 灰阶（R46 −2.017），18/18 帧更近多数（0.61–0.657）。
- **自测：** `node scripts/unit_test_aa.mjs` UNIT OK（9,600 采样 maxDiff 4.65e-6、fails 0；三开关关恒等、常色恒等）。采集：ok=true、36 记录、0 请求失败/0 异常/0 控制台错误；comp 18 帧 sha256 与 R46 comp 完全一致（18/18），aa 18 帧全不同；每帧 `on:true, scene:true, aaPost{antiAlias:1,edgeBlur:0,unsharp:0,coverage:true}`、aaPostError null、aaPostCalls 19–106。
- **公共视图未变：** public/app.js c377afeeb2c9…、index.html 68584084…；cand 与 public 仅 app.js、index.html 的 R46 AA 接入行与新增 colorantialias.js（另有本线 3 处诊断/修正差异）。默认关。

## 边界与未做

- 输出 alpha 恒 1（原版输出 r1.w 可能非 1），只影响 alpha；后续依赖 alpha 的泛光等段未评估。
- 场景缓冲分辨率/采样仍为 R42 候选（1x NEAREST vs 原版 2W×2H 双线性 + g_zoom）；阴影区 alpha 语义属 R42 候选既有边界，本线未改。
- 性能：aaPost.ms 0–0.1（JS 侧提交耗时，GPU 异步未计入），未测 GPU 真耗时与内存；默认关零影响。

## 需 Lead 给/做的事

1. 本线未收到独立 task ID；请按本摘要回填任务树（COL-12 相关叶子：语义已坐实、候选已修、默认仍关）。
2. 是否把 COL-12 并入默认仍留精确对比阶段决定；如需可 `?aa=1&compose=1` 复核（候选在 `work/r47/aa-alpha/cand/`）。

## 产物

`work/r47/aa-alpha/`：REPORT.md、SUMMARY-TO-LEAD.md（本文件）、CLEANUP-LOG.md、notes/EVIDENCE-NOTES.md、cand/、scripts/、results/（capture18.json、capture_diag_raw.json、score_comp_vs_aa.json、analyze_aa.json、edge_err.json、raw_cmp.json、r46ref/）、shots/{comp,aa} 各 18 帧 + shots/raw 4 帧、logs/。Chrome 临时 profile 已清（约 146 MB），锁空闲。
