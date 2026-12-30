# R52 hpraw：血条整数血量修正（纯静态收尾，候选已弃用、未晋升）

状态：2026-12-29 04:59 用户指令后本线停止推进 —— 候选代码保留在 `cand/` 仅作历史记录，**不进入 public、不晋升、不写账本、未启动浏览器/服务器、未做任何实测**。静态规则结论已整理为规范条目候选 `SPEC-ENTRY-hp-int.md`，交规范总册。基线：public/app.js = 2ec6dd0a…（426,255 B）、server.mjs = a235339d…（20,465 B），收工时 sha 未变。

## 1. 结论

原版世界血条用的是**向零截断的整数血量**；现行实现先在数据服务把血量四舍五入到 0.1，再直接拿这个小数去算比例，最后又把填充像素四舍五入。两处偏离里，“0.1 取整”是本轮可离线证实、可离线复算的一处；按原版规则复算，R50 记录的两条争议血条（07-3929、08-3940）像素数由 8/9 回到参考的 7/8。本轮没有做浏览器 A/B，也没有全量重拍，因此不给出任何 A7 hp_bar 分值变化结论。

## 2. 原版规则（静态依据）

反汇编副本 `evidence/orig_HealthBarDraw_1030cae38.asm`、`evidence/orig_SubmitStatusBar_1029145c4.asm`（与 `work/r39/overlays-evidence/evidence/` 同源）。

| 规则 | 原版指令 | 含义 |
|---|---|---|
| 整数 HP | HealthBarDraw 0x1030caed8 `fcvtzs w22, s0`、0x1030caeec `fcvtzs w12, s0`；另一分支 0x1030caf98 / 0x1030cafa4；0x1030cafac `stp w13, w12, [sp, #0x10]` | 浮点血量 → 32 位整数，**向零截断**（不是四舍五入，更不是先舍入到 0.1） |
| 不绘制门 | 0x1030cb188 `cmp w23, #1` / 0x1030cb18c `b.lt`；最大血量 0x1030cb2f0 `cmp w25, #1` | 整数 HP < 1 或整数 MaxHP < 1 不画 |
| 比例 | 0x1030cb420 `ldp w9, w8, [sp, #0x10]` → 0x1030cb424 `ucvtf s0, w9` → 0x1030cb428 `ucvtf s1, w8` → 0x1030cb42c `fdiv s13, s0, s1` | ratio = 无符号整数 HP ÷ 无符号整数 MaxHP |
| 填充几何 | SubmitStatusBar 0x1029145c4（asm 第 18–25 行）：`fadd s0,s6,s4`；`fmadd s2,s4,-2,s7`；`fmul s2,s5,s2`；`fadd s2,s0,s2` → 右界 = 2(x+b) + ratio·(2w−4b) | 连续浮点右界，不是整像素取整；像素由光栅化决定 |
| 逐帧状态 | 0x1030cb150 `str w23,[x19,#0x250]`；0x1030cb148 `add w8,w0,#0xbb8`；0x1030cb14c `str w8,[x19,#0x254]`；0x1030cb168 `cmp w0,w8` / 0x1030cb16c | lastHp 存整数 HP；严格下降 → expiry = 时钟 + 3000 ms；显示窗口用同一整数 |

## 3. 现行实现的偏离点（逐处）

数据服务 `server.mjs`（a235339d…）：
- L118 `if (x.hpDisplay !== null && x.hpDisplay !== undefined) row.hp = Math.round(x.hpDisplay * 10) / 10;` —— 唯一的服务端取整；`hpDisplay` 是原始 f32，`Row` 里本来有，行输出时只有 `hp`、`mh`。

渲染 `public/app.js`（2ec6dd0a…）：
- L1888–L1927 `hpBarSpec`：L1892 门 `Number.isFinite(r.hp) && r.mh >= 1 && r.hp >= 1`；L1926 `ratio: r.hp / r.mh` —— 都读 0.1 舍入后的 `r.hp`，且不做 `trunc`（原版是 `fcvtzs` 整数）。
- L1963–L1966 `drawHpBars` 旧累计窗口：`st.last = r.hp`（默认路径自 R50 起改读 `hp-window-drops.json`；仅 `?hpwin=legacy|off` 生效）。
- L1977 `const fill = Math.max(0, Math.min(fillW, Math.round(fillW * ratio)));` —— 又把连续右界取整（R50 已判偏离，本轮未改）。
- 仍读 `r.hp` 的其它面板（**保持不动**，属显示/计分，不是世界血条）：L568、L572、L580（FLM 受损阈值）；L2984–L2985（选中卡文字）；L3007/L3018（选中卡血条）；L3203–L3208（旧选中面板）；L3484–L3501（详情面板）；L5244（自测）。这些统一读服务端 `r.hp`，不在本次改动范围。

