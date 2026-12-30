# R51-audio-rt 摘要（给 Lead）

**结论**：在新默认 `public/app.js 2ec6dd0a…`（426,255 B）上，以 R49 同口径重跑音频运行期无头探针，**18/18 检查通过、ok=true**，与 R49 基线（0710984e）18 项逐项同名全 PASS，无新增/缺失项。**B6 在新默认上仍满足字面门槛，建议维持 PASS / 1.0 / 3.0**；边界不变（headless `--disable-audio-output` 空接收端的 tap 电子信号，非声卡可闻、非 headed、非听感）。本轮零改动 public、未写账本与 PROJECT-STATUS.md、未碰 .git、未删工作区文件。

- **正式结果**：`work/r51/audio-rt/results/r51rt-runtime.json`（schema r44-audio-rt-runtime/4，ok=true，18/18 PASS，207,467 B，sha256 `36c5cbde8b143652…`）；对照：`results/r51rt-compare.json`（`49d83672eb2e62a9…`）；哈希快照：`results/r51rt-hashes-before.json` / `-after.json`（11 文件起止全等）；整树校验 `results/r51rt-snapshot-tree-integrity.json`（460 文件 public↔快照全等，树哈希 `df078608…`）；元数据勘误 `results/r51rt-provenance-check.json`（`7a189f793dc86fa9…`）。
- **字节归属**：快照来自 `work/r51/audio-rt/snapshot/`（public 只读副本，460 文件/278 MB），私有快照服务器 `scripts/server_snapshot.mjs` 由当前生产 `server.mjs`（a235339d…，20,465 B）拷贝，仅改路径；实服 `/app.js` 200 / 426,255 B / sha `2ec6dd0a…` 与快照、public 磁盘三方相等（SERVED BYTES PASS）；`/hp-window-drops.json` 200 / 1,739,994 B / sha `518f32e5…` 与快照相等（确认 R50 路由修复）。未向生产 54420 发请求（本轮用临时端口 55439）。
- **实测对照（新 2ec6dd0a / 旧 R49 0710984e）**：
  - 无手势时钟 1.7813→2.9867 s 推进 1.2053 s（旧 1.7547→2.960 s 同推进），手势前 playing=false、phase `ready-waiting-gesture`。
  - 点击 `#btn-prev`：playing=true、starts=1、loopEnd 117.2519 s、buffer 118.1539 s；tap 28/28 有信号、RMS −29.02 dBFS、峰值 −14.12 dB（旧同值）；elapsedS 2.427 / 旧 2.416（相位差）。
  - 点击 `#btn-statview`：`?button_ui`（0x60896e13，channel 8，0.2394 s）playing；tap 6 分块 3 有信号，RMS −37.94 dBFS、峰值 −21.60 dB — 与旧 identical。
  - 播放/暂停：帧 0→36、timeMs 1930、speed 1，再点 playing=false — identical。
  - 音量 7 档 graph 与 `mixGains()` 预测逐点相等（|差|=0）— identical；RMS −26.16→−31.55→−38.87→−45.60→−55.23→−35.39→−42.83→−32.64 dBFS（7 点中 6 点与旧相同，第 5 点差 0.03 dB）。
  - 事件 6 帧（654/1119/1534/1930/6744/6879）：18 条派发全 playing、24 次语音播放、24 非静音 tap、四键 `?notification`/`?age_up`/`?tech_researched`/`?tribute` 全覆盖 — 与旧 identical。
  - 网络卫生：856 响应（旧 854），候选 SFX WAV 0、`/audio-web/` 0、语音 9（8 文件）、map FLAC 1（0x31d0f452.flac）、失败 0；音频类计数/文件名全同，总响应 +2 为非音频资源时序。
  - 异常：exceptions/consoleErrors/logErrors/httpErrors/failures 全 0。
- **差异项**：clockPreGesture、music（相位）、volumeAnalysis（单档 0.03 dB）、networkSummary（+2 非音频响应）；其余 8 组 structured 字段 identical。文件哈希仅 app.js 变化（其余 9 文件逐字节相同）。
- **元数据勘误（不影响判定）**：runtime JSON 的 `snapshotEqualsPublic` 读 false 是 R51 新增 `snapshotHashes`(11 键) 比 `report.hashes`(10 键) 多一个 hp-window-drops.json 导致；已用 provenance-check 更正（11 文件三方全等，true）并修正脚本口径供下轮，**正式结果 JSON 未回写**。
- **口径/锁**：Chrome 参数与 R49 完全一致（`chromeArgsSameAsBaseline=true`）。锁 `work/r51/.chrome-lock`：attempt 1–221 busy（visual→perf→gates），第 222 次 18:32:34.287Z 取得、18:33:01.508Z 释放（持锁 27.2 s，等待约 14 分 45 秒）；当前 owner=r51-tour（非本线遗留）。内存门 free 2,560 MB ≥ 1700 → `strict-free>=1700`（未用 fallback），available 11.2 GB。运行窗口约 26 s，elapsedMs 911,010 含等锁。
- **B2/B3a/B5a/B5b 是否依赖 app.js**：R49 audio-b 的 B2/B3a（324 WEM 解码/哈希/候选 URL）与 B5a/B5b（参考录音↔原版音乐文件波形/能量模型）**不读取 app.js 代码、不依赖 app.js 字节**，其内嵌 `app_js_sha256` 仅为出处记录；本轮不复做，严格口径下这些旧字节记录值的记账方式由 Lead 裁定。
- **未重跑**：v4 core 不含 324 候选全时长与 4 首预览配乐（8 个音频模块文件逐字节未变）。
- **清理**：`tmp/runtime-r51-42193-1798482754601` profile 由探针 close 自动删除，`tmp/` 空并已移除；Chrome pid 54376 已退出、无残留；私有服务器已关；最后检查 `work/CLEANUP-LOG.md` 已追加，`CLEANUP-LOG.md` 已写。共享锁已交下一线（r51-tour）。
- 详情：`work/r51/audio-rt/REPORT.md`。
