# R41 合并候选晋升记录（work/r41/merge）

日期：2026-12-28 07:01–07:05 完成晋升。

## 1. 结论

R41 两个方向的候选（color-terrain 颜色/地形、hud-residual 界面残留）已合并为一个候选并整体晋升到 `playback/game-ui/public/`。晋升前在候选快照上通过全部门禁（详见 `MERGE.md`）：冒烟 36/36、r40 交互探针 13/13、音频浏览器冒烟 27/27、开关矩阵 18/18、界面人脸探针 9/9、`?terlayer` 开关探针 4/4、单元 音频 37/37 + 资源条 14/14 + 时代条 16/16、18 帧抓图零错误；性能背靠背 2 配对 × 30 s 无回退；晋升后 54420 实服冒烟 36/36。

## 2. 候选组成（相对晋升前 public，R40 默认 `dc5121da`）

- 晋升后 public：app.js `d5f8f71ff869441d9f5de3d469024d8b34ecd1707f931d0e721b44680c04e4f7`（408108 B）、colorlight.js `8a22c920201ddb16a71c67c3925e6025a656be2220b73965a6d4a8a3be126d81`（32653 B）、index.html `ecaba693188a3d1f8facaa553f5c2b48d40d8cea035a3da92f0be9b654457b15`（21798 B）；app.css `868f40f1…` 未改；server.mjs 未改。
- 晋升前 public 三文件备份于 `work/r41/merge/backup/`（app.dc5121da.pre-r41.js、colorlight.705f9bad.pre-r41.js、index.cb6193d9.pre-r41.html）。
- 颜色/地形（color-terrain）：
  - COL-07 五步后处理改为像引擎一样逐步截断（饱和度、对比度、亮度每步先夹到合法范围再进入下一步，色调混合改用引擎 `gPostTintColor` 逐通道），GPU 片元与 2D 回退两条路径都改。依据引擎着色器 577–583 行。
  - TER-08 地形图层叠加 `out = 底色×(1−mask.r) + 图层×mask.r` 接入默认路径（`?terlayer=0` 可关）；图层编号来自回放状态每格的 `layerType`（initial 与 changes t[3]），随地形变化同步更新；底色/图层/遮罩四项资产来自游戏 DDS 转出，已在正式资源目录 `playback/assets/extracted/terrain/`。
  - TER-15 贴图原生尺寸 UV：纹素/格 = 贴图 naturalWidth/10（2048→204.8，1024→102.4；本图实际用到 1024 的 `g_for` 森林）。
  - 不改的：COL-01/TER-01 统一全屏合成（WebGL 属性缓冲、光照贴图驱动、场景色与阴影、雾、晕影同一程序）仍未做，保持 CONFLICT；COL-05 阴影、COL-06 场景色、TER-09 混合纹理红通道仍缺；未引入任何拟合参数。
- 界面残留（hud-residual）：
  - 资源图标提示改用游戏自带存储量原文（resourcepanel.json Help 42011/42010/42012/42013）；菜单六键 title/aria-label 用 menupanel 原版字符串；小地图四键 title 用 mappanel 原版字符串；闲置村民按钮删去无依据的自拟提示（原版 Help 与 AccessibilityTextOverride 均为空）。
  - 菜单栏六键、小地图四键、闲置村民按钮的悬停/按下外观改用 widgetui 定义的 StateMaterials（18+12+3 个真实素材路径，事件 mouseenter/mousedown/mouseup/mouseleave/blur）；Disabled/AgeLabel 状态触发时机仍无依据，不强行置态。
  - 静止画面与 R40 默认逐像素相同（18/18 帧字节相同），差异只在交互态。
- 合并干净：无冲突、无 fuzz、无语义改写；app.js 相对 public 共 11 hunk（7 颜色/地形 + 4 界面），任一顺序叠加逐字节相同。

## 3. 资源与清单（晋升时 Lead 完成）

- 地形资产：`playback/assets/extracted/terrain/textures/g_ds3.png`、`g_gr5.png` 本次新增；`masks/dirt.png`、`masks/blend_mask_01.png` 早已存在且哈希相同未覆盖。`terrain-types.json` 仅参考，未入正式目录。
- `playback/assets/extracted/manifest.json`：terrain.textures 添加 g_ds3、g_gr5（现 10 项）。
- `playback/assets/SHA256SUMS`：补两行新贴图、刷新 manifest.json 行（302 条），`shasum -a 256 -c` 全部一致。
- `evidence/deliverables-sha256.txt`：`update-hashes-r41.mjs` 改 3 行（public app.js、colorlight.js、index.html），行数不变；`evidence/SHA256SUMS` 对应行刷新（deliverables sha b9cbed7a… 425813 B）。
- `scripts/verify-hashes.mjs`：evidence 159 条 0 坏 0 缺；deliverables 3454 条 0 坏 0 缺；coverage 106700；uncovered 0。

## 4. 晋升后实服

- 54420 无需重启：实服取回 app.js 408108 B `d5f8f71f…`、colorlight.js 32653 B、index.html 21798 B 与磁盘一致；`/assets/terrain/textures/g_ds3.png` 200 7428076 B。
- 实服冒烟 `r41-smoke-live` 36/36 PASS（logs/r41-smoke-live.log、results/r41-smoke-live.json），0 异常、0 控制台错误、0 网络失败。

## 5. 已知代价与未证边界

- 地形图层贴图使 Chrome 常驻内存约 +290 MB（afterGc）/ +480 MB（afterLoad）；绘制耗时与帧率无回退（trueDraw 7.085 vs 7.083 ms，2 配对 × 30 s，均 60 fps）。
- 18 帧像素对照候选 vs prior default：差异像素 7.67%–12.62%（均值 9.65%），集中在带图层地形格与整体色调，建筑/单位/HUD 位置不变；界面候选静止画面零差异。
- 未证边界沿用 `MERGE.md` §八与两候选 REPORT：COL-01/TER-01 统一合成未做；界面 Disabled 触发时机、菜单点击后的功能行为、Workers 小数字、玩家列表/统计表其余残留未做；`?terlayer=0` 回退保留。
