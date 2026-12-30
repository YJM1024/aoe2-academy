# R44-audio-rt 报告：音频默认路径运行期证据（首轮实测）

日期：2026-12-28。工作目录：`playback/game-ui/work/r44/audio-rt/`。
基线：`playback/game-ui/public/`（只读，未改动）：app.js `494cd0d5…`（418,276 B）、index.html `68584084…`、audio-music.js `7f28509e…`、audio-game-music.js `82b0f20e…`、audio-volume.js `599f8baf…`、audio-sfx.js `886d0f02…`、audio-sfx-events.js `50afed92…`、audio-voice.js `ba5b8f1c…`、audio-ui-sounds.js `b6b728db…`。实服：本机默认页 `http://127.0.0.1:54420/`（LIVE，pid 51159）。本轮性质：**只读取证与探针自测**，无候选代码、不改默认、不碰 .git、不启动原版游戏。

## 1. 结论

在当前默认页上，音频运行期第一次取得一组可复现的实测：默认路径的配乐在真实点击手势后开始播放并有电子信号输出；界面点击与四类对局提示音经由默认事件链路被派发、进入播放并产生非静音信号；音乐总增益链的实时节点值和原版音量曲线预测值逐点一致；324 个候选音效与 4 首候选配乐在同一个默认页面的独立 AudioContext 中全部非静音。全部 17 项探针检查通过（`results/r44rt-runtime-v3.json`，ok=true）。

但这组证据是**无头 Chrome、`--disable-audio-output` 空接收端（null sink）下的电子信号**，不是声学听感，也不是 headed 浏览器归档；并且"默认路径播放 324 候选"与"候选实时非静音"在账本里是两个不同口径（见 §5）。因此本轮**不自行改判任何数值叶**，只把证据与可计分边界交给账本线裁决。

## 2. 方法（探针做了什么）

- 设备与受限：主机桌面锁定（CUA `sessionLocked=true`），无法进行 headed Chrome；采用 `--headless=new` 加 `--disable-audio-output`（音频出口为 null sink，故本机锁屏时 AudioContext 时钟仍推进）。每次运行通过 `work/r44/.chrome-lock` 串行占用 Chrome。
- 被动取样：文档开始前注入测试钩子（`Page.addScriptToEvaluateOnNewDocument`，只存在于探针会话，不写 public）：在每次 `AudioNode.connect(destination)` 时挂一个 ScriptProcessorNode 被动读取 `inputBuffer`（原信号另走直连，输出端写零）；每个 tap 记录分块数、有信号分块数、RMS、峰值、首末时刻。可区分不同 AudioContext（ctxTag）。
- 真实交互：用 CDP 的真实鼠标点击（非脚本调用 API）触发 `#btn-prev`、`#btn-statview`、`#btn-play`。
- 运行环境：真实 AudioContext，48 kHz；默认页只加载其自带模块；候选 WAV/预览配乐在本页新建的第二个 AudioContext 里按 `fetch → decodeAudioData → BufferSource → GainNode(gain=1) → destination` 逐个播放，每个全时长等待 onended。

## 3. 实测结果（全部来自 `results/r44rt-runtime-v3.json`）

### 3.1 默认路径：时钟、音乐、交互
1. 未做任何手势前：音乐状态 `ready-waiting-gesture`、未解锁、尚未起播；但 AudioContext 时钟自行前进 1.20 s（状态 running）——空接收端下时钟不冻结。
2. 真实点击 `#btn-prev` 后：`playing=true`、`phase=playing`、`unlocked=true`、`gesture=pointerdown`、`starts=1`；媒体 `/audio/music/0x31d0f452.flac` HTTP 200，`bufferDurationS=118.1539`、`loopStartS=0`、`loopEndS=117.2519`、48 kHz/2 声道、`elapsedS=2.411`。tap：28 分块全部有信号，RMS 0.0354（−29.02 dBFS），峰值 0.1968（−14.12 dB），首末 3.12→5.42 s。
3. 真实点击 `#btn-statview`：界面音 `?button_ui` → 语音清单解析为 `Play_Button_UI`（0x60896e13），channel 8，经 sound_list，时长 0.2394 s，状态 playing；tap：6 分块中 3 个有信号，RMS −37.94 dBFS，峰值 0.0832（−21.60 dB）。
4. 真实点击 `#btn-play`：`playing=true`，帧 0→36，timeMs 1930；再次点击 `playing=false`（暂停），探针内恢复。

