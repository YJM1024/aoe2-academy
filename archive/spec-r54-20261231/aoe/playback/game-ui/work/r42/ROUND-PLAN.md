# R42 轮计划（Lead，2026-12-28 07:33）

当前正式默认：public app.js d5f8f71f / colorlight.js 8a22c920 / index.html ecaba693 / app.css 868f40f1。
逻辑台账：work/r41/audit-rebase/（一致 91、部分 130、缺失 79、冲突 2、未证 40、仅开关 9）。

## 本轮方向
1. r42-compose：COL-01/TER-01 统一全屏合成（WebGL 统一着色：地形色缓冲+属性缓冲+光照贴图，场景色+阴影+雾+晕影+五步后处理同段按引擎次序列出），先做可验证候选（?compose=1 或默认候选快照），未证输入保持 0 或不启用。
2. r42-sprites：SP-17/19/21/31 收口——tint/颜色校正/damage 三通道权重、meta 奇偶阴影、硬切扩 lite/回退。
3. r42-audio：MUS-17（Exp1 内点先证后算）、MUS-20（sound/voice/narrator 总线图）、VOI-04（3 条 multi_source_unresolved）。
4. r42-controls：CTL-07 5×3 网格接入绘制、CTL-11 状态机接渲染、CTL-10/HUD-F-02-03 资源条与 Workers 数据来源（MIR）取证；无数据只接状态不造数。
5. r42-hud：其余 HUD 残留（HUD-F-09 提示原文与速度倍率、HUD-F-08-10 开合行为、HUD-F-10-03 皮肤、MEN-18 时间表页、玩家/统计记录行 HUD-F-07-03/05/07、HUD-F-08-04 锚点）。
6. r42-terrain：COL-05/06/10、TER-09/10/12/13/16 取证与实现（混合纹理红通道、边缘、高度插值、mip/相位）。

## 通用要求
- 只读 public，不直接改 public；候选写各自 work/r42/<线>/cand/，REPORT.md + SUMMARY-TO-LEAD.md + CLEANUP-LOG.md。
- 严禁拟合参数；无原版依据不做默认；未证项记录边界。
- 不碰 .git、不删工作区文件；临时浏览器 profile/缓存用完即清并记 CLEANUP-LOG。
- 有候选必须给出：改哪条规则（编号）、依据（引擎/资源/规范行）、自测结果、开关/回退、性能与内存影响、是否建议并默认。
- 交付先定默认候选快照，再由 r42-merge 合并晋升与门禁。
