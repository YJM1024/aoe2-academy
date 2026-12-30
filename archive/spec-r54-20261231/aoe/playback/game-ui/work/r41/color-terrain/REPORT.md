# R41 颜色/地形（color-terrain）报告：COL-01 / TER-01 结构差距的可行部分

日期：2026-12-28　执行：r41-color-terrain　工作目录：`playback/game-ui/work/r41/color-terrain/`
性质：内部文档（给主持者与后续轮次看）。只做逻辑取证与候选，未改 `public/`，未提交 git，未启动原版游戏。

## 一、对外结论（三句话）

1. 规范里的「统一全屏合成程序」在网页里仍然没有落地，本轮没有假装它已经完成；COL-01 / TER-01 的冲突状态不变，仍是画面线仅剩的结构性冲突。
2. 本轮把这项总差距中**能独立按引擎规则落地、且能自测**的三件事做成了候选：颜色五步后处理改为引擎那样**逐步截断**（COL-07）；地形**图层叠加**（`底色×(1−mask.r)+图层×mask.r`，TER-08）改为默认开启；图层底图按**原生尺寸**做世界 UV（TER-15）。三项都有程序行号与数据依据。
3. 自测通过（36/36，0 报错、0 网络失败）；18 帧对照显示变化集中在带图层的地形格与整体后处理色调上，画面无破图。完整的统一合成（地形属性缓冲、光照贴图、场景色/阴影/元数据表面、雾与晕影在同一程序内）需要 WebGL 渲染管线，属后续轮次，本轮如实列为未做。

## 二、规范差距逐条对照（本轮开始时的状态）

依据：`work/r40/audit-rebase/tracks/world-color-fog-terrain-sprites-fx.tsv` 与 `work/p1-spec/p1-color/SPEC-FINAL.md`。

| 规则 | 本轮前 | 本轮后 |
|---|---|---|
| COL-01 全屏统一合成（预修正→光照→场景+阴影→距离雾→视野雾→晕影→五步后处理→伽马） | CONFLICT：2D 画布分层叠加，无属性/场景/元数据表面 | **仍 CONFLICT（未做结构性替换）**；后处理一段已按引擎次序修正 |
| COL-07 五步后处理（每步 saturate） | 与规范冲突/部分：默认路径 `colorlight.js` 的 GPU 与 2D 两条实现只在最后截断 | **候选：逐步截断（引擎 `mad_sat`/`mul_sat` 行 577–583）；色调混合改用 `gPostTintColor` 逐通道** |
| COL-02 光照三项式 | ALIGNED（R33/R34 已按光照贴图实现） | 不变 |
| COL-05 阴影权重（元数据奇偶抖动） | ABSENT（缺元数据纹理与场景表面） | 不变，仍 ABSENT |
| COL-06 场景色按 α 掺入 | 缺场景表面 | 不变 |
| TER-01 三段结构（颜色/属性/合成） | CONFLICT | 仍 CONFLICT（同上） |
| TER-08 地形图层 `out=tile×(1−mask.r)+layer×mask.r` | 缺 | **候选：默认开启**（见 §三） |
| TER-15 原生尺寸 UV（2048 用 204.8 纹素/格，1024 用 102.4） | 所有贴图固定 204.8 | **候选：按贴图 naturalWidth/10 计算** |
| TER-04/16 图层遮罩归属与回落 | 未接 | 候选已用（`overlayMaskName`，空则 `blend_mask_01.png`） |
| TER-09 混合纹理红通道 | 未证 | 仍未实现，未证不引入 |

## 三、候选改动清单（`cand/`，相对 `public/` 的差异见 `results/*.candidate.diff`）

基线：`public/app.js` sha256 `dc5121da…`、`public/colorlight.js` sha256 `705f9bad…`（未改）。
候选：`cand/app.js` `c970600b…`、`cand/colorlight.js` `8a22c920…`。

1. **COL-07 五步逐步截断**（`cand/colorlight.js:141`、`:290`）：
   - GPU 片元：饱和、对比、亮度三步各自 `clamp(…,0,1)` 后再进下一步（引擎 `mad_sat :577`、`:579`、`mul_sat :580`、`mad_sat :583`）。
   - 2D 回退实现 `applyPost2D`：各步包 `sat()`；色调混合由原来的 `(1−tf)(c−1)+1` 改为规范 COL-07 的 `(1−tf)(c−tc)+tc`（`tc = P.tint_color`，缺省 `[1,1,1]` 时退化为原式）。
