# R46-FX-RULES 临时文件清理记录（2026-12-28）

范围仅限 `work/r46/fx-rules/` 与共享锁 `work/r46/.chrome-lock/`。保留全部报告、脚本、结果、截图与候选。

- 删除 headless Chrome 一次性用户配置目录 6 个（均位于 `work/r46/fx-rules/tmp/chrome/`）：`prof-1798457937871-pnejb`（第一次采集因查询串缺少前导 `?` 启动超时失败，2 个请求）、`prof-1798458168492-mkaze`（6 帧首次采集）、`prof-1798458317091-ekj56`、`prof-1798458362674-qqv8j`（base+cand 全 18 帧采集）、`prof-1798458496304-cgygl`、`prof-1798458520596-c878k`（暂停帧复拍）。删除后 `tmp/chrome/` 为空并移除，`tmp/` 目录亦移除。目录大小未单独计量（不属于交付物）。
- 删除自查用对比裁剪图 `tmp/cmp07.png`（780×420，21803 字节）。
- 释放共享锁 `work/r46/.chrome-lock/owner` 并移除 `work/r46/.chrome-lock/`；采集进程均已退出（ps 复核无 `capture_merge_r46` 进程）。
- 未删除任何工作区正式文件；`public/` 未改（app.js c377afee…，index.html 68584084…）。未启动原版游戏或 Capture Age。未碰 `.git`。
- 未清理其他线或历史线的临时目录。

主清理日志：`work/CLEANUP-LOG.md` 已追加同内容摘要。
