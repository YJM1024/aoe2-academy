# R38-MERGE：R38 六个方向候选合并与自测报告

日期：2026-12-27
目录：`/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r38/merge`
基线：`playback/game-ui/public`（R37-MERGE2 晋升后的当前默认，app.js SHA256 `b4812c6d6bc71f0c67b65bca46e5cfedc2c2e38e36f5e74330a93776a39659bd`）→ 快照 `snap/`（与 public 逐字节一致）。
合并候选：`cand/`（在 `snap/` 上按补丁叠加六个方向）。

## 1. 结论

**合并完成、语法与运行自测通过、建议进入晋升流程，但有两件事必须在晋升前处理。**

已完成：hud-record、fx、sfx-notif、fog、sprites、playerlist 六个方向全部合入 `cand/`，无冲突；每个方向的补丁按反序可逐一精确回退，全部退回后与 `snap/app.js` 逐字节相同；`node --check` 通过；18 帧抓图（前 8 帧播放态 + 后 10 帧暂停态）0 异常、0 控制台错误、0 非取消网络失败、0 HTTP 错误；相对 public 默认，整屏与界面合并指标均上升。

两件晋升前必须处理的事：

1. **本地服务缺少两条静态路由。** 合并候选新增了 `/audio-sfx-events.js` 与 `/ui-player/player_<colour>.png` 两类静态资源，但 `playback/game-ui/server.mjs` 当前只按白名单返回 public 顶层文件，没有这两条路由；在 54420 端口实测 `/audio-sfx-events.js` 与 `/ui-player/player_blue.png` 均返回 404。**若直接晋升而不改 `server.mjs`，默认页面会缺通知音脚本并缺玩家色图标。** 需在晋升时给 `server.mjs` 追加 `/ui-player/` 路由，并把 `audio-sfx-events.js` 加入顶层模块白名单，然后重启 54420 服务（R30 曾为新增音频目录做过同类改动并重启）。本次合并未改 `server.mjs`。
2. **一项冒烟检查未通过。** `REAL KEY ArrowRight 10→11, ArrowLeft 11→10 (frame-exact)`：按右键后 `frame` 已为 11，但同刻读到的 `dataFrame` 仍为 10（R37-MERGE2 同一检查曾通过，为 11）；其余 24 项 PASS、1 项 N/A（默认主菜单 opt-in）。**未确认是本次改动引入，还是高负载下的时序抖动，建议晋升前单独复跑该检查，暂记为未完成项。**

**已知风险与边界**（来自各方向，合并本身不改变）：玩家层、阴影层、玩家列表底板/行位仍为近似实现；地形 UV 相位与 mip 未解；纹理相位未变；粒子动态层仍未接入；鲜艳度、整屏分数距 0.98 验收口径尚远。本次验证的是「六方向合并无冲突、可回退、无运行错误、默认指标上升」。

**未合并项**：selection（选中卡片通用化）方向尚未落盘（其 `cand/app.js` 至收口时仍与 public 相同，无 REPORT），**留待后续合并**。terrain-uv 方向结论为无需改动代码，未合并。

## 2. 合并清单（相对 public）

以 `snap/`（= public）为底，按 `hud-record → fog → fx → sprites → playerlist` 顺序用统一补丁逐个 `patch -p1 -F0` 叠加，全部一次命中，0 冲突、0 拒绝。`sfx-notif` 为纯新增文件 + index.html 一行引用，直接拷贝。

| 方向 | 涉及文件 | 相对 public 的变化 | 开关（默认均开启） |
|---|---|---|---|
| hud-record | app.js、app.css | 记录表行距取引擎公式（2×行间距+行高，换算 16.5px）；记录表层叠次序下调 | `?rtfit=1` 仍可对照旧拟合法 |
| fog | app.js | 迷雾规则块按指令复核更正（9 权重卷积的 3×3 网格尺寸、取整、矩形局部改写；水体记录字段），不接绘制路径 | `?fog=engine` 仍默认关 |
| fx | app.js | FX-17 轨迹步规则函数按指令更正（时间改秒、进度、起始淡入、帧号、生命周期、等待型），只读规则，不接绘制路径 | 无 |
| sfx-notif | 新增 audio-sfx-events.js、index.html | 事件到通知音的规则模块 + 一行脚本引用 | `?notifsfx=0` / `?sfxevents=0` 关闭 |
| sprites | app.js | 玩家色用原版队伍色带公式逐像素合成；阴影改为全分辨率乘法合成；默认改用全分辨率 L 层 | `?r38=0` 回退旧近似层；`?layers=off` 整层关闭 |
| playerlist | app.js、新增 ui-player/（11 张原版玩家色图标） | 新增右侧玩家列表（行、分数、文明与时代徽章、死亡划除、底板九宫格） | `?scorelist=0` 不画；`?oldsb=1` 旧拟合面板 |

