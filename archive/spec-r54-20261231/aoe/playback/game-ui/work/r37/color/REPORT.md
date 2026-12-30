# R37-COLOR：颜色链核对与「距离雾」候选

日期：2026-12-27（Asia/Shanghai）
工作目录：`playback/game-ui/work/r37/color`
约束遵守：未修改 `public/`，未启动原版游戏，未提交/推送 git，端口由采集脚本自选（未动 54420），除自建 `tmp/chrome` 外未删除任何文件。

## 1. 结论

在网页当前的颜色管线中，规范已写明、但尚未接入的环节里，**距离雾**是最有据、风险最低、可以按原版公式逐行落地的一项。候选已实现（默认开启，`?distfog=0` 回退），公式与常量均取自原版合成着色器与内置 Default 预设，没有拟合参数。它使世界区 SSIM 从 0.5995 变为 0.5815（下降），原因是当前网页的画面整体已比参考偏亮（偏置 +5.81），距离雾在画面上方再加最多约 0.25×0.25×0.95 的线性量（顶部最大、向下渐减），把偏置推到 +13.67。**这是「按原版补上一段缺失逻辑」的候选，不是评分提升项**；是否在正式默认中启用、以及与光照/地形链一起重算后的净效果，交由 Lead 在整体口径下决定。

## 2. 有规范依据但未接入（或被近似）的清单

| 项 | 规范依据 | 现状 | 说明 |
|---|---|---|---|
| 距离雾 | COL-01 第 3 步；`CombineTerrainSpriteSMP_ps` :65–71；ENG-15 | 本候选之前完全缺失 | 本次实现；开关固定 1.0，可见强度 0.25、色 [0.25,0.25,0.25]（Default） |
| 五步后处理中的逐级饱和 | `:566–576` 的 `mad_sat` / `mul_sat` | 当前只在末尾一次 clamp | 对 1 帧做数值验证：逐级饱和与末尾截断有约 4114 个像素不同，量级极小（≤ 1–2/255 级差），暂列近似项 |
| 晕影（vignette） | COL-01 第 6 步（`:551–565`） | 未接入 | 引擎公式与参数（AO_Vignette=0 于参考机）不生效；需先确认参考机选项 |
| 视野雾/边界 | COL-01 第 4 步；p1-fog SPEC | 仅 `?fog=engine` 试验，默认关 | 运行期调色表未取得（FOG-04），不伪造 |
| 辉光（bloom） | COL-01 第 5 步、BLOOM | 未接入 | 参考机 AO_Bloom=0，不影响本组参考帧 |
| 光照贴图生成与法线 | COL-02/24/25 | 部分接入（地形光照层） | R33/R35 已做地形与精灵采样；本轮未改 |
| 颜色校正预设选择规则 | COL-19、COL-U-07 | 固定 Default | 19 套预设已导出，选择规则未读，不猜测 |
| 显式 sRGB 转换 | COL 规范结论一 | 无 | 原版表面为 UNORM、硬件不做 sRGB，本来就无需转换；非缺失项 |
| 伽马指数 | `:577–580`、COL-U-02 | 菜单 1.00 时按恒等处理 | 参考机 AO_GammaIntensity=0，伽马段关闭；指数含义待运行期取证 |

## 3. 候选实现

文件：`snap/colorlight.js`、`snap/app.js`（相对 `base/`，`base/` 逐字节等于 `merge2/snap` 即当前 `public`）。差异见 `results/cand-app.diff`、`results/cand-colorlight.diff`（共 91 行）。

**公式（原版 `CombineTerrainSpriteSMP_ps` :65–71 逐行直译）**

