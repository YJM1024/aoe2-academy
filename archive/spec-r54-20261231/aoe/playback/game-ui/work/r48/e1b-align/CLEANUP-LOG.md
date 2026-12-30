# R48-E1B-ALIGN 清理记录

范围：仅 `playback/game-ui/work/r48/e1b-align/` 内本线产生的一次性临时文件；保留全部报告、脚本、结果、截图与证据。未删除任何工作区既有文件，未碰 .git。

## 2026-12-28 23:10（主采集 align_r48 收尾，脚本自清）

| 时间(UTC) | 对象 | 规模 | 说明 |
|---|---|---|---|
| 15:10:14 | `tmp/profile-align-2026-12-28T14-56-04-055Z` | 48.6 MB | 无头 Chrome 一次性用户配置目录（自然阶段+寻址阶段） |
| 15:10:14 | `tmp/cache-align-2026-12-28T14-56-04-055Z` | 206.9 MB | 同次运行产生的 HTTP 磁盘缓存 |

记录：`results/cleanup.json`。清理后共享锁 `work/r48/.chrome-lock` 已释放（lockReleased=true）。

## 2026-12-28 23:20（新加载直接寻址诊断 probe_fresh_seek 收尾，脚本自清）

| 时间(UTC) | 对象 | 规模 | 说明 |
|---|---|---|---|
| 15:20:07 | `tmp/profile-align-2026-12-28T15-19-32-136Z` | 2.65 MB | 探针一次性用户配置目录 |
| 15:20:07 | `tmp/cache-align-2026-12-28T15-19-32-136Z` | 117.4 MB | 探针 HTTP 磁盘缓存 |

记录：`results/cleanup-fresh.json`。共享锁已释放（lockReleased=true），探针进程已退出。

## 收尾

- `tmp/` 为空（0 项）；不再保留任何浏览器 profile/cache。
- 保留：`REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`、`scripts/`、`results/`（含 `shots/`、`crops/`、`diff/`）、`logs/`。
- 共享锁 `work/r48/.chrome-lock`：本线不再持有；收尾时已释放给其他线使用。
- 删除了一份会话内临时用的解压副本（`/tmp/r48-b2.txt`，非工作区文件）。
