# R41 合并候选 MERGE：颜色/地形 + 界面残留（color-terrain × hud-residual）

日期：2026-12-28。目录：`playback/game-ui/work/r41/merge/`（下称 merge）。基线：`playback/game-ui/public/`（R40 已晋升默认）。
性质：内部文档（给 Lead 与后续轮次）。未改 `public/`、未改 `server.mjs`、未提交 git、未更新正式哈希清单、未启动原版游戏。

## 一、结论

两个已完成的 R41 候选（颜色/地形线 `color-terrain`、界面线 `hud-residual`）合并为一份候选，合并干净：双方改动落在不同位置，无一处冲突、无需改写任何一方语义；`app.js` 可以按任一顺序（先 color-terrain 再 hud-residual，或反向）用 `patch --fuzz=0` 原样叠加后被 `public/` 在无冲突下重建，结果逐字节等于本目录 `cand/app.js`。

四条地形资产已进入正式资源目录 `playback/assets/extracted/terrain/`（两条为新增、两条早已存在且逐字节相同）；候选 `app.js` 使用的 `/assets/terrain/...` 走 `server.mjs` 既有静态路由，**不需要改 `server.mjs`**，实服 `http://127.0.0.1:54420` 直接取回四文件 HTTP 200。

全部门禁在含资产快照 `tmp/snap-cand` 上通过：冒烟 36/36、r40 交互探针 13/13、音频冒烟 27/27、开关矩阵 18/18、界面人脸探针 9/9、`?terlayer` 开关探针 4/4、单元测试 16/37/14（全过）、18 帧抓图零错误。性能背靠背 2 配对 × 30 s：帧率同为 60、绘制平均耗时 7.085 ms 对 7.083 ms（+0.001 ms，+0.01%），无 >5% 回退；代价是常驻内存约 +290 MB（地形图层贴图，见 §六）。像素变化为预期内的（地形图层 + 后处理逐步截断），与 color-terrain 单独候选逐帧逐字段一致。

**建议晋升**，由 Lead 执行：把 `cand/` 的 3 个改动文件 + `cand/assets/terrain/` 恢复到 `public/`，并更新正式哈希清单（见 §九）。

## 二、候选组成

基线 `public/`（2026-12-28 复核）：`app.js dc5121da…` 400086 B、`app.css 868f40f1…` 29308 B、`index.html cb6193d9…` 20687 B、`colorlight.js 705f9bad…` 32265 B、`server.mjs 4035fee9…`（未改）。

| 文件 | public | color-terrain 候选 | hud-residual 候选 | **merge 候选（最终）** | 来源 |
|---|---|---|---|---|---|
| app.js | dc5121da… 400086 | c970600b… 406119 | 6dbb09ee… 402075 | **d5f8f71f… 408108** | 两者都改，合并 |
| colorlight.js | 705f9bad… 32265 | 8a22c920… 32653 | = public | **8a22c920… 32653** | 只 color-terrain 改 |
| index.html | cb6193d9… 20687 | = public | ecaba693… 21798 | **ecaba693… 21798** | 只 hud-residual 改 |
| app.css | 868f40f1… 29308 | = public | = public | 868f40f1…（未动） | 无改动 |
| assets/terrain/textures/g_ds3.png | — | 新增 | — | 9833ecff… 7428076 | color-terrain |
| assets/terrain/textures/g_gr5.png | — | 新增 | — | 8ad2a9f2… 6892854 | color-terrain |
| assets/terrain/masks/dirt.png | — | 新增 | — | f815356c… 527085 | color-terrain |
| assets/terrain/masks/blend_mask_01.png | — | 新增 | — | 66d524c7… 526377 | color-terrain |
| assets/terrain/terrain-types.json | — | 参考附档 | — | 8f78d344… 4594 | color-terrain，仅参考（app.js 不读取） |

