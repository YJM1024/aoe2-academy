# R49-audio-rt：新默认 0710984e 上音频运行期无头探针复跑报告

## 1. 结论

在新默认（public/app.js `0710984e…`，424,551 B）上，以与 R44 完全相同的探针口径复跑音频运行期无头探针，**18/18 项检查通过（ok=true）**，与 R44 旧默认 `c377afee…` 的 v4 基线 18 项逐项同名全过。账本 B6 的字面门槛「真实 AudioContext 输出非静音且可被探针捕获（时间推进）」在新默认上**仍然成立**，按 v2.20/v2.22 口径可维持 **PASS（3.0）**；边界不变：证据是 headless Chrome `--disable-audio-output` 空接收端的经增益节点 tap 捕获的电子信号，不是声卡可闻输出，不是有头运行，更不是听感签收（E3 仍 NOT_RUN）。

本轮只取证，**未改 public、未写账本与 PROJECT-STATUS.md、未碰 .git、未删工作区文件**。

## 2. 环境与口径

- 宿主：macOS；桌面锁定（无头）。Chrome：`/Applications/Google Chrome.app/Contents/MacOS/Google Chrome`，headless=new。
- 页面来源：实服 `http://127.0.0.1:54420/`（LIVE，只读默认页，无快照代理）；探针另取实服 `/app.js` 字节：状态 200、424,551 B、sha256 `0710984e…`，与磁盘逐字节相等（`SERVED BYTES` 检查）。
- 关键 Chrome 参数（与 R44 v4 完全一致，`chromeArgsSameAsBaseline=true`）：`--headless=new --no-proxy-server --disable-renderer-backgrounding --disable-backgrounding-occluded-windows --disable-background-timer-throttling --no-first-run --no-default-browser-check --hide-scrollbars --autoplay-policy=document-user-activation-required --password-store=basic --use-mock-keychain --window-size=1920,1080 --force-device-scale-factor=1 --remote-debugging-port=0 --user-data-dir=<profile> --disable-audio-output`。
- 探针脚本：`scripts/rt_probe_v4.mjs`（sha256 `bb34c539…`）自 `work/r44/audio-rt/scripts/rt_probe_v4.mjs` 原样拷贝，仅改输出名（`r49rt-runtime`）、profileTag（`runtime-r49`）与加三条报告元字段（round/baseline/probeScript）；测量与判定逻辑零改动。库 `scripts/r44rt_lib.mjs`（sha256 `cc80f3e9…`）仅改锁路径为 `work/r49/.chrome-lock`、owner 文件为 `owner.txt`、重试 10 s、等待上限 15 分钟；内存门、CDP 驱动与报告结构同 R44。
- 串行锁：`work/r49/.chrome-lock`（mkdir 抢占，写 `owner.txt`，仅 owner pid 可释放，rmdir 释放）。本轮 attempt 1–11 均 busy（`r49-perf` 持有），第 12 次（15:26:26.820Z）取得，15:26:53.767Z 释放；获取等待约 1 分 50 秒，未超 15 分钟。运行窗口 26.9 s（探针自报 elapsedMs 136,423，含锁等待）。
- 内存门：Chrome 启动前系统可用 11,124 MB（free 426 + reclaim 10,698），WS 打开时 10,917 MB，高于门限 200 MB（沿用 v4 的 minAvailMB=200）。
- 默认文件哈希（`results/r49rt-hashes-before.json`，15:24:31Z 运行前快照；15:28:00Z 复跑同一清单写入 `results/r49rt-hashes-after.json`，10 文件全等）：与 R44 v4 基线逐项对照，**只有 app.js 变化**（c377afee→0710984e，419,757→424,551 B），其余 9 个页面/音频文件（audio-music.js 7f28509e、audio-game-music.js 82b0f20e、audio-music-data.js 18ef0ae8、audio-volume.js 599f8baf、audio-sfx.js 886d0f02、audio-sfx-events.js 50afed92、audio-voice.js ba5b8f1c、audio-ui-sounds.js b6b728db、index.html 68584084）逐字节相同。

## 3. 命令与产物

```
cd playback/game-ui/work/r49/audio-rt
node scripts/hashes_before.mjs                         # 运行前 10 文件哈希快照
node scripts/rt_probe_v4.mjs --out r49rt-runtime       # 正式探针（自带抢锁/内存门/profile 清理）
node scripts/compare.mjs results/r49rt-runtime.json    # 与 R44 v4 基线逐项对照 → results/r49rt-compare.json
```

| 产物 | 说明 / sha256 |
|---|---|
| `results/r49rt-runtime.json` | 正式结果，schema `r44-audio-rt-runtime/4`，ok=true，18/18 PASS，188,615 B，sha256 `5b968fdb5501c193…` |
| `results/r49rt-compare.json` | 新旧逐项对照，sha256 `b92fc164cc3feaa8…` |
| `results/r49rt-hashes-before.json` / `-after.json` | 运行前后 public 哈希快照，10/10 一致 |
| `logs/r49rt-runtime.log`、`logs/r49rt-runtime.stdout.log`、`logs/r49rt-runtime.stderr.log`（空）、`logs/chrome-stderr-runtime-r49.log` | 运行日志与 Chrome stderr |
| `scripts/rt_probe_v4.mjs`、`scripts/r44rt_lib.mjs`、`scripts/compare.mjs`、`scripts/hashes_before.mjs` | 探针、库、对照与哈希脚本 |

对照基线：`work/r44/audio-rt/results/r44rt-runtime-v4.json`（185,936 B，sha256 `ea77c6d74bc3a105…`，app.js c377afee，18/18 PASS，耗时 37.9 s）。

