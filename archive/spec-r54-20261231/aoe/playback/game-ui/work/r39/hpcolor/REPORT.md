# R39-OV-04 血条颜色候选报告（r39-hpcolor）

**结论**：原版血条颜色过去被当作「无法从静态资源复现」而整体不画（默认模式下 `colorUnverified` 跳过，屏幕上一条血条都没有）。本轮从游戏程序的调用链上把颜色重新接回：颜色由三张固定的索引表加游戏自带的调色板文件决定，运行时按玩家编号取表 A 的一格，经典模式取绿填充与红底槽。候选默认模式能在真实回放帧上画出不同玩家的不同颜色血条，旧拟合对照路径（`?hpcolor=fit`）原样保留且不参与默认渲染。**仍有未证边界**：颜色混合状态未能从静态证据确定（见第 5 节）。

候选：`cand/app.js`（394 628 字节，SHA256 `0e12652b268ea8ce44a2ba26b0cf6d69e72ad522a0ca2096f712fbc667fc6125`），基线为 `playback/game-ui/public/app.js`（6666a116…），`node --check` 通过。补丁：`diff/app.js.diff`（相对 public 的 `diff -u`）。

## 1. 改动清单（cand/app.js 行号）

| 位置 | 改动 |
|---|---|
| 1672–1686 | 新增 `HP_R39`：`ALPHA: 0x80`、`PAL`（original.pal 中本轮用到的索引→RGB）、`TABLE_A`（16 个槽位）、`CLASSIC {fill:241, trough:36}`、`FRAME_INDEX: 0`、`FLASH_FILL:255, FLASH_TROUGH:130` |
| 1687–1691 | `hpRgba256(hex, alphaByte)`：把调色板 RGB 与高字节 alpha 合成 canvas `rgba()` 字符串 |
| 1754–1775 | `HPCLASSIC`（`?hpclassic=1`）；`hpBarColor(owner)` 重写：`?hpcolor=fit` 走旧拟合路径（`fit:true`）；默认按 `playerOf(owner).k` 映射表 A 槽位（玩家号 1..8；无玩家对象或玩家号越界 → 槽 0 = 255 白），返回 `slot/fillIndex/troughIndex/frameIndex/alpha/troughHex/frameHex`；经典模式 fill 241、trough 36。旧 `HP_R30.COLORS` 保留，仅供 `?hpcolor=fit` |
| 1777–1816 | `drawHpBars`：`hpBarSpec` 输出新增 `fitColor/slot/fillIndex/troughIndex/frameIndex/alpha/colorCss/troughCss/frameCss`；`fitColor` 路径保持旧画法（不透明黑底 + 拟合色）；默认路径按 SubmitStatusBar 的次序画三段：外框整矩形（frame 索引 0）→ 内凹边框的内矩形（trough）→ 按血量比例从左侧填充的内芯（fill），三段均 `rgba(...,0x80/255)`，canvas 默认 source-over |
| 1817–1828 | 受击闪条：不动（仍只画白色填充条）。闪条颜色证据见第 6 节，本轮未接入 |
| 4866 起 | `getHpState()` 未改；默认模式下 `ST.hpBars` / `ST.hpDiag.bars` 现在包含带颜色字段的条目，`skipped.colorUnverified` 不再出现 |

没有改几何、可见性判定、受伤窗口、模式/观察者 API、迷雾过滤、src/lib 数据或任何其它模块；`public/`、`merge-probe`、`merge` 未动。

## 2. 依据（引擎静态证据）

1. **颜色来源链**：`SetHealthBarColors` `0x10340b2a4` 为实体写入三个颜色索引：`[e+0x638]` 填充、`[e+0x63c]` 底槽、`[e+0x640]` 第三（外框）。`SubmitStatusBar` `0x1029145c4` 把索引变成 `table[index]` 并用高字节做 alpha：`w1 = fill|0x80000000`、`w2 = trough|0x80000000`、`w3 = 0x80000000`。三个顶点色都带 0x80 alpha。
2. **着色程序**：`HUDStatusBars_vs` 只做 `mad o0 = v0*cb0[0] + (-1,1,0,1)`、`o1 = v1`；`HUDStatusBars_ps` 为 `mov o0 = v1`（顶点色直通），颜色全部来自 CPU 顶点数据，与 `p1-spec/p1-overlays` 的 OV-02 结论一致。
3. **表 A `0x104654590`**（16 个 32 位字，逐条读自 `work/r39/overlays-evidence/cand/hp-color-tables.json`；对照 `original.pal`，其 SHA256 `08251deb…`）：

   | 槽位 | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11–15 |
   |---|---|---|---|---|---|---|---|---|---|---|---|---|
   | pal 索引 | 255 | 20 | 36 | 241 | 243 | 251 | 252 | 13 | 85 | 255 | 13 | 255 |
   | 颜色 | #ffffff | #4a79d0 | #ff0000 | #00ff00 | #ffff00 | #00ffff | #ff00ff | #575757 | #ffb415 | #ffffff | #575757 | #ffffff |

   槽位 = 玩家号（0 为无玩家/Gaia，1..8 为玩家 1..8；9..15 为填充 255 白）。`playerOf(owner).k` 即玩家号；旧 `colorIdOf(owner)` 是玩家色下标 `c = k − 1`，不能直接当槽位，因此本轮多了从玩家号到槽位这一层映射。三张其它表（B `0x1046545d0`、C `0x104654610`、D `0x104654650`）的调用点本轮未定位，默认与经典路径均未使用，见第 6 节。

