# R46-FX-RULES 报告（2026-12-28）

> 轨道：r46-fx-rules（动态层 A7 缺口取证）。范围：血条受伤显示窗口的状态重建候选；其余动态层条目的边界复核。
> 角色：Lead 派发子任务。开工任务只给了方向（动态层 A7 缺口），未收到独立 task ID；工作目录 `work/r46/fx-rules/`。
> 约束：只读 public、不改默认、不写 PROJECT-STATUS / 引擎规范 / 指标账本、不碰 .git、不启动原版游戏或 Capture Age。

## 1. 结论（先给结论）

1. **唯一有完整引擎依据、且可在网页侧离线实现的缺口：血条受伤显示窗口的“跳转后状态重建”。** 原版每帧在绘制实体时更新实体的“上次血量 / 到期时间”两个字段，网页端只在用户访问到的帧上更新，且跳转时把状态清空，导致跳转后本应处于 3000 毫秒受伤窗口内的血条不再出现。本轮给出**默认关闭**的候选 `?hpwin=rebuild`：用回放血量历史预先生成每条实体的“掉血 → 到期”时间表，绘制时按当前帧二分查找，等价重建原版状态。
2. **候选只改正“窗口状态”，不改正血条本身的几何、颜色与边框，因此不能单独把血条区 SSIM 推过门槛，也不建议在当前形态下启用为默认。** 实测血条像素级 SSIM 均值从默认的 0.2065 变为 0.1989（未提高）；但按参考图中像素级确认存在的血条编号对账，命中数从 27/40 提高到 35/40，漏画从 13 降到 5，多画从 38 降到 18。逻辑一致性方向改善，精度受其他血条实现缺口拖累。
3. 其余动态层条目（火焰/烟尘/粒子 FX-03、FX-06，受损/描边层 SP-13、SP-18、SP-27、SP-28、SP-29，描边 OV-07/09）本轮没有新增候选，维持“依据不全或缺少数据写入方”的边界；详见 §6。

## 2. 规则与依据（可追到引擎）

规则编号：**OV-01**（血条显示由设置键 0x50、敌我关系、实体位域、受伤显示窗口共同决定）；本轮只实现其中的**受伤显示窗口的跨帧状态重建**部分，不改真值表本身。

### 2.1 原版逻辑（反汇编原文见 `evidence/EXCERPTS.md`，出处 `work/p1-spec/p1-overlays/evidence/disasm/orig_HealthBarDraw_1030cae38.asm`，规范摘要 `work/p1-spec/p1-overlays/FOURTH.md`）

- 每个实体带两个字段：`[e+0x250]` 上次绘制的**整数**血量，`[e+0x254]` 到期时间（世界毫秒）。
- 当前整数血量由浮点血量截断而来（`fcvtzs`，0x1030cb0b8 附近）。
- `0x1030cb148`：`add w8, w0, #0xbb8`，当整数血量**严格小于**上次血量时，把 `[e+0x254]` 写成 `clock + 3000`（0xbb8 = 3000）。
- `0x1030cb168`：`clock < [e+0x254]` 时“受伤窗口”为真，并把血条强制纳入显示条件；**等于到期时刻即不再显示**（严格小于）。
- 没有掉血的帧**不刷新**到期时间（不续期）；只有新的掉血才重写到期时间。
- 上述状态更新发生在原版**每一帧的绘制流程**里，所以原版实体字段始终是最新的。

### 2.2 网页端现状（缺口）

`public/app.js`（sha256 前缀 c377afee）里 `ST.hpDamage` 只在初始化时建立空表（`public/app.js:4650` 附近），`drawHpBars` 仅对“从用户首次看到的那一帧起之后发生的掉血”累计到期时间；换帧/跳转从不回放此前血量历史。结果是：用户一打开就在中段、或跳转到某帧后，之前 3 秒内受伤的实体血条全部漏画，反而会把更早的历史掉血误报为仍在窗口内（取决于跳转路径）。

### 2.3 候选做法（`cand/hpwin/`，默认关闭）

