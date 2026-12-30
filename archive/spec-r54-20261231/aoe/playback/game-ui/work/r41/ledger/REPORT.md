# R41 指标账本 v2.18（严格重计）工作报告

工作目录：`playback/game-ui/work/r41/ledger/`。产出：`playback/engine-spec/metrics/replica-metrics-v2.18.json`、`metrics/verify_v218.py`、`metrics/v218-consistency-audit.json`、`metrics/v218-verify-hashes.log`、`metrics/apply_r41_overlay_v218.py`、`playback/engine-spec/R41-LEDGER-STRICT-RECOUNT-2026-12-28-v218.md`。父账本：`metrics/replica-metrics-v2.17.json`（不可变，sha256 `c932d3c0…`）。未修改任何 v2.17 文件，未改 public，未删除文件。

## 一、结论

1. **严格加权指数：11.80 / 100（v2.17 为 10.14，Δ +1.66）**。含部分分，是证据强度，不是完成度、不是通过率，不可签收。
2. **当前默认**：R40 合并版 `app.js` dc5121da（400,086B，05:12:42）；`app.css` 868f40f1（29,308B）、`index.html` cb6193d9（20,687B）、`server.mjs` 4035fee9（20,404B，05:17）；`colorlight.js` 705f9bad（32,265B）；新增 `audio-volume.js` 7673b6de、`audio-ui-sounds.js` b6b728db；`audio-voice.js` ba5b8f1c、`audio-game-music.js` d9be66b7、`mainmenu/options/options.js` ebb508e6 更新。
3. **硬门**：4 PASS / 0 FAIL / 18 NOT_RUN（PASS：D1、D4、D5、E6）。**叶**：6 PASS / 0 FAIL / 27 NOT_RUN（PASS：D1、D2、D3、D4、D5、E6）。
4. **可计分的新默认实测**：
   - D1 PASS，3.298949：6 次运行 trueDraw 7.273 / 7.080 / 7.073 / 6.991 / 7.019 / 7.201 ms，中位 7.0765 ms ≤ 33.3 ms；固定连续余量公式 33.3/(33.3+7.0765)=0.824737 × 权重 4。
   - D2 PASS 1.0：6 个可用运行，每个完整 6 s 窗口绘制 338–361 次（≥60）。
   - D3 PASS 1.0：activePaintRate 0.9961 / 0.9945 / 0.9971 / 0.9958 / 0.9890 / 0.9802，6/6 ≥ 50%（p90 paint 计时从未测量，沿历史口径）。
   - D4 PASS 5.0、D5 PASS 1.0：6 次 rAF p50、p90 均为 16.7 ms。
   - E6 PASS 0.5：verify-hashes 独立重跑 exit 0，evidence 159 + deliverables 3,295 = 3,454 条，0 bad / 0 missing / uncovered 0。
5. **未计分（NOT_RUN 0）**：C3（107/107 + ORDER 11/11 未在新默认重跑；v2.17 为 3.0）、C1（run29 未重跑；v2.17 为 3.265306）、C2（已跑门禁全 0 FAIL，但缺规则验收与静态检查，未过固定门槛）、A1/A6（只抓图未算 SSIM）、A2/A3/A4/A5/A7、B1–B6、E1a/E1b/E2/E3/E4/E5。**不是产品回退**。

## 二、计分所依据的新默认证据（全部核对过字节）

- **R41 门禁（05:28–05:58，快照 tmp/snap-default = public 副本，serve 哈希一致）**：`work/r41/gate/results/gate-summary.json`、`REPORT.md`。
  - r39 冒烟 36/36、r40 交互探针 13/13、音频浏览器冒烟 27/27、开关矩阵 18/18（各文件 checks 全部 ok，served snapshot app.js = dc5121da；零异常/零控制台错误/零 HTTP 错误）。
  - 单元：音频 37/37、时代条 16/16（failed 0）、资源条 14/14。
  - 18 帧抓图：ok=true，18 条记录，帧 = reference-cameras 前 18 个锚点 [1425, 1463, 1546, 1666, 1751, 1901, 2338, 2375, 6306, 6323, 6469, 6502, 6527, 6567, 6594, 6618, 6622, 7413]，stateSettled.frame == frame；657 请求 657 响应；18 张 PNG sha256 与 `work/r40/merge/results/capture-merge-default.json` 候选记录逐张相同（18/18）。**未算 SSIM**。
  - 实服：`results/live-hashes.json` ok，54420 的 app.js / app.css / index.html 200，served == disk（dc5121da / 868f40f1 / cb6193d9）。
  - 清单：`logs/verify-hashes.txt` exit 0；本账本独立重跑写入 `engine-spec/metrics/v218-verify-hashes.log`（exit 0；evidence 159、deliverables 3,295、checked 3,454、coverage 106,541、uncovered 0）。
