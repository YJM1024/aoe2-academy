# R42 控件与资源条状态接入（r42-controls）报告

日期：2026-12-28。目录：`playback/game-ui/work/r42/controls/`。基线：`playback/game-ui/public/`（app.js d5f8f71f…、app.css 868f40f1…、index.html ecaba693…）。未改动 public，未提交 git，未启动原版游戏或 Capture Age。

## 一、结论

本轮三项预定接入（命令按钮网格绘制、人口闪烁/闲置按钮状态机接渲染、资源条 Workers/IdleWorkers 数值）在当前回放数据与现有引擎证据下都不能进入正式实现：网格的显示/隐藏判据未在引擎中找到，按钮状态位到素材面的对应关系未证实，资源条数值所依赖的界面消息在当前回放数据里不存在。因此候选保持在基线状态（**与 public 逐字节相同，空 diff**），不提交任何会增加未证表现或伪造数值的改动。所有依据与未证边界留在本报告，供后续轮次继续取证。

## 二、逐项核对

### 1. CTL-07 命令按钮网格绘制：未接入（证据不足）

- 规范 CTL-07 与公版 `ctlButtonGrid()` 已按 `widgetui/commandpanel.json` 的 `BackgroundLeft/Buttons` 锚点给出 5 列×3 行（Button11…Button53）共 15 格，锚点 (45,90)、每格 80×80、步距 94、屏幕原点 y=873（设计像素 ×0.5）。
- 第一轮复核：`Buttons` 锚点下 JSON 无任何 `show/visible` 字段；`States` 为空；材质表为 `ButtonCmdIcon{Normal,Hover,Disabled,Active}`（面板级 `ActionButtonMaterial*` 同源），其基础面是空白底图，具体图标由运行期命令系统写入。**静态资源里没有任何可绘制的初始图标。**
- 回放模式下该区域由 `ReplayButtons` 占用（4 个复选框 + 14 个按钮，参考帧 01–20 可见）。「何时显示正常网格、何时显示回放按钮组、何时两者都隐藏」这一显示判据（`BackgroundLeft`/`BackgroundRight` 的可见性切换，或替代 `xopen/xclosed/xclip` 的动画状态）在 `commandpanel.json` 中只有 `xopen=2404, xclosed=1178, xclip=560` 三个数值（推测为面板展开收起的坐标量），**未定位到读取它们的引擎函数，也没有找到 ReplayButtons 与 Buttons 互斥的逻辑写入点**。
- 结论：在不造「默认图标/默认可见性」的前提下，网格不能绘制。边界：缺的是可见性判据与每格图标来源（策略/命令数据，静态资源中没有）。

### 2. CTL-11 状态机接渲染（Idle 四态闪烁、PopulationFlash）：仍不接渲染（映射未证、无触发数据）

- 纯函数已核对：`ctlResourceEvent` / `ctlResourceBlink` 与反汇编 `0x10362b8d4–0x10362ba78`、`0x10362b8ac–0x10362b9d8`（StartPopFlash 写 +720=now+0x4b0；StopPopFlash 清 0 并置状态位 bit3；LowPopWhileBuildingFlash 取 now%2000<1000 得 1/0 写 `[sp,#36]`）及尾部 `0x10362c6b8–0x10362c708`（diff=|+720−now|，period=(+720>now)?200:500，n=diff/period，`(state & ~8) | ((n&1)<<3)`）一致。**本轮回读反汇编再次确认了这四段实现。**
- 候选 `cand/app.js` 的 `ctlResourceBarDisplay` 已返回 `idleStateBits`（值为 0 或 8），但**没有把它映射到 Idle 按钮的四个材质面**：本轮对 `StateMaterials` 解析与状态字写入点的核对只能确认「状态字在控件 +0x2e0（十进制 736）」这一事实（`102a6d464` 置 bit3、`102a6d510` 清 bit2、`102a6d484` 清/置 bit3 的另一入口、`102a72xxx` 写 bit7 等），以及 `StateMaterials` 的键名（StateDisabled/StateNormal/StateHover/StatePressed/StateGroupActive）在构造函数 `102a6d5c8–102a6d884` 与 `102a7dcc8…` 中被解析成 128 字节条目存入控件 +144..152 容器；**未能把具体状态位编号与 StateNormal/Hover/Pressed/Disabled 四个键对上**。
- 另一个不可绕过的缺口：当前回放数据不产生 `StartPopFlash`/`StopPopFlash`/`LowPopWhileBuildingFlash` 三种字符串事件（全仓 grep 无发送方，`data/*.json` 无相应字段）。在没有事件触发的情况下，任何闪烁渲染都只能是静态的。常态下 Idle 按钮状态字为 8（ctor 与 StopPopFlash 都置 bit3），显示的是不含状态位的 `IdleVillagerNormal`（R41 已接入），当前静止画面无需改动。
- PopulationFlash：`ctlPopulationFlash(0)` 的纯值可见（+0x288==0 时可见，文本 "%d"），但文本数据来源仍是 U-2 未定，且其底色 `+0x88`（颜色 2/0）在 JSON 中只有 StateNormal，目标材质未确认，故不渲染。