### 3.2 音量阶梯（默认 setter 路径 `api.setAudioVolumeChannel` → AudioVolume → RTPC → 实时增益图）
- 实时增益图的节点值 = `mixGains()` 预测的 dB：music 100→0.7/0.45/0.3/0.1，global 100→0.5/0.25，恢复 100/100，共 7 个状态，全部 |差| < 0.01 dB。逐点：−2.000、−6.510、−11.729、−16.199、−27.193、−8.021、−14.041、−2.000（graph 实测与预测同列到 3 位小数）。
- 旁证：tap 的 RMS 随下拉单调下降（−26.16、−31.17、−38.87、−45.60、−55.23、−35.39、−42.68、−32.64 dBFS）。恢复后基线为 −32.64，与首次 −26.16 差 6.48 dB——配乐是变化的曲目，短窗 RMS 本身会漂移，故**不以 RMS 差值作定量判据**（v2 曾因此出假失败）；定量判据用增益节点值，RMS 只作方向性旁证。
- 未改动音量曲线实现，也未引入任何拟合参数。

### 3.3 事件驱动播放（真实播放推进越过日志帧）
- 选 6 个帧，覆盖四种已复原键：654（他方研究 → ?notification）、1119（他方升时代 → ?notification）、1534（我方升时代 → ?age_up，同时 3 个他方也是 ?notification）、1930（我方非时代科技 → ?tech_researched）、6744 与 6879（进贡 → ?tribute）。每次 `seekFrame(F−4)` → 点 `#btn-play` → 等帧越过 F → 700 ms → 暂停。
- 结果：19 条派发记录全部 `status=playing`；25 次语音播放；25 个新 tap 全部有信号；四种键全部出现。
  - ?notification → `Play_Notification` 0x8f67814f，channel 9。
  - ?age_up → `Play_Age_Up` 0xfea40f45，channel 7。
  - ?tech_researched → `Play_Technology_Researched` 0x4ae5722b，channel 7。
  - ?tribute → `Play_Tribute` 0x2dc10d93，channel 7。
- 每次运行还包含点击 `#btn-play` 产生的 `?button_ui`（channel 8）；它与事件音在 tap 上各自成项（例如 654：tap 0 = button_ui 3 分块 −37.94 dBFS；tap 1、2 = notification 各 8 分块 −22.48 dBFS，峰值 0.5161）。
- 触发时刻只做"前向越过即派发"的存在性验证，未与参考录音做时间对齐（那是 B3b/B5a 的 NCC 口径，本轮未测）。

### 3.4 候选音效与预览配乐（真实 AudioContext，本页第二个上下文）
- 来源 `/audio/manifest.json`：44 事件、378 候选对、324 个不同 WAV。逐个 fetch → decode → 播放全时长：324/324 解码成功，324/324 tap 非静音（RMS −53.32…−13.46 dBFS，全部 > −60 dBFS），失败 0，结束仍 running，末时刻 447.78 s。
- `/audio/manifest.json` 的 4 首预览配乐（`/audio-web/music-A/B/C/D-0x…wav`）各播 2.5 s：4/4 非静音，RMS −29.91 / −28.28 / −33.99 / −43.57 dBFS，峰值 0.3773 / 0.2389 / 0.1320 / 0.0350。
- 衔接：分 14 个一组、共 24 个 Runtime.evaluate 调用（单个 CDP 调用有 180 s 上限，v2 的 324 个串在一次调用里因此超时；改为分块后每块写出进度到 `results/r44rt-cand-progress.json`）。

### 3.5 网络侧旁证
本轮 1,183 个响应中：`/audio/sfx/` 324 个 WAV（全部来自 §3.4 的候选播放，**默认路径本身不请求候选 WAV**）、`/audio/voice/` 9 个语音文件（button_select、button_ui、button_tab、button_gfx、notification×2、age_up、tech_researched、tribute）、`/audio/music/` 1 个 FLAC、`/audio-web/` 4 个预览配乐、voice-manifest 1 次；无失败请求、无页面异常、无 console 错误。