4. **经典模式颜色**（设置键 `0x49 == 1`）：填充字节 `0x104d38164 = 241` → #00ff00；底槽 `+0x163 = 36` → #ff0000。由 `?hpclassic=1` 打开，默认关闭。
5. **默认底槽与外框**：默认路径底槽字节为全局 `0x1059ef8f0`；全反汇编 8 处引用均为读取、无写入点，因此其值取零 → 索引 0 → pal[0] #000000（带 0x80 alpha）。外框第三索引恒为 0（w3 = 0x80000000）→ pal[0] #000000 0x80。
6. **调色板数值**：表内索引经 `original.pal` 查得十六进制，与旧参考实测的三个值（#4a79d0/#ff0000/#ffb415，分别对应玩家 1/2/8）一致，可作为旁证；本轮默认值是查表得来的，不是拟合来的。

注：旧 `R30-HP` 报告说「外框透明」是当时对 `0x80000000` 的误读（把它当纯 alpha，实际是索引 0 加 0x80 高字节）；本轮按 `SubmitStatusBar` 实际写法处理。

## 3. 自测证据

环境：无头 Chrome，1920×1080，deviceScaleFactor 1，快照为 public 全量目录加候选 app.js（`tmp/snap-cand`，已删）；无头 harness 为 `scripts/probe_hpcolor.mjs`、`scripts/r30_lib.mjs`、`transport.mjs`。

### 3.1 探针 `scripts/probe_hpcolor.mjs` → `results/probe-hpcolor.json`，`SUMMARY probe-hpcolor 12/12 pass=12 fail=0 na=0 ok=true`

| 检查 | 结果 |
|---|---|
| 默认，帧 1463（hd-02） | `diag.bars = 2`：实体 2813、3744，均 owner 1，color #4a79d0（槽 1 = pal[20]），`colorId=0`，`fillIndex=20`，`troughIndex=0`，`frameIndex=0`，`alpha=128`；`skipped = {offscreen: 2}`，无 `colorUnverified`，无 `colorInferred` |
| 默认：`diag.bars` 非空且与 `hpBars` 相等 | 通过 |
| `?hpcolor=fit`，帧 1463 | 2 条，`fitColor:true`，颜色 #4a79d0（旧路径逐字节等价），`fillIndex/troughIndex` 为 null |
| `?hpclassic=1`，帧 1463 | 2 条，#00ff00，`fillIndex 241`、`troughIndex 36`、`trough #ff0000`、`frameIndex 0` |
| `always` 模式、viewer 1，多帧取 owner 与颜色 | f1463：62 条，owner {1,2}，#4a79d0/#ff0000；f2000：63 条，{1,8}，#4a79d0/#ffb415；f3000：82 条，{1,2,8} 三色；f5000：153 条，{1,8,6,2}，#4a79d0/#ffb415/#ff00ff/#ff0000。全部满足 `color == PAL[TABLE_A[slot]]` |
| 边界帧 0、9486 | 可 seek 到 `frame == dataFrame`，`getState().errors` 为 null，无异常，截屏 `shots/hpcolor-edge-f0.png`、`…f9486.png` |
| 全程控制台 | consoleErrors 0、exceptions 0、logErrors 0、httpErrors 0 |

**局限**：选中态一项未命中——`listHitEntities(600)` 找到 owner 8 的实体 4034 并选中，但该实体不在当前帧血条集合内（血条数 56→56，无选中条），所以「选中后血条样式」这一项本次没有画面证据，也没有改动相关逻辑。

### 3.2 像素量测 `scripts/measure_hp.py` → `results/pixel-measure.json`、`results/pixel-stats.json`

对照截屏：`shots/hpcolor-nobars-f1463.png`（同一帧 `setHpMode('none')`）、`hpcolor-default-f1463.png`、`hpcolor-classic-f1463.png`、`hpcolor-fit-f1463.png`；合成图 `shots/crop-f1463-nobars-default-classic-fit-3x.png`（左起：无血条 / 默认 / 经典 / fit，3× 放大）。

- 相对无血条图，默认与经典各改变 462 像素，边界框 (1304,472)–(1342,732)，只覆盖两条血条；默认与 fit 的差异同样为 462 像素（即默认不再画旧不透明三色）。
- 条 2813：x=1310.19、y=472、w=32、h=7、border=2、ratio=0.94。抽样（背景→默认→经典）：
  - 外框区（x+1）：(204,150,86) → (102,75,43) → 同默认（≈背景×0.5，符合黑色 rgba 0x80 source-over）；
  - 底槽区（x+30）：(215,156,92) → (53,39,23)（≈背景×0.25：外框与底槽各叠一次黑色 0x80）→ 经典 (181,39,23)（红底两次叠加）；
  - 填充区（x+15）：(216,156,92) → (64,80,115)（≈0.5×背景 + 0.5×蓝再经前一层黑 0x80）→ 经典 (91,147,11)。
