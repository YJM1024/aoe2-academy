# R51-audio-rt：新默认 2ec6dd0a 上音频运行期无头探针复跑报告

## 1. 结论

在新默认（public/app.js `2ec6dd0a…`，426,255 B，R50 血条受伤窗口重建默认开）上，以与 R49 完全相同的探针口径重跑音频运行期无头探针，**18/18 项检查通过（ok=true）**，与 R49 基线（app.js `0710984e…`）18 项逐项同名全 PASS；无新增、无缺失项。账本 B6 的字面门槛「真实 AudioContext 输出非静音且可被探针捕获（时间推进）」在新默认上仍然成立，建议维持 **PASS / 1.0 / 3.0**（由账本线裁决）。边界不变：证据是 headless Chrome `--disable-audio-output` 空接收端的经增益节点 tap 捕获的电子信号，不是声卡可闻输出，不是有头运行，更不是听感签收（E3 仍 NOT_RUN）。

本轮只取证，**未改 public、未写账本与 PROJECT-STATUS.md、未碰 .git、未删除工作区文件**；清理了本次 Chrome profile 并释放了共享锁。

## 2. 环境与口径

- 宿主：macOS；桌面锁定（无头）。Chrome：`/Applications/Google Chrome.app/Contents/MacOS/Google Chrome`，headless=new，1920×1080 dpr1。Chrome 参数清单与 R49 基线**完全相同**（`compare.chromeArgsSameAsBaseline=true`，含 `--autoplay-policy=document-user-activation-required`、`--disable-audio-output`）。
- 页面来源（与 R49 的唯一口径差别）：本轮按任务要求使用 **public 只读副本** `work/r51/audio-rt/snapshot/`（460 文件 / 278 MB，由 `public/` 复制），起止哈希校验：开工前 02:17Z、运行后 02:33Z 两次 `hashes_before.mjs` 快照 10+1 文件与 `public/`、快照三方全等（`results/r51rt-hashes-before.json` / `-after.json`）；收尾整树比对（460 文件名/大小/内容哈希）与 `public/` 全等（`results/r51rt-snapshot-tree-integrity.json`，树哈希 `df078608…`）。快照由私有服务器 `scripts/server_snapshot.mjs` 提供（从当前生产 `server.mjs` sha256 `a235339d…`、20,465 B 拷贝，仅改 `HERE/ROOT/PUBLIC/DATA` 路径指向与一行 import 绝对路径；静态路由白名单与生产一致，含 R50 修复后的 `/hp-window-drops.json` 路由）。私有服务器由探针在持锁期间启动、结束即关；监听 `http://127.0.0.1:55439`（临时端口，非生产 54420；本轮未向生产端口发任何请求）。
- 快照/路由实测：`/app.js` 200 / 426,255 B / sha256 `2ec6dd0a…`，与快照磁盘、public 磁盘、实服返回三方逐字节相等（SERVED BYTES 检查 PASS，`report.servedApp`）；`/hp-window-drops.json` 200 / 1,739,994 B / sha256 `518f32e5…` 与快照相等（`report.hpDropsRoute=200`）；`/` 200 / 21,839 B；`/audio/music/0x31d0f452.flac` 200。
- 探针脚本：`scripts/rt_probe_v4.mjs`，自 `work/r49/audio-rt/scripts/rt_probe_v4.mjs` 拷贝；18 项检查名、阈值、测量时刻与判定逻辑**零改动**；仅改：输出名 `r51rt-runtime`、profileTag `runtime-r51`、启动源（先起私有快照服务器并把 LIVE 指向它）、报告元字段（round/baseline/probeScript/snapshotHashes/snapshotEqualsPublic/snapshotExtra/serverMjs/liveOrigin/hpDropsRoute/memGateDecision）。库 `scripts/r51lib.mjs` 由 `r44rt_lib.mjs` 改编：锁 `work/r51/.chrome-lock`、重试 4 s、等待上限 60 分钟、R51 内存门、`openSnapshotServer()`；CDP 驱动同 R44/R49。
- 串行锁：`work/r51/.chrome-lock`（mkdir 互斥，owner.txt 写 owner/pid/acquired_at；仅 owner pid 可释放）。attempt 1–221 均 busy（依次由 r51-visual、r51-perf、r51-gates 持有；02:24 Lead 协调让行后，02:29:15 r51-gates c1 链释放、其 remainder 整链于 02:29:15 至 02:32:32 持锁，结束其本段后让出），**第 222 次 2026-12-28T18:32:34.287Z 取得，18:33:01.508Z 释放**，持锁 27.2 s；获取等待约 14 分 45 秒（未超 60 分钟）。起止时间亦记入 `results/r51rt-runtime.json` 的 `lockLog`（223 行）。释放后锁 owner 为 `r51-tour`（pid 51904，18:33:16Z 取得），非本线遗留。
- 内存门：R51 口径 free ≥ 1700 MB。Chrome 启动前 vm_stat free 2,560 MB、inactive 8,605 MB、available 11,200 MB、pressure=1 → 决策 `strict-free>=1700`（未启用 Lead 的 fallback）；WS 打开时 available 10,888 MB。内存记录见 `report.preflight.memGate` / `memBeforeChrome` / `memAtWsOpen`。
- 运行窗口：探针自报 elapsedMs 911,010（含等锁）；扣除等锁后实际运行约 26 s（拿锁 18:32:34.287Z → 写出 18:33:01Z，Chrome 启动到 18 项完成）；boot `default-load` 1,908 ms；Chrome pid 54376 已退出，无残留进程。

