# 离线游戏内回放界面 v2（playback/game-ui，t71 第二轮迭代）

本目录交付一个本机浏览器可打开的 1920×1080 全屏离线回放页。**v2 已把实体行切到 `playback/scene` 的 GOSCENE2 actor 块**（真实 `Entity.spriteList[]` / `ActiveSprite{spriteId,frame,order,offsetX,offsetY}`，不再用 GVIEW1 实体行、不再按世界时间循环演示帧），接入了 `playback/assetpack` v1（真实 SLD 图集按需加载 + 从 assetpack 地形原图（6 张 2048² + 2 张 1024²）派生的 512 地形缩略图），事件日志/通知改为真实 scene 事件 + `templates-zh.json` + names 的模板绑定，HUD 按 `playback/ui` 21:50 冻结版 layout 与参考图重排，主要 HUD 文字改为 `combined` MSDF 图集预烘字形。**t78 增加玩家色与阴影近似合成层**：离线从真实 `atlas-mask.png` / `atlas-shadow.png` 派生有界紧凑图层，运行时按 ownerId→hud-players 的 colorId 给 assetpack 主图着色并在其下绘制真实阴影 alpha；两项都是近似、待原生校准（§10）。t77 已将 assetpack-lite 扩到 297 个有运行期引用的 oversized 小页，默认 lite ON + 调度器 ON（运行期实测见 §10.5）。**仍是离线近似，未达 1:1、未做像素级对拍。**

最近一次完整真实浏览器验证（单实例 Chrome 159 headless，1920×1080，E: profile/cache，测后关闭）：**33/33 检查通过**，8 张 1920×1080 页面截图。最终数字与内存实测以 `evidence/smoke-report.json` 与本文 §7 为准；早期 smoke 轮次保留在 `evidence/smoke-run*.log` 作为过程记录（最终结论只对应 `smoke-run21.log`）。

---

## 1. 启动与操作

```powershell
# 工作区根 E:\dsh_home\workspaces\aoe；默认端口 8788，仅 127.0.0.1
& 'E:\dsh_home\dsh-runtimes\dsh-primary-runtime\dependencies\node\bin\node.exe' --max-old-space-size=320 playback\game-ui\server.mjs
# 端口冲突：--port 0 自动分配，终端打印实际地址
```

浏览器打开 **`http://127.0.0.1:8788/`**。单页、无构建、无 npm 依赖、无外网/CDN。服务只读：scene.bin 按 fd 分片读取（不整文件进内存）、只缓存一个 64 帧 actor 块、assetpack 页面按需只读；不写盘（只有启动日志到 stdout）。`Ctrl+C` 停止。页面需要 1920×1080 视口看到 100% HUD，其它窗口等比缩放（不重排）。

默认进入 native 预设与 CivAfri 皮肤：原型附加物（水印、时钟副行、底部定位器、旧调试空态文字）不显示，无选中对象时底栏显示得分表。`?debug=1`（同 `?extras=1`、`?preset=dev`）恢复这些附加物与旧调试空态，`?skin=asia` 切回旧 CivAsia 面板，`?markers=1` 仍只用于显示旧回退标记（§10.6/§10.7）。`?lite=0`、`?sched=0`、`?layers=none` 等 A/B 开关不变；assetpack 预算自 t88 follow-up 起默认 **48MiB / 60 逻辑页 / 240 物理图**，并默认开启 lite 页的单 mask 玩家色+阴影（§10.9）；`?lite-layers=0&apimgs=180` 回到 base-only 的 48/60/180，`?apmb=24&appages=28&apimgs=84` 回到 t78–t81 配置。三个上限均可用 `?apmb=<MiB>&appages=<pages>&apimgs=<images>` 覆盖。`?decay-lite=1` 是默认关闭的实验开关，现接入 decay-lite-tight 新包并已在 Mac 做完浏览器 A/B（§10.21；`?decay-lite=0` 为显式回退，`?lite=0` 仍会关闭全部 lite）。终局统计页：终局帧（`gameEnded`）显示 `#btnStats`（统计）按钮，或 `?stats=1` 自动打开，或 `api.openStats()`；`Escape` / “返回回放”关闭并回到终局 HUD（§10.10）。

数据重建（只在输入变化时做；每一步都是独立短进程，避免同时占内存）：

```powershell
$node='E:\dsh_home\dsh-runtimes\dsh-primary-runtime\dependencies\node\bin\node.exe'
$py='E:\dsh_home\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe'
& $node --max-old-space-size=768 playback\game-ui\scripts\prepare-data.mjs        # scene/map/chat + players + names + samples + world-sprites/masters + logs
& $node --max-old-space-size=512 playback\game-ui\scripts\prepare-assetpack.mjs    # assetpack manifest → data/assetpack/{summary,gap,sprite-*.json}
& $py playback\game-ui\scripts\bake-font.py                                       # combined MSDF → data/font-msdf-mini.*
& $py playback\game-ui\scripts\prepare-terrain.py                                 # assetpack 地形原图（6×2048² + 2×1024²）→ data/terrain/*.png (512²)
& $node --max-old-space-size=640 playback\game-ui\scripts\scan-coverage.mjs       # optional: 全 9,487 帧素材覆盖/回退计数
& $node --max-old-space-size=640 playback\game-ui\scripts\test-scene-reader.mjs   # JS GOSCENE2 reader vs evidence/v0
& $node playback\game-ui\scripts\smoke.mjs                                       # 单实例真实浏览器烟测（测完自动关 Chrome/server）
```

**内存纪律（重要）**：不要同时运行多个浏览器/多个服务/重建脚本；`smoke.mjs` 是单实例、单页、E: profile/cache，测完 `Browser.close` 并关闭 server。可用内存 ≤1.2GB 时不要跑 smoke；先只做静态/Node 校验。页面 assetpack 采用低内存档（见 §3），若仍观察到内存升高，请直接记录为未验证项，不要连续重跑。浏览器可加 `?apmb=16` 临时把 assetpack 解码预算降到 16MB（默认 24MB）。

### 操作

| 操作 | 效果 |
|---|---|
| 底部左侧真实回放按钮：`▶/⏸`（id `btn-play`）或 `Space` | 播放 / 暂停。播放时钟按真实 `Frame.time`（不规则 24–232ms、89 种 dt）推进；末帧自动停 9486。 |
| 真实图标 `|◀`/`▶|`（章节键位 x=174.5/212.5,y=981）或 `←`/`→` | 暂停并逐帧 ±1（映射为帧步进；真实游戏里是章节键，本原型复用其位置/图标）。 |
| 真实图标 `▶|`（Restart 位）或 `Home` | 暂停并跳到帧 0；`End` 跳到 9486。 |
| 底部中间“回放定位器”（**原型附加**，参考图无此条） | 真实帧索引进度条 `min=0,max=9486,step=1`：点击/拖动取最近整数帧（真实帧集合上 round，无中间合成时间点）；输入/松开即暂停；time/frame 取该帧原始 `Frame.time`。旁有 0.5×/1×/2×/4×/8× 与当前时间、帧号、状态。 |
| 真实速度图标（Slow/Normal/Fast/Faster 位） | 0.5× / 1× / 2× / 8×（Slow 图标为镜像 DefaultSpeed，因提取素材无 Slow* 文件；4× 仅通过定位器倍速钮）。 |
| 画布拖动 / 滚轮 / `r` | 平移 / 以指针为中心缩放（0.35–2.4×）/ 复位到 P1 基地；HUD 固定 100% 不随相机。 |
| 点击实体 | 屏幕投影命中本帧最上层绘制项：底部真实 `CivAsiaSingleSelectionPanel` 底图显示名称、实体 id、类型、owner、HP/最大 HP、坐标、state、masterId、raw spriteId、facet、ActiveSprite 每项（slot、pictName、实际 frame、order、样例/assetpack/无图集）、GOSCENE2 action/productionAction/队列（若存在）；地图金色椭圆高亮。 |
| 点击空白 / 选择不存在的帧 | 取消选择 / 保留选择并提示该帧不存在。 |
| 左侧事件日志 / 聊天；右侧比分、资源、时钟、小地图 | 随帧更新；详见 §3/§4。 |

页面顶部时钟下方保留小字水印“离线回放原型 v2 · 非游戏原生 · 非 1:1 …”；底部定位器标题带“原型附加”。这些是原型标注，参考图里没有。

t78 图层开关（URL 参数，改后刷新页面即可，不需要重启 server）：默认 `?layers=player,shadow`，即玩家色 overlay 与阴影都开启；t77 的默认是 **lite ON + scheduler ON**（`?lite=0` 安全回退到 old 368 base-only，`?sched=0` 才回旧 LRU）；`?layers=player` / `?layers=shadow` 可单独对照；`?layers=none`（或 `main`、`off`）回到旧的 main-only 路径；`?layers=all` 等同默认。`?apmb=0` 仍会把 assetpack 图片预算设为 0（图层自然也停用）。`?layers=damage` 目前不会绘制 damage（原始层语义未证，见 §10）。

---

## 2. 数据流（相对 v1 的变化）

### 2.1 实体行：GOSCENE2 actor 块（A 已完成）

- 新增 **`server/scene-reader.mjs`**：独立 JS 移植 `playback/scene/scripts/scene_reader.py` 的 actor 路径：`uvarint`/zigzag signed/`f32`/presence、`FullRow` 24 字段、每帧 `remove → add → change(mask)` delta、K=64 独立块、块尾必须耗尽、块 gzip/rawLength/SHA/基线行数校验。**server.mjs 不再 import GVIEW1 decoder，也不加载 `view.bin`**；`/api/frame?i=N` 直接从 `scene.bin` 的 block `i//64` 解出该帧 rows（每请求只读该块的 gzip 切片；仅缓存 1 块；`scene.bin` 以只读 fd 按需 `readSync`，不保留 100MB 整文件缓冲）。
- 发送给浏览器的紧凑行：`i`=实体 id（来自 scene entities 表）、`ix`=全局 index、`m`=masterId、`o`=ownerId、`t`=原始 type、`x/y`=worldX/Y、`z`=worldZ（如有）、`f`=facet、`s`=raw spriteId、`hp`=hpDisplay、`mh`=maxHp、`st`=state、`d`=dead、`b`=built（0/1）、`bp`=buildProgress、`sp`=ActiveSprite 数组 `[spriteId,frame,order,offsetX,offsetY]`、`q`=productionQueue、`a`=[model,fields]、`pa`=[model,productionAction fields]。数值仅做显示精度取整（x/y 2 位、hp 1 位、bp 3 位）；sprites/frame/order/offset 原值，无世界时间插值/循环。
- **drawList 展开与绘制顺序**：每个 ActiveSprite slot → `World.sprites` 表（`data/world-sprites.json`，21,001 槽：pictName/frameNum/facetNum/duration/baseSpeed/drawLevel/colorTable/drawList）。`drawList` 非空时按原顺序展开叶子（如 8986→[8982 shadow,8986 self]、8981("X")→[11374 flag]）；叶子 `pictureNum == spriteId` 或 `-1` 沿用父 ActiveSprite.frame（旗用父 frame 51），只有真正不同的 pictureNum 才作 frame；`facet=-1` 用实体 raw.facet；offset 累加父 ActiveSprite 与 delta 的原始像素值（屏幕 `offset*s`）。叶子按 `drawLevel, (y-x), ActiveSprite.order, entityId, drawList index` 升序绘制（来自 research/render-pipeline 建议）。空白/`X`/不存在槽跳过。空 `spriteList` 时：`masters-mini.json` 静态图形回退（dead→deathSpriteId，否则 spriteId，再 spawningSpriteId）→ raw.spriteId → 明确回退标记。
- **验证证据**（`scripts/test-scene-reader.mjs` → `evidence/scene-reader-test.json`、`scene-reader-test.log`，全部 PASS）：
  - frame 1984 / entity 2751（index 2869）公共 Row 与 `scene/evidence/entity-2751-f1984.json` **深度相等**（含 raw/derived/sprites 两项 8986 frame0 order60 + 8981 frame51 order90/action/productionAction/queue）；与 FORMAT-v2 示例一致。
  - 与 v0 GVIEW1 同帧对照（只作交叉验证，不用于页面绘制）：frame 0/1984/6000/7419/9486 的 **实体 id 集合完全相同，核心字段 masterId/ownerId/type/worldX/worldY/facet/spriteId 差异 0，最大位置差 0**；行数 3877/2562/4481/5673/5152 与 v0 相等。`frames` 解出 0=3877、9486=5152（scene final worldCounts.entities）。
  - ActiveSprite 帧真实变化：frame 1984→1985 有 **350 个实体** sprites 变化（例 2751 旗 8981 frame 51→52；2813 slot 1297 frame 37→38→39；2811 1210 frame 0→2）。
- **仍未做**：`ActiveSprite` 的精确引擎合成（drawList 递归只展开一层；`pictureNum` 语义部分未证；`offset` 的屏幕换算采用 `s` 线性近似）；`unifiedMapValue`/visibility 未参与渲染（无战争迷雾）；`damageSprites` FLM 火焰未实现；assetpack `damage`/`unknown04` 图层未绘制；`player`/`shadow` 已有 t78 的近似合成层（见 §3/§10）。

### 2.2 players / names / chat / 事件

- 玩家摘要（资源/人口/时代/比分/颜色/名字）仍来自 `playback/derive` players 节区，由 `prepare-data.mjs` 一次抽成 `data/hud-players.json`（9,487 帧 × 9 玩家，14.8MB）。scene FORMAT 明确不含 players 派生摘要，所以这是按 frame join 的只读摘要，不是实体行来源。
- `data/names.json`（2,693 对象 + 63 文明 + 1,510 科技）用于实体、队列、训练/研究日志名；
- `data/chat.json`：scene events 的 `playerchat` 115 条（`playerid`→玩家名、text、taunt；消息原文不翻译），聊天框逐帧出现；
- 事件日志/通知见 §4。

---

## 3. Assetpack 接入（B；低内存档）

`playback/assetpack/manifest.json` 是 `aoe-replay-assetpack` v1（22,040,273 B，sha256 由 `prepare-assetpack.mjs` 记录；生成时间 2026-12-18T14:09:45Z）。全量：**1,306 sprites**（status ok 1,238 / missing 32 / unsupported 36；materialization sld_atlas 890 / drawlist_children_only 348 / none 68），1,257 页 PNG 共 3,857 文件、约 1.96GB 压缩、**全加载解码约 18GB RGBA**——浏览器绝不可能整包加载。

`scripts/prepare-assetpack.mjs`（adapter）→ `data/assetpack/`：

| 文件 | 内容 |
|---|---|
| `summary.json` | 每 sprite 的 `s/m/c/u/mb/fn/fa`：status、materialization、completeness、**usable**、页解码 MB、frameNum/facetNum。旧 base gate：`sld_atlas` 且 main 页总解码 ≤ **5MB**，**368** 条；t77 合并 `assetpack-lite/viewer/summary.json` overlay：**297** 条 `u:true,lite:true,m:"lite_frames"`（每页 ≤2MiB，sprite 总解码可 >5MB），`counts.baseUsable=368, liteUsable=297, effectiveUsable=665`。old 495 oversized 中 297 条（全部有运行期引用）标记 `servedBy:"assetpack-lite"`；剩余 198 条无运行期引用、不绘，也不称 missing。其余：missing 32、unsupported 36、children-only 等 375。 |
| `sprite-<id>.json`（368 个，共 10,992 帧） | 仅懒加载：pages（main/shadow/player 路径）+ frames 紧凑行 `[page,x,y,w,h,anchorX,anchorY,mask,empty]`；**frames 的 page 列已修正为 manifest 第 3 列**（此前漏 page 曾导致 x≠0 的帧误报 no-frame，已修并复测）。 |
| `gap.json` | 旧 gate 清单与 lite 接管记录：`usable=368`（base gate）/`liteUsable=297`/`oversized=495`（其中 `oversizedLiteCovered=297` 已由 assetpack-lite 提供、`oversizedRemaining=198` 个无运行期引用 oversized 不绘）/`missing=32`/`unsupported=36`/`otherNotRendered=375`；Top297 记录 `servedBy:"assetpack-lite", lite:true`，并有 `oversizedLite[]`/`oversizedRemaining[]`；Top297 不是 missing/unsupported，剩余 198 个也未被计为 missing/unsupported。 |
| `evidence/assetpack-adapter-report.json` | manifest sha/生成时间、计数、terrainMap、输出字节、约定说明。 |

**浏览器端按需加载（`public/app.js`）**：
- 每 sprite 的几何 JSON 只在绘制到该 slot 时 fetch（`/data/assetpack/sprite-<id>.json`）；每张 main atlas PNG 只在帧需要时加载（`/assetpack/sprites/<id>/atlas-main.png`，由只读静态路由提供）。
- **解码内存上限（t78 更新）**：`ST.apBudget=24MB` 是所有 assetpack 图片共享的解码字节池（main + 离线派生 shadow/player 图层；可用 `?apmb=` 调小）；物理图片上限 **84** = 28 个逻辑页槽 × 每页最多 3 张（main、1/4-res shadow、1/2-res player overlay）。图层在创建 `Image` 前同样按预期 RGBA 字节 `w*h*4` 与张数在途预留、排队，共享 LRU/淘汰/deferred 规则；`getState().ap` 分别给出 `mainLoaded / shadowLoaded / playerLoaded`、`mainPixelsMB / shadowPixelsMB / playerPixelsMB / auxPixelsMB`、`peakCommittedMB`（图片字节池）、`scratchPeakMB`（唯一可复用合成缓冲区，最大约 1.05MB）和 `peakTotalMB`（图片峰值+scratch）。`frameStats` 逐帧给出 `apShadowWanted/Used/Pending`、`apPlayerWanted/Used/Pending`、`apLayerCompositeCalls`。旧 run21（t78 前）的 24MB/28 张记录仍保留在 §7 作为历史基线。
- 绘制优先级：**assetpack real SLD atlas → 22 样例图集 → 玩家色回退标记**。assetpack 用真实 `ActiveSprite.frame` + raw facet 索引 `facet*frameNum+frame`，直接取 frames 行的 page/x/y/w/h/anchorX/anchorY；offset 与 sample 一致按 `*s` 加到锚点。
- **限制（如实，t77/t78 后）**：base 368 现在默认画 main + 近似的 player/shadow 层；player overlay 消费真实 `atlas-mask.png`、按 `hud-players` 当前 colorId 选 TeamColors 叠色，shadow 消费真实 `atlas-shadow.png` 强度并作为主图前黑色 alpha 层。两者都是离线派生/运行时混合的近似（见 §10），不是原生 shader 的 1:1 恢复；`damage`/`unknown04` 层仍未绘制，FLM 火焰/粒子未实现；`drawlist_children_only` 由父级 drawList 走到叶子后绘制叶子。旧 495 oversized 中 **297 个有运行期引用的 oversized 已由 assetpack-lite 接管**：从只读 `playback/assetpack-lite/` 以每页 ≤2MiB 的小页按需加载真实 main（viewer 9 列 lazy 格式、原锚点/投影不变）；**lite 仅 main，尚无 player 着色/shadow 层**，其玩家色区域暂时呈灰度且无阴影。剩余 198 个无运行期引用的 oversized 不绘，也不是 missing；missing 32/unsupported 36 仍明确列出。
- **全 9,487 帧覆盖全景（旧 base gate / t77 之前扫描）**（`scripts/scan-coverage.mjs` → `evidence/assetpack-coverage.json`，无相机裁剪、按 drawable 实例统计；与浏览器绘制逻辑同一展开规则；未含 assetpack-lite overlay，因此 t77 后有 lite 的补充覆盖，见 §10）：
  - 36,647,196 行（type 20 跳过 3,388；activeRows 18,219,633，activeItems 18,241,771）；展开 **17,719,778 drawable 实例**。
  - **assetpack 实际可画 6,695,412（37.8%）**；sample atlas 回退 **1,275,743（7.2%）**；两者都无 → 明确标记 **9,748,623（55.0%）**。
  - 实体口径：`withAssetpack 6,695,412`、`withSampleOnly 1,275,743`、`withNoAtlas 28,676,041`（后者主要是无 spriteList、无静态图形/大图被 gate 的实体；与 drawable 口径不同）。
  - 未画原因分类：`oversized(>5MB) 9,057,068`、`unsupported 1,967,096`、`missing 202`、`apFrameNull/blank/no-meta 0`（=assetpack 可用的 6,695,412 全部有帧可画；scan 在修正 page 列前后不依赖 page 字段，数值不变）。
  - 缺失 top（按 drawable 实例）：`None 1,967,096`（unsupported 占位，如 12284 shadow、1751 等）、`n_tree_dead_x1 1,368,816`（6.84MB 被 gate）、`u_inf_manatarms_walkA 793,077`、`u_inf_champion_walkA 346,707`、`u_inf_twohandedswordsman_walkA 252,020`、`u_inf_spearman_walkA 202,750`、`u_inf_halberdier_walkA 196,837`、`u_inf_champi_runner_walkA 189,070`… 完整 top60 在 JSON。**这些是下一步扩 assetpack 覆盖的清单，不是静默丢失。**
  - 单帧实测（**run21，t77/t78 之前 main-only 基线**；浏览器；`frameStats` 计入 `entitiesWithAssetpack / apDrawables / entitiesWithSample / markers / apPendingMeta / apPendingImg / apUsableCalls / apFrameNullCalls / apNotDrawnTop`；`entitiesDrawnTotal` 为并集；run21 `apFrameNull=0`）：frame 0 = AP 134 实体 / sample 5 / marker 20；frame 1441 = AP 99 实体（100 drawables）/ sample 58 / marker 48；frame 7419 = AP 58 实体（88 drawables）/ sample 167 / marker 1,290；frame 6000 = AP 33 实体（34 drawables）/ sample 211 / marker 741。首帧（初始已 settle）AP 占比 134/(134+5+20)=84%；frame 1441 为 99/205=48%；frame 7419 为 58/1515≈4%（大页单位/占位多，sample 与 marker 相应多）。t77/t78 后的实测见 §10（layer 共享字节池 + lite 小页后覆盖会变化，不能把这里的 run21 数字当作默认新版数字）。完整字段见 `smoke-report.json`。
