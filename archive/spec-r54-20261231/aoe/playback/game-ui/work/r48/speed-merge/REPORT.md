# R48 speed-merge：两项速度改进并入默认候选

状态：页面级门禁完成（2026-12-28 23:18）。结论：**建议并入正式默认**（等待 Lead 合入 public；本线未改 public）。

## 1. 做了什么

- R47 两个已验证改进合并为默认开启候选 `cand/app.js`：
  - `?speedmap` 语义改为：无参数默认开（四档引擎倍率 0.5/1/4/8）；`?speedmap=0` 回到旧的仅 1×；`?speedfit=1` 未显式给 `speedmap` 时仍走旧对比集 0.5/1/2/4/8（旧恢复开关保留）。
  - `?fastcatch` 语义改为：无参数默认开；`?fastcatch=0` 回旧高倍速显示路径。
  - 其余代码与 R47 `work/r47/highspeed-fix/cand/app.js` 逐行相同，仅改上述开关默认（`results/r47cand-vs-r48cand.diff`，21 行）；相对 public c377afee 的完整 diff 见 `results/public-vs-r48cand.diff`（69 个 +/- 行）。
  - `speedAllowed`、`btnSpeed`、`setSpeed` 未动：默认下 2/0.25/16/1.5/0 等非法倍率被拒。
  - 证据/依据：沿用 R46 引擎倍率表（0x1032bff5c / 按钮 +0x7c 槽位）与 R47 FASTCATCH 规则说明（只改显示调度，沿用 ST-06/20/25，不引入新参数）。本线未新造规则。

## 2. 门禁脚本与改动（相对 work/r44/gate-final/scripts）

- `r30_rules.mjs`、`r31_checks.mjs`、`r40_av_smoke.mjs`、`probe_r40_ctl.mjs`、`probe_hudfaces.mjs`、`probe_terlayer.mjs`、`capture_merge.mjs`：未改断言，原样运行。
- `probe_merge_flags.mjs`（改 2 处）：
  1. 旧断言「默认拒绝 2×」保留（新默认下 2× 仍拒），但默认接受集改为 [0.5,1,4,8] 并新增 `speedMapDefault` 探测：默认接受 0.5/1/4/8、拒绝 2/0.25/16/1.5/0/-8/abc/null。
  2. 新增 `?speedmap=0` 与 `?speedmap=0&fastcatch=0` 两个探测行，断言回到仅 1×（0.5/4/8 被拒）。
- `r39_smoke.mjs`（改 12 条 check，断言因新默认而调整）：默认的倍率按钮由「只允许 1×」改为「四档槽位 0.5/1/4/8 实生效」；1× 仍为默认画面；`?speedfit=1` 仍旧集；playFast 的实测倍率阈值从旧的「≈speed×」校正式改为「内容增量 ÷ 墙钟 ÷ 设定倍率 ∈ 0.75–1.25」（实测 1.021，原因是按钮时钟/实际推进统计方式，非行为变化）。
- `probe_lifecycle_r48.mjs` 为新写的小探针（基于 probe_lifecycle 思路）：4×→暂停→继续→8×→非法 1.5 拒收→8×中切 1×→暂停→播放中 seek 3000→再播放；以及 4× 走到末帧（9486）停住→重播。
- `probe_r48_switches.mjs`、`probe_r48_core.mjs`、`probe_r48_whichframe.mjs`、`probe_r48_perf.mjs`：本轮新写的开关/时间线/单帧/性能探针。
- 运行方式：`scripts/run_gates.sh`（持有 work/r48/.chrome-lock，跑 R44 复用门禁）；`scripts/run_r48_probes.sh`（**不**持有锁，探针脚本各自抢锁，曾因 wrapper 与探针双重抢同一锁死锁，已修）。

## 3. 结果

### 3.1 R44 复用门禁（cand = 新默认候选，public 作对照）

| 脚本 | 结果 | 日志 |
|---|---|---|
| r30_rules | 34/35 pass，1 NA（CAM-15 数值高度探针，源码文本检查），ok | `logs/r48-speed-merge-rules.log` |
| r39_smoke | 38/38 pass（首跑 37/38 因第 2 节的阈值校正，修正后全过） | `logs/r48-speed-merge-smoke.log` |
| probe_r40_ctl | 13/13 | `logs/r48-speed-merge-ctl.log` |
| r40_av_smoke | 27/27 | `logs/r48-speed-merge-av.log` |
| probe_merge_flags | 21/21（含新默认/关开关断言） | `logs/r48-speed-merge-flags.log` |
| probe_hudfaces | 9/9 | `logs/r48-speed-merge-hudfaces.log` |
| probe_terlayer | 4/4 | `logs/r48-speed-merge-terlayer.log` |
| r31_checks | 33/33 | `logs/r48-speed-merge-checks31.log` |
| capture_merge | ok：18 个场景各 2 条记录；cand 与 public 同帧 18/18 sha256 完全相同；cand 664 请求/664 响应/0 失败/0 异常/0 console/0 HTTP≥400；public 679/679 全 0 | `results/r48-speed-merge-capture.json` |