## 3. 命令与产物

```
cd playback/game-ui/work/r51/audio-rt
node scripts/hashes_before.mjs before                 # 02:17Z 运行前 public+快照 11 文件哈希快照
node scripts/rt_probe_v4.mjs --out r51rt-runtime      # 正式探针（抢锁→起私有快照服务器→内存门→Chrome→18 项→清理）
node scripts/hashes_before.mjs after                  # 02:33Z 运行后复哈希
node scripts/compare.mjs results/r51rt-runtime.json   # 与 R49 基线逐项对照 → results/r51rt-compare.json
```

| 产物 | 说明 / sha256 |
|---|---|
| `results/r51rt-runtime.json` | 正式结果，schema `r44-audio-rt-runtime/4`，ok=true，18/18 PASS，207,467 B，sha256 `36c5cbde8b143652…` |
| `results/r51rt-compare.json` | 与 R49 逐项对照，45,839 B，sha256 `49d83672eb2e62a9…` |
| `results/r51rt-provenance-check.json` | 快照一致性元数据复核（见下「元数据勘误」），sha256 `7a189f793dc86fa9…` |
| `results/r51rt-hashes-before.json` / `-after.json` | 运行前后 public + 快照哈希快照（11 文件均全等），sha256 `6ba0dbd89c9d2b78…` / `9d2de92db1c9dddb…` |
| `results/r51rt-snapshot-tree-integrity.json` | 收尾 public ↔ 快照整树比对（460 文件全等，树哈希 `df078608…`） |
| `logs/r51rt-runtime.log`、`logs/run-wrapper.log`、`logs/chrome-stderr-runtime-r51.log` | 运行日志、抢锁/包装输出、Chrome stderr |
| `scripts/rt_probe_v4.mjs`、`r51lib.mjs`、`compare.mjs`、`hashes_before.mjs`、`server_snapshot.mjs` | 探针、库、对照、哈希、私有快照服务器（sha 见 §7） |
| `snapshot/` | public 只读副本 460 文件 / 278 MB（保持原样，留作字节归属证据） |

**元数据勘误（不影响 18 项判定）**：`results/r51rt-runtime.json` 的元字段 `snapshotEqualsPublic` 读为 `false`，系 R51 新增的 `snapshotHashes` 含 11 个键（多一个 `hp-window-drops.json`）而 `report.hashes` 沿用 R44 的 10 键清单，逐键比较时多出的键无对应而返回假；实际 10 个共有键全部相等、第 11 个文件也已单独核等。已用 `results/r51rt-provenance-check.json`（11 文件 × public-before / public-after / snapshot 三方逐项等于）更正为 `correctedSnapshotEqualsPublic=true`，并同步修正 `scripts/rt_probe_v4.mjs` 的比较口径（只比共有键 + `snapshotExtra` 记录多出文件）供下轮使用；**本轮正式结果 JSON 未回写改动**，18 项检查及 `report.ok=true` 与此字段无关。