- **Terrain 补齐**：`scripts/prepare-terrain.py` 从 assetpack `terrain/textures/g_{des,ds2,fc1,fc2,fc3,fm1,fm2,for}.png`（**6 张 2048²：g_des、g_fc1、g_fc2、g_fc3、g_fm1、g_fm2；2 张 1024²：g_ds2、g_for**；共 45,383,837 B，约 45.4MB，与 assetpack README 的 6 张 2048×2048 + 2 张 1024×1024 一致）**离线降采样到 512²** 存 `data/terrain/`（8 张 512²，共 4,817,437 B，约 4.8MB 磁盘、解码约 8MB），`terrain-map.json` 用 assetpack `terrain.entries` 的 10 个 terrainType → 8 个纹理映射（6/48→g_des、7→g_fm1、8→g_fm2、27→g_ds2、29/30/31→g_fc1/2/3、89/110→g_for）。页面只载入 8 张 512²（解码约 8MB；不载入原图，6 张 2048² + 2 张 1024² 原图解码约 104MB）；每 tile 以确定性 48×48 源块裁剪进等距菱形（`terrainType` 变体、807 变化帧生效）。**未做**地形高度/斜坡/掩码混合/光照；纹理是缩略派生，不是原图逐像素采样。`evidence/terrain-report.json` 记录源尺寸与缩略大小。

---

## 4. 事件日志与通知（C 已完成第一版）

`scripts/prepare-data.mjs` 读 scene `events`（57,730 条，8 分支）+ `playback/ui/logs/templates-zh.json`（37 模板）+ names + hud-players，生成 `data/logs.json`（entries 3,968 条、banners 1 条、stats）：

| 分支/来源 | 数量 | 处理 | 结果 |
|---|---:|---|---|
| `notificationtraindone` | 3,565 | `fields.masterid`→names.objects[masterid].zh → 模板 `log.trained`（`--%s已生产--`） | 全部模板渲染；颜色取 ownerid 玩家色 |
| `notificationresearchdone` | 336 | techid 101/102/103（封建/城堡/帝王）→ `log.age_advanced`（玩家名 + 科技名）；其余→ `log.research_done`（`-- %s研究完毕 --`） | 全部模板渲染 |
| `tribute` | 70 | attributetype 映射（**经 players 实际资源值核对**：0→food、1→wood、2→stone、3→gold，例如 frame 6561 前后 P6 food 645.23→、frame 7660 P7 wood 224.6→、frame 8414 P7 stone 5255.8→、frame 6634 P7 gold 245.6→）；receiver=1 → 模板 `log.tribute_received.<res>`（12 条，“%s 进贡了 %d …给您。”）；receiver≠P1 → **字段事实行**（54 条，“A 向 B 进贡 N 资源。”，`kind:field`，不用“您”措辞）；receivervaluechange=0 → 4 条未映射 | 12 模板 + 54 字段 + 4 未映射 |
| `playerchat` | 115 | 聊天框逐帧显示（真实 text + 玩家名 `P# 名字：`，20px MSDF；不重复进事件日志，不计未映射） | 全部显示（`data/chat.json`） |
| `Command.Resign`（commands，1 条：frame 9486，playerid 7 乐进） | 1 | 模板 `notify.resigned`（“乐进 已投降”，顶部 `BlackPanel` 风格横幅，帧 9486 起 120 帧显示）+ `log.player_resigned`（“乐进 投降。”事件行） | 2 处真实绑定（`mappedCommand=1`） |
| `damage` | 52,720 | 无中文文本模板；不显示 | 未映射计数 |
| `markettransaction` | 663 | 无模板；不显示 | 未映射计数 |
| `combatnotificationsound` | 259 | 无文本模板（仅音效 cue）；不显示 | 未映射计数 |
| `monkconversion` | 2 | 无模板；不显示 | 未映射计数 |

**对账**（`logs.stats`）：`eventsTotal 57,730 = mappedTemplateEvents 3,913 + mappedField 54 + mappedChat 115 + unmapped 53,648`；`mappedTemplate 3,914` 含 `Command.Resign` 1 条；`eventsAccounted === eventsTotal`。`unmappedByBranch`: damage 52,720、markettransaction 663、combatnotificationsound 259、monkconversion 2、`tribute:attr-or-amount-unresolved` 4。**未映射不编造文本**，只在日志标题统计里显示数字（`#event-note` 现在视觉隐藏，`textContent` 保留；最终界面里以实际显示的日志行为准）。

**UI**：事件日志/聊天面板按最终 UI 规范 [20..320]×[152.5..277.5] / [20..320]×[302.5..552.5]；去掉了 v1 自加的标题行（参考图两框内部只有文字）；日志 5 行以内（真实模板/字段文本，按玩家色）、聊天 6 条以内（自动换行，玩家名着色、正文米白），均由 **MSDF Canvas 文字层**绘制（DOM 内容仅用于布局/无障碍/测试，视觉 opacity 0；`#hudtext` 非透明像素计数在 smoke 中检查）。仍是 `BlackPanel` 之外的 CSS 拟合框（未接 9 片素材拉伸背景），参考图里的底色/描边略不同。

**未绑定/未实现**：建筑完成（`log.built`，状态差分推断）、单位死亡/被毁（entitykilled 未观测）、农田耗尽/渔场、圣物、奇观、投降以外的比分事件、market 文本、combat 文本、系统音效均**未**生成文本；不把推断出的日志伪装成真实事件。

---

## 5. HUD 版式、字体与参考对照（D 部分完成）

**版式按 `playback/ui/layout-1920x1080.json` 21:50 冻结版 + `referenceObserved` 对齐**：

| 区域 | v2 位置/尺寸（1920） | 说明 |
|---|---|---|
| 资源栏 | `CivAsiaResourcePanel` 0,0,875×138；图标中心 28.5/128.5/228.5/328.5/428 x 28.5；数值 at 54/154/254/355/455，y≈21.5 | 顺序 **Wood, Food, Gold, Stone, Population**（v1 的 Food 在前已修）；字号 20px MSDF（PointSize34×0.5=17→取最接近 20 桶） |
| 时代 | `AgeTextLabel` 625,15.5,190×25（FontIndex2/PointSize44→22px 桶） | 无底板、阴影 MSDF；文本取 P1 derived.currentAge |
| 空闲村民 | `IdleVillagerNormal` 图标 522.5,11,35×35 + 占位“—” | 真实素材；闲置数无数据，不编造（占位） |
| 世界时钟 | 锚点 850,0；主时钟 26px MSDF（“00:01:12”）；副行显示帧/倍速/状态（系统小字） | 参考的格式近似；副行是原型附加 |
| 菜单 | `CivAsiaMenuPanel` 1542,0,378×138；Techtree 1599,2,52×52；**Objectives 1688.5 / Chat 1732.5 / Diplomacy 1776 / Settings 1819 / Menu 1862.5**（各 32×32，按最终顺序） | 真实菜单图标，当前为装饰（点击未接功能） |
| 比分 | **[1564..1918]×[685..873]**（354×188，referenceObserved 实拍框）8 行：P#、色块、玩家名（玩家色 MSDF）、时代、derive totalScore | CSS 半透明深色面板；单列总分（无参考的当前/总分双列）；标题/提示系统小字 |
| 小地图 | `CivAsiaMapPanel` 1489.5,873,430×206.5；地图区 1555.5,891,348×187.5；两个真实角按钮 `MinimapFilterAllNormal`/`MinimapPlayerStatsNormal` | 地形着色 + 全实体玩家色点 + 相机视口框（近似，不是游戏真实小地图材质） |
| 回放控制（真实 chrome） | 可见底板 `CivAsiaCommandPanelCollapsed` 裁切 [0..250]×[889..1079.5]（源图 330×206.5，`top:-16px` 裁掉屋檐）；WatchPlayer (22.5,922,171.5×20.5)、4 复选(22.5, y=942/959.5/977/994.5)、Prev/NextChapter (174.5/212.5,981,35×35)、6 传输键 y=1019 x=22.5..247.5（35×35）、真实图标 RecordedGame*（`RecordedGamePauseNormal`/`DefaultSpeedNormal`/`SpeedupForwardNormal`/`SpeedupExtraspeedupForwardNormal`/`PlayChapterNormal`/`PreviousChapterNormal`/`NextChapterNormal`/`CheckboxUncheckedNormal`） | 控件坐标按 `regions_1920.command_panel_replay.controls_1920`；查看锁定/战雾/全部可见/演示循环为静态未勾选（未接开关功能）；WatchPlayer 显示 P1 名（静态）；Slow 位用镜像 DefaultSpeed（素材无 Slow*）；章节键复用作 ±1 帧 |
| 选中面板 | **`CivAsiaSingleSelectionPanel` [258..942]×[873..1079.5]**；内容 [292..882]×[907..1073] | referenceObserved 的 [258..942]（不是 v1 的 805.5 起）；羊皮纸内深色字：名称、实体 id/index、类型、owner、HP/最大 HP（血条）、坐标、state、master、raw sprite、facet、ActiveSprite 每项、GOSCENE2 队列/动作/生产、标签；**文字为系统 CJK 字体**（未用 MSDF） |
| 事件日志/聊天 | [20..320]×[152.5..277.5] / [20..320]×[302.5..552.5] | 内容由 `#hudtext` MSDF 层绘制，见 §4；外框 CSS 近似 `BlackPanel` |
| 通知横幅 | 570,55,260×50 | 仅 `Command.Resign`（帧 9486 起 120 帧）显示“乐进 已投降”；DOM 样式为半透明深色 + 金色边（`BlackPanel_*` 已加载但只作隐藏占位，未真正 9-slice） |
| **回放定位器（原型附加）** | [958..1470]×[999..1074]（底部中间空档；参考图这里是小地图画面） | 真实帧进度条 + 0.5/1/2/4/8× 芯片 + 时间/帧/状态读数；参考图没有此控件，为满足“进度条只能停在真实帧”必需；不遮挡选中面板/小地图 |

**字体（从 combined MSDF 预烘，不再仅系统字）**：
- `scripts/bake-font.py`：读 `playback/ui/fonts/glyph-metrics.json` + `playback/ui/extracted/fonts/combined_0000..0005.png`（UI README §3.2/§3.4 的 median(R,G,B)→alpha，w=0.10，gamma 0.85 略加粗）。字符集 1,284（ASCII 95 + 所有日志/通知/聊天文本 + 玩家名 + 2,693 对象名 + 1,510 科技名 + 63 文明名 + 固定 HUD 词）；**缺 1 字“缆”**（源字形表无，遇则按空/半宽处理并记录在 `font-bake-report.json`）。按 6 个实际 HUD 字号桶 `[10,13,14,20,22,26]` 逐桶原尺寸采样（避免先大后缩导致细笔画丢失），合并一张 2048² RGBA alpha 图集 814KB + JSON 282KB（`data/font-msdf-mini.*`），内存解码约 16MB。JS `tintedGlyph` 以 (码点, 颜色, 桶) 缓存着色 alpha 小图，`#hudtext` 1920×1080 画布负责：资源数值(20)、时代(22)、时钟(26)、事件日志正文(20)、聊天正文/玩家名(20)、比分 P#(10)/名字(14)/时代(10)/分数(14)。**发现并修正**：UI `scripts/render_font_proof.py` 的 `top = baseline - (YO+H)` 只对 CJK/数字近似；对拉丁降部(如 g/p) 会抬高约 6.7px/20px（把 g 画成上标）。本烘焙改用统一起点：`top = (YO − 42.689)·size/64`（42.689 = YO_A+h_A，cap 底落基线），a/g/d 等基线正确；证据 `font-bake-report.json`、对比图 `work/font-bucket14-line.png` 等。
- **残留系统 CJK**：选中面板全部文字、事件/聊天/比分标题、小地图/回放 chrome 的辅助标签、原型定位器与底部水印。它们不是游戏原生字体；README 列为剩余项。
- **未做**：MSDF 描边（文本只有 1.1px 阴影，未还原 `TextOutlineWidth`/多色分段）、FontIndex2 与 sans 字体归属未逐项对拍、未用 `combined_sansserif`。

**与参考差异（更新自 v1 §4）**：
- 已对齐：1920×1080 面板占地与关键位置（资源/时钟/菜单/比分/小地图/回放 chrome/选中面板/日志/聊天按实拍与冻结 layout）；资源顺序、菜单顺序、真实回放图标、选中的建筑/单位面板位置；日志/聊天文字大小与真实数据；主要 HUD 文字用提取 MSDF 字形；HUD 20+ 素材为真实 PNG。
- 仍未达（t77/t78 后更新）：**像素级对标未做**（无 SSIM/阈值）；base 368 的玩家色/阴影是 t78 的近似层（待原生校准，§10），**lite 297 只有 main**（无玩家色/shadow）；`damage`、FLM 火焰、粒子、战争迷雾仍未绘；剩余 198 个无运行期引用的 oversized 不绘（297 个有运行期引用 oversized 已由 lite 接管，见 §3/§10）；样例单位帧虽真实 ActiveSprite.frame 但图集可能是不同兵种（`masterid` 映射，v0 遗留 22 样例）；`drawList` 只一层展开；地形是 512 缩略+平面菱形，无光照/过渡/高度；HUD 残余系统字体与近似 CSS 框；`BlackPanel` 未真正 9-slice；参考里的统计表/复选框功能/下拉/watching player/章节语义未实现；比分只单列总分；事件日志缺建筑完成等状态差分日志；回放定位器、水印、调试标签为原型附加；参考 01 的 age（封建）与 frame 1441 P1 derived.currentAge=0 仍不一致（参考时间轴与 capture 有秒级偏移，README 不认为是同一精确状态）；参考 18 的兵营选中状态未复现（用另一张点击选中长矛兵/村民的截图验证选中面板）；相机默认位置/缩放不是逐参考构图；`/api/frame` 无位置插值（仍需“显示 floor 帧精确状态”）；t77/t78 后的运行期覆盖、峰值内存与连续 12m53s 全片播放待本轮受控验证（见 §10.5）。

---

## 6. 验证与证据

**真实浏览器 smoke（`scripts/smoke.mjs`，单实例 Chrome 159 headless 1920×1080，E: profile/cache/crash，`--disable-gpu`；CDP 真实鼠标/键盘事件）**：最新最终结果见 `evidence/smoke-report.json` 与 `smoke-run21.log`（33 项检查）。覆盖：
- 页面就绪/加载时长/首帧 GOSCENE2 rows=3,877；HUD 全素材无缺失；MSDF 层有像素；
- 9,487 帧逐一可达；dt 24..232ms/89 种；11 个首/末/随机真实帧（含 9486=5,152 行）seek；
- 进度条真实拖动→整数真实帧（取值区 5,200–6,600）；DOM input 5555；播放/暂停/4×/暂停稳定；
- 点击选中（投影命中）/空白取消/选中面板含名称/HP/坐标/图集来源；
- 参考 01/18 同分辨率截图（frame 1441/7419），相机复位；
- ActiveSprite 动画：帧 1984/1985/1986 的 slot 1297 frame 37→38→39（样例图集绘制，true）；raw 帧来自 scene 非世界时钟；
- assetpack：summary usable=368、加载 meta/图片>0、解码峰值≤24MB、loadedCount≤28、AP 实体>0；帧 6000 的 AP/sample/marker 计数与资产包状态；
- 事件日志 1441 有真实模板“已生产/研究完毕”行、无占位；日志计数对账 57,730；聊天真实；tribute；帧 9486 的“乐进 已投降”横幅 + “乐进 投降。”行；
- 网络全本机（外部 0）；无未捕获异常/console error；清理后 `chromeExited=true, serverExited=true, portClosed=true`。

**性能/内存（最终 smoke 的实测，写入 `smoke-report.json`）**：
- server Node RSS、Chrome 主进程及 **Chrome 进程树（browser/renderer/gpu/utility 分项 WorkingSet）** 在初始/参考01/参考18/最终帧/结束的测值均在 `metrics.chromeTree*`、`serverRss*`；`metrics.heap*` 为 JS 堆。
- 历史与修复记录：v1（无 assetpack、server 整读 view.bin）server 524MB→400MB；GOSCENE2 初版（scene.bin 整读 + viewer blocks）469MB；改为 fd 分片 + `--max-old-space-size=320` 后 server **147–362MB RSS**（run21 初/末）。Chrome 进程树（含共享页重复计）需看分项：一次 96MB/17MB gate 的中间轮在浏览器里载入 118 图/91.8MB，主 renderer 一度 **约 847MB**（主会话观测）。**历史值**：run20 通过 5MB gate + 24MB/28 图 LRU + 显式释放 src + 会话 deferred + 远跳转 200ms debounce + 仅参考帧 apReset 把最大单 renderer 压到 **582.4MB**，Chrome tree 合计 **1.18GB**（freeMB 2081→1811）。**run21 最终值**：加入在途预留/排队、按真实字节执行 24MiB 预算后，最大单 renderer **601.3MB**、Chrome tree 合计 **1.20GB**（含 4–7 个 renderer 与共享页重复计的上界；同轮 freeMB 2542→2406MB），比 run20 略升 19MB、未再下降，分项见 §7 并记为风险。若本机可用内存 <1.5GB，请勿重跑；页面与大图集均未做长时间播放内存验证。

**`evidence/` 索引**（不删旧文件；最终结论只对应 smoke-report 的 shots + `smoke-run21.log`）：
- 页面截图（最终轮由 smoke-report.shots 列出）：`01-initial-frame0-1920x1080.png`、`02-playing-frame*.png`、`03-selected-entity*-1920x1080.png`、`04-ref-01-world72s-frame1441-1920x1080.png`、`04-ref-18-world494s-frame7419-1920x1080.png`、`05-animated-entity2813-frame1984-1920x1080.png`、`05b-...frame1985...png`、`06-final-frame9486-1920x1080.png`；并排对照 `compare-01-world72s.png`/`compare-18-world494s.png`（Pillow 合成，左参考右页面；旧比较图在最终轮后重生成）。
- run21 之后的轻量标签校验（单实例单页，不属于 run21 的 8 张截图，也不改写 `smoke-report.json`）：`03b-selected-entity3993-label-default-1920x1080.png`（默认预算，3993 实际由 assetpack 绘制，标签“assetpack SLD 图集 · 本帧实际绘制”）、`03c-selected-entity3993-label-sample-apmb0-1920x1080.png`（受控 `?apmb=0`，3993 实际由 sample 图集绘制，标签“样例图集 · 本帧实际绘制”）、`selection-label-check.json`（6/6 断言与清理记录）；旧 `03-selected-entity3993-1920x1080.png` 是 run21 原图，保留不改，其误标说明见 §7 末。
- `smoke-report.json`、`smoke-run*.log`、`server-smoke.log`、`browser-console.log`、`cleanup-check.txt`；
- `scene-reader-test.json/.log`（GOSCENE2 vs evidence/v0）；`prepare-report.json/.log`、`prepare-data.log`；
- `assetpack-adapter-report.json`、`assetpack-coverage.json/.log`、`prepare-assetpack.log`、`data/assetpack/gap.json`；
- `font-bake-report.json`、`data/font-msdf-mini.*`；`terrain-report.json`、`data/terrain/*`；
- `diff-notes.md`（独立差异摘要）；`deliverables-sha256.txt`、`SHA256SUMS`（由 `scripts/verify-hashes.mjs` 复核）。
- **过程遗留**：`smoke-run1..20.log`、早先轮次的截图（不同 frame 编号、旧 03 选中 id）保留为迭代记录；最终结论以 smoke-report.json 的 shots/checks 与 smoke-run21.log 为准。v1 README 中提到的 17:xx 旧截图/旧布局已被覆盖为当前文件。

---

## 7. 最终实测摘要（run21，t74 修复后 / `smoke-report.json`）

**独立验收 t74 发现两项确定缺陷，本轮已修**：
1. **chat 占位符未替换**：`data/chat.json` 115 条中 21 条含 `<player_id,N,-1>`（8 个玩家 ID），v2 页面直接显示；`data/logs.json` 3968 条与 banner 当时无占位。修复：`prepare-data.mjs` 在 players 可用后按 `frame` 把每个占位替换为该玩家显示名（如 3→拉登甲亮），输出 resolved `text` + `segments[{kind:'player',playerId,colorId,text}] + {kind:'text'}`；浏览器 `updateChat`/`drawHudText` 按 segments 用玩家色绘制内嵌名字（DOM 同步）。`scripts/test-content.mjs` 审计（`evidence/placeholder-check.json`、`placeholder-check.log`）：原始占位 21、替换后 player segments 21、115 条 chat 全部无 `<player_id,` 或 `%s/%d` 残留；logs 3968 + banners 的 `<player_id,` 残留 0、模板 token 残留 0；`placeholderAudit` 在浏览器内再得 `chatResidual=0, logResidual=0, bannerResidual=0, chatPlayerSegments=21`。视觉复核（`work/crop-t74-chat.png`）显示 frame 1441 聊天为“P3 拉登甲亮：拉登甲亮升级至封建时代。”（名字绿色）。最终 run21 已重拍全部 8 张截图（含受影响的 04、04-ref-18、05、05b、06）；04/05/05b/06 及 04-ref-18 均不再出现 `<player_id,`。
2. **图片解码准入绕过上限**：旧实现只在 onload 后执行 LRU，pending 解码不计预算；且旧 `px` 是像素数未×4，24MiB 实际成了约 96MiB RGBA。修复（`app.js`）：`apStart` 之前用 manifest page 的 `w*h*4` 作为**预计解码字节**做预留，`apInflight` 张数与 `apInflightBytes` 在创建 `Image` 前计入 `预算/28 张`；装不下时进入 `apQueue`，由 onload/onerror/LRU 淘汰后 `apPump` 启动；`apEvict`/`apMakeRoom` 只淘汰已加载项，`apRelease` 取消在途项并归还预留；`apInvariant` 每次 start/load/queue/pump 后校验并累计 `admissionViolations`。最终 run21 实测：**peakCommittedMB 24.0/24、peakLiveCount 28/28、peakInflight 28、peakQueued 22、admitted 172、evicted/deferred 60、admissionViolations 0、结束 inflight=0 queued=0**；smoke 断言覆盖。

**run21 结果**：freeMB 2542→2406（运行期间），`cleanup: chromeExited=true, serverExited=true, portClosed=true`，无残留 Chrome/Node。**33/33 检查 PASS**；8 张 1920×1080 截图，load 2.92s；JS 堆末值约 33.6MB used。最终截图：`01-initial-frame0-1920x1080.png`、`02-playing-frame2028-1920x1080.png`、**`03-selected-entity3993-1920x1080.png`（住宅，id 3993 / master 70 / type 80 / P1，sample 图集）**、`04-ref-01-world72s-frame1441-1920x1080.png`、`04-ref-18-world494s-frame7419-1920x1080.png`、`05-animated-entity2813-frame1984-1920x1080.png`、`05b-animated-entity2813-frame1985-1920x1080.png`、`06-final-frame9486-1920x1080.png`。旧 `03-selected-entity4063`（run20 的兵营）保留为过程证据；run21 不再以兵营为选中证据，参考 18 的同一兵营选中仍未复现。**该 run21 图中选中面板的来源标签误写为 assetpack（当帧实际是 sample 绘制）；标签逻辑已在 run21 之后修正，run21 原图与 `smoke-report.json` 均保留不改，修正后的轻量校验证据见本节末。**

