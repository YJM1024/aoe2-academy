# R33-CTL 选中卡候选交付报告（r33-controls）

## 一、结论

本轮只接入了一组证据闭合的规则：按原版界面定义把**单选对象的选中卡**在现行页面上画出来（对象名称、头像、所属玩家名、生命值条与数值）。它是一个默认关闭的候选开关（`?ctl=1`），不改现行默认页面、不改既有 `?selcard=1` 调试路径。其余交互（生产队列按钮、进度条、附属状态图标、人口提示、资源栏闲置/升级进度、小地图点击平移）因缺少运行时字段或引擎依据未闭合，全部不接入，列入未解清单。

## 二、依据（规范条目 → 实现）

规范：`work/p1-spec/p1-controls/SPEC-FINAL.md`（CTL-01…CTL-14）。

| 规范条目 | 规则（已证实） | 实现 |
|---|---|---|
| CTL-02 | `ObjectName` CentreLeft(58,44) 500×42 Font2/40 → 屏 (292,919.5,250×21)，cy 930；文字=本地化对象名 | `ctlSelectState().name`，20px，基线 930；`stText` 现有 MSDF 字形 |
| CTL-02 | `ObjectImage` TopLeft(60,60) 120×120 → (293,938,60×60)；图标=对象 ingame 图标 | `CTL_CARD_ICON`（86 个对象→`/assets/icons/...` 原始提取 PNG，来自 `assets/extracted/mapping/objects.json` 的 icons.datIcon）绘制于 (293,938,60×60) |
| CTL-02 | `ObjectHealth` 文本 `"%d/%d"` 取 trunc(cur)/trunc(max)；CentreLeft(55,225) 200×40 Font0/32 → (290.5,1010.5,100×20)，cy 1020.5，16px | `ctlSelectState().hpText`；仅 hp 与 mh 均为有限数时产出；16px，x 290.5，cy 1020.5 |
| CTL-02 | `HPBack` TopLeft(60,182) 120×14 FlatColor(57,28,27) → (293,999,60×7) | `ctx.fillRect(293,999,60,7)`，`rgb(57,28,27)` |
| CTL-02 | `HPProgress` TopLeft(62,184) 116×10，仅 max>0 可见，progress=clamp(cur/max,0,1)，FlatColor(1,0,0) → (294,1000,58×5) | `ctlHpState(row.hp,row.mh)` 复用（既有纯函数，max>0 才 visible）；`#ff0000`，`Math.round(58*progress)` 宽 |
| CTL-02 | `HPLegacyBack` 需要 +0x148==1；回放行无此字段 | 不画（注释写明） |
| CTL-03 | `ObjectOwnerNameCulture` CentreRight(380,44) 800×40 Font2/40 Outlined → 右边 853，cy 930；文字=所属玩家名 | `ctlSelectState().owner`（hud-players 行 p.n），右对齐 x 853，cy 930；不拼接文明名，不画姿态/敌对（无字段） |
| CTL-02 | 蓄力条、回血/掉血图标依赖 +0x44/+0x48，回放行无此字段 | 不画 |

消息中新增引用出处：`snap/app.js` 内 `R33-CTL` 注释块逐条列出 CTL-02/03 来源；`ctx` 用现有 `stText` 字体渲染通道（同一 MSDF 字库，20px/16px 桶）。

## 三、改动清单

只改了两处（`diff/` 内为统一 diff）：

1. `snap/app.js`（相对 `snap/app.js.orig`，sha256 7738a650…；候选 sha256 88bb8e84…）：
   - 新增 `CTL_CARD_MODE`（`?ctl=1`）、`CTL_CARD_ICON`（86 条映射）、`ctlImg`（懒加载图标并重绘）、`ctlSelectState(row,player)`（纯函数：名称/图标/所属/HP 文本/HP 条）、`drawCtlSelectionCard(ctx)`。
   - `drawHudText` 的选中分支：`CTL_CARD_MODE` 时调 `drawCtlSelectionCard`，否则原 `drawSelectionCard`（原函数未动）。
   - 新增只读 `api.getCtlSelectionState()`（返回 `{mode,selectedId,state}`）。
   - 顶部设置 `#stage[data-ctlcard="1"]`（仅 ?ctl=1）。
2. `snap/app.css`（sha256 fa34da6e…）：新增一条规则 `#stage[data-ctlcard="1"] .sel-bg { z-index: 6; }`。原因：单选面板的卷轴底图 `.sel-bg` 在 z8，高于画文字的 `#hudtext`（z7），候选卡会被底图遮住；仅在 ?ctl=1 时把底图压到 z6，默认页面不受影响。

