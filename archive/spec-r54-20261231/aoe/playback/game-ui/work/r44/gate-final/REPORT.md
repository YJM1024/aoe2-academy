# R44 终版默认门禁复跑报告（r44-gate-final）

日期：2026-12-28 14:06–15:00（Asia/Shanghai）。工作目录：`playback/game-ui/work/r44/gate-final/`。

测试对象：`playback/game-ui/public/` R44 晋升后的终版默认。app.js `c377afeeb2c9ea0b3c71c3d094d17d7232c7d6aaf29a8d8f798cdded14fe9f99`（419757 B）、index.html `68584084ddc37b84…`（21839 B）、app.css `868f40f1c0d7f4b9…`（29308 B）、colorlight.js `8a22c920201ddb16…`（32653 B）。本轮没有改动 public、未碰 .git，未启动原版游戏。

## 1. 结论

在终版默认字节上，C2 门槛所需的门禁与静态检查全部独立重跑：**新失败 0 项**。真实鼠标键盘冒烟、交互探针、音频浏览器冒烟、开关矩阵、界面人脸、地形图层、全部单元测试、18 帧抓图、规则机检、专项检查、静态检查、来源核对、表完整性、哈希完整性校验、实服 live 复核均无产品失败、无异常、无控制台错误。**建议 C2 按门槛判 PASS**，附一条已知的门禁脚本陈账：三条旧断言仍按 R39 之前的默认写死，把已晋升的默认行为判为 FAIL，不是产品回归（见 §4）。

汇总见 `results/gate-summary.json`（`scripts/make_gate_summary_r44.mjs`；21 项门禁，19 项 `ok=true`，通过 513 / 失败 3 / N/A 1）。三项失败全部为陈旧断言。

**r2 收口（2026-12-28 15:26–15:29，详见 §7）**：三条陈旧断言已按已晋升默认更新并重跑，`gate-summary.json` 现为 21 项门禁全部 `ok=true`，通过 516 / 失败 0 / N/A 1；r1 结果文件原样保留。

## 2. 快照与来源

- `tmp/snap-cand`：`public/` 全量副本（`cp -cR`），app.js/index.html/app.css/colorlight.js 与 public 逐字节一致（`results/snapshot-provenance.json`，23/23 MATCH）。
- `tmp/snap-base-r43audio`：R43 之前默认（app.js `494cd0d5…`），用于抓图两臂对照与单元基线。
- `cand/app.js`：当前默认 app.js 的证据副本，供单测读取（`cand/app.js` = public app.js，MATCH）。
- 动态 diff：`results/patch-r44-gate-final.json` — 相对晋升前默认只有 `app.js` 一个文件变化，+18/−3 行、4 个 hunk，新增 `const R44_ANTIQUITY_SHIELD`、`const R44_CLASSIC_SHIELD_OFF`、`function r44ShieldSrc`；`node --check` 通过，无 `debugger`，无新增外部网络字面量，无删除基线文件。
- 表完整性（`logs/unit-table.log`）：134 条地形表条目一致、四条回放 id 未变、18 个遮罩零缺失；图层贴图等信息行两行不计入通过数。

## 3. 门禁结果

时间均为 2026-12-28，本地 CST（结果 JSON 内为 UTC）。

