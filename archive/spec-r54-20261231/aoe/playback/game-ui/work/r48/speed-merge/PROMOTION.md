# R48 speed-merge 晋升记录（Lead，2026-12-28 23:20–23:21）

决定：采纳 r48-speed-merge 建议，把「四档倍率映射 + 高倍速显示/数据帧对齐」并入正式默认。依据：该线在候选上复跑 R44 全部页面门禁通过（rules 34/35+1 NA、smoke 38/38、ctl 13/13、av 27/27、flags 21/21、hudfaces 9/9、terlayer 4/4、checks31 33/33、capture 18 场景×2 同帧逐字节相同），1× 冻结帧与旧默认逐字节相同，高倍速画面与数据帧差 0，生命周期全过，0 异常/失败请求，内存与现行版本同量级或更低；回退开关 ?speedmap=0、?fastcatch=0、?speedfit=1、?oldsb=1 可用。原版依据：速度倍率映射来自 R46 HUD-F-09-06 已证引擎依据；高倍速显示调度仅为修复既有错位，不声称新的原版规则（规范无高倍速丢帧依据）。

## 变更

| 文件 | 晋升前 sha256 | 晋升后 sha256 | 字节 |
|---|---|---|---|
| public/app.js | c377afeeb2c9ea0b3c71c3d094d17d7232c7d6aaf29a8d8f798cdded14fe9f99 | 0710984e9dce0c5703478eaa67e9f3f78a562e2023ad2b6fee8c08f759fb0b0e | 419757 → 424551 |
| evidence/deliverables-sha256.txt | c377… 行替换 | public/app.js 行 0710984e… 424551；SHA256SUMS 行更新 | — |
| evidence/SHA256SUMS | deliverables 行 b180f5ba… | b7b33b6cdd830b6e54f0930d138b0ee571362b70e9feeb66259490a93af490e9 | 428758 |

未动：public/app.css、public/index.html、其余 public 文件、server.mjs、data/。

## 备份

backup/app.c377afee.pre-r48.js、backup/deliverables-sha256.pre-r48.txt、backup/SHA256SUMS.pre-r48.txt。

## 校验

晋升后 public/app.js = 候选 cand/app.js（node --check OK，424551B，0710984e…）；node scripts/verify-hashes.mjs：evidence 159 条 0 bad/0 missing，deliverables checked 3475、listed 3316、bad 0、missing 0、uncovered 0。

## 限制与后续

- 默认换代后，按严格口径只计在新默认 0710984e 上实测的证据；R49 线在新默认上重测 C1/C3/D1–D5/A1/A3/A4/A5/A6/A7/B6/E1a/E6 等并出 v2.23 账本。C2 已有本线新默认门禁读数。
- 遗留未定性：?speedmap=0&fastcatch=0 双关旧对比路径 1× 偶发暂停截图未重绘（样本小，新默认未触发）；默认下 4×/8× 全程 9486 帧长稳定未测；非 headless/其他分辨率未复核。
