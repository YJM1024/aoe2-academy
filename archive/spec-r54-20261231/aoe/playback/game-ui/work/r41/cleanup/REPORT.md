# R41 临时文件清理报告

- 时间：2026-12-28 05:26–05:55（Asia/Shanghai）
- 任务：清理 `playback/game-ui/work/r33`–`r40` 已完成轮次中的可重建临时产物，并检查 `aoe` 内与 `/tmp` 下本项目产生的无头浏览器配置目录。
- 结论：删除 211 个目录，回收 5,466,224 KB（约 5.21 GiB / 5.47 GB）。`work/` 由 44 GB 降至 41 GB（期间 `r41/` 活跃写入由 554 MB 增至约 2.4 GB，未参与清理）；空闲磁盘由 125 GiB 增至 128 GiB。`work/r41/**` 与 `playback/game-ui/public/` 未触碰。

## 一、清理明细

| 类别 | 数量 | 回收（KB） | 说明 |
|---|---:|---:|---|
| `work/` 根目录浏览器磁盘缓存 `*-cache-*` | 118 | 3,605,048 | `run29-cache-*` 23、`run27-cache-*` 22、`smoke-cache-*` 21、`ref-camera-cache-*` 9、`run24-cache-*` 9、`camera-lock-cache-*` 8、`run30t-cache-*` 5、`shader-exact-cache-*` 5、`run22-cache-*` 3、`run23-cache-*` 3、`run26-cache-*` 3、`run25-cache-*` 2、`labelcheck-cache-*` 2、`run23d-cache-*` 1、`layercheck-cache-*` 1、`dbg-cache-*` 1；内容仅为 `Default/Cache`、`Default/Code Cache`，由测试脚本 `--disk-cache-dir` 现场生成 |
| `work/r37/merge/tmp/chrome` | 1 | 202,584 | 4 个 Chrome profile |
| `work/r37/merge/tmp/chrome-r30` | 1 | 178,372 | 7 个 Chrome profile |
| `work/r37/merge/tmp/rebuild-65955` | 1 | 283,088 | 与 `r37/merge/snap` 逐字节一致（`diff -rq` 空），由 `scripts/rebuild-snap.sh` 重建 |
| `work/r40/merge/tmp/chrome-r30` | 1 | 335,792 | 2 个 Chrome profile（Dec 28 05:15、05:18）；r40/merge 已于 05:19 收口，无后续写入 |
| `work/r39/merge/tmp/chrome-r30` | 1 | 171,008 | 1 个 Chrome profile（Dec 28 02:44） |
| `work/r38/promote/tmp/chrome-r30` | 1 | 135,820 | 1 个 Chrome profile（Dec 27 20:35） |
| `work/r34/verify/behavior/tmp/run29` | 1 | 11,892 | `run29-cache-2026-12-26T21-50-30-518Z` 磁盘缓存 + 空 `tmp/` |
| `work/r33/terrain-mesh/tmp/pydeps` | 1 | 40,976 | pip 安装的 `unicorn` 包，无报告/脚本引用 |
| `/private/tmp/dmg-micro-prof-*` | 6 | 429,836 | 由 `work/w2-r25-damage/tmp/microbench.mjs:4` 生成（`const prof='/tmp/dmg-micro-prof-'+Date.now()`） |
| `/private/tmp/ws-test-prof-*` | 2 | 57,584 | 由 `work/w2-r25-damage/tmp/ws-test.mjs:3` 生成（`const prof='/tmp/ws-test-prof-'+Date.now()`） |
| `r33`–`r40` 空 `chrome`/`chrome-r30`/`chrome-smoke`/`bench`/`crash` 目录 | 22 | 0 | `rmdir` 空目录 |
| `work/` 根空 profile 目录（run23/24/29-profile-*） | 7 | 0 | `rmdir` 空目录 |
| `r33`–`r40` `__pycache__` | 48 | 14,224 | 可重建字节码缓存 |
| **合计** | **211** | **5,466,224** | ≈ 5.21 GiB |

## 二、执行前校验