| # | 门禁 | 要求 | 结果 | 时间 | 结果 JSON | 日志 |
|---|---|---|---|---|---|---|
| 1 | r39 冒烟（真鼠标/真键盘） | 36 项 | **36/36 PASS** | 14:30–14:31 | `results/r44-gate-final-smoke.json` | `logs/r44-gate-final-smoke.log` |
| 2 | r40 交互探针 | 13 项 | **13/13 PASS** | 14:31:10–14:31:24 | `results/r44-gate-final-ctl.json` | `logs/r44-gate-final-ctl.log` |
| 3 | 音频浏览器冒烟 | 27 项 | **27/27 PASS** | 14:37:51–14:38:14 | `results/r44-gate-final-av.json` | `logs/r44-gate-final-av.log` |
| 4 | 开关/回退矩阵 | 18 项 | **18/18 PASS** | 14:31:47–14:33:17 | `results/r44-gate-final-flags.json`（同 `merge-flags.json`） | `logs/r44-gate-final-flags.log` |
| 5 | 界面人脸/原文字符串 | 9 项 | **9/9 PASS** | 14:33:17–14:33:32 | `results/r44-gate-final-hudfaces.json` | `logs/r44-gate-final-hudfaces.log` |
| 6 | `?terlayer` 开关探针 | 4 项 | **4/4 PASS** | 14:33:32–14:33:48 | `results/r44-gate-final-terlayer.json` | `logs/r44-gate-final-terlayer.log` |
| 7 | 18 帧抓图 | 18 帧、零错误 | **18/18 通过**，`ok=true`，failuresSoFar 全 0 | 14:33:48–14:35:23 | `results/r44-gate-final-capture.json` | `logs/r44-gate-final-capture.log` |
| 8 | 实服 54420 冒烟 | 36 项 | **36/36 PASS**（live:true） | 14:35:23–14:36:12 | `results/r44-gate-final-smoke-live.json` | `logs/r44-gate-final-live.log` |
| 9 | 音频单元测试 | 37 | **37/37 PASS** | 14:22:02 | `results/unit-audio-r43.json` | `logs/unit-audio-r43.log` |
| 10 | 时代条单元测试 | 16 | **16/16 PASS** | 14:22 | `results/r43-merge-unit-agebar.json` | `logs/unit-agebar.log` |
| 11 | 资源条计数单元 | 14 | **14/14 PASS** | 14:22:02 | `results/unit-counters.json` | `logs/unit-counters.log` |
| 12 | Exp1 音频曲线单元 | 72 | **72/72 PASS** | 14:22:43 | `results/unit-exp1-r43.json` | `logs/unit-exp1-r43.log` |
| 13 | 时代盾牌分类单元 | 72 | **72/72 PASS** | 14:22 | `results/r44-merge-unit-shields.json` | `logs/unit-shields.log` |
| 14 | 时代条 HUD-F-10-03 单元 | 35 | **35/35 PASS** | 14:22 | `results/r44-unit-ageera.json` | `logs/unit-ageera.log` |
| 15 | 规则机检（r30_rules） | 35 | **32 PASS / 2 FAIL / 1 N/A**（2 FAIL 陈旧，见 §4） | 14:36:49–14:37:09 | `results/r44-gate-final-rules.json` | `logs/r44-gate-final-rules.log` |
| 16 | 专项检查（r31_checks） | 33 | **32 PASS / 1 FAIL**（1 FAIL 陈旧，见 §4） | 14:37:09–14:37:51 | `results/r44-gate-final-checks31.json` | `logs/r44-gate-final-checks31.log` |
| 17 | 静态检查（check_patch） | 14 | **14/14 PASS** | 14:22:47 | `results/patch-r44-gate-final.json` | `logs/patch-check.log` |
| 18 | 来源核对（provenance） | 23 | **23/23 MATCH** | 14:23:29 | `results/snapshot-provenance.json` | `logs/provenance.log` |
| 19 | 表完整性（unit_table） | 3 PASS | **3/3 PASS** | 14:22 | `logs/unit-table.log` | 同左 |
| 20 | 哈希完整性校验 | 0 坏 0 缺 | **OK**：evidence 159 条 0 坏 0 缺；deliverables 3475 条 0 坏 0 缺；覆盖文件 117253，未覆盖（非 work）0 | 14:36:12–14:36:14 | `logs/r44-gate-final-verify-hashes.txt` | 同左 |
| 21 | 晋升后实服 live 复核 | 54420 存活且一致 | **OK**：`public/app.js` 等 34 个文件 served==disk，root 200，21839 B | 13:51 复核 / 14:51 归档 | `results/r44-gate-final-live-after.json` | `logs/r44-gate-final-live.log` |

