# R38-SP：精灵玩家色层与阴影层的原版规则替换（自测报告）

日期：2026-12-27
工作目录：`/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r38/sprites`
起点：`work/r37/merge2/snap`（与 `playback/game-ui/public` 的 app.js 逐字节一致，SHA256 `b4812c6d…`）
口径：`work/p1-spec/p1-sprites/SPEC-FINAL.md`（SP-17/19/21/29/31/35/36）与 `work/p1-spec/p1-color/SPEC-FINAL.md`（COL-05）
性质：只改网页候选副本的 `app.js`；未改 `public/`，未启动原版游戏，未提交 git。

## 1. 结论

**部分达成，建议作为候选内测，不建议直接晋升为正式版。**

- 已把玩家色层从"队伍色 RGB × 亮度 /128 的线性叠加（半分辨率蒙版、Canvas source-atop 混合）"换成按 `SpritesSLD_ps` pass 1 的队伍换色块逐像素公式（三点色带、蒙版插值、亮度因子、alpha 硬切），并改用内置 9×float4 队伍色表的正确键序（P1,P2,P3,P4,P8,P5,P6,P7）与蒙版原值 0..1 作为插值权重；层数据改取全分辨率原始 L 通道页（`assetpack/sprites/<slot>/atlas-mask.png`、`atlas-shadow.png`）。
- 已把阴影层从"1/4 分辨率、离线烘焙为黑色 RGBA（alpha=shadow/255）、直接叠加"换成"全分辨率取强度 s，按合成程序权重 `w = min(s, 0.375) × 2`，再按 g_ShadowColor 黑、g_ShadowStrength 1.0 做 `scene × (1−w)` 乘法暗化"（Canvas `multiply` + 因子图）。
- 主图 alpha 硬切（<0.5 丢弃）已在玩家合成路径中一并落实（SP-21）。
- 仍缺原版状态的项（meta 奇偶丢弃、地形属性光照、tint、颜色校正、damage 变暗、绘制混合/深度状态）保持未接入，并逐项列在 §3。这些项缺原版运行期读数前不得补。
- 回退开关：`?r38=0`（默认开）回到 R37-MERGE2 的旧近似；`?layers=off` / `?layers=main` 等原开关继续可用。

自测结论：语法检查通过；候选在无头 1920×1080 下正常启动、无异常、无控制台错误、无图片加载失败；三帧（0/300/900）截图与 `?r38=0` 有明显差异（差异 3.7%–4.4% 像素，符合"图层算法变化"），未出现白点/错位/缺图；元素级公式自测 13/13 通过。无原版截图对拍，因此不做"更像原版"的结论，只报规则与规范一致。

## 2. 相对 R37-MERGE2 的改动（仅 app.js，5 个 hunk）

候选：`cand/app.js`（SHA256 `0cecbe061e859f1a0ee2a864c1d233ccc47f59c4f8e8cea01745a2ddf32e3dd2`，349 KB 级；相对 public 仅此一个文件变化）；统一差异：`diff/app-r38.diff`（129 行）；打补丁脚本：`scripts/patch.py`（可重放到 merge2 快照）。

| 位置（cand/app.js 行） | 内容 | 规范依据 |
|---|---|---|
| 944–1013 | 新增 `R38_TEAM_INIT`、`r38TeamColour`、`r38TeamPixel`、`r38PlayerComposite`、`r38ShadowDraw` | SP-17 pass1 队伍块、SP-21、SP-36、SP-35 |
| 1054–1062 | `apLayerImagesFor`：`r38Exact` 时改用原始全分辨率页路径 `pg.player` / `pg.shadow`（app 元数据页字段），需求字段 `full:true` | SP-19、SP-31 的 1:1 屏幕尺寸表面口径 |
| 1758–1763 | 阴影绘制分支：`shadowImg && r38Exact && want.shadow.full` 走 `r38ShadowDraw`，否则保留旧路径 | SP-19/31、COL-05 |
| 1775–1782 | 玩家层绘制分支：`playerImg && r38Exact && want.player.full` 走逐像素合成分支；旧"source-atop 线性叠加"分支保留为 fallback | SP-17、SP-21 |
| 3992–3993 | URL 参数解析：`ST.r38Exact`（`?r38=0` 关；`?layers=off` 仍整层关闭） | 回退开关 |

## 3. 规则—实现对照表（逻辑一致性验收用）