- **R40 晋升后实服冒烟**：`work/r40/merge/results/r40-smoke-live-post2.json` 36/36（首次 post 35/36 是 server 白名单 404，05:17 修复后 36/36）。
- **性能 6 次可用运行（均 app.js dc5121da / css 868f40f1 / index cb6193d9 / headless=true / disableGpu=false，GPU 可用）**：
  - R41 门禁 A/B 新默认臂 4 次：`results/r41-gate-new-r1.json`、`r41-gate-new-r2.json`、`r41-gate2-new-r1.json`、`r41-gate2-new-r2.json`（45 s 墙钟；fps 59.11 / 59.09 / 58.51 / 58.86；trueDraw 7.273 / 7.080 / 7.073 / 6.991；activePaint 0.9961 / 0.9945 / 0.9971 / 0.9958；页面窗口 26.64 / 28.20 / 29.15 / 24.74 s）。
  - R40 合并候选 2 次：`work/r40/merge/results/merge-cand-r1.json`、`merge-cand-r2.json`（30 s 墙钟；fps 58.05 / 58.13；trueDraw 7.019 / 7.201；activePaint 0.9890 / 0.9802；页面窗口 14.27 / 14.12 s）。
  - 6 次 trueDraw 排序后第 3、4 位平均 = 7.0765 ms；6 次 rAF p50=p90=16.7 ms；activePaintRate 最低 0.9802；每完整 6 s 窗格最低 338 次、最高约 361 次。
  - 基线臂（0e12652b，仅对照不计分）4 次：fps 59.32 / 58.67 / 58.96 / 58.94，trueDraw 8.114 / 8.014 / 7.947 / 7.735（均值 7.953）；配对差 4/4 为负（均值 −0.848 ms），fps 配对差 −0.08（噪声内）。
  - 边界：无头 Chrome、共享机（负载 3.6–8.6）、每臂页面窗口被 rAF 停顿压缩到 24.7–37.2 s；FPS 只作相对比较；真机签章与 golden 未测。
- **R41 门禁未测、已按 NOT_RUN 记 0 的项目**（r41-gate-default 明确告知并写在其报告 §9）：C3 统一探针 107 项 / ORDER 11 项、run29 行为清单、rules 规则机检、独立静态检查、SSIM 与参考图对照。

## 三、判定规则（与 v2.17 同口径，无一处改门槛）

- 严格按 AGENTS §9：只计在当前默认（dc5121da 字节）上实测且满足叶门槛的证据；未在新默认重测一律 NOT_RUN 0；旧默认读数保留在各叶 boundary 与 v2.17 JSON，只作参考。
- 连续性延续：D1 用 33.3/(33.3+中位) 连续余量公式（v2.13 起同一公式，PASS 与 FAIL 均按实测比例给分）；D2 按「N≥5 个可用运行、每 6 s 窗口绘制 ≥60 次」判 PASS；D3 沿用只按 activePaintRate ≥50% 判分（p90 paint 计时从未测量，不是本轮新增口径）；E6 按两套清单全部哈希一致且 uncovered 0 判 PASS。
- 本轮两个由证据缺失导致的归 0，需明确不误读：
  - **C3**：v2.17 得 3.0 的两项（统一探针 107/107、ORDER 11/11）在 dc5121da 上未跑；R41 的 r40 交互探针 13 项、开关矩阵 18 项、r39 冒烟 36 项属于其他门禁（已读 checks 名称核实），不足以替代 → NOT_RUN 0。
  - **C1**：v2.17 的 32/49 部分分来自 run29 清单，新默认未跑 → NOT_RUN 0。
  - **C2**：按固定门槛文字（smoke、规则验收、专项检查、静态检查均 0 FAIL），smoke 36/36、专项检查与音频探针均全过，但规则验收与独立静态检查缺位 → 条件未满足；不改判 FAIL、也不计分，记 NOT_RUN 0。与 v2.17 不同，本轮 smoke 无任何 FAIL 记录（竞态已修）。
  - **A1/A6**：R41 只做了 18 帧抓图（成功且与 R40 合并候选逐张一致），没有与参考图的 SSIM 对照 → 未达「已测」条件，NOT_RUN 0，不沿用 v2.17 的 FAIL 读数。
  - **A2**：本轮无规则验收记录；源码目视 `TERRAIN_UV_MODE = new URLSearchParams(location.search).get('terrain') !== 'legacy'`（默认开，仅 ?terrain=legacy 关），与 v2.17 时 R34 rules 记录相反，但无门禁记录与增量证据，不足以计分；如实记 NOT_RUN 0 并在 measured 注明这是目视备注。