补充：抓图两臂各 18 条（cand 669 请求/669 响应；base 659/659），HTTP 错误 0、非取消网络失败 0、异常 0、控制台错误 0、日志错误 0。cand 18 帧与 base 18 帧逐张 sha256 相同（18/18）；这是预期结果——样本录像的八位玩家都不属于古典文明，盾牌不出现。

哈希收尾复核（14:55–14:57）：直接 `curl` 54420 取回 `/app.js`（c377afeeb2c9）、`/index.html`（68584084）、`/app.css`（868f40f1）、`/colorlight.js`（8a22c920），与 public 磁盘一致；public 四文件哈希与开工时相同，mtime 仍是晋升时刻（app.js 13:47:18）。

## 4. 三条陈旧断言（r1 记录；r2 已更新并重跑，见 §7）

三条断言都按 R39 之前（甚至 R37/R38 之前）的默认编写，已被后续晋升的正式默认取代。技术上属旧门禁脚本未随默认更新，产品行为符合当时已确认的规则。

1. **规则机检 1**：`default: terrain UV experiment off (TERRAIN_UV_MODE default not world)`，detail `legacy default form absent`。脚本 `r30_rules.mjs:137` 用正则断言源码里不得出现 `get('terrain') !== 'legacy'`；但 R41 color-terrain 已把原生世界 UV 公式（TER-15，有 CPU 顶点函数依据）晋升为默认，`public/app.js:44` 为 `TERRAIN_UV_MODE = new URLSearchParams(location.search).get('terrain') !== 'legacy'`，回退开关 `?terrain=legacy` 保留。断言过时。
2. **规则机检 2**：`default: player/shadow approximate layers OFF`，detail `{"player":true,"shadow":true,"damage":false,"requested":null,"atlasAvailable":true,"paletteError":null}`。R37/R40 精灵精确路径默认化（R40-A）：`?r38=1` 升为默认，`?r38=0` 回退旧近似路径。脚本 `r30_rules.mjs:145` 仍要求近似层关闭（`ap.layers.player===false && shadow===false`），与当前默认相反。断言过时。
3. **专项检查 1**：`S1 default: mainmenu opt-in disabled and closed (query-less boot unchanged)`，detail `{"enabled":true,"open":false}`。R39 menus-default 依据 MEN-06 把主菜单改为默认可用：`public/app.js:4839` `MM_ENABLED = …get('mainmenu') !== '0'`，入口就绪、面板启动时不展开；`?mainmenu=0` 可整体关闭。脚本 `r31_checks.mjs:54` 仍要求 `enabled===false`。断言过时。

未改这三条脚本（本任务不擅自改产品、不改门禁标准；且它们是旧标准的历史文本），只如实记录。建议下一步由门禁脚本所有者把三条断言按当前默认更新（或标记为历史断言并移出默认门禁），否则每轮重跑都会重复报这三条。

**N/A 1 条**：规则 `CAM-15 numerical height probe` — `worldToScreen is module-scoped (not a global after bundling/module evaluation)`，已改以源码文本检查，不计通过数。

**首次运行的环境失败（不是产品）**：第一次整链（14:26–14:36）在 rules / checks31 上被内存门槛 `MEM_GATE` 拒启多次（rc=2）后以 rc=97 结束、av 因复制了旧脚本报 3 项失败。处理：av 脚本换回 r43 merge 版（`scripts/r40_av_smoke.mjs`，旧版存档为 `r40_av_smoke.pre-r43-copy.mjs`），第二次整链（14:36:49–14:38:14）重跑 rules/checks31/av 全部正常启动并给出上表结果。完整过程见 `logs/r44-gate-final-chain.log`。

## 5. 方法与本轮取舍

