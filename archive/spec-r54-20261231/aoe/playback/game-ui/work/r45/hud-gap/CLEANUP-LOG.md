# R45-HUD-GAP 清理记录

- 2026-12-28：删除本轮为核对参考帧生成的临时裁图 `/tmp/r45_*.png`、`/tmp/r45cmd_*.png`（14 个文件，均为可重建的放大裁切，不属于证据文件）。工作区文件未删，未创建浏览器 profile，未占用 `work/r45/.chrome-lock`。
- 保留：`logs/region-10354e000.txt`、`logs/*.txt` 反汇编切片、`results/panel-anim-facts.json`、`results/commandpanel.src.json`、`scripts/ann.py`、`REPORT.md`、`SUMMARY-TO-LEAD.md`。
