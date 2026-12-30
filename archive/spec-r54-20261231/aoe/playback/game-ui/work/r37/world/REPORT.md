# R37-WORLD2：世界静态画质——图层缺省化候选与三项差距判定

时间：2026-12-27（约 30 分钟，12:36–13:07）
工作目录：`/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r37/world`
结论口径：世界区 ROI（官方 world_roi 340,100..1530,940），18 帧 hd-01..18，参考帧取 `playback/reference/game/`。

## 1. 结论摘要

1. **候选：把「玩家色层 + 阴影层」从试验开关提升为默认开启**，旧主图-only 行为用 `?layers=off|main|none` 保留；单层仍可用 `?layers=player` / `?layers=shadow` 隔离。
   - 世界区亮度 SSIM：0.5428 → **0.5651**（+0.0223）；RGB SSIM 0.5581 → 0.5806；MAE 24.17 → 23.07；整帧 SSIM 0.5299 → 0.5442。18 帧逐帧全部改善（最小 +0.0066，最大 +0.0340）。
   - 原因是两项独立贡献叠加：仅玩家层 0.5458（+0.0030），仅阴影层 0.5622（+0.0194，该项占主要）；两层同开 0.5651。
   - 这与引擎渲染结构一致：主通道之外，玩家换色（SP-17）与阴影层（SP-19/31）本来就是原版精灵着色的固定组成部分，默认关闭是历史试验开关口径。
2. **蓝色玩家色缺口的成因已定位为「默认未开玩家层」**：参考帧蓝类（B>R，1.1% 面积）均值 [35,30,156]，旧默认 [96,89,81]（差 49 亮度）；开玩家层后 [45,39,128]，误差贡献从 4.3% 降到 2.2%。但**数值仍未到位**：当前玩家层是文档自述的近似式（RGB=队伍色×主图均值/128、蒙版半分辨率、调色板取 JSON 导出值），与引擎浮点公式（SP-17 三点色带、alpha≥0.5 硬切、内置浮点表 SP-36）有差异；**属候选，不宣称已达规范**。
3. **迷雾/未探索偏亮的成因与可动性**：差值结构是「暗端整体偏亮约 15–17（Yr<70 类 ref [48,31,22] vs 默认 [64,49,31]），亮端整体偏暗约 31（bright 类 ref [223,176,101] vs [191,143,90]）」，即**色调曲线/对比压缩**，不是单纯一层颜色叠加。已查依据：
   - 战争迷雾是引擎内程序化着色层，但所需运行期输入（噪声时钟、屏幕偏移、缩放、雾弱点强度、逐格反射率）未解（p1-fog FOG-04/05；r34 fogshader）；现默认根本不启用可见度着色（R30_FOG.state.enabled 仅在 `?fog=engine` 为真且无颜色层）。r37 复测 `?fog=engine` 反而更差（0.4893，MAE 28.20），确认**不能把现有雾实现提升为默认**，也不能用调色替代。
   - `?terrain=world`（地形混合）0.5477，也劣于基线，且会把暗端进一步压低、亮端略提，不是解决路径。
   - `?colorlight=0`（关闭 WebGL 色彩管线）0.5170 且仅 10 帧有效，更差，说明色彩管线方向正确，缺口在其内部阶段：亮端压暗、红/饱和不足，与「曝光/对比/饱和度」类后处理参数相关；但规范要求预设固定 Default（COL-U-07 未解），不得拟合改参数。**结论：本轮不改色彩管线常量，此项留作后续取证。**
4. 候选保留 1 项默认改动（玩家层+阴影层开），零新增常量、零拟合参数；改动仅 1 个文件 3 行（cand/app.js）。

## 2. 候选与开关

| 项 | 内容 |
|---|---|
| 改动 | `cand/app.js` line ~3901：`if (lq === null) { ST.layers.player = true; ST.layers.shadow = true; }`；其余保持原解析 |
| 回退 | `?layers=off`（或 main/none）→ 与 r36 基线逐像素一致（18 帧实测最大绝对差 0） |
| 隔离 | `?layers=player` / `?layers=shadow` 单层诊断 |
| 默认输出 | 与 r36 的 `?layers=player,shadow` 诊断 18 帧**逐像素完全一致**（最大差 0） |
| 交付 | `candidate/app.js`（改后的完整文件）、`candidate/layers-default-on.diff`、`candidate/*.json`（测分与采集记录）、`cand/snap/SHA256SUMS` + `snap/` |

