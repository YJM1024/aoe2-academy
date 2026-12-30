# R42-sprites 报告：精灵主通道收口（SP-17 / 19 / 21 / 31，含 SP-16 / 36）

日期：2026-12-28。工作目录：`playback/game-ui/work/r42/sprites/`。
基线：`playback/game-ui/public/`（app.js `d5f8f71f…`、index.html `ecaba693…`、app.css `868f40f1…`，未改动）。
候选：`cand/`（只改 `app.js`，与 `snap-base/app.js` 的差异 36 行，见 `results/app.js.patch`；`snap-base/` 为公开版本逐字节副本）。
候选 app.js sha256 `e7d0f5ad4b560e25c912562d9fb9c08b95aadade0fcb062fe0089cada746097d`。
开关：新增 `?r42alpha=0` 回退到 R38 行为；缺省开启（候选默认）。
规范与证据：`work/p1-spec/p1-sprites/evidence/shader/SpritesSLD_ps.asm`（pass0/1/2、tint、CC、damage 块）、`evidence/round3/key-values.txt`、`evidence/round3/third-round-disassembly.txt`（`setter-color-blend 0x10295806c-0x1029581b4`、`color-table-init 0x102903750`）。

## 1. 逐条核对结论

| 规则 | 台账（r41） | 本轮核对结果 | 本轮动作 |
|---|---|---|---|
| SP-36 | PARTIAL | 内置 9×float4 描边色表在 `G+0x210`（表 `0x1046144e0`，键序 P1,P2,P3,P4,P8,P5,P6,P7,Gaia）有完整数值；运行时把它们整体上传到 `g_spriteOutlineColors`。队伍色每次绘制前由 setter 重写：`.w = 0.299r+0.587g+0.114b`，再整表上传 `g_spriteTeamColors`。 | **候选加入描边色表** `R42_OUTLINE_INIT` + `r42OutlineColour(cid)`（尚未被任何绘制读取，为 SP-18 备用）；**队伍色 alpha 槽按公式逐项算出**并进入队伍换色。 |
| SP-17 | PARTIAL | 引擎队伍换色段 `cb0[9+idx].w` 取的是 setter 写入的亮度值，不是 JSON 里的 1.0。R38 用 `a=1` 与引擎不符：`mode=1` 下 `t1=a+M(0.5−a)`、`t2=0.5+M(a−0.5)`，`a` 改变暗部拉伸阈值与亮部系数。probe 数值见 §2。tint / 颜色校正 / damage 三段仍缺输入，未并入。 | **候选把 `a` 换成 `r42TeamAlpha(T)`**，`gl=1, mode=1` 不变（两项默认值来自构造器初值，运行时重写点未找到，保持）。 |
| SP-19 / SP-31 | PARTIAL | 两个着色程序都以 `round(meta.w×32)` 奇偶丢弃像素；`meta.w` 来自逐帧元数据纹理，网页侧没有该表面（SP-29 ABSENT），无法求值。CC 对 `g_ShadowStrength` 的门控：CC 开、强度 1.0 时 `w=r4×1` 与现行 `w=clamp(s,0,0.375)×2` 一致；CC 关时引擎令阴影色置零、效果消失，网页的阴影乘性暗化不随 `?colorlight=0` 关闭。 | 逻辑主体已由 R38 实现（`r38ShadowCrop/r38ShadowDraw`），本轮**未新增**：无输入可用。阴影不随 CC 开关门控记为边界（见 §4）。 |
| SP-21 | PARTIAL | 主图 alpha 硬切 `<0.5` 丢弃、`≥0.5` 置 1：精确玩家合成路径 `r38PlayerComposite` 已有（`<128` 置 0、其余 255）。lite / 回退路径直接 drawImage。对全部 lite 主图页做全像素 alpha 扫描：`assetpack-lite/pages` 2905 页、`renderpack/decay-lite-tight/pages` 171 页、`renderpack/decay-lite/pages` 374 页，**非 0/255 的 alpha 像素为 0**。 | 扫描结果证明：二值 alpha 页直接绘制与 `≥0.5` 硬切结果逐像素相同，SP-21 在 lite 路径**等价成立**，无需改代码（`results/r42-alpha-scan.json`、`scripts/scan_alpha.mjs`）。回退 `?r38=0` 保持旧近似。 |
| SP-13 | ABSENT | 原始素材包 `playback/assetpack/sprites/<slot>/atlas-damage.png` 存在（258/262 个带层的槽位），但网页所用 `game-ui/data/assetpack/sprite-*.json` 的 368 个页面**无一携带 damage 图层字段**；逐帧 mask 的 bit8 标记有 304 帧。伤害强度顶点输入（`v2.x`）的来源未证（R38 U-C）。 | 不改：没有数据通道且强度来源未证；不造参数。 |
| SP-18 | ABSENT | 描边 pass2 需要顶点 `v1.y` 描边色索引、方向码 `meta.w` 两位、以及 `g_viewSizes.w` 的语义（U-03）；三者都没有输入或未证。 | 只落描边色表数据（上表 SP-36），不做绘制。 |
| SP-16 | PARTIAL | 见 SP-36：两组各 9 个 float 色，构造期写入 `G+0x180/G+0x210`，每帧前 setter 重算队伍表 alpha 并整表上传。 | 两组表与上传口径的**数值与公式**进入候选（静态表 8 项 + 取 Gaia 的默认白）；没有 GPU 常量层，仍由 JS 每像素计算。 |

