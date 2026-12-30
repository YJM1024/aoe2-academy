# R40 门禁报告：R39 晋升后新默认的回归与性能对照（r40-gate）

日期：2026-12-28。工作目录：`playback/game-ui/work/r40/gate/`。

测试对象：`playback/game-ui/public/`，R39 晋升后的正式默认。app.js `0e12652b268ea8ce44a2ba26b0cf6d69e72ad522a0ca2096f712fbc667fc6125`（394628 B）、app.css `097e7f91480112ed1890b1776ba0c79cdd59b0f279ef74ca89bfabe77094706d`（28945 B）、index.html `cda778cb370bbee3b12d19a4c1db799e3199a6ed071674db14d3cae27c57ff1c`（19650 B）。该 app.js 与 `work/r39/hpcolor/cand/app.js` 字节一致，与 R39 merge 候选 `6666a116…` 的差别即 R39-OV-04 血条颜色候选（默认画带颜色的血条）。

## 1. 结论

**通过。** 新默认 0e12652b 上，冒烟、时代升级区探针、单元测试、开关矩阵、18 帧抓图、完整性校验全部通过，无失败项；对照 R39 晋升前基线（`b666a33d…`，R38 晋升后版本）做交错多轮 60 秒性能对照，**没有发现 R39 晋升带来的性能回退**：低负载时段稳态帧率两臂均为 59.98–60.00 帧/秒，单次绘制耗时新默认 8.445 毫秒对基线 8.660 毫秒（配对平均新默认低 0.215 毫秒），稳态帧间隔 99 分位均为 16.8 毫秒；重负载时段（主机负载 4–6）两臂同步降至约 55.4 帧/秒，差值 0.1 帧/秒，在噪声内。

相对 R39 merge 时的抓图，新默认只在血条区域产生差异，18 帧合计 11,919 个像素、单帧最多 2,800 个（0.135%），全部落在实体血条位置，属 R39-OV-04 血条颜色候选进入默认的预期变化，不是回归。唯一与先前清单相关的注意点：`?agefit=1` 已不是有效回退开关（与默认行为相同），这与 R39 晋升记录的记载一致；`?clockfit=1` 只在画布时钟速度后缀可能有像素差（532 px），DOM 时钟文本不变。

## 2. 回归门禁（新默认 0e12652b）

快照：`tmp/snap-default` = `public/` 的全量副本（`diff -rq` 无差异），菜单/游戏全量资源 20 个文件。逐项脚本与结果均在 `scripts/`、`results/`、`logs/`。

| 门禁 | 结果 | 证据 |
|---|---|---|
| 冒烟（真鼠标/真键盘 36 项） | **36/36 PASS**，0 FAIL、0 N/A；0 控制台错误、0 异常、0 日志错误、0 HTTP 错误、0 网络失败 | `results/r40-smoke-default.json`、`logs/r40-smoke-default.log` |
| 时代升级区探针（16 帧状态 + 3 项 DOM/素材） | **19/19 PASS**；覆盖黑暗时代→封建→城堡→帝王全时刻、升级开始/结束边界、填充宽度百分比、盾牌随时代切换 | `results/r40-agebar-default.json`、`logs/agebar.log`、`shots/r40-agebar-default-f*.png` |
| 时代条单元测试 | **16/16 PASS** | `results/unit-report-default.json`、`logs/unit.log` |
| 开关/回退矩阵（13 个页面变体） | **17/17 PASS**，全部页面 0 控制台错误/异常/HTTP 错误/网络失败 | `results/r40-flags.json`、`logs/r40-flags.log` |
| 18 帧抓图（`specs18.json`） | **18/18 通过**，`ok=true`，0 异常；713 个请求/713 个响应，HTTP 错误 0、失败 0；服务端返回的 app 与磁盘一致 | `results/capture-r40-default.json`、`shots/default/default-hd-*.png`、`logs/r40-capture.log` |
| 完整性校验（`evidence/verify-hashes.mjs`） | 证据清单 159 条：坏 0、缺 0；交付清单 3452 条：坏 0、缺 0；全覆盖检查 141,484 个文件、未覆盖 0 | `logs/verify-hashes-after.txt` |
| 实际情况对照 54420 服务 | `GET /app.js` 返回 0e12652b…（与磁盘一致），`/` 返回 200 | — |

