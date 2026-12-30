# R51 hpgeo-data：血条几何数据侧离线可得性核查

状态：只读核查完成；未改 `public/`、`server.mjs`、`app.js`、`PROJECT-STATUS.md`，未删文件、未装依赖、未起浏览器。

## 结论

R50 血条几何的三项数据缺口，在两套来源里要分开看：

1. **整数 hp / maxHp：已有原始数据，可离线修。** 当前 `Row` 里 `hp` 本身是未取整的浮点（`hpDisplay`，f32），`maxHp` 是整数。是服务端 `server.mjs:118` 的 `row.hp = Math.round(x.hpDisplay * 10) / 10` 人为引入了 0.1 取整，再被渲染端 `Math.trunc` 二次放大为整数差异。去掉该取整或另给未取整字段即可，不依赖运行期内存。
2. **界面缩放 s14：离线数据无字段，当前参考图也不构成缺口。** 玩家设置/界面缩放不随录像、也不在 `scene.bin`、`derive` 的 `map.settings`（24 个键，无 UI scale）、`data/*.json`（19 个文件，无 uiScale 键）中。但对 r45 参考截图（hd-02/04/07/08）量得全部血条外框为 32×7 px，代回公式 `w=trunc(s0*32)*s14`、`h=(trunc(s0*4)+3)*s14` 得 s14=1，与当前 `HP_R30.UI.mag=1` 一致。也就是说：本批已确认缩放的参考界面不暴露该缺口；若将来对照其他 UI 缩放设置，才需要从原版设置读取。
3. **血条上下位置（实体叠加记录 / 投影锚点）：离线数据不可得，只能来自原版运行期。** `HealthBarDraw` 的 y 来自 `0x1030d23a4–0x1030d23e8` 期间写入的每帧投影结果，投影函数 `0x102fb16a4` 读的三个输入是运行期实体记录 `[e+0x100..0x108]`（或经典分支 `[e+0x54/0x58/0x5c]`）与视口对象上的缩放整数 `[x+0xb58/0xb5c]`（由 `0x102f9f880` 附近按相机/渲染状态写入）。这些偏移在状态树模型（gocade 的 Entity/CombatEntity/BuildingEntity schema 与 fieldmap）里不存在、也不被逐帧状态差分记录；`scene.bin` 的 `sprites` 表 21001 条中 20883 条非空、仅 23 条带非零 box、血条精灵（1096/1102/1109/1119）box 全 0、drawList 空，给不出实体矩形。因此 R50 要求的投影锚点无法离线推导。
4. **可先做的替代（有依据、非拟合）：** 世界坐标到屏幕的现有近似只能作为过渡；要消 75–183 px 的 y 偏差，需要原版运行期在 `0x1030cb220` 调用投影后（`0x1030d23a4` 写入前后）断点转储 16 字节 anchor + 三字段 `[e+0x100..0x108]`，或至少记录实体的两套矩形字段与视口缩放字段；仅靠静态反汇编不能恢复每帧取值。

## 依据与实测

### 1. 当前数据管线与字段

- `/api/frame` 行（`server.mjs` 由 `SceneReader.rowsAtInternal(frame)` 生成；源 `playback/scene/samples/short-extra-fast/scene.bin` 的 GOSCENE2 实体块，解码在 `server/scene-reader.mjs`）。
- `compactRow`（`server.mjs:114-129`）：数值服务端取整 —— `x`、`y`、`z`(z 字段名以实际为准) 保留 2 位，`row.hp = Math.round(x.hpDisplay * 10) / 10`，`mh` 原样（整数）。`hpDisplay` 是原始 f32 有效血量（死单位 hp 为 null/0）。`--` 其余字段：`id, o, t, m, hp, mh, hpDisplay` 中服务端只保留 `hp`（已舍入）与 `mh`。
- 仅此一处数据变换就影响整数截断：抽样 8 帧（0/500/1425/2338/4515/6306/7413/9486），有血量行 30366 条，其中原始 hp 非整数 563 条；0.1 舍入后 `trunc` 结果改变 16 条（例：帧 500 id 3770 原始 975.99658 → 舍入 976.0，`trunc` 由 975 变 976；帧 7413 id 4586 原始 41.9999275 → 42.0，同样 41→42）。`maxHp` 23693 条全部为整数，6676 条缺省（非战斗/无血量实体）。

### 2. 离线是否有「投影锚点 / 实体矩形 / UI 缩放」

| 需求 | 离线可得？ | 证据 |
|---|---|---|
| 整数 hp（原始 f32） | 可得 | `Row.hpDisplay` 为 f32，仅被 `server.mjs:118` 舍入 |
| 整数 maxHp | 可得（已是整数） | 23693/23693 整数，无取整损失 |
| 实体矩形 `[e+0x100..0x108]` / `[e+0x54..0x5c]` | 不可得 | 该名字段在 gocade 状态模型 schema、fieldmap 中不存在；`0x100..0x108` 在状态对象中对应其它字段（如 linkedOwnerId 等），与反汇编里的运行期记录不是同一个对象 |
| 屏幕投影锚点（每帧写入） | 不可得 | 见下节反汇编；写入目标是每帧重建的栈/临时记录，不是状态树 |
| UI 缩放 s14 | 不可得（且当前参考不需） | `map.settings` 24 键无 UI 字段；`data/*.json` 19 个无 uiScale/UI mag；`reference.json`/日志里只有 `renderscale=100`，reference README 已说明它是渲染分辨率不是界面缩放 |
| sprites 表里的矩形 | 不可用 | 21001 条，20883 非空，非零 box 23 条；血条精灵 1096/1102/1109/1119 box 全 0、drawList 空 |
| ActiveSprite 帧内 offset | 不可用 | 抽样 13432 条 sprite 记录 offsetX/offsetY 全为 0 |
| master 数据 `outlineRadiusX/Y/Z`（`[M+0x54..0x5c]`） | 有，但不是同一字段 | 是 MasterEntity 状态字段；R50 的 `[e+0x54..0x5c]` 是运行期实体记录。两者概念相关但无证据表明可直接代入，不得作为替代依据 |

