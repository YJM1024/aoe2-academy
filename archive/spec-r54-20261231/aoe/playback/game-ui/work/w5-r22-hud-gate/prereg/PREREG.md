# W5-R22 HUD-GATE — 预注册（r19c 默认晋升门）

- 写定时间：**2026-12-23 09:08 Asia/Shanghai**（在采集任何锚点截图/性能数据之前写定；此后门槛不改，偏差逐条记入 `DEVIATIONS.md` 与报告）
- 任务来源：Lead（父 `lead`，tree `tree-6ea798a7a5b603dd`）指派 `w5-r22-hud-gate`
- 对象：
  - 基线 **base** = 当前生产 `playback/game-ui/public/app.js`，sha256 `c6b3250278ccae2afc9d4492c81f04f8142cb67ab3bf2a48915c4985aeac723b`，250,927 B；app.css `0bf0da725a79a3fe6283ad93ff19b1d8997b80a1cf7bb826cd9b99045a9ed835`；index.html `a89aaf07c6815d57bba07a6dd41b1a42b5445072c98507e8c18040f0569ec2dd`；ui-fonts.js `10f6f4ed3a24eed1c3977e101ae305bb2d841464002f1587bb6a781646f13d2b`
  - 候选 **cand** = R19 隔离 HUD 候选 **r19c**：补丁 `playback/game-ui/work/w3-r19-hud/patch/w3-r19-hud-r19c.patch`（sha256 `971f9ddc…`）施加到 base 的 app.js/app.css 后的字节，须等于 R19 `results/app.js.r19c` / `results/app.css.r19c`：app.js `6ae1c525f8452d729e9854458146a692ffa8132db378f2441c2c7cdeea93fc0f`（254,914 B）、app.css `abc0d7c3d9680fb8d7d9484caa908e23bf6a70bb665265fab29cd4d4146d42ce`（24,937 B）；index.html / ui-fonts.js 不变。
- 硬约束：不写 `playback/game-ui/public`、不重启 `:54420`、不动用户 Chrome/桌面；全部浏览器 `--headless=new` 并在脚本内断言；仅写 `playback/game-ui/work/w5-r22-hud-gate/` 与 `playback/engine-spec/W5-R22-HUD-GATE-2026-12-23*`。
- 证据根 `W/` = `playback/game-ui/work/w5-r22-hud-gate/`。生产指纹在开始/结束各记一次。

## 1. 变体、快照与传输

| variant | 快照目录 | app.js | app.css | URL |
|---|---|---|---|---|
| base | `W/snapshot-base/`（生产四文件只读副本） | c6b32502… | 0bf0da72… | `/`（不传 r19） |
| cand | `W/snapshot/`（base + 补丁） | 6ae1c525… | abc0d7c3… | `/`（无 query；默认应四部件全开） |
| none | `W/snapshot/`（同上） | 6ae1c525… | abc0d7c3… | `/?r19=none` |

- 每个 run：独立 Chrome 临时 profile/缓存 + 私有 `server.mjs --port 0` + 进程内回环 gzip 静态代理（R21 `transport.mjs` 同款；只改 content-encoding/写粒度，静态文件字节与快照一致并记录 sha；`/api/*` 原样转发）。代理仅作本机传输适配（原始大单写回环实测 ~100KB/s–2s/次），不是被测对象；所有时间证据只取页内 rAF/渲染累计与 30s 稳态窗口，不取传输耗时。
- 锚点/性能脚本均从 R21 复制后仅做「快照目录/tag 可参数化」的改动（见 `scripts/`），测量代码与 flags 不变。

## 2. 门槛（逐项 PASS/FAIL；全部 PASS 才建议升默认）

