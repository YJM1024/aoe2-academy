# CLEANUP-LOG — r42-sprites

## 2026-12-28 收工清理

- 删除 `tmp/chrome-r30/`：本轮无头浏览器截图所用的一次性用户配置与缓存目录（8 个 profile，约 198 MB，2827 个文件），对应截图任务均已退出，无残留进程。
- 删 `tmp/` 下自用的 6 张临时裁切图（约 6 MB），仅用于人工查看底部区域差异，结论已写入 results。
- 删 `shots-run1/`：早先重复截图留下的重复副本（约 12 MB），其有效对照结果已保存在 `shots/` 与 `results/r42-repeat.json`。
- 保留：`scripts/`（抓图与比对脚本）、`cand/` 与 `snap-base/`（候选与基线快照）、`shots/`（base / on / on18 / off 四组对照截图）、`results/`（逐项结果数据与补丁）、`logs/`（运行日志）。
- 本轮未改动 `public/` 下的任何正式文件。