## 4. 实测结果与 R49 对照（新 2ec6dd0a / 旧 R49 0710984e）

**逐项检查**：18 项同名、状态全 PASS（18/18），`compare.checkDiff` 全 same，`checksMissingInNew=[]`；`compare.checkCount` 新 {18,18,0}、旧 {18,18,0}。

| 项 | R51 新默认 2ec6dd0a | R49 基线 0710984e | 对照 |
|---|---|---|---|
| 页面就绪 | ready，frameCount 9487 | 同 | 一致 |
| 实服 /app.js 字节 | 200，426,255 B，sha `2ec6dd0a…`，与快照/磁盘相等 | 200，424,551 B，`0710984e…` | 归属正确 |
| 无手势 AudioContext 时钟 | 1.7813→2.9867 s，推进 1.2053 s，running；音乐 playing=false、phase `ready-waiting-gesture`、unlocked=false、starts=0 | 1.7547→2.960 s，推进 1.2053 s | 同量级同推进（起点相位差为时间轴抖动）；无手势 autoplay 仍被阻止 |
| 点击 `#btn-prev` 后 map 配乐 | playing=true，running，starts=1，loopEnd 117.2519 s，buffer 118.1539 s，48 kHz 双声道，mixTotalDb −2 | 同字段 identical | 一致 |
| map 配乐 tap | 28 分块 28 有信号，RMS −29.02 dBFS、峰值 −14.12 dB，3.1253→5.4293 s，elapsedS 2.427 | 28/28，−29.02 dBFS、−14.12 dB，3.088→5.392 s，elapsedS 2.416 | 非静音，RMS/峰值同；仅 elapsed/firstAt 相位差 11–37 ms |
| 点击 `#btn-statview` | `?button_ui`→Play_Button_UI（0x60896e13，channel 8，0.2394 s，playing，context running）；tap 6 分块 3 有信号，RMS −37.94 dBFS、峰值 −21.60 dB（0.0832） | 同（逐字段 identical） | 一致 |
| 播放/暂停 | 帧 0→36（playing=true，speed=1，timeMs 1930），再点 playing=false | identical | 一致 |
| 音量阶梯 7 档 graph | graphTotalDb 与 `mixGains()` 预测逐点相等，|差|=0（−6.5097 / −11.7290 / −16.1993 / −27.1927 / −8.0206 / −14.0412 / −2.0000） | identical | 音量链规则不变 |
| 音量阶梯 RMS（方向旁证） | −26.16→−31.55→−38.87→−45.60→−55.23→−35.39→−42.83→−32.64 dBFS | −26.16→−31.55→−38.87→−45.60→−55.20→−35.39→−42.83→−32.64 | 7 点中 6 点完全相同，第 5 点 −55.23 vs −55.20（0.03 dB，配乐实时信号取样自然漂移）；方向单调一致 |
| 事件播放 | 6 帧（654/1119/1534/1930/6744/6879）：18 条派发全部 playing；24 次语音播放；24 个非静音 tap；四键 `?notification`/`?age_up`/`?tech_researched`/`?tribute` 全覆盖（missing=[]） | identical（eventRunsDetail/summary/coverage 全同） | 一致 |
| 默认路径网络 | 856 响应：候选 SFX WAV 0、`/audio-web/` 预览配乐 0、语音 9（8 个不同文件：button_select/button_ui/button_tab/button_gfx/notification/age_up/tech_researched/tribute.wav）、map FLAC 1（0x31d0f452.flac）、失败 0 | 854 响应：SFX 0、audio-web 0、语音 9、FLAC 1、失败 0 | 音频类计数与文件名完全一致；总响应 +2 为非音频资源（位图）时序波动 |
| 异常 | exceptions 0、consoleErrors 0、logErrors 0、httpErrors 0、network failures 0 | 全 0 | 一致 |

**差异项**（`compare.diffs`）：`clockPreGesture`（起点相位）、`music`（elapsedS/firstAt 相位）、`volumeAnalysis`（第 5 档 RMS 0.03 dB）、`networkSummary`（总响应 856 vs 854，+2 为非音频时序）；其余 8 组 structured 字段（uiClick、playback、volumeCheck、eventInfo、eventPicks、eventSummary、eventKeyCoverage、eventRunsDetail）**identical**。所有差异均为时间轴抖动或非音频请求计数，**无一项由 app.js 字节变化引起可判定的行为差异**。