- `cand/` 共 463 个文件，`public/` 共 458 个；`diff -rq public cand` 仅 4 处不同：`app.js`、`colorlight.js`、`index.html` 与新增 `assets/` 目录（5 文件）。
- `cand.sha256`：上述 8 个变更/新增文件（格式同 `work/r40/merge/cand.sha256`）。
- `cand.patch`：相对 public 的统一差异（app.js 215 行 + colorlight.js 34 行 + index.html 61 行，共 310 行）；同样内容分存于 `results/merged-app.diff`、`results/merged-colorlight.diff`、`results/merged-index.diff`。`results/` 不放颜色/地形与界面双方各自的原始差异（在各自 `results/` 下）。
- 双方改动全量继承证据：
  - `cand/colorlight.js` 与 `../color-terrain/cand/colorlight.js` 逐字节相同，`cand/index.html` 与 `../hud-residual/cand/index.html` 逐字节相同，`cand/app.css` 与 `public/app.css` 逐字节相同。
  - 相对 `public` 的 `app.js` 差异共 11 个 hunk：7 个来自 color-terrain（±行号偏移后逐字相同），4 个来自 hud-residual（同上）。相对颜色/地形候选剩 4 个 hunk（全是界面改动）；相对界面候选剩 7 个 hunk（全是颜色/地形改动）。无重复、无丢失。
- app.js 行号对照（public → merge，便于查证）：颜色/地形块 12/731/848/894/1850/1920/4588 → merge 12/773/936/983/1940/2022/4693；界面块 102/125/3481/4840 → merge 115/138/3585/4947。

## 三、合并方法与冲突解决

方法（纯文本补丁，无 git）：
1. 以 `public/app.js` 为底，分别导出双方相对 public 的统一差异：`tmp/ct-app.diff`（7 hunk）、`tmp/ct-colorlight.diff`、`tmp/hud-app.diff`（4 hunk）、`tmp/hud-index.diff`。
2. 顺序 A：`cp public/app.js → patch ct-app.diff → 得 ../color-terrain/cand/app.js（逐字节相同）→ patch hud-app.diff（--fuzz=0 成功）→ 逐字节等于 cand/app.js`。
3. 顺序 B（反向）：`cp public/app.js → patch hud-app.diff → 得 ../hud-residual/cand/app.js（逐字节相同）→ patch ct-app.diff（--fuzz=0 成功）→ 逐字节等于 cand/app.js`。
4. `node --check cand/app.js` 通过；`results/merged-app.diff` 重导与 `tmp/merged-app.diff` 相同。
5. 双方都改 `app.js`，但 hunk 位置不重叠（最近的一对：public 102-108 与 125-131 之间、public 731 起与 848 附近；界面块最深只到 4840 附近，颜色/地形块到 4588 附近，都未越界），patch 无需偏移、无 fuzz、无 reject。

**冲突：无。** 语义交叉复核两处：
- 界面线在 `app.js` 3481/3513 附近新增 `r41BindHudFaces()` 调用，颜色/地形线在 1850-2022 新增 `terrainLayer`；调用时机都在 `r30BindFaces()` 之后、加载完成后，互不依赖。
- color-terrain 的图片 URL 为 `/assets/terrain/textures/<lp>.png`（第 806 行）与 `/assets/terrain/masks/<mf>.png`（第 807 行）；界面线的素材均为既有 `/ui/...` 路径，互不相交。
- 双方均未改 `app.css`；均未改 `server.mjs`。

## 四、资源接入

正式资源目录既有结构：`playback/assets/extracted/terrain/{textures(g_des,g_ds2,g_fc1,g_fm1,g_fm2,g_for,g_grs,g_wtr), masks(26 个含 dirt.png、blend_mask_01.png), blends, water, thumbs, ...}`。

