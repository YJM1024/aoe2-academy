# R51 账本 v2.24 · 给 Lead 的收尾摘要

## 结论

账本 v2.24 已按新默认 2ec6dd0a 重测全部已计分叶并落盘，严格加权证据指数 **45.539400（显示 45.54/100，上版 45.550668，Δ −0.011268）**，不可签收。硬门 9 PASS / 7 FAIL / 6 NOT_RUN；叶 16 PASS / 7 FAIL / 10 NOT_RUN。唯一计分变化为 D1 余量分 3.291408→3.280140；D7 由 NOT_RUN 转实测 FAIL 0。

## 产物位置

- 账本：`playback/engine-spec/metrics/replica-metrics-v2.24.json`（900,349 B，sha256 04653b67c79344aa4f8e62afe26ad13e0f5c87094df3ead7b71b543d6923fcab）
- 独立核对：`playback/engine-spec/metrics/v224-consistency-audit.json`（497/497 通过，ok=true，ed3a5153…）
- 脚本：`apply_r51_overlay_v224.py`（6357a1a2…）、`verify_v224.py`（47b5b8af…）
- 清单核对日志：`v224-verify-hashes.log`（9f6cdb1e…）；账本落盘后本线复跑 `scripts/verify-hashes.mjs` exit 0，结论一致（159+3476，0 坏 0 缺，uncovered 0；仅 coverage 计数因临时目录清理由 125,724 变 121,279）
- 报告：`playback/game-ui/work/r51/ledger-v224/REPORT.md`、本文件、CLEANUP-LOG.md

## 计分依据（新默认 2ec6dd0a 上 R51 实测，已全部纳入 sources，共 517 条）

| 线 | 叶 | 结果 | 来源报告 |
|---|---|---|---|
| visual | A1 FAIL 0 / A6 FAIL 0 / A7 FAIL 0 / A3 PASS 9.0 / A4 PASS 2.0 / A5 PASS 3.0 | 同 v2.23，仅 HP 血条窗口微差 | work/r51/visual |
| audio-b | B2 PASS 1.5 / B3a PASS 0.5 / B5a PASS 1.5 / B5b FAIL 0 / B3b FAIL 0 | 与 R49 逐字段 0 差异 | work/r51/audio-b |
| audio-rt | B6 PASS 3.0 | 18/18 | work/r51/audio-rt |
| gates | C1 FAIL 部分分 4.25926（73=65P/0F/8NA）/ C2 PASS 2.0（179P/0F/1NA；capture 18×2，12 同 6 异均为世界血条层）/ C3 PASS 3.0（113/113 + ORDER 11/11） | 一次通过 | work/r51/gates |
| perf | D1 PASS 3.280140（中位 7.308 ms）/ D2 1.0 / D3 1.0 / D4 5.0 / D5 1.0 | N=5 | work/r51/perf |
| tour | E1a PASS 4.0（9487/9487）/ E6 PASS 0.5（159+3476，0 坏 0 缺） | 全量顺序 seek | work/r51/tour |
| d7 | D7 FAIL 0（0/9 旧 golden；8/9 轮同图；第 4 轮停帧 1317 对其余 1318） | 首次现行默认实测 | work/r51/d7 |

## 需要 Lead 知悉

1. 门禁 c1 计分行取第 3 次尝试（server a235339d）；前两次（旧 server 404 降级、调试通道中断）不计分、已归档。
2. D7 按 9 轮实测记账；golden 是否重立在账本中记为「交 Lead 决定」，本轮未改 golden、未改阈值。
3. `verify_v224.py` 的 D7 原始证据检查改为读取 d7-summary 的 shotSha256 / afterDataFrame 字段；E1a 直方图用 R51 新读数（1:4652/2:3809/3:952/4:72/5:2）；C2 capture 检查改为 18×2 条记录齐全且 ok=true。阈值、权重、公式均未改。
4. 未改 public、.git、PROJECT-STATUS.md、逻辑验收台账 logic_consistency_r42/r44（原样保留）；未启动原版游戏/Capture Age。
5. 本线无残留进程、无 Chrome 锁占用；产出仅 metrics 下 5 个文件与 work/r51/ledger-v224 三个文档。任务可关闭。
