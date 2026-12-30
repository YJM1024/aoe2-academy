# R46-HUD-RESIDUAL 报告（界面残留缺口）

## 1. 范围与结果总览

本轮在交付时限内收敛到一个已闭合的残留缺口 HUD-F-09-06（回放速度倍率），其余条目未取得新依据。产物均在 `work/r46/hud-residual/`；`public/` 未改；未占用 `.chrome-lock`，未启动浏览器。

| 条目 | 本轮结论 |
|---|---|
| HUD-F-09-06 速度倍率 | **已闭合，出候选（默认关）** |
| HUD-F-02-03 Workers/Idle 计数 | 无新依据；*见 §4* |
| HUD-F-03-02 观战图标 | 无时间取证 |
| HUD-F-07-03/05/07 玩家列表 | 无时间取证 |
| HUD-F-08-04 四张统计表 | 无时间取证 |
| HUD-F-08-10 命令面板坐标语义 | 未取新依据（R45 已证部分保留） |
| MEN-18 时间表页 | 无时间取证 |

## 2. HUD-F-09-06 速度倍率——已闭合

### 2.1 引擎规则（字节级依据）

速度索引是回放对象 `+0x7c` 字段（对象由 0x102d0e564 单例取回）。四个 ReplayButtons 按钮的写入点：

- Slow（Help 300110）：0x1032fd89c 取对象后在 0x1032fd8f0 `str wzr,[x0,#0x7c]` → 索引 0。
- Normal（Help 300111）：0x1032fd8a0 `mov w8,#1`，经 0x1032fe2a4 存回 → 索引 1。
- Fast（Help 300112）：0x1032fde1c `mov w8,#2`，经 0x1032fe2a4 存回 → 索引 2。
- Faster（Help 300113）：0x1032fe2a0 `mov w8,#3`，经 0x1032fe2a4 存回 → 索引 3。

倍率分派位于 0x1032bff5c，索引读 0x1032c00fc；分支（`logs/speed-rate-switch.txt`）：

| idx | 指令 | 倍率 |
|---|---|---|
| 0 | `fmov s8,#0.5`（0x1032c00cc） | 0.5 |
| 1 | `fmov s8,#1.0`（0x1032c0158） | 1.0 |
| 2 | `fmov s8,#4.0`（0x1032c0114） | 4.0 |
| 3 | `ldrb w8,[0x105601de1]; cmp; fcsel s0(8.0), s1(16.0), ne`（0x1032c012c–0x1032c0140） | 8.0；该字节非 0 时 16.0 |

字节 0x105601de1 初始化清零（0x102a0e630 `strb wzr,[x11,#0xde1]`），对应选项字符串 FASTREPLAY「Super fast replays during extra fast speed」。因此链接的默认倍率依次映射为 Slow 0.5×、Normal 1×、Fast 4×、Faster 8×；16× 仅在选项打开时可用。

旁证：0x102d01408 递增 `if(idx<2) idx=2; idx+=1`，0x102d01424 递减下限 0；0x103553a20 对 index<4 返回 0xc2+idx（四档帮助 ID）；commandpanel.json 四个按钮的 HotKey REPLAY_SPEED_SLOW/DEFAULT/FAST/FASTER 与 StateMaterials 一一对应。索引 <5 的无效值返回帮助 ID 195。

### 2.2 与现行实现的差异

`public/app.js`：`speedAllowed(v)` 仅在 `?speedfit=1` 时接受 [0.5,1,2,4,8]，默认只接受 1；旧对照槽位 `SPEED_SLOT_FIT={slow:0.5, fast:2, faster:8}` 与原版 Fast=4× 不符。默认路径下三档速度按钮不生效。

### 2.3 候选

`cand/speedmap/app.js`（+ 原样 index.html），由 `scripts/make-cand.mjs` 从 public 复制生成，仅改三处：新增 `SPEEDMAP` 开关（`?speedmap=1`）与 `SPEED_SLOT_ENGINE={slow:0.5,normal:1,fast:4,faster:8}`；`speedAllowed` 在 SPEEDMAP 下只允许四档；`btnSpeed` 在 SPEEDMAP 下按 slot 返回引擎倍率。默认 URL 行为逐字保持原样，旧 `?speedfit=1` 对照集不变。单独的纯函数与单测：`cand/speed-map.js`、`cand/speed-map.test.mjs`、`cand/speedmap/test-speedmap.mjs`。

### 2.4 自测

- `node --check cand/speedmap/app.js` 通过。
- `node cand/speedmap/test-speedmap.mjs`：默认 URL 行为不变、`?speedmap=1` 得 [0.5,1,4,8]、`?speedfit=1` 仍为旧集、7 个取值检查通过（`results/speedmap-test.txt`）。
- `node cand/speed-map.test.mjs` 8 条断言通过（`results/speed-map-test.txt`）。
- **未做**：headless 页面级运行与截图对照（时间不足）；未验证 4×/8× 下逐帧节奏与结束行为。

### 2.5 回退与影响

默认关，无任何行为变化；启用仅换倍率数值与按钮可用设定。无内存/性能影响证据变化（仅常量）。建议：并入候选但默认关；由测试线补页面级自测后再决定默认。

## 3. 未闭合条目（边界）

- HUD-F-08-10：仍缺 xopen/xclosed 的屏幕原点、Clipped 裁剪语义、BackgroundRight userstate 切换的写入点；无新依据。
- HUD-F-02-03：仍缺每帧 Workers/Idle 数量的数据来源（MIR 帧数据不存在）；无新依据。
- 其余 03-02、07-03/05/07、08-04、MEN-18：时间不足未取证，维持 R45 台账口径（ABSENT/UNPROVEN）。下一步方向：03-02 查 minimap 观战按钮 help/材质；07-03/05/07 追 0x103636160 行高与记录数组字段；08-04 取 commandpanel.json StatTablesAnchor 四表锚点与行字段；MEN-18 取时间表控件定义。

## 4. 产物清单

- `REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`
- `results/speed-facts.json`、`results/speed-map-test.txt`、`results/speedmap-test.txt`
- `logs/disasm-1032bff5c.txt`、`logs/speed-rate-switch.txt`、`logs/speed-rate-entry.txt`、`logs/speed-incdec-verified.txt`、`logs/speed-idx3-write.txt`、`logs/disasm-1032de35c.txt`
- `cand/speed-map.js`、`cand/speed-map.test.mjs`、`cand/speedmap/{app.js,index.html,test-speedmap.mjs}`、`scripts/make-cand.mjs`
