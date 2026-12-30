# r50-hpwin-merge 清理记录（2026-12-29）

- 两次对齐运行的临时 profile/cache（`tmp/profile-align-*`、`tmp/cache-align-*`，约 48 MB + 206 MB）由运行脚本在收尾时删除，记录在 `results/e1b/cleanup.json`；第一次作废运行的同类目录已手工删除。
- 删除探针与门禁产生的 `tmp/chrome-r30/`（11 个 profile，约 227 MB）。
- 删除作废的第一次对齐结果 `results/e1b-aborted-r46table/`（约 9 MB，使用了不完整的 R46 掉落表）与 `scripts/__pycache__/`。
- 保留：`cand/`（候选快照 `cand/snapshot` 与未打补丁基线 `cand/base-snapshot`，后者可随时重建）、`scripts/`、`results/`（规则、表校验、门禁、探针、E1b 对齐）、`shots/`（探针截图 18 张）、`logs/`、`patches.diff`、`REPORT.md`、`SUMMARY-TO-LEAD.md`。
- 未改 `public/`（`app.js` 仍为 `0710984e…`）、未碰 `.git`、未写账本与 `PROJECT-STATUS.md`。锁 `work/r50/.chrome-lock` 已释放，无残留进程。
