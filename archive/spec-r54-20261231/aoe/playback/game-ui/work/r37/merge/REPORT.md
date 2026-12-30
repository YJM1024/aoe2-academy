# R37-MERGE：三候选合并与回归验证报告

日期：2026-12-27
目录：`/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r37/merge`
基准：`playback/game-ui/public`（app.js SHA256 `9350b540a50dd72c55ac373b267f5a53fc410e43b3de286e669cd11c837d0202`，349670 B）

## 1. 结论

**建议 promote（可晋升）。** 合并后在自有临时端口（server.mjs `--port 0`，仅 127.0.0.1，未触碰原版游戏与 54420 端口）完成了画质、回退、菜单、默认行为、核心交互、冒烟全部验证，结果全部通过，无运行时异常、无控制台错误、无非取消网络失败。

- 世界区 18 帧 luma SSIM：旧基线 0.5428 → 合并默认 **0.5995**（+0.0567）；整屏 0.5299 → **0.5691**。
- 合并默认数值与 r36-world 报告中的“原生贴图候选 + 玩家层/阴影层诊断”（r36 `pair-ref-cand2-layers.json`：0.5995186877701759 / 0.5690889130188681）一致到 1e-9；18 张抓图与 r36/world 对应诊断组合逐字节相同（18/18）。
- 两个回退口径逐字节吻合各自基线：`?layers=off` 等于 r36-world 候选（0.5756098 / 0.5538355）；`?terrain=legacy&layers=off` 等于旧基线（0.5427952 / 0.5298611）。
- 菜单候选：主菜单 7 行、谓词过滤重排、options 5 页签、重启确认框 12/12 PASS；默认启动 4 条探针 4/4 PASS（不弹主菜单、F10 不开、Esc 不开、无错误）。
- 冒烟 25 PASS / 0 FAIL / 1 N/A（N/A 为基线规则：默认主菜单 opt-in 已禁用，与 r36-gate 相同）。
- 三道 app.js 差异的 hunk 位置互不重叠，无需冲突裁决：menus 在 4084/4136/4158，world 在 11/657/1454，world2 在 3899；合并后为 7 个 hunk，全部来自三个来源 diff 的并集（已用 `patch -p2` 顺序打补丁验证可重现，见 `scripts/rebuild-snap.sh`）。

**已知风险（需 Lead 知悉，不改变本次合并的通过结论）**

1. 玩家色层与阴影层提升为默认开启：该两层在 r37/world 报告中自述为“近似实现”（玩家层为近似式、半分辨率蒙版、JSON 导出调色板；阴影层 1/4 分辨率预乘近似），**不是规范达成**；并且玩家层路径包含 `getImageData` 回读，对真实帧率的开销尚未做正式性能门（本次只做了一次非门禁的性能观察，见 §6，数据受无头环境抖动影响，不足以作为性能结论）。
2. 地形 UV 相位与 mip 选择按最严规范口径仍属未解项（r36/world 报告 §遗留 U2）。本候选已去掉拟合相位与 mip1 降采样，改为无偏移 + 原生 2048² 原图；是否可晋升由 Lead 按规则裁定，如按最严口径不认可，回退开关 `?terrain=legacy` 已实测可用。
3. 玩家层、阴影层与地形改动均来自候选自测，本报告验证的是“合并无冲突、可回退、无回归”，不代表单项已达到整屏 SSIM ≥ 0.98 的验收口径。

## 2. 合并文件清单

与 public 逐文件比对（`results/file-inventory.json`，public 443 文件 / merged 444 文件）：440 个文件 SHA256 与 public 完全一致，0 删除，3 个修改 + 1 个新增。

| 文件 | 相对 public | 大小(B) | SHA256 |
|---|---|---|---|
| app.js | 修改 | 350425 | `17f48a1e848324e0085e10d371246f469a862bdae11746f93ef02c2b1bceaf0d` |
| index.html | 修改（+1 行 hotkeys-data.js） | 19183 | `015c691f294be3aeceab7643122f5218c0756472301bc58aee38d4d36e6faad6` |
| mainmenu/options/options.js | 修改 | 43938 | `36510189db86b058a6d024ae4d4b90a5af71f2a4228378283907bde2d9b271a1` |
| mainmenu/options/hotkeys-data.js | 新增 | 19176 | `ded806b7260f33c30628b2f550d2420d1354d374f357b347e37351b574639c31` |

