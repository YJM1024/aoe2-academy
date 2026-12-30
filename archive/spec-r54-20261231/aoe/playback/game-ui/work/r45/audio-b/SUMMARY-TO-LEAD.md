# R45-audio-b 交办摘要（给 Lead）

**结论**：在 c377afee 默认的今日数据上，四项音频证据叶已重新实测并给出裁定建议。B2、B3a、B5a 三项达线（按原阈值 PASS，合计 3.5 分），B5b、B3b 两项未达线（FAIL，0 分）。B1、B4a、B4b、E2、E3 维持 NOT_RUN；B6 沿用 v2.20 的 PASS。本轮不改 public，账本是否计分与计在哪个默认由账本线按原文裁定。

- **B2：PASS，ratio 1.0（1.5 分）**。324/324 个候选 WEM 从游戏安装数据按审计偏移读出（WEM sha256 一致）、用同 sha256 的 vgmstream 重新解码，324/324 成功且非静音（RMS −51.33…−12.13 dBFS）；生成的 324 个 WAV 字节与 `public/audio/sfx/` 逐个一致（sha256 也 324/324 与 2026-12-22 解码记录一致）；4 首 BGM 文件存在且 sha256 与 manifest 一致。
- **B3a：PASS，ratio 1.0（0.5 分）**。live manifest 与磁盘一致；44/44 事件有候选、378 对、324 个 WEM；324 个候选 WAV URL 全部 200 且字节 sha256 与 manifest 一致；无未解码候选。
- **B3b：FAIL，ratio 0（0 分）**。在场一臂复算 23/44（与账本逐事件一致；其中 21/44 有独占候选 ≥0.20），触发时刻一臂 0/44（账本 `trigger_time_verified` 与 `actual_playback_verified` 均 0 条）。门槛是合取，未达。
- **B5a：PASS，ratio 1.0（1.5 分）**。四首配乐对参考录音重跑：lag −11.167 / +22.167 / +22.062 / −35.625 ms（最大 35.6 ≤ 40），NCC 0.4527–0.6207（最小 ≥ 0.30），4/4 达线。
- **B5b：FAIL，ratio 0（0 分）**。能量解释 28.91%、下降 1.48 dB（四段 20.5–38.5%），仍低于 50% / 3 dB 门。
- **B1、B4a、B4b：维持 NOT_RUN**。这三叶的阈值描述的对象在默认实现里不存在：默认路径只播 map 单段 FLAC、语音 WAV、界面音，不逐候选播 324 个 WAV（r44 v4 网络 `/audio/sfx/` 0），也不播 A–D 四首（`/audio-web/` 0，只在参考录音里出现）；且锁屏无 headed。R44 v3 的候选级 324/324 只能作候选级工程证据。需账本修订阈值口径，或先补默认路径功能缺口。
- **E2、E3：维持 NOT_RUN**。没有任何同时带画面与该时刻真实音轨的参考成片；参考短片无音轨；听感未签。**B6：沿用 PASS（无新证据，本轮未起 Chrome）**。

**关键文件**：`work/r45/audio-b/results/r45-offline-recheck.json`（B2/B3a，sha256 b433fd62…）、`r45-presence-bgm-recheck.json`（B3b 在场 + 4 BGM 离线电平）、`r45-bgm-bed-fit.json`（B5a/B5b，与 v2.13 数值逐项一致）、`REPORT.md`（逐叶口径对照、边界、缺口）、`scripts/recheck_offline.py|recheck_presence.py|recheck_bgm_bed_fit.py`。

**风险提示**：B5a/B5b 数值 = 参考录音与原版音乐文件的模型测量，不依赖 app.js 字节，历史值与本次一致不代表「当前页面实播已对拍」；是否计入当前默认请账本按原文裁定。B3a 的候选映射仍是候选不是真值（无触发归因）。

**未做**：未起 Chrome、未占 `.chrome-lock`、无候选代码、未改 public、未拟合；临时文件已按 CLEANUP-LOG 清理。
