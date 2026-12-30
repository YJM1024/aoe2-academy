# r38-fx 逻辑一致性验收单（动态效果：火焰、烟尘、血迹、粒子）

日期：2026-12-27　执行：r38-fx　工作目录：`playback/game-ui/work/r38/fx/`　被测对象：候选 `cand/app.js`（R38-FX）。

逻辑验收回答一个问题：候选里新增和修正的粒子规则函数，是否逐条与原版引擎指令一致。本单只核规则，不评像素相似度；像素测量结果不存在于本轮（默认画面逐字节不变，见第四节）。

## 一、规则依据、实现位置与结论

依据文件：`work/p1-spec/p1-fx/SPEC-FINAL.md`（FX-01～FX-23，唯一有效终版）；本轮另对 0x292f328 主更新循环、0x292deb0 `InitSpriteInstance` 新建反汇编留档，见 `results/dis_292f328_full.txt`、`results/dis_292f9d8_tail.txt`、`results/dis_292deb0.txt`、`results/dis_292f780.txt`。地址为文件偏移（VA = 0x100000000 + 偏移）。

### 1. 本轮按指令修正或新补的 FX-17 规则（候选 `cand/app.js` 自变量 583 起，`getFxRules().selfTest.fx17` 覆盖）

| 规则点 | 原版指令依据 | 候选实现 | 结论 |
|---|---|---|---|
| 经历时长为秒，不是毫秒秒表的反向换算 | 0x292f67c–0x292f68c：先 `ucvtf` 整数差，再除以 0x447a0000（浮点 1000.0）；同一值为 `s12=[+0xa8]`，后续 `0x292f690` 与秒值 `StartDuration`（0.75 等 JSON 原文）直接比较 | `fxTrajElapsedSec(tick,startTick)=(tick-startTick)/1000`；旧的乘 1000 函数已从候选删除 | 已对齐（更正 R31 的 fxTrajElapsedMs） |
| 时长型进度：仅帧描述 `[+0x14]==1` 且 已过秒<总时长 时取 已过/总时长，否则默认 1（不是 null） | 0x292f690–0x292f6b0：`fmov s0,#1.0`；`cmp w8,#1; b.ne` 跳到写 [+0x84]；`fcmp s12,s1; b.pl` 同上 | `fxTrajProgress(kind,duration,elapsedSec)` | 已对齐（更正 R31 的返回 null） |
| 起始淡入：`[实例+0x80]` 非零时，已过秒=(tick−起)/1000；≥ `[帧描述+0x20]`（StartDuration）则该步结束；否则进度乘 `1−已过/时长` | 0x292f6b4–0x292f6ec；结束分支出 0x292f7f8 将 `[+0x78]` 清 0 | `fxTrajStartFade(fadeStartTick,dur,tick,progress)` | 已对齐（R31 未实现） |
| 起始淡入触发点：仅帧描述 `[+0x10]==1` 且 `[+0x18]==3` 时算；剩余=寿命−时长−已过秒，>0 不触发；否则写 `[+0x80]=tick+FCVTZU(剩余·1000)` | 0x292f6f0–0x292f734：`fcmp s1,#0.0; b.hi`；`fcvtzu w8,s1`（ARM 下负数饱和为 0）后 `adds w8,w25,w8` | `fxTrajStartFadeTick(...)` | 已对齐，但"负数饱和为 0 → 起始 tick=当前 tick"是静态指令语义，是否即编译原意未做运行期确认，列未证边界 |
| 帧号：a=帧描述 `[+0x8]`（每轮帧数）、b=`[+0xc]`（轮数）、`w21`＝ImageFirst；`k=trunc(b·a·进度)`；下标=(k mod a)+w21；帧号=`[定义+0x28]` 表[下标] 写 `[+0x8c]` | 0x292f8b0–0x292f8d8：`ldp w8,w9,[x27,#8]`、`mul w9,w9,w8`、`ucvtf`、`fmul`、`fcvtzu`、`udiv`、`msub`、`add w8,w8,w21`、`ldr w8,[x9,w8,uxtw #2]` | `fxTrajFrameIndex(progress,framesPerRound,rounds,imageFirst,imageIndexTable)` | 已对齐到指令；`[定义+0x28]` 这张表如何由 ImageFirst/ImageCount/ImageAngles 生成仍未解（FX-U-07），本函数不含该映射 |
| 寿命/相位：模式 1 时 已过秒<寿命 取 已过/寿命，否则该实例停止绘制（清 `[+0x78]`）；模式 2 时 `fract((已过+相位[+0xac])/寿命)`，写回 `[+0xb0]`；两者均归一 0..1 | 0x292f7e4–0x292f7f4、0x292faf0；0x292f894–0x292f8ac（`frintm`+`fsub`） | `fxTrajLife(mode,elapsedSec,phaseSec,lifeSec)` | 已对齐（更正 R31 的毫秒参数与 0..1000 相位返回值） |
| 等待型 1 启动后回退起始 tick：`w8=trunc([+0x54]·寿命·1000)`，起始 tick=`[+0x7c]−w8` | 0x292f5e0–0x292f60c：先 `fmul s0,s0,s1`、`fmul 1000.0`、`fcvtzu`、`ldr w9,[+0x7c]`、`sub` | `fxTrajType1StartTick(tick,f54,b8)=tick−trunc(f54·b8·1000)` | 已对齐（补 trunc，原为未截断浮点） |

