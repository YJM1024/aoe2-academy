# R39 时代升级进度条实现报告（r39-agebar2）

## 结论

时代区域（红条、升级盾牌、时代文字）已按原版引擎的规则重做：进度直接取自录像记录的升级研究进度，文字与盾牌在升级前后自动切换，位置与素材取自原版界面定义与游戏自带资源。候选文件尚未并入正式版本，等待 lead 审定。

## 规则依据（每条均可追溯）

1. 时代文字：原版按「当前时代索引 + 是否正在升级」取文字，升级期间显示目标时代，否则显示当前时代（反汇编 0x10362c418，CTL-12）。
2. 红条：原版把升级进度限制在 0 到 1 之间，再画到进度条上（同上，ProgressBar 写值点）。
3. 盾牌：原版按当前时代行取对应盾牌图（`trunc(+0x294*3)`，四态表）；升级期间盾牌保持当前时代的图，文字已经显示目标时代。
4. 数据来源：录像的科技动作行（研究中）记录了升级研究进度；升级所需时间取自游戏数据（130/160/190 秒对应三个时代升级）。两者相除得到 0~1 的进度。原版面板里那三个数值来自录像不记录的消息，因此不能直接读取，只能用同一份研究进度还原；该方法在三个升级窗口逐步与旧实拍红条长度吻合（19 个断言）。
5. 布局与素材：红条与文字框取界面布局定义（625,15.5,189×26 与 625,15.5,190×25），红条底纹用游戏自带的 AgeBar 纹理拉伸；盾牌取 AgeUp 矩形（564.75,0.5,70.5×61）与游戏自带的 CivAfriShield / CivAsiaShield 当前时代 Normal 图。

## 改动范围（候选三文件）

- `cand/app.js`：重写 `ageBarState(f, p1)`（数据驱动，取代旧的按时间窗口拟合）；`drawHudText` 与 `updateHUD` 调用新签名；`updateHUD` 驱动 `#age-bar` / `#age-bar-fill` / `#age-shield`；`getState` 的 hudVisibility.ageBar 使用新签名。
- `cand/index.html`：插入 `#age-bar`（含 `#age-bar-fill`）与 `#age-shield` 两个元素，替换 R28-C6 的移除注释。
- `cand/app.css`：新增 `.age-bar` / `.age-bar i` / `.age-shield` 三条样式。
- 未改 `playback/game-ui/public/`；未提交 git。

## 验证

- `scripts/unit.mjs`：16/16 通过（边界：无玩家、未知时代、进度为 0、已满、跨时代、无数据帧等），结果 `results/unit-report.json`。
- `scripts/assert_agebar.mjs --variant cand`：19/19 通过（16 个关键帧状态 + 9 个 DOM/素材断言），结果 `results/assert-agebar-cand.json`，日志 `logs/assert-cand.log`。
  - f494 静态黑暗时代；f495–1533 封建时代进度 0.14%→99.92%；f1534 起静态封建时代；
  - f5934–6436 城堡时代进度 0.10%→99.87%；f6437 起静态城堡时代；
  - f7725–8464 帝王时代进度 0.13%→99.86%；f8465 起静态帝王时代；
  - 红条矩形实测 625,15.5,189×26；填充宽 = 进度×100%；盾牌矩形 564.75,0.5,70.5×61，四张图均加载成功；时代文字框 625,15.5,190×25。
- `--variant base` 基线：正式版无 `#age-bar` / `#age-shield` 元素，时代文字来自旧的按时间拟合（f495 仍显示黑暗时代），证明候选改动确实改变了行为。结果 `results/assert-agebar-base.json`。
- 截图四帧（1425/1534/6304/8465）× 候选与基线共 8 张于 `shots/`。候选 f1425 与参考实拍（ref/top-01.png）红条右缘位置一致（~815）。

## 未决/范围外

- 盾牌只取到 Normal 态；原版 AgeUp 按钮的悬停/按下态（AgeupCastleAge 等材质未提取）不在本次范围。
- 原版 +0x298 也在列举/切换时由游戏内部计算，录像不记录；本实现用同一份研究进度，属还原而非直读，已注明。
- 时代索引沿用 hud-players 的 age 字段（与游戏在该帧的时代一致）。

## 文件清单

- `cand/` 三个候选文件；`diff/*.diff` 对正式版的三份差异。
- `scripts/assert_agebar.mjs`、`scripts/unit.mjs`、`scripts/pngmeasure.mjs`（像素量测）、`scripts/r30_lib.mjs`、`scripts/transport.mjs`、`scripts/scan_age_tech.py`（取证）。
- `results/`、`logs/`、`shots/`、`ref/`。
- 复跑断言前需重建快照：`tmp/snap-cand/` = `cand/` 三文件 + 正式版其余文件；`tmp/snap-base/` = 正式版 `public/` 三文件。快照副本与浏览器缓存已按清理规则删除。