SHA256：
- base/app.js `9350b540a50dd72c55ac373b267f5a53fc410e43b3de286e669cd11c837d0202`
- cand/app.js `90f0f9f80020e5d1ef30efe67aa299bf0b629768c2ea56fd8253881ca926c481`
- candidate/layers-default-on.diff `19eda27e62a1b64a18c6536937a798f38797413aba1a3399e314c5be2cc7ef81`

## 3. 18 帧量化（ref vs 各变体，世界区）

| 变体 | luma SSIM | RGB SSIM | MAE(luma) | bias(ref−ours) | 整帧 SSIM |
|---|---|---|---|---|---|
| 默认主图-only（base） | 0.5428 | 0.5581 | 24.17 | −0.01 | 0.5299 |
| +玩家层 only (`?layers=player`) | 0.5458 | 0.5627 | 23.99 | −0.61 | 0.5317 |
| +阴影层 only (`?layers=shadow`) | 0.5622 | 0.5761 | 23.26 | −1.89 | 0.5422 |
| **候选默认（玩家+阴影）** | **0.5651** | **0.5806** | **23.07** | −2.51 | **0.5442** |
| `?fog=engine`（诊断） | 0.4893 | 0.5082 | 28.20 | +4.77 | 0.4916 |
| `?terrain=world`（诊断） | 0.5477 | 0.5629 | 25.23 | +6.30 | 0.5326 |
| `?colorlight=0`（诊断，10 帧） | 0.5170 | 0.5352 | 24.98 | +7.19 | 0.4912 |

候选 vs 基线（base→cand）：世界区 SSIM 0.9763（变化区域主要集中在角色/建筑像素），bias −2.52（候选整体略变亮），full SSIM 0.9840。

逐帧世界区 luma SSIM（候选 / 基线）：
hd-01 0.477/0.462 · hd-02 0.482/0.465 · hd-03 0.481/0.473 · hd-04 0.541/0.531 · hd-05 0.557/0.546 · hd-06 0.575/0.562 · hd-07 0.555/0.542 · hd-08 0.572/0.560 · hd-09 0.578/0.547 · hd-10 0.578/0.547 · hd-11 0.619/0.584 · hd-12 0.606/0.573 · hd-13 0.619/0.586 · hd-14 0.620/0.587 · hd-15 0.620/0.587 · hd-16 0.624/0.590 · hd-17 0.630/0.597 · hd-18 0.438/0.432

## 4. 三类缺口分解（按参考帧像素分类，候选 vs 基线）

| 类别（参考帧定义） | 面积 | 候选前 误差占比/有符号亮度 | 候选后 误差占比/有符号亮度 | 参考 RGB → 候选后 RGB |
|---|---|---|---|---|
| 暖沙地（R−G>25&R>120） | 69.8% | 57.8% / +5.8 | 65.1% / +7.2 | [193,132,71] → [175,127,77] |
| 未探索暗区（Yr<70） | 22.1% | 32.7% / −17.3 | 24.5% / −12.1 | [48,31,22] → [57,44,31] |
| 亮部（>170） | 10.6% | 15.3% / +31.2 | 18.8% / +32.0 | [223,176,101] → [190,142,90] |
| 蓝色玩家色（B>R） | 1.1% | 4.3% / −49.4 | 2.2% / −6.3 | [35,30,156] → [45,39,128] |
| 绿色植被 | 0.9% | 0.4% / +3.0 | 0.4% / +3.4 | [64,83,29] → [59,79,35] |
| 阴影带（70..110 灰） | 0.5% | 0.3% / +5.6 | 0.4% / +8.3 | [93,80,65] → [78,72,67] |

读法：候选把暗端偏差从 −17.3 收窄到 −12.1、蓝类从 −49.4 收到 −6.3（玩家层），同时暖沙/亮端的过暗略被放大（阴影层叠加使整体 bias 从 0 → −2.51，局部暖色仍偏暗）。剩余主矛盾在**亮端仍偏暗 32、暖色红通道不足约 18**，属色彩/曝光管线阶段，本轮无据可改。

## 5. 依据与未解（规范出处）

