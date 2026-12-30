# R41 逻辑一致性验收台账（重基于 R41 晋升后正式默认）

- 日期：2026-12-28（Asia/Shanghai）。被测对象：`playback/game-ui/public` 当前正式默认（无 URL 开关）。
- 实测哈希：`public/app.js d5f8f71f…`（408108 B）、`public/colorlight.js 8a22c920…`（32653 B）、`public/index.html ecaba693…`（21798 B）、`public/app.css 868f40f1…`（29308 B，R40 起未变）；`audio-voice.js`、`audio-game-music.js`、`mainmenu/options/options.js`、`audio-volume.js`、`audio-ui-sounds.js` 与 06:21 初版重基时相同（R40 晋升版），R41 未改。
- 口径：AGENTS.md 第九条之 5、第九之二节。只读静态核对；未启动原版游戏、未启动浏览器、未做听感或像素评分；未改 `public/`、未提交 git。
- 一句话：**第一步（逻辑一致性验收）仍不能整体通过**；相对 R40 基线，硬冲突由 5 条降到 2 条，一致项 82→91。所有改动均有代码实读依据，无一处由报告转述替代。

## 一、计数（351 条，逐条状态）

| 状态 | R40 基线 | R41 | 变化 |
|---|---:|---:|---:|
| 一致 ALIGNED | 82 | **91** | +9 |
| 部分 PARTIAL | 133 | **130** | −3 |
| 缺失 ABSENT | 82 | **79** | −3 |
| 冲突 CONFLICT | 5 | **2** | −3 |
| 未证 UNPROVEN | 40 | **40** | 0 |
| 仅开关 OPTIN | 9 | **9** | 0 |
| 合计 | 351 | 351 | 0 |

### 1.1 四轨计数

| 轨道 | 条数 | ALIGNED | PARTIAL | ABSENT | CONFLICT | UNPROVEN | OPTIN |
|---|---:|---:|---:|---:|---:|---:|---:|
| camera-state-controls-engine | 91 | 38 | 19 | 22 | 0 | 9 | 3 |
| hud-menus-overlays | 75 | 24 | 32 | 11 | 0 | 8 | 0 |
| world-color-fog-terrain-sprites-fx | 113 | 16 | 40 | 37 | 2 | 12 | 6 |
| audio | 72 | 13 | 39 | 9 | 0 | 11 | 0 |

## 二、相对 R40 的状态改判（14 条）

### 2.1 冲突 → 部分（3）：R40 sprites-default 的精确精灵路径默认开

| 编号 | R40 | R41 | 依据（新默认实读） |
|---|---|---|---|
| SP-17 | CONFLICT | PARTIAL | `app.js:4596` `ST.r38Exact = q.get('r38') === null ? true : …` 默认开；默认玩家层走 `r38PlayerComposite`/`r39PlayerCrop`（`app.js:1304-1329, 2192-2205`）：`r38TeamPixel(R,G,B,M,T)`（`app.js:1203-1213`，三点色带+蒙版权重，mode=1、gTeamLuminance=1）+ 内置 8 队色 `R38_TEAM_INIT`（`app.js:1201`）+ `d[j+3]<128→0, 其余→255` 硬切（`app.js:1320-1326`）。规范明令不得进正式版的近似式（队色×亮度/128）只在 `?r38=0` 回退。仍缺：tint、颜色校正、damage 三通道权重未并入主通道（规范 SP-17 完整公式包含它们），故只到 PARTIAL，不判 ALIGNED。 |
| SP-19 | CONFLICT | PARTIAL | `app.js:1330-1361` `r38ShadowDraw` 用全分辨率原始阴影层；`w = min(s,0.375)*2`，乘数图 `255*(1-w)` 以 `multiply` 叠入（`app.js:2176`）；与规范「独立阴影程序输出 (s,s,s,s)、meta alpha 奇偶决定丢弃」不同，**meta 奇偶丢弃未实现**（无逐帧屏幕空间元数据表面，SP-29 仍 ABSENT）。1/4 近似层只在 `?r38=0` 回退与 lite 页。 |
| SP-31 | CONFLICT | PARTIAL | 同 `r38ShadowDraw`：暗化在合成阶段以 `scene×(1-w)` 实现 `lerp(scene, scene×黑, w)`，`g_ShadowStrength=1` 恒等；**按 meta 奇偶决定是否施加未实现**，颜色校正开关对 `g_ShadowStrength` 的门控未实现。 |