- 权重、公式、33 叶 / 22 硬门结构、全部叶 threshold 文本与 threshold_origin 均与 v2.17 相同（verify_v218 断言）。

## 四、与 v2.17 的差额明细

- 指数 10.135028 → 11.798949（+1.663921）。
- 增加：D4 +5.0、D1 +1.929227（1.369722→3.298949）、D5 +1.0。
- 减少：C1 −3.265306、C3 −3.0。
- 不变：D2 1.0、D3 1.0、E6 0.5；其余 25 叶两版均 NOT_RUN 0（其中 A1/A2/A6/C2 由 v2.17 的 FAIL 状态改为 NOT_RUN，分数仍 0）。
- 维度：画面 0.00/35、音频 0.00/25、行为 0.00/10（v2.17 6.27）、性能 11.30/15（v2.17 3.37）、验收与覆盖 0.50/15。
- 参考推演（不计分）：若在 dc5121da 上重跑 C3 与 run29 并保持 v2.17 结果，可回 3.0 + 3.265306 ≈ 18.06；若规则验收与静态检查也全过使 C2 通过，再加 2.0 ≈ 20.06；若 18 帧 SSIM 对照与统计页重拍仍不达线，A1/A6/A3 等仍为 0。

## 五、自检

- `python3 apply_r41_overlay_v218.py`：从 v2.17 重算，全部断言通过（源哈希、6 个默认文件、4 项门禁、3 份单元、抓图 18 帧与参考帧一致、与 R40 合并抓图 18/18 sha 相同、实服哈希、verify-hashes 文本、6 次性能运行哈希与数值、D1 中位与比例）。
- `python3 verify_v218.py`：371 项断言全部通过（exit 0），写入 `metrics/v218-consistency-audit.json`（含 v2.18 账本 sha256）。
- 旧文件未改：v2.17 JSON/verify/audit/hash log 时间戳仍为 12-27 07:02；本账本只新增 v2.18 系列文件。
- 叙述文字校对（06:38）：v2.18 的 5 个维度简介、性能三组简介、行为/画面统计/验收组简介、D4/D5 边界句（硬门计数）与 alert 中 A/B 表述已按新默认实测改写，不再残留旧默认的 10.81 ms / 83.4 ms / 8907e56c 等叙述；边界历史文本未动。改写后重跑 apply 与 verify_v218（371/371 通过），分数、状态、门槛不变，JSON sha256 变为 `10aa6e83…`。
- `replica-metrics-v2.18.json` 的 sources 登记表对 6 个哈希变化条目（app.js、server.mjs、两个清单、两篇 12-22 旧报告）做了刷新，并另有 4 条此前无哈希的条目补入；全部记在 `integrity.sources_refreshed`。

## 六、遗留与建议

1. dc5121da 上重跑 C3 统一探针 107 项 / ORDER 11 项、run29 行为清单、rules 规则验收、独立静态检查（补回行为维约 8.27 分，并使 C2 可判）。
2. 18 帧抓图与参考锚点的 SSIM 对照（A1/A6）；统计页 5 页重拍（A3/A4/A5）；动态层（A7）。
3. 音频实时非静音 / 事件对拍 / 听感签章（B1–B6、E2、E3）；全量 9,487 帧遍历与逐像素/连续播放（E1a/E1b/E4）；真机 GPU/多浏览器签章（D6）、golden 9/9（D7）；参考素材审计（E5）。
4. 账本仍属「进行中 · 不可签收」；本版未生成 dashboard。
