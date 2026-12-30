<!-- r54:nav:start -->
# P11 §3 着色器程序（46 程序 / 87 文件）

> r54 金字塔篇文件 · **V09-C03** · 所属卷：[V09　完整性底账与证据附录](README.md)
> 原文逐字保留、未改写：src 载荷块内为源文件原始字节；导航、来源指纹与篇尾链接由 `scripts/build_pyramid.py` 生成。

**来源指纹**

| 项 | 值 |
|---|---|
| 源文件 | `playback/game-ui/work/r53/console/SPEC-FULL.md` |
| 源文件 sha256 | `f32b2e4c427f540d4b0496b1af370d0c96f8296defab58f1ebf76730b531a5e4` |
| 源行区间 | L2750–L2810（61 行） |
| 原文字节 | 9,244 |
| 本篇原文 sha256 | `346e6a3093be23a45aa0dae91f9d0dbdf4a66172a2a945a6ae447247acc9a685` |

**定位**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V09-C02](02-code-modules.md) · 下一篇：[V09-C04](04-resource-groups.md)

**本篇小目录**（按源文标题行；行号为源文件行号，正文见下方 src 载荷块）

- L2750　3. 着色器程序（46 个程序 / 87 个文件）

<!-- r54:nav:end -->
<!-- r54:src:start -->
### 3. 着色器程序（46 个程序 / 87 个文件）

全部位于 `resources/_common/shaders/d3d11/`，格式 DXBC。完整常量与绑定反射见 `data/shader-reflection.tsv`，旧规范已有全表（`work/p1-spec/p1-engine/evidence/shader-inventory.md/.json`）。「调用方」是引用该程序名的引擎函数。

| 程序 | 文件 | 调用方 | 覆盖 | 说明 |
|---|---|---|---|---|
| CombineTerrainSpriteSMP | 2 file(s), ps+vs | `0x10290b778` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| CopyDirect | 2 file(s), ps+vs | `0x10290b778` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| HUDIcons | 2 file(s), ps+vs | `` | 已覆盖 | UI-18：vs 变换、ps sample(g_icon,sPoint)*v2、常量仅 g_default_transform；程序名无直接引用、调用方未定位 |
| HUDOverlayWires | 2 file(s), ps+vs | `0x102912148` | 已覆盖 | UI-19：vs 变换、ps 顶点色直通且 alpha 置 1、常量 g_viewSizes；绑定 R1 线批次 0x10291612c |
| HUDStatusBars | 2 file(s), ps+vs | `0x102912148` | 已覆盖 | 界面分册 §8 OV-02：血条叠加程序，顶点色直通（mov o0,v1），三段四顶点几何；世界分册归属表亦列 |
| HUDTerrainWires | 2 file(s), ps+vs | `0x102912148` | 已覆盖 | UI-19：vs 变换、ps 特殊路径 v2.w==50/51、常量 g_viewResXY；绑定 J 待画批次 0x102915f38 |
| ImGui_SLD | 2 file(s), ps+vs | `` | 未覆盖 | 测试/调试/着色器测试类（无正式画面路径）；旧规范有提及无规则 |
| ImGui_SMX | 2 file(s), ps+vs | `` | 未覆盖 | 测试/调试/着色器测试类（无正式画面路径）；旧规范有提及无规则 |
| MouseIcon | 2 file(s), ps+vs | `` | 已覆盖 | UI-18：g_pos_scale/g_pos_base/g_uv_scale/g_uv_base/g_color 与 ps 规则；调用方未定位 |
| Particles | 2 file(s), ps+vs | `0x1029e4d20,0x103784374,0x10292da48` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| SpriteShadows | 2 file(s), ps+vs | `0x10295560c` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| Sprites | 2 file(s), ps+vs | `0x1029200d4,0x10295560c` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| SpritesSLD | 2 file(s), ps+vs | `0x10295560c` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| TerrainAttributes | 1 file(s), ps only | `0x103235b84` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| TerrainBlend | 2 file(s), ps+vs | `0x103235b84` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| TerrainLightmapDebug | 1 file(s), ps only | `0x103235b84` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| TerrainSelect | 1 file(s), ps only | `0x103235b84` | 已覆盖 | 世界分册 §12.1：逐指令规则、绘制入口 0x103238ddc、g_SelectionIntensity |
| TerrainSolid | 2 file(s), ps+vs | `0x103235b84` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| TerrainSolidLayer | 1 file(s), ps only | `0x103235b84` | 已覆盖 | 世界分册 §12.1：逐指令叠层公式、帧段 0x103238508、g_OverlayForEdges |
| TerrainWireframe | 1 file(s), ps only | `` | 已覆盖 | 世界分册 §12.1：常量色直通、线框几何 0x1029164c4、状态设置段 |
| TestPositionColorRot | 2 file(s), ps+vs | `` | 未覆盖 | 测试/调试/着色器测试类（无正式画面路径）；旧规范有提及无规则 |
| TestPositionUv | 2 file(s), ps+vs | `` | 未覆盖 | 测试/调试/着色器测试类（无正式画面路径）；旧规范有提及无规则 |
| TransformPCT | 2 file(s), ps+vs | `` | 未覆盖 | 测试/调试/着色器测试类（无正式画面路径）；旧规范有提及无规则 |
| TriangleTest | 2 file(s), ps+vs | `` | 未覆盖 | 测试/调试/着色器测试类（无正式画面路径）；旧规范有提及无规则 |
| Video | 2 file(s), ps+vs | `0x1010b48e4` | 已覆盖 | UI-21：vs 直通、ps sample + alpha 置 1；无直接调用方（0x1010b48e4 不是入口） |
| VideoSubtitleElement | 2 file(s), ps+vs | `0x1035188c4` | 已覆盖 | UI-21：g_default_transform/g_Color，单通道贴图 × 字色 alpha |
| VideoWebM | 2 file(s), ps+vs | `0x1035188c4` | 已覆盖 | UI-21：vs 直通、ps sample + alpha 置 1、videoQuad 几何；构造 0x1035188c4 |
| Water | 2 file(s), ps+vs | `0x103235b84` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| WaterBlend | 2 file(s), ps+vs | `0x103235b84` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| WaveAnim | 2 file(s), ps+vs | `0x103235b84` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| antialias | 2 file(s), ps+vs | `0x10290b778` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| bloomfilterhorz12 | 2 file(s), ps+vs | `0x10290bb08` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| bloomfilterhorz16 | 2 file(s), ps+vs | `0x10290bb08` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| bloomfilterhorz4 | 2 file(s), ps+vs | `0x10290bb08` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| bloomfilterhorz8 | 2 file(s), ps+vs | `0x10290bb08` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| bloomfiltervert12 | 2 file(s), ps+vs | `0x10290bb08` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| bloomfiltervert16 | 2 file(s), ps+vs | `0x10290bb08` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| bloomfiltervert4 | 2 file(s), ps+vs | `0x10290bb08` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| bloomfiltervert8 | 2 file(s), ps+vs | `0x10290bb08` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| colorPT | 2 file(s), ps+vs | `` | 未覆盖 | 测试/调试/着色器测试类（无正式画面路径）；旧规范有提及无规则 |
| downsample4 | 2 file(s), ps+vs | `0x10290bb08` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| ember | 2 file(s), ps+vs | `0x102f26830` | 已覆盖 | 世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述） |
| font | 2 file(s), ps+vs | `0x100411b98,0x100420b50,0x100422e00,0x10035ead4,0x102aa27a0` | 已覆盖 | UI-20：文字入口 0x102aa27a0 四程序选择与 font 程序规则（反射） |
| mdsf_font | 2 file(s), ps+vs | `0x102aa27a0` | 已覆盖 | UI-20：mdsf_font 常量与 ps 规则（反射） |
| mdsf_font_multiple | 2 file(s), ps+vs | `0x102aa27a0` | 已覆盖 | UI-20：多页 MSDF、六个纹理槽按 v2.x 选页、filtering 常量 |
| widgetui | 2 file(s), ps+vs | `0x103441d14` | 已覆盖 | UI-17：三条像素路径规则、三个常量、入口 0x103441d14 与缓冲登记 |

