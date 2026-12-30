# R38 精灵精确路径 · 优化交接说明（给 sprites 方向下一轮）

日期：2026-12-27 19:30（Asia/Shanghai）
交接人：r38-promote（晋升子任务）
接手对象：r38-sprites 方向（下一轮性能优化）

## 1. 一句话现状

R38 精灵精确路径（按引擎规则做玩家色换色与阴影合成）已在正式页面里，但**默认关闭**，只有地址带 `?r38=1` 才启用。原因是它在 1080p 播放时把稳态帧率从约 60 帧降到约 13 帧，没过性能门。逻辑、规则依据与自测记录都在 `work/r38/sprites/REPORT.md`，下一轮要做的是**同样的画面、更低的开销**，然后把默认开关切回来。

## 2. 开关语义（当前正式页面）

| 地址 | 效果 |
|---|---|
| 无参数（默认） | 旧近似路径：R37 的二分之一分辨率玩家色蒙版 + 四分之一分辨率阴影，默认 60 帧。 |
| `?r38=1`（或 `true`/`on`/`yes`） | 开启 R38 精确路径：全分辨率原始玩家层与阴影层 + 逐像素合成。 |
| `?r38=0`（或其它值） | 回到旧近似路径（与默认相同）。 |
| `?layers=off`、`?layers=main`、`?layers=player`、`?layers=shadow` | 原语义不变，仍然整层开关；`?layers=off` 即使同时给 `?r38=1` 也不画玩家层与阴影层（已实测）。 |
| `?lite-layers=1` | 旧的 lite 试验路径，与本次无关，保持原样。 |

开关解析位置：`playback/game-ui/public/app.js` 第 4141 行（`ST.r38Exact = ['1','true','on','yes'].includes(...)`）。切换默认值只改了这一个布尔表达式与两处注释，见 `work/r38/promote/diff/app-r38-toggle-only.diff`（13 行）。

## 3. 精确路径的代码位置（public/app.js 当前行号）

| 行 | 内容 |
|---|---|
| 1015–1021 | 规则来源注释（SP-17 / COL-05 / SP-31 / SP-35 / SP-36）。 |
| 1022 | `R38_TEAM_INIT`：内置 8 项队伍色表，键序 P1,P2,P3,P4,P8,P5,P6,P7。 |
| 1024–1034 | `r38TeamPixel(R,G,B,M,T)`：队伍换色块逐像素公式（三点色带、蒙版插值、亮度因子），纯函数。 |
| 1035–1060 | `r38PlayerComposite(...)`：玩家色合成。每次调用：清空共享暂存画布 → `drawImage` 主图 → `getImageData` 读主图像素 → `drawImage` 蒙版层 → `getImageData` 读蒙版 → 逐像素循环（alpha 硬切 <128 置 0；M≤0 直接保留；否则调 `r38TeamPixel`）→ `putImageData` 写回 → 由调用方再 `drawImage` 到场景。 |
| 1061–1082 | `r38ShadowDraw(...)`：阴影合成。读全分辨率强度页 → 逐像素算 `w = min(s,0.375)×2`、因子 `255×(1−w)` 写进另一张 RGBA 因子图 → `multiply` 混合到已绘场景。 |
| 1125–1138 | `apLayerImagesFor(...)`：`ST.r38Exact` 时改用原始全分辨率页路径 `pg.player` / `pg.shadow`（`full:true`），否则走旧的派生小图。 |
| 1830–1834 | 阴影分支：`shadowImg && ST.r38Exact && want.shadow.full` → `r38ShadowDraw`，否则旧 `drawImage` 路径。 |
| 1846–1855 | 玩家层分支：`playerImg && ST.r38Exact && want.player.full` → `r38PlayerComposite` 后把暂存画布画到 `(dx,dy,dw,dh)`；否则旧 `source-atop` 线性叠加路径。 |
| 1397–1409 | `apScratchFor(w,h)`：共享暂存画布（只增不减，最大实测 404×236）。 |
| 7399 起附近 | 无（本路径没有其它入口；`ST.r38Calls`/`ST.r38Pixels` 是探针计数器，仅统计）。 |

关键事实：精确路径**只动这两个绘制分支与取图选择**，规则公式本身不依赖性能实现；优化可以只换合成手段，不改公式与取图口径。

