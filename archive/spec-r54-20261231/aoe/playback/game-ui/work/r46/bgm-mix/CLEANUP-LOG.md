# R46-bgm-mix 清理记录

- 本轮离线只读计算，未启动 Chrome、未占 `.chrome-lock`，无 profile/cache 目录产生；回收浏览器临时数据 0 字节。
- 删除本轮自查过程中在系统临时目录建的 `/tmp/r46_props_check.py`（一次性 bank 属性核对脚本，已用毕）；其余 `/tmp/r46_*.txt|py` 非本线创建（属其它线反汇编探查），未动。
- 保留：`banks/`（原版 Wwise bank 只读解包 XML，167 MB，是 `results/r46-engine-rules.json` 的可复核证据）、`results/`（8 份 JSON）、`scripts/`（9 个脚本）、`REPORT.md`、`SUMMARY-TO-LEAD.md`、本文件。`cand/`、`notes/` 为空目录。
- 未改 `public/`（只读核对：audio-game-music.js 82b0f20e、audio-music.js …、audio-volume.js 599f8baf，均未写）；未改账本、`PROJECT-STATUS.md`；未 git 提交。
