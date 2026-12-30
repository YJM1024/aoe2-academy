# R44-WATER 给 Lead 的结论摘要

## 结论（原版依据，可直接引用）

**水色**：
- 原版水面颜色按“水域类型”配置，共 21 条，安装包 `water_def.json` 原样可读；每条按记录偏移绑定到 11 个着色器常量（水色/天空色/太阳色/太阳方向/两档强度/高光强度与幂/地图与海底缩放/三个波浪参数/天空穹顶旋转与缩放/三张纹理），`g_seaFloorIntensity` 等是乘在纹理采样上的**强度**而不是因子表。
- `Water_ps.asm` 逐行（真实行号=指令号+15）：30/31 采可见性 t3、深度 t4；119 海底×强度；120–121 天空×强度×天空色；122 海底项×水色+天空项；98–105 高光因子；**123–125 高光 = 因子 × 可见性alpha(r0.w) × g_specularColor × 强度 × 可见性B(r0.z)**（修正此前只写 B 的记录）；126 输出=(两项和)×深度透明度+高光；127–134 `g_SampleBlendTexture==1` 时乘海滩混合强度(t5，uv=(u,1−v)) 到 rgb 与 alpha。
- `g_SampleBlendTexture` 由 `0x103238aa8` 设 0（首趟 WaterBlend 只出透明度）、`0x103238bb0` 设 1（主趟），不在绑定函数里。
- 正式版现状：`public/app.js` 的 `WATER_CLASS/WATER_DEFAULT` 只是 Default 的 7 类水文表（land/walkable/shallow/normal/deep/ocean/shoreless，含 reflectivity/height_mult/opacity），无颜色字段、无水面渲染；`colorpipe.js waterColour()` 未被调用。当前回放地图无任何水域地形类型，所以当前画面不产生水面像素。

**混合贴图编号（TER-17）**：
- 直接表：`blend_type`（覆盖类型，行）×`blend_type`（列：图层类型，无图层则本格类型）→ 二进制 `0x104d38168` 的 8×8 矩阵 → 9 个文件名（0 WaterWater/1 WaterShore/2 LandLand/3 FarmLand/4 snowland/5 IceWater/6 RoadLand/7 ShallowsWater/8 Reserved）。134 种地形 blend_type 分布 0:62,1:10,2:11,3:15,4:9,5:10,6:4,7:13。
- 当前地图 14,400 格全为编号 2（LandLand.png）；`data/map.json` 只有 shape/elevLevel/layerType/terrainType 四列，无混合编号列（可从 blend_type 推出）。
- 仍未证：图层混合 alpha 的着色器消费（TER-09）。

## 候选（work/r44/water/cand/）
- 纯数据+纯函数：`watermodel.js`（导出常量、记录偏移、矩阵、9 名、134 地形编号，以及 `waterColour`（上条公式）、`specularFactor`、`blendBucketFor` 等），`waterdata.js`/`terrainblend-data.js` 由 `scripts/gen_data.py` 生成，`water-def.json` 原样复制（sha256 59596e73…d20d8）。
- `app.js` 仅末尾插一段 `api.getWaterModel()`（`?watermodel=0` 关）；`index.html` 仅加三个脚本标签；无渲染改动、无 DOM/状态。与 public 的差异经测试确认只有这 2 改 4 增；默认渲染逐字节一致。
- 测试：`node scripts/test_watermodel.mjs` → `results/unit-results.json` 41/41 通过（数据 4、常量映射 13、公式 7、高光 2、编号 9、当前地图 3、默认路径未变 3）。
- 未做浏览器实跑（未起服务、未开 Chrome，候选不改绘制，无可比视觉）。如需页面加载冒烟，起静态服务打开 `?watermodel=1` 调 `api.getWaterModel().describe()` 即可。

## 建议
- 可合并为“规范数据 + 只读接口”；**不得据此声称 COL-13/14/15 或 TER-17 已在正式渲染实现**。要实现水面渲染还需补水面几何（法线、视线、平面 UV、时间）与“地图对象 +0xec 当前水域类型”的来源。
- 详见 `REPORT.md`。