| 候选资产 | 正式目录状态 | 处理 |
|---|---|---|
| textures/g_ds3.png | 合并前不存在 | 追加新文件（7428076 B，9833ecff…）|
| textures/g_gr5.png | 合并前不存在 | 追加新文件（6892854 B，8ad2a9f2…）|
| masks/dirt.png | 合并前已存在（2026-12-18），与候选逐字节相同 f815356c… | 无需复制，未覆盖 |
| masks/blend_mask_01.png | 合并前已存在（2026-12-18），与候选逐字节相同 66d524c7… | 无需复制，未覆盖 |
| terrain-types.json | 正式目录无 | 仅参考附档，**未**复制（app.js 不引用）|

- 因两条新文件在合并前不存在，不存在「同名不同哈希」情况，故未停下、未覆盖任何已有文件；也没有需要备份的旧文件（新增前正式目录里没有同名项）。两条 masks 在不同哈希时会被停下报告，实际哈希一致。
- `results/asset-intake.json`：逐条记录候选/正式 SHA256、字节、时间与相等判定，以及「正式目录已有同名项且相同」的结论。
- `server.mjs`：**未改**。`server.mjs:261-262` 早已把 `/assets/*` 映射到 `playback/assets/extracted`；候选 `app.js` 用 `/assets/terrain/...` 的正式路由，未新增 `/assets/...` 之外的路由。证据：`results/r41-merge-terlayer-snapassets.json` 实测 harness 路由取回四文件 200 且与磁盘字节一致；实服 `127.0.0.1:54420` 直接 GET 四文件均为 200，长度 7428076/6892854/527085/526377。
- 正式清单 `playback/assets/extracted/manifest.json` 的 `terrain.textures` 仍是旧的 8 项，未含 g_ds3/g_gr5 与两张 mask；**未更新**（按要求由 Lead 晋升时处理）。
- 候选自带的 `cand/assets/terrain/` 5 文件保留，作为候选快照可独立运行；测试快照 `tmp/snap-cand` 是 `cand/` 全量副本（含 assets），因此同时验证了「走正式目录资源」。

## 五、门禁结果（合并候选 `tmp/snap-cand`，app.js d5f8f71f…）

所有门禁均在含资产快照上重跑（第一次冒烟/探针在复制 assets 前跑过一次，同样全过，见 `results/r41-merge-smoke.json`、`results/r41-merge-terlayer.json`；下表用含资产版）。对齐 `work/r41/gate/scripts` 的脚本，原样拷贝到 `scripts/`；`capture_merge.mjs` 自带 `SNAPS={cand:tmp/snap-cand,base:tmp/snap-public}`；`probe_merge_flags` 结果另存为 `results/r41-merge-flags.json`；`unit_audio.mjs` 读 `tmp/snap-cand`，`unit.mjs`/`unit_counters.mjs` 读 `cand/app.js`。

