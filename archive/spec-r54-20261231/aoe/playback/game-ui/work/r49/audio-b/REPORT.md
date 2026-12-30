# R49-audio-b 报告：音频离线证据叶在新默认 0710984e 上的重测

日期：2026-12-29 00:45–00:47 CST。工作目录：`playback/game-ui/work/r49/audio-b/`。
性质：纯离线 / 文件级 / 本地实服 HTTP 只读复核；未启动 Chrome、未占用 `.chrome-lock`、未改 `public/`、未写账本或 `PROJECT-STATUS.md`、未碰 `.git`、未启动原版游戏 / Capture Age、未拟合任何参数、未新增候选代码。

## 1. 基线（三份结果 JSON 各自内嵌 `baseline` 块，顶层有 `round`/`schema`）

- 默认 `public/app.js`：sha256 `0710984e9dce0c5703478eaa67e9f3f78a562e2023ad2b6fee8c08f759fb0b0e`，424,551 B，mtime 2026-12-28 23:21:03。
- 实服 `http://127.0.0.1:54420/app.js`：GET 200，424,551 B，sha256 与磁盘默认逐字节一致（每次脚本运行与收尾 00:46:39 复核两次）。
- 实服 `/audio/manifest.json`：200，189,012 B，sha256 `1196ca890199286c14fd6436b8471fde28520bc204f0455b5ca6279a246d9022`，与磁盘一致。
- `public/` 全部 459 个文件逐一 sha256 + bytes 快照：`results/r49-public-hashes.json`（00:46:06，sha256 `6e1a09b8…`），三份结果各自内嵌当次快照（`results/r49-public-hashes-20261228T164717Z.json`、`…164718Z.json`）。关键文件：`app.css` 868f40f1…（29,308 B）、`index.html` 68584084…（21,839 B）、`audio-music.js` 7f28509e…（16,073 B）、`audio-game-music.js` 82b0f20e…、`audio-volume.js` 599f8baf…、`audio-sfx.js` 886d0f02…、`audio-sfx-events.js` 50afed92…、`audio-voice.js` ba5b8f1c…、`audio-ui-sounds.js` b6b728db…；与 R49 audio-rt 开工前 10 文件哈希全等，与 R45 报告的旧值除 `app.js` 外逐项一致。
- 输入未变：`Base.pck` sha256 `534681f72f55…`（与审计一致）；`w4-decode-results.json`、`global-matches-8k.json`、`w4-44-events-ledger.json`、round2 四首 BGM 与参考录音均只读使用。
- vgmstream：直接从 R45 记录同 sha256 的本地留存 `/private/tmp/r30-music/vgmstream-cli`（r2168）复制到本线 `tmp/vgm/`，sha256 `5062848987a89858e9d74c7a37abc13ed45853e2ca3f1034b89a1a9019c81f56`（与 2026-12-22 记录一致）；用毕已删（见 `CLEANUP-LOG.md`）。

## 2. 每叶实测（三份结果：`results/r49-*.json`）

### B2 / B3a — `scripts/recheck_offline.py` → `results/r49-offline-recheck.json`（00:47:17，sha256 `bc0fe0c4…`，135,549 B）

- **B2**：324 个不同 WEM，按审计偏移从 `Base.pck` 读出并校验 WEM sha256；vgmstream r2168 逐个解码 324/324 成功、失败 0；非静音 324/324（RMS −51.33…−12.13 dBFS），采样率 16000/22050/44100/48000，单声道。生成 WAV 的 sha256 324/324 与 `public/audio/sfx/` 一致、324/324 与 2026-12-22 解码记录一致（PCM sha256 也 324/324 一致）。4 首 BGM 存在且 sha256 与 round2 manifest 一致（4/4）。
  - **建议：PASS，ratio 1.0，1.5 分。**
- **B3a**：manifest 44/44 事件各 ≥1 候选，378 个候选对，324 个不同 WEM；324/324 个候选 WAV URL 由实服 `http://127.0.0.1:54420/audio/sfx/<mid>.wav` 返回 200 且字节 sha256 与 manifest `wav_sha256` 一致；`missing_in_decode` 为空；44/44 事件有非静音候选。
  - **建议：PASS，ratio 1.0，0.5 分。**

### B5a / B5b — `scripts/recheck_bgm_bed_fit.py` → `results/r49-bgm-bed-fit.json`（00:47:18，sha256 `c5a87601…`，6,458 B）

同一算法、同一批输入（参考录音 720.772 s 48 kHz 立体声 + 四首 BGM WAV），四段 6.0–41.3 / 41.3–323.3 / 323.3–571.1 / 571.1–720.772 s：

