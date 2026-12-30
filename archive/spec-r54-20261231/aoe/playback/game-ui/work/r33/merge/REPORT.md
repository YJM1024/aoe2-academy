# R33 合并候选报告（r33-gate）

日期：2026-12-27（CST）· 写入范围：仅 `playback/game-ui/work/r33/merge/`（未改 `public/`、未改生产 `server.mjs`、未提交 git、未删除工作区文件、未启动原版游戏）
结论：**建议提升（promote）**。候选 `snap/` 是 `public/` 的完整副本（443 个文件），叠加 5 条 R33 线中默认可安全开启的 5 项改动；默认帧渲染与此前逐线候选结果一致，未发现回归；`?hudfix=0` 回退缺陷已在合并侧修复。提升前必须先给生产 `server.mjs` 加上两处静态路由，否则新增的两个脚本文件不会被提供。

## 1. 变更清单（相对 public 基线 7738a650…）

`changed-files.txt`；统一 diff：`diffs/merge.diff`（920 行、61,640 B）；校验和：`SHA256SUMS.txt`（443 行，`shasum -a 256 -c` 全部 OK）；哈希记录：`results/FINAL-STATE.json`、`results/inventory.json`。

| 文件 | 状态 | 增量 | 来自 |
|---|---|---|---|
| app.css | M | +4 / −3（27579 B，250187b1…） | HUD（.ui 规则与 hudfix 相关样式） |
| app.js | M | +75 / −96（338149 B，2a1092c7…） | HUD、stats、colorlight、terrain-mesh、audio 五线合并 |
| index.html | M | +5 / −3（19125 B，9c92e39a…） | stats 标题装饰、colorlight.js 与 audio-game-music.js 的 `<script>`、`hudfix-top/bottom` 补 `hidden` |
| audio-game-music.js | A | 434 行（21315 B，2ed40c3e…） | audio |
| colorlight.js | A | 162 行（10600 B，043ec12f…） | color |

新增文件使用 `diff -u` 的 `/dev/null` 段并入 `diffs/merge.diff`。

## 2. 各线默认行为与开关（合并后）

| 线 | 默认 | 回退开关 | 备注 |
|---|---|---|---|
| HUD 条（顶栏/底栏） | ON | `?hudfix=0`（off/legacy/none 同） | 分数条位移保持 OFF（HUD 线决定）。合并修复：基线 index.html 中 `#hudfix-top`、`#hudfix-bottom` 初始无 `hidden`，导致 `?hudfix=0` 时条仍可见；已为二者补 `hidden`（app.css 的 `[hidden]{display:none!important}` 以及两条所在 `.ui` 规则之外仍生效），JS 的 `HUDFIX.top/bottom` 默认会解除隐藏，默认渲染逐字节不变（见 §4）。 |
| 统计页 | ON（标题装饰，不再受 STATFIT 门控） | — | 标签居中等 px 值按 stats 报告 |
| 色彩光照 | ON | `?colorlight=0` | 新增 colorlight.js，脚本在 app.js 之后加载；`R33_LIGHT_ON = !COLORPIPE && get('colorlight')!=='0'`；`?colorlight=0` 世界画面与此前默认完全一致（MAE 0.0）。 |
| 地形高度场 | ON | — | TER_HZ 0.8426971 → 0.4082483（顶点高度，4 顶点/格高度场；3×3 子顶点属光照/法向通道，未实现，见 terrain-mesh 报告） |
| 对局配乐 | ON | `?gamemusic=0` 或 `?music=0`；运行时 `api.setMusicEnabled(false)` | 旧 t90 四段预览代码从 app.js 移除；新增 audio-game-music.js；需手势后启动；循环段 117.251916 s / 缓冲 118.153854 s / −2 dB；旧 `/audio-web/` 路由与旧文件保留未删。 |

### 未并入默认的线（按用户/前序约束排除）

- `terrain-blend`（`?terrain=blend` 默认关；需两张新贴图和两张遮罩，且参考贴图消费证据不足）→ 不并入。
- `controls`（`?ctl=1` 选中卡片）→ 不并入默认。
- `sprites`（`?r33=1` 玩家色蒙版，需新增路由）→ 不并入默认。
- `options`（无开关；音频/游戏/热键布局为近似，热键图标是字符而非原版美术，无 SSIM 度量）→ 不并入默认；建议继续作为独立线。
- `fog`、`cliffs`、`perf-memory`、`runtime-ledger`：本轮无代码改动，不涉及。

