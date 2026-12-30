# R51 账本 v2.24 · 本线清理记录

- 本线为账本构建与核对（纯 Python/Node 脚本），未启动浏览器、未占用共享 Chrome 锁、未改 public。
- 删除：`playback/engine-spec/metrics/__pycache__/apply_r51_overlay_v224.cpython-312.pyc`、`verify_v224.cpython-312.pyc`（03:46 py_compile/运行产生，约 117 KB）；`/tmp/r51-ledger-verify-hashes.txt`（03:50 复跑 verify-hashes 的临时输出，已删除）。
- 保留：账本 v2.24、两份脚本、独立核对 JSON、清单核对日志；旧账本 v2.23 及既有 __pycache__ 中的历史文件未动。
- 其余 work/r51 各线的清理在其各自 CLEANUP-LOG 与本目录之外的记录中，本线未代为处理。
