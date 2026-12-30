# R47-audio-mixrules 清理记录

| 时间（本地） | 对象 | 动作 | 回收规模 |
|---|---|---|---|
| 2026-12-28 21:47 | `work/r47/audio-mixrules/tmp/chrome-profile-44067-1798465522426`（headless 探针 profile，被中止的 CDP 探针留下） | 删除 | 目录内 Chrome profile，约数十 MB |
| 2026-12-28 21:48 | `work/r47/audio-mixrules/tmp/chrome-profile-44873-1798465706757` | 删除 | 同上 |
| 2026-12-28 21:52 | `work/r47/audio-mixrules/tmp/probe`、`tmp/tprof`、`tmp/chrome-profile-*`（探针 HTML/模块副本与临时 profile） | 删除，`tmp/` 空目录一并移除 | 约 1 MB + profile 数据 |
| 2026-12-28 21:52 | 探针使用的临时 python 静态服务（127.0.0.1:55999） | 已停止 | — |

未删除：cand/、scripts/、results/、REPORT.md、SUMMARY-TO-LEAD.md、CLEANUP-LOG.md、logs/（空）。
共享 Chrome 锁 `work/r47/.chrome-lock`：我的一次 CDP 探针在等待其释放时被中止，锁本身由 `r47-highspeed-fix-wf` 持有；我清理自己被杀探针遗留的 profile 后未改动该锁目录。
