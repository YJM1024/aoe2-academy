# R32-C3 统一交互状态验收报告（R31 第二波新默认）

- 验收对象：R31 第二波合并后的默认快照（`snapshot/`），app.js sha256 `37ddf06e…`（338,756 B），app.css / index.html / ui-fonts.js 与公开目录逐字节一致（`report.publicHashes` vs `report.snapshotHashes` 四项全部相等）。
- 脚本：`probe-r29.mjs`（在 R29-C3 统一交互探针基础上按 R32 新默认改写：`judgeLegacy` / `legacyExpected`、`judgeLegacy` 视口框判定、选项屏、重开确认框、统计页脚专项段落 J/K/L；A–I 原有段落保留，判据未放宽，只把与 R32 权威语义冲突的旧断言改为新语义断言并写明理由）、`run-r29.mjs`（私有 `server.mjs --port 0` + `transport.mjs` 回环 gzip 静态代理 + 单个 headless Chrome，顺序执行，结束后关闭 Chrome 与上游）。
- 运行：`node run-r29.mjs > logs/probe-run5.log 2>&1`；单个 headless Chrome；全程约 3 分 07 秒（02:37:49 → 02:40:56 UTC+8）。未修改 `public/`，未启动原版游戏。
- 结果文件：`results/report.json`（最终，pass=true，107/107）、`logs/probe-run5.log`、`shots/*.png`（20 张）。早先 aborted 的 report-run2/3/4 与 baseline（R29 探针对 R31 默认的原始结果）保留存档。

## 1. 结论

| 项 | 结果 |
|---|---|
| 总检查 | 107 / 107 通过，0 失败，ok=true |
| 页面异常 / console.error / loadingFailed | 0 / 0 / 0 |
| HTTP ≥ 400 | 只有既有底层素材缺口 `/ui-afri/civ/incas.png`（2 次，与 R31 前一致），其它 0 |
| transport 错误 | 0 |
| 默认 / 旧恢复开关 / 主菜单 opt-in / 结束提示 / 选择 / 时代条 | 全部通过，未回退 |

分段统计（report.sectionsSummary）：defaultInventory 12/12，ageBar 3/3，selectionDefault 9/9，minimap 12/12，minimapButtons 6/6，endPrompt 14/14，restoreSwitches 6/6，mainmenuOptIn 4/4，nativeOptIn 3/3，optionsOverlay 12/12，restartConfirm 11/11，statsFooter 10/10，hygiene 5/5。

R31 新界面（选项覆盖层、重新开始确认框、统计页脚重建、静态时间表页）在默认快照上的真实鼠标/键盘/状态一致性全部通过，无需放宽任何原 C3 判据。

## 2. R32 语义适配记录（均为“新默认即旧 opt-in 翻转”的已知决定，不是失败项的掩盖）

