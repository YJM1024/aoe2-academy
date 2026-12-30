# R42-compose 报告：统一全屏合成程序（COL-01 / TER-01 结构）

日期：2026-12-28。工作目录：`playback/game-ui/work/r42/compose/`。
基线：`playback/game-ui/public/`（app.js `d5f8f71f…`、colorlight.js `8a22c920…`、index.html `ecaba693…`、app.css `868f40f1…`；public 未改动）。
候选：`cand/`（与 public 的差异仅 `app.js`、`index.html`、新增 `colorcompose.js`；`colorlight.js` 未改）。
开关：`?compose=1` 显式启用，缺省关闭；关闭时走原路径（已用截图逐字节验证与当前正式版相同）。
规则台账：`work/r41/audit-rebase/tracks/world-color-fog-terrain-sprites-fx.tsv`。
规范：`work/p1-spec/p1-color/SPEC.md`（COL-01、COL-02、COL-05、COL-06、COL-07、COL-08、COL-10）；证据 `work/p1-spec/p1-color/evidence/asm/CombineTerrainSpriteSMP_ps.asm` 与 `disasm/*.refl.txt`。

## 1. 逐条核对结论

| 规则 | 台账状态 | 本轮核对结果 | 本轮动作 |
|---|---|---|---|
| COL-01 | CONFLICT | 默认仍是「逐格贴图 → 乘性光照层 → 精灵叠画 → 整幅 applyPost」，没有统一合成程序。规范要求 `:12-19` 地形预修正 → `:20` 采属性 → `:54-56` 光照 → `:63-64` 场景色混合 → `:65-71` 距离雾 → `:72-550` 视野雾/边界 → `:551-565` 晕影 → `:566-576` 五步后处理 → `:577-580` 伽马 → `:581` 输出，由**一个**像素着色器读 t0 地形色、t1 属性、t2 场景色、t3 调制、t4 元数据。 | **候选实现：`?compose=1` 时同一段 GLSL 按引擎次序做 地形预修正（恒等）→ 光照 → 场景α混合 → [距离雾/视野雾/晕影：缺输入，不执行] → 五步颜色校正 → 伽马（恒等）→ 输出。**默认未启用；结构差距在有开关时消失，缺的 4 段仍是显式不启用。 |
| TER-01 | CONFLICT | 默认单段 2D 画布，无属性缓冲。规范：地形=颜色缓冲+属性缓冲+合成三段。 | 候选新增**属性缓冲**：按同样地形三角（a,b,d + b,c,d）在屏幕空间光栅化，片元着色器对 3W×3H 光照标量纹理双线性采样（等价于把光照贴图作为顶点属性插值），写入 `attrTex.r`，alpha=覆盖。地形色缓冲、场景色缓冲各为一张 1920×1080 纹理。三段结构成立。 |
| COL-02 | PARTIAL | 常量已从二进制读出（r42-terrain 报告）：diffuse (1.25,1.10,1.00)、ambient (0.30,0.30,0.35)、base (0.05,0.10,0.15)。默认实现分两步：先按光照层乘法（顶点插值网格），再对整幅世界画布做五步。 | 候选在合成着色器内按 `:54-56` 直接算 `diffuse × attr.r + ambient + base`，只乘地形覆盖像素（attr.a>0），同一段内接五步后处理。与默认的数值结果对比见 §3。 |
| COL-03 | ALIGNED（近似） | 精灵系数 `1 − 0.05·sat(lightmap+0.25)²`（Sprites_ps :103-110）。默认在 R33_LIGHT 路径下对每个精灵 quad 取中心（canvas 2D 无逐像素钩子）。 | 候选在 compose 路径下保持同一公式与同一点采样（`R42_COMPOSE.spriteCoeff`，读候选自己构造的 3W×3H 标量纹理），不新增近似；逐像素仍未做（2D 精灵绘制的固有限制）。 |
| COL-05 | ABSENT | 规范 `:27-46`：权重来自元数据纹理第 4 分量，先 clamp 到 0.375 再 ×2，按 round(meta.w×32) 奇偶交替；`:41` 颜色校正总开关关时阴影色被置零。**元数据纹理在本页没有产出**（SP-29）；奇偶抖动无法求值。 | 候选只完成「颜色校正开时、阴影色=黑、强度=1、不抖动」这一支：把权重写成 `alpha = w` 的黑色场景层，由 COL-06 的场景α混合完成 `scene·(1−w)`；`g_ShadowColor` 的实际运行值未取得，默认预设下阴影色为黑属规范推得（见 §4）。其余支不实现。 |
| COL-06 | ABSENT | 规范 `:63-64` `r0 = r0 + 场景α × (场景色 − r0)`，位置在雾与后处理之前。 | 候选的合成着色器执行 `c = c + s.a*(s.rgb − c)`，场景色缓冲为独立 1920×1080 透明画布（straight alpha）。**alpha 语义未证**：页面 2D 精灵的 alpha 是否与引擎 t2 的 alpha 同义（是否等于覆盖率/不透明度），是本候选最大的 UNPROVEN，见 §4。 |
| COL-07 | PARTIAL（默认对） | 默认 `applyPost` 对整幅世界画布（含精灵）做五步每步 saturate（R41 已修）。 | 候选把五步移进合成着色器，每步 `clamp(…,0,1)`；`?compose=1` 时 `applyPost` 不再执行（`postCalls=0`，已核对捕获记录）。 |
| COL-08 | PARTIAL | 伽马 `exp(log|c|·g)`；g 的界面值到指数映射未证（COL-U-02），当前取 1.0 恒等。 | 候选同取 1.0 恒等（数值上不执行），保留代码注释与公式位置；若 g 变化需改 `uGI` 同样式。 |
| COL-10 | ABSENT | 公式在 `colorpipe.js` 实验模块；默认无晕影。参考采集机 `g_OptionVignette=0`（COL-17）。可见度权重（雾/视野）没有输入（FOG-05 颜色表也缺）。 | 候选**不执行**晕影片段（`last.vignette='off'`），不伪造可见度与颜色。 |
| COL-09 / COL-21 | ALIGNED | 五步只作用于世界合成结果，HUD/血条/小地图不受影响。 | 合成在精灵之后、HP 条与小地图之前执行，作用范围与默认一致；DOM HUD 不受影响。 |

