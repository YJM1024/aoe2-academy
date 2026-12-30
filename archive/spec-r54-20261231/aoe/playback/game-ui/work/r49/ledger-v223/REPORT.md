# R49 指标账本 v2.23 报告

日期：2026-12-29。工作目录：`playback/game-ui/work/r49/ledger-v223/`。账本与脚本位于 `playback/engine-spec/metrics/`。
默认已换代：`public/app.js` 由 c377afee（419,757 B）晋升为 **0710984e9dce0c5703478eaa67e9f3f78a562e2023ad2b6fee8c08f759fb0b0e（424,551 B，R48 speed-merge）**；css 868f40f1 / index 68584084 / server a3062f4e / ui-fonts 10f6f4ed / audio-music 7f28509e 等其余前端文件逐字节未变。

## 1. 结论

v2.23 严格口径：只计在当前默认 0710984e 上实测的证据。R49 在新默认上重测了 v2.22 全部原本计分的叶（以及方法学可达的零分叶），全部读数与旧默认 c377afee 逐位相同，唯一变化是性能 D1 的余量分由 3.286212 升到 3.291408。**严格加权证据指数 45.550668 → 显示 45.55/100（v2.22 为 45.545472，Δ +0.005196）**。该指数是证据强度加权和，不是完成度、不是通过率，本版仍不可签收。

- 硬门：9 PASS / 6 FAIL / 7 NOT_RUN（不变）。
- 叶：16 PASS / 6 FAIL / 11 NOT_RUN（不变）。
- 维度：画面 14.00/35（40.0%）；音频 6.50/25（26.0%）；状态与交互 9.25926/10；性能 11.291408/15；验收与覆盖 4.50/15。
- 权威检查：`verify_v223.py` 575 项独立一致性 + 原始证据 + 清单检查全部通过（0 失败），结果写入 `v223-consistency-audit.json`。
- 哈希清单：`verify-hashes.mjs` exit 0（evidence 159 + deliverables 3,475，0 坏 0 缺 0 未覆盖，coverage files 118,080），记录于 `v223-verify-hashes.log`。R48 晋升已刷新清单两份（app.js 行改为 0710984e）：SHA256SUMS 686c84d1…（16,276 B），deliverables-sha256.txt b7b33b6c…。
- 账本 sha256：`b97a23c1fcdda2cfff192f9ec472774d04b0422c32deab251fc07e872dbbe2d1`（`replica-metrics-v2.23.json`，813,617 B）。
- 父账本 `replica-metrics-v2.22.json` sha256：`48239beee266820487ac4426783fcedd2337c542ca7851e0b04dafe2cac7ec64`（未改动）。
- 脚本：`apply_r49_overlay_v223.py` f3b2369e…；`verify_v223.py` c0a93d5e…；`v223-consistency-audit.json` 7a345008…；`v223-verify-hashes.log` 5c10ad35…。

## 2. 新默认 0710984e 上重测的证据（R49）

| 叶 | 维度 | 状态 | 读数（与 v2.22 逐位相同，除 D1 注明） | 门禁 |
|---|---|---|---|---|
| A1 | 画面 | FAIL | world 均值 .608427、full .563877，0/18 ≥ .98 | G01 FAIL |
| A6 | 画面 | FAIL | HUD 并集 .430490，关键区 0/162 ≥ .95，均值 .470870 | G13 FAIL |
| A7 | 画面 | FAIL | 0/5 类 ≥ .95，像素确认四类均值 .421338 | G14 FAIL |
| A3 | 画面 | PASS 9.0 | 五页 .983648/.983301/.981707/.982355/.983715（均值 .982945），232/232 逐格一致，每页 9/9 关键区，anchor.eligible=true | G02 PASS |
| A4 | 画面 | PASS 2.0 | α SSIM .978426/.980782/.980535/.981605；hint_all .953245/.955241/.954147/.954841，4/4 | G03 PASS |
| A5 | 画面 | PASS 3.0 | kind 19/19、缺字 0、UIFonts draws 708 / glyphs 1646 | G15 PASS |
| B2 | 音频 | PASS 1.5 | 324/324 WEM 解码成功非静音、WAV/PCM sha 324/324 一致，4/4 BGM | — |
| B3a | 音频 | PASS 0.5 | 44/44 事件有候选、378 对、324 个 WAV 实服 200 同 sha | — |
| B3b | 音频 | FAIL | 在场 23/44、独占 ≥0.20 21/44、触发时刻 0/44 | G06 FAIL |
| B5a | 音频 | PASS 1.5 | 4/4 配乐 lag/NCC 达线（lag −11.167/+22.167/+22.062/−35.625 ms；NCC .4828/.5748/.4527/.6207） | — |
| B5b | 音频 | FAIL | 能量解释 28.91%、下降 1.48 dB | G04 FAIL |
| B6 | 音频 | PASS 3.0 | 运行期无头探针 18/18；null sink 电子信号，非听感 | — |
| C1 | 行为 | FAIL 部分分 4.25926 | 73=65P/0F/8NA；主 54=46P/0F/8NA；补充 19/19 | G16 FAIL |
| C2 | 行为 | PASS 2.0 | 8 组脚本 179P/0F/1NA；capture 18 场景 × 2 变体 36 条，cand==base sha 18/18 | G21 PASS |
| C3 | 行为 | PASS 3.0 | 主探针 113/113；ORDER 11/11；前两次 112/113 时序留档 | — |
| D1 | 性能 | PASS 3.291408 | N=5 trueDraw 7.169/7.139/7.215/7.206/7.148 ms 中位 7.169；余量分 0.822852（旧 3.286212 / 0.821553） | G11 PASS |
| D2 | 性能 | PASS 1.0 | 每轮 6 个完整 6 s 窗最小 [360,359,360,359,360] ≥ 60 | — |
| D3 | 性能 | PASS 1.0 | activePaintRate [.9213,.9199,.9204,.9195,.9195] ≥ .50 | — |
| D4 | 性能 | PASS 5.0 | rAF p50 全 16.7 ms | G08 PASS |
| D5 | 性能 | PASS 1.0 | rAF p90 全 16.7 ms | G09 PASS |
| E1a | 验收 | PASS 4.0 | 9487/9487 顺序 seek：dataOk 9487、failed 0、gaps 0、drawObserved 9487、drawDelta 直方图 1:4735/2:3789/3:881/4:80/5:2；seek 均值 161.2 ms | G17 PASS |
| E6 | 验收 | PASS 0.5 | verify-hashes exit0：159 + 3475 条 0 坏 0 缺，3634 条检查，uncovered 0 | G22 PASS |

