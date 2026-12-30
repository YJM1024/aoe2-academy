# R47 轮报告（2026-12-28 20:18–22:25）

正式默认未变：public/app.js c377afee（419,757B）。本白天八条线均为只读取证或默认关候选；未改 public，未碰 .git。指标账本未重算（v2.22 仍为 45.55/100）。

## 交付一览

| 线 | 结论 | 建议 |
|---|---|---|
| r47-speedmap-gate | ?speedmap=1 四档 0.5/1/4/8 页面级自测通；发现 >1× 显示滞后 | 候选保持默认关，立线修滞后 |
| r47-highspeed-fix | ?speedmap=1&fastcatch=1 修复高倍速显示/数据帧错位（4×/8× 差 0，截图与静止重绘 SSIM 0.999/0.995） | 候选；未声称原版丢帧规则 |
| r47-aa-alpha | COL-12 AA 输入 alpha 语义坐实为布尔；修正 GLSL ×2 转写错误；18 帧 world +0.001437 | 语义可进，幅度小，留精确对比 |
| r47-audio-mixrules | ?mixrules=1 实现 R1 旁白闪避/R2 音量曲线/R3 静态增益与 voice 归属；单测 27 + 集成 + 探针通过 | 暂不默认：触发来源与 Meter/FX 未证 |
| r47-hud-next | HUD-F-08-10 对齐/坐标已证（xopen 258px、xclosed −355px、xclip=560 写 Clipped[+0x54/+0x58]） | 无候选；下轮追 [+0x464] 记录类型与 Clipped 用法 |
| r47-world-next | 定位最大差距：已探索未可见压暗缺失（前 8 帧比值 0.698，暂停 9 帧 0.986；上界 0.741） | 无候选，缺 w 与暂停可见度依据 |
| r47-fog-weakness | g_FogWeakness 静态唯一写入为重置 1.515；静态值解释不了 0.698；attr.x=可见度 R、attr.y=G 坐实 | 无候选；下一步需原版运行期取 cb0[4].z 与可见度纹理 |
| r47-tour-e1b | 默认路径自然连续播放全片跑通（0 seekFrame、780,828 ms、显示 6522 帧、跳帧单调、0 异常、末帧提示）；逐像素因观察方法与镜头平滑未成 | E1b 仍 NOT_RUN；下一轮按暂停态对 seek 同帧设计逐像素方法 |

## Lead 判定

- 显示插值允许跳帧：6522/9487 显示次数不是缺陷（E1a 已证 9487 可达且只停真实帧、暂停态逐字节一致）。
- E1b 状态不变，不改阈值；逐像素回归下一轮按「暂停态对 seek 同帧」对齐方法设计；末帧后再点播放停在 9486 未复位列为待核。
- 所有候选默认关；是否并在 R48 门禁后决定。

## 文件索引

各线位于 work/r47/<线>/（REPORT.md、SUMMARY-TO-LEAD.md、CLEANUP-LOG.md、scripts、results、logs、cand、shots）。本报告与 ROUND-PLAN.md、CLEANUP-LOG.md 在 work/r47/。public/ 哈希复核 c377afeeb2c9… 未变。