- `r0.w = 1 - v1.y`；`r3 = r0.w * cb0[13].yzw`（距离雾色）；`r4 = r3 * cb0[2].y`（强度开关）；`r0.w = cb0[2].x * cb0[13].x`（雾开关 × 可见强度）；`r4 = r0.w * r4 + r0`；`movc` 按 `cb0[2].x != 0` 取加雾结果。
- 常量来自 `work/p1-spec/p1-arch/.../canonical/p1-engine/SPEC.md` §ENG-15 与 `canonical/p1-fog/SPEC.md` 常量表：`g_OptionDistanceFog = 1.0`（`fmov` 0x10290cc3c）、`g_OptionDistanceFogIntensity = 1.0`（0x10290cc9c）为引擎硬写常量，用户选项 AO_DistanceFog / AO_DistanceFogIntensity 从未被读取；`g_DistanceFogVisibleIntensity = 0.25`、`g_DistanceFogColor = [0.25,0.25,0.25]` 取自游戏自带 `terrain/colorcorrection_json/colorcorrection.json` 的 Default 段。
- 方向：`v1` 为世界纹理的屏幕纹理坐标（顶点着色器 `OUTPUT1.xy = INPUT1.xy`，即顶向下 UV），故 `1 - v1.y` 在屏幕顶部为 1、底部为 0（雾在画面上方最强、向下减弱）；GL 侧 `gl_FragCoord.y` 自下而上，屏幕顶部对应 `uH`、底部对应 0，所以 `gl_FragCoord.y/uH` 与 `1 - v1.y` 相等、方向一致。注意读取时纹理做了上下翻转（`uH - 1 - ip.y`），雾项用 `gl_FragCoord.y`（不翻转）；这一点由公式自证，不依赖截图拟合。
- 位置：按 COL-01 次序放在五步颜色校正之前、伽马之前；作用于世界层（`#map` 画布），HUD 是其后绘制的 DOM/独立画布，天然不在后处理内（COL-21）。

**开关与回退**

- `?distfog=0` 关闭雾项（进入 `uDFI = 0`），其余管线不变。
- 2D 路径（`applyPost2D`，GL 不可用时）同步实现同式，行中心 `(row + 0.5)/h`。
- 未用参数拟合任何值。

## 4. 自测与 18 帧对照

采集：`node scripts/capture.mjs --variants cand --query "" --out results/capture-cand-df.json`（默认开）、`--query "?distfog=0" --file-prefix off-`（回退）。两次均 `ok=true`、18 记录、18/18 帧状态与预期相符、0 请求失败、0 非取消失败、0 HTTP≥400、0 异常、0 控制台错误。
评分：`pairscore.py`，参考帧 18 张，世界区 ROI (340,100)–(1530,940)。

| 指标 | merge2 基线（=public） | 候选（距离雾开） | 回退（`?distfog=0`） |
|---|---|---|---|
| 世界区 luma SSIM | 0.5995 | 0.5815 | 0.5995 |
| 世界区 RGB SSIM | 0.6167 | 0.5890 | 0.6167 |
| 世界区 MAE | 23.32 | 24.49 | 23.32 |
| 世界区 bias | +5.81 | +13.67 | +5.81 |
| 整屏 luma SSIM | 0.5695 | 0.5348 | 0.5695 |
| 整屏 MAE | 28.41 | 30.49 | 28.41 |

- **回退等价性**：`?distfog=0` 的 18 帧与 `merge2/shots/cand` 逐像素对比，37,324,800 个像素中 0 个不同，最大差 0。说明候选在关闭时对正式默认零影响。
- **HUD 不受影响**：候选开/关两张截图对比，差异只出现在 `#map` 世界画布内（y 26–1042，含左右延伸到 x 0–1919 的地形），HUD 实测矩形（小地图画布 1556..1904 × 891..1079、时代标签、底部控制条实心区）内变化像素为 0；`#hudtext`、`#minimap` 等是独立叠层。详见 `results/hudcheck-df.json`。
- **数值诊断**（仅方向性参考，非拟合）：在 merge2 截图基础上单独施加「距离雾」量，SSIM 0.5995→0.5998（若在 grade 前施加，量要点乘 0.95），偏置 +5.81→+13.45；在 grade 中逐级饱和与末尾截断无净差。说明 SSIM 下降不是雾公式错误，而是当前世界层偏亮（+5.81）与参考本就有雾（参考更暗）之间的叠加。Mae/Ssim 只作定位证据，不用来调参。