相关条目（部分改判内容、状态不变）：
- SP-21 仍 PARTIAL：真硬切只在精确整页路径；lite 派生页（`ST.liteLayers` 默认 false，`app.js:4591`）与 `?r38=0` 回退仍直接 drawImage。
- SP-16、SP-36 仍 PARTIAL：R40 起有内置 8 项 RGB 队色构造表（`app.js:1201-1202`）；无描边色、无 9 色表、无亮度 alpha 槽与整套常量写入。
- SP-13/18/27/29/30 仍 ABSENT（main pass 的 damage 层、描边 pass、meta 纹理均未做）。

### 2.2 缺失 → 部分（2）：R40 ctl-interaction / R41 晋升

| 编号 | R40 | R41 | 依据 |
|---|---|---|---|
| HUD-F-08-10 | ABSENT | PARTIAL | `index.html:108-109` 新增 `#btn-collapse`（@884.5,897 19×25.5）与 `#btn-expand`（@886,897 19×25，默认 hidden），`data-r30face="CollapseButton"/"ExpandButton"`；`app.js:144-172` 复用 `r30BindFaces` 三态（widgetui-commandpanel StateMaterials）；点击音经 `audio-voice.js` 的 widgetui 表得 `?button_ui`。**点击后的开合平移、显隐逻辑未做**；同条目的 CivEmblem 无显示依据已剔除、未实现。 |
| TER-08 | ABSENT | PARTIAL | R41 晋升：`app.js:25-30` `TER_LAYER_MODE`（`?terlayer=0` 可关，默认开）、`TER_LAYER_TYPES`；`app.js:790-839` `loadTerrainLayerAssets` 按回放 `layerType`（initial + changes t[3]）与底色贴图 CPU 合成 `out=base*(1-mask.r)+layer*mask.r`（取遮罩红通道）；`app.js:939,2026-2028` 每格图层号随地形帧同步；只登记本录像出现的 4 个图层 id（3/6/11/41）。缺：各向异性/双线性采样语义、其余图层 id。 |

### 2.3 缺失/部分 → 一致（9）

| 编号 | R40 | R41 | 依据 |
|---|---|---|---|
| MUS-16 | ABSENT | ALIGNED | `audio-volume.js:132-137` `applyOptions()` 依次读四选项 `readSlider`（÷100）调四个 `setVolume`；`audio-volume.js:178` 页面加载调一次；`options.js:656` 选项页「确认」再调一次。 |
| MUS-18 | PARTIAL | ALIGNED | `audio-volume.js:29-32,70-100`：选项编号 4/5/9/53、四个滑杆名；`options.js:48-54,66-69,633-641` Audio 页四滑杆读写经 `window.AudioVolume`，localStorage 持久化。注：替代原版 `config.in` 的存储为浏览器 localStorage（形式差异，规则一致）。 |
| MUS-19 | PARTIAL | ALIGNED | `audio-volume.js:86-98` `setSlider`：clamp[0,1] → `writeSlider`（×100 截断 → 夹 0..100）→ 写选项 → 立即 `setVolume(ch, 0..1)`；读回调 `readSlider`。 |
| COL-07 | PARTIAL | ALIGNED | `colorlight.js:138-148` GPU 片元与 `colorlight.js:286-303` 2D 回退两路均逐步 `sat()/clamp`（饱和 0.99 → 对比 1.01 → 亮度 0.95 → 色调混合 → 截断），色调混合 `(1-tf)(c-tc)+tc` 取 `gPostTintColor` 逐通道。默认 γ=1 恒等、tint_factor=0，五步次序与引擎 mad_sat/mul_sat 一致。预设加载归 COL-16（仍 PARTIAL）。 |
| HUD-F-02-01 | PARTIAL | ALIGNED | `index.html:19-27`：五图标 top 全为 7.5px（Population 已由 9 改 7.5）；四资源 title/alt 为 resourcepanel.json Help 42011/42010/42012/42013 原文「木材/食物/黄金/石料储存量」。 |
| HUD-F-04-01 | PARTIAL | ALIGNED | `index.html:47-53` 六键与 `app.js:150-172` `r41BindHudFaces/r41ApplyFaces`：widgetui StateMaterials 的 Normal/Hover/Pressed(=Active 文件) 三态（Techtree 与五 Menu 键）。Disabled 不强行置态（无依据，归 HUD-F-09-06）。 |
| HUD-F-04-02 | PARTIAL | ALIGNED | `index.html:47,49-53`：六键 title/aria 改为 menupanel 原版串「完整科技树 / 任务 / 聊天 / 外交 / 设置 / 菜单」，自拟「目标（装饰）」等已删。 |
| SFX-03 | PARTIAL | ALIGNED | `audio-voice.js:45-50,125-152,192-211` + `audio-ui-sounds.js`（由 132 个 widgetui 文件生成，284 处 ClickSound：?button_ui 117 / ?button_tab 73 / ?button_gfx 65 / ?button_select 22 / no sound 7）；`options.js:610-616` 选项画布页签/底部键经 `playWidget` 播；值与控件绑定均来自游戏数据。 |
| VOI-07 | PARTIAL | ALIGNED | 同上：5 种 ClickSound 全部覆盖（?button_gfx 65 处可解析、预取列表含之）；MouseoverSound 0 处；无自拟角色规则（原型独有控件 roleMapped 标注）。 |

