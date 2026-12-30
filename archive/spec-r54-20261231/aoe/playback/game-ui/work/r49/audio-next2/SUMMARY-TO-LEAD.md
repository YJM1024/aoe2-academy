# R49-audio-next2 交 Lead 摘要

**结论定位**：本轮在「以原版为准」的目标下，把声音链路里此前未处理的自动电平仪表（Wwise Meter 的弹道平滑）从游戏自带程序的最底层指令完整还原成离线模型与默认关闭的候选模块；同时把压缩器、均衡器、混响三个效果器的原始参数块静态解出并落盘。这使「配乐与音效总线的自动增益」从完全缺失前进到仪表规则可核对，但离「声音与原版一致」仍未完成：DSP 运算本身、仪表采样计数器的运行期来源、以及仪表到总线音量曲线的接线都尚不能闭合。

**本轮闭合的部分**
- Meter 弹道：从游戏内嵌的 Wwise 2025.1.6 程序里定位到弹道函数（0x1010f71a0..0x1010f748c，经 AkMeterFX.cpp 路径串的 13 处引用定位整段 0x1010f7000..0x1010fba00），逐指令转写上升/保持/下降三支与 8 槽历史扫描、1/9 保持拆分常量；9 个 Meter 共享集参数（attack/hold/release/min/max/gameParam）进了 results/meter-ballistic-model.json。
- 候选模块 cand/audio-r49-meter.js（纯模块，默认关，仅显式 ?r49meter=1 才开；未接入 public/，未改任何 public 文件）；单测 node work/r49/audio-next2/scripts/test_r49_meter.mjs → 16 passed, 0 failed。
- Compressor/EQ/RoomVerb 参数块：results/fx-static-model.json + results/init-fx-static.json。EQ 61B 全解（3 band、band1 关 band2/3 开、100/1500/3500Hz、Q 1/0.5/10、两条 RTPC ParamID 203/303 同曲线 −48→0 / 0→−0.4988127648830414，静态值 0）；Compressor 31B 读出 5 个 float（−28、3、0.1、0.1、3）与 3 个标志，但字段名无解析器可证（标注 fieldNamesProven:false）；RoomVerb 186B 45 个字段全值已存。

**未闭合 / 不能宣称为一致的部分**
1. Meter 状态里的 counter（除数）初值与重置时机未在程序里找到写入点；候选按采样率 48000 假定，未证。
2. 输入电平到 dB 的换算（0x1010f79c8..、x24 通道数分支）与 MeterMode（32B 参数块里没有 mode 字段）未证；两个 5 路执行路径与单通道路径对总线实例的适用性未证。
3. 运行时采样块、每帧调用次数、与 r47 的 RTPC 曲线（音乐总线 3991942870 有 6 条 meter gp 曲线）的联动完全未实测；本轮未改 r47 候选。
4. Compressor 字段名/时间单位、EQ ParamID 203/303 语义、RoomVerb 混响算法均未闭合；未产出任何 DSP 近似（违反以原版为准，不做）。

**建议下一步**
- 让运行期音频线（r49-audio-rt 或后续轮）在 headless 播放时给 Meter 的 counter 与 game 参数埋点取真值，再把静态模型升为运行期一致。
- Compressor 字段名需外部权威对照（Wwise 插件 ID/属性编号映射）；EQ 的 ParamID 语义需 Wwise 插件参数头或 Capture Age/Windows 侧资料。
- 把仪表输出接到 r47 的 RTPC 曲线管线作为接线任务另列，不在本轮做。

**边界声明**：只读 public；未启动游戏/Capture Age；未写 PROJECT-STATUS.md、metrics、.git；无 Chrome/缓存临时文件。临时文件 r49_meterfx_*.txt（/private/tmp）已复制入 logs/ 后清理。
