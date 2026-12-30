# r50-hpwin-merge 报告（2026-12-29）

## 结论

已在当前默认 0710984e 之上做出候选：把原版血条「受伤显示窗口」的重建从 R46 的显式开关改为**无参数默认开启**，并保留回退开关。候选通过了规则门禁、冒烟门禁、开关门禁与 E1b 对齐复测：6 个锚点自然暂停与同帧 seek 的截图**逐字节一致**（6/6，全屏 SSIM 1.0，9 个关键 HUD 区域 SSIM 1.0）。建议 Lead 评审后晋升；本线未改 public。

## 候选产物

- 快照：`work/r50/hpwin-merge/cand/snapshot/`（public 顶层 23 项中除 `app.js` 外的 22 项为指向 public 的绝对符号链接，共 457 个文件逐一同哈希；另加候选 `app.js` 与新表 `hp-window-drops.json`）。
  - `app.js`：sha256 `2ec6dd0a45c6f46efce2738a34ef2a70442e316843b036cfb33942cfd224449d`，426,255 B（public `0710984e…` 为 424,551 B）。
  - 相对 public 的差分 `work/r50/hpwin-merge/patches.diff`：2 个 hunk，新增 28 行、删除 2 行（含头共 50 行）。
  - `hp-window-drops.json`：sha256 `518f32e5136aa2baf8345fc2461309c30cb8aa2510c447347975e58dfab64aca`，1,739,994 B，47,193 个实体 / 88,444 条掉落记录。
- 未打补丁基线：`cand/base-snapshot/`（public 原样，`app.js` 即 `0710984e…`）。
- R46 原规则模块与测试：`cand/hpwin-rules.mjs`、`cand/hpwin-rules.test.mjs`（14/14 通过）。

## 补丁内容

1. 在 `HP_R30` 之前插入 HPWIN 块（约 26 行）：`HPWIN_PARAM = ?hpwin=`；`HPWIN_REBUILD = !(legacy|off)`（即无参数 = 开启）；`hpwinDrops()` 首次使用时同步读取 `hp-window-drops.json` 并缓存 `dropsByEntity`；`hpwinInWindow(id, frame, timeMs)` 二分查找最后一个 `dropFrame <= frame`，`timeMs < expiry` 时返回真（严格小于，与 0x1030cb168 一致）。
2. `drawHpBars`：原 `if (Number.isFinite(r.hp)) { …st.last/expiry 累计… }` 改为 `if (Number.isFinite(r.hp) && !HPWIN_REBUILD) {`（回退路径完全保留）。
3. `const inWin = now < st.expiry;` 改为 `const inWin = HPWIN_REBUILD ? hpwinInWindow(r.i, ST.frame, now) : now < st.expiry;`。
- 回退语义：`?hpwin=legacy` 与 `?hpwin=off` 等价，均为旧的逐帧累计窗口；实测两者 5 个帧的截图哈希两两相同。

## 关键发现：R46 掉落表不完整（已修正）

- R46 的 `hp-window-drops.json`（622,069 B，2,805 实体 / 42,589 条，sha `252c6fe6…`）只包含**部分**实体的掉落：生成循环跳过了每个实体的首次 HP 变化事件（用 `ev[k]` 对比 `ev[k-1]`，从 k=1 起）。
  - 我用该循环精确复现了 R46 表（2,805/2,805 实体、42,589 条完全一致）。
  - 差异：`hp-window-events.json` 实际有 48,327 个实体 / 88,444 条严格掉落。
- 按原版规则（首次观测只作 `last` 初值；之后每次 `trunc(hpDisplay)` 严格下降即记录 `expiry=frameTime+3000`）从当前 `SceneReader` 行数据重建：47,193 个实体 / 88,444 条。与 `hp-window-events.json` 中正 ID 实体的统计一致（负 ID 为不可画的死亡子对象，均 1→0）。
- 影响：相对 R46 表，正 ID 实体少记 1,994 个实体的记录（527 个实体整实体缺失 + 1,467 个实体少第一条），其中首次掉落终点 ≥1（可画）的有 1,514 个实体（类型 70、80、10 等）。若沿用 R46 表，这些单位/建筑在首次受伤后的 3 秒内不会显示血条（窗口缺失）。例：id 135 在帧 4181 由 20→5（窗口 212,990→215,040 ms）。
- 判定：这是 R46 表的生成缺陷，不是规则分歧；候选采用重建后的完整表。对照：`results/drops-compare.json`、`results/first-change-impact.json`、`results/table-verify.json`、`results/window-stats.json`（重建表活动窗口数峰值 857@8024，R46 表 494@8024）。

## 自测与门禁结果