- 每条删除前均先打印绝对路径，确认位于 `/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/` 或 `/private/tmp/` 下且目录名命中临时命名（`*-cache-*`、`chrome*`、`rebuild-*`、`run29`、`pydeps`、`__pycache__`、`*-profile-*`）。
- 候选目录内无文件在检查时 30 分钟内被修改（r40/merge/tmp 最新 05:18:52，检查 05:52；其它均为 Dec 27 或 Dec 28 凌晨）。
- 对 8 个较大的 `work/` 候选逐个 `lsof +D`，均无占用（0 行）；`ps` 中无指向 `work/` 的 headless Chrome（仅有用户自身的 Chrome/Zoom/VSCode/Antigravity/DSH 进程）。
- 扫描 `work/` 全目录对缓存目录名的引用，未发现脚本/报告依赖这些缓存目录（仅有一处 JSON 时间戳字符串巧合）。
- `r37/merge/tmp/rebuild-65955` 与 `r37/merge/snap` 的 `diff -rq` 输出为空，确认完全一致。
- `/private/tmp` 的 8 个 profile 均能在本项目脚本中找到生成行，mtime 为 Dec 24 01:00–03:59。

## 三、保留项与理由

- 报告/脚本引用的证据：`r34/verify/tmp/matrix`（`r34/verify/REPORT.md:117` 引用交叉矩阵）、`r33/hud/tmp/crops`（`r33/hud/REPORT.md:58,78` 引用对照图）、`r33/terrain-mesh/tmp/usv.asm` 与 `usv_tail.asm`（`r33/terrain-mesh/REPORT.md:9,50` 引用）、`r33/sprites/tmp/baseline-public`（`r33/sprites/REPORT.md:76` 引用）、`r39/sprites-cache/tmp/diffview`（`REPORT.md:86` 保留为证据）、`r39/hud-conflicts/tmp/{app.js,app.css,index.html}.before`、`r39/agebar/tmp/NOTES.md`、`r33/controls/tmp/*.png`、`r35/hud/tmp/*.png`、`r33/color/tmp/*.bmp`（无引用但为中间帧，不能确认为可重建）、`r38/selection/tmp/*.py`、各轮 `tmp/` 下剩余的小补丁/脚本/备份文件。
- `r35/sfx/tmp-raw.json`（106,931,015 B，约 102 MB）：gostate 状态抽取原始 JSON（`frames: 9487`）；该轨未收口（PROJECT-STATUS.md:366），本次保留，建议后续确认用途后再清。
- 候选/快照类：`cand/`、`snap/`、`r34/perf/snap-prof`、`r34/perf/snap-r32`、`r40/sprites-default/cand/snap-r40` 等，均保留。
- 未触碰：`work/r41/**`（活跃）、`playback/game-ui/public/`、`/private/tmp/aoe15-walk-*`（89 个目录约 1.4 GiB，内容为另一原型项目的截图与报告，不属本项目产物）、`/private/tmp/pctx-*`（4 个 Chrome profile，未找到本项目生成脚本）、`/tmp/aoe-*` 证据文件、`tooling/gocache` 等。

## 四、可疑残留与后续建议

1. `/private/tmp/aoe15-walk-*`（89 个目录，约 1.4 GiB，最后修改 Dec 28 02:03）：名称含 `aoe` 但内容为 `prototype/app.js`、`field.svg`、`proof/walk.js` 等原型截图与报告，不属于 `playback` 工程。请 Lead 确认是否为其他项目产物；本次未删。
2. `/private/tmp/pctx-*`（4 个，约 35 MB，Dec 27 03:50）：Chrome profile 结构，缓存内仅有 `pki.goog` CRL 请求，工程内未搜到生成脚本；可能与某次截图相关。本次未删。
3. `work/r35/sfx/tmp-raw.json`（约 102 MB）：见上，需确认是否仍为未收口轨的输入。
4. `work/r33/color/tmp/*.bmp`（4 个，各约 6.2 MB）：无脚本/报告引用，疑似中间帧；本次未删。
5. 复查后剩余 `r33`–`r40` 的 `tmp/` 中已无 Chrome profile / 磁盘缓存目录；剩余非空 `tmp/` 均为报告/截图/脚本/备份类小文件（合计约 150 MB 以下）。
6. 给后续轮次的建议：各轨收工时应删除自建 `--user-data-dir` 与 `--disk-cache-dir`，当前有脚本把缓存写到 `work/` 根目录并在结束后未清理（本轮已全部清掉 118 个）。

## 五、状态快照

- `work/` 总占用：41,141,832 KB（41 GB，清理前约 44 GB）。
- `df /System/Volumes/Data`：已用 306 GiB，可用 128 GiB（清理前可用 125 GiB）。
- 本轮清理追加记录位置：`playback/game-ui/work/CLEANUP-LOG.md`「R41 清理（2026-12-28）」。
