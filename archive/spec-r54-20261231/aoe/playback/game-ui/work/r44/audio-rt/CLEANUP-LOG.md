# R44-audio-rt 清理记录

## 2026-12-28 · r44-audio-rt 收尾清理

- 目录 `work/r44/audio-rt/`：
  - `tmp/`：三次运行（probe/tap-test、v2、v3 两跑）的无头 Chrome 用户配置与缓存均由探针 `close()` 在运行结束时删除（`fs.rmSync(profileDir, {recursive:true, force:true})`）；收尾时 `tmp/` 为空目录（0 B），Chrome 互斥锁 `.chrome-lock` 已释放（目录不存在），`ps` 检查无本线残留 Chrome 进程。
  - `results/r44rt-cand-progress.json` 为候选分块进度留痕（192 KB），保留作可追溯证据；`results/r44rt-runtime.json`（v2 超时留痕）、`results/r44rt-runtime-v3-first.json`（v3 首跑两处探针缺陷留痕）保留作缺陷记录，不删。
  - 保留：`REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`、`scripts/`（探针与库、时钟探针、tap 测试）、`results/`（正式 JSON 450 KB 与留痕）、`logs/`（运行日志与 Chrome stderr）。
  - 无 `/tmp` 下本线临时文件；未改动 `public/`，未 git 提交，未启动原版游戏。
- 估算回收：无需删除的残留（`tmp/` 已空，0 B）；各次 Chrome profile 已随运行清理，累计约几百 MB 量级的 profile/cache 未落盘保留。

## 2026-12-28 16:42 · 终版默认复跑清理

- `work/r44/audio-rt/tmp/runtime-v4-*`（无头 Chrome 配置与缓存）已由探针 close 删除，收尾 `tmp/` 为 0 B；`work/r44/.chrome-lock` 已释放；无残留 Chrome 进程与失败请求。保留 `results/r44rt-runtime-v4.json`、`results/r44rt-v4-default-hashes-before.json`、`logs/r44rt-runtime-v4.*`、`scripts/rt_probe_v4.mjs`。未改 public、未 git、未启动游戏。
