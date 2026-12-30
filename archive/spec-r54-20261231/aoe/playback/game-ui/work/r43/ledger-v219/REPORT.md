# R43 指标账本 v2.19（R42 新默认 494cd0d5）— 执行报告（11:46 修订版：并重复测 N=5 + 11:33 音频晋升哈希钉刷新）

## 1. 结论

- 把严格加权指标账本从 v2.18（旧默认 dc5121da）重钉到 R42 合并晋升后的当前默认 app.js 494cd0d5（418,276B），产出 replica-metrics-v2.19.json。
- 11:22 修订后指数 **11.79 / 100**（v2.18 11.80，Δ −0.014）。10:43 初版为 10.67（当时仅 2 次可用运行）。变化来自默认换代后的同口径重计与样本量差异，不是能力变化、不是完成度、不是通过率。
- 版本沿革：10:43 初版 N=2，D2 记 NOT_RUN 0；11:11–11:18 独立 A/B 复测线 3 次有效运行落盘；11:22 并入后 N=5：D1 中位 8.7305→7.245 ms，D2 NOT_RUN 0→PASS 1.0，指数 10.67→11.79。门槛与权重未改。
- 硬门 4 PASS（G08 D1、G09 D4、G11 D5、G22 E6）/ 0 FAIL / 18 NOT_RUN；叶 6 PASS（D1–D5、E6）/ 0 FAIL / 27 NOT_RUN。不可签收。
- verify_v219.py 独立复核 **477/477 项通过**（11:46 修订后；11:22 版为 450/450），v219-consistency-audit.json 已写出。
- 逻辑台账改动单独记录在 logic_consistency_r42，不折合为数值叶分。
- 11:33 R43 音频线晋升后（见 §8）：默认音频三文件哈希钉已刷新，MUS-17 由「证据级」改记「已接入（默认开，未做运行期实测与听感签章）」，音频叶严格照规则仍全部 NOT_RUN 0，指数不变 11.79。

## 2. 当前默认（R42 晋升 09:48–09:52）哈希

| 文件 | SHA-256 | 字节 |
|---|---|---|
| public/app.js | 494cd0d57120b459af3a37ed10ee397c0f7a6f403044ff216eb4a2f5d191a8ef | 418276 |
| public/app.css | 868f40f1c0d7f4b9e770a0aa8fe4a923e070c1b0158c9c5c3eeea0ac5b3074a3 | 29308 |
| public/audio-music.js（R43 11:33） | 7f28509e9866c3427ee658752ffba6deb4ccd62a8801061353c2fc3cf97309f8 | 16073 |
| public/audio-game-music.js（R43 11:33，仅注释） | 82b0f20ed14edb54e9483550c8ae579a2d16c236d1aeff52aa53ad3b4ee0cdd3 | 23454 |
| public/audio-volume.js（R43 11:33，仅注释） | 599f8baf82ddbd82e84a3259f41e5857266c84bfa2850c9be964dd450751371d | 10781 |
| public/audio-ui-sounds.js / audio-voice.js | b6b728db… / ba5b8f1c…（未变） | 16747 / 21332 |
| public/index.html | 68584084ddc37b849bf687b752cf121672d6ed5a2c32d94fc95c3258e9dd245a | 21839 |
| public/colorcompose.js（新增） | 3f1904942b9e305ca88bd8b19da4e6f25f7a3803e6e65e5f0ffa61e8df15d856 | 15618 |
| public/colorlight.js | 8a22c920201ddb16a71c67c3925e6025a656be2220b73965a6d4a8a3be126d81 | 32653 |
| public/ui-fonts.js | 10f6f4ed3a24eed1c3977e101ae305bb2d841464002f1587bb6a781646f13d2b | 14378 |
| server.mjs | a3062f4e0c98d88ce8d9720f06d82abe373c5a8e1c09b1538a171c6830b2f81f | 20432 |
| 旧默认 app.js（备份） | d5f8f71ff869441d9f5de3d469024d8b34ecd1707f931d0e721b44680c04e4f7 | 408108 |

## 3. 计分口径（不改固定权重/公式/门槛）

