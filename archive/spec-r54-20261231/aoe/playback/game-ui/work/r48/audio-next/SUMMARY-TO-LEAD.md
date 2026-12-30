# R48-audio-next 摘要（给 lead）

**状态**：R47 留下的三项未证里，本轮闭合「旁白闪避触发来源」并补全「辅助发送（混响）路由」数据，做成默认关闭的纯模块候选 `cand/audio-r48-next.js` + `cand/r48-data.js`，未改 `public/`、未改 R47 文件；自测 18 项全部通过。Meter 运行期平滑与 Compressor/EQ/RoomVerb 三个效果器在静态取证范围内无法闭合，未实现、已标未证，不建议默认启用。

**做了什么**
- 旁白触发：从原版初始化 bank 取到完整链路——事件 2542349378（Play）→ 动作 655341838 → 声音 79314125（Wwise Audio Input，−12 dB，覆盖总线 930427193）；事件 2498583036（Stop）→ 动作 649241250 → 同一声音。候选 `createNarratorTrigger(mix)` 把这两个事件接到 R47 的 `duckOn/duckOff(930427193, t)`，未知事件忽略、无 mix 时空操作。事件名反查未命中（FNV 对约 94 万候选全部落空），对应关系是强推断，报告中写明。
- 总线静态属性：32 条总线（含辅助总线）全表落盘；旁白总线有 pID 0 Volume = +5.0 dB（R47 chainDb 只读 BusVolume/pID 4，故旁白链仍为 0 dB）；但 pID 0 在引擎里的语义（声部音量 vs 输出增益）静态不能判定，候选只导出数据、不把 +5 dB 加到增益。
- 辅助发送：266 个发送方（Sound 155、容器 106、Actor-Mixer 5）固定发到辅助总线 4238406678，显式发送量 −9.0 dB（205 个显式）；辅助总线静态 BusVolume −4 dB、MakeUpGain −4 dB、override 根总线、挂 RoomVerb share 48620415（fxID 7733251）、两条 BusVolume 曲线（voice/sound 音量 RTPC，Exp1→Linear，初值 100）。发送方顶层总线全在音效/语音总线下，不含音乐/界面/旁白。只给模型数据，不做 RoomVerb DSP。
- 未闭合：9 组 Meter 的 BallisticParams 求值公式与写入时机；Compressor/EQ 的 pParamBlock 未解析；RoomVerb DSP 公式未证；pID 0 语义未证。
- 开关：`?r48mix=1` 才为开；本候选不自动安装到页面，需接入方显式 import 调用，默认路径零影响。

**验证**：`node scripts/test_r48_next.mjs` → PASS 18/18（`results/selftest-r48.txt`）。覆盖标志解析、静态属性表、旁白触发映射、Play 事件驱动 R47 闪避包络（250 ms −7.5 dB、500 ms −15、持续不恢复；Stop 后保持 1000 ms 再 500 ms 淡入归零）、4 个闪避目标、辅助发送模型与 266 发送方直方图、R47 Meter 数据原样保留。

**建议**：不建议默认；保留 `?r48mix=1` 作为实验模块。页面目前没有旁白音频播放器，接上也不会产生实际声音。

**文件**：`work/r48/audio-next/` 下 `REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`、`cand/`、`scripts/`、`results/`。