- SP-17（p1-sprites/SPEC.md）：主通道队伍换色完整公式；当前网页实现是近似式，常量 gTeamLuminance/gTeamColorMode 运行期是否改写未解（R3-U-01）；SPEC 明言常量未定前正式版不应切公式，且近似层「不得以试验开关进入正式版」——因此本次仅把**已有近似层**从试验开关改为默认候选，并明确标注为候选、留回退；**不宣称符合 SP-17/36 终态**。
- SP-19/SP-31：阴影为独立着色程序，最终暗化在合成阶段（夹到 0.375×2，乘 g_ShadowStrength 候选 1.0、颜色 (0,0,0)）；当前阴影层是 1/4 分辨率离线层 drawn before main，写入端混合未解（U-A/U-B）。
- SP-36：两套队伍色来源（内置浮点表 vs spritecolors.json）数值不同，运行期采用哪套未解（R3-U-02）；网页用 JSON 表（P1 Blue [0,0,255]），与内置 P1 [0,0,1] 一致但 P3/P4/P8 不一致。
- 迷雾：p1-fog SPEC FOG-04/05（状态→颜色表运行期内存未取）、r34 fogshader（缺 5 项运行期输入）、r34 fogfix（默认无可见度着色）。`?fog=engine` 与 `?terrain=world` 实测均劣于基线，不能启用。
- 色彩：p1-color SPEC（19 预设、COL-U-07 预设选择规则未解、bloom 独立链）；colorlight.js 已实现 saturation/contrast/brightness/tint/gamma 五步且默认 ON；本轮未改其常量（禁止拟合）。

## 6. 未完成与建议下一步

1. **提升路径 A（有据）**：按 SP-17 补齐玩家层——改用内置浮点队伍色表、实现 alpha≥0.5 硬切与三点色带，并在运行期常量取证（R3-U-01/U-02）后切换；可能进一步收窄蓝类与暖色误差。本次时间盒内未做（需重新对拍与风险复核）。
2. **提升路径 B（有据）**：阴影层按 SP-31 合成阶段语义（阴影表面 alpha 夹 0.375 后 ×2、lerp 场景×shadowColor）重写，替代当前 1/4 分辨率预乘近似；需先解决 U-A/U-B 写入端状态。
3. **亮端/暖色偏暗**：属整帧色彩曝光阶段，需在 p1-color 规范内找到对应引擎阶段（如距离雾/暗角/后处理是否实际生效）后实现，不得调参拟合。
4. **性能/内存**：本次仅画质对拍，未测开启双层后的帧率与内存峰值；建议下一步在 1080p 默认路径做性能回归（玩家层带 getImageData 回读，可能影响帧率）。

## 7. 产物清单（work/r37/world）

- `candidate/app.js`、`candidate/layers-default-on.diff`
- `candidate/{ref-vs-base,ref-vs-cand,ref-vs-diag-player-,ref-vs-diag-shadow-,ref-vs-diag-layers-,base-vs-cand}.json`、`candidate/analyze-cand.json`、`candidate/cand-default.json`、`candidate/cand-layers-off.json`
- `snap/SHA256SUMS`、`snap/cand-default.json`、`snap/cand-layers-off.json`
- `shots/base/diag-{player,shadow}-base-hd-*.png`（r37 采集）、`shots/cand/cand-hd-*.png`、`shots/cand/fb-off-cand-hd-*.png`
- `logs/`：各次采集日志；`results/`：全部测分 JSON
- 说明：base/ 与 cand/ 均为 r36 base 的完整副本（cand 仅改 app.js 3 行）；未改动 public/，未提交 git。

---

# 附：性能与内存回归（2026-12-27 下午，r37-world2 续）

## 8. 结论

