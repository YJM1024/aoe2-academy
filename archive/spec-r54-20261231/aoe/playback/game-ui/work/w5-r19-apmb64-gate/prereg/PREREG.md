# W5-R19 APMB64 GATE — 预注册（冻结于任何 gate 运行之前）

- 时间：2026-12-22 21:50–21:55 Asia/Shanghai（写入时尚未启动任何 gate 采集/基准进程）
- 执行者：w5-r19-apmb64-gate（独立于 W1 与 W5-R18/R19 性能 agent）
- 树：tree-6ea798a7a5b603dd；父任务：world-static R19 AP 解码预算 48→64
- 本文件是门槛与统计口径的**预注册**。写入后只允许追加「运行日志/偏离说明」，不允许修改阈值/成功判据再回填结论。

## 1. 决策问题

把 AP 解码预算默认值从 48 MiB 提到 64 MiB（`AP_LIMITS_DEFAULT.budgetMB`）：
1) 是否让**内存**（峰值像素解码内存、整棵 Chrome 进程树 RSS）显著增加；
2) 是否让**卡顿/吞吐**变差（30s 稳态 fps/p50/p90、trueDraw 毫秒、draws/s）；
3) 是否让**页面加载/首次出图/seek 到帧**变慢；
4) W1 报告的 world/full SSIM 改善（+0.005481/+0.002970）是否能在独立 GPU 捕获中复现；
5) 回归/冒烟/错误是否干净。
结论只能是：**可升默认 / 仅 opt-in / 拒绝**，并给数字与不确定度。

## 2. 臂（arms）与不变量

- 静态快照 `snapshot/`：从**当前 production** `playback/game-ui/public/` 复制的只读副本（index.html / app.css / ui-fonts.js / app.js）。门运行期间只读，不写 production。
- 基准臂 **base**：`variants/app-baseline.js` = production `public/app.js`（sha256 `c6b32502…`），URL 无 `?apmb`。
- 候选臂 **cand**：`variants/app-apmb64.js` = W1 的 `variants/app-apmb64.js`（sha256 `1a142398…`），与 base 的 diff 仅 `public/app.js:291` 的 `budgetMB: 48→64`；URL 无 `?apmb`（候选默认即 64）。
- 每次运行用独立的下游快照代理 + 独立 upstream `server.mjs --port 0` + 全新 Chrome profile，只读访问数据；`/app.js` 由 `--app` 选择，`/`,`/index.html`,`/app.css`,`/ui-fonts.js` 来自 `snapshot/`，其余转发 upstream。
- 运行前校验：app 文件 sha256 与上表一致；运行记录 `inputs.appSha256`；页面内 `getState().ap.budgetMB/limitsDefault` 必须分别为 48/64（若不符 = 运行作废）。
- 禁止：有头窗口、桌面操作、任何对 production 文件的写。全程 `--headless=new`（**不加** `--disable-gpu`）。

## 3. 环境与口径