### 2. 沿用的 R31 规则（未改语义，本轮复核其描述边界）

`fxParticleClip`（FX-01）、`fxParticleDepthUV/Decode/Pass/Color`（FX-02）、`fxParticleFrameSource/RawName`（FX-04）、`fxParticleStageSummary`（FX-05）、`fxEmberVS/Fade/Color`（FX-11）、`FX_RULES` 常量（FX-12）、`fxParticleDrawGate`（FX-13）、`fxParticleSlotOffset`（FX-15）、`fxParticleAdvanceGate`（FX-16）、`fxDefTableFind/Release`（FX-19）、`fxSpawnInBounds`（FX-20）、`fxTimerSelector/Sample`（FX-21）。这些函数的期望值来自规范原文或着色器指令，本轮未重做指令逐行核对，只确认候选保留原实现、`fxSelfTest` 相应项为真。

### 3. 仍未进入实现（无候选改动）

| 项 | 状态与原因 |
|---|---|
| 默认路径绘制粒子 | 未实现（ABSENT）。FX-U-01/02/03/06/07 未解，回放数据无粒子实例，浏览器数据里无粒子定义/图集。候选不含任何新增绘制路径。 |
| 183 份粒子定义、图集 JSON/DDS | 未进入页面前端，仅存于原版资源目录与 r33 的候选数据（未复制纹理）。浏览器不接收 DDS。 |
| 混合/渲染目标（FX-U-03）、生成触发（FX-U-01）、单位挂点（FX-U-02）、火星外层触发（FX-U-05）、雾中规则（FX-U-06）、ImageAngles→帧表映射（FX-U-07）、暂停与 StartDelay 语义（FX-U-04b） | 维持未解，无拟合参数，无猜测值进入候选。 |

## 二、范围边界与未证项

1. 本轮修正全部来自静态指令读取；未启动原版游戏，未做运行期对拍，故"指令语义已对齐"不等于"表现已与实拍对上"。
2. `fxTrajLife` 模式 2 的相位累加在引擎里是 `(已过+[+0xac])/寿命` 取小数部再写回 `[+0xb0]`；`[+0xac]` 在等待型 1 启动时被清 0、其余写入点本轮未逐一追踪，函数按"传入相位"建模，调用方语义不在本单证明范围。
3. `fxTrajFrameIndex` 的表（`[定义+0x28]`）来源未解；ImageAngles 的方向索引公式仍属 FX-U-07，本轮没有用测试帧去反推公式。
4. `fxTrajStartFadeTick` 的边界（剩余恰为 0、ARM FCVTZU 饱和）按指令推导，未在游戏运行时验证。
5. 本单不涉及 JS 浮点与 ARM 单精度在极端数值下的舍入差；用作规则校验的输入均为普通量级。