public 基线（供核对）：app.js `9350b540a50dd72c55ac373b267f5a53fc410e43b3de286e669cd11c837d0202`；index.html `9c92e39a100cf2b5dc4fef5ff5c1c029989423003f724bdccd71a29266ce0ba1`；mainmenu/options/options.js `9a9d0d93c59e44d581a1f4ae2a7367f3cf01280c4d5b31b2a3d5cf819a563d93`。

三个来源（sha 均为其 app.js）：r36-menus snap `f3b5c61e02139cbf153c61bb5d0557524a3856b45c59412ffba99ab76e4854d5`、r36-world deliverables `e20df355329fa5b56e9c1fce6925b42cb4e79550911304244db907a6e6c3b960`、r37-world2 candidate `90f0f9f80020e5d1ef30efe67aa299bf0b629768c2ea56fd8253881ca926c481`。合并后 `snap/app.js.orig` 已还原为 public 原样，确保 diff 仅预期文件变化。

### app.js 7 个 hunk（`diff/app.js.unified.diff`）

| # | 源 | 位置 | 内容 |
|---|---|---|---|
| 1 | r36-world | @@ -11 | `TERRAIN_UV_MODE = get('terrain') !== 'legacy'` |
| 2 | r36-world | @@ -657 | 世界模式地形贴图 `/assetpack/terrain/textures/<pict>.png` |
| 3 | r36-world | @@ -1454 | `tx=wx*204.8, ty=wy*204.8, ipf=1` |
| 4 | r37-world2 | @@ -3899 | `if (lq === null) { player=true; shadow=true; } else {…}` |
| 5 | r36-menus | @@ -4084 | `mmVisibleIdx()` 新增 + `mmItemRect` 按可见槽位重排 |
| 6 | r36-menus | @@ -4136 | `mmDraw` 跳过不可见项 |
| 7 | r36-menus | @@ -4158 | `mmSetFocus` 在可见项中循环 |

diff 目录：`app.js.unified.diff`（69 行）、`index.html.unified.diff`（10 行）、`options.js.unified.diff`（297 行）、`hotkeys-data.js.unified.diff`（5 行，“/dev/null 对比”，仅新文件声明）、`merge-vs-public.unified.diff`（`diff -ruN --exclude=app.js.orig` 的合并版全量对照）。

可复现：`sh scripts/rebuild-snap.sh` 从 public + 三个来源 diff 重建到 `tmp/rebuild-<pid>/`，app.js sha 与交付一致，`diff -rq snap tmp/rebuild-*` 为 SNAP_MATCHES_DELIVERED（exit 0）。未删除任何文件。

语法检查：`node --check` 通过 snap/app.js、snap/mainmenu/options/options.js、snap/mainmenu/options/hotkeys-data.js（node v26.13.1）。

## 3. 画质验证（18 帧参考帧，世界区 ROI 340,100..1530,940）

采集：`scripts/capture.mjs`（复用 r37/world 脚本，SNAPS 改为 `{cand: merge/snap}`），无头 Chrome，本机回环 gzip 静态 transport 指向自有 server.mjs 临时端口 0，参考帧来自 `playback/reference/game/`。评分：`scripts/pairscore.py`（luma SSIM 同官方口径）。

| 变体（query） | 世界区 luma SSIM | 世界区 RGB SSIM | 世界区 MAE | 世界区 bias | 整屏 luma SSIM | 整屏 MAE |
|---|---|---|---|---|---|---|
| **合并默认（无 query）** | **0.5995** | **0.6167** | 23.32 | +5.81 | **0.5691** | 28.44 |
| `?layers=off`（回退两层，地形仍原生） | 0.5756 | 0.5927 | 24.81 | +8.48 | 0.5538 | 29.47 |
| `?terrain=legacy`（回退地形，两层仍开） | 0.5651 | 0.5806 | 23.07 | −2.51 | 0.5442 | 27.17 |
| `?terrain=legacy&layers=off`（全回退=旧基线） | 0.5428 | 0.5581 | 24.17 | +0.01 | 0.5299 | 27.95 |

