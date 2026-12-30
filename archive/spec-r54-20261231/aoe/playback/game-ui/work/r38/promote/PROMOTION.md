# R38-PROMOTE：R38 合并候选晋升正式默认（含精灵路径默认回退）

日期：2026-12-27（Asia/Shanghai）
目录：`playback/game-ui/work/r38/promote`
来源：`work/r38/merge/cand`（六方向合并候选）+ `work/r38/selection/cand`（第七方向选择卡片，仅 app.js）
执行者：子智能体 r38-promote（Lead 指派）
决策依据：Lead 消息（2026-12-27 19:17）「按方案 B 处理」：性能门未过，R38 精灵精确路径改默认关闭、显式开关启用，其余照常晋升。

## 1. 结论

晋升完成。`playback/game-ui/public` 由合并候选的 5 处修改/新增与选择卡片改动组成，共 456 个文件，与最终候选 `work/r38/promote/cand` 逐字节一致（`diff -rq` 无输出），无删除。`server.mjs` 新增两条静态路由（`/audio-sfx-events.js` 与 `/ui-player/player_<颜色>.png`），总文件 20345 字节，SHA256 `a10d90c218ab953ab8ed75616d7641f0d2c5ded9e804c0426964d5cac8551e02`；54420 端口服务器已重启为新进程 PID 55681（旧进程 58246 已停），健康检查正常，正在提供最新 `public` 文件。

**最重要的取舍（见 §9）**：合并候选把 R38 精灵精确路径（全分辨率原始玩家层/阴影层 + 逐像素合成）设为默认，但实测默认页面 1× 播放 60 秒稳态帧率仅 12.96–13.23 帧/秒（帧间隔中位 83–100 ms、单次绘制 67–69 ms），而同机同期的晋升前基线 59.93 帧/秒、关掉该路径 59.98 帧/秒。未过性能门。按 Lead 指示改为**默认关闭、`?r38=1` 显式开启**，默认行为回到旧近似路径；R38 逻辑与规则依据原样保留，可开关对照；优化需求移交 sprites 方向（见 `SPRITES-PERF-HANDOFF.md`）。调整后最终默认页面 60.00 帧/秒、p50/p90/p99/最大帧间隔 16.7/16.7/16.8/16.8 ms、>50 ms 长帧 0、单次绘制 8.82 ms。

其余六条方向（hud-record、fx、sfx-notif、fog、playerlist、selection）照原候选晋升，默认开关状态与合并候选一致（见 §8 开关验证）。

## 2. 晋升前确认（REPORT 声称的核对）

- 合并候选 `work/r38/merge/cand`：456 文件；相对晋升前 `public`（443 文件）变更：`app.js`、`app.css`、`index.html` 修改，新增 `audio-sfx-events.js` 与 `ui-player/` 11 张 PNG；其余 440 文件逐字节不变。
- 选择卡片候选 `work/r38/selection/cand/app.js` 相对晋升前 `public/app.js` 仅一处区域（`CTL_UICOL_HB`/`CTL_UICOL_TEXT` 色表、owner 名称+文明后缀、仅敌方显示「敌对」、血条颜色、`?selcard2=0` 回退开关），已用 `patch -p0 -F0` 打入合并候选 `app.js`（39 行 hunk 全部一次命中，无冲突）。
- 修复合并候选里 `SB_CIV_SLUGS` 的印加图标名（`incas` → `inca`，资源实际路径 `/ui-afri/civ/inca.png`）；晋升后 18 帧抓图 HTTP 错误 0（旧候选中 `incas.png` 404 已消失）。
- 合并 REPORT 与 selection REPORT 的边界：未做 ≥60 秒稳态性能门、未做开关验证；本轮补齐，并发现性能不过（§9）。

## 3. 备份（晋升前，位于 `work/r38/promote/backup`）

| 文件 | 字节 | SHA256 |
|---|---|---|
| public/app.js | 351267 | `b4812c6d6bc71f0c67b65bca46e5cfedc2c2e38e36f5e74330a93776a39659bd` |
| public/app.css | 28449 | `8c4cb97c2218f3e5850efe8592699e51938e2b36e0f2912df4767b57b92ee392` |
| public/index.html | 19190 | `d4cf14ca4a59bcc517c39114319f2b1533ac3b6f5a9cfc3bfa8d855ec6b79cd7` |
| server.mjs | 19798 | `4ff6629082e5ba93…`（备份名 `server.mjs.4ff6629082e5ba93.bak`） |
| evidence/evidence 清单（旧） | — | `SHA256SUMS` 2f1e5571…、`deliverables-sha256.txt` b0bc36ca…（备份在 `backup/evidence/`） |

