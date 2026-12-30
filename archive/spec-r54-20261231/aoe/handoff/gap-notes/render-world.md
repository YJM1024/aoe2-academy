# 世界渲染 / 素材 / 状态：现状·硬缺口·获取途径（gap-render，2026-12-20）

范围：AoE2 DE `short-extra-fast` 游戏内回放世界层（不含 HUD/音频/统计）。只读调研，未启动游戏/CA；本轮唯一写入是本文件。
证据等级：**[恢复]** = 代码/反汇编可复核；**[推断]** = 有依据未对拍；**[近似]** = 当前实现已知非原生；**[缺]** = 现有数据无从得到。旧 `playback/README.md`、`playback/web` 是 v0 原型叙述，已过期，不引用其结论。

## 0. 结论先行

1. **状态底座已够厚**：9,487 帧 scene 已给 `ActiveSprite{spriteId,frame,order,offsetX,offsetY}`、`World.sprites`（`drawList/DeltaSprite`、`drawLevel`、`frameNum/facetNum/duration`）、master `damageSprites`、原始 `unifiedVisibleMap`/`Entity.unifiedMapValue`、事件/命令全量负载（`playback/scene/README.md:3,85,144`）。
2. **硬缺口集中在“引擎内派生量”**：逐帧相机/zoom、雾的位语义与掩码、逐实例受损标量、FLM 触发、粒子实例、原生 overlay（血条/描边/选择）。这些不在已导出的 state 里。
3. **素材缺口被高估**：Mac 本机已有完整 AoE2DE 安装（`~/Library/Application Support/Steam/steamapps/common/AoE2DE`，21 GB，7,743 `.sld` + 183 个粒子 JSON + 134 个粒子图集 + `terrain/textures/2x` 80+ DDS + 着色器 `.so`）。`FLM*`/`BEXP3` 不是“安装里没有”，而是 **`.smp` 而非 `.sld`**；`COVERAGE-MEMORY-ROADMAP.md:46` 的“安装 SLD 目录确实找不到”只对 `.sld` 成立。
4. **投影公式已恢复但未对拍**；排序/着色/阴影只有输入与近似式（`playback/research/render-pipeline/README.md:5–13,106–152,170–195`）。
5. **参考只够抽样验收**：20 张 1080p + 6 裁切 + 4 辅助 + 8.133 s/15 fps/122 帧短片（3 抽帧）。无 CA 画面、无缩放对照、无废墟/死亡帧；回放只到 509,196/773,272 ms（66%）。世界层目前 **没有 SSIM 签收基线**（`playback/reference/README.md:3,23–26,106`；`HANDOFF-MAC.md:13`）。

## 1. 现有逐帧状态（scene v2，`playback/scene/README.md`）

