# R47-HUD-NEXT 给 Lead 的汇要

- 任务：HUD-F-08-10 命令面板坐标语义（xopen/xclosed/xclip）或 HUD-F-07；有完整依据才出候选。
- 结论：**未出候选**（按规则不出推断实现）。已补齐的已证事实：
  1. 对齐枚举 1..9 = TopLeft/TopCentre/TopRight/CentreLeft/CentreCentre/CentreRight/BottomLeft/BottomCentre/BottomRight，存控件记录 +0x28；x/y/w/h 在 +0x2c/+0x30/+0x34/+0x38（解析器 0x102a8e3a0–0x102a8e5a0）。
  2. 通用对齐换算 helper 0x102a9028c–0x102a90390：输出左上偏移；调用方 0x102a6a760 加自身 +0x380/+0x384 偏移再加父矩形左上角（父矩形经虚表 +0x58 取）。
  3. CommandPanel ViewPort = BottomLeft(0,2159,2246,413) → 左上角 (0,1746) 设计 → (0,873) px，与实拍吻合。
  4. BackgroundRight = TopRight(1888×413)：xopen 2404 → 左缘 516 设计 = 258 px（与 R45 实拍一致）；xclosed 1178 → 左缘 −710 设计 = −355 px，图片右缘 329 px，正好被 0..330 的左回放面板盖住。
  5. xclip=560 存入 [+0x73c]；帧末 0x103554328–0x103554360 算 `[rect.x]+[rect.w]−xclip` 写 Clipped[+0x54/+0x58]。
- 未证：动画写入的 [+0x464]+0x38 是否即布局记录；xclip 语义与 Clipped 绘制期使用点；收拢态裁剪归属。
- 交付：`playback/game-ui/work/r47/hud-next/REPORT.md`、`results/panel-geometry-facts.json`、`scripts/disarm.py`、`logs/*.txt`、`results/crop-*.png`。未改 public、未启浏览器、未占锁。
- 建议下一轮：从 0x103554188 的 x19 对象虚表追 [+0x464] 的记录类型与 +0x38 是否 xoffset。
