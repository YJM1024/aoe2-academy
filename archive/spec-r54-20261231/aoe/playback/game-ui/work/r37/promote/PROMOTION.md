# R37-PROMOTE：R37-MERGE2 候选晋升正式默认

日期：2026-12-27 14:46（Asia/Shanghai）
目录：`playback/game-ui/work/r37/promote`
来源：`playback/game-ui/work/r37/merge2/snap`（444 文件，R37-MERGE2 报告结论 promote）
依据：`work/r37/merge2/REPORT.md`、`SUMMARY.json`、`results/*.json`
执行者：子智能体 r37-promote（Lead 指令）

## 1. 结论

晋升完成。`playback/game-ui/public` 已由 R37-MERGE2 快照的 4 个修改文件 + 1 个新增文件更新，
其余 440 个文件未动，无删除；`public` 现共 444 文件，与 `merge2/snap` 逐字节一致（`diff -rq` 无输出）。
两个哈希清单同步更新并通过 `scripts/verify-hashes.mjs`：3440 项检查，0 bad / 0 missing，覆盖率无缺口。
54420 端口上的本地回放服务器（PID 58246，未重启、未杀）读到新文件，5 个文件 HTTP 200 且响应体 sha256 与磁盘一致。

## 2. 晋升前确认（REPORT 声称的核对）

- 快照文件数 444；`public` 晋升前 443 文件。
- 相对 public：4 修改 + 1 新增（hotkeys-data.js），0 删除，其余 440 个逐字节一致（晋升前 `diff -rq merge2/snap public` 仅报这 5 处）。
- 5 个文件哈希与 `REPORT.md` 表格及 `results/merged2-changed-files.sha256` 一致（`shasum -a 256` 复核）。
- 验证 JSON 复核：`r37-merge2-smoke.json` 26 项 25 PASS / 0 FAIL / 1 N/A，`ok=true`；
  `r37-merge2-menus.json` 12/12 PASS；`r37-merge2-flags.json` 7/7 PASS；
  `r37-merge2-menus-default.json` 4/4 PASS；四份均 consoleErrors=0、exceptions=0、httpErrors=0。
  `ref-vs-merged2.json` aggregate：world_ssim 0.5995186877701759、full_ssim 0.5695130811680349（与 REPORT 一致）。

## 3. 备份（晋升前）

`backup/public/`（逐字节等于晋升前 public）与 `backup/evidence/`（两个清单旧版）：

| 文件 | 字节 | SHA256 |
|---|---|---|
| app.js | 349670 | `9350b540a50dd72c55ac373b267f5a53fc410e43b3de286e669cd11c837d0202` |
| app.css | 27750 | `5308ad1fddcc70888447fd634d093bd25cf0bbd1dd241b3471b395f79cb0c1ac` |
| index.html | 19125 | `9c92e39a100cf2b5dc4fef5ff5c1c029989423003f724bdccd71a29266ce0ba1` |
| mainmenu/options/options.js | 33898 | `9a9d0d93c59e44d581a1f4ae2a7367f3cf01280c4d5b31b2a3d5cf819a563d93` |
| mainmenu/options/hotkeys-data.js | — | 晋升前不存在（仅记录于 `backup/hotkeys-data.absent.txt`） |
| evidence/deliverables-sha256.txt（旧） | 423967 | `19f16280910c4093fdc81ad20ad9e22424ecad15cdf16d4cd7d0dc6b16b12ab3` |
| evidence/SHA256SUMS（旧） | 16276 | `5f3f9d8f6f1d5168a645514eb13e8e2d364c0178f6994f885602fb10d7cb04f6` |

## 4. 晋升后（public 当前）

| 文件 | 变化 | 字节 | SHA256 |
|---|---|---|---|
| app.js | 修改 | 351267 | `b4812c6d6bc71f0c67b65bca46e5cfedc2c2e38e36f5e74330a93776a39659bd` |
| app.css | 修改 | 28449 | `8c4cb97c2218f3e5850efe8592699e51938e2b36e0f2912df4767b57b92ee392` |
| index.html | 修改 | 19190 | `d4cf14ca4a59bcc517c39114319f2b1533ac3b6f5a9cfc3bfa8d855ec6b79cd7` |
| mainmenu/options/options.js | 修改 | 43938 | `36510189db86b058a6d024ae4d4b90a5af71f2a4228378283907bde2d9b271a1` |
| mainmenu/options/hotkeys-data.js | 新增 | 19176 | `ded806b7260f33c30628b2f550d2420d1354d374f357b347e37351b574639c31` |

仅复制这 5 个文件（`cp -p merge2/snap/<f> public/<f>`），未改其他文件、未删除任何 public 文件。

## 5. 校验

