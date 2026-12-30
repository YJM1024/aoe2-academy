# R46-WORLD-GAP 世界画面缺口：COL-12 抗锯齿／边缘柔化／锐化后处理（2026-12-28）

结论：原版抗锯齿程序已按着色器逐条指令还原，出默认关闭的候选 `?aa=1`（需同时 `?compose=1` 提供场景缓冲）。
逻辑自测通过；18 帧 A/B 对照中该程序把被它改动的像素总体上拉近了原版参考（17/18 帧多数像素更近），
但按整幅加权后世界区亮度 SSIM 均值从 0.6396 降到 0.6378（18/18 帧均略降），因此**不建议本轮进默认**。
原因判断（属推断，未逐项证实）：一是进入该程序的输入（场景缓冲的透明度语义）在原版里来自合成程序的输出透明度，
本实现用的是精灵覆盖度布尔值；二是参考画面与当前实现在大面积色调、内容上的偏差远大于该程序的作用量级，
该程序是小范围像素级修正，在整体仍不匹配时会让像素向原版边缘靠拢却让结构化相似度指标略降。

## 1. 规则与依据（引擎）

- 顺序（SPEC COL-12，`work/p1-spec/p1-color/SPEC.md` §抗锯齿）：世界绘制 → 合成 CombineTerrainSpriteSMP → 显示到「场景表面」→ **抗锯齿程序**（写「抗锯齿表面」，输入「场景表面」）→ 界面尾段 → 条件泛光。
  调用方为帧函数 `0x10290c5c0` 的抗锯齿块 `0x10290ced0–0x10290d120`（`work/p1-spec/p1-engine/evidence/disasm-0x10290c5c0.txt`）。
- 着色器：`AgeOfEmpires2Data/resources/_common/shaders/d3d11/antialias_ps.so`（ps_4_0，96 条指令），
  反汇编 `work/p1-spec/p1-color/evidence/asm/antialias_ps.asm`，常量布局 `evidence/disasm/antialias_ps.refl.txt`。
- 门控：选项对象 `this+0x2a7`(AO_AntiAlias) ≠ 0 或 `this+0x158`(AO_EdgeBlur) ≠ 0 或 `this+0x160`(AO_Unsharp) ≠ 0。
- 参考采集机设置（`playback/reference/evidence/crash-1-Age2CrashReport.txt` L121–160）：AO_AntiAlias=1、AO_EdgeBlur=0、AO_Unsharp=0。
- Default 预设常量（`work/p1-spec/p1-color/evidence/colorcorrection-19-presets.json`）：blur_border [1.0,1.1]、blur_radius 0.75、blur_smoothness 0.375、blur_intensity 2.0、aa_sample_size 1.5。
- 程序步骤（指令号）：:9–19 取中心与四对角偏移采样求边缘强度（:20–23 线性映射为 e1、:24–31 反向映射 e2）；
  :32–43 按两套 3×3 权重求临边与对角均值，得两个权重 wV、wH，并做「先按一权重混合、再按另一权重混合」的两段混合得 r0（AA 候选）；
  :44–74 用中心 3×3 邻域透明度的和与积构造「透明度边界」布尔位，:70–74 只在场景透明度 >0 或该位成立时保留 r0（否则回中心原色），
  并受 cb0[1].z ≠ 0（抗锯齿开关）约束；:75–79 与 cb0[2].z（边缘柔化强度）×0.75 做第二段混合，受 cb0[2].y（边缘柔化开关）约束；
  :80–93 由像素到画面中心的距离求径向权重（smoothstep，用 cb0[3].xyzw 的 border/blur/smoothness 常量），
  :91–93 乘 cb0[2].x（锐化强度）×cb0[4].x（模糊强度）后混合 r0 与 r1；
  :94–95 由 cb0[1].w（锐化开关）决定输出。
- 输出透明度：合成程序 `CombineTerrainSpriteSMP_ps.asm` :581 `mov o0.w, r2.y`，即场景色纹理自带的透明分量，
  说明抗锯齿的输入 alpha 不是合成后 alpha，而是场景缓冲（场景色纹理 t2）的 alpha。

## 2. 候选实现

`cand/` 为 `public/` 的整份拷贝（277 MB），仅改两处：

- `cand/colorantialias.js`（新增，18,778 字节，sha256 `4a4b3542…f545cf`）：`window.COLOR_AA`。
  - `evalPixel`：上节规则的程序化闭式实现；`evalAsm`：指令级逐条转写，仅用于自检对照；
  - `apply(ctx,{W,H,sceneCanvas})`：WebGL2 两遍渲染。第一遍由场景缓冲 alpha>0 求覆盖度（覆盖位），
    第二遍按指令执行（中心/四对角双线性采样、边界位、径向权重），得到 RGB 后写回画布；
  - 参数：按参考采集机取值（AA 开、EdgeBlur 关、Unsharp 关），Default 预设常量原样写入；不引入任何拟合参数；
  - 开关：`?aa=1`（`?aa=0/off` 或缺省为关）。
- `cand/app.js`：在 `R33_LIGHT.applyPost` 之后、HP 条/小地图/界面之前插入约 7 行调用；仅当 `?aa=1` 且
  `R42_COMPOSE.state.scene` 存在时执行，失败记 `ST.aaPostError` 不影响默认路径。