## 4. 候选（历史记录，已弃用）

目录 `work/r52/hpraw/cand/`；均与 public 基线分离，未写入 public。

- `cand/server.mjs`：sha256 `576fbb340e6e1fb5f0384bddfd351fe4cb10751385c9878d969c984247f5f652`（20,818 B）
  - `compactRow(index, x, withRawHp)` 增第三参，`withRawHp` 真时加 `row.hpRaw = x.hpDisplay`，`row.hp` 不变；`framePayload(f, withRawHp)`；路由 `get('hpraw') === '1'` 才开。无参数时输出与基线逐字节相同。
- `cand/app.js`：sha256 `00e1263583578a289db3a42aa6a1cbc6b295038ea9cfd2c9ea513bbf6557ec1d`（427,360 B）
  - L1821 `HPRAW_PARAM = new URLSearchParams(location.search).get('hpraw') === '1'`（默认关，死代码）
  - L1899、L1973 `const hpHp = HPRAW_PARAM && Number.isFinite(r.hpRaw) ? Math.trunc(r.hpRaw) : r.hp;`（分别用于 `hpBarSpec` 门与比例、旧累计窗口的 last/expiry）
  - L1934 `hp: hpHp, ... ratio: hpHp / r.mh`
  - L3527 `ensureFrame` 请求 `/api/frame?i=${f}${HPRAW_PARAM ? '&hpraw=1' : ''}`
  - 回退开关：URL 不带 `hpraw=1`（或 `?hpraw=0`）即完全走旧路径；开关只影响服务端附加字段与 `hpBarSpec`/旧累计窗口读哪个值。
- 差分：`cand/app.diff`（5 hunk，+18/−7 行）、`cand/server.diff`（3 hunk，+7/−5 行）；sha `3713e7a7…`、`3f8df4ff…`。
- 注意：候选只把“取整→截断”一项按原版做了；`Math.round` 填充像素与连续右界（SubmitStatusBar）仍保留，不算完全接上规则 HPRAW-01 的第三项。

## 5. 离线验证读数（全部无需浏览器）

1. 语法：`node --check cand/app.js`、`node --check cand/server.mjs` 均通过。
2. 规则单测（`scripts/test_hpraw_rules.mjs`，vm 装载候选 `compactRow` 与 `HP_R30…hpBarColor` 段 + 真实行）：**21/21 PASS**（`results/unit-hpraw-rules.json` / `.txt`）
   - 默认 `withRawHp` 缺省/false 的行无 `hpRaw` 且与基线一致；`hpraw=1` 仅多 `hpRaw === hpDisplay`、`hp` 与键序不变；`hpDisplay` 为 null 时不加 `hpRaw`。
   - `?hpraw=1` 时 `hpBarSpec` 的 hp/ratio 用 `trunc(raw)`（12.5→12, 13.75→13）；无 flag 保持 12.5/13.8。
   - 门：raw 0.97 旧快要画（1≥1）而新门不画（trunc=0）。
   - 真实行 2338/3929：8→7 px；2375/3940：9→8 px（按 `Math.round(28·ratio)` 复算）。
