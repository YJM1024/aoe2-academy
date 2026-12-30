# R51 指标账本 v2.24 报告

日期：2026-12-29。工作目录：`playback/game-ui/work/r51/ledger-v224/`。账本与脚本位于 `playback/engine-spec/metrics/`。
默认已换代：`public/app.js` 由 0710984e（424,551 B）晋升为 **2ec6dd0a45c6f46efce2738a34ef2a70442e316843b036cfb33942cfd224449d（426,255 B，R50 hpwin-merge）**，`server.mjs` 由 a3062f4e 换为 **a235339d…（20,465 B，增加 `/hp-window-drops.json` 白名单）**，`hp-window-drops.json` 为 518f32e5…（1,739,994 B）；css 868f40f1 / index 68584084 未变。

## 1. 结论

v2.24 严格口径：只计在当前默认 2ec6dd0a 上实测的证据。R51 在新默认上重测了 v2.23 全部已计分叶，并首次在现行默认上重跑 D7（9 轮）。**严格加权证据指数 45.550668 → 45.539400，显示 45.54/100（Δ −0.011268）**。该指数是证据强度加权和，不是完成度、不是通过率，本版仍不可签收。

- 硬门：9 PASS / 7 FAIL / 6 NOT_RUN（上一版 9/6/7；G12 由 NOT_RUN 转 FAIL）。
- 叶：16 PASS / 7 FAIL / 10 NOT_RUN（上一版 16/6/11；D7 由 NOT_RUN 转 FAIL 0）。
- 维度：画面 14.00/35（40.0%）；音频 6.50/25（26.0%）；状态与交互 9.25926/10；性能 11.28014/15（75.2%）；验收与覆盖 4.50/15。
- 唯一计分变化：D1 余量分 3.291408 → 3.280140（中位 trueDraw 7.169 → 7.308 ms）；D7 状态由未测转实测 FAIL 0。
- 权威检查：`verify_v224.py` 497 项独立一致性 + 原始证据 + 清单检查全部通过（0 失败），结果写入 `v224-consistency-audit.json`。
- 哈希清单：`verify-hashes.mjs` exit 0（evidence 159 + deliverables 3,476，检查合计 3,635 条，0 坏 0 缺 0 未覆盖），记录于 `v224-verify-hashes.log`；账本落盘后本线复跑同一命令，结论一致（仅 coverage files 计数因临时目录清理由 125,724 变为 121,279，登记数不变）。
- 账本 sha256：`04653b67c79344aa4f8e62afe26ad13e0f5c87094df3ead7b71b543d6923fcab`（`replica-metrics-v2.24.json`，900,349 B）。
- 父账本 `replica-metrics-v2.23.json` sha256：`b97a23c1fcdda2cfff192f9ec472774d04b0422c32deab251fc07e872dbbe2d1`（813,617 B，未改动）。
- 脚本：`apply_r51_overlay_v224.py` 6357a1a2…；`verify_v224.py` 47b5b8af…；`v224-consistency-audit.json` ed3a5153…；`v224-verify-hashes.log` 9f6cdb1e…。

## 2. 新默认 2ec6dd0a 上重测的证据（R51）

| 叶 | 维度 | 状态 | 读数（与 v2.23 逐位相同，除 A1/A6/A7 的 HP 血条窗口微差、D1、D7 注明） | 门禁 |
|---|---|---|---|---|
| A1 | 画面 | FAIL | world 均值 .608466、full .563891，0/18 ≥ .98；12/18 帧截图逐字节同上一默认 | G01 FAIL |
| A6 | 画面 | FAIL | HUD 并集 .430506，关键区 0/162 ≥ .95，关键 HUD 均值 .470871 | G13 FAIL |
| A7 | 画面 | FAIL | 0/5 类 ≥ .95，像素确认四类均值 .420340；HP 子项 40 根中 11 根变化（3 升 8 降） | G14 FAIL |
| A3 | 画面 | PASS 9.0 | 五页 .983648/.983301/.981707/.982355/.983715（均值 .982945），232/232 逐格一致，每页 9/9 关键区 | G02 PASS |
| A4 | 画面 | PASS 2.0 | α SSIM .978426/.980782/.980535/.981605；hint_all .953245/.955241/.954147/.954841，4/4 | G03 PASS |
| A5 | 画面 | PASS 3.0 | kind 19/19、缺字 0、UIFonts draws 708 / glyphs 1646 | G15 PASS |
| B2 | 音频 | PASS 1.5 | 324/324 WEM 解码成功非静音、WAV sha 324/324 一致，4/4 BGM | — |
| B3a | 音频 | PASS 0.5 | 44/44 事件有候选、378 对、324 个 WAV 实服 200 同 sha | — |
| B3b | 音频 | FAIL | 在场 23/44、独占 ≥0.20 21/44、触发时刻 0/44 | G06 FAIL |
| B5a | 音频 | PASS 1.5 | 4/4 配乐 lag/NCC 达线（lag −11.167/+22.167/+22.062/−35.625 ms；NCC .4828/.5747/.4527/.6207） | — |
| B5b | 音频 | FAIL | 能量解释 28.91%、下降 1.48 dB | G04 FAIL |
| B6 | 音频 | PASS 3.0 | 运行期无头探针 18/18；null sink 电子信号，非听感 | — |
| C1 | 行为 | FAIL 部分分 4.25926 | 73=65P/0F/8NA；主 54=46P/0F/8NA；补充 19/19 | G16 FAIL |
| C2 | 行为 | PASS 2.0 | 8 组脚本 179P/0F/1NA；capture 18 场景 × 2 变体 36 条，12 同 6 异（全为世界血条层，hpwin 预期） | G21 PASS |
| C3 | 行为 | PASS 3.0 | 主探针 113/113；ORDER 11/11；一次通过 | — |
| D1 | 性能 | PASS 3.280140 | N=5 trueDraw 7.551/7.379/7.264/7.308/7.235 ms 中位 7.308；余量分 0.820035（旧 0.822852） | G11 PASS |
| D2 | 性能 | PASS 1.0 | 每轮 6 个完整 6 s 窗最小 [360,360,360,360,360] ≥ 60 | — |
| D3 | 性能 | PASS 1.0 | activePaintRate [.9237,.9175,.9192,.9175,.9183] ≥ .50 | — |
| D4 | 性能 | PASS 5.0 | rAF p50 全 16.7 ms | G08 PASS |
| D5 | 性能 | PASS 1.0 | rAF p90 全 16.7 ms | G09 PASS |
| D7 | 验收 | FAIL 0 | 9/9 无控制台错误、无 fatal、输入 app 均为 2ec6dd0a；0/9 等于旧 golden（6ab53c21…）；8/9 轮 frame1200 截图逐字节相同（f87a3761…，3,106,930 B），第 4 轮不同（4465c7df…，停帧 1317 对其余 1318） | G12 FAIL |
| E1a | 验收 | PASS 4.0 | 9487/9487 顺序 seek：dataOk 9487、failed 0、gaps 0、drawObserved 9487、drawDelta 直方图 1:4652/2:3809/3:952/4:72/5:2；seek 均值 164.83 ms、p50 161.2 ms | G17 PASS |
| E6 | 验收 | PASS 0.5 | verify-hashes exit0：159 + 3476 条 0 坏 0 缺，3,635 条检查，uncovered 0 | G22 PASS |

