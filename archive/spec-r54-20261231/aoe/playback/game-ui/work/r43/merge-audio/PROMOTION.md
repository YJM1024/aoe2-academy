# R43 音频候选晋升记录（work/r43/merge-audio）

日期：2026-12-28 11:26–11:33。执行人：r43-merge-audio。晋升前基线：R42 晋升后的 `public/`。

## 1. 结论

R43 音频线候选的三个文件已由本线晋升到 `playback/game-ui/public/`，晋升前版本已备份，正式哈希清单已刷新并通过校验。晋升前后门禁全部通过（详见 MERGE.md §四）：单元 72/72、既有单元无回归（16/14/37）、冒烟 36/36、音频冒烟 27/27、开关矩阵 18/18、18 帧抓图零错误且与晋升前逐字节相同、实服哈希核对一致、实服冒烟 36/36。

## 2. 晋升内容（相对晋升前 public）

| 文件 | 晋升前 sha256 | 晋升后 sha256 | 字节（前→后） |
|---|---|---|---|
| public/audio-music.js | 4cc450e93cae468749a3421dd8b75565d216041c7411ecdfaa64b7d339707c1e | **7f28509e9866c3427ee658752ffba6deb4ccd62a8801061353c2fc3cf97309f8** | 13863 → 16073 |
| public/audio-game-music.js | d9be66b7172c37a46f0853d77548f542fc8645eb086afb55e2c0b700618c95b4 | **82b0f20ed14edb54e9483550c8ae579a2d16c236d1aeff52aa53ad3b4ee0cdd3** | 22773 → 23454 |
| public/audio-volume.js | 7673b6de3ee000fcd4734f2ed301f369283b953169ef29ce35f8000683dc041a | **599f8baf82ddbd82e84a3259f41e5857266c84bfa2850c9be964dd450751371d** | 10688 → 10781 |

未动：其余六个音频模块（与候选逐字节相同）、app.js 494cd0d5…、index.html 68584084…、colorcompose.js 3f190494…、colorlight.js 8a22c920…、app.css 868f40f1…、server.mjs a3062f4e…。逻辑改动只在 audio-music.js（原版对数 dB 换算 + Exp1 float32 求值 + scaling 字段检查），另两个文件仅注释；默认 100/100 增益与旧版逐字段相同。

## 3. 备份

- `backup/audio-music.4cc450e9.pre-r43.js`（13863 B）
- `backup/audio-game-music.d9be66b7.pre-r43.js`（22773 B）
- `backup/audio-volume.7673b6de.pre-r43.js`（10688 B）
- `backup/deliverables-sha256.pre-r43.txt`、`backup/SHA256SUMS.pre-r43.txt`
- `backup/…pre-r43.js` 哈希已核对等于晋升前 public；`node --check` 三个新文件通过（logs/promotion-check.log、logs/syntax-check.log）。

## 4. 实服（http://127.0.0.1:54420）

- pid 51159 自 09:48 存活，未重启（读盘，晋升后直接返回新文件）；命令 `node --max-old-space-size=320 server.mjs --port 54420`，cwd=playback/game-ui。
- `scripts/live_check_r43.mjs` → results/r43-merge-live-after.json ok=true：三新文件 HTTP 200 且服务字节 == 磁盘哈希（audio-music.js 16073、audio-game-music.js 23454、audio-volume.js 10781）；六个音频模块与 R42 五文件（app.js/index.html/colorcompose.js/colorlight.js/app.css）同样一致；根 / 200。
- 例外说明：audio-engine.js 不在 server.mjs 白名单，实服 404（R42 起既有；index.html 不加载它，仅 audio-test.html 引入）。本线未改 server.mjs。
- 实服冒烟 `R38_LIVE_ORIGIN=http://127.0.0.1:54420 R30_MIN_FREE=200 scripts/waitrun.sh logs/r43-merge-smoke-live.log node scripts/r39_smoke.mjs --out r43-merge-smoke-live` → results/r43-merge-smoke-live.json：36/36 PASS、0 失败、live=true、0 异常、0 控制台错误。

## 5. 哈希清单

- `scripts/update-hashes-r43.mjs` 改 3 行（public/audio-music.js、audio-game-music.js、audio-volume.js），0 新增；deliverables-sha256.txt 仍 3296 行 / 425926 B，新 sha256 `fa1ec78da4c5a6374a3b0bbcd006682360dfaa81e5cd782fc36c5fab87a01692`。
- evidence/SHA256SUMS 的 deliverables 行同步；SHA256SUMS 新 sha256 `29eb27d30980ff3d20c55282bc531ca04cdf6cabad96add49447f1205d6743e1`。
- `node scripts/verify-hashes.mjs`（logs/r43-merge-verify-after.log）：evidence 159 条 bad 0 missing 0；deliverables checked 3455 bad 0 missing 0；files=112603；uncovered(non-work)=0 → OK。

## 6. 后续

- 各线可基于新 public（audio-music.js 7f28509e…）继续；重放门禁可从 backup 与 `cand/` 重建快照（本轮 tmp 已清理）。
- 证据见 results/、logs/、shots/；清理记录见 CLEANUP-LOG.md 与 `work/CLEANUP-LOG.md`。