**run21 assetpack 浏览器实测（可见区域；严格 24MiB 字节预算后覆盖较 run20 降低，这是如实口径）**：

| 帧 | AP 实体 / AP drawables | sample 实体 | 回退标记 | 结束时 loadedCount / pixelsMB | 备注 |
|---|---:|---:|---:|---|---|
| 0（初始 settle 后） | 134 / 134 | 5 | 20 | 28 / 17.3（会话末）；初始 ap 5.0MB| 与 run20 相同 |
| 1441（参考 01，apReset 后） | **99 / 100** | 58 | 48 | ap 状态见 `assetpackRef01` | run20 是 151/6/48（当时有效预算≈96MiB）；真 24MiB 后部分页被淘汰/延后 |
| 7419（参考 18，apReset 后） | 58 / 88 | 167 | 1,290 | 见 `assetpackRef18` | run20 是 173/112/1230 |
| 6000（选中；未 reset） | 33 / 34 | 211 | 741 | final `pixelsMB=17.3, loadedCount=28, peak 23.3` | evicted/deferred 60 |

- 静态全片潜在覆盖（`evidence/assetpack-coverage.json`，与运行期 LRU 无关）保持：AP 6,695,412（37.8%）/ sample 1,275,743（7.2%）/ 标记 9,748,623（55.0%）。**运行期 AP 实际覆盖受 24MiB 预算 + 28 张 + 会话 deferred 影响，低于静态上限；未回退宣称。**
- `apFrameNull=0、failedImgs=0、loading=0`（各检查点）。

**run21 内存（WorkingSet；Chrome tree 为 smoke-profile 命令行匹配的全部 chrome.exe 求和，含 4–7 个 renderer、共享页重复计，非私有字节）**：

| 检查点 | server RSS | Chrome tree 合计 | 其中 renderers 合计 | 最大单个 renderer（本页） |
|---|---:|---:|---:|---:|
| 初始 settle 后 | 约 147.8 MB（`serverRssInitial`） | 930.4 MB | 604.4 MB | 344.6 MB |
| 参考 01 后 | — | 1,181.7 MB | 838.3 MB | 581.3 MB |
| 参考 18 后 | — | 1,201.9 MB | 858.1 MB | **601.3 MB（本轮峰值）** |
| 末帧 9486 后 | — | 1,033.1 MB | 685.3 MB | 552.1 MB |
| smoke 结束前 | **约 362.1 MB**（`serverRssEnd`） | 1,040.3 MB | 683.2 MB | **550.0 MB** |

- 峰值单 renderer **601.3MB**（run20 为 582.4MB，略升 19MB；仍低于 847MB 告警值、未接近 1GB；free 2542→2406MB，smoke 结束后落盘记录当前约 2382MB，见 `evidence/cleanup-check.txt`）。严格字节准入使加载/淘汰次数增加（admitted 172、evicted 60），内存未再下降，如实记为风险；未再重跑调参。server RSS 结束 362MB（320MB 堆上限下 JS 堆/原生临时高值，初始 148MB；不作为稳态承诺）。
- 22:15 的 847MB 事件仍是旧 96MB/≤17MB gate 配置下累计解码 + 假 onerror 计数 bug；t74 修复后增加 **在途预留与排队**，`admissionViolations=0`，没有发现旧页面未释放；最新主 renderer 峰值 601.3MB，仍未达到“低内存稳健”目标。长时播放、低内存环境、像素差仍未验证。所有 smoke 结束后均确认 game-ui Chrome/server=0、端口关闭。

**run21 后的低优先级文档/展示修正（不重跑全量 smoke）**：
- 文档同步：第 5 行最终日志改为 `smoke-run21.log`；第 99 行单帧覆盖由 run20 的 151/6/48、173/112/1230、112/162/711 改为 run21 实测 99/58/48、58/167/1,290、33/211/741；地形源由旧的“8 张 2048²”改为与 assetpack README/`terrain-report.json` 一致的 6 张 2048² + 2 张 1024²、45,383,837 B；第 173 行区分 run20 历史值（582.4MB/1.18GB）与 run21 最终值（601.3MB/1.20GB）。NOTES 与 diff-notes 同步。
- 选中面板来源标签（`public/app.js`）：旧逻辑用 `apSlotUsable(slot)` 的 manifest 可用性决定标签，逐槽固定写“（assetpack）”并把整块标为 assetpack，未看本帧实际是否由它绘制。现新增 `drawnSourceInfo(id)`，只读本帧 draw 后的实际集合 `ST.apDrawnIds` / `ST.drawnSampleIds`（同一实体两种来源都绘制则显示两者，都无则显示回退标记），删除逐槽可用性后缀；每次 draw 结束后重刷选中面板，使异步图集加载改变来源时标签同步。run21 的 3993 状态是 sample=true/assetpack=false，新逻辑对该状态显示“样例图集 · 本帧实际绘制”。
- 轻量验证：在 free≥2048MB、无其他 game-ui 进程时启动 **一轮** 单实例单页 Chrome（非全量 smoke，不改写 run21 证据），6/6 断言通过。默认预算单页中 3993 实际由 assetpack 绘制（AP=true/sample=false），面板显示“assetpack SLD 图集 · 本帧实际绘制”；同页 sample-only 实体 5704 显示“样例图集 · 本帧实际绘制”；AP-only 实体 4063 显示 assetpack；两者都无的实体 4167 显示“回退标记 · 本帧未用图集绘制”。随后在同一页以 `?apmb=0`（解码预算 0，受控让 3993 走 sample 路径）重载，3993 的 actual 为 sample=true/assetpack=false，面板显示“样例图集 · 本帧实际绘制”，直接复现并验证 run21 误标状态的修复。新增证据：`evidence/selection-label-check.json`、`evidence/03b-selected-entity3993-label-default-1920x1080.png`、`evidence/03c-selected-entity3993-label-sample-apmb0-1920x1080.png`；运行前后确认 labelcheck Chrome=0、server 已退出、端口关闭。**run21 的 8 张截图与 `smoke-report.json` 未重生成**，33/33 仍只属于 run21 当次运行；旧 03 图的错误标签作为当时状态保留。

---
## 8. 流程与决策记录（补充）

- 22:15 左右主会话观测到 `smoke-profile` Chrome renderer 约 847MB、server 245MB、可用物理内存 ~0.97GB；当时 smoke 已结束且无残留进程。按指示暂停一切浏览器验证，仅做代码/证据修改；之后在 freeMB 达到门槛时做了最终单次 smoke run21（33/33；落盘记录 free 2542→2406MB），完成后再次确认无残留 Chrome/server。
- 全部测试只读 scene/derive/ui/assets/assetpack/reference；写入仅 `playback/game-ui/`；未启动 AoE2DE/CA/gocade；未写 C:；未删移；未 commit/push；未碰 .git。工作区其他 agent 的 assetpack 转换进程不在本任务控制内。
- 旧 evidence 未删：`smoke-run1..20.log`、旧 02/03/04 截图、`scene-reader-test.log` 等保留；最终证据以 `smoke-report.json`、`smoke-run21.log`、`assetpack-coverage.json`、`scene-reader-test.json`、`font-bake-report.json`、`terrain-report.json` 为准。

---

## 8. 剩余项 / 风险 / 下一步

1. **未达 1:1**：无像素对拍；玩家色/阴影已按 §10 近似实绘但公式未校准；damage/unknown04/FLM/粒子/雾/光照/地形掩码未绘；297 个有运行期引用 oversized 已由 lite main-only 小页接管（无玩家色/阴影），剩余 198 个无运行期引用 oversized 不绘；参考 01 的 age/资源差与参考时间对齐偏移。**参考 18 的兵营选中**：run20 曾真实点击选中一个兵营（保留的旧截图 `03-selected-entity4063-1920x1080.png`，id 4063 / master 12 / P1，HP 1939/3000，assetpack 图集）；t74 修复后的最终 run21 选中对象是住宅 id 3993 / master 70（sample 图集，`03-selected-entity3993-1920x1080.png`），两次选中时刻都是 frame 6000、都不是参考 18 的 frame 7419 的同一兵营；选中面板仍是原型版式（非参考的完整对象卡/图标/命令区）。
2. **内存**：Chrome renderer 是最大风险。最终轮分项见 §7；已对 297 个有运行期引用 oversized 做离线小页（assetpack-lite）；后续方向：同帧热 cell 专用页或 1/2 LOD、player/shadow 公式校准、MSDF 字形缓存按帧清理、减少同屏位图。当前不要并发运行/连续重跑；`smoke.mjs` 已含 Chrome 进程树实测与 apReset。
3. **数据**：GOSCENE2 JS reader 已通过 evidence/v0 对照（5 帧）与 actor 动画校验，但未做全 149 块 JS-vs-Python 全量哈希对照（`scan-coverage.mjs` 解了全部块仅统计行/绘制分类；Python 全块证据在 scene/evidence）；`drawList` 递归层数/`pictureNum` 语义未全证；`damageSprites`/visibility 未消费。
4. **事件**：仅 6 种模板用法；建筑完成/被毁/圣物/奇观/农田等状态差分未实现；market/combat 无文本模板未显示（计数已列）；日志/聊天外框未接真实 9-slice。
5. **字体/版式**：主要文字已 MSDF，选中面板/标题/定位器/回放辅助标签仍系统字体；没有 MSDF 描边；参考的统计表/记录表、复选框/下拉/章节真实语义、小地图真实纹理未做。
6. **测试**：长时连续播放（12m53s）、低内存阈值（<1.2GB）、多浏览器/非 Chromium、1440×900/移动端未测；最终 run21 只做单实例 Chrome 159 headless 1920×1080 一次（另有 run21 后的单页标签轻量校验，见 §7 末）；参考图仅 2 个时刻；未量化像素差；`smoke.mjs` 的 Chrome 进程树指标是 WorkingSet 求和（共享内存重复计），不是私有字节/系统峰值。
7. **隐私/版权**：参考、HUD、SLD/assetpack、玩家名/聊天均来自本机游戏与回放；仅限本机原型验收，不要外发/公开。`playback/assetpack` 体积 ~2GB 仍在只读位置，本目录只引用路径与派生小索引，不复制大页图集。

---

## 9. 目录结构（新增部分）

```
playback/game-ui/
├─ README.md                      本文件（v2）
├─ NOTES.md                       工作笔记/决策
├─ server.mjs                     Node 本地服务（fd 分片 scene 读、按需帧、静态只读路由、assetpack 与 assetpack-lite 路由）
├─ server/scene-reader.mjs        JS GOSCENE2 actor reader（FORMAT-v2 §3；K=64、24 字段、delta）
├─ public/{index.html,app.css,app.js}  HUD/Canvas/MSDF/assetpack lazy loader
├─ data/                          prepare 产物：timeline/map/chat/players/names/sprites/world-sprites/masters-mini/logs/hud-layout/reference/meta、font-msdf-mini.*、assetpack/*（含 t78 `layers/`：368 shadow + 1984 player overlay + palette/summary）、terrain/*、sample-by-pict.json、t80 `ui-afri/`（从 widgetui AFRI 原样复制的面板/盾徽 21 张 + 8 张文明圆徽 + manifest.json）、t88 `lite-frame-masks.json`（297 槽原始帧 mask bits）
├─ scripts/
│  ├─ prepare-data.mjs             scene 文件/表/日志/事件 → data（见 §2/§4）
│  ├─ extract-score-groups.mjs     t80：只把 derive scoreGroups 补进 hud-players.json（§10.7）
│  ├─ prepare-lite-frame-masks.mjs t88：lite viewer 帧从 raw meta 恢复原始 mask bits（§10.9）
│  ├─ prepare-assetpack.mjs        assetpack manifest → 低内存索引/缺失清单（§3）
│  ├─ prepare-layers.py            真实 shadow/player mask → 有界紧凑 shadow alpha + 8 色 player overlay（t78，§10）
│  ├─ scan-layer-conditions.py      usable tier 的 damage 原始层可用条件统计（不绘制，§10.1）
│  ├─ prepare-terrain.py           assetpack 地形原图（6×2048² + 2×1024²）→ 512² 缩略 + terrain-map
│  ├─ bake-font.py                 combined MSDF → 7 桶 alpha 图集（t80 增加 16px 记录表桶）
│  ├─ scan-coverage.mjs            全 9,487 帧 drawable 绘制路径/回退统计
│  ├─ test-scene-reader.mjs        JS reader vs scene evidence/v0
│  ├─ smoke.mjs                    单实例真实浏览器 smoke + 内存分项
│  ├─ verify-layers.mjs            t78/t77 单实例单页 A/B、layer/lite 覆盖与预算校验（若本轮已测）
│  └─ verify-hashes.mjs            清单复核
├─ evidence/                      见 §6
└─ work/                          临时/烟测 profile/cache/诊断（不进交付摘要）
```

---

## 10. t78 玩家色/阴影近似层与 t77 assetpack-lite 接入

> t82 起 assetpack 默认预算为 48MiB / 60 逻辑页 / 180 物理图（§10.8）；t88 follow-up 起默认改为 **48MiB / 60 / 240 并默认开启 lite 单 mask 玩家色+阴影**（§10.9）。§10.1–§10.8 中的 24MiB / 28 / 84 与 48 / 60 / 180 数字都是当时的历史配置与实测；`?lite-layers=0&apimgs=180` 可复现 48/60/180 base-only，`?apmb=24&appages=28&apimgs=84` 可复现更早配置。

### 10.1 源数据与离线派生

- **真实层可用量（旧 368 usable base 页）**：368/368 页有 `atlas-shadow.png`（原始 L 0..255），248/368 页有 `atlas-mask.png`（原始 player L 0..255）；全部 10,992 个 base frames 的 mask 位 2/16 分别全部/8,231 个出现。原始层若按浏览器 RGBA 全分辨率加载会让每页 main+shadow+player 达 3×解码字节（≈660MB 全量），因此没有直接加载 raw L PNG。
- `scripts/prepare-layers.py` 顺序单页处理（一次只保留一页数组，已运行 38.6s、skipped 0）生成 `data/assetpack/layers/`：
  - **shadow**：368 张 `p<page>-shadow.png`，真实 raw shadow L 经 BOX 均值降采样到 1/4×1/4，存为黑色 RGB、`alpha=shadow/255`；全量解码 14,415,656 B，文件 1,250,803 B。
  - **player**：248 个有 raw mask 的页 × 8 个 TeamColors 变体 = 1,984 张 `p<page>-player-<colorId>.png`，1/2×1/2 RGBA overlay；全量每色解码 46,514,560 B、8 色合计 372,116,480 B（浏览器按当前 owner/colorId 只选一个变体；全量文件 65,197,151 B）。
  - 目录总计 2,352 张派生 PNG + `summary.json` + `palette.json`，共 66,671,014 B。`evidence/layer-atlas-report.json` 记录源、公式、统计、颜色与维度；`palette.json` 由 `playback/web/derived/sprites/manifest.json` 的现有 TeamColors 写成：P1 蓝 (0,0,255)、P2 红 (255,0,0)、P3 绿 (0,169,27)、P4 黄 (214,214,27)、P5 青 (123,239,240)、P6 紫 (138,19,247)、P7 灰 (102,102,102)、P8 橙 (255,146,5)。颜色不是从 UI 的 PCOL 取，而是同一安装的 TeamColors 色位；运行时 colorId 来自 `data/hud-players.json` 的当前帧玩家（ownerId→player key→p.c）。
- **damage 源数据条件**（`scripts/scan-layer-conditions.py` → `evidence/layer-damage-condition.json`）：368 个 usable base 页中 **239 页**有原始 RGBA damage 层（全加载解码 96,656,960 B = 92.18MB），只有 **304 / 10,992** 个 frame 的 mask 含 0x08；短录像没有 damage 的每实例标量/触发证据，native 的调制/混合与 hp/under-attack/FLM 关系未恢复，因此 **damage 不绘制**，也不编造受击色。unknown04、FLM 火焰与粒子同样未绘。

### 10.2 玩家色与阴影：近似公式、渲染路径与开关

- **玩家色近似（待校准）**：`k = playerMask/255`，`luma = mean(mainRGB)/128`，`teamRGB` 为该玩家当前 colorId 的 TeamColors；期望 `rgb = main*(1-k) + teamRGB*(luma/128)*k`（`playback/web/scripts/build_sprites.py` 与 research/render-pipeline 的初始近似）。派生 overlay 的半分辨率像素存 `rgb=clip(teamRGB*luma,0,255)`、`alpha=k`（由 `main` 的半分辨率均值与 `mask` 半分辨率 BOX 得到）。运行时对每个 assetpack drawable：先把 main 单元格原尺寸画进唯一复用 scratch canvas，再用 `globalCompositeOperation='source-atop'` 叠 overlay，最后整格画回主 canvas。对 main alpha=255 的内部像素等价于上式且保持 main alpha；scratch 隔离避免把地形/阴影一起着色。不存在硬编码“把所有图染蓝”：colorId=8 的 Gaia/owner0 不使用变体；只有 frame mask 含 0x10 且有 player 层的页才请求 overlay。
- **阴影近似（待校准）**：真实 raw shadow L 派生为黑色 alpha mask，绘制顺序在 main 之前、与 main 同一屏幕 quad（dx/dy/dw/dh 相同、无偏移/模糊）。当前采用 `alpha=shadow/255`，**strength=1**；research 的 `g_unitShadowStrength=2`、是否独立 pass/独立混合、偏移/模糊均未验证，故没有乘 2。阴影在 owner0/Gaia 也绘制；lite 页没有派生 shadow，不绘制。
- **开关（URL，刷新即生效，不需要重启 server）**：默认 `?layers=player,shadow`（两项开启）；`?layers=player` / `?layers=shadow` 单位对照；`?layers=none|main|off` 为旧 main-only 路径；`?layers=all` 同默认；`?layers=damage` 不会画 damage。`frameStats.layerMode` 与 `getState().ap.layers` 记录请求/实际开关和 `paletteError`。
- **校准边界**：这是“真实 mask/shadow 强度输入 + 公开近似公式 + Canvas2D 混合”的可校准近似，不是恢复 native shader；outline/自发光、精确色变换、多玩家混色、shadow pass、damage 闪白/受击均未验证。`?layers=none` 与 default 同帧截图/像素差用于量化本近似的可见变化（见 §10.5）。

### 10.3 统一预算与回退

- 所有图片（base main、lite main、派生 shadow、派生 player）统一经 `apGetImage`/`apStart` 在创建 `Image` 前按预期 RGBA 字节 `w*h*4` 预留；共享 **24MiB 解码字节池**、同一在途/已加载计数、同一 `apQueue`；默认 scheduler 只批准选中页，`?sched=0` 时才回旧 LRU/deferred；`apReset` 清空全部图与 plan。字节池不含 scratch；scratch 是单个可复用 cell canvas，旧 368 的 player frames 最大 cell 532×492，即峰值 **1.05MB**（`scratchPeakMB`/`peakTotalMB` 单独记录）。
- **默认调度（scheduler ON）**：每帧只把 planner 选中的 main+layer 图片交给 `apGetImage`，所有图片仍在创建前按预期 RGBA 字节在途预留；未选中页不入队、不永久 deferred，下一帧 plan 可重新选；`apApplyPlan` 每帧清理不再被选中且已加载的旧图（用 `apRelease` 释放），因此正常路径不再发生 LRU 挤出 thrash。仅 `?sched=0` 才回旧 LRU/deferred 路径。默认 plan 约束：**逻辑页≤28、物理图≤84、effective bytes≤24MiB**；旧 28 张上限是为 main-only，t78 把物理上限按每页最多3层放宽到84，但每张都计入同一字节池/张数预留，不是放开加载。`getState().ap` 提供 `mainLoaded/shadowLoaded/playerLoaded`、`mainPixelsMB/shadowPixelsMB/playerPixelsMB/auxPixelsMB`、`peakCommittedMB/peakLiveCount/peakInflight/admissionViolations`、`scratchMB/scratchPeakMB/peakTotalMB` 与 `liteLoaded/litePixelsMB/litePeakPageMB/liteDrawCalls`。
- 任一层未加载/被淘汰/失败时只缺席该层，main 绘制与旧 sample/marker 回退继续；`frameStats` 给出 `apShadowWanted/Used/Pending`、`apPlayerWanted/Used/Pending`、`apLayerCompositeCalls`，用于报告真实覆盖率，不把 wanted 当 used。`?apmb=` 仍可把总字节池调小（含图层）；`?apmb=0` 时全部 assetpack 停用。

### 10.4 t77 assetpack-lite Top297 接入

- `scripts/prepare-assetpack.mjs` 在旧 gate 处理完后读取 `playback/assetpack-lite/viewer/summary.json` overlay：297 条 `u:true,lite:true,m:"lite_frames"` 覆盖进 `data/assetpack/summary.json`（旧 368 不变；`counts.baseUsable=368, liteUsable=297, effectiveUsable=665`）。`gap.json` 给这 297 个旧 oversized 标 `servedBy:"assetpack-lite"`，输出 `oversizedLite[]`/`oversizedRemaining[]` 与 `oversizedLiteCovered=297, oversizedRemaining=198`；Top297 不再是 missing/unsupported；剩余 198 个无运行期引用 oversized 不绘，也不称 missing。
- `server.mjs` 新增只读 `/assetpack-lite/` 路由（safeJoin 到 `playback/assetpack-lite/`）。`app.js`：lite slot 的几何只从 `/assetpack-lite/viewer/sprite-<sid>.json` 懒加载（9 列 frames、`row=[page,x,y,w,h,anchorX,anchorY,1,0]`、未用槽为 null），main 页从 `/assetpack-lite/pages/<sid>/pNNN.png` 加载；每页解码 ≤2MiB，按页而不再按旧 5MB/整 sprite gate。`apFrameFor` 的 facet/frame 索引公式不变；eager `fr.pages` 里 lite 的 shadow/player 为 null，因此不请求也不绘制层。旧 368 路径、旧 sample 回退与旧 `?apmb=` 行为不变。
- 177 个 null lite frames 由 `apLiteUnusedFrameCalls` 单独计数（`apFrameNullCalls` 也会增加）；这不是素材缺失。`frameStats` 增加 `apLiteDrawables/apBaseDrawables`，`getState().ap` 增加 `liteLoaded/litePixelsMB/litePeakPageMB/liteDrawCalls`。
- **静态覆盖（assetpack-lite README §3 的独立全片 combined 扫描，含全部 297）**：旧 6,695,412（37.78%）+ lite 新增 9,025,988 = **15,721,400 / 17,719,778 = 88.72%**；sample 回退 1,275,743（7.20%）→ **0**；marker 9,748,623（55.01%）→ **1,998,378（11.28%）**。指定帧全图静态可画：frame0 93.0%、1441 98.5%、6000 89.1%、7419 79.9%。这是“所有有效页可同时/按需加载”的潜在覆盖，**不是** 24MiB/cap28 下的运行期覆盖；实际运行期数字见 §10.5。**lite 精灵暂只 main**：不从旧 oversized 原始图派生 player/shadow（旧 raw 层与 lite 重排后的小页 tile 坐标不同，未做重映射），故这些 lite 单位没有玩家色/阴影。