| 规则 | 原版依据（规范） | 当前实现 | 状态 |
|---|---|---|---|
| 主图 alpha 硬切：<0.5 丢弃，≥0.5 置 1（A=1×v1.w，v1.w 此处取 1） | SP-21 / SP-17 ① | `r38PlayerComposite` 对每个像素 `d[j+3] < 128 → alpha=0`，否则后续 alpha=255；该硬切只在**有玩家层**的分支内执行，无玩家层的纯主图精灵仍走旧路径直接 drawImage（抽查 10、213 号精灵主图 alpha 已是 0/255 二值，无实际差异） | 逻辑一致（顶点透明度系数未接入，恒 1） |
| 队伍换色块仅在换色使能且蒙版 M>0 时执行 | SP-17 ② | `M = mask/255`；`M<=0` 时仅硬切 alpha、rgb 不变 | 一致（换色使能由是否选到 player 层表达） |
| `L = gTeamLuminance × (0.299R+0.587G+0.114B)`，默认 1.0 | SP-17 ②、SP-35 | `r38TeamPixel`：`L = 1*(0.299R+0.587G+0.114B)` | 一致（常量用构造默认） |
| `gTeamColorMode>0`：`t1 = a+M(0.5−a)`，`t2 = 0.5+M(a−0.5)`；a=1 | SP-17 ②、SP-35 | `t1 = 1 + M(0.5−1)`，`t2 = 0.5 + M(1−0.5)` | 一致 |
| 色带：L<t1 → `(L/t1)·T`，`fac=2·t2`；否则 `((1−L)/(1−t1))·(T−1)+1`，`fac=2·((2L−1)(0.5−t2)+t2)` | SP-17 ② | 同式，逐分量 | 一致（元素自测 13/13；灰 L=0.125/0.25/0.5/0.625/0.75/1 与 M=0.5 手算值吻合） |
| `rgb = M·shaded + (1−M)·(main·gTeamLuminance·fac)` | SP-17 ② | 同式，输出 clamp[0,1] 后 ×255 | 一致 |
| 队伍色用构造期内置 9×float4 表，键序 P1,P2,P3,P4,P8,P5,P6,P7,Gaia；运行期颜色编号 0..7=P1..P8 | SP-36、`evidence/round3/key-values.txt` | `R38_TEAM_INIT` 8 项，颜色编号 4=P8 橙 `[0.96,0.58,0.072]`，7=P7 灰 `[0.5,0.5,0.5]` | 一致（内置表口径；JSON `spritecolors.json` 是否覆盖未证 R3-U-02，不用） |
| 蒙版烘焙方式：M 是着色插值权重，不是 alpha | SP-17 ② | 蒙版原值 /255 作为 M，不再叠加 alpha | 一致 |
| 玩家层用全分辨率原始 L 页，与主图同一 1:1 像素网格 | SP-19 表面为同屏幕尺寸；SP-31 | `full:true`，子矩形 `(gx,gy,gw,gh)` 直接按源像素取，不缩放；shadow 同 | 一致于"原图 1:1"口径 |
| 阴影程序采样阴影层一通道强度 s，输出 (s,s,s,s) | SP-19 | 取 L 页像素 s=val/255 | 结构一致（写入端混合未解，U-B） |
| 合成：读阴影表面 alpha 夹到 0.375 再 ×2，`lerp(scene, scene×g_ShadowColor, w)`；g_ShadowColor 黑、g_ShadowStrength 1.0 | SP-31、COL-05 | `w=min(s,0.375)*2`，因子 `1−w`，Canvas `multiply` 乘到已绘场景 | 一致（g_ShadowStrength 是否在颜色校正开时乘入：本路径未接颜色校正，取 1.0 无影响） |
| 阴影是否施加由 meta alpha 奇偶 `round(a×32)` 决定（奇数丢弃） | SP-19、SP-31 | **未实现**：逐帧屏幕空间 meta 纹理不在网页管线（SP-29），无数据可用 | 待补（未证边界） |
| 地形属性光照（模式≥2 乘 `1−0.05·saturate(b+0.25)²`；模式=1 乘 0.5） | SP-17 ③ | **未实现**：无地形属性顶点输入 | 待补 |
| 着色 tint（索引≥1，混合系数含正弦脉动） | SP-17 ④ | **未实现**：无着色索引/时间常量接入 | 待补 |
| 颜色校正（乘积地形色调） | SP-17 ⑤ | 由 R33 合成后处理链另管；本 R38 玩家合成内不重复施加 | 不在本轮范围 |
| 受损变暗（damage 层，强度>0，按三通道权重 clamp 0.65） | SP-13 / SP-17 ⑥ | **未实现**：damage 层未接入（照旧） | 待补 |
| 顶点透明度系数、描边 pass 2、绘制混合/深度状态 | SP-15/18、U-A | 未接入（照旧）；主图混合仍为 Canvas source-over | 待补 |

## 4. 未证边界（不得在正式版以试值补齐）

1. **U-A / U-B**：三 pass 的混合因子、深度写入，阴影写入 A8 表面的混合方式——原版运行期未读。当前"源 alpha 与源色同为 s"的乘法暗化只是按 SP-31 合成端公式的等价表达，写入端是否正确未知。
2. **meta 奇偶丢弃**：SP-29 证明 metadata 是每帧重建的屏幕空间缓冲、不是 SLD 图层；网页没有该纹理，本实现不做奇偶丢弃（会与原版在"闪烁/错帧"帧上有差异）。
3. **运行期是否改写** `gTeamLuminance`、`gTeamColorMode`、`gTeamColorColor` 常量（R3-U-01）：仅用构造默认。
4. **JSON `spritecolors.json` 是否覆盖内置表、色盲变体如何选择**（R3-U-02）：用内置表。
5. **地形属性、tint、damage 输入**：网页管线不提供，属待补；不得用近似值代替。
6. `unitTexScale` 等缩放常量（U-04）：本实现按主图 cell 与图层页 1:1 原始像素取，不涉及缩放常量。

