# R31 地形数据缺口补齐报告（r31-terrain-data）

写入范围：仅本目录 `playback/game-ui/work/r31/wave1/r31-terrain-data/`。未改 `public/`、未改 `data/`、未提交 git、未启动游戏或服务。

## 1. 结论

地形渲染的两处数据缺口得到如下处理：(a) 引擎地形表的混合类别（blend_type）与混合优先级（blend_priority）已从本机游戏数据原文件按 134 个在用类型导出；同时补出了原规范列为「未定位」的混合换算表（8×8 查表，含九个混合桶）。新增的混合换算表中用到的字段计数与优先级换算也已在程序里定位。(b) 回放地图格的「混合编号」列在回放状态与场景采集格式里**不存在**：该值是引擎在地形网格生成时才写出的渲染内部记录字段，回放中没有承载它的列；因此无法从原始场景重新读取导出，此项如实标为仍缺。(c) 形状 1..16 的核公式经逐分支复核**成立**，但原文档把两个格内小数与行列的对应写反了：实际第一个小数是行内小数、第二个是列内小数，与 R31-TER-FIX 已采用并验证过顶点连续性的参数顺序一致；公式本身无需改动。(d) 用网页同一调度规则对全 9,487 帧静态重跑：有崖壁绘制的帧共 756 帧，全部两页都在选中结果里，最低选中数 1（需求 1 时）与 2（需求 2 时），无缺页帧；默认参数与最紧的 24 MiB / 28 页 / 84 图两种配置结果相同。

## 2. 各项依据与产出

### (a) 地形混合类别与混合优先级

- 脚本：`scripts/export_terrain_blend.py`
- 输出：`out/terrain-blend-fields.json`（134 个类型，每条含 index、name、pictName、overlayMaskName、blendType、blendPriority、drawLevel、terrainToDraw、resourceId）
- 来源：本机 `Age Of Empires II.app` 安装目录 DAT（`empires2_x2_p1.dat`，`terrain_block.terrains[i]` 的 `blend_type` 与 `blend_priority`），用项目已有的 `playback/assets/.pydeps/genieutils` 读取。
- 校验：134 个提取类型与 DAT 顺序一一对应，名称与 overlay 名全部一致，无错位（`nameMismatchIndices: []`）。
- 分布：blend_type 0:62、1:10、2:11、3:15、4:9、5:10、6:4、7:13，共八类 134 个。
- 本场地图实际用到的地形类型为 6、48、89、110，四者的 blend_type 均为 0。
- 另发现：`blendPriority` 与提取文件 `drawLevel` 134 个中 133 个相等（唯一例外是未使用的 69 号），说明 DAT 的 blend_priority 与运行时 drawLevel 是同一个值；这一点可用于在规范里说明二者关系。

### 混合换算表（规范原标「未定位」）

- 脚本：`scripts/export_blend_matrix.py`
- 输出：`out/blend-matrix.json`（8×8 整型矩阵，对角线为 2,3,2,0,7,6,5,4；九个混合桶编号 0..8 及规范里的九个混合纹理名）
- 程序依据：`work/p1-spec/p1-terrain/evidence2/disasm/fn_0x10295cf38_GenerateBlendTextureLayers.txt`
  - 取矩阵行：`0x10295d6d0..0x10295d6f4`，行号取覆盖该格的地层/地形记录 `+0x64`（当该格 layer 为 −1 时用自身类型的记录）。
  - 取矩阵列：`0x10295d6f8..0x10295d6fc`，列号是 `[sp+0x60]`，它在 `0x10295d06c..0x10295d074` 写入，取的是格子自身 terrainType 对应记录的 `+0x64`。
  - 桶号 = 矩阵值，落到 `sp+0xd0` 起的九个桶（步长 0x18）；每桶里的格子再进入固定混合纹理绘制。
  - 字段判定依据：记录 `+0x60` 被乘 1000 与另一个 `+0x60` 组成排序优先级（与 DAT blend_priority 值域 80..199 吻合），记录 `+0x64` 被当作 0..7 的矩阵下标（与 DAT blend_type 值域 0..7 吻合），故按此对应解释，并已在 JSON 的 decode 字段记录。
  - 说明：这是对原规范「未证实」项的补充证据；该矩阵是程序内固定常量，与地形类型表无一一映射关系，不能用类型编号顺序硬配（这一点与 SUMMARY.md 原话一致）。

### (b) 回放地图格的融合编号列

- 结论：**仍缺，且在现有回放格式中不存在此列**。
- 依据：
  - 引擎状态模型 `MapTile`（fieldmap modelType 3）只有四个标量字段：terrainType、shape、elevLevel、layerType（`replay-format/schema/state_schema.json` 同样是这四个）。
  - 场景格式 `playback/scene/samples/short-extra-fast/manifest.json` 的 map 节只有 `fields: ["shape","elevLevel","layerType","terrainType"]` 这四个字段，初始为 120×120 共 14,400 格；`playback/game-ui/data/map.json` 结构相同，初始与 807 次变更均只含这四列。
  - 程序侧：`blend` id 在 `0x103239554` 里读自 `0x10295a148` 返回的 64 字节渲染格子记录 `+8`（记录表 `[terrainObj+0x48]` 按地形类型索引、每项 32 字节，`+0` 类型、`+4` 图层、`+8` 混合 id），并在 `0x102962...` 网格更新函数中由运行时 `0x102fa3e68 / 0x102fae220 / 0x102fae23c` 写回。它是渲染端网格缓存字段，不是回放状态的字段。
  - `replay-format/schema/protobuf_schema.json` 的消息表里也没有 MapTile 结构。