（注：`work/r38/promote/cand/app.js.orig` 是候选阶段遗留，不属于晋升内容。）

## 4. 晋升后（public 当前，最终）

| 文件 | 变化 | 字节 | SHA256 |
|---|---|---|---|
| app.js | 修改（合并六方向 + 选择卡片 + r38 默认关） | 372426 | `b666a33df8fd5a9f3cad39913dbef9f889328b207b8f13b479b5e032cdd46c2a` |
| app.css | 修改 | 28449 | `a9df4e4dffb3324ac452baddea98274b14def8a735ad9b7931cae1b2804b12d4` |
| index.html | 修改 | 19249 | `0a7e9ca0a2e86a62f1ca0d1a1b5fb8e5648fdc99ce8887e6eb355d72d11f009f` |
| audio-sfx-events.js | 新增 | 9893 | `50afed92c4b4591fdb345e6ba28614dbe2393ed2a7d33a0ddcde5eaaf32c7f31` |
| ui-player/player_*.png（11 张） | 新增 | 约 17.4 KB/张 | 见 `evidence/deliverables-sha256.txt` |
| server.mjs | 修改（2 条路由） | 20345 | `a10d90c218ab953ab8ed75616d7641f0d2c5ded9e804c0426964d5cac8551e02` |
| server.pid | 修改（55681） | 6 | `530b833daed2273a7e858b932ebc321f07fab04e0f04f58287c42443b976b5bd` |

晋升过程中 `app.js` 共三个版本（同一路径，按时间）：
1. `4e30b1238afff1d2461a4978b80d152978ee2aa41a3d6427b11da77ba15101ac`（371996 B）：合并候选 + 选择卡片，R38 精灵精确路径默认开（即合并候选原意）。
2. 默认改为关后的最终版 `b666a33df8fd5a9f3cad39913dbef9f889328b207b8f13b479b5e032cdd46c2a`（372426 B）。

### server.mjs 改动

1) 顶层模块白名单追加 `|| p === '/audio-sfx-events.js'`。
2) 新增玩家颜色图标路由（白名单：仅 `player_<小写字母>.png`，平铺目录、无子目录、无其他扩展名；不匹配返回 400）：

```js
if (p.startsWith('/ui-player/')) {
  const name = p.slice('/ui-player/'.length);
  if (!/^player_[a-z]+\.png$/.test(name)) return send(res, 400, 'bad path');
  const f = safeJoin(path.join(PUBLIC, 'ui-player'), name);
  return f ? serveFile(res, f) : send(res, 400, 'bad path');
}
```

临时端口 54431 的自测：5 个关键路径 200 且响应 SHA256 与磁盘一致；`/ui-player/` 非 PNG、子目录、大写扩展名 400；`/audio-sfx-events.js/../server.mjs` 404。注意用 WHATWG URL 归一化 `/ui-player/../app.js` 或 `%2e%2e` 会变成 `/app.js`，对外只暴露公开文件，非越权；服务器正则本身拒绝 `..`。

### 54420 服务器重启

- 旧进程 58246（`node --max-old-space-size=320 server.mjs --port 54420`，cwd playback/game-ui）经确认后 `kill -TERM`，端口释放。
- 新进程：`nohup node --max-old-space-size=320 server.mjs --port 54420 >> work/r38/promote/logs/server-54420-restart.log 2>&1 &` → PID 55681。可知 `server.mjs` 用 `fs.readFile` 每次读盘，故后续只替换 `public/app.js` 无需再次重启；19:18 实测 `curl /app.js` 返回 `b666a33d…` 与磁盘一致。
- `/api/health`：`ok:true, frames:9487`。

## 5. 哈希清单

`work/r38/promote/scripts/update-hashes.mjs`（在 `playback/game-ui` 目录运行）局部更新 `evidence/deliverables-sha256.txt`（改 17 行：app.js、app.css、index.html、audio-sfx-events.js、11 张 PNG、server.mjs、server.pid）并回写 `evidence/SHA256SUMS` 中 deliverables 那一行；其余行不动，C 序排序。

- 最终 `deliverables-sha256.txt`：425584 B，SHA256 `0ea371838c79c8557542369bfbb22fe64528170d08f30c7bf3c1f98aecba1829`。
- 最终 `SHA256SUMS`：SHA256 `c79fbd0da72d43e916a91df9cc44342f03bf8e27c387d217edb77066dcc7689f`。
- `node scripts/verify-hashes.mjs`（清理前结果 `results/verify-hashes-r2.txt`，清理后复跑 `results/verify-hashes-final.txt`，两次均全部通过；清理前 coverage files=135995，清理后 129059，uncovered 均 0）：SHA256SUMS entries 159 bad 0 missing 0；deliverables 3452 checked，bad 0，missing 0；coverage files=135995，uncovered=0；末行 `OK: all hashes match and all deliverables/evidence are covered`。