- 权重 35/25/10/15/15、公式与 33 叶 / 22 硬门结构不变；无门槛改动（threshold_changes 空）。
- 只计在当前默认 494cd0d5 上实测的证据；v2.18 旧读数全部留在各叶 boundary 仅作参考（每叶都带标记）。
- 性能 5 次可用运行（均无头 Chrome GPU 可用、1920×1080，app.js/index/css/ui-fonts 哈希均等于 494cd0d5 默认，无 console error）：
  - R42 合并门禁 2 次：r42-merge-new-r1（45 s，trueDraw 10.247）、r42-merge-new-r2（45 s，7.214）；
  - 独立 A/B 复测线 3 次（work/r42/perf-recheck/results/，40 s 播放 + 10 s 稳态跳弃，交替配对）：r42-recheck-new-r1（7.245）、r42-recheck-new-r2（7.236）、r42-recheck-new-r3（8.028）；墙钟帧率 60.00 / 60.01 / 58.34 fps，页内时钟损失 3.2 / 1.9 / 2.9 ms，无睡眠事件、无 fatal。
- D1 PASS：5 次 trueDraw 10.247 / 7.214 / 7.245 / 7.236 / 8.028 ms，排序后中位 7.245 ms；连续余量分 33.3/(33.3+7.245)=0.821310×4=**3.285239**（10:43 初版 3.169127）。
- D2 **NOT_RUN 0→PASS 1.0**：v2.18 为 PASS 1.0；5 次可用运行逐 6 s 完整窗口绘制最低 317 / 339 / 360 / 360 / 326 次，均 ≥60，且 N=5 ≥ 5 → PASS。10:43 初版仅 2 次不满足样本量，按同一门槛记 NOT_RUN 0；门槛不放宽。
- D3 PASS 1.0：activePaintRate 0.9243 / 0.9912 / 0.9212 / 0.9187 / 0.9115 ≥ 0.50（5/5）。
- D4 PASS 5.0：rAF p50 五次均 16.7 ms。
- D5 PASS 1.0：rAF p90 16.8 / 16.7 / 16.7 / 16.7 / 16.7 ms，最大 16.8 ms ≤ 33.3。
- E6 PASS 0.5：清单独立复核 exit 0，evidence 159 条 + deliverables 3,296 条 = 3,455 条，0 bad / 0 missing / uncovered(non-work)=0。
- C2 **NOT_RUN 0**：R42 门禁已跑项全 0 FAIL（smoke 36/36、ctl 13/13、av 27/27、flags 18/18、hudfaces 9/9、terlayer 4/4、单元 16/35/14/37、18 帧抓图 18/18、实服冒烟 36/36），但固定门槛要求的规则验收与独立静态检查未在 494cd0d5 上重跑，不改判 PASS。
- C3 / C1 **NOT_RUN 0**：C3 统一交互探针 107 项与 ORDER 11 项、run29 行为清单未在 494cd0d5 上重跑。
- A1 / A6 **NOT_RUN 0**：R42 只做 18 帧抓图（相对 R41 默认逐帧像素差 0.23–1.06%、均值 0.59%、?r42alpha=0 时逐字节同），未与参考图做 SSIM 对照。其余叶未在新默认重测均 NOT_RUN 0。

## 4. 维度得分

| 维度 | v2.18 | v2.19（11:22 修订） | 说明 |
|---|---|---|---|
| 画面 | 0.00 | 0.00 | A1–A7 未做参考 SSIM 对照 |
| 音频 | 0.00 | 0.00 | 未测实时/听感/事件对拍（冒烟与单元只覆盖链路不计分） |
| 状态与交互 | 0.00 | 0.00 | C1/C2/C3 均缺完整门槛证据 |
| 性能 | 11.30 | 11.29 (75.2%) | D1 3.285239 + D2 1.0 + D3 1.0 + D4 5.0 + D5 1.0 |
| 验收与覆盖 | 0.50 | 0.50 | E6 0.5 |
| 合计 | 11.80 | **11.79** | Δ −0.014（−0.013710） |

10:43 初版对照：合计 10.67（性能 10.17、验收 0.50），D1 3.169127、D2 NOT_RUN 0。

## 5. 逻辑台账更新（单独记录，不折合数值叶）

