# r50-hpbar-geometry 清理记录（2026-12-29）

- 本线未启动 Chrome、未创建临时目录与用户配置，无缓存目录需回收。
- 删除 4 个自查中间输出（offsets_100_108.txt、writers_rect.txt、ref_geometry_measure.txt、fill_rule_check.txt）：空扫描或与保留的 fill_rule_compare.json 重复的草稿。详表已追加至 `work/CLEANUP-LOG.md` 同名条目。
- 保留 REPORT.md、SUMMARY-TO-LEAD.md、evidence/（5）、results/（4）、logs/（2）、scripts/（1）。总占用约 60 KB。

## 2026-12-29 02:00 · r50-hpwin-merge 收尾清理

- 目录 `work/r50/hpwin-merge/`。删除临时 profile/cache：两次对齐运行的 `tmp/profile-align-*`、`tmp/cache-align-*`（约 48 MB + 206 MB，由运行脚本自行删除并记入 `results/e1b/cleanup.json`）；探针与门禁产生的 `tmp/chrome-r30/`（11 个 profile，约 227 MB，已删）。
- 删除作废的第一次对齐结果 `results/e1b-aborted-r46table/`（约 9 MB，当时用的是被证明不完整的 R46 掉落表，结论无效）与 `scripts/__pycache__/`。
- 保留：`REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`、`cand/`（候选快照与基线）、`scripts/`、`results/`（规则/表校验/门禁/探针/对齐结果）、`shots/`（探针截图 18 张）、`logs/`、`patches.diff`。
- 未改 `public/`（`app.js` 仍为 `0710984e…`）、未碰 `.git`、未写账本与 `PROJECT-STATUS.md`。锁 `work/r50/.chrome-lock` 已释放，无残留进程。

## 2026-12-29 02:34 · r51-visual 收尾清理

- 目录 `playback/game-ui/work/r51/visual/`。删除 A1/A6/A7 抓拍的一次性 Chrome 用户配置 `tmp/chrome`（45,656 KB）；删除 A5 字形探针与 A4/A5 统计页抓拍的一次性 profile `tmp/chrome-prof-kinds-…`（144,692 KB）、`tmp/chrome-prof-stats1-…`（145,124 KB）；合计 335,472 KB（约 328 MB），`logs/cleanup-sizes.txt` 记删前 `du -sk`。
- A3 抓拍的一次性 profile（152,421,749 B）由脚本自删，报告 `results/capture-r51-a3.json` cleanup.profile.deleted=true、tmp_empty=true；`tmp/` 现为空目录。`/tmp/r51vis-crop`（差异定位裁剪，非证据）已删除。
- 保留：`REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`、`snapshot/`（冻结快照 278 MB）、`shots/`（77 MB）、`results/`（104 MB，含热图）、`scripts/`、`logs/`、`server/scene-reader.mjs`、两个私有服务器脚本。
- 未删除任何报告、脚本、截图、证据与快照；未改 `playback/game-ui/public/`、`.git`、账本、`PROJECT-STATUS.md`。共享锁 `work/r51/.chrome-lock` 两段（allvis 02:15:29–02:16:33；a3only 02:33:03–02:33:14）后已释放，本线不再申请。

## 2026-12-29 02:33–02:35 · r51-audio-rt 收尾清理