## 4. 实测结果与旧读数对照（新 / 旧）

**逐项检查**：18 项同名、状态全 PASS，无新增/缺失项（`compare.checkDiff` 全 same）。

| 项 | 新默认 0710984e | 旧默认 c377afee（v4） | 对照 |
|---|---|---|---|
| 无手势 AudioContext 时钟 | 1.7547→2.960 s，推进 1.2053 s，state running | 1.7867→2.992 s，推进 1.2053 s | 同量级，均 >0.8 s 门槛 |
| 手势前音乐状态 | playing=false，phase `ready-waiting-gesture`，unlocked=false，starts=0 | 同 | 无手势 autoplay 被正确阻止 |
| 真实点击 `#btn-prev` 后 | playing=true，ctxState=running，starts=1，loopEnd 117.2519 s，buffer 118.1539 s，48000 Hz 双声道，FLAC 200 | 同 | 一致 |
| map 配乐 tap | 28 分块 28 有信号，RMS −29.02 dBFS，峰值 −14.12 dB（0.1968），首末 3.088→5.392 s，elapsedS 2.416 | 27 分块 27 有信号，RMS −29.03 dBFS，峰值 −14.12 dB（0.1968），3.115→5.333 s，elapsedS 2.325 | 非静音；RMS/峰值差 <0.02 dB |
| 音乐混合总增益 | totalDb −2（状态容器静态） | −2 | 一致 |
| 真实点击 `#btn-statview` | `?button_ui`→Play_Button_UI（0x60896e13，channel 8，0.2394 s，playing）；tap 6 分块 3 有信号，RMS −37.94 dBFS，峰值 −21.60 dB（0.0832） | 同（逐字段 identical） | 一致 |
| 播放/暂停 | 帧 0→36（playing=true，speed=1，timeMs 1930），再点 playing=false | 同（identical） | 一致 |
| 音量阶梯 7 档 | graphTotalDb 与 `mixGains()` 预测逐点相等，|差|≈0（−6.5097/−11.7290/−16.1993/−27.1927/−8.0206/−14.0412/−2.0000） | identical | 音量链规则不变 |
| 音量阶梯 RMS（方向旁证） | −26.16→−31.55→−38.87→−45.60→−55.20→−35.39→−42.83→−32.64 dBFS，单调下行 | −27.19→−30.86→−38.70→−46.19→−55.39→−36.53→−42.68→−33.31 | 方向一致；绝对值因配乐变化信号自然漂移 |
| 事件播放 | 6 帧（654/1119/1534/1930/6744/6879）；18 条派发全部 playing；24 次语音播放；24 个非静音 tap；四键 `?notification`/`?age_up`/`?tech_researched`/`?tribute` 全覆盖 | identical（eventRunsDetail/summary/coverage 全同） | 一致 |
| 默认路径网络 | 854 响应：候选 SFX WAV 0、预览配乐 `/audio-web/` 0、语音 9（8 个不同文件）、map FLAC 1、失败 0 | 844 响应：SFX 0、audio-web 0、语音 9、FLAC 1、失败 0 | 音频类计数完全一致；总响应 +10 为非音频资源（UI/图集位图）请求计数微差，属加载时序波动 |
| 异常 | exceptions 0、consoleErrors 0、logErrors 0、httpErrors 0、network failures 0 | 全 0 | 一致 |

**差异项**（`compare.diffs`）：`clockPreGesture`、`music`（分块数与 RMS/elapsed 秒级差异，属时间轴抖动）、`volumeAnalysis`（RMS 绝对值）、`networkSummary`（总响应 854 vs 844）；其余 8 组 structured 字段 identical。

## 5. 判定（供账本线裁决）

- **B6（实时音频管线可听性，权重 3）**：新默认 18/18 PASS，字面门槛「真实 AudioContext 输出非静音且可被探针捕获（时间推进）」「时间推进」双满足，且与旧默认同口径同结论 → 建议维持 **PASS / 1.0 / 3.0**。来源改为 `game-ui/work/r49/audio-rt/results/r49rt-runtime.json`（旧 v4 可作历史基线保留）。
- 未测项不变：本轮沿用 v4 的 core 模式（A–F 段 + 网络卫生），**未重跑** `mode=all` 的 324 候选全时长与 4 首预览配乐（R44 v3 数据，音频模块 8 个文件本轮逐字节未变，可作代码基础相同的旁证；严格口径如需取在新 app.js 字节上须另跑约 8 分钟）。B1/B2/B3/B4a/B4b/B5a/B5b/E2/E3 结论不在本轮范围。
- 边界重申：headless `--disable-audio-output` 空接收端电子信号，tap 在 `AudioNode.connect(destination)` 处旁路捕获，产品代码未改；不是声卡可闻输出，不是 headed；听感/实机对拍仍需解锁有声环境（E3 仍 NOT_RUN，签收不成立）。

## 6. 开关 / 回退 / 性能

- 默认零改动，无新增开关；既有 `?notifsfx=0`、`?sfxevents=0` 不受影响。探针钩子仅存在于测试会话（document-start 注入），随会话销毁，不影响产品。
- 运行窗口 26.9 s（扣除锁等待后），Chrome 启动前可用内存 11.1 GB，运行结束进程已退出；无宿主性能影响。

## 7. 清理

见同目录 `CLEANUP-LOG.md` 与 `work/CLEANUP-LOG.md` 的 R49 条目：`tmp/runtime-r49-*` profile 由探针 close 时自动删除，收尾 `tmp/` 为空并移除该空目录；`work/r49/.chrome-lock` 已释放给下一线（owner 现为 r49-perf）；`ps` 复核无本线残留 Chrome 进程。
