# R42 HUD 残留取证与候选报告（r42-hud）

日期：2026-12-28 07:33–08:40（Asia/Shanghai）。工作目录：`playback/game-ui/work/r42/hud/`。

测试对象：正式默认 `playback/game-ui/public/`（app.js `d5f8f71f…`，408108 B，全程只读未改）与候选快照 `cand/public/`（public 全量副本，仅 `app.js` 不同，候选 `97d87e99…`，409335 B）。交付为候选，未改 public、未提交 `.git`。

## 1. 结论

- **HUD-F-10-03（时代名按文明所属时代取用）已实现为候选，建议并入默认。** 依据来自游戏自带的 `eras.json` 与 `civilizations.json`：六大古典文明（阿契美尼德、雅典、斯巴达、马其顿、色雷斯、普鲁）使用另一套时代名（远古时代／市政时代／古典时代／帝王时代），其余文明沿用原有四名。年龄条在静止与升级两种状态下都取用这套名称。
- 其余 HUD 残留项（HUD-F-08-10 开合、HUD-F-07-03/05/07 记录行、HUD-F-08-04 锚点、MEN-18 时间表页、HUD-F-09-06 速度倍率、HUD-F-03-02 观战图标、HUD-F-10-04 五套盾牌材质名）在本轮**未闭合，维持原状态**，原因逐条见 §5。
- 默认画面不变：样例录像 8 位玩家文明为 25、7、29、4、13、21、51、24，均非古典文明。18 帧抓图候选与基线逐张哈希相同（18/18）。

## 2. 改动内容（HUD-F-10-03）

| 位置（cand/public/app.js） | 内容 |
|---|---|
| 16–23 行 | 新增 `AGE_ANTIQUITY`（远古时代、市政时代、古典时代、帝王时代）、`R42_ANTIQUITY_STYLES`（CivPersian、CivGreek、CivMacedonian、CivThracian、CivPuru）、`AGE_ERA_OFF`（`?ageera=0` 回退）与 `ageNamesForCiv(civ)`：按 `R30_CIV_HUD_STYLE[civ]` 判定，属于五套古典样式者返回古典四名，否则返回原四名；未知文明回退原名，不自造名称。 |
| 3224 行 | 在 `ageBarState(f, p1, ...)` 内 `const AGE = ageNamesForCiv(p1.civ)`，局部覆盖全局 `AGE`。该函数是年龄条唯一的名称来源：静止显示（`#hud-age` 文本与 MSDF 画布文字）与升级进度态（label 取目标时代名、`p` 仍按引擎进度表）都经过这里，因此两处同时生效。 |

未改动：`RT_AGE_FILE`（记录表盾牌文件名，属 HUD-F-10-04）、`AGE_SHORT`、任何坐标／颜色／阈值。开关：`?ageera=0` 仅作为 A/B 回退与测试用，默认不传即为新行为；无新增网络请求、无新增素材、无性能与内存影响（每次调用只做一次查表与集合判断）。

## 3. 依据（原版资源）

- `resources/_common/dat/eras.json`：`Ages` 基础组 NameId 4201–4204 → 黑暗时代、封建时代、城堡时代、帝王时代（盾牌名 ShieldDarkAge / Feudal / Castle / ImperialAge）；`antiquity` 组 NameId 407084–407087 → 远古时代、市政时代、古典时代、帝王时代（ShieldArchaicAge / CivicAge / ClassicalAge / PaphosImperialAge），另有 `TechDisplayOverrides` 101→407090 市政时代、102→407091 古典时代、103→407092 帝王时代、104→407089 远古时代。
- `playback/engine-spec/research/research-percent/work/civilizations.json`：63 条文明中 `era` 为 `antiquity` 的恰为 46 Achaemenids（CivPersian）、47 Athenians 与 48 Spartans（CivGreek）、54 Macedonians（CivMacedonian）、55 Thracians（CivThracian）、56 Puru（CivPuru）；候选集合与之逐一对应。
- 规范条目：SPEC-FINAL HUD-F-10-03；同条 HUD-F-10-04（盾牌材质名）仍开放，本轮只处理时代名，不改盾牌。
- 未证边界：「原版界面年龄条对古典文明是否确实显示 antiquity 名称组」这一点尚无游戏内截图或 Capture Age 对照；结论来自资源定义（文明 era 字段与 eras.json 数组对应），属逻辑依据，列为第二步精确对比待取证项。

