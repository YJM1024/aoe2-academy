# R44 HUD 线合并与晋升记录（r44-merge-hud）

日期：2026-12-28（13:44 开工，14:00 收工）。目录：`playback/game-ui/work/r44/merge-hud/`（下称 merge）。
来源候选：`work/r44/hud-evidence/cand/`（`public/app.js` 与 `data/ui-afri/` 20 张古典盾牌 PNG，依据 `work/r44/hud-evidence/REPORT.md` §2，条目 HUD-F-10-04）。
性质：内部实施文档，给 Lead 与后续轮次查证。未提交 git，未启动原版游戏或 Capture Age，未改 `server.mjs`，未重启实服 54420。

## 一、结论

HUD-F-10-04（古典五套文明盾牌的原版材质）候选已原样晋升到正式 `playback/game-ui/public/app.js` 与 `playback/game-ui/data/ui-afri/`，晋升前基线已备份，正式哈希清单已刷新并通过校验。独立复跑门禁全部通过：单元 72/72（盾牌规则）、既有单元无回归（计数 14/14、音频 37/37、年龄条 16/16）、候选快照冒烟 36/36、开关矩阵 18/18、18 帧抓图零错误且与晋升前逐字节相同、实服哈希核对一致、实服冒烟 36/36。无拦截性问题。

边界：本次只完成逻辑一致性层面的合并晋升；未做逐像素对照（第二步），未在页面里实际遇到古典文明开局截图（样本录像的 8 位玩家不含任何古典文明，所以画面与改动前逐字节相同是预期结果，见 §四）；`data/ui-afri/manifest.json` 的 20 条记名属于台账补全，不是运行时依赖。

## 二、晋升内容（相对晋升前 public）