| 门禁 | 项数 | 结果 | 证据 |
|---|---|---|---|
| 冒烟 `r39_smoke.mjs` | 36 | **36/36 PASS** ok=true，异常/console.error/HTTP≥400/网络失败全 0 | `results/r41-merge-smoke-snapassets.json`、`logs/r41-merge-smoke-snapassets.log` |
| r40 交互探针 `probe_r40_ctl.mjs` | 13 | **13/13 PASS** | `results/r41-merge-ctl.json`、`logs/r41-merge-ctl.log` |
| 音频冒烟 `r40_av_smoke.mjs` | 27 | **27/27 PASS** | `results/r41-merge-av.json`、`logs/r41-merge-av.log` |
| 开关矩阵 `probe_merge_flags.mjs` | 18 | **18/18 PASS**（含 ?hpcolor/?hpclassic/?camlin/?camlegacy/?mainmenu=0/?r38/?r38=0/?r39cache=0/?hudfix/?agefit/?speedfit 等） | `results/r41-merge-flags.json`、`logs/r41-merge-flags.log`、`shots/flags-r40/` 13 张 |
| 界面人脸探针 `probe_hudfaces.mjs` | 9 | **9/9 PASS**（33 素材 200、真实指针切换、aria/title 原文） | `results/r41-merge-hudfaces.json`、`logs/r41-merge-hudfaces.log` |
| `?terlayer=0` 开关探针 `probe_terlayer.mjs`（新增，本目录编写） | 4 | **4/4 PASS** | `results/r41-merge-terlayer-snapassets.json`、`logs/r41-merge-terlayer-snapassets.log`、`shots/terlayer/` |
| 18 帧抓图 `capture_merge.mjs --variants cand,base` | 36 记录（18×2） | **零错误**：consoleErrors/httpErrors/nonCanceled 全 0；cand 660 请求 / base 657（多 3 个请求，见下注） | `results/r41-merge-capture.json`、`logs/r41-merge-capture.log`、`shots/cand/`、`shots/base/` |
| 单元测试·音频 `unit_audio.mjs` | 37 | **PASS 37/37**（读 tmp/snap-cand） | `results/unit.json`、`logs/unit-audio.log` |
| 单元测试·资源条 `unit_counters.mjs` | 14 | **14 passed / 0 failed**（读 cand/app.js 的 CTL 块） | `results/unit-counters.json`、`logs/unit-counters.log` |
| 单元测试·时代条 `unit.mjs` | 16 | **ALL PASS (16)**（读 cand/app.js 的 ageBarState） | `results/unit-report.json`、`logs/unit-agebar.log` |
| 语法 `node --check` | app.js（+ 原有 colorlight） | 通过 | 本文件 §三 |
| 正式哈希核验 `game-ui/scripts/verify-hashes.mjs` | 证据 159 / 交付 3454 | **OK** rc=0：bad 0、missing 0、uncovered 0 | `logs/verify-hashes.txt` |

- `?terlayer=0` 探针 4 项：① 正式路由 `/assets/terrain/{textures/g_ds3,textures/g_gr5,masks/dirt,masks/blend_mask_01}.png` 四文件 200 且字节与正式目录一致；② 默认（`terlayer` 开）页面确实请求四张图层资源，全 200；③ `?terlayer=0` 同帧可达、暂停、零 `/assets/terrain/` 图层请求；④ 两模式零 console errors/exceptions/logErrors/httpErrors/非取消网络失败。同帧 1425 下 on 对 off 差异 461338 px（22.25%，max 145，集中在 940 行以上地形区 422166、以下 39172）——`results/terlayer-on-vs-off.json`；该对比只是开关隔离，与 public 不可比（截图时机不同）。
- 注：`capture_merge` 的 660 vs 657 请求差，与图层资源首次加载同向（base 走同一抓图流程；冒烟侧 `/assets/terrain/` 请求 36 次全 200，见探针 ② 与抓图 `network` 计数）。该差值只记录、未逐请求比对。

## 六、性能（back-to-back 交错，2 配对 × 30 s）

方法：`scripts/bench_ab_merge.sh`（由 `work/r41/gate/scripts/bench_ab_r41.sh` 拷贝，仅改标签正则 `r41-merge-(new|base)-rN`）；`scripts/bench.mjs --mode headless --play-ms 30000 --sample-ms 0`，同一 1200 帧起播，1920×1080 DPR1，一次只跑一个 Chrome，臂间 6 s，r1 先 new 后 base、r2 先 base 后 new。`NEW_SNAP=tmp/snap-cand BASE_SNAP=tmp/snap-public PREFIX=r41-merge PLAY_MS=30000 ROUNDS=2 bash scripts/bench_ab_merge.sh` → ALL_DONE。

