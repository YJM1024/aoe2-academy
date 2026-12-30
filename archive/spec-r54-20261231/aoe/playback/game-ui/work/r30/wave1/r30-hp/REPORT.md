# R30-HP 交付报告（P0 第 8 项 · 世界血条）

快照：`snap/app.js`（基于 `public/app.js`，md5 6d4192f4…76476，未改 public；旧文件保留为 `app.js.before_r30hp`）。补丁：`patches/app.js.patch`。静态校验：`node --check snap/app.js` 通过（未跑浏览器/GPU，按任务要求）。已定位 `/* R30-HP */` 注释与 `HP_R30` 块。

## 变更（规则 → 改动 → 依据）

1. **默认开关与模式（OV-01）**：血条由默认关闭改为默认开启、模式 `default`。依据：设置项 `HealthBarVisibility` 的中文帮助文本（字符串 98861）写明三个选项——默认、经典、总是开启，其中「默认」即原版默认设置；「总是开启」「经典」为用户可选项。选项名与运行期数值 `[设置+0xb2c]` 的对应关系未证（`0x102cb0268` 写入映射是枚举互换，不是选项顺序），因此按**名称**选择模式，不编码未知数值。`?hp=classic|default|always|none`；`?hp=1` 等价 default，`?hp=0` 等价 none；`?hpviewer=<玩家键>` 指定观察者（默认 1；回放本地玩家号未证）。`ST.hpEnabled/hpMode/hpViewer` + `api.getHpState/setHpMode/setHpViewer`。
2. **可见性（OV-01）**：`hpR30Visible(mode, rel, selected, inDamageWindow)`：none 不画；选中即画（非 none 模式）；own/ally：always 恒画，default 仅受伤窗口内；enemy：classic 不画，其余仅受伤窗口内；neutral（owner 0，对应 `rel=0xF` 不可见哨兵）不画。敌我关系 `hpR30Relation` 用 `hud-extra.teams`（teamOf）判 own/ally/enemy。类型 0x0b/0x25 不画（`0x1030cae8c/94`）；hp 或 maxHp < 1 不画（`0x1030cb188`、`0x1030cb2f4`）。
3. **受伤窗口（OV-01/05）**：`ST.hpDamage` Map 按实体记录 `last`（上次血量）与 `expiry`（到期时刻）；血量下降时 `expiry = 世界时间 + 3000`（`0x1030cb148 add w8,w0,#0xbb8`），`now < expiry` 即窗口内（`0x1030cb168 cmp w0,w8; csinc`）。时间用 `ST.timeline.frameTimes[frame]`（世界毫秒）。到达该帧即写入窗口，无额外 100ms 类型特例（那一路仅对 class≥70 特殊实体，涉及 `[x19+0x25c]`，数据侧无对应字段，未做）。
4. **几何（OV-03）**：按原版公式 `t = ((s11-1)*2)*(2.5-s13)+s13`、`w24=int(t*32)`、`w8=int(t*4)`（厚度计算按单精度 `Math.fround` 后截断，对应 `fcvtzs`）；条宽 w24，高 w8+3，边框 2（`s9=s14+s14`），中心 x = 锚点 − w24/2（`xLeft = w20 - (w24 + sign)/2 >> 1`），底 y `w26 = y_anchor − 2*(s8+0.5)*py`，顶 y = w26 − w8 + 1。其中 `py = 24*镜头缩放`（即每世界单位在屏幕纵轴的像素数，由 `worldToScreen` 的 `(y−x)*24*s` 反推，与原版 `w10 = int(p_y)` 一致）。界面缩放三个运行期值（`s_ui`、`0x102ca2680`、`[设置+0x16c]`）不可读，取中性值（t=1、s14=1）后公式恰得 32×7、2 边框、28×3 内芯，与旧实测一致——不再是硬编码常数，而是公式在中性输入下的结果。锚点用 `worldToScreen(r.x, r.y)`（CAM-12 的 z 通道尚未合入本快照：旧 `worldToScreen(x,y)` 两参）。**暂定项**：实体边界字段 `[e+0x100/0x104/0x108]`（模式 3 用 `[e+0x54/0x58/0x5c]`）不在行数据里，故 `s1/s2` 取夹取分支 `s9=s10=0.5`、`s8` 取 `2*s10=1.0`（该值也进公式），placement 为暂定；无 unit-K/建筑查表、无 `X_BIAS`、无 `r.b` 地基过滤（均为旧拟合，已删除）。空 HP 数据不画。另：`HP_R30` 对象里遗留的 `X_BIAS_LEGACY/UNIT_K/.../BUILDING_K` 三个旧拟合常数已不被任何代码引用，仅为审查对照保留，合并前可删。
5. **三段与颜色（OV-02/04）**：外框 → 底槽 → 内芯（比例 `hp/mh`，宽 `(w-2*border)*ratio`，从左侧）。颜色索引 `e+0x638`（填充）/`e+0x63c`（底槽）指向 256 项运行期色表，其生成与索引来源未证；旧 `HP_BAR.COLORS` 为参考图实测，保留给已实测的 0/1/7 号色，其余玩家色回退 HUD 色（`colorInferred:true`，旧实现会跳过，现按 HUD 色画并标注）——列入 open。外框索引 `0x80000000` 为零 alpha 透明；档位未解析，暂用黑框（与参考一致）。
6. **受击闪条（OV-05）**：`r.fl`（或 `ST.hpFlash[id]`、`api.setHpFlash`）取值 0..100，且实体处于选中路径时才画。几何：x 与主条同左端，宽 w24−1，高与主条同高 w8+3，y = 主条顶 + 14（因 w28 = w26−w8 = 顶−1，故 `w28+0xf` = 顶+14；闪条与主条之间隔 7px）；槽与框索引 `0x80000082/0x80000000` 零 alpha，只画填充条：长度 = `(宽-2*border)*min(1, fl/100)` 从左起。填充索引 `[0x104d38000+0x160]` 是运行期字节，未解析 → 暂用白色并列入 open。
7. **诊断**：`ST.hpDiag` 含 mode、viewer、厚度、世界时间、窗口、跳过原因计数、`flash.drawn/skippedNotSelected`；`ST.frameStats.hp` 仅在 `hpEnabled` 时写入（保留旧行）。