### 2.4 其他内容更新、状态不变

- **R41 晋升**：TER-15（`app.js:1945-1956` 纹素/格=naturalWidth/10，2048→204.8、1024→102.4；无显式 fmod 格内相位、mip/各向异性未证，仍 PARTIAL）；TER-04（遮罩名已接入：overlayMaskName 3/6/11→dirt.png、41→blend_mask_01.png；仍 PARTIAL）；TER-06（4 个图层 id 的遮罩已加载，仍 PARTIAL）；TER-16 仍 ABSENT（g_OverlayForEdges 逐记录开关未做）；COL-16、COL-28 仍 PARTIAL；COL-01 / TER-01 仍 CONFLICT（统一合成、属性缓冲/场景/雾/晕影未做）；COL-05、COL-06、TER-09、TER-13 仍 ABSENT。
- **R41 界面残留**：HUD-F-05-02、HUD-F-05-03 仍 ALIGNED（四功能键已有 Normal/Hover/Active 三态，`index.html:76-79`）；HUD-F-02-05、CTL-09 仍 PARTIAL（Idle 按钮已有三态、自拟 title 已删；无 IdleWorkers 计数与 Disabled 触发）。
- **R40 hud-counters**：CTL-11 仍 ABSENT（纯函数已更正但不接入渲染）；CTL-10 仍 PARTIAL（`ctlResourceBarDisplay` 等纯函数，无 MIR 数据、未接渲染）；HUD-F-02-03 仍 ABSENT（Workers 数未画）。
- **R40 ctl-interaction**：CTL-07 仍 ABSENT（网格更正为 15 格 5×3，`app.js:3060-3069`；未接入绘制）；CTL-08 仍 PARTIAL；CTL-01/02/03/04 不变。
- **R40 audio-volume**：MUS-20、MUS-17 仍 PARTIAL（五通道参数都写，但仅 global/music 接到增益；music Exp1 内点拒绝、sound/voice/narrator 无总线图）；VOI-05 仍 PARTIAL（悬停音数据 0 处，未加）；VOI-04 仍 PARTIAL（3 条 multi_source_unresolved 未解，46/53）；SFX-15 仍 PARTIAL。

## 三、剩余冲突（2 条，均在画面线）

| 编号 | 冲突 | 默认实现现状 |
|---|---|---|
| COL-01 | 缺统一全屏合成程序及阴影、场景色、雾、晕影段 | `app.js:1853-2100`（逐格贴图→乘性光照层→精灵叠画→整幅 applyPost；COLORPIPE 为 opt-in `?colorpipe=1`） |
| TER-01 | 缺地形三段结构（颜色缓冲+属性缓冲+合成） | 同上：2D 画布单段，无属性缓冲与合成段 |

