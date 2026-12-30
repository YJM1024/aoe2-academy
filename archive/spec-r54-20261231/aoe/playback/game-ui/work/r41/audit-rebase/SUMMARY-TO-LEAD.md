# R41 逻辑验收摘要（给 Lead）

## 结论

逻辑一致性验收（第一步）仍不能整体通过：351 条规则中一致 91 条（R40 为 82），硬冲突由 5 条降到 2 条，均只剩画面线的统一合成结构（COL-01、TER-01）。其余为部分 130、缺失 79、未证 40、仅开关 9。被测为当前正式默认 public：app.js d5f8f71f、colorlight.js 8a22c920、index.html ecaba693、app.css 868f40f1（未变）；音频四条文件同 R40 晋升版。

## 相对 R40 的 14 条改判

- 冲突→部分（3）：SP-17、SP-19、SP-31。精确精灵路径默认开（ST.r38Exact 默认 true，?r38=0 回退）；玩家层三点色带+内置 8 队色+alpha≥0.5 硬切已默认；阴影用全分辨率原层、w=min(s,0.375)×2 multiply 暗化。未到一致：tint/颜色校正/damage 三通道权重未做；meta 奇偶丢弃未做；CC 对 g_ShadowStrength 门控未做。
- 缺失→部分（2）：HUD-F-08-10（Collapse/Expand 两按钮按 widgetui 几何材质接入、三态、点击音 ?button_ui；开合行为未做；CivEmblem 无依据已剔除）；TER-08（地形图层叠加默认开，?terlayer=0 可关，4 个图层 id，CPU 合成 base×(1−mask.r)+layer×mask.r；无各向异性/双线性语义）。
- 缺失/部分→一致（9）：MUS-16、MUS-18、MUS-19（音量统一应用/读写/写回立即调音量已接通；音效/人声/旁白无总线图、music Exp1 内点拒绝仍记 MUS-20/MUS-17 PARTIAL）；COL-07（五步逐步截断 + gPostTintColor，GPU 与 2D 两路）；HUD-F-02-01（Population top 7.5、四资源 Help 原文）；HUD-F-04-01、HUD-F-04-02（六键三态 + menupanel 原文）；SFX-03、VOI-07（点击音读 widgetui 生成表：132 文件 284 处，?button_gfx 65 处已覆盖）。

## 状态不变的要点

CTL-07 网格更正为 15 格（5×3）但仍未接入绘制；CTL-11 状态机纯函数更正但仍未接渲染；CTL-10 纯函数、HUD-F-02-03 仍无 MIR 数据不画数；CTL-09/HUD-F-02-05 仅三态外观无 IdleWorkers；VOI-05 悬停音数据 0 处未加；VOI-04 仍 3 条 multi_source_unresolved；MUS-20/MUS-17 仅 2 路有增益节点。R41 晋升另使 TER-15（nativeWidth/10 UV，仍缺 fmod 相位/mip）、TER-04（遮罩名接入）、TER-06 内容更新，均仍 PARTIAL；COL-16、COL-28 仍 PARTIAL；COL-05/06、TER-09/13/16 仍 ABSENT。

## 下一步优先

1. COL-01/TER-01 统一合成（WebGL 合成管线）单独立轮——唯一剩余硬冲突。
2. 精灵精确路径补 tint/CC/damage 与 meta 奇偶；SP-21 硬切扩到 lite/回退。
3. 音频：music Exp1 内点 kernel 先证后算；sound/voice/narrator 总线图；3 条 multi_source_unresolved。
4. CTL 纯函数接入渲染（不造 MIR 数）。
5. 其余 PARTIAL 按 gap 收口；40 条未证不硬做。

## 交付与校验

LOGIC-ACCEPTANCE-R41.md、tracks/*.tsv（351 行 7 列，编号/顺序同 R40，0 条引用越界）、scripts/build_linemap.py、rebase_r41.py、patch_r41.py、results/ledger-summary.json、CLEANUP-LOG.md。patch_r41.py 从 tracks/r40-base/ 幂等重算第二段行号映射（dc5121da→d5f8f71f）与改判。