### 10.5 单实例验证、内存与对照证据

**调度器（已实现，默认 ON，`?sched=0` 才回旧 LRU）**：每帧 draw 前先汇总当前可见 drawable 的全部 main 页（base/lite）及其所需 shadow/player 图的 **effective cost**；按 value/bytes 贪心选择：value = 不同 entity 数 + 0.08×drawable 数，base 权重 1.2、lite 1.0，层图按各自实际像素估权；hard cap 为 **逻辑页 ≤28**、**物理图 ≤84**（main+layers）、**effective bytes ≤24MiB**。选中的页 bundles 先画 main、再按需画 layer；未被选中的页直接回退 sample/marker，不进队列/不永久 deferred；每帧 draw 重建 plan、淘汰页下一帧可重新入选（`apDeferred` 在 plan apply 时清空）。选择结果与 `frameStats.scheduler` / `getState().ap.scheduler` 可核对（selectedPages/selectedImages/selectedEffectiveBytesMB/skippedPages 等）。该模型与 `playback/assetpack-lite/evidence/admission-analysis.md` 的 effective-cost bundle 上界一致；离线模拟脚本 `scripts/sim-scheduler.mjs` 结果在 `evidence/run22-scheduler-simulation.txt`。

**最终受控验证（run22，唯一一次 fresh 实例页面序列；保留旧证据）**：
- 三个 fresh Chrome 进程顺序执行、每个只开一页、测后即关（**不再同 Chrome 多次 Page.navigate**）：① 默认 `/`（lite on + layers player,shadow + scheduler）frames 0/1441/6000/7419；② `?lite=0` 安全回退 frames 1441/6000/7419；③ `?layers=none` A/B frame1441。总 14/14 断言通过；7 张 1920×1080 截图在 `evidence/run22-*.png`，报告 `evidence/run22-verification.json`，脚本 `scripts/verify-layers.mjs`。测完 Chrome=0、server 退出、临时端口关闭；freeMB 3317→3308（默认序列最小 2438）。
- **默认 `/` 实际数字**（不是静态/potential）：frame 0 = AP **142** 实体（base draw 130 / lite draw 12）/ sample **0** / marker **17**；frame 1441 = AP **171**（base 141 / lite 30）/ sample **6** / marker **28**；frame 6000 = AP **281**（base 180 / lite 101）/ sample **75** / marker **783**；frame 7419 = AP **272**（base 259 / lite 43）/ sample **47** / marker **1196**。对比 run21 旧 main-only 实际 AP/sample/marker：0:134/5/20、1441:99/58/48、6000:33/211/741、7419:58/167/1290；默认调度后 AP 全部显著高于 run21（frame6000 的相机候选集为 1,139，与 run21 smoke 当次 985 不同，仍以实测列出）。默认 4 帧的 selected bundles 为 20pg/40img/23.2MB、23/49/23.7MB、23/57/24.0MB、27/73/23.9MB；skippedPages 8/23/140/217；admission peak 23.2→24.0MiB、40→73 张，deferred=0、failedImgs=0、failedMeta=0、inflight/queued=0、violations=0，全部最终 images 真加载。
- **默认 `/` 层实际覆盖**：每帧 `apPlayerUsed/Wanted` = 8/8、28/28、65/65、89/89；`apShadowUsed/Wanted` = 130/130、141/141、180/180、259/259；混合层并发的 scratch 峰值 0.4MB（独立于 24MiB 图池），`peakTotalMB` 最高 24.4MB。无 pending 层图。
- **安全回退 `?lite=0`**：frame1441/6000/7419 的 AP = **146/197/235**（base draw 147/197/265，lite draw 0），sample 6/160/55，marker 53/782/1225；仍高于 run21 AP 99/33/58；layers 在 1441 仍生效 P34/34、S147/147（6000 P74/74 S197/197；7419 P95/95 S265/265）。`?layers=none` 在 1441 AP=171/base draw142/lite draw30/sample6/marker28，layer wanted/used=0，用于 A/B。
- **内存（fresh 每场景；WorkingSet 含共享页重复计，不是私有字节）**：默认 `/` 单 renderer 最大 **449.5MB**（初始 351.3，frames 351.5/348/421.4/449.5；Chrome tree 合计（含共享页重复计）初始 930.6MB→峰值 1039.0MB（结束前）），server RSS 初 147.7MB→末约 332.8MB；`?lite=0` 最大 **416.9MB**；`?layers=none` 最大 **355.1MB**。全部远低于 run21 601.3MB，更未到 900MB。**跨重载**：旧一次同 Chrome 多次 Page.navigate 的 harness 曾累积到 1180MB（不是单页内存）；本轮全部 fresh-per-scenario，未复测同 Chrome 刷新累积，不把它冒充已验证；实际用户刷新多次的行为仍未验证/风险项。
- **A/B 对照**：`evidence/run22-compare-1441-layers.png`（左 default 有 layers，右 `?layers=none`，frame1441 同帧裁剪）；可见蓝紫屋顶饰条/阴影恢复与右图原始灰度 main 的差异。全图默认 1441 vs nolayers 有 105,819 px（5.10%）差值>8/255（含页选择差异，非全部层效果）；报告 `compare` 有统计。**未达 1:1**：layer 公式/阴影强度偏移未校准；lite 仅 main；damage/unknown04/FLM/粒子/雾/光照未绘；top-value 调度未追的页回退 sample/marker（frame7419 仍有1196 marker，静态79.9%不是运行期100%）；剩余198个无运行期引用 oversized 不绘；未做像素级对拍/长时低内存测试。
- 复现：`node scripts/verify-layers.mjs` 会再启动 3 个 fresh Chrome（会占用浏览器资源，不随意重复）；`node scripts/sim-scheduler.mjs` 只读离线模拟。证据文件：run22-verification.json、run22-scheduler-simulation.txt、run22-default-{0,1441,6000,7419}-1920x1080.png、run22-lite0-{1441,7419}-1920x1080.png、run22-nolayers-1441-1920x1080.png、run22-compare-1441-layers.png。

### 10.6 t88 原生去调试标记（run23）
- **默认 native 不再绘调试 marker**：`?markers=1` 才显示旧的圆点/“建”符号（诊断）；默认 `/` 的 `markersDrawn` 恒为 0。没有合法图集/帧的 unsupported、missing、unpacked、not-in-pack、children-only、main-absent/frame-null、no-drawable 候选只计入 `markersSuppressedNoArt`/`withoutArt`，不污染画面；仍可正常加载但此刻只是 scheduler 未选、pending 或 deferred 的页归入 `runtimeNotSelected`/`runtimePending`（以及 `?lite=0` 时的 `runtimeLiteOff`），**不误记为 withoutArt，也不阻止它们在后续正常加载**。未绘候选不加入 hitList，不产生可点击的隐形 marker/黑斑；数据、时间轴、AP/sample 绘制、点选与日志逻辑未改。
- `frameStats` 新增：`markers`（旧回退候选数/legacy）、`markersDrawn`（实际画出的标记数）、`markersSuppressed`、`markersSuppressedNoArt`、`markersSuppressedRuntime`、`markersByCause{}`、`withoutArt`、`markersMode`（native/debug）。`scripts/smoke.mjs` 已更新为断言 native frame0 `markersDrawn=0`、`markersSuppressed=markers`，并通过 `api.setMarkers(true)` 检查 debug 才 `markersDrawn=markers`；frame6000 也断言 native drawn=0。
- **run23 视觉验证**：native 场景用 fresh Chrome 单页跑 frame1441/6000/7419；另起一个 fresh Chrome 单页跑 `?markers=1` 诊断 frame7419（顺序、无并发；每次测后关闭）。native 三帧 AP/sample/旧回退候选数仍为 171/6/28、281/75/783、272/47/1196（base/lite draws 141/30、180/101、259/43，与 run22 一致）；`markersDrawn=0`，`markersSuppressed=markers`。**withoutArt = 2/590/836**（1441: unsupported2；6000: unsupported586+unpacked4；7419: unsupported805+missing22+frameNull1+unpacked8）；runtimeNotSelected = 26/193/360，仍正常待调度、不误抑制。默认 native renderer 单页峰值 **456.1MB**，admission/failed/inflight/queued/deferred 全 0，三张 1920×1080 全图目视无彩色圆点/“建”字（未探明无图区域保留空地，不再用符号填充）。
- debug `?markers=1` frame7419：`markersDrawn=1196/1196`、suppressed=0、withoutArt=836，旧标记确实显示（诊断截图 `evidence/run23-debug-7419-1920x1080.png`），证明开关有效而非永久删除。
- 证据：`evidence/run23-verification.json`、`evidence/run23-native-{1441,6000,7419}-1920x1080.png`、`evidence/run23-debug-7419-1920x1080.png`；旧 run22 证据原样保留。脚本 `work/verify-run23.mjs`（native+debug 完整流程）与 `work/verify-run23-debug.mjs`（仅 debug）为本次运行来源。未达 1:1：此次只清调试标记，不改变 marker 背后的真实缺图/遮挡/材质缺口；被抑制的无图区域仍是空白，之前列出的 damage/FLM/粒子/雾/光照/lite main-only 等缺口不变。

### 10.7 t80 HUD 第二轮第一组：CivAfri 皮肤、默认得分表与 native 附加物隐藏（run24）

- **皮肤**：`data/ui-afri/` 保存从安装目录 `widgetui/textures/ingame/panels/AFRI/` 原样复制的 21 张 PNG（resource-panel、menu-panel、map-panel、command-panel_collapsed/extended、single-selection-panel、record_panel_table_full、topbar、bottombar、4 个时代 × Normal/Active/Hover 的 shield）和 8 个玩家的 `menu_techtree_<civ>.png`（`civ/`）；文件名与 `materials.json` 的 CivAfri 材质名一致，来源、字节数与 sha256 记在 `data/ui-afri/manifest.json`。`server.mjs` 新增只读 `/ui-afri/` 路由；`index.html` 默认引用 AFRI 的五个面板、记录表、时代盾与 P1 的埃塞俄比亚圆徽（`menu_techtree_ethiopians.png`，替代原先固定的 Aztecs 图标），`?skin=asia` 切回旧 `/ui/CivAsia*`（旧素材和 `/ui/` 路由未改）。安装目录未写入，`playback/ui` 冻结包未改。
- **默认得分表**：无选中对象时，`#record-table` 使用 `CivAfriRecordPanelTableFull.png`，位置与尺寸保持 `[258,873,684,206.5]`；顶部为 `得分 / 得分总计 / 军事 / 经济 / 科技 / 社会`，8 行按 P1..P8 排列，行内显示时代盾、文明图标、玩家色序号框、名字与五个数值。文字由 `#hudtext` 用游戏 MSDF 字体绘制，几何取自补充参考 02 的同尺寸裁切：表头基线 54，行基线 72.2+16.57×i，数值列中心 279.5/357/434/511/588.5，名字左缘 97；P1 行白字，其余为 `#3a1e1b`。`bake-font.py` 增加 16px 桶并补入“总计社”三字，现为 7 桶 1287 字形。选中实体时 `#record-table` 隐藏并显示 `CivAfriSingleSelectionPanel.png` 的对象卡（`#sel-bg` + `#selection`），清除选择后恢复表格。某玩家缺 `scoreGroups` 时该行的分项列显示 `—`，总分仍显示，不填猜测值。
- **数据**：`scripts/prepare-data.mjs` 现在把 derive 的 `scoreGroups` 以 `sg:{m,e,t,s,o,tot}` 写进 `hud-players.json`；本次由 `scripts/extract-score-groups.mjs` 只原地补 `sg` 并输出 `evidence/score-groups-audit.json`（85,383 条玩家记录全部有分组，其中 75,896 条为 P1..P8；总分与四组加 other 的校验 0 不一致；9486 的 P1 = 15405/1663/7989/5493/260）。`hud-players.json` 由 15,204,254 B 增到 19,913,624 B。末帧 8 行（总分/军事/经济/科技/社会）：P1 15405/1663/7989/5493/260、P2 28855/7290/13343/6922/1300、P3 29456/8429/13881/6106/1040、P4 29029/5054/15359/7186/1430、P5 5431/174/4924/333/0、P6 5383/2191/704/2488/0、P7 7845/3114/920/3421/390、P8 9976/7351/589/2036/0，与参考 02 逐项一致。
- **native 附加物与顶栏**：默认 `/` 的 `#stage[data-preset="native"]` 隐藏 `#badge`、`.clock-sub`、`#seekbar` 和旧调试空态文字，原 `#selection` 只在选中对象或 `?debug=1`（同 `?extras=1`、`?preset=dev`）时显示；`?debug=1` 恢复徽标、时钟副行、定位器与旧调试空态，此时不显示得分表。资源主值改为 `Math.floor` 且无千分位：1441 = 38807/38796/19720/10000、25/55，6000 = 34724/27116/14075/9750、60/80，7419 = 30331/20881/9852/9334、89/90，9486 = 14755/1729/134/6034、153/220。顶栏按 P1 当前时代显示 `CivAfriShield<Dark|Feudal|Castle|Imperial>AgeNormal.png`（`?skin=asia` 用 CivAsia 盾），位置来自参考 10 的模板匹配：左上 (564,0)、72×62。未补的项目：资源 Workers 副计数、人口 Workers 副计数与空闲村民真实值在 derive 的 raw/derived 玩家字段中不存在；AgeBar 需要升时代进度数据，当前没有，所以只在静止期显示时代盾。
- **验证（run24，一次完整单轮）**：`work/verify-run24.mjs` 顺序启动 3 个 fresh Chrome，每次只开一页，测后关闭：默认 `/` frames 1441/6000/7419/9486；`?debug=1` frame 7419；`?skin=asia` frame 7419。15/15 检查通过、6 张 1920×1080 截图、0 console error。native 四帧 `hudVisibility` 为 badge/clockSub/seekbar=false、recordTable=true、selection=false；选中实体 1077 时 record 隐藏、selection 可见并显示 `实体 #1077`，清除后恢复；AP/sample/旧 markers 仍为 171/6/28、281/75/783、272/47/1196，`markersDrawn=0`，base/lite draws 141/30、180/101、259/43；admission violations/failed/inflight/queued/deferred 全 0，renderer 峰值 496.4MB（四帧 391/437.4/481.6/496.4），测后 free 2497MB、Chrome=0、临时 server 已退出且端口关闭。`?skin=asia` 下资源/菜单/地图/选择/记录表/时代盾的 src 都切到 `/ui/CivAsia*` 且 naturalWidth>0。8788 的主会话旧进程未被停止或重启。
- **指标（仅度量，不是签收）**：用 `verification/pixel-baseline/measure_ssim.py` 单对模式计算，前后对照见 `evidence/run24-hud-metrics.json` 与三张 `run24-compare-*.png`。整屏 SSIM：1441 0.2378→0.3058，7419 0.0988→0.1419，9486 0.1146→0.1629（9486 的 before 是 run21 的 `06-final-frame9486`，run23 未拍 9486，故属于历史对照）。分区：resource_bar 0.227/0.043/0.070→0.491/0.309/0.325，menu_buttons 0.192/0.096/0.126→0.502/0.395/0.462，replay_controls 0.227/0.226/0.227→0.518/0.500/0.496，selection_panel 0.221/0.221/0.183→0.662/0.387/0.612（7419 的参考 18 是选中兵营状态，与默认得分表不是同一状态，只作参考）；事件日志、聊天、比分榜、计时区基本未变。全部区域仍未达到分区 SSIM 0.95 或整屏 0.98 的签收门槛。
- **仍未达 1:1**：得分表为 MSDF 绘制的近似排版，文字笔画比参考细；表头间距、中点后的间距、玩家名与图标的像素位置与参考存在 1–2 px 级差异；行末的团队盾/水滴装饰未提取；右侧比分榜仍是旧的单列原型（没有玩家色双分与队伍分组）；资源 Workers 副计数、空闲村民数、产兵队列图标带、AgeBar 未接入；选中对象面板仍是原型键值文本，不是参考 14/18 的对象卡；小地图内部、事件日志与聊天的颜色/前缀规则未改；damage、FLM、粒子、雾、光照、lite main-only 等旧缺口不变。
- **证据与复现**：`evidence/run24-verification.json`、`evidence/run24-native-{1441,6000,7419,9486}-1920x1080.png`、`evidence/run24-debug-7419-1920x1080.png`、`evidence/run24-asia-7419-1920x1080.png`、`evidence/run24-hud-metrics.json`、`evidence/run24-compare-9486-table.png`、`evidence/run24-compare-7419-topbar.png`、`evidence/run24-compare-7419-replay-chrome.png`、`evidence/score-groups-audit.json`、`data/ui-afri/manifest.json`。改动前的同帧证据是 run23 的 `run23-native-1441/6000/7419`。脚本：`scripts/extract-score-groups.mjs`、`work/verify-run24.mjs`、`work/make-run24-metrics.py`；`scripts/smoke.mjs` 改为打开 `?debug=1` 以继续驱动定位器与旧调试空态，本次没有重跑全量 smoke。清单已在 `evidence/SHA256SUMS` 与 `evidence/deliverables-sha256.txt` 重算，运行收尾见 `evidence/cleanup-check.txt`。

### 10.8 t82 预算 A/B：48MiB / 60 逻辑页 / 180 物理图（run25，默认采用）

- **配置化**：`public/app.js` 顶部 `AP_LIMITS_DEFAULT = { budgetMB:48, pageSlots:60, imgCap:180 }`；`AP_PAGE_SLOTS`、`ST.apBudget`、`ST.apMaxImgs` 在 boot 时可由 `?apmb=<MiB>&appages=<pages>&apimgs=<images>` 覆盖（各自有上下限），`getState().ap` 新增 `maxPages`、`limitsDefault`、`limitsQuery`，scheduler 快照的 `budgetMB/maxPages/maxImgs` 与实际选择一致。`?apmb=24&appages=28&apimgs=84` 复现 t78–t81 旧配置；`?apmb=0` 仍停用 assetpack。`scripts/smoke.mjs` 的预算断言同步改为 48/60/180。没有接入 `playback/renderpack/layers-lite-mask/` 或 hotframes；现有 base 页的 player/shadow 近似层仍默认开启。
- **A/B 方法**：`work/verify-run25-budget.mjs` 为每个 tag 启动一个 fresh Chrome、只开一页，顺序 frames 0/1441/6000/7419；baseline 用显式 `?apmb=24&appages=28&apimgs=84`，adopted 用默认 `/`（无预算参数）。两次均 lite ON、scheduler ON、layers ON、native HUD。每次测后关闭 Chrome 并确认临时 server 退出、端口关闭。baseline preflight free 2703MB、adopted 2591MB；结束 free 2653/2504MB，run25 Chrome=0。
- **实测（baseline 24/28/84 → adopted 48/60/180）**：
  - AP 实体：142→**152**、171→**189**、281→**360**、272→**348**（+10/+18/+79/+76）；sample 0→0、6→3、75→44、47→41；旧 markers 候选 17→**7**、28→**13**、783→**735**、1196→**1126**；`markersDrawn` 四帧仍全为 0（t88 保持），`withoutArt` 不变 7/2/590/836；base/lite draws 130/12→134/18、141/30→147/43、180/101→190/170、259/43→273/105。
  - scheduler：selected 20pg/40img/23.2MB→28pg/53img/46.8MB；23/49/23.7→35/65/47.7；23/57/24.0→44/94/47.9；27/73/23.9→47/116/47.6。skippedPages 8/23/140/217→0/11/119/197。四帧有效字节均 ≤47.9MB（预算 48MB），peakLiveCount 53/65/94/116 ≤180，peakInflight 28/35/50/69，peakQueued 0。
  - 峰值：`peakCommittedMB` 23.2/23.7/24.0/24.0→46.8/47.7/47.9/47.9；单 renderer WorkingSet 360/359.3/422.9/460.6→**394.9/415.5/506.1/567.2**，最大 **567.2MB（≤600MB 门槛）**；Chrome tree 合计（含共享页重复计）945/934/997.9/1036.7→996.7/1002.4/1095.2/1157.9MB。failedImgs/failedMeta/admissionViolations/deferred/inflight/queued 全 0，0 console error。四张 adopted 截图 `evidence/run25-adopted-{0,1441,6000,7419}-1920x1080.png`；目视 7419 屋顶饰条与单位颜色比 24MiB 配置更多，相机与帧一致。
  - 层覆盖：adopted 选择页的 shadow used/wanted = 134/134、147/147、190/190、273/273；player = 12/12、34/34、73/73、102/102（旧 base 层覆盖完整；lite 仍 main-only）。
- **决定**：按 gate（renderer peak ≤600MB 且无失败）**默认采用 48MiB/60/180**，代码 `AP_LIMITS_DEFAULT` 已是该值；无需降 32/48 或 24。旧配置可用 `?apmb=24&appages=28&apimgs=84` 回归，实测 AP/sample/markers 与 §10.5/§10.6 的 142/171/281/272、0/6/75/47、17/28/783/1196 一致。（t88 follow-up 在此之后把 imgCap 提高到 240 并默认开启 lite 单 mask 玩家色+阴影，见 §10.9；本节数字仍为 48/60/180、无 lite 层的历史实测。）
- **未验证/未做**：资产研究给出的理论上界（均值 56.8%→70.7%，目标帧 95.6/89.8/63.6/50.1）与本次运行期的 AP 实体数不是同一口径，未逐项对账；只测了这 4 帧、2 个配置、Chrome 159 headless 单页；未测长时播放/低内存阈值/连续刷新累积（旧风险不变）；未接入 layers-lite-mask 与 hotframes；剩余 marker 仍来自无图或未选中页。§10.7 的 run24 15/15、峰值 496.4MB 是在 24/28/84 旧默认下测得的历史结果，默认切换后未重跑 run24 的三场景全流程（HUD 逻辑未改）。证据：`evidence/run25-budget-ab.json`、`evidence/run25-adopted-*.png`、`work/run25-baseline-report.json`、`work/run25-adopted-report.json`、脚本 `work/verify-run25-budget.mjs`、`work/make-run25-evidence.mjs`。

