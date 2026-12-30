# W1 · R28 后处理候选晋升门评估（?cc=1 / ?vig=1）· 2026-12-25

> 范围：只在 `playback/game-ui/work/w1-r28-postproc-gate/` 写入；未改 `public/`、`server.mjs`、metrics、其他 work 目录。
> 读的输入：`playback/engine-spec/W1-R28-POSTPROCESS-CANDIDATE-2026-12-25.md`、`work/w1-r28-postprocess/{candidate,results,r28 scripts}`。
> 测法：`work/w5-r28-gate/scripts/{r25_capture.mjs,r25_score.py,transport.mjs,specs18.json}` 原样复制（score 用 w1 的 `r28_score.py` 加 `--capture/--prefix`），仅改 WORK 指向本目录；18 帧 hd-01..hd-18（8 playing + 10 paused），base/new 交替捕获。

## 0. 建议（先给）

**不建议晋升默认。两个门控都不能默认开启；`?cc=1` 仅可保留为 opt-in 候选（且需明确它不是已证实的引擎默认行为）。**

- `?cc=1` 世界 ROI luma SSIM 18 帧均值 **+0.00321**（11 帧正 / 7 帧负；playing +0.00706、paused +0.00013），全帧 luma +0.00124（9 正 / 9 负），HUD union −0.00006。方向不一致、幅度 ≤0.009，且没有解决运行时前提（见 §4），不能当"更接近引擎"的默认依据。
- `?vig=1` 世界 −0.00964（8 正 / 10 负；paused −0.02045，全帧 −0.03104），全帧 −0.03104、HUD −0.00700；`?cc=1&vig=1` 世界 −0.00324、全帧 −0.02361。数值为负 + 依赖未解假设 r2.x=1.0 → 更不能默认。
- 性能：`?cc=1` 把 `trueDrawMsPerDraw` 从 11.54 ms 拉到 **63.83 ms**（≈5.5×，rAF 间隔 p50 50→83.3 ms），`?vig=1` 48.82 ms，`?cc=1&vig=1` 70.82 ms。即使 CC 数值小正，也不值得默认背上 4–6× 帧开销。
- 结论：**保持现状（默认全关），或把 cc 保留为显式 opt-in 供用户拍板；不要再往默认加分。** 若要转正，先拿到运行时门控值与色彩空间证据，并把实现搬到 GPU/FBO 或至少去掉每帧 `getImageData` 的 CPU 全帧循环，再重跑本门。

## 1. 文件与哈希（本次快照）

| 角色 | 文件 | bytes | sha256 |
|---|---|---|---|
| base = 当前 public | `snapshot-base/app.js` | 278561 | `dec0de0c47401695ef9fec85877bffa36928ec7dbc4cab59500e063108d4b4d7` |
| candidate（最新） | `snapshot-new/app.js` | 285526 | `d5a68a3fe8a642294e334d45ae9b89647daa53f01369d2cad0b5cae3fcbd1ca4` |

- 其余三文件（app.css `84ef7e71…`、index.html `dc11d69d…`、ui-fonts.js `10f6f4ed…`）与 public 相同；base 另带与 public 相同的 `audio/ mainmenu/ audio-engine.js audio-test.html`。
- 每次 capture 的 `hashes.*.servedAppMatchesDisk = true`，`servedApp` 与上表一致（见各 `results/capture-*.json`）。
- 候选 vs base 为**纯新增**：0 行删除（`diff` 2 处 hunk：头部 `18a19,116` 加 PP 常量/`applyWorldPostProcess`，`1366a1465,1467` 在 `draw()` 调 `if (PP_CC || PP_VIG) applyWorldPostProcess(ctx);`），与 w1 报告描述一致。
- **注意 1**：w1 报告 §4 写候选 "282,292 B"，实际磁盘为 **285,526 B**（hash 仍是 `d5a68a3f…`，与 w1 的 capture 记录一致）——只是报告里的大小笔误，不是候选换了文件。
- **注意 2**：lead 的 `work/w5-r28-gate/snapshot-base/app.js` 是 `20d152b9…`（不在当前 public 上），`snapshot-new` 是当前 public `dec0de0c…`；本门按任务要求另建了以**当前 public** 为 base、候选为 new 的两份快照，没用 w5 那对。

## 2. Live A/B 结果（本目录独立复测，18 帧均值）

| 运行（query） | 世界 ROI luma / rgb / MAE-luma | 全帧 luma / rgb / MAE-luma | HUD union luma / rgb / MAE-luma |
|---|---|---|---|
| default 控制组（空） | 0.55969 / 0.57377 / 25.308 | 0.55906 / 0.56845 / 27.694 | 0.51038 / 0.51252 / 29.375 |
| `?cc=1` | **0.56290 / 0.57867 / 24.786** | 0.56031 / 0.57133 / 26.893 | 0.51031 / 0.51274 / 29.223 |
| `?vig=1` | 0.55005 / 0.55823 / 25.388 | 0.52802 / 0.52583 / 28.465 | 0.50337 / 0.50251 / 29.542 |
| `?cc=1&vig=1` | 0.55646 / 0.56564 / 24.782 | 0.53546 / 0.53348 / 27.436 | 0.50402 / 0.50341 / 29.377 |

