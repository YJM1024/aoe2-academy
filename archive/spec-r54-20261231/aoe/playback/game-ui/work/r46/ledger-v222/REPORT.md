# R46 指标账本 v2.22 报告

日期：2026-12-28。工作目录：`playback/game-ui/work/r46/ledger-v222/`。账本与脚本位于 `playback/engine-spec/metrics/`。
默认未变：`app.js` c377afee（419,757 B）；R46 只读取证，未改 `public/`，未触碰 `.git`，未启动 Chrome。

## 1. 结论

v2.22 在终版默认 c377afee 上登记 R46 唯一新增可计分证据——A3 锚点资格已证：**严格加权证据指数 45.55/100（v2.21 为 36.55，+9.00）**。该指数是「已有多少经实测的证据」的加权和，不是完成度、不是通过率，本版仍不可签收。

- 硬门：9 PASS / 6 FAIL / 7 NOT_RUN（v2.21：8 / 6 / 8）。
- 叶：16 PASS / 6 FAIL / 11 NOT_RUN（v2.21：15 / 6 / 12）。
- 维度：画面 14.00/35（40.0%）；音频 6.50/25（26.0%）；状态与交互 9.26/10；性能 11.29/15；验收与覆盖 4.50/15。
- 权威检查：`verify_v222.py` 506 项独立一致性检查全部通过（0 失败），结果写入 `v222-consistency-audit.json`。
- 哈希清单：`verify-hashes.mjs` exit 0（evidence 159 条 + deliverables 3,475 条，0 坏 0 缺 0 未覆盖；清单未变），记录于 `v222-verify-hashes.log`；账本 sources 新增文件不加入 deliverables-sha256。
- 账本 sha256：`48239beee266820487ac4426783fcedd2337c542ca7851e0b04dafe2cac7ec64`（`replica-metrics-v2.22.json`，666,894 B）。
- 父账本 `replica-metrics-v2.21.json` sha256：`33cb0fa7fbf6756736a92f2c6e25e24d5e467b1142aafdcd8fbb0071b791b6d6`，未改动。

## 2. 本轮变化（均基于 c377afee 实测）

| 叶 | v2.21 | v2.22 | 得分 | 依据 |
|---|---|---|---|---|
| A3 终局统计 5 页 | NOT_RUN | PASS | +9.0 | R46 a3-anchor：五页在默认 c377afee 无参数路径重拍（/ → seekFrame(9486) → 终局提示 → 返回地图 → 统计 → 逐标签真实点击），每页 frame=9486、timeMs=773272、frameCount=9487；整屏 SSIM 0.983648 / 0.983301 / 0.981707 / 0.982355 / 0.983715（均值 0.982945，均 ≥ 0.98），每页 9/9 关键 HUD 区 ≥ 0.95（最低 world_timer 0.973109）；逐格对账 232/232 一致（40/40 + 48/48×4），星级/标记/队伍/姓名一致，科技页研究% 8 行 59/72/70/73/25/38/56/55；verdict A3.all_pass=true、n_meet_numeric=5、ratio=1.0、每页 anchor.eligible=true / valid=true / status=valid_same_state_anchor_metrics_pass；verification ok=true、issues=[]；官方 measure_ssim.py sha256 653d2e1f… |

A3 各页读数：

| 页 | 整屏 SSIM | MAE_RGB | 最低关键区（world_timer） | 逐格 | anchor.eligible |
|---|---|---|---|---|---|
| 得分 | 0.983648 | 1.531277 | 0.973294 | 40/40 | true |
| 军事 | 0.983301 | 1.548444 | 0.973294 | 48/48 | true |
| 经济 | 0.981707 | 1.665973 | 0.973255 | 48/48 | true |
| 科技 | 0.982355 | 1.621917 | 0.973109 | 48/48 + 研究% 8 行一致 | true |
| 社会 | 0.983715 | 1.514472 | 0.973273 | 48/48 | true |

未变：画面维度原 A4 PASS 2.0、A5 PASS 3.0 计入，A1/A6/A7 仍实测 FAIL 0；音频 B6 3.0 + B2 1.5 + B3a 0.5 + B5a 1.5、B3b/B5b FAIL 0、B1/B4a/B4b NOT_RUN 0；C1 FAIL 部分分 4.25926、C2 PASS 2.0、C3 PASS 3.0；D1–D5 PASS（11.286212）；E1a PASS 4.0、E6 PASS 0.5；E1b/E2/E3/E4/E5/D6/D7/A2 仍 NOT_RUN 0。权重、公式、33 叶 / 22 硬门结构、门槛文字、阈值均未改。

## 3. R46 其他线（只更新 boundary/note，不改分）