| 指标 | 合并候选（new）r1 / r2 | public（base）r1 / r2 | 配对差（new−base）|
|---|---|---|---|
| FPS | 60 / 60 | 60 / 60 | 0 |
| raf 间隔 p50 / p99 / max (ms) | 16.7 / 16.8 / 16.8 两轮 | 16.7 / 16.8 / 16.8 两轮 | — |
| 帧超 100 ms 次数 | 0 / 0 | 0 / 0 | — |
| trueDraw 平均 (ms) | 7.019 / 7.15（均值 7.085） | 7.077 / 7.089（均值 7.083） | **+0.001 ms（-0.058 / +0.061），约 +0.01%** |
| minimap 平均 (ms) | 1.798 / 1.843（1.821） | 1.845 / 1.848（1.847） | −0.026 ms |
| activePaint | 0.9928 / 0.9678 | 0.9950 / 0.9894 | 略降 |
| 页面窗口 (ms) | 30002.6 / 30002.8 | 30001.4 / 30007.9 | +0.6 ms（噪声内）|
| 宿主 CPU% 窗口内 | 26.3 / 34 | 25 / 26.3 | 略高（噪声内）|
| JS 堆 used（after） | 183.8 / 163.4 MB | 200.7 / 168.7 MB | 候选略低 |
| Chrome 总 RSS afterLoad / afterPause / afterGc (MB) | 2116.5→2156.5→2026.9 / 1981.9→2172.1→2013.4 | 1634.8→1879→1738.7 / 1639.3→1892.6→1738.5 | **+约 400→+290 MB（renderer 约 +290 MB）** |

- 证据：`results/r41-merge-{new,base}-r1.json`、`-r2.json`、`results/bench-ab-summary.json`、`logs/bench-ab-merge.log`、`logs/summarize-bench.txt`、`logs/r41-merge-{new,base}-r*.log`；`scripts/summarize_bench_r41.mjs` 已改读本目录标签。
- 判定：**无 >5% 性能回退**——绘制/帧率/minimap 实质持平（+0.01% 远小于噪声）。内存是地形图层贴图的常驻代价（renderer 1071-1074 → 1417-1427 MB，+约 345 MB afterLoad，afterGc 差约 +300 MB）：`g_ds3` 7.4 MB、`g_gr5` 6.9 MB 解码成位图 + 离屏合成图案表所致，属该功能预期；不在本轮优化范围。两轮间 CPU/RSS 波动与渲染器启动差异大于候选与基线差，故仅作记录，未据此判定回退。
- 未出现 `cdp ws not open`，无需重试；ps 无残留 Chrome/bench 进程。

## 七、像素对照（18 帧，合并候选 vs public，同帧同法）

方法：`capture_merge.mjs` 36 记录（cand 与 base 各 18 帧，hd-01..hd-18）；`scripts/diff18_merge.py`（Pillow 13.0/numpy 2.5，`/Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/bin/python`）逐像素绝对差。结果 `results/pixdiff18-merge.json`、区域 `results/pixdiff18-regions.json`，放大差异图 `shots/diff-amp/amp-hd-{01,05,10,18}.png`。

| 帧 | 差异像素 | 占比% | 行 <700 | 行 700-900 | 行 900-1080 |
|---|---|---|---|---|---|
| hd-01 | 261668 | 12.6190 | 203929 | 6690 | 51049 |
| hd-02 | 260982 | 12.5859 | 203235 | 6698 | 51049 |
| hd-03 | 249437 | 12.0292 | 191642 | 6605 | 51190 |
| hd-04 | 238926 | 11.5223 | 181132 | 6604 | 51190 |
| hd-05 | 234535 | 11.3105 | 176963 | 6382 | 51190 |
| hd-06 | 236957 | 11.4273 | 179349 | 6418 | 51190 |
| hd-07 | 216466 | 10.4391 | 158854 | 6422 | 51190 |
| hd-08 | 214614 | 10.3498 | 157008 | 6416 | 51190 |
| hd-09 | 176761 | 8.5244 | 123348 | 13775 | 39638 |
| hd-10 | 175071 | 8.4429 | 123860 | 13758 | 37453 |
| hd-11 | 167188 | 8.0627 | 125086 | 13818 | 28284 |
| hd-12 | 171038 | 8.2484 | 124987 | 13815 | 32236 |
| hd-13 | 162980 | 7.8598 | 125110 | 13810 | 24060 |
| hd-14 | 162929 | 7.8573 | 125056 | 13813 | 24060 |
| hd-15 | 163227 | 7.8717 | 125278 | 13868 | 24081 |
| hd-16 | 162954 | 7.8585 | 125188 | 13826 | 23940 |
| hd-17 | 159047 | 7.6701 | 121095 | 13871 | 24081 |
| hd-18 | 187951 | 9.0640 | 152732 | 18651 | 16568 |

