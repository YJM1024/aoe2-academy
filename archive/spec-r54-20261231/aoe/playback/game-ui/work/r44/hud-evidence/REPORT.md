# R44-HUD-EVIDENCE 报告：R42 未闭合 HUD 项的静态取证与可落地候选

日期：2026-12-28　线：r44-hud-evidence　范围：只做静态取证与候选，不改 `public/`、不碰 `.git`、不删文件。

## 1. 结论

1. **HUD-F-10-04（古典五套盾牌材质）已找到原版规则并可落地**：盾牌材质名 = `hud_style` + 该文明所属时代的时代盾牌名 + 状态（`Normal/Hover/Active`）。五个古典风格的四个时代盾牌全部存在于原版 `widgetui/materials.json` 并在安装目录有图；20 张 Normal 图已按原字节提取到 `cand/data/ui-afri/`，候选 `app.js` 放入时代盾牌选择函数、保留 `?classicshield=0` 回退开关。72 条 Node 单元测试全部通过。**建议并入正式版本。**
2. **HUD-F-08-10（命令面板开合）找到了从数据到行为的完整原版链路，但还需少量复核才能出候选**：开合用的两个数值来自原版 `commandpanel.json` 的 `Collection.xclosed / xopen`，引擎初始化时把它们读入对象、每帧按动画状态在两者之间移动右侧面板、到端点切换显隐并切按钮状态。反汇编已定位各函数与字段，但收拢速率常量与 `xclip` 在布局中的作用未完全弄清，本轮**不出候选**。
3. **HUD-F-09-06（速度倍率）**：找到了速度档位索引的加减函数与速度提示文本编号的对应（1..4 档），但**未找到把档位换算成时间倍率的浮点表**，本轮不出候选，缺的是该表的静态定位。
4. 其余 R42 未闭合项（记录行处置 HUD-F-07-03/05/07、四表锚点 HUD-F-08-04、MEN-18 时间表页、HUD-F-03-02 观战图标）本轮**没有新结论**，维持原状。

## 2. HUD-F-10-04 古典文明盾牌（可并入）

### 2.1 原版依据

| 依据 | 内容 |
| --- | --- |
| `resources/_common/dat/civilizations.json`（63 条） | 每条有 `hud_style` 与 `era`。`era="antiquity"` 恰 6 条：阿契美尼德 46→`CivPersian`，雅典 47/斯巴达 48→`CivGreek`，马其顿 54→`CivMacedonian`，色雷斯 55→`CivThracian`，普鲁 56→`CivPuru`。 |
| `resources/_common/dat/eras.json` | `base` 的 Ages 带 `ShieldMaterialName`：`ShieldDarkAge / ShieldFeudalAge / ShieldCastleAge / ShieldImperialAge`；`antiquity` 的为 `ShieldArchaicAge / ShieldCivicAge / ShieldClassicalAge / ShieldPaphosImperialAge`。 |
| `widgetui/materials.json` | 对 15 个 `hud_style` × 各自时代 4 个 `ShieldMaterialName`，`style + ShieldMaterialName + Normal/Hover/Active` 全部是已注册材质。`AtlasTextures` 映射到 `textures/ingame/panels/<STYLE>/shield_*_age_<style>_normal.png`，全部 150×130。 |
| 安装目录文件检查 | 20 个古典 Normal 文件均存在于 `widgetui/textures/ingame/panels/{GREEK,PERSIAN,MACEDONIAN,THRACIAN,PURU}/`。 |

结论：古典文明的四时代盾牌不是基础四名，而是 `Civ<Style>Shield<ArchaicAge|CivicAge|ClassicalAge|PaphosImperialAge>Normal.png`；基础时代文明沿用现行 Dark/Feudal/Castle/Imperial 规则。游戏引擎数据未直接给出“哪张图显示在哪个控件”，作为素材命名与时代归属规则成立；**控件摆放位置未变**（同 150×130 原尺寸）。

### 2.2 候选改动（`cand/public/app.js`，基线=当前正式 `public/app.js`，只多 21 行）

- 新增 `R44_ANTIQUITY_SHIELD`（五风格→四时代名）与 `r44ShieldSrc(civ, ageIdx, skin)`：按 `R30_CIV_HUD_STYLE[civ]` 查风格，古典风格返回 `/ui-afri/<style>Shield<Age>Normal.png`，其余原样返回 `/ui/CivAsiaShield<Age>AgeNormal.png` 或 `/ui-afri/CivAfriShield<Age>AgeNormal.png`；时代越界夹到 0..3。
- 顶栏时代盾 `#age-shield` 改调 `r44ShieldSrc(p1.civ, p1.age, ST.skin)`（忽略原 `ST.skin` 仅 afri/asia 的二选一）。
- 战绩记录表行盾 `updateRecordTableDom` 改调 `r44ShieldSrc(p.civ, ageIdx, ST.skin)`，并把解析出的盾文件名加入 DOM 刷新 key（`lastRecordDomKey`）；`R19.rt` 的方形 age 图标分支保持不变。
- 回退开关：`?classicshield=0` 强制走旧规则，仅供 A/B 对照与回退。
- 新增素材：`cand/data/ui-afri/` 下 20 个 PNG（与安装目录源文件 SHA-256 逐一相同，清单 `results/classic-shield-files.json`）。生产 `server.mjs` 的 `/ui-afri/` 已直出 `data/ui-afri/` 目录，**并入时只需把 20 个文件复制到 `data/ui-afri/`、app.js 改动合入即可，无需改 server.mjs**。

### 2.3 验证