| 类别 | 有 | 依据 |
|---|---|---|
| 单位/建筑姿态 | `spriteList[]`：`spriteId, frame, order, offsetX, offsetY`（ActiveSprite）；`frame` 是引擎状态帧，不由 `duration` 推（200 ms 只 +5 帧） | `README.md:3`；`research/ca-animation/README.md` §6 |
| 位置/朝向 | `worldX/worldY/worldZ`（tile 0..119）、`raw.facet`（原值，不做角度换算） | `README.md:101` |
| 归属/寿命 | `ownerId`、`state/hp/hpDisplay/maxHp`、`built/buildProgress`；建筑外观由引擎切好（`_destruction_`/空白/decay）；`masters["owner:masterId"].damageSprites`（FLM 表） | `README.md:103` |
| 静态外观表 | `sprites_table` 21,001 槽（`pictName/frameNum/facetNum/duration/baseSpeed/drawLevel/box/drawList`）；`masters_table` 20,005 keys（末帧 9486 快照，非逐帧） | `README.md:85,145` |
| 雾/可见性 | `World.unifiedVisibleMap` 14,400 个 uint32 原值 + `Entity.unifiedMapValue` 13,099,517 行原值；**位域、玩家掩码、与 `fogFlag`/`visionVisibleMask` 关系未恢复** | `README.md:105,144` |
| 事件/命令 | 57,730 Event / 94,045 Command 全量负载（Damage 52,720、iskillingblow 2,260…；`EntityKilled` 0） | `README.md:3`；`research/tick-seek/README.md` §7 |
| 玩家色输入 | `Player.colorIdCurrent/colorIdChosen`、`World.colorTables[]`、`Sprite.colorTable`、`ownerId`；`spritecolors.json` 9 色位（P1 蓝/P2 红/P3 (0,0.663,0.106)…） | `render-pipeline/README.md:170–187` |
| 相机/zoom | **无字段**（scene/meta/hud-layout 均无）；viewer 用 frame 0 P1 建筑质心 `fitCamera` + 手动滚轮 | `playback/renderpack/REPORT.md:133` |
| 粒子 | 9,487 帧 `World.particleInstances`/`particleDefinitionNames` 出现 0 次；`ParticleInstance` 模型从未创建 | `playback/scene/FORMAT-v2.md:137`；`scene/README.md:148` |
| 受损/受击 | 无逐帧 per-instance damage 标量；只有静态 `damageSprites` 表与 atlas 层 | `REPORT.md:104–110`；`scene/README.md:146` |
| 时间轴 | 9,487 帧 `Frame.time` 124..773,272（世界时长 773,148 ms）；dt 24..232 ms（中位 68）；20 ms tick 缺 75.46% | `research/tick-seek/README.md` §2 |

## 2. 现有素材与覆盖（数字口径）

- **assetpack**（全量基座，`playback/assetpack/README.md`）：运行期引用闭包 1,306 spriteId；890 个有自身 SLD 且全物化 = 286,075 非空帧（286,824 帧）、1,257 页、3,857 PNG、1.96 GB；成品约 2.06 GB。348 个纯 drawList 复合；**68 不可物化 = 32 missing named + 36 unsupported（pictName 字面 `None`，1200…12297）**；complete 677 / partial 561 / unavailable 68。地形 9,487 帧只 10 种 terrainType→8 张 512² 缩略图（6×2048²+2×1024² 的 7.69%，4.80 MB），overlay mask 仅 `dirt.png`（type6），无水体、无混合/法线/水动画。
- **assetpack-lite**（`playback/assetpack-lite/README.md`）：297 个有运行期引用的 oversized 紧裁；116,060 个实际使用非空 tile、2,905 小页、331 MB PNG（每页 RGBA ≤2 MiB、≤2048、≤123 页/精灵）；main-only（当时）；合并覆盖 15,721,400/17,719,778 = 88.72%；validate 逐像素全等。198 个无运行期引用的 oversized 不绘（非 missing）。
- **真层派生**（`playback/game-ui/README.md:284–299`；`REPORT.md:60–110`）：368 个 usable base 页全有 shadow、248 页有 player、239 页有 damage（96.66 MB 解码），全量 776.15 MB RGBA。派生：shadow 368 张 1/4×（L→黑，alpha=shadow/255）；player 248 页×8 色=1,984 张 1/2×。damage 仅 304/10,992 帧 mask 含 0x08——**帧模板位，不等于此刻受损**（f0 77/372、f6000 652/2521、f7419 779/3452）。
- **decay-lite-tight**（`playback/renderpack/decay-lite-tight/README.md`，t94 已接入、默认 OFF）：48 个 decay 精灵无损 alpha-tight 重打包；默认 48 MiB/60 页/240 图下选 768 KiB 档；48 精灵三层记账 821.0 MiB→142.8 MiB（−82.606%）。A/B（`game-ui/README.md:515–534`，`evidence/run30t-decay-tight-ab.json`）：|Δ|>8 像素 1441/6000/7419 = 604 / 51,506 / 158,121；AP 339→657、328→699；仍余未绘 decay 标记 73 / 75（固有 59/51 空透明帧 + 预算 14/24）；1441 AP 不变。**默认仍 OFF，未做 SSIM。**
- **不可绘的 destruction**：全部 107 个名字带 `destruction` 的精灵 `u=false`，当前 viewer 一个都画不出；参考 10–13 的燃烧 TC（entity 8676，ActiveSprite 13337，frame 42/75/110；6846 已无 destruction 但仍在燃烧）是局部最大缺口（`REPORT.md:112–119`；`tc-state-probe.json`）。