- `cand/index.html`：第 186 行加载 `/colorantialias.js`。
- `public/` 未改（app.js `c377afee…`、index.html `68584084…` 与开工前一致）。默认行为等于未加候选。

## 3. 自测

- 单元测试 `scripts/unit_test_aa.mjs`（Node 26）：闭式实现 vs 指令转写在 40 张合成图（渐变、硬边块、半透明圆、噪声）× 4 组选项下 9,600 个采样，
  最大差 4.65e-6 ≤ 1e-4，失败 0；三项开关全关时两实现输出与输入逐像素相等（差 0）；常色图输出与输入差 0。`UNIT OK`。
- 边界：只测了参考机选项与 Default 预设；非 Default 预设、无选项对象（`this+0x158/0x160` 未产出）的情形未测，故候选只按参考机取值。
- 绑定：`cand/colorantialias.js` 经 `node --check` 语法通过。

## 4. 浏览器 A/B 对照（18 帧）

- 方式：沿用 R45 capture 管线（`scripts/capture_aa.mjs`，headless Chrome，1920×1080，dpr=1，18 个参考帧锚点）。
  同一份 `cand/` 快照两个变体：`comp` = `?compose=1`（AA 关，= 自 R42 起的合成默认候选），`aa` = `?compose=1&aa=1`。
  结果 `results/capture18.json`：ok=true，36 条记录，0 失败，0 网络失败，0 异常；`aaDiag` 显示 18 帧全部 `on:true, scene:true`，无 `err`。
- 说明：Chrome 需 `--enable-unsafe-swiftshader --use-angle=swiftshader --ignore-gpu-blocklist --enable-webgl` 才有 WebGL2；
  `--disable-gpu` 下 WebGL2 不可用，合成关闭、场景缓冲缺失，AA 退化为恒等（该轮采集作废，已重采）。
- 评分（`work/r45/ab/scripts/score_shotsets.py`，结果 `results/score_comp_vs_aa.json`）。

| 指标（18 帧均值） | comp（AA 关） | aa（AA 开） | 差 |
|---|---|---|---|
| 世界区亮度 SSIM | 0.639612 | 0.637760 | −0.001852 |
| 整幅亮度 SSIM | 0.586242 | 0.585185 | −0.001058 |
| 界面区域均值 | 0.435588 | 0.435470 | −0.000118 |
| 世界区 ≥0.98 帧数 | 0/18 | 0/18 | — |

逐帧：世界区与整幅的亮度 SSIM 均为 0/18 帧改善；界面区基本不变（AA 在界面绘制之前执行）。

- 改动范围（`results/analyze_aa.json`）：被 AA 改动的像素总数 865,098（18 帧，占全画面 2.32%），逐帧 28,786–66,761，中位数 49,502。
- **定向效果（`results/edge_err.json`）**：只看被改动像素的平均绝对误差（对参考图），comp 约 25–64、aa 约 24–55，逐帧误差均下降（18/18 帧均值下降）；
  486,250 个改动像素更接近参考、359,849 个更远、18,999 个持平（逐像素比较；17/18 帧更近像素占多数，hd-17 为 0.487）。
  改动像素误差均值变化 −2.017 级（灰度 0–255）。
  说明该程序作用方向正确，但改动像素只占 2.3%，不足以改变全图 SSIM，且在全图已存在较大结构性偏差时结构化指标被边缘处轻微错位抵消。
- 视觉抽查：`results/crops/hd-01-hotspot.png`、`hd-18-hotspot.png`（左：comp，中：aa，右：参考原版，1:1 240×135 局部）。

## 5. 判断与建议

- 该程序按引擎原文还原、自测通过、逻辑一致性成立；按 AGENTS 第九之二条，逻辑通过不降低「以原版为准」，但也不要求以像素评分进默认。
- 是否进默认：**不建议本轮进默认**。建议等进入精确对比阶段、场景缓冲透明度语义与合成器输出补齐后，再在同一快照上复评（届时 AA 的收益才可能体现在全图指标上）。
- 未做/边界：
  1. 场景缓冲 alpha 语义：原版 AA 输入是合成程序的输出透明度（场景色纹理的 alpha，含阴影/调制后的值），本候选是第一遍从场景 canvas 的 alpha 得到的布尔覆盖度，两者是否完全等价**未证实**；
  2. 无选项对象：原版 `g_OptionEdgeBlur/Unsharp` 的 UI 值映射（COL-19）未进入本候选，只写死参考采集机的取值；
  3. 未在高缩放/自定义选项/非默认预设下测试；未测性能开销（未记录 aaPost.ms；WebGL2 两遍全屏在 1920×1080 下按调用计，每帧一次）；
  4. 抗锯齿之后还有界面尾段与条件泛光，本候选未触及。
- 合规：未改 public、未改默认、未写 PROJECT-STATUS / 引擎规范 / 指标账本、未碰 .git、未启动原版游戏或 Capture Age。

## 6. 产物

`work/r46/world-gap/`：
- `cand/`（候选整份快照）；`scripts/`（capture_aa.mjs、unit_test_aa.mjs、diff_aa.mjs、analyze_aa.py、edge_err.py、crops.py、run_*.sh）；`results/`（capture18.json、score_comp_vs_aa.json、analyze_aa.json、edge_err.json、crops/、crops-index.json、capture-smoke*.json）；`shots/comp`、`shots/aa`（各 18 帧，合计约 100 MB）；`logs/`；本文件、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`。
