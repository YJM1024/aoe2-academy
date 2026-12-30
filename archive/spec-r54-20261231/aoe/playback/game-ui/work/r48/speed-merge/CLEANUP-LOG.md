# R48 speed-merge 清理记录

## 已清理

| 时间 | 对象 | 规模 | 说明 |
|---|---|---|---|
| 22:47 | `tmp/chrome-fc-1798469251749` | 132MB | 首次探针死锁（wrapper 与探针双重抢锁）被终止后留下的无头 Chrome profile |
| 22:47 | `work/r48/.chrome-lock` 中已死进程（pid=55719）的 owner 文件 | 0 | 死锁清理；确认进程不存在后删除 |
| 22:56 | 遗留的 `private-server-fastcatch.mjs` 进程（pid 57324） | 0 | probe 退出后未关的本地静态服务，手动 kill |

## 已清理（收尾 23:18）

| 对象 | 规模 | 说明 |
|---|---|---|
| `tmp/chrome` | 89MB | R44 复用门禁 launch 产生的无头 Chrome profile |
| `tmp/chrome-r30` | 190MB | 同上（r30 库默认 profile 目录） |
| `tmp/snap-cand`、`tmp/snap-public` | 各 277MB | smoke 快照（可重建） |
| `shots/wf48-*` 共 320 张 | 约 830MB | whichframe 扫描的逐帧静止重截图；保留 2 张 mid 与 2 张 best 静止帧、及 r48fcoff 的 mid 作证据 |

（`du` 清理后：shots 464MB（含 capture 场景图与各探针截图）、results 3.8MB、logs 172KB、tmp 0。）

保留：`cand/`、`scripts/`、`results/`、`logs/`、`REPORT.md`、`SUMMARY-TO-LEAD.md`、关键截图（freeze-*、probe-*-paused/reseek、reached-*、life-*）。

## 说明

- 本线未删除任何正式目录/规范/他人文件；未触碰 .git；未写 PROJECT-STATUS.md 与 metrics 账本。
- 测试期间与其他 r48 线共享 work/r48/.chrome-lock，清理只针对本目录。