2. **TER-08 地形图层叠加**（`cand/app.js:25–30` 常量、`:761` `loadTerrainLayerAssets`、`:1927` 图案表、`:1997` 取格子的图层编号）：
   - 图层编号来自回放状态 `map.json` 每格的 `layerType`（`initial.layerType` 与 `changes[].tiles[i][3]`）；新增 `terrainLayer` 与 `terrain` 同步更新。
   - 图层贴图与遮罩（`g_ds3` `dirt.png`、`g_des` `dirt.png`、`g_ds2` `dirt.png`、`g_gr5` `blend_mask_01.png`）用离屏画布按底色贴图原生尺寸合成，`out = base×(1−mask.r)+layer×mask.r`（只取红通道），生成图案按 `底色|图层编号` 索引。
   - 开关：`?terlayer=0` 可关；缺资源时该项静默不启用（`TER_LAYER.err`）。
   - 资产：`cand/assets/terrain/` 新增 `g_ds3.png`、`g_gr5.png`（来自 `work/r33/terrain-blend/snap/extras/` 的游戏 DDS 转出）、`dirt.png`、`blend_mask_01.png`；`terrain-types.json` 附参考。**正式接入前需把这四个文件纳入 `playback/assets/extracted/terrain/` 的正式资源目录或静态路由**（目前只存在于候选快照）。
3. **TER-15 原生尺寸 UV**（`cand/app.js:1916` `patFor`）：纹素/格 = `naturalWidth/10`（2048→204.8，1024→102.4），UV 归一化后与引擎「UV = (fmod(cell,10)+frac)/10，除以纹理尺寸」一致。本图实际用到 1024 的 `g_for`（森林）。
4. 本轮**没有**改动的：COL-01 结构、COL-05 阴影、COL-06 场景色、雾、晕影、任何拟合参数。

## 四、自测结果

1. 语法：`node --check` 通过（app.js、colorlight.js）。
2. 功能冒烟 `scripts/r39_smoke.mjs`：36/36 通过，0 失败、0 控制台异常、0 网络失败（`logs/smoke.log`）。
3. 18 帧对照（`scripts/capture.mjs --variants base,cand`）：
   - 网络请求 657→663，全部命中，0 失败；控制台错误 0。
   - 像素差（`scripts/diff18.py` → `results/pixdiff18.json`）：18 帧均有变化，差异像素占比 7.7%–12.6%，单通道最大差 121–138，平均绝对差 0.52–1.52。按放大差异图观察，变化集中在**带图层的地形格（草地/沙地过渡）与整体后处理色调**；建筑、单位、HUD 的轮廓与文字位置不变，无破图。
   - 隔离实验（`?terlayer=0`，3 帧）：关掉图层后 base↔cand 只剩 0.45%–0.94% 的差异像素（后处理逐步截断造成），说明主要变化来自刚接入的图层叠加，符合预期。
4. 图层资源走候选快照本地路径的复核（`results/capture-masklocal.json`）：与走正式资源路由的截图只在左下角小图标处差 715 像素（那是界面自身动画，非地形），地形部分逐像素一致。

## 五、未证与未做（如实保留）

1. **COL-01 / TER-01 结构仍未统一**：仍缺地形属性缓冲（光照贴图第三分量驱动）、场景色/元数据表面与阴影、距离雾/视野雾/晕影与后处理在同一程序内的次序。需要 WebGL 合成管线改造，超出本轮范围。
2. **TER-09 混合纹理红通道**仍未找到读取方，未实现。
3. **邻格 3×3 主导/判定、各向异性采样与 mip**：未取得依据，保持现状（R38 结论）。
4. 图层资产目前只在候选快照，尚未进正式资源目录。
5. 候选未晋升为正式默认；是否由后续轮次晋升，由主持者决定。

## 六、下一步建议

1. 把四项地形资产并入正式资源包并把 `terlayer` 开关去掉后晋升；同时复核 1024 贴图的原生尺寸 UV 对全图一致性的影响。
2. COL-01 统一合成单独立轮：把世界绘制迁到 WebGL，按 COL-01 次序合入光照、场景/阴影、雾、晕影、五步后处理；在此之前 COL-01/TER-01 保持 CONFLICT，验收口径不变。

## 七、文件清单

- `cand/`（291 MB，候选快照：public 全量副本 + 上述修改 + `assets/terrain/` 四项资产）
- `results/app.candidate.diff`、`results/colorlight.candidate.diff`（相对基线的统一差异）
- `results/pixdiff18.json`、`results/pixdiff18.txt`、`results/capture18.json`、`results/capture-tl0.json`、`results/capture-masklocal.json`
- `shots/base/`、`shots/cand/`（18 帧×2 变体 + 隔离 3 帧 + 放大差异图与裁图）
- `scripts/`（capture.mjs、r30_lib.mjs、r39_smoke.mjs、specs18.json、transport.mjs、diff18.py）
- `logs/`（smoke、capture18、capture-tl0、capture-masklocal）