## 2. 本轮代码候选：统一合成程序（`?compose=1`）

改哪里（共 3 个文件，均只在 `cand/`）：

- 新增 `cand/colorcompose.js`（15618 字节）：`R42_COMPOSE` 模块。
- `cand/app.js` 7 处（117 行 diff，`results/app.js.patch`）：
  - 第 10 行 `let ctx = null`（世界上下文；旧代码在 `draw()` 内 `const cv = $('#map'), ctx = cv.getContext('2d')`）；
  - 第 1017-1018 行 `r34SpriteLight` 在 compose 路径下读 `R42_COMPOSE.spriteCoeff`；
  - 第 1340-1370 行 `r38ShadowDraw`：compose 路径下把阴影权重写成 `alpha=w` 的黑色（`source-over`），非 compose 路径保持原 `multiply`；
  - 第 1939 行与 2060-2070 行：`draw()` 开头 `ctx = mainCtx`；地形画完后若 `?compose=1` 调 `R42_COMPOSE.begin(ctx, {key,W,H,elev,shape})`（缓存 3W×3H 光照标量纹理），否则走原 `R33_LIGHT.apply`；
  - 第 2141 行：精灵循环前把 `ctx` 切到 `R42_COMPOSE.sceneCtx()`（1920×1080 透明画布，每次清空）；
  - 第 2397-2412 行：精灵循环结束后 `R42_COMPOSE.compose(mainCtx, …)`，把 GL 结果 `drawImage` 回 `#map`，并跳过原 `applyPost`。
- `cand/index.html` 第 185 行：在 `colorlight.js` 之后加 `<script src="/colorcompose.js"></script>`。

