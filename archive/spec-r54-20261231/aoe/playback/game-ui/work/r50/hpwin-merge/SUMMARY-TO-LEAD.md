# r50-hpwin-merge → Lead 摘要（2026-12-29）

## 交付结论

血条受伤显示窗口重建已并入当前默认 0710984e 的候选，**默认无参数开启**，回退开关可用；6 个对齐锚点 6/6 逐字节一致（SSIM 1.0）。候选可晋升；本线未改 public、未碰 .git、未写账本与 PROJECT-STATUS。

## 候选（供晋升）

- 目录：`playback/game-ui/work/r50/hpwin-merge/cand/snapshot/`
  - `app.js` sha256 `2ec6dd0a45c6f46efce2738a34ef2a70442e316843b036cfb33942cfd224449d`（426,255 B；public 0710984e 424,551 B）
  - `hp-window-drops.json` sha256 `518f32e5136aa2baf8345fc2461309c30cb8aa2510c447347975e58dfab64aca`（1,739,994 B；47,193 实体 / 88,444 条）
  - 其余 22 个顶层条目（457 个文件）是指向 public 的绝对符号链接（晋升时需按原文件拷贝）。
- 相对 app.js 的补丁：`cand/patches.diff` 同 `patches.diff`（2 hunks，+28/−2 行，含头 50 行）。
- 未打补丁基线：`cand/base-snapshot/`。

## 重要发现（需 Lead 知悉）

**R46 的 hp-window-drops.json 不完整**：2,805 实体 / 42,589 条。其生成循环跳过每个实体的首次 HP 变化（`ev[k]` vs `ev[k-1]` 从 k=1 起）；`hp-window-events.json` 实为 48,327 实体 / 88,444 条严格掉落。按原版规则从当前行数据重建得 47,193 实体 / 88,444 条。
- 影响：正 ID 实体少 1,994 个实体的首次掉落（527 个整实体缺 + 1,467 个实体少第一条），其中 1,514 个首次掉到 hp≥1（可画）。用旧表会让这些单位/建筑首次受伤后 3 秒内不画血条。
- 我采用了重建后的完整表；若 Lead 要求严格不经变更的 R46 资产，可回退（不推荐）。
- 另有 43,861 个负 ID 实体（hp 1→0 的死亡子对象，不可画）的记录在完整表中，不影响绘制。

## 门禁结果（candidate snapshot，默认无参数）

- 纯规则测试 14/14；`node --check` 通过；表与当前行数据逐字节一致（`results/table-verify.json`）。
- `r30_rules`：34P/0F/1NA（35 项）；`r39_smoke`：38P/0F/0NA；`probe_merge_flags`：21P/0F；全 0 异常/0 控制台错误/0 HTTP 错误。
- R49 在同为 0710984e 上：rules 34P/0F/1NA、smoke 38/0/0、flags 21P/0F → 无回归。
- 自有 HPWIN 探针 12/12：默认请求表文件 200；legacy/off 不请求表且截图哈希两两相同；默认在 4749/6495/9402 画 30/27/8 条、legacy 画 5/29/30 条；帧 0 候选默认与未打补丁 public 逐字节相同；默认画出的每根血条均满足活动窗口（probe-analysis.json）。
- E1b 对齐（`results/e1b/run-summary.json` + `results/e1b/score.json`）：6 锚点 120→126、4740→4749、6490→6497、7985→7989、8110→8115、9400→9402，全部 byte-identical、pixel-identical、SSIM 1.0、关键 HUD 9/9 SSIM 1.0；`eligible=6`；0 错误；起止快照校验通过（public 0710984e 未变）。
- 备注：R48 起就有的可选补充探针「自然播放到末帧 9486」两次都超时（R48 同样 `timeout waiting for natural end 9486`），未计分，不影响 6 锚点。

## 决定记录

1. 用完整重建表替换 R46 表（理由：R46 生成缺陷，留旧表会让首次受伤对象窗口缺失；规则同源）。
2. 默认开启、`?hpwin=legacy`/`?hpwin=off` 回退到旧累计路径；默认路径不写 `ST.hpDamage`，消除访问顺序依赖。
3. 保留 R46 的已知边界：行数据 hpDisplay 四舍五入到 0.1、引擎用内部整数 HP；表按 `trunc(hpDisplay)` 构建，极端情况可能 1 帧差；本轮 6 锚点未出现。

## 产物位置

- 报告：`playback/game-ui/work/r50/hpwin-merge/REPORT.md`
- 结果：`results/{hpwin-rules-test.txt,table-verify.json,window-stats.json,first-change-impact.json,drops-compare.json,r50-hpwin-rules.json,r50-hpwin-smoke.json,merge-flags.json}`、`results/probe/`、`results/e1b/`；截图 `shots/`（探针 18 张）。
- 脚本：`scripts/{apply_hpwin.mjs,build_drops.mjs,verify_table.mjs,window_stats.mjs,probe_hpwin.mjs,analyze_probe.mjs,make_align_r50.mjs,align_r50.mjs,score_r50.py,run_after_align.sh}`。
- 日志：`logs/{align-r50-run2.log,after-align-chain.log,probe-run2.log,flags/flags.log}`。
- 临时文件：已清（2 个对齐 profile/cache 约 254 MB，探针/门禁 profile 227 MB，被废的第一次对齐结果与旧表对照中间件），已记 `work/r50/hpwin-merge/CLEANUP-LOG.md` 与 `work/r50/CLEANUP-LOG.md`。锁 `work/r50/.chrome-lock` 已释放。