## 5. 表现差异清单（归入第二步精确对比）

- 开启（`?r38=1`，默认）与关闭（`?r38=0`）截图：f0 差异 3.79% 像素、f300 3.70%、f900 4.41%（meanAbs≈29）；差异集中在世界区（建筑/单位）与底部小地图、HUD 边缘少量像素——属预期：玩家层颜色由线性叠加变为三点色带，阴影由 1/4 分辨率黑 alpha 变为全分辨率乘法暗化。
- 与 R37-MERGE2 相比，`?r38=1` 的可视差异：玩家色带更接近"暗部偏暗、亮部偏亮"的三点色带；阴影更细（1:1 分辨率）且不再带旧 1/4 采样锯齿。
- 未做原版截图对拍：本任务禁止启动游戏。像素评分只用于定位差异，不作为逻辑验收门槛。
- 内存：全分辨率 L 页进入统一素材预算（默认 48 MB），大页占用提高，出现若干页面被调度器跳过的情形（f0 skipped 2/26、f300 skipped 6/33、f900 skipped 2/31；关闭时 f0 0、f300 2、f900 0）。跳过页面意味着该页精灵在那一帧按旧逻辑"加载中→不画"，属调度预算表现，不是图层公式回归；可通过 `?apmb=96` 全量加载（验证 f0/f300/f900 skipped 0，画面与默认预算差 0.10%–0.25% 像素）。是否把全分辨率页的预算上调留给 Lead/合并阶段决定。
- 性能：10 秒播放抽样（无头 Chrome、同一台机器）开：renderMsAvg 64.8 ms（1x 播 183 帧/10s），关：61.9 ms（198 帧/10s）；此前一次冷启动开 89.9 ms/93 帧、关 117.8 ms/20 帧——方差大，不足以作为性能结论。CPU 逐像素循环（每像素 2 次 getImageData + 浮点运算）是额外开销，建议后续改为 ImageData 直算或 WebGL 实现再评估。

## 6. 自测记录与产物

- 语法：`node --check cand/app.js` 通过。
- 元素级公式：`scripts/test-formula.mjs` → `results/formula-test.json`（13/13 通过：P1 蓝 M=1 灰阶各档、P1 红/蓝分量、M=.5 L=.2、M=0 硬切）。
- 图层数据校验：`scripts/verify-layers.py` → `results/verify-layers.json`：app 元数据 368 个精灵全部为单页；248 个有 player 层，全部存在且为 8-bit 灰度、尺寸与页宽高一致；120 个无 player 层（其 raw 帧 2646 帧中 team 位均为 0、shadow 位均为 2646）——即无玩家色的纯场景精灵仅取阴影。
- 浏览器冒烟：`scripts/smoke.mjs`（无头 CDP、1920×1080、`--tag on/off`）→ `results/smoke-on.json` / `smoke-off.json`；`shots/on/on-f{0,300,900}.png`、`shots/off/off-f{0,300,900}.png`；日志 `logs/smoke-on.log` / `smoke-off.log`。
  - on：f0 calls 28/shadow 480；f300 calls 50/shadow 811；f900 calls 90/shadow 1156。失败图片 0、异常 0、控制台错误无。
  - off：calls 0（新分支全部关闭，走旧路径）。
- 像素差异：`scripts/diffpng.mjs` → `results/diff-f{0,300,900}.json`；`scripts/diffregions.mjs` 分区统计。
- 预算对照：`results/smoke-on96.json`、`results/diff-budget-f*.json`。
- 播放抽样：`scripts/perf.mjs` → `results/perf-{on,on2,off,off2}.json`。
- 清理：`tmp/`（约 190 MB 浏览器 profile）与 `/tmp/r38-*.png` 已删，记录在 `work/CLEANUP-LOG.md`。

## 7. 下一步建议

1. 合并阶段清点本候选（仅 app.js 1 文件 + 129 行 diff），决定是否把 `?r38=1` 设为默认并入主干；若并入，把 §4 待补项挂到对应规范编号下。
2. 由 Lead 安排原版运行期取证（U-A/U-B、meta 奇偶）后，再补阴影写入端与 meta 丢弃规则；在此之前保持当前实现并标"待补"。
3. 性能与内存：评估全分辨率 L 页的预算占用是否需单独口径（不改默认 48 MB 的前提下，或分桶/按页计费方式调整）；CPU 逐像素合成可在第二轮优化为整块计算或 WebGL。