## 4. 对应规则与依据（逻辑台账编号）

| 规则 | 本轮运行期验证到的事实 | 原版依据/规范位置（台账既有） | 是否需改默认 |
|---|---|---|---|
| MUS-17（音量曲线接入） | 播放中音乐图的 5 个增益节点（状态容器 + 4 总线）在 7 个滑块档位下与 `mixGains()` 预测 dB 逐个一致 | 规范 MUS-17；R43 接入 Exp1 内点 + dB 对数 | 否（只加运行期证据） |
| MUS-07（音乐总线链不直连主输出） | 音乐链为 input→4 个 GainNode→destination，节点值由 RTPC 驱动 | 规范 MUS-07；audio-game-music.js:134 `createGainChain` | 否 |
| MUS-03（map 单段循环） | FLAC 解码 118.1539 s，loopEnd 117.2519 s（去尾 901.9 ms），循环播放、elapsedS 推进 | 规范 MUS-03；data 单段 | 否 |
| MUS-16 / MUS-20（选项应用到五个 RTPC） | `api.setAudioVolumeChannel` 改 music/global 后实时图即时更新；其他通道只记录（本轮只测 music/global） | 规范 MUS-16/MUS-20 | 否 |
| VOI-09 / VOI-10（事件分发与科技/升时代选键） | 654/1119 他方 → ?notification；1534 我方 → ?age_up 且他方仍 ?notification；1930 我方非时代科技 → ?tech_researched；6744/6879 → ?tribute；19 条派发全部 playing | 规范 VOI-09/VOI-10/SFX-15；audio-sfx-events.js:48 `soundForEntry` | 否 |
| VOI-04 / VOI-07（界面音经 sound_list 解析） | ?button_ui → Play_Button_UI 0x60896e13，channel 8，0.2394 s，非静音 | 规范 VOI-04/VOI-07；audio-voice.js:315 `play` | 否 |
| SFX-15（四类提示音与界面音默认接通） | 界面点击与四类提示音在真实点击/播放推进下派发并有输出 | 规范 SFX-15；audio-sfx-events.js:90 `installEventsAudio`（默认开，`?notifsfx=0`/`?sfxevents=0` 可关） | 否 |

未涉及/未验证：SFX 候选变体抽取（SFX-21…24、29）默认路径未调用，本轮不改变其"未接"状态；MUS-01/02 其余 8 个状态未接；VOI-11/12 等仍 ABSENT。

## 5. 与账本音频叶的对照（供账本线裁决，本轮不改分）

| 叶 | 账本口径（v2.19） | 本轮实测 | 建议判定 |
|---|---|---|---|
| B1（w4） | 默认路径 AudioContext 真实输出：324/324 候选非静音 | 默认路径只播 1 首 map 配乐 + 语音清单 WAV；324 候选是在默认页**新建的第二个 AudioContext**里逐个播放，非默认触发路径 | **不能据此判 PASS**（口径不符：默认路径不播候选） |
| B4b（w5） | 44 事件 × 全部候选实时非静音（378 对） | 324 个不同 WAV 在真实 AudioContext 全时长播放 324/324 非静音，378 对的映射在 manifest 中 | 可作候选级证据，但非"事件触发下实时播放"；是否计分由账本裁定 |
| B4a（w4） | 4 首 BGM 实时非静音（headed 归档） | 4 首**预览**配乐非静音（headless null sink），不是 4 首验收 BGM，也不是 headed | **不 PASS**（headed 归档缺失、对象不同） |
| B6（w3） | 真实 AudioContext 输出非静音且时间推进 | 是：时钟推进 1.2 s 无手势；音乐/语音/候选全部非静音 | 证据满足**字面**口径；但为无头空接收端电子信号，非听感。是否判 PASS 由账本线决定，本报告不代判 |
| B2/B3a（w1.5/0.5） | 离线 WEM→PCM / 静态候选链 | 本轮未重跑离线部分；仍待在当前默认字节上重测 | NOT_RUN |
| B3b（w4）/ B5a（w1.5）/ B5b（w1.5） | 与参考录音 NCC、lag、能量解释 | 本轮未做参考录音对拍 | NOT_RUN |
| E2/E3 | 音画全链对拍 / 签收 | 未做 | NOT_RUN |