## 3. 已恢复但未验证的渲染公式

| 项 | 公式/参数 | 等级与出处 |
|---|---|---|
| 投影 | `s=1.2^zoom`，`md=48`，`u=x+y`，`v=(y-x-z)/2`；`sx=(u-cam.x)*48s+W/2`，`sy=(v-cam.y)*48s+H/2`；tile 96×48@s=1，x 步 (48,−24)、y 步 (48,+24)、z 步 (0,−24)；`ortho(±W/96s,±H/96s,64,0)` + `lookAt(cam,cam+(0,0,1),up=(0,−1,0))`；1920×1080 下 s∈[0.1111,10]（zoom ≈ −12.04..+12.63），默认 zoom 0、视口 1920×1080、地图 120 | **[恢复·未对拍]** `render-pipeline/README.md:5,17–77,250` |
| 锚点 | `topLeft = worldToScreen − (hotspotX,hotspotY)*(48/P)*s + DeltaSprite.offset*(48/P)*s`，P=96(x2)/48(x1)；units 200×200 hotspot(100,100)，buildings 600×600 hotspot(300,300)；x2 时 offset 是否 ×2 未证 | **[推断]** `:78–98` |
| 高度 | `worldZ` 每 +1 上移 24s px（来自 `v` 的 −z/2）；`elevLevel` 不进入单位 shader | **[推断]** `:99–103` |
| 排序 | CA 1.27.1 本构建固定 `resourceId` 排序；depth 键 `(worldY−worldX)/2`（不含 Z）存在但未用；resource key = 渲染项首 dword（打包未证）；排序比较方向未逐指令读 | **[恢复·部分]** `:7,106–152,115–118` |
| 层序 | drawLevel 分布：单位 u_* 20:2609/10:469；建筑 b_* 20:3034/6:956/5:55/10:21；decay 10:463；destruction 20:1014/10:6；rubble 6:999；FLM 20:27/30:2。**建议基线**：terrain→5/6→10→20→30/31→shadow/damage→overlay，同层 `(drawLevel, (y−x)/2, order, entityId, drawList idx)` 升序 | **[建议·非证明]** `:104–164` |
| 复合 | `order` 60/90 同实体；`drawList` 数组序 + offset px（8981→[11374,offsetY −216]；3245 −48；3249 −24；3253 含 439+3253） | **[恢复]** `:153–158`；ca-animation §5 |
| 玩家色 | 近似 `k=playerMask/255`，`rgb=main*(1−k)+team*(luma/128)*k`；Gaia/owner0 不叠；真实 `g_playerPaletteRows/g_teamColors/g_outlineColors/g_paletteTexture/g_paletteTexture` 管线未恢复 | **[近似]** `:182`；`game-ui/README.md:293–299` |
| 阴影 | 同 quad、无偏移无模糊，`alpha=shadow*/255 * strength`；viewer strength=1，CA worker `g_unitShadowStrength=2`；1/4× 近似；是否独立 RT/模糊未证 | **[近似]** `:188–195`；`game-ui/README.md:293–299` |
| 蒙版位 | main 0x01、shadow 0x02、unknown04 0x04、damage 0x08、player 0x10；unknown04 281,157 帧未解析 | **[恢复]** `:170–187` |
| damage 层 | atlas 0x08 是高饱和 RGB、非零 alpha=255 的受击/受损叠加；直接 source-over 会变霓虹色 → **不可直接画** | **[已证·不可用]** `REPORT.md:104–110` |
| 原生 overlay | 血条/选择描边/射程圈由 CA `0x1801ed6a0` 在粒子后、纹理合并前画；当前 viewer 只有金色椭圆+技术文本 | **[恢复·未实现]** ca-animation §5；`REPORT.md:121–133` |