## 4. 实测代价（2026-12-27 晚，同一台 Mac，无头 Chrome 149，1920×1080，1× 播放 60 秒，关闭 GPU 标志未加）

数据在 `results/`；设备与脚本一致，只有被测版本不同。

| 被测 | app.js | 稳态帧率 | 帧间隔 p50 / p90 | 每帧绘制总耗时 | 小地图 | 进程树内存（暂停时） | 主机负载 start→end |
|---|---|---|---|---|---|---|---|
| 晋升前基线（R37 默认） | b4812c6d… | 59.93 帧/秒 | 16.7 / 16.7 ms | 9.12 ms | 1.89 ms | 1722 MB | 18.8 → 20.8 |
| 晋升后默认（R38 精确路径开） | 4e30b123… | 12.96 帧/秒 | 83.4 / 116.6 ms | 68.60 ms | 1.91 ms | 2416 MB | 16.9 → 11.2 |
| 晋升后默认第二次（同上） | 4e30b123… | 13.23 帧/秒 | 100 / 116.7 ms | 66.76 ms | 2.15 ms | 1652 MB | 40.1 → 51.9 |
| 晋升后 `?r38=0`（旧路径） | 4e30b123… | 59.98 帧/秒 | 16.7 / 16.7 ms | 9.22 ms | 1.87 ms | 1442 MB | 13.6 → 27.8 |
| 调整默认后（最终交付） | b666a33d… | 60.00 帧/秒 | 16.7 / 16.7 ms（p99 16.8，最大 16.8，>50ms 长帧 0） | 8.82 ms | 1.87 ms | 1815 MB | 22.0 → 14.0 |

成本探针（`tools/probe_r38cost.mjs`，运行中服务器 54420，连续 4 秒）：该探针在 r1 阶段（精确路径仍是默认时）运行——第一段无参数（精确路径开）每帧约 **21.7 次**玩家合成调用、约 **0.95 百万像素** 走逐像素循环，渲染总耗时每帧均值约 100.5 ms；第二段 `?r38=0`（旧路径）每帧 0 次调用、均值约 81.2 ms。当时脚本把绝对毫秒写成门槛而判 FAIL，数据本身有效，结论只看上面 60 秒正式门。**注意探针的 URL 语义是按旧默认写死的**（第一段无参数、第二段 `?r38=0`），现在默认已翻转为关，直接重跑会把两段对调，需把第二段改为 `?r38=1` 才能比较。

## 5. 根因判断（供优化起点，不是定论）

- 每个玩家层精灵每次绘制都做「读回主图像素 + 读回蒙版像素 + JS 逐像素双循环 + 写回暂存 + 再把暂存画到场景」，并且强制了 2D 画布软件读回路径（`getImageData(willReadFrequently)` 实际为 false，Canvas 每次读回都可能触发 GPU→CPU 同步）。CPU 侧只算 0.95 百万像素/帧，而单帧因此多出约 60 ms。
- 阴影同样逐像素读回再写因子图，再用 `multiply` 整幅混合。
- 旧路径的对应步骤是 1 次浏览器内缩放绘制 + 1 次 `source-atop` 混合，几乎零 JS 像素循环。这解释了约 56 ms 的差额都来自 R38 分支。
- 另注意 sprites REPORT §4 已记录：全分辨率页进入统一素材预算后出现页面被调度器跳过的情形（f0 跳 2/26、f300 跳 6/33、f900 跳 2/31；`?apmb=96` 可全量）。优化时不要把「预算上调」当作默认修复，除非有规范依据与单独口径。

## 6. 建议的优化方向（按性价比排序，需各自验证画面与规则不变）

1. **WebGL 通道**：把队伍换色块与阴影权重做成片元着色器，用纹理采样替代 JS 循环与 `getImageData`。这是原版本来就是 GPU 着色器的结构，也最可能直接过门。验收：`?r38=1` 画面与当前 CPU 版逐像素一致（或差异有原版依据说明），60 秒门 ≥ 约 59 fps。
2. **整块查表（无 WebGL 时的退路）**：玩家色公式只有主图亮度 L 与蒙版 M 两个输入、8 套队伍色，可预烘 8×256×256 的 LUT 或在 `OffscreenCanvas`/`ImageData` 上整块计算避免逐像素分支，并把暂存画布以 `willReadFrequently:true` 创建或改用 `createImageBitmap` 路径，减少 GPU 同步。
3. **减少读回次数**：主图与蒙版一次 `drawImage` 拼到同一张暂存后一次读回；阴影与玩家层共享读回。
4. **缓存**：同一页精灵在同帧/跨帧重复出现时可缓存已合成结果（按 精灵 id+队伍色+帧 做键），但要核对原版每帧 meta 变化的影响（SP-29 的 meta 奇偶丢弃本来就待补）。

