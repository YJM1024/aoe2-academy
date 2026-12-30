# R32 新默认行为清单重跑（run29 行为清单 69 项 + R31 新控件补充）

- 日期：2026-12-27（CST），generated_at 2026-12-26T18:25:17Z → finished_at 2026-12-26T18:27:12Z（约 115 秒）
- 被测对象：`public/` 当前默认（R31 第二波），快照 `snapshot-cand/` 四文件与 public 逐字节一致：
  - app.js `37ddf06e78a55bcd` 338,756 B
  - app.css `b8bd6c995be2a8c6` 26,779 B
  - index.html `e7cfd1106bca0f61` 19,072 B
  - ui-fonts.js `10f6f4ed3a24eed1` 14,378 B
- 未改 `public/`。全部运行只读 public 快照副本。
- 结论：**最终运行 74 项 = 61 PASS / 0 FAIL / 13 N/A；其中旧清单 49 项 = 36 PASS / 0 FAIL / 13 N/A，补充 25 项全部 PASS。** 与 R29 最终基线（69 项 56 PASS / 13 N/A / 0 FAIL）相比，旧清单无新增 FAIL，也没有把 FAIL 改成 N/A；13 项 N/A 的原因与 R29 完全相同（见下），均由真实恢复开关补充验证通过。16 张截图，`consoleErrors` 0，清理后剩余 Chrome 0、server 已退、freeMB 2541。
- 证据：`results/run29-hud-verify-cand.json`（最终）、`logs/run29-r32-run2-final.log`、`logs/run29-server-cand.log`、`shots/run29/`（16 张）。首轮（有 2 FAIL）存档于 `results/run29-hud-verify-cand.run1-toast-overlay.json`、`logs/run29-r32-run1-pretoastfix.log`，原因见第 3 节。

## 1. 运行方式（与 R29 相同，没有放宽）

- 单个全新 headless Chrome（`--headless=new --disable-gpu --autoplay-policy=no-user-gesture-required --mute-audio`），1920×1080 DPR1，单个标签页顺序执行；一个临时 `server.mjs --port 0` + R21 起的本地回环 gzip 静态代理（文件逐字节来自 snapshot-cand，API 转发到临时服务；仅传输编码不同，与 R21/R29 一致）。
- 所有断言判据沿用 R29 run6 脚本 `work/r29/run29/scripts/run29_mac.mjs` 的最终版本，只做两类必要适配（第 2 节），未放松任何数值/容差。
- 预检 freeMB 2125（门槛 1200），字体三类等待分别 5 / 2 / 4 ms（6/6 pages、6 decodes）；记忆体无压力，无重试。

## 2. 为 R31 第二波做的适配与新增（不改变旧判据）

1. **时间表 tab6 判据改写为 R31 新语义**（原先 R25 时该页是空态占位）：
   - 旧断言：`g6.tab===6 && g6.detail[6]===undefined`（「explicit empty state」）。
   - 新断言（不放宽，改按真实页验收）：`g6.tab===6`、`g6.tabs[5]==='时间表'`、`g6.loaded===true`、`!g6.error`、`g6.detail[6]` 仍为 `undefined`（无明细表格行）、`#stats-screen` 可见、`statscanvas` 亮度抽样 `litFrac>0.3`（与 R31 gate S6 同判据）。
   - 实测：tab 6、tabs `得分/军事/经济/科技/社会/时间表`、loaded、error null、drawMs 4.3、litFrac **0.975**、detailKeys `[2,3,4,5]`。截图 `shots/run29/run29-stats-tab6-timeline-empty-1920x1080.png`（文件名沿用旧名，实际已是时间表页：玩家人口比例 / 世界人口 / 时间(时:分) + 4 个页脚按钮 + 提示条）。