- `results/ref-vs-terrain-legacy.json`：`?terrain=legacy` 由同一 pairscore 独立评分得 0.5651028 / 0.5442014，与 r37/world2 候选自测值一致。
- 逐帧一致性核对：`results/byte-compare.json` —— 合并默认 18/18 帧与 `work/r36/world/shots/cand2/diaglayers-cand2-hd-NN.png` 逐字节相同；`?terrain=legacy` 18/18 与 `work/r37/world/shots/cand/cand-hd-NN.png` 相同；`?layers=off` 18/18 与 `work/r36/world/shots/cand2/cand2-hd-NN.png` 相同；全回退 18/18 与 `work/r36/world/shots/base/base-hd-NN.png` 相同。`?terrain=legacy` 的结果 0.5651 与 r37-world2 候选默认（= world 层在旧地形上的结果）数值一致；`?layers=off` 0.5756 与 r36-world 候选一致；全回退 0.5428 与旧基线一致。
- 抓图网络与错误：默认 772 请求 / 772 响应 / 0 HTTP≥400 / 0 failure；`?terrain=legacy` 762/757/5 个 failure 全部 `canceled:true`（0 非取消）/ 0 exc / 0 consoleError；`?layers=off` 565/565/0；both-off 563/563/0。4 次采集均 `ok=true`、18 条记录。（`results/capture-*.json`、`logs/`）
- 合并默认逐帧世界区 luma SSIM：hd-01 .5330 · 02 .5376 · 03 .5336 · 04 .5882 · 05 .6013 · 06 .6134 · 07 .5926 · 08 .6107 · 09 .6043 · 10 .6041 · 11 .6452 · 12 .6315 · 13 .6452 · 14 .6469 · 15 .6466 · 16 .6505 · 17 .6573 · 18 .4494。整屏逐帧见 `results/ref-vs-merged.json`。

## 4. 菜单与默认行为验证

工具：`tools/menus_shot.mjs`（来自 r36/menus/tools，GATE=merge，snap=merge/snap），结果 `results/r37-merge-menus.json`，**12/12 PASS**：
- `?mainmenu=1` 打开且 7 行（exit/stats/load/ca/options/restart/cancel）全部可见、字体/贴图已加载；
- MEN-08：谓词过滤（隐藏 stats/load/restart）后剩余 4 项连续重排 y=414.8/457.23/499.66/542.09，focus=3，隐藏项不占位；
- options 5 页签（界面/图像/音频/游戏/热键）逐页渲染，controlCount=122、approxRows=0、assets 41/41 加载；页签名正确；
- 重启确认框打开且贴图加载；无 exceptions/console/log/http 错误。截图：`shots/01-mainmenu.png`、`01b-mainmenu-filtered.png`、`02-options-tab1..5-*.png`、`03-after-options-close.png`、`04-restart-confirm.png`。

默认启动 4 条探针（`tools/probe_menus_default.mjs`，复用 r36/menus-review 并改 GATE=merge），结果 `results/r37-merge-menus-default.json`，**4/4 PASS**：默认 boot mainmenu closed（open=false, enabled=false，7 项可见）；F10 后仍 closed；Esc 后仍 closed；无 exceptions/console/http。截图 `shots/menus-default-boot.png`。

运行时开关探针（`tools/probe_flags.mjs`，结果 `results/r37-merge-flags.json`，**7/7 PASS**）：默认 `layers.player=true, shadow=true, requested=null, atlasAvailable=true`，默认地形 8 张 `/assetpack/terrain/textures/*.png` 全 200、旧 `/data/terrain/*.png` 0 张（仅 `terrain-map.json` 1 个，属地图元数据，不算贴图）；`?terrain=legacy` 8 张旧 `/data/terrain/*.png`、0 张 assetpack、两层仍 true；`?layers=off` 两层 false、地形仍 assetpack；`?terrain=legacy&layers=off` 两者皆回退；4 种 boot 主菜单均 enabled=false/open=false；无 exceptions/consoleErrors。