- 汇总：18 帧全部有差异（无逐字节相同帧）；占比 **7.67%–12.62%**，均值 9.65%；单通道最大绝对差 121–138；平均绝对差 0.52–1.52。bbox 覆盖全屏（受少量遍及像素影响，非整屏重绘）。
- **归属**：与 color-terrain 单独候选的 `results/pixdiff18.json` 逐帧逐字段（diffPixels/diffPct/maxAbs/meanAbsDiff/bbox）完全相同，18 帧候选截图与 `../color-terrain/shots/cand/` 18/18 逐字节相同，base 18/18 也相同——说明界面候选在静止画面完全不改像素（与其自报「base 与 cand 逐字节相同」一致），合并后的变化全部来自颜色/地形候选。`shots/` 全量与 public 基线各 18 帧逐字节可复算。
- **集中区域**（9×12 网格，每格 160×120，`gridPct` 为该格 18 帧平均差异占比；按行 0-8 即 y 0-120…960-1080）：
  - 差异主要在地形所在的上半屏：行 0-3（y 0-480）各格 0.0-0.48%，最强 0.48（行1-2 列0）、0.46（行1 列6）、0.42（行0 列6）；行 4-6（y 480-840）几乎为 0（≤0.10）。
  - 底边区块：行 7-8 列 5-9（x 800-1600，y 840-1080）0.09-0.52%，是除上半屏地形外第二处集中区（最大在行 8 列 6，0.52%）。它属于颜色/地形候选造成的差异：与 color-terrain 单独候选的逐帧逐字段数值完全相同，而界面候选单独抓图 base 与 cand 18 帧逐字节相同（其改动只涉及 hover/pressed 态与提示文字），故界面改动不是来源。差异具体来自该候选的哪一项（后处理作用范围、小地图地形重绘等）本轮未深挖，只记录位置与归属，不作为 SSIM 判断。
  - 行 8 列 0-4 全 0（资源条左半、命令格左半无差）；行 6 全 0。
- 未证边界：像素差异只记录位置与幅度，**未**逐项核对每格变化是否都符合引擎逻辑（那属 color-terrain 的逻辑验收）；本轮未重跑 SSIM 评分（像素差只作定位与归属记录，不作门槛）。

## 八、未证边界 / 遗留

1. **COL-01 / TER-01 统一合成仍未落地**：合并只继承 color-terrain 的三个可行项（五步逐步截断、地形图层默认开、原生尺寸 UV）；属性/场景/元数据表面、距离雾/视野雾/晕影、WebGL 统一程序不在本轮，仍为 CONFLICT；COL-05/06 与 TER-09 未证未做。
2. **界面线未证**：Disabled/StateGroupActive 时机未实现；只做 hover/pressed 面子；其余「部分/缺失」条目未动（见 `../hud-residual/REPORT.md §四`）。
3. **`?terlayer=0` 仍是试验开关**：本轮按原候选保留，默认开；是否晋升后去掉该开关由 Lead/后续轮次定（color-terrain 建议去掉后晋升；本合并候选未擅自去掉，gate 需它做隔离验证）。
4. **性能内存代价**：常驻 +约 290 MB 未优化；时间维度无回退。
5. 正式 `manifest.json` 与 `public/` 哈希清单未更新（Lead 做）；正式 `public/` 未改；`server.mjs` 未改。
6. 只做了保护 `playback/assets/extracted/terrain` 的新增两条文件，未做种子备份（新增前无同名项，故无覆盖风险；新增时间 2026-12-28 06:22:38，机内时区）；`dirt.png`/`blend_mask_01.png` 早已存在且哈希相同、mtime 2026-12-18 未变。
7. 单元 37/14/16 三项均以合并候选 `cand/app.js`（及 tmp/snap-cand）为源；`unit_audio` 所测音频文件在 public 与候选间未变（沿既有测试）。
8. 未启动原版游戏/Capture Age。