增量（cand − base，均值）：

| query | world luma | world rgb | world MAE-luma | full luma | full rgb | full MAE-luma | hud luma | hud rgb |
|---|---|---|---|---|---|---|---|---|
| `?cc=1` | **+0.00321** | +0.00491 | −0.521 | +0.00124 | +0.00289 | −0.801 | −0.00006 | +0.00022 |
| `?vig=1` | **−0.00964** | −0.01554 | +0.080 | −0.03104 | −0.04262 | +0.771 | −0.00700 | −0.01001 |
| `?cc=1&vig=1` | −0.00324 | −0.00812 | −0.526 | −0.02361 | −0.03497 | −0.258 | −0.00636 | −0.00911 |
| default | 0.00000 | 0 | 0 | 0.00000 | 0 | 0 | 0.00000 | 0 |

逐帧方向（cand−base，18 帧中 正/负/零）：

| query | 世界 luma | 世界 rgb | 全帧 luma | HUD luma |
|---|---|---|---|---|
| `?cc=1` | **11 / 7 / 0** | 18 / 0 / 0 | 9 / 9 / 0 | 9 / 9 / 0 |
| `?vig=1` | 8 / 10 / 0 | 8 / 10 / 0 | 8 / 10 / 0 | 8 / 10 / 0 |
| `?cc=1&vig=1` | 8 / 10 / 0 | 8 / 10 / 0 | 8 / 10 / 0 | 8 / 10 / 0 |
| default | 0 / 0 / 18 | 0 / 0 / 18 | 0 / 6 / 12（6 个"负"是 <1e-9 的浮点噪声，显示值均 0.00000） | 0 / 6 / 12（同左） |

- 按状态（世界 luma Δ / 全帧 luma Δ / HUD luma Δ）：`?cc=1` playing **+0.00706 / +0.00683 / +0.00050**，paused **+0.00013 / −0.00323 / −0.00052**；`?vig=1` playing +0.00387 / +0.00698 / +0.00331，paused **−0.02045 / −0.06146 / −0.01525**；`?cc=1&vig=1` playing +0.01088 / +0.01379 / +0.00369，paused −0.01453 / −0.05352 / −0.01440。
- `?cc=1` 逐帧世界 luma Δ：hd01..08 `+0.00882,+0.00894,+0.00790,+0.00755,+0.00706,+0.00615,+0.00490,+0.00516`；hd09..18 `+0.00114,+0.00112,−0.00097,−0.00073,−0.00047,−0.00078,−0.00087,−0.00090,−0.00111,+0.00484`。
- 与 w1 报告数值逐项吻合（同快照、同帧、同 ROI），说明结果可复现；w1 的 `?vigi=` 部分强度组合不在本门范围（其自身报告已列）。
- 像素改动量（18 帧均值，cand vs base）：`?cc=1` 1,692,658 px 改动（世界 ROI 975,781，HUD 外 1,450,496，max channel Δ≈13.7）；`?vig=1` 871,500 px（世界 262,016，max Δ≈67.2）；`?cc=1&vig=1` 1,695,396 px（max Δ≈62.9）；默认控制组 5 px（见下）。
- **默认控制组（空 query）**：12/18 帧与 base 字节完全相同；6 帧只差 **16 px**（bbox `[136,1018,139,1055]`，底栏 1x 速度图标槽，max channel diff 5）——这是 base 对 base 也存在的既有渲染非确定性（w1 报告 §0 已记录），所有 SSIM/MAE Δ 均为 0.00000，与候选无关。

## 3. 状态一致性 / 异常 / 控制台

四次运行（default、cc1、vig1、cc1vig1）各 36 条记录（18 帧 × 2 变体），全部 `ok:true`：

- `state-*.json` 对比：`stateSettled` 与 `stateBeforeShot` 的 `playing / frame / dataFrame / speed`、`clockBeforeShot`、`expect`、spec frame 全部一致，**0 处 mismatch**；8 帧 playing 两臂 `playing=true`（真实点击播放），10 帧 paused 两臂 `playing=false`；`frame == dataFrame`、speed=1。
- `network.*`：`nonCanceled` 0、`exceptions` 0、`consoleErrors` 0；唯一 HTTP error 是既有的 `/ui-afri/civ/incas.png` 404（base/new 各 1 条 log error，相同）——与候选无关。
- `score-*.json` 的 `stateAudit` 36 项复查：无异常。

## 4. 实现忠实性核验（对公式，不是对引擎运行时）

`scripts/formula_check.py`：把 w1 报告写明的公式（byte/255 进 shader：vignette → CC）直接施加到 **base 截图** pixels，与捕获的 **candidate 截图**对比（hd-09、hd-14）：