## 2. 改动内容（`cand/app.js`，仅此一处）

依据 `setter-color-blend`（`0x10295806c`–`0x1029581b0`）：
- `fmul s1, s1, s2`（`s2=0.587`）→ `fmadd s0, s0, s3(0.299), s1` → `fmadd s0, s1, s4(0.114), s0` → `str s0, [x24, #0x18c+16i]`；循环 9 项，随后 `ldr x1,[x28,#0xd8]`（队伍常量句柄）`mov w3,#9` 上传；再 `#0xe8` 上传描边表。
- 着色程序 `SpritesSLD_ps` 队伍块：`add r3.z, -0.500000f, cb0[9+r0.w].w`（`t1`）、`add r3.z, 0.500000f, -cb0[9+r0.w].w`（`a−0.5`）→ 证明 `.w` 即 `a`。

候选代码：
1. `R42_OUTLINE_INIT`（8 个 colorId 项：P1 [0,0,1]、P2 [1,0,0]、P3 [0.016,0.647,0.078]、P4 [0.843,0.843,0.118]、P5 [0.494,0.949,0.882]、P6 [0.588,0.059,0.98]、P7 [0.388,0.404,0.439]、P8 [1,0.588,0.02]；越界取 [1,1,1] 即 Gaia 白）+ `r42OutlineColour(cid)`。
2. `r42TeamAlpha(T) = 0.299*T[0]+0.587*T[1]+0.114*T[2]`；`r42TeamAlphaOn()` 读 `?r42alpha`（`0/false/off/no` 关，缺省开）。
3. `r38TeamPixel` 中 `const a = r42TeamAlphaOn() ? r42TeamAlpha(T) : 1`。
4. `window.__R42__` 只读诊断句柄（自测用）。

八支队伍内置表的亮度槽：cid0 蓝 0.1140、cid1 红 0.3649、cid2 绿 0.4141、cid3 黄 0.7705、cid4 青 0.7682、cid5 紫 0.3473、cid6 灰 0.5000、cid7 橙 0.6357。

probe 示例（`results/r42-capture-18.json` → `variantsRun.cand.probe`，R/G/B/M/cid → 新/旧）：
- 蓝、M=0.5：新（0,0,0.493）旧（0,0,0.826）；
- 红、R=G=B=0.5、M=0.5：新（0.716,0.317,0.317）旧（0.708,0.406,0.406）；
- 绿、R=G=B=0.9、M=0.25：新（0.877,0.904,0.881）旧（0.767,0.891,0.786）；
- 满蒙版或纯白/纯黑极值处新旧相同（M=1 不依赖 a；M=0 不进入换色段）。

## 3. 自测结果