## 三、覆盖统计（候选 `cand/app.js` 的 `api.getFxRules()`）

| 类 | 数 | 说明 |
|---|---|---|
| 纯规则函数组 | 基线 26 个，候选 29 个 | 新增 5 个：`fxTrajElapsedSec`、`fxTrajProgress`、`fxTrajStartFade`、`fxTrajStartFadeTick`、`fxTrajFrameIndex`；删除 2 个旧函数：`fxTrajElapsedMs`、`fxTrajDurationProgress`；净 +3 |
| `fxSelfTest` 分组 | 14/14 通过（基线 14/14，候选 14/14） | `fx17` 组断言增至 21 条条件 |
| 独立 Node 规则校验 | 7/7 通过 | `scripts/fx17_check.mjs`，`results/fx17-node.json` |

与逻辑一致性总台账的关系：`work/r38/logic-audit/tracks/world-color-fog-terrain-sprites-fx.tsv` 测的是正式默认 `public/app.js`（哈希 b4812c6d…）；候选未被测入该台账，本单不改它的行。候选 FX-17 从"纯函数部分对齐"改为"按指令对齐"但仍不接入绘制，若并入正式版应按同一台账更新 FX-17 的 impl_ref 与证据列。

## 四、自测与证据

1. 语法：`node --check cand/app.js` 通过（候选 4417 行 / 354817 字节；基线 4387 行 / 351267 字节）。
2. 规则级 Node 校验：`node scripts/fx17_check.mjs` → `results/fx17-node.json`，7/7 通过。
3. 无头浏览器自测：`node scripts/fx_selftest.mjs --frames 1437,1757,6318` → `results/selftest.json`。
   - 基线 `public` 与候选各自经私有临时服务器 + 环回压缩传输启动，1920×1080、单标签、顺序执行。
   - `api.getFxRules()`：基线 14/14、候选 14/14，`fx17` 全部为真。
   - 默认画面不变：三个帧的截图 SHA-256 基线=候选（c22ff1f7…、96b8e2b1…、b85f51e3…），逐字节同一文件；即默认路径无任何新增渲染。
   - 网络/运行：两版各 505 次请求、HTTP ≥400 为 0、未捕获异常 0、控制台错误 0、网络失败 0。
   - 候选 `app.js` 哈希 42bdecc0…ae9ed（基线 b4812c6d…），服务输出的 app.js 与磁盘一致。
4. 其余候选文件与 `public/` 逐字节一致（仅 `app.js` 不同；`results/app.js.diff`）。

## 五、表现差异清单（只记录，归第二步）

- 默认画面：无差异（逐字节相同的截图）。候选中本次修改的只是纯函数与自测，不参与任何绘制。
- 若将来接入绘制：粒子图集只有部分格式能被浏览器解码（r33 统计：79 份图集有 PNG，140 份只有 DDS），且粒子缺混合状态与 ImageAngles 映射，接入时必然存在表现差异，需在第二步按原版逐像素比对处理；本轮不产生任何颜色、偏移或滤镜参数。
- 尚无：粒子实际出现位置的轨迹对拍图（因为默认不绘制）。

## 六、回退

- 运行期：候选与基线在默认请求下行为完全相同；回退只需恢复 `public/app.js`（哈希 b4812c6d…，文件未改）。
- 代码级：`results/app.js.diff` 为唯一改动，按 diff 逆序恢复即可。候选不含运行时开关；不新增全局状态或资源请求。

## 七、重跑命令

```
cd playback/game-ui/work/r38/fx
node --check cand/app.js
node scripts/fx17_check.mjs
node scripts/fx_selftest.mjs --frames 1437,1757,6318
```