### 3. CTL-10 / HUD-F-02-03 资源条 Workers、IdleWorkers：数据不存在，不造数

- 规范与反汇编显示：四资源 Workers（Wood/Food/Gold/Stone Workers）与 IdleWorkers 取自 `" MIR"` 消息体（偏移 0x30–0x3c、0x44），PopulationCount 为 "%d/%d"（+0x24/+0x4c），另 `0x484c513e` 消息供 PopulationFlash/AgeUp 文本。
- 本轮复核数据层：`data/hud-extra.json`、`data/hud-players.json`、`data/hud-layout.json` 及游戏回放数据中无 `MIR` 字段，也无 `workers`/`idleWorkers` 字段（grep 无命中）；`public/app.js` 仅含 R30/R40 引入的纯函数（`ctlMirMessage` 等），无任何 MIR 报文实例。**结论：当前回放文件不携带界面消息，Workers/IdleWorkers 数值无法取得，按规范不绘制假数。** 当前资源条仍只显示四资源主数值与人口（与 public 一致）。
- 缺什么：需要原版描包或 Capture Age 运行时抓取 `" MIR"` / `0x484c513e` 报文（或定位发送方）才能接入；静态资源与现有回放中均无此数据。

### 4. 其他条目（CTL-04 多选统计、CTL-12 AgeUp 四态等）

- CTL-04 需要多选集合，当前查看器 `ST.selectedId` 为单选，且多选高亮/统计数据来源未证。
- CTL-12 AgeBar 进度已按既有 ageBarState 接入；AgeUp 四态需要 `+0x294/+0x29c`（同属 MIR 数据），不接。R41 已说明 AgeTextLabel 描边无像素换算依据，不发明。

## 三、自测结果

- `node --check cand/app.js`：通过。
- 现有 `scripts/unit.mjs`（ageBarState 纯函数）：ALL PASS (16)。
- 新增 `scripts/ctl_pure_selftest.mjs`（不启浏览器，从 cand/app.js 抽取 CTL 纯函数并调用内置 `ctlSelfTest()`）：**ALL PASS (9)**，结果 `results/ctl-pure-selftest.json`。覆盖队列布局、生命/蓄力、回复图标、人口闪烁、Start/StopPopFlash、blink 奇偶、MIR 无数据返回 null。
- 快照一致性：`cand/app.js`、`app.css`、`index.html` 与 `public/` 的 sha256 逐项相同；`results/cand-app.diff` 为 0 行（空 diff）。因此不需要重跑浏览器冒烟与交互探针——候选与当前默认行为完全相同（没有可回归的改动）。
- 候选快照文件数 22（含 audio* 等原样复制），本轮未改其中任何一个字节。

## 四、未证边界与下一步取证方案

1. **按钮状态位→材质面映射**：继续在 `full-disasm.txt` 中追 `StateMaterials` 五个键写入后的容器（控件 +144..152，条目 128 字节）如何被绘制路径选中；候选方向是在控件渲染/取材质函数中找读取 +0x2e0 或查表索引的调用点。现有证据只到「解析入表」与「状态字写位」，未到「按位取面」。
2. **正常命令网格/回放按钮组的显示判据**：在 `commandpanel.json` 的 `xopen/xclosed/xclip` 与 `BackgroundLeft/Right` 可见性写入点取证；以及一次正常对局（非回放）参考帧中网格是否带图标。
3. **MIR 消息**：需运行时抓取或定位发送方 `0x10362c8ac` 的调用链（前四轮已扫描 594 处 `ldr xR,[xR,#0x40]; blr` 无果），或向 Capture Age 对照。
4. 未测/未做：未启动原版游戏或 Capture Age；未做 Windows 对照；未改任何代码，因此无性能与内存影响。

## 五、清理与文件

- 清理：删除本轮自建临时图片 `tmp/n.png`、`tmp/d.png`（sips 尝试产物，10138 B×2），详见 `CLEANUP-LOG.md`。
- 文件：`cand/`（基线快照，与 public 相同）、`scripts/ctl_pure_selftest.mjs`、`scripts/probe_idle_faces.py`（PIL 不可用，未产出结果，仅留脚本）、`scripts/` 其余为原有测试脚本拷贝、`results/cand-app.diff`、`results/ctl-pure-selftest.json`、`REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`。
