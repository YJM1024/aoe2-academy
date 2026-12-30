# R47 轮计划（Lead，2026-12-28 20:18）

当前正式默认：app.js c377afee（419,757B）等（R44 终版，R45/R46 未改）。指标 v2.22 指数 45.55/100；硬门 9 PASS/6 FAIL/7 NOT_RUN；叶 16 PASS/6 FAIL/11 NOT_RUN。逻辑台账 R44：351 条 一致 93/部分 131/缺失 76/未证 40/仅开关 9/冲突 2。

## 方向
1. r47-speedmap-gate：?speedmap=1 候选（work/r46/hud-residual/cand/speedmap/，HUD-F-09-06 四档 0.5/1/4/8 倍率）页面级自测与回归门：默认 URL 行为不变、启用后四个速度按钮实际生效与画面节奏、结束提示/进度行为、与基线截图对照、性能与异常；给出是否可并默认的建议（候选不改 public）。
2. r47-aa-alpha：COL-12 抗锯齿的输入透明度语义（场景缓冲 alpha 与布尔覆盖度是否等价）取证并修正 ?aa=1 候选（work/r46/world-gap/cand/），18 帧复评。
3. r47-audio-mixrules：按 R46 bgm-mix 已证的三条缺失混音规则（旁白总线 930427193 对音乐/音效/界面闪避 −15 dB、淡出/淡入 500 ms InvSCurve；7 个 Wwise Meter 参数驱动音量曲线；音效/界面总线静态增益与 Compressor FX）做候选实现（默认关），用 headless 探针或离线模型自测。
4. r47-hud-next：界面残留缺口继续：HUD-F-08-10 命令面板坐标语义（xopen=2404/xclosed=1178/xclip=560 相对原点与裁剪）或 HUD-F-07 玩家列表公式；有完整依据出候选。
5. r47-world-next：世界画面 A1 差距：在 v2.22 基线上分解剩余差距，对统一合成中已有依据的下一段（COL-05 阴影权重/COL-06 场景 alpha/雾/晕影等）取证或出候选。
6. r47-tour-e1b：自然连续播放全片验收口径（E1b）：设计并执行可复核的默认路径自然连续播放（从 0 到 9487 真实时间播放）与抽样像素检查，产出 e1b 证据（不改阈值口径，如实报告）。

## 通用要求
- 只读 public，不直接改 public；候选写 work/r47/<线>/cand/，默认关。严禁拟合参数；无原版依据不做默认；未证项记录边界。
- 不碰 .git；不删工作区文件（临时 profile/缓存用完即清并记 CLEANUP-LOG）；不写 PROJECT-STATUS.md 与 metrics 账本（由 Lead/账本线处理）。
- Chrome 串行互斥：work/r47/.chrome-lock（mkdir 抢占）；headless only（桌面已锁）；起跑前看内存，MIN_FREE 1700 可用则用。
- 交付 REPORT.md + SUMMARY-TO-LEAD.md + CLEANUP-LOG.md；写明：改哪条规则、依据、自测结果、开关/回退、性能与内存影响、是否建议默认。
- 时间盒：约 60–75 分钟；先落盘再完善。
