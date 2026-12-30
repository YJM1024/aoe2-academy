# r33-controls 现状对照（落盘稿）

依据：work/p1-spec/p1-controls/SPEC-FINAL.md（CTL-01…CTL-14）、CONTINUATION.md、RUNTIME-PROBES.md；现行 public/app.js（sha256 7738a650…，339,806 B）、public/index.html、public/app.css。

## 一、规范已证实的规则 vs 现行实现

1. 选中面板整体结构（CTL-01）：CommandPanel 开合平移 xopen=2404 / xclosed=1178（设计像素），BackgroundRight 两态材质。现行实现：panel 位置为参照截图对齐的常量（ROOT_X_OVERRIDE），未从程序换算；选中卡默认关闭（SELCARD_MODE=false），选中后只走 drawSelectionCard 而该函数立即返回，默认画面无选中信息。
2. 名称/头像/生命值（CTL-02）：ObjectName（本地化名称）、ObjectImage（图标）、ObjectHealth 文本 "%d/%d" 取 trunc(cur)/trunc(max)、HPProgress 仅 max>0 时可见且 progress=clamp(cur/max,0,1)、HPProgress 材质 FlatColor 红色、HPBack 颜色 (57,28,27)。现行实现：仅 r.m=109/12 有头像（且画的是 2D 建筑图，不是 ObjectImage 的 widgetui 图标）；HP 条用蓝/橙拟合色与拟合边框，数值用 Math.round 而非 trunc；卡片整体关闭。
3. 蓄力条/附属状态图标（CTL-02）：ChargeProgress 条件 +0x44>0；StatIconHpRegeneration/HpLoss 条件 +0x48 正负。现行实现：只读规则函数 ctlChargeState/ctlHpRateIcon，无渲染；且回放行数据没有这两个字段（row 只有 hp/mh/st 等），不能上屏。
4. 所属方/姿态（CTL-03）：ObjectOwnerNameCulture=所属玩家名、ObjectOwnerStance=外交姿态字符串。现行实现：玩家名取自 hud-players 并拼接文明名与「敌对」字样（文明名与「敌对」无规范依据）。
5. 多选与状态文本（CTL-04）：仅单选有名/HP；多选为 StatusLabel 多行文本；现行无多选。
6. 进度条（CTL-05）：Progress/ProgressBack 为 design(400,135) 280×20 红色条，进度=clamp(+0xd0/100,0,1)，+0xd0 为 0..100 完成百分比；CA 公式 progress=workDone/W，W 需游戏数据表。现行实现：用 PROD_WORK_UNITS={293:61} 的拟合常量计算百分比，非引擎依据；无 +0xd0 字段。
7. 队列按钮（CTL-06）：63 槽 QueueButton1..63、每行 14 格、列距 70、行距 68、起点 30、填充上限 64；anchor QueueButtons 在 Clipped 内 (0,0)。可见区 2 行（28 格）与滚动偏移为推断/未解（U-1）；点击行为（切换/弹出）规范未给出已证实结论。现行实现：5×3 mini 网格 (723,958) 26px 为参照拟合，默认关闭。
8. 回放按钮（CTL-08）：已由 r30-hud 实现，本线不改。
9. 资源栏（CTL-09/10/12）：12 项显示表来自 " MIR" 消息体：四资源、人口 "%d/%d"、闲置村民 +0x288、人口上限 +0x290、时代索引 +0x294、时代升级进度 +0x298。现行实现：四资源与人口直接取 hud-players（wire 值，同源），闲置村民数与升级进度无字段，未显示；AgeTextLabel 名称由 ageBarState 的拟合年龄窗口给出。
10. 人口闪烁/闲置按钮四态（CTL-11）：字符串事件驱动；现行只有规则函数，无事件源。
11. 人口提示条（CTL-12）：数值与闲置村民同源、仅 +0x288==0 时可见、语义未解（U-2）；现行未渲染（符合"未解不写入实现"）。
12. 小地图（CTL-13/14）：面板/视图/图像几何常量 + 四按钮位置；MapView 两类宿主几何表与屏幕点→地图格命中测试已证实；相机平移的消费方与换算系数未证实（U-4/U-8）。现行：只有静态小地图绘制，无点击处理。

## 二、本线本轮实现范围（有界）

仅接入证据最闭合的一组：CTL-02/03/05/06 的选中卡候选（新开关 ?ctl=1，不改默认、不动 ?selcard），并补全通用对象头像与图标映射；未闭合的 U-1/U-2/U-4/U-8 不接默认，写入 REPORT 未解清单。
