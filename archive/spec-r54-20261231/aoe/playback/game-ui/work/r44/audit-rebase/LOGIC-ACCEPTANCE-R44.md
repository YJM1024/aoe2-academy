# R44 逻辑一致性验收台账（重基于当前正式默认：R42 合并 + R43 音频晋升）

- 日期：2026-12-28（Asia/Shanghai）。被测对象：`playback/game-ui/public` 当前正式默认（无 URL 开关）。
- 被测哈希（sha256 前缀 / 字节）：app.js 494cd0d57120b459 / 418276；index.html 68584084ddc37b84 / 21839；app.css 868f40f1 / 29308；colorlight.js 8a22c920 / 32653；colorcompose.js 3f190494 / 15618（R42 新增）；audio-music.js 7f28509e / 16073；audio-game-music.js 82b0f20e / 23454；audio-volume.js 599f8baf / 10781。相对 R41，只有 app.js、index.html、audio-music.js、audio-game-music.js、audio-volume.js 变化（后两者仅注释）。
- 口径：AGENTS.md 第九条之 5、第九之二节。只读核对；未启动原版游戏或浏览器、未做听感或像素评分；未改 `public/`、未提交 git。
- 一句话：**逻辑一致性验收（第一步）仍不能整体通过**。351 条中一致 93（R41 为 91），部分 131，缺失 76，未证 40，仅开关 9，硬冲突 2（仍为 COL-01、TER-01，统一合成候选默认关闭）。相对 R41 共 4 条状态改判：2 条升为一致、2 条由缺失升为部分。

## 一、计数（351 条）

| 状态 | R41 | R44 | 变化 |
|---|---:|---:|---:|
| 一致 ALIGNED | 91 | **93** | +2 |
| 部分 PARTIAL | 130 | **131** | +1 |
| 缺失 ABSENT | 79 | **76** | −3 |
| 冲突 CONFLICT | 2 | **2** | 0 |
| 未证 UNPROVEN | 40 | **40** | 0 |
| 仅开关 OPTIN | 9 | **9** | 0 |

### 1.1 四轨计数

| 轨道 | 条数 | ALIGNED | PARTIAL | ABSENT | CONFLICT | UNPROVEN | OPTIN |
|---|---:|---:|---:|---:|---:|---:|---:|
| camera-state-controls-engine | 91 | 38 | 19 | 22 | 0 | 9 | 3 |
| hud-menus-overlays | 75 | 25 | 32 | 10 | 0 | 8 | 0 |
| world-color-fog-terrain-sprites-fx | 113 | 17 | 41 | 35 | 2 | 12 | 6 |
| audio | 72 | 13 | 39 | 9 | 0 | 11 | 0 |

## 二、相对 R41 的状态改判（4 条）

| 编号 | R41 | R44 | 依据（当前默认实读） |
|---|---|---|---|
| SP-21 | PARTIAL | **ALIGNED** | 默认精确路径 `r38PlayerComposite` 对 alpha<128 置 0、其余置 255（app.js:1357）；R42 对全部 lite 主图页做全像素 alpha 扫描（assetpack-lite/pages 2905、decay-lite-tight 171、decay-lite 374，非 0/255 像素 0）→ 默认 lite 路径直接 drawImage 与 ≥0.5 硬切逐像素等价。回退 `?r38=0` 不保证。 |
| HUD-F-10-03 | ABSENT | **ALIGNED** | R42 默认开（`?ageera=0` 回退）：`AGE_ANTIQUITY`（app.js:17）取 eras.json 407084–407087；`ageNamesForCiv(civ)`（app.js:20）按 `R30_CIV_HUD_STYLE[civ]` 五套样式判定，与 civilizations.json 中 era=antiquity 的 6 个文明一一对应；`ageBarState`（app.js:3278）静止与升级两态同源；35/35 单元、18/18 帧与基线同。边界：原版年龄条对古风文明显示无游戏内截图（第二步对照取证）；盾牌材质 HUD-F-10-04 另记 UNPROVEN。 |
| COL-22 | ABSENT | **PARTIAL** | R42 证据：public/colorpresets.json 19 套、794 字段与安装目录原版 colorcorrection.json 逐字段 0 差异、名称顺序一致；但默认路径只取 Default 一份供 opt-in COLORPIPE 读取（app.js:70），无切换与选择规则（COL-U-07 未证）。 |
| TER-18 | ABSENT | **PARTIAL** | R42：134 条地形表自带 pictName 与 overlayMaskName（app.js:41-60），遮罩名按表加载、55 条空名回退 blend_mask_01.png，18 张遮罩在盘（app.js:807-856）；85 个贴图名仅 10 张在 extracted，其余 75 若被引用 404→回退 base。 |

