# R30 精灵、锚点与火焰层（SPR）报告

> 2026-12-26 21:55（CST）· 轨道 `r30-sprites`（父 `lead`，树 `tree-6ea798a7a5b603dd`）· 第二波第一轮。
> 改动只落在 `playback/game-ui/work/r30/wave1/r30-sprites/snap/app.js`；`playback/game-ui/public/` 未改；未启动 Chrome/GPU；未删除任何工作区文件，未提交 git。

## 1. 结论

本轮的改动都落在已有渲染路径上：没有新增贴图、没有新增近似公式、没有改默认颜色。共 6 处，按规范编号可分为四组：

1. **动画帧寻址（SP-02）**：4 个以 12 列等距采样导出的样本，旧代码把状态帧号直接除以 12 取列，导致画面取到错误的帧（例如请求第 13 帧会显示第 1 帧）。现按导出时记录的原始帧号表定位列，与独立网页版的取列逻辑一致。
2. **火焰动画（SP-12）**：燃烧叠加层原来每个小火焰都按父条目的 20 帧循环，而其中 FLM1C 共 40 帧，后 20 帧永远显示不到。现每个小火焰按自身帧数循环；相位参数不再被强制截到 0–19。
3. **近似层默认关闭（SP-17/18/19/31）**：玩家色近似着色层、阴影近似层，以及轻量页上的同类近似层，都由默认开启改为默认只画主体贴图；保留 `?layers=` 与 `?lite-layers=1` 作为对照实验开关。依据是规范 §1.6：这些近似式对应的原版常量与状态尚未确认，不得进入正式版本。
4. **未做的部分**：受损层（SP-13）按规范为未导出、不绘制；本轮未动 `?flm=1` 默认关闭的状态，未改 `flmPhase` 默认值，也未改任何火焰时长（U-D/U-10 未解）。

### 与规范字的偏离（1 处，请 lead 知悉）

SPEC-FINAL 的 SP-12 写「叶子 20 帧×0.05 秒循环」。但同项目引擎记录 `playback/engine-spec/flm/README.md:16` 与清单 `data/assetpack/flm/manifest.json` 均给出：9 个火焰图集中 8 个为 20 帧，`FLM1C_NN` 为 40 帧（SMP 头 `numFrames=40`）。若严格按 20 帧，FLM1C 有一半帧不可达，与引擎数据矛盾。本轮按「每个小火焰用自己的帧数」实现，对 8/9 的图集与 SP-12 完全一致，只有 FLM1C 多循环 20 帧。若 lead 要求严格照规范字面执行，回退这一段（6 行）即可恢复 20 帧。

## 2. 改动清单（`snap/app.js`，相对 `public/app.js` 6 个改动块，+29/−6 行）

| 位置 | 改动 | 规范 |
|---|---|---|
| `selectCell`（约 556–573 行） | `sample.columnFrames` 存在且长度 ≠ `frameNum` 且等于列数时：`want = fr mod frameNum`，取原始帧号 ≤ want 的最后一列（无则第 0 列），行仍为 `facet mod rows`。其余布局走原逻辑不变。 | SP-02 |
| `drawFlmOverlay` 叶子循环（约 384–391 行） | 叶子帧 = `floor(ms / entry.duration + phase) mod (该叶子自身帧数)`，取代 `at.frames[min(fi, len-1)]`（fi 用父条目 20 帧算）。 | SP-12 |
| `ST.flmPhase` 初始化（约 2977 行） | 去掉 `% 20` 的强制归一，保留整数相位原值（叶子循环内自行归一为非负）。 | SP-12 |
| `ST` 字面量 `layers:`（约 416 行） | `player:true, shadow:true` → 均为 `false`（`damage:false` 不变）。 | SP-17/18/19/31 |
| `ST.liteLayers` 初始化（约 3035 行） | 默认 `true` → 默认 `false`；仅 `?lite-layers=1|true|on|yes` 为开（原来是「除 0/false/off/no 以外都开」）。 | SP-17/19 |
| `?layers=` 开关注释（约 3038 行） | 注释文字改为「默认 main-only、实验开关」，逻辑不变。 | 同上 |

每条都带 `/* R30-SP <编号> … */` 注释。`snap/app.js.orig` 是开工较早时留在快照目录的旧副本（与当前 `public/app.js` 相比缺少上一批 R28 的约 161 行改动），**不是**本轮验收基线，只作本轮修改前的局部对照；本轮验收基线以 `public/app.js` 为准（sha256 `e7daf94b…`），见 §4.4。

## 3. 依据

