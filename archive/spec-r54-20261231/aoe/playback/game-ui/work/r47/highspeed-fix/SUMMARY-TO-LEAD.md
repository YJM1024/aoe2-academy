# R47 highspeed-fix 给 lead 的摘要

结论：候选完成并已验证，默认关闭、未并入 public；需要 `?speedmap=1&fastcatch=1` 同时打开，1× 与关闭时行为不变（1× 截图五场景逐字节相同）。建议 lead 审阅后决定是否合入及默认策略。

- 缺陷：高倍速下 tick 每帧调用 showFrame 请求新目标帧，旧响应被令牌守卫丢弃，frame 与 dataFrame 脱节，画面出现新相机的旧数据（旧路径 8× 截图与任何真实帧 SSIM≈0.457）。
- 候选（cand/app.js，diff 105 行）：高倍速时最多一个帧请求在飞，响应到达则一次提交 ST.frame/dataFrame/rows 并显示；时钟目标更新时若已有请求在飞则跳过旧目标；暂停/寻址/步进/重播/改速取消在飞请求；高倍速关闭 1× 插值。决策函数经 24 条单测。
- 实测（headless Chrome 1920×1080）：FASTCATCH 4×/8× 全采样 frame===dataFrame、暂停无追赶；长窗 4s 实际 3.707×/7.442×，旧 3.888×/7.801×；/api/frame 请求由 58/s 降到 4.6–4.8/s；中途截图最接近同一真实帧（4× SSIM 0.99905、8× 0.99477），旧路径 8× 0.457；暂停/继续/播放中改速/播放中寻址/自然到 9486/重播全通过，0 错误。
- 内存：暂停后 GC 约 139MB，低于空闲 155MB；未强制 GC 的峰值 790MB 高于旧 630MB，未归因，列为可选后续。
- 边界：不声称原版高倍速丢帧规则（规范无此依据）；高倍速不插值属实现选择；非 headless、其他分辨率/语言未测。
- 交付：REPORT.md、SUMMARY-TO-LEAD.md、CLEANUP-LOG.md、cand/、results/、scripts/、logs/、shots/（247MB，已清理 1.13GB 逐帧扫描截图）。
