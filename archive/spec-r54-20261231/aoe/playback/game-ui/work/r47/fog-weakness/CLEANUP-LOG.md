# R47-fog-weakness 清理日志

- 2026-12-28 收尾：删除本线自建的 `scripts/_dbg.py`（一次性 capstone 解析调试脚本）与 `scripts/scan_14c.py.bak`（已被 `scan_loads_gen.py` 接口替代的旧版备份，无用）；未生成浏览器 profile/缓存/临时图片，无 tmp 目录。
- `/tmp/fogdisplay.txt` 为 2026-12-26 16:14 其它线的文件，不属于本线，未动。
- 共享锁 `work/r47/.chrome-lock` 本线未使用（全程未开浏览器）。
- 保留：REPORT.md、SUMMARY-TO-LEAD.md、CLEANUP-LOG.md、results/findings.json、scripts/、logs/；`public/` 未改；`.git` 未碰。
