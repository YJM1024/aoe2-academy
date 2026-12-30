# R43 音频线合并与晋升记录（r43-merge-audio）

日期：2026-12-28（11:24 开工，11:33 收工）。目录：`playback/game-ui/work/r43/merge-audio/`（下称 merge）。
来源：`work/r43/audio-exp1/cand/` 三个候选文件（依据 `work/r42/audio-evidence/REPORT.md` 与 `work/r43/audio-exp1/REPORT.md`）。
性质：内部实施文档，给 Lead 与后续轮次查证。未提交 git，未启动原版游戏或 Capture Age，未改其它候选目录。

## 一、结论

R43 音频线的三个候选文件已原样晋升到 `playback/game-ui/public/`，晋升前基线已备份。独立复跑全部门禁通过：单元 72/72（Exp1 新脚本）、既有 unit 无回归（年龄条 16/16、计数 14/14、音频 37/37，其中两条旧断言按新行为改写，见 §四）、候选快照冒烟 36/36、音频浏览器冒烟 27/27、开关矩阵 18/18、18 帧抓图零错误且与晋升前逐字节相同；实服 54420 存活（pid 51159，未重启，读盘即返回新文件），实服哈希核对 13 文件一致，实服冒烟 36/36；`evidence/deliverables-sha256.txt` 与 `evidence/SHA256SUMS` 已刷新并通过 `scripts/verify-hashes.mjs`（bad 0、missing 0、uncovered 0）。

未发现拦截性问题。唯一需要说明的边界：`public/audio-engine.js` 不在 `server.mjs` 静态白名单中，实服返回 404；这是 R42 起既有状态（`index.html` 只加载其余 7 个音频模块，`audio-engine.js` 仅被独立的 `audio-test.html` 引入），本线未改 `server.mjs`，候选本身也不改这个文件。

## 二、晋升内容（相对晋升前 public）

| 文件 | 晋升前（sha256 前缀 / 字节） | 晋升后（sha256 / 字节） | 改动性质 |
|---|---|---|---|
| public/audio-music.js | 4cc450e9 / 13863 | **7f28509e9866c3427ee658752ffba6deb4ccd62a8801061353c2fc3cf97309f8 / 16073** | 唯一有逻辑改动 |
| public/audio-game-music.js | d9be66b7 / 22773 | **82b0f20ed14edb54e9483550c8ae579a2d16c236d1aeff52aa53ad3b4ee0cdd3 / 23454** | 仅注释 |
| public/audio-volume.js | 7673b6de / 10688 | **599f8baf82ddbd82e84a3259f41e5857266c84bfa2850c9be964dd450751371d / 10781** | 仅注释 |

其余六个音频模块（audio-engine.js、audio-music-data.js、audio-sfx-events.js、audio-sfx.js、audio-ui-sounds.js、audio-voice.js）与候选逐字节相同，未动。R42 的 app.js 494cd0d5…、index.html 68584084…、colorcompose.js 3f190494…、colorlight.js 8a22c920…、app.css 868f40f1… 均未动（实服核对一致）。

逻辑改动只在 `audio-music.js`：
- `db96_3ToDb` 改为原版对数换算（负段 20·log10(1+v)，正段 −20·log10(1−v)，v=−1 保留 −96.3，v=0→0），新增语义别名 `curveValueToDb`；
- `evalRtpPoints` 增加 Exp1（Interp=6）float32 求值；
- `musicVolumeCurveDb` / `globalVolumeDb` 的 scaling 检查不再假设所有曲线同一种 scaling（数据文件 9 条曲线均为 `"dB"`）。
- 默认 100/100 时有效增益与旧版逐字段一致（状态容器 −2 dB、总线与主控 0 dB）；中间档位从「拒绝」变为按原版公式生效。

`cand/` 内为三个候选文件加 app.js 证据副本；`cand.patch` 为三文件 unified diff（222 行，与 audio-exp1 的 results/cand-vs-public.diff 同量级）；晋升后 `public/` 三文件与 `cand/` 逐字节相同。

## 三、备份（backup/）

