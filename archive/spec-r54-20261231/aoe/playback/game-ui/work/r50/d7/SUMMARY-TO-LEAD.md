# R50-d7 摘要（致 Lead）

## 结论

D7 在默认 0710984e 上已实测：**按现有阈值字面口径 FAIL，ratio 0.0，得分 0.0**。9 轮 frame1200 截图 **9/9 逐字节相同**、`consoleErrors` 9/9 为空、无 fatal；但它们一致指向的哈希 `14dd070b077b2b233b53dab3b4395362cb85b657d3de8a08d13a4a2cb9660ce9`（1920×1080，3,106,757 B）**不等于**旧 golden `6ab53c212269b1866b5a36f12c1c4f4efbb0e00a8b789c60ff956e5c89ec4cd4`（3,351,844 B）。按指令「不改 golden、不改阈值」，判 FAIL 0；账本如何记请 Lead 裁定（本轮只交事实，未写账本与 PROJECT-STATUS.md）。

## 关键事实

- 默认确认：`public/app.js` = `0710984e9dce0c5703478eaa67e9f3f78a562e2023ad2b6fee8c08f759fb0b0e`，424,551 B；css `868f40f1…`（29,308 B）；index `68584084…`（21,839 B）；ui-fonts `10f6f4ed…`。运行前后哈希一致。`snapshot/` 为 public 459 文件只读副本（283,456 KB），起跑前后 459 文件清单与 public 逐字节一致（`results/snapshot-manifest.txt` sha256 `0a128bc0…`）。
- 同协议：脚本从 `work/w5-r26-perf/scripts/bench-final.mjs`（sha `c037c5fa…`）复制，仅改 4 层 GUI 路径与 RESULTS 目录（协议代码未动；diff 见 REPORT §2）；headless=new、--disable-gpu、1920×1080 dpr1、默认 URL（无 query）、`seekFrame(1200)→apReset→cameraReset→waitAssets` 顺序、shot 后取 before/beforeFrameStats、playMs 6000 与 R26 相同。唯一环境差：当前 `server.mjs` sha `a3062f4e…`（R26 时 `9f43af6f…`）。
- 每轮结果（JSON `results/r50-d7-r1..9.json`；PNG `shots/r50-d7-r1..9-frame1200.png`；均 1920×1080、3,106,757 B）：

| 轮 | shot.sha256 | consoleErrors | before(dataFrame/frame) | after.dataFrame | gotoFrameMs | 轮耗时 ms | heapMB |
|---|---|---|---|---|---|---|---|
| 1 | 14dd070b077b2b233b53dab3b4395362cb85b657d3de8a08d13a4a2cb9660ce9 | [] | 1200/1200 | 1318 | 1420 | 15142 | 392.5 |
| 2 | 同 r1 | [] | 1200/1200 | 1318 | 1402 | 21253 | 402.0 |
| 3 | 同 r1 | [] | 1200/1200 | 1318 | 1522 | 29262 | 390.7 |
| 4 | 同 r1 | [] | 1200/1200 | 1300 | 1400 | 20089 | 388.3 |
| 5 | 同 r1 | [] | 1200/1200 | 1294 | 1494 | 19959 | 391.8 |
| 6 | 同 r1 | [] | 1200/1200 | 1296 | 1490 | 20028 | 438.5 |
| 7 | 同 r1 | [] | 1200/1200 | 1296 | 1379 | 19885 | 445.5 |
| 8 | 同 r1 | [] | 1200/1200 | 1296 | 1501 | 19928 | 388.3 |
| 9 | 同 r1 | [] | 1200/1200 | 1296 | 1506 | 19780 | 390.4 |

（每轮 `before.playing=false`，`beforeFrameStats.frame=1200`；fatal 9/9 null，rc 9/9 0。r8/r9 起跑 loadavg1 已升到 9.78/14.67，哈希仍一致。r1/r2 的 windowMs 6450，r3–r9 13196–14253，是 6000 ms 播放后求值等待的宿主负载差异，不影响此前已抓的截图。）
- 与旧 golden：`results/d7-summary.json` 逐轮 `matchesGolden=false`；`compare-vs-r26-golden.json`：差异像素 1,886,178/2,073,600（90.96%），全屏包围盒，gray SSIM 0.3198。人工看图（`results/compare-side-new-vs-r26.png`）：新旧不同镜头位置/资源条时间/小地图，新帧是完整真实画面，不是损坏。
- 差异时点旁证（只读已有产物，本轮未重跑）：`14dd070b…` 在 R47/R48 冻结帧抓拍中已存在——`r47/speedmap-gate/shots/public-default-f1200-paused-1920x1080.png`（public c377afee）以及 `r48/speed-merge/shots/freeze-{public-default,r48-default,r48-fcoff,r48-oldoff,r48-oldswitch}-f1200-1920x1080.png`（含 0710984e 默认）全是该哈希；本轮 r1 与 R48 `freeze-r48-default-f1200…` 逐字节相同（`compare-vs-r48-freeze.json` identical=true, diffPixels=0），清单 `results/corroboration-freeze-sha256.txt`。也就是说「新默认 0710984e 与上一默认 c377afee 的 1× 冻结帧逐字节相同」成立；但 **20d152b9（R26 golden）→ c377afee 之间画面已变**（R47 的 public 已是 14dd070b…）。本轮未定位中间哪次合入引入差异，未改 golden 口径。
- 清理：`d7/tmp/perf` 9 组 profile+cache（18 目录，`du -sk` 1,024,984 KB）已删；共享锁 `work/r50/.chrome-lock` 01:12:12 取得、01:15:31 释放（之后 r50-hpwin-merge 重新持有）；`work/CLEANUP-LOG.md` 与 `d7/CLEANUP-LOG.md` 已追加。
- 脚本/日志：`scripts/{bench-final.mjs,run_d7.sh,summarize_d7.mjs}`；`logs/run_d7.log`（01:12:25–01:15:31，`ALL_DONE launch_ok=9 rc_fail=0`）、`logs/memory.log`、`logs/r50-d7-r1..9.log`。

## 产物路径

`playback/game-ui/work/r50/d7/`：`REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`、`results/`（9 份轮次 JSON、`d7-summary.json`、`snapshot-manifest.txt`、`public-hashes-after.txt`、`scripts-sha256.txt`、`compare-vs-r26-golden.json`、`compare-vs-r48-freeze.json`、`corroboration-freeze-sha256.txt`、6 张定位图）、`shots/`（9 张原图）、`logs/`、`scripts/`、`snapshot/`（459 文件，保留）。

## 需 Lead 决定

1. 账本 v2.23 D7 本轮结果按字面记 FAIL 0（本报告口径），还是因「9/9 自洽且与上一默认冻结帧逐字节相同」重新审 golden 锚点（须有明确批准口径，本轮未做）。
2. 若需要新 golden，应记本轮新哈希 `14dd070b077b2b233b53dab3b4395362cb85b657d3de8a08d13a4a2cb9660ce9`（3,106,757 B）。
