# R42-AUDIO 清理日志

工作目录：`playback/game-ui/work/r42/audio/`

- 开工自检（2026-12-28 07:34）：`r42/audio/` 初始为空；不新建浏览器 profile 缓存目录，复用既有 r30_lib 一次性 profile 并在结束后删除（若用到）。
- 截止目前：只新增本目录 scripts/ cand/ results/ logs/ 下的文件；未改动 public/ 与其他目录；无临时 profile、无缓存目录。
- 结束：见下方最终记录。
- 结束（2026-12-28 09:05）：清理 `scripts/__pycache__`；保留证据与结论（results/、cand/audio/voice 12 个候选 wav、cand/audio/voice-multi-candidates.json、scripts/、logs/）。中间解包文件在系统临时目录（/tmp/r42-sfx 的 banks.xml、base_sfx.bnk、/tmp/r42-base-sfx.bnk），不在 aoe 目录内，可按需删除。本目录未建浏览器 profile 或缓存目录。
