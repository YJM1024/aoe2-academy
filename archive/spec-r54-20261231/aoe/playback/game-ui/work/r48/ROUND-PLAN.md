# R48 轮计划（Lead，2026-12-28 22:30）

状态：public/app.js c377afee（419,757B）未变；v2.22 账本指数 45.55/100。R47 结果见 work/r47/REPORT.md 与 PROJECT-STATUS.md R47 段。

## 方向
1. r48-speed-merge：把已成立的两项速度改进并入默认候选：?speedmap=1（R46/R47 四档倍率 0.5/1/4/8 按原版按钮映射）+ ?fastcatch=1（R47 高倍速显示/数据帧错位修复；候选 work/r47/highspeed-fix/cand/app.js 已含两者）。在 work/r48/speed-merge/ 生成默认开启的候选 app.js（public 不改先），跑页面门禁：默认 URL 倍率按钮实生效、非法倍率拒收、1× 五场景截图与 c377afee 逐字节相同、>1× 显示与数据帧一致（高倍速 SSIM 回归）、生命周期（暂停/继续/切倍速/寻址/末帧/重播）、?oldsb=1 等恢复开关仍可用、无异常/失败请求、内存与性能读数。复用 work/r44/gate-final/scripts 的门禁脚本（probe_merge_flags.mjs 中「默认拒绝 2×」等旧断言按新默认更新并在报告中列出）。另把 ?speedmap=1&fastcatch=1 路径与「新默认」对照，证明新旧候选仅开关差异。
2. r48-e1b-align：按 Lead 判定设计 E1b 的逐像素回归方法：自然播放→暂停态与 seek 到同一真实帧逐字节/像素对照；在默认上抽样若干锚点（起、中、末）执行，并做整屏/关键区 SSIM 统计口径记录；只读，不改 public、不改阈值；判断 E1b 是否可判 PASS 或仍 NOT_RUN，并说明依据缺口（参考源、听感等）。
3. r48-hud-next2：接 r47-hud-next（work/r47/hud-next/REPORT.md 第 12 行建议）：从 0x103554188 的 x19 对象虚表追 [+0x464] 记录类型与 +0x38 是否 xoffset，并继续 HUD-F-08-10 命令面板后续规则或 HUD-F-07 玩家列表公式；有完整依据才出候选（默认关）。
4. r48-world-next2：接 r47-fog-weakness（work/r47/fog-weakness/REPORT.md §4）：静态路线追「已探索未可见压暗」：attr.x 可见度 R 曲线 → 调色表/输出像素（对象 +0xec 表步长 0xc、颜色 +0x18/+0x1c/+0x20）如何进入合成；若能由静态依据得到运行时 w 或可见度取值，出候选 ?fog=1（默认关）并 18 帧 A/B；不能则如实写缺什么运行期取证。严禁猜参。
5. r48-audio-next：接 r47-audio-mixrules 未证三项：Meter 运行期电平的 BallisticParams 平滑、Compressor/EQ/RoomVerb FX、旁白/闪避触发来源（duck 触发条件）——从原版 Wwise bank 与程序静态取证能闭合哪一段就闭合，候选默认关、单测/集成自测。

## 通用要求
- 只读 public，不直接改 public；候选写 work/r48/<线>/cand/。严禁拟合；无原版依据不进默认；未证写边界。
- 不碰 .git；不删工作区文件（一次性临时 profile/缓存用完即清并记 CLEANUP-LOG）；不写 PROJECT-STATUS.md 与 metrics 账本（由 Lead/账本线处理）。
- headless Chrome only（桌面已锁）；Chrome 串行互斥：自建锁目录 work/r48/.chrome-lock（mkdir 抢占，用完 rmdir，不要用 r47 的锁）。起跑前看内存。
- 交付 REPORT.md + SUMMARY-TO-LEAD.md + CLEANUP-LOG.md；写明改哪条规则、依据、自测、开关/回退、性能与内存、是否建议默认。
- 时间盒约 50 分钟；先落盘再完善。