未改动：`public/` 下任何文件（未动）；`index.html`；`?selcard` 路径；任务树；git（未提交、未推送）。

## 四、自测结果（无头 Chrome，1920×1080，帧 5745）

报告：`results/ctl-test-report.json`；脚本：`scripts/run-ctl-test.mjs`（经 `scripts/transport.mjs` 环回代理挂私有 game-ui 服务，读取同一场景数据）。

1. **默认路径不变**：基线（原 public app.js）与候选页面在不带 `?ctl` 的情况下，帧 5745 选中城镇中心后整页截图 sha256 完全相同（`adc0451b…`，3687811 B）；`#hudtext` 选中卡区域有效像素 0（默认仍不画卡）。两次运行零异常、零控制台错误、零加载失败。
2. **候选 ?ctl=1 选中卡上屏**：选中对象 109（城镇中心）后，`#hudtext` 上卡区有像素（非空 5064），截图确认名称「城镇中心」、头像（60×60）、红色 HP 条、数值「4693/4800」、右侧所属「狄纳欧」均可见，位置与 CTL-02/03 换算一致。
3. **通用对象覆盖**（14 个不同 masterId 的选中探针）：建筑（城镇中心×3 实例、同 icon）、单位（斥候骑兵 448：38/60 → 64% 红条）、自然物（灌木丛/树木/植物/金矿）、无图标对象（Cliff、DOPL）、无 HP 对象（金矿 66：hpText 空、不画条）。图标映射 86/86 非空；有图标对象以原始提取 PNG 绘制（如 109→buildings/028_town_center.png，448→units/064_50730.png；图标映射来自 `scripts/ctl-icon-map.txt`）。
4. **HP 边界**：满血条全宽（redRun 58）；部分血按比例（37/58 相应 38/60，57/58 相应 4693/4800）；max 缺失/0 不画条、文本为空（金矿 66）；`hpText` 用 trunc 取整。

## 五、未解清单（不接默认，未写入实现）

- U-1 生产队列按钮可见格数/滚动偏移与点击行为（切换/弹出）：规范未证实。
- CTL-05 生产进度：回放行无 +0xd0；CA 的 workDone/W 需游戏数据表（secondaryTrainTimes 等本机无表）；现行 `PROD_WORK_UNITS={293:61}` 是拟合，不用。
- CTL-02 蓄力条/回血掉血图标：回放行无 +0x44/+0x48。
- CTL-03 外交姿态（ObjectOwnerStance）：无字段。
- CTL-04 多选 StatusLabel / ObjectStats：无多选，格式依赖 +0xd0/+0xd8 等未在行内。
- CTL-09/10/12 资源闲置村民、人口上限/闪烁：U-2/U-3 未解。
- CTL-14 小地图点击/拖动→相机平移：U-4/U-8 未定。
- CTL-01 CommandPanel 开合平移（2404/1178 设计px）与 BackgroundRight 两态：本轮未接；现行面板位置仍为参照对齐常量。
- 卡内文字字号换算已按规范（40→20px，32→16px），但字体渲染通道 `stText` 的 sx/sy/gain/gamma 沿用现有 HUD 通道，本轮未针对单选卡单独标定（无原版选中卡参考图可逐像素对照）；规范只定字号/位置/颜色，未定字距微调，属未标定项。

## 六、回退

删除 `?ctl=1` 即回到现行默认逻辑；完全回退只需用 `snap/app.js.orig`、`snap/app.css.orig` 覆盖 `snap/app.js`、`snap/app.css`（或直接使用 `public/` 原文件）。候选与基线哈希见 `SHA256SUMS.txt`。

## 七、产物

- `snap/`：public 全量快照（app.js/app.css 为候选）；`snap/app.js.orig`、`snap/app.css.orig` 为原文件；`snap/base/app.js` 为基线副本（与 public 一致）。
- `diff/app.js.diff`、`diff/app.css.diff`、`SHA256SUMS.txt`。
- `scripts/run-ctl-test.mjs`、`scripts/transport.mjs`、`scripts/patch-ctl.py`、`scripts/ctl-icon-map.txt`。
- `results/ctl-test-report.json`；`shots/` 截图（default-base、default-canddefault、ctl-f5745-m109、ctl-f5745-m1053）。
- `CONTINUATION.md`（现状对照与范围）。