1. **发现并修复了一处由玩家层/阴影层默认开启带来的帧率回归**。候选初版（cand，app.js `90f0f9f8…`）在 1080p、两层同开时 30 秒稳定帧率约 44 fps，比基线 57 fps 低约 13 fps；定位到玩家/阴影层合成用的暂存画布每次精灵尺寸变化都会重建底层存储（`canvas.width/height` 赋值即重分配）。改为「只增不减、按需清空整块暂存」后（cand2 → cand3），30 秒稳定帧率回到 60 fps，120 秒长跑 58.84 fps，与基线持平。
2. **修复与候选初版的 18 帧输出逐字节一致**（18/18 哈希相同），即帧率修复没有改变任何像素结果。中间版本 cand2 曾因只在「只增」前先清 `gw×gh` 子块，在 5 帧上留下 5–108 像素的旧内容残影（亮差 ≤ 88），已一并修正；cand3 相对 cand 的像素差为 0。
3. **120 秒连续播放 + 6 次整场跳转（帧 600→9000）+ 跳转后再播 10 秒**：稳态帧间隔中位 16.7 ms、90 分位 16.7 ms，超过 50/100/250 ms 的长帧为 0；总进程内存从加载后约 1.55 GB 升到播放结束 2.19 GB（其中渲染进程 975→1597 MB），GC 后 2.07 GB，随后 6 次跳转稳定在 2.10–2.15 GB，跳转后再播回落到 1.38 GB。**没有随播放时长或跳转次数增长的泄漏迹象**；`getImageData` 回读路径未出现持续的内存攀升。
4. **交互与开关核对无异常**：默认页 暂停/播放/恢复/前进/回退/再播 全链路 `frame == dataFrame`，图层绘制计数按预期增长；`?layers=off` 零层绘制、`?layers=player` 仅玩家层、`?layers=shadow` 仅阴影层、`?layers=player,shadow` 与默认一致；全程 0 个未捕获异常、0 个控制台错误、0 个网络失败。
5. **建议**：最终候选为 `cand3/app.js`（SHA256 `54ea50b9f95db014f97c151aaa4658f9e2ecfb50150d13b4ccbec202c65dbd39`），从基线起共 4 处改动（`candidate/base-to-final.diff`：默认开层 + 暂存画布只增不减/整块清空）。**r37/merge 目前并入的仍是初版 cand（90f0f9f8…），需把 `candidate/perf-scratch-grow-only.diff`（2 个 hunk，约 1238–1259 与 1693–1701 行）补入才能获得本报告的性能结果；若只保留 90f0 版本，则存在约 44 fps 的实测帧率回落。**

## 9. 测量环境与口径

- 无头 Chromium + 真实 GPU（`--disable-gpu=false`），1920×1080 输出，游戏 `server.mjs` 由脚本自起、仅在回环端口，不触碰 54420 端口；两次基准前后宿主负载约 8–12（同时有其它子任务运行），因此**只用同一时段内相邻采集做对照**，跨时段不比较绝对值。
- 帧率取脚本内 raf 回调间隔统计（steady 跳过前 5 秒）；绘制耗时由页面内渲染计时差值给出（`renderTotalMs` 增量 / 绘制次数，含小地图）；内存为整棵 Chromium 进程树 RSS 合计。
- 关键数据（JSON 在 `results/` 与 `candidate/`）：
  - `perf-cand3-120s.json`：120 s，7066 帧，58.84 fps，绘制 10.77 ms/次（小地图 1.84 ms），跳转 6 次，0 长帧，0 错误。
  - `ab-cand3-r1.json`：30 s，1799 帧，60 fps，9.31 ms/次；同日对照 `ab-base-r1/r2`（57.08 / 57.05 fps，8.90 / 8.44 ms）、`ab-cand-r1/r2`（44.94 / 43.94 fps）、仅阴影层 `ab-cand-shadow`（55.64 fps）、仅玩家层 `ab-cand-player`（50.36 fps）——可见初版回归在两层任一开启时都存在，属两层共用的暂存画布重建开销；改为只增不减后消失，与回读路径无关。
  - `ab-cand2-r1.json`：30 s，1800 帧，60 fps，9.42 ms/次（修复残影前的只增版）。
  - `controls-cand3.json`：交互与开关。
  - `capture-cand3.json`：18 帧重采（画面结果与初版 cand 一致，`shots/cand3/`）。
- 早先的 `perf-base-120s` / `perf-cand-120s-r2` 因宿主同时承载多路任务出现 11 fps 量级结果，属环境干扰，仅作记录、不作结论依据。

## 10. 交付物增补（work/r37/world）

- `candidate/app.js`（= cand3/app.js）、`candidate/base-to-final.diff`、`candidate/perf-scratch-grow-only.diff`
- `candidate/perf-cand3-120s.json`、`candidate/ab-cand3-r1.json`、`candidate/ab-cand2-r1.json`、`candidate/controls-cand3.json`、`candidate/capture-cand3.json`、`candidate/hud-compare-cand3-frame600.png`
- `shots/cand3/cand3-hd-{01..18}.png`（与 `shots/cand/cand-hd-*.png` 逐字节相同）
- `shots/hud-compare-cand3-frame600.png`（暂停态、带完整顶栏/小地图/控制栏的全屏截图，供 HUD 对照）
- 待 Lead 注意：`r37/merge/snap/app.js` 尚需并入 `perf-scratch-grow-only.diff` 两个 hunk；已就此事向 Lead 单独说明。