## 6. 晋升后验证（最终版 b666a33d…）

### 6.1 语法与一致性

- `node --check public/app.js`、`node --check server.mjs` 通过。
- `diff -rq work/r38/promote/cand public` 无输出；`find public -type f` = 456；候选与 public 456 文件一致。
- 18 帧抓图（`scripts/capture.mjs`，结果 `results/capture-public-18-r2.json`，截图 `shots/cand/cand-hd-01..18.png`）：18 记录（8 播放态 hd-01..08、10 暂停态 hd-09..18）；网络 720 请求 / 720 响应、HTTP 错误 0、非取消网络失败 0、异常 0、控制台错误 0、日志错误 0；`hashes.cand.app=b666a33d…` 且 `servedAppMatchesDisk=true`。帧号：1425,1463,1546,1666,1751,1901,2338,2375,6306,6323,6469,6502,6527,6567,6594,6618,6622,7413。

### 6.2 冒烟（`tools/r30_smoke.mjs`，live 54420，结果 `results/r38-promote-smoke-2.json`，日志 `logs/smoke-2.log`）

26 项：25 PASS / 0 FAIL / 1 N/A（N/A 固定为「主菜单默认 opt-in 关闭」）。`ok=true`；控制台错误 0、异常 0、HTTP 错误 0、非取消网络失败 0。
关键项：默认加载 `preset=native, frameCount=9487, rows=3877`；字体 6/6 页；四种速度按钮 0.5/1/2/8 直接切换；**ArrowRight 10→11、ArrowLeft 11→10（frame 与 dataFrame 同为 11/10）**；Space 播放/暂停；End→9486 且停；末帧结束提示 2 个按钮；Esc 关闭；Home→0；点击播放 1× eff 0.991；0.5× eff 0.989；2× 播放再暂停；`?debug=1` 状态正常。
（第一轮冒烟 `results/r38-promote-smoke-1.json` 同样 25 PASS/0 FAIL/1 N/A，当时 R38 精灵默认仍开；ArrowRight 项已通过，未复现合并阶段那次 `dataFrame=10 vs frame=11`。）

### 6.3 开关验证（`tools/probe_flags.mjs`，结果 `results/r38-promote-flags.json`，日志 `logs/flags-r2.log`）

9 项检查 9/9 PASS，9 个探针全程 0 控制台错误/异常/HTTP 错误/网络失败。探针统一在 frame 1463 + `setManualCamera(spec02.u,v,s)`；选中组用 frame 7413 + `setSelectedId(3740)`（兵营，瓦斯科·达·伽马 (葡萄牙)）。

| 探针 | 实测 |
|---|---|
| 默认 | `r38Exact=false`，layers.player/shadow=true；scorelist=true，得分面板 `hidden=false`；selcard2=true；fog engine=false/mode=null；notifsfx enabled=true |
| `?r38=1` | `r38Exact=true`，layers.player/shadow=true，ready、frame 1463，0 错误 |
| `?r38=1&layers=off` | `r38Exact=true`，但 layers.player=false、layers.shadow=false（旧开关生效），0 错误 |
| `?scorelist=0` | scorelist=false，`#score-panel hidden=true` |
| `?notifsfx=0` | `__R37_SFX_EVENTS__.enabled=false`，reason `notifsfx=0` |
| `?fog=engine` | engine=true、mode=`engine`、live=false |
| `?rtfit=1` | 记录行 top 58.2px（默认 58px）——旧拟合几何对照开关，非 R38 新功能 |
| 选中默认（3740） | selcard2=true，state：name 兵营、owner「瓦斯科·达·伽马 (葡萄牙)」、ownerColor rgb(255,180,21)、stance 敌对、relation enemy、hpText 1800/1800 |
| `?selcard2=0` | selcard2=false，state 仍含 owner 数据 |