## 6. 边界与未证事项（如实记录）

1. **空接收端**：`--disable-audio-output` 下 tap 采到的是 Web Audio 图在 destination 前的电子信号；主机无物理发声。因此不能宣称"听感通过"，也不能替代 headed Chrome 归档（B4a 明写 headed）。
2. **候选播放的上下文性质**：§3.4 的候选/预览配乐是在默认页的独立 `new AudioContext()` 里播的，用来回答"这些 WAV 在真实 AudioContext 的播放链路里是否非静音"；不是 `audio-test.html`（W4 页）的路径，也不是默认路径的触发路径。`audio-engine.js` 只被 audio-test.html 引用，默认 index.html 不加载它。
3. **RMS 不可作精确音量判据**：曲目是变化信号，8 分块（约 0.34 s）RMS 在恢复后同档位可漂 6 dB 以上；精确判据只能取增益节点值。该事实已写入探针判定（VOLUME GRAPH 为定量检查，VOLUME OUTPUT 为方向性检查）。
4. **事件触发时刻**：只验证"播放在越过日志帧时派发并出声"，未测毫秒级对齐。
5. **其余通道**：sound/voice/narrator 三个 RTPC 只记录不接图（graph:false），本轮未改；本轮只测了 music 与 global 两个实时档位。

## 7. 自测与复现

- 正式结果：`results/r44rt-runtime-v3.json`（450,211 B，sha256 `e6c796a96abe995cad4801ca6bc783886b99d49da35cd2e85206e62f82e73cb3`），`ok=true`，17/17 检查通过，耗时 484 s。检查项：页就绪 1、时钟 1、手势起播 1、实时 BGM 2、混音默认值 1、界面点击 2、播放/暂停 2、音量图 1、音量方向 1、事件派发/输出/四键覆盖 3、候选 1、预览配乐 1。
- 保留的中间件（缺陷留痕，非正式结果）：`results/r44rt-runtime.json`（v2：候选段超时，其余通过）、`results/r44rt-runtime-v3-first.json`（v3 首跑：音量方向判据误用漂移 RMS、事件帧筛选用了前 40 帧把 6744/6879 漏掉——两处均为探针缺陷，已在 v3b 修正）、`results/r44rt-cand-progress.json`（候选分块进度留痕）。
- 运行命令（重跑需串行占 Chrome 锁）：`node scripts/rt_probe_v3.mjs --out r44rt-runtime-v3 --mode all`（work/r44/audio-rt 下）。
- 探针文件：`scripts/rt_probe_v3.mjs`（sha256 `8ad1c2e8…`）、`scripts/r44rt_lib.mjs`（`efadfafd…`）、日志 `logs/r44rt-runtime-v3.log` 与 `logs/r44rt-runtime-v3.stdout.log`。

## 8. 开关 / 回退 / 性能与内存

- 默认代码零改动；无新增开关；既有开关不受影响：`?notifsfx=0`、`?sfxevents=0` 关闭四类事件提示音，界面点击音与 map 配乐不受其影响。
- 性能与内存：探针为测试钩子，不在产品内；无头 Chrome 峰值内存未测（探针前系统可用约 10.6 GB），完整运行 484 s 中候选段约 448 s（324 个全时长播放占绝大部分）。对默认页性能无影响（钩子随探针会话销毁）。
- 建议：不改默认。向账本线提交 B6 字面证据与 B4b 候选级证据，是否计分与 B1/B4a 口径冲突由账本线裁定；下一轮若需 B4a/B3b/B5a/B5b，需要 headed 会话（当前桌面锁定不可得）或参考录音对拍脚本。

## 9. 清理

见同目录 `CLEANUP-LOG.md` 与 `work/CLEANUP-LOG.md`「r44-audio-rt 收尾清理」条。

## 10. 终版默认复跑（2026-12-28 16:40–16:41）