- 条 3744（x=1304.43、y=726、w=32、h=7、ratio=0.92）同样：底槽 (208,152,93)→(52,38,23)，填充 (213,168,99)→(63,82,116)，经典填充 (90,149,12)、底槽 (180,38,23)。
- 数值与 canvas source-over + alpha 128/255 的预期一致，说明三段确实按「外框→底槽→填充」顺序以半透明叠加，没有出现旧版的纯黑实心外框。

### 3.3 回归冒烟 `r39_smoke.mjs --snap tmp/snap-cand --out r39-hpcolor-smoke`

`SUMMARY r39-hpcolor-smoke 36/36 pass=36 fail=0 na=0 ok=true`（`results/r39-hpcolor-smoke.json`，`logs/smoke.log`）：无头启动、菜单、速度、调试接口等既有交互全部通过，无运行时异常、无网络失败。

## 4. 决定记录

- 默认血条颜色采用表 A 按玩家号取色（1–8），槽 0（无玩家/Gaia）取白；与旧实现不同，不再把未证颜色一律跳过。
- 默认底槽与外框为黑色 0x80（由「全局字节无写入点」推出值 0 → pal[0]），**不是**旧 R30 的实心黑。
- 经典颜色只在 `?hpclassic=1` 下启用，默认关闭；这是设置键 0x49 的对照开关，不改 `HP_R30.MODES` 的语义（MODE 仍控制可见性，不控制颜色）。
- `?hpcolor=fit` 保留旧拟合色与旧画法，仅作对照；默认路径的 `colorInferred` 必为 false。
- 三段叠加暂按 canvas source-over、alpha 0x80/255 实现（依据是顶点高字节 0x80 与三段绘制次序；混合状态本身未证，见第 5 节）。

## 5. 未证边界

1. **混合状态**：静态未能确定原版 D3D11 混合描述是 `SRC_ALPHA/INV_SRC_ALPHA` 还是其它（premultiplied 等）。当前按 canvas 默认 source-over 实现，像素量测只能证明实现与 source-over 数学一致，不能证明与原版混合一致。若后续拿到 D3D 状态块（blend desc 位于 D3D 设备创建路径，本轮未追），需要复核 alpha 是否应改 premultiplied。
2. **另外三张色表（B/C/D）的用途**未定位：本轮只在调用点上证实了表 A 与经典两字节；是否存在「高亮/选中/同盟/敌方」等场景走 B/C/D，未知。
3. **外框与底槽在高亮（选中 / 鼠标悬停 / 受伤闪条）时的取值**：`0x104d38000` 一段运行期字节里除 fill 0xff 外还有 trough 0x82；提交路径在选中/受击时是否改写三个索引未逐一核实。
4. **受击闪条的混合与两段颜色**：证据显示闪条 fill 为 0xff（白）|0x80000000、trough 为 0x80000082（索引 130）+0x80000000、frame 0x80000000；但 `drawHpBars` 的闪条段仍为 R30 的「仅白色填充」（由 `r.fl`/`ST.hpFlash` 驱动，行数据默认无值）。本轮未改闪条，属 OV-04 后续项。
5. **运行期其它覆盖**：`SetHealthBarColors` 的其它调用者（例如镜头/隐藏状态下的临时覆写）未完整枚举。

## 6. 复核入口

- 代码：`cand/app.js:1672–1691`（HP_R39 + hpRgba256）、`1754–1775`（HPCLASSIC / hpBarColor）、`1777–1816`（三段绘制）。
- 差异：`diff/app.js.diff`。
- 证据：`work/r39/overlays-evidence/cand/hp-color-tables.json`（表 A–D 原文字）+ `work/r39/overlays-evidence/REPORT.md`（若需上游说明）；反汇编文件见 `work/p1-spec/p1-overlays/evidence/disasm/`（HUDStatusBars_vs/ps）。
- 自测：`scripts/probe_hpcolor.mjs`（结果 `results/probe-hpcolor.json`、`logs/probe.log`）、`scripts/measure_hp.py`（`results/pixel-measure.json`、`pixel-stats.json`）、`scripts/r39_smoke.mjs`（`results/r39-hpcolor-smoke.json`）；截屏与合成图在 `shots/`。
- 运行方式：`R30_MIN_FREE=150 node scripts/probe_hpcolor.mjs`（需要 `tmp/snap-cand` 为 public 全量副本加候选 app.js）；`--snap` 可改指向别的快照目录。

## 7. 清理

- 删除 `tmp/chrome-r30/`（无头浏览器 profile，探针与冒烟产生的用户配置/缓存）与 `tmp/snap-cand/`（可重建的 public+候选快照副本）；`tmp/` 现为空目录。清理记录追加在 `playback/game-ui/work/CLEANUP-LOG.md`。
- 保留：`cand/`、`diff/`、`scripts/`、`results/`、`logs/`、`shots/`、`REPORT.md`。
- `playback/game-ui/public/` 未改；未提交 git。