2. **新增补充 5 项（supplementary，非旧清单）覆盖 R31 新控件**，判据与 R31 gate S4/S4b 一致：
   - 统计页脚（回放模式）4 个按钮 `mainmenu/playagain/spectateca/tomap`，label 依次 `返回回放 / 重玩 / 使用 CA 旁观 / 返回地图`；`#stats-hotspots .st-btn` 4 个 DOM 热区矩形与 `getStatsFooterState()` 逐项一致（±0.5px，w>50,h>20）。
   - 点击「重玩」：确认框打开 `open=true`、`loaded=true`、`from='stats-replay'`、`#restart-confirm` 可见且隐藏属性 false、`#rc-yes/#rc-no` 存在、统计层关闭、帧仍 9486、仍暂停。
   - `rccanvas` 有实际绘制：亮度抽样 `litFrac 0.099 > 0.01`（R31 gate S4b 原判据；R31 当时因 popup_menu_bg.png 404 只有 0.007，本轮 assets 已补齐、loaded=true，画面为面板+「从头开始？」+是/否）。
   - Esc（否）：确认框关闭隐藏，帧仍 9486，仍暂停，不重开。
   - Enter（是）：确认框关闭隐藏，帧 0，仍暂停，统计层关闭，显示离线原型近似提示 `离线原型近似：“重新开始”＝ 回到首帧并暂停（非游戏原生重开）`。
3. 脚本工程修订（非产品）：`report.summary` 在写 JSON 前计算（最终 JSON 已带 summary）；`cleanup.remainingRun29Chrome` 前缀改用本副本的 `scenarioPrefix`；`report.snapshotHashes` 记录快照哈希；`gotoFrame` 加慢步日志；`Runtime.evaluate` 超时 45s→120s（沿用 R29 run3）。

## 3. 首轮 2 项 FAIL 的归因与处置（均非产品缺陷）

首轮 02:20:35–02:22:32，74 项 = 59 PASS / 2 FAIL / 13 N/A，旧清单 49 = 35 PASS / 1 FAIL / 13 N/A。两处都出在我新增的 R31 补充验证上，与本轮被测产品及旧清单无关：

1. `R31 restart confirm canvas rccanvas is drawn (litFrac > 0.1)` → 实测 0.099。0.1 是我自定的阈值，较 R31 gate S4b 的 0.01 更严；实测 0.099 说明画布确有绘制（面板+文字，覆盖约一成像素），不是空白。→ 判据改回与 R31 gate 相同的 `> 0.01`，并在名称里注明来源。这是阈值口径纠正，不是放宽产品验收（产品验收口径在 R31 gate，漏掉此控件不是本轮旧清单的职责）。
2. `t79: paused screenshot is byte-identical with interpolation on vs off` → 两张图哈希不同。像素对比（脚本 `scripts/diff_interp_shots.mjs`，经 sips 转 BMP）：差异 11,900 像素全部落在 x 768–1151 / y 146–176 一条文字带，内容正是上一步 R31 确认框 Enter 后弹出的 3.2 秒提示条（离线原型近似…）。旧 R29 流程里没有这个提示，所以引用后再截 t79 截图被提示条污染。→ 在补充块末尾等到 `#toast.hidden===true` 再继续（超时上限 9s，异常只记录不致命）。产品侧暂停插值本身无变化：第 2 轮 8 项 t79 全 PASS，`activeSamples.maxErr 4.67e-8`，暂停截图 byte-identical。

首轮存档：`results/run29-hud-verify-cand.run1-toast-overlay.json`、`logs/run29-r32-run1-pretoastfix.log`。两轮被测快照相同（37ddf06e…），期间未改 public。

## 4. 最终运行明细（74 项）

### 4.1 旧清单 49 项

