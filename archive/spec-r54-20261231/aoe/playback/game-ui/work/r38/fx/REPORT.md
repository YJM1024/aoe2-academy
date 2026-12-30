# r38-fx：动态效果（粒子）规则按指令修正的默认候选与逻辑验收

日期：2026-12-27　执行：r38-fx　工作目录：`playback/game-ui/work/r38/fx/`
性质：只改粒子规则纯函数（不接入绘制路径），候选位于 `work/r38/fx/cand/`，未动 `playback/game-ui/public/`，未提交 git，未启动原版游戏。浏览器自测在自建临时快照、私有临时服务器与环回头端口上完成，结束后端口与浏览器进程已关闭。

## 一、结论

1. 本轮按原版引擎指令改对了 7 处粒子动画计算规则，均为「逻辑一致性」层面的修正，没有引入任何拟合参数、颜色或偏移。修正集中在粒子帧动画的时间、进度、淡入与取帧：原实现把时间单位、默认进度和淡入逻辑弄错，帧号映射也缺了取模。修正后这些规则的每个期望值都能指到一条具体指令，并由独立规则校验（7/7）与页内自检（14/14 分组）同时验证。
2. 候选只改了 `cand/app.js` 的规则函数与自检，不进入任何绘制路径；默认画面在三个抽查帧上与基线逐字节相同（截图哈希一致），网络请求数（各 505）、HTTP 错误 0、未捕获异常 0、控制台错误 0、网络失败 0，均与基线一致。因此这轮改动是"低风险、可立即核对"的规则修正，不是可见的画面变化。
3. 粒子仍未进入默认绘制：粒子实例未从回放数据进入页面前端，粒子定义、图集与混合/渲染目标依据尚有 7 项未解（FX-U-01/02/03/04b/05/06/07）。候选不引用任何粒子素材，浏览器也不请求 DDS。
4. 验收口径按 AGENTS.md §9 之二执行：第一步逻辑一致通过；表现差异清单只记录、归第二步。本轮没有可量化的像素评分（默认画面不变，差异为零）。

## 二、候选内容（相对于当前 public）

| 文件 | 位置 | 旧实现 | 新实现 | 差异 |
|---|---|---|---|---|
| `app.js` | FX-17 规则块（候选 583 行起） | `fxTrajElapsedMs=(tick−start)*1000`、`fxTrajDurationProgress` 返回 null、`fxTrajLife` 毫秒参数 | 5 个新函数、2 个旧函数删除、2 个函数改语义；`fxSelfTest.fx17` 扩到 21 条条件 | `results/app.js.diff`（75 行） |

哈希：public `app.js` b4812c6d…a39659bd（4387 行 / 351267 字节）；候选 `app.js` 42bdecc0…ae9ed（4417 行 / 354817 字节）。`diff -rq` 仅报 `app.js` 不同，其余文件与 public 逐字节相同（`ui-fonts.js`、`app.css`、`index.html` 等）。

## 三、逐条规则与原版依据（地址为文件偏移，VA=0x100000000+偏移）

| 规则 | 原版指令依据 | 候选函数 | 结论 |
|---|---|---|---|
| 经历时长按秒，不是毫秒 | 0x292f67c–68c `ucvtf`+`fdiv 0x447a0000`(1000.0)，写 `[+0xa8]`；与秒值 StartDuration 直接比较 | `fxTrajElapsedSec` | 已对齐 |
| 时长型进度只在帧描述 `[+0x14]==1` 且已过秒<总时长 时为 已过/总时长，否则为 1 | 0x292f690–6b0 `fmov s0,#1.0`；`cmp w8,#1; b.ne`；`fcmp s12,s1; b.pl` | `fxTrajProgress` | 已对齐 |
| 起始淡入：已过=(tick−起)/1000，≥StartDuration 则该步结束，否则进度×(1−已过/时长) | 0x292f6b4–6ec；结束分支 0x292f7f8 清 `[+0x78]` | `fxTrajStartFade` | 已对齐 |
| 淡入触发：仅 `[+0x10]==1` 且 `[+0x18]==3`；剩余≤0 时 `[+0x80]=tick+FCVTZU(剩余×1000)`（负数饱和为 0） | 0x292f6f0–734 `fcmp s1,#0.0; b.hi`、`fcvtzu w8,s1`、`adds w8,w25,w8` | `fxTrajStartFadeTick` | 已对齐（边界属未证） |
| 帧号：`k=trunc(轮数×每轮帧数×进度)`，下标=(k mod 每轮帧数)+ImageFirst，帧号=表[下标] | 0x292f8b0–8d8 `ucvtf`/`fmul`/`fcvtzu`/`udiv`/`msub`/`add`/`ldr` | `fxTrajFrameIndex` | 已对齐到指令；表的生成规则未解（FX-U-07） |
| 寿命：模式 1 已过<寿命取 已过/寿命，否则停止绘制；模式 2 取 `fract((已过+相位)/寿命)` 写回 `[+0xb0]` | 0x292f7e4–7f4、0x292faf0；0x292f894–8ac `frintm`+`fsub` | `fxTrajLife` | 已对齐 |
| 等待型 1 启动：`w8=trunc(f54×寿命×1000)`，起始 tick=`[+0x7c]−w8` | 0x292f5e0–60c `fmul`/`fmul 1000`/`fcvtzu`/`ldr`/`sub` | `fxTrajType1StartTick` | 已对齐（补 trunc） |