- `audio-music.4cc450e9.pre-r43.js`（13863 B，sha256 4cc450e9…）
- `audio-game-music.d9be66b7.pre-r43.js`（22773 B，d9be66b7…）
- `audio-volume.7673b6de.pre-r43.js`（10688 B，7673b6de…）
- `deliverables-sha256.pre-r43.txt`（3296 行，425926 B）、`SHA256SUMS.pre-r43.txt`

备份哈希与晋升前 public 一致；另存晋升前 public 全量快照 `tmp/snap-public`（已随 tmp 清理，可由 backup 与 public 重建）。

## 四、门禁结果（冻结快照：tmp/snap-cand = 晋升前 public + 三候选；tmp/snap-public = 晋升前 public）

| 门 | 结果 | 证据 |
|---|---|---|
| 单元 Exp1（候选线脚本 `unit_exp1.mjs --snap tmp/snap-cand`） | **72/72 PASS** | results/r43-merge-unit-exp1.json、logs/r43-merge-unit-exp1.log |
| 单元 Exp1 备用（`unit_exp1_r43.mjs --snap tmp/snap-cand --base tmp/snap-public`，晋升后仍以冻结基线比对） | **72/72 PASS** | results/unit-exp1-r43.json、logs/r43-merge-unit-exp1-rerun.log |
| 单元 音频（R42 线 `unit_audio.mjs`，原样） | 35/37，两条旧断言失败 | logs/r43-merge-unit-audio.log；见下 |
| 单元 音频 r43 适配版 `unit_audio_r43.mjs` | **37/37 PASS** | results/unit-audio-r43.json、logs/r43-merge-unit-audio-r43.log |
| 单元 年龄条（R42 合并版脚手架 `r43units/unit_agebar_merged.mjs`） | 16/16 PASS | results/r43-merge-unit-agebar.json |
| 单元 计数（`unit_counters.mjs`） | 14/14 PASS | results/r43-merge-unit-counters.json |
| r39 冒烟（`--snap tmp/snap-cand`） | **36/36 PASS**，异常/控制台/日志/HTTP 错误全 0 | results/r43-merge-smoke.json、logs/r43-merge-smoke.log |
| 音频浏览器冒烟（`r40_av_smoke.mjs --snap tmp/snap-cand`） | **27/27 PASS**，0 异常 0 控制台错误 | results/r43-merge-av.json、logs/r43-merge-av.log |
| 开关/回退矩阵（`probe_merge_flags.mjs`） | **18/18 PASS**，ok=true | results/r43-merge-flags.json、logs/r43-merge-flags.log |
| 18 帧抓图（`capture_merge.mjs --variants cand,base`） | 36 条记录，ok=true，两臂 HTTP/异常/控制台/非取消网络失败全 0 | results/r43-merge-capture.json、shots/cand、shots/base |
| 18 帧逐字节对比 | **18/18 帧字节相同**（sha256 与字节数均相等） | results/r43-merge-pixdiff18.json、logs/r43-merge-pixdiff18.log |
| 实服哈希核对 | 13 个可服务文件 HTTP 200 且服务字节 == 磁盘哈希（含三新文件、六个音频模块、R42 五文件）；根 / 200 | results/r43-merge-live-after.json、logs/r43-merge-live.log |
| 实服冒烟（`R38_LIVE_ORIGIN=http://127.0.0.1:54420`） | **36/36 PASS**，live=true、origin=54420、0 异常 0 控制台错误 0 HTTP 错误 | results/r43-merge-smoke-live.json、logs/r43-merge-smoke-live.log |
| 哈希清单校验 | deliverables 3296 行、checked 3455、bad 0、missing 0；SHA256SUMS 159 条 bad 0 missing 0；coverage uncovered 0 | logs/r43-merge-verify-after.log |

浏览器测量按串行单 Chrome 执行（scripts/run_gates.sh → waitrun.sh：空闲内存 ≥200 MB 且无其它 harness Chrome 才启动），未用保活；本轮四次浏览器门禁全部一次通过，无 Maintenance Sleep 重试。`r40_av_smoke.mjs` 使用 audio-exp1 线已改断言的新版（候选线声明：第一次 26/27 是断言范围写死，改后 27/27，两次记录在其 logs/ 保留），本线独立复跑 27/27。