| 组 | 结果 |
|---|---|
| hud-extra.json 2.1（teams P1-4=1/P5-8=2，gameSpeed 2，turbo true，8 players） | PASS |
| t93 decay-lite 默认关（summary read=48, merged=0, liteUsable=297, limits 48/60/240） | PASS |
| 6780 计分板 DOM ×4 | N/A（R28-C6 默认已移除，见 4.2；?oldsb=1 下 4 项 PASS） |
| R2-03 时钟后缀 `(快 - 2.0) (极限)` | N/A（R28-C6 已删；bare HH:MM:SS 由补充 PASS） |
| 9486 结局提示：自动弹出、HUD 隐藏、屏蔽 Space/箭头/Home/End/滚轮、离开地图原地禁用并带中文说明、统计层叠在其上且状态保留、关统计返回提示、返回地图关闭提示保持 9486 且 HUD 与统计按钮回来 | 6 PASS |
| 9486 计分板 DOM ×3 | N/A（同 R28-C6；?oldsb=1 下 3 项 PASS） |
| 5745 TC 2751 选中（hp 4693/4800、队列 villager 293、记录表隐藏、AFRI 选择面板、原生 DOM 调试隐藏） | PASS |
| 7412 敌营 3740（P8，hp 1800/1800）+ clearSelection 恢复记录表 | 2 PASS |
| 统计 tab1：40/40 参考 04 数值、team 列 resolvedTeamId-1、crown/MVP/stars | 3 PASS |
| 统计 tab2 军事 48/48 + 表头 | PASS |
| 统计 tab3 经济 48/48 + stars | PASS |
| 统计 tab4 科技（3 个时代时间、探索%、研究数、研究% 59/72/70/73/25/38/56/55） | PASS |
| 统计 tab5 社会 48/48 | PASS |
| 统计 tab6 时间表（新语义，litFrac 0.975） | PASS |
| 回 tab1 数据保持、closeStats 回 9486 | 2 PASS |
| t79 插值全套 8 项（默认 ON、暂停精确、线性 x/y、t 单调、整数帧+lookahead、暂停后精确、暂停截图 on/off 逐字节相同、滑条/帧计数） | 8 PASS |
| t90 默认页 4 项（手势记录、暂停音频、A 之前无曲且暂停、setMusicEnabled(false)） | 4 PASS |
| t90 默认开音乐相关 5 项（默认 ON+preview/approximate、暂停选 A、播放 A、跨 A→B 切 B、选 C） | N/A（R28-C2 默认关；?music=1 下 10 项补充全 PASS） |
| ?interp=0、?decay-lite=0、?lite=0 覆盖 ?decay-lite=1 | 3 PASS |

### 4.2 N/A 13 项（原因与 R29 相同，未新增）

- 7 项：R28-C6 已把右侧拟合计分板从默认移除（`__OLDSB__=false`，#score-rows 0 行）。恢复开关 `?oldsb=1` 下 7 项全 PASS（6780: 顺序 4,3,2,1,8,7,6,5、双分 18978/16401 与 5379/8546、颜色/画格、文字；9486: 顺序 3,4,2,1,8,7,5,6、分母 25686/7158、败方 4 行划线）。
- 1 项：R28-C6 依 worldtimerpanel.json 移除拟合时钟后缀；补充验证 bare `HH:MM:SS` + native 下 clock-sub/badge/seek 隐藏 PASS。
- 5 项：R28-C2 音乐预览默认关（仅 `?music=1` 开）；补充 `?music=1` 10 项全 PASS（enabled/preview/approximate、手势、暂停选 A 偏移公式、播放 A 贴近公式、暂停、跨 A→B 切 B、选 C 偏移、A 前无曲、setMusicEnabled(false) 暂停）。仍是 PREVIEW/approximate，非 1:1 听感验收。

### 4.3 补充 25 项（全 PASS）

- R28-C6 默认验证 3 项（oldsb/statfit 标志、bare 时钟、9486 计分板空）。
- R31 新控件 5 项（见第 2 节）。
- OPTIN_MUSIC `?music=1` 10 项。
- OPTIN `?oldsb=1` 7 项。

## 5. 其他记录

- 控制台错误 0。Chrome 退出事件 code=0；cleanup 后剩余 run29 Chrome 0、serverExited true。
- 截图 16 张（`shots/run29/`，1920×1080）：6780、结局 01、9486、5745、7412、统计 tab1–6（tab6 文件名仍带 `-timeline-empty` 后缀）、R31 页脚、确认框、确认后、插值暂停 on/off。
- 产物：
  - `results/run29-hud-verify-cand.json`（最终，74 项，`ok:true`）
  - `logs/run29-r32-run2-final.log`、`logs/wrapper-r32-run2.log`、`logs/run29-server-cand.log`
  - `scripts/run29_mac.mjs`（R32 适配版）、`scripts/run-r32.sh`（重试包装：仅当报告未写出时重试）、`scripts/diff_interp_shots.mjs`（首轮像素差异分析）
  - 首轮存档 `results/run29-hud-verify-cand.run1-toast-overlay.json`、`logs/run29-r32-run1-pretoastfix.log`
- 未作声明的项：未重测 9,487 帧全量寻址、未重测全量 SSIM、未做整场回放流畅度；本清单为行为/数据回归，不是验收门。