- **SP-02**：`playback/game-ui/data/sprites.json` 中 4 个样本为 `dirs_x_frames`、`frameNum=60`、`cols=12`、`rows=16`，`columnFrames=[0,5,11,16,21,27,32,38,43,48,54,59]`。来源 `playback/assets/scripts/build_graphics.py` 的 `even_indices(fn, 12)`（`fn > 30` 时触发），网格信息写入 `grid.columnFrames` 并随 `prepare-data.mjs` 拷入页面数据。这 4 个是：`unit_archer_4_idle`、`unit_villager_male_builder_118_idle`、`unit_villager_female_builder_212_idle`、`unit_villager_female_base_293_idle`。
- 其余布局（`facets_as_cols`、`frames_as_cols`、未采样的 `dirs_x_frames`）行为逐字未变。
- **SP-12**：`data/assetpack/flm/manifest.json` 的 `sprites` 中 9 项：`flm1a/b, flm2a/b, flm3a/b, flm4a/b` 各 20 帧，`flm1c` 40 帧；`damage-sprites.json` 有 12 个条目、173 个叶子，其中 13 个叶子引用 `FLM1C_NN_x1`。`playback/engine-spec/flm/README.md:16` 记「FLM1C_NN 是 40 帧」。
- 原来的 `fi` 用 `entry.frameNum=20` 算，`at.frames` 长度 40 时永远只取前 20 帧；且 `?flmphase` 被 mod 20，无法探到 20–39 帧。
- **默认关闭**：`work/p1-spec/p1-sprites/SPEC-FINAL.md` §1.6 与 SP-17/18/19/31；同批 `r30-defaults` 已在各自快照中做同一默认关闭（两边独立快照，不冲突）。

## 4. 校验记录

### 4.1 语法与静态门槛
- `node --check snap/app.js` 通过；`node --check audio-engine.js`、`ui-fonts.js` 通过（未改，gate 顺带检查）。
- `node gate/scripts/check_patch.mjs --snap ../wave1/r30-sprites/snap --out patch-r30-sprites`：`ok=true`，changed=1（app.js）、added=0、hunks=6、+29/−6；无 `debugger`，无新增外部网络字面量；快照与基线哈希一致；结果写 `work/r30/gate/results/patch-r30-sprites.json`（2026-12-26T13:51:30Z）。
- 未运行浏览器/GPU 脚本（按任务要求）。

### 4.2 取帧逻辑自测（离线 node，提取快照中的 `selectCell` 原函数求值）
- 脚本 `tools/selcheck.cjs <snap 目录>`（已保存在本轨道目录）：对 22 个样本的全部 `frameNum` × 3 个 facet 逐一比对行/列。
- 结果：快照 **1245 项全过**（其中 4 个采样样本 720 项）；对 `public/` 基线跑同一检查 **648 项失败**，全部集中在上述 4 个采样样本，证明旧代码确实取错列。
- 抽样：`unit_archer_4_idle` frame 13 → 列 2（原始帧 11），旧代码列 1（原始帧 5）。

### 4.3 火焰帧可达性自测（离线 node，按新公式重演）
- 脚本 `tools/flmcheck.mjs`（已保存在本轨道目录）：对 `damage-sprites.json` 全部 12 个条目 / 173 个叶子（其中 13 个叶子引用 FLM1C）、时间 0–2000 ms（步长 50 ms）× 相位 0–3：每个叶子可达的帧数恰等于其自身帧数（20 或 40），无越界；`FLM1C` 叶子取到 0–39。输出 `{entries:12, leaves:173, flm1cLeaves:13, bad:0}`。
- `manifest.json` 中 `flm1c` 为 40 帧、其余 8 项 20 帧，与 `engine-spec/flm/README.md` 的 SMP 头记录一致。

### 4.4 与基线的关系
- `diff public/app.js snap/app.js` 只有上述 6 个块，未触碰其他函数；`snap/app.js.orig` 是开工时留在快照目录的副本（不是 `public`），不作为验收基线。
- 基线（`public/app.js`）sha256：`e7daf94b96599ceb69a05818d6578c7b2db6109090075c06da39d80da24236f0`；改后 `snap/app.js` sha256：`98d597e8eab15394b07911953275397345b65bebd8b4141f362f1df68e20e441`。

## 5. 未做与开放项

1. **采样样本的未导出帧**：4 个采样样本的图集只含 60 帧中的 12 帧（0,5,11,16,21,27,32,38,43,48,54,59）。本轮只保证「有对应帧时取到正确的列，没有时退到不晚于目标的最近导出列（更多是用第 0 帧之前无更早列场景）」，未重建图集。要逐帧严格一致需用 `build_graphics.py --full-frames` 重建这些图集（不属于 snap 页面改动的范围，留给 lead 决定是否进数据侧）。
2. **SP-12 时长异常未解（U-D/U-10）**：`FLM1A`(1733) 与 `FLM4A`(1740) 的 `duration=1.0` 是否被引擎按 0.05 s 处理，规范未定。本轮沿用父条目 `entry.duration`（0.05 s；仅若非正才回退 0.05），未改。
3. **SP-13 受损层**：规范为「未导出、不绘制」。未实现，`damage:false` 未动。
4. **玩家色与阴影原版常量（U-A..U-D）**：仍未解。本轮按规范把它们从默认路径移出，仅保留显式实验开关；不宣称任何近似着色正确。
5. **浏览器实测**：按任务约束未启动 Chrome/GPU，因此没有页面实拍对照；以上为静态与离线自测结论。

## 6. 关键开放项对照

| 编号 | 状态 | 说明 |
|---|---|---|
| SP-02 | 已改，离线过 | 4 个采样样本帧寻址修正；未导出帧见 §5.1 |
| SP-12 | 已改一处理论缺陷，离线过 | 叶子按自身帧数循环；默认仍关闭；时长未改 |
| SP-13 | 未做（规范 = 不绘制） | 依赖受损层图集导出 |
| SP-17/18/19/31 | 已改，默认关 | `?layers=`、`?lite-layers=1` 保留作实验 |
| U-A..U-D、U-10 | 未解 | 需引擎侧继续取证 |