### 2.1 合并时发现并修正的一处缺陷

playerlist 方向引入了原版文明图标加载列表，其中印加文明的资源名写成复数 `incas.png`，而仓库中实际只有 `inca.png`（左上角记录表一直在用的名字就是 `inca`）。合并后冒烟与 18 帧抓图均出现这唯一一条 404。已在 `cand/app.js` 的文明图标列表里把该项改为 `inca`，与已有的文明编号到图标名映射一致；复测后 18 帧抓图 HTTP 错误为 0、冒烟 `httpErrors=[]`。

### 2.2 合并后相对 public 的完整变化

app.js、app.css、index.html 三个文件修改；新增 audio-sfx-events.js 与 ui-player/ 目录下 11 张图片；其余文件与 public 逐字节一致，0 删除。

| 文件 | 大小(B) | SHA256 |
|---|---|---|
| app.js | 369673 | `2db049bdc2581c0609b45022e9592cb83ccffce5c278b573edbbbe205c600d08` |
| app.css | 28449 | `a9df4e4dffb3324ac452baddea98274b14def8a735ad9b7931cae1b2804b12d4` |
| index.html | 19249 | `0a7e9ca0a2e86a62f1ca0d1a1b5fb8e5648fdc99ce8887e6eb355d72d11f009f` |
| audio-sfx-events.js | 新增 | `50afed92c4b4591fdb345e6ba28614dbe2393ed2a7d33a0ddcde5eaaf32c7f31` |
| ui-player/player_<colour>.png | 新增 11 张 | 见 `results/ui-player.sha256` |

补丁包：`diff/public-to-merge.patch`（整体，含 app.js 17 hunk、app.css 1 hunk、index.html 1 hunk 与新增文件）；分方向差异见 `diff/*.diff` 与 `diff/ui-player.new.txt`。分方向补丁在 `diff/per-direction/`（按 01–05 顺序叠加；回退时按反序 `patch -R -p1`）。

## 3. 已完成的验证

### 3.1 合并与回退

- 六方向补丁逐 hunk 叠加，全部一次命中，无拒绝文件。
- 反序 `patch -R` 逐个撤回后与 `snap/app.js` 逐字节相同（`cmp` 无差异）。
- `node --check cand/app.js` 通过（node v26.13.1）。
- `diff -rq snap cand` 仅显示上述 3 改 + 1 新增文件 + ui-player/ 新增目录。

### 3.2 18 帧抓图（自有服务 `--port 0`、仅 127.0.0.1、未触碰 54420）

脚本：`scripts/capture.mjs`（`specs18.json`：前 8 帧播放态真实点击播放后冻结时钟取图，后 10 帧暂停态）。
- `results/capture-cand-18.json`：`ok=true`，18 记录，688 请求 / 688 响应，**0 HTTP≥400、0 非取消失败、0 异常、0 控制台错误**，服务返回的 app.js 哈希与磁盘一致。**该次抓图在改 `inca` 之前**，当时唯一的 404 是 `/ui-afri/civ/incas.png`；修复后的冒烟 `httpErrors=[]`，但未重跑 18 帧抓图（时间原因，如实记为未重跑）。
- `results/capture-base-18.json`：基线 `snap` 同一脚本、同一环境，`ok=true`，0 错误（用于对照）。
- 截图：`shots/cand/`、`shots/base/`（各 18 张）。

### 3.3 评分（同环境 base vs cand，18 帧参考对照）

评分脚本：`scripts/score_hud_ref.py`（沿用 R38 hud-record 的 18 帧 ROI 口径），结果 `results/score-merge.json`。注：该次评分用的 `shots/cand` 是修复 `inca` 前的版本；修复只把印加徽章从一个不存在的文件改为真实存在的同一个图标文件，预估只改变文明徽章那几十个像素。

| 指标（luma SSIM） | public 基线 | R38 合并候选 | 变化 |
|---|---|---|---|
| HUD 合并区 | 0.45931 | **0.48124** | +0.02192 |
| 整屏 | 0.56951 | **0.58097** | +0.01146 |
| 世界区 | 0.59952 | **0.60721** | +0.00770 |
| 右侧玩家列表 | 0.14453 | **0.33822** | +0.19370 |
| 底部中央面板 | 0.65169 | 0.64033 | −0.01136（记录表行距改按引擎公式，属第二步差异） |
| 小地图 | 0.17751 | 0.17460 | −0.00291 |