## 规范修正建议（原始指令与既有文档不符）

1. `SPEC-FINAL.md` OV-05 / `THIRD.md` 受击闪条：文档写「在主条右端画一条、宽 w28+0xf、高 w26+0xe」。按 `0x1030cb47c–0x1030cb4c0` 实际是**主条正下方的另一条（x=主条左端）**：w9=w24+xLeft−1，再 `sub w9,w9,w25`（减主条左端）得宽 w24−1；w10=w28+0xf（y）、w11=w26+0xe（底）；`s3 = s14*((w11)-(w10)+4)` 得高；v0 用主条左端。x 右端无依据。
2. `FOURTH.md` §2 真值表：M=1「只走选中一路」、M=2「己方/盟友受损时画」等表述**不能从指令直接推出**。按 `0x1030cb0ec–0x1030cb174`：w27（选中路）来自 `0x1030cc9a8`，而该 helper 对 `[x19+0xf] < 0x46`（70）直接返回 0；w8 只在 M==1 时取 w27，因此普通单位在 M==1 下 w8=0 → 走 owner 检查（本地玩家或同盟）→ w22=1 → 己方/盟友**恒画**，与帮助文本「经典：只在选定单位上显示」不符；同时 flag 位语义、`[x19+0x14c]` 各 bit 与选中/固有的对应只在 `0x10340e098` 与 owner 检查中间接近似，文档把 `flag&8` 叫「己方位」是推断。实现以**帮助文本（用户可见语义）+ 受伤窗口指令**为准，原始分支的完整映射待运行期探针（P1-E）。
3. `THIRD.md` §2 称 helper 中 `flag&1` 为「选中位」：`0x1030ccabc mov w0,#1` 处只回 1，名字未证。
4. `THIRD.md` §1 几何里 `s8=max(s0,2*s10)` 被称「条宽」：按 `0x1030cb368 fmadd s0,s1,s2,s0` 它是投影到纵轴的**世界高度**（`[e+0x108]` 等），不是像素条宽。像素条宽是 w24（`0x1030cb334 fcvtzs w24,s0,#5`）。
5. `THIRD.md` 说 `[x19+0x140/0x142]` 是「投影后的屏幕坐标」：按 `0x1030cb190–0x1030cb1a0` 它们先加 `w21/w20`（调用参数的两个屏幕偏移）再取 int16，是**相对锚点**，不是已投影坐标。
6. `SPEC-FINAL.md` OV-03 称「四次投影再乘界面缩放」：投影 `0x102fb16a4` 用的是 `(v0 ± v1, v2)` 世界坐标 × 每单位像素（`[cam+0xb5c]`、`[cam+0xb58]`）再 int 截断存 int16，与我实现的 `w26` 一致；四次里有一次是 `(0.5,0.5,0)` 的固定参考量（`w10`），进公式作 `s8+0.5` 的基准，不是第四条边。

## 未验证 / open

- 色表索引 → 实际 RGB（`e+0x638/e+0x63c`、`0x104d38000+0x160` 闪条色）；本快照沿用旧实测三色 + HUD 色回退 + 白色闪条。
- 运行期设置三值：`HealthBarVisibility` 数值与名称的对应；`[设置+0xb2c]`、`[+0x16c]`、`s_ui` 实际取值。
- 实体边界字段（`[e+0x100/104/108]`、`[e+0x54/58/5c]`）与世界 z 高度（`worldToScreen` 的 z 参数，属 CAM-12/15 合并项）不在当前数据里；placement 与高度暂定。
- 原版 flag/关系分支（`0x1030cb0ec–0x1030cb174`、`0x10340e098`、`0x103402048/3a4`）与帮助文本的自洽映射；`class≥0x46` 特殊路（`0x1030cc9a8`）未实现。
- 选中状态来源：网页 `ST.selectedId` 是点击选择，原版选中位 `flag&1` 在行数据里没有对应字段。
- HP 来源三路（虚拟 `0xd0/0xd8`、槽位 `[x19+0x150]` / `[e+0x86..0x8c]`、类型掩码集合 `{5,9,10,29,31,33,38,40,41,58,61}` 与 `{7,8,15,16,48,63}`）依赖行数据只有 `hp/mh`（hpDisplay/maxHp），类型掩码分路未接入——现统一用行 hp/mh（分母 mh≥1）。
- 地基（building `built=0`）不过滤（旧拟合规则删除）；`[e+0xfc]&2 && [e+0xf9]==0` 门控无字段对应。
- 同屏顺序、与迷雾/描边的层序未改（仍在世界后处理之后、小地图之前）。

## 复核入口

- `snap/app.js` 中 `/* ---------------------- R30-HP world health bars` 段（HP_R30、hpR30Visible、hpBarSpec、drawHpBars）。
- 反汇编：`work/p1-spec/p1-overlays/evidence/disasm/orig_HealthBarDraw_1030cae38.asm`、`orig_SubmitStatusBar_1029145c4.asm`、`orig_SetHealthBarColors_10340b2a4.asm`、`orig_PerEntityOverlay_1030ca7b0.asm`。
