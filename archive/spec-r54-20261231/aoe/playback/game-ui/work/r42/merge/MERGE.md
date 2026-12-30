# R42 合并记录（r42-merge）：队伍色描边 × 时代界面 × 地形图层 × 全屏颜色合成

日期：2026-12-28。目录：`playback/game-ui/work/r42/merge/`（下称 merge）。晋升前基线：`playback/game-ui/public/`（R41 晋升后的默认，app.js `d5f8f71f…`）。
性质：内部实施文档，给 Lead 与后续轮次查证。未提交 git，未启动原版游戏或 Capture Age。

## 一、结论

R42 四条线里有代码改动的四条（sprites 队伍色/描边、hud 时代名称、terrain 地形图层、compose 全屏颜色合成）合并为一份候选。三方合并共 1 处冲突（第 7 行附近：hud 新增的时代名称块与 compose 新增的 `let ctx = null;` 相邻），已手工解为两者都保留；其余 13 个 hunk 自动合入。合并候选相对 public：`app.js` 14 hunk（+80/−11 行量级）、`index.html` 1 hunk（加 `<script src="/colorcompose.js">`）、新增 `colorcompose.js`、`server.mjs` 白名单加一行（`/colorcompose.js`）。四条来源的改动逐行都在合并结果中，无一条丢失（`scripts/check_sources_preserved.py` RESULT PASS）。

全部门禁在含快照 `tmp/snap-cand` 上通过：冒烟 36/36、r40 交互探针 13/13、音频浏览器冒烟 27/27、开关矩阵 18/18、界面人脸探针 9/9、地形图层开关 4/4、单元测试 16（年龄条，合并后补测）/14（计数）/37（音频）/35（时代名）/表完整性（134 条）、18 帧抓图零错误。18 帧抓图：默认视角下合并候选相对 R41 默认差异 0.2284–1.0559%（均值 0.5869%，逐帧与 sprites 单线 18 帧结果完全一致，全部来自队伍色 alpha 改动）；`?r42alpha=0` 时 18/18 帧与 R41 默认逐字节相同。四个开关各自归属明确。

性能背靠背 2 对（每段 45 s，顺序交替）：帧率均值 57.3 对 58.795，绘制均值 8.73 对 7.267 ms，最差的一对（新臂首次运行）绘制 +2.897 ms、帧率 −2.77；第二对绘制 +0.03 ms、帧率 −0.22、内存持平。慢的一对伴随 loadavg 从 3.9 升到 5.8、CPU 占用 32.7%，属环境噪声还是合并代价未确认；按最保守口径记录在案，不宣称零回退。

晋升已由本线执行（见 `PROMOTION.md`）：public 四文件已替换为候选，server.mjs 白名单已加，54420 已重启；实服五文件 HTTP 200 且哈希等于磁盘；哈希清单已更新并通过 verify（bad 0、missing 0、uncovered 0）。

## 二、候选组成

基线 public：`app.js d5f8f71f… 408108 B`、`index.html ecaba693… 21798 B`、`colorlight.js 8a22c920… 32653 B`、`app.css 868f40f1… 29308 B`（未动）、`server.mjs 4035fee9… 20404 B`（本线改白名单前）。

| 文件 | public（前） | 各线候选 | merge 候选 | 来源 |
|---|---|---|---|---|
| app.js | d5f8f71f 408108 | sprites、hud、terrain、compose 四线各改 | **494cd0d5 418276** | 合并 |
| index.html | ecaba693 21798 | 只 compose 改 | **68584084 21839** | compose |
| colorcompose.js | — | compose 新增 | **3f190494 15618** | compose |
| colorlight.js | 8a22c920 32653 | 无改动 | = public | — |
| app.css | 868f40f1 29308 | 无改动 | = public | — |
| server.mjs | 4035fee9 20404 | 本线改白名单 | **a3062f4e 20432** | merge（静态白名单加 `/colorcompose.js`） |

`cand/` 与晋升前 `tmp/snap-base/` 的 `diff -rq` 仅 3 处：app.js、index.html 不同，新增 colorcompose.js。`cand.sha256` 三行；`cand.patch` 为两文件 unified diff（205 行）。

各线改动要点（依据见各线 `SUMMARY-TO-LEAD.md`）：

- **sprites（队伍色/描边）**：默认开启队伍色 alpha 混合；`?r42alpha=0` 回退。合并 hunk 2 个。
- **hud（时代名称）**：`AGE_ANTIQUITY`、`R42_ANTIQUITY_STYLES`（含 CivPersian/CivGreek/CivMacedonian/CivThracian/CivPuru）、`AGE_ERA_OFF`、`ageNamesForCiv(civ)`；`ageBarState(f, p1)` 内 `const AGE = ageNamesForCiv(p1.civ)`，静止态与升级进度态都取同一名称来源。`?ageera=0` 回退。hunk 2 个。
- **terrain（地形图层）**：134 条地表图层表（单一长行），`?terlayer=0` 回退。hunk 2 个。
- **compose（全屏颜色合成）**：新文件 `colorcompose.js`（WebGL 合成、光照贴图、五步后处理放入同一程序），`app.js` 9 个 hunk 接入（`ctx` 选择、begin/compose/applyPost 条件、R42_COMPOSE 分支等）；仅 `?compose=1` 开启，默认关闭。
- **controls / audio**：无候选（controls 候选 == public），不参与合并。