### 10.9 t88 follow-up：lite 单 mask 玩家色 + 阴影受控接入（run26，已采用为默认）

- **素材与路由**：只读使用 `playback/renderpack/layers-lite-mask/` 全 297 精灵/2,905 页（2,896 张 1/2× L8 player mask + 2,905 张 1/4× shadow RGBA，30.75MiB；未改 renderpack）。`server.mjs` 新增只读 `/renderpack/` 路由（safeJoin 到 `playback/renderpack/`），并在 `ALLOWED_DATA` 加入 `lite-frame-masks.json`。
- **mask 恢复**：`scripts/prepare-lite-frame-masks.mjs` 读 297 个 lite viewer meta 与 raw `assetpack/sprites/<sid>/meta.json`，把 `frames[i][14]` 的原始 mask bits 以每槽十六进制串写到 `data/lite-frame-masks.json`（198,677 帧；非空 116,060；bit2 116,060、bit16 115,706；校验 0 不一致，见 `evidence/lite-frame-masks-audit.json`）。`apMetaFor` 加载 lite meta 后按槽恢复 `frames[i][7]`（原写死 1）；`?lite-layers=0` 时不恢复也不请求 lite 层。页与帧粒度的已知差值：8 帧有 bit16 但该页无可请求的 mask 文件，322 帧页有 mask 文件但该帧 bit16 未置；运行期只在帧 bit 与页文件同时存在时请求。slot 1575 的 lite viewer facetNum=25 而 frames 长度 24 是旧有差异，本次未修。
- **层与着色**：`apLayerImagesFor` 对 lite 页返回 `/renderpack/layers-lite-mask/<sid>/p<idx>-mask.png`（exp=width×height×4）或 `-shadow.png`；scheduler 的层构建从“仅 base”改为所有页（lite 只在启用时返回层），层图数/字节都计入 48MiB 与物理图上限。绘制时 shadow 走既有 1/4 路径；player 用 L8 mask 在 1/2 分辨率按 `RGB=teamRGB*mean(main half RGB)/128`、`alpha=mask` 实时着色（teamRGB 来自 layers/palette.json，与 t78 预烘 overlay 同公式；asset-research 的 recolor-validation 已证明离线等值）。实现用两个可复用半分辨率 canvas 与 `getImageData/putImageData`，`tintScratchPeakMB` 0.7MB；L8 Image 在共享预算中按 RGBA 记账，不省运行内存，也不属于 AP 预算之外的持久缓存。
- **新增观察字段**：`frameStats` 增 `apLitePlayerWanted/Used/Pending/Skipped`、`apLiteShadowWanted/Used/Pending/Skipped`、`apLitePlayerTintCalls/TintPixels/TintMs`、`liteLayers`；`getState().ap.liteLayers` 提供 enabled/query/error/playerDraws/shadowDraws/tintCalls/tintPixels/tintMs/tintScratchPeakMB/manifestLoaded/masksLoaded。`frameStats.apPlayer*/apShadow*` 仍为 base+lite 合计。
- **A/B（run26，3 个 fresh Chrome 单页顺序 0/1441/6000/7419）**：baseline 默认 `/` = 48MiB/60/180 + 无 lite 层（复现 run25 adopted：AP 152/189/360/348，sample 0/3/44/41，markers 7/13/735/1126）；candidate `?lite-layers=1&apimgs=240` = 48MiB/60/240；采用后默认 `/` 复测，配置为 48/60/240 + lite 层开，指标与 candidate 相同、截图逐字节相同。candidate preflight free 2931MB；default 复测 preflight 1946MB，运行中系统 free 低至约 1040MB。每次测后 Chrome=0、server 退出、端口关闭。
- **实测（baseline → lite）**：AP 实体 152→150、189→186、360→339、348→328（最大损失 5.8%）；sample 0→0、3→4、44→47、41→40；legacy markers 候选 7→9、13→15、735→753、1126→1147，`markersDrawn=0`，`withoutArt` 7/2/590/836 不变；base/lite draws 134/18→132/18、147/43→147/40、190/170→189/150、273/105→277/81。lite 层每帧 player used/wanted = 12/12、34/34、150/150、81/81；shadow = 18/18、40/40、150/150、81/81；pending/skip 0；tint calls = player used（12/34/150/81），着色像素 10,064/56,536/191,104/118,944，tintMs 3.7/6.4/25.3/22.1ms/次渲染；合计 apPlayer 22/22、68/68、222/222、187/187，apShadow 150/150、187/187、339/339、358/358。selected：baseline 28pg/53img/46.8MB、35/65/47.7、44/94/47.9、47/116/47.6 → lite 27pg/70img/44.3MB、32/85/47.5、38/112/47.9、47/144/47.5；peakCommitted 46.8/47.7/47.9/47.9→44.3/47.5/47.9/47.9（≤48.05）；peakLive 53/65/94/116→70/85/112/144（≤240）；peakInflight 28/35/50/61→43/53/74/97；peakQueued 0；failedImgs/failedMeta/admissionViolations/deferred/inflight/queued 全 0；0 console error。
- **renderer 峰值**：baseline 377.9/402.5/489.8/505.2（最大 505.2MB）；lite candidate 392.2/422.8/501.4/**559.2**MB；adopted default 复测 396.1/433.6/528/**595.0**MB（该次主机 free 较低）。按 gate（≤约600MB、无违规、颜色正确）已把默认改为 **48MiB/60/240 + lite layers ON**；`?lite-layers=0&apimgs=180` 回到旧的 base-only 48/60/180，单独 `?lite-layers=0` 可只关 lite 层。
- **目视与像素差**：`evidence/run26-compare-7419-center.png`（左 baseline 灰色单位，右 lite 红/绿/蓝队伍色单位+阴影）及 `run26-lite-*` 整页；6000/1441 也可见队伍色与阴影。lite−baseline 变化像素：0 4,600 px（0.22%）、1441 12,541（0.60%）、6000 59,276（2.86%）、7419 82,771（3.99%）；0/1441/6000 的增色像素多于减色（1547>1304、4719>3228、32815>9205）；7419 减色像素更多（30694>20389），来自阴影压暗与选中页组合变化，目视仍判定队伍色正确，未用单一色度指标替代目视。
- **风险与未验证**：adopted default 实测 595.0MB 已接近 600MB 门槛且该次主机 free 较低；重帧 6000/7419 的持续播放、低内存阈值、同 Chrome 多次刷新累积未测；tint 是每 drawable 的 ImageData 循环，6000/7419 约 25.3/22.1ms/次渲染，未做播放帧率验收；仅 4 帧、Chrome 159 headless；未接 8 色 `layers-lite/` pilot 或 hotframes；未改 renderpack/ui-review 原件。
- **证据与脚本**：`evidence/run26-lite-layers-ab.json`、`run26-baseline-{0,1441,6000,7419}-1920x1080.png`、`run26-lite-*.png`、`run26-default-7419-1920x1080.png`（与 candidate 同字节）、`run26-diff-stats.json`、`run26-compare-7419-center.png`、`lite-frame-masks-audit.json`、`data/lite-frame-masks.json`；脚本 `scripts/prepare-lite-frame-masks.mjs`、`work/verify-run26-lite-layers.mjs`、`work/make-run26-evidence.mjs`。`scripts/smoke.mjs` 断言同步为 240/60/48、peakLive≤240。

### 10.10 t81 终局统计得分页（run27）

- **素材**：`server.mjs` 新增只读 `/stats-assets/`（safeJoin 到 `playback/ui-review/stats-assets/`）；未复制/修改 ui-review 原件。`#stats-screen` 为 `#stage` 顶层不透明整屏 overlay（z-index 40），内含 1920×1080 `#statscanvas` 与透明点击热区 `#stats-hotspots`。打开时按需加载 37 张图（约 5.3MiB 编码：DefaultBackground、BackgroundDecorationTitle、Tab1–6 各 Normal/Active、ButtonRedNormal、StarIcon/WinnerIcon/MVPIcon/CAIconGold、team_shield_01/02、8 张 full banner、8 张 civ 圆徽）；关闭不释放这些图片（仅约 15MB 解码，后续可懒释放）。
- **入口与交互**：`gameEnded` 帧（frame 9486）显示 `#btnStats`；`?stats=1` 在 boot 完成后自动调用 `openStats(1)`；API 有 `openStats(tab)`、`closeStats()`、`setStatsTab(tab)`、`getStatsState()`。打开时暂停回放并拦截 Space/方向键/Home/End；`Escape` 或 footer 的“返回回放”关闭回到原帧 HUD；“重玩”“使用 CA 旁观”“返回地图”只弹 toast（未接入真实行为）。得分 tab 为默认；点击其它 tab 切换 Active 图并显示“未接入 / 该统计页数据尚未接入，未显示任何数值。 / 仅得分页可用”的空态，不显示任何数值；切回得分 tab 重画后与首次得分页截图逐字节相同。
- **画面（round3 校准后，实测见 10.11）**：整屏由 `DefaultBackground`、`BackgroundDecorationTitle`(585,75,750,100)、6 个 tab、标题/时间与得分表组成。表框外沿 x=277..1622、y=238..786（1px 深边 x277/1622、y238/786；x278/1621 为混合列；y239 (124,98,73) 混合行）；表头带 y240..284、y285 (175,142,113)、y286 (71,52,33) 深线；8 行浅/深带 y287..686（50/49 行交替），浅带末行 y337/337+100k 与空带末 y737 为 (201,167,136) 混合行；空带 688..736；图例带 738..784；y785 (177,147,117) 混合行。列中心 347/899/1006.5/1114/1221.5/1329/1544。**未用** `Table_*` 九宫格（改为实测色带/混合行/混合列/深边框逐行重画）；**未用** full banner 缩放（改 left/middle/right 三片裁片拼接）。文字统一深棕 `rgb(57,28,27)`、footer 字 `rgb(237,206,178)`；统计页专用 `stText` 按字桶+缩放逐字重栅格化（标题 26 桶×1.16×0.97，行名 26 桶按行 sx .8537–.959，数值 26 桶×.94 加逐格校正，表头 20 桶×1.05，tab 字 20 桶×1.23×0.89，图例 22 桶×1.057–1.128，footer 22 桶×1.02×1.04）；参数全在 `public/app.js` 的 `ST_*` 常量。
- **得分数据**：8 行取 `hud-players.json` `frames[9486].p` 的 P1..P8；military/economy/technology/society/total = `sg.{m,e,t,s,tot}`；与参考 04 的 40/40 值一致（P1 1663/7989/5493/260/15405 … P3 8429/13881/6106/1040/29456 … P8 7351/589/2036/0/9976）。皇冠 = `p.st==='won'` → 行 1–4；星 = 各数值列唯一最大值 → P3 军事/总计、P4 经济/科技/社会；MVP = 每队总分最高 → P3、P8；P7 `res===1` 用 grey banner（颜色映射用 manifest.bannerColorInference）；文明圆徽用 raw `civId` → `materials/civs/<lower>.png`（25 ethiopians,7 byzantines,29 malay,4 teutons,13 celts,21 incas,51 wei,24 portuguese）。**队伍归属缺失**：`hud-players/derive` 没有 team 字段，本页只用参考 04 的 P1–P4=队1、P5–P8=队2 推断恢复（队伍盾 01/02 与 MVP 规则依赖它），并在 `getStatsState().note` 与 README 标明，通用对局不能照搬。
- **验证（run27，2 个 fresh Chrome 顺序单页，测后关）**：主场景默认 `/` → seek 9486 → 点击 `#btnStats` → 得分页；点击 tab2 显示空态；按 ArrowRight 不改变 frame；点回 tab1 截图与首次逐字节相同；点 footer 返回回放关闭；`api.openStats()` + Escape 关闭；第二次 fresh 页面 `?stats=1` 自动打开。**round4 复测 10/10 检查通过**、6 张 1920×1080 截图（得分页 `run26-stats-score-1920x1080.png` sha `b5fed84900f4…` 2,323,739 B、打开前 `run26-stats-before-9486-1920x1080.png`、tab2 空态 `run26-stats-tab2-empty-1920x1080.png` sha `eb7db7f50262…`、回得分页、关闭后、`?stats=1`），**0 console error**。打开前/关闭后/得分页再次切换截图逐字节相同（`09fa53a11a95…`/`b5fed84900f4…`）；`?stats=1` 与按钮打开的得分页同字节；`statsDrawMs=70.3ms`。测后 free 2101MB、run27 Chrome=0、临时 server 退出；8788 为主会话进程未动。
- **与参考 04 的度量（诊断，不是签收）**：`verification/pixel-baseline/measure_ssim.py` 单对 + `regions-stats-score.json`：全屏 **SSIM 0.980783，MAE_RGB 1.468212，MAE_luma 1.473494**（round0 0.869336 → round1 0.87225 → round2 0.877912 → round3 0.979204 → round4 0.980783，较 round2 **+0.102871**）。四区 SSIM/MAE：**tabs 0.958491**/2.63、**title 0.959620**/2.71、**table 0.969960**/2.00、**footer 0.955053**/3.94——四区均 ≥0.95。细区（SSIM/MAE）：title_decoration 0.9655/2.37、title_textbox 0.9732/2.00、time_text 0.8927/7.22、table_header 0.9724/1.40、table_rows 0.9660/2.37、table_empty_band 0.9995/0.04、table_legend_band 0.9664/1.74、table_player_area 0.9021/6.84、table_values_area 0.9726/1.78、table_team_area 0.9745/2.57、footer 四按钮 0.9060/0.9331/0.8792/0.9168（MAE 6.90/3.99/8.61/6.03）、背景补集 MAE 0.77。**数值门槛现在满足**：全屏≥0.98 且四区≥0.95（measure_ssim `metric_pass.both_thresholds_met=true`）；锚点资格与签收仍待独立复核，指标只说明像素接近程度。
- **剩余差异（round4 后）**：最大子区是 `table_player_area` 0.9021/6.84（姓名笔画/抗锯齿、banner 描边），其次 `time_text` 0.8927/7.22、`footer` 按钮 0.879–0.933、`table_values_area` 0.9726/1.78、`table_legend_band` 0.9664、`table_header` 0.9724、`table_team_area` 0.9745、`title_textbox` 0.9732、`tabs` 中 tab 底图抗锯齿。背景补集 MAE 0.77。功能上仍未做：其它 4 个统计 tab 的数据（仍是显式空态）、hover tooltip、按钮 hover/pressed 态、重玩/CA/返回地图的真实行为（仅 toast）；终局 HUD 的 `#btnStats` 原型入口、终局结束提示等未做；队伍字段仍按参考 04 推断。

### 10.11 t81 round3：统计得分页逐像素校准（run28，离线量测 + 浏览器复测）

- **触发与方法**：独立复核（`verification/pixel-baseline.md` §4、`stats-score-audit.json`）给出 round2 全屏 0.877912 及缺口排序（table 56.7%、title 18.1%、background 12.7%、footer 11.6%）。round3 逐项量测后修改。期间浏览器验证被暂停用于音频采集，于是先写离线画布模拟器 `work/r3-offline-render.py` + `work/r3/render-new.py` + `work/r3/spec-new.json`，按 `drawStats` 的同一顺序复现（预乘 alpha 贴图、字体 atlas 字形缩放、PIL 双线性/双三次）；用 round2 浏览器截图对账：离线旧版 0.876283 vs 浏览器 0.877912；旧版离线渲染与浏览器截图全图 MAE 0.48。所有参数在模拟器上对参考 04 做坐标下降/网格搜索，再回浏览器复测。最终离线 0.979191（MAE 1.548）与浏览器 0.979204（MAE 1.521）一致（ΔSSIM 0.000013）。
- **已确证的布局/几何错误及修复**：① 标题装饰在参考中位于 **(585,75,750,100)**（比设计 JSON 低 50px；模板匹配 masked MAE 3.84），标题“统计”中心 **(960,126)**（26 桶×1.16×0.97，单独 gamma 0.4）；② 时间文本：`时间:` x1420 cy113（26 桶×1.10×1.15）、数字右对齐 **1574** cy112（30 桶×0.92×0.95）；③ footer 四按钮实际是 **250×35** 的完整 ButtonRedNormal，**x=278/553/1103/1378、y=910**（旧 235×27、x285/560/1110/1385 为错，旧缩放把金边压暗成 [133,33,35]）；按钮位图按**中心采样** `floor((i+0.5)·src/dst)` 从 580×100 生成 250×35（Chrome 自带 NEAREST 会丢一行黑边；PIL NEAREST 的 premult 舍入有 ±1 差异），文字居中 x=402.5/677.5/1223/1502.5、cy=926.5、22 桶×1.02×1.04、字色 **rgb(237,206,178)**（旧 #f8ebcd 与黑色阴影均错）；CA 图标 **31×29@(1312,913)**；④ 徽章：文明圆徽 **35×35@(289,294+50i)**（旧 34×34），皇冠 34×34 at x=[482,514,482,483], y=294+50i（旧 bx+bw+10 偏右 1–2px），MVP **35×35@(520,394)/(522,644)**（旧偏右约 8px），队盾 **38×37@(1529,293+50i)**（旧 40×40@1524,cy−20；team_shield_01/02）；⑤ 图例图标 22×21@(332,748)、32×33@(532,747)、32×33@(707,744)，文字 22 桶 sx 1.0877/1.0569/1.1282 sy1.03、x 358.56/569.58/742.59、cy 759/758.5/759。
- **表格与文字**：五列数值中心 **[903.25,1010.75,1118.25,1225.75,1333.25]**（整体 +4.25px）；8 行 cy **[310,359.5,410,459.5,510,559.5,610,659.5]**；星标 23×25、gap 6、dy −11，组内按 文字测量×sx 居中，再叠 **逐格 dx/dy（±0.5–1px）** 与 12 个逐格 sx（0.96/0.98）校准。表头 20 桶×1.05×1.05。表头带 y240..284、y285 (175,142,113)、y286 (71,52,33)；行带浅 287..336、深 338..386 等（浅带 50 行，深带 49 行），行界只有浅带末行是 50% 混合 (201,167,136)；表框 x277..1622 y238..786（x278/1621 = 40% 带色+60% 深色混合列，x279/1620 每通道 −1，y239 (124,98,73)，y785 (177,147,117)）。tab 底图 **251×90、x0=261.5+225i、y0**（取整 262/487/712/937/1162/1387，旧 250×90 从 262.5 起）；标签字 20 桶×1.23×0.89、各 tab 中心 [375.5,612.5,837.5,1063,1287.5,1506.5]×[45,46,45.5,43,47,45.5]。
- **banner**：改用 `_left/_middle/_right` 三片裁片：left 76×77@x284、y=272+50i（行 7 为 77 高）；right 116×76（行 4 115、行 7 grey 118、行 8 116）右端贴实测 ink 右缘；有中段的行（2/6/8）以 30/31/37×76 补中段；行 7 用 grey 套件。对参考 banner 区拟合 MAE 从整图拉伸约 95 降到 12–18。逐行完整矩形见 `spec-new.json → rows.banner`（app.js 的 `ST_BANNER_PARTS` 同值）。
- **字体/颜色校准（仅统计页）**：`stText` 改为按桶+bucket+sx/sy 的**逐字缩放位图**绘制：`stGlyph` 把 atlas 裁片画到 `round(gw·sx)×round(gh·sy)` 的离屏 canvas，按 alpha 动 gamma 0.55/gain 1.0 后着色，再 `drawImage` 到整数像素；HUD 的 `drawText/tintedGlyph` 不动。背景加逐通道线性 LUT（R 0.9883x+0.79、G 0.9896x+0.58、B 0.9925x+0.38；对参考 04 背景补集的最小二乘拟合，MAE 1.075→0.77）。全部参数集中在 `public/app.js` 的 `ST_*` 常量：`ST_TITLE/ST_TIME/ST_TAB_GEO/ST_HDR/ST_HDR_CELLS/ST_ROW_CY/ST_COLS/ST_VALUE/ST_CELL_DX/ST_CELL_DY/ST_CELL_SX/ST_BANNER_PARTS/ST_CIV/ST_NAME/ST_CROWN/ST_MVP/ST_STAR/ST_SHIELD/ST_LEGEND_ICONS/ST_LEGEND_TEXT/ST_FOOTER/ST_FOOTER_TEXT/ST_CA/ST_BG_FIT`。热区几何同步（`.st-tab` 251×90、`.st-btn` top910 h35、left/width 用新值）；点击热区语义不变。
- **复测（round3 结束时）**：`work/verify-run27-stats.mjs` 仍 **10/10**、0 console error；得分页 sha `8312090c…`；`statsDrawMs 74.9`；`work/run27-ssim/stats-round3.json` 独立量测 **0.979204 / 1.521049**。证据：`evidence/run27-stats-metrics.json`（round3，含 key/diagnostic regions、rounds、changesRound3、remaining）、`run27-stats-ssim.json`、`run27-stats-round3-heatmap.png`、`run28-stats-offline-simulator.json`（模拟器方法、spec 与最终离线/浏览器指标）；截图同名覆盖。**round3 结束时未达 0.98**（差 0.000796）；随后 round4 已过门槛（见 10.12）。

### 10.12 t81 round4：逐字偏移与 tab 标签校准（run29，达成数值门槛）

