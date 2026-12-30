# R47-audio-mixrules 摘要（给 lead）

**状态**：三条混音规则已按原版 Wwise 初始化 bank 数据做成候选，放在 `work/r47/audio-mixrules/cand/`，默认关闭（`?mixrules=1` 才启用），`public/` 未改。已完成单测 27 项、离线数值模型、Node 接线集成、一次 headless Chrome AudioContext 探针。

**做了什么**
- R1 旁白闪避：按 bank 数据实现 −15 dB、淡出 500 ms、淡入 500 ms、InvSCurve、源总线 RecoveryTime 1000 ms，目标为音乐 3991942870 / 音效 393239870 / 界面 1551306167 / 音效主总线 30729851；音乐链上已实际接线，headless 探针实测 500 ms 处 −15 dB、2250 ms 处 −7.5 dB、3000 ms 归零。
- R2 音量曲线：实现 Init bank 的 InitRTPC 初值 + 总线静/动态音量曲线的求值与 4 条音乐链总线的增益接线（flag 开时按完整 bank 状态取值，不重复乘已有曲线）；sound / voice / narrator 的 RTPC 写入已同步到 bank RTPC id。
- R3 静态增益与 voice 归属：voice 播放按 key 归到 3 条叶总线，叠加静态 BusVolume + 该总线曲线增益。
- 未实现、已标未证：Meter 运行期电平的 BallisticParams 平滑、Compressor/EQ/RoomVerb 等 FX 处理、总线 Fader Volume、音效完整 Wwise 事件路径；旁白闪避的触发条件由外部 duckOn/duckOff 模拟（无阈值/迟滞数据，不猜）。

**验证结果**
- `node scripts/test_mixrules.mjs` → PASS 27；`node scripts/test_integration.mjs` → PASS integration（flag 关时音乐总线 −8.5194 dB 与 documented 值一致；flag 开时 4 条链总线 dB 等于 bank 状态；duck 时序 −7.5/−15/−15/−7.5/0）；`node scripts/selftest_model.mjs` → `results/selftest-results.json`。
- headless Chrome 探针：flag 开、AudioContext 为 running，链总线 [0, 0, −8.5194, 0]，曲线形状 Log3(0.5)=0.875、InvSCurve(0.5)=0.49999967、Exp1(0.5)=0.375；结果在 `results/browser-probe.json`。

**开关/回退**：`?mixrules=1` 开启；无参数时行为与 public 原实现一致。cand 下 `audio-music.js`/`audio-music-data.js` 为原样拷贝，只为候选目录可独立 import。

**建议**：暂不建议默认开启。R1 的触发来源与 R2 的 Meter/FX 尚无原版求值依据；保留实验开关。

**给 lead 的提示**：`work/r47/.chrome-lock` 曾被 `r47-highspeed-fix-wf` 占用约 9 分钟，我的一次 CDP 探针在等锁时被中止；最终 Chrome 探针用独立 python 静态服务 + `--headless=new --dump-dom` 手动完成（未再写该锁文件）。探针的 `uiAtSfx50` 一项量错总线，已在 REPORT 标为作废，实际链验证见 Node 集成测试。

**文件**：`work/r47/audio-mixrules/REPORT.md`（完整规则、依据、自测、性能、未证清单）、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`、`cand/`、`scripts/`、`results/`。
