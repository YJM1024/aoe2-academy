# R47-world-next：世界画面差距下一段——视野外已探索区的压暗（阴影/雾）规则

日期：2026-12-28（Asia/Shanghai）。工作目录：`playback/game-ui/work/r47/world-next/`。
性质：只读 `public/`（`app.js` c377afee，419,757 B）、只读参考图与历史证据；未改 `public/`、未改 `.git`、未写 `PROJECT-STATUS`/metrics 账本；未启动原版游戏或 Capture Age。
本轮未产出候选文件（`cand/` 仅含 `README.md` 说明），原因见 §4。

## 1. 结论

1. 默认（c377afee）18 帧世界区差距的主来源已定位：**参考画面把「已探索但当前不可见」的区域按约 0.70 的亮度压暗，默认网页没有这一层**。在 18 帧锚点中，前 8 帧（hd-01…08，playing 态）世界区约 29–30% 的面积属于该区域，参考与候选的亮度比均值为 0.698（范围 0.685–0.719）；后 9 帧（hd-09…17，paused 态）该比值为 0.986，即参考没有压暗。
2. 引擎依据：`CombineTerrainSpriteSMP_ps`（`work/p1-spec/p1-color/evidence/asm/CombineTerrainSpriteSMP_ps.asm`）在噪声雾分支的 `else`（第 545–550 行，程序行 545–549）里有完整的「压暗」公式：`color = color · attr.x · ( w + (1−w)·attr.y )`，`w = cb0[4].z = g_FogWeakness`。参考机 `AO_Fog=0`、`AO_FogBorder=0`（`work/r42/compose-evidence/results/evidence.json` C5 快照），所以参考机走的正是这个 `else` 分支，不是噪声雾分支。这是此前各轮（R42 compose 注明 “distance fog / visibility fog: option values unread; gated off”，R46 AA 只做边缘抗锯齿）都未接入的一段，且与 `?aa` 互不覆盖。
3. 未落候选的依据缺口（两条，都需取证，不做拟合）：
   - **常数 `g_FogWeakness` 的来源与数值未证**。规范只给了它在常量缓冲的偏移（+72，槽 cb0[4].z），并注明「未在选项读取函数出现，来自别的字段，对应关系待运行期核对」（`work/p1-spec/p1-color/SPEC-FINAL.md:272`、`p1-fog/SPEC.md:208`）。`colorcorrection.json` 的 `fog_seen_land_mult=0.5` 曾被列为待核对对应，但观测到 explored 区比值 ≈0.70，**不能把 0.5 当作 `w`**，也不能反推 0.70 写进实现。
   - **可见度网格在 paused 帧与参考不一致**：按 `w1-visibility/visibility_grids.json`（policy=p1）把网格投影到 18 张参考帧（`shots/vis_overlay_hd*.png`、`scripts/vis_overlay.py`），f1–8 的「已探索未可见」类别像素中 71–77% 在参考里处于 ratio<0.75 的暗区，f9–17 只有 8–25%、且类别均值比为 0.986。即：参考在 playing 态压暗 explored 区，在 paused 态不压暗；而网格在两种态下都标出大量 class1。要么 paused 帧参考用了「全可见」或别的可见度策略，要么该网格与参考状态不匹配——未查清前把 `else` 分支接入 18 帧会让 f9–17 变差（见 §3 离线估算）。
4. 离线估算（不作实现，只用来定方向与上界）：把候选图按 `w=0.5`、`attr` 取「class2→(1,1)、class1→(1,0)、class0→(0,0)」逐像素相乘（只乘地形、未遮精灵，为**乐观上界**），官方 `measure_ssim.py` 读数：world 均值 0.544073（基线 0.608427），full 0.459342（基线 0.563877）；逐帧看 f1–8 **8/8 全部变好**（如 hd-01 0.5673→0.5894，hd-05 0.6456→0.6761），f9–17 全部变差（如 hd-09 0.6293→0.4505，因为把参考里不暗的区域压暗了），hd-18 变差（0.4566→0.4110）。所以**方向正确，但在 paused 帧机制未澄清前不能直接开 18 帧**。
5. 分层上界（`results/class_gap.json`）：若只把 class1（已探索未可见）修到完美、其余不动，world 均值上限 0.741299（f1–8 为 0.7087–0.7899）；这是 18 帧世界里最大的一块可拿分项，高于 R46 AA 候选的 ±0.002 量级。
6. 与 R46/world-gap 的关系：R46 的 `?aa=1` 只在 `?compose=1` 下做边缘抗锯齿（comp world 0.639612 → aa 0.637760，全图略降）；本轮定位的「视野压暗」是另一条通道（可见度驱动的乘法），与 AA 正交、不被 `?aa` 覆盖；但它只在 `?compose=1` 的合成管线里已有插槽结构（R42 FS_COMPOSE 注释的 “distance fog / visibility fog: gated off”），默认管线（无 compose）里没有。

