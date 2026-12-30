# R44-audio-rt 摘要（给 lead）

结论：在当前默认（public 只读，app.js 494cd0d5… 等 9 文件哈希与 R44 基线一致）上，音频默认路径首次取得运行期电子信号实测：探针 17/17 通过，正式结果 `work/r44/audio-rt/results/r44rt-runtime-v3.json`（ok=true）。本轮**无代码改动、无候选、不改默认**，只交证据，是否计入账本各叶由账本线裁决。

- 默认路径实测：真实点击手势后 map 配乐起播并输出非静音信号（RMS −29 dBFS 量级）；真实点击界面按钮触发 ?button_ui → Play_Button_UI（channel 8）非静音；真实播放推进越过日志帧时，派发覆盖 ?notification、?age_up、?tech_researched、?tribute 四键（19 条派发全部 playing，25 次播放各自有非静音 tap）。事件帧：654/1119/1534/1930/6744/6879。
- 音量：R43 接入的实时增益链在 7 个滑块档位下与预测 dB 逐点一致（|差|<0.01 dB）。配乐是变化信号，短窗 RMS 同档位可漂 6 dB，故定量看增益节点值、RMS 只作方向旁证（v2 用 RMS 差值出过假失败，已修正）。
- 候选级：324/324 个候选 WAV 在默认页内**新建的第二个真实 AudioContext** 中全时长播放均非静音（接口全程 >−60 dBFS）；4 首 manifest 预览配乐 2.5 s 播放亦 4/4 非静音。默认路径本身**不**请求候选 WAV（网络侧仅 1 FLAC + 9 语音文件）。
- 与账本口径对照（供裁决）：
  - **B6**（真实 AudioContext 输出非静音且时间推进）：字面满足——无手势时钟推进 1.20 s，音乐/语音/候选全部非静音。但为 headless `--disable-audio-output` 空接收端电子信号，非听感、非 headed；是否判 PASS 请账本线定。
  - **B4b**（44 事件×全部候选实时非静音）：可作候选级证据（324 个不同 WAV、378 对映射在 manifest），但播放不是在事件触发链路下进行的；是否计分请定。
  - **B1**（默认路径实时输出 324/324 候选）：**不能据本轮判 PASS**——默认路径只播 1 首 map 配乐和语音清单 WAV，324 候选是在独立 AudioContext 里播的，口径不符。
  - **B4a**（4 首 BGM，headed 归档）：**不 PASS**——本轮播的是 4 首候选预览配乐，且为 headless。当前桌面锁定（CUA sessionLocked=true），headed 不可得。
  - **B2/B3a/B3b/B5a/B5b/E2/E3**：本轮未测（离线重测与参考录音对拍未做）。
- 规则对应：MUS-17（增益节点=曲线预测）、MUS-07（总线链）、MUS-03（map 单段循环 118.1539 s / loopEnd 117.2519 s）、MUS-16/MUS-20（music/global 两路实时生效）、VOI-09/VOI-10/VOI-04/VOI-07/SFX-15（四键事件与界面音派发及输出）。均无新默认争议。
- 开关/回退：默认零改动；既有开关 `?notifsfx=0`、`?sfxevents=0` 仍可关四类事件提示音。性能：探针钩子仅测试会话内存在，对产品无影响；完整运行 484 s。
- 清理：`tmp/` 下无头 Chrome 配置已由探针关闭时自动删除（目录空），无残留 Chrome 进程与锁；保留 results/logs/scripts 与三份文档；已记 `work/CLEANUP-LOG.md`。
- 详情：`work/r44/audio-rt/REPORT.md`；未证边界见其 §6。

## 追加：终版默认（app.js c377afee）复跑 2026-12-28 16:41

- 对当前默认字节重跑核心探针：`results/r44rt-runtime-v4.json`（schema r44-audio-rt-runtime/4，ok=true，**18/18 通过**，37.9 s，sha256 `ea77c6d7…`）；未覆盖 v3。运行前快照 `results/r44rt-v4-default-hashes-before.json`：app.js `c377afee…` 419,757 B，其余 9 个页面/音频文件与 v3 逐字节同；探针另核实服 `/app.js` 字节与磁盘相等（`SERVED BYTES`）。
- 结果：无手势时钟推进 1.2053 s；点击起播 map 配乐（tap 27 分块全有信号，RMS −29.03 dBFS，峰值 0.1968）；`?button_ui` 非静音（−37.94 dBFS）；帧 0→36 播放、暂停正常；7 档音量 graph 与预测逐点一致（|差|<0.01 dB）；6 帧事件 18 条派发全 playing、24 次播放 24 个非静音 tap、四键全覆盖；默认网络 844 响应中候选 SFX 0 个、预览配乐 0 个、FLAC 1 个、语音 9 个、失败 0。无异常、无 console 错误。
- 未重跑：324 候选全时长与 4 首预览配乐（v3 数据；音频模块字节未变，若严格口径要求也取在 c377afee 上需再约 8 分钟）。v3 仍保留。
- 清理：tmp/ 空（profile 自动删），锁已释放。REPORT.md 已补 §10「终版默认复跑」。建议账本线以 v4 作为当前默认上的 B6 字面证据与「默认不请求候选」阴性旁证。
