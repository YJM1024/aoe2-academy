# R30-TIME 报告：时间基准、回放推进与显示派生量（P0 第 9 项）

- 轨道：`r30-time`（wave1，快照 `playback/game-ui/work/r30/wave1/r30-time/snap/`）
- 依据规范：`work/p1-spec/p1-state/SPEC-FINAL.md`（ST-01..09、ST-20..26、ST-30..38、PR-01）；`work/p1-spec/p1-arch/integration/HANDOFF-TO-DEV.md` 第 9 条
- 改动文件：`snap/app.js`（15 处 `R30-TIME` 注释与对应改动）、`snap/index.html`（2 处）；完整补丁见 `r30-time.diff`
- 未触碰 `playback/game-ui/public/`，未启动浏览器/游戏/CA，未删除或提交任何文件

## 一、按规则列出的改动

### 1. ST-01 / ST-06 / ST-07 时间到帧的唯一换算
- 新增 `lastFrameIndex()`：末帧下标由已加载 `ST.timeline.frameTimes.length - 1` 得到（本样例 9,486），逻辑中不再散落硬编码末帧号。
- `frameAtTime(times,t)` 原有二分（取不晚于目标的最后一帧）保持不变，注释写明它是唯一时间到帧映射。
- 离线核对：`data/timeline.json` 9,487 帧、首 124 ms、末 773,272 ms，对每个真实帧时间 `frameAtTime(t,t[i])===i` 全部 9,487 通过；帧间中点映射到前一帧，t±0.001 落在正确一侧。

### 2. ST-24 末帧停留与再播放
- `tick()` 末帧分支：停止、清 `interpT/interpLook/interpFetch/interpCache`、`showFrame(last)`、不再调度下一帧。
- `setPlaying(true)`：当前帧 >= `lastFrameIndex()` 时先 `showFrame(0)` 再播放（原为 `>= 9486`）。
- `rAF` 链改为用既有 `let raf` 跟踪：`setPlaying` 进入时先 `cancelAnimationFrame(raf)`，`tick` 入口 `raf = 0`、尾部 `raf = requestAnimationFrame(tick)`。修复了快速「暂停→播放」时旧 rAF 链与新链并存、重复推进与重复 `showFrame` 的可能（原 `raf` 变量声明后从未使用）。
- 末帧号去硬编码：`Home/End` 键（End → `lastFrameIndex()`）、帧读数与定位条（`updateHUD` 内 `t-frame` 文本、`seek.max` 动态设置、进度百分比 `--p` 用动态分母）、调试行、统计页（`statsFinalRows` 取 `frames[lastFrameIndex()]`、`drawStatsImpl`/`statsState` 的 `time`）、`setSpeed` 重锚上限。
- `index.html`：时钟「帧 X / 总数」总量改为 `<span id="clock-total">`，由 `updateHUD` 每帧写入 `lastFrameIndex()`；`#t-frame` 初始占位改为 `—`，避免首帧前展示固定数字。`seek` 的 `max` 在 `updateHUD` 中同步，HTML 初值保留 9486 不影响正确性（boot 后立即被覆盖）。
- 保留项：`boot()` 对 `frameTimes.length !== 9487` 的硬校验未改（属数据完整性断言，不是逻辑依赖）。

### 3. ST-25 寻址/步进精确、播放才插值
- 复核并加注释：`interpRows()` 仅由 `interpActive()` 放行，必须 `ST.interpEnabled && ST.playing && ST.interpT>0 && ST.interpLook.frame===ST.frame+1 && ST.dataFrame===ST.frame`；只插值两帧都存在的行（按稳定行 id 配对）的世界 x/y，其余字段与 `ST.rows` 原样引用；暂停/寻址/步进/末帧全部清插值后重绘精确行（既有 `setPlaying(false)` 清空与 `showFrame` 清空逻辑未变）。
- `stepBy` 注释：先暂停再显示精确邻帧，越界由 `showFrame` 的 `clamp(..., 0, len-1)` 兜底。

### 4. ST-20 / ST-22 时钟与速度
- 注释说明离线网页用浏览器时钟仅驱动显示位置，状态始终来自真实帧；`setSpeed` 的重锚只改变交付速度、不改帧内容与帧时刻，上限改为时间轴末值。

### 5. ST-35 总分取线值 `victoryPoints`
- `drawRecordTable` 与 `statsFinalRows`：总分列改用 `p.score`（`prepare-data.mjs` 中 `score = derived.totalScore`，derive 层定义为 `victoryPoints` 原值，已核对 `web/js/app.js` 的标题说明与 `extract-score-groups.mjs` 的 total 校验），组列仍取 `sg.m/e/t/s`；`statsFinalRows` 的星标与队内最佳玩家比较同一 `totalOf()`。数据核对：全部 9,487 帧×全部玩家 `score === sg.tot` 零差异，故本样例显示数值不变，只是取值口径改为规范要求的线值。
- 未改：`hudPlayers` 的数据生成链未动（不在快照范围）。

