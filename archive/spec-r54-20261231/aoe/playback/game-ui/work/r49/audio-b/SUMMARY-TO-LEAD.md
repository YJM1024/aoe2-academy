# R49-audio-b 交办摘要（给 Lead）

**结论**：在新默认 `public/app.js` 0710984e…（424,551 B）上，五项音频离线证据叶按 R45 / v2.22 同阈值与权重重测完成。B2、B3a、B5a 达线（PASS，合计 3.5 分），B5b、B3b 未达线（FAIL，0 分）；全部数值与 R45（及 v2.13）逐项相等，四项逐字段深比较一致。

- **基线**：`public/app.js` sha256 `0710984e9dce0c5703478eaa67e9f3f78a562e2023ad2b6fee8c08f759fb0b0e`，424,551 B；实服 `http://127.0.0.1:54420/app.js` GET 200、424,551 B、同 sha256（三次脚本运行 + 00:46:39 复核；收尾仍一致）；`/audio/manifest.json` 200、189,012 B、sha256 `1196ca89…` 与磁盘一致。`public/` 459 文件逐一 sha256 快照 `results/r49-public-hashes.json`（00:46:06）；`app.css` 868f40f1…、`index.html` 68584084…、`audio-music.js` 7f28509e… 等除 app.js 外与 R45/R49 audio-rt 全等。
- **B2：PASS，ratio 1.0（1.5 分）**。324/324 WEM 从 `Base.pck`（sha256 534681f7… 与审计一致）按审计偏移读出并校验、用 r2168 vgmstream（sha256 `50628489…`，与 2026-12-22 记录一致）重解码：324/324 成功、324/324 非静音（RMS −51.33…−12.13 dBFS）；WAV sha256 324/324 与 `public/audio/sfx/` 一致、324/324 与 2026-12-22 解码记录一致（PCM 324/324）；4/4 首 BGM 存在且 sha256 与 round2 manifest 一致。
- **B3a：PASS，ratio 1.0（0.5 分）**。44/44 事件有候选、378 对、324 个不同 WEM；324/324 候选 WAV URL 实服返回 200 且字节 sha256 与 manifest 一致；无未解码候选。
- **B5a：PASS，ratio 1.0（1.5 分）**。四首 BGM 对参考录音重跑：lag −11.167 / +22.167 / +22.062 / −35.625 ms（最大 35.625 ≤ 40），NCC 0.4828 / 0.5748 / 0.4527 / 0.6207（最小 0.4527 ≥ 0.30），4/4 达线。
- **B5b：FAIL，ratio 0（0 分）**。能量解释 28.91%、下降 1.48 dB（四段 23.31 / 33.03 / 20.49 / 38.52%），仍低于 50% / 3 dB 门。
- **B3b：FAIL，ratio 0（0 分）**。在场一臂 23/44（与账本逐事件一致、mismatch 0；其中独占候选 ≥0.20 为 21/44），触发时刻一臂 0/44（账本 `trigger_time_verified`、`actual_playback_verified` 均 0 条）。
- **边界**：B5a/B5b 是「参考录音 ↔ 原版音乐文件」的模型测量，不依赖 app.js 字节，不是听感/触发同步/页面实播；B3b 未新增参考录音、未伪造触发时刻。B1/B4a/B4b/B6/E2/E3 不在本线任务内、未改其状态。未改 public、账本、`PROJECT-STATUS.md`、`.git`；未起 Chrome；未拟合。
- **产物（work/r49/audio-b/，共 464 KB）**：
  - `results/r49-offline-recheck.json`（135,549 B，sha256 `bc0fe0c48b17b1cdfcadec6c37f00ec93ffd612e57fce4b42c4651726bc48b3b`，B2/B3a + baseline）
  - `results/r49-presence-bgm-recheck.json`（13,165 B，sha256 `39b86425432eb4d3e0a568c13ff7684d8fac11941c0131a2674c70411231b7a1`，B3b）
  - `results/r49-bgm-bed-fit.json`（6,458 B，sha256 `c5a876019c55d1914fcc24aa09e19eb78d276ce6a5085029f7702f491e7867d4`，B5a/B5b）
  - `results/r49-public-hashes.json` + 两份当次快照（`…-20261228T164717Z.json` sha256 `4351b9f7…`、`…-20261228T164718Z.json` sha256 `258cb97d…`）
  - `scripts/recheck_offline.py`（052b30d5…）、`recheck_presence.py`（809f3a58…）、`recheck_bgm_bed_fit.py`（7b9b34dc…）、`r49baseline.py`（e62f2ee5…）；`logs/` 三份；`REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`。
  - 脚本逻辑沿用 R45，仅改输出路径/文件名/schema 并加 `baseline` 块（当次 app.js/实服/public 哈希与时间）。
- **清理**：已删 `tmp/vgm/vgmstream-cli`（5.74 MB，本地同 sha256 r2168 副本）与空 `tmp/`；未起 Chrome / 未占 `.chrome-lock`；未删除任何既有文件。