- macOS，Apple M1 Pro，Chrome 159.0.8154.108；`--headless=new` + GPU on；除 `--headless=new` 外 Chrome flags 与 W5-R18/R19 `bench-gpu.mjs` 的 base 列表一致（`--hide-scrollbars --mute-audio --no-first-run … --window-size=1920,1080 --window-position=0,0 --force-device-scale-factor=1 --remote-debugging-port=0 --user-data-dir=<fresh> --disk-cache-dir=<fresh>`）；视口 1920×1080，DPR 1。
- GPU 证据：`SystemInfo.getInfo`（devices/featureStatus）与页面 WebGL `WEBGL_debug_renderer_info`（应含 `ANGLE Metal Renderer: Apple M1 Pro`）；若得不到硬件 GPU 或 renderer 非 Metal → 记「口径不符」，不作为 GPU 门结论。
- 30s 稳态测试（同 W5-R18/R19）：load → ready → sleep700 → waitAssets(20000) → sleep250（afterLoad）→ `seekFrame(1200); sleep120; apReset(); sleep300; cameraReset(); sleep300; waitAssets(20000); sleep350`（afterSeek，记录 gotoFrameMs）→ 截图前状态 → rAF probe → `startInterpTrace(2959,20000)` → `play()` → 30 000 ms → 立即 `pause()` 并读 `renders/renderTotalMs/renderMsTotal/minimapMs` → sleep500（afterPause）→ `HeapProfiler.collectGarbage` + 600ms（afterGc）。每 10s 取一次内存检查点。
- 指标定义：
  - **steady fps** = 窗口内 t ≥ playStart+5000ms 的 rAF 回调数 / 首末稳态回调时间差（W5 `observedFpsSteady`）。
  - **rAF 间隔 p50/p90** = 稳态 rAF 间隔的 percentile（线性取整法同 W5 harness）。
  - **trueDraw ms/draw** = (pause 时 `renderTotalMs` − before 的 `renderTotalMs`) / (pause 时 `renders` − before 的 `renders`)；即整次绘制（含 minimap）的页面内计时，pause 回绘不计。
  - **draws/s** = 窗口内 draws / pageWindow 秒。
  - **峰值像素解码内存**：app 自报 `ap.peakPixelsMB`（= `ST.apPeakPixels/104857.6`），以及 `peakCommittedMB`、`peakTotalMB`(含 scratch)、`peakLiveCount`、`loadedImgs`、`scheduler.selectedEffectiveBytesMB/selectedPages/skippedPages/selectedImages`。**主指标 = afterSeek checkpoint 的 `ap.peakPixelsMB`**。
  - **整树 RSS**：`ps -axo pid=,ppid=,rss=,%cpu=,args=` 取 Chrome 根进程的全部后代 + 任何命令行带本 run 唯一 profile 目录的进程（防 re-parent），按类型汇总；checkpoint 同上（afterLoad/afterSeek/play_10s/20s/30s/afterPause/afterGc），并另以 500ms 轮询记录**全程峰值**与**播放窗口峰值**（轮询为两臂同加，开销计入两臂）。
  - **页面加载**：`navStart→ready 首次观测`（100ms 轮询，readyObservedMs）、app 自报 `loadMs`、`performance.getEntriesByType('paint'/'navigation')`（first-paint/first-contentful-paint、domContentLoaded/loadEventEnd）。
  - **首次出图/seek**：`gotoFrameMs`（从 seekFrame 调用到 waitAssets 完成+350ms，同 W5）；另记 afterSeek 时 `renders` 与 `lastRenderTotalMs`。
  - **18 锚点 SSIM**（独立复现）：自写 `anchors.mjs` 用同一隔离快照服务 + headless=new **GPU on**，逐锚点 `seekFrame(frame) → waitAssets(20000) → setManualCamera(u,v,s) → sleep1300 → waitAssets(20000) → sleep400 → Page.captureScreenshot(1920×1080 PNG)`；锚点 frame/相机参数取 W1 `scripts/specs18.json`（复制入本 gate，sha256 记录）。评分用官方 `verification/pixel-baseline/measure_ssim.py`（`load_rgb_1920x1080`、`rgb_to_luma`、`mean_ssim_luma`），world ROI x0,y0,x1,y1=340,100,1530,940（同 W1 ab.py），同时报 full-frame。参考图 `playback/reference/<camera reference path>`（camera/reference-cameras.json 前 18 项）。每臂捕获 2 次（顺序 base-a, cand-a, cand-b, base-b）以估计捕获噪声。
  - **smoke/errors**：自写 `smoke.mjs`（每臂 1 次）：load → ready → waitAssets → seek 0/1200/1666/7413（每跳 waitAssets）→ setManualCamera → play 1500ms → pause；断言：ready、`state.errors` 空、`play` 后 frame 前进、pause 后 playing=false、page 无 Runtime.exceptionThrown / console.error、截图 1920×1080 且 `#map` canvas 非纯色；记录 AP budget 值与 `admissionViolations`。