截图对照（`scripts/diff_shots.py`，结果 `results/flag-shot-diffs-r2.txt`）：
- 默认 vs 旧 `?r38=0` 截图（第一轮所拍）：**0 像素差异**——默认行为等于旧近似路径，直接证明。
- 默认 vs `?r38=1`：235904 px（11.3765%，bbox 0,57–1919,1042）。
- 默认 vs `?scorelist=0`：75828 px（3.6568%，右玩家列表区 1564,683–1919,895）。
- 默认 vs `?fog=engine`：121416 px（5.8553%，世界区）。
- 默认 vs `?rtfit=1`：9272 px（0.4471%，记录表区 280,915–849,1061）。
- 默认 vs `?notifsfx=0`：0 px（纯音频，符合预期）。
- 选中默认 vs `?selcard2=0`：2095 px（0.101%，选中卡片文字区 708,923–854,955）。
- 备注：18 帧抓图的 hd-02（1463，自动镜头）与本表的 d-default（手动镜头）差 1107 px，集中在最左 93 px 宽竖条内（y 251–265 与 1022–1050），与 r38 开关无关（两种镜头设置下截图各自一致），不计入开关依据。

### 6.4 性能门（`scripts/bench.mjs`，无头 Chrome、1920×1080、1× 播放 60 秒、预热跳过 5 秒）

报告均在 `results/`；主机负载用 `os.loadavg()` 记录。

| 被测 | 报告 | 稳态 fps | p50/p90/p99/max 帧间隔 ms | 单次绘制 ms | 小地图 ms | >50/100/250ms 长帧 | 暂停时进程树内存 | 负载 start→end |
|---|---|---|---|---|---|---|---|---|
| 晋升前基线（b4812c6d） | r37-baseline-60s.json | 59.93 | 16.7/16.7/16.8/33.4 | 9.121 | 1.885 | 0/0/0 | 1722 MB | 18.8→20.8 |
| R38 精灵默认开（4e30b123） | r38-promote-60s.json | 13.23 | 100/116.7/133.4/150.1 | 66.756 | 2.15 | 477/208/0 | 1652 MB | 40.1→51.9 |
| R38 精灵默认开·复测 | r38-promote-60s-r2.json | 12.96 | 83.4/116.6/133.3/133.4 | 68.599 | 1.913 | 560/119/0 | 2416 MB | 16.9→11.2 |
| 同版加 `?r38=0`（旧路径） | r38-promote-60s-r38off.json | 59.98 | 16.7/16.7/—/— | 9.224 | 1.866 | — | 1442 MB | 13.6→27.8 |
| **最终默认（b666a33d）** | r38-promote-final-60s.json | **60.00** | 16.7/16.7/16.8/16.8 | 8.816 | 1.865 | 0/0/0 | 1815 MB | 22.0→14.0 |

- 最终默认：有效间隔 n=3300，draws 3600（59.99/s），控制台错误 0，fatal null；`inputs.appSha256=b666a33d…`，`inputs.serverMjsSha256=a10d90c2…`。
- 结论：性能退化只来自 R38 精灵精确路径；该路径关闭后与晋升前基线同档（59.9–60.0 fps）；其余方向无性能回归。
- 成本探针 `tools/probe_r38cost.mjs`（`results/r38-promote-cost.json`，live 54420，连续 4 秒）：该探针在 r1 阶段（默认开）运行，第一段无参数（精确路径开）每帧约 21.7 次 `r38PlayerComposite` 调用、每帧约 0.95 百万像素走 JS 逐像素循环，渲染总耗时每帧均值约 100.5 ms；第二段 `?r38=0`（旧路径）每帧 0 次调用。当时脚本的两条绝对毫秒门槛断言写得过紧而 FAIL，数据本身有效，仅作机制说明，不作为门；r2 之后默认已是旧路径，`?r38=1` 语义相反，该脚本不再适用于新默认（固定为 `?r38=0` 的那段与新默认等价）。

## 7. 默认开关改动细节

相对晋升第一版（4e30b123）仅改 `work/r38/promote/diff/app-r38-toggle-only.diff`（13 行：两处注释段 + 一行布尔表达式）：

```js
// 旧：ST.r38Exact = !['0', 'false', 'off', 'no'].includes(String(q.get('r38') || 'on').toLowerCase());
ST.r38Exact = ['1', 'true', 'on', 'yes'].includes(String(q.get('r38') || 'off').toLowerCase());
```

- 默认（无 `r38` 参数）→ false → `apLayerImagesFor` 不走 `full:true` 原始层，沿用旧的二分之一分辨率玩家色蒙版 + 四分之一分辨率阴影派生图；`r38ShadowDraw`/`r38PlayerComposite` 分支不进入。
- `?r38=1`/`true`/`on`/`yes` → true → 精确路径（与合并候选原意一致）。
- `?r38=0`/其它 → false。
- `?layers=off|main|none` 仍整层关闭并优先于 `?r38=1`（实测 `?r38=1&layers=off` layers 均 false）。
- `ST.liteLayers` 与 `?lite-layers` 未改；`ST.layers` 默认仍 player+shadow（R37 语义）。
- `diff/app-r38-default-toggle.diff` 是相对合并候选 `work/r38/merge/cand/app.js` 的完整差异（含选择卡片方向的改动）。