## 九、晋升需 Lead 做

1. 将 `cand/` 的变更恢复到 `public/`：`app.js`（d5f8f71f…）、`colorlight.js`（8a22c920…）、`index.html`（ecaba693…），以及 `assets/terrain/` 的 4 张图（或引用已进入正式 `playback/assets/extracted/terrain/` 的同哈希文件；候选 `cand/assets/terrain/` 自带副本，正式目录的 4 个文件已同哈希就位）。`app.css` 不变。
2. 正式目录已就位（本次已做）：`playback/assets/extracted/terrain/textures/g_ds3.png`、`textures/g_gr5.png` 新增；`masks/dirt.png`、`masks/blend_mask_01.png` 原已有同哈希。**不需要**改 `server.mjs`。
3. 更新正式哈希清单：`game-ui/evidence/deliverables-sha256.txt`（新增/改动：app.js、colorlight.js、index.html，及 `playback/assets/extracted/terrain/` 两条新文件若纳入 deliverables 清单）与 `playback/assets/extracted/manifest.json`（terrain.textures 增两项、mask 参考可由 Lead 决定）；`terrain-types.json` 仅参考，是否入正式目录由 Lead 定。本次 `verify-hashes.mjs` 仍 OK（其覆盖面为 game-ui 文件；playback/assets 不在全部交付清单内），故**覆盖统计未因本次资产新增而变化**（如实说明：本合并未改清单）。
4. 决定是否保留 `?terlayer=0` 开关与内存代价；如需在晋升前再测一次正式目录实服（54420）页面加载，可用 `curl` 或 `scripts/probe_terlayer.mjs` 的 harness 方式（该 harness 用临时 server + 快照）。
5. 可选：把 `results/r41-merge-terlayer-snapassets.json`、`results/asset-intake.json`、`results/pixdiff18-merge.json`、`results/bench-ab-summary.json` 记入 r41 资汇报表。

## 十、文件清单与清理

- `cand/`：合并候选快照 463 文件（public 全量 + 3 改 + assets/terrain 5）。
- `cand.sha256`（8 行：3 源码 + 4 资产 + terrain-types.json）、`cand.patch`（310 行）、`results/merged-{app,colorlight,index}.diff`。
- `results/`：全部门禁 JSON（smoke 含资产版与首轮、ctl、av、flags、hudfaces、terlayer 两版、capture 合并 36 记录、unit 3 份、bench 4 份 + summary、pixdiff 两份、terlayer-on-vs-off、asset-intake）。`logs/`：对应运行日志 + verify-hashes.txt + summarize-bench.txt。
- `shots/`：`cand/`、`base/` 各 18 帧（共 104 MB），`flags-r40/` 13 张，`terlayer/` 2 张，`probe/`、smoke/ctr 终图，`diff-amp/` 4 张。
- `scripts/`：从 gate 拷贝的门禁脚本 + `capture_merge.mjs`（自带快照约定）+ `probe_terlayer.mjs`、`diff18_merge.py`、`bench_ab_merge.sh`（标签改 r41-merge）。`tmp/`：运行期临时目录，收工已清（见 `CLEANUP-LOG.md`）。
- 未修改 `public/`（复核哈希）、未改 `server.mjs`、未 git、未删非本人文件。
