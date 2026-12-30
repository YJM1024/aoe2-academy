# R46-WORLD-GAP 交 Lead 摘要（2026-12-28）

结论：世界画面缺口中的「抗锯齿／边缘柔化／锐化」后处理已按原版着色器逐条指令还原，自测通过，候选默认关闭；
18 帧浏览器对照显示它对被改动的边缘像素作用方向正确，但整幅指标略降，**不建议本轮进默认**。

## 逐项结论

- **COL-12 抗锯齿／边缘柔化／锐化：逻辑一致性成立，候选默认关，不进默认。** 依据：着色器 `antialias_ps.so`（ps_4_0，96 条指令，反汇编见 `work/p1-spec/p1-color/evidence/asm/antialias_ps.asm`）；调用方帧函数 `0x10290c5c0` 抗锯齿块 `0x10290ced0–0x10290d120`；位置在合成之后、界面尾段与条件泛光之前；门控为 AO_AntiAlias/AO_EdgeBlur/AO_Unsharp 三者开关；参考采集机设置 AO_AntiAlias=1、EdgeBlur=0、Unsharp=0（crash-1-Age2CrashReport.txt L121–160）；Default 预设常量 blur_border[1.0,1.1]、blur_radius 0.75、blur_smoothness 0.375、blur_intensity 2.0、aa_sample_size 1.5（colorcorrection-19-presets.json）。
- **候选：** `work/r46/world-gap/cand/`（public 整份拷贝，只加 `colorantialias.js` 并在 app.js 合成之后插入 7 行、index.html 加一行脚本）。开关 `?aa=1` 且需 `?compose=1`（要场景缓冲）；`public` 未改（app.js c377afee…、index.html 68584084…），默认行为不变。
- **自测：** 单元测试（Node）闭式实现 vs 指令逐条转写 9,600 采样，最大差 4.65e-6，失败 0；三开关全关恒等、常色恒等。`UNIT OK`。headless Chrome 18 帧（2026-12-28 19:52–19:55，R46-WORLD-GAP-AA 轮，ok=true，36 条记录，0 失败，0 网络失败，0 异常，AA 18/18 帧 `on:true, scene:true`）。
- **A7 分数（同一 18 参考帧，R45 评分脚本）：** 世界区亮度 SSIM comp 0.639612 → aa 0.637760（−0.001852），整幅 0.586242 → 0.585185（−0.001058），界面区 0.435588 → 0.435470；逐帧世界区与整幅均 0/18 帧改善。改动像素 865,098（占 2.32%）；只看改动像素，对参考的平均绝对误差 18/18 帧下降（均值 −2.017 级），486,250 像素更近、359,849 更远、18,999 持平，17/18 帧更近像素占多数。**结论：方向对、幅度小，全图指标不升，暂不进默认。**
- **未做/边界：** 原版 AA 输入的透明度是合成程序输出的场景色纹理 alpha（`CombineTerrainSpriteSMP_ps.asm` :581 `mov o0.w, r2.y`），本候选是从场景 canvas alpha 求的布尔覆盖度，二者等价性未证实；未实现无选项对象情形（EdgeBlur/Unsharp 的 UI 值，COL-19）；未测性能；未动界面尾段与泛光。
- **合规：** 未改 public、未改默认、未写 PROJECT-STATUS / 引擎规范 / 指标账本、未碰 .git、未启动原版游戏或 Capture Age；chrome profile 与 `.chrome-lock` 已清并记 CLEANUP-LOG。

## 需要 Lead 给/做的事

1. 本线未收到独立 task ID；请按本摘要回填任务树。
2. 是否把 COL-12 进默认留待精确对比阶段（先补场景缓冲透明度语义，再在同一快照复评）；当前候选可在需要时 `?aa=1` 复核。

## 产物

`work/r46/world-gap/`：REPORT.md、SUMMARY-TO-LEAD.md（本文件）、CLEANUP-LOG.md、cand/、scripts/、results/（capture18.json、score_comp_vs_aa.json、analyze_aa.json、edge_err.json、crops/…）、shots/comp 与 shots/aa（各 18 帧）、logs/。