背景：14:01 后 `public/app.js` 由 `494cd0d5…` 换为 `c377afee…`（419,757 B，仅 HUD 盾牌函数改动），其余音频与页面文件未变。为满足「证据取在当前默认字节上」，在新默认上重跑核心运行期探针（v4：同 v3 的 A–F 段加两项网络卫生检查，跳过 324 候选全时长段与 4 首预览配乐段；不重复全量 WAV）。

- 默认字节核验：`results/r44rt-v4-default-hashes-before.json`（运行前 11 文件快照：app.js `c377afeeb2c9ea0b…` 419,757 B；index.html `68584084…`；audio-music.js `7f28509e…`；audio-game-music.js `82b0f20e…`；audio-volume.js `599f8baf…`；audio-sfx.js `886d0f02…`；audio-sfx-events.js `50afed92…`；audio-voice.js `ba5b8f1c…`；audio-ui-sounds.js `b6b728db…`；audio-music-data.js `18ef0ae8…`；audio-engine.js `209c5500…`，均与 v3 逐字节同，除 app.js 外）。探针运行期另取实服 `/app.js` 字节：状态 200、419,757 B、sha256 `c377afee…`，与磁盘逐字节相等（`SERVED BYTES` 检查）。结果文件内 `hashes` 与 v3 对比只有 app.js 不同。
- 正式结果：`results/r44rt-runtime-v4.json`（185,936 B，sha256 `ea77c6d74bc3a105…`），schema `r44-audio-rt-runtime/4`，`ok=true`，**18/18 检查通过**，耗时 37.9 s（v3 全量 484 s）。探针 `scripts/rt_probe_v4.mjs`（`05d13da1…`），Chrome 锁 `attempt=1` 一次取得并在结束时释放，`tmp/` 为空（profile 自动删除），无异常、无 console 错误、无失败请求。
- 实测数字（与 v3 同量级、同结论）：
  - 时钟：无手势 1.7867→2.992 s，推进 1.2053 s（running）；手势前 `ready-waiting-gesture`、未解锁。
  - 真实点击 `#btn-prev`：playing=true、pointerdown、starts=1；tap 27 分块全部有信号，RMS 0.03536（−29.03 dBFS），峰值 0.19682（−14.12 dB），首末 3.11→5.33 s；elapsedS 2.325，loopEnd 117.2519 s，buffer 118.1539 s，FLAC 200。
  - 真实点击 `#btn-statview`：`?button_ui` → `Play_Button_UI` 0x60896e13、channel 8、0.2394 s、playing；tap 6 分块中 3 有信号，RMS −37.94 dBFS，峰值 0.0832。
  - 播放/暂停：帧 0→36（playing=true，timeMs 1930），再点 playing=false（帧 38）。
  - 音量阶梯 7 档：graph 与 `mixGains()` 预测逐点一致（−2.000、−6.510、−11.729、−16.199、−27.193、−8.021、−14.041、恢复 −2.000，|差|<0.01 dB）；RMS 方向单调（−27.19、−30.86、−38.70、−46.19、−55.39、−36.53、−42.68、−33.31 dBFS）。
  - 事件：6 帧（654/1119/1534/1930/6744/6879）越过日志帧，18 条派发全部 playing，24 次语音播放，24 个非静音 tap，四键 `?notification`、`?age_up`、`?tech_researched`、`?tribute` 全覆盖；每次运行各含 `?button_ui`（已计入 24）。
  - 网络卫生（v4 新增两项检查）：默认路径 844 个响应中 `/audio/sfx/` 候选 WAV **0 个**、`/audio-web/` 预览配乐 **0 个**、`/audio/voice/` 9 个（button_select、button_ui、button_tab、button_gfx、notification、age_up、tech_researched、tribute 共 8 个不同文件）、`/audio/music/` 1 个 FLAC（0x31d0f452.flac）、失败 0。
- 边界：同 §6。核心探针对应 v3 的 B6 字面证据与 B4b 的「默认路径不触发候选」阴性旁证；候选级与预览配乐级数据仍以 v3（494cd0d5 时的 324/324 与 4/4）为历史证据，因音频模块字节未变（逐字节同），其结论的代码基础在当前默认上仍然成立；严格口径下若账本要求候选数据也取在 c377afee 字节上，需再跑一次全量段（约 8 分钟）。
