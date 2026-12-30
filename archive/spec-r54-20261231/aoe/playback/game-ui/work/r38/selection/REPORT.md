# R38 选中面板（CTL 02–06）候选交付

## 结论

已按 P1 规范把「选中面板」五条可核规则落入候选实现，并在无头环境中完成两张参考帧（敌方兵营 / 己方城镇中心）的对照抓图。候选只改 `work/r38/selection/cand/app.js`，`playback/game-ui/public` 未动；是否并入公开版由 lead / r38-merge 决定。实现均为有规范出处的字段；无依据的数值未引入。

## 交付物

- `cand/app.js`：候选实现（与 `public/app.js` 同一基础版本，R37-MERGE2 快照拷贝后打补丁）。
- `cand/app.r38.orig.js`：打补丁前的原样备份（= public 版本，sha256 `b4812c6d…`）。
- `scripts/capture.mjs` + `scripts/transport.mjs` + `scripts/specs-r38.json`：无头抓图脚本与两帧规格。
- `results/r38-capture.json`：抓图记录（含哈希校验、选中对象状态、控制台错误统计）。
- `shots/{base,cand}/{base,cand}-sel{18,14}.png`：1920×1080 整帧截图。
- `results/{base,cand}-sel{18,14}-panel.png`：面板区域裁剪图。

## 实现内容（对照规范）

| 规则 | 规范依据 | 实现 |
|---|---|---|
| CTL-02 血条/数值 | widgetui `ObjectHealth` Font0/32，Progress(400,135,280×20)→屏幕 (294,1000,58×5) | 血条底 `rgb(57,28,27)`，填充色改为 **ui-colors.json Text/HealthBar 的玩家色表**（此前一律红 `#ff0000`，无依据） |
| CTL-03 所有者 | `ObjectOwnerNameCulture` (380,44,800×40) Font2/40 描边墨 (57,28,27)；只用 `setText` 设置 | 名称 + ` (文明)`，颜色取 **colorTables 玩家色 Text 列**（蓝 110,166,235 / 橙 255,180,21 等 9 色）；先画墨色描边再彩色两遍 |
| CTL-03 敌对关系 | `hpR30Relation`（own/ally/enemy/none，teams 表推导） | 仅 `enemy` 时在其下方右对齐画「敌对」；own/ally/neutral 不画（旧版曾对所有非己方写敌对，已改） |
| CTL-04 标题与图标 | widgetui ObjectName Font2/40、ObjectStats Anchor(190,60) | 沿用 R37 既有位置；图标映射（86 项）经复核与 objects.json 完全一致，未改 |
| CTL-05/06 | 见 SPEC-FINAL.md | 沿用 R37 既有实现，本次未改 |

回退开关：`?selcard2=0` 回到 R37 原卡片；不传或 `=1` 启用通用化新卡片。另 `?ctl=0` 仍为卡片总开关（R37 既有）。

## 自测结果

- 候选与基准对照：同一帧、同一选中对象、同一镜头，唯一差异像素范围在面板内（base×cand 差异框 294–854, 923–1004），其余画面无差异。
- 敌方兵营（帧 7413，对象 3740）：所有者「瓦斯科·达·伽马 (葡萄牙)」橙黄色，其下红色「敌对」，血条橙 `rgb(255,150,5)`，数值 1800/1800；与参考 ref18 的色相、位置、层次一致。
- 己方城镇中心（帧 5745，对象 2751）：所有者「狄纳欧 (埃塞俄比亚)」蓝色，不画关系文字，血条蓝 `rgb(110,166,235)`；与参考 ref14 的蓝色系一致。
- 页面加载：两个变体 served app 哈希与磁盘一致，控制台错误 / 异常 / 失败请求均为 0。
- 选区切换：通过 `api.setSelectedId` 驱动真实选中路径；状态由 `api.getCtlSelectionState` 读回并记入结果文件。
- `node --check cand/app.js` 通过。

## 未覆盖 / 留待后续

- 仅用两个已抓参考帧做了对照；其余面板状态（无选中、己方非建筑单位、树/中立）未逐帧拍摄，逻辑由 relation 分支断言覆盖，无独立截图证据。
- 双方阵营（ally）与玩家编号大于 8 时的色表回退分支未实测。
- 精确像素级对齐（字形、描边抗锯齿、文字基线）属第二步精确对比，不在本次范围；未做拟合。
- 参考 ref14 的原帧编号 5745 是本次规格推断的对应帧，并非从采集日志直接回查；若合并方需要严格锚点，可由合并组用正式锚点表替换。
- 临时目录 `tmp/chrome`、`tmp/snap-base`、`tmp/venv`、中间裁剪图已按清理规则处理，见 CLEANUP-LOG。

## 未做的事

- 未改 `public/`，未 git 提交，未启动游戏或 Capture Age。
- 未重画任何素材，未引入无引擎依据的颜色/偏移。