| 线 | 结论 | 对账本的影响 |
|---|---|---|
| bgm-mix | B5b 维持 FAIL 0。参考录像为原版一次正常回放的系统输出全混音（配乐+音效+环境+界面+语音）；单条配乐文件解释能量 28.91%、下降 1.48 dB；每窗自由取增益的能量解释上限 30.38%；高相关窗（NCC≥0.65）配乐电平 B −6.09 / C −5.23 / D −6.98 dB 与现有实现量级一致。 | B5b boundary：失分为口径限制，缺配乐隔离参考或全混音解释模型；不改阈值、不改分。已知缺失规则（旁白总线闪避 −15 dB / 500 ms、Wwise Meter 参数驱动音量曲线、音效/界面总线静态增益与 Compressor FX）写入 need_refresh / needs_followup 的声音规范后续队列。 |
| audio-default | B1 维持 NOT_RUN 0（口径问题：门槛要求默认路径播 324 个局内候选，实测默认路径播的是界面/通知语音 5 事件 24 次，与 324 候选无交集）；B3b 维持 FAIL（触发时刻 0/44，SFX-30 实体入口 0x1034ce5a4 无调用者）；B4a 维持 NOT_RUN 0（默认只播 map 单段）。 | B1/B3b/B4a boundary 更新；不改分。 |
| world-gap | COL-12 抗锯齿后处理按原版着色器 96 条指令还原，候选 ?aa=1（需 ?compose=1）默认关；18 帧 A/B 世界区 SSIM 0.639612→0.637760（略降），仅改动像素误差 18/18 帧下降；未进默认，A1/A6/A7 未重测。 | A1/A6/A7 boundary 追加「R46 有默认关候选未进默认，未重测」；不改分。 |
| fx-rules | 血条受伤显示窗口跳转后状态重建有完整引擎依据，候选 ?hpwin=rebuild 默认关；A/B 血条命中 27/40→35/40、漏画 13→5、多画 38→18，但血条区 SSIM 0.2065→0.1989 未升；A7 未重测。 | A6/A7 boundary 追加候选记录；不改分。 |
| hud-residual | HUD-F-09-06 速度倍率引擎依据闭合（按钮写索引 0/1/2/3，分派 0x1032bff5c → 0.5/1/4/8，FASTREPLAY 选项字节 0x105601de1 非 0 时 3→16.0）；候选 ?speedmap=1 默认关，仅函数级自测；A7 未重测。 | A7 boundary 追加候选记录；不改分。 |

逻辑台账 `logic_consistency_r42` / `logic_consistency_r44`（351 条）本轮无默认改动，原样保留，未重算。

## 4. 发现并修正的不一致

1. **A3 历史判定过时**：v2.21 因锚点资格未证记 NOT_RUN 0（数值门 5/5）；R46 补齐同录像、同真实帧、同可见状态与 232/232 逐格对账后按门槛重评 PASS 9.0（ratio 1.0）。R45 账本两处历史表述已过时（科技页研究%列存在且 8/8；逐格对账已完成），已在 A3 boundary 注明。
2. **指数学分字段遗留**：v2.21 的 `index.fidelity_credit` 仍为 v2.19 遗留值 11.785239，与 `engineering_credit=0.0`、指数 36.545472 不一致；v2.22 同步为 45.545472，并记入 `audit_corrections.v222`。
3. **gates 镜像**：v2.21 各门均正确镜像对应叶；v2.22 因 A3 叶改判，已把 G02 的 state/measured 重镜像为 PASS / 新实测值，其余门逐字段核对无差异。
4. **method/revisions 过时**：v2.21 的 `method.version_note`、`method.reading` 仍写 v2.19 口径，`revisions` 表无 v2.22 行；v2.22 已更新为当前默认口径并追加 v2.22 行。

## 5. 边界与未完成项

- A1/A6/A7、B3b/B5b 为实测未达门槛（FAIL），如实记录，阈值未改、未回滚、无拟合；B5b 为口径限制（见 §3）。
- A3 只覆盖 5 页（tab6 时间表无参考图，未纳入）；统计页上关键 HUD 九区读数只作参考；未测 `?statfit=1` 等非默认开关；仅 headless Chrome，未启动原版游戏 / Capture Age。
- R46 三个默认关候选（?aa=1 需 ?compose=1、?hpwin=rebuild、?speedmap=1）未进默认、不计分，进入精确对比阶段复评。
- B2/B3a 是离线文件级证据；B5a 是参考录音与原版音乐文件的波形/模型测量；B6 是空接收端电子信号——均非听感、非事件触发实播。
- E1a 仅证顺序 seek 的装载/数据/绘制活性，不等于逐像素（E4）或自然连续播放（E1b）。
- 未测：E1b、E2、E3、E4、E5、D6、D7、B1、B4a、B4b、A2；B1/B4a/B4b 的阈值对象与默认实现不同层。
- 听感未签章，全部硬门未全过，不可签收。

## 6. 文件

- `playback/engine-spec/metrics/apply_r46_overlay_v222.py`（以 v2.21 为不可变父账本生成 v2.22；权重/公式/33 叶/22 门/阈值未改；sha256 `64723ce03aecf18162eae62c9206c06ff1872b4cf7a866517c52ca189c294d56`）
- `playback/engine-spec/metrics/replica-metrics-v2.22.json`（sha256 `48239beee266820487ac4426783fcedd2337c542ca7851e0b04dafe2cac7ec64`，666,894 B）
- `playback/engine-spec/metrics/verify_v222.py`（sha256 `b0aa8eeac0a7ee8f40729caabb8aea7656e1a4c1a536049e68e69f82e4b28389`）、`v222-consistency-audit.json`（506/506 通过）
- `playback/engine-spec/metrics/v222-verify-hashes.log`（exit 0；清单未变）
- 本报告
- 数据源：`work/r46/a3-anchor/`、`work/r46/bgm-mix/`、`work/r46/audio-default/`、`work/r46/world-gap/`、`work/r46/fx-rules/`、`work/r46/hud-residual/`（均在 `sources` 登记并钉 sha256）
