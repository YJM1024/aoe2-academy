# R50 · 世界血条几何与位置取证（r50-hpbar-geometry）

日期：2026-12-29（CST）· 范围：原版 HealthBarDraw / SubmitStatusBar 的几何、位置锚点、填充长度；对照当前默认 `public/app.js`（sha256 0710984e…，424,551 B，未改）。未启动 Chrome（共享锁由 r50-hpwin-merge 全程持有，01:08–01:56 多次检查均未释放），因此无新截图、无新 A7 读数；下文的像素核对均基于既有参考图与既有 R46/R45 读数。

## 0. 结论

1. **宽度、高度、边框的原版公式与当前默认实现一致**（在界面缩放 s14=1 时给出 32×7、边框 2、内槽 28×3；一般式为 w=trunc(s0·32)·s14、h=(trunc(s0·4)+3)·s14、border=2·s14）。当前 `HP_R30.UI.mag` 写死 1，且 x/y/w/h/border 未乘 s14 —— 界面缩放选项非 1 时尺寸会偏离，属缺口。
2. **填充长度原版是连续比例、不取整**：`SubmitStatusBar` 的填充右界 = x+b + ratio·(w−2b)，ratio = ucvtf(int(Hp)) / ucvtf(int(MaxHp))（整数截断后的血量），像素覆盖由光栅化决定（像素中心落在区间内即着色）。当前默认 `Math.round(fillW*ratio)` 以及数据侧 `hp` 的 0.1 舍入是两处偏离。用参考图局部血条实测（26 条未满条）：按“整数血量、连续覆盖”复算 25/26 与参考一致，按当前 round 复算 23/26（差异条为 07-3929、08-3940 等小数血条）。余下 1 条（04-3914）参考为 0 像素而任何规则都非 0，系该条被场景遮挡/特殊显示，待查。
3. **位置锚点不是精灵屏幕坐标**。原版血条的 y 取自已投影的实体叠加记录字段 `[ov+0x140..0x146]`（PerEntityOverlay 每帧写入，0x1030d23a4–0x1030d23e8），其输入是实体两套矩形字段（`[e+0x100/0x104/0x108]` 或经典模式 `[e+0x54/0x58/0x5c]`）与精灵帧偏移/高度，再在 HealthBarDraw 里减去 `(s8+s9)·w10` 的垂直量。实测参考条 y 与当前 `spriteScreen(r)` 的差在 01–08 帧内随实体不同而变（见 `results/offset_evidence.txt`：默认实现 y 与参考 y 之差 75–183 px，且同帧不同实体不等），**单一常数偏移不可能对齐**；`/api/frame` 行数据只含世界坐标与精灵槽，缺这两个字段，故无法从现有数据精确复现原版锚点。
4. **不透明度语义未闭合**：原版提交时 w1/w2/w3 = 索引|0x80000000，顶点 alpha=0x80；但参考截图里血条三段在 RGBA 参考图中是 **alpha=255 的纯 #000000 / #ffb415 / #4a79d0**（整帧 alpha 全 255），即屏幕上是完全不透明的黑框黑槽。说明 0x80 并未按标准 source-over 半透明混合（或条渲染使用独立混合状态）。当前默认用 rgba(...,0.5) source-over：R46 base 截图里对应像素是地形与黑色混合后的灰暗值，与参考纯黑不同。此项 R39 已标未定，本轮未找到混合状态证据（管线状态对象 0x10343f160 仅见构造，未见混合因子设置）。
5. 因锚点与 alpha 两项缺依据，**按派发约定不出候选、不改 public**；已证部分（填充公式、缩放乘 s14、锚点所需字段）交回 Lead 决定接入顺序与数据侧补字段。

## 1. 已证规则（地址均为原版二进制造访地址）

### 1.1 尺寸与边框（HealthBarDraw 0x1030cae38）
- 0x102ca1954：s11 = (int(settings.uiScale)==2) ? scale : (1.25−scale)*0.5 + (scale−0.75)*1.5 再交换；0x102ca2680：取 [settings+0xa10]→[+0x16c]… 此处 s13 = (辅助开关!=0) ? 2 : 1（`fcsel s13,s10,s12,ne`，0x1030cb2ec）。
- 0x1030cb31c–0x1030cb338：s0 = (s11−1)*2·(2.5−s13) + s13；w24=trunc(s0·32)；w8=trunc(s0·4)。s14=[settings→0xa10 + 0x16c]（0x102cabf58，0x1030cb378）。
- 0x1030cb33c–0x1030cb344：xLeft = w20 − ((w24 + (w24>>31)) >>> 1)。
- 0x1030cb34c–0x1030cb374：w26 = trunc(w12 − 2·(s8+s9)·w10)；w28=w26−w8；w22=w28+1。
- 提交（0x1030cb3f0–0x1030cb460）：x=s14·w25、y=s14·w22、w=s14·w24、h=s14·(w26−w22+4)=s14·(w8+3)；s9=s14+s14 作 border；w1/w2/w3 带 0x80000000 高字节。
- 0x1029145c4 内全部坐标乘 2（`fadd s6,s0,s0` 等），故调用方传的是半像素单位；`fmov s2,#-2.0` 使内缩 = 2·border。