其余 10 叶在当前默认上未重测，按严格口径维持 NOT_RUN 0（旧读数列在 boundary 作参考）：A2、B1、B4a、B4b、D6、E1b、E2、E3、E4、E5。

## 3. 发现与记录

1. v2.23 的计分证据全部在旧默认 0710984e 上；R50 晋升后默认变为 2ec6dd0a（app）与 a235339d（server，新增 hp-window-drops 白名单），严格口径下旧读数不能继续计分。R51 在新默认上重测全部原计分叶：绝大多读数与 v2.23 逐位相同，A1/A6/A7 的差异全部且仅由 R50 HP 血条受伤显示窗口重建带来（6 张对局帧截图像素变化），D1 余量分微降，D7 首次实测 FAIL 0，生成 v2.24。
2. `freshness` 已更新为当前默认 2ec6dd0a；`production_default` 指向 R50 晋升决定与回退方式（`?hpwin=legacy` / `?hpwin=off`）；`snapshots` 当前项 SHA 2ec6dd0a 与磁盘一致（matches_current）。
3. `integrity.changed_leaves` 为全部 33 叶（重测叶 measured/source/boundary 更新；未重测的 10 叶在 measured 前加「v2.24 严格口径：未在 2ec6dd0a 上重测」并保留旧读数，状态与分数不变）。`state_changes` = {D7: NOT_RUN→FAIL}，`score_changes` = {D1: 3.291408→3.280140}，权重与门槛未改（threshold_changes 空）。
4. `verify_v224.py` 同时核对原始结果：gates summary（C1/C2/C3 与原始结果、capture compare/diff）、perf 5 次运行、visual 判定（A1/A6/A7/A3/A4/A5）、tour E1a/E6、audio-rt 18 项、audio-b 三份复核与 public 哈希快照、D7 9 轮 summary 与 9 个 result 文件、源清单登记与哈希。
5. D7 实测细节：按 R26 同协议 9 轮各自全新 Chrome/服务器/profile 重跑；8 轮停帧 1318，第 4 轮 1317（唯一不同 sha 的一轮），均非旧 golden 6ab53c21…；边界已写明「不证新默认确定性，不证视觉/性能达门，也不证自然连续播放」，golden 是否重立交 Lead 决定。
6. 本轮门禁链留档：c1 共三次尝试——第 1 次在修复前 server a3062f4e 上跑（hpwin 表 404 静默降级），不计分；第 2 次因调试通道 WebSocket 中途关闭而在第 2 项中止（非页面断言失败），亦不计分；第 3 次在修复后 server a235339d 上跑通，73=65P/0F/8NA，为计分行。两次未计分记录归档在 results/archive-attempt1、archive-attempt2。

## 4. 边界与未完成项

- A1/A6/A7、B3b/B5b、C1、D7 为实测未达门槛（FAIL），阈值未改、未回滚、无拟合；B5b 为口径限制（参考为原版全混音）。
- A3 只覆盖 5 页（tab6 无参考图）；B2/B3a 是离线文件级证据；B5a 是参考录音与原版音乐文件的模型测量；B6 是空接收端电子信号——均非听感、非事件触发实播。
- E1b/E4 逐像素与连续播放、E2 音画全链、E3 听感签章、E5 参考审计、D6 真机/签章、A2 未在 2ec6dd0a 上测，记 NOT_RUN 0。
- R51 其他线记录在各自报告：audio-b 离线复核（B2/B3a/B5a/B5b/B3b 读数逐项同 R49）；其中仅边界、不改分的内容未计入。
- 逻辑验收台账 logic_consistency_r42/r44 未在本轮重算，原样保留。
- 本轮未改 public、未触碰 .git、未启动原版游戏/Capture Age。