**未对拍清单（优先级）**：① 投影/相机与锚点（逐 tile 标记最小二乘）；② 层序+遮挡（6 组用例：树/单位、建筑/单位、尸体/单位、TC 四组件、抛射物、火焰）；③ 玩家色/阴影/受击；④ 锚点 x2 的 offset 倍率与 worldZ。方案已写在 `render-pipeline/README.md:227–241`（§5），**至今未执行**。

## 4. 明确缺口与获取途径（三档）

图例：**A** = Mac 离线、只用已有本地文件；**B** = 需在 Windows 上已有的游戏/CA 文件做静态分析或解析，不启动游戏/CA；**C** = 必须运行时采集或 hook（需另行批准，本轮不做）。

| 缺口 | 现状 | 途径 | 档 |
|---|---|---|---|
| FLM 火焰精灵像素（FLM1A–4B、BEXP3；`_x1` 清单 10+12 个名字） | 既不是 `.sld`，也不是“安装里没有”：Mac 安装 `resources/_common/drs/graphics/` 有 9 个 `FLM*_NN.smp` + `BEXP3_NN.smp`（19 个 `.smp` 之二）；`*_x1` 无同名文件；DMG/SMEXPLO/BLACSMK 在 graphics 下 0 个 | 解码 `.smp`（旧 SMX/SMP 风格，`playback/assets/README.md:106` 称“未扩展”）；核对其与 `_x1` 是否同一动画；写解码器/建包。**不能仅凭名字断言像素可得，但属 Mac 离线可查** | A |
| destruction/decay 重分页（13337、107 个 destruction、48 decay） | 13337 在 assetpack 为 ok/partial 但 `u=false`（163.28 MB）；decay 48 已 tight | 复用 tight768 重打包+调 AP 准入（不需新数据） | A |
| 高分辨率地形 | 仅 8 张 512² 缩略图（7.69%）；无水体 | Mac `resources/_common/terrain/textures/2x/` 80+ DDS（g_des/g_fm1/g_fm2/g_ds2/g_fc1..3/g_for/g_wt2.. + `o_*` overlay、`g_gravel_*`、`g_rock_wet` 等）已在机；`terrainClass`/`terrainType` 全量在 scene | A |
| 地形混合/光照/水动画 | 未实现，只有 dirt overlay | 同机 `resources/_common/shaders/d3d11/` 有 `TerrainBlend_ps/vs`、`TerrainSolid_*`、`TerrainAttributes_ps`、`TerrainLightmapDebug_ps`、`WaterBlend_*`、`Water_*`、`WaveAnim_*`、`ember_*`、`bloomfilter*`、`antialias_*` 的编译产物（.so，可 strings/反汇编）；需 terrain 属性图/掩码是否在 state 中另查 | A(着色器) / C(属性数据) |
| 原生着色/阴影混合 | 只有近似式 | 同机 `SpritesSLD_ps.so` 可 strings 出 `g_diffuseAtlases/g_damageAtlases/g_teamAtlases/g_metaTexture/g_spriteTintColors/g_spriteTeamColors/g_spriteOutlineColors/g_passID/g_damageAtlasOffset/g_teamAtlasOffset` 等；`SpriteShadows_ps.so` 有 `g_shadowAtlases/g_metaTexture`。反汇编/反射可推公式，但工作量大于读源码 | A(着色器) / B(CA fxc 对照) |
| 粒子定义/贴图 | 状态 0；资源齐：Mac `resources/_common/particles/` 183 个 JSON + `particles/textures/atlases/` 134 文件（约 299 MB）；JSON 给 `AtlasFile/ImageFirst/ImageCount/Scale/Type/Timer/Duration/DisplayInFog/IsFire`（如 `fire_aztec_wonder.json`: 60 帧、Scale 0.5、Loop、Real、2 s） | 定义与图集可离线解析；**实例（位置/时刻/朝向/存活/随机种子）不在 state**：要么先在 CA worker 里找粒子白名单/前瞻（B/C），要么补录含粒子录像验证 `particleInstances` 是否出现（C） | 定义 A；实例 C |
| FLM 触发语义 | 仅有 `damageSprites[{spriteId,damagePercent}]`（25/50/75）与叶子；阈值方向、累计、循环/停止、位置偏移均未证；6846 无 destruction 仍在燃 | 对照 scene 帧 6774–6846（HP、damageSprites、ActiveSprite）与参考 10–13 可做**离线假设检验**（A，但要有像素先）；确定性语义仍需 CA/引擎反汇编（B）或补录（C） | A(检验) / B,C(定论) |
| 逐实例受损 | 无标量；mask 位过宽 | 若坚持 1:1：需运行时读 `damage` 标量（CA per-instance 有该语义）或从事件 Damage(52,720) 反推的假设；否则明确排除出范围 | C / 排除 |
| 逐帧相机/zoom | state/meta 无字段；viewer 启发式 fitCamera | 只有 20 张静帧可反解（每张独立拟合 ≤ 误差，不能给连续 9,487 帧）；连续视角必须采 CA worker 的 `postUpdateCamera(getDetails())`/相机类 `yj` 过渡值（B 静态找字段；C 补录逐帧值） | C（连续）；A（静帧拟合校验） |
| 雾/未探索 | 原值已导出但位语义/玩家掩码未恢复；CA 端需 `World.unifiedVisibleMap` 或 worker mask + `g_visionExploredFogStrength/g_visionUnexploredFogStrength/g_visionRenderUnexploredUnits/g_visionRenderAllUnitsInFog/g_visionVisibleMask/g_visionExploredMask/g_visionTexture` 等 | 用 scene 已有原值 + 参考 18 的未探索黑边做离线比特实验（A）；掩码生成规则在 CA worker/native（B）；是否含完整逐帧可见性需验证导出完整性（C 若缺） | A(实验)/B/C |
| 原生 overlay（血条/受击红描/选中/射程圈）与 HUD 附属物 | 未实现；参考 18 唯一干净选中兵营；09/10、12–17 有红色受击描边 | 位置/几何可从参考量测；颜色/描边公式来自 CA native（B）或补录窗口（C） | A(量测)/B/C |
| 终局 HUD/统计 | HUD 侧任务，非世界层；影响参考 01/19/20 | 见 `HANDOFF-MAC.md:13` 与统计页 README | — |