- 影响：网页若要还原混合纹理，需要由实现侧按上面的 8×8 矩阵 + 各地形 blend_type + 格子的 layerType 自行推算桶号，而不是等待导出「融合编号列」。本目录没有改网页，只记录该推断路径与证据位置，供 R31 地形修复线决定是否采用；不能直接当已证实实现。

### (c) 形状 1..16 核复核

- 脚本：`scripts/shape_kernels.py`
- 输出：`out/shape-kernels.json`（17 个形状的跳转目标地址、公式、分支推导，以及三组抽样值）
- 复核内容：
  - 17 项跳转表字节 `[87,0,53,62,36,70,79,68,86,47,82,29,39,73,23,59,18]` 与 17 个分支目标逐一核对一致。
  - 坐标约定：`X = frac(row) = frac(worldY)`，`Y = frac(col) = frac(worldX)`（程序里 s1 是列内小数=s2 是行内小数）。
  - 返回值 = elevLevel + kernel；边界先夹到地图矩形（上界夹成 max−0.005），越界或 shape>16 返回 0。
- 结果：CONTINUATION.md §3.2 的 16 个非零公式全部**复核成立**（等价于 R31-TER-FIX 的 `kernel(shape, fy, fx)`）；仅需更正文中「X 是 x 方向小数」一句，把 X/Y 改绑为行/列。本次复核为程序静态阅读，未启动游戏验证。

### (d) 崖壁分页调度静态验证

- 脚本：`scripts/sim_cliff_frames.mjs`（用与 `public/app.js` 相同的规则：drawLevel 升序优先，同类按 实体数+0.08×绘制数 的每字节价值排；预算、页槽、图数上限；默认读相机与场景，按 app.js 的视口裁剪。脚本自读数据文件，不加载浏览器。）
- 输出（全帧）：`out/scheduler-all-frames.json`（默认 48 MiB / 60 页 / 240 图）、`out/scheduler-all-frames-24mib.json`（最紧 24 MiB / 28 页 / 84 图），以及关键帧 `out/scheduler-keyframes.json` 与无视口裁剪对照 `out/scheduler-nocull-keys*.json`。
- 结果：
  - 全 9,487 帧全部跑完，有崖壁绘制调用的帧 756 帧；这些帧的崖壁页需求与选中数分别为 (1,1) 89 帧、(2,2) 667 帧，**无缺页**，且选中页的排名均为前两位。
  - 默认与最紧两种参数下，崖壁帧的选中统计相同。
  - 关键检查帧 1425、4000、7000 在这三种口径（默认/最紧/无裁剪）下都没有崖壁绘制调用（即该帧无可见崖壁），不是被调度漏掉。
  - 资源前提：本机目前只有 `sprite-1575` 的 lite 版本（`summary.json` 里 `lite:true`、`baseU:false`），页面默认允许 lite，因此该精灵可被使用。
- 其它遗漏检查：
  - 崖壁对象为 `type=10` 且 `spriteId=1575` 的自然物，本场 18 个从首帧起存在且全程保持（与 CLIFFS.md 一致）；调度输入覆盖到了这些行（按绘制顺序在 drawLevel 2 的最前层）。
  - 未发现其它会造成全帧缺页的调度遗漏；非崖壁精灵的页选择不在本任务范围。

## 3. 文件清单（均为本目录新增）

- `REPORT.md`
- `scripts/export_terrain_blend.py`
- `scripts/export_blend_matrix.py`
- `scripts/shape_kernels.py`
- `scripts/sim_cliff_frames.mjs`
- `out/terrain-blend-fields.json`
- `out/blend-matrix.json`
- `out/shape-kernels.json`
- `out/scheduler-all-frames.json`
- `out/scheduler-all-frames.log`
- `out/scheduler-all-frames-24mib.json`
- `out/scheduler-all-frames-24mib.log`
- `out/scheduler-keyframes.json`
- `out/scheduler-test.json`（早期调试用，可忽略）
- `out/scheduler-nocull-keys.json`
- `out/scheduler-nocull-keys-24mib.json`

## 4. 仍缺与后续

1. 地图格「融合编号列」在回放中没有，只能按混合换算表 + 类型表在网页侧推算；能否与引擎运行时一致仍需渲染线在实现后自测并回到原版对照。
2. 混合换算表（8×8）已定位并导出；九个桶号到混合纹理名的对应已由 SPEC-FINAL §1 确立（0 WaterWater … 8 Reserved），渲染线可直接按桶号取图。
3. 形状核复核属静态阅读，未做游戏内运行对照。
4. 崖壁调度验证为静态复算，未在浏览器实际逐帧抓取 `frameStats` 对照；且只验证了崖壁精灵，其他精灵不在范围内。