## 3. 生产提升步骤（必须）

1. 将 `snap/` 的 5 个文件（app.css、app.js、index.html、audio-game-music.js、colorlight.js）复制到 `playback/game-ui/public/`；其余 438 个文件与基线逐字节相同，无需动。
2. 对 `playback/game-ui/server.mjs` 应用 `server.mjs.diff`：在静态白名单行（当前 19740 B，e9e1110b…，未改动）追加 ` || p === '/colorlight.js' || p === '/audio-game-music.js'`。否则这两个脚本 404，页面报错。diff 里路径为 `../../../server.mjs` → `tmp/server.mjs.patched`，实际替换目标为 `playback/game-ui/server.mjs`。
3. 回退：用基线 `public/` 的 3 个文件还原并删除两个新文件（或按 git 丢弃）；运行时可用 `?hudfix=0` / `?colorlight=0` / `?gamemusic=0` 做单线回归对比。基线哈希见 `results/FINAL-STATE.json`。

## 4. 验证结果（均为合并后快照）

工具：复用 `scripts/r30_lib.mjs`（私有 server + 环回传输 + 无头 Chrome）；脚本均在 `scripts/`，日志 `logs/`，结果 `results/`，截图 `shots/`。

- 语法：`node --check` app.js、colorlight.js、audio-game-music.js、audio-music.js 全部通过（`logs/syntax.log`：SYNTAX_OK）。
- 清单：基线 441 文件 → 候选 443 文件；changed=[app.css, app.js, index.html]，added=[audio-game-music.js, colorlight.js]，removed=[]（`results/inventory.json`）。443 行校验和验证通过。
- 冒烟（`results/smoke-merge-postfix.json`，`--snap snap --out smoke-merge-postfix`）：26 项中 24 PASS、1 FAIL、1 N/A，无异常/控制台错误/日志错误/HTTP 失败。
  - FAIL 项：`REAL KEY ArrowRight 10→11, ArrowLeft 11→10`。属测试自身 60 ms 竞态（读 dataFrame 时 DOM 状态尚未落定）；`results/probe-step-merge.json` 显示每次按键后 1–3 ms 内 dataFrame 与 frame 一致，最终帧正确。非回归。
  - N/A 项：主菜单为 `?mainmenu=1` 选择性开启。
  - 通过项覆盖：默认加载资源、6/6 字体、速度按钮 4 个、REAL MOUSE 速度切换、Space/End/Esc/Home 键、播放/暂停/倍速时序、debug 模式等。
- 规则检查（`results/rules-merge-postfix.json`）：35 项中 34 PASS、0 FAIL、1 N/A，`ok=true`；覆盖帧数 9487、真实帧可达、相机默认跟随录像镜头、手动拖拽切自由视角、缩放夹取、各实验开关默认关闭等。
- 渲染对照（`results/ref-*.json`；此前合并前同脚本采集，合并修复后重采 default 与 hudfix0）：
  - `shots/merge-default-fixed-f1200.png` 与修复前 `merge-default-f1200.png` SHA-256 相同（11a3d172…）：补 `hidden` 不改变默认画面。
  - `merge-hudfix0-fixed-f1200.png` 世界区（y 26..1042）与默认逐像素一致；顶栏 MAE 33.637、底栏 MAE 29.707 体现条被隐藏。
  - `base-hudfix0-f1200.png`（public + `?hudfix=0`）与 `base-f1200.png` 相同，证明基线缺陷（旧开关无效）。
  - `merge-colorlight0` 世界与仅 terrain-mesh 的结果 MAE 0.0；`merge-alloff` 与 `merge-colorlight0` 世界一致；`merge-gamemusic0` 与默认逐像素一致（像素与配乐无关）。