合成着色器（`colorcompose.js` 的 `FS_COMPOSE`）逐行对应引擎：

```
ivec2 tp = ivec2(ip.x, uH - 1 - ip.y);           // GL 原点在左下，画布 y 向下
vec4 t = texelFetch(uTerrain, tp, 0);            // t0 地形色（画布已是不透明 RGBA）
vec4 s = texelFetch(uScene, tp, 0);              // t2 场景色（straight alpha）
vec4 a = texelFetch(uAttr, ip, 0);               // t1 属性缓冲：r=光照标量，a=地形覆盖
vec3 c = t.rgb;                                  // :12-19 预修正：地形色调=1、辉光修正关 → 恒等
if (a.a > 0.0) c *= uDiff * a.r + uAmb + uBase;  // :54-56 光照，仅地形覆盖像素
c = c + s.a * (s.rgb - c);                       // :63-64 场景α混合
// [距离雾 :65-71 / 视野雾 :72-550 / 晕影 :551-565] —— 输入缺失，不执行
if (uCC == 1) {                                  // :566-576 五步（Default 预设），每步 clamp
  float luma = dot(c, vec3(0.2126,0.7152,0.0722));
  c = clamp(0.99*(c-luma)+luma, 0.0, 1.0);
  c = clamp(1.01*(c-0.5)+0.5, 0.0, 1.0);
  c = clamp(c*0.95, 0.0, 1.0);
  c = clamp(c, 0.0, 1.0);
}
// :577-580 gamma exp(log|c|·g)，g=1.0 恒等；:581 输出
o = vec4(clamp(c,0.0,1.0), 1.0);
```

属性缓冲（`VS_MESH` + `FS_ATTR`）：每个地形格沿 b–d 对角线拆成两个三角，顶点 = 该格四个角的地形投影屏幕坐标（含高度抬升，与地形绘制共用 `terrainScreenX/Y`）与格坐标；片元以 `vUV = cell / (W,H)` 对 3W×3H 光照纹理做 `texture()`（LINEAR），与 `colorlight.js` 的 `FRAG_MESH` 语义一致，也等价于引擎把光照贴图作为顶点属性在三角内插值。光栅化在 viewport 内**无混合、无深度**，绘制顺序与地形相同（painter order），最后一个覆盖的三角即屏幕上可见的地形。每帧进入光栅化的可见格在 757–990 个之间（18 帧实测）。

依据与反思：

- 为什么这样拆：规范明确「一个像素着色器读 t0–t4」，原来分两步（先乘法光照、再对整幅世界 applyPost）会让精灵先被光照层乘、后又被五步后处理，且没有场景 α 混合这一步；候选让精灵先进入场景缓冲，只在合成一步里被光照后的地形衬底并通过 `mix` 加入，然后才做五步。
- 为什么阴影改成 alpha：2D 的 `multiply` 只能在已有像素上相乘；透明场景缓冲会直接把系数画成浅色不透明矩形（本轮第一次冒烟实测到的白块，见 §3 的修前记录）。改成 `alpha=w` 的黑色后，`source-over` 的 `dst(1−w)+src(0)·w = dst(1−w)`，表达式上是同一个乘法，且 `w` 的推导（`clamp(sv,0,0.375)·2`）与原来完全一致，未引入任何新参数。
- 为什么恒等/不启用：晕影参考机开关为 0；距离雾/视野雾缺选项值和可见度颜色；地形色调、辉光修正无运行值；伽马指数映射未证（COL-U-02）；阴影元数据纹理不存在、奇偶抖动无法求值、`g_ShadowColor` 运行值未读取（用 Default 预设推出的黑色）。以上均在 `state.last` 与报告 §4 中显式登记，不做默认值猜测。