| 规则 | R41 台账 | R42 变动 |
|---|---|---|
| SP-17 队伍色 alpha | CONFLICT | 已接入（默认开，?r42alpha=0 回退）；未做逐像素精确对比，部分 |
| HUD-F-10-03 早期文明时代名 | 缺失 | 已接入（默认开，?ageera=0 回退） |
| HUD-F-10-04 盾牌材质 | 缺失 | 仍缺（边界保留） |
| TER-16 / TER-18 地形图层类型 | 缺失 | 全量完成（默认开，?terlayer=0 回退） |
| COL-01 / TER-01 统一合成候选 | CONFLICT | 仍 CONFLICT（默认关闭，?compose=1 才开；未证输入保持关闭） |
| COL-22 19 套色彩预设 | 19 套预设 | 0 差异（证据级，未改默认） |
| MUS-17 | 证据/部分 | **11:33 起已接入**（Exp1 float32 内点求值 + 原版 dB 对数换算，默认开；边界：未做运行期实测与听感签章，B 类叶仍计 0） |
| MUS-20、VOI-04 | 证据/部分 | 只有证据未接默认，计 0（不变） |
| CTL-07/10/11 | 未接入 | 未变 |

R41 台账基线：351 条 = ALIGNED 91 + ABSENT 79 + PARTIAL 130 + UNPROVEN 40 + OPTIN 9 + CONFLICT 2。R42 尚未产出逐条逻辑验收新报告，当前记录只表达四条线改动对 R41 台账的影响，不声称完成逻辑验收。

## 6. 未完成 / 后续

- 494cd0d5 上规则验收、独立静态检查、C3 107/ORDER 11、run29 清单重跑。
- 与参考图的 SSIM 对照（A1/A6/A3/A4/A5/A7）；全量 9,487 帧遍历 E1a/E1b/E4；音频实时/听感/事件/音画全链（B1–B6、E2、E3）；D6 真机签章、D7 golden 9/9；E5 参考素材审计。
- R42 逐条逻辑验收报告。
- 性能 N≥5 已于 11:22 补齐（合并 2 + 复测 3）；D2 已重评 PASS。真机 GPU/多浏览器签章（D6）与 golden（D7）仍缺。

## 7. 设备 / 来源

- 计分证据来自 R42 合并报告已保存结果（game-ui/work/r42/merge/results/）、独立复测线结果（game-ui/work/r42/perf-recheck/results/ 与 REPORT.md、bench-ab-summary.json）与清单复核日志；本线未开 Chrome、未启动游戏、未改 public。
- 哈希清单复核日志 engine-spec/metrics/v219-verify-hashes.log（11:46 重跑，exit 0；11:33 音频晋升后 coverage files 110,914）。
- 证据清单 159 条 / 交付物清单 3,296 条；sources 注册 311 条（初版 290 条；11:22 版 298 条；11:46 版再加 R43 音频晋升 13 个来源：PROMOTION.md、MERGE.md、audio-exp1/REPORT.md 与 10 个门禁结果 JSON）。
- 输出：replica-metrics-v2.19.json、verify_v219.py、v219-consistency-audit.json、v219-verify-hashes.log、apply_r43_overlay_v219.py（均位于 playback/engine-spec/metrics/，副本在 results/ 与 scripts/）。

## 8. 11:46 修订：R43 音频线晋升（11:33）后的哈希钉刷新与逻辑台账