### A. 完整性 / 可复现（C 组）
- **C1 补丁可复现**：`patch -p1 --dry-run` 与实打均 0 fuzz、无 offset；产物字节 == R19 `results/app.{js,css}.r19c`；sha 等于上表；`index.html`、`ui-fonts.js` 未变。**必须 PASS**。
- **C2 开关语义**：cand 默认 URL：`window.__R19__ = {rt:true,idle:true,btntop:true,btnbot:true,btn:true}`，`<html>` 含 `r19-rt r19-idle r19-btntop r19-btnbot` 四类；`?r19=none`：`__R19__` 四布尔全 false、html 无任何 `r19-*` 类（`r19-btntop/btnbot/rt/idle`）；抽查 `?r19=rt` 仅 rt 为 true。由 `scripts/switchcheck.mjs` 在同一私有 server 上三页验证。**必须 PASS**。
- **C3 行为 smoke（27 项）**：对 base 与 cand 各跑一次 R21 同款 `r20-smoke.mjs`（仅改成读对应快照）。**cand 通过集合 ⊇ base 通过集合**，且 `exceptions=0`、`consoleErrors=0`、非取消类网络失败=0。Chrome 预取主动取消（`canceled=true`）不作产品失败、原样报告。若 base 自身在哪一项 FAIL，cand 也须给出同样 FAIL 才算无回归。**必须 PASS**。
- **C4 run29 行为清单（49 项）**：对 cand 跑 R21 同款 `run29_mac.mjs`（读 cand 快照；headless、`--disable-gpu` 同 R14/R21）。FAIL 集合 ⊆ R21 既有 3 项（`hud-extra.json loaded: raw team 1-4=1 / 5-8=2, gameSpeed 2, turbo true, 8 players`；`stats tab4 technology: ... research % is — for all (unresolved)`；`t90: playing across the A->B world boundary switches to track B by world time`）且无新增；`consoleErrors=0`。若出现其它 FAIL，则对 base 同跑一次：若 base 同样 FAIL 且证据同等 → 记为既有/环境项不归因候选；否则 C4 FAIL。**必须 PASS**。
- **C5 资源 / 404**：补丁新增引用的全部原版图（6 个字面量 + 11 个模板拼接 = 17 个 ref，另加既有 `RecordedGamePauseNormal.png` 复核）在磁盘存在（`results/resource-deps.json`）；cand 默认运行中新增资源全部 HTTP 200；整轮 HTTP ≥400 只允许既有 `/ui-afri/civ/incas.png` 404（base 也有）；除 Chrome 主动取消外网络失败 = 0。**必须 PASS**。

### B. 像素 / 质量（P 组，18 锚点主视图）
锚点 = 官方 `w5-r12-hud-regression/scripts/specs18.json` 18 个（hd-01..18，帧 1425,1463,1546,1666,1751,1901,2338,2375,6306,6323,6469,6502,6527,6567,6594,6618,6622,7413），`anchors.mjs` 默认主视图（不传 `--select`），手动相机、等字体 6/6 解码、等 assets。每个锚点记录全屏 PNG + `mapHash/miniHash/hudHash/frame/dataFrame/rows/selectedId/rowPicked`。捕获顺序：base → none → cand（同轮相邻）。
- **P1 `?r19=none` == base**：18/18 锚点状态哈希（mapHash/miniHash/hudHash）与 `frame/dataFrame/rows/selectedId/rowPicked` 全等；全屏逐像素差为 0；若出现非 0，则只允许落在 R21 同码重复已观测的天然抖动包络（改变像素 ≤1738、max|Δ|≤73、bbox 限于 x∈[274,306] × y∈[931,1061]），并须在报告中显著标注。**必须 PASS**。
- **P2 只动 HUD（cand vs base）**：18/18 `mapHash` 与 `miniHash` 全等；HUD 并集掩码（R19 `hud_score.py` 的 `HUD_ROIS`：topbar、top_resources(0,0,690,48)、top_age_time、top_buttons、topleft_idleicons、topleft_log、bottomleft_controls、bottomcenter_panel、bottom_bar、playerlist_right、minimap；面积加权）之外：`|Δ|>2` 的像素 = 0，且 `|Δ|∈{1,2}` 的像素 ≤ 2000（自然 AA/取整余量，逐帧报告）；`world_roi`(340,100,1530,940) 内 `|Δ|>2` = 0。**必须 PASS**。
- **P3 视觉正向（同环境对参考帧重算 HUD SSIM）**：复用 R19 `hud_score.py` 的 ROI 定义与官方 `verification/pixel-baseline/measure_ssim.py`（`--dev` 无关）对第 1–18 参考帧 `playback/reference/game/*.png` 计算 luma SSIM。要求：① 18 帧平均 `hud_union` luma_ssim 的 Δ(cand−base) ≥ **+0.0100**；② ≥ **17/18** 帧 `hud_union` Δ > 0；③ 18 帧平均 `full` luma_ssim Δ ≥ **+0.002**；④ 平均 `world_roi` Δ ≥ **−0.0005**（等同区域零回退）。**必须 PASS**。若参考帧/环境导致绝对分漂移，仅同环境 Δ 作判据并在报告标注。

