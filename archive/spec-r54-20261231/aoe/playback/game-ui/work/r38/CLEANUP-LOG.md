
## r38-sfx-notif 收尾清理（2026-12-27 16:50）

- 工作目录 `playback/game-ui/work/r38/sfx-notif/tmp/`：删除反汇编中间输出（`dispatcher.txt`、`syms.txt`、`playkey.txt`、`playentry.txt`、`e7.txt`、`b3.txt` 等）与 Python 虚拟环境（capstone），约回收 23 MB；`tmp/` 已移除。无头浏览器配置目录由测试脚本结束时自行清理，清理前确认无残留 Chrome 进程。
- 保留：`cand/`（合并候选）、`snap/`（合并前基线快照，与 public 一致）、`scripts/`、`results/`（单元/浏览器结果、合并差异、B2 证据与反汇编摘录）、`tools/`（取证脚本）、`logs/`、`REPORT.md`。
- `playback/game-ui/public/` 未改动（`index.html` 哈希 d4cf14ca…），未提交 git。

## r38-fog 收尾清理（2026-12-27 17:08）

- 工作目录 `playback/game-ui/work/r38/fog/`：本轮只做静态指令复核与 Node 纯函数校验，未启动浏览器、未创建 profile/缓存目录；`tmp/` 初始为空，保持为空。未删除任何文件。
- 保留：`cand/`（晋升候选，仅 `app.js` 与 public 不同）、`scripts/fog_check.mjs`、`results/`（规则断言、`app.js.diff`、哈希）、`evidence/dis_102960114_rect_excerpt.txt`、`out/sha256-public.txt`、`REPORT.md`。
- `playback/game-ui/public/` 未改动（app.js 哈希 b4812c6d…），未提交 git。

## r38-selection 收尾清理（2026-12-27 18:46）

- 工作目录 `playback/game-ui/work/r38/selection/`：删除 `tmp/chrome`（无头浏览器配置缓存，约 15 MB）、`tmp/venv`（临时图像测量环境，约 61 MB）、`tmp/snap-base`（基准快照副本）；测量用参考裁片与帧数据从 `tmp/` 移入 `ref/` 作为证据保留。合计回收约 76 MB。
- 保留：`cand/`、`ref/`、`results/`、`shots/`、`scripts/`、`REPORT.md`。`playback/game-ui/public/` 未改动；未提交 git。
