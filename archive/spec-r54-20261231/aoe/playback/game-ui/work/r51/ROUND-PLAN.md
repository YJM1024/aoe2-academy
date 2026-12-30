# R51 轮：新默认 2ec6dd0a 全量证据重测（严格口径，账本 v2.24）

当前默认 playback/game-ui/public/app.js = 2ec6dd0a45c6f46efce2738a34ef2a70442e316843b036cfb33942cfd224449d（426,255 B，R50 hpwin-merge：受伤显示窗口重建默认开，回退 ?hpwin=legacy / ?hpwin=off）；public/hp-window-drops.json = 518f32e5…（1,739,994 B，47,193 实体 / 88,444 条）；css 868f40f1、index 68584084、server a3062f4e 未变。

口径：只计在新默认 2ec6dd0a 上实测的证据（AGENTS §9）。复用 R49 的脚本与口径（读数应逐项相同或仅由 HP 血条窗口变化带来 A7 HP 子项变化）；不改阈值、不改权重、不拟合、不改 public。
Chrome 串行锁：work/r51/.chrome-lock（mkdir 互斥，retry 4s、等待上限 60 分钟；起跑前看内存 free≥1700MB；headless 1920×1080 dpr1）。队列：visual / gates / audio-rt / perf / tour（建议顺序 visual → gates → audio-rt → perf → tour；各线每步用完即释放锁并在日志写起止时间）。
每线产物：work/r51/<线>/{REPORT.md,SUMMARY-TO-LEAD.md,CLEANUP-LOG.md,results,logs,scripts,shots}；清理临时 profile/缓存并追加 work/CLEANUP-LOG.md；不得改 public、.git、PROJECT-STATUS.md、metrics 账本（账本由 Lead 写 v2.24）。