### 6. ST-38 / ST-30 资源与人口显示
- 复核并加注释：四项库存直接读 `p1.f/w/g/s` 原值（本样例 P1 在末帧有小数，全表 161,635 个小数原样保留在数据里），显示仅在文本层做 `fmtFloor`（t80 已与游戏内 HUD 文字口径核对）；无单位换算、无缩放。
- 人口显示 `${p1.pop}/${p1.cap ?? '—'}`，`cap` 为 derive 层的 `populationCap = min(population + maxPop, unitLimit)`（`web/js/core.js` 注释与 `playback/game-ui/scripts/prepare-data.mjs` 均如此定义）；`maxPop` 是住房余量不是上限，因此不在前端重新计算；`cap` 为空（Gaia）显示破折号。核对数据：cap 只出现在玩家 1..7，取值 15..220，pop ≤ cap 恒成立。

### 7. 未改动的规则及原因（如实列为待办，不在本轮凭猜实现）
- **ST-30 前端重算**：前端拿不到 `maxPop` 与 `unitLimit` 原始字段（`hud-players.json` 只有已派生的 `cap`），无从也不应在客户端重算，沿用服务端派生值正确。
- **ST-31（maxHp 条件修正）**：需要 `apiVersion`、`hitpointsMaxPowerUp/Stinger`、`NHe` 规约任务数据，当前 compact 行只带已派生的 `mh`，且本样例修正项为 0。不新增前端公式，维持读线与派生值。
- **ST-33（显示速度因子）**：需要静态 master 的类型 id 与精灵基础速度；`masters-mini.json` 只含 sprite 列表，`world-sprites` 的 `baseSpeed` 虽在但 master 类型不在客户端数据中；且显示速度属移动/动画子系统，不在本快照范围内。未实现，留待对应轨道提供数据后接入。
- **ST-36 / PR-01（建造、训练、研究进度）**：`bp`（buildProgress）已在 compact 行中并由服务端派生（本快照未消费 `bp`）；生产百分比仍为唯一经参考截图校准的村民（objId 293）工作单位 61 的口径。规范明确「分母来自主数据表（train_locations / research_locations / 训练因子），引擎到状态字段的换算未验证，实现须待该验证」；当前快照与数据不含训练/研究分母表，故不凭猜加入其它百分比，维持既有 `—`。已加注释说明此限制属规范未关闭项，不是遗漏。
- **ST-32（时代）**：`p.age` 已由 derive 层按「已研究最高时代科技」给出 `currentAge`（`prepare-data.mjs` 取 `d.currentAge`，与 `web/js/core.js` 的 AGE 列表一致），前端直接显示，无需改动；`ageBarState` 的进度条为已标注无引擎依据的占位（R28-C6 默认关闭），未动。
- **ST-34（市场价）**：本快照没有市场价格显示消费点（`prices` 仅在数据中），无代码可改；公式属服务端/derive 层。
- **ST-37（文明名称）**：`drawSelectionCard` 已用 `names.json` 的 `civs[].name_zh`；`RT_CIV` 只用于本录像 8 个有参考图的文明徽标，不带入其他文明。未改。
- **ST-01/03/04/05/08/09/11/12/13/14/21/23/26**：属数据/协议结论或读取约定，当前实现已符合（时间轴直接读 `frameTimes`，不假设固定帧率；暂停不发新帧请求）。仅以注释记录依据。

## 二、验证
- `node --check snap/app.js` 通过。
- 离线脚本：时间轴 9,487 帧严格递增核对、`frameAtTime` 全帧可达核对、`score===sg.tot` 全量核对、capture 派生定义核对均通过（见上文数字）。
- 未运行浏览器门禁（按任务约束由 lead 统一执行）；建议 lead 集成后重点观察：末帧停止（9486）、暂停后 400 ms 帧不变、暂停状态下 `getInterpState().active === false`、`Home/End`、快速连点播放/暂停不出现跳帧。

## 三、风险与说明
- `rAF` 链改为单链是行为改动：原来若出现既有链并发，本改法只保留最新一条；`tick` 内部在末帧分支提前 return 时不保留 `raf`，语义与原实现一致。
- `index.html` 的 `clock-total` 为新增 span，样式沿用 `.clock-sub` 内文本，不引入新 CSS。
- `lastFrameIndex()` 在 `ST.timeline` 未加载时回退 9487-1=9486，仅用于 boot 前首绘占位；boot 之后始终取自实际时间轴。
- 未改动其它波次文件；快照其余文件与 `work/r30/wave1/base` 一致。