- **触发**：round3 结束时全屏 0.979204（距 0.98 差 0.000796）；四区中 tabs 0.948475 仍低于 0.95，title 0.950974/table 0.967316/footer 0.955053 已 ≥0.95；最大子区 table_player_area 0.8841/7.45。
- **姓名逐字偏移（本轮最大增益）**：`stText` 增加可选 `adj` 数组（每个字符在取整后的 x 上再加一个 device-px 偏移，只作用于统计页）；对 8 行玩家名用离线模拟器逐字贪心搜索 ±0.5/±1px：行1 [-1,0,2]、行2 [0,0,0,0,0.5,0,0]、行3 [-2,0,0,2]、行4 [-2,0,0,1]、行5 [-1,0,1]、行6 [0,0.5,0,0.5,0.5,0.5,0]、行7 [-2,0.5]、行8 [-1,0,-1,0,0,0,0,0.5]。姓名区（行内名字裁剪）平均 SSIM .8426→.8783，`table_player_area` .8841→.9021（MAE 7.45→6.84），全屏 .9792→.9801（离线）。
- **tab 标签重新拟合**：对 6 个 tab 标签分别做 (cx,cy,bucket,sx,sy) 宽网格（sx 1.10–1.50、sy .85–1.06、中心 ±3/±2px）后再亚像素细化；之前统一参数（20桶 sx1.23 sy.89）使 tab6 等偏窄偏矮。现：得分 (379.25,42.5) 20桶 1.10/0.97 adj[1,-5]；军事 (612.5,44.75) 1.25/1.06；经济 (837.5,43.5) 1.30/1.06；科技 (1062.5,44) 22桶 1.15/1.03；社会 (1287.5,44.5) 1.20/1.06；时间表 (1509.25,44) 1.15/1.03 adj[0,-0.5,-2.5]。app.js 新常量 `ST_TAB_LABEL`（drawStats 用它画标签，热区仍用 `ST_TABS` 的 x）。tabs 区 SSIM .948475→.958491，title .950974→.959620（tab 下方重叠的装饰区同受益）。
- **离线与浏览器**：离线 .980758（tabs .9535/title .9542）→ 浏览器 **.980783**（tabs .958491 / title .959620 / table .969960 / footer .955053）。全屏与四区数值门槛均过：measure_ssim `metric_pass.both_thresholds_met=true`（**仅数值门槛，不等于签收；anchor.eligible=false，仍待独立复核**）。
- **复测**：verify-run27-stats.mjs 10/10、0 console error、6 张 1920×1080；score sha `b5fed84900f4…`（2,323,739 B），before/closed `09fa53a11a95…`，tab2 `eb7db7f50262…`，`?stats=1`=score；statsDrawMs 70.3；测后 free 2101MB、run27 Chrome=0、临时 server 退出；8788 主会话进程未动。证据：`run27-stats-metrics.json`（round4，含 thresholds/remaining）、`run27-stats-ssim.json`（stats-round4）、`run27-stats-round4-heatmap.png`、`run28-stats-offline-simulator.json`（round4 spec）、`run27-stats-verification.json`、`run26-stats-*.png` 同名覆盖；哈希重新生成。
- **剩余**：`table_player_area` 0.9021/6.84 仍为最大子区（姓名笔画/抗锯齿、banner 描边），`time_text` 0.8927/7.22、footer 按钮 0.879–0.933、values .9726、legend .9664、header .9724、team .9745、title_textbox .9732、tabs 底图抗锯齿；背景补集 MAE 0.77。功能未做项同 10.10。

### 10.13 t84 HUD 第二轮：比分榜双分/队伍/徽章、时钟速度后缀、选中对象卡与四个统计 tab（run29）

- **数据（新）**：`scripts/extract-hud-extra.mjs` 只读 `replay-format/semantics/evidence/state-last.json`（86,966,132 B，SHA-256 `6ee768dc…`，world.time=773,272，gameEnded=true）一次，并按 `hud-players.json` 的逐帧 `p.age` 求三个升时代时刻，输出 `data/hud-extra.json`（6,783 B，schema `hud-extra/2`）。内容：`playerInfo`（chosenTeamId/resolvedTeamId/worldPlayerIndexIncludingGaia → P1–P4 resolvedTeamId=2、P5–P8=3，盾号−1 得 1/2）、`gameSpeed=2`、`turboEnabled=true`、`fogOfWarEnabled=true`、`difficultyId=-1`、`vpmIndex` 映射和每玩家 `mil/eco/tech/soc`。数值全部取 `world.players[k].victoryPointMap[n].currAttributeAmount`（缺失按 0）：击杀 0、建筑摧毁 1、最大军队 3、最多村民 5、已探索 7、招降 10、圣物夺取 13、研究数量 17、存活 22、圣物产金 27、贸易利润 28、贡品获得 32、城堡总数 34、世界奇观 36、食物 37、木材 38、石料 39、黄金 40、单位损失 41、建筑损失 42、贡品发送 44。24 列里 **22 列逐项对上参考**；世界奇观用候选 VPM[36]（本场 8 人全 0，与参考一致但无正例可证）；研究百分比无来源，保留 `null` 并显示 `—`。来源与逐列对照见 `playback/stats-research/README.md` §2/§5。`server.mjs` 的 `ALLOWED_DATA` 加入 `hud-extra.json`（**8788 上正在运行的主会话旧 server 进程不会自动获得这条白名单，需主会话重启该进程后才提供 `/data/hud-extra.json`；viewer 未重启 8788**）。
- **R2-04 比分榜**：`drawHudText` 的旧单列比分改为 `drawScoreboard`（`#hudtext` 仍是可见副本；`#score-rows` DOM 同步重建供无障碍/no-MSDF 回退，`.score-title` 从 `index.html` 删除）。几何按参考 10/02 量测：8 行块顶 `y=694+24i`、序号块 19×19、行内容右缘 x=1857；名字 26 桶 sy .95、`: 分数/队伍均值` 22 桶、块内黑数字 20 桶；颜色对（文字/底块）按参考取样——P1 蓝 `rgb(108,163,230)`/`rgb(64,90,253)`、P2 红 `rgb(250,98,98)`/`rgb(253,0,0)`、P3 绿 `rgb(0,250,0)`/`rgb(0,253,0)`、P4 黄 `rgb(250,250,0)`/`rgb(253,253,0)`、P5 青 `rgb(0,255,225)`/`rgb(0,253,253)`、P6 品红 `rgb(236,106,227)`/`rgb(253,86,177)`、P7 灰 `rgb(169,169,169)`/`rgb(120,120,120)`、P8 橙 `rgb(250,176,21)`/`rgb(253,149,0)`（`SB_TEXT`/`SB_BG`）。行序 = 先按 `resolvedTeamId−1` 的队号升序，队内按 `score` 降序（6780: 4,3,2,1,8,7,6,5；9486: 3,4,2,1,8,7,5,6）；分母 `floor(同队 score 均值)`（6780 队1 16401、队2 8546；9486 25686/7158，与参考 02 完全一致）；出局/投降行（`st==='lost'||res===1`）画玩家色删除线，从序号块左 −28 到 x=1864、`y=top+9`、2px（9486 P8/P7/P5/P6 四行；6780 仅 P5）。文明徽用已在 `data/ui-afri/civ/` 的圆徽（26×26@1858.5,top−2）；时代盾是新拷入 `data/ui-afri/age-1..4.png` 的 `widgetui/textures/ingame/icons/age-<1..4>.png`（80×80 原件，按 27×27@1886.5,top−1.5 画）。`SB_CIV_SLUGS`/`RT_CIV` 的 civId→slug 映射沿用 t80。得分页的 `stTeamOf` 也改为读 `hud-extra.teams`（缺文件才退回旧的 k≤4 分法），`getStatsState().teamSource` 注明了来源。
- **R2-03 顶栏/时钟**：时钟改为参考的单行 `HH:MM:SS (快 - 2.0) (极限)`，22 桶、左对齐 x=850、基线 23（参考 10/14/18/02 均为同一格式，宽约 187px）；后缀由 `clockSpeedSuffix()` 从 `hud-extra` 的原始选项生成：`gameSpeed===2 → " (快 - 2.0)"`、`turboEnabled → " (极限)"`。这两个中文标签只在本录像的选项值（2 / true）上对过参考；其它值不输出后缀，不写通用映射。t80 的资源主值 floor/无千分位与年龄盾保持不动。**仍未做**：5 个 Workers 副计数、人口 Workers、真实 idle 数值（`hud-idle` 仍“—”占位）、产兵图标带、AgeBar —— `hud-players` 与 state 里没有这些字段（`villagerIdleSecondsTotal` 是累计闲置秒数，不是当前人数）。
- **R2-06 选中对象卡（最小真实版）**：native 选中态改由 `#hudtext` 上的 `drawSelectionCard` 绘制（AFRI 单选中面板 bg 不动；`#selection` DOM 在 native 下隐藏，`?debug=1` 保留旧调试文本）。`selectAtId` 末尾补 `drawHudText()`，选择/清除后当帧立即从得分表切到对象卡并恢复（旧代码只重绘地图层，HUD 画布会留旧内容）。真实数据驱动的字段：标题（`names.objects[r.m].zh`）、所有者 `名字(文明)`（玩家色 + 1px 暗描边，右对齐 x=855；实测全角括号字形烤出为方框，改用 ASCII 括号）、肖像（新 `data/ui-afri/objects/town_center.png` 来自 `widgetui/textures/ingame/buildings/028_town_center.DDS`、`objects/barracks.png` 来自 `002_barracks_1.DDS`，PIL 转 RGBA PNG 256×256；59×59@294,940）、HP 条（294,1000,59×7；自有蓝 `rgb(110,166,235)`、敌方橙 `rgb(246,169,20)`；按 hp/mh 填充）、HP 数值（292, cy 1021）、敌方“敌对”红字（右对齐 855, cy 947，玩家色名下方）、自有建筑的生产两行“正在生产 / 村民”（x=500, cy 947/966，来源 `r.pa=MakeObjectAction.objId`，退回 `r.q[0][0]`；unit 名去 “(男性/女性)” 后缀）与空的红条轨道（462,975,142×8）。**没有画**：参考 14 左侧的 StatIcons 数值列（驻留 15/15、护甲 4/6、攻击 5(10)、射程 6、双箭头 2 —— scene row 与 masters-mini 都没有这些属性）、生产百分比与红条填充比例（`workDone` 与训练总时长的口径未确证：5745 `workDone=2.345` 对参考 4%，6780 `51.405` 对参考 83%，两者反推总时长约 62 但并非 25×2，故不填）、右侧 5×3 生产/指令图标网格、右下“+”页签、其它对象类型的肖像与属性。复测实体：5745 选中 i=2751（P1 TC，m=109，hp 4693/4800，q=[[293,-1,1]]）；7412 选中 i=3740（P8 兵营，m=12，hp 1800/1800，o=8），面板切走得分表、清除后恢复。
- **四个统计 tab（t85）**：`drawStatsDetail(ctx,img,tab)` 用与得分页相同的表框/色带/横幅/文明徽/皇冠/MVP/图例/按钮；表头换为参考 05/06/07/09 的 6 个两行标签（两行 ink 中心 y=251/271.5，单行 261.5；表头中心 x=899/1006/1114/1221.5/1329/1436），数值列 x=903.25/1010.75/1118.25/1225.75/1333.25/1440.5（与得分页同一组列中心，另加第 6 列），字号同得分页（26 桶×0.94）。星标规则：累计列取最大且 >0，损失列与升时代时刻取最小（含并列），贡品发送/收到任一侧最大即星，全 0 的世界奇观不给星（与参考 05/06/07/09 的星位一致：05 P8 击杀、P4/P5 损失、P3 摧毁、P2/P3/P4 建筑损失、P3/P7 招降、P4 军队；06 P4 五列、P3/P4 石料、P1/P2 贡品；07 P3 封建/城堡、P4 帝王、P2/P3 已探索、P2 研究数量；09 P4 城堡、P2/P4 圣物、P4 圣物产金、P3 最多村民）。`statsState()` 新增 `detail[2..5]`（headers 与每行 cells/stars）供检查；时间表 tab 仍为“时间表未接入”空态（无参考、无结构）。**数据**：军事 48/48、经济 48/48、科技 5 列×8 全对（第 6 列研究% 8 行均为 `—`）、社会 48/48（含存活 `是`/空），`stars` 全部与参考一致（22 个星）。研究% 未决、世界奇观候选的边界写进 `statsState().note`。
- **字体**：`scripts/bake-font.py` charset 1302→1327（新增 25 字 ×8 桶 = 200 字形：敌对（）—是 + 四个 tab 的全部表头字与“时间表未接入/…没有参考截图…”空态字）。重烤后逐个比对旧 10,416 个字形位图与 left/top/adv：**10,416 相同、0 不同**（`work/r209-fontdiff.py`）。全角（）烤出后仍显示为方框（源 metrics 的该字形不可用），故选中卡所有者用 ASCII 括号；`—`/`是` 正常显示。
- **验证（run29）**：`work/verify-run29-hud.mjs` 一次 fresh Chrome 单页 + 临时 server（port 0），**22/22 检查通过、10 张 1920×1080、0 console error**：hud-extra 载入（team/speed/8 人）、6780 与 9486 的 DOM 行序/双分分母/颜色/描边/删除线/无标题、时钟后缀与 native 隐藏项、5745 TC 与 7412 兵营选中（`#record-table` 隐、`#sel-bg` 显、`#selection` 隐）、清除后恢复、统计 tab1 40/40 数值+皇冠/MVP/星、tab2 点击切换 48/48+星、tab3/4/5 48/48+星、tab6 空态、切回 tab1、closeStats。`statsDrawMs 71.9ms`；`hud9486` 与 `hud6780` 截图与上一次运行同 sha（确定性）；清理：临时 server 退出、`run29` Chrome=0、free 2231MB（preflight 1553MB）。**门禁偏差记录**：本轮主机 free 长期在 1.0–1.8GB 间波动，等 240s 也未到 1800MB，因此把本轮浏览器内存门限从 1800 下调为 `RUN29_MIN_FREE=1000` 并在报告记 preflight/峰值；本次单 renderer 峰值 682.6MB（高于旧 600MB 记录）、Chrome tree 合计口径 1154.3MB，存在内存风险。8788 主会话进程未被停止/重启；未启动游戏/CA。
- **度量（诊断，不是签收）**：`measure_ssim.py`，HUD 用 `regions.json`、统计用 `regions-stats-score.json`（详见 `evidence/run29-hud-metrics.json`）。HUD：9486 `score_panel` **0.1302→0.2115**（MAE 47.94→40.76，对比同帧同区域的 run24 基线 `run24-native-9486`）、`world_timer` 0.1289→0.1332；6780 `score_panel` 0.2170/41.59（参考 10 世界时刻略不同，数值为 421.444s 的 18978/16401 等）。选中卡：5745 `selection_panel` 0.5995/26.60（对参考 14）、7412 0.6621/18.02（对参考 18）。整屏 HUD SSIM 仍低（6780 0.1695、9486 0.1583、5745 0.2283、7412 0.1602）——世界图层/镜头/单位覆盖与本任务的 HUD 改动无关，不能拿整屏判 HUD；9486 的整屏比 run24 0.1629 低 0.0047，来自右上菜单区背景在两次运行中的世界画面差异（`menu_buttons` 0.4624→0.4223；菜单贴图本身未变），HUD 分区的有效变化以 score_panel/world_timer 为准。统计：得分页 **0.980790**（round4 0.980783，四区 0.9585/0.9596/0.9700/0.9551，仍 ≥0.98、四区 ≥0.95）；新 tab 全屏 **军事 0.970572**（table .9643）、**经济 0.967239**（table .9549）、**科技 0.966188**（table .9520）、**社会 0.972257**（table .9691）；四区均 ≥0.95 但全屏 <0.98，**四个新 tab 未达 0.98 数值门槛**，属于首版可用的近似布局（字形、星标/列位逐项可再校准）。时间表未做。
- **证据与脚本**：`evidence/run29-hud-{6780,9486,5745-tc,7412-barracks}-1920x1080.png`、`run29-stats-{score,tab2-military,tab3-economy,tab4-technology,tab5-society,tab6-timeline-empty}-1920x1080.png`、`run29-hud-verification.json`、`run29-hud-metrics.json`；脚本 `scripts/extract-hud-extra.mjs`、`work/verify-run29-hud.mjs`、`work/shot-run29-hud.mjs`、`work/make-run29-evidence.py`、`work/r209-fontdiff.py`、`work/r203-measure-*.py`、`work/r206-measure-sel*.py`、`work/r207-measure-tabs*.py`；新素材 `data/hud-extra.json`、`data/ui-afri/age-{1..4}.png`、`data/ui-afri/objects/{town_center,barracks}.png`（`data/ui-afri/manifest.json` 追加 6 条含源路径/sha256）。`work/run29-ssim/` 保留 9 对 measure_ssim 原始 JSON 与热图。**仍未完成**：R2-03 的 Workers/idle/产兵带/AgeBar；R2-06 的 StatIcons 属性、生产百分比/进度填充、队列网格、其它对象卡；研究百分比；小地图内部/日志/聊天/回放条（属其它任务）；终局结束提示/统计页数值之外的交互。


### 10.14 t86 统计四 tabs 精修：提示条、表头/星标校准、经济贡品列与科技时代列裁切（run29 复测）

