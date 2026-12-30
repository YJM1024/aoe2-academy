# r49-gates-rerun 给 Lead 的结论摘要

## 结论

R48 合并后的默认回放器（`public/app.js` 0710984e…，424,551 B）通过了本轮全部三层门禁的逻辑一致性复核：界面清单 65 通过 / 0 失败 / 8 不适用，校验脚本 179 通过 / 0 失败 / 1 不适用，全量回放界面与交互 113/113，顺序控制 11/11。各次运行均无页面异常、无控制台错误、无失败请求。`public/` 未被修改（五个文件运行前后 sha256 一致）。

## 计数（可直接入账本）

| 项目 | 通过 | 失败 | 不适用 | 说明 |
|---|---|---|---|---|
| C1 界面清单 run29 | 65 | 0 | 8 | 主清单 54=46P/0F/8NA；补充 19/19；8 项 NA 均为自 R38 起已不存在的 DOM 计分板断言（同 r44 口径） |
| C2 rules | 34 | 0 | 1 | NA = CAM-15 数值高度探针（worldToScreen 模块作用域） |
| C2 smoke | 38 | 0 | 0 | |
| C2 ctl | 13 | 0 | 0 | |
| C2 av | 27 | 0 | 0 | |
| C2 flags | 21 | 0 | 0 | |
| C2 hudfaces | 9 | 0 | 0 | |
| C2 terlayer | 4 | 0 | 0 | |
| C2 checks31 | 33 | 0 | 0 | |
| C2 合计 | 179 | 0 | 1 | 8 套通过型脚本之和 |
| C2 capture | 18 场景 ×2 变体 | — | — | 18/18 同帧 sha256 候选=基线，ok=true |
| C3 全量回放 | 113 | 0 | 0 | pass=true，13 分区全过，errors=[] |
| C3 order 顺序控制 | 11 | 0 | 0 | ok=true |

## C3 时序敏感项说明

- 三次运行唯一失败项均为 `minimap liveFollow.playbackBoxMoved`（前两次 112/113，第三次 113/113）。
- 该检查以 12 秒真实播放比较小地图视口框左缘是否由 123 变为 124 像素。失败时采样末帧均 f5770、镜头平滑 u=118.42 / 118.41：期望左缘 124.53、实测 123，仍在 judgeLegacy 2.5 像素容差内（逐样本 judgeLegacy 全部通过）；通过时 u=118.7178、实测 124。三次运行相机与画面均在动（distinctCams 3–4、播放到 f5771 末帧相机 u=128.2341）。r44 基线通过时同样为 u=118.7178。结论：测试对 12 秒窗口末端跨像素时刻敏感，功能成立，不是 R48 合并回退。
- 留档：第一次 `results/report-0710984e-run1-timing.json` + `logs/r49-gates-c3-run1-timing.log`；第二次日志 `logs/r49-gates-c3r2-c3.log`（JSON 被第三次同名输出覆盖，SUMMARY 行 112/113 在日志中）。

## 关键产物与路径

- 机器可读汇总：`work/r49/gates/results/r49-gates-summary.json`（含 C1/C2/C3 计数、各结果/脚本/日志的 sha256 与 bytes、public 文件声明、锁时间线）。
- 正式报告：`work/r49/gates/REPORT.md`；清理记录：`work/r49/gates/CLEANUP-LOG.md` 与 `work/CLEANUP-LOG.md` 末尾条目。
- C1：`results/run29-hud-verify-prod-r24-0710984e.json`，日志 `logs/r49-gates-c1.log`，截图 `shots/run29-0710984e/`。
- C2：`results/r49-gates-{rules,smoke,ctl,av,flags,hudfaces,terlayer,checks31,capture}.json`，日志 `logs/r49-gates-*.log`。
- C3：`results/report-0710984e.json`（113/113），日志 `logs/r49-gates-c3r3-c3.log`，截图 `shots-0710984e/`；顺序控制 `order/results/r44-order-control-0710984e.json`。
- 脚本：`scripts/run_r49_gates.sh`（首段）、`scripts/run_r49_remainder.sh`（余下链）、`scripts/make_r49_summary.mjs`、`scripts/summarize.mjs`。

## 清理

已删除 `gates/tmp/`、`gates/snapshot-cand/`、`gates/order/tmp/`，合计约 1.53 GB（1,604,928 KB）；gates 目录 1,882 MB → 285 MB。保留全部报告、结果 JSON、日志、截图与脚本。共享锁 `.chrome-lock` 已于 00:42:25 释放，当前不存在。

## 边界

只验证默认开关（无查询参数）路径；开关回退与非默认组合由 r48 覆盖。未启动原版游戏或 Capture Age；未碰 `.git`；未写 PROJECT-STATUS.md 与账本。