- 离线脚本 `scripts/hpevents.mjs` 遍历回放的逐帧实体数据（`rowsAtInternal` 的 `hpDisplay`），按实体记录整数血量变化；只在整数血量严格下降时登记 `[掉血帧, 该帧世界毫秒 + 3000]`，输出 `cand/hpwin/snapshot/hp-window-drops.json`（2805 个实体、42589 次掉血，622069 字节）。
- `cand/hpwin/snapshot/app.js` 增加三条函数：`hpwinDrops()` 首次调用时同步加载时间表；`hpwinInWindow(id, frame, timeMs)` 二分查找最近一次不晚于当前帧的掉血并判断 `timeMs < expiry`；`drawHpBars` 中仅当 URL 带 `?hpwin=rebuild` 时用重建结果替代原 `now < st.expiry`。无开关时行为与默认逐字节一致。
- 纯规则模块 `cand/hpwin/hp-window-recompute.mjs` 与自测 `cand/hpwin/test.mjs`；补丁 `evidence/hpwin-rebuild.patch`。

### 2.4 已知边界（未证/未做）

- 原版更新 `[e+0x250]` 还带 `hpChanged` 前置条件以及若干实体类型/状态分支；本轮只按“整数血量变化就登记，掉血开窗”实现，对**回血**与首次进入绘制时的行为未逐分支验证；自测覆盖了“回血不续期、无掉血不续期、严格小于到期”。
- 原版窗口真值表里还牵涉 `rel`（敌我关系）、`flag`（己方/选中位）、`M`（设置值）与 `0x1030cc9a8` 辅助函数（类别 ≥0x46 时走设置键 0x50 与选中/归属判断，类别 <0x46 恒返回 0）。网页端现有可见度函数与这些字段的对应仍不完整（OV-01 状态 PARTIAL）；本轮没有改这部分。
- 网页端每帧收到的 `hp` 已四舍五入到 1 位小数，候选表用的是内部原始 `hpDisplay` 的截断值，因此临界小数的掉血帧可能与浏览器可见值差 1 帧；本轮未量化。
- 血条几何/边框/颜色仍是既有实现缺口（OV-02/03/04）；受击闪条（OV-05）与描边（OV-06~09）不在本轮改动内。

## 3. 自测与实测结果

### 3.1 离线

- 规则自测 `node cand/hpwin/test.mjs`：14 项通过、0 失败（含“浮点相等不续期、截断为整数、严格小于到期、二次掉血顺延、回血不续期、未知实体到期为负无穷、逐帧增量与一次批量对每个跳转目标结果一致”）。
- 现有三张 HP 条试拍参考帧（01/02/03/04/05/06/07/08/18 的 trial 帧）窗口状态模拟：参考像素确认存在 52 个血条，窗口+在屏+存活+类型过滤后命中 45 个；`results/hpwin-trial.json`、`results/id-ledger.json`。该统计不含选中路、也不含屏幕外。

### 3.2 headless 浏览器 A/B（1920×1080、dpr 1、Chrome headless=new，单向串行）

- 对照对象：`base` = R45 默认快照（app.js c377afee，与当前 public 同哈希）；`cand` = base + `?hpwin=rebuild`。
- 采集：18 个参考帧各拍一次，`results/capture-hpstate.json`（base+cand 各 18 帧）、`results/capture-hpstate-paused.json`（暂停帧 09–18 复拍补 HP 状态）。两次均 `ok=true`，网络失败 0、异常 0、consoleErrors 0。截图在 `shots/base/`、`shots/cand/`，采集脚本 `scripts/capture_merge_r46.mjs`，浏览器临时目录已清（见 CLEANUP-LOG）。
- 血条编号对账（参考 = `work/w2-r25-hpbar/tmp/bar_verdicts.json` 的 PRES 条，即参考截图中像素级确认存在的条；候选 = `api.getHpState().bars` 的编号，即该帧实际绘制集合）：`results/id-ledger-captured.json`

| 口径 | 参考 PRES | 命中 TP | 漏画 FN | 多画 FP |
|---|---|---|---|---|
| base（默认） | 40 | 27 | 13 | 38 |
| cand（?hpwin=rebuild） | 40 | 35 | 5 | 18 |