### C. 性能（G 组；同环境成对交错，N=5 对 = 10 run，30s 稳态）
每 run：新 Chrome（`--headless=new` 断言，GPU 开 ANGLE Metal，1920×1080@1，无额外 flags 除基线外）、新 profile/缓存、私有 server+代理；ready → waitAssets → 等 UIFonts 6/6 解码 → `gotoFrame(1200)` → 1x 播放 **30,000ms** → 页内 rAF 探针（play() 到 pause() 间全部回调）→ 稳态窗口剔除前 5,000ms（≈25s）→ 内存采样 afterLoad/afterSeek/prePlay/play 10s/play 20s/afterPause/afterGc（`HeapProfiler.collectGarbage`+600ms）→ 关。
- **交错**：5 对；奇数对 base→cand，偶数对 cand→base。每 run 记录 `loadavg`（start/beforePlay/end）、host CPU%、fontWait、gotoFrame ms。**安静条件**：run start 的 1min loadavg ≤ 8.0；一对安静 = 两 run 均≤8.0。**≥4/5 对安静**，否则 G 组结论 = INCONCLUSIVE（不得判 PASS）。
- 主指标：① `rAF` 稳态 intervals 的 p50/p90（另报 p99/max、>50ms 数）；② `drawsPerSec` = 窗口内 draws / pageWindow；③ `trueDrawMsPerDraw` = `renderTotalMs` 窗口增量 / draws（bench 同定义）；④ RSS afterGc（Chrome 进程树 `ps` 合计）；辅：JS heap afterGc、minimap ms/draw、host CPU、RSS afterLoad/play10s/play20s/afterPause。
- 配对差 `d_i = cand_i − base_i`；报告每对数值、median/mean/min/max。判定（全部满足才 PASS）：
  - **G1 rAF 不退化**：median(d_p50) ≤ **+0.5 ms** 且 median(d_p90) ≤ **+1.0 ms**；cand 的 5 个 p90 中位数 ≤ **17.0 ms**。
  - **G2 帧/绘制吞吐不退化**：median(d_drawsPerSec) ≥ **−0.5 draws/s**；cand 中位 draws/s ≥ **59.0**。
  - **G3 绘制主路径不退化**：median(d_trueDrawMsPerDraw) ≤ **+0.15 ms** 且 candidate/base 的 median 比值 ≤ **1.10**。
  - **G4 内存不退化**：median(d_RSS_afterGc) ≤ **+50 MB**；cand 最大 afterGc ≤ base 中位 afterGc + **100 MB**；median(d_JSHeap_afterGc) ≤ **+5 MB**。
  - **G5 长帧/稳定性**：cand 全部 run 稳态 rAF `>50ms` 间隔合计 ≤ base 合计 + **2**；每个 cand run 稳态 p99 ≤ **25 ms**。
- 离群处理：不事后删点；如有 run 在 `loadavg>8` 或 `fontWait` 未 6/6 或 `draws` 明显异常，只做「去该对」的敏感性分析并并列报告；主判定仍用全 5 对。

## 3. 决策规则

1. **建议升默认**（Lead 执行合并，本任务不写生产）⇔ C1–C5 全 PASS、P1–P3 全 PASS、G 组安静条件满足且 G1–G5 全 PASS。
2. **仅 opt-in（保持生产 c6；r19c 只作隔离候选/手动开关）** ⇔ 正确性/像素/质量通过，但 G 组有任一 FAIL **或** G 组 INCONCLUSIVE（性能未决）。若 P3 只是未达正向阈值而 P1/P2 与 C 全过 → 也归「仅 opt-in」并写清差距。
3. **拒绝** ⇔ C1–C5 任一 FAIL、P1/P2 任一 FAIL，或（在 C 全过前提下）P3 出现系统性负向（≥6/18 帧 hud_union Δ<0 或平均 Δ<−0.005）。
4. 结论落 `results/gate-summary.json`（schema `aoe-w5-r22-hud-gate/1`）与 `results/gate-junit.xml`（JUnit 风格）；报告 `playback/engine-spec/W5-R22-HUD-GATE-2026-12-23.md` + `.sha256`。

## 4. 限制（事先声明）
- 单机（MacBookPro18,1 M1 Pro 10 核 32GiB，Chrome 159，60Hz vsync 封顶），headless；不外推 Windows/低端 GPU/120Hz/长时 >30s 内存泄漏。
- 性能只覆盖 1x 播放帧 1200→~1800（30s）稳态；不出现在 `?r19=` 非默认组合下的性能结论（`rt/idle/btntop/btnbot` 单开不测，none 不单测性能）。
- 锚点只取 18 主视图（不含选中态、全量 9487 帧遍历、非锚点帧）。
- 参考帧 SSIM 复用 R19 的 ROI/官方函数；不是新的人类标注质量评估。环境若世界漂移，P3 只作同环境相对判据并显著标注。
- 本机回环传输适配（gzip 静态代理、私有 server）已在 R21 记录；不改变被测字节/行为/测量代码。
