# R44-WATER 水色与地形混合编号 — 分析报告与候选说明

范围：在原版游戏安装文件内（静态数据、着色器、游戏程序反汇编）核实两件事，并落成一个只读候选。
不改正式版本；不改渲染默认路径；不使用任何试凑参数；未启动 Chrome、未启动游戏。

结论一句话：

1. **水色**：原版水面颜色不是“一个水色”，而是“每个水域类型一套定义 → 着色器常量 → Water_ps 逐像素公式”。安装包里 `water_def.json` 共 21 条水域类型；每条记录按固定偏移绑定到着色器常量；水面最终色 = (海底纹理×海底强度×水色 + 天空纹理×天空强度×天空色) × 深度透明度 + 高光。正式版当前没有任何水色实现（`public/app.js` 的 `WATER_CLASS/WATER_DEFAULT` 只是默认类型里 7 个水文类别的表，不含颜色），候选只把“定义+编号+公式”做成只读模型，不含水面渲染。
2. **地形混合编号**：混合贴图编号由“覆盖类型 blend_type（地形数据记录 +0x64）→ 8×8 矩阵（`0x104d38168`）→ 9 个贴图名”直接决定，不需要试。当前回放地图 14,400 个地形格全部落在 0 号行/2 号列，得编号 2 → `LandLand.png`，且地图里没有水域地形类型，因此当前回放本身不会产生水面像素。
3. **候选**：`cand/` 为 public 的完整副本 + 纯数据/纯函数模块 `watermodel.js` 及两份内嵌数据；`app.js` 只增加一个只读接口 `api.getWaterModel()`，`index.html` 只增加三个脚本标签，`?watermodel=0` 可关闭接口。默认渲染路径与 public 逐字节一致（见测试 G 组）。Node 单元测试 41/41 通过。

## 一、证据来源（可复核）

| 证据 | 位置 | 说明 |
|---|---|---|
| 水域类型定义 | 安装目录 `resources/_common/terrain/water_json/water_def.json`，sha256 `59596e73…d20d8`，32,238 字节 | 21 条；每条 21 个字段，含 7 类水文表 `water_types_def` |
| 定义解析与记录构造 | 程序 `0x103242c14`（JSON→栈）、`0x103245068`（记录构造） | 反汇编在 `logs/parser_*.txt`、`record_build.txt` |
| 常量绑定函数 | `0x103239068` | 反汇编 `logs/water_binder_annot.txt`、`water_params_fn.txt` |
| 水域访问器 | `0x103245a00`；地图对象 `+0xec` 为当前水域类型索引（默认 0）；`0x103245454` 为开关；越界→最后一条 | 同上 |
| 水面着色器 | `work/p1-spec/p1-color/evidence/asm/Water_ps.asm`（150 行） | 指令行号见下文 |
| 混合矩阵 | 游戏二进制 `0x104d38168`，int32[8][8] | 64 个整数，本报告第 3 节全表 |
| 混合贴图名表 | `0x1049fd908`，9 个 `char*` | 顺序即编号 0..8；加载函数 `0x1032412d0..0x1032413cc` 拼 `blends\\%s` |
| 地形 blend_type | `work/r31/wave1/r31-terrain-data/out/terrain-blend-fields.json`（134 条地形，数据记录 +0x64） | 本候选内嵌为 `terrainblend-data.js` |
| 首趟/主趟切换 | `0x103238a8c` 取 `g_SampleBlendTexture`；`0x103238aa8` 设 0（首趟只出混合透明度）；`0x103238bb0` 设 1（主水面趟） | 说明 `g_SampleBlendTexture` 不在绑定函数里设 |
| 公开版现状 | `public/app.js`（sha256 `494cd0d5…`）`WATER_CLASS`/`WATER_DEFAULT` 仅默认类型水文表 | 公开版无颜色字段、无水面渲染路径；`colorpipe.js waterColour()` 未被调用 |

读不到的：完整着色器管线里水面几何（法线、视线、平面 UV、时间）的生成不在本次范围；`water_def.json` 的解析栈槽与记录偏移未逐槽追踪（绑定函数直接按记录偏移读，因此候选按记录偏移写，不依赖解析中间态）。

## 二、水色：定义 → 常量 → 公式

### 2.1 常量映射（绑定函数 `0x103239068`，记录偏移 ← → 常量）

