# r47-speedmap-gate 摘要（给 Lead）

**结论：页面对 ?speedmap=1 候选的自测通过；建议并入候选、保持默认关（理由见下第 2 条）。** public 未改（app.js 仍 c377afee…）；候选与 R46 `cand/speedmap/` 逐字节一致；无新规则、无新参数。

1. 四档生效且正确：0.5×/1×/4×/8× 在页面上真实生效（实测 0.482/0.962/3.863/7.734 倍内容推进，偏差来自暂停开销）；槽位、倍率、时钟标签与 R46 引擎依据一致；非法值（2、3、16 等）全部被拒。默认 URL、`?speedmap=0`、`?speedmap=true`、旧 `?speedfit=1`、双开关并存的行为全部符合预期；19 对截图逐字节一致（cand↔public、开关开/关、1× 同帧、旧集）。
2. **不建议现在默认开启**：4×/8× 播放中画面高频刷新但数据帧停在上一次成功帧（实测 4× 暂停瞬间差 253 帧、8× 差 525 帧），暂停后才追上并对齐；`?speedfit=1` 在 public 上 4× 完全一样（差 138 帧），说明这是 R30-TIME 显示插值与 showFrame 令牌守卫在 >1× 的固有限制，不是本候选引入。默认开启会直接把用户放进这个模式。建议前置修复该项（另立任务），或先只开放 1× 再议。诊断证据：`results/probe-highspeed-lag.json`、`results/probe-debug-showframe.json`、`results/probe-midplay-hybrid.json`（4× 下 32 次 showFrame 全部因 ST.frame 已前进而被丢弃；/api/frame 约 64 次/s、p50 4.3ms，返回速度本身不是瓶颈）。
3. 暂停/恢复：4× 暂停后 900 ms 内 dataFrame 追上、画面不动、恢复后继续；1× 通过真实播放到达的帧与再定位到同一帧的截图 sha256 完全相同（cand 默认与 public 默认的同帧截图也逐字节相同）。
4. 结束提示：4×/8× 都能播到 9486 并弹出完成提示（时钟 00:12:53、帧 9486/9486）；`api.play()` 从结束状态重启时弹窗仍开是 public 既有行为（未改），列为后续修复项。
5. 性能：12 s 窗内 cand-speedmap1 与 cand-default/public-default 同级（12 s 内帧推进 239/239/237、单次 draw 85.6/83.6/85.6 ms、minimap 2.18/2.02/2.16 ms，±2% 属波动），无回退、无错误列表。未证边界：4×/8× 播放中逐帧像素口径（画面为插值中间态）、长时自然播放由 tour 线覆盖；仅 headless。

产物：`work/r47/speedmap-gate/REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`、`results/`、`shots/`（63 张）、`logs/`；`cand-debug/` 为诊断插桩副本、非候选。临时 profile 已清零（`tmp/` 空），共享锁 `work/r47/.chrome-lock` 在探针结束时已释放（当前占用者为 r47-aa-alpha，非本线）。
