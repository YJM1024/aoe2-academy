# R44-HUD-EVIDENCE 致 Lead 摘要

## 可以并入（建议）

**HUD-F-10-04 古典五套盾牌材质已闭合**。原版规则有据可查：盾牌材质名由文明的界面风格、该文明所属时代的时代盾牌名与状态组成（`civilizations.json` 的 `hud_style` + `eras.json` 的 `ShieldMaterialName`，在 `materials.json` 中全部注册）。五个古典风格（波斯、希腊、马其顿、色雷斯、普鲁）四时代共 20 张 Normal 图已从安装目录原字节提取到 `cand/data/ui-afri/`；候选 `cand/public/app.js` 新增一个时代盾牌选择函数，同时修正顶栏时代盾与战绩记录表行盾两处，并加 `?classicshield=0` 回退开关。72 条 Node 单测全过（`results/unit-shields.json`）；`node --check` 通过；候选相对正式 `public/app.js` 只多本项 21 行改动，正式 `public/` 未改。

并入动作：把 `cand/data/ui-afri/` 20 张 PNG 复制到 `playback/game-ui/data/ui-afri/`（生产 server 的 `/ui-afri/` 路由已直出该目录，**不需要改 server.mjs**），把 `cand/public/app.js` 与本项 diff 合入 `public/app.js`。

## 已定位但未出候选

- **HUD-F-08-10 命令面板开合**：三个数值 `xclosed=1178 / xopen=2404 / xclip=560` 来自 `widgetui/commandpanel.json` `Collection`，初始化时读入对象 `+0x734/+0x738/+0x73c`（全文仅一处读取）；每帧函数 0x103554188 按状态 1（展开 2000 px/s 向 xopen）、3（收拢向下限）、达到端点置状态 0/2 并切 Collapse/Expand 显隐；按钮回调 0x103553c98/0x103553d18 置状态；`xclip` 用于 `Clipped` 布局。**未出候选的原因**：收拢速率常数 0xbb060000 的语义与 state=2 的最终写值未复核清楚，`xclip` 的布局语义未定。
- **HUD-F-09-06 速度倍率**：速度档索引在场景对象 +0x7c（0x102d01408 inc / 0x102d01424 dec），UI 回调 0x1032de35c，提示文本 0x103553a20（index<4 返回 IDS 0xc2+index）。**缺**：档位→实际时间倍率的浮点表未定位。
- HUD-F-07-03/05/07、HUD-F-08-04、MEN-18、HUD-F-03-02：无新结论，维持原状。

## 台账改判建议

- HUD-F-10-04：改为「逻辑依据已证 + 候选就绪，待并入」。
- HUD-F-08-10 / HUD-F-09-06：不改判，备注「已定位引擎函数与字段，待补常量/表」。

详细见 `REPORT.md`；取证日志在 `logs/`，图在 `evidence/`。