## 四、第一步能否通过

- **不能**。2 条结构冲突仍在；218 条（PARTIAL 130 + ABSENT 79 + OPTIN 9）尚未完全一致，40 条未证。已一致 91/351（26%）。
- R40 四方向承诺的兑现核对：sprites-default 让 3 条 CONFLICT 转 PARTIAL（meta 奇偶、tint/CC/damage 未做，如实不到 ALIGNED）；ctl-interaction 让 HUD-F-08-10 转 PARTIAL（CivEmblem 剔除、开合行为未做）、CTL-07 网格更正（仍未接入）；audio-volume 让 MUS-16/18/19、SFX-03、VOI-07 转 ALIGNED，MUS-20/17、VOI-05 仍 PARTIAL（总线图/Exp1 内点/悬停音）；hud-counters 全部维持原状态（纯函数已更正但未接渲染；无 MIR 数据不画数）。
- R41 晋升（color-terrain + hud-residual）的努力项：COL-07、HUD-F-02-01、HUD-F-04-01、HUD-F-04-02 转 ALIGNED；TER-08 转 PARTIAL；TER-15/04/06、COL-16/28、HUD-F-05-02/03、HUD-F-02-05、CTL-09 内容更新。

## 五、下一步优先项建议

1. **画面线两条结构冲突（COL-01、TER-01）**：统一合成（属性缓冲→光照→场景+阴影→雾→晕影→五步后处理）需要 WebGL 合成管线单独立轮；在此之前无法到 ALIGNED。
2. **精灵精确路径补齐**：tint/颜色校正/damage 三通道权重、meta 奇偶（SP-19/31 才可到 ALIGNED）；SP-21 的硬切扩到 lite/回退路径。
3. **音频剩余边界**：music Exp1 内点曲线求值（MUS-17 声称已解前须先证 kernel 公式）、sound/voice/narrator 总线路由（MUS-20）、3 条 multi_source_unresolved 事件（VOI-04）。
4. **CTL 纯函数接入**：CTL-07 命令按钮网格、CTL-10/11 资源条状态机与显示（在无 MIR 报文前提下，先只接状态机位与 Idle 三态，不造数）。
5. **其余 PARTIAL 按 gap 逐条收口**：COL-16 预设加载、TER-15 mip/相位、TER-06 混合纹理、HUD-F-09 提示原文与速度倍率等。
6. 未证项（40 条）不硬做。

## 六、方法与可重跑

```bash
cd playback/game-ui
python3 work/r41/audit-rebase/scripts/build_linemap.py   # R40 备份 -> dc5121da 行号映射
python3 work/r41/audit-rebase/scripts/rebase_r41.py     # R40 台账 -> dc5121da（仅行号）
python3 work/r41/audit-rebase/scripts/patch_r41.py      # dc5121da -> 当前 d5f8f71f 第二段映射 + 逐条改判 + 计数
```

`patch_r41.py` 每次都从 `tracks/r40-base/`（06:21 行号重基原样快照）重算，幂等。`tracks/r40-base/` 为中间快照，不是交付台账。`results/ledger-summary.json` 记录计数与改判编号。

## 七、覆盖与边界

- 351 条规则编号、顺序与 R40 一致，无重复、无遗漏；全部 `public/...:行` 引用已用脚本校验文件存在且行号在文件范围内（0 条越界）。
- 只对 R40 四方向与 R41 晋升涉及的约 42 条做了逐条实读复核；其余沿用 R40 判定并机械重定位行号，未重复复核。
- 未核对项：`tracks/unresolved-workitems.tsv`（76 条取证待办）未带入本目录（在 `work/r40/audit-rebase/` 原样保留）。
- 临时文件：本轮只写本目录台账/脚本/报告；无浏览器 profile、缓存或帧目录产生，CLEANUP-LOG.md 记 0。
- 文件：`LOGIC-ACCEPTANCE-R41.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`、`tracks/*.tsv`、`scripts/*.py`、`results/ledger-summary.json`。