冒烟覆盖要点：资源 200、字体 6/6 页；速度槽仅正常速带 1×（默认 1×），真鼠标点击慢/正常/快/更快时默认保持 1×且仍播放；方向键逐帧 10→11→10；空格播放/暂停；End 停 9486 末帧；末帧出现终局提示、Esc 关闭、Home 回 0；真点击播放启 1×；播放中真点击快速槽速度仍 1×；`?speedfit=1` 五档 0.5/1/2/8 正常且 0.5× 播放速率约 0.5；主菜单默认开启、F10 开/关、`?mainmenu=0` 关且 F10/Esc/调试 API 都打不开；`?debug=1` 原型 4× 按钮默认被忽略、`speedfit=1` 时可用。

## 3. 开关/回退核对（17 项全 PASS，默认页为 f1463 暂停态）

| 变体 | 核对结果 |
|---|---|
| 默认 | `r38Exact=false`（旧近似精灵层在）、`scorelist=true`、采集卡面板可见、通知音效在；HP 条 2 条（另 2 条屏外跳过），颜色 `#4a79d0`（表 A 玩家 1 槽），`inferred=false`、alpha 128 |
| `?hpcolor=fit` | 走旧拟合路径，照常出 2 条，颜色 `#4a79d0`，非推断 |
| `?hpclassic=1` | 经典配色：填充 `#00ff00`、底槽 `#ff0000`，与默认不同；出 2 条 |
| `?camlegacy=1` | `camSmooth=false`、`camEntityZ` 仍 true；默认 `camSmooth=true`；默认跟随录像、非手动、有轨道 |
| `?camlin=1` | `camSmooth=false`、`camEntityZ=true`，页面无错误 |
| `?mainmenu=0` | 菜单 enabled=false、保持关闭；默认 enabled=true |
| `?hudfix=all` | 顶/底装饰条被强制打开（默认关） |
| `?rtfit=1` | 旧拟合记录表行顶 58.2px（默认 58px） |
| `?clockfit=1` | 页面正常起、到帧，DOM `#clock-main` 文本不变（`00:01:13`） |
| `?agefit=1` | 状态与默认完全相同（data-driven 进度 p=0.9322、封建时代）——该旧开关已失效，与 R39 晋升记录一致 |
| `?speedfit=1` | `setSpeed(2)` → 2 生效；默认仍拒绝非 1×，保持 1 |
| `?r38=1` | `r38Exact=true`，player/shadow 层开，页面无错误 |
| `?r38=0` | `r38Exact=false`，与默认一致 |
| `?r38=1&r39cache=0` | 精确路径关缓存仍可到帧，层开，无错误 |

像素差（相对默认页，`results/diff-r40-flags.json`）：`?r38=1` 与 `?r38=1&r39cache=0` 均 238,003 px（11.478%，范围自 y=57 至底部，即精确精灵层全屏差异）；`?hudfix=all` 40,954 px（1.975%）；`?rtfit=1` 10,474 px（0.505%）；`?clockfit=1` 532 px（0.026%，画布时钟区）；`?hpcolor=fit` 462 px；`?hpclassic=1` 174 px；`?camlegacy=1`、`?camlin=1`、`?agefit=1`、`?speedfit=1`、`?mainmenu=0` 均 0 px。与 R39 合并时的同类测量逐项一致。

## 4. 18 帧抓图与 R39 merge 候选的像素差

对比对象：`work/r39/merge/shots/cand/cand-hd-NN.png`（R39 merge 候选 6666a116 的快照 18 帧）对 `shots/default/default-hd-NN.png`（新默认 0e12652b）。逐帧结果在 `results/diff-r40-vs-r39-cand.json`，颜色带分析在 `results/diff-r40-vs-r39-analysis.json`。

差异帧（9 帧）：hd-01 462 px、hd-02 862、hd-03 1039、hd-04 1244、hd-05 1151、hd-06 833、hd-07 1632、hd-08 1705、hd-14 191、hd-18 2800。零差异帧（8 帧）：hd-09 至 hd-13、hd-15 至 hd-17。合计 11,919 px，单帧最大 2,800 px（hd-18，0.135%），无整屏漂移。

归因：全部差异为横向 1–3 像素高的窄条，位于实体上方或血条位置（如 hd-01 在 y=305–311 与 354–360、x≈360–456；hd-02 三条 y=251–265、318–324、572–578；hd-18 多名士兵头顶），颜色由郊野底色变为蓝灰（约 64,82,117）即默认血条半透明填充。R39 merge 候选默认不画血条，新默认接入了 R39-OV-04 血条颜色候选（`0e12652b` 即该候选）。因此这是配置内的已知变化，不是回退；血条混合状态仍属 R39-OV-04 记录中的未证边界，留给逻辑验收台账，不在本门禁范围。

## 5. 性能背靠背对照（60 秒稳态，交错顺序）