## 三、合并方法与冲突解决

方法：在 `tmp/mf/` 以 public 的 app.js 为 base，依次 `git merge-file -p m.js base.js <other>`：sprites → hud → terrain → compose。前三次 rc=0；compose 一次 rc=1，唯一冲突 hunk 位于第 7 行附近——hud 在顶部插入 `const AGE_ANTIQUITY = …` 等常量块，compose 在 `let ctx = null;` 一行处插入 `let ctx = null;` 前的差异。解法：`let ctx = null;` 行保留在前，hud 常量块整块保留在后，不改任何一方语义。结果 `cand/app.js` 由 `node --check` 通过；`cand/index.html` 只多一行 script 标签；`cand/colorcompose.js` 与 compose 线候选逐字节相同；`cand/` 其余文件从晋升前 public 拷贝补齐（`rsync --ignore-existing`）。

保留核对 `scripts/check_sources_preserved.py`：对每条来源的 (base→source) diff，所有新增行必须出现在合并结果、所有删除行必须不再出现：sprites 2 hunk +17/−1、hud 2 hunk +15/−0、terrain 2 hunk +5/−3、compose 9 hunk +43/−7，missing 全 0 → PASS。合并相对 public 的 app.js 共 14 hunk，与四线 hunk 数之和一致。

## 四、门禁结果（合并快照 tmp/snap-cand，TAG=r42-merge）

| 门 | 结果 | 文件 |
|---|---|---|
| 冒烟（runtime smoke） | 36/36 ok | results/r42-merge-smoke.json |
| r40 交互探针 | 13/13 | results/r42-merge-ctl.json |
| 音频浏览器冒烟 | 27/27 | results/r42-merge-av.json |
| 开关矩阵 | 18/18 | results/r42-merge-flags.json |
| 界面人脸探针（hudfaces） | 9/9 | results/r42-merge-hudfaces.json |
| 地形图层开关（terlayer） | 4/4 | results/r42-merge-terlayer.json |
| 18 帧抓图（cand/base） | ok，36 条记录零错误 | results/r42-merge-capture.json、shots/cand、shots/base |
| 单元：年龄条（合并后新写 harness） | 16/16 PASS | results/r42-merge-unit-agebar.json、logs/r42-merge-unit-agebar-merged.log |
| 单元：时代名 | 35/35 PASS | results/r42-merge-unit-ageera.json |
| 单元：计数 | 14/14 | results/r42-merge-unit-counters.json |
| 单元：音频 | 37/37 | results/r42-merge-unit-audio.json |
| 单元：地形表完整性 | 134=引擎 134、4 个回放 ID 未变、遮罩 18 引用缺 0、85 个图层贴图 10 个在包内（75 个本回放不用）、55 条回退 blend_mask_01.png | logs/r42-merge-unit-table.log |
| 哈希校验 | deliverables 3455 行 checked、bad 0、missing 0；coverage uncovered 0 | logs/r42-merge-verify-after.log |

单元说明：原 `scripts/unit.mjs` 只抽 `ageBarState` 函数体，合并后其中引用 `ageNamesForCiv` 报 `ReferenceError: ageNamesForCiv is not defined`（gate 日志 logs/r42-merge-unit-agebar.log 保留）。补写 `scripts/r42units/unit_agebar_merged.mjs`：从 cand/app.js 同时抽 `R30_CIV_HUD_STYLE`、`AGE_ANTIQUITY`/`ageNamesForCiv` 块与 `ageBarState`，`location.search` 置空，16 项全过。这是测试脚手架适配，不改候选。

## 五、18 帧逐像素归属（主抓图，--disable-gpu）

`results/pixdiff18-merge.json`（脚本 `scripts/cmp18.py cand "" base ""`）：18 帧全有差异，0.2284–1.0559%，均值 0.5869%，单像素最大通道差 38–52，bbox 位于左下角区域。与 sprites 单线 `work/r42/sprites/results/r42-diff-18.json` 的 changed/pct/maxAbs 逐帧相同（18/18 字段一致）→ 默认路径的唯一可见变化是队伍色 alpha。shots/cand 与 sprites 的 shots/on18 的 png 字节不同（不同 Chrome flags，渲染路径不同），不能跨脚本比字节，只能比统计量。

补充抓图（同脚本、同 run 内比较，`capture_merge_q.mjs` 用 swiftshader/WebGL flags，与 gate 的 --disable-gpu 不可跨脚本比）：