1. **A 默认启动主菜单请求**：R32 的 `index.html` 新增两条静态 `<script src="/mainmenu/options/options-data.js">` 与 `/mainmenu/options/options.js`。旧断言“默认 0 条 /mainmenu/* 请求”不再成立；改为：默认启动下只允许这两条脚本请求（各 200），**不得有任何 /mainmenu 图片或其它素材**，主菜单仍 disabled、无可见 DOM、无图标可点。实测 2 条，均为 200。
2. **G2 ?mainmenu=1 懒加载**：同上。改为：首次打开前 /mainmenu 素材/其它请求为 0（仅允许上述两条静态脚本）；首次 Esc 打开后 9 张 PNG 全 200（实测）。
3. **D 小地图**：R32 默认改为旧版不透明 348×188 全矩形小地图（`?minimap=native` 才是 opt-in）。原 R28 的菱形裁剪/透明角判据是给 native 的，现改为逐样本按引擎 `screenToWorld` 公式（`legacyExpected`）核对视口框：f0/1200/5745/7410 四帧 + 手拖 (140,−4.98,1) + 缩放 0.8 两帧，视口框像素 bbox 与期望差 ≤2.5 px；画布 348×188、全不透明（透明像素 0、四角 alpha 255）、`data-mm-native` 不存在、CSS border none / 背景透明、CSS rect 1555.5,891 348×187.5、legacyLight>40、四帧暖色描边像素数 190/245/230/219。
4. **D 实况跟随**：默认相机按 AGENTS §11 是**跟随录像镜头**（enabled=true, manual=false, s=1, hasTrack=true, frames=9487），旧 `defaultCamIsFree` 改为 `defaultCamFollowsRecording`；手拖手动相机后小地图视口框随新相机移动（≤1 px）；缩放 0.8 后框宽高 = 旧版公式的 1/0.8（≤3 px）；播放中相机开、帧前进、相机移动、框移动、抽样框全部与 `legacyExpected` 一致（10/10）。
5. **H 段**：由“?minimap=legacy 回滚”改为“?minimap=native 对照组”：native=true 时 348×189、data-mm-native=1、菱形裁剪外溢 ≤1.5 px、透明率 0.513（0.40–0.56）、CSS border none / 背景透明 / rect 348×189，与默认 legacy 明确不同；native 视口菱形投影与期望差 ≤2.5 px。可选开关仍可用，默认 legacy 已在 D 证明。
6. 其余 A/B/C/E/F/G 段完全沿用原判据，全部通过（含旧恢复开关 `?oldsb=1&rtfit=1&selcard=1&statfit=1` 组合、结束提示像素/自动触发、选择卡默认不绘、记录表清选恢复、主菜单图标/取消/关闭、4 个装饰性小地图按钮）。

## 3. 新增专项段落（R31 第二波）

### J. 选项覆盖层（optionsOverlay 12/12）

- 默认启动：OptionsScreen 已加载，overlay 关闭且 `hidden=true`、`display:none`，5 个页签 界面/图像/音频/游戏/热键；options-data.js + options.js 两条脚本 200。
- `?mainmenu=1` + 真实 Esc 打开主菜单（7 行，选项行有真实可点矩形），真实鼠标点“选项”：浮层打开在 tab 1（Graphics/图像），`#options-screen` 可见、全屏 1920×1080 画布在 0,0，z-index 46（在统计 40 之上）；主菜单已关闭；回放被暂停在帧 1500。
- 打开后 `controlCount=122`（28 个已观测设置项），`nonEmptyPx=2,043,924`，地图中心命中测试落到 `#optcanvas`（真模态）。
- 5 次真实鼠标点击页签条（x=262.5+225·i+125, y=45）依次落到 tab 0..4：Interface/Graphics/Audio/Game/Hotkeys，每次重绘都有内容（>500,000 px）。
- 键盘：真实按 `3`→tab 2、`1`→tab 0、ArrowLeft 从 0 回绕到 4、ArrowRight 回绕到 0；浮层保持打开；期间真实 Space/End/Home 被吞掉，帧保持 1500、playing=false。
- 真实 Esc：关闭（open=false, hidden=true），帧保持 1500 暂停，主菜单/统计关闭，命中测试不再落到 optcanvas。
- 再次从主菜单打开后点画布按钮“重置为默认值”（827.5+125, 947.5）：浮层保持，`#opt-note` 显示“离线原型：已清除本次会话内的临时改动（原版重置表未提取）。”。
- 点“取消”（552.5+125, 947.5）：关闭，帧保持 1500 暂停，主菜单保持关闭。
- `?options=1` 直开：开机即在 tab 0（Interface/界面），全屏可见，回放暂停；真实 Esc 关闭恢复回放视图。

### K. 重新开始确认框（restartConfirm 11/11）

- `?stats=1` → 真实鼠标点统计页脚“重玩”（552.5+125, 927.5）：确认框打开（open=true, loaded=true, from=stats-replay），文字 从头开始？/是/否；`#restart-confirm` 可见全屏 1920×1080、z-index 60（在统计 40、主菜单 45 之上）；画布有实际内容（inkPx=211,073）；几何 = 规格（panel 570,340,640,360；yes 645,563 221×35；no 920,563 221×35），两个按钮可见；打开时回放已暂停并保持帧 200，统计页已先关闭（statsOpen=false），主菜单未参与。
- 弹窗打开时真实 Space/End/Home 不抵达回放：帧保持 200、playing=false、弹窗保持打开。
- 真实 Esc = 否：关闭，帧保持 200，未重开。
- 再次打开后真实鼠标点“否”（1030.5,580.5）：关闭，帧保持 200，playing=false。
- 再次打开后真实 Enter = 是：关闭，回到帧 0 且暂停，统计关闭，主菜单关闭，`#toast` 显示“离线原型近似：‘重新开始’＝ 回到首帧并暂停（非游戏原生重开）”。
- `?mainmenu=1` → Esc 开菜单 → 真实点“重新开始”（行有真实可点矩形）：确认框 from=mainmenu、loaded=true、有内容；叠在仍打开的主菜单之上（mmOpen=true, mmVisible=true）；帧保持 150 暂停。
- 此时真实 Esc 只关确认框，主菜单保持打开（帧 150 暂停）。
- 再点“重新开始”后真实鼠标点“是”（755.5,580.5）：确认框与主菜单都关闭（mmOpen=false），回到帧 0 暂停，toast 提示出现。

### L. 统计页脚重建与热区（statsFooter 10/10）

- `?stats=1` 默认回放模式：页脚状态 4 项，顺序 返回回放|重玩|使用 CA 旁观|返回地图（act back|replay|ca|map），x=277.5/552.5/1102.5/1377.5，y=910，250×35；DOM `.st-btn` 4 个，id/act/aria-label/矩形与状态一致（≤0.01 px）；6 个 `.st-tab` DOM 热区 data-tab 1..6，标签 得分|军事|经济|科技|社会|时间表，宽≥250、高 90。
- 统计打开：tab 1、loaded、error=null、6 页签、8 行玩家、画布点亮率 >0.3，热区层 z-index 2。
- 真实点第 6 页签：state.tab=6、open/loaded、无错误、仍有绘制（litFrac 0.9824）；state.note 如实说明时间表画布无逐玩家数据链故透明（静态标签页，无数据行——非失败，已知口径）。
- 真实点回第 1 页签：tab=1，重绘正常。
- API `setStatsMode('game')`：状态 6 项 返回主菜单|重玩|下一个关卡|使用 CA 旁观|返回地图|重赛（rematch 825,980 250×50；nextlevel 827.5,910），DOM 重绘为 6 个与状态一致的热区；统计保持打开并重绘。
- `setStatsMode('replay')` 恢复 4 项与 4 个 DOM 热区。
- 真实点“使用 CA 旁观”：统计保持打开同一页签（tab 1）、帧不变、playing=false；toast 如实提示“离线原型：‘使用 CA 旁观’需要游戏后端，未实现该动作。”。
- 真实点“返回回放”：统计关闭（open=false, hidden）、帧不变、playing=false。
- 真实按 `S` 重新打开统计（open=true, loaded, 回放 4 项）；真实点“返回地图”关闭统计，仍在同一帧。

## 4. 已知限制与观察（不阻断）

- 选项页 `enable` 等已观测项共 28 个；`OptionsScreen.state().values` 只暴露 Graphics 页的临时值集合；选项浮层不修改真实引擎设置（离线原型口径），本探针未验证任何设置项会改变游戏行为——R31 的 options-overlay 定位就是离线屏，且 `controlCount` 122 = 全部 5 页控件数（28 为 options-data 中 observed 的设置项数）。
- 统计时间表页仍为静态标签（无逐玩家数据链），R31 已知。
- 确认框“是”是恢复到首帧并暂停的离线近似，非原生重开，toast 已明示。
- 小地图默认是 legacy 不透明渲染（原版依据未解项，见 app.js 注释）；native 仍是显式 opt-in，本探针不把它当默认验收。
- 既有底层 404 `/ui-afri/civ/incas.png` 仍在（与 R31 之前相同，不是本轮引入）。
- `w5GateMatches` 仅为跨轮摘要对照：R31 后统计页脚/数字签名变化导致 oldsbRight/statfitStats 摘要与 R28 门值不同，不作为判据（R31 门以 R31 快照为基线，本探针 G 段 6/6 通过）。

## 5. 复现

```
cd playback/game-ui/work/r32/c3
node run-r29.mjs > logs/probe-run5.log 2>&1   # ~3 min, 退出码 0
```