## 三、依据/缺口更新但状态不变（8 条）

- **COL-02**（仍 PARTIAL）：三项常量已从原版二进制取到（0x104614660 起 9 个 float，diffuse 1.25/1.10/1.00、ambient .30/.30/.35、base .05/.10/.15），colorlight.js:14 与之一致；旧 gap「无常量依据」撤销。剩余为默认路径仍未进入统一合成与精灵系数。
- **SP-17**（仍 PARTIAL）：R42 默认开（`?r42alpha=0` 回退）队伍色 .w 由 1 改为 `r42TeamAlpha(T)=0.299r+0.587g+0.114b`（原版 setter 写入 .w 整表上传）；tint/颜色校正/damage 三段仍缺输入。18 帧唯一可见变化来自此条，0.23–1.06% 像素。
- **SP-16 / SP-36**（仍 PARTIAL）：R42 内置 R38_TEAM_INIT 与 R42_OUTLINE_INIT 两套 8 项 RGB（后者来自原版 G+0x210 表）；仍无 9×float4 整套常量上传与 Gaia 项白值之外的处理，最终采用内置表还是 spritecolors.json 未解。
- **TER-16**（仍 ABSENT）：R42 把 TER_LAYER_TYPES 由 4 条补为引擎全量 134 条，但只是登记面；g_OverlayForEdges 逐记录动态 1.0/0.0 未实现（全部图层恒开）。
- **MUS-17 / MUS-20**（仍 PARTIAL）：R43 起 Exp1 内点按 float32 原式求值、dB 换算改用原版对数，旧 gap「音乐内点拒绝」撤销；仍为 5 条 Sc_ 曲线未实现、sound/voice/narrator 仅记录参数无总线图、无运行期实测与听感签章。
- **COL-01 / TER-01**（仍 CONFLICT）：R42 已落地统一合成候选 `colorcompose.js`（`?compose=1`，默认关），18 帧与基线逐字节同；R42b 证据表明阴影还先压暗地表、场景 alpha 非抗锯齿；R44 compose 线仍未证写入端混合状态/奇偶净语义/出厂默认值。候选只在开关下生效，默认仍为逐格贴图→乘性光照层→整幅 applyPost，故状态不变。
- 其余条目仅行号重定位，结论不变。

## 四、方法

1. `scripts/build_linemap.py`：对 5 个变化文件用 difflib 逐行相等块建 R41→当前行映射（app.js 5090→5159，映射 5079；index.html 195→196，全映射；audio-music 318→354，映射 299；另两文件仅注释）。
2. `scripts/rebase_r44.py`：从 `work/r41/audit-rebase/tracks` 原件重算，只重定位 `public/<file>:行` 引用；改写块内取最近等值行+偏移。
3. `scripts/patch_r44.py`：施加 12 条人工核对后的文字/状态（含 4 条状态改判）。
4. 校验：577 处文件行号引用全部在对应文件行数内、无缺失文件；逐条计数写入 `results/ledger-summary.json`。

## 五、交付物

tracks/*.tsv（4 份，351 行）、results/*.line-map.json、results/linemap-summary.json、results/ledger-summary.json、scripts/build_linemap.py、scripts/rebase_r44.py、scripts/patch_r44.py、本文件、SUMMARY-TO-LEAD.md、CLEANUP-LOG.md。