## 8. 各方向最终状态一览

| 方向 | 晋升内容 | 默认 | 显式开关 | 验证 |
|---|---|---|---|---|
| hud-record | 记录表格布局、间距与绘制 | 开（rtfit 拟合几何仍为 `?rtfit=1` 试验开关） | `?rtfit=1` | 18 帧 0 错；flags ?rtfit=1 生效 |
| fx | 合成后处理/特效链（并入 app.js/app.css/index.html） | 开 | 原各自开关未变 | 18 帧 0 错；冒烟通过 |
| sfx-notif | 通知音效事件模块 audio-sfx-events.js + server 路由 | 开 | `?notifsfx=0` | flags 通过 |
| fog | 引擎雾逻辑候选 | 仍关（引擎模式为试验） | `?fog=engine` | flags 通过（engine=true, live=false） |
| playerlist | 右侧玩家列表 + 11 张原版颜色图标 + scorelist 默认开 + server /ui-player 路由 | 开 | `?scorelist=0` | flags 通过；18 帧 0 HTTP 错 |
| selection | 选中卡片 owner/文明/敌对/血条颜色 | 开 | `?selcard2=0` | flags 通过；18 帧 |
| sprites | R38 精灵精确路径（玩家色/阴影合成） | **默认关（本轮改）** | `?r38=1` | flags 通过；性能门见 §6.4 |

## 9. 取舍记录：R38 精灵精确路径默认改回旧实现

**问题**：合并候选把 `ST.r38Exact` 默认设为开。首次 60 秒门测出 13.23 fps（稳态），复测 12.96 fps；同机同日晚基线 59.93 fps，且同版加 `?r38=0` 为 59.98 fps。逐像素探针显示每帧约 21.7 次合成、0.95 百万像素经 JS 循环（主图+蒙版两次 getImageData 读回、逐像素写入、再 drawImage；阴影同样逐像素读回写因子图再 multiply）。CPU 侧不重但触发了大量画布读回同步，单次绘制从约 9 ms 升到约 67–69 ms。合并 REPORT 已提示「晋升前应做一次性能门」；结果是该门未过。

**为何改默认回退**：项目总体要求是流畅完整的整场回放；1080p 下 13 帧/秒明显不可用，而精确路径带来的画面差异（默认 vs `?r38=1` 约 11.4% 像素）属于第二步精确对比范畴，按 AGENTS.md 第九条之二不得以像素评分做第一步门槛；逻辑与规则依据并未因回退而丢失——代码、开关、测试都在正式版里，随时可用 `?r38=1` 对照。等待 sprites 方向做性能优化（建议 WebGL 着色器，与引擎结构同源）后再把默认切回是成本最低且不违背「以原版为准」的路径。

**后续**：`SPRITES-PERF-HANDOFF.md` 给 sprites 方向下一轮（问题、代码位置、实测数字、优化方向、验收门、待补边界）。待其过关后，把 `ST.r38Exact` 默认改回开（或引入新开关名）并重跑 §6 全套门即可。

**已向 Lead 报备**：19:16 检查点消息报告性能门未过与选项 A/B/C，Lead 19:17 回复「按方案 B 处理，不必等用户确认」。

## 10. 未完成 / 限制

- 成本探针脚本布尔断言按第一版语义（默认开）编写，r2 之后跑出 FAIL（数据有效），已在交接说明注明；不影响任何正式门。
- 未做原版实际运行对拍（本任务不启动游戏）；像素差异只用于定位与开关证明，不作验收评分。
- 选择卡片等其余六方向属合并阶段已自测内容，本轮只做集成后 18 帧 + 冒烟 + 开关，未重新做各方向逻辑审计（各 REPORT 在 `work/r38/<方向>/REPORT.md`）。
- 本次未提交 git（按 AGENTS.md）。

## 11. 清理

见 `work/CLEANUP-LOG.md`「r38-promote 收尾清理（2026-12-27 19:27）」：删除 `tmp/bench` 573.7 MB、`tmp/chrome` 52.0 MB、`tmp/chrome-r30` 785.0 MB 与一次性中间件，共回收约 1411.8 MB；`tmp/` 现为空；54420 正式服务保留运行。保留 `backup/`、`cand/`、`diff/`、`scripts/`、`tools/`、`results/`、`logs/`、`shots/`、`snapshots/r37-baseline/` 与两份文档。