沿用未改语义的 R31 规则函数：`fxParticleClip`、`fxParticleDepthUV/Decode/Pass/Color`、`fxParticleFrameSource`、`fxParticleRawName`、`fxParticleStageSummary`、`fxEmberVS/Fade/Color`、`FX_RULES`、`fxParticleDrawGate`、`fxParticleSlotOffset`、`fxParticleAdvanceGate`、`fxDefTableFind/Release`、`fxSpawnInBounds`、`fxTimerSelector/Sample`。这些函数本轮只确认候选保留原实现、页内自检通过，未重做指令逐行核对。

规范出处：`work/p1-spec/p1-fx/SPEC-FINAL.md`（FX-01～FX-23，唯一有效终版）；本轮反汇编留档 `results/dis_292f328_full.txt`、`dis_292f9d8_tail.txt`、`dis_292deb0.txt`、`dis_292f780.txt`。

## 四、逻辑一致性验收表

| 检查项 | 结果 |
|---|---|
| 语法 | 通过：`node --check cand/app.js` |
| 独立 Node 规则校验（7 组断言） | 7/7 通过：`scripts/fx17_check.mjs` → `results/fx17-node.json` |
| 页内自检 `api.getFxRules()` | 基线 14/14、候选 14/14；`fx17` 组 21 条条件全真 |
| 默认画面不变 | 通过：帧 1437 / 1757 / 6318 截图基线与候选哈希一致（c22ff1f7…、96b8e2b1…、b85f51e3…），逐字节相同 |
| 运行无异常 | 通过：两版各 505 次请求，HTTP ≥400 为 0、未捕获异常 0、控制台错误 0、网络失败 0 |
| 服务输出与磁盘一致 | 通过：两版 `app.js` 的 SHA-256 与其磁盘文件一致；候选 app.js 42bdecc0…ae9ed |
| 候选无新增绘制路径 | 通过：`diff -rq` 仅 app.js 不同；候选未新增资源请求、全局状态或运行时开关 |
| 纯规则函数组 | 基线 26 个、候选 29 个：新增 5 个、删除 2 个，净 +3 |

## 五、未证边界与未作事项

1. 本轮修正全部来自静态指令读取，未启动原版游戏、未做运行期对拍；"指令语义已对齐"不等于"表现已与实拍对上"。
2. 淡入触发点剩余恰为 0 与 ARM FCVTZU 负数饱和按指令推导，未在运行时验证；`[+0xac]` 相位的写入点在等待型 1 启动时清 0、其余写入点未逐一追踪，`fxTrajLife` 按"传入相位"建模。
3. `[定义+0x28]` 帧表如何由 ImageFirst/ImageCount/ImageAngles 生成仍未解（FX-U-07），本轮没有用测试帧反推公式。
4. 粒子仍未接入默认绘制（FX-U-01/02/03/04b/05/06/07）；浏览器可解码的粒子图集仅部分（r33 统计：79 份有 PNG，140 份只有 DDS），接入时必然出现表现差异，归第二步。
5. 本单不涉及 JS 双精度与 ARM 单精度在极端数值下的舍入差。

## 六、表现差异清单（只记录，归第二步）

- 默认画面：无差异（截图逐字节相同）。
- 未来接入绘制时的预期差异：图集格式、混合状态、方向映射未解导致的显示差异，届时逐像素比对。本轮不产生任何颜色、偏移或滤镜参数。

## 七、与总台账的关系

`work/r38/logic-audit/tracks/world-color-fog-terrain-sprites-fx.tsv` 记录的是正式默认 `public/app.js`（哈希 b4812c6d…），候选未被测入该台账，本单不改其行。候选若要并入正式版，应按同一台账更新 FX-17 的 impl_ref 与证据列。

## 八、回退与重跑

- 回退：public 未动；候选默认行为与基线相同，回退只需丢弃 `cand/`，或按 `results/app.js.diff` 逆序恢复。
- 重跑：
```
cd playback/game-ui/work/r38/fx
node --check cand/app.js
node scripts/fx17_check.mjs
node scripts/fx_selftest.mjs --frames 1437,1757,6318
```
完整验收单见同目录 `ACCEPTANCE-fx.md`。