- HUD DOM 探针（`results/domhud-*-fix.json`）：默认 `__HUD_FIX__ {on:true,bottom:true,top:true,score:false}`，顶条 x0 y0 w1920 h26，底条 x0 y1043 w1920 h37，背景为原版顶/底栏贴图；`?hudfix=0` 时 `{on:false,…}` 两条 display:none/hidden、宽高 0。无错误。
- 配乐探针（`results/audio-default.json`、`audio-gamemusic0.json`，真实 CDP 鼠标手势）：
  - 默认、手势前：enabled=true，phase=ready-waiting-gesture，ctxState=suspended，starts=0，loop=true，loopEndS=117.2519167，bufferDurationS=118.1538542，mixTotalDb=−2，无错误。
  - 真实鼠标点击后：phase=playing，ctxState=running，playing=true，unlocked=true，starts=1；后续两次采样保持 playing/starts=1；无错误。
  - `?gamemusic=0`：enabled=false，phase=disabled，不建源，手势前后均不启动，无错误。
- 统计页 5 个标签（`results/stats-merge.json`，截图 `shots/stats-merge-tab1..5.png`，SSIM 结果 `ssim/stats/tab1..5/`）：5 个标签全部打开并加载，点击全部 ok；drawMs 16.5–31.8，行数 8；无错误。整屏 SSIM：0.983648 / 0.983301 / 0.981707 / 0.982355 / 0.983715，均 ≥0.98；9/9 关键 HUD 区域 ≥0.95（最低 world_timer 0.9731–0.9733）；两项数值门槛全过。锚点资格未评定（anchor.eligible=false，仅度量）。
- 性能观察（仅记录，不作门槛）：colorlight 在无头软件 Canvas 上使每帧投影中位耗时约 40.9 ms → 76.4 ms（color 报告），真实浏览器 GPU 帧时未测。
- 进程清理：本轮启动的 Chrome 与私有服务器均已退出（ps 检查为空）。

## 5. 与原始单线的已知差异/风险

1. `snap/index.html` 增加两处 `hidden`（合并侧修复，见 §2 HUD 行）——单线候选没有这个属性；这是修复基线 `?hudfix=0` 回退无效所必需。
2. 统计标签的 SSIM 0.9817–0.9837 仍低于 0.98 验收线要求的余量很小（tab3 0.981707 距 0.98 仅 0.0017）；后续提高需按 stats 报告解字体/表头差距。属既有缺口，非回归。
3. colorlight 无头软件渲染耗时近乎翻倍，真机帧时间未测；COL-03 单位光照系数、水面、阴影、雾、晕影、辉光、后期 AA、光照贴图顶点 z 提升、3×3 子顶点等未实现（color 报告 §3）。
4. 配乐只在无头环境证明节点已建、已连接、已 start 无错误；无头 AudioContext 实时钟不前进，真实扬声器听感与实时推进需真机确认；对局暂停不停配乐为已知决定；44 个对局内音效事件按规范默认不接入。
5. 地形高度场改的是默认投影高度系数（0.8426971 → 0.4082483）；3×3 子顶点网格按引擎证据不实现，记在 terrain-mesh 报告未解项。
6. 合并后的 app.js 为 5 线叠加结果，diff 中 `hudfix`、`stats`、`colorlight`、`TER_HZ`、`gamemusic` 各块均已由冒烟与专项探针覆盖；未做逐行 code review。
7. 统计页仍存在的原型附加物（水印、时钟副行、定位器）是既有原型差距，未在本轮处理。

## 6. 复现命令（均在 merge/ 目录）

```
node scripts/inventory.mjs                     # 清单与校验和
node scripts/r30_smoke.mjs --snap snap --out smoke-merge-postfix
node scripts/r30_rules.mjs --snap snap --out rules-merge-postfix
node scripts/ref_capture.mjs ...               # 截图变体（见 logs/ref-*.log）
node scripts/capture_stats_merge.mjs --snap snap --label stats-merge
R30_MIN_FREE=100 node scripts/probe_gate.mjs --snap snap --mode domhud --query "?hudfix=0" --label domhud-hudfix0-fix
R30_MIN_FREE=100 node scripts/probe_gate.mjs --snap snap --mode audio --label audio-default
.venv-mac/bin/python3 verification/pixel-baseline/measure_ssim.py --ref playback/reference/supplement/game/04-final-stats-score.png --cand playback/game-ui/work/r33/merge/shots/stats-merge-tab1.png --label merge-stats-tab1 --outdir playback/game-ui/work/r33/merge/ssim/stats/tab1
```