**Mac 安装实况（只读核对）**：`~/Library/Application Support/Steam/steamapps/common/AoE2DE/`（21 GB）含 `Age Of Empires II.app` 与 `AgeOfEmpires2Data/`；`resources/_common/`：`drs/graphics` 7,743 `.sld`（另有 `modes/Pompeii/` 2,082 `.sld`）、`drs/small-trees` 104 `.sld`、`drs/graphics_x1/x2.txt`；`dat/empires2_x2_p1.dat`；`terrain/textures/2x` 80+ DDS；`particles` 183 JSON+134 图集；`shaders/d3d11` 100+ `.so`；`palettes/` 有 `playercolor_*.pal`、`spritecolors.json`、`effects*.pal`；`textures/` 与 `ui/`。`/Applications` 无 Capture Age；CA 证据仍只在 Windows 的 `playback/research/ca-animation/evidence/`。
**纠正旧文**：`renderpack/COVERAGE-MEMORY-ROADMAP.md:46` 把 32 个 missing named 一律归为“安装里找不到”；准确说法是“安装里没有同名 `.sld`”，其中 10 个以 `.smp` 存在、`_x1` 变体未找到、DMG/SMEXPLO/BLACSMK/FARM0N0G/s_town_center_extra 在 Mac graphics 下也未找到。

## 5. 验收指标与参考（拿到数据后怎么判）

