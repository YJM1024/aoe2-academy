# R44 轮计划（Lead，2026-12-28 11:52）

当前正式默认（11:46 记录）：app.js 494cd0d5、index.html 68584084、colorcompose.js 3f190494、colorlight.js 8a22c920、app.css 868f40f1、audio-music.js 7f28509e、audio-game-music.js 82b0f20e、audio-volume.js 599f8baf、server.mjs a3062f4e。
指标：v2.19 严格指数 11.79/100；硬门 4 PASS / 18 NOT_RUN；叶 6 PASS / 27 NOT_RUN。
逻辑台账（R41 基线 + R42/R43 改动记录）：一致 91、部分 130、缺失 79、未证 40、仅开关 9、冲突 2（COL-01/TER-01 统一合成）。

## 本轮方向（以把可计分证据从 0 拉回为主）
1. r44-c3：在当前默认重跑 C3 统一交互状态探针（R29 为 74/74），产出新结果 JSON。
2. r44-run29：在当前默认重跑 run29 旧行为清单（R29 run6 为 56/69 且 0 FAIL），适配 R42/R43 后给出正式结果。
3. r44-audit-rebase：产出 R42/R43 后逐条逻辑验收报告（351 条重基到当前默认），修正 R42 台账中已过时的判断（SP-17/COL-22 等）。
4. r44-compose：统一合成 COL-01/TER-01 继续——针对 R42b 三项未证输入（场景写入端混合状态、阴影 meta 写入端与奇偶、出厂选项默认）从原版程序/资源取证；能证则接入并默认（附门禁），不能证则如实记录。
5. r44-sprites：SP-17/19/31 未接部分——tint/颜色校正/damage 三通道权重与 meta 奇偶丢弃所需的数据来源取证（g_SceneRGBTexture、damage 缓冲、ShadowStrength），有依据则实现候选。
6. r44-audio-rt：音频 B 类缺口——实时非静音、事件对拍、实时 BGM 的运行期证据采集方案与首轮实测（R43 已接入音量曲线，需运行期证据才可计分）。
7. r44-ledger-v220：收齐本轮证据后重算 v2.20 账本。

## 通用要求
- 只读 public，不直接改 public；候选写各自 work/r44/<线>/cand/，交付 REPORT.md + SUMMARY-TO-LEAD.md + CLEANUP-LOG.md。
- 严禁拟合参数；无原版依据不做默认；未证项记录边界。
- 不碰 .git、不删工作区文件；临时浏览器 profile/缓存用完即清并记 CLEANUP-LOG。
- Chrome 必须串行占用（低内存会杀浏览器；MIN_FREE 用 1700）；不要用 caffeinate。
- 回报须给出：改哪条规则（编号）、依据、自测结果、开关/回退、性能与内存影响、是否建议并默认。

## 已派发（11:51）
r44-c3（C3 重跑）、r44-audit-rebase（逻辑台账重基）、r44-compose（统一合成三项未证取证）、r44-audio-rt（音频运行期证据首轮）、r44-sprites（精灵未接项取证）。Chrome 互斥锁：work/r44/.chrome-lock。
