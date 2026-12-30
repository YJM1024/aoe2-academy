# R45-compose-rt 清理记录

- 2026-12-28 18:36：删除 `tmp/bltargets.pkl`（2.97 MB，为统计直接调用目标而建的临时索引，结论已写入 results/evidence-r45.json）。
- 本轮未启动浏览器、未创建浏览器 profile 或缓存；`work/r45/.chrome-lock` 未创建（未起 Chrome）。
- 保留：`tmp/d3d11.h`（Windows SDK 头文件，虚表槽位对照的依据）。
- 保留：`results/` 七份文件（evidence-r45.json + 六份反汇编输出）、`scripts/` 全部扫描脚本（证据）。
- 未删除任何工作区文件；`public/` 未改（colorcompose.js 3f190494、app.js c377afee 核对一致）；`cand/` 为空。