| 段 | lag ms | NCC | 拟合增益 dB | 能量解释 | 残差 dBFS |
|---|---|---|---|---|---|
| A | −11.167 | 0.4828 | −10.877 | 23.31% | −29.40 |
| B | +22.167 | 0.5748 | −7.214 | 33.03% | −28.96 |
| C | +22.062 | 0.4527 | −8.490 | 20.49% | −27.96 |
| D | −35.625 | 0.6207 | −8.080 | 38.52% | −30.10 |

整体：参考 RMS −27.32 dBFS，残差 −28.80 dBFS，能量解释 28.91%，能量下降 1.48 dB；0–6 s 无确认 BGM。四段逐字段与 R45（及 v2.13）数值完全相等（`segments`/`overall` 深比较为 true）。

- **B5a**：4/4 达线（|lag| 最大 35.625 ms ≤ 40，NCC 最小 0.4527 ≥ 0.30）→ **PASS，ratio 1.0，1.5 分**。
- **B5b**：FAIL（28.91% < 50%，1.48 dB < 3 dB）→ **ratio 0，0 分**。
- 边界：这是「参考录音 ↔ 恢复出的原版音乐文件」的波形/能量模型测量，不依赖 `app.js` 字节，不是听感、不是触发同步、不是当前页面实播；本次仅证明在新默认同一时间点复算数值一致。

### B3b — `scripts/recheck_presence.py` → `results/r49-presence-bgm-recheck.json`（00:47:18，sha256 `39b86425…`，13,165 B）

- 在场一臂：逐事件取候选模板最大分，≥0.20 的事件 23/44，与账本标志逐事件一致（mismatch 0）；其中有独占候选（不与其它事件共享）且 ≥0.20 的 21/44。
- 触发时刻一臂：账本 `trigger_time_verified=true` 0/44，`actual_playback_verified=true` 0/44。
- 4 首 BGM 离线电平（同文件 `bgm4_offline`，sha 与 manifest 一致、非静音）与 R45 相同：A −23.20 / B −23.99 / C −24.18 / D −22.90 dBFS。
- **建议：FAIL，ratio 0，0 分**（门槛为合取：44/44 同时满足在场与触发时刻；在场最高 21/44、触发时刻 0/44）。

## 3. 裁定建议汇总（按 v2.22 同阈值与权重）

| 叶 | 新默认实测 | 建议 | ratio | 权重分 |
|---|---|---|---|---|
| B2 | 324/324 解码、324/324 非静音、324/324 WAV 与 public 及解码记录一致 | PASS | 1.0 | 1.5 |
| B3a | 44/44 事件有候选、378 对、324 WEM、324/324 URL 200 且 sha 一致 | PASS | 1.0 | 0.5 |
| B5a | 4/4 lag/NCC 达线 | PASS | 1.0 | 1.5 |
| B5b | 28.91% / 1.48 dB | FAIL | 0 | 0 |
| B3b | 在场 23/44（独占 21/44），触发时刻 0/44 | FAIL | 0 | 0 |
| 合计 | — | — | — | **3.5 / 3.5 可得分** |

未涉及 / 不做：B1、B4a、B4b、B6、E2、E3（本线任务不含，不改其状态）；不改账本，由账本线按原文裁定是否计入 v2.23。

## 4. 与 R45 的差异

脚本逻辑未改：`recheck_offline.py`（R45 829a34da… → R49 052b30d5…）、`recheck_presence.py`（d56ac6ba… → 809f3a58…）、`recheck_bgm_bed_fit.py`（55aea3f8… → 7b9b34dc…）仅改输出目录/文件名、schema/round 标签，并新增 `scripts/r49baseline.py` 在三份 JSON 的 `baseline` 块记录当次默认哈希与实服哈希。全部数值与 R45 逐项相等。

## 5. 自测与复现

- 运行：`/Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/bin/python scripts/recheck_offline.py`（约 3.0–4.1 s）、`… recheck_presence.py`（约 0.5 s）、`… recheck_bgm_bed_fit.py`（约 1.2–1.3 s）。日志在 `logs/`。
- 自检：三份 JSON 的 `baseline.app_js_sha256` = 0710984e…、`app_js_bytes` = 424551、`live_server.app_js.sha256` 同；`public_key_files` 三份逐键一致（仅指向各自的当次快照文件）；`B2`/`B3a`/`presence.per_event`/`bgm4_offline`/`segments`/`overall` 与 R45 结果深比较全等。
- 未起 Chrome（未占 `.chrome-lock`）；无候选代码；无 public 写入。

## 6. 清理

见 `CLEANUP-LOG.md`：删除 `tmp/vgm/vgmstream-cli`（5.74 MB，来自本地同 sha256 的 r2168 副本）、空 `tmp/decode`、空 `tmp/`；本线目录 464 KB，仅保留 `scripts/`、`results/`、`logs/`、三份 md 与 `CLEANUP-LOG.md`。