## 2. 用的诊断与既有材料（未重复已完成）

- R45-AB 18 帧读数（world 0.608427 / full 0.563877）、`r45/ab/shots/cand/cand-hd-01..18.png` 为默认基线图；参考图 `playback/reference/game/01…18*.png`。
- R46 AA 读数（comp/aa 两个 shot set）与 `r46/world-gap/results/score_comp_vs_aa.json`。
- w1-visibility 的 18 帧可见度网格（`visibility_grids.json`，union/p1 两套，每格 2 位，120×120）。
- 规范：`work/p1-spec/p1-fog/SPEC.md` §3.1–3.4、§5 常量表；`work/p1-spec/p1-color/SPEC-FINAL.md` COL-07/COL-08；`work/p1-spec/p1-color/evidence/asm/CombineTerrainSpriteSMP_ps.asm`、`TerrainAttributes_ps.asm`；`work/r42/compose-evidence/results/evidence.json` 的参考机选项快照。

## 3. 本轮新做的测量（全部可复跑，脚本在 `scripts/`，结果在 `results/`）

| 脚本 | 做什么 | 关键读数 |
|---|---|---|
| `diagnose.py`、`diag2.py` | 默认 18 帧世界区（340,100,1530,940）亮度/颜色/梯度/8×8 分块 SSIM | 参考比候选更饱和（sat 0.653 vs 0.564）、更暖（B 通道 70.8 vs 85.6）、更暗（luma 均值 133.3 vs 143.8）；包含无边缘对齐的差异 |
| `vis_overlay.py` | 把 p1 可见度网格投影到参考帧 + 候选帧（`shots/vis_overlay_hd*.png`） | f1–8 class1 占 ROI 29–30%，参考/候选亮度比 0.698（0.685–0.719）；class2 比 1.018–1.041；f9–17 class1 比 0.986 |
| `dark_regions.py` | 每帧 ratio<0.75 的暗区按可见度类别分 | f1–8：class1 像素 68–77% 落在暗区、class2 只 2–6%；f9–17：class1 8–25% 在暗区；f18：class0（未探索）82% 暗、class1 30% 暗 |
| `class_gap.py` | 按可见度类别分层算官方 SSIM，给「class1 完美」上界 | world 均值 0.608275（与本轮官方 0.608427 差在投影取整），上界 0.741299 |
| `sim_fogweak.py` | 离线把候选乘 else 分支权重（w=0.5 / 1.0，p1 / union 两套网格） | w=0.5 p1：world 0.544073、full 0.459342；逐帧 f1–8 全改善、f9–18 变差；union 0.563841；w=1.0 p1 0.554861 |
| `radial.py` | 参考/候选亮度比随视心半径的剖面 | f1–8 的外圈（半径 0.5 后）比值从 0.98 降到 0.67–0.89，中心 1.02–1.11（中心比参考亮一点）；f18 整体 0.5–0.8、远角 0.06 |
| `class_union.py` | union 与 p1 两套网格在 f11–17 的分层比 | 两套在 f11–17 都给不出 0.70 的压暗比（union class1 0.92–0.945，p1 0.98–1.03）；说明 paused 帧问题不是网格 policy 选错 |

## 4. 引擎规则的逐行依据（`CombineTerrainSpriteSMP_ps.asm` 程序行）

- 20 行：采属性纹理 t1 → `r2`（x,y = 可见度两通道；z = 光照贴图第一通道；w = 第二通道）。当前 `colorcompose.js` 的 attr 只携带了 z（`FS_ATTR` 只输出 `texture(uLight,vUV).r`），**没有可见度通道**。
- 47–53 行：按精灵覆盖（scene alpha）决定是否绕过可见度：
  - alpha == 0（纯地形）：`r2.x = attr.x`（原 R），`r2.y = 0`，`r2.w = attr.y`（原 G）；
  - alpha == 1（不透明精灵）：`r2.x = 1`、`r2.w = 1`、`r2.y = 1`；
  - 0 < alpha < 1：`r2.x = attr.x`、`r2.w = attr.y`。
