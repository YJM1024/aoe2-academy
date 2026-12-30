# R45-HUD-GAP 报告：HUD/菜单可实现的引擎规则缺口静态取证

日期：2026-12-28　线：r45-hud-gap　范围：只做静态取证；本轮**不出候选**，未改 `public/`，未碰 `.git`，未删工作区文件，未启动浏览器、原版游戏或 Capture Age。

## 1. 结论

本轮把 R44 留下的 HUD-F-08-10（命令面板开合）补齐了关键一环：此前反汇编被截断的两个速率常数实际是 **+2000 与 −2000（像素每秒）**，并据此写清了四态动画状态机、按钮可见性切换和按钮回调。但开合位置所用的屏幕坐标语义（`xopen/xclosed` 相对哪个视口原点）尚未取得引擎代码依据，按「不以试凑代替依据」的原则**不出候选**，只把已证规则写入内部事实表 `results/panel-anim-facts.json`。其余 HUD-F-09-06、HUD-F-08-04、HUD-F-07-03/05/07、HUD-F-03-02、MEN-18 本轮未取得新结论，维持 R42/R44 口径。

## 2. HUD-F-08-10 命令面板开合：新证

### 2.1 对象字段（反汇编依据）

- 对象 = CommandPanel 控件对象，字段来自 `widgetui/commandpanel.json` Collection 的 `xclosed=1178 / xopen=2404 / xclip=560`。
- 初始化段 `0x103559f0c–0x10355a358`（`logs/region-10354e000.txt` 6203 行切片）把三个数值读成 float 存入 `+0x734/+0x738/+0x73c`（即 1844/1848/1852，与访问指令偏移吻合）。
- 动画状态字段 `+0x350`（848）：构造时 `str wzr`（`0x103552204`）初值 0。
- 控件指针：`+0x1e0`=ButtonCollapse、`+0x1e8`=ButtonExpand、`+0x1c8`=BackgroundLeft、`+0x1d0`=BackgroundRight、`+0x1f0`=Clipped（ctor `0x103551300–0x103551364`）。

### 2.2 每帧函数 `0x103554188`（`logs/frame-anim.txt`）

- `s0 = dt_ms * 0.001`（常数 `0x3a83126f`）→ 秒。
- state 1（展开中，`0x10355424c`）：`x = BackgroundRight[+0x38].x + s0 * +2000.0`（`0x44fa0000`）；若新 x ≥ xopen 则置 state=0、把 s9=xopen 钳位写回 `[+0x38]`；否则保留计算值（`0x10355426c`→`0x1035542f8`）。
- state 3（收拢中，`0x1035541b0`）：`x = x + s0 * (−2000.0)`（`0xc4fa0000`）；若新 x < xclosed 则置 state=2、钳位 xclosed 写回；否则保留计算值。
- state 0 / 2：不动，跳到 `0x103554308` 继续每帧其他更新。
- 写回时同时置 `+0x2e8`（重排标记）为 1，`0x1035542f8–0x103554304`。
- 此前 R44 误读 `0xbb060000 (−0.0020447)` 实为 `mov w9, #-990248960` 的十进制截断；按 raw word 还原应为 `0xc4fa0000 = −2000.0`。

### 2.3 按钮可见性与点击回调

- 初始化（`0x103552190–0x103552200`）：Collapse 可见（+0x68 setter call w1=1）、Expand 隐藏（w1=0）。
- 展开完成（→state 0，`0x10355428c–0x1035542f0`）：+0x68 setter(1)/+0x70 setter(0) 作用于 +0x480；+0x68 setter(1)/+0x70 setter(0) 作用于 +0x488；Collapse 显示、Expand 隐藏。
- 收拢完成（→state 2，`0x1035541ec–0x103554248`）：+0x68 setter(0)/+0x70 setter(0) 作用于 +0x480；+0x68 setter(0)/+0x70 setter(1) 作用于 +0x488；Collapse 隐藏、Expand 显示。
- 回调 `0x1035537e8`（`logs/btn-callback-a.txt`）：对 ButtonCollapse 置 state=3；对 ButtonExpand 置 state=1，并在 BackgroundLeft 的 userstate == 1 时写 `+0x88=1`（切 Extended 图）。`0x103553c98` / `0x103553d18` 是同一对回调的另一个入口（置 state=3 / state=1 并置 BackgroundLeft userstate=1）。
- 构造段 `0x103552040`：BackgroundRight 若 userstate == 1 则置 0，并把 `[+0x38]` 写入 xopen（初始展开态）。

### 2.4 仍未证（不出候选的原因）

1. `[+0x38]` 坐标的相对原点：BackgroundRight ViewPort 是 `TopRight (0,0,1888,413)`，若 x=2404 解释为右缘设计坐标 2404 → 左缘 2404−1888=516 design → 258 px，与实拍 [258..942] 吻合；但这是数值吻合而非引擎代码推导出的坐标变换，不能作为依据。
2. 收拢后 x=1178 时右面板被什么裁剪（左面板覆盖或 ClipArea），Clipped 的 `xclip` 语义（每帧 `0x103554328–0x103554360` 计算 x+w−xclip 写 `+0x54/+0x58`）尚未闭合。
3. BackgroundRight userstate 0→1（SingleSelection 与 RecordPanelTableFull）的切换写入点未找到。

## 3. HUD-F-09-06 速度倍率

补证：`0x102d01408` 递增函数为 `if (idx < 2) idx = 2; idx += 1`；`0x102d01424` 递减函数为 `if (idx <= 1) idx = 0; idx -= 1` → 下限 1；`0x103553a20` 在 index<4 时返回 `0xc2+index`。即 4 档索引 1..4。**倍率浮点表仍未定位**（本轮未新增依据），不出候选；R44 状态不变。

## 4. 未取新证的条目

HUD-F-08-04 四表锚点、HUD-F-07-03/05/07 记录行、HUD-F-03-02 观战图标、MEN-18 时间表页：本轮未取证（时间用于 HUD-F-08-10 的收口）。维持 R42/R44 口径。

## 5. 给 Lead 的台账建议

- HUD-F-08-10 仍为 PARTIAL，但可在 note 中更新：「已证：四态状态机、±2000 px/s 速率、按钮可见性切换、Expand 时 BackgroundLeft 切 Extended 图；未证：xopen/xclosed 屏幕坐标原点、Clipped 裁剪语义、BackgroundRight userstate 切换」。
- 无候选进入合并；建议下一轮若继续，专门追 `TopRight` ViewPort 到屏幕的坐标变换函数与 `Clipped` 的绘制期使用点。

## 6. 产物清单

- `results/panel-anim-facts.json`（结构化事实表）。
- `results/commandpanel.src.json`（原版 commandpanel.json 拷贝）。
- `logs/frame-anim.txt`、`logs/btn-callback-a.txt`、`logs/btn-callbacks-bc.txt`、`logs/ctor-panel-state.txt`、`logs/ctor-buttons.txt`、`logs/caller-delta.txt`、`logs/speed-index-incdec.txt`、`logs/speed-hint-text.txt`、`logs/region-10354e000.txt`。
- `scripts/ann.py`（沿用 R44 的反汇编注释脚本）。
- 清理：临时裁图 `/tmp/r45_*.png`、`/tmp/r45cmd_*.png` 已删；未启浏览器、未占 `.chrome-lock`。
