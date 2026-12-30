# r43-audio-exp1 清理记录

## 2026-12-28 11:24 · r43-audio-exp1 收尾清理

- 目录 `work/r43/audio-exp1/`，删除整个 `tmp/`（约 472 MB / 482,960 KB）：`tmp/snap-cand/` 277 MB（`public/` 全量副本 + 三个候选文件，可由 `public/` 与 `cand/` 重建）、`tmp/chrome-r30/` 195 MB（三项浏览器门禁共用的无头 Chrome 用户数据与缓存）。
- 清理前：`lsof +D tmp` 无占用；`ps` 无本线残留的冒烟/音频冒烟/开关探针/Chrome 进程；三项门禁与单元测试均已结束、结果 JSON 与日志已落盘。
- 保留：`cand/`（9 个 audio-*.js）、`scripts/`（单元测试、门禁脚本与适配）、`results/`（单元 72 项、冒烟/音频冒烟/开关三个结果 JSON、候选差异、数值表）、`logs/`（含两次音频冒烟与 chain-final）、`shots/`（冒烟末帧、音频冒烟末帧、14 张开关图，46 MB）、`REPORT.md`、`SUMMARY-TO-LEAD.md`。
- 未改动 `public/`（九模块音频中的三个仍为开工基线哈希 4cc450e9 / d9be66b7 / 7673b6de，另有六个未改；app.js 494cd0d5…、index.html 68584084… 与门禁结果内快照哈希一致），未 git 提交。