1. 语法：`node --check cand/app.js` 通过。
2. 确定性：同一候选连续两次抓 hd-01、hd-09，逐像素差为 0（`results/r42-repeat.json`）。
3. 回退：`?r42alpha=0` 抓 hd-01、hd-09，与基线逐像素差为 0（`results/r42-diff-off.json`）。
4. 十八帧 A/B（`shots/base/base-hd-NN.png` 对 `shots/on18/cand-hd-NN.png`，帧号 1425…7413）：18 对全部读出差异，改动像素占全屏 0.23%–1.06%，最大通道差 38–52（8 位），平均最大通道差 4.2–13.4；差异都落在世界画面内的单位/建筑队伍色像素（第 9 帧画面下沿 1020–1077 行、横向 1152–1508 共 193 个像素在内，取样颜色与红色队伍换色的公式结果一致；该处两侧仍是场景画面，不是 HUD 或小地图）。无异常、无控制台错误、无 4xx/5xx（`results/r42-capture-18.json`、`r42-capture-base18.json`）。每帧 `r38Calls` 8–78、合成像素 0.4–4.3 M，计数与基线逐帧一致（该改动是每像素算术，无新增绘制、无新增内存分配）。
5. alpha 扫描：见 §1 SP-21。

说明：以上为自测与候选间对照，未启动原版游戏、未做像素评分门槛判定（按规则不做门槛）。A/B 差异只用于确认改动按公式生效、未波及其他像素。

## 4. 未证边界（不得进入正式版前必须保留的说明）

- `gTeamLuminance=1.0`、`gTeamColorMode=1` 取构造器初值（`+0x178`、`+0x17c`）；两处在运行期有无重写点未找到。
- 最终采用内置表还是 `spritecolors.json` 未解（R3-U-02）；本候选沿用 R38 的内置表口径。
- tint 段：`g_spriteTintColors[8]` 运行时值未知；顶点 `v1.z`（tint 索引）不来自当前数据；时间项 `sin(g_timeMillis*0.0025)+0.9` 的结构已证，数值不可用。
- 颜色校正段：`g_terrainTintColor` 来源未知；CC 总开关与地面属性通道（`v6.w`）的输入不存在。
- damage：无图层数据字段、无强度输入，`clamp(0.65)` 权重无法求值。
- 描边 pass2：三要素缺两样（方向码与 `g_viewSizes.w` 语义未证）。
- 阴影：奇偶丢弃缺逐帧元数据；CC 关时阴影应消失未实现（网页阴影不随 `?colorlight=0` 关闭）。
- 回退 `?r38=0` 仍是旧近似式（未改）。

## 5. 开关、性能、内存、建议

- 开关：`?r42alpha=0`（或 false/off/no）恢复 R38；候选缺省开启。
- 性能/内存：只改了 `r38TeamPixel` 的三个常数（a）与新增一个常量表、两个纯函数；未增画布、未增缓存、未增请求。基准计时未单独做，变化可忽略。
- 建议：**可并入候选；默认开启**。改动依据明确（引擎 setter 指令 + 着色程序读同一槽位），有逐字节回退与 18 帧自测，无新输入假设。
- 后续获取方式：`g_spriteTintColors`/`gTeamLuminance` 等运行时常量需一次 GPU 帧捕获（RenderDoc/API hook）或游戏内 hook；damage 层需把 `atlas-damage.png` 接入网页数据（与 r42-terrain/compose 的资产管线分开处理）；meta 纹理需实现 SP-29。

## 6. 文件清单

- `cand/`（app.js / index.html / app.css），`snap-base/`（同三者，基线副本）。
- `scripts/capture_r42.mjs`（A/B 抓图 + probe）、`diff_r42.mjs`（纯 node PNG 解码与逐像素比对）、`scan_alpha.mjs`（lite 主图 alpha 扫描）、`r30_lib.mjs` / `transport.mjs`（r41 抓图库副本，仅 GATE 目录随位置变化）。
- `shots/base`（18）、`shots/on18`（18）、`shots/on`（3：hd-01/04/09）、`shots/off`（2：hd-01/09）。
- `results/`：`r42-capture-18.json`、`r42-capture-base18.json`、`r42-capture-ab.json`、`r42-capture-off.json`、`r42-capture-cand-repeat.json`、`r42-probe-cand.json`、`r42-diff-18.json`、`r42-diff.json`、`r42-diff-off.json`、`r42-repeat.json`、`r42-alpha-scan.json`、`app.js.patch`。
- `logs/`：5 次抓图日志、diff 日志、alpha 扫描日志、chrome stderr。
