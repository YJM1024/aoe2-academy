# r50-d7 清理记录

日期：2026-12-29

- 清理对象：`work/r50/d7/tmp/perf/` 下 9 次正式运行（r50-d7-r1..9）的 headless Chrome 一次性用户配置与缓存，共 18 个目录：`w5-profile-r50-d7-r{1..9}-2026-12-28T17-…Z`（每个约 2.8–3.0 MB）与 `w5-cache-r50-d7-r{1..9}-2026-12-28T17-…Z`（每个约 108 MB）；`du -sk tmp` 1,024,984 KB（约 1.0 GB）→ 0。
- 清理时间与方式：运行链 01:15:31 结束并释放共享锁后，01:29:04 确认本线无 bench-final.mjs / Chrome 进程（`pgrep` 为空，另有别的线的 Chrome 与本线无关），01:29:19 以 `rm -rf -- /…/work/r50/d7/tmp/perf` 删除该目录、`rmdir` 删除空的 `tmp/`；删除后 `ls` 复核 `tmp` 不存在。未删任何既有文件，未删截图/报告/脚本/快照。
- 共享锁：`work/r50/.chrome-lock` 本线 01:12:12 取得（mkdir，owner.txt 为 owner r50-d7 / pid 12457 / acquired_at 2026-12-28T17:12:12Z），01:15:31 链尾 `rm owner.txt + rmdir` 释放成功（`logs/run_d7.log` 有「LOCK released」）；之后该锁于 01:25 被 r50-hpwin-merge 重建持有，与本线无关，本线未再触碰。
- 保留（按规则，报告/脚本/截图/证据/最终候选不删）：
  - `d7/REPORT.md`、`d7/SUMMARY-TO-LEAD.md`、`d7/CLEANUP-LOG.md`
  - `d7/results/`：9 份报告 JSON（每份约 39–42 KB）、`d7-summary.json`（机器可读汇总，含 9 轮 sha256/字节/consoleErrors/帧/耗时/内存与 golden 对比）、`snapshot-manifest.txt`（459 行）、`public-hashes-after.txt`、`scripts-sha256.txt`、`compare-vs-r26-golden.json`、`compare-vs-r48-freeze.json`、`corroboration-freeze-sha256.txt`、定位用对比图 6 张（`compare-side-new-vs-r26.png`、`new-r1-half.png`、`r26-golden-half.png`、`cmp-topbar.png`、`cmp-bottom.png`、`cmp-chat.png`）
  - `d7/shots/`：9 张原始 frame1200 PNG（1920×1080，各 3,106,757 B，sha256 均 14dd070b…660ce9），合计约 27 MB
  - `d7/logs/`：`run_d7.log`、`memory.log`、`r50-d7-r1..9.log`
  - `d7/scripts/`：`bench-final.mjs`（R26 协议原脚本，仅路径/注释改动）、`run_d7.sh`、`summarize_d7.mjs`
  - `d7/snapshot/`：public 459 文件只读副本（`du -sk` 283,456 KB；哈希清单已归档 `results/snapshot-manifest.txt`，可由 public 重建；保留以便复跑与取证）
  - `d7` 目录收尾 `du -sk` 316,648 KB（≈309 MB，主要为 snapshot 277 MB + 截图 27 MB）；`work/r50/.chrome-lock` 归其他线持有，非本线残留。
- 未改 `public/`（4 文件哈希运行前后一致，459 文件清单与快照一致，见 `results/public-hashes-after.txt`）、未碰 `.git`、未写 `PROJECT-STATUS.md` 与指标账本、未启动原版游戏或 Capture Age、未装依赖、未用 caffeinate。