## 4. 自测

| 测试 | 结果 | 产物 |
|---|---|---|
| `scripts/unit_ageera.mjs`（Node，从候选源码原样抽取三块相关代码执行，stub `location`） | **35/35 PASS** | `results/unit-ageera.json` |
| `scripts/r39_smoke.mjs`（沿用 r42-gate 的冒烟脚本，真鼠标/键盘，1920×1080 快照 `cand/public`） | **36/36 PASS**，0 异常、0 控制台错误、0 网络失败 | `results/r42-hud-smoke.json`、`logs/smoke.log` |
| `scripts/capture.mjs`（18 帧抓图，`--variants cand,base`） | **18/18 通过**，候选与基线逐张 sha256 相同；候选 663 请求、基线 658 请求，均零错误 | `results/capture18.json`、`shots/cand/`、`shots/base/`（各 18 张） |
| `node --check cand/public/app.js` | 通过 | — |
| `scripts/i18n_audit.py`（帮助与文本原文台账复核） | 已在前段完成：回放实际出现的 14 个帮助控件全部为原版中文原文；缺 26 项均为非回放控件，未改 | `results/i18n-audit.json` |

单元测试覆盖：14 个基础文明返回原名；6 个古典文明返回古典四名；63 / 999 / null / undefined / 'x' 回退原名；`?ageera=0` 下 47 号文明回退原名；`ageBarState` 静止（0/1/2/3 时代）、未知时代 9 返回「—」、升级中 101→市政时代（p = 116.42/130 = 0.89554）、103→帝王时代（p = 140.98/190）、102→古典时代，以及基础文明升级显示封建时代。

## 5. 未闭合项与边界

1. **HUD-F-08-10 面板开合**：r40 控件记录中 xopen=2404 / xclosed=1178 / xclip=560 三组数值，但未找到读取或使用它们的原版代码路径，开合动画与截断规则缺少依据。补取证方向：继续反汇编窗口动画相关函数，或以原版窗口截图逐像素量取。
2. **HUD-F-07-03/05/07 玩家与统计记录行**：录像回放数据中缺少完整的统计记录链（记录发生时刻、玩家统计历史），无法按原版重建行内容与出现时刻；不以估计值填充。补取证方向：在录像数据层确认是否存在周期性统计采样（与 MEN-18 同一数据源）。
3. **HUD-F-08-04 四张统计表锚点**：与上一条同源，缺数据。
4. **MEN-18 时间表页（统计屏）**：数据链缺失，未实现。
5. **HUD-F-09-06 速度倍率显示**：核对了界面原文，倍率与规则尚未取证，未改。
6. **HUD-F-03-02 观战图标**：游戏自带素材（`playback/ui/extracted/materials` 248 件、`game-ui/data/ui-afri`）中无对应图，不从外部重绘；等待新素材接入渠道。
7. **HUD-F-10-04 五套古典皮肤盾牌**：现有素材中无 Greek / Persian / Macedonian / Thracian / Puru 盾牌，候选只改时代名，未动 `RT_AGE_FILE`；故在取得原版盾牌图前，古典文明的记录表盾牌仍为基础四名。
8. **速度倍率 / 提示原文**：HUD-F-09 稳态原文已一致（见 §4 台账）。

## 6. 交付清单

- 候选：`cand/public/`（仅 `app.js` 不同）、差异说明见 §2。
- 脚本：`scripts/unit_ageera.mjs`、`scripts/r39_smoke.mjs`、`scripts/capture.mjs`、`scripts/r30_lib.mjs`、`scripts/transport.mjs`、`scripts/specs18.json`、`scripts/i18n_audit.py`（后五者复制自 `work/r42/gate/scripts`）。
- 结果：`results/unit-ageera.json`、`results/r42-hud-smoke.json`、`results/capture18.json`、`results/i18n-audit.json`。
- 日志：`logs/smoke.log`、`logs/capture.log`、`logs/chrome-r30-stderr.log`、`logs/r32-capture-server.log`。
- 截图：`shots/cand/`、`shots/base/`（各 18 张）、`shots/r39-smoke-public-final.png`（冒烟截图）。
- 临时文件：`tmp/` 下浏览器 profile 与贴图裁剪中间产物已删除，见 `CLEANUP-LOG.md`；正式目录未触碰。