全部日志 0 exception、0 console error、0 失败请求（各 SUMMARY 行与 capture 记录核对）。

### 3.2 开关与新旧路径对照（`results/probe-r48-switches.json`，`logs/r48-speed-merge-switches.log`）

- 默认 URL：`oldsb=false`，不渲染 olds 速度浮层；按钮 slow/normal/fast/faster 的 API 读回 0.5/1/4/8，setSpeed(2) 拒收仍 1。
- `?oldsb=1`：`oldsb=true`，有旧速度浮层（8 行计分行，rect 1564,685,356,214），四档按钮仍 0.5/1/4/8。`?oldsb=1&speedmap=0&fastcatch=0`：旧浮层仍在，但 0.5/4/8 全部拒收（仅 1×），即两个开关独立。`?oldsb=0`：恢复新默认。
- 新旧路径对照（`results/probe-r48-core.json`）：默认 URL（无参数）与 `?speedmap=1&fastcatch=1` 在同倍率下采样一致：4× lag 全 0、req 4.8 vs 4.8/s、暂停 lag 0；8× lag 全 0、req 4.9 vs 5.1/s、暂停 lag 0。代码层面对比 `r47cand-vs-r48cand.diff` 只有两处开关默认行的差异，行为函数完全一致。
- `?fastcatch=0` 对照（8×）：lag max 238、pauseLag 472（旧路径错位现象复现），确认 FASTCATCH 默认开是生效的；`?speedmap=0&fastcatch=0` 1× 与 public 1× 行为/画面一致（除下述 oldoff 探针的暂态问题，见 §4）。

### 3.3 1× 与冻结帧逐字节一致

- 五场景 × 三帧（0/1200/5000）共 15 张冻结截图：public-default、r48-default、r48-oldoff、r48-oldswitch、r48-fcoff 同帧 sha256 全部相同（a7d827170a…/14dd070b07…/5076e5b14d…，字节 2651399/3106757/3403595）。`results/probe-r48-core.json` 的 freeze 数组；`shots/freeze-*`。
- 1× 生命周期 reached 对照（`results/probe-lifecycle.json`）：cand 默认与 public 都以真实 1× 播放到达 f1125，截图与 seek 同帧一致，两边截图 sha256 同为 53e8eea3…。
- 1× 默认 paused/reseek 截图与 public paused 同画面（r48-default 1× 对其自己 reseek identical，public 同样）。

### 3.4 高倍速显示/数据帧对齐（`results/probe-r48-core.json`, `results/probe-r48-whichframe.json`）

- 默认 URL：0.5× / 1× / 4× / 8× 播放中每 180ms 采样 frame−dataFrame 全部为 0；暂停瞬间之差 0、暂停后 250ms 0。`?fastcatch=0` 8× 对照 lag max 238、暂停 472。
- 播放中截图与「该帧的静止重绘」对比（R47 方法，`results/probe-r48-whichframe.json`）：默认 4×：pre 1160 / post 1220 / 暂停 1227，最接近的静止帧是 1181（SSIM 0.99924，差 0.085% 像素），次优 1182（0.99513）——画面是区间内的单一真实帧；默认 8×：pre 1161 / post 1265 / 暂停 1307，最接近静止帧 1206（SSIM 0.99903，差 0.095% 像素），次优 1205（0.99460）；GC 后空闲 155.5MB、停止后 139.2MB。
- 冻结帧静止图本身五场景全同（§3.3），说明渲染未受影响。
- 对照 `?fastcatch=0` 8× 的 whichframe：pre 1170 / post 1296 / 暂停 1309，最接近静止帧的 SSIM 仅 0.437（找不到匹配的单一真实帧），与默认的 0.999 形成对照。

### 3.5 生命周期（`results/probe-lifecycle.json`）

- 4× 播放（frame/dataFrame 1052/1052）→ 暂停 1062/1062 停住 → 继续 1091 → 8× 1138 在播 → 非法 1.5 拒收 speed 保持 8 → 8× 中切 1× 后 1234 仍 playing → 暂停 1236 → 播放中 seek 3000 立即 3000/3000 且 playing=false → 再播放 3026 playing。
- 末帧：4× 到 9486（末帧）停住，playing=false，结束提示已绘；重播后回到 40 且在播（speed 4），再暂停停住。
- 全生命周期 0 console error / 0 exception / 0 http 错误 / 0 网络失败。

