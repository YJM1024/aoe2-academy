# R42 合并候选晋升记录（work/r42/merge）

日期：2026-12-28 09:48–09:52。执行人：r42-merge。晋升前基线：R41 晋升后的 `public/`。

## 1. 结论

R42 四条线的合并候选已由本线晋升到 `playback/game-ui/public/`，实服 54420 已重启加载新白名单并正常返回五文件，正式哈希清单已更新并通过校验。晋升前在候选快照上通过全部门禁（详见 `MERGE.md`）：冒烟 36/36、交互探针 13/13、音频 27/27、开关 18/18、界面人脸 9/9、地形图层 4/4、单元 16/14/37/35、表完整性 PASS、18 帧抓图零错误；`?r42alpha=0` 时与晋升前逐字节相同。性能最差一对有 +2.9 ms 绘制、−2.8 fps 的差异，第二对持平，来源未确认，详见 MERGE.md §六。

## 2. 晋升内容（相对晋升前 public）

| 文件 | 晋升前 | 晋升后 | 字节 |
|---|---|---|---|
| public/app.js | d5f8f71ff869441d9f5de3d469024d8b34ecd1707f931d0e721b44680c04e4f7 | **494cd0d57120b459af3a37ed10ee397c0f7a6f403044ff216eb4a2f5d191a8ef** | 418276 |
| public/index.html | ecaba693188a3d1f8facaa553f5c2b48d40d8cea035a3da92f0be9b654457b15 | **68584084ddc37b849bf687b752cf121672d6ed5a2c32d94fc95c3258e9dd245a** | 21839 |
| public/colorcompose.js | —（新增） | **3f1904942b9e305ca88bd8b19da4e6f25f7a3803e6e65e5f0ffa61e8df15d856** | 15618 |
| server.mjs | 4035fee9f7659906a1b894db813af95ee5d61106e9a4285f690f4ea37f602a3c | **a3062f4e0c98d88ce8d9720f06d82abe373c5a8e1c09b1538a171c6830b2f81f** | 20432 |

未动：public/colorlight.js 8a22c920…32653、public/app.css 868f40f1…29308，以及 public 其余文件。

server.mjs 改动一行：静态白名单中在 `'/colorlight.js'` 后加入 `'/colorcompose.js'`，使新增文件能被浏览器取回。

## 3. 备份

- `backup/app.d5f8f71f.pre-r42.js`（晋升前 public/app.js，sha256 前缀 d5f8f71f…，408108 B）
- `backup/index.ecaba693.pre-r42.html`（晋升前 public/index.html，ecaba693…，21798 B）
- `backup/server.4035fee9.pre-r42.mjs`（改动前 server.mjs，4035fee9…，20404 B）
- `backup/deliverables-sha256.pre-r42.txt`、`backup/SHA256SUMS.pre-r42.txt`（清单改动前）
- `backup/r40-server-54420.pre-restart.log`（54420 前一进程日志）

## 4. 实服（http://127.0.0.1:54420）

- 旧进程 pid 76493 已停止；新进程 pid 51159，命令不变：`node --max-old-space-size=320 server.mjs --port 54420`，cwd 为 `playback/game-ui/`，输出追加到 `/tmp/r40-server-54420.log`。
- 五文件 HTTP 200 且服务字节哈希 == 磁盘哈希（results/r42-merge-live-after.json ok=true）：app.js 418276、colorcompose.js 15618、colorlight.js 32653、index.html 21839、app.css 29308；根 `/` 返回新 index.html。
- 实服冒烟 `R38_LIVE_ORIGIN=http://127.0.0.1:54420 R30_MIN_FREE=200 node scripts/r39_smoke.mjs --out r42-merge-smoke-live` → results/r42-merge-smoke-live.json：36/36 通过、0 失败、0 跳过（logs/r42-merge-smoke-live.log、logs/r42-merge-smoke-live-stdout.log）。

## 5. 哈希清单

- 脚本 `work/r42/merge/scripts/update-hashes-r42.mjs`：改 3 行（public/app.js、public/index.html、server.mjs）、新增 1 行（public/colorcompose.js），deliverables-sha256.txt 由 3295 行变 3296 行，新 sha256 eecf4b384cfa7c47f9a49a1caa3b376862fa42ce0683422e5e58724dcfca5782（425926 B）；evidence/SHA256SUMS 对应 deliverables 行同步，SHA256SUMS 新 sha256 02c0bb5bab1c87867a4304104490e388249fcac32adef0266b41d70c6ac548a3。
- `node scripts/verify-hashes.mjs`（logs/r42-merge-verify-after.log）：evidence/SHA256SUMS 159 条 bad 0 missing 0；deliverables-sha256.txt checked 3455、bad 0、missing 0；coverage files=122220、evidence listed=159、deliverables listed=3296、uncovered(non-work)=0 → OK。

## 6. 后续

- 各线可基于新 public（494cd0d5…）继续；`work/r42/merge/tmp/` 快照已清理，如需重放门禁，从各线候选或 `cand/` 重建快照即可（merge_gate.sh 会自建 tmp/snap-cand、tmp/snap-public）。
- 18 帧与实服冒烟证据见 results/ 与 shots/；清理记录见 CLEANUP-LOG.md。