## 5. 冒烟与核心交互

`tools/r30_smoke.mjs`（复用 r36/gate/scripts 原件，无改动；GATE=merge），`R30_MIN_FREE=40 R30_LABEL=r37-merge-smoke node tools/r30_smoke.mjs --snap "$PWD/snap" --out r37-merge-smoke` → `results/r37-merge-smoke.json`，**25 PASS / 0 FAIL / 1 N/A，ok=true**：
- 默认加载：preset=native、debug=false、ready、frame=0、frameCount=9487、rows=3877；字体 6/6 页解码；核心资源全 200；0 exceptions/console.error；无非取消网络失败。
- 布局：4 个速度按钮 0.5/1/2/8 坐标 (98.5/136.5/174.5/212.5, y=1019) 35×35；seekbar 隐藏；速度按钮标题正确（较慢/正常/较快/最快）。
- 真实鼠标点速度 0.5→1→2→8→1 全部直接生效且保持暂停。
- 键盘：ArrowRight 10→11、ArrowLeft 11→10 精确；Space 播放→暂停（2014 冻结）；End → frame 9486 停止并弹出 2 按钮结束提示（返回地图/离开地图）；Esc 关闭提示且 frame 保持 9486；Home → frame 0 冻结。
- `#btn-play` 真实点击启动 1×（eff 0.946，+35 帧）；播放中鼠标点 0.5× 生效（eff 1.085）；暂停冻结；2× 播放后暂停正常。
- 默认主菜单为 opt-in（1 条 N/A，与 r36-gate 口径一致：enabled=false、closed、hidden）。
- `?debug=1`：preset=dev、seekbar 可见、speed-group 5 按钮可见、4× 按钮可用。
- 截图 `shots/r30-smoke-r37-merge-smoke-final.png`。

## 6. 性能观察（非门禁，仅供参考）

`tools/probe_perf.mjs` → `results/r37-merge-perf.json`：在无头 Chrome 中 seek 到 2000 帧后以 1× 播放约 4 秒，读取 `getState()` 的渲染统计与堆占用。默认（两层开+原生地形）`renderMsAvg=83.9`、4.3 s 内推进 77 帧、layerDraws shadow 4687/player 1176、layerNotReady 321/91、堆 278.7 MB；`?layers=off` `renderMsAvg=75.2`、4.1 s 内 78 帧、堆 334.1 MB；`?terrain=legacy&layers=off` `renderMsAvg=85.2` 但 8.9 s 内仅 14 帧（该次负载明显受环境抖动影响，数字不可比）。结论：仅能确认默认路径下两层的绘制调用确实发生、无报错；中位数与真实帧率未测，正式性能门待补。

## 7. 产物清单

- `snap/`：合并后的完整公开版副本（444 文件）。
- `diff/`：4 个分文件 unified diff + 合并版全量 unified diff。
- `scripts/`：`capture.mjs`、`transport.mjs`、`pairscore.py`、`specs18.json`、`rebuild-snap.sh`。
- `tools/`：`r30_lib.mjs`、`transport.mjs`、`menus_shot.mjs`、`probe_menus_default.mjs`、`probe_flags.mjs`、`probe_perf.mjs`、`r30_smoke.mjs`。
- `results/`：`capture-*.json`（4 次）、`ref-vs-*.json`（3 次评分）、`byte-compare.json`、`file-inventory.json`、`r37-merge-menus.json`、`r37-merge-menus-default.json`、`r37-merge-flags.json`、`r37-merge-smoke.json`、`r37-merge-perf.json`、`merged-changed-files.sha256`、`harness-files.sha256`。
- `shots/`：菜单/默认/冒烟截图；`shots/cand/`：18 帧 × 4 变体抓图。
- `logs/`：4 次采集日志、菜单/默认/开关/冒烟/性能日志、Chrome stderr。
