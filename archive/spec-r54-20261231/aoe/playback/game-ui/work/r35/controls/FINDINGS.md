# r35-controls 核查结论（阶段性）
- 默认 legacy 小地图（app.js drawMinimap 非 MINIMAP_MODE 分支）用 PCOL（参考取样 pastel，非数据）画玩家点。游戏自带 UIColors.json ColorTables.<色>.MiniMap 有每色小地图色：[#0000ff,#fe0000,#00ff00,#ffff01,#00ffe1,#ff00ff,#434343,#ff8201,#ffffff]，顺序 Blue,Red,Green,Yellow,Aqua,Purple,Grey,Orange,White 对应 playerOf().c 0..8。→ 有据改动。
- 迷雾/菱形/视口框/地形调色：无原版依据（U-9/U-4/U-8 未解、native 为拟合）不实现。
- 摄像机拖动切自由视角：app.js:2870 已实现（ST.cameraManual = true）。
- 选中卡（CTL-02/03 已证实）：r33 ?ctl=1 候选在 r33 目录，可移入 r35 并考虑默认候选。
- 生产队列/闲置人口/进度：U-1/U-2/U-3 未解，不实现。