### 3.6 内存与性能

- 播放中资源请求（/api/frame）频率：默认 4× 4.8/s、8× 4.9/s，与旧开关路径一致；`?fastcatch=0` 8× 为 66.4/s（旧路径每帧狂发被丢弃）。1× 20.9/s 与 public 相同；0.5× 11/s。
- 内存：播放采样 `heapPeak`（未 GC 的 usedJSHeapSize）默认 4× 580.6MB、8× 577.4MB、0.5× 587.4MB、1× 559.9MB，public 1× 583.6MB，同量级；空闲 GC 后约 155MB、暂停 GC 后 139MB（R47 数据，本轮 whichframe 同量级）。
- perf 长窗（约 6 秒窗口，无截屏；`results/probe-r48-perf.json`，日志 `logs/r48-speed-merge-perf.log`）：
  - 默认 4×：实测 3.821×；18 采样 frame−dataFrame 全 0；暂停瞬间 0；req 4.7/s，p50 2.3ms；heapPeak 769.5MB。
  - 默认 8×：实测 7.640×；18 采样全 0；暂停瞬间 0；req 4.4/s，p50 18.9ms；heapPeak 774.0MB。
  - 对照 `?fastcatch=0` 8×：7.874×；lag max 939、暂停瞬间 995；req 38.5/s，p50 4.9ms；heapPeak 567.8MB。
  - 对照 public `?speedfit=1` 8×：7.870×；lag max 892、暂停瞬间 950；req 40.6/s，p50 5.0ms；heapPeak 866.3MB。
  - 结论：默认候选在高倍速下请求频率约为旧路径十分之一，画面/数据无滞后；heapPeak 与 public 高倍速同量级（低于 public 的 866.3MB）。

## 4. 注意事项 / 发现的边界

- **oldoff 组合（?speedmap=0&fastcatch=0，两个开关都关的旧对比路径）1× 偶发 paused 与 reseek 截图不同**：首跑与复测 b（共 2/3 次 oldoff 运行）出现，SSIM 0.42、diffPixels 1742219，同时 `renders` 停在 46（正常为 47），`frame=dataFrame=1057`、`playing=false` 状态本身正确——暂停后的最终一次重绘似乎没有落地，画面停留在前一状态；复测 a 逐字节一致（SSIM 1）（SSIM 1）。同一探针对 public 1× 运行 2 次、对新默认 1× 运行 1 次均逐字节一致；`?oldsb=1`、`?speedmap=1&fastcatch=1` 也一致。即：该偶发现象只见于被舍弃的旧路径，新默认 1× 未被触发，但样本量小不能断言默认路径绝对不会出现（可能属 public 1× 既有暂停竞态）。证据：`shots/probe-r48-oldoff-recheck-{a,b}-1x-paused/…`、`results/probe-r48-core.json`、`logs/r48-speed-merge-oldoff.log`。
- `?speedfit=1` 旧对比集（0.5/1/2/4/8）仍可用（probe_merge_flags 通过）。
- 未测边界：4×/8× 长时间（数分钟/整场 9486 帧全程）稳定性未在默认下重跑；R47 高倍速下 `api.play()` 从结束弹窗重播的既有 public 行为不变；真实原版游戏在高倍速是否跳帧仍无规范依据（R47 已注明），本轮只验证播放器内部一致。
- 运行环境：macOS headless Chrome，串行锁 work/r48/.chrome-lock；本轮测试期间与 r48-e1b-align 等线共享锁，排队等待不计入结果。

## 5. 建议

建议把 `cand/app.js` 的开关默认改动（`results/r47cand-vs-r48cand.diff`）作为正式默认并入 public，保留 `?speedmap=0` / `?fastcatch=0` / `?speedfit=1` / `?oldsb=1` 回退。暂无阻断项。

## 6. 收尾清理

已删除本线无头 Chrome 临时 profile、smoke 快照与 whichframe 中间静止帧，详见 `CLEANUP-LOG.md`；`work/r48/.chrome-lock` 已释放，无本线遗留进程；public 两个文件 sha256 与开始时一致（app.js c377afee…、index.html 68584084…），cand/app.js 0710984e…。

注：`results/probe-r48-whichframe.json` 为第二次运行所写（8× 默认 + 8× 关开关两行）；4× 行数据来自第一次运行，随后被覆盖，其证据保留在 `shots/wf48-r48def-4x-mid.png` 与 `shots/wf48-r48def-4x-static-f1181.png`（复算 SSIM 0.999243、diffPixels 1769 / 0.0853%）以及原日志输出（pre 1160 / post 1220 / paused 1227、runnerUp 1182 SSIM 0.995133）。