| 对比 | 结果 | 说明 |
|---|---|---|
| `?r42alpha=0`：合并候选 vs public | 18/18 帧字节相同 | alpha 关掉后与合并前逐字节一致 → 其余三线默认无可测变化 |
| `?ageera=0`：public 基准（b_age） vs 无查询 public（b_alpha） | 18/18 字节相同 | 该 query 不影响 public |
| `?ageera=0`：候选（c_age） vs public（b_age） | 0.1685–0.958%（均值 0.499） | 等于 sprites 效应（同样区间）→ 无 ageera 额外差异 |
| 候选默认（c_alpha） vs `?ageera=0` 候选（c_age） | 0.1685–0.958%（均值 0.499） | 同上，idle/默认时代名无可测差异 |
| `?terlayer=0`：public（b_ter） vs public 默认（b_alpha） | 8.5–14.2% | 关掉 R41 地形图层，期望内 |
| `?terlayer=0`：候选（c_ter） vs public（b_ter） | 0.1686–0.9589%（均值 0.4987） | 仅 sprites 效应 → terlayer=0 回退干净 |
| `?terlayer=0`：候选（c_ter） vs 候选默认（c_alpha） | 9.1–15% | 地形图层开关生效 |
| `?compose=1`：候选 | 18 张，compose.on=True、err=None、composeCalls 18–112、composeError=None、postCalls 0 | 全屏合成走通 |

抓图报告：r42-merge-capture-alpha0 / -ageera0 / -ter0（各 36 条，b_*/c_* 配对）与 -compose（18 条 comp），均在 results/。**教训**：第一版用共享 tag bq/cq 并逐次覆盖 shots 目录，导致报告 sha 与磁盘不符；已改成每次唯一 shot 目录（shots/b_alpha、c_alpha、b_age、c_age、b_ter、c_ter、comp）并删掉 bq/cq，最终四份报告磁盘 sha 与报告 100% 匹配。

## 六、性能（背靠背，2 对 × 45 s，顺序交替）

脚本 `scripts/bench_ab_r42.sh`（NEW_SNAP=tmp/snap-cand、BASE_SNAP=tmp/snap-public、PREFIX=r42-merge、PLAY_MS=45000、ROUNDS=2）。汇总 `results/bench-ab-summary.json`，原始四份 `results/r42-merge-{new,base}-r{1,2}.json`。

| 轮 | 臂 | fps | p50/p90 | 绘制 ms | 小地图 ms | 最差帧 ms | afterGc RSS MB |
|---|---|---|---|---|---|---|---|
| r1 | base | 59.07 | 16.7/16.7 | 7.35 | 1.896 | 366.7 | 2056.0 |
| r1 | new | 56.3 | 16.7/16.8 | 10.247 | 2.781 | 350.1 | 2085.7 |
| r2 | base | 58.52 | 16.7/16.7 | 7.184 | 1.849 | 366.6 | 2046.6 |
| r2 | new | 58.3 | 16.7/16.7 | 7.214 | 1.849 | 350.1 | 2030.1 |

配对差（new−base）：fps −2.77 / −0.22（均值 −1.495），绘制 +2.897 / +0.03 ms（均值 +1.463），小地图 +0.885 / 0 ms。r1 新臂 loadavg 5.8、CPU 32.7%，同轮 base loadavg 3.9、CPU 26.4%。r2 两臂基本持平。每臂错误 0、无 fatal。结论：不能证明零回退；最差口径是绘制 +2.9 ms（约 +40%）、帧率 −2.8 fps、内存 +30 MB，第二对持平，是否环境噪声未确认。默认路径未开 compose（`?compose=1` 才开），预计不增加日常成本；未对 compose 开启态做性能测量。

## 七、未做与限制

- 本次只做逻辑一致性层面的合并与开关核对，未做逐像素精确对比（第二步），未启动原版游戏。
- compose 默认关闭；`?compose=1` 的 18 帧只验证了走通（无错误的合成调用与画面变化），未逐像素对照参考实现。
- 未对 `?compose=1` 做性能测量。
- controls / audio 无候选，保持 public。
- `server.mjs` 白名单新增 `/colorcompose.js` 是静态服务层面的必要改动，其余服务端逻辑未动。

## 八、文件索引

- `cand/`：合并快照（晋升源，与晋升后 public 逐字节可比）；`cand.sha256`、`cand.patch`。
- `backup/`：app.d5f8f71f.pre-r42.js、index.ecaba693.pre-r42.html、server.4035fee9.pre-r42.mjs、deliverables-sha256.pre-r42.txt、SHA256SUMS.pre-r42.txt、r40-server-54420.pre-restart.log。
- `results/`：门禁 JSON、抓图报告与像素差、bench、live 校验。
- `logs/`：各门日志、合并过程、bench、抓图、实服冒烟日志。
- `scripts/`：merge_gate.sh、capture_merge*.mjs、cmp18.py、extra_captures.sh、bench_ab_r42.sh、summarize_bench_merge.mjs、r42units/*.mjs、live_check_merge.mjs、update-hashes-r42.mjs、check_sources_preserved.py。
- `shots/`：全部抓图（保留作证据）。`tmp/` 已清理（见 CLEANUP-LOG.md）。