- **安静窗口规则（预注册）**：每 run 开始前记录 `os.loadavg()[0]`（load1_start）、1s hostCPU 采样（/proc 无，用 `os.cpus()` 差分，同 W5 `hostCpuPercent`），play 窗口起止再记；`GPU renderer` 每 run 记录。**load1_start > 10 → 该 run 标记 exploratory**；另若 play 窗口 hostCPU ≥ 90% 或 loadavgBeforePlay ≥ 10 也标 exploratory。所有 12 个 bench run 的 load1_start ≤ 10 才可称「金标窗口」；否则结论明确写「exploratory，非严格金标」。不为等窗口无限等待：先写完脚本，若首轮前 load1>10，最多分段合计等 4 分钟（每 30s 看一次），仍 >10 就带 exploratory 标记开跑。同机器别的性能 agent 的负载不作干预。
- **统计**：bench 每臂 N=6，交错配对：round r=1..6 顺序 `AB, BA, AB, BA, AB, BA`（第 1 个先 base 后 cand，第 2 个先 cand 后 base，交替）。每 round 的配对差 Δ = cand − base。报每臂中位数[最小,最大]、每对 Δ 的中位数与 bootstrap 百分比 CI（10 000 次重采样，seed 20261222，90% CI）以及 Δ 为正的 round 数。SSIM：每臂 2 次捕获，取 2 次均值/极差；Δ 为臂均值之差。

## 4. 预注册判据（成功/失败门槛）

所有阈值在跑之前冻结。缺失数据/超时/口径不符（GPU 非 Metal、budget 值不符、run fatal）→ 该 run 作废并记为失败证据，不静默剔除。

### G1 正确性/回归（硬门槛）
- smoke 两臂均 pass；12 bench + 4 anchors + 2 smoke 运行中零 `Runtime.exceptionThrown`、零 `console.error`、任何 `state.errors` 非空即失败。
- 所有 run：`admissionViolations == 0`；`peakPixelsMB ≤ budgetMB + 1.5`；`failedImgs` 不多于 base；`frameCount` 两臂一致。
- 任何硬门槛违反 → **拒绝**（或若仅 smoke/错误在 cand 出现）。

### G2 独立 SSIM 复现（受益门槛）
用本 gate 的 GPU 独立捕获（2 次均值）计算：
- world 均值 Δw = cand_world − base_world ≥ **+0.0020**
- 最差锚点 Δw_min ≥ **−0.0025**
- full 均值 Δf = cand_full − base_full ≥ **+0.0010**
三条全过 = 受益成立。未过 → **拒绝升默认**（无论 W1 报告数值；W1 的 +0.005481/+0.002970 只作背景引用，不算独立复现）。
（背景参考，不作门槛：W1 自报 world 7/18 正、min −0.001033、max +0.020109；本 gate 另报正/负帧数与 03–08 是否同向。）

### G3 内存门槛
- 硬失败（→ 不升默认）：配对中位 ΔRSS > **+80 MB** 或 > **+6%**（afterSeek / afterPause / play 峰值 三处任一）；或 Δ(`ap.peakTotalMB` afterSeek) > +24 MB；或峰值像素解码内存 > budget+1.5 MB。
- 显著成本带（→ 仅 opt-in，除非同时 perf 硬失败则拒绝）：中位 ΔRSS ∈ (40, 80] MB（≤ +6%）；或 ΔpeakTotalMB ∈ (16, 24] MB。
- 可升默认需：中位 ΔRSS ≤ +40 MB、ΔpeakTotalMB ≤ +16 MB（design cost 本身是 +16 MiB budget；允许 +16MB 视为设计内成本；peakPixelsMB 预期≈63–64 属预期）。
- 不要求 ΔRSS 为负：预注册明确**峰值像素解码内存从 ~47.6→~63.6 MB 是候选的设计成本**；门槛关注它是否越界/是否传导为意外的整树 RSS 或 JS heap 暴涨（额外 JS heap 中位 Δ > +24 MB → 仅 opt-in）。