**文件哈希对照（`compare.hashes`）**：与 R49 基线比，**仅 app.js 变化**（0710984e 424,551 B → 2ec6dd0a 426,255 B）；其余 9 个页面/音频文件（audio-music.js 7f28509e、audio-game-music.js 82b0f20e、audio-music-data.js 18ef0ae8、audio-volume.js 599f8baf、audio-sfx.js 886d0f02、audio-sfx-events.js 50afed92、audio-voice.js ba5b8f1c、audio-ui-sounds.js b6b728db、index.html 68584084）逐字节相同。即本轮 B6 的变化来源只能是 app.js 的 R50 hpwin 合并。

## 5. 判定（供账本线裁决）

- **B6（实时音频管线可听性，权重 3）**：新默认 18/18 PASS，字面门槛双满足，与 R49 同口径同结论 → 建议维持 **PASS / 1.0 / 3.0**；证据来源 `work/r51/audio-rt/results/r51rt-runtime.json`（R49 结果可作历史基线）。
- 未测项不变：沿用 v4 core 模式（A–F 段 + 网络卫生），未重跑 324 候选全时长与 4 首预览配乐（R44 v3 数据；8 个音频模块文件本轮逐字节未变；严格口径如需取在新 app.js 字节上须另跑约 8 分钟）。B1/B2/B3/B4a/B4b/B5a/B5b/E2/E3 不在本轮范围。
- **B2/B3a/B5a/B5b 是否依赖 app.js**：R49 audio-b 的 B2/B3a（324 WEM 解码/哈希/候选 URL）与 B5a/B5b（参考录音 ↔ 原版音乐文件波形/能量模型）都**不读取 app.js 代码，不依赖 app.js 字节**；R49 结果内嵌的 `baseline.app_js_sha256` 仅为出处记录。本轮 app.js 变化不使这些测量数值变化。严格口径下这些证据只是在旧 app.js 字节上「记录」的（按 R49 已复核，B2/B3a/B5a/B5b 数值与 R45 逐项相等），按任务说明本轮不复做，其在本轮默认上的证据记账口径由 Lead 裁定。
- 边界重申：headless `--disable-audio-output` 空接收端电子信号，tap 在 `AudioNode.connect(destination)` 处旁路捕获，产品代码未改；不是声卡可闻输出，不是 headed；听感/实机对拍仍需解锁有声环境（E3 仍 NOT_RUN，签收不成立）。

## 6. 开关 / 回退 / 性能

- 默认零改动，无新增开关；既有 `?notifsfx=0`、`?sfxevents=0`、`?hpwin=legacy`/`?hpwin=off` 不受影响。探针钩子仅存在于测试会话（document-start 注入），随会话销毁。
- 运行窗口约 26 s（扣除等锁）；Chrome 启动前 available 11.2 GB；结束进程已退出，无宿主性能影响。

## 7. 脚本 sha256（短）

- `scripts/rt_probe_v4.mjs` d37d006c4c11512c…（运行后修正 `snapshotEqualsPublic` 比较口径并加 `snapshotExtra`；与运行时版本仅此元数据差异）
- `scripts/r51lib.mjs` 8176bd5f4b5b9dd3…；`scripts/compare.mjs` 6ce18898f0d0d125…；`scripts/hashes_before.mjs` 75db0e70b1551126…；`scripts/server_snapshot.mjs` de77f7409a1200be…

## 8. 清理

见同目录 `CLEANUP-LOG.md` 与 `work/CLEANUP-LOG.md` 的 R51-audio-rt 条目：运行 profile `tmp/runtime-r51-42193-1798482754601` 由探针 close 自动删除，收尾 `tmp/` 为空并已移除该空目录；Chrome pid 54376 已退出、无本线残留进程；共享锁 18:32:34Z 取得、18:33:01Z 释放（现 owner=r51-tour，非本线遗留）；临时服务器已关闭；未改 `public/`（起止 11 文件与末次整树 460 文件全等）；未写 PROJECT-STATUS.md 与 metrics 账本；未碰 `.git`。