**参考资产（`playback/reference/README.md`）**：20 张 1920×1080 游戏本体内置回放原图（`game/01–20`）+ 6 张 HUD 裁切 + 4 张辅助（不作主对拍）+ 8.133 s/15 fps/122 帧无声 H.264 短片（CRF20，`clips/`，3 抽帧：t=1/4/7 s ≈ world 396/399/403 s）；`index.json` 37 项含 sha256、`Frame.time`、估计 world 时间与误差。**全部是游戏本体、非 CA、非 gocade 控制台；无音频、无 CA 画面、无缩放对照、无建筑摧毁/废墟/单位死亡帧；只到 509,196 ms（66%）。**
**对齐局限**：图与 scene 的 `frame_index` 来自两套编号（7,531 vs 9,487），映射只是按 world 时间的近似（误差可达几十 ms，例：ref 11/10/12/13 ≈ world 420.69/422.61/424.43/428.72 s → scene 最近帧 6774/6789/6806/6846，差 +23/−48/+45/+32 ms）；**只能作视觉参考，不能当像素级逐帧真值**。参考 10–13 燃烧 TC 是唯一火/烟/受损样本；18 是唯一干净选中对象；19/20 停在 509.2 s 菜单/统计页。

**建议验收层级（由便宜到贵）**
1. **几何**：投影/锚点拟合残差 ≤ 0.5 px（1920×1080）；用参考中地面标记/建筑角点做最小二乘 `px=a(x+y)+c0, py=b(y−x)+c1`，期望 a=b=48s；误差超 1 px 即有公式错。
2. **静态世界对拍（有参考的帧）**：整屏 SSIM（用户门 ≥0.98）之外，单独报世界 ROI（扣 HUD/overlay）SSIM；当前世界层尚无 SSIM 读数，第一步先对 `game/01–18` 对应最近帧量出基线；并做掩码轮廓 IoU、边缘位移中位数。
3. **着色/层**：玩家色区域色差 ΔE（或逐像素 RGB 误差中位）；阴影 IoU 与 alpha 曲线；受击/受选帧（09、10、12–17、18）的描边命中率；层序 6 组用例的可见性对/错表；decay 四帧沿用现有 `|Δ|>8` 像素计数与 bbox 作回归护栏（604 / 51,506 / 158,121 为 tight ON 记录，仅定性）。
4. **时间**：短片 122 帧可做帧间一致性（SSIM 时序、抖动/闪屏 = 相邻帧差异相对参考的离群）；但没有逐帧真值，只能作稳定性参考。
5. **事件窗口**：420–429 s（燃烧 TC）单列 SSIM/火焰 IoU/烟覆盖；不能因整片平均被常驻地形/单位摊薄而掩盖局部缺口。
6. **诚实边界**：无参考的时段（66% 以后、胜利/结束、缩放变化）只能声明“未验证”；粒子/雾/光照即使实现，也须补录对应画面才能签收 1:1——补录需用户批准（`HANDOFF-MAC.md:61`：未获批准不启动 AoE2 DE / Capture Age）。

## 6. 建议顺序（不改现有默认前提）

1. **零新数据、纯 Mac 离线**：decay/destruction 重打包（先 13337 与 420–429 s 窗口）→ 用 `game/01–18` 把世界 ROI SSIM 基线量出来 → 执行 `render-pipeline` §5 的投影/锚点/层序量测（参考已在手）→ 地形 2x DDS 接入与真实分辨率铺贴 → 解析 `.smp`（FLM/BEXP3）验证能否补火焰像素。
2. **读已有二进制/静态证据（不启动游戏）**：Mac `shaders/d3d11/*.so` 与 Windows CA `cade.node`/`.fxc` 对照恢复玩家色/阴影/damage/雾混合公式；恢复 `unifiedVisibleMap` 位域（用参考 18 做比特假设检验）。
3. **必须运行时（待批准，本轮推荐仅列清单）**：逐帧相机/zoom、雾掩码语义、per-instance damage、粒子实例与 FLM 实际触发、原生 overlay；任一落地都需重录参考才能验收。