| 记录偏移 | 字段 | 着色器常量 |
|---|---|---|
| +0xc0 | sun_direction | g_lightDirection（cb0[3].yzw） |
| +0xcc | sun_color | g_specularColor（cb0[4].xyz） |
| +0xd8 | water_color | g_waterColour（cb0[5].xyz） |
| +0xe4 | sky_color | g_skyColor（cb0[6].xyz） |
| +0xf0 / +0xf4 | sky_rotation（度）/ sky_scale | g_skyDomeMtx（cb0[7..8]）；旋转×`0x3c8efa35`（0.017453292） |
| +0xf8 / +0xfc | sea_floor_intensity / sky_intensity | g_seaFloorIntensity（cb0[1].x）/ g_skyIntensity（cb0[1].y） |
| +0x100 / +0x104 | specular_intensity / specular_power | g_specularIntensity（cb0[1].z）/ g_specularPower（cb0[1].w） |
| +0x108 / +0x10c | map_scale / sea_floor_scale | g_mapScale（cb0[2].w）/ g_seaFloorScale（cb0[3].x） |
| +0x110 / +0x114 / +0x118 | wave_animation_speed / wave_repeat_length / wave_amplitude | g_waveAnimationSpeed / g_waveRepeatLength / g_waveAmplitude（cb0[2].xyz） |
| +0x30 / +0xb8 / +0xbc | 水面纹理 / 海底纹理 / 天空纹理 资源 id | t0 / t1 / t2（构造时从路径换纹理 id） |
| 地图对象 +0x18→+0x110 宽 | 地形宽度 | g_mapWidth（+0x52f）、g_terrainScale = 宽/120 |
| 时间 | clock / 2^14 = g_time（`0x102a32d84`） | — |

### 2.2 着色器逐行公式（`Water_ps.asm` 真实行号：文件行 = 指令行 + 15）

- 30：`r0 = sample t3`（可见性，`v1.zw`）→ `r0.w` 为 alpha、`r0.z` 为 B 通道。
- 31：`r1 = sample t4`（深度）→ `r1.w` 为深度透明度。
- 119：`r3.xyz = 海底纹理 × g_seaFloorIntensity`
- 120–121：`r2.xyz = 天空纹理 × g_skyIntensity × g_skyColor`
- 122：`r2 = 海底项 × g_waterColour + 天空项`
- 98–105：高光因子 = `pow(max(dot(reflect(L,N), V), 0), g_specularPower)`（L 在 17–19 归一）
- 123–125：高光 = 高光因子 × `r0.w` × g_specularColor × g_specularIntensity × `r0.z`
- 126：`out.rgb = r2 × r1.w(深度) + 高光`
- 127–134：若 `g_SampleBlendTexture == 1`：在 `(u, 1−v)` 采 t5 得海滩混合强度，`o0.xyzw = t5.a × (rgb, r1.w)`；否则 `o0 = r1`（alpha = 深度透明度）。

> 修正：先前的 COL-14 记录把高光乘的“可见性 B”写成单通道 `r0.z`；对照 123–125 逐条读，**高光实际乘 `r0.w`（可见性 alpha）与 `r0.z`（可见性 B）两个通道**，候选已按此实现（C3/C3b/C3c 覆盖）。高光因子是 98–105 行先算的（`r0.w` 当时是因子，123 行再由可见性 alpha 覆盖），顺序已在注释标明。

### 2.3 21 种水域类型

`Default, Afternoon, Arctic, Calm, Choppy, Dark Night, Dimmed, Evening, Hurricane, Moonlit Night, Morning, Murky, Night, Noon, Ocean, Red Tide, Stormy, Sunrise, Sunset, Swamp, Tropical`。示例：Default `water_color=[1,1,1]`、`sky_color=[1,1.5,1.25]`、`sun_color=[1,1,1]`、`sun_direction=[0.7,−0.68,0.45]`、`sky_rotation=178.5`、强度 `sea_floor 0.1 / sky 2.0 / specular 0.7 / power 1600`、`map_scale 0.0045 / sea_floor_scale 8.0`、波浪 `2.0 / 20.0 / 0.01`。全部 21 条的完整数值已随 `cand/waterdata.js` 内嵌（原始文件 `cand/water-def.json` 原样复制）。
`Dimmed` 与 `Default` 只有名字、字符串 id、7 类水文表不同（不是重复记录）；`Dimmed` 的反射率/不透明度与 Default 不同（如 normal 类 100/10 对 144/32）。

## 三、地形混合贴图编号（TER-17）

矩阵 `0x104d38168`（行 = 覆盖类型 blend_type，列 = 列类型 blend_type；生成函数 `0x10295cf38`）：

```
row0  2 3 2 1 1 6 5 4
row1  3 3 3 1 1 6 5 4
row2  2 3 2 1 1 6 1 4
row3  1 1 1 0 7 6 5 4
row4  1 1 1 7 7 6 5 4
row5  6 6 6 6 6 6 5 4
row6  5 5 1 5 5 5 5 4
row7  4 3 4 4 4 4 4 4
```