两条旧断言失败的说明：`unit_audio.mjs`（R42 线为「music 内点被拒绝」写的断言）在 40/60 两个采样点期望 `applied:false`，而 R43 候选正是让内点生效（`applied:true, graph:true`），失败是实现预期的新行为而非回归。已复制为 `scripts/unit_audio_r43.mjs`，只改这两条断言（含 musicDb === musicVolumeCurveDb(rtpc) 的等式校验）与结果文件名，得到 37/37；原脚本与原结果用旧行为记录保留于 results/r43-merge-unit-audio-legacy-35of37.json。

其它说明：`unit.mjs`（年龄条旧版）在 R42 合并后即因缺少 `ageNamesForCiv` 不再适用，本线沿用 R42 已适配的 `unit_agebar_merged.mjs`（仅改输出文件名）；`cmp18.py` 依赖 Pillow/NumPy，本机系统 python 无此二库且 bundled python 调用被策略拒绝，改用 Node 直接比较 18 帧 PNG 的 sha256 与字节数（默认路径画面性质为「是否逐字节相同」，不需要像素统计）。

## 五、实服 54420

- 进程 pid 51159 自 09:48 存活（`node --max-old-space-size=320 server.mjs --port 54420`，cwd=playback/game-ui），本轮未重启；其读盘，晋升后直接返回新文件。
- 核对：audio-music.js 200 / 16073 / 7f28509e…、audio-game-music.js 200 / 23454 / 82b0f20e…、audio-volume.js 200 / 10781 / 599f8baf…，均与磁盘相同；另 audio-music-data.js、audio-sfx-events.js、audio-sfx.js、audio-ui-sounds.js、audio-voice.js、app.js、index.html、colorcompose.js、colorlight.js、app.css 全部 200 且一致。
- audio-engine.js 实服 404（不在白名单，R42 起既有；index.html 脚本列表见其 186–192 行，只加载 7 个音频模块），本轮不改。

## 六、哈希清单

- 脚本 `scripts/update-hashes-r43.mjs`（由 r42 版改写，只换三行 changed 列表）；运行（cwd=playback/game-ui）`changed lines: 3 added lines: 0`。
- deliverables-sha256.txt：仍在 3296 行（三行等长替换，行数、字节数 425926 均不变；2823/2825/2831 行），新文件 sha256 `fa1ec78da4c5a6374a3b0bbcd006682360dfaa81e5cd782fc36c5fab87a01692`。
- SHA256SUMS 中 deliverables 行同步为新 sha 与 425926；SHA256SUMS 新 sha256 `29eb27d30980ff3d20c55282bc531ca04cdf6cabad96add49447f1205d6743e1`（大小不变，16276 B）。
- 校验：见 §四末行。

## 七、未做与限制

- 只做逻辑一致性层面的合并晋升与门禁复跑；未做逐像素精确对比（第二步），未启动原版游戏；听感未经用户签章。
- 浏览器实测用的是候选快照 `tmp/snap-cand`（由晋升前 public + 三候选组成，已清理），实服只做了哈希核对与实服冒烟 36/36；晋升后 public 与 snap-cand 的三文件逐字节相同。
- 未改 `server.mjs`，未重启 54420；未 git 提交。

## 八、文件索引

- `cand/`：三个候选文件 + app.js 证据副本；`cand.patch`。
- `backup/`：三文件旧版（含旧哈希文件名）、两份旧清单。
- `scripts/`：run_gates.sh、waitrun.sh、r30_lib.mjs、transport.mjs、r39_smoke.mjs、r40_av_smoke.mjs（exp1 新版）、probe_merge_flags.mjs、capture_merge.mjs、cmp18.py、specs18.json、unit_exp1.mjs、unit_exp1_r43.mjs、unit_audio.mjs（原样）、unit_audio_r43.mjs（两断言适配）、unit.mjs、unit_counters.mjs、r43units/unit_agebar_merged.mjs、live_check_r43.mjs、update-hashes-r43.mjs。
- `results/`、`logs/`、`shots/`：全部门禁 JSON、日志与抓图。
- `tmp/` 已清理，见 CLEANUP-LOG.md。
