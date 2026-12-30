# R42-terrain 报告：地形混合与色彩段规则（不含统一全屏合成）

日期：2026-12-28。工作目录：`playback/game-ui/work/r42/terrain/`。
基线：`playback/game-ui/public/`（app.js 9978568f / colorlight.js 59fbfca3 / index.html 4dd31a68 / app.css 716e38d1；public 未改动）。
规则台账：`work/r41/audit-rebase/tracks/world-color-fog-terrain-sprites-fx.tsv`。

## 1. 逐条核对结论

| 规则 | 台账状态 | 本轮核对结果 | 本轮动作 |
|---|---|---|---|
| COL-02 | PARTIAL | **常量已从原版二进制取得**：arm64 主程序 VA `0x104614660` 起 9 个 float，diffuse=(1.25,1.100000023841858,1.0)、ambient=(0.30000001192092896,0.30000001192092896,0.3499999940395355)、base=(0.05000000074505806,0.10000000149011612,0.15000000596046448)。字节 `0000a03f cdcc8c3f 0000803f 9a99993e 9a99993e 3333b33e cdcc4c3d cdcccc3d 9a99193e`。`colorlight.js:14` 的三项与二进制一致（float32→double 打印差异），`lightColour` 公式为 diffuse·l+ambient+base（`colorlight.js:72`，COL-02 机制）。**台账 gap 中「无原版依据」不再成立**，剩余 gap 仅是「未进入统一合成、精灵另用系数」。 | 不改代码；证据 `results/evidence.json` col02（含二进制 SHA256 e63b9b09…、文件偏移 0x4614660） |
| COL-05 | ABSENT | 公式仅在 `colorpipe.js:111-121`（?colorpipe=1），且 `shadowApply` 用「round(metaW*32) 奇偶」直接选已阴影/原色，与 HLSL `:27-46` 的 frc 取奇偶、ccOn 时阴影色乘 g_ShadowColor、`:41` `and r1.yzw, r1.xxxx, cb0[12].yyzw`（颜色校正关时阴影色被置零）语义一致但不是默认路径；且场景色表面（t2,t3,t4）在 2D 路径中不存在。 | **UNPROVEN（2D 路径无场景色表面）**，不启用。取证方案：由 r42-compose 的统一合成接入属性/元数据缓冲后再启用；2D 若模拟，需先证场景色与场景α在 R41 数据里对应哪张贴图/字段。 |
| COL-06 | ABSENT | `colorpipe.js:119` `mixScene` 公式为 c=terrain+α(sceneSh−terrain)（HLSL `:63-64`），但无场景色输入；默认 2D 路径是地形→精灵分层叠加，不是一次合成。 | UNPROVEN；归 r42-compose。 |
| COL-10 | ABSENT | `colorpipe.js:141-153` 已有完整公式（d=1−radius、b=d×border、四边 clamp、w=clamp(max(vis,0.5),0,1)×VignetteIntensity×OptionVignetteIntensity、c+=a×(OptionVignetteIntensity×color−c)、仅 g_OptionVignette≠0 采用）。默认路径无晕影，`app.js:2383` 注释确认未接入。**必须的可见度权重（雾/视野）也没有输入**。 | 仅确认公式在实验模块；默认不加。选项开关与可见度都未接线，若硬加等于自造 vis，违背禁猜测。归属 r42-compose。 |
| COL-12 | ABSENT | 默认无 AA/锐化后处理；`options-data.js` 有「启用锐化/锐化强度」项但无状态存储；COL-19 换算（÷100）无接线。 | UNPROVEN（无后处理程序与选项输入源） |
| COL-14/15 | ABSENT | **新证据**：安装目录 `…/AoE2DE/AgeOfEmpires2Data/resources/_common/terrain/water_json/water_def.json`（SHA256 59596e73…）存在，`water_types` 21 条。本轮只登记存在性与条数，未逐字段解析。默认路径无水面管线（`g_water` 贴图在 extracted 包中）。 | 未接线；下一步取证：解析 water_def.json 21 条字段对应 COL-14/15 的水体型/水色常量，再由 r42-compose 接水面程序。证据 `results/evidence.json` water。 |
| COL-16/28 | PARTIAL | 默认 `DEFAULT_PRESET` 仅 4 字段硬编码；`colorlight.js:grade` 只做五步，LC-28 交换链格式/浏览器色彩空间未处理。 | 未动（与 R41 一致）。 |
| COL-19/20 | ABSENT | `colorpipe.js:154+` `optionParams()` 用 `AO_*` 字段名（AO_BloomIntensity 等），**页面选项数据/菜单中没有同名状态**（`options-data.js` 名字是 EnableVignette/BloomIntensity/GammaIntensity…，`mainmenu/options/options.js` 也无 localStorage/状态存储）。换算表可从规范实现为纯函数，但没有来源值可喂，接到默认路径只能写成恒等或猜测默认值。 | 未接线，不制造默认值。方案：等选项持久化/读取接口出现后，按规范 COL-19 表（÷100、÷200、÷66、Gamma 取倒数）在选项→渲染层之间做一次转换。 |
| COL-22 | ABSENT（默认无预设系统） | **数据已核对**：`public/colorpresets.json`（SHA256 7e88fabe…）19 套预设、794 字段与安装目录 `colorcorrection_json/colorcorrection.json`（SHA256 76a7a7e1…）逐字段比较 **0 差异**，名称顺序一致（Default…Darkness）。即“19 套完整取值”在 public 中已原样存在，只差默认路径加载。 | 不改；证据 `results/evidence.json` col22。 |
| COL-26/27/29 | ABSENT | 默认无辉光；`colorpipe.js:165-200` 有实验公式。辉光核/预设切换（COL-27）未证（COL-U-07 映射未证）。 | UNPROVEN，未动。 |
| TER-04/06/08/15 | PARTIAL | 仅用贴图名+遮罩名合成（base×(1−mask.r)+layer×mask.r，`app.js:790-839`）；混合纹理红通道 alpha（TER-09）未用；mip/各向异性/格内相位未做。 | 见 TER-16/18：本轮把层级表补全到引擎 134 条，但仍**不实现** TER-09/10/12/13（红通道 alpha 无消费点、混合纹理由 HLSL `t5`/`cb0[17]` 计算需通道语义证据）。 |
| TER-16 | ABSENT | 现有 `TER_LAYER_TYPES` 只登记本回放用到的 4 个 id（3,6,11,41）；其它 id 走 base-only 并在 `TER_LAYER.diag.unknownLayerIds` 记录。逐记录 g_OverlayForEdges 动态设 1/0 未实现（等于给所有层恒开）。 | **本轮部分落地**：层级表补为全 134 条（见 §2）。g_OverlayForEdges 按记录开关仍需属性缓冲字段，未做。 |
| TER-17/18 | ABSENT | 混合纹理九张固定表在规范中；磁盘 `playback/assets/extracted/terrain/blends/` 有 10 个 png（九张 + `herbwatershore.png`，后者为额外文件，不得据文件名自编号）。遮罩表：134 条中 55 条 `overlayMaskName` 为空 → 用 `blend_mask_01.png`；18 张遮罩全部在盘上。 | 遮罩回退分支纳入本轮层级表；九张混合纹理表未接入默认（无消费程序）。 |
| TER-09/10/12/13 | ABSENT | 红通道 alpha、g_OverlayForEdges 逐记录、色调/辉光 0.95、属性缓冲五步后处理均需统一合成的属性/可见度输入与着色器；2D 路径无输入源。 | UNPROVEN，归 r42-compose。 |