### G4 性能门槛（配对差 Δ = cand − base，6 对）
- 硬失败（→ 不升默认；若 G2/G3 过则仅 opt-in 或拒绝见下）：
  - 中位 ΔsteadyFps < **−3.0 fps**
  - 中位 ΔtrueDrawMs < **+4.0 ms**
  - 中位 ΔdrawsPerSec < **−3.0**
  - 中位 ΔgotoFrameMs > **+1000 ms** 或 ratio > 1.40
  - 中位 ΔloadMs > **+500 ms** 或 ratio > 1.25
- 显著成本带（→ 仅 opt-in）：中位 Δfps ∈ [−3.0, −1.0)；ΔtrueDraw ∈ (1.5, 4.0] ms；ΔgotoFrame ∈ (400, 1000] ms；ΔloadMs ∈ (150, 500] ms 或 ratio ∈ (1.08,1.25]；ΔrAF p90 > +5.0 ms。
- 可升默认需：中位 Δfps ≥ −1.0 fps；ΔtrueDraw ≤ +1.5 ms；ΔdrawsPerSec > −1.5；ΔgotoFrame ≤ +400 ms 且 ratio ≤ 1.08；ΔloadMs ≤ +150 ms 且 ratio ≤ 1.08；ΔrAF p90 ≤ +5.0 ms。

### 判定树（按序）
1. 任一硬正确性失败 → **拒绝**。
2. G2 未过 → **拒绝升默认**（可保留现成 `?apmb=64` opt-in）。
3. G3 硬失败或 G4 硬失败 → 若另一项也硬失败 → **拒绝**；否则 **仅 opt-in**。
4. G3 或 G4 落入显著成本带 → **仅 opt-in**。
5. 1–4 全过 → **可升默认**（若存在 load1>10 的 exploratory run，写「可升默认（exploratory）；金标窗口复核前不宣称严格通过」；若某指标点估计过线但 90% CI 跨越硬门槛，则改判「仅 opt-in（不确定）」）。
6. 附加：若 12 run 全为金标窗口（全部 load1_start≤10 且 play 窗口 hostCPU<90%）才可写「严格金标通过」。

## 5. 预注册的已知局限
- 机器多 agent 并行，load 很高；交错配对 + bootstrap CI 只能缓解漂移，不能消除；exploratory 结果不得宣传为严格金标。
- 独立 SSIM 捕获用 GPU on（W1 用 `--disable-gpu`），绝对 SSIM 可能与 W1 有小数级差异；同 gate 两臂同口径比较有效，W1 数值仅背景。
- 只测 30s 播放窗口（frame 1200 起）+ 18 锚点静态；不覆盖长播、所有帧、真实用户交互、长时间内存泄漏（afterGc 只做一次）。
- 每 run 全新 profile/cache；不测 SW 缓存/二次访问。

## 6. 运行日志 / 偏离说明（事后追加，不改上文）
（运行开始后在此追加；见本文件末尾的 ADDENDUM。）