开关/回退：`?compose=1` 才启用；`?compose=0` 或不带参数时 `R42_COMPOSE.on=false`，`begin()` 返回 false，走原来的 `R33_LIGHT.apply` + `applyPost` 路径。已用 `cand` 无参数抓 hd-01：与同 session base 逐字节相同（diff 0 像素，`capture-smoke-off.json`）；`compose` 状态 `on:false, composeCalls:0, postCalls:19`。`?colorlight=0` 时 `R33_LIGHT_ON=false`，compose 也不启用（`begin` 前提含 `R33_LIGHT_ON`）。

性能与内存：18 帧捕获中 `compose` 单步耗时（`meshAttr` + 三次纹理上传 + 合成 + `drawImage` 回 2D）最小 1.4 ms、最大 6.8 ms、中位 2.35 ms、均值 2.79 ms（m1 主机，headless Chrome）。相对默认多出的显存/内存为：GL 离屏画布 1920×1080 RGBA（≈8 MB）、属性 RGBA8 FBO 1920×1080（≈8 MB）、场景 2D 画布 1920×1080（≈8 MB）、3W×3H 光照纹理 360×360 RGBA（≈0.5 MB）；旧 `R33_LIGHT` 的 mesh 缓冲在 compose 路径下不再使用（`ST.r33LightApplied=false`，`R33_LIGHT.apply` 未调用，`postCalls=0`），两者不会同时占。

## 3. 自测

| 项 | 结果 |
|---|---|
| `node --check` cand/app.js、cand/colorcompose.js | 通过 |
| 与 public 的差异 | `diff -rq public cand` 仅 3 个文件：app.js、index.html、新增 colorcompose.js；`colorlight.js` 与 public 相同（`8a22c920…`） |
| 修前冒烟（`results/capture-smoke.json`） | 首轮 `webgl2 unavailable` 失败 → 改为对候选 canvas 直接取 `webgl2`；修复后首帧图出现大片白块 → 定位为 `r38ShadowDraw` 在透明场景缓冲上使用 `multiply`（空处被画成不透明浅色），改为上面 §2 的 alpha 写法后白块消失（`results/capture-smoke3.json`、`shots/cand/cand-hd-01.png`） |
| 18 帧捕获（`?compose=1`） | `results/capture18-compose.json`：ok=true，18/18 记录完成；`compose.on=true`、`composeError=null`、`composeCalls` 17–105 与 `frames` 相同；`postCalls=0`；网络请求 637/637，httpErrors/consoleErrors/exceptions 均 0 |
| 18 帧基线（同 session 重新抓 public） | `results/capture18-base.json`：ok=true；截图 `shots/base/`（当前 public 的基线；注意 `work/r41/color-terrain/shots/base/` 是更早一版 public，已不适用，本轮 diff 全部对当前基线） |
| 18 帧差异（cand `?compose=1` vs 当前 base） | `results/pixdiff18-compose.json`：playing 帧（hd-01..08）diffPixels 73.5%–77.6%，meanAbs 3.75–4.69，max 39；paused 帧（hd-09..18）56%–57%，meanAbs 3.5–3.6，max 54（hd-18 1.87/45）。**数值不作为验收依据**（规范 §9.1 的两步口径：先逻辑一致，后精确对比），只用于确认候选无结构性错误、可观察差异是预期中的「光照 + 场景混合 + 五步顺序」变化 |
| 候选关闭路径 | `results/capture-smoke-off.json`（`cand` 无 query）与同 session base 逐字节相同：diff 0 像素、max 0；`compose.on=false`、`composeCalls=0`、`postCalls=19` |
| 渲染时序核对 | compose 调用点位于精灵循环结束之后、HP 条与小地图之前（app.js:2397）；`applyPost` 因 `composeDone=true` 被跳过（记录 `postCalls=0`）；DOM HUD 不受影响 |
| 性能 | 见 §2 末；18 帧全部 headless 捕获在 ≈3 分钟完成，无超时 |

## 4. 未证明与边界（UNPROVEN）

