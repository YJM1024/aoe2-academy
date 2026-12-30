# R49-audio-next2 报告：Wwise Meter 弹道求值 + Compressor/EQ 静态解析

时间：2026-12-28 23:22 — 2026-12-29 00:30（CST）。只读 public，未启动游戏/Capture Age，未写 PROJECT-STATUS.md、metrics、.git。

## 1. 结论（一句话）

本轮把 Wwise Meter 的弹道（attack/hold/release）状态机从游戏内嵌的 Wwise 2025.1.6 机器码中完整转写为离线模型与候选模块（默认关，`?r49meter=1`），并把 Compressor、Parametric EQ、RoomVerb 三个插件共享集的 pParamBlock 字段静态解出并落盘；**DSP 输出层（实际滤波器/压缩器算法、RoomVerb 混响）与运行时采样计数器来源仍不能从静态材料闭合**，没有任何一部分被宣称为已与运行期原版一致。

## 2. 新增证据与文件

| 文件 | 内容 |
|---|---|
| `scripts/extract_fx_static.py` → `results/init-fx-static.json`（上一段已写） | 12 个 FX 共享集的 pParamBlock 逐字段解析（wwiser XML 输出） |
| `scripts/build_meter_dsp.py` → `results/meter-ballistic-model.json` | Meter 弹道常量 1/9 (0x3de38e39)、9 个 Meter 共享集参数（attack/hold/release/min/max/gameParam） |
| `logs/meterfx-disasm-excerpt.txt`（188 行）| 0x1010f71a0..0x1010f748c 的 capstone 反汇编：BB 弹道函数本体 |
| `logs/meterfx-disasm-full.txt`（4736 行）| 0x1010f7000..0x1010fba00 整段 AkMeterFX 相关函数（由 `AkMeterFX.cpp` 路径串 0x10410e7e5 的全部 13 处 adrp/add 引用定位） |
| `scripts/build_fx_model.py` → `results/fx-static-model.json` | Compressor raw floats / EQ bands / Meter 汇总 / RoomVerb 汇总 |
| `cand/audio-r49-meter.js` | 候选模块（纯模块，无 DOM/AudioContext；未接入 public/） |
| `scripts/test_r49_meter.mjs` | 16 项单测，全过（node v26.13.1） |

## 3. Meter 弹道状态机（已从机器码逐指令转写）

入口 `0x1010f71a0`，调用点 `0x1010f7a74`（单通道/合并路径）与 `0x1010f8ce4/8d08/8d38/8d74/8da4`（5 路路径）。签名按指令语义还原：

- `x1` = BallisticParams：`+0x4 fAttack`、`+0x8 fHold`、`+0xc fRelease`（秒）、`+0x10 fMin`、`+0x14 fMax`（dB，与 wwiser 的 `BallisticParams` 结构一致）。
- `x2` = 状态：`+0x0 u32 counter`（除数）、`+0x4 fSubStepTime`、`+0x8 fValue`、`+0xc fCurrent`、`+0x10 fHist[8]`。
- `w0` = 本次调用的无符号采样帧数；`s0` = 轮询到的输入电平（dB）。

转写出的规则：

1. `dt = (float)samples / (float)counter`。
2. 上升分支（`current < input`）：`current = min(input, current + 10·dt / attack)`；`subStep=0`，hist 全部填 `fMin`；`attack==0` 直接跳到 input。
3. hold/下降分支（`current >= input`）：`subStep += dt`；若 `subStep < hold`，按 `idx = trunc(subStep*8/hold + 0.5) - 1` 把 input 写入 8 槽历史（若更大），然后 `value = max(value, input)`，`current = max(value, current − 10·dt/release)`（release==0 时 `current = value`）。
4. 若 `subStep >= hold`：做一次 8 槽记录最大值扫描，选出 `w10`（0..7），并 `subStep = hold·(1/9)·(8 − w10)`（`1/9` 常量在 0x1010f72f0/0x1010f72f8 由 `fmov` 装入）；历史左移 `w10+1` 位、尾部补 `fMin`；`value = max(hist[7], runningMax)`；再按 `current = max(value, current − 10·dt/release)` 衰减。
5. 进入函数第一步就把 `s0` 夹到 `[fMin, fMax]`（调用方 0x1010f7a48..0x1010f7a50 已用 `fmaxnm/fminnm` 夹过一次）。

9 个 Meter 共享集参数见 `meter-ballistic-model.json.shares`。其中 3569007248、3569408380 两条总线的 Meter 分别用 `3824137899`（attack 0.25/hold 0.25/release 0.25，−48..0）、`3552257263`（0.25/0.25/0.5，−48..0）。

## 4. Compressor / EQ / RoomVerb 静态解析