其余叶在 0710984e 上未重测，按严格口径维持 NOT_RUN 0（旧读数列在 boundary 作参考）：A2、B1、B4a、B4b、D6、D7、E1b、E2、E3、E4、E5。

C3 时序说明：主探针前两次 112/113，唯一失败项 `minimap liveFollow.playbackBoxMoved`（12 s 播放采样窗口末相机平滑值 u=118.41/118.42，小地图视口框 bbox 停在 123 px，期望 124.53 在 2.5 px 容差内；第三次 u=118.72、bbox=124 通过；三次 judgeLegacy 均过、distinctCams≥3、相机与画面在动）。判为测试对 12 s 采样窗口的时序敏感，非功能回退；三次结果与日志已留档（work/r49/gates/logs/、results/）。

D1 注：R49 按 R44 同一协议、同一 bench.mjs 字节在 0710984e 上 N=5；中位由 7.233 降到 7.169 ms，余量分 +0.005196，仅此一项分数变化。

## 3. R49 其他线（只记录边界，不改分）

| 线 | 结论 | 对账本的影响 |
|---|---|---|
| fog-next | 可见度纹理是 16 位/像素（format 7，flags 0x17），不是 32 位 RGBA8；上传路径 0x1029618e0 → 0x103441268，bpp 表 0x1046177e8；哪两字节成为像素、通道序属设备虚函数实现，Mach-O 文本段读不到。无候选。 | 不产生可计分证据，不改分。 |
| audio-next2 | Wwise Meter 弹道状态机静态转写（上升 10 dB/attack 秒、8 槽历史、hold 拆分常量 1/9；9 个 Meter 共享集参数入 results/meter-ballistic-model.json）；Compressor/EQ/RoomVerb 参数块静态解析；候选 cand/audio-r49-meter.js 纯模块、默认关（?r49meter=1）、未接入 public，单测 16/16。 | 候选未进默认、不计分；不改分。 |

## 4. 发现与记录

1. v2.22 的计分证据全部在旧默认 c377afee 上；R48 晋升后默认变为 0710984e，严格口径下旧读数不能继续计分。R49 在新默认上重测全部原计分叶，读数与 v2.22 逐位相同（仅 D1 余量分微增），生成 v2.23。
2. `freshness` 已更新为当前默认 0710984e 并置 stats/w1/w5/w5reg 为当前；新增 `r49_hash_manifests`（清单哈希已随 R48 晋升刷新，较 v2.22 的 r46 记录不同，后者保留为历史）；`production_default` 指向 R48 晋升决定与回退方式。
3. `integrity.changed_leaves` 为全部 33 叶（重测叶 measured/source/boundary 更新；未重测的 11 叶只在 measured 前加「v2.23 严格口径：未在 0710984e 上重测」并保留旧读数，状态与分数不变）。`state_changes` 为空，`score_changes` 仅 D1。
4. `verify_v223.py` 同时核对原始结果：gates summary（C1/C2/C3 与原始结果）、perf 5 次运行、visual 判定（A1/A6/A7/A3/A4/A5 与 verification 状态链）、tour E1a/E6、audio-rt 18 项、audio-b 三份复核与 public 哈希快照、源清单登记与哈希。

## 5. 边界与未完成项

- A1/A6/A7、B3b/B5b 为实测未达门槛（FAIL），阈值未改、未回滚、无拟合；B5b 为口径限制（参考为原版全混音）。
- A3 只覆盖 5 页（tab6 无参考图）；B2/B3a 是离线文件级证据；B5a 是参考录音与原版音乐文件的模型测量；B6 是空接收端电子信号——均非听感、非事件触发实播。
- E1b/E4 逐像素与连续播放、E2 音画全链、E3 听感签章、E5 参考审计、D6 真机/签章、D7 golden、A2 未在 0710984e 上测，记 NOT_RUN 0。
- R49 默认关候选（audio-next2 Meter/FX）未进默认、不计分；逻辑验收台账 logic_consistency_r42/r44（351 条）未在本轮重算，原样保留。
- 本轮未改 public、未触碰 .git、未启动原版游戏/Capture Age。
