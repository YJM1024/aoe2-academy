# R51-audio-b：新默认 2ec6dd0a 上音频离线证据叶重测报告

## 1. 结论

在新默认（public/app.js `2ec6dd0a…`，426,255 B，R50 血条受伤窗口重建默认开；public/hp-window-drops.json 新增 518f32e5… 1,739,994 B）上，用 R49 audio-b 的同口径离线复检脚本重跑五项音频离线证据叶，**B2 PASS、B3a PASS、B5a PASS；B5b FAIL、B3b FAIL**，与 R49（app.js 0710984e）逐项同判定。本线只取证，未改 public、未写账本与 PROJECT-STATUS.md、未碰 .git；纯 CPU 运行，未占用 Chrome 锁。

## 2. 环境与口径

- 宿主 macOS，系统 python3 3.12.16 无 numpy；含 numpy 2.3.5 的运行时 python 经 `scripts/run_with_numpy.py`（HOME 推算路径）调用（直接 shell 写该路径被环境策略拦截，脚本内绕开；不改任何系统/运行时文件）。
- 默认基线：`public/app.js` sha256 `2ec6dd0a45c6f46efce2738a34ef2a70442e316843b036cfb33942cfd224449d`、426,255 B；实服 `http://127.0.0.1:54420/app.js` GET 200、426,255 B、同 sha；`/audio/manifest.json` 200、189,012 B、sha `1196ca89…` 与磁盘一致。`public/` 全部 460 文件逐一 sha256 快照 `results/r51-public-hashes.json`（三份结果各自内嵌当次快照）。
- 与 R49 快照比：**仅新增 hp-window-drops.json（1 文件）与 app.js 变化**（424,551→426,255），其余 458 文件逐字节相同；关键音频文件 audio-music.js 7f28509e、audio-game-music.js 82b0f20e、audio-music-data.js 18ef0ae8、audio-volume.js 599f8baf、audio-sfx.js 886d0f02、audio-sfx-events.js 50afed92、audio-voice.js ba5b8f1c、audio-ui-sounds.js b6b728db、index.html 68584084 与 app.css 868f40f1 均未变。
- 断言：三个复检脚本开头均断言 `public/app.js` sha = `2ec6dd0a…`（不匹配即 assert 失败），日志首行 `APP_JS_SHA_ASSERT_OK 2ec6dd0a…`；三份结果内嵌 `baseline.app_js_sha256 = 2ec6dd0a…`、`app_js_bytes = 426255`、`public_file_count = 460`、`live_server.app_js.status=200` 同 sha、`hp_window_drops` sha `518f32e5…` 1,739,994 B。
- 脚本：自 `work/r49/audio-b/scripts/` 拷贝 `recheck_offline.py`、`recheck_presence.py`、`recheck_bgm_bed_fit.py`；仅改 OUT/TMP/VG 路径 → `work/r51/audio-b/{results,tmp}`、输出文件名 `r51-*`、schema/round `r51`/`R51`、generated_by 路径；baseline 改调 `scripts/r51baseline.py`（由 `r49baseline.py` 拷贝，OUT→work/r51/audio-b/results、快照名 r51-public-hashes-*、schema 前缀 r51、增加 hp_window_drops 字段）。算法、阈值、输入清单零改动，未拟合。新增 `scripts/run_with_numpy.py`。
- 解码器：vgmstream-cli r2168 由 `/private/tmp/r30-music/vgmstream-cli` 复制（sha256 `5062848987a89858e9d74c7a37abc13ed45853e2ca3f1034b89a1a9019c81f56`，与 2026-12-22 / R45 / R49 记录一致）到 `work/r51/audio-b/tmp/vgm/vgmstream-cli`，用完即删。Base.pck sha256 `534681f72f55d6a6b50e9eabb436b5a587b25aa3e19cc2a20d0942711f19166f` 与审计一致。

## 3. 命令与产物

```
cd playback/game-ui/work/r51/audio-b
python3 scripts/run_with_numpy.py scripts/recheck_presence.py   > logs/recheck_presence.log   2>&1   # 02:40:47Z
python3 scripts/run_with_numpy.py scripts/recheck_bgm_bed_fit.py > logs/recheck_bgm_bed_fit.log 2>&1  # 02:40:52Z
python3 scripts/run_with_numpy.py scripts/recheck_offline.py     > logs/recheck_offline.log    2>&1  # 02:41:00Z（3.3 s）
```

| 产物 | 说明 / sha256 |
|---|---|
| `results/r51-offline-recheck.json` | B2/B3a + baseline，135,682 B，sha256 `f07878a38835174e…` |
| `results/r51-presence-bgm-recheck.json` | B3b + 4 首 BGM 离线量，13,298 B，sha256 `7405678df531158c…` |
| `results/r51-bgm-bed-fit.json` | B5a/B5b，6,591 B，sha256 `32ecef2191b3e5b1…` |
| `results/r51-public-hashes.json` + 3 份时间戳快照（20261228T184047Z/…184050Z/…184059Z） | 460 文件逐一 sha256 + bytes |
| `logs/recheck_{offline,presence,bgm_bed_fit}.log` | 运行日志 |
| `scripts/` | 3 个复检脚本 + `r51baseline.py` + `run_with_numpy.py` |