**着色器覆盖分组（第三轮重判后）**

- 已覆盖（39）：`CombineTerrainSpriteSMP`、`CopyDirect`、`HUDIcons`、`HUDOverlayWires`、`HUDStatusBars`、`HUDTerrainWires`、`MouseIcon`、`Particles`、`SpriteShadows`、`Sprites`、`SpritesSLD`、`TerrainAttributes`、`TerrainBlend`、`TerrainLightmapDebug`、`TerrainSelect`、`TerrainSolid`、`TerrainSolidLayer`、`TerrainWireframe`、`Video`、`VideoSubtitleElement`、`VideoWebM`、`Water`、`WaterBlend`、`WaveAnim`、`antialias`、`bloomfilterhorz12`、`bloomfilterhorz16`、`bloomfilterhorz4`、`bloomfilterhorz8`、`bloomfiltervert12`、`bloomfiltervert16`、`bloomfiltervert4`、`bloomfiltervert8`、`downsample4`、`ember`、`font`、`mdsf_font`、`mdsf_font_multiple`、`widgetui`。
- 未覆盖（7）：`ImGui_SLD`、`ImGui_SMX`、`TestPositionColorRot`、`TestPositionUv`、`TransformPCT`、`TriangleTest`、`colorPT`。

- 7 个未覆盖的测试/调试着色器：`ImGui_SLD`、`ImGui_SMX`、`TestPositionColorRot`、`TestPositionUv`、`TransformPCT`、`TriangleTest`、`colorPT`——二进制中无调用方（`data/shader-files.tsv` caller 列为空），旧规范只提及名称，无正式画面路径。
- 第三轮把此前只列名或属界面待补的 14 个着色器补齐为已覆盖：界面 11 个（UI-17/18/19/20/21）、地形 3 个（世界分册 §12.1）。

<!-- r54:src:end -->
<!-- r54:nav:start -->
---

**导航**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V09-C02](02-code-modules.md) · 下一篇：[V09-C04](04-resource-groups.md)
<!-- r54:nav:end -->