### 1.2 填充
- 0x1030cb36c 之前 w23/w25 = int(Hp)/int(MaxHp)（fcvtzs 已有）；0x1030cb424–0x1030cb42c：ucvtf(w9)/ucvtf(w8) → s13 = ratio（0x1030cb3ec 前）。
- `orig_SubmitStatusBar_1029145c4.asm` 第 18 行起：s6=2x、s2=−2.0；第 46–47 行 fsub s6,s3,s4 / fsub s7,s5,s4：填充段宽 = 2·(x+b)+ratio·(2w−4b)，连续浮点。
- 参考图核对脚本输出在 `results/fill_rule_compare.json`、`results/sim_alpha_sim.txt`。

### 1.3 锚点（PerEntityOverlay 0x1030ca7b0 尾部写 0x140）
- `evidence/disasm_1030d22c0.txt` 0x1030d23a4–0x1030d23e8：x9=[ent+0xb5c]，x8=[ent+0xb58]；
  - s3 = (s9+s10)·x9；w9=trunc(s3) → [ov+0x140] 与 [ov+0x144]；
  - s4 = (s11−[ov+0x160])·x8；trunc → [ov+0x142]；
  - s5 = (s11−s8)·x8；trunc → [ov+0x146]。
- 0x1030cb2f8：w20=[sp+0x26]（低 16 位）、w12=[sp+0x28]、w10=[sp+0x22]：均来自 0x102fb16a4 三次投影（实体框中心/点），详见 `evidence/disasm_102fb16a4.txt`。
- 两套矩形字段写入者：0x1034427ac–0x1034427d4 把 `[x24+0x48/0x4c/0x60/0x64]` 复制到 `[e+0x100..0x108]`（另存 0x54..0x5c 的对应拷贝见 0x103442798–0x1034427a0 与 +0x5c/58）；字段含义（是精灵帧矩形还是实体范围）未在本轮追完。
- 0x1030d23ec 起还会加上 `[x9+0]` 浮点与 `madd w8*w9+w10` 的增量，交给后续状态更新（不在血条坐标上，属实体动画/投影状态）。

### 1.4 调用链与渲染
- 0x1030ca7b0 → 0x1030cab38 → bl 0x1030cae38（`orig_PerEntityOverlay_1030ca7b0.asm`）。0x1030cae38 的入口 x1/x2 为屏幕偏移（w20/w21）。
- HUDStatusBars_vs 只做 `v0*cb0+(−1,1,0,1)`、o1=v1；ps `mov o0,v1`：无纹理、无混合调节，颜色只在 CPU 顶点。

## 2. 与当前默认实现的逐条对照

| 项 | 原版 | 当前默认 `public/app.js`（行号） | 状态 |
|---|---|---|---|
| 尺寸 | w=trunc(t·32)·s14, h=(trunc(t·4)+3)·s14, border=2·s14 | 1866–1888 同式但 s14=HP_R30.UI.mag=1，x/y/w/h/border 不乘 s14 | 部分 |
| 填充 | ratio=int(Hp)/int(MaxHp)，连续右界 | 1951 `Math.round(fillW*ratio)`，且 r.hp 已 0.1 舍入（server.mjs:118） | 偏离 |
| x 位置 | w20−floor(w24/2) | 同式，但 w20 用 spriteScreen 的 sx（=投影后的世界点），未证相等 | 未证 |
| y 位置 | w26−w8+1，w26 来自 [ov+0x140] 系列字段 | 1887 用 spriteScreen 的 sy 近似 + 固定 s8=1.0,s9=s10=0.5 | 未证（实测差 75–183px 且随实体变） |
| alpha | 顶点 0x80，参考图为不透明纯色 | rgba(...,0.501961) source-over（1961–1963） | 未定 |

## 3. 下一步（建议）
1. 数据侧：在帧行里补原版 `[ov+0x140..0x146]`（或在 PerEntityOverlay 里读出后三者）与 `[e+0x100..0x108]`，并把 `hp/mh` 改为整数原值 — 这是 x/y 锚点与填充精度唯一可复现的路径。
2. 管线侧：查 0x102912148 之后 HUD 状态条通道的混合状态（DepthStencil/Blend 描述在状态对象旁边），确认 0x80 的语义再改颜色写法。
3. 拿到以上两项后再出 `?hpgeo=1` 默认关候选并重测 A7 hp 条；届时预期填充与尺寸两项可直接闭合，y 锚点须等新字段。

## 4. 产物
- `evidence/disasm_*.txt`：本轮新反汇编（锚点写入、投影、缩放辅助、HUD 缓冲写入）。
- `results/fill_rule_compare.json`、`results/sim_alpha_sim.txt`、`results/offset_evidence.txt`、`results/default_bar_pixels.txt`。
- `logs/`：辅助扫描输出（不属结论）。
- 无 `cand/`（按约定缺依据不出候选）。
