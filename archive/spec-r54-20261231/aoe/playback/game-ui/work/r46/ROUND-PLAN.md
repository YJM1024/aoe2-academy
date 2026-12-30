# R46 轮计划（Lead，2026-12-28 18:56）

当前正式默认（R44 终版，R45 未改动）：app.js c377afee（419,757B）、index.html 68584084、app.css 868f40f1、colorcompose.js 3f190494、colorlight.js 8a22c920、audio-music.js 7f28509e、audio-game-music.js 82b0f20e、audio-volume.js 599f8baf、server.mjs a3062f4e。
指标 v2.21：严格加权指数 36.55/100；硬门 8 PASS / 6 FAIL / 8 NOT_RUN；叶 15 PASS / 6 FAIL / 12 NOT_RUN。
逻辑台账 R44：351 条 一致 93 / 部分 131 / 缺失 76 / 未证 40 / 仅开关 9 / 冲突 2（COL-01、TER-01 统一合成只在开关下）。

## 本轮方向

1. r46-a3-anchor：A3 锚点资格补证。当前默认上重拍统计页 5 页，记录真实帧号与 Frame.time（frame 9486、timeMs 773272、statsSummary.open、time 00:12:53、8 名玩家、当前标签），与参考转录逐格对账（得分 40/40、军事/经济/社会各 48/48、科技页研究百分比列 8 行），consoleErrors 空、截图哈希自洽；产出机器可读资格裁定。若资格成立，A3 可从 NOT_RUN 0 转 PASS 9.0。
2. r46-world-gap：世界画面 A1 差距按引擎规则继续分解：在 v2.21 基线（world ROI SSIM 均值 0.608427）上，对照引擎着色程序与当前实现，找出仍缺的规则段（光照/阴影/雾/后处理/地形混合等），有完整引擎依据且可离线实现的出候选（默认关，cand/），其余记录边界。
3. r46-fx-rules：动态层 A7 缺口（肺泡/火焰/烟尘/HP 条/选中轮廓/范围条）：按 FX-03/06、SP-13/18/27-29、OV-07/09 等缺失项取证，有依据且可离线实现的出候选，其余记录边界。
4. r46-hud-residual：界面残留缺口：HUD-F-02-03 Workers/Idle 计数、HUD-F-03-02 观战图标、HUD-F-08-04 四张统计表、HUD-F-07-03/05/07 玩家列表公式、HUD-F-08-10 面板坐标语义、HUD-F-09-06 速度倍率表等，逐项取证，有依据出候选。
5. r46-audio-default：音频默认路径缺口：B1 实时音效非静音、B3b 事件触发时刻、B4a 实时配乐四首。查清默认路径接线现状与引擎触发规则，有依据的接线/播放规则出候选，headless 运行期探针实测（需 Chrome）。
6. r46-bgm-mix：B5b 配乐混音能量解释度（现 28.91%、下降 1.48 dB，门槛 ≥50% 且 ≥3 dB）按引擎总线/效果规则继续查，找可验证的缺口，不改拟合参数。

## 通用要求
- 只读 public，不直接改 public；候选写各自 work/r46/<线>/cand/，交付 REPORT.md + SUMMARY-TO-LEAD.md + CLEANUP-LOG.md。
- 严禁拟合参数；无原版依据不做默认；未证项记录边界。结论必须能追到引擎函数/字段/资源。
- 不碰 .git、不删工作区文件；临时浏览器 profile/缓存用完即清并记 CLEANUP-LOG。
- Chrome 串行互斥：work/r46/.chrome-lock（mkdir 抢占），起跑前等空闲内存（MIN_FREE 1700 可用则用），不要用 caffeinate。当前桌面会话已锁（sessionLocked=true），不能启动原版游戏或 headed Chrome；只用 headless。
- 汇报须给出：改哪条规则（编号）、依据、自测结果、开关/回退、性能与内存影响、是否建议并默认。
- 不写 PROJECT-STATUS.md、不写 engine-spec/metrics 账本（由 Lead 与账本线处理）。