- 本线工作目录 `work/r51/audio-rt/`；运行目录暂无新建其他临时文件。
- 临时 Chrome 用户配置 `tmp/runtime-r51-42193-1798482754601`（一次 `node scripts/rt_probe_v4.mjs --out r51rt-runtime` 运行产生，profile/cache）由探针 `close()` 在运行结束时删除；收尾实测 `tmp/` 为空目录并已移除该空目录。Chrome pid 54376 已退出，`pgrep` 复核无本线残留；私有快照服务器（node 子进程）随探针 finally 关闭，无残留。
- 共享锁 `work/r51/.chrome-lock`：本线 attempt 1–221 busy，第 222 次 18:32:34.287Z 取得，18:33:01.508Z 释放（持锁 27.2 s）；现 owner=r51-tour pid 51904（别线持有，未动）。未创建其他 `/tmp` 本线文件。
- 保留：`REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`、`scripts/`（5 个）、`results/`（r51rt-runtime.json、r51rt-compare.json、r51rt-provenance-check.json、r51rt-hashes-before/after.json、r51rt-snapshot-tree-integrity.json）、`logs/`、`snapshot/`（public 只读副本 460 文件 / 278 MB，留作字节归属证据）。估算回收：约 100–200 MB 量级（一次 headless Chrome profile/cache，已随探针 close 删除）。
- 未改 `playback/game-ui/public/`（起止 11 文件哈希全等，收尾整树 460 文件全等）、`.git`、账本、`PROJECT-STATUS.md`。未删除报告、脚本、截图、证据与快照。

## 2026-12-29 02:39–02:42 · r51-audio-b 收尾清理

- 本线目录 `work/r51/audio-b/`：复制本机 r2168 解码器 `tmp/vgm/vgmstream-cli`（5.74 MB，sha 50628489…）用完已删；`tmp/decode/` 逐条解码 WEM/WAV 由脚本删除（收尾为空）；删除空 `tmp/vgm`、`tmp/decode`、`tmp`。无其他临时文件、无 `/tmp` 本线文件。
- 未起 Chrome、未占 `work/r51/.chrome-lock`（纯 CPU 复检，02:40:47Z–02:41:03Z 约 18 s）；未改 `playback/game-ui/public/`（460 文件快照前后一致）；未写账本与 `PROJECT-STATUS.md`；未碰 `.git`。
- 保留：`REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`、`scripts/`（5 个）、`results/`（r51-offline-recheck.json、r51-presence-bgm-recheck.json、r51-bgm-bed-fit.json、r51-public-hashes.json + 3 份时间戳快照）、`logs/`（3 份）。估算回收：约 6 MB 解码器副本，已删。

## 2026-12-29 03:27–03:29 · r51-tour 收尾清理

- 目录 `playback/game-ui/work/r51/tour/`。删除两次 headless Chrome 运行的一次性临时目录 4 个（清理前 `du -sk tmp` 384,920 KB，约 376 MB）：`tmp/tour/cache-s1-2026-12-28T18-33-17-595Z`（166,124 KB）、`tmp/tour/cache-s2-2026-12-28T19-01-26-794Z`（161,048 KB）、`tmp/tour/profile-s1-2026-12-28T18-33-17-595Z`（45,404 KB）、`tmp/tour/profile-s2-2026-12-28T19-01-26-794Z`（12,344 KB）；随后 `rmdir` 空 `tmp/tour` 与 `tmp/`，`tmp/` 已不存在。清理前确认无 `w5_full_tour_r51`、无 `--user-data-dir=…/r51/tour` Chrome、无 memory_sampler 进程；`scripts/__pycache__` 无。详表 `work/r51/tour/CLEANUP-LOG.md`。
- 保留：`REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`、`scripts/`（6）、`results/`（full-tour.json、full-tour-perframe.json、e1a-verdict.json、e6-verdict.json、final-endstate.json、live-state.json、snapshot-manifest.json、journal 4 份）、`logs/`（tour-node/progress、wrapper、memory-samples、lock-wait、server-seg1/2、transport-server-change、snapshot-verify-start/end、snapshot-hashes、e6-verify-hashes 等）、`snapshot/`（460 文件冻结快照）。
- 共享锁 `work/r51/.chrome-lock`：本线 02:33:16→02:55:56（seg1 结束，trap 释放）与 03:01:20→03:20:04（seg2 完成，rc=0）；03:27 复核锁为 r51-gates pid 80776 持有（非本线，未动）。未改 `public/`（app.js 仍 2ec6dd0a… / 426,255 B）、`.git`、账本、`PROJECT-STATUS.md`；未改 evidence 清单；未删任何报告/脚本/证据/快照。

