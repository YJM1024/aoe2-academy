# w3-r28-shields — 引擎证据检查（2026-12-25 13:50，硬规则：无引擎证据即废弃）

## 结论
**无引擎证据，废弃（未实现候选，未改任何生产文件）。** 依据 lead 13:41 转达的用户 13:37 硬规则：所有渲染实现必须有游戏安装内证据、不得靠参考图拟合/反推。

## 做了什么
1. 定位游戏安装：`~/Library/Application Support/Steam/steamapps/common/AoE2DE/AgeOfE2DE` → `AgeOfEmpires2Data/widgetui/`（136 个 json + textures，只读）。
2. 在 `AgeOfEmpires2Data/widgetui/*.json`、`modes/Pompeii/widgetui/*.json`、全安装目录（json/txt/xml/js/lua）检索 `TeamShield`、`team_shield`、`shield`、`record_panel`、`RecordPanel`、`scoreboard`、`playerlist`。
3. 参考/基线对照（仅作证据核对，未据此实现）。

## 引擎侧证据（仅到"素材声明"层，没有"画法+位置"层）
- `widgetui/materials.json`（及 `modes/Pompeii/widgetui/morematerials.json`）只声明了材质 `TeamShield1..4`：
  `MaterialDef{Name: TeamShield1, Type: Atlas, Blend: InverseAlpha, TextureRef: TeamShield1, AtlasRef: defaultwidgets}` → `AtlasTextures: textures/menu/timeline/team_shield_01..04.png`（**menu/timeline** 路径，即终局统计屏的动态行徽章，已被 stats-assets 包提取为 team_shield_01..04.png 192×192 RGBA）。
- **没有任何 widget 定义引用 TeamShield1..4**：`commandpanel.json / screenachievements.json / scorepanel.json / menupanel.json / overlaypanel.json` 全部 0 次；全 widgetui 里除 materials/morematerials 自身外没有出现 TeamShield 的文件。
- `commandpanel.json` 只引用 `CivAsiaRecordPanelTableFull`（单张背景表）+ StatIcons 等；其中没有盾牌子控件/坐标。
- `scorepanel.json` 是旧的 BlackPanel_* 黑底分数板，与参考 HUD 的记分面板无关；`shield_*_age_*.png` 全部是各文明的**年龄盾**（= 我方 age-1..4 / CivAfriShield* 用的原版素材），不是队伍盾。
- 结论：游戏 JSON 只声明了「队伍盾」素材属于菜单/终局统计屏的 TeamShield1..4；**在游戏 UI 定义里找不到对局 HUD 玩家列表/底部记分面板那个红/灰盾牌列的画法、尺寸、坐标、与玩家的对应规则**。这些只能从参考图量出来 → 属于被禁止的参考图反推 → 停止。

## 额外的事实纠正（给 lead 的归因）
- 参考的**右上玩家列表**右端两列是「文明圆徽 + 年龄方块（I/II/III/IV）」，**没有**队伍盾牌列；R27 报告里"玩家列表每行在文明徽章与年龄徽章之间有一枚队伍盾牌"的表述与参考像素不符（hd-18 右列是 IV 年龄块）。
- 队伍盾牌只出现在**底部中央记分面板/记录表**每行「玩家色数字块」右侧（红水滴=队1、银左红右盾=队2，参考 hd-01 行 0-3 红、4-7 银红；x≈321..332，行高约 16.57px）。
- 该红水滴/银红盾在外观上与 `team_shield_01/02.png`（终局统计屏）同款，但尺寸/位置在 HUD 里没有引擎定义可依据。

## 状态
- 本目录下只有分析裁切（`analysis/views/*.png`）与本说明；**没有创建 variants 候选、没有写 patch、没有跑 A/B Chrome**。
- 未写 `playback/game-ui/public/**`、`server.mjs`、`data/**`、metrics、PROJECT-STATUS、timeline；未启动 Chrome/服务器。
- 观测：检查时发现 `public/app.js` 于 13:49 变为 278,680 B（sha 91efcc5f…），**不是本代理改动**（本代理从未写 public/）；供 lead 知悉有其它代理在写。
