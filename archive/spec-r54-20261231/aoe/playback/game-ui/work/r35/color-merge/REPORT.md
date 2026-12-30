# R35 color-merge — colorlight.js（WebGL2 + mesh 光照 + spriteCoeff）

## 结论

`snap/colorlight.js` 在 R34 color2opt 的 WebGL2 颜色执行器上实现了 R34 color2 的两项候选改进：① 地形光照贴图按地形三角网格与顶点高度投影采样（COL-02/COL-24）；② 场景对象光照系数 COL-03（`1 − 0.05·sat(l + 0.25)²`）。两项改动都在 GPU 上完成，30 秒回放实测与基线持平（候选 58.45 fps，基线 58.66 fps；见“性能”）。默认路径下与基线截图的残余差异为 1/255 量级的整体微差（平均 0.56–0.85、最大 26–50），与 R34 color2opt 已记录的 GPU/2D 合成取整差异同性质，属已知风险。`?colorlight=0` 与 `_force2D` 回退保留。只改 `colorlight.js` 一个文件，`app.js` / `index.html` 与基线一致，未动 `public/`。

## 交付物（本目录）

- `snap/colorlight.js` — 候选快照（唯一改动的文件），sha256 `705f9badc3ec00da351bd395339edef6a7b3aa53e2d618634d97f07fb9e02c6a`。
- `out/colorlight.js` — 同内容拷贝；`out/colorlight.diff`（262 行）、`out/snap-vs-base.diff`（含文件头）、`out/app.diff`（空，确认 app.js 未改）。
- `out/SHA256SUMS.txt` — 基线、候选、截图哈希。
- `out/evidence/*.json` — 基准报告、截图、像素对照原始数据（23 个文件）。
- `snap/` 其余文件与 `base/` 相同（`diff -rq` 仅报 `colorlight.js`）。基线 `base/colorlight.js` sha256 `f04bf006d133daf8584345d0467765d1beddc1d942528ec7bdb31164ad95daaf`，即线上 R34 color2opt 的 WebGL 版；`app.js` 两边同为 `443891f4225b1569e563aab8b770b375b0deab065d643256aec95ffc49ce7704`（Lead 已把 color2 的调用侧改动落入 `public/app.js`）。

## 实现

1. **地形光照走网格（R35-COL mesh 模式）**
   - `apply(ctx, o)` 当 `o.mesh && o.screenX && o.screenY && o.VW` 时进入 mesh 模式：先用新增的顶点着色器，把 3W×3H 的光照贴图按 `app.js` 给出的地形网格投影顶点（`terrainScreenX/Y`，含 z 抬升）绘制到一张屏幕大小的 RGBA8 离屏缓冲（`st.meshTex / st.meshFbo`），三角划分与地形绘制一致（每格沿 b–d 对角线拆成 `(a,b,d)` 与 `(b,c,d)`，行主序、同画家顺序、不混合）。每个顶点的拾取坐标是格坐标，`uv = cell / (W,H)` 即 `3·X / OW`，由 GPU 双线性采样 3W×3H 光照表——等价于片元在三角内按顶点属性线性插值后再采样。未被任何地形三角覆盖的像素保持原世界像素（旧 `drawImage` 裁剪路径的等价物）。
   - 随后原有的全屏乘法片元着色器改为：`uMeshOn == 1` 时用 `texelFetch(uMesh, ip)` 取该像素光照色并做与 R33 相同的 multiply 合成（`m.rgb * (s.a*s.rgb + (1-s.a))`）；`uMeshOn == 0` 时保持 R34 的平面仿射公式。常量区/常量个数与 R33 相同，不改任何光照常量。
   - 未引入任何新数值参数；所有数值来自既有 `build()` 与 `app.js` 既有投影函数。
2. **场景对象光照系数（COL-03）**：从 `work/r34/color2/snap/colorlight.js` 原样移植 `spriteCoeff(o, sx, sy)`（基于同一 `apply.cache` 的 `lm.tex` 与调用方传入的 `heights/VW`，4 次固定点解算 z 抬升）。守卫：仅当 GL 路径成功且缓存有效时返回系数（0.95–1），2D 回退路径返回 1；`app.js` 的 `r34SpriteLight` 取其值。
3. **回退与开关**：WebGL2 不可用或上下文丢失时 `st` 为 null/`lost`，走 R33 的 `apply2D` / `applyPost2D`（`apply2D` 仍为原平面仿射，不含 mesh；`applyPost2D` 原样）；此时 `C.glPath=false`，`spriteCoeff` 返回 1。`?colorlight=0` 由 `app.js` 整段关闭，未改。`_force2D` 调试开关仍可强制 2D。
4. **GL 状态卫生**：mesh pass 后恢复帧缓冲绑定；`st.meshFbo` 创建不完整时会降级为 `null`，mesh 模式自动退回平面 GL 公式。

## 自测证据

### 语法
`node --check snap/colorlight.js` 通过。

### 真实页面（无头 Chrome，ANGLE Metal，1920×1080，frame 1200）
`results/probe.json`：`r33LightApplied=true`、`r33Light.texels=129600`（360×360）、`r33Post.path='gl'`、`r34LitSprites=1924`（COL-03 系数生效）、`r33LightError=null`、`r33PostError=null`、`consoleErrors=[]`、首帧建表后 `apply` 均值约 1.45 ms、`applyPost` 0.16 ms。

