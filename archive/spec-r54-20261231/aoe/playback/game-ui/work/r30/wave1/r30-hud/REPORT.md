# R30-HUD 报告：回放控制条（ReplayButtons）按原版规范重做

范围：仅 `snap/index.html`、`snap/app.js`、`snap/app.css`。未动 `playback/game-ui/public`。原始副本保留为 `snap/index.html.r30base`、`snap/app.js.r30base`、`snap/app.css.r30base`（保留不删除）。

## 一、规则与改动对照

| 规则 | 改动 | 位置 (snap) | 依据 |
|---|---|---|---|
| HUD-F-09-01/02/05 | 十四个控件按终版表重建：Restart→`RecordedGamePreviousChapter*`、Slow→`RecordedGamePlayChapter*`（取消镜像）、Fast/Faster→`SpeedupForward*` / `SpeedupExtraspeedupForward*`、Pause 独立键（`RecordedGamePause*`）、Normal 为 `RecordedGameDefaultSpeed*` 独立键 | index.html #replay-chrome（第 78-106 行） | REPLAY-CONTROLS-FINAL.md 一、二、三；widgetui-replaybuttons.json StateMaterials |
| HUD-F-09-05 | 删除 R19 对控制条的全部改写：`btnbot` 把 0.5× 槽改成播放键并重命名 `btn-play-go`、强改底板为 PlayChapter、`btntop` 强制 prev/next Disabled、1× 按钮的“点 0.5×”逻辑、`[`/`]` 快捷键、R19 的 36px 样式块 | app.js `R19` 块（只保留默认关的 rt/idle）；app.css 删除 `html.r19-btntop/btnbot` 规则 | HUD-F-09-05；W3-R28-UI-EVIDENCE §4；本快照默认值即可见 |
| HUD-F-09-02 | 状态图引擎 `r30ApplyFaces`/`r30BindFaces`：Normal/Hover/Active 由指针事件驱动（按钮 Active=按下，复选框 Pressed→Hover），四复选框 Checked/Unchecked × Normal/Hover 四种图；*不*自动改 Disabled/GroupActive | app.js 新增函数；app.css `.rg-check`/`.rg-btn`/`.rg-statview` | 终版表“状态→图”；HUD-F-09-06 未定项不拟合 |
| HUD-F-09-05 | 统计切换键 `#btn-statview`：`MinimapFilterAll{Normal,Hover,Active}` 40×40 @ (207.5,929)，不再用 `CivAsiaSingleSelectionPanel` 且不再 `display:none`；点击循环六张统计表（最后再点关闭） | index.html 104、app.css `.rg-statview`、app.js bindEvents | 终版表 #1；HUD-F-09-01；`openStats/closeStats/setStatsTab` 既有实现 |
| HUD-F-09-05 | 四复选框改为真正的 `button`（CheckBox 语义），位置 22.5 / 944·961.5·979·996.5，17.5×17.5 图；标签 17.5px 白字、距图 4px（设计 43→21.5px） | index.html 87-90、app.css `.rg-check` | 终版表 #2-5；Label TopLeft(43,0) Font0/35 |
| HUD-F-09-04/11-05 | 提示文本换成 i18n 原始帮助串：300105/300106/300107/300108/300109/300110/300111/300112/300113/300321/300388 及 93600/93601/93602；“上一帧/下一帧/重播/0.5×/2×/8×”等自写文案删除；速度键只写“较慢/正常/较快/最快” | index.html title/aria-label | playback/ui/evidence/i18n-keys.json |
| HUD-F-10-01/09-05 | 皮肤按 P1 文明 `hud_style` 选择：`R30_CIV_HUD_STYLE`（63 文明表，取自 playback/data/names.json civs[].hud_style，已逐项核对 0 差异）；`r30SkinForStyle`：CivAsia→asia，其余→afri（仅两套材质在本工作区可服务）；`?skin=` 显式覆盖保留 | app.js 表与 `r30ApplySkin`；启动段 ST.skin 之后 | civ-hud-style.json；names.json；server.mjs 路由（/ui、/ui-afri） |
| HUD-F-09-06 | 以下保持未解并写入报告：Disabled 与 GroupActive 的触发时机、四速度键的真实倍率（沿用原型 0.5/1/2/8 传输模型，界面文案不写数字）、提示词义 | — | 规范未解项 |

## 二、决定记录（均为“以原版为准”原则下的默认取舍）

1. 状态图由指针事件驱动（Normal/Hover/Active），复选框按下→Hover；无引擎依据的 Disabled/GroupActive 不自动切换。
2. 复选框点击只切换自身勾选图（Checked/Unchecked）并更新 `aria-pressed`，不接入游戏逻辑（ViewLock/FogOfWar/AllVisible/DemoLoop 的引擎语义未定，不可猜）。
3. 皮肤表内联在 app.js（避免新增数据文件与路由改动）；14 套未见材质的皮肤回退到 afri，属未解项。
4. 统计键行为按现有 `ST_TABS` 六表循环，沿用原型既有统计页实现。

## 三、验证

- `node --check snap/app.js` 通过。
- 脚本核对：63 个文明 `hud_style` 与 `playback/data/names.json` 完全一致；`data-r30face` 共 9 个控件；`R19.btnbot/btntop/btn-play-go` 在 app.js/app.css/index.html 中 0 处引用。
- 素材核对：`playback/ui/extracted/materials` 中 RecordedGamePreviousChapter/NextChapter/Pause/PlayChapter/DefaultSpeed/SpeedupForward/SpeedupExtraspeedupForward/MinimapFilterAll/CheckboxChecked/Unchecked 各状态文件均存在。
- 未运行 Chrome/GPU、未做重渲染（按任务要求）。

## 四、遗留（需引擎证据才能定）

- HUD-F-09-06：Disabled 触发条件、StateGroupActive 点亮规则、四个速度键的真实倍率、提示词义。
- HUD-F-10-04：`hud_style` 到材质前缀的拼接点未定位；其余 14 套皮肤材质不在本工作区（仅在已安装游戏目录），未复制。
- 旧的 `#seekbar` 原型与 `#btnStats` 为既有调试件，本次未动（非 ReplayButtons 范围）。