- 逐帧（cand）：01 2 画中 1 命中；02 1/1；03 0/2；04 4/6；05 1/2；06 3/4；07 10/10（参考 12 条中的 10 条）；08 8/8；09–13、15–17 空；14 画 1 条（参考无）；18 画 17 条，命中 9 条，漏 5 条（3822、4063、14446、17760、17817），多画 8 条（其中 5 条落在 promotion 的 ABS 列表内，3 条 13666/13668/14120 未在两表内）。
- 血条类 SSIM（与 R45 A7 同一 ROI：每条像素确认条 32×7 外扩 6 像素；脚本 `scripts/a7_hpbar_r46.py`，`results/a7-hpbar-base.json`、`results/a7-hpbar-rebuild.json`）：base 40 条均值 0.2065、逐帧均值 0.1637；cand 40 条均值 0.1989、逐帧均值 0.1599；两者达到 0.95 的条数均为 0。参考条最外圈深色边框像素占比 0.6–0.97，而 base 与 cand 都显著偏低（0–0.57），说明当前失分主要来自血条本身的几何/边框/颜色，而不是窗口有无。**候选不改善 SSIM，不单独建议进默认。**

### 3.3 性能与内存

- 时间表 JSON 解析（Node 26 实测）约 3.3 ms，2810 次二分查找约 0.46 ms；浏览器中仅首次绘制时同步加载一次 622 KB 文件，之后 O(log 掉血次数)。不改变每帧主循环复杂度。数据文件为可重建的离线产物，未改任何现有数据文件。

## 4. 开关与回退

- 候选开关：URL 查询参数 `?hpwin=rebuild`；不带参数时走原路径，行为不变。回退：删除 `cand/hpwin/snapshot/app.js` 里的 `HPWIN_REBUILD` 三处与 `hp-window-drops.json` 即回默认。本轮**未改 public、未改默认、未提交**。

## 5. 建议（供 Lead 决策）

1. 不建议单独把 `?hpwin=rebuild` 升为默认；建议与血条几何/边框/颜色（OV-02/03/04）的修正合并后再评估，因为窗口状态改正后 SSIM 反而微降（参考框中血条本身画得不对，多画反而引入噪声）。
2. 若要做默认，需要先把剩余 5 个漏画 + 18 个多画逐一归因到 `rel`/`flag`/`M` 真值表与 `0x1030cc9a8` 的选中路；当前重建规则本身可作为“窗口状态”的稳定基线保留。
3. 候选数据表可从回放数据一键重建，不依赖原版游戏或 Capture Age。

## 6. 其余动态层条目边界（无新候选）

- FX-03 / FX-06（粒子定义 53 字段 183 份；回放粒子段全 0，由渲染端按定义+时间推算）：R40 报告已结论粒子绘制接入受阻于混合状态与实例规则（FX-03 blend、FX-06 instance、FX-U-07），本轮未取得可离线实现的新依据。
- SP-13（受损层三通道 0.65 乘法变暗）、SP-18 / SP-27 / SP-28 / SP-29（描边 pass2、四通道 pass、每帧清零的屏幕空间缓冲、元数据来源）：触发门控与写入方未恢复，且 3D 场景精灵需要渲染端缓冲，本轮无新证据。
- OV-07 / OV-09（描边与受损层的像素级规则）：写明公式但门控未恢复；无依据不实现。
- OV-06（选中轮廓）：规范未解，维持不实现。

## 7. 产物清单

- `REPORT.md`（本文件）、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`。
- `cand/hpwin/hp-window-recompute.mjs`、`cand/hpwin/test.mjs`、`cand/hpwin/snapshot/app.js`、`cand/hpwin/snapshot/hp-window-drops.json`、`cand/hpwin/hp-window-events.json`、`cand/hpwin/hp-window-times.json`。
- `evidence/EXCERPTS.md`、`evidence/hpwin-rebuild.patch`。
- `results/`：hpwin-trial.json、id-ledger.json、id-ledger-captured.json、capture-hpstate.json、capture-hpstate-paused.json、capture-hpwin-rebuild.json、a7-hpbar-base.json、a7-hpbar-rebuild.json、hpwin-visible-counts.json、hpwin-targets.json、hp-damage-events.json。
- `shots/base/`、`shots/cand/`（18 帧参考位置截图）。
- `scripts/`：hpevents.mjs、hpwin-trial.mjs、hpwin.mjs、capture_merge_r46.mjs、transport.mjs、specs18.json、a7_hpbar_r46.py、armdis.py。
