# R45 轮计划（Lead，2026-12-28 16:59）

当前正式默认（R44 终版）：app.js c377afee（419,757B）、index.html 68584084、app.css 868f40f1、colorcompose.js 3f190494、colorlight.js 8a22c920、audio-music.js 7f28509e、audio-game-music.js 82b0f20e、audio-volume.js 599f8baf、server.mjs a3062f4e。
指标 v2.20：严格指数 24.05/100；硬门 5 PASS / 1 FAIL(C1) / 16 NOT_RUN；叶 9 PASS / 1 FAIL / 23 NOT_RUN。
逻辑台账 R44：351 条 一致 93 / 部分 131 / 缺失 76 / 未证 40 / 仅开关 9 / 冲突 2（COL-01、TER-01 统一合成只在开关下）。

## 本轮方向（把画面维度 35 分从全 0 拉回可核对读数，并补可计分的逻辑缺口）
1. r45-stats：当前默认上重拍统计页 5 页（含 noquery 与带古典文明录像若可得），按 R29 同一口径重算 A3/A4/A5 与关键区；不得改 public，只读快照。
2. r45-ab：当前默认 18 帧锚点抓图与参考对照，按官方 measure_ssim.py BT.709 重算 A1/A6/A7 与 world/full/hud_union 读数。
3. r45-tour：当前默认 9,487 帧顺序遍历（E1a/E1b/E4），沿用 r29 tour 脚本并适配；低内存注意。
4. r45-hud-gap：继续追 HUD/菜单可实现的引擎规则缺口（HUD-F-08-10 命令面板开合、HUD-F-09-06 速度倍率表、HUD-F-08-04、HUD-F-07-03/05/07、HUD-F-03-02、MEN-18），有依据出候选，无依据记录边界。
5. r45-compose-rt：统一合成三项未证输入（写入端混合状态、阴影 meta 奇偶、出厂选项默认）运行期取证方案与执行；有依据才出候选，仍默认关。

## 通用要求
- 只读 public，不直接改 public；候选写各自 work/r45/<线>/cand/，交付 REPORT.md + SUMMARY-TO-LEAD.md + CLEANUP-LOG.md。
- 严禁拟合参数；无原版依据不做默认；未证项记录边界。
- 不碰 .git、不删工作区文件；临时浏览器 profile/缓存用完即清并记 CLEANUP-LOG。
- Chrome 串行互斥：work/r45/.chrome-lock（mkdir 抢占），起跑前等空闲内存（MIN_FREE 1700 可用则用，低则至少 200MB），不要用 caffeinate。一个时刻只有一个线在跑 Chrome。
- 回报须给出：改哪条规则（编号）、依据、自测结果、开关/回退、性能与内存影响、是否建议并默认。
