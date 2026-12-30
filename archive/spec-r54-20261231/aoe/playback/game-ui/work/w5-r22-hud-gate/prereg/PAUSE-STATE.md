# W5-R22 HUD GATE — PAUSE STATE (2026-12-23 10:06 CST)

> **终态更新（2026-12-23 18:0x CST）— ARCHIVED，未达成候选；不续跑。** 用户恢复授权但 Lead 18:00 收窄范围：`w3-r22-hud-compose` 已确认 r19c 实质行为取舍（原生 0.5× 鼠标入口消失）与可见状态缺陷（refs 01–08 是播放态，候选截图皆 paused → 8/18 帧两槽状态相反），**r19c 暂不具升默认资格**；指示不恢复剩余长跑（anchors 约 35 min / perf 约 40 min），只整理已有结果与失败原因归档。**未再启动任何浏览器/新测试。** 归档结论见 `playback/engine-spec/W5-R22-HUD-GATE-2026-12-23.md`、`results/gate-summary.json`（status `ARCHIVED_NOT_ACHIEVED`、recommendation `DO_NOT_PROMOTE_DEFAULT`）、`results/gate-junit.xml`。**下文的「续跑点」已作废（仅作历史记录保留）：本门禁关闭，不再补跑。** 另：归档时生产 `app.js` 已由他方 R23 fog-tone-smooth 晋升改为 `d8baf5bb…`（251,532 B，非本任务；10:06 暂停时仍 c6b32502…），app.css/index.html 未变。归档审查新发现：cand smoke 最终跑有 **55 条非取消 `net::ERR_NETWORK_CHANGED`**（default-load；35 Fetch + 20 Image），base 0 → C3/C5 运行期不通过（根因未查明）；详见报告 §2.1。

---

## （历史）暂停时点记录 — 2026-12-23 10:06 CST

用户经 Lead 指示“先暂停”（Lead 消息 10:05:53 CST）。**已在 10:06 停止新测试/benchmark，未再启动任何浏览器**；正在跑的 anchors-base 抓取已 kill，并确认无残留子进程（headless Chrome / 私有 server 均已退出）。生产未改：`playback/game-ui/public/app.js` sha256 仍为 `c6b3250278ccae2afc9d4492c81f04f8142cb67ab3bf2a48915c4985aeac723b`（250927 字节），54420 未触碰，用户 Chrome 未动。**本门禁未完成，结论未出，不得把阶段证据当最终裁定。**

## 已完成（证据都在本目录）
| 项 | 结果 | 证据 |
|---|---|---|
| 报告/补丁/大小/资源依赖 | r19c 补丁 `patch/w3-r19-hud-r19c.patch` 可干净 dry-run + 应用到 c6；cand app.js sha256 `6ae1c525…`；生产与 r19c 的 index.html/app.css 同 sha | `results/patch-dryrun.log`、`results/patch-apply.log`、`results/resource-deps.json`、`results/hashes-*.json` |
| 预注册 | PREREG.md + DEVIATIONS.md D1（均在跑数前落盘） | `prereg/PREREG.md`、`prereg/DEVIATIONS.md` |
| 开关语义（headless） | **11/11 PASS**；cand 默认 `__R19__={rt:true,idle:true,btntop:true,btnbot:true,btn:true}`；`?r19=none` 的 __R19__ 全 false 且 DOM 签名 == base（sha `85155e845d6e3a40…`）；`?r19=rt` 仅 rt | `results/switchcheck.json`、`logs/switchcheck.log` |
| 基础冒烟 base | **26/27 PASS**；唯一 FAIL 为已知测量缺陷 `netFail:1`（Chrome 主动取消的预取被计成失败；exceptions 0、consoleErrors 0，httpErrors 仅既有 `/ui-afri/civ/incas.png` 404） | `results/basic-smoke-base.json`、`logs/smoke-base.log` |
| 基础冒烟 cand | 首跑脚本在 `.speed-btn[data-speed="0.5"]` 处 null（D1：r19c 把底栏 0.5x 槽换成 `#btn-play-go`，0.5x 移到原型 `#speed-group`）；按 D1 变体感知修正后 **28/29 PASS**，唯一 FAIL 同上 netFail，新增 2 条 r19c 契约检查 PASS | `results/basic-smoke-r19c.json`（修正后）、`results/basic-smoke-r19c.attempt1.json`（首跑） |
| 评分脚本 | `scripts/score_r22.py` 已写、**尚未运行**（按 R19 hud_score.py 的 ROI/权重：8 个 HUD 区加权 luma/rgb SSIM + world_roi/全帧） | `scripts/score_r22.py`（输出 `results/pixel-r22.json`、`results/gate-pixel.json`） |
| 18 锚点 | **PARTIAL：仅 base 前 9 个（hd-01..09）成功抓取**；job 被暂停 kill，脚本未收尾 → 无 `results/anchors-base.json`，仅 `logs/anchors-base.log` 有 9 行 `ok=true`（f=1425/1463/1666/1751/1901/2338/2375/6306… 等） | `shots/anchors-base/hd-01..09.png`、`logs/anchors-base.log` |

## 未做（续跑点）
1. 重跑/补齐 base 18 锚点 → `none` → `r19c`，顺序执行（不要并发）：
   ```
   cd playback/game-ui/work/w5-r22-hud-gate
   node scripts/anchors.mjs --label anchors-base --snapshot snapshot-base --outdir shots/anchors-base   # 可先 rm shots/anchors-base/hd-*.png 或 --only 10..18（脚本支持 --only，需确认用法）
   node scripts/anchors.mjs --label anchors-none --snapshot snapshot --query 'r19=none' --outdir shots/anchors-none
   node scripts/anchors.mjs --label anchors-r19c --snapshot snapshot --outdir shots/anchors-r19c
   ```
   （参考耗时：base 每锚点约 32–38s，18 个约 11 min；三组约 35 min。R21 36 锚点共 19m15s。）
2. `python3 scripts/score_r22.py`（建议 `.venv-mac/bin/python`；核对脚本内 `res['scores']['cand']` pop 后 P3 引用是否 KeyError 并修）→ 得 P1（none==base）、P2（HUD 范围限制）、P3（视觉正向）判定。
3. 成对交错性能 5 对（未开始，任何 perf 数据都没有）：`node scripts/bench-gpu.mjs --label r22-base-<i> --snapshot snapshot-base --play-ms 30000 --sample-ms 10000` 与 `--label r22-cand-<i> --snapshot snapshot`，奇数对 base→cand、偶数对 cand→base；每 run 约 3–4 min，共约 40 min。判据见 PREREG.md G1–G5。
4. `run29` 长跑（未开始）与 `summarize_perf.py`（未写）、`results/gate-summary.json`、`results/gate-junit.xml`、报告 `playback/engine-spec/W5-R22-HUD-GATE-2026-12-23.md` + `.sha256`、整合/回滚命令、Lead 回执——全部待做。

## 备注
- 已知脚本副作用/注意：R21 的 `netFail` 计数把 canceled 预取算失败是测量缺陷，不是产品回归；报告中必须注明。
- 已观察到 cand 与 base 的**有意的可见行为差异**：默认原生视图底栏不再有 0.5x 按钮（位置让给 `#btn-play-go`），0.5x 仍可通过原型 `#speed-group` 使用（D1 契约检查 PASS）——需由 Lead 决定是否接受。
- 未改 `playback/game-ui/public`；工作区仅新增本目录（work/w5-r22-hud-gate）内文件。
