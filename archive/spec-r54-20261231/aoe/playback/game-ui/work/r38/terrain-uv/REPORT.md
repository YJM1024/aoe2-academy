# R38 地形纹理（terrain-uv）：UV 相位、取整与 mip 选择的原版依据

日期：2026-12-27　执行：r38-terrain-uv　工作目录：`playback/game-ui/work/r38/terrain-uv/`
性质：静态取证 + 数值验证。未启动原版游戏，未改 `playback/game-ui/public/`，未提交 git。默认候选无改动（见 §六）。

## 一、对外结论

1. 地形贴图的坐标公式已经由原版程序证实：纹理坐标由 CPU 按世界格坐标直接写入，每十格重复一次，**不含任何额外相位，也不做整纹素取整**。网页现有默认的贴图变换在数学上与这条公式逐点等价（20 万组随机相机与地图点，最大误差 1.5×10⁻¹¹ 纹素）。
2. mip 选择（原版采样时实际取哪一级）**仍未取得依据**。着色器只声明使用名为 `sAnisotropic` 的各向异性采样器，但该采样器的具体状态（过滤方式参数、最大各向异性倍数、LOD 偏置）在本机能读到的程序与数据里没有可定位的构造点；数据文件的 mip 层数字段与实际层数也互相矛盾（见 §三）。因此不新增任何 mip 层级选择、不放宽任何拟合值，mip 问题如实留作未证。
3. 结论：这一步不改变正式版本画面。现有 UV 主公式可记为「逻辑一致（已证）」；mip 选择记为「未证，保持现状」。不需要候选补丁，也不需要回退开关。

## 二、逻辑一致性结论表

| 规则 | 原版依据 | 候选/现状 | 结论 |
|---|---|---|---|
| 地形纹理 UV 由每格四角的整数世界坐标经 `(fmod(坐标,10)+格内偏移)/10` 生成，每 10 格重复 | CPU 顶点生成函数（Mac 版 VA 0x10295a1d4）把 `fmod(col,10)/10`、`fmod(row,10)/10` 写入顶点记录 `[+0x18]/[+0x1c]`（0x10295a210–0x10295a240）；顶点填充函数（VA 0x10295a3d4）同式，并对相邻相位加 1 后重新除 10（0x10295a484–0x10295a4dc、0x10295a4c0–0x10295a4d8、0x10295a5dc） | 现有 `TERRAIN_UV_MODE` 默认开启的 DOMMatrix 贴图变换（public/app.js 1459–1467 行） | 已证：公式一致 |
| UV 无额外相位常数 | 同两条函数：UV 直接由坐标计算，无加减常量；旧拟合值 (4.5, 0.5) 找不到任何程序出处 | 同上 | 已证：相位为 0 |
| UV 不做整纹素取整 | 同两条函数：中间量全是浮点 `fdiv/fadd`，取整只用于查高度场下标（`fcvtzs/fcvtms`），不写回 UV | 同上 | 已证：连续浮点坐标 |
| 顶点着色器把 CPU 写入的 UV 原样传给像素着色器除以纹理尺寸 | `TerrainSolid_vs.txt` 第 27–28 行（指令 13–14）：`div o1.zw, v0.xxxy, cb0[4].xxxy`（地图归一化），`mov o1.xy, v1.xyxx`（UV）；纹理采样语义为 `TerrainSolid_ps.txt` 第 19 行（指令 6）`sample r0, v1.xy, t0, s4` | 同上 | 已证：无附加变换 |
| 颜色贴图使用各向异性采样器 | 反射：`TerrainSolid_ps.json` 第 4 行 只有 `sAnisotropic`（s4）；`TerrainSolidLayer_ps.json` 第 5 行、`TerrainBlend_ps.json` 第 5 行 同为 s4；遮罩用 `sBilinear`（s1） | 浏览器按 Canvas2D 图像绘制路径默认线性采样 | 采样器「名字」已证；其过滤状态未证 |
| 采样不显式指定 LOD | `TerrainSolid_ps`、`TerrainSolidLayer_ps`、`TerrainBlend_ps`、`TerrainAttributes_ps` 反汇编中无 `sample_level`、无 `sample_bias`、无 `sample_index`（results/evidence.json `lod_ops`） | —— | 已证：没有显式 LOD/bias 指令 |
| mip 选择（等价于采用哪一级、是否各向异性过滤） | 未取得 | 浏览器默认（2048 原图 + 画布缩放） | **未证** |

依据文件：`scripts/extract_evidence.py` 生成 `results/evidence.json`（schema `r38-terrain-uv/evidence/1`），包含 85 张 DDS 头、四条地形着色器关键行、lod 指令检查、反射绑定、CPU UV 反汇编窗口、基线哈希。

## 三、mip 选择的取证过程与阻塞点

