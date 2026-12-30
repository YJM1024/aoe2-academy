# R33 合并与门禁报告（给 Lead 的交付单）

本次：R33 五条线（hud / stats / colorlight / terrain-mesh / audio）合并为一份候选，放在 `playback/game-ui/work/r33/merge/snap/`。结论：**可以提升进 public**，条件是同时应用生产服务器的两处静态路由补丁（否则两个新脚本不被提供）；合并后自带测试无回归，唯一的冒烟 FAIL 已定位为测试计时竞态。详细证据见同目录 `REPORT.md`。

## 1. 交付物（全部在 `playback/game-ui/work/r33/merge/`）

- `snap/` —— 完整候选目录（443 个文件，其余 438 个与 public 基线逐字节相同）。
- `diffs/merge.diff` —— 相对 public 的统一 diff（920 行）。
- `changed-files.txt` —— 改动清单（M app.css、M app.js、M index.html、A audio-game-music.js、A colorlight.js）。
- `SHA256SUMS.txt` —— 候选全部 443 个文件的 sha256，`shasum -a 256 -c` 全过。
- `results/FINAL-STATE.json` —— 候选与基线的哈希/字节清单（冻结于 2026-12-27 05:29 CST）。
- `server.mjs.diff` —— 生产服务器静态白名单的 1 行补丁（见 §3）。
- `REPORT.md` —— 完整合并报告（变更归属、默认/回退开关、验证数字、风险）。
- `scripts/`（复用 `r30_lib.mjs`，新增 `capture_stats_merge.mjs`、`probe_gate.mjs`、`inventory.mjs`、`ref_capture.mjs`、`probe_step.mjs`）、`results/`、`logs/`、`shots/`、`ssim/` —— 脚本、结果、日志、截图、SSIM 原始数据。

候选哈希（冻结）：app.css 250187b1718580dc…（27579 B）、app.js 2a1092c75b106579…（338149 B）、index.html 9c92e39a100cf2b5…（19125 B）、audio-game-music.js 2ed40c3e112fc2a3…（21315 B）、colorlight.js 043ec12fc7280b25…（10600 B）。public 基线未动（app.js 仍 7738a650… / 339806 B，server.mjs 仍 e9e1110b… / 19740 B）。

## 2. 需要 Lead 在提升时做的两步

1. 把 `snap/` 中 5 个改动文件复制到 `playback/game-ui/public/`（脚本见 `REPORT.md` §3；只复制 5 个文件即可，其余相同）。
2. 给 `playback/game-ui/server.mjs` 应用 `server.mjs.diff`：在静态白名单那一行追加 ` || p === '/colorlight.js' || p === '/audio-game-music.js'`。补丁文件头部路径写的是 `../../../server.mjs` 与 `tmp/server.mjs.patched`（相对 merge/），可直接 `patch -p0` 或在编辑器中手工追加。**未打此补丁前，生产服务器会 404 两个新脚本，页面报错。**

## 3. 默认开启与回退开关（合并后）

| 线 | 默认 | 回退 |
|---|---|---|
| HUD 顶/底条 | 开 | `?hudfix=0`（off/legacy/none 同） |
| 统计页（标题装饰等） | 开 | — |
| 色彩光照 | 开 | `?colorlight=0` |
| 地形高度场（TER_HZ → 0.4082483） | 开 | — |
| 对局配乐（audio-game-music.js） | 开 | `?gamemusic=0` / `?music=0`；运行时 `api.setMusicEnabled(false)` |

未并入默认（保持独立）：terrain-blend（`?terrain=blend`）、controls（`?ctl=1`）、sprites（`?r33=1`）、options（无开关/近似）、fog、cliffs、perf-memory、runtime-ledger（后四条无代码改动）。

**合并侧唯一偏离**：基线 index.html 的 `#hudfix-top/#hudfix-bottom` 没有初始 `hidden`，`?hudfix=0` 回退无效（旧行为 bug）。候选给两处补 `hidden`；app.js 的 HUDFIX 默认会解除隐藏，默认渲染哈希与修复前逐字节相同（11a3d172…），`?hudfix=0` 时两条隐藏（display none、尺寸 0）。不改 public 基线，仅候选内修复。

## 4. 验证结论（全部在合并后快照上重跑）

- 语法：`node --check` 4 个脚本通过。
- 冒烟：24/26 PASS、1 FAIL、1 N/A、0 错误。唯一 FAIL 是 `ArrowRight 10→11` 读帧时测试 60 ms 竞态（`results/probe-step-merge.json` 证明按键后 1–3 ms 内 dataFrame 与 frame 一致，最终帧正确）。N/A 是主菜单默认关闭（`?mainmenu=1` 才开）。
- 规则检查：34/35 PASS、0 FAIL、1 N/A，`ok=true`（9487 帧可达且只停真实帧、默认跟随录像镜头、拖拽后自由视角、各试验开关默认关闭等）。
- 渲染对照：默认候选与修复前默认 PNG 同哈希；`?hudfix=0` 世界区逐像素等于默认、顶底栏差异 MAE 约 30–34；`?colorlight=0` 世界区与仅 terrain-mesh 的 MAE=0.0；`?gamemusic=0` 像素与默认逐字节相同；public + `?hudfix=0` 等于 public 默认（证实基线旧开关无效）。
- 配乐：手势前 ctx=suspended、未启动；真实鼠标手势后 ctx=running、playing=true、starts=1、循环 117.251916 s、缓冲 118.153854 s、−2 dB；无错误。`?gamemusic=0` 禁用后不建源不启动。无头环境无法证明“听到声音”及实时钟推进（既有、已登记）。
- 统计页 5 标签：全部打开加载，截图 `shots/stats-merge-tab1..5.png`，SSIM 0.983648 / 0.983301 / 0.981707 / 0.982355 / 0.983715（≥0.98），9/9 关键 HUD 区 ≥0.95（最低 0.9731），指标门槛全过；锚点资格未评定（仅度量）。tab3 余量仅 +0.0017。
- HUD DOM：默认两 bar 显示且为原版贴图；`?hudfix=0` 两 bar `hidden=true`、display none。
- 过程清理：本轮无残留 Chrome/私有服务器进程。

## 5. 风险与未解（随候选提升一并登记）

1. 生产服务器路由补丁必须在提升时同步应用。
2. colorlight 在无头软件 Canvas 上使每帧投影中位耗时约 40.9→76.4 ms；真实浏览器 GPU 帧时间未测；光照的多个子项（单位光照系数、水面、阴影、雾、晕影、辉光、后期 AA、光照贴图顶点 z 抬升、3×3 子顶点）未实现，见 color/REPORT.md §3。
3. 统计页 SSIM 余量很小；文字/MSDF 差距与原型附加物（水印、时钟副行、定位器）仍在。
4. 配乐只证明结构与无错，听感与实时钟推进需真机；对局暂停不停配乐是已记录决定；44 个对局内音效事件按规范默认不接入。
5. 地形高度场只改顶点高度（4 顶点/格）；3×3 子顶点按引擎证据不实现，见 terrain-mesh/REPORT.md 未解项。
6. 未做逐行 code review；五线叠加以门禁与专项探针为覆盖证据。

如需，我可以按 Lead 指示直接把 5 个文件复制到 public 并应用 server 补丁（本轮按任务边界未改 public / server.mjs）。