### 3. 反汇编复核（work/r50/hpbar-geometry/evidence 的延伸）

- `0x1030cb178` 附近：`s0,s1,s2` 取自 `[x8+0x108]`、`[x8+0x100]`、`[x8+0x104]`（经典分支 `[x8+0x5c]`、`[+0x54]`、`[+0x58]`）；`s9 = min(s1,s2)>=0.5 ? s2 : 0.5`，`s10` 同理，`s8 = min(s0, 2*s10)`。确认是两个运行期矩形字段集。
- `0x1030cb220` 起连续 3 次调用投影 `0x102fb16a4`，入参分别是 `(s10, -s9, s8)`、`(s10, -s9, 1.0)`、`(0.5, 0.5, 0)`；投影函数内读 `[x0+0x5000+0xb5c]` 与 `[..+0xb58]`（int scale）并写 int16 结果。
- `0x102f9f880` 附近：写 `[x+0xb50]=w9`、`[0xb54]=w8`、`[0xb5c]=w8`、`[0xb58]=w11`、`[0xb60]=w11`，其中 `w10 = int(f32 [x8+0xaac])`，`w11=3*w10`，`w9=w11<<5`、`w8=w11<<4`；即这三个是与相机/渲染状态相关的每帧缩放整数。
- `0x1030ca7b0`（PerEntityOverlay）由 `0x1030aeb8c` 与 `0x1030ff880` 调用，内部在 `0x1030d2184` 计算 `s9 = s1 - int(s1)`、`s10 = s8 - int(s8)` 等；body 见 `work/r50/hpbar-geometry/evidence/disasm_...0x1030d0a00.txt` 与我方副本。这些都是栈上临时量，不写回状态树。

### 4. 参考图血条尺寸实测（确认 s14 在参考里为 1）

脚本 `scripts/measure_ref_bar_size.py`（PIL，只读 `work/r45/ab/results/pairs18.manifest.json` 指向的参考帧），在 1920×1080 参考截图上找宽度恰为 32 的纯黑横向连续段并拼成血条：

| 参考帧 | 血条数（32px 宽） | 每条黑色行段高（top..bottom 内纯黑行） | 总高 top→bottom |
|---|---|---|---|
| hd-02 | 1 | 4 | 7 |
| hd-04 | 2 | 4,4 | 7,7 |
| hd-07 | 8 | 各 4 | 各 7 |
| hd-08 | 5（其中 1 条 31 行高的是选中面板，非血条） | 8×4 中 4 条为血条 | 4 条 7 |

内部行因填充色不是纯黑只剩边框行（4 行 = 上 2 + 下 2 边 + 1 行计数差异），总高 7 = `trunc(s0*4)+3` 在 s0=1 时的值，即 `s14=1`；宽 32 同样对应 s14=1。与当前 `HP_R30.UI.mag=1` 相符；本批参考截图不能检验非 1 的界面缩放。

### 5. 附带发现

- `server.mjs` 当前 sha 与 R51 `ROUND-PLAN.md` 记录的开工值不一致（size 20465，记录 a3062f4e），且本目录不是 git 仓库，无法 diff 复核谁改的；本线未动该文件。`compactRow` 的 hp 舍入行仍在（`server.mjs:118`）。
- `hpBarSpec` 的 `s9/s10/s8` 仍硬编码 0.5/0.5/1.0；`HP_R30.UI` 仍 `{sUi:1, s13:false, mag:1}`；`py = 24 * cam.s` 是镜头缩放（与 UI mag 不是同一个量），若将来得到 `[x+0xb58/0xb5c]` 应按该值替换，而不是继续用 `24*cam.s` 推断。

## 建议下一步

1. **数据侧立即可做（约几行）**：`server.mjs:118` 去掉 0.1 舍入，或新增 `hpRaw = x.hpDisplay` 并由 `app.js` 的 `hpBarSpec` 改用 `r.hpRaw`（同时保持 `r.hp` 对其它面板的兼容，避免波及 `app.js` 568/572/580/2984/3203/3484 的显示与计分）。改后重跑 R50 fill_rule_compare 应看到 07-3929、08-3940 的 `cur_round` 分支消失。
2. **y 坐标 / 投影锚点**：离线无解。要取得精确 y，需在原版运行期（Windows）断点 `0x1030cb220` 之后 / `0x1030d23a4` 写入期间，对若干实体转储：投影结果 int16 三元组、`[e+0x100..0x108]` 三个 float、`[x+0xb58]`/`[x+0xb5c]` 整数、以及对应实体 id 与帧号；加上 `[e+0x54..0x5c]` 以便判定走哪一分支。只有拿到这些值，才能把 dev 模式的 75–183 px 偏差归零到像素级。
3. **UI 缩放**：当前参考已确认 s14=1，可先不做；若要覆盖其它 UI 缩放，需从原版设置文件读取（非录像/场景数据），并在参考验收时记录所用缩放值。
4. **透明度**：属管线侧（渲染器）问题，非数据线；本线未动。

## 产物

- `results/offline-fields.json`：字段抽样统计与静态表探测结果（脚本 `scripts/verify_offline_fields.mjs`）。
- `results/ref-bar-size.json`：参考图血条尺寸实测（脚本 `scripts/measure_ref_bar_size.py`）。
- `evidence/`：本线复制的反汇编摘录（与 r50 evidence 同源，供离线检索）。
- `logs/`：两个脚本的 stderr（均空）。