## 5. 风险与未决

1. **SSIM 下降**：以当前世界层亮度状态，按原版加雾会让世界区 luma SSIM 降约 0.018、整屏降约 0.035。这是规范正确性与当前分数之间的真实取舍，不能靠改强度调和（强度由内置预设固定）。
2. **雾色/强度取自 Default**：同「颜色校正预设选择规则未读」，若对局实际选用其他预设，四项值会不同（如第二套为 [0.25,0.20,0.10]）。需要「运行期取证」确认选择规则后再定。
3. **逐级饱和**：五步链当前仅在末尾截断一次，与 `mad_sat`/`mul_sat` 的逐级饱和有小量像素差（单帧约 4114 个像素，差值 1–2/255 量级），未在本次改动范围。
4. **参考机伽马/雾/晕影/辉光选项**：AO_GammaIntensity=0、AO_Fog=0、AO_Vignette=0、AO_Bloom=0、AO_ColorCorrection=1、AO_AntiAlias=1，各段开关按此关闭；若日后换参考机需重查。
5. **尚未与光照整体重算**：本轮只加雾，不碰其他环节；整链在光照修正后的净效果待验证。

## 6. 运行期取证方案（不猜）

1. **预设选择规则（COL-U-07）**：在游戏内切换「颜色校正」预设，同时读取合成段常量区 `cb0[8].w`（饱和度）、`cb0[9].x`（对比度）、`cb0[9].y`（亮度）、`cb0[9].z`（色调因子）、`cb0[10].xyz`（色调色）、`cb0[13].xz`（距离雾强度/色）、`cb0[11].w`（地形色修正）的实际写入值；或在渲染线程挂接 0x10290cd00 帧函数，记录从 `x22+0xc8`/`+0xcc` 读到 `cb0[13]` 的每个预设索引的写入，验证 Default 是否为本录像所用预设。当前候选按 Default 取值。
2. **伽马指数（COL-U-02）**：在选项菜单把伽马从 1.00 调至 1.10，读取 `cb0[4].x` 的变化，确认是 1/菜单值 还是菜单值本身。
3. **视野雾调色表（FOG-04）**：运行期从状态→颜色表地址取数（静态表本体在堆），取得后按 p1-fog 规范另立候选，不在本轮范围。

## 7. 交付物

- `snap/`：候选快照（`colorlight.js`、`app.js` 两文件改动，其余与 `base/`/public 逐字节一致）。
- `results/`：`capture-cand-df.json`、`capture-cand-dfoff.json`、`ref-vs-cand-df.json`、`ref-vs-cand-dfoff.json`、`hudcheck-df.json`、`cand-app.diff`、`cand-colorlight.diff`。
- `shots/cand/`：候选 18 帧、回退 18 帧。
- `scripts/`：`capture.mjs`、`pairscore.py`、`hudcheck.py` 及模拟脚本。
- 哈希：`snap/app.js` sha256 `dce29a237b8d43d9956297a9946696385fd68681e281cc32d01bbbae48183b48`；`snap/colorlight.js` `d379f7cd007222a72e52f147eb4ed7e7108bc2e0b60e4ec87b81f93f36bbfe56`；基线 `base/app.js` `b4812c6d6bc71f0c67b65bca46e5cfedc2c2e38e36f5e74330a93776a39659bd`、`base/colorlight.js` `705f9badc3ec00da351bd395339edef6a7b3aa53e2d618634d97f07fb9e02c6a`。
- 清理：已删除自建 `tmp/chrome`（约 98 MB，三次采集的无头浏览器配置与缓存）；`tmp/` 已空并移除。未重启或杀死其他进程的服务（采集脚本自起自停）。