- `node --check cand/public/app.js`：通过。
- `node scripts/unit_shields.mjs`：72 条全过（五古典风格 6 个文明 × 4 时代、11 个基础文明 × 4 时代原样不变、未知文明/越界时代夹取、`?classicshield=0` 回退）；结果 `results/unit-shields.json`。未起浏览器做像素对照（本轮只做逻辑一致性与单测；精确对比归第二步）。
- 候选与正式对照：仅 `app.js` 多出本项改动；其余候选文件与正式同名文件逐字节相同；正式 `public/` 未改。

## 3. HUD-F-08-10 命令面板开合（已证部分）

- `widgetui/commandpanel.json`：`Collection` 的 `ViewPort{xorigin:0, yorigin:2159, width:2246, height:413, alignment:"BottomLeft"}` 与三个字段 `xclosed=1178, xopen=2404, xclip=560`。控件：`BackgroundLeft`（CivAsiaCommandPanelCollapsed/Extended 两套 UserState）、`BackgroundRight`（1888×413，两套 UserState）、`ButtonCollapse`(TopLeft 1253,48,38×51)、`ButtonExpand`(1256,48,38×50, `show:false`)、`Clipped`(ClipArea TopLeft 10,70,1300×400)、`GroupButtons`、`ReplayButtons`、`WatchPlayer` DropDown。
- 二进制反汇编（`logs/disasm-*.txt`，偏移为安装目录 macOS 版镜像内偏移）：初始化段（约 0x103559f0c–0x10355a35c）把 JSON `xclosed/xopen/xclip` 读成 float 存入对象偏移 `+0x734/+0x738/+0x73c`，这是三个数值的唯一读取者（全文搜索仅此一处）。
- 每帧更新函数 0x103554188：`s0 = frame_delta_ms * 0.001`；`state==1`（展开中）`x = BackgroundRight.x + s0*2000`，达到 `xopen` 后置 `state=0`、切换 Collapse/Expand 可见性并把 x 写为 2000；`state==3`（收拢中）用负常数向 `xclosed` 递减，到端点置 `state=2`。写第二个面板坐标 `BackgroundRight+0x38`（x 分量），并经 `+0x2e8` 置重排标记；0x103553c98 / 0x103553d18 为 Collapse/Expand 按钮回调（读 `+0x1e0/+0x1e8` 控件指针，置 `state=3/1`）。`+0x350` 为状态字段，构造时置 0。
- `Clipped` 处理（0x10355433c–0x103554360）读 `+0x73c`（xclip）写入 `Clipped+0x54`。
- 产物：`logs/disasm-xopen-region.txt`、`disasm-xopen-readers.txt`、`disasm-anim-state.txt`、`disasm-anim-usage*.txt`、`disasm-click-handlers.txt`、`disasm-speedgroup.txt`、`disasm-uislot.txt`、`disasm-panel-state.txt`、`disasm-panel-ctor.txt`、`disasm-ctor-head.txt`、`disasm-before-ctor.txt`、`disasm-handlers.txt`、`disasm-cls-*.txt`、`logs/ctor-ctx.txt`；此前抓取画面 `evidence/collapsed.png`、`evidence/extended.png`。
- **待复核（未出候选的原因）**：收拢方向常数 0xbb060000（-0.0020447）与 xopen-xclosed 差（1226）不直接成比例，需确认是否为被反编译器截断的浮点常数或 else 分支；state=2 写回的值与 Collapse/Expand 的 final 位置；`xclip` 对 Clipped 宽/位置的具体语义。补齐后才能得到与引擎一致的“时长/序列/中间态”并写候选。

## 4. HUD-F-09-06 速度倍率（已证部分）

- 场景对象的速度档索引在 +0x7c：0x102d01408 递增（夹取下界 2 后 +1），0x102d01424 递减（若 >1 则 -1，否则保持 1）；UI 回调 0x1032de35c 读该字段比较后调用 inc/dec；提示文本函数 0x103553a20 在索引 <4 时返回 IDS 0xc2+index（对应 4 档）
- **缺**：档位→实际时间倍率的浮点表未定位，故未写候选；不应以试值替代。

## 5. 未取得新结论的条目

- HUD-F-07-03/05/07 记录行处置、HUD-F-08-04 四表锚点：未取证。
- MEN-18 时间表页：未取证。
- HUD-F-03-02 观战图标：未取证。
以上维持 R42 状态；如需推进建议另派（数据来源可能是新解码一类报文或新提取位图）。

## 6. 台账可改判建议

- HUD-F-10-04：可由 PARTIAL/ABSENT 改判为「逻辑依据已证 + 候选已就绪（72 单测过），待并入」。建议 Lead 把 `cand/data/ui-afri/*.png` 20 张与 `cand/public/app.js` 合入正式 `public` 与 `data/ui-afri`。
- HUD-F-08-10、HUD-F-09-06：不改判，补「已定位的引擎函数/字段，待复核常量/表」。

## 7. 产物清单

- `cand/public/app.js`（唯一改动的候选代码），`cand/data/ui-afri/*.png`（20 张原版古典盾），`cand/public/app.js.orig`（早期快照，未动）。
- `scripts/unit_shields.mjs` → `results/unit-shields.json`；`results/classic-shield-files.json`（材质名→原版相对路径）。
- `logs/disasm-*.txt`、`logs/ctor-ctx.txt`、`evidence/collapsed.png`、`evidence/extended.png`。
- 清理：`tmp/` 三个文件中的两个截图移入 `evidence/`、`ctor-ctx.txt` 移入 `logs/`，`tmp/` 目录已空并删除；`../../.chrome-lock` 已释放。