编号→文件名：0 `WaterWater.png`、1 `WaterShore.png`、2 `LandLand.png`、3 `FarmLand.png`、4 `snowland.png`、5 `IceWater.png`、6 `RoadLand.png`、7 `ShallowsWater.png`、8 `Reserved.png`。编号 8 在矩阵中不出现，仅表内保留。
- 列类型规则（`0x10295d020..0x10295d070`）：层类型 = 图层地形类型；若该格无图层（−1）则用本格自身地形类型。
- 行类型：覆盖类型（缓存覆盖优先，否则基础地形类型），其 blend_type 取数据记录 +0x64。
- 134 种地形 blend_type 分布：0:62、1:10、2:11、3:15、4:9、5:10、6:4、7:13。
- 当前回放地图：`data/map.json` 只有 4 个格子字段（shape/elevLevel/layerType/terrainType），**没有混合编号列**；按上述规则对全部 14,400 格计算，全部得 2（LandLand.png），未知 0 格；地图内不出现任何水域地形 id（1,15,22,23,28,57,58,90,93,94,95,96,97,98,99,114,116,130）。
- 仍未证：图层化地形时 TerrainBlend 输出的混合 alpha（贴图红通道）由哪段着色器消费（TER-09）；本候选只做编号，不声称已接通混合渲染。TerrainBlend_ps 在图层情况下 `rgb = tile×(1−mask)+layer×mask`，非图层时 rgb=tile、alpha 来自混合贴图红色通道。

## 四、候选改动（work/r44/water/cand/）

- 变更：`app.js` 末尾唯一插入一处（`api.getWaterModel` 与 `?watermodel=0` 开关）；`index.html` 在 `colorcompose.js` 之后加三个脚本标签（waterdata / terrainblend-data / watermodel）。
- 新增：`water-def.json`（原样）、`waterdata.js`（由 `scripts/gen_data.py` 从 water-def.json 生成，UMD `WATER_DEF_RAW`）、`terrainblend-data.js`（同法从 r31 数据生成，`TERRAIN_BLEND_FIELDS_RAW`）、`watermodel.js`（UMD `R44_WATER`，Node 可直接 require）。
- `watermodel.js` 导出：常量表 `WATER_TYPES`、`RECORD_OFFSETS`、`BLEND_TEXTURES`、`BLEND_MATRIX`、`BLEND_TYPE_BY_TERRAIN`；函数 `normaliseWater`、`waterType`、`waterColour`、`specularFactor`、`blendTypeOf`、`blendColumnType`、`blendBucket`、`blendTextureName`、`blendBucketFor`、`describe`。无任何绘制调用、无 DOM、无状态。
- 合并建议：**可作为“规范数据 + 只读接口”合并**（推荐合入 `watermodel.js` 与两份数据及三个脚本标签、一个 API）；**不要据此声称 COL-13/COL-14/COL-15 或 TER-17 已在正式渲染中实现**——正式版仍无水面着色器路径与混合贴图采样路径。下一步要实现水面渲染，仍需补水面几何与 UV/法线/时间输入，以及确认地图对象 `+0xec` 当前水域类型从何处得到。

## 五、自测结果

`node scripts/test_watermodel.mjs` → `results/unit-results.json`：**41/41 通过**。覆盖：
- A 数据完整性（原始文件哈希、21 条、名称顺序、字段齐）：4 项
- B 常量映射（Default 数值、旋转弧度、Evening 取值、越界规则、Dimmed/Default 差异、7 类表、公开版 WATER_DEFAULT 等）：13 项
- C 着色器公式（颜色项、深度、可见性 B 与 alpha、海滩混合、Evening 水色）：7 项
- D 高光因子（镜像=1、反向=0）：2 项
- E 编号（矩阵 64 数、9 名、134 地形、直方图、编号映射、列规则、bucket 2/3→LandLand/WaterShore、未知→null）：9 项
- F 当前地图（14,400 格全编号 2、无水地形、字段只有 4 个）：3 项
- G 默认路径未变（与 public 的差异仅 2 改 4 增；app.js 纯增；index.html 只多三个脚本标签）：3 项

未做：浏览器实跑（本机未起服务；且本候选不改任何绘制，属实无视觉可比）。该缺口如实记录；如需端到端确认页面加载不报错，可由有浏览器的兄弟任务或 Lead 起静态服务后打开 `?watermodel=1` 并调用 `api.getWaterModel().describe()` 验证（预期返回 21 种名称与 9 个贴图名）。

## 六、清理

- 未创建 Chrome 配置/缓存目录、未起服务；`tmp/` 为空目录；`scripts/__pycache__` 为 gen_data.py 的 Python 缓存（3 个 .pyc），属本次产生、可重建，已在 `CLEANUP-LOG.md` 记录（未删除工作区文件，保留）。