3. 行载荷对照（`scripts/compare_payload.mjs`，22 帧 = 18 个 R45 锚点 + R51 8 帧去重，88,540 行）：无参输出与未打补丁 `compactRow` **逐字节一致**（12,122,780 B）；带 `hpraw=1` 只在原行加 `hpRaw` 且值等于源 f32，22 帧 13,101,805 B（+979,025 B，约 +8.1%）。`results/payload-compare.json`。
4. 全片扫描（`scripts/scan_hpraw.mjs`，9,487 帧、36,650,584 行，`results/scan-hpraw.json`）：
   - 有 hpDisplay 且 maxHp 的行 36,643,190；maxHp 非整数 0 条；raw f32 非整数 755,322 条；`round(raw*10)/10 !== raw` 639,545 条。
   - 两种整数 HP（trunc(raw) vs trunc(round)）不同 19,264 行 / 854 实体；门（≥1）差异 0 行。
   - 现行 `round(28·rounded/mh)` vs 候选 `round(28·trunc(raw)/mh)`：不同 128,124 行 / 1,011 实体 / 8,113 帧；分解：**双方都截断、只由 0.1 舍入造成的 3,790 行 / 124 实体**；其余 124,334 行是现行未做 `fcvtzs` 截断造成（与 0.1 取整无关，属另一个偏离）。
   - 18 个 R45 锚点帧：整数 HP 不同条/帧 1,425:1、1,463:1、1,546:1、1,666:1、1,751:0、1,901:4、2,338:2、2,375:3、6,306:1、6,323:1、6,469:2、6,502:2、6,527:0、6,567:3、6,594:2、6,618:3、6,622:3、7,413:3（合计 33 行）；按现行 round 规则复算的填充像素差条/帧 1,425:1、1,546:1、1,666:1、2,338:4、2,375:5、6,306:21、6,323:27、6,469:21、6,502:17、6,527:18、6,567:23、6,594:23、6,618:20、6,622:20、7,413:30（合计 232 行）——多数来自未截断，不是取整。6,567 帧的 3 条取整差：id 3758（34.999996→35，25→24 px）、4786（28.987→29，12→11）、4886（38.99995→39，17→16）；6,502 帧 id 10510（36.99997→37，26→25）。
5. R50 clean 条再核（`scripts/compare_r50_clean.mjs`→`results/r50-clean-recheck.json`）：R50 的 `fill_rule_compare.json` 被日志行污染，可解析出 37 条、`clean:true` 24 条（R50 汇总写 26，按文件实际 24）。用 R50 记录的 `ref_run` 离线复算：**候选（trunc raw + round）命中 23/24，现行命中 21/24，raw 不截断命中 21/24**；差的两条是 07-3929（raw 12.5/mh 45：现行 8→候选 7，参考 7）与 08-3940（raw 13.75/mh 45：9→8，参考 8）。余下 1 条（04-3914 ref_run 0 而任何规则 6）仍为 R50 已知的遮挡/特殊显示差异，不归本次。

## 6. 对指标的影响（可证伪的小结论，未实测）

- 只影响默认开启但需 `hpraw=1` 才会走的世界血条比值与旧累计窗口；按条数，R45 18 锚点里受 0.1 舍入影响填充像素的仅 6,502/6,567/6,594/6,618/6,622 等帧、每条 1 px 级别，预计 A7 `hp_bar` 子项会有小幅变化，但**没有重拍就不宣称任何分值**。其余 HUD/世界/音频指标应不变（`r.hp` 未被改）。
- 受影响实体清单：全片 854 个实体整数 HP 不同、1,011 个实体填充像素不同（都在 `results/scan-hpraw.json` 的 `entitySets.sample` 与 `anchorDiffs`，`anchorDiffs` 232 条）。
- 可证伪断言（待将来有实测时检验）：打开 `?hpraw=1` 后，07-3929 的填充像素由 8→7、08-3940 由 9→8；关闭时与基线逐字节一致。

## 7. 决策与收尾

- 04:33 用户指令：先不做实测；本线改为纯静态，不晋升。
- 04:59 用户指令：只保留规范任务，开发候选线停止；本线不推进、不写 public、不写账本/任务树；静态规则结论交规范条目 `SPEC-ENTRY-hp-int.md`。
- 未启动任何浏览器/服务器；未创建 profile；无临时文件；`work/r52/.chrome-lock` 未创建（全程未用）。

## 8. 产物

- `SPEC-ENTRY-hp-int.md`：规范条目候选（HPRAW-01 原版规则、HPRAW-02 现行偏离、离线证据）。
- `REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`。
- `cand/`：`app.js`、`server.mjs`、`app.diff`、`server.diff`（历史记录，已弃用）。
- `scripts/`：`scan_hpraw.mjs`、`test_hpraw_rules.mjs`、`compare_payload.mjs`、`compare_r50_clean.mjs`。
- `results/`：`scan-hpraw.json`、`unit-hpraw-rules.json/.txt`、`payload-compare.json`、`r50-clean-recheck.json`、`hashes.txt`。
- `logs/`：三个空 stderr。
- `evidence/`：HealthBarDraw / SubmitStatusBar 反汇编副本。