## 2. 本轮唯一代码候选：全量引擎地形层级表（TER-16 / TER-18）

- 改哪里：`cand/app.js` 第 25-27 行 `TER_LAYER_TYPES`（仅此一处；其余 21 个文件与 public 字节一致，`colorlight.js` 未改）。
- 改成什么：由 4 条扩为 **134 条** `id → [pictName, overlayMaskName]`，数据完全来自 `work/r41/color-terrain/cand/assets/terrain/terrain-types.json`（引擎 terrain 类型表）；`overlayMaskName` 为空的 55 条按规范 TER-18 回退 `blend_mask_01.png`。生成脚本 `scripts/patch_app.py` + `scripts/ter_layer_types.gen.json`；补丁 `results/r42-ter-app.patch`（24 行）。
- 为什么：台账 TER-16/18 说「其余地形 id 未登记」，最新地图数据 `data/map.json` 初始层只为 3/6/11/41，但录像 `changes` 807 条或其它录像可能引入别的层 id；表补全后任何录像的层 id 都在表内，无需改代码。本回放 4 个 id 的值与 R41 完全一致，所以默认画面**不应变化**。
- 开关/回退：既有 `?terlayer=0` 关掉整条层级路径；表里没有的 id 仍走 base-only 并记 diag。无新增开关。
- 风险：表里 85 个贴图名中仅 10 个在 `playback/assets/extracted/terrain/textures/`，其余 75 个若被某录像引用、当前静态资源没有对应文件会 404→该 pair 回退 base（现有行为）。本回放只加载 6 个资源（4 贴图+2 遮罩），未新增请求。这是把「未登记」变成「登记但资源待补」，资源补齐属素材接入线。
- 性能/内存：对象从 4 条到 134 条，常量 JSON 4.3 KB；加载期只按用到 id 取资源，运行期不变。18 帧截图与 public 哈希全同，无新增网络请求、无控制台错误。