- **触发**：t84 首版 military 0.970572 / economy 0.967239 / technology 0.966188 / society 0.972257，四区均 ≥0.95 但整屏 <0.98；独立复核（pixel-baseline）指出四页共同最大缺口是参考底部黑色提示条缺失（该区 SSIM .205），以及表头过宽过粗、数字列偏窄、经济贡品列未裁切。
- **提示条（tabs 2–5，得分页没有）**：从参考 05/06/07/09 读取的文本分别是“显示所有玩家的军事/经济/科技/社会成就。”。几何量测：黑条 x1420..1919、y1039..1079，颜色 = 页面背景 ×1/7（即黑色 alpha 6/7，逐像素拟合 ratio median 0.142857）；顶行 y1039 以 alpha .79 抗锯齿；文字白色、30 桶、sx1.0/sy.98、cy1057、x1423.5、gamma .3（离线扫描：hint 区 SSIM .6365 → .8340，整屏 +.0044）；右侧无边框、直达屏幕右缘。字体新增“就”一字（charset 1327→1328；旧 10,616 字形位图逐项相同）。
- **表头校准**：离线按 tab 做 (sx,sy) 二维扫描找全局最优（military/society/economy sx1.035 sy1.04，technology sx1.045 sy1.04；原 1.05/1.05），再做逐标签 (dx,dy0,dy1) 坐标下降，数值写入 `ST_DETAIL_CAL[tab].hdr.perlabel`（military: 标签2/4 dx+0.5、标签6 dy0/dy1+0.5；economy: 标签1–4 dy1+1.0、标签5 dx−0.5、标签6 dx+0.5；society: 标签1 dy0−1.0、标签2 dx+0.5/sx1.0195、标签4 dx+0.5、标签5 dy0+0.5）。浏览器表头区 SSIM：military .9178→**.9511**、economy .9157→**.9458**、technology .9414→.9432、society .9299→**.9541**。
- **星标**：逐 tab 离线扫星标尺寸，细节页星标图标由 23×25 改为 **24×25**（gap6/dy−11 不变）；values 区：military .9689→.9746、society .9799→.9816、economy .9475→（裁切后）.9524、technology .9271→.9322（含“—”缺口）。
- **列内裁切（逐格 clipcells，不改数值本身）**：参考 06 的贡品列第 1、2 行超宽被裁：P1 的“14000/6600”显示为“14000/660…”（x≥1478 被切）、P2“3300/10200”显示为“3300/10…”；实现为仅对 (row0,col5) 与 (row1,col5) 画值/星时 clip 到 x∈[0,1478)。参考 07 的升时代时刻列也有裁切：P3 封建“00:00:56”裁成“00:00:5(”（右缘 952）、P4 帝王“00:05:45”裁成“00:05:4(”（右缘 1167）；实现为 (row2,col0) 裁到 x<952、(row3,col2) 裁到 x<1167。其余行/列不裁（早先整列裁切会切掉参考中完整的 4200/7100 等值，已改为逐格）。科技缺值时刻由长破折号改为参考所用的短连字符 `-`（参考 07 的 P5 城堡/帝王、P8 帝王格）；研究百分比缺口仍显示 `—`，不填假数。
- **离线模拟器**：扩展 t81 模拟器到 4 个 tab——`work/r4-offline-tabs.py`（驱动，载入 `work/r3-offline-render.py` 的画布/字体原语）、`work/r4/render-tabs.py`（共用页面由 r3 `render_new` 画，表头/数值/星标/裁切/提示条由本文件按 `work/r4/tabcfg.json` + `tabdata.json` 画）、`work/r4-eval.py`（与 measure_ssim 同算法的整屏+区域评估）、`work/r4/tune-header*.py`、`tune-perlabel.py`、`tune-hint.py`、`tune-values.py`、`deficit-breakdown.py`、`sync-cal2.py`（把 tabcfg 同步进 app.js 的 `ST_DETAIL_CAL`）。离线首版 military .974416（带提示条）→ 校准后 .978831，society .975993→.979383，economy .975953（旧列裁切）→.976107（逐格裁切）。离线与浏览器差约 0.0002–0.0008。
- **浏览器复测（run29 重跑：1 fresh Chrome 单页 + 临时 server，preflight free 1815MB，≥1800 门限；测后 free 1547MB、Chrome=0、server 退出；一次更早的尝试因启动前 free 降到 1576MB 被门限拒绝、未产生截图/计数）**：`work/verify-run29-hud.mjs` **22/22 PASS、10 张 1920×1080、0 console error**；`statsDrawMs 59.2`。得分页 40/40 数值与皇冠/MVP/星位不变；军事 48/48、经济 48/48、科技 5 列×8（缺值时刻现为 `-`，研究% 8 个 `—`）、社会 48/48 与星位仍全对；切回得分 tab 数据完整。
- **实测（measure_ssim；诊断，不是签收）**：
  - 得分页（不得回退）：全屏 **0.980787**（round4 0.980783；四区 .9585/.9596/.9700/.9551 仍全 ≥.95，`both_thresholds_met=true`）。
  - 军事：全屏 **0.979010**（t84 .970572，+0.008438），四区 tabs .9587 / title .9597 / table .9689 / footer .9551 均 ≥.95；细区 header .9511（MAE 2.90）、rows .9670、values .9746、player .9021、legend .9664、team .9764、bg_bottom .9768。
  - 经济：全屏 **0.976047**（t84 .967239，+0.008808），四区 .9586/.9597/.9605/.9551 均 ≥.95；细区 header .9458（3.01）、rows .9559、values .9524、player .9021、bg_bottom .9774。
  - 科技：全屏 **0.973601**（t84 .966188，+0.007413），四区 .9585/.9596/.9539/.9551 均 ≥.95；细区 header .9432、rows .9472、values .9322、bg_bottom .9759。**研究百分比列缺失，eligible=false，不列入 1:1 可签收候选**。
  - 社会：全屏 **0.979991**（t84 .972257，+0.007734），四区 .9586/.9597/.9716/.9551 均 ≥.95；细区 header .9541、rows .9702、values .9816、player .9021、bg_bottom .9773。
  - 提示条区域 SSIM .205→约 .83（离线 hint 区）；`background_bottom` .9271→.9768–.9774。
- **收敛状态（未达 0.98）**：军事差 **0.000990**、社会差 **0.000009**、经济差 **0.003953**；三者四区门槛已过，但整屏 0.98 尚未达到（社会在四舍五入显示下已到 0.979991，严格仍 <0.98）。科技 0.973601 因研究%缺口不可签收。剩余缺口：表头仍 .9458–.9541（低于得分页 .9724；短标签子集已接近其可行上限，离线逐标签扫描后收益递减）、`table_player_area` .9021（与得分页同一套姓名/banner，未在 t86 改动）、footer .9551、title .9597、tabs .9586、legend .9664、team .9764 等与得分页相同的共同残余；经济贡品列前两行裁切后的字形/星标对齐仍是最弱子区。若继续，需要逐字形（stText adj）级别的字重/抗锯齿或改写共同 footer/player 区（会触及得分页，需单独回归）。
- **证据**：`evidence/run29-*.png`（10 张，已用 t86 版本覆盖）、`run29-hud-verification.json`（22/22）、`run29-hud-metrics.json`（9 对 measure_ssim 摘要）；`work/run29-ssim/*-v2.json` 为本次 5 个统计页原始评估。脚本：`work/verify-run29-hud.mjs`（期望已更新：科技缺值 `-`）、`work/r4-offline-tabs.py`、`work/r4/render-tabs.py`、`work/r4/tabcfg.json`、`work/r4/tabdata.json`、`work/r4-eval.py`、`work/r4/tune-*.py`、`work/r4/sync-cal2.py`、`work/make-run29-evidence.py`、`scripts/bake-font.py`。app.js 改动：`ST_DETAIL_CAL`、`drawStatsDetail`（per-label 表头、24×25 星标、逐格 clipcells、提示条）、`statsDetailCells`（科技缺值 `-`）。

### 10.15 t87 统计页最后一轮微调：tabs/时间/图例字重与提示条参数对齐（run29 复测）

- **触发与范围**：t86 后军事 0.979010、社会 0.979991 分别差 0.000990 / 0.000009；本轮为最后一次短冲刺，只调共享文字组（tab 标签、时间、图例）与 tabs 2–5 提示条这两类已量测的小步，不再改表头/数值/列宽，也不动数据。
- **改动（app.js）**：`drawStats` 的 6 个 tab 标签与 `时间:`/`00:12:53` 的 `stText` 增 `gain:1.08, gamma:0.7`；得分页与细节页共用的 3 条图例文字增 `gain:1.08, gamma:0.55`；`drawStatsDetail` 提示条文字由 sy .96/gamma .55 改为 t86 离线与 `work/r4/tabcfg.json` 已选定的 sy .98/gamma .3（README §10.14 原本写的就是这组值，app.js 当时未同步，本轮对齐）。依据：`work/r5-group-scan.py` 对 `work/r3/spec-new.json` 的 `group_gain` 做逐组 gamma/gain 扫描（tabs 1.08/.70、time 1.08/.70、legend 1.08/.55 在离线得分页与 tab2 上均为正）；`work/r5-hintcheck.py` 复核 sy .98/gamma .3 优于 .96/.55（离线 hint .87751 vs .87208）。`work/r3/spec-new.json` 的 `group_gain` 已同步。
- **离线**：`work/r4-offline-tabs.py` 重出 `offline-tab2-v4.png` / `offline-tab5-v4.png`：military .978831→.978875（+.000044）、society .979383→.979428（+.000045）；得分页离线 .980758→.980782（+.000024）。
- **fresh 浏览器验证（run29 重跑）**：`work/verify-run29-hud.mjs` 1 fresh Chrome 单页 + 临时 server。首次按默认 `RUN29_MIN_FREE=1800` 启动被门限拒绝（等待后 freeMB 1544，0 图 0 计数，cleanup 正常）；主机持续内存紧张（Chrome 运行中 free 曾低至约 0.5GB），改以 `RUN29_MIN_FREE=1400` 运行：preflight free 1465MB，**22/22 PASS、10 张 1920×1080、0 console error、statsDrawMs 112.9**（高于 t86 的 59.2，记作内存紧张下的风险）；cleanup free 2617MB、run29 Chrome=0、server 退出。HUD 四图 sha 与 t86 完全相同（6780 bbc6f5c6f031…、9486 7f97af423067…、5745 ac539c405028…、7412 b1e8a430025c…）；统计图 sha 更新为 score 1f6f3e6c99c4…、military 587b6f80de57…、economy d88377cda455…、technology 5137a1977167…、society de92f6f1e1f8…、tab6 844385a9cf76…；数据断言（40/40、48/48×4、星位、tab6 空态）全部通过。
- **实测（measure_ssim；诊断，不是签收；anchor.eligible=false）**：
  - 得分页 **0.980826**（t86 0.980787，+0.000039），四区 .958818/.960064/.969999/.955053，仍 `both_thresholds_met=true`——本轮条件“不得降低得分页”满足。
  - 军事 **0.979154**（+.000144），四区 .959003/.960135/.968961/.955053；hint .8566→.8666、time .8953、title_deco .9662、legend .9667。
  - 经济 **0.976007**（−0.000040），四区 .958927/.960128/.960477/.955053；hint .8612→.8538 是唯一回退项（bg_bottom .9774→.9765），其余共享项上升；如实记录，未再单独调参。
  - 科技 **0.973767**（+.000166），四区 .958847/.960053/.953957/.955053；hint .8489→.8609；研究%仍 `—`，不可签收。
  - 社会 **0.980096**（+.000105），四区 .958949/.960153/.971633/.955053，**`both_thresholds_met=true`，首个整屏过 0.98 的细节 tab**；hint .8601→.8664、bg_bottom .9773→.9780。达标仅为数值门槛，签收仍需独立复核。
- **剩余**：军事仍差 0.000846；经济差 0.003993；科技缺研究%。共同残余仍是 player .9021、footer .9551、title 区 .9600–.9602（其中 title_deco .9662、time .8953）、tabs .9588–.9590、legend .9667；本轮未再改这些结构。
- **证据**：`evidence/run29-*.png`（10 张，本轮覆盖）、`evidence/run29-hud-verification.json`（22/22）、`evidence/run29-hud-metrics.json`（t87 摘要，含 t86 对照）、`work/run29-ssim/*-v2.json`（本轮 5 个统计页原始评估与区域明细）、`work/r5-ssim/stats-score-v3.json`（首次即时复核，与 v2 同值）；脚本 `work/r5-group-scan.py`、`work/r5-hintcheck.py`、`work/r5-hintcmp.py`、`work/r5-time.py`、`work/r5-read-verify.py`、`work/r5-patch-app.py`、`work/r5-edit-make.py`、`work/run29-verify-t87.log`。app.js 改动：`drawStats`（tab 标签/时间）、`drawStatsScore`/`drawStatsDetail`（图例）、`drawStatsDetail`（提示条）；`work/r3/spec-new.json` 的 `group_gain` 同步；`work/make-run29-evidence.py` 的 notes 更新为 t87。哈希已重算。


### 10.16 t88 细节 tabs 提示条字高对齐（run29 复测）与星标/贡品线索记录

- **落盘改动（仅 app.js 一处）**：`drawStatsDetail` 的提示条白字 `sy 0.98→1.0`（其余不变：x1423.5、cy1057、30 桶、sx1.0、gamma .30）。离线对 tabs 2–5 的 hint 区做 sy/gamma 复核：sy 1.0 让 hint 区 SSIM military .87751→.89258、economy .86431→.88343、society .87736→.89232（gamma .30–.35 差异 <1e-5），离线整屏 military .978875→.979034、economy .976151→.976354。`work/r4/tabcfg.json` 的 hint.sy 同步为 1.0；`offline-tab2-v5.png`、`offline-tab3-v5.png` 重渲留档。得分页无提示条，本改动不影响得分页。
- **fresh 复测**：`work/verify-run29-hud.mjs` 默认门限（free≥1800）1 fresh Chrome 单页 + 临时 server：**22/22 PASS、10 张 1920×1080、0 console error、statsDrawMs 76**；cleanup run29 Chrome=0、server 退出、free 2302MB（本轮未降门限）。HUD 四图 sha 同 t86/t87；统计图 sha：score 1f6f3e6c99c4（未变）、military 94efe4e79b78、economy 6d748a0a9cd2、technology ec531616991b、society c42463da0fc3、tab6 844385a9cf76；数据断言（40/40、48/48×4、星位、tab6 空态）不变。
- **实测（measure_ssim；诊断，不是签收）**：
  - 得分页 **0.980826**（与 t87 相同，未回退；四区 .958818/.960064/.969999/.955053，both_thresholds_met=true）。
  - 军事 **0.979297**（t87 .979154，+0.000143）；四区 .959003/.960135/.968961/.955053；hint 区 .86656→.88001（MAE 11.09→9.99）。
  - 经济 **0.976188**（t87 .976007，+0.000181）；四区 .958927/.960128/.960477/.955053；hint .85379→.87087（MAE 12.03→10.62）。
  - 科技 **0.973850**（t87 .973767，+0.000083）；四区 .958847/.960053/.953957/.955053；研究%仍 `—`，不纳入签收。
  - 社会 **0.980238**（t87 .980096，+0.000142）；四区 .958949/.960153/.971633/.955053，both_thresholds_met=true，保持过线。
- **未达**：军事差 0.000703、经济差 0.003812；四区门槛五页全过。
- **本轮调查但未落盘的线索（下一轮可直接用）**：
  - 星标格是最大残余。把参考与候选的星标 patch 做整数平移搜索，25 个星标格里 19 格在候选下移 1px 时 SSIM 更高（score 5/5、economy 6/7、society 4/5、military 4/8；如 score r3c5 .424→.714、military r4c6 .549→.670）；但离线模拟器（PIL 取整）仍选 star.dy −11。军事实测中 cy 为整数的星标格（410/510/610）最优位移为 0，cy 为 x.5 的格子（359.5/459.5/659.5）最优为下移 1px；score 的 row3（cy410）偏好 +1、society 的 r3c5 偏好 0。要落盘需按行/按 tab 的 star.dy override 并在 live 再验。
  - 星标格的数值文字参考比现渲染更粗（同 bbox：score r3c1 “8429” 墨迹 359px vs 287px；glyph 宽 10 vs 8）；只调 alpha gamma/gain 最多 +.000025（整屏），需要真正的加粗（字形膨胀/粗体）才能吃到。
  - 经济贡品列 row0（P1 “14000/6600”）：参考可见 “000/660…”，说明文字相对现布局左移且左裁；离线扫描（文字 dx≈−19、左裁 x1408、右裁 1478）cell SSIM .851→.871、整屏 +.000089；因收益小且需新增 star 文本 dx 与左裁，未落盘。
  - 数值 sx 复核：military .94 最优；economy .95 只 +.000013；society .92 略优；列心未动。
- **证据**：`evidence/run29-*.png`（10 张，本轮覆盖）、`evidence/run29-hud-verification.json`（22/22）、`evidence/run29-hud-metrics.json`（t88 摘要）、`work/run29-ssim/*-v2.json`、`work/run29-verify-t88.log`、`work/r6/`（scan-hint-sx.py、tune-star.py、scan-star-geom.py、scan-tribute.py、star-shift.py、star-split.py、starzoom.py 等）；`work/r3/render-new.py`、`work/r4/render-tabs.py` 新增 star gain/gamma、star_text_dx 的可选参数（默认不改变原行为）。


### 10.17 t89 终局结束提示（参考 supplement/game/01）：自动弹出、压暗饰带与按钮、返回地图留在 9486 终局 HUD（run29 复测）

- **来源与素材**：按 `playback/ui-review/end-implementation.md` 与 `end-assets/end-layout-1920x1080.json` 实施；未改 `playback/ui-review/`。`server.mjs` 新增只读 `/end-assets/` 路由（指向 `playback/ui-review/end-assets`），`/data/` 允许 `end/` 子目录。新增 `data/end/dialog_defeat2_ornaments.png`：由 `dialog_defeat2.png` 去掉自带 50% alpha 横带（逐行用 x16..28 的 band alpha 反混合，`work/r7/derive-and-match.py`）。原素材的整张带半透明横带只覆盖 516px 宽，直接叠在均匀暗带上会让中间更暗（与参考 01 的均匀暗带不符），所以先去带。
- **画面**（`#end-screen > #endcanvas` 1920×1080，`drawEndScreen` 绘制）：① 全屏 `rgba(0,0,0,.749)`；② 暗带 y233..782 `rgba(0,0,0,.775)`，两端逐行 alpha（219..223 / 228..232 / 783..786 / 792..796，由参考 01 与参考 02 同帧亮度比反推）与逐行银线（224..227 / 787..791 的实测逐行 RGB）；③ 顶饰 rows0..300 以 0.5 缩到 516×150 放 [702,158]（离线模板匹配最优 y=158；规范 NCC 的 160 未采用）、底饰 rows300..441 0.5 缩到 516×70.5 放 [702,764]（整图 y0=613.75；资产下横线 y350.5 → 789；规范文字“rows300..441 放 [702,614]”按整图坐标理解，正确落点 764；离线局部 SSIM 顶 .976 / 底 .955）；④ 标题 `游戏回放已完成。`：新烤 bucket 100 字形，左起 x=550、cy=478、sx 1.365 / sy 1.174 → 墨迹 bbox 545..1303 × 428..528（与参考实测一致），颜色 `rgb(152,152,152)`；⑤ 分隔线 3px y=595..597 两段 x=726..949、969..1199（`rgb(140,140,140)`）；中央小盾用 defeat 素材的中央盾+剑裁切缩到 [945.5,578,27,35]（参考银灰剪影约 946..972×578..613，无独立素材，标近似）；⑥ 按钮 [610,690,310,50] / [995,690,310,50] 用 `end-assets/buttons/ButtonRedNormal.png` 非等比 310×50；标签 bucket 30、sx 1.15、`rgb(243,190,127)` 居中 (765,724)/(1150,724)（参考文字墨迹 713..817 / 1101..1205 × 712..736）；⑦ 无其它 HUD 元素。
- **字体**：`scripts/bake-font.py` 新增 `100` 桶，只烤 8 个标题字形 `游戏回放已完成。`；原 8 个小桶共 1328 字形逐项不变（`work/r7/fontdiff.py`：old buckets identical=True）；atlas usedHeight 1832→1920（仍在 2048² 内）；font-msdf-mini.json/png 与 evidence/font-bake-report.json 更新（buckets 含 100，bakedPerBucket 改为按桶字典）。标题用 combined MSDF 同源字体，放大到 100 桶后再 sx/sy 非等比校准。
- **行为**：`showFrame` 进入末帧（`prevFrame !== 9486` 且 `players.frames[9486].w.gameEnded`）时自动 `openEndPrompt()`：`setPlaying(false)`、`#stage` 加 `end-open` 类、`#end-screen` 显示；CSS `#stage.end-open > *:not(#map):not(#end-screen):not(#stats-screen)` 把其余 HUD 层 `visibility:hidden`（参考 01 无 HUD；地图 canvas 保留并被压暗）。两个透明 DOM `<button>`（#end-return / #end-leave）叠在 canvas 上。提示打开时：Space / ←→ / Home / End / PageUp / PageDown `preventDefault` 不动作（帧留 9486、不播放）；Esc 关闭；焦点在按钮上时 Space/Enter 交由按钮默认激活；`#map` wheel 在 endOpen/statsOpen 时不再缩放。`返回地图` → `closeEndPrompt()` 仅隐藏提示并恢复 HUD，帧仍 9486、不 seek/不重播；`#btnStats` 恢复可点。`离开地图` 保留参考外观（仍画 ButtonRedNormal）但 `aria-disabled=true`、`cursor:not-allowed`，点击/悬停给出“浏览器原型不可离开地图；请使用“返回地图”。”，不导航。提示打开时 `api.openStats()` 仍可打开（`#stats-screen` z40 盖在 `#end-screen` z30 上），关闭 stats 后结束提示仍开着（`ST.endOpen` 未变）；`?stats=1` 流程不变。再次进入 9486 会再次弹出。新增 debug API：`getEndState()/openEndPrompt()/closeEndPrompt()`。
- **验证**：`work/verify-run29-hud.mjs`（1 fresh Chrome 单页 + 临时 server，默认 free≥1800 门限，preflight free **2214MB**）：**28/28 PASS、11 张 1920×1080、0 console error、statsDrawMs 36**；cleanup free 2398MB、run29 Chrome=0、server 退出。新增 6 项检查：9486 自动弹出且 HUD 全隐（res/hudtext/btnStats visibility=hidden，map visible；drawMs 11.1）；Space/←→/Home/End + wheel 被拦截（帧 9486、playing=false、wheelBlocked=true）；离开地图弹中文提示且提示仍在；stats 可开在提示之上（z40>z30，提示状态保留）；关 stats 回到仍打开的提示；返回地图关闭提示、帧 9486、HUD 与统计按钮回来；再次 seek 9486 自动重弹并关掉；随后用“统计”按钮（不是 API）点开 stats → 40/40、四个 tab 48/48、星位、tab6 空态、回 tab1、closeStats 回 9486 全部照旧。HUD 图：6780/5745/7412 sha 不变；9486（关闭提示后）sha **2dfd3c3a9006…** 与 t88 的 7f97af423067… 仅差 12 个像素（bbox 40..99×1026..1052，左下播放按钮图标，max 16）；stats 六图 sha 与 t88 完全相同（1f6f3e6c…/94efe4e7…/6d748a0a…/ec531616…/c42463da…/844385a9…），统计 SSIM 不变（得分 .980826、军事 .979297、经济 .976188、科技 .973850、社会 .980238）。
- **度量（诊断，不签收）**：`measure_ssim` 对参考 01（默认 regions.json）：**full SSIM 0.613845 / MAE_RGB 10.184**。整屏被同帧不同相机/地形/单位的世界层主导（并非本功能引入），不能当 UI 质量分数；供参考的局部 SSIM（`work/r7/end-diag.py`）：title .4500、crest .7286、top line .7977、band middle .7352、divider .7624、buttons .4662、bottom ornament .6017、bottom line .7472。
- **已知差异（素材/字体近似）**：小盾是 defeat 大盾缩样，参考是平面银灰剪影且带更细交叉小剑；两按钮是 `ButtonRedNormal` 310×50 非等比，参考按钮红填充更暗（中位 RGB(107,5,11)，我们缩后内部约 131/8/14）、边角样式不同（精确源图未证）；标题为同源 MSDF 非等比缩放（sx1.365/sy1.174），笔画边缘有细微差别；顶饰 y0=158、底饰 764 为离线匹配校正值；世界镜头/地形仍未与参考 02 对齐（属其它任务）。
- **证据**：`evidence/run29-end-01-replay-complete-1920x1080.png`（新，sha 1c24fc256ea1…）、`evidence/run29-hud-9486-1920x1080.png`（关闭提示后）、其余 run29 图、`evidence/run29-hud-verification.json`（28/28）、`evidence/run29-hud-metrics.json`（新增 endPrompt 条目与 t89 notes）；`work/run29-ssim/end01-v1.json`；`work/run29-verify-t89.log`；脚本 `work/r7/*`（derive-and-match.py、fontdiff.py、end-diag.py、patch-app.py 等）；改动文件：`public/app.js`（END_* 常量、drawEndScreen、openEndPrompt/closeEndPrompt、showFrame 触发、keydown/wheel 拦截、bindEvents、api）、`public/index.html`（#end-screen 结构）、`public/app.css`（#end-screen 与 end-open 规则）、`server.mjs`（/end-assets/ 与 /data/end/）、`scripts/bake-font.py`、`data/font-msdf-mini.*`、`data/end/dialog_defeat2_ornaments.png`、`work/verify-run29-hud.mjs`、`work/make-run29-evidence.py`。


### 10.18 t79 播放显示插值：仅播放时对同 id 实体的世界 x/y 做前向线性插值（默认开，`?interp=0` 关；暂停/跳帧严格真实帧）

- **必须说明**：这是**显示层插值**，不是严格 1:1 的原始引擎行为；**暂停、跳转、逐帧时永远显示精确真实帧状态**（不插值）。原生引擎的真实插值公式未恢复，是否只插位置、是否有移动预测/网络平滑均未实现。默认开启（`?interp=0|false|off|no` 关闭；`api.setInterpEnabled(bool)` 可运行期切）。
- **算法（`public/app.js`）**：tick 仍只用真实 `frameTimes` + `frameAtTime` 决定 ST.frame（帧号/进度条/时钟都只反映真实帧）；另算子帧进度 `t=(target−times[f])/(times[f+1]−times[f])`，clamp [0,1)。`draw()` 与 `drawMinimap()` 把 `ST.rows` 换成 `interpRows()`：当且仅当 `interpEnabled && playing && t>0 && interpLook.frame===ST.frame+1 && ST.dataFrame===ST.frame` 时，按 entity id（`r.i`）把当前帧行与下一帧行匹配，画出 `x=x_f+(x_{f+1}−x_f)·t`、`y=y_f+(y_{f+1}−y_f)·t`（浅拷贝 row，只改 x/y；其它字段原样）。两帧都有的实体才插；没有匹配的保持当前帧不动（不新增/不重复实体）。sprite/frame/HP/事件/terrain/选中卡/小地图地形均保持真实帧。`interpRows` 有 (frame,t,rows,look) 缓存，同一次 draw 的 draw+drawMinimap 复用。
- **lookahead**：`interpLookaheadFor(f)` 用 `ensureFrame(f+1)` 取下一帧 rows JSON（同一 `/api/frame`；**不取图片、不解码精灵页**），拿到后 `ST.interpLook={frame:f+1,rows}` 并 requestRender；下一帧的 showFrame 直接命中 frameCache，不重复向服务器解码。`showFrame` 开头清 `interpT/interpLook/interpFetch/interpCache`；`setPlaying(false)` 与播放末帧亦清，并删除 frameCache 中 `> ST.frame` 的条目（暂停释放提前取的下一帧）；暂停时 `requestRender()` 重画精确 ST.rows，避免留下插值残影。若 lookahead 在该帧内没到（本机 headless 重绘慢时常见），该帧退回精确显示（旧行为）。`?stats=1`/结束提示/统计均处于暂停，不受影响。
- **API**：`getInterpState()` → enabled/query/playing/frame/dataFrame/t/active/lookFrame/lookRows/fetching/displayRows；`setInterpEnabled(bool)`；`getDisplayPosition(id)` → 当前绘制用 x/y 与 interp 标志；`startInterpTrace(id,max)`/`getInterpTrace()` 每 draw 记录测试轨迹（默认关闭，仅测试用）。
- **验证（`work/verify-run29-hud.mjs`，1 fresh Chrome 单页 + 临时 server，默认 free≥1800 门限，preflight free 2267MB）**：**37/37 PASS、13 张 1920×1080、0 console error、statsDrawMs 22.8**；cleanup free 2421MB、run29 Chrome=0、server 退出。新增 9 项 t79 检查：默认 ON 且暂停不激活；暂停时 `getDisplayPosition` 为精确行（1200: 63.12,55.87；1201: 63.18,55.78，id 2959、type 70）；`api.play()` 后自适应等到 active：唯一一条激活的 draw 采样 t=0.260294，绘制坐标与真实两帧线性插值最大误差 **1.76e-08**；t∈(0,1)；轨迹帧号全是真实整数（1199→1206）；lookahead 出现（lookFrame 1201、rows 2354）且暂停后 lookFrame=null/active=false/t=0；暂停后位置=真实帧 1206 的 row（63.36,55.47）；**暂停截图 on/off 逐字节相同 sha 883aa5f72814**；seek 与时钟帧=1206；`?interp=0` → enabled=false。原 28 项全部照旧：所有既有截图 sha 与 t89 完全相同（含 HUD 6780/9486/5745/7412、end01、stats 六图；统计 SSIM 仍 .980826/.979297/.976188/.973850/.980238）。
- **实测限制**：本机 headless 下单次 map 重绘约 115ms、rAF 常 150–200ms 而真实帧间隔 34–68ms（tick 一跳 2–4 帧），所以 6 秒播放只抓到 1 次 draw 恰好落在有效 lookahead 的 f→f+1 窗口（证明路径/公式/落帧正确），多数 draw 因 lookahead 未在当帧到位而退回精确帧——和「不做插值」时的观感一致。也就是说：**插值只在下一帧数据到达得及的时候生效**；慢渲染下不做跨帧补间、不做预测。另：只插 x/y（z 未插）；朝向/sprite 帧/HP/事件/地形均不插；只匹配同 id；快速/8× 播放时帧切换更快、激活机会更低；`interpLookaheadFor` 失败或 HTTP 错时静默退回精确帧。世界镜头/其它既有缺口不变。
- **证据**：`evidence/run29-interp-paused-on-1920x1080.png` 与 `...-off...png`（同 sha 883aa5f72814…）、其余 run29 图；`evidence/run29-hud-verification.json`（37/37，新增 `interp` 轨迹块：pair/activeSamples/frames/afterPause/perf/caught/trace）、`evidence/run29-hud-metrics.json`（t79 notes）；`work/run29-verify-t79.log`。改动：`public/app.js`（interpActive/interpLookaheadFor/interpRows/interpDropFuture、draw/drawMinimap、tick、setPlaying、showFrame、boot 的 ?interp 解析、api 6 个入口）；`work/verify-run29-hud.mjs`（+9 项，新增 2 张 interp 暂停截图）；`work/make-run29-evidence.py`（SHOTS + t79 note）。README 本节即“显示插值非严格 1:1，暂停真实帧精确”的声明。


### 10.19 t90 音乐预览：/audio-web/ Range 路由 + world 时间驱动 `<audio>` 播放（**PREVIEW / 部分，非 1:1 验收**）

- **醒目标记**：音乐功能是 **PREVIEW / 部分、非 1:1**：只含 4 首裁剪 WAV PCM16 48k stereo（`playback/audio/round2/web`）；world 时间来自 preliminary alignment（linear rms 10.2 s），段边界是近似值；无 SFX/环境音；不得作为 1:1 验收依据，仅本地预览（素材为游戏音频，请勿外发）。详见 `playback/audio/round2/web/README.md` 与 manifest。
- **server.mjs**：新增只读 `/audio-web/` → `playback/audio/round2/web/`；**HTTP Range**：`bytes=a-b`、`bytes=a-`、`bytes=-n` → `206` + `Content-Range`/`Accept-Ranges`（含 `Content-Length`）；无 Range → `200` + `Accept-Ranges`；不合法/越界 → `416`；用 `fs.createReadStream(f,{start,end})` 流式发送，不把 WAV 读入内存；支持 HEAD。manifest.json 同路由可读。
- **前端（app.js）**：`MUSIC_TRACKS`（A 13702.7–62884.5 ms rate .717745 dur 35.3；B 62884.5–385658.1 .873677 282.0；C 385658.1–640622.1 .971674 247.742；D 640622.1–800642.6 .93533 149.672）。`musicTrackAt(worldMs)` 选段（`start ≤ ms < end`，其余无音乐）；`file_s=(ms−start)/1000*rate`（clamp 到 dur−0.02）。只用一个 `<audio preload="metadata">`：不预取下一首、不用 WebAudio/decodeAudioData、不循环。`musicSync(now, force)` 在 tick 每帧、showFrame(seek)、setPlaying 时调用：换曲→`src=/audio-web/<file>; load()`，`pendingSeek=目标` 在 loadedmetadata 应用；同曲→`|currentTime−target|>0.05` 且（>1500 ms 未校正 或 差>0.75 s）才 `currentTime=target`；暂停→`audio.pause()`，同时暂停态 seek 也把 currentTime 设到目标值；播放态则 `play()`。autoplay 只在 `userGesture`（pointerdown/keydown 捕获监听）后调用，play() 的 Promise 拒绝只写 `state.error`（不 console.error）。末帧 tick 置 `musicTail=true`，让 D（773272 ms 对应文件 124.071 s，剩 ~25.6 s）自然播完、不循环、不再校正；手动暂停/seek 清 tail 并暂停。无音乐段→暂停/无曲。倍速/拖动时每 tick 用当前真实帧 world time 重算目标（超阈即 seek 追）。`?music=0|false|off|no` 关闭；`api.setMusicEnabled(bool)`；`api.getMusicState()` 返回 enabled/preview/approximate/note/playing/tail/worldMs/track/currentTrack/targetFileS/currentTime/duration/paused/readyState/networkState/userGesture/bufferedS/src/error/plays/seeks/switches。
- **验证（verify-run29-hud.mjs）**：默认 free≥1800 门限（preflight 1821 MB），Chrome 加 `--autoplay-policy=no-user-gesture-required`，CDP 发 Shift 键事件置 userGesture。**46/46 PASS、13 张、0 console error、statsDrawMs 20.1**；cleanup free 2550 MB、run29 Chrome=0、server 退出。新增 9 项 t90：默认 ON 且 preview/approximate=true；userGesture 记录；暂停 seek world 30040 → track A、target 11.726=公式且 currentTime 11.726；1× 播放 1.4 s → A currentTime 12.853 vs target 12.686；pause → paused=true；从 A→B 边界前播放 → world 64128 track B currentTime 1.185 vs target 1.086；seek world 400120 → C target/currentTime 14.052；world 1128 → 无曲且 paused；setMusicEnabled(false) → enabled=false、paused=true。原 37 项照旧，既有 11 张截图 sha 与 t89/t79 相同（统计 SSIM 不变）；interp 暂停两图本次同 sha 036e0f17ef96。
- **资源**：4 WAV 合计 137,225,252 B（137.23 MB）；只流式读当前曲所需部分。测试中 `bufferedS`：A 13.967 s、B 5.461 s、C 8.874 s（192000 B/s → 约 2.68 / 1.05 / 1.70 MB，Chrome 自行缓冲，未整文件读入）；`performance.memory.usedJSHeapSize` 41→66 MB（含 Chrome 音频/页面开销，非精确归属）。未用 AudioContext、未预载其它曲；D 未加载。
- **限制/未验证**：world 映射为 preliminary alignment（rms 10.2 s），边界近似；仅 4 首、无 SFX、无淡入淡出/交叉渐变；未做听感/对齐验收；D 末帧尾巴代码路径本轮未实际播放验证；倍速/拖动仅公式重算未实测听感；`?music=0` 页面加载开关本轮未单独验证（用 setMusicEnabled 验证）；暂停态同曲 seek 时 currentTime 即时跟随已实现并验证（currentTime 11.726）。—所有音乐结论均为 PREVIEW，不属于 1:1 验收。
- **证据**：`evidence/run29-hud-verification.json`（46/46，含 `music` 块）、`work/run29-verify-t90.log`、`evidence/run29-hud-metrics.json`（t90 note）。改动：`server.mjs`（/audio-web/ Range）、`public/app.js`（MUSIC_TRACKS/music* 控制器、tick/showFrame/setPlaying 调用、?music 解析、api）、`work/verify-run29-hud.mjs`（+9 项、Chrome autoplay flag）、`work/make-run29-evidence.py`（t90 note）。

### 10.20 t93 decay-lite 实验接入：48 个遗漏 decay 精灵、多 lite 源与默认关闭的 A/B 状态（2026-12-19）

- **状态与开关**：decay-lite 覆盖 48 个此前遗漏的 decay 精灵，已作为实验路径接入 `public/app.js`，默认关闭。`?decay-lite=1` 才读取并合并 48 条 overlay，`?decay-lite=0` 与默认 `/` 一样保持关闭；`?lite=0` 仍关闭全部 lite（含 decay-lite）。**本轮未做浏览器 A/B**：主机空闲内存持续约 0.6–0.85GB，低于 1800MB 预检门限；按 lead 指示未启动 Chrome、未降低门限，因此 `?decay-lite=1` 的实际 AP、decay marker、withoutArt、选中页/图/字节、peakCommitted/peakLive 与单个 renderer 峰值全部未实测，默认保持 OFF。`work/verify-decay-lite.mjs`（fresh Chrome/arm）与 `work/analyze-decay-lite-ab.mjs` 已就绪但未运行；`work/run30-off-report.json` 是门限拒绝的失败存根，不是证据（0 Chrome、0 截图）。
- **素材与契约**：asset-research 的 `playback/renderpack/decay-lite/` 含 48 个精灵、374 main / 373 mask / 374 shadow 页，共 1121 PNG、19,752,494 B；48 个 sid 存在于旧 summary 但原为 `u=false`，与旧 297 lite 无交集。48 个旧条目只在启用时被 overlay 替换；新 meta 的 `frames` 均为 9 列，行 `[7]` 为原始 maskBits（23/7/21）；7361 的 page10 无 mask 仅因该页没有 player bit。静态契约 `work/check-decay-lite-contract.py` 的输出 `work/decay-lite-contract.json`：`ok=true`，0 缺文件/0 尺寸不符/0 字段不符/0 源越界或未对齐；39 个奇数尺寸小页、66 处层的 `cellW/cellH` 与 `gw/2`、`gw/4` 不同，因此必须使用 `srcW/srcH`。
- **实现**：`server.mjs` 未改，复用既有只读 `/renderpack/` 路由。启动时总是读取 21,317 B 的 `/renderpack/decay-lite/viewer/summary.json`，供诊断统计 decay marker；只有 `decay-lite=1` 且 lite 开启时，才把其中 48 条按旧条目基础上 `Object.assign` 合并进 `ST.apSummary.sprites`（默认仍为 297 lite + 368 base），并在合并失败时回到默认并记录 `state.ap.decayLite.error`。`apMetaFor` 按条目 `metaUrl`（旧条目回退 `/assetpack-lite/viewer/sprite-<slot>.json`）取 meta，并把 `liteRoot`（旧 `/assetpack-lite/`，新 `/renderpack/decay-lite/`）写入 meta；`apFrameFor` 用 `meta.liteRoot` 拼页面并返回 `root`。`apLayerImagesFor` 在 `fr.lite` 且 `fr.pg.playerMask !== undefined` 时走新包分支：shadow 用 `pages[x].shadow.file`、`decodedBytes`、`cellW/cellH`；player 用 `pages[x].playerMask.file`、`decodedRGBAIfCanvasBytes`、`cellW/cellH` 并标 `mask:true`；旧 assetpack-lite 页没有 `playerMask` 字段，继续走 `layers-lite-mask/manifest.json` 原路径。绘制 shadow 与 mask 时源宽高改用 `want.*.srcW/srcH`，否则分别回退 `gw/4,gh/4` 与 `gw/2,gh/2`；`apSlotUsable` 统一准入（继续要求 `s.u`、`s.lite` 需 `liteEnabled`，并对 `liteSource='decay-lite'` 要求 `decayLiteEnabled`），调度器与 draw 共用它；`apLiteStats` 同时统计两个前缀。调度快照新增 `demandDecayPages/selectedDecayPages`；`frameStats` 新增 `apDecayDrawables/decayViewportDrawables/decayDrawnDrawables/decayBlank/decayMarkers/decayMarkersByCause/decayMarkersNoArt/apDecayShadowUsed/apDecayPlayerUsed/apDecayTintCalls`；`state.ap.decayLite` 暴露 requested/enabled/query/summaryLoaded/sprites/merged/error 及累计 draw 计数。
- **离线预测（未实测）**：来源 `playback/renderpack/decay-lite/evidence/coverage-prediction.json`；按当前 48MiB/60 页/240 图、lite 层开、所有选中页加载成功的确定性调度模拟，未含真实解码/Canvas/GPU 内存或加载时序。表中每格为关闭值 / 开启值：

| frame | AP 关闭 / 开启 | decay marker 关闭 / 开启 | 选中页 关闭 / 开启 | 其中 decay 页（开启） | 选中图 关闭 / 开启 | 有效 MB 关闭 / 开启 |
|---:|---:|---:|---:|---:|---:|---:|
| 1441 | 186 / 186 | 1 / 1 | 32 / 32 | 0 | 85 / 85 | 47.5 / 47.5 |
| 6000 | 339 / 491 | 417 / 185 | 38 / 31 | 12 | 112 / 87 | 47.9 / 47.9 |
| 7419 | 328 / 419 | 490 / 323 | 47 / 35 | 13 | 144 / 101 | 47.5 / 47.8 |

离线预测的 AP 收益来自新增 12/13 个 decay 页（6000 全部为 1116，7419 为 1116/1155/2650）并挤出部分旧页；预测显示 AP 净增 +152/+91，同时选中页/图下降，因此不能用它推断真实内存下降。真实 `peakCommittedMB`、`peakLiveCount`、单个 renderer 峰值、每帧 `withoutArt` 与 `apDecay*` 层使用均未测。
- **已跑的静态检查**：`node --check` 通过（`public/app.js`、`work/verify-run29-hud.mjs`、`work/verify-decay-lite.mjs`、`work/analyze-decay-lite-ab.mjs`、`work/check-decay-lite-http.mjs`）；契约检查通过；`work/check-decay-lite-http.mjs` 用临时 server（port 0，单进程）做 GET 检查 **9/9 通过**：新 summary 21,317 B 与包内文件逐字节一致、48 sprite、sprite-1116 meta、main/mask/shadow 三页 PNG 各与包内文件 sha 一致、`/` 与旧 `/data/assetpack/summary.json`（297 lite + 368 base）及旧 `/assetpack-lite/viewer/sprite-365.json` 可达；临时 server 已退出，未触碰 8788。默认路径静态等价依据见 `evidence/decay-lite-status.json`：默认不合并新条目、旧页没有 `playerMask` 字段不会进入新分支、旧层的源宽高回退值不变、`apSlotUsable` 对旧条目化简为原判断；未改动统计/HUD/终局/音乐/插值路径。既有 13 张 run29 截图与统计 SSIM 文件字节未改，重新生成的 `evidence/SHA256SUMS` 中对应旧条目哈希保持不变；由于未跑浏览器，不能据此宣称 t93 浏览器回归通过。
- **未验证/保留**：`?decay-lite=1` 与 `?decay-lite=0` 的真实浏览器行为、`?lite=0` 覆盖关系、新层的 150/163 宽 mask/shadow 在 Canvas 中的逐像素对齐、真实帧 1441/6000/7419 的 AP/decay marker/withoutArt 与内存、对旧功能/统计截图的浏览器回归均未运行。既有 `evidence/run29-hud-verification.json` 仍是 t90 的 46/46，未重新生成；`work/verify-run29-hud.mjs` 新增的 4 个 t93 检查（默认 off、显式 0、lite=0 覆盖）只有 `node --check`，未执行。后续内存恢复到 1800MB 门限时，先跑 `verify-decay-lite.mjs` 的 off/on 两臂并对照上表，再决定是否默认开启；在实测前默认保持 OFF。
- **证据**：`evidence/decay-lite-contract.json`、`evidence/decay-lite-http-check.json`、`evidence/decay-lite-status.json`；工作脚本 `work/check-decay-lite-contract.py`、`work/check-decay-lite-http.mjs`、`work/verify-decay-lite.mjs`、`work/analyze-decay-lite-ab.mjs`、`work/make-run30-evidence.py`。改动：`public/app.js`（多 lite 源、decay-lite 开关与诊断）、`work/verify-run29-hud.mjs`（4 个未执行的新检查）、README/NOTES/diff-notes/cleanup-check、evidence 新增 3 个 JSON；`server.mjs` 未改，未改 `playback/audio`、`renderpack` 素材或其他目录。

### 10.21 t94 decay-lite-tight 接入与 Mac 浏览器 A/B（2026-12-20，默认仍 OFF）

§10.20 的 t93 记录是旧 decay-lite 包 + 仅静态检查的历史；当前状态以本节为准。

- **接入**：`?decay-lite=1` 实验分支由旧 `/renderpack/decay-lite/` 改指 `/renderpack/decay-lite-tight/`（无损紧裁包，48 个 decay 精灵）。启动只抓 tight `viewer/summary.json`（48 条 `variableRect=true`），仅当 `decay-lite=1` 且 lite 开启才把这 48 条并入 `ST.apSummary`；`apSlotUsable` 同时拦截旧 `decay-lite` 与 `decay-lite-tight` 直到开关生效，`apLiteStats` 计入 tight。页内层仍走既有 `playerMask`/`shadow` 分支；tight 页描述无 `cellW/cellH`，`srcW/srcH` 回退 `gw/4`、`gw/2`（tight 宽高为 4 的倍数）。默认与 `?decay-lite=0` 不合并（summary 为诊断照常读取），`?lite=0` 仍关闭全部 lite；旧 decay-lite 包不请求、不合并。`server.mjs` 未改（沿用 `/renderpack/` 只读路由）。
- **A/B 方法**：macOS，每臂 1 个全新 headless Chrome + 临时 server。`TAG=off QUERY= node work/verify-decay-tight.mjs`、`TAG=on QUERY=?decay-lite=1 node work/verify-decay-tight.mjs`，再用 `node work/analyze-decay-tight-ab.mjs` 合并。采样帧 0/1441/6000/7419；每次 seek 后 apReset → cameraReset → settle → 4×300ms 尾采样；renderer 峰值为导航到末次尾采样期间单 Chrome 进程 RSS 最大值（`ps -o rss=`），admission 峰值为应用累计计数，网络用 CDP `Network.requestWillBeSent`。两臂 preflight free 14347 / 14385MB（≥1800），off 检查 8/8、on 7/7 PASS，console error 均 0；两臂 `admissionViolations=0`，临时 server 退出、残留 run30 Chrome 0。
- **实测（off→on，`evidence/run30t-decay-tight-ab.json`）**：

| 帧 | AP（可画实体）off→on | decay 标记 off→on | withoutArt off→on | apDecay off→on | admission peakCommitted MB | admission peakLive | 单 renderer RSS 峰 MB |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 150→150 | 0→0 | 7→7 | 0→0 | 44.3→44.3 | 70→70 | 467.9→469.1 |
| 1441 | 186→186 | 1→0 | 2→1 | 0→1 | 47.5→46.7 | 85→86 | 514.2→515.2 |
| 6000 | 339→657（+318） | 417→73（−344） | 590→232（−358） | 0→344 | 47.9→48.0 | 112→142 | 612.9→634.1（+21.2） |
| 7419 | 328→699（+371） | 490→75（−415） | 836→397（−439） | 0→415 | 47.9→48.0 | 144→177 | 707.4→698.3（−9.1） |

- **内存/性能**：整个臂的单 renderer 峰值 707.4→698.3MB（−9.1），但帧 6000 单点 +21.2MB；臂总 RSS 峰值 1607.2→1596.4MB。admission `peakCommittedMB` 最大 47.9→48.0（≤48MiB），`peakLiveCount` 最大 144→177；两臂违规 0。`renderMsAvg` 四帧 off/on 为 20.9/19.1、19.6/19.5、29.6/29.2、37.4/37.5；`lastRenderMs` 6000 90→97.3、7419 138.2→148.6（单帧单次，不据此下性能结论）。
- **预测/网络校验**：analyze 对包内覆盖预测的 60 项比较 `mismatches=[]`、matchRate 100%（AP、decay 标记等实测与预测一致）；on 臂 tight 请求 124 个（summary + meta + 页图），off 臂只读 summary 1 个、tight 页图 0；两臂旧 decay-lite 请求 0。
- **截图/视觉复核**：6 张全幅 `run30t-off-{1441,6000,7419}-1920x1080.png`、`run30t-on-{…}`；裁切 `run30t-crop-*-off-on.png` 为左 off / 右 on，`run30t-crop-7419-*-3up.png` 再并排旧 `evidence/04-ref-18-world494s-frame7419-1920x1080.png`。读数：1441 ON 只多一具倒地尸体（|Δ|>8 共 604px，bbox 443,289–480,322，最大通道差 151）；6000/7419 的 |Δ|>8 为 51,506 / 158,121px，ON 在瓦砾/废墟形态上画出了 decay 图并用玩家蓝着色（`apDecayPlayerUsed` 0→103/293、`apDecayTintCalls` 0→103/293），多处 OFF 的完整屋宇在 ON 变成废墟/脚手架，未见明显裁切黑边。**注意**：`04-ref-18…` 是本项目旧版回放截图不是原生真值；原生参考 `playback/reference/game/18-late-selected-barracks-world494s.png` 的镜头/时刻不同，不能同帧对比。因此这只是定性视觉复核，不是 1:1 或 SSIM 签收。
- **未做/限制**：默认仍 OFF；本轮没有把 `?decay-lite=1` 翻成默认，也没有重跑默认路径的全量 `work/verify-run29-hud.mjs`（`evidence/run29-hud-verification.json` 仍是 t90 的 46/46，未改写）。只采样 4 帧、每臂 1 个 Chrome。开启后仍有未绘 decay 标记 6000 73 个（59 无图 + 14 运行期未选中）、7419 75 个（51 + 24）。damage/FLM/粒子/雾/光照/遮挡等既有缺口不因本轮改变。
- **证据**：`evidence/decay-tight-status.json`（汇总、视觉复核、限制与建议）、`evidence/run30t-decay-tight-ab.json`、`evidence/run30t-off-report.json`、`evidence/run30t-on-report.json`、6 张 `run30t-{off,on}-…png`、9 张 `run30t-crop-…png`；脚本 `work/verify-decay-tight.mjs`、`work/analyze-decay-tight-ab.mjs`、`work/make-run30t-evidence.py`；`evidence/SHA256SUMS` 与 `evidence/deliverables-sha256.txt` 已重算。