1. **场景色 alpha 的语义（最大未证）**：候选把页面 2D 精灵画布的 straight alpha 当作引擎 t2 的场景透明度。页面里精灵的 alpha 来自解码后的 PNG（带抗锯齿边缘），是否与引擎场景 RT 的 alpha 通道同义（是覆盖率还是不透明度、是否被预乘）没有原文证据。若不符，`s.a*(s.rgb−c)` 的混合权重就会偏。需要：从引擎捕获一帧 t2 表面并比对其 alpha，或从 Sprite 光照/绘制程序反证。当前结果是「按规范写对了公式、输入语义待证」。
2. **阴影**：元数据纹理（t4）没有产出，奇偶抖动、`g_ShadowColor` 运行值、阴影强度选项（`g_ShadowStrength`）未接入；候选只实现 `shadowColor` 为黑且强度 1 的 Default 支。规范 `:41` 的颜色校正总开关与阴影色乘积未体现（CC 关时当前候选仍按 `alpha=w` 变暗，而引擎会把阴影色置零 → 这一支**未对齐**，默认 CC 开所以不影响本回放的自测）。
3. **距离雾 / 视野雾**：选项值未读取（COL-U-05），可见度颜色表缺（FOG-05）；候选不执行这两段，`last.fog='off'`。
4. **晕影**：参考机 `g_OptionVignette=0`，候选不执行；可见度权重输入也不存在。
5. **地形预修正**：`g_TerrainTintColor` 与 `g_OptionBloom` 两项运行值未读取，候选取恒等（不执行），不猜颜色/系数。规范 TER-12 指出地形色预修正含地形色调与辉光修正，本轮未实现。
6. **预设选择（COL-U-07）**：候选固定用 Default 预设（与现有 `DEFAULT_PRESET` 一致：sat 0.99、contrast 1.01、brightness 0.95、tint 0）；「哪张地图/场景用哪个预设」未证。
7. **伽马**：COL-U-02，界面值到指数映射未证，取 g=1（恒等）。
8. **色彩空间**：COL-28/COL-29，帧缓冲/中间表面是否线性未证；候选与现有实现一样按 sRGB 画布直通，未做 sRGB 转换。
9. **逐像素精灵光照**：COL-03 仍是每 quad 一个系数（2D 限制），在合成程序里未逐像素。
10. **性能口径**：`compose` 计时只覆盖 JS 侧到 `drawImage` 返回，不含 GPU 异步完成；18 帧样本量小，未在真实播放（60 帧/秒持续）下测帧率，也未做长时间稳定性与内存增长测试。
11. **未覆盖帧型**：18 帧样本只有 playing 8 帧 + paused 10 帧，都是当前回放前 7413 帧内的镜头；没有测战雾、水面、不同地形层或更晚时间点。水面/雾段在候选里不执行，后续接入需要重新验证。

## 5. 建议

- **不把候选设为默认**。本轮价值是把 COL-01/TER-01 的结构从「缺失」变成「有开关的候选」：统一合成程序、属性缓冲、场景色混合、五步后处理在同一段按引擎次序执行，且关闭路径与原版字节相同。但最大的输入语义（场景 alpha）与阴影、雾、晕影、预修正、预设选择都还没有依据，按「先逻辑一致、再精确对比」的口径，这些未证项必须先补齐，才能谈默认与评分。
- 建议下一轮优先取证三项，按影响排序：① 其一是场景色缓冲的 alpha 语义（t2 表面的一帧实测）；② 其二是阴影的元数据纹理（t4）产出与奇偶抖动（需从引擎侧确认元数据布局）；③ 其三是选项状态到常量（雾距离、雾色、晕影、预设选择、伽马）的来源。三项补齐后，候选可以逐段打开并对照。
- 代码层可先合入的只有「不改变默认行为」的部分（开关默认关）；是否需要把 `?compose=1` 的候选文件并入 `public` 由 r42-merge 定。合入时建议保持 `?compose=1` 缺省关闭，直到上述未证项关闭。
- 台账更新建议：COL-01 与 TER-01 从 CONFLICT 改为「候选实现（opt-in），默认仍 CONFLICT」并附本报告 §1/§4；其余条目状态不变（COL-05/06 的候选也只覆盖一部分支）。