| 项目 | 结果 | 证据 |
|---|---|---|
| `node --check`（候选 app.js、规则模块） | 通过 | — |
| 纯规则测试 14/14 | PASS | `results/hpwin-rules-test.txt` |
| 表重建 vs 当前行数据 逐字节相等 | PASS | `results/table-verify.json` |
| `r30_rules.mjs`（candidate snapshot） | 35 项：34P / 0F / 1NA，0 异常 | `results/r50-hpwin-rules.json` |
| `r39_smoke.mjs`（candidate snapshot） | 38P / 0F / 0NA，0 异常 | `results/r50-hpwin-smoke.json` |
| `probe_merge_flags.mjs`（candidate snapshot） | 21P / 0F | `results/merge-flags.json` |
| 自有 HPWIN 行为探针 `probe_hpwin.mjs` | 12P / 0F | `results/probe/probe-hpwin.json` |
| E1b 对齐（6 锚点） | 6/6 字节一致，SSIM 1.0 | `results/e1b/score.json`、`results/e1b/run-summary.json` |

门禁基线对比：R49 在同为 0710984e 上 rules 34P/0F/1NA、smoke 38/0/0、flags 21P/0F，候选与之持平，无回归。

### HPWIN 行为探针（results/probe/probe-hpwin.json）

- 默认无参数：`hp-window-drops.json` 请求 200；5 个帧可达；0 异常/0 控制台错误/0 HTTP 错误/0 网络失败。
- 回退 `?hpwin=legacy`、`?hpwin=off`：不请求表文件，0 错误。
- 各帧血条数量（默认 / legacy / off）：帧 0：0/0/0；帧 126：0/0/0；帧 4749：30/5/5；帧 6495：27/29/29；帧 9402：8/30/30。
- 帧 0：候选默认截图与未打补丁的 public 逐字节相同（sha `a7d827170a…`）——无活动窗口时与基线完全一致。
- 默认画出的每一根血条都满足重建表的「活动窗口」（`results/probe/probe-analysis.json`：`defaultAllActive: true`）。
- 旧 cumulative 路径在 4749/6495/9402 分别仍画出 1/21/28 根已过期的血条（`legacyExpiredCount`），说明该路径确实依赖访问顺序；重建路径不依赖。

### E1b 对齐（work/r50/hpwin-merge/results/e1b/）

- 方法同 R48：自然播放→真实点击暂停→截图，对比新开页面 `seekFrame(同帧)` 截图。
- 锚点（target → 实际暂停帧）：120→126、4740→4749、6490→6497、7985→7989、8110→8115、9400→9402。全部 `camEqualsTrack=true`、`interpActive=false`、`playing=false`、`shotStable=true`，帧内无 seek。
- 结果：6/6 `byteIdenticalFile=true`、`pixelIdenticalRGB=true`、全屏 SSIM 1.0、关键 HUD 9/9 且 SSIM 1.0。`eligible=6`。
- 运行环境：0 异常/0 控制台错误/0 日志错误/0 HTTP 错误/0 网络失败；起止快照校验均通过（public 未被改）。
- 备注：与 R48 相同的可选补充探针「自然播放到末帧 9486」再次超时（`probeEnd.error='timeout waiting for natural end 9486'`，R48 亦然）；不影响 6 个锚点结论，末帧弹窗状态差异仍按旧 R48 口径单列、未计分。
- 本次实际暂停帧与 R48 略有不同（R48：127/4749/6495/7990/8116/9402），属点击暂停时机的自然误差；对比口径是同一真实帧，不受影响。

## 决定与边界

- 采用重建后的完整表（非 R46 原表）：理由见上「关键发现」；规则同源，数据修正。
- 默认开启、保留 `?hpwin=legacy` / `?hpwin=off` 回退；默认路径不写 `ST.hpDamage`（只在回退路径累计），因此不再有访问顺序依赖。
- 已知边界（沿用 R46 陈述，未新增）：行数据 hpDisplay 为四舍五入到 0.1 的值，而引擎比较用内部整数 HP；表基于当前行数据的 `trunc`，极端边界帧可能有 1 帧差异（本轮 6 锚点未出现差异，且自然暂停与 seek 同用该表，路径一致）。hp 变化前置条件、类型分支等未证项与 R46 相同。
- 未做：同帧全片遍历对比（时间盒内按计划只做 6 锚点）；原版实机/参考截图对照（R50 轮无 Windows 可用，且不属于本线默认口径）。

## 复现入口

- 生成候选：`scripts/apply_hpwin.mjs`（见脚本头注释）、`scripts/build_drops.mjs`。
- 验证：`scripts/verify_table.mjs`、`scripts/window_stats.mjs`。
- 行为探针：`scripts/probe_hpwin.mjs`、`scripts/analyze_probe.mjs`。
- E1b：`scripts/make_align_r50.mjs` → `scripts/align_r50.mjs` → `scripts/score_r50.py`（需 `.venv-mac/bin/python3`）。
- 门禁链：`scripts/run_after_align.sh`（锁内串行运行 probe/rules/smoke）。
- 锁：`work/r50/.chrome-lock`；本线运行结束后已释放。