- 门禁脚本全部沿用前轮原版（sha256 与 r42/gate、r43/merge-audio、r44/merge-hud 的来源逐一核对过；等值文件不复制说明见 `logs/`），没有自创项目或降低标准。
- Chrome 互斥：按约定 `mkdir work/r44/.chrome-lock`；`scripts/waitrun.sh` 等空闲内存 ≥ 200 MB 且无其他 harness 浏览器进程再起；收尾确认无残留本线 Chrome/探针进程、无锁目录。
- 内存门槛用 200（Lead 已批准偏离 1700），各结果 JSON 的 `minFree` 为 200；未用 `caffeinate`。
- 未跑项（如实记录，不冒充通过）：C3 统一交互探针 107 项 / ORDER 11 项、SSIM 与参考界面逐项对照、画面像素评分、音频听感、全量遍历、真机签章。这些不属于本轮 C2 门禁集。

## 6. 交付物

- 文档：`REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`。
- 证据：`results/`（21 个结果 JSON + `gate-summary.json`）、`logs/`（各门禁日志与哈希校验）、`shots/`（18 帧 cand + base 对照、开关图、探针图）、`cand/app.js`。
- 脚本：`scripts/`（原版门禁脚本 + `run_gates.sh`、`waitrun.sh`、`make_gate_summary_r44.mjs` 等）。
- 临时：`tmp/` 已清空（清理 1.3 GB，见 `CLEANUP-LOG.md`）。

## 7. r2 收口：三条陈旧断言更新与重跑（2026-12-28 15:26–15:29）

- 范围：只改 `scripts/r30_rules.mjs` 的 2 条默认断言与 `scripts/r31_checks.mjs` 的 1 条默认断言，以及汇总脚本 `scripts/make_gate_summary_r44.mjs` 的行与判定文本；其余断言一字未动。旧版脚本存档 `scripts/r30_rules.pre-r2.mjs`、`scripts/r31_checks.pre-r2.mjs`、`scripts/make_gate_summary_r44.pre-r2.mjs`。
- 每条改动带 `R44-r2 (2026-12-28)` 注释与依据编号：地形（R41 TER-15，默认世界 UV，保留 `?terrain=legacy` 回退）、精确精灵图层（R40-A，默认精确路径，保留 `?r38=0` 回退）、主菜单（R39 MEN-06，默认可用，保留 `?mainmenu=0` 关闭）。断言改为「源码默认形态 + 运行时开关值 + 本次默认启动的实际网络请求」三重核对，不再只查旧正则。
- 快照：`tmp/snap-cand` 由 `public/` 重新 `cp -cR`，app.js `c377afee…` 一致；跑完已删除。
- 结果：
  - `results/r44-gate-final-rules-r2.json`：35 项，34 PASS / 0 FAIL / 1 N/A（CAM-15，同 r1），异常 0、控制台错误 0、日志错误 0、HTTP 错误 0；默认加载 683 条响应。实测：世界 UV 源码开启、8 条世界纹理请求、0 条旧纹理；`r38Exact=true`、43 条精确 atlas-shadow 请求、0 条近似图层请求。
  - `results/r44-gate-final-checks31-r2.json`：33 项，33 PASS / 0 FAIL，主菜单 `enabled=true / open=false` 且源码含 `?mainmenu=0` 关闭开关。
  - `results/gate-summary.json`：21 项门禁全部 `ok=true`，合计 517 项检查 / 516 通过 / 0 失败 / 1 N/A；`verdict.c2Recommendation` 更新为「PASS (r2 closure: 3 stale assertions updated and rerun, 0 failures)」，并写入 `verdict.r2Closure`。规则与专项两行现在统计 r2 结果文件，r1 结果保留在 `r1File` 字段。
- 环境：全程持 `work/r44/.chrome-lock`（15:26:46 取得，15:28:12 释放），等待空闲内存 ≥200 MB 后运行，两次均一次通过，无残留进程。
- 清理：`tmp/snap-cand`（重新生成副本）与 `tmp/chrome-r30`（本次运行 Chrome 配置缓存，49 MB）跑完即删，`tmp/` 已移除；记录见 `CLEANUP-LOG.md`。
- 未改：`public/` 与 `cand/` 未改（public 四文件哈希同开工）；r1 结果 JSON 未改；未提交 .git；未启动原版游戏。