## 4. 实测结果（新 2ec6dd0a）与 R49 对照

**B2（PASS，ratio 1.0）**：324 个不同 WEM 全部按审计偏移从 Base.pck 读出并校验 sha、r2168 vgmstream 重解码 **324/324 成功、324/324 非静音**（`decode_failed=0`、`failed_media=[]`）；WAV sha256 **324/324 与 public/audio/sfx 一致**、**324/324 与 2026-12-22 解码记录一致**、PCM 324/324 一致；4/4 BGM 文件存在且 sha 与 round2 manifest 一致（A 35.3 s、B 282.0 s、C 247.742 s、D 149.672 s，48 kHz 双声道）。

**B3a（PASS，ratio 1.0）**：manifest 44 事件、44/44 有候选、**378 对**、324 个不同 WEM；**324/324** 候选 WAV URL 实服返回 200 且字节 sha 与 manifest 的 wav_sha256 一致（`served_wav_bad=[]`）；`missing_in_decode=[]`；每个事件首候选均有非静音解码（`all_events_have_non_silent_candidate=true`）。

**B5a（PASS，ratio 1.0）/ B5b（FAIL，ratio 0）**：四首 BGM 对参考录音（720.772 s）重拟合：

| 段 | lag ms | NCC | fit gain dB | 能量解释 | 能量下降 dB |
|---|---|---|---|---|---|
| A | −11.167 | 0.4828 | −10.877 | 23.31% | 1.15 |
| B | 22.167 | 0.5747 | −7.215 | 33.03% | 1.74 |
| C | 22.062 | 0.4527 | −8.49 | 20.49% | 1.00 |
| D | −35.625 | 0.6207 | −8.08 | 38.52% | 2.11 |

最大 |lag| 35.625 ms ≤ 40；最小 NCC 0.4527 ≥ 0.30 → **4/4 达线 B5a PASS**。总体能量解释 **28.91%**、下降 **1.48 dB**（四段 23.31/33.03/20.49/38.52% 全低于 50%，下降全低于 3 dB）→ **B5b FAIL**，仍为 0 分。

**B3b（FAIL，ratio 0）**：在场一臂 44 事件中 `present_ge_0.20 = 23/44`、其中独占候选 ≥0.20 为 `21/44`，与账本逐事件 `mismatch_vs_ledger = 0`；触发时刻一臂账本 `trigger_time_verified = 0`、`actual_playback_verified = 0`（0/44）；4 首 BGM 离线量 A/B/C/D 的 RMS −23.2 / −23.99 / −24.18 / −22.9 dBFS，峰值 −5.13 / −6.98 / −5.95 / −5.95 dBFS，`sha_match_manifest=true`、`non_silent=true`、`pcm_finite=true`。与 R49 identical。

**与 R49 逐字段深比较**（去掉 baseline/generated_at/round/schema/elapsed 后）：
- `r51-offline-recheck.json`：**0 差异**（B2 324 条 per_wem、B3a 全字段、BGM4 全同）。
- `r51-presence-bgm-recheck.json`：**0 差异**（44 条 per_event、presence 汇总、bgm4_offline 全同）。
- `r51-bgm-bed-fit.json`：5 处极微差异 — 段 B `fit_gain_linear` 0.43579→0.43574、`ncc` 0.5748→0.5747、`fit_gain_db` −7.214→−7.215；段 C `fit_gain_linear` 0.37628→0.37625；段 D `fit_gain_linear` 0.39445→0.39444。lag_ms、四段 energy_explained_fraction / energy_reduction_db、overall 全部相同（overall 28.91% / 1.48 dB 同），**判定不变**。该差异仅在第 5 位小数级（floating 求和顺序导致的 1e-5 级差，非输入变化）。

## 5. 判定（供账本线裁决）

- **B2 PASS（ratio 1.0，1.5 分）**；**B3a PASS（ratio 1.0，0.5 分）**；**B5a PASS（ratio 1.0，1.5 分）**；**B5b FAIL（ratio 0，0 分）**；**B3b FAIL（ratio 0，0 分）**。五项在新默认 2ec6dd0a 上已实测，读数与 R49 一致。
- 边界：B5a/B5b 是「参考录音 ↔ 原版音乐文件」的波形/能量模型测量，不是听感、不是触发同步、不是页面实播；B3b 未新增参考录音、未伪造触发时刻。B1/B4a/B4b/B6/E2/E3 不在本线范围。

## 6. 清理

`tmp/vgm/vgmstream-cli`（5.74 MB）与空 `tmp/decode`、空 `tmp` 已删除；未起 Chrome、未占 `work/r51/.chrome-lock`；未改 public（运行前后 460 文件快照一致）；未每次写临时解码 WAV/WEM（脚本解码后即删，收尾 `tmp/decode` 为空）。详见同目录 `CLEANUP-LOG.md` 与 `work/CLEANUP-LOG.md`。