## 3. 自测

| 项 | 结果 |
|---|---|
| `node --check` cand/app.js、cand/colorlight.js、scripts/*.mjs | 全过 |
| `scripts/unit_table.mjs` | 134/134 条与 terrain-types.json 一致；4 个本回放 id 与 R41 相同；18 张遮罩在盘上无缺；55 条空遮罩回退计数正确 |
| `scripts/collect_evidence.mjs` | 产出 `results/evidence.json`（二进制常量、预设对拍 794 字段 0 差异、water 21 条、层级表统计） |
| `scripts/r39_smoke.mjs --snap cand --out r42-ter-smoke` | 36/36 PASS，ok=true（`results/r42-ter-smoke.json`），资源 6 个 terrain 文件 200 |
| `scripts/capture.mjs --variants cand/base` 18 帧 | cand 18 帧 `results/r42-ter-capture18.json`，base 18 帧 `results/r42-ter-capture18-base.json`；**18/18 帧 SHA256 相同**（预期：本回放只用 4 个已登记 id，候选不改变任何像素）；两轮 consoleErrors/exceptions/httpErrors 均 0；截图 `shots/cand/`、`shots/base/` |
| 内存 | 两轮 Chrome 串行单实例；跑前检查空闲内存按 harness `R30_MIN_FREE=50` 过闸（宿主机 free 偏低，仅因本次只做冒烟且已逐实例确认退出）；结束已删 profile |

## 4. 未证明与需要下游的项（UNPROVEN）

1. COL-05/06、COL-10、COL-12、COL-26/27/29、TER-09/10/12/13、TER-16 的 g_OverlayForEdges 逐记录：2D 默认路径没有场景色表面、元数据纹理、可见度权重、属性缓冲和选项状态；这些公式虽在 `colorpipe.js` 实验模块，默认不启用。**归 r42-compose 的统一合成。**
2. COL-14/15 水色：已证 water_def.json 存在（21 条 water_types），未解析其字段到着色器常量的对应。下一步：读 `water_def.json` 字段 + 水面程序反射表。
3. COL-19/20：换算纯函数可写，但没有选项状态存储（`options-data.js`/`mainmenu/options/options.js` 无持久化），无来源值。等选项持久化落地。
4. COL-22 预设选择规则（地图/场景→预设）仍 COL-U-07 未证；public 已有 19 套原样数据，可加载但选哪套仍未知。
5. TER-17 九张混合纹理：需带 `t5` 采样与 `cb0[17]` 坐标换算的混合实现；无消费程序。
6. 资源缺口：extracted 只解出 10 张地形贴图，另 75 个名字在表里但无文件（不在默认路径引用，本回放无影响）。

## 5. 建议

- 候选**可安全并入默认**：只扩表、4 个在用 id 原值不变、18 帧字节相同；收益是未来录像层 id 不再落 base-only。**但不建议**把「合入」当作规则状态从 ABSENT 改 CONSISTENT——它只解决 TER-16/18 的登记面；g_OverlayForEdges 动态、TER-09/10/12/13 仍 ABSENT。
- COL-02 建议台账更新为：常量有原版二进制依据（本报告 §1 行），剩余 gap 是统一合成与精灵系数。
- 其余项交 r42-compose 主做；水色取证可另开 30 分钟任务。
