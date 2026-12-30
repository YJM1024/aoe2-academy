# R46-FX-RULES 交 Lead 摘要（2026-12-28）

**结论一句话：** 动态层缺口里，只有血条受伤显示窗口的“跳转后状态重建”有完整引擎依据、可离线实现；已出默认关闭的候选 `?hpwin=rebuild`，它把像素确认血条的命中从 27/40 提高到 35/40、漏画 13→5、多画 38→18，但血条区 SSIM 反而 0.2065→0.1989，因为失分主因是血条几何/边框/颜色而非窗口有无；**不建议单独进默认**。其余粒子/受损/描边/范围条无新候选。

## 逐项结论

- **OV-01（血条显示真值表的窗口部分）——有依据、出候选、默认关。** 规则：实体字段 `[e+0x250]` 上次整数血量、`[e+0x254]` 到期时间；整数血量严格下降时 `[e+0x254] = clock + 3000`（0x1030cb148 `add w8,w0,#0xbb8`）；`clock < 到期` 才显示（0x1030cb168）；无掉血不续期；回血不动窗口。出处：`work/p1-spec/p1-overlays/evidence/disasm/orig_HealthBarDraw_1030cae38.asm`、摘要 `FOURTH.md §2`、摘录 `fx-rules/evidence/EXCERPTS.md`。缺口在网页端：`public/app.js`（c377afee）里 `ST.hpDamage` 只在初始化建空表，`drawHpBars` 只累计“用户看到之后”的掉血，跳转/打开在中段时历史窗口全丢（默认 base 在 hd-01 只画 2813/3744，hd-18 画 0 条）。候选：离线从 `rowsAtInternal` 的 `hpDisplay` 生成每条实体的 `[[掉血帧, 到期毫秒]]`（2805 实体、42589 掉血、622 KB），`drawHpBars` 在 `?hpwin=rebuild` 时改为二分查表判断窗口，其余不动；无参数时与原默认一致。文件：`cand/hpwin/snapshot/app.js`（sha 8dc1a347…）、`cand/hpwin/snapshot/hp-window-drops.json`、`cand/hpwin/hp-window-recompute.mjs`、`cand/hpwin/test.mjs`、`evidence/hpwin-rebuild.patch`、`scripts/hpevents.mjs`。
- **自测：** 纯规则 14/14 通过（含严格小于到期、不续期、回血不续期、增量=批量跳转等价）。headless A/B（1920×1080，dpr1，Chrome headless=new，18 参考帧，base=R45 默认快照 c377afee，cand=base+开关）：两次采集均 ok=true、0 网络失败、0 异常、0 consoleErrors；`results/capture-hpstate.json`、`capture-hpstate-paused.json`。截图为 `shots/base/base-hd-01..18.png`、`shots/cand/cand-hd-01..18.png`。编号对账 `results/id-ledger-captured.json`：base 27/40（FN 13、FP 38），cand 35/40（FN 5、FP 18）。cand 漏的 5 条：3822、4063、14446、17760、17817；多画 8 条（5 条在 promotion ABS 表内，3 条 13666/13668/14120 两表都无）。试拍 trial 帧的纯状态模拟 52 参考条命中的 45（`results/hpwin-trial.json`、`id-ledger.json`），均为未含选中路的口径。
- **A7 分数：** 同一 ROI（每条像素确认条 32×7 外扩 6px，`scripts/a7_hpbar_r46.py`，PRES 条来自 `bar_verdicts.json`）：base 40 条均值 0.2065、逐帧均值 0.1637；cand 40 条均值 0.1989、逐帧均值 0.1599；两者 ≥0.95 均为 0。参考条外圈深色边框像素占比 0.6–0.97，而 base 与 cand 均 0–0.57——几何/边框/颜色缺口（OV-02/03/04）才是主因。**候选不改善分数，不建议单独默认**；建议与血条几何/边框/颜色修正合并后再评估。
- **未做/边界：** 原版窗口更新还带 `hpChanged` 与类型/状态分支、`rel`/`flag`/`M` 真值表与 `0x1030cc9a8` 选中路（类别≥0x46 走设置键 0x50 与归属，类别<0x46 恒 0），这些未逐分支验证；浏览器每帧 `hp` 四舍五入到 1 位小数而候选人表用原始 `hpDisplay` 截断，临界小数的掉血帧可能差 1 帧（未量化）；受击闪条 OV-05 与描边 OV-06~09 未动。
- **其余动态层条目（无新候选，维持边界）：** FX-03/FX-06（粒子定义 53 字段、183 份；回放粒子段全 0；R40 已判混合状态/实例规则缺，FX-U-07）；SP-13（受损层 0.65 乘法变暗）、SP-18/27/28/29（描边 pass2、四 pass、每帧清零屏幕缓冲、元数据来源）：门控与写入方未恢复，且需渲染端缓冲，本轮无新依据；OV-07/09 公式有但门控未恢复；OV-06 选中轮廓规范未解，维持不实现。
- **性能/内存：** JSON 解析约 3.3 ms（Node 26 实测）、2810 次二分约 0.46 ms；浏览器首次绘制同步加载一次 622 KB，之后 O(log 掉血数)；不改主循环复杂度、不改现有数据文件。
- **合规：** 未改 public（app.js c377afee、index.html 68584084 未变）、未改默认、未写 PROJECT-STATUS / 引擎规范 / 指标账本、未碰 .git、未启动原版游戏或 Capture Age；候选只在 `cand/`，开关默认关、移除即可回退。chrome profile/lock 已清并记 CLEANUP-LOG（本线 + `work/CLEANUP-LOG.md`）。

## 需要 Lead 给/做的事

1. 本任务未收到独立 task ID（team_task_list 为空）；若需登记任务树，请按本摘要回填。
2. 若要把窗口重建纳入下一轮默认候选，请安排与 OV-02/03/04（几何/边框/颜色）联合评估，并补齐 `rel`/`flag`/`M` 与选中路（OV-01 剩余部分）后再判是否进默认。

## 产物

`work/r46/fx-rules/`：REPORT.md、SUMMARY-TO-LEAD.md（本文件）、CLEANUP-LOG.md、cand/hpwin/（snapshot、纯模块与自测、事件与时间表）、evidence/（EXCERPTS.md、补丁）、results/（11 份 JSON）、shots/（base、cand 各 18 帧，103 MB）、scripts/、logs/。