### 逐调用 GL mesh 对旧 2D mesh 参考（`results/precheck.json`）
在页面内注入 r34/color2 的 2D 版作为参考，对前 4 次 `apply` 逐像素比较：`max=1/255`、`mean=0.00639`、差异采样 53,002 / 8,294,400（0.64%，全部为 1）、`meshCells=983`、`path='gl'`、无错误。说明 GPU mesh 光照与旧 2D 三角采样参考在画布级几乎一致（最大 1/255）。

### 截图对照（1920×1080，差异按 0–255 通道计）
| 对照 | 差异像素占比 | 最大差 | 平均差 |
|---|---|---|---|
| 基线 vs 候选，frame 1200 | 23.85% | 26 | 0.559 |
| 基线 vs 候选，frame 3000（基线重拍后） | 32.31% | 26 | 0.662 |
| 基线 vs 候选，frame 5000 | 35.04% | 50 | 0.848 |
| 候选 vs `?colorlight=0`，frame 1200 | 82.15% | 50 | 5.474 |
| 旧 2D mesh 参考 vs 基线，frame 1200 | 77.80% | 51 | 1.536 |
| 旧 2D mesh 参考 vs 候选，frame 1200 | 63.60% | 47 | 1.056 |
| 基线 vs `?colorlight=0` | 82.5% | 51 | 5.646 |

- 候选与基线的平均差异（0.56）小于旧 2D mesh 参考与基线（1.54），说明 R35 的 GPU mesh 版比 color2 的 2D mesh 候选更接近当前线上实现；颜色通道确实生效（与全关闭差 5.47）。
- `?colorlight=0`：候选与基线**逐像素 0 差异**（1,710,502 px 中有 0 个不同）——关闭开关与旧实现完全一致。
- 强制 2D（`window.R33_LIGHT._force2D = true` 后 `seekFrame(1200)`）：与基线差 4,661 px（0.22%）、最大 1、平均 0.00093；`preEvalResult` 显示 `post:'2d'`、无错误。即 2D 回退等价。
- **无效采集说明**：第一次 `base-f3000` 截图出现地形大面积缺失（同配置基线与自身重拍差 55.38%、最大 220），判定为采集过程异常（页面状态快照 `before.frame` 同为 3000，未见候选相关错误）；已用重拍 `base2-f3000` 与候选比较，报告中只采用重拍结果，该次无效数据保留在 `results/` 但不作依据。

### 性能（30 秒回放，无头 Chrome，1920×1080，1×，采样 0）
同条件洁净轮次（主机负载约 7–10）：

| 配置 | 稳态帧率 | 帧间隔 p50/p90 | 每秒绘制 | 单次绘制 (ms) | apply 均值 (ms) | applyPost 均值 (ms) |
|---|---|---|---|---|---|---|
| 候选（本快照，GL mesh） | 58.45 | 16.7 / 16.7 | 56.67 | 7.212 | 1.40 | 0.11 |
| 基线（R34 color2opt） | 58.66 | 16.7 / 16.7 | 58.36 | 6.933 | 1.32 | 0.11 |
| 关闭颜色（`?colorlight=0`，早期高负载轮） | 58.25 | 16.7 / 16.7 | 56.25 | 8.461 | — | — |

候选与基线帧率、单次耗时在噪声范围内持平，未出现显著退化（目标“接近 55 fps”达成）。早期一轮候选 50.64 fps、基线 55.13 fps 的差异发生在主机负载 25–47 的高负载窗口（其他并发任务），不作为结论；两轮数据均在 `results/`。

## 风险与未决

1. **残余截图级微差**：与基线整屏仍有 24–35% 的像素存在 1–2/255 量级的差异，个别像素最大到 26–50；属于 R34 color2opt 报告已记录的“GPU 后端与 2D 合成在后续绘制/合成中的取整差异”，本次未能在颜色通道本身定位到进一步来源（逐调用对旧 2D mesh 参考仅 ≤1/255）。按规范“有引擎依据才改”的原则未做任何经验调参；是否满足整屏 SSIM ≥0.98 的门槛需由主线在完整验收口径下评估。
2. **测试覆盖**：仅本机无头 Chrome（Apple GPU）验证；只对 frame 1200/3000/5000 单帧做像素对照，30 秒回放的连续性由帧率/绘制计数覆盖，未做逐帧稳定性统计；真机浏览器、长时间显存、极端地图尺寸未测。
3. **2D 回退不含 mesh/COL-03**：回退路径保持 R33 旧行为（平面仿射、系数 1），这是“回退到旧 2D 路径”的设计取舍；若需 2D 路径也支持 mesh 需另搬 color2 的 2D mesh 实现（增加复杂度），本次未做。
4. **高负载下测量噪声大**：并发任务会显著影响帧率，正式验收需在安静主机上复测。

## 回退方式

仅需把 `public/colorlight.js` 换回 `base/colorlight.js`（sha256 `f04bf006…`）。`app.js` 已对 `window.R33_LIGHT.spriteCoeff` 做存在性判断（缺省时返回系数 1），替换后旧版 WebGL 颜色路径照常工作，不需要回滚 `app.js`。`?colorlight=0` 与 `_force2D` 开关不受影响。