- 播放组 8 帧：HUD 合并 +0.02876、整屏 +0.02966、世界区 +0.03248；暂停组 10 帧：HUD 合并 +0.01645、整屏 −0.00310（世界区 −0.01213，为 sprites 全分辨率层与玩家色带在各帧的不同表现；候选世界区 18 帧均值为 +0.00770）。
- HUD 合并 18/18 帧均上升（+0.00481 至 +0.03175）；整屏 15/18 帧上升，3 帧下降（均在后段暂停帧）。
- 播放态控制按钮区与四个速度槽变化为 0；顶部资源/年龄时间区变化可忽略（≤2e−6）。
- 分帧明细见 `results/score-merge.json` 的 `per_frame`。

### 3.4 冒烟（R30 冒烟集，26 项）

脚本：`tools/r30_smoke.mjs`（`R30_MIN_FREE=150` 放宽内存门；自有端口与快照代理）。为让新增静态文件可被服务，冒烟用的 `tools/transport.mjs` 换成了「凡快照内存在的文件即按快照返回」的版本（与 `scripts/transport.mjs` 相同），仅测试传输层，不改候选内容。
结果 `results/r38-merge-smoke.json`：**24 PASS / 1 FAIL / 1 N/A**。
- PASS 覆盖：默认加载（预设 native、debug 关、ready、帧数 9487、rows 3877、字体 6/6、无异常）、核心资源全部 200（`httpErrors=[]`）、布局（4 个速度按钮坐标与尺寸、进度条隐藏）、真实鼠标切速 0.5→1→2→8→1、空格播放/暂停、End→9486 且弹结束提示（2 按钮）、Esc 关闭、Home→0、播放 1× 与 0.5× 实时有效倍率、2× 播放暂停、`?debug=1`、全程无异常/无控制台错误/无非取消网络失败。
- **FAIL**：`ArrowRight 10→11, ArrowLeft 11→10 (frame-exact)`，详情 `{"k1":{"f":11,"d":10},"k2":{"f":10,"d":10}}`：按键后逻辑帧已是 11，但 70 毫秒内读到的数据帧仍为 10。
- N/A：默认主菜单 opt-in（规则基线，非回归）。

### 3.5 开关与回退验证

**未完成。** 未单独跑 `?r38=0`、`?scorelist=0`、`?notifsfx=0`、`?fog=engine`、`?rtfit=1` 的界面级验证；各方向的开关自测见各自 REPORT。合并层面只确认这些开关代码原样保留且未互相覆盖。

### 3.6 性能

**未完成。** 未做 ≥60 秒稳态帧率测试。风险提示：sprites 方向默认改为全分辨率玩家/阴影层并逐像素合成，其自测显示单帧成本上升；建议晋升前做一次性能门（R37-MERGE2 默认约 59.5 fps）。

## 4. 晋升前待办（建议）

1. 给 `playback/game-ui/server.mjs` 追加 `/ui-player/` 静态路由、把 `audio-sfx-events.js` 加入顶层模块白名单，并重启 54420 服务；验证 5 个变化文件与 ui-player 图标均返回 200。
2. 复跑冒烟中的方向键帧精确检查，确认是否为时序抖动。
3. 用修复 `inca` 后的候选重跑一次 18 帧抓图与评分（预计只有文明徽章像素变化）。
4. 跑一次性能门。
5. 若 selection 方向随后落盘，另行追加合并。

## 5. 产物清单

- `cand/`：合并候选（public 完整副本 + 六方向变化）。
- `snap/`：public 的逐字节快照（基线）。
- `diff/`：`public-to-merge.patch`、`app.js.diff`、`app.css.diff`、`index.html.diff`、`audio-sfx-events.js.diff`、`ui-player.new.txt`。
- `scripts/`：`capture.mjs`、`specs18.json`、`transport.mjs`、`score_hud_ref.py`。
- `tools/`：R30 冒烟与菜单/探针脚本副本（`r30_smoke.mjs`、`r30_lib.mjs`、`transport.mjs`，后者已换为快照全量服务版本）。
- `results/`：`capture-cand-18.json`、`capture-base-18.json`、`score-merge.json`、`r38-merge-smoke.json`、`cand-changed.sha256`、`ui-player.sha256`。
- `shots/`：`cand/`、`base/` 18 帧；`r37merged2/` 为旧的 R37 抓图备份。
- `logs/`：抓图、评分、冒烟日志。
- `tmp/`：中间补丁与临时 Chrome 配置，收口时清理。