- 54–56 行：地形光照 `color *= light`（`cb0[18].xyz·r2.z + cb0[19].xyz + cb0[20].xyz`）。
- 57–64 行：阴影乘子 `r4.x`（`sat(meta.x)` 与 `g_ShadowStrength`）另算，属 COL-05 路径。
- 65–71 行：距离雾（参考机 `AO_DistanceFog=0` 不生效）。
- 72–74 行：`if (g_OptionFogBorder | g_OptionFog) { … 噪声雾 75–544 … } else { … }`。
- **545–550 行（else，参考机 `AO_Fog=0`、`AO_FogBorder=0` 时执行）**：
  ```
  546: r1 = r0 * cb0[4].z            ; w = g_FogWeakness (+72)
  547: r0 = r0 - w*r0                ; r0*(1−w)
  548: r0 = r2.w * r0 + r1           ; r0*(w + (1−w)·attr.y)
  549: r3 = r2.x * r0                ; × attr.x
  ```
  结果写进 `r3`（作为后面晕影/颜色校正的输入；566 行 `ne` 判断 `g_OptionColorCorrection`，577–580 行 gamma）。
- 属性两通道的曲线（`TerrainAttributes_ps.asm` 10–13 行，`AO_FogBorder=0`）：`x = sat((R−0.5)·2 + 0.5)`、`y = sat((G−0.5)·5 + 0.5)`。
- FOG-01：可见度纹理每格字节 1/字节 2 = `0`→(0,0)、`0x40`→(0x70,0x70)、`0xF`→(0xFF,0xFF)、`0x80`→(0x00,0xFF)。
- 因此对纯地形：`factor = attr.x · (w + (1−w)·attr.y)`；「可见」两通道取 1 → 1；「已探索未可见」一个通道取 0/1，得 `factor = w`（或 0，取决于贴图 R/G 与字节 1/2 的对应，这一条**尚未定**）；「未探索」得 0（黑）。参考 f1–8 的 observed 0.70 ≈ `w`，但 `w` 的值与出处未证。

## 5. 现在缺什么、下一步取证怎么做

缺两项（按优先级）：

1. **`g_FogWeakness` 写到哪来、取值多少**。做法：在 `work/p1-spec/p1-tools/cache/win-exe/AoE2DE_s.exe` 里找合成常量缓冲段的写入点：已知 `p1-engine/SPEC.md:62` 列了「合成段每帧按名写入 … g_FogWeakness …」，所以找该段里对 `cb0[4].z`（对象 +0x14c）的 `str`；也可在运行的 Windows 原版上用 RenderDoc 抓 `CombineTerrainSpriteSMP_ps` 的 cb0，读取 cb0[4].z 与各选项下的取值（`fog_seen_land_mult=0.5` 是否就是它、是否随选项变化）。另需确认纹理 R/G 对应字节 1/2 哪一边——可用 f1 的「已探索未可见」区实测：若该区为 0（黑）则 R 对应字节 1，非 0 则对应字节 2。
2. **paused 帧参考为何不压暗**。做法：确认参考图 hd-09…17 抓取时游戏是否处于暂停（暂停菜单/暂停标志），以及原版暂停时是否把「当前可见」集合设为全图可见（查暂停调用是否改 `0x1033888d4` 全局开关或 `[map+0x5b81]` 强制旁路）。如果原版暂停确实改成「全可见」，那这 9 帧的参考暗淡本来就来自另一个可见度状态，网页要照原版（暂停→全可见）做；如果参考图是「全可见」快照，就需要用同状态重新对照。**在这条查清前不接入。**

次优先（同一 else 分支一带，后续轮）：
- `attr.x` 与 `attr.y` 的通道归属（R=哪一字节）与纹理双线性在格边界的影响；
- 阴影乘子（57–64 行，COL-05）与 `meta.x` 来源：当前页面无 meta 层；
- 距离雾（`g_DistanceFogVisibleIntensity=0.25`、`g_DistanceFogColor=0.25`）参考机 `AO_DistanceFog=0`，不生效。

## 6. 本轮产出清单

- `REPORT.md`（本文件）、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`
- `scripts/`：`diagnose.py`、`diag2.py`、`vis_corr.py`、`vis_luma.py`、`vis_overlay.py`、`dark_regions.py`、`class_gap.py`、`sim_fogweak.py`、`radial.py`、`class_union.py`
- `results/`：`diagnosis.json`、`diag2.json`、`vis_corr.json`、`vis_overlay_stats.json`、`class_gap.json`、`sim_fogweak_w0.5.json`、`sim_fogweak_w1.0.json`
- `shots/`：`vis_overlay_hd01..18_p1.png`（可见度网格投影叠图）、`pair_hd09/18_ref_vs_cand.png`、`zoom_hd01_ref/cand.png`
- `cand/README.md`：本轮无候选（缺 §5 两项依据）

## 7. 复跑

系统 `/usr/bin/python3` 无 numpy/PIL；用 `aoe/.venv-mac/bin/python` 跑 `scripts/*.py`（只读参考图、只读 `r45/ab/shots/cand`、只写本目录 `results/` 与 `shots/`）。未启动浏览器，故未占用 `r47/.chrome-lock`，未产生 Chrome profile。