## 7. 下一轮的验收门（照搬本轮的脚本即可）

在 `work/r38/promote/` 目录下：

- 语法：`node --check <候选>/app.js`。
- 18 帧抓图：`node scripts/capture.mjs --variants cand --out results/capture-public-18.json`（`scripts/capture.mjs` 里 `SNAPS.cand` 指向 `public`，测前把候选 `app.js` 拷进 `public` 或改指候选副本）。要求 18 帧全部到位、0 控制台错误 / 异常 / HTTP 错误 / 网络失败。
- 冒烟：`R38_LIVE_ORIGIN=http://127.0.0.1:54420 R30_LABEL=r38-perf-smoke R30_MIN_FREE=150 node tools/r30_smoke.mjs --snap <public 绝对路径> --out r38-perf-smoke`。目标 26 项 25 PASS / 0 FAIL / 1 N/A（N/A 是主菜单 opt-in，固定项）；ArrowRight 帧步进要 `frame` 与 `dataFrame` 同为 11/10。
- 开关：`R38_LIVE_ORIGIN=http://127.0.0.1:54420 R38_MIN_FREE=150 node tools/probe_flags.mjs`。注意该脚本现在按「默认关、`?r38=1` 开」断言；若下一轮把默认切回开，需要把 `probe_flags.mjs` 的声明重新对调（默认 true、`?r38=0` false），并在 `SPRITES-PERF-HANDOFF.md` 记一句。
- 性能：`node scripts/bench.mjs --label <名字> --mode headless --snap <public 绝对路径> --play-ms 60000 --steady-skip-ms 5000 --sample-ms 0`。门：稳态 ≥ 约 59 帧/秒（基线 59.9–60.0），帧间隔 p50/p90 16.7 ms，>50 ms 长帧 0，每帧绘制总耗时 ≈ 9 ms 量级（不是 60+）。**测前用 `os.loadavg()` 确认主机负载与同期其它子智能体任务没有把机器压满**；本轮曾在负载 40–99 时测出假的 13 帧，换基线与候选必须同负载窗口背靠背测。
- 哈希：改 `public` 后跑 `node scripts/update-hashes.mjs`（从 `playback/game-ui` 运行）与 `node scripts/verify-hashes.mjs`，要 0 bad / 0 missing / 覆盖无缺口。
- 每轮收尾清理 `tmp/`（Chrome 配置与压测缓存）并写 `work/CLEANUP-LOG.md`。

## 8. 待补的原版边界（不得用优化之名补近似）

`work/r38/sprites/REPORT.md` §4 的 U-A/U-B（阴影写入端混合、深度写入）、meta 奇偶丢弃（SP-29）、队伍色表运行期是否被改写、地形属性光照、tint、damage 变暗等仍缺原版运行期证据。本轮晋升没有补任何一项；优化只允许换实现手段，不得填这些值。

## 9. 本轮留下的证据与文件

- `work/r38/sprites/REPORT.md`：规则—实现对照、未证边界、元素级自测 13/13。
- `work/r38/promote/results/`：`r38-promote-60s.json`、`r38-promote-60s-r2.json`（精确路径开的两次 60 秒门）、`r37-baseline-60s.json`（晋升前基线）、`r38-promote-60s-r38off.json`（旧路径）、`r38-promote-final-60s.json`（最终默认）、`r38-promote-cost.json`（成本探针）、`r38-promote-flags.json`、`r38-promote-smoke-2.json`、`capture-public-18-r2.json`（18 帧）、`flag-shot-diffs-r2.txt`、`verify-hashes-r2.txt`。
- `work/r38/promote/shots/`：`cand/cand-hd-01..18.png`（最终默认路径的 18 帧）、`flags/`（9 张开关对照图）、`r30-smoke-*-final.png`。
- `work/r38/promote/diff/app-r38-toggle-only.diff`：默认开关切换的 13 行差异。
- `work/r38/promote/PROMOTION.md`：晋升全记录与取舍依据。