| 文件 | 晋升前（sha256 前缀 / 字节） | 晋升后（sha256 / 字节） | 改动性质 |
|---|---|---|---|
| public/app.js | 494cd0d57120b459 / 418276 | **c377afeeb2c9ea0b3c71c3d094d17d7232c7d6aaf29a8d8f798cdded14fe9f99 / 419757** | 唯一有逻辑改动：+21 行 |
| data/ui-afri/*.png（20 张） | 不存在 | 逐字节等于原版安装目录提取件与 `cand/data/ui-afri/*.png` | 新增素材：CivGreek / CivMacedonian / CivPersian / CivPuru / CivThracian × ArchaicAge / CivicAge / ClassicalAge / PaphosImperialAge × Normal |
| data/ui-afri/manifest.json（台账，不被运行时读取） | 42561793… / 9487（35 条） | bf6e03e4adcd8af1259be5b3ab11a6e8e1333898b91ecac6a94226280da0a6fe / 15646（55 条） | 追加 20 条来源记录，已有 35 条逐字节不变 |
| evidence/deliverables-sha256.txt | fa1ec78d… / 425926（3296 行） | b180f5ba47d2f60a18db2f5222460d4b0fb8f0dcc42ad4ff63dcc1bdf14ac2cb / 428758（3316 行） | app.js 行刷新 + 追加 20 张 PNG 行 + manifest 行刷新 |
| evidence/SHA256SUMS | 29eb27d3… / 16276 | 7e1328cf221522b99d2a1d2848a2831270e283858c76ad8ec0848fb863588ca2 / 16276 | deliverables 行同步 |

未动（哈希与晋升前一致）：`public/index.html`（68584084…）、`public/app.css`（868f40f1…）、`public/colorcompose.js`（3f190494…）、`public/colorlight.js`（8a22c920…）、`public/ui-fonts.js`（10f6f4ed…）、`server.mjs`、其余 `data/ui-afri/` 素材。

逻辑改动只在 `public/app.js` 头部与三处调用（行号见 `cand.patch`，51 行 unified diff）：
- 新增 `R44_ANTIQUITY_SHIELD`（五个古典风格 → 四个时代材质名）、`R44_CLASSIC_SHIELD_OFF`（`?classicshield=0` 回退）、`function r44ShieldSrc(civ, ageIdx, skin)`：古典风格返回 `/ui-afri/<style>Shield<ArchaicAge|CivicAge|ClassicalAge|PaphosImperialAge>Normal.png`，其余原样返回旧规则；时代索引夹到 0..3。
- 三处调用：`updateRecordTableDom` 的记录行 shield（并把解析出的盾路径加入 DOM 刷新 key，行 2721）、`recordTableRows` 的 shield（行 2730，`R19.rt` 方形图标分支不变）、顶栏 `#age-shield`（行 3334）。
- 原版依据：`widgetui/materials.json` 的 `hud_style + ShieldMaterialName + Normal`；`resources/_common/dat/{eras,civilizations}.json` 的 `antiquity` 时代与 `hud_style`（详见 hud-evidence REPORT.md §2.1）。
- 20 张 PNG 与安装目录原件 SHA-256 逐一相同（`results/classic-shield-files.json` 记材质名→原版相对路径）。

## 三、备份（backup/）

- `app.494cd0d5.pre-r44.js`（418276 B，494cd0d5…）
- `ui-afri-manifest.pre-r44.json`（9487 B，42561793…）
- `deliverables-sha256.pre-r44.txt`（425926 B，fa1ec78d…）、`SHA256SUMS.pre-r44.txt`（16276 B，29eb27d3…）
- 晋升前 public 全量快照 `tmp/snap-public` 与 `tmp/snap-cand`（= 晋升前 public + 候选 app.js）已随 tmp 清理；可由 backup 三文件与现 public 重建。

## 四、门禁结果（冻结快照：tmp/snap-cand = 晋升前 public + 候选 app.js；tmp/snap-public = 晋升前 public；均于清理前使用）

| 门 | 结果 | 证据 |
|---|---|---|
| 语法检查 | `node --check public/app.js` 通过 | logs/node-check-public.log |
| 单元 盾牌规则 `unit_shields.mjs`（改读正式 public/app.js） | **72/72 PASS**（五古典风格 6 文明 × 4 时代、11 基础文明原样、越界夹取、`?classicshield=0` 回退） | results/r44-merge-unit-shields.json、logs/r44-merge-unit-shields.log |
| 单元 计数 `unit_counters.mjs` | 14/14 PASS | results/unit-counters.json、logs/unit-counters.log |
| 单元 音频 `unit_audio_r43.mjs` | 37/37 PASS | results/unit-audio-r43.json、logs/unit-audio-r43.log |
| 单元 年龄条 `r43units/unit_agebar_merged.mjs` | 16 cases，failed 0 | results/r43-merge-unit-agebar.json、logs/unit-agebar-merged.log |
| 旧 `unit.mjs` | 失败：`ReferenceError: ageNamesForCiv is not defined`；R42 起已被合并版取代（同 R43 说明），非本轮回归 | logs/unit-agebar.log |
| r39 冒烟（`--snap tmp/snap-cand --out r44-merge-hud-smoke`） | **36/36 PASS**，异常/控制台/日志/HTTP 错误全 0 | results/r44-merge-hud-smoke.json、logs/r44-merge-hud-smoke.log |
| 开关/回退矩阵（`probe_merge_flags.mjs --snap tmp/snap-cand`） | **18/18 PASS**，ok=true；默认 `#age-shield` = `/ui-afri/CivAfriShieldDarkAgeNormal.png` | results/r44-merge-hud-flags.json、logs/r44-merge-hud-flags.log |
| 18 帧抓图（`capture_merge.mjs --variants cand,base --out results/r44-merge-hud-capture.json`） | 36 条记录，ok=true；两臂 network 失败/异常/控制台错误全 0；cand 臂 app 哈希 c377afee、base 臂 494cd0d5 | results/r44-merge-hud-capture.json、shots/cand、shots/base |
| 18 帧逐字节对比（`pixdiff18.mjs`） | **18/18 帧 sha256 与字节数均相同**（样本玩家 4/7/13/21/24/25/29/51，无古典文明，画面不变是预期） | results/r44-merge-hud-pixdiff18.json、logs/r44-merge-hud-pixdiff18.log |
| 实服哈希核对（`live_check_r44.mjs`） | 34 个可服务文件 HTTP 200 且服务字节 == 磁盘哈希（app.js、manifest、20 张新盾、14 个前端文件），根 / 200 | results/r44-merge-live-after.json、logs/r44-merge-live.log |
| 实服冒烟（`R38_LIVE_ORIGIN=http://127.0.0.1:54420`，`--out r44-merge-hud-smoke-live`） | **36/36 PASS**，live=true、origin=54420、0 异常 0 控制台 0 HTTP | results/r44-merge-hud-smoke-live.json、logs/r44-merge-hud-live.log |
| 哈希清单校验（`scripts/verify-hashes.mjs`） | SHA256SUMS 159 条 bad 0 missing 0；deliverables checked 3475 bad 0 missing 0；coverage uncovered 0 | logs/verify-hashes-after.log |

浏览器门禁按串行单 Chrome 执行（`scripts/run_gates.sh` → `scripts/waitrun.sh`：空闲内存 ≥200 MB 且无其它 harness Chrome 才启动；每轮前先抢共享锁 `work/r44/.chrome-lock`，结束释放）。**MIN_FREE=200 是经 Lead 批准的本轮偏差**（原默认 1700/1200；主机空闲内存长期低于 1700 MB）；实际启动时空闲内存 587 / 3108 / 2892 / 1705 MB。三轮冒烟/矩阵/抓图 13:50:36–13:54:30 一次通过，实服冒烟 13:58:24–13:59:13 一次通过；无 MEM_GATE 重试。未用 caffeinate 保活。

## 五、实服 54420

- 进程 pid 51159 自 09:48 存活（`node --max-old-space-size=320 server.mjs --port 54420`，cwd=playback/game-ui），本轮未重启；晋升后读盘直接返回新文件。
- 核对：app.js 200 / 419757 / c377afee…，manifest 200 / 15646 / bf6e03e4…，20 张新盾全部 200 且哈希 == 磁盘。`server.mjs` 未改、无需新增路由。
- 实服冒烟 36/36 结果见 §四。

## 六、哈希清单与台账

- `scripts/update-afri-manifest-r44.mjs`（cwd=playback/game-ui）：向 `data/ui-afri/manifest.json` 追加 20 条 `{material, file, source: 'widgetui/' + 原版相对路径, bytes, sha256}`，保持 UTF-8 BOM、CRLF、1 空格缩进格式；先校验候选与目标逐字节相同，再校验已有 35 条重新解析后逐字段不变；幂等（重复运行输出「already complete」）。
- `scripts/update-hashes-r44.mjs`（cwd=playback/game-ui）：changed = [`public/app.js`, `data/ui-afri/manifest.json`]，追加 20 张 PNG 行（`playback/game-ui/data/ui-afri/` 前缀，C-locale 排序），然后同步 `SHA256SUMS` 的 deliverables 行。输出：changed lines 2，added 20，deliverables 3316 行 428758 B。
- 校验：见 §四末行。

## 七、未做与限制

- 只做逻辑一致性层面的合并晋升与门禁复跑；未做逐像素精确对比（第二步），未启动原版游戏；听感未经用户签章（本项不涉声音）。
- 古典盾牌在页面上的实际显示未能在样本录像中目检（无古典文明）；其规则正确性由 72 条单元测试与候选线的静态依据承担。若需要在页面里实际看到古典盾，需要一条含古典文明的录像，属后续第二步对照。
- `data/ui-afri/manifest.json` 原有 27 个文件（stats/、uniticons/ 等）本就不在台账内，是 R44 之前既有状况，本轮未扩大范围。
- 未改 `server.mjs`，未重启 54420；未 git 提交。

## 八、文件索引

- `cand/`：候选 app.js 与 20 张盾牌 PNG 证据副本（与正式文件逐字节相同）；`cand.patch`（51 行 unified diff）。
- `backup/`：见 §三。
- `scripts/`：`run_gates.sh`、`waitrun.sh`、`r30_lib.mjs`、`transport.mjs`、`r39_smoke.mjs`、`probe_merge_flags.mjs`、`capture_merge.mjs`、`specs18.json`、`pixdiff18.mjs`、`live_check_r44.mjs`、`update-afri-manifest-r44.mjs`、`update-hashes-r44.mjs`、`unit_shields.mjs`（改读正式 public/app.js）、`unit_shields_hud-evidence.orig.mjs`（候选线原件）、`unit_counters.mjs`、`unit_audio_r43.mjs`、`unit.mjs`（旧，仅留档）、`r43units/unit_agebar_merged.mjs`；结果存 `results/r44-merge-hud-*.json` 等。
- `results/`、`logs/`、`shots/`（18 帧 cand/base 36 张 + 冒烟末帧 + 开关矩阵 14 张）：见上。
- `tmp/` 已清理，见 CLEANUP-LOG.md。