1. **着色器层**：只有采样器名 `sAnisotropic`。DXBC 反汇编不含采样器状态（过滤类型、MaxAnisotropy、MipLODBias），状态由运行期创建并绑定。
2. **数据文件层**：`terrain/textures/2x/` 下 85 张地形 DDS 里，82 张头字段 `mip_count>0`（64 张写 3、16 张写 12、2 张写 1），但按 DXT1 块链逐级累加实际载荷，64 张「写 3」的文件实际是 10–12 层完整链（2048² 为 12 层，1024² 为 11 层），与头字段矛盾；另有 8 张非压缩 32 位图（g_kf1 等）与 3 张无 mip 图（g_bla 等）。**本场实际用到的 8 张**（g_des、g_ds2、g_fc1、g_fc2、g_fc3、g_fm1、g_fm2、g_for）头字段全写 3，而实际链为 12/11 层。这说明头字段不可信，但无法据此确定原版加载器最终上传了多少层、采样时取哪一级。
3. **程序层（已尝试、未找到）**：
   - Windows 主程序（AoE2DE_s.exe）与 Mac 主程序（Mach-O）：没有以 `D3D11_FILTER_ANISOTROPIC(0x55)` 组装的 52 字节采样器描述体；对两个程序的 `D3D11_SAMPLER_DESC` 结构模式做了宽松扫描（过滤值白名单、边界模式 1..5、浮点范围约束），均无命中（唯一命中为错位假阳性）。
   - 两个程序的字符串中均没有 `Anisotropic` 的 UTF-16 名称；Mac 程序里两处 `AnisotropicClamp/AnisotropicWrap` 属于 XNA 风格状态名表，与地形无关；Windows 程序没有这类名字。
   - Mac 程序有 `CreateSamplerState(D3D11_FILTER, D3D11_TEXTURE_ADDRESS_MODE)` 的函数名符号（Feral 兼容层内部），但调用点的常量没有以可读形式出现；`MaxAnisotropy`、`LODBias` 只在通用命名中出现，不能归到地形采样器。
   - 地形着色器的参数绑定函数（0x103239068）里，采样器通过名字字符串设置，没有设置过滤状态的指令；它写的是各贴图/光照参数，不包含采样器描述。
   - 结论：在上述静态范围内无法确定 mip 选择；要闭此问题需要运行期捕获（同场的原版画面逐区域对照，或对运行中的进程/图形 API 采样器创建做观察），不属于本轮授权范围（本轮不启动原版游戏）。

## 四、数值验证（UV 公式等价）

`scripts/verify_uv_math.mjs` 对 200,000 组随机值（缩放 0.75–1.25、相机位置、120×120 地图内世界点）计算：

- 网页：`app.js` 1459–1467 行的 DOMMatrix 贴图变换（把屏幕点映回贴图纹素坐标）；
- 原版：`texel = fmod(世界坐标, 10) × 204.8`（2048 像素 / 10 格）。

两者按 2048 周期取模比较，最大误差 1.46×10⁻¹¹ 纹素，**相位常数 0**；输出 `results/verify_uv_math.json`，`pass: true`。

注：验证只覆盖「屏幕点 → 纹素坐标」这一段纯数学关系，不涉及浏览器实际采样过滤（mip 选择、各向异性），后者如实未证。

## 五、依据摘录（定位用）

- `TerrainSolid_vs.txt` 第 27–28 行（指令 13–14）：`div o1.zw, v0.xxxy, cb0[4].xxxy`；`mov o1.xy, v1.xyxx`。
- `TerrainSolid_ps.txt` 第 14、19 行（指令 1、6）：`dcl_sampler s4`；`sample r0.xyzw, v1.xyxx, t0.xyzw, s4`。
- `TerrainSolidLayer_ps.txt` 第 22–24 行（指令 9–11）：底色、图层用 s4（各向异性），遮罩用 s1（双线性）。
- 反射 `TerrainSolid_ps.json`：`4 t/s sAnisotropic`、`0 t/s g_TileTexture`。
- CPU：0x10295a210–240（UV = fmod/10）、0x10295a484–4dc（填充端同式与 +1 相位）、0x10295a5dc–5e0（相邻顶点相位 +1 后 /10）。
- 现有实现：public/app.js 1459–1467（DOMMatrix 贴图变换）、1534（按图案填格）；基线 SHA-256 `b4812c6d…a39659bd`（351,267 字节），与 R37-MERGE2 快照 `work/r37/merge2/snap/app.js` 字节一致。

## 六、候选与开关

- **无候选补丁**：UV 公式已一致，mip 选择未证且没有依据可写。新增任何层级选择或过滤参数都属于无依据的参数，按 AGENTS.md 不入正式版。
- `cand/` 目录留空（不生成副本），现有 `?terrain=legacy` 回退开关保持原样，public 未改动。
- 表现差异（归第二步）：浏览器与 Windows 原版的各向异性过滤/mip 选择可能产生远处纹理清晰度差异；在 mip 依据取得之前只记录，不调参数。

## 七、未证边界

1. 采样器的实际过滤状态（过滤类型、最大各向异性、LOD 偏置）未取得。
2. DDS 头字段与实际 mip 链不一致，原版加载器上传的层数未证。
3. 未做运行期对照；本轮结论仅为静态逻辑层。
4. 各向异性过滤的精确逐像素表现、浏览器 Canvas2D 缩放与 D3D11 过滤的差异未量化。

## 八、文件清单

- `REPORT.md`（本文件）
- `scripts/extract_evidence.py` → `results/evidence.json`
- `scripts/verify_uv_math.mjs` → `results/verify_uv_math.json`
- `cand/`（空）

清理：本轮未产生浏览器配置、缓存或快照目录，无临时文件需删；仅生成上面两段结果文件。清理记录已写入 `work/CLEANUP-LOG.md`。