## 2026-12-29 03:43 · r51-gates 收尾清理

- 目录 `playback/game-ui/work/r51/gates/`。本线无残留 Chrome / 探针进程（最后一项 C1 计分运行 03:40:32 结束、锁已释放，工作锁 03:43 时不存在）。删除可重建临时目录：`gates/tmp/`（1,277,876 KB：headless Chrome 用户配置与缓存 `chrome`、`chrome-r30`、`run29`、两个 `chrome-profile-2026-12-28T*`，以及三份 public 快照副本 `snap`/`snap-cand`/`snap-public` 各约 285,160 KB）、`gates/snapshot-cand/`（285,160 KB，快照哈希见 `results/snapshot-hashes-2ec6dd0a.json` 可重建）、`gates/order/tmp/`（13,504 KB，顺序控制探针 Chrome 临时目录）。删除合计约 1,576,540 KB（约 1.50 GB）；`gates/` 由 1,904,508 KB 降至 327,972 KB（约 320 MB），`du -sk` 复核三处均已不存在。两个小测试脚本先移入 `scripts/` 保留，未删除。
- 保留：`REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`、`scripts/`、`results/`（正式 JSON 与 archive-attempt1/2 归档）、`logs/`、`shots/`、`shots-2ec6dd0a/`（C3 20 张）、`order/`（results、logs、shots-2ec6dd0a）。未改 `public/`（app.js 2ec6dd0a… / 426,255 B，server.mjs a235339d… 20465 B）、`.git`、账本、`PROJECT-STATUS.md`；未启动原版游戏或 Capture Age。
- 共享锁 `work/r51/.chrome-lock`：本线 02:11:03–02:15:29、02:29:15–02:32:32、03:22:47–03:32:09、03:33:48–03:40:32（每次结束即放）；最后释放 03:40:32。权限侧注：图像差分因本会话对 dsh-runtimes 路径有只读策略拦截而改用项目 `.venv-mac` 的 Python/Pillow，未留临时产物。

## 2026-12-29 03:52 · r51-ledger 收尾清理

- 目录 `playback/game-ui/work/r51/ledger-v224/` 与 `playback/engine-spec/metrics/`。纯脚本线，未启动 Chrome/探针，未占 `.chrome-lock`（03:52 复核不存在）。
- 删除：`metrics/__pycache__/apply_r51_overlay_v224.cpython-312.pyc`、`verify_v224.cpython-312.pyc`（约 117 KB）、`/tmp/r51-ledger-verify-hashes.txt`（临时输出）。保留账本 v2.24、apply/verify 脚本、独立核对 JSON、清单核对日志及三份报告；旧账本 v2.23 与其既有 __pycache__ 未动。
- 未改 `public/`、`.git`、`PROJECT-STATUS.md`、逻辑验收台账；未启动原版游戏/Capture Age。

## 2026-12-29 05:12 · r52-audit-rebase 收尾清理

- 目录 `playback/game-ui/work/r52/audit-rebase/`。纯静态脚本线：未启动 Chrome/探针/原版游戏，未占 `.chrome-lock`，未生成 profile/缓存/临时目录。
- 删除可重建临时文件 0 个、回收 0 字节；保留三份报告（LOGIC-ACCEPTANCE-R52.md、SUMMARY-TO-LEAD.md、CLEANUP-LOG.md）、tracks/*.tsv（4 份 351 行）、results/（app.js.line-map.json、linemap-summary.json、ledger-summary.json、gap-classification.tsv）、scripts/（build_linemap.py、rebase_r52.py、patch_r52.py、classify_gaps.py）。
- 未改 `public/`、`.git`、账本、`PROJECT-STATUS.md`。按 04:59 用户指令，本线收尾存档后停止。