臂定义：**new** = 新默认 0e12652b 快照（`tmp/snap-default`）；**base** = 晋升前基线 `b666a33d…` 快照，即 R38 晋升后公开版本（`work/r39/merge/snapshots/r38-baseline` 内容一致，`tmp/snap-r38`）。两臂 app.css/index.html 也与各自时代对应。方法沿用 `work/r39/merge/scripts/bench.mjs`（`--mode headless --play-ms 60000 --sample-ms 0`，同一帧 1200 起播，1920×1080、DPR 1、坐标全部同参数），一次只运行一个 Chrome，每轮交替顺序（第 1、3 轮先 new 后 base，第 2、4 轮相反），轮间隙 6 秒。运行脚本 `scripts/bench_ab.sh`，汇总脚本 `scripts/summarize_bench.mjs`。

### 5.1 低负载复测（有效轮次，`results/r40-gate-*.json`）

第一轮 4 个交错轮次在 03:14–03:31 运行于主机负载 4–6（同时有另一子代理的基准在跑），页面时钟只记录了 34.6–46.3 秒（预定 60 秒），判定为受干扰样本，整体移入 `results/rounds-load-high-bak/`。随后于 03:51–03:58 主机负载回落到 2.7–4.4 时重跑 2 个完整交错轮次（每条页面窗口 60.005 秒，满窗），作为判定依据：

| 轮次/臂 | 稳态帧率 (fps) | 帧间隔 p50 / p90 / p99 / 最大 (ms) | 超过 100 ms 的间隔数 | 单次绘制 (ms) | 其中小地图 (ms) | 主机负载 起→止 |
|---|---|---|---|---|---|---|
| r1 new | 60.00 | 16.7 / 16.7 / 16.8 / 16.8 | 0 | 8.636 | 1.858 | 2.74→4.76 |
| r1 base | 59.98 | 16.7 / 16.7 / 16.8 / 33.3 | 0 | 8.753 | 1.875 | 4.38→4.04 |
| r2 new | 59.98 | 16.7 / 16.7 / 16.8 / 33.4 | 0 | 8.254 | 1.855 | 4.25→4.88 |
| r2 base | 60.00 | 16.7 / 16.7 / 16.8 / 16.8 | 0 | 8.567 | 1.852 | 4.11→4.47 |

汇总：new 帧率均值 59.99（59.98–60.00）、绘制均值 8.445（8.254–8.636）、小地图均值 1.857；base 帧率均值 59.99（59.98–60.00）、绘制均值 8.660（8.567–8.753）、小地图均值 1.864。配对差（new−base）：帧率 0.00（+0.02、−0.02）；绘制 −0.117、−0.313 ms，平均 new 快 0.215 ms。全部轮次 0 个控制台错误、无崩溃、无异常退出。

### 5.2 重负载第一组（参考，`results/rounds-load-high-bak/`）

4 个交错轮次，负载 4.2–6.6 起（第 4 轮 new 结束前升至 11.6），两臂同受干扰：new 帧率 55.76 / 53.18 / 56.18 / 56.66，均值 55.445；base 54.70 / 53.25 / 57.28 / 56.98，均值 55.553；配对差均值 −0.108 fps（范围 −1.10…+1.06）。单次绘制 mean new 9.721 ms、base 9.832 ms（配对 −0.110 ms）。全部轮次 p99 结算 33.4 ms、稳态下都有 2–3 个 300 ms 以上的卡顿（页面时钟暂停型），两臂一致。该组因页面窗口不完整（34.6–46.3 秒）不单独下结论，仅佐证：重负载下两臂同步下降，无单侧劣化。

### 5.3 结论

新默认与 R38 晋升后基线相比，无性能回退，绘制耗时在低负载下反而略低（差约 0.2 ms，小于轮间波动），帧率在干净环境下两臂都顶到 60 帧上限（59.98–60.00），没有超过 33.4 ms 的帧间隔；不构成性能门槛的失败项。

## 6. 完整性清单

- `evidence/SHA256SUMS` 159 条全部匹配（该清单只列 evidence 目录内交付物，不含 public）；`evidence/deliverables-sha256.txt` 第 2820 行已写 `0e12652b…  394628  playback/game-ui/public/app.js`，本次晋升无新增/缺失条目，**无需改任何清单**。
- `verify-hashes.mjs` 首次运行（03:0x，`logs/verify-hashes-before.txt`）与末次（`logs/verify-hashes-after.txt`）均为 OK；两者仅有覆盖统计数字变化（文件总数 138k→141k，因会话期间其他方向新增了 work 文件），未覆盖始终为 0。
- `public/` 未被本次门禁修改：三文件哈希在收尾时复核与开头一致；54420 现服返回 0e12652b… 与磁盘一致。