| query | 世界 ROI 行 y=100..883（未被 HUD 覆盖） | max channel Δ |
|---|---|---|
| `?cc=1` | 100.00% 像素 |pred−cand| ≤ 0.5 | 0.50 |
| `?vig=1` | 100.00% | ≤ 0.5 | 0.50 |
| `?cc=1&vig=1` | 100.00% | ≤ 1.0（87.2% ≤0.5） | 0.98 |

y≥884 被 DOM HUD/小地图覆盖区域不一致属预期（截图是合成后像素，HUD 不透出处理）。结论：候选把报告里的公式**逐像素实现了**，没有额外调参/拟合常数；但这只证明"代码 = 报告公式"，不证明公式里的门控/色彩空间/visibility 假设成立。

## 5. 性能（1 轮，非门，仅量级）

`scripts/run_perf.sh` 用 w5-r26-perf 的 `bench-final.mjs`（复制，`--app`/`--query` 指向本目录快照；headless、`--disable-gpu`、frame 1200、playMs 6000），每变体 1 轮，loadavg1 约 7.7–9.1（机器较忙，标注非门）。输出 `results/perf/r28pp-*-r1.json`：

| query | draws | trueDrawMsPerDraw | lastRenderTotalMs | rAF 间隔 p50 / p90 | playingFrames |
|---|---|---|---|---|---|
| default | 120 | **11.54** | 20.0 | 50.0 / 66.6 | 118 |
| `?cc=1` | 81 | **63.83**（≈5.53×） | 68.8 | 83.3 / 83.4 | 79 |
| `?vig=1` | 98 | 48.82（≈4.23×） | 50.6 | 66.6 / 66.7 | 97 |
| `?cc=1&vig=1` | 75 | 70.82（≈6.14×） | 70.7 | 83.3 / 100.0 | 72 |

consoleErrors 各 0。与 w1 的 `perf.mjs` 量级一致（CC 每帧 getImageData+putImageData+JS 全帧循环 ~50–70 ms）。单轮数字不能当门（机器负载高、无 GPU、仅 1 次），但 4–6× 的差距远超噪声，方向明确：**当前实现不适合默认开**。这在默认路径上也是零成本：无 query 时 `PP_CC||PP_VIG` 为 false，`applyWorldPostProcess` 不调用。

## 6. 未验证前提（不因 A/B 正分而消失）

1. **门控**：`g_OptionColorCorrection`（cb0[1].w）、`g_OptionVignette`（cb0[3].z）运行时值未知；若引擎默认关，则默认开 = 偏离引擎。
2. **强度**：`g_OptionVignetteIntensity` 运行时值未知，候选以 `?vigi=` 默认 1.0 假设；`g_OptionGammaIntensity`（cb0[4].x）运行时值未知（数据 1.0 才恒等）。
3. **r2.x（vignette）**：terrain attribute visibility 的每像素值未追完，候选假设 1.0；`?vig=1` 的强蓝紫边很可能正是该假设/色彩空间下的失真（paused 10 帧全面变差是直接反证）。
4. **色彩空间**：8-bit sRGB canvas 字节直接当 shader 输入，未验证引擎是 linear RT + sRGB 写还是 8-bit sRGB；线性空间下 `saturation/contrast/brightness` 数值不保证忠实。
5. 候选只处理 `#map`（1920×1080 `getImageData` 再 `putImageData`），且每帧全帧 CPU 循环；无 GPU/FBO 路径。它也不处理 HUD（正确，因为引擎的 PS 只作用于 terrain sprite 通道，但我们的 `#map` 画布可能已合成 HUD 之外的一切——本门未改动，仅提供事实）。
6. 采样范围：18 帧（8 playing + 10 paused），若晋升默认仍应扩大帧集/状态；本门只做这 18 帧的晋升判断。

## 7. 证据路径（本目录）

- 快照：`snapshot-base/`（= 当前 public），`snapshot-new/`（= 候选）。
- 抓取：`results/capture-{default,cc1,vig1,cc1vig1}.json`（各 36 records）；截图 `shots/{base,new}/*-hd-01..18.png`。
- 评分：`results/score-{default,cc1,vig1,cc1vig1}.json`；状态审计 `results/state-*.json`；日志 `logs/capture-*.log`、`logs/score-*.log`。
- 性能：`results/perf/r28pp-{default,cc1,vig1,cc1vig1}-r1.json`、`logs/perf-*.log`、`logs/run_perf-all.log`。
- 脚本：`scripts/{r25_capture.mjs,r28_score.py,transport.mjs,specs18.json,state_check.py,summarize.py,formula_check.py,bench-final.mjs,run_perf.sh}`。
- 视觉对比：`results/visual/{cc1-hd-09,vig1-hd-14,cc1vig1-hd-09}-{base_vs_new-world,corner-base_vs_new}.png`（左 base 右 cand）。
- 生产未被本门改动：`public/app.js` 仍 `dec0de0c…`（mtime Dec 25 15:47）、`server.mjs` 未动（mtime Dec 24 02:51）。
