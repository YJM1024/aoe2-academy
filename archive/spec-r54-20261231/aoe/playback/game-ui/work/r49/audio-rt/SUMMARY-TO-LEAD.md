# R49-audio-rt 摘要（给 Lead）

结论：在新默认 `public/app.js 0710984e…`（424,551 B）上，以 R44 v4 同口径重跑音频运行期无头探针，**18/18 检查通过、ok=true**，与旧默认 c377afee 的 v4 基线 18 项逐项同名全 PASS。**B6 在新默认上仍满足字面门槛，建议维持 PASS / 1.0 / 3.0**；边界不变（headless `--disable-audio-output` 空接收端的 tap 电子信号，非声卡可闻、非 headed、非听感）。本轮零改动 public、未写账本与 PROJECT-STATUS.md、未碰 .git、未删工作区文件。

- 正式结果：`work/r49/audio-rt/results/r49rt-runtime.json`（schema r44-audio-rt-runtime/4，ok=true，18/18 PASS，188,615 B，sha256 `5b968fdb5501c193…`）；对照：`results/r49rt-compare.json`（`b92fc164…`）；运行前/后哈希快照：`results/r49rt-hashes-before.json` / `-after.json`（10/10 一致）。
- 字节归属：探针运行时取实服 `/app.js` 得 200 / 424,551 B / sha256 `0710984e…`，与磁盘逐字节相等（SERVED BYTES 检查 PASS）。运行前快照（15:24:31Z）与 R44 v4 哈希清单比：**只有 app.js 变化**（c377afee→0710984e，419,757→424,551 B）；其余 9 个页面/音频文件（8 个 audio-*.js + index.html）逐字节相同。运行后 15:28Z 复哈希 10 文件全等。
- 实测对照（新 / 旧 v4）：
  - 无手势时钟：1.7547→2.960 s，推进 1.2053 s（running） / 1.7867→2.992 s 推进 1.2053 s。手势前 playing=false、phase `ready-waiting-gesture`。
  - 真实点击 `#btn-prev`：playing=true、starts=1、loopEnd 117.2519 s、buffer 118.1539 s；tap 28/28 分块有信号，RMS −29.02 dBFS、峰值 −14.12 dB（0.1968）、elapsedS 2.416 / 旧 27/27、−29.03 dBFS、峰值同、elapsedS 2.325。
  - 点击 `#btn-statview`：`?button_ui`（0x60896e13，channel 8，0.2394 s）playing；tap 6 分块 3 有信号，RMS −37.94 dBFS、峰值 −21.60 dB — 与旧 identical。
  - 播放/暂停：帧 0→36、timeMs 1930、speed 1，再点 playing=false — 与旧 identical。
  - 音量 7 档：graphTotalDb 与 `mixGains()` 预测逐点相等（|差|≈0，−6.5097/−11.7290/−16.1993/−27.1927/−8.0206/−14.0412/−2.0000） — 与旧 identical；RMS 方向单调（−26.16…−32.64 dBFS，旧 −27.19…−33.31，属配乐变化信号自然漂移）。
  - 事件 6 帧（654/1119/1534/1930/6744/6879）：18 条派发全 playing、24 次语音播放、24 个非静音 tap、四键 `?notification`/`?age_up`/`?tech_researched`/`?tribute` 全覆盖 — 与旧 identical。
  - 网络卫生：854 响应中候选 SFX WAV 0、`/audio-web/` 预览配乐 0、语音 9（8 个不同文件）、map FLAC 1（0x31d0f452.flac）、失败 0；音频类计数与旧 844 响应全同，总响应 +10 为非音频资源（位图）时序波动。
  - 异常：exceptions / consoleErrors / logErrors / httpErrors / failures 全 0。
- 口径与脚本：`scripts/rt_probe_v4.mjs`（`bb34c539…`）自 R44 原样拷贝，仅改 outName、profileTag、加 3 条报告元字段；`scripts/r44rt_lib.mjs`（`cc80f3e9…`）仅改锁为 `work/r49/.chrome-lock` + `owner.txt`、重试 10 s、等待上限 15 min。Chrome 参数与旧完全一致（`chromeArgsSameAsBaseline=true`，含 `--headless=new`、`--autoplay-policy=document-user-activation-required`、`--disable-audio-output`）。
- 锁与内存：attempt 1–11 busy（r49-perf 持有），第 12 次 15:26:26.820Z 取得、15:26:53.767Z 释放（等待约 1 分 50 秒）；Chrome 前可用内存 11,124 MB，WS 打开时 10,917 MB，运行窗口 26.9 s（elapsedMs 136,423 含等锁）。
- 未重跑：v4 的 core 模式不含 324 候选全时长与 4 首预览配乐（R44 v3 数据；本轮 8 个音频模块文件逐字节未变），B1/B2/B3/B4a/B4b/B5a/B5b/E2/E3 不在本轮范围。
- 清理：`tmp/runtime-r49-65183-1798471586823` profile 由探针 close 自动删除（`tmp/` 空并已移除空目录）；本线 Chrome pid 已退出，无残留；共享锁已交下一线（当前 owner=r49-perf）。已写 `CLEANUP-LOG.md` 并追加 `work/CLEANUP-LOG.md`。
- 详情：`work/r49/audio-rt/REPORT.md`。
