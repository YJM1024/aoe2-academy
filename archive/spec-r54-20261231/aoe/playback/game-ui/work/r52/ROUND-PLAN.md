# R52 轮：逻辑台账重基 + 血条数据修正候选 + 音频/世界静态推进 + Windows 运行期取证可行性

当前默认 playback/game-ui/public/app.js = 2ec6dd0a45c6f46efce2738a34ef2a70442e316843b036cfb33942cfd224449d（426,255 B，R50 hpwin 默认开）；css 868f40f1、index 68584084、server a235339d。账本 v2.24（45.54/100，不可签收）。

口径：以原版引擎为唯一标准；无依据不拟合、不猜参；不删文件、不提交 git、只写本工作区；产线各自 work/r52/<线>/，Lead 管 public 晋升与账本。

线路（均显式 provider openrouter-deepseek / model @preset/dsh-deepseek-v41-flash-auto / high）：
1. r52-audit-rebase：把 R44 逻辑一致性台账（351 条，基线 494cd0d5）重基到当前默认 2ec6dd0a，逐条重核状态（只读）。
2. r52-hpraw：血条几何数据侧修正（server.mjs compactRow 血量 0.1 取整）——候选放本线目录，不改 public，静态+小样本验证。
3. r52-audio-mix：承接 R49 audio-next2（仪表弹道离线模型、DSP 参数块）继续静态取证，找可落地的下一段。
4. r52-world-next：世界画面/可见度/合成未证项静态取证，能闭合才出默认关候选。
5. r52-winrt：Windows 主机 SSH 现已可达（Session 1 有 explorer，本机 SSH 落 Session 0），只读探查能否在其交互桌面启动原版游戏并取运行期值（血条投影、雾弱度上传、合成混合状态）；只写工作区，不装系统软件。

Chrome 串行锁：work/r52/.chrome-lock（mkdir 互斥）；重任务串行，起跑前看内存 free≥1700MB。目前只有 hpraw 可能需要浏览器（如需）。