- 触发：11:33 R43 音频线晋升（work/r43/merge-audio/PROMOTION.md）改了三个默认文件——public/audio-music.js 7f28509e9866c342…（16,073B）、audio-game-music.js 82b0f20ed14e…（23,454B，仅注释）、audio-volume.js 599f8baf82dd…（10,781B，仅注释）；其余文件（app.js 494cd0d5、index.html 68584084、colorcompose.js 3f190494、colorlight.js 8a22c920、app.css 868f40f1、server.mjs a3062f4e、其余音频模块）均未变。
- 现象：11:22 版 verify_v219.py 得 447/450，失败 3 条——default audio-game-music.js / audio-volume.js 哈希与 sources registry hashes valid（两个清单的 sha 与新字节不符）。
- 修改（只动 v2.19 账本相关文件与 work/r43/ledger-v219）：
  1. 常量：新增 AUDIO_MUSIC=7f28509e…、旧值 AUDIO_MUSIC_PRE_R43=4cc450e9…；AUDIOGM d9be66b7→82b0f20e，AUDIOVOL 7673b6de→599f8baf。默认哈希断言清单加 audio-music.js（11 个 → 12 个文件为当前默认哈希），字节 22773→23454、10688→10781，新增 audio-music 16073。
  2. production_default：新增 audio_music_js_sha256/bytes；audio_game_music / audio_volume 换新哈希与字节；rollback 字段不涉及音频。freshness：新增 current_audio_music_sha256（7f28509e…、16073B、短哈希）、current_audio_game_music_sha256、current_audio_volume_sha256、audio_default_refreshed_at「2026-12-28 11:33 Asia/Shanghai」、audio_default_refresh_note（说明 R42 门禁/性能证据所测字节含旧音频文件，变化只在音量链路内点、默认 100/100 增益逐字段相同、18 帧抓图逐字节同，已由 R43 合并门禁复核）；app.js 相关 freshness 字段不变。snapshot current 的 note 同步写明音频三文件 11:33 刷新。
  3. 清单哈希：重跑 node game-ui/scripts/verify-hashes.mjs（11:46）写回 v219-verify-hashes.log：evidence 159 条、deliverables 3,296 条、合计 3,455 条 0 bad / 0 missing、coverage files=110914、uncovered 0、exit=0。integrity.hash_manifest_refresh 与 freshness.r42_hash_manifests 的 log_sha256、sha256sums_sha256（29eb27d3…）、deliverables_sha256（fa1ec78d…）更新；新增 previous_manifests_v219_1124 记录旧值 02c0bb5b… / eecf4b38… 与 coverage 110660。sources 注册表 311 条（新增 13 个 R43 来源），并刷新两个清单条目哈希；sources_refreshed 记录 4 条（两清单 + app.js + server.mjs，后两者是相对 v2.18 的基线刷新）。
  4. 逻辑台账：logic_consistency_r42.updates 的「MUS-17 / MUS-20 / VOI-04」拆为两条：MUS-17「证据级（R41；R42 只有证据未接默认）」→「已接入（R43 音频线晋升 11:33：Exp1 float32 内点求值 + 原版 dB 对数换算，默认开；audio-music.js 7f28509e）」，boundary 保留「未做运行期实测（实时非静音/事件对拍）与听感签章，B 类数值叶仍计 0」；MUS-20 / VOI-04 保持「只有证据未接默认，计 0」。新增 r43_audio_note。
  5. revision_notes 追加 11:45:05 一条（版本仍 v2.19），写明 11:33 晋升的三文件新哈希/字节、未变文件清单、刷新哈希钉与重跑清单/校验、MUS-17 变化与边界、音频叶仍 0、指数不变 11.79。warnings 增加 R43_AUDIO_PROMOTION_1133_HASH_PIN_REFRESHED_MUS17_LOGGED_AUDIO_LEAVES_STILL_NOT_RUN。
- 音频叶逐条按原规则核对（不放宽）：
  - B1（4）需默认路径 AudioContext 真实输出 324/324 候选非静音；B4a（4）4/4 BGM 实时非静音；B4b（5）378 对实时非静音；B6（3）真实 AudioContext 输出非静音且时间推进——R43 门禁的音频浏览器冒烟 27/27 只验证音量选项、滑块、RTPC 记录与曲线 dB（无实时非静音采样），仍 NOT_RUN 0。
  - B2（1.5）/ B3a（0.5）离线工程证据在 v2.18 为 PASS，但 v2.19 只认新默认字节上的实测，本轮未重跑 → 仍 NOT_RUN 0。
  - B3b（4）需 44/44 事件独占波形在场 NCC≥0.20 且触发时刻验证；B5a（1.5）需 4/4 首 |lag|≤40 ms 且 NCC≥0.30；B5b（1.5）需能量下降≥3 dB 且标签能量解释≥50%——均未在新默认重测 → NOT_RUN 0。
  - E2（音画全链）、E3（签收合取门）、E5（参考素材）未测；E6 已 PASS 0.5（清单 3,455 条 exit 0，已把实服核对更新为 13 文件一致）。
  - 结论：音频维度 0.00/25 不变，指数 11.79 不变；MUS-17 接入是逻辑台账结论，不折合为数值叶分。
- 本轮 R43 证据（来自 work/r43/merge-audio/results/）：音频冒烟 27/27、冒烟 36/36、flags 18/18、实服冒烟 36/36、单元 Exp1 72/72、音频单元适配版 37/37、时代条 16/16、计数 14/14、实服 13 文件哈希一致、18 帧抓图与晋升前逐字节同（byteIdenticalFrames 18）；PROMOTION.md、MERGE.md、work/r43/audio-exp1/REPORT.md 已登记为来源。
- 复核：verify_v219.py 477/477 通过（exit 0），v219-consistency-audit.json 更新为 11:46 版本；11:22 版本文件保留在 backup-1124/。未开 Chrome、未启动游戏、未改 public。
- 清理：本轮无新增临时文件（只用既有备份目录与正式文件）。