- `node --check`（node v26.13.1）：`public/app.js`、`public/mainmenu/options/options.js`、`public/mainmenu/options/hotkeys-data.js` 均通过；
  另对 public 下全部 .js 逐个 `node --check`，无失败。
- `diff -rq work/r37/merge2/snap public`：无输出，exit 0（444 文件全一致）。
- `find public -type f | wc -l` = 444。
- `node scripts/verify-hashes.mjs`（晋升后、临时文件清理后各跑一次，均 exit 0）：
  `evidence/SHA256SUMS: entries 159, bad 0, missing 0`；
  `deliverables-sha256.txt: checked total 3440, bad total 0, missing total 0`；
  `coverage: uncovered(non-work)=0`；`OK: all hashes match and all deliverables/evidence are covered`。
  输出存 `results/verify-hashes.txt`。

### 哈希清单更新

- `evidence/deliverables-sha256.txt`：423967 B / 3280 行 → **424097 B / 3281 行**，
  sha256 `19f16280…` → **`b0bc36ca137290cf02071e957670a9e3933a3484db3ce899146148a519fbc36a`**。
  实际改动 5 行：app.css、app.js、index.html、options.js 四行哈希/字节更新；在 options-data.js 之后、
  options.js 之前按 C 序插入 hotkeys-data.js 一行。其余 3276 行未动。用 `scripts/update-hashes.mjs`
  （只改这 5 个文件对应的清单行 + SHA256SUMS 中 deliverables 自身的行，其他行原样保留；未用整表重算）。
- `evidence/SHA256SUMS`：16276 B → **16276 B**，sha256 `5f3f9d8f…` → **`2f1e55714b8b9977d5d578d7b2f560498ac67e0c1400abc2c77b8124f41a74b3`**；
  只改第 31 行（deliverables-sha256.txt 自身的哈希/字节），其余 158 行未动。
- 清单 diff 与备份对照见第 3 节；更新脚本留在 `scripts/update-hashes.mjs`。
- 其他文档：`evidence/PROMOTIONS.md` 不存在；`playback/game-ui` 下除上述两份清单外无其他含旧 public 哈希的清单。
  `PROJECT-STATUS.md`、`README.md` 的基线叙述由 Lead 维护/更新，本次未改。

### 服务器验证（54420，未重启）

- 监听进程 PID 58246，`node --max-old-space-size=320 server.mjs --port 54420`，cwd 为 `playback/game-ui`；
  `server.mjs` 每次请求 `fs.readFile`，无内存文件缓存，`Cache-Control: no-cache`。
- curl GET 5 个路径：全部 HTTP 200，响应体 sha256 与磁盘一致（app.js 351267、app.css 28449、
  index.html 19190、options.js 43938、hotkeys-data.js 19176；晋升前 hotkeys-data.js 为 404）。
- `/api/health`：`ok=true, frames=9487`。未触碰、未重启该进程。

## 6. 并行方向状态（仅记录，未纳入）

检查时间 2026-12-27 14:46：

- `r37-sfx`：`work/r37/sfx` 仅 `cand/index.html`（19125 B，sha `9c92e39a…` 与晋升前 public 的 index.html 相同，尚无实质改动）；
  results/、logs/、tests/ 为空。未完成，无产物可纳入。
- `r37-hudtext`：有 `cand/app.js`（349856 B, `59172f11…`）、`cand/app.css`（27750 B, `eab50fec…`）及
  `results/capture-hudtext.json`、`score-hudtext.json`、`logs/`（14:46 仍在写）；无 REPORT.md，无 snap/，
  仍属基线（public 旧 app.js 349670 附近）上的进行中候选，未并入本次晋升。
- `r37-color`：`work/r37/color` 各子目录（results/snap/shots/logs/tmp）均为空，仅 scripts/，尚无产物。
- 三者均未阻塞本次晋升；其产出由后续轮次合并。

## 7. 异常与备注

- 无异常：无失败、无回滚。
- 未启动原版游戏/Capture Age；未 git commit/push（该目录非 git 仓库）；未删除 public 文件。
- 任务书提到"r37-hudtext 等仍跑"，检查时恰在其写盘中，未等待。
- 临时文件：`tmp/` 下 5 个 curl 响应体临时文件已删，`tmp/` 已移除；`results/verify-hashes.txt` 为保留证据。
  无浏览器配置/缓存目录产生（本次未起浏览器）。清理记录写入 `work/CLEANUP-LOG.md`。

## 8. 产物

- `PROMOTION.md`（本文件）
- `backup/public/`：晋升前 4 个文件
- `backup/evidence/`：两份清单旧版；`backup/hotkeys-data.absent.txt`
- `scripts/update-hashes.mjs`：清单局部更新脚本
- `results/verify-hashes.txt`：verify-hashes 输出
