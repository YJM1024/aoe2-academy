# R44 HUD 候选晋升记录（work/r44/merge-hud）

日期：2026-12-28 13:44–14:00。执行人：r44-merge-hud。晋升前基线：R43 合并后的 `public/` 与 `data/ui-afri/`。

## 1. 结论

HUD-F-10-04 候选（古典五套文明盾牌的原版材质）已由本线原样晋升到 `playback/game-ui/public/app.js` 与 `playback/game-ui/data/ui-afri/`，晋升前版本已备份，正式哈希清单已刷新并通过校验。晋升前后门禁全部通过（详见 MERGE.md §四）：盾牌单元 72/72、既有单元无回归（计数 14/14、音频 37/37、年龄条 16/16）、候选快照冒烟 36/36、开关矩阵 18/18、18 帧抓图零错误且与晋升前逐字节相同、实服哈希核对 34 文件一致、实服冒烟 36/36。

## 2. 晋升内容（相对晋升前 public）

| 文件 | 晋升前 sha256 | 晋升后 sha256 | 字节（前→后） |
|---|---|---|---|
| public/app.js | 494cd0d57120b459af3a37ed10ee397c0f7a6f403044ff216eb4a2f5d191a8ef | **c377afeeb2c9ea0b3c71c3d094d17d7232c7d6aaf29a8d8f798cdded14fe9f99** | 418276 → 419757 |
| data/ui-afri/manifest.json（台账） | 425617938d0487049e6e9a3b2c3cdd1b181c39154f9fa3443f163737d5f729da | **bf6e03e4adcd8af1259be5b3ab11a6e8e1333898b91ecac6a94226280da0a6fe** | 9487 → 15646 |
| evidence/deliverables-sha256.txt | fa1ec78da4c5a6374a3b0bbcd006682360dfaa81e5cd782fc36c5fab87a01692 | **b180f5ba47d2f60a18db2f5222460d4b0fb8f0dcc42ad4ff63dcc1bdf14ac2cb** | 425926 → 428758 |
| evidence/SHA256SUMS | 29eb27d30980ff3d20c55282bc531ca04cdf6cabad96add49447f1205d6743e1 | **7e1328cf221522b99d2a1d2848a2831270e283858c76ad8ec0848fb863588ca2** | 16276 → 16276 |

新增：`data/ui-afri/` 下 20 张 PNG（CivGreek、CivMacedonian、CivPersian、CivPuru、CivThracian 各四个时代 ArchaicAge/CivicAge/ClassicalAge/PaphosImperialAge 的 Normal 盾），带 sha256 与字节数见 `results/r44-merge-promotion-state.json` 的 `shieldPngs`，逐字节等于 `work/r44/hud-evidence/cand/data/ui-afri/` 原件与安装目录源文件。

未动：`public/index.html`（68584084…）、`public/app.css`（868f40f1…）、`public/colorcompose.js`（3f190494…）、`public/colorlight.js`（8a22c920…）、`public/ui-fonts.js`（10f6f4ed…）、`server.mjs`、其余 `data/ui-afri/` 素材（含 `civ/`、`objects/`、`age-*.png`）。

公共逻辑改动只在 `public/app.js`（+21 行，`cand.patch`）：新增 `R44_ANTIQUITY_SHIELD` / `R44_CLASSIC_SHIELD_OFF` / `r44ShieldSrc(civ, ageIdx, skin)`，并在记录表行盾、记录表 DOM key、顶栏时代盾三处调用。原版依据与适用范围见 `work/r44/hud-evidence/REPORT.md` §2.1；`?classicshield=0` 仅作回退与 A/B 对照。

## 3. 备份

`backup/`：`app.494cd0d5.pre-r44.js`、`ui-afri-manifest.pre-r44.json`、`deliverables-sha256.pre-r44.txt`、`SHA256SUMS.pre-r44.txt`；哈希与晋升前 public/evidence 一致。晋升前 public 全量快照在 tmp（已清理）。

## 4. 台账说明

`data/ui-afri/manifest.json` 是素材来源台账（材质名、原版相对路径、字节数、sha256），不被 `public/` 或 `server.mjs` 读取；按 README 中 run24/run29 的先例，本轮把 20 张新盾追加进去，原有 35 条逐字段不变。同目录原有 27 个文件（stats/、uniticons/ 等）本就不在台账内，属既有状况，未扩大范围。

## 5. 限制

未做逐像素第二步对照，未启动原版游戏；样本录像无古典文明，古典盾的实际目检需要一条含古典文明的录像（属第二步对照）。实服 54420 未重启，读盘返回新文件。