### ADDENDUM A — 2026-12-22 23:20–23:55 环境事件与 gate 代理偏离（在 bench/锚点正式运行前）
- 事件：21:52 smoke 正常（boot 2.6s）后，约 22:05 起本机 loopback TCP 吞吐塌缩：自测 node net 双向 1MB 需 4.7–8.0s（≈128–218 KB/s），再 1MB 20s 超时；curl 直连 fresh upstream 的 /data/hud-players.json 60s 仅收 12MB 后超时；而磁盘读正常（cat 47ms、fs.readFile 70ms），ping RTT 0.2ms，无 TCP 重传。同机 w5-r19-fps 同期 anchor 也 50–92s/锚点、boot 3m15s。物理内存 31G/32G used、compressor 8.5–9.7GB、load1 5–10。
- 为了让 gate 能运行，修改 gate 自己的只读快照代理 scripts/common.mjs（**仅测试 harness**；不改 production 文件、不改 app 版本、两臂完全相同；PREREG.md/logs/frozen-hashes.txt 的脚本哈希因此失效，以本 addendum 为准）：
  1) /data/*.json 由 gate proxy 直读 `playback/game-ui/data`（只读；sha256 清单 logs/data-sha256.txt，2816 files）并 gzip 给客户端（Chrome 自动 Accept-Encoding gzip）。原先 upstream→proxy 的 loopback 拷贝正是瓶颈。原 upstream server.mjs 仍启动、其余路径（/ui,/uifonts,/sprites,/renderpack,/audio-web,/api 等）仍经它转发。
  2) /app.js,/app.css,/ui-fonts.js,index.html override 若 >16KB 也 gzip（修过一次遗漏 writeHead 的 harness bug 后正常）。
- 影响：boot 从「无法完成（>2min 超时）」变为 ~42–43s（smoke-cand-gz3: appLoadMs 42366 / ready 43237ms）。数据字节/内容不变；两臂同协议。**页面加载/loadMs/gotoFrameMs 等与网络/IO 相关的计时不是生产口径**，仅同环境两臂对比；首轮前 load1 多数 >10 → 按预注册全部标 exploratory。
- 诊断证据：tmp/diag2.log（boot 卡在模块脚本；缺失 writeHead 修复后 ready）；logs/smoke-cand-gz3.log；/tmp/tcptest2.cjs。

### ADDENDUM B — 2026-12-23 00:20–00:40 全静态直读镜像；bench#1 作废；bench2 重启
- 00:20–00:39 复测 loopback 仍 ~140 KB/s（1MB echo 7.3–7.6s）。
- **bench#1（labels bench-r1..r6，00:00–00:26）作废**，不作为 G3/G4 证据；results 移入 `results/bench1-loopback-incomplete/`，日志 `logs/run-bench-1.log`。原因：AP 页图（/renderpack、/assetpack-lite 等）仍走 upstream loopback → 多数 run 的 afterSeek 时 AP 处于 inflight 未完成：cand r1–r5 afterSeek loadedImgs 0–7 / inflight 30–37（r2–r5 loadedImgs=0，30s play 全程仍 0），而 base r2/r3/r5 loadedImgs 73–81；base r1/r4/r6 也只 1–8。cand r6 是唯一正常完成（loadedImgs 102, peakPixels 63.5, peakTotal 63.9）。即「谁在窗口内把图片下载完」是随机/带宽竞争，不是候选性能。该组留下的事实：cand 完整加载时 peakPixels 63.5 / loadedImgs 102；该组所有 run fps 60、trueDraw 1.19–1.40ms（未做图时工作量小，不可用于性能结论）。
- ADDENDUM B（同一 incident）：gate 代理对 upstream server.mjs 的全部静态 GET 路由改为**只读直读磁盘**（同目录同字节）：/data/（GUI/data，含 assetpack/terrain/end）、/assetpack/、/assetpack-lite/、/renderpack/、/stats-assets/、/end-assets/、/ui/、/ui-afri/、/sprites/、/ref/、/assets/、/uifonts/；MIME 同 server.mjs；JSON/JS/CSS/SVG/TXT >8KB 且客户端支持 gzip 时 gzip。仅 /api/*（计算 JSON：/api/frame、/api/visibility 等）与 /audio-web/* 仍转发 upstream；其中 JSON 响应（含 /api/frame）缓冲后 gzip。两臂完全相同；不改 production/app。
- ADDENDUM B 后 `smoke-cand-mirror` pass 14/14：readyObservedMs 25624；seek 0/1200/1666/7413 ms = 20570(waitOk false)/9644/6679/18096；frame1200 后 loadedImgs 120、peakPixels 63.5；final peakPixels 63.8 / loaded 366 / peakTotalMB 64.6。boot ~25s 仍受 /api 与 loopback 影响（非生产口径）。
- 正式系列 **bench2**（labels bench2-r1..r6，00:39:33 起）使用 ADDENDUM B 代理，按预注册顺序；有效 run 需 afterSeek loadedImgs 与 base 同量级（否则记 invalid）。

### ADDENDUM C — 2026-12-23 00:45–02:45 结果与判定（冻结后追加，不改阈值）
- 锚点捕获：cand-a 01:12–01:24、cand-b 01:26–01:37、base-b 01:40–01:52（base-a 早先用旧慢代理）；4 次捕获均 18/18、consoleErrors []、armCheck ok、无 fatal。`shots/anchors-*/`。
- SSIM（官方 measure_ssim，ROI 340,100–1530,940；3 种交叉评分到 1e-6 一致）：base world 0.599647→cand 0.605146（Δw **+0.005499**）；full 0.592797→0.595776（Δf +0.002978/+0.002979）；wmin −0.001043（hd-10）；wmax +0.020105（hd-03）；world 7 正/9 负/2 零；full 14 正；hd-03..08 全正 +0.0147…+0.0201。**G2 三条全过**。截图非逐像素一致（base-a vs base-b 11/18 相同；cand-a vs cand-b 13/18 相同），SSIM 到 1e-6 不受影响。
- bench2（00:39:33 起，labels bench2-r1..r6）：12 run 全部有效（afterSeek loadedImgs base 81 / cand 102 恒定；peakPixels 46.6/63.5；peakTotal 46.9/63.9；admissionViolations 0；failedImgs 0；consoleErrors []；fatal 0）。逐 run 与配对统计见 `results/bench2-analysis.json` 与本报告。
- 关键：steadyFps 60→60（Δ0，CI [−0.02,+0.02]）；p50/p90 16.7 两臂；trueDraw 1.423→1.4105 ms（Δ −0.005 [−0.238,+0.1145]）；draws/s 59.915→59.94；gotoFrameMs 25096.5→26063.5（+1217，[−632.5,+1989]，5/6）；loadMs 24975.5→25338（+299，[−94,+633]，4/6）；readyObserved 26039.5→26244.5（+338.5，[+49,+407]）；ΔpeakTotal +17.0 ∈(16,24]；afterSeek ΔRSS +44.3 [−4.2,+55.3] ∈(40,80]；afterPause +16.35；playPeak +15.9；afterGc +11.85；heap 不变。12 run load1 3.79–5.90、hostCPU 21.7–35.8 → 机械上全部非 exploratory，但因网络 workaround 与下方 caveat **不称严格金标**。
- **判定**：G1 ✅ G2 ✅；G3 无硬失败但触发显著成本带（ΔpeakTotal +17.0、afterSeek ΔRSS +44.3）；G4 gotoFrame 点估计 +1217 > +1000 硬线（CI 跨零）、loadMs +299 落 (150,500] 成本带 → 按判定树第 4/5 条：**仅 opt-in（不确定）；不升默认；维持 production 48 默认 + 现成 `?apmb=64` opt-in**。
- **CAVEAT（重要）**：bench2 全部 12 run pause 时 frameStats 显示 `apDrawables 0 / entitiesWithSample 100 / entitiesWithAssetpack 0 / apUsableCalls 0`、trueDraw ~1.4 ms、renderer ~0.34 核，而 R19 baseline 为 `apDrawables 194 / entitiesWithAssetpack 194 / trueDraw 23.6 ms` → 本 gate 的 fps/trueDraw 是 **sample 回退绘制路径**上的同口径配对对比，不能替代 R18/R19 AP 路径的 GPU 性能结论，也不能确认或否定 W1 的 lastRenderMs 15.5→17、renderTotalAvg 45.4→52.3；内存/AP-state 指标不受影响（与 W1 方向一致：46.6→63.5、81→102）。原因未完全定位（`apEligible = !!(ST.apSummary && ST.apEligibleFrame === f)`；app.js offset 80992 / 155343 / 63767 / 233139）。
- 报告：`playback/engine-spec/W5-R19-APMB64-GATE-2026-12-22.md`；sha256 同名 `.sha256`。
- 清理：所有 gate Chrome / upstream / 代理进程已结束；无残留。
