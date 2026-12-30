# R49 Chrome 锁排队（Lead 2026-12-29 00:05）

当前顺序（每次一个窗口、跑完即 rmdir .chrome-lock 并通知下一位）：
1. r49-perf：N=5 性能，连续约 6.5 分钟（gates 在 c1 落盘后放锁 → perf 立即拿）
2. r49-visual-rerun：A3 五页 / A4 / A5 重跑，约 2 分钟
3. r49-gates-rerun：其余门禁链
放锁后请同步在日志与给下一位发消息；等待上限放宽到 30 分钟。