- **Compressor 共享集 2652646462**（fxId 7077891，挂在 3569007248 与 3569408380 两条总线的 FX index 0；两条总线上还叠加了 Meter）：pParamBlock 31 字节（hex `0000e0c100004040cdcccc3dcdcccc3d000040400000000001010100000000`），可以确定地读出 5 个 float：−28、3、0.1、0.1、3 和 3 个布尔（1、1、1→后 2 个字节为 0）。**字段名只能按 Wwise Compressor 的 UI 文档候选对应**（Threshold −28 dB、Ratio 3、Attack 0.1、Release 0.1、Output Gain 3 dB，攻击/释放时间单位未证），wwiser 没有 Compressor 的解析器，游戏二进制无此插件的源码路径串，故字段名保留 `fieldNamesProven: false`。
- **Parametric EQ 共享集 1531465071**（fxId 6881283，挂总线 3356399930 的 FX index 0）：61 字节全部解出。`fOutputGain=0`，`uNumBands=3`，`uBandEnabledBitfield=6`（二进制 110 → band1 关、band2/band3 开），三条 band 依次 100 Hz / 1500 Hz / 3500 Hz，增益均 0 dB，Q 为 1 / 0.5 / 10，rolloff 12。两条插件 RTPC 都绑定 `3703330106`、Additive、eScaling=2，ParamID 303 与 203，曲线同为 `[−48→0.0, 0→−0.4988127648830414]` Linear，静态初值 0。**ParamID 203/303 的语义（是否对应 GainBand2/GainBand3）没有公开权威表，未证**；若按 eScaling=2 的 dB 曲线解释，−0.4988 对应 −6.0 dB（r47 `curveValueToDb`）。总线 3356399930 另有 BusVolume 曲线（3703330106 与 1006694123），两者共同决定该总线的增益。
- **RoomVerb 共享集 48620415**（fxId 7733251，186 字节，挂在辅助总线 4238406678 的实例上）：45 个字段在 `init-fx-static.json` 全部有值（如 fDecayTime 6、fHFDamping 5.05、fERLevel −18、fReverbLevel −37、uERPattern 29 等）。**混响算法本身不能静态还原**（无源码、无符号、无 DSP 参数表），不得用近似滤波器冒充。
- 对音乐的直接影响：音乐链（3991942870 → 2222654536/1053990387）没有 EQ/Compressor/RoomVerb；但 7 个 Meter 的 game 参数在音乐总线上有 6 条曲线（r47 数据），所以 Meter 弹道决定的是**音乐/音效总线的自动音量**而不是直接的声音样本；本轮只转写了仪表本身，尚未把它接到 r47 的 RTPC 曲线管线。

## 5. 不能闭合的边界（必须如实记录）

1. `counter`（状态 +0）在引擎中的初值/重置时机：函数只做 `samples / counter`，从本轮反汇编片段中**没看到 counter 的写入点**；候选假设为采样率（48000），未证。
2. `idx = trunc(subStep*8/hold+0.5)-1` 越界（≥8）时引擎按 u32 继续寻址（指令 `add x8, x2, w8, uxtw #2; ldr s3,[x8,#0x10]`），属于未定义行为，模型按 `idx<8` 保守处理。
3. 输入电平到 dB 的换算（0x1010f79c8..0x1010f7a44）：用多项式近似的 log2，再乘以 20（channel==1）或 10（其它）；求和 vs 取最大由 `ldrb [x8,#0x24]`（通道数）分支。如何从总线缓冲区得到每通道 rms/peak（MeterMode 字段在 32B pParamBlock 中**没有出现**，只有 `mixdownCfg.bApplyDownstreamVolume/bInfiniteHold`），未证。
4. 两个 5 路路径（0x1010f8ce4..）与单通道路径哪个用于总线上的 Meter 实例（bus 实例带有非零 game 参数写入需求），未证。
5. 运行时行为（采样块大小、每帧调用次数、与 RTPC 曲线联动）完全没有实测；**不得据此宣称「与 Wwise 输出一致」**。
6. Compressor 的字段名/时间单位、EQ 的 ParamID 语义、RoomVerb 的 DSP 均未闭合。任何 DSP 近似实现都违反「以原版为准」，本次未产出。

## 6. 候选与开关

- `cand/audio-r49-meter.js`：纯模块（`parseR49Flag` 只认 `?r49meter=1|meter|true`；`R49_FLAG.on` 默认 false；未 import 进 `public/`）。导出 `createBallistic(params)`（`step(samples, inputDb)` 返回 current；状态在 `.S`）、`ballisticParamsFor(model, shareId)`。未接入、未修改任何 public 文件、未启任何默认开关。
- 单测命令：`node work/r49/audio-next2/scripts/test_r49_meter.mjs` → 16 passed, 0 failed。
- 若要启用，须由 Lead 在总闸中登记并另做运行期验证；本轮按 ROUND-PLAN 保持默认关。

## 7. 过程与命令记录

- 反汇编来源：Arm64 macOS 主程序 `Age Of Empires II.app/Contents/MacOS/Age Of Empires II`（只读）；capstone 5.0.7（/private/tmp/pycam），用 `/usr/bin/nm` 无符号（静态链接），通过 `AkMeterFX.cpp` 路径串的 adrp/add 交叉引用（13 处）定位函数区。
- `python3 scripts/build_meter_dsp.py` → `results/meter-ballistic-model.json`。
- `python3 scripts/build_fx_model.py` → `results/fx-static-model.json`。
- 未用 Chrome，未产生临时 profile/缓存；唯一临时文件 /private/tmp/r49_meterfx_pre.txt、/private/tmp/r49_meterfx_disasm.txt 已复制入 `logs/` 后可清理。

## 8. 建议的下一步（交 Lead 取舍）

1. 让运行期线（r49-audio-rt）或后续方向在 headless 播放音频时给 Meter 的 counter/game 参数埋点，确认初值与每帧调用长度，才能把模型从「静态一致」升为「运行期一致」。
2. Compressor/EQ 字段名需找到 Wwise 插件 ID 与字段编号的对应（wwiser 未收录 Compressor；可对比 Windows 版或旧版 wwise SDK 头文件/AK 插件源码包），本轮不猜。
3. 音乐总线自动增益曲线链（r47）与 Meter 的接线属于下一步的接线工作，本轮未改 r47 候选。