## 7. 临时文件清理与边界

收尾时 `lsof +D tmp` 无占用、无残留 Chrome/bench 进程。已删除本目录 `tmp/` 全部临时内容（约 2.0 GB）：`tmp/bench/` 1.3 GB（9 个 bench profile 的 Chrome 用户数据/磁盘缓存 + 若干运行产物）、`tmp/chrome/` 45 MB、`tmp/chrome-r30/` 144 MB（捕获/探测/冒烟用的 Chrome profile）、`tmp/snap-default/` 277 MB、`tmp/snap-r38/` 277 MB、`tmp/snap-baseline-r38/` 412 KB、`tmp/snap-cand` 符号链接、`tmp/app.js|app.css|index.html` 旧版副本、`tmp/crop-hd-*.png` 与 `tmp/zoom-*.png` 裁图。`tmp/` 现为空目录。保留 `cand/app.js`（当前默认 app.js 的 394 KB 证据副本，供 agebar 单元测试读取）、`scripts/`、`results/`、`logs/`、`shots/`（18 帧、13 张开关图、4 张时代条图、1 张冒烟图）与 `REPORT.md`。清理记录追加于 `playback/game-ui/work/CLEANUP-LOG.md`。任务说明中写的 `work/r40/CLEANUP-LOG.md` 不存在，按仓库既有惯例写入 `work/CLEANUP-LOG.md`。

约束遵守：未修改 `public/`；未 git 提交/推送；未启动原版游戏或 Capture Age；未删除任何非临时文件。

## 8. 未能覆盖/已记录事项

- 性能数字依赖当时主机负载；两臂交错只能抵消同窗漂移，不能消除负载波动，结论只对「无回退」成立，不作绝对性能承诺。重负载组的页面窗口不完整，其帧率只作相对佐证。
- `?agefit=1` 是失效开关（行为与默认相同），不属新回归，来源见 R39 晋升记录 §2。
- R39-OV-04 血条颜色混合状态未从静态证据完全确定；本次只是确认该候选已进入默认并量化了它带来的像素差，未就此做逻辑判定；建议在 R40 逻辑验收台账中说明。

## 9. 复现

快照准备（复跑前）：`cp -R ../../../public tmp/snap-default`、从 `work/r39/merge/snapshots/r38-baseline` 复制到 `tmp/snap-r38`、`ln -s snap-default tmp/snap-cand`；node 在 `/Users/yangjunmin/.local/opt/node-v26.13.1-darwin-arm64/bin/node`。

命令（在 `work/r40/gate/` 下）：冒烟 `node scripts/r39_smoke.mjs --snap tmp/snap-default --out r40-smoke-default`；时代条探针 `node scripts/assert_agebar.mjs --variant cand --out r40-agebar-default`；单元测试 `node scripts/unit.mjs`（读 `cand/app.js`，输出 `results/unit-report*.json`）；开关矩阵 `node scripts/probe_r40_flags.mjs --snap tmp/snap-default`；抓图 `node scripts/capture_r40.mjs --variants default --out results/capture-r40-default.json`；性能对照 `PLAY_MS=60000 ROUNDS=2 bash scripts/bench_ab.sh > logs/bench-ab-clean.log 2>&1`（`NEW_SNAP`/`BASE_SNAP` 可用环境变量覆盖，默认 `tmp/snap-default`、`tmp/snap-r38`）。汇总 `node scripts/summarize_bench.mjs`（生成 `results/bench-ab-summary.json`）；像素比较用 `/Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/bin/python`，脚本 `scripts/diff_r40.py`（18 帧）与 `scripts/diff_flags.py`（开关图，读 `shots/flags-r40/`）；完整性 `node ../../../evidence/verify-hashes.mjs`。

原始日志：`logs/r40-smoke-default.log`、`logs/agebar.log`、`logs/unit.log`、`logs/r40-flags.log`、`logs/r40-capture.log`、`logs/bench-ab.log`（重负载 4 轮）、`logs/bench-ab-clean.log`（低负载 2 轮）、`logs/r40-gate-*.log`、`logs/verify-hashes-after.txt`、`logs/summarize-clean.txt`。基准方法说明：`perf.raf.observedFpsSteady` 为起播后跳过前 5 秒的稳态帧率（(n−1)/末首帧时间差），`render.trueDrawMsPerDraw` 为真绘制耗时均值，`pageWindowMs` 为页面单调时钟的窗口长度；数据字段见 `work/r39/merge/scripts/bench.mjs`。
