# task-16 集成说明：研究候选 → 客户端最终冻结

- 研究日期/候选：`research/go-launch/`（README、EVIDENCE-INDEX、evidence/dynamic-auto-smoke、bin/gocade-candidate-purego.exe `1cc320b0…`）。本目录证据保持为研究记录。
- 集成方式：把 `integration/overlay/` 的 `cmd/gocade/main.go`、`internal/session/session.go`、`internal/engine/engine.go`、`internal/winproc/*` 合入 `client/`；在 client 内完成 task-16 修复（verify/auto_launch.go：preflight_strict 的 attach/launch/restart 生命周期校验；oracle 仅对 resolved_mode=launch 允许首条 currentscreenstate 晚于 PLAYING）、CLI 默认 `--start-timeout 90s` 与 `--engine launch` 在已有引擎时明确拒绝、Low 完整性快速失败提示、帮助/文档。
- 最终冻结：`client/bin/gocade.exe` SHA-256 `fbd2290502b815673f1ee81ce4e1f53d8e71bc86fbe69684d39770eab78a1cee`（20,521,472 B，mtime 2026-12-17T13:45:32.814Z，冻结 `13:47:13Z`）；同字节副本 `research/go-launch/bin/gocade-task16.exe`、`capture-go/task16-work/gocade-task16-frozen.exe`、`%TEMP%\gocade-task16\gocade.exe`、`C:\Users\YJM1024\AppData\Local\Programs\gocade\gocade.exe`。
- 研究候选 `gocade-candidate-purego.exe`（`1cc320b0…`）不是发布版本；其 `dynamic-auto-smoke` 采集被保留为验证“冷启动首条 currentscreenstate 晚 6.67 s”的回归输入（冻结二进制 verify 59/0/0/5na）。
- Low/Medium：工作区 Low 标签无法启动 Medium Steam；必须运行普通目录副本。详见 `client/TASK16-REMEDIATION.md` §3 与 `client/EVIDENCE-INDEX.md` task-16 段。
- 证据：`capture-go/task16-evidence/`；历史边界：`capture-go/HISTORICAL-EVIDENCE.md`（task-16 之前证据为历史；候选 65321a36 的 pre-freeze 采集在 `E:\dsh_home\trash\pending-delete\task16-prefreeze-65321a36\`）。
