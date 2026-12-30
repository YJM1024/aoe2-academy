# R51-d7 清理记录

## 2026-12-29 03:10 · r51-perf（D7）

- 删除 `work/r51/d7/tmp/perf` 下 9 组 headless Chrome profile + cache（18 个目录，`du -sk tmp` 1,016,116 KB ≈ 992 MB）。删除前确认无本线 Chrome/bench 进程（`ps` 无 r51-d7 / w5-profile-r51-d7），并核对路径为 `work/r51/d7/tmp`。
- 保留：REPORT.md、SUMMARY-TO-LEAD.md、CLEANUP-LOG.md、results/、shots/（9 张原图）、logs/、scripts/、snapshot/（460 文件只读副本，278 MB，取证与复跑需要）。
- 删除分析用临时裁剪 `/tmp/d7crops/`（内容已判定，必要的 3 张图已复制到 results/）。
- `logs/pmset-before.txt`（144 MB，系统电源日志原始采集，非本线生成、本轮未使用）保留，待 Lead 定夺。
- 未改 public、.git、PROJECT-STATUS.md、账本。
